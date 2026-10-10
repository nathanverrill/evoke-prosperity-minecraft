# the win: the three Things at the bell. Once per player.
tag @s add story_won
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 0.9
title @s times 10 100 20
title @s title {"text":"PROSPERITY","color":"gold","bold":true}
title @s subtitle {"text":"Wellspring. The water came.","color":"white"}
tellraw @s ["",{"text":"You measured it, you understood it, you decided it. ","color":"white"},{"text":"The water came to Wellspring, and the town is green.","color":"green"}]
tellraw @s ["",{"text":"[quest] ","color":"gold","bold":true},{"text":"The Basin: complete. Keep Prosperity. The Keel Lift takes you home.","color":"gold"}]
loot give @s loot cavern:prosperity
execute at @s run summon minecraft:firework_rocket ~ ~1 ~ {LifeTime:24,FireworksItem:{id:"minecraft:firework_rocket",count:1,components:{"minecraft:fireworks":{flight_duration:2,explosions:[{shape:"large_ball",colors:[I;16766720,5635925],has_twinkle:true,has_trail:true}]}}}}
execute at @s run summon minecraft:firework_rocket ~2 ~1 ~ {LifeTime:30,FireworksItem:{id:"minecraft:firework_rocket",count:1,components:{"minecraft:fireworks":{flight_duration:2,explosions:[{shape:"star",colors:[I;5635925],has_twinkle:true}]}}}}
