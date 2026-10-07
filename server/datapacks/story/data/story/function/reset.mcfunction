# Reset players to a fresh start: run from console between groups.
tag @a remove story_journal
tag @a remove story_bb
tag @a remove story_kit
clear @a minecraft:echo_shard
clear @a minecraft:written_book
function story:pump_end
tellraw @a ["",{"text":"[story] players reset","color":"gray","italic":true}]
