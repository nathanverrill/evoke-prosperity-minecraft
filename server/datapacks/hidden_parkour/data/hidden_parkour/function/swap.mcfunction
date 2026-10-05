# The Keel hidden room's teleport swap -- extracted from the 6 raw command
# blocks at (81-82, 62-63, 152-154), see MINECRAFT_WORLD_MAP.md §7 stage 1.
# Extracted because those blocks carried a real bug with nowhere durable to
# fix it, the same reason coinflip and mines_room_randomizer were pulled out
# (§3, GAPS.md 2026-07-14/15).
#
# Deliberately NOT a tick loop, unlike basin_qol/basin_secrets. The original
# root block at (82,62,152) is an impulse command_block with auto:0b -- it
# fires once per redstone pulse from the button/piston circuit beside it, not
# continuously. This function preserves that exactly: one pulse, one swap.
# (Verified 2026-07-28: auto=0b, powered=0b, and LastExecution=58540291
# against a gametime of 101149628 -- the chain had not fired in ~42.6M ticks,
# roughly 24 days of server uptime. The mechanic is dormant; whatever powers
# that circuit is a separate diagnosis from this bug.)
#
# THE BUG THIS FIXES: the original cleanup block at (81,63,154) read
#   tag @a[tag=roomA] remove roomAtag
# -- removing a tag named "roomAtag" (with a trailing space), which nothing
# ever adds. Its roomB counterpart at (81,63,153) correctly removed roomB.
# So roomA was applied and never cleared, leaving `tp @a[tag=roomA] 79 65 151`
# matching that player permanently, from anywhere in the world.
# Confirmed against the live world: of 25 files in basin/playerdata/, exactly
# one still carried a roomA tag (e6813c7a-6598-49b5-9885-fb2cf8536a53) and
# zero carried roomB -- precisely the asymmetry the typo predicts.

# --- Phase 1: mark occupants of each chamber ---
# The room is two twin chambers split by an invisible barrier wall at x=77
# (y65-66), sealed under a barrier roof at y=68. Zone and destination
# coordinates are preserved exactly from the raw command blocks.
# Zone A = x 75-76, y 64-66, z 147-150.  Zone B = x 78-79, y 64-66, z 146-150.
# The two boxes do not overlap, so no player is ever both roomA and roomB.
tag @a[x=75,y=64,z=147,dx=1,dy=3,dz=4] add roomA
tag @a[x=78,y=64,z=146,dx=1,dy=3,dz=5] add roomB

# --- Phase 2: swap them ---
# Both zones must be marked before either is teleported: moving zone A's
# occupants first would drop them into zone B's box and mark them a second
# time. The original chain got this ordering right; it only got cleanup wrong.
# Note (preserved from the as-built geometry, not a regression): the roomB
# destination (76,65,147) lands INSIDE zone A. Under the original per-pulse
# trigger that is harmless -- nothing re-marks them until the next button
# press. Left as built; changing the destinations would change how the
# secret feels to walk through.
tp @a[tag=roomA] 79 65 151
tp @a[tag=roomB] 76 65 147

# --- Phase 3: cleanup (THE FIX) ---
# Unconditional and untargeted: no [tag=...] filter, so this cannot silently
# no-op the way the original's `remove roomAtag` did, and it also heals any
# player still stranded with a leaked roomA tag from the raw version. Both
# tags are created and destroyed within this single function call, so neither
# can ever persist into playerdata again.
tag @a remove roomA
tag @a remove roomB
