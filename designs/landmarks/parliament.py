"""The parliament: a domed chamber between two courts, behind a temple front and a stair wide enough for a crowd.

  Ground    visitors' hall, records vault under the chamber, printing works, kitchens, the premier's car
  Layer 6   hall of statues, the chamber, division bridges over the courts, committee rooms, the old chamber, library
  Layer 13  galleries, newsroom, radio, private flats
  Layer 19  four attics and the roof terraces between them
  The dome  two ramps wind up inside it, never meeting, from the roof to a crow's nest and the lantern
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, NOT_FULL, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("parliament", "Parliament")
rnd = d.random

G, P, U, A, R = 0, 6, 13, 19, 24            # Floors: ground, piano nobile, upper, attic and terraces, the roof under the dome
CX, CZ = 43.5, 36.5                          # The middle of the dome
LAMP = "redstone_lamp"
GLASS = "glass_pane"
WHITE, QUARTZ, GREY = "white_concrete", "smooth_quartz", "light_gray_concrete"
GOLD = "gold_block"
BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
DARK = "dark_oak"


# ================================================================================================ Tools

def far(x, z):
    return math.hypot(x - CX, z - CZ)


def bearing(x, z):
    """Degrees from due south: positive towards the east, 180 is north."""
    return math.degrees(math.atan2(x - CX, z - CZ))


def pen(side, plane):
    """put(along, layer, out, block): out 0 is the wall itself, 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def window(side, plane, first, last, y1, y2, arch=True, sill=True, hood=False, glass=GLASS, pediment=False):
    """A window from first to last and y1 to y2, with whatever carved stone it deserves."""
    put, (low, high) = pen(side, plane), ends(side)
    for a in range(first, last + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, glass)
        if sill:
            put(a, y1 - 1, 1, slab("trim", True))
        if hood and not pediment:
            put(a, y2 + 1, 1, slab("trim"))
    if arch and last > first:
        put(first, y2, 0, stairs("trim", low, True))
        put(last, y2, 0, stairs("trim", high, True))
    if hood:
        for a in (first - 1, last + 1):
            put(a, y2 + 1, 1, slab("trim"))
            put(a, y2, 1, stairs("trim", opposite(side), True))
    if pediment:
        for a in range(first - 1, last + 2):
            put(a, y2 + 1, 1, "trim" if first <= a <= last else slab("trim"))
        middle = (first + last) / 2
        for a in range(first, last + 1):
            put(a, y2 + 2, 1, stairs("trim", high) if a < middle else stairs("trim", low) if a > middle else slab("trim"))


def base(side, plane, a1, a2, holes=()):
    """The heavy ground storey, a block in front of the wall, with a moulding along its top. holes: (first, last) of deep windows."""
    put = pen(side, plane)
    low, high = ends(side)
    for a in range(a1, a2 + 1):
        hole = next((h for h in holes if h[0] <= a <= h[1]), None)
        for y in range(1, 6):
            if hole and 2 <= y <= 4:
                if y == 4 and hole[1] > hole[0] and a in hole:
                    put(a, y, 1, stairs("trim", low if a == hole[0] else high, True))
                put(a, y, 0, GLASS)
            else:
                put(a, y, 1, "foundation")
        put(a, 6, 1, "trim")
        put(a, 6, 2, slab("trim", True))


def pilaster(side, plane, a, y1, y2):
    put = pen(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, "accent")
    put(a, y1, 1, "trim")
    put(a, y2, 1, "trim")


def cornice(side, plane, a1, a2, y, rail=True, posts=()):
    """Carved stone two layers deep on top of a wall, and a balustrade on that."""
    put = pen(side, plane)
    for a in range(a1, a2 + 1):
        put(a, y - 1, 1, "trim")
        put(a, y, 1, "trim")
        put(a, y, 2, stairs("trim", opposite(side), True))
        if rail:
            put(a, y + 1, 1, "trim" if a in posts else "trim_wall")
            if a in posts:
                put(a, y + 2, 1, slab("trim"))


def pillar(x, z, y1, y2, block="trim", foot=None, head=None):
    d.box(x, y1, z, x, y2, z, block)
    if foot:
        d.set(x, y1, z, foot)
    if head:
        d.set(x, y2, z, head)


def opening(x1, z1, x2, z2, floor, height=3):
    d.clear(x1, floor + 1, z1, x2, floor + height, z2)


def ring(inner, outer, y1, y2, block, test=None):
    """Everything around the middle of the dome with inner < distance <= outer."""
    reach = math.ceil(outer) + 1
    for x in range(math.floor(CX - reach), math.ceil(CX + reach) + 1):
        for z in range(math.floor(CZ - reach), math.ceil(CZ + reach) + 1):
            if inner < far(x, z) <= outer and (test is None or test(x, z)):
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block)


# ================================================================================================ The shell: the west half, then its mirror

def mass(x1, z1, x2, z2, top, floors, roof="flat_roof"):
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.walls(x1, 1, z1, x2, top, z2, "wall")
    for level in floors:
        d.box(x1 + 1, level, z1 + 1, x2 - 1, level, z2 - 1, "floor")
    if roof:
        d.box(x1 + 1, top, z1 + 1, x2 - 1, top, z2 - 1, roof)


mass(3, 16, 16, 51, A, (G, P, U))                                    # West wing
mass(17, 6, 60, 17, A, (G, P, U))                                    # Back range
mass(17, 53, 60, 63, A, (G, P, U, A), None)                          # Front range
mass(28, 17, 59, 53, R, (G, P, U, A))                                # The chamber's block
mass(2, 3, 18, 17, 25, (G, P, U, A), None)                           # North-west pavilion
mass(2, 50, 18, 65, 25, (G, P, U, A), None)                          # South-west pavilion

# ---- West wing, to the street

PIERS_W = (18, 23, 28, 33, 38, 43, 48)
BAYS_W = [(a + 2, a + 3) for a in PIERS_W[:-1]]
base("west", 3, 18, 49, BAYS_W)
for a in PIERS_W:
    pilaster("west", 3, a, 7, 17)
for i, (a, b) in enumerate(BAYS_W):
    window("west", 3, a, b, 8, 11, pediment=i % 2 == 0, hood=i % 2 == 1)
    window("west", 3, a, b, 15, 16, arch=False, sill=True)
    d.box(3, 17, a, 3, 17, b, "trim")
cornice("west", 3, 18, 49, A, posts=PIERS_W)

# ---- West wing, to its court: an arcade below

for i, (a, b) in enumerate(BAYS_W):
    window("east", 16, a, b, 1 if i in (1, 4) else 2, 4, sill=False)
    window("east", 16, a, b, 8, 10, hood=True)
    window("east", 16, a, b, 15, 17, arch=True)
for a in PIERS_W:
    pilaster("east", 16, a, 1, 17)
for z in range(18, 53):
    for y in (6, 12):
        if d.get(17, y, z) is None:
            d.set(17, y, z, slab("trim", True))
cornice("east", 16, 18, 52, A, posts=PIERS_W)

# ---- Pavilions


def pavilion(z1, z2, front, back):
    """A corner tower of the palace, 17 wide. `front` is the side with the balcony."""
    x1, x2 = 2, 18
    middle = (z1 + z2) // 2
    plane = z2 if front == "south" else z1
    base(front, plane, x1 - 1, x2 + 1, [(4, 5), (9, 11), (15, 16)])
    base("west", x1, z1 - 1, z2 + 1, [(z1 + 3, z1 + 4), (middle, middle + 1), (z2 - 4, z2 - 3)])
    for side, pl, corners in ((front, plane, (x1, x1 + 1, x2 - 1, x2)), ("west", x1, (z1, z1 + 1, z2 - 1, z2)),
                              ("east", x2, (z1, z1 + 1, z2 - 1, z2)), (back, z1 if front == "south" else z2, (x1, x1 + 1, x2 - 1, x2))):
        for a in corners:
            put = pen(side, pl)
            for y in range(7, 24):
                put(a, y, 1, "trim" if y % 3 == 0 else "accent")
            put(a, 7, 1, "trim")
    # The front: a great window in three parts over a balcony
    window(front, plane, 9, 11, 7, 11, sill=False)
    put = pen(front, plane)
    for a in (8, 12):
        for y in range(7, 12):
            put(a, y, 1, "trim_wall")
        put(a, 7, 1, "trim")
        put(a, 11, 1, "trim")
    for a in range(7, 14):
        put(a, 12, 1, "trim")
        put(a, 13, 1, slab("trim"))
    for a in (9, 10, 11):
        put(a, 13, 1, "trim" if a == 10 else stairs("trim", ends(front)[1 if a < 10 else 0]))
    put(10, 14, 1, slab("trim"))
    for a in range(6, 15):
        put(a, 6, 2, "trim")
        put(a, 6, 3, slab("trim", True))
        put(a, 7, 3, "trim" if a in (6, 10, 14) else "trim_wall")
    for a in (6, 14):
        put(a, 7, 2, "trim_wall")
        put(a, 5, 2, stairs("trim", opposite(front), True))
    for a, b in ((5, 6), (14, 15)):
        window(front, plane, a, b, 8, 11, hood=True)
    for a, b in ((5, 6), (9, 11), (14, 15)):
        window(front, plane, a, b, 15, 17)
    window(front, plane, 9, 11, 21, 23, arch=True)
    for a, b in ((5, 6), (14, 15)):
        window(front, plane, a, b, 21, 22, arch=False)
    for a, b in ((z1 + 3, z1 + 4), (middle, middle + 1), (z2 - 4, z2 - 3)):
        window("west", x1, a, b, 8, 11, hood=a != middle, pediment=a == middle)
        window("west", x1, a, b, 15, 17)
        window("west", x1, a, b, 21, 22, arch=False)
    for a, b in ((middle, middle + 1),):
        window("east", x2, a, b, 21, 22, arch=False)
    # Mouldings all round, but not where a range joins
    for side, pl, a1, a2 in ((front, plane, x1 - 1, x2 + 1), ("west", x1, z1 - 1, z2 + 1), ("east", x2, z1 - 1, z2 + 1), (back, z1 if front == "south" else z2, x1 - 1, x2 + 1)):
        dx, dz = SIDES[side]
        for a in range(a1, a2 + 1):
            x, z = (pl + dx, a) if dx else (a, pl + dz)
            for y in (18, 19):
                if d.get(x, y, z) is None:
                    d.set(x, y, z, "trim" if y == 19 else stairs("trim", opposite(side), True))
            d.set(x, 24, z, "trim")
            d.set(x, 25, z, "trim")
        for a in range(a1 - 1, a2 + 2):
            x, z = (pl + 2 * dx, a) if dx else (a, pl + 2 * dz)
            if 0 <= x < 88 and 0 <= z < 88:
                d.set(x, 25, z, stairs("trim", opposite(side), True))
    # A steep roof with a flat top, an iron crest, and a round window in each slope
    a, b, c, e = x1 - 1, z1 - 1, x2 + 1, z2 + 1
    y = 26
    i = 0
    while i < 6:
        for up in range(2 if i < 4 else 1):
            lx, lz, hx, hz = a + i, b + i, c - i, e - i
            solid = i < 4 and up == 0
            d.box(lx, y, lz, hx, y, lz, "roof" if solid else stairs("roof", "south"))
            d.box(lx, y, hz, hx, y, hz, "roof" if solid else stairs("roof", "north"))
            d.box(lx, y, lz, lx, y, hz, "roof" if solid else stairs("roof", "east"))
            d.box(hx, y, lz, hx, y, hz, "roof" if solid else stairs("roof", "west"))
            for px, pz, s in ((lx, lz, "south"), (hx, lz, "south"), (lx, hz, "north"), (hx, hz, "north")):
                d.set(px, y, pz, "roof" if solid else stairs("roof", s))
            y += 1
        i += 1
    d.box(a + i, y - 1, b + i, c - i, y - 1, e - i, "roof")
    d.walls(a + i, y, b + i, c - i, y, e - i, "iron_bars")
    for px in (a + i, c - i):
        for pz in (b + i, e - i):
            d.set(px, y, pz, "trim")
            d.set(px, y + 1, pz, "trim_wall")
            d.set(px, y + 2, pz, "lightning_rod[facing=up]")
    # Dormers
    for side, pl, m in ((front, plane, 10), ("west", x1, middle), ("east", x2, middle), (back, z1 if front == "south" else z2, 10)):
        put = pen(side, pl)
        low, high = ends(side)
        for a in (m - 1, m, m + 1):
            for yy in range(26, 30):
                for deep in (0, -1, -2):
                    put(a, yy, deep, "wall" if a != m else None)
        for yy in (27, 28):
            put(m, yy, 0, "glass")
        put(m, 26, 0, "trim")
        for deep in (1, 0, -1, -2):
            put(m - 1, 30, deep, stairs("roof", high))
            put(m + 1, 30, deep, stairs("roof", low))
            put(m, 30, deep, "trim" if deep == 0 else "roof")
            put(m, 31, deep, slab("roof"))
        put(m - 1, 29, 1, stairs("trim", opposite(side), True))
        put(m + 1, 29, 1, stairs("trim", opposite(side), True))
    d.box(x1 + 1, 25, z1 + 1, x2 - 1, 25, z2 - 1, "wood")


pavilion(50, 65, "south", "north")
pavilion(3, 17, "north", "south")

# ---- Back range between pavilion and library

base("north", 6, 20, 27, [(23, 24)])
for a in (20, 27):
    pilaster("north", 6, a, 7, 17)
window("north", 6, 23, 24, 8, 11, pediment=True)
window("north", 6, 23, 24, 15, 17)
cornice("north", 6, 20, 29, A, posts=(20, 27))
window("south", 17, 21, 24, 8, 10, hood=True)
window("south", 17, 21, 24, 15, 17)
window("south", 17, 21, 24, 1, 4, sill=False)
for x in range(18, 28):
    for y in (6, 12):
        if d.get(x, y, 18) is None:
            d.set(x, y, 18, slab("trim", True))
cornice("south", 17, 18, 27, A, posts=(20, 25))

# ---- Front range between pavilion and temple: the windows of the great stair

base("south", 63, 20, 27)
window("south", 63, 21, 24, 8, 17, sill=True)
put = pen("south", 63)
for a in range(21, 25):
    put(a, 12, 0, "trim")
    put(a, 13, 0, "trim")
for a in (20, 25):
    pilaster("south", 63, a, 7, 17)
d.box(21, 1, 64, 24, 3, 64, "air")                                   # Public doors
d.clear(21, 1, 64, 24, 3, 64)
d.box(21, 4, 64, 24, 4, 64, slab("trim", True))
for x, s in ((21, "west"), (24, "east")):
    d.set(x, 4, 64, stairs("trim", s, True))
d.box(21, 1, 63, 24, 4, 63, GLASS)
d.clear(22, 1, 63, 23, 2, 63)
d.door(22, 1, 63, "north", hinge="left")
d.door(23, 1, 63, "north", hinge="right")
cornice("south", 63, 20, 26, A, rail=False)
window("north", 53, 21, 24, 8, 11, hood=True)
window("north", 53, 21, 24, 15, 17)
window("north", 53, 21, 24, 2, 4)
for x in range(18, 28):
    for y in (6, 12, 19):
        if d.get(x, y, 52) is None:
            d.set(x, y, 52, slab("trim", True))
# The stair's own roof: a glazed lantern
d.walls(19, 20, 54, 26, 22, 62, "wall")
d.walls(19, 21, 54, 26, 21, 62, lambda x, y, z: GLASS if (x + z) % 4 else "accent")
for i in range(4):
    for x, s in ((18 + i, "east"), (27 - i, "west")):
        d.box(x, 23 + i, 53, x, 23 + i, 63, stairs("roof", s) if i == 0 else lambda x, y, z: "glass" if 54 < z < 62 and z % 3 else "roof")
    for z in (54, 62):
        d.box(19 + i, 22 + i, z, 26 - i, 22 + i, z, "wall")
d.box(21, 26, 53, 24, 26, 63, "roof")
d.box(22, 27, 53, 23, 27, 63, slab("roof"))

# ---- The chamber's block above the courts

for a in (21, 27, 32, 41, 46, 52):
    pilaster("west", 28, a, 1, 22)
for a, b in ((23, 25), (29, 30), (43, 44), (48, 50)):
    window("west", 28, a, b, 15, 17, hood=True)
for a, b in ((23, 25), (48, 50)):
    window("west", 28, a, b, 20, 21, arch=False)
    window("west", 28, a, b, 8, 10, hood=True)
    window("west", 28, a, b, 2, 4)
for z in range(19, 53):
    if d.get(27, 6, z) is None:
        d.set(27, 6, z, slab("trim", True))
for a in range(28, 46):                                              # Round windows in the attic
    pass
for m in (30, 36, 43):
    window("west", 28, m, m + 1, 20, 21, arch=False)
cornice("west", 28, 18, 53, R, posts=(18, 21, 27, 32, 41, 46, 52))
cornice("north", 17, 28, 59, R, posts=(28, 33, 38, 43, 44, 49, 54, 59))
cornice("south", 53, 27, 60, R, posts=(28, 33, 54, 59))

# ================================================================================================ The temple front

PX1, PX2 = 27, 60
d.box(28, 1, 64, 59, 5, 72, "foundation")
d.box(28, 6, 64, 59, 6, 72, lambda x, y, z: "paving" if (x + z) % 2 else "paving_2")
d.box(28, 6, 72, 59, 6, 72, "trim")
d.box(27, 6, 64, 27, 6, 72, slab("trim", True))
COLUMNS = (29, 34, 39)
for x in COLUMNS:
    for z in (70,):
        d.box(x, 7, z, x + 1, 18, z + 1, "trim")
        for y, wide in ((7, "foundation"), (18, "accent")):
            d.box(x, y, z, x + 1, y, z + 1, wide)
        for a, b, s in ((x - 1, z, "east"), (x - 1, z + 1, "east"), (x + 2, z, "west"), (x + 2, z + 1, "west"), (x, z - 1, "south"), (x + 1, z - 1, "south"), (x, z + 2, "north"), (x + 1, z + 2, "north")):
            d.set(a, 18, b, stairs("trim", s, True))
            d.set(a, 7, b, stairs("trim", s))
for z in (65, 66):                                                    # Half columns against the wall
    pass
for x in (29, 30, 34, 35, 39, 40):
    pilaster("south", 63, x, 7, 18)
d.box(27, 19, 64, 60, 19, 72, "trim")
d.box(29, 19, 65, 58, 19, 69, lambda x, y, z: "wood" if x % 5 not in (4, 0) and 65 < z < 69 else "trim")
d.box(26, 20, 53, 61, 20, 73, "trim")
for x in range(26, 62):
    d.set(x, 20, 73, stairs("trim", "north", True))
for z in range(54, 73):
    d.set(26, 20, z, stairs("trim", "east", True))


def pitch(x):
    """Twice the height of the temple's roof here, above layer 20."""
    return min(x - 26, 61 - x)


for x in range(26, 62):
    half = pitch(x)
    y = 21 + half // 2
    for z in range(53, 74):
        rim = z >= 72
        d.set(x, y, z, slab("trim" if rim else "roof", half % 2 == 1))
        if half % 2 == 1 and False:
            d.set(x, y, z, "roof")
    d.box(x, 21, 71, x, y - 1, 71, "wall") if y > 21 else None
    d.box(x, 21, 53, x, y - 1, 53, "wall") if y > 21 else None
    d.box(x, y - 1, 73, x, y - 1, 73, stairs("trim", "north", True)) if y > 21 else None

# ---- What the pediment says: a sun over open hands, and two rows of people bringing their work to it
for x in range(38, 50):
    for y in range(21, 28):
        q = math.hypot(x - 43.5, y - 22.5)
        if q <= 1.6:
            d.set(x, y, 72, GOLD)
        elif q <= 5.6 and abs(math.degrees(math.atan2(y - 22, x - 43.5)) % 30 - 15) > 9 and y < 21 + pitch(x) // 2 - 0:
            d.set(x, y, 72, "cut_copper")
