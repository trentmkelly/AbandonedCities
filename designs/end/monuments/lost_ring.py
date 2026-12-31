import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..", "..", "monuments"), os.path.join(HERE, "..", "landmarks")]
from kit import Design, opposite, slab, stairs
from orchard_kit import facing_out, oct
import sculpt
from sculpt import carve, frame, ring

# Rings within rings around a needle. There were four; the third one is gone, and its bearings hold nothing
S, C, M = 11, 5, 5.5
d = Design("lost_ring", "Rings and needle", type="plaza", size=S, monument=True, world="end")
SIDES = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
METAL = "waxed_weathered_cut_copper"
MIDDLE = 11

# ---- The plinth, eight-sided. On the ground around it the same rings are laid, and one of them is only a groove
for x in range(S):
    for z in range(S):
        f = oct(x - C, z - C)
        side = facing_out(x - C, z - C)
        d.set(x, 0, z, "paving" if f > 4.4 else "paving_2")
        if f <= 3.4:
            out = [s for s, (a, b) in SIDES.items() if oct(x + a - C, z + b - C) > 3.4]
            d.set(x, 1, z, stairs("trim", opposite(out[0])) if out else "trim")
        if f <= 2.4:
            out = [s for s, (a, b) in SIDES.items() if oct(x + a - C, z + b - C) > 2.4]
            d.set(x, 2, z, "wall")
            d.set(x, 3, z, stairs("trim", opposite(out[0]), top=True) if len(out) == 1 else "trim")
        if f <= 1.4:
            d.set(x, 4, z, stairs("roof", opposite(side)) if (x, z) != (C, C) else "roof")

# ---- The needle
for y in range(4, 23):
    d.set(C, y, C, "trim" if y < 6 or 9 <= y <= 13 else "trim_wall" if y < 19 else "end_rod[facing=up]")
d.set(C, 5, C, "roof")

# ---- The rings, from outside inwards, each turning in the one around it
HUB = (M, MIDDLE + .5, M)
ACROSS, ALONG, UP = (1, 0, 0), (0, 0, 1), (0, 1, 0)
carve(d, [(ring(HUB, 4.8, .7, (ACROSS, ALONG, UP), .5), "trim")], MIDDLE - 5, MIDDLE + 5, keep=True)
carve(d, [(ring(HUB, 3.0, .6, (ALONG, ACROSS, UP), .5), "roof")], MIDDLE - 5, MIDDLE + 5, keep=True)
carve(d, [(ring(HUB, 2.1, .5, (ACROSS, UP, ALONG), .5), "accent")], MIDDLE, MIDDLE, keep=True, only_full=("accent",))
for a, b in SIDES.values():
    d.set(C + a, MIDDLE, C + b, "trim")

# Between the first and the next there is room for one more. Its bearings are open, and polished by long use
for x, into in ((0, "west"), (S - 1, "east")):
    n = 1 if x == 0 else -1
    d.box(x, MIDDLE - 1, C - 1, x, MIDDLE + 1, C + 1, "trim")
    for y in (MIDDLE - 1, MIDDLE + 1):
        d.set(x + n, y, C, stairs(METAL, into, top=y > MIDDLE))
    for z in (C - 1, C + 1):
        d.set(x + n, MIDDLE, z, stairs(METAL, into))
    d.set(x + n, MIDDLE, C, "gold_block")
d.save()
