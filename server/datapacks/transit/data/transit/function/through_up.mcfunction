# A rider coming up from the Hall reaches the top of the branch: straight on
# to the Site 6 line and home to Keel.
execute as @e[type=minecraft:minecart,tag=line_branch,tag=transit_up] on passengers run tag @s add transit_xfer
tag @e[type=minecraft:minecart,tag=line_branch] remove transit_up
execute unless entity @e[type=minecraft:minecart,tag=line_mines] run summon minecraft:minecart -99.5 27.1 -85.5 {Tags:["line_mines"]}
execute as @e[type=minecraft:minecart,tag=line_mines,limit=1] unless data entity @s Passengers run tp @s -99.5 27.1 -85.5
execute as @e[type=minecraft:minecart,tag=line_mines,limit=1] unless data entity @s Passengers run data modify entity @s Motion set value [0.0d,0.0d,0.0d]
execute as @e[tag=transit_xfer] run ride @s dismount
execute as @e[tag=transit_xfer] run ride @s mount @e[type=minecraft:minecart,tag=line_mines,limit=1,x=-99.5,y=27.1,z=-85.5,distance=..1]
execute as @e[type=minecraft:minecart,tag=line_mines,x=-99.5,y=27.1,z=-85.5,distance=..1] if data entity @s Passengers run data modify entity @s Motion set value [-0.5d,0.0d,0.0d]
tag @e remove transit_xfer
