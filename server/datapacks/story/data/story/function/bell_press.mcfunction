# the bell at Wellspring, pressed: the win if the three safeguards are carried, else what is missing
execute if entity @s[tag=story_won] run return 0
execute if predicate story:carries_measure if predicate story:carries_seal if predicate story:carries_covenant run return run function story:win
tellraw @s ["",{"text":"The bell rings over Wellspring. ","color":"gray","italic":true},{"text":"It is waiting for the three safeguards.","color":"white"}]
execute unless predicate story:carries_measure run tellraw @s ["",{"text":"  missing: ","color":"gray"},{"text":"the Measure, from the crystal under Freetown","color":"dark_aqua"}]
execute unless predicate story:carries_seal run tellraw @s ["",{"text":"  missing: ","color":"gray"},{"text":"the Maker's Seal, from the Assembly Plant","color":"dark_aqua"}]
execute unless predicate story:carries_covenant run tellraw @s ["",{"text":"  missing: ","color":"gray"},{"text":"the Covenant, from beside the Great Valve","color":"dark_aqua"}]
