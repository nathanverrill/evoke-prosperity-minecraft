"""Survey for the Wellspring doline: writes adventure/doline/site.json.

Reads a COPY of the world's region files (never the live ones):
    python3 adventure/doline/survey.py <region dir holding r.1.0.mca>

Records the surface height of every column over the rim and the spring,
and every cell in the cavern's box that is not solid rock (air, water,
lava, gravel, sand), so the generator can seal them.
"""
import json, pathlib, struct, sys, zlib, gzip

REGION = pathlib.Path(sys.argv[1])
TOP_BOX = (612, 646, 318, 348)            # x0 x1 z0 z1: the rim and the spring
CAVE_BOX = (540, 646, 8, 60, 284, 356)    # x0 x1 y0 y1 z0 z1
LOOSE = {"air", "cave_air", "water", "lava", "gravel", "sand", "red_sand",
         "suspicious_gravel", "suspicious_sand"}
PLANTS = {"short_grass", "tall_grass", "fern", "large_fern", "dead_bush",
          "dandelion", "poppy", "bush", "leaf_litter", "wildflowers"}


def nbt(b):
    p = [0]
    def rd(n):
        v = b[p[0]:p[0] + n]; p[0] += n; return v
    def s():
        return rd(struct.unpack(">H", rd(2))[0]).decode("utf-8", "replace")
    def pl(t):
        if t == 1: return struct.unpack(">b", rd(1))[0]
        if t == 2: return struct.unpack(">h", rd(2))[0]
        if t == 3: return struct.unpack(">i", rd(4))[0]
        if t == 4: return struct.unpack(">q", rd(8))[0]
        if t == 5: return struct.unpack(">f", rd(4))[0]
        if t == 6: return struct.unpack(">d", rd(8))[0]
        if t == 7: return rd(struct.unpack(">i", rd(4))[0])
        if t == 8: return s()
        if t == 9:
            et = rd(1)[0]; n = struct.unpack(">i", rd(4))[0]
            return [pl(et) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = rd(1)[0]
                if tt == 0: return d
                k = s(); d[k] = pl(tt)
        if t == 11:
            n = struct.unpack(">i", rd(4))[0]; return struct.unpack(">%di" % n, rd(4 * n))
        if t == 12:
            n = struct.unpack(">i", rd(4))[0]; return struct.unpack(">%dq" % n, rd(8 * n))
        raise ValueError(t)
    t = rd(1)[0]; s(); return pl(t)


_files = {}
def chunk(cx, cz):
    path = REGION / f"r.{cx >> 5}.{cz >> 5}.mca"
    if path not in _files:
        _files[path] = path.read_bytes()
    f = _files[path]
    i = 4 * ((cx & 31) + (cz & 31) * 32)
    off = int.from_bytes(f[i:i + 3], "big")
    if off == 0:
        return None
    o = off * 4096
    ln = struct.unpack(">i", f[o:o + 4])[0]
    data = f[o + 5:o + 4 + ln]
    return nbt(zlib.decompress(data) if f[o + 4] == 2 else gzip.decompress(data))


def blocks(c):
    out = {}
    cx, cz = c["xPos"], c["zPos"]
    for sec in c.get("sections", []):
        bs = sec.get("block_states")
        if not bs:
            continue
        names = [e["Name"].replace("minecraft:", "") for e in bs["palette"]]
        sy = sec["Y"]
        if "data" not in bs:
            for i in range(4096):
                out[(cx * 16 + (i & 15), sy * 16 + (i >> 8), cz * 16 + ((i >> 4) & 15))] = names[0]
            continue
        bits = max(4, (len(names) - 1).bit_length()); per = 64 // bits; mask = (1 << bits) - 1
        for i in range(4096):
            v = bs["data"][i // per]
            if v < 0:
                v += 1 << 64
            out[(cx * 16 + (i & 15), sy * 16 + (i >> 8), cz * 16 + ((i >> 4) & 15))] = names[(v >> ((i % per) * bits)) & mask]
    return out


B = {}
x0, x1, y0, y1, z0, z1 = CAVE_BOX
for cx in range(min(x0, TOP_BOX[0]) >> 4, (max(x1, TOP_BOX[1]) >> 4) + 1):
    for cz in range(min(z0, TOP_BOX[2]) >> 4, (max(z1, TOP_BOX[3]) >> 4) + 1):
        c = chunk(cx, cz)
        if c:
            B.update(blocks(c))

top = {}
for x in range(TOP_BOX[0], TOP_BOX[1] + 1):
    for z in range(TOP_BOX[2], TOP_BOX[3] + 1):
        for y in range(100, 40, -1):
            b = B.get((x, y, z), "air")
            if b in ("air", "cave_air") or b in PLANTS:
                continue
            top[f"{x},{z}"] = [y, b]
            break

loose = []
for (x, y, z), b in B.items():
    if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1 and b in LOOSE and x > 545:
        loose.append([x, y, z, b])

out = pathlib.Path(__file__).parent / "site.json"
out.write_text(json.dumps({"top": top, "loose": sorted(loose)}, separators=(",", ":")))
print(f"{len(top)} columns, {len(loose)} loose cells -> {out}")
