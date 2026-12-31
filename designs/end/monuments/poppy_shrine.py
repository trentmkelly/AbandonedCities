"""One poppy, on the only grass for a long way."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../landmarks")]
from kit import Design, SIDES, log, opposite, slab, stairs
from rimwork import *

S, C = 9, 4
d = Design("poppy_shrine", "A flower under glass", type="islet", size=S, monument=True, world="end")
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "paving" if r < 1.6 else "paving_2" if r < 2.6 else "paving" if r < 3.7 else "trim" if r < 4.6 else "grass")
d.box(3, 0, 8, 5, 0, 8, "paving")
# ---- Four stems that lean out, and a thin roof that hardly touches them
for u in (1, -1):
    for v in (1, -1):
        X, Z = (lambda n, u=u: C + u * n), (lambda n, v=v: C + v * n)
        d.set(X(3), 1, Z(3), "trim")
        d.box(X(3), 2, Z(3), X(3), 7, Z(3), "trim_wall")
        d.set(X(3), 5, Z(3), "accent")
        d.set(X(3), 8, Z(3), "trim")
        d.set(X(2), 8, Z(3), stairs("trim", "east" if u > 0 else "west", top=True))
        d.set(X(3), 8, Z(2), stairs("trim", "south" if v > 0 else "north", top=True))
        d.set(X(4), 9, Z(4), stairs("roof", "west" if u > 0 else "east", top=True))
        d.set(X(4), 10, Z(4), slab("roof"))
        d.set(X(3), 10, Z(3), slab("roof"))
for n, y in ((3, 9), (2, 10), (1, 11)):
    for x, z, side in ring_of(C - n, C - n, C + n, C + n):
        corner = abs(x - C) == n and abs(z - C) == n
        d.set(x, y, z, "roof" if corner and n > 1 else stairs("roof", opposite(side)))
d.set(C, 12, C, "roof")
for x, z, side in ((3, 4, "east"), (5, 4, "west"), (4, 3, "south"), (4, 5, "north")):
    d.set(x, 12, z, stairs("roof", side))
spire(d, C, 13, C, ("trim", "trim_wall", "end_rod[facing=up]"))
d.set(C, 11, C, "lamp")                         # Its only sun
# ---- The plinth, the bit of earth, and the bell
d.box(3, 1, 3, 5, 1, 5, "trim")
d.box(3, 2, 3, 5, 2, 5, "accent")
for x, z, side in ring_of(2, 2, 6, 6):
    if (x == C or z == C):
        d.set(x, 1, z, stairs("trim", opposite(side)))
d.set(C, 3, C, "grass_block")
d.set(C, 4, C, "poppy")
for x, z, side in ring_of(3, 3, 5, 5):
    d.box(x, 3, z, x, 4, z, "glass_pane")
d.box(3, 5, 3, 5, 5, 5, lambda x, y, z: "glass" if x == C or z == C else None)
d.set(C, 6, C, "waxed_copper_chain[axis=y]")
d.set(C, 7, C, "waxed_copper_chain[axis=y]")
d.set(C, 8, C, "waxed_copper_chain[axis=y]")
d.set(C, 9, C, "waxed_copper_chain[axis=y]")
d.set(C, 10, C, "waxed_copper_chain[axis=y]")
# ---- A stone to kneel at, for somebody much taller, hollowed by use
d.box(3, 1, 7, 5, 1, 7, "trim")
d.set(3, 2, 7, slab("trim"))
d.set(5, 2, 7, slab("trim"))
d.set(4, 1, 7, stairs("trim", "north"))
# ---- Old wax, and what was left here
for x, z, n in ((6, 5, 4), (6, 3, 3), (2, 5, 4), (2, 3, 2), (3, 6, 3), (5, 6, 1)):
    if (x + z) % 2:
        d.set(x, 1, z, "smooth_quartz_slab[type=bottom]" if n > 3 else f"white_candle[candles={n},lit=false]")
    else:
        d.set(x, 1, z, f"candle[candles={n},lit=false]")
d.set(7, 1, 4, "smooth_quartz")
d.set(7, 2, 4, "white_candle[candles=4,lit=false]")
d.set(1, 1, 4, "smooth_quartz")
d.set(1, 2, 4, "candle[candles=3,lit=false]")
d.set(1, 1, 5, "white_carpet")
d.set(7, 1, 3, "white_carpet")
d.set(4, 1, 1, "decorated_pot")
d.set(3, 1, 1, "turtle_egg[eggs=2]")
d.set(5, 1, 1, "flower_pot")
d.set(0, 1, 6, "potted_dead_bush")
d.save()
