# sandbox — fully disconnected exploration

The target build: chat off, no minigames, no economy, free build outside
Halyard, no network coupling to anything.

Full deployment plan and work items: [../../docs/EXPLORATION_SANDBOX.md](../../docs/EXPLORATION_SANDBOX.md).

Build-specific points:

- World: a **copy** of an `oasis` snapshot (get one from the
  `evoke-minecraft-worlds` releases, verify sha256). Delete the copy's
  `datapacks/` dir before first boot on a managed host.
- Copy `datapack-set.txt` to `server/datapack-sets/oasis.txt` before
  building the image (done 2026-10-06; the test server boots this list).
- The Nether is closed by the world's gamerule
  `allow_entering_nether_using_portals=false`, stored in the save; 26.2
  ignores `allow-nether`. The End portal is left open on purpose.
- basin_qol overlay stripped to the yawp fallback (2026-10-08): the
  mines void-rescue teleport box, no-fall-damage box, pickaxe repair
  station and the bridge's Keel quest scoreboards are gone. Nothing in
  the sandbox moves, heals or flags a player except the transit pads and
  the first-join spawn.
- Bi11bot's booth opened (2026-10-08, cavern:build43): the iron-bar
  window is gone; he stands in an open alcove.
- No carts (2026-10-08, cavern:build42): the way down from the lift house
  is a walk, stairs and a ramp to the Hall. The rails, carts, buttons and
  cart stations are gone; nothing needs setting up on a new world.
- `PAUSE_WHEN_EMPTY_SECONDS` (default 60, vanilla) stops ticking when no
  one is online. Scripted RCON tests need it at 0: mobs and timers freeze
  otherwise.
- Walkthrough checklist before opening to players: chat blocked,
  whispers blocked, building works in Keel and not in Halyard,
  every transit pad works, world border holds.

## Xbox / console join (MCXboxBroadcast)

The image ships the MCXboxBroadcast Geyser extension (build pinned in
the Dockerfile): the server signs into a spare Xbox account and shows
up as that account's joinable game session, so console players join
from the Friends tab — consoles have no add-server UI.

- First boot prints a device-code sign-in link in the server log
  (`https://www.microsoft.com/link` + code). Sign in ONCE with the
  spare account — never a personal one; the token persists in the
  volume under `config/Geyser-Fabric/extensions/MCXboxBroadcast/`.
- Player instructions: friend the spare account's gamertag → Friends
  tab → Join game. Whitelist still gates entry by their own gamertag.
- Alternative for one-off tests without the account: BedrockConnect
  DNS on the console.

## Region protection (yawp — primary since 2026-10-05)

The yawp mod (plus Forge Config API Port) replaces the basin_qol
gamemode loop, which stays in the overlay commented out as the fallback
for versions yawp doesn't support yet. One-time setup per world, over
RCON or in-game as an op:

    /yawp global track minecraft:overworld
    /yawp dim minecraft:overworld create local keel    Cuboid -160 48 130  30 320 240
    /yawp dim minecraft:overworld create local halyard Cuboid -45  75 50  115 320 195
    # (widened 2026-10-06 to the whole city: the Assembly Plant and the station sit at x 45-70)
    /yawp dim minecraft:overworld create local oasis   Cuboid -200 130 940 220 320 1200
    # (widened 2026-10-05: the pixel map showed the summit complex is far
    #  larger than the first guess -- x -180..210, not 30..130. Resize an
    #  existing region with: /yawp local <dim> <name> area set Cuboid ...)
    # per region: break-blocks, place-blocks, ignite-explosives, explosions-blocks
    # the cavern guide lectern (one block; its book refills from the story tick):
    /yawp dim minecraft:overworld create local hallguide Cuboid -46 -39 -91 -46 -39 -91
    /yawp local minecraft:overworld hallguide add flag break-blocks
    /yawp local minecraft:overworld hallguide add flag explosions-blocks
    # the Halyard arrival lectern
    /yawp dim minecraft:overworld create local halyardguide Cuboid 52 93 96 52 93 96
    /yawp local minecraft:overworld halyardguide add flag break-blocks
    /yawp local minecraft:overworld halyardguide add flag explosions-blocks
    /yawp local minecraft:overworld <region> add flag <flag>

Gotchas found live: the dimension must be `global track`ed before any
region command works; region names reject underscores; the explosion
flag is `explosions-blocks`. Container/crafting access stays open on
purpose — just never add those flags. Players keep survival mode
everywhere now; denial shows as a flag alert instead of a gamemode flip.

Denial messages are customizable per flag:

    /yawp flag local minecraft:overworld <region> <flag> msg set "<text>"

Current texts (shortened 2026-10-05 -- long ones spam the screen on
every click; Keel's changed 2026-10-06): Keel "Can't do that here. Try the mines." / Halyard
"Halyard is preserved. Dig beneath it." / Oasis "The summit is
preserved. Build below."

World-prep one-off: Keel's builders capped hollows and fenced areas
with ~3,100 invisible barrier blocks — survival players see "glass
floors", and they extend past the town bowl (station strip, west
edge). Replace them per world copy over the WIDE box, one fill per y
layer, split in two to stay under the fill limit (y 55..70):

    /fill -200 <y> 90 -80 <y> 250 cobblestone replace barrier
    /fill -79  <y> 90  40 <y> 250 cobblestone replace barrier

Floors are mostly y63-64; higher layers include former invisible
fences, which become visible cobble — check the villager pen after.

Ghost towns protected too (user decision 2026-10-05, replacing the
earlier salvage-yard framing): yawp regions `keelghost` (484 48 232 ->
674 320 342) and `halyardghost` (603 75 60 -> 693 320 129), same four
flags and raised floors. The two mirrors are the restoration promise,
not a quarry. Note their offsets differ: ghost Keel is roughly
(+644, +102) from Keel, ghost Halyard (+648, +0) from Halyard.

