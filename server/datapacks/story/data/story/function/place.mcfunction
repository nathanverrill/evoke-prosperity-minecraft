# One-shot world prep for the vertical slice. Forceload the two areas
# first (see NOTES), run once per world.

# --- Adrian's workshop, under the street by the old station ------------
fill -89 55 154 -83 58 160 minecraft:air
fill -89 54 154 -83 54 160 minecraft:spruce_planks
fill -89 55 154 -89 57 160 minecraft:bookshelf
fill -83 55 154 -83 57 160 minecraft:bookshelf
fill -88 55 154 -84 57 154 minecraft:bookshelf
fill -88 55 160 -84 57 160 minecraft:bookshelf
setblock -86 57 157 minecraft:lantern[hanging=false]
setblock -88 55 155 minecraft:crafting_table
setblock -84 55 155 minecraft:smithing_table
# the shaft; the entrance is a lit opening in the cart-cutting wall
# (a street hatch here reads as track decking -- learned with a player)
fill -86 58 158 -86 63 158 minecraft:air
fill -86 55 158 -86 63 158 minecraft:ladder[facing=south]
setblock -86 64 158 minecraft:cobblestone
setblock -87 62 158 minecraft:sea_lantern
# Adrian's message
setblock -86 55 155 minecraft:lectern[has_book=true,facing=south]{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:"For Alex",author:"Adrian Vale",pages:['{"text":"The chip in the chest is a key. The copper golem at the kiosk answers to it.\n\nEleven years I measured. Eleven years the record disagreed. I never had the nerve for the last step.\n\nYou might."}']}}},Page:0}
# the chip
setblock -84 55 159 minecraft:chest[facing=west]{Items:[{Slot:4,id:"minecraft:echo_shard",count:1,components:{"minecraft:custom_name":'{"text":"The Chip","color":"aqua","italic":false}'}}]}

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
