"""The inverted spire: a Gothic tower that grows down from the roof of the cavern, every arch and pinnacle upside down,
except for what its keepers need: floors, balconies, a ladder, a chair to sit in and look at the city below their feet.

  Layers 0 to 16    the needle, with a burning knop near its tip
  Layers 16 to 23   the open belfry
  Layers 23 to 33   the second stage, with a balcony round its foot
  Layers 33 to 44   the great stage: tall windows, a room, a balcony; four turrets hang around it on flying buttresses
  Layers 44 to 47   where it grows out of the rock
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, mirrored, slab, stairs, turned

d = Design("inverted_spire", "Inverted spire", type="ceiling", size=27, monument=True, world="nether")
rnd = d.random
C = 13                                                               # The middle, both ways
TOP = 47
GLOW, SOUL, PANE = "shroomlight", "soul_lantern", "red_stained_glass_pane"
CARDINAL = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def octagon(x, z):
    return max(abs(x), abs(z), (abs(x) + abs(z)) * 0.7071)


def ring(outer, y1, y2, block, inner=-1, cx=C, cz=C, only_new=False):
    """Everything between two octagons."""
    reach = math.ceil(outer) + 1
    for x in range(-reach, reach + 1):
        for z in range(-reach, reach + 1):
            if inner < octagon(x, z) <= outer and 0 <= cx + x < 27 and 0 <= cz + z < 27:
                for y in range(y1, y2 + 1):
                    if not (only_new and d.get(cx + x, y, cz + z)):
                        d.set(cx + x, y, cz + z, block)


def inward(x, z):
    """The side that looks towards the middle from here."""
    if abs(x) >= abs(z):
        return "west" if x > 0 else "east"
    return "north" if z > 0 else "south"


def put(x, y, z, block, turn=0):
    """Around the middle, after some quarter turns; stairs and the like turn along."""
    for _ in range(turn):
        x, z = -z, x
    d.set(C + x, y, C + z, turned(block, turn) if isinstance(block, str) else block)


def four(x, y, z, block):
    for turn in range(4):
        put(x, y, z, block, turn)


def eight(x, y, z, block):
    four(x, y, z, block)
    four(-x, y, z, mirrored(block, "x"))


def needle(cx, cz, y1, y2, r, block="roof", crockets=3, power=1.0):
    """A cone that hangs down from layer y2 to its tip on y1, with knobs along its edges."""
    stair = "roof" if block == "roof" else "trim"
    for y in range(y1, y2 + 1):
        t = ((y - y1) / (y2 - y1)) ** power
        here = 0.4 + (r - 0.4) * t
        ring(here, y, y, block, cx=cx, cz=cz)
    for y in range(y1 + 1, y2 + 1):                                  # Slopes under every ledge
        for x in range(cx - 7, cx + 8):
            for z in range(cz - 7, cz + 8):
                if d.get(x, y, z) == block and not d.get(x, y - 1, z):
                    for side, (dx, dz) in SIDES.items():
                        if (x - cx) * -dx + (z - cz) * -dz > 0 and d.get(x + dx, y - 1, z + dz) == block:
                            d.set(x, y, z, stairs(stair, side, True))
                            break
    if crockets:
        for y in range(y1 + 4, y2, crockets):
            here = 0.4 + (r - 0.4) * ((y - y1) / (y2 - y1)) ** power
            out = math.floor(here) + 1
            for dx, dz in CARDINAL:
                if not d.get(cx + dx * out, y, cz + dz * out):
                    d.set(cx + dx * out, y, cz + dz * out, stairs("trim", inward(dx, dz)))


# ================================================================================================ The rock it grows from

for x in range(27):
    for z in range(27):
        far = octagon(x - C, z - C) + rnd.random() * 1.2
        d.set(x, TOP, z, "foundation" if far < 12.6 else None)
        if far < 11.6:
            d.set(x, TOP - 1, z, "foundation")
ring(10.4, 45, 45, "trim")
ring(9.6, 44, 44, "trim")
for turn in range(4):
    for a in range(-4, 5):
        put(a, 44, 10, stairs("trim", "north", True), turn)
        put(a, 45, 11, slab("trim", True), turn)

# ================================================================================================ The great stage

A = 7.4                                                              # From the middle to its walls
ring(A, 33, 43, "wall", A - 1)
ring(A - 1, 43, 43, "wood")
ring(A, 33, 33, "floor")
CORNER = [(7, 3), (3, 7)]
for x, z in CORNER:                                                  # Piers on its eight corners
    for y in range(33, 44):
        eight(x, y, z, "accent")
    for y in range(31, 45):
        eight(x + (x > z), y, z + (z > x), "trim" if y in (33, 38, 43) else "accent")
for turn in range(4):
    # A window as high as the stage, its point below
    for a in range(-2, 3):
        low = 34 + abs(a)
        for y in range(low, 43):
            put(a, y, 7, PANE if abs(a) != 0 or y < 35 else "trim_wall", turn)
        put(a, 42, 7, "trim", turn)
        put(a, 38, 7, "trim", turn)
        put(a, low - 1, 8, "trim" if a == 0 else stairs("trim", "east" if a < 0 else "west"), turn)
        put(a, low - 1, 7, "trim", turn)
    for a, y in ((0, 34), (-1, 35), (1, 35), (-2, 36), (2, 36), (0, 39), (-1, 40), (1, 40), (0, 41)):       # The arch and the rose over it burn
        put(a, y, 7, GLOW, turn)
    put(0, 40, 7, "red_stained_glass", turn)
    # The gable over it, that is, under it
    for a in range(-3, 4):
        put(a, 32 + abs(a), 9, stairs("trim", "east" if a < 0 else "west", True) if a else "trim", turn)
    # Narrow windows on the diagonals
    for x, z in ((5, 5),):
        for y in range(35, 42):
            put(x, y, z, "red_stained_glass" if y not in (35, 38, 41) else GLOW, turn)
        put(x + 1, 42, z, stairs("trim", "west", True), turn)
        put(x + 1, 34, z, stairs("trim", "west"), turn)
        put(x, 34, z + 1, stairs("trim", "north"), turn)
        put(x, 42, z + 1, stairs("trim", "north", True), turn)

# Its balcony: a walk round the foot of the great stage
ring(9.4, 32, 32, "trim", -1)
ring(9.4, 32, 32, "paving", 7.6)
ring(10.3, 32, 32, slab("trim", True), 9.4)
ring(9.4, 33, 33, "trim_wall", 8.5)
for turn in range(4):
    for a in (-4, -1, 0, 1, 4):
        put(a, 33, 9, "trim", turn)
    put(0, 33, 7, None, turn)
for y in (33, 34):                                                   # Doors to it
    for x, z in ((0, 8), (0, -8)):
        d.blocks.pop((C + x, y, C + z), None)
for z, s in ((7, "north"), (-7, "south")):
    d.box(C, 33, C + z, C, 33, C + z, "trim")
    for y in (34, 35):
        d.blocks.pop((C, y, C + z), None)
    d.set(C, 33, C + z + (1 if z > 0 else -1), stairs("trim", s))

# ================================================================================================ The second stage

ring(8.2, 31, 31, "trim")
ring(7.2, 30, 30, "accent")
SB = 5.3
ring(SB, 23, 30, "wall", SB - 1)
ring(SB, 23, 23, "floor")
ring(6.4, 29, 29, stairs("trim", "north", True), SB)
for x in range(-7, 8):
    for z in range(-7, 8):
        if SB < octagon(x, z) <= 6.4:
            d.set(C + x, 29, C + z, stairs("trim", inward(x, z), True))
        if 7.2 < octagon(x, z) <= 8.2:
            d.set(C + x, 31, C + z, stairs("trim", inward(x, z), True))
for y in range(23, 31):
    eight(5, y, 2, "accent")
    eight(6, y, 2, "accent" if y not in (23, 26) else "trim")
for turn in range(4):
    for a in (-1, 0, 1):
        for y in range(24 + abs(a), 29):
            put(a, y, 5, PANE, turn)
        put(a, 23 + abs(a), 6, "trim" if a == 0 else stairs("trim", "east" if a < 0 else "west"), turn)
    put(0, 28, 5, "trim", turn)
    for a, y in ((0, 24), (-1, 25), (1, 25)):
        put(a, y, 5, GLOW, turn)
    for y in range(24, 29):
        put(4, y, 4, "red_stained_glass" if y != 26 else GLOW, turn)
# Its balcony
ring(7.4, 22, 22, "trim")
ring(7.4, 22, 22, "paving", 5.6)
ring(8.3, 22, 22, slab("trim", True), 7.4)
ring(7.4, 23, 23, "trim_wall", 6.5)
for turn in range(4):
    for a in (-3, 0, 3):
        put(a, 23, 7, "trim", turn)
    put(0, 23, 6, None, turn)
for y in (24, 25):
    d.blocks.pop((C + 5, y, C), None)
d.set(C + 6, 23, C, stairs("trim", "west"))

# Pinnacles hang from the corners of the great stage
for turn in range(4):
    for x, z in ((8, 3), (3, 8), (-3, 8), (8, -3)):
        for y in range(27, 31):
            put(x, y, z, "trim" if y > 28 else "trim_wall", turn)
        put(x, 26, z, "end_rod[facing=down]", turn)

# ================================================================================================ The belfry, open on all sides

ring(6.2, 21, 21, "trim")
ring(5.2, 20, 20, "accent")
for x in range(-7, 8):
    for z in range(-7, 8):
        if 5.2 < octagon(x, z) <= 6.2:
            d.set(C + x, 21, C + z, stairs("trim", inward(x, z), True))
        if 4.2 < octagon(x, z) <= 5.2:
            d.set(C + x, 20, C + z, stairs("trim", inward(x, z), True))
ring(4.2, 15, 15, "trim")
for y in range(16, 20):
    eight(4, y, 1, "trim" if y in (16, 19) else "trim_wall")
    four(3, y, 3, "accent")
for turn in range(4):                                                # Arches with the point below, as everywhere
    put(0, 16, 4, "trim_wall", turn)
    put(0, 19, 4, slab("trim", True), turn)
d.set(C, 19, C, "iron_chain[axis=y]")
d.set(C, 18, C, "bell[attachment=ceiling,facing=north]")
for x in range(C - 1, C + 2):                                        # And a fire under the bell, to keep it warm
    for z in range(C - 1, C + 2):
        d.set(x, 16, z, "magma_block")
for dx, dz in CARDINAL:
    d.set(C + dx, 19, C + dz, "iron_chain[axis=y]")
    d.set(C + dx, 18, C + dz, SOUL + "[hanging=true]")
for turn in range(4):                                                # Small spikes under the second balcony
    for x, z in ((7, 2), (7, -2), (5, 5)):
        put(x, 21, z, "trim", turn)
        put(x, 20, z, "trim_wall", turn)
        put(x, 19, z, "trim_wall", turn)
        put(x, 18, z, "end_rod[facing=down]", turn)

# ================================================================================================ The needle

needle(C, C, 1, 15, 4.2, "roof", 3, 1.15)
ring(1.5, 5, 6, GLOW)                                                # The knop, burning
for dx, dz in CARDINAL:
    d.set(C + dx * 2, 6, C + dz * 2, stairs("trim", inward(dx, dz)))
    d.set(C + dx * 2, 5, C + dz * 2, stairs("trim", inward(dx, dz), True))
ring(0.5, 1, 4, "trim")
for dx, dz in CARDINAL:
    d.set(C + dx, 4, C + dz, stairs("trim", inward(dx, dz), True))
    d.set(C + dx, 7, C + dz, "trim")
d.set(C, 1, C, "crying_obsidian")
d.set(C, 0, C, "end_rod[facing=down]")

# ================================================================================================ Four turrets around the great stage, and the arches that hold them

for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = C + 9 * sx, C + 9 * sz
        ring(2.2, 30, 46, "wall", cx=x, cz=z)
        for dx, dz in CARDINAL:
            for y in range(32, 44):
                d.set(x + 2 * dx, y, z + 2 * dz, "accent" if y % 6 == 0 else ("red_stained_glass" if y % 6 in (2, 3, 4) else "wall"))
                if y % 6 == 3:
                    d.set(x + dx, y, z + dz, GLOW)
        for y in (31, 38, 45):
            ring(3.2, y, y, "trim", 1.9, cx=x, cz=z)
            ring(3.2, y - 1, y - 1, slab("trim", True), 2.2, cx=x, cz=z, only_new=True) if y > 31 else None
        needle(x, z, 20, 30, 2.4, "roof", 3, 0.9)
        d.set(x, 20, z, SOUL + "[hanging=true]")
        # Flying buttresses: down from the turret into the second stage
        for i, (r, y1, y2) in enumerate(((7, 28, 31), (6, 26, 29), (5, 25, 27))):
            d.box(C + r * sx, y1, C + r * sz, C + r * sx, y2, C + r * sz, "trim")
            if r > 5:
                d.box(C + (r - 1) * sx, y1, C + r * sz, C + (r - 1) * sx, y1 + 1, C + r * sz, "trim")
for turn in range(4):                                                # A smaller one on each side between them
    x, z = 0, 11
    for y in range(40, 45):
        put(x, y, z, "trim", turn)
        for a, b in ((1, 11), (-1, 11), (0, 12)):
            put(a, y, b, "accent" if y > 41 else stairs("trim", {1: "west", -1: "east", 0: "north"}[a], True) if y == 41 else None, turn)
        put(0, y, 10, "trim", turn)
    for y in (38, 39):
        put(x, y, z, "trim_wall", turn)
    put(x, 37, z, SOUL + "[hanging=true]", turn)

for turn in range(4):                                                # Lamps under both balconies
    for a in (-3, 3):
        put(a, 31, 9, SOUL + "[hanging=true]", turn)
        put(a, 21, 7, SOUL + "[hanging=true]", turn)

# Chains, in case the masonry thinks better of it
for turn in range(4):
    for a in (-6, 6):
        for y in range(34, 46):
            put(a, y, 11, "iron_chain[axis=y]", turn)
        put(a, 33, 11, "gilded_blackstone", turn)

# ================================================================================================ Inside: whoever rings the bell has to live somewhere

for x in range(-6, 7):
    for z in range(-6, 7):
        if octagon(x, z) <= A - 1:
            for y in range(34, 43):
                d.blocks.pop((C + x, y, C + z), None)
        if octagon(x, z) <= SB - 1:
            for y in range(24, 30):
                d.blocks.pop((C + x, y, C + z), None)
for turn in range(4):
    for x, z in ((5, 5),):
        for y in range(35, 42):
            put(x, y, z, "red_stained_glass" if y not in (35, 38, 41) else GLOW, turn)
for y in range(16, 36):                                              # A ladder from the room to the bell
    if y > 19:
        d.set(C - 2, y, C, "ladder[facing=east]")
        d.set(C - 3, y, C, "accent" if y < 34 else None)
d.set(C - 3, 34, C, "wood_fence")
d.blocks.pop((C - 2, 35, C), None)
d.blocks.pop((C - 2, 34, C), None)
for y in range(17, 20):
    d.set(C - 2, y, C, "ladder[facing=east]")
    d.set(C - 3, y, C, "accent")
for z in (-1, 1):
    d.set(C - 2, 34, C + z, "wood_fence")
d.box(C + 4, 34, C - 4, C + 5, 34, C - 2, "polished_blackstone")     # To sleep on, to eat at, to keep things in
d.set(C + 5, 35, C - 4, "red_nether_brick_slab[type=bottom]")
d.set(C + 3, 34, C + 4, "wood_slab[type=top]")
d.set(C + 3, 35, C + 4, "red_candle[candles=2,lit=true]")
d.set(C + 2, 34, C + 4, stairs("wood", "west"))
d.loot(C - 4, 34, C - 4, "treasure", "south")
d.set(C - 4, 34, C + 4, "barrel[facing=up]")
d.set(C - 5, 34, C + 3, "brewing_stand")
d.loot(C + 2, 24, C - 3, "books", "south")
d.set(C + 2, 24, C + 3, "cauldron")
for y in range(38, 43):
    d.set(C, y, C, "iron_chain[axis=y]")
d.set(C, 37, C, GLOW)
for dx, dz in CARDINAL:
    d.set(C + dx, 37, C + dz, "trim_wall")
    d.set(C + dx, 36, C + dz, SOUL + "[hanging=true]")
d.set(C, 29, C, "iron_chain[axis=y]")
d.set(C, 28, C, SOUL + "[hanging=true]")
d.set(C + 8, 33, C + 2, stairs("wood", "west"))                      # A chair on the balcony
d.set(C + 8, 33, C - 1, "lightning_rod[facing=east]")

d.save()
