# Sandbox variant of billbot_hints: same kiosk button, hints point at the
# world instead of the retired economy. Objectives are position-flag
# driven only -- no bridge, no platform, nothing external writes them.
scoreboard objectives add mineEntranceVisited dummy
scoreboard objectives add cavernVisited dummy
scoreboard objectives add saltVisited dummy
scoreboard objectives add summitVisited dummy
scoreboard objectives add bb2_rng dummy
scoreboard players set #three bb2_rng 3
schedule function sandbox_hints:tick 2t replace
