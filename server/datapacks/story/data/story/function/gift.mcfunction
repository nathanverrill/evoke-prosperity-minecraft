# Bi11bot's kit, once per player: emeralds for the market, Adrian's Watch (the way back to his room), one key for the Measure's vault
tag @s add story_gift
give @s minecraft:emerald 64
give @s minecraft:clock[minecraft:custom_name={text:"Adrian's Watch",italic:false},minecraft:lore=[{text:"Still keeps Keel time.",color:"gray",italic:false},{text:"Stuck? Hold it and crouch: back to Bi11bot.",color:"gray",italic:false}],minecraft:custom_data={watch:1b}] 1
give @s minecraft:trial_key 1
playsound minecraft:block.vault.insert_item master @s ~ ~ ~ 1 1
