# The world — what's built and how it plays

The Basin: three settlements on one mountain, themed around water
scarcity and a company town. Keel (base of the mountain, mining town),
Halyard (mid-tier city), and the Oasis (summit). A mirror copy of Keel
exists at roughly +648x with its own live mines entrance and train.

> **Sandbox status (2026-10-06):** every legacy command block in the
> sandbox world is blanked except the Keel east booths and their
> Halyard return, and the shrine offering. The CB mechanics below
> (economy, rent, badges, train ticket, mine rooms, factory, arena)
> describe the original world, not the sandbox. Every original command
> is kept in `adventure/legacy/command_blocks.json`;
> `tools/world-tools/sweep.py` re-inventories a world save.

Mechanics exist in two forms, and knowing which is which matters:

- **CB** — raw command blocks in the world save. No source file; they
  run only when `enable-command-block=true`.
- **DP** — a datapack in this repo (see [DATAPACKS.md](DATAPACKS.md)).

Depending on the world save's lineage, the *same* mechanic may be CB in
one save and DP in another — never enable both forms at once.

## The two currencies (do not conflate)

| Currency | Backed by | Earned | Spent |
|---|---|---|---|
| `$` | savs-common-economy mod (`balances.json`) | selling coal at `[Admin Shop]` signs ($1/coal), selling arena drops / factory products | pickaxe store, $100 paper train ticket, $1000 Name Tag, `/withdraw` bank notes |
| `money` | plain vanilla scoreboard | Halyard day-job machine wages; `/trigger claimReward` (+100, mines exit, unadvertised, infinitely claimable) | Halyard rent and late fees; the 500-money Oasis ticket leg |

Useful console/RCON commands from the economy mod: `bal <p>`,
`givemoney`, `takemoney`, `setmoney`, `resetmoney <p>` (→ $10),
`baltop`, `/ecolog`. `/sell` is disabled in config — selling is sign
shops only.

**Known loophole:** the train accepts *any* paper, and `/withdraw 1`
mints paper — a free ticket for anyone who knows the command.

## The intended arc

**Act 1 — Keel (labor).** Spawn in the Keel market (`-29,65,188`, since 2026-10-09; the ridge before that). Billbot's kiosk
(CB, one-time whisper) and the worker station's free iron pickaxe (CB)
start the loop: ride the lift into the mines (DP: pickaxe required, random
room assignment), mine coal, sell at the in-room signs, repair the pickaxe
at the entrance station (DP). Save $100, buy a paper ticket at the booth,
step to the train (CB: consumes the paper, teleports to Halyard). Side
content: coinflip, the donation bin, the hidden room + parkour shaft.

**Act 2 — Halyard (strategy and time).** Arrival sets respawn to the
plaza. Income engine 1: the **crafting factory** — being in Halyard
builds XP levels (+1 per 5s, cap 60), the entry pad requires level 60,
the floor drains levels, zero ejects you; collect conveyor materials,
trade emeralds to the villagers, craft non-vanilla recipes, sell at the
factory shops. Income engine 2: **combat** — the solo Mob Arena or co-op
Mob Gauntlet, selling the drops. Meanwhile the rent machine (CB stages +
DP timer) compounds unpaid rent at 1.1×/sec. Goal: a **Name Tag**
(500 `money` at the machine, or $1000 at the sign) → the lift consumes
it and raises you to the Oasis.

**Act 3 — Oasis (arrival).** Land at `(57,149,1095)`; a one-time $100
stipend credits on arrival (DP). The summit build is the showcase; little
gameplay beyond the overlook.

**Building.** Server default survival; `basin_qol` flips players to
adventure inside the protected zone. The shared pack protects the whole
town cuboid `(-214,0,27)→(32,255,306)`; the **oasis overlay** protects
only Halyard and leaves Keel free to build.

**Easter egg:** drop a diamond onto a bone block (the shrine pedestal at
`(39,146,501)`) and wait a second.

## Gazetteer

