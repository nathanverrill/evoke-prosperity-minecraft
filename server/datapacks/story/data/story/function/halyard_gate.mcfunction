# A player in Halyard without the Measure (and without the staff tag halyard_pass) is turned back to the Keel market, facing the mountain.
tp @s -6.5 71 184.5 facing 5 115 96
execute at @s run playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.6
tellraw @s ["",{"text":"Halyard's gate did not open. ","color":"gray","italic":true},{"text":"Only whoever carries the Measure may go up.","color":"white"}]
