"""The opera house, on the night of an opera that was never sung to the end: "The Ship That Married the Moon".

  South    loggia and salon over the entrance hall; behind them the great stair, open up to a glass roof
  Middle   a horseshoe of boxes, three tiers and a gallery, under a dome painted as a night sky
  North    the stage and its fly tower, with the sea, the ship and the moon still hanging in it
  Wings    west: carpenters, painters and mask makers; east: stage door, dressing rooms, dancers, costumes
  Below    a lake under the stalls, where the ghost lives. Box five knows the way
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("opera_house", "Opera house")

CX, CZ = 32, 24                                                    # Where the horseshoe is struck from
CREAM, RED, GOLD, LAMP = "smooth_quartz", "red_wool", "polished_sulfur", "redstone_lamp"
PLUSH = "red_wool"
BARS = "iron_bars"
RAIL = "waxed_copper_bars"
CHAIN = "iron_chain[axis=y]"
TIERS = (10, 15, 20)
FLOORS = (0, 5, 10, 15, 20)
STAGE = 5


# ------------------------------------------------------------------------------------------------ Tools

def reach(x, z):
    """How far a column is from the middle of the auditorium: a half circle to the south, straight sides to the north."""
    return math.hypot(x - CX, z - CZ) if z >= CZ else abs(x - CX)


def ring(x, z):
    return int(reach(x, z) + 0.5)


def outward(x, z):
    dx, dz = x - CX, max(0, z - CZ)
    return ("west" if dx < 0 else "east") if abs(dx) >= dz else "south"


def both(function):
    """Draws something twice: in the west, and mirrored in the east."""
    for side in (-1, 1):
        function(lambda x: CX + side * (CX - x), side)


def way(side, facing):
    """A direction as meant for the west half, for either half."""
    return facing if side < 0 else {"west": "east", "east": "west"}.get(facing, facing)


def empty(x1, y1, z1, x2, y2, z2):
    """Takes blocks away above the ground and digs below it."""
    for y in range(min(y1, y2), max(y1, y2) + 1):
        if y > 0:
            d.clear(x1, y, z1, x2, y, z2)
        else:
            d.dig(x1, y, z1, x2, y, z2)


def stair(x, z, floors, main="north", material="trim"):
    """A staircase that turns on every half storey, inside 5 x 7 blocks from x, z, with its main landings, three deep,
    on the `main` side."""
    def at(row):
        return z + row if main == "north" else z + 6 - row
    away = opposite(main)
    for level in floors:
        for row in range(3):
            d.box(x, level, at(row), x + 4, level, at(row), "polished_andesite" if row else "smooth_quartz")
    for level in floors[:-1]:
        for row in range(3, 7):
            d.clear(x, level + 5, at(row), x + 4, level + 5, at(row))
        for i in range(3):
            for w in (0, 1):
                d.set(x + w, level + 1 + i, at(2 + i), stairs(material, away))
                if i:
                    d.set(x + w, level + i, at(2 + i), stairs(material, main, top=True))
        d.box(x, level + 3, at(5), x + 4, level + 3, at(6), material)
        for i in range(2):
            for w in (3, 4):
                d.set(x + w, level + 4 + i, at(4 - i), stairs(material, main))
                d.set(x + w, level + 3 + i, at(4 - i), stairs(material, away, top=True))
        for row in (3, 4):
            d.box(x + 2, level + 1, at(row), x + 2, level + 5, at(row), BARS)


def seat(x, y, z, facing, material="wood"):
    """A chair. `facing` is where the sitter looks."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def counter(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def mixed(x1, y1, z1, x2, y2, z2, blocks):
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: blocks[(x * 7 + y * 5 + z * 3 + x * z) % len(blocks)])


def candle(x, y, z, colour="white", n=3):
    d.set(x, y, z, f"{colour}_candle[candles={n},lit=false]")


def lining(x1, z1, x2, z2, y, height, low, high):
    """Paints the walls round a room that show the city's own stone, except the outermost row of windows."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if (x in (x1 - 1, x2 + 1)) != (z in (z1 - 1, z2 + 1)):
                for up in range(height):
                    if d.get(x, y + up, z) in ("wall", "accent") and inner(x, z):
                        d.set(x, y + up, z, low if up == 0 else high)


def inner(x, z):
    """Whether a wall stands between two rooms, so that nobody sees it from the street."""
    return 5 <= x <= 59 and 3 <= z <= 54 and not (z < 18 and x in (4, 60)) and not (z >= 42 and x in (8, 56))


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 63, 0, 63, "paving")
for x in range(64):
    for z in range(64):
        if (x in (3, 61) or z in (1, 62)) or (x < 3 or x > 61) and z % 6 == 0:
            d.set(x, 0, z, "paving_2")

# ------------------------------------------------------------------------------------------------ Masses

def storeys(x1, z1, x2, z2, top, floors, floor="floor"):
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.walls(x1, 1, z1, x2, top, z2, "wall")
    d.walls(x1, 1, z1, x2, 1, z2, "foundation")
    for level in floors:
        d.box(x1 + 1, level, z1 + 1, x2 - 1, level, z2 - 1, floor)
    d.box(x1 + 1, top, z1 + 1, x2 - 1, top, z2 - 1, "flat_roof")


storeys(4, 2, 17, 18, 20, (0, 5, 10, 15))                          # The wings beside the stage
storeys(47, 2, 60, 18, 20, (0, 5, 10, 15))
storeys(8, 42, 56, 55, 20, (0, 5, 15))                             # The front
for x1, x2 in ((12, 24), (40, 52)):                                # Turrets for the stairs, in the corners behind the front
    storeys(x1, 34, x2, 42, 25, FLOORS)

for x in range(14, 51):                                            # The drum round the auditorium
    for z in range(18, 42):
        r = ring(x, z)
        if r > 17:
            continue
        d.clear(x, 1, z, x, 26, z)
        d.set(x, 0, z, "foundation" if r in (14, 17) else "smooth_stone")
        if r == 17:
            d.box(x, 1, z, x, 25, z, "wall")
            d.set(x, 1, z, "foundation")
        for level in (5,) + TIERS:
            if 11 <= r <= 16:
                d.set(x, level, z, "floor" if r <= 13 else "red_wool" if r >= 15 else CREAM)
        if r >= 11:
            d.set(x, 25, z, "flat_roof" if r > 13 else "trim")
        if r == 14:
            d.box(x, 1, z, x, 24, z, CREAM)

# The fly tower
TW, TE, TN, TS, TT = 17, 47, 2, 17, 48                             # Its walls, and the layer of its eaves
d.box(TW, 0, TN, TE, 0, TS, "foundation")
d.box(TW + 1, 1, TN + 1, TE - 1, TT, TS - 1, None)
d.clear(TW + 1, 1, TN + 1, TE - 1, TT, TS - 1)
d.walls(TW, 1, TN, TE, TT, TS, "wall")
d.walls(TW, 1, TN, TE, 1, TS, "foundation")
d.box(TW + 1, 0, TN + 1, TE - 1, 0, TS - 1, "cobbles")
d.box(TW + 1, STAGE, TN + 1, TE - 1, STAGE, TS - 1, "floor")

# ------------------------------------------------------------------------------------------------ Façades

def face(side, plane):
    """A pen for one façade: put(along, layer, out, block), where out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def arched(side, plane, middle, bottom, top, half=1, frame=True, glass="glass_pane"):
    """A tall window with a round head, a sill, and a hood that stands out over it."""
    put = face(side, plane)
    low, high = ends(side)
    for a in range(middle - half, middle + half + 1):
        for y in range(bottom, top + 1):
            put(a, y, 0, glass)
        if frame:
            put(a, bottom - 1, 1, slab("trim", top=True))
    put(middle - half, top, 0, stairs("trim", low, top=True))
    put(middle + half, top, 0, stairs("trim", high, top=True))
    if frame:
        for a, block in ((middle - half - 1, None), (middle, "trim"), (middle + half + 1, None)):
            if block:
                put(a, top + 1, 1, stairs("trim", opposite(side), top=True))


def pilaster(side, plane, at, bottom, top, block="accent", base=True):
    put = face(side, plane)
    for y in range(bottom, top + 1):
        put(at, y, 1, block)
    if base:
        put(at, bottom, 1, "foundation")
    put(at, top, 1, "trim")


def course(side, plane, first, last, y, block):
    dx, dz = SIDES[side]
    for a in range(first, last + 1):
        at = (plane + dx, y, a) if dx else (a, y, plane + dz)
        if d.get(*at) is None:
            d.set(*at, block)


def cornice(side, plane, first, last, y):
    course(side, plane, first, last, y, stairs("trim", opposite(side), top=True))
    course(side, plane, first, last, y + 1, slab("trim"))
    put = face(side, plane)
    for a in range(first, last + 1):
        put(a, y, 0, "trim")


def balustrade(cells, y, posts=4):
    for i, (x, z) in enumerate(cells):
        post = i % posts == 0 or i == len(cells) - 1
        d.set(x, y, z, "trim" if post else "trim_wall")
        if post:
            d.set(x, y + 1, z, slab("trim"))


# ---- The wings beside the stage: workshops look plain, but not blank
def wing(X, side):
    west = way(side, "west")
    for z in (2, 6, 10, 14, 18):
        pilaster(west, X(4), z, 1, 20)
    for z in (4, 8, 12, 16):
        for y1, y2 in ((7, 9), (12, 13), (17, 18)):
            arched(west, X(4), z, y1, y2)
        if z != 12 and (side > 0 or z != 16):
            arched(west, X(4), z, 2, 3)
    course(west, X(4), 2, 18, 5, slab("trim", top=True))
    course(west, X(4), 2, 18, 15, slab("trim", top=True))
    cornice(west, X(4), 2, 18, 20)
    a, b = sorted((X(4), X(16)))
    for x in (X(4), X(8), X(12), X(16)):
        pilaster("north", 2, x, 1, 20)
    for x in (X(6), X(10), X(14)):
        for y1, y2 in ((2, 3), (7, 9), (12, 13), (17, 18)):
            arched("north", 2, x, y1, y2)
    for y in (5, 15):
        course("north", 2, a, b, y, slab("trim", top=True))
    cornice("north", 2, a, b, 20)
    a, b = sorted((X(4), X(14)))
    for x in (X(4), X(9)):
        pilaster("south", 18, x, 1, 20)
    for y1, y2 in ((7, 9), (12, 13), (17, 18)):
        arched("south", 18, X(6), y1, y2)
        arched("south", 18, X(12), y1, y2) if y1 > 7 else None
    cornice("south", 18, a, b, 20)
    balustrade([(X(4), z) for z in range(2, 19)] + [(X(x), 18) for x in range(5, 14)], 21)
    balustrade([(X(x), 2) for x in range(11, 17)], 21)


both(wing)

# ---- The drum: a colonnade that follows the curve
STEP = 15
for x in range(13, 52):
    for z in range(18, 42):
        r = ring(x, z)
        if not 17 <= r <= 19 or 34 <= z and (12 <= x <= 24 or 40 <= x <= 52) or z >= 41:
            continue
        angle = math.degrees(math.atan2(z - CZ, abs(x - CX))) if z >= CZ else (z - CZ) * 3.4
        near = abs(angle - round(angle / STEP) * STEP) * math.pi / 180 * 17
        off = abs(angle - (math.floor(angle / STEP) + 0.5) * STEP) * math.pi / 180 * 17
        out = outward(x, z)
        if r == 17:
            for y in (10, 25):
                d.set(x, y, z, "trim")
            if off < 1.1:
                for y1, y2 in ((7, 8), (12, 13), (17, 18), (22, 23)):
                    d.box(x, y1, z, x, y2, z, "glass_pane")
        if r == 18:
            if near < 0.62:
                d.box(x, 1, z, x, 24, z, "accent")
                d.set(x, 1, z, "foundation")
                d.set(x, 10, z, "trim")
                d.set(x, 24, z, "trim")
            else:
                d.set(x, 10, z, slab("trim", top=True))
            d.set(x, 25, z, stairs("trim", opposite(out), top=True))
            d.set(x, 26, z, slab("trim"))
for x in range(14, 51):                                            # Balustrade round the terrace at the foot of the dome
    for z in range(18, 42):
        if ring(x, z) == 17:
            d.set(x, 26, z, "trim" if (x * 3 + z * 5) % 7 == 0 else "trim_wall")

# ---- The dome
DR, DY = 13, 31
for x in range(CX - 15, CX + 16):
    for z in range(TS + 1, CZ + 16):
        far = math.hypot(x - CX, z - CZ)
        if DR - 1.2 < far <= DR + 0.3:                             # A low drum with round windows
            d.box(x, 26, z, x, DY + 2, z, "wall")
            d.set(x, 26, z, "trim")
            angle = math.degrees(math.atan2(z - CZ, x - CX)) % 30
            if abs(angle - 15) < 5.5:
                d.box(x, 28, z, x, DY, z, "glass_pane")
        if DR + 0.3 < far <= DR + 1.3:
            angle = math.degrees(math.atan2(z - CZ, x - CX)) % 30
            if min(angle, 30 - angle) < 3.2:                       # Columns round it
                d.box(x, 26, z, x, DY + 1, z, "trim")
            else:
                d.set(x, 26, z, slab("trim"))
        if DR + 0.3 < far <= DR + 1.3:
            d.set(x, DY + 2, z, stairs("trim", "east" if abs(x - CX) > abs(z - CZ) and x < CX else "west" if abs(x - CX) > abs(z - CZ) else "north" if z > CZ else "south", top=True))