| Location | Coordinates | Notes |
|---|---|---|
| Billbot's kiosk | `(-49,63,206)` | golem at `(-49,65,208)` |
| Keel Market | stall windows at `(-32,65,183)`, `(-26,65,183)`; Fredster's hut `(-23,65,199)` | Mateo Reed / Lucia Doss / Fredster: street-side button talks, click trades (npc_talk) |
| Worker station (free pickaxe) | `(-138,63,209-212)` | |
| Benjamin's tool store | `(-63..-60,66,200)`, signs z=201 | $5/$10/$15 pickaxes |
| Keel food buyers | `(-92..-90,65,131-137)` | |
| Coinflip stand | `(-141,66,141)` | 2 gold to play |
| Donation bin | `(-149,65,166)` | |
| Mines entrance / lift | `(-141,66,167)`; 2nd entrance `(503,66,269)` | pickaxe-gated |
| Mines rooms | y≈28-45, `(-137..-98, z -122..-70)` | coal shops at y=36 |
| Mines exit lobby | `(-105,61,151-153)` | `claimReward` trigger |
| Pickaxe repair station | `(-138..-134,60-63,164-168)` | hold the pickaxe |
| Keel train station | train `(-137,65,108-110)`; booths `(-137,67,113)` & `(-137,67,102)` | paper $100 |
| Hidden room | `(75-82,62-67,145-154)` | teleport-swap trick |
| Parkour shaft | `(-16..2, y93→119, z93-121)` | prismarine ring at top |
| Halyard plaza / arrival | `(5,93,96)`, respawn `(6,93,91)` | |
| Rent / day-job machine | `(0-35,89-94,69-101)` | CB `stage` 0→6 |
| Factory entry pad | `(2,92,98)` | needs XP level 60 |
| Crafting factory | `(295-333,118-134,-154..-111)` | conveyor drop `(306,127,-134)` |
| Factory sell shops | `(320-329,123,-121..-114)` | |
| Halyard Mob Arena | `(-30..-24,70-76,90-102)` | solo, 5 waves |
| Mob Gauntlet | `(382,140,769)`+ room | co-op, 7 waves |
| Arena-drop buyers | `(98,93,128/130/132)` | |
| Name Tag machine / shop | `(32,94,53)` / `(32,93,56-57)` | 500 money / $1000 |
| Oasis lift | `(35-38,88-91,57-60)` | consumes name_tag |
| Oasis arrival | `(57,149,1095)` | stipend box `(86-105,136,1023-1049)` |
| Oasis overlook | `(58,135,1000)` | |
| Craig's tunnel + terminal | `(-14..-5,56-63,188-199)`; terminal `(-10,59,194)` | terminal wipes `$` balance |
| Ritual shrine | `(35-43,142-151,497-505)`; pedestal `(39,146,501)` | easter egg |
| Admin teleport hub | `(575-576,74,113-121)` | `tag=admin` + `/trigger tphub` |
| Mirror town (east) | Keel duplicated at ~+648x | |
| Keel Waterworks | `(-10..6,64,208..216)`; funnel mouth `(-6..0,209..215)`; column `(-8,212)`; ledge `(68..72,-26,181)` | the way down; the pipe mouth `(2..4,65,211)`; ground pipe along `x 0` from `z 186` |
| Halyard pipe kiosk | `(-27..-21,91,111..118)`; rise `(-24,114)`; drop `(-25..-24,116..117)` | west terrace, beside the plaza path |
| Copper Gallery | mouth `(283,-43,150)`; hall `x 302..378, z 122..178` | copper, iron, gold, redstone |
| Deep Seam | mouth `(160,-43,7)`; hall `x 125..205, z -75..-15` | coal, iron, lapis, redstone, gold |
| Glitter Drop | mouth `(180,-41,211)`; hall `x 149..221, z 229..281`; geode `(211,-44,249)` | diamond, emerald, lapis, amethyst |

## The sandbox journey (2026-10-06)

