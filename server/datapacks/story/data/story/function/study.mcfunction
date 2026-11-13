# a player's first time in Adrian's study (story:tick): the study's gear, once per player
tag @s add story_study
loot give @s loot cavern:adrian_study
playsound minecraft:block.chest.open master @s ~ ~ ~ 1 1
tellraw @s ["",{"text":"Adrian's study. ","color":"gray","italic":true},{"text":"His gear for the deep: a compass, diving boots and a helmet. It's yours. His spyglass and his Night Eyes aren't here. He took them up the Fuel Works tank, the highest point in Keel.","color":"white","italic":true}]
