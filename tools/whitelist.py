#!/usr/bin/env python3
"""Whitelist management for the compose Minecraft servers, no restart needed.

The host file server/whitelist-source/whitelist.json is the
authoritative membership list (the entrypoint copies it in on every boot);
this tool keeps that file and the running server in sync in both directions:

  whitelist.py add <name>     rcon `whitelist add` (server computes the
                              correct offline/Floodgate UUID), then pulls the
                              server's file back into whitelist-source/
  whitelist.py remove <name>  same, for removal
  whitelist.py push           whitelist-source/whitelist.json -> container
                              + `whitelist reload` (apply a hand-edit)
  whitelist.py list           show the live list

Defaults target the exploration instance; for the gameplay stack use e.g.
  whitelist.py --container evoke-infra-minecraft-1 --port 25575 add <name>

RCON password resolves from --password, then $INFRA_SECRET, then the dev
default -- matching the compose services.
"""
import argparse
import asyncio
import os
import subprocess
import sys

from rcon_client import RconClient  # noqa: E402

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SOURCE_FILE = os.path.join(REPO_ROOT, "server", "whitelist-source", "whitelist.json")
CONTAINER_FILE = "/server/world-data/whitelist.json"


async def rcon(args, *commands):
    client = RconClient(host="127.0.0.1", port=args.port, password=args.password)
    if not await client.connect():
        sys.exit(f"RCON auth failed on 127.0.0.1:{args.port} (wrong --port or --password?)")
    try:
        for cmd in commands:
            out = await client.execute_command(cmd)
            if out is None:
                sys.exit(f"RCON command failed: {cmd}")
            print(out or f"(no output) {cmd}")
    finally:
        await client.disconnect()


def docker(*argv):
    res = subprocess.run(["docker", *argv], capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"docker {' '.join(argv[:2])} failed: {res.stderr.strip()}")
    return res.stdout


def pull_back(args):
    """Server file -> whitelist-source/, so the boot-copy stays authoritative."""
    docker("cp", f"{args.container}:{CONTAINER_FILE}", SOURCE_FILE)
    print(f"synced -> {os.path.relpath(SOURCE_FILE, REPO_ROOT)}")


def push(args):
    if not os.path.isfile(SOURCE_FILE):
        sys.exit(f"{SOURCE_FILE} does not exist -- nothing to push")
    docker("cp", SOURCE_FILE, f"{args.container}:{CONTAINER_FILE}")
    # docker cp keeps the host uid; the server (user minecraft) must be able
    # to read it now and rewrite it on its own later `whitelist add`.
    docker("exec", "-u", "root", args.container, "chown", "minecraft:minecraft", CONTAINER_FILE)
    asyncio.run(rcon(args, "whitelist reload", "whitelist list"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["add", "remove", "push", "list"])
    ap.add_argument("name", nargs="?", help="player name (add/remove)")
    ap.add_argument("--container", default="evoke-explore-minecraft-explore-1")
    ap.add_argument("--port", type=int, default=25567, help="host-published loopback RCON port")
    ap.add_argument("--password", default=os.environ.get("INFRA_SECRET", "devsecret123"))
    args = ap.parse_args()

    if args.action in ("add", "remove"):
        if not args.name:
            ap.error(f"{args.action} requires a player name")
        asyncio.run(rcon(args, f"whitelist {args.action} {args.name}", "whitelist list"))
        pull_back(args)
    elif args.action == "push":
        push(args)
    else:
        asyncio.run(rcon(args, "whitelist list"))


if __name__ == "__main__":
    main()
