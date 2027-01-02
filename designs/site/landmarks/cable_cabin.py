"""A cabin that stopped between two masts. Whoever was in it waited for a long time, then opened the hatch in the roof.

Nothing holds it but the rope. The roof hatch is open, and a ladder leads up the hanger to the carriage; the one in the floor is shut, its rope
ladder rolled up again, because it was too short. They counted the nights in candles and left the last piece of cake.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable_kit import *
from kit import Design

d = Design("cable_cabin", "Cable car", size=9, world="site")
cabin(d, 4, 0, 4, hatch=True, door=False, gate="west")

# South end: a bed made of every blanket on board, along the windows
d.bed(3, 1, 6, "south", "red")
d.set(4, 1, 7, slab("mangrove"))
d.set(5, 1, 7, "barrel[facing=up]")
d.set(5, 2, 7, "cake[bites=6]")
d.set(5, 1, 6, "hay_block[axis=x]")                                  # The rope ladder
d.set(3, 1, 5, "brown_carpet")
d.set(4, 1, 6, "white_carpet")
# North end: two benches, and the game between them
d.set(5, 1, 2, "smooth_quartz_slab[type=top]")
d.set(5, 2, 2, "white_candle[candles=3,lit=false]")
d.set(4, 1, 2, "polished_blackstone_slab[type=top]")
d.set(4, 2, 2, "black_candle[candles=2,lit=false]")
d.set(4, 1, 1, stairs("mangrove", "north"))
d.set(5, 1, 3, stairs("mangrove", "south"))
# The nights: four, and three more
for x, n in ((3, 4), (5, 3)):
    d.set(x, 1, 1, slab("mangrove", top=True))
    d.set(x, 2, 1, f"red_candle[candles={n},lit=false]")
# The hatch in the floor, and the rope ladder beside it
d.set(4, 0, 5, "spruce_trapdoor[facing=south,half=top,open=false]")
d.loot(3, 1, 2, "home", "east")
d.arrival(4, 1, 3)
d.mark(4, 10, 4, "cable")
d.save()
