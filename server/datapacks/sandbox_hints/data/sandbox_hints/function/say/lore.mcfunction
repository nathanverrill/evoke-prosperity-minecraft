scoreboard players add @s bb2_rng 1
scoreboard players operation @s bb2_rng %= #three bb2_rng
execute if score @s bb2_rng matches 0 run tellraw @s ["",{"text":"B1llbot: ","color":"gold","bold":true},{"text":"There's a second Keel out east, green as a promise. They built it for when the water came back. Preserved now -- but follow its water and see where it leads.","color":"white"}]
execute if score @s bb2_rng matches 1 run tellraw @s ["",{"text":"B1llbot: ","color":"gold","bold":true},{"text":"There's a room near my kiosk that isn't on any map, and a shaft above it worth the climb. That's all I'll say.","color":"white"}]
execute if score @s bb2_rng matches 2 run tellraw @s ["",{"text":"B1llbot: ","color":"gold","bold":true},{"text":"Miners used to leave a diamond on bone up at the mountain shrine. Superstition. Probably.","color":"white"}]
