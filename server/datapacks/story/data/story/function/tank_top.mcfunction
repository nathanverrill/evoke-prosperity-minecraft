# a player's first time on top of the Fuel Works tank (story:tick): Adrian's Spyglass, once per player
tag @s add story_tank
give @s minecraft:spyglass[minecraft:custom_name={text:"Adrian's Spyglass",italic:false},minecraft:lore=[{text:"Left on the bench at the top of the tank.",color:"gray",italic:false},{text:"For reading what is up the mountain.",color:"gray",italic:false}]] 1
playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1
tellraw @s ["",{"text":"Adrian's Spyglass, left on the bench. ","color":"gray","italic":true},{"text":"Look up the mountain: Halyard. Somewhere above it, Oasis.","color":"white","italic":true}]
