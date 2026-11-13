# the Conduit Lift, stepped on without the Covenant: one line, and a step back off the pad
execute if predicate story:carries_covenant run return 0
tp @s ^ ^ ^-1.2
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.6
tellraw @s ["",{"text":"The lift does not answer. ","color":"gray","italic":true},{"text":"It wants the Covenant, from the housing beside the Great Valve.","color":"white"}]
