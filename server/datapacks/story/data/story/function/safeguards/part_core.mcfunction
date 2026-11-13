# Logic Core, from the bench at (64,95,78)
execute if predicate story:carries_seal run return run tellraw @s ["", {"text": "The bench is bare. ", "color": "gray", "italic": true}, {"text": "You carry the Seal already.", "color": "white"}]
execute if predicate story:carries_core run return run tellraw @s ["", {"text": "You have this one. ", "color": "gray", "italic": true}, {"text": "The Logic Core is in your pack.", "color": "white"}]
give @s minecraft:comparator[minecraft:custom_name={"text": "Logic Core", "italic": false, "color": "dark_aqua"},minecraft:lore=[{"text": "From J. Orr's compute rack.", "color": "gray", "italic": false},{"text": "One of the Seal's five sockets.", "color": "gray", "italic": false}],minecraft:custom_data={seal_part:"core"}]
playsound minecraft:block.chiseled_bookshelf.pickup master @s ~ ~ ~ 1 1
tellraw @s ["", {"text": "Logic Core. ", "color": "gray", "italic": true}, {"text": "One part of the Maker's Seal. Its housing is behind the copper doors.", "color": "white"}]
