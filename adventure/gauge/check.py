"""Survey and checks for the Halyard Water Board gauge (adventure/gauge/generate.py).

Reads a COPY of the world (never the live one), through boxview:
    BASIN_REGION_DIR=<copy>/dimensions/minecraft/overworld/region python3 check.py survey
        writes site.json: surface top (y, block) for x -50..-20, z 90..112
    BASIN_REGION_DIR=... python3 check.py [elevation.png]
        1. sight: every dial cell seen from the tank-top eye (and two more summit eyes),
           ray-marched through the copy plus the build; lists anything in the way
        2. walkway: every sightline from Halyard's terrace walkway down to Keel that passes
           over the build and is clear in the copy must stay clear with the build
        3. climb: a walk-and-jump search (basincheck_jump's movement model) from Keel's floor,
           and separately from the trough and the mouth, with and without the build
        4. halyard: every cell changed inside Halyard's yawp box (x -45..115, y 75+,
           z 50..195) and what it was; only air and natural hillside allowed, nothing at the
           terrace (x > -29 or y > 92)
        5. overwrite and chunks: no built block replaced anywhere; all cells force-loaded
        6. an ASCII elevation of the dial as seen from the tank; a PNG if a path is given
"""
import json, math, os, pathlib, struct, sys, zlib
from collections import deque

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools/world-tools"))
sys.path.insert(0, str(ROOT / "tools/claude-helpers/scripts"))
import boxview                                   # noqa: E402

EYE = (-165.5, 109.62, 106.5)                    # standing on the tank summit (floor y 107)
EYES = [EYE, (-162.5, 109.62, 106.5), (-163.5, 109.62, 103.5)]   # the given eye and the summit's near side
BACK_EYES = [(-168.5, 109.62, 109.5), (-168.5, 109.62, 103.5)]   # far side: the dome's top hides the low rows
FORCE = (-48, 96, -17, 127)                      # forceload add x0 z0 x1 z1
HALYARD = (-45, 75, 50, 115, 320, 195)           # yawp halyard
SOFT = {"air", "cave_air", "void_air", "short_grass", "tall_grass", "dead_bush", "vine", "fern"}
TERRAIN = SOFT | {"terracotta", "white_terracotta", "orange_terracotta", "yellow_terracotta",
                  "red_terracotta", "brown_terracotta", "light_gray_terracotta", "soul_soil", "dirt",
                  "coarse_dirt", "grass_block", "mycelium", "stone", "diorite", "granite", "andesite",
                  "gravel", "sand", "red_sand", "tuff", "coal_ore", "iron_ore", "copper_ore",
                  "emerald_ore", "gold_ore"}
SEE_THROUGH = SOFT | {"barrier", "glass", "glass_pane", "iron_bars", "iron_chain", "light", "water",
                      "bubble_column", "lantern", "torch", "wall_torch"}


def name(b):
    return b.split("[")[0].split("{")[0]


def see_through(b):
    return b in SEE_THROUGH or b.endswith("_sign") or b.endswith("_carpet")


def survey():
    top = {}
    for x in range(-50, -19):
        for z in range(90, 113):
            for y in range(125, 50, -1):
                n = boxview.block(x, y, z)[0]
                if n not in SOFT and n != "barrier":
                    top[f"{x},{z}"] = [y, n]; break
    (HERE / "site.json").write_text(json.dumps(
        {"source": os.environ.get("BASIN_REGION_DIR", ""), "note": "surface top (y, block), x -50..-20, z 90..112",
         "top": top}, indent=0))
    print("site.json:", len(top), "columns")


sys.path.insert(0, str(HERE))
import generate as G                             # noqa: E402


def overlay():
    C, AIR, LATE = G.build()
    over = {k: name(v) for k, v in C.items()}
    for k in AIR: over[k] = "air"
    for k, v in LATE.items(): over[k] = name(v)
    return C, AIR, LATE, over


def world(over):
    def blk(x, y, z):
        k = (x, y, z)
        return over[k] if k in over else boxview.block(x, y, z)[0]
    return blk


# ---- 1. sight from the tank -------------------------------------------------------------
def see(blk, eye, target, skip):
    ex, ey, ez = eye; tx, ty, tz = target
    L = math.dist(eye, target); n = int(L / 0.05); last = None
    for i in range(1, n):
        t = i / n
        c = (math.floor(ex + (tx - ex) * t), math.floor(ey + (ty - ey) * t), math.floor(ez + (tz - ez) * t))
        if c == last or c in skip: continue
        last = c
        b = blk(*c)
        if not see_through(b): return c, b
    return None


def sight(blk, eyes):
    targets = []
    for (z, y), role in G.dial_cells().items():
        x = G.XP if role in ("hub", "needle") else G.XF
        targets.append(((x, y, z), role))
    bad = []
    for eye in eyes:
        for (x, y, z), role in targets:
            hit = see(blk, eye, (x + 0.001, y + 0.5, z + 0.5), {(x, y, z)})
            if hit: bad.append((eye, (x, y, z), role, hit))
    return targets, bad


