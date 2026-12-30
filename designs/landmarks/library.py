"""A round reading room under a dome, standing in a square base whose walls are a shelf of giant books.

You climb a dark stair out of the entrance hall and come up in the middle of the reading room, under an orrery. Below it
lie the closed stacks, a maze of shelves. Three corners of the reading floor have doors, the fourth does not.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, ORDER, opposite, stairs, slab, log

d = Design("library", "Library")
rnd = d.random

CX, CZ = 17.5, 13.5                     # the middle of the rotunda
GROUND, READING, GALLERY, UPPER, CORNICE = 2, 7, 12, 17, 23
W, E, N, S = 3, 32, 2, 25               # the outer walls of the base

post = log("wood_beam", "y")


def r(x, z):
    return math.hypot(x - CX, z - CZ)


def ring(y1, y2, inner, outer, block):
    for x in range(36):
        for z in range(36):
            if inner < r(x, z) <= outer:
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block)


def books(facing="north"):
    """A bookcase block: mostly full shelves, now and then one that people took books from."""
    if rnd.random() < 0.16:
        full = ",".join(f"slot_{i}_occupied={'true' if rnd.random() < 0.55 else 'false'}" for i in range(6))
        return f"chiseled_bookshelf[facing={facing},{full}]"
    return "bookshelf"


def chair(x, y, z, facing):
    """A chair whose back is towards `facing`."""
    d.set(x, y, z, stairs("wood", facing))


# ---------------------------------------------------------------- Grounds

d.box(0, 0, 0, 35, 0, 35, "grass")
d.box(0, 0, 32, 35, 0, 35, "paving")
d.box(11, 0, 28, 24, 0, 35, "paving")
for x in range(0, 36):
    for z in range(32, 36):
        if (x + z) % 4 == 0 or (x - z) % 4 == 3:
            d.set(x, 0, z, "paving_2")
d.box(0, 0, 0, 0, 0, 31, "paving")
d.box(35, 0, 0, 35, 0, 31, "paving")
d.box(0, 0, 0, 35, 0, 0, "paving")

# ---------------------------------------------------------------- Base

d.box(W - 1, 0, N - 1, E + 1, 1, S + 1, "foundation")
d.box(W, 2, N, E, 2, S, "foundation")
for x in range(W - 1, E + 2):
    for z in (N - 1, S + 1):
        d.set(x, 2, z, stairs("trim", "south" if z < 10 else "north"))
for z in range(N - 1, S + 2):
    for x in (W - 1, E + 1):
        d.set(x, 2, z, stairs("trim", "east" if x < 10 else "west"))

d.box(W + 1, 2, N + 1, E - 1, 2, S - 1, "floor")
d.walls(W, 3, N, E, 12, S, "wall")
d.box(W + 1, READING, N + 1, E - 1, READING, S - 1, "floor")
d.box(W + 1, GALLERY, N + 1, E - 1, GALLERY, S - 1, "paving")
for x in range(W + 1, E):
    for z in range(N + 1, S):
        if (x * 2 + z) % 5 == 0:
            d.set(x, GALLERY, z, "paving_2")

# The shelf board above the books: a deep cornice, and the balustrade of the roof garden on top of it
for x in range(W - 1, E + 2):
    d.set(x, 12, N - 1, stairs("trim", "south", True))
    d.set(x, 12, S + 1, stairs("trim", "north", True))
for z in range(N, S + 1):
    d.set(W - 1, 12, z, stairs("trim", "east", True))
    d.set(E + 1, 12, z, stairs("trim", "west", True))
d.walls(W - 1, 13, N - 1, E + 1, 13, S + 1, slab("trim"))
d.walls(W, 13, N, E, 13, S, "trim_wall")
for x in (W, 10, 14, 21, 25, E):
    for z in (N, S):
        d.box(x, 13, z, x, 14, z, "accent")
        d.set(x, 15, z, slab("trim"))
for z in (8, 13, 14, 19):
    for x in (W, E):
        d.box(x, 13, z, x, 14, z, "accent")
        d.set(x, 15, z, slab("trim"))


def shelf_of_books(side, first, row):
    """Dresses a wall of the base. `row` lists giant books as (width, height, cover) and windows as their width."""
    put = {"west": lambda a, y, o, b: d.set(W - o, y, a, b), "east": lambda a, y, o, b: d.set(E + o, y, a, b),
           "north": lambda a, y, o, b: d.set(a, y, N - o, b), "south": lambda a, y, o, b: d.set(a, y, S + o, b)}[side]
    inward = opposite(side)
    a = first
    for item in row:
        if isinstance(item, int):
            for n in range(a, a + item):
                for y in (4, 5, 6, 9, 10, 11):
                    put(n, y, 0, "glass")
                put(n, 3, 0, "trim")
                put(n, 7, 0, "trim")
                put(n, 8, 0, "trim")
                put(n, 3, 1, slab("trim"))
                put(n, 8, 1, stairs("trim", inward, True))
            a += item
            continue
        width, height, cover = item
        band = "trim" if cover != "trim" else "accent"
        low, high = 4, height - 1
        for n in range(a, a + width):
            for y in range(3, height + 1):
                put(n, y, 1, band if y in (low, high) else cover)
            put(n, height + 1, 1, slab("trim"))
        # The title on its label
        if width == 3:
            for y in range(high - 3, high - 1):
                put(a + 1, y, 1, band)
        a += width
    return a


shelf_of_books("west", 3, [(2, 10, "accent"), 2, (3, 9, "roof"), (2, 10, "wall"), 2, (2, 8, "accent"), (3, 10, "wall"), 2, (2, 9, "roof"), (3, 10, "accent")])
shelf_of_books("east", 3, [(3, 10, "wall"), 2, (2, 9, "accent"), (3, 10, "roof"), 2, (3, 8, "wall"), (2, 10, "accent"), 2, (3, 9, "roof"), (2, 10, "accent")])
shelf_of_books("south", 3, [(2, 10, "accent"), (2, 9, "roof"), 2, (3, 10, "wall")])
shelf_of_books("south", 24, [(3, 10, "wall"), 2, (2, 9, "roof"), (2, 10, "accent")])
shelf_of_books("north", 23, [(3, 9, "roof"), 2, (3, 10, "accent"), (2, 8, "wall")])
shelf_of_books("north", 11, [(2, 9, "accent")])
shelf_of_books("north", 3, [(3, 10, "wall")])

# ---------------------------------------------------------------- The rotunda


def octant(x, z):
    a, b = abs(x - CX), abs(z - CZ)
    return (max(a, b), min(a, b))


ring(READING + 1, CORNICE - 1, 10, 11.1, "wall")
ring(READING + 1, CORNICE - 1, -1, 10, "air")
ring(READING, READING, -1, 9, "floor")


def bookcase(x, y, z):
    big, small = octant(x, z)
    if y == READING + 4 or y == GALLERY + 4:
        return "wood"
    if (big, small) in ((9.5, 2.5), (8.5, 4.5), (6.5, 6.5)):
        return post
    a, b = x - CX, z - CZ
    return books(("west" if a > 0 else "east") if abs(a) > abs(b) else ("north" if b > 0 else "south"))


ring(READING + 1, GALLERY - 1, 9, 10, bookcase)
ring(GALLERY + 1, UPPER - 1, 9, 10, bookcase)
ring(UPPER + 1, UPPER + 1, 9, 10, bookcase)
ring(GALLERY, GALLERY, 6.2, 10, "floor")
ring(UPPER, UPPER, 6.8, 10, "floor")


def edge(y, inner, outer, block):
    """Rail around the well: the cells of a gallery that touch its open middle."""
    for x in range(36):
        for z in range(36):
            if inner < r(x, z) <= outer and any(r(x + a, z + b) <= inner for a, b in SIDES.values()):
                d.set(x, y, z, block)


edge(GALLERY + 1, 6.2, 10, "wood_fence")
edge(UPPER + 1, 6.8, 10, "wood_fence")
edge(GALLERY, 6.2, 10, "wood")
edge(UPPER, 6.8, 10, "wood")
for x in range(36):
    for z in range(36):
        if octant(x, z) in ((6.5, 2.5),):
            d.box(x, READING + 1, z, x, UPPER, z, post)
            d.set(x, UPPER + 1, z, post)
            d.set(x, UPPER + 2, z, slab("wood"))

# Twelve tall windows above the upper gallery
for x in range(36):
    for z in range(36):
        if not 10 < r(x, z) <= 11.1:
            continue
        big, small = octant(x, z)
        if big == 10.5 and small < 2 or big == 9.5 and small in (4.5, 5.5):
            d.box(x, UPPER + 3, z, x, CORNICE - 1, z, "glass")
        d.set(x, UPPER + 1, z, "accent")
        d.set(x, CORNICE - 1, z, "accent" if big == 10.5 and small > 2 or (big, small) in ((8.5, 6.5), (7.5, 7.5)) else d.get(x, CORNICE - 1, z))
ring(UPPER, UPPER, 11.1, 11.9, lambda x, y, z: slab("trim", True) if d.get(x, y, z) is None else None)
for x in range(36):
    for z in range(36):
        if octant(x, z) in ((11.5, 2.5), (9.5, 6.5)):
            d.box(x, GALLERY + 1, z, x, CORNICE - 1, z, "accent")
            d.set(x, GALLERY + 1, z, "trim")
            d.set(x, UPPER, z, "trim")
            d.set(x, CORNICE - 1, z, "trim")

# Cornice, and the walk around the foot of the dome
ring(CORNICE, CORNICE, 9, 12.9, "trim")
ring(CORNICE - 1, CORNICE - 1, 11.1, 12.1, lambda x, y, z: slab("trim", True) if d.get(x, y, z) is None else None)
ring(CORNICE, CORNICE, 9.9, 11.8, "paving")
edge2 = [(x, z) for x in range(36) for z in range(36) if r(x, z) <= 12.9 and any(r(x + a, z + b) > 12.9 for a, b in SIDES.values())]
for x, z in edge2:
    d.set(x, CORNICE + 1, z, "trim_wall")

# ---------------------------------------------------------------- The dome
RADIUS, RISE = 9.8, 10


def surface(x, z):
    q = r(x, z)
    return CORNICE + 1 + RISE * math.sqrt(1 - (q / RADIUS) ** 2) if q <= RADIUS else CORNICE + 1


def rib(x, z):
    angle = math.atan2(z - CZ, x - CX)
    step = math.pi / 6
    off = abs((angle + step / 2) % step - step / 2)
    return off * r(x, z) < 0.62


for x in range(36):
    for z in range(36):
        if r(x, z) > RADIUS:
            continue
        top = surface(x, z)
        around = min(surface(x + a, z + b) for a, b in SIDES.values())
        full = math.floor(top)
        glazed = 3 < r(x, z) < 8.6 and not rib(x, z)
        for y in range(min(full - 1, max(CORNICE + 1, math.floor(around))), full):
            d.set(x, y, z, "glass" if glazed else "roof")
        if not glazed and top - full >= 0.4:
            d.set(x, full, z, slab("roof"))

# Panelling in the wings, whose inner wall is the back of the reading room
ring(READING + 1, GALLERY - 1, 10, 11.1, lambda x, y, z: ("wood_beam[axis=y]" if (x + z) % 4 == 0 else "wood") if 4 < z < 23 else None)

# ---------------------------------------------------------------- The lantern on top, with a glass floor

TOP = 33
d.cylinder(CX, TOP - 1, CZ, 3.3, TOP - 1, "roof")
d.cylinder(CX, TOP, CZ, 3.3, TOP, "trim")
d.cylinder(CX, TOP - 1, CZ, 2.3, TOP - 1, "air")
d.cylinder(CX, TOP, CZ, 2.3, TOP, "glass")
d.box(17, TOP, 13, 18, TOP, 14, "waxed_cut_copper")
d.box(17, TOP, 10, 18, TOP, 10, "trim")
for x in range(14, 22):
    for z in range(10, 18):
        big, small = octant(x, z)
        if (big, small) == (2.5, 1.5):
            d.box(x, TOP + 1, z, x, TOP + 4, z, "trim")
        elif (big, small) == (2.5, 0.5):
            d.set(x, TOP + 1, z, "trim_wall" if z != 11 else None)
            d.set(x, TOP + 4, z, slab("trim", True))
d.cylinder(CX, TOP + 5, CZ, 3.6, TOP + 5, slab("trim"))
d.cylinder(CX, TOP + 5, CZ, 2.7, TOP + 5, "roof")
d.cylinder(CX, TOP + 6, CZ, 1.7, TOP + 6, "roof")
for x, z, side in ((17, 11, "south"), (18, 11, "south"), (17, 16, "north"), (18, 16, "north"), (15, 13, "east"), (15, 14, "east"), (20, 13, "west"), (20, 14, "west")):
    d.set(x, TOP + 6, z, stairs("roof", side))
d.box(17, TOP + 7, 13, 18, TOP + 7, 14, "roof")
d.box(17, TOP + 8, 13, 18, TOP + 8, 14, slab("roof"))

# The way up over the dome: rungs at its foot, then steps
for x in (17, 18):
    d.box(x, 24, 4, x, 28, 4, "roof")
    d.box(x, 24, 3, x, 28, 3, "ladder[facing=north]")
    for i in range(5):
        d.set(x, 29 + i, 5 + i, stairs("roof", "south"))
        d.set(x, 28 + i, 5 + i, "roof")
for x in (16, 19):
    d.box(x, 24, 4, x, 28, 4, "roof")
    d.set(x, 29, 4, "trim_wall")

# ---------------------------------------------------------------- The stair tower

TX, TZ = 8, 3


def tower_walls(y1, y2, block):
    for x in range(TX - 2, TX + 3):
        for z in range(TZ - 2, TZ + 3):
            if max(abs(x - TX), abs(z - TZ)) == 2 and abs(x - TX) + abs(z - TZ) < 4:
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block)


d.box(TX - 1, 3, TZ - 1, TX + 1, 27, TZ + 1, "air")
d.box(TX - 1, 2, TZ - 1, TX + 1, 2, TZ + 1, "floor")
tower_walls(1, 2, "foundation")
tower_walls(3, 26, "wall")
for y in (GALLERY, UPPER, 22):
    tower_walls(y, y, "trim")
for y in range(3, 23):
    for x, z in ((TX - 1, TZ - 2), (TX + 1, TZ - 2), (TX - 2, TZ - 1), (TX + 2, TZ - 1), (TX - 2, TZ + 1), (TX + 2, TZ + 1)):
        if y % 5 != 2:
            d.set(x, y, z, "accent")
for floor in (GROUND, READING, GALLERY, UPPER):
    y = floor + 1
    d.box(TX, y, TZ, TX, y + 4, TZ, post)
    for x, z, up, side in ((7, 3, 0, "north"), (7, 2, 1, "north"), (8, 2, 2, "east"), (9, 2, 3, "east"), (9, 3, 4, "south")):
        d.set(x, y + up, z, stairs("wood", side))
    for x in (7, 8, 9):
        d.set(x, floor, 4, "floor")
    d.set(TX, y + 2, TZ - 2, "glass")
    d.set(TX, y + 3, TZ - 2, "glass")
for x in (7, 8, 9):
    d.set(x, 22, 4, "floor")
d.set(7, 22, 3, "floor")
d.set(7, 23, 3, "wood_fence")
d.set(7, 23, 2, "wood_fence")
# Openings at the top, under a tall hat
for x in range(TX - 2, TX + 3):
    for z in range(TZ - 2, TZ + 3):
        dist = abs(x - TX) + abs(z - TZ)
        if max(abs(x - TX), abs(z - TZ)) == 2 and dist == 2:
            d.set(x, 24, z, "air")
            d.set(x, 25, z, "air")
            d.set(x, 26, z, slab("trim", True))
        elif max(abs(x - TX), abs(z - TZ)) == 2 and dist == 3:
            d.set(x, 26, z, "trim")
d.box(TX - 3, 27, TZ - 2, TX + 3, 27, TZ + 2, slab("roof"))
d.box(TX - 2, 27, TZ - 3, TX + 2, 27, TZ + 3, slab("roof"))
tower_walls(27, 27, "roof")
d.box(TX - 1, 27, TZ - 1, TX + 1, 27, TZ + 1, "wood")
for y, reach in ((28, 2), (29, 2), (30, 1), (31, 1), (32, 1)):
    for x in range(TX - reach, TX + reach + 1):
        for z in range(TZ - reach, TZ + reach + 1):
            away = max(abs(x - TX), abs(z - TZ))
            if y == 28 and abs(x - TX) + abs(z - TZ) == 4:
                continue
            if y == 29 and away == 2:
                if abs(x - TX) + abs(z - TZ) < 4:
                    d.set(x, y, z, stairs("roof", ("east" if x < TX else "west") if abs(x - TX) == 2 else ("south" if z < TZ else "north")))
            elif y == 32 and away == 1:
                if abs(x - TX) + abs(z - TZ) < 2:
                    d.set(x, y, z, stairs("roof", ("east" if x < TX else "west") if abs(x - TX) == 1 else ("south" if z < TZ else "north")))
            else:
                d.set(x, y, z, "roof")
d.box(TX, 33, TZ, TX, 34, TZ, "trim_wall")
d.set(TX, 35, TZ, "lightning_rod[facing=up]")
# Ways out of it on every storey
for floor in (GROUND, READING, GALLERY, UPPER, 22):
    d.clear(TX, floor + 1, TZ + 2, TX, floor + 2, TZ + 2)
    d.set(TX, floor, TZ + 2, "trim")
d.door(TX, GROUND + 1, TZ + 2, "north", open=True)
d.door(TX, GALLERY + 1, TZ + 2, "north")
# A footbridge from the tower to the upper gallery, and a step to the walk around the dome
for x, z in ((8, 6), (8, 7), (9, 6)):
    d.set(x, UPPER, z, "trim")
d.set(7, UPPER, 6, slab("trim", True))
d.set(7, UPPER, 7, slab("trim", True))
d.box(7, UPPER + 1, 6, 7, UPPER + 1, 7, "wood_fence")
d.box(9, UPPER + 1, 6, 9, UPPER + 1, 6, "wood_fence")
d.set(8, UPPER + 1, 8, "wood_fence")
d.set(8, UPPER, 8, "trim")
for x, z in ((8, 7), (9, 7), (10, 7), (10, 8), (11, 8)):
    d.set(x, UPPER, z, "floor")
    d.clear(x, UPPER + 1, z, x, UPPER + 3, z)
d.set(9, UPPER + 3, 7, "accent")
d.set(TX, 23, TZ + 3, slab("trim"))
d.clear(TX, 24, TZ + 3, TX, 25, TZ + 4)

# ---------------------------------------------------------------- The great north window

d.box(13, 1, N - 1, 22, 2, N, "foundation")
d.box(13, 3, N - 1, 22, 22, N, "accent")
d.box(14, 3, N + 1, 21, 6, N + 1, "air")
d.box(14, READING + 1, N - 1, 21, 21, N + 1, "air")
for x in range(14, 22):
    for y in range(READING + 1, 22):
        if y in (19, 20, 21) and abs(x - CX) > {19: 3.6, 20: 2.6, 21: 1.6}[y]:
            d.box(x, y, N - 1, x, y, N, "accent")
            d.set(x, y, N + 1, "wall")
        elif x in (16, 19):
            d.set(x, y, N, "trim_wall")
        else:
            d.set(x, y, N, "glass")
d.box(14, 13, N, 21, 13, N, "trim")
d.box(14, READING, N - 1, 21, READING, N - 1, "trim")
for x in range(14, 22):
    d.set(x, READING + 1, N - 1, "trim_wall")
d.box(13, 23, N - 1, 22, 23, N, "trim")
for x in range(13, 23):
    d.set(x, 24, N - 1, slab("trim"))
for x in (13, 22):
    d.set(x, 24, N - 1, "trim")
    d.set(x, 25, N - 1, slab("trim"))
for z in (4, 5):
    for x in range(15, 21):
        if 9 < r(x, z) <= 10:
            d.box(x, READING + 1, z, x, UPPER + 2, z, "air")
d.box(14, READING, N + 1, 21, READING, N + 2, "floor")
d.box(15, GALLERY, 4, 20, GALLERY, 4, "wood")
d.box(15, UPPER, 4, 20, UPPER, 4, "wood")
for x in range(15, 21):
    for y in (GALLERY + 1, UPPER + 1):
        d.set(x, y, 4, "wood_fence")
# Back door for books and staff
d.box(16, 3, N - 1, 19, 6, N, "trim")
d.clear(17, 3, N - 1, 18, 4, N)
d.set(17, 5, N - 1, stairs("trim", "west", True))
d.set(18, 5, N - 1, stairs("trim", "east", True))
d.door(17, 3, N, "south", hinge="right")
d.door(18, 3, N, "south", hinge="left")
d.set(17, 2, N - 1, "trim")
d.set(18, 2, N - 1, "trim")
for x in (17, 18):
    d.set(x, 1, 0, stairs("trim", "south"))
d.box(14, 4, N - 1, 15, 5, N - 1, "trim")
d.box(20, 4, N - 1, 21, 5, N - 1, "trim")

# ---------------------------------------------------------------- Entrance: porch, steps, owls and the open book

d.box(9, 1, 27, 26, 1, 29, "foundation")
d.box(12, 2, S + 1, 23, 2, 29, "paving")
d.box(12, 1, S + 1, 23, 1, 29, "foundation")
for x in range(12, 24):
    d.set(x, 1, 30, "foundation")
    d.set(x, 2, 30, stairs("trim", "north"))
    d.set(x, 1, 31, stairs("trim", "north"))
for x in (9, 24):
    d.box(x, 1, 27, x + 2, 1, 31, "foundation")
    d.box(x, 2, 27, x + 2, 2, 31, "trim")
d.box(12, 11, S + 1, 23, 12, 29, "trim")
d.box(13, 11, S + 1, 22, 11, 28, "wood")
d.box(12, 12, S + 1, 23, 12, 28, "paving")
for x in (12, 23):
    d.box(x, 3, S + 1, x, 10, S + 1, "trim")
    d.box(x, 3, 28, x, 10, 29, "trim")
    inner = 13 if x == 12 else 22
    d.box(inner, 3, 28, inner, 10, 29, "trim")
for x in (15, 20):
    d.box(x, 3, 29, x, 10, 29, "trim")
    d.box(x, 3, S + 1, x, 10, S + 1, "trim")
    for z in (29,):
        for side, (dx, dz) in SIDES.items():
            d.set(x + dx, 10, z + dz, stairs("trim", opposite(side), True))
            d.set(x + dx, 3, z + dz, slab("trim"))
d.box(12, 11, 30, 23, 11, 30, "air")
for x in range(11, 25):
    d.set(x, 12, 30, stairs("trim", "north", True))
for z in range(27, 30):
    d.set(11, 12, z, stairs("trim", "east", True))
    d.set(24, 12, z, stairs("trim", "west", True))
for x in (14, 17, 18, 21):
    d.set(x, 10, 27, "redstone_lamp")

# The open book, standing on the porch for the whole street to read
for x in range(11, 25):
    out = abs(x - CX)
    z = 28 + min(2, int((out - 0.5) / 2))
    tall = 19
    if out > 6:
        d.box(x, 13, 30, x, tall + 1, 30, "roof")
        continue
    d.box(x, 13, z, x, tall, z, "smooth_quartz")
    d.box(x, 13, z - 1, x, tall + 1, z - 1, "roof")
    d.set(x, 13, z, "roof")
    for y in (14, 16, 18):
        if 0.6 < out < 5.6 and not (y == 14 and out > 3.6):
            d.set(x, y, z, "light_gray_concrete")
d.box(17, 14, 28, 18, 19, 28, "smooth_quartz")


def owl(x, z):
    """A stone owl three blocks wide, looking at the street."""
    d.box(x, 3, z, x + 2, 5, z + 1, "trim")
    d.set(x + 1, 3, z + 1, "accent")
    d.set(x + 1, 4, z + 1, "accent")
    d.set(x, 3, z + 1, stairs("trim", "north"))
    d.set(x + 2, 3, z + 1, stairs("trim", "north"))
    d.set(x + 1, 5, z + 2, stairs("trim", "north", True))
    for eye in (x, x + 2):
        d.set(eye, 5, z + 1, "smooth_quartz")
        d.set(eye, 5, z + 2, "polished_blackstone_button[face=wall,facing=south]")
        d.set(eye, 6, z + 1, slab("trim"))
        d.set(eye, 6, z, slab("trim"))


owl(9, 28)
owl(24, 28)

# Front doors, and the window above them
d.box(15, 3, S, 20, 11, S, "accent")
d.clear(16, 3, S, 19, 5, S)
for x, hinge in ((16, "left"), (17, "right"), (18, "left"), (19, "right")):
    d.door(x, 3, S, "north", hinge=hinge, open=x in (16, 17))
    d.set(x, 5, S, "glass")
d.box(15, 6, S, 20, 6, S, "trim")
d.box(16, 8, S - 1, 19, 10, S, "air")
d.box(16, 8, S, 19, 10, S, "glass")
for x in range(16, 20):
    d.box(x, 8, S - 2, x, 10, S - 2, "air")
d.box(15, 7, S, 20, 7, S, "trim")

# ================================================================ Inside: the entrance hall and the great stair

d.box(13, 2, 11, 22, 2, 24, "paving")
for x in range(13, 23):
    for z in range(11, 25):
        if (x + z) % 2 == 0:
            d.set(x, 2, z, "paving_2")
d.box(15, 3, 16, 20, 6, 20, "accent")
d.flight(16, 3, 20, "north", 5, width=4, material="trim", under="trim")
for x in (15, 20):
    d.set(x, 3, 21, "accent")
    d.set(x, 4, 21, "accent")
    d.set(x, 5, 21, slab("trim"))
    d.box(x, READING, 16, x, READING, 20, "trim")
    d.box(x, 8, 16, x, 8, 21, "trim_wall")
d.box(16, 8, 21, 19, 8, 21, "trim_wall")
for x in (15, 20):
    for z in (16, 21):
        d.set(x, 8, z, "accent")
        d.set(x, 9, z, "lightning_rod[facing=up]")
for x in (16, 17, 18, 19):
    for z in (22, 23):
        d.set(x, 2, z, "trim")

# Walls of the ground floor
d.box(4, 3, 15, 12, 6, 15, "wall")
d.box(23, 3, 15, 31, 6, 15, "wall")
d.box(12, 3, 15, 12, 6, 24, "wall")
d.box(23, 3, 15, 23, 6, 24, "wall")
d.clear(12, 3, 18, 12, 5, 20)
d.clear(12, 5, 21, 12, 5, 23)
d.set(12, 4, 21, "glass"), d.set(12, 4, 22, "glass"), d.set(12, 4, 23, "glass")
d.set(12, 5, 21, "glass"), d.set(12, 5, 22, "glass"), d.set(12, 5, 23, "glass")
d.clear(23, 3, 21, 23, 5, 23)
d.clear(23, 3, 17, 23, 4, 17)
d.door(23, 3, 17, "east")

# Porter's desk by the door, coats opposite
d.set(13, 3, 22, "wood"), d.set(13, 3, 23, "wood"), d.set(14, 3, 21, slab("wood", True))
d.set(13, 4, 22, slab("wood")), d.set(13, 3, 21, slab("wood", True))
d.set(14, 3, 22, slab("wood", True))
d.set(14, 3, 23, slab("wood", True))
d.set(14, 4, 23, "potted_fern")
d.set(13, 3, 24, "barrel[facing=up]")
d.box(13, 3, 22, 13, 3, 23, "air")
d.set(13, 4, 22, "air")
chair(13, 3, 22, "west")
d.box(22, 5, 24, 22, 5, 24, slab("wood"))
for z in (18, 19, 20):
    d.set(22, 5, z, "tripwire_hook[facing=west]")
d.set(22, 3, 19, stairs("wood", "east"))
d.set(22, 3, 20, stairs("wood", "east"))
d.set(22, 3, 24, "potted_azalea_bush")
d.set(21, 3, 24, "composter")

# ---------------------------------------------------------------- The card catalogue, behind the stair


def drawers(x, y, z, facing):
    d.set(x, y, z, "chiseled_bookshelf[facing=" + facing + "," + ",".join(f"slot_{i}_occupied=false" for i in range(6)) + "]")


for x in range(15, 21):
    for y in (3, 4, 5):
        drawers(x, y, 15, "north")
    d.set(x, 6, 15, slab("wood"))
for x in range(16, 20):
    d.set(x, 3, 12, "wood")
    drawers(x, 3, 12, "north")
    drawers(x, 3, 13, "south")
    d.set(x, 4, 12, slab("wood")), d.set(x, 4, 13, slab("wood"))
d.set(15, 3, 12, "wood"), d.set(15, 3, 13, "wood"), d.set(20, 3, 12, "wood"), d.set(20, 3, 13, "wood")
for x in (15, 20):
    d.set(x, 4, 12, "green_candle"), d.set(x, 4, 13, slab("wood"))
d.set(13, 3, 14, "lectern[facing=east]"), d.set(22, 3, 14, "lectern[facing=west]")
for x in (14, 21):
    for z in (12, 17, 23):
        d.set(x, 6, z, "redstone_lamp")
d.set(17, 6, 13, "redstone_lamp"), d.set(18, 6, 13, "redstone_lamp")
d.set(17, 6, 22, "redstone_lamp"), d.set(18, 6, 22, "redstone_lamp")

# ---------------------------------------------------------------- The stacks: B shelves to the ceiling, L lower ones
STACKS = """
..#####.......B...........B#
B.#####BBB.BBBBBB.BBBLB.B.B#
..##.##.............B.....B^
BB....BBLB.BBBB.BBBBB.BBBBB^
...BB.....B.......B.......B^
BB.BBLBBBB.BBBBBBLBBBB.BBBB^
...B...........B........B.B^
B.BBBBB..BBBBBB.BBB.BBBB.BB.
..B.B...B..........B...B....
B.B...BBB..........BBB.B.BBB
..BBB....................B..
BBBBBBBBB..........BBBBBBBBB
""".split()
for row, line in enumerate(STACKS):
    assert len(line) == 28, (row, len(line))
    for column, what in enumerate(line):
        x, z = 4 + column, 3 + row
        if what in "BL":
            along = "north" if row % 2 else "east"
            for y in range(3, 7 if what == "B" else 5):
                d.set(x, y, z, books(along))
            if what == "L":
                d.set(x, 5, z, slab("wood"))
            elif rnd.random() < 0.14 and 0 < column < 26:
                d.set(x, 5, z, "air")      # a gap to peer through
        elif what == "." and row in (0, 2, 4, 6, 8, 10) and column % 6 == 3:
            d.set(x, 6, z, "redstone_lamp")
        elif what == "#" and x == 31:
            d.box(x, 3, z, x, 6, z, "bookshelf")
# The dead end that is not one
d.box(31, 3, 5, 31, 6, 9, "air")
d.flight(31, 3, 9, "north", 5, material="wood", under="wood")
# Signs of work in there: a trolley, a kick stool, a reader who moved in
d.set(17, 3, 5, "barrel[facing=up]")
d.set(21, 3, 9, slab("wood")), d.set(9, 3, 11, slab("wood"))
d.set(24, 3, 5, "white_carpet"), d.set(25, 3, 5, "white_carpet"), d.set(25, 3, 3, "candle[candles=3]")
d.loot(29, 3, 3, "home", "west"), d.set(28, 3, 3, "crafting_table")
d.loot(4, 3, 7, "books", "east")

# ---------------------------------------------------------------- Children's library: a ship in a sea of carpet

for x in range(4, 12):
    for z in range(16, 25):
        d.set(x, 3, z, "light_blue_carpet" if (x + z // 2) % 3 else "blue_carpet")
for z, half in ((17, 0), (18, 1), (19, 1), (20, 1), (21, 1)):
    for x in (7 - half, 7, 7 + half):
        d.set(x, 3, z, "wood")
d.set(7, 3, 17, stairs("wood", "south", True)), d.set(7, 4, 17, stairs("wood", "north"))
for z in (18, 19, 20):
    d.set(6, 3, z, stairs("wood", "east", True)), d.set(8, 3, z, stairs("wood", "west", True))
for x, z in ((6, 18), (8, 18), (6, 19), (8, 19), (6, 21), (8, 21), (7, 21)):
    d.set(x, 4, z, "wood_fence")
d.set(6, 4, 20, "air"), d.set(8, 4, 20, "air")
d.set(9, 3, 20, slab("wood"))
d.set(7, 4, 21, "dark_oak_trapdoor[facing=north,open=true]")
d.set(7, 4, 19, "wood_fence"), d.set(7, 5, 19, "wood_fence"), d.set(7, 6, 19, "wood_fence")
d.set(6, 6, 19, "white_wool"), d.set(8, 6, 19, "white_wool"), d.set(6, 5, 19, "red_wool"), d.set(8, 5, 19, "white_wool")
for z in range(17, 25):
    if z not in (18, 19, 22, 23):
        d.set(4, 3, z, books("east")), d.set(4, 4, z, slab("wood"))
for z in (18, 19, 22, 23):
    d.set(4, 3, z, "orange_wool")
for x in (5, 6, 9, 10, 11):
    d.set(x, 3, 16, books("south")), d.set(x, 4, 16, books("south") if x % 2 else slab("wood"))
d.set(10, 3, 23, stairs("wood", "south")), d.set(10, 3, 24, "bookshelf"), d.set(11, 3, 24, "bookshelf")
for x, z, colour in ((9, 23, "red"), (8, 22, "yellow"), (9, 24, "lime"), (11, 22, "magenta")):
    d.set(x, 3, z, colour + "_wool")
d.set(5, 3, 24, "bookshelf"), d.set(6, 3, 24, slab("wood", True)), d.set(6, 4, 24, "potted_poppy")
d.set(5, 6, 20, "redstone_lamp"), d.set(10, 6, 20, "redstone_lamp"), d.set(7, 6, 23, "redstone_lamp")

# ---------------------------------------------------------------- Lavatories, and the newspaper room

d.box(24, 2, 16, 31, 2, 18, "smooth_quartz")
d.box(24, 3, 19, 31, 6, 19, "wall")
for x in (26, 28, 30):
    d.box(x, 3, 18, x, 5, 18, "wood")
    d.set(x + 1, 3, 18, "quartz_stairs[facing=south,half=bottom]")
    d.set(x + 1, 4, 18, "stone_button[face=wall,facing=north]")
    d.set(x + 1, 3, 17, "wood_trapdoor[facing=south,open=true,half=bottom]")
d.set(27, 3, 17, "air"), d.set(29, 3, 17, "wood_trapdoor[facing=north,open=true,half=bottom]")
for x in (25, 27, 29):
    d.set(x, 3, 16, "cauldron"), d.set(x, 5, 16, "light_blue_stained_glass")
d.set(27, 6, 17, "redstone_lamp")

for z in (21, 23):
    d.set(26, 3, z, slab("wood", True)), d.set(27, 3, z, slab("wood", True)), d.set(28, 3, z, slab("wood", True))
    d.set(26, 4, z, "white_carpet"), d.set(28, 4, z, "light_gray_carpet")
    d.set(25, 3, z, stairs("wood", "west")), d.set(29, 3, z, stairs("wood", "east"))
for x in range(24, 32):
    d.set(x, 3, 20, "lectern[facing=south]" if x % 2 else slab("wood", True))
    if x % 2 == 0:
        d.set(x, 4, 20, "white_carpet")
for z in (21, 24):
    d.set(31, 3, z, "bookshelf"), d.set(31, 4, z, "bookshelf"), d.set(31, 5, z, slab("wood"))
d.set(31, 3, 22, stairs("wood", "east")), d.set(31, 3, 23, stairs("wood", "east"))
d.set(24, 3, 24, "potted_spruce_sapling")
d.set(27, 6, 22, "redstone_lamp"), d.set(30, 6, 22, "redstone_lamp")

# ================================================================ The reading room
# An inlaid sun in the floor, doors to the wings, desks under green lamps

for x in range(8, 28):
    for z in range(4, 24):
        if d.get(x, READING, z) == "floor" and r(x, z) <= 9:
            if 5 < r(x, z) <= 6:
                d.set(x, READING, z, "accent")
            elif r(x, z) <= 5 and (abs(abs(x - CX) - abs(z - CZ)) < 0.6 or min(abs(x - CX), abs(z - CZ)) < 0.6):
                d.set(x, READING, z, "trim")


def lamp(x, y, z):
    d.set(x, y, z, "waxed_oxidized_lightning_rod[facing=up]")


def table(x1, z, x2):
    """A long reading table with a brass rail, lamps and chairs on both sides."""
    for x in range(x1, x2 + 1):
        d.set(x, 8, z, slab("wood", True) if x not in (x1, x2) else "wood")
        if (x - x1) % 2 == 0:
            lamp(x, 9, z)
        elif rnd.random() < 0.5:
            d.set(x, 9, z, rnd.choice(["white_carpet", "brown_carpet", "candle", "light_gray_carpet"]))
        for dz, facing in ((-1, "north"), (1, "south")):
            if d.get(x, 8, z + dz) is None and rnd.random() < 0.82:
                chair(x, 8, z + dz, facing)


for side in (0, 1):
    a = 10 if side == 0 else 21
    table(a, 10, a + 4)
    table(a, 17, a + 4) if side == 1 else table(10, 17, 14)
# The issue desk under the great window
for x in range(15, 21):
    for z in range(6, 11):
        q = math.hypot(x - CX, z - 7.5)
        if 1.8 < q <= 2.9 and z >= 7:
            d.set(x, 8, z, "wood")
            d.set(x, 9, z, slab("wood"))
d.set(15, 8, 7, "air"), d.set(15, 9, 7, "air")
d.set(17, 9, 10, "bell[attachment=floor,facing=south]")
chair(17, 8, 8, "north"), chair(18, 8, 8, "north")
d.set(16, 8, 6, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
d.set(19, 8, 6, "barrel[facing=south]")

for x1, x2 in ((7, 8), (27, 28)):
    d.clear(x1, 8, 13, x2, 10, 14)
    d.box(x1, READING, 13, x2, READING, 14, "trim")
    d.clear(x1, GALLERY + 1, 13, x2, GALLERY + 3, 14)
    d.box(x1, GALLERY, 13, x2, GALLERY, 14, "trim")
    for z in (12, 15):
        x = 8 if x1 == 7 else 27
        d.box(x, 8, z, x, 11, z, post)
        d.box(x, GALLERY + 1, z, x, GALLERY + 4, z, post)
# From the first gallery to the terrace over the porch
d.clear(17, GALLERY + 1, 23, 18, GALLERY + 3, S)
d.box(17, GALLERY, 23, 18, GALLERY, S, "trim")
# Library ladders between the galleries
d.box(26, READING + 1, 11, 26, GALLERY, 11, "ladder[facing=west]")
d.box(9, GALLERY + 1, 16, 9, UPPER, 16, "ladder[facing=east]")
# A barred hole between the books, for those who wonder about the fourth corner
d.box(25, 9, 8, 27, 9, 8, "air")
d.set(26, 9, 8, "iron_bars")
# Reading places on the galleries
for x, z, facing in ((14, 6, "north"), (21, 6, "north"), (13, 21, "south"), (22, 21, "south")):
    if d.get(x, UPPER, z) and d.get(x, UPPER + 1, z) is None:
        chair(x, UPPER + 1, z, facing)

# ---------------------------------------------------------------- The orrery that hangs in the dome

SUN = 19
d.box(17, SUN + 3, 13, 18, 32, 14, "copper_chain[axis=y]")
d.box(17, 32, 13, 18, 32, 14, "waxed_cut_copper")
d.box(17, SUN - 1, 13, 18, SUN + 2, 14, "honeycomb_block")
d.box(16, SUN, 13, 19, SUN + 1, 14, "honeycomb_block")
d.box(17, SUN, 12, 18, SUN + 1, 15, "honeycomb_block")


def planet(dx, dz, y, orbit):
    """An arm from the sun's stem, and something hanging from its end."""
    x, z = 17 if dx < 0 else 18, 13 if dz < 0 else 14
    for i in range(1, orbit + 1):
        d.set(x + dx * i, y, z + dz * i, f"waxed_lightning_rod[facing={'east' if dx > 0 else 'west' if dx < 0 else 'south' if dz > 0 else 'north'}]")
    return x + dx * orbit, z + dz * orbit


