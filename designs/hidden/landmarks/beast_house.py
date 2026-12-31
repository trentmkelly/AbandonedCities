"""The house of an animal that has been gone from the world above for a long time. It was large, and somebody was very fond of it.

  Front    its door, between two tusks it shed itself; and its last steps, away over the mud
  Inside   the bed with the hollow it left, a trough as long as a boat, and on the wall what it looked like
  Loft     the keeper slept as high as its eye
  Below    where the good things were kept, so that it would not find them
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, ".."), os.path.join(HERE, "../../monuments")]
from kit import Design, SIDES, opposite, slab, stairs
from sculpt import carve, curve, union
from warm import *

S, C = 15, 7
d = Design("beast_house", "Warm stable", type="garden", size=S, world="hidden")
WARM, PLANK = "packed_mud", "mangrove_planks"
BACK, FRONT, TALL = 0, 10, 11                                       # The house lies between these rows
CELLS = [(x, z) for x in range(S) for z in range(S)]


def under(x, y, grow=0.):
    """True below the vault: steep walls that close in a wide arch."""
    dx = abs(x - C) / (6.7 + grow)
    return dx < 1 and y <= (TALL + grow) * (1 - dx ** 2.7) ** .75


# ---------------------------------------------------------------------------- Ground: mud where it walked, moss everywhere else
for x, z in CELLS:
    way = abs(x - C - max(0, z - 10) * .8) < 3.6 - max(0, z - 12) * .4
    d.set(x, 0, z, "packed_mud" if z < FRONT or way else "grass")

# ---------------------------------------------------------------------------- The vault, with ribs like something that breathes
for z in range(BACK, FRONT + 1):
    rib = z in (0, 2, 5, 8, 10)
    for x in range(S):
        for y in range(1, TALL + 2):
            if rib and under(x, y, .75) and not under(x, y, -.35):
                d.set(x, y, z, "trim")
            elif not rib and under(x, y) and not under(x, y, -.9):
                d.set(x, y, z, "wall" if y <= 4 else "roof")
    if not rib:                                                     # Steps between the ribs smooth the curve
        for x in range(S):
            for y in range(5, TALL + 2):
                if d.get(x, y, z) is None and not under(x, y) and d.get(x, y - 1, z) == "roof" and under(x + (1 if x < C else -1), y) and x != C:
                    d.set(x, y, z, stairs("roof", "east" if x < C else "west"))
for z in (3, 4, 6, 7):                                              # Light from above, and a row of small round windows
    d.set(C, TALL, z, "orange_stained_glass")
for z in (3, 4, 6, 7):
    for x in range(S):
        for y in (3, 4):
            if d.get(x, y, z) == "wall":
                d.set(x, y, z, "yellow_stained_glass" if y == 3 else "orange_stained_glass")
# Both ends
for z in (BACK, FRONT):
    for x in range(S):
        for y in range(1, TALL + 1):
            if under(x, y, -.35):
                d.set(x, y, z, "wall" if y < 8 else "accent")
for x in range(3, 12):                                               # The door: nobody ever closed it
    for y in range(1, 9):
        if horseshoe(x - C, y, 3, 8):
            d.clear(x, y, FRONT, x, y, FRONT)
        elif math.hypot(x - C, max(0, y - 5)) < 4.7:
            d.set(x, y, FRONT, "trim")
# Green against both sides
for z in range(1, 10):
    for x in (0, 14):
        if d.get(x, 1, z) is None:
            d.set(x, 0, z, "grass")
            d.set(x, 1, z, ("fern", "azalea", "flowering_azalea", "fern", "short_grass")[(z * 2 + x) % 5])

# ---------------------------------------------------------------------------- Two tusks
IVORY = "smooth_sandstone"
tusks = []
for s in (-1, 1):
    p = lambda x, y, z: (7.5 + s * x, y, z)
    tusks.append(curve([p(5.6, .5, 11.6), p(6.0, 3.0, 12.5), p(5.6, 6.0, 13.2), p(4.0, 8.4, 13.0), p(2.2, 9.6, 12.4)], [1.15, 1.05, .9, .72, .5], 6))
carve(d, [(union(*tusks), IVORY)], 1, 11, keep=True, bias=.45)
for x in range(S):                                                  # Bands of metal where they are set into the ground
    for z in range(11, S):
        if (d.get(x, 1, z) or "").startswith("smooth_sandstone"):
            d.set(x, 1, z, "roof")

# ---------------------------------------------------------------------------- Its steps: one in the house, and then away
def footprint(x, z):
    """Round, with three toes, pressed half a block into the ground."""
    for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
        d.set(x + dx, 0, z + dz, "mud_brick_slab[type=bottom]")
    for dx, dz in ((0, 2), (1, 2)):
        if 0 <= z + dz < S and (dx, dz) != (9, 9):
            d.set(x + dx, 0, z + dz, "mud")


footprint(5, 8)
footprint(8, 10)
footprint(9, 13)

# ---------------------------------------------------------------------------- Its bed
BX, BZ = 8.0, 4.0
for x, z in CELLS:
    if not 1 < z < 9 or not under(x, 1, -1):
        continue
    r = math.hypot((x - BX) / 1.15, z - BZ)
    if r < 1.7:
        d.set(x, 0, z, "moss_block")
        d.set(x, 1, z, "moss_carpet" if (x + z) % 2 else "leaf_litter[segment_amount=4]")
    elif r < 3.0 and x > 4:
        d.set(x, 1, z, "hay_block[axis=x]" if (x + z) % 3 else "hay_block[axis=z]")
        if r > 2.4 and z < 4:
            d.set(x, 2, z, "hay_block[axis=y]" if x % 2 else "brown_carpet")
        elif z >= 4:
            d.set(x, 1, z, "hay_block[axis=x]" if r > 2.6 and x > 9 else None)
            if not (r > 2.6 and x > 9):
                d.clear(x, 1, z, x, 1, z)
                d.set(x, 0, z, "moss_block")
# The trough
for z in range(1, 8):
    for x in (1, 2, 3):
        if under(x, 2, -.9):
            d.set(x, 1, z, "trim" if x == 3 or z in (1, 7) else "water")
            d.set(x, 0, z, "trim")
for z in range(1, 8):
    if d.get(1, 1, z) is None:
        d.set(1, 1, z, "trim")
d.set(3, 2, 2, "potted_fern")
d.set(3, 1, 8, "water_cauldron[level=3]")
d.set(2, 1, 9, "barrel[facing=up]")

# On the wall behind it somebody drew it, with a small one that walks under its trunk
PICTURE = ["...##....",
           "..####...",
           ".#######.",
           ".#o#####.",
           "########.",
           "#.##.##..",
           "#+##.##..",
           "..##.##.^"]
for x in range(1, 14):
    for y in range(1, TALL):
        if under(x, y, -.9):
            row, column = 10 - y, x - 2
            sign = PICTURE[row][column] if 0 <= row < len(PICTURE) and 0 <= column < 9 else "."
            d.set(x, y, 1, {"#": "brown_terracotta", "^": "brown_terracotta", "o": "white_terracotta", "+": "white_terracotta"}.get(sign, "yellow_terracotta" if y > 1 else "orange_terracotta"))

# ---------------------------------------------------------------------------- The keeper: a platform on the east side, as high as its eye
LOFT = 4
for z in range(2, 6):
    for x in range(10, 14):
        if under(x, LOFT, -.9):
            d.set(x, LOFT, z, PLANK)
d.box(10, 1, 5, 10, LOFT - 1, 5, "mangrove_log[axis=y]")
d.box(10, 1, 2, 10, LOFT - 1, 2, "mangrove_log[axis=y]")
d.flight(11, 1, 9, "north", 4, 1, "mangrove", None)
d.set(11, LOFT, 5, PLANK)
for z in (4, 5):
    d.set(10, LOFT + 1, z, "mangrove_fence")
d.set(12, LOFT + 1, 5, "mangrove_fence")
# The hammock hangs right over the bed
for x, block in ((7, stairs("mangrove", "west")), (8, "bamboo_mosaic_slab[type=bottom]"), (9, stairs("mangrove", "east"))):
    d.set(x, LOFT + 1, 3, block)
for x in (7, 9):
    d.box(x, LOFT + 2, 3, x, TALL - 1, 3, lambda x, y, z: "iron_chain[axis=y]" if d.get(x, y, z) is None else None)
d.set(13, LOFT + 1, 3, "mangrove_slab[type=top]") if under(13, LOFT + 1, -.9) else None
d.loot(12, LOFT + 1, 2, "home", "south")
d.set(11, LOFT + 1, 2, "barrel[facing=up]")
d.set(11, LOFT + 2, 2, CANDLES)
d.set(12, LOFT + 1, 3, "brown_wool")                                 # Something soft with two white candles for tusks
d.set(12, LOFT + 2, 3, "white_candle[candles=2,lit=false]")
d.set(10, LOFT + 1, 2, "orange_carpet")
# Its collar and its bell
d.box(C, 9, 6, C, TALL - 1, 6, "iron_chain[axis=y]")
d.set(C, 8, 6, "bell[attachment=ceiling,facing=south]")
d.set(3, 5, 9, "waxed_copper_bulb[lit=true]")
d.set(12, 4, 9, BULB)
d.set(4, 9, 4, BULB) if d.get(4, 9, 4) is None and d.get(4, 10, 4) else None
d.set(10, 9, 7, BULB) if d.get(10, 9, 7) is None and d.get(10, 10, 7) else None
d.loot(3, 1, 9, "workshop", "north")
d.set(2, 2, 9, "decorated_pot[facing=north]")
d.set(12, 1, 9, "waxed_copper_block")
d.set(12, 2, 9, "grindstone[face=floor,facing=north]")
d.life(5, 1, 6, "copper_golem")

# ---------------------------------------------------------------------------- Below: what it liked best, where it could not get at it
d.box(9, -5, 1, 14, -1, 8, lambda x, y, z: "mud_bricks" if (x + y * 2 + z) % 4 else WARM)
d.dig(10, -4, 2, 13, -2, 7)
for y in range(-4, 1):
    d.set(13, y, 2, "ladder[facing=west]")
    d.set(14, y, 2, "mud_bricks")
d.set(13, 1, 2, "mangrove_trapdoor[facing=west,half=bottom,open=false]")
d.set(13, 1, 3, "barrel[facing=up]")
d.set(11, 1, 2, "hay_block[axis=y]")
d.set(11, 2, 2, "hay_block[axis=x]")
for x, y, z, block in ((10, -4, 4, "melon"), (10, -4, 5, "melon"), (10, -3, 5, "pumpkin"), (10, -4, 7, "barrel[facing=up]"), (11, -4, 7, "barrel[facing=up]"), (11, -3, 7, "decorated_pot[facing=north]"), (13, -4, 5, "hay_block[axis=x]"),
                       (13, -4, 7, "composter[level=6]"), (10, -4, 2, "beehive[facing=south]"), (12, -2, 5, HANGING), (11, -4, 4, "orange_carpet")):
    d.set(x, y, z, block)
d.loot(12, -4, 7, "vault", "north")
d.loot(13, -4, 6, "pantry", "west")

# Small steps beside the large ones
for x, z in ((3, 11), (4, 13), (3, 14)):
    if d.get(x, 0, z) in ("packed_mud", "grass"):
        d.set(x, 0, z, "mud_brick_slab[type=bottom]")
for x in range(3, 12):
    for z in (1, 9):                                                # A garden on the roof, between the ribs
        top = max((y for y in range(TALL - 2, TALL + 2) if d.get(x, y, z) == "roof"), default=None)
        if top and d.get(x, top + 1, z) is None:
            d.set(x, top + 1, z, ("moss_carpet", "azalea", "moss_carpet", "flowering_azalea")[x % 4])
            if "azalea" in d.get(x, top + 1, z):
                d.set(x, top, z, "grass")
for x in (5, 6, 8, 9):
    vines(d, x, 7, FRONT, 2 if x in (5, 9) else 1) if d.get(x, 8, FRONT) else None
d.save()
