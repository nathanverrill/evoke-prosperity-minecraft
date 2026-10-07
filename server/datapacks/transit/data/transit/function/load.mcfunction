# Arms the self-scheduling tick. After /reload this must be run by hand
# (load/tick tags only re-fire on a real boot -- see docs/DATAPACKS.md).
schedule function transit:tick 2t replace
scoreboard objectives add transit_btn dummy
# station chunks stay loaded so a parked cart is always seen, never duplicated
forceload add -98 -86
forceload add -61 -62
forceload add -141 166
forceload add -100 -86
forceload add -144 170
forceload add -70 61
