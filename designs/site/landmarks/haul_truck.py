"""A giant dump truck, parked level and for good. Up the stair across its front, through the canopy by ladder, and down into
the dump body, where somebody used to spend the breaks in a garden chair, out of sight of everyone but the sky."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab
from haul_truck_kit import *

d = Design("haul_truck", "Haul truck", size=17, world="site")
CX = 8

pit_floor(d)
for z in range(d.size):
    for x in (2, 3, 4, 12, 13, 14):
        if z < 15:
            d.set(x, 0, z, "packed_mud" if z % 2 else "coarse_dirt")
chassis(d, CX)
for x, outer in ((2, 0), (13, 1)):
    tyre(d, x, 1, 10, 2, outer)
tyre(d, 2, 1, 2, 2, 0), tyre(d, 4, 1, 2, 1, 0), tyre(d, 13, 1, 2, 2, 1), tyre(d, 12, 1, 2, 1, 0)

# ---- The dump body: floor on layer 6, flaring sides, a raised tail without a gate, the canopy over deck and cab
for z in range(0, 10):
    low = 7 if z < 2 else 6
    d.box(CX - 5, low, z, CX + 5, low, z, "smooth_stone" if z % 4 else STEP)
    for side in (-1, 1):
        rib = z % 3 == 1
        d.box(CX + 5 * side, low, z, CX + 5 * side, 9, z, paint)
        d.set(CX + 6 * side, 10, z, paint), d.set(CX + 5 * side, 10, z, paint)
        if rib:
            d.box(CX + 6 * side, low, z, CX + 6 * side, 9, z, WORN if z == 4 else ORANGE)
        d.set(CX + 6 * side, 11, z, slab("polished_blackstone")) if z < 9 else None
for z in range(3, 7, 3):
    d.box(CX - 3, 5, z + 2, CX + 3, 5, z + 2, DARK)
d.box(CX - 5, 6, 9, CX + 5, 11, 9, paint)
d.box(CX - 6, 11, 9, CX + 6, 11, 14, paint)
d.box(CX - 6, 11, 15, CX + 6, 11, 15, slab("polished_blackstone", top=True))
for x in range(CX - 6, CX + 7):
    d.set(x, 11, 14, ORANGE if x // 2 % 2 else BLACK)
for side in (-1, 1):
    d.box(CX + 6 * side, 6, 3, CX + 6 * side, 9, 7, paint)
    sign(d, CX + 6 * side, 8, 5)
    d.set(CX + 6 * side, 12, 13, LAMP)
# up through the canopy and down again
for y in range(DECK + 1, 12):
    d.set(CX, y, 10, "ladder[facing=south]")
for y in range(7, 12):
    d.set(CX, y, 8, "ladder[facing=north]")
d.set(CX, 11, 9, paint)
# ---- What is in it
for x, z, high in ((4, 2, 1), (5, 2, 1), (4, 3, 2), (4, 4, 1), (5, 3, 1), (12, 2, 1), (11, 2, 1), (12, 3, 1)):
    d.box(x, 7 if z > 1 else 8, z, x, (6 if z > 1 else 7) + high, z, "coarse_dirt" if (x + z) % 3 else "tuff")
d.set(9, 7, 5, stairs("acacia", "south")), d.set(7, 7, 5, stairs("acacia", "south"))
d.set(8, 7, 5, "barrel[facing=up]"), d.set(8, 8, 5, "potted_cactus")
d.box(6, 7, 3, 10, 7, 4, "orange_carpet"), d.box(7, 7, 3, 9, 7, 4, "white_carpet")
d.box(11, 7, 5, 11, 9, 5, RAIL)                                                 # a parasol
for x in (10, 11, 12):
    for z in (4, 5, 6):
        d.set(x, 10, z, "white_wool" if (x + z) % 2 else "orange_wool")
d.loot(12, 7, 8, "kitchen", "west")
d.set(4, 7, 8, "note_block"), d.set(4, 7, 7, "cauldron"), d.set(11, 7, 8, "decorated_pot")
# the break is over: a ladder still leans on the tail
for y in range(1, 8):
    d.set(CX + 1, y, 0, "ladder[facing=north]") if d.get(CX + 1, y, 1) else None
d.save()