for i, x in enumerate((37, 35, 33)):
    top = 21 + pitch(x) // 2 - 1
    d.set(x, 21, 72, "trim")
    if top >= 23:
        d.set(x, 22, 72, "trim")
        d.set(x, 23, 72, "trim_wall")
    else:
        d.set(x, 22, 72, "trim_wall")

# ---- The stair to the street, in two runs, between plinths

for i in range(3):
    d.box(30, 1, 81 - i, 57, 1 + i, 81 - i, "foundation")
    d.box(30, 1 + i, 81 - i, 57, 1 + i, 81 - i, stairs("trim", "north"))
    d.box(30, 1, 75 - i, 57, 4 + i, 75 - i, "foundation")
    d.box(30, 4 + i, 75 - i, 57, 4 + i, 75 - i, stairs("trim", "north"))
d.box(30, 1, 76, 57, 3, 78, "foundation")
d.box(30, 3, 76, 57, 3, 78, lambda x, y, z: "paving")
d.box(27, 1, 73, 29, 6, 78, "foundation")
d.box(27, 7, 73, 29, 7, 78, slab("trim"))
d.box(27, 1, 79, 29, 3, 82, "foundation")
d.box(27, 4, 79, 29, 4, 82, slab("trim"))
d.box(27, 7, 73, 29, 7, 78, "trim")


def lion(x, y, z):
    """A lion lying down with its head to the south; x is its middle."""
    d.box(x, y, z - 4, x, y + 1, z, "trim")
    for side in (-1, 1):
        d.box(x + side, y, z - 4, x + side, y, z - 3, "trim")
        d.set(x + side, y + 1, z - 4, slab("trim"))
        d.set(x + side, y, z + 1, slab("trim"))
        d.set(x + side, y, z, slab("trim"))
        d.set(x + side, y + 2, z, "accent")
        d.set(x + side, y + 1, z, "accent")
        d.set(x + side, y + 3, z, slab("accent" if False else "trim"))
    d.box(x, y + 2, z - 1, x, y + 3, z, "accent")
    d.set(x, y + 2, z + 1, "trim")
    d.set(x, y + 3, z + 1, slab("trim"))
    d.set(x, y + 2, z - 2, stairs("trim", "south"))
    d.set(x, y + 1, z + 1, stairs("trim", "north", True))
    d.set(x, y + 1, z - 5, "trim_wall") if False else None


lion(28, 8, 77)
d.set(28, 5, 80, "trim")                                             # Lamps on the lower plinths
d.box(28, 4, 80, 28, 4, 81, "trim")
for y in (5, 6, 7):
    d.set(28, y, 81, "trim_wall")
d.set(28, 5, 80, None)
d.set(28, 5, 81, "trim")
d.set(28, 8, 81, LAMP)
d.set(28, 9, 81, slab("trim"))
d.clear(28, 5, 80, 28, 5, 80)

# ================================================================================================ Stair turrets on the block, drum and dome

for z1 in (18, 47):                                                   # At the corners of the roof, four small domes round the great one
    x1 = 28
    zz1, zz2 = (21, 27) if z1 == 18 else (46, 52)
    for x in range(28, 35):
        for z in range(zz1, zz2 + 1):
            edge = x in (28, 34) or z in (zz1, zz2)
            if far(x, z) < 14.9 and not (29 <= x <= 33 and zz1 < z < zz2):
                continue
            if edge or far(x, z) < 14.9:
                d.box(x, R + 1, z, x, R + 8, z, "accent" if (x in (28, 34)) and (z in (zz1, zz2)) else "wall")
            else:
                d.set(x, R + 8, z, "trim")
    mz = (zz1 + zz2) // 2
    for x, side in ((28, "west"),):
        window(side, x, mz - 1, mz + 1, R + 3, R + 6)
    window("north" if z1 == 18 else "south", zz1 if z1 == 18 else zz2, 30, 32, R + 3, R + 6)
    for x in range(27, 36):
        for z in range(zz1 - 1, zz2 + 2):
            if (x in (27, 35) or z in (zz1 - 1, zz2 + 1)) and far(x, z) > 15.2:
                s = "east" if x == 27 else "west" if x == 35 else "south" if z == zz1 - 1 else "north"
                d.set(x, R + 8, z, stairs("trim", s, True))
                d.set(x, R + 9, z, slab("trim"))
    for x in range(27, 36):
        for z in range(zz1 - 1, zz2 + 2):
            for up in range(0, 6):
                q = math.hypot(x - 31, z - mz)
                shell = ((q / 3.7) ** 2 + (up / 4.7) ** 2)
                if shell <= 1 and (((q + 1) / 3.7) ** 2 + (up / 4.7) ** 2 > 1 or (q / 3.7) ** 2 + ((up + 1) / 4.7) ** 2 > 1):
                    d.set(x, R + 9 + up, z, "roof")
    d.box(31, R + 14, mz, 31, R + 15, mz, "trim_wall")
    d.set(31, R + 14, mz, "trim")
    d.set(31, R + 16, mz, "lightning_rod[facing=up]")

d.mirror("x")

# ================================================================================================ The drum, the dome and its lantern

DRUM, TALL = 13.0, 17                                                 # Radius and height of the dome, which starts on layer 42
RISE = 42


def shell(h):
    """Outer radius of the dome, h layers up."""
    return DRUM * math.sqrt(max(0, 1 - (h / (TALL + 0.35)) ** 2))


def rib(x, z, count, width):
    """Is this place on one of `count` spokes, `width` blocks wide? One of them always points south, between blocks."""
    step = 360 / count
    off = (bearing(x, z) + step / 2) % step - step / 2
    return abs(math.radians(off)) * far(x, z) <= width / 2 + 0.01


ring(-1, 15.4, R, R, "paving")
ring(11.4, 12.45, R + 1, RISE - 1, lambda x, y, z: "foundation" if y == R + 1 else "accent" if rib(x, z, 16, 1.6) else "wall")
for x in range(28, 60):
    for z in range(20, 54):
        if 11.4 < far(x, z) <= 12.45 and not rib(x, z, 16, 2.6):
            d.box(x, R + 3, z, x, 32, z, GLASS)
ring(12.4, 14.45, 36, 36, "trim")
ring(11.4, 14.45, 37, 37, "trim")
ring(14.45, 15.45, 37, 37, slab("trim", True))
ring(13.4, 14.45, 38, 38, lambda x, y, z: "trim" if rib(x, z, 16, 1.3) else "trim_wall")
ring(13.4, 14.45, R + 1, 35, lambda x, y, z: ("trim" if y in (R + 1, 35) else "trim_wall") if rib(x, z, 16, 1.3) and abs(abs(x - CX) - abs(z - CZ)) > 2 else None)
ring(12.4, 14.45, 35, 35, lambda x, y, z: slab("trim", True) if d.get(x, y, z) is None else None)
ring(12.4, 13.45, 38, RISE - 1, lambda x, y, z: "accent" if rib(x, z, 16, 1.6) else None)            # The attic of the drum
for x in range(28, 60):
    for z in range(20, 54):
        if 11.4 < far(x, z) <= 12.45 and not rib(x, z, 16, 3.4):
            d.box(x, 39, z, x, 40, z, GLASS)
ring(12.4, 13.45, RISE - 1, RISE - 1, "trim")
ring(13.45, 14.3, RISE - 1, RISE - 1, slab("trim", True))

for h in range(0, TALL + 1):
    y = RISE + h
    outer, above = shell(h), shell(h + 1) if h < TALL else 0
    for x in range(28, 60):
        for z in range(20, 54):
            q = far(x, z)
            if q <= outer + 0.05 and (q > outer - 1.05 or q > above - 0.35):
                if h == 0 or h in (7, 13):
                    block = "trim"
                elif rib(x, z, 16, 1.5):
                    block = "trim"
                elif h in (2, 3, 4, 5, 9, 10, 11) and not rib(x, z, 16, 3.2):
                    block = "glass"
                else:
                    block = "roof"
                d.set(x, y, z, block)
            elif outer < q <= outer + 1.05 and h < 12 and rib(x, z, 8, 1.5):
                d.set(x, y, z, "trim")
LAN = RISE + TALL                                                     # The floor of the lantern
ring(-1, 5.6, LAN, LAN, "trim")
ring(4.6, 5.6, LAN + 1, LAN + 1, "trim_wall")
ring(5.6, 6.3, LAN, LAN, slab("trim", True))
ring(2.6, 3.7, LAN + 1, LAN + 7, lambda x, y, z: "accent" if rib(x, z, 8, 1.3) else None)
ring(2.6, 4.7, LAN + 7, LAN + 7, "trim")
ring(-1, 3.7, LAN + 7, LAN + 7, "trim")
ring(4.7, 5.5, LAN + 7, LAN + 7, slab("trim", True))
for h in range(0, 7):
    q0, q1 = 4.1 * math.sqrt(max(0, 1 - (h / 6.3) ** 2)), 4.1 * math.sqrt(max(0, 1 - ((h + 1) / 6.3) ** 2)) if h < 6 else 0
    ring(max(-1, min(q0 - 1.05, q1 - 0.35)), q0, LAN + 8 + h, LAN + 8 + h, "roof")
top = LAN + 14
d.box(43, top, 36, 44, top + 1, 37, "trim")


def herald(x, y, z):
    """The figure on the dome: a gilded woman with a lamp held high. She takes up two blocks by two at the foot."""
    d.box(x, y, z, x + 1, y + 2, z + 1, GOLD)
    d.box(x - 1, y + 3, z, x + 2, y + 3, z, GOLD)
    d.box(x, y + 3, z, x + 1, y + 4, z + 1, GOLD)
    d.set(x - 1, y + 4, z, GOLD)
    d.set(x - 1, y + 5, z, GOLD)
    d.set(x - 1, y + 6, z, LAMP)
    d.box(x, y + 5, z, x + 1, y + 5, z, GOLD)
    d.set(x + 2, y + 2, z, GOLD)
    d.box(x, y, z + 2, x + 1, y, z + 2, "waxed_cut_copper_stairs[facing=north,half=bottom]")


herald(43, top + 2, 36)

# ================================================================================================ Inside the dome: two ramps, a crow's nest, and the way down to the chamber

NEST = 53                                                             # The upper platform
ring(-1, 11.45, R, R, lambda x, y, z: "paving" if rib(x, z, 16, 1.4) else "paving_2" if far(x, z) > 7.6 else "trim")
WELL = 5.4                                                            # The eye over the chamber
for x in range(37, 51):
    for z in range(29, 45):
        if far(x, z) <= WELL:
            d.clear(x, R, z, x, R, z)
ring(WELL, WELL + 1.0, R + 1, R + 1, lambda x, y, z: "trim" if rib(x, z, 8, 1.3) else "trim_wall")


def dome_room(y):
    """Free radius inside the drum and dome at this layer."""
    return 11.4 if y < RISE else shell(y - RISE) - 1.1


# The crow's nest: a floor under the crown of the dome, painted below as a sun in a night sky for those in the chamber


def sky(x, y, z):
    q, b = far(x, z), bearing(x, z)
    if q < 2.2:
        return GOLD
    if q < 4.6 and rib(x, z, 8, 1.5):
        return "yellow_concrete"
    if rib(x, z, 16, 1.2) and 5.6 < q < 6.7:
        return GOLD
    return "blue_concrete" if q < 7.4 else "light_blue_concrete"


ring(-1, dome_room(NEST) + 0.3, NEST, NEST, sky)
TURNS, STEPS = 1.3, 2 * (NEST - R)                                    # Half a block at a time
for start in (0, 180):
    for x in range(30, 58):
        for z in range(23, 51):
            q = far(x, z)
            turn = ((bearing(x, z) - start) % 360) / 360
            while turn <= TURNS:
                step = min(STEPS, max(0, math.floor(turn / TURNS * (STEPS + 1))))
                feet = R + 1 + step / 2                               # Where one stands here
                wide = dome_room(math.ceil(feet) + 2)
                edge = wide - 2.4
                if edge < q <= dome_room(math.floor(feet)) + 0.35 and step:
                    y = math.floor(feet)
                    if NEST - 4 < feet < NEST + 1:                     # Headroom through the floor of the crow's nest
                        d.clear(x, NEST, z, x, NEST, z)
                    if step % 2:
                        d.set(x, y, z, "smooth_quartz_slab[type=bottom]")
                    d.set(x, y - 1, z, "smooth_quartz")
                elif edge - 1 < q <= edge and step > 1:
                    y = math.floor(feet)
                    d.set(x, y - 1, z, "smooth_quartz")
                    d.set(x, y, z, BARS)
                    d.set(x, math.floor(feet + 0.5), z, BARS)
                    if NEST - 4 < feet < NEST:
                        d.set(x, NEST + 1, z, BARS)
                turn += 1
d.flight(41, NEST + 1, 36, "east", LAN - NEST, 2, material="smooth_quartz", under="smooth_quartz")
d.box(41, NEST + 1, 35, 44, NEST + 1, 35, BARS)
for z in (36, 37):                                                    # Telescopes at the slits of the crown
    d.set(38, NEST + 1, z, "wood_fence")
d.set(38, NEST + 2, 36, "lightning_rod[facing=west]")
d.set(38, NEST + 1, 37, None)
d.clear(38, NEST + 1, 37, 38, NEST + 1, 37)
d.loot(48, NEST + 1, 38, "treasure", "west")
ring(1.0, 2.6, LAN + 6, LAN + 6, lambda x, y, z: LAMP if (x, z) in ((42, 36), (45, 37)) else None)
E = "x"
d.box(43, LAN + 5, 36, 44, LAN + 6, 37, "copper_block")
d.set(43, LAN + 4, 36, "bell[attachment=ceiling,facing=north]")

# ================================================================================================ The chamber

GREEN = "green_wool"
SEAT = "green_wool"
PANEL, POSTS = "oak_planks", "stripped_dark_oak_log[axis=y]"
WOOD = "wood"
OAK = "oak"
ROUND = 13.6


def outward(x, z):
    """The side that points most directly away from the middle."""
    dx, dz = x - CX, z - CZ
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")


def in_turret(x, z):
    a, b = abs(x - CX), abs(z - CZ)
    return a >= 9.5 and b >= 9.5


for x in range(29, 59):
    for z in range(22, 52):
        if far(x, z) > ROUND:
            for y in range(1, 24):
                d.set(x, y, z, "wall" if not in_turret(x, z) else None)
        else:
            d.clear(x, 1, z, x, 23, z)


