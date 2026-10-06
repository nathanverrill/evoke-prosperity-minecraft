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

**Standalone builds (2026-10-05):** both mods in this repo make ZERO
network calls and need zero configuration. The platform-connected
variants (API-refreshed NPC lines, scoreboard reporting, `/evoke
link`) live only in the `evoke-prosperity` repo's copies.

## evoke-dialog — chat becomes the NPC channel

Chat text is not thrown away: `@name ...` addresses a named NPC, any
other message addresses the nearest NPC in range, and a message with no
NPC nearby gets an in-narrative refusal. NPCs answer with **staged
lines** — pre-written text, rotated per player, with a one-time greeting.
There is no AI and no free text generation in the mod.

Where NPCs and lines come from — two JSON files, read once at server
start, nothing fetched from anywhere. **The world owns its words**:

- `<world>/npc/npcs.json` — who exists, where they stand, range.
- `<world>/npc/npc_lines.json` — one-time greeting plus a rotation
  per NPC (no back-to-back repeats).
- `config/billbot/` holds the same two files as fallback defaults for
  fresh worlds only.

Because the files live in the world save, dialogue travels inside
world snapshots, survives restarts, and is editable on any host with
no rebuild — change a file, restart. Absent files = silent NPCs; the
chat block never depends on any of this.

The mod also increments a `talked_<name>` scoreboard when an NPC speaks.
Harmless on its own.

## evoke-monitor — the whisper-kill, and only that

In this repo the mod is ~40 lines: the unconditional command-message
deny and its log line. No HTTP, no env vars, no `/evoke link`, nothing
to configure. (The platform repo's copy carries the reporting half.)

## NPC entities themselves

The mods do not spawn NPCs. The named villagers and the copper golem are
summoned by the `keel_npcs` / `keel_villager_pen` datapacks (idempotent
— safe across restarts), or already exist in a world save that ran those
packs before. Dialog only decides what happens when a player talks near
them.
