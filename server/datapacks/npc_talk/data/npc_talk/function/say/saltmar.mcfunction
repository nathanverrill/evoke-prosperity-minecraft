scoreboard players add @s talked_saltmar 1
execute if entity @s[tag=!met_saltmar] run tag @s add met_saltmar
execute if score @s talked_saltmar matches 1 run return run tellraw @s ["", {"text": "Odalys Mar: ", "color": "gold", "bold": true}, {"text": "Came up the pipe, did you? Everyone does now. I sell what Freetown builds with. Bring copper, I pay for copper.", "color": "white"}]
scoreboard players add @s rot_saltmar 1
scoreboard players operation @s rot_saltmar %= #n rot_saltmar
execute if score @s rot_saltmar matches 0 run tellraw @s ["", {"text": "Odalys Mar: ", "color": "gold", "bold": true}, {"text": "The lifts up to the summit take a pass now, thirty-two emeralds. Halyard decides who goes up. Halyard also sells the passes. Funny how that works.", "color": "white"}]
execute if score @s rot_saltmar matches 1 run tellraw @s ["", {"text": "Odalys Mar: ", "color": "gold", "bold": true}, {"text": "The pipe runs where the old water main ran. They never filled it in. They never fill anything in.", "color": "white"}]
execute if score @s rot_saltmar matches 2 run tellraw @s ["", {"text": "Odalys Mar: ", "color": "gold", "bold": true}, {"text": "Glass, copper, tuff. Build something down there that outlasts the company.", "color": "white"}]
execute if score @s rot_saltmar matches 3 run tellraw @s ["", {"text": "Odalys Mar: ", "color": "gold", "bold": true}, {"text": "The canals in Freetown fill when the pumps run. Watch where you put a floor.", "color": "white"}]
