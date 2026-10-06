package com.evoke.monitor;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.permissions.Permissions;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SignItem;
import net.minecraft.world.item.WritableBookItem;
import net.minecraft.world.level.block.AnvilBlock;
import net.minecraft.world.level.block.SignBlock;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * The one safeguard: ZERO free-text communication and ZERO free-text
 * entry, for a child audience. Fail closed, unconditional, no
 * configuration. NPC dialogue is a datapack (npc_talk) -- buttons and
 * canned tellraw -- so nothing here routes chat anywhere; it only
 * denies.
 *
 * Blocked for non-op players (ops keep everything, for admin work):
 *  - public chat (ALLOW_CHAT_MESSAGE -> false, silently)
 *  - /msg /tell /w /me /teammsg (ALLOW_COMMAND_MESSAGE -> false)
 *  - sign editing and sign placement (any sign/hanging sign)
 *  - book & quill (writable book use never opens its GUI);
 *    reading WRITTEN books stays allowed -- the journal depends on it
 *  - anvils entirely (the rename field is a text box)
 *
 * Console and RCON keep their messages, or server announcements and
 * the story's tellraw broadcasts would go silent.
 */
public class EvokeMonitor implements ModInitializer {

    public static final Logger LOGGER = LoggerFactory.getLogger("evoke-monitor");

    private static boolean exempt(net.minecraft.world.entity.player.Player p) {
        return p.permissions().hasPermission(Permissions.COMMANDS_GAMEMASTER);
    }

    private static void told(net.minecraft.world.entity.player.Player p, String what) {
        if (p instanceof ServerPlayer sp) {
            sp.sendOverlayMessage(Component.literal(what).withStyle(ChatFormatting.RED));
        }
    }

    @Override
    public void onInitialize() {
        // public chat: silent deny
        ServerMessageEvents.ALLOW_CHAT_MESSAGE.register((message, sender, params) -> false);

        // whisper/emote commands: deny with a nudge
        ServerMessageEvents.ALLOW_COMMAND_MESSAGE.register((message, source, params) -> {
            if (source == null || source.getEntity() == null) {
                return true;     // console/RCON announcements still land
            }
            ServerPlayer p = source.getPlayer();
            if (p != null && !exempt(p)) {
                told(p, "Chat is turned off in the Basin.");
                return false;
            }
            return p == null;
        });

        // signs (edit or place) and anvils: deny on block use
        UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
            if (exempt(player)) return InteractionResult.PASS;
            ItemStack held = player.getItemInHand(hand);
            boolean signItem = held.getItem() instanceof SignItem;
            boolean signBlock = level.getBlockState(hit.getBlockPos()).getBlock() instanceof SignBlock;
            boolean anvil = level.getBlockState(hit.getBlockPos()).getBlock() instanceof AnvilBlock;
            if (signItem || signBlock || anvil) {
                if (hand == InteractionHand.MAIN_HAND) {
                    told(player, "Writing is turned off in the Basin.");
                }
                return InteractionResult.FAIL;
            }
            return InteractionResult.PASS;
        });

        // book & quill: never opens
        UseItemCallback.EVENT.register((player, level, hand) -> {
            if (exempt(player)) return InteractionResult.PASS;
            if (player.getItemInHand(hand).getItem() instanceof WritableBookItem) {
                told(player, "Writing is turned off in the Basin.");
                return InteractionResult.FAIL;
            }
            return InteractionResult.PASS;
        });

        LOGGER.info("evoke-monitor: free-text disabled -- chat, whispers, signs, book-and-quill, anvils (ops exempt)");
    }
}
