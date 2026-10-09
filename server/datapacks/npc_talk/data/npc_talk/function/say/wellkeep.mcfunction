scoreboard players add @s talked_wellkeep 1
execute if entity @s[tag=!met_wellkeep] run tag @s add met_wellkeep
execute if score @s talked_wellkeep matches 1 run return run tellraw @s ["", {"text": "Hollis Dray: ", "color": "gold", "bold": true}, {"text": "This town is green because the water comes here. Pull the bell, see for yourself. I sell what grows.", "color": "white"}]
scoreboard players add @s rot_wellkeep 1
scoreboard players operation @s rot_wellkeep %= #n rot_wellkeep
execute if score @s rot_wellkeep matches 0 run tellraw @s ["", {"text": "Hollis Dray: ", "color": "gold", "bold": true}, {"text": "The main runs nine hundred blocks to get here. They built it for us, then forgot which town they meant.", "color": "white"}]
execute if score @s rot_wellkeep matches 1 run tellraw @s ["", {"text": "Hollis Dray: ", "color": "gold", "bold": true}, {"text": "Saplings, bone meal, moss. Take some back. Keel could be green too.", "color": "white"}]
execute if score @s rot_wellkeep matches 2 run tellraw @s ["", {"text": "Hollis Dray: ", "color": "gold", "bold": true}, {"text": "The pipe down below is long and dark. Drink this first, you will breathe the whole way.", "color": "white"}]