def bank(x, z):
    """What the horseshoe holds here: its kind and the layer of its floor. The rows follow an octagon."""
    a, b, turn = abs(x - CX), abs(z - CZ), abs(bearing(x, z))
    m = max(a, b, a + b - 5.5)
    if m < 5:
        return "well", P
    if a < 2 and z > CZ or b < 1:
        return "way", P
    if turn > 128:
        return "well", P
    band = int(m - 5.5)
    level = P + min(3, band // 2)
    if band == 8:
        return "back", P + 3
    if a - b in (0, 1) and z > CZ or z < CZ and b == 5.5:
        return "steps" if band % 2 and band < 7 else "aisle", level
    if a < 3 and z > CZ or b < 2:
        return "wing", level
    return ("desk", "seat")[band % 2], level


for x in range(29, 59):
    for z in range(22, 52):
        q = far(x, z)
        if q > ROUND:
            continue
        kind, level = bank(x, z)
        star = q < 4.9 and rib(x, z, 8, 1.1 + (4.6 - q) * 0.5)
        ground = ("polished_blackstone" if star else "smooth_quartz") if kind == "well" and q < 6.5 else "red_wool" if kind == "way" else PANEL if kind != "well" else "smooth_quartz"
        d.set(x, P, z, ground)
        if level > P:
            d.box(x, P + 1, z, x, level, z, PANEL)
            if kind in ("aisle", "steps"):
                d.set(x, level, z, GREEN)
        inward = opposite(outward(x, z))
        if kind == "desk":
            d.set(x, level + 1, z, stairs(OAK, inward, True))
            pick = rnd.random()
            if pick < 0.42:
                d.set(x, level + 2, z, "white_carpet" if pick < 0.16 else "wood_pressure_plate" if pick < 0.2 else "red_candle[candles=1,lit=false]" if pick < 0.23 else "polished_blackstone_button[face=floor,facing=north,powered=false]")
        elif kind == "seat":
            d.set(x, level + 1, z, stairs(SEAT, outward(x, z)))
        elif kind == "steps":
            d.set(x, level + 1, z, slab(OAK))
        elif kind in ("wing", "end"):
            d.set(x, level + 1, z, PANEL)
            d.set(x, level + 2, z, slab("dark_oak"))

# ---- The round wall: panelling, then the gallery, then plaster and pilasters up to a coffered ceiling

def lining(x, y, z):
    spoke = rib(x, z, 24, 1.3)
    if y < 13:
        return POSTS if spoke and y != 11 else GOLD if spoke else "stripped_oak_log[axis=y]" if y == 11 else PANEL
    if y == 13:
        return "stripped_dark_oak_log[axis=x]"
    return "smooth_quartz" if spoke else "light_blue_terracotta" if y < 15 else "white_concrete"


for x in range(29, 59):
    for z in range(22, 52):
        if ROUND < far(x, z) <= ROUND + 1.45 and not in_turret(x, z):
            d.box(x, 7, z, x, 23, z, lining)


def panel_turrets():
    """Carries the panelling round the corners that stick into the room, and into the lobbies behind the gallery."""
    for x in range(28, 60):
        for z in range(21, 53):
            for y in range(7, 24):
                if d.get(x, y, z) == "wall" and any(28 < x + a < 59 and 21 < z + b < 52 and not in_turret(x + a, z + b) and d.get(x + a, y, z + b) is None for a, b in SIDES.values()):
                    d.set(x, y, z, lining)


GALLERY = 10.0
NORTH = 148                                                           # The gallery ends where the wall behind the chair begins
for x in range(29, 59):
    for z in range(22, 52):
        q, b = far(x, z), abs(bearing(x, z))
        if q > ROUND or b > NORTH:
            continue
        if q > GALLERY:
            d.set(x, U, z, PANEL)
            if q <= GALLERY + 1:
                d.set(x, U, z, "stripped_dark_oak_log[axis=x]")
                d.set(x, U + 1, z, "gold_block" if rib(x, z, 24, 1.2) else PANEL)
                d.set(x, U + 2, z, slab("dark_oak"))
            elif q > ROUND - 1.35 and not rib(x, z, 8, 3) and not (abs(abs(x - CX) - 8.5) < 1.1 and abs(z - CZ) > 9):
                d.set(x, U + 1, z, stairs(SEAT, outward(x, z)))
ring(12.4, ROUND, 22, 22, "smooth_quartz")
ring(6.4, ROUND, 23, 23, lambda x, y, z: "stripped_dark_oak_log[axis=x]" if rib(x, z, 24, 1.1) or far(x, z) < 7.4 else "gold_block" if 9 < far(x, z) < 10 else "white_concrete")
ring(5.4, 6.5, 23, 23, "gold_block")
for i in range(12):                                                   # Slim columns from the back benches to the ceiling
    angle = math.radians(-150 + 300 * i / 11)
    x, z = round(CX + 10.6 * math.sin(angle)), round(CZ + 10.6 * math.cos(angle))
    foot = max(y for y in range(P, 13) if (x, y, z) in d.blocks and y < U)
    d.box(x, P + 1, z, x, 22, z, POSTS)
    for y in (U + 1, 21):
        d.set(x, y, z, "gold_block")
ring(5.15, 6.05, 17, 17, lambda x, y, z: LAMP if (x + z) % 2 else "cut_copper_slab[type=top]")   # The chandelier, a crown of lamps
for x, z in ((38, 34), (38, 39), (49, 34), (49, 39), (41, 31), (46, 31), (41, 42), (46, 42)):
    d.box(x, 18, z, x, 22, z, "iron_chain[axis=y]")
    d.set(x, 17, z, "copper_block")

# ---- The north side: the wall with the golden tree, the chair, the clerks, the board with the last vote
for x in range(35, 53):
    for z in range(22, 25):
        if far(x, z) <= ROUND + 1.45:
            d.box(x, P, z, x, P, z, "dark_oak_planks")
            d.box(x, P + 1, z, x, 23, z, lambda x, y, z: POSTS if x in (35, 39, 48, 52) else PANEL if y < 13 else "stripped_dark_oak_log[axis=x]" if y == 13 else "white_concrete" if x in (36, 37, 38, 49, 50, 51) else "green_concrete")
TREE = ("....##....", "..######..", ".########.", "##########", "##########", ".###||###.", "...#||#...", "....||....", "...||||...")
for row, line in enumerate(TREE):
    for i, dot in enumerate(line):
        if dot != ".":
            d.set(39 + i, 22 - row, 25, GOLD if dot == "#" and (i * 3 + row * 5) % 7 else "raw_gold_block" if dot == "#" else "copper_block")
votes = ["lime_concrete"] * 23 + ["red_concrete"] * 22
for i in range(45):
    x = (36, 37, 38, 49, 50, 51)[i % 6] if False else None
for i, colour in enumerate(votes):
    column, layer = divmod(i, 8)
    x = (36, 37, 38, 49, 50, 51)[column]
    d.set(x, 14 + layer, 24, colour)
d.set(51, 19, 24, "black_concrete")
d.box(40, P + 1, 25, 47, P + 2, 28, PANEL)                             # The dais
d.box(40, P + 2, 25, 47, P + 2, 28, "red_wool")
for z in range(25, 29):
    d.set(39, P + 1, z, stairs("dark_oak", "east"))
    d.set(48, P + 1, z, stairs("dark_oak", "west"))
d.box(41, P + 3, 28, 46, P + 3, 28, stairs("dark_oak", "south", True))
d.set(43, P + 4, 28, "lectern[facing=north]")
d.set(45, P + 4, 28, "brown_candle[candles=2,lit=false]")
for x in (43, 44):                                                     # The chair, wide as a bed, under its canopy
    d.set(x, P + 3, 25, stairs(SEAT, "north"))
    d.set(x, P + 7, 26, slab("dark_oak", True))
for x in (42, 45):
    d.box(x, P + 3, 25, x, P + 7, 25, POSTS)
    d.set(x, P + 3, 26, stairs("dark_oak", "north"))
    d.set(x, P + 8, 25, GOLD)
d.box(43, P + 4, 25, 44, P + 6, 25, SEAT)
d.box(43, P + 7, 25, 44, P + 7, 25, PANEL)
for x in (41, 46):
    d.box(x, P + 3, 26, x, P + 5, 26, "dark_oak_fence")
    d.set(x, P + 6, 26, LAMP)
d.box(41, P + 1, 30, 46, P + 1, 30, stairs("dark_oak", "south", True))  # Clerks
for x in (41, 43, 45):
    d.set(x, P + 2, 30, "white_carpet" if x != 43 else "wood_pressure_plate")
for x in (42, 45):
    d.set(x, P + 1, 29, stairs(SEAT, "north"))
d.box(43, P + 1, 35, 44, P + 1, 38, "dark_oak_planks")                  # The table, with the mace left lying on it
d.set(43, P + 2, 36, "lightning_rod[facing=south]")
d.set(43, P + 2, 37, "lightning_rod[facing=south]")
d.set(44, P + 2, 35, "bookshelf")
d.set(44, P + 2, 38, "white_carpet")
d.set(43, P + 2, 38, "lectern[facing=south]")

# ---- Ways in: from the hall, from the bridges, and two small doors for the officers of the house
opening(42, 50, 45, 53, P, 5)
d.box(42, P, 50, 45, P, 53, "red_wool")
d.box(41, P + 1, 51, 41, P + 6, 51, POSTS)
d.box(46, P + 1, 51, 46, P + 6, 51, POSTS)
for x, s in ((42, "west"), (45, "east")):
    for z in (50, 51, 52, 53):
        d.set(x, P + 5, z, stairs("dark_oak", s, True))
for x1, x2 in ((28, 30), (57, 59)):
    d.clear(x1, P + 1, 36, x2, P + 4, 37)
    d.box(x1, P, 36, x2, P, 37, "red_wool")
for x1 in (37, 49):
    d.clear(x1, P + 1, 21, x1 + 1, P + 3, 24)
    d.box(x1, P, 21, x1 + 1, P, 25, "dark_oak_planks")
    d.door(x1, P + 1, 21, "south", "dark_oak", "right")
    d.door(x1 + 1, P + 1, 21, "south", "dark_oak", "left")

# ================================================================================================ Four stairs in the corners of the block, each round an old cage lift


def turret_stair(x, z, main, levels):
    """A stair round a cage, inside 5 x 5 blocks from x, z. The landings lie on the `main` side, always the same one."""
    def cell(i, row):
        return x + i, z + (4 - row if main == "south" else row)
    up_first, up_last = opposite(main), main                           # Away from the landing, then back to it
    across = "east" if x < CX else "west"
    order = (lambda i: i) if x < CX else (lambda i: 4 - i)
    d.clear(x, 1, z, x + 4, levels[-1], z + 4)
    d.box(x, 0, z, x + 4, 0, z + 4, "paving_2")
    for level in levels:
        for i in range(5):
            cx, cz = cell(i, 0)
            d.set(cx, level, cz, "trim")

    def step(i, row, y, facing):
        cx, cz = cell(order(i), row)
        d.set(cx, y, cz, stairs("trim", facing) if facing else "trim")
        if y > 1:
            d.set(cx, y - 1, cz, "trim" if facing is None else stairs("trim", opposite(facing), True)) if facing else None
    for low, high in zip(levels, levels[1:]):
        rise = high - low
        for row in (1, 2, 3):
            step(0, row, low + row, up_first)
        middle = rise - 6                                              # A step more or less on the half landing
        for i in range(0, 5):
            y = low + 3 + (1 if middle > 0 and i > 2 else 0)
            step(i, 4, y, across if middle > 0 and i == 3 else None)
        first = low + 3 + max(0, middle)
        climb = high - first
        for n, row in enumerate((3, 2, 1)):
            skip = 3 - climb
            if n < skip:
                step(4, row, first, None)
            else:
                step(4, row, first + n - skip + 1, up_last)
    for y in range(1, levels[-1] + 4):
        for i in (1, 2, 3):
            for row in (1, 2, 3):
                cx, cz = cell(i, row)
                if i != 2 and row != 2:
                    d.set(cx, y, cz, "accent")
                elif (i, row) != (2, 2):
                    d.set(cx, y, cz, "copper_bars")
    cx, cz = cell(2, 2)
    d.box(cx, 0, cz, cx, 0, cz, "foundation")
    stop = {29: {22: 14, 47: 7}, 54: {22: 1, 47: 20}}[x][z]
    d.box(cx, stop + 3, cz, cx, levels[-1] + 3, cz, "iron_chain[axis=y]")
    d.set(cx, stop, cz, "copper_grate")
    d.set(cx, stop + 2, cz, "copper_grate")
    d.box(cx, levels[-1] + 4, cz, cx, levels[-1] + 4, cz, "copper_block")


d.box(29, 1, 21, 58, 23, 21, "wall")
d.box(29, 1, 52, 58, 23, 52, "wall")
opening(42, 52, 45, 52, P, 5)
for x1 in (37, 49):
    opening(x1, 21, x1 + 1, 21, P, 2)
    d.door(x1, P + 1, 21, "south", "dark_oak", "right")
    d.door(x1 + 1, P + 1, 21, "south", "dark_oak", "left")
for x in (29, 54):
    for z, main in ((22, "north"), (47, "south")):
        wx = 34 if x == 29 else 53
        wz = 27 if z == 22 else 46
        d.box(wx, 1, z - 1, wx, 23, z + 5, "wall")
        d.box(x, 1, wz, x + 4, 23, wz, "wall")
        turret_stair(x, z, main, (G, P, U, A, R))
        back = 21 if main == "north" else 52
        row = z if main == "north" else z + 4
        for level in (G, P, U) + (A,):                                 # To the lobby in the north, to the hall in the south
            d.clear(x + 2, level + 1, back if main == "north" else 52, x + 2, level + 3, back if main == "north" else 53)
            d.set(x + 2, level + 3, back, slab("trim", True))
            d.set(x + 2, level, back, "trim")
            d.set(x + 2, level, 53, "trim") if main == "south" else None
        d.clear(wx, R + 1, row, wx, R + 2, row)
        side = "east" if x == 29 else "west"
        d.door(wx, R + 1, row, side)
        # Up to the galleries
        step = 1 if x == 29 else -1
        for level, high in ((U, 4), (A, 3)):
            for i in range(0, 5):
                for r in range(0, 5):
                    px, pz = wx + step * i, row + (r if main == "north" else -r)
                    if far(px, pz) > ROUND - 0.2 and (r < 2 or i > 0) and (i == 0 or r < 4) and (i or r == 0):
                        d.clear(px, level + 1, pz, px, level + high, pz)
                        d.set(px, level, pz, "dark_oak_planks")

# ================================================================================================ Furniture

def lamp(x, z, floor, height=4):
    d.set(x, floor + height, z, LAMP)


def hanging(x, z, top, drop=2, block=LAMP):
    """A lamp on a chain from the ceiling, which is layer `top`."""
    d.box(x, top - drop, z, x, top - 1, z, "iron_chain[axis=y]")
    d.set(x, top - drop - 1, z, block)


def crown(x, z, top, drop=2, block="copper_block"):
    """A chandelier with four arms."""
    hanging(x, z, top, drop, block)
    for dx, dz in SIDES.values():
        d.set(x + dx, top - drop - 1, z + dz, LAMP)


def seat(x, y, z, facing, material="wood"):
    """A chair or part of a sofa. The sitter looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def row(x1, z1, x2, z2, y, block):
    d.box(x1, y, z1, x2, y, z2, block)


def desk(x1, z1, x2, z2, y, facing="south", material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, True))


def screen(x, y, z, facing):
    across = facing in ("north", "south")
    d.set(x, y, z, "black_stained_glass_pane[east=%s,north=%s,south=%s,west=%s]" % tuple(str(v).lower() for v in (across, not across, not across, across)))


def table(x, y, z, cloth=None):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, cloth or "wood_pressure_plate")


def plant(x, y, z, kind="fern"):
    d.set(x, y, z, "potted_" + kind)


def tub(x, y, z, leaves="flowering_azalea"):
    d.set(x, y, z, "composter")
    d.set(x, y + 1, z, leaves)


def cans(x, y, z, facing, colour="white", n=2):
    """A shelf on the wall with something on it."""
    d.set(x, y, z, f"wood_trapdoor[facing={facing},half=top,open=false]")
    d.set(x, y + 1, z, f"{colour}_candle[candles={n},lit=false]")


def mixed(*blocks):
    """Fills a rack from a list in a fixed but irregular order."""
    return lambda x, y, z: blocks[(x * 7 + y * 5 + z * 3 + x * z + y * z) % len(blocks)]


BOOKS = mixed("bookshelf", "bookshelf", "bookshelf", "chiseled_bookshelf[facing=south]", "bookshelf", "bookshelf")
FILES = mixed("barrel[facing=up]", "bookshelf", "barrel[facing=south]", "stripped_birch_log[axis=y]", "bookshelf", "birch_planks", "barrel[facing=up]")


def inlay(x1, z1, x2, z2, floor, main, border=None, wide=1):
    """A carpet or a pattern let into the floor."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = min(x - x1, x2 - x, z - z1, z2 - z) < wide
            d.set(x, floor, z, border if border and edge else main)


def chequer(x1, z1, x2, z2, floor, one=WHITE, two="gray_concrete"):
    d.box(x1, floor, z1, x2, floor, z2, lambda x, y, z: one if (x + z) % 2 else two)


def line(x1, z1, x2, z2, floor, top, block, dado=None, high=1):
    """Dresses the outer walls of a room from inside, leaving windows and doors deep in their reveals."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for side, on in (("west", x == x1), ("east", x == x2), ("north", z == z1), ("south", z == z2)):
                if on:
                    dx, dz = SIDES[side]
                    for y in range(floor + 1, top):
                        behind = d.get(x + dx, y, z + dz)
                        if behind in ("wall", "accent", "trim"):
                            d.set(x, y, z, dado if dado and y <= floor + high else block)


def partition(x1, z1, x2, z2, floor, top, block, dado=None):
    d.box(x1, floor + 1, z1, x2, top - 1, z2, lambda x, y, z: dado if dado and y == floor + 1 else block)


def way(x, z, floor, facing, wide=1, material="wood", open=False, high=2):
    """A door, or a pair, cut through whatever is there; walls two or three thick are opened up behind it."""
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    for i in range(wide):
        for step in (-1, 0, 1):                                       # Whatever lines the walls on either side has to go as well
            px, pz = x + dx * i + step * dz, z + dz * i + step * dx
            d.clear(px, floor + 1, pz, px, floor + high, pz)
        left = (i == 0) == (facing in ("north", "east"))
        if material:
            d.door(x + dx * i, floor + 1, z + dz * i, facing, material, "left" if left or wide == 1 else "right", open)


# ================================================================================================ Circulation

HALL_W, HALL_E = 27, 60                                                # Walls between the hall and the great stairs
for y1, y2 in ((1, 18),):
    d.box(HALL_W, 1, 54, HALL_W, 23, 62, "wall")
    d.box(HALL_E, 1, 54, HALL_E, 23, 62, "wall")


def great_stair(x1):
    """The stair in each front corner: from the ground to the attic, round an open well."""
    x2 = x1 + 7
    d.clear(x1, 1, 54, x2, 21, 62)
    for level, first in ((G, 54), (P, 59), (U, 59), (A, 60)):
        d.box(x1, level, first, x2, level, 62, "trim" if level else "paving_2")
        d.box(x1, level, 60, x2, level, 61, "red_wool" if level == P else "trim" if level else "paving")
    for low, rise, one in ((G, 6, 3), (P, 7, 4), (U, 6, 3)):
        d.flight(x1, low + 1, 59, "north", one, 3, "trim", "trim")
        half = low + one
        d.box(x1, half, 54, x2, half, 59 - one, "trim")
        d.flight(x2, half + 1, 60 - one, "south", rise - one, 3, "trim", "trim")
        for i in range(one):                                          # Banisters on the well side
            d.set(x1 + 3, low + 1 + i, 59 - i, "trim_wall")
            d.set(x1 + 3, low + i, 59 - i, "trim") if i else None
        for i in range(rise - one):
            d.set(x2 - 3, half + 1 + i, 60 - one + i, "trim_wall")
            d.set(x2 - 3, half + i, 60 - one + i, "trim")
        d.box(x1 + 3, half + 1, 59 - one, x1 + 4, half + 1, 59 - one, "trim_wall")
    for level, first in ((P, 59), (U, 59), (A, 60)):
        d.set(x1 + 3, level + 1, first, "trim_wall")
        d.set(x1 + 4, level + 1, first, "trim_wall")
    d.box(x1, A + 1, 60, x1 + 2, A + 1, 60, "trim_wall")
    crown(x1 + 3, 57, 26, 6)
    d.set(x1 + 4, 19, 57, None)


great_stair(19)
great_stair(61)
for x1, x2, hall, inner in ((18, 17, 27, 1), (69, 70, 60, -1)):
    for level in (G, P, U, A):
        wide = 3
        if level < A:
            d.clear(hall, level + 1, 60, hall, level + wide, 61)
            for y in (level + wide + 1,):
                d.box(hall, y, 60, hall, y, 61, "trim")
            d.box(hall, level, 60, hall, level, 61, "trim")
        d.box(x1, level, 60, x1, level, 61, "trim")
        way(x1, 60, level, "west" if x1 == 18 else "east", 2)
        d.box(x1, level + 3, 60, x1, level + 3, 61, "trim")
    door = 22 if x1 == 18 else 64
    d.box(door, 1, 53, door + 1, 4, 53, GLASS)
    way(door, 53, G, "north", 2)

# ---- The division bridges across the courts

for x1, x2, hue in ((17, 27, "green"), (60, 70, "red")):
    d.box(x1, P, 34, x2, P, 39, "trim")
    d.box(x1, P, 35, x2, P, 38, hue + "_wool")
    d.clear(x1, P + 1, 34, x2, 12, 39)
    for z, out in ((34, "north"), (39, "south")):
        d.box(x1, P + 1, z, x2, P + 6, z, "wall")
        dz = SIDES[out][1]
        for i, x in enumerate(range(x1, x2 + 1)):
            if i % 4 == 1:
                d.box(x, P + 1, z, x, P + 5, z, "accent")
                d.set(x, P - 1, z, stairs("trim", "west" if i < 5 else "east", True)) if i in (1, 9) else None
            elif 1 < i < 9:
                d.box(x, P + 2, z, x, P + 4, z, GLASS)
            d.set(x, P + 6, z, "trim")
            d.set(x, P, z + dz, stairs("trim", opposite(out), True))
            d.set(x, P + 6, z + dz, slab("trim", True))
    for i in range(3):
        d.box(x1, P + 7 + i, 33 + i, x2, P + 7 + i, 33 + i, stairs("roof", "south"))
        d.box(x1, P + 7 + i, 40 - i, x2, P + 7 + i, 40 - i, stairs("roof", "north"))
    for x in range(x1, x2 + 1):
        for z in (36, 37):
            d.set(x, P + 9, z, "glass" if (x - x1) % 4 != 1 else "roof")
    far_wall = 16 if x1 == 17 else 71
    d.clear(far_wall, P + 1, 36, far_wall, P + 4, 37)
    d.box(far_wall, P + 4, 35, far_wall, P + 4, 38, "trim")
    d.box(far_wall, P + 1, 35, far_wall, P + 3, 35, "wall")
    d.box(far_wall, P + 1, 38, far_wall, P + 4, 38, "wall")
    d.box(far_wall, P, 36, far_wall, P, 37, "trim")
    mid = (x1 + x2) // 2
    for x in (mid - 3, mid + 3):                                      # Tellers' desks and their tally
        desk(x, 35, x, 35, P + 1, "north")
        d.set(x, P + 2, 35, "lectern[facing=south]" if x < mid else "wood_pressure_plate")
        seat(x + 1, P + 1, 35, "west", hue + "_wool")
    d.box(mid - 1, P + 1, 38, mid + 1, P + 1, 38, stairs(hue + "_wool", "south"))
    for x in range(x1 + 1, x2, 4):                                    # Arches below, down to the court
        pass
    for x in (x1 + 3, x2 - 3):
        for z in (34, 39):
            d.box(x, 1, z, x, P - 1, z, "accent")
            d.set(x, 1, z, "foundation")
            d.set(x - 1, P - 1, z, stairs("trim", "east", True))
            d.set(x + 1, P - 1, z, stairs("trim", "west", True))
    hanging(mid, 36, P + 9, 1)

# ================================================================================================ Ground floor

# ---- The records vault under the chamber: a ring of shelves round a strongroom

ring(-1, ROUND, 0, 0, lambda x, y, z: "polished_blackstone" if far(x, z) > 10.4 and rib(x, z, 16, 1.3) else "smooth_stone" if far(x, z) > 10.4 else "red_wool" if far(x, z) < 3.2 else "polished_blackstone" if rib(x, z, 8, 1.2) else "white_concrete")
ring(8.4, 10.4, 1, 5, lambda x, y, z: "polished_deepslate" if far(x, z) > 9.4 else "iron_block" if y in (1, 5) or rib(x, z, 16, 1.2) else "light_gray_concrete")
for x in range(29, 59):
    for z in range(22, 52):
        q = far(x, z)
        if 12.5 < q <= ROUND and not rib(x, z, 4, 5.5) and not in_turret(x, z):
            d.box(x, 1, z, x, 4 if (x + z) % 5 else 3, z, FILES)
        elif 11 < q <= 12 and rib(x, z, 16, 1.0) and rib(x, z, 8, 1.0) is False and False:
            pass
for angle in range(0, 360, 45):
    x, z = CX + 11.5 * math.sin(math.radians(angle + 22.5)), CZ + 11.5 * math.cos(math.radians(angle + 22.5))
    d.set(round(x), 5, round(z), LAMP)
opening(42, 45, 45, 47, 0, 4)                                          # The great door, swung open to the right
d.box(42, 0, 45, 45, 0, 47, "iron_block")
for x, s in ((42, "west"), (45, "east")):
    for z in (45, 46):
        d.set(x, 4, z, stairs("polished_deepslate", s, True))
for z in range(46, 51):
    for y in range(1, 5):
        q = math.hypot(z - 48, y - 2.5)
        if q < 2.6 and z != 46:
            d.set(47, y, z, "copper_block" if q < 1 else "iron_block")
d.set(46, 2, 48, "grindstone[face=wall,facing=west]")
d.set(46, 3, 48, "lightning_rod[facing=west]")
for x in range(35, 53):                                               # Inside: bars across the back, boxes round the wall, and the founding charter in glass
    for z in range(28, 46):
        q = far(x, z)
        if 7.3 < q <= 8.4 and not (abs(x - CX) < 3 and z > CZ):
            d.box(x, 1, z, x, 3, z, mixed("barrel[facing=up]", "iron_block", "barrel[facing=south]", "dropper[facing=south]", "chiseled_bookshelf[facing=south]", "light_gray_shulker_box"))
for x in (39, 48):
    for z in (32, 41):
        d.box(x, 1, z, x, 5, z, "polished_deepslate")
for x in range(37, 51):
    if far(x, 32) < 7.3 and x not in (39, 48):
        d.box(x, 1, 32, x, 5, 32, BARS)
d.clear(43, 1, 32, 44, 2, 32)
d.box(43, 1, 36, 44, 1, 37, "polished_blackstone")
d.set(43, 2, 36, "lectern[facing=south]")
d.set(44, 2, 36, "lectern[facing=south]")
d.box(43, 2, 37, 44, 2, 37, "glass")
d.box(43, 3, 36, 44, 3, 37, "glass")
d.box(43, 5, 36, 44, 5, 37, LAMP)
d.loot(43, 1, 30, "treasure", "south")
d.loot(44, 1, 30, "treasure", "south")
d.box(41, 1, 30, 41, 2, 30, GOLD)
d.set(46, 1, 30, GOLD)
d.set(46, 1, 31, "raw_gold_block")
d.loot(40, 1, 38, "books", "east")
for x, z in ((38, 26), (50, 46)):                                      # Step ladders and boxes left in the ring
    d.set(x, 1, z, "wood_stairs[facing=west,half=bottom]")
# Ways to the ring
opening(43, 50, 44, 53, 0, 3)
opening(43, 21, 44, 23, 0, 3)
for x1, x2 in ((28, 30), (57, 59)):
    opening(x1, 36, x2, 37, 0, 3)
    way(28 if x1 == 28 else 59, 36, G, "east" if x1 == 28 else "west", 2)
for x1, z1, x2, z2 in ((43, 50, 44, 53), (43, 21, 44, 23), (28, 36, 30, 37), (57, 36, 59, 37)):
    d.box(x1, 0, z1, x2, 0, z2, "smooth_stone")

# ---- Visitors' hall, under the hall of statues

inlay(28, 54, 59, 62, 0, "white_concrete", "light_gray_concrete", 1)
line(28, 54, 59, 62, 0, 6, "white_concrete", "cyan_terracotta")
for x in (32, 38, 49, 55):
    for z in (56, 60):
        d.box(x, 1, z, x, 5, z, "smooth_quartz")
        d.set(x, 1, z, "polished_andesite")
for x in (35, 43, 44, 52):
    lamp(x, 58, 0, 5)
for z in (55, 58):                                                     # Security: two gates, a belt with a scanner, trays
    pass
for z in (57, 61):
    d.box(31, 1, z, 31, 3, z, "light_gray_concrete")
    d.box(31, 1, z - 2, 31, 3, z - 2, "light_gray_concrete")
    d.box(31, 3, z - 2, 31, 3, z, "light_gray_concrete")
    d.clear(31, 1, z - 1, 31, 2, z - 1)
d.box(29, 1, 57, 34, 1, 57, "black_concrete_slab[type=top]")
d.box(31, 2, 57, 32, 2, 57, "gray_concrete")
screen(33, 2, 56, "south")
d.set(33, 1, 56, "gray_concrete")
d.box(37, 1, 54, 41, 1, 54, "wood_planks" if False else "wood")          # Cloakroom counter with numbered pegs
d.box(36, 1, 56, 41, 1, 56, stairs("wood", "north", True))
for x in range(36, 42):
    d.set(x, 3, 54, f"tripwire_hook[attached=false,facing=south]") if d.get(x, 3, 53) else None
    d.set(x, 1, 54, ("blue_wool", "barrel[facing=up]", "brown_wool", "gray_wool", "red_wool", "barrel[facing=up]")[x - 36])
d.set(46, 1, 62, "wood")                                               # Souvenirs: little domes and flags
for x in range(46, 52):
    d.set(x, 1, 62, "wood")
    d.set(x, 2, 62, ("potted_azure_bluet", "yellow_candle[candles=3,lit=false]", "decorated_pot", "bookshelf", "decorated_pot", "green_candle[candles=4,lit=false]")[x - 46])
d.box(47, 1, 58, 47, 1, 60, stairs("cyan_wool", "west"))
d.box(50, 1, 58, 50, 1, 60, stairs("cyan_wool", "east"))
d.set(51, 1, 60, "wood_planks" if False else "potted_fern")
d.loot(41, 1, 55, "shop", "south")
d.set(46, 1, 56, "gray_concrete")                                      # A rope to queue along
for x in range(48, 58, 3):
    d.set(x, 1, 55, "iron_bars[east=true,north=false,south=false,west=true]")

# ---- Service passage behind the vault

chequer(29, 18, 58, 20, 0, "light_gray_concrete", "smooth_stone")
for x in range(36, 53, 8):
    lamp(x, 19, 0, 5)
for x in (34, 35, 40, 41, 50):
    d.box(x, 1, 18, x, 2 if x % 3 else 1, 18, "barrel[facing=up]")
opening(43, 17, 44, 17, 0, 3)

# ---- The motor entrance: cars roll in by one arch and out by the other

d.box(28, 0, 7, 59, 0, 16, "road")
for a, b in ((31, 36), (51, 56)):
    d.clear(a, 1, 6, b, 4, 6)
    d.box(a, 0, 0, b, 0, 6, "road")
    for x, s in ((a, "west"), (b, "east")):
        d.set(x, 4, 6, stairs("trim", s, True))
d.box(27, 1, 7, 27, 5, 16, "wall")
d.box(60, 1, 7, 60, 5, 16, "wall")
d.box(28, 0, 14, 59, 0, 16, "smooth_stone")
d.box(29, 1, 16, 34, 1, 16, "gray_concrete")
for x in range(33, 56, 5):
    d.box(x, 0, 9, x + 2, 0, 9, WHITE)
    lamp(x, 11, 0, 5)
for x in (38, 49):
    for z in (9, 13):
        d.box(x, 1, z, x, 5, z, "accent")
        d.set(x, 1, z, "yellow_concrete")


def limousine(x, z, colour="black_concrete", y=1):
    """A long car with its nose to the east."""
    glass = "tinted_glass"
    for wx in (x + 1, x + 6):
        for wz in (z, z + 2):
            d.set(wx, y, wz, "coal_block")
    d.box(x, y, z + 1, x + 7, y, z + 1, colour)
    for wz in (z, z + 2):
        d.box(x + 2, y, wz, x + 5, y, wz, colour)
        d.set(x, y, wz, stairs("black_concrete", "east", True))
        d.set(x + 7, y, wz, stairs("black_concrete", "west", True))
    d.box(x, y + 1, z, x + 7, y + 1, z + 2, slab("black_concrete"))
    d.box(x + 2, y + 1, z, x + 5, y + 1, z + 2, glass)
    d.box(x + 1, y + 1, z, x + 1, y + 1, z + 2, stairs("black_concrete", "east"))
    d.box(x + 2, y + 2, z, x + 5, y + 2, z + 2, slab("black_concrete"))
    d.set(x + 7, y + 1, z + 1, "yellow_candle[candles=1,lit=false]")


limousine(40, 10)
limousine(29, 10)
d.clear(29, 2, 10, 29, 2, 12)                                           # The second one with its boot open, half packed
d.box(28, 3, 10, 28, 3, 12, None)
d.loot(29, 2, 11, "treasure", "west")
d.set(29, 2, 10, "brown_wool")
for x, z, c in ((56, 15, "red"), (57, 15, "brown"), (57, 16, "blue"), (46, 15, "brown")):  # Luggage nobody came back for
    d.set(x, 1, z, c + "_shulker_box")

# ---- West wing: the printing works, then the post room

inlay(4, 18, 15, 34, 0, "smooth_stone")
line(4, 18, 15, 34, 0, 6, "white_terracotta", "gray_terracotta", 2)
partition(4, 35, 15, 35, 0, 6, "white_terracotta", "gray_terracotta")
way(14, 35, G, "north", 1, open=True)


def press(x, z):
    """A rotary press ten blocks long: rollers in iron frames, paper running through them, a walkway beside it."""
    for i in range(3):
        a = z + i * 4
        for side in (x, x + 3):
            d.box(side, 1, a, side, 3, a + 2, "gray_concrete")
            d.set(side, 4, a + 1, "gray_concrete_slab[type=bottom]")
            d.set(side, 2, a + 1, "copper_block")
        d.box(x + 1, 1, a, x + 2, 1, a, "polished_basalt[axis=x]")
        d.box(x + 1, 3, a + 1, x + 2, 3, a + 1, "polished_basalt[axis=x]")
        d.box(x + 1, 2, a + 2, x + 2, 2, a + 2, "polished_basalt[axis=x]")
        d.box(x + 1, 2, a, x + 2, 2, a, "white_wool_slab[type=bottom]")
        if i < 2:
            d.box(x + 1, 1, a + 3, x + 2, 1, a + 3, "smooth_quartz_slab[type=top]")
    d.box(x + 1, 1, z + 11, x + 2, 1, z + 11, "white_wool")
    d.set(x + 1, 2, z + 11, "white_wool")


press(8, 20)
for z in (19, 21, 23):                                                 # Rolls of paper, crates of type
    d.set(5, 1, z, "quartz_pillar[axis=z]")
    d.set(5, 1, z + 1, "quartz_pillar[axis=z]")
d.set(5, 2, 20, "quartz_pillar[axis=z]")
for z in range(26, 32):
    d.set(5, 1, z, stairs("wood", "west", True))
    d.set(5, 2, z, ("wood_pressure_plate", "white_carpet", "black_candle[candles=3,lit=false]", "white_carpet", "stonecutter[facing=east]", None)[z - 26])
d.box(14, 1, 28, 14, 2, 33, mixed("white_wool", "barrel[facing=up]", "white_wool", "white_wool", "light_gray_wool"))
d.set(14, 3, 29, "white_wool")
d.box(13, 1, 19, 14, 1, 20, "wood")
d.set(13, 2, 19, "crafting_table")
d.loot(14, 2, 20, "tools", "west")
for x, z in ((10, 19), (6, 25), (12, 30)):
    lamp(x, z, 0, 5)
for x, z in ((7, 33), (12, 26), (6, 22), (13, 24)):                     # The last issue, all over the floor
    d.set(x, 1, z, "white_carpet")

inlay(4, 36, 15, 49, 0, "birch_planks", "blue_wool")
line(4, 36, 15, 49, 0, 6, "light_blue_concrete", "blue_concrete")
d.box(6, 1, 40, 11, 1, 40, stairs("wood", "north", True))                # Sorting: tables, a wall of pigeonholes, sacks
d.box(6, 1, 43, 11, 1, 43, stairs("wood", "north", True))
for x in range(6, 12):
    d.set(x, 2, 40, ("white_carpet", "wood_pressure_plate", None, "light_blue_carpet", "white_carpet", None)[x - 6])
    d.set(x, 2, 43, (None, "white_carpet", "yellow_carpet", None, "wood_pressure_plate", "white_carpet")[x - 6])
d.box(6, 1, 48, 13, 4, 48, lambda x, y, z: "chiseled_bookshelf[facing=north,slot_%d_occupied=true]" % ((x * 3 + y) % 6))
for x, z, c in ((14, 37, "brown"), (14, 38, "white"), (13, 37, "brown"), (5, 38, "brown"), (5, 45, "white"), (14, 46, "brown")):
    d.set(x, 1, z, c + "_wool")
d.set(14, 2, 37, "brown_wool_slab[type=bottom]")
d.loot(5, 1, 47, "office", "east")
for x in (8, 12):
    lamp(x, 45, 0, 5)
    lamp(x, 38, 0, 5)
way(13, 50, G, "south", 2)

for z in (25, 40):                                                     # Out to the courts
    way(16, z, G, "west", 2)
    way(71, z, G, "east", 2)

# ---- South-west pavilion: the city under glass, a model for visitors

inlay(3, 51, 17, 64, 0, "white_concrete", "blue_concrete", 2)
line(3, 51, 17, 64, 0, 6, "light_gray_concrete", "blue_concrete")
for x in range(6, 14):
    for z in range(55, 62):
        d.set(x, 1, z, "smooth_quartz")
        street = x == 9 or z == 58
        d.set(x, 2, z, "gray_concrete_slab[type=bottom]" if street else "water" if False else ("lime_concrete_slab[type=bottom]" if (x, z) in ((7, 60), (8, 60)) else "end_rod" if False else
              ("stone_brick_wall", "brick_wall", "calcite", "sandstone_wall", "white_candle[candles=4,lit=false]", "chiseled_stone_bricks", "polished_andesite_slab[type=bottom]", "bricks", "tuff_wall")[(x * 5 + z * 7) % 9]))
        if x in (6, 13) or z in (55, 61):
            d.set(x, 2, z, "glass")
d.set(10, 2, 59, "smooth_quartz")
d.set(10, 3, 59, "copper_block")
d.box(8, 5, 58, 11, 5, 58, LAMP)
for x, z in ((4, 54), (4, 58), (4, 62)):                                # Cases along the wall
    d.set(x, 1, z, "polished_andesite")
    d.set(x, 2, z, ("decorated_pot", "gold_block", "lodestone")[(z - 54) // 4])
    d.set(x, 3, z, "glass")
d.loot(16, 1, 52, "books", "west")
seat(16, 1, 56, "west", "blue_wool")
seat(16, 1, 57, "west", "blue_wool")

# ---- South-east pavilion: the guard, with a cell and the armoury

inlay(70, 51, 84, 64, 0, "light_gray_concrete", "gray_concrete")
line(70, 51, 84, 64, 0, 6, "white_concrete", "green_terracotta", 2)
partition(77, 51, 77, 56, 0, 6, "white_concrete", "green_terracotta")
partition(70, 57, 84, 57, 0, 6, "white_concrete", "green_terracotta")
d.clear(72, 1, 57, 75, 3, 57)
d.box(77, 1, 57, 84, 5, 57, lambda x, y, z: BARS)
d.set(80, 1, 57, None)
d.clear(80, 1, 57, 80, 2, 57)
partition(81, 52, 81, 56, 0, 6, "white_concrete", "green_terracotta")
d.clear(81, 1, 55, 81, 2, 55)
d.bed(83, 1, 53, "north", "gray")                                      # The cell
d.set(82, 1, 56, "cauldron")
d.box(78, 1, 52, 80, 1, 52, "iron_block")                              # The armoury
d.set(78, 2, 52, "grindstone[face=floor,facing=south]")
d.loot(79, 2, 52, "armory", "south")
d.loot(80, 1, 53, "armory", "west")
for y in (2, 3):
    d.set(78, y, 54, "tripwire_hook[attached=false,facing=east]")
d.box(74, 1, 61, 78, 1, 61, stairs("wood", "south", True))
screen(75, 2, 61, "north")
screen(77, 2, 61, "north")
seat(75, 1, 62, "north", "gray_concrete")
seat(77, 1, 62, "north", "gray_concrete")
d.box(83, 1, 59, 83, 3, 62, mixed("gray_shulker_box", "iron_block", "green_shulker_box", "gray_shulker_box"))
d.box(71, 1, 52, 71, 1, 55, stairs("green_wool", "west"))
table(73, 1, 53)
d.set(71, 1, 63, "potted_cactus")
for x, z in ((73, 54), (76, 60), (81, 60)):
    lamp(x, z, 0, 5)

# ---- East wing: kitchens to the north, the members' cafeteria with its doors to the court

chequer(72, 18, 83, 32, 0, WHITE, "light_blue_terracotta")
line(72, 18, 83, 32, 0, 6, "white_concrete", "light_blue_terracotta", 2)
partition(72, 33, 83, 33, 0, 6, "white_concrete", "light_blue_terracotta")
d.box(82, 1, 20, 82, 1, 31, lambda x, y, z: ("furnace[facing=west]", "smoker[facing=west]", "smooth_quartz", "blast_furnace[facing=west]", "smooth_quartz", "water_cauldron[level=3]")[z % 6])
for z in (21, 24, 27, 30):
    d.set(82, 4, z, "iron_trapdoor[facing=west,half=top,open=false]") if d.get(83, 4, z) else None
d.box(76, 1, 21, 78, 1, 25, "smooth_quartz")                             # Islands with pans hanging over them
d.box(76, 1, 28, 78, 1, 30, "smooth_quartz")
for z, thing in ((21, "cake"), (23, "stonecutter[facing=east]"), (25, "brown_candle[candles=4,lit=false]"), (28, "melon"), (30, "decorated_pot")):
    d.set(77, 2, z, thing)
for z in (22, 24, 29):
    d.set(77, 5, z, BARS)
    d.set(77, 4, z, "light_weighted_pressure_plate" if False else "tripwire_hook[attached=false,facing=east]") if False else None
    d.set(76, 5, z, LAMP)
d.box(73, 1, 19, 80, 3, 19, mixed("barrel[facing=south]", "hay_block", "barrel[facing=south]", "pumpkin", "barrel[facing=up]", "melon"))
d.box(73, 1, 29, 73, 2, 31, "iron_block")                                # The cold store, door ajar
d.set(74, 1, 31, "iron_door[facing=west,half=lower,hinge=left,open=true]")
d.set(74, 2, 31, "iron_door[facing=west,half=upper,hinge=left,open=true]")
d.loot(74, 1, 20, "kitchen", "south")
d.loot(80, 1, 31, "kitchen", "north")
way(78, 33, G, "south", 2)
d.box(73, 2, 33, 76, 3, 33, None)
d.clear(73, 2, 33, 76, 3, 33)                                           # The hatch
d.box(73, 1, 33, 76, 1, 33, stairs("wood", "north", True))

inlay(72, 34, 83, 49, 0, "birch_planks", "orange_terracotta")
line(72, 34, 83, 49, 0, 6, "yellow_terracotta", "orange_terracotta")
for i, (x, z) in enumerate(((75, 38), (79, 38), (81, 42), (75, 42), (78, 45), (74, 47), (81, 47))):
    table(x, 1, z, ("white_carpet", "yellow_carpet", "wood_pressure_plate")[i % 3])
    for n, (side, (dx, dz)) in enumerate(SIDES.items()):
        if (i + n) % 3 and d.get(x + dx, 1, z + dz) is None:
            seat(x + dx, 1, z + dz, opposite(side))
for x, z in ((76, 36), (80, 40), (76, 46)):
    lamp(x, z, 0, 5)
tub(82, 1, 35)
d.loot(82, 1, 36, "kitchen", "west")
way(73, 50, G, "south", 2)

# ---- North-west pavilion: generator and stores. North-east: the snug bar nobody admits to

inlay(3, 4, 17, 16, 0, "smooth_stone", "yellow_concrete")
line(3, 4, 17, 16, 0, 6, "light_gray_concrete", "gray_concrete", 2)
for z in (6, 11):
    d.box(6, 1, z, 11, 3, z + 2, lambda x, y, z: "copper_block" if x in (7, 10) else "iron_block" if y < 3 else "gray_concrete")
    d.box(12, 2, z + 1, 14, 2, z + 1, "polished_basalt[axis=x]")
    d.box(8, 4, z + 1, 9, 5, z + 1, "polished_basalt[axis=y]")
    d.box(6, 4, z, 6, 4, z, "lever[face=floor,facing=north,powered=false]")
d.box(4, 1, 5, 4, 2, 15, mixed("barrel[facing=up]", "red_concrete", "barrel[facing=up]", "cauldron", "barrel[facing=east]"))
d.box(15, 1, 5, 16, 3, 5, "gray_concrete")
d.loot(15, 1, 15, "tools", "north")
d.loot(14, 1, 15, "warehouse", "north")
for x in (9, 14):
    lamp(x, 10, 0, 5)
way(13, 17, G, "north", 2)

inlay(70, 4, 84, 16, 0, "dark_oak_planks", "red_wool", 2)
line(70, 4, 84, 16, 0, 6, "dark_oak_planks", "stripped_dark_oak_log[axis=y]", 1)
d.box(73, 1, 13, 80, 1, 13, stairs("dark_oak", "north", True))
d.set(80, 1, 14, stairs("dark_oak", "west", True))
for x in range(73, 81, 2):
    d.set(x, 1, 11, "red_wool_slab[type=bottom]")
for x in range(73, 80):
    d.set(x, 1, 15, "barrel[facing=north]" if x % 2 else "chiseled_bookshelf[facing=north]")
    d.set(x, 2, 15, f"{('green', 'brown', 'white', 'red')[x % 4]}_candle[candles={1 + x % 4},lit=false]")
    if d.get(x, 4, 16) is not None:
        d.set(x, 4, 15, "bookshelf")
d.set(75, 2, 13, "potted_red_tulip")
d.set(78, 2, 13, "brown_candle[candles=2,lit=false]")
for z in (6, 9):                                                       # Snugs
    d.box(82, 1, z, 82, 1, z + 1, stairs("red_wool", "east"))
    table(80, 1, z)
d.box(73, 1, 5, 76, 1, 5, stairs("red_wool", "north"))
table(74, 1, 7)
d.set(71, 1, 6, "jukebox")
d.set(71, 1, 8, "note_block")
d.set(83, 1, 14, "barrel[facing=up]")
d.loot(82, 1, 15, "kitchen", "west")
for x, z in ((74, 9), (79, 9)):
    hanging(x, z, 6, 1)
way(73, 17, G, "north", 2)

# ---- The links: mechanics on one side, chauffeurs on the other

for x1, x2, wall_a, wall_b in ((19, 26, 18, 27), (61, 68, 69, 60)):
    west = x1 == 19
    inlay(x1, 7, x2, 16, 0, "smooth_stone" if west else "spruce_planks")
    line(x1, 7, x2, 16, 0, 6, "white_terracotta" if west else "light_gray_terracotta", "gray_concrete")
    way(wall_a, 14, G, "east" if west else "west", 1)
    way(wall_b, 14, G, "east" if west else "west", 2, high=2)
    lamp(x1 + 3, 11, 0, 5)
d.box(20, 1, 8, 20, 2, 12, mixed("coal_block", "barrel[facing=east]", "coal_block", "iron_block"))
d.box(22, 1, 8, 25, 1, 8, stairs("wood", "north", True))
d.set(23, 2, 8, "damaged_anvil[facing=east]") if False else d.set(23, 2, 8, "stonecutter[facing=south]")
d.set(25, 2, 8, "lantern[hanging=false]") if False else None
d.loot(25, 1, 11, "tools", "west")
d.bed(62, 1, 9, "north", "blue")
d.bed(64, 1, 9, "north", "blue")
d.set(63, 1, 8, "barrel[facing=up]")
table(66, 1, 11, "white_carpet")
seat(65, 1, 11, "east")
seat(67, 1, 11, "west")
d.set(67, 1, 8, "furnace[facing=south]")
d.loot(62, 1, 12, "home", "east")

# ================================================================================================ Layer 6: the rooms of state

# ---- The hall of statues, under a painted barrel vault

d.clear(28, P + 1, 54, 59, 20, 62)
chequer(28, 54, 59, 62, P, QUARTZ, "polished_andesite")
for x in range(28, 60):
    for z in range(54, 63):
        if abs(z - 58) <= 1:
            d.set(x, P, z, "red_wool" if abs(z - 58) < 1 or 42 <= x <= 45 else "polished_blackstone" if (x // 2) % 2 else "polished_andesite")
        if 42 <= x <= 45 and z > 53:
            d.set(x, P, z, "red_wool")
CURVE = [21, 21, 21, 20, 19]
for x in range(28, 60):
    beam = x in (28, 32, 37, 41, 46, 50, 55, 59)
    for z in range(54, 63):
        t = abs(z - 58)
        block = "smooth_quartz" if beam else GOLD if (x - 28) % 9 == 6 and t == 2 else "blue_concrete" if t < 3 else "light_blue_concrete"
        top = CURVE[t]
        d.clear(x, P + 1, z, x, top - 1, z)
        d.set(x, top, z, block)
    for z, facing in ((54, "north"), (62, "south")):
        d.set(x, 18, z, stairs("smooth_quartz", facing, True))
for x in (28, 59):                                                     # End walls of the vault
    pass
for x in (31, 36, 49, 54):                                             # Tall windows between the columns outside
    for a in range(x, x + 3):
        d.box(a, P + 3, 63, a, 16, 63, GLASS)
        d.set(a, P + 2, 64, slab("trim", True)) if d.get(a, P + 2, 64) is None else None
    d.set(x, 16, 63, stairs("trim", "west", True))
    d.set(x + 2, 16, 63, stairs("trim", "east", True))
    d.box(x, 12, 63, x + 2, 12, 63, "trim")
d.clear(42, P + 1, 63, 45, P + 5, 64)                                  # The great door
for x, hinge in ((42, "left"), (43, "right"), (44, "left"), (45, "right")):
    d.door(x, P + 1, 63, "north", hinge=hinge, open=x in (43, 44))
d.box(42, P + 3, 63, 45, P + 5, 63, GLASS)
for x in (41, 46):
    d.box(x, P + 1, 64, x, P + 6, 64, "trim")
d.box(41, P + 6, 63, 46, P + 6, 64, "trim")
d.box(40, P + 7, 64, 47, P + 7, 64, stairs("trim", "north"))
d.box(43, P + 7, 64, 44, P + 7, 64, GOLD)


def statue(x, z, facing, body, holds, y=P):
    """A figure in stone, one and a half times life size, on its pedestal. `facing` is where it looks."""
    left, right = SIDES[ORDER[(ORDER.index(facing) + 3) % 4]], SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    stone, wall_, stair = body
    d.set(x, y + 1, z, "polished_blackstone")
    d.set(x, y + 2, z, stairs(stair, opposite(facing)) if holds == "seated" else stone)
    d.set(x, y + 3, z, stone)
    d.set(x, y + 4, z, wall_)
    for dx, dz in (left, right):
        d.set(x + dx, y + 1, z + dz, "polished_blackstone_slab[type=bottom]")
    for i, (dx, dz) in enumerate((left, right)):
        d.set(x + dx, y + 3, z + dz, wall_)
    dx, dz = right
    if holds == "sword":
        d.set(x + dx, y + 2, z + dz, "lightning_rod[facing=down]")
    elif holds == "torch":
        d.set(x + dx, y + 4, z + dz, "yellow_candle[candles=3,lit=false]")
    elif holds == "globe":
        d.set(x + dx, y + 4, z + dz, "lapis_block")
    elif holds == "sheaf":
        d.set(x + dx, y + 4, z + dz, "hay_block")
    elif holds == "scales":
        d.set(x + left[0], y + 2, z + left[1], "iron_chain[axis=y]")
        d.set(x + dx, y + 2, z + dz, "iron_chain[axis=y]")
    elif holds == "book":
        fx, fz = SIDES[facing]
        d.set(x + fx, y + 1, z + fz, "bookshelf")
    elif holds == "bird":
        d.set(x + dx, y + 4, z + dz, "white_candle[candles=1,lit=false]")


MARBLE = ("smooth_quartz", "polished_calcite_brick_wall", "smooth_quartz")
BRONZE = ("oxidized_copper", "waxed_oxidized_copper_bars" if False else "prismarine_wall", "oxidized_cut_copper")
BASALT = ("polished_blackstone", "polished_blackstone_wall", "polished_blackstone")
ROSE = ("polished_granite", "granite_wall", "polished_granite")
for x, facing, body, holds in ((35, "north", MARBLE, "torch"), (40, "north", BRONZE, "sword"), (47, "north", ROSE, "book"), (52, "north", BASALT, "globe")):
    statue(x, 62, facing, body, holds)
for x, facing, body, holds in ((36, "south", BASALT, "scales"), (39, "south", ROSE, "sheaf"), (48, "south", MARBLE, "bird"), (51, "south", BRONZE, "scales")):
    statue(x, 54, facing, body, holds)

# The bridge for visitors and the press, on three sides at the height of the galleries
for x in range(28, 60):
    for z in range(54, 63):
        if z <= 55 or x <= 29 or x >= 58:
            edge = z == 55 and 29 < x < 58 or x in (29, 58) and z > 55
            d.set(x, U, z, "smooth_quartz")
            if edge or x in (29, 58) and z == 55:
                d.set(x, U + 1, z, "copper_bars")
for x in range(30, 58):
    d.set(x, U - 1, 54, stairs("smooth_quartz", "north", True)) if x % 4 == 0 else None
for x in (29, 58):
    d.set(x, U + 1, 55, "gold_block")
for x in (34, 53):
    crown(x, 58, 21, 4)
crown(43, 58, 21, 3, GOLD)
for x in (27, 60):
    d.box(x, P + 1, 54, x, 20, 62, lambda x, y, z: "white_concrete" if d.get(x, y, z) == "wall" else None)
d.box(29, P + 1, 53, 58, 18, 53, lambda x, y, z: ("smooth_quartz" if x % 5 in (3, 4) else "light_blue_terracotta") if d.get(x, y, z) == "wall" else None)
d.box(42, P, 52, 45, P, 54, "red_wool")
for x in (42, 45):                                                     # The doors of the chamber: heavy, one leaf ajar
    pass
for x, hinge in ((42, "left"), (43, "right"), (44, "left"), (45, "right")):
    d.door(x, P + 1, 52, "north", "dark_oak", hinge, open=x != 45)
d.box(42, P + 3, 52, 45, P + 3, 52, "dark_oak_planks")
d.box(42, P + 4, 52, 45, P + 5, 52, "gray_stained_glass")
d.set(47, P + 1, 56, "wood")                                           # Somebody tried to keep it shut
d.set(48, P + 1, 56, stairs("wood", "west"))
d.set(41, P + 1, 56, "lectern[facing=south]")
d.set(31, P + 1, 57, "wood_stairs[facing=east,half=top]")
d.loot(56, P + 1, 54, "treasure", "south")

# ---- Speaker's lobby, behind the chamber

chequer(28, 18, 59, 20, P, QUARTZ, "green_terracotta")
for y in range(P + 1, 18):
    pass
d.box(29, P + 7, 18, 58, P + 7, 20, "floor")
for z in (17, 21):                                                     # Inner walls can be painted themselves
    d.box(29, P + 1, z, 58, U - 1, z, lambda x, y, z: (WOOD if y < P + 3 else "stripped_dark_oak_log[axis=y]" if x % 4 == 1 else "lime_terracotta") if d.get(x, y, z) == "wall" else None)
    d.box(29, U + 1, z, 58, A - 1, z, lambda x, y, z: "white_concrete" if d.get(x, y, z) == "wall" else None)
for x in range(30, 58, 4):
    if x not in (42, 46):
        lamp(x, 19, P, 6)
for x in (35, 40, 47, 52):
    d.box(x, P + 1, 18, x + 1, P + 1, 18, stairs("green_wool", "north"))
for x in (33, 54):
    d.set(x, P + 1, 18, "potted_fern")
opening(43, 17, 44, 17, P, 4)
way(43, 17, P, "north", 2, "dark_oak", open=True)

# ---- The library: two storeys of books, and a bay window with a globe taller than a man

d.clear(28, P + 1, 7, 59, 18, 16)
BOW = (43.5, 7)


def bay(inner, outer, y1, y2, block, north=6):
    for x in range(35, 53):
        for z in range(0, north + 1):
            if inner < math.hypot(x - BOW[0], z - BOW[1]) <= outer:
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block)


def spoke(x, z, width=1.2):
    angle = math.degrees(math.atan2(x - BOW[0], BOW[1] - z))
    off = (angle + 18) % 36 - 18
    return abs(math.radians(off)) * math.hypot(x - BOW[0], z - BOW[1]) <= width / 2


bay(-1, 6.6, 0, 0, "foundation")
bay(5.55, 6.6, 1, 5, "foundation")
bay(-1, 5.55, 1, 5, "foundation")
bay(-1, 6.6, P, P, "floor")
d.box(38, P, 6, 49, P, 6, "floor")
d.clear(38, P + 1, 1, 49, 17, 6)
bay(5.55, 6.6, P, 18, lambda x, y, z: "accent" if spoke(x, z) else "trim" if y in (P, 12, 17, 18) else GLASS if 7 < y < 17 else "wall")
bay(-1, 7.4, 19, 19, "trim")
bay(6.6, 7.4, P, P, slab("trim", True))
for h in range(0, 6):                                                 # A half dome over it
    r0, r1 = 6.4 * math.sqrt(1 - (h / 6.4) ** 2), 6.4 * math.sqrt(max(0, 1 - ((h + 1) / 6.4) ** 2))
    bay(min(r0 - 1.05, r1 - 0.4) if h < 5 else -1, r0, 20 + h, 20 + h, "trim" if False else "roof", 5)
d.box(37, 20, 6, 50, 22, 6, "wall")
for x in range(37, 51):
    for y in range(23, 27):
        if math.hypot(x - 43.5, y - 20) < 7.2:
            d.set(x, y, 6, "wall")
for x in range(36, 52):
    for y in range(20, 29):
        if 6.9 <= math.hypot(x - 43.5, y - 20) < 7.9:
            d.set(x, y, 6, "trim")
            if d.get(x, y, 7) is None:
                d.set(x, y, 7, "wall")
base("north", 6, 28, 36)
base("north", 6, 51, 59)
for a, b in ((31, 36), (51, 56)):
    d.clear(a, 1, 5, b, 4, 6)
    d.box(a, 5, 5, b, 5, 5, "foundation")
    for x, s in ((a, "west"), (b, "east")):
        d.set(x, 4, 6, stairs("trim", s, True))
        d.set(x, 4, 5, stairs("trim", s, True))
for a in (30, 34, 52, 56):
    window("north", 6, a, a + 1, 8, 11, pediment=True)
    window("north", 6, a, a + 1, 15, 17)
for a in (29, 33, 54, 58):
    pilaster("north", 6, a, 7, 17)
cornice("north", 6, 30, 36, A, posts=(33,))
cornice("north", 6, 51, 58, A, posts=(54,))

inlay(28, 7, 59, 16, P, "dark_oak_planks", "stripped_dark_oak_log[axis=x]")
for x in range(38, 50):
    for z in range(1, 8):
        if math.hypot(x - 43.5, z - 7) < 5.5:
            d.set(x, P, z, "blue_wool" if math.hypot(x - 43.5, z - 7) < 4.4 else "stripped_dark_oak_log[axis=z]")


def bookwall(floor, top):
    for x in range(28, 60):
        for z in (7, 16):
            behind = d.get(x, floor + 2, z - 1 if z == 7 else z + 1)
            if (behind in ("wall", "accent", "trim", "smooth_quartz") or behind in (WOOD, "lime_terracotta", "white_concrete", "stripped_dark_oak_log[axis=y]")) and not 37 <= x <= 50 * (z == 7):
                d.box(x, floor + 1, z, x, top, z, lambda x, y, z: "stripped_dark_oak_log[axis=y]" if x % 6 == 4 else "bookshelf" if (x * 3 + y * 7) % 11 else "chiseled_bookshelf[facing=%s,slot_1_occupied=true,slot_4_occupied=true]" % ("south" if z == 7 else "north"))
    for x, facing in ((28, "east"), (59, "west")):
        for z in range(8, 14):
            d.box(x, floor + 1, z, x, top, z, lambda x, y, z: "stripped_dark_oak_log[axis=y]" if z == 13 else "bookshelf")


for x in range(28, 60):                                                # The gallery
    for z in range(7, 17):
        if z >= 15 or x <= 30 or x >= 57 or z <= 8 and not 37 <= x <= 50:
            rail = z == 15 and 30 <= x <= 57 or x in (30, 57) and 8 < z < 15 or z == 8 and (30 <= x <= 36 or 51 <= x <= 57) or z in (7, 8) and x in (36, 51)
            d.set(x, U, z, "dark_oak_planks" if not rail else "stripped_dark_oak_log[axis=x]")
            if rail:
                d.set(x, U + 1, z, "dark_oak_fence")
bookwall(P, U - 1)
bookwall(U, 17)
for x in (33, 54):
    d.box(x, P + 1, 14, x, 17, 14, "stripped_dark_oak_log[axis=y]") if False else None
for x in (31, 36, 51, 56):
    d.box(x, P + 1, 15, x, U - 1, 15, "stripped_dark_oak_log[axis=y]")
for i in range(7):                                                     # A curling stair to the gallery at each end of the room
    pass
d.clear(31, U + 1, 9, 31, U + 1, 14)
d.flight(37, P + 1, 14, "west", 7, 1, "dark_oak", "dark_oak_planks")
d.flight(50, P + 1, 14, "east", 7, 1, "dark_oak", "dark_oak_planks")
for x in (30, 57):
    d.clear(x, U + 1, 14, x, U + 1, 14)
for i in range(1, 7):
    for x in (37 - i, 50 + i):
        d.set(x, P + 1 + i, 13, "dark_oak_fence")
        d.box(x, P + 1, 13, x, P + i, 13, "bookshelf")
for x in (40, 46):                                                     # Reading tables with green lamps
    d.box(x, P + 1, 11, x + 2, P + 1, 11, stairs("dark_oak", "south", True))
    d.set(x + 1, P + 2, 11, "green_candle[candles=1,lit=false]")
    d.set(x, P + 2, 11, "wood_pressure_plate")
    for side, z in (("south", 10), ("north", 12)):
        d.set(x, P + 1, z, stairs("dark_oak", opposite(side)))
        d.set(x + 2, P + 1, z, stairs("dark_oak", opposite(side)))
for x in range(41, 47):                                                # The globe
    for y in range(8, 14):
        for z in range(1, 8):
            if math.dist((x, y, z), (43.5, 10.5, 4.5)) <= 2.6:
                land = math.sin(x * 1.7 + y * 0.9) + math.sin(z * 1.9 - y * 1.1) > 0.35
                d.set(x, y, z, "blue_concrete" if not land else "green_concrete" if (x + z) % 3 else "lime_terracotta")
d.box(43, P + 1, 4, 44, P + 1, 5, "stripped_dark_oak_log[axis=y]")
for x in (40, 47):
    for y in (9, 10, 11):
        d.set(x, y, 4, "waxed_cut_copper" if y == 10 else "copper_bars")
    d.box(x, P + 1, 4, x, 8, 4, "dark_oak_fence")
for x in (38, 49):
    d.set(x, P + 1, 6, stairs("blue_wool", "north"))
d.box(33, 19, 10, 54, 19, 13, "glass")                                  # Skylight over the tables
for x in range(32, 56):
    for z in (9, 14):
        d.set(x, 20, z, "trim")
    for i, z in ((0, 9), (1, 10), (2, 11)):
        pass
for x in range(32, 56):
    rib_ = (x - 32) % 4 == 3 or x in (32, 55)
    for z, y in ((9, 21), (10, 22), (11, 23), (12, 23), (13, 22), (14, 21)):
        d.set(x, y, z, "roof" if rib_ else "glass")
for x in (32, 55):
    d.box(x, 20, 10, x, 21, 13, "wall")
    d.box(x, 22, 11, x, 22, 12, "wall")
d.clear(33, 19, 10, 54, 19, 13)
for x in (36, 41, 46, 51):
    d.box(x, 19, 10, x, 19, 13, "stripped_dark_oak_log[axis=z]")
for x in (36, 51):
    crown(x, 11, 19, 2)
d.loot(34, P + 1, 10, "books", "south")
d.loot(58, U + 1, 12, "books", "west")
d.set(38, P + 1, 9, "lectern[facing=south]")
d.set(49, P + 1, 9, "cartography_table")

# ---- Links at the back: the clerks of the house, and the exchange with its cables

for x1, x2, wall_a, wall_b in ((19, 26, 18, 27), (61, 68, 69, 60)):
    west = x1 == 19
    inlay(x1, 7, x2, 16, P, "green_wool" if west else "light_gray_concrete", "dark_oak_planks" if west else "gray_concrete")
    line(x1, 7, x2, 16, P, U, "white_concrete" if west else "light_gray_concrete", WOOD if west else "gray_concrete", 2)
    for level in (P, U):
        way(wall_a, 14, level, "east" if west else "west", 1, open=level == U)
        way(wall_b, 14, level, "east" if west else "west", 1)
        d.clear(28 if west else 59, level + 1, 14, 28 if west else 59, level + 2, 14)
    lamp(x1 + 3, 11, P, 6)
for z in (9, 12):
    d.box(22, P + 1, z, 24, P + 1, z, stairs("wood", "south", True))
    seat(23, P + 1, z - 1, "south", "green_wool")
    d.set(22, P + 2, z, "white_carpet")
    d.set(24, P + 2, z, "black_candle[candles=2,lit=false]")
d.box(25, P + 1, 8, 25, P + 4, 12, FILES)
for z in range(8, 13):
    d.box(62, P + 1, z, 62, P + 4, z, lambda x, y, z: ("iron_block", "copper_grate", "gray_concrete", "observer[facing=west]", "black_concrete")[(y * 3 + z) % 5])
    d.box(66, P + 1, z, 66, P + 4, z, lambda x, y, z: ("black_concrete", "iron_block", "observer[facing=east]", "gray_concrete", "copper_grate")[(y * 2 + z) % 5])
d.box(64, P + 5, 8, 64, P + 5, 13, "polished_basalt[axis=z]")
desk(63, 16, 66, 16, P + 1, "north") if False else None
d.loot(67, P + 1, 8, "office", "south")

# ---- West wing: a corridor along the court and three committee rooms

for floor, top in ((P, U), (U, A)):
    inlay(13, 18, 15, 49, floor, "red_wool" if floor == P else "blue_wool", "dark_oak_planks" if floor == P else "wood")
    d.box(12, floor + 1, 18, 12, top - 1, 49, lambda x, y, z: WOOD if y < floor + 3 else "white_concrete")
    d.box(12, floor + 1, 18, 12, floor + 1, 49, "stripped_dark_oak_log[axis=z]")
    for z in range(20, 49, 7):
        lamp(14, z, floor, top - floor - 1)
    way(13, 50, floor, "south", 2)
    way(14, 17, floor, "north", 1)
for z in (28, 39):
    partition(4, z, 11, z, P, U, "white_concrete", "stripped_dark_oak_log[axis=x]")
for z in (22, 34, 46):
    way(12, z, P, "west", 2, "dark_oak", open=z == 46)
    d.set(12, P + 3, z, GOLD) if False else None
for z in (24, 31, 43):
    d.box(15, P + 1, z, 15, P + 1, z + 1, stairs("green_wool", "east")) if d.get(16, P + 2, z) == "wall" else None

inlay(4, 18, 11, 27, P, "dark_oak_planks", "green_wool")                # A: hearings. The witness sits alone
line(4, 18, 11, 27, P, U, "white_concrete", WOOD, 3)
d.box(5, P + 1, 20, 5, P + 1, 25, stairs("dark_oak", "west", True))
for x in (6, 7):
    d.set(x, P + 1, 19, stairs("dark_oak", "north", True))
    d.set(x, P + 1, 26, stairs("dark_oak", "south", True))
d.set(5, P + 1, 19, "dark_oak_planks")
d.set(5, P + 1, 26, "dark_oak_planks")
for z in range(20, 26):
    seat(4, P + 1, z, "east", "green_wool")
    if z % 2:
        d.set(5, P + 2, z, "white_carpet")
d.set(5, P + 2, 22, "polished_blackstone_button[face=floor,facing=north,powered=false]")
table(9, P + 1, 22, "wood_pressure_plate")
seat(10, P + 1, 22, "west", "red_wool")
lamp(7, 22, P, 6)
d.loot(11, P + 1, 27, "office", "north")

inlay(4, 29, 11, 38, P, "gray_wool", "black_concrete")                  # B: the crisis room, with the map
line(4, 29, 11, 38, P, U, "gray_concrete", "black_concrete", 1)
MAP = ("bbbbgggg", "bbbggggg", "bbgggrgg", "bggrrrgg", "bbggrggg")
for i, letters in enumerate(MAP):
    for k, c in enumerate(letters):
        d.set(4 + k, P + 6 - i, 29, {"b": "blue_concrete", "g": "green_terracotta", "r": "red_concrete"}[c])
d.box(6, P + 1, 32, 9, P + 1, 35, "black_concrete")
for x, z, b in ((6, 32, "red_candle[candles=1,lit=false]"), (7, 33, "red_candle[candles=3,lit=false]"), (8, 32, "white_carpet"), (9, 34, "blue_candle[candles=2,lit=false]"), (7, 35, "wood_pressure_plate"), (8, 34, "red_candle[candles=4,lit=false]"), (6, 34, "white_carpet")):
    d.set(x, P + 2, z, b)
for z in (32, 34, 35):
    seat(5, P + 1, z, "east", "gray_concrete")
    seat(10, P + 1, z, "west", "gray_concrete")
d.set(10, P + 1, 33, None)
for x in (5, 7, 9):
    d.set(x, P + 1, 37, stairs("gray_concrete", "north", True))
    screen(x, P + 2, 37, "north")
d.box(7, P + 6, 33, 8, P + 6, 34, LAMP)
d.loot(11, P + 1, 30, "armory", "south")

inlay(4, 40, 11, 49, P, "dark_oak_planks", "light_gray_wool")           # C: in the end they slept here
line(4, 40, 11, 49, P, U, "white_concrete", WOOD, 3)
for i, z in enumerate((41, 43, 45, 47)):
    d.bed(6, P + 1, z, "west", ("gray", "blue", "gray", "brown")[i])
    d.set(8, P + 1, z, ("brown_shulker_box", "barrel[facing=up]", "light_gray_wool", "black_shulker_box")[i])
d.box(9, P + 1, 41, 11, P + 1, 41, "wood")                              # Tables pushed aside
d.box(9, P + 2, 41, 10, P + 2, 41, stairs("wood", "north", True))
d.set(10, P + 1, 49, "white_candle[candles=4,lit=false]")
d.loot(11, P + 1, 49, "home", "north")
lamp(7, 45, P, 6)

# ---- South-west pavilion: where treaties are signed and cabinets fall out

inlay(3, 51, 17, 64, P, "dark_oak_planks", "stripped_dark_oak_log[axis=x]")
inlay(5, 54, 13, 62, P, "blue_wool", "yellow_wool")
line(3, 51, 17, 64, P, U, "light_blue_terracotta", "smooth_quartz", 2)
for x in range(6, 13):
    for z in range(55, 62):
        q = math.hypot((x - 9) / 0.8, z - 58)
        if q < 3.4:
            d.set(x, P + 1, z, "dark_oak_planks" if q < 2.4 else stairs("dark_oak", opposite("south" if abs(z - 58) >= abs(x - 9) and z > 58 else "north" if abs(z - 58) >= abs(x - 9) else "east" if x > 9 else "west"), True) if False else "dark_oak_slab[type=top]")
for x, z, f in ((5, 57, "east"), (5, 59, "east"), (13, 57, "west"), (13, 59, "west"), (8, 53, "south"), (10, 53, "south"), (8, 62, "north"), (10, 62, "north"), (5, 58, "east"), (13, 58, "west"), (9, 53, "south"), (9, 62, "north")):
    seat(x, P + 1, z, f, "blue_wool")
d.set(9, P + 2, 58, "gold_block")
for x, z, b in ((8, 56, "white_carpet"), (10, 60, "white_carpet"), (7, 58, "wood_pressure_plate"), (11, 57, "black_candle[candles=1,lit=false]"), (9, 60, "lectern[facing=south]")):
    d.set(x, P + 2, z, b)
crown(9, 58, U, 1)


def hearth(x, z, floor, facing, stone="smooth_quartz", deep=True):
    """A chimneypiece three wide against a wall behind x, z; the fire is long out."""
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    fx, fz = SIDES[facing]
    for i in (-1, 1):
        d.box(x + dx * i, floor + 1, z + dz * i, x + dx * i, floor + 2, z + dz * i, stone)
    d.box(x - dx, floor + 3, z - dz, x + dx, floor + 3, z + dz, stone)
    d.set(x, floor + 1, z, "campfire[facing=north,lit=false]")
    d.set(x, floor + 2, z, None)
    d.set(x, floor, z, "nether_bricks")
    for i in (-1, 0, 1):
        d.set(x + dx * i + fx, floor + 3, z + dz * i + fz, slab(stone, True))
        d.set(x + dx * i + fx, floor + 4, z + dz * i + fz, "white_candle[candles=2,lit=false]" if i else "clay" if False else None)


hearth(7, 51, P, "south")
d.loot(16, P + 1, 52, "treasure", "west")
d.set(4, P + 1, 52, "potted_white_tulip")

# ---- South-east pavilion: a banquet laid for guests who did not come

chequer(70, 51, 84, 64, P, QUARTZ, "yellow_terracotta")
line(70, 51, 84, 64, P, U, "yellow_terracotta", "smooth_quartz", 2)
d.box(74, P + 1, 55, 80, P + 1, 55, "white_wool")
d.box(74, P + 1, 59, 80, P + 1, 59, "white_wool")
for x in range(74, 81):
    for z in (55, 59):
        d.set(x, P + 2, z, ("light_weighted_pressure_plate", "white_candle[candles=3,lit=false]", "light_weighted_pressure_plate", "cake", "light_weighted_pressure_plate", "potted_red_tulip", "light_weighted_pressure_plate")[x - 74])
        if x % 2 == 0:
            seat(x, P + 1, z - 1, "south", "red_wool")
            seat(x, P + 1, z + 1, "north", "red_wool")
d.box(80, P + 1, 62, 82, P + 1, 62, "black_concrete")                    # The piano
d.box(80, P + 1, 63, 81, P + 1, 63, "black_concrete")
d.box(80, P + 2, 62, 81, P + 2, 62, "black_concrete_slab[type=bottom]")
for x in (80, 81, 82):
    d.set(x, P + 1, 61, "smooth_quartz_stairs[facing=north,half=top]") if False else None
d.set(82, P + 2, 62, "note_block") if False else None
d.set(81, P + 1, 61, "polished_blackstone_slab[type=bottom]")
hearth(80, 51, P, "south")
crown(77, 57, U, 1, GOLD)
d.loot(83, P + 1, 52, "kitchen", "west")
way(73, 50, P, "south", 2)

# ---- East wing: the old chamber, where the house sat before it grew. Red benches face to face

d.clear(72, P + 1, 24, 83, A - 1, 43)
inlay(72, 24, 83, 43, P, "dark_oak_planks")
partition(72, 23, 83, 23, P, A, "white_concrete", WOOD)
partition(72, 44, 83, 44, P, A, "white_concrete", WOOD)
d.box(77, P, 24, 78, P, 43, "red_wool")
line(72, 24, 83, 43, P, A, "red_terracotta", WOOD, 3)
for y in (P + 1, P + 2, P + 3):
    d.box(72, y, 23, 83, y, 23, WOOD)
    d.box(72, y, 44, 83, y, 44, WOOD)
for i in range(3):                                                     # Three rising benches a side
    for z in range(27, 42):
        for x, s in ((75 - i, "west"), (80 + i, "east")):
            if x < 78 and z in (36, 37):
                d.set(x, P, z, "red_wool")
                continue
            if i:
                d.box(x, P + 1, z, x, P + i, z, WOOD)
            d.set(x, P + 1 + i, z, stairs("red_wool", s) if z % 7 else WOOD)
for x in (75, 74, 73, 72):
    d.clear(x, P + 1, 36, x, P + 4, 37)
d.box(77, P + 1, 33, 78, P + 1, 35, "dark_oak_planks")
d.set(77, P + 2, 34, "gold_block")
d.set(78, P + 2, 33, "lectern[facing=north]")
d.box(76, P + 1, 24, 79, P + 1, 25, "red_wool")                          # The throne on its steps
d.box(75, P + 1, 26, 80, P + 1, 26, stairs("smooth_quartz", "north")) if False else None
for x in (76, 77, 78, 79):
    d.set(x, P + 1, 26, stairs("red_wool", "north"))
d.box(77, P + 2, 24, 78, P + 2, 24, stairs("gold_block" if False else "yellow_wool", "north"))
for x in (76, 79):
    d.box(x, P + 2, 24, x, P + 6, 24, "stripped_dark_oak_log[axis=y]")
    d.set(x, P + 7, 24, GOLD)
d.box(77, P + 3, 24, 78, P + 5, 24, "red_wool")
d.box(76, P + 6, 25, 79, P + 6, 25, "dark_oak_slab[type=top]")
d.box(77, P + 7, 24, 78, P + 7, 24, "raw_gold_block")
for z in range(24, 44, 4):                                             # An open timber roof
    d.box(72, A - 1, z, 83, A - 1, z, "stripped_dark_oak_log[axis=x]")
    for x, s in ((72, "west"), (83, "east")):
        d.set(x, A - 2, z, stairs("dark_oak", s, True))
for z in (30, 38):
    crown(77, z, A, 3)
for z in range(41, 44):                                                # The strangers' gallery over the south end
    d.box(72, U, z, 83, U, z, "dark_oak_planks")
d.box(72, U + 1, 41, 83, U + 1, 41, "dark_oak_fence")
d.box(74, U + 1, 43, 81, U + 1, 43, stairs("red_wool", "south"))
for x in (75, 80):
    d.box(x, P + 1, 42, x, U - 1, 42, "stripped_dark_oak_log[axis=y]")
d.clear(77, P + 1, 44, 78, P + 3, 44)
way(77, 44, P, "north", 2, "dark_oak", open=True)
way(81, 23, P, "north", 1, "dark_oak")
d.clear(81, P + 1, 24, 81, P + 3, 27)
d.clear(82, P + 1, 24, 83, P + 3, 27)
way(79, 44, U, "north", 1, "dark_oak", open=True)

inlay(72, 45, 83, 49, P, "red_wool", "dark_oak_planks")                  # Its anteroom
line(72, 45, 83, 49, P, U, "white_concrete", WOOD, 3)
d.box(76, P + 1, 49, 79, P + 1, 49, stairs("red_wool", "south"))
d.set(74, P + 1, 45, "decorated_pot")
d.set(81, P + 1, 45, "decorated_pot")
lamp(77, 47, P, 6)
inlay(72, 18, 83, 22, P, "red_wool", "dark_oak_planks")                  # The robing room: gowns on the wall, wigs on stands
line(72, 18, 83, 22, P, U, "white_concrete", WOOD, 3)
for x, c in ((75, "red"), (76, "red"), (77, "white"), (78, "red"), (79, "black")):
    d.set(x, P + 3, 22, f"{c}_wall_banner[facing=north]")
for x in (74, 75, 76):
    d.set(x, P + 1, 18, "dark_oak_planks")
    d.set(x, P + 2, 18, "white_wool_slab[type=bottom]" if x != 75 else "decorated_pot")
d.loot(82, P + 1, 19, "home", "west")
d.box(79, P + 1, 18, 80, P + 3, 18, "glass") if False else None
seat(79, P + 1, 19, "south", "red_wool")
lamp(77, 20, P, 6)
way(73, 17, P, "north", 2)

# ---- North-west pavilion: the speaker's study, and the way out behind the hearth


def private_stair(x1, z, west):
    """Straight flights along the south wall of a pavilion: up to the flat, then back up to the attic."""
    first = x1 if west else x1
    d.flight(x1, P + 1, z, "east", 7, 1, "dark_oak", "dark_oak_planks")
    d.flight(x1 + 6, U + 1, z - 1, "west", 6, 1, "dark_oak", "dark_oak_planks")


for x1, x2, hue, wallpaper in ((3, 17, "green_wool", "lime_terracotta"), (70, 84, "blue_wool", "light_blue_terracotta")):
    inlay(x1, 4, x2, 16, P, "dark_oak_planks", "stripped_dark_oak_log[axis=x]")
    inlay(x1 + 3, 6, x2 - 3, 11, P, hue, "white_wool" if x1 > 9 else "yellow_wool")
    line(x1, 4, x2, 16, P, U, wallpaper, WOOD, 3)
    crown(x1 + 7, 8, U, 1)
desk(6, 7, 6, 10, P + 1, "east")
seat(5, P + 1, 8, "east", "green_wool")
d.set(6, P + 2, 7, "green_candle[candles=1,lit=false]")
d.set(6, P + 2, 9, "white_carpet")
d.set(6, P + 2, 10, "lectern[facing=west]")
for z in (5, 6, 11, 12):
    d.box(3, P + 1, z, 3, P + 5, z, "bookshelf") if d.get(2, P + 3, z) in ("wall", "accent") else None
d.box(9, P + 1, 11, 11, P + 1, 11, stairs("green_wool", "south"))
d.box(9, P + 1, 7, 11, P + 1, 7, stairs("green_wool", "north"))
table(10, P + 1, 9)
hearth(17, 8, P, "west")
d.clear(17, P + 1, 8, 18, P + 2, 8)                                      # Through the back of the fireplace
d.set(17, P, 8, "nether_bricks")
d.box(18, P, 8, 19, P, 8, "nether_bricks")
partition(20, 7, 20, 9, P, U, "white_concrete", WOOD)
partition(19, 9, 20, 9, P, U, "white_concrete", WOOD)
d.clear(19, P + 1, 7, 19, P + 3, 8)
d.clear(19, 1, 7, 19, P, 7)
d.box(19, 1, 7, 19, P, 7, "ladder[facing=south]")
d.set(19, P, 8, "nether_bricks")
d.clear(19, 1, 8, 19, 3, 13)
d.loot(14, P + 1, 5, "treasure", "south")

# ---- North-east pavilion: the premier's office

desk(78, 6, 78, 10, P + 1, "west", "dark_oak")
seat(80, P + 1, 8, "west", "black_wool")
d.set(78, P + 2, 7, "red_candle[candles=1,lit=false]")
screen(78, P + 2, 9, "east")
d.set(78, P + 2, 10, "white_carpet")
d.set(78, P + 2, 6, "polished_blackstone_button[face=floor,facing=north,powered=false]")
d.box(73, P + 1, 11, 75, P + 1, 11, stairs("light_gray_wool", "south"))
d.box(73, P + 1, 7, 75, P + 1, 7, stairs("light_gray_wool", "north"))
table(74, P + 1, 9)
for z in (5, 11):
    d.box(84, P + 1, z, 84, P + 4, z + 1, "bookshelf") if d.get(85, P + 3, z) in ("wall", "accent") else None
d.set(83, P + 1, 5, "potted_azalea_bush")
d.loot(83, P + 1, 12, "office", "west")

# ================================================================================================ Layer 13: private flats, the press, and those who write everything down

private_stair(5, 16, True)
private_stair(76, 16, False)
for x1, top in ((5, 11), (76, 82)):
    d.box(x1, P + 1, 15, x1 + 5, P + 5, 15, lambda x, y, z: "dark_oak_fence" if y == x - x1 + P + 2 else WOOD if y < x - x1 + P + 2 else None)
    d.clear(x1, U + 1, 16, x1 + 5, A + 3, 16)
    d.box(x1, U + 1, 14, x1 + 5, A - 1, 14, lambda x, y, z: "dark_oak_fence" if y == U + 1 else None)

inlay(3, 4, 17, 13, U, "wood", "green_wool")                    # The speaker's bedroom
line(3, 4, 17, 13, U, A, "white_terracotta", "stripped_birch_log[axis=y]", 1)
d.bed(9, U + 1, 6, "north", "green")
d.bed(10, U + 1, 6, "north", "green")
for x in (8, 11):
    d.box(x, U + 1, 5, x, U + 4, 5, "dark_oak_fence")
    d.box(x, U + 1, 7, x, U + 4, 7, "dark_oak_fence")
d.box(8, U + 5, 5, 11, U + 5, 7, "green_wool_slab[type=bottom]")
d.box(4, U + 1, 11, 4, U + 3, 12, "stripped_dark_oak_log[axis=y]") if d.get(2, U + 2, 11) == "wall" else None
seat(14, U + 1, 6, "west", "green_wool")
table(13, U + 1, 7)
hearth(17, 8, U, "west")
lamp(9, 10, U, 5)
d.loot(16, U + 1, 5, "home", "west")

inlay(70, 4, 84, 13, U, "birch_planks", "light_gray_wool")               # The premier's flat: toys on the carpet, cases half packed
line(70, 4, 84, 13, U, A, "white_concrete", "light_blue_terracotta", 1)
partition(78, 4, 78, 13, U, A, "white_concrete")
way(78, 11, U, "east", 1)
d.bed(82, U + 1, 6, "north", "blue")
d.bed(83, U + 1, 6, "north", "blue")
d.bed(80, U + 1, 6, "north", "yellow")
d.set(81, U + 1, 9, "brown_shulker_box")
d.set(82, U + 1, 9, "white_wool_slab[type=bottom]")
d.set(80, U + 1, 10, "red_shulker_box")
for x, z, c in ((79, 8, "red_wool"), (79, 9, "yellow_wool"), (74, 9, "lime_wool"), (75, 8, "light_blue_wool")):
    d.set(x, U + 1, z, c if x == 74 else c + "_slab[type=bottom]")
d.box(71, U + 1, 6, 71, U + 1, 9, stairs("light_gray_wool", "west"))
d.box(76, U + 1, 6, 76, U + 1, 8, "dark_oak_planks")
screen(76, U + 2, 7, "west")
table(73, U + 1, 6)
lamp(74, 8, U, 5)
lamp(81, 8, U, 5)
d.loot(83, U + 1, 12, "home", "west")

chequer(19, 7, 26, 16, U, WHITE, "lime_terracotta")                      # Bathroom, kitchen
line(19, 7, 26, 16, U, A, "white_concrete", "lime_terracotta", 2)
d.box(20, U + 1, 8, 22, U + 1, 9, "smooth_quartz")
d.set(21, U + 1, 8, "water_cauldron[level=3]")
d.set(20, U + 1, 9, "smooth_quartz_stairs[facing=west,half=bottom]")
d.set(25, U + 1, 9, "water_cauldron[level=2]")
d.set(25, U + 2, 9, "tripwire_hook[attached=false,facing=west]") if d.get(26, U + 2, 9) else None
d.set(25, U + 1, 11, "quartz_stairs[facing=east,half=bottom]")
lamp(22, 11, U, 5)
chequer(61, 7, 68, 16, U, WHITE, "orange_terracotta")
line(61, 7, 68, 16, U, A, "white_concrete", "orange_terracotta", 1)
for z, b in ((8, "smooth_quartz"), (9, "furnace[facing=west]"), (10, "smooth_quartz"), (11, "water_cauldron[level=1]"), (12, "smooth_quartz")):
    d.set(67, U + 1, z, b)
d.set(67, U + 2, 8, "potted_dandelion")
table(63, U + 1, 10)
seat(63, U + 1, 9, "south")
seat(63, U + 1, 11, "north")
d.loot(62, U + 1, 8, "kitchen", "south")
lamp(64, 11, U, 5)

# The reporters' room behind the chamber: every word was taken down here
d.box(29, U, 18, 58, U, 20, "wood")
way(43, 17, U, "north", 2, "dark_oak")
for x in range(35, 54, 3):
    if not 42 <= x <= 45:
        d.set(x, U + 1, 20, stairs("dark_oak", "south", True)) if x not in (31, 56) else None
        d.set(x, U + 2, 20, ("white_carpet", "stone_pressure_plate", "stone_pressure_plate")[x % 3])
        d.set(x + 1, U + 1, 20, stairs("dark_oak", "east"))
for x in (33, 39, 48, 54):
    lamp(x, 19, U, 5)
d.box(29, U + 1, 18, 29, U + 4, 20, FILES)
d.box(58, U + 1, 18, 58, U + 4, 20, FILES)
d.box(29, A, 18, 58, A, 20, "wood")                              # Over it a lumber room for old furniture
for x, y, z, b in ((36, 1, 18, stairs("green_wool", "south")), (37, 1, 18, stairs("green_wool", "east")), (38, 1, 18, "dark_oak_planks"), (38, 2, 18, stairs("dark_oak", "south", True)), (42, 1, 20, "smooth_quartz"), (42, 2, 20, "diorite_wall"), (45, 1, 18, "decorated_pot"),
                   (46, 1, 18, "red_wool"), (47, 1, 18, "barrel[facing=up]"), (50, 1, 20, "dark_oak_planks"), (51, 1, 20, "lectern[facing=north]"), (53, 1, 18, "bookshelf"), (53, 2, 18, "bookshelf"), (54, 1, 18, "bookshelf")):
    d.set(x, A + y, z, b)
d.loot(44, A + 1, 18, "treasure", "south")
for x in (34, 53):                                                     # Spotlights and a camera at the little openings high in the chamber
    pass

# ---- West wing: the newsroom, the radio, the whips, one tidy member

for z in (29, 36, 43):
    partition(4, z, 11, z, U, A, "white_concrete")
for z in (25, 32, 39, 46):
    way(12, z, U, "west", 1, "wood", open=z in (25, 46))
inlay(4, 18, 11, 28, U, "light_gray_concrete")
line(4, 18, 11, 28, U, A, "white_concrete", "orange_concrete", 1)
for z in (19, 22, 26):
    d.box(5, U + 1, z, 9, U + 1, z, stairs("birch", "south", True))
    for x in (5, 7, 9):
        screen(x, U + 2, z, "north") if (x + z) % 4 else d.set(x, U + 2, z, "white_carpet")
        seat(x, U + 1, z + 1, "north", ("orange_wool", "gray_wool", "black_wool")[(x + z) % 3])
for x, z in ((7, 21), (6, 24), (9, 24), (10, 27), (8, 24)):
    d.set(x, U + 1, z, "white_carpet") if d.get(x, U + 1, z) is None else None
d.loot(11, U + 1, 28, "office", "north")
lamp(7, 24, U, 5)
inlay(4, 30, 11, 35, U, "gray_wool")                                    # On air: the lamp over the door is out
line(4, 30, 11, 35, U, A, "purple_wool", "gray_wool", 1)
d.box(8, U + 1, 30, 8, U + 4, 35, lambda x, y, z: "light_gray_concrete" if y in (U + 1, U + 4) or z in (30, 35) else "glass")
d.clear(8, U + 1, 34, 8, U + 2, 34)
desk(6, 31, 6, 33, U + 1, "west")
d.set(6, U + 2, 32, "lightning_rod[facing=up]")
d.set(6, U + 2, 33, "white_carpet")
seat(5, U + 1, 32, "east", "black_wool")
d.box(9, U + 1, 31, 9, U + 1, 33, "black_concrete")
for z, b in ((31, "repeater[facing=east]"), (32, "comparator[facing=east]"), (33, "daylight_detector")):
    d.set(9, U + 2, z, b)
d.set(11, U + 4, 32, LAMP)
d.set(10, U + 1, 35, "jukebox")
inlay(4, 37, 11, 42, U, "dark_oak_planks", "red_wool")                  # Whips: a list of names, and one chair facing the desk
line(4, 37, 11, 42, U, A, "red_terracotta", WOOD, 2)
desk(6, 39, 6, 41, U + 1, "east")
seat(5, U + 1, 40, "east", "red_wool")
seat(9, U + 1, 40, "west")
d.set(6, U + 2, 40, "white_carpet")
d.set(6, U + 2, 41, "red_candle[candles=1,lit=false]")
d.box(6, U + 1, 37, 9, U + 3, 37, lambda x, y, z: ("green_concrete", "red_concrete", "white_concrete", "green_concrete")[(x * 3 + y) % 4])
lamp(7, 40, U, 5)
inlay(4, 44, 11, 49, U, "wood", "cyan_wool")
line(4, 44, 11, 49, U, A, "white_concrete", "cyan_terracotta", 1)
desk(6, 46, 6, 48, U + 1, "east")
seat(5, U + 1, 47, "east", "cyan_wool")
d.set(6, U + 2, 46, "potted_cornflower")
d.set(6, U + 2, 48, "bookshelf")
d.box(9, U + 1, 44, 11, U + 3, 44, "bookshelf")
d.loot(4, U + 1, 45, "office", "east")
lamp(8, 47, U, 5)

# ---- East wing: the barber of the house, and tea for those who came to listen

chequer(72, 18, 83, 22, U, WHITE, "red_terracotta")
partition(72, 23, 83, 23, U, A, "white_concrete")
line(72, 18, 83, 22, U, A, "white_concrete", "red_terracotta", 2)
way(73, 17, U, "north", 1)
for x in (76, 79, 82):
    d.set(x, U + 1, 21, stairs("red_wool", "north")) if x < 82 else None
    d.set(x, U + 1, 22, "smooth_quartz")
    d.set(x, U + 2, 22, f"{('light_blue', 'white', 'lime')[x % 3]}_candle[candles=3,lit=false]")
    d.box(x, U + 3, 22, x, U + 4, 22, "light_blue_stained_glass_pane")
d.set(74, U + 1, 22, "water_cauldron[level=2]")
d.set(83, U + 1, 19, "red_glazed_terracotta") if False else None
d.box(74, U + 1, 18, 76, U + 1, 18, stairs("wood", "north")) if d.get(75, U + 2, 17) else None
d.loot(82, U + 1, 19, "home", "west")
lamp(78, 20, U, 5)
inlay(72, 45, 83, 49, U, "dark_oak_planks", "yellow_terracotta")
line(72, 45, 83, 49, U, A, "yellow_terracotta", WOOD, 2)
way(73, 50, U, "south", 2)
d.box(80, U + 1, 46, 80, U + 1, 48, stairs("wood", "west", True))
d.set(80, U + 2, 47, "cake")
d.set(80, U + 2, 48, "decorated_pot")
d.set(82, U + 1, 47, "smoker[facing=west]")
for x in (75, 77):
    table(x, U + 1, 48)
    seat(x, U + 1, 47, "south")
lamp(76, 47, U, 5)
d.loot(82, U + 1, 49, "kitchen", "west")

# ---- South pavilions: the television studio; the smoking room with a billiard table

inlay(3, 51, 17, 64, U, "gray_concrete")
line(3, 51, 17, 64, U, A, "light_gray_concrete", "gray_wool", 1)
d.box(4, U, 52, 9, U, 58, "blue_wool")
d.box(3, U + 1, 52, 3, U + 5, 59, "lime_concrete")                      # The green wall
d.box(6, U + 1, 54, 6, U + 1, 57, "white_concrete")
d.box(6, U + 2, 54, 6, U + 2, 57, "light_blue_concrete_slab[type=bottom]")
seat(5, U + 1, 55, "east", "gray_concrete")
seat(5, U + 1, 56, "east", "gray_concrete")
for z in (53, 56, 59):                                                 # Cameras
    d.set(11, U + 1, z, "dark_oak_fence")
    d.set(11, U + 2, z, "dispenser[facing=west]")
    d.set(12, U + 2, z, "black_concrete")
for z in (53, 57):
    d.set(8, U + 5, z, LAMP)
    d.set(10, U + 5, z, LAMP)
d.box(9, U + 1, 62, 13, U + 1, 62, "black_concrete")
for x in (9, 11, 13):
    d.box(x, U + 2, 63, x, U + 3, 63, "black_stained_glass") if d.get(x, U + 2, 63) is None else None
    seat(x, U + 1, 61, "south", "gray_wool")
d.loot(16, U + 1, 52, "office", "west")

inlay(70, 51, 84, 64, U, "dark_oak_planks", "red_wool", 2)
line(70, 51, 84, 64, U, A, "green_terracotta", "dark_oak_planks", 2)
d.box(75, U + 1, 56, 78, U + 1, 59, "dark_oak_planks")
d.box(75, U + 1, 57, 78, U + 1, 58, "dark_oak_planks")
for x in range(74, 80):
    for z in range(56, 60):
        edge = x in (74, 79) or z in (56, 59)
        d.set(x, U + 1, z, "dark_oak_planks" if edge else "green_wool")
d.set(76, U + 2, 57, "red_candle[candles=3,lit=false]")
d.set(77, U + 2, 58, "white_candle[candles=1,lit=false]")
for x in (75, 78):
    hanging(x, 57, A, 1)
    hanging(x, 58, A, 1)
hearth(80, 51, U, "south")
for z in (54, 62):
    seat(82, U + 1, z, "west", "brown_wool")
    seat(82, U + 1, z + 1 if z < 60 else z - 1, "west", "brown_wool")
d.set(71, U + 1, 52, "chiseled_bookshelf[facing=east]")
d.box(71, U + 1, 53, 71, U + 1, 55, stairs("dark_oak", "east", True))
for z, c in ((53, "brown"), (54, "green"), (55, "orange")):
    d.set(71, U + 2, z, f"{c}_candle[candles=2,lit=false]")
d.loot(71, U + 1, 63, "home", "east")

# ================================================================================================ Layer 19: four lofts under the steep roofs

for x1, x2, z1, z2 in ((3, 17, 4, 16), (70, 84, 4, 16), (3, 17, 51, 64), (70, 84, 51, 64)):
    d.clear(x1, 25, z1, x2, 25, z2)
    d.clear(x1 + 4, 26, z1 + 4, x2 - 4, 34, z2 - 4)
    for x in (x1 + 3, x2 - 3):                                          # Rafters
        d.box(x, 25, z1, x, 25, z2, "stripped_dark_oak_log[axis=z]")
    mid = (x1 + x2) // 2
    d.box(x1, 25, (z1 + z2) // 2, x2, 25, (z1 + z2) // 2, "stripped_dark_oak_log[axis=x]")
    hanging(mid, (z1 + z2) // 2, 25, 1)

# Down to the terraces and across the roofs
for x in (13, 73):
    way(x, 50, A, "south", 2)
way(13, 17, A, "north", 1)
way(74, 17, A, "north", 1)
way(18, 11, A, "west", 1)
way(69, 11, A, "east", 1)

# South-west: the flags of every occasion, on rolls
for x in range(5, 13):
    d.box(x, A + 1, 52, x, A + 3, 52, ("red_wool", "white_wool", "blue_wool", "yellow_wool", "green_wool", "white_wool", "orange_wool", "black_wool")[x - 5])
d.box(4, A + 1, 52, 4, A + 4, 52, "dark_oak_planks")
d.box(13, A + 1, 52, 13, A + 4, 52, "dark_oak_planks")
d.box(4, A + 4, 52, 13, A + 4, 52, "dark_oak_slab[type=top]")
d.box(6, A + 1, 57, 11, A + 1, 59, "wood")
d.box(6, A + 2, 57, 11, A + 2, 59, lambda x, y, z: "yellow_carpet" if x < 8 else "green_carpet" if x < 10 else "white_carpet")
d.set(4, A + 1, 56, "loom[facing=east]")
d.set(4, A + 1, 57, "loom[facing=east]")
for x in (14, 15, 16):
    d.box(x, A + 1, 63, x, A + 5, 63, "dark_oak_fence")
d.loot(4, A + 1, 60, "home", "east")

# South-east: whoever watched the stars from here, and then the streets
d.box(76, A + 1, 58, 78, A + 1, 60, "dark_oak_planks")
d.box(77, A + 2, 59, 77, A + 3, 59, "copper_block")
for i in range(5):
    d.set(77, A + 3 + i, 59 + i if False else 59 + min(i, 4), "waxed_cut_copper" if i % 2 else "copper_block")
d.set(76, A + 3, 59, "grindstone[face=wall,facing=west]")
d.set(76, A + 1, 61, stairs("dark_oak", "north"))
d.box(82, A + 1, 54, 83, A + 1, 56, "gray_wool_slab[type=bottom]")
d.set(83, A + 2, 54, None)
d.box(80, A + 1, 52, 83, A + 1, 52, stairs("wood", "north", True))
d.set(81, A + 2, 52, "white_carpet")
d.set(82, A + 2, 52, "lectern[facing=south]")
d.loot(79, A + 1, 52, "tools", "south")
for z in (55, 58):
    d.box(83, A + 1, z, 83, A + 1, z + 1, "sandstone") if False else None

# North-west: the speaker's railway. Nobody was ever to know
d.box(4, A + 1, 5, 12, A + 1, 13, lambda x, y, z: "dark_oak_planks" if 7 <= x <= 9 and 8 <= z <= 13 and False else "green_concrete")
d.clear(7, A + 1, 8, 9, A + 1, 13)
for x in range(4, 13):
    for z in range(5, 14):
        if x in (4, 12) or z == 5 or z == 13 and x not in (7, 8, 9):
            shape = "east_west" if z in (5, 13) else "north_south"
            shape = {(4, 5): "south_east", (12, 5): "south_west"}.get((x, z), shape)
            d.set(x, A + 2, z, f"rail[shape={shape}]") if (x, z) != (4, 13) and (x, z) != (12, 13) else d.set(x, A + 2, z, "rail[shape=north_south]")
d.set(4, A + 2, 13, "rail[shape=north_south]")
for x, z, b in ((6, 7, "stone_brick_wall"), (10, 7, "brick_wall"), (11, 7, "bricks"), (6, 9, "moss_block"), (5, 8, "moss_block"), (6, 10, "moss_carpet"), (10, 10, "white_concrete"), (11, 11, "brick_wall"), (10, 12, "fern"), (6, 12, "fern"), (5, 11, "sea_pickle[pickles=1,waterlogged=false]")):
    d.set(x, A + 2, z, b)
d.set(8, A + 2, 6, "blue_concrete_slab[type=bottom]")
d.set(5, A + 3, 8, "moss_carpet")
d.set(10, A + 3, 10, "red_concrete_slab[type=bottom]")
for x, b in ((6, "black_concrete_slab[type=bottom]"), (7, "red_shulker_box"), (8, "green_concrete_slab[type=bottom]"), (9, "green_concrete_slab[type=bottom]")):
    d.set(x, A + 2, 5, b if x != 7 else "red_concrete_slab[type=bottom]")   # The train
d.loot(16, A + 1, 5, "treasure", "west")

# North-east: the last office of the state, with a radio on a crate
d.box(80, A + 1, 6, 82, A + 1, 6, stairs("wood", "south", True))
for x, b in ((80, "dispenser[facing=south]"), (81, "lightning_rod[facing=up]"), (82, "jukebox")):
    d.set(x, A + 2, 6, b)
seat(81, A + 1, 8, "north", "gray_wool")
d.bed(72, A + 1, 6, "north", "gray")
d.bed(74, A + 1, 6, "north", "green")
d.set(73, A + 1, 5, "barrel[facing=up]")
d.set(73, A + 2, 5, "white_candle[candles=3,lit=false]")
d.box(72, A + 1, 10, 72, A + 2, 12, mixed("barrel[facing=up]", "green_shulker_box", "barrel[facing=east]"))
d.set(78, A + 1, 10, "campfire[facing=north,lit=false]")
d.set(77, A + 1, 11, stairs("gray_wool", "south"))
d.set(79, A + 1, 11, "barrel[facing=up]")
for y in range(35, 44):
    d.set(77, y, 10, POST)
for y in (37, 40, 43):
    for x in (75, 76, 78, 79):
        d.set(x, y, 10, "iron_chain[axis=x]")
d.loot(83, A + 1, 13, "armory", "west")

# ================================================================================================ On the roofs

d.box(41, R, 21, 46, R, 22, "paving")
# West: vegetables where the balustrade keeps out the wind, water, bees
for z in (20, 26, 32, 42):
    d.box(5, A + 1, z, 11, A + 1, z + 2, "wood")
    d.box(6, A + 1, z + 1, 10, A + 1, z + 1, "farmland")
    crop = {20: "carrots[age=7]", 26: "potatoes[age=7]", 32: "wheat[age=7]", 42: "beetroots[age=3]"}[z]
    d.box(6, A + 2, z + 1, 10, A + 2, z + 1, crop)
d.box(5, A + 1, 37, 7, A + 1, 39, "dark_oak_fence")
d.box(5, A + 2, 37, 7, A + 4, 39, "wood")
d.box(6, A + 3, 38, 6, A + 4, 38, "water")
for x in (10, 12):
    d.set(x, A + 1, 38, "beehive[facing=south,honey_level=5]")
d.set(13, A + 1, 48, "barrel[facing=up]")
d.set(12, A + 1, 48, "composter")
d.loot(5, A + 1, 47, "tools", "south")
# East: a landing place painted in a hurry, and the luggage of those for whom there was no seat
for x in range(72, 84):
    for z in range(27, 40):
        q = math.hypot(x - 77.5, z - 33)
        if 4.6 < q <= 5.7 or x in (75, 80) and abs(z - 33) <= 2 or z == 33 and 75 <= x <= 80:
            d.set(x, A, z, "yellow_concrete" if q > 4.6 else WHITE)
for x, z, c in ((73, 42, "red"), (74, 42, "brown"), (74, 43, "blue"), (76, 41, "black"), (73, 44, "brown"), (79, 43, "white"), (72, 25, "green")):
    d.set(x, A + 1, z, c + "_shulker_box")
d.set(74, A + 2, 42, "black_shulker_box")
d.set(77, A + 1, 44, "yellow_wool_slab[type=bottom]")
d.loot(75, A + 1, 43, "home", "south")
d.box(83, A + 1, 20, 83, A + 6, 20, POST)
for i, c in enumerate(("orange_wool", "white_wool", "orange_wool")):
    d.set(82 - i, A + 6, 20, c)
# Behind the golden sun: a dry loft over the hall, where someone kept a lookout
for x in (31, 56):
    d.clear(x, 20, 52, x, 22, 55)
    d.set(x, A, 52, "wood")
    d.set(x, A, 53, "wood")
    d.set(x, A, 54, "wood")
d.box(33, 20, 64, 54, 20, 70, "wood")
d.bed(47, 21, 66, "north", "brown")
d.set(48, 21, 65, "barrel[facing=up]")
d.set(48, 22, 65, "white_candle[candles=2,lit=false]")
d.set(45, 21, 67, "campfire[facing=north,lit=false]")
d.loot(49, 21, 66, "treasure", "west")
d.set(41, 21, 66, "bookshelf")
d.set(41, 21, 67, "composter")
for x in (39, 48):                                                     # Slits beside the rays
    d.set(x, 23, 71, None)
    d.clear(x, 23, 71, x, 23, 72)
for x in (36, 51):
    d.set(x, R + 1, 20, "wood_stairs[facing=south,half=bottom]")
    d.set(x + 1, R + 1, 20, "wood_stairs[facing=south,half=bottom]")

for z1, z2, door in ((23, 26, 25), (47, 50, 48)):                      # From the roof into the drum
    d.clear(43, R + 1, z1, 44, R + 3, z2)
    d.box(43, R, z1, 44, R, z2, "paving")
    for x, s in ((42, "west"), (45, "east")):
        pass
    d.box(43, R + 4, door, 44, R + 4, door, "trim")
for z, inner, away in ((65, 64, 1), (3, 4, -1)):                        # Out to the balconies of the four pavilions
    for x in (10, 77):
        for zz in (z, inner):
            d.clear(x, P + 1, zz, x, P + 2, zz)
for x1, x2 in ((2, 18), (69, 85)):                                     # Closes the eaves
    for z1, z2 in ((3, 17), (50, 65)):
        for y in (26, 27):
            d.walls(x1, y, z1, x2, y, z2, lambda x, y, z: "wood" if d.get(x, y, z) is None else None)

# ================================================================================================ Ceilings, so that nobody looks up at the carpet of the room above

PLASTER, PLANKS = "white_concrete", "dark_oak_planks"
for x1, z1, x2, z2, level, what in (
        (3, 4, 17, 16, P, GREY), (19, 7, 26, 16, P, PLASTER), (28, 7, 59, 16, P, GREY), (61, 7, 68, 16, P, PLASTER), (70, 4, 84, 16, P, PLANKS),
        (4, 18, 15, 34, P, GREY), (4, 36, 15, 49, P, PLASTER), (72, 18, 83, 49, P, PLASTER), (28, 54, 59, 62, P, PLASTER), (3, 51, 17, 64, P, PLASTER), (70, 51, 84, 64, P, PLASTER), (29, 18, 58, 20, P, PLASTER),
        (3, 4, 17, 16, U, PLASTER), (19, 7, 26, 16, U, PLASTER), (61, 7, 68, 16, U, PLASTER), (70, 4, 84, 16, U, PLASTER), (4, 18, 15, 49, U, PLASTER), (72, 18, 83, 22, U, PLASTER), (72, 45, 83, 49, U, PLASTER),
        (3, 51, 17, 64, U, "light_blue_concrete"), (70, 51, 84, 64, U, PLASTER), (29, 18, 58, 20, U, PLASTER),
        (3, 4, 17, 16, A, PLASTER), (19, 7, 26, 16, A, PLASTER), (61, 7, 68, 16, A, PLASTER), (70, 4, 84, 16, A, PLASTER), (4, 18, 15, 49, A, PLASTER), (72, 18, 83, 22, A, PLASTER), (72, 45, 83, 49, A, PLASTER),
        (3, 51, 17, 64, A, "gray_concrete"), (70, 51, 84, 64, A, PLANKS), (29, 18, 58, 20, A, PLASTER)):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, level, z) is not None and d.get(x, level - 1, z) is None and d.get(x, level - 2, z) in (None, LAMP) or (d.get(x, level - 1, z) or "").startswith("iron_chain"):
                d.set(x, level - 1, z, what)
ring(-1, 8.4, P - 1, P - 1, lambda x, y, z: "gray_concrete" if d.get(x, y, z) is None else None)
ring(10.4, ROUND, P - 1, P - 1, lambda x, y, z: "light_gray_concrete" if d.get(x, y, z) is None else None)

# ================================================================================================ The grounds

def ground(x1, z1, x2, z2, block):
    """Paints the ground wherever nothing stands yet."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, 0, z) is None and d.get(x, 1, z) not in ("foundation",):
                d.set(x, 0, z, block)
            elif d.get(x, 0, z) is None:
                d.set(x, 0, z, "foundation")


def hedge(x1, z1, x2, z2, high=1):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, 1, z) is None:
                d.box(x, 1, z, x, high, z, "wood_leaves[persistent=true]")
                d.set(x, 0, z, "grass")


