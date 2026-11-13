# the Silver Band, from the plinth at (73,137,1013)
execute if predicate story:carries_covenant run return run tellraw @s ["", {"text": "The plinth is bare. ", "color": "gray", "italic": true}, {"text": "You carry the Covenant already.", "color": "white"}]
execute if predicate story:carries_silver_band run return run tellraw @s ["", {"text": "You have this one. ", "color": "gray", "italic": true}, {"text": "The Silver Band is in your pack.", "color": "white"}]
give @s minecraft:iron_nugget[minecraft:custom_name={"text": "Silver Band", "italic": false, "color": "dark_aqua"},minecraft:lore=[{"text": "L. VEYRA", "color": "gray", "italic": false},{"text": "One of the Covenant's three bands.", "color": "gray", "italic": false}],minecraft:custom_data={band:"silver"}]
playsound minecraft:block.chain.place master @s ~ ~ ~ 1 1
tellraw @s ["", {"text": "The Silver Band. ", "color": "gray", "italic": true}, {"text": "One of the Covenant's three. Its housing is beside the Great Valve.", "color": "white"}]