# ---- 2. the walkway's view of Keel ---------------------------------------------------
def walkway(over):
    tops = {}
    def top(x, z):
        if (x, z) not in tops:
            tops[(x, z)] = next((y for y in range(125, 40, -1) if not see_through(boxview.block(x, y, z)[0])), 40)
        return tops[(x, z)]
    eyes = [(ex, 94.62, z + 0.5) for z in range(80, 150)
            if boxview.block(-20, 92, z)[0] == "stone_bricks" and boxview.block(-20, 93, z)[0] == "air"
            for ex in (-19.7, -18.5)]
    targets = [(x + 0.5, top(x, z) + 1.0, z + 0.5) for x in range(-176, -43, 3) for z in range(32, 208, 3)
               if top(x, z) <= 72 or x <= -60]
    new = {c for c, b in over.items() if not see_through(b) and see_through(boxview.block(*c)[0])}
    xs = [c[0] for c in new]; zs = [c[2] for c in new]
    bx0, bx1, bz0, bz1 = min(xs) - 1, max(xs) + 2, min(zs) - 1, max(zs) + 2
    NEAR = (-50, -12, 80, 146)
    def crosses(e, t):                       # does the ray's plan cross the build's box?
        (ex, _, ez), (tx, _, tz) = e, t
        lo, hi = 0.0, 1.0
        for a0, a1, b0, b1 in ((ex, tx, bx0, bx1), (ez, tz, bz0, bz1)):
            d = a1 - a0
            if abs(d) < 1e-9:
                if not b0 <= a0 <= b1: return False
                continue
            t0, t1 = sorted(((b0 - a0) / d, (b1 - a0) / d))
            lo, hi = max(lo, t0), min(hi, t1)
        return lo <= hi
    cand = clear = blocked = 0; examples = []
    for e in eyes:
        for t in targets:
            if not crosses(e, t): continue
            cand += 1
            ex, ey, ez = e; tx, ty, tz = t
            L = math.dist(e, t); n = int((L - 0.7) / 0.25)
            base_ok = True; hit = None
            for i in range(1, n + 1):
                f = i * 0.25 / L
                x, y, z = ex + (tx - ex) * f, ey + (ty - ey) * f, ez + (tz - ez) * f
                c = (math.floor(x), math.floor(y), math.floor(z))
                if NEAR[0] <= c[0] <= NEAR[1] and NEAR[2] <= c[2] <= NEAR[3]:
                    if not see_through(boxview.block(*c)[0]): base_ok = False; break
                elif y < top(c[0], c[2]) + 1: base_ok = False; break
                if hit is None and c in new: hit = c
            if base_ok:
                clear += 1
                if hit:
                    blocked += 1
                    if len(examples) < 6: examples.append((e, t, hit))
    return len(eyes), len(targets), cand, clear, blocked, examples


# ---- 3. climb ----------------------------------------------------------------------------
def kind(b):                                      # keeltraps.kind
    if b in ("air", "cave_air", "void_air"): return "pass"
    if b in ("water", "ladder", "vine", "scaffolding", "bubble_column", "kelp", "seagrass"): return "climb"
    if b.startswith("iron_door") or b == "iron_trapdoor": return "solid"
    if b.endswith("_fence") or b.endswith("_wall") or b == "iron_bars" or b.endswith("glass_pane"): return "tall"
    if b.endswith("_fence_gate") or b.endswith("_door") or b.endswith("_trapdoor"): return "pass"
    for suf in ("_carpet", "_sign", "_button", "_pressure_plate", "torch", "rail", "lantern", "chain", "short_grass",
                "tall_grass", "fern", "dead_bush", "wheat", "redstone_wire", "tripwire", "tripwire_hook", "lever",
                "end_rod", "candle", "cobweb", "repeater", "comparator", "flower", "poppy", "dandelion"):
        if b.endswith(suf) or b == suf: return "pass"
    return "solid"


BOX = (-85, -12, 55, 128, 70, 150)                # x0 x1 y0 y1 z0 z1
START = (-50, 65, 125)                            # Keel's floor, open ground


