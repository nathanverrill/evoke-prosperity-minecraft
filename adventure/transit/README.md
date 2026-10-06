# transit (datapack — SHIPPED 2026-10-05, server/datapacks/transit)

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
- Shipped as position-box triggers on the EXISTING structures (train
  slot, lift shaft, mines lift) — the world is the signage, no blocks
  placed. Destinations offset 3+ blocks from reverse triggers so pads
  can't ping-pong. All six hops verified live with a player on the
  26.2 test server. The mines arrival lands beside the cavern stair.
