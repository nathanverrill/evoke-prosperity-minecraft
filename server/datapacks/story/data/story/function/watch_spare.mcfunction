# Bi11bot's button, pressed by a player who had the kit but no longer carries the watch: another one
give @s minecraft:clock[minecraft:custom_name={text:"Adrian's Watch",italic:false},minecraft:lore=[{text:"Steel. An equation loops around the case.",color:"gray",italic:false},{text:"Still keeps Keel time.",color:"gray",italic:false},{text:"Stuck? Hold it and crouch: back to Bi11bot.",color:"gray",italic:false}],minecraft:custom_data={watch:1b}] 1
playsound minecraft:block.vault.insert_item master @s ~ ~ ~ 1 1
tellraw @s ["",{"text":"Bi11bot: ","color":"gold","bold":true},{"text":"No watch? Here. Keep this one: the Seal and the Covenant both need it.","color":"white"}]
