tag @s add story_bb
clear @s minecraft:echo_shard 1
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.2
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Core recognized. Adrian's chip.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Wait. You're not Alex Phantum.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Interesting. You've found his workshop anyway.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"I'm Bi11bot. Adrian left behind a great many questions. Some of them are still unanswered.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Adrian hid something in the old mines. The Measure.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Find it. See what Keel's water system is hiding.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"The way down is the Waterworks, the well house on the lot below the ridge, past the market. Jump. Freetown is at the bottom.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Then head for Halyard.","color":"white"}]
give @s minecraft:trial_key 1
playsound minecraft:block.vault.insert_item master @s ~ ~ ~ 1 1
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"One more thing. Take this key.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Adrian locked his lamp in the deepest of the three halls off Freetown, inside the crystal. It opens for the key, once, for each of you.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Bring the lamp back to me. I want to see it burn again.","color":"white"}]
tellraw @s ["",{"text":"[quest] ","color":"aqua","bold":true},{"text":"Adrian's Lamp: find the crystal vault in the Glitter Drop and bring the lamp to Bi11bot.","color":"aqua"}]
