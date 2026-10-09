# v44: the lift house shaft is closed; the Waterworks is the only way down (adventure/mines_way/generate.py)
# plug both lanes of the shared shaft, ten blocks under the street, six deep
fill -145 46 150 -139 60 155 minecraft:stone_bricks
fill -145 46 150 -139 46 155 minecraft:cobbled_deepslate
# a sign where the cart button was
setblock -142 65 166 minecraft:oak_sign[rotation=4]{front_text:{messages:["SHAFT CLOSED","the way down is","the WATERWORKS","past the market"]}} keep
