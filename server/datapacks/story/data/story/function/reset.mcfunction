# Reset players to a fresh start: run from console between groups.
tag @a remove story_journal
tag @a remove story_bb
tag @a remove story_kit
tag @a remove lamp_ruin
tag @a remove lamp_pool
tag @a remove reward_tank
tag @a remove reward_halyard
clear @a minecraft:echo_shard
clear @a minecraft:written_book
tag @a remove story_measure
clear @a minecraft:trial_key
clear @a minecraft:clock[minecraft:custom_data~{measure:1b}]
function story:pump_end
tellraw @a ["",{"text":"[story] players reset","color":"gray","italic":true}]
