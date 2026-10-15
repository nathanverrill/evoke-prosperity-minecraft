# v64: the apartment's workstations upstairs to the study, along the front wall either side of the bed: crafting, smithing, grindstone, cartography, furnace, barrel (cloned, so contents come too). Force-load chunks [-7,13] [-7,14] [-6,13] [-6,14] first.
execute if block -107 65 231 minecraft:crafting_table run clone -107 65 231 -107 65 231 -106 70 235 replace
execute if block -107 65 233 minecraft:smithing_table run clone -107 65 233 -107 65 233 -105 70 235 replace
execute if block -107 65 235 minecraft:grindstone run clone -107 65 235 -107 65 235 -104 70 235 replace
execute if block -98 65 229 minecraft:cartography_table run clone -98 65 229 -98 65 229 -103 70 235 replace
execute if block -93 65 234 minecraft:furnace run clone -93 65 234 -93 65 234 -99 70 235 replace
execute if block -93 65 235 minecraft:barrel run clone -93 65 235 -93 65 235 -98 70 235 replace
execute if block -106 70 235 minecraft:crafting_table run setblock -107 65 231 minecraft:air
execute if block -105 70 235 minecraft:smithing_table run setblock -107 65 233 minecraft:air
execute if block -104 70 235 minecraft:grindstone run setblock -107 65 235 minecraft:air
execute if block -103 70 235 minecraft:cartography_table run setblock -98 65 229 minecraft:air
execute if block -99 70 235 minecraft:furnace run setblock -93 65 234 minecraft:air
execute if block -98 70 235 minecraft:barrel run setblock -93 65 235 minecraft:air
kill @e[type=minecraft:item,x=-110,y=60,z=221,dx=22,dy=20,dz=18]
