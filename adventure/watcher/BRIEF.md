# The Watcher's Hall

A desert people carved a cistern hall round a spring and left one mass of
living rock standing as a young woman, the spring's keeper, her close cap made
of the holed metal water-tokens families paid for water. The company's
reservoir drained the spring. She still faces where the water went, and her
cap still catches the sun.

Two briefs, written blind to each other, carry the design:

- [BRIEF_vermette.md](BRIEF_vermette.md): the hall, the statue (form, size,
  materials), the approach and the water story. **Authoritative for form.**
- [BRIEF_fraser.md](BRIEF_fraser.md): the light. **Authoritative for light.**

Reference for the sculpture idea only: `reference.jpg` (a magazine cover the
user photographed). Not a likeness of anyone; no text, no name.

## Where they disagree, and what wins

1. **Shafts are vertical.** In this medium daylight only falls straight down
   an open column (full light in the column and on every face touching it,
   one step less per block away). Vermette's inclined shafts A and B become
   Fraser's vertical A (crown), B (rosette and shoulder) and C (profile),
   each placed beside or over the part it lights.
2. **No lit floor before the statue.** Vermette's entry well (his D, a pool
   of light just inside the tunnel) is dropped: Fraser forbids any lit floor
   between the visitor and the bust, and the reveal is the bust itself.
3. **The fourth shaft is the spring band.** Fraser's distant band (his D)
   and Vermette's spring well (his C) merge: one vertical 2 m x 6 m slot
   tight against the wall she faces, over the dry spring mouth on that wall,
   in her gaze line. The rock there is dark red-brown, so the band reads as
   a dull amber mid-value and never outshines the metal.
4. **She faces the reservoir.** The company's reservoir (the Hoard) lies to
   the left as you enter, so she faces **left** as you enter (the reference
   mirrored). Fraser's across values use "face side is plus"; they hold.
5. **The statue is Vermette's size.** Head 13 m crown to chin, bust 26 m on a
   3 m plinth (crown about 29 m above the floor), head centre about 40 m in
   from the entry wall. Fraser's shaft positions were drawn for a slightly
   larger head; move each shaft with the form so it hits the same part.
6. **No falling water.** The spring is dead; Vermette's falling water lines
   on the basin walls are dropped (and the world allows only enclosed still
   water). One black still pool stays, sealed on every side.
7. **No hidden light on her.** Only low warm route threads, at least 6 m
   from the bust, dimmest behind the head.

## In the world

One block is one metre. Build box x -100..-30, z 376..450, y -64..66
(survey: `site.json`, from `survey.py` on a copy of the region files). Solid
rock under flat empty badlands; the desert floor is y 64 over the whole box
(terracotta). The rock holds gravel, water and lava pockets: seal every
carved face.

| Brief | World |
|---|---|
| depth d from the entry wall's inner face | z = 384 + d (hall z 384..444, 60 deep) |
| across a, face side plus | x = -65 + a (hall x -93..-37, 56 wide; the tunnel line is x -65) |
| height h above the hall floor | feet y = -39 + h (floor block y -40; roof at h 50, y 11) |
| desert floor, shaft caps | glass flush at y 64, replacing the surface block |

The way in: a new 3 wide, 4 high passage (the **spur**) leaves the company
cut (the tunnel between the Root Cathedral and the Hoard, walk about y -39
near x -60, z 330) through its side wall and runs about 50 m on a smooth
curve to the hall's door at x -66..-64, z 384, feet y -39. Per the world's
rule "story lives between areas", the dry cup niches and dew cup belong in
the spur, quietly; the hall itself stays calm.
