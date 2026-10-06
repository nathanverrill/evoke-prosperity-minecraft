# Custom Basin Simulation server: Fabric + Geyser + Floodgate + B1llbot mod.
# Replaces itzg/minecraft-server per BUILD_PLAN.md directive #1 — full version
# control instead of itzg's mod-manager machinery.
#
# Pinned to Minecraft 1.21.11 (not 26.2 -- that was tried and reverted the
# same night: no Yarn or official Mojang mappings exist for 26.2 yet, only
# raw unnamed intermediary, which makes compiling/patching any mod against
# it a real reverse-engineering exercise, not a routine rebuild. 1.21.11 is
# also what the live Apex-hosted server actually runs -- this Dockerfile is
# meant to mirror that, not diverge from it):
#   - Fabric loader 0.19.3, installer 1.1.1.
#   - Base image back to eclipse-temurin:21-jre -- 1.21.11 doesn't need
#     Java 25 the way 26.2 did.
#   - Fabric API 0.141.5+1.21.11, Geyser-Fabric 2.9.6-b1133,
#     Floodgate-Fabric 2.2.6-b60 -- the exact versions confirmed working
#     together on the live Apex server.
#   - B1llbot is a real rebuild (v2.0.0), not the old version-gate patch
#     hack: multi-NPC (config/billbot/npcs.json, checked into this repo --
#     Jim/Beth/Benjamin/Craig/Billbot, each with their own persona/model/
#     location/range), talked to via "@name <message>" from anywhere or
#     normal chat within range of that NPC's real in-world spot. No spawned
#     entity, no in-game config GUI. Source:
#     ~/evoke-prosperity-files/minecraft/billbot_simple_chat_plugins/billbot/
#
# Upgrading any of these is a deliberate diff: bump the ARG, re-verify the
# Modrinth game_versions list actually includes the target Minecraft version
# (filtered to the fabric loader specifically) before changing
# MINECRAFT_VERSION, since Geyser/Floodgate support lags new Minecraft
# releases and often publish other-loader builds under the same project.

FROM eclipse-temurin:25-jre AS downloader

ARG MINECRAFT_VERSION=26.2
ARG FABRIC_LOADER_VERSION=0.19.5
ARG FABRIC_INSTALLER_VERSION=1.1.2
ARG FABRIC_API_URL=https://cdn.modrinth.com/data/P7dR8mSH/versions/ewUK83HI/fabric-api-0.161.0%2B26.2.jar
ARG GEYSER_FABRIC_URL=https://cdn.modrinth.com/data/wKkoqHrH/versions/Bk0AyxjP/Geyser-Fabric-2.11.3-b1248.jar
ARG FLOODGATE_FABRIC_URL=https://cdn.modrinth.com/data/bWrNNfkb/versions/urOFTrVX/Floodgate-Fabric-2.2.6-b67.jar
# The original build's economy mod (sign shops, /sell, bank notes) — same
# v1.7.1 for 26.2 (the 1.5.1 era ended at 1.21.x; config compat unverified).
# Restores the mines' "[Admin Shop] Coal" signs and the crafting factory's
# sell shops; shop registrations ship in config/savs-common-economy/shops.json
# (recovered from the original server's config, balances deliberately not
# carried over). Deployed to the live Apex server 2026-07-21.
ARG SAVS_ECONOMY_URL=https://cdn.modrinth.com/data/NFdebgJ8/versions/VK2nMsOt/savs-common-economy-1.7.1-26.2.jar
# Geyser extension: broadcasts the server as an Xbox Live game session so
# console players (no add-server UI) join via the Friends tab. Needs a spare
# Xbox account signed in once at first boot -- the device-code link prints in
# the server log; the token then persists in the volume under
# config/Geyser-Fabric/extensions/MCXboxBroadcast/.
ARG MCXBOX_BROADCAST_URL=https://github.com/MCXboxBroadcast/Broadcaster/releases/download/159/MCXboxBroadcastExtension.jar
# Region protection: yawp -- the mod the original true_oasis build used.
# It sat out the whole 1.21.11 era (which is why basin_qol carries a
# gamemode-flip fallback, now commented out there); 26.x builds exist
# again. Regions are defined per world by command, one time -- see
# builds/sandbox/NOTES.md. Requires Forge Config API Port on Fabric.
ARG YAWP_URL=https://cdn.modrinth.com/data/py6EMmAJ/versions/TYzWu4vF/yawp-26.2-fabric-0.6.3-beta4.jar
ARG FORGE_CONFIG_PORT_URL=https://cdn.modrinth.com/data/ohNO6lps/versions/rSd3GiG8/ForgeConfigAPIPort-v26.2.1-mc26.2.x-Fabric.jar

