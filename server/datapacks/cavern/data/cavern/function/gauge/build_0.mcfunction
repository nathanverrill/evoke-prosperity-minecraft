# cavern:gauge/build_0 (adventure/gauge/generate.py): the Halyard Water Board's inline gauge and Keel's dry supply main, under the Keel-side terrace.
# 1. Back up region r.-1.0.mca first (oasis-backup-YYYYMMDD-gauge/, compare with cmp).
# 2. forceload query (29 standing chunks), then: forceload add -48 96 -17 127
# 3. function cavern:gauge/build_0, then: forceload remove -48 96 -17 127 (exactly that box; the 29 standing chunks stay)
# 4. yawp region gauge: Cuboid -48 65 104 -29 92 112 (break-blocks, place-blocks, explosions-blocks, place-fluids, ignite-explosives)
# 5. Write the entries in builds/sandbox/NOTES.md and docs/WORLD.md.
setblock -48 65 111 minecraft:coarse_dirt
fill -48 67 107 -48 67 109 minecraft:packed_mud
fill -47 67 110 -47 68 110 minecraft:polished_andesite
fill -46 67 107 -46 67 108 minecraft:calcite
fill -46 67 109 -45 67 109 minecraft:packed_mud
fill -45 67 107 -44 67 108 minecraft:packed_mud
setblock -44 67 109 minecraft:calcite
fill -47 68 106 -47 68 109 minecraft:polished_andesite
fill -46 68 106 -43 68 106 minecraft:polished_andesite
fill -46 68 110 -43 68 110 minecraft:polished_andesite
fill -43 68 107 -43 68 109 minecraft:polished_andesite
setblock -45 71 108 minecraft:polished_deepslate
setblock -44 71 107 minecraft:polished_deepslate
setblock -44 71 109 minecraft:polished_deepslate
setblock -43 71 108 minecraft:polished_deepslate
fill -45 72 108 -45 74 108 minecraft:waxed_oxidized_copper
fill -44 72 107 -44 74 107 minecraft:waxed_oxidized_copper
fill -44 72 109 -44 74 109 minecraft:waxed_oxidized_copper
fill -43 72 108 -43 74 108 minecraft:waxed_oxidized_copper
fill -35 74 108 -35 81 108 minecraft:polished_deepslate
fill -45 75 108 -45 78 108 minecraft:waxed_weathered_copper
fill -44 75 107 -44 78 107 minecraft:waxed_weathered_copper
fill -44 75 109 -44 78 109 minecraft:waxed_weathered_copper
fill -43 75 108 -43 80 108 minecraft:waxed_weathered_copper
setblock -44 79 108 minecraft:waxed_weathered_copper
setblock -43 79 107 minecraft:waxed_weathered_copper
setblock -43 79 109 minecraft:waxed_weathered_copper
fill -42 79 108 -41 81 108 minecraft:waxed_weathered_copper
fill -40 79 107 -40 81 109 minecraft:polished_deepslate
fill -39 79 108 -37 81 108 minecraft:waxed_weathered_copper
setblock -36 79 108 minecraft:waxed_oxidized_copper
fill -35 79 107 -35 81 107 minecraft:polished_deepslate
fill -35 79 109 -35 81 109 minecraft:polished_deepslate
fill -34 79 108 -32 79 108 minecraft:waxed_oxidized_copper
fill -31 79 108 -31 81 108 minecraft:waxed_weathered_copper
fill -30 79 107 -30 90 109 minecraft:polished_deepslate
fill -42 80 107 -41 80 107 minecraft:waxed_weathered_copper
fill -42 80 109 -41 80 109 minecraft:waxed_weathered_copper
fill -39 80 107 -36 80 107 minecraft:waxed_weathered_copper
fill -39 80 109 -36 80 109 minecraft:waxed_weathered_copper
fill -36 80 108 -36 81 108 minecraft:waxed_weathered_copper
fill -34 80 107 -32 80 109 minecraft:waxed_weathered_copper
setblock -31 80 107 minecraft:waxed_weathered_copper
setblock -31 80 109 minecraft:waxed_weathered_copper
fill -34 81 108 -32 81 108 minecraft:waxed_weathered_copper
fill -31 82 106 -31 82 110 minecraft:waxed_copper_bulb[lit=true]
fill -30 82 106 -30 90 106 minecraft:polished_deepslate
fill -30 82 110 -30 90 110 minecraft:polished_deepslate
setblock -31 83 105 minecraft:waxed_copper_bulb[lit=true]
fill -31 83 106 -31 83 110 minecraft:white_concrete
setblock -31 83 111 minecraft:waxed_copper_bulb[lit=true]
fill -30 83 105 -30 89 105 minecraft:polished_deepslate
fill -30 83 111 -30 89 111 minecraft:polished_deepslate
fill -31 84 104 -31 88 104 minecraft:waxed_copper_bulb[lit=true]
fill -31 84 105 -31 85 105 minecraft:red_concrete
setblock -31 84 106 minecraft:black_concrete
fill -31 84 107 -31 85 109 minecraft:white_concrete
setblock -31 84 110 minecraft:black_concrete
fill -31 84 111 -31 88 111 minecraft:lime_concrete
fill -31 84 112 -31 88 112 minecraft:waxed_copper_bulb[lit=true]
fill -30 84 104 -30 88 104 minecraft:polished_deepslate
fill -30 84 112 -30 88 112 minecraft:polished_deepslate
fill -31 85 106 -31 87 106 minecraft:white_concrete
fill -31 85 110 -31 87 110 minecraft:white_concrete
fill -29 85 105 -29 89 105 minecraft:terracotta
fill -32 86 108 -31 86 108 minecraft:black_concrete
fill -31 86 105 -31 88 105 minecraft:white_concrete
fill -31 86 107 -31 89 107 minecraft:white_concrete
setblock -31 86 109 minecraft:white_concrete
fill -29 86 104 -29 88 104 minecraft:terracotta
fill -32 87 109 -31 88 109 minecraft:red_concrete
setblock -31 87 108 minecraft:white_concrete
setblock -31 88 106 minecraft:black_concrete
fill -31 88 108 -31 89 108 minecraft:black_concrete
setblock -31 88 110 minecraft:lime_concrete
fill -29 88 106 -29 90 106 minecraft:terracotta
fill -32 89 110 -31 89 110 minecraft:red_concrete
setblock -31 89 105 minecraft:waxed_copper_bulb[lit=true]
setblock -31 89 106 minecraft:white_concrete
setblock -31 89 109 minecraft:lime_concrete
setblock -31 89 111 minecraft:waxed_copper_bulb[lit=true]
fill -31 90 106 -31 90 110 minecraft:waxed_copper_bulb[lit=true]
setblock -29 90 107 minecraft:terracotta
fill -44 71 108 -44 78 108 minecraft:air
fill -32 82 106 -32 85 110 minecraft:air
fill -32 83 105 -32 89 105 minecraft:air
fill -32 83 111 -32 89 111 minecraft:air
fill -32 84 104 -32 88 104 minecraft:air
fill -32 84 112 -32 88 112 minecraft:air
fill -32 86 106 -32 90 107 minecraft:air
fill -32 86 109 -32 86 110 minecraft:air
fill -32 87 108 -32 90 108 minecraft:air
fill -32 87 110 -32 88 110 minecraft:air
fill -32 89 109 -32 90 109 minecraft:air
fill -32 90 110 -32 90 110 minecraft:air
setblock -48 66 111 minecraft:dead_bush
setblock -44 68 108 minecraft:cauldron
setblock -47 69 108 minecraft:dark_oak_sign[rotation=4]{front_text:{messages:["","KEEL","SUPPLY",""]}}
setblock -34 80 106 minecraft:dark_oak_wall_sign[facing=north]{front_text:{messages:["","HALYARD","WATER BOARD",""]}}
kill @e[type=minecraft:item,x=-50,y=64,z=102,dx=24,dy=30,dz=12]
