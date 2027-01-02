"""The loading station of the mine: ore comes down from the pit on a belt and leaves by train.

  North    the belt gallery on its trestles, climbing towards the silos | hut of the track gang | stair tower
  Middle   three silos over the siding, with a wagon under each; on top of them the head house: shuttle belt, sampling room
  South    zigzag stairs, dispatcher's cabin on brackets | the main line with a shunter | level crossing
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from mine_crusher_kit import *

d = Design("mine_loadout", "Ore loading station", size=49, world="site")
t = Tools(d)
SIDING, MAIN = 30, 43
SILOS = (9, 24, 39)
R, INNER = 7, 5.45
TOP = 29                                                             # Floor of the head house
RAIL = "rail[shape=east_west]"

# ------------------------------------------------------------------------------------------------ Ground and tracks


def yard(x, y, z):
    c = chance(x // 2, 0, z // 2, 7) * 0.5 + chance(x, 0, z, 8) * 0.5
    return "gravel" if c < 0.42 else "cobbles" if c < 0.62 else "coarse_dirt" if c < 0.7 else "tuff" if c < 0.78 else "gravel"


d.box(0, 0, 0, 48, 0, 48, yard)
d.box(0, 0, 47, 48, 0, 48, "paving")
d.box(20, 0, 36, 28, 0, 48, "road")
d.box(14, 0, 36, 27, 0, 39, "paving")
d.box(15, 0, 22, 18, 0, 39, "paving")
d.box(15, 0, 12, 27, 0, 22, "paving")
for z in (SIDING, MAIN):
    d.box(0, 0, z - 2, 48, 0, z + 2, "gravel")
    for x in range(0, 49, 2):
        d.box(x, 0, z - 1, x, 0, z + 1, log("spruce_log", "z"))
    d.box(0, 1, z, 48, 1, z, RAIL)
d.box(21, 0, MAIN - 2, 27, 0, MAIN + 2, "spruce_planks")            # Level crossing
d.box(15, 0, SIDING - 2, 18, 0, SIDING + 2, "spruce_planks")

# ------------------------------------------------------------------------------------------------ Silos


def shell_z(a):
    """How far the outer wall of a silo stands from its middle, `a` blocks beside it."""
    return max(c for c in range(0, R + 1) if math.hypot(a, c) <= R + 0.3)


def silo(cx, fill):
    cz = SIDING
    inside = {}
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            n = math.hypot(x - cx, z - cz)
            if n > R + 0.3:
                continue
            d.set(x, 0, z, "smooth_stone" if abs(z - cz) > 3 else d.get(x, 0, z))
            if n > INNER:
                for y in range(1, TOP):
                    if y < 9 and abs(z - cz) <= 3 - max(0, y - 7):   # The train goes through here
                        continue
                    if y < 9 and abs(x - cx) <= 2:                   # And people through here
                        continue
                    block = "foundation" if y < 3 else "trim" if y in (9, 10, 16, TOP - 1) else ORANGE if y == 24 and n > 6.2 else BLACK if y == 25 and n > 6.2 else "paving"
                    d.set(x, y, z, block)
            else:
                inside[x, z] = n
                # The funnel: a slanted floor, thick enough to look heavy from below
                low = 7 + max(0, (n - 1.5)) * 0.9
                if n > 1.5:
                    d.box(x, math.ceil(low - 0.5), z, x, math.ceil(low + 0.9), z, STEEL)
                    d.set(x, math.ceil(low + 0.9), z, IRON)
                else:
                    d.box(x, 7, z, x, 8, z, "air")
    for y in (7, 8):                                                 # The spout
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                if max(abs(x - cx), abs(z - cz)) == 2 and abs(x - cx) + abs(z - cz) < 4:
                    d.set(x, y, z, ORANGE if y == 7 else STEEL)
    for (x, z), n in inside.items():
        floor = math.ceil(7 + max(0, n - 1.5) * 0.9 + 0.9) + 1 if n > 1.5 else 8
        if fill:
            peak = 2 * (fill - n * 0.55) + chance(x, 1, z) * 0.8
            d.box(x, floor, z, x, int(peak // 2), z, ore)
            if peak % 2 >= 1:
                d.set(x, int(peak // 2) + 1, z, ore_slab)
        d.set(x, TOP - 1, z, "smooth_stone")
    if fill:
        d.box(cx - 1, 7, cz - 1, cx + 1, 7, cz + 1, GRATE)
    for y in range(9, TOP + 1):                                      # Ladder down from the hatch
        at = (cx + 3, y, cz - 4)
        here = d.get(*at)
        if y > 11 and (here is None or y >= TOP - 1 or here == "air"):
            d.set(*at, "ladder[facing=south]")
    # A ring of stone under the head house, and the sign of the mine: on the west one in the north, on the east one in the south
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            if R + 0.3 < math.hypot(x - cx, z - cz) <= R + 1.2 and 0 <= x <= 48 and d.get(x, TOP - 1, z) is None:
                d.set(x, TOP - 1, z, slab("trim", top=True))
                if d.get(x, 9, z) is None and abs(z - cz) > 3:
                    d.set(x, 9, z, slab("trim", top=True))
    for s in (-1, 1):
        for a in range(-6, 7):
            for b in range(-6, 7):
                n = abs(a) + abs(b)
                if cx == SILOS[1 + s] and n <= 6:
                    d.set(cx + a, 19 + b, cz + s * shell_z(a), ORANGE if 4 <= n < 6 else BLACK)


silo(SILOS[0], 27.5)
silo(SILOS[1], 0)
silo(SILOS[2], 18.5)


def surface(x, z):
    """The first free layer over the ore in a silo."""
    return max(y for y in range(9, 27) if d.get(x, y, z)) + 1


# In the half-full one somebody has made himself at home
for x, z, b in ((40, 27, "orange_carpet"), (39, 27, "orange_carpet"), (38, 27, stairs("spruce", "west")), (40, 33, "barrel[facing=up]"), (41, 33, "barrel[facing=up]")):
    y = surface(x, z)
    if "slab" in d.get(x, y - 1, z):
        y -= 1
    d.set(x, y, z, b)
d.loot(39, surface(39, 34), 34, "treasure", "north")
for cx in SILOS:                                                     # Lamps over the spouts and under the arches
    for z in (SIDING - 6, SIDING + 6):
        d.set(cx, 8, z, LAMP)
        for x in range(cx - 2, cx + 3):
            if d.get(x, 8, z) is None:
                d.set(x, 8, z, "trim")
    for x in (cx - 5, cx + 5):
        d.set(x, 8, SIDING, LAMP)

# ------------------------------------------------------------------------------------------------ The train


def wagon(x1, load):
    """A hopper wagon, thirteen long and five wide, on the siding. `load` from 0 to 1."""
    x2, z1, z2 = x1 + 12, SIDING - 2, SIDING + 2
    for x in (x1 + 1, x1 + 3, x2 - 3, x2 - 1):                       # Wheels
        for z in (SIDING - 1, SIDING + 1):
            d.set(x, 1, z, "polished_blackstone")
    for x in (x1 + 2, x2 - 2):
        d.box(x, 1, z1 + 1, x, 1, z2 - 1, None)
        d.set(x, 1, SIDING - 1, slab(STEEL, top=True))
        d.set(x, 1, SIDING + 1, slab(STEEL, top=True))
    d.box(x1, 2, z1, x2, 2, z2, BLACK)
    for x in range(x1, x2 + 1):
        rib = (x - x1) % 3 == 0
        for z in (z1, z2):
            d.box(x, 3, z, x, 5, z, BLACK if rib else ORANGE)
    for x in (x1, x2):
        d.box(x, 3, z1, x, 5, z2, ORANGE)
        d.box(x, 3, SIDING, x, 5, SIDING, BLACK)
    d.box(x1 + 1, 3, z1 + 1, x2 - 1, 5, z2 - 1, None)
    d.clear(x1 + 1, 3, z1 + 1, x2 - 1, 6, z2 - 1)
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            h = load(x - x1 - 6, z - SIDING)
            h = round(2 * (h + 0.35 * chance(x, 2, z)))
            if h > 1:
                d.box(x, 3, z, x, 2 + h // 2, z, ore)
            if h % 2 and h > 0:
                d.set(x, 3 + h // 2, z, ore_slab)
    for x, s in ((x1 - 1, "west"), (x2 + 1, "east")):                # Buffers
        for z in (z1 + 1, z2 - 1):
            d.set(x, 2, z, f"polished_blackstone_button[face=wall,facing={s}]")
    d.set(x1 + 1, 1, z2 + 1, "spruce_planks")                        # A box to step on, and a ladder on either side of the wall
    d.box(x1 + 1, 2, z2 + 1, x1 + 1, 5, z2 + 1, "ladder[facing=south]")
    for x in (x1 + 1, x2 - 1):
        for y in (3, 4, 5):
            if "slab" in (d.get(x, y, z2 - 1) or "slab"):
                d.set(x, y, z2 - 1, "ladder[facing=north]")


wagon(3, lambda a, b: 3.7 - abs(a) * 0.14 - abs(b) * 0.35)
wagon(18, lambda a, b: max(0, 1.9 - abs(a) * 0.3 - abs(b) * 0.3))
wagon(33, lambda a, b: 0)
d.loot(43, 3, SIDING, "warehouse", "west")
d.box(31, 2, SIDING, 32, 2, SIDING, "iron_chain[axis=x]")


def shunter(x1, z):
    """A small diesel engine: long hood in the west, cab in the east."""
    x2 = x1 + 12
    for x in (x1 + 1, x1 + 2, x1 + 5, x1 + 6, x2 - 3, x2 - 2):
        for s in (-1, 1):
            d.set(x, 1, z + s, "polished_blackstone")
    d.box(x1, 2, z - 2, x2, 2, z + 2, BLACK)
    d.box(x1, 2, z - 2, x1, 2, z + 2, hazard)
    d.box(x2, 2, z - 2, x2, 2, z + 2, hazard)
    d.box(x1 + 1, 3, z - 1, x1 + 7, 4, z + 1, ORANGE)
    d.box(x1 + 1, 5, z - 1, x1 + 7, 5, z + 1, slab("polished_blackstone"))
    d.box(x1 + 1, 3, z, x1 + 1, 4, z, "polished_blackstone_bricks")
    for x in (x1 + 3, x1 + 5):
        for s, side in ((-1, "north"), (1, "south")):
            d.set(x, 3, z + s, BLACK)
            d.set(x, 4, z + s, BLACK)
    d.set(x1 + 3, 5, z, STEEL)
    d.set(x1 + 3, 6, z, "polished_blackstone_wall")
    d.set(x1, 3, z - 1, LAMP)
    d.set(x1, 3, z + 1, LAMP)
    for x in range(x1 + 1, x1 + 8):
        for s in (-2, 2):
            d.set(x, 3, z + s, BARS)
    a, b = x1 + 8, x2 - 1
    d.walls(a, 3, z - 2, b, 6, z + 2, ORANGE)
    d.box(a, 5, z - 1, a, 5, z + 1, GLASS)
    d.box(b, 5, z - 1, b, 5, z + 1, GLASS)
    for s in (-2, 2):
        d.box(a + 1, 5, z + s, b - 1, 5, z + s, GLASS)
    d.box(a - 1, 7, z - 2, b + 1, 7, z + 2, slab("polished_blackstone"))
    d.box(a + 1, 3, z + 2, a + 1, 4, z + 2, "air")
    d.clear(a + 1, 3, z + 2, a + 1, 4, z + 2)
    d.set(a + 1, 2, z + 2, BLACK)
    d.set(a + 1, 1, z + 3, slab(STEEL))
    d.set(a + 1, 2, z + 3, None)
    d.set(a + 1, 1, z + 3, stairs("polished_blackstone", "north"))
    d.set(b - 1, 3, z - 1, stairs("dark_oak", "east"))
    d.set(a + 1, 3, z - 1, "polished_blackstone")
    d.set(a + 1, 4, z - 1, "lever[face=floor,facing=west]")
    d.loot(b - 1, 3, z + 1, "tools", "west")


shunter(4, MAIN)

# ------------------------------------------------------------------------------------------------ Head house on the silos

X1, X2, Z1, Z2, EAVES = 3, 45, 25, 35, 36
d.box(X1, TOP, Z1, X2, TOP, Z2, lambda x, y, z: "trim" if x in (X1, X2) or z in (Z1, Z2) else "smooth_stone")
for cx in SILOS:
    d.set(cx + 3, TOP, SIDING - 4, "ladder[facing=south]")
    d.set(cx + 3, TOP, SIDING - 5, "trim")
for x in (16, 17, 31, 32):                                           # Girders where the silos do not carry it
    d.box(x, TOP - 1, Z1, x, TOP - 1, Z2, STEEL)
d.walls(X1, TOP + 1, Z1, X2, EAVES, Z2, "wall")
PIERS = (3, 10, 17, 24, 31, 38, 45)
for side, plane in (("north", Z1), ("south", Z2)):
    put = t.face(side, plane)
    for p in PIERS:
        for y in range(TOP + 1, EAVES):
            put(p, y, 1, "accent")
        put(p, TOP, 1, stairs("trim", opposite(side), top=True))
        put(p, EAVES, 1, "trim")
    for a in range(X1, X2 + 1):
        if a not in PIERS:
            put(a, EAVES, 1, stairs("trim", opposite(side), top=True))
    for p in PIERS[:-1]:
        for a in range(p + 2, p + 6):
            for y in range(TOP + 3, TOP + 6):
                put(a, y, 0, GLASS)
            put(a, TOP + 2, 1, slab("trim", top=True))
            put(a, TOP + 6, 0, "trim")
for side, plane in (("west", X1), ("east", X2)):
    put = t.face(side, plane)
    for a in (Z1, Z2):
        for y in range(TOP, EAVES + 1):
            put(a, y, 1, "accent")
    for a in range(SIDING - 3, SIDING + 4):
        for y in range(TOP + 2, TOP + 6):
            put(a, y, 0, GLASS if abs(a - SIDING) != 2 else "accent")
        put(a, TOP + 6, 0, "trim")
for z in range(Z1 - 2, Z2 + 3):                                      # Its roof
    i = min(z - Z1 + 2, Z2 + 2 - z)
    h = EAVES + i // 2
    for x in range(X1 - 1, X2 + 2):
        d.set(x, h, z, "roof" if i % 2 else slab("roof"))
    for x in (X1, X2):
        if i > 1:
            d.box(x, EAVES, z, x, h - 1, z, "wall")
for z in (Z1, Z2):
    d.box(X1, EAVES, z, X2, EAVES, z, "trim")

# The tower in the middle, where the belt from the pit ends
A1, A2, B1, B2, CROWN = 18, 30, 23, 36, 42
d.clear(A1 + 1, EAVES, B1 + 1, A2 - 1, EAVES + 6, B2 - 1)
d.walls(A1, EAVES, B1, A2, CROWN, B2, "wall")
d.box(A1, TOP, B1, A2, TOP, Z1, "smooth_stone")
d.walls(A1, TOP + 1, B1, A2, EAVES, B1, "wall")
d.box(A1, TOP + 1, B1, A1, EAVES, Z1, "wall")
d.box(A2, TOP + 1, B1, A2, EAVES, Z1, "wall")
d.clear(A1 + 1, TOP + 1, B1 + 1, A2 - 1, EAVES, Z1)
d.box(A1, TOP + 1, B2, A2, EAVES, B2, None)
for x in (A1, A2):
    for z in (B1, B2):
        d.box(x, TOP + 1, z, x, CROWN + 1, z, "accent")
        s = "north" if z == B1 else "south"
        t.face(s, z)(x, TOP, 0, "trim")
d.box(A1, TOP, B2, A2, TOP, B2, "trim")
d.box(A1, TOP + 1, B2, A2, EAVES - 1, B2, lambda x, y, z: "accent" if x in (A1, A2) else None)
d.clear(A1 + 1, TOP + 1, Z2 + 1, A2 - 1, EAVES - 1, Z2 + 1)
for side, plane in (("north", B1), ("south", B2)):
    for a in range(A1 + 1, A2):
        t.face(side, plane)(a, EAVES, 0, "trim")
for side, plane, marks in (("west", A1, range(B1 + 2, B2 - 1)), ("east", A2, range(B1 + 2, B2 - 1))):
    for a in marks:
        if a % 4 != 1:
            for y in range(EAVES + 4, CROWN):
                t.face(side, plane)(a, y, 0, GLASS)
for a1, a2 in ((20, 22), (24, 24), (26, 28)):                         # A tall window over the forecourt
    for a in range(a1, a2 + 1):
        d.box(a, EAVES + 2, B2, a, CROWN - 1, B2, GLASS)
        d.set(a, EAVES + 1, B2 + 1, slab("trim", top=True))
        d.set(a, CROWN, B2, "trim")
        if a != 24:
            d.box(a, EAVES + 2, B1, a, CROWN - 1, B1, GLASS)
            d.set(a, EAVES + 1, B1 - 1, slab("trim", top=True))
            d.set(a, CROWN, B1, "trim")
# A flat hipped roof with a mast
d.box(A1 - 1, CROWN + 1, B1 - 1, A2 + 1, CROWN + 1, B2 + 1, "roof")
d.box(A1 + 1, CROWN + 2, B1 + 1, A2 - 1, CROWN + 2, B2 - 1, slab("roof"))
d.walls(A1 - 1, CROWN + 1, B1 - 1, A2 + 1, CROWN + 1, B2 + 1, slab("trim"))
d.box(24, CROWN + 2, SIDING, 24, CROWN + 4, SIDING, "polished_blackstone_wall")
d.set(24, CROWN + 5, SIDING, LAMP)
d.clear(A1 + 1, CROWN, B1 + 1, A2 - 1, CROWN, B2 - 1)
for x in (21, 27):
    for z in (26, 34):
        d.set(x, CROWN, z, LAMP)

# ------------------------------------------------------------------------------------------------ The gallery from the north


def base(z):
    """The layer of the gallery's floor: one up for every two blocks."""
    return 18 + z // 2


