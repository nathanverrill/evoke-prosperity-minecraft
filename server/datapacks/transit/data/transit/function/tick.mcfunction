# Free transit pads. Stateless by design: stand in the box, you travel.
# Every trigger sits on an EXISTING structure (the train slot, the lift
# shaft, the mines lift) so the world itself is the signage. Each
# destination is offset 3+ blocks from any reverse trigger, or the pads
# would ping-pong players between them.

# The Keel train pads are RETIRED (2026-10-07): the station lot is the
# Keel Fuel Works (cavern:build28). Halyard is reached on foot or by the
# service lift from the pump room.

# Halyard lift -> the Oasis summit (the old Name Tag lift)
execute as @a[x=35,y=88,z=57,dx=3,dy=3,dz=3] if items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] if items entity @s container.* minecraft:paper[minecraft:custom_data~{liftpass:1b}] run tp @s 57 149 1095 0 0
execute as @a[x=35,y=88,z=57,dx=3,dy=3,dz=3,tag=!lift_told] unless items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] run function transit:refused_schematic
execute as @a[x=35,y=88,z=57,dx=3,dy=3,dz=3,tag=!lift_told] if items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] unless items entity @s container.* minecraft:paper[minecraft:custom_data~{liftpass:1b}] run function transit:refused_pass

# Oasis, beside the arrival point -> back to Halyard plaza
tp @a[x=53,y=148,z=1093,dx=1,dy=2,dz=2] 5 93 96 0 0

# The mines lift pads and the cart lines are RETIRED (2026-10-08): the way
# down from the lift house is a walk, the ramp to the Hall (cavern:build42).

# Service lift: pump room <-> Halyard, beside the Assembly Plant. Each
# arrival lands outside the other end's pad, so riders never ping-pong.
execute as @a[x=-101,y=-32,z=-78,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.extend master @s ~ ~ ~ 1 0.5
tp @a[x=-101,y=-32,z=-78,dx=1,dy=1,dz=1] 54.5 93 96.5 180 0
execute as @a[x=60,y=93,z=95,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.contract master @s ~ ~ ~ 1 0.5
tp @a[x=60,y=93,z=95,dx=1,dy=1,dz=1] -97.5 -32 -76.5 -90 0

# Freetown <-> Oasis lift: the booth by the Freetown ruin, the booth by the
# Oasis tower; each arrival lands clear of the other pad.
execute as @a[x=63,y=-45,z=52,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.extend master @s ~ ~ ~ 1 0.5
execute as @a[x=63,y=-45,z=52,dx=1,dy=1,dz=1] if items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] if items entity @s container.* minecraft:paper[minecraft:custom_data~{liftpass:1b}] run tp @s 81.5 136 1013.5 -90 0
execute as @a[x=63,y=-45,z=52,dx=1,dy=1,dz=1,tag=!lift_told] unless items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] run function transit:refused_schematic
execute as @a[x=63,y=-45,z=52,dx=1,dy=1,dz=1,tag=!lift_told] if items entity @s container.* minecraft:written_book[minecraft:custom_data~{schematic:1b}] unless items entity @s container.* minecraft:paper[minecraft:custom_data~{liftpass:1b}] run function transit:refused_pass
execute as @a[x=78,y=136,z=1018,dx=1,dy=1,dz=1] at @s run playsound minecraft:block.piston.contract master @s ~ ~ ~ 1 0.5
tp @a[x=78,y=136,z=1018,dx=1,dy=1,dz=1] 64.5 -45 48.5 -90 0

# CONDUIT LIFT: Oasis, beside the riser <-> the start of the water main.
execute as @a[x=88,y=136,z=1012,dx=1,dy=1,dz=1] if items entity @s container.* minecraft:conduit[minecraft:custom_data~{conduit:1b}] run tp @s 85.5 24 1008.5 180 0
execute as @a[x=88,y=136,z=1012,dx=1,dy=1,dz=1,tag=!lift_told] unless items entity @s container.* minecraft:conduit[minecraft:custom_data~{conduit:1b}] run function transit:refused_conduit
tp @a[x=82,y=25,z=1006,dx=0,dy=1,dz=0] 90.5 136 1015.5 90 0

# KEEL LIFT: Ghost Keel, by the well house -> back to Keel's spawn.
tp @a[x=539,y=65,z=283,dx=1,dy=1,dz=1] -28.5 65 188.5 facing 5 115 96

# the refusal latch clears once the player steps off the pad
execute as @a[tag=lift_told] unless entity @s[x=35,y=88,z=57,dx=3,dy=3,dz=3] unless entity @s[x=63,y=-45,z=52,dx=1,dy=1,dz=1] unless entity @s[x=88,y=136,z=1012,dx=1,dy=1,dz=1] run tag @s remove lift_told
schedule function transit:tick 2t replace
