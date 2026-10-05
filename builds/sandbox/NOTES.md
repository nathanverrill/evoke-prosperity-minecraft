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
