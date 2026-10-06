# The exploration sandbox

The target deployment this repo exists for: the built world as a
chat-disabled, free-build survival sandbox. No minigames, no economy, no
linking — just the place, the NPCs, and building.

## The shape

- **Survival, peaceful, whitelist-only.** Vanilla gathering, crafting
  and building everywhere except Halyard, which stays view-only (the
  `basin_qol` oasis-overlay protection).
- **Chat off, whispers off** — the two mods, unconditionally
  (see [MODS.md](MODS.md)). NPCs are the only thing chat reaches.
- **Command blocks off** (`ENABLE_COMMAND_BLOCK=false`), which is what
  removes the minigames and the economy machinery in one setting. Dead
  mechanisms read as ruins, which suits the setting.
- **Cross-play**: Java natively, Xbox/iOS/console through
  Geyser + Floodgate (`ONLINE_MODE=true` + `GEYSER_AUTH_TYPE=floodgate`).

## Settings

| Setting | Value |
|---|---|
| `GAMEMODE` / `FORCE_GAMEMODE` | `survival` / `true` |
| `DIFFICULTY` | `peaceful` |
| `ENABLE_COMMAND_BLOCK` | `false` |
| `PVP` / `ALLOW_NETHER` | `false` / `false` |
| `ONLINE_MODE` / `GEYSER_AUTH_TYPE` | `true` / `floodgate` |
| `WHITE_LIST` / `ENFORCE_WHITELIST` | `true` / `true` |
| `SPAWN_PROTECTION` | `0` (the datapack handles protection) |
| `EVOKE_MONITOR_KEY` | **unset** — keeps the monitor mod dormant |
| Datapack set | `basin_qol` (oasis overlay), `inventory_save`, the transit pack |

Peaceful means no hostile mobs, so no mob drops (gunpowder, ender
pearls, string…) and hunger never bites. An optional starter chest can
cover the fun blocks peaceful can't produce.

## Status (2026-10-06)

Built and verified live, in order of appearance: the 26.2 upgrade,
the cavern complex and its industrial layer, the ore line (retired 2026-10-06), transit,
yawp protection for all five towns (raised floors, custom messages),
emerald-vault economy and loot, the Heart spiral, the secret conduit,
the mines cart line replacing the lift, Adrian's house with the
hidden workshop and B1llbot in it, the spawn-pen NPC market, the
Phase-1 story slice (journal -> chip -> Measure -> VERIFY -> beacon),
and world-owned NPC dialogue (`<world>/npc/`).

DONE since: the world border (center 285 375, size 1700) and the
sign pass (seven lore/direction signs at the sights) — both live and
baked into `cavern:build8` for fresh worlds.

Remaining before opening to players:

1. **Full Bedrock/console playtest** of the story chain.
2. **The Apex rehearsal** — the hosting checklist in
   [../builds/sandbox/TARGET.md](../builds/sandbox/TARGET.md) and NOTES.

## What still works with everything off

The architecture itself, the mines as real caves (the ore is real),
the parkour shaft (real blocks), the shrine, the hidden room, boats and
exploring, and building anywhere outside Halyard. What goes dead and is
fine dead: arena and gauntlet rooms, the rent machine, badges, infinite
coal chests, every shop sign.

## Hosting notes (managed hosts, e.g. Apex)

- Upload = Fabric server for the pinned versions + the jars from
  `server/mods/` + Fabric API/Geyser/Floodgate (Dockerfile URLs), the
  world copy, and the chosen datapacks into `<world>/datapacks/`.
- No entrypoint runs there: `server.properties` is hand-maintained (and
  persists), datapacks don't re-sync (upload changes yourself), and env
  vars generally can't be set — which is why the monitor key being
  *unset by default* matters, and why the dialog offline mode is a work
  item rather than an env var.
- After uploading a datapack change to a running server: `/reload`, then
  run the pack's `load` function manually (see the pattern note in
  [DATAPACKS.md](DATAPACKS.md)).
