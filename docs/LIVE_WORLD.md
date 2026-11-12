# Running the live world

How the Basin world is hosted, where each setting lives, how changes go in,
and the everyday admin jobs. The world guide (places and coordinates) is
[WORLD.md](WORLD.md); the image and its boot are [SERVER.md](SERVER.md).

## Where it runs

Which machine runs it, its addresses, firewall rules and how to reach it are
not in this repo: they are kept with the deployment (the deploy repo's
`minecraft/LIVE_WORLD.md`). What follows is true on any host.

| What | Value |
|---|---|
| Containers | `evoke-mc-sandbox` (Fabric 26.2, ViaFabric, Floodgate, YAWP; image from `server/`) and `evoke-geyser` (Geyser Standalone 2.12.1 + MCXboxBroadcast 162, host network; volume `evoke-geyser-data`) |
| World folder | the server's world volume, `/server/world-data/oasis` inside the container |
| Java | port 25565 |
| Bedrock | port 19132 (NetherNet: TCP 19132 signaling, UDP 19132 game; both open in the host's firewall), or add **Azro Leclaire** as a friend in Minecraft and join from the Friends tab. A first join may ask "Trust on First Use?" |
| RCON | loopback only (`127.0.0.1:25576` on the host, mapped to the container's 25575); the password is the container's `RCON_PASSWORD` env |

On one machine, `docker compose up -d --build` at the repo root runs the
server alone (compose.yml); Bedrock through Geyser is set up as below.

The server pauses all ticking 60 s after the last player leaves, so story
ticks, shows and refills only run while someone is on.

## Bedrock: the Geyser container (since 2026-11-04)

Bedrock 26.60 (2026-10-27) only connects over NetherNet and needs Geyser
2.12.1+, which speaks Java 26.3; yawp has no 26.3 build, so the server stays
on 26.2 and accepts 26.3 through ViaFabric. Geyser runs beside it as
`evoke-geyser` (image from `geyser/`), on the host's network, and reaches
the server at `127.0.0.1:25565`. Its volume `evoke-geyser-data` holds
`config.yml` (`webrtc-port: 19132`, `advertise-addresses: [<public IP>]`),
`key.pem` (a copy of the server's `config/floodgate/key.pem`; they must
match), `nethernet/identity.pem` (lose it and every player is asked to trust
the server again) and the broadcaster's Xbox sign-in
(`extensions/mcxboxbroadcast/cache.json`). Geyser opens its UDP game port
only when the first player connects.

When a new Bedrock release locks phones out again ("wrong version"): bump
`GEYSER_URL`/`GEYSER_SHA256` and `MCXBOX_BROADCAST_URL` in
`geyser/Dockerfile` to builds that name the new release, check that Geyser's
Java protocol is one ViaFabric accepts (a status ping with that protocol
number is echoed back when it is), rebuild, `docker load` on the host, and
recreate only `evoke-geyser`:

```
sudo docker rm -f evoke-geyser
sudo docker run -d --name evoke-geyser --restart unless-stopped --network host \
  -e ADVERTISE_ADDRESS=<public IP> -v evoke-geyser-data:/geyser-data evoke-geyser:<tag>
```

Recreating `evoke-mc-sandbox` takes its env from the old container
(`docker inspect`), `-p 25565:25565 -p 127.0.0.1:25576:25575`, the
`evoke-mc-sandbox-data` volume and `--restart unless-stopped`; no 19132.

## The world is the release, not the scripts

The world began as a hand-built save and was changed in place by about 70
one-shot build functions (`server/datapacks/cavern/data/cavern/function/build*`,
written by the generators in `adventure/`) plus hand edits. Nothing replays
those scripts. **To restore or stand up the world, download a release**:

```
gh release download oasis-sandbox-YYYYMMDD -R nathanverrill/evoke-minecraft-worlds
zstd -t <archive> && shasum -a 256 <archive>   # must match the worlds repo README
tar -xf <archive>                               # gives oasis/
```

then put `oasis/` in the volume (server stopped, old one moved aside, never
overwritten) and start the container. Releases and their hashes are listed in
the `evoke-minecraft-worlds` README.

A generator runs once, for a new build, on the live world. Its output stays
in the repo as the record of what was done.

## Where each setting lives

A release holds everything inside `oasis/`. The rest comes from the repo, or
from files that live only on the server.

| Setting | Lives in | In a release? |
|---|---|---|
| Blocks, entities, player data | `oasis/` region and player files | yes |
| Game rules (peaceful mobs off, `keep_inventory true`, time frozen, Nether closed) | the save (`level.dat`) | yes. `keep_inventory` is set **only** in the save: a fresh world needs `gamerule keep_inventory true` |
| Protection regions and whether each is on | `oasis/.../data/yawp/` | yes |
| Datapacks (story, NPCs, lifts, builds) | the repo, `server/datapacks/` + `server/datapack-sets/oasis.txt`; copied into the world at boot | the release has a copy, but boot replaces it from the image |
| YAWP settings (`op_bypass_flags = true`, `hierarchy_ownership = true`) | `server/config/yawp-common.toml` in the repo, copied to the volume's `config/` at boot | no |
| Server properties (survival, force game mode, peaceful, PvP off, view distance 10, pause when empty) | `builds/sandbox/build.env` -> `server.properties` at boot | no |
| Ops (`spicy_farkel`, `.prettyPRVLG8260`, both level 4) | `ops.json` in the volume, outside `oasis/` | **no: only on the server** |
| Whitelist | off for now (`WHITE_LIST=false` in `builds/sandbox/build.env`, matching the live server); when on, `whitelist.json` in the volume, seeded once from `server/whitelist-source/` | no |
| Builders kept in creative | `story:tick` (the `builder` tag; names listed there) | via the repo |

## Talking to the server (RCON)

On the host, a small RCON client is the quickest way: `tools/claude-helpers/scripts/runcmds.py HOST PORT PASSWORD cmds.txt`
runs a file of commands. Any client works against `127.0.0.1:25576` with the
container's `RCON_PASSWORD`. Bedrock players' names start with a dot; select
them with quotes, e.g. `@a[name=".prettyPRVLG8260"]`.

## Making a change (the deploy pattern)

1. Write or change the generator in `adventure/...` and run it: it writes
   `cavern:buildNN` (or a folder of functions).
2. Back up the region files it touches first: copy them to a dated folder in
   the volume (`oasis-backup-YYYYMMDD-<what>/`) and compare with `cmp`.
3. Tar the changed packs with `COPYFILE_DISABLE=1` (macOS otherwise adds `._`
   files that break reloads), copy to the host, `docker cp` into **both**
   `/server/world-datapacks/<pack>` and `/server/world-data/oasis/datapacks/<pack>`,
   then `chown -R 999` both (as root inside the container for the first).
4. `reload`, and check the container log for errors: a function with one bad
   line does not load at all.
5. `forceload add` the area (at most 256 chunks per command), run the
   function, check a few blocks with `execute if block ...`, then
   `forceload remove` **only** what you added. 29 chunks stay loaded on
   purpose (the shows and lifts); `forceload query` should list 29 after.
6. Write it up in `builds/sandbox/NOTES.md`, commit and push.
7. After a batch of changes, cut a release.

## Cutting a release

On the host: `save-off`, `save-all flush`, `tar --exclude=.DS_Store -cf` the
`oasis` folder, `zstd -19`, `save-on`. Copy it down, `zstd -t` and `shasum`
it against the hash on the host, `gh release create oasis-sandbox-YYYYMMDD <file>`,
add the row and a lineage note to the worlds repo README, push.

## Everyday jobs

| Job | How |
|---|---|
| Who is on | `list` |
| Make someone op | `op <name>` (they must have joined once) |
| Keep someone in creative | add their name to the builder lines in `story:tick`, or `tag <name> add builder`; to undo, remove the tag and the name, then `gamemode survival <name>` |
| Let someone build in protected areas | make them op (ops bypass protection), or `yawp dim minecraft:overworld add player owners <name>` (online players only) |
| Turn a protected area off / on | `yawp local minecraft:overworld <region> state enable false` / `true`. Towns: keel, keelall1..5, keelnorth/west/sw/south/se, keelpipe, keelpipetwo, waterworks, casino, casinoway, halyard, halyardrise, halyardguide, hallguide, oasis, keelghost, halyardghost, ft*, quarry*. Basin edge: rim01..rim66. Also geode, harbor |
| Reset one player | `execute as <name> run function story:reset_player` (inventory, ender chest, XP, advancements, recipes, scores, story tags; op is kept). Vaults remember who opened them until they are re-placed |
| Reset every player | change the `reset_gN` tag in `story:tick` and `story:reset_player` to the next number, deploy, run `cavern:build60` with the vault chunks loaded. Offline players reset on their next join |
| Send someone somewhere | `tp <name> x y z`. Spawn / Bi11bot's room `-100.5 65 232.5`; the Measure `213.5 -47 249.5`; Halyard `6.5 93 91.5` (needs the Measure or `tag <name> add halyard_pass`); Oasis summit `90.5 136 1015.5`; Freetown ledge, over the harbor, `70.5 -26 181.5` |
| Restart | `docker restart evoke-mc-sandbox` on the host (save first); boot re-syncs datapacks and config from the image |

## Traps

- `forceload add` silently fails over 256 chunks, and builds then run on
  unloaded chunks.
- A flat `fill ... hollow` or `outline` fills the whole layer, and on a box
  it fills the top and bottom faces too.
- Carving under gravel or sand drops it into the hole: turn it to stone first.
- Scheduled ticks run at world spawn: a function called with `execute as`
  needs `at @s` before any `~` or `^` position.
- The server resets everyone to survival on join; use the builder tag for
  anyone who should stay in creative.
- Never work on a world in place: copy, verify, then change.
