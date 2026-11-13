# v70: the safeguards as things (adventure/safeguards/generate.py, 2026-11-13).
# Its three places are in the standing force-loaded chunks (3,4..4,5; 4,63; -7,-5): no forceload add or remove.
# Halyard, the Assembly Plant: four benches on the north wall, nameplates and buttons facing the floor
setblock 60 95 78 minecraft:waxed_exposed_copper_grate
setblock 61 95 78 minecraft:polished_andesite
setblock 60 96 78 minecraft:brewing_stand
setblock 61 96 78 minecraft:waxed_copper_bulb[lit=true]
setblock 60 95 79 minecraft:stone_button[face=wall,facing=south]
setblock 61 95 79 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["L. VEY", "water filters", "", "button: take"]},is_waxed:1b}
setblock 62 95 78 minecraft:chiseled_bookshelf[facing=south]
setblock 63 95 78 minecraft:polished_andesite
setblock 62 96 78 minecraft:candle[candles=3,lit=true]
setblock 63 96 78 minecraft:air
setblock 62 95 79 minecraft:stone_button[face=wall,facing=south]
setblock 63 95 79 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["S. ANIK", "research", "", "button: take"]},is_waxed:1b}
setblock 64 95 78 minecraft:crafter[orientation=up_south]
setblock 65 95 78 minecraft:polished_andesite
setblock 64 96 78 minecraft:waxed_copper_bulb[lit=true]
setblock 65 96 78 minecraft:comparator[facing=north]
setblock 64 95 79 minecraft:stone_button[face=wall,facing=south]
setblock 65 95 79 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["J. ORR", "compute", "", "button: take"]},is_waxed:1b}
setblock 66 95 78 minecraft:smithing_table
setblock 67 95 78 minecraft:polished_andesite
setblock 66 96 78 minecraft:grindstone[face=floor,facing=south]
setblock 67 96 78 minecraft:lightning_rod
setblock 66 95 79 minecraft:stone_button[face=wall,facing=south]
setblock 67 95 79 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["R. OKAFOR", "engineer, Astra", "", "button: take"]},is_waxed:1b}
# the Seal's housing, where the Schematic's vault stood
setblock 54 95 85 minecraft:waxed_chiseled_copper
setblock 54 96 85 minecraft:waxed_copper_bulb[lit=true]
setblock 54 95 86 minecraft:stone_button[face=wall,facing=south]
setblock 54 96 86 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["MAKER'S SEAL", "four parts", "and the watch", "button: set them"]},is_waxed:1b}
# Oasis, the founders' bench: three plinths beside the Great Valve
setblock 73 136 1011 minecraft:polished_deepslate
setblock 73 137 1011 minecraft:waxed_copper_block
setblock 74 137 1011 minecraft:stone_button[face=wall,facing=east]
setblock 74 136 1011 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["A. PHANTUM", "copper band", "", "button: take"]},is_waxed:1b}
setblock 73 136 1013 minecraft:polished_deepslate
setblock 73 137 1013 minecraft:iron_block
setblock 74 137 1013 minecraft:stone_button[face=wall,facing=east]
setblock 74 136 1013 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["L. VEYRA", "silver band", "", "button: take"]},is_waxed:1b}
setblock 73 136 1015 minecraft:polished_deepslate
setblock 73 137 1015 minecraft:lodestone
setblock 74 137 1015 minecraft:stone_button[face=wall,facing=east]
setblock 74 136 1015 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["M. VALE", "steel band", "", "button: take"]},is_waxed:1b}
# the Covenant's housing, where the Conduit's vault stood
setblock 76 136 1013 minecraft:waxed_chiseled_copper
setblock 76 137 1013 minecraft:waxed_copper_bulb[lit=true]
setblock 76 136 1014 minecraft:stone_button[face=wall,facing=south]
setblock 76 137 1014 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["THE COVENANT", "three bands", "and the watch", "button: set them"]},is_waxed:1b}
# Site 6 pump room: the old mine key, on the wall by the lift booth
setblock -101 -32 -72 minecraft:stone_button[face=wall,facing=east]
setblock -101 -31 -72 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["OLD MINE KEY", "opens the crystal", "under Freetown", "button: take"]},is_waxed:1b}
setblock -101 -30 -72 minecraft:tripwire_hook[facing=east]
