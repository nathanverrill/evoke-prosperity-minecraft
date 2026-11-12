# MINECRAFT_UNPORTED_CONTENT.md — CEO reveal, plots, and CU-parity gaps

**Status of this doc:** findings verified 2026-08-07 by decoding the CU
snapshots directly (yawp NBT, region scans with
`minecraft/tools/world-tools/`), not inferred from other docs. Supersedes
this doc's earlier draft, which guessed the plot system needed a
permissions/DB layer — the evidence below shows the CU baseline had none.

---

## 1. Which CU snapshot to treat as the deliverable

All three `~/evoke-prosperity-files/minecraft/servers/*/true_oasis/` saves
are the **same build at different points in time**:

| Snapshot | Save date | Player files | Datapacks | Verdict |
|---|---|---|---|---|
| `wil_unmodded` | Jul 8 | 126 | 4 | **Best "what did CU deliver" reference** — latest, most-played; Mob Gauntlet + crafting-factory remains recovered from here |
| `playtest` | Jun–Jul | 9 | 4 | Byte-identical datapacks and yawp data to wil_unmodded; earlier player state |
| `water_is_life` | Feb–Apr | 38 | **none** | The stripped fork the live server descends from |

(`MINECRAFT_GAME_REFERENCE.md` §2 calls `playtest` "most complete" — for
datapacks and protection config the two are identical; wil_unmodded is
simply the later snapshot of the same thing.)

---

## 2. The plot/building system: what CU actually shipped (verified)

Decoded `data/yawp/minecraft_overworld.dat` from both complete snapshots
(identical in both):

- **Exactly one protected region exists**: `keel`, cuboid
  `(-214,0,27)→(32,255,306)` — Keel town + the Halyard plaza — with
  `break-blocks: Denied` and `access-container: Denied`. Owner: `mr2wei`
  (a CU intern). Priority 10, no other flags.
- **No per-player or per-team plot regions. None. Ever.** There is no
  plots plugin in the mod set (yawp + worldedit are the only
  protection/editing mods; worldedit is admin tooling).
- The "Plots for Oasis" area at `(756,131,-367)`: a full scan of its
  region file (`r.1.-1.mca`) in wil_unmodded found **zero signs, zero
  command blocks, zero mechanics** (scanner sanity-checked against
  `r.0.-1.mca`: 102 hits). It is raw terrain that an admin tphub sign
  pointed at.

**So "build on your own plot" as delivered =** survival-mode building
anywhere outside the one protected town cuboid, with the Oasis plots land
as suggested (undeveloped) free ground. No claiming, no permissions, no
extra plugin required — then or now.

**Current build parity:** the live `basin_qol` datapack enforces the same
cuboid by gamemode flip (adventure in town, survival outside). Building
parity is **done**, with one exception — container denial (§3).

### If plots should become a real progression payoff (variants, pick one)

Any of these can be prototyped on an **exploration-mode copy** of the
world (`MINECRAFT_GAME_REFERENCE.md` §11) without touching the live
gameplay server.

1. **Terrain-only, zero code** — build out the plots area visually
   (paths, plot markers, welcome signage, a tphub/lift route). Building
   stays open to anyone who reaches Oasis. Closest to CU intent, cheapest.
2. **Team plots via the `basin_qol` pattern** — per-team cuboids in the
   existing gamemode-enforcement datapack; team membership mirrored from
   Postgres by the bridge. No new mod; fits the current architecture.
3. **Re-add yawp** — real region protection incl. container denial (also
   closes §3), at the cost of a mod dependency to maintain against
   1.21.11 and manual/RCON region admin.
4. **Bridge-enforced plots** — the bridge watches placement positions for
   linked players and reverts violations. Weakest enforcement; a web map
   of team builds falls out naturally.

---

## 3. Container denial in town — a real gap, keep the CU behavior

CU's yawp `keel` region denied `access-container` throughout town. The
live replacement (`basin_qol` adventure mode) does **not** replicate this:
vanilla adventure mode still opens chests.

**Why it matters:** the town cuboid contains chest-backed shop
infrastructure — Benjamin's tool store chests `(-63..-60,66,200)`, the
Keel food buyers `(-92..-90,65,131-137)`, the train ticket booths
`(-137,67,113/102)`, the Name Tag shop `(32,93,56-57)`. An openable stock
chest lets a player bypass the sign-shop economy (or at minimum rummage
in town containers the design kept closed).

**Severity depends on shop type — verify before fixing:** savs
`[Admin Shop]` signs have infinite stock and may not draw from the chest
at all, in which case the chests are cosmetic/empty and the exposure is
mostly immersion, not theft. Check with RCON
`data get block <x> <y> <z> Items` on each shop chest before choosing a
fix.

### Fix variants

1. **Vanilla `lock` component on shop chests** — one-time RCON
   `data merge block` per chest; no mod, no datapack. Verify first that
   (a) savs sign-shop transactions still work against a locked chest
   (the mod transacts server-side, but confirm live), and (b) the
   **donation bin `(-149,65,166)` is excluded** — the Kindness badge
   requires players to open it.
2. **Re-add yawp** (same as §2 variant 3) — restores the exact CU flag,
   brings the mod dependency back.
3. **Accept the gap** — only defensible if every town chest verifies as
   an empty/admin-shop cosmetic.

Recommendation: variant 1 after live verification; it restores the CU
behavior with zero new dependencies.

---

## 4. Full-arc playability check (as of cutover 2026-08-04)

Can a player play the experience as designed — work for money, buy the
ticket, fight, advance? **Yes.** The full arc in
`MINECRAFT_GAME_REFERENCE.md` §12 is live end-to-end:

