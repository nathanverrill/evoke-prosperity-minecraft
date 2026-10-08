# Runs every 2 ticks (self-scheduling; armed by basin_qol:load).
#
# 2026-10-08: the legacy mechanics ported from the old command blocks are
# gone from the sandbox overlay -- the mines void-rescue teleport (a box
# under the old mine rooms that yanked anyone inside it to the Keel
# surface, a trap for survival diggers), the no-fall-damage box, the
# pickaxe repair station, and the Keel quest-detection scoreboards that
# fed the retired platform bridge. The sandbox has no minigames and no
# platform; nothing here should move, heal or flag a player.

# --- The build system: three protected town shells, free everywhere else
# Exploration-sandbox design (2026-10-05): every town is protected ABOVE
# a raised box floor, so the ground beneath each town stays ordinary
# survival mining, and a tunnel climbing toward a town stalls at the box
# floor well short of the streets. Floors: Keel y48 (streets ~65),
# Halyard y75 (plaza ~93), Oasis y130 (summit ~135-149).
# FALLBACK ONLY (2026-10-05): primary protection is the yawp mod (same
# boxes, event-driven, plus explosion denial -- regions defined per
# world, see builds/sandbox/NOTES.md). Uncomment these four lines only if
# yawp has no build for the target Minecraft version. Only
# survival<->adventure are touched -- admins in creative/spectator are
# never flipped. The revert must be ONE combined rule: per-box reverts
# fight the other boxes and flicker players between gamemodes.
#execute as @a[x=-45,y=75,z=60,dx=90,dy=245,dz=69,gamemode=survival] run gamemode adventure @s
#execute as @a[x=-160,y=48,z=130,dx=190,dy=272,dz=110,gamemode=survival] run gamemode adventure @s
#execute as @a[x=30,y=130,z=980,dx=100,dy=190,dz=130,gamemode=survival] run gamemode adventure @s
#execute as @a[gamemode=adventure] unless entity @s[x=-45,y=75,z=60,dx=90,dy=245,dz=69] unless entity @s[x=-160,y=48,z=130,dx=190,dy=272,dz=110] unless entity @s[x=30,y=130,z=980,dx=100,dy=190,dz=130] run gamemode survival @s

schedule function basin_qol:tick 2t replace