Four optional stops, each one interaction and one timed show that
restores itself (story pack; every show's cleanup also runs at load).
Nothing is first-come; nothing gates anything else.

| Stop | Where | Interaction | Show |
|---|---|---|---|
| 1. Keel pump | Site 6 pump room `(-95,-31,-75)`, glowing door off the Hall | lever OPEN KEEL WATER | lamps, pump sounds, beacon over Keel; Freetown floods; 60 s |
| 2. Halyard plant | Assembly Plant `(54,96,92)`, signposted at the service-lift arrival | lever START ASSEMBLY LINE | 90 copper bulbs in climbing waves; 60 s |
| 3. Oasis valve | summit beside the riser `(79,137,1010)` | lever OPEN THE GREAT VALVE | aqueduct waterfall into the riser, 100-block plunge; Freetown floods; 60 s |
| 4. Wellspring | bell post at the well house `(549,66,285)` | button RING THE BELL | four beacons, fireworks, spray; 90 s |

The loop: Keel → the lift house ramp → the Hall → pump room → service lift
to Halyard → Halyard lift to the summit → valve → CONDUIT LIFT down →
the 900-block water main → climb the well → bell → KEEL LIFT home.

**Freetown** — a huge cave town under Halyard, centre `(165,-50,110)`:
canals that flood with stops 1 and 3, platforms, pipes, a ruin at the
arrival. Reached by the tunnel from the Hall, the drop hole in Halyard
`(74,92,95)` into a pool (bubble tube back up), or the Oasis lift.
Lantern posts at the ruin and the pool give each player one lantern per
post; holding a lantern gives night vision.

**The Last Chance** — Keel's closed casino at the south-west edge
`(-68,65,241)`. Exterior only (solid, protected bedrock to sky). Vinnie
the bouncer: button talks, click trades (absurd luxuries, named junk,
fireworks and treats; buys nothing).

**Keel loot** (v25, `adventure/keel_loot/`) — 12 chests that refill
every 5 minutes when empty and nobody is within 12 blocks, and 5
emerald-key vaults (once per player), all in dead-end nooks reachable
on foot. The same survey filled every pit inside Keel's protected area
that a player could drop into and not climb out of (a cave under a
fenced yard, a walled courtyard, a trench, small pits). Coordinates
live in `adventure/keel_loot/generate.py`; the survey scripts beside it
re-check after any terrain change.

**Keel's protection** covers the whole basin from y 48 up (the
`keelall1..5` boxes, adventure/quarry/keel_regions.txt, on top of the
town boxes). The quarry is gone (cavern:build47).

**The Keel mine** (2026-10-10, `adventure/mine/`): under the town,
x -230..-15, z 212..268, y -40..47, nothing is protected; players dig
anywhere. Nothing separates it from the cave builds under the Grove, the
old works or Freetown: players may dig anywhere underground (the bedrock
wall that once closed it off became rock again, cavern:build67, 2026-10-16);
lava inside was turned to stone. The way in is at the old quarry site,
by coal heaps and parked coal carts (fixed: one rail between two logs,
invulnerable): a stair drift that runs down toward town to a
timbered chamber at y 40 with ore in its walls.

**Keel Fuel Works** (v28, `adventure/works/`) — the old factory on the
retired train-station lot north of town (gate `(-135,65,127)`): two
brick halls, boilers, chimneys, a pump cellar, and the tank, 37 across
and 36 high, reached only by a 1-wide tunnel that turns into it. Four
vaults hidden inside. The train is retired: its pads are gone and the
fake black-lined tunnel portal north of the lot is filled back into the
hill.

**Keel is a basin** (v32, `adventure/basin/`) — a protected sheer face
at least 7 blocks high rings the valley floor, so no surface route leads
out; the stream from Halyard is dammed at the rim. The ways out are
underground: the Hall's service lift to Halyard, or Freetown's bubble
tube and Oasis lift. A walking check from spawn (with sprint-jumps) finds
no way over and every place in town still reachable.

