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
