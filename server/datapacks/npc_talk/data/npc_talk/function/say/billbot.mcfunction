scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] unless items entity @s container.* minecraft:echo_shard unless items entity @s weapon.offhand minecraft:echo_shard run return run function story:bb_locked
execute if entity @s[tag=!story_bb] run return run function story:activate
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The way down starts at the lift house, west of here past the houses. A long ramp goes all the way to the Hall.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Follow the water. The pump room at Site 6 shows you where it goes.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The Measure is still down there. Adrian kept it near the water.", "color": "white"}]
