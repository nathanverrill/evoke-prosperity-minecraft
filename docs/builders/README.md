# Builder agents

One Claude Code agent per creator, in `.claude/agents/`, each with its
own skills in `.claude/skills/<slug>-*`. Every agent also loads
`mc-generator` (writing builds as seeded generators). The agents and
skills know no world and can be used for any build. A world's rules are
applied separately: for the Basin, [WORLD_CONFIG.md](../../WORLD_CONFIG.md)
holds them and the `world-check` agent reviews each build against it.
Each catalog's "Fit to the Basin" section says how that creator's
techniques apply here.

| Agent | Creator | Use for | Skills | Catalog |
|---|---|---|---|---|
| `synn0` | synn0 (@synn064) | caves and natural set pieces, sightlines and reveals, hidden light, the composition review of any build | build, composition, terrain, nature, architecture, underground | [synn0.md](synn0.md) |
| `scar` | Goodtimeswithscar (@GoodTimesWithScar) | large terraforming: mountains, cliffs, waterfalls, custom trees and forests, settling a build into its land | build, terraform, trees, landscaping, caves | [scar.md](scar.md) |
| `grian` | Grian (@Grian) | surface buildings and towns; fixing a build that looks like a box; roofs, palettes, gradients | build, massing, detail, palette, surroundings | [grian.md](grian.md) |
| `pearl` | PearlescentMoon (@PearlescentMoon) | whimsical and organic builds: sculptures and creatures, cottages and fantasy houses, gardens | build, shape, detail, organics, landscape | [pearl.md](pearl.md) |
| `keralis` | Keralis (@Keralis) | city planning, districts, streetscapes, modular and row-house blocks, modern buildings | build, city-planning, modular, streetscape, modern | [keralis.md](keralis.md) |
| `bdubs` | BdoubleO100 (@bdoubleo) | weathered, heavily textured, lived-in stone and timber; mountains; interiors divided into rooms | build, texture, terrain, landscape, interiors | [bdubs.md](bdubs.md) |
| `rizzial` | Rizzial (@Rizzial) | practical, exactly dimensioned houses and small buildings; remodelling an existing building | build, houses, roofs, details, remodel | [rizzial.md](rizzial.md) |
| `sausage` | Mythical Sausage (@TheMythicalSausage) | survival-friendly timber-frame houses, furniture from blocks, hidden lighting, room dressing | build, facades, interiors, lighting, landscape | [sausage.md](sausage.md) |
| `zaypixel` | Zaypixel (@Zaypixel) | cozy cottages, Japanese houses (plaster and red pillars, banner screens, kicked eaves), paths and gardens | build, japanese, cottage, garden | [zaypixel.md](zaypixel.md) |
| `cortez` | Cortezerino (@Cortezerino) | larger Japanese builds: estates and compounds, castles, pagodas, shrines, layered roofs, gardens and bridges | build, japanese, roofs, gardens, compounds | [cortez.md](cortez.md) |
| `rage` | RagePlaysGames (@rageplaysgames) | working industry: factories, production lines, power, rigs, smokestacks, Create villages and trains, vehicles that fly or walk; the same look from vanilla blocks where Create is absent | build, factories, vehicles, vanilla | [rage.md](rage.md) |

Captions were the source for all but Zaypixel (RagePlaysGames from auto-captions, so his look is thinner than his mechanisms), whose tutorials are
music-only and were read from video frames (on-screen material lists
and step text). From captions, a technique shown on screen but never
said aloud is missing, and caption-mangled block names are marked [?].
Blocks from the 2026 drops and resource-pack looks are flagged in each
catalog; `world-check` holds them to a world's block rules.

To add a creator: study their videos (captions when narrated, video
frames when music-only), write `docs/builders/<slug>.md`, a `<slug>-build`
umbrella skill plus topic skills, and `.claude/agents/<slug>.md` listing
`mc-generator`, `<slug>-build`, then the topic skills. Keep every world
rule out of the skills and agent.
