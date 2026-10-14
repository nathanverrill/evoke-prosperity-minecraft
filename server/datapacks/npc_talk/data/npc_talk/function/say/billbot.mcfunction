scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] unless items entity @s container.* minecraft:echo_shard unless items entity @s weapon.offhand minecraft:echo_shard run return run function story:bb_locked
execute if entity @s[tag=!story_bb] run return run function story:activate
execute if entity @s[tag=story_bb,tag=!story_measure] if items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] run return run function story:measure_return
execute if entity @s[tag=story_bb,tag=!story_measure] unless items entity @s container.* minecraft:trial_key unless items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] run give @s minecraft:trial_key 1
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Adrian's debt first. Five emeralds to Vinnie at Vinnie's Last Chance: tap or right-click Vinnie and take the trade called Adrian's Debt. The pickaxe is in the chest by my booth, the mine is by the coal heaps at the far end of town, Fredster's stall at the market buys what you dig.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The way down is under Vinnie's Last Chance, across the lane. Through the back office, the trapdoor under the rug. Jump. The water catches you.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Freetown first. Everything else is off it: the Salt Works, the Hall, Site 6, and the three halls where the ore is.", "color": "white"}]
execute if score @s rot_billbot matches 3 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The Measure is in the deepest hall, inside the crystal. The key I gave you opens it, once each. Bring it to me, and Halyard will let you up.", "color": "white"}]
