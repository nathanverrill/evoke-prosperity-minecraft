"""Standalone Minecraft integration test harness.

Purely a dev tool for testing the Minecraft <-> EVOKE integration (account
linking, quest list, quest completion, live event stream) against the local
stack (`make up`) without going through Brightspace login.

Runs as its OWN container, its own Compose project (see docker-compose.yml
in this directory) -- not added to the stack. It attaches to the stack's
evoke-test_default network as an external system, the same way a second browser
tab or a debugging script would, and talks to three things that are
ALREADY running elsewhere:
  - the web app (proxied by service name "api:8000", so this harness
    reuses the real link-code / quest-submit / basin-archive logic instead
    of re-implementing it)
  - the live Postgres ("postgres:5432", read-only for quest completions,
    plus a "start fresh" delete for the selected test user only)
  - the live Redpanda/Kafka broker ("redpanda:29092") -- consumed
    read-only, as its own independent consumer group, so it never affects
    what evoke-minecraft-bridge or the main app itself have already
    consumed

Auth: evoke/auth_session.py signs the `evoke_session` cookie with
SESSION_SECRET (itsdangerous, salt "evoke-session-v1"). The running app
container has AUTH_PROVIDER=brightspace, which disables /api/dev-login --
but any route depending on get_current_user/require_self only checks the
cookie's signature, not how it was issued. Since this deployment's
SESSION_SECRET is still the published default
("dev-only-insecure-secret-change-me"), this harness mints the same cookie
itself for whichever test user you pick, which is exactly the "convenience
dev login" dev-login used to provide. If SESSION_SECRET has been overridden
for this deployment, pass the same value via the SESSION_SECRET env var
(see docker-compose.yml).

Run:
    docker compose -f minecraft/tools/test-harness/docker-compose.yml up -d --build

Then open http://localhost:8500
"""
import json
import os
import socket
import struct
import threading
from collections import deque

import psycopg2
import requests
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from itsdangerous import URLSafeTimedSerializer
from kafka import KafkaConsumer
from pydantic import BaseModel

APP_BASE = os.environ.get("EVOKE_APP_BASE", "http://api:8000")
DB_URL = os.environ.get(
    "EVOKE_DB_URL", "postgresql://evoke:devsecret123@postgres:5432/evoke"
)
REDPANDA_BROKER = os.environ.get("REDPANDA_BROKER", "redpanda:29092")
KAFKA_TOPICS = ["evoke-events", "minecraft-events"]
SESSION_SECRET = os.environ.get("SESSION_SECRET", "dev-only-insecure-secret-change-me")
SESSION_SALT = "evoke-session-v1"
HARNESS_PORT = int(os.environ.get("HARNESS_PORT", "8500"))

# Env names match minecraft/bridge/bridge.py; docker-compose.yml points them
# at the local stack's Minecraft server.
MC_RCON_HOST = os.environ.get("MINECRAFT_BRIDGE_HOST", "minecraft")
MC_RCON_PORT = int(os.environ.get("MINECRAFT_BRIDGE_RCON_PORT", "25575"))
MC_RCON_PASSWORD = os.environ.get("MINECRAFT_BRIDGE_RCON_PASSWORD", "")

# Where the harness drops a test player: Keel town, facing the square. This
# was the basin world's spawn (set 2026-07-23); the oasis world's own spawn
# is -12 65 193, a few blocks away on the same terrain.
SPAWN_TP_ARGS = "-8 71 185 76 18"

_serializer = URLSafeTimedSerializer(SESSION_SECRET, salt=SESSION_SALT)


def cookie_for(user_id: str, role: str = "learner") -> str:
    return _serializer.dumps({"user_id": user_id, "role": role})


def db_conn():
    return psycopg2.connect(DB_URL)


