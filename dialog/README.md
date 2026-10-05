# evoke-dialog

The Basin's NPCs: what they say, and the chat channel they say it through.
Built here, deployed as `minecraft/server/mods/evoke-dialog-1.0.0.jar`.

`./gradlew build` produces `build/libs/evoke-dialog-1.0.0.jar`. Copy that over
the one in `minecraft/server/mods/` and rebuild the `minecraft` service — the
Dockerfile copies it in, so nothing picks it up without a rebuild.

## What it does to chat

It registers `ServerMessageEvents.ALLOW_CHAT_MESSAGE` and returns **false on
every path**, so no chat message is ever broadcast player-to-player. The text
is not discarded, though — it is the input that drives NPC dialogue:

- `@name ...` addresses that NPC by name.
- Anything else, while standing within an NPC's range, addresses the nearest one.
- Anything else otherwise is refused in-narrative ("Open comms are down out
  here -- have been since the old towers went dark").

Two consequences worth knowing before touching this:

- **Do not register a second unconditional deny on ALLOW_CHAT_MESSAGE.** These
  events short-circuit on the first listener returning false, so another
  blanket handler can pre-empt this one, silence every NPC, and take the
  "Talk to Billbot" quest with it. `evoke-monitor` deliberately registers only
  ALLOW_COMMAND_MESSAGE, which is the half this mod does not cover (`/msg`,
  `/tell`, `/w`, `/me`, `/teammsg`).
- Chat being blocked is **not** the same as chat being unused. Removing this
  mod does not leave chat disabled; it leaves chat open.

## Where the lines come from

NPC lines are served by the platform (`/api/npc-lines`) and refreshed on a
timer, so editing what an NPC says is a database row, not a rebuild. `npcs.json`
is the offline fallback for who exists and where they stand; `/api/npc-roster`
is the live source (see `docs/minecraft/MINECRAFT_INTEGRATION.md`).

## Version lock

`gradle.properties` pins Minecraft 1.21.11 and its yarn mappings, matching
`evoke-monitor` and the server image. Geyser is locked to the same Minecraft
version, so these move together or not at all.
