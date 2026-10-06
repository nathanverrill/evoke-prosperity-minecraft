# --- everyone respawns at the Keel spawn, set once per player ---
execute as @a[tag=!spawnset] run spawnpoint @s -9 71 185
tag @a[tag=!spawnset] add spawnset

# --- first join: the journal and the debt ---
execute as @a[tag=!story_journal] run function story:give_journal

# --- the chip: carry it to Billbot's kiosk to wake him ---
execute as @a[tag=story_journal,tag=!story_bb,x=-103,y=64,z=147,dx=9,dy=4,dz=6] if items entity @s container.* minecraft:echo_shard run function story:activate

# --- Measure stations, strictly in order: SENSE -> COMPARE -> TRACE ---
execute if block -91 -27 -85 #minecraft:buttons[powered=true] positioned -91 -27 -85 as @p[distance=..5,tag=story_bb,tag=!m_sense] run function story:sense
execute if block -97 -31 -71 #minecraft:buttons[powered=true] positioned -97 -31 -71 as @p[distance=..5,tag=m_sense,tag=!m_compare] run function story:compare
execute if block -90 -7 -54 #minecraft:buttons[powered=true] positioned -90 -7 -54 as @p[distance=..5,tag=m_compare,tag=!m_trace] run function story:trace

# --- the choice: two levers in the pump room, armed by m_trace ---
execute if block -95 -31 -75 minecraft:lever[powered=true] if score #world story_state matches 0 positioned -95 -31 -75 as @p[distance=..6,tag=m_trace] run function story:verify
execute if block -93 -31 -75 minecraft:lever[powered=true] positioned -93 -31 -75 as @p[distance=..6,tag=m_trace,tag=!story_whatif] run function story:whatif

schedule function story:tick 2t replace
