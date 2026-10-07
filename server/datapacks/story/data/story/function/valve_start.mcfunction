# OPEN THE GREAT VALVE: a 60 s show, then it resets itself. Anyone, any time.
scoreboard players set #valve story_state 600
fill 82 128 1006 85 134 1009 minecraft:air
fill 82 135 1006 85 135 1009 minecraft:iron_bars[waterlogged=true]
fill 82 127 1006 85 127 1009 minecraft:iron_bars[waterlogged=true]
setblock 83 176 1007 minecraft:water
function story:flood/open
playsound minecraft:block.iron_door.open master @a 83 140 1008 4 0.5
playsound minecraft:block.beacon.activate master @a 83 140 1008 4 0.7
title @a[x=60,y=125,z=990,dx=50,dy=70,dz=40] actionbar {text:"GREAT VALVE: OPEN",color:"aqua",bold:true}