# ---- The two courts: under the old oak, and the members' terrace

for x1, x2 in ((17, 27), (60, 70)):
    for z in range(19, 53):
        for x in range(x1, x2 + 1):
            if d.get(x, 0, z) is None:
                d.set(x, 0, z, "paving")
for x in range(17, 28):                                                 # The oak on the arms of the state, in a ring of benches
    for z in range(19, 34):
        q = math.hypot(x - 22, z - 26)
        if q < 4.6:
            d.set(x, 0, z, "grass")
        elif q < 5.4:
            d.set(x, 0, z, "paving_2")
d.box(21, 1, 25, 23, 2, 27, "oak_log[axis=y]")
for x, z in ((20, 26), (24, 26), (22, 24), (22, 28)):
    d.set(x, 1, z, "oak_wood")
d.box(22, 3, 26, 22, 9, 26, "oak_log[axis=y]")
d.box(21, 3, 26, 21, 5, 26, "oak_log[axis=y]")
for a, b, c in (((22, 7, 26), (18, 10, 23), 0), ((22, 7, 26), (25, 10, 29), 0), ((22, 8, 26), (25, 11, 23), 0), ((22, 9, 26), (19, 12, 29), 0)):
    d.line(*a, *b, "oak_wood")
for cx, cy, cz, r in ((22, 13, 26, 3.6), (19, 11, 23, 2.7), (25, 11, 29, 2.6), (25, 12, 23, 2.6), (19, 13, 29, 2.6)):
    for x in range(cx - 4, cx + 5):
        for y in range(cy - 3, cy + 4):
            for z in range(cz - 4, cz + 5):
                if 18 <= x <= 26 and d.get(x, y, z) is None and math.dist((x, y * 1.2, z), (cx, cy * 1.2, cz)) < r + rnd.random() * 0.5:
                    d.set(x, y, z, "oak_leaves[persistent=true]")