for x in range(CX - 15, CX + 16):
    for z in range(TS + 1, CZ + 16):
        for up in range(0, 13):
            def within(a, h, c):
                return h >= 0 and (math.hypot(a - CX, c - CZ) / (DR + 0.4)) ** 2 + (h / 11.4) ** 2 <= 1
            if within(x, up, z) and not all(within(*p) for p in ((x + 1, up, z), (x - 1, up, z), (x, up, z + 1), (x, up, z - 1), (x, up + 1, z))):
                angle = math.degrees(math.atan2(z - CZ, x - CX)) % 30
                rib = min(angle, 30 - angle) * math.pi / 180 * math.hypot(x - CX, z - CZ) < 0.6
                d.set(x, DY + 3 + up, z, "trim" if rib and up < 11 else "roof")
LY = DY + 14                                                       # The lantern on top
for x in range(CX - 2, CX + 3):
    for z in range(CZ - 2, CZ + 3):
        corner = abs(x - CX) == 2 and abs(z - CZ) == 2
        edge = max(abs(x - CX), abs(z - CZ)) == 2
        d.set(x, LY, z, "trim")
        if corner:
            d.box(x, LY + 1, z, x, LY + 3, z, "trim_wall")
        elif edge:
            d.box(x, LY + 1, z, x, LY + 3, z, "glass_pane")
        d.set(x, LY + 4, z, "trim")
d.hip_roof(CX - 3, CZ - 3, CX + 3, CZ + 3, LY + 5)
d.box(CX, LY + 8, CZ, CX, LY + 11, CZ, "lightning_rod[facing=up]")

# ---- The fly tower: blind arches, louvres and a pediment at both ends
for side, plane in (("south", TS), ("north", TN)):
    put = face(side, plane)
    for a in (TW, 22, 27, 37, 42, TE):
        for y in range(21 if side == "south" else 1, TT):
            put(a, y, 1, "accent")
        put(a, TT - 1, 1, "trim")
        if side == "north":
            put(a, 1, 1, "foundation")
    for middle, half in ((19.5, 1), (24.5, 1), (32, 3), (39.5, 1), (44.5, 1)):
        first, last = math.ceil(middle - half - 0.4), math.floor(middle + half + 0.4)
        for a in range(first, last + 1):
            far = abs(a - middle)
            crown = 42 + round(math.sqrt(max(0, (half + 0.8) ** 2 - far ** 2)))
            for y in range(32, crown + 1):
                put(a, y, 0, "accent")
                if half < 3 and y > 33:
                    put(a, y, 0, stairs("wood", opposite(side), top=True))
            put(a, 31, 1, slab("trim", top=True))
            put(a, crown + 1, 1, stairs("trim", opposite(side), top=True))
for side, plane in (("west", TW), ("east", TE)):
    put = face(side, plane)
    for a in (TN, 7, 12, TS):
        for y in range(21, TT):
            put(a, y, 1, "accent")
        put(a, TT - 1, 1, "trim")
    for middle in (4.5, 9.5, 14.5):
        for a in range(math.ceil(middle - 1), math.floor(middle + 1) + 1):
            for y in range(32, 44):
                put(a, y, 0, stairs("wood", opposite(side), top=True) if y > 33 else "accent")
            put(a, 31, 1, slab("trim", top=True))
            put(a, 44, 1, stairs("trim", opposite(side), top=True))
    cornice(side, plane, TN - 1, TS + 1, TT)
cornice("south", TS, TW, TE, TT)
cornice("north", TN, TW, TE, TT)
d.box(TW + 1, TT, TN + 1, TE - 1, TT, TS - 1, "wood")
for x in range(TW - 1, TE + 2):                                    # A low roof, one up for every two across
    run = min(x - TW + 1, TE + 1 - x)
    y, half = TT + 1 + run // 2, run % 2
    for z in range(TN - 1, TS + 2):
        d.set(x, y, z, "roof" if half else slab("roof"))
        gable = z in (TN, TS)
        if gable:
            for up in range(TT + 1, y):
                d.set(x, up, z, "wall")
    if run > 2:
        for z, side in ((TS + 1, "north"), (TN - 1, "south")):     # Raking cornices
            d.set(x, y, z, "trim" if half else slab("trim"))
            d.set(x, y - 1, z, stairs("trim", side, top=True))
for z in (TS, TN):                                                 # A sun of brass in each pediment
    out = 1 if z == TS else -1
    for x in range(CX - 6, CX + 7):
        for y in range(TT + 2, TT + 8):
            a, b = x - CX, y - TT - 2
            far = math.hypot(a, b)
            if far <= 2.3:
                d.set(x, y, z + out, GOLD)
            elif far <= 5 and round(math.degrees(math.atan2(b, a)) / 22.5) % 2 == 0 and abs(math.degrees(math.atan2(b, a)) / 22.5 - round(math.degrees(math.atan2(b, a)) / 22.5)) < 0.28:
                d.set(x, y, z, GOLD)
RIDGE = TT + 1 + 17 // 2
for a in range(-3, 4):                                             # The lyre on the ridge, over the street
    for b in range(0, 9):
        z = TS - 1
        shape = b == 0 and abs(a) <= 1 or b == 1 and abs(a) <= 2 or b in (2, 3) and abs(a) == 3 or b in (4, 5) and abs(a) == 2 or b == 6 and abs(a) == 3 or b == 7 and abs(a) in (3,) or b == 5 and abs(a) <= 2
        if shape:
            d.set(CX + a, RIDGE + 1 + b, z, "gold_block" if (a, b) == (0, 1) else GOLD)
        elif 1 < b < 5 and abs(a) <= 1:
            d.set(CX + a, RIDGE + 1 + b, z, CHAIN)
for x in (TW - 1, TE + 1):                                         # Urns on the corners
    for z in (TN - 1, TS + 1):
        d.set(x, TT + 2, z, "trim")
        d.set(x, TT + 3, z, "trim_wall")
        d.set(x, TT + 4, z, "trim")
        d.set(x, TT + 5, z, slab("trim"))

# ---- Turrets
def turret(X, side):
    west = way(side, "west")
    for z in (34, 42):
        d.box(X(12), 1, z, X(12), 27, z, "accent")
    d.box(X(18), 11, 34, X(18), 27, 34, "accent")
    for y1, y2 in ((7, 8), (12, 13), (17, 18), (22, 23)):
        arched(west, X(12), 38, y1, y2)
        arched("north", 34, X(15), y1, y2)
    arched(west, X(12), 38, 2, 3)
    for y in (10, 20):
        course(west, X(12), 34, 41, y, slab("trim", top=True))
        course("north", 34, min(X(12), X(17)), max(X(12), X(17)), y, slab("trim", top=True))
    a, b = sorted((X(12), X(18)))
    d.box(a, 25, 34, b, 30, 42, lambda x, y, z: ("trim" if y == 30 else "wall") if x in (a, b) or z in (34, 42) else None)
    for x, z in ((X(12), 34), (X(12), 42), (X(18), 34), (X(18), 42)):
        d.box(x, 25, z, x, 30, z, "accent")
    arched(west, X(12), 38, 27, 28)
    arched("north", 34, X(15), 27, 28)
    arched("south", 42, X(15), 27, 28)
    d.hip_roof(a - 1, 33, b + 1, 43, 31)
    d.box(X(15), 36, 38, X(15), 37, 38, "trim_wall")
    d.box(X(15), 38, 38, X(15), 40, 38, "lightning_rod[facing=up]")


both(turret)

# ---- The front: an arcade, a loggia of columns, an attic, and a pavilion at each end
Z = 55
for x in range(16, 49):
    for z in (56, 57, 58):
        d.set(x, 0, z, "polished_andesite" if (x + z) % 2 else "smooth_stone")
        d.set(x, 5, z, "trim")
        d.set(x, 15, z, "trim")
        d.set(x, 14, z, "trim" if z == 58 else "wood")
        if z == 58:
            d.set(x, 20, z, "trim")
            d.box(x, 16, z, x, 19, z, "wall")
        elif z == 57 or z == 56:
            d.set(x, 20, z, "flat_roof")
COLUMNS = (17, 23, 29, 35, 41, 47)
for x in COLUMNS:
    d.box(x, 1, 57, x, 4, 58, "accent")
    d.box(x, 1, 58, x, 1, 58, "foundation")
    d.set(x, 1, 57, "foundation")
    d.box(x, 6, 58, x, 13, 58, "trim")                             # Giant columns, two deep
    d.box(x, 6, 56, x, 13, 56, "accent")
    for side, dx in (("east", -1), ("west", 1)):
        d.set(x + dx, 13, 58, stairs("trim", side, top=True))
        d.set(x + dx, 4, 58, stairs("trim", side, top=True))
        d.set(x + dx, 4, 57, stairs("trim", side, top=True))
        d.set(x + dx, 6, 58, stairs("trim", side))
    d.set(x, 13, 59, stairs("trim", "north", top=True))
    d.set(x, 6, 59, stairs("trim", "north"))
    d.box(x, 16, 59, x, 19, 59, "accent")
for x in range(15, 50):
    d.set(x, 5, 59, stairs("trim", "north", top=True))
    d.set(x, 15, 59, stairs("trim", "north", top=True) if x not in COLUMNS else "trim")
    d.set(x, 20, 59, stairs("trim", "north", top=True))
    d.set(x, 21, 59, slab("trim"))
    if x not in COLUMNS and x - 1 not in COLUMNS and x + 1 not in COLUMNS and 17 < x < 47:
        d.set(x, 6, 58, "trim_wall")
for i, c in enumerate((20, 26, 32, 38, 44)):                       # Five bays: doors below, tall windows above
    d.box(c - 1, 1, Z, c + 1, 3, Z, None)
    d.clear(c - 1, 1, Z, c + 1, 3, Z)
    for a, hinge in ((-1, "left"), (0, None), (1, "right")):
        if hinge:
            d.door(c + a, 1, Z, "north", "dark_oak", hinge=hinge, open=i != 3)
        elif i in (0, 4):
            d.box(c, 1, Z, c, 2, Z, "glass_pane")
    d.box(c - 1, 3, Z, c + 1, 3, Z, "glass_pane")
    arched("south", Z, c, 6, 12)
    d.clear(c - 1, 5 + 1, Z + 1, c + 1, 6, Z + 1)
    if i in (1, 3):                                                # Two of them open on the loggia
        d.clear(c, 6, Z, c, 7, Z)
        d.set(c, 5, Z, "trim")
    d.set(c, 3, 58, None)
    for a in (-1, 0, 1):
        d.box(c + a, 17, 58, c + a, 18, 58, "glass_pane")
    d.box(c - 1, 16, 59, c + 1, 16, 59, slab("trim", top=True))
balustrade([(x, 58) for x in range(16, 49)], 21, 6)
for x in COLUMNS:                                                  # Figures along the edge of the roof, one for each art
    d.set(x, 21, 58, "trim")
    d.set(x, 22, 58, "trim")
    d.box(x, 23, 58, x, 24, 58, "trim_wall")
    d.set(x, 25, 58, "trim")
    d.set(x + (1 if x < CX else -1), 24, 58, stairs("trim", "west" if x < CX else "east", top=True))
    d.set(x, 26, 58, slab("trim"))
# Banners of tonight's opera between the columns: a moon over the sea
for c in (20, 44):
    for a in range(-1, 2):
        for y in range(8, 13):
            d.set(c + a, y, 57, "blue_wool" if y > 9 else "light_blue_wool" if (a + y) % 2 else "cyan_wool")
    d.set(c, 11, 57, "yellow_wool")
    d.set(c, 12, 57, "blue_wool")
    d.box(c - 2, 13, 57, c + 2, 13, 57, log("wood_beam", "x"))


MASKS = {-1: [".WWWW.", "WWWWWW", "WBWWBW", "WWWWWW", "BWWWWB", "WBBBBW", " .WW. "],
         1: [".WWWW.", "WWWWWW", "WBWWBW", "WWWWWW", "WBBBBW", "BWWWWB", " .WW. "]}


def pavilion(X, side):
    """The pavilions at the corners: a tall window with a balcony, a mask of joy or grief over it, a curved cap."""
    a, b = sorted((X(8), X(15)))
    west = way(side, "west")
    d.box(a, 0, 56, b, 0, 58, "foundation")
    d.box(a, 1, 56, b, 21, 58, lambda x, y, z: "wall" if x in (a, b) or z == 58 else None)
    d.box(a, 21, 50, b, 21, 58, lambda x, y, z: "wall" if x in (a, b) or z in (50, 58) else None)
    for level in (5, 15):
        d.box(a + 1, level, 55, b - 1, level, 57, "floor")
    for y1, y2 in ((1, 4), (6, 14), (16, 19)):
        d.clear(a + 1, y1, 55, b - 1, y2, 55)
    d.box(a + 1, 20, 51, b - 1, 20, 57, "flat_roof")
    for x in (a, b):
        d.box(x, 1, 59, x, 21, 59, "accent")
        d.set(x, 1, 59, "foundation")
    m = a + 3
    for y1, y2 in ((2, 3), (7, 11)):
        for x in (m, m + 1):
            d.box(x, y1, 58, x, y2, 58, "glass_pane")
            d.set(x, y2 + 1, 59, stairs("trim", "north", top=True)) if y1 < 7 else None
            d.set(x, y1 - 1, 59, slab("trim", top=True))
    d.set(m, 11, 58, stairs("trim", "west", top=True))
    d.set(m + 1, 11, 58, stairs("trim", "east", top=True))
    for row, line in enumerate(MASKS[side]):
        for i, c in enumerate(line):
            x, y = a + 1 + i, 20 - row
            if c == ".":
                d.set(x, y, 59, stairs("quartz", "east" if i < 3 else "west", top=row == 6))
            elif c != " ":
                d.set(x, y, 59, CREAM if c == "W" else None)
                if c == "B":
                    d.set(x, y, 58, "black_concrete")
    for x in range(a + 1, b):
        d.set(x, 5, 59, "trim")
        d.set(x, 6, 59, "trim_wall")
        d.set(x, 21, 59, stairs("trim", "north", top=True))
        if x in (a + 1, b - 1):
            d.set(x, 4, 59, stairs("trim", "north", top=True))
    for z in (42, 46, 50, 54, 58):                                 # The sides
        pilaster(west, X(8), z, 1, 20 if z < 50 else 21)
    for z in (44, 48, 52, 56):
        for y1, y2 in ((2, 3), (7, 9), (12, 13), (17, 18)):
            arched(west, X(8), z, y1, y2)
    for y in (5, 15):
        course(west, X(8), 42, 58, y, slab("trim", top=True))
    cornice(west, X(8), 42, 49, 20)
    course(west, X(8), 50, 58, 21, stairs("trim", way(side, "east"), top=True))
    for x in range(a - 1, b + 2):
        for z in range(49, 60):
            edge = x in (a - 1, b + 1) or z in (49, 59)
            d.set(x, 22, z, slab("trim") if edge else "trim")
    # A cap that swells before it closes, like a bell
    for i, (inset, up) in enumerate(((0, 23), (1, 24), (1, 25), (2, 26), (2, 27), (3, 28))):
        x1, x2, z1, z2 = a + inset, b - inset, 50 + inset, 58 - inset
        after = (1, 1, 2, 2, 3, 4)[i]
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x in (x1, x2) or z in (z1, z2):
                    facing = "south" if z == z1 else "north" if z == z2 else "east" if x == x1 else "west"
                    d.set(x, up, z, stairs("roof", facing) if after > inset else "roof")
                elif i == 5:
                    d.set(x, up, z, "roof")
    d.box(m, 29, 54, m + 1, 29, 54, "trim")
    for x in (m, m + 1):
        d.set(x, 30, 54, "trim_wall")
        d.set(x, 31, 54, slab("trim"))


