# one show step (every 2 ticks while #plant > 0); #plant_c counts 0.. from the start
scoreboard players set #plant_c story_state 600
scoreboard players operation #plant_c story_state -= #plant story_state
scoreboard players remove #plant story_state 1
scoreboard players set #plant_cycle story_state 96
scoreboard players operation #plant_c story_state %= #plant_cycle story_state
execute if score #plant_c story_state matches 0 run function story:plant/lv_0_on
execute if score #plant_c story_state matches 48 run function story:plant/lv_0_off
execute if score #plant_c story_state matches 3 run function story:plant/lv_1_on
execute if score #plant_c story_state matches 51 run function story:plant/lv_1_off
execute if score #plant_c story_state matches 6 run function story:plant/lv_2_on
execute if score #plant_c story_state matches 54 run function story:plant/lv_2_off
execute if score #plant_c story_state matches 9 run function story:plant/lv_3_on
execute if score #plant_c story_state matches 57 run function story:plant/lv_3_off
execute if score #plant_c story_state matches 12 run function story:plant/lv_4_on
execute if score #plant_c story_state matches 60 run function story:plant/lv_4_off
execute if score #plant_c story_state matches 15 run function story:plant/lv_5_on
execute if score #plant_c story_state matches 63 run function story:plant/lv_5_off
execute if score #plant_c story_state matches 18 run function story:plant/lv_6_on
execute if score #plant_c story_state matches 66 run function story:plant/lv_6_off
execute if score #plant_c story_state matches 21 run function story:plant/lv_7_on
execute if score #plant_c story_state matches 69 run function story:plant/lv_7_off
execute if score #plant_c story_state matches 24 run function story:plant/lv_8_on
execute if score #plant_c story_state matches 72 run function story:plant/lv_8_off
execute if score #plant_c story_state matches 27 run function story:plant/lv_9_on
execute if score #plant_c story_state matches 75 run function story:plant/lv_9_off
execute if score #plant_c story_state matches 30 run function story:plant/lv_10_on
execute if score #plant_c story_state matches 78 run function story:plant/lv_10_off
execute if score #plant_c story_state matches 33 run function story:plant/lv_11_on
execute if score #plant_c story_state matches 81 run function story:plant/lv_11_off
execute if score #plant_c story_state matches 36 run function story:plant/lv_12_on
execute if score #plant_c story_state matches 84 run function story:plant/lv_12_off
execute if score #plant_c story_state matches 39 run function story:plant/lv_13_on
execute if score #plant_c story_state matches 87 run function story:plant/lv_13_off
execute if score #plant_c story_state matches 42 run function story:plant/lv_14_on
execute if score #plant_c story_state matches 90 run function story:plant/lv_14_off
execute if score #plant_c story_state matches 45 run function story:plant/lv_15_on
execute if score #plant_c story_state matches 93 run function story:plant/lv_15_off
execute store result score #plant_b story_state run scoreboard players get #plant story_state
scoreboard players operation #plant_b story_state %= #ten story_state
execute if score #plant_b story_state matches 0 run playsound minecraft:block.copper_bulb.turn_on master @a 58 100 88 4 0.7
execute if score #plant_b story_state matches 5 run playsound minecraft:block.anvil.use master @a 58 100 88 2 1.4
particle minecraft:electric_spark 59.5 105 85 9 9 6 0.4 30 force
particle minecraft:large_smoke 59.5 116 85 6 1 4 0.02 4 force
execute if score #plant story_state matches ..0 run function story:plant_end