def steel_leg(x1, x2, z, high):
    d.line(x1, 1, z, x2, high, z, STEEL)
    d.line(x1, 1, z + 1, x2, high, z + 1, STEEL)


for z in (3, 11):                                                    # Trestles
    high = base(z) - 2
    steel_leg(18, 21, z, high)
    steel_leg(30 if z < 11 else 27, 27, z, high)
    for y in range(3, high - 3, 6):
        w = round(3 * (1 - (y - 1) / (high - 1)))
        w2 = round(3 * (1 - (y + 5) / (high - 1)))
        a, b = 21 - w, (27 + w if z < 11 else 27)
        d.box(a, y, z, b, y, z, STEEL)
        d.line(a, y, z, 27 + (w2 if z < 11 else 0), y + 6, z, STEEL)
        d.line(b, y, z + 1, 21 - w2, y + 6, z + 1, STEEL)
    d.box(17, 1, z - 1, 19, 1, z + 2, "foundation")
    d.box(29 if z < 11 else 26, 1, z - 1, 31 if z < 11 else 27, 1, z + 2, "foundation")
for z in range(0, 24):
    b, half = base(z), z % 2
    b = min(b, TOP)
    if z == 23:
        half = 0
    rib = z % 6 == 3
    d.box(21, b - 1, z, 27, b - 1, z, STEEL)
    d.box(21, b, z, 27, b, z, STEEL)
    d.box(22, b, z, 26, b, z, "smooth_stone")
    for x in (21, 27):
        d.set(x, b + 1, z, "wall")
        for y in (b + 2, b + 3):
            d.set(x, y, z, "accent" if rib else GLASS)
        d.set(x, b + 4, z, "wall")
    d.clear(22, b + 1, z, 26, b + 4, z)
    if z < 23:
        d.box(21, b + 5, z, 27, b + 5, z, "roof")
        for x in (20, 28):
            d.set(x, b + 5, z, slab("roof", top=bool(half)))
        if half:
            d.box(21, b + 6, z, 27, b + 6, z, slab("roof"))
    if half:
        d.box(25, b + 1, z, 26, b + 1, z, slab("smooth_stone"))
    d.set(22, b + 1, z, STEEL)
    for x in (23, 24):
        loaded = chance(x, 5, z) < 0.7
        if half:
            d.set(x, b + 1, z, "polished_blackstone" if not loaded else ore)
        else:
            d.set(x, b + 1, z, BELT if not loaded else ore_slab)
    if rib:
        d.set(26, b + 4, z, LAMP)