x, z = planet(-1, 0, 23, 4)
d.set(x, 23, z, "waxed_copper_block"), d.box(x, 21, z, x, 22, z, "copper_chain[axis=y]"), d.set(x, 20, z, "red_terracotta")
x, z = planet(1, 0, 24, 5)
d.set(x, 24, z, "waxed_copper_block"), d.box(x, 22, z, x, 23, z, "copper_chain[axis=y]"), d.box(x, 20, z, x + 1, 21, z + 1, "orange_terracotta")
d.box(x, 21, z, x + 1, 21, z + 1, "smooth_sandstone")
x, z = planet(0, -1, 25, 5)
d.set(x, 25, z, "waxed_copper_block"), d.box(x, 23, z, x, 24, z, "copper_chain[axis=y]"), d.set(x, 22, z, "smooth_red_sandstone")
for side, (a, b) in SIDES.items():
    d.set(x + a, 22, z + b, "birch_trapdoor[half=bottom,open=false,facing=north]")
x, z = planet(0, 1, 23, 3)
d.set(x, 23, z, "waxed_copper_block"), d.box(x, 20, z, x, 22, z, "copper_chain[axis=y]"), d.set(x, 19, z, "waxed_oxidized_copper")
for y in (23, 24, 25):
    d.box(17, y, 13, 18, y, 14, "waxed_copper_block")

