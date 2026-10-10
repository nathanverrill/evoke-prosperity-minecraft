# Button-driven NPC dialogue. Re-arm after /reload: function npc_talk:load
scoreboard objectives add rot_billbot dummy
scoreboard objectives add talked_billbot dummy
scoreboard players set #n rot_billbot 4
scoreboard objectives add rot_jim dummy
scoreboard objectives add talked_jim dummy
scoreboard players set #n rot_jim 4
scoreboard objectives add rot_beth dummy
scoreboard objectives add talked_beth dummy
scoreboard players set #n rot_beth 3
scoreboard objectives add rot_chuzz dummy
scoreboard objectives add talked_chuzz dummy
scoreboard players set #n rot_chuzz 3
scoreboard objectives add rot_ethan dummy
scoreboard objectives add talked_ethan dummy
scoreboard players set #n rot_ethan 4
scoreboard objectives add rot_fredster dummy
scoreboard objectives add talked_fredster dummy
scoreboard players set #n rot_fredster 5
scoreboard objectives add rot_bouncer dummy
scoreboard objectives add talked_bouncer dummy
scoreboard players set #n rot_bouncer 6
scoreboard objectives add rot_saltmar dummy
scoreboard objectives add talked_saltmar dummy
scoreboard players set #n rot_saltmar 4
scoreboard objectives add rot_carrier dummy
scoreboard objectives add talked_carrier dummy
scoreboard players set #n rot_carrier 3
scoreboard objectives add rot_wellkeep dummy
scoreboard objectives add talked_wellkeep dummy
scoreboard players set #n rot_wellkeep 3
schedule function npc_talk:tick 2t replace
