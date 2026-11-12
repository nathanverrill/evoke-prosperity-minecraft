"""Survey for the Watcher's hall: writes adventure/watcher/site.json.

Reads a COPY of the world's region files (never the live ones):
    python3 adventure/watcher/survey.py <region dir holding r.-1.0.mca>

Records, for the build box (x -100..-30, z 376..450, y -64..66: the hall and
its shafts up to the badlands floor at y 64) plus a two-block margin, and for
the spur box (x -80..-50, z 328..376, y -46..-28: where the way in leaves the
company cut), every cell that is liquid or loose (air, water, lava, gravel, sand)
so the generator can seal against it, every block that is not natural rock,
and every bedrock cell (the generator never places a block where bedrock
stands, and nothing below y -59). Fails if anything built stands inside the
build box (the spur box holds the company cut, so it is only recorded).
"""
import json, pathlib, struct, sys, zlib, gzip

REGION = pathlib.Path(sys.argv[1])
BOX = (-100, -30, -64, 66, 376, 450)       # x0 x1 y0 y1 z0 z1, the build box
SPUR = (-80, -50, -46, -28, 328, 375)      # where the way in leaves the company cut
M = 2
LOOSE = {"air", "cave_air", "water", "lava", "gravel", "sand", "red_sand",
         "suspicious_gravel", "suspicious_sand", "pointed_dripstone"}
NATURAL = set("""stone deepslate tuff granite diorite andesite calcite dirt coarse_dirt rooted_dirt gravel clay
smooth_basalt cobbled_deepslate bedrock dripstone_block pointed_dripstone moss_block moss_carpet glow_lichen
infested_deepslate infested_stone raw_iron_block raw_copper_block sand sandstone red_sand magma_block obsidian
air cave_air water lava amethyst_block budding_amethyst small_amethyst_bud medium_amethyst_bud large_amethyst_bud
amethyst_cluster grass_block podzol mud mycelium snow snow_block ice packed_ice powder_snow short_grass tall_grass
fern large_fern dead_bush dandelion poppy bush leaf_litter wildflowers firefly_bush cave_vines cave_vines_plant
hanging_roots spore_blossom big_dripleaf big_dripleaf_stem small_dripleaf azalea flowering_azalea seagrass
tall_seagrass kelp kelp_plant sculk sculk_vein sculk_sensor sculk_shrieker vine sugar_cane pumpkin melon
sweet_berry_bush oak_log birch_log spruce_log dark_oak_log jungle_log acacia_log cherry_log pale_oak_log
oak_leaves birch_leaves spruce_leaves dark_oak_leaves jungle_leaves acacia_leaves azalea_leaves
flowering_azalea_leaves cherry_leaves pale_oak_leaves mangrove_leaves mangrove_log mangrove_roots
brown_mushroom red_mushroom pink_petals lily_pad cactus cornflower azure_bluet oxeye_daisy allium
blue_orchid lily_of_the_valley red_tulip orange_tulip white_tulip pink_tulip rose_bush peony lilac sunflower
pale_moss_block pale_moss_carpet pale_hanging_moss open_eyeblossom closed_eyeblossom cactus_flower
short_dry_grass tall_dry_grass terracotta white_terracotta orange_terracotta yellow_terracotta
red_terracotta brown_terracotta light_gray_terracotta red_sandstone soul_soil""".split())
NATURAL |= {n for n in [f"{o}_ore" for o in "coal iron copper gold redstone lapis diamond emerald".split()]}
NATURAL |= {f"deepslate_{n}" for n in list(NATURAL) if n.endswith("_ore")}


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


