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
import java.nio.file.Files;
import java.nio.file.Path;

import java.util.Iterator;
import java.util.List;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Prosperity's in-world dialogue system: staged, non-AI lines for every
 * named NPC. This is the standalone build -- everything comes from two
 * JSON files on the server, nothing is fetched from anywhere:
 *
 *   config/billbot/npcs.json       who exists, where they stand, range
 *   config/billbot/npc_lines.json  what they say (greeting + rotation)
 *
 * (The platform-connected variant, which refreshes both from a web API
 * on a timer, lives only in the evoke-prosperity repo's copy.)
 *
 * Two jobs:
 *  1. Ordinary player-to-player chat is blocked entirely (safety
 *     decision). "@name <anything>" or plain chat within an NPC's range
 *     triggers that NPC's staged line -- the text typed is otherwise
 *     ignored; there is nothing left to send it to.
 *  2. NPC speech: a one-time greeting per player, then rotating lines
 *     with no back-to-back repeats.
 *
 * The in-narrative frame: the Basin's open comm towers went dark when
 * Alpha Dynamics pulled out, so players can't shout across the world at
 * each other anymore.
 */
public class ProsperityDialog implements ModInitializer {

public static final String MOD_ID = "evoke-dialog";
public static final Logger LOGGER =
        LoggerFactory.getLogger(MOD_ID);

private static MinecraftServer SERVER;

private static final ObjectMapper MAPPER =
        new ObjectMapper();

// "<playerUUID>|<npcName>" -> true once that player has heard this NPC's
// one-time greeting. In-memory only, deliberately -- resets on restart.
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

private static volatile Map<String, NpcConfig> NPCS =
        new LinkedHashMap<>();

private record NpcConfig(
        String name, Double x, Double y, Double z, double range
) {
    boolean hasLocation() {
        return x != null && y != null && z != null;
    }
}

@Override
public void onInitialize() {

    LOGGER.info("ProsperityDialog initialized -- player chat disabled; NPC roster and lines from config files");

    NPCS = loadNpcConfigs();
    LOGGER.info("Loaded {} NPC(s): {}", NPCS.size(), NPCS.keySet());
    for (NpcConfig npc : NPCS.values()) {
        LOGGER.info("  - {}: location={} range={}", npc.name(),
                npc.hasLocation() ? String.format("(%.0f,%.0f,%.0f)", npc.x(), npc.y(), npc.z()) : "none (mention-only)",
                npc.range());
    }
    loadLines();

    ServerLifecycleEvents.SERVER_STARTED.register(
            server -> SERVER = server
    );

    ServerMessageEvents.ALLOW_CHAT_MESSAGE.register(
            (message, player, params) -> {

                String rawMessage = message.signedContent();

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

/** Closest in-range NPC to the player, or null if none are close enough. */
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
 *  withdrawal) -- explains in-narrative why this doesn't reach anyone. */
private void denyWithReminder(ServerPlayer player) {
    player.sendSystemMessage(
            Component.literal("[Signal] ")
                    .withStyle(ChatFormatting.DARK_GRAY)
                    .append(
                            Component.literal("Open comms are down out here -- have been since the old towers went dark.")
                                    .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC)
                    )
    );
}

private void speakStagedLine(ServerPlayer player, NpcConfig npc) {
    String displayName = capitalize(npc.name());
    NpcLines lines = LINES.get(npc.name());

    if (lines == null || (lines.greeting() == null && lines.lines().isEmpty())) {
        LOGGER.warn("No lines for NPC '{}' -- check config/billbot/npc_lines.json", npc.name());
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

/** Bump a per-NPC scoreboard when a staged line speaks. Local state only;
 *  anything in-world (sandbox_hints, a future quest pack) can read it. */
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

/** config/billbot/npc_lines.json: {"jim":{"greeting":"...","lines":["..."]}} */
private void loadLines() {
    Path path = FabricLoader.getInstance().getConfigDir().resolve("billbot").resolve("npc_lines.json");
    if (!Files.exists(path)) {
        LOGGER.warn("no npc_lines.json -- NPCs will be silent (chat stays blocked regardless)");
        return;
    }
    try {
        JsonNode root = MAPPER.readTree(Files.readString(path));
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
        LINES = parsed;
        LOGGER.info("Loaded lines for {} NPC(s) from npc_lines.json", parsed.size());
    } catch (IOException e) {
        LOGGER.error("failed to read npc_lines.json -- NPCs will be silent", e);
    }
}

/** config/billbot/npcs.json: [{"name":"jim","x":-140,"y":66,"z":170,"range":5}, ...]
 *  x/y/z/range optional -- an NPC without a location only answers @-mentions. */
private Map<String, NpcConfig> loadNpcConfigs() {
    Map<String, NpcConfig> result = new LinkedHashMap<>();
    Path configPath = FabricLoader.getInstance().getConfigDir().resolve("billbot").resolve("npcs.json");

    if (Files.exists(configPath)) {
        try {
            JsonNode root = MAPPER.readTree(Files.readString(configPath));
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
