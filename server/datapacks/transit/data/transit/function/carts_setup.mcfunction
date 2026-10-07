# One-shot: exactly one cart per line, parked at the top stations.
kill @e[type=minecraft:minecart,x=-150,y=-45,z=-130,dx=95,dy=120,dz=310]
summon minecraft:minecart -97.5 27.1 -85.5 {Tags:["line_branch"]}
summon minecraft:minecart -140.5 65.1 166.5 {Tags:["line_mines"]}
summon minecraft:minecart -143.5 65.1 170.5 {Tags:["line_salt"]}
