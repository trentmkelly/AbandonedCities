"""A farmhouse that people and cows shared: kitchen in the west, stalls in the east, hay above. The cradle is still in the loft."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

d = village("drowned_house_3", "Drowned farmhouse", 15, type="drowned_house")

shell(d, 1, 3, 13, 10, 4)
d.box(7, 0, 4, 12, 0, 9, "cobbles")
d.box(2, 0, 4, 5, 0, 9, "paving_2")
d.gable_roof(0, 2, 14, 11, 5, ridge="x")
beams(d, 2, 12, 5, 4, 9)
d.box(6, 1, 3, 6, 4, 10, "wall")
d.box(6, 1, 6, 6, 3, 7, "air")

doorway(d, "south", 10, 3, 4)
d.box(3, 0, 12, 4, 0, 14, "cobbles")
doorway(d, "south", 10, 8, 10, height=3)                          # The barn door, its leaves taken off and its rail left
d.box(7, 4, 11, 11, 4, 11, "wood_slab[type=top]")
d.box(7, 0, 11, 11, 0, 14, "cobbles")
opening(d, "north", 3, 3, 4, 2, 3)
opening(d, "north", 3, 8, 9, 2, 3, shutters=False)
opening(d, "west", 1, 8, 9, 2, 3)
opening(d, "west", 1, 7, 8, 6, 7, shutters=False, sill=False)
opening(d, "east", 13, 6, 7, 6, 7, shutters=False, sill=False)    # Where the hay went in, and the beam it hung from
d.box(14, 8, 6, 14, 8, 6, "wood_beam[axis=x]")
d.set(14, 7, 6, chain())
d.set(14, 6, 6, chain())

chimney(d, 0, 4, 1, 6, 10)                                        # Hearth and bread oven
d.box(1, 1, 5, 1, 2, 5, "air")
d.set(2, 0, 5, "trim")
d.box(2, 3, 4, 2, 3, 6, slab("wood", top=True))
d.box(5, 1, 4, 5, 1, 5, "trim")
d.set(5, 2, 4, "cauldron")
d.box(5, 3, 8, 5, 3, 9, slab("wood", top=True))
d.box(2, 1, 9, 2, 1, 9, slab("wood", top=True))

for x in (9, 11):                                                 # Three stalls and the long trough before them
    d.box(x, 1, 5, x, 2, 6, "wood_fence")
    d.box(x, 1, 6, x, 4, 6, "wood_beam[axis=y]")
d.box(7, 1, 4, 12, 1, 4, lambda x, y, z: "cauldron" if x % 2 else "trim")
d.set(12, 1, 8, stairs("wood", "east"))

for y in range(1, 6):
    d.set(7, y, 8, ladder("east"))
d.box(8, 5, 8, 8, 5, 8, "air")
d.box(7, 5, 7, 8, 5, 7, "air")
d.box(9, 6, 4, 9, 9, 9, lambda x, y, z: "wood" if y - 5 <= min(z - 2, 11 - z) - 1 else None)
d.box(9, 6, 6, 9, 8, 7, "air")
d.set(4, 6, 6, slab("wood"))                                      # The cradle
for side, x, z in (("west", 3, 6), ("east", 5, 6), ("north", 4, 5), ("south", 4, 7)):
    d.set(x, 6, z, f"wood_trapdoor[facing={side},half=bottom,open=true]")

bedding(d, 0, 12, 1, 14, along="z")
garden_wall(d, [(x, 0) for x in range(15)] + [(14, 13), (14, 14), (13, 14), (0, 1), (14, 1)])
stump(d, 12, 1)
d.box(6, 1, 13, 6, 2, 13, "wood_fence")                           # Posts for the washing line
d.box(13, 1, 12, 13, 1, 12, "cauldron")
finish(d)
