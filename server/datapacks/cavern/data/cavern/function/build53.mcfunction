# v53: Vinnie's Last Chance: the table in front of the office door comes out (its top was in the way of the door); Vinnie's sign says how to pay; the souvenir trade loses "Casino". Forceload chunk (-4,15) first.
fill -71 67 249 -69 68 251 minecraft:air
setblock -70 66 250 minecraft:red_carpet
fill -68 66 250 -68 66 250 minecraft:red_carpet replace minecraft:dark_oak_stairs
fill -70 66 252 -70 66 252 minecraft:red_carpet replace minecraft:dark_oak_stairs
setblock -63 66 250 minecraft:oak_sign[rotation=0]{front_text:{messages:["Vinnie","the bouncer","button: talk","tap: pay debt"]}}
data modify entity @e[type=minecraft:villager,tag=npc_body_bouncer,limit=1] Offers.Recipes[3].sell.components."minecraft:custom_name" set value {text:"Priceless Souvenir",italic:false}
