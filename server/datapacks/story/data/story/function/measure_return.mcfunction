# Bi11bot's button, pressed while carrying the Measure: the quest completes, once per player
tag @s add story_measure
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.2
playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 0.7
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"...the Measure. Hold it still. The hand moves even here.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Eleven years he read it against the record, and the record never agreed. Now it is yours to read.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Keep it on you. Halyard does not open for anyone without it. Go and see what the gauges say up there.","color":"white"}]
title @s title {"text":"THE MEASURE","color":"dark_aqua","bold":true}
title @s subtitle {"text":"found, and read. Halyard is open to you.","color":"white"}
tellraw @s ["",{"text":"[quest] ","color":"aqua","bold":true},{"text":"The Measure: found. Carry it to Halyard.","color":"aqua"}]
execute at @s run summon minecraft:firework_rocket ~ ~1 ~ {LifeTime:20,FireworksItem:{id:"minecraft:firework_rocket",count:1,components:{"minecraft:fireworks":{flight_duration:1,explosions:[{shape:"large_ball",colors:[I;43690],has_twinkle:true}]}}}}
