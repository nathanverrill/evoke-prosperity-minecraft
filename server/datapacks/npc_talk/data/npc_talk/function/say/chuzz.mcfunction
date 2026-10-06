scoreboard players add @s talked_chuzz 1
execute if entity @s[tag=!met_chuzz] run tag @s add met_chuzz
execute if score @s talked_chuzz matches 1 run return run tellraw @s ["", {"text": "Chuzz: ", "color": "gold", "bold": true}, {"text": "Welcome to Keel. Everything's broken -- that's what keeps me in business.", "color": "white"}]
scoreboard players add @s rot_chuzz 1
scoreboard players operation @s rot_chuzz %= #n rot_chuzz
execute if score @s rot_chuzz matches 0 run tellraw @s ["", {"text": "Chuzz: ", "color": "gold", "bold": true}, {"text": "Alex Phantum? Clever kid. Fixed a pump with junk I wouldn't sell.", "color": "white"}]
execute if score @s rot_chuzz matches 1 run tellraw @s ["", {"text": "Chuzz: ", "color": "gold", "bold": true}, {"text": "Looking for Alex? Try the house past the cutting -- the sandstone one. Door's usually open. Shelves usually aren't.", "color": "white"}]
execute if score @s rot_chuzz matches 2 run tellraw @s ["", {"text": "Chuzz: ", "color": "gold", "bold": true}, {"text": "If it looks valuable, someone from Oasis probably owns it.", "color": "white"}]
execute if score @s rot_chuzz matches 3 run tellraw @s ["", {"text": "Chuzz: ", "color": "gold", "bold": true}, {"text": "Salvaged tools, fair prices. Fair-ish.", "color": "white"}]
