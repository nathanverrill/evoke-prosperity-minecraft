# #pump / #plant / #valve (story_state): remaining steps of each show; 0 = resting.
scoreboard objectives add story_state dummy
scoreboard players set #ten story_state 10
forceload add -97 -72
forceload add -100 180
forceload add 44 72 73 94
forceload add 78 996 95 1014
function story:pump_end
function story:plant_end
function story:valve_end
schedule function story:tick 2t replace
