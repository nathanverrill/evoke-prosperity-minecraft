# restore the resting state; also run at load, so an interrupted show heals on boot
scoreboard players set #valve story_state 0
setblock 83 176 1007 minecraft:air
fill 82 127 1006 85 127 1009 minecraft:iron_bars
fill 82 128 1006 85 134 1009 minecraft:dirt
fill 82 135 1006 85 135 1009 minecraft:grass_block
# the brook crosses the plug: these four cells were water
setblock 84 135 1007 minecraft:water
setblock 85 135 1007 minecraft:water
setblock 84 135 1008 minecraft:water
setblock 85 135 1009 minecraft:water
fill 82 136 1006 85 137 1009 minecraft:air replace minecraft:water
fill 78 24 996 95 80 1014 minecraft:air replace minecraft:water
fill 78 81 996 95 126 1014 minecraft:air replace minecraft:water
setblock 79 137 1010 minecraft:lever[face=floor,facing=east,powered=false]
function story:flood/settle
