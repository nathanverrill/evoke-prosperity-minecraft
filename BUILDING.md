# Building in the Basin

How a build for this world is made. Four kinds of agent take part, and
none of them knows more than its own job:

| Role | Agents | Knows |
|---|---|---|
| Architect | one per architect, listed in [docs/architects/README.md](docs/architects/README.md) | architecture only: what a place should be, look and feel like; nothing about Minecraft |
| Look designer | one per film designer, listed in [docs/designers/README.md](docs/designers/README.md) | how a place, vehicle or object should look and feel; nothing about Minecraft |
| Builder | one per creator, listed in [docs/builders/README.md](docs/builders/README.md) | Minecraft technique; nothing about this world |
| Roblox builder | `roblox-builder` (skill `roblox-build`) | Roblox technique; nothing about this world. Takes the same briefs |
| World check | `world-check` | this world's rules, from [WORLD_CONFIG.md](WORLD_CONFIG.md) |

The same order holds for Roblox: the briefs do not change, the Roblox
builder takes the Minecraft builder's place, and world-check applies the
Roblox section of WORLD_CONFIG.md along with the story rules.

## The order

1. **Brief (optional).** An architect writes the design brief
   (`architect-brief` format), and/or a look designer writes the look
   brief (`art-direction-brief`), from the purpose and the site. Describe
   the site to them in plain terms (slope, water, neighbours,
   views, rough size in metres); a block is about a metre.
2. **Build.** A builder designs and generates the build. Given a brief,
   the builder follows it and translates its materials, light and
   proportions into blocks.
3. **Review (optional).** The architect or look designer reviews the result from
   descriptions, plans and preview renders, and the builder makes the
   changes it asks for.
4. **World check.** `world-check` holds the build to WORLD_CONFIG.md:
   story text, clients and blocks, protection, routes, backups. Its
   rules win over the architect, the designer and the builder.
5. **Deploy** only on the user's explicit go-ahead.
