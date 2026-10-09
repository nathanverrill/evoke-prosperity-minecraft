scoreboard players add @s talked_carrier 1
execute if entity @s[tag=!met_carrier] run tag @s add met_carrier
execute if score @s talked_carrier matches 1 run return run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "Water, light, bread. The three things the deep runs out of. The Copper Gallery is through the far wall if you came to dig.", "color": "white"}]
scoreboard players add @s rot_carrier 1
scoreboard players operation @s rot_carrier %= #n rot_carrier
execute if score @s rot_carrier matches 0 run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "Three halls off this cavern. Copper, the Seam, and the Drop. The Drop goes deepest.", "color": "white"}]
execute if score @s rot_carrier matches 1 run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "I carried water up that well before there was a pipe. Forty years, two buckets.", "color": "white"}]
execute if score @s rot_carrier matches 2 run tellraw @s ["", {"text": "Tamsin Reel: ", "color": "gold", "bold": true}, {"text": "Nobody owns the ore down here. Mind the pillars, they hold the roof.", "color": "white"}]
