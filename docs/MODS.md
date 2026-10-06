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
The old `evoke-dialog` mod is retired (the platform-connected variant
lives on only in the evoke-prosperity repo).

Rebuild after changes: `./gradlew build` in `monitor/` (Java 25,
Mojang names — 26.1+ ships unobfuscated), copy the jar into
`server/mods/`. 26.2 note: permission levels became a Permission set —
`player.permissions().hasPermission(Permissions.COMMANDS_GAMEMASTER)`
is the old "level 2".
