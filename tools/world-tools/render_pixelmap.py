"""Top-down pixel map of a world window, 1 block = 1 pixel.

Decodes whole chunks (sections' block_states palettes + packed indices)
rather than per-block lookups, so a town-scale window renders in minutes.
Relief-shaded like a vanilla map: a column brighter than its northern
neighbour is lit, darker is shadowed; water shades by depth.

Usage:
    python3 render_pixelmap.py <region_dir> <x1> <z1> <x2> <z2> <out.png>

<region_dir> is the directory holding r.X.Z.mca. From 26.1 on that is
<world>/dimensions/minecraft/overworld/region, not <world>/region.
"""
import sys, os, zlib, struct, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mca_nbt_dump import parse_nbt

COLORS = {
    "water": (63, 118, 228), "lava": (207, 92, 20), "grass_block": (121, 170, 72),
    "dirt": (134, 96, 67), "coarse_dirt": (119, 85, 59), "sand": (219, 207, 163),
    "sandstone": (216, 203, 155), "smooth_sandstone": (222, 209, 160),
    "cut_sandstone": (214, 200, 152), "red_sand": (190, 102, 33),
    "stone": (125, 125, 125), "cobblestone": (110, 110, 110),
    "deepslate": (80, 80, 86), "cobbled_deepslate": (90, 90, 96),
    "polished_deepslate": (72, 72, 78), "tuff": (108, 109, 102),
    "calcite": (223, 224, 220), "gravel": (136, 126, 126),
    "snow": (248, 248, 248), "snow_block": (246, 246, 246),
    "white_concrete": (237, 235, 233), "light_blue_concrete": (74, 180, 213),
    "smooth_quartz": (235, 229, 222), "quartz_block": (235, 229, 222),
    "oak_planks": (162, 130, 78), "spruce_planks": (114, 84, 48),
    "dark_oak_planks": (66, 43, 20), "dark_oak_log": (52, 35, 20),
    "oak_log": (109, 85, 50), "oak_leaves": (60, 110, 30),
    "birch_leaves": (90, 130, 60), "spruce_leaves": (45, 80, 40),
    "azalea_leaves": (80, 120, 50), "flowering_azalea_leaves": (120, 110, 90),
    "moss_block": (89, 109, 45), "moss_carpet": (89, 109, 45),
    "terracotta": (152, 94, 67), "white_terracotta": (209, 178, 161),
    "yellow_terracotta": (186, 133, 35), "orange_terracotta": (161, 83, 37),
    "light_gray_terracotta": (135, 106, 97), "red_terracotta": (143, 61, 46),
    "brown_terracotta": (77, 51, 35), "copper_block": (192, 107, 79),
    "exposed_copper": (161, 125, 103), "cut_copper": (191, 106, 78),
    "oxidized_copper": (82, 162, 132), "weathered_copper": (108, 153, 110),
    "amethyst_block": (133, 97, 191), "budding_amethyst": (132, 96, 186),
    "sea_lantern": (172, 199, 190), "glowstone": (254, 217, 128),
    "shroomlight": (240, 146, 70), "ochre_froglight": (250, 217, 117),
    "pearlescent_froglight": (245, 224, 229), "verdant_froglight": (224, 244, 201),
    "iron_bars": (154, 154, 154), "rail": (120, 100, 80),
    "glass": (200, 220, 225), "bedrock": (60, 60, 60),
    "stone_bricks": (122, 121, 122), "mud_brick": (137, 103, 79),
    "packed_mud": (142, 106, 79), "grass": (110, 160, 65),
    "tall_grass": (110, 160, 65), "fern": (100, 150, 60),
    "ice": (160, 200, 250), "packed_ice": (140, 180, 240),
}
def color_for(name):
    n = name.removeprefix("minecraft:")
    if n in COLORS: return COLORS[n]
    if "leaves" in n: return (70, 115, 40)
    if "water" in n: return COLORS["water"]
    if "ore" in n: return (130, 128, 122)
    if "copper" in n: return (170, 115, 90)
    if "deepslate" in n: return (84, 84, 90)
    if "sand" in n: return (214, 201, 155)
    if "planks" in n or "log" in n or "wood" in n: return (130, 100, 60)
    if "concrete" in n or "wool" in n or "terracotta" in n: return (150, 120, 100)
    h = hash(n) & 0xFFFFFF
    return (90 + (h & 63), 90 + ((h >> 8) & 63), 90 + ((h >> 16) & 63))

SKIP = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air",
        "minecraft:light", "minecraft:barrier"}

