# evoke-prosperity-minecraft

A self-contained Minecraft server for the Basin world: a Dockerized
Fabric server with Bedrock cross-play, two small server-side mods that
disable player-to-player chat, the world's datapacks, and the admin
tools. Extracted from the `evoke-prosperity` repo (commit 9b82c23) to
stand alone — nothing here depends on, or talks to, anything outside
Minecraft.

The current goal is the **exploration sandbox**: the built world as a
chat-disabled, free-build survival server with no minigames — see
[docs/EXPLORATION_SANDBOX.md](docs/EXPLORATION_SANDBOX.md).

## Layout

| Path | What it is | Doc |
|---|---|---|
| `builds/` | the three deployment profiles — `sandbox` (disconnected, no minigames), `npc` (+ talking NPCs), `full` (minigames + economy). Each is env + pack list + jar list + notes; one shared image underneath | per-build `NOTES.md` |
| `server/` | the server image: Dockerfile, boot entrypoint, config, whitelist seed | [docs/SERVER.md](docs/SERVER.md) |
| `dialog/`, `monitor/` | the two custom Fabric mods (source); built jars committed in `server/mods/` | [docs/MODS.md](docs/MODS.md) |
| `server/datapacks/` + `datapack-sets/` + `datapack-overlays/` | all world datapacks and the per-world selection mechanism | [docs/DATAPACKS.md](docs/DATAPACKS.md) |
| `tools/` | `whitelist.py` (RCON whitelist admin) and `world-tools/` (NBT/region scanners) | [docs/WORLD.md](docs/WORLD.md) |
| `docs/` | the documentation above, plus the world guide with every known coordinate | [docs/WORLD.md](docs/WORLD.md) |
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

- **Version bump to Minecraft 26.2** — the sandbox's target; pins and
  ordered steps in `builds/sandbox/TARGET.md`. Blocked only by the
  Yarn→Mojang mappings migration of the two mods (26.3 waits on a
  Geyser build).
- `dialog/` still defaults its NPC-lines fetch to a remote URL — needs
  an offline mode (config-file switch) so a standalone server never
  phones anything.
- The transit datapack (free teleports replacing the command-block
  ticketed ones) is not written yet; without it the three towns are
  unreachable from each other when command blocks are off.
