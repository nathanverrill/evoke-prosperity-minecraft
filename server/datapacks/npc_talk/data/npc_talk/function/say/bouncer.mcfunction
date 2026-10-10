scoreboard players add @s talked_bouncer 1
execute if entity @s[tag=!met_bouncer] run tag @s add met_bouncer
execute if score @s talked_bouncer matches 1 run return run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Come in. Bar's open, tables aren't. Touch nothing in the office. Especially not the floor.", "color": "white"}]
scoreboard players add @s rot_bouncer 1
scoreboard players operation @s rot_bouncer %= #n rot_bouncer
execute if score @s rot_bouncer matches 0 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Adrian Phantum? Sure I knew him. Sat at those tables like the next hand was going to change his life.", "color": "white"}]
execute if score @s rot_bouncer matches 1 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "There's a door in my office floor. Management put it there. Management is not coming back.", "color": "white"}]
execute if score @s rot_bouncer matches 2 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "I asked his kid, Alex, if luck runs in the family. Kid said he got the debt instead.", "color": "white"}]
execute if score @s rot_bouncer matches 3 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "People came in with credits and left with regrets. The chest in the back is what they left. Help yourself.", "color": "white"}]
execute if score @s rot_bouncer matches 4 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Need a loan? Bar's a bank now. Thirty-two up front, a little more back. Everyone says they'll pay it.", "color": "white"}]
execute if score @s rot_bouncer matches 5 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "The house always wins. Except this one, apparently.", "color": "white"}]
execute if score @s rot_bouncer matches 6 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "The marquee still blinks some nights. Nobody's paid the power in years.", "color": "white"}]
