# --- full reset (generation g2, 2026-10-15): each player once, online now or when they next join ---
execute as @a[tag=!reset_g2] run function story:reset_player

# --- builders: players tagged `builder` stay in creative (the server resets everyone to survival on join).
# To stop: tag <name> remove builder, then gamemode survival <name>. Names listed here get the tag when they next join.
tag @a[name=spicy_farkel,tag=!builder] add builder
tag @a[name=".prettyPRVLG8260",tag=!builder] add builder
gamemode creative @a[tag=builder,gamemode=survival]

# --- everyone joins and respawns in Bi11bot's room in Adrian's apartment, set once per player ---
execute as @a[tag=!spawnset] run spawnpoint @s -101 65 232 90 0
execute as @a[tag=!spawnset] run tp @s -100.5 65 232.5 facing -105.5 66.5 232.5
tag @a[tag=!spawnset] add spawnset
# the spawn moved (2026-10-15, to Bi11bot's room): players set before get the new spawnpoint once, without being moved
execute as @a[tag=!spawnset4] run spawnpoint @s -101 65 232 90 0
tag @a[tag=!spawnset4] add spawnset4

# --- first join: welcome, guide, starter kit ---
execute as @a[tag=!story_journal] run function story:give_journal

# --- Adrian's study, upstairs in the apartment: its gear once per player, on walking in ---
execute as @a[tag=!story_study,x=-107,y=70,z=224,dx=14,dy=3,dz=11] run function story:study

# --- the top of the Fuel Works tank: Adrian's Spyglass, once per player, on arriving ---
execute as @a[tag=!story_tank,x=-170,y=108,z=101,dx=10,dy=2,dz=10] run function story:tank_top

# --- Bi11bot greets a player who walks up to him, once per player ---
execute as @a[tag=!story_bb,x=-105.5,y=66,z=232.5,distance=..4] run function story:activate

# --- Adrian's Watch: hold it and crouch for three seconds to go back to Bi11bot's room (any clock but the Measure) ---
tag @a remove watch_ok
execute as @a[predicate=story:sneaking] if items entity @s weapon.mainhand minecraft:clock unless items entity @s weapon.mainhand minecraft:clock[minecraft:custom_data~{measure:1b}] run tag @s add watch_ok
scoreboard players reset @a[tag=!watch_ok] watch_hold
execute as @a[tag=watch_ok] unless score @s watch_cd matches 1.. run function story:watch/hold
scoreboard players remove @a[scores={watch_cd=1..}] watch_cd 1

# (Adrian's pickaxe is Vinnie's first trade now, not a gift in the back office: story:office_kit is retired)

# --- Site 6: three optional readouts, any order; one line per press ---
execute if block -91 -27 -85 #minecraft:buttons[powered=true] positioned -91 -27 -85 as @p[distance=..5,tag=!pr_sense] run function story:sense
execute if block -91 -27 -85 #minecraft:buttons[powered=true] positioned -91 -27 -85 run tag @p[distance=..5] add pr_sense
execute unless block -91 -27 -85 #minecraft:buttons[powered=true] run tag @a remove pr_sense
execute if block -97 -31 -71 #minecraft:buttons[powered=true] positioned -97 -31 -71 as @p[distance=..5,tag=!pr_compare] run function story:compare
execute if block -97 -31 -71 #minecraft:buttons[powered=true] positioned -97 -31 -71 run tag @p[distance=..5] add pr_compare
execute unless block -97 -31 -71 #minecraft:buttons[powered=true] run tag @a remove pr_compare
execute if block -90 -7 -54 #minecraft:buttons[powered=true] positioned -90 -7 -54 as @p[distance=..5,tag=!pr_trace] run function story:trace
execute if block -90 -7 -54 #minecraft:buttons[powered=true] positioned -90 -7 -54 run tag @p[distance=..5] add pr_trace
execute unless block -90 -7 -54 #minecraft:buttons[powered=true] run tag @a remove pr_trace

# --- trader bodies from before 2026-11-13 get the new lantern prices and lose the Lift Pass, once each, when loaded
execute as @e[tag=npc_body_ethan,tag=!trades_20261113] run function story:migrate/trades_20261113
execute as @e[tag=npc_body_fredster,tag=!trades_20261113] run function story:migrate/trades_20261113
execute as @e[tag=npc_body_saltmar,tag=!trades_20261113] run function story:migrate/trades_20261113

# --- the safeguards (adventure/safeguards): the Seal's benches and housing, the Covenant's plinths
# and housing, the old mine key, the Measure read at Keel's dry outlet
function story:safeguards/tick

# --- START MAIN PUMP: the lever starts the show if it is resting ---
execute if block -95 -31 -75 minecraft:lever[powered=true] if score #pump story_state matches 0 run function story:pump_start
execute if score #pump story_state matches 1.. run function story:pump_run
# Freetown canals stay dry while the pump rests: water left in chunks that
# unloaded mid-flood is cleared within 10 s of them loading again
execute if score #pump story_state matches 0 if score #valve story_state matches 0 run scoreboard players add #dry story_state 1
execute if score #dry story_state matches 100.. run function story:flood/drain
execute if score #dry story_state matches 100.. run scoreboard players set #dry story_state 0

# --- START ASSEMBLY LINE: the Halyard plant lever ---
execute if block 54 96 92 minecraft:lever[powered=true] if score #plant story_state matches 0 run function story:plant_start
execute if score #plant story_state matches 1.. run function story:plant_run

