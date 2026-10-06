scoreboard players add @s talked_craig 1
execute if entity @s[tag=!met_craig] run tag @s add met_craig
execute if score @s talked_craig matches 1 run return run tellraw @s ["", {"text": "Craig: ", "color": "gold", "bold": true}, {"text": "You didn't hear this from me: there's more under the town hall than minutes and ledgers.", "color": "white"}]
scoreboard players add @s rot_craig 1
scoreboard players operation @s rot_craig %= #n rot_craig
execute if score @s rot_craig matches 0 run tellraw @s ["", {"text": "Craig: ", "color": "gold", "bold": true}, {"text": "Tunnels under everything. Always were.", "color": "white"}]
execute if score @s rot_craig matches 1 run tellraw @s ["", {"text": "Craig: ", "color": "gold", "bold": true}, {"text": "The green town east? That was the plan all along. Someone just stopped signing the orders.", "color": "white"}]
execute if score @s rot_craig matches 2 run tellraw @s ["", {"text": "Craig: ", "color": "gold", "bold": true}, {"text": "Follow the condensation. Dry stone lies; wet stone remembers.", "color": "white"}]
