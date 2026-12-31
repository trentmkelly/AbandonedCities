import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, stairs, slab, log
from sculpt import *

# One of the horses that drew the sea god's chariot rears out of a wave, its wings thrown open. It is white in every city, so that it stands out
# from its wings and from the water in the black one too
S = 11
C = 5
M = 5.5
d = Design("winged_horses", "Winged horse", type="crossing", size=S, monument=True, world="deep")
GLOW, HORSE, WING, DEEP, CREST = "sea_lantern", "smooth_quartz", "roof", "foundation", "blue_ice"

for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        a = math.atan2(z - C, x - C)
        d.set(x, 0, z, "paving_2" if r < 2.5 or r < 5.4 and math.sin(3 * a + r * 1.6) > .1 else "paving")

p = lambda z, y, side=0.0: (M + side, y, z)
trunk = blend(.7, egg(p(3.2, 7.6), (1.75, 1.8, 1.8)), limb(p(3.3, 7.8), p(5.9, 10.8), 1.55, 1.7), limb(p(6.0, 11.4), p(6.5, 15.2), 1.5, .95))
head = blend(.3, egg(p(7.1, 15.6), (1.3, 1.05, 1.1)), limb(p(7.4, 15.5), p(10.1, 13.4), .95, .72))
ears = union(*(limb(p(6.5, 16.2, k), p(6.4, 17.1, k * 1.05), .55, .4) for k in (-1, 1)))
fore = union(path([p(6.6, 10.6, -1.1), p(9.2, 11.4, -2.2), p(10.0, 9.0, -2.1)], [.95, .68, .6]), path([p(6.4, 9.9, 1.1), p(8.9, 9.6, 2.2), p(9.4, 7.2, 2.1)], [.95, .68, .6]))
hind = union(*(path([p(3.4, 7.2, k * 1.1), p(4.9, 6.0, k * 1.35), p(3.9, 4.2, k * 1.35)], [1.2, .75, .6]) for k in (-1, 1)))
mane = curve([p(6.9, 17.0), p(5.7, 16.2), p(4.9, 14.2), p(4.4, 12.2)], [.42, .6, .62, .45])
tail = curve([p(1.9, 8.6), p(.9, 9.3, .5), p(.7, 7.8, 1.5), p(.8, 6.4, .8), p(1.5, 5.2, -.4)], [.5, .62, .7, .75, .8])

wings = []
TIPS = [(4.9, 18.0, 3.4), (5.2, 16.6, 2.7), (5.2, 15.2, 2.0), (5.1, 13.8, 1.5), (4.7, 12.5, 1.1), (3.9, 11.3, 1.0), (2.9, 10.3, 1.3)]
for s in (-1, 1):
    root, wrist = np.array((M + 1.2 * s, 11.2, 5.4)), np.array((M + 3.5 * s, 15.0, 4.7))
    wings.append(limb(root, wrist, .75, .6))
    for k in range(13):
        a, b = np.array(TIPS[k // 2]), np.array(TIPS[min(6, (k + 1) // 2)])
        side, y, z = (a + b) / 2
        start = wrist + (root - wrist) * k / 12
        tip = np.array((M + side * s, y, z))
        if k % 2:  # between two feathers the edge is notched
            tip = start + (tip - start) * .8
        wings.append(limb(start, tip, .55, .5))

wave = union(turned_on_lathe((M, 0, M), [(1, 2.5), (3, 2.2), (5, 2.7), (5.6, 2.4), (6.2, 1.2)]),
             curve([(M, 3, 3.6), (M, 5, 2.2), (M, 6.4, 1.0), (M, 6.2, .5)], [1.7, 1.6, 1.0, .5]))
splash = union(*(curve([(M + 1.6 * s, 3, M + 1.6 * a), (M + 2.6 * s, 5.2, M + 2.2 * a), (M + 3.7 * s, 6.8, M + 3.2 * a), (M + 4.4 * s, 7.6, M + 3.4 * a)], [1.1, 1.0, .7, .45]) for s in (-1, 1) for a in (-1, 1)))
carve(d, [(union(wave, splash), CREST), (union(*wings, mane, tail), WING), (union(trunk, head, ears, fore, hind), HORSE)], 1, 18, only_full=(CREST,))
for x in (C - 1, C + 1):
    d.set(x, 15, 7, "polished_blackstone")  # its eyes, which look to the sides
    d.set(x, 15, 8, stairs(HORSE, "north"))
    d.set(x, 17, 6, stairs(HORSE, "east" if x < C else "west"))  # and its ears, narrow at the tip
d.clear(C, 17, 6, C, 17, 7)
# The avenue stays open on all sides up to layer 4
for x, y, z in [at for at in d.blocks if 1 <= at[1] < 5 and not (3 <= at[0] <= 7 and 3 <= at[2] <= 7)]:
    d.clear(x, y, z, x, y, z)
# The wave is dark below and bright where it breaks, with light in it and foam on top
for (x, y, z), block in list(d.blocks.items()):
    if y < 1 or block != CREST:
        continue
    if y == 3 and (x, z) in ((3, 5), (7, 5), (5, 3), (5, 7)):
        d.set(x, y, z, GLOW)
    elif y + (x * 2 + z) % 3 < 5:
        d.set(x, y, z, DEEP)
    elif (x, y + 1, z) not in d.blocks:
        d.set(x, y, z, "packed_ice")
        if y >= 6:
            d.set(x, y + 1, z, slab("smooth_quartz"))
d.save()
