# salt_bottom: one press. Rider aboard -> go; cart here empty -> say so;
# cart empty elsewhere -> it comes here; no cart at all -> make one.
execute as @e[type=minecraft:minecart,tag=line_salt,x=-69.5,y=-36.9,z=61.5,distance=..1.5] if data entity @s Passengers run return run data modify entity @s Motion set value [0.0d,0.0d,0.5d]
execute if entity @e[type=minecraft:minecart,tag=line_salt,x=-69.5,y=-36.9,z=61.5,distance=..1.5] run return run title @p[distance=..6] actionbar {text:"Climb in, then press the button.",color:"gray"}
execute as @e[type=minecraft:minecart,tag=line_salt,limit=1] unless data entity @s Passengers run tag @s add transit_call
tp @e[tag=transit_call] -69.5 -36.9 61.5
execute as @e[tag=transit_call] run data modify entity @s Motion set value [0.0d,0.0d,0.0d]
execute if entity @e[tag=transit_call] run return run tag @e[tag=transit_call] remove transit_call
execute unless entity @e[type=minecraft:minecart,tag=line_salt] run summon minecraft:minecart -69.5 -36.9 61.5 {Tags:["line_salt"]}
