scoreboard players add @s talked_bouncer 1
execute if entity @s[tag=!met_bouncer] run tag @s add met_bouncer
execute if score @s talked_bouncer matches 1 run return run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Let me guess, Bi11bot sent you? Amazing that old thing's still running after all these years. Here's a secret: there's a way down to Freetown in my back office, and I hear there's a way up to Oasis from there.", "color": "white"}]
scoreboard players add @s rot_bouncer 1
scoreboard players operation @s rot_bouncer %= #n rot_bouncer
execute if score @s rot_bouncer matches 0 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Adrian left his pickaxe with me. Best one in Keel. Tap or right-click me and it's yours, for twenty emeralds.", "color": "white"}]
execute if score @s rot_bouncer matches 1 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "You looked up and saw Oasis, did ya? Well, I hear there's a way up there from Freetown.", "color": "white"}]
execute if score @s rot_bouncer matches 2 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Freetown's right under us. Back office, down the hole in the floor, down the ladder, through the tunnel. Jump where it ends. The water catches you.", "color": "white"}]
execute if score @s rot_bouncer matches 3 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Everything in the back room, somebody meant to come back for. One emerald in the box and it gives you something. They won't be back.", "color": "white"}]
execute if score @s rot_bouncer matches 4 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Adrian Phantum? Sure I knew him. Always one more try away from something big.", "color": "white"}]
execute if score @s rot_bouncer matches 5 run tellraw @s ["", {"text": "Vinnie: ", "color": "gold", "bold": true}, {"text": "Alex? Nothing like Adrian. Saved every emerald, fixed pumps nobody else would touch. That kid made it.", "color": "white"}]
