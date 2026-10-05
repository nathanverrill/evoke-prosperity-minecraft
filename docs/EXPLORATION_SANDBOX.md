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

## Work items (in order)

1. **World copy.** Copy the world save — never the original — and delete
   the copy's `datapacks/` directory (on a host without this repo's
   entrypoint, whatever that directory contains will load). Decide on
   `playerdata/`: keep it and former players resume where they were;
   wipe it and everyone spawns fresh.
2. **Transit datapack** (not written yet; lives in `adventure/` when it
   is). Free, stateless pressure-plate teleports replacing the
   command-block ones, or the world is three disconnected dioramas:
   - Keel train platform `(-137,65,108-110)` → Halyard plaza `(5,93,96)`
   - Halyard lift `(35-38,88-91,57-60)` → Oasis `(57,149,1095)`
   - Mines entrance `(-141,66,167)` → rooms (y≈36) and back to the exit
     lobby `(-105,61,151-153)`
3. **World border.** The save is trimmed to the regions with built
   content; beyond them, fresh vanilla terrain generates with visible
   seams. One console command (`/worldborder`) around the built area
   hides that and keeps play inside what was made.
4. **Sign pass, in-world.** Swap dead economy signs for lore and
   directions; a trailhead board at spawn listing the sights (mines,
   hidden room + parkour, shrine, factory, summit). Exploration lives on
   players knowing secrets exist.
5. **NPC lines.** Either point the dialog mod at a lines source, or do
   the planned offline-mode change so lines serve from the bundled file
   (README work item). Silent NPCs are the fallback either way.
6. **Whitelist + walkthrough.** Add players, then walk the whole loop
   once as a player: chat blocked, whispers blocked, building works
   outside Halyard and not inside it, every teleport pad works, border
   holds.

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
