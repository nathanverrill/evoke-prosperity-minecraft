# v62: the vault in Adrian's study (second floor of the apartment): a trial key (Bi11bot gives three), once per player. Re-placing it forgets who it paid. Force-load chunk [-7,14] first.
setblock -106 70 225 minecraft:air
setblock -106 70 225 minecraft:vault[facing=east]{config:{key_item:{id:"minecraft:trial_key",count:1},loot_table:"cavern:adrian_study"}}
