# One-shot world prep for the vertical slice. Forceload the two areas
# first (see NOTES), run once per world.

# --- Adrian's apartment + hidden workshop, off the cart cutting -------
# A door in the cutting wall opens into a split-level apartment; the
# workshop hides BEHIND the bookshelf wall (lever by the reading stand
# opens an iron door). No shaft drops -- learned with a player.
# retire the first-version basement + shaft
fill -89 54 154 -83 58 160 minecraft:stone
fill -86 55 158 -86 63 158 minecraft:stone
setblock -87 62 158 minecraft:air
# entry: door in the trench wall, landing, three steps down
setblock -86 61 158 minecraft:cobblestone
fill -86 62 158 -86 63 158 minecraft:air
setblock -86 62 158 minecraft:spruce_door[half=lower,facing=south]
setblock -86 63 158 minecraft:spruce_door[half=upper,facing=south]
fill -87 61 157 -85 64 157 minecraft:air
fill -87 60 156 -85 63 156 minecraft:air
setblock -86 61 157 minecraft:spruce_stairs[facing=south]
setblock -86 60 156 minecraft:spruce_stairs[facing=south]
# apartment: floor y58, living space y59..62, under one layer of street rock
fill -90 59 150 -83 62 156 minecraft:air
fill -90 58 150 -83 58 156 minecraft:spruce_planks
fill -90 63 150 -83 63 156 minecraft:stone replace minecraft:air
setblock -85 59 151 minecraft:red_bed[part=foot,facing=north]
setblock -85 59 150 minecraft:red_bed[part=head,facing=north]
setblock -83 59 153 minecraft:furnace[facing=west]
setblock -83 59 154 minecraft:barrel
setblock -84 62 153 minecraft:lantern[hanging=true]
setblock -88 62 151 minecraft:lantern[hanging=true]
# the reading stand and the bookshelf wall that is more than a wall
setblock -89 59 155 minecraft:lectern[has_book=true,facing=east]{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:"For Alex",author:"Adrian Vale",pages:['{"text":"Eleven years I measured. Eleven years the record disagreed. I never had the nerve for the last step.\\n\\nYou might.\\n\\nThe shelf keeps my real work. The lever keeps the shelf."}']}}},Page:0}

fill -90 59 150 -90 62 156 minecraft:bookshelf
setblock -90 59 153 minecraft:iron_door[half=lower,facing=east]
setblock -90 60 153 minecraft:iron_door[half=upper,facing=east]
setblock -89 61 153 minecraft:lever[face=wall,facing=east]
# the workshop, hidden behind the shelf wall
fill -96 59 150 -91 62 156 minecraft:air
fill -96 58 150 -91 58 156 minecraft:polished_deepslate
fill -96 63 150 -91 63 156 minecraft:stone replace minecraft:air
setblock -95 59 151 minecraft:crafting_table
setblock -96 59 152 minecraft:smithing_table
setblock -96 59 154 minecraft:grindstone[face=floor]
setblock -93 59 150 minecraft:cartography_table
fill -96 60 150 -96 62 150 minecraft:exposed_copper
setblock -94 62 153 minecraft:lantern[hanging=true]
setblock -92 59 155 minecraft:chest[facing=north]{Items:[{Slot:4,id:"minecraft:echo_shard",count:8,components:{"minecraft:custom_name":'{"text":"The Chip","color":"aqua","italic":false}'}}]}

# --- Measure stations --------------------------------------------------
# S1 SENSE: tap on the water main itself
setblock -91 -27 -85 minecraft:oak_button[face=wall,facing=east]
# S2 COMPARE: pedestal before the record board
setblock -97 -32 -71 minecraft:weathered_copper
setblock -97 -31 -71 minecraft:stone_button[face=floor]
# S3 TRACE: on the riser grate
setblock -90 -8 -54 minecraft:copper_block
setblock -90 -7 -54 minecraft:stone_button[face=floor]

# --- the choice: two levers in the pump room ---------------------------
setblock -95 -32 -75 minecraft:copper_block
setblock -93 -32 -75 minecraft:copper_block
setblock -95 -31 -75 minecraft:lever[face=floor]
setblock -93 -31 -75 minecraft:lever[face=floor]
setblock -95 -32 -76 minecraft:weathered_copper
setblock -93 -32 -76 minecraft:weathered_copper
setblock -95 -31 -76 minecraft:oak_sign[rotation=0]{front_text:{messages:['{"text":"VERIFY"}','{"text":"publish signed"}','{"text":"evidence"}','{"text":""}']}}
setblock -93 -31 -76 minecraft:oak_sign[rotation=0]{front_text:{messages:['{"text":"MAP ESCAPE"}','{"text":"a quiet route"}','{"text":"out, alone"}','{"text":""}']}}

# --- Site 6 marker in the mine room ------------------------------------
setblock -101 28 -92 minecraft:oak_sign[rotation=8]{front_text:{messages:['{"text":"SITE 6","color":"dark_red"}','{"text":"old works"}','{"text":"authorized"}','{"text":"personnel only"}']}}
