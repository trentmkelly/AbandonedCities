"""The Horned Idol: a demon that climbs out of a pit of lava in the main square, its elbows higher than its shoulders.

The tongue is the stair to its mouth, where offerings were made. Behind the throat a ladder leads up to a booth in the
skull, where somebody worked the voice, and on to the crown between the horns.
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, slab, stairs
from sculpt import *

d = Design("horned_idol", "The Horned Idol", type="plaza", size=15, monument=True, world="nether")
M = 7.5
SKIN, RIDGE, HORN = "roof", "trim", "smooth_quartz"
TONGUE = "red_nether_brick"


def twice(shape):
    """The shape and its mirror image."""
    return lambda x, y, z: np.minimum(shape(x, y, z), shape(15 - x, y, z))


# ---- The square around it: a rim, chained off, and the pit
d.box(0, -2, 0, 14, 0, 14, "foundation")
for x in range(15):
    for z in range(15):
        edge = min(x, z, 14 - x, 14 - z)
        if edge == 0:
            d.set(x, 0, z, "paving_2" if (x + z) % 2 else "paving")
        elif edge == 1:
            d.set(x, 1, z, "foundation")
        else:
            d.box(x, 0, z, x, 1, z, "lava")
for i in range(1, 14):
    for x, z, axis in ((i, 1, "x"), (i, 13, "x"), (1, i, "z"), (13, i, "z")):
        d.set(x, 2, z, "trim_wall" if i in (1, 4, 7, 10, 13) else f"iron_chain[axis={axis}]")

# ---- The beast
skull = blend(1.2,
              egg((M, 13.4, 6.2), (4.4, 4.7, 4.5)),
              egg((M, 10.0, 8.4), (3.6, 2.3, 3.4)),                                        # muzzle
              twice(limb((3.9, 10.0, 6.4), (4.2, 5.0, 8.2), 1.2, 1.0)))                    # hinges of the jaw
jaw = blend(1.0, block((M, 2.3, 7.6), (3.5, 1.8, 3.2), round=1.2), egg((M, 2.4, 10.3), (2.5, 1.4, 1.5)))
neck = limb((M, 0, 5.0), (M, 10, 5.0), 3.7, 3.4)
back = egg((M, 1.0, 4.3), (4.8, 6.8, 2.7))
arms = twice(union(limb((4.2, 4.6, 3.8), (1.7, 9.4, 5.0), 1.8, 1.1),
                   limb((1.7, 9.4, 5.0), (2.0, 3.2, 12.0), 1.15, .95)))
elbows = twice(limb((1.6, 9.8, 4.8), (1.3, 13.0, 3.2), .85, .25))
sockets = twice(egg((4.9, 12.7, 10.6), (1.6, 1.15, 1.6)))
brow = twice(limb((2.9, 15.6, 8.4), (6.7, 14.0, 10.9), .85, .95))
nose = blend(.6, limb((M, 13.6, 10.2), (M, 11.0, 11.6), .75, 1.0), twice(egg((6.4, 10.6, 11.4), (.9, .75, .8))))
bones = twice(limb((3.1, 11.6, 7.4), (4.7, 10.6, 10.4), .8, .7))
ears = twice(limb((3.6, 12.6, 5.6), (.9, 14.4, 3.4), 1.0, .3))
horns = twice(curve([(4.2, 16.8, 6.4), (2.2, 18.2, 7.2), (1.2, 20.8, 6.8), (1.7, 24.2, 5.4), (4.0, 27.3, 5.2)], [1.7, 1.5, 1.2, .9, .3]))
small = twice(curve([(4.2, 16.2, 3.6), (2.9, 17.2, 2.0), (2.9, 20.0, .9)], [.95, .8, .3]))
spine = union(*(limb((M, y, z), (M, y + 1.8, z - 2.1), 1.05, .3) for y, z in ((15.8, 2.8), (12.6, 2.3), (9.4, 2.3), (6.2, 2.4))))
ribs = twice(union(*(limb((M, y, 1.9), (3.6, y - 1.0, 3.4), .5, .4) for y in (4.6, 7.4))))
hands = twice(union(egg((2.2, 2.9, 12.2), (1.5, .95, 1.5)), *(limb((x, 3.2, 12.6), (x + s, 2.7, 13.6), .5, .45) for x, s in ((.9, -.1), (2.2, 0), (3.5, .1)))))
claws = twice(union(*(limb((x, 2.6, 13.8), (x, 1.0, 14.4), .5, .3) for x in (.75, 2.2, 3.6))))
tusks = twice(curve([(4.4, 3.4, 11.0), (4.0, 5.4, 11.9), (3.6, 7.0, 12.0), (3.9, 8.4, 11.6)], [.95, .8, .55, .25]))
mouth = both(block((M, 6.0, 9.6), (2.5, 2.0, 5.5)), half_space((0, 4, 0), (0, -1, 0)))
carve(d, [(minus(union(skull, jaw, neck, back, arms, hands), mouth, sockets), SKIN), (union(brow, ears, spine), RIDGE), (minus(union(nose, bones), sockets), SKIN),
          (union(horns, small, elbows, claws, tusks), HORN)], 1, 27)

# ---- Eyes that never went out, under a frown
for flip in (lambda x: x, lambda x: 14 - x):
    for x, y in ((4, 13), (3, 13), (4, 12), (5, 12)):
        d.box(flip(x), y, 8, flip(x), y, 9 if x < 5 else 9, "shroomlight")
    d.set(flip(5), 12, 9, "ochre_froglight")

# ---- The mouth: a tongue to climb, teeth to duck under
for x in (6, 7, 8):
    d.clear(x, 2, 11, x, 7, 14)
    d.set(x, 1, 13, stairs(TONGUE, "north"))
    d.set(x, 2, 12, stairs(TONGUE, "north"))
    d.set(x, 1, 12, "red_nether_bricks")
    d.set(x, 1, 11, "red_nether_bricks")
    d.set(x, 2, 11, "red_nether_bricks")
    d.set(x, 3, 11, stairs(TONGUE, "north"))
d.box(5, 3, 4, 9, 3, 10, lambda x, y, z: "red_nether_bricks" if 6 <= x <= 8 else SKIN)
d.box(5, 8, 11, 9, 8, 11, lambda x, y, z: HORN if x % 2 else "polished_calcite_wall")
for x in (5, 7, 9):
    d.set(x, 7, 11, "polished_calcite_wall")
for x in (5, 9):
    d.set(x, 4, 10, "polished_calcite_wall")
for x in (6, 8):
    d.set(x, 10, 11, "magma_block")

# ---- Down the throat, up the skull
d.box(5, 9, 3, 9, 10, 9, SKIN)
d.clear(5, 11, 4, 9, 13, 8)
d.box(7, 4, 3, 7, 17, 3, SKIN)
d.box(5, 17, 4, 9, 17, 8, SKIN)
d.box(7, 4, 4, 7, 17, 4, "ladder[facing=south]")
for x in (6, 8):
    d.clear(x, 12, 9, x, 12, 11)
for x, y, z in ((5, 4, 4), (9, 4, 4)):
    d.set(x, y, z, "soul_soil")
    d.set(x, y + 1, z, "soul_fire")
d.set(5, 4, 6, "gold_block")
d.set(5, 5, 6, "decorated_pot[facing=east]")
d.set(5, 4, 7, "raw_gold_block")
d.set(5, 4, 5, "raw_gold_block")
d.set(9, 4, 7, "hopper[facing=down]")                   # Coins please
d.set(9, 4, 6, "gilded_blackstone")
d.set(9, 5, 6, "yellow_candle[candles=4,lit=true]")
d.loot(5, 4, 8, "shop", "east")

# The booth: a chair, the horn that roars, a row of levers, and somebody's last coffee
d.set(7, 11, 7, stairs("wood", "north"))
d.set(6, 11, 8, "note_block")
d.set(7, 11, 8, slab("wood", top=True))
d.set(8, 11, 8, "sculk_shrieker")
d.set(7, 12, 8, "flower_pot")
for x in (6, 8):
    d.set(x, 13, 8, "lever[face=wall,facing=north]")
d.set(5, 13, 6, "soul_lantern[hanging=true]")
d.set(9, 11, 6, "brewing_stand")
d.set(9, 11, 4, "bell[attachment=floor,facing=south]")
d.loot(5, 11, 5, "treasure", "east")

# The crown, where the high priests let themselves be seen
for x in range(3, 12):
    for z in range(1, 11):
        far = math.hypot((x - 7) / 3.4, (z - 6) / 3.9)
        if far <= 1.0:
            rim = max(math.hypot((x + a - 7) / 3.4, (z + b - 6) / 3.9) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) > 1.0
            if (x, z) != (7, 4):
                d.set(x, 17, z, ("gold_block" if (x + z) % 2 else "gilded_blackstone") if rim else SKIN)
            d.clear(x, 18, z, x, 19 if 4 < x < 10 else 18, z)
            if rim:
                d.set(x, 18, z, "gold_block" if (x + z) % 2 else None)

# Candles and skulls that people brought
for x, z, block in ((4, 13, "red_candle[candles=3,lit=true]"), (9, 13, "black_candle[candles=4,lit=true]"), (13, 4, "red_candle[candles=2,lit=true]"),
                    (1, 7, "black_candle[candles=3,lit=true]"), (10, 1, "red_candle[candles=4,lit=true]"), (4, 1, "wither_skeleton_skull[rotation=1]"),
                    (13, 10, "skeleton_skull[rotation=13]")):
    d.set(x, 2, z, block)
d.save()
