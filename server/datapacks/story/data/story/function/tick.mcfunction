# --- everyone respawns at the Keel spawn, set once per player ---
execute as @a[tag=!spawnset] run spawnpoint @s -9 71 185
tag @a[tag=!spawnset] add spawnset

# --- first join: welcome, guide, starter kit ---
execute as @a[tag=!story_journal] run function story:give_journal

# --- the workshop: each player's own chip and pickaxe, on first entry ---
# (Bi11bot wakes from his button, npc_talk, when the presser carries a chip)
execute as @a[tag=!story_kit,x=-103,y=64,z=147,dx=9,dy=4,dz=6] run function story:workshop_kit

# --- Measure stations, strictly in order: SENSE -> COMPARE -> TRACE ---
execute if block -91 -27 -85 #minecraft:buttons[powered=true] positioned -91 -27 -85 as @p[distance=..5,tag=story_bb,tag=!m_sense] run function story:sense
execute if block -97 -31 -71 #minecraft:buttons[powered=true] positioned -97 -31 -71 as @p[distance=..5,tag=m_sense,tag=!m_compare] run function story:compare
execute if block -90 -7 -54 #minecraft:buttons[powered=true] positioned -90 -7 -54 as @p[distance=..5,tag=m_compare,tag=!m_trace] run function story:trace

# --- the choice: two levers in the pump room, armed by m_trace ---
execute if block -95 -31 -75 minecraft:lever[powered=true] if score #world story_state matches 0 positioned -95 -31 -75 as @p[distance=..6,tag=m_trace] run function story:verify
execute if block -93 -31 -75 minecraft:lever[powered=true] positioned -93 -31 -75 as @p[distance=..6,tag=m_trace,tag=!story_whatif] run function story:whatif

# --- lecterns keep their books: a reader may take a copy, the next finds one ---
execute if block -92 65 149 minecraft:lectern[has_book=false] run function story:lectern_letter
execute if block -46 -39 -91 minecraft:lectern[has_book=false] run function cavern:build16

schedule function story:tick 2t replace