## Story — Phase 1 vertical slice (datapack `story`, 2026-10-06)

Spawn -> workshop -> chip -> Billbot -> Site 6 -> SENSE/COMPARE/TRACE
-> VERIFY -> visible Keel response. Pure vanilla datapack; per-player
progress is tags, world state is one scoreboard (`#world story_state`).

World prep, once per world (forceload the two areas first):

    /forceload add -105 -95 -80 -50
    /forceload add -102 150 -80 185
    /function story:place
    (remove the forceloads after)

The beats: journal + ledger message on first join; Adrian's sandstone
house at street level beside the cart cutting (door -91 65 154) --
bed, furnace, reading stand, and a bookshelf wall whose lever opens
the hidden west-wing workshop -- B1llbot himself stands in it (the
keel_npcs golem is teleported there by story:place; the roster in
config/billbot/npcs.json points at -101 65 150). Hold a chip near him
to wake him (8 chips in the chest for multiplayer); stations S1 on
the water main (-91 -27 -85), S2 at the record board (-97 -31 -71),
S3 on the riser grate (-90 -7 -54), strictly in order; the two levers
in the pump room make the choice -- VERIFY darkens the lying lamp
board, posts the signed reading, and raises a beacon over the Keel
station street. `/function story:reset` returns everything for the
next group.

NOT yet playtested with a real client (needs a join: the book give,
button presses and lever choice are player-triggered). The test
server's oasis.txt is now this repo's dev superset -- runtime-copied
packs do NOT survive a container restart; anything permanent belongs
in the set file.

## The mines cart line (cavern:build7, 2026-10-06; retired 2026-10-08 for the ramp, build42)

The lift teleport pads are retired: the west-gate lift is now a real
TWO-WAY minecart line -- fully powered slope from (-141 65 166) down
to y32, a long run north under the town, east above the great cavity,
dipping to a station beside the SITE 6 sign (-100 27 -86). Carts wait
at both ends; riding up works as well as down. mines_lift_precheck is
retired from the sandbox with it.

## Zero free-text (2026-10-06)

evoke-dialog is retired. NPC dialogue = the npc_talk datapack:
buttons beside all 8 characters (pen trio have name signs), canned
tellraw, per-player greeting + rotation, talked_<name> scoreboards
kept. evoke-monitor is now the single guard: public chat, whisper
commands, sign place/edit, book-and-quill, and anvils all denied for
non-ops, fail closed. TESTING NOTE: ops are exempt -- deop the test
player before verifying the blocks, on BOTH editions.

## The opening, re-sited (2026-10-09, phases 1-3 and 6a; adventure/opening/generate.py)

Keel's centre is the Grove (dead), the way down is under the Last Chance,
Adrian's apartment faces the casino across a lane with a beacon on its
roof, Wellspring's centre is the same Grove alive. One-time per world,
chunks loaded (x -120..-50 z 140..260; x -95..70 z 165..195; x -100..-20
z 110..190; x -12..8 z 108..220; x 520..580 z 255..310):

    /function cavern:opening/fix_lot        # only on a world that had the lot drop (rev 1/2)
    /function cavern:opening/prep_0
    /function cavern:opening/carve_0
    /function cavern:opening/build_0 .. build_1
    /function cavern:opening/clone          # the apartment: clone, beacon, old house gone, golem moved
    /function cavern:opening/wellspring_0
    /function npc_talk:place                # Vinnie at the bar
    /function story:lectern_letter          # the letter in the new workshop
    /yawp local minecraft:overworld waterworks area set Cuboid -110 -14 167 -74 58 199
    /yawp local minecraft:overworld keelpipe   area set Cuboid -100 53 180 -20 62 186
    /yawp dim minecraft:overworld create local keelpipetwo Cuboid -27 53 115 -21 62 186
    /yawp dim minecraft:overworld create local casinoway   Cuboid -96 38 192 -74 66 256
    # both: add flag break-blocks, place-blocks, explosions-blocks, ignite-explosives, place-fluids

Where things are now: the Grove, centre (-92, 64, 183), rx 22 rz 19, the dry
basin at (-92, 186); the root chamber under it, centre (-92, 47, 183),
funnel mouth 7x7 at (-95..-89, 180..186) from the chamber floor (y 38),
pool at y -12..-10; the gallery from (-90, -9, 183) to the ledge (68, -26,
181); the Halyard pipe: soul-sand column at (-97, 183) from the pool to a
swim-pipe at y 56..57 (air 58..59) along z 183 to x -24 then along x -24 to
the cistern at z 117; the Last Chance's doors at (-69..-68, 66, 241), the
office door (-72, 66, 249), the chest of lost things (-76, 66, 252,
cavern:lost_things, refills five minutes after emptied with nobody in the
office), the trapdoor (-78, 65, 250), the mine tunnel to the chamber's edge
at (-92, 44, 195); Adrian's apartment at x -110..-90, z 226..239 (offset
-4, +82 from the old house): the door (-95, 65, 236), PHANTUM over it, the
beacon (-99, 71, 234), Bi11bot (-105.5, 65, 232.5), his button (-104, 66,
231), the chip chest (-107, 65, 229), the lectern (-96, 65, 231); Vinnie
behind the bar (-61.5, 66, 252.5), his button (-62, 66, 250).

Mining is on the path (2026-10-10): the geode has no carved way in, you
dig through its calcite and amethyst shell with Adrian's pickaxe (live:
fill 203 -47 249 207 -45 249 calcite); no shop sells copper blocks any
more (Parts & Copper, Odalys), so the Schematic's ingot comes from the
Copper Gallery. Tamsin and the funnel book nudge players to dig a hideout
in Freetown for their things.

