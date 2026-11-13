# the Seal's housing: four parts and Adrian's Watch make the Maker's Seal
execute if predicate story:carries_seal run return run tellraw @s ["", {"text": "The housing is empty. ", "color": "gray", "italic": true}, {"text": "The Seal is yours. The lifts up to the summit open for it.", "color": "white"}]
execute if predicate story:carries_filter if predicate story:carries_notes if predicate story:carries_core if predicate story:carries_coupling if predicate story:carries_watch run return run function story:safeguards/seal_open
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.8
tellraw @s ["", {"text": "Five sockets. ", "color": "gray", "italic": true}, {"text": "The housing opens only when all five are filled.", "color": "white"}]
execute unless predicate story:carries_filter run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "the Filter Cartridge, from L. Vey's bench", "color": "dark_aqua"}]
execute unless predicate story:carries_notes run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "the Field Notes, from S. Anik's desk", "color": "dark_aqua"}]
execute unless predicate story:carries_core run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "the Logic Core, from J. Orr's rack", "color": "dark_aqua"}]
execute unless predicate story:carries_coupling run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "the Drive Coupling, from R. Okafor's bench", "color": "dark_aqua"}]
execute unless predicate story:carries_watch run tellraw @s ["", {"text": "  missing: ", "color": "gray"}, {"text": "Adrian's Watch, from Bi11bot", "color": "dark_aqua"}]
