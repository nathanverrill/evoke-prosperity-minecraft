# basin_qol (oasis overlay, the sandbox): the tick loop is self-scheduling
# (schedule ... replace) instead of a #minecraft:tick tag: tick/load tags
# only arm on a real server boot, not on /reload, so a tag-based loop
# can't be brought live on a running managed host without a restart. The
# #minecraft:load tag arms the loop at every future boot, and
# `schedule ... replace` guarantees exactly one scheduled instance no
# matter how many times load runs. Re-arm after /reload:
#   function basin_qol:load
# 2026-10-08: the legacy mailbox/quest objectives (stipendDue, balanceWipe,
# pickaxeStationVisited, mineEntranceVisited, keelExplored) are gone with
# the platform bridge they fed; see tick.mcfunction.
schedule function basin_qol:tick 2t replace
