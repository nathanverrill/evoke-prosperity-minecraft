scoreboard players add @s talked_bouncer 1
execute if entity @s[tag=!met_bouncer] run tag @s add met_bouncer
execute if score @s talked_bouncer matches 1 run return run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Doors are shut. Shop's still open. People left some very strange things behind.", "color": "white"}]
scoreboard players add @s rot_bouncer 1
scoreboard players operation @s rot_bouncer %= #n rot_bouncer
execute if score @s rot_bouncer matches 0 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Adrian Phantum? Sure I knew him. Sat at those tables like the next hand was going to change his life.", "color": "white"}]
execute if score @s rot_bouncer matches 1 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Didn't work out too well for the casino either.", "color": "white"}]
execute if score @s rot_bouncer matches 2 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "The Last Chance. Best casino in Keel. Only casino in Keel, actually. We're closed.", "color": "white"}]
execute if score @s rot_bouncer matches 3 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "I asked his kid, Alex, if luck runs in the family. Kid said he got the debt instead.", "color": "white"}]
execute if score @s rot_bouncer matches 4 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "People came in with credits and left with regrets. Now I sell what they forgot to take home.", "color": "white"}]
execute if score @s rot_bouncer matches 5 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Sorry, no entry. Management's orders. Management disappeared years ago, but nobody's canceled the orders.", "color": "white"}]
execute if score @s rot_bouncer matches 6 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "The house always wins. Except this one, apparently.", "color": "white"}]
