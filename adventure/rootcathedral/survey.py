"""Survey for the Root Cathedral: writes adventure/rootcathedral/site.json.

Reads a COPY of the world's region files (never the live ones):
    python3 adventure/rootcathedral/survey.py <region dir holding r.-1.0.mca>

Covers the cavern box (x -200..-120, z 290..360, y -52..-5) with a
two-block margin. Records every cell that is not solid rock (air, water,
lava, gravel, sand) so the generator can seal them, every block that is
not natural rock (a built block), and a census of what the box holds.
Refuses to finish if anything built sits inside the box itself.
"""
import collections, gzip, json, pathlib, struct, sys, zlib

REGION = pathlib.Path(sys.argv[1])
BOX = (-200, -120, -52, -5, 290, 360)          # x0 x1 y0 y1 z0 z1
MARGIN = 2
LOOSE = {"air", "cave_air", "water", "lava", "gravel", "sand", "red_sand",
         "suspicious_gravel", "suspicious_sand", "bubble_column"}
NATURAL = set("""stone deepslate tuff granite diorite andesite calcite dirt gravel clay smooth_basalt
cobbled_deepslate bedrock dripstone_block pointed_dripstone moss_block moss_carpet glow_lichen
infested_deepslate infested_stone raw_iron_block raw_copper_block sand magma_block obsidian air cave_air
water lava amethyst_block budding_amethyst amethyst_cluster large_amethyst_bud medium_amethyst_bud
small_amethyst_bud sculk sculk_vein sculk_sensor sculk_catalyst sculk_shrieker coal_ore iron_ore copper_ore
gold_ore redstone_ore lapis_ore diamond_ore emerald_ore deepslate_coal_ore deepslate_iron_ore
deepslate_copper_ore deepslate_gold_ore deepslate_redstone_ore deepslate_lapis_ore deepslate_diamond_ore
deepslate_emerald_ore rooted_dirt hanging_roots cave_vines cave_vines_plant spore_blossom azalea
flowering_azalea big_dripleaf big_dripleaf_stem small_dripleaf clay mud""".split())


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


x0, x1, y0, y1, z0, z1 = BOX
mx0, mx1, my0, my1, mz0, mz1 = x0 - MARGIN, x1 + MARGIN, y0 - MARGIN, y1 + MARGIN, z0 - MARGIN, z1 + MARGIN
B = {}
missing = []
for cx in range(mx0 >> 4, (mx1 >> 4) + 1):
    for cz in range(mz0 >> 4, (mz1 >> 4) + 1):
        c = chunk(cx, cz)
        if not c:
            missing.append((cx, cz))
            continue
        for sec in c.get("sections", []):
            sy = sec["Y"]
            if sy * 16 + 15 < my0 or sy * 16 > my1:
                continue
            bs = sec.get("block_states")
            if not bs:
                continue
            names = [e["Name"].replace("minecraft:", "") for e in bs["palette"]]
            data = bs.get("data")
            bits = max(4, (len(names) - 1).bit_length()); per = 64 // bits; mask = (1 << bits) - 1
            for i in range(4096):
                x, y, z = cx * 16 + (i & 15), sy * 16 + (i >> 8), cz * 16 + ((i >> 4) & 15)
                if not (mx0 <= x <= mx1 and my0 <= y <= my1 and mz0 <= z <= mz1):
                    continue
                if data is None:
                    B[(x, y, z)] = names[0]
                    continue
                v = data[i // per]
                if v < 0:
                    v += 1 << 64
                B[(x, y, z)] = names[(v >> ((i % per) * bits)) & mask]
assert not missing, f"chunks missing from the copy: {missing}"


def inside(c):
    return x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1


loose = sorted([x, y, z, b] for (x, y, z), b in B.items() if b in LOOSE)
built = sorted([x, y, z, b] for (x, y, z), b in B.items() if b not in NATURAL)
census = collections.Counter(b for c, b in B.items() if inside(c))
built_inside = [c for c in built if inside(c)]
assert not built_inside, f"built blocks inside the box: {built_inside[:20]}"

out = pathlib.Path(__file__).parent / "site.json"
out.write_text(json.dumps({"box": BOX, "margin": MARGIN, "loose": loose, "built": built,
                           "census": dict(census.most_common())}, separators=(",", ":")))
lc = collections.Counter(b for *_, b in loose)
print(f"{len(B)} cells read, {len(loose)} loose ({dict(lc)}), {len(built)} built in the margin, "
      f"0 built inside -> {out}")
print("census:", dict(census.most_common(25)))
