# transit (datapack — NOT WRITTEN YET)

Free, stateless pressure-plate teleports replacing the command-block
ticketed ones, so the world stays connected when command blocks are off.
Required by the `sandbox` and `npc` builds.

Endpoints to cover (coordinates verified, see docs/WORLD.md):

| From | To |
|---|---|
| Keel train platform `(-137,65,108-110)` | Halyard plaza `(5,93,96)` |
| Halyard plaza (return pad) | Keel station |
| Halyard lift `(35-38,88-91,57-60)` | Oasis `(57,149,1095)` |
| Oasis (return pad) | Halyard plaza |
| Mines entrance `(-141,66,167)` | mine rooms (y≈36) |
| Mine rooms | exit lobby `(-105,61,151-153)` |

Design constraints:

- No tickets, no cost, no scoreboard state — a plate you stand on.
- Self-scheduling tick pattern (`schedule ... 2t replace` armed by
  `#minecraft:load`) so it survives `/reload` like the other packs.
- When done: move/copy the pack into `server/datapacks/transit/` so the
  entrypoint's set mechanism can pick it up.
