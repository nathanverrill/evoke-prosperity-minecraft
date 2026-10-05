# full — minigames and economy, standalone

The complete game as built, minus any platform: every minigame and both
currencies work server-side only. Primary use: an efficient test bench
for debugging the minigames.

- **The double-fire rule is the whole trick here.** The oasis world
  carries most minigames as command blocks; the pack list above omits
  their datapack rebuilds. Enabling an omitted pack duplicates the
  mechanic. Check what the world copy actually contains
  (`tools/world-tools/full_command_block_scan.py`) before changing the
  set.
- `basin_qol`: decide which protection you want — shared pack (whole
  town cuboid) or the oasis overlay (Halyard only, free-build Keel).
- Works with zero network: the `money` scoreboard economy is vanilla,
  `$` is the savs mod, all offline. What does NOT exist standalone:
  `/trigger sellCoal` / `buyTicket` conveniences (sign shops cover
  both), arena/gauntlet XP-ratchet rewards, offline reward delivery.
- For fast iteration run this build locally in Docker (restart in
  seconds); a managed host means FTP + `/reload` + manually re-arming
  functions (see the pattern note in
  [../../docs/DATAPACKS.md](../../docs/DATAPACKS.md)).