# Inside the tower the belt climbs on, to its drum over the shuttle belt
d.box(21, TOP + 1, 23, 27, TOP + 4, 23, None)
for z in range(23, 28):
    y = TOP + 1 + (z - 22) // 2
    half = (z - 22) % 2
    d.box(22, y, z, 22, y, z, STEEL)
    d.set(25, y, z, STEEL) if z > 23 else None
    for x in (23, 24):
        d.set(x, y, z, "polished_blackstone" if half else BELT)
    if z % 2 == 0:
        for x in (22, 25):
            d.box(x, TOP + 1, z, x, y - 1, z, STEEL)
t.wheel(28, TOP + 4, 22, 1.2, axis="x", rim=STEEL, hub=IRON)
t.wheel(28, TOP + 4, 25, 1.2, axis="x", rim=STEEL, hub=IRON)
d.box(23, TOP + 4, 28, 24, TOP + 4, 28, log("polished_basalt", "x"))
d.box(22, TOP + 3, 29, 25, TOP + 5, 29, None)
d.box(26, TOP + 4, 28, 27, TOP + 5, 28, ORANGE)                       # Motor
d.box(26, TOP + 1, 28, 26, TOP + 3, 28, STEEL)
d.box(22, TOP + 2, 30, 25, TOP + 2, 30, None)