**Mine text** (v36) — Bi11bot sends players into the old mines for
Adrian's Measure, then to Halyard. The pump lever reads OPEN KEEL WATER while it
lasts ("Water is flowing. Get what you can." while it runs; "Shut off
again. They never let it run for long." when it stops); the service-lift booth in the
pump room reads HALYARD ↑. The Measure is the geode vault's clock (see
the quest below): since 2026-10-08 it is the key to Halyard.

**Bi11bot** stands in an open copper alcove in Adrian's workshop, in
front of his charging column, his button and name sign beside him. (The
alcove had an iron-bar window like the market stalls until cavern:build43;
he trades nothing, and on him it read as a cell. He is NoAI and
Invulnerable, so nothing holds him.) He
talks only about the way down: the lift house west of the workshop, the
water, the Measure. He wakes when a player walks up to him (story:tick ->
story:activate, once per player; no chip, no button) and gives two trial
keys. Beside his booth, Alex's lockbox `(-107,65,229)` is a vault (one trial
key, once per player): a plain iron pickaxe and Alex's savings and patents
(the player stands in for Alex): a stack of emeralds and three patent papers. Bi11bot sends the player to Vinnie, whose first trade is Adrian's pickaxe (20 emeralds, diamond, Efficiency V, Fortune III, Unbreaking III); Vinnie points them down to Freetown. (story:office_kit, the old free pickaxe in the back office, is retired.) Story text: docs/STORY.md.
Every player starts with Alex's Watch (a clock) in their inventory. Adrian's front door
(-91,65,154) has PHANTUM over it; the "Mines" signs that stood by the
house are gone (the one further west, toward the lift house, stays),
and the holes beside it (the old ramp's pit) are filled (cavern:build41).

**The Wellspring doline** (2026-11-04, `adventure/doline/`): under the
field east of Wellspring, a cavern lit by a hole in the field. A spring at
`(638,65,332)` runs into the hole and falls into a sunlit pool; a jungle
grows round it; a creek runs to a grotto with a glowing wall `(617,19,349)`.
The way in is the pump room at the foot of Wellspring's well: a tunnel off
its east wall to a ledge high in the cavern's west wall `(598,24,326)`.
Jumping in from the field lands in the pool. Protected (yawp `doline`).

## The opening (2026-10-09, `adventure/opening/`)

Spawn is the market. The centre of town is **the Grove**, dead: dried
ground with rises and hollows, a dry streambed, a dry basin at
`(-92,64,186)`, dead trees of every size with one great split-trunk tree,
roots at the surface. A **beacon** on Adrian's apartment draws the player
across it. **Adrian's apartment** (the old house by the cart cutting,
cloned) stands at `x -110..-90, z 226..239`, its door `(-95,65,236)` with
PHANTUM over it facing **the Last Chance** across a lane. The casino is
open: tables, a bar with Vinnie behind it, a back office with the chest
of lost things `(-76,66,252)` (a vault: one emerald, once per player) and a hole in
the floor `(-78,65,250)` over the ladder:
a timbered mine tunnel runs down to **the root chamber** under the Grove,
where the trees' roots come through the ceiling and the funnel (7x7, 5x5,
3x3) drops to the pool at y -10. From the pool the gallery runs to
Freetown's ledge, and a bubble column at `(-97,183)` rises into the
Halyard swim-pipe (y 56-57 under the streets, to the cistern under the
terrace). The lot east of spawn is a lot again. **Wellspring**'s centre is
the same Grove alive, around the well house.

## Freetown is the hub (2026-10-08, `adventure/hub/`)

The way down from Keel is one drop, and the first thing underground is
the big cavern; everything else hangs off it.

- **Keel Waterworks** (superseded 2026-10-09 by the root chamber under the
  Grove, see The opening above; kept here for the record): a copper well
  house on the lot east of spawn. The drop is a funnel:
  a 7x7 mouth `(-6..0, 209..215)` to y 52, a 5x5 to y 36, then a 3x3 to a
  pool at y -12..-10, each step a shelf. A soul-sand bubble column at
  `(-8, 212)` lifts you back to the lot. From the pool a gallery descends
  from y -9 to -30, three wide, then two, then one, and breaks out of
  Freetown's south-west wall onto a railed ledge at `(68..72, -26, 181)`,
  17 blocks over the floor; railed stairs run down the wall to `(70,-43,162)`.
