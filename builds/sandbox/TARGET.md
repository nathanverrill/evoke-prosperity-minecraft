# Version target: Minecraft 26.2 — DONE and boot-tested (2026-10-05)

Status: the migration below is complete. Both mods build for 26.2
(Mojang names, loom 1.18, gradle 9.7.1, Java 25 — which 26.2 requires),
the Dockerfile is on the 26.2 stack, and a local server test passed:
the oasis world copy upgraded in place, all 9 oasis datapacks enabled
with zero load errors, `function basin_qol:tick` ran clean, chat and
whisper blocks active, monitor dormant without its key. Not yet tested:
a real client join (Java or Bedrock) — needs a human with a launcher.

The sandbox targets **Java 26.2 "Chaos Cubed"** — the newest version the
whole mod set supports. 26.3 is out (Sept 15) but Geyser has no 26.3
build yet (its newest Fabric build, b1248 of 2026-10-04, targets 26.2),
and Bedrock cross-play is non-negotiable. Re-check Geyser when starting
the upgrade; if a 26.3 build exists by then, bump everything below.

## Verified pins (Modrinth/Fabric APIs, 2026-10-05)

| Piece | Version | URL |
|---|---|---|
| Minecraft | 26.2 | — |
| Fabric loader | 0.19.5 (stable) | meta.fabricmc.net |
| Fabric installer | 1.1.2 | meta.fabricmc.net |
| Fabric API | 0.161.0+26.2 | `https://cdn.modrinth.com/data/P7dR8mSH/versions/ewUK83HI/fabric-api-0.161.0%2B26.2.jar` |
| Geyser-Fabric | 2.11.3-b1248 (replaced 2026-11-04 by Geyser Standalone 2.12.1-b1284 in its own container, `geyser/`, plus ViaFabric 0.4.22+188 here: Bedrock 26.60 needed it) | `https://cdn.modrinth.com/data/wKkoqHrH/versions/Bk0AyxjP/Geyser-Fabric-2.11.3-b1248.jar` |
| Floodgate-Fabric | 2.2.6-b67 | `https://cdn.modrinth.com/data/bWrNNfkb/versions/urOFTrVX/Floodgate-Fabric-2.2.6-b67.jar` |

No savs-common-economy pin needed — the sandbox excludes it.

## Upgrade steps (in order)

1. Migrate `dialog/` and `monitor/` from Yarn to Mojang mappings
   (required from 26.1 on — Minecraft ships unobfuscated, Fabric
   dropped Yarn; Loom's `migrateMappings` does most of it), bump their
   gradle deps to 26.2 / loader 0.19.5 / Fabric API 0.161.0, rebuild,
   replace the jars in `server/mods/`.
2. Update the Dockerfile ARGs to the table above.
3. Upgrade a **copy** of the world (one-way!) by booting it once on
   26.2; the originals stay archived on GitHub Releases.
4. Datapack pass: pack_format bump plus a run-through of every
   function the sandbox loads (`basin_qol`, `inventory_save`,
   `transit`) — command syntax can shift between drops.
5. Bedrock check: Xbox/iOS clients auto-update and Geyser bridges
   current Bedrock to the 26.2 server — verify one real Bedrock join.
