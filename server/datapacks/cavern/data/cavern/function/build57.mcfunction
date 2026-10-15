# v57: Alex's lockbox and the back room's box are vaults: once per player, the same for everyone. Re-placing a vault forgets who it paid (story:reset runs this). Force-load chunks [-7,14] and [-5,15] first.
# Alex's lockbox, by Bi11bot's booth: a trial key (Bi11bot gives two: this and the Measure)
setblock -107 65 229 minecraft:air
setblock -107 65 229 minecraft:vault[facing=south]{config:{key_item:{id:"minecraft:trial_key",count:1},loot_table:"cavern:alex_lockbox"}}
# the back room of Vinnie's Last Chance: one emerald, something somebody left
setblock -76 66 252 minecraft:air
setblock -76 66 252 minecraft:vault[facing=north]{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"cavern:lost_things"}}
kill @e[type=minecraft:item,x=-110,y=60,z=225,dx=40,dy=12,dz=32]
