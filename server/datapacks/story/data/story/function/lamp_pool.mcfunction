execute if entity @s[tag=lamp_pool] run return run title @s actionbar {text:"You already took a lamp from this post.",color:"gray"}
give @s minecraft:lantern 1
tag @s add lamp_pool
tellraw @s ["",{"text":"A miner's lantern. Hold it to see in the dark.","color":"gold","italic":true}]
