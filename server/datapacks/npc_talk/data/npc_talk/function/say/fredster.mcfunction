scoreboard players add @s talked_fredster 1
execute if entity @s[tag=!met_fredster] run tag @s add met_fredster
execute if score @s talked_fredster matches 1 run return run tellraw @s ["", {"text": "Fredster: ", "color": "gold", "bold": true}, {"text": "I buy what you dig: coal, copper, iron, gold, even cobblestone. Used to work the mines myself. The way down is under Vinnie's Last Chance now, if you're feeling brave.", "color": "white"}]
scoreboard players add @s rot_fredster 1
scoreboard players operation @s rot_fredster %= #n rot_fredster
execute if score @s rot_fredster matches 0 run tellraw @s ["", {"text": "Fredster: ", "color": "gold", "bold": true}, {"text": "Nobody owns the deep caves. There's a town down there with no rent and no Alpha. Just bring a light.", "color": "white"}]
execute if score @s rot_fredster matches 1 run tellraw @s ["", {"text": "Fredster: ", "color": "gold", "bold": true}, {"text": "Apparently I'm still responsible for my debts, though.", "color": "white"}]
execute if score @s rot_fredster matches 2 run tellraw @s ["", {"text": "Fredster: ", "color": "gold", "bold": true}, {"text": "They sealed the old workings years ago. Still hear machinery down there sometimes.", "color": "white"}]
execute if score @s rot_fredster matches 3 run tellraw @s ["", {"text": "Fredster: ", "color": "gold", "bold": true}, {"text": "Twenty years in the mines, a little put by every shift. That's how I bought this stall.", "color": "white"}]
execute if score @s rot_fredster matches 4 run tellraw @s ["", {"text": "Fredster: ", "color": "gold", "bold": true}, {"text": "Alex sold me a pump design once. Best thing I ever bought. Paid for itself in a month.", "color": "white"}]
