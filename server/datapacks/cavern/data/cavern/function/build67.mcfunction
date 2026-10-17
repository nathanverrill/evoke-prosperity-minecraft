# v67: the Keel mine's bedrock wall (sides and floor) back to rock: deepslate below y 0, stone above. Players can dig anywhere underground (adventure/mine/generate.py). Force-load x -232..-13, z 210..270 first.
fill -231 -41 211 -231 -1 269 minecraft:deepslate replace minecraft:bedrock
fill -231 0 211 -231 47 269 minecraft:stone replace minecraft:bedrock
fill -14 -41 211 -14 -1 269 minecraft:deepslate replace minecraft:bedrock
fill -14 0 211 -14 47 269 minecraft:stone replace minecraft:bedrock
fill -231 -41 211 -14 -1 211 minecraft:deepslate replace minecraft:bedrock
fill -231 0 211 -14 47 211 minecraft:stone replace minecraft:bedrock
fill -231 -41 269 -14 -1 269 minecraft:deepslate replace minecraft:bedrock
fill -231 0 269 -14 47 269 minecraft:stone replace minecraft:bedrock
fill -231 -41 211 -14 -41 269 minecraft:deepslate replace minecraft:bedrock