def walk(blk, starts):
    X0, X1, Y0, Y1, Z0, Z1 = BOX
    memo = {}
    def K(x, y, z):
        if not (X0 <= x <= X1 and Z0 <= z <= Z1) or y < Y0: return "solid"
        if y > Y1: return "pass"
        k = (x, y, z)
        if k not in memo: memo[k] = kind(blk(x, y, z))
        return memo[k]
    op = lambda x, y, z: K(x, y, z) in ("pass", "climb")
    def fall(x, y, z):
        while True:
            if K(x, y, z) == "climb" or K(x, y - 1, z) in ("solid", "tall"):
                if K(x, y - 1, z) == "tall": return (x, y, z) if op(x, y, z) else None
                return (x, y, z)
            y -= 1
            if y < Y0 or (not op(x, y, z) and K(x, y, z) != "tall"): return None
    def moves(n):
        x, y, z = n; out = []
        head2 = op(x, y + 2, z)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            if op(nx, y, nz) and op(nx, y + 1, nz):
                r = fall(nx, y, nz)
                if r: out.append(r)
            if head2 and K(nx, y, nz) == "solid" and op(nx, y + 1, nz) and op(nx, y + 2, nz):
                out.append((nx, y + 1, nz))
        if K(x, y, z) == "climb" and op(x, y + 1, z) and (K(x, y + 1, z) == "climb" or op(x, y + 2, z)):
            out.append((x, y + 1, z))
        if head2:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for gap in (1, 2, 3):
                    mids = [(x + dx * i, z + dz * i) for i in range(1, gap + 1)]
                    if not all(op(mx, yy, mz) for mx, mz in mids for yy in (y, y + 1, y + 2)): break
                    tx, tz = x + dx * (gap + 1), z + dz * (gap + 1)
                    for ty in (y, y - 1, y - 2):
                        if op(tx, ty, tz) and op(tx, ty + 1, tz) and K(tx, ty - 1, tz) == "solid":
                            out.append((tx, ty, tz)); break
        return out
    seen = set(s for s in starts if op(*s) and op(s[0], s[1] + 1, s[2])); q = deque(seen)
    while q:
        for m in moves(q.popleft()):
            if m not in seen and X0 <= m[0] <= X1 and Z0 <= m[2] <= Z1: seen.add(m); q.append(m)
    return seen


# ---- 6. elevation -------------------------------------------------------------------------
COL = {"polished_deepslate": (54, 54, 58), "white_concrete": (207, 213, 214), "waxed_copper_bulb": (230, 150, 90),
       "black_concrete": (8, 10, 15), "red_concrete": (142, 32, 32), "lime_concrete": (94, 168, 24),
       "waxed_weathered_copper": (108, 153, 110), "waxed_oxidized_copper": (82, 162, 132),
       "polished_andesite": (132, 135, 134), "packed_mud": (142, 106, 79), "calcite": (223, 224, 220),
       "cauldron": (60, 60, 60), "terracotta": (152, 94, 67)}
CH = {"polished_deepslate": "#", "white_concrete": ".", "waxed_copper_bulb": "O", "black_concrete": "X",
      "red_concrete": "R", "lime_concrete": "g", "waxed_weathered_copper": "p", "waxed_oxidized_copper": "s",
      "terracotta": "t"}


def front(over, x_max):
    f = {}
    for (x, y, z), b in over.items():
        if x > x_max or b == "air": continue
        if (z, y) not in f or x < f[(z, y)][0]: f[(z, y)] = (x, b)
    return {k: v[1] for k, v in f.items()}