# ------------------------------------------------------------------------------------------------ The shuttle belt, and what hangs over it

for x in range(6, 36):
    d.set(x, TOP + 1, SIDING, BELT if chance(x, 6, 6) > 0.55 or x in (14, 15, 33, 34) else ore_slab)
    for z in (SIDING - 1, SIDING + 1):
        d.set(x, TOP + 1, z, slab(STEEL) if x % 5 else slab("waxed_cut_copper"))
for x in (5, 36):
    d.box(x, TOP + 1, SIDING - 1, x, TOP + 1, SIDING + 1, STEEL)
# The car that tips it into one silo or the other stands over the second
for z in (SIDING - 2, SIDING + 2):
    d.box(23 - 3, TOP + 1, z, 23 - 3, TOP + 3, z, ORANGE)
    d.box(27, TOP + 1, z, 27, TOP + 3, z, ORANGE)
d.box(20, TOP + 4, SIDING - 2, 20, TOP + 4, SIDING + 2, hazard)
d.box(27, TOP + 4, SIDING - 2, 27, TOP + 4, SIDING + 2, hazard)
d.box(20, TOP + 4, SIDING + 2, 27, TOP + 4, SIDING + 2, hazard)
for cx in SILOS:                                                     # Gratings to look down through
    d.box(cx - 2, TOP, SIDING + 2, cx + 2, TOP, SIDING + 3, GRATE)
    d.clear(cx - 2, TOP - 1, SIDING + 2, cx + 2, TOP - 1, SIDING + 3)
    d.box(cx + 2, TOP + 1, SIDING - 4, cx + 2, TOP + 1, SIDING - 4, BARS)
    d.box(cx + 4, TOP + 1, SIDING - 4, cx + 4, TOP + 1, SIDING - 4, BARS)
