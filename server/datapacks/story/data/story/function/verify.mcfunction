# One-shot, world-wide: the record dies, Keel answers.
scoreboard players set #world story_state 1
tag @s add story_done
# the everything-is-fine board goes dark
fill -99 -29 -67 -96 -29 -67 minecraft:air replace minecraft:redstone_block
setblock -97 -28 -68 minecraft:oak_sign[rotation=8]{front_text:{messages:['{"text":"FLOW 2.1%"}','{"text":"VERIFIED"}','{"text":"signed: A.V. + 1"}','{"text":""}']}}
# Keel's response: a beacon over the station street
fill -101 65 179 -99 65 181 minecraft:iron_block
setblock -100 66 180 minecraft:beacon
playsound minecraft:ui.toast.challenge_complete master @a ~ ~ ~ 1 1
tellraw @a ["",{"text":"[KEEL] ","color":"green","bold":true},{"text":"Signed readings are on every board in town. The record said the town was fine for eleven years. The town knows better now -- and a light is burning over the station street.","color":"white"}]
tellraw @a ["",{"text":"The miners cleared you a route. Chapter 2 complete.","color":"gold","italic":true}]
