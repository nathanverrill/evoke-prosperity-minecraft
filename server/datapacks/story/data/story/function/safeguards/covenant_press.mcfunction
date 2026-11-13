# the Covenant's housing: three bands and Adrian's Watch make the Covenant
execute if predicate story:carries_covenant run return run tellraw @s ["", {"text": "The housing is empty. ", "color": "gray", "italic": true}, {"text": "The Covenant is yours. The Conduit Lift opens for it.", "color": "white"}]
execute if predicate story:carries_copper_band if predicate story:carries_silver_band if predicate story:carries_steel_band if predicate story:carries_watch run return run function story:safeguards/covenant_open
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.8
tellraw @s ["", {"text": "Three grooves and a keyhole. ", "color": "gray", "italic": true}, {"text": "It locks only with every band in place, and the watch to turn it.", "color": "white"}]
execute unless predicate story:carries_copper_band run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "the Copper Band, A. Phantum's plinth", "color": "dark_aqua"}]
execute unless predicate story:carries_silver_band run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "the Silver Band, L. Veyra's plinth", "color": "dark_aqua"}]
execute unless predicate story:carries_steel_band run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "the Steel Band, M. Vale's plinth", "color": "dark_aqua"}]
execute unless predicate story:carries_watch run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "Adrian's Watch, from Bi11bot", "color": "dark_aqua"}]
