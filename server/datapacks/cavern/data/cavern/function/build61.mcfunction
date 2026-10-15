# v61: Adrian's apartment bigger and open: no bookshelf door, a back room with stairs, a second floor (Adrian's study), the beacon on the new roof (adventure/apartment/generate.py). Force-load chunks [-7,13] [-7,14] [-6,13] [-6,14] first.
# the bookshelf wall: door, lever and button out, a three-wide archway
fill -97 65 231 -97 67 233 minecraft:air
setblock -96 67 232 minecraft:air
setblock -98 66 231 minecraft:air
# the old beacon and its base off the old roof
fill -103 70 229 -95 72 237 minecraft:air replace minecraft:beacon
fill -103 70 229 -95 72 237 minecraft:air replace minecraft:yellow_stained_glass
fill -103 70 229 -95 72 237 minecraft:air replace minecraft:iron_block
# the back room: clear the yard strip, ground, floor, walls
fill -108 64 223 -92 73 227 minecraft:air
fill -108 63 223 -92 63 227 minecraft:dirt replace #minecraft:replaceable
fill -107 64 224 -93 64 227 minecraft:spruce_planks
fill -108 64 223 -92 69 223 minecraft:smooth_sandstone
fill -108 64 223 -108 69 227 minecraft:smooth_sandstone
fill -92 64 223 -92 69 227 minecraft:smooth_sandstone
fill -108 64 223 -92 64 223 minecraft:cut_sandstone
fill -108 69 223 -92 69 223 minecraft:cut_sandstone
# archways in the old back wall: from the living room and from Bi11bot's room
fill -95 65 228 -93 67 228 minecraft:air
fill -104 65 228 -102 67 228 minecraft:air
# the second floor: planks over both floors' ceilings
fill -107 69 224 -93 69 235 minecraft:spruce_planks
# the stairs: two wide along the back wall, rising toward Bi11bot's end; solid under each step
fill -94 65 224 -94 65 225 minecraft:spruce_stairs[facing=west]
fill -95 65 224 -95 65 225 minecraft:spruce_planks
fill -95 66 224 -95 66 225 minecraft:spruce_stairs[facing=west]
fill -96 65 224 -96 66 225 minecraft:spruce_planks
fill -96 67 224 -96 67 225 minecraft:spruce_stairs[facing=west]
fill -97 65 224 -97 67 225 minecraft:spruce_planks
fill -97 68 224 -97 68 225 minecraft:spruce_stairs[facing=west]
fill -97 69 224 -94 69 225 minecraft:air
# second floor walls, windows, the new roof
fill -108 70 223 -92 73 223 minecraft:smooth_sandstone
fill -108 70 236 -92 73 236 minecraft:smooth_sandstone
fill -108 70 223 -108 73 236 minecraft:smooth_sandstone
fill -92 70 223 -92 73 236 minecraft:smooth_sandstone
fill -108 73 223 -92 73 223 minecraft:cut_sandstone
fill -108 73 236 -92 73 236 minecraft:cut_sandstone
fill -108 73 223 -108 73 236 minecraft:cut_sandstone
fill -92 73 223 -92 73 236 minecraft:cut_sandstone
fill -105 71 223 -105 72 223 minecraft:glass_pane
fill -105 71 236 -105 72 236 minecraft:glass_pane
fill -104 71 223 -104 72 223 minecraft:glass_pane
fill -104 71 236 -104 72 236 minecraft:glass_pane
fill -100 71 223 -100 72 223 minecraft:glass_pane
fill -100 71 236 -100 72 236 minecraft:glass_pane
fill -99 71 223 -99 72 223 minecraft:glass_pane
fill -99 71 236 -99 72 236 minecraft:glass_pane
fill -96 71 223 -96 72 223 minecraft:glass_pane
fill -96 71 236 -96 72 236 minecraft:glass_pane
fill -95 71 223 -95 72 223 minecraft:glass_pane
fill -95 71 236 -95 72 236 minecraft:glass_pane
fill -108 71 226 -108 72 226 minecraft:glass_pane
fill -92 71 226 -92 72 226 minecraft:glass_pane
fill -108 71 227 -108 72 227 minecraft:glass_pane
fill -92 71 227 -92 72 227 minecraft:glass_pane
fill -108 71 231 -108 72 231 minecraft:glass_pane
fill -92 71 231 -92 72 231 minecraft:glass_pane
fill -108 71 232 -108 72 232 minecraft:glass_pane
fill -92 71 232 -92 72 232 minecraft:glass_pane
fill -108 71 233 -108 72 233 minecraft:glass_pane
fill -92 71 233 -92 72 233 minecraft:glass_pane
fill -108 74 223 -92 74 236 minecraft:cut_sandstone
# the beacon on the new roof: 3x3 iron, the beacon, yellow glass for a gold beam
fill -101 75 229 -99 75 231 minecraft:iron_block
setblock -100 76 230 minecraft:beacon
setblock -100 77 230 minecraft:yellow_stained_glass
# the study: a rail round the stairwell, a rug, lanterns, Adrian's books, his vault
fill -97 70 226 -94 70 226 minecraft:spruce_fence
fill -93 70 224 -93 70 225 minecraft:spruce_fence
fill -107 70 227 -93 70 235 minecraft:brown_carpet replace minecraft:air
fill -107 70 224 -98 70 226 minecraft:brown_carpet replace minecraft:air
setblock -104 73 226 minecraft:lantern[hanging=true]
setblock -100 73 226 minecraft:lantern[hanging=true]
setblock -104 73 231 minecraft:lantern[hanging=true]
setblock -100 73 231 minecraft:lantern[hanging=true]
setblock -96 73 231 minecraft:lantern[hanging=true]
setblock -104 73 234 minecraft:lantern[hanging=true]
setblock -96 73 234 minecraft:lantern[hanging=true]
fill -107 70 229 -107 72 235 minecraft:bookshelf
fill -93 70 229 -93 72 235 minecraft:bookshelf
setblock -107 71 225 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["","ADRIAN'S","STUDY",""]}}
# the red bed from the living room, upstairs against the front wall
fill -93 65 229 -93 65 230 minecraft:air replace minecraft:red_bed
setblock -101 70 234 minecraft:red_bed[facing=south,part=foot]
setblock -101 70 235 minecraft:red_bed[facing=south,part=head]
function cavern:build62
kill @e[type=minecraft:item,x=-110,y=60,z=221,dx=22,dy=20,dz=18]
