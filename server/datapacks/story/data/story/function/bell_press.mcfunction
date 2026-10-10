# the bell at Wellspring, pressed: the win if the three Things are carried, else what is missing
execute if entity @s[tag=story_won] run return 0
execute if items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] if items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] if items entity @s container.* minecraft:conduit[minecraft:custom_data~{conduit:1b}] run return run function story:win
tellraw @s ["",{"text":"The bell rings over Wellspring. ","color":"gray","italic":true},{"text":"It is waiting for the three things Adrian left.","color":"white"}]
execute unless items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] run tellraw @s ["",{"text":"  missing: ","color":"gray"},{"text":"the Measure, from the crystal under Freetown","color":"dark_aqua"}]
execute unless items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] run tellraw @s ["",{"text":"  missing: ","color":"gray"},{"text":"the Schematic, from the Assembly Plant","color":"dark_aqua"}]
execute unless items entity @s container.* minecraft:conduit[minecraft:custom_data~{conduit:1b}] run tellraw @s ["",{"text":"  missing: ","color":"gray"},{"text":"the Conduit, from beside the Great Valve","color":"dark_aqua"}]
