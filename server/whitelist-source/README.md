# whitelist-source/

Host-managed whitelist for the compose Minecraft services. Put a
`whitelist.json` here (gitignored — player names/UUIDs stay out of git)
and the entrypoint copies it into the game dir on every boot; it is the
authoritative membership list across restarts.

Enable enforcement with `WHITE_LIST=true` (and optionally
`ENFORCE_WHITELIST=true` to kick non-listed players on reload) on the
service — defaults are `false`, matching the server's historical behavior.

Format (standard Minecraft):

```json
[
  { "uuid": "00000000-0000-0000-0000-000000000000", "name": "PlayerName" }
]
```

**The easy path is `minecraft/tools/whitelist.py` — no restart, both
directions kept in sync:**

```bash
python3 minecraft/tools/whitelist.py add <name>     # live add + syncs this file
python3 minecraft/tools/whitelist.py remove <name>  # live remove + syncs this file
python3 minecraft/tools/whitelist.py push           # apply a hand-edit live
python3 minecraft/tools/whitelist.py list
```

Defaults target the exploration instance (loopback RCON :25567); pass
`--container evoke-infra-minecraft-1 --port 25575` for the gameplay stack.

Why `add` beats hand-editing: this stack runs `online-mode=false`
(Geyser/Floodgate), so UUIDs are *offline* UUIDs, not Mojang ones — the
server computes the right one on `whitelist add` (names are lowercased,
Bedrock players arrive with Floodgate-prefixed names), and the tool pulls
the resulting entry back into this file so it survives restarts.
