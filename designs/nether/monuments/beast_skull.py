"""The skull of some horned beast, sunk in the ground up to its jaws. One walks in between its teeth. Something still burns
behind the eyes, and people left candles in the hollow where it used to think."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, stairs

d = Design("beast_skull", "Beast skull", type="park", size=15, monument=True, world="nether")
R = d.random
BONE, SMOOTH, BLACK, HORN, GLOW = "bone_block[axis=y]", "smooth_quartz", "black_concrete", "polished_basalt[axis=y]", "shroomlight"
C = 7                                                               # The middle

# Half the width of the head on every layer, and how far south its face comes
WIDE = {1: 4.2, 2: 4.3, 3: 4.4, 4: 4.6, 5: 5.4, 6: 5.6, 7: 5.5, 8: 5.3, 9: 5.1, 10: 4.4, 11: 3.5, 12: 2.2}
FACE = {1: 12, 2: 12, 3: 12, 4: 12, 5: 12, 6: 11, 7: 9, 8: 9, 9: 9, 10: 10, 11: 8, 12: 7}


def solid(a, y, z):
    if y not in WIDE:
        return False
    wide = WIDE[y]
    if z < 6:                                                       # Round at the back
        return (a / wide) ** 2 + ((6 - z) / (5.3 if y < 10 else 4.6 if y < 12 else 3)) ** 2 <= 1.02
    if z > FACE[y]:
        return False
    if y <= 6 and z > 8:                                            # The muzzle narrows
        return a <= 3.4 if y < 6 else a <= 2.4
    if y >= 11 and z == FACE[y]:
        return a <= wide - 1
    return a <= wide


def hollow(a, y, z):
    if y <= 3 and 6 <= z <= 13 and a <= 2:
        return True
    return y <= 9 and (a / 3.7) ** 2 + ((z - 5) / 3.3) ** 2 + (max(0, y - 5) / 4.6) ** 2 <= 1


for x in range(15):                                                 # The ground it lies in
    for z in range(15):
        r = math.hypot(x - 7, z - 7)
        d.set(x, 0, z, "paving_2" if max(abs(x - 7), abs(z - 7)) == 7 else "soul_soil" if r < 6 + R.random() * 2 else "grass")
        for y in range(1, 13):
            if solid(abs(x - C), y, z) and not hollow(abs(x - C), y, z):
                d.set(x, y, z, BONE)


def both(a, y, z, block, other=None):
    """The same on both sides; `other` for blocks that have to be turned round in the east."""
    d.set(C - a, y, z, block)
    d.set(C + a, y, z, other or block)


# The bridge of the nose, and the nose itself
d.box(C - 1, 7, 9, C + 1, 7, 11, BONE)
d.box(C - 1, 8, 9, C + 1, 8, 10, BONE)
d.box(C - 1, 9, 9, C + 1, 9, 10, BONE)
for y in (5, 6):
    z = FACE[y]
    both(1, y, z, None)
    d.clear(C - 1, y, z, C - 1, y, z)
    d.clear(C + 1, y, z, C + 1, y, z)
    both(1, y, z - 1, BLACK)
d.set(C, 6, 12, stairs("smooth_quartz", "north"))
d.box(C - 1, 7, 12, C + 1, 7, 12, None)
# The sockets: three wide, two deep, with a fire at the back
for a in (2, 3, 4):
    for y in (7, 8, 9):
        for z in (8, 9, 10):
            d.clear(C - a, y, z, C - a, y, z)
            d.clear(C + a, y, z, C + a, y, z)
        both(a, y, 7, None if a == 2 else GLOW if y < 9 else BLACK)
        if a == 2:                                                  # Open beside the fire: from within one looks out through the eyes
            d.clear(C - a, y, 7, C - a, y, 7)
            d.clear(C + a, y, 7, C + a, y, 7)
    both(a, 6, 9, BONE)
    both(a, 6, 10, stairs("smooth_quartz", "north") if a > 2 else BONE)
both(5, 6, 9, BONE)
both(5, 5, 9, stairs("smooth_quartz", "north", top=True))
both(5, 7, 9, BONE)
both(5, 8, 9, BONE)
both(2, 9, 9, BONE)                                                 # Brows that come down towards the nose
both(3, 9, 9, "smooth_quartz_slab[type=top]")
both(4, 9, 9, BONE)
both(4, 10, 10, None)
d.clear(C - 4, 10, 10, C - 4, 10, 10)
d.clear(C + 4, 10, 10, C + 4, 10, 10)
both(5, 9, 9, None)
for a in (1, 2, 3):
    both(a, 11, 9, stairs("smooth_quartz", "north") if a < 3 else None)
d.set(C, 11, 9, BONE)

# The mouth. Along the sides one sees through between the upper and the lower teeth
for z in range(8, 12):
    for y in (1, 2, 3):
        for a in (3, 4):
            d.clear(C - a, y, z, C - a, y, z)
            d.clear(C + a, y, z, C + a, y, z)
    both(3, 1, z, "polished_calcite_wall" if z % 2 else SMOOTH)
    both(3, 3, z, BONE if z % 2 else "polished_calcite_wall")
    both(4, 4, z, None)
for a in (3,):                                                      # Fangs
    for y in (1, 2, 3, 4):
        both(a, y, 12, BONE)
    both(a, 5, 12, BONE)
both(4, 1, 12, BONE)
both(4, 1, 13, BONE)
both(4, 2, 13, BONE)
both(4, 3, 13, "polished_calcite_wall")
for a in (0, 1, 2):                                                 # The upper front teeth
    both(a, 4, 12, BONE)
    both(a, 3, 12, "polished_calcite_wall" if a != 1 else BONE)
for z in range(5, 13):                                              # The tongue is long gone; this is where it lay
    d.box(C - 1, 0, z, C + 1, 0, z, "red_nether_bricks" if z % 2 else "paving_2")
d.box(C - 2, 0, 13, C + 2, 0, 14, "paving_2")

# The horns
for a1, y1, z1, a2, y2, z2 in ((5, 8, 3, 6, 9, 5), (6, 9, 4, 7, 10, 6), (7, 11, 5, 7, 12, 6), (7, 13, 6, 7, 13, 7), (6, 13, 7, 6, 13, 8)):
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                both(a, y, z, HORN)
for z in (4, 5, 6):                                                 # Gold bands. Somebody was proud of it
    both(6, 10, z, "gold_block")
    both(7, 10, z, "gold_block")
both(6, 14, 8, "polished_blackstone_wall")
for y, z in ((7, 4), (7, 5), (6, 4), (8, 5)):                         # The temples are hollow
    d.clear(C - 5, y, z, C - 5, y, z)
    d.clear(C + 5, y, z, C + 5, y, z)
    both(4, y, z, BLACK)
d.box(C, 1, 0, C, 2, 0, BONE)                                       # The first bone of the neck
both(1, 1, 0, BONE)
both(2, 1, 0, "polished_calcite_wall")

# A crack in the crown, where the blow fell
for x, y, z in ((7, 12, 6), (7, 12, 7), (8, 12, 5), (8, 11, 4), (8, 12, 4), (9, 11, 3), (7, 11, 6), (7, 10, 6), (8, 11, 5), (8, 10, 5), (7, 11, 7), (6, 11, 8), (6, 12, 7)):
    d.clear(x, y, z, x, y, z)

for x, y, z in ((9, 10, 10), (8, 11, 8), (8, 11, 9), (8, 10, 10)):
    d.set(x, y, z, BLACK if (x, y, z) != (8, 11, 9) else None)
d.clear(8, 11, 9, 8, 11, 9)
d.set(8, 11, 8, BLACK)

# The ground has come up round it, highest at the back
for high, reach in ((1, 2), (2, 1)):
    for x in range(1, 14):
        for z in range(1, 11 if high == 1 else 7):
            if d.get(x, high, z) is None and (high == 1 or d.get(x, high - 1, z) in ("soul_soil", "grass")) and not hollow(abs(x - C), high, z):
                near = min((abs(a) + abs(b) for a in range(-reach, reach + 1) for b in range(-reach, reach + 1) if d.get(x + a, high, z + b) == BONE), default=9)
                if near <= reach and abs(x - C) > 3 + (z > 7) * 2 and R.random() < (1.2 - 0.3 * near if high == 1 else 0.75):
                    d.set(x, high, z, "grass" if R.random() < 0.6 else "soul_soil")

# Inside: the shrine
d.box(5, 0, 2, 9, 0, 4, "polished_blackstone")
d.set(C, 1, 3, "chiseled_polished_blackstone")
d.set(C, 2, 3, "respawn_anchor[charges=4]")
for a in (1,):
    both(a, 1, 3, stairs("polished_blackstone", "north", top=True))
    both(a, 2, 3, "red_candle[candles=4,lit=true]")
d.set(4, 1, 4, "black_candle[candles=3,lit=true]")
d.loot(10, 1, 5, "treasure", "west")
d.set(4, 1, 6, "decorated_pot[facing=east]")
d.set(10, 1, 4, "red_candle[candles=2,lit=true]")

# A ledge behind the eyes, and a way up to it
d.box(4, 5, 6, 10, 5, 7, lambda x, y, z: "crimson_planks" if d.get(x, y, z) is None else None)
for y in range(1, 6):
    d.set(4, y, 5, "ladder[facing=east]")
    d.set(3, y, 5, BONE)
d.clear(4, 6, 5, 4, 7, 6)
d.set(8, 6, 6, "brown_candle[candles=1,lit=false]")

# Outside
for x, z, what in ((2, 11, "crimson_roots"), (12, 12, "crimson_roots"), (3, 1, "crimson_roots"), (12, 2, "crimson_fungus")):
    d.set(x, 0, z, "crimson_nylium")
    d.set(x, 1, z, what)
for x, z in ((0, 14), (14, 14), (0, 0), (14, 0)):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, "trim_wall")
    d.set(x, 3, z, "soul_lantern")
d.save()
