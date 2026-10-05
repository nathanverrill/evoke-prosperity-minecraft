# basin_qol: quality-of-life systems ported from the true_oasis lineage
# (the original server's world -- see MINECRAFT_GAME_REFERENCE.md §10.6-7).
#
# The tick loop is self-scheduling (schedule ... replace) instead of a
# #minecraft:tick tag: tick/load tags only arm on a real server boot, not
# on /reload, so a tag-based loop can't be brought live on the running
# Apex server without a restart. This #minecraft:load tag arms the loop at
# every future boot, and `schedule ... replace` guarantees exactly one
# scheduled instance no matter how many times load runs.
# Mailbox objectives: datapack functions cannot call savs-common-economy
# commands (the function parser rejects mod commands at load time -- this
# silently killed the whole tick function until found via the server
# log). The datapack sets these flags; the bridge's economy loop executes
# the actual mod command over RCON and advances the flag.
scoreboard objectives add stipendDue dummy
scoreboard objectives add balanceWipe dummy
# 2026-07-24: backs "Get a Pickaxe"/"Find the Mine"/"Explore Keel" -- tick
# in-engine position-box detection (see tick.mcfunction), replacing an
# earlier bridge-side approach that polled every linked player's
# coordinates over RCON every 15s (minecraft/bridge/bridge.py's
# keel_progress_loop). Same reasoning as stipendDue/balanceWipe above:
# moves detection to tick granularity inside the game engine instead of a
# slow external poll loop. NOT yet live on the running Apex server as of
# this edit -- same "load only arms at a real boot" constraint as
# villagerTalks above, except this one has no RCON-livewire equivalent
# (a whole function body, not a single command) -- needs the updated file
# actually deployed (FTP) and either a real restart or /reload + a manual
# one-shot `function basin_qol:tick` to bootstrap the self-schedule chain.
# The bridge-side keel_progress_loop is deliberately left running until
# that happens, so detection doesn't have a gap in between.
scoreboard objectives add pickaxeStationVisited dummy
scoreboard objectives add mineEntranceVisited dummy
scoreboard objectives add keelExplored dummy
schedule function basin_qol:tick 2t replace
