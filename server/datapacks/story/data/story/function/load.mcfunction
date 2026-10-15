# #pump / #plant / #valve / #final (story_state): remaining steps of each show; 0 = resting.
scoreboard objectives add story_state dummy
# Adrian's Watch: ticks held while crouching, and the cooldown after a restart
scoreboard objectives add watch_hold dummy
scoreboard objectives add watch_cd dummy
# a first join lands in the Keel market, not at the save's old world spawn
setworldspawn -101 65 232
gamerule respawn_radius 0
scoreboard players set #ten story_state 10
forceload add -97 -72
forceload add -100 180
forceload add 44 72 73 94
forceload add 78 996 95 1014
forceload add 529 269 561 301
function story:pump_end
function story:plant_end
function story:valve_end
function story:final_end
schedule function story:tick 2t replace
