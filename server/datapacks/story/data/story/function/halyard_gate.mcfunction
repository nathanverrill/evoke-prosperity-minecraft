# A player in Halyard without the Measure (and without the staff tag halyard_pass) is turned back to the Waterworks.
tp @s 2.5 65 214.5 180 0
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.6
tellraw @s ["",{"text":"Halyard's gate did not open. ","color":"gray","italic":true},{"text":"Only whoever carries the Measure may go up.","color":"white"}]
