tag @s add story_bb
clear @s minecraft:echo_shard 1
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.2
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Core recognized. Adrian's chip.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Wait. You're not Alex Phantum.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Interesting. You've found his workshop anyway.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"I'm Bi11bot. Adrian left behind a great many questions. Some of them are still unanswered.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Adrian hid something in the deepest hall off Freetown. The Measure.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Find it. See what Keel's water system is hiding.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"The way down is under the Last Chance, the casino across the lane. Through the bar, the back office, the trapdoor. Then jump. Freetown is at the bottom.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Halyard's gate opens only for whoever carries it.","color":"white"}]
give @s minecraft:trial_key 1
playsound minecraft:block.vault.insert_item master @s ~ ~ ~ 1 1
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Take this key. It is the only one I have, so it is yours.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"The Measure is locked inside the crystal at the bottom of the Glitter Drop. The lock knows the key, once, for each of you.","color":"white"}]
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"Bring it to me before you go up. I want to know what it reads.","color":"white"}]
tellraw @s ["",{"text":"[quest] ","color":"aqua","bold":true},{"text":"The Measure: find the crystal vault in the Glitter Drop, bring the Measure to Bi11bot, then carry it to Halyard.","color":"aqua"}]
