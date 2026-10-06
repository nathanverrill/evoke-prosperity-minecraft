scoreboard players add @s talked_jim 1
execute if entity @s[tag=!met_jim] run tag @s add met_jim
execute if score @s talked_jim matches 1 run return run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "Back from the deep works. Tired. The coal's still down there if you want it -- nobody's charging for it anymore.", "color": "white"}]
scoreboard players add @s rot_jim 1
scoreboard players operation @s rot_jim %= #n rot_jim
execute if score @s rot_jim matches 0 run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "The lift still runs. That's more than I can say for the company.", "color": "white"}]
execute if score @s rot_jim matches 1 run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "Watch the drops in the old rooms. The floors were never honest.", "color": "white"}]
execute if score @s rot_jim matches 2 run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "Found a cavern under the mines once. Lights I couldn't explain. Never told the foreman.", "color": "white"}]
