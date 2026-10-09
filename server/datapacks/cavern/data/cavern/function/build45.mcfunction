# v45: the sign sweep (2026-10-08). Signs that only narrated, or pointed at the retired cart lines, ramp and shaft, are gone.
# What stays: the labels on levers, buttons, lift pads and the three hall mouths, the drop and pipe instructions, PHANTUM, QUARRY, the NPC name boards.
fill -99 27 -87 -99 27 -87 minecraft:air replace #minecraft:all_signs
fill -95 -7 -47 -95 -7 -47 minecraft:air replace #minecraft:all_signs
fill -59 -37 -63 -59 -37 -63 minecraft:air replace #minecraft:all_signs
fill -59 -37 -61 -59 -37 -61 minecraft:air replace #minecraft:all_signs
fill -143 66 173 -143 66 173 minecraft:air replace #minecraft:all_signs
fill -144 66 171 -144 66 171 minecraft:air replace #minecraft:all_signs
fill -143 65 169 -143 65 169 minecraft:air replace #minecraft:all_signs
fill -69 -37 61 -69 -37 61 minecraft:air replace #minecraft:all_signs
fill 54 93 94 54 93 94 minecraft:air replace #minecraft:all_signs
fill -68 67 240 -68 67 240 minecraft:air replace #minecraft:all_signs
fill -136 70 128 -136 70 128 minecraft:air replace #minecraft:all_signs
fill -135 70 128 -135 70 128 minecraft:air replace #minecraft:all_signs
fill -58 -37 -63 -58 -37 -63 minecraft:air replace #minecraft:all_signs
fill -52 -37 -60 -52 -37 -60 minecraft:air replace #minecraft:all_signs
fill -99 28 -88 -99 28 -88 minecraft:air replace #minecraft:all_signs
fill -142 65 166 -142 65 166 minecraft:air replace #minecraft:all_signs
fill -20 65 189 -20 65 189 minecraft:air replace #minecraft:all_signs
fill 550 68 278 550 68 278 minecraft:air replace #minecraft:all_signs
fill 60 149 1092 60 149 1092 minecraft:air replace #minecraft:all_signs
fill -70 -38 30 -70 -38 30 minecraft:air replace #minecraft:all_signs
fill 45 147 501 45 147 501 minecraft:air replace #minecraft:all_signs
fill -7 65 184 -7 65 184 minecraft:air replace #minecraft:all_signs
fill -6 64 184 -6 64 184 minecraft:air replace #minecraft:all_signs
fill -101 28 -92 -101 28 -92 minecraft:air replace #minecraft:all_signs
fill 0 -9 213 0 -9 213 minecraft:air replace #minecraft:all_signs
fill 69 -26 180 69 -26 180 minecraft:air replace #minecraft:all_signs
fill 70 -26 182 70 -26 182 minecraft:air replace #minecraft:all_signs
fill 1 66 186 1 66 186 minecraft:air replace #minecraft:all_signs
fill -24 92 112 -24 92 112 minecraft:air replace #minecraft:all_signs
fill -21 92 114 -21 92 114 minecraft:air replace #minecraft:all_signs
fill -91 -28 -73 -91 -28 -73 minecraft:air replace #minecraft:all_signs
# the junction sign on the Hall floor, reworded for people who arrive from Freetown
setblock -36 -37 -87 minecraft:oak_sign[rotation=4]{front_text:{messages:["<-- LAKE, HEART","GARDEN -->","SALT WORKS -->","FREETOWN -->"]}}
# the Freetown end of the tunnel: it is the way to the story caverns now
setblock 64 -45 43 minecraft:oak_sign[rotation=8]{front_text:{messages:["SALT WORKS","THE HALL","SITE 6","through here"]}}
kill @e[type=minecraft:item,nbt={Item:{id:"minecraft:oak_sign"}}]