def rcon_multi(commands: list, timeout: float = 5.0) -> list:
    """One RCON session, one or more commands in sequence. Same wire
    protocol minecraft/bridge/bridge.py's RCONClient implements --
    kept minimal here since the harness only ever needs to fire a short
    burst of commands per button press (e.g. a full player restart: reset
    scoreboards, clear inventory, revoke advancements, zero XP, teleport),
    not hold a long-lived connection."""
    sock = socket.create_connection((MC_RCON_HOST, MC_RCON_PORT), timeout=timeout)
    try:
        def send(pkt_id, pkt_type, payload):
            body = struct.pack('<ii', pkt_id, pkt_type) + payload.encode('utf8') + b'\x00\x00'
            sock.send(struct.pack('<i', len(body)) + body)

        def read():
            length = struct.unpack('<i', sock.recv(4))[0]
            data = b''
            while len(data) < length:
                data += sock.recv(length - len(data))
            pkt_id, pkt_type = struct.unpack('<ii', data[:8])
            payload = data[8:-2].decode('utf8', errors='replace')
            return pkt_id, payload

        send(1, 3, MC_RCON_PASSWORD)  # SERVERDATA_AUTH
        pkt_id, _ = read()
        if pkt_id == -1:
            raise HTTPException(status_code=502, detail="RCON auth failed")

        results = []
        for i, command in enumerate(commands):
            send(i + 2, 2, command)  # SERVERDATA_EXECCOMMAND
            _, payload = read()
            results.append(payload)
        return results
    finally:
        sock.close()


def rcon_command(command: str, timeout: float = 5.0) -> str:
    return rcon_multi([command], timeout=timeout)[0]


app = FastAPI(title="EVOKE Minecraft Integration Test Harness")

HERE = os.path.dirname(os.path.abspath(__file__))

# Read-only observer of the same two topics main.py/bridge.py publish to
# (evoke/clients.py's topic_for_event split). Its own consumer group id
# means it tracks its own offsets independently -- it can never steal or
# delay delivery to the bridge's or the app's own consumers, if either
# ever adds one. auto_offset_reset="latest" so a fresh harness doesn't
# replay the entire topic history on startup, just what happens from here.
_recent_events = deque(maxlen=200)
_events_lock = threading.Lock()


def _kafka_consumer_loop():
    consumer = KafkaConsumer(
        *KAFKA_TOPICS,
        bootstrap_servers=[REDPANDA_BROKER],
        group_id="minecraft-test-harness-observer",
        auto_offset_reset="latest",
        value_deserializer=lambda v: v,
        consumer_timeout_ms=1000,
    )
    while True:
        for msg in consumer:
            try:
                event = json.loads(msg.value.decode("utf-8"))
            except Exception:
                continue
            with _events_lock:
                _recent_events.appendleft({"topic": msg.topic, **event})


@app.on_event("startup")
def start_kafka_consumer():
    threading.Thread(target=_kafka_consumer_loop, daemon=True).start()


@app.get("/api/kafka-events")
def kafka_events():
    with _events_lock:
        return list(_recent_events)


@app.get("/")
def index():
    return FileResponse(os.path.join(HERE, "index.html"))


@app.get("/api/users")
def list_users():
    with db_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, display_name, email FROM users WHERE role = 'learner' "
            "ORDER BY created_at"
        )
        rows = cur.fetchall()
    return [{"id": str(r[0]), "display_name": r[1], "email": r[2]} for r in rows]


@app.get("/api/quests")
def quests():
    r = requests.get(f"{APP_BASE}/api/mc-quests", timeout=10)
    return JSONResponse(r.json(), status_code=r.status_code)


@app.get("/api/connect-info")
def connect_info():
    r = requests.get(f"{APP_BASE}/api/minecraft/connect-info", timeout=10)
    return JSONResponse(r.json(), status_code=r.status_code)


