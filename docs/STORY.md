# Story text: where to change it

The story is words on top of places. Change the words here; the mechanics
do not read them, so a rewrite is a text edit plus `/reload`.

| Beat | Text lives in |
|---|---|
| Bi11bot wakes (the debt, the quarry, the Measure) | `server/datapacks/story/data/story/function/script/bi11bot.mcfunction` |
| Bi11bot's repeat lines, Vinnie, every other NPC | `adventure/npc_talk/lines.json`, then `python3 adventure/npc_talk/generate.py` |
| Adrian's Debt (Vinnie's trade: price, name, lore) | `lines.json`, `bouncer.trades[0]` |
| Entering the back office (Adrian's pickaxe) | `story/function/script/office_find.mcfunction` |
| Station books (office, funnel, Freetown, plant, valve, lift, bell) | `story/function/book/*.mcfunction` |
| The quarry (ore, refill) | `adventure/quarry/refill.py`, not story text |
| Explorer's Guide and starting emeralds | `story/function/give_journal.mcfunction` |

Nothing is enforced between Bi11bot and the office: the debt is a reason
to mine and sell, not a lock. The office opens whether or not the debt is
paid. The free pickaxe is in the chest by Bi11bot (`story/function/tick.mcfunction`). "The Last Chance" and "casino" appear only in text, so the building
can become something else by editing these files (the slot machines,
bar and marquee are blocks in `adventure/opening/`).
