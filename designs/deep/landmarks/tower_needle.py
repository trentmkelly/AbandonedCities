import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

# A slender needle. A ledge of red metal winds around it from the street to the neck: people walked up on it, and a line of light runs along
# the wall beside it. Half a turn behind it winds a band of windows, so every flat has its window and its door somewhere else.
S = 13
C = 6
d = Design("tower_needle", "Needle", type="home", size=S, world="deep")
LIGHT, GLOW, PANE = "pearlescent_froglight[axis=y]", "sea_lantern", "light_blue_stained_glass"
PITCH = 12.0
START = math.radians(90)  # the ledge leaves the ground at the front, to the south
# (up to this layer, radius). Only radii whose circles come out round in blocks
PROFILE = [(1, 4.5), (2, 3.7), (6, 3.2), (8, 3.7), (10, 4.3), (12, 4.5), (19, 5.1), (21, 4.5), (23, 4.3), (26, 3.7), (28, 3.2), (30, 2.3), (34, 1.5), (39, .5)]
FLOORS = [7, 12, 17, 22]
TOP = 27  # the ceiling of the highest flat


def radius(y):
    return next(r for top, r in PROFILE if y <= top)


def turn(x, z):
    return (math.atan2(z - C, x - C) - START) % math.tau


def winding(x, z, y, shift=0.0):
    """How far y lies above the closest winding of the ledge."""
    base = (turn(x, z) / math.tau + shift) * PITCH + 1
    return y - (base + round((y - base) / PITCH) * PITCH)


def cells(r, inner=-1.0):
    return [(x, z) for x in range(S) for z in range(S) if inner < math.hypot(x - C, z - C) <= r]


# The ground: rings of light in the sand
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "floor" if r < 3.8 else "paving_2" if r < 5.1 else GLOW if r < 6.1 and (x + z) % 2 == 0 and abs(x - C) > 1 else "paving" if r < 6.6 else "grass")
d.box(C - 1, 0, 9, C + 1, 0, 12, "paving_2")

# The shell
for y in range(1, 40):
    r = radius(y)
    inner = min(radius(min(39, y + 1)), radius(max(1, y - 1)), r) - 1
    for x, z in cells(r):
        far = math.hypot(x - C, z - C)
        if far <= inner and y < TOP:
            continue
        above, glass = winding(x, z, y), winding(x, z, y, .5)
        if y > 34:
            block = GLOW
        elif y == 34:
            block = "roof"
        elif 1 <= above < 2 and far > r - 1:
            block = LIGHT
        elif 0 <= glass < 2.4 and 7 < y < TOP - 1:
            block = PANE
        else:
            block = "wall"
        d.set(x, y, z, block)
    for x, z in cells(r + 1.3, r):
        above = winding(x, z, y)
        if -.5 <= above < .5 and 1 < y < 31:
            d.set(x, y, z, slab("roof", top=above < 0))

# The tip, and a ring that hangs around the neck and touches nothing
d.set(C, 40, C, "end_rod[facing=up]")
for x, z in cells(4.5, 3.7):
    d.set(x, 34, z, GLOW if x == C or z == C else slab("roof", top=True))

# Floors, and a hole in each for whoever comes swimming, a different place every time
HOLES = {7: (C + 1, C + 1), 12: (C - 3, C - 1), 17: (C + 1, C - 3), 22: (C - 1, C + 1)}
for y in FLOORS:
    for x, z in cells(radius(y) - 1):
        d.set(x, y, z, "floor")
    hx, hz = HOLES[y]
    d.clear(hx, y, hz, hx + 1, y, hz + 1)

# Doors: three wide and three high at the front, and one wherever the ledge passes a floor
d.clear(C - 1, 1, 8, C + 1, 3, 12)
for x in (C - 2, C + 2):
    d.box(x, 1, 9, x, 3, 9, "trim")
    d.set(x, 1, 10, "trim")