for x, z, s in ((22, 21, "south"), (21, 21, "south"), (22, 31, "north"), (23, 31, "north")):
    seat(x, 1, z, s)
d.set(18, 1, 20, "lectern[facing=south]")
for x, z in ((18, 45), (18, 48), (26, 43), (26, 50)):
    tub(x, 1, z)
for z in (42, 46, 50):
    seat(21, 1, z, "east")
    seat(23, 1, z, "west")
    table(22, 1, z)
d.box(64, 0, 21, 68, 0, 33, "cobbles")                                  # East: bins, bicycles and coal to the north, tables to the south
for z in range(22, 32, 2):
    d.box(68, 1, z, 69, 1, z, "iron_bars[east=true,north=false,south=false,west=true]")
for x, z in ((62, 20), (63, 20), (62, 21)):
    d.set(x, 1, z, "barrel[facing=up]")
d.box(61, 1, 23, 61, 2, 25, "green_concrete")
d.box(61, 3, 23, 61, 3, 25, "polished_blackstone_slab[type=bottom]")
for x, z in ((64, 43), (67, 45), (64, 48), (67, 50)):
    table(x, 1, z, "white_carpet")
    d.set(x, 2, z, "wood_pressure_plate")
    seat(x - 1, 1, z, "east", "light_blue_wool")
    seat(x + 1, 1, z, "west", "light_blue_wool")
    d.box(x, 2, z, x, 3, z, "wood_fence")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(x + dx, 4, z + dz, ("white_wool_slab" if (dx + dz) % 2 else "light_blue_wool_slab") + "[type=bottom]")
