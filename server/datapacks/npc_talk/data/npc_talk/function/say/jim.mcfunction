scoreboard players add @s talked_jim 1
execute if entity @s[tag=!met_jim] run tag @s add met_jim
execute if score @s talked_jim matches 1 run return run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "Back from the mine at the far end of town, by the coal heaps. Tired. The coal's there if you want it -- mind, Alpha charges you to sell it back.", "color": "white"}]
scoreboard players add @s rot_jim 1
scoreboard players operation @s rot_jim %= #n rot_jim
execute if score @s rot_jim matches 0 run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "The lift's shut. They dug down under Vinnie's Last Chance instead. Under Vinnie's! More than I can say for half this town.", "color": "white"}]
execute if score @s rot_jim matches 1 run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "Watch the drops in the old rooms. The floors were never honest.", "color": "white"}]
execute if score @s rot_jim matches 2 run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "Found a cavern under the mines once. Lights I couldn't explain. Never told the foreman.", "color": "white"}]
execute if score @s rot_jim matches 3 run tellraw @s ["", {"text": "Jim: ", "color": "gold", "bold": true}, {"text": "Adrian Phantum worked the Fuel Works before the merger. Half of what he knew about water he learned in that pump cellar. It's locked up now. Mostly.", "color": "white"}]