for x in (6, 13, 34):
    d.box(x, EAVES - 1, SIDING - 4, x, EAVES - 1, SIDING + 4, STEEL)
    for z in (SIDING - 3, SIDING + 3):
        d.set(x, EAVES - 2, z, LAMP)
# West end: drives, a bench, and a door to the balcony
d.box(4, TOP + 1, 26, 6, TOP + 1, 26, "polished_blackstone")
d.set(5, TOP + 1, 26, "smithing_table")
d.set(6, TOP + 1, 26, "crafting_table")
d.loot(4, TOP + 1, 27, "tools", "east")
d.box(4, TOP + 1, 33, 5, TOP + 2, 34, ORANGE)
d.set(6, TOP + 1, 34, STEEL)
d.box(3, TOP + 1, SIDING + 1, 3, TOP + 2, SIDING + 1, "air")
d.box(0, TOP, SIDING - 3, 2, TOP, SIDING + 3, GRATE)
for z in (SIDING - 3, SIDING, SIDING + 3):
    d.box(0, TOP - 1, z, 2, TOP - 1, z, STEEL)
    d.box(1, TOP - 2, z, 2, TOP - 2, z, stairs(IRON, "east", top=True))
t.rail(0, TOP + 1, SIDING - 3, 0, SIDING + 3)
t.rail(0, TOP + 1, SIDING - 3, 2, SIDING - 3)
t.rail(0, TOP + 1, SIDING + 3, 2, SIDING + 3)
d.set(1, TOP + 1, SIDING - 2, stairs("spruce", "north"))             # Somebody took his breaks here
d.set(2, TOP + 1, SIDING - 2, "barrel[facing=up]")
d.set(2, TOP + 2, SIDING - 2, "potted_poppy")

# East end: the sampling room
d.box(37, TOP + 1, Z1 + 1, 37, EAVES - 1, Z2 - 1, WHITE)
d.box(37, TOP + 2, 27, 37, TOP + 4, 33, lambda x, y, z: GLASS if z not in (30,) else WHITE)
d.box(37, TOP + 1, 32, 37, TOP + 2, 32, "air")
d.door(37, TOP + 1, 32, "east", "spruce", open=True)
d.box(38, TOP, 26, 44, TOP, 34, lambda x, y, z: "white_concrete" if (x + z) % 2 else "light_gray_concrete")
d.set(SILOS[2] + 3, TOP, SIDING - 4, "ladder[facing=south]")
d.box(SILOS[2] - 1, TOP, SIDING + 2, SILOS[2] + 2, TOP, SIDING + 3, GRATE)
d.clear(37, TOP + 1, SIDING - 1, 44, TOP + 1, SIDING + 1)
d.box(37, TOP + 1, SIDING - 1, 37, TOP + 1, SIDING + 1, WHITE)
d.box(44, TOP + 1, 28, 44, TOP + 1, 34, "smooth_quartz")              # Bench under the big window
for z, b in ((28, "granite_slab"), (29, "brewing_stand"), (30, "heavy_weighted_pressure_plate"), (31, "raw_copper_block"), (32, "flower_pot"), (33, "cauldron"), (34, "flower_pot")):
    d.set(44, TOP + 1 if b == "cauldron" else TOP + 2, z, b)
