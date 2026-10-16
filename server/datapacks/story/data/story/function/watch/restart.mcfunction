# Adrian's Watch, held three seconds: back to Bi11bot's room to start over.
# Inventory, the vaults and the quest so far (the Measure, Halyard) are kept; Bi11bot wakes for them again
# (his greeting; the kit only once per player, story:gift) and every character greets them as new.
scoreboard players reset @s watch_hold
scoreboard players set @s watch_cd 600
tag @s remove story_bb
tag @s remove met_billbot
scoreboard players reset @s talked_billbot
scoreboard players reset @s rot_billbot
tag @s remove met_jim
scoreboard players reset @s talked_jim
scoreboard players reset @s rot_jim
tag @s remove met_beth
scoreboard players reset @s talked_beth
scoreboard players reset @s rot_beth
tag @s remove met_chuzz
scoreboard players reset @s talked_chuzz
scoreboard players reset @s rot_chuzz
tag @s remove met_ethan
scoreboard players reset @s talked_ethan
scoreboard players reset @s rot_ethan
tag @s remove met_fredster
scoreboard players reset @s talked_fredster
scoreboard players reset @s rot_fredster
tag @s remove met_bouncer
scoreboard players reset @s talked_bouncer
scoreboard players reset @s rot_bouncer
tag @s remove met_saltmar
scoreboard players reset @s talked_saltmar
scoreboard players reset @s rot_saltmar
tag @s remove met_carrier
scoreboard players reset @s talked_carrier
scoreboard players reset @s rot_carrier
tag @s remove met_wellkeep
scoreboard players reset @s talked_wellkeep
scoreboard players reset @s rot_wellkeep
tp @s -102.5 65 232.5 facing -105.5 66.5 232.5
playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1
title @s actionbar {"text":"Back at the start.","color":"aqua"}
