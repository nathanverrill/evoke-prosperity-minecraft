"""Layered top-down maps of a world window (pure Python, no numpy).

  surface:  the topmost block of each column, relief-shaded, water by depth.
  band:     for a y range, the highest floor (a solid block with open space above)
            inside the band: halls, tunnels and caves show as their floors, brighter
            the higher they are; solid rock is dark.

Usage:
    python3 layer_map.py <region_dir> surface <x1> <z1> <x2> <z2> <out.png> [step] [ytop]
    python3 layer_map.py <region_dir> band <x1> <z1> <x2> <z2> <ylo> <yhi> <out.png> [step]
step samples every Nth block (1 = one pixel per block).
"""
import sys, os, math, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_pixelmap import read_chunk, decode_section, COLORS, color_for
COLORS.update({"soul_soil": (84, 64, 51), "soul_sand": (91, 70, 55), "mycelium": (111, 98, 101), "podzol": (91, 63, 24),
               "mud": (60, 57, 61), "smooth_stone": (158, 158, 158), "bricks": (150, 97, 83), "red_concrete": (142, 33, 33),
               "polished_blackstone": (53, 48, 56), "blackstone": (42, 36, 41), "rooted_dirt": (144, 103, 76),
               "dirt_path": (148, 122, 65), "farmland": (110, 75, 46), "chiseled_sandstone": (216, 203, 155),
               "iron_block": (220, 220, 220), "gold_block": (246, 208, 61), "cracked_stone_bricks": (118, 117, 118),
               "mossy_cobblestone": (110, 118, 94), "prismarine": (99, 156, 151), "dark_prismarine": (51, 91, 75),
               "white_stained_glass": (240, 240, 240), "light_blue_stained_glass": (150, 200, 230), "copper_bulb": (200, 130, 90)})

AIRISH = ("air", "light", "barrier", "structure_void", "torch", "lantern", "rail", "carpet", "button",
          "sign", "ladder", "vine", "short_grass", "tall_grass", "fern", "flower", "sapling", "dead_bush",
          "pressure_plate", "lever", "redstone_wire", "tripwire", "cobweb", "snow", "candle", "chain",
          "banner", "head", "skull", "pot", "bars", "glass_pane", "fence", "wall", "door", "rose", "tulip",
          "dandelion", "poppy", "orchid", "allium", "bluet", "daisy", "cornflower", "lily", "bush", "roots",
          "glow_lichen", "sculk_vein", "moss_carpet", "pointed_dripstone", "amethyst_cluster", "bud")
def airish(n):
    n = n.removeprefix("minecraft:")
    return any(k in n for k in AIRISH)

def chunks_in(region_dir, x1, z1, x2, z2):
    for rx in range(math.floor(x1 / 512), math.floor(x2 / 512) + 1):
        for rz in range(math.floor(z1 / 512), math.floor(z2 / 512) + 1):
            p = os.path.join(region_dir, f"r.{rx}.{rz}.mca")
            if not os.path.exists(p): continue
            data = open(p, "rb").read()
            for ci in range(1024):
                cx, cz = rx * 32 + ci % 32, rz * 32 + ci // 32
                if cx * 16 > x2 or cx * 16 + 15 < x1 or cz * 16 > z2 or cz * 16 + 15 < z1: continue
                try: nbt = read_chunk(data, ci)
                except Exception: continue
                if not nbt: continue
                secs = {}
                for s in nbt.get("sections") or []:
                    d = decode_section(s)
                    if d: secs[s.get("Y", 0)] = d
                yield cx, cz, secs

def name_at(secs, lx, y, lz):
    s = secs.get(y >> 4)
    if not s: return "minecraft:air"
    pal, idx = s
    return pal[0] if idx is None else pal[idx[(((y & 15) * 16) + lz) * 16 + lx]]

def png(path, W, H, px):
    raw = b"".join(b"\x00" + bytes(c for rgb in row for c in rgb) for row in px)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def render(region_dir, mode, x1, z1, x2, z2, out, step=1, ylo=-64, yhi=320):
    W, H = (x2 - x1) // step + 1, (z2 - z1) // step + 1
    hgt = [[None] * W for _ in range(H)]
    col = [[(18, 18, 22)] * W for _ in range(H)]
    for cx, cz, secs in chunks_in(region_dir, x1, z1, x2, z2):
        if not secs: continue
        top = max(secs) * 16 + 15
        for lx in range(16):
            wx = cx * 16 + lx
            if wx < x1 or wx > x2 or (wx - x1) % step: continue
            for lz in range(16):
                wz = cz * 16 + lz
                if wz < z1 or wz > z2 or (wz - z1) % step: continue
                i, j = (wz - z1) // step, (wx - x1) // step
                if mode == "surface":
                    wd = 0
                    for y in range(min(top, yhi), -65, -1):
                        n = name_at(secs, lx, y, lz)
                        if airish(n): continue
                        if "water" in n or "kelp" in n or "seagrass" in n:
                            wd += 1; continue
                        if wd:
                            c = color_for("minecraft:water"); f = max(0.45, 1 - wd * 0.06)
                            col[i][j] = tuple(int(v * f) for v in c); hgt[i][j] = y + wd
                        else:
                            col[i][j] = color_for(n); hgt[i][j] = y
                        break
                else:
                    prev_open = False
                    for y in range(yhi + 1, ylo - 1, -1):
                        n = name_at(secs, lx, y, lz)
                        if airish(n):
                            prev_open = True; continue
                        if prev_open and y <= yhi:
                            c = color_for(n) if "water" not in n else (60, 110, 210)
                            f = 0.55 + 0.45 * (y - ylo) / max(1, yhi - ylo)
                            col[i][j] = tuple(min(255, int(v * f)) for v in c); hgt[i][j] = y
                            break
                        prev_open = False
                    else:
                        col[i][j] = (34, 34, 38)
    if mode == "surface":       # relief: lit if higher than the neighbour above it on the map
        for i in range(1, H):
            for j in range(W):
                a, b = hgt[i][j], hgt[i - 1][j]
                if a is None or b is None: continue
                f = 1.12 if a > b else 0.86 if a < b else 1.0
                col[i][j] = tuple(max(0, min(255, int(v * f))) for v in col[i][j])
    png(out, W, H, col)
    print(f"{out}: {W}x{H}")

if __name__ == "__main__":
    a = sys.argv
    if a[2] == "surface":
        render(a[1], "surface", *map(int, a[3:7]), a[7], int(a[8]) if len(a) > 8 else 1, yhi=int(a[9]) if len(a) > 9 else 320)
    else:
        render(a[1], "band", *map(int, a[3:7]), a[9], int(a[10]) if len(a) > 10 else 1, ylo=int(a[7]), yhi=int(a[8]))
