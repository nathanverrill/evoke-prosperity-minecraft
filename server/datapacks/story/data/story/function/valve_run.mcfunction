# one show step (every 2 ticks while #valve > 0)
scoreboard players remove #valve story_state 1
scoreboard players set #flood story_state 600
scoreboard players operation #flood story_state -= #valve story_state
function story:flood/step
execute store result score #valve_b story_state run scoreboard players get #valve story_state
scoreboard players operation #valve_b story_state %= #ten story_state
execute if score #valve_b story_state matches 0 run playsound minecraft:block.water.ambient master @a 83 140 1008 4 0.6
execute if score #valve_b story_state matches 5 run playsound minecraft:ambient.underwater.loop.additions.rare master @a 83 136 1008 3 0.8
particle minecraft:splash 83.5 136.5 1007.5 1.5 0.2 1.5 0.5 60 force
particle minecraft:cloud 83.5 137 1007.5 1.5 0.5 1.5 0.02 6 force
particle minecraft:bubble_column_up 83.5 130 1007.5 1 3 1 0.1 30 force
execute if score #valve story_state matches ..0 run function story:valve_end
