# world-seed/

Deliberately empty in git — this README is the only committed file. This is
where a real Basin Simulation world needs to land before building this image
for anything beyond a smoke test. The entrypoint seeds a fresh volume from
this directory only if it finds a `level.dat` here, and otherwise falls back
to vanilla world generation.

(That `level.dat` test matters: an earlier version checked merely that the
directory was non-empty, which this README alone satisfies — so with the world
moved out it would have seeded a world containing nothing but this file.)

## Which world do you want?

Until 2026-07-29 a real 704MB world sat in this directory, untracked. It was
moved out to `~/evoke-prosperity-files/`, so a 3.5GB+ pile of gitignored world
data isn't living inside a git working tree. **There are now two distinct
worlds out there and they are NOT interchangeable** — they were compared
file-by-file before the move, and merging them would have overwritten a newer
world with an older one:

| Path (under `~/evoke-prosperity-files/minecraft/minecraft-world-files/`) | `level.dat` | Files | Notes |
|---|---|---|---|
| `basin/` | 2026-07-16 09:41 | 807 | The newer one. Start here unless you have a reason not to. |
| `basin-repo-worldseed-20260712/` | 2026-07-12 22:46 | 725 | What had been sitting in this directory. Kept because it is genuinely different, not a duplicate. |

Copy (don't move) the one you want into this directory, then `docker build`.

**Not committed here on purpose** — 704MB of region files doesn't belong in a
plain git repo, and `~/evoke-prosperity-files` is itself an uninitialized git
repo with no history, so there's no clean history to preserve anyway. This
still needs a deliberate decision, not a `cp`:

**Not committed here on purpose** — 704MB of region files doesn't belong in a
plain git repo, and `~/evoke-prosperity-files` is itself an uninitialized git
repo with no history, so there's no clean history to preserve anyway. This
needs a deliberate decision, not a `cp`:

- **git-lfs** — keeps it in this repo, versioned, but needs LFS set up and
  everyone who clones understanding LFS bandwidth costs.
- **Pulled from S3 at build/deploy time** — keeps the repo small; the
  Dockerfile or entrypoint would fetch and extract it instead of a `COPY`.
- **Manual placement** — whoever builds the production image drops the world
  here before `docker build`, documented as a runbook step. Fastest to ship,
  easiest to forget.

Until one of these is chosen, this image is fully functional but generates a
fresh vanilla world instead of loading the real Basin Simulation content.
