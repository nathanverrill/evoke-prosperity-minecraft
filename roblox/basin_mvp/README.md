# Basin MVP for Roblox

Two rooms and the walk between them, built in Roblox from the same briefs
the Minecraft Basin was built from: **water nobody owns, then water a
company keeps.**

1. **The north tunnel** (dark, a lichen thread on the wet seam) into the
   narthex's low knot of roots.
2. **The Root Cathedral** (Gaudí and Cole,
   [adventure/rootcathedral/BRIEF.md](../../adventure/rootcathedral/BRIEF.md)):
   - four bays of catenary root arches, knotted where they branch, standing in pools
   - the walk is the top of a root
   - it skirts the spring, where the taproot stands in the brightest water
   - the east arm's arches fall in height, with gold fruit at head height
3. **The company cut** (Carter,
   [adventure/undertunnels/STORY.md](../../adventure/undertunnels/STORY.md),
   passage 2). The roots follow the fissure in and stop dead against the
   first dressed wall, sawn flush. Then the walk runs dead straight:
   - the passage itself is dressed slate
   - a level line holds while the floor climbs in two flights
   - the spring is cut into a square channel and dies at an iron grate
   - cold flame hangs on chains at an exact interval
4. **The Hoard** (Sinan, Kahn and Fraser,
   [adventure/hoard/BRIEF.md](../../adventure/hoard/BRIEF.md)):
   - 13 by 7 bays of granite columns in still black water
   - one walk with a kerb and no rail
   - the octagonal ring under the dome
   - the gauge standing in the oculus's shaft of midday light
   - two gauge houses, the only lamps

Nothing in the place is written. The briefs were not changed: the
`roblox-builder` agent took the Minecraft builder's place (BUILDING.md).

## Open it in Studio

You need Roblox Studio (Mac or PC) and a Roblox account.

1. `python3 roblox/basin_mvp/generate.py` (already run; the output is in `out/`).
2. Studio: **New → Baseplate**.
3. In the Explorer, right-click **ServerScriptService → Insert from File…** and
   choose `roblox/basin_mvp/out/BasinMVP.rbxmx`.
4. Select **Lighting** and set **Technology** to **Future** (the script tries,
   but Roblox may only allow it in Studio).
5. Press **Play**. The world builds in a few seconds and you start in the
   north tunnel, facing south.

**Bake it into the place** so it does not rebuild on every server start:
- In edit mode, open **View → Command Bar** and run
  `require(game.ServerScriptService.BasinMVP.Builder).build()`.
- Save.
- The `Run` script sees `Workspace.Basin` and skips building, but still turns
  chat off and keeps the Hoard's water rescue.

## Share it privately (over 18)

Do these only with your go-ahead, in Studio's **Game Settings**:
- Publish the place, and keep **Permissions** private.
- Share it with a Roblox group or with named people.
- Fill in the **maturity questionnaire** truthfully.
- Leave voice chat off.

There is no OAuth and no account linking (WORLD_CONFIG.md, Roblox).

## What was checked, and what was not

Run on every `generate.py`:
- **The walk, end to end** from spawn to the Hoard's east door, sampled
  every 0.5 m: a part or rock floor under every sample.
- **A person fits:** no collidable part in 2 m by 2.2 m along it.
- **Every passage holds 3 m by 4 m** of carved air.
- **No water is over a walk,** and the path stays clear of the spring.
- **Nothing written:** no text classes in the model.
- **All scripts compile** with `luau-compile`.

`python3 roblox/basin_mvp/test_build.py` runs the Builder under the luau
CLI against a strict stand-in for the Roblox API. It checks:
- real enum names
- part sizes within limits
- finite CFrames
- terrain materials in terrain calls
- light ranges within 60
- that a second build is skipped

`preview.py` (needs Pillow) draws `out/plan.png` and `out/sections.png`
from the same geometry.

**Not checked:** anything that needs Studio itself. That includes:
- How it looks: how bright the glow is, how thick the haze is, whether
  the shafts read.
- How smooth the terrain carving is at a 4-stud voxel.
- Whether Roblox accepts `Lighting.Technology` from a script.
- How long the build takes.

The first walk in Studio is that check. Lighting values are at the top of
`setLook` in the Builder (generated from `BUILDER` in `generate.py`) for
tuning by eye.

## Substitutes, where Roblox or the world rules won

| Brief | Here | Why |
|---|---|---|
| Squeezes 0.8 to 1 m wide, tunnels 1 m wide | at least 3 m by 4 m | world rule: passages at least 3 wide and 4 high |
| Hoard 100 m below ground, west tunnel about 120 m | rock surface 46 m up, company cut 55 m | an MVP; the shafts still run to daylight |
| Lesser shafts 1.2 m | 1.6 m | a terrain voxel is 1.33 m; smaller carves vanish |
| East arm arches from 7.5 m past the crossing, spans at half the height | first arch at 57.5 m; the 9 m and 6 m arches 5.2 m and 4.8 m wide | room for the path's turn, and for a person under the low arches |
| Path "curves round the spring's north and east" | a 13 m arc round the crossing, passing under the east aisle arch | it clears the nave's last leg (the north-east bundle) |
| Living light in the spring | neon points in the water plus a hidden point light and a raking spot from below | neon glows but lights nothing near it |
| Sun down five shafts | real sun at noon, plus a hidden spot and a faint beam part per shaft | Roblox has no volumetric light; beams are faked |
| Sluices heard, not seen | seen only (iron gates and chains); no sound | sound needs an uploaded audio asset |
| Pendentive honeycomb, carved pier capitals, surface hoods, hoist house, glow brightening underfoot, a drip ringing the lit disc | left out | MVP scope |
| East door toward the Undercity | a short lined stub that ends | MVP scope |
| No rail over deep water | no rail, and anyone in the Hoard's water for 3 s is set back on the west platform | world rule: a way back |

## Files

| File | What |
|---|---|
| `generate.py` | the generator and its checks: geometry in metres, seeded (`Random(4602)`) |
| `test_build.py` | the Builder run against a strict API stand-in |
| `preview.py` | plan and section drawings |
| `out/BasinMVP.rbxmx` | the model to insert into ServerScriptService |
| `out/src/` | the same scripts as plain Luau, for review and diffs |
