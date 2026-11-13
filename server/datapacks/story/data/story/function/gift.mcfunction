# Bi11bot's kit, once per player: emeralds for the market and Adrian's Watch (the way back to his room,
# and the fifth socket of the Maker's Seal and the key to the Covenant). The Measure's key hangs in the
# Site 6 pump room (story:safeguards/mine_key) since 2026-11-13.
tag @s add story_gift
give @s minecraft:emerald 64
give @s minecraft:clock[minecraft:custom_name={text:"Adrian's Watch",italic:false},minecraft:lore=[{text:"Steel. An equation loops around the case.",color:"gray",italic:false},{text:"Still keeps Keel time.",color:"gray",italic:false},{text:"Stuck? Hold it and crouch: back to Bi11bot.",color:"gray",italic:false}],minecraft:custom_data={watch:1b}] 1
playsound minecraft:block.vault.insert_item master @s ~ ~ ~ 1 1
