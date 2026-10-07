# every second: the lamp board flips and the pumps pound
execute if block -99 -29 -67 minecraft:redstone_block run return run function story:pump_dark
fill -99 -29 -67 -96 -29 -67 minecraft:redstone_block
playsound minecraft:block.piston.contract master @a -95 -30 -75 3 0.5
playsound minecraft:block.water.ambient master @a -95 -30 -75 3 0.8
