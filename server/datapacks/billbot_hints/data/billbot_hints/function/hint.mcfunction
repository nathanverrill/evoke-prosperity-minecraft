# Runs as the player who pressed the button. First unmet step wins; each
# branch returns so exactly one hint is spoken per press. Order follows the
# Keel act: link the Field Kit, talk to Bill, walk the town, get a pickaxe,
# find the mine, dig coal, sell it, buy the train ticket.
#
# Linking is a nudge, not a gate: EVOKE only observes play, so an unlinked
# player hears about the Field Kit once (bb_link_told, set by say/link) and
# gets the real next step on every press after that. say/done repeats the
# reminder at the end for anyone still unlinked.
execute unless score @s linked matches 1.. if entity @s[tag=!bb_link_told] run return run function billbot_hints:say/link
execute unless score @s talked_billbot matches 1.. run return run function billbot_hints:say/talk
execute unless score @s keelExplored matches 1.. run return run function billbot_hints:say/explore
execute unless score @s pickaxeStationVisited matches 1.. run return run function billbot_hints:say/pickaxe
execute unless score @s mineEntranceVisited matches 1.. run return run function billbot_hints:say/mine
execute unless score @s gotCoal matches 1.. run return run function billbot_hints:say/coal
execute unless score @s coalSold matches 1.. run return run function billbot_hints:say/sell
execute unless score @s ticketBought matches 1.. run return run function billbot_hints:say/ticket
function billbot_hints:say/done
