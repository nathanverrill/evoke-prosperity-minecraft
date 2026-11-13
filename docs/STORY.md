# Story text: where to change it

The story is words on top of places. Change the words here; the mechanics
do not read them, so a rewrite is a text edit plus `/reload`.

| Beat | Text lives in |
|---|---|
| Bi11bot's greeting (the simulation, the Measure, get ready and look around Keel first) and his kit (story:gift) | `server/datapacks/story/data/story/function/script/bi11bot.mcfunction` |
| Bi11bot's repeat lines, Vinnie, every other NPC | `adventure/npc_talk/lines.json`, then `python3 adventure/npc_talk/generate.py` |
| Adrian's Pickaxe (Vinnie's first trade: price, name, lore, enchantments) | `lines.json`, `bouncer.trades[0]` |
| The back room's chest (pawn-ticket lore on each item) | `cavern/loot_table/lost_things.json` |
| Station books (office, funnel, Freetown, plant, valve, lift, bell) | `story/function/book/*.mcfunction` |
| Explorer's Guide and starting emeralds | `story/function/give_journal.mcfunction` |
| The safeguards: bench and plinth nameplates, item names and lore, housing and lift messages | `adventure/safeguards/generate.py`, then run it |

The world is a simulation of the Keel Alex explored; the player is never Alex,
and nothing is written in Adrian's voice. Every player spawns in Bi11bot's room.
Bi11bot never moves; he greets each player once (on walking up or his button):
the simulation, the quest (the Measure, hidden deep under Keel), but first
get ready in Keel (Adrian's study, a lantern from the market) and look
around town. He does not point to the way down at first: Vinnie tells
whoever asks, and it is the fourth of Bi11bot's button tips (2026-11-13). He gives
each player the same kit once (story:gift): 64 emeralds for the market and
Adrian's Watch (hold and crouch: back to his room; an equation loops around
the case; it fills the Seal's fifth socket and turns the Covenant). The
Measure's key hangs in the Site 6 pump room (2026-11-13). Adrian's study upstairs gives its gear the first time each
player walks in (story:study); his spyglass and Night Eyes (three night
vision potions) are not there but on top of the Fuel Works tank, given the first time each player reaches the summit
(story:tank_top, 2026-11-13). Bi11bot's third tip names the tank. From there
the spyglass shows Halyard's water gauge reading full, and the dry main
under it that ends in Keel (adventure/gauge); the spyglass is plain
vanilla, nothing scripted on where it looks. There is no debt in the simulation. Nothing is
locked and nothing looks different to the first player than to the tenth:
every door is an archway, rewards meant once per player are vanilla vaults or
once-per-player gifts, and no line depends on what other players have done.
Vinnie's Last Chance is never called a pawn shop either; the ticket numbers on
the back room's things say it. Player text never says "casino" or "bar". Vinnie calls the place "the Last
Chance"; everyone else (Bi11bot, the other NPCs, the books) says "Vinnie's Last
Chance". Text that sends a player to Vinnie's trades says how: tap or right-click him. (The tables, counter and marquee are
blocks in `adventure/opening/` and `adventure/casino/`.)