d.set(43, TOP + 1, 30, stairs("spruce", "west"))
d.box(39, TOP + 1, 30, 41, TOP + 1, 30, "smooth_quartz")             # A table with today's samples in a row
for x, b in ((39, "tuff_slab"), (40, "cobblestone_slab"), (41, "granite_slab")):
    d.set(x, TOP + 2, 30, b)
d.set(38, TOP + 1, 26, "grindstone[face=floor,facing=south]")
d.set(39, TOP + 1, 26, "hopper[facing=down]")
d.set(40, TOP + 1, 26, "stonecutter[facing=south]")
d.loot(44, TOP + 1, 26, "office", "south")
for z in (34,):
    for x in range(38, 44):
        for y in (TOP + 1, TOP + 2):
            d.set(x, y, z, ("iron_ore", "tuff", "granite", "copper_ore", "andesite", "stone")[(x + y * 2) % 6] if (x + y) % 3 else "barrel[facing=north]")
d.set(40, EAVES - 1, 28, LAMP)
d.set(40, EAVES - 1, 32, LAMP)
d.box(38, EAVES, 26, 44, EAVES, 34, WHITE)

# ------------------------------------------------------------------------------------------------ Stair tower in the north

d.walls(28, 0, 11, 34, TOP + 5, 23, "wall")
d.walls(28, 0, 11, 34, 2, 23, "foundation")
d.box(29, 0, 12, 33, 0, 22, "paving_2")
d.box(29, TOP + 5, 12, 33, TOP + 5, 22, "flat_roof")
d.walls(28, TOP + 6, 11, 34, TOP + 6, 23, slab("trim"))
d.box(31, 1, 15, 31, TOP + 4, 19, "accent")
LANDINGS = [(0, "n"), (6, "s"), (12, "n"), (18, "s"), (24, "n"), (TOP, "s")]
for level, end in LANDINGS:
    if level:
        d.box(29, level, 12 if end == "n" else 21, 33, level, 14 if end == "n" else 22, "polished_andesite")
    d.set(31, level + 3, 12 if end == "n" else 22, LAMP)
d.box(29, TOP, 20, 33, TOP, 22, "polished_andesite")
FL = dict(material="polished_andesite", under="polished_andesite")
d.flight(33, 1, 15, "south", 6, 2, **FL)
d.flight(29, 7, 20, "north", 6, 2, **FL)
d.flight(33, 13, 15, "south", 6, 2, **FL)
d.flight(29, 19, 20, "north", 6, 2, **FL)
d.flight(33, 25, 15, "south", 5, 2, **FL)
d.box(29, TOP + 1, 20, 30, TOP + 1, 20, BARS)
for side, plane, marks in (("north", 11, (28, 34)), ("east", 34, (11, 15, 19, 23))):
    for a in marks:
        for y in range(1, TOP + 5):
            t.face(side, plane)(a, y, 1, "foundation" if y < 3 else "accent")
        t.face(side, plane)(a, TOP + 5, 1, slab("trim"))
for y in (4, 10, 16, 22, 28):
    t.window("north", 11, 30, 32, y, y + 2)
    for a in (12, 16, 20):
        t.window("east", 34, a + 1, a + 1, y, y + 2)
for y in (8, 20):
    for a in range(28, 35):
        t.face("north", 11)(a, y, 1, "trim")
    for a in range(11, 24):
        t.face("east", 34)(a, y, 1, "trim")
d.box(28, 1, 13, 28, 2, 14, "air")                                   # From the yard
d.box(27, 4, 12, 27, 4, 15, slab("trim"))
d.set(28, 3, 13, "trim")
d.set(28, 3, 14, "trim")
d.set(27, 3, 15, LAMP)
d.box(27, 25, 12, 28, 26, 12, "air")                                 # Into the gallery
d.box(27, 25, 11, 27, 27, 11, "accent")
d.box(28, TOP, 23, 33, TOP, 25, "smooth_stone")                      # Into the head house
d.walls(28, TOP + 1, 23, 34, TOP + 5, 25, "wall")
d.box(29, TOP + 5, 23, 33, TOP + 5, 24, "flat_roof")
d.clear(31, TOP + 1, 23, 33, TOP + 4, 24)
d.box(32, TOP + 1, 23, 33, TOP + 2, 25, "air")
d.box(32, TOP + 1, 25, 33, TOP + 2, 25, "air")
d.box(34, TOP, 23, 34, TOP, 25, "trim")
d.set(32, TOP + 3, 25, "trim")
d.set(33, TOP + 3, 25, "trim")

# ------------------------------------------------------------------------------------------------ Zigzag stairs in the south, and the dispatcher's cabin

STEPS = [(0, "w"), (6, "e"), (12, "w"), (18, "e"), (24, "w"), (TOP, "e")]
for level, end in STEPS:
    x1, x2 = (12, 13) if end == "w" else (20, 21)
    if level:
        d.box(x1, level, 38, x2, level, 39, GRATE)
        d.box(x1, level, 40, x2, level, 40, STEEL)
        t.rail(x1, level + 1, 40, x2, 40)
        t.rail(x1 if end == "w" else x2 + 1, level + 1, 38, x1 if end == "w" else x2 + 1, 39) if end == "e" else None
        d.box(x2 + 1, level, 38, x2 + 1, level, 40, STEEL) if end == "e" else None
for x in (14, 19):
    d.box(x, 1, 40, x, TOP + 1, 40, STEEL)
