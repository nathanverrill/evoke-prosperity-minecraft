"""Generates server/datapacks/npc_talk from lines.json (authoring source).

Zero free-text design: every NPC gets a physical button; pressing it
plays the NPC's greeting once per player, then rotates their lines in
order. Pure datapack -- tellraw from functions, per-player rotation via
one scoreboard per NPC, greeting via a tag. The runtime has no JSON and
no mod involvement. Button coordinates are frozen after live ground
checks. B1llbot's pre-activation line is gated on the story_bb tag.
"""
import json, pathlib

SRC = pathlib.Path(__file__).parent / "lines.json"
OUT = pathlib.Path(__file__).resolve().parents[2] / "server/datapacks/npc_talk"
FN = OUT / "data/npc_talk/function"
(FN / "say").mkdir(parents=True, exist_ok=True)
(OUT / "data/minecraft/tags/function").mkdir(parents=True, exist_ok=True)

(OUT/"pack.mcmeta").write_text(json.dumps({"pack":{"pack_format":48,
  "description":"Button-driven NPC dialogue: no chat, no JSON, no mods -- press the button beside each character"}}, indent=2))
(OUT/"data/minecraft/tags/function/load.json").write_text('{ "values": ["npc_talk:load"] }\n')

LINES = json.loads(SRC.read_text())

# (name, button x y z, button blockstate)  -- live ground-checked
BUTTONS = {
  "billbot":  (-102, 66, 150, "stone_button[face=wall,facing=east]"),
  "jim":      (-139, 66, 169, "stone_button[face=floor]"),
  "beth":     ( -46, 70, 159, "stone_button[face=floor]"),
  "benjamin": ( -61, 66, 204, "stone_button[face=floor]"),
  "craig":    ( -66, 66, 217, "stone_button[face=floor]"),
  "chuzz":    ( -34, 66, 181, "stone_button[face=floor]"),
  "ethan":    ( -31, 66, 181, "stone_button[face=floor]"),
  "fredster": ( -27, 66, 182, "stone_button[face=floor]"),
}

def tellraw(name, text):
    label = name.capitalize() if name != "billbot" else "B1llbot"
    payload = json.dumps(["", {"text": f"{label}: ", "color": "gold", "bold": True},
                          {"text": text, "color": "white"}])
    return f"tellraw @s {payload}"

load = ["# Button-driven NPC dialogue. Re-arm after /reload: function npc_talk:load"]
tick = ["# One press = one line. Latch per button; rotation per player per NPC."]
for name in BUTTONS:
    load.append(f"scoreboard objectives add rot_{name} dummy")
    load.append(f"scoreboard objectives add talked_{name} dummy")
    n = len(LINES[name]["lines"])
    load.append(f"scoreboard players set #n rot_{name} {n}")
load.append("schedule function npc_talk:tick 2t replace")

for name, (x, y, z, state) in BUTTONS.items():
    tick.append(f"execute if block {x} {y} {z} #minecraft:buttons[powered=true] positioned {x} {y} {z} as @p[distance=..5,tag=!pr_{name}] run function npc_talk:say/{name}")
    tick.append(f"execute if block {x} {y} {z} #minecraft:buttons[powered=true] positioned {x} {y} {z} run tag @p[distance=..5] add pr_{name}")
    tick.append(f"execute unless block {x} {y} {z} #minecraft:buttons[powered=true] run tag @a remove pr_{name}")
tick.append("schedule function npc_talk:tick 2t replace")

place = ["# One-shot: the buttons (and pen name signs) beside each NPC."]
for name, (x, y, z, state) in BUTTONS.items():
    if "face=floor" in state:
        place.append(f"setblock {x} {y-1} {z} minecraft:polished_deepslate")
    place.append(f"setblock {x} {y} {z} minecraft:{state}")
for name, sx, sz in (("chuzz", -34, 182), ("ethan", -31, 182), ("fredster", -27, 183)):
    label = name.capitalize()
    place.append(f'setblock {sx} 65 {sz} minecraft:oak_wall_sign[facing=south]{{front_text:{{messages:["{{\\"text\\":\\"\\"}}","{{\\"text\\":\\"{label}\\"}}","{{\\"text\\":\\"press to talk\\"}}","{{\\"text\\":\\"\\"}}"]}}}}')

for name, (x, y, z, state) in BUTTONS.items():
    d = LINES[name]
    say = []
    say.append(f"scoreboard players add @s talked_{name} 1")
    if name == "billbot":
        pre = tellraw(name, d["greeting"]).replace("tellraw @s ", "")
        say.append(f'execute if entity @s[tag=!story_bb] run return run tellraw @s {pre}')
    else:
        g = tellraw(name, d["greeting"]).replace("tellraw @s ", "")
        say.append(f'execute if entity @s[tag=!met_{name}] run tag @s add met_{name}')
        say.append(f'execute if score @s talked_{name} matches 1 run return run tellraw @s {g}')
    say.append(f"scoreboard players add @s rot_{name} 1")
    say.append(f"scoreboard players operation @s rot_{name} %= #n rot_{name}")
    for i, line in enumerate(d["lines"]):
        say.append(f"execute if score @s rot_{name} matches {i} run " + tellraw(name, line))
    (FN/"say"/f"{name}.mcfunction").write_text("\n".join(say) + "\n")

(FN/"load.mcfunction").write_text("\n".join(load) + "\n")
(FN/"tick.mcfunction").write_text("\n".join(tick) + "\n")
(FN/"place.mcfunction").write_text("\n".join(place) + "\n")
print("npc_talk generated:", len(BUTTONS), "NPCs")
