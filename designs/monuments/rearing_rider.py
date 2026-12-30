import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log
from sculpt import *

S = 15
d = Design("rearing_rider", "The Last Charge", type="plaza", size=S, monument=True)
M = 7.5
HORSE, MAN = "waxed_oxidized_cut_copper", "waxed_weathered_cut_copper"

COPPER = "waxed_oxidized_chiseled_copper"

# The square: a dark frame, light slabs, and a carpet of setts around the plinth
d.box(0, 0, 0, 14, 0, 14, lambda x, y, z: "paving_2" if x in (0, 14) or z in (0, 14) else "cobbles" if x in (1, 13) or z in (1, 13) else "paving")


def ringed(x1, z1, x2, z2, y, top=False):
    """Stairs all round: steps, or a cornice if `top`."""
    inwards = {"south": (x1, z1, x2, z1), "north": (x1, z2, x2, z2), "east": (x1, z1 + 1, x1, z2 - 1), "west": (x2, z1 + 1, x2, z2 - 1)}
    for facing, (a, b, c, e) in inwards.items():
        d.box(a, y, b, c, y, e, stairs("trim", facing, top=top))


# The plinth: a step, a die with sunken panels between piers, and a cornice
ringed(2, 4, 12, 10, 1)
d.box(3, 1, 5, 11, 5, 9, "accent")
for x in (3, 5, 9, 11):
    for z in (5, 9):
        d.box(x, 1, z, x, 4, z, "trim")
for z in (5, 9):
    d.box(6, 2, z, 8, 4, z, COPPER)
d.box(3, 1, 5, 11, 1, 9, "trim")
d.box(3, 5, 5, 11, 5, 9, "trim")
ringed(2, 4, 12, 10, 5, top=True)

# Bollards and chains keep people off the grass there never was; the front stands open
for x in (1, 13):
    for z in (2, 7, 12):
        d.set(x, 1, z, "trim_wall")
        d.set(x, 2, z, slab("trim"))
    for z in (3, 4, 5, 6, 8, 9, 10, 11):
        d.set(x, 1, z, "iron_chain[axis=z]")

both_sides = lambda f: union(f(-1), f(1))
body = blend(0.8,
             limb((10.2, 10.7, M), (7.0, 13.4, M), 1.7, 1.6),
             limb((6.3, 13.8, M), (4.5, 17.4, M), 1.4, 0.8),
             egg((10.4, 10.6, M), (1.7, 1.9, 1.75)))
head = blend(0.3, limb((4.4, 17.7, M), (2.1, 16.2, M), 0.85, 0.55), egg((4.0, 17.2, M), (.95, .9, .75)))
ears = both_sides(lambda s: limb((4.7, 18.3, M + .5 * s), (4.9, 19.3, M + .5 * s), .4, .3))
mane = curve([(5.2, 18.5, M), (6.0, 17.0, M), (6.9, 15.3, M)], [.45, .6, .5])
hind = both_sides(lambda s: blend(.3, limb((10.2, 10.3, M + s), (9.0, 8.9, M + 1.2 * s), 1.2, .8), limb((9.0, 8.9, M + 1.2 * s), (11.2, 7.9, M + 1.2 * s), .65, .5),
                                  limb((11.2, 7.9, M + 1.2 * s), (10.3, 6.2, M + 1.2 * s), .5, .5), limb((10.3, 6.3, M + 1.2 * s), (9.8, 6.2, M + 1.2 * s), .5, .5)))
fore = union(path([(5.6, 13.2, M - 1), (2.9, 14.0, M - 1.2), (2.2, 12.2, M - 1.2)], [.8, .55, .5]),
             path([(5.6, 12.6, M + 1), (2.8, 12.2, M + 1.2), (2.0, 10.2, M + 1.2)], [.8, .55, .5]))
tail = curve([(11.6, 11.4, M), (13.0, 11.6, M), (14.0, 9.6, M), (13.4, 7.0, M)], [.5, .7, .75, .45])

torso = blend(.3, limb((8.9, 14.6, M), (8.7, 17.4, M), .9, 1.1), limb((8.7, 17.7, M - 1.2), (8.7, 17.7, M + 1.2), .65))
legs = both_sides(lambda s: path([(8.8, 14.5, M + .8 * s), (7.1, 13.2, M + 1.9 * s), (8.2, 11.1, M + 2.1 * s), (7.2, 10.8, M + 2.1 * s)], [.7, .6, .5, .5]))
arm = path([(8.5, 17.7, M + 1.3), (6.9, 18.3, M + 2.0), (5.6, 20.2, M + 2.0)], [.55, .5, .5])
rein = path([(8.6, 17.7, M - 1.3), (8.2, 16.0, M - 1.8), (6.6, 15.9, M - .8)], [.55, .5, .45])
cloak = union(*(curve([(9.3, 17.7, M + s * .7), (10.8, 16.8 - .3 * abs(s), M + s * 1.0), (12.4, 16.6 - .4 * s, M + s * 1.1), (14.3 - abs(s), 15.2, M + s * 1.1)], [.7, .6, .5, .45]) for s in (-1, 0, 1)))
carve(d, [(union(body, head, ears, mane, hind, fore, tail), HORSE), (union(torso, legs, arm, rein, cloak), MAN)], 6, 28)
# Head and helmet, with a crest that streams behind. Drawn by hand: at this size a carved head is only a bump
d.box(8, 18, 7, 8, 19, 7, MAN)
d.set(7, 19, 7, stairs(MAN, "east", top=True))
d.set(8, 20, 7, HORSE)
d.set(9, 20, 7, slab(HORSE, top=True))
d.set(9, 19, 7, stairs(HORSE, "west", top=True))
d.set(10, 20, 7, slab(HORSE))
d.set(11, 19, 7, slab(HORSE, top=True))

# The sabre
for y in (21, 22, 23):
    d.set(5, y, 9, "iron_bars")
d.save()
