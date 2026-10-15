# a player crouching with Adrian's Watch in hand (from story:tick, every tick): a countdown, then the restart
scoreboard players add @s watch_hold 1
execute if score @s watch_hold matches 1 run title @s actionbar {"text":"Back to Bi11bot... 3","color":"aqua"}
execute if score @s watch_hold matches 20 run title @s actionbar {"text":"Back to Bi11bot... 2","color":"aqua"}
execute if score @s watch_hold matches 40 run title @s actionbar {"text":"Back to Bi11bot... 1","color":"aqua"}
execute if score @s watch_hold matches 60.. run function story:watch/restart
