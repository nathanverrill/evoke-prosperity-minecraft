# Free transit pads. Stateless by design: stand in the box, you travel.
# Every trigger sits on an EXISTING structure (the train slot, the lift
# shaft, the mines lift) so the world itself is the signage. Each
# destination is offset 3+ blocks from any reverse trigger, or the pads
# would ping-pong players between them.

# Keel train platform -> Halyard plaza (the old $100 paper ticket ride)
tp @a[x=-137,y=64,z=108,dx=1,dy=2,dz=2] 5 93 96 0 0

# Halyard plaza, trackside -> back to Keel station (booth side -- the
# boarding slot's own columns are open machinery roof, learned the hard way)
tp @a[x=9,y=93,z=95,dx=1,dy=2,dz=2] -136 65 118 180 0

# Halyard lift -> the Oasis summit (the old Name Tag lift)
tp @a[x=35,y=88,z=57,dx=3,dy=3,dz=3] 57 149 1095 0 0

# Oasis, beside the arrival point -> back to Halyard plaza
tp @a[x=53,y=148,z=1093,dx=1,dy=2,dz=2] 5 93 96 0 0

# The mines lift pads are RETIRED (2026-10-06): the lift is now a real
# two-way cart line to the Site 6 station (cavern:build7).


# Service lift: pump room <-> Halyard, beside the Assembly Plant. Each
# arrival lands outside the other end's pad, so riders never ping-pong.
execute as @a[x=-101,y=-32,z=-78,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.extend master @s ~ ~ ~ 1 0.5
tp @a[x=-101,y=-32,z=-78,dx=1,dy=1,dz=1] 54.5 93 96.5 180 0
execute as @a[x=60,y=93,z=95,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.contract master @s ~ ~ ~ 1 0.5
tp @a[x=60,y=93,z=95,dx=1,dy=1,dz=1] -97.5 -32 -76.5 -90 0

# Freetown <-> Oasis lift: the booth by the Freetown ruin, the booth by the
# Oasis tower; each arrival lands clear of the other pad.
execute as @a[x=63,y=-45,z=52,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.extend master @s ~ ~ ~ 1 0.5
tp @a[x=63,y=-45,z=52,dx=1,dy=1,dz=1] 81.5 136 1013.5 -90 0
execute as @a[x=78,y=136,z=1018,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.contract master @s ~ ~ ~ 1 0.5
tp @a[x=78,y=136,z=1018,dx=1,dy=1,dz=1] 64.5 -45 48.5 -90 0

# CONDUIT LIFT: Oasis, beside the riser <-> the start of the water main.
tp @a[x=88,y=136,z=1012,dx=1,dy=1,dz=1] 85.5 24 1008.5 180 0
tp @a[x=82,y=25,z=1006,dx=0,dy=1,dz=0] 90.5 136 1015.5 90 0

# KEEL LIFT: Ghost Keel, by the well house -> back to Keel's spawn.
tp @a[x=539,y=65,z=283,dx=1,dy=1,dz=1] -8.5 71 185.5 0 0

# Cart stations: each line runs ONE tagged cart. A button is read on its
# press only (latch score), so holding or re-powering never repeats it.
execute if block -98 27 -87 #minecraft:buttons[powered=true] unless score #branch_top transit_btn matches 1 positioned -98 27 -87 run function transit:station/branch_top
execute store result score #branch_top transit_btn if block -98 27 -87 #minecraft:buttons[powered=true]
execute if block -61 -37 -63 #minecraft:buttons[powered=true] unless score #branch_bottom transit_btn matches 1 positioned -61 -37 -63 run function transit:station/branch_bottom
execute store result score #branch_bottom transit_btn if block -61 -37 -63 #minecraft:buttons[powered=true]
execute if block -142 65 166 #minecraft:buttons[powered=true] unless score #mines_top transit_btn matches 1 positioned -142 65 166 run function transit:station/mines_top
execute store result score #mines_top transit_btn if block -142 65 166 #minecraft:buttons[powered=true]
execute if block -100 27 -85 #minecraft:buttons[powered=true] unless score #mines_site6 transit_btn matches 1 positioned -100 27 -85 run function transit:station/mines_site6
execute store result score #mines_site6 transit_btn if block -100 27 -85 #minecraft:buttons[powered=true]

execute if block -143 65 170 #minecraft:buttons[powered=true] unless score #salt_top transit_btn matches 1 positioned -143 65 170 run function transit:station/salt_top
execute store result score #salt_top transit_btn if block -143 65 170 #minecraft:buttons[powered=true]
execute if block -71 -37 61 #minecraft:buttons[powered=true] unless score #salt_bottom transit_btn matches 1 positioned -71 -37 61 run function transit:station/salt_bottom
execute store result score #salt_bottom transit_btn if block -71 -37 61 #minecraft:buttons[powered=true]

schedule function transit:tick 2t replace
