# Datapacks

All packs live in `server/datapacks/` (git is the source of truth) and
are re-synced into the world by the entrypoint on **every boot** — a
pack edit ships with a restart, no world surgery. See
[SERVER.md](SERVER.md) for the sync rules and the set-file trap.

## Sets and overlays

- `server/datapack-sets/<level>.txt` names which packs a world named
  `<level>` loads. THIS repo's `oasis.txt` is the dev superset the
  test server boots with; the per-tier lists live in
  `builds/*/datapack-set.txt`. Anything not listed stays out. **No set file = all
  packs**, so every new level name needs one, even if empty.
- `server/datapack-overlays/<level>/<pack>/` replaces a pack wholesale
  for one world — e.g. the `oasis` overlay of `basin_qol` changes the
  build-protection rules (see below) without forking the shared pack.

**Why a set would exclude packs:** some world saves already contain a
mechanic as raw command blocks (the original builders worked in-world).
Loading the datapack rebuild of the same mechanic makes it **fire
twice**. The `oasis` set excludes eight packs for exactly this reason —
check what a world actually contains before adding a pack to its set.

## Catalog

### Sandbox / story packs (this repo's own)

| Pack | What it does |
|---|---|
| `transit` | free stateless teleport pads: Keel train <-> Halyard, Halyard lift <-> Oasis summit, the service lift pump room <-> Halyard (beside the Assembly Plant); and the cart stations: one tagged cart per line (mines line, Site 6 branch, Salt Works line), and the button beside each end sends it with a rider, calls it when empty, or makes one if none exists. `transit:carts_setup` once per world |
| `cavern` | one-shot world generation, run per world (see `adventure/cavern/generate.py`): the cavern complex (v1), industrial layer + Salt Works (v2), the ore-line cart ride (v3, retired by v9 and no longer emitted), loot + emerald vaults (v4), the Heart spiral (v5), the Oasis-to-ghost-town conduit (v6), the two-way mines cart line (v7), the sign pass + world border (v8), the ore-line retirement (v9), the Site 6 branch + stations (v10), the rebuilt gallery (v11), the reveal: enclosed run and burst into the Hall (v12), a real door into the lift house (v13), the Salt Works line (v14), the lake vault (v15), the guide lectern (v16), the glowing pump-room door (v17), the service lift booths (v18) |
| `story` | first join (welcome, Explorer's Guide, starter kit), Adrian's house + hidden workshop (each player's own chip and pickaxe), the Site 6 pump room: three optional readouts and the START MAIN PUMP lever, a 60 s show that resets itself (`#pump` is the only state, and `story:load` heals an interrupted show). Lecterns refill their books. `story:place` once per world; `story:reset` resets players |

Retired from the sandbox: `billbot_hints` and `sandbox_hints`
(B1llbot's guidance now lives in his NPC lines), `mines_lift_precheck`
(vestigial without command blocks; kept for the `full` build whose
command blocks call it).

### World services (wanted in nearly any setup)

| Pack | What it does |
|---|---|
| `basin_qol` | Build protection via gamemode enforcement: players inside the protected box are flipped to adventure, survival outside; creative/spectator never touched. Also mines quality-of-life: pickaxe repair station, void rescue, fall-damage zeroing, one-time spawnpoint on arrival. The **oasis overlay** version protects only Halyard (`x -45..45, z 60..129`, full height) and leaves Keel free to build — pair with `spawn-protection=0` |
| `inventory_save` | save/restore player inventories (admin functions) |
| `custom_drops` | loot-table tweaks for a dozen hostile mobs |

### NPCs

| Pack | What it does |
|---|---|
| `keel_npcs` | summons the Keel NPCs (copper-golem Billbot, Jim, Beth, Benjamin, Craig) — idempotent via a storage flag |
| `keel_villager_pen` | the starter villager pen (Ethan; chuzz/Fredster are organic) |
| `billbot_hints` | Billbot's rotating hint lines near the kiosk |

### Economy / progression mechanics

| Pack | What it does |
|---|---|
| `halyard_rent_functions` | the rent timer and the 1.1×/sec compounding late fee |
| `mines_lift_precheck` | the mines lift refuses players without a pickaxe |
| `mines_room_randomizer` | assigns miners to one of 4 rooms via occupancy fake-players |
| `restored_shops` | places the physical shop kiosks/signs (structures); prices live in the savs mod's `shops.json` |
| `basin_secrets` | Craig's town-hall tunnel + terminal, and the diamond-on-bone-block lightning easter egg (shrine structure) |

### Minigames

| Pack | What it does |
|---|---|
| `halyard_mob_arena` | solo 5-wave arena; spider-eye drop economy |
| `mob_gauntlet` | co-op 7-wave gauntlet with giant mobs; credits everyone within 100 blocks |
| `coinflip` | 2 gold ingots to play, win pays 3 |
| `crafting_factory` | the conveyor (60-tick cadence, 40-item cap, occasional emeralds), the XP-time economy (Halyard grants levels, factory floor drains them), trading villagers |
| `minecart_ride` | chest-minecart dispenser lanes on the factory roof |
| `hidden_parkour` | the teleport-swap trick for the hidden room |

## Pattern note

Packs that must survive `/reload` use the self-scheduling tick pattern
(`schedule ... 2t replace`, armed by a `#minecraft:load` starter)
because `#minecraft:load` / `#minecraft:tick` tags do **not** re-arm on
`/reload` — only on a real boot. After uploading a pack change to a
running server, `/reload` then run the pack's `load` function manually.