# ================================================================ The wings beside the reading room

# West: a gallery of portraits and window seats, from the stair tower to the map room
d.box(4, 8, 17, 6, 11, 17, "wall")
d.clear(5, 8, 17, 5, 9, 17)
d.box(4, 8, 9, 4, 11, 9, post), d.box(6, 8, 9, 6, 11, 9, post), d.set(5, 11, 9, "wood")
for z in range(10, 17):
    if d.get(3, 9, z) == "glass":
        d.set(4, 8, z, stairs("wood", "west"))
d.set(4, 8, 13, "accent"), d.set(4, 9, 13, "skeleton_skull[rotation=4]")
d.set(4, 8, 16, "decorated_pot[facing=east]")
# Carrels at the foot of the tower
for z in (4, 6, 8):
    d.set(4, 8, z, slab("wood", True)), lamp(4, 9, z)
for z in (3, 5, 7):
    d.set(4, 8, z, "bookshelf"), d.set(4, 9, z, "bookshelf")
for z in (4, 6, 8):
    chair(5, 8, z, "east")
for x, z in ((12, 3), (13, 3), (11, 3)):
    if r(x, z) > 11.1:
        d.box(x, 8, z, x, 10, z, "bookshelf")
d.set(11, 8, 4, stairs("wood", "west"))

