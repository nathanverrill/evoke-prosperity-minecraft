# v41: holes by the house filled; Hall signs to the Salt Works and Freetown (adventure/mines_way/generate.py)
fill -95 50 156 -80 63 164 minecraft:coarse_dirt replace minecraft:air
fill -95 50 156 -80 63 164 minecraft:coarse_dirt replace minecraft:cave_air
fill -95 64 156 -80 64 164 minecraft:soul_soil replace minecraft:air
setblock -58 -37 -63 minecraft:oak_sign[rotation=4]{front_text:{messages:["SALT WORKS","& FREETOWN","ahead, then","right -->"]}}
setblock -52 -37 -60 minecraft:oak_sign[rotation=4]{front_text:{messages:["SALT WORKS","& FREETOWN","turn right","-->"]}}
kill @e[type=minecraft:item,x=-96,y=50,z=155,dx=17,dy=16,dz=10]
