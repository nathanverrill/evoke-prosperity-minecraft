# v57: the back room's box is a vault: once per player, the same for everyone. Re-placing a vault forgets who it paid (story:reset runs this). Force-load chunk [-5,15] first. (It placed Alex's lockbox too, until build66 retired it.)
# the back room of Vinnie's Last Chance: one emerald, something somebody left
setblock -76 66 252 minecraft:air
setblock -76 66 252 minecraft:vault[facing=north]{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"cavern:lost_things"}}
kill @e[type=minecraft:item,x=-110,y=60,z=225,dx=40,dy=12,dz=32]
