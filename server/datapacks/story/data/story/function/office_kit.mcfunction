# Adrian's pickaxe, once per player, on entering the back office. Looks plain; hidden enchantments are the surprise.
tag @s add story_kit
give @s minecraft:iron_pickaxe[minecraft:custom_name={text:"Adrian's Pickaxe",italic:false},minecraft:lore=[{text:"A. PHANTUM, scratched on the handle",color:"gray",italic:false}],minecraft:enchantments={"minecraft:efficiency":5,"minecraft:fortune":3,"minecraft:unbreaking":3},minecraft:enchantment_glint_override=false,minecraft:tooltip_display={hidden_components:["minecraft:enchantments"]},minecraft:custom_data={adrian_pick:1b}] 1
playsound minecraft:item.armor.equip_iron master @s ~ ~ ~ 1 0.8
function story:script/office_find
