# the top of the Halyard tower: once per player
execute if entity @s[tag=reward_halyard] run return run title @s actionbar {text:"You already have the Summit Runner set.",color:"gray"}
tag @s add reward_halyard
give @s minecraft:written_book[minecraft:written_book_content={title:"Higher Still",author:"a Halyard runner",pages:["HIGHER STILL\n\nHalyard isn't the top of the mountain. The Oasis sits above it.","THE OLD LIFT\n\nAt the far end of the plaza, by the old ticket machine, is a lift that once took a Name Tag to ride. It's free now. Step in.","FROM BELOW\n\nIn Freetown, the lift booth by the ruin rises straight to the Oasis summit."]}]
give @s minecraft:iron_chestplate[minecraft:custom_name={text:"Summit Runner's Coat",italic:false,color:"gold"},minecraft:lore=[{text:"Top of the Halyard tower.",color:"gray",italic:false}],minecraft:trim={pattern:"minecraft:spire",material:"minecraft:amethyst"},minecraft:enchantments={"minecraft:unbreaking":3}]
give @s minecraft:iron_leggings[minecraft:custom_name={text:"Summit Runner's Leggings",italic:false,color:"gold"},minecraft:lore=[{text:"Top of the Halyard tower.",color:"gray",italic:false}],minecraft:trim={pattern:"minecraft:flow",material:"minecraft:gold"},minecraft:enchantments={"minecraft:unbreaking":3}]
give @s minecraft:iron_boots[minecraft:custom_name={text:"Summit Runner's Boots",italic:false,color:"gold"},minecraft:lore=[{text:"Top of the Halyard tower.",color:"gray",italic:false}],minecraft:trim={pattern:"minecraft:flow",material:"minecraft:gold"},minecraft:enchantments={"minecraft:unbreaking":3,"minecraft:feather_falling":3}]
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
title @s actionbar {text:"The Summit Runner set is yours.",color:"gold"}
