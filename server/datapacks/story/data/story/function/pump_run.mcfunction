# one show step (every 2 ticks while #pump > 0)
scoreboard players remove #pump story_state 1
scoreboard players set #flood story_state 600
scoreboard players operation #flood story_state -= #pump story_state
function story:flood/step
execute store result score #pump_beat story_state run scoreboard players get #pump story_state
scoreboard players operation #pump_beat story_state %= #ten story_state
execute if score #pump_beat story_state matches 0 run function story:pump_flash
particle minecraft:falling_water -95 -27.5 -76 0.3 0.1 0.3 0 12 force
particle minecraft:bubble_column_up -95 -30 -76 0.2 1.2 0.2 0.1 20 force
particle minecraft:splash -97 -31 -72 3 0.2 3 0.4 40 force
particle minecraft:cloud -97 -27.5 -72 3 0.3 3 0.02 6 force
execute if score #pump story_state matches ..0 run title @a[x=-104,y=-34,z=-82,dx=16,dy=10,dz=18] actionbar {text:"Shut off again. They never let it run for long.",color:"gray"}
execute if score #pump story_state matches ..0 run function story:pump_end
