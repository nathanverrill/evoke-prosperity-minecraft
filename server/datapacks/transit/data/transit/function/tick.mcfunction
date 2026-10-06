# Free transit pads. Stateless by design: stand in the box, you travel.
# Every trigger sits on an EXISTING structure (the train slot, the lift
# shaft, the mines lift) so the world itself is the signage. Each
# destination is offset 3+ blocks from any reverse trigger, or the pads
# would ping-pong players between them.

# Keel train platform -> Halyard plaza (the old $100 paper ticket ride)
tp @a[x=-137,y=64,z=108,dx=1,dy=2,dz=2] 5 93 96 0 0

# Halyard plaza, trackside -> back to Keel station (booth side -- the
# boarding slot's own columns are open machinery roof, learned the hard way)
tp @a[x=9,y=93,z=95,dx=1,dy=2,dz=2] -136 65 118 180 0

# Halyard lift -> the Oasis summit (the old Name Tag lift)
tp @a[x=35,y=88,z=57,dx=3,dy=3,dz=3] 57 149 1095 0 0

# Oasis, beside the arrival point -> back to Halyard plaza
tp @a[x=53,y=148,z=1093,dx=1,dy=2,dz=2] 5 93 96 0 0

# Mines entrance lift -> the mine rooms (lands by the cavern stair hole)
tp @a[x=-143,y=65,z=166,dx=2,dy=2,dz=2] -103 28 -87 180 0

# Mine rooms, return corner -> the mines exit lobby
tp @a[x=-100,y=26,z=-84,dx=2,dy=4,dz=2] -104 61 152 0 0

schedule function transit:tick 2t replace