for i, (level, end) in enumerate(STEPS[:-1]):
    rise = STEPS[i + 1][0] - level
    east = end == "w"
    z = 38 if east else 39
    d.flight(14 if east else 19, level + 1, z, "east" if east else "west", rise, material=IRON, under=None)
    for k in range(rise):
        x = 14 + k if east else 19 - k
        for y in (level + 1 + k, level + 2 + k):
            for zz in ((40,) if not east else (37,)):
                if d.get(x, y, zz) is None:
                    d.set(x, y, zz, BARS)
for y in (6, 12, 18, 24):
    d.box(14, y, 37, 19, y, 37, lambda x, y, z: STEEL if d.get(x, y, z) in (None, BARS) else None)
d.box(19, TOP, 36, 22, TOP, 40, GRATE)
d.box(19, TOP, 40, 22, TOP, 40, STEEL)
for k in range(5):
    d.clear(14 + k, TOP, 38, 14 + k, TOP + 2, 38)
d.set(18, TOP, 38, stairs(IRON, "east"))
d.clear(19, TOP + 1, 36, 21, TOP + 3, 39)
t.rail(19, TOP + 1, 40, 22, 40)
t.rail(22, TOP + 1, 36, 22, 40)
t.rail(22, TOP + 2, 36, 22, 40)
t.rail(19, TOP + 1, 39, 19, 39)
t.rail(19, TOP + 1, 36, 19, 37)
d.box(20, TOP + 1, 35, 21, TOP + 2, 36, "air")
d.box(20, TOP + 3, 35, 21, TOP + 3, 35, "trim")
d.set(22, TOP + 3, 36, LAMP)

for x in (26, 27):                                                   # A terrace over the forecourt, beside the stairs
    d.box(x, TOP + 1, 35, x, TOP + 2, 35, "air")
    d.set(x, TOP + 3, 35, "trim")
    d.set(x, TOP + 2, 36, None)
d.clear(25, TOP + 1, 36, 28, TOP + 3, 36)
for x in range(23, 31):
    z = max(z for z in range(36, 39) if d.get(x, TOP - 1, z) or d.get(x, TOP, z))
    t.rail(x, TOP if z > 36 else TOP + 1, z, x, z)

K = 12                                                               # The cabin
d.box(0, K, 38, 11, K, 42, "smooth_stone")
d.walls(0, K, 38, 11, K, 42, ORANGE)
d.walls(0, K + 1, 38, 11, K + 5, 42, "wall")
d.box(0, K + 5, 38, 11, K + 5, 42, "roof")
d.box(0, K + 6, 39, 11, K + 6, 41, slab("roof"))
d.box(0, K + 5, 43, 12, K + 5, 43, slab("roof"))
d.box(12, K + 5, 38, 12, K + 5, 42, slab("roof"))
d.clear(1, K + 1, 39, 10, K + 4, 41)
d.box(1, K + 2, 42, 10, K + 4, 42, lambda x, y, z: "accent" if x == 5 or x == 6 else GLASS)
d.box(0, K + 2, 39, 0, K + 4, 41, GLASS)
d.box(1, K + 2, 38, 3, K + 4, 38, GLASS)
d.box(11, K + 2, 41, 11, K + 4, 41, GLASS)
d.box(11, K + 1, 39, 11, K + 2, 39, "air")
d.box(12, K, 38, 12, K, 40, STEEL)
for x in (1, 5, 9):                                                  # Brackets back to the silo
    for i in range(3):
        d.box(x, K - 1 - i, 38, x, K - 1 - i, 41 - i, stairs(IRON, "north", top=True) if i == 9 else IRON)
        d.set(x, K - 1 - i, 41 - i, stairs(IRON, "north", top=True))
for x in (1, 9):
    d.box(x, 1, 38, x, K - 4, 38, STEEL)
d.box(1, K + 1, 41, 4, K + 1, 41, "polished_blackstone")              # Desk: levers for the points, in a row
for x in (1, 2, 3, 4):
    d.set(x, K + 2, 41, "lever[face=floor,facing=north]")
d.set(7, K + 1, 41, "polished_blackstone")
d.set(8, K + 1, 41, "polished_blackstone")
d.set(7, K + 2, 41, "flower_pot")
d.set(3, K + 1, 40, stairs("dark_oak", "north"))
for x in (5, 6, 7):                                                  # The dispatcher's own railway
    d.set(x, K + 1, 39, "spruce_planks")
d.set(5, K + 2, 39, "rail[shape=east_west]")
d.set(6, K + 2, 39, "rail[shape=east_west]")
d.set(7, K + 2, 39, "potted_fern")
d.loot(9, K + 1, 41, "office", "north")
d.set(10, K + 1, 41, "furnace[facing=north]")
d.box(10, K + 2, 41, 10, K + 7, 41, "polished_blackstone_wall")
d.box(1, K + 1, 39, 1, K + 1, 39, "orange_bed[facing=west,part=head]")
d.set(2, K + 1, 39, "orange_bed[facing=west,part=foot]")
d.set(8, K + 4, 40, LAMP)
d.set(3, K + 4, 40, LAMP)

# ------------------------------------------------------------------------------------------------ Hut of the track gang

HX, HZ = 3, 6
d.box(HX, 0, HZ, HX + 9, 0, HZ + 8, "floor")
d.walls(HX, 1, HZ, HX + 9, 4, HZ + 8, "wall")
d.walls(HX, 1, HZ, HX + 9, 1, HZ + 8, "foundation")
for x in (HX, HX + 9):
    for z in (HZ, HZ + 8):
        d.box(x, 1, z, x, 4, z, "accent")
