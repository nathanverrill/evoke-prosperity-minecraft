"""Survey for the Hoard: writes adventure/hoard/site.json.

Reads a COPY of the world's region files (never the live ones):
    python3 adventure/hoard/survey.py <region dir holding r.0.0.mca>

Records, for the cavern's box (x 0..90, z 300..360, y -48..-12) plus a
two-block margin, every cell that is liquid or loose (air, water, lava,
gravel, sand) so the generator can seal it, and every block that is not
natural rock. Over each daylight shaft it records the surface height and
block of every column within HOOD_R, and every non-natural block within
NEAR_R of the shaft above y 40, so a shaft never opens beside a building.
Along each shaft (y -11..71) it records the liquid, loose and cave-air
cells the lining has to seal. Badlands terracotta counts as natural: the
ground over the site is the badlands floor at y 64. Fails if anything built stands inside the box.
"""
import json, pathlib, struct, sys, zlib, gzip

REGION = pathlib.Path(sys.argv[1])
BOX = (-2, 92, -48, -12, 298, 362)          # x0 x1 y0 y1 z0 z1, box plus margin
SHAFTS = {"oculus": (45, 330), "nw": (21, 318), "sw": (21, 342),
          "ne": (69, 318), "se": (69, 342)}
HOOD_R, NEAR_R = 6, 16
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
PLANTS = {"short_grass", "tall_grass", "fern", "large_fern", "dead_bush", "dandelion", "poppy", "bush",
          "leaf_litter", "wildflowers", "firefly_bush", "pink_petals", "short_dry_grass", "tall_dry_grass",
          "snow", "moss_carpet", "pale_moss_carpet", "cornflower", "azure_bluet", "oxeye_daisy", "allium",
          "red_tulip", "orange_tulip", "white_tulip", "pink_tulip", "rose_bush", "peony", "lilac", "sunflower",
          "sweet_berry_bush", "brown_mushroom", "red_mushroom", "lily_of_the_valley", "blue_orchid"}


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
loose, built = [], []
for x in range(x0, x1 + 1):
    for z in range(z0, z1 + 1):
        for y in range(y0, y1 + 1):
            b = block(x, y, z)
            if b in LOOSE:
                loose.append([x, y, z, b])
            if b not in NATURAL:
                built.append([x, y, z, b])
inside = [c for c in built if 0 <= c[0] <= 90 and 300 <= c[2] <= 360]

shaft_loose = []
for name, (sx, sz) in SHAFTS.items():
    r = 3 if name == "oculus" else 2
    for x in range(sx - r, sx + r + 1):
        for z in range(sz - r, sz + r + 1):
            for y in range(y1 + 1, 72):
                b = block(x, y, z)
                if b in LOOSE and b not in ("air", "cave_air") or b in ("air", "cave_air") and y < 60:
                    shaft_loose.append([x, y, z, b])

surface, near = {}, {}
for name, (sx, sz) in SHAFTS.items():
    cols = {}
    for x in range(sx - HOOD_R, sx + HOOD_R + 1):
        for z in range(sz - HOOD_R, sz + HOOD_R + 1):
            for y in range(140, 30, -1):
                b = block(x, y, z)
                if b in ("air", "cave_air") or b in PLANTS:
                    continue
                cols[f"{x},{z}"] = [y, b]
                break
    surface[name] = cols
    hits = []
    for x in range(sx - NEAR_R, sx + NEAR_R + 1):
        for z in range(sz - NEAR_R, sz + NEAR_R + 1):
            for y in range(40, 140):
                b = block(x, y, z)
                if b not in NATURAL:
                    hits.append([x, y, z, b])
    near[name] = hits

out = pathlib.Path(__file__).parent / "site.json"
out.write_text(json.dumps({"box": BOX, "shafts": SHAFTS, "loose": sorted(loose), "shaft_loose": shaft_loose, "built": built,
                           "surface": surface, "near": near}, separators=(",", ":")))
print(f"{len(loose)} loose cells in the box, {len(shaft_loose)} along the shafts, {len(built)} non-natural cells in box+margin ({len(inside)} inside)")
for name in SHAFTS:
    hs = [v[0] for v in surface[name].values()]
    kinds = {}
    for v in surface[name].values():
        kinds[v[1]] = kinds.get(v[1], 0) + 1
    print(f"  {name}: surface y {min(hs)}..{max(hs)} {kinds}; {len(near[name])} non-natural within {NEAR_R}")
if inside:
    print("built inside:", inside[:20])
assert not inside, "built blocks inside the Hoard's box"
