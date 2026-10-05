# Watch the oak button on the kiosk face (-49 66 207; the hanging sign above
# it reads "Ring to call Bill"). A button stays powered for ~1s, so the press
# is latched per player with a tag and released when the button pops back
# out. The presser is the nearest player within reach of the button; the
# pressure plates in front of the kiosk are a separate circuit (the original
# one-time whisper) and are left alone.
execute if block -49 66 207 #minecraft:buttons[powered=true] positioned -49 66 207 as @p[distance=..4,tag=!bb_pressed] run function billbot_hints:hint
execute if block -49 66 207 #minecraft:buttons[powered=true] positioned -49 66 207 run tag @p[distance=..4] add bb_pressed
execute unless block -49 66 207 #minecraft:buttons[powered=true] run tag @a remove bb_pressed
# Store purchases leave no scoreboard trace of their own (the economy mod
# has no hook), so the two quest objectives the bridge only sets on its
# chat-trigger path are inferred here from what the player is carrying: a
# paper ticket in the inventory means the booth sale happened.
execute as @a unless score @s ticketBought matches 1.. if items entity @s container.* minecraft:paper run scoreboard players set @s ticketBought 1
schedule function billbot_hints:tick 2t replace
