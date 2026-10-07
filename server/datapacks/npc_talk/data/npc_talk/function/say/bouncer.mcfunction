scoreboard players add @s talked_bouncer 1
execute if entity @s[tag=!met_bouncer] run tag @s add met_bouncer
execute if score @s talked_bouncer matches 1 run return run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "The Last Chance. Best casino in Keel. Only casino in Keel, actually. We're closed.", "color": "white"}]
scoreboard players add @s rot_bouncer 1
scoreboard players operation @s rot_bouncer %= #n rot_bouncer
execute if score @s rot_bouncer matches 0 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Adrian Phantum? Oh, I remember him. Kept coming back, convinced the next hand would change everything. Guess it did.", "color": "white"}]
execute if score @s rot_bouncer matches 1 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "I asked his kid, Alex, if luck runs in the family. Kid said he got the debt instead.", "color": "white"}]
execute if score @s rot_bouncer matches 2 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "People came in with credits and left with regrets. Now I sell what they forgot to take home.", "color": "white"}]
execute if score @s rot_bouncer matches 3 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Sorry, no entry. Management's orders. Management disappeared years ago, but nobody's canceled the orders.", "color": "white"}]
execute if score @s rot_bouncer matches 4 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "The house always wins. Except this one, apparently.", "color": "white"}]
