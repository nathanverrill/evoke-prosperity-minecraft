# #pump (story_state): remaining steps of the pump show; 0 = resting.
scoreboard objectives add story_state dummy
scoreboard players set #ten story_state 10
forceload add -97 -72
forceload add -100 180
function story:pump_end
schedule function story:tick 2t replace