for z in (42, 51):
    tub(61, 1, z)

# ---- Round the outside: railings and hedges along the side streets, the cars' way at the back

for x, inner in ((0, 1), (87, 86)):
    for z in range(0, 88):
        if d.get(x, 0, z) is None:
            d.set(x, 0, z, "paving")
    for z in range(19, 49):
        d.set(inner, 0, z, "grass")
        d.set(inner, 1, z, "wood_leaves[persistent=true]" if z % 6 else "trim")
        if z % 12 == 0:
            d.set(inner, 2, z, "trim_wall")
            d.set(inner, 3, z, LAMP)
        elif z % 6 == 0:
            d.set(inner, 2, z, slab("trim"))
ground(0, 0, 87, 5, "paving")
for x1, x2 in ((22, 28), (59, 65)):
    for z in range(1, 4):
        for x in range(x1, x2 + 1):
            d.set(x, 0, z, "grass")
            if z in (1, 3) or x in (x1, x2):
                d.set(x, 1, z, "wood_leaves[persistent=true]")
            else:
                d.set(x, 1, z, ("lily_of_the_valley", "white_tulip", "azure_bluet")[x % 3])
for x in (30, 37, 50, 57):
    d.set(x, 1, 1, "trim")
    d.set(x, 2, 1, "trim_wall")
    d.set(x, 3, 1, LAMP)
