"""The house with the gable: two rooms below, two above, and one stone of the hearth that lies a little higher than the others."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

d = village("drowned_house_2", "Drowned house", 15, type="drowned_house")

shell(d, 2, 2, 12, 7, 5)
shell(d, 7, 7, 12, 12, 5)
d.box(8, 1, 7, 11, 5, 7, "air")
d.box(8, 0, 7, 11, 0, 7, "floor")
d.gable_roof(1, 1, 13, 8, 6, ridge="x")
d.gable_roof(6, 5, 13, 13, 6, ridge="z", gable="wall")
# One roof, not two: everything inside both of them is open
for y in range(6, 10):
    for z in range(3, 12):
        for x in range(3, 12):
            in_main = 3 <= z <= 6 and y - 6 < min(z - 1, 8 - z)
            in_wing = 7 <= z <= 11 and y - 6 < min(x - 6, 13 - x)
            if in_main or in_wing:
                d.clear(x, y, z, x, y, z)
for x in range(7, 13):                                            # No gable where the two roofs meet
    for y in range(6, 10):
        if d.get(x, y, 6) == "wall" and x < 12:
            d.clear(x, y, 6, x, y, 6)
d.box(3, 4, 3, 11, 4, 6, "wood")
d.box(8, 4, 7, 11, 4, 11, "wood")
for x in (4, 7, 10):
    d.box(x, 4, 3, x, 4, 6, "wood_beam[axis=z]")
d.box(6, 0, 3, 6, 3, 6, "wall")
d.box(6, 1, 4, 6, 3, 5, "air")
d.set(6, 0, 4, "floor")
d.set(6, 0, 5, "floor")

doorway(d, "south", 7, 4, 5)
d.box(3, 0, 8, 6, 0, 9, "paving")                                 # A porch on two posts
for x in (3, 6):
    d.box(x, 1, 9, x, 3, 9, "wood_beam[axis=y]")
d.box(3, 4, 9, 6, 4, 9, "wood_beam[axis=x]")
d.box(2, 5, 9, 6, 5, 9, stairs("roof", "north"))
d.box(3, 5, 8, 6, 5, 8, "wood")
d.box(4, 0, 10, 5, 0, 12, "cobbles")
d.box(5, 0, 12, 7, 0, 14, "cobbles")
opening(d, "south", 12, 9, 10, 2, 3)
opening(d, "south", 12, 9, 10, 6, 7, shutters=False)
opening(d, "east", 12, 9, 10, 2, 3)
opening(d, "east", 12, 4, 5, 2, 3)
opening(d, "west", 2, 4, 5, 2, 3)
opening(d, "west", 2, 4, 5, 6, 7, shutters=False, sill=False)
opening(d, "north", 2, 4, 5, 2, 3)

# The hearth stands in the middle and warms both sides; the chimney goes up through the ridge
d.box(8, 1, 2, 10, 11, 2, "foundation")
d.box(8, 6, 1, 10, 11, 2, "foundation")
d.box(8, 1, 1, 10, 6, 1, "foundation")
d.walls(8, 11, 1, 10, 11, 2, "trim")
d.box(8, 12, 1, 10, 12, 2, slab("trim"))
d.box(9, 1, 2, 9, 2, 2, "air")
d.box(8, 3, 3, 10, 3, 3, slab("wood", top=True))
d.box(8, 0, 3, 10, 0, 3, "trim")
d.set(9, 1, 3, slab("trim"))                                      # This one lies loose
d.loot(9, 0, 3, "home", "south")
d.set(8, 1, 11, "wood")                                           # A cupboard with bare shelves
d.box(8, 2, 11, 8, 3, 11, slab("wood"))
d.set(11, 1, 11, "trim")
d.set(11, 1, 10, "cauldron")

for i in range(4):                                                # A steep stair in the west room
    d.set(3, 1 + i, 6 - i, stairs("wood", "north"))
    if i:
        d.set(3, i, 6 - i, "wood")
    for y in range(2 + i, 6 + i):
        if y <= 5:
            d.set(3, y, 6 - i, "air")
d.box(4, 4, 5, 4, 4, 6, "air")
d.box(5, 5, 5, 5, 5, 6, "wood_fence")

bedding(d, 1, 10, 2, 13, along="z")
garden_wall(d, [(0, z) for z in range(0, 15)] + [(x, 14) for x in range(0, 4)] + [(x, 14) for x in range(9, 15)] + [(14, z) for z in range(0, 14)])
stump(d, 2, 9)
finish(d)
