# the safeguards' buttons (adventure/safeguards/generate.py); called from story:tick
execute if block 60 95 79 #minecraft:buttons[powered=true] positioned 60 95 79 as @p[distance=..4,tag=!pr_part_filter] run function story:safeguards/part_filter
execute if block 60 95 79 #minecraft:buttons[powered=true] positioned 60 95 79 run tag @p[distance=..4] add pr_part_filter
execute unless block 60 95 79 #minecraft:buttons[powered=true] run tag @a remove pr_part_filter
execute if block 62 95 79 #minecraft:buttons[powered=true] positioned 62 95 79 as @p[distance=..4,tag=!pr_part_notes] run function story:safeguards/part_notes
execute if block 62 95 79 #minecraft:buttons[powered=true] positioned 62 95 79 run tag @p[distance=..4] add pr_part_notes
execute unless block 62 95 79 #minecraft:buttons[powered=true] run tag @a remove pr_part_notes
execute if block 64 95 79 #minecraft:buttons[powered=true] positioned 64 95 79 as @p[distance=..4,tag=!pr_part_core] run function story:safeguards/part_core
execute if block 64 95 79 #minecraft:buttons[powered=true] positioned 64 95 79 run tag @p[distance=..4] add pr_part_core
execute unless block 64 95 79 #minecraft:buttons[powered=true] run tag @a remove pr_part_core
execute if block 66 95 79 #minecraft:buttons[powered=true] positioned 66 95 79 as @p[distance=..4,tag=!pr_part_coupling] run function story:safeguards/part_coupling
execute if block 66 95 79 #minecraft:buttons[powered=true] positioned 66 95 79 run tag @p[distance=..4] add pr_part_coupling
execute unless block 66 95 79 #minecraft:buttons[powered=true] run tag @a remove pr_part_coupling
execute if block 54 95 86 #minecraft:buttons[powered=true] positioned 54 95 86 as @p[distance=..4,tag=!pr_seal] run function story:safeguards/seal_press
execute if block 54 95 86 #minecraft:buttons[powered=true] positioned 54 95 86 run tag @p[distance=..4] add pr_seal
execute unless block 54 95 86 #minecraft:buttons[powered=true] run tag @a remove pr_seal
execute if block 74 137 1011 #minecraft:buttons[powered=true] positioned 74 137 1011 as @p[distance=..3,tag=!pr_band_copper] run function story:safeguards/band_copper
execute if block 74 137 1011 #minecraft:buttons[powered=true] positioned 74 137 1011 run tag @p[distance=..3] add pr_band_copper
execute unless block 74 137 1011 #minecraft:buttons[powered=true] run tag @a remove pr_band_copper
execute if block 74 137 1013 #minecraft:buttons[powered=true] positioned 74 137 1013 as @p[distance=..3,tag=!pr_band_silver] run function story:safeguards/band_silver
execute if block 74 137 1013 #minecraft:buttons[powered=true] positioned 74 137 1013 run tag @p[distance=..3] add pr_band_silver
execute unless block 74 137 1013 #minecraft:buttons[powered=true] run tag @a remove pr_band_silver
execute if block 74 137 1015 #minecraft:buttons[powered=true] positioned 74 137 1015 as @p[distance=..3,tag=!pr_band_steel] run function story:safeguards/band_steel
execute if block 74 137 1015 #minecraft:buttons[powered=true] positioned 74 137 1015 run tag @p[distance=..3] add pr_band_steel
execute unless block 74 137 1015 #minecraft:buttons[powered=true] run tag @a remove pr_band_steel
execute if block 76 136 1014 #minecraft:buttons[powered=true] positioned 76 136 1014 as @p[distance=..4,tag=!pr_covenant] run function story:safeguards/covenant_press
execute if block 76 136 1014 #minecraft:buttons[powered=true] positioned 76 136 1014 run tag @p[distance=..4] add pr_covenant
execute unless block 76 136 1014 #minecraft:buttons[powered=true] run tag @a remove pr_covenant
execute if block -101 -32 -72 #minecraft:buttons[powered=true] positioned -101 -32 -72 as @p[distance=..4,tag=!pr_mine_key] run function story:safeguards/mine_key
execute if block -101 -32 -72 #minecraft:buttons[powered=true] positioned -101 -32 -72 run tag @p[distance=..4] add pr_mine_key
execute unless block -101 -32 -72 #minecraft:buttons[powered=true] run tag @a remove pr_mine_key
# the Measure in hand at Keel's dry outlet (the gauge trough, adventure/gauge)
execute as @a[x=-52,y=64,z=100,dx=14,dy=12,dz=16] if items entity @s weapon.* minecraft:clock[minecraft:custom_data~{measure:1b}] run function story:safeguards/measure_read
