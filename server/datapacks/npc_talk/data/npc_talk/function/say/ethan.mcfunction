scoreboard players add @s talked_ethan 1
execute if entity @s[tag=!met_ethan] run tag @s add met_ethan
execute if score @s talked_ethan matches 1 run return run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Bread, potatoes, whatever came in this morning. Fresh costs extra. My cousin Mara says I should charge more. She doesn't have to look my customers in the eye.", "color": "white"}]
scoreboard players add @s rot_ethan 1
scoreboard players operation @s rot_ethan %= #n rot_ethan
execute if score @s rot_ethan matches 0 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "There's plenty of water up in Oasis, apparently. Funny how little of it makes it down here.", "color": "white"}]
execute if score @s rot_ethan matches 1 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Credits don't go far down here. Everything costs more than the sign says.", "color": "white"}]
execute if score @s rot_ethan matches 2 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Heading into the mines? Take food. And bring a friend.", "color": "white"}]
execute if score @s rot_ethan matches 3 run tellraw @s ["", {"text": "Lucia Doss: ", "color": "gold", "bold": true}, {"text": "Soup of the day is whatever was soup yesterday.", "color": "white"}]
