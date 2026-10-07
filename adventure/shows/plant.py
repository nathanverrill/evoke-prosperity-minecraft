#!/usr/bin/env python3
"""Generates the Assembly Plant show (stop 2) into the story pack.

plant_bulbs.json is the live-surveyed list of the plant's 90 copper bulbs
(x, y, z, block, lit, powered), frozen 2026-10-06; every bulb is lit at
rest. The show: a power cut, then light climbing the walls level by
level and darkness climbing after it, six times over 60 s, ending with
every bulb back as it was. Each bulb keeps its own copper type and
powered flag, so a bulb next to live redstone does not toggle on the
next block update.
"""
import json, pathlib

HERE = pathlib.Path(__file__).parent
BULBS = json.loads((HERE / "plant_bulbs.json").read_text())
FN = HERE.parents[1] / "server/datapacks/story/data/story/function"
(FN / "plant").mkdir(parents=True, exist_ok=True)

LEVELS = sorted({b[1] for b in BULBS})
STEP = 3                       # show steps (2 ticks each) between levels
SWEEP = len(LEVELS) * STEP     # one climb
CYCLE = 2 * SWEEP              # light climbs, then dark climbs

def put(b, lit):
    x, y, z, name, _, powered = b
    return f"setblock {x} {y} {z} minecraft:{name}[lit={lit},powered={powered}]"

for i, y in enumerate(LEVELS):
    row = [b for b in BULBS if b[1] == y]
    (FN / f"plant/lv_{i}_on.mcfunction").write_text("\n".join(put(b, "true") for b in row) + "\n")
    (FN / f"plant/lv_{i}_off.mcfunction").write_text("\n".join(put(b, "false") for b in row) + "\n")
(FN / "plant/all_on.mcfunction").write_text("\n".join(put(b, "true") for b in BULBS) + "\n")
(FN / "plant/all_off.mcfunction").write_text("\n".join(put(b, "false") for b in BULBS) + "\n")

run = ["# one show step (every 2 ticks while #plant > 0); #plant_c counts 0.. from the start",
       "scoreboard players set #plant_c story_state 600",
       "scoreboard players operation #plant_c story_state -= #plant story_state",
       "scoreboard players remove #plant story_state 1",
       f"scoreboard players set #plant_cycle story_state {CYCLE}",
       "scoreboard players operation #plant_c story_state %= #plant_cycle story_state"]
for i in range(len(LEVELS)):
    run.append(f"execute if score #plant_c story_state matches {i*STEP} run function story:plant/lv_{i}_on")
    run.append(f"execute if score #plant_c story_state matches {SWEEP + i*STEP} run function story:plant/lv_{i}_off")
run += [
 "execute store result score #plant_b story_state run scoreboard players get #plant story_state",
 "scoreboard players operation #plant_b story_state %= #ten story_state",
 "execute if score #plant_b story_state matches 0 run playsound minecraft:block.copper_bulb.turn_on master @a 58 100 88 4 0.7",
 "execute if score #plant_b story_state matches 5 run playsound minecraft:block.anvil.use master @a 58 100 88 2 1.4",
 "particle minecraft:electric_spark 59.5 105 85 9 9 6 0.4 30 force",
 "particle minecraft:large_smoke 59.5 116 85 6 1 4 0.02 4 force",
 "execute if score #plant story_state matches ..0 run function story:plant_end",
 ""]
(FN / "plant_run.mcfunction").write_text("\n".join(run))
(FN / "plant_start.mcfunction").write_text("\n".join([
 "# START ASSEMBLY LINE: a 60 s show, then it resets itself. Anyone, any time.",
 "scoreboard players set #plant story_state 600",
 "function story:plant/all_off",
 "playsound minecraft:block.beacon.deactivate master @a 58 100 88 4 0.5",
 "playsound minecraft:block.piston.extend master @a 58 100 88 4 0.5",
 'title @a[x=44,y=88,z=72,dx=30,dy=30,dz=30] actionbar {text:"ASSEMBLY LINE: STARTING",color:"gold",bold:true}',
 ""]))
(FN / "plant_end.mcfunction").write_text("\n".join([
 "# restore the resting state; also run at load, so an interrupted show heals on boot",
 "scoreboard players set #plant story_state 0",
 "function story:plant/all_on",
 "setblock 54 96 92 minecraft:lever[face=wall,facing=south,powered=false]",
 ""]))
print(f"plant show: {len(BULBS)} bulbs, {len(LEVELS)} levels, cycle {CYCLE} steps")
