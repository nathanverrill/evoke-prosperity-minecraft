"""The book's safeguards as things in the world (2026-11-13): the Maker's Seal in
Halyard, the Covenant on the Oasis summit, the old mine key at Site 6.

The world simulates the places and things Alex dealt with, not the people:
nobody from the book stands anywhere. Their work is left where it was.

  Halyard, inside the Assembly Plant: four benches along the north wall, each
  with a nameplate and a button that gives one part of the Seal. The housing
  behind the copper doors (where the Schematic's vault stood) has five
  sockets: the four parts and Adrian's Watch. Pressed with all five, it takes
  the four parts and gives the Maker's Seal. The Oasis lifts want the Seal.
  Oasis, beside the Great Valve: three plinths (the founders' bench), each
  giving one band: copper, silver, steel. The housing where the Conduit's
  vault stood takes the three bands and the watch and gives the Covenant.
  The Conduit Lift wants the Covenant.
  Site 6 pump room: the old mine key on the wall (a trial key, the one key
  the Measure's vault takes), for whoever does not carry one.

Benches, plinths and the key hook give again to whoever does not already
carry what they give, so a lost part is never a dead end; the parts do
nothing else. The same for every player; nothing is once-only.

Writes:
  server/datapacks/cavern/data/cavern/function/build70.mcfunction   (the blocks)
  server/datapacks/story/data/story/function/safeguards/*.mcfunction (buttons, gives, presses)
Deploy: function cavern:build70. All three places are in the 29 standing force-loaded chunks
(plant 3,4..4,5; summit 4,63; pump room -7,-5): never forceload remove them.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
CAV = ROOT / "server/datapacks/cavern/data/cavern/function"
FN = ROOT / "server/datapacks/story/data/story/function/safeguards"



def tr(*parts):
    return json.dumps(["", *parts], ensure_ascii=False)


def say(gray, white):
    return tr({"text": gray, "color": "gray", "italic": True}, {"text": white, "color": "white"})


def lore(*lines):
    return "[" + ",".join(json.dumps({"text": t, "color": "gray", "italic": False}, ensure_ascii=False) for t in lines) + "]"


def item(base, name, color, lines, data):
    return (f"minecraft:{base}[minecraft:custom_name={json.dumps({'text': name, 'italic': False, 'color': color})},"
            f"minecraft:lore={lore(*lines)},minecraft:custom_data={data}]")


# --- the Seal's parts: Halyard, the Assembly Plant's north wall (floor y 94) -------------
PARTS = [  # key, x (bench; counter at x+1), plate, part name, item, blocks (main, counter, top main, top counter)
    ("filter", 60, ["L. VEY", "water filters", "", "button: take"], "Filter Cartridge", "waxed_copper_grate",
     ("waxed_exposed_copper_grate", "polished_andesite", "brewing_stand", "waxed_copper_bulb[lit=true]"),
     "From L. Vey's filter bench."),
    ("notes", 62, ["S. ANIK", "research", "", "button: take"], "Field Notes", "book",
     ("chiseled_bookshelf[facing=south]", "polished_andesite", "candle[candles=3,lit=true]", "air"),
     "From S. Anik's research desk."),
    ("core", 64, ["J. ORR", "compute", "", "button: take"], "Logic Core", "comparator",
     ("crafter[orientation=up_south]", "polished_andesite", "waxed_copper_bulb[lit=true]", "comparator[facing=north]"),
     "From J. Orr's compute rack."),
    ("coupling", 66, ["R. OKAFOR", "engineer, Astra", "", "button: take"], "Drive Coupling", "piston",
     ("smithing_table", "polished_andesite", "grindstone[face=floor,facing=south]", "lightning_rod"),
     "From R. Okafor's bench, out of Astra."),
]
PZ, PY = 78, 95                       # benches stand at z 78; buttons and plates face the floor at z 79
SEAL = (54, 95, 85)                   # the housing (the Schematic's vault stood here), facing z+

# --- the Covenant's bands: the Oasis summit, beside the Great Valve (ground y 135) -------
BANDS = [  # key, z, plate, band name, item, plinth top
    ("copper", 1011, ["A. PHANTUM", "copper band", "", "button: take"], "Copper Band", "copper_nugget", "waxed_copper_block"),
    ("silver", 1013, ["L. VEYRA", "silver band", "", "button: take"], "Silver Band", "iron_nugget", "iron_block"),
    ("steel", 1015, ["M. VALE", "steel band", "", "button: take"], "Steel Band", "netherite_scrap", "lodestone"),
]
BX = 73                               # plinths at x 73; buttons and plates on their x+ face
COV = (76, 136, 1013)                 # the housing (the Conduit's vault stood here), facing z+

KEY = (-101, -32, -72)                # the old mine key's button, on the pump room's wall (x -102)


def seal_item():
    return item("heavy_core", "The Maker's Seal", "gold",
                ["Bronze. An open hand, five sockets.", "It proves who made a thing,",
                 "and opens only when every maker agrees.", "The lifts up to the summit open for it."], "{seal:1b}")


def covenant_item():
    return item("iron_chain", "The Covenant", "gold",
                ["Copper, silver and steel, interlocked.", "It proves people agreed to the rules.",
                 "The Conduit Lift opens for it."], "{covenant:1b}")


def blocks():
    c = ["# v70: the safeguards as things (adventure/safeguards/generate.py, 2026-11-13).",
         "# Its three places are in the standing force-loaded chunks (3,4..4,5; 4,63; -7,-5): no forceload add or remove.",
         "# Halyard, the Assembly Plant: four benches on the north wall, nameplates and buttons facing the floor"]
    for key, x, plate, *_rest in PARTS:
        main, counter, top, top2 = _rest[2]
        c += [f"setblock {x} {PY} {PZ} minecraft:{main}", f"setblock {x + 1} {PY} {PZ} minecraft:{counter}",
              f"setblock {x} {PY + 1} {PZ} minecraft:{top}", f"setblock {x + 1} {PY + 1} {PZ} minecraft:{top2}",
              f"setblock {x} {PY} {PZ + 1} minecraft:stone_button[face=wall,facing=south]",
              f"setblock {x + 1} {PY} {PZ + 1} minecraft:oak_wall_sign[facing=south]"
              f"{{front_text:{{messages:{json.dumps(plate)}}},is_waxed:1b}}"]
    x, y, z = SEAL
    c += ["# the Seal's housing, where the Schematic's vault stood",
          f"setblock {x} {y} {z} minecraft:waxed_chiseled_copper",
          f"setblock {x} {y + 1} {z} minecraft:waxed_copper_bulb[lit=true]",
          f"setblock {x} {y} {z + 1} minecraft:stone_button[face=wall,facing=south]",
          f"setblock {x} {y + 1} {z + 1} minecraft:oak_wall_sign[facing=south]"
          f"{{front_text:{{messages:{json.dumps(['MAKER\'S SEAL', 'four parts', 'and the watch', 'button: set them'])}}},is_waxed:1b}}"]
    c.append("# Oasis, the founders' bench: three plinths beside the Great Valve")
    for key, z, plate, name, base, top in BANDS:
        c += [f"setblock {BX} 136 {z} minecraft:polished_deepslate", f"setblock {BX} 137 {z} minecraft:{top}",
              f"setblock {BX + 1} 137 {z} minecraft:stone_button[face=wall,facing=east]",
              f"setblock {BX + 1} 136 {z} minecraft:oak_wall_sign[facing=east]"
              f"{{front_text:{{messages:{json.dumps(plate)}}},is_waxed:1b}}"]
    x, y, z = COV
    c += ["# the Covenant's housing, where the Conduit's vault stood",
          f"setblock {x} {y} {z} minecraft:waxed_chiseled_copper",
          f"setblock {x} {y + 1} {z} minecraft:waxed_copper_bulb[lit=true]",
          f"setblock {x} {y} {z + 1} minecraft:stone_button[face=wall,facing=south]",
          f"setblock {x} {y + 1} {z + 1} minecraft:oak_wall_sign[facing=south]"
          f"{{front_text:{{messages:{json.dumps(['THE COVENANT', 'three bands', 'and the watch', 'button: set them'])}}},is_waxed:1b}}"]
    x, y, z = KEY
    c += ["# Site 6 pump room: the old mine key, on the wall by the lift booth",
          f"setblock {x} {y} {z} minecraft:stone_button[face=wall,facing=east]",
          f"setblock {x} {y + 1} {z} minecraft:oak_wall_sign[facing=east]"
          f"{{front_text:{{messages:{json.dumps(['OLD MINE KEY', 'opens the crystal', 'under Freetown', 'button: take'])}}},is_waxed:1b}}",
          f"setblock {x} {y + 2} {z} minecraft:tripwire_hook[facing=east]"]
    return c


def button(name, pos, fn, r=4):
    x, y, z = pos
    t = f"pr_{name}"
    return [f"execute if block {x} {y} {z} #minecraft:buttons[powered=true] positioned {x} {y} {z} as @p[distance=..{r},tag=!{t}] run function story:safeguards/{fn}",
            f"execute if block {x} {y} {z} #minecraft:buttons[powered=true] positioned {x} {y} {z} run tag @p[distance=..{r}] add {t}",
            f"execute unless block {x} {y} {z} #minecraft:buttons[powered=true] run tag @a remove {t}"]


def missing(pred, text):
    return (f"execute unless predicate story:{pred} run tellraw @s "
            + tr({"text": "  missing: ", "color": "gray"}, {"text": text, "color": "dark_aqua"}))


def main():
    FN.mkdir(parents=True, exist_ok=True)
    for f in FN.glob("*.mcfunction"): f.unlink()
    files, tick, tags = {}, ["# the safeguards' buttons (adventure/safeguards/generate.py); called from story:tick"], []

    for key, x, plate, name, base, _b, where in PARTS:
        it = item(base, name, "dark_aqua", [where, "One of the Seal's five sockets."], f'{{seal_part:"{key}"}}')
        files[f"part_{key}"] = [
            f"# {name}, from the bench at ({x},{PY},{PZ})",
            "execute if predicate story:carries_seal run return run tellraw @s " + say("The bench is bare. ", "You carry the Seal already."),
            f"execute if predicate story:carries_{key} run return run tellraw @s " + say("You have this one. ", f"The {name} is in your pack."),
            f"give @s {it}",
            "playsound minecraft:block.chiseled_bookshelf.pickup master @s ~ ~ ~ 1 1",
            "tellraw @s " + say(f"{name}. ", "One part of the Maker's Seal. Its housing is behind the copper doors."),
        ]
        tick += button(f"part_{key}", (x, PY, PZ + 1), f"part_{key}")
        tags.append(f"pr_part_{key}")

    files["seal_press"] = [
        "# the Seal's housing: four parts and Adrian's Watch make the Maker's Seal",
        "execute if predicate story:carries_seal run return run tellraw @s " + say("The housing is empty. ", "The Seal is yours. The lifts up to the summit open for it."),
        "execute if predicate story:carries_filter if predicate story:carries_notes if predicate story:carries_core "
        "if predicate story:carries_coupling if predicate story:carries_watch run return run function story:safeguards/seal_open",
        "playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.8",
        "tellraw @s " + say("Five sockets. ", "The housing opens only when all five are filled."),
        missing("carries_filter", "the Filter Cartridge, from L. Vey's bench"),
        missing("carries_notes", "the Field Notes, from S. Anik's desk"),
        missing("carries_core", "the Logic Core, from J. Orr's rack"),
        missing("carries_coupling", "the Drive Coupling, from R. Okafor's bench"),
        missing("carries_watch", "Adrian's Watch, from Bi11bot"),
    ]
    files["seal_open"] = [
        "clear @s minecraft:waxed_copper_grate[minecraft:custom_data~{seal_part:\"filter\"}] 1",
        "clear @s minecraft:book[minecraft:custom_data~{seal_part:\"notes\"}] 1",
        "clear @s minecraft:comparator[minecraft:custom_data~{seal_part:\"core\"}] 1",
        "clear @s minecraft:piston[minecraft:custom_data~{seal_part:\"coupling\"}] 1",
        f"give @s {seal_item()}",
        "playsound minecraft:block.vault.open_shutter master @s ~ ~ ~ 1 1",
        "playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.2",
        "title @s times 10 70 20",
        'title @s title {"text":"THE MAKER\'S SEAL","color":"gold","bold":true}',
        'title @s subtitle {"text":"five makers, one seal","color":"white"}',
        "tellraw @s " + say("The watch turns in the fifth socket and the housing opens. ", "The four parts stay in it; the watch comes back to you."),
        "tellraw @s " + tr({"text": "[quest] ", "color": "aqua", "bold": True},
                           {"text": "The Maker's Seal: made. The lifts up to the summit open for it.", "color": "aqua"}),
    ]
    tick += button("seal", (SEAL[0], SEAL[1], SEAL[2] + 1), "seal_press")
    tags.append("pr_seal")

    for key, z, plate, name, base, top in BANDS:
        it = item(base, name, "dark_aqua", [plate[0], "One of the Covenant's three bands."], f'{{band:"{key}"}}')
        files[f"band_{key}"] = [
            f"# the {name}, from the plinth at ({BX},137,{z})",
            "execute if predicate story:carries_covenant run return run tellraw @s " + say("The plinth is bare. ", "You carry the Covenant already."),
            f"execute if predicate story:carries_{key}_band run return run tellraw @s " + say("You have this one. ", f"The {name} is in your pack."),
            f"give @s {it}",
            "playsound minecraft:block.chain.place master @s ~ ~ ~ 1 1",
            "tellraw @s " + say(f"The {name}. ", "One of the Covenant's three. Its housing is beside the Great Valve."),
        ]
        tick += button(f"band_{key}", (BX + 1, 137, z), f"band_{key}", 3)
        tags.append(f"pr_band_{key}")

    files["covenant_press"] = [
        "# the Covenant's housing: three bands and Adrian's Watch make the Covenant",
        "execute if predicate story:carries_covenant run return run tellraw @s " + say("The housing is empty. ", "The Covenant is yours. The Conduit Lift opens for it."),
        "execute if predicate story:carries_copper_band if predicate story:carries_silver_band if predicate story:carries_steel_band "
        "if predicate story:carries_watch run return run function story:safeguards/covenant_open",
        "playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.8",
        "tellraw @s " + say("Three grooves and a keyhole. ", "It locks only with every band in place, and the watch to turn it."),
        missing("carries_copper_band", "the Copper Band, A. Phantum's plinth"),
        missing("carries_silver_band", "the Silver Band, L. Veyra's plinth"),
        missing("carries_steel_band", "the Steel Band, M. Vale's plinth"),
        missing("carries_watch", "Adrian's Watch, from Bi11bot"),
    ]
    files["covenant_open"] = [
        "clear @s minecraft:copper_nugget[minecraft:custom_data~{band:\"copper\"}] 1",
        "clear @s minecraft:iron_nugget[minecraft:custom_data~{band:\"silver\"}] 1",
        "clear @s minecraft:netherite_scrap[minecraft:custom_data~{band:\"steel\"}] 1",
        f"give @s {covenant_item()}",
        "playsound minecraft:block.vault.open_shutter master @s ~ ~ ~ 1 0.9",
        "playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1",
        "title @s times 10 70 20",
        'title @s title {"text":"THE COVENANT","color":"gold","bold":true}',
        'title @s subtitle {"text":"three bands, one agreement","color":"white"}',
        "tellraw @s " + say("The bands lock together and the watch turns them. ", "The Covenant comes free."),
        "tellraw @s " + tr({"text": "[quest] ", "color": "aqua", "bold": True},
                           {"text": "The Covenant: made. The Conduit Lift by the riser opens for it.", "color": "aqua"}),
    ]
    tick += button("covenant", (COV[0], COV[1], COV[2] + 1), "covenant_press")
    tags.append("pr_covenant")

    files["mine_key"] = [
        "# the old mine key, on the pump room wall: one for whoever does not carry one",
        "execute if predicate story:carries_mine_key run return run tellraw @s " + say("The hook is empty. ", "You have the key already."),
        "execute if predicate story:carries_measure run return run tellraw @s " + say("The hook is empty. ", "You have the Measure already."),
        "give @s minecraft:trial_key 1",
        "playsound minecraft:block.chain.break master @s ~ ~ ~ 1 1.2",
        "tellraw @s " + say("The old mine key. ", "It opens the vault in the crystal, in the Glitter Drop under Freetown."),
    ]
    tick += button("mine_key", KEY, "mine_key")
    tags.append("pr_mine_key")

    # the Measure, held at Keel's dry outlet: what was reported against what came
    files["measure_read"] = [
        "# holding the Measure at the mouth of Keel's dry supply main (the gauge's trough)",
        'title @s actionbar ["",{"text":"THE MEASURE   ","color":"dark_aqua","bold":true},'
        '{"text":"reported 62%","color":"yellow"},{"text":"   delivered 18%","color":"red"}]',
    ]
    tick += ["# the Measure in hand at Keel's dry outlet (the gauge trough, adventure/gauge)",
             "execute as @a[x=-52,y=64,z=100,dx=14,dy=12,dz=16] if items entity @s weapon.* minecraft:clock[minecraft:custom_data~{measure:1b}] run function story:safeguards/measure_read"]

    for name, lines in files.items():
        (FN / f"{name}.mcfunction").write_text("\n".join(lines) + "\n")
    (FN / "tick.mcfunction").write_text("\n".join(tick) + "\n")
    (CAV / "build70.mcfunction").write_text("\n".join(blocks()) + "\n")
    print(f"safeguards: {len(files)} functions, {len(blocks())} build lines; button tags: {' '.join(tags)}")


if __name__ == "__main__":
    main()
