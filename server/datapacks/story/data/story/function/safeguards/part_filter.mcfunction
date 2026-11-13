# Filter Cartridge, from the bench at (60,95,78)
execute if predicate story:carries_seal run return run tellraw @s ["", {"text": "The bench is bare. ", "color": "gray", "italic": true}, {"text": "You carry the Seal already.", "color": "white"}]
execute if predicate story:carries_filter run return run tellraw @s ["", {"text": "You have this one. ", "color": "gray", "italic": true}, {"text": "The Filter Cartridge is in your pack.", "color": "white"}]
give @s minecraft:waxed_copper_grate[minecraft:custom_name={"text": "Filter Cartridge", "italic": false, "color": "dark_aqua"},minecraft:lore=[{"text": "From L. Vey's filter bench.", "color": "gray", "italic": false},{"text": "One of the Seal's five sockets.", "color": "gray", "italic": false}],minecraft:custom_data={seal_part:"filter"}]
playsound minecraft:block.chiseled_bookshelf.pickup master @s ~ ~ ~ 1 1
tellraw @s ["", {"text": "Filter Cartridge. ", "color": "gray", "italic": true}, {"text": "One part of the Maker's Seal. Its housing is behind the copper doors.", "color": "white"}]
