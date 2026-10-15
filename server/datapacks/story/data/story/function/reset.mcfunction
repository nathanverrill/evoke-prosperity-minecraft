# Reset players to a fresh start: run from console between groups.
tag @a remove story_journal
tag @a remove story_bb
tag @a remove story_kit
tag @a remove lamp_ruin
tag @a remove lamp_pool
tag @a remove reward_tank
tag @a remove reward_halyard
clear @a minecraft:clock[minecraft:custom_data~{watch:1b}]
clear @a minecraft:clock[minecraft:custom_name={text:"Alex's Watch",italic:false}]
clear @a minecraft:written_book
tag @a remove story_measure
tag @a remove story_won
clear @a minecraft:written_book[minecraft:custom_data~{schematic:1b}]
clear @a minecraft:conduit[minecraft:custom_data~{conduit:1b}]
clear @a minecraft:paper[minecraft:custom_data~{liftpass:1b}]
clear @a minecraft:nether_star[minecraft:custom_data~{prosperity:1b}]
# the vaults forget who they paid when re-placed
function cavern:build46
# Alex's lockbox and the back room's box forget who they paid
function cavern:build57
function cavern:build62
clear @a minecraft:trial_key
clear @a minecraft:clock[minecraft:custom_data~{measure:1b}]
function story:pump_end
tellraw @a ["",{"text":"[story] players reset","color":"gray","italic":true}]
