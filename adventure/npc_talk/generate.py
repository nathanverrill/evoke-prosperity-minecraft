"""Generates server/datapacks/npc_talk from lines.json (authoring source).

Zero free-text design: every NPC gets a physical button; pressing it
plays the NPC's greeting once per player, then rotates their lines in
order. Pure datapack -- tellraw from functions, per-player rotation via
one scoreboard per NPC, greeting via a tag. The runtime has no JSON and
no mod involvement. Button coordinates are frozen after live ground
checks. Bi11bot is silent until the presser carries a chip; that press
wakes him (story:activate).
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
  "billbot":  (-104, 66, 231, "stone_button[face=wall,facing=east]"),   # on his booth in the apartment (moved with the house, cavern:opening/clone)
  "jim":      (-139, 66, 169, "stone_button[face=floor]"),
  "beth":     ( -46, 70, 159, "stone_button[face=floor]"),
  "chuzz":    ( -32, 65, 185, "stone_button[face=wall,facing=south]"),   # stall fronts, street side
  "ethan":    ( -26, 65, 185, "stone_button[face=wall,facing=south]"),
  "fredster": ( -23, 65, 197, "stone_button[face=wall,facing=north]"),
  "bouncer":  ( -62, 66, 250, "stone_button[face=floor]"),              # The Last Chance, at the counter
  "saltmar":  (  66, 93, 102, "stone_button[face=floor]"),              # Halyard plaza, by the service-lift sign
  "carrier":  (  80,-45,  57, "stone_button[face=floor]"),              # Freetown, the arrival ruin
  "wellkeep": ( 549, 65, 292, "stone_button[face=floor]"),              # Ghost Keel, the square by the well
}

def tellraw(name, text):
    label = LINES[name].get("display", "Bi11bot" if name == "billbot" else name.capitalize())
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
    tick.append(f"execute if block {x} {y} {z} #minecraft:buttons[powered=true] positioned {x} {y} {z} as @p[distance=..8,tag=!pr_{name}] run function npc_talk:say/{name}")
    tick.append(f"execute if block {x} {y} {z} #minecraft:buttons[powered=true] positioned {x} {y} {z} run tag @p[distance=..8] add pr_{name}")
    tick.append(f"execute unless block {x} {y} {z} #minecraft:buttons[powered=true] run tag @a remove pr_{name}")
tick.append("schedule function npc_talk:tick 2t replace")

place = ["# One-shot: the buttons (and pen name signs) beside each NPC."]
for name, (x, y, z, state) in BUTTONS.items():
    if "face=floor" in state:
        place.append(f"setblock {x} {y-1} {z} minecraft:polished_deepslate")
    place.append(f"setblock {x} {y} {z} minecraft:{state}")
# retire the first pen layout: buttons and signs inside the stalls
for x, y, z in ((-34, 66, 181), (-31, 66, 181), (-27, 66, 182), (-34, 65, 182), (-31, 65, 182), (-27, 65, 183)):
    place.append(f"setblock {x} {y} {z} minecraft:air")
# name signs above each serving window, facing the street; the bouncer's stands beside his button
for name, sx, sy, sz, sign in (("chuzz", -32, 67, 185, "oak_wall_sign[facing=south]"),
                               ("ethan", -26, 67, 185, "oak_wall_sign[facing=south]"),
                               ("fredster", -23, 67, 197, "oak_wall_sign[facing=north]"),
                               ("bouncer", -63, 66, 250, "oak_sign[rotation=0]"),
                               ("billbot", -104, 67, 232, "oak_wall_sign[facing=east]"),
                               ("saltmar", 65, 93, 102, "oak_sign[rotation=4]"),
                               ("carrier", 79, -45, 57, "oak_sign[rotation=4]"),
                               ("wellkeep", 550, 65, 292, "oak_sign[rotation=12]")):
    label = LINES[name].get("display", "Bi11bot" if name == "billbot" else name.capitalize())
    last = "" if name == "billbot" else "tap: pay debt" if name == "bouncer" else "click: trade"
    place.append(f'setblock {sx} {sy} {sz} minecraft:{sign}{{front_text:{{messages:["{label}","{LINES[name]['sign']}","button: talk","{last}"]}}}}')

# Market traders: a body behind each pen button, trades from lines.json.
# NoAI keeps the profession without a workstation; maxUses is effectively
# unlimited because NoAI villagers never restock, and one player must not
# be able to empty a trade for everyone after them.
TRADERS = {   # name: (x, y, z, yaw, profession)  -- behind each serving window
  "chuzz":    (-31.5, 65, 183.5,   0, "toolsmith"),
  "ethan":    (-25.5, 65, 183.5,   0, "farmer"),
  "fredster": (-22.5, 65, 199.5, 180, "mason"),
  "bouncer":  (-61.5, 66, 252.5, 180, "weaponsmith"),   # behind the counter
}
def offer(t):
    """[buy, n, sell, n], or a dict for named items, a second price slot or item components."""
    if isinstance(t, list):
        t = {"buy": t[:2], "sell": t[2:]}
    comp = dict(t.get("components", {}))
    if "name" in t:
        comp["minecraft:custom_name"] = f'{{text:"{t["name"]}",italic:false}}'
    if "lore" in t:
        comp["minecraft:lore"] = f'[{{text:"{t["lore"]}",color:"gray"}}]'
    sell = f'id:"minecraft:{t["sell"][0]}",count:{t["sell"][1]}'
    if comp:
        sell += ",components:{" + ",".join(f'"{k}":{v}' for k, v in comp.items()) + "}"
    buyb = f',buyB:{{id:"minecraft:{t["buyB"][0]}",count:{t["buyB"][1]}}}' if "buyB" in t else ""
    return (f'{{buy:{{id:"minecraft:{t["buy"][0]}",count:{t["buy"][1]}}}{buyb},sell:{{{sell}}},'
            f'maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f}}')

place.append("kill @e[type=minecraft:villager,tag=keel_pen_ethan]")
for name, (tx, ty, tz, yaw, prof) in TRADERS.items():
    offers = ",".join(offer(t) for t in LINES[name]["trades"])
    place.append(f"kill @e[type=minecraft:villager,tag=npc_body_{name}]")
    place.append(f'summon minecraft:villager {tx} {ty} {tz} {{Tags:["npc_body_{name}"],'
                 f'CustomName:"{LINES[name].get('display', name.capitalize())}",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,'
                 f'PersistenceRequired:1b,Silent:1b,Rotation:[{yaw}f,0f],Xp:1,'
                 f'VillagerData:{{profession:"minecraft:{prof}",level:5,type:"minecraft:plains"}},'
                 f'Offers:{{Recipes:[{offers}]}}}}')

# Wandering traders (2026-10-08): the blue robe as a costume, fixed in place
# like the market traders. The natural ones -- random spawns with llamas that
# despawn after an hour -- are removed on the tick so only these three exist.
WANDERERS = {   # name: (x, y, z, yaw)
  "saltmar":  (66.5, 93, 100.5, 90),     # Halyard plaza, beside the service lift
  "carrier":  (80.5, -45, 54.5, -90),    # Freetown, the arrival ruin
  "wellkeep": (547.5, 65, 292.5, 180),   # Ghost Keel, the square by the well
}
for name, (tx, ty, tz, yaw) in WANDERERS.items():
    offers = ",".join(offer(t) for t in LINES[name]["trades"])
    place.append(f"kill @e[type=minecraft:wandering_trader,tag=npc_body_{name}]")
    place.append(f'summon minecraft:wandering_trader {tx} {ty} {tz} {{Tags:["npc_body_{name}","npc_trader"],'
                 f'CustomName:"{LINES[name]["display"]}",CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,'
                 f'PersistenceRequired:1b,Silent:1b,Rotation:[{yaw}f,0f],DespawnDelay:0,'
                 f'Offers:{{Recipes:[{offers}]}}}}')
tick.insert(1, "kill @e[type=minecraft:wandering_trader,tag=!npc_trader]")
tick.insert(2, "kill @e[type=minecraft:trader_llama]")

# Shops: traders without dialogue (shops.json), same rules as the market
# traders: no AI, unlimited uses, re-summoned idempotently by place.
SHOPS = json.loads((pathlib.Path(__file__).parent / "shops.json").read_text())
for sid, s in SHOPS.items():
    offers = ",".join(
        f'{{buy:{{id:"minecraft:{b}",count:{bn}}},sell:{{id:"minecraft:{i}",count:{n}}},'
        f'maxUses:999999,rewardExp:0b,xp:0,priceMultiplier:0f}}' for b, bn, i, n in s["trades"])
    x, y, z = s["pos"]
    place.append(f"kill @e[type=minecraft:villager,tag=npc_shop_{sid}]")
    place.append(f'summon minecraft:villager {x} {y} {z} {{Tags:["npc_shop_{sid}"],CustomName:"{s['name']}",'
                 f'CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Rotation:[{s['yaw']}f,0f],Xp:1,'
                 f'VillagerData:{{profession:"minecraft:{s['profession']}",level:5,type:"minecraft:plains"}},'
                 f'Offers:{{Recipes:[{offers}]}}}}')

for name, (x, y, z, state) in BUTTONS.items():
    d = LINES[name]
    say = []
    say.append(f"scoreboard players add @s talked_{name} 1")
    if name == "billbot":
        say.append("execute if entity @s[tag=!story_bb] unless items entity @s container.* minecraft:echo_shard unless items entity @s weapon.offhand minecraft:echo_shard run return run function story:bb_locked")
        say.append("execute if entity @s[tag=!story_bb] run return run function story:activate")
        say.append("execute if entity @s[tag=story_bb,tag=!story_measure] if items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] run return run function story:measure_return")
        say.append("execute if entity @s[tag=story_bb,tag=!story_measure] unless items entity @s container.* minecraft:trial_key unless items entity @s container.* minecraft:clock[minecraft:custom_data~{measure:1b}] run give @s minecraft:trial_key 1")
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
