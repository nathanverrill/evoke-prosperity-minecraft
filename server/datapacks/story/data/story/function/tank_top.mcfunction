# a player's first time on top of the Fuel Works tank (story:tick): Adrian's Spyglass and his Night Eyes, once per player
tag @s add story_tank
give @s minecraft:spyglass[minecraft:custom_name={text:"Adrian's Spyglass",italic:false},minecraft:lore=[{text:"Left on the bench at the top of the tank.",color:"gray",italic:false},{text:"For reading what is up the mountain.",color:"gray",italic:false}]] 1
give @s minecraft:potion[minecraft:potion_contents={potion:"minecraft:long_night_vision"},minecraft:custom_name={text:"Night Eyes",italic:false},minecraft:lore=[{text:"For Freetown, where the lamps are out.",color:"gray",italic:false}]] 3
playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1
tellraw @s ["",{"text":"Adrian's Spyglass and three Night Eyes, left on the bench. ","color":"gray","italic":true},{"text":"Look through it at the water gauge under Halyard's edge.","color":"white","italic":true}]
