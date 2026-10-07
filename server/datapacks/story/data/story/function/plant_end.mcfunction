# restore the resting state; also run at load, so an interrupted show heals on boot
scoreboard players set #plant story_state 0
function story:plant/all_on
setblock 54 96 92 minecraft:lever[face=wall,facing=south,powered=false]
