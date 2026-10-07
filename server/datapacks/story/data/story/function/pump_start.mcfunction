# START MAIN PUMP: a 60 s show, then it resets itself. Anyone, any time, any order.
scoreboard players set #pump story_state 600
fill -101 65 179 -99 65 181 minecraft:iron_block
setblock -100 66 180 minecraft:beacon
playsound minecraft:block.beacon.activate master @a -95 -30 -75 4 0.6
playsound minecraft:block.piston.extend master @a -95 -30 -75 4 0.5
function story:flood/open
title @a[x=-104,y=-34,z=-82,dx=16,dy=10,dz=18] actionbar {text:"Water is flowing. Get what you can.",color:"gold",bold:true}
