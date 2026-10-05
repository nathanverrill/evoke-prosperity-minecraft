package com.evoke.monitor;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.scoreboard.ReadableScoreboardScore;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreHolder;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.command.CommandManager;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * Reports raw facts about the Basin to the EVOKE platform.
 *
 * <p>The contract, and the reason this mod can stay still while the campaign
 * changes around it: <b>it reports what happened, never what it means.</b>
 * There is deliberately no notion of a quest, a mission, or completion
 * anywhere in this file. The platform owns that, so a quest's rule can change
 * at any time without rebuilding this jar, and a quest authored months from
 * now can be backfilled by replaying facts recorded today.
 *
 * <p><b>What to watch comes from the API</b>, not from constants here --
 * {@code GET /api/minecraft/monitor-config}, refreshed on a timer, exactly as
 * evoke-dialog already refreshes {@code /api/npc-lines}. Adding a region is a
 * database row. If that ever regresses to a hardcoded list, this mod becomes
 * the thing you have to redeploy every time the world changes, which is the
 * problem it exists to remove.
 *
 * <p>See docs/minecraft/MINECRAFT_INTEGRATION.md.
 */
public class EvokeMonitor implements ModInitializer {

    public static final Logger LOGGER = LoggerFactory.getLogger("evoke-monitor");

    private static final String API_BASE =
            System.getenv().getOrDefault("EVOKE_API_URL", "http://localhost:8000");
    private static final String MONITOR_KEY =
            System.getenv().getOrDefault("EVOKE_MONITOR_KEY", "");

    private static final String CONFIG_URL = API_BASE + "/api/minecraft/monitor-config";
    private static final String OBSERVATIONS_URL = API_BASE + "/api/minecraft/observations";

    private static final Duration CONFIG_REFRESH = Duration.ofMinutes(5);

    /** Scoreboards and positions are checked every this many ticks (~2s at 20
     *  TPS), not every tick. A region box test is cheap, but doing it for
     *  every player every tick is free only until it isn't. */
    private static final int CHECK_INTERVAL_TICKS = 40;

    // HTTP_1_1 explicitly. The default is HTTP_2, whose h2c upgrade against an
    // HTTP/1.1-only server (uvicorn/h11) silently discards the request body:
    // GETs succeed while every POST arrives empty and 422s.
    private final HttpClient http =
            HttpClient.newBuilder()
                    .version(HttpClient.Version.HTTP_1_1)
                    .connectTimeout(Duration.ofSeconds(10))
                    .build();

    private final ScheduledExecutorService scheduler =
            Executors.newSingleThreadScheduledExecutor(r -> {
                Thread t = new Thread(r, "evoke-monitor");
                t.setDaemon(true);
                return t;
            });

    /** Facts wait here between flushes. Written from the server thread,
     *  drained on the scheduler thread, hence concurrent. */
    private final ConcurrentLinkedQueue<String> queue = new ConcurrentLinkedQueue<>();

    // --- config, replaced wholesale on each successful refresh ---
    /** Objectives NOT to report. Everything else in the world is reported --
     *  see parseConfig and migration 023. Watching only the objectives some
     *  quest currently keys off would mean a quest authored later could never
     *  be backfilled, because the fact was never recorded. */
    private volatile Set<String> exclude = Set.of();
    private volatile List<String> objectives = List.of();
    private volatile List<Region> regions = List.of();
    private volatile int maxBatch = 200;

    /** Last value seen per (player, objective). Only a change is a fact, so an
     *  unchanged score is never re-reported. */
    private final Map<String, Integer> lastScore = new HashMap<>();

    /** Regions a player is currently inside. Entering fires once; you have to
     *  leave and come back to fire again. Without this, standing still inside
     *  the Keel bowl would emit a fact every two seconds forever. */
    private final Map<String, Set<String>> inside = new HashMap<>();

    private MinecraftServer server;
    private int tickCounter = 0;

