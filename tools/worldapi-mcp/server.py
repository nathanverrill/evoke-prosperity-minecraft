# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""MCP server for the evoke-worldapi mod: the world as tools, no RCON.

    WORLDAPI_URL=http://127.0.0.1:8765 WORLDAPI_KEY=... uv run tools/worldapi-mcp/server.py

Every request is signed with HMAC-SHA256 over "time\\nnonce\\nMETHOD\\npath\\nbody"
(see worldapi/), so the key never crosses the wire and a captured request
cannot be replayed. Also usable as a library: `from server import call`.
"""
import hashlib
import hmac
import json
import os
import secrets
import time
import urllib.error
import urllib.request

URL = os.environ.get("WORLDAPI_URL", "http://127.0.0.1:8765").rstrip("/")
KEY = os.environ.get("WORLDAPI_KEY", "")


def call(method: str, path: str, body: dict | None = None, timeout: float = 180) -> dict:
    """One signed request to the world API; returns the JSON reply."""
    if not KEY:
        return {"error": "WORLDAPI_KEY is not set for the MCP server"}
    data = b"" if body is None else json.dumps(body, separators=(",", ":")).encode()
    t, nonce = str(int(time.time())), secrets.token_hex(16)
    sig = hmac.new(KEY.encode(), f"{t}\n{nonce}\n{method}\n{path}\n".encode() + data, hashlib.sha256).hexdigest()
    req = urllib.request.Request(URL + path, data=data if method == "POST" else None, method=method,
                                 headers={"X-Worldapi-Time": t, "X-Worldapi-Nonce": nonce, "X-Worldapi-Signature": sig,
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read())
        except ValueError:
            return {"error": f"HTTP {e.code}"}
    except OSError as e:
        return {"error": f"cannot reach {URL}: {e}"}


def decode_blocks(reply: dict) -> dict:
    """Turn a /v1/blocks reply into {(x, y, z): state}."""
    (x0, y0, z0), (x1, y1, z1) = reply["from"], reply["to"]
    pal, cells, out, i = reply["palette"], reply["cells"], {}, 0
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                out[(x, y, z)] = pal[cells[i]]
                i += 1
    return out


if __name__ == "__main__":
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("minecraft-world")

    @mcp.tool()
    def world_status() -> dict:
        """Players online (name, dimension, position, game mode), dimensions, tick and version."""
        return call("GET", "/v1/status")

    @mcp.tool()
    def read_blocks(from_xyz: list[int], to_xyz: list[int], dim: str = "minecraft:overworld",
                    summary: bool = False) -> dict:
        """Read every block in a box (up to 262,144 cells; chunks load as needed).
        Returns a palette of block states and one palette index per cell, ordered y, then z, then x
        (x fastest). summary=True returns only a count per block state."""
        r = call("POST", "/v1/blocks", {"dim": dim, "from": from_xyz, "to": to_xyz})
        if summary and "palette" in r:
            counts = {}
            for i in r["cells"]:
                counts[r["palette"][i]] = counts.get(r["palette"][i], 0) + 1
            return {"from": r["from"], "to": r["to"], "counts": dict(sorted(counts.items(), key=lambda kv: -kv[1]))}
        return r

    @mcp.tool()
    def set_blocks(cells: list[list] | None = None, fills: list[dict] | None = None, label: str = "",
                   dim: str = "minecraft:overworld", dry_run: bool = False, updates: bool = False,
                   allow_block_entities: bool = False) -> dict:
        """Write blocks. cells: [[x, y, z, "block_state"], ...]; fills: [{"from": [x,y,z], "to": [x,y,z],
        "state": "block_state"}]. Fills apply first, then cells; a later write to a cell wins.
        Every change is journaled; the reply's journal id undoes it. Refuses (writing nothing) if any
        cell is outside build height or holds a block entity, unless allow_block_entities. updates=False
        (default) places without neighbour updates or drops, like a careful fill. dry_run counts only."""
        body = {"dim": dim, "label": label, "dry_run": dry_run, "updates": updates,
                "allow_block_entities": allow_block_entities}
        if cells:
            body["cells"] = cells
        if fills:
            body["fills"] = fills
        return call("POST", "/v1/set", body)

    @mcp.tool()
    def undo(journal: str) -> dict:
        """Put back every block a set_blocks call changed, from its journal id."""
        return call("POST", "/v1/undo", {"journal": journal})

    @mcp.tool()
    def list_journals() -> dict:
        """The 50 most recent write journals (id, time, label, count, whether undone)."""
        return call("GET", "/v1/journals")

    @mcp.tool()
    def place_structure(structure_id: str, pos: list[int], rotation: str = "none", mirror: str = "none",
                        dim: str = "minecraft:overworld") -> dict:
        """Place a saved structure template (namespace:path from a datapack) at pos.
        rotation: none | clockwise_90 | counterclockwise_90 | 180; mirror: none | left_right | front_back.
        Not journaled: read the box first if it may need undoing."""
        return call("POST", "/v1/place", {"id": structure_id, "pos": pos, "rotation": rotation,
                                          "mirror": mirror, "dim": dim})

    @mcp.tool()
    def run_command(command: str) -> dict:
        """Run one server command, if it starts with an allowed prefix (function, place template, list,
        save-all, tp, data get, forceload query, time query, gamerule, execute if, yawp by default).
        Returns the command's output lines."""
        return call("POST", "/v1/run", {"command": command})

    mcp.run()