# --- OPEN THE GREAT VALVE: the Oasis lever ---
execute if block 79 137 1010 minecraft:lever[powered=true] if score #valve story_state matches 0 run function story:valve_start
execute if score #valve story_state matches 1.. run function story:valve_run

# --- the bell at Ghost Keel: the grand finale ---
execute if block 549 66 285 #minecraft:buttons[powered=true] if score #final story_state matches 0 run function story:final_start
# the bell, per player: with all three Things it is the win; without, it says what is missing
execute if block 549 66 285 #minecraft:buttons[powered=true] positioned 549 66 285 as @p[distance=..6,tag=!pr_bell] run function story:bell_press
execute if block 549 66 285 #minecraft:buttons[powered=true] positioned 549 66 285 run tag @p[distance=..6] add pr_bell
execute unless block 549 66 285 #minecraft:buttons[powered=true] run tag @a remove pr_bell
execute if score #final story_state matches 1.. run function story:final_run
execute if score #final story_state matches 0 if score #dry story_state matches 99 run function story:final_end

# --- Keel cache chests refill every 5 minutes (empty, nobody near) ---
scoreboard players add #cache story_state 1
execute if score #cache story_state matches 3000.. run function story:cache/refill
execute if score #cache story_state matches 3000.. run scoreboard players set #cache story_state 0

# --- The Last Chance: a few marquee bulbs blink while someone is near ---
execute if entity @a[x=-68,y=80,z=248,distance=..96] run function story:casino/flicker

# --- a lantern in hand lights the way: night vision while it is held ---
# (12 s, refreshed every run, so the effect never reaches its flicker; cleared
# the moment the lantern is put away, and only for players this gave it to)
tag @a remove lamp_now
execute as @a if items entity @s weapon.* #story:lamps run tag @s add lamp_now
effect clear @a[tag=lamp_lit,tag=!lamp_now] minecraft:night_vision
tag @a[tag=!lamp_now] remove lamp_lit
effect give @a[tag=lamp_now] minecraft:night_vision 12 0 true
tag @a[tag=lamp_now] add lamp_lit

# --- parkour finishes: the Works kit (tank top), the Summit Runner set (Halyard tower) ---
execute if block -167 109 108 #minecraft:buttons[powered=true] positioned -167 109 108 as @p[distance=..5,tag=!pr_rw_tank] run function story:reward/tank
execute if block -167 109 108 #minecraft:buttons[powered=true] positioned -167 109 108 run tag @p[distance=..5] add pr_rw_tank
execute unless block -167 109 108 #minecraft:buttons[powered=true] run tag @a remove pr_rw_tank
execute if block -7 120 125 #minecraft:buttons[powered=true] positioned -7 120 125 as @p[distance=..5,tag=!pr_rw_halyard] run function story:reward/halyard
execute if block -7 120 125 #minecraft:buttons[powered=true] positioned -7 120 125 run tag @p[distance=..5] add pr_rw_halyard
execute unless block -7 120 125 #minecraft:buttons[powered=true] run tag @a remove pr_rw_halyard

# --- Freetown lantern posts: one lantern per player per post ---
execute if block 65 -44 43 #minecraft:buttons[powered=true] positioned 65 -44 43 as @p[distance=..5,tag=!pr_lamp_ruin] run function story:lamp_ruin
execute if block 65 -44 43 #minecraft:buttons[powered=true] positioned 65 -44 43 run tag @p[distance=..5] add pr_lamp_ruin
execute unless block 65 -44 43 #minecraft:buttons[powered=true] run tag @a remove pr_lamp_ruin

execute if block 66 -45 90 #minecraft:buttons[powered=true] positioned 66 -45 90 as @p[distance=..5,tag=!pr_lamp_pool] run function story:lamp_pool
execute if block 66 -45 90 #minecraft:buttons[powered=true] positioned 66 -45 90 run tag @p[distance=..5] add pr_lamp_pool
execute unless block 66 -45 90 #minecraft:buttons[powered=true] run tag @a remove pr_lamp_pool

# --- the station books: one lectern per switch; a copy comes back when the book is taken ---
execute if block -92 38 187 minecraft:lectern[has_book=false] run function story:book/funnel
execute if block 61 -45 54 minecraft:lectern[has_book=false] run function story:book/freetown_booth
execute if block 51 95 91 minecraft:lectern[has_book=false] run function story:book/plant
execute if block 77 136 1010 minecraft:lectern[has_book=false] run function story:book/valve
execute if block 87 136 1014 minecraft:lectern[has_book=false] run function story:book/conduit_lift
execute if block 551 65 286 minecraft:lectern[has_book=false] run function story:book/bell
execute if block -79 66 252 minecraft:lectern[has_book=false] run function story:book/office
execute if block -46 -39 -91 minecraft:lectern[has_book=false] run function story:book/hall
execute if block 52 93 96 minecraft:lectern[has_book=false] run function story:book/halyard

# --- Halyard's gate: the city (its box above y 88) is for whoever carries the Measure; staff carry the halyard_pass tag ---
execute as @a[x=-45,y=88,z=50,dx=160,dy=232,dz=142,tag=!halyard_pass,gamemode=!creative,gamemode=!spectator] unless predicate story:carries_measure run function story:halyard_gate
schedule function story:tick 2t replace
