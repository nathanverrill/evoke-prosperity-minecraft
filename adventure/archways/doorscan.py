import sys, os, glob, json, collections
sys.path.insert(0, 'tools/world-tools')
from render_pixelmap import read_chunk
from sweep import unpack
W = sys.argv[1]; out = []
for p in sorted(glob.glob(os.path.join(W, 'r.*.mca'))):
    rx, rz = map(int, os.path.basename(p).split('.')[1:3]); data = open(p, 'rb').read()
    for i in range(1024):
        try: nbt = read_chunk(data, i)
        except Exception: continue
        if not nbt: continue
        cx, cz = rx*32 + i % 32, rz*32 + i // 32
        for s in nbt.get('sections', []):
            bs = s.get('block_states')
            if not bs: continue
            pal = bs.get('palette', [])
            hit = [k for k, e in enumerate(pal) if e['Name'].endswith('_door') or e['Name'].endswith('_trapdoor')]
            if not hit: continue
            pal2, idx = unpack(bs)
            for j in range(4096):
                k = 0 if idx is None else idx[j]
                if k in hit:
                    e = pal2[k]; pr = e.get('Properties', {})
                    if pr.get('half') == 'upper': continue
                    x, y, z = cx*16 + (j & 15), s['Y']*16 + (j >> 8), cz*16 + ((j >> 4) & 15)
                    out.append([x, y, z, e['Name'].removeprefix('minecraft:'), pr])
json.dump(out, open(sys.argv[2], 'w'))
c = collections.Counter(n for *_, n, _ in out); print(len(out), c.most_common())
