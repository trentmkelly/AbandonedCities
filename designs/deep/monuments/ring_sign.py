import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, stairs, slab, log
from sculpt import *

# The sign of the city: rings within rings around a needle. Here they turn, or did, each about another axis, around a light that has not gone out
S = 11
C = 5
M = 5.5
H = 11.5
d = Design("ring_sign", "Turning rings", type="crossing", size=S, monument=True, world="deep")
GLOW, COPPER = "sea_lantern", "waxed_cut_copper"

# The same sign lies flat in the ground
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "paving_2" if r <= 2.4 else "roof" if r <= 3.3 else "paving_2" if r <= 4.3 else GLOW if r <= 5.1 and (x + z) % 2 else "roof" if r <= 5.1 else "paving")
d.cylinder(C, 1, C, 2.3, 1, "trim")
d.cylinder(C, 2, C, 1.5, 2, "wall")
for x, z, side in ((C, C - 2, "south"), (C, C + 2, "north"), (C - 2, C, "east"), (C + 2, C, "west")):
    d.set(x, 2, z, stairs("trim", side))

needle = turned_on_lathe((M, 0, M), [(2, 1.4), (4, .8), (6, .55), (8, .5), (15, .5), (17, .5), (19, .3), (20, .1)])


def hoop(radius, thick, wide, normal):
    side, up, other = frame((normal[1], -normal[0], 0) if abs(normal[2]) < .9 else (1, 0, 0), normal)
    return ring((M, H, M), radius, thick, (side, up, other), wide=wide)


outer = hoop(5.0, .5, .75, (0, 0, 1))
middle = hoop(3.8, .5, .6, (.42, .9, 0))
inner = hoop(2.5, .5, .6, (.95, .25, .2))
carve(d, [(needle, "trim"), (outer, "roof"), (middle, "trim"), (inner, COPPER)], 3, 20, keep=True)
for x in range(S):
    for y in range(8, 16):
        for z in range(S):
            far = math.dist((x, y, z), (C, 11, C))
            if far <= 1.5 and (far <= 1.1 or d.get(x, y, z) is None):
                d.set(x, y, z, GLOW if far <= 1.1 else "light_blue_stained_glass")
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    d.set(round(C + 5 * math.cos(a)), round(11 + 5 * math.sin(a)), C, "pearlescent_froglight[axis=z]")
d.save()
