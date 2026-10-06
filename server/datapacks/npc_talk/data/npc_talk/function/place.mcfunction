# One-shot: the buttons (and pen name signs) beside each NPC.
setblock -102 66 150 minecraft:stone_button[face=wall,facing=east]
setblock -139 65 169 minecraft:polished_deepslate
setblock -139 66 169 minecraft:stone_button[face=floor]
setblock -46 69 159 minecraft:polished_deepslate
setblock -46 70 159 minecraft:stone_button[face=floor]
setblock -61 65 204 minecraft:polished_deepslate
setblock -61 66 204 minecraft:stone_button[face=floor]
setblock -66 65 217 minecraft:polished_deepslate
setblock -66 66 217 minecraft:stone_button[face=floor]
setblock -34 65 181 minecraft:polished_deepslate
setblock -34 66 181 minecraft:stone_button[face=floor]
setblock -31 65 181 minecraft:polished_deepslate
setblock -31 66 181 minecraft:stone_button[face=floor]
setblock -27 65 182 minecraft:polished_deepslate
setblock -27 66 182 minecraft:stone_button[face=floor]
setblock -34 65 182 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["","Chuzz","press to talk",""]}}
setblock -31 65 182 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["","Ethan","press to talk",""]}}
setblock -27 65 183 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["","Fredster","press to talk",""]}}
kill @e[type=minecraft:villager,tag=keel_pen_ethan]
kill @e[type=minecraft:villager,tag=npc_body_chuzz]
summon minecraft:villager -33.5 65 180.5 {Tags:["npc_body_chuzz"],CustomName:"Chuzz",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Rotation:[0f,0f],Xp:1,VillagerData:{profession:"minecraft:toolsmith",level:5,type:"minecraft:plains"},Offers:{Recipes:[{buy:{id:"minecraft:emerald",count:2},sell:{id:"minecraft:iron_pickaxe",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:iron_shovel",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:iron_axe",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:shears",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f}]}}
kill @e[type=minecraft:villager,tag=npc_body_ethan]
summon minecraft:villager -30.5 65 180.5 {Tags:["npc_body_ethan"],CustomName:"Ethan",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Rotation:[0f,0f],Xp:1,VillagerData:{profession:"minecraft:farmer",level:5,type:"minecraft:plains"},Offers:{Recipes:[{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:bread",count:8},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:baked_potato",count:6},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:cookie",count:12},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:torch",count:16},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:bucket",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f}]}}
kill @e[type=minecraft:villager,tag=npc_body_fredster]
summon minecraft:villager -24.5 65 182.5 {Tags:["npc_body_fredster"],CustomName:"Fredster",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Rotation:[0f,0f],Xp:1,VillagerData:{profession:"minecraft:mason",level:5,type:"minecraft:plains"},Offers:{Recipes:[{buy:{id:"minecraft:coal",count:32},sell:{id:"minecraft:emerald",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:raw_iron",count:12},sell:{id:"minecraft:emerald",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:raw_gold",count:6},sell:{id:"minecraft:emerald",count:1},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:ladder",count:8},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f},{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:lantern",count:2},maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f}]}}
