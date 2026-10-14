scoreboard players add @s talked_chuzz 1
execute if entity @s[tag=!met_chuzz] run tag @s add met_chuzz
execute if score @s talked_chuzz matches 1 run return run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "Tools, torches, scrap. If you're looking for the Phantum place, follow the beam. Sandstone house across the lane from Vinnie's Last Chance, his name over the door.", "color": "white"}]
scoreboard players add @s rot_chuzz 1
scoreboard players operation @s rot_chuzz %= #n rot_chuzz
execute if score @s rot_chuzz matches 0 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "Alex Phantum? Clever kid. Fixed a pump with junk I wouldn't sell.", "color": "white"}]
execute if score @s rot_chuzz matches 1 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "If it looks valuable, someone from Oasis probably owns it.", "color": "white"}]
execute if score @s rot_chuzz matches 2 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "Salvaged tools, fair prices. Fair-ish.", "color": "white"}]
