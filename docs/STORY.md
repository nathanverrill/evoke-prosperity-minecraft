# Story text: where to change it

The story is words on top of places. Change the words here; the mechanics
do not read them, so a rewrite is a text edit plus `/reload`.

| Beat | Text lives in |
|---|---|
| Bi11bot wakes (Alex's savings and patents, Vinnie, the Measure) | `server/datapacks/story/data/story/function/script/bi11bot.mcfunction` |
| Bi11bot's repeat lines, Vinnie, every other NPC | `adventure/npc_talk/lines.json`, then `python3 adventure/npc_talk/generate.py` |
| Adrian's Pickaxe (Vinnie's first trade: price, name, lore, enchantments) | `lines.json`, `bouncer.trades[0]` |
| The back room's chest (pawn-ticket lore on each item) | `cavern/loot_table/lost_things.json` |
| Station books (office, funnel, Freetown, plant, valve, lift, bell) | `story/function/book/*.mcfunction` |
| Explorer's Guide and starting emeralds | `story/function/give_journal.mcfunction` |

The player starts rich, to get them exploring fast: the simulation puts them
in Alex's place, so Alex's savings (a stack of emeralds) and three patents
(papers) wait in Alex's lockbox by Bi11bot, a vault that opens once per player
for one of the two keys Bi11bot gives when they walk up to him. Bi11bot sends them to Vinnie,
who sells Adrian's pickaxe (20 emeralds) and points them at Freetown and the
way up to Oasis. Nothing is locked, and nothing looks different to the first player than to the
tenth: every door is an archway but the iron one behind Adrian's bookshelf
(the way to Bi11bot, shut again by story:tick when nobody is near), rewards
meant once per player are vanilla vaults, and no line depends on what other
players have done. Bi11bot recognizes the player when they walk up; every
player starts with Alex's Watch.
Vinnie's Last Chance is never called a pawn shop either; the ticket numbers on
the back room's things say it. Player text never says "casino" or "bar". Vinnie calls the place "the Last
Chance"; everyone else (Bi11bot, the other NPCs, the books) says "Vinnie's Last
Chance". Text that sends a player to Vinnie's trades says how: tap or right-click him. (The tables, counter and marquee are
blocks in `adventure/opening/` and `adventure/casino/`.)
