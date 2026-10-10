# opening/clone: Adrian's apartment faces the casino across a lane; the beacon on its roof; the old house by the cutting is gone
# source: the house and its hidden workshop, x -106..-86, y 63..71, z 144..157; destination corner (-110, 63, 226)
fill -110 63 226 -90 71 239 minecraft:air
fill -110 63 226 -90 63 239 minecraft:soul_soil
clone -106 63 144 -86 71 157 -110 63 226 replace move
# the golem, into the new booth
tp @e[type=minecraft:copper_golem,tag=keel_npc_billbot] -105.5 65 232.5 -90 0
tp @e[type=minecraft:copper_golem,x=-104,y=62,z=147,dx=8,dy=10,dz=8] -105.5 65 232.5 -90 0
# the beacon: a 3x3 iron base in the roof, the beacon on top, open sky
fill -100 70 233 -98 70 235 minecraft:iron_block
setblock -99 71 234 minecraft:beacon
fill -101 71 232 -97 71 236 minecraft:air replace minecraft:stripped_dark_oak_log
# the old site: ground level, nothing left
fill -106 64 144 -86 71 157 minecraft:air
fill -106 64 144 -86 64 157 minecraft:soul_soil
fill -106 63 144 -86 63 157 minecraft:soul_soil replace minecraft:air
kill @e[type=minecraft:item,x=-110,y=60,z=140,dx=25,dy=15,dz=20]
# a lane of cobble between the door and the casino's front
fill -96 64 237 -94 64 240 minecraft:cobblestone
setblock -95 67 237 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["","PHANTUM","",""]}}