# South-west: the map room. The table is the city: a river, a bridge, a ring road, and what they built last
d.box(5, 8, 20, 9, 8, 23, "wood")
for x in range(5, 10):
    for z in range(20, 24):
        d.set(x, 9, z, "light_blue_carpet" if z - 20 == (x - 4) // 2 else "lime_carpet" if (x * z) % 3 == 0 else "light_gray_carpet" if (x + z) % 2 else "green_carpet")
d.set(7, 9, 21, "white_carpet"), d.set(6, 9, 20, "red_carpet"), d.set(9, 9, 20, "red_carpet")
for x in range(8, 13):
    if r(x, 24) > 11.1:
        drawers(x, 8, 24, "north"), d.set(x, 9, 24, slab("wood"))
d.set(4, 8, 24, "cartography_table"), d.set(4, 8, 18, "wood_fence"), d.set(4, 9, 18, "waxed_oxidized_copper")
d.set(4, 8, 19, "barrel[facing=up]"), d.loot(4, 8, 23, "office", "east")
chair(7, 8, 19, "north"), chair(10, 8, 22, "east")

# East: under the winter garden, whose stair starts here
d.box(29, 8, 17, 31, 11, 17, "wall"), d.clear(29, 8, 17, 29, 9, 17)
d.box(29, 8, 9, 31, 11, 9, "wall")
for x in (29, 30, 31):
    d.set(x, 8, 10, books("south")), d.set(x, 9, 10, books("south")), d.set(x, 10, 10, books("south")), d.set(x, 11, 10, "wood")
d.flight(31, 8, 16, "north", 5)
d.set(31, 8, 11, "bookshelf")
d.set(30, 8, 11, stairs("wood", "north"))

d.set(29, 8, 11, "lectern[facing=south]")

# South-east: the bindery, where books are mended
d.box(31, 8, 19, 31, 8, 22, slab("wood", True))
d.set(31, 9, 19, "white_carpet"), d.set(31, 9, 21, "brown_carpet"), lamp(31, 9, 20)
chair(30, 8, 20, "west"), chair(30, 8, 22, "west")
d.set(27, 8, 21, "loom[facing=north]"), d.set(28, 8, 21, "grindstone[face=floor,facing=north]"), d.set(26, 8, 21, "wood") if r(26, 21) > 11.1 else None
d.set(27, 8, 22, "crafting_table"), d.set(28, 8, 22, slab("wood", True)), d.set(28, 9, 22, "red_carpet")
for x in range(24, 30):
    if r(x, 24) > 11.1:
        d.set(x, 8, 24, "bookshelf" if x % 2 else "barrel[facing=north]"), d.set(x, 9, 24, books("north") if x % 3 else "brown_wool")
d.set(31, 8, 24, "brown_wool"), d.set(31, 9, 24, "white_wool"), d.loot(30, 8, 24, "tools", "north")

# North-east: the room without a door
d.box(23, READING, 3, 30, READING, 8, "floor")
for x in range(22, 32):
    for z in range(3, 9):
        if r(x, z) > 11.1 and d.get(x, 8, z) is None and (x < 31 or z < 5) and d.get(x, READING, z):
            d.set(x, 8, z, "red_carpet")
for x in range(22, 31):
    if x not in (26, 27) and r(x, 3) > 11.1:
        d.box(x, 8, 3, x, 11, 3, lambda x, y, z: books("south"))
d.set(26, 8, 3, stairs("wood", "north")), d.set(27, 8, 3, stairs("wood", "north"))
d.box(30, 8, 5, 30, 8, 8, "wood_fence")
for z in (6, 8):
    d.box(28, 8, z, 28, 8, z, "gold_block" if z == 8 else "wood")
d.set(28, 8, 8, "lectern[facing=west]")
d.set(27, 8, 6, "wood"), d.set(27, 9, 6, "glass") , d.set(27, 9, 6, "glass")
d.set(28, 8, 6, "chiseled_bookshelf[facing=south,slot_0_occupied=true]"), d.set(28, 9, 6, "enchanting_table")
d.set(29, 8, 3, "bookshelf")
d.loot(25, 8, 5, "treasure", "north") if r(25, 5) > 11.1 else d.loot(25, 8, 4, "treasure", "south")
d.set(29, 8, 8, "candle[candles=3]"), d.set(24, 8, 4, "flower_pot")

# Lamps in the wings
for x, z in ((5, 5), (5, 12), (6, 20), (10, 23), (30, 14), (30, 20), (26, 23), (28, 5)):
    d.set(x, 11, z, "redstone_lamp")

# ================================================================ On the roof: a winter garden and two terraces

for z in range(10, 18):
    for x in (28, 29, 30, 31, 32):
        if d.get(x, 13, z) is None or x == 32:
            if x == 32:
                d.set(x, 13, z, "accent" if z in (10, 13, 17) else "trim")
                d.box(x, 14, z, x, 15, z, post if z in (10, 13, 17) else "glass")
                d.set(x, 16, z, stairs("roof", "west"))
            elif x == 31:
                d.set(x, 17, z, stairs("roof", "west") if z in (10, 13, 17) else "glass")
            elif x == 30:
                d.set(x, 17, z, "roof" if z in (10, 13, 17) else "glass")
            elif x == 29:
                d.set(x, 17, z, "roof" if z in (10, 13, 17) else "glass")
for z in (10, 17):
    d.box(31, 13, z, 31, 16, z, "glass"), d.box(29, 13, z, 29, 16, z, "glass"), d.box(30, 15, z, 30, 16, z, "glass")
    d.set(31, 13, z, "accent"), d.set(29, 13, z, "accent")
d.door(30, 13, 10, "south")
d.set(30, 13, 17, "accent"), d.set(30, 14, 17, "glass")
d.door(29, 13, 17, "north"), d.set(29, 15, 17, "glass")
for z in (12, 13, 14, 15, 16):
    d.set(30, 13, z, "wood_fence")
d.set(31, 13, 17, "accent")
for z, plant in ((12, "potted_azalea_bush"), (13, "potted_fern"), (15, "potted_flowering_azalea_bush"), (16, "potted_oxeye_daisy")):
    d.set(30, 14, z, plant)
for z in (11, 12, 15, 16):
    d.box(29, 14 + z % 2, z, 29, 16, z, "vine[west=true]")
d.set(31, 13, 11, "air")
d.clear(29, 13, 16, 29, 15, 16), d.clear(29, 13, 11, 29, 15, 11)        # the pilasters stop short of the garden path


# West terrace: benches, clipped bushes and a telescope for the evenings
for z in (10, 17):
    d.set(4, 13, z, "accent"), d.set(4, 14, z, "wood_leaves[persistent=true]")
for z in (11, 12, 15, 16):
    d.set(4, 13, z, stairs("wood", "west"))
for x, z in ((4, 22), (4, 23), (5, 23), (28, 23), (31, 23), (31, 22), (31, 4), (30, 4), (31, 5), (4, 4)):
    d.set(x, 13, z, "accent"), d.set(x, 14, z, "wood_leaves[persistent=true]")
d.set(8, 13, 22, stairs("wood", "south")), d.set(9, 13, 22, stairs("wood", "south"))
d.set(26, 13, 4, stairs("wood", "north")), d.set(27, 13, 4, stairs("wood", "north")), d.loot(25, 13, 3, "home", "south")
d.set(5, 13, 20, "wood_fence"), d.set(5, 14, 20, "waxed_lightning_rod[facing=west]"), d.set(4, 14, 20, "waxed_copper_block")

# ================================================================ The grounds

for z in list(range(3, 26, 3)):
    for x in (1, 34):
        d.set(x, 0, z, "grass"), d.set(x, 1, z, "wood_leaves[persistent=true]")
        d.set(x, 1, z + 1, "wood_leaves[persistent=true]")
for x in (4, 31):
    d.tree(x, 1, 30, 5, 2.2)
for x1, x2 in ((1, 7), (28, 34)):
    d.box(x1, 1, 31, x2, 1, 31, "wood_leaves[persistent=true]")
for x in (2, 5, 30, 33):
    d.set(x, 1, 33, "wood_stairs[facing=north,half=bottom]")
    d.set(x + (1 if x < 18 else -1), 1, 33, "wood_stairs[facing=north,half=bottom]")
for x in (8, 27):
    d.box(x, 1, 33, x, 3, 33, "trim_wall"), d.set(x, 4, 33, "redstone_lamp"), d.set(x, 5, 33, slab("trim"))
# A cupboard of free books by the pavement
d.set(7, 1, 35, "wood"), d.set(7, 2, 35, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_3_occupied=true,slot_4_occupied=true]"), d.set(7, 3, 35, slab("roof"))

d.save()