- **The Halyard pipe**: a glass pipe you swim, water two deep (y 63-64)
  with air above, from the well house north under the hillside along
  `x 2..4` to `z 113`, then west along `z 113..117` to a cistern under
  Halyard's west terrace. A bubble column at `(-24, 114)` rises into a
  copper kiosk on the terrace `(-27..-21, 91, 111..118)` beside the plaza
  path; the 2x2 drop at `(-25..-24, 116..117)` falls back into the
  cistern. Deep Breath potions (Hollis Dray, Wellspring) make it easy.
- **Three mining halls** off Freetown's rim, outside every protected
  region, each signposted at its shore mouth:
  the Copper Gallery (east, mouth `(283,-43,150)`, hall x 302..378,
  z 122..178, copper and iron, some gold and redstone); the Deep Seam
  (north, mouth `(160,-43,7)`, z -75..-15, coal, iron, lapis, redstone,
  gold); the Glitter Drop (south, mouth `(180,-41,211)`, z 229..281,
  diamond, emerald, lapis, and an amethyst geode at `(211,-44,249)`).
  Each has a mother lode, lantern posts, pools, dripstone and a loaded
  chest minecart. The gallery, the pipe and the rise are yawp-protected
  (`waterworks`, `keelpipe`, `halyardrise`); the halls are not.
- **The quest: The Measure** (2026-10-08). When Bi11bot wakes (a player
  walks up, story:activate) he hands over two trial keys, one for Alex's lockbox: the Measure is locked
  inside the crystal at the bottom of the Glitter Drop. The vault at the
  heart of the geode `(211,-47,249)` (the geode protected, one stair doorway in from the hall floor, cavern:build68) opens for the key once per player
  (vault blocks track who has been paid) and gives The Measure: a clock,
  the gauge, named in dark aqua with the lore "A. PHANTUM / It reads what
  the gauges will not / Halyard opens for whoever carries it" (loot table
  `cavern:the_measure`, custom data `measure:1b`). Pressing Bi11bot's
  button while carrying it runs story:measure_return once: three lines, a
  THE MEASURE title, a firework, the `story_measure` tag. **Halyard's
  gate:** the story tick turns back any player inside Halyard's box above
  y 88 who does not carry the Measure (story:halyard_gate: teleport to the
  Waterworks lot, one line); staff carry the `halyard_pass` tag. The lake
  vault's spyglass is now "Adrian's Glass". `story:reset` clears the tag,
  the keys and the Measures.
- **Traders** (npc_talk, wandering-trader costume, fixed, button to talk,
  click to trade): Odalys Mar on the Halyard plaza by the service lift
  (salt and stone: Freetown building materials, buys copper); Tamsin
  Reel at the Freetown ruin (water carrier: water, light, bread, tools,
  buys ore); Hollis Dray on the Wellspring square (keeps the well:
  saplings, bone meal, moss, Deep Breath). Natural wandering traders and
  their llamas are removed on the tick.

**Station books** (2026-10-10): a lectern beside each switch with a three-page
book (what this is, what you need, where it comes from): the funnel in the
root chamber, the Freetown lift booth, the Assembly Plant doors, the Great
Valve, the Conduit Lift, Wellspring's bell, the casino office; the Halyard
arrival lectern carries the lift and plant pages. Functions under
`story:book/`; the tick refills them.

**Signs** (2026-10-08, cavern:build45; again 2026-10-10, cavern:build49): the lore and direction signs of the
sign pass are gone. What remains instructs: lever and button labels, lift
pad labels, the three hall mouths, the drop and pipe instructions at the
Waterworks and the Halyard kiosk, PHANTUM over Adrian's door, and
the NPC name boards ("button: talk", "click: trade"). The Hall's junction
sign and the Freetown tunnel mouth point at the story caverns.

