# drain Freetown's canals only when neither the pump nor the valve is running
execute if score #pump story_state matches 0 if score #valve story_state matches 0 run function story:flood/drain
