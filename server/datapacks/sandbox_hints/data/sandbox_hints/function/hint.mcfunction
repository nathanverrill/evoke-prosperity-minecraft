# First unmet step wins, one hint per press. Welcome once, then the
# exploration ladder: mines -> cavern -> salt works -> summit -> lore.
execute if entity @s[tag=!bb2_welcomed] run return run function sandbox_hints:say/welcome
execute unless score @s mineEntranceVisited matches 1.. run return run function sandbox_hints:say/mines
execute unless score @s cavernVisited matches 1.. run return run function sandbox_hints:say/cavern
execute unless score @s saltVisited matches 1.. run return run function sandbox_hints:say/salt
execute unless score @s summitVisited matches 1.. run return run function sandbox_hints:say/summit
function sandbox_hints:say/lore