both(pavilion)

# ------------------------------------------------------------------------------------------------ The auditorium

SOUTH = [(x, z) for x in range(14, 51) for z in range(18, 42)]
SILL = "red_nether_bricks"


def bay_edge(x, z):
    """Whether a wall between two boxes stands here."""
    if z < CZ:
        return z in (18, 21)
    angle = math.degrees(math.atan2(z - CZ, x - CX))
    return min(abs(angle - k) for k in (0, 22.5, 45, 67.5, 112.5, 135, 157.5, 180)) * math.pi / 180 * reach(x, z) < 0.5


for x, z in SOUTH:
    r = ring(x, z)
    if r > 16:
        continue
    # The floor of the stalls comes down to the orchestra in three wide steps, over the lake
    if r <= 10 and z >= 23:
        level = 5 if z >= 31 else 4 if z >= 27 else 3
        d.box(x, 3, z, x, level, z, "floor")
        d.set(x, level, z, "red_wool" if abs(x - CX) <= 1 else "floor")
    if r > 10:
        d.set(x, 5, z, "red_wool" if r in (12, 13, 15, 16) else CREAM)
    if r == 11:                                                    # Fronts of the boxes: cream, with a band of brass
        for level in TIERS:
            d.set(x, level, z, GOLD)
            d.set(x, level + 1, z, CREAM)
            d.set(x, level - 1, z, stairs("quartz", outward(x, z), top=True))
        if z >= 23:
            d.set(x, 6, z, CREAM if abs(x - CX) > 2 or z < 30 else None)
        edge = bay_edge(x, z)
        if edge:
            for level in (5,) + TIERS[:2]:
                d.box(x, level + 1, z, x, level + (3 if level > 5 else 3), z, "quartz_pillar[axis=y]")
            d.box(x, 21, z, x, 24, z, "quartz_pillar[axis=y]")
    if r in (12, 13):
        for level in (5, 10, 15):
            if bay_edge(x, z):
                d.box(x, level + 1, z, x, level + 4, z, "polished_cinnabar")
    if r == 14:                                                    # Back walls, papered in red; doors to the corridor
        for level in (5, 10, 15, 20):
            d.box(x, level + 1, z, x, level + 4, z, "cinnabar_bricks")
            d.set(x, level + 1, z, "polished_cinnabar")

BOXES = [(-90 + 22.5 * k + 11.25) for k in range(8)]               # Degrees from due south
for level in (5, 10, 15, 20):
    for k, turn in enumerate(BOXES):
        a = math.radians(turn)
        cells = {(round(CX + r * math.sin(a)), round(CZ + r * math.cos(a))) for r in (13.6, 14, 14.4)}
        for x, z in cells:
            if ring(x, z) == 14:
                d.clear(x, level + 1, z, x, level + 2, z)
        if level == 20:
            continue
        for r, off in ((12, -1.3), (12, 1.3)):                     # Two chairs at the front of each
            x, z = round(CX + r * math.sin(a) + off * math.cos(a)), round(CZ + r * math.cos(a) - off * math.sin(a))
            if ring(x, z) in (12, 13) and d.get(x, level + 1, z) is None and (k + level) % 7 != 2:
                seat(x, level + 1, z, opposite(outward(x, z)), "red_wool")
    if level < 20:
        for x in (CX - 12, CX + 12):                               # The boxes beside the stage
            for z in (19, 22):
                seat(x, level + 1, z, "east" if x < CX else "west", "red_wool")
            for z in (19, 23):
                X = x - 2 if x < CX else x + 2
                d.clear(X, level + 1, z, X, level + 2, z)

# The gods: benches on two steps behind a rail, and no walls between people
for x, z in SOUTH:
    r = ring(x, z)
    if r == 11:
        d.set(x, 21, z, "waxed_copper_bars") if not bay_edge(x, z) else None
    if r == 12:
        d.set(x, 21, z, stairs("spruce", outward(x, z)))
    if r == 13:
        d.set(x, 21, z, "spruce_planks")
        d.set(x, 22, z, stairs("spruce", outward(x, z))) if (x * 7 + z) % 11 else None
    if r == 14:
        d.clear(x, 21, z, x, 24, z)
        d.set(x, 21, z, "spruce_slab[type=bottom]")

# The box of honour, two storeys high, over the way into the stalls
for x in range(CX - 4, CX + 5):
    for z in range(33, 39):
        r = ring(x, z)
        inside = abs(x - CX) <= 3
        if 11 <= r <= 13 and inside:
            d.clear(x, 11, z, x, 19, z)
            d.set(x, 10, z, "purple_wool")
            if r == 11:
                d.set(x, 11, z, CREAM)
                d.set(x, 10, z, GOLD)
                d.set(x, 9, z, GOLD)
            if r == 13 or r == 12:
                d.set(x, 19, z, "purple_wool")
            if r == 11:
                d.set(x, 19, z, GOLD)
                d.set(x, 20, z, GOLD)
                d.set(x, 18, z, "purple_wool" if abs(x - CX) > 0 else GOLD)
                if abs(x - CX) == 3:
                    d.box(x, 12, z, x, 18, z, "purple_wool")
        if 11 <= r <= 13 and abs(x - CX) == 4:
            d.box(x, 11, z, x, 19, z, "quartz_pillar[axis=y]" if r == 11 else "polished_cinnabar")
        if r == 14 and inside:
            d.box(x, 11, z, x, 19, z, "purple_terracotta" if (x + 0) % 2 else "magenta_terracotta")
            if abs(x - CX) <= 1:
                d.clear(x, 11, z, x, 13, z)
for x in (31, 33):
    seat(x, 11, 36, "north", "purple_wool")
seat(32, 11, 36, "north", GOLD)
d.box(31, 20, 34, 33, 20, 34, GOLD)
d.set(32, 21, 34, GOLD)

# Ways in: doors from the landing, and an aisle between the boxes at the back
for x in range(CX - 2, CX + 3):
    for z in range(33, 43):
        r = ring(x, z)
        if 11 <= r <= 14 or z >= 41:
            d.clear(x, 6, z, x, 8, z)
            d.set(x, 5, z, "red_wool" if abs(x - CX) <= 1 else CREAM)
for x in (CX - 3, CX + 3):
    for z in range(34, 39):
        if ring(x, z) in (11, 12, 13):
            d.box(x, 6, z, x, 9, z, CREAM)

# Rows of seats, with a middle aisle; somebody left a few folded down for a bed
for row, z in enumerate((25, 26, 28, 29, 30, 32, 33)):
    if z in (28,):
        continue
    level = 5 if z >= 31 else 4 if z >= 27 else 3
    for x in range(CX - 9, CX + 10):
        if abs(x - CX) > 1 and reach(x, z) < 9.4 and abs(x - CX) < 9:
            d.set(x, level + 1, z, stairs(PLUSH, "south"))
d.set(27, 5, 29, "white_carpet")
# The big lamp: three rings of lights under the painted sky
RING_Y = 22
for radius, y in ((3.6, RING_Y), (2.4, RING_Y + 2), (1.2, RING_Y + 4)):
    for x in range(CX - 5, CX + 6):
        for z in range(CZ - 5, CZ + 7):
            far = math.hypot(x - CX, z - CZ - 1)
            if radius - 0.5 < far <= radius + 0.5:
                d.set(x, y, z, LAMP if (x + z) % 2 else GOLD)
                if (x + z) % 2 == 0:
                    d.set(x, y - 1, z, "iron_chain[axis=y]") if radius > 3 else None
                    d.set(x, y + 1, z, "yellow_candle[candles=4,lit=false]") if radius > 3 else None
            elif far <= radius and (x == CX or z == CZ + 1):
                d.set(x, y, z, GOLD)
d.box(CX, RING_Y - 2, CZ + 1, CX, 35, CZ + 1, CHAIN)
d.set(CX, RING_Y - 2, CZ + 1, LAMP)
for y in (RING_Y, RING_Y + 2, RING_Y + 4):
    d.set(CX, y, CZ + 1, GOLD)

