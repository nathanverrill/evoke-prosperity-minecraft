# cavern

`generate.py` emits `server/datapacks/cavern` — the starter cavern:
two ellipsoid chambers under the mines (Great Hall with a glowing lake,
island and 27-block amethyst Heart crystal; Crystal Garden with six
froglight-lit spires), a dripstone forest, moss gardens, shroomlight
ceilings, and a polished-deepslate staircase entered through a hole in
a mine-room floor at (-104..-101, y27, -92..-89).

Generated once per world:
  /forceload add -110 -120 -10 20
  /function cavern:carve
  /function cavern:build
  /forceload remove -110 -120 -10 20

Everything sits at x >= -106: basin_qol's void-rescue box ends at
x -107 and would teleport players straight out of anything west of it.
Built and verified on the 26.2 test world 2026-10-05.

## v2 — the industrial layer (carve2/build2)

Run after v1, same forceload pattern (area grows: `-110 -140 25 80`):

- **Salt Works** — third chamber south of the garden: three terraced
  brine pools (milky light-blue floors under shallow water, quartz salt
  crust, snow-layer salt), campfire fumaroles steaming at the rims, a
  soul-sand roiling pool, invisible `light` blocks for soft glow. The
  lithium-triangle look, with a maintenance explanation.
- **Water spine** — copper pipe run along the Great Hall's west wall,
  iron chains, lightning-rod fittings, and a bored riser shaft taking
  the conduits up toward Keel; one thin cut-copper line splits off.
- **Pump station** — carved side room: piston pump heads under
  observers, a glass tank with a bubble column, anvil and grindstone,
  and a lit redstone-lamp status board that says everything is fine.
- **Worker niche** — off the stair tunnel: beds, barrel, smoker,
  crafting table, cobwebs. People lived down here.
- **Abandoned gallery** — dead concession off the stair: old rails on
  gravel, timber supports, cobwebs, a chest minecart, and a collapse
  sealing the far end.
- **Drowned maintenance level** — below the hall's NE floor: flooded
  corridor, air pocket, iron door with lever, bubble column.
- **Ore grotto + veins** — a wandering side tunnel east of the garden
  ends in an ore-studded grotto; ~80 veins of coal, iron, copper,
  redstone, gold and emerald seeded through all chamber walls. Bring
  a pickaxe.
- Moss patches, moss carpets, spore blossoms, amethyst clusters and
  hidden light blocks scattered through every chamber.

26.2 note: the block `minecraft:chain` is now `minecraft:iron_chain`.
