kill @e[type=minecraft:chest_minecart,x=-80,y=-9,z=-120,dx=10,dy=12,dz=30]
fill -75 -1 -126 -75 -1 -124 minecraft:air replace #minecraft:rails
fill -77 -2 -127 -73 -2 -94 minecraft:dark_oak_planks
fill -77 -6 -126 -77 -3 -126 minecraft:dark_oak_log replace minecraft:air
fill -73 -6 -126 -73 -3 -126 minecraft:dark_oak_log replace minecraft:air
setblock -75 2 -126 minecraft:lantern[hanging=true]
fill -77 -6 -119 -77 -3 -119 minecraft:dark_oak_log replace minecraft:air
fill -73 -6 -119 -73 -3 -119 minecraft:dark_oak_log replace minecraft:air
setblock -75 2 -119 minecraft:lantern[hanging=true]
fill -77 -6 -112 -77 -3 -112 minecraft:dark_oak_log replace minecraft:air
fill -73 -6 -112 -73 -3 -112 minecraft:dark_oak_log replace minecraft:air
setblock -75 2 -112 minecraft:lantern[hanging=true]
fill -77 -6 -105 -77 -3 -105 minecraft:dark_oak_log replace minecraft:air
fill -73 -6 -105 -73 -3 -105 minecraft:dark_oak_log replace minecraft:air
setblock -75 2 -105 minecraft:lantern[hanging=true]
fill -77 -6 -98 -77 -3 -98 minecraft:dark_oak_log replace minecraft:air
fill -73 -6 -98 -73 -3 -98 minecraft:dark_oak_log replace minecraft:air
setblock -75 2 -98 minecraft:lantern[hanging=true]
fill -73 -1 -127 -73 -1 -94 minecraft:dark_oak_fence replace minecraft:air
fill -77 -1 -127 -77 -1 -102 minecraft:dark_oak_fence replace minecraft:air
fill -77 -1 -99 -77 -1 -98 minecraft:dark_oak_fence replace minecraft:air
fill -77 -1 -94 -77 -1 -94 minecraft:dark_oak_fence replace minecraft:air
fill -76 -1 -94 -74 -1 -94 minecraft:dark_oak_fence replace minecraft:air
fill -78 -2 -101 -78 -2 -100 minecraft:dark_oak_planks
fill -79 -3 -101 -79 -3 -100 minecraft:dark_oak_stairs[facing=east]
fill -80 -4 -101 -80 -4 -100 minecraft:dark_oak_stairs[facing=east]
fill -81 -5 -101 -81 -5 -100 minecraft:dark_oak_stairs[facing=east]
fill -82 -6 -101 -82 -6 -100 minecraft:dark_oak_stairs[facing=east]
fill -83 -7 -101 -83 -7 -100 minecraft:dark_oak_stairs[facing=east]
summon minecraft:chest_minecart -74.5 -1.0 -112.5
setblock -74 -1 -116 minecraft:vault[facing=west]{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"minecraft:chests/abandoned_mineshaft"}}
