# restore the resting state; also run at load, so an interrupted show heals on boot
scoreboard players set #pump story_state 0
fill -99 -29 -67 -96 -29 -67 minecraft:redstone_block
setblock -100 66 180 minecraft:air
fill -101 65 179 -99 65 181 minecraft:cobblestone
setblock -95 -31 -75 minecraft:lever[face=floor,powered=false]
function story:flood/settle
playsound minecraft:block.beacon.deactivate master @a -95 -30 -75 4 0.6
