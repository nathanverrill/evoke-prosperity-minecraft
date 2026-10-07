#!/bin/bash
set -euo pipefail

# Fabric resolves mods/ and reads server.properties/eula.txt relative to the
# process's working directory (the "game directory"), not relative to wherever
# fabric-server-launch.jar lives. So the working directory has to BE the
# persistent volume, and mods/ (image content, not runtime state) gets
# symlinked in fresh on every boot rather than copied — that way an image
# rebuild (new mod version) takes effect on restart without touching the world.
WORLD_DATA=/server/world-data
LEVEL_NAME="${LEVEL_NAME:-world}"

if [ "${EULA:-false}" != "true" ]; then
  echo "Set EULA=true (https://account.mojang.com/documents/minecraft_eula) to run this server." >&2
  exit 1
fi

mkdir -p "$WORLD_DATA"
cd "$WORLD_DATA"

echo "eula=true" > eula.txt

# mods/ is always the image's current content — never copied into the volume,
# so it can't go stale across image rebuilds.
rm -rf mods
ln -s /server/mods mods

# The world itself persists across restarts and image rebuilds; only seed it
# from the image's baked-in world-seed/ the first time the volume is empty.
# Test for a real world (level.dat), NOT merely a non-empty directory:
# world-seed/ always contains a committed README.md explaining what belongs
# there, so `ls -A` is never empty and the old check always fired. With the
# real world present that was harmless (it copied the world plus a stray
# README). With the world moved out to ~/evoke-prosperity-files (2026-07-29)
# it would seed a world directory containing nothing but README.md, which
# defeats the documented fallback to vanilla generation.
if [ ! -d "$LEVEL_NAME" ] && [ -f /server/world-seed/level.dat ]; then
  echo "No existing '$LEVEL_NAME' world in the volume; seeding from baked-in world-seed/"
  mkdir -p "$LEVEL_NAME"
  cp -r /server/world-seed/. "$LEVEL_NAME/"
fi

# Datapacks are project content (this repo), not world state — sync fresh on
# every boot so a datapack fix ships without touching the world itself.
# rm -rf + cp (not a plain additive cp -r) so a datapack removed from the
# repo (e.g. replaced by a rewrite) actually disappears from the world
# too, instead of the stale copy silently staying active forever.
# SKIP_DATAPACKS=true (exploration instances) still clears the world's
# datapacks dir — a world copied from the live server carries its packs
# along inside the save, and they'd silently stay active — it only skips
# the copy-in of the repo's packs.
rm -rf "$LEVEL_NAME/datapacks"
# Per-world pack list (datapack-sets/<level>.txt): a world that already carries
# a mechanic as command blocks (true_oasis: coinflip, gauntlet, factory, shops,
# Oasis lift...) must not also get the datapack rebuild of it, or both fire.
# A listed pack is taken from datapack-overlays/<level>/<pack> when that exists
# (a world-specific variant), else from the shared set. No list = every pack.
if [ "${SKIP_DATAPACKS:-false}" != "true" ]; then
  mkdir -p "$LEVEL_NAME/datapacks"
  SET_FILE="/server/datapack-sets/${LEVEL_NAME}.txt"
  if [ -f "$SET_FILE" ]; then
    while IFS= read -r pack || [ -n "$pack" ]; do
      case "$pack" in ""|"#"*) continue;; esac
      src="/server/datapack-overlays/${LEVEL_NAME}/${pack}"
      [ -d "$src" ] || src="/server/world-datapacks/${pack}"
      [ -d "$src" ] || { echo "datapack set ${LEVEL_NAME}: no pack named '${pack}'" >&2; exit 1; }
      cp -r "$src" "$LEVEL_NAME/datapacks/${pack}"
    done < "$SET_FILE"
    echo "Datapacks for ${LEVEL_NAME} from ${SET_FILE}: $(ls "$LEVEL_NAME/datapacks" | tr '\n' ' ')"
  else
    cp -r /server/world-datapacks/. "$LEVEL_NAME/datapacks/"
  fi
fi

# Mod config (e.g. billbot's config/billbot/npcs.json) is also project
# content, not world state -- Fabric reads config/ relative to this working
# directory ($WORLD_DATA), not /server/config where the image bakes it in,
# so it has to be synced here the same way datapacks are, every boot.
# Geyser's config.yml (generated further below, persists across boots) and
# Floodgate's key.pem live under config/ too -- only remove what the image
# actually ships (billbot/), not the whole directory.
rm -rf config/billbot
mkdir -p config
cp -r /server/config/. config/

