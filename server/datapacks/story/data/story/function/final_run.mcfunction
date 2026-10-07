# one finale step (every 2 ticks while #final > 0)
scoreboard players remove #final story_state 1
execute store result score #final_b story_state run scoreboard players get #final story_state
scoreboard players set #final_m story_state 48
scoreboard players operation #final_b story_state %= #final_m story_state
execute if score #final_b story_state matches 0 run function story:final/fw_0
execute if score #final_b story_state matches 8 run function story:final/fw_1
execute if score #final_b story_state matches 16 run function story:final/fw_2
execute if score #final_b story_state matches 24 run function story:final/fw_3
execute if score #final_b story_state matches 32 run function story:final/fw_4
execute if score #final_b story_state matches 40 run function story:final/fw_5
particle minecraft:falling_water 545.5 76 285.5 0.7 6 0.7 0 60 force
particle minecraft:splash 545.5 69.5 285.5 1.2 0.3 1.2 0.6 50 force
particle minecraft:cloud 545.5 72 285.5 1 2 1 0.02 6 force
execute if score #final story_state matches ..0 run function story:final_end
