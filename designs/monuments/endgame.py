import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log
from sculpt import *

# A black knight stands over the toppled white king. Somebody lost.
S = 13
d = Design("endgame", "Endgame", type="park", size=S, monument=True)
BLACK, WHITE = "polished_deepslate", "smooth_quartz"

# A piece of a board without end: squares three wide, cut off at the edge of the plot
d.box(0, 0, 0, 12, 0, 12, lambda x, y, z: "paving" if ((x + 1) // 3 + (z + 1) // 3) % 2 == 0 else "road")



def round_step(cx, y, cz, material):
    """A step five wide with cut corners, sloping in to a square three wide."""
    d.box(cx - 1, y, cz - 1, cx + 1, y, cz + 1, material)
    for facing, (dx, dz) in SIDES.items():
        for i in (-1, 0, 1):
            d.set(cx - dx * 2 + abs(dz) * i, y, cz - dz * 2 + abs(dx) * i, stairs(material, facing))


# The knight, looking east
KX, KZ = 4, 5
d.cylinder(KX, 1, KZ, 2.3, 1, BLACK)
round_step(KX, 2, KZ, BLACK)
d.box(KX - 1, 3, KZ - 1, KX + 1, 3, KZ + 1, BLACK)
d.cylinder(KX, 4, KZ, 2.3, 4, slab(BLACK, top=True))
d.box(KX - 1, 4, KZ - 1, KX + 1, 4, KZ + 1, BLACK)
KNIGHT = """
....#.........
....##........
...####.......
..#######.....
.#########....
.###########..
############..
#############.
.#############
##############
.#######.#####
########..###.
.######.......
#######.......
.########.....
#########.....
.#########....
##########....
.#########....
.########.....
..#######.....""".split()
carve(d, [(picture(KNIGHT, 2, 15.5, KZ + .5, 1.5), BLACK)], 5, 15)
for z, side in ((KZ - 2, "north"), (KZ + 2, "south")):
    d.set(5, 11, z, f"polished_blackstone_button[face=wall,facing={side}]")

# The king, on his side: he lies on the rim of his foot and on his crown, which points to the street
KING = [(0, 2.5), (1.99, 2.5), (2.0, 2.0), (2.99, 2.0), (3, 1.5), (5.99, 1.4), (6, 2.1), (6.99, 2.1), (7, 1.4), (7.99, 1.4), (8, 2.0), (8.99, 2.0), (9, 2.5), (9.99, 2.5), (10, .5), (13, .5)]
lengths, radii = zip(*KING)
king = lambda x, y, z: np.hypot(y - 3.5, x - 10.5) - np.interp(z, lengths, radii)
carve(d, [(king, WHITE)], 1, 7)
d.box(9, 3, 11, 11, 3, 11, WHITE)

# One pawn left
PX, PZ = 2, 10


def bevelled(y, top):
    """Three by three, its edges sloping in upwards, or downwards if `top`."""
    d.set(PX, y, PZ, WHITE)
    for facing, (dx, dz) in SIDES.items():
        for i in (-1, 0, 1):
            d.set(PX - dx + abs(dz) * i, y, PZ - dz + abs(dx) * i, stairs(WHITE, "south" if dx and i < 0 else "north" if dx and i > 0 else facing, top=top))


bevelled(1, False)
d.box(PX, 2, PZ, PX, 3, PZ, WHITE)
d.box(PX - 1, 3, PZ - 1, PX + 1, 3, PZ + 1, lambda x, y, z: None if (x, z) == (PX, PZ) else slab(WHITE, top=True))
bevelled(4, True)
bevelled(5, False)
d.set(PX, 6, PZ, slab(WHITE))
d.save()
