# the old mine key, on the pump room wall: one for whoever does not carry one
execute if predicate story:carries_mine_key run return run tellraw @s ["", {"text": "The hook is empty. ", "color": "gray", "italic": true}, {"text": "You have the key already.", "color": "white"}]
execute if predicate story:carries_measure run return run tellraw @s ["", {"text": "The hook is empty. ", "color": "gray", "italic": true}, {"text": "You have the Measure already.", "color": "white"}]
give @s minecraft:trial_key 1
playsound minecraft:block.chain.break master @s ~ ~ ~ 1 1.2
tellraw @s ["", {"text": "The old mine key. ", "color": "gray", "italic": true}, {"text": "It opens the vault in the crystal, in the Glitter Drop under Freetown.", "color": "white"}]