_files, _chunks = {}, {}
def column_sections(cx, cz):
    if (cx, cz) in _chunks:
        return _chunks[(cx, cz)]
    path = REGION / f"r.{cx >> 5}.{cz >> 5}.mca"
    if path not in _files:
        _files[path] = path.read_bytes()
    f = _files[path]
    i = 4 * ((cx & 31) + (cz & 31) * 32)
    off = int.from_bytes(f[i:i + 3], "big")
    secs = {}
    if off:
        o = off * 4096
        ln = struct.unpack(">i", f[o:o + 4])[0]
        d = f[o + 5:o + 4 + ln]
        c = nbt(zlib.decompress(d) if f[o + 4] == 2 else gzip.decompress(d))
        for sec in c.get("sections", []):
            bs = sec.get("block_states")
            if bs:
                secs[sec["Y"]] = ([e["Name"].replace("minecraft:", "") for e in bs["palette"]], bs.get("data"))
    _chunks[(cx, cz)] = secs
    return secs


def block(x, y, z):
    secs = column_sections(x >> 4, z >> 4)
    if (y >> 4) not in secs:
        return "air"
    names, data = secs[y >> 4]
    if data is None:
        return names[0]
    i = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
    bits = max(4, (len(names) - 1).bit_length()); per = 64 // bits
    v = data[i // per]
    if v < 0:
        v += 1 << 64
    return names[(v >> ((i % per) * bits)) & ((1 << bits) - 1)]


x0, x1, y0, y1, z0, z1 = BOX
loose, built, bedrock = [], [], []
kinds = {}
seen = set()
def scan(bx, margin, is_box):
    a0, a1, b0, b1, c0, c1 = bx
    for x in range(a0 - margin, a1 + margin + 1):
        for z in range(c0 - margin, c1 + margin + 1):
            for y in range(b0, b1 + margin + 1):
                if (x, y, z) in seen:
                    continue
                seen.add((x, y, z))
                b = block(x, y, z)
                if is_box and x0 <= x <= x1 and z0 <= z <= z1 and y <= y1:
                    kinds[b] = kinds.get(b, 0) + 1
                if b == "bedrock":
                    bedrock.append([x, y, z])
                if b in LOOSE:
                    loose.append([x, y, z, b])
                if b not in NATURAL:
                    built.append([x, y, z, b])
scan(BOX, M, True)
scan(SPUR, 0, False)
inside = [c for c in built if x0 <= c[0] <= x1 and z0 <= c[2] <= z1 and c[1] <= y1]
high_bedrock = [c for c in bedrock if c[1] >= -59 and x0 <= c[0] <= x1 and z0 <= c[2] <= z1]
surface = {}
for x in range(x0 - M, x1 + M + 1):
    for z in range(z0 - M, z1 + M + 1):
        for y in range(y1 + M, 40, -1):
            b = block(x, y, z)
            if b not in ("air", "cave_air", "dead_bush", "short_dry_grass", "tall_dry_grass"):
                surface[f"{x},{z}"] = [y, b]
                break

out = pathlib.Path(__file__).parent / "site.json"
out.write_text(json.dumps({"box": BOX, "spur": SPUR, "margin": M, "loose": sorted(loose), "built": built,
                           "bedrock": sorted(bedrock), "surface": surface}, separators=(",", ":")))
lk = {}
for c in loose:
    if c[1] <= 63:
        lk[c[3]] = lk.get(c[3], 0) + 1
print(f"{len(loose)} loose or liquid cells (below y 64: {lk})")
print(f"{len(built)} non-natural cells in box+margin+spur ({len(inside)} inside the build box)")
print("built in spur box:", sorted({c[3] for c in built if c not in inside}))
print(f"{len(bedrock)} bedrock cells; {len(high_bedrock)} at y >= -59 inside the box")
hs = {}
for v in surface.values():
    hs[v[0]] = hs.get(v[0], 0) + 1
print("surface heights:", hs)
print("box contents:", dict(sorted(kinds.items(), key=lambda kv: -kv[1])[:20]))
if inside:
    print("built inside:", inside[:20])
assert not inside, "built blocks inside the Watcher's box"
assert not high_bedrock, high_bedrock[:10]
