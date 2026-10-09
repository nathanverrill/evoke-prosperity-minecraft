# Bi11bot's button, pressed while carrying Adrian's Lamp: the quest completes, once per player
tag @s add story_lamp
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.2
playsound minecraft:block.respawn_anchor.charge master @s ~ ~ ~ 1 0.8
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"...that is his lamp. The blue one. He carried it to every reading.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Keep it. Hang it where you build. He would have liked that more than a shelf.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Now you know the way to the bottom of everything. Most people never go.","color":"white"}]
title @s title {"text":"LAMP BEARER","color":"aqua","bold":true}
title @s subtitle {"text":"Adrian's Lamp, found and returned","color":"white"}
tellraw @s ["",{"text":"[quest] ","color":"aqua","bold":true},{"text":"Adrian's Lamp: complete.","color":"aqua"}]
execute at @s run summon minecraft:firework_rocket ~ ~1 ~ {LifeTime:20,FireworksItem:{id:"minecraft:firework_rocket",count:1,components:{"minecraft:fireworks":{flight_duration:1,explosions:[{shape:"large_ball",colors:[I;5636095],has_twinkle:true}]}}}}