# The whitelist that ships with a deployment: a starting roster, seeded ONLY
# when the server has none of its own. Access is administered live after that
# -- the admin page and minecraft/tools/whitelist.py both write the server's
# own whitelist.json -- and copying the source over it on every boot would
# silently undo every one of those changes on the next restart.
#
# whitelist.json lives in the game dir root, NOT in the world save, so this
# never touches world data.
if [ -f /server/whitelist-source/whitelist.json ] && [ ! -s whitelist.json ]; then
  cp /server/whitelist-source/whitelist.json whitelist.json
  echo "Seeded whitelist from whitelist-source (server had none)."
fi

# server.properties is config, not state — regenerated from the template on
# every boot from env vars, never hand-edited on disk.
# The gamemode/difficulty/command-block defaults are the vanilla defaults
# this template always produced implicitly (no line = survival/easy/false)
# — overriding them is what makes an exploration instance (see
# docs/minecraft/MINECRAFT_GAME_REFERENCE.md §11).
# enforce-secure-profile follows ONLINE_MODE unless overridden. Clients show
# "Chat messages can't be verified" on join whenever the server does not
# enforce signed profiles; under offline mode no player has a key to sign
# with, so enforcing would refuse every join. Under online mode Java players
# sign with Mojang keys and Bedrock players arrive through Floodgate.
sed \
  -e "s|__LEVEL_NAME__|${LEVEL_NAME}|g" \
  -e "s|__MOTD__|${MOTD:-EVOKE Prosperity - Basin Simulation}|g" \
  -e "s|__RCON_PASSWORD__|${RCON_PASSWORD:?RCON_PASSWORD must be set}|g" \
  -e "s|__MAX_PLAYERS__|${MAX_PLAYERS:-40}|g" \
  -e "s|__GAMEMODE__|${GAMEMODE:-survival}|g" \
  -e "s|__FORCE_GAMEMODE__|${FORCE_GAMEMODE:-false}|g" \
  -e "s|__DIFFICULTY__|${DIFFICULTY:-easy}|g" \
  -e "s|__ENABLE_COMMAND_BLOCK__|${ENABLE_COMMAND_BLOCK:-false}|g" \
  -e "s|__PVP__|${PVP:-false}|g" \
  -e "s|__ALLOW_NETHER__|${ALLOW_NETHER:-false}|g" \
  -e "s|__SPAWN_PROTECTION__|${SPAWN_PROTECTION:-16}|g" \
  -e "s|__VIEW_DISTANCE__|${VIEW_DISTANCE:-10}|g" \
  -e "s|__ONLINE_MODE__|${ONLINE_MODE:-false}|g" \
  -e "s|__ENFORCE_SECURE_PROFILE__|${ENFORCE_SECURE_PROFILE:-${ONLINE_MODE:-false}}|g" \
  -e "s|__WHITE_LIST__|${WHITE_LIST:-false}|g" \
  -e "s|__ENFORCE_WHITELIST__|${ENFORCE_WHITELIST:-false}|g" \
  -e "s|__PAUSE_WHEN_EMPTY_SECONDS__|${PAUSE_WHEN_EMPTY_SECONDS:-60}|g" \
  /server/server.properties.template > server.properties

# Geyser's config. The path is Geyser-Fabric's own -- config/config.yml is a
# different file that this platform never reads, and Geyser silently falls back
# to its generated default of auth-type: online, where a Bedrock player is
# asked for JAVA credentials and cannot join with an Xbox account alone.
#
# GEYSER_AUTH_TYPE picks how Bedrock players are authenticated:
#   floodgate -- Xbox Live, via the Floodgate mod. Required if the Java server
#                runs online-mode=true, and the only setting under which a
#                Bedrock player's identity means anything.
#   offline   -- no authentication. A headless Bedrock client can connect,
#                which is the only way to test this path automatically; it also
#                means nothing on either edition proves who a player is, and
#                the whitelist is the whole gate.
# Keep it in step with ONLINE_MODE: online-mode=true with auth-type offline
# locks Bedrock players out.
#
# The Floodgate key is picked up automatically because Floodgate runs as a mod
# on this same server; floodgate-key-file stays at Geyser's default.
#
# Templated only if missing, so Geyser's own runtime edits survive a restart.
mkdir -p config/Geyser-Fabric
[ "${ONLINE_MODE:-false}" = "true" ] && GEYSER_AUTH_DEFAULT=floodgate || GEYSER_AUTH_DEFAULT=offline
if [ ! -f config/Geyser-Fabric/config.yml ]; then
  cat > config/Geyser-Fabric/config.yml <<EOF
bedrock:
  address: 0.0.0.0
  port: 19132
  clone-remote-port: false
remote:
  address: 127.0.0.1
  port: 25565
  auth-type: ${GEYSER_AUTH_TYPE:-$GEYSER_AUTH_DEFAULT}
  use-proxy-protocol: false
floodgate-key-file: key.pem
EOF
fi

exec java -Xmx${JAVA_MAX_MEMORY:-4G} -jar /server/fabric-server-launch.jar nogui
