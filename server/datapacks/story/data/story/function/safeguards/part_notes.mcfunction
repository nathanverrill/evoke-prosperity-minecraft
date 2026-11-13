# Field Notes, from the bench at (62,95,78)
execute if predicate story:carries_seal run return run tellraw @s ["", {"text": "The bench is bare. ", "color": "gray", "italic": true}, {"text": "You carry the Seal already.", "color": "white"}]
execute if predicate story:carries_notes run return run tellraw @s ["", {"text": "You have this one. ", "color": "gray", "italic": true}, {"text": "The Field Notes is in your pack.", "color": "white"}]
give @s minecraft:book[minecraft:custom_name={"text": "Field Notes", "italic": false, "color": "dark_aqua"},minecraft:lore=[{"text": "From S. Anik's research desk.", "color": "gray", "italic": false},{"text": "One of the Seal's five sockets.", "color": "gray", "italic": false}],minecraft:custom_data={seal_part:"notes"}]
playsound minecraft:block.chiseled_bookshelf.pickup master @s ~ ~ ~ 1 1
tellraw @s ["", {"text": "Field Notes. ", "color": "gray", "italic": true}, {"text": "One part of the Maker's Seal. Its housing is behind the copper doors.", "color": "white"}]
