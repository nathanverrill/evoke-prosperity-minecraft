# Arms the self-scheduling tick. After /reload this must be run by hand
# (load/tick tags only re-fire on a real boot -- see docs/DATAPACKS.md).
schedule function transit:tick 2t replace
# the cart lines are retired (cavern:build42): their stations need no forceloaded chunks now
forceload remove -98 -86
forceload remove -61 -62
forceload remove -141 166
forceload remove -100 -86
forceload remove -144 170
forceload remove -70 61
