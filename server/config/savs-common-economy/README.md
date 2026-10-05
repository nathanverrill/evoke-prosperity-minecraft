# savs-common-economy config — the Keel sign shops

The shop kiosks in Keel (train tickets, pickaxes, food) are **not broken
world building**. They are real, physically present, and registered here —
they just aren't wired up on the live server, because this config never got
deployed alongside the mod.

## What's actually true on the live server (verified 2026-07-29, over RCON)

| Probe | Result | Meaning |
|---|---|---|
| `bal spicy_farkel` | `spicy_farkel's balance: $10` | the mod **is installed and running** |
| `baltop` | real balances — Ferdaille $1000, hailey_looney $1000 … | it's tracking real player money |
| `shop` | `Unknown or incomplete command` | **chest shops are not registered** |
| `pay`, `setbal`, `eco` | unknown | only the balance half is active |

`$10` is not a coincidence: it's exactly `config.json`'s `defaultBalance`.
So the deployed jar is this mod, running with a default/empty config —
`enableChestShops` is true here but there are no shops registered for it to
enable.

That is why `minecraft/bridge/bridge.py` grew `/trigger sellCoal` and
`/trigger buyTicket`: with the signs dead, the train's paper ticket had no
source at all. Its own comment says as much — "until the mod is restored,
this loop is Alpha's factory". The mod was never the missing piece; this
file was.

## What `shops.json` registers

24 shops. The ones that matter for the Keel → Halyard progression:

| Chest | Item | Role |
|---|---|---|
| `-137, 67, 101` and `-137, 67, 114` | `minecraft:paper` | the **$100 train ticket** the gate at `(-137,65,108)` consumes |
| `-63, 66, 200` | `wooden_pickaxe` | tool store, $5 |
| `-62, 66, 200` | `stone_pickaxe` | $10 |
| `-61, 66, 200` | `iron_pickaxe` | $15 |
| `-60, 66, 200` | `iron_helmet` | |
| `-92/-90, 65, 131–137` | apple, golden carrot, cooked beef, cooked rabbit | the food shops |

These coordinates match the kiosks the `restored_shops` datapack physically
re-placed, because both came from the same `true_oasis` lineage. Nothing
needs moving; the blocks are already in the right places.

## Deploying it

Requires Apex panel access — RCON cannot write files, so this can't be done
from the app side.

1. Upload `shops.json` and `config.json` to `config/savs-common-economy/`
   on the server.
2. Restart. (Config is read at boot; a `/reload` won't pick it up.)
3. Verify: `shop` should become a known command, and standing at
   `-137, 67, 113` should offer paper for $100.

**Version note:** the jar in
`cu-internship/Snapshot of Mods Used/Server/mods/savs-common-economy-1.5.1-1.21.10.jar`
declares `minecraft: ~1.21.10`, and the live server runs 1.21.11 — inside
that range, so it should load, but confirm after restart rather than
assuming. The jar itself is 17MB and third-party, so it is deliberately not
committed here; only the config is.

## After it works, revisit the bridge

`/trigger sellCoal` and `/trigger buyTicket` become redundant once the real
shops work — and worse, they'd be a **second, parallel** way to buy a ticket
at a different price (the bridge charges 100, matching the booth, but sells
coal at $1 flat where the mines' own Admin Shop sign says $1.0 and the
`mr2wei` sign says $0.5). Decide then whether to retire the triggers or keep
them as the "works without the mod" fallback they were written to be.
