# Adrian's pickaxe: lost at the tables, found in the casino office, once per player.
# It looks like any worn iron pickaxe; the enchantments are hidden. The surprise is the first swing.
tag @s add story_kit
give @s minecraft:iron_pickaxe[minecraft:custom_name={text:"Adrian's Pickaxe",italic:false},minecraft:lore=[{text:"Bet it. Lost it.",color:"gray",italic:true},{text:"A. PHANTUM, scratched on the handle",color:"gray",italic:false}],minecraft:enchantments={"minecraft:efficiency":5,"minecraft:fortune":3,"minecraft:unbreaking":3},minecraft:enchantment_glint_override=false,minecraft:tooltip_display={hidden_components:["minecraft:enchantments"]},minecraft:custom_data={adrian_pick:1b}] 1
playsound minecraft:item.armor.equip_iron master @s ~ ~ ~ 1 0.8
tellraw @s ["",{"text":"In the chest, under somebody's wedding ring: a pickaxe with A. PHANTUM scratched on the handle. ","color":"gray","italic":true},{"text":"It's heavier than it looks.","color":"white","italic":true}]
