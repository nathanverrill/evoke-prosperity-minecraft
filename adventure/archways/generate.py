"""Every door an archway, but the one to Bi11bot: writes cavern:build56.

Reads doors.json from doorscan.py (run on a COPY of the region files:
python3 adventure/archways/doorscan.py <region dir> doors.json). Every
wooden and copper door comes out, both halves, leaving the opening. Iron
doors stay: no hand opens them, so every player finds them the same way
(the one behind Adrian's bookshelf is the door to Bi11bot; story:tick shuts
it when nobody is near). Trapdoors stay (shutters and trim), but the hatch
in the back office of Vinnie's Last Chance comes out: a hole over the ladder.
Prints the chunks to force-load.

Usage: python3 adventure/archways/generate.py doors.json
"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
doors = [d for d in json.load(open(sys.argv[1])) if d[3].endswith("_door") and d[3] != "iron_door"]
C = ["# v56: every wooden and copper door an archway; iron doors stay; the back office hatch a hole (adventure/archways/generate.py). Force-load the chunks it lists first."]
chunks = set()
for x, y, z, name, _ in sorted(doors):
    C.append(f"fill {x} {y} {z} {x} {y+1} {z} minecraft:air replace minecraft:{name}")
    chunks.add((x >> 4, z >> 4))
C.append("fill -78 65 250 -78 65 250 minecraft:air replace minecraft:spruce_trapdoor")
chunks.add((-78 >> 4, 250 >> 4))
C.append("kill @e[type=minecraft:item,nbt={Item:{id:\"minecraft:spruce_trapdoor\"}}]")
(ROOT / "server/datapacks/cavern/data/cavern/function/build56.mcfunction").write_text("\n".join(C) + "\n")
json.dump(sorted(chunks), open(pathlib.Path(sys.argv[1]).with_name("doorchunks.json"), "w"))
print(f"build56: {len(doors)} doors, {len(chunks)} chunks")
