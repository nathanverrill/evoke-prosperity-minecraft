package com.evoke.dialog;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.world.scores.Scoreboard;
import net.minecraft.world.scores.criteria.ObjectiveCriteria;
import net.minecraft.world.scores.Objective;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.ChatFormatting;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.JsonNode;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;

import java.util.Iterator;
import java.util.List;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * Prosperity's in-world dialogue system: staged, non-AI lines for every
 * named NPC (Jim, Beth, Benjamin, Craig, Billbot). Real conversation with
 * B1llBot lives in Field Kit now (/api/billbot/chat) -- this mod no longer
 * calls an LLM at all. Two jobs:
 *
 *  1. Ordinary player-to-player chat is blocked entirely (safety decision --
 *     see SAFETY.md/GAPS.md). "@name <anything>" or plain chat within an
 *     NPC's range still works, but only to trigger that NPC's staged line
 *     -- the actual text typed is ignored, there's nothing left to send it
 *     to.
 *  2. NPC lines are fetched from the EVOKE web app (GET /api/npc-lines),
 *     not baked into this jar -- editable content without a mod rebuild.
 *     Refreshed on a timer so edits land without a server restart too.
 *
 * The in-narrative frame (per Nathan, 2026-07-17): the Basin's open comm
 * towers went dark when Alpha Dynamics pulled out, so players can't just
 * shout across the world at each other anymore -- but each NPC's first
 * "greeting" line hands the player a personal relay/frequency, in-world
 * justification for why Field Kit can still reach them. Deliberately no
 * hardcoded story year in this file -- Billbot's own persona text (npcs.json,
 * still used for name/location/range) says 2035; don't introduce a
 * conflicting date here.
 */
public class ProsperityDialog implements ModInitializer {

public static final String MOD_ID = "evoke-dialog";
public static final Logger LOGGER =
        LoggerFactory.getLogger(MOD_ID);

private static MinecraftServer SERVER;

private static final ObjectMapper MAPPER =
        new ObjectMapper();

/** Where EVOKE lives, or nowhere. Resolution order: the EVOKE_API_URL
 *  env var (the compose stacks set it); else `api-url` in
 *  config/evoke-dialog.properties (hand-editable on managed hosts with
 *  no env vars); else OFFLINE. Offline mode never opens a connection:
 *  the roster comes from config/billbot/npcs.json and the lines from
 *  config/billbot/npc_lines.json, and chat stays blocked either way.
 *  (2026-10-05 -- the old default was the production ngrok URL, which
 *  made every standalone server phone home. Deliberate change.) */
private static boolean OFFLINE = true;
private static String NPC_LINES_URL = "";
private static String NPC_ROSTER_URL = "";

private static String resolveApiUrl() {
    String url = System.getenv().getOrDefault("EVOKE_API_URL", "").trim();
    if (url.isEmpty()) {
        Path prop = FabricLoader.getInstance().getConfigDir().resolve("evoke-dialog.properties");
        if (Files.exists(prop)) {
            try {
                for (String line : Files.readAllLines(prop)) {
                    line = line.trim();
                    if (line.startsWith("api-url=")) {
                        url = line.substring("api-url=".length()).trim();
                    }
                }
            } catch (IOException e) {
                LOGGER.warn("couldn't read evoke-dialog.properties: {}", e.getMessage());
            }
        }
    }
    return url;
}

private static final Duration REFRESH_INTERVAL =
        Duration.ofMinutes(5);

// "<playerUUID>|<npcName>" -> true once that player has heard this NPC's
// one-time greeting. In-memory only, deliberately -- resets on server
// restart, same as the rest of this mod's runtime state always has.
private static final Set<String> GREETED =
        ConcurrentHashMap.newKeySet();

// "<playerUUID>|<npcName>" -> index of the last rotating line said, so the
// same line doesn't repeat back-to-back for one player.
private static final Map<String, Integer> LAST_LINE_INDEX =
        new ConcurrentHashMap<>();

private static final Random RANDOM = new Random();

private record NpcLines(String greeting, List<String> lines) {}

private static volatile Map<String, NpcLines> LINES =
        Map.of();

// volatile: replaced wholesale on the scheduler thread by refreshNpcRoster,
// read on the server thread on every chat message.
private static volatile Map<String, NpcConfig> NPCS =
        new LinkedHashMap<>();

private record NpcConfig(
        String name, Double x, Double y, Double z, double range
) {
    boolean hasLocation() {
        return x != null && y != null && z != null;
    }
}

// HTTP_1_1 explicitly. Java's HttpClient defaults to HTTP_2, and against an
// HTTP/1.1-only server (uvicorn/h11, which is what EVOKE runs) the h2c
// upgrade silently drops the request body: the npc-lines GET worked while
// every POST arrived with no body at all and was rejected 422. This mod no
// longer POSTs anything (see recordNpcTalked), so only the GETs below use
// this client -- the pin stays because a GET against a future endpoint would
// hit the same trap.
// Found 2026-08-19 when the identical defect showed up in evoke-monitor,
// which was verified against a real server; see
// docs/minecraft/MINECRAFT_BRIDGE_REFACTOR.md.
private final HttpClient httpClient =
        HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)
                .connectTimeout(Duration.ofSeconds(10))
                .build();

