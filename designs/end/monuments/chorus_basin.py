import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..", "landmarks")]
from kit import Design, SIDES, opposite, slab, stairs
from orchard_kit import *

# Once it ran over from bowl to bowl. Then the water was let out, the bowls were filled with earth, and something was planted that needs none
S, C = 9, 4
d = Design("chorus_basin", "Dry fountain", type="plaza", size=S, monument=True, world="end")
CELLS = [(x, z) for x in range(S) for z in range(S)]
far = lambda x, z: oct(x - C, z - C)


def bowl(y, r, lip="trim"):
    """A bowl whose rim lies on layer y: a thin lip, a round belly below, end stone inside."""
    for x, z in CELLS:
        f = far(x, z)
        if f > r + .3:
            continue
        side = facing_out(x - C, z - C)
        rim_here = any(far(x + a, z + b) > r + .3 for a, b in SIDES.values())
        d.set(x, y, z, stairs(lip, opposite(side), top=True) if rim_here else "grass" if y % 2 and abs(x - C) + abs(z - C) == 1 else "end_stone")
        if not rim_here:
            inner = any(far(x + a, z + b) > r - .7 for a, b in SIDES.values())
            d.set(x, y - 1, z, stairs("roof", opposite(side), top=True) if inner and (x, z) != (C, C) else "roof")


# ---- The basin on the ground
for x, z in CELLS:
    f = far(x, z)
    d.set(x, 0, z, "paving" if f > 3.4 else "paving_2")
    if f > 4.4:
        continue
    out = [side for side, (a, b) in SIDES.items() if far(x + a, z + b) > 4.4]
    if out:
        d.set(x, 1, z, stairs("trim", opposite(out[0])) if len(out) == 1 else slab("trim"))
    elif f > 2.9:
        d.set(x, 1, z, "roof")
        d.set(x, 2, z, slab("trim"))
    else:
        d.set(x, 1, z, "end_stone")
# One corner was never filled. The old floor is still there, and a bit of the pipe
for x, z in ((5, 6), (6, 5), (5, 5), (6, 6)):
    if far(x, z) <= 2.9:
        d.clear(x, 1, z, x, 1, z)
        d.set(x, 0, z, "prismarine")
d.set(5, 1, 5, "waxed_oxidized_lightning_rod[facing=up]")

# ---- The stem, and four mouths that nothing comes out of
d.box(C, 1, C, C, 17, C, "wall")
d.box(C, 2, C, C, 2, C, "trim")
for side, (a, b) in SIDES.items():
    d.set(C + a, 2, C + b, stairs("trim", opposite(side)))
    d.set(C + a, 7, C + b, stairs("trim", opposite(side), top=True))
bowl(9, 3)
bowl(14, 2)
bowl(18, 1)
d.set(C, 18, C, "end_stone")
d.set(C, 17, C, "roof")
d.set(C, 10, C, "trim")
d.set(C, 15, C, "trim")

# ---- What was planted
chorus(d, C, 19, C, 2, west=(2, {"north": 0}), east=(1, {}), south=0)
chorus(d, 3, 15, 5, 2, west=(1, {}), south=0)
chorus(d, 5, 15, 3, 2, east=(1, {}))
chorus(d, 2, 10, 3, 2, west=(2, {"north": (1, {})}), north=0)
chorus(d, 6, 10, 5, 2, east=(1, {}), south=0)
chorus(d, 5, 10, 2, 1)
chorus(d, 3, 10, 6, 2, south=(1, {}))
chorus(d, 2, 2, 3, 2, north=(2, {"west": 0}))
chorus(d, 3, 2, 6, 2, west=(1, {}))
chorus(d, 6, 2, 3, 3, east=(2, {}), north=(1, {}), south=0)
join_chorus(d)
d.save()
