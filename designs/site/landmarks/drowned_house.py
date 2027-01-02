"""A cottage with a hearth, a box bed and a loft. Swept and empty, but for a chair at the window."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

d = village("drowned_house", "Drowned cottage", 15, type="drowned_house")

shell(d, 2, 3, 12, 10, 4)
d.gable_roof(1, 2, 13, 11, 5, ridge="x")
beams(d, 3, 11, 5, 4, 9)
d.box(8, 1, 4, 8, 4, 9, "wood")                                   # One wall of boards between kitchen and room
d.box(8, 1, 6, 8, 3, 7, "air")
d.box(3, 0, 4, 7, 0, 9, "paving_2")

doorway(d, "south", 10, 6, 7)
d.box(6, 0, 12, 7, 0, 14, "cobbles")
opening(d, "south", 10, 3, 4, 2, 3)
opening(d, "south", 10, 10, 11, 2, 3)
opening(d, "north", 3, 5, 6, 2, 3)
opening(d, "north", 3, 9, 10, 2, 3)
opening(d, "east", 12, 6, 7, 2, 3)
for side, plane in (("east", 12),):
    opening(d, side, plane, 6, 7, 6, 7, shutters=False, sill=False)
d.box(5, 1, 10, 5, 3, 10, "wood_beam[axis=y]")

chimney(d, 1, 6, 2, 7, 10)
d.box(1, 1, 5, 2, 5, 8, "foundation")
d.box(1, 6, 5, 2, 6, 5, slab("trim"))
d.box(1, 6, 8, 2, 6, 8, slab("trim"))
for z in (6, 7):                                                  # The hearth, two wide, in the west wall
    d.box(2, 1, z, 2, 2, z, "air")
    d.set(3, 0, z, "trim")
    d.set(3, 3, z, slab("wood", top=True))
d.set(3, 1, 4, "trim")                                            # Stone sink under the shelf
d.set(3, 1, 9, stairs("trim", "west"))
d.set(4, 1, 4, "cauldron")
d.box(3, 3, 4, 4, 3, 4, slab("wood", top=True))

d.box(9, 1, 4, 11, 1, 4, slab("wood", top=True))                  # The box bed, only its boards
d.box(9, 4, 4, 11, 4, 4, "wood")
# The chair. It looks out at the lane
d.set(10, 1, 8, stairs("wood", "north"))
for x, side in ((9, "west"), (11, "east")):
    d.set(x, 1, 8, f"wood_trapdoor[facing={side},half=bottom,open=true]")

for y in range(1, 6):                                             # Up to the loft
    d.set(7, y, 5, ladder("west"))
d.box(6, 5, 5, 6, 5, 6, "air")
d.set(7, 5, 6, "air")

well(d, 12, 13)
bedding(d, 1, 12, 4, 13)
garden_wall(d, [(0, z) for z in range(0, 15)] + [(x, 14) for x in range(0, 5)] + [(x, 0) for x in range(0, 15) if x not in (7, 8)])
stump(d, 13, 1)
finish(d)
