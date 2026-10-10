# Bi11bot's button, pressed without Adrian's chip: a bleep, and what he needs
playsound minecraft:block.note_block.bit master @s -106.5 66 232.5 1 1.6
playsound minecraft:block.note_block.bit master @s -106.5 66 232.5 1 1.1
playsound minecraft:block.beacon.deactivate master @s -106.5 66 232.5 0.6 1.8
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"*bleep-bloop* Core not found. I need Adrian's chip to wake.","color":"white"}]
