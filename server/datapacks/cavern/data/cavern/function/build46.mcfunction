# v46: the win path's vaults (2026-10-09). Re-placing a vault forgets who it has paid, so story:reset runs this.
# the Measure, in the Glitter Drop's geode (first placed by hub/build_0)
setblock 211 -47 249 minecraft:vault{config:{key_item:{id:"minecraft:trial_key",count:1},loot_table:"cavern:the_measure"}}
# the Schematic, inside the Assembly Plant behind its copper doors; the key is a copper ingot
setblock 54 94 85 minecraft:waxed_cut_copper
setblock 54 95 85 minecraft:vault{config:{key_item:{id:"minecraft:copper_ingot",count:1},loot_table:"cavern:the_schematic"}}
setblock 53 95 84 minecraft:waxed_copper_bulb[lit=true]
setblock 55 95 84 minecraft:waxed_copper_bulb[lit=true]
# the Conduit, beside the Great Valve on the summit; the key is a bucket of water
setblock 76 135 1013 minecraft:polished_deepslate
setblock 76 136 1013 minecraft:vault{config:{key_item:{id:"minecraft:water_bucket",count:1},loot_table:"cavern:the_conduit"}}
setblock 75 136 1013 minecraft:sea_lantern
setblock 77 136 1013 minecraft:sea_lantern