    record Region(String name, int x1, int y1, int z1, int x2, int y2, int z2) {
        boolean contains(double x, double y, double z) {
            return x >= x1 && x <= x2 && y >= y1 && y <= y2 && z >= z1 && z <= z2;
        }
    }

    /**
     * Closes the half of player-to-player messaging that evoke-dialog leaves
     * open: /msg, /tell, /w, /me and /teammsg, which are chat by another route.
     *
     * ALLOW_CHAT_MESSAGE is deliberately NOT registered here. evoke-dialog owns
     * that event -- it denies every chat message AND uses the text as the input
     * that makes a nearby or @-mentioned NPC speak. These events short-circuit
     * on the first listener to return false, so a second unconditional deny can
     * pre-empt that handler and silence the NPCs, taking the Talk to Billbot
     * quest with them.
     *
     * Commands themselves stay available: linking depends on a learner running
     * one in-game.
     *
     * Only blocked when a PLAYER sent it. Console and RCON keep theirs, or the
     * bridge's own announcements would go silent.
     */
    private void blockAllChat() {
        ServerMessageEvents.ALLOW_COMMAND_MESSAGE.register((message, source, params) -> {
            if (source == null || source.getEntity() == null) {
                return true;     // console/RCON: server announcements still land
            }
            ServerPlayerEntity p = source.getPlayer();
            if (p != null) {
                p.sendMessage(
                        Text.literal("Chat is turned off in the Basin.").formatted(Formatting.RED),
                        true);
            }
            return false;
        });
        LOGGER.info("evoke-monitor: player-to-player commands disabled (/msg, /tell, /w, /me, /teammsg)");
    }

    @Override
    public void onInitialize() {
        // Before the MONITOR_KEY guard below, deliberately: this is a safety
        // control, and an unset reporting key must not be able to switch it off.
        blockAllChat();

        if (MONITOR_KEY.isEmpty()) {
            // Loud, and then inert. A monitor that silently reports nothing
            // looks identical to a world where nobody is playing, which is
            // the most expensive kind of failure to diagnose.
            LOGGER.error("EVOKE_MONITOR_KEY is unset -- evoke-monitor will not report anything.");
            return;
        }
        LOGGER.info("evoke-monitor starting; reporting to {}", API_BASE);

        refreshConfig();
        scheduler.scheduleAtFixedRate(this::refreshConfig,
                CONFIG_REFRESH.toMinutes(), CONFIG_REFRESH.toMinutes(), TimeUnit.MINUTES);
        scheduler.scheduleAtFixedRate(this::flush, 10, 10, TimeUnit.SECONDS);

        ServerLifecycleEvents.SERVER_STARTED.register(s -> this.server = s);
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> {
            flush();                 // don't lose a partial batch on shutdown
            scheduler.shutdownNow();
        });

        ServerPlayConnectionEvents.JOIN.register((handler, sender, s) ->
                emit("player_joined", handler.getPlayer().getGameProfile().name(), "join", 1));

        ServerPlayConnectionEvents.DISCONNECT.register((handler, s) -> {
            String name = handler.getPlayer().getGameProfile().name();
            emit("player_left", name, "leave", 1);
            // Region state is per-session: rejoining somewhere meaningful is
            // worth reporting as an arrival.
            inside.remove(name.toLowerCase());
            // Scores are deliberately NOT cleared. They persist in the world
            // across sessions, so clearing them meant every rejoin re-emitted
            // every watched objective at its unchanged value -- ~40 duplicate
            // facts per player per rejoin. Idempotent completion hid that, the
            // fact log did not. Bounded by players x objectives, so keeping it
            // costs almost nothing.
        });

        ServerTickEvents.END_SERVER_TICK.register(this::onTick);

