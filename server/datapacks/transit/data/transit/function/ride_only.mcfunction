# The Site 6 line's shaft and long tunnel are for riding, not walking: on foot
# they only lead to an empty tunnel, never down to the Hall. Anyone in them
# who is not in a cart goes back to the lift house platform.
execute as @e[type=minecraft:minecart] on passengers run tag @s add transit_riding
title @a[x=-143,y=28,z=-84,dx=4,dy=38,dz=248,tag=!transit_riding] actionbar {text:"Too far to walk. Ride the cart.",color:"gray"}
title @a[x=-141,y=26,z=-88,dx=37,dy=8,dz=4,tag=!transit_riding] actionbar {text:"Too far to walk. Ride the cart.",color:"gray"}
tp @a[x=-143,y=28,z=-84,dx=4,dy=38,dz=248,tag=!transit_riding] -139.5 65 168.5 90 0
tp @a[x=-141,y=26,z=-88,dx=37,dy=8,dz=4,tag=!transit_riding] -139.5 65 168.5 90 0
tag @a remove transit_riding
