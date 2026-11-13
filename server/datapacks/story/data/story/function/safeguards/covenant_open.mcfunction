clear @s minecraft:copper_nugget[minecraft:custom_data~{band:"copper"}] 1
clear @s minecraft:iron_nugget[minecraft:custom_data~{band:"silver"}] 1
clear @s minecraft:netherite_scrap[minecraft:custom_data~{band:"steel"}] 1
give @s minecraft:iron_chain[minecraft:custom_name={"text": "The Covenant", "italic": false, "color": "gold"},minecraft:lore=[{"text": "Copper, silver and steel, interlocked.", "color": "gray", "italic": false},{"text": "It proves people agreed to the rules.", "color": "gray", "italic": false},{"text": "The Conduit Lift opens for it.", "color": "gray", "italic": false}],minecraft:custom_data={covenant:1b}]
playsound minecraft:block.vault.open_shutter master @s ~ ~ ~ 1 0.9
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1
title @s times 10 70 20
title @s title {"text":"THE COVENANT","color":"gold","bold":true}
title @s subtitle {"text":"three bands, one agreement","color":"white"}
tellraw @s ["", {"text": "The bands lock together and the watch turns them. ", "color": "gray", "italic": true}, {"text": "The Covenant comes free.", "color": "white"}]
tellraw @s ["", {"text": "[quest] ", "color": "aqua", "bold": true}, {"text": "The Covenant: made. The Conduit Lift by the riser opens for it.", "color": "aqua"}]