Station books (2026-10-10): one lectern beside each switch, the hint text
in one function each under story:book/ (funnel, freetown_booth, plant,
valve, conduit_lift, bell, office), placed by `story:book/place_all` and
put back by the tick when a copy is taken. The Halyard arrival lectern
(cavern:build19) carries the lift and plant pages, since the lift pad is
an alcove with no floor for a lectern. To change a hint after a playtest:
edit the function, /reload, run it.

Simplified 2026-10-10 (less to test): the mine tunnel has no lintels, so
headroom is three blocks everywhere (cavern:opening/simplify removes the
ones a world already had); the gallery is two wide throughout; a refused
lift pad says its line and nudges the player a step back (no latch tag);
the casino's chest refills only on story:reset.

Gotcha found live: a stray fill left the Halyard rise column solid from
y 68 up; restored by hand (glass box -25..-23 x 113..115 y 65..91, water
-24 y 61..91, soul sand at 60). The old lot east of spawn is andesite again.

## The win path (2026-10-09, phase 4 of the Opening and Win Path doc)

Keel > the Measure > Halyard > the Schematic > Oasis > the Conduit >
Wellspring > ring the bell with all three > PROSPERITY. One-time per world,
chunks loaded (the plant 40..70 x 75..100, the valve 70..95 x 1005..1020,
the geode 205..217 x 243..255):

    /function cavern:build46            # the three vaults (reset re-runs it)
    /function npc_talk:place            # Odalys sells the Lift Pass

Gates live in transit:tick (the two Oasis pads want the Schematic and a
Lift Pass; the Conduit Lift wants the Conduit) and story:tick (the bell:
story:bell_press, story:win). Loot tables: cavern:the_schematic,
the_conduit, prosperity. The mirror town is Wellspring now (was Ghost
Keel): the finale's title, the docs; the yawp region names stay.

## Spawn (2026-10-09)

Players spawn in the Keel market street at (-29, 65, 188): the world spawn
(`setworldspawn`, done live) and the first-join spawnpoint in story:tick,
which also is where the KEEL LIFT lands. The ridge at (-9, 71, 185) was the
spawn before.