def decode_section(sec):
    bs = sec.get("block_states")
    if not bs: return None
    pal = [p["Name"] for p in bs["palette"]]
    if len(pal) == 1:
        return (pal, None)
    data = bs.get("data")
    if data is None: return (pal, None)
    bits = max(4, (len(pal) - 1).bit_length())
    per = 64 // bits
    mask = (1 << bits) - 1
    idx = bytearray(4096)
    i = 0
    for long in data:
        long &= (1 << 64) - 1
        for _ in range(per):
            if i >= 4096: break
            idx[i] = long & mask
            long >>= bits
            i += 1
    return (pal, idx)

def read_chunk(data, idx):
    off = struct.unpack(">I", b"\x00" + data[idx*4:idx*4+3])[0]
    if not off: return None
    ln = struct.unpack(">I", data[off*4096:off*4096+4])[0]
    comp = data[off*4096+4]
    raw = data[off*4096+5:off*4096+4+ln]
    if comp == 2: raw = zlib.decompress(raw)
    elif comp == 1: import gzip; raw = gzip.decompress(raw)
    nbt = parse_nbt(raw)
    if isinstance(nbt, tuple): nbt = nbt[1]
    return nbt

def main():
    region_dir, x1, z1, x2, z2, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
    W, H = x2 - x1 + 1, z2 - z1 + 1
    top = [[None]*W for _ in range(H)]      # (block, y, waterdepth)
    for rx in range(math.floor(x1/512), math.floor(x2/512)+1):
        for rz in range(math.floor(z1/512), math.floor(z2/512)+1):
            path = os.path.join(region_dir, f"r.{rx}.{rz}.mca")
            if not os.path.exists(path): continue
            data = open(path, "rb").read()
            for ci in range(1024):
                cx = rx*32 + (ci % 32); cz = rz*32 + (ci // 32)
                bx0, bz0 = cx*16, cz*16
                if bx0 > x2 or bx0+15 < x1 or bz0 > z2 or bz0+15 < z1: continue
                try:
                    nbt = read_chunk(data, ci)
                except Exception:
                    continue
                if not nbt: continue
                secs = nbt.get("sections") or nbt.get("Sections") or []
                decoded = []
                for s in secs:
                    d = decode_section(s)
                    if d: decoded.append((s.get("Y", 0), d))
                decoded.sort(key=lambda t: -t[0])
                for lx in range(16):
                    for lz in range(16):
                        wx, wz = bx0+lx, bz0+lz
                        if not (x1 <= wx <= x2 and z1 <= wz <= z2): continue
                        found = None; wdepth = 0
                        for sy, (pal, idxs) in decoded:
                            if found and found[0] != "W": break
                            for ly in range(15, -1, -1):
                                name = pal[0] if idxs is None else pal[idxs[(ly*16+lz)*16+lx]]
                                if name in SKIP:
                                    continue
                                if name.endswith("water") and found is None:
                                    found = ("W", sy*16+ly); continue
                                if name.endswith("water"):
                                    wdepth += 1; continue
                                if found and found[0] == "W":
                                    top[wz-z1][wx-x1] = ("minecraft:water", found[1], wdepth)
                                else:
                                    top[wz-z1][wx-x1] = (name, sy*16+ly, 0)
                                found = ("S",)
                                break
                            if found and found[0] == "S": break
                        if found and found[0] == "W" and top[wz-z1][wx-x1] is None:
                            top[wz-z1][wx-x1] = ("minecraft:water", found[1], 20)
    # relief shade + emit rows
    rows = []
    for r in range(H):
        line = bytearray()
        for c in range(W):
            cell = top[r][c]
            if cell is None:
                line += bytes((24, 24, 28)); continue
            name, y, wd = cell
            col = color_for(name)
            if name == "minecraft:water":
                f = max(0.45, 1.0 - wd*0.06)
                col = (int(col[0]*f), int(col[1]*f), int(col[2]*f))
            else:
                north = top[r-1][c] if r > 0 else None
                ny = north[1] if north else y
                f = 1.12 if y > ny else (0.82 if y < ny else 0.97)
                f *= 0.86 + 0.14 * max(0.0, min(1.0, (y+64)/250))
                col = tuple(min(255, int(ch*f)) for ch in col)
            line += bytes(col)
        rows.append(bytes(line))
    # pure-python PNG
    def chunk(tag, payload):
        return struct.pack(">I", len(payload)) + tag + payload + \
               struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + row for row in rows)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    open(out, "wb").write(png)
    print(f"{out}: {W}x{H}, {len(png)} bytes")

if __name__ == "__main__":
    main()
