# Architect agents

One Claude Code agent per architect, in `.claude/agents/`, each loading
the shared `architect-brief` skill (the design brief and the review),
its own `<slug>-principles` and `<slug>-review`, and for most a topic
skill. They know architecture only: nothing about Minecraft or any tool.
They direct what a place should be and look like, and review what a
builder made; how the builders and the world's rules fit in is in
[BUILDING.md](../../BUILDING.md).

| Agent | Architect | Choose for | Topic skill | Catalog |
|---|---|---|---|---|
| `wright` | Frank Lloyd Wright | houses and small civic buildings grown from their site; long low lines, cantilevers, hearths, buildings over water | `wright-usonian` (unit grid, Prairie and Usonian house) | [wright.md](wright.md) |
| `aalto` | Alvar Aalto | libraries, halls, schools, town halls; warm timber, curved ceilings, light from above, forest sites | | [aalto.md](aalto.md) |
| `gaudi` | Antoni Gaudí | churches, crypts, towers, hillside parks; structure taken from nature, mosaic | `gaudi-geometry` (catenary, ruled surfaces, tree columns) | [gaudi.md](gaudi.md) |
| `bawa` | Geoffrey Bawa | houses, hotels, retreats in a warm climate; buildings and gardens as one | `bawa-gardens` (outdoor rooms, borrowed views) | [bawa.md](bawa.md) |
| `corbusier` | Le Corbusier | volumes raised on columns, the promenade, roof gardens, sculptural chapels | `corbusier-modulor` (Modulor, Five Points) | [corbusier.md](corbusier.md) |
| `mies` | Ludwig Mies van der Rohe | pavilions, clear-span halls, glass houses, towers on plazas; reduction | `mies-structure` (grid, span, frame, corner) | [mies.md](mies.md) |
| `ando` | Tadao Ando | contemplative places: chapels, small museums, houses; concrete, slots of light, water | `ando-sequence` (delayed approach, guiding wall) | [ando.md](ando.md) |
| `kahn` | Louis Kahn | institutions and monuments; heavy masonry, light from above, rooms in order | `kahn-served-servant` | [kahn.md](kahn.md) |
| `hadid` | Zaha Hadid | civic and cultural buildings, stations, plazas; movement, ground that rises into the building | `hadid-ground` | [hadid.md](hadid.md) |
| `gehry` | Frank Gehry | museums, halls, landmarks; sculpted metal against calm volumes | `gehry-parts` | [gehry.md](gehry.md) |
| `niemeyer` | Oscar Niemeyer | civic buildings, chapels, covered walks; the free curve in white concrete | `niemeyer-curve` | [niemeyer.md](niemeyer.md) |
| `palladio` | Andrea Palladio | calm symmetrical villas, porticos, harmonic rooms | `palladio-proportions` (room ratios, the orders) | [palladio.md](palladio.md) |
| `brunelleschi` | Filippo Brunelleschi | domes, arcades and loggias, modular basilicas | `brunelleschi-dome-and-arcade` | [brunelleschi.md](brunelleschi.md) |
| `sinan` | Mimar Sinan | one great hall under a dome, cascades of semidomes, courtyards, bridges | `sinan-domes` | [sinan.md](sinan.md) |
| `wren` | Christopher Wren | churches, steeples, halls, libraries, a dome over a city | `wren-steeples-and-domes` | [wren.md](wren.md) |
| `kuma` | Kengo Kuma | buildings that defer to a landscape; timber lattices, louvres, layered screens | `kuma-particles` | [kuma.md](kuma.md) |
| `tange` | Kenzo Tange | civic and memorial places, great halls, the urban axis | `tange-urban-axis` | [tange.md](tange.md) |

Sources are listed in each catalog, with an "uncertain" section for
claims taken from general knowledge, conflicting sources, or working
values read from the buildings rather than stated by the architect.
