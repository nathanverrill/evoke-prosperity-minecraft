# a gated pad, stepped on without what it needs: one line, once per visit
tag @s add lift_told
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.6
tellraw @s ["",{"text":"The lift does not answer. ","color":"gray","italic":true},{"text":"It wants a Lift Pass. Odalys sells them on the plaza.","color":"white"}]
