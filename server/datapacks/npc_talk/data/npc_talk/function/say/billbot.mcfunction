scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] unless items entity @s container.* minecraft:echo_shard unless items entity @s weapon.offhand minecraft:echo_shard run return run function story:bb_locked
execute if entity @s[tag=!story_bb] run return run function story:activate
execute if entity @s[tag=story_bb,tag=!story_lamp] if items entity @s container.* minecraft:soul_lantern[minecraft:custom_data~{adrian_lamp:1b}] run return run function story:lamp_return
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The way down is the Waterworks: the well house on the lot below the ridge, past the market. Jump. The water catches you.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Freetown first. Everything else is off it: the Salt Works, the Hall, Site 6. Follow the water.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The Measure is still down there. Adrian kept it near the water.", "color": "white"}]
execute if score @s rot_billbot matches 3 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The lamp. The deepest hall off Freetown, inside the crystal. The key I gave you opens it. Bring it back.", "color": "white"}]
