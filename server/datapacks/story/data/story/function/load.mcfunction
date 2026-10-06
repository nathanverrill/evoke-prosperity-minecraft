# story_state (fake player #world): 0 = gauge still lying, 1 = VERIFY done.
scoreboard objectives add story_state dummy
schedule function story:tick 2t replace
