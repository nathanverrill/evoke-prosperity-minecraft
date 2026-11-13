"""HALYARD WATER BOARD GAUGE: an inline gauge on Keel's dry supply main (cavern:gauge/build_0).

What it is: the Water Board's main to Keel comes out of the bank under the
Keel-side terrace and runs level along the hillside. It crosses the basin
rim, bedded into the lip, and drops down the rim face to an open mouth over
a stone trough on Keel's floor. Where it leaves the bank it carries the
official gauge: a 9-wide dial standing on the pipe, facing Keel and the
Fuel Works tank. The dial has a lit copper ring, a white face, black ticks,
a red low band and a green band over the upper part of the scale. A red
needle with a black hub points up into the green at 62%, the figure the
Water Board reports for Keel (2026-11-13; the Measure reads 18% delivered at
the mouth, story:measure_read). The pipe is dry. Its underside is
green where water once ran and its mouth is green with old seepage. The
trough holds dried mud, a white crust and an empty cauldron. The gauge says
Keel is fine; the pipe says otherwise.

How it is read: from the top of the Keel Fuel Works tank (eye about
-165.5, 109.6, 106.5), 136 blocks off, through Adrian's Spyglass. The hub
and needle stand one block proud of the face. From the summit's far side
the dome's own top hides the dial's lower rows; step to the near side. From Keel's floor, a walk back
from the trough (about x -55, z 120) shows the needle over the rim.

Why it sits here: nothing may rise into the view from Halyard's terrace
walkway (x -20..-18, eye y 94.6) down over Keel, and nothing of Halyard
changes. The dial sits in the hollow below the terrace, under every
walkway sightline to Keel and above the rim lip that limits the tank's
view (y 81..82, the rim lip and the dome). check.py proves both and lists every cell changed inside
Halyard's region (natural hillside only). There is no board and no KEEL
lettering: neither fits under the sightline. The bank behind the dial is
filled with terracotta up to the dial's top, so no pocket is left.

Mods: none. Vanilla blocks only (26.2, Java and Bedrock via Geyser): no
command blocks, no entities. Copper is waxed; the bulbs are set lit and
nothing powers them.

Keeps clear of: Halyard's deck, rail, terrace and buildings (nothing at
x > -29; the shelf is untouched); the pipe kiosk (-27..-21, 91, 111..118)
and the buried swim pipe; the ruined well on Keel's floor (x -55..-48,
z 99..110) and the dammed stream (z <= 94).

The basin stays closed: walking down the pipe into Keel works, walking up
does not. Inside the basin the pipe is a vertical leg with no ledge; its
first top surfaces are at the elbow (stand 79), ten above the trough walls
(stand 69). check.py's walk-and-jump search from Keel's floor, including
from the trough and the mouth, finds nothing new above y 69.

Deploy (only with the user's go; never on the live world without a backup):
1. Back up region r.-1.0.mca (oasis-backup-YYYYMMDD-gauge/, compare with cmp).
2. forceload query (29 standing chunks), then: forceload add -48 96 -17 127
3. function cavern:gauge/build_0
4. forceload remove -48 96 -17 127 (exactly that box; 29 stay)
5. Protection, over RCON:
    yawp dim minecraft:overworld create local gauge Cuboid -48 65 104 -29 92 112
    yawp local minecraft:overworld gauge add flag break-blocks
    yawp local minecraft:overworld gauge add flag place-blocks
    yawp local minecraft:overworld gauge add flag explosions-blocks
    yawp local minecraft:overworld gauge add flag place-fluids
    yawp local minecraft:overworld gauge add flag ignite-explosives
6. Record it: builds/sandbox/NOTES.md (the build, backup, protection) and
   docs/WORLD.md (the gauge and the dry main under the Keel-side terrace).
Site: adventure/gauge/site.json (surface tops, from `check.py survey` on a copy).
"""
import json, math, pathlib, random

SEED = 7070
ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/gauge/build_0.mcfunction"

# --- the dial ----------------------------------------------------------------------
XP, XF, XB = -32, -31, -30                 # proud parts, face, case back
ZC, YC = 108, 86                           # dial centre (u = z - ZC, v = y - YC)
R_DISC = 4.5                               # 9 across: all the room between the tank's view and the walkway's
LOW_BAND = (190, 225)                      # red, the empty end; kept below the needle's line
HIGH_BAND = (-45, 76)                      # green, "adequate": 55% of the scale and up
TICKS = (225, 135, 90, -45)                # 0, 33, 50 and 100%; none on the needle's line
BAND_R = (2.5, 3.7)
TICK_R = (1.9, 3.7)
READING = 0.62                             # the reported figure; the scale runs 225 deg (0%) clockwise to -45 deg (100%)
_A = math.radians(225 - READING * 270)
NEEDLE = [(round(r * math.cos(_A)), round(r * math.sin(_A))) for r in (1, 2, 3)]   # (1,1) (1,2) (2,3): up and to the viewer's right
HUB_R = 0.5                                # one black block
BACKFILL_X = (-29, -29)                    # bank behind the case, filled to the dial's top