private final ScheduledExecutorService scheduler =
        Executors.newSingleThreadScheduledExecutor(r -> {
            Thread t = new Thread(r, "prosperity-dialog-refresh");
            t.setDaemon(true);
            return t;
        });

@Override
public void onInitialize() {

    String apiUrl = resolveApiUrl();
    OFFLINE = apiUrl.isEmpty();
    if (!OFFLINE) {
        NPC_LINES_URL = apiUrl + "/api/npc-lines";
        NPC_ROSTER_URL = apiUrl + "/api/npc-roster";
        LOGGER.info("ProsperityDialog initialized -- player chat disabled, NPC lines served from {}", NPC_LINES_URL);
    } else {
        LOGGER.info("ProsperityDialog initialized -- player chat disabled, OFFLINE mode (no API URL): roster and lines from config files only");
    }

    NPCS = loadNpcConfigs();   // file/default first, so NPCs work even if EVOKE is down
    LOGGER.info("Loaded {} NPC(s): {}", NPCS.size(), NPCS.keySet());
    for (NpcConfig npc : NPCS.values()) {
        LOGGER.info("  - {}: location={} range={}", npc.name(),
                npc.hasLocation() ? String.format("(%.0f,%.0f,%.0f)", npc.x(), npc.y(), npc.z()) : "none (mention-only)",
                npc.range());
    }

    if (OFFLINE) {
        loadOfflineLines();
    } else {
        refreshNpcLines();
        refreshNpcRoster();
        scheduler.scheduleAtFixedRate(
                this::refreshNpcLines,
                REFRESH_INTERVAL.toMinutes(), REFRESH_INTERVAL.toMinutes(), TimeUnit.MINUTES
        );
        // Same cadence as the lines: who an NPC is and where they stand is
        // as editable as what they say (npc_roster / GET /api/npc-roster).
        // The config file stays a valid offline fallback -- loaded above
        // first, so a platform outage can never leave the world with no
        // NPCs at all.
        scheduler.scheduleAtFixedRate(
                this::refreshNpcRoster,
                REFRESH_INTERVAL.toMinutes(), REFRESH_INTERVAL.toMinutes(), TimeUnit.MINUTES
        );
    }

    ServerLifecycleEvents.SERVER_STARTED.register(
            server -> SERVER = server
    );
    ServerLifecycleEvents.SERVER_STOPPING.register(
            server -> scheduler.shutdownNow()
    );

    ServerMessageEvents.ALLOW_CHAT_MESSAGE.register(
            (message, player, params) -> {

                String rawMessage =
                        message.signedContent();

                NpcConfig npc;

                if (rawMessage.startsWith("@")) {
                    int spaceIdx = rawMessage.indexOf(' ');
                    String rawName = (spaceIdx == -1 ? rawMessage.substring(1) : rawMessage.substring(1, spaceIdx))
                            .toLowerCase();
                    npc = NPCS.get(rawName);
                    if (npc == null) {
                        denyWithReminder(player);
                        return false;
                    }
                } else {
                    npc = findNearbyNpc(player);
                    if (npc == null) {
                        // Not an NPC mention and nobody in range -- this
                        // would have been ordinary player-to-player chat.
                        // Blocked, per the safety decision above.
                        denyWithReminder(player);
                        return false;
                    }
                }

                speakStagedLine(player, npc);
                return false;
            }
    );
}

/** Closest in-range NPC to the player, or null if none are close enough.
 *  Ties broken by whichever range is tightest (the more specific spot). */
private NpcConfig findNearbyNpc(ServerPlayer player) {
    NpcConfig best = null;
    double bestDist = Double.MAX_VALUE;
    for (NpcConfig npc : NPCS.values()) {
        if (!npc.hasLocation()) continue;
        double dx = player.getX() - npc.x();
        double dy = player.getY() - npc.y();
        double dz = player.getZ() - npc.z();
        double dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (dist <= npc.range() && dist < bestDist) {
            best = npc;
            bestDist = dist;
        }
    }
    return best;
}

/** Open chat is down in the Basin (comm towers went dark with Alpha's
 *  withdrawal) -- explains in-narrative why this doesn't reach anyone,
 *  and points to the channel that still works. */
