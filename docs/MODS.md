# The two custom mods

Both are small Fabric server-side mods (one Java file each), built with
the Gradle wrappers in `dialog/` and `monitor/`. The built jars are
**committed** in `server/mods/` because the server Dockerfile copies them
in rather than building them — after changing a mod, rebuild
(`./gradlew build`) and replace the jar there.

They are version-locked to the Minecraft version in the Dockerfile:
a Minecraft upgrade means rebuilding both against the new mappings.

## The chat policy they implement, together

Player-to-player chat is **off, by design**, for a school audience.
No application state, no network dependency and no config can turn it
back on — both halves are unconditional:

| Channel | Blocked by | How |
|---|---|---|
| Public chat | `evoke-dialog` | denies every chat message (`ALLOW_CHAT_MESSAGE`); the text instead addresses an NPC |
| `/msg` `/tell` `/w` `/me` `/teammsg` | `evoke-monitor` | denies every player-sent command message (`ALLOW_COMMAND_MESSAGE`); console and RCON keep theirs, so server announcements still land |

Two rules that have bitten before:

- **Removing evoke-dialog does not leave chat disabled — it leaves chat
  open.** The deny lives in the mod.
- **Never register a second unconditional deny on `ALLOW_CHAT_MESSAGE`.**
  These events short-circuit on the first listener returning false, so a
  blanket handler added elsewhere pre-empts dialog's and silences every
  NPC.

## evoke-dialog — chat becomes the NPC channel

Chat text is not thrown away: `@name ...` addresses a named NPC, any
other message addresses the nearest NPC in range, and a message with no
NPC nearby gets an in-narrative refusal. NPCs answer with **staged
lines** — pre-written text, rotated per player, with a one-time greeting.
There is no AI and no free text generation in the mod.

Where NPCs and lines come from:

- **Roster** (who exists, where they stand, their trigger range): the
  bundled `dialog/npcs.json` is the offline fallback, loaded first so
  the world always has NPCs.
- **Lines** (what they say): fetched over HTTP from
  `$EVOKE_API_URL/api/npc-lines`, refreshed every ~5 minutes. With no
  reachable URL, NPCs exist but stay silent — chat remains blocked
  either way (the deny does not depend on the fetch).

**Known gap for standalone use:** the committed jar's `EVOKE_API_URL`
default points at the old hosted platform, so an instance with no env
vars will poll a remote URL for lines. The planned fix is an offline
mode (config-file switch, lines servable from the bundled file) — see
the repo README's work items.

The mod also increments a `talked_<name>` scoreboard when an NPC speaks.
Harmless on its own.

## evoke-monitor — whisper-kill plus dormant extras

The command-message deny registers **first and unconditionally** — it is
a safety control and nothing can switch it off.

Everything else in the mod activates only when `EVOKE_MONITOR_KEY` is
set, and stays completely dormant otherwise (one log line, then
nothing): scoreboard/position observation reporting over HTTP, and an
`/evoke link` player command. **For a standalone server, leave the key
unset** — you get the whisper-kill and nothing else; the command does
not even get registered.

## NPC entities themselves

The mods do not spawn NPCs. The named villagers and the copper golem are
summoned by the `keel_npcs` / `keel_villager_pen` datapacks (idempotent
— safe across restarts), or already exist in a world save that ran those
packs before. Dialog only decides what happens when a player talks near
them.