# --- the main ----------------------------------------------------------------------
PY = 80                                    # centre height of the level main (top 81, just under the dial)
SLEEVE_X = -30                             # the sleeve in the bank; the pipe shows from x -31
Z2 = 108                                   # the main runs along z 108, under the dial's centre
DROP_X = -44                               # the vertical leg down the rim face
MOUTH_Y = 71
COLLARS = [(-35, Z2), (-40, Z2)]           # flanges; a post under each where it floats
PATINA = 0.15
TROUGH = (-47, -43, 106, 110)
CRUST_CELLS = 3

PAL = {
    "board": "polished_deepslate",
    "face": "white_concrete",
    "bezel": "waxed_copper_bulb[lit=true]",
    "tick": "black_concrete",
    "hub": "black_concrete",
    "needle": "red_concrete",
    "low": "red_concrete",
    "high": "lime_concrete",
    "bank": "terracotta",
    "pipe": "waxed_weathered_copper",
    "stain": "waxed_oxidized_copper",
    "collar": "polished_deepslate",
    "post": "polished_deepslate",
    "trough": "polished_andesite",
    "mud": "packed_mud",
    "crust": "calcite",
}


def site():
    s = json.loads((HERE / "site.json").read_text())
    return {tuple(map(int, k.split(","))): v for k, v in s["top"].items()}


