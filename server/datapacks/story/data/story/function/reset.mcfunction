# Full chapter reset: run from console between groups.
scoreboard players set #world story_state 0
tag @a remove story_journal
tag @a remove story_bb
tag @a remove story_kit
clear @a minecraft:echo_shard
tag @a remove m_sense
tag @a remove m_compare
tag @a remove m_trace
tag @a remove story_done
tag @a remove story_whatif
clear @a minecraft:written_book
fill -99 -29 -67 -96 -29 -67 minecraft:redstone_block
setblock -97 -28 -68 minecraft:air
setblock -100 66 180 minecraft:air
fill -101 65 179 -99 65 181 minecraft:cobblestone
setblock -95 -31 -75 minecraft:lever[face=floor,powered=false]
setblock -93 -31 -75 minecraft:lever[face=floor,powered=false]
tellraw @a ["",{"text":"[story] chapter reset","color":"gray","italic":true}]
