import sys, os, math
sys.path.insert(0, os.path.expanduser("~/Documents/repos/evoke-prosperity-minecraft/tools/world-tools"))
from render_pixelmap import read_chunk
from sweep import unpack

WORLD = "/private/tmp/claude-501/-Users-nathan-Documents-repos-evoke-prosperity/b27eabdb-d2f1-4e3f-a0ad-b3cc03c3d4f0/scratchpad/test-world-data/oasis/dimensions/minecraft/overworld/region"
_cache = {}

def chunk(cx, cz):
    k = (cx, cz)
    if k in _cache: return _cache[k]
    rx, rz = cx >> 5, cz >> 5
    p = os.path.join(WORLD, f"r.{rx}.{rz}.mca")
    secs = {}
    if os.path.exists(p):
        data = open(p, "rb").read()
        nbt = read_chunk(data, (cx & 31) + (cz & 31) * 32)
        if nbt:
            for s in nbt.get("sections", []):
                bs = s.get("block_states")
                if bs: secs[s["Y"]] = unpack(bs)
    _cache[k] = secs
    return secs

def block(x, y, z):
    secs = chunk(x >> 4, z >> 4)
    s = secs.get(y >> 4)
    if not s: return ("air", {})
    pal, idx = s
    i = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
    p = pal[0] if idx is None else pal[idx[i]]
    return (p["Name"].removeprefix("minecraft:"), p.get("Properties", {}))

CH = [("powered_rail","P"),("activator_rail","A"),("detector_rail","D"),("rail","="),
      ("redstone_block","R"),("command_block","C"),("barrier","b"),("water","w"),
      ("lava","L"),("cave_air","."),("void_air","."),("air","."),("light","l"),
      ("sea_lantern","*"),("lantern","*"),("glowstone","*"),("torch","*"),
      ("ladder","H"),("fence","|"),("slab","_"),("stairs","/"),("planks","p"),
      ("log","|"),("glass","g"),("sign","s"),("door","d"),("trapdoor","t"),
      ("cobblestone","c"),("deepslate","#"),("stone","#"),("dirt","#"),("grass_block","#"),
      ("gravel","#"),("tuff","#"),("andesite","#"),("diorite","#"),("granite","#"),("sand","s")]

def ch(n):
    for k, c in CH:
        if k in n: return c
    return "o"

def side(axis, fixed, a0, a1, y0, y1):
    """axis 'x': rows y (top down), cols x at z=fixed. axis 'z': cols z at x=fixed."""
    print(f"     " + "".join(str(abs(a) % 10) for a in range(a0, a1 + 1)))
    for y in range(y1, y0 - 1, -1):
        row = ""
        for a in range(a0, a1 + 1):
            n, _ = block(a, y, fixed) if axis == "x" else block(fixed, y, a)
            row += ch(n)
        print(f"{y:4d} {row}")

def top(y, x0, x1, z0, z1):
    print(f"     " + "".join(str(abs(a) % 10) for a in range(x0, x1 + 1)))
    for z in range(z0, z1 + 1):
        print(f"{z:4d} " + "".join(ch(block(x, y, z)[0]) for x in range(x0, x1 + 1)))
