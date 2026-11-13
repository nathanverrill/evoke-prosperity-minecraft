# The one custom mod

`evoke-monitor` (built from `monitor/`, single Java file) is the only
custom code on the server, and it does exactly one job: **zero
free-text, fail closed**, for a child audience. Unconditional, no
configuration, no network. Ops are exempt so admin work stays possible.

| Vector | Behavior |
|---|---|
| public chat | silently denied |
| `/msg` `/tell` `/w` `/me` `/teammsg` | denied with an action-bar nudge |
| sign placement and sign editing | denied (any sign or hanging sign) |
| book & quill | never opens; READING written books stays allowed (the journal depends on it) |
| anvils | use denied entirely (the rename field is a text box) |
| console / RCON | unaffected — server announcements and story broadcasts still land |

NPC dialogue is NOT a mod anymore: the `npc_talk` datapack gives every
character a physical button (press → greeting once, then rotating
canned lines, all tellraw from functions). Authoring source is
`adventure/npc_talk/lines.json`; `generate.py` there emits the pack.
The old `evoke-dialog` mod is retired; its source is in this repo's
history (`6d8d7d0`).

## The optional world API

`evoke-worldapi` (built from `worldapi/`) is a signed HTTP API for reading
and writing the world, with an MCP server in `tools/worldapi-mcp/`. It loads
only when `WORLDAPI_KEY` is set. See [WORLDAPI.md](WORLDAPI.md).

## The optional reporter

`evoke-reporter` (built from `reporter/`, single Java file) reports raw
facts to an EVOKE platform: score changes, region entries, joins and
leaves. It knows nothing about quests; the platform decides what a fact
means. What to watch comes from the platform
(`GET /api/minecraft/monitor-config`), and facts go to
`POST /api/minecraft/observations`, both with the `X-Monitor-Key` header.

It is off unless a deployment turns it on. `server/entrypoint.sh` puts
`server/mods-optional/evoke-reporter-1.0.0.jar` on the classpath only
when both of these are set; otherwise the jar never loads and the server
talks to no platform:

| Setting | Value |
|---|---|
| `EVOKE_API_URL` | the platform's base URL, e.g. `http://host.docker.internal:18000` for a platform on the same machine |
| `EVOKE_MONITOR_KEY` | the same secret as the platform's `MINECRAFT_MONITOR_KEY` |

It never touches chat or free text; that stays `evoke-monitor`'s job,
unconditionally. Rebuild after changes: `gradle build` in `reporter/`
(Java 25), copy the jar into `server/mods-optional/`.

Rebuild after changes: `./gradlew build` in `monitor/` (Java 25,
Mojang names — 26.1+ ships unobfuscated), copy the jar into
`server/mods/`. 26.2 note: permission levels became a Permission set —
`player.permissions().hasPermission(Permissions.COMMANDS_GAMEMASTER)`
is the old "level 2".