private void denyWithReminder(ServerPlayer player) {
    player.sendSystemMessage(
            Component.literal("[Signal] ")
                    .withStyle(ChatFormatting.DARK_GRAY)
                    .append(
                            Component.literal("Open comms are down out here -- have been since the old towers went dark. Your Field Kit still reaches who you need.")
                                    .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC)
                    )
    );
}

private void speakStagedLine(ServerPlayer player, NpcConfig npc) {
    String displayName = capitalize(npc.name());
    NpcLines lines = LINES.get(npc.name());

    if (lines == null || (lines.greeting() == null && lines.lines().isEmpty())) {
        LOGGER.warn("No lines loaded for NPC '{}' -- npc-lines fetch may have failed", npc.name());
        return;
    }

    String key = player.getUUID() + "|" + npc.name();
    String toSay;

    if (lines.greeting() != null && GREETED.add(key)) {
        toSay = lines.greeting();
    } else if (!lines.lines().isEmpty()) {
        toSay = pickRotatingLine(key, lines.lines());
    } else {
        toSay = lines.greeting();
    }

    if (toSay == null) return;

    player.sendSystemMessage(
            Component.literal("[" + displayName + "] ")
                    .withStyle(ChatFormatting.GOLD)
                    .append(
                            Component.literal(toSay)
                                    .withStyle(ChatFormatting.WHITE)
                    )
    );

    recordNpcTalked(player, npc);
}

/** Record that a staged line actually spoke, by bumping a per-NPC scoreboard.
 *  evoke-monitor watches every objective in the world and reports changes, so
 *  this becomes a fact on the platform with no HTTP call of its own.
 *
 *  This replaces a bespoke POST to /api/minecraft/npc-talked (2026-08-19).
 *  That endpoint was this mod's private reporting path: its own unauthenticated
 *  route, its own retry semantics, and -- on the platform side -- its own copy
 *  of the check-then-insert completion logic. All three are now shared with
 *  every other fact the world reports.
 *
 *  It also moves the rule out of code: "talking to Billbot completes Talk to
 *  Billbot" used to be a hardcoded NPC_QUEST_MAP entry in Python. It is now a
 *  mc_quest_triggers row on talked_billbot, editable like any other quest, and
 *  any NPC can back a quest without touching either side.
 *
 *  Incremented rather than set, so the score is a real interaction count.
 *  Safe to emit per talk: these are human-paced, not per-tick. */
private void recordNpcTalked(ServerPlayer player, NpcConfig npc) {
    MinecraftServer server = SERVER;
    if (server == null) return;
    try {
        Scoreboard sb = server.getScoreboard();
        String objName = "talked_" + npc.name();
        Objective obj = sb.getObjective(objName);
        if (obj == null) {
            obj = sb.addObjective(objName, ObjectiveCriteria.DUMMY,
                    Component.literal(objName), ObjectiveCriteria.RenderType.INTEGER, false, null);
        }
        sb.getOrCreatePlayerScore(player, obj).increment();
    } catch (Exception e) {
        // Never let bookkeeping break the conversation the player is having.
        LOGGER.warn("couldn't record npc talk for {}/{}: {}",
                player.getGameProfile().name(), npc.name(), e.getMessage());
    }
}


private String pickRotatingLine(String key, List<String> pool) {
    if (pool.size() == 1) return pool.get(0);
    Integer last = LAST_LINE_INDEX.get(key);
    int next;
    do {
        next = RANDOM.nextInt(pool.size());
    } while (last != null && next == last);
    LAST_LINE_INDEX.put(key, next);
    return pool.get(next);
}

private void refreshNpcLines() {
    HttpRequest request =
            HttpRequest.newBuilder()
                    .uri(URI.create(NPC_LINES_URL))
                    .GET()
                    .timeout(Duration.ofSeconds(10))
                    .build();

    httpClient.sendAsync(request, HttpResponse.BodyHandlers.ofString())
            .thenAccept(response -> {
                if (response.statusCode() != 200) {
                    LOGGER.warn("npc-lines fetch returned HTTP {} -- keeping previous lines", response.statusCode());
                    return;
                }
                try {
                    Map<String, NpcLines> parsed = parseLines(MAPPER.readTree(response.body()));
                    LINES = parsed;
                    LOGGER.info("Refreshed npc-lines: {} NPC(s)", parsed.size());
                } catch (Exception e) {
                    LOGGER.error("Failed parsing npc-lines response -- keeping previous lines", e);
                }
            })
            .exceptionally(ex -> {
                LOGGER.warn("npc-lines fetch failed ({}) -- keeping previous lines", ex.getMessage());
                return null;
            });
}

/** config/billbot/npcs.json: [{"name":"jim","x":-140,"y":66,"z":170,"range":5}, ...]
 *  x/y/z/range are optional -- an NPC without a location only responds to
 *  @-mentions. character/model fields (if still present from the old AI-
 *  routed config) are ignored now -- lines come from the API instead. */