d.box(C - 2, 4, 9, C + 2, 4, 9, "trim")
d.set(C, 4, 9, GLOW)
for y in FLOORS:
    a = START + (y % PITCH) / PITCH * math.tau
    for up in (1, 2, 3):
        for x, z in cells(radius(y + up) + .05, radius(y + up) - 2):
            off = (x - C) * -math.sin(a) + (z - C) * math.cos(a)
            ahead = (x - C) * math.cos(a) + (z - C) * math.sin(a)
            if abs(off - .3) < 1.05 and ahead > 0 and (up < 3 or abs(off) < .6):
                d.clear(x, y + up, z, x, y + up, z)

# One lamp to a room, in the middle of its ceiling
for y in FLOORS + [TOP]:
    d.set(C, y, C, "waxed_copper_bulb[lit=true]")

# Below, only a bench around the wall, and the way up
for z in (5, 6, 7):
    d.set(4, 1, z, stairs("trim", "west"))
    d.set(8, 1, z, stairs("trim", "east"))
d.set(C, 1, 4, "amethyst_cluster[facing=up]")

# 7: the kitchen. The wall leans outwards here, and its foot serves as a shelf
for z, block in ((5, "waxed_copper_grate"), (6, "trim"), (7, "barrel[facing=up]")):
    d.set(4, 8, z, block)
d.set(4, 9, 5, "decorated_pot")
d.set(3, 9, 6, "sea_pickle[pickles=3]")
d.set(3, 9, 7, "decorated_pot")
d.set(4, 9, 7, slab("trim"))
d.set(6, 8, 8, "trim_wall")
d.set(6, 9, 8, slab("trim"))
d.set(5, 8, 8, stairs("wood", "west"))
d.set(9, 9, 6, "sea_pickle[pickles=2]")

# 12: the bedroom, the widest of them
d.bed(5, 13, 4, "north", "light_blue")
d.bed(6, 13, 4, "north", "light_blue")
for x in (4, 7):
    d.set(x, 13, 3, "amethyst_block")
    d.set(x, 14, 3, "amethyst_cluster[facing=up]")
d.box(5, 15, 3, 6, 15, 3, slab("roof", top=True))
d.loot(9, 13, 5, "home", "west")
d.set(9, 13, 4, "trim")
d.set(9, 14, 4, "decorated_pot")
d.set(9, 13, 7, stairs("wood", "east"))
d.set(8, 13, 8, "trim_wall")
d.set(8, 14, 8, slab("trim"))
d.set(3, 13, 8, "wood_shelf[facing=east]")

# 17: where crystals were grown, from a seed on the left to a finished one on the right
for x, block in zip(range(4, 9), ("small_amethyst_bud[facing=up]", "medium_amethyst_bud[facing=up]", "large_amethyst_bud[facing=up]", "amethyst_cluster[facing=up]", "amethyst_block")):
    d.set(x, 18, 9, "roof")
    d.set(x, 19, 9, block)
d.set(8, 20, 9, "amethyst_cluster[facing=up]")
d.set(3, 18, 7, "stonecutter[facing=east]")
d.set(3, 18, 8, "barrel[facing=up]")
d.set(9, 18, 7, "grindstone[face=floor,facing=west]")
d.set(9, 18, 8, "trim")
d.set(9, 19, 8, "blue_ice")
d.set(3, 18, 5, stairs("wood", "west"))

# 22: a study with a spyglass as long as a man, which looks up at stars that are gone
d.set(4, 23, 5, "chiseled_bookshelf[facing=east]")
d.set(4, 24, 5, "chiseled_bookshelf[facing=east]")
d.loot(4, 23, 7, "records", "east")
d.set(4, 23, 6, "chiseled_bookshelf[facing=east]")
d.set(4, 24, 6, "lodestone")
d.set(7, 23, 4, "trim_wall")
d.set(7, 24, 4, "waxed_lightning_rod[facing=north]")
d.set(7, 24, 5, "waxed_lightning_rod[facing=north]")
d.set(5, 23, 4, "lectern[facing=south]")
d.set(5, 23, 5, stairs("wood", "south"))
d.save()
