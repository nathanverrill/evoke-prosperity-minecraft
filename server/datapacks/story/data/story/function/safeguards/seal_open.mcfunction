clear @s minecraft:waxed_copper_grate[minecraft:custom_data~{seal_part:"filter"}] 1
clear @s minecraft:book[minecraft:custom_data~{seal_part:"notes"}] 1
clear @s minecraft:comparator[minecraft:custom_data~{seal_part:"core"}] 1
clear @s minecraft:piston[minecraft:custom_data~{seal_part:"coupling"}] 1
give @s minecraft:heavy_core[minecraft:custom_name={"text": "The Maker's Seal", "italic": false, "color": "gold"},minecraft:lore=[{"text": "Bronze. An open hand, five sockets.", "color": "gray", "italic": false},{"text": "It proves who made a thing,", "color": "gray", "italic": false},{"text": "and opens only when every maker agrees.", "color": "gray", "italic": false},{"text": "The lifts up to the summit open for it.", "color": "gray", "italic": false}],minecraft:custom_data={seal:1b}]
playsound minecraft:block.vault.open_shutter master @s ~ ~ ~ 1 1
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.2
title @s times 10 70 20
title @s title {"text":"THE MAKER'S SEAL","color":"gold","bold":true}
title @s subtitle {"text":"five makers, one seal","color":"white"}
tellraw @s ["", {"text": "The watch turns in the fifth socket and the housing opens. ", "color": "gray", "italic": true}, {"text": "The four parts stay in it; the watch comes back to you.", "color": "white"}]
tellraw @s ["", {"text": "[quest] ", "color": "aqua", "bold": true}, {"text": "The Maker's Seal: made. The lifts up to the summit open for it.", "color": "aqua"}]
