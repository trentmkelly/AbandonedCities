import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log, opposite
from sculpt import *

# A colossal hand reaches out of the ground
S = 13
d = Design("reaching_hand", "The Hand", type="park", size=S, monument=True)
STONE = "trim"
M = 6.2

arm = blend(2.0, limb((M, -1, 6), (M, 3, 6), 2.2, 1.9), block((M, 7.0, 6), (3.8, 3.0, 1.3), round=1.0))
heel = union(egg((M + 2.1, 5.8, 6.9), (1.9, 2.3, 1.35)))


def finger(x, y, spread, lengths, curl, r):
    points, bend = [(x, y, 6.0)], 0
    for length, more in zip(lengths, curl):
        bend += more
        px, py, pz = points[-1]
        points.append((px + spread * length, py + length * math.cos(bend), pz + length * math.sin(bend)))
    return path(points, [r, r, r, r * .85])


fingers = union(finger(2.95, 9.0, -.28, (2.0, 1.6, 1.2), (.15, .35, .5), .9),
                finger(4.7, 9.6, -.08, (2.9, 2.0, 1.6), (.1, .3, .45), .95),
                finger(7.25, 9.8, .05, (3.2, 2.2, 1.7), (.05, .2, .3), .95),
                finger(9.2, 9.4, .26, (2.8, 1.9, 1.5), (.0, .1, .2), .95))
thumb = path([(M + 2.2, 4.6, 6.6), (M + 4.2, 6.4, 7.4), (M + 5.3, 8.4, 7.9), (M + 5.5, 10.0, 8.1)], [1.5, 1.15, .95, .8])

# Lawn all round, and paving that the arm has pushed aside
for x in range(S):
    for z in range(S):
        dx, dz = x - 6, z - 6
        r = math.hypot(dx, dz * 1.15)
        d.set(x, 0, z, "paving" if r > 4.6 else "coarse_dirt")
        outwards = ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")
        if 3.3 < r <= 4.6:
            roll = d.random.random()
            d.set(x, 1, z, slab("trim") if roll < .35 else stairs("trim", opposite(outwards)) if roll < .75 else None)
        elif r <= 3.3:
            d.set(x, 1, z, "coarse_dirt")
# Benches to sit and look up from
for x in (2, 3, 9, 10):
    d.set(x, 1, 11, stairs("wood", "south"))
for x, side in ((1, "west"), (4, "east"), (8, "west"), (11, "east")):
    d.set(x, 1, 11, slab("trim"))
web = block((5.9, 9.8, 6), (3.0, 1.35, .75))  # fills the gaps where the fingers meet the palm
carve(d, [(union(arm, web, heel, fingers, thumb), STONE)], 1, 20)
d.save()
