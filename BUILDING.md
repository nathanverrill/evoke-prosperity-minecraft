# Building in the Basin

How a build for this world is made: a builder agent designs it, then
`world-check` holds it to the world.

- The builder agents in `.claude/agents/` (one per creator, listed in
  [docs/builders/README.md](docs/builders/README.md)) are general: they
  know technique, not this world.
- This world's rules, conventions and story references are in
  [WORLD_CONFIG.md](WORLD_CONFIG.md). They are applied separately: after
  a builder designs or generates anything for the Basin, run the
  `world-check` agent on it before it is called done.
- Nothing goes to the VM without the user's explicit go-ahead.
