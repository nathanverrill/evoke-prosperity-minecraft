import os, sys, pickle
sys.path.insert(0, os.path.expanduser("~/Documents/repos/evoke-prosperity-minecraft/tools/world-tools"))
from mca_nbt_dump import parse_mca
from collections import deque
RD = os.environ.get("BASIN_REGION_DIR", os.path.expanduser("~/mc-test/oasis/dimensions/minecraft/overworld/region"))
X0, X1, Z0, Z1 = -560, 300, -300, 560
H = {}
for rx in range(X0 >> 9, (X1 >> 9) + 1):
    for rz in range(Z0 >> 9, (Z1 >> 9) + 1):
        p = os.path.join(RD, f"r.{rx}.{rz}.mca")
        if not os.path.exists(p): continue
        for _, nbt in parse_mca(p):
            if isinstance(nbt, str): continue
            cx, cz = nbt["xPos"], nbt["zPos"]
            hm = nbt.get("Heightmaps", {}).get("MOTION_BLOCKING_NO_LEAVES")
            if not hm: continue
            vals = []
            for l in hm:
                l &= (1 << 64) - 1
                for k in range(7): vals.append(l & 511); l >>= 9
            for i in range(256): H[(cx * 16 + (i & 15), cz * 16 + (i >> 4))] = vals[i] - 64   # standing y
pickle.dump(H, open("basin_h.pkl", "wb"))
print("columns:", len(H))
