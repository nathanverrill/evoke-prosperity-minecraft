# The world API

A signed HTTP API inside the server (`evoke-worldapi`, built from
`worldapi/`) and an MCP server that turns it into tools
(`tools/worldapi-mcp/server.py`). It replaces RCON for building and
checking: one call reads a whole box of blocks, writes are journaled and can
be undone, chunks load as a request needs them, and it keeps working while
the server is paused for being empty.

Builds still live in git as generators, datapack functions and structure
files. The API applies and checks them; it does not replace them.

## Turning it on

The mod is off unless `WORLDAPI_KEY` is set (32+ characters; make one with
`openssl rand -hex 32`). `server/entrypoint.sh` then adds
`server/mods-optional/evoke-worldapi-1.0.0.jar` to the classpath.

| Setting | Default | |
|---|---|---|
| `WORLDAPI_KEY` | unset (off) | the shared secret; never sent over the wire |
| `WORLDAPI_BIND` | `127.0.0.1` | `compose.yml` sets `0.0.0.0` inside the container and publishes the port on the machine's loopback only |
| `WORLDAPI_PORT` | `8765` | |
| `WORLDAPI_COMMANDS` | see below | comma-separated command prefixes `/v1/run` accepts |

Locally:

```sh
export WORLDAPI_KEY=$(openssl rand -hex 32)
EULA=true docker compose up -d --build        # API on 127.0.0.1:8765
WORLDAPI_URL=http://127.0.0.1:8765 python3 tools/worldapi-mcp/selftest.py   # throwaway worlds only
```

On a host without loopback access (a managed host), give it its own port
and keep the key out of the repo. Without TLS the traffic is readable but
cannot be forged or replayed; put it behind TLS if what it carries matters.

## Security

- Every request carries `X-Worldapi-Time` (unix seconds), `X-Worldapi-Nonce`
  (16-64 random hex chars) and `X-Worldapi-Signature`: hex HMAC-SHA256 with
  the key over `time\nnonce\nMETHOD\npath\nbody`.
- More than 60 s of clock skew, a reused nonce, a missing header or a bad
  signature: 401.
- `/v1/run` accepts only commands starting with an allowed prefix. Default:
  `function `, `place template `, `list`, `save-all`, `tp `, `data get `,
  `forceload query`, `time query`, `gamerule `, `execute if `, `yawp `.
  There is no general command access: no `op`, `stop`, `fill` or `setblock`
  (writes go through `/v1/set`, which journals them).
- Writes never replace a block entity (chest, sign, barrel, vault ...)
  unless the request sets `allow_block_entities`, because block entity
  contents are not journaled and undo cannot bring them back.

## Endpoints

| | Body | Returns |
|---|---|---|
| `GET /v1/status` | | version, tick, players (name, dim, pos, game mode), dims |
| `POST /v1/blocks` | `{dim, from:[x,y,z], to:[x,y,z]}` (up to 262,144 cells) | `palette` of block states and `cells`, one palette index per cell, ordered y, then z, then x |
| `POST /v1/set` | `{dim, fills:[{from,to,state}], cells:[[x,y,z,state]], label, updates, dry_run, allow_block_entities}` | `changed`, `unchanged`, `journal` |
| `POST /v1/undo` | `{journal}` | puts back what that write replaced; a journal undoes once |
| `GET /v1/journals` | | the 50 most recent journals |
| `POST /v1/place` | `{id, pos, rotation, mirror, dim}` | places a structure template, journaled like a write |
| `POST /v1/run` | `{command, load:{from,to}}` | the command's output lines; `load` loads the chunks it needs first |

Fills apply before cells, and a later write to a cell wins. `updates`
false (the default) places without neighbour updates or item drops, like a
careful `fill`; true behaves like a player placing. Journals are gzipped
JSON in `worldapi-journal/` in the server directory, so they survive
restarts.

Every world operation runs on the server thread, so it is safe with players
on. A request loads the chunks it touches; nothing needs force-loading.

## MCP

`.mcp.json` registers the server as `minecraft-world` for Claude Code,
reading `WORLDAPI_URL` and `WORLDAPI_KEY` from the environment. Tools:
`world_status`, `read_blocks` (with a `summary` count mode),
`set_blocks`, `undo`, `list_journals`, `place_structure`,
`run_command`. `server.py` also works as a library for scripts:
`call(method, path, body)` and `decode_blocks(reply)`.

## Building the mod

The build needs JDK 25 and Gradle 9.7.1; with Docker:

```sh
cd worldapi
docker run --rm -v "$PWD":/w -v worldapi-gradle:/home/gradle/.gradle -w /w \
  gradle:9.7.1-jdk25 gradle --no-daemon build
cp build/libs/evoke-worldapi-1.0.0.jar ../server/mods-optional/
```

## Checked

`tools/worldapi-mcp/selftest.py` against a throwaway local world
(2026-11-12): 28 of 28 checks pass, covering signatures, replay and
staleness, read, dry run, write, read-back of block states, refusals,
journal and undo, block-entity protection, the command allow-list,
structure placement and its undo, and loading an unloaded chunk for a
command. Reads, writes and undo also worked with the server paused (0
ticks over 5 s). Not yet run against the live world or a managed host.