def png(path, f, z0, z1, y0, y1, scale=14):
    W, H = (z1 - z0 + 1) * scale, (y1 - y0 + 1) * scale
    rows = []
    for py in range(H):
        y = y1 - py // scale; row = bytearray([0])
        for px in range(W):
            row += bytes(COL.get(f.get((z0 + px // scale, y)), (150, 190, 230)))
        rows.append(bytes(row))
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    pathlib.Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                                   + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))


def main():
    C, AIR, LATE, over = overlay()
    blk = world(over)
    ok = True
    cells = set(over)
    xs, ys, zs = zip(*cells)
    out = [c for c in cells if not (FORCE[0] <= c[0] <= FORCE[2] and FORCE[1] <= c[2] <= FORCE[3])]
    print(f"cells: {len(cells)}  box x {min(xs)}..{max(xs)} y {min(ys)}..{max(ys)} z {min(zs)}..{max(zs)}"
          f"  | outside the force-loaded box: {len(out)}")
    ok &= not out
    # 5. overwrite
    rep = {}
    for c in sorted(cells):
        was = boxview.block(*c)[0]
        if was not in TERRAIN: rep.setdefault(was, []).append(c)
    print("built blocks replaced anywhere:", {k: (len(v), v[:4]) for k, v in rep.items()} or "none")
    ok &= not rep
    # 4. halyard
    hx0, hy0, hz0, hx1, hy1, hz1 = HALYARD
    inh = sorted(c for c in cells if hx0 <= c[0] <= hx1 and hy0 <= c[1] <= hy1 and hz0 <= c[2] <= hz1)
    was = {}
    for c in inh: was.setdefault(boxview.block(*c)[0], []).append(c)
    terrace = [c for c in cells if c[0] > -29 or c[1] > 92]
    built = {k: v for k, v in was.items() if k not in TERRAIN}
    print(f"halyard region: {len(inh)} cells changed; what they were: "
          + ", ".join(f"{k} {len(v)}" for k, v in sorted(was.items(), key=lambda t: -len(t[1])))
          + f" | built blocks among them: {built or 'none'} | cells at the terrace (x > -29 or y > 92): {terrace or 'none'}")
    ok &= not built and not terrace
    # 1. sight
    targets, bad = sight(blk, EYES)
    dc = (G.XF, G.YC + 0.5, G.ZC + 0.5)
    off = math.degrees(math.atan2(math.hypot(EYE[1] - dc[1], EYE[2] - dc[2]), dc[0] - EYE[0]))
    print(f"sight: {len(targets)} dial cells x {len(EYES)} summit eyes; blocked rays: {len(bad)}; "
          f"distance {math.dist(EYE, dc):.1f}; view {off:.1f} deg off the dial's normal (-x)")
    for e in EYES: print(f"   from {e}: blocked {sum(1 for b in bad if b[0] == e)}")
    for b in bad[:6]: print("   blocked:", b)
    ok &= not bad
    for e in BACK_EYES:
        t, b = sight(blk, [e])
        print(f"   (info) from the summit's far side {e}: {len(t) - len(b)} of {len(t)} visible; needle and hub "
              f"blocked: {sum(1 for x in b if x[2] in ('needle', 'hub'))}")
    for eye in [(-55.5, 66.62, 120.5), (-60.5, 66.62, 112.5)]:
        t, b = sight(blk, [eye])
        print(f"   from Keel's floor at {eye}: {len(t) - len(b)} of {len(t)} dial cells visible; "
              f"needle and hub blocked: {sum(1 for x in b if x[2] in ('needle', 'hub'))}")
    # 2. walkway
    ne, nt, cand, clear, blocked, ex = walkway(over)
    print(f"walkway: {ne} eyes x {nt} Keel targets; {cand} sightlines pass over the build, {clear} of them clear "
          f"in the copy; newly blocked by the build: {blocked}")
    for e in ex: print("   blocked:", e)
    ok &= blocked == 0
    # 3. climb
    base = walk(lambda x, y, z: boxview.block(x, y, z)[0], [START])
    built_ = walk(blk, [START])
    new = sorted(built_ - base, key=lambda c: -c[1])
    high = [c for c in new if c[1] > 69]
    print(f"climb from Keel's floor: reachable {len(base)} -> {len(built_)}; new {len(new)} "
          f"(highest y {new[0][1] if new else '-'}); new above y 69: {high or 'none'}; "
          f"highest reachable before/after: {max(c[1] for c in base)}/{max(c[1] for c in built_)}")
    ok &= not high
    tx0, tx1, tz0, tz1 = G.TROUGH
    seeds = [(x, 69, z) for x in range(tx0, tx1 + 1) for z in range(tz0, tz1 + 1)]      # trough walls
    seeds += [(G.DROP_X, y, G.Z2) for y in range(66, 72)]                               # under and in the mouth
    seeds += [(x, y, z) for x in (-49, -48, -42, -41) for z in range(104, 113) for y in range(64, 73)]
    local = walk(blk, seeds)
    pipe_cells = {c for c, b in over.items() if b.startswith("waxed_") or b == "polished_deepslate"}
    on_pipe = sorted(c for c in local if (c[0], c[1] - 1, c[2]) in pipe_cells)
    print(f"climb from the trough, the mouth and the floor beside them: {len(local)} places; highest y "
          f"{max(c[1] for c in local)}; standing on the pipe or its collars: {on_pipe or 'none'}")
    ok &= not on_pipe and max(c[1] for c in local) <= 72
    # walking down is allowed: from the main's top above the hollow, a fall lands in Keel
    down = walk(blk, [(-36, G.PY + 2, G.Z2)])
    print("walk down: from the top of the main at x -36,", "Keel's floor is reached" if any(
        c[0] <= -43 and c[1] <= 70 for c in down) else "Keel's floor is NOT reached")
    # 6. elevation
    f = front(over, G.XB)
    print("\nelevation from the tank (z left to right; the viewer's left is low z):")
    print("      " + "".join(str(abs(z) % 10) for z in range(G.ZC - 8, G.ZC + 9)))
    for y in range(G.YC + 7, G.PY - 3, -1):
        print(f"{y:5d} " + "".join(CH.get(f.get((z, y)), " ") for z in range(G.ZC - 8, G.ZC + 9)))
    if len(sys.argv) > 1: png(sys.argv[1], front(over, -20), 96, 116, 64, 94); print("png:", sys.argv[1])
    print("\nALL CHECKS PASS" if ok else "\nCHECKS FAILED")


if __name__ == "__main__":
    survey() if sys.argv[1:2] == ["survey"] else main()