# ---- The painted sky: a shallow dome of deep blue, with the constellations of the story in it
SKY = {}
for x in range(CX - 12, CX + 13):
    for z in range(18, CZ + 13):
        far = math.hypot(x - CX, z - CZ)
        if far <= 11.4:
            up = 25 + round(5.4 * math.sqrt(max(0, 1 - (far / 11.8) ** 2)))
            nearby = [25 + round(5.4 * math.sqrt(max(0, 1 - (min(math.hypot(x + a - CX, z + b - CZ), 11.8) / 11.8) ** 2))) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            colour = "blue_concrete" if far < 8 else "blue_terracotta" if far < 10.4 else GOLD
            star = (x * 37 + z * 91 + x * z * 7) % 23
            if far < 10 and star == 0:
                colour = "white_concrete"
            for y in range(min(nearby + [up]), up + 1):
                d.set(x, max(y, 25), z, colour)
            if z == 18:
                d.box(x, 25, z, x, up, z, "blue_terracotta")
            SKY[x, z] = up
for x, z in ((26, 28), (27, 29), (28, 29), (29, 30), (36, 27), (37, 28), (38, 27), (37, 26), (33, 20), (35, 21), (30, 19), (27, 21), (25, 24)):
    if (x, z) in SKY:                                              # The ship, the moon and the pole star
        d.set(x, SKY[x, z], z, "yellow_concrete")
for x, z in SOUTH:
    r = ring(x, z)
    if r in (11, 12, 13) and d.get(x, 25, z) in ("trim", None) and math.hypot(x - CX, z - CZ) > 11.4:
        d.set(x, 25, z, CREAM)
d.box(21, 25, 18, 43, 25, 23, lambda x, y, z: CREAM if (x, z) not in SKY else None)

# Over the painted sky: the loft where the big lamp was wound up. Nobody else ever came here
for x in range(CX - 12, CX + 13):
    for z in range(CZ - 5, CZ + 13):
        far = math.hypot(x - CX, z - CZ)
        if far <= 11.7:
            d.set(x, 32, z, "floor" if abs(x - CX) <= 1 and z > CZ + 2 or far < 4.2 and far > 1 or far > 10 else None)
            if far > 10 and d.get(x, 32, z) and z > 18:
                d.set(x, 32, z, "floor")
d.set(CX, 32, CZ + 1, CHAIN)
d.box(CX, 33, CZ + 1, CX, 37, CZ + 1, CHAIN)
d.box(CX - 2, 33, CZ + 1, CX - 2, 37, CZ + 1, log("wood_beam"))
d.box(CX + 2, 33, CZ + 1, CX + 2, 37, CZ + 1, log("wood_beam"))
d.box(CX - 2, 38, CZ + 1, CX + 2, 38, CZ + 1, log("wood_beam", "x"))
d.set(CX - 1, 34, CZ + 1, log("spruce_log", "x"))                  # The drum of the winch
d.set(CX, 34, CZ + 1, log("spruce_log", "x"))
d.set(CX + 1, 34, CZ + 1, log("spruce_log", "x"))
d.set(CX + 3, 34, CZ + 1, "wood_fence")

# ------------------------------------------------------------------------------------------------ The orchestra and the stage

for x in range(22, 43):                                            # The pit
    for z in range(18, 23):
        d.clear(x, 1, z, x, 9, z)
        d.set(x, 0, z, "floor")
        if z == 22:
            d.box(x, 1, z, x, 4, z, "polished_cinnabar")
            d.set(x, 5, z, GOLD)
            d.set(x, 4, z, "polished_cinnabar")
for x in (21, 43):
    d.box(x, 1, 18, x, 9, 23, CREAM)
for x in range(23, 42):                                            # Chairs and stands, turned towards the conductor
    for z in (19, 20, 21):
        if (x + z * 2) % 3 == 0 and abs(x - CX) > 1:
            seat(x, 1, z, "east" if x < CX else "west", "spruce")
        elif (x + z * 2) % 3 == 1 and abs(x - CX) > 2 and z != 20:
            d.set(x, 1, z, "lectern[facing=" + ("west" if x < CX else "east") + ",has_book=false,powered=false]")
d.set(CX, 1, 21, "red_wool")
d.set(CX, 1, 20, "lectern[facing=south,has_book=true,powered=false]")
for x, z, block in ((23, 18, "note_block[instrument=basedrum,note=0,powered=false]"), (24, 18, "cauldron"), (25, 18, "cauldron"), (40, 18, "jukebox"), (41, 18, "bell[attachment=floor,facing=south]"), (38, 18, "note_block[instrument=harp,note=0,powered=false]")):
    d.set(x, 1, z, block)
d.box(39, 1, 18, 39, 3, 18, "stripped_dark_oak_log[axis=y]")       # A double bass against the wall

# ---- The proscenium: an opening 17 wide and 12 high in a frame of cream and brass
for x in range(20, 45):
    for y in range(6, 25):
        far = abs(x - CX)
        opening = far <= 8 and y <= 17 or far <= 7 and y == 18 or far <= 5 and y == 19
        frame = not opening and (far <= 10 and y <= 20 or far <= 6 and y == 21)
        for z in (TS, TS + 1):
            if opening:
                d.clear(x, y, z, x, y, z)
            elif z == TS + 1 and 20 <= x <= 44:
                if frame:
                    d.set(x, y, z, GOLD if far == 9 and y <= 18 or 6 < y and y in (18, 19, 20) and far <= 8 and (y == 20 or far > 7 or y == 19) else CREAM)
                elif far <= 11:
                    d.set(x, y, z, "polished_cinnabar" if y < 22 else CREAM)
        d.set(x, y, TS, None if opening else "wall")
for a in range(-2, 3):                                             # A shield over the middle: a moon with a ship before it
    for b in range(20, 25):
        if abs(a) + abs(b - 22) <= 3:
            d.set(CX + a, b, TS + 2, "blue_concrete" if abs(a) + abs(b - 22) < 3 else GOLD)
d.set(CX, 22, TS + 2, "yellow_concrete")
d.set(CX + 1, 22, TS + 2, "yellow_concrete")
d.set(CX, 23, TS + 2, "yellow_concrete")
for x in range(23, 42):                                            # The apron curves out over the pit
    for z in (17, 18, 19):
        if z < 19 or abs(x - CX) <= 6:
            d.set(x, STAGE, z, "floor")
            d.set(x, STAGE - 1, z, "dark_oak_planks" if z > 17 else "wall")
for x in range(26, 39, 2):                                         # Footlights
    d.set(x, STAGE + 1, 19 if abs(x - CX) <= 6 else 18, slab(GOLD))

# The curtain, drawn aside, and the borders over it
for x in range(23, 42):
    far = abs(x - CX)
    z = 15 if x % 2 else 16
    fold = "red_wool" if (x // 2) % 3 else "red_concrete"
    if far <= 9:
        for y in range(6, 18):                                     # Tied back at the height of a man
            if far > 6.4 + max(0, 9 - y) * 0.2 - max(0, y - 10) * 0.42:
                d.set(x, y, z, fold)
        for y in range(17 - (1 if far % 6 in (2, 3, 4) else 0), 22):
            d.set(x, y, z, fold)
        if far % 6 == 3:
            d.set(x, 15, z, GOLD)
for x in (23, 24, 40, 41):
    d.set(x, 9, 15 if x % 2 else 16, GOLD)

# ---- The scenery: the sea in three rows, the ship upon it, and the moon coming down
WATER = ("light_blue_concrete", "blue_concrete", "cyan_concrete")


def sea(z, base, swing, length, shift, colour, foam):
    """A row of painted waves, cut out of board."""
    for x in range(21, 44):
        wave = base + swing * math.sin((x + shift) / length)
        top = STAGE + max(1, round(wave))
        d.box(x, STAGE + 1, z, x, top, z, colour)
        rising = math.cos((x + shift) / length)
        d.set(x, top + 1, z, stairs(foam, "east" if rising > 0 else "west") if abs(rising) > 0.45 else slab(foam))


sea(14, 0.9, 0.8, 1.7, 0, "light_blue_concrete", "white_concrete")
sea(11, 1.7, 1.1, 2.1, 3, "cyan_concrete", "light_blue_concrete")
sea(8, 2.4, 1.2, 2.6, 1, "blue_concrete", "cyan_concrete")
for z in (14, 11, 8):                                              # Ways through between the waves, left and right
    for x in (21, 22, 42, 43) + ((25, 26, 38, 39) if z == 14 else ()):
        d.clear(x, STAGE + 1, z, x, STAGE + 6, z)
SX = 23                                                            # Where its stern stands
for x in range(SX, SX + 13):                                       # The ship, built to be boarded
    for z in (9, 10):
        stern, bow = x - SX, SX + 12 - x
        low = STAGE + (3 if stern == 0 or bow <= 1 else 2 if bow == 2 else 1)
        high = STAGE + (5 if stern <= 2 or bow <= 1 else 4)
        d.box(x, low, z, x, high, z, "spruce_planks" if (low + x) % 5 else "stripped_spruce_log[axis=x]")
        if z == 10:
            d.set(x, high, z, "stripped_dark_oak_log[axis=x]")
        elif stern > 2 and bow > 1:
            d.set(x, high, z, "spruce_slab[type=top]")
for x in (SX + 4, SX + 8):
    d.set(x, STAGE + 3, 10, "black_concrete")
d.set(SX + 13, STAGE + 6, 10, "stripped_spruce_log[axis=x]")
d.set(SX + 14, STAGE + 7, 10, "stripped_spruce_log[axis=x]")
d.set(SX + 13, STAGE + 5, 10, GOLD)                                # The figurehead
MAST = SX + 6
d.box(MAST, STAGE + 5, 9, MAST, STAGE + 13, 9, "stripped_spruce_log[axis=y]")
for y, wide in ((7, 2), (8, 3), (9, 3), (10, 3), (11, 3), (12, 2)):    # Its sail, blown full
    for x in range(MAST - wide, MAST + wide + 1):
        d.set(x, STAGE + y, 10, "white_wool" if (x - MAST) % 3 else "red_wool")
d.box(MAST - 3, STAGE + 13, 9, MAST + 3, STAGE + 13, 9, "stripped_spruce_log[axis=x]")
d.set(MAST, STAGE + 14, 9, "spruce_fence")
d.set(MAST + 1, STAGE + 14, 9, "red_wool")
for i in range(4):                                                 # Steps up to it from behind
    d.box(SX + i, STAGE + 1, 7, SX + i, STAGE + i, 7, "spruce_planks") if i else None
    d.set(SX + i, STAGE + 1 + i, 7, stairs("spruce", "east"))
d.box(SX + 4, STAGE + 1, 7, SX + 8, STAGE + 4, 7, "spruce_planks")
d.box(SX + 4, STAGE + 4, 8, SX + 8, STAGE + 4, 8, "spruce_planks")
d.clear(SX + 4, STAGE + 5, 8, SX + 8, STAGE + 7, 8)

MX, MY, MZ = 38, 14, 6                                             # The moon: two chains, one a little longer than the other
for x in range(MX - 6, MX + 7):
    for y in range(MY - 6, MY + 7):
        far = math.hypot(x - MX, y - MY)
        if far <= 5.4:
            a, b = x - MX, y - MY
            smile = (abs(a), b) in ((2, 1), (3, 1), (3, -1), (2, -2), (1, -3), (0, -3)) or (a, b) == (0, 0)
            d.set(x, y, MZ, "orange_terracotta" if smile else "white_concrete" if far > 4.5 else "yellow_concrete")
for x, top in ((MX - 3, 4), (MX + 3, 4)):
    d.box(x, MY + top + 1, MZ, x, TT - 6, MZ, CHAIN)
for x in range(TW + 2, TE - 1):                                    # The night behind it, and stars on threads
    for y in range(STAGE + 1, 23):
        n = (x * 53 + y * 97 + x * y * 3) % 37
        d.set(x, y, 4, "white_concrete" if n == 0 else "yellow_concrete" if n == 5 else "black_wool" if y > 17 else "blue_wool" if y > 10 else "purple_wool" if y > 7 else "magenta_wool")
for x, y in ((24, 17), (31, 13), (33, 17), (30, 18), (44, 12), (22, 12)):
    d.box(x, y + 1, 6, x, TT - 6, 6, CHAIN)
    d.set(x, y, 6, "yellow_concrete")

# ---- Hanging in the tower: the other acts, waiting
def drop(z, low, high, picture):
    """A painted cloth that hangs from the grid."""
    for x in range(22, 43):
        for y in range(low, high + 1):
            d.set(x, y, z, picture(x - CX, y - low, high - low))
        if x in (22, 32, 42):
            d.box(x, high + 1, z, x, TT - 6, z, CHAIN)
    d.box(21, high, z, 43, high, z, log("wood_beam", "x"))


def forest(a, b, top):
    trunk = min(abs(a - t) for t in (-8, -3, 2, 7)) == 0
    crown = min(math.hypot((a - t) / 2.6, (b - 9) / 4) for t in (-8, -3, 2, 7)) < 1
    return "green_wool" if crown and (a + b) % 3 else "lime_wool" if crown else "brown_wool" if trunk else "yellow_wool" if b > 9 else "orange_wool" if b > 4 else "green_terracotta"


def palace(a, b, top):
    pillar = a % 5 == 0
    arch_ = not pillar and b < 8 and not (b == 7 and a % 5 in (1, 4))
    return "white_wool" if pillar or b in (8, 9, 12) else "pink_wool" if arch_ and b > 3 else "red_wool" if arch_ else "light_gray_wool"


drop(12, 27, 39, forest)
drop(9, 25, 37, palace)
for x in range(23, 42):                                         # Clouds on a batten
    if math.sin(x * 0.9) > -0.3:
        d.set(x, 24 + (x % 3 == 0), 13, "white_wool")
d.box(22, 26, 13, 42, 26, 13, log("wood_beam", "x"))
for x in (24, 40):
    d.box(x, 27, 13, x, TT - 6, 13, CHAIN)

# ---- Galleries up in the tower, a bridge, and the grid
GRID = TT - 5
for x in list(range(18, 21)) + list(range(44, 47)):
    for z in range(3, 17):
        for level in (20, 30):
            d.set(x, level, z, "floor")
            if x in (20, 44):
                d.set(x, level + 1, z, "wood_fence")
for z in range(4, 16, 2):                                          # Belaying pins and coils of rope along the wall
    for x, side in ((18, "east"), (46, "west")):
        d.set(x, 22, z, f"tripwire_hook[attached=false,facing={side}]")
        if z in (4, 12):
            d.set(x, 21, z, "brown_wool" if z % 8 else "barrel[facing=up]")
for x in range(20, 45):                                            # The bridge behind the proscenium
    d.box(x, 20, 15, x, 20, 16, None)
    d.set(x, 23, 16, "floor")
    d.set(x, 23, 15, "floor")
    d.set(x, 24, 14, None)
    d.set(x, 24, 15, None)
for x in range(21, 44):
    d.set(x, 23, 14, "wood_fence")
    d.set(x, 24, 16, LAMP if x % 4 == 0 else None)
    d.box(x, 21, 15, x, 22, 16, None)
for z in (15, 16):
    for x, step, side in ((20, 1, "east"), (44, -1, "west")):
        d.set(x, 21, z, None)
        d.set(x - step, 21, z, stairs("wood", side))
        d.set(x, 21, z, "wood")
        d.set(x, 22, z, stairs("wood", side))
        d.set(x + step, 22, z, "wood")
        d.set(x + step, 23, z, stairs("wood", side))
        d.box(x + step, 24, z, x + step, 26, z, None)
        d.box(x, 23, z, x, 26, z, None)
        d.set(x + 2 * step, 23, z, "wood")
for x in range(18, 47):
    for z in range(3, 17):
        d.set(x, GRID, z, log("wood_beam", "z") if x % 3 == 0 else "waxed_copper_grate" if (x in (19, 20, 44, 45) or z in (3, 10, 16)) else None)
for y in range(21, GRID + 1):                                      # Ladders: the only way up
    d.set(18, y, 3, "ladder[facing=south]")
    d.set(46, y, 3, "ladder[facing=south]")
d.set(18, GRID, 4, "waxed_copper_grate")
d.set(46, GRID, 4, "waxed_copper_grate")
d.loot(19, 31, 16, "warehouse", "north")
d.loot(45, GRID + 1, 16, "treasure", "north")
d.set(20, GRID + 1, 16, "barrel[facing=up]")
d.set(44, GRID + 1, 12, "white_carpet")                            # Someone slept where nobody would look
d.set(44, GRID + 1, 13, "gray_carpet")
d.set(45, GRID + 1, 13, "brown_candle[candles=1,lit=false]")
for y in range(GRID + 1, TT + 1):                                  # And one more ladder, to the attic under the ridge
    d.set(32, y, 3, "ladder[facing=south]")
d.set(32, GRID, 3, "waxed_copper_grate")
d.set(32, GRID, 4, "waxed_copper_grate")
for x, z, block in ((29, 8, "hay_block[axis=x]"), (30, 8, "white_carpet"), (35, 7, "barrel[facing=up]"), (35, 8, "blue_wool"), (27, 13, "chiseled_bookshelf[facing=south]"), (28, 13, "white_wool")):
    d.set(x, TT + 1, z, block)
d.set(35, TT + 2, 7, "white_candle[candles=1,lit=false]")
d.loot(33, TT + 1, 13, "treasure", "north")

# ------------------------------------------------------------------------------------------------ The great stair

d.clear(21, 1, 43, 43, 19, 48)
for x in (20, 44):                                                 # Its side walls, and the wall towards the salon
    d.box(x, 1, 43, x, 19, 48, CREAM)
d.box(20, 6, 49, 44, 19, 49, CREAM)
d.box(21, 1, 42, 43, 19, 42, CREAM)
d.box(21, 20, 43, 43, 20, 48, "flat_roof")
for x in range(24, 41):                                            # The glass roof
    for z in range(43, 49):
        d.set(x, 20, z, log("wood_beam", "z") if x % 4 == 0 else "glass")
        if z in (43, 48):
            d.set(x, 21, z, slab("trim"))
for x in range(21, 44):
    for z in range(43, 55):
        far = max(abs(x - CX), abs(z - 48.5) * 2)
        d.set(x, 0, z, "polished_diorite" if (x + z) % 2 else "polished_blackstone" if (x // 2 + z // 2) % 2 else "smooth_quartz")
for x in list(range(16, 21)) + list(range(44, 49)):
    for z in range(49, 55):
        d.set(x, 0, z, "polished_diorite" if (x + z) % 2 else "polished_blackstone" if (x // 2 + z // 2) % 2 else "smooth_quartz")
d.box(16, 5, 50, 48, 5, 54, "floor")
d.box(21, 5, 43, 43, 5, 44, CREAM)
for i in range(5):                                                 # Up to the landing, nine wide
    for x in range(28, 37):
        d.set(x, 1 + i, 49 - i, stairs("quartz", "north"))
        if i:
            d.box(x, 1, 49 - i, x, i, 49 - i, CREAM)
        if abs(x - CX) <= 2:
            d.set(x, 1 + i, 49 - i, stairs("red_wool", "north"))
    for x in (27, 37):
        d.box(x, 1, 49 - i, x, 1 + i, 49 - i, CREAM) if i < 4 else None
        d.set(x, 2 + i, 49 - i, RAIL) if i < 4 else None
d.set(28, 6, 45, None)
for x in range(28, 37):
    d.set(x, 5, 45, stairs("red_wool" if abs(x - CX) <= 2 else "quartz", "north"))


def half_stair(X, side):
    """From the landing on to the first tier, and the galleries beside the stair."""
    west, east = way(side, "west"), way(side, "east")
    for x in range(21, 28):
        for z in range(45, 49):
            d.set(X(x), 5, z, CREAM)
    for z in (46, 47, 48):
        d.set(X(27), 5, z, GOLD)
        d.set(X(27), 6, z, RAIL)
    for z in (43, 44):
        for i in range(5):
            d.set(X(27 - i), 6 + i, z, stairs("quartz", west))
            d.set(X(27 - i), 5 + i, z, CREAM if i == 0 else stairs("quartz", east, top=True))
        for x in (21, 22):
            d.set(X(x), 10, z, CREAM)
    for i in range(5):
        d.set(X(27 - i), 7 + i, 45, RAIL)
        d.set(X(27 - i), 6 + i, 45, GOLD) if i else None
    d.set(X(27), 7, 45, None)
    d.set(X(27), 6, 45, None)
    for z in range(45, 49):                                        # The upper gallery
        for x in (21, 22):
            d.set(X(x), 10, z, CREAM)
        d.set(X(22), 11, z, RAIL)
        d.set(X(22), 9, z, stairs("quartz", west, top=True))
    for x, z in ((21, 45), (21, 48), (27, 48)):                    # Columns all the way up
        for y in range(1, 20):
            if d.get(X(x), y, z) in (None, RAIL):
                d.set(X(x), y, z, "quartz_pillar[axis=y]")
    for z in (45, 47):
        d.box(X(20), 16, z, X(20), 18, z, None)
        d.set(X(20), 16, z, RAIL)
    # A lamp bearer at the foot of the stair
    x = X(26)
    d.box(x, 1, 50, x, 1, 50, "polished_blackstone")
    d.set(x, 2, 50, GOLD)
    d.set(x, 3, 50, "polished_sulfur_wall")
    d.set(x, 4, 50, "white_candle[candles=4,lit=false]")
    d.set(X(27), 1, 50, None)
    # Doors
    for y in (6, 7):                                               # Landing gallery to the salon
        for x in (24, 25):
            d.set(X(x), y, 49, "air")
    d.set(X(24), 8, 49, stairs("quartz", west, top=True))
    d.set(X(25), 8, 49, stairs("quartz", east, top=True))
    for level in (5, 10):                                          # To the rooms at the side
        d.box(X(20), level + 1, 46, X(20), level + 2, 46, None)
        d.set(X(20), level, 46, CREAM)
        d.door(X(20), level + 1, 46, west, "dark_oak", open=True)
    d.box(X(20), 1, 46, X(20), 2, 46, None)
    d.door(X(20), 1, 46, west, "dark_oak", open=True)
    for z in (41, 42):                                             # Under the galleries, to the lower corridor
        d.box(X(26), 1, z, X(26), 2, z, None)
    d.door(X(26), 1, 42, "north", "dark_oak", open=False)
    for y in (12, 13, 14, 17, 18):                                 # Panels of red on the tall walls
        for x in (24, 25):
            d.set(X(x), y, 42, "polished_cinnabar")
    d.set(X(23), 13, 42, GOLD)
    d.set(X(26), 13, 42, GOLD)


both(half_stair)
for y in range(11, 19):                                            # A tall mirror over the doors to the stalls
    for x in range(29, 36):
        frame = x in (29, 35) or y in (11, 18)
        d.set(x, y, 42, GOLD if frame else "light_blue_stained_glass" if (x + y) % 5 else "white_stained_glass")
for y in (12, 13, 17, 18):                                         # And openings from the museum down into the hall
    for x in (29, 30, 31, 32, 33, 34, 35):
        if y > 15:
            d.set(x, y, 49, None)
for x in range(29, 36):
    d.set(x, 16, 49, RAIL)
    d.set(x, 17, 49, None)
for x, y, z in ((32, 19, 46), (32, 18, 46), (32, 17, 46)):
    d.set(x, y, z, CHAIN)
for x in range(29, 36):
    for z in range(43, 49):
        far = math.hypot(x - 32, z - 46)
        if 1.6 < far <= 2.6:
            d.set(x, 15, z, LAMP if (x + z) % 2 else GOLD)
        elif far <= 1.6:
            d.set(x, 16, z, GOLD if x == 32 or z == 46 else None)

# ---- The entrance hall: ropes, programmes, dropped gloves
for x in range(16, 49):
    if not 27 < x < 37 and d.get(x, 4, 49) is None:
        d.set(x, 4, 49, stairs("quartz", "south", top=True))
for x in (17, 23, 41, 47):
    d.box(x, 1, 53, x, 4, 53, "quartz_pillar[axis=y]")
for x in (20, 44):
    d.set(x, 4, 52, LAMP)
d.set(32, 4, 52, LAMP)
for z in range(50, 64):
    for x in (31, 32, 33):                                         # The red carpet, out to the kerb
        if z != 55 and d.get(x, 1, z) is None and d.get(x, 0, z):
            d.set(x, 1, z, "red_carpet")
    if z > 58 and z % 2 == 0:
        for x in (29, 35):
            d.set(x, 1, z, "polished_sulfur_wall")
d.set(34, 1, 52, "white_carpet")
d.set(28, 1, 61, "poppy")

# ---- Ground floor, west: the cloakroom, and the shop for programmes in the pavilion. East: café and box office
def ground(X, side):
    west, east = way(side, "west"), way(side, "east")
    d.box(X(15), 1, 49, X(15), 4, 57, CREAM)
    d.box(X(9), 1, 49, X(19), 4, 49, CREAM)
    d.box(X(20), 1, 49, X(20), 4, 49, CREAM)
    d.box(X(9), 0, 43, X(19), 0, 48, "floor" if side < 0 else "green_terracotta")
    d.box(X(9), 0, 50, X(14), 0, 57, "red_wool" if side < 0 else "polished_andesite")
    for z in (51, 52):                                             # The door of the shop or the office
        d.clear(X(15), 1, z, X(15), 2, z) if z == 51 else None
    for z in (53, 54):
        d.set(X(15), 1, z, stairs("wood", east, top=True))
        d.set(X(15), 2, z, None if side < 0 else BARS)
        d.set(X(15), 3, z, GOLD)
    for x in (17, 18):
        d.set(X(x), 1, 49, stairs("wood", "south", top=True))
        d.clear(X(x), 2, 49, X(x), 3, 49)
    d.clear(X(14), 1, 49, X(14), 2, 49)


both(ground)
for z in (44, 46):                                                 # Coats that nobody came back for
    for x in range(9, 13 if z == 44 else 19):
        if x in (13, 14, 15, 16):
            continue
        d.set(x, 1, z, ("black_wool", "brown_wool", "gray_wool", "green_wool", "red_wool", "blue_wool", "white_wool")[(x * 5 + z) % 7] if (x * 3 + z) % 5 else None)
        d.set(x, 2, z, "wood_slab[type=bottom]" if d.get(x, 1, z) else "wood_fence")
d.set(9, 1, 48, "barrel[facing=up]")
d.set(10, 1, 48, "decorated_pot")                                  # Umbrellas
d.loot(19, 1, 43, "home", "south")
for z in (56, 57):
    mixed(9, 1, z, 14, 1, z, ["bookshelf", "chiseled_bookshelf[facing=north]", "blue_wool"]) if z == 57 else None
d.box(9, 1, 50, 9, 2, 52, "bookshelf")
d.set(12, 1, 53, "wood_fence")
d.set(12, 2, 53, "blue_carpet")
d.loot(9, 1, 55, "shop", "east")
for x, z in ((46, 44), (49, 44), (53, 44), (46, 47), (54, 47)):    # The café, chairs still pulled out
    table(x, 1, z, "white_carpet")
    seat(x + 1, 1, z, "west", "spruce")
    if (x + z) % 2 == 0:
        seat(x - 1, 1, z, "east", "spruce")
mixed(50, 1, 48, 55, 1, 48, ["smoker[facing=north,lit=false]", "barrel[facing=up]", "wood", "cauldron"])
d.set(52, 2, 48, "cake[bites=3]")
d.loot(55, 1, 43, "kitchen", "west")
d.box(52, 1, 57, 55, 2, 57, "chiseled_bookshelf[facing=north]")
seat(50, 1, 53, "west", "red_wool")
d.set(52, 1, 50, "iron_block")                                     # The safe of the box office
d.set(53, 1, 50, "iron_block")
d.loot(54, 1, 50, "treasure", "south")
d.set(53, 1, 54, "wood_fence")
d.set(53, 2, 54, "yellow_candle[candles=2,lit=false]")

# ------------------------------------------------------------------------------------------------ The salon

for x in range(16, 49):
    for z in range(50, 55):
        d.clear(x, 6, z, x, 13, z)
        d.set(x, 5, z, ("dark_oak_planks", "birch_planks")[(x // 2 + z // 2) % 2] if z not in (50, 54) else "polished_cinnabar")
        far = abs((x - 16) % 11 - 5)                               # A painted ceiling: clouds round three suns
        near = math.hypot(far, (z - 52) * 1.2)
        d.set(x, 14, z, GOLD if z in (50, 54) or far == 5 and x not in (16, 48) else "yellow_concrete" if near < 1 else "pink_wool" if near < 2.1 else "white_wool" if (x * 7 + z * 11) % 5 < 2 else "light_blue_wool")
for x in range(16, 49):                                            # Mirrors opposite the windows
    k = (x - 20) % 6
    if x in (24, 25, 39, 40):
        continue
    for y in range(6, 14):
        glass = k in (5, 0, 1) and 7 <= y <= 12 and x not in (23, 26, 38, 41)
        d.set(x, y, 49, "light_blue_stained_glass" if glass and (x + y) % 4 else "white_stained_glass" if glass else GOLD if y in (6, 13) or k == 3 else CREAM)
for x in range(16, 49):                                            # The street wall, dressed inside
    k = (x - 20) % 6
    if k == 3:
        d.box(x, 6, 54, x, 13, 54, "quartz_pillar[axis=y]")
        d.set(x, 12, 54, GOLD)
for c in (21, 32, 43):
    d.set(c, 13, 52, CHAIN)
    d.set(c, 12, 52, CHAIN)
    for x, z in ((c - 1, 52), (c + 1, 52), (c, 51), (c, 53)):
        d.set(x, 11, z, LAMP)
        d.set(x, 12, z, "yellow_candle[candles=3,lit=false]")
    d.set(c, 11, 52, GOLD)
    d.set(c, 10, 52, "waxed_copper_bulb[lit=false,powered=false]")
for c in (26, 38):                                                 # Round sofas, with a palm growing out of the middle
    for x, z, side in ((c, 51, "north"), (c, 53, "south"), (c - 1, 52, "west"), (c + 1, 52, "east")):
        seat(x, 6, z, side, "red_wool")
    d.set(c, 6, 52, "red_wool")
    d.set(c, 7, 52, "potted_azalea_bush")
d.box(30, 6, 53, 34, 6, 53, "white_wool")                          # The buffet of the last interval
for x, block in ((30, "cake[bites=2]"), (31, "white_candle[candles=3,lit=false]"), (32, "decorated_pot"), (33, "white_candle[candles=3,lit=false]"), (34, "cake[bites=0]")):
    d.set(x, 7, 53, block)
for x, z in ((18, 51), (19, 51), (19, 52)):                        # A grand piano, its lid up
    d.set(x, 6, z, "black_concrete")
d.set(18, 6, 52, stairs("polished_blackstone", "north", top=True))
d.set(19, 7, 51, stairs("black_concrete", "east", top=True))
seat(18, 6, 53, "north", "dark_oak")
d.loot(47, 6, 51, "kitchen", "south")
d.set(47, 6, 53, "barrel[facing=up]")


def alcove(X, side):
    """The ends of the salon, in the pavilions, and the rooms behind."""
    west, east = way(side, "west"), way(side, "east")
    d.box(X(15), 6, 49, X(15), 14, 58, CREAM)
    for z in (51, 52, 53):
        d.clear(X(15), 6, z, X(15), 10 + (z == 52), z)
    d.set(X(15), 11, 52, GOLD)
    d.box(X(9), 5, 50, X(14), 5, 57, "blue_wool" if side < 0 else "green_wool")
    d.box(X(9), 6, 49, X(14), 14, 49, "blue_terracotta" if side < 0 else "green_terracotta")
    d.box(X(9), 6, 43, X(19), 14, 48, None)
    d.box(X(9), 6, 49, X(19), 14, 49, CREAM)
    for x in range(9, 15):
        d.box(X(x), 6, 49, X(x), 13, 49, "blue_terracotta" if side < 0 else "green_terracotta")
    d.box(X(9), 10, 43, X(19), 10, 48, "floor")
    d.clear(X(14), 6, 49, X(14), 7, 49)
    d.box(X(9), 14, 50, X(14), 14, 57, "blue_concrete" if side < 0 else "green_concrete")
    d.set(X(11), 13, 53, CHAIN)
    d.set(X(11), 12, 53, LAMP)


both(alcove)
counter(9, 51, 9, 56, 6, "east", "dark_oak")                       # West: a bar. East: a fire to sit by
for z in (51, 53, 55):
    d.set(9, 7, z, ("green_candle[candles=4,lit=false]", "brown_candle[candles=3,lit=false]", "white_candle[candles=2,lit=false]")[z // 2 % 3])
for z in (52, 54, 56):
    d.set(11, 6, z, "spruce_fence")
    d.set(11, 7, z, "red_carpet")
d.loot(13, 6, 57, "kitchen", "north")
d.box(55, 6, 52, 55, 9, 54, "bricks")
d.set(55, 6, 53, "campfire[lit=false]")
d.box(55, 7, 53, 55, 7, 53, None)
for z, side in ((51, "south"), (55, "north")):
    seat(53, 6, z, side, "green_wool")
seat(51, 6, 53, "east", "green_wool")
d.set(52, 5, 53, "white_wool")
# Behind the bar: the card room. Behind the fire: the pantry. Above them: the director, and the library of scores
d.box(9, 5, 43, 19, 5, 48, "green_wool")
for x, z in ((11, 45), (17, 45)):
    table(x, 6, z, "green_carpet")
    for dx, dz, side in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
        if (x + dx * 2 + dz) % 5:
            seat(x + dx, 6, z + dz, side, "dark_oak")
d.loot(9, 6, 48, "treasure", "north")
d.box(45, 5, 43, 55, 5, 48, "white_terracotta")
mixed(50, 6, 48, 55, 6, 48, ["barrel[facing=north]", "smoker[facing=north,lit=false]", "cauldron", "barrel[facing=up]"])
mixed(52, 6, 43, 55, 7, 43, ["barrel[facing=south]", "wood", "barrel[facing=south]"])
table(50, 6, 45, "white_carpet")
d.loot(46, 6, 48, "kitchen", "north")
d.box(9, 10, 43, 19, 10, 48, "red_wool")
counter(11, 45, 13, 45, 11, "south", "dark_oak")
seat(12, 11, 44, "south", "red_wool")
d.set(11, 12, 45, "red_candle[candles=2,lit=false]")
d.set(13, 12, 45, "white_carpet")
seat(12, 11, 47, "north", "dark_oak")
d.box(9, 11, 47, 9, 13, 48, "bookshelf")
d.box(17, 11, 48, 19, 11, 48, "red_wool")
d.loot(9, 11, 43, "office", "east")
d.set(19, 11, 43, "decorated_pot")
d.box(45, 10, 43, 55, 10, 48, "floor")
for z in (43, 48):
    mixed(52 if z == 43 else 47, 11, z, 55, 13, z, ["bookshelf", "bookshelf", "chiseled_bookshelf[facing=" + ("south" if z == 43 else "north") + "]"])
d.set(51, 11, 45, "lectern[facing=west,has_book=true,powered=false]")
table(53, 11, 46, "brown_carpet")
seat(54, 11, 46, "west", "dark_oak")
d.loot(46, 11, 43, "books", "south")

# ------------------------------------------------------------------------------------------------ The museum under the roof

for x in range(9, 56):
    for z in range(43, 58):
        if d.get(x, 15, z) in ("floor", None) and not (20 <= x <= 44 and z < 50) and (z < 55 or x < 15 or x > 49):
            d.set(x, 15, z, "floor")
for x in range(16, 49):
    d.set(x, 15, 54, "red_wool")
    if (x - 17) % 6:                                               # An arcade towards the windows of the attic
        d.clear(x, 16, 55, x, 18 - ((x - 17) % 6 in (1, 5)), 55)
        d.set(x, 15, 55, "trim")
# The house itself, made of matchwood, one block for each five
mx, mz = 29, 50
d.box(28, 16, 50, 36, 16, 53, "spruce_slab[type=top]")
for x in range(29, 36):
    d.set(x, 17, 53, "polished_calcite_slab[type=bottom]" if x % 2 else "calcite")
    d.set(x, 17, 52, "polished_calcite")
    d.set(x, 17, 51, "polished_calcite" if 30 <= x <= 34 else None)
    d.set(x, 17, 50, "polished_calcite")
    d.set(x, 18, 50, "polished_calcite" if 31 <= x <= 33 else None)
d.set(32, 18, 51, "waxed_oxidized_copper")
d.set(32, 19, 51, "lightning_rod[facing=up]")
d.set(31, 18, 51, stairs("waxed_oxidized_cut_copper", "east"))
d.set(33, 18, 51, stairs("waxed_oxidized_cut_copper", "west"))
for x in (31, 32, 33):
    d.set(x, 19, 50, stairs("waxed_oxidized_cut_copper", "north") if x != 32 else "waxed_oxidized_cut_copper")
HEADS = ("skeleton_skull[rotation=0,powered=false]", "carved_pumpkin[facing=south]", "zombie_head[rotation=0,powered=false]", "piglin_head[rotation=0,powered=false]")
for i, (x, cloth, second) in enumerate(((18, "blue", "white"), (21, "red", "yellow"), (24, "purple", "black"), (40, "green", "lime"), (43, "white", "light_blue"), (46, "black", "orange"))):
    d.set(x, 16, 51, "polished_blackstone")                        # Costumes of famous nights, on their stands
    d.set(x, 17, 51, cloth + "_wool")
    d.set(x, 18, 51, second + "_wool")
    d.set(x, 19, 51, HEADS[i % 4] if i % 4 != 1 else HEADS[1])
for x in range(9, 15):                                             # West: posters and the first chandelier. East: the rehearsal room
    d.set(x, 16, 43, ("yellow_wool", "blue_wool", "red_wool", None, None, None)[x - 9])
    d.set(x, 17, 43, ("red_wool", "white_wool", "black_wool", None, None, None)[x - 9])
d.loot(9, 16, 57, "treasure", "north")
d.set(11, 16, 53, GOLD)
d.set(11, 17, 53, LAMP)
d.box(9, 16, 46, 9, 18, 48, "chiseled_bookshelf[facing=east]")
for x, z in ((51, 52), (53, 52), (51, 54), (53, 54), (52, 56), (54, 56)):
    seat(x, 16, z, "north", "spruce")
d.set(52, 16, 49, "lectern[facing=south,has_book=true,powered=false]")
for x, z in ((54, 47), (55, 47), (54, 48)):
    d.set(x, 16, z, "black_concrete")
d.set(55, 16, 48, "note_block[instrument=harp,note=0,powered=false]")
d.loot(55, 16, 43, "books", "west")

def picture(cells, y, rows):
    """A framed picture, painted with blocks set into a white wall; rows from the top down."""
    for (x, z), column in zip(cells, zip(*rows)):
        for i, colour in enumerate(column):
            d.set(x, y - i, z, colour)


B, L, Y, W, R, K, P, G_ = "blue_concrete", "light_blue_concrete", "yellow_concrete", "white_concrete", "red_concrete", "black_concrete", "pink_terracotta", "green_concrete"
picture([(20, z) for z in (43, 44)], 18, [(K, K), (P, P), (R, R)])   # The founder, stout, in red
picture([(44, z) for z in (43, 44)], 18, [(Y, Y), (P, P), (L, L)])   # And the first great singer
picture([(x, 49) for x in (22, 23, 24, 25)], 18, [(B, B, Y, B), (B, W, W, B), (L, K, K, L)])
picture([(x, 49) for x in (39, 40, 41, 42)], 18, [(L, W, L, L), (G_, G_, R, G_), (G_, Y, Y, G_)])
for x, z, thing in ((12, 45, "brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]"), (15, 45, "bell[attachment=floor,facing=south]"), (18, 45, "decorated_pot"), (12, 48, "heavy_core"), (15, 48, "potted_wither_rose")):
    d.set(x, 16, z, CREAM)                                         # Glass cases: a flask, a bell, a vase, a weight, a black rose
    d.set(x, 17, z, thing)
    d.set(x, 18, z, "glass")
for z in (52, 53, 54, 55):                                         # A piece of the first curtain
    for y in (16, 17, 18):
        d.set(14, y, z, "red_wool" if (z + y) % 4 else GOLD)
d.box(14, 19, 51, 14, 19, 56, log("wood_beam", "z"))

# ------------------------------------------------------------------------------------------------ Stairs

def shafts(X, side):
    """The two staircases of each half: one in the turret for the public, one in the wing for the company."""
    a = min(X(13), X(17))
    d.box(min(X(13), X(23)), 1, 35, max(X(13), X(23)), 24, 41, lambda x, y, z: d.get(x, y, z) if ring(x, z) <= 17 else None)
    for x in range(13, 24):
        for z in range(35, 42):
            if ring(X(x), z) > 17:
                d.clear(X(x), 1, z, X(x), 24, z)
                for level in (5, 10, 15, 20):
                    d.set(X(x), level, z, "polished_andesite")
                d.set(X(x), 0, z, "polished_andesite" if (x + z) % 2 else "smooth_quartz")
                d.set(X(x), 25, z, "flat_roof")
    stair(a, 35, (0, 5, 10, 15, 20, 25), "south")
    for level in (0, 5, 10, 15, 20):
        for z in range(35, 41):                                    # From the lobby into the corridor behind the boxes
            for x in range(19, 23):
                if ring(X(x), z) == 17 and 36 <= z <= 37:
                    d.clear(X(x), level + 1, z, X(x), level + 3, z)
                    d.set(X(x), level, z, GOLD if level else "smooth_quartz")
        if level < 20:                                             # And south, into the rooms at the front
            for x in (14, 15):
                d.clear(X(x), level + 1, 42, X(x), level + 2, 42)
        d.set(X(19), level + 4, 40, LAMP)
    d.clear(X(14), 21, 42, X(15), 22, 42)
    for x in (14, 15):
        d.set(X(x), 20, 42, "trim")
        d.set(X(x), 21, 43, None)
    d.clear(X(18), 26, 40, X(18), 27, 40)                          # Out on the terrace round the dome
    d.set(X(18), 25, 40, "trim")
    for x in range(18, 24):
        for z in range(34, 42):
            if ring(X(x), z) == 17 and 36 <= z <= 38:
                d.set(X(x), 26, z, None)
    for x in range(18, 25):
        for z in (34, 42):
            if ring(X(x), z) > 17:
                d.set(X(x), 26, z, "trim_wall")
    a = min(X(5), X(9))
    for level in (5, 10, 15, 20):
        d.clear(a, level, 3, a + 4, level, 9)
    stair(a, 3, (0, 5, 10, 15, 20), "south", "wood")
    b, c = sorted((X(4), X(10)))
    d.box(b, 21, 2, c, 25, 10, lambda x, y, z: "wall" if x in (b, c) or z in (2, 10) else None)
    d.clear(b + 1, 21, 3, c - 1, 25, 9)
    for x in (b, c):
        for z in (2, 10):
            d.box(x, 21, z, x, 25, z, "accent")
    arched("north", 2, X(7), 22, 23)
    arched(way(side, "west"), X(4), 6, 22, 23)
    d.hip_roof(b - 1, 1, c + 1, 11, 26)
    d.clear(X(10), 21, 8, X(10), 22, 8)
    d.clear(X(17), 21, 8, X(17), 22, 8)                            # Over the roof into the fly tower
    d.set(X(17), 20, 8, "trim")
    for level in (0, 5, 10, 15):                                   # A wall round the stair
        for z in range(3, 10):
            for y in range(level + 1, level + 5):
                d.set(X(10), y, z, CREAM if side > 0 else "wood")
        d.clear(X(10), level + 1, 8, X(10), level + 2, 8)


both(shafts)

# ------------------------------------------------------------------------------------------------ West wing: things are made here

d.box(10, 10, 10, 16, 10, 17, None)                                # The paint shop is two storeys high
d.clear(11, 10, 3, 16, 10, 17)
d.clear(5, 10, 11, 10, 10, 17)
for z in (12, 13, 14):                                             # A cart could drive in
    d.clear(4, 1, z, 4, 4, z)
    d.set(4, 5, z, "trim")
    d.set(3, 0, z, "cobbles")
for z, hinge in ((12, "left"), (14, "right")):
    d.door(4, 1, z, "east", hinge=hinge, open=True)
d.box(5, 0, 11, 16, 0, 17, "cobbles")
d.box(11, 0, 3, 16, 0, 10, "floor")
mixed(16, 1, 3, 16, 3, 7, ["spruce_log[axis=z]", "oak_log[axis=z]", "birch_log[axis=z]", "stripped_spruce_log[axis=z]"])
d.set(12, 1, 5, "stonecutter[facing=south]")
d.set(13, 1, 5, "crafting_table")
d.set(12, 1, 8, "spruce_slab[type=top]")
d.set(13, 1, 8, "spruce_slab[type=top]")
d.set(13, 2, 8, "white_concrete")
d.loot(14, 1, 3, "tools", "south")
for x, y in ((8, 1), (9, 1), (10, 1), (7, 2), (11, 2), (7, 3), (11, 3), (8, 4), (9, 4), (10, 4)):    # A second moon, half made: only its frame
    d.set(x, y, 17, "stripped_birch_log[axis=x]")
d.set(9, 2, 17, "birch_fence")
d.set(9, 3, 17, "birch_fence")
d.set(13, 1, 16, "barrel[facing=up]")
d.set(14, 1, 16, "barrel[facing=up]")
d.set(14, 2, 16, "barrel[facing=north]")
# The paint shop: the last scene of the opera, spread on the floor, two thirds done
for x in range(11, 17):
    for z in range(3, 18):
        d.set(x, 5, z, "floor")
for x in range(5, 11):
    for z in range(11, 18):
        d.set(x, 5, z, "floor")
for z in range(4, 17):
    for x in range(11, 16):
        a = z - 10
        b = 15 - x
        sun = math.hypot(a, b) < 2.5
        colour = "yellow" if sun else "orange" if math.hypot(a, b) < 4 else "pink" if b > 2 else "light_blue" if (a + b) % 3 else "blue"
        if z < 13:
            d.set(x, 6, z, colour + "_carpet")
        elif z < 16 and x != 11:
            d.set(x, 6, z, "white_carpet")
for x, z, colour in ((10, 12, "yellow"), (10, 14, "orange"), (9, 13, "blue"), (6, 16, "red"), (7, 16, "light_blue"), (8, 16, "white")):
    d.set(x, 6, z, "cauldron" if z != 16 else colour + "_concrete_powder")
for x, block in ((5, "loom[facing=north]"), (6, "barrel[facing=up]")):
    d.set(x, 6, 12, block)
d.loot(5, 6, 17, "warehouse", "north")
for x in (6, 8):                                                   # Rolled cloths, stood in the corner
    d.box(x, 7, 17, x, 11, 17, "white_wool" if x == 6 else "blue_wool")
    d.set(x, 6, 17, "brown_wool")
for z in (11, 12, 13):                                             # The tall slot through which scenery goes to the stage
    d.clear(17, 6, z, 17, 13, z)
    d.set(17, 5, z, "trim")
d.box(17, 14, 10, 17, 14, 14, log("wood_beam", "z"))
# The mask makers
d.box(5, 15, 11, 16, 15, 17, "white_wool")
d.box(11, 15, 3, 16, 15, 10, "light_gray_wool")
lining(11, 3, 16, 17, 16, 4, "light_blue_terracotta", "white_concrete")
counter(12, 13, 15, 13, 16, "south", "spruce")
for x, head in ((12, "skeleton_skull"), (13, "piglin_head"), (14, "zombie_head"), (15, "creeper_head")):
    d.set(x, 17, 13, f"{head}[rotation={(x * 3) % 16},powered=false]")
for z, block in ((4, "carved_pumpkin[facing=west]"), (5, "white_wool"), (6, "carved_pumpkin[facing=west]"), (7, "yellow_wool"), (8, "carved_pumpkin[facing=west]")):
    d.set(16, 17, z, block)
    d.set(16, 16, z, "spruce_slab[type=top]")
seat(13, 16, 14, "north", "spruce")
seat(8, 16, 15, "east", "spruce")
d.set(9, 16, 15, "loom[facing=west]")
d.box(5, 16, 17, 8, 17, 17, lambda x, y, z: ("brown_wool", "yellow_wool", "white_wool", "black_wool")[(x + y) % 4])
d.loot(5, 16, 12, "home", "east")
d.set(12, 16, 3, "cauldron")
d.set(13, 16, 3, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ East wing: people get ready here

d.box(48, 0, 3, 59, 0, 17, "polished_andesite")
for z in (12, 13):                                                 # The stage door, under a little roof
    d.clear(60, 1, z, 60, 2, z)
    d.door(60, 1, z, "west", hinge="left" if z == 13 else "right", open=z == 12)
d.box(60, 3, 12, 60, 3, 13, "trim")
for z in (11, 12, 13, 14):
    d.set(61, 4, z, stairs("roof", "west"))
d.box(57, 1, 15, 57, 1, 17, "spruce_planks")                       # The porter, his keys, his kettle
d.box(57, 2, 15, 57, 3, 17, "glass_pane")
seat(58, 1, 16, "north", "spruce")
for z in (15, 17):
    d.set(59, 2, z, "tripwire_hook[attached=false,facing=west]")
d.set(59, 1, 17, "furnace[facing=west,lit=false]")
d.set(58, 1, 15, None)
for x, z in ((50, 13), (53, 13), (50, 16)):                        # Where the orchestra drank its coffee
    table(x, 1, z, "white_carpet")
    seat(x + 1, 1, z, "west", "spruce")
    seat(x - 1, 1, z, "east", "spruce")
for x, z in ((48, 4), (48, 5), (48, 7), (50, 3), (52, 3)):         # Cases of all sizes
    d.set(x, 1, z, ("black_wool", "brown_shulker_box[facing=up]", "black_shulker_box[facing=up]")[(x + z) % 3])
d.set(48, 2, 4, "black_wool")
d.set(51, 1, 3, "barrel[facing=up]")
d.loot(53, 1, 3, "home", "south")
# First floor: the great singer has half of it
d.box(48, 5, 10, 59, 5, 17, "pink_wool")
d.box(48, 5, 3, 53, 5, 9, "floor")
d.box(48, 6, 10, 59, 9, 10, "white_concrete")
d.box(54, 6, 3, 54, 9, 9, CREAM)
d.clear(54, 6, 8, 54, 7, 8)
d.clear(51, 6, 10, 51, 7, 10)
d.door(51, 6, 10, "south", "cherry", open=True)
d.box(53, 6, 10, 53, 9, 17, None)
lining(48, 11, 59, 17, 6, 4, "pink_terracotta", "white_concrete")
d.set(51, 5, 10, "pink_wool")
counter(55, 11, 58, 11, 6, "south", "cherry")                      # Her dressing table, lamps all round the mirror
for x in range(54, 60):
    for y in (7, 8, 9):
        d.set(x, y, 10, "light_blue_stained_glass" if 55 <= x <= 58 and y < 9 else LAMP if (x + y) % 2 else GOLD)
seat(56, 6, 12, "north", "pink_wool")
d.set(55, 7, 11, "pink_candle[candles=3,lit=false]")
d.set(58, 7, 11, "potted_allium")
for x, z, flower in ((53, 17, "potted_red_tulip"), (54, 17, "potted_white_tulip"), (55, 16, "potted_poppy"), (56, 17, "potted_pink_tulip"), (57, 17, "potted_oxeye_daisy")):
    d.set(x, 6, z, flower)                                         # Flowers from an admirer
seat(49, 6, 16, "north", "pink_wool")
seat(50, 6, 16, "north", "pink_wool")
d.box(48, 6, 12, 48, 7, 14, lambda x, y, z: ("red_wool", "white_wool", "light_blue_wool")[z % 3])
d.loot(59, 6, 14, "treasure", "west")
d.set(59, 6, 17, "white_candle[candles=1,lit=false]")
counter(48, 3, 53, 3, 6, "south", "spruce")                        # The chorus shares the rest
for x in range(48, 54):
    d.set(x, 7, 2, "light_blue_stained_glass") if d.get(x, 7, 2) in ("wall", "accent") else None
    seat(x, 6, 4, "north", "spruce") if x % 2 == 0 else None
d.set(49, 7, 3, "white_candle[candles=2,lit=false]")
d.set(52, 7, 3, "red_candle[candles=1,lit=false]")
for z in (7, 8, 9):                                                # Straight on to the stage
    if z < 9:
        d.clear(47, 6, z, 47, 8, z)
        d.set(47, 5, z, "trim")
# Second floor: the dancers
d.box(48, 10, 3, 59, 10, 17, lambda x, y, z: "floor" if x < 55 or z > 9 else None)
for z in range(11, 18):                                            # A mirror along the wall, a rail before it
    d.box(48, 11, z, 48, 14, z, "white_concrete")
    d.box(48, 11, z, 48, 13, z, "light_blue_stained_glass" if z % 3 else "white_stained_glass")
    d.set(49, 11, z, "birch_fence") if z not in (11,) else None
lining(48, 11, 59, 17, 11, 4, "white_concrete", "white_concrete")
for x, z in ((58, 17), (57, 17), (58, 16)):
    d.set(x, 11, z, "black_concrete")
seat(56, 11, 17, "east", "spruce")
d.set(52, 11, 17, "pink_wool")
d.set(53, 11, 17, "white_carpet")
d.set(51, 11, 6, "pink_carpet")
d.box(48, 11, 3, 53, 11, 3, stairs("birch", "north"))
d.loot(59, 11, 11, "home", "west")
# Third floor: the wardrobe of forty operas
d.box(48, 15, 3, 59, 15, 17, lambda x, y, z: "floor" if x < 55 or z > 9 else None)
DRESS = ["red_wool", "blue_wool", "white_wool", "purple_wool", "green_wool", "yellow_wool", "black_wool", "pink_wool", "light_blue_wool", "orange_wool", "cyan_wool", "magenta_wool"]
for z in (12, 14, 16):
    for x in range(49, 58):
        if x == 53:
            continue
        d.set(x, 16, z, DRESS[(x * 5 + z * 7) % 12])
        d.set(x, 17, z, DRESS[(x * 5 + z * 7) % 12] if (x + z) % 3 else "spruce_slab[type=top]")
        d.set(x, 18, z, "spruce_slab[type=top]" if (x + z) % 3 else None)
for x in range(48, 54):
    d.set(x, 16, 3, DRESS[x % 12])
    d.set(x, 17, 3, "spruce_slab[type=bottom]")
d.box(48, 16, 5, 48, 18, 7, "barrel[facing=east]")
d.set(51, 16, 6, "loom[facing=south]")
seat(51, 16, 7, "north", "spruce")
d.loot(59, 16, 17, "home", "west")
d.set(59, 16, 11, "white_wool")
d.set(59, 17, 11, "carved_pumpkin[facing=west]")

# ------------------------------------------------------------------------------------------------ Below: machines, and the lake

d.clear(18, 1, 3, 46, 4, 16)
for x in range(21, 45, 6):                                         # Posts that carry the stage
    for z in (5, 10, 15):
        d.box(x, 1, z, x, 4, z, log("wood_beam"))
for x in (17, 47):                                                 # In from both wings
    d.clear(x, 1, 8, x, 3, 9)
    d.set(x, 0, 8, "cobbles")
    d.set(x, 0, 9, "cobbles")
for x1 in (28, 35):                                                # Two doors to the pit
    d.clear(x1, 1, 17, x1 + 1, 2, 17)
    d.box(x1, 0, 17, x1 + 1, 0, 17, "dark_oak_planks")
for x in range(24, 41):                                            # The great drum that turned the waves
    if x % 6 != 3:
        d.set(x, 2, 12, log("spruce_log" if x % 4 else "stripped_oak_log", "x"))
for x in (23, 41):
    d.box(x, 1, 12, x, 3, 12, "wood")
for x in (26, 32, 38):
    d.set(x, 3, 12, "wood_fence")
    d.set(x, 1, 12, "wood_fence")
for y in range(1, 6):                                              # A trap: ladder and hatch
    d.set(32, y, 6, "wood" if y < 5 else "floor")
    d.set(32, y, 5, "ladder[facing=north]")
d.set(32, 5, 5, "wood_trapdoor[facing=north,half=top,open=false]")
d.set(32, 4, 5, "ladder[facing=north]")
# The sea serpent of another opera, asleep in the dark
for i, (x, h) in enumerate(((36, 2), (37, 3), (38, 3), (39, 2), (40, 1), (42, 2), (43, 3), (44, 2))):
    d.set(x, h, 5, "green_wool" if i % 2 else "lime_wool")
    if h > 1 and i in (0, 3, 5, 7):
        d.set(x, h - 1, 5, "green_wool")
d.box(35, 1, 5, 35, 2, 5, "green_wool")
d.set(34, 2, 5, stairs("green_wool", "east", top=True))
d.set(35, 3, 5, stairs("green_wool", "east"))
d.set(35, 2, 4, "yellow_wool")
d.set(33, 1, 3, None)
mixed(20, 1, 3, 26, 2, 3, ["barrel[facing=south]", "spruce_planks", "barrel[facing=up]", "brown_wool"])
d.loot(27, 1, 3, "warehouse", "south")
for z in (6, 7, 11, 13):
    d.set(19, 1, z, ("hay_block[axis=y]", "white_wool", "barrel[facing=up]", "brown_wool")[z % 4])

PIT_WALL = 22
for x in range(18, 47):
    for z in range(18, 39):
        r = ring(x, z)
        if r > 13 or z <= PIT_WALL and 21 <= x <= 43:
            continue
        ceiling = 5 if r > 10 else 5 if z >= 31 else 4 if z >= 27 else 3
        d.clear(x, 1, z, x, min(ceiling, 5) - 1 if r > 10 else 2, z)
        lake = r <= 11 and z >= 24
        if lake:
            d.dig(x, -3, z, x, 0, z)
            d.set(x, -4, z, "prismarine" if (x * 3 + z * 7) % 5 else "dark_prismarine")
            d.box(x, -3, z, x, -2, z, "water")
        else:
            d.set(x, 0, z, "polished_deepslate" if (x + z) % 3 else "cobbled_deepslate")
            if r <= 12 or z >= 23:
                d.box(x, -4, z, x, -1, z, "cobbled_deepslate")
for x in (26, 38):                                                 # Pillars that stand in the water
    for z in (27, 33):
        d.box(x, -4, z, x, 2, z, "polished_deepslate")
        for dx, side in ((-1, "east"), (1, "west")):
            d.set(x + dx, 2, z, stairs("polished_deepslate", side, top=True))
# Where the ghost lives: an island with an organ, a bed like a boat, candles, and a mask on a stand
for x in range(28, 37):
    for z in range(30, 36):
        if ring(x, z) <= 11 and ((x - 32) / 4.6) ** 2 + ((z - 33) / 3.2) ** 2 <= 1:
            d.box(x, -4, z, x, -1, z, "polished_deepslate")
            d.set(x, -1, z, "red_wool" if abs(x - 32) <= 2 and 32 <= z <= 34 else "polished_deepslate")
            d.set(x, 0, z, "air")
for i, x in enumerate(range(29, 36)):                              # The organ: pipes high in the middle
    top = 2 - abs(i - 3) // 2 + (0 if abs(i - 3) else 0)
    d.box(x, 0, 35, x, top, 35, GOLD if i % 2 else "quartz_pillar[axis=y]")
    d.set(x, -1, 35, "polished_deepslate")
    d.box(x, -4, 35, x, -2, 35, "polished_deepslate")
for x in (31, 32, 33):
    d.set(x, 0, 34, stairs("dark_oak", "north", top=True))
seat(32, 0, 33, "south", "red_wool")
d.set(31, 1, 34, "white_candle[candles=4,lit=false]")
d.set(33, 1, 34, "red_candle[candles=3,lit=false]")
d.set(29, 0, 33, "black_bed[facing=south,part=foot]")
d.set(29, 0, 34, "black_bed[facing=south,part=head]")
d.set(35, 0, 33, "polished_blackstone")
d.set(35, 1, 33, "skeleton_skull[rotation=4,powered=false]")
d.loot(35, 0, 34, "treasure", "west")
d.set(30, 0, 32, "lectern[facing=north,has_book=true,powered=false]")
for x, z in ((33, 31), (31, 31), (29, 32), (35, 32)):
    if d.get(x, -1, z) and d.get(x, -1, z) != "air" and d.get(x, 0, z) == "air":
        d.set(x, 0, z, "white_candle[candles=" + str(1 + (x + z) % 4) + ",lit=false]")
for z in range(24, 30):                                            # Stepping stones from the north; a boat lies beside them
    if z != 25:
        d.set(32, -2, z, "polished_deepslate_slab[type=top]")
    else:
        d.set(32, -2, z, "polished_deepslate_slab[type=top]")
    d.set(32, -1, z, "air")
d.set(32, -1, 24, stairs("polished_deepslate", "north"))
d.set(32, 0, 24, "air")
d.set(32, -2, 30, "polished_deepslate")
d.set(32, -1, 30, stairs("polished_deepslate", "south"))
for z, block in ((26, stairs("dark_oak", "north")), (27, slab("dark_oak")), (28, slab("dark_oak")), (29, stairs("dark_oak", "south"))):
    d.set(29, -1, z, block)
d.set(30, -1, 27, "wood_fence")
d.set(24, 1, PIT_WALL, None)                                       # A low door at the back of the pit
d.set(24, 2, PIT_WALL, None)
d.door(24, 1, PIT_WALL, "south", "dark_oak", open=False)
d.set(24, 0, PIT_WALL, "dark_oak_planks")

# Box five: one chair, one rose, and a panel that opens
d.clear(18, 11, 19, 20, 13, 20)
d.box(18, 10, 19, 20, 10, 20, "black_wool")
seat(20, 11, 20, "east", "black_wool")
d.set(18, 11, 20, "potted_poppy")
for y in range(1, 13):
    d.set(19, y, 18, "ladder[facing=south]")
    if y < 11 and y > 2:
        d.set(19, y, 19, "polished_cinnabar" if y > 5 or y == 5 else CREAM)
        d.set(18, y, 18, CREAM)
        d.set(20, y, 18, CREAM)
d.box(18, 13, 18, 20, 14, 18, "polished_cinnabar")
d.box(18, 11, 18, 18, 12, 18, "polished_cinnabar")
d.box(20, 11, 18, 20, 12, 18, "polished_cinnabar")
d.set(19, 10, 19, "black_wool")
for y in (11, 12):
    d.set(19, y, 19, "crimson_trapdoor[facing=south,half=bottom,open=true]")

# ---- The corridors behind the boxes
for level in (5, 10, 15, 20):
    for turn in range(-75, 76, 30):
        a = math.radians(turn)
        x, z = round(CX + 15.4 * math.sin(a)), round(CZ + 15.4 * math.cos(a))
        if ring(x, z) in (15, 16):
            d.set(x, level + 4, z, LAMP)
    for x, z in ((16, 20), (48, 20)):
        d.set(x, level + 4, z, LAMP)
for x, z in SOUTH:                                                 # The lower corridor: vaults of the company's lumber
    if ring(x, z) in (15, 16):
        d.set(x, 0, z, "smooth_stone" if (x + z) % 2 else "polished_andesite")
for x, z, block in ((16, 28, "barrel[facing=up]"), (17, 31, "spruce_planks"), (47, 31, "barrel[facing=up]"), (48, 27, "brown_wool"), (48, 28, "barrel[facing=up]")):
    if ring(x, z) == 16:
        d.set(x, 1, z, block)
for level in (0, 5, 10, 15):                                       # The iron door between the public and the company, never locked
    for x in (15, 16, 17, 47, 48, 49):
        if d.get(x, level + 3, 18) is None:
            d.set(x, level + 3, 18, CREAM)
            d.set(x, level + 4, 18, CREAM)
        for y in (1, 2):
            if ring(x, 18) == 17 or ring(x, 18) == 15:
                d.set(x, level + y, 18, CREAM if ring(x, 18) == 15 else "wall")
for level in (20,):
    for x in (15, 16, 17, 47, 48, 49):
        d.box(x, level + 1, 18, x, level + 4, 18, "wall")

# ---- Up to the loft over the painted sky
for y in range(26, 34):
    d.set(CX, y, 38, "ladder[facing=south]")
    d.set(CX, y, 37, "wall")
d.set(CX, 33, 37, "trim")
for z in (36, 37):
    d.clear(CX, 33, z, CX, 35, z) if z == 36 else d.clear(CX, 34, z, CX, 35, z)
d.set(CX, 34, 38, None)
for x in (CX - 1, CX + 1):
    d.box(x, 33, 37, x, 36, 37, "trim")
    d.set(x, 33, 38, "trim")
d.set(CX, 36, 37, "trim")
d.set(CX, 37, 37, stairs("roof", "north"))
d.set(CX, 36, 36, "roof")
for z in range(35, 37):
    d.set(CX, 32, z, "floor")
    d.clear(CX, 33, z, CX, 35, z)
d.loot(CX + 1, 33, 29, "treasure", "south")
d.set(CX - 1, 33, 30, "brown_carpet")
d.set(CX + 1, 33, 31, "wood_fence")
d.set(CX + 1, 34, 31, "white_candle[candles=2,lit=false]")

# ------------------------------------------------------------------------------------------------ West: the winter garden

for x in range(3, 15):
    for z in range(20, 33):
        if ring(x, z) <= 18:
            continue
        cut = (x - 3) + min(z - 20, 32 - z) < 2
        if cut:
            continue
        edge = x == 3 or z in (20, 32) or (x - 3) + min(z - 20, 32 - z) == 2
        rise = min(x - 3, z - 20, 32 - z, 3)
        d.set(x, 0, z, "foundation" if edge else "moss_block" if x > 4 and (z in (21, 31) or x in (11, 12) and z != 26) else "white_terracotta" if (x + z) % 2 else "green_terracotta")
        if edge:
            post = (z % 3 == 2 and x == 3) or x % 3 == 0 and z in (20, 32) or (x - 3) + min(z - 20, 32 - z) == 2 and x != 3 and z not in (20, 32)
            d.box(x, 1, z, x, 5, z, "trim" if post else "glass_pane")
            d.set(x, 1, z, "trim")
            d.set(x, 6, z, "trim")
            d.set(x, 7, z, slab("trim"))
        else:
            d.set(x, 6 + rise, z, log("wood_beam", "x") if z % 4 == 2 and rise < 3 else "glass")
for z in (25, 26, 27):                                             # The way in from the garden side, and from the corridor
    d.clear(3, 1, z, 3, 3, z)
    d.set(3, 4, z, "trim")
d.clear(14, 1, 26, 15, 2, 26)
d.set(14, 0, 26, "trim")
d.set(15, 0, 26, "trim")
d.door(15, 1, 26, "east", "dark_oak", open=True)
for x, z, h in ((11, 22, 5), (12, 29, 6), (6, 21, 4)):             # Palms
    d.box(x, 1, z, x, h, z, "jungle_log[axis=y]")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if d.get(x + dx, h, z + dz) is None:
            d.set(x + dx, h, z + dz, "jungle_leaves[persistent=true]")
for x in range(5, 13):
    for z in (21, 31):
        if d.get(x, 0, z) == "moss_block" and d.get(x, 1, z) is None:
            d.set(x, 1, z, ("azalea", "fern", "flowering_azalea", "large_fern[half=lower]", "moss_carpet")[(x + z) % 5])
            if (x + z) % 5 == 3:
                d.set(x, 2, z, "large_fern[half=upper]")
for x in range(7, 10):                                             # A small fountain
    for z in range(25, 28):
        middle = x == 8 and z == 26
        d.set(x, 1, z, "trim" if middle else slab("trim"))
d.set(8, 1, 26, "polished_diorite")
d.set(8, 2, 26, "water_cauldron[level=3]")
for x, z in ((6, 23), (6, 29), (9, 23)):
    table(x, 1, z, "white_carpet")
    seat(x - 1, 1, z, "east", "birch")
    seat(x + 1, 1, z, "west", "birch")
d.loot(12, 1, 24, "home", "west")

# ------------------------------------------------------------------------------------------------ East: the carriage porch

for x in range(50, 62):
    for z in range(20, 33):
        if ring(x, z) > 18:
            d.set(x, 0, z, "cobbles" if 53 <= x <= 60 else "paving_2")
for z in range(18, 42):
    for x in range(53, 61):
        if d.get(x, 0, z) == "paving":
            d.set(x, 0, z, "cobbles")
for z in (21, 26, 31):
    for x in (52, 61):
        d.box(x, 1, z, x, 5, z, "accent")
        d.set(x, 1, z, "foundation")
        d.set(x, 5, z, "trim")
for x in range(50, 63):
    for z in range(20, 33):
        if ring(x, z) > 18:
            edge = x == 62 or z in (20, 32)
            d.set(x, 6, z, stairs("trim", "west" if x == 62 else "south" if z == 20 else "north", top=True) if edge else "wood" if (x + z) % 9 else LAMP)
            if x == 61 or z in (21, 31):
                d.set(x, 6, z, "trim") if not edge else None
                if not edge:
                    d.set(x, 7, z, "trim_wall" if (x + z) % 4 else "trim")
            elif not edge:
                d.set(x, 7, z, slab("trim"))
for z in (26,):                                                    # The door of the patrons
    d.clear(49, 1, z, 50, 3, z)
    d.set(49, 0, z, "trim")
    d.set(50, 0, z, "trim")
    d.door(49, 1, z, "west", "dark_oak", open=True)
    d.set(49, 3, z, "trim")
    d.box(51, 1, z, 52, 1, z, None)
    for x in (50, 51):
        d.set(x, 1, z, "red_carpet")
# A coach that is still waiting
def coach(x, z):
    """Four wide from west to east with its wheels, nine long; the pole points south."""
    for b in (1, 5):
        for a in (0, 3):
            d.set(x + a, 1, z + b, "stripped_dark_oak_log[axis=x]")
    for a in (1, 2):
        d.box(x + a, 1, z, x + a, 1, z + 6, "dark_oak_slab[type=top]")
        for b in range(1, 5):
            d.box(x + a, 2, z + b, x + a, 3, z + b, "black_concrete" if b in (1, 4) else None)
            d.set(x + a, 4, z + b, "black_concrete" if 1 < b < 4 else slab("black_concrete"))
        d.set(x + a, 2, z + 5, stairs("black_wool", "north"))
        d.set(x + a, 2, z + 2, stairs("red_wool", "north"))
    for a in (0, 3):
        for b in (2, 3):
            d.set(x + a, 2, z + b, "polished_blackstone" if b == 2 else None)
            d.set(x + a, 3, z + b, "glass_pane" if b == 2 else None)
        d.set(x + a, 3, z + 5, "yellow_stained_glass")
        d.set(x + a, 2, z + 5, "dark_oak_fence")
    for b in range(7, 10):
        d.set(x + 1, 1, z + b, "dark_oak_fence")
    d.set(x + 1, 2, z + 3, "red_wool")


coach(55, 22)
d.set(57, 1, 31, "hay_block[axis=x]")

# ------------------------------------------------------------------------------------------------ The square in front, and the streets at the sides

for x in (5, 59):                                                  # Pillars for posters
    for z in (61,):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if abs(a) + abs(b) < 2:
                    d.set(x + a, 1, z + b, "trim")
                    d.box(x + a, 2, z + b, x + a, 4, z + b, ("blue_wool", "yellow_wool", "red_wool", "white_wool", "black_wool")[(a * 2 + b + x) % 5])
                    d.set(x + a, 5, z + b, "trim")
                d.set(x + a, 6, z + b, slab("roof")) if abs(a) + abs(b) < 2 else None
        d.set(x, 6, z, "roof")
        d.set(x, 7, z, "trim_wall")
for x in (13, 24, 40, 51):                                         # Lamps in threes
    d.set(x, 0, 61, "foundation")
    d.set(x, 1, 61, "trim")
    d.box(x, 2, 61, x, 5, 61, "trim_wall")
    d.set(x, 6, 61, LAMP)
    for a in (-1, 1):
        d.set(x + a, 4, 61, "trim_wall")
        d.set(x + a, 5, 61, LAMP)
        d.set(x + a, 6, 61, slab("trim"))
    d.set(x, 7, 61, slab("trim"))
for x in (17, 19, 45, 47):                                         # Trees in tubs
    d.set(x, 1, 61, "wood_leaves[persistent=true]") if x in (17, 47) else None
for x, z in ((1, 5), (1, 16), (1, 40), (1, 52), (62, 5), (62, 16), (62, 46)):
    d.set(x, 0, z, "grass")
    d.tree(x, 1, z, 5, 1.9)
for z in (9, 45, 48):
    d.set(1, 1, z, stairs("wood", "east"))
    d.set(62, 1, z, stairs("wood", "west"))
for x, z, block in ((3, 10, "barrel[facing=up]"), (3, 11, "spruce_planks"), (61, 8, "barrel[facing=up]"), (3, 15, "white_wool"), (2, 15, "spruce_planks")):
    if d.get(x, 1, z) is None:
        d.set(x, 1, z, block)
d.save()
