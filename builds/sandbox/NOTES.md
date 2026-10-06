# sandbox — fully disconnected exploration

The target build: chat off, no minigames, no economy, free build outside
Halyard, no network coupling to anything.

Full deployment plan and work items: [../../docs/EXPLORATION_SANDBOX.md](../../docs/EXPLORATION_SANDBOX.md).

Build-specific points:

- World: a **copy** of an `oasis` snapshot (get one from the
  `evoke-minecraft-worlds` releases, verify sha256). Delete the copy's
  `datapacks/` dir before first boot on a managed host.
- `transit` in the pack list does not exist yet — it is the
  [../../adventure/transit/](../../adventure/transit/) work item. Until
  it ships, the three towns are not reachable from each other.
- NPCs will stand silent until the dialog offline mode lands (repo
  README work item) — chat stays blocked regardless.
- Walkthrough checklist before opening to players: chat blocked,
  whispers blocked, building works in Keel and not in Halyard,
  every transit pad works, world border holds.

## Xbox / console join (MCXboxBroadcast)

The image ships the MCXboxBroadcast Geyser extension (build pinned in
the Dockerfile): the server signs into a spare Xbox account and shows
up as that account's joinable game session, so console players join
from the Friends tab — consoles have no add-server UI.

- First boot prints a device-code sign-in link in the server log
  (`https://www.microsoft.com/link` + code). Sign in ONCE with the
  spare account — never a personal one; the token persists in the
  volume under `config/Geyser-Fabric/extensions/MCXboxBroadcast/`.
- Player instructions: friend the spare account's gamertag → Friends
  tab → Join game. Whitelist still gates entry by their own gamertag.
- Alternative for one-off tests without the account: BedrockConnect
  DNS on the console.

## Region protection (yawp — primary since 2026-10-05)

The yawp mod (plus Forge Config API Port) replaces the basin_qol
gamemode loop, which stays in the overlay commented out as the fallback
for versions yawp doesn't support yet. One-time setup per world, over
RCON or in-game as an op:

    /yawp global track minecraft:overworld
    /yawp dim minecraft:overworld create local keel    Cuboid -160 48 130  30 320 240
    /yawp dim minecraft:overworld create local halyard Cuboid -45  75 60   45 320 129
    /yawp dim minecraft:overworld create local oasis   Cuboid 30  130 980 130 320 1110
    # per region: break-blocks, place-blocks, ignite-explosives, explosions-blocks
    /yawp local minecraft:overworld <region> add flag <flag>

Gotchas found live: the dimension must be `global track`ed before any
region command works; region names reject underscores; the explosion
flag is `explosions-blocks`. Container/crafting access stays open on
purpose — just never add those flags. Players keep survival mode
everywhere now; denial shows as a flag alert instead of a gamemode flip.

Denial messages are customizable per flag:

    /yawp flag local minecraft:overworld <region> <flag> msg set "<text>"

Current texts (shortened 2026-10-05 -- long ones spam the screen on
every click): Keel "Keel is preserved. Dig via the mines." / Halyard
"Halyard is preserved. Dig beneath it." / Oasis "The summit is
preserved. Build below."

World-prep one-off: Keel's builders capped hollows and fenced areas
with ~1,400 invisible barrier blocks — survival players see "glass
floors". Replace them per world copy (one fill per y layer, y 58..68):

    /fill -160 <y> 130 30 <y> 240 cobblestone replace barrier

Floors are mostly y63-64; y65-68 includes former invisible fences,
which become visible cobble — check the villager pen area after.
