tag @s add m_sense
playsound minecraft:block.copper_bulb.turn_on master @s ~ ~ ~ 1 0.8
tellraw @s ["",{"text":"[SENSE] ","color":"aqua","bold":true},{"text":"Direct line reading, Keel feed: FLOW 2.1% of rated. Pipe wall cold. Sediment ring far above current level -- this main ran full once.","color":"white"}]
tellraw @s ["",{"text":"Next: COMPARE, at the record board in the pump station.","color":"gray","italic":true}]
