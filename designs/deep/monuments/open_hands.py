import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, stairs, slab, log
from sculpt import *

# Two hands of bronze, as high as a house, and between them a ball of light. They are open: it may be about to come down, or just gone up
S = 11
C = 5
M = 5.5
d = Design("open_hands", "Open hands", type="crossing", size=S, monument=True, world="deep")
BRONZE, GLOW = "waxed_cut_copper", "sea_lantern"

for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, GLOW if 3.6 < r < 4.4 and (x == C or z == C) else "paving_2" if r < 3.6 or 4.4 <= r < 5.4 else "roof" if r < 4.4 else "paving")
d.cylinder(C, 1, C, 2.3, 1, "trim")
d.cylinder(C, 2, C, 2.3, 2, "roof")
d.cylinder(C, 3, C, 2.3, 3, "trim")
for x, z in ((3, 5), (7, 5), (5, 3), (5, 7)):
    d.set(x, 2, z, GLOW)

parts = []
for s in (-1, 1):
    p = lambda x, y, z: (M + x * s, y, M + z * s)
    wrist = limb(p(.9, 3.5, 0), p(2.3, 7, 0), 1.35, 1.5)
    lean = frame((-.32 * s, 1, 0), (0, 0, 1))
    palm = block(p(3.4, 8.4, 0), (1.7, 2.9, .75), lean, round=.7)
    fingers = [curve([p(3.9, 9.6, z), p(4.75, 11.4, z * 1.12), p(4.8, 13.2, z * 1.2), p(4.2, 14.6 - abs(z + .6) * .3, z * 1.2)], [.68, .62, .58, .5]) for z in (-2.7, -.9, .9, 2.7)]
    thumb = curve([p(2.6, 7.2, 2.0), p(2.7, 8.6, 3.9), p(2.0, 10.2, 4.5), p(1.2, 11.4, 4.3)], [1.0, .8, .65, .55])
    parts.append((union(blend(.8, wrist, palm), thumb, *fingers), BRONZE))
carve(d, parts, 4, 16, keep=True)

# The ball
for x in range(S):
    for z in range(S):
        for y in range(9, 18):
            far = math.dist((x, y, z), (C, 13, C))
            if far <= 2.6:
                d.set(x, y, z, "light_blue_stained_glass" if far > 1.6 else GLOW)
d.save()
