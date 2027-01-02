"""The same mast with another head: four wires on one long arm, two above it, and two horns against the lightning."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid_kit import *
from kit import Design
from pylon_tall import mast

d = Design("pylon_tall_3", "Pylon with horns", type="pylon_tall", size=15, world="site")
mast(d, heads=((27, {7: (0, 5), 3: (2, 3)}), (34, {5: (1, 4)})), top=36, peak=False)
C = 7
# The fork: both horns lean out
deck(d, C - 1, C - 1, C + 1, C + 1, 37, holes=[(C, C)])
for s in (-1, 1):
    for z in (C - 1, C + 1):
        d.set(C + s, 37, z, STEEL)
        d.set(C + 2 * s, 38, z, STEEL)
    for z in (C - 1, C, C + 1):
        d.set(C + 2 * s, 38, z, STEEL)
    d.box(C + 3 * s, 39, C, C + 3 * s, 40, C, STEEL)
    d.set(C + 3 * s, 41, C, LAMP)
    d.set(C + 3 * s, 42, C, ROD)
for z, side in ((C - 1, "north"), (C + 1, "south")):
    for x in (C - 1, C, C + 1):
        d.set(x, 38, z, plate(side))
for y in range(34, 38):
    d.set(C, y, C, "ladder[facing=south]")
d.save()
