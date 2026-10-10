scoreboard players add @s talked_carrier 1
execute if entity @s[tag=!met_carrier] run tag @s add met_carrier
execute if score @s talked_carrier matches 1 run return run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "Water, light, bread. The three things the deep runs out of. Build yourself a hideout down here while you're at it: a chest behind a door is the only safe place for your things, and nobody owns the deep.", "color": "white"}]
scoreboard players add @s rot_carrier 1
scoreboard players operation @s rot_carrier %= #n rot_carrier
execute if score @s rot_carrier matches 0 run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "Three halls off this cavern. Copper, the Seam, and the Drop. The Drop goes deepest.", "color": "white"}]
execute if score @s rot_carrier matches 1 run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "I carried water down from the Salt Works before there was a pipe. Forty years, two buckets.", "color": "white"}]
execute if score @s rot_carrier matches 2 run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "Nobody owns the ore down here, or the ground. Dig a hideout into the wall, put a door on it, keep your things in it. Mind the pillars, they hold the roof.", "color": "white"}]
