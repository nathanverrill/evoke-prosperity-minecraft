# World config — the Basin

The builder agents in `.claude/agents/` and their skills hold technique
and know nothing about this world; this file holds the world. It is
applied separately: the `world-check` agent reviews every build against
it before the build is done, and its rules win over any technique. A
different world gets its own file; the builders do not change.

## The world

- **Name:** the Basin, saved as the world `oasis` (the true_oasis build).
- **Server:** Fabric 26.2, survival, difficulty **peaceful**. Java
  clients on 26.3 join through ViaFabric; Bedrock clients through the
  Geyser container (Floodgate auth). Server and versions:
  [docs/SERVER.md](docs/SERVER.md).
- **Free text is off:** no chat, whispers, sign editing, book writing or
  anvil renaming ([docs/MODS.md](docs/MODS.md)).

## Story references

| What | Where |
|---|---|
| Every place, coordinate and how it plays (the gazetteer) | [docs/WORLD.md](docs/WORLD.md) |
| Story text and where each line lives | [docs/STORY.md](docs/STORY.md) |
| The sandbox journey and its goal | [docs/EXPLORATION_SANDBOX.md](docs/EXPLORATION_SANDBOX.md) |
| What has been built, per build | `builds/sandbox/NOTES.md` |
| The builder agents, and each creator's techniques and how they fit here | [docs/builders/README.md](docs/builders/README.md), `docs/builders/<creator>.md` |
| Map | [docs/basin-map.png](docs/basin-map.png) |

The places, in story order: Keel (the low city, rent and debt), the
descent (Vinnie's back room, the mine tunnel, the root chamber, the
funnel, the pool), Freetown (the hub, a cave town under Halyard, its
canals), Halyard (the mid-tier city, the Assembly Plant), the Oasis (the summit, the
Great Valve), and Wellspring (the mirror town at +648x, the end of the
win path, with the doline cavern under it). The win path: the Measure
(Keel), the Schematic (Halyard), the Conduit (Oasis), then ring the bell
in Wellspring. Water, who owns it, and who pays for it, is the theme;
every new build should say something about it.

## Rules that override any technique

- **Story text.** The player is never Alex; nothing is written in
  Adrian's voice; never "casino" or "bar" in player-facing text. Signs
  only instruct (lever and button labels, lift pads, names). No lore
  signs, books or letters: tell the story with blocks. A sign made of
  blocks is fine.
- **Story lives between areas.** Tell the story in the passages that join
  places (tunnels, approaches, stairs), told with blocks; keep the places
  themselves calm and readable. Passages are comfortable: at least 3 wide
  and 4 high, on smooth curves, never a one-wide zigzag.
- **Restraint.** A place reads from about five main blocks plus a few
  decorative ones; noise is a failure, not richness.
- **Light.** Peaceful, so light is for looks and wayfinding, never
  spawn-proofing. Held lanterns give night vision (`story:lamps`), so
  dark is allowed, but every route needs a lit thread to follow.
- **Blocks and clients.** Everything must read on Bedrock (through
  Geyser) as well as Java. Check any 2026-drop block (poplar, cushion,
  wool stairs and slabs, sulfur, cinnabar, copper golem statue) exists
  on 26.2 and maps in Geyser before using it. Entity tricks (armor
  stands, item frames as detail, leashed hidden mobs, boats) cost
  performance and render differently on Bedrock: use few, and look at
  them on a Bedrock client. Render distance differs too: test a reveal
  at a short render distance.
- **Protection.** Halyard and the story routes are yawp regions and
  their look is set; Keel, Freetown and the mining halls are free build,
  so new work there must coexist with player builds. A set piece people
  should not wreck gets its own yawp region (as `geode`, `harbor` and
  `doline` did). Commands: [docs/LIVE_WORLD.md](docs/LIVE_WORLD.md).
- **Never break a route.** The win path, the lifts and every way in and
  out must still work. After anything that changes floors, walls or
  water, run the reachability checks in `tools/claude-helpers/scripts/`
  (`undernet2.py` underground, `basintrap.py` inside Keel's basin).
  Freetown's canals flood during the pump and valve shows: anything at
  canal level must survive water and not block it.
- **World data.** Never read or write the live world directly; survey a
  copy. Back up the region files a build touches
  (`oasis-backup-YYYYMMDD-<what>/`, compare with `cmp`), never overwrite
  a world, report byte counts.
- **Deploys.** Nothing goes to the VM without the user's explicit go.

## Conventions

- **Generators:** `adventure/<name>/generate.py`, seeded, writing
  functions under the `cavern:` namespace in
  `server/datapacks/cavern/data/cavern/function/<name>/`. A survey of the
  real terrain goes to `adventure/<name>/site.json`
  (`adventure/doline/survey.py` is a self-contained region reader to
  copy).
- **Header docstring** on every generator: what it builds, what it keeps
  clear of, what to force-load, which region protects it.
- **Deploy pattern** (backup, copy into both datapack paths, chown,
  `reload`, force-load, run, verify against the saved region):
  [docs/LIVE_WORLD.md](docs/LIVE_WORLD.md).
- **Record the build** in `builds/sandbox/NOTES.md` and the place in
  `docs/WORLD.md`.

## Roblox

The same world, story and story rules, built in Roblox for an audience
over 18. Everything above still holds where it is about the story or the
walk (story text, story between areas, restraint, light, never break a
route). What is about Minecraft (blocks and clients, yawp protection,
region files, datapacks, the VM) is replaced by this section.

- **Audience and access.** Over 18. The place is private: shared by the
  owner with a Roblox group or named people. Fill in Roblox's maturity
  questionnaire truthfully; nothing in the lore calls for a restricted
  rating. No account linking and no OAuth: players are Roblox accounts,
  and the platform never learns who they are.
- **No free text.** Chat window, input bar and bubbles are off
  (TextChatService), and so is the Chat core GUI. Nothing is written in
  the world: no TextLabel, BillboardGui, SurfaceGui, or decal with words.
- **Passages** at least 3 m wide and 4 m high (9 by 12 studs), checked
  against the carved terrain, as in Minecraft.
- **Water.** Still (waves off). A walk with no rail over deep water has a
  way back: anyone left in that water is returned to the walk.
- **Light.** Future lighting. Every route has a lit thread. No light
  that a brief forbids, including on the player.
- **Units.** 3 studs to the metre. Terrain voxels are 4 studs (1.33 m):
  water tops sit on that grid.
- **Builds** are seeded generators under `roblox/<name>/generate.py`,
  writing `roblox/<name>/out/<Name>.rbxmx` (inserted into
  ServerScriptService), with the checks in the generator and
  `test_build.py` run every time.
- **Publishing.** Studio saves and publishes; nothing is published,
  made public or shared with anyone new without the user's explicit go.
  Roblox keeps a version history for each place: the previous version is
  the rollback.
