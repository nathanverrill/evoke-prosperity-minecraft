"""Find every floating block group: blocks above y 40 that touch nothing
connected to the ground (corner contact counts as touching). Reads a COPY of
the overworld region folder, one region at a time with a 16-block margin.
Needs numpy and scipy (a venv), unlike the stdlib-only tools.

Usage: python3 floatscan.py <region dir> <out.json>  (a list of groups, each a
list of [x, y, z, block]); fill_floating.py turns it into a build.
"""
import sys, os, json, numpy as np
from scipy import ndimage
sys.path.insert(0, "/Users/nathanverrill/evoke-prosperity-minecraft/tools/world-tools")
from render_pixelmap import read_chunk
REG = sys.argv[1]; Y0, Y1 = 40, 320; M = 16
NOT = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:light", "minecraft:structure_void"}
_files = {}
def chunk_sections(cx, cz):
    rx, rz = cx >> 5, cz >> 5
    p = os.path.join(REG, f"r.{rx}.{rz}.mca")
    if p not in _files: _files[p] = open(p, "rb").read() if os.path.exists(p) else None
    d = _files[p]
    if not d: return None
    nbt = read_chunk(d, (cx & 31) + (cz & 31) * 32)
    return nbt.get("sections", []) if nbt else None
def unpack(bs):
    pal = bs["palette"]
    if len(pal) == 1 or bs.get("data") is None: return pal, None
    bits = max(4, (len(pal) - 1).bit_length()); per = 64 // bits
    data = np.array([v & 0xFFFFFFFFFFFFFFFF for v in bs["data"]], dtype=np.uint64)
    sh = (np.arange(per, dtype=np.uint64) * np.uint64(bits))
    idx = ((data[:, None] >> sh[None, :]) & np.uint64((1 << bits) - 1)).reshape(-1)[:4096].astype(np.int32)
    return pal, idx
def tile(rx, rz):
    X0, Z0 = rx * 512 - M, rz * 512 - M; W = 512 + 2 * M
    occ = np.zeros((Y1 - Y0, W, W), dtype=bool); names = {}
    for cx in range((X0 >> 4), ((X0 + W) >> 4)):
        for cz in range((Z0 >> 4), ((Z0 + W) >> 4)):
            secs = chunk_sections(cx, cz)
            if not secs: continue
            for s in secs:
                sy = s["Y"] * 16
                if sy + 16 <= Y0 or sy >= Y1: continue
                bs = s.get("block_states")
                if not bs: continue
                pal, idx = unpack(bs)
                solidpal = np.array([p["Name"] not in NOT for p in pal])
                if idx is None:
                    if not solidpal[0]: continue
                    a = np.ones(4096, bool)
                else: a = solidpal[idx]
                a = a.reshape(16, 16, 16)  # y, z, x
                ox, oz = cx * 16 - X0, cz * 16 - Z0
                for yy in range(16):
                    y = sy + yy
                    if Y0 <= y < Y1: occ[y - Y0, oz:oz + 16, ox:ox + 16] = a[yy]
                names[(cx, cz, s["Y"])] = (pal, idx)
    lab, n = ndimage.label(occ, structure=np.ones((3, 3, 3), bool))
    g = set(np.unique(lab[0])) | set(np.unique(lab[:, 0, :])) | set(np.unique(lab[:, -1, :])) | set(np.unique(lab[:, :, 0])) | set(np.unique(lab[:, :, -1]))
    out = []
    objs = ndimage.find_objects(lab)
    for i, sl in enumerate(objs, 1):
        if i in g or sl is None: continue
        ys, zs, xs = np.nonzero(lab[sl] == i)
        ys = ys + sl[0].start + Y0; zs = zs + sl[1].start + Z0; xs = xs + sl[2].start + X0
        if not (rx * 512 <= xs.min() < rx * 512 + 512 and rz * 512 <= zs.min() < rz * 512 + 512): continue
        blocks = []
        for x, y, z in zip(xs.tolist(), ys.tolist(), zs.tolist()):
            pal, idx = names[(x >> 4, z >> 4, y >> 4)]
            k = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
            blocks.append([x, y, z, pal[0 if idx is None else idx[k]]["Name"].removeprefix("minecraft:")])
        out.append(blocks)
    return out
res = []
for f in sorted(os.listdir(REG)):
    _, rx, rz, _ = f.split("."); rx, rz = int(rx), int(rz)
    r = tile(rx, rz); res += r; _files.clear()
    print(f, len(r), "floating groups", flush=True)
json.dump(res, open(sys.argv[2], "w"))
