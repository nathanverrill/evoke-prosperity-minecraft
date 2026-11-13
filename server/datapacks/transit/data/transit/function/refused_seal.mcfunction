# an Oasis lift pad, stepped on without the Maker's Seal: one line, and a step back off the pad.
# Runs every pass the player stands on the pad; a player who rode is already gone, so this only reaches the refused.
execute if predicate story:carries_seal run return 0
tp @s ^ ^ ^-1.2
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 1 0.6
tellraw @s ["",{"text":"The lift does not answer. ","color":"gray","italic":true},{"text":"It wants the Maker's Seal, from the Assembly Plant in Halyard.","color":"white"}]
