# Runs every 2 ticks (self-scheduling; armed by basin_qol:load).
# Every mechanic below is a port of raw command blocks found in
# servers/playtest/true_oasis, coordinates preserved exactly.

# --- Mines: void rescue (fell through the world under the mine rooms) ---
# Original: tp box at y=-1 + regeneration + FallDistance reset. Box
# deepened to y=-30..5 so fast fallers can't pass through the plane
# between checks.
execute as @a[x=-131,y=-30,z=-114,dx=24,dy=35,dz=103] run effect give @s minecraft:regeneration 10 4 true
tp @a[x=-131,y=-30,z=-114,dx=24,dy=35,dz=103] -113 66 37

# --- Mines: no fall damage anywhere in the mine complex ---
execute as @a[x=-136,y=-2,z=-122,dx=37,dy=25,dz=110] run data merge entity @s {FallDistance:0f}

# --- Mines: repair station by the entrance (-138..-134, 60..63, 164..168)
# Holding any tier of pickaxe there refreshes it to full durability, one
# command per tier, same as the original's four command blocks.
execute as @a[x=-138,y=60,z=164,dx=4,dy=3,dz=4] at @s if items entity @s weapon.mainhand minecraft:wooden_pickaxe run item replace entity @s weapon.mainhand with minecraft:wooden_pickaxe
execute as @a[x=-138,y=60,z=164,dx=4,dy=3,dz=4] at @s if items entity @s weapon.mainhand minecraft:stone_pickaxe run item replace entity @s weapon.mainhand with minecraft:stone_pickaxe
execute as @a[x=-138,y=60,z=164,dx=4,dy=3,dz=4] at @s if items entity @s weapon.mainhand minecraft:iron_pickaxe run item replace entity @s weapon.mainhand with minecraft:iron_pickaxe
execute as @a[x=-138,y=60,z=164,dx=4,dy=3,dz=4] at @s if items entity @s weapon.mainhand minecraft:diamond_pickaxe run item replace entity @s weapon.mainhand with minecraft:diamond_pickaxe

# --- Halyard: arriving by train sets your respawn to the plaza (once) ---
execute as @a[x=0,y=90,z=90,dx=12,dy=6,dz=12,tag=!halyard_spawned] run spawnpoint @s 6 93 91
tag @a[x=0,y=90,z=90,dx=12,dy=6,dz=12,tag=!halyard_spawned] add halyard_spawned

# Oasis lift and Oasis arrival grant: NOT here. In this world both exist as
# the original command blocks (lift at 36-38,89-90,57-59; grant `givemoney
# @s 100` at 97,133,1030), so the datapack versions would consume a second
# Name Tag and pay a second stipend.

# --- The build system: three protected town shells, free everywhere else
# Exploration-sandbox design (2026-10-05): every town is protected ABOVE
# a raised box floor, so the ground beneath each town stays ordinary
# survival mining, and a tunnel climbing toward a town stalls at the box
# floor well short of the streets. Floors: Keel y48 (streets ~65),
# Halyard y75 (plaza ~93), Oasis y130 (summit ~135-149). The ghost town
# at +648x is deliberately unprotected -- it is the salvage yard.
# yawp has no build for this Minecraft version, so the rule is gamemode:
# adventure inside a box, survival outside all of them. Only
# survival<->adventure are touched -- admins in creative/spectator are
# never flipped. The revert must be ONE combined rule: per-box reverts
# fight the other boxes and flicker players between gamemodes.
# Vanilla adventure mode still allows opening chests and crafting tables.
# FALLBACK ONLY (2026-10-05): primary protection is now the yawp mod
# (same boxes, event-driven, plus explosion denial -- regions defined per
# world, see builds/sandbox/NOTES.md). Uncomment these four lines only if
# yawp has no build for the target Minecraft version.
#execute as @a[x=-45,y=75,z=60,dx=90,dy=245,dz=69,gamemode=survival] run gamemode adventure @s
#execute as @a[x=-160,y=48,z=130,dx=190,dy=272,dz=110,gamemode=survival] run gamemode adventure @s
#execute as @a[x=30,y=130,z=980,dx=100,dy=190,dz=130,gamemode=survival] run gamemode adventure @s
#execute as @a[gamemode=adventure] unless entity @s[x=-45,y=75,z=60,dx=90,dy=245,dz=69] unless entity @s[x=-160,y=48,z=130,dx=190,dy=272,dz=110] unless entity @s[x=30,y=130,z=980,dx=100,dy=190,dz=130] run gamemode survival @s

# --- Keel Act quest detection (2026-07-24) ---
# Position-box mailboxes for "Get a Pickaxe"/"Find the Mine"/"Explore
# Keel" -- the bridge's quest_trigger_loop (Postgres side, unchanged)
# still does the actual EVOKE-side completion; this just sets the flag,
# in-engine, at tick granularity instead of a 15s external RCON poll.
# Same box coordinates as the bridge-side version this replaces: pickaxe
# station (-138,63,211) and mines entrance sign (-140,66,168), both per
# WHITELIST.md/MINECRAFT_WORLD_MAP.md's verified world-mechanic notes;
# keelExplored is the Keel town bowl.
execute as @a[x=-141,y=60,z=208,dx=6,dy=6,dz=6] run scoreboard players set @s pickaxeStationVisited 1
execute as @a[x=-145,y=63,z=163,dx=10,dy=7,dz=10] run scoreboard players set @s mineEntranceVisited 1
execute as @a[x=-160,y=40,z=130,dx=190,dy=55,dz=110] run scoreboard players set @s keelExplored 1

schedule function basin_qol:tick 2t replace