## The win path (2026-10-09)

Keel, Halyard, Oasis, Wellspring, in that order, because each city's
object is what the next city's lift checks for (transit tick). Vaults pay
once per player; `cavern:build46` places all three and `story:reset` runs
it so they forget. Wellspring is the mirror town at +648x (formerly Ghost
Keel; the finale's title says WELLSPRING).

| Stage | Where | The Thing | Key | Opens |
|---|---|---|---|---|
| Keel | the Glitter Drop's geode `(211,-47,249)` | The Measure (clock) | the old mine key (a trial key) from the Site 6 pump room wall `(-101,-32,-72)` | Halyard (story tick gate) |
| Halyard | the housing behind the Assembly Plant's copper doors `(54,95,85)` | The Maker's Seal (a heavy core, `{seal:1b}`) | four parts from the benches on the plant's north wall (x 60..67, z 78) and Adrian's Watch | the Oasis lifts |
| Oasis | the housing beside the Great Valve `(76,136,1013)` | The Covenant (an iron chain, `{covenant:1b}`) | three bands from the plinths at x 73, z 1011/1013/1015, and Adrian's Watch | the Conduit Lift |
| Wellspring | the bell `(549,66,285)` | Prosperity (a nether star, `cavern:prosperity`) | ring it carrying all three | the win: PROSPERITY title, `story_won` |

**The safeguards (2026-11-13, `adventure/safeguards/`, cavern:build70).**
The book's three safeguards, as things that were there; nobody from the
book stands anywhere. In the Assembly Plant four benches carry nameplates
(L. VEY water filters, S. ANIK research, J. ORR compute, R. OKAFOR
engineer, Astra) and each button gives one part (Filter Cartridge, Field
Notes, Logic Core, Drive Coupling). The Seal's housing, where the
Schematic's vault stood, takes the four and the watch (the fifth socket)
and gives the Maker's Seal. On the summit the founders' bench is three
plinths (A. PHANTUM copper, L. VEYRA silver, M. VALE steel); the Covenant's
housing, where the Conduit's vault stood, takes the three bands and the
watch. Benches, plinths and the key hook give again to whoever does not
carry what they give, so nothing is lost for good; the housings say what is
missing. Bi11bot's button gives a spare watch to anyone who had the kit and
lost it. The old Schematic and Conduit still count (story:carries_seal,
story:carries_covenant) for players who already hold them. The Lift Pass is
gone: Odalys no longer sells it and nothing asks for it. Holding the Measure
at Keel's dry outlet reads "reported 62%, delivered 18%"; the Site 6 record
board says 62% and the pipe 18%. Gates: transit:tick (refused_seal,
refused_covenant), story:bell_press. Predicates: story:carries_*.

## The water gauge (2026-11-13, `adventure/gauge/`)

The Halyard Water Board's gauge sits on Keel's supply main in the hollow
under Halyard's Keel-side edge (dial face x -31, z 104..112, y 82..90),
reading 62% (the Water Board's figure; since 2026-11-13, before that full), facing the top of the Fuel Works tank, where Adrian's
Spyglass waits (story:tank_top). The main is dry: it drops down the basin's
cliff to an empty trough and cauldron on Keel's floor `(-44,68,108)`. Walk
down it into Keel, never up. Protected (yawp `gauge`). Halyard itself is
unchanged.

## The underground set (2026-11-04)

South of Keel and Freetown, deep in the rock, three caverns on one long
walk. From the waterworks gallery (the descent from the root chamber's pool),
a narrow root way breaks off the south wall at `(-40,-16,184)` and winds 226
blocks down to **the Root Cathedral** `(-200..-120, z 290..360)`: a nave of
roots on catenary arches, a taproot in a glowing spring at the crossing. Its
east door leads by the company cut (152 blocks of tiled deepslate, soul
lanterns) to **the Hoard** `(0..90, z 300..360)`: the Company's reservoir,
columns in still black water, the walk at y -38, one shaft of daylight on the
gauge under the central dome. The old pipe (149 blocks, copper-lined) goes on
to **the Undercity** `(200..295, z 330..407)`: people living in the
abandoned pipes, stalls on the trunk main, the square round the Great Valve.
The miners' crawl (110 blocks) climbs out of its north door into the Glitter
Drop hall's south wall `(188,-50,282)`. The caverns are protected (yawp
`rootcathedral`, `hoard`, `undercity`); briefs in each `adventure/` folder.

**Revised 2026-11-05.** The tunnels are rebuilt 3 wide and 4 high on smooth
curves, and the story of each passage is told in its blocks
(`adventure/undertunnels/STORY.md`); the caverns stay quiet. The Undercity is
cut back to a few main blocks, the Root Cathedral opened up, its spring raised
to y -42. A fifth passage, the keeper's way, leaves the Hoard by the back of
the gauge house `(44..46, z 338..359)` and runs south to **the Aquarium**
`(-5..95, z 410..505)`: one great room cut inside living water, glass between
rock ribs, fish and glow squid beyond, terraces round a gold shrine over a
spring. Its door is in the north wall at `(45,-38,410)`. Protected as yawp
`aquarium`.

**The Watcher's Hall (2026-11-12).** A 52-block spur leaves the company cut's
side wall at `(-71..-69, -39, 332)` and curves to **the Watcher's Hall**
`(-93..-37, z 384..444)`, a stepped cavern in bands of pale sandstone, red
sandstone and brown terracotta. In the middle stands one bust, 38 tall, on
a blackstone plinth in a dry sunk basin. She wears an egg-shaped chainmail cap
of iron with a round rosette and a fringe of chain at the shoulders, and she
faces the Hoard and its reservoir. Four glass-capped shafts from the badlands
light only her; a thin thread of hidden light marks the route. The spur's
last stretch is dressed sandstone with six empty cup niches and a dry
cauldron. A stair inside the entry wall climbs to a ledge at y -15
`(-75..-51, z 384..386)`, level with her face. No signs, no text. Protected
as yawp `watcher`, `watcherspur`, `watcherspur2`; brief and generator in
`adventure/watcher/`.

## Traversal (sandbox)

The original CB teleports are replaced by free `transit` pads: Halyard
lift <-> Oasis summit, the service
lift (pump room <-> Halyard plant), Freetown <-> Oasis lift, the
CONDUIT LIFT (summit <-> water main) and the KEEL LIFT (Wellspring ->
Bi11bot's room, the spawn). Refused pads step the player back off the pad; the
Site 6 service lift refuses without the Measure. There are no carts. **The way down from Keel is the Waterworks drop
(2026-10-08); the lift house shaft is plugged (cavern:build44)** and the old
route below is an unreachable ruin: from the lift house, stairs down the old shaft, then a ramp
(3 wide, half-block steps, lanterns, 184 blocks) to the top of the old
branch tunnel, which bursts out of the wall high over the Hall; stairs
with railings run down the old trestle to the floor (cavern:build42). The
same way leads home. The old long flat tunnel to Site 6 is sealed where
the ramp leaves it; Site 6 is reached from the Hall by the old chute
(stairs now) or the cavern stair. At the Hall's floor two signs point
to the Salt Works and Freetown. The Salt Works line shared the shaft and
is closed: bars at the top, a wall between the old tracks, glass where
they part (z 129..132), beside the ramp's start, that can be broken. The old ore line is retired
and its ramp by Adrian's house sealed. From Site 6 and the Hall the
Salt Works and Freetown are on foot: the Hall's junction sign points to
both, and the Freetown tunnel (which gravel had closed) is reopened and
roofed in tuff (cavern:build39).

## Investigating a world save

`tools/world-tools/` has stdlib-only NBT/region scanners (find command
blocks, signs, blocks at coordinates, render map slices) — that is how
this gazetteer was built and verified. Two live-server gotchas: RCON
`execute if block` is flaky (verify with `data get block`), and the
packs a save actually has enabled can drift from what you expect (check
`datapack list` before assuming).
