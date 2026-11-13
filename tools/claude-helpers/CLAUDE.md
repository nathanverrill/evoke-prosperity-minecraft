# Claude helpers: the scripts behind the Basin sandbox builds

Working scripts from the session that built the sandbox (2026-10-05 ..
10-08): reading the world save, checking where players can walk and get
stuck, rendering the Keel map, and running command lists over RCON. They
are tools, not product: nothing here is loaded by the server. The build
generators themselves live in `adventure/`; their survey and check
scripts are committed beside them (`adventure/keel_loot/`,
`adventure/basin/`, `adventure/mines_way/`, `adventure/works/`,
`adventure/ramp/`). This folder keeps the rest, the iterations included.

## Setup

- Python 3, standard library only. The scripts import each other by
  file name, so run them from `scripts/` (or copy them together).
- The world they read: a COPY of the sandbox world, never the live one.
  Get the newest `oasis-sandbox-*` release from `evoke-minecraft-worlds`
  (verify the sha256), extract it, and point at its region folder:
  `export BASIN_REGION_DIR=~/mc-test/oasis/dimensions/minecraft/overworld/region`
  (that path is also the default). Save the server first
  (`save-all flush`) when reading a running test world.
- `boxview.py` reads blocks through `tools/world-tools/` (its
  `render_pixelmap.read_chunk` and `sweep.unpack`), found relative to
  `~/Documents/repos/evoke-prosperity-minecraft`.
- Scripts write their caches (`*.pkl`, `*.json`) to the working folder.

## The ones to reach for

| Script | What it does |
|---|---|
| `runcmds.py` | Run a file of commands over RCON: `python3 runcmds.py HOST PORT PASSWORD cmds.txt` (`@file` reads the password from a file on the host, e.g. `@/path/to/rcon-password`). A line `SLEEP` waits 10 s (chunks loading). Prints the replies of the commands whose prefixes it lists near the bottom; edit that tuple to see more. |
| `boxview.py` | `block(x, y, z)` -> (name, properties) from the region files; `side()` / `top()` print ASCII slices. Everything else builds on it. |
| `keeltraps.py` | The movement model: block kinds (solid / pass / climb / tall), walking, stepping, jumping, climbing, swimming, falling (24+ blocks counts as death, i.e. a way out). Other checks `exec` its first half to reuse it. |
| `basincheck_poi2.py` | From spawn: can anyone leave Keel's basin on foot (rim check), are the town's landmarks reachable, can anyone get stuck in the quarry. Uses `rimplan.pkl` from `rim.py`. |
| `basintrap.py` | Every cell a player can reach from spawn but never leave, inside the protected basin. The Keel-wide trap check. |
| `undernet.py` / `undernet2.py` | Underground reachability from the Site 6 station and the Hall to the Salt Works, Freetown and the pump room. |
| `rampcheck.py` | Spawn -> lift house -> ramp -> the Hall floor, and back. The walk check for the way down. |
| `climbcheck.py`, `hpk2.py`..`hpk4.py` | The Fuel Works climb and the Halyard tower route, with running jumps over 1-3 block gaps. |
| `place_search3.py` | Fewest jump-blocks to place so a route reaches a goal (how the Halyard tower's outside run was found). |
| `basin.py`, `rim.py` | Surface heights over a wide area; the basin floor flood and the rim raise plan. |
| `strays.py` | Floating or unsupported signs, doors, torches, ladders, lone blocks in a box. |
| `topread.py` + `keelmap_wide.py` | Read top blocks, render the Keel map PNG (pure Python, no PIL) into `keelmap.png` and `keelmap.b64`. |

Most of the rest are earlier iterations of these (`basincheck*.py`,
`keelwide*.py`, `undercomp*.py`, `place_search*.py`, `bq.py`): kept for
reference, superseded by the ones above.

## Deploying to the live host (how every change went live)

1. Change the generator in `adventure/...`, run it, copy the changed packs
   into the local test server, `reload`, run the load functions, run the
   new `cavern:buildNN`, verify with `execute if block ...` and a check
   script. `docker cp` packs into BOTH `/server/world-datapacks/<pack>`
   (synced on boot) and `/server/world-data/oasis/datapacks/<pack>`.
2. Tar the packs plus a command file, copy them to the live host (how: the deploy repo),
   `docker cp` them into `evoke-mc-sandbox` (both paths), `chown -R
   minecraft`, run the command file with `runcmds.py` on the host against
   `127.0.0.1:25576`. No restart needed.
3. Commit, push, rebuild the image (`server/`), snapshot a release (see
   the worlds repo README), load the image on the host (`docker save | gzip`
   -> scp -> `docker load`).

## Traps that cost time

- `forceload add` takes at most 256 chunks per command; bigger areas fail
  silently and builds then run on unloaded chunks. Split the area.
- A flat `fill ... outline` (or `hollow`) fills the whole layer: draw
  rings as four edge fills.
- `setblock` has no replace filter; use `fill x y z x y z <block> replace <filter>`.
- yawp region names cannot contain underscores; `delete` needs a click.
- `ride <target> dismount` takes one entity: `execute as ... run ride @s dismount`.
- Clearing blocks knocks attached signs and doors loose as dropped items:
  `kill @e[type=item, ...]` after.
- The server pauses ticking 60 s after the last player leaves
  (`pause-when-empty-seconds`), so tick functions do not run with nobody
  online. The test server runs at 0.
- `grep -c` exits 1 on zero matches: under `set -e` it ends a command
  chain early.
- Never run a big movement check with gap jumps over the whole basin on
  the same machine as the test server: memory pressure stalls the save
  and the server's watchdog kills it. Keep the grid small.
- Coordinates: a block's centre is block + 0.5 (block -102 centre
  is -101.5).

## Pages

`pages/` holds the source of the four artifact pages (the script, the
journey, the Keel map, the rules). Republish with the Artifact tool to
update the existing pages.

## Memories

`memories/` is Claude's auto-memory for this project: how the user wants
replies (short bullets, plain words, banned phrases), the artifact style,
and the never-first-come rule for the world. To use it on another machine,
copy the files to
`~/.claude/projects/-Users-nathan-Documents-repos-evoke-prosperity/memory/`
(the folder name follows the path the session runs in).
