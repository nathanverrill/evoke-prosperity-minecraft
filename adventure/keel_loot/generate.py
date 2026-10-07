"""Keel loot and pit fixes: writes cavern:build25 and story:cache/refill.

Survey (2026-10-07, scripts beside this file, run from a scratch copy of
the world): keelgrid.py reads the Keel area; keeltraps.py models walking,
stepping, jumping, climbing, swimming and falling from spawn and finds
cells a player can reach but never leave; keelentries.py lists where they
drop in; keelfix.py fills those (a cave or courtyard: close the drop; a
small pit: raise its floor), re-checks, and picks dead-end nooks for loot
that are reachable both ways. The coordinates below are its output,
frozen. Re-run the survey after any Keel terrain change.

Chests refill (story:cache/refill, every 5 min: empty, nobody within 12)
so nothing is first-come; vaults take an emerald key, once per player.
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
FILLS = [(-97, 61, 205, 'diorite'), (-97, 62, 205, 'diorite'), (-97, 63, 205, 'diorite'), (-97, 64, 205, 'diorite'), (-96, 61, 205, 'diorite'), (-96, 62, 205, 'diorite'), (-96, 63, 205, 'diorite'), (-96, 64, 205, 'diorite'), (-98, 61, 205, 'diorite'), (-98, 62, 205, 'diorite'), (-98, 63, 205, 'diorite'), (-99, 61, 205, 'diorite'), (-99, 62, 205, 'diorite'), (-99, 63, 205, 'diorite'), (-99, 64, 205, 'diorite'), (-95, 62, 205, 'coarse_dirt'), (-95, 63, 205, 'coarse_dirt'), (-95, 64, 205, 'coarse_dirt'), (-100, 61, 205, 'diorite'), (-100, 62, 205, 'diorite'), (-100, 63, 205, 'diorite'), (-100, 64, 205, 'diorite'), (-85, 60, 229, 'diorite'), (-85, 61, 229, 'diorite'), (-85, 62, 229, 'diorite'), (-85, 63, 229, 'diorite'), (-85, 64, 229, 'diorite'), (-85, 65, 229, 'diorite'), (-85, 60, 230, 'stone'), (-85, 61, 230, 'stone'), (-85, 62, 230, 'stone'), (-85, 63, 230, 'stone'), (-85, 64, 230, 'stone'), (-43, 65, 230, 'soul_soil'), (-43, 66, 230, 'soul_soil'), (-43, 67, 230, 'soul_soil'), (-14, 65, 212, 'andesite'), (-14, 65, 213, 'andesite'), (-14, 65, 214, 'andesite'), (-14, 65, 215, 'andesite'), (-14, 65, 216, 'andesite'), (-65, 61, 177, 'coarse_dirt'), (-65, 60, 178, 'dirt'), (-65, 61, 179, 'coarse_dirt'), (13, 85, 236, 'terracotta'), (14, 86, 236, 'terracotta'), (-25, 75, 158, 'terracotta'), (-9, 76, 158, 'terracotta'), (-66, 63, 173, 'coarse_dirt'), (-143, 65, 141, 'coarse_dirt'), (19, 83, 185, 'terracotta')]
CHESTS = [((-151, 65, 223), 'north'), ((-97, 62, 135), 'north'), ((-44, 65, 167), 'west'), ((22, 86, 200), 'west'), ((-101, 64, 194), 'south'), ((-147, 64, 145), 'south'), ((-16, 82, 136), 'east'), ((-114, 65, 230), 'east'), ((-64, 65, 200), 'south'), ((10, 80, 234), 'north'), ((-18, 65, 206), 'south'), ((-61, 64, 137), 'south')]
VAULTS = [((25, 87, 135), 'east'), ((-38, 67, 228), 'east'), ((-153, 61, 184), 'west'), ((-91, 62, 164), 'east'), ((-125, 62, 162), 'north')]
C = ["# v25: Keel pit fixes and loot (adventure/keel_loot/generate.py)"]
for x, y, z, b in FILLS:
    C.append(f"fill {x} {y} {z} {x} {y} {z} minecraft:{b} replace #minecraft:replaceable")
for (x, y, z), face in CHESTS:
    C.append(f'setblock {x} {y} {z} minecraft:chest[facing={face}]{{LootTable:"story:keel_cache"}} keep')
for (x, y, z), face in VAULTS:
    C.append(f'setblock {x} {y} {z} minecraft:vault[facing={face}]{{config:{{key_item:{{id:"minecraft:emerald",count:1}},loot_table:"story:keel_vault"}}}} keep')
(ROOT / "server/datapacks/cavern/data/cavern/function/build25.mcfunction").write_text("\n".join(C) + "\n")
F = ["# refill each Keel cache chest that is empty and has nobody near (from story:tick every 5 min)"]
for (x, y, z), face in CHESTS:
    F.append(f'execute if block {x} {y} {z} minecraft:chest unless data block {x} {y} {z} Items[0] '
             f'unless entity @a[x={x},y={y},z={z},distance=..12] run data merge block {x} {y} {z} {{LootTable:"story:keel_cache"}}')
(ROOT / "server/datapacks/story/data/story/function/cache/refill.mcfunction").write_text("\n".join(F) + "\n")
# v27: Keel's protection widened to the whole town (keelwide.py); these
# fills close the pits that would otherwise trap players inside the new
# boxes and inside Halyard. The fenced quarry west of town (z 208..224)
# stays unprotected on purpose: it is the dig pit, and digging gets you out.
FILLS27 = [(16, 95, 71, 'waxed_copper_block')] + [(16, y, 71, 'terracotta') for y in range(96, 102)] + [ (16, 95, 72, 'waxed_copper_block'), (18, 98, 72, 'terracotta'), (1, 91, 97, 'stone_bricks'), (2, 91, 97, 'stone_bricks'), (3, 91, 97, 'stone_bricks'), (3, 91, 96, 'stone_bricks'), (4, 91, 95, 'stone_bricks'), (5, 91, 95, 'stone_bricks'), (5, 90, 96, 'terracotta'), (6, 91, 97, 'stone_bricks'), (7, 91, 98, 'stone_bricks'), (7, 90, 97, 'terracotta'), (7, 90, 96, 'terracotta'), (5, 91, 98, 'stone_bricks'), (5, 91, 99, 'stone_bricks'), (5, 91, 97, 'stone_bricks'), (3, 91, 95, 'stone_bricks'), (-179, 61, 184, 'soul_soil'), (-179, 62, 183, 'dirt'), (-179, 62, 182, 'dirt'), (-179, 61, 185, 'soul_soil'), (-179, 61, 186, 'soul_soil'), (-174, 62, 181, 'soul_soil'), (-175, 62, 181, 'soul_soil'), (-176, 62, 181, 'soul_soil'), (-177, 62, 181, 'soul_soil'), (34, 100, 111, 'pale_oak_leaves[persistent=true]'), (34, 101, 112, 'pale_oak_leaves[persistent=true]'), (38, 97, 107, 'pale_oak_leaves[persistent=true]'), (39, 97, 108, 'pale_oak_leaves[persistent=true]'), (35, 98, 108, 'pale_oak_leaves[persistent=true]'), (-179, 62, 186, 'soul_soil'), (-179, 62, 185, 'soul_soil')]
B = ["# v27: pit fills for Keel's widened protection (adventure/keel_loot/generate.py)"]
for x, y, z, b in FILLS27:
    B.append(f"fill {x} {y} {z} {x} {y} {z} minecraft:{b} replace #minecraft:replaceable")
(ROOT / "server/datapacks/cavern/data/cavern/function/build27.mcfunction").write_text("\n".join(B) + "\n")
print("build27:", len(FILLS27), "fills")
print("build25:", len(C) - 1, "commands;", len(CHESTS), "chests,", len(VAULTS), "vaults,", len(FILLS), "fills")

# v30: a plain name sign at the quarry's east mouth, facing town.
Q = ["# v30: the quarry's sign (adventure/keel_loot/generate.py)",
     'fill -155 65 212 -155 65 212 minecraft:oak_sign[rotation=12]{front_text:{messages:["","QUARRY","",""]}} replace #minecraft:replaceable']
(ROOT / "server/datapacks/cavern/data/cavern/function/build30.mcfunction").write_text("\n".join(Q) + "\n")
print("build30: quarry sign")

