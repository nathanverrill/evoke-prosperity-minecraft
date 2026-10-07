# v35: the Halyard tower gets a way in and a starter run; a clue on the canopy roof, seen only from above
# the doorway: through the one-block north wall onto the plaza
fill -8 93 93 -7 95 93 minecraft:air
# the starter run: prismarine jump-blocks, each one higher across a one-block gap, to the first scaffolding (x -16, y 105)
fill -15 93 95 -9 104 109 minecraft:air replace minecraft:prismarine
setblock -10 93 96 minecraft:prismarine
setblock -12 94 96 minecraft:prismarine
setblock -14 95 96 minecraft:prismarine
setblock -14 96 98 minecraft:prismarine
setblock -14 97 100 minecraft:prismarine
setblock -14 98 102 minecraft:prismarine
setblock -12 99 102 minecraft:prismarine
setblock -10 100 102 minecraft:prismarine
setblock -10 101 104 minecraft:prismarine
setblock -12 102 104 minecraft:prismarine
setblock -14 103 104 minecraft:prismarine
setblock -14 104 106 minecraft:prismarine
setblock -15 104 106 minecraft:prismarine
# the outside run: off the west-wall scaffolding onto the old diorite ledge, then up the outside to the pyramid's rim (x -17, z 122)
setblock -19 103 108 minecraft:prismarine
setblock -19 104 110 minecraft:prismarine
setblock -19 105 112 minecraft:prismarine
setblock -19 106 114 minecraft:prismarine
setblock -19 107 116 minecraft:prismarine
setblock -19 108 118 minecraft:prismarine
setblock -19 109 120 minecraft:prismarine
setblock -19 110 122 minecraft:prismarine
# the canopy: pillars, an underside of deepslate tiles, and on top (y 100) an arrow only someone above can see
fill -12 93 88 -12 98 88 minecraft:polished_deepslate
fill -3 93 88 -3 98 88 minecraft:polished_deepslate
fill -12 93 92 -12 98 92 minecraft:polished_deepslate
fill -3 93 92 -3 98 92 minecraft:polished_deepslate
fill -12 99 87 -3 99 92 minecraft:deepslate_tiles
fill -12 100 87 -3 100 92 minecraft:deepslate_tiles
fill -8 100 88 -7 100 88 minecraft:prismarine
fill -8 100 89 -7 100 89 minecraft:prismarine
fill -10 100 90 -5 100 90 minecraft:prismarine
fill -9 100 91 -6 100 91 minecraft:prismarine
fill -8 100 92 -7 100 92 minecraft:sea_lantern