d.box(19, 0, 0, 19, 0, 5, "paving")

# ---- The forecourt

ground(27, 72, 60, 87, "paving")
for x in range(24, 64):
    for z in range(82, 88):
        if d.get(x, 1, z) is None:
            d.set(x, 0, z, "paving_2" if (x - 43) % 6 == 0 or (x - 44) % 6 == 0 or z in (82, 87) else "paving")
for side in (0, 1):
    fx = (lambda x: x) if side == 0 else (lambda x: 87 - x)
    for x in range(0, 27):
        for z in range(64, 88):
            px = fx(x)
            if d.get(px, 0, z) is None and d.get(px, 1, z) is None:
                border = x in (2, 24) or z in (69, 82)
                lawn = 2 < x < 24 and 69 < z < 82
                d.set(px, 0, z, "grass" if lawn else "paving_2" if border and 2 <= x <= 24 and 69 <= z <= 82 else "paving")
            elif d.get(px, 0, z) is None:
                d.set(px, 0, z, "foundation")
    for x in range(3, 24):                                             # A long pool in each lawn
        for z in range(70, 82):
            if 6 <= x <= 20 and 73 <= z <= 78:
                d.set(fx(x), 0, z, "trim" if x in (6, 20) or z in (73, 78) else "water")
    for x in (10, 16):
        d.set(fx(x), 0, 76, "trim")
        d.set(fx(x), 1, 76, "trim_wall")
        d.set(fx(x), 2, 76, slab("trim"))
    for x in (4, 22):
        for z in (71, 80):
            d.set(fx(x), 0, z, "grass")
    for i, x in enumerate(range(3, 25, 4)):                             # Flagpoles in the colours of the country: green, white, gold
        px = fx(x)
        d.set(px, 1, 85, "trim")
        d.box(px, 2, 85, px, 10, 85, "iron_bars[east=false,north=false,south=false,west=false]")
        d.set(px, 11, 85, "gold_block") if False else d.set(px, 11, 85, "lightning_rod[facing=up]")
        if i not in ((1, 4) if side == 0 else (3,)):
            for k in (1, 2, 3):
                if 0 <= px + k < 88:
                    for y, c in ((10, "green"), (9, "white"), (8, "yellow")):
                        d.set(px + k, y - (k == 3), 85, c + "_wool")
