# Bi11bot greets a player who walks up to him or presses his button (once per player; Adrian's Watch can replay it).
# The words are in story:script/bi11bot. The kit comes once per player, so replaying the greeting gives nothing more.
tag @s add story_bb
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.2
function story:script/bi11bot
execute if entity @s[tag=!story_gift] run function story:gift
