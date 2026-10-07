# A rider sent down from Keel reaches the end of the Site 6 line: straight on
# to the branch cart, down the chute into the Hall. No stop in the tunnel.
execute as @e[type=minecraft:minecart,tag=line_mines,tag=transit_down] on passengers run tag @s add transit_xfer
tag @e[type=minecraft:minecart,tag=line_mines] remove transit_down
execute unless entity @e[type=minecraft:minecart,tag=line_branch] run summon minecraft:minecart -97.5 27.1 -85.5 {Tags:["line_branch"]}
execute as @e[type=minecraft:minecart,tag=line_branch,limit=1] unless data entity @s Passengers run tp @s -97.5 27.1 -85.5
execute as @e[type=minecraft:minecart,tag=line_branch,limit=1] unless data entity @s Passengers run data modify entity @s Motion set value [0.0d,0.0d,0.0d]
execute as @e[tag=transit_xfer] run ride @s dismount
execute as @e[tag=transit_xfer] run ride @s mount @e[type=minecraft:minecart,tag=line_branch,limit=1,x=-97.5,y=27.1,z=-85.5,distance=..1]
execute as @e[type=minecraft:minecart,tag=line_branch,x=-97.5,y=27.1,z=-85.5,distance=..1] if data entity @s Passengers run data modify entity @s Motion set value [0.5d,0.0d,0.0d]
tag @e remove transit_xfer
