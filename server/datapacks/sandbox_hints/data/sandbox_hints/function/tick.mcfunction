# Same button watch as billbot_hints ("Ring to call Bill", oak button at
# -49 66 207), same per-player latch. NEVER load alongside billbot_hints
# or every press answers twice.
execute if block -49 66 207 #minecraft:buttons[powered=true] positioned -49 66 207 as @p[distance=..4,tag=!bb2_pressed] run function sandbox_hints:hint
execute if block -49 66 207 #minecraft:buttons[powered=true] positioned -49 66 207 run tag @p[distance=..4] add bb2_pressed
execute unless block -49 66 207 #minecraft:buttons[powered=true] run tag @a remove bb2_pressed

# Position flags for the hint ladder. mineEntranceVisited matches
# basin_qol's box; the rest are the new underground and the summit.
execute as @a[x=-145,y=63,z=163,dx=10,dy=7,dz=10] run scoreboard players set @s mineEntranceVisited 1
execute as @a[x=-95,y=-40,z=-115,dx=80,dy=32,dz=70] run scoreboard players set @s cavernVisited 1
execute as @a[x=-100,y=-41,z=17,dx=60,dy=26,dz=56] run scoreboard players set @s saltVisited 1
execute as @a[x=30,y=130,z=980,dx=100,dy=190,dz=130] run scoreboard players set @s summitVisited 1

schedule function sandbox_hints:tick 2t replace
