# Runs once on each live trader body that predates 2026-11-13 (story:tick), whenever its chunk loads:
# lanterns cost 8 emeralds each (were 2 for 1; soul lanterns 1), and Odalys no longer sells the Lift Pass.
# Matches trades by what they sell, not by position. Bodies placed by npc_talk:place since then already agree.
data modify entity @s Offers.Recipes[{sell:{id:"minecraft:lantern"}}].buy.count set value 8
data modify entity @s Offers.Recipes[{sell:{id:"minecraft:lantern"}}].sell.count set value 1
data modify entity @s Offers.Recipes[{sell:{id:"minecraft:soul_lantern"}}].buy.count set value 8
data modify entity @s Offers.Recipes[{sell:{id:"minecraft:soul_lantern"}}].sell.count set value 1
data remove entity @s Offers.Recipes[{sell:{id:"minecraft:paper",components:{"minecraft:custom_data":{liftpass:1b}}}}]
tag @s add trades_20261113
