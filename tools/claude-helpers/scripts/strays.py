import sys
from boxview import block, _cache
X0, X1, Z0, Z1, Y0, Y1 = [int(v) for v in sys.argv[1:7]]
_cache.clear()
AIRS = {"air", "cave_air", "void_air"}
def b(x, y, z): return block(x, y, z)
SOFT = ("_sign", "_door", "_trapdoor", "torch", "_button", "lever", "ladder", "_banner", "lantern", "chain", "rail", "pressure_plate", "_carpet", "flower_pot", "tripwire", "redstone_wire", "repeater", "comparator", "candle", "_bed", "bell", "end_rod", "lightning_rod", "skull", "_head")
NAT = {"stone","dirt","coarse_dirt","soul_soil","terracotta","white_terracotta","andesite","diorite","granite","gravel","sand","grass_block","short_grass","tall_grass","dead_bush","fern","coal_ore","copper_ore","iron_ore","mycelium","red_terracotta","yellow_terracotta","orange_terracotta","brown_terracotta","light_gray_terracotta","podzol","rooted_dirt","red_sand","vine","water","lava","tuff","deepslate","calcite","clay","sandstone","red_sandstone","snow","glow_lichen","bush","firefly_bush","leaf_litter","short_dry_grass","tall_dry_grass","cactus","pointed_dripstone","dripstone_block","bedrock","gold_ore","redstone_ore","lapis_ore","emerald_ore","diamond_ore","cobweb","packed_mud"}
def solid(n): return n not in AIRS and not any(n.endswith(s) or s in n for s in SOFT) and n not in ("short_grass","tall_grass","dead_bush","vine","water")
DIR = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0)}
found = []
for x in range(X0, X1 + 1):
    for z in range(Z0, Z1 + 1):
        for y in range(Y0, Y1 + 1):
            n, p = b(x, y, z)
            if n in AIRS or n in NAT or n.endswith(("_log", "_leaves")): continue
            why = None
            if n.endswith("_wall_sign") or n.endswith("wall_torch") or n == "ladder" or n.endswith("_wall_banner") or n.endswith("_button") and p.get("face") == "wall" or n == "lever" and p.get("face") == "wall":
                dx, dy, dz = DIR.get(p.get("facing", "north"), (0, 0, 0))
                if not solid(b(x - dx, y, z - dz)[0]): why = "wall-mounted, nothing behind"
            elif n.endswith("_door"):
                if p.get("half") == "lower" and not solid(b(x, y - 1, z)[0]): why = "door, nothing under"
                if p.get("half") == "lower" and not b(x, y + 1, z)[0].endswith("_door"): why = "half a door"
                if p.get("half") == "upper" and not b(x, y - 1, z)[0].endswith("_door"): why = "half a door"
            elif n.endswith("_sign") and not n.endswith("hanging_sign") or n in ("torch", "soul_torch", "redstone_torch") or n.endswith("_carpet") or n.endswith("pressure_plate") or "rail" in n or n == "flower_pot" or n.startswith("potted_") or n.endswith("_banner"):
                if not solid(b(x, y - 1, z)[0]): why = "needs a floor, has none"
            elif n.endswith("hanging_sign") and not n.endswith("wall_hanging_sign"):
                if b(x, y + 1, z)[0] in AIRS: why = "hanging sign, nothing above"
            elif n == "lantern" or n == "soul_lantern":
                if p.get("hanging") == "true" and b(x, y + 1, z)[0] in AIRS: why = "hanging lantern, nothing above"
                if p.get("hanging") == "false" and b(x, y - 1, z)[0] in AIRS: why = "standing lantern, nothing under"
            if not why and all(b(x + dx, y + dy, z + dz)[0] in AIRS for dx, dy, dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))):
                why = "floating alone"
            if why: found.append((x, y, z, n, why))
for f in found: print(f)
print(len(found), "strays")
