# billbot_hints: the "Ring to call Bill" button at the Keel kiosk becomes a
# per-player "what do I do next" prompt. Reads the same objectives the quest
# rules use (docs/minecraft/MINECRAFT_INTEGRATION.md "Quest rules"), so Bill
# and the platform agree on what counts as done.
#
# Objectives created here so the checks never fail on a fresh scoreboard:
# `linked` is written by the bridge when a Field Kit link is confirmed
# (handle_minecraft_linked); talked_billbot by evoke-dialog; the *Visited /
# keelExplored ones by basin_qol; gotCoal by the mines; coalSold and
# ticketBought by the bridge's ticket office loop. Adding an objective that
# already exists is a harmless no-op inside a function.
scoreboard objectives add linked dummy
scoreboard objectives add talked_billbot dummy
scoreboard objectives add keelExplored dummy
scoreboard objectives add pickaxeStationVisited dummy
scoreboard objectives add mineEntranceVisited dummy
scoreboard objectives add gotCoal dummy
scoreboard objectives add coalSold dummy
scoreboard objectives add ticketBought dummy
# Same self-scheduling tick pattern as basin_qol: tick tags only arm on a
# real boot, and `schedule ... replace` keeps exactly one loop alive.
schedule function billbot_hints:tick 2t replace
