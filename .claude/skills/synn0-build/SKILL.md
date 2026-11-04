---
name: synn0-build
description: Use whenever anything is built, generated, terraformed, decorated or reviewed in the Basin Minecraft world (a new cavern:build or adventure/ generator, a district, a house, a cave, a tree, a path, a set piece). The synn0 method end to end - purpose first, composition, terrain, structure, nature, detail, then a review pass - plus the Basin's own constraints and how to express the techniques in generator code. Load the topic skills it names for the part being built.
---

# Building the synn0 way

Techniques studied from synn0 (YouTube @synn064). The full catalog with
source videos is `docs/BUILD_TECHNIQUES.md`. This skill is the process;
the topic skills hold the detail:

| Part of the build | Skill |
|---|---|
| sightlines, framing, reveals, layout, the review pass | `synn0-composition` |
| cliffs, rock, shorelines, ground, water edges | `synn0-terrain` |
| trees, flowers, marsh, overgrowth | `synn0-nature` |
| walls, roofs, trim, palettes, paths, harbors, interiors | `synn0-architecture` |
| caves, underground rooms, hidden light, ways down | `synn0-underground` |

## The order of work

1. **Purpose and story.** What is this place for, who uses it, what does
   it say about the Basin (water, the company, Keel, Halyard, the Oasis)?
   A building with no purpose is a shell. Every district gets a third
   space (an inn, a market, a bench with a view). Ruins and old frames
   stay as history rather than being cleared.
2. **Composition.** Pick the approach path and the one focal build (the
   weenie) for each sightline before placing a block. Squeeze, then
   release. Decide which views are set pieces (one angle) and which
   must read from everywhere.
3. **Terrain.** Shape the ground first: the environment is the canvas,
   the build is the painting. Texture cliffs, shorelines, cave walls.
4. **Massing.** Block out the silhouette and check it from far away
   (about 100 blocks) before detailing. Asymmetric: one big, one small.
   A stone base under everything.
5. **Palette.** Choose by colour and value (lightness), not material.
   Lay it out as an ordered gradient, dark to light. Repeat one or two
   materials or techniques from the neighbours so the district coheres.
6. **Nature.** Trees beside buildings ("when in doubt, add a tree"),
   overgrowth at the edges where built meets natural, muffled colour.
7. **Detail.** Trim, props, small fakes, hidden light. Detail separates
   good from great, but the quiet parts (paths, plain walls) stay quiet.
8. **Review.** Run the checklist in `synn0-composition`. Half of a build
   is refinement: look again, swap blocks, repeat.

## Basin constraints that override the technique

- **Story text rules** (`docs/STORY.md`): players are never Alex; no
  "casino" or "bar" in player text; signs only instruct (lever and
  button labels, lift pads, names). synn0's lore signs and mystery
  letters do not apply here: tell the story with blocks, not words.
- **Difficulty is peaceful.** Spawn-proofing is irrelevant: light for
  looks and for Bedrock players' visibility, not for mobs. Held lanterns
  give night vision (`story:lamps`), so dark is allowed, but a player
  must still be able to find the way.
- **Bedrock players join through Geyser.** Blocks and tricks must read on
  Bedrock too. Check any 2026-drop block (poplar, cushion, wool
  stairs/slabs, sulfur, cinnabar, copper golem statue) exists on the
  26.2 server and maps in Geyser before using it. Entity tricks (armor
  stands in blocks, leashed hidden mobs, boats on leads) cost entities
  and may render differently on Bedrock: use sparingly and look at them
  on a Bedrock client.
- **Chat and free text are off.** No builds that depend on players
  writing (signs, books, anvils).
- **Protection.** Halyard and the story routes are yawp regions; Keel
  and the halls are free build. A new set piece people should not wreck
  gets its own region (as `geode` and `harbor` did).
- **Never break a route.** The win path (Measure, Schematic, Conduit,
  bell), the lifts, and every way in and out must still work. Run the
  reachability checks in `tools/claude-helpers/` after anything that
  changes floors, walls or water.
- **World data is precious.** Back up the region files a build touches
  (`oasis-backup-YYYYMMDD-<what>/`, compare with `cmp`), never overwrite
  a world, report byte counts. The deploy pattern is in
  `docs/LIVE_WORLD.md`; nothing goes to the VM without the user's go.

## Expressing it in generator code

Builds here are Python generators in `adventure/<name>/generate.py` that
write `cavern:` functions. Patterns that carry the method into code:

- **Seed every RNG** (`random.Random(<n>)`) so a rerun is identical.
- **Survey first.** Read real floor and ceiling heights into a site file
  (as `adventure/harbor/site.json`) and build to the terrain, not over
  it. Keep explicit keep-out boxes for routes, canals and stairs.
- **Gradients as ordered lists.** A palette is a list dark → light;
  pick the index from a value (height, distance to an edge, exposure to
  a light source) plus smooth noise, not from `random.choice` over the
  whole list. Uniform random mixing is the "block vomit" synn0 avoids.
- **Smooth noise, not white noise.** Use sums of low-frequency sines or
  value noise for blotches, so patches are splotches, not speckle.
- **Light from above.** Lighter blocks where sun or a light shaft
  falls, darker in recesses and underneath overhangs.
- **Leaf rule in code.** When placing canopy leaves, reject a cell whose
  six face-neighbours already hold a leaf; allow diagonal contact only.
- **Restraint as numbers.** Cap counts (about three statement trees per
  open field, a few boulders, sparse rock specks), and keep the cap in a
  named constant so a review can turn it.
- **Write a header docstring** like the existing generators: what it
  builds, what it keeps clear of, what to force-load, which region
  protects it.
