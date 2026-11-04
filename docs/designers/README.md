# Look-designer agents

Film designers, concept artists and cinematographers, one Claude Code
agent each in `.claude/agents/`. Each loads the shared
`art-direction-brief` skill (the look brief and the look review), its
own `<slug>-principles` and `<slug>-review`, and for most a topic skill.
Like the [architects](../architects/README.md) they know their craft
only, nothing about Minecraft or any tool: they direct how a place,
vehicle or object should look and feel, and review what a builder made.
How they fit with the builders and the world's rules is in
[BUILDING.md](../../BUILDING.md).

| Agent | Designer | Known for | Choose for | Topic skill | Catalog |
|---|---|---|---|---|---|
| `vermette` | Patrice Vermette | production designer, Dune, Part Two, Part Three | monumental brutalist places, a shape language per culture, figures tiny against huge plain forms | `vermette-cultures` | [vermette.md](vermette.md) |
| `fraser` | Greig Fraser | cinematographer, Dune and Part Two | light, atmosphere, colour and framing: hard sun, haze, the infrared black-and-white look | `fraser-light` | [fraser.md](fraser.md) |
| `sipos` | Zsuzsanna Sipos | set decorator, Dune (2021) | furniture, objects and dressing that tell who lives there | | [sipos.md](sipos.md) |
| `ferrand` | Deak Ferrand | concept artist, Dune (2021) | a key image, an establishing view, the silhouette of a vessel or large object | | [ferrand.md](ferrand.md) |
| `mcquarrie` | Ralph McQuarrie | concept painter, Star Wars trilogy | establishing views that sell a setting at first sight; elegant used machines | `mcquarrie-establishing-shot` | [mcquarrie.md](mcquarrie.md) |
| `mead` | Syd Mead | visual futurist, Blade Runner, Aliens, Tron | vehicles designed from function; dense retrofitted cities | `mead-vehicles` | [mead.md](mead.md) |
| `cole` | Dylan Cole | concept art on Avatar; production designer, The Way of Water, Fire and Ash | invented or alien places that must feel alive; ecology, peoples of a place, bioluminescent nights | `cole-ecology` | [cole.md](cole.md) |
| `carter` | Rick Carter | production designer, Avatar, Jurassic Park, Lincoln, The Force Awakens | a look that comes from the story and the characters | `carter-story` | [carter.md](carter.md) |

Sipos's files read the dressed sets of Dune (2021), since she has said
little in public about method; Part Two's set decorator was Shane Vieau.
Dune: Part Three (due 18 December 2026) is shot by Linus Sandgren, not
Fraser; he has no agent yet, as little is published on his Dune look.
Each catalog lists its sources and an "Uncertain or unverified" section.
