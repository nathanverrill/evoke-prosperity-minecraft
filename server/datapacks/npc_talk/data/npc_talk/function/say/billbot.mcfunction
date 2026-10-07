scoreboard players add @s talked_billbot 1
execute if entity @s[tag=!story_bb] unless items entity @s container.* minecraft:echo_shard run return 0
execute if entity @s[tag=!story_bb] run return run function story:activate
scoreboard players add @s rot_billbot 1
scoreboard players operation @s rot_billbot %= #n rot_billbot
execute if score @s rot_billbot matches 0 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "The official maps are wonderfully precise. Accuracy is another matter.", "color": "white"}]
execute if score @s rot_billbot matches 1 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Your predecessors built quite an extraordinary system. They also made some extraordinary mistakes.", "color": "white"}]
execute if score @s rot_billbot matches 2 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "There's another Keel out past the mountain. Same people, very different possibilities.", "color": "white"}]
execute if score @s rot_billbot matches 3 run tellraw @s ["", {"text": "Bi11bot: ", "color": "gold", "bold": true}, {"text": "Don't just study what people built. Ask why they built it.", "color": "white"}]
