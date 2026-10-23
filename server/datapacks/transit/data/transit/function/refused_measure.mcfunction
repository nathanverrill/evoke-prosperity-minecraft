# the service lift, stepped on without the Measure: one line, and a step back off the pad (called at the player)
tp @s ^ ^ ^-1.2
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.6
tellraw @s ["",{"text":"The lift does not answer. ","color":"gray","italic":true},{"text":"Halyard only opens for whoever carries the Measure.","color":"white"}]
