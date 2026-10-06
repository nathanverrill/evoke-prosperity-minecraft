package com.evoke.monitor;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Closes the half of player-to-player messaging that evoke-dialog leaves
 * open: /msg, /tell, /w, /me and /teammsg, which are chat by another route.
 *
 * This is the standalone build: the platform-reporting half (scoreboard
 * observation, region facts, the /evoke link command) lives only in the
 * evoke-prosperity repo's copy of this mod. Here the mod is the whisper
 * kill and nothing else -- no HTTP, no env vars, no configuration.
 *
 * ALLOW_CHAT_MESSAGE is deliberately NOT registered here. evoke-dialog owns
 * that event -- it denies every chat message AND uses the text as the input
 * that makes a nearby or @-mentioned NPC speak. These events short-circuit
 * on the first listener to return false, so a second unconditional deny can
 * pre-empt that handler and silence the NPCs.
 *
 * Only blocked when a PLAYER sent it. Console and RCON keep theirs, or
 * server announcements would go silent.
 */
public class EvokeMonitor implements ModInitializer {

    public static final Logger LOGGER = LoggerFactory.getLogger("evoke-monitor");

    @Override
    public void onInitialize() {
        ServerMessageEvents.ALLOW_COMMAND_MESSAGE.register((message, source, params) -> {
            if (source == null || source.getEntity() == null) {
                return true;     // console/RCON: server announcements still land
            }
            ServerPlayer p = source.getPlayer();
            if (p != null) {
                p.sendOverlayMessage(
                        Component.literal("Chat is turned off in the Basin.").withStyle(ChatFormatting.RED));
            }
            return false;
        });
        LOGGER.info("evoke-monitor: player-to-player commands disabled (/msg, /tell, /w, /me, /teammsg)");
    }
}
