# the bell: the grand finale, 90 s, then it resets itself. Anyone, any time.
scoreboard players set #final story_state 900
setblock 533 65 277 minecraft:beacon
setblock 559 65 277 minecraft:beacon
setblock 557 65 284 minecraft:beacon
setblock 531 65 290 minecraft:beacon
setblock 533 66 277 minecraft:cyan_stained_glass
setblock 559 66 277 minecraft:lime_stained_glass
setblock 557 66 284 minecraft:yellow_stained_glass
setblock 531 66 290 minecraft:magenta_stained_glass
playsound minecraft:ui.toast.challenge_complete master @a 545 70 285 4 1
playsound minecraft:block.beacon.activate master @a 545 70 285 4 0.8
title @a[x=515,y=50,z=255,dx=60,dy=60,dz=60] actionbar {text:"WELLSPRING",color:"green",bold:true}
