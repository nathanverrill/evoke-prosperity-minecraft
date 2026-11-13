# A complete fresh start for one player (from story:tick, once per player per reset generation, so
# players offline at the time are reset when they next join). Op status is kept.
clear @s
item replace entity @s enderchest.0 with minecraft:air
item replace entity @s enderchest.1 with minecraft:air
item replace entity @s enderchest.2 with minecraft:air
item replace entity @s enderchest.3 with minecraft:air
item replace entity @s enderchest.4 with minecraft:air
item replace entity @s enderchest.5 with minecraft:air
item replace entity @s enderchest.6 with minecraft:air
item replace entity @s enderchest.7 with minecraft:air
item replace entity @s enderchest.8 with minecraft:air
item replace entity @s enderchest.9 with minecraft:air
item replace entity @s enderchest.10 with minecraft:air
item replace entity @s enderchest.11 with minecraft:air
item replace entity @s enderchest.12 with minecraft:air
item replace entity @s enderchest.13 with minecraft:air
item replace entity @s enderchest.14 with minecraft:air
item replace entity @s enderchest.15 with minecraft:air
item replace entity @s enderchest.16 with minecraft:air
item replace entity @s enderchest.17 with minecraft:air
item replace entity @s enderchest.18 with minecraft:air
item replace entity @s enderchest.19 with minecraft:air
item replace entity @s enderchest.20 with minecraft:air
item replace entity @s enderchest.21 with minecraft:air
item replace entity @s enderchest.22 with minecraft:air
item replace entity @s enderchest.23 with minecraft:air
item replace entity @s enderchest.24 with minecraft:air
item replace entity @s enderchest.25 with minecraft:air
item replace entity @s enderchest.26 with minecraft:air
xp set @s 0 levels
xp set @s 0 points
gamemode survival @s
effect clear @s
advancement revoke @s everything
recipe take @s *
scoreboard players reset @s
tag @s remove bb_link_told
tag @s remove bb2_welcomed
tag @s remove halyard_spawned
tag @s remove halyard_pass
tag @s remove lamp_lit
tag @s remove lamp_now
tag @s remove lamp_pool
tag @s remove lamp_ruin
tag @s remove met_beth
tag @s remove met_bouncer
tag @s remove met_billbot
tag @s remove met_carrier
tag @s remove met_chuzz
tag @s remove met_ethan
tag @s remove met_fredster
tag @s remove met_jim
tag @s remove met_saltmar
tag @s remove met_wellkeep
tag @s remove oasis_gate_warned
tag @s remove oasis_granted
tag @s remove oasis_lift_go
tag @s remove panel_used
tag @s remove reward_halyard
tag @s remove reward_tank
tag @s remove roomA
tag @s remove roomB
tag @s remove spawnset
tag @s remove spawnset2
tag @s remove spawnset3
tag @s remove spawnset4
tag @s remove story_bb
tag @s remove story_gift
tag @s remove story_study
tag @s remove story_tank
tag @s remove story_journal
tag @s remove story_kit
tag @s remove story_measure
tag @s remove story_won
tag @s remove struck
tag @s remove watch_ok
tag @s remove pr_sense
tag @s remove pr_compare
tag @s remove pr_trace
tag @s remove pr_bell
tag @s remove pr_part_filter
tag @s remove pr_part_notes
tag @s remove pr_part_core
tag @s remove pr_part_coupling
tag @s remove pr_seal
tag @s remove pr_band_copper
tag @s remove pr_band_silver
tag @s remove pr_band_steel
tag @s remove pr_covenant
tag @s remove pr_mine_key
effect give @s minecraft:instant_health 1 10 true
effect give @s minecraft:saturation 1 10 true
# spawnset and story_journal are gone: story:tick sends them to spawn and gives the kit again
tag @s remove reset_g1
tag @s add reset_g2
