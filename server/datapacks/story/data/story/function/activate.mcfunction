# Bi11bot wakes when a player walks up to him (story:tick), once per player. The words are in story:script/bi11bot.
tag @s add story_bb
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.2
function story:script/bi11bot
# three keys: Alex's lockbox by the booth, Adrian's study upstairs, the Measure's vault
give @s minecraft:trial_key 3
playsound minecraft:block.vault.insert_item master @s ~ ~ ~ 1 1
