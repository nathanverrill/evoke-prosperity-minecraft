# npc — sandbox plus talking NPCs

Everything in [../sandbox/NOTES.md](../sandbox/NOTES.md) applies. The
one addition: NPCs answer chat with staged lines.

- The dialog mod fetches lines from `$EVOKE_API_URL/api/npc-lines` and
  the roster from `/api/npc-roster`, refreshed ~5 min. Read-only, no
  player identity involved — but it IS a live network dependency.
- The `keel_npcs` / `keel_villager_pen` packs summon the NPC entities
  (idempotent). A world copy that ran them before already carries the
  entities; the packs are still safe to include.
- If the lines fetch fails, NPCs go silent and chat stays blocked —
  fail-safe, not fail-open.
- On a managed host with no env vars, this build needs the dialog
  offline/config-file change first (repo README work item).
