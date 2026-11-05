"""Survey for the Undercity: writes adventure/undercity/site.json.

Reads a COPY of the world's region files (never the live ones):
    python3 adventure/undercity/survey.py <region dir holding r.0.0.mca>

Covers the Undercity box (x 200..300, z 330..410, y -60..-28, the floor
and the sump reaching below the -52 datum) with a two-block margin. It
records every cell that is not solid rock (air, water, lava, gravel,
sand) and every block that is not natural stone, so the generator can
seal the first and refuse to cut the second. It fails if anything built
by hand sits inside the box itself.
"""
import gzip, json, pathlib, struct, sys, zlib
from collections import Counter

REGION = pathlib.Path(sys.argv[1])
BOX = (200, 300, -60, -28, 330, 410)     # x0 x1 y0 y1 z0 z1
M = 2
LOOSE = {"air", "cave_air", "void_air", "water", "lava", "gravel", "sand", "red_sand",
         "suspicious_gravel", "suspicious_sand", "pointed_dripstone", "glow_lichen",
         "bubble_column", "seagrass", "tall_seagrass", "kelp", "kelp_plant"}
NATURAL = set("""stone deepslate tuff granite diorite andesite calcite dirt gravel clay smooth_basalt
cobbled_deepslate bedrock dripstone_block pointed_dripstone moss_block moss_carpet glow_lichen infested_deepslate
infested_stone raw_iron_block raw_copper_block sand magma_block obsidian air cave_air water lava amethyst_block
budding_amethyst small_amethyst_bud medium_amethyst_bud large_amethyst_bud amethyst_cluster sculk sculk_vein
sculk_sensor sculk_shrieker basalt blackstone coarse_dirt rooted_dirt hanging_roots cave_vines cave_vines_plant
spore_blossom azalea flowering_azalea big_dripleaf big_dripleaf_stem small_dripleaf clay mud bubble_column
seagrass tall_seagrass kelp kelp_plant""".split())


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


def blocks(c, y0, y1):
    out = {}
    cx, cz = c["xPos"], c["zPos"]
    for sec in c.get("sections", []):
        sy = sec["Y"]
        if sy * 16 > y1 or sy * 16 + 15 < y0:
            continue
        bs = sec.get("block_states")
        if not bs:
            continue
        names = [e["Name"].replace("minecraft:", "") for e in bs["palette"]]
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


x0, x1, y0, y1, z0, z1 = BOX
B = {}
missing = []
for cx in range((x0 - M) >> 4, ((x1 + M) >> 4) + 1):
    for cz in range((z0 - M) >> 4, ((z1 + M) >> 4) + 1):
        c = chunk(cx, cz)
        if c is None:
            missing.append((cx, cz))
            continue
        B.update(blocks(c, y0 - M, y1 + M))
assert not missing, f"chunks not generated in the copy: {missing}"

loose, built, census = [], [], Counter()
for (x, y, z), b in B.items():
    if not (x0 - M <= x <= x1 + M and y0 - M <= y <= y1 + M and z0 - M <= z <= z1 + M):
        continue
    census[b] += 1
    if b in LOOSE:
        loose.append([x, y, z, b])
    if b not in NATURAL and not b.endswith("_ore"):
        built.append([x, y, z, b])

inside = [c for c in built if x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1]
assert not inside, f"built blocks inside the box: {inside[:20]}"

out = pathlib.Path(__file__).parent / "site.json"
out.write_text(json.dumps({"box": BOX, "margin": M, "loose": sorted(loose), "built": sorted(built),
                           "census": dict(census.most_common())}, separators=(",", ":")))
print(f"{sum(census.values())} cells surveyed, {len(loose)} loose or liquid, "
      f"{len(built)} non-natural (all outside the box) -> {out}")
print("census:", ", ".join(f"{k} {v}" for k, v in census.most_common(14)))
