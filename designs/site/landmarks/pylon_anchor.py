"""The heavy mast at a bend of the line. The wires end here: every one is caught by a string of insulators on either side and
carried past the arm in a loop. A crew was halfway through mending one of them.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid_kit import *
from kit import Design

d = Design("pylon_anchor", "Anchor pylon", size=17, world="site")
C = 8
TOP = 33
WAIST = 18
feet(d, C, C, 6)
half = lattice(d, C, C, [(1, 6.3), (WAIST, 2), (TOP, 2)], TOP, [1, 10, WAIST], ring=STEEL)
for a, b in ((WAIST, 20), (20, 26), (26, 31)):                    # The upper body is a tower of crosses
    for y in range(a + 1, b):
        for u in {(y - a) % 3 - 1, 1 - (y - a) % 3}:
            brace(d, C, C, 2, u, y)
HEADS = ((20, 5, (2, 3)), (26, 8, (0, 5)), (31, 6, (1, 4)))


def sideways(x, y, number):
    """Two strings of insulators that lie in the line, and the loop that leads the current past the arm."""
    for s, side in ((-1, "north"), (1, "south")):
        d.set(x, y, C + s, STEEL)
        d.set(x, y, C + 2 * s, "iron_chain[axis=z]")
        d.box(x, y, C + 3 * s, x, y, C + 4 * s, CLAY)
        d.set(x, y, C + 5 * s, DISC)
        d.mark(x, y, C + 5 * s, "wire", side, number)
        d.box(x, y - 2, C + 5 * s, x, y - 1, C + 5 * s, CHAIN)
    d.box(x, y - 3, C - 5, x, y - 3, C + 5, "iron_chain[axis=z]")
    d.set(x, y - 1, C, CHAIN)                                     # Something has to hold the loop away from the steel
    d.set(x, y - 2, C, DISC)


for y, reach, wires in HEADS:
    for x in range(C - 2, C + 3):
        for z in (C - 2, C + 2):
            d.set(x, y, z, STEEL)
    for s in (-1, 1):
        d.box(C + 2 * s, y, C - 1, C + 2 * s, y, C + 1, STEEL)
        d.clear(C + 2 * s, y + 1, C - 1, C + 2 * s, y + 3, C + 1)
    arm(d, C, C, y, reach, root=2, rise=4)
    for s in (-1, 1):                                             # Heavier where it leaves the body
        for z, side in ((C - 2, "north"), (C + 2, "south")):
            d.set(C + 3 * s, y, z, STEEL)
        d.set(C + reach * s, y, C, STEEL)
    deck(d, C - 1, C - 1, C + 1, C + 1, y)
    sideways(C - reach, y, wires[0])
    sideways(C + reach, y, wires[1])

# The peak: four legs that meet
for y, k in ((TOP, 2), (TOP + 1, 2), (TOP + 2, 1), (TOP + 3, 1)):
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.set(C + sx * k, y, C + sz * k, STEEL)
for u in range(-1, 2):
    for s in (-1, 1):
        d.set(C + u, TOP + 1, C + 2 * s, plate("north" if s < 0 else "south"))
        d.set(C + 2 * s, TOP + 1, C + u, plate("west" if s < 0 else "east"))
        d.set(C + u, TOP + 3, C + s, STEEL)
        d.set(C + s, TOP + 3, C + u, STEEL)
for u in (-1, 1):
    brace(d, C, C, 1, 0, TOP + 2)
d.set(C, TOP + 3, C, STEEL)
d.set(C, TOP + 4, C, LAMP)
d.set(C, TOP + 5, C, ROD)

# Ladders: first along the north, then from landing to landing on the other side each time
deck(d, C - half[10] + 1, C - half[10] + 1, C + half[10] - 1, C + half[10] - 1, 10)
rail(d, C - half[10] + 1, C - half[10] + 1, C + half[10] - 1, C + half[10] - 1, 11)
climb(d, C, C, 1, 10, "north")
climb(d, C - 1, C, 11, 20, "west")
for y in range(18, 21):
    d.set(C - 2, y, C, STEEL)
climb(d, C, C + 1, 21, 26, "south")
climb(d, C, C - 1, 27, 31, "north")

# The crew's day: a seat hung under the middle arm, a winch on the first landing, lunch on the second
d.box(C + 5, 22, C, C + 5, 25, C, CHAIN)
d.set(C + 5, 21, C, slab("spruce", top=True))
d.set(C + 2, 11, C - 1, "grindstone[face=floor,facing=north]")
d.set(C + 2, 11, C - 2, "barrel[facing=up]")
d.loot(C - 2, 11, C - 2, "tools", "south")
d.set(C - 2, 11, C + 2, "smithing_table")
d.set(C - 2, 12, C + 2, "flower_pot")
d.set(C + 1, 11, C + 2, stairs("spruce", "south"))
d.set(C + 2, 11, C + 2, "blue_wool")
for y in (14, 15, 16):                                            # The winch rope
    d.set(C + 2, y, C - 1, CHAIN)
d.box(C + 2, 12, C - 1, C + 2, 13, C - 1, CHAIN)
d.set(C + 2, 17, C - 1, STEEL)
d.set(C + 2, 17, C, STEEL)
for s in (-1, 1):
    d.set(C + s * half[3], 3, C + half[3], BLUE)
    d.set(C + s * half[4], 4, C + half[4], WHITE)
d.save()
