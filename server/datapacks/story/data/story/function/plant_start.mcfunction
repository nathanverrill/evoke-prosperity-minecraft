# START ASSEMBLY LINE: a 60 s show, then it resets itself. Anyone, any time.
scoreboard players set #plant story_state 600
function story:plant/all_off
playsound minecraft:block.beacon.deactivate master @a 58 100 88 4 0.5
playsound minecraft:block.piston.extend master @a 58 100 88 4 0.5
title @a[x=44,y=88,z=72,dx=30,dy=30,dz=30] actionbar {text:"ASSEMBLY LINE: STARTING",color:"gold",bold:true}
