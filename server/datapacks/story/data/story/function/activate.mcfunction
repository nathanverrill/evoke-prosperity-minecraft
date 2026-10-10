# Bi11bot wakes for a chip carrier. The words are in story:script/bi11bot.
tag @s add story_bb
clear @s minecraft:echo_shard 1
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.2
function story:script/bi11bot
give @s minecraft:trial_key 1
playsound minecraft:block.vault.insert_item master @s ~ ~ ~ 1 1
