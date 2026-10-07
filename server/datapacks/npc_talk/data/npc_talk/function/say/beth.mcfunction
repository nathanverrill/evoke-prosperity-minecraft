scoreboard players add @s talked_beth 1
execute if entity @s[tag=!met_beth] run tag @s add met_beth
execute if score @s talked_beth matches 1 run return run tellraw @s ["", {"text": "Beth: ", "color": "gold", "bold": true}, {"text": "Mind the walls -- half this town is older than it looks.", "color": "white"}]
scoreboard players add @s rot_beth 1
scoreboard players operation @s rot_beth %= #n rot_beth
execute if score @s rot_beth matches 0 run tellraw @s ["", {"text": "Beth: ", "color": "gold", "bold": true}, {"text": "They say there's a town out past the mountain with water in the streets. Imagine that.", "color": "white"}]
execute if score @s rot_beth matches 1 run tellraw @s ["", {"text": "Beth: ", "color": "gold", "bold": true}, {"text": "If you build, build outside the old blocks. Keel stays as it was.", "color": "white"}]
execute if score @s rot_beth matches 2 run tellraw @s ["", {"text": "Beth: ", "color": "gold", "bold": true}, {"text": "Kids dig all day out past the walls. Better than the shifts, if you ask me.", "color": "white"}]
