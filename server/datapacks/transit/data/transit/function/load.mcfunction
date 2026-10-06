# Arms the self-scheduling tick. After /reload this must be run by hand
# (load/tick tags only re-fire on a real boot -- see docs/DATAPACKS.md).
schedule function transit:tick 2t replace
