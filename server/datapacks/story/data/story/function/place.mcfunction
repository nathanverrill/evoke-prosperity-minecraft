# One-shot world prep for the vertical slice. Forceload first (NOTES).

# --- retire every earlier version of the apartment ---------------------
fill -89 54 154 -83 58 160 minecraft:stone
fill -86 55 158 -86 63 158 minecraft:stone
fill -96 58 150 -83 63 157 minecraft:stone
setblock -86 62 158 minecraft:stone
setblock -86 63 158 minecraft:stone
setblock -87 62 158 minecraft:stone

# --- Adrian's house: street level, with the west-wing workshop --------
# shell (house spans x -104..-88; workshop is everything west of the shelf)
fill -104 64 146 -88 64 154 minecraft:cut_sandstone
fill -103 64 147 -89 64 153 minecraft:spruce_planks
fill -104 65 146 -88 68 146 minecraft:smooth_sandstone
fill -104 65 154 -88 68 154 minecraft:smooth_sandstone
fill -104 65 147 -104 68 153 minecraft:smooth_sandstone
fill -88 65 147 -88 68 153 minecraft:smooth_sandstone
fill -104 65 146 -104 68 146 minecraft:cut_sandstone
fill -88 65 146 -88 68 146 minecraft:cut_sandstone
fill -104 65 154 -104 68 154 minecraft:cut_sandstone
fill -88 65 154 -88 68 154 minecraft:cut_sandstone
fill -104 69 146 -88 69 154 minecraft:cut_sandstone
fill -103 65 147 -89 68 153 minecraft:air
# door + windows (east room only; the workshop shows no windows)
setblock -91 65 154 minecraft:spruce_door[half=lower,facing=north]
setblock -91 66 154 minecraft:spruce_door[half=upper,facing=north]
setblock -90 66 154 minecraft:glass_pane
setblock -88 66 150 minecraft:glass_pane
setblock -88 66 151 minecraft:glass_pane
# apartment (east room)
setblock -89 65 147 minecraft:red_bed[part=head,facing=south]
setblock -89 65 148 minecraft:red_bed[part=foot,facing=south]
setblock -89 65 152 minecraft:furnace[facing=west]
setblock -89 65 153 minecraft:barrel
setblock -91 68 150 minecraft:lantern[hanging=true]
setblock -92 65 149 minecraft:lectern[has_book=true,facing=east]{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:"For Alex",author:"Adrian Vale",pages:['{"text":"[Archived message. Adrian Vale, to his son Alex.]\\n\\nEleven years I measured. Eleven years the record disagreed. I never had the nerve for the last step.\\n\\nYou might.\\n\\nThe shelf keeps my real work. The lever keeps the shelf."}']}}},Page:0}
# the shelf wall with the hidden iron door
fill -93 65 147 -93 68 153 minecraft:bookshelf
setblock -93 65 150 minecraft:iron_door[half=lower,facing=east]
setblock -93 66 150 minecraft:iron_door[half=upper,facing=east]
setblock -92 67 150 minecraft:lever[face=wall,facing=east]
# the workshop wing, behind the shelf -- B1llbot's room
setblock -103 65 147 minecraft:chest[facing=south]{Items:[{Slot:4,id:"minecraft:echo_shard",count:8,components:{"minecraft:custom_name":'{"text":"The Chip","color":"aqua","italic":false}'}}]}
setblock -103 65 149 minecraft:crafting_table
setblock -103 65 151 minecraft:smithing_table
setblock -103 65 153 minecraft:grindstone[face=floor]
setblock -94 65 147 minecraft:cartography_table
fill -103 65 150 -103 67 150 minecraft:exposed_copper
setblock -99 68 150 minecraft:lantern[hanging=true]
setblock -95 68 150 minecraft:lantern[hanging=true]
# B1llbot himself moves in (from wherever keel_npcs stood him)
execute positioned -49 65 208 run tp @e[type=minecraft:copper_golem,sort=nearest,limit=1,distance=..300] -101.5 65.0 150.5

# --- Measure stations --------------------------------------------------
setblock -91 -27 -85 minecraft:oak_button[face=wall,facing=east]
setblock -97 -32 -71 minecraft:weathered_copper
setblock -97 -31 -71 minecraft:stone_button[face=floor]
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
