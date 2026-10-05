# evoke-prosperity-minecraft

The standalone Minecraft side of EVOKE Prosperity: the server image, the
two Fabric mods, the datapacks, and the admin tools — and nothing that
talks to the Prosperity web platform. Extracted from the
`evoke-prosperity` repo (commit 9b82c23) for the exploration-sandbox
deployment: a chat-disabled, free-build version of the world with no
minigames and no web integration.

## Layout

| Path | What it is |
|---|---|
| `server/` | Dockerfile + entrypoint for the Fabric server: pinned mod downloads, per-world datapack sets, whitelist seeding, `server.properties` templating |
| `dialog/` | `evoke-dialog` mod source: cancels ALL player chat (fail-closed); chat text instead addresses staged-line NPCs |
| `monitor/` | `evoke-monitor` mod source: blocks `/msg` `/tell` `/w` `/me` `/teammsg`; its platform reporting and `/evoke link` stay dormant unless `EVOKE_MONITOR_KEY` is set |
| `server/mods/*.jar` | The two mods, prebuilt and committed (the Dockerfile copies them in, it does not build them) |
| `server/datapacks/` + `datapack-sets/` | All world datapacks; a `datapack-sets/<level>.txt` names which ones a world loads |
| `tools/` | `whitelist.py` (RCON whitelist admin, bundled `rcon_client.py`), `world-tools/` (NBT/region scanners used to map the world) |
| `docs/` | Reference copies of the game reference and world map (coordinates of everything built) |
| `adventure/` | The exploration-sandbox work (transit datapack, world prep) |

## Not copied, on purpose

The bridge, the monitor's reporting backend, the test harness, and every
web/platform service stayed in `evoke-prosperity`. Both mods are safe
without them: chat and whispers stay blocked with no API reachable.

The world saves live outside any repo (700MB+); this repo holds only
what builds and configures the server around them.

## Known work items for the standalone deployment

- `dialog/` still defaults its NPC-lines fetch to the live API URL —
  needs an offline mode (config-file switch) for true zero coupling.
- The transit datapack (free teleports replacing the ticketed
  command-block ones) is not written yet.
