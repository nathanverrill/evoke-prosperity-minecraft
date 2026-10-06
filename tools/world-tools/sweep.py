"""Inventory a world for legacy and out-of-place content, in one pass.

Collects, with coordinates: every rail (with its shape), command block
(with its command), technical/invisible block (barrier, light,
structure blocks, redstone blocks, glazed-terracotta markers), sign
text, and entity. Writes JSON for analysis; prints a summary.

Run against a flushed copy (`save-all flush` first) -- a live server's
region files can be mid-write.

Usage:
    python3 sweep.py <world_dir> <out.json>
"""
import sys, os, json, math
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mca_nbt_dump import parse_mca

RAILS = {"rail", "powered_rail", "detector_rail", "activator_rail"}
CMD = {"command_block", "repeating_command_block", "chain_command_block"}
TECH = {"barrier", "light", "structure_block", "structure_void", "jigsaw",
        "redstone_block", "moving_piston", "spawner", "end_portal_frame",
        "end_gateway", "end_portal", "nether_portal", "bedrock"}
WANT = RAILS | CMD | TECH


def unpack(bs):
    pal = bs["palette"]
    if len(pal) == 1:
        return pal, None
    data = bs.get("data")
    if data is None:
        return pal, None
    bits = max(4, (len(pal) - 1).bit_length())
    per, mask = 64 // bits, (1 << bits) - 1
    idx = []
    for long in data:
        long &= (1 << 64) - 1
        for _ in range(per):
            if len(idx) >= 4096:
                break
            idx.append(long & mask)
            long >>= bits
    return pal, idx


def short(name):
    return name.removeprefix("minecraft:")


def sign_text(be):
    out = []
    for side in ("front_text", "back_text"):
        t = be.get(side)
        if not t:
            continue
        lines = []
        for m in t.get("messages", []):
            if isinstance(m, dict):
                lines.append(m.get("text", ""))
            else:
                s = str(m)
                try:
                    j = json.loads(s)
                    s = j.get("text", s) if isinstance(j, dict) else str(j)
                except Exception:
                    pass
                lines.append(s.strip('"'))
        if any(l.strip() for l in lines):
            out.append(" / ".join(l for l in lines if l.strip()))
    return out


def main():
    world, out = sys.argv[1], sys.argv[2]
    dim = os.path.join(world, "dimensions", "minecraft", "overworld")
    rdir = os.path.join(dim, "region")
    edir = os.path.join(dim, "entities")
    res = {"blocks": [], "commands": [], "signs": [], "entities": [],
           "regions": sorted(os.listdir(rdir))}
    for fn in res["regions"]:
        if not fn.endswith(".mca"):
            continue
        for _ci, nbt in parse_mca(os.path.join(rdir, fn)):
            if isinstance(nbt, str):
                continue
            cx, cz = nbt.get("xPos"), nbt.get("zPos")
            for sec in nbt.get("sections", []):
                bs = sec.get("block_states")
                if not bs:
                    continue
                pal = bs["palette"]
                if not any(short(p["Name"]) in WANT
                           or "glazed_terracotta" in p["Name"] for p in pal):
                    continue
                pal, idx = unpack(bs)
                sy = sec["Y"]
                for i in range(4096):
                    p = pal[0] if idx is None else pal[idx[i]]
                    n = short(p["Name"])
                    if n in WANT or "glazed_terracotta" in n:
                        x = cx * 16 + (i & 15)
                        z = cz * 16 + ((i >> 4) & 15)
                        y = sy * 16 + (i >> 8)
                        res["blocks"].append([n, x, y, z, p.get("Properties", {})])
            for be in nbt.get("block_entities", []):
                bid = short(be.get("id", ""))
                pos = [be.get("x"), be.get("y"), be.get("z")]
                if bid in CMD or bid == "command_block":
                    res["commands"].append(pos + [be.get("Command", ""),
                                                  be.get("auto", 0)])
                elif "sign" in bid:
                    t = sign_text(be)
                    if t:
                        res["signs"].append(pos + [t])
    if os.path.isdir(edir):
        for fn in sorted(os.listdir(edir)):
            if not fn.endswith(".mca"):
                continue
            for _ci, nbt in parse_mca(os.path.join(edir, fn)):
                if isinstance(nbt, str):
                    continue
                for e in nbt.get("Entities", []):
                    pos = [math.floor(v) for v in e.get("Pos", [0, 0, 0])]
                    name = e.get("CustomName", "")
                    if isinstance(name, dict):
                        name = name.get("text", "")
                    res["entities"].append([short(e.get("id", "")), *pos,
                                            str(name), e.get("Tags", [])])
    json.dump(res, open(out, "w"))
    c = Counter(b[0] for b in res["blocks"])
    print("blocks:", dict(c.most_common()))
    print("command blocks with block entities:", len(res["commands"]),
          "non-empty:", sum(1 for c in res["commands"] if c[3]))
    print("signs with text:", len(res["signs"]))
    print("entities:", dict(Counter(e[0] for e in res["entities"]).most_common()))


if __name__ == "__main__":
    main()