def dial_role(u, v):
    d = math.hypot(u, v)
    if d > R_DISC: return None
    if any(math.hypot(u + a, v + b) > R_DISC for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        return "bezel"
    if d <= HUB_R: return "hub"
    if (u, v) in NEEDLE: return "needle"
    th = math.degrees(math.atan2(v, u))
    if TICK_R[0] <= d <= TICK_R[1]:
        for t in TICKS:
            if abs(math.radians((th - t + 180) % 360 - 180)) * d <= 0.55: return "tick"
    if BAND_R[0] <= d <= BAND_R[1]:
        t2 = th if th > -90 else th + 360
        if LOW_BAND[0] <= t2 <= LOW_BAND[1]: return "low"
        if HIGH_BAND[0] <= th <= HIGH_BAND[1]: return "high"
    return "face"


def dial_cells():
    return {(z, y): r for z in range(ZC - 6, ZC + 7) for y in range(YC - 6, YC + 7)
            if (r := dial_role(z - ZC, y - YC))}


def build():
    rnd = random.Random(SEED)
    top = site()
    C, AIR, LATE = {}, set(), {}
    def put(x, y, z, b): C[(x, y, z)] = b

    # ---- the dial on the pipe, its case and the bank behind -----------------------
    D = dial_cells()
    dtop = {}
    for (z, y), role in D.items():
        put(XF, y, z, PAL[role])
        put(XB, y, z, PAL["board"])
        if role in ("hub", "needle"): put(XP, y, z, PAL[role])
        else: AIR.add((XP, y, z))            # clears an earlier needle (it read full before 2026-11-13)
        dtop[z] = max(dtop.get(z, 0), y)
    for z, t in dtop.items():
        for x in range(BACKFILL_X[0], BACKFILL_X[1] + 1):
            for y in range(top[(x, z)][0] + 1, t + 1): put(x, y, z, PAL["bank"])

    # ---- the level main: out of the bank, under the dial, over the lip ---------------
    ph = rnd.uniform(0, 6.28)
    def ring_x(x, z, yc, b=None):             # section of a pipe running along x
        for y in (yc - 1, yc, yc + 1): put(x, y, z, b or PAL["pipe"])
        for zz in (z - 1, z + 1): put(x, yc, zz, b or PAL["pipe"])
        n = math.sin(x * 0.61 + ph) * 0.6 + math.sin(x * 0.23 + 2 * ph) * 0.5
        if b is None and n > PATINA: put(x, yc - 1, z, PAL["stain"])
    for x in range(SLEEVE_X - 1, DROP_X + 1, -1): ring_x(x, Z2, PY)
    ring_x(DROP_X + 1, Z2, PY - 1)            # one step down into the elbow, under the sightline
    ring_x(SLEEVE_X, Z2, PY, PAL["collar"])   # sleeve where it leaves the bank
    for y in (PY - 1, PY + 1):
        for z in (Z2 - 1, Z2 + 1): put(SLEEVE_X, y, z, PAL["collar"])
    for x, z in COLLARS:
        for y in (PY - 1, PY, PY + 1):
            for zz in (z - 1, z, z + 1): put(x, y, zz, PAL["collar"])
        for y in range(top[(x, z)][0] + 1, PY - 1): put(x, y, z, PAL["post"])

    # ---- down the rim face to the mouth ----------------------------------------------
    for y in range(MOUTH_Y, PY - 1):
        for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            b = PAL["collar"] if y == MOUTH_Y else PAL["stain"] if y <= MOUTH_Y + 3 else PAL["pipe"]
            put(DROP_X + dx, y, Z2 + dz, b)
        AIR.add((DROP_X, y, Z2))                                     # the empty bore
    put(DROP_X, PY - 1, Z2, PAL["pipe"])                             # elbow cap

    # ---- the trough on Keel's floor -------------------------------------------------
    tx0, tx1, tz0, tz1 = TROUGH
    inner = [(x, z) for x in range(tx0 + 1, tx1) for z in range(tz0 + 1, tz1)]
    for x in range(tx0, tx1 + 1):
        for z in range(tz0, tz1 + 1):
            g = top[(x, z)][0]
            if (x, z) in inner: put(x, g, z, PAL["mud"])
            else:
                for y in range(g + 1, 69): put(x, y, z, PAL["trough"])
    for x, z in rnd.sample([c for c in inner if c != (DROP_X, Z2)], CRUST_CELLS):
        put(x, top[(x, z)][0], z, PAL["crust"])
    LATE[(DROP_X, top[(DROP_X, Z2)][0] + 1, Z2)] = "cauldron"
    for x, z in ((-48, 107), (-48, 108), (-48, 109)):
        put(x, top[(x, z)][0], z, PAL["mud"])
    put(-48, top[(-48, 111)][0], 111, "coarse_dirt")
    LATE[(-48, top[(-48, 111)][0] + 1, 111)] = "dead_bush"

    # ---- names (signs only name things) ---------------------------------------------
    LATE[(-34, PY, Z2 - 2)] = ('dark_oak_wall_sign[facing=north]'
                               '{front_text:{messages:["","HALYARD","WATER BOARD",""]}}')
    LATE[(-47, 69, 108)] = 'dark_oak_sign[rotation=4]{front_text:{messages:["","KEEL","SUPPLY",""]}}'
    return C, AIR, LATE


def boxes(cells):
    """Greedy boxes of identical blocks: extend along z, then x, then y."""
    left = dict(cells); out = []
    for key in sorted(cells, key=lambda k: (k[1], k[0], k[2])):
        if key not in left: continue
        b = left[key]; x, y, z = key
        z1 = z
        while left.get((x, y, z1 + 1)) == b: z1 += 1
        x1 = x
        while all(left.get((x1 + 1, y, zz)) == b for zz in range(z, z1 + 1)): x1 += 1
        y1 = y
        while all(left.get((xx, y1 + 1, zz)) == b for xx in range(x, x1 + 1) for zz in range(z, z1 + 1)): y1 += 1
        for xx in range(x, x1 + 1):
            for yy in range(y, y1 + 1):
                for zz in range(z, z1 + 1): del left[(xx, yy, zz)]
        out.append((x, y, z, x1, y1, z1, b))
    return out


def commands(C, AIR, LATE):
    cmd = []
    for x0, y0, z0, x1, y1, z1, b in boxes(C):
        cmd.append(f"setblock {x0} {y0} {z0} minecraft:{b}" if (x0, y0, z0) == (x1, y1, z1)
                   else f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:{b}")
    for x0, y0, z0, x1, y1, z1, _ in boxes({c: "air" for c in AIR}):
        cmd.append(f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:air")
    for (x, y, z), b in sorted(LATE.items(), key=lambda t: t[0][1]):
        cmd.append(f"setblock {x} {y} {z} minecraft:{b}")
    cmd.append("kill @e[type=minecraft:item,x=-50,y=64,z=102,dx=24,dy=30,dz=12]")
    return cmd


HEADER = """# cavern:gauge/build_0 (adventure/gauge/generate.py): the Halyard Water Board's inline gauge and Keel's dry supply main, under the Keel-side terrace.
# 1. Back up region r.-1.0.mca first (oasis-backup-YYYYMMDD-gauge/, compare with cmp).
# 2. forceload query (29 standing chunks), then: forceload add -48 96 -17 127
# 3. function cavern:gauge/build_0, then: forceload remove -48 96 -17 127 (exactly that box; the 29 standing chunks stay)
# 4. yawp region gauge: Cuboid -48 65 104 -29 92 112 (break-blocks, place-blocks, explosions-blocks, place-fluids, ignite-explosives)
# 5. Write the entries in builds/sandbox/NOTES.md and docs/WORLD.md."""

if __name__ == "__main__":
    C, AIR, LATE = build()
    cmd = commands(C, AIR, LATE)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(HEADER + "\n" + "\n".join(cmd) + "\n")
    print(f"gauge/build_0: {len(cmd)} commands, {len(C)} cells, {len(AIR)} carved, {len(LATE)} attachments")
    print("dial centre:", (XF, YC, ZC), "| needle tip:", (XP, YC + NEEDLE[-1][1], ZC + NEEDLE[-1][0]),
          "| mouth:", (DROP_X, MOUTH_Y, Z2))
