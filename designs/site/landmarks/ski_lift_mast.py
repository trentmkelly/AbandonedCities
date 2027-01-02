"""A mast of the chair lift: a T of steel with wheels under both ropes, rungs up to the arm, and one chair that stopped here."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ski_lift_kit import *

d = plot("ski_lift_mast", "Lift mast", size=5)
d.box(1, 0, 1, 3, 0, 3, "smooth_stone")
d.box(1, 1, 1, 3, 1, 3, "smooth_stone_slab[type=bottom]")
d.box(2, 1, 2, 2, 12, 2, STEEL)
d.set(2, 1, 2, "smooth_stone")
d.box(2, 2, 2, 2, 3, 2, RED)
d.box(0, 10, 2, 4, 10, 2, RED)
for x, side in ((1, "east"), (3, "west")):                         # Gussets under the arm
    d.set(x, 9, 2, stairs("polished_andesite", side, top=True))
for x in (0, 4):
    for z in (1, 3):
        d.set(x, 10, z, slab(DARK, top=True))
    for z in (1, 3):                                               # The wheels that carry the rope
        d.set(x, 11, z, "grindstone[face=floor,facing=north]")
    d.set(x, 11, 2, "polished_deepslate_wall")
    rope(d, x, 12, 0, 4)
d.box(2, 2, 3, 2, 10, 3, "ladder[facing=south]")
d.set(2, 1, 3, "ladder[facing=south]")
d.box(1, 11, 2, 1, 11, 2, "iron_bars")
d.set(2, 12, 2, LAMP)
chair(d, 4, 12, 0, "south", -1)
for number, x in enumerate((0, 4)):
    d.mark(x, 12, 2, "cable", "north", number)
drifts(d)
d.save()
