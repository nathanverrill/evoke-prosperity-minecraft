scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] run return run tellraw @s ["", {"text": "B1llbot: ", "color": "gold", "bold": true}, {"text": "...standby. I am B1llbot. Adrian built me, and built this room around me. If you hold his chip, show it to me and I will wake properly.", "color": "white"}]
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "B1llbot: ", "color": "gold", "bold": true}, {"text": "The old workings go deeper than the maps admit. Glowing corners in a mine-room floor -- start there.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "B1llbot: ", "color": "gold", "bold": true}, {"text": "Past the crystal garden the brine works still steam. Don't drink it.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "B1llbot: ", "color": "gold", "bold": true}, {"text": "There's a second Keel out east, green as a promise. Follow its water and see where it leads.", "color": "white"}]
execute if score @s rot_billbot matches 3 run tellraw @s ["", {"text": "B1llbot: ", "color": "gold", "bold": true}, {"text": "An emerald opens the copper vaults. The mountain pays the patient.", "color": "white"}]
execute if score @s rot_billbot matches 4 run tellraw @s ["", {"text": "B1llbot: ", "color": "gold", "bold": true}, {"text": "The gauge at Site 6 has lied for eleven years. Adrian knew. Now you can know.", "color": "white"}]
