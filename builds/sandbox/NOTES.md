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
