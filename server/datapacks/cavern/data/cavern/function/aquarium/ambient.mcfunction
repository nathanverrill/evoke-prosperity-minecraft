# haze: a few motes round each player in the box, thicker near the floor
execute as @a[x=-5,y=-59,z=410,dx=100,dy=67,dz=95,gamemode=!spectator] at @s run particle minecraft:white_ash ~ ~1 ~ 7 3 7 0 4
execute as @a[x=-5,y=-59,z=410,dx=100,dy=67,dz=95,gamemode=!spectator] at @s positioned ~ -57 ~ run particle minecraft:white_ash ~ ~ ~ 7 0.6 7 0 5
# the swell of the gathering above
scoreboard players add #phase aq_pulse 1
execute if score #phase aq_pulse matches 90.. run scoreboard players set #phase aq_pulse 0
execute if score #phase aq_pulse matches 0 run function cavern:aquarium/pulse_0
execute if score #phase aq_pulse matches 61 run function cavern:aquarium/pulse_61
execute if score #phase aq_pulse matches 63 run function cavern:aquarium/pulse_63
execute if score #phase aq_pulse matches 66 run function cavern:aquarium/pulse_66
execute if score #phase aq_pulse matches 68 run function cavern:aquarium/pulse_68
execute if score #phase aq_pulse matches 69 run function cavern:aquarium/pulse_69
execute if score #phase aq_pulse matches 71 run function cavern:aquarium/pulse_71
execute if score #phase aq_pulse matches 80 run function cavern:aquarium/pulse_80
execute if score #phase aq_pulse matches 82 run function cavern:aquarium/pulse_82
execute if score #phase aq_pulse matches 83 run function cavern:aquarium/pulse_83
execute if score #phase aq_pulse matches 85 run function cavern:aquarium/pulse_85
execute if score #phase aq_pulse matches 88 run function cavern:aquarium/pulse_88
schedule function cavern:aquarium/ambient 2s replace
