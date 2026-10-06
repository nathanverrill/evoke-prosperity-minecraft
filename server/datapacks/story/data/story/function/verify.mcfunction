# One-shot, world-wide: the record dies, Keel answers.
scoreboard players set #world story_state 1
tag @s add story_done
# the everything-is-fine board goes dark
fill -99 -29 -67 -96 -29 -67 minecraft:air replace minecraft:redstone_block
setblock -97 -28 -68 minecraft:oak_sign[rotation=8]{front_text:{messages:['{"text":"FLOW 2.1%"}','{"text":"VERIFIED"}','{"text":"record said"}','{"text":"100% NOMINAL"}']}}
# Keel's response: a beacon over the station street
fill -101 65 179 -99 65 181 minecraft:iron_block
setblock -100 66 180 minecraft:beacon
playsound minecraft:ui.toast.challenge_complete master @a ~ ~ ~ 1 1
tellraw @a ["",{"text":"[SIMULATION] ","color":"green","bold":true},{"text":"Evidence verified. Keel's official readings do not match the actual flow. The difference is posted on the record board, and a light is burning over the station street.","color":"white"}]