/** Pull the roster from EVOKE. Same parse as the config file, because the
 *  endpoint deliberately returns the same shape npcs.json always had. A
 *  failed or unparseable fetch keeps whatever roster is already loaded --
 *  never falls back to empty, since an empty roster silently removes every
 *  NPC from the world. */
private void refreshNpcRoster() {
    HttpRequest request =
            HttpRequest.newBuilder()
                    .uri(URI.create(NPC_ROSTER_URL))
                    .GET()
                    .timeout(Duration.ofSeconds(10))
                    .build();

    httpClient.sendAsync(request, HttpResponse.BodyHandlers.ofString())
            .thenAccept(response -> {
                if (response.statusCode() != 200) {
                    LOGGER.warn("npc-roster fetch returned HTTP {} -- keeping previous roster", response.statusCode());
                    return;
                }
                try {
                    Map<String, NpcConfig> parsed = parseNpcRoster(MAPPER.readTree(response.body()));
                    if (parsed.isEmpty()) {
                        LOGGER.warn("npc-roster returned no NPCs -- keeping previous roster");
                        return;
                    }
                    NPCS = parsed;
                    LOGGER.info("npc-roster: {} NPC(s) {}", NPCS.size(), NPCS.keySet());
                } catch (Exception e) {
                    LOGGER.warn("npc-roster unparseable -- keeping previous roster: {}", e.getMessage());
                }
            })
            .exceptionally(ex -> {
                LOGGER.warn("npc-roster fetch failed -- keeping previous roster: {}", ex.getMessage());
                return null;
            });
}

/** One parse for lines, shared by the API fetch and the offline file. */
private static Map<String, NpcLines> parseLines(JsonNode root) {
    Map<String, NpcLines> parsed = new LinkedHashMap<>();
    Iterator<String> names = root.fieldNames();
    while (names.hasNext()) {
        String name = names.next();
        JsonNode entry = root.path(name);
        String greeting = entry.path("greeting").isNull() ? null : entry.path("greeting").asText(null);
        List<String> lines = new ArrayList<>();
        for (JsonNode line : entry.path("lines")) {
            lines.add(line.asText());
        }
        parsed.put(name, new NpcLines(greeting, lines));
    }
    return parsed;
}

/** Offline lines: config/billbot/npc_lines.json, same shape the API
 *  returns. Absent file means silent NPCs -- chat stays blocked
 *  regardless, that deny does not depend on any of this. */
private void loadOfflineLines() {
    Path path = FabricLoader.getInstance().getConfigDir().resolve("billbot").resolve("npc_lines.json");
    if (!Files.exists(path)) {
        LOGGER.info("offline mode: no npc_lines.json -- NPCs will be silent");
        return;
    }
    try {
        LINES = parseLines(MAPPER.readTree(Files.readString(path)));
        LOGGER.info("offline mode: loaded lines for {} NPC(s) from npc_lines.json", LINES.size());
    } catch (IOException e) {
        LOGGER.error("offline mode: failed to read npc_lines.json -- NPCs will be silent", e);
    }
}

/** Shared by the file loader and the API fetch -- one parse, one meaning. */
private Map<String, NpcConfig> parseNpcRoster(JsonNode root) {
    Map<String, NpcConfig> result = new LinkedHashMap<>();
    for (JsonNode entry : root) {
        String name = entry.path("name").asText("").toLowerCase();
        Double x = entry.has("x") ? entry.path("x").asDouble() : null;
        Double y = entry.has("y") ? entry.path("y").asDouble() : null;
        Double z = entry.has("z") ? entry.path("z").asDouble() : null;
        double range = entry.path("range").asDouble(5.0);
        if (!name.isEmpty()) {
            result.put(name, new NpcConfig(name, x, y, z, range));
        }
    }
    return result;
}

private Map<String, NpcConfig> loadNpcConfigs() {
    Map<String, NpcConfig> result = new LinkedHashMap<>();
    Path configPath = FabricLoader.getInstance().getConfigDir().resolve("billbot").resolve("npcs.json");

    if (Files.exists(configPath)) {
        try {
            result.putAll(parseNpcRoster(MAPPER.readTree(Files.readString(configPath))));
        } catch (IOException e) {
            LOGGER.error("Failed to read {}, falling back to default billbot entry", configPath, e);
        }
    }

    if (result.isEmpty()) {
        result.put("billbot", new NpcConfig("billbot", null, null, null, 5.0));
    }

    return result;
}

private static String capitalize(String s) {
    return s.isEmpty() ? s : Character.toUpperCase(s.charAt(0)) + s.substring(1);
}

}
