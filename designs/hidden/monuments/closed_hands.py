import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "..")]
from kit import Design, SIDES, opposite, slab, stairs

# Two hands as high as a house, laid against each other, and closed. Whatever they hold is still there: a little light gets out between the fingers
S = 11
C = 5
d = Design("closed_hands", "Closed hands", type="garden", size=S, monument=True, world="hidden")
BRONZE, DARK, GLOW = "waxed_exposed_cut_copper", "waxed_weathered_cut_copper", "ochre_froglight"

# How far the back of the hand stands away from the middle on each layer, and what the hand covers there from west to east
BACK = {1: 2, 2: 2, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4, 8: 4, 9: 4, 10: 4, 11: 4, 12: 4, 13: 4, 14: 4, 15: 3, 16: 3, 17: 3, 18: 2, 19: 2, 20: 1}
PALM = {1: (3, 7), 2: (3, 7), 3: (3, 7), 4: (3, 7), 5: (2, 8), 6: (1, 9), 7: (0, 9), 8: (0, 9), 9: (0, 9), 10: (0, 9)}
FINGERS = (((0, 1), 15), ((3, 4), 19), ((6, 7), 20), ((8, 9), 18))  # From the little one to the first, with the layer of the tip
THUMB = {6: (10, 10), 7: (10, 10), 8: (10, 10), 9: (10, 10), 10: (10, 10), 11: (10, 10)}


def reach(x, y):
    """How many blocks the hand stands out at this place, 0 for none."""
    if y in PALM and PALM[y][0] <= x <= PALM[y][1]:
        low, high = PALM[y]
        return BACK[y] - (x in (low, high) and y > 4)
    if y > 10:
        for (a, b), tip in FINGERS:
            if a <= x <= b and y <= tip:
                out = BACK[y] - (x in (0, 8, 9))
                return max(1, min(out, 1 + (tip - y)))              # The tips meet
    if y in THUMB and THUMB[y][0] <= x <= THUMB[y][1]:
        return 2 if y < 11 else 1
    return 0


for x in range(S):
    for y in range(1, 21):
        out = reach(x, y)
        gap = y > 10 and (x == 5 and y < 19 or x == 2 and y < 16)
        if out or gap:                                              # Between the two hands: light, one block deep inside
            edge = not all(reach(a, b) or b > 10 and (a == 5 and b < 19 or a == 2 and b < 16) for a, b in ((x - 1, y), (x + 1, y), (x, y + 1)))
            d.set(x, y, C, BRONZE if y < 6 or x == 9 and y < 11 else None if edge else GLOW if x != 2 else DARK)
        for side, facing in ((1, "north"), (-1, "south")):
            for n in range(1, out + 1):
                d.set(x, y, C + n * side, BRONZE)
            if x == 2 and 10 < y < 14:                         # Between these there is only shadow
                for n in range(1, 3):
                    d.set(x, y, C + n * side, DARK)
            below, above = reach(x, y - 1), reach(x, y + 1)
            if out and below == out + 1 and d.get(x, y, C + (out + 1) * side) is None:
                d.set(x, y, C + (out + 1) * side, stairs(BRONZE, facing))
            if out and above == out + 1 and y > 4:
                d.set(x, y, C + (out + 1) * side, stairs(BRONZE, facing, top=True))
# The thumbs, and the line between the two, look at whoever comes: drawn from the side, so turn it
drawn, d.blocks = d.blocks, {}
for (x, y, z), block in drawn.items():
    d.set(z, y, x, block.replace("facing=north", "facing=west").replace("facing=south", "facing=east"))
# Sleeves
for y, wide in ((1, 2), (2, 1), (3, 1)):
    for x in range(3 - wide, 8 + wide):
        for z in range(3 - wide, 8 + wide):
            corner = x in (3 - wide, 7 + wide) and z in (3 - wide, 7 + wide)
            if d.get(x, y, z) is None and not corner:
                d.set(x, y, z, "trim" if y != 2 else "roof")
for x in range(2, 9):
    for z in range(2, 9):
        if d.get(x, 4, z) is None and not (x in (2, 8) and z in (2, 8)):
            d.set(x, 4, z, slab("trim"))
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "paving" if r < 5.4 or z > C and abs(x - C) <= 1 else "grass")
        if r >= 5.4 and abs(x - C) > 1 and (x * 3 + z * 5) % 7 < 5:
            d.set(x, 1, z, ("fern", "short_grass", "azalea", "flowering_azalea")[(x + z * 3) % 4])
for x, z in ((3, 10), (7, 9)):                                       # Left here by somebody who still comes
    d.set(x, 1, z, "candle[candles=2,lit=true]" if x == 3 else "potted_torchflower")
d.save()