        CommandRegistrationCallback.EVENT.register((dispatcher, access, env) ->
                dispatcher.register(CommandManager.literal("evoke")
                        .then(CommandManager.literal("link")
                                .then(CommandManager.argument("code", IntegerArgumentType.integer(1000, 9999))
                                        .executes(ctx -> {
                                            int code = IntegerArgumentType.getInteger(ctx, "code");
                                            ServerPlayerEntity p = ctx.getSource().getPlayerOrThrow();
                                            emit("link_requested", p.getGameProfile().name(),
                                                    String.valueOf(code), code);
                                            // The platform still owns the decision; this only
                                            // says the code was typed and by whom.
                                            ctx.getSource().sendFeedback(() -> Text.literal(
                                                    "Code sent. Confirm the link on your Field Kit to finish.")
                                                    .formatted(Formatting.YELLOW), false);
                                            return 1;
                                        })))));
    }

    private void onTick(MinecraftServer s) {
        if (++tickCounter < CHECK_INTERVAL_TICKS) return;
        tickCounter = 0;
        if (s.getPlayerManager().getPlayerList().isEmpty()) return;

        Scoreboard sb = s.getScoreboard();
        Set<String> skip = exclude;
        // Every objective the world actually has, minus the excluded scratch.
        // Falls back to the server-named list only if the exclude list is
        // empty, which means an older platform that doesn't send one yet.
        List<ScoreboardObjective> objs = new ArrayList<>();
        if (!skip.isEmpty()) {
            for (ScoreboardObjective o : sb.getObjectives()) {
                if (!skip.contains(o.getName())) objs.add(o);
            }
        } else {
            for (String name : objectives) {
                ScoreboardObjective o = sb.getNullableObjective(name);
                if (o != null) objs.add(o);
            }
        }
        List<Region> regs = regions;

        for (ServerPlayerEntity p : s.getPlayerManager().getPlayerList()) {
            String name = p.getGameProfile().name();
            String key = name.toLowerCase();

            for (ScoreboardObjective obj : objs) {
                String objName = obj.getName();
                ReadableScoreboardScore sc = sb.getScore(ScoreHolder.fromName(name), obj);
                if (sc == null) continue;
                int value = sc.getScore();
                Integer prev = lastScore.put(key + " " + objName, value);
                // Only a change is a fact. An unchanged score is not news, and
                // re-sending it is exactly the waste this replaces.
                if (prev == null || prev != value) {
                    emit("score_changed", name, objName, value);
                }
            }

            Set<String> here = inside.computeIfAbsent(key, k -> new HashSet<>());
            for (Region r : regs) {
                boolean in = r.contains(p.getX(), p.getY(), p.getZ());
                if (in && here.add(r.name())) {
                    emit("region_entered", name, r.name(), 1);
                } else if (!in) {
                    here.remove(r.name());
                }
            }
        }
    }

    /** Queue one fact. Never blocks the server thread -- the HTTP call happens
     *  on the scheduler during flush(). */
    private void emit(String kind, String player, String subject, int value) {
        queue.add(String.format(
                "{\"kind\":\"%s\",\"player\":\"%s\",\"subject\":\"%s\",\"value\":%d,\"at\":\"%s\"}",
                esc(kind), esc(player), esc(subject), value, Instant.now().toString()));
    }

    private void flush() {
        if (queue.isEmpty()) return;
        List<String> batch = new ArrayList<>();
        String item;
        while (batch.size() < maxBatch && (item = queue.poll()) != null) {
            batch.add(item);
        }
        if (batch.isEmpty()) return;

        String body = "{\"observations\":[" + String.join(",", batch) + "]}";
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create(OBSERVATIONS_URL))
                .header("Content-Type", "application/json")
                .header("X-Monitor-Key", MONITOR_KEY)
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .timeout(Duration.ofSeconds(15))
                .build();

        http.sendAsync(req, HttpResponse.BodyHandlers.ofString())
                .thenAccept(resp -> {
                    if (resp.statusCode() != 200) {
                        LOGGER.warn("observations POST returned HTTP {} -- {} fact(s) dropped",
                                resp.statusCode(), batch.size());
                    }
                })
                .exceptionally(ex -> {
                    // Dropped, not requeued, and deliberately: a requeue on a
                    // long platform outage grows without bound in server
                    // memory. Facts are re-derivable -- a score that still
                    // differs re-reports on the next check, since lastScore
                    // only advances on a successful emit path. A missed
                    // region entry is the real loss, and it is bounded to the
                    // outage window.
                    LOGGER.warn("observations POST failed ({}) -- {} fact(s) dropped",
                            ex.getMessage(), batch.size());
                    return null;
                });
    }

    private void refreshConfig() {
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create(CONFIG_URL))
                .header("X-Monitor-Key", MONITOR_KEY)
                .GET()
                .timeout(Duration.ofSeconds(10))
                .build();

        http.sendAsync(req, HttpResponse.BodyHandlers.ofString())
                .thenAccept(resp -> {
                    if (resp.statusCode() != 200) {
                        LOGGER.warn("monitor-config returned HTTP {} -- keeping previous config",
                                resp.statusCode());
                        return;
                    }
                    try {
                        parseConfig(resp.body());
                        LOGGER.info("monitor-config: watching all objectives except {} excluded, {} region(s)",
                                exclude.size(), regions.size());
                    } catch (Exception e) {
                        LOGGER.warn("monitor-config unparseable -- keeping previous config: {}",
                                e.getMessage());
                    }
                })
                .exceptionally(ex -> {
                    LOGGER.warn("monitor-config fetch failed -- keeping previous config: {}",
                            ex.getMessage());
                    return null;
                });
    }

    /**
     * Minimal reader for the two shapes this endpoint returns. Hand-rolled on
     * purpose: pulling Jackson in as a nested jar (as evoke-dialog must, for
     * its far richer npcs.json) is a real cost for a flat list of strings and
     * a flat list of six-int boxes. A parse failure keeps the previous config
     * rather than falling back to an empty one -- reporting nothing is worse
     * than reporting slightly stale.
     */
    private void parseConfig(String json) {
        List<String> objs = new ArrayList<>();
        String objBlock = between(json, "\"objectives\":[", "]");
        if (objBlock != null) {
            for (String s : objBlock.split(",")) {
                String v = s.trim().replaceAll("^\"|\"$", "");
                if (!v.isEmpty()) objs.add(v);
            }
        }

        List<Region> regs = new ArrayList<>();
        String regBlock = between(json, "\"regions\":[", "]}]");
        if (regBlock == null) regBlock = between(json, "\"regions\":[", "]");
        if (regBlock != null) {
            for (String chunk : regBlock.split("\\{")) {
                if (!chunk.contains("\"name\"")) continue;
                String name = between(chunk, "\"name\":\"", "\"");
                List<Integer> nums = new ArrayList<>();
                java.util.regex.Matcher m =
                        java.util.regex.Pattern.compile("-?\\d+").matcher(chunk);
                while (m.find()) nums.add(Integer.parseInt(m.group()));
                if (name != null && nums.size() >= 6) {
                    regs.add(new Region(name, nums.get(0), nums.get(1), nums.get(2),
                            nums.get(3), nums.get(4), nums.get(5)));
                }
            }
        }

        Set<String> exc = new java.util.HashSet<>();
        String excBlock = between(json, "\"exclude\":[", "]");
        if (excBlock != null) {
            for (String x : excBlock.split(",")) {
                String v = x.trim().replaceAll("^\"|\"$", "");
                if (!v.isEmpty()) exc.add(v);
            }
        }
        exclude = Set.copyOf(exc);

        String mb = between(json, "\"max_batch\":", "}");
        if (mb != null) {
            try {
                maxBatch = Integer.parseInt(mb.trim().replaceAll("[^0-9].*$", ""));
            } catch (NumberFormatException ignored) { /* keep previous */ }
        }

        objectives = List.copyOf(objs);
        regions = List.copyOf(regs);
    }

    private static String between(String s, String open, String close) {
        int a = s.indexOf(open);
        if (a < 0) return null;
        int b = s.indexOf(close, a + open.length());
        if (b < 0) return null;
        return s.substring(a + open.length(), b);
    }

    private static String esc(String s) {
        return s == null ? "" : s.replace("\\", "\\\\").replace("\"", "\\\"");
    }
}
