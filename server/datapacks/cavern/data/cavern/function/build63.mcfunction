# v63: the apartment's stairwell opened over all four steps (heads hit the second floor), its rail moved out; the red bed upstairs. Force-load chunks [-7,13] [-7,14] [-6,13] [-6,14] first.
fill -95 70 224 -95 70 225 minecraft:air replace minecraft:spruce_fence
fill -95 69 224 -94 69 225 minecraft:air
fill -95 70 226 -94 70 226 minecraft:spruce_fence
fill -93 70 224 -93 70 225 minecraft:spruce_fence
fill -93 65 229 -93 65 230 minecraft:air replace minecraft:red_bed
fill -101 70 234 -101 70 235 minecraft:air
setblock -101 70 234 minecraft:red_bed[facing=south,part=foot]
setblock -101 70 235 minecraft:red_bed[facing=south,part=head]
kill @e[type=minecraft:item,x=-110,y=60,z=221,dx=22,dy=20,dz=18]
