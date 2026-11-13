"""End-to-end check of a running evoke-worldapi, against a THROWAWAY world.

    WORLDAPI_URL=http://127.0.0.1:8765 WORLDAPI_KEY=... python3 tools/worldapi-mcp/selftest.py

It writes and undoes blocks in a 9x9 box high in the sky at (0, 300, 0) of
the overworld, places a chest and a vanilla structure there, and puts all of
it back. Never point it at the live world.
"""
import hashlib, hmac, json, os, secrets, sys, time, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(__file__))
from server import URL, KEY, call, decode_blocks  # noqa: E402

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail and not cond else ""))


def raw(method, path, headers, body=b""):
    req = urllib.request.Request(URL + path, data=body or None, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


Y = 300
A, B = [0, Y, 0], [8, Y + 8, 8]

s = call("GET", "/v1/status")
check("status", "version" in s, s)

# security
check("unsigned request refused", raw("GET", "/v1/status", {}) == 401)
def signed(key, t, nonce):
    sig = hmac.new(key, f"{t}\n{nonce}\nGET\n/v1/status\n".encode(), hashlib.sha256).hexdigest()
    return {"X-Worldapi-Time": t, "X-Worldapi-Nonce": nonce, "X-Worldapi-Signature": sig}


now_s = str(int(time.time()))
check("wrong key refused", raw("GET", "/v1/status", signed(b"wrong-key-wrong-key-wrong-key-wrong", now_s, secrets.token_hex(16))) == 401)
check("stale request refused", raw("GET", "/v1/status", signed(KEY.encode(), str(int(time.time()) - 600), secrets.token_hex(16))) == 401)
check("missing nonce refused", raw("GET", "/v1/status", {k: v for k, v in signed(KEY.encode(), now_s, secrets.token_hex(16)).items() if k != "X-Worldapi-Nonce"}) == 401)
h = signed(KEY.encode(), now_s, secrets.token_hex(16))
check("signed request accepted", raw("GET", "/v1/status", h) == 200)
check("replayed request refused", raw("GET", "/v1/status", h) == 401)

# read, write, undo
before = decode_blocks(call("POST", "/v1/blocks", {"from": A, "to": B}))
check("read 9x9x9", len(before) == 729)
d = call("POST", "/v1/set", {"fills": [{"from": A, "to": [8, Y, 8], "state": "stone_bricks"}], "dry_run": True})
check("dry run counts, writes nothing", d.get("changed") == 81 and "journal" not in d, d)
w = call("POST", "/v1/set", {"label": "selftest",
                             "fills": [{"from": A, "to": [8, Y, 8], "state": "stone_bricks"}],
                             "cells": [[4, Y + 1, 4, "oak_stairs[facing=east,half=bottom]"], [4, Y, 4, "glass"]]})
check("set fill + cells", w.get("changed") == 82 and "journal" in w, w)
now = decode_blocks(call("POST", "/v1/blocks", {"from": A, "to": B}))
check("read back the floor", now[(0, Y, 0)] == "minecraft:stone_bricks" and now[(4, Y, 4)] == "minecraft:glass")
check("read back a stair's state", now[(4, Y + 1, 4)].startswith("minecraft:oak_stairs[facing=east,half=bottom"), now[(4, Y + 1, 4)])
check("bad state refused", "error" in call("POST", "/v1/set", {"cells": [[0, Y, 0, "not_a_block"]]}))
check("outside build height refused", "error" in call("POST", "/v1/set", {"cells": [[0, 400, 0, "stone"]]}))
j = call("GET", "/v1/journals")
check("journal listed", any(x["id"] == w["journal"] for x in j.get("journals", [])))
u = call("POST", "/v1/undo", {"journal": w["journal"]})
check("undo", u.get("changed") == 82, u)
check("undo twice refused", "error" in call("POST", "/v1/undo", {"journal": w["journal"]}))
check("box back as it was", decode_blocks(call("POST", "/v1/blocks", {"from": A, "to": B})) == before)

# block entities are protected
c = call("POST", "/v1/set", {"cells": [[2, Y, 2, "chest[facing=north]"]], "label": "selftest chest"})
r = call("POST", "/v1/set", {"cells": [[2, Y, 2, "air"]]})
check("overwriting a chest refused", "refused" in r, r)
r = call("POST", "/v1/set", {"cells": [[2, Y, 2, "air"]], "allow_block_entities": True, "label": "selftest chest gone"})
check("…allowed when asked", r.get("changed") == 1, r)

# commands
r = call("POST", "/v1/run", {"command": "list"})
check("allowed command runs with output", r.get("output"), r)
check("disallowed command refused", "error" in call("POST", "/v1/run", {"command": "op someone"}))
check("prefix trick refused", "error" in call("POST", "/v1/run", {"command": "deop x"}))

# structure: journaled, undoable
p = call("POST", "/v1/place", {"id": "minecraft:village/plains/houses/plains_small_house_1", "pos": [0, Y, 0]})
check("place structure", p.get("changed", 0) > 0 and "journal" in p, p)
lo, hi = p.get("from", A), p.get("to", B)
pre = decode_blocks(call("POST", "/v1/blocks", {"from": lo, "to": hi}))
check("structure wrote blocks", any(v != "minecraft:air" for v in pre.values()))
u = call("POST", "/v1/undo", {"journal": p["journal"]})
check("undo the structure", u.get("changed") == p["changed"], u)
check("footprint back to air", all(v == "minecraft:air" for v in decode_blocks(call("POST", "/v1/blocks", {"from": lo, "to": hi})).values()))

# a command that needs its chunks loaded
far = 4000
r = call("POST", "/v1/run", {"command": f"execute if block {far} {Y} {far} air", "load": {"from": [far, 0, far], "to": [far, 0, far]}})
check("run with load reaches an unloaded chunk", any("passed" in line for line in r.get("output", [])), r)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
