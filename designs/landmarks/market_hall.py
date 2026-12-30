"""A market hall: one great vault of iron and glass between rows of little gabled houses, with the clock as the sun in its front.

  Middle   the nave with eight stalls, each under a giant sign for people who cannot read; a stair winds up through it
  Sides    shops below, a gallery above that runs all the way round; the transept brings in two more streets
  Behind   the cold cellars: meat and ice in the west, cheese and cider in the east
  Above    the catwalk under the ridge, the lookout, and the flying pig

Things to find: the room behind the cider barrels, the clock keeper's nook, the last trader, what a pig sees.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, ORDER, opposite, stairs, slab, log

d = Design("market_hall", "Market hall", entrance=22)

M = 21.5                                                             # The middle, both ways
SPRING, R = 10, 12                                                   # Where the great vault begins, and its radius
WHITE, GLASS, PANE, LAMP = "white_concrete", "glass", "glass_pane", "redstone_lamp"
BARS = "iron_bars"
GRATE = "waxed_oxidized_copper_grate"
WALLS = (3, 9, 15, 28, 34, 40)                                       # Cross walls of the side buildings


# ---------------------------------------------------------------- helpers

def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def chair(x, y, z, looks, material="wood"):
    d.set(x, y, z, stairs(material, opposite(looks)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def barrel(x, y, z, facing="up"):
    d.set(x, y, z, f"barrel[facing={facing}]")


def candle(x, y, z, colour="", n=1):
    d.set(x, y, z, f"{colour + '_' if colour else ''}candle[candles={n},lit=false]")


def both(x):
    """This column and its mirror image."""
    return (x, 43 - x)


def solid(x, y, z):
    return d.get(x, y, z) not in (None, "air")


def hang(x, y, z):
    """A chain from here up to whatever is above."""
    top = y
    while top < 30 and not solid(x, top, z):
        top += 1
    if top < 30:
        for each in range(y, top):
            d.set(x, each, z, "iron_chain[axis=y]")


# ---------------------------------------------------------------- ground

d.box(0, 0, 0, 43, 0, 43, "paving")
d.box(0, 0, 0, 43, 0, 2, "cobbles")
for x in range(3, 41):
    for z in range(3, 41):
        d.set(x, 0, z, "paving_2" if x in (18, 25) or z in (18, 25) or x < 10 or x > 33 else "paving")
for x in range(14, 30):                                              # A star in the floor, round the foot of the stair
    for z in range(14, 30):
        a, b = abs(x - M), abs(z - M)
        if a + b < 7.5 and not (a < 3 and b < 3) or a < 5 and b < 5:
            d.set(x, 0, z, "accent" if min(a, b) > 1.2 and a + b > 5 or a + b < 5 else "trim")

# ---------------------------------------------------------------- the vaults

RIBS = (3, 9, 15, 28, 34, 40)


def nave(x, y):
    return math.hypot(x - M, y - SPRING) if y >= SPRING else abs(x - M)


def transept(z, y):
    return math.hypot(z - M, y - 9) if y >= 9 else abs(z - M)


for z in range(3, 41):
    for x in range(8, 36):
        for y in range(SPRING, 25):
            r = nave(x, y)
            if 11.3 < r <= 12.4 and 10 <= x <= 33:
                high = math.degrees(math.atan2(y - SPRING, abs(x - M)))
                if z in RIBS or 36 < high < 42:
                    block = "trim"
                elif high < 36:
                    block = "roof"
                else:
                    block = GLASS if z not in (6, 12, 18, 25, 31, 37) else "roof"
                d.set(x, y, z, block)
            elif z in RIBS and 12.4 < r <= 13.3 and y > SPRING + 3:
                d.set(x, y, z, "trim")

for x in list(range(2, 14)) + list(range(30, 42)):                   # The transept runs into it from both sides
    for z in range(15, 29):
        for y in range(6, 17):
            t = transept(z, y)
            if y >= 9 and 5.3 < t <= 6.45 and (nave(x, y) > 11.3 or y < SPRING) and (x < 11 or x > 32):
                high = math.degrees(math.atan2(y - 9, abs(z - M)))
                d.set(x, y, z, "trim" if x in (2, 3, 8, 35, 40, 41) else "roof" if high < 35 else GLASS)
            elif t <= 5.3 and (10 <= x <= 13 or 30 <= x <= 33):
                d.clear(x, y, z, x, y, z)

# The raised ridge, through which the hall breathes
for z in range(3, 41):
    for x in range(18, 26):
        for y in (20, 21, 22):
            if d.get(x, y, z) is not None and abs(x - M) < 3 and y >= 21:
                d.clear(x, y, z, x, y, z)
    for x in (18, 25):
        d.set(x, 21, z, "trim")
        d.box(x, 22, z, x, 23, z, "trim" if z in RIBS or z in (6, 12, 18, 25, 31, 37) else PANE)
    rib = "trim" if z in RIBS else "roof" if z in (6, 12, 18, 25, 31, 37) else GLASS
    for x in both(17):
        d.set(x, 24, z, slab("roof"))
    for x in (18, 19, 24, 25):
        d.set(x, 24, z, rib)
    d.box(20, 25, z, 23, 25, z, rib)
for z in (3, 40):
    d.box(19, 21, z, 24, 24, z, lambda x, y, _: "trim" if x in (19, 24) or y == 24 or y == 21 else PANE)
    d.box(20, 25, z, 23, 25, z, "trim")

# ---------------------------------------------------------------- side buildings: rows of little gabled houses

d.box(3, 0, 3, 40, 0, 3, "foundation")
for x in both(3):
    d.box(x, 0, 3, x, 0, 40, "foundation")
    d.box(x, 1, 3, x, 11, 15, "wall")
    d.box(x, 1, 28, x, 11, 34, "wall")
    d.box(x, 1, 3, x, 1, 15, "foundation")
    d.box(x, 1, 28, x, 1, 34, "foundation")
for x1, x2 in ((3, 9), (34, 40)):
    d.box(x1, 1, 3, x2, 11, 3, "wall")
    d.box(x1, 1, 3, x2, 1, 3, "foundation")
    for z in (9, 15, 28):
        d.box(x1, 1, z, x2, 11, z, "wall")
        d.box(x1, 1, z, x2, 1, z, "foundation")
    d.box(max(x1, 4), 5, 4, min(x2, 39), 5, 14, "floor")
    d.box(max(x1, 4), 5, 29, min(x2, 39), 5, 33, "floor")


def house_roof(z1, z2, side):
    """A steep little gable towards the street."""
    x1, x2 = (2, 9) if side == "west" else (34, 41)
    d.gable_roof(x1, z1, x2, z2, 11, ridge="x", gable=None)
    for i in range(1, 4):
        for z in range(z1 + i, z2 - i + 1):
            for x in ((3, 9) if side == "west" else (34, 40)):
                d.set(x, 10 + i, z, "wall") if d.get(x, 10 + i, z) != "trim" else None
    x = 2 if side == "west" else 41
    for i in range(4):                                               # Bargeboards
        for z, s in ((z1 + i, "south"), (z2 - i, "north")):
            d.set(x, 11 + i, z, stairs("trim", s) if i < 3 else "trim")
    d.set(x, 15, (z1 + z2) // 2, "trim_wall")


for z1, z2 in ((3, 9), (9, 15), (28, 34)):
    for side in ("west", "east"):
        house_roof(z1, z2, side)

# Columns between the nave and its sides, two storeys of them
for x in both(10):
    for z in (3, 9, 15, 28, 34, 40):
        d.box(x, 1, z, x, 10, z, "accent")
        d.set(x, 1, z, "foundation")
        for y in (4, 9):
            for dz, s in ((1, "north"), (-1, "south")):
                if 3 < z + dz < 40 and not solid(x, y, z + dz) and not 15 <= z + dz <= 28:
                    d.set(x, y, z + dz, stairs("trim", s, top=True))
    for z in range(4, 40):
        if not 16 <= z <= 27:
            d.set(x, 5, z, "trim")
            if d.get(x, 6, z) is None:
                d.set(x, 6, z, "trim_wall")

# The gallery goes round: bridges over both ends and across the transept
for x1, x2 in ((8, 9), (34, 35)):
    d.box(x1, 5, 16, x2, 5, 27, "floor")
    for x in (x1 - 1 if x1 == 8 else x2 + 1, 10 if x1 == 8 else 33):
        d.box(x, 5, 16, x, 5, 27, "trim")
        d.box(x, 6, 16, x, 6, 27, "trim_wall")
    for z in (15, 28):
        d.clear(x1, 6, z, x2, 8, z)
for z1, z2, rail in ((37, 39, 36), (4, 6, 7)):
    d.box(11, 5, z1, 32, 5, z2, "floor")
    d.box(10, 5, z1, 10, 5, z2, "floor"); d.box(33, 5, z1, 33, 5, z2, "floor")
    d.box(11, 5, rail, 32, 5, rail, "trim")
    d.box(11, 6, rail, 32, 6, rail, "trim_wall")
    for x in both(10):
        d.clear(x, 6, z1, x, 8, z2)
    for x in (16, 27):
        d.box(x, 1, rail, x, 4, rail, "accent")
        d.set(x, 6, rail, "trim")
        for dx, s in ((-1, "east"), (1, "west")):
            d.set(x + dx, 4, rail, stairs("trim", s, top=True))
for x1, x2 in ((4, 9), (34, 39)):                                   # Ways through the cross walls upstairs
    d.clear(x1 + 3 if x1 == 4 else x1, 6, 9, x1 + 4 if x1 == 4 else x1 + 1, 8, 9)

# ---------------------------------------------------------------- the front: the arch, with the clock for a sun


def screen(z, out, rays):
    """The glass wall under the end of the vault. `rays` gives the lines drawn in it."""
    for x in range(11, 33):
        for y in range(6, 24):
            if nave(x, y) <= 11.3:
                d.set(x, y, z, "trim" if rays(x, y) else PANE)
    for x in range(8, 36):                                           # The arch stands forward of it, and has a keystone
        for y in range(SPRING, 26):
            r = nave(x, y)
            if 11.3 < r <= 13.3:
                d.set(x, y, z + out, "trim" if r <= 12.4 else "accent")
                if r > 12.4:
                    d.set(x, y, z, "accent")
    d.box(20, 22, z + out, 23, 24, z + out, "trim")
    d.box(20, 25, z, 23, 25, z + out, "trim")


CLOCK = 13.5


def sun(x, y):
    dx, dy = abs(x - M), y - CLOCK
    if y <= 9:
        return y == 9 or x in (12, 16, 27, 31)
    return dx < 1 or abs(dy) < 1 or dx == abs(dy)


screen(40, 1, sun)
for x in range(15, 29):                                              # The clock: it stopped at four
    for y in range(7, 21):
        far = math.hypot(x - M, y - CLOCK)
        if far <= 5.6:
            d.set(x, y, 40, "accent" if far > 4.6 else WHITE)
            d.set(x, y, 41, "trim" if far > 4.6 else None)
for x, y in ((21, 9), (22, 9), (17, 13), (17, 14), (26, 13), (26, 14)):
    d.set(x, y, 40, "gray_concrete")
d.box(21, 13, 40, 22, 17, 40, "black_concrete")
for x, y in ((23, 13), (23, 12), (24, 12), (24, 11), (25, 11)):
    d.set(x, y, 40, "black_concrete")

# Below it: doors, and shop windows on both sides
d.box(10, 1, 40, 33, 5, 40, "wall")
d.box(10, 1, 40, 33, 1, 40, "foundation")
d.box(10, 5, 40, 33, 5, 40, "trim")
for x1, x2 in ((12, 15), (28, 31)):
    d.box(x1, 2, 40, x2, 4, 40, PANE)
    d.box(x1, 1, 41, x2, 1, 41, slab("trim", top=True))
for x in (11, 17, 26, 32):
    d.box(x, 1, 41, x, 5, 41, "accent")
    d.set(x, 1, 41, "foundation")
    d.set(x, 6, 41, stairs("trim", "north"))
d.box(18, 1, 40, 25, 4, 40, "trim")
d.box(19, 1, 40, 24, 4, 40, "air")
d.box(19, 4, 40, 24, 4, 40, PANE)
for x, hinge in ((19, "left"), (20, "right"), (21, "left"), (22, "right"), (23, "left"), (24, "right")):
    d.door(x, 1, 40, "north", hinge=hinge, open=x in (21, 22))
    d.set(x, 3, 40, PANE)
# A canopy to stand under, and a balcony to shout from
d.box(17, 5, 41, 26, 5, 42, "trim")
d.box(18, 5, 41, 25, 5, 41, "wood")
for x in range(17, 27):
    d.set(x, 6, 42, "trim_wall")
    d.set(x, 5, 43, stairs("trim", "north"))
    d.clear(x, 4, 43, x, 4, 43)
for x in (17, 26):
    d.set(x, 6, 41, "trim_wall")
    d.box(x, 1, 42, x, 4, 42, "trim_wall")
    d.set(x, 1, 42, "trim")
    d.set(x, 4, 42, "trim")
d.box(21, 6, 40, 22, 7, 40, "air")
d.door(21, 6, 40, "north", hinge="left"); d.door(22, 6, 40, "north", hinge="right")
d.box(21, 8, 40, 22, 8, 40, PANE)

# The back: a plainer screen over the loading doors
screen(3, -1, lambda x, y: x in (13, 17, 20, 23, 26, 30) or y in (9, 14))
d.box(10, 1, 3, 33, 5, 3, "wall")
d.box(10, 1, 3, 33, 1, 3, "foundation")
d.box(10, 5, 3, 33, 5, 3, "trim")
for x in (13, 21, 29):
    d.box(x, 1, 3, x + 1 if x == 21 else x + 1, 3, 3, "air")
    d.box(x - 1, 4, 3, x + 2, 4, 3, "trim")
    d.door(x, 1, 3, "south", hinge="right", open=x == 21); d.door(x + 1, 1, 3, "south", hinge="left")
    d.set(x, 3, 3, PANE); d.set(x + 1, 3, 3, PANE)
for x in (11, 17, 18, 25, 26, 32):
    d.box(x, 1, 2, x, 5, 2, "accent")
    d.set(x, 1, 2, "foundation")
    d.set(x, 6, 2, stairs("trim", "south"))
d.box(11, 5, 1, 32, 5, 2, lambda x, y, z: d.get(x, y, z) or slab("roof", top=True))
d.box(11, 5, 0, 32, 5, 0, slab("roof"))
for x in range(12, 32):
    if d.get(x, 6, 2) is None:
        d.set(x, 6, 2, "trim_wall")

# ---------------------------------------------------------------- two towers beside the arch

for x1, side in ((3, "west"), (34, "east")):
    x2, cx = x1 + 6, x1 + 3
    d.box(x1, 0, 34, x2, 0, 40, "foundation")
    d.walls(x1, 1, 34, x2, 18, 40, "wall")
    d.walls(x1, 1, 34, x2, 1, 40, "foundation")
    d.clear(x1 + 1, 1, 35, x2 - 1, 18, 39)
    d.box(x1 + 1, 0, 35, x2 - 1, 0, 39, "paving_2")
    for y in (5, 10):
        d.box(x1 + 1, y, 35, x2 - 1, y, 39, "floor")
    for x in (x1, x2):
        for z in (34, 40):
            d.box(x, 2, z, x, 18, z, "accent")
    # Windows: a shop below, a pair above, a loggia on top
    outer = x1 if side == "west" else x2
    d.box(cx - 1, 2, 40, cx + 1, 3, 40, PANE)
    d.box(cx - 1, 7, 40, cx + 1, 8, 40, PANE); d.set(cx, 7, 40, "trim"); d.set(cx, 8, 40, "trim"); d.box(cx - 1, 9, 40, cx + 1, 9, 40, "trim")
    d.box(outer, 7, 36, outer, 8, 38, PANE); d.set(outer, 7, 37, "trim"); d.set(outer, 8, 37, "trim"); d.box(outer, 9, 36, outer, 9, 38, "trim")
    d.box(outer, 2, 36, outer, 3, 38, PANE)
    for a in range(-1, 2):
        d.set(cx + a, 6, 41, slab("trim", top=True))
        d.set(outer + (-1 if side == "west" else 1), 6, 37 + a, slab("trim", top=True))
    d.set(cx, 12, 40, PANE); d.set(cx, 13, 40, PANE); d.set(cx, 14, 40, "trim"); d.set(cx, 11, 41, slab("trim", top=True))
    d.set(outer, 12, 37, PANE); d.set(outer, 13, 37, PANE); d.set(outer, 14, 37, "trim")
    for y in (10, 15):                                               # String courses and the cornice
        for x in range(x1 - 1, x2 + 2):
            for z in range(33, 42):
                if (x in (x1 - 1, x2 + 1) or z in (33, 41)) and d.get(x, y, z) is None and (y == 15 or z > 34 and x in (x1 - 1, x2 + 1) or z == 41) and nave(x, y) > 13.4:
                    s = "south" if z == 33 else "north" if z == 41 else "east" if x == x1 - 1 else "west"
                    d.set(x, y, z, stairs("trim", s, top=True) if y == 15 else slab("trim"))
    for a in (cx - 1, cx + 1):                                       # Openings under the roof
        for z in (34, 40):
            d.box(a, 16, z, a, 17, z, "air")
        for x in (x1, x2):
            d.box(x, 16, 37 + a - cx, x, 17, 37 + a - cx, "air")
    peak = d.hip_roof(x1 - 1, 33, x2 + 1, 41, 19)
    d.box(cx, peak, 37, cx, peak, 37, "roof")
    d.box(cx, peak + 1, 37, cx, peak + 2, 37, "trim_wall")
    d.box(cx, peak + 3, 37, cx, peak + 3, 37, "lightning_rod[facing=up]")
for at in [at for at, block in d.blocks.items() if block == "air" and at[1] > 0]:
    del d.blocks[at]

# ---------------------------------------------------------------- the transept's fronts, on both side streets

for x, side in ((3, "west"), (40, "east")):
    out = -1 if side == "west" else 1
    for z in range(16, 28):
        for y in range(1, 16):
            if transept(z, y) <= 5.6:
                a = abs(z - M)
                ray = math.degrees(math.atan2(y - 9, z - M)) % 36
                mull = y in (5, 9) or a > 5 or (y < 9 and a in (2.5,)) or y > 9 and min(ray, 36 - ray) < 25 / max(1, math.hypot(z - M, y - 9))
                d.set(x, y, z, "trim" if mull else PANE)
    d.box(x, 1, 16, x, 1, 27, "foundation")
    d.clear(x, 1, 20, x, 4, 23)
    d.clear(x, 1, 20, x, 3, 23)
    d.box(x, 4, 20, x, 4, 23, PANE)
    for z in (20, 22):
        d.door(x, 1, z, "east" if side == "west" else "west", hinge="left" if side == "west" else "right", open=z == 20)
        d.door(x, 1, z + 1, "east" if side == "west" else "west", hinge="right" if side == "west" else "left")
        d.set(x, 3, z, PANE); d.set(x, 3, z + 1, PANE)
    for z in (19, 24):
        d.box(x, 1, z, x, 5, z, "accent")
        d.box(x + out, 1, z, x + out, 5, z, "accent"); d.set(x + out, 1, z, "foundation")
    for z in range(15, 29):                                          # The arch
        for y in range(9, 18):
            if 5.3 < transept(z, y) <= 7.4 and 15 <= z <= 28:
                d.set(x + out, y, z, "trim" if transept(z, y) <= 6.45 else "accent")
    d.box(x + out, 15, 21, x + out, 17, 22, "trim")
    d.box(x + out, 5, 18, x + out * 2, 5, 25, "trim")
    for z in range(18, 26):
        d.set(x + out * 3, 5, z, stairs("trim", "east" if side == "west" else "west"))
        d.set(x + out * 2, 6, z, slab("trim"))

# ---------------------------------------------------------------- the houses' faces to the side streets

STRIPES = {("west", 6): "red", ("west", 12): "yellow", ("west", 31): "lime", ("east", 6): "cyan", ("east", 12): "orange", ("east", 31): "magenta"}


def awning(side, plane, a1, a2, colour, posts=True):
    """A striped awning, two blocks deep, over a stall against the wall."""
    dx, dz = SIDES[side]
    for i, a in enumerate(range(a1, a2 + 1)):
        cloth = (colour if i % 2 == 0 else "white") + "_wool"
        for out, y in ((1, 4), (2, 3)):
            d.set(plane + dx * out if dx else a, y, a if dx else plane + dz * out, cloth)
    if posts:
        for a in (a1, a2):
            d.box(plane + dx * 2 if dx else a, 1, a if dx else plane + dz * 2, plane + dx * 2 if dx else a, 2, a if dx else plane + dz * 2, "wood_fence")


for (side, z), colour in STRIPES.items():
    x, out = (3, -1) if side == "west" else (40, 1)
    for a in (-3, 3):                                                # Piers between the houses
        d.box(x + out, 1, z + a, x + out, 10, z + a, "accent")
        d.set(x + out, 1, z + a, "foundation")
    for a in range(-1, 2):                                           # A window with a balcony for one
        d.box(x, 7, z + a, x, 9, z + a, PANE)
        d.set(x, 12, z + a, "trim") if a else d.set(x, 12, z, PANE)
        d.set(x + out, 6, z + a, "trim")
        d.set(x + out, 7, z + a, "wood_fence")
    d.set(x, 9, z - 1, stairs("trim", "north", top=True)); d.set(x, 9, z + 1, stairs("trim", "south", top=True))
    d.set(x, 13, z, "trim")
    for a in (-2, 2):
        d.set(x + out, 6, z + a, slab("trim", top=True)); d.set(x + out, 5, z + a, stairs("trim", "east" if out < 0 else "west", top=True))
    if z < 20:                                                       # Cellars: only gratings for the air
        for a in (-1, 1):
            d.set(x, 3, z + a, BARS)
    else:
        d.box(x, 2, z - 1, x, 3, z + 1, PANE)
    awning(side, x, z - 2, z + 2, colour)
# What stands under them
for x, y, z, thing in ((2, 1, 4, "barrel[facing=up]"), (2, 1, 5, "barrel[facing=up]"), (2, 2, 4, "red_carpet"), (2, 2, 5, "orange_carpet"), (2, 1, 7, "composter[level=8]"),
                       (2, 1, 10, "hay_block[axis=y]"), (2, 1, 11, "pumpkin"), (2, 1, 13, "melon"), (2, 2, 11, "pumpkin"), (2, 1, 14, "barrel[facing=west]"),
                       (2, 1, 29, "barrel[facing=up]"), (2, 1, 30, "barrel[facing=up]"), (2, 2, 29, "potted_red_tulip"), (2, 2, 30, "potted_oxeye_daisy"), (2, 1, 32, "flowering_azalea"), (2, 1, 33, "azalea"),
                       (41, 1, 4, "decorated_pot[cracked=false,facing=east]"), (41, 1, 5, "decorated_pot[cracked=false,facing=east]"), (41, 1, 7, "barrel[facing=up]"), (41, 2, 7, "flower_pot"),
                       (41, 1, 10, "barrel[facing=up]"), (41, 2, 10, "yellow_carpet"), (41, 1, 11, "barrel[facing=up]"), (41, 2, 11, "white_carpet"), (41, 1, 14, "cauldron"),
                       (41, 1, 29, "purple_wool"), (41, 1, 30, "magenta_wool"), (41, 2, 29, "white_carpet"), (41, 1, 33, "loom[facing=east]")):
    d.set(x, y, z, thing)

# ================================================================ inside
# ---------------------------------------------------------------- the stair that winds up through the hall

RING = [(20, 20), (21, 20), (22, 20), (23, 20), (23, 21), (23, 22), (23, 23), (22, 23), (21, 23), (20, 23), (20, 22), (20, 21)]
WAY = ["east"] * 3 + ["south"] * 3 + ["west"] * 3 + ["north"] * 3
CATWALK, LOOKOUT = 20, 28

for x in range(19, 25):                                              # The turret that takes it through the roof
    for z in range(19, 25):
        d.clear(x, 21, z, x, 27, z)
        if x in (19, 24) or z in (19, 24):
            corner = x in (19, 24) and z in (19, 24)
            d.box(x, 24, z, x, 27, z, "accent" if corner else PANE)
            d.set(x, 24, z, "trim")
for x in range(18, 26):
    for z in range(18, 26):
        edge = x in (18, 25) or z in (18, 25)
        if edge:
            s = "south" if z == 18 else "north" if z == 25 else "east" if x == 18 else "west"
            d.set(x, 27, z, "trim")
            d.set(x, 26, z, stairs("trim", s, top=True))
        d.set(x, LOOKOUT, z, "trim" if edge else "floor")
        if edge:
            corner = x in (18, 25) and z in (18, 25)
            d.set(x, LOOKOUT + 1, z, "trim_wall")
            d.set(x, LOOKOUT + 4, z, "trim")
            if corner:
                d.box(x, LOOKOUT + 1, z, x, LOOKOUT + 4, z, "accent")
            elif (x in (19, 24)) or (z in (19, 24)):
                s = ("west" if x == 19 else "east") if z in (18, 25) else "north" if z == 19 else "south"
                d.set(x, LOOKOUT + 4, z, stairs("trim", s, top=True))
            d.set(x, LOOKOUT + 5, z, "trim")
for i, (y, reach, full) in enumerate(((33, 5, False), (34, 4, False), (35, 3, True), (36, 3, False), (37, 2, True), (38, 2, False), (39, 1, True))):
    a, b = 22 - reach, 21 + reach
    for x in range(a, b + 1):
        for z in range(a, b + 1):
            if x in (a, b) or z in (a, b):
                s = "south" if z == a else "north" if z == b else "east" if x == a else "west"
                d.set(x, y, z, "roof" if full else stairs("roof", s))
d.box(21, 40, 21, 22, 40, 22, "trim")
d.box(21, 1, 21, 22, 32, 22, "accent")                                 # The newel
for y in range(4, 28, 6):
    d.box(21, y, 21, 22, y, 22, LAMP)
for k in range(28):
    i = (7 + k) % 12
    (x, z), y = RING[i], 1 + k
    d.clear(x, y + 1, z, x, y + 3, z)
    d.set(x, y, z, stairs("trim", WAY[i]))
    if k:
        d.set(x, y - 1, z, stairs("trim", opposite(WAY[i]), top=True))
    if 1 <= k and not CATWALK - 2 <= y <= CATWALK + 2 and y < 26:
        for dx, dz in SIDES.values():
            if x + dx in (19, 24) or z + dz in (19, 24):
                if d.get(x + dx, y + 1, z + dz) is None:
                    d.set(x + dx, y + 1, z + dz, BARS)
                if d.get(x + dx, y, z + dz) is None:
                    d.set(x + dx, y, z + dz, BARS)
d.set(21, LOOKOUT + 1, 24, BARS); d.set(20, LOOKOUT + 1, 24, BARS); d.set(19, LOOKOUT + 1, 23, BARS)
d.set(24, LOOKOUT + 1, 20, "wood_stairs[facing=east,half=bottom]")

# The catwalk under the ridge
for z in range(4, 40):
    if not 19 <= z <= 24:
        d.box(21, CATWALK, z, 22, CATWALK, z, GRATE)
        for x in (20, 23):
            d.set(x, CATWALK + 1, z, BARS)
            if z % 6 == 3:
                d.set(x, CATWALK, z, "trim")
                hang(x, CATWALK + 2, z)
for x in range(19, 25):
    for z in range(19, 25):
        if x in (19, 24) or z in (19, 24):
            d.set(x, CATWALK, z, GRATE)
            d.clear(x, CATWALK + 1, z, x, CATWALK + 2, z)
for x in (19, 24):
    for z in (18, 25):
        d.set(x, CATWALK + 1, z, BARS)
        d.set(x, CATWALK, z, "trim")
chair(21, 21, 4, "south"); d.set(22, 21, 4, "barrel[facing=up]"); candle(22, 22, 4, "", 2)

# The flying pig
PINK = "pink_concrete"
d.set(21, 41, 21, "trim_wall"); d.set(22, 41, 21, "trim_wall"); d.set(21, 41, 22, "trim_wall"); d.set(22, 41, 22, "trim_wall")
d.box(19, 43, 21, 23, 44, 22, PINK)
d.box(20, 45, 21, 22, 45, 22, "pink_concrete")
for x in (19, 23):
    for z in (21, 22):
        d.set(x, 42, z, PINK)
d.box(21, 42, 21, 22, 42, 22, PINK)
d.box(24, 44, 21, 25, 45, 22, PINK)                                  # Head to the east
d.box(26, 44, 21, 26, 44, 22, "pink_terracotta")
for z, s in ((20, "north"), (23, "south")):
    d.set(25, 45, z, f"polished_blackstone_button[face=wall,facing={s}]")
d.set(24, 46, 21, "cherry_slab[type=bottom]"); d.set(24, 46, 22, "cherry_slab[type=bottom]")
d.set(18, 45, 21, PINK); d.set(18, 44, 21, "cherry_fence")
for out, lift in ((1, 0), (2, 1), (3, 2)):                           # Wings up
    for z in (21 - out, 22 + out):
        for x in range(20, 23 - out // 2):
            d.set(x, 45 + lift, z, "smooth_quartz" if out < 3 else "smooth_quartz_slab[type=bottom]")

# ---------------------------------------------------------------- the stalls, and the signs over them


def stall(x, z, colours, avenue, shape="tent", w=6, n=4):
    """Posts and a striped roof over w x n blocks from x, z, with a counter towards the avenue ('east' or 'west')."""
    x2, z2 = x + w - 1, z + n - 1
    for a in (x, x2):
        for b in (z, z2):
            d.box(a, 1, b, a, 3, b, "wood_fence")
    if shape == "tent":
        for a in range(x, x2 + 1):
            for b in range(z, z2 + 1):
                rise = min(b - z, z2 - b)
                d.set(a, 4 + rise, b, colours[(a - x) % len(colours)] + "_wool")
    elif shape == "flat":
        for a in range(x, x2 + 1):
            for b in range(z, z2 + 1):
                if a in (x, x2) or b in (z, z2):
                    d.set(a, 4, b, colours[(a + b) % len(colours)] + "_wool")
                else:
                    d.set(a, 4, b, "white_wool")
    elif shape == "hut":
        for i in range(n // 2):
            for a in range(x, x2 + 1):
                d.set(a, 4 + i, z + i, stairs("wood", "south")); d.set(a, 4 + i, z2 - i, stairs("wood", "north"))
                if a in (x, x2):
                    for b in range(z + i + 1, z2 - i):
                        d.set(a, 4 + i, b, "wood")
    front = x2 if avenue == "east" else x
    for b in range(z + 1, z2):
        d.set(front, 1, b, slab("wood", top=True))
    for a in range(x + 1, x2):
        for b in (z, z2):
            if a != (x + 1 if avenue == "east" else x2 - 1):
                d.set(a, 1, b, slab("wood", top=True))


def goods(cells, y, options):
    for i, (x, z) in enumerate(cells):
        thing = options[(i * 3 + x + z) % len(options)]
        if thing:
            d.set(x, y, z, thing)


def ball(cx, cy, cz, rx, ry, rz, block):
    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1:
                    d.set(x, y, z, block)


def sprite(x, y, z, rows, ink, thick=2):
    """A picture hung across the hall, seen from both ends. Rows go from the top down."""
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            if c in ink:
                for t in range(thick):
                    d.set(x + j, y - i, z + t, ink[c])


CROPS = ["orange_carpet", "red_carpet", None, "lime_carpet", "yellow_carpet", "green_carpet"]
# Greengrocer, south-west by the door: a carrot
stall(12, 32, ("green", "white"), "east")
for x, z, b in ((17, 33, "melon"), (17, 34, "pumpkin"), (14, 32, "barrel[facing=up]"), (15, 32, "barrel[facing=up]"), (16, 32, "composter[level=8]"), (14, 35, "barrel[facing=up]"), (15, 35, "hay_block[axis=y]"), (16, 35, "barrel[facing=up]")):
    d.set(x, 1, z, b)
goods([(14, 32), (15, 32), (14, 35), (16, 35)], 2, ["orange_carpet", "red_carpet", "lime_carpet"])
d.set(18, 1, 33, "barrel[facing=up]"); d.set(18, 2, 33, "orange_carpet"); d.set(18, 1, 34, "pumpkin")
for i, r in enumerate((0.6, 1.1, 1.5, 1.8, 1.9, 1.7)):               # Hangs point down
    ball(15, 8 + i, 33.5, r, 0.6, r, "orange_concrete" if i % 3 else "orange_terracotta")
for x, z in ((14, 33), (16, 34), (15, 33), (15, 34), (14, 34), (16, 33)):
    d.box(x, 14, z, x, 15 if (x + z) % 2 else 16, z, "green_concrete" if x == 15 else "lime_concrete")
hang(15, 16, 33) if d.get(15, 16, 33) is None else hang(15, 17, 33)

# Baker, south-east: a pretzel
stall(26, 32, ("yellow", "white"), "west", "flat")
goods([(26, 33), (26, 34), (28, 32), (29, 32), (28, 35), (29, 35)], 2, ["cake[bites=0]", "cake[bites=4]", "white_carpet"])
d.set(30, 1, 33, "furnace[facing=west,lit=false]"); d.set(30, 1, 34, "smoker[facing=west,lit=false]"); d.set(30, 2, 33, "decorated_pot[cracked=false,facing=west]")
sprite(23, 13, 33, ("..###.###..", ".##.###.##.", ".#...#...#.", ".#..#.#..#.", ".##.#.#.##.", "..#######..", "..#.....#..", "..##...##.."), {"#": "brown_terracotta"})
for x, y in ((25, 13), (30, 13), (24, 11), (32, 11), (28, 8), (26, 8), (30, 8), (28, 12)):
    if d.get(x, y, 34) == "brown_terracotta":
        for z, s in ((35, "south"), (32, "north")):
            d.set(x, y, z, f"birch_button[face=wall,facing={s}]")
hang(26, 14, 33); hang(30, 14, 33)

# Cheese, the other south-west stall: a wedge big enough to live in
stall(12, 27, ("orange", "white"), "east", "hut")
goods([(17, 28), (17, 29), (14, 27), (15, 27), (15, 30), (16, 30)], 2, ["yellow_terracotta", "yellow_carpet", "honeycomb_block", None, "yellow_concrete"])
d.set(13, 1, 28, "barrel[facing=up]"); d.set(13, 2, 28, "stonecutter[facing=south]")
for y in range(8, 12):
    for x in range(12, 18):
        for z in range(27, 31):
            depth = (x - 12) * 0.62
            if abs(z - 28.5) <= 0.4 + depth / 1.6:
                hole = (x * 5 + y * 7 + z * 3) % 9 == 0 or (x, y) in ((15, 10), (17, 9))
                d.set(x, y, z, "yellow_terracotta" if hole else "yellow_concrete")
hang(13, 12, 28); hang(16, 12, 29)

# Flowers, south-east: a daisy with a face
stall(26, 27, ("pink", "white"), "west")
FLOWERS = ["potted_red_tulip", "potted_oxeye_daisy", "potted_cornflower", "potted_pink_tulip", "potted_dandelion", "potted_allium", "potted_azure_bluet"]
goods([(26, 28), (26, 29), (28, 27), (29, 27), (27, 27), (28, 30), (29, 30), (27, 30)], 2, FLOWERS)
for x, z, b in ((25, 27, "flowering_azalea"), (25, 30, "azalea"), (30, 28, "water_cauldron[level=3]"), (30, 29, "barrel[facing=up]")):
    d.set(x, 1, z, b)
sprite(23, 15, 28, ("...##.##...", "...#####...", ".####ooo##.", ".###ooooo##", "...#ooooo..", ".###ooooo##", ".####ooo##.", "...#####...", "...##.##..."), {"#": WHITE, "o": "yellow_concrete"})
hang(27, 16, 28)

# Butcher, north-west: a ham
stall(12, 13, ("red", "white"), "east", "flat")
goods([(17, 14), (17, 15), (14, 13), (15, 13), (15, 16)], 2, ["red_carpet", "pink_carpet", "stonecutter[facing=east]", None])
for x in (14, 15, 16):
    d.set(x, 3, 14, "iron_chain[axis=y]"); d.set(x, 2, 14, "red_terracotta" if x % 2 else "pink_terracotta")
d.set(13, 1, 15, "smooth_quartz")
ball(14.5, 11, 14.5, 3.2, 2.2, 1.6, "red_terracotta")
ball(13.6, 10.6, 14.5, 2.0, 1.4, 1.7, "pink_terracotta")
d.box(18, 11, 14, 19, 11, 15, "bone_block[axis=x]"); d.box(20, 12, 14, 20, 12, 15, "bone_block[axis=y]"); d.box(20, 10, 14, 20, 10, 15, "bone_block[axis=y]")
hang(14, 14, 14)

# Pots and kettles, north-east: a teapot
stall(26, 13, ("light_blue", "white"), "west", "hut")
goods([(26, 14), (26, 15), (28, 13), (29, 13), (28, 16), (29, 16)], 2, ["decorated_pot[cracked=false,facing=west]", "flower_pot", "cauldron", None])
d.set(30, 1, 14, "decorated_pot[cracked=false,facing=west]"); d.set(30, 1, 15, "barrel[facing=up]"); d.set(30, 2, 15, "brewing_stand")
ball(28.5, 11, 14.5, 2.7, 2.3, 2.2, "light_blue_concrete")
for x in range(26, 32):
    for z in range(12, 18):
        if d.get(x, 11, z) == "light_blue_concrete":
            d.set(x, 11, z, WHITE)
d.box(28, 14, 14, 29, 14, 15, "blue_concrete")
for x, y in ((25, 11), (25, 12), (24, 13), (32, 12), (33, 12), (33, 11), (33, 10), (32, 10)):   # Spout and handle
    d.box(x, y, 14, x, y, 15, "blue_concrete")
hang(28, 15, 14)

# Wool, north-west at the back: a ball of yarn. The last trader sleeps behind it
stall(12, 8, ("purple", "magenta"), "east")
for x, y, z, b in ((14, 2, 8, "red_wool"), (15, 2, 8, "white_wool"), (16, 2, 11, "lime_wool"), (15, 2, 11, "purple_wool"), (17, 2, 9, "light_blue_carpet"), (17, 2, 10, "loom[facing=east]")):
    d.set(x, y, z, b)
ball(14.5, 11, 9.5, 2.7, 2.7, 2.7, "magenta_wool")
for at, block in list(d.blocks.items()):
    x, y, z = at
    if block == "magenta_wool" and y >= 8 and 11 <= x <= 18 and 6 <= z <= 13:
        turn = math.atan2(z - 9.5, x - 14.5) * 2 + (y - 11) * 1.6
        if math.sin(turn) > 0.45:
            d.set(x, y, z, "purple_wool")
for i in range(9):                                                   # Needles
    for a, z in ((1, 9), (-1, 10)):
        at = (round(14.5 + a * (i - 4) * 0.9), 7 + i, z)
        if d.get(*at) is None:
            d.set(*at, "birch_planks")
hang(14, 14, 9)

# Honey, north-east at the back: a bee
stall(26, 8, ("yellow", "black"), "west")
for x, y, z, b in ((26, 2, 9, "honey_block"), (26, 2, 10, "honeycomb_block"), (28, 2, 8, "honey_block"), (29, 2, 11, "yellow_candle[candles=3,lit=false]"), (28, 2, 11, "yellow_candle[candles=4,lit=false]"),
                   (30, 1, 9, "beehive[facing=west,honey_level=5]"), (30, 1, 10, "beehive[facing=west,honey_level=0]"), (30, 2, 9, "beehive[facing=west,honey_level=0]")):
    d.set(x, y, z, b)
for x in range(25, 33):
    ball(x, 11, 9.5, 0.6, 2.4 * math.sqrt(max(0.05, 1 - ((x - 28.5) / 4.2) ** 2)), 2.4 * math.sqrt(max(0.05, 1 - ((x - 28.5) / 4.2) ** 2)), "black_concrete" if x in (28, 30, 32) else "yellow_concrete")
for z, s in ((8, "north"), (11, "south")):
    d.set(26, 12, z, "black_concrete")
d.set(25, 13, 9, "black_concrete"); d.set(24, 14, 9, "polished_blackstone_wall"); d.set(24, 14, 10, "polished_blackstone_wall"); d.set(25, 13, 10, "black_concrete")
for z in (6, 7, 12, 13):
    d.box(28, 14, z, 30, 14, z, "white_stained_glass")
d.box(28, 14, 8, 30, 14, 8, "white_stained_glass"); d.box(28, 14, 11, 30, 14, 11, "white_stained_glass")
d.set(33, 11, 9, "polished_blackstone_wall")
hang(29, 14, 9) if d.get(29, 14, 9) is None else hang(29, 15, 9)


# More cloth: over the windows of the front
for a1, a2, colour in ((12, 15, "red"), (28, 31, "green")):
    for i, a in enumerate(range(a1, a2 + 1)):
        for z, y in ((41, 5), (42, 4)):
            d.set(a, y, z, (colour if i % 2 else "white") + "_wool")
    for a in (a1, a2):
        d.box(a, 1, 42, a, 3, 42, "wood_fence")
for x1, colour in ((3, "yellow"), (34, "cyan")):
    for i, a in enumerate(range(x1 + 1, x1 + 6)):
        for z, y in ((41, 4), (42, 3)):
            d.set(a, y, z, (colour if i % 2 == 0 else "white") + "_wool")
    for a in (x1 + 1, x1 + 5):
        d.box(a, 1, 42, a, 2, 42, "wood_fence")

# ---------------------------------------------------------------- stairs in the towers


def tower_stair(x1, z1, mirrored):
    """Round the walls of a room 5 x 5 up to layers 5, 10 and 15, clear of the doors on the side of the hall."""
    ring = [(0, i) for i in range(4, 0, -1)] + [(i, 0) for i in range(4)] + [(4, i) for i in range(4)] + [(i, 4) for i in range(4, 0, -1)]
    way = ["north"] * 4 + ["east"] * 4 + ["south"] * 4 + ["west"] * 4
    if mirrored:
        ring = [(4 - a, b) for a, b in ring]
        way = [{"east": "west", "west": "east"}.get(w, w) for w in way]
    for level, start in ((0, 0), (5, 12), (10, 1)):
        for k in range(5):
            i = (start + k) % 16
            (a, b), y = ring[i], level + 1 + k
            x, z = x1 + a, z1 + b
            d.clear(x, y + 1, z, x, y + 3, z)
            d.set(x, y, z, stairs("wood", way[i]))
            if k:
                d.set(x, y - 1, z, stairs("wood", opposite(way[i]), top=True))
        for k in (1, 2, 3):                                          # Railings round the hole
            a, b = ring[(start + k) % 16]
            for dx, dz in SIDES.values():
                if 1 <= a + dx <= 3 and 1 <= b + dz <= 3:
                    d.set(x1 + a + dx, level + 6, z1 + b + dz, "wood_fence")


for x1 in (4, 35):
    d.box(x1, 15, 35, x1 + 4, 15, 39, "floor")
    for z in (35, 39):
        d.set(x1 + 2, 19, z, log("wood_beam", "x"))
tower_stair(4, 35, False)
tower_stair(35, 35, True)
for x, f in ((9, "west"), (34, "east")):
    for y in (1, 6):
        d.door(x, y, 37, f, open=y == 6)
    d.set(x, 8, 37, "trim"); d.set(x, 3, 37, "trim")
for x in (7, 36):
    d.door(x, 6, 34, "north", open=True)
    d.clear(x, 6, 33, x, 8, 33)
for x in (4, 35):
    d.set(x + 2, 4, 37, LAMP); d.set(x + 2, 9, 37, LAMP); d.set(x + 2, 14, 37, LAMP)
# West tower: bills on every landing, brooms below. East tower: the weights and measures man
d.set(7, 1, 39, "cauldron"); barrel(8, 1, 39); d.set(8, 2, 39, "lightning_rod[facing=up]")
chair(8, 11, 37, "west"); table(7, 11, 37); d.set(7, 12, 37, "white_carpet")
d.set(6, 16, 37, "wood_fence"); d.set(6, 17, 37, "decorated_pot[cracked=false,facing=south]")
d.loot(8, 16, 36, "shop", "west")
d.box(36, 1, 38, 38, 1, 38, stairs("wood", "south", top=True))
d.set(37, 2, 38, "white_carpet"); candle(36, 2, 38); d.set(38, 2, 38, "heavy_core")
d.set(37, 1, 39, stairs("wood", "south"))
d.box(36, 11, 37, 37, 11, 37, stairs("dark_oak", "south", top=True)); d.set(37, 12, 37, "white_carpet"); candle(36, 12, 37, "", 2)
chair(37, 11, 36, "south")
d.set(36, 11, 35, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=true]")
d.loot(35, 11, 35, "office", "south")
d.loot(36, 16, 38, "treasure", "north")
chair(35, 16, 36, "east")

# ---------------------------------------------------------------- the cellars, thick-walled and dark, at the back

for x, inner, lining in ((9, (4, 8), "foundation"), (34, (35, 39), "foundation")):
    d.box(x, 1, 4, x, 4, 14, lining)
    d.clear(inner[0], 1, 9, inner[1], 4, 9)
    for z in (9,):
        d.box(inner[0], 1, z, inner[0], 4, z, "foundation"); d.box(inner[1], 1, z, inner[1], 4, z, "foundation")
        d.set(inner[0] + 1, 4, z, stairs("trim", "west", top=True)); d.set(inner[1] - 1, 4, z, stairs("trim", "east", top=True)); d.set(inner[0] + 2, 4, z, "trim")
    d.box(inner[0], 0, 4, inner[1], 0, 14, "cobbles")
    f = "west" if x == 9 else "east"
    d.door(x, 1, 12, f, open=True)
    d.set(x, 3, 12, "trim")
# West: meat and ice
d.box(4, 0, 4, 8, 0, 8, "packed_ice")
for x in (4, 5, 7, 8):
    for z in (4, 5):
        d.box(x, 1, z, x, 1 + (x + z) % 2 + (z == 4), z, "blue_ice" if (x + z) % 3 else "packed_ice")
d.set(6, 1, 4, "snow_block"); d.loot(6, 1, 5, "kitchen", "south")
for z in (7, 11, 13):
    for x in (4, 5) if z != 7 else (4, 8):
        d.set(x, 4, z, "iron_chain[axis=y]")
        d.set(x, 3, z, "bone_block[axis=y]")
        d.set(x, 2, z, ("red_terracotta", "pink_terracotta")[(x + z) % 2])
d.box(8, 1, 14, 8, 1, 14, "cauldron"); d.set(7, 1, 14, "smooth_quartz"); d.set(7, 2, 14, "stonecutter[facing=north]")
d.set(6, 4, 9, LAMP); d.set(7, 4, 12, LAMP); barrel(4, 1, 14); barrel(5, 1, 14); barrel(4, 2, 14)
# East: cheeses on their boards, cider in its casks
for z in (10, 11, 13, 14):
    d.set(39, 1, z, "yellow_terracotta" if z % 2 else "orange_terracotta")
    d.set(39, 2, z, slab("wood", top=True))
    d.set(39, 3, z, ("yellow_concrete", "honeycomb_block", "red_terracotta", "yellow_terracotta")[z % 4])
    d.set(39, 4, z, slab("wood", top=True))
d.box(39, 1, 12, 39, 1, 12, "yellow_concrete"); d.set(39, 2, 12, "yellow_carpet"); d.set(38, 1, 14, "yellow_terracotta")
for z in range(4, 9):                                                # A wall of casks. One rings hollow
    for y in range(1, 5):
        d.set(37, y, z, "barrel[facing=west]" if (z in (4, 8)) else "wood_beam[axis=x]" if y == 4 or z != 6 or y == 3 else "air")
d.box(37, 1, 6, 37, 2, 6, trap("wood", "west", open=True))
d.box(36, 1, 4, 36, 1, 4, "wood_beam[axis=z]"); d.set(35, 1, 4, "wood_beam[axis=z]"); d.set(35, 2, 4, "wood_beam[axis=z]")
d.set(35, 1, 8, "wood_beam[axis=x]"); candle(35, 2, 8, "", 3)
d.box(38, 0, 4, 39, 0, 8, "red_wool")
d.set(39, 1, 6, "wood_fence"); d.set(39, 2, 6, "wood_pressure_plate"); chair(39, 1, 7, "north", "dark_oak"); chair(39, 1, 5, "south", "dark_oak")
d.loot(38, 1, 4, "treasure", "south"); d.set(39, 1, 4, "jukebox"); d.set(39, 2, 4, "potted_red_mushroom")
d.set(38, 1, 8, "barrel[facing=up]"); candle(38, 2, 8, "red", 3); d.set(39, 4, 6, LAMP)
d.set(36, 4, 12, LAMP); d.set(37, 4, 9, "trim")

# ---------------------------------------------------------------- shops below, on either side of the front

# West: soup for whoever comes
for z in range(29, 34):
    d.set(9, 1, z, slab("wood", top=True) if z != 33 else None)
for z in (29, 31):
    d.set(10, 1, z, slab("wood"))
d.set(9, 2, 30, "decorated_pot[cracked=false,facing=east]"); d.set(9, 2, 32, "white_carpet"); d.set(9, 2, 29, "flower_pot")
for z, b in ((29, "smoker[facing=east,lit=false]"), (30, "furnace[facing=east,lit=false]"), (31, "smooth_quartz"), (32, "smooth_quartz"), (33, "barrel[facing=up]")):
    d.set(4, 1, z, b)
d.set(4, 2, 29, "water_cauldron[level=2]"); d.set(4, 2, 30, "cauldron"); d.set(4, 2, 32, "cake[bites=5]")
d.box(4, 4, 29, 4, 4, 30, "iron_block"); d.set(6, 4, 31, LAMP); d.set(6, 1, 29, "barrel[facing=up]"); d.set(7, 1, 29, "barrel[facing=up]"); d.set(6, 2, 29, "orange_carpet")
d.loot(6, 1, 33, "kitchen", "north")
# East: spices and tea in a wall of drawers
for z in range(29, 34):
    d.set(34, 1, z, slab("wood", top=True) if z != 29 else None)
    for y in (1, 2, 3):
        d.set(39, y, z, "barrel[facing=west]" if (y + z) % 2 else ("red_terracotta", "orange_terracotta", "yellow_terracotta", "brown_terracotta", "lime_terracotta")[(z + y * 2) % 5])
for z, colour in ((30, "orange"), (31, "red"), (32, "yellow"), (33, "brown")):
    d.set(34, 2, z, colour + "_carpet")
d.set(37, 1, 33, "brewing_stand"); d.set(36, 1, 33, "decorated_pot[cracked=false,facing=north]")
d.set(37, 4, 31, LAMP); d.loot(38, 1, 29, "shop", "south"); d.set(37, 1, 29, "decorated_pot[cracked=false,facing=south]")
d.clear(39, 2, 30, 39, 3, 32); d.box(39, 1, 30, 39, 1, 32, "barrel[facing=west]")   # The window stays free
d.set(39, 2, 31, "potted_cactus")

# ---------------------------------------------------------------- the gallery, going round from the west tower

# The cafe: three tables at the rail, a counter with an urn
for z in (29, 31, 33):
    table(9, 6, z) if z != 33 else None
for z in (30, 32):
    chair(9, 6, z, "north" if z == 30 else "north")
d.set(9, 7, 31, "white_carpet"); d.set(9, 7, 29, "flower_pot")
d.box(4, 6, 30, 4, 6, 32, "wood"); d.set(4, 7, 30, "cake[bites=2]"); d.set(4, 7, 32, "decorated_pot[cracked=false,facing=east]"); d.set(4, 6, 29, "barrel[facing=up]"); d.set(4, 7, 29, "brewing_stand")
d.box(6, 6, 30, 7, 6, 31, "red_carpet")
# The tailor and his hats
d.box(4, 6, 10, 4, 6, 14, "wood"); d.set(4, 7, 10, "red_wool"); d.set(4, 7, 14, "light_blue_wool"); d.set(4, 7, 11, "white_carpet"); d.set(4, 7, 13, "black_carpet")
for x, colour in ((5, "purple"), (6, "green")):
    d.set(x, 6, 14, colour + "_wool"); d.set(x, 7, 14, "black_carpet" if x == 5 else "red_carpet")
d.set(7, 6, 11, "wood_fence"); d.set(7, 7, 11, "white_wool"); d.set(7, 8, 11, "brown_carpet")          # A dummy with a coat half sewn
d.set(5, 6, 11, "loom[facing=east]"); chair(6, 6, 12, "west")
# Birds, or their cages
for x, y, z, colour in ((4, 7, 4, "yellow"), (4, 7, 7, "lime"), (6, 8, 4, "light_blue"), (8, 7, 8, "red")):
    for a, b, c in ((0, 0, 0),):
        d.set(x, y, z, colour + "_wool" if (x + z) % 3 else BARS)
        d.set(x, y - 1, z, "wood" if y == 7 else None)
for x, z in ((5, 5), (5, 7), (7, 4), (8, 7)):
    d.set(x, 6, z, "wood") if z != 4 else d.set(x, 8, z, "copper_grate")
    d.set(x, 7, z, "copper_grate")
    hang(x, 9 if z == 4 else 8, z)
for x in (7,):                                                       # One door open, one bird out
    d.set(x, 6, 8, "hay_block[axis=y]")
# The north bridge: a puppet show, with a bench for the public
d.box(20, 6, 4, 23, 6, 4, "red_wool"); d.box(20, 8, 4, 23, 8, 4, "red_wool"); d.set(20, 7, 4, "red_wool"); d.set(23, 7, 4, "red_wool")
d.set(21, 7, 4, "zombie_head[rotation=0]"); d.set(22, 7, 4, "piglin_head[rotation=1]"); d.set(20, 9, 4, "yellow_carpet"); d.set(23, 9, 4, "yellow_carpet")
d.box(14, 6, 4, 16, 6, 4, stairs("wood", "north")); d.box(27, 6, 4, 29, 6, 4, stairs("wood", "north"))
# The sign painter was not done: his scaffolding goes up to the bee and the ball of yarn, and they can be walked on
d.box(31, 6, 6, 31, 13, 6, "scaffolding[distance=0,bottom=false]")
d.box(15, 6, 6, 15, 11, 6, "scaffolding[distance=0,bottom=false]"); d.set(15, 12, 7, "magenta_wool")
d.set(32, 6, 5, "cauldron"); candle(32, 6, 6, "yellow", 2)
# The fortune-teller, who should have seen it coming
for x in range(35, 40):
    for z in range(4, 9):
        d.set(x, 5, z, "purple_wool" if (x + z) % 2 else "black_wool")
        far = max(abs(x - 37), abs(z - 6))
        d.set(x, 11 if far < 2 else 10, z, "purple_wool" if (x + z) % 3 else "magenta_wool")
d.box(35, 6, 4, 35, 9, 4, "purple_wool"); d.box(35, 6, 8, 35, 9, 8, "purple_wool"); d.box(38, 6, 8, 39, 9, 8, "purple_wool"); d.box(39, 6, 4, 39, 9, 4, "purple_wool")
d.set(37, 6, 6, "purple_wool"); d.set(37, 7, 6, "light_blue_stained_glass"); chair(39, 6, 6, "west", "dark_oak"); chair(35, 6, 6, "east", "dark_oak")
for x, z in ((38, 4), (39, 7), (36, 4)):
    candle(x, 6, z, "purple", 3)
d.loot(39, 6, 5, "home", "west")
# Curiosities
for x, y, z, b in ((39, 6, 10, "wood"), (39, 6, 11, "wood"), (39, 6, 13, "wood"), (39, 6, 14, "wood"), (39, 7, 10, "skeleton_skull[rotation=4]"), (39, 7, 11, "bell[attachment=floor,facing=west]"),
                   (39, 7, 13, "dragon_head[rotation=4]"), (39, 7, 14, "conduit"), (38, 6, 14, "jukebox"), (36, 6, 10, "anvil[facing=west]"), (37, 6, 14, "lodestone"),
                   (38, 6, 10, "lectern[facing=south]"), (36, 6, 14, "decorated_pot[cracked=false,facing=north]")):
    d.set(x, y, z, b)
d.loot(39, 6, 12, "tools", "west")
# The barber, last chair on the way back to the tower
for x in range(35, 40):
    for z in range(29, 34):
        d.set(x, 5, z, WHITE if (x + z) % 2 else "gray_concrete")
for y, colour in ((6, "red"), (7, "white"), (8, "red"), (9, "white")):
    d.set(34, y, 29, colour + "_concrete") if d.get(34, y, 29) is None or y > 6 else None
for z in (30, 32):
    d.set(38, 6, z, "red_nether_brick_stairs[facing=west,half=bottom]")
    d.set(39, 6, z, "smooth_quartz")
d.set(39, 6, 31, "water_cauldron[level=2]"); d.set(39, 6, 29, "barrel[facing=up]"); candle(39, 7, 29, "white", 3); d.set(39, 7, 30, "potted_fern")
for x in (6, 37):
    for z in (6, 12, 31):
        d.set(x, 13, z, LAMP) if (x, z) != (37, 6) else None

# ---------------------------------------------------------------- the clock keeper's nook, down a ladder from the catwalk

d.box(18, 9, 37, 25, 9, 39, "trim")
d.box(18, 10, 36, 25, 10, 36, BARS); d.box(18, 9, 36, 25, 9, 36, slab("trim", top=True))
d.box(17, 10, 37, 17, 10, 39, BARS); d.box(26, 10, 37, 26, 10, 39, BARS)
d.box(22, 10, 39, 22, 20, 39, "ladder[facing=north]")
d.clear(21, 21, 39, 22, 22, 39)


def gear(cx, cy, z, r, block, hub):
    for x in range(math.floor(cx - r - 1), math.ceil(cx + r + 2)):
        for y in range(math.floor(cy - r - 1), math.ceil(cy + r + 2)):
            far = math.hypot(x - cx, y - cy)
            tooth = r < far <= r + 1.05 and (x + y) % 2 == 0 and (abs(x - cx) < 0.6 or abs(y - cy) < 0.6 or abs(abs(x - cx) - abs(y - cy)) < 0.6)
            if (r - 1.1 < far <= r or tooth or abs(x - cx) < 0.5 or abs(y - cy) < 0.5 and far <= r) and far <= r + 1.05 and d.get(x, y, z) is None:
                d.set(x, y, z, hub if far < 0.6 else block)


gear(25, 14, 39, 2.4, "waxed_exposed_cut_copper", "iron_block")
gear(18, 13, 39, 1.5, "waxed_cut_copper", "iron_block")
gear(18, 17, 39, 1.5, "waxed_exposed_cut_copper", "iron_block")
d.bed(24, 10, 37, "east", "brown"); d.set(18, 10, 37, "smithing_table"); candle(18, 11, 37, "", 2) if d.get(18, 11, 37) is None else None
d.loot(19, 10, 37, "tools", "south")

# ---------------------------------------------------------------- the crossing: the great balance and the fountain

d.cylinder(14, 1, 21, 1.5, 1, "trim")
d.box(14, 2, 21, 14, 8, 21, "trim_wall"); d.set(14, 2, 21, "trim"); d.set(14, 9, 21, "trim"); d.set(14, 10, 21, "trim_wall")
for z in range(18, 25):                                              # It tips towards the pumpkin
    d.set(14, 9 if z < 21 else 8 if z > 21 else 9, z, log("wood_beam", "z"))
d.set(14, 9, 21, "waxed_copper_block"); d.set(14, 8, 22, log("wood_beam", "z"))
for z, high, low in ((18, 8, 4), (24, 7, 3)):
    d.box(14, low, z, 14, high, z, "iron_chain[axis=y]")
    for x in (13, 14, 15):
        for a in (z - 1, z, z + 1):
            d.set(x, low - 1, a, "waxed_cut_copper_slab[type=bottom]")
d.set(14, 4, 18, "iron_chain[axis=y]"); d.set(13, 4, 18, "white_wool"); d.set(15, 4, 18, "hay_block[axis=y]"); d.set(14, 3, 24, "iron_chain[axis=y]")
d.set(13, 3, 24, "pumpkin"); d.set(15, 3, 24, "pumpkin"); d.set(14, 3, 25, "pumpkin")
d.cylinder(29.5, 1, 21.5, 2.6, 1, "trim")
for x in range(27, 33):
    for z in range(19, 25):
        if math.hypot(x - 29.5, z - 21.5) < 1.7:
            d.set(x, 1, z, "water")
d.box(29, 0, 21, 30, 0, 22, "trim"); d.box(29, 1, 21, 30, 3, 22, "trim"); d.box(29, 4, 21, 30, 4, 22, slab("trim"))
for x, z, s in ((28, 21, "west"), (31, 22, "east"), (30, 20, "north"), (29, 23, "south")):
    d.set(x, 2, z, f"tripwire_hook[attached=false,facing={s}]")
d.set(27, 1, 24, "cauldron"); d.set(28, 1, 25, "water_cauldron[level=3]")

# ---------------------------------------------------------------- the last days

for z in range(7, 17):                                               # The queue for rations, in the order it stood
    d.set(23, 1, z, "wood_fence" if z % 3 == 1 else "iron_chain[axis=z]") if z < 17 else None
for z, b in ((8, "barrel[facing=up]"), (9, "yellow_carpet"), (10, "decorated_pot[cracked=true,facing=south]"), (12, "barrel[facing=south]"), (13, "red_carpet"), (15, "barrel[facing=up]")):
    d.set(22, 1, z, b)
d.set(22, 2, 15, "brown_carpet"); d.set(22, 2, 8, "light_blue_carpet")
d.box(20, 1, 17, 22, 1, 17, slab("wood", top=True)); d.set(20, 2, 17, "white_carpet"); d.set(21, 2, 17, "bell[attachment=floor,facing=north]"); barrel(19, 1, 17)
d.set(22, 2, 17, "cake[bites=6]")
d.bed(13, 1, 10, "west", "magenta"); candle(13, 1, 9, "white", 2); d.loot(13, 1, 11, "shop", "north") if d.get(13, 1, 11) is None else None   # Behind the wool
for x in (13, 14, 29, 30):                                           # Two of the back doors were blocked from inside
    barrel(x, 1, 4); d.set(x, 2, 4, "wood")
for x, z, b in ((11, 4, "hay_block[axis=x]"), (16, 4, "barrel[facing=south]"), (17, 4, "barrel[facing=up]"), (17, 5, "barrel[facing=up]"), (17, 2, None), (26, 4, "composter[level=2]"), (27, 4, "barrel[facing=up]"), (31, 4, "hay_block[axis=y]"), (32, 4, "hay_block[axis=z]")):
    d.set(x, 1, z, b)
d.set(17, 2, 4, "barrel[facing=up]"); d.set(32, 2, 4, "hay_block[axis=x]")
d.loot(27, 1, 5, "warehouse", "south")
for x in (12, 18, 25, 31):
    d.set(x, 4, 5, LAMP); d.set(x, 4, 38, LAMP)
for x in both(12):
    for z in (18, 25):                                               # Big lamps over the crossing
        hang(x, 9, z); d.set(x, 8, z, LAMP)

# ---------------------------------------------------------------- the pavement


def cart(x, z, load):
    """A handcart, its shafts to the west."""
    d.box(x, 1, z, x + 2, 1, z, slab("wood", top=True))
    d.set(x + 1, 1, z, "wood")
    for a, b in enumerate(load):
        d.set(x + a, 2, z, b)
    d.set(x - 1, 1, z, trap("wood", "west", "top"))


cart(8, 43, ("hay_block[axis=x]", "pumpkin", "orange_carpet"))
cart(35, 43, ("barrel[facing=up]", "melon", "green_carpet"))
for x in (28, 29):
    d.set(x, 1, 43, "barrel[facing=up]"); d.set(x, 2, 43, "red_carpet" if x == 28 else "lime_carpet")
for x in (12, 13, 14):
    d.set(x, 1, 43, stairs("wood", "north"))
for x in (0, 43):
    for z in (17, 26, 40, 8):
        d.set(x, 1, z, "trim_wall")
        d.set(x, 2, z, "trim_wall"); d.set(x, 3, z, LAMP); d.set(x, 4, z, trap("iron", "north"))
for x in (6, 9, 36):
    d.box(x, 1, 0, x + 1, 1, 0, "barrel[facing=up]")
d.set(6, 2, 0, "barrel[facing=south]"); d.box(20, 1, 0, 20, 1, 0, "composter[level=4]"); d.set(24, 1, 0, "composter[level=8]")

d.save()
