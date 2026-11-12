# Handoff: the Watcher's Hall (2026-11-12)

State: **deployed live 2026-11-12**; the tunnel bug below was fixed and deployed the same day (see builds/sandbox/NOTES.md).
Request (user, 2026-11-11): a statue with a chainmail headpiece like the
photographed magazine cover, in a Dune-like cavern in an empty underground
area, lit by skylights so the metal glints, made with the builder agents'
practices.

## What exists

| File | What |
|---|---|
| `BRIEF.md` | Reconciles the two briefs and maps them to world coordinates (wins where they disagree) |
| `BRIEF_vermette.md` | Hall, statue form and materials, approach and water story (vermette agent) |
| `BRIEF_fraser.md` | Light: four vertical shafts, no lamps on her (fraser agent) |
| `survey.py` / `site.json` | Survey of a copy of the 2026-11-05 world release (build box plus spur box) |
| `generate.py` | Seeded generator (synn0 agent, statue with pearl skills; fixed by world-check) |
| `preview.py`, `preview/*.png` | Renders shaded by a light flood fill; best are `watcher_ledge.png`, `watcher_door.png`, `watcher_profile.png` |
| `server/datapacks/cavern/data/cavern/function/watcher/build_0..1.mcfunction` | Output: 3,346 commands |
| `reference.jpg` | The user's photo of the cover. **Keep it out of git** (untracked; delete or move before committing) |

Run: `python3 adventure/watcher/generate.py <region copy dir>` (the region dir
is only used for the overwrite check). Previews: `uv run --with pillow --with
numpy adventure/watcher/preview.py`.

Region copy used: release `oasis-sandbox-20261105` (sha256 0357465…cce435),
extracted to the session scratchpad, which may be gone. Re-get it with
`gh release download oasis-sandbox-20261105 -R nathanverrill/evoke-minecraft-worlds`.
It predates the 2026-11-05 deploy of the v2 tunnels and the Aquarium; the
generator computes the company cut from `adventure/undertunnels/generate.py`.

## The build

- **Hall:** x -93..-37, z 384..444, floor block y -40, roof y 11. Walls step in 2
  at +12, +24 and +36. They are in three bands: pale sandstone, then red sandstone,
  then raw brown terracotta.
- **Statue:** one bust in the middle of the hall.
  - Size: 38 tall with a 20-tall head (crown y 1), on a blackstone plinth in a dry
    sunk basin.
  - She faces +x, toward the Hoard and the reservoir: the reference mirrored, on
    purpose, for the story.
  - Cap: an egg-shaped dome of iron discs, with sparse holed tokens (iron trapdoors).
  - Rosette: round, about 11 across and 2 proud of the cap, with a woven chain
    centre.
  - Shoulders: a chain fringe of 58 strands.
- **Shafts:** four, each with glass flush at y 64 on open badlands.
  - A, the crown: x -63..-59, z 418..422.
  - B, the rosette and shoulder: x -69..-63, z 413..414.
  - C, the profile: x -52..-51, z 421..427.
  - D, the band over the dry spring mouth on the wall she faces: x -38..-37,
    z 421..426.
- **Light:** no daylight on the floor between the door and the bust. No block
  light reaches her. The lit iron is the brightest surface. 107 invisible light
  blocks make the route thread: light 4 to 8 on all 841 route cells.
- **Way in:** a 52-block spur, 3 x 4 on a Catmull-Rom curve, from the company
  cut's side wall at (-71..-69, -39, 332) to the hall door at x -66..-64, z 383.
  Its last 15 blocks are dressed sandstone, with six empty cup niches and a dry
  cauldron.
- **Stair and ledge:** a 3-wide stair inside the entry wall climbs to a ledge at
  feet y -15 (x -75..-51, z 384..386), level with her face and rosette. The
  parapet is a low sandstone wall, so nobody can stand on it.
- **Palette:** five main materials (brown terracotta, red sandstone, pale
  sandstone, polished blackstone, iron), plus a few accents. No signs, no text
  and no entities.
- **Asserts (all pass):**
  - bounds
  - sealing
  - still, enclosed water
  - exactly four shafts
  - walkability from the cut
  - the light thread
  - no drop over 3 from anywhere a visitor can reach
  - block ids against the 26.2 client jar

## Open: found by world-check, confirmed by reading the code

**Bug in `adventure/undertunnels/generate.py` `boxes()` (line ~1104).** Runs
in x are capped at 32 cells. The cell after the cap is then skipped, because it
has a neighbour at x-1. So everything past the 32nd cell of a longer run is
never written.

Expanding the committed output shows the effect:
- **901 of 9,133 air cells missing.** The company cut is blocked from x -62 to 0.
  The keeper's way has 61 blocked columns and the old pipe has 6.
- **454 of 11,638 solids missing.** These are lining, seals and backfill. Check
  whether any were seals against water or lava.

The 2026-11-05 deploy check compared the world to the commands, not to the
intended cells, so it could not catch this. The live company cut is likely
blocked between the Watcher's doorway and the Hoard, and the Aquarium may be
cut off. **Not yet confirmed in game.**

world-check's scratch fix and checks (session scratchpad, may be gone):
- `scratchpad/utroot/adventure/undertunnels/generate.py`: the fix
- `scratchpad/wcheck/reach.py`, `reach_fixed.py`, `expand.py`, `surface.py`: the checks

Re-creating them is simple. Restart each run where the last one stopped, and
expand the commands against the intended cells.

## Decisions waiting on the user

1. Fix the tunnel bug in the repo and re-run `cavern:undertunnels` (back up
   first)? The Watcher must run **after** the tunnels: re-running them relines
   and closes its doorway, and they fill 9 old first-tunnel cells in the spur at
   z 336.
2. Parapet: keep the low sandstone wall (chosen), or use a solid block with a
   slab cap (closer to the brief, but it hides her chin from the back of the
   ledge)?
3. Deploy go-ahead. The plan, per docs/LIVE_WORLD.md:
   1. Back up `r.-1.0.mca` to `oasis-backup-YYYYMMDD-watcher/` and compare with
      `cmp`.
   2. Copy the cavern pack into both datapack paths and `reload`.
   3. `forceload add -96 320 -33 447` (32 chunks). The server pauses when empty,
      so wait until all the chunks have loaded.
   4. Run `cavern:watcher/build_0`, then `build_1`.
   5. Verify against the saved region, then remove only those force-loads (29
      should stay).
   6. Add the yawp regions, with flags break, place, explosions, fluids and
      ignite:
      - `watcher`: Cuboid -100 -59 376 -30 65 450
      - `watcher_spur`: Cuboid -72 -41 333 -68 -35 340
      - `watcher_spur2`: Cuboid -72 -41 341 -60 -35 375
4. Before deploying, look at it on a Bedrock client and at a short render
   distance: the trapdoor tokens, the chain weave, the eye, and the first view
   from the door.

## Known weaker points

- **From the door** she reads, but you are looking up from far below. The ledge
  is the view where she really reads.
- **The cap's shadow lines** are a full block thick, one row in three: heavier
  than the brief's "thin".
- **Not built:** Fraser's dust motes and dust-dulled top courses, and Vermette's
  open-faced stair (his 1.5 m width would break the world's 3-wide rule).

## After deploy

Add the entries to `builds/sandbox/NOTES.md` and `docs/WORLD.md` (world-check
drafted both; the WORLD.md one goes after the Aquarium paragraph). Fill in the
real cell, diff and byte counts, then commit without `reference.jpg`.
