# One press = one line. Latch per button; rotation per player per NPC.
kill @e[type=minecraft:wandering_trader,tag=!npc_trader]
kill @e[type=minecraft:trader_llama]
execute if block -100 66 149 #minecraft:buttons[powered=true] positioned -100 66 149 as @p[distance=..8,tag=!pr_billbot] run function npc_talk:say/billbot
execute if block -100 66 149 #minecraft:buttons[powered=true] positioned -100 66 149 run tag @p[distance=..8] add pr_billbot
execute unless block -100 66 149 #minecraft:buttons[powered=true] run tag @a remove pr_billbot
execute if block -139 66 169 #minecraft:buttons[powered=true] positioned -139 66 169 as @p[distance=..8,tag=!pr_jim] run function npc_talk:say/jim
execute if block -139 66 169 #minecraft:buttons[powered=true] positioned -139 66 169 run tag @p[distance=..8] add pr_jim
execute unless block -139 66 169 #minecraft:buttons[powered=true] run tag @a remove pr_jim
execute if block -46 70 159 #minecraft:buttons[powered=true] positioned -46 70 159 as @p[distance=..8,tag=!pr_beth] run function npc_talk:say/beth
execute if block -46 70 159 #minecraft:buttons[powered=true] positioned -46 70 159 run tag @p[distance=..8] add pr_beth
execute unless block -46 70 159 #minecraft:buttons[powered=true] run tag @a remove pr_beth
execute if block -32 65 185 #minecraft:buttons[powered=true] positioned -32 65 185 as @p[distance=..8,tag=!pr_chuzz] run function npc_talk:say/chuzz
execute if block -32 65 185 #minecraft:buttons[powered=true] positioned -32 65 185 run tag @p[distance=..8] add pr_chuzz
execute unless block -32 65 185 #minecraft:buttons[powered=true] run tag @a remove pr_chuzz
execute if block -26 65 185 #minecraft:buttons[powered=true] positioned -26 65 185 as @p[distance=..8,tag=!pr_ethan] run function npc_talk:say/ethan
execute if block -26 65 185 #minecraft:buttons[powered=true] positioned -26 65 185 run tag @p[distance=..8] add pr_ethan
execute unless block -26 65 185 #minecraft:buttons[powered=true] run tag @a remove pr_ethan
execute if block -23 65 197 #minecraft:buttons[powered=true] positioned -23 65 197 as @p[distance=..8,tag=!pr_fredster] run function npc_talk:say/fredster
execute if block -23 65 197 #minecraft:buttons[powered=true] positioned -23 65 197 run tag @p[distance=..8] add pr_fredster
execute unless block -23 65 197 #minecraft:buttons[powered=true] run tag @a remove pr_fredster
execute if block -75 65 238 #minecraft:buttons[powered=true] positioned -75 65 238 as @p[distance=..8,tag=!pr_bouncer] run function npc_talk:say/bouncer
execute if block -75 65 238 #minecraft:buttons[powered=true] positioned -75 65 238 run tag @p[distance=..8] add pr_bouncer
execute unless block -75 65 238 #minecraft:buttons[powered=true] run tag @a remove pr_bouncer
execute if block 66 93 102 #minecraft:buttons[powered=true] positioned 66 93 102 as @p[distance=..8,tag=!pr_saltmar] run function npc_talk:say/saltmar
execute if block 66 93 102 #minecraft:buttons[powered=true] positioned 66 93 102 run tag @p[distance=..8] add pr_saltmar
execute unless block 66 93 102 #minecraft:buttons[powered=true] run tag @a remove pr_saltmar
execute if block 80 -45 57 #minecraft:buttons[powered=true] positioned 80 -45 57 as @p[distance=..8,tag=!pr_carrier] run function npc_talk:say/carrier
execute if block 80 -45 57 #minecraft:buttons[powered=true] positioned 80 -45 57 run tag @p[distance=..8] add pr_carrier
execute unless block 80 -45 57 #minecraft:buttons[powered=true] run tag @a remove pr_carrier
execute if block 549 65 292 #minecraft:buttons[powered=true] positioned 549 65 292 as @p[distance=..8,tag=!pr_wellkeep] run function npc_talk:say/wellkeep
execute if block 549 65 292 #minecraft:buttons[powered=true] positioned 549 65 292 run tag @p[distance=..8] add pr_wellkeep
execute unless block 549 65 292 #minecraft:buttons[powered=true] run tag @a remove pr_wellkeep
schedule function npc_talk:tick 2t replace
