scoreboard players add @s talked_benjamin 1
execute if entity @s[tag=!met_benjamin] run tag @s add met_benjamin
execute if score @s talked_benjamin matches 1 run return run tellraw @s ["", {"text": "Benjamin: ", "color": "gold", "bold": true}, {"text": "Alpha Dynamics thanks you for -- ah, who am I kidding. Alpha's gone. Tools are wherever you find them now.", "color": "white"}]
scoreboard players add @s rot_benjamin 1
scoreboard players operation @s rot_benjamin %= #n rot_benjamin
execute if score @s rot_benjamin matches 0 run tellraw @s ["", {"text": "Benjamin: ", "color": "gold", "bold": true}, {"text": "The company kept two sets of maps. Trust the pipes, not the paper.", "color": "white"}]
execute if score @s rot_benjamin matches 1 run tellraw @s ["", {"text": "Benjamin: ", "color": "gold", "bold": true}, {"text": "That summit monument? Built on water they said didn't exist.", "color": "white"}]
execute if score @s rot_benjamin matches 2 run tellraw @s ["", {"text": "Benjamin: ", "color": "gold", "bold": true}, {"text": "I guarded a terminal once that could zero a man's account. Glad that's over.", "color": "white"}]
