---
name: roblox-build
description: Use whenever a build for this world is made for Roblox instead of Minecraft - translating an architect's or look designer's brief into a seeded Python generator that writes a Roblox model (terrain carving, water, parts, lighting), or reviewing such a build. Engine facts that change how a brief is built (units, the 4-stud terrain voxel, water levels, glow, light, no text) and the checks to run before anyone opens Studio.
---

# Building for Roblox

The briefs do not change. An architect's or look designer's brief is in
metres, materials, light and story, and it holds for Roblox as it did for
Minecraft. What changes is the builder's layer: how a brief becomes
geometry. Keep the method of whichever creator skill you are building in
(synn0, scar, pearl, ...): their order of work, value and restraint carry
over. This skill is the engine.

`roblox/basin_mvp/generate.py` is the worked example: the Root Cathedral,
the company cut and the Hoard from their unchanged briefs.

## Units and grid

- Work in metres in the generator; convert once, in the Luau builder.
  **S = 3 studs per metre** (a 1.8 m figure is about 5.4 studs, close to a
  Roblox avatar).
- **Terrain is a 4-stud voxel grid: G = 4/3 m.** Anything thinner than
  about 1.3 m carved in terrain vanishes or blurs. Thin things are parts.
- A shaft or slot narrower than G is a lined part, not a carve (the Hoard's
  1.2 m shafts became 1.6 m carves).

## Geometry: terrain for what is grown, parts for what is made

- **Rock first, then carve.** Fill a block of rock (`FillBlock`, chunked to
  about 40 m) and carve air with `FillBall`, `FillBlock` and
  `FillCylinder`. Columns of overlapping balls give rough, wet,
  never-flat walls; boxes give cut, lined rooms.
- **Paint by replacing.** `ReplaceMaterial(region, 4, Rock, Limestone)`
  lines a whole room's skin at once without touching air or water.
- **Water by replacing air, never by filling.** `ReplaceMaterial(region, 4,
  Air, Water)` fills only what was carved, so water never eats a wall.
  The region snaps to the voxel grid, so **every water top must be a
  multiple of G** or it rounds up over the walk. Pools that step down are
  separate regions per terrace, voxel-aligned, with solid rims between
  them. A slot lined with parts can take an exact `FillBlock` of water.
  Set `WaterWaveSize` and `WaterWaveSpeed` to 0 for still water.
- **Parts for everything made or fine:** roots (a chain of cylinders with a
  ball at each joint), arches (segments along the curve), columns,
  walks, kerbs, lanterns, chains, grates. Anchor everything. A walk is a
  part's top surface or a carved rock floor, never a guess.
- **Curves as math, not by eye.** Catenaries solved for span and rise,
  points spaced by arc length; semicircles for dressed arches; sail domes
  as a sphere through the bay's corners (radius = half the diagonal).

## Light

- `Lighting.Technology = Future` (set it in Studio too; scripts may not be
  allowed to). `Ambient` is the base value for every interior: a deep
  blue-black reads as "never pure black". `EnvironmentDiffuseScale` and
  `EnvironmentSpecularScale` at 0 so the sky cannot leak into sealed rooms.
- **Glow is Neon plus Bloom.** A neon part's brightness is its colour: grade
  a line by scaling the colour. Neon lights nothing around it; add a
  `PointLight` or `SpotLight` only where the brief wants light to fall.
- **Light range is capped at 60 studs (20 m).** Put a spot close enough to
  reach what it lights.
- **Beams of daylight are faked:** a transparent cylinder (Transparency
  about 0.94, no collision, no shadow) down the shaft, plus a `SpotLight`
  for the light that lands. Real sun through a narrow shaft is a bonus.
- Mist is a `ParticleEmitter` over the water, slow and nearly transparent.

## Rules that become Roblox settings

- **No text.** No TextLabel, BillboardGui, SurfaceGui or Decal with words.
  Chat off: disable `ChatWindowConfiguration`, `ChatInputBarConfiguration`
  and `BubbleChatConfiguration` under TextChatService, and the Chat core GUI.
- **Passages at least 3 wide and 4 high** for a person, checked against
  the carve, not assumed. A round tunnel needs radius at least 2.5 m to
  hold a 3 by 4 rectangle.
- **A walk with no rail over deep water needs a way back.** Players fall
  in; a server check that returns anyone left in the water is invisible
  and keeps the brief's no-rail look.
- **Slow the walk** where the brief asks for it (`CharacterWalkSpeed`).

## Shape of the generator

Follow `mc-generator`'s patterns (seeded RNG, cells then commands,
restraint as named constants). Then:

1. Record every terrain op, part, light and emitter in build order, in
   metres. Keep the shapes for the checks.
2. Write data modules (under about 100 KB of source each), a `Builder`
   module that turns them into instances, a server `Run` script that
   builds on start unless already baked, and any client scripts.
   Package them as one `.rbxmx` folder for ServerScriptService.
3. Make the build bakeable: the same `Builder.build()` from Studio's
   command bar puts the world into the place, and `Run` then skips it.

## Checks before Studio

Run every time, in the generator:

- **The walk, end to end:** sample every 0.5 m; under each sample a part
  (part walks) or rock with air above (rock floors).
- **A person fits:** no collidable part inside 2 m wide by 2.2 m high
  along the walk.
- **The passage rule:** carved air holds 3 m by 4 m along the walk.
- **No water over a walk.**
- **Nothing written:** no text classes in the model.
- **Scripts compile** (`luau-compile`), and the builder runs against a
  strict stand-in for the API (`test_build.py`): real enum names, part
  sizes within 0.001 to 2048 studs, finite CFrames, terrain materials in
  terrain calls, light ranges within 60.

Then render a plan and sections from the same geometry and look at them.
What none of this proves is how it looks and feels in Studio: say so,
and walk it there before calling it done.
