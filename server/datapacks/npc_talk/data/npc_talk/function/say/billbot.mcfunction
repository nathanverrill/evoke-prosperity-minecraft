scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] run return run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "...standby. I am Bi11bot. Adrian built me, and built this room around me. If you hold his chip, show it to me and I will wake properly.", "color": "white"}]
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The official maps are wonderfully precise. Accuracy is another matter.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Your predecessors built quite an extraordinary system. They also made some extraordinary mistakes.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "There's another Keel to the east. Same mountain. Very different possibilities.", "color": "white"}]
execute if score @s rot_billbot matches 3 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Don't just study what people built. Ask why they built it.", "color": "white"}]
