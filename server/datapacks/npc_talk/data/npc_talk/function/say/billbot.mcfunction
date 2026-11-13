scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] run return run function story:activate
execute if entity @s[tag=!story_measure] if items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] run return run function story:measure_return
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Adrian's study is up the stairs. Go and look.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Spend the emeralds at the market in town: a lantern and food from Lucia. Adrian's own pickaxe is at Vinnie's Last Chance: tap or right-click Vinnie.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Look around Keel before you go deep. Adrian liked high places: the Fuel Works tank is the highest. The people at the market know things too.", "color": "white"}]
execute if score @s rot_billbot matches 3 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "When you're ready to go deep: the way down is in the back room of Vinnie's Last Chance, across the lane. Down the hole in the floor, through the tunnel. Jump at the end. The water catches you.", "color": "white"}]
execute if score @s rot_billbot matches 4 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Freetown first. Everything else is off it: the Salt Works, the Hall, Site 6, and the three halls where the ore is.", "color": "white"}]
execute if score @s rot_billbot matches 5 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The Measure is in the deepest hall, inside the crystal. The key I gave you opens it. Carry it and Halyard will let you up. Show me first, if you like.", "color": "white"}]
