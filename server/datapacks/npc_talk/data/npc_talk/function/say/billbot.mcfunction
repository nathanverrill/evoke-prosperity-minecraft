scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] run return run function story:activate
execute if entity @s[tag=!story_measure] if items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] run return run function story:measure_return
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Adrian's savings and his watch are in the lockbox by my booth. Then the market: a pickaxe from Mateo, a lantern and food from Lucia. Then the back room of Vinnie's Last Chance, across the lane.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The way down is under Vinnie's Last Chance. Through the back office, down the hole in the floor. Jump at the end. The water catches you.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Freetown first. Everything else is off it: the Salt Works, the Hall, Site 6, and the three halls where the ore is.", "color": "white"}]
execute if score @s rot_billbot matches 3 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The Measure is in the deepest hall, inside the crystal. One of the keys I gave you opens it. Bring it to me, and Halyard will let you up.", "color": "white"}]
