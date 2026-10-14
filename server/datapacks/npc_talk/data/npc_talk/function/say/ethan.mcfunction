scoreboard players add @s talked_ethan 1
execute if entity @s[tag=!met_ethan] run tag @s add met_ethan
execute if score @s talked_ethan matches 1 run return run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Light and water, whatever made it down the mountain this week. If you're wandering, there's Vinnie's Last Chance across the lane from the Phantum place. Vinnie runs it; mind what you touch in there.", "color": "white"}]
scoreboard players add @s rot_ethan 1
scoreboard players operation @s rot_ethan %= #n rot_ethan
execute if score @s rot_ethan matches 0 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "There's plenty of water up in Oasis, apparently. Funny how little of it makes it down here.", "color": "white"}]
execute if score @s rot_ethan matches 1 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Started with one lantern and a borrowed table. Saved every emerald. The stall's mine now.", "color": "white"}]
execute if score @s rot_ethan matches 2 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Heading down under Vinnie's Last Chance? Take food. And bring a friend.", "color": "white"}]
execute if score @s rot_ethan matches 3 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Nobody down here buys soup. Lanterns, though. Everybody needs lanterns.", "color": "white"}]