d.gable_roof(HX - 1, HZ - 1, HX + 10, HZ + 9, 4, ridge="x")
d.clear(HX + 1, 4, HZ + 1, HX + 8, 4, HZ + 7)
d.door(HX + 9, 1, HZ + 4, "west", "spruce", open=True)
t.window("south", HZ + 8, HX + 2, HX + 3, 2, 3)
t.window("south", HZ + 8, HX + 6, HX + 7, 2, 3)
t.window("north", HZ, HX + 4, HX + 6, 2, 3)
t.window("west", HX, HZ + 3, HZ + 5, 2, 3)
d.box(HX + 2, 1, HZ + 1, HX + 2, 8, HZ + 1, "foundation")             # Stove and its chimney
d.set(HX + 2, 1, HZ + 2, "blast_furnace[facing=south]")
d.set(HX + 2, 9, HZ + 1, slab("trim"))
d.bed(HX + 7, 1, HZ + 1, "east", "gray")
d.bed(HX + 7, 1, HZ + 7, "east", "orange")
d.set(HX + 4, 1, HZ + 4, "spruce_fence")
d.set(HX + 5, 1, HZ + 4, "spruce_fence")
d.set(HX + 4, 2, HZ + 4, "orange_carpet")
d.set(HX + 5, 2, HZ + 4, "white_carpet")
d.set(HX + 4, 1, HZ + 3, stairs("spruce", "north"))
d.set(HX + 5, 1, HZ + 5, stairs("spruce", "south"))
d.set(HX + 1, 1, HZ + 6, "barrel[facing=up]")
d.loot(HX + 1, 1, HZ + 7, "home", "east")
d.set(HX + 4, 1, HZ + 7, "note_block")
d.set(HX + 5, 4, HZ + 4, LAMP)
d.box(HX + 5, 5, HZ + 4, HX + 5, 8, HZ + 4, CHAIN)
d.box(HX + 10, 0, HZ + 3, 20, 0, HZ + 5, "paving")

# ------------------------------------------------------------------------------------------------ The yard

for i, y in enumerate((1, 2, 3)):                                    # Sleepers
    for k in range(3 - i):
        d.box(3, y, 18 + k * 2 + i, 9, y, 18 + k * 2 + i, log("spruce_log", "x"))
for z in (18, 20):                                                   # Wheelsets
    for x in (12,):
        t.wheel(x, 2, z, 1.2, rim=STEEL, hub=IRON)
    d.set(12, 2, z + 1, log("polished_basalt", "z")) if z == 18 else None
t.heap(41, 7, 1, 4.6, 0.75)                                          # What fell off the belt, scraped together
d.loot(36, 1, 4, "warehouse", "south")
d.set(37, 1, 3, "barrel[facing=up]")
d.set(36, 1, 3, "barrel[facing=up]")
for x, z in ((37, 15), (37, 20)):                                    # Dust filters beside the stairs
    d.cylinder(x + 1, 4, z, 1.5, 10, PALE)
    d.cylinder(x + 1, 11, z, 1.0, 11, STEEL)
    d.box(x + 1, 2, z, x + 1, 3, z, STEEL)
    for a, b in ((0, -1), (2, -1), (0, 1), (2, 1)):
        d.box(x + a, 1, z + b, x + a, 3, z + b, STEEL)
    d.cylinder(x + 1, 7, z, 1.5, 7, ORANGE)
d.box(38, 12, 15, 38, 12, 20, "polished_basalt[axis=z]")
d.box(35, 12, 17, 38, 12, 17, "polished_basalt[axis=x]")
t.mast(2, 1, 24, 11, "south")
t.mast(46, 1, 22, 11, "south")
t.mast(46, 1, 46, 9, "north")
for x, s in ((19, "west"), (29, "east")):                            # Barriers, open
    for z in (MAIN + 3,):
        d.box(x, 1, z, x, 2, z, STEEL)
        d.box(x, 3, z, x, 7, z, hazard)
        d.set(x + (1 if x < 24 else -1), 2, z, LAMP)
for x in list(range(0, 19, 3)) + list(range(30, 49, 3)):
    d.set(x, 1, 48, "trim_wall")
for x in list(range(0, 18)) + list(range(30, 49)):
    if d.get(x, 1, 48) is None:
        d.set(x, 1, 48, BARS)
# A flat wagon with spare rollers waits on the main line
d.box(32, 2, MAIN - 2, 43, 2, MAIN + 2, BLACK)
for x in (33, 35, 40, 42):
    for z in (MAIN - 1, MAIN + 1):
        d.set(x, 1, z, "polished_blackstone")
for z in (MAIN - 1, MAIN, MAIN + 1):
    d.box(34, 3, z, 41, 3, z, log("polished_basalt", "x"))
d.box(35, 4, MAIN - 1, 40, 4, MAIN, log("polished_basalt", "x"))
for x in (33, 42):
    for z in (MAIN - 2, MAIN + 2):
        d.box(x, 3, z, x, 4, z, ORANGE)
d.set(31, 1, MAIN + 1, slab(STEEL))
d.set(44, 1, MAIN - 1, None)

d.mark(24, base(0) + 1, 0, "belt", "north")
for z in (SIDING, MAIN):
    d.mark(0, 1, z, "rail", "west")
    d.mark(48, 1, z, "rail", "east")
d.save()