- **Keel labor loop** — free iron pickaxe at the worker station →
  pickaxe-gated mines lift → randomized room → mine coal → sell at
  `[Admin Shop] Coal` signs or `/trigger sellCoal` ($1/coal) → save $100
  → paper ticket (booth or `/trigger buyTicket`) → train consumes it →
  Halyard.
- **Halyard strategy tier** — XP-time crafting factory (60-level entry,
  drain, eject), conveyor + emerald villager trades + sell shops; solo
  Mob Arena (5 waves) and co-op Mob Gauntlet (7 waves) with drop buyers;
  rent machine with compounding late fees; 500 scoreboard-money or $1000
  → Name Tag credential.
- **Oasis arrival** — lift consumes the Name Tag → tp to
  `(57,149,1095)` → one-time $100 stipend. Content past the overlook is
  the remaining build-out (plots §2, CEO §5).

**Known economy loopholes (documented, not blockers):**

| Loophole | Where documented |
|---|---|
| `/withdraw 1` mints paper = free train ticket | GAME_REFERENCE §4 (patch idea: named-item ticket) |
| `/trigger claimReward` +100 money, infinitely repeatable (unadvertised) | GAME_REFERENCE §5/§14 |
| Town shop chests openable (this doc §3) | new |

**Compliance-driven deltas from CU (all intentional, all in place):**
ThirdBrain LLM chat removed → staged `npc_lines` via `GET /api/npc-lines`
(DB-editable, ~5min refresh) + web B1llBot behind the LiteLLM guardrail
chain; **all** player-to-player chat blocked by the billbot mod
(`/trigger` + tellraw are the only channels); NPC dialogue is API-driven,
not hardcoded in command blocks.

**One caveat:** the full real-Brightspace learner walkthrough on the new
live stack is still the unchecked cutover-verification item (needs a
human login) — that's the web leg, not the in-game arc.

---

## 5. The CEO reveal & the "Water Is Life" ending — BUILT in the CU world

**Correction (2026-08-07, supersedes every earlier claim including this
doc's own):** the CEO reveal is **not** two stray test commands, and it
is **not** new construction. A full region-by-region scan of
`cu-internship/true_oasis` (the delivered artifact) found the complete,
built ending chain. Earlier scans missed it because they grep-filtered
for `alpha|ceo` — beats like "This is MY office" never matched. This is
**recovery work**, same class as the shops/Gauntlet ports.

### The built ending chain (all coordinates verified in the deliverable)

1. **The dam** — real dam works above original Keel: stone-brick
   structure with an **iron-block gate at `(-55..-48,108-109,51-55)`**
   holding back **actual water blocks** (verified with `block_at`; in
   the delivered snapshot the gate is already opened from a CU
   playthrough — water stands where iron was).
2. **Dam-office hook** (mirror town, `(631-642,134-138,84-135)`):
   *"You want to know more about how the dam works? Ill take you to the
   office!"* → tp `(123,67,-125)`.
3. **The CEO office corridor** (`(123-141,63-68,-151..-125)`, sign
   `CEO OFFICE | Alex | Dynamic` at `(138,68,-137)`) — a staged
   walk-through memory sequence: *"Woah! How did I get here?"* → *"Wait
   a minute, it's all coming back to me now!"* → *"Is this the Alpha
   Dynamics headquarters?"* → *"I used to walk these halls everyday!"*
   → *"It feels familiar for some reason..."* → *"This is MY office"* →
   *"I am the CEO of Alpha Dynamics...."* → *"I have to do something"*
   → tp `(97,137,1036)` (Oasis).
4. **The choice room** (Oasis, `(97-106,133-139,1030-1039)`): two signs
   — **"Change nothing"** → tp `(-10,81,193)` back to old Keel,
   unchanged world; **"Change everything"** → tp `(634,65,294)` into
   the mirror town. (The billbot prompt's "lit control labeled Alpha
   Efficient Factories Plan" shipped as this binary sign choice.)
5. **The payoff** (mirror town): *"Player X has learned that Water Is
   Life!"* broadcast, a commemorative gold **"Water Is Life"** sign
   item, "Follow the path" signage, ending narration (*"Thanks to the
   help of a hopeful adventurer and the cooperation between those above
   the earth and those who control..."*), `money=100` grant, and the
   dam-gate opener: `/fill -55 109 51 -48 108 55 air replace
   minecraft:iron_block` — **literal water-on**: the gate dissolves and
   the reservoir flows into original Keel.

### The mirror town = the post-game/reformed world

The Keel+Halyard duplicate at ~+648x is not a copy for testing — it is
the **"Change everything" destination**: the world after reform. That is
why the admin tphub labels it "halyard (post game)". It carries its own
duplicated rent/factory machinery plus the ending celebration content.

### Port status

None of chain 2–5 exists in the live `water_is_life` lineage (the
GAME_REFERENCE §10 diff's item 9). Porting it is the same
structure-export + datapack pattern used for `restored_shops` /
`mob_gauntlet` — with the compliance-era deltas: the corridor's `say`
beats become datapack `tellraw`s, and the dam/choice state should land
in a scoreboard so the web side can observe it.

---

## 6. Related sources

- `MINECRAFT_GAME_REFERENCE.md` — §2 world lineage, §5 mechanics, §12
  full arc, §13 gazetteer
- `docs/design/GAME_DESIGN.md` — Mission 12 "Network Node" capstone (the
  web-side framing for team builds)
- `~/evoke-prosperity-files/cu-internship/All NPC and World Prompts/` —
  billbot main prompt (CEO canon), zone-oasis prompt, per-zone
  teaching-focus docs
- `~/evoke-prosperity-files/minecraft/servers/wil_unmodded/true_oasis/`
  — the reference snapshot (yawp data: `data/yawp/minecraft_overworld.dat`)
- `docs/GAPS.md` — port-status history
