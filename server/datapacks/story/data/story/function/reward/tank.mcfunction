# the top of the Fuel Works tank: once per player
execute if entity @s[tag=reward_tank] run return run title @s actionbar {text:"You already have the Works kit.",color:"gray"}
tag @s add reward_tank
give @s minecraft:written_book[minecraft:written_book_content={title:"The Way Up",author:"a Keel miner",pages:["THE WAY UP

Keel's walls are too steep to climb. Nobody walks out of the basin.

But the old works run under everything.","THE WATERWORKS

The copper well house on the lot below the ridge. Jump the funnel. Freetown is at the bottom.","THE SERVICE LIFT

In the pump room off the Hall, step into the copper booth. It rises to Halyard's Assembly Plant, for whoever carries the Measure.","THE PIPE

From the Waterworks pool a column rises into a glass pipe. Swim it to Halyard's terrace."]}]
give @s minecraft:leather_helmet[minecraft:custom_name={text:"Foreman's Hard Hat",italic:false,color:"gold"},minecraft:lore=[{text:"Keel Fuel Works. Top of the tank.",color:"gray",italic:false}],minecraft:dyed_color=15252785,minecraft:trim={pattern:"minecraft:bolt",material:"minecraft:copper"},minecraft:enchantments={"minecraft:unbreaking":3}]
give @s minecraft:leather_chestplate[minecraft:custom_name={text:"Works Jacket",italic:false,color:"gold"},minecraft:lore=[{text:"Keel Fuel Works. Top of the tank.",color:"gray",italic:false}],minecraft:dyed_color=11883051,minecraft:trim={pattern:"minecraft:rib",material:"minecraft:copper"},minecraft:enchantments={"minecraft:unbreaking":3}]
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
title @s actionbar {text:"The Works kit is yours.",color:"gold"}
