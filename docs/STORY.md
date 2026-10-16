# Story text: where to change it

The story is words on top of places. Change the words here; the mechanics
do not read them, so a rewrite is a text edit plus `/reload`.

| Beat | Text lives in |
|---|---|
| Bi11bot's greeting (the simulation, the Measure, a lantern, the way down) and his kit (story:gift) | `server/datapacks/story/data/story/function/script/bi11bot.mcfunction` |
| Bi11bot's repeat lines, Vinnie, every other NPC | `adventure/npc_talk/lines.json`, then `python3 adventure/npc_talk/generate.py` |
| Adrian's Pickaxe (Vinnie's first trade: price, name, lore, enchantments) | `lines.json`, `bouncer.trades[0]` |
| The back room's chest (pawn-ticket lore on each item) | `cavern/loot_table/lost_things.json` |
| Station books (office, funnel, Freetown, plant, valve, lift, bell) | `story/function/book/*.mcfunction` |
| Explorer's Guide and starting emeralds | `story/function/give_journal.mcfunction` |

The world is a simulation of the Keel Alex explored; the player is never Alex,
and nothing is written in Adrian's voice. Every player spawns in Bi11bot's room.
Bi11bot never moves; he greets each player once (on walking up or his button):
the simulation, the quest (the Measure, hidden deep under Keel), take a
lantern, the way down is in the back room of Vinnie's Last Chance. He gives
each player the same kit once (story:gift): 64 emeralds for the market,
Adrian's Watch (hold and crouch: back to his room) and one key, for the
Measure's vault. Adrian's study upstairs gives its gear the first time each
player walks in (story:study). There is no debt in the simulation. Nothing is
locked and nothing looks different to the first player than to the tenth:
every door is an archway, rewards meant once per player are vanilla vaults or
once-per-player gifts, and no line depends on what other players have done.
Vinnie's Last Chance is never called a pawn shop either; the ticket numbers on
the back room's things say it. Player text never says "casino" or "bar". Vinnie calls the place "the Last
Chance"; everyone else (Bi11bot, the other NPCs, the books) says "Vinnie's Last
Chance". Text that sends a player to Vinnie's trades says how: tap or right-click him. (The tables, counter and marquee are
blocks in `adventure/opening/` and `adventure/casino/`.)