@app.get("/api/status/{user_id}")
def status(user_id: str):
    cookies = {"evoke_session": cookie_for(user_id)}
    link = requests.get(
        f"{APP_BASE}/api/minecraft/link/{user_id}", cookies=cookies, timeout=10
    ).json()
    pending = requests.get(
        f"{APP_BASE}/api/minecraft/link-request/{user_id}", cookies=cookies, timeout=10
    ).json()
    with db_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT q.id, c.completed_at FROM mc_quest_completions c
               JOIN mc_quests q ON q.id = c.quest_id
               WHERE c.user_id = %s::uuid""",
            (user_id,),
        )
        rows = cur.fetchall()
    completions = {str(r[0]): r[1].isoformat() for r in rows}
    return {"link": link, "pending_link": pending, "completions": completions}


@app.post("/api/link-code/{user_id}")
def link_code(user_id: str):
    # require_self's `user_id` isn't in this route's path on the real app,
    # so FastAPI resolves it as a query param -- the cookie alone isn't enough.
    cookies = {"evoke_session": cookie_for(user_id)}
    r = requests.post(
        f"{APP_BASE}/api/minecraft/link-code",
        cookies=cookies,
        params={"user_id": user_id},
        timeout=10,
    )
    return JSONResponse(r.json(), status_code=r.status_code)


class ConfirmBody(BaseModel):
    accept: bool


@app.post("/api/link-confirm/{user_id}")
def link_confirm(user_id: str, body: ConfirmBody):
    cookies = {"evoke_session": cookie_for(user_id)}
    r = requests.post(
        f"{APP_BASE}/api/minecraft/link-confirm",
        cookies=cookies,
        params={"user_id": user_id},
        data={"accept": "true" if body.accept else "false"},
        timeout=10,
    )
    return JSONResponse(r.json(), status_code=r.status_code)


@app.post("/api/restart/{user_id}")
def restart(user_id: str):
    """Full fresh-start for a linked player, both sides:

    EVOKE (Postgres): wipe quest completions + submissions + any stale
    pending link codes + arena/gauntlet best-wave records. Leaves
    minecraft_links alone -- the player stays linked. Distinct from
    /api/unlink, which does the opposite.

    Minecraft (RCON, only if linked): reset every scoreboard objective for
    that player in one shot (`scoreboard players reset` -- covers the
    quest-trigger objectives like rentPaid/keelVisited, arenaBestWave/
    gauntletBestWave, and the vanilla `money` scoreboard the in-world
    economy is built on per GAPS.md), clear their inventory, revoke all
    advancements, zero XP, clear potion effects, and teleport them back
    to spawn -- so a restarted player is indistinguishable from a brand
    new one in-game, not just in EVOKE's own records.

    Scoped to one user_id only -- never touches other learners' data."""
    with db_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT minecraft_username FROM minecraft_links WHERE user_id = %s::uuid",
            (user_id,),
        )
        row = cur.fetchone()
        cur.execute("DELETE FROM mc_quest_completions WHERE user_id = %s::uuid", (user_id,))
        cur.execute("DELETE FROM mc_quest_submissions WHERE user_id = %s::uuid", (user_id,))
        cur.execute("DELETE FROM mc_link_codes WHERE user_id = %s::uuid", (user_id,))
        cur.execute("DELETE FROM mc_arena_best WHERE user_id = %s::uuid", (user_id,))
        cur.execute("DELETE FROM mc_gauntlet_best WHERE user_id = %s::uuid", (user_id,))
        conn.commit()

    if row:
        username = row[0]
        rcon_multi([
            f"scoreboard players reset {username}",
            f"clear {username}",
            f"advancement revoke {username} everything",
            f"experience set {username} 0 levels",
            f"experience set {username} 0 points",
            f"effect clear {username}",
            f"tp {username} {SPAWN_TP_ARGS}",
        ])

    return {"status": "restarted"}


@app.post("/api/unlink/{user_id}")
def unlink(user_id: str):
    """Remove only this test user's account link, keeping quest progress
    intact -- lets you re-run the Link Player flow from scratch without
    losing earned completions."""
    with db_conn() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM minecraft_links WHERE user_id = %s::uuid", (user_id,))
        conn.commit()
    return {"status": "unlinked"}


@app.post("/api/teleport-spawn/{user_id}")
def teleport_spawn(user_id: str):
    with db_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT minecraft_username FROM minecraft_links WHERE user_id = %s::uuid",
            (user_id,),
        )
        row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Player is not linked")
    username = row[0]
    result = rcon_command(f"tp {username} {SPAWN_TP_ARGS}")
    return {"status": "ok", "username": username, "rcon_response": result}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=HARNESS_PORT)