WORKDIR /downloads
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o fabric-server-launch.jar \
      "https://meta.fabricmc.net/v2/versions/loader/${MINECRAFT_VERSION}/${FABRIC_LOADER_VERSION}/${FABRIC_INSTALLER_VERSION}/server/jar" \
    && curl -fsSL -o mods/fabric-api.jar --create-dirs "${FABRIC_API_URL}" \
    && curl -fsSL -o mods/geyser-fabric.jar "${GEYSER_FABRIC_URL}" \
    && curl -fsSL -o mods/floodgate-fabric.jar "${FLOODGATE_FABRIC_URL}" \
    && curl -fsSL -o mods/savs-common-economy.jar "${SAVS_ECONOMY_URL}" \
    && curl -fsSL -o geyser-extensions/MCXboxBroadcastExtension.jar --create-dirs "${MCXBOX_BROADCAST_URL}" \
    && curl -fsSL -o mods/yawp.jar "${YAWP_URL}" \
    && curl -fsSL -o mods/forge-config-api-port.jar "${FORGE_CONFIG_PORT_URL}" \
    && test -s fabric-server-launch.jar \
    && test -s mods/fabric-api.jar \
    && test -s mods/geyser-fabric.jar \
    && test -s mods/floodgate-fabric.jar \
    && test -s mods/savs-common-economy.jar \
    && test -s geyser-extensions/MCXboxBroadcastExtension.jar \
    && test -s mods/yawp.jar \
    && test -s mods/forge-config-api-port.jar

FROM eclipse-temurin:25-jre

RUN groupadd -r minecraft && useradd -r -g minecraft -m minecraft
WORKDIR /server

COPY --from=downloader /downloads/fabric-server-launch.jar /server/fabric-server-launch.jar
COPY --from=downloader /downloads/mods/ /server/mods/
COPY mods/evoke-dialog-1.0.0.jar /server/mods/evoke-dialog-1.0.0.jar
COPY mods/evoke-monitor-1.0.0.jar /server/mods/evoke-monitor-1.0.0.jar
COPY config/ /server/config/
COPY --from=downloader /downloads/geyser-extensions/ /server/config/Geyser-Fabric/extensions/
COPY datapacks/ /server/world-datapacks/
# The deployment's starting whitelist. Baked in, and seeded into the game dir
# only when the server has none of its own (see entrypoint.sh) -- so a fresh
# volume comes up with the roster and an existing one keeps whatever an admin
# has since changed. Empty by default; real names are gitignored.
COPY whitelist-source/ /server/whitelist-source/
# Per-world datapack lists and world-specific pack variants (see entrypoint.sh).
COPY datapack-sets/ /server/datapack-sets/
COPY datapack-overlays/ /server/datapack-overlays/
COPY server.properties.template /server/server.properties.template
COPY entrypoint.sh /server/entrypoint.sh
# world-seed/ is intentionally NOT baked in with a plain COPY (see
# world-seed/README.md) -- for local/manual use it's populated on the host
# before build and copied in below; this COPY is a no-op if the directory is
# empty, matching the documented "falls back to vanilla generation" behavior.
COPY world-seed/ /server/world-seed/
# world-data must exist and be minecraft-owned in the image layer before VOLUME
# is declared, or a fresh named volume gets created root-owned on first mount
# and the non-root minecraft user can't write into it.
RUN mkdir -p /server/world-data \
    && chmod +x /server/entrypoint.sh \
    && chown -R minecraft:minecraft /server

VOLUME ["/server/world-data"]

# 25565 Java, 19132/udp Bedrock (Geyser), 25575 RCON
EXPOSE 25565 19132/udp 25575

USER minecraft
ENTRYPOINT ["/server/entrypoint.sh"]