Moved 2026-10-15 to the ridge above the market, (-7, 71, 184) (first (-8, 71, 184),
which is a lamp post's fence: the first new player spawned inside it), facing the
mountain (the user's pick): world spawn, first-join spawnpoint, the KEEL
LIFT and Halyard's gate all land there. Players set before get the new
spawnpoint once (tag spawnset3) without being moved.

## Freetown is the hub (2026-10-08, adventure/hub/generate.py)

Review 2026-10-08 (late): every sign that only narrated or pointed at a
retired route is removed by cavern:build45 (31 of them); what stays is the
labels on levers, buttons, lift pads and the three hall mouths, the drop
and pipe instructions, PHANTUM, QUARRY and the NPC name boards. Bi11bot
re-issues a lost key; ops in creative or spectator pass the Halyard gate;
Keel's denial message points at the halls under Freetown and the quarry.

The lift house shaft is plugged (cavern:build44, run with chunks x -150..-135,
z 145..170 loaded): the Waterworks is the only way down. Bi11bot's lines
and the story activation say so.

One-time build per world, chunks loaded (each box is under 256 chunks):

    /forceload add -30 108 80 220        # waterworks, gallery, pipe, kiosk
    /forceload add 280 115 385 185       # the Copper Gallery
    /forceload add 118 -82 212 10        # the Deep Seam
    /forceload add 142 205 228 290       # the Glitter Drop
    /function cavern:hub/prep_0          # lava and water to stone
    /function cavern:hub/carve_0 .. carve_1
    /function cavern:hub/build_0
    /function npc_talk:place             # the three traders and their buttons
    /function cavern:build45             # the sign sweep: only instructing signs remain
    /forceload remove (the same four boxes)

The quest vault (The Measure, a clock) is placed by hub/build_0 at
(211,-47,249) inside the geode; its loot table is cavern:the_measure.
Bi11bot gives the trial key at activation and completes the quest on his
button. Halyard's box above y 88 turns back anyone without the Measure
(story tick); give staff the tag: `/tag <name> add halyard_pass`.

Protect the waterworks, the pipe and the rise (the halls stay diggable):

    /yawp dim minecraft:overworld create local waterworks  Cuboid -7 -52 208 7 72 217
    /yawp dim minecraft:overworld create local keelpipe    Cuboid -28 58 110 7 70 212
    /yawp dim minecraft:overworld create local halyardrise Cuboid -28 58 110 -20 98 119
    # each: add flag break-blocks, place-blocks, explosions-blocks, ignite-explosives, place-fluids

Rev. 2 (2026-10-08 evening): the straight 110-block drop became the funnel
(7x7, 5x5, 3x3 shelves) to a pool at y -12..-10, and the flat gallery
became a descending one that narrows and breaks out onto a ledge over
Freetown with stairs down the wall. On the world that had rev. 1, run
`cavern:hub/fix_drop` first (it fills the old shaft, column and gallery
back to rock), then the hub functions again. The waterworks region was
widened: `area set Cuboid -11 -52 208 7 72 217`.

Design notes: the pool's surface (y -10) sits one below the gallery's
floor so nothing leaks; the bubble column has a rock wall between it and
the drop shaft; the pipe's water (y 63-64) is level with the lot's floor
block so the mouth needs no sill; the Halyard rise is glassed through
the pipe's air layer so the column does not spill into it. Done live
2026-10-08; the console playtest of the drop and the pipe on Bedrock is
still owed.

## Freetown (the main free-build cavern)

Generated by `adventure/freetown/generate.py` into the cavern pack: a
dark cave about 270 x 210 x 90 east of the Salt Works, reached by a
tunnel from the Salt Works' far wall (FREETOWN sign at the mouth), with
a ruined house at the arrival. One-time build per world, chunks loaded:

    /forceload add 26 -3 160 225
    /forceload add 161 -3 295 225
    /forceload add -48 40 25 52
    /function cavern:freetown/prep_0          # lava and water to stone first
    /function cavern:freetown/carve_0 .. carve_7
    /function cavern:freetown/decor_0 .. decor_6
    /forceload remove (the same three areas)

The canals flood during the Keel pump show (story:flood/*) and drain at
its end, at load, and every 10 s while resting. Protect them so nothing
is built where the water goes:

    /yawp dim minecraft:overworld create local ftmain  Cuboid 59 -55 107 291 -49 113
    /yawp dim minecraft:overworld create local ftnorth Cuboid 107 -55 27 113 -49 193
    /yawp dim minecraft:overworld create local fteast  Cuboid 222 -55 39 228 -49 181
    # each: add flag place-blocks, break-blocks, explosions-blocks
    # the Halyard shaft, pool and tube, and the Freetown lift booth:
    /yawp dim minecraft:overworld create local ftlift  Cuboid 68 -53 91 80 28 100
    /yawp dim minecraft:overworld create local ftbooth Cuboid 61 -46 50 66 -41 55
    /yawp dim minecraft:overworld create local ftlamp1 Cuboid 65 -46 43 66 -43 44
    /yawp dim minecraft:overworld create local ftlamp2 Cuboid 66 -47 90 67 -44 91
    /yawp dim minecraft:overworld create local casino Cuboid -84 -64 227 -52 320 257
    Keel's town spills past the keel box; these cover the rest (2026-10-07),
    same flags and message as keel. The fenced quarry west of town
    (x -193..-158, z 208..224) is left out on purpose: it is the dig pit.
    /yawp dim minecraft:overworld create local keelnorth Cuboid -186 48 84 -125 320 129
    /yawp dim minecraft:overworld create local keelwest  Cuboid -226 48 134 -161 320 207
    /yawp dim minecraft:overworld create local keelsw    Cuboid -226 48 225 -161 320 260
    /yawp dim minecraft:overworld create local keelsouth Cuboid -175 48 241 -140 320 262
    /yawp dim minecraft:overworld create local keelse    Cuboid -53 48 241 -43 320 252
    Run cavern:build27 with them (pit fills, see adventure/keel_loot/).
    Keel's basin rim (2026-10-07): run cavern:build32 (the cliff, adventure/basin/)
    with its chunks loaded (forceload takes at most 256 chunks per command:
    load x -280..-121 and -120..50, z 10..305 separately), then every line of
    adventure/basin/rim_regions.txt (66 boxes rim01..rim66: break, place,
    explosions, ignite, place-fluids). yawp names cannot contain underscores.
    All of Keel is protected except the quarry (2026-10-07): run cavern:build33
    (moves the quarry to the south-west corner, x -228..-201, z 226..237, and
    fills the old one), then adventure/quarry/keel_regions.txt (keelall1..4).
    The Keel mine replaces the quarry (2026-10-10): forceload x -232..-13,
    z 210..270, run cavern:build47, then the keelall5 lines of
    adventure/quarry/keel_regions.txt. Then cavern:build48 (coal heaps and
    parked carts replace the timber frame over the mouth). (The quarryfloor/quarryw1..4 regions
    from the day before had their flags removed; yawp delete needs a click.)
    Bi11bot's talk button moved with the apartment to (-104,66,231): after
    regenerating npc_talk, run npc_talk:place.
      (flags break-blocks, place-blocks, explosions-blocks; msg "The Last Chance is closed.")
    The Last Chance: run cavern:build24 first, then npc_talk:place (the build clears
    the forecourt, which holds the bouncer's button and sign).

Freetown is dark on purpose; the sandbox runs on peaceful. On any other
difficulty it would fill with mobs.

World audit and cleanup (2026-10-10): the save was read offline (entities and
block entities parsed from the region files) and cavern:build49
(adventure/cleanup/generate.py, run with the touched chunks force-loaded)
removed 499 command and structure blocks (all but the shrine offering at
x 35..39, y 147..150, z 501; each became the solid block around it), 50
buttons and levers that only drove them, 73 signs (retired routes, the mob
arena and admin board, the old lift house and mine rooms, casino and market
decoration, a player shop sign naming a real gamertag, "find Alex's home"),
the lit End portal at (146,65,441) and a second beacon on Adrian's roof, and
put posts under three floating signs. NPCs were reduced to one of each.

Run npc_talk:place only while a player is online. With nobody online the
server stops ticking entities, so a kill leaves the old body (Health 0)
in the save. `@e` cannot see it and it finishes dying only when a player
next loads the area. Bodies like this from earlier runs are still saved at
each NPC's spot and in the arena and Ender areas. They clear the first time
a player passes.

The container syncs datapacks from /server/world-datapacks and
/server/datapack-overlays at every boot (entrypoint.sh). Those copies were
refreshed from the repo the same day, so a restart keeps today's packs. A
new container from the old image would not: rebuild the image after
datapack changes.


Retired builds removed (2026-10-10, cavern:build50, adventure/cleanup/remove_legacy.py):
the old mob arena (x 334..474, z 770..930, up to y 176), the "CEO office"
(x 122..150, z -234..-120) and the old villager pen and plots (x 286..334,
z -260..-110). About 38,000 built blocks went to air, or to stone where they
lay under natural rock. The Freetown party (the `party`-tagged entities by
(184,-50,136)) was killed. Both runs happened with nobody online, so the
bodies finish dying the first time a player loads those areas.

log-ips (2026-10-10): the live server.properties still said log-ips=true,
because the container's copy of the template predated the fix. The copy was
refreshed and the container restarted, and the join line no longer carries an
address. Files copied into the world volume with `docker cp` arrive owned by
root. The boot script runs as uid 999 and stops when it cannot replace them,
so after any `docker cp` into the volume run
`chown -R 999 /var/lib/docker/volumes/evoke-mc-sandbox-data/_data/oasis/datapacks`.

Keel's holes filled (2026-10-12, cavern:build51, adventure/cleanup/fill_holes.py,
run with x -252..14, z 25..273 force-loaded in two halves): the old cart
cutting beside the Grove, the fenced stone pit and about fifteen small pits
went to street level (soul soil over dirt, air only replaced). The copper
pipe trenches and the mine mouth stay. The same run put yellow stained glass
on the apartment's beacon (-99,72,234): a gold beam. The beacon was already
lit (Levels 1, full base, open sky); a Bedrock player had not seen the beam.
Re-running the generator on a fresh copy fills 0 columns.
A lone glowstone block floating ten up over the market lane (-49,75,209), no
support and nothing around it, was set to air by hand the same day.

Floating blocks (2026-10-12, cavern:build52): adventure/cleanup/floatscan.py
(numpy + scipy, in a venv) lists every block group above y 40 that touches
nothing grounded, corner contact counting as touching; fill_floating.py
turns the junk into build52 (4,387 blocks to air): the old arena's leftover
rock, dirt and lava sheet, the old beacon's yellow glass over Keel, the sky
markers (2x2 glowstone, single glass), the CEO office's water columns and a
glowstone clump by Wellspring. Kept on purpose (user's call): the sky pods
and towers over Halyard, Oasis and Wellspring, the crafting factory island,
and the 18 prismarine parkour steps on Halyard's hillside. Run with each
touched chunk force-loaded singly. A re-scan of a fresh copy finds only
those. Region files from before the run: the volume's
oasis-backup-20261012-prefloat/ on the VM.

Vinnie's Last Chance (2026-10-14, cavern:build53, run with chunks [-5,15] and
[-4,15] force-loaded): the table at (-70,250) stood right in front of the
office door, its top in the way; it and two of its stools came out, carpet
back. Vinnie's sign now reads "tap: pay debt" and his souvenir trade is
"Priceless Souvenir" (set with data modify, no npc_talk:place needed). The
npc_talk and story packs were copied in and reloaded: player text drops
"casino" and "bar", and says how to pay Vinnie.

The same day, cavern:build54 (chunk [-5,15] force-loaded): a second table
stood inside the back office, at (-76,250), and one of its chairs sat on the
trapdoor (-78,65,250), so "under the rug" showed nothing. Table and chairs
out, rug back, the trapdoor bare.

cavern:build55 (chunk [-5,15] force-loaded): the shaft ladder under the
office hung facing=south, its edge across the way into the tunnel, with fence
posts either side: a player at the foot could not leave. Ladder now on the
back wall (facing=north, also in adventure/opening/generate.py), posts out.

The opening re-done (2026-10-14): no debt. Adrian's savings (64 emeralds,
refilled when empty) in the chest by Bi11bot; Vinnie sells Adrian's pickaxe
(trade 0) and sends players to Freetown; the back room's things carry pawn
ticket numbers. Deployed: npc_talk, story and the lost_things loot table
copied in, reload, npc_talk:place (a player online), the savings put in slot
16 by hand, the back room chest re-placed with its loot table.

Same for every player (2026-10-15): cavern:build56 (adventure/archways/,
from a door scan of every region; 105 chunks force-loaded singly) took out
all 505 wooden and copper doors, leaving archways, and the back office hatch
(a hole over the ladder now). The 21 iron doors stay; the one behind Adrian's
bookshelf is the way to Bi11bot and story:shelf_close shuts it when nobody
is within 10. cavern:build57 made Alex's lockbox (-107,65,229, trial key,
cavern:alex_lockbox) and the back room's box (-76,66,252, one emerald,
cavern:lost_things) vaults; story:reset re-places them. Bi11bot wakes on
approach (no chip, the chip refill gone) and gives two trial keys; every
player starts with Alex's Watch. A re-scan of a fresh copy finds no wooden
or copper doors.

Full reset of every player (2026-10-15): story:reset_player runs once per
player from story:tick for anyone without the tag reset_g1, online then or on
their next join (inventory, ender chest, XP, advancements, recipes, scores,
story tags; op kept). cavern:build60 is the world side: every vault re-placed
(build46, build57; chunks [13,15], [-7,14], [-5,15] force-loaded), the shows
back at rest. For the next full reset, change reset_g1 to a new tag in both
files and run build60 again.

Adrian's apartment, bigger and open (2026-10-15, cavern:build61 and build62,
adventure/apartment/generate.py, chunks [-7..-6, 13..14] force-loaded). The
bookshelf door, lever and button are gone (a three-wide archway; the
shelf_close tick is retired). The building runs back to z 223 (17 x 14): a
back room with two-wide stairs, a second floor (Adrian's study: bookshelves,
lanterns, windows, a vault for a trial key, cavern:adrian_study: spyglass, a
compass to the Glitter Drop, diving boots and helmet, night vision, an
enchanted golden apple, a record). The roof is at y 74 with the beacon on it.
Bi11bot gives three keys. Everyone joins and respawns in Bi11bot's room at
(-101,65,232), facing him (spawnset4); the Keel lift and Halyard's gate still
land on the ridge. Region file backed up first:
oasis-backup-20261015-apartment/ in the volume.

Second full reset the same day (generation reset_g2, build60 again): every player
starts fresh in Bi11bot's room with the new first-time path.

The opening simplified (2026-10-16, cavern:build66): Bi11bot greets each player
(story:script/bi11bot) and gives the kit once (story:gift: emeralds, Adrian's
Watch, one trial key for the Measure). The lockbox vault by his booth, the
study's vault and the lectern with Adrian's letter are gone; the study gives
cavern:adrian_study once per player on entry (story:study). Players who had
already met Bi11bot were tagged story_gift by hand so a watch restart does
not pay the kit twice.

The watch lectern went too (2026-11-13, cavern:build69, run by hand over
RCON): its book (story:book/watch, placed by cavern:build65) still sent
players to the lockbox build66 removed. The story tick no longer restocks
it. The two calcite blocks a player placed at (-107, 65..66, 229), in the
lockbox's old cell, were left as they are.

Keel before the way down (2026-11-13, text and one tick check): Bi11bot's
greeting no longer points to Vinnie's back room (get ready, look around
Keel; the way down is his fourth button tip), the Explorer's Guide page 2
says the same. Adrian's Spyglass moved from the study to the top of the
Fuel Works tank: story:tank_top gives it once per player on reaching the
summit (box x -170..-160, y 108..110, z 101..111; floor at y 107), and the
summit vault (story:tank_top loot) no longer gives a Foreman's Spyglass
(emeralds 6-10 instead). From the summit, view distance 10 reaches about
160 blocks: Halyard's near terrace (~140) is in view, the plaza (~170) is
not.

The Halyard Water Board's gauge and Keel's dry supply main (2026-11-13,
cavern:gauge/build_0 from adventure/gauge/generate.py, chunks [-3..-2,
6..7] force-loaded then released, 29 standing after; region r.-1.0 backed
up first: oasis-backup-20261113-gauge/): a 9-wide dial (needle in the green,
lit copper ring) on the pipe in the hollow under Halyard's Keel-side edge,
face x -31, z 104..112, y 82..90, facing the Fuel Works tank top (136
blocks; Adrian's Spyglass reads it, plain vanilla zoom, no scripted text).
The main runs from a sleeve in the bank to the rim and drops down the cliff
to a dry outlet (-44,71,108) over an empty trough and cauldron (x -47..-43,
z 106..110). Players may walk down the main into Keel; nobody can climb up
(highest reachable point from Keel's floor stays y 72). No Halyard blocks
changed: the 261 cells inside the halyard region were hillside air and
terracotta, and no walkway sightline to Keel is blocked (adventure/gauge/
check.py). All 315 cells checked live. yawp region gauge, Cuboid -48 65 104
-29 92 112: break-blocks, place-blocks, explosions-blocks, place-fluids,
ignite-explosives.

Measure checks now use story:carries_measure (inventory or offhand): the
Halyard gate, the service lift, the bell and Bi11bot's return scene used
to miss a Measure held in the offhand.

The book's safeguards as things (2026-11-13, cavern:build70 from
adventure/safeguards/generate.py; region, entities and poi of r.0.0, r.0.1,
r.-1.-1 and r.-1.0 backed up first: oasis-backup-20261113-safeguards/, each
checked with cmp). The world shows what was there, not the book's people.
Halyard: four benches on the Assembly Plant's north wall (x 60..67, z 78,
nameplates L. VEY, S. ANIK, J. ORR, R. OKAFOR) give the Seal's parts; the
housing where the Schematic's vault stood (54,95,85) takes them with
Adrian's Watch and gives the Maker's Seal. Oasis: three plinths (x 73,
z 1011/1013/1015; A. PHANTUM copper, L. VEYRA silver, M. VALE steel) give
the bands; the housing where the Conduit's vault stood (76,136,1013) gives
the Covenant. The old mine key (a trial key) is on the Site 6 pump room
wall (-101,-32,-72); Bi11bot's kit no longer has one, and his button gives
a spare watch to anyone who lost theirs. The Oasis lifts want the Seal, the
Conduit Lift the Covenant, the bell all three (old Schematic and Conduit
still count). The Lift Pass is gone. All three places are in the 29
standing chunks; build70 ran with no forceload. 47 of 47 cells checked live.

The gauge reads 62% (the needle points up into the green; the old level
needle's cells are air); cavern:gauge/build_0 re-run with [-3..-2, 6..7]
force-loaded, then released; check.py passes; 7 of 7 needle cells checked
live. Holding the Measure at Keel's dry outlet shows "reported 62%,
delivered 18%"; the Site 6 readouts say 62% and 18%.

Lanterns cost 8 emeralds each (Lucia, Fredster, Odalys; soul lanterns
too), and Adrian's Night Eyes moved from the study to the Fuel Works tank
top beside the spyglass. Trader bodies already in the world are updated by
story:migrate/trades_20261113, once each (tag trades_20261113) the first
time story:tick sees them loaded, matching trades by what they sell.
Odalys was updated at deploy (9 trades, no pass); Lucia and Fredster
update when someone next loads the Keel market: with nobody online the
server pauses (pause-when-empty-seconds=60) and force-loaded chunks there
never finished loading. Odalys's sign reads "glass & stone".

The two giant dice in front of Vinnie's Last Chance removed (2026-11-13,
cavern:build71: x -80..-78 and -58..-56, y 65..67, z 231..233 to air;
chunks [-5..-4, 14] force-loaded then released, 29 standing; region r.-1.0
backed up first: oasis-backup-20261113-dice/). The casino generator no
longer places them.

The mine opened to the caves (2026-10-16, cavern:build67, chunks [-15..-1,
13..16] force-loaded): the bedrock wall round the Keel mine (x -231 and -14,
z 211 and 269, y -41..47, and its floor at y -41) is deepslate below y 0 and
stone above; a second run filled nothing, so none is left. Players may dig
anywhere underground. Region file backed up first:
oasis-backup-20261016-minewall/ in the volume.

The geode protected (2026-10-16): cavern:build68 cut the only way in, three
polished deepslate stairs (x 217..215, z 249..250) from the Glitter Drop's
floor up through the shell to the vault's floor. Then, over RCON:
    yawp dim minecraft:overworld create local geode Cuboid 203 -52 241 219 -36 257
    yawp local minecraft:overworld geode add flag break-blocks   (and place-blocks,
      explosions-blocks, place-fluids, ignite-explosives)
The rest of the hall stays open to dig.

Lifts fixed and the towns protected again (2026-10-23). The refused-pad
functions (refused_schematic, refused_pass, refused_conduit) were called
with `execute as` but no `at @s`, so their step back off the pad ran from
world spawn and put players in Bi11bot's room; they now run `at @s`. The
Site 6 service lift refuses at its own pad without the Measure
(transit:refused_measure) instead of dropping the player into Halyard's
gate; halyard_pass, creative and spectator ride free. The Keel lift from
Wellspring brings players home to Bi11bot's room. The 35 town YAWP regions
switched off on 2026-10-15 are on again
(`yawp local minecraft:overworld <name> state enable true`); with the 66 rim
regions and `geode`, all 102 are on.

The Freetown harbor, pilot (2026-10-25, adventure/harbor/, cavern:harbor/build_0..2
then the one-off harbor/fix_1, chunks [0..6, 7..13] force-loaded). In the corner
under the arrival ledge: a lagoon (water y -55..-48, glowing bed of sea lanterns,
sea pickles, kelp, seagrass, six still glow squid tagged harbor_squid), a spruce
promenade at y -47 with lamp posts, six piers and six moored boats, a market row
of six striped-awning stalls on the shore at z 124..128, a white tower on an
island (86..92, 147..153, up to y -21, orange roof, smoke), an arched footbridge
at z 165, glow-berry vines and lanterns on chains from the ceiling, teal and gold
banners, and cliff houses in 2-4 tiers carved into the wall beside the ledge
stairs (slots z 146..168) and the wall at the lagoon's far end (slots x 74..96),
with stairs up the gaps between them. The first build let gravel in the rock fall
into the carved cliffs and its roofs overhung the stair gaps; the generator now
turns gravel above each cliff to stone first, clears a plaza in front, keeps roofs
in their slot and cuts the stairs last, and fix_1 cleared the old overhangs.
Protected: yawp region `harbor` (Cuboid 8 -60 112 104 40 216; break, place,
explosions, fluids, ignite). Region file backed up first:
oasis-backup-20261025-harbor/ in the volume.

Ops bypass protection (2026-10-25): `op_bypass_flags = true` in the YAWP config
(server/config/yawp-common.toml, which the image copies into the world's
config/ at boot; the live file was edited and the container restarted). The
ops are spicy_farkel and .prettyPRVLG8260, both level 4, so both build in
protected areas; any future op will too. spicy_farkel is also an owner of the
overworld dimension region (`yawp dim minecraft:overworld add player owners
<name>`, online players only). Both are tagged `builder` and kept in creative by
story:tick.

The root chamber cleared (2026-10-25, by hand over RCON): x -112..-72,
y 28..54, z 158..192 to air (gravel and sand above it, y 55..63, turned to
stone first; the swim pipe at y 55..57 and the ground untouched; one natural
water block at (-112,35,157) that leaked into the space plugged with stone).
The tunnel from Vinnie's back office still arrives at z 195. Found while doing
it, already broken before: the pool under the funnel (-93..-91, -12..-10,
182..184) is dry (its floor is there), and the Halyard bubble column at
(-97,183) with its glass casing is gone, so the funnel jump lands on stone and
the swim route to Halyard has no way up. Region file backed up first:
oasis-backup-20261025-rootclear/ in the volume.

The Wellspring doline (2026-11-04, `adventure/doline/`, cavern:doline/build_0,
8946 commands). A skylit cavern under the field east of Wellspring, centre
(618, 326), floor y 16 to a dome at y 50: a spring rises under a mossy rock at
(638,65,332) and runs west into a hole in the field (opening radius about 5 at
(628,64,332)), falling 48 blocks into a sunlit pool (y 13..16, four deep, wider
than the opening, so a jump from the field lands in water). A jungle grows in
the light round the pool; a creek runs south to a grotto (617,345) where it
ends at a glowing glass wall (z 349..351). The way in: the pump room at the
foot of Wellspring's well (x 539..545, y 24); a tunnel leaves its east wall at
(546,24,291), bends, goes dark, narrows to a one-wide crawl and comes out on a
ledge at (597..599, 23, 325..327), then stairs to the floor and a path to the
pool. Survey from a copy of r.1.0.mca (`survey.py` -> site.json): gravel, an
aquifer and lava beside the box are sealed with stone and tuff. Run with
chunks 34..40 x 18..22 force-loaded, minus the two already held, (34,18) and
(35,18), so the forceload remove leaves the 29 standing ones; the server
pauses ticking when empty, so the spring starts falling when a player first
loads the chunk. Checked against the saved region file: 37,784 cells, 4
glow-berry tips reshaped by the game. Protected: yawp region `doline`
(Cuboid 546 8 288 645 47 352; break, place, explosions, fluids, ignite); the
rim and the spring sit inside `keelghost`. Region file backed up first:
oasis-backup-20261104-doline/ in the volume (6,463,488 bytes).

Bedrock 26.60 (2026-11-04). Phones on Bedrock 26.60 (released 2026-10-27)
got "wrong version": Geyser-Fabric b1248 and MCXboxBroadcast 159 stopped at
26.50/26.52, and 26.60 connects only over NetherNet. Geyser added 26.60 in
2.12.1, which speaks Java 26.3 (protocol 777), and yawp has no 26.3 build, so
the server stayed on 26.2: geyser-fabric out, ViaFabric 0.4.22+188 in (it
echoes protocol 777 on a status ping), and Geyser Standalone 2.12.1-b1284 with
MCXboxBroadcast 162 as the new `evoke-geyser` container (`geyser/`, host
network, volume `evoke-geyser-data`: Floodgate key copied from the server,
the broadcaster's Xbox sign-in carried over, so no new device-code login).
Firewall rule `evoke-minecraft-bedrock` now allows tcp:19132 too (NetherNet
signaling); `webrtc-port` pinned to 19132 so the game port is the one the
firewall opens. Verified: .prettyPRVLG8260 joined on Bedrock 26.60 at 01:57
UTC with the usual Floodgate UUID. Rollback: the old container is kept,
stopped, as `evoke-mc-sandbox-old`, and the old image is tagged
`evoke-mc-sandbox:rollback-20261104`.

The underground set (2026-11-04): three caverns in solid rock south of Keel
and Freetown, joined by four long one-wide tunnels (adventure/rootcathedral,
hoard, undercity, undertunnels; sites in adventure/undertunnels/SITES.md).
Each was briefed by architect and look-designer agents (BRIEF.md in each
folder) and built by builder agents as a seeded generator. The Root
Cathedral (x -200..-120, z 290..360): a root nave on catenary arches round a
taproot standing in a glowing spring. The Hoard (x 0..90, z 300..360): the
Company's reservoir, 112 columns in still water under shallow domes, one
oculus shaft of daylight on the gauge column; five glass-capped shafts reach
the badlands floor at y 64. The Undercity (x 200..295, z 330..407): squatters'
homes and stalls in the abandoned pipes and pump hall, round the Great Valve.
Tunnels: the root way off the waterworks gallery's south wall at (-40,-16,184),
the company cut, the old pipe, and the miners' crawl into the Glitter Drop
hall's south wall at (188,-50,282). Every block id and state was checked
against the server first. Run with 130 chunks force-loaded (none of them
already held), then released. Checked against the saved region files:
199,081 cells; 3 door-face cells rewritten by the tunnels, as intended, and
15 cells of running water round the Undercity standpipe's tap. Protected:
yawp `rootcathedral` (Cuboid -200 -60 290 -120 -4 360), `hoard` (0 -46 300
90 70 360, up to the shaft caps), `undercity` (200 -57 330 295 -27 407);
break, place, explosions, fluids, ignite. The tunnels are not protected.
Region files backed up first: oasis-backup-20261104-underground/ in the
volume (r.-1.0 5,443,584 bytes; r.0.0 5,718,016 bytes).

The underground set, second pass, and the Aquarium (2026-11-05). After a
walk-through: the Undercity cut to five main blocks, the Root Cathedral made
airier (spring at y -42), the tunnels rebuilt 3x4 on Catmull-Rom curves with
their story in the blocks (adventure/undertunnels/STORY.md), and a fifth
tunnel, the keeper's way, from the Hoard's gauge house (south spur x 44..46,
z 338..359) to the Aquarium (adventure/aquarium; x -5..95, z 410..505, door
45,-38,410). Run order: rootcathedral, undercity, hoard, aquarium build_0..3,
undertunnels, aquarium/life (48 fish and squid, PersistenceRequired, tag
aquarium_life). The Aquarium's ambient loop (haze, light pulse) starts from
cavern's load tag (minecraft:load -> cavern:aquarium/start). Every block id
and state checked against the server first. Run with 195 chunks force-loaded
(none already held), then released; back to the 29 standing. The server
pauses with nobody online and force-loaded chunks do not load while paused:
the run waited until all 195 tested loaded. Checked against the saved region
files, last write wins: 889,450 cells, 0 differ. Protected: yawp `aquarium`
(Cuboid -5 -59 410 95 8 505), the same five flags. The tunnels are still not
protected. Region files backed up first: oasis-backup-20261105-underground2b/
in the volume (r.-1.0 5,468,495 bytes; r.0.0 5,954,862 bytes).

The Watcher's Hall (2026-11-12): a statue cavern off the company cut
(adventure/watcher; hall x -93..-37, z 384..444, floor y -40, roof y 11;
spur from (-71..-69,-39,332) to the door at x -66..-64, z 383). Briefed by
the vermette and fraser agents (BRIEF_vermette.md, BRIEF_fraser.md,
reconciled in BRIEF.md), built by synn0 with pearl's skills for the
statue, fixed by world-check. A 38-tall bust with a chainmail cap of iron
discs and trapdoor tokens, a rosette and a 58-strand chain fringe; four
glass-capped shafts at y 64 light only her; 107 hidden light blocks keep
light 4..8 on all 841 route cells. Run: cavern:watcher/build_0, build_1
(3,346 commands) with 32 chunks force-loaded (none already held,
-96 320 -33 447), then released; back to the 29 standing. Must run after
cavern:undertunnels (a tunnel re-run relines and closes its doorway).
Checked: 300 cells sampled from the 172,528 written, 0 differ. Protected:
yawp `watcher` (Cuboid -100 -59 376 -30 65 450), `watcherspur` (-72 -41 333
-68 -35 340), `watcherspur2` (-72 -41 341 -60 -35 375); the same five
flags. Region files backed up first: oasis-backup-20261112-watcher/ in the
volume (r.-1.0 region 5,618,677 bytes, entities 679,936, poi 102,400).
Ledge view: tp -59.5 -15 386.5 facing -56 -8 420.

The tunnel fix (2026-11-12). adventure/undertunnels/generate.py boxes()
capped each x run at 32 cells and then skipped the rest of the run, so the
2026-11-05 build_0 never wrote 1,348 of its cells (894 air, 454 lining,
seals and backfill): the company cut was rock from x -62 to 0, with gaps in
the keeper's way and the old pipe. Fixed (a capped run restarts at the next
cell), and the generator now asserts that its expanded commands write
exactly the intended cells. Regenerating without the fix reproduced the
deployed build_0 byte for byte; the fixed build_0 is the full set. Deployed
only the difference, as cavern:undertunnels/fix_20261112 (solids first,
then air; none of the cells had been written by any earlier run, none
overlap the Watcher's Hall). Before running, all 1,348 live cells were
compared with the 2026-11-05 release: 1,347 unchanged, one the Hoard's own
door brick at (0,-38,329), opened by the tunnel as designed. Three lava
cells at (-39,-40,329..330) and (48,-35,388) are sealed by the fix's
solids. Run with 10 chunks force-loaded, then released (29 standing).
Checked after: 1,348 / 1,348. A full re-run of build_0 is not needed and
would reline the Watcher's doorway: never re-run it without
cavern:watcher after.
