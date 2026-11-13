# evoke-prosperity-minecraft

A self-contained Minecraft server for the Basin world: a Dockerized
Fabric server with Bedrock cross-play, one small server-side guard mod
that disables all free-text (chat, whispers, signs, quill books, anvils), the world's datapacks, and the admin
tools. Extracted from the `evoke-prosperity` repo (commit 9b82c23) to
stand alone — nothing here depends on, or talks to, anything outside
Minecraft.

## Run it

```sh
EULA=true docker compose up -d --build   # Java at localhost:25565, RCON on 127.0.0.1:25575
docker compose logs -f minecraft
```

`EULA=true` is you accepting Mojang's EULA; without it the server stops.
Docker is the only dependency. A fresh clone generates a vanilla world
named `oasis`; for the real Basin, put a copy of an `oasis` release in the
volume first (`docs/LIVE_WORLD.md`, "The world is the release"). `BUILD`
picks the profile in `builds/` (default `sandbox`), `WORLD_DATA` the
world's volume or host path. Where the live server runs is kept with the
deployment, not here.

The current goal is the **exploration sandbox**: the built world as a
chat-disabled, free-build survival server with no minigames — see
[docs/EXPLORATION_SANDBOX.md](docs/EXPLORATION_SANDBOX.md).

## Layout

| Path | What it is | Doc |
|---|---|---|
| `builds/` | the three deployment profiles — `sandbox` (disconnected, no minigames), `npc` (+ talking NPCs), `full` (minigames + economy). Each is env + pack list + jar list + notes; one shared image underneath | per-build `NOTES.md` |
| `server/` | the server image: Dockerfile, boot entrypoint, config, whitelist seed | [docs/SERVER.md](docs/SERVER.md) |
| `geyser/` | the Bedrock front door: Geyser Standalone + MCXboxBroadcast, its own container | [docs/LIVE_WORLD.md](docs/LIVE_WORLD.md) |
| the live world | where it runs, releases and restore, where each setting lives, the deploy pattern, admin jobs | [docs/LIVE_WORLD.md](docs/LIVE_WORLD.md) |
| `monitor/` | the ONE custom mod: the fail-closed free-text guard (chat, whispers, signs, quill books, anvils) | [docs/MODS.md](docs/MODS.md) |
| `server/datapacks/` + `datapack-sets/` + `datapack-overlays/` | all world datapacks and the per-world selection mechanism | [docs/DATAPACKS.md](docs/DATAPACKS.md) |
| `tools/` | `whitelist.py` (RCON whitelist admin) and `world-tools/` (NBT/region scanners) | [docs/WORLD.md](docs/WORLD.md) |
| `docs/` | the documentation above, plus the world guide with every known coordinate | [docs/WORLD.md](docs/WORLD.md) |
| `.claude/agents/`, `.claude/skills/` | builder agents, one per creator (synn0, Scar, Grian, PearlescentMoon, Keralis, BdoubleO100, Rizzial, Mythical Sausage, Zaypixel, Cortezerino, RagePlaysGames), usable for any build, plus `world-check` | [docs/builders/README.md](docs/builders/README.md) |
| `docs/architects/`, `docs/designers/` | architect agents (17) and film look-designer agents (8): they brief and review, and know nothing about Minecraft | [docs/architects/README.md](docs/architects/README.md), [docs/designers/README.md](docs/designers/README.md) |
| `WORLD_CONFIG.md` | the Basin's rules, conventions and story references, applied to every build by `world-check` | [WORLD_CONFIG.md](WORLD_CONFIG.md) |
| `BUILDING.md` | how the builder agents and `world-check` work together on a Basin build | [BUILDING.md](BUILDING.md) |
| `adventure/` | the exploration-sandbox work (transit datapack, world prep) | [docs/EXPLORATION_SANDBOX.md](docs/EXPLORATION_SANDBOX.md) |

World saves are deliberately **not** in this repo (700MB+); see
`server/world-seed/README.md` for where they live and which is which.

## Standing rules

- **Chat stays off.** Both mods block it unconditionally; removing
  `evoke-dialog` re-opens chat. See [docs/MODS.md](docs/MODS.md).
- **No destructive ops on world data.** Copy, verify byte counts, work
  on the copy; never overwrite a world. World upgrades are one-way.
- **Version pins are deliberate.** Minecraft/loader/mod versions move
  together via the Dockerfile `ARG`s, and the custom mods must be
  rebuilt for a new Minecraft version.

## Known work items

- ~~Version bump to Minecraft 26.2~~ DONE 2026-10-05 and boot-tested;
  pins and history in `builds/sandbox/TARGET.md`. The server stays on
  26.2 until yawp ships 26.3; Bedrock 26.60 joins through the `geyser/`
  container and ViaFabric (2026-11-04).
- ~~dialog offline~~ superseded: the mods are fully network-free, and
  NPC dialogue now lives IN the world save (`<world>/npc/`).
- ~~transit datapack~~ DONE; the mines legs became a cart line, then a
  walking ramp to the Hall.
- Remaining: full Bedrock playtest of the story chain (now: the funnel,
  the ledge, the pipe, the Measure, the gate), the Apex rehearsal. The
  sign pass was reversed 2026-10-08 (cavern:build45): only instructing
  signs remain.
- ~~Freetown as the hub~~ DONE 2026-10-08: the Keel Waterworks drop, the
  Halyard swim-pipe, three mining halls, three traders (`adventure/hub/`).
- ~~The opening re-sited~~ DONE 2026-10-09 (`adventure/opening/`): the Grove,
  the root chamber, the casino as the door, the apartment and beacon,
  Wellspring's living Grove. The win path DONE the same day (build46).
- ~~A reason to mine~~ DONE 2026-10-10: Bi11bot sends players to pay
  Adrian's debt to Vinnie (five emeralds, not enforced); a free iron pickaxe
  in the chest by Bi11bot; the quarry replaced by the Keel mine under the
  town, open to dig, bedrock-walled from the caves, marked by coal heaps
  and parked carts (build47, build48). Story text is listed in docs/STORY.md.
- Wellspring (noted 2026-10-09): the mirror town at +648x is renamed
  Wellspring (was Ghost Keel) and is the end of the win path (Keel: the
  Measure; Halyard: the Schematic; Oasis: the Conduit; Wellspring: ring the
  bell with all three, PROSPERITY). Under Wellspring, not yet carved: a
  cave system with the awe of the great Vietnamese caves (Son Doong, Hang
  En): giant skylight openings with daylight pouring in, a jungle growing
  on the cave floor under the openings, waterfalls off the rim into pools,
  a river, cloud-high ceilings, a cave within the cave. The design brief
  and the opening re-siting (mine entrance by the casino, the apartment
  in the far block, the beacon) are in the Opening and Win Path doc.
- Build moderation (noted 2026-10-08): add the Ledger mod (Fabric block
  logging: who placed/broke what, where, when; per-player rollback), then
  a small sidecar that groups recent placements into builds, projects each
  to top/side silhouettes, asks a vision model whether it reads as text or
  an obscene shape, and posts flags (gamertag, coords, thumbnail) to staff.
  Flag only, never block; also surfaces griefing (breaking others' blocks).
