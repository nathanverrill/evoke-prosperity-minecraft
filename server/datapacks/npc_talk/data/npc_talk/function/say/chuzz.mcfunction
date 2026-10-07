scoreboard players add @s talked_chuzz 1
execute if entity @s[tag=!met_chuzz] run tag @s add met_chuzz
execute if score @s talked_chuzz matches 1 run return run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "Pickaxes, torches, scrap. Nothing pretty, but it works. My cousin Tomas works down in the mines. Knows every tunnel worth knowing.", "color": "white"}]
scoreboard players add @s rot_chuzz 1
scoreboard players operation @s rot_chuzz %= #n rot_chuzz
execute if score @s rot_chuzz matches 0 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "Looking for Alex's place? Past the old cart cutting. Sandstone house, gold light on the roof. Can't miss it. Well, you probably can.", "color": "white"}]
execute if score @s rot_chuzz matches 1 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "Alex Phantum? Clever kid. Fixed a pump with junk I wouldn't sell.", "color": "white"}]
execute if score @s rot_chuzz matches 2 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "If it looks valuable, someone from Oasis probably owns it.", "color": "white"}]
execute if score @s rot_chuzz matches 3 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "Salvaged tools, fair prices. Fair-ish.", "color": "white"}]
execute if score @s rot_chuzz matches 4 run tellraw @s ["", {"text": "Mateo Reed: ", "color": "gold", "bold": true}, {"text": "See the gold lights at the edge of town? The Last Chance. Closed for years. The bouncer still shows up for work.", "color": "white"}]