for x, z in ((4, 71), (22, 71), (4, 80), (65, 71), (83, 71), (83, 80)):
    d.tree(x, 1, z, 5, 2.5)


def barrier(x1, z1, x2, z2):
    """Concrete blocks to stop a lorry."""
    along = "east" if z1 == z2 else "south"
    d.box(x1, 1, z1, x2, 1, z2, "light_gray_concrete")
    d.box(x1, 2, z1, x2, 2, z2, "light_gray_concrete_slab[type=bottom]")


for x in (26, 30, 34, 38, 47, 51, 55, 59):
    barrier(x, 86, x + 2, 86)
for x in (41, 45):
    barrier(x, 84, x + 1, 84)


def tent(x, z, colour, stripe=None):
    """A ridge tent, four long, open to the south."""
    for i in range(4):
        c = stripe if stripe and i % 2 else colour
        d.set(x, 1, z + i, stairs(c + "_wool", "east"))
        d.set(x + 3, 1, z + i, stairs(c + "_wool", "west"))
        d.set(x + 1, 2, z + i, stairs(c + "_wool", "east"))
        d.set(x + 2, 2, z + i, stairs(c + "_wool", "west"))
    d.box(x + 1, 1, z, x + 2, 1, z, colour + "_wool")
    d.set(x + 1, 1, z + 1, "gray_carpet")


# The camp of those who came to be heard, on the west lawn
tent(8, 79, "orange")
tent(14, 79, "light_blue", "white")
tent(18, 69, "red")
tent(12, 68, "yellow", "lime")
d.box(7, 1, 70, 9, 1, 70, "wood_stairs[facing=north,half=top]")
d.set(7, 2, 70, "cauldron")
d.set(8, 2, 70, "decorated_pot")
d.set(5, 1, 74, "campfire[facing=north,lit=false]")
for x, z, s in ((4, 74, "east"), (5, 76, "north")):
    seat(x, 1, z, s)
for x in (4, 10):                                                      # A banner between two poles, its words long washed off
    d.box(x, 1, 83, x, 5, 83, "wood_fence")
d.box(5, 4, 83, 9, 5, 83, "white_wool")
for x, y in ((5, 5), (6, 4), (7, 5), (8, 4), (8, 5)):
    d.set(x, y, 83, "red_wool")
for x, z in ((12, 83), (18, 83), (21, 78)):
    d.set(x, 1, z, "wood_fence")
    d.set(x, 2, z, "wood_fence")
    d.set(x, 3, z, "white_wool")
d.loot(17, 1, 73, "home", "south")


def carrier(x, z):
    """An armoured carrier with its nose to the south, ten long, five wide."""
    hull, dark = "green_terracotta", "black_concrete"
    for wz in (z + 1, z + 4, z + 7):
        for wx in (x, x + 4):
            d.set(wx, 1, wz, "coal_block")
            d.set(wx, 1, wz + 1, "coal_block") if wz == z + 4 else None
    d.box(x + 1, 1, z, x + 3, 1, z + 8, dark)
    d.box(x, 2, z, x + 4, 2, z + 8, hull)
    d.box(x + 1, 2, z + 1, x + 3, 2, z + 6, "gray_concrete")
    d.box(x + 1, 3, z, x + 3, 3, z + 6, hull)
    d.box(x + 1, 3, z + 7, x + 3, 3, z + 7, stairs("mossy_stone_brick", "north"))
    d.box(x, 2, z + 9, x + 4, 2, z + 9, stairs("mossy_stone_brick", "north", True))
    d.box(x + 1, 3, z + 1, x + 3, 3, z + 5, hull)
    d.clear(x + 1, 2, z, x + 3, 3, z + 4)                                # The troop bay, open at the back
    d.box(x + 1, 1, z, x + 3, 1, z + 4, "gray_concrete")
    for side in (x, x + 4):
        d.box(side, 3, z, side, 3, z + 5, hull)
    d.box(x, 4, z, x + 4, 4, z + 6, slab("mossy_stone_brick"))
    d.box(x + 2, 4, z + 4, x + 3, 4, z + 5, hull)
    d.set(x + 2, 5, z + 4, "iron_trapdoor[facing=north,half=bottom,open=true]")
    d.box(x + 2, 4, z + 6, x + 2, 4, z + 8, "lightning_rod[facing=south]")
    d.set(x + 1, 2, z + 4, "green_wool_stairs[facing=north,half=bottom]") if False else None


carrier(62, 77) if False else carrier(70, 70 - 0)
panel_turrets()
d.save()
