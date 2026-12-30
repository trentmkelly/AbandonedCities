"""A university: old and new buildings that have grown up round a great court.

  South     the gatehouse, between the museum of natural history and the students' union with the studios on top
  Middle    the great court; the great hall and the bell tower; an open-air theatre
  West      science: laboratories, a lecture theatre in a drum, an observatory on the corner
  East      the engineers' hangar with a rocket that never flew
  North     the palm house and its garden, two storeys of student rooms round a small court, the running track
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("campus", "University campus")
rnd = d.random

LAMP, GLASS, BARS = "redstone_lamp", "glass_pane", "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
WHITE, GREY, DARK, BLACK, QUARTZ = "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete", "smooth_quartz"
BONE = "bone_block[axis=y]"


# ================================================================================================ Tools

def pen(side, plane):
    """put(along, layer, out, block): out 0 is the wall itself, 1 stands before it, -1 lies behind."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def window(side, plane, first, last, y1, y2, arch=True, sill=True, hood=False, glass=GLASS, bars=()):
    """A window; `bars` are layers of carved stone that cross it."""
    put, (low, high) = pen(side, plane), ends(side)
    for a in range(first, last + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "trim" if y in bars else glass)
        if sill:
            put(a, y1 - 1, 1, slab("trim", True))
        if hood:
            put(a, y2 + 1, 1, slab("trim"))
    if arch and last > first:
        put(first, y2, 0, stairs("trim", low, True))
        put(last, y2, 0, stairs("trim", high, True))


def pier(side, plane, a, y1, y2, block="accent", deep=1):
    """A pier or buttress; with deep=2 it is stepped, thicker below."""
    put = pen(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, block)
    put(a, y1, 1, "foundation")
    put(a, y2 + 1, 1, stairs("trim", opposite(side)))
    if deep == 2:
        half = y1 + (y2 - y1) * 3 // 5
        for y in range(y1, half + 1):
            put(a, y, 2, block)
        put(a, y1, 2, "foundation")
        put(a, half + 1, 2, stairs("trim", opposite(side)))


def course(side, plane, a1, a2, y, block=None, out=1):
    """A string course; it goes round whatever already stands there."""
    dx, dz = SIDES[side]
    for a in range(a1, a2 + 1):
        at = (plane + dx * out, y, a) if dx else (a, y, plane + dz * out)
        if d.get(*at) is None:
            d.set(*at, block or slab("trim"))


def cornice(side, plane, a1, a2, y):
    course(side, plane, a1, a2, y, stairs("trim", opposite(side), True))


def mass(x1, z1, x2, z2, top, floors, roof="flat_roof", wall="wall"):
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.walls(x1, 1, z1, x2, top, z2, wall)
    d.walls(x1, 1, z1, x2, 1, z2, "foundation")
    for level in floors:
        d.box(x1 + 1, level, z1 + 1, x2 - 1, level, z2 - 1, "floor")
    if roof:
        d.box(x1 + 1, top, z1 + 1, x2 - 1, top, z2 - 1, roof)


def battlement(x1, z1, x2, z2, y, every=2):
    """A parapet with teeth on top of four walls."""
    def tooth(x, _, z):
        return "trim" if (x + z) // every % 2 else slab("trim")
    d.walls(x1, y, z1, x2, y, z2, "accent")
    d.walls(x1, y + 1, z1, x2, y + 1, z2, tooth)


def parapet(x1, z1, x2, z2, y, skip=lambda x, z: False):
    for up, block in ((1, "wall"), (2, slab("trim"))):
        d.walls(x1, y + up, z1, x2, y + up, z2, lambda x, h, z: None if skip(x, z) else block)


def disc(cx, cz, radius, y, block, inner=-1):
    for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
        for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
            if inner < math.hypot(x - cx, z - cz) <= radius:
                d.set(x, y, z, block)


# ---- Rooms

def lamp(x, z, floor, height=4):
    d.set(x, floor + height, z, LAMP)


def hanging(x, z, top, drop=2, block=LAMP):
    d.box(x, top - drop, z, x, top - 1, z, "iron_chain[axis=y]")
    d.set(x, top - drop - 1, z, block)


def crown(x, z, top, drop=2, block="copper_block"):
    hanging(x, z, top, drop, block)
    for dx, dz in SIDES.values():
        d.set(x + dx, top - drop - 1, z + dz, LAMP)


def seat(x, y, z, facing, material="wood"):
    """The sitter looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def sofa(x1, z1, x2, z2, y, facing, material):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def desk(x1, z1, x2, z2, y, facing="south", material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, True))


def screen(x, y, z, facing):
    across = facing in ("north", "south")
    d.set(x, y, z, "black_stained_glass_pane[east=%s,north=%s,south=%s,west=%s]" % tuple(str(v).lower() for v in (across, not across, not across, across)))


def table(x, y, z, cloth=None):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, cloth or "wood_pressure_plate")


def candle(colour, n=1):
    return f"{colour}_candle[candles={n},lit=false]"


def mixed(*blocks):
    return lambda x, y, z: blocks[(x * 7 + y * 5 + z * 3 + x * z + y * z) % len(blocks)]


BOOKS = mixed("bookshelf", "bookshelf", "chiseled_bookshelf[facing=south]", "bookshelf", "bookshelf")
CRATES = mixed("barrel[facing=up]", "wood", "barrel[facing=south]", "wood", "barrel[facing=east]")


def inlay(x1, z1, x2, z2, floor, main, border=None, wide=1):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = min(x - x1, x2 - x, z - z1, z2 - z) < wide
            d.set(x, floor, z, border if border and edge else main)


def chequer(x1, z1, x2, z2, floor, one=WHITE, two=GREY):
    d.box(x1, floor, z1, x2, floor, z2, lambda x, y, z: one if (x + z) % 2 else two)


def line(x1, z1, x2, z2, floor, top, block, dado=None, high=1):
    """Dresses the outer walls of a room from inside, leaving windows and doors in deep reveals."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for side, on in (("west", x == x1), ("east", x == x2), ("north", z == z1), ("south", z == z2)):
                if on:
                    dx, dz = SIDES[side]
                    for y in range(floor + 1, top):
                        if d.get(x + dx, y, z + dz) in ("wall", "accent", "trim", "foundation"):
                            d.set(x, y, z, dado if dado and y <= floor + high else block)


def partition(x1, z1, x2, z2, floor, top, block, dado=None, high=1):
    d.box(x1, floor + 1, z1, x2, top - 1, z2, lambda x, y, z: dado if dado and y <= floor + high else block)


def way(x, z, floor, facing, wide=1, material="wood", open=False, high=2):
    """A door, or a pair, cut through whatever is there, with the lining on both sides of it."""
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    for i in range(wide):
        for step in (-1, 0, 1):
            px, pz = x + dx * i + step * dz, z + dz * i + step * dx
            d.clear(px, floor + 1, pz, px, floor + high, pz)
        left = (i == 0) == (facing in ("north", "east"))
        if material:
            d.door(x + dx * i, floor + 1, z + dz * i, facing, material, "left" if left or wide == 1 else "right", open)


def ceiling(x1, z1, x2, z2, level, block):
    """A ceiling under the floor on layer `level`, wherever there is a floor and nothing in the way."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, level, z) is not None and d.get(x, level - 1, z) is None and d.get(x, level - 2, z) in (None, LAMP):
                d.set(x, level - 1, z, block)


def cage_stair(x, z, main, levels, flip=False, material="trim", core="accent", shaft="copper_bars"):
    """A stair round an open shaft, inside 5 x 5 blocks from x, z. The landings all lie on the `main` side."""
    def cell(i, row):
        return x + (4 - i if flip else i), z + (4 - row if main == "south" else row)
    away, across = opposite(main), "west" if flip else "east"
    d.clear(x, levels[0] + 1, z, x + 4, levels[-1], z + 4)

    def step(i, row, y, facing):
        cx, cz = cell(i, row)
        d.set(cx, y, cz, stairs(material, facing) if facing else material)
        if facing and y > levels[0] + 1:
            d.set(cx, y - 1, cz, stairs(material, opposite(facing), True))
    for level in levels:
        for i in range(5):
            cx, cz = cell(i, 0)
            d.set(cx, level, cz, material)
    for low, high in zip(levels, levels[1:]):
        middle = max(0, high - low - 6)
        for row in (1, 2, 3):
            step(0, row, low + row, away)
        for i in range(5):
            step(i, 4, low + 3 + (1 if middle and i > 2 else 0), across if middle and i == 3 else None)
        first = low + 3 + middle
        flat = 3 - (high - first)
        for n, row in enumerate((3, 2, 1)):
            step(4, row, first if n < flat else first + n - flat + 1, None if n < flat else main)
    for y in range(levels[0] + 1, levels[-1] + 1):
        for i in (1, 2, 3):
            for row in (1, 2, 3):
                cx, cz = cell(i, row)
                if (i, row) != (2, 2):
                    d.set(cx, y, cz, core if i != 2 and row != 2 else shaft)


# ================================================================================================ The ground under everything

d.box(0, 0, 0, 119, 0, 119, "grass")


def path(x1, z1, x2, z2, edge=None):
    """Paving, with a border of the second kind when `edge` is given."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            rim = edge and (x in (x1, x2) if edge == "x" else z in (z1, z2) if edge == "z" else x in (x1, x2) or z in (z1, z2))
            d.set(x, 0, z, "paving_2" if rim else "paving")


path(0, 117, 119, 119)
path(0, 0, 0, 119)
path(119, 0, 119, 119)
path(0, 0, 119, 0)
path(57, 96, 62, 119, "x")
path(43, 61, 86, 63)                                                   # Round the great court
path(43, 96, 77, 98)
path(43, 34, 45, 98)
path(75, 61, 77, 98)
path(86, 0, 88, 119, "x")                                              # The lane on the east side
path(41, 0, 43, 46, "x")
path(43, 42, 88, 46)
path(1, 33, 43, 35)
path(1, 72, 43, 75)
path(77, 82, 119, 84)
path(30, 113, 56, 116)
path(63, 113, 88, 116)

# ================================================================================================ The great hall

HX1, HX2, HZ1, HZ2 = 53, 84, 47, 60
mass(HX1, HZ1, HX2, HZ2, 13, (0,), None)
for side, plane in (("south", HZ2), ("north", HZ1)):
    for a in (59, 65, 71, 77, 83):
        pier(side, plane, a, 1, 11, deep=2)
    for a in (61, 67, 73, 79):
        window(side, plane, a, a + 2, 4, 11, bars=(8,))
        put = pen(side, plane)
        for y in range(4, 11):
            put(a + 1, y, 0, GLASS)
    course(side, plane, HX1, HX2, 3)
    cornice(side, plane, HX1, HX2, 12)
RIDGE = d.gable_roof(HX1 - 1, HZ1 - 1, HX2 + 1, HZ2 + 1, 13, ridge="x", steep=True)
# East end: a great window in five lights over the dais
for i, top in ((0, 14), (1, 16), (2, 17), (3, 17), (4, 16), (5, 14)):
    z = 51 + i
    d.box(HX2, 5, z, HX2, top, z, lambda x, y, z: "trim" if y == 10 or z in (52, 55) and y < 14 else ("blue_stained_glass", "light_blue_stained_glass", "yellow_stained_glass", "red_stained_glass", "purple_stained_glass", "light_blue_stained_glass")[(z * 2 + y * 3 + y // 3) % 6])
    d.set(HX2 + 1, 4, z, slab("trim", True))
for z in (47, 50, 57, 60):
    pier("east", HX2, z, 1, 14 if z in (50, 57) else 11, deep=2)
for x in (HX1 + 1, HX2):                                               # Copings and finials on the gables
    for z in range(HZ1 - 1, HZ2 + 2):
        y = 13 + 2 * min(z - HZ1 + 1, HZ2 + 1 - z)
        if x == HX2:
            d.box(x + 1, y, z, x + 1, y + 1, z, "trim")
            d.set(x + 1, y + 2, z, slab("trim"))
d.box(HX2 + 1, RIDGE + 1, 53, HX2 + 1, RIDGE + 1, 54, "trim")
d.set(HX2 + 1, RIDGE + 2, 53, "trim_wall")
d.set(HX2 + 1, RIDGE + 2, 54, "trim_wall")
# A lantern on the ridge
d.box(67, RIDGE - 1, 52, 70, RIDGE + 1, 55, "accent")
for x in (67, 70):
    for z in (52, 55):
        d.box(x, RIDGE + 2, z, x, RIDGE + 5, z, "accent")
d.walls(67, RIDGE + 2, 52, 70, RIDGE + 5, 55, lambda x, y, z: None if (x in (67, 70) and z in (52, 55)) else "trim_wall" if y == RIDGE + 2 else "trim" if y == RIDGE + 5 else None)
d.set(68, RIDGE + 4, 53, "bell[attachment=ceiling,facing=north]")
for i, r in enumerate((2, 1, 0)):
    y = RIDGE + 6 + 2 * i
    d.box(67 - 1 + (2 - r), y, 51 + (2 - r), 71 - (2 - r), y, 56 - (2 - r), "roof")
    d.box(67 - 1 + (2 - r), y + 1, 51 + (2 - r), 71 - (2 - r), y + 1, 56 - (2 - r), "roof" if r < 2 or i == 0 else None)
d.box(68, RIDGE + 12, 53, 69, RIDGE + 13, 54, "trim_wall")
d.set(68, RIDGE + 14, 53, "lightning_rod[facing=up]")

# The porch on the court side, and its twin to the north
for z1, z2, side, wall in ((61, 64, "south", 60), (43, 46, "north", 47)):
    front = z2 if side == "south" else z1
    d.box(53, 0, z1, 58, 0, z2, "paving_2")
    d.box(53, 1, z1, 53, 5, z2, "accent")
    d.box(58, 1, z1, 58, 5, z2, "accent")
    d.box(54, 1, front, 57, 6, front, "wall")
    d.clear(55, 1, front, 56, 4, front)
    d.clear(54, 1, front, 57, 3, front)
    d.set(54, 3, front, stairs("trim", "west", True))
    d.set(57, 3, front, stairs("trim", "east", True))
    d.set(55, 4, front, stairs("trim", "west", True))
    d.set(56, 4, front, stairs("trim", "east", True))
    for i in range(3):
        for z in range(z1 - 0, z2 + 1):
            d.set(52 + i, 6 + i, z, stairs("roof", "east"))
            d.set(59 - i, 6 + i, z, stairs("roof", "west"))
        d.box(53 + i, 6 + i, front, 58 - i, 6 + i, front, "wall")
    d.box(55, 8, z1, 56, 8, z2, "roof")
    d.set(55, 7, front, "trim")
    d.set(56, 7, front, "trim")
    d.clear(54, 1, min(wall, front) + (0 if side == "south" else 1), 57, 4, max(wall, front) - (1 if side == "south" else 0))
    d.box(54, 1, wall, 57, 5, wall, "wall")
    way(55, wall, 0, "north" if side == "south" else "south", 2, high=3)
    d.box(55, 3, wall, 56, 3, wall, GLASS)

# ---- Inside: floor, panelling, the roof on its hammer beams
inlay(54, 48, 83, 59, 0, "wood", "paving_2")
for x in range(54, 84):
    for z in range(48, 60):
        if 1 < z - 48 < 10 and x > 58:
            d.set(x, 0, z, QUARTZ if (x + z) % 4 == 0 else "dark_oak_planks" if (x + z) % 2 else "spruce_planks")
line(54, 48, 83, 59, 0, 13, WHITE, "dark_oak_planks", 3)
for x in (59, 65, 71, 77, 83):
    for z, s, inner in ((48, "north", 1), (59, "south", -1)):
        d.box(x, 4, z, x, 12, z, "stripped_dark_oak_log[axis=y]")
        d.box(x, 11, z, x, 11, z + inner * 2, "stripped_dark_oak_log[axis=z]")
        d.set(x, 10, z + inner, stairs("dark_oak", s, True))
        d.box(x, 12, z + inner * 2, x, 16, z + inner * 2, "stripped_dark_oak_log[axis=y]")
        d.set(x, 16, z + inner * 3, stairs("dark_oak", s, True))
        d.set(x, 15, z + inner, stairs("dark_oak", s, True)) if d.get(x, 15, z + inner) is None else None
    d.box(x, 17, 50, x, 17, 57, "stripped_dark_oak_log[axis=z]")
    d.box(x, 18, 53, x, 24, 54, "stripped_dark_oak_log[axis=y]")
for x in (65, 71, 77):
    crown(x, 53, 17, 3, "gold_block")
# The screen at the west end, with the organ above it
d.box(58, 1, 48, 58, 6, 59, lambda x, y, z: "stripped_dark_oak_log[axis=y]" if z % 3 == 0 else "dark_oak_planks")
d.clear(58, 1, 50, 58, 3, 51)
d.clear(58, 1, 56, 58, 3, 57)
d.box(54, 6, 48, 58, 6, 59, "dark_oak_planks")
d.box(58, 7, 48, 58, 7, 59, "dark_oak_fence")
d.box(56, 7, 51, 57, 7, 56, "dark_oak_planks")
for z in range(50, 58):                                                # Pipes, tallest in the middle
    high = 15 - abs(z - 53.5) * 1.2
    d.box(56, 8, z, 56, int(high), z, "waxed_cut_copper" if z % 2 else "copper_block")
d.set(57, 8, 53, "smooth_quartz_stairs[facing=west,half=top]")
d.set(57, 8, 54, "smooth_quartz_stairs[facing=west,half=top]")
d.clear(58, 7, 53, 58, 7, 54)
d.box(58, 7, 53, 58, 7, 54, "dark_oak_slab[type=bottom]")
# The dais: high table, tall chairs, the clock nobody could stop looking at
d.box(78, 1, 49, 82, 1, 58, "dark_oak_planks")
for z in range(49, 59):
    d.set(77, 1, z, stairs("dark_oak", "east")) if d.get(77, 1, z) is None else None
d.box(80, 2, 50, 80, 2, 57, stairs("dark_oak", "west", True))
for z in (51, 53, 54, 56):
    d.set(82, 2, z, stairs("red_wool", "east"))
    d.set(83, 3, z, "dark_oak_planks") if d.get(83, 3, z) is None else None
for z, b in ((50, candle("white", 3)), (52, "lectern[facing=west]"), (54, "white_carpet"), (55, "bell[attachment=floor,facing=east]"), (57, candle("white", 2))):
    d.set(80, 3, z, b)
# Examinations: forty desks in rows, face down papers; one has been pushed over
for i, x in enumerate(range(61, 76, 3)):
    for k, z in enumerate((49, 51, 53, 55, 57)):
        if (i, k) == (2, 2):
            d.set(x + 1, 1, z, stairs("oak", "west"))
            d.set(x + 1, 1, z + 1, "white_carpet")
            continue
        d.set(x + 1, 1, z, stairs("oak", "west", True))
        d.set(x, 1, z, stairs("oak", "west"))
        d.set(x + 1, 2, z, "white_carpet" if (i * 3 + k) % 4 else "oak_pressure_plate")
d.loot(82, 2, 58, "office", "west")

# ================================================================================================ The bell tower

TX, TZ = 48, 53                                                        # Its middle; nine blocks square
T1, T2 = TX - 4, TZ - 4
d.box(T1, 0, T2, TX + 4, 0, TZ + 4, "foundation")
d.box(T1, 1, T2, TX + 4, 52, TZ + 4, "wall")
d.clear(T1 + 1, 37, T2 + 1, TX + 3, 52, TZ + 3)
for x in (T1, TX + 4):
    for z in (T2, TZ + 4):
        d.box(x, 1, z, x, 52, z, "accent")
        for out in (-1, 1):                                            # Angle buttresses, in three steps
            sx, sz = (1 if x > TX else -1), (1 if z > TZ else -1)
            for px, pz in ((x + sx, z), (x, z + sz)):
                d.box(px, 1, pz, px, 30, pz, "accent")
                d.set(px, 1, pz, "foundation")
                d.set(px, 31, pz, stairs("trim", "west" if px > x else "east" if px < x else "north" if pz > z else "south"))
            for px, pz in ((x + 2 * sx, z), (x, z + 2 * sz)):
                if d.get(px, 1, pz) is None and not (px > 52 and 47 <= pz <= 60):
                    d.box(px, 1, pz, px, 14, pz, "accent")
                    d.set(px, 1, pz, "foundation")
                    d.set(px, 15, pz, stairs("trim", "west" if px > x else "east" if px < x else "north" if pz > z else "south"))
d.walls(T1, 1, T2, TX + 4, 2, TZ + 4, "foundation")
cage_stair(TX - 2, TZ - 2, "south", (0, 6, 12, 18, 24, 30, 36), core="accent")
d.box(TX - 2, 0, TZ - 2, TX + 2, 0, TZ + 2, "paving_2")
d.box(TX, 1, TZ, TX, 42, TZ, "iron_chain[axis=y]")
SIDES4 = (("south", TZ + 4, TX), ("north", TZ - 4, TX), ("west", TX - 4, TZ), ("east", TX + 4, TZ))
for side, plane, mid in SIDES4:
    put = pen(side, plane)
    for level in (7, 13, 19, 25):
        if side == "east" and level < 25:
            continue
        for a in (mid - 1, mid + 1):
            for y in range(level + 1, level + 4):
                put(a, y, 0, GLASS)
                put(a, y, -1, None)
                x, z = (plane - SIDES[side][0], a) if SIDES[side][0] else (a, plane - SIDES[side][1])
                d.clear(x, y, z, x, y, z)
            put(a, level + 4, 0, "trim")
            put(a, level, 1, slab("trim", True))
    for level in (12, 24, 32, 42):
        course(side, plane, mid - 3, mid + 3, level, "trim" if level > 30 else None)
    # The clock
    for a in range(mid - 3, mid + 4):
        for y in range(34, 41):
            r = math.hypot(a - mid, y - 37)
            if r < 3.7:
                put(a, y, 1, "trim" if r > 2.9 else WHITE)
    for a, y in ((mid, 37), (mid, 38), (mid, 39), (mid + (1 if side in ("south", "west") else -1), 36), (mid + (2 if side in ("south", "west") else -2), 36)):
        put(a, y, 1, BLACK)
    # The belfry: three openings a side
    for a in (mid - 2, mid, mid + 2):
        for y in range(45, 50):
            put(a, y, 0, None)
            x, z = (plane, a) if SIDES[side][0] else (a, plane)
            d.clear(x, y, z, x, y, z)
        put(a, 44, 1, slab("trim", True))
        put(a, 50, 0, "trim")
        put(a, 46, 0, slab("trim"))
    course(side, plane, mid - 5, mid + 5, 51, stairs("trim", opposite(side), True))
for x, z in ((T1 - 1, T2 - 1), (T1 - 1, TZ + 5), (TX + 5, T2 - 1), (TX + 5, TZ + 5)):
    d.set(x, 51, z, "trim")
d.box(T1 - 1, 52, T2 - 1, TX + 5, 52, TZ + 5, "trim")
d.walls(T1 - 1, 53, T2 - 1, TX + 5, 53, TZ + 5, lambda x, y, z: "trim" if x in (T1 - 1, TX + 5) and z in (T2 - 1, TZ + 5) or x == TX or z == TZ else "trim_wall")
for x in (T1 - 1, TX + 5):
    for z in (T2 - 1, TZ + 5):
        d.box(x, 53, z, x, 56, z, "accent")
        d.set(x, 57, z, "trim")
        d.box(x, 58, z, x, 59, z, "trim_wall")
# The lantern stage and the spire: eight sides, open below
for x in range(TX - 3, TX + 4):
    for z in range(TZ - 3, TZ + 4):
        a, b = abs(x - TX), abs(z - TZ)
        if max(a, b) == 3 and a + b <= 5:
            if a == 0 or b == 0:
                continue
            d.box(x, 53, z, x, 56, z, "accent" if a + b == 5 else "wall")
for y in range(57, 77):
    r = 3.9 * (1 - (y - 57) / 20) + 0.3
    for x in range(TX - 4, TX + 5):
        for z in range(TZ - 4, TZ + 5):
            a, b = abs(x - TX), abs(z - TZ)
            if max(a, b, (a + b) * 0.72) <= r:
                inner = r - 1.2
                if max(a, b, (a + b) * 0.72) > inner or y > 70:
                    d.set(x, y, z, "roof")
for side, plane, mid in SIDES4:                                        # Little gablets at its foot
    put = pen(side, TX + 3 if side == "east" else TX - 3 if side == "west" else TZ + 3 if side == "south" else TZ - 3)
    for a in (mid - 1, mid + 1):
        put(a, 57, 1, stairs("trim", ends(side)[1] if a < mid else ends(side)[0]))
    put(mid, 57, 1, "trim")
    put(mid, 58, 1, slab("trim"))
d.box(TX, 77, TZ, TX, 78, TZ, "trim_wall")
d.set(TX, 79, TZ, "gold_block")
d.set(TX, 80, TZ, "lightning_rod[facing=up]")
# Rooms at the top: the clock, the bells, the view
d.box(T1 + 1, 43, T2 + 1, TX + 3, 43, TZ + 3, "floor")
d.box(T1 + 1, 36, T2 + 1, TX + 3, 36, TZ + 3, lambda x, y, z: None if x == TX + 2 and TZ - 2 <= z <= TZ + 1 else "floor")
d.flight(T1 + 1, 37, T2 + 1, "east", 7, 1, "wood", "wood")
d.flight(TX + 3, 44, TZ + 3, "west", 7, 1, "wood", "wood")
d.flight(T1 + 1, 51, TZ + 2, "north", 2, 1, "wood", "wood")
# The clock: a great wheel, four shafts, and the weights in the stair
d.box(TX - 1, 37, TZ, TX + 1, 37, TZ, "stripped_dark_oak_log[axis=x]")
d.box(TX, 38, TZ, TX, 40, TZ, "copper_block")
for a in (-1, 1):
    d.set(TX + a, 39, TZ, "waxed_cut_copper")
    d.set(TX + a, 38, TZ, "copper_grate")
    d.set(TX + a, 40, TZ, "copper_grate")
for s in (-1, 1):
    d.box(TX + 2 * s, 39, TZ, TX + 3 * s, 39, TZ, "lightning_rod[facing=east]")
    d.box(TX, 39, TZ + s, TX, 39, TZ + 3 * s, "lightning_rod[facing=south]")
d.set(TX + 3, 37, TZ - 2, "crafting_table")
d.set(TX + 3, 38, TZ - 2, candle("yellow", 1))
d.loot(T1 + 1, 37, TZ + 3, "tools", "east")
# The bells
for z in (TZ - 1, TZ + 1):
    d.box(T1 + 1, 50, z, TX + 3, 50, z, "stripped_dark_oak_log[axis=x]")
d.box(TX - 1, 49, TZ - 1, TX + 1, 49, TZ + 1, "copper_block")
d.box(TX - 1, 47, TZ - 1, TX + 1, 48, TZ + 1, "copper_block")
d.box(TX - 1, 46, TZ - 1, TX + 1, 46, TZ + 1, "waxed_cut_copper")
for x, z, s in ((TX - 2, TZ, "east"), (TX + 2, TZ, "west"), (TX, TZ - 2, "south"), (TX, TZ + 2, "north")):
    d.set(x, 46, z, f"waxed_cut_copper_stairs[facing={s},half=bottom]")
d.set(TX, 45, TZ, "gold_block")
for x in (TX - 2, TX + 2):
    for z in (TZ - 2,):
        d.set(x, 49, z, "bell[attachment=ceiling,facing=north]")
        d.set(x, 50, z, "stripped_dark_oak_log[axis=z]")
d.box(TX + 2, 44, TZ - 1, TX + 2, 44, TZ + 1, stairs("wood", "west", True))          # The keyboard they are played from
for z in (TZ - 1, TZ, TZ + 1):
    d.set(TX + 2, 45, z, "wood_button[face=floor,facing=west,powered=false]")
d.set(TX + 3, 44, TZ, stairs("wood", "east"))
# The view
d.set(TX + 2, 53, TZ - 4, "wood_fence")
d.set(TX + 2, 54, TZ - 4, "lightning_rod[facing=north]")
d.loot(TX, 53, TZ, "treasure", "south")

# Doors off the stair: to the organ, and to a room under the roof of the hall that is on no plan
d.clear(51, 7, 55, 54, 8, 55)
d.box(51, 6, 55, 54, 6, 55, "trim")
d.clear(51, 19, 55, 54, 20, 55)
d.door(53, 19, 55, "east", "dark_oak")
way(TX, TZ + 4, 0, "north", 1, high=2)
d.clear(TX, 1, TZ + 3, TX, 2, TZ + 3)
for x in range(54, 63):
    for z in range(48, 60):
        if d.get(x, 18, z) in (None, "stripped_dark_oak_log[axis=y]", "stripped_dark_oak_log[axis=z]"):
            d.set(x, 18, z, "crimson_planks" if x < 62 else "dark_oak_planks")
        for y in range(19, 27):
            here = d.get(x, y, z)
            if x < 62 and here and "dark_oak" in here:
                d.clear(x, y, z, x, y, z)
            elif x == 62 and here is None and 13 + 2 * min(z - 46, 61 - z) > y:
                d.set(x, y, z, "dark_oak_planks")
d.set(51, 18, 55, "trim")
d.box(52, 18, 55, 53, 18, 55, "trim")
for x, z in ((57, 52), (58, 52), (57, 55), (58, 55), (56, 53), (56, 54), (59, 53), (59, 54)):
    d.set(x, 19, z, "dark_oak_slab[type=top]")
d.box(57, 19, 53, 58, 19, 54, "dark_oak_planks")
d.set(57, 20, 53, "skeleton_skull[rotation=6]")
d.set(58, 20, 54, candle("black", 4))
d.set(58, 20, 53, "purple_carpet")
for x, z, s in ((57, 51, "south"), (58, 56, "north"), (55, 54, "east"), (60, 53, "west")):
    seat(x, 19, z, s, "purple_wool")
for x, z in ((54, 51), (61, 51), (61, 56)):
    d.set(x, 19, z, "polished_blackstone")
    d.set(x, 20, z, candle("red", 3))
for z, c in ((52, "purple"), (53, "purple"), (54, "black"), (55, "purple")):
    d.set(61, 21, z, f"{c}_wall_banner[facing=west]")
d.set(61, 19, 53, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_3_occupied=true]")
d.loot(61, 19, 54, "treasure", "west")

# ================================================================================================ The gatehouse

GX1, GX2, GZ1, GZ2 = 52, 67, 100, 112
mass(GX1, GZ1, GX2, GZ2, 15, (0, 8))
d.box(57, 1, GZ1 + 1, 57, 7, GZ2 - 1, "wall")
d.box(62, 1, GZ1 + 1, 62, 7, GZ2 - 1, "wall")
d.clear(58, 1, GZ1, 61, 7, GZ2)
d.box(58, 0, GZ1, 61, 0, GZ2, "cobbles")
for z in range(GZ1, GZ2 + 1):                                          # A pointed vault over the way in, with ribs
    rib = (z - GZ1) % 4 == 0
    d.set(58, 6, z, stairs("trim", "west", True))
    d.set(61, 6, z, stairs("trim", "east", True))
    d.set(58, 7, z, "trim")
    d.set(61, 7, z, "trim")
    if rib:
        d.set(59, 7, z, stairs("trim", "west", True))
        d.set(60, 7, z, stairs("trim", "east", True))
        d.set(58, 5, z, stairs("trim", "west", True))
        d.set(61, 5, z, stairs("trim", "east", True))
for z in (GZ1, GZ2):
    for x in (57, 62):
        d.box(x, 1, z, x, 7, z, "trim")
    d.box(57, 8, z, 62, 8, z, "trim")
for z in range(GZ1 + 1, GZ2):
    if (z - GZ1) % 4:
        d.box(59, 7, z, 60, 7, z, slab("trim", True))
d.set(59, 7, 106, LAMP)
d.set(60, 7, 106, LAMP)
for a, b in ((58, "east"), (61, "west")):                              # The gates, standing open
    for y in range(1, 5):
        d.set(a, y, GZ2 - 1 - 1, BARS)
        d.set(a, y, GZ2 - 3, BARS)
for side, plane, a1, a2 in (("south", GZ2, GX1, GX2), ("north", GZ1, GX1, GX2), ("west", GX1, GZ1, GZ2), ("east", GX2, GZ1, GZ2)):
    course(side, plane, a1, a2, 8)
    cornice(side, plane, a1, a2, 15)
battlement(GX1, GZ1, GX2, GZ2, 16)
for a in (54, 64):
    window("north", GZ1, a, a + 1, 2, 4)
    window("north", GZ1, a, a + 1, 10, 13)
window("north", GZ1, 58, 61, 10, 13, bars=())
for z in (103, 108):
    window("west", GX1, z, z + 1, 2, 4)
    window("east", GX2, z, z + 1, 2, 4)
    window("west", GX1, z, z + 1, 10, 13)
    window("east", GX2, z, z + 1, 10, 13)
for a in (56, 63):
    pier("north", GZ1, a, 1, 14)
# The bay window over the arch, on its corbels
d.box(57, 9, 113, 62, 14, 113, lambda x, y, z: "trim" if y in (9, 14) or x in (57, 62) else GLASS)
d.box(58, 9, 114, 61, 14, 114, lambda x, y, z: "trim" if y in (9, 14) else GLASS)
d.box(57, 8, 113, 62, 8, 113, stairs("trim", "north", True))
d.box(58, 8, 114, 61, 8, 114, stairs("trim", "north", True))
d.clear(58, 10, 112, 61, 13, 113)
d.box(58, 8, 112, 61, 8, 113, "trim")
d.box(58, 9, 113, 61, 9, 113, "wood")
d.box(58, 9, 112, 61, 9, 112, "wood")
d.box(57, 15, 113, 62, 15, 113, stairs("roof", "north"))
d.box(58, 15, 114, 61, 15, 114, slab("roof"))
for x, y, c in ((59, 18, "blue"), (60, 18, "blue"), (59, 19, "white"), (60, 19, "white"), (58, 19, "white"), (61, 19, "white"), (58, 18, "blue"), (61, 18, "blue"), (59, 20, "yellow"), (60, 20, "yellow")):
    d.set(x, y, GZ2, c + "_concrete")                                 # An open book under a light, the arms of the place
d.box(57, 17, GZ2, 57, 20, GZ2, "trim")
d.box(62, 17, GZ2, 62, 20, GZ2, "trim")
d.box(58, 17, GZ2, 61, 17, GZ2, "trim")
d.set(58, 20, GZ2, stairs("trim", "east"))
d.set(61, 20, GZ2, stairs("trim", "west"))
d.box(59, 21, GZ2, 60, 21, GZ2, slab("trim"))


def turret(cx, cz, r, y1, y2, tip=7):
    """An eight-sided turret with slits and a pointed cap."""
    def inside(x, z, q):
        a, b = abs(x - cx), abs(z - cz)
        return max(a, b) <= q and a + b <= q * 1.42 + 0.3
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
            if inside(x, z, r):
                shell = not all(inside(x + a, z + b, r) for a, b in SIDES.values())
                if shell:
                    d.box(x, y1, z, x, y2, z, lambda x, y, z: "foundation" if y == y1 == 1 else "trim" if y in (8, 15, y2) else "wall" if min(abs(x - cx), abs(z - cz)) <= 1 and y != y1 + 4 else "accent")
                    if (x == cx or z == cz):
                        for y in (11, 12, y2 - 3, y2 - 2):
                            d.set(x, y, z, GLASS)
                else:
                    d.clear(x, y2 - 4, z, x, y2, z)
                    d.set(x, 16, z, "floor")
    for x in range(math.floor(cx - r) - 1, math.ceil(cx + r) + 2):
        for z in range(math.floor(cz - r) - 1, math.ceil(cz + r) + 2):
            for i in range(tip):
                q = (r + 1) * (1 - i / tip)
                if inside(x, z, q) and (not inside(x, z, q - 1.3) or i > tip - 3):
                    d.set(x, y2 + 1 + i, z, "roof")
    d.set(cx, y2 + tip, cz, "trim")
    d.set(cx, y2 + tip + 1, cz, "trim_wall")
    d.set(cx, y2 + tip + 2, cz, "lightning_rod[facing=up]")


turret(53, 111, 3, 1, 22)
turret(66, 111, 3, 1, 22)
d.clear(54, 1, 109, 55, 5, 111)
d.clear(64, 1, 109, 65, 5, 111)
# The porter: a window on the way in, every key of the university, the post for four hundred people
line(53, 101, 56, 111, 0, 8, WHITE, "dark_oak_planks", 2)
way(57, 104, 0, "west", 1)
d.box(57, 2, 107, 57, 3, 108, None)
d.clear(56, 2, 106, 57, 3, 108)
desk(56, 106, 56, 108, 1, "west")
seat(55, 1, 107, "east")
for z in (105, 106, 107, 108):
    for y in (3, 4):
        if d.get(52, y, z) == "wall":
            d.set(53, y, z, "tripwire_hook[attached=false,facing=east]")
d.box(53, 1, 106, 53, 1, 107, "barrel[facing=up]")
d.box(54, 1, 101, 55, 4, 101, lambda x, y, z: "chiseled_bookshelf[facing=south,slot_%d_occupied=true]" % ((x + y * 2) % 6)) if d.get(54, 3, 100) == "wall" else d.box(54, 1, 101, 55, 1, 101, "chiseled_bookshelf[facing=south,slot_2_occupied=true]")
d.set(54, 1, 110, "smoker[facing=north]")
d.loot(53, 1, 103, "office", "east")
lamp(55, 104, 0, 5)
ceiling(53, 101, 56, 111, 8, WHITE)
# The other side: post and parcels, and the stair to the muniment room
line(63, 101, 66, 111, 0, 8, "light_blue_terracotta", "wood", 1)
way(62, 104, 0, "east", 1)
d.flight(66, 1, 102, "south", 8, 1, "wood", "wood")
d.clear(66, 9, 102, 66, 11, 108)
d.box(63, 1, 107, 63, 4, 110, lambda x, y, z: "chiseled_bookshelf[facing=east,slot_%d_occupied=true,slot_5_occupied=true]" % ((z + y * 2) % 5))
d.box(63, 1, 101, 64, 2, 101, CRATES)
lamp(64, 105, 0, 5)
line(53, 101, 66, 111, 8, 15, "red_terracotta", "wood", 1)
d.clear(66, 9, 102, 66, 11, 109)
d.clear(64, 9, 109, 65, 11, 109)
for z in range(102, 109):
    d.set(65, 9, z, "wood_fence")
inlay(54, 102, 64, 110, 8, "dark_oak_planks", "red_wool")
d.box(56, 9, 104, 61, 9, 105, "dark_oak_planks")
for x, b in ((56, "white_carpet"), (58, "lectern[facing=south]"), (59, candle("white", 2)), (61, "yellow_carpet")):
    d.set(x, 10, 105, b)
for x in (57, 60):
    seat(x, 9, 106, "north", "red_wool")
    seat(x, 9, 103, "south", "red_wool")
for z in (108, 110):
    d.box(54, 9, z, 56, 12, z, "bookshelf")
d.box(62, 9, 108, 63, 11, 108, mixed("barrel[facing=north]", "chiseled_bookshelf[facing=north,slot_1_occupied=true]"))
crown(59, 104, 15, 2)
d.loot(54, 9, 104, "books", "east")
ceiling(53, 101, 66, 111, 15, "dark_oak_planks")
d.box(54, 9, 102, 54, 15, 102, "ladder[facing=south]")
d.clear(54, 16, 102, 54, 16, 102)
d.set(54, 12, 101, "wood") if d.get(54, 12, 101) is None else None
for y in range(9, 16):
    if d.get(54, y, 101) is None or "pane" in d.get(54, y, 101):
        d.set(54, y, 101, "wood")

# ================================================================================================ The museum of natural history

MX1, MX2, MZ1, MZ2 = 5, 41, 77, 108                                    # The middle of its nave is x = 23
NX1, NX2 = 15, 31
GAL = 7                                                               # The galleries


def striped(x, y, z):
    """Walls in two colours, laid in bands."""
    return "foundation" if y == 1 else "accent" if y % 5 == 0 else "wall"


d.box(MX1, 0, MZ1, MX2, 0, MZ2, "foundation")
for x1, x2 in ((MX1, NX1), (NX2, MX2)):
    d.walls(x1, 1, 79, x2, 14, 106, striped)
    d.box(x1 + 1, GAL, 80, x2 - 1, GAL, 105, "floor")
    d.box(x1 + 1, 14, 80, x2 - 1, 14, 105, "flat_roof")
d.walls(NX1, 1, MZ1, NX2, 20, MZ2, striped)
d.box(NX1 + 1, 0, MZ1 + 1, NX2 - 1, 0, MZ2 - 1, "floor")
for side, plane, a1, a2 in (("west", MX1, 80, 105), ("east", MX2, 80, 105)):
    for a in range(80, 106, 5):
        pier(side, plane, a, 1, 12)
    for a in range(82, 104, 5):
        window(side, plane, a, a + 1, 2, 5)
        window(side, plane, a, a + 1, 9, 12)
        put = pen(side, plane)
        for y in (6, 13):                                              # Round heads of lighter stone
            put(a, y, 0, "trim")
            put(a + 1, y, 0, "trim")
        put(a - 1, 5, 0, "trim")
        put(a + 2, 5, 0, "trim")
        put(a - 1, 12, 0, "trim")
        put(a + 2, 12, 0, "trim")
    course(side, plane, a1 - 1, a2 + 1, GAL)
    cornice(side, plane, a1 - 1, a2 + 1, 14)
for x in (8, 11, 34, 37):
    window("north", 79, x, x + 1, 2, 5)
    window("north", 79, x, x + 1, 9, 12)
    if x in (8, 37):
        window("south", 106, x, x + 1, 2, 5)
        window("south", 106, x, x + 1, 9, 12)
for a, b in ((MX1, NX1 - 1), (NX2 + 1, MX2)):
    course("north", 79, a, b, GAL)
    cornice("north", 79, a, b, 14)
    cornice("south", 106, a, b, 14)
parapet(MX1, 79, NX1, 106, 14, lambda x, z: x == NX1)
parapet(NX2, 79, MX2, 106, 14, lambda x, z: x == NX2)
for plane, side in ((NX1, "west"), (NX2, "east")):                      # High windows, and the roof of iron and glass
    for a in range(81, 104, 5):
        window(side, plane, a, a + 2, 16, 18)
    for a in range(84, 105, 5):
        d.box(plane + SIDES[side][0], 15, a, plane + SIDES[side][0], 19, a, "accent")
    cornice(side, plane, MZ1, MZ2, 20)
for i in range(10):
    for z in range(MZ1 - 1, MZ2 + 2):
        rib = z in (MZ1 - 1, MZ1, MZ2, MZ2 + 1) or (z - 82) % 5 == 0
        edge = i in (0, 1, 9)
        for x, s in ((14 + i, "east"), (32 - i, "west")):
            if i == 9:
                d.set(23, 21 + 9, z, slab("roof"))
                d.set(23, 21 + 8, z, "roof") if rib else None
            else:
                d.set(x, 21 + i, z, stairs("roof", s) if edge or rib else "glass")
                if rib and 1 < i:
                    d.set(x, 20 + i, z, stairs("trim", opposite(s), True))
    for z in (MZ1, MZ2):
        d.box(15 + i, 21 + i - 1, z, 31 - i, 21 + i - 1, z, striped) if 15 + i <= 31 - i else None
for z in (MZ1 - 1, MZ2 + 1):
    d.box(23, 31, z, 23, 32, z, "trim")
    d.set(23, 33, z, "trim_wall")
for x in range(16, 31):                                               # Rose windows in both gables
    for y in range(13, 27):
        for z, cy in ((MZ1, 17.5), (MZ2, 20)):
            r = math.hypot(x - 23, y - cy)
            if r <= 3.4:
                d.set(x, y, z, "trim" if r < 0.8 or abs(r - 2.2) < 0.45 and (x + int(y)) % 2 else ("orange_stained_glass", "yellow_stained_glass", "light_blue_stained_glass")[int(r) % 3])
            elif r <= 4.3:
                d.set(x, y, z, "trim")

# ---- The front: twin towers with a deep round portal between them

for x1, x2 in ((11, 17), (29, 35)):
    d.walls(x1, 1, 104, x2, 27, 110, striped)
    d.clear(x1 + 1, 1, 105, x2 - 1, 27, 109)
    d.box(x1, 0, 104, x2, 0, 110, "foundation")
    for x in (x1, x2):
        for z in (104, 110):
            d.box(x, 2, z, x, 27, z, "accent")
    cage_stair(x1 + 1, 105, "north", (0, GAL, 14, 21), flip=x1 > 20)
    d.box(x1 + 1, 0, 105, x2 - 1, 0, 109, "paving_2")
    d.box(x1 + 1, 21, 106, x2 - 1, 21, 109, lambda x, y, z: "floor" if d.get(x, y, z) is None and not (z > 105 and x == (x2 - 1 if x1 < 20 else x1 + 1)) else None)
    mid = (x1 + x2) // 2
    for side, plane, m in (("south", 110, mid), ("west", x1, 107), ("east", x2, 107), ("north", 104, mid)):
        for a in (m - 1, m + 1):                                       # Open bell storey
            put = pen(side, plane)
            for y in (23, 24, 25):
                x, z = (plane, a) if SIDES[side][0] else (a, plane)
                d.clear(x, y, z, x, y, z)
            put(a, 26, 0, "trim")
            put(a, 22, 1, slab("trim", True))
        course(side, plane, m - 4, m + 4, 21, "trim")
        course(side, plane, m - 4, m + 4, 27, stairs("trim", opposite(side), True))
        if side == "south" or side == ("west" if x1 < 20 else "east"):
            for y in (3, 9, 16):
                window(side, plane, m, m, y, y + 3)
    d.box(x1, 28, 104, x2, 28, 110, "trim")
    for i in range(4):                                                 # Steep caps
        for up in (0, 1, 2):
            d.walls(x1 - 1 + i, 29 + i * 3 + up, 103 + i, x2 + 1 - i, 29 + i * 3 + up, 111 - i, "roof")
    d.box(mid, 40, 107, mid, 42, 107, "trim_wall")
    d.set(mid, 40, 107, "trim")
    d.set(mid, 43, 107, "gold_block")
d.box(18, 1, 109, 28, 17, 109, striped)
d.box(18, 1, 110, 28, 14, 110, striped)
d.box(18, 15, 110, 28, 15, 110, "trim")
d.box(18, 18, 109, 28, 18, 109, slab("trim"))
for z, r in ((110, 5.4), (109, 4.4), (108, 3.4)):
    for x in range(17, 30):
        for y in range(1, 15):
            q = abs(x - 23) if y <= 6 else math.hypot(x - 23, y - 6)
            if q <= r:
                d.clear(x, y, z, x, y, z)
                if z == 108:
                    d.set(x, y, z, "trim" if y == 5 or abs(x - 23) == 2 and y > 5 else GLASS)
            elif q <= r + 1 and 18 <= x <= 28:
                d.set(x, y, z, "trim" if z != 109 else "accent")
for x in (21, 23, 25):
    d.set(x, 1, 108, None)
d.clear(22, 1, 108, 24, 4, 108)
d.box(22, 3, 108, 24, 4, 108, GLASS)
for x, h, o in ((22, "left", False), (24, "right", True)):
    d.door(x, 1, 108, "north", hinge=h, open=o)
d.set(23, 1, 108, None)
d.box(18, 0, 108, 28, 0, 112, "paving_2")
for x in (17, 29):                                                    # Two stone beasts guard the way: ammonites on plinths
    d.box(x, 1, 112, x, 2, 113, "trim")
    for dx in range(-1, 2):
        for y in (3, 4, 5):
            d.set(x + dx, y, 112, "accent" if (dx, y) != (0, 4) else "trim")
    d.set(x + (1 if x > 20 else -1), 5, 112, stairs("trim", "west" if x > 20 else "east"))
    d.set(x + (1 if x < 20 else -1), 3, 112, stairs("trim", "west" if x < 20 else "east", True))

# ---- The nave

chequer(16, 78, 30, 107, 0, "polished_andesite", QUARTZ)
for z in range(MZ1 + 1, MZ2):
    for plane, s, inner in ((NX1, "west", 1), (NX2, "east", -1)):
        bay = (z - 82) % 5                                             # Arcades below and above; a pier on every fifth place
        if 82 <= z <= 103 and bay:
            d.clear(plane, 1, z, plane, 5, z)
            d.clear(plane, GAL + 2, z, plane, 12, z)
            d.set(plane, GAL + 1, z, "trim_wall")
            for y in (5, 12):
                d.set(plane, y, z, stairs("trim", "north" if bay == 1 else "south", True) if bay in (1, 4) else slab("trim", True) if y == 5 else None)
            d.box(plane, 6, z, plane, GAL, z, "trim")
        elif 82 <= z <= 103:
            d.box(plane, 1, z, plane, 13, z, "accent")
            d.box(plane + inner, 1, z, plane + inner, 19, z, "trim")
            d.set(plane + inner, 1, z, "polished_andesite")
# The great stair, a landing with the founder of the collection in his chair, and two arms to the galleries
d.box(16, 1, 78, 30, 3, 83, "trim")
d.box(16, 4, 78, 30, 4, 83, "smooth_stone")
d.flight(21, 1, 87, "north", 4, 5, "trim", "trim")
for x in (20, 26):
    for i in range(4):
        d.box(x, 1, 87 - i, x, 1 + i, 87 - i, "trim")
        d.set(x, 2 + i, 87 - i, "trim_wall")
    d.box(x, 5, 83, x, 5, 83, "trim_wall")
    d.set(x, 1, 88, "trim")
    d.set(x, 2, 88, LAMP)
d.box(27, 5, 83, 29, 5, 83, "trim_wall")
d.box(17, 5, 83, 19, 5, 83, "trim_wall")
for x1, x2 in ((16, 16), (30, 30)):
    d.box(x1, 5, 79, x2, GAL, 81, "trim")
d.flight(19, 5, 81, "west", 3, 3, "trim", "trim")
d.flight(27, 5, 79, "east", 3, 3, "trim", "trim")
for x in (NX1, NX2):
    d.clear(x, GAL + 1, 80, x, GAL + 3, 81)
    d.box(x, GAL, 80, x, GAL, 81, "trim")
    d.box(x, GAL + 4, 79, x, GAL + 4, 82, "trim")
d.box(22, 5, 79, 24, 5, 80, "polished_blackstone")
d.box(22, 6, 79, 24, 6, 79, QUARTZ)
d.set(23, 6, 80, QUARTZ)
d.set(22, 6, 80, "polished_calcite_brick_wall")
d.set(24, 6, 80, "polished_calcite_brick_wall")
d.box(23, 7, 79, 23, 8, 79, QUARTZ)
d.set(23, 9, 79, "calcite")
d.set(22, 8, 79, "polished_calcite_brick_wall")
d.set(24, 8, 79, "polished_calcite_brick_wall")
for x in (17, 29):
    d.set(x, 8, 78, LAMP)

# The long-necked skeleton. It fills the nave; its head looks at whoever comes in


def skeleton(cx, z0):
    """A sauropod facing south, hips at z0: seventeen long and as tall as a house."""
    b = "bone_block[axis=z]"
    rib = "polished_calcite_brick_wall"
    for z in range(z0 - 1, z0 + 7):                                    # Spine
        d.set(cx, 8 + (1 if z0 + 1 <= z <= z0 + 4 else 0), z, b)
        d.set(cx, 9 + (1 if z0 + 1 <= z <= z0 + 4 else 0), z, "smooth_quartz_slab[type=bottom]")
    for z in (z0 + 1, z0 + 3, z0 + 5):                                 # Ribs, open below
        for s in (-1, 1):
            d.set(cx + s, 8, z, BONE)
            d.set(cx + 2 * s, 8, z, "smooth_quartz_stairs[facing=%s,half=bottom]" % ("east" if s < 0 else "west"))
            d.box(cx + 2 * s, 5, z, cx + 2 * s, 7, z, rib)
            d.set(cx + s, 4, z, "smooth_quartz_slab[type=top]")
    for z, reach in ((z0, 2), (z0 + 6, 2)):                             # Legs
        d.box(cx - 2, 7, z, cx + 2, 7, z, "bone_block[axis=x]")
        for s in (-1, 1):
            d.box(cx + s * reach, 4, z, cx + s * reach, 6, z, BONE)
            d.box(cx + s * reach, 2, z, cx + s * reach, 3, z, rib)
            d.set(cx + s * reach, 2, z + 1, "smooth_quartz_slab[type=bottom]")
    neck = [(7, 9), (8, 10), (9, 11), (9, 12), (10, 13), (10, 14), (11, 15), (11, 16)]
    for dz, y in neck:
        d.set(cx, y, z0 + dz, BONE)
    d.box(cx, 17, z0 + 11, cx, 17, z0 + 13, b)
    d.set(cx, 16, z0 + 13, "smooth_quartz_slab[type=top]")
    d.set(cx, 16, z0 + 12, "smooth_quartz_stairs[facing=north,half=top]")
    for s in (-1, 1):
        d.set(cx + s, 17, z0 + 12, "smooth_quartz_slab[type=bottom]")
    d.set(cx, 18, z0 + 11, "smooth_quartz_slab[type=bottom]")
    tail = [(0, -2, 8), (0, -3, 7), (0, -4, 6), (-1, -4, 6), (-2, -4, 5), (-3, -3, 5), (-4, -3, 4), (-4, -2, 4), (-4, -1, 3), (-4, 0, 3), (-4, 1, 3), (-4, 2, 2)]
    for i, (dx, dz, y) in enumerate(tail):
        d.set(cx + dx, y, z0 + dz, b if i < 6 else "smooth_quartz_slab[type=top]" if i % 2 else "smooth_quartz")
    for x, y, z in ((cx, 2, z0 + 3), (cx, 2, z0 + 9)):                 # What holds it up
        while d.get(x, y, z) is None:
            d.set(x, y, z, POST)
            y += 1


d.box(18, 1, 90, 28, 1, 105, lambda x, y, z: "polished_blackstone_slab[type=bottom]" if x in (18, 28) or z in (90, 105) else "coarse_dirt" if (x * 3 + z * 5) % 7 else "podzol")
skeleton(23, 93)
for x, z in ((20, 101), (26, 97), (25, 104)):
    d.set(x, 2, z, "fern")
d.set(27, 2, 103, "lectern[facing=south]")
for cx, cz, y in ((20, 90, 19), (26, 100, 21)):                        # Flying reptiles on wires
    d.box(cx, y, cz - 1, cx, y, cz + 2, "bone_block[axis=z]")
    for s in (-1, 1):
        d.set(cx + s, y, cz, "smooth_quartz_slab[type=top]")
        d.set(cx + 2 * s, y, cz, "smooth_quartz_slab[type=bottom]")
        d.set(cx + 3 * s, y, cz - 1, "smooth_quartz_slab[type=bottom]")
    d.box(cx, y + 1, cz, cx, 21 + min(cx - 14, 32 - cx) - 1, cz, "iron_chain[axis=y]")
for x in (17, 29):                                                    # Benches, a ticket desk, the guest book
    seat(x, 1, 95, "east" if x < 20 else "west")
    seat(x, 1, 96, "east" if x < 20 else "west")
d.box(26, 1, 106, 28, 1, 106, stairs("wood", "south", True))
d.set(27, 2, 106, "lectern[facing=west]")
d.loot(19, 1, 106, "shop", "north")

# ---- Ground floor, west: stones. The south room has the crystals, the north one a volcano cut in half

for x1, x2 in ((6, 14), (32, 40)):
    for level in (0, GAL):
        partition(x1, 92, x2, 92, level, GAL if level == 0 else 14, WHITE)
        mid = 12 if x1 == 6 else 33
        d.clear(mid, level + 1, 92, mid + 1, level + 3, 92)
inlay(6, 80, 14, 91, 0, "gray_concrete", BLACK)
inlay(6, 93, 14, 103, 0, "gray_concrete", BLACK)
line(6, 80, 14, 91, 0, GAL, "red_terracotta", "brown_terracotta")
line(6, 93, 14, 105, 0, GAL, "purple_terracotta", BLACK)
for z in (94, 98, 102):                                                # Cases of ore along the wall
    d.box(6, 1, z, 6, 1, z + 1, "polished_blackstone")
    for i in (0, 1):
        d.set(6, 2, z + i, ("diamond_ore", "emerald_ore", "gold_ore", "redstone_ore", "lapis_ore", "copper_ore")[(z // 2 + i) % 6])
        d.set(6, 3, z + i, "glass") if d.get(5, 3, z + i) != GLASS else None
for x in range(8, 13):                                                # A geode as big as a carriage
    for y in range(1, 6):
        for z in range(96, 101):
            r = math.dist((x, y, z), (10, 2.8, 98))
            if r <= 2.9 and not (x > 10 and y > 1 and r < 1.8 or x > 11 and 97 <= z <= 99 and 1 < y < 5):
                d.set(x, y, z, "smooth_basalt" if r > 2.1 else "calcite" if r > 1.5 and x > 9 else "amethyst_block")
d.set(10, 3, 98, "amethyst_cluster[facing=up]") if d.get(10, 2, 98) else None
d.set(11, 2, 97, "large_amethyst_bud[facing=up]")
for x in range(7, 13):                                                # The volcano
    for z in range(82, 88):
        r = math.hypot(x - 9, z - 84.5)
        top = int(5.2 - r * 1.15)
        for y in range(1, top + 1):
            if x <= 10 or r < 0:
                d.set(x, y, z, "orange_concrete" if r < 1 and y < 5 else "basalt[axis=y]" if y == top else ("red_sandstone", "granite", "tuff", "deepslate")[y % 4])
d.box(11, 1, 82, 11, 1, 87, "glass_pane")
d.set(8, 1, 90, "lectern[facing=north]")
d.box(13, 1, 81, 14, 1, 81, "polished_blackstone")                      # The stone that fell from the sky, still in its rope
d.set(13, 2, 81, "raw_iron_block")
d.set(14, 2, 81, "raw_iron_block")
d.set(13, 3, 81, "netherite_block")
d.loot(7, 1, 80, "treasure", "south")

# ---- Ground floor, east: water, and the plains

inlay(32, 93, 40, 103, 0, "blue_concrete", "light_blue_concrete")
line(32, 93, 40, 105, 0, GAL, "blue_concrete", "cyan_concrete", 1)
for z in range(94, 103):                                               # The reef in its tank
    for x in range(37, 41):
        d.set(x, 1, z, "smooth_quartz")
        for y in (2, 3, 4):
            rim = x == 37 or z in (94, 102)
            d.set(x, y, z, "light_blue_stained_glass" if rim else "water")
        if 37 < x and 94 < z < 102:
            d.set(x, 2, z, ("tube_coral_block", "brain_coral_block", "fire_coral_block", "horn_coral_block", "bubble_coral_block", "sandstone", "sandstone")[(x * 5 + z * 3) % 7])
        d.set(x, 5, z, "smooth_quartz_slab[type=bottom]") if x == 37 or z in (94, 102) else None
for y, dx in ((1, 0), (2, 0), (3, 0), (4, 1), (5, 2)):                 # A jaw to walk through
    for s in (-1, 1):
        d.set(34 + s * 2 - s * dx if dx < 2 else 34, y, 94, "smooth_quartz" if y < 5 else "bone_block[axis=x]")
for s, side in ((-1, "east"), (1, "west")):
    d.set(34 + s, 1, 94, None)
d.set(33, 3, 94, "smooth_quartz_stairs[facing=west,half=top]")
d.set(35, 3, 94, "smooth_quartz_stairs[facing=east,half=top]")
d.set(33, 1, 101, "lectern[facing=east]")
inlay(32, 80, 40, 91, 0, "dark_oak_planks", "wood")
line(32, 80, 40, 91, 0, GAL, "light_blue_concrete", "yellow_terracotta")
for x in range(36, 41):
    for z in range(81, 91):
        d.set(x, 1, z, "wood" if x == 36 else "coarse_dirt" if (x + z * 2) % 5 == 0 else "hay_block" if (x * z) % 7 == 0 else "packed_mud")
        d.set(x, 2, z, "tall_dry_grass" if x > 36 and (x * 3 + z) % 4 == 0 else None) if d.get(x, 2, z) is None else None


def beast(x, z, body, head, legs, tall=2, long=3, neck=1, horn=None, y=2):
    """A stuffed animal looking south."""
    for lx in (x, x + 1):
        for lz in (z, z + long - 1):
            d.box(lx, y, lz, lx, y + tall - 1, lz, legs)
    d.box(x, y + tall, z, x + 1, y + tall + (1 if tall > 1 else 0), z + long - 1, body)
    top = y + tall + (1 if tall > 1 else 0)
    d.box(x, top + 1, z + long - 1, x + 1, top + neck, z + long - 1, body) if neck else None
    d.box(x, top + max(neck, 0), z + long, x + 1, top + max(neck, 0), z + long, head)
    if horn:
        d.set(x, top + neck + 1, z + long - 1, horn)
        d.set(x + 1, top + neck + 1, z + long - 1, horn)


beast(38, 82, "orange_terracotta", "yellow_terracotta", "birch_fence", 1, 2, 2, "lever[face=floor,facing=north,powered=false]")
beast(38, 86, "brown_terracotta", "black_terracotta", "dark_oak_fence", 1, 3, 0, None)
d.box(36, 2, 81, 36, 4, 90, GLASS)
d.set(34, 1, 84, stairs("wood", "west"))
d.set(34, 1, 85, stairs("wood", "west"))
d.set(34, 1, 88, "lectern[facing=west]")
for x, z in ((9, 95), (12, 102), (13, 86), (34, 98), (34, 83)):
    lamp(x, z, 0, 6)
ceiling(6, 80, 14, 105, GAL, WHITE)
ceiling(32, 80, 40, 105, GAL, WHITE)

# ---- Upstairs, west: eggs and wings; the dig

inlay(6, 93, 14, 103, GAL, "birch_planks", "green_wool")
line(6, 93, 14, 105, GAL, 14, "lime_terracotta", "wood")
for i, z in enumerate((94, 96, 98, 100)):                              # Drawers of eggs under glass
    d.set(9, GAL + 1, z, "birch_planks")
    d.set(9, GAL + 2, z, ("turtle_egg[eggs=3,hatch=0]", "sniffer_egg[hatch=0]", "turtle_egg[eggs=4,hatch=0]", "dried_ghast[hydration=0,facing=south]")[i])
    d.set(10, GAL + 1, z, "birch_planks")
    d.set(10, GAL + 2, z, "glass")
for z, c in ((95, "orange"), (96, "light_blue"), (100, "yellow"), (101, "magenta")):  # Butterflies, enormously enlarged
    for y in (GAL + 3, GAL + 4):
        if d.get(5, y, z) not in (GLASS,):
            d.set(6, y, z, f"{c}_glazed_terracotta")
d.set(12, GAL + 1, 95, "bee_nest[facing=south,honey_level=0]")
d.loot(13, GAL + 1, 94, "books", "south")
inlay(6, 80, 14, 91, GAL, "smooth_sandstone", "cut_sandstone")
line(6, 80, 14, 91, GAL, 14, "orange_terracotta", "cut_sandstone", 2)
d.box(7, GAL + 1, 84, 11, GAL + 1, 90, "sandstone")
d.box(8, GAL + 1, 85, 10, GAL + 1, 89, "sand")
for x, z, b in ((8, 86, "bone_block[axis=x]"), (9, 86, "bone_block[axis=x]"), (9, 88, "decorated_pot"), (10, 85, "skeleton_skull[rotation=3]")):
    d.set(x, GAL + (1 if "bone" in b else 2), z, b)
for x in range(8, 11):                                                # The painted coffin
    d.set(x, GAL + 1, 81, "chiseled_sandstone")
    d.set(x, GAL + 2, 81, ("gold_block", "blue_glazed_terracotta", "lapis_block")[x - 8])
d.set(13, GAL + 1, 82, "potted_cactus")

# ---- Upstairs, east: the mammoth; the room where they put bones together

inlay(32, 93, 40, 103, GAL, "snow_block", "light_blue_concrete")
line(32, 93, 40, 105, GAL, 14, "light_gray_concrete", "white_terracotta")
fur, tusk = "brown_wool", "smooth_quartz_stairs[facing=north,half=top]"
for x in (35, 38):
    for z in (95, 99):
        d.box(x, GAL + 1, z, x, GAL + 2, z, "brown_terracotta")
d.box(35, GAL + 3, 95, 38, GAL + 4, 99, fur)
d.box(35, GAL + 5, 96, 38, GAL + 5, 98, "brown_wool_slab[type=bottom]")
d.box(36, GAL + 3, 100, 37, GAL + 5, 101, fur)
d.box(36, GAL + 6, 100, 37, GAL + 6, 100, "brown_wool_slab[type=bottom]")
d.box(36, GAL + 1, 102, 36, GAL + 4, 102, "brown_terracotta")
for x, s in ((35, "east"), (38, "west")):
    d.set(x, GAL + 3, 101, "smooth_quartz_slab[type=bottom]")
    d.set(x, GAL + 3, 102, "smooth_quartz")
    d.set(x, GAL + 4, 102, "polished_calcite_brick_wall")
d.set(33, GAL + 1, 100, "lectern[facing=west]")
inlay(32, 80, 40, 91, GAL, "smooth_stone", "gray_concrete")
line(32, 80, 40, 91, GAL, 14, WHITE, "light_gray_concrete")
d.box(35, GAL + 1, 83, 37, GAL + 1, 88, "wood")
for z in range(83, 89):
    d.set(36, GAL + 2, z, "bone_block[axis=z]" if z < 87 else "skeleton_skull[rotation=0]" if z == 88 else None)
    if z in (84, 86):
        d.set(35, GAL + 2, z, "smooth_quartz_slab[type=bottom]")
        d.set(37, GAL + 2, z, "smooth_quartz_slab[type=bottom]")
d.box(39, GAL + 1, 81, 40, GAL + 3, 82, CRATES)
d.box(39, GAL + 1, 90, 40, GAL + 2, 90, CRATES)
d.set(33, GAL + 1, 90, "grindstone[face=floor,facing=south]")
d.set(34, GAL + 1, 90, "stonecutter[facing=north]")
d.set(35, GAL + 1, 90, "crafting_table")
d.loot(40, GAL + 1, 86, "treasure", "west")
d.loot(33, GAL + 1, 81, "tools", "south")
for x, z in ((9, 98), (12, 84), (34, 97), (36, 86)):
    hanging(x, z, 14, 1)
# From the tower stairs into the building, onto the roof, and the bell storey
for x1, x2, inner, roof in ((11, 17, 14, 10), (29, 35, 33, 36)):
    for level in (0, GAL):
        d.clear(inner - (1 if x1 < 20 else 0), level + 1, 104, inner + (0 if x1 < 20 else 1), level + 3, 104)
        d.box(inner - (1 if x1 < 20 else 0), level, 104, inner + (0 if x1 < 20 else 1), level, 104, "trim")
        for x in (inner - 1, inner, inner + 1):
            for z in (103, 105):
                if d.get(x, level + 1, z) in ("wall", "accent", "purple_terracotta", BLACK, "blue_concrete", "cyan_concrete", "lime_terracotta", "wood", "light_gray_concrete", "white_terracotta") and z == 103:
                    d.clear(x, level + 1, z, x, level + 3, z)
    d.clear(inner, 15, 104, inner, 16, 104)
    d.door(inner, 15, 104, "south")
    d.loot(x1 + 1 if x1 > 20 else x2 - 1, 22, 109, "home", "north") if x1 < 20 else None
d.set(14, 25, 107, "bell[attachment=ceiling,facing=north]")
d.set(14, 26, 107, "stripped_dark_oak_log[axis=x]")
d.box(12, 26, 107, 16, 26, 107, "stripped_dark_oak_log[axis=x]")

# ================================================================================================ Science: a long plain laboratory block with fins

SX1, SX2, SZ1, SZ2 = 4, 29, 36, 70
mass(SX1, SZ1, SX2, SZ2, 15, (0, 5, 10))
for side, plane, a1, a2 in (("west", SX1, SZ1, SZ2), ("east", SX2, SZ1, SZ2), ("north", SZ1, SX1, SX2), ("south", SZ2, SX1, SX2)):
    put = pen(side, plane)
    for a in range(a1, a2 + 1):
        fin = (a - a1) % 3 == 0 if side in ("west", "east") else (a - a1) % 5 == 0
        for level in (0, 5, 10):
            if not fin:
                for y in (2, 3) if level == 0 else (2, 3, 4):
                    put(a, level + y, 0, GLASS)
                put(a, level + 5, 0, "trim")
        if fin:
            for y in range(1, 17):
                put(a, y, 1, "accent" if y > 1 else "foundation")
            put(a, 17, 1, slab("trim"))
        elif d.get(*((plane + SIDES[side][0], 5, a) if SIDES[side][0] else (a, 5, plane + SIDES[side][1]))) is None:
            put(a, 5, 1, slab("trim", True))
            put(a, 15, 1, "trim")
parapet(SX1, SZ1, SX2, SZ2, 15)
CORR = "yellow_concrete"
for level in (0, 5, 10):
    d.box(15, level, 37, 17, level, 69, lambda x, y, z: "light_gray_concrete" if x == 16 else "white_concrete" if z % 2 else "light_gray_concrete")
    for x in (14, 18):
        partition(x, 37, x, 69, level, level + 5, WHITE, ("yellow_terracotta", "cyan_terracotta", "red_terracotta")[level // 5], 2)
    for z in range(40, 69, 7):
        lamp(16, z, level)
    for z in (43, 57):                                                 # Lockers and noticeboards
        d.box(17, level + 1, z, 17, level + 2, z + 1, ("blue_concrete", "cyan_concrete", "orange_concrete")[level // 5]) if z != 43 or level else None
        d.box(15, level + 2, z + 4, 15, level + 3, z + 5, "wood_trapdoor[facing=east,half=bottom,open=true]") if d.get(14, level + 2, z + 4) else None

# Stairs: one by the front door, one at the far end
cage_stair(23, 37, "south", (0, 5, 10, 15), flip=True, material="polished_andesite", core=GREY, shaft=BARS)
cage_stair(5, 65, "north", (0, 5, 10), material="polished_andesite", core=GREY, shaft=BARS)
for level in (0, 5, 10):
    partition(19, 42, 28, 42, level, level + 5, WHITE)
    d.clear(23, level + 1, 42, 24, level + 3, 42)
    partition(5, 64, 13, 64, level, level + 5, WHITE)
    d.clear(8, level + 1, 64, 9, level + 3, 64)
    partition(10, 65, 10, 69, level, level + 5, WHITE)
    d.clear(10, level + 1, 65, 10, level + 2, 65)
    d.clear(14, level + 1, 65, 14, level + 2, 65)
    d.box(11, level + 1, 69, 13, level + 1, 69, "smooth_quartz")        # Wash places at the south end
    d.set(12, level + 1, 69, "water_cauldron[level=2]")
    partition(11, 67, 13, 67, level, level + 5, "light_blue_concrete")
    d.clear(11, level + 1, 67, 11, level + 2, 67)
    d.set(13, level + 1, 68, "quartz_stairs[facing=east,half=bottom]")
    d.clear(22, level + 1, 37, 22, level + 1, 37)
    d.box(19, level + 1, 38, 21, level + 2, 39, CRATES) if level < 10 else None
d.walls(22, 16, 36, 28, 19, 42, "wall")                                 # Stair head
d.clear(23, 16, 37, 27, 19, 41)
d.box(22, 20, 36, 28, 20, 42, "trim")
d.box(24, 17, 36, 26, 18, 36, GLASS)
way(25, 42, 15, "south", 1)
d.box(23, 15, 41, 27, 15, 41, "polished_andesite")


def bench(x1, z1, x2, z2, y, things, top="smooth_quartz", under="light_gray_concrete"):
    """A laboratory bench with a list of things on it, repeated; None leaves a gap."""
    i = 0
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, y, z, under if (x + z) % 4 == 0 else top)
            thing = things[i % len(things)]
            if thing:
                d.set(x, y + 1, z, thing)
            i += 1


FLASKS = ["brewing_stand", candle("lime", 3), None, candle("light_blue", 2), "white_carpet", candle("red", 1), None, candle("purple", 4), "light_weighted_pressure_plate"]


def hood(x1, x2, z, y, facing):
    """A fume cupboard against the wall."""
    dz = SIDES[facing][1]
    for x in range(x1, x2 + 1):
        d.set(x, y, z, "smooth_quartz")
        d.set(x, y + 1, z, ("brewing_stand", candle("green", 2), "cauldron")[x % 3])
        d.set(x, y + 3, z, "iron_block")
    d.set(x1, y + 1, z, "glass")
    d.set(x2, y + 1, z, "glass")
    d.box(x1, y + 2, z, x2, y + 2, z, "glass")


# ---- Ground floor, west: teaching laboratory; the store with everything that should not be next to each other
line(5, 37, 13, 52, 0, 5, WHITE, "lime_terracotta")
inlay(5, 37, 13, 52, 0, "light_gray_concrete", "green_terracotta")
partition(5, 53, 13, 53, 0, 5, WHITE)
for z in (40, 43, 46, 49):
    bench(7, z, 11, z, 1, FLASKS[z % 5:] + FLASKS[:z % 5])
    d.set(9, 1, z, "water_cauldron[level=2]")
    d.clear(9, 2, z, 9, 2, z)
    for x in (8, 10):
        d.set(x, 1, z + 1, "white_wool_slab[type=bottom]")
hood(7, 11, 37, 1, "south")
for z in (41, 47):
    lamp(9, z, 0)
way(14, 48, 0, "west", 1)
way(14, 39, 0, "west", 1, open=True)
d.box(5, 1, 52, 8, 3, 52, mixed("lime_shulker_box", "barrel[facing=north]", "white_shulker_box", "chiseled_bookshelf[facing=north]"))
line(5, 54, 13, 63, 0, 5, "yellow_terracotta", BLACK)
inlay(5, 54, 13, 63, 0, "smooth_stone", "yellow_concrete")
for z in (56, 59, 62):
    d.box(6, 1, z, 10, 3, z, mixed("barrel[facing=up]", "red_concrete", "yellow_shulker_box", "iron_block", "barrel[facing=south]", "lime_shulker_box", "blue_concrete"))
d.loot(12, 1, 54, "medical", "south")
lamp(9, 60, 0)
way(14, 57, 0, "west", 1)

# ---- Foyer, with a pendulum over a star
line(19, 43, 28, 49, 0, 5, "blue_concrete", "blue_concrete")
partition(19, 50, 28, 50, 0, 10, WHITE)
d.clear(19, 5, 44, 28, 5, 49)
d.box(19, 5, 43, 28, 5, 43, "trim")
d.clear(18, 1, 45, 18, 3, 47)
inlay(19, 43, 28, 49, 0, "polished_andesite", QUARTZ)
disc(24, 46, 2.4, 0, "yellow_concrete")
disc(24, 46, 1.5, 0, "blue_concrete")
d.box(24, 3, 46, 24, 9, 46, "iron_chain[axis=y]")
d.set(24, 2, 46, "gold_block")
for x, z in ((22, 45), (22, 47), (26, 45), (26, 47)):
    d.set(x, 1, z, POST)
d.box(29, 1, 44, 29, 4, 48, GLASS)
way(29, 46, 0, "west", 2)
d.box(30, 4, 43, 32, 4, 49, "trim")
for z in (43, 49):
    d.box(32, 1, z, 32, 3, z, "accent")
d.box(20, 1, 49, 21, 1, 49, stairs("yellow_wool", "south"))
d.set(27, 1, 43, "lectern[facing=south]")

# ---- The theatre: a drum pushed into the side of the block
TCX, TCZ, TR = 29.5, 60, 12.5


def tr(x, z):
    return math.hypot(x - TCX, z - TCZ)


for x in range(29, 43):
    for z in range(47, 74):
        r = tr(x, z)
        if r <= TR and z >= 48:
            if x >= 30:
                d.set(x, 0, z, "wood")
                if r > TR - 1:
                    d.box(x, 1, z, x, 11, z, "wall")
                    d.set(x, 1, z, "foundation")
                    turn = round(math.degrees(math.atan2(z - TCZ, x - TCX)) / 15)
                    if abs(math.degrees(math.atan2(z - TCZ, x - TCX)) - 15 * turn) < 3.4:
                        d.box(x, 2, z, x, 11, z, "accent")
                    else:
                        d.box(x, 7, z, x, 9, z, GLASS)
                else:
                    d.set(x, 11, z, "flat_roof")
                if TR - 1 < r:
                    d.set(x, 12, z, "trim")
        elif r <= TR + 1 and x >= 31 and d.get(x, 6, z) is None:
            d.set(x, 6, z, slab("trim", True))
            d.set(x, 11, z, slab("trim", True))
for x in range(30, 43):                                                # A low dome of ribs with an eye of glass
    for z in range(50, 71):
        r = math.hypot(x - 35, z - TCZ)
        if r <= 4.6:
            d.set(x, 11, z, None)
            d.clear(x, 11, z, x, 11, z)
            h = 12 + int(math.sqrt(max(0, 5.2 ** 2 - r * r)) * 0.6)
            d.set(x, h, z, "trim" if x == 35 or z == 60 or r > 3.7 else "glass")
            if r > 3.7:
                d.box(x, 11, z, x, h, z, "trim")
d.clear(24, 1, 51, 30, 9, 69)
d.box(24, 0, 51, 29, 0, 69, "dark_oak_planks")
d.box(29, 1, 48, 29, 14, 50, "wall")
d.box(29, 10, 51, 29, 10, 69, "trim")
for x in range(30, 42):
    for z in range(49, 72):
        r = tr(x, z)
        if r > TR - 1:
            continue
        band = int((r - 3.4) // 1)
        if r < 3.4:
            d.set(x, 0, z, "dark_oak_planks")
            continue
        level = min(3, band // 2)
        d.box(x, 1, z, x, level, z, "wood") if level else None
        turn = math.degrees(math.atan2(z - TCZ, x - TCX))
        side = "east" if abs(turn) < 45 else "south" if turn > 0 else "north"
        if abs(abs(turn) - 32) * math.pi / 180 * r < 0.8:              # Two aisles
            if band % 2 and level < 3:
                d.set(x, level + 1, z, slab("wood"))
        elif band % 2 == 0 and band < 8:
            d.set(x, level + 1, z, stairs("wood", opposite(side), True))
            if (x * 5 + z * 3) % 7 == 0:
                d.set(x, level + 2, z, "white_carpet")
        elif band < 8:
            d.set(x, level + 1, z, stairs("orange_wool", side))
for i, row in enumerate(("a................n", "ab..........cccdnn", "ab..........cccddn", "abttttttttttccccdn", "abttttttttttcccddn", "abttttttttttccccdn", "abttttttttttc.....")):
    for k, c in enumerate(row):                                        # The table of the elements, the whole width of the wall
        d.set(24, 9 - i, 69 - k, {"a": "red_concrete", "b": "orange_concrete", "t": "light_blue_concrete", "c": "lime_concrete", "d": "yellow_concrete", "n": "purple_concrete", ".": BLACK}[c])
d.box(24, 1, 52, 24, 2, 69, "dark_oak_planks")
bench(27, 57, 27, 63, 1, ["brewing_stand", None, "glass", candle("light_blue", 4), "lightning_rod[facing=up]", None, candle("lime", 2)], "dark_oak_planks", "dark_oak_planks")
d.set(28, 1, 54, "lectern[facing=east]")
way(24, 52, 0, "west", 1)
way(24, 68, 0, "west", 1)
for z in (55, 65):
    hanging(27, z, 10, 1)
# Behind the stage: where the demonstrations are made ready
line(19, 51, 23, 69, 0, 5, "light_gray_concrete", GREY)
d.box(23, 1, 51, 23, 4, 69, lambda x, y, z: WHITE if d.get(x, y, z) is None and z not in (52, 68) else None)
d.clear(23, 1, 52, 23, 2, 52)
d.clear(23, 1, 68, 23, 2, 68)
way(18, 60, 0, "east", 1)
bench(20, 55, 20, 58, 1, ["wither_skeleton_skull[rotation=4]", None, candle("orange", 2), "grindstone[face=floor,facing=east]"])
for z, c in ((63, "blue"), (64, "red"), (65, "lime")):                  # Gas bottles
    d.box(19, 1, z, 19, 2, z, c + "_concrete")
    d.set(19, 3, z, "lever[face=floor,facing=east,powered=false]")
d.loot(22, 1, 69, "office", "north")
lamp(21, 61, 0)

# ---- First floor, west: fish, frogs and what grows under lamps
line(5, 37, 13, 52, 5, 10, "light_blue_concrete", "blue_terracotta")
inlay(5, 37, 13, 52, 5, "white_concrete", "blue_terracotta")
partition(5, 53, 13, 53, 5, 10, WHITE)
for z in (39, 44, 49):                                                 # Tanks
    d.box(6, 6, z, 10, 6, z + 1, "smooth_quartz")
    for x in range(6, 11):
        for k in (0, 1):
            d.set(x, 7, z + k, "water")
        d.set(x, 7, z - 1, None) if d.get(x, 7, z - 1) is None else None
    for x in (6, 10):
        d.box(x, 7, z, x, 7, z + 1, "glass")
    d.box(7, 6, z, 9, 6, z + 1, ("sand", "mud", "moss_block")[(z - 39) // 5])
    d.box(7, 7, z, 9, 7, z + 1, "water")
    for x in range(7, 10):
        d.set(x, 7, z - 1, "glass_pane")
        d.set(x, 7, z + 2, "glass_pane")
        d.set(x, 6, z - 1, "smooth_quartz_slab[type=top]")
        d.set(x, 6, z + 2, "smooth_quartz_slab[type=top]")
d.set(8, 8, 45, "lily_pad")
way(14, 41, 5, "west", 1)
way(14, 51, 5, "west", 1)
d.loot(13, 6, 46, "medical", "west")
line(5, 54, 13, 63, 5, 10, "magenta_terracotta", BLACK)
inlay(5, 54, 13, 63, 5, "smooth_stone")
for z in (55, 58, 61):
    d.box(6, 6, z, 11, 6, z + 1, "dark_oak_planks")
    d.box(6, 6, z, 11, 6, z, "podzol")
    d.box(7, 6, z, 10, 6, z, "farmland")
    for x in range(6, 12):
        d.set(x, 7, z, ("torchflower", "wheat[age=7]", "fern", "red_mushroom", "wheat[age=4]", "torchflower")[(x + z) % 6] if 7 <= x <= 10 else "fern")
        if (x + z) % 6 == 3 and 7 <= x <= 10:
            d.set(x, 6, z, "mycelium")
        elif 7 <= x <= 10 and (x + z) % 6 in (0, 2, 5):
            d.set(x, 6, z, "podzol")
    d.box(6, 9, z, 11, 9, z, LAMP)
way(14, 57, 5, "west", 1)

# ---- First floor, east: machines that hummed; the glass room where everyone wore a suit
line(19, 43, 28, 49, 5, 10, "blue_concrete", "blue_concrete")
d.box(19, 6, 43, 28, 6, 43, GLASS)
d.clear(18, 6, 45, 18, 8, 46)
d.box(18, 6, 45, 18, 6, 46, GLASS)
line(19, 51, 23, 69, 5, 10, "light_gray_concrete", GREY)
d.box(23, 6, 51, 23, 9, 69, lambda x, y, z: WHITE if d.get(x, y, z) is None else None)
d.box(23, 7, 58, 23, 8, 62, "glass")                                   # Projection room for the theatre
d.box(24, 7, 58, 24, 8, 62, None)
d.set(22, 6, 60, "wood")
d.set(22, 7, 60, "dispenser[facing=east]")
way(18, 54, 5, "east", 1)
way(18, 64, 5, "east", 1)
partition(19, 57, 22, 57, 5, 10, WHITE)
partition(19, 63, 22, 63, 5, 10, WHITE)
d.clear(20, 6, 57, 20, 7, 57)
d.clear(20, 6, 63, 20, 7, 63)
for z in (52, 53, 55, 56):                                             # The computer, all of it
    d.box(20, 6, z, 21, 8, z, lambda x, y, z: ("iron_block", "observer[facing=west]", BLACK, "copper_grate")[(y + z) % 4]) if z in (52, 56) else None
desk(19, 66, 19, 68, 6, "east")
screen(19, 7, 67, "east")
seat(20, 6, 67, "west", "gray_wool")
d.loot(22, 6, 69, "office", "north")
lamp(21, 60, 5)
lamp(21, 67, 5)

# ---- Second floor, west: the big machine. It worked once, for a third of a second
line(5, 48, 13, 63, 10, 15, "gray_concrete", BLACK)
inlay(5, 48, 13, 63, 10, "gray_concrete", "yellow_concrete")
partition(5, 47, 13, 47, 10, 15, "gray_concrete")
for y in range(11, 16):                                                # A standing ring with cables to it
    for z in range(53, 59):
        r = math.hypot(z - 55.5, (y - 13) * 1.1)
        if 1.9 < r <= 3.1:
            d.set(9, y, z, "crying_obsidian" if (y + z) % 3 == 0 else "copper_block")
for x in (7, 8, 10, 11):
    d.set(x, 11, 53, "polished_deepslate")
    d.set(x, 11, 58, "polished_deepslate")
    d.set(x, 12, 53, "lightning_rod[facing=up]")
    d.set(x, 12, 58, "lightning_rod[facing=up]")
d.box(9, 10, 54, 9, 10, 57, "obsidian")
for z in range(48, 53):
    d.set(9, 10, z, "copper_block")
d.box(6, 11, 60, 11, 11, 60, stairs("gray_concrete", "south", True))
for x in (6, 8, 10):
    screen(x, 12, 60, "north")
    d.set(x + 1, 12, 60, ("repeater[facing=north]", "comparator[facing=north]", "white_carpet")[(x // 2) % 3])
seat(8, 11, 61, "north", "black_wool")
d.set(10, 11, 62, "white_wool_slab[type=bottom]")
for x in range(7, 11):                                                 # Whatever came through left a scorch on the floor
    d.set(x, 10, 57 if x < 9 else 54, BLACK)
d.loot(5, 11, 62, "treasure", "east")
for x in (6, 12):
    lamp(x, 51, 10)
way(14, 50, 10, "west", 1)
way(14, 61, 10, "west", 1, open=True)
line(5, 37, 13, 46, 10, 15, WHITE, "wood")                              # Under the telescope: charts, a brass model of the planets
inlay(5, 37, 13, 46, 10, "blue_wool", "dark_oak_planks")
d.box(9, 11, 41, 9, 12, 41, "dark_oak_fence")
d.set(9, 13, 41, "gold_block")
for dx, dz, b in ((2, 0, "blue_concrete_slab[type=bottom]"), (0, -2, "red_concrete_slab[type=bottom]"), (-3, 0, "orange_concrete_slab[type=bottom]"), (0, 3, "white_concrete_slab[type=bottom]")):
    for i in range(1, max(abs(dx), abs(dz))):
        d.set(9 + (dx > 0) * i - (dx < 0) * i, 13, 41 + (dz > 0) * i - (dz < 0) * i, "lightning_rod[facing=%s]" % ("east" if dx else "south"))
    d.set(9 + dx, 13, 41 + dz, b)
way(14, 40, 10, "west", 1)

# ---- Second floor, east: three professors. One tidy, one drowned in paper, one who shut himself in
for z in (52, 61):
    partition(19, z, 28, z, 10, 15, WHITE)
for i, (z1, z2) in enumerate(((43, 51), (53, 60), (62, 69))):
    line(19, z1, 28, z2, 10, 15, ("light_gray_terracotta", "lime_terracotta", "light_blue_terracotta")[i], "wood", 2)
    inlay(19, z1, 28, z2, 10, "dark_oak_planks", ("red_wool", "green_wool", "blue_wool")[i])
    way(18, (47, 56, 65)[i], 10, "east", 1)
    m = (z1 + z2) // 2
    desk(25, m - 1, 25, m + 1, 11, "west", "dark_oak")
    seat(26, 11, m, "west", ("red_wool", "green_wool", "blue_wool")[i])
    screen(25, 12, m + 1, "east")
    d.set(25, 12, m - 1, "white_carpet")
    d.box(20, 11, z1, 24, 13, z1, "bookshelf") if i else None
    lamp(23, m, 10)
for x in range(20, 25):                                                # Blackboard of the first
    d.box(x, 12, 43, x, 13, 43, "green_terracotta") if d.get(x, 12, 42) else None
for x, z, h in ((21, 55, 3), (22, 58, 2), (24, 55, 1), (27, 59, 2), (20, 59, 1), (23, 54, 2)):
    d.box(x, 11, z, x, 10 + h, z, "bookshelf")
    d.set(x, 11 + h, z, "white_carpet")
d.box(20, 11, 64, 20, 12, 64, "bookshelf")                             # The barricade, with a crawling space
d.box(20, 11, 66, 20, 12, 66, "dark_oak_planks")
d.bed(27, 11, 64, "south", "blue")
d.set(27, 11, 68, "campfire[facing=north,lit=false]")
for z in (63, 66):
    d.set(23, 11, z, candle("white", 4))
d.box(22, 11, 69, 24, 11, 69, "barrel[facing=up]") if d.get(23, 11, 70) == "wall" else None
d.loot(28, 11, 62, "home", "south")
for level in (5, 10, 15):                                              # Not over the stairs
    ceiling(5, 37, 22, 63, level, WHITE)
    ceiling(23, 42, 28, 69, level, WHITE)
    ceiling(10, 64, 22, 69, level, WHITE)

# ---- The observatory on the corner of the roof
OX, OZ = 10, 42
d.box(5, 15, 37, 15, 15, 47, "paving")
for x in range(3, 18):
    for z in range(35, 50):
        r = math.hypot(x - OX, z - OZ)
        if 4.6 < r <= 5.6:
            d.box(x, 16, z, x, 19, z, "accent" if (x == OX or z == OZ) else "wall")
            d.set(x, 20, z, "trim")
        elif 5.6 < r <= 6.5 and 4 <= x and 36 <= z:
            d.set(x, 20, z, slab("trim", True))
for h in range(0, 7):
    outer, above = 5.7 * math.sqrt(1 - (h / 6.4) ** 2), 5.7 * math.sqrt(max(0, 1 - ((h + 1) / 6.4) ** 2))
    for x in range(4, 17):
        for z in range(36, 49):
            r = math.hypot(x - OX, z - OZ)
            if r <= outer and (r > outer - 1.05 or r > above - 0.35):
                slit = x == OX and z >= OZ - 1 or x == OX + 1 and z >= OZ - 1
                if not slit:
                    d.set(x, 21 + h, z, "roof" if (x - OX) % 3 or r < 2 else "trim")
d.clear(OX + 5, 16, OZ, OX + 5, 17, OZ)
d.door(OX + 5, 16, OZ, "west")
d.box(OX, 16, OZ - 1, OX, 18, OZ - 1, "polished_deepslate")             # The great telescope, still pointed at something
d.set(OX, 19, OZ - 1, "iron_block")
for i in range(6):
    d.set(OX, 18 + i, OZ - 2 + i, "copper_block" if i not in (0, 5) else "waxed_cut_copper")
    if i < 5:
        d.set(OX, 19 + i, OZ - 2 + i, "waxed_cut_copper_stairs[facing=south,half=bottom]")
d.set(OX, 17, OZ - 3, "lightning_rod[facing=north]")
d.set(OX - 1, 16, OZ - 3, stairs("wood", "south"))
d.set(OX - 3, 16, OZ + 1, "cartography_table")
d.set(OX - 3, 17, OZ + 1, candle("red", 1))
d.loot(OX + 2, 16, OZ - 3, "books", "south")
# Plant on the roof
for z in (52, 57):
    d.box(20, 16, z, 25, 17, z + 2, "iron_block")
    d.box(20, 18, z, 25, 18, z + 2, "iron_trapdoor[facing=north,half=bottom,open=false]")
    d.box(19, 16, z + 1, 19, 16, z + 1, "copper_grate")
for x in (7, 10):
    d.box(x, 16, 55, x, 18, 55, "trim")
    d.set(x, 19, 55, "copper_grate")
for z in range(58, 68, 3):                                             # Sun panels
    for x in range(6, 14):
        d.set(x, 16, z, "daylight_detector[inverted=true]")
d.box(17, 16, 66, 17, 24, 66, POST)
for y in (20, 23):
    d.box(15, y, 66, 19, y, 66, "iron_chain[axis=x]")
    d.set(17, y, 66, "iron_block")

# ================================================================================================ The engineers' hangar

EX1, EX2, EZ1, EZ2 = 90, 115, 50, 80
EC, ER = 102.5, 13                                                     # The arch: its middle and radius, on walls five high


def vault(x):
    return 5 + int(math.sqrt(max(0, (ER + 0.2) ** 2 - (x - EC) ** 2)))


d.box(EX1, 0, EZ1, EX2, 0, EZ2, "foundation")
d.box(EX1 + 1, 0, EZ1 + 1, EX2 - 1, 0, EZ2 - 1, lambda x, y, z: "yellow_concrete" if x in (97, 108) else "smooth_stone")
d.walls(EX1, 1, EZ1, EX2, 5, EZ2, "wall")
d.walls(EX1, 1, EZ1, EX2, 1, EZ2, "foundation")
for x in range(EX1 - 1, EX2 + 2):
    y = vault(min(max(x, EX1), EX2)) if EX1 <= x <= EX2 else 5
    beyond = vault(x + 1 if x > EC else x - 1) if EX1 < x < EX2 else 5
    for z in range(EZ1 - 1, EZ2 + 2):
        rib = (z - EZ1) % 6 == 0
        light = abs(x - EC) < 3 and not rib and EZ1 < z < EZ2
        for h in range(min(y, beyond + 1), y + 1):
            d.set(x, h, z, "accent" if rib else "glass" if light else "roof")
        if rib and EX1 < x < EX2 and abs(x - EC) > 1:
            d.set(x, min(y, beyond + 1) - 1, z, "trim")
    if EX1 <= x <= EX2:
        for z in (EZ1, EZ2):                                           # Glazed ends
            for h in range(6, y):
                d.set(x, h, z, "trim" if (x - EX1) % 5 == 0 or h % 4 == 1 else GLASS)
for z in range(EZ1, EZ2 + 1, 6):
    for side, plane in (("west", EX1), ("east", EX2)):
        pier(side, plane, z, 1, 4)
        if z < EZ2:
            window(side, plane, z + 2, z + 4, 2, 4, arch=False)
d.clear(97, 1, EZ1, 108, 8, EZ1)                                       # Doors for something large, one leaf rolled back
d.box(96, 9, EZ1, 109, 9, EZ1, "trim")
d.box(96, 1, EZ1, 96, 9, EZ1, "trim")
d.box(109, 1, EZ1, 109, 9, EZ1, "trim")
d.box(103, 1, EZ1, 108, 8, EZ1, lambda x, y, z: "blue_concrete" if y % 3 else "light_gray_concrete")
d.box(97, 0, 46, 108, 0, EZ1, "road")
way(102, EZ2, 0, "north", 2)
d.box(101, 1, EZ2 + 1, 101, 4, EZ2 + 1, "accent")
d.box(104, 1, EZ2 + 1, 104, 4, EZ2 + 1, "accent")
d.box(100, 5, EZ2 + 1, 105, 5, EZ2 + 2, "trim")


def rocket(cx, y, z0, z1):
    """A sounding rocket lying on its trolley, nose to the north."""
    for z in range(z0 + 4, z1 + 1):
        body = "red_concrete" if (z - z0) in (6, 13, 14) else WHITE
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) == 2:
                    d.set(cx + dx, y + dy, z, "white_concrete_stairs[facing=%s,half=%s]" % ("east" if dx < 0 else "west", "bottom" if dy > 0 else "top") if body == WHITE else body)
                else:
                    d.set(cx + dx, y + dy, z, body)
    for i, z in enumerate((z0 + 3, z0 + 2)):
        d.set(cx, y, z, "red_concrete")
        if i == 0:
            for dx in (-1, 1):
                d.set(cx + dx, y, z, "red_concrete_stairs[facing=%s,half=bottom]" % ("east" if dx < 0 else "west"))
            d.set(cx, y + 1, z, "red_concrete_stairs[facing=south,half=bottom]")
            d.set(cx, y - 1, z, "red_concrete_stairs[facing=south,half=top]")
    d.set(cx, y, z0 + 1, "lightning_rod[facing=north]")
    d.box(cx - 1, y, z0 + 9, cx - 1, y, z0 + 11, "glass")               # A hatch is off; the inside shows
    d.box(cx, y, z0 + 9, cx, y, z0 + 11, "copper_grate")
    d.set(cx - 1, y, z0 + 10, None)
    d.clear(cx - 1, y, z0 + 10, cx - 1, y, z0 + 10)
    for dx, dy in ((-2, 0), (2, 0), (0, 2)):                           # Fins
        for z in range(z1 - 3, z1 + 1):
            d.set(cx + dx, y + dy, z, "red_concrete")
        d.set(cx + dx + (dx > 0) - (dx < 0), y + dy + (dy > 0), z1, "red_concrete")
        d.set(cx + dx + (dx > 0) - (dx < 0), y + dy + (dy > 0), z1 - 1, "red_concrete")
    d.box(cx - 1, y - 1, z1 + 1, cx + 1, y + 1, z1 + 1, "polished_basalt[axis=z]")
    d.box(cx, y, z1 + 1, cx, y, z1 + 1, BLACK)
    for z in (z0 + 6, z0 + 12, z1 - 4):                                # Cradles
        d.box(cx - 2, y - 2, z, cx + 2, y - 2, z, "yellow_concrete")
        for dx in (-2, 2):
            d.box(cx + dx, 1, z, cx + dx, y - 1, z, "yellow_concrete")
    d.box(cx - 1, 1, z0 + 5, cx - 1, 1, z1 - 3, "rail[shape=north_south]")
    d.box(cx + 1, 1, z0 + 5, cx + 1, 1, z1 - 3, "rail[shape=north_south]")


rocket(102, 4, 54, 74)
# The crane that would have lifted it
for x in (93, 112):
    d.box(x, 10, EZ1 + 1, x, 10, EZ2 - 1, "yellow_concrete")
for z in (58, 59):
    d.box(94, 11, z, 111, 11, z, "yellow_concrete")
d.box(101, 12, 58, 103, 12, 59, DARK)
d.box(102, 7, 58, 102, 10, 58, "iron_chain[axis=y]")
# West side: the wind tunnel, with half a car in front of it
for z in range(56, 72):
    for x in range(91, 96):
        for y in range(1, 6):
            q = max(abs(x - 93), abs(y - 3))
            if q == 2 and not (x in (91, 95) and y in (1, 5)):
                d.set(x, y, z, "glass" if x == 95 and 62 <= z <= 67 and y in (2, 3, 4) else GREY if z % 5 else "iron_block")
d.box(92, 2, 57, 94, 4, 57, "iron_trapdoor[facing=north,half=bottom,open=true]")
d.set(93, 3, 57, "iron_block")
d.set(93, 2, 64, "smooth_quartz_slab[type=bottom]")
d.set(93, 2, 65, "light_blue_concrete_slab[type=bottom]")
d.box(97, 1, 63, 97, 1, 66, stairs("gray_concrete", "east", True))
screen(97, 2, 64, "west")
seat(98, 1, 64, "west", "gray_wool")
for z in range(74, 79):                                                # The solar car
    d.box(93, 1, z, 95, 1, z, BLACK if z in (74, 78) else "light_blue_concrete")
    d.box(93, 2, z, 95, 2, z, "daylight_detector[inverted=true]" if z != 77 else "light_blue_stained_glass")
# East side: workshops, and the drawing office above them
d.box(109, 5, 52, 114, 5, 78, "wood")
d.box(108, 5, 52, 108, 5, 78, "trim")
d.box(108, 6, 52, 108, 6, 78, BARS)
for z in range(52, 79, 6):
    d.box(108, 1, z, 108, 4, z, "trim")
for z in (60, 69):
    d.box(110, 1, z, 114, 4, z, WHITE)
for x, z, b in ((114, 54, "blast_furnace[facing=west]"), (114, 55, "anvil[facing=east]"), (114, 56, "smithing_table"), (114, 57, "stonecutter[facing=west]"), (114, 58, "grindstone[face=floor,facing=west]"), (111, 56, "crafting_table"), (111, 55, "wood")):
    d.set(x, 1, z, b)
d.box(110, 1, 53, 111, 3, 53, mixed("iron_block", "copper_block", "barrel[facing=south]", "iron_block"))
d.loot(114, 1, 59, "tools", "west")
d.box(111, 1, 64, 112, 1, 66, "smooth_stone")                          # An engine in pieces, behind bars of thick glass
d.box(111, 2, 64, 111, 2, 66, "polished_basalt[axis=z]")
d.set(112, 2, 65, "copper_block")
d.set(112, 2, 64, "copper_grate")
d.box(109, 1, 61, 109, 3, 65, "glass")
d.box(114, 1, 62, 114, 3, 63, "red_concrete")
d.loot(114, 1, 68, "warehouse", "west")
for i, z in enumerate((71, 73, 75, 77)):                               # Robots that played football
    d.set(112, 1, z, ("orange_concrete", "blue_concrete", "blue_concrete", "orange_concrete")[i])
    d.set(112, 2, z, "observer[facing=west]")
    d.set(112, 3, z, "lightning_rod[facing=up]") if i % 2 else None
d.flight(107, 1, 79, "east", 5, 1, "trim", "trim")
d.box(109, 5, 79, 114, 5, 79, "wood")
d.clear(107, 2, 79, 110, 8, 79)
d.flight(107, 1, 79, "east", 5, 1, "trim", "trim")
d.clear(108, 6, 78, 108, 6, 78)
d.set(108, 6, 78, BARS)
for z in (54, 58, 62, 66, 70):
    d.box(112, 6, z, 113, 6, z, stairs("birch", "west", True))
    d.set(112, 7, z, "white_carpet")
    d.set(113, 7, z, "white_carpet" if z % 4 else candle("blue", 1))
    seat(111, 6, z, "east", "blue_wool")
for z in (56, 64):
    d.set(114, 6, z, "bookshelf")
d.loot(113, 6, 76, "office", "west")
d.box(109, 6, 73, 109, 7, 75, WHITE)
for z in (55, 65, 75):
    lamp(111, z, 0)
    for x in (99, 106):
        hanging(x, z, vault(x) - (1 if (z - EZ1) % 6 == 0 else 0), 2)

# ================================================================================================ The students' union, and the studios on top of it

UX1, UX2, UZ1, UZ2 = 90, 115, 86, 111
mass(UX1, UZ1, UX2, UZ2, 11, (0, 6), None)
for side, plane, a1, a2 in (("west", UX1, UZ1, UZ2), ("east", UX2, UZ1, UZ2)):
    for a in range(a1, a2 + 1, 5):
        pier(side, plane, a, 1, 10)
    for a in range(a1 + 1, a2, 5):
        window(side, plane, a, a + 3, 7, 10, arch=False, bars=())
        if side == "east" or a in (87, 107):
            window(side, plane, a, a + 3, 2, 4, arch=False)
    course(side, plane, a1, a2, 6, "trim")
    course(side, plane, a1, a2, 11, "trim")
put = pen("south", UZ2)
for a in range(UX1, UX2 + 1):
    col = (a - UX1) % 5 == 0
    if col:
        d.box(a, 1, UZ2 + 1, a, 11, UZ2 + 1, "accent")
    else:
        d.box(a, 1, UZ2, a, 4, UZ2, GLASS)
        d.box(a, 7, UZ2, a, 10, UZ2, GLASS)
        d.box(a, 5, UZ2 + 1, a, 5, UZ2 + 2, ("orange_wool_slab" if a % 2 else "white_wool_slab") + "[type=bottom]")
        d.set(a, 6, UZ2 + 1, "trim")
    d.set(a, 11, UZ2 + 1, "trim")
    if not (a - UX1) % 5 == 0:
        window("north", UZ1, a, a, 7, 10, arch=False)
for a in range(UX1, UX2 + 1, 5):
    pier("north", UZ1, a, 1, 10)
course("north", UZ1, UX1, UX2, 6, "trim")
course("north", UZ1, UX1, UX2, 11, "trim")
for tooth in range(5):                                                 # A roof like a saw: glass to the north, tiles to the south
    z0 = UZ1 + tooth * 5
    last = 5 if tooth == 4 else 4
    for x in range(UX1 - 1, UX2 + 2):
        gable = x in (UX1, UX2)
        d.set(x, 12, z0, "trim")
        for y in (13, 14, 15):
            d.set(x, y, z0, "trim" if (x - UX1) % 5 == 0 or not UX1 <= x <= UX2 else GLASS)
        d.set(x, 16, z0, "roof")
        d.set(x, 17, z0, slab("roof"))
        for i in range(last + 1):
            y = 16 - i
            d.set(x, y, z0 + i, stairs("roof", "north")) if i else None
            if gable and i:
                d.box(x, 12, z0 + i, x, y - 1, z0 + i, "wall") if y > 12 else None
    d.set(UX1 - 1, 12, z0, "trim")
# A wall for whoever had a brush and a ladder: a whale over the rooftops
MURAL = ("bbbbbbbbbbbbbb", "bbbwwwwbbbbbyb", "bbwwwwwwwbbbbb", "bwkwwwwwwwwbwb", "bbwwwwwwwbbwwb", "roorroyrooyrro")
INK = {"b": "blue_concrete", "w": "light_blue_concrete", "k": BLACK, "y": "yellow_concrete", "r": "red_concrete", "o": "orange_concrete"}
for i, letters in enumerate(MURAL):
    for k, c in enumerate(letters):
        z = 92 + k
        if i < 5:
            d.set(UX1, 5 - i, z, INK[c]) if z not in (98, 99) or i < 2 else None
way(UX1, 98, 0, "east", 2)
way(105, UZ2, 0, "north", 2)
way(94, UZ2, 0, "north", 2)

# ---- The bar
partition(103, 87, 103, 110, 0, 6, "dark_oak_planks")
partition(91, 105, 102, 105, 0, 6, "dark_oak_planks")
inlay(91, 87, 102, 104, 0, "dark_oak_planks", "red_terracotta")
line(91, 87, 102, 104, 0, 6, "red_terracotta", "dark_oak_planks", 2)
d.box(92, 1, 89, 97, 1, 89, stairs("dark_oak", "south", True))
d.set(97, 1, 88, stairs("dark_oak", "west", True))
for x in range(92, 97):
    d.set(x, 1, 87, "barrel[facing=south]")
    d.set(x, 2, 87, candle(("green", "brown", "white", "red", "light_blue")[x - 92], 1 + x % 4))
    d.set(x, 3, 87, "dark_oak_slab[type=bottom]")
    d.set(x, 4, 87, candle(("yellow", "green", "purple", "brown", "orange")[x - 92], 1 + x % 3))
for x in (92, 94, 96):
    d.set(x, 1, 91, "dark_oak_slab[type=bottom]")
for x, b in ((93, candle("brown", 1)), (95, "light_weighted_pressure_plate"), (96, candle("yellow", 2))):
    d.set(x, 2, 89, b)
d.loot(98, 1, 87, "kitchen", "south")
d.box(98, 1, 101, 102, 1, 104, "dark_oak_planks")                       # The stage; the drums are still there
d.set(99, 2, 103, "note_block")
d.set(101, 2, 103, "red_wool")
d.set(102, 2, 102, "jukebox")
d.set(100, 2, 104, "white_wool")
d.set(100, 2, 101, "lightning_rod[facing=up]")
d.box(98, 2, 104, 98, 3, 104, BLACK)
d.box(102, 2, 104, 102, 3, 104, BLACK)
d.set(97, 1, 102, "dark_oak_slab[type=bottom]")
for x in range(93, 97):                                                # Pool, darts, corners to sit in
    for z in range(101, 104):
        d.set(x, 1, z, "green_wool" if x in (94, 95) and z == 102 else "green_wool")
d.set(94, 2, 102, candle("red", 3))
d.set(95, 2, 101, candle("white", 1))
d.set(102, 3, 93, "target")
d.set(102, 3, 96, "target")
for z in (93, 96):
    table(93, 1, z)
    seat(92, 1, z, "east", "red_wool")
    seat(94, 1, z, "west", "red_wool")
table(99, 1, 98)
for x, z in ((94, 94), (99, 90), (99, 98)):
    hanging(x, z, 6, 1)
hanging(94, 102, 6, 1)
hanging(95, 102, 6, 1)

# ---- The shop, the canteen
inlay(91, 106, 102, 110, 0, "birch_planks")
line(91, 106, 102, 110, 0, 6, WHITE, "orange_concrete")
for x in (96, 99):
    d.box(x, 1, 107, x + 1, 2, 109, mixed("bookshelf", "barrel[facing=up]", "orange_shulker_box", "bookshelf", "white_shulker_box"))
desk(92, 106, 92, 108, 1, "east")
screen(92, 2, 107, "east")
d.loot(91, 1, 110, "shop", "north") if d.get(91, 1, 110) is None else d.loot(92, 1, 110, "shop", "north")
way(103, 108, 0, "east", 1, open=True)
lamp(98, 106, 0, 5)
cage_stair(104, 87, "south", (0, 6), flip=False, material="polished_andesite", core=GREY, shaft=BARS)
chequer(104, 92, 114, 110, 0, "orange_terracotta", WHITE)
line(104, 92, 114, 110, 0, 6, "yellow_concrete", "orange_concrete")
way(103, 99, 0, "east", 2, open=True)
partition(110, 87, 110, 92, 0, 6, WHITE)
partition(111, 93, 114, 93, 0, 6, WHITE)
d.box(111, 2, 93, 113, 3, 93, None)
d.clear(111, 2, 93, 113, 3, 93)
d.clear(110, 1, 92, 110, 2, 92)
d.box(111, 1, 87, 114, 1, 87, lambda x, y, z: ("furnace[facing=south]", "smoker[facing=south]", "smooth_quartz", "blast_furnace[facing=south]")[x - 111])
d.set(114, 1, 89, "water_cauldron[level=2]")
d.set(114, 1, 90, "smooth_quartz")
d.loot(114, 1, 91, "kitchen", "west")
for z in (96, 99, 102, 105, 108):
    for x in (106, 110):
        d.box(x, 1, z, x + 2, 1, z, stairs("birch", "north", True))
        for k in (0, 2):
            if (x * 3 + z + k) % 5:
                seat(x + k, 1, z - 1, "south", ("orange_concrete", "yellow_concrete", "light_blue_concrete")[(x + z + k) % 3])
                seat(x + k, 1, z + 1, "north", ("light_blue_concrete", "orange_concrete", "yellow_concrete")[(x + z + k) % 3]) if d.get(x + k, 1, z + 1) is None else None
        if (x + z) % 4 == 0:
            d.set(x + 1, 2, z, "light_weighted_pressure_plate")
for z in (97, 105):
    lamp(109, z, 0, 5)

# ---- Studios: paint, prints, and architects
inlay(91, 87, 102, 99, 6, "wood")
partition(103, 87, 103, 99, 6, 12, WHITE)
partition(91, 100, 114, 100, 6, 12, WHITE)
d.clear(98, 7, 100, 99, 9, 100)
way(103, 91, 6, "west", 1, open=True)
partition(104, 92, 114, 92, 6, 12, WHITE)
d.clear(105, 7, 92, 106, 9, 92)
for x, z, c in ((92, 90, "red"), (95, 88, "blue"), (99, 89, "yellow"), (93, 94, "green"), (97, 95, "magenta"), (100, 97, "orange")):  # Easels
    d.set(x, 7, z, "birch_fence")
    d.set(x, 8, z, f"{c}_glazed_terracotta[facing=south]")
    seat(x, 7, z + 2, "north", "wood") if (x + z) % 2 else d.set(x + 1, 7, z + 1, candle(c, 3))
    d.set(x, 7, z + 1, f"{c}_carpet") if d.get(x, 7, z + 1) is None else None
d.box(96, 7, 91, 97, 7, 92, "white_concrete")                          # The model's plinth and what is left of a bowl of fruit
d.set(96, 8, 91, "melon")
d.set(97, 8, 92, "decorated_pot")
d.loot(102, 7, 98, "home", "west")
inlay(104, 93, 114, 99, 6, "gray_concrete")
line(104, 93, 114, 99, 6, 12, "red_concrete", BLACK)                    # The darkroom
for x in (107, 109, 111):
    d.set(x, 7, 98, "water_cauldron[level=2]")
    d.set(x + 1, 7, 98, "smooth_quartz")
d.box(106, 10, 97, 113, 10, 97, "iron_chain[axis=x]")
for x in (107, 109, 110, 112):
    d.set(x, 9, 97, "white_stained_glass_pane[east=true,north=false,south=false,west=true]")
d.set(104, 7, 95, "smithing_table")
d.set(113, 7, 94, "loom[facing=west]")
inlay(91, 101, 114, 110, 6, "birch_planks")
for x in (107, 110, 113):
    for z in (103, 107):
        d.box(x, 7, z, x, 7, z + 1, stairs("birch", "east", True))
        d.set(x, 8, z, "white_carpet")
        d.set(x, 8, z + 1, ("stone_brick_wall", "white_carpet", "birch_fence")[(x + z) % 3])
        seat(x - 1, 7, z, "east", "black_wool")
d.box(105, 7, 101, 105, 9, 101, "bookshelf")
d.loot(114, 7, 101, "office", "west")
MODEL = (92, 101, 101, 110)                                            # Where the architects' model of all this will stand; see the end


# ================================================================================================ The open-air theatre between the hangar and the court

# ================================================================================================ Student rooms: brick below, timber above, round a little court

WINGS = ((46, 4, 55, 40), (75, 4, 84, 40), (46, 4, 84, 13))            # West, east, north
for x1, z1, x2, z2 in WINGS:
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.walls(x1, 1, z1, x2, 12, z2, "wall")
for x1, z1, x2, z2 in WINGS:
    d.clear(x1 + 1, 1, z1 + 1, x2 - 1, 12, z2 - 1)
    for level in (0, 5, 10):
        d.box(x1 + 1, level, z1 + 1, x2 - 1, level, z2 - 1, "floor")


def pitch(x, z):
    """The height of the steep roof over a column, which wing it belongs to and the way it climbs; None beyond the eaves."""
    found = []
    for x1, z1, x2, z2 in WINGS:
        if x1 - 1 <= x <= x2 + 1 and z1 - 1 <= z <= z2 + 1:
            if x2 - x1 < z2 - z1:
                i, up = min((x - x1 + 1, "east"), (x2 + 1 - x, "west"))
            else:
                i, up = min((z - z1 + 1, "south"), (z2 + 1 - z, "north"))
            found.append((10 + 2 * i, up))
    return max(found) if found else None


def timber(side, plane, a1, a2, rooms, ground=()):
    """Brick on the ground floor, a timber frame above; `rooms` are the middles of the windows."""
    put = pen(side, plane)
    axis = "z" if SIDES[side][0] else "x"
    for a in range(a1, a2 + 1):
        near = min((abs(a - m) for m in rooms), default=9)
        put(a, 1, 0, "foundation")
        put(a, 5, 0, f"wood_beam[axis={axis}]")
        put(a, 5, 1, "wood_stairs[facing=%s,half=top]" % opposite(side)) if d.get(*((plane + SIDES[side][0], 5, a) if SIDES[side][0] else (a, 5, plane + SIDES[side][1]))) is None else None
        for y in range(6, 11):
            put(a, y, 0, GLASS if near <= 1 and y in (7, 8) else "wood_beam[axis=y]" if near == 3 or a in (a1, a2) else f"wood_beam[axis={axis}]" if y == 10 or y == 6 and near == 2 else "accent")
        if near <= 1:
            put(a, 6, 1, slab("wood", True))
    for m in ground or rooms:
        window(side, plane, m - 1, m + 1, 2, 3)
        for a in (m - 1, m, m + 1):
            put(a, 4, 0, "trim")


ROOMS = (13, 19, 25, 31, 37)
timber("west", 46, 4, 40, (7,) + ROOMS)
timber("east", 84, 4, 40, (7,) + ROOMS)
timber("east", 55, 14, 40, ROOMS[1:], (19, 25, 37))
timber("west", 75, 14, 40, ROOMS[1:], (19, 25, 37))
timber("north", 4, 46, 84, (49, 58, 64, 70, 81))
timber("south", 13, 56, 74, (59, 65, 71), (59, 71))
for x1, x2 in ((46, 55), (75, 84)):
    timber("south", 40, x1, x2, (x1 + 3, x1 + 6))
# The roof
for x in range(45, 86):
    for z in range(3, 42):
        top = pitch(x, z)
        if top:
            h, up = top
            wall = any(x in (x1, x2) and z1 <= z <= z2 or z in (z1, z2) and x1 <= x <= x2 for x1, z1, x2, z2 in WINGS)
            outer = not any(x1 < x < x2 and z1 < z < z2 for x1, z1, x2, z2 in WINGS)
            if wall and outer:
                gable = z in (4, 40) and up in ("east", "west") or x in (46, 84) and up in ("north", "south")
                d.box(x, 11, z, x, h, z, lambda x, y, z: ("wood_beam[axis=y]" if (x + z) % 3 == 0 else "accent") if gable else "accent")
            d.set(x, h, z, "roof")
            d.set(x, h + 1, z, stairs("roof", up))
for x, z in [(x, z) for x in (50, 51, 79, 80) for z in range(3, 42)] + [(x, z) for x in range(45, 86) for z in (8, 9)]:
    h = pitch(x, z)[0]
    if h == 20:
        d.set(x, 21, z, "roof")
        d.set(x, 22, z, slab("trim"))
for x in (50, 79):                                                     # Attic windows in the gables, and barge boards
    for z in (4, 40):
        d.box(x, 12, z, x + 1, 14, z, GLASS)
        d.box(x, 17, z, x + 1, 17, z, GLASS)
    for i in range(6):
        for xx in (x - 5 + i, x + 6 - i):
            for z in (3, 41):
                d.set(xx, 10 + 2 * i, z, "wood")
    for z in (3, 41):
        d.box(x, 22, z, x, 23, z, "wood_fence")


def dormer(side, plane, m):
    """A window under its own little roof, standing on the outer wall."""
    dx, dz = SIDES[side]
    def at(along, out):
        return (plane + dx * out, m + along) if dx else (m + along, plane + dz * out)
    low, high = ends(side)
    for back in (0, -1):
        for a in (-1, 1):
            x, z = at(a, back)
            d.box(x, 11, z, x, 14, z, "wood_beam[axis=y]") if back == 0 else d.set(x, 14, z, "wood")
            d.set(x, 15, z, stairs("roof", high if a < 0 else low))
            d.clear(x, 16, z, x, 16, z) if back == 0 else None
        x, z = at(0, back)
        d.clear(x, 11, z, x, 15, z)
        d.set(x, 15, z, "wood")
        d.set(x, 16, z, slab("roof") if back == 0 else "roof")
        if back == 0:
            d.set(x, 11, z, "accent")
            d.box(x, 12, z, x, 14, z, GLASS)
    for a in (-1, 0, 1):
        x, z = at(a, 1)
        d.set(x, 15, z, slab("roof")) if a else d.set(x, 16, z, slab("roof"))


for z in (16, 28, 34):
    dormer("west", 46, z)
    dormer("east", 84, z + 3 if z == 16 else z)
for z in (22, 31):
    dormer("east", 55, z)
    dormer("west", 75, z)
for x in (57, 65, 73):
    dormer("south", 13, x)
for x in (61, 69):
    dormer("north", 4, x)
for x, z, top in ((48, 22, 25), (52, 35, 25), (81, 14, 24), (77, 27, 26), (62, 11, 25)):  # Chimneys
    base = pitch(x, z)[0]
    d.box(x, base - 1, z, x + 1, top, z + 1, "wall")
    d.box(x, top, z, x + 1, top, z + 1, "trim")
    d.set(x, top + 1, z, "flower_pot")
    d.set(x + 1, top + 1, z + 1, "flower_pot")

# ---- Inside: a corridor along the court, five rooms a side, a stair in each corner
STAINS = ("light_blue_terracotta", "yellow_terracotta")
for w, x1, wall, hall in ((0, 47, 52, 53), (1, 79, 78, 76)):
    cage_stair(x1, 5, "south", (0, 5, 10), flip=w == 1, material="wood", core="wood_beam[axis=y]", shaft="wood_fence")
    for level in (0, 5):
        partition(wall, 5, wall, 39, level, level + 5, STAINS[w], "wood", 1)
        partition(min(x1, x1 + 4), 10, x1 + 4, 10, level, level + 5, WHITE)
        d.clear(wall, level + 1, 9, wall, level + 3, 9)
        d.box(hall, level, 5, hall + 1, level, 39, ("red_wool", "blue_wool")[w] if level else "polished_andesite")
        line(hall, 5, hall + 1, 39, level, level + 5, STAINS[w], "wood", 1)
        for z in (12, 22, 34):
            lamp(hall, z, level)
        if level:
            for z in (16, 22, 28, 34):
                partition(x1, z, x1 + 4, z, 5, 10, WHITE)
    way(hall, 40, 0, "north", 2)
    d.box(hall, 1, 42 if w > 5 else 41, hall + 1, 1, 41, None)
    d.clear(hall, 1, 41, hall + 1, 4, 41)
for x, w in ((55, "west"), (75, "east")):                               # Side doors to the court
    way(x, 31, 0, w, 1)
    for z in (30, 32):
        d.set(x + (1 if x == 55 else -1), 3, z, LAMP)
partition(55, 5, 55, 12, 0, 5, WHITE, "wood")
partition(75, 5, 75, 12, 0, 5, WHITE, "wood")
way(55, 10, 0, "west", 2, open=True)
way(75, 10, 0, "west", 2, open=True)
partition(56, 10, 74, 10, 5, 10, STAINS[0], "wood", 1)
for x in (55, 61, 67, 73):
    partition(x, 5, x, 9, 5, 10, WHITE)
d.box(55, 5, 11, 74, 5, 12, "green_wool")
d.clear(73, 6, 10, 74, 8, 10)
d.clear(55, 6, 11, 55, 9, 13) if d.get(55, 6, 11) == WHITE else None
d.box(74, 6, 5, 74, 8, 9, mixed("white_wool", "barrel[facing=west]", "light_blue_wool", "white_wool"))  # Linen
line(55, 11, 74, 12, 5, 10, STAINS[0], "wood", 1)
for x in (58, 70):
    lamp(x, 11, 5)
for level in (5, 10):
    ceiling(53, 5, 77, 12, level, WHITE)
    ceiling(47, 11, 54, 39, level, WHITE)
    ceiling(76, 11, 83, 39, level, WHITE)


class Room:
    """Five by five blocks: u runs from the window (0) to the door side (4), v along the wall."""
    def __init__(self, x, z, out, floor):
        self.x, self.z, self.out, self.y = x, z, out, floor
        self.names = {"out": out, "in": opposite(out), "low": ends(out)[0], "high": ends(out)[1]}

    def at(self, u, v):
        return {"west": (self.x + u, self.z + v), "east": (self.x + 4 - u, self.z + v), "north": (self.x + v, self.z + u)}[self.out]

    def put(self, u, h, v, block):
        x, z = self.at(u, v)
        for name, side in self.names.items():
            block = block.replace("<" + name + ">", side)
        d.set(x, self.y + h, z, block)

    def dress(self, floor):
        for u in range(5):
            for v in range(5):
                x, z = self.at(u, v)
                d.set(x, self.y, z, floor if isinstance(floor, str) else floor[(u + v) % len(floor)])

    def bed(self, u, v, colour, head="<low>", h=1):
        side = self.names[head[1:-1]]
        d.bed(*[(x, self.y + h, z) for x, z in (self.at(u, v),)][0], side, colour)

    def loot(self, u, v, table, h=1):
        x, z = self.at(u, v)
        d.loot(x, self.y + h, z, table, self.names["in"])


def desk_at(r, u, v, lamp_colour="white"):
    r.put(u, 1, v, "wood_stairs[facing=<in>,half=top]")
    r.put(u, 2, v, candle(lamp_colour, 1))
    r.put(u + 1, 1, v, "wood_stairs[facing=<in>,half=bottom]")


def botanist(r):
    r.dress(("moss_block", "wood"))
    for v, p in enumerate(("fern", "red_tulip", "blue_orchid", "flowering_azalea_bush", "cactus")):
        r.put(0, 1, v, "wood_slab[type=top]")
        r.put(0, 2, v, "potted_" + p)
    for u, v in ((1, 0), (2, 0), (1, 4), (3, 4)):
        r.put(u, 3, v, "azalea_leaves[persistent=true]")
        r.put(u, 4, v, "flowering_azalea_leaves[persistent=true]")
    r.put(2, 1, 0, "decorated_pot")
    r.put(4, 1, 0, "composter[level=4]")
    r.bed(2, 4, "green", "<out>")


def drummer(r):
    r.dress("black_wool")
    r.put(1, 1, 1, "note_block")
    r.put(1, 1, 3, "cauldron")
    r.put(0, 1, 2, "red_wool")
    r.put(2, 1, 2, "wood_slab[type=bottom]")
    r.put(0, 1, 0, "jukebox")
    for v in (0, 4):
        r.put(4, 1, v, "black_concrete")
        r.put(4, 2, v, "note_block")
    r.bed(3, 0, "black", "<out>")


def chess(r):
    r.dress(("white_concrete", "black_concrete"))
    for v, a, b in ((0, "white", "black"), (4, "black", "white")):
        for u in (1, 2):
            r.put(u, 1, v, "smooth_quartz" if a == "white" else "polished_blackstone")
            r.put(u, 2, v, candle(a, 1 + u))
    r.put(2, 1, 2, "wood_fence")
    r.put(2, 2, 2, "white_carpet")
    r.put(1, 1, 2, "wood_stairs[facing=<out>,half=bottom]")
    r.put(3, 1, 2, "wood_stairs[facing=<in>,half=bottom]")
    r.put(0, 1, 2, "chiseled_bookshelf[facing=<in>,slot_0_occupied=true,slot_4_occupied=true]")
    r.loot(4, 0, "books")


def packed(r):
    r.dress("wood")
    r.bed(1, 0, "orange", "<out>")
    for u, h, v, b in ((2, 1, 3, "brown_shulker_box"), (2, 1, 4, "barrel[facing=up]"), (3, 1, 4, "orange_shulker_box"), (2, 2, 4, "brown_shulker_box"), (0, 1, 4, "cartography_table"), (0, 1, 3, "wood"), (0, 2, 3, "white_carpet")):
        r.put(u, h, v, b)
    r.loot(3, 3, "home")


def fishes(r):
    r.dress(("light_blue_concrete", "cyan_concrete"))
    for v in range(5):
        r.put(0, 1, v, "glass" if v in (0, 4) else "water")
        r.put(1, 1, v, "glass")
        r.put(0, 0, v, "sand")
    r.put(0, 1, 0, "prismarine")
    r.put(0, 1, 4, "tube_coral_block")
    r.bed(3, 4, "light_blue", "<out>")
    r.put(3, 1, 0, "dried_kelp_block")


def fort(r):
    r.dress("wood")
    for u in range(0, 4):
        for v in range(0, 4):
            if u in (0, 3) or v in (0, 3):
                if (u, v) not in ((3, 1), (3, 2)):
                    r.put(u, 1, v, ("pink_wool", "white_wool", "yellow_wool")[(u + v * 2) % 3])
            r.put(u, 2, v, ("red_wool_slab[type=bottom]", "white_wool_slab[type=bottom]")[(u + v) % 2]) if u in (0, 3) or v in (0, 3) else None
            if u in (1, 2) and v in (1, 2):
                r.put(u, 3, v, "light_blue_wool")
                r.put(u, 0, v, "pink_wool")
            else:
                r.put(u, 3, v, "light_blue_wool_slab[type=bottom]") if (u, v) not in ((0, 0), (0, 3), (3, 0), (3, 3)) else None


def hoarder(r):
    r.dress("wood")
    for v in range(5):
        for h in (1, 2, 3):
            if h < 3 or v % 2:
                r.put(0, h, v, ("barrel[facing=<in>]", "melon", "hay_block", "barrel[facing=up]", "pumpkin")[(v + h * 2) % 5]) if v not in (2,) or h == 1 else None
    r.put(1, 1, 0, "dried_kelp_block")
    r.put(1, 1, 4, "water_cauldron[level=3]")
    r.bed(3, 4, "gray", "<out>")
    r.put(4, 1, 0, "crafting_table")
    r.loot(3, 0, "kitchen")


def runaway(r):
    """The door was wedged; the sheets go out of the window."""
    r.dress("wood")
    r.put(2, 1, 2, "white_wool")
    r.put(1, 1, 2, "white_wool")
    x, z = r.at(0, 2)
    dx, dz = SIDES[r.out]
    d.clear(x + dx, r.y + 2, z + dz, x + dx, r.y + 3, z + dz)
    r.put(0, 1, 2, "white_wool")
    r.put(0, 2, 2, "white_carpet")
    d.set(x + dx, r.y + 2, z + dz, "white_carpet")
    for y in range(2, r.y + 2):
        d.set(x + 2 * dx, y, z + 2 * dz, "white_wool" if y % 3 else "light_blue_wool")
    r.put(4, 1, 0, "wood")
    r.put(3, 1, 0, "chiseled_bookshelf[facing=<high>]")
    r.bed(3, 4, "white", "<out>")
    r.put(3, 0, 2, "red_wool")


def stargazer(r):
    r.dress("blue_wool")
    for u in range(5):
        for v in range(5):
            r.put(u, 4, v, "white_concrete" if (u * 7 + v * 5) % 11 == 0 else "yellow_concrete" if (u, v) == (3, 1) else "black_concrete")
    r.put(1, 1, 2, "wood_fence")
    r.put(1, 2, 2, "lightning_rod[facing=<out>]")
    r.put(0, 1, 0, "bookshelf")
    r.put(0, 1, 4, "bookshelf")
    r.bed(2, 4, "blue", "<out>")
    r.loot(4, 0, "home")


def strings(r):
    """One wall full of cuttings, joined with red thread."""
    r.dress("wood")
    for u in range(1, 5):
        for h in (1, 2, 3):
            r.put(u, h, 0, ("birch_planks", "white_concrete", "birch_planks", "red_concrete", "yellow_concrete", "birch_planks", "white_concrete")[(u * 3 + h * 2) % 7])
    desk_at(r, 0, 2, "red")
    r.put(0, 1, 3, "wood_stairs[facing=<in>,half=top]")
    r.put(0, 2, 3, "white_carpet")
    r.put(2, 0, 2, "red_wool")
    r.bed(2, 4, "red", "<out>")
    r.loot(0, 4, "books")


def seance(r):
    r.dress("purple_wool")
    r.put(2, 1, 2, "purple_carpet")
    for u, v in ((1, 1), (1, 3), (3, 1), (3, 3)):
        r.put(u, 1, v, candle(("purple", "white", "black", "magenta")[(u + v * 2) % 4], 2))
    for u, v, s in ((0, 2, "in"), (4, 2, "out"), (2, 0, "high"), (2, 4, "low")):
        r.put(u, 1, v, "purple_wool_slab[type=bottom]") if (u, v) != (4, 2) else None
    r.put(0, 1, 0, "wood")
    r.put(0, 2, 0, "skeleton_skull[rotation=6]")
    r.put(0, 1, 4, "cauldron")


def radio(r):
    r.dress("light_gray_wool")
    for v in range(1, 5):
        r.put(0, 1, v, "wood_stairs[facing=<in>,half=top]")
    for v, b in ((1, "note_block"), (2, "observer[facing=<in>]"), (3, "repeater[facing=<out>]"), (4, "copper_grate")):
        r.put(0, 2, v, b)
    r.put(0, 3, 4, "lightning_rod[facing=up]")
    r.put(1, 1, 2, "blue_wool_stairs[facing=<in>,half=bottom]")
    r.put(2, 1, 4, "copper_block")
    r.put(2, 2, 4, "comparator[facing=<in>]")
    r.bed(3, 0, "blue", "<out>")
    r.loot(4, 4, "tools")


def bunks(r):
    r.dress("wood")
    for v, c, k in ((0, "yellow", "red"), (4, "lime", "cyan")):
        r.bed(1, v, c, "<out>")
        for u in (0, 1):
            r.put(u, 3, v, "wood_slab[type=bottom]")
        x, z = r.at(1, v)
        for u, part in ((0, "head"), (1, "foot")):
            r.put(u, 3, v, "wood_slab[type=bottom]")
        r.put(2, 1, v, "wood_fence")
        r.put(2, 2, v, "wood_fence")
        r.put(1, 4, v, k + "_carpet")
        r.put(0, 4, v, "white_carpet")
    r.put(0, 1, 2, "wood_stairs[facing=<in>,half=top]")
    r.put(0, 2, 2, candle("yellow", 2))
    r.loot(4, 0, "home")


def cats(r):
    r.dress(("orange_wool", "white_wool"))
    for u, h, v, b in ((0, 1, 0, "wood_log"), (0, 2, 0, "orange_carpet"), (1, 1, 0, "wood_fence"), (1, 2, 0, "wood_fence"), (1, 3, 0, "white_carpet"), (4, 1, 0, "light_weighted_pressure_plate"), (3, 1, 0, "heavy_weighted_pressure_plate"), (2, 1, 2, "yellow_carpet"), (0, 1, 2, "brown_wool_slab[type=bottom]")):
        r.put(u, h, v, b)
    r.bed(2, 4, "orange", "<out>")
    r.put(0, 1, 3, "white_wool_slab[type=bottom]")


THEMES = {(47, 11): botanist, (47, 17): fishes, (47, 23): strings, (47, 29): bunks, (47, 35): chess,
          (79, 11): stargazer, (79, 17): seance, (79, 23): radio, (79, 29): runaway, (79, 35): hoarder,
          (56, 5): packed, (62, 5): fort, (68, 5): drummer}
for n, ((x, z), theme) in enumerate(THEMES.items()):
    side = "north" if z == 5 else "west" if x == 47 else "east"
    colours = ("lime_terracotta", "cyan_terracotta", "white_terracotta", "yellow_terracotta", "white_concrete", "blue_terracotta", "purple_terracotta", "light_gray_terracotta", "white_terracotta", "brown_terracotta", "orange_terracotta", "pink_terracotta", "red_terracotta")
    for a in range(x, x + 5):                                          # Each has painted its own walls
        for b in range(z, z + 5):
            for y in range(6, 10):
                for dx, dz in SIDES.values():
                    if d.get(a + dx, y, b + dz) in (WHITE,) + STAINS:
                        if not (x <= a + dx <= x + 4 and z <= b + dz <= z + 4):
                            d.set(a + dx, y, b + dz, colours[n])
    if side == "north":
        way(x + 2, 10, 5, "south", 1, open=n % 3 == 1)
    elif side == "west":
        way(52, z + 2, 5, "west", 1, open=n % 3 == 1)
    else:
        way(78, z + 2, 5, "east", 1, open=n % 3 == 1)
    lamp(x + 2, z + 2, 5)
    theme(Room(x, z, side, 5))

# ---- Ground floor, north: the common room
inlay(56, 5, 74, 12, 0, "wood", "green_terracotta")
line(56, 5, 74, 12, 0, 5, "green_terracotta", "wood", 2)
d.box(64, 1, 5, 66, 4, 5, "polished_andesite")
d.box(65, 1, 5, 65, 2, 5, None)
d.clear(65, 1, 5, 65, 2, 5)
d.set(65, 1, 5, "campfire[facing=south,lit=false]")
d.set(65, 0, 6, "polished_andesite")
sofa(63, 7, 63, 8, 1, "east", "brown_wool")
sofa(67, 7, 67, 8, 1, "west", "brown_wool")
sofa(64, 10, 66, 10, 1, "north", "green_wool")
d.box(64, 0, 7, 66, 0, 9, "red_wool")
for x in range(69, 74):                                                # Table tennis; somebody was winning
    d.box(x, 1, 7, x, 1, 9, "green_concrete" if x != 71 else "white_concrete")
d.box(71, 2, 7, 71, 2, 9, "white_stained_glass_pane")
d.box(57, 1, 5, 61, 3, 5, BOOKS)
for x, z in ((57, 8), (60, 9)):
    table(x, 1, z)
    seat(x - 1, 1, z, "east", "yellow_wool")
    seat(x + 1, 1, z, "west", "yellow_wool")
d.set(74, 1, 5, "jukebox")
d.loot(56, 1, 12, "home", "north")
for x in (58, 65, 72):
    lamp(x, 9, 0)
way(64, 13, 0, "north", 2)
for x in (63, 66):
    d.box(x, 1, 14, x, 3, 14, "wood_beam[axis=y]")
d.box(63, 4, 14, 66, 4, 14, stairs("roof", "north"))

# ---- Ground floor, west: the warden, bicycles, a study
for z in (22, 28):
    partition(47, z, 51, z, 0, 5, WHITE)
line(47, 11, 51, 39, 0, 5, "white_terracotta", "wood")
inlay(47, 11, 51, 21, 0, "wood", "red_wool")
way(52, 15, 0, "west", 1)                                              # The warden kept lists
desk(48, 13, 48, 15, 1, "east")
seat(47, 1, 14, "east", "green_wool")
d.set(48, 2, 13, candle("white", 2))
d.set(48, 2, 15, "white_carpet")
d.box(47, 1, 17, 47, 3, 17, "bookshelf")
d.bed(48, 1, 20, "south", "brown")
d.box(51, 1, 18, 51, 2, 20, "chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_3_occupied=true]")
d.loot(51, 1, 12, "office", "west")
lamp(49, 16, 0)
way(52, 25, 0, "west", 1, open=True)                                   # Bicycles
inlay(47, 23, 51, 27, 0, "smooth_stone")
for z in (23, 25, 27):
    for x in (47, 49):
        d.set(x, 1, z, "wood_trapdoor[facing=north,half=bottom,open=true]" if x == 47 else "iron_trapdoor[facing=south,half=bottom,open=true]")
    d.set(48, 1, z, "lightning_rod[facing=east]")
d.set(51, 1, 23, "smithing_table")
d.loot(51, 1, 27, "tools", "west")
lamp(49, 25, 0)
way(52, 34, 0, "west", 1)
inlay(47, 29, 51, 39, 0, "dark_oak_planks", "blue_wool")
for z in (30, 33, 36):
    d.box(47, 1, z, 47, 3, z, "bookshelf")
for z in (31, 38):
    d.box(49, 1, z, 50, 1, z, stairs("wood", "north", True))
    seat(49, 1, z + 1, "north")
    d.set(50, 2, z, candle("green", 1))
sofa(47, 34, 47, 35, 1, "east", "blue_wool")
lamp(49, 34, 0)

# ---- Ground floor, east: laundry, kitchen, the long table
for z in (16, 24):
    partition(79, z, 83, z, 0, 5, WHITE)
line(79, 11, 83, 39, 0, 5, "light_gray_terracotta", "light_blue_terracotta", 2)
chequer(79, 11, 83, 15, 0, "light_blue_concrete", WHITE)
way(78, 13, 0, "east", 1, open=True)
for x in (79, 81, 83):
    d.set(x, 1, 11, "iron_block" if x != 81 else "water_cauldron[level=3]")
    d.set(x, 2, 11, "iron_trapdoor[facing=south,half=bottom,open=false]") if x != 81 else None
d.box(83, 1, 13, 83, 1, 15, "smooth_quartz")
d.set(83, 2, 14, "white_wool_slab[type=bottom]")
d.box(79, 3, 15, 83, 3, 15, "iron_chain[axis=x]")
for x, c in ((80, "red"), (82, "yellow")):
    d.set(x, 2, 15, f"{c}_stained_glass_pane[east=true,north=false,south=false,west=true]")
way(78, 20, 0, "east", 1, open=True)
chequer(79, 17, 83, 23, 0, "orange_terracotta", "white_terracotta")
for z, b in enumerate(("smoker[facing=west]", "furnace[facing=west]", "smooth_quartz", "water_cauldron[level=1]", "smooth_quartz", "furnace[facing=west]", "smooth_quartz")):
    d.set(83, 1, 17 + z, b)
for z, b in ((19, candle("orange", 1)), (21, "decorated_pot"), (23, "potted_red_mushroom")):
    d.set(83, 2, z, b)
d.box(79, 1, 22, 80, 2, 23, "iron_block")
d.loot(79, 1, 17, "kitchen", "east")
lamp(81, 20, 0)
lamp(81, 13, 0)
way(78, 31, 0, "east", 1, open=True)
inlay(79, 25, 83, 39, 0, "wood", "yellow_terracotta")
d.box(81, 1, 27, 81, 1, 37, "wood_slab[type=top]")
for z in range(27, 38):
    if (z * 5) % 7 > 1:
        seat(80, 1, z, "east", "wood") if z != 31 else None
    if (z * 3) % 7 > 1:
        seat(82, 1, z, "west", "wood")
    if z % 3 == 0:
        d.set(81, 2, z, "light_weighted_pressure_plate" if z % 2 else candle("yellow", 1 + z % 4))
for z in (28, 35):
    lamp(81, z, 0)

# ---- Under the roof: a railway, a stage, washing, and what the distillers hid
for z in range(14, 40, 6):                                             # Collar beams
    for x1 in (48, 77):
        d.box(x1, 15, z, x1 + 5, 15, z, "wood_beam[axis=x]")
for x in (60, 66, 70):
    d.box(x, 15, 6, x, 15, 11, "wood_beam[axis=z]")
def under(x, z):
    top = pitch(x, z)
    return top[0] if top else 0


def bulkhead(cells, block):
    """A partition that follows the slope of the roof."""
    for x, z in cells:
        for y in range(11, under(x, z)):
            d.set(x, y, z, block) if d.get(x, y, z) is None or "beam" in d.get(x, y, z) else None


bulkhead([(x, 23) for x in range(47, 55)], "wood")
d.clear(51, 11, 23, 51, 13, 23)
RUN = [(48, z) for z in range(13, 21)] + [(52, z) for z in range(13, 21)]
for x in range(48, 53):                                                # The model railway: hills, a lake, a town, a bridge
    for z in range(13, 21):
        rim = x in (48, 52) or z in (13, 20)
        d.set(x, 11, z, "wood_slab[type=top]" if not rim else "wood")
        if rim:
            corner = (x in (48, 52)) and (z in (13, 20))
            shape = ("south" if z == 13 else "north") + "_" + ("east" if x == 48 else "west") if corner else "north_south" if x in (48, 52) else "east_west"
            d.set(x, 12, z, f"rail[shape={shape}]")
for x, z, b in ((49, 14, "green_concrete"), (50, 14, "lime_concrete"), (49, 15, "lime_wool"), (51, 16, "light_blue_stained_glass"), (50, 16, "light_blue_stained_glass"), (49, 18, "brick_wall"), (50, 18, "white_concrete"), (51, 18, "red_nether_brick_wall"), (50, 19, "birch_fence"), (51, 14, "azalea")):
    d.set(x, 12, z, b)
d.set(49, 13, 14, "green_carpet")
d.set(50, 13, 18, "red_carpet")
d.box(48, 12, 15, 48, 12, 16, "red_concrete")
d.set(48, 12, 17, "black_concrete")
d.loot(53, 11, 22, "tools", "north")
hanging(50, 18, 19, 3)
# Costumes and a stage of pallets
d.box(48, 11, 34, 53, 11, 38, "wood_slab[type=top]")
d.box(48, 11, 34, 53, 11, 34, "wood_stairs[facing=south,half=bottom]")
for x in (48, 49, 52, 53):
    d.box(x, 12, 38, x, 15, 38, "red_wool")
d.box(49, 16, 38, 52, 16, 38, "red_wool")
d.set(50, 12, 36, "lectern[facing=north]")
d.set(52, 12, 36, "carved_pumpkin[facing=north]")
for x, z in ((48, 31), (50, 31), (52, 31), (49, 29), (51, 29), (53, 29)):
    seat(x, 11, z, "south")
for z, c in ((25, "purple"), (26, "gold"), (27, "blue")):               # Clothes rail
    d.set(48, 13, z, "iron_chain[axis=z]")
    d.set(48, 12, z, "gold_block" if c == "gold" else c + "_wool")
d.set(53, 11, 25, "dragon_head[rotation=4]")
d.loot(48, 11, 24, "home", "east")
# North: washing lines over the common room, mattresses beside them
for z in (7, 10):
    d.box(57, 13, z, 73, 13, z, "iron_chain[axis=x]")
    for x in range(58, 73):
        if (x * 5 + z) % 4:
            d.set(x, 12, z, ("white", "light_blue", "yellow", "red", "white", "lime")[(x * 3 + z) % 6] + "_stained_glass_pane[east=true,north=false,south=false,west=true]")
for x in (58, 61, 64, 69, 72):
    d.set(x, 11, 8, "white_wool_slab[type=bottom]")
    d.set(x, 11, 9, "light_gray_wool_slab[type=bottom]")
d.loot(74, 11, 6, "home", "west")
# East: hides and trunks, then a wall of barrels with one gap in it
d.box(77, 11, 14, 78, 12, 16, CRATES)
d.box(81, 11, 15, 82, 11, 17, CRATES)
d.set(82, 12, 16, "decorated_pot")
d.box(78, 11, 19, 78, 11, 22, "white_wool_slab[type=bottom]")
bulkhead([(x, 27) for x in range(76, 84)], "wood")
d.clear(82, 11, 27, 82, 12, 27)
d.box(77, 11, 26, 81, 13, 26, mixed("barrel[facing=north]", "barrel[facing=up]", "barrel[facing=north]", "bookshelf"))
d.box(82, 11, 25, 82, 12, 25, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_5_occupied=true]")
d.clear(83, 11, 25, 83, 12, 26)
d.box(79, 11, 34, 80, 13, 35, "copper_block")                          # The still
d.box(79, 14, 34, 80, 14, 35, "waxed_cut_copper")
d.box(81, 13, 34, 82, 13, 34, "lightning_rod[facing=east]")
d.set(82, 11, 34, "cauldron")
d.set(79, 11, 33, "campfire[facing=north,lit=false]")
d.box(77, 11, 37, 82, 12, 38, "barrel[facing=north]")
for x, n in ((78, 3), (79, 2), (81, 4)):
    d.set(x, 13, 37, candle(("green", "brown", "lime")[n % 3], n))
d.set(77, 11, 30, "hay_block")
seat(78, 11, 30, "east")
d.set(79, 11, 30, "barrel[facing=up]")
d.set(79, 12, 30, "light_weighted_pressure_plate")
seat(80, 11, 30, "west")
d.loot(83, 11, 32, "treasure", "west")
hanging(80, 31, 17, 1)

# ---- The little court: a pump, a tree, washing from window to window
path(56, 41, 74, 41)
for x in range(56, 75):
    for z in range(14, 41):
        r = math.hypot(x - 65, z - 27)
        d.set(x, 0, z, "cobbles" if x in (56, 57, 73, 74) or z in (14, 15) else "paving_2" if 3.6 < r <= 4.7 else "paving" if r <= 3.6 or x in (64, 65, 66) or 30 <= z <= 32 else "grass")
d.box(64, 1, 26, 66, 1, 28, "trim")
d.set(65, 1, 27, "water")
for x, z in ((64, 26), (66, 28)):
    d.box(x, 1, z, x, 4, z, "wood_beam[axis=y]")
for i, (a, b) in enumerate(((64, 28), (66, 26))):
    d.box(a, 1, b, a, 4, b, "wood_beam[axis=y]")
d.box(63, 5, 25, 67, 5, 29, slab("roof"))
d.box(64, 5, 26, 66, 5, 28, "roof")
d.box(65, 6, 27, 65, 6, 27, slab("roof"))
d.box(65, 3, 27, 65, 4, 27, "iron_chain[axis=y]")
d.set(65, 2, 27, "cauldron")
d.tree(60, 1, 21, 6, 3)
d.tree(71, 1, 36, 5, 2.6)
for z, y, seed in ((18, 8, 1), (24, 9, 2), (35, 8, 4)):
    d.box(56, y, z, 74, y, z, "iron_chain[axis=x]")
    for x in range(57, 74):
        if (x * 5 + seed * 3) % 7 in (0, 2, 3, 5) and d.get(x, y - 1, z) is None:
            c = ("white", "light_blue", "red", "white", "yellow", "lime", "white", "orange")[(x * 3 + seed) % 8]
            d.set(x, y - 1, z, f"{c}_stained_glass_pane[east=true,north=false,south=false,west=true]" if x % 3 else c + "_wool")
for x, z in ((58, 26), (58, 28), (72, 26), (72, 28)):                  # A table outside, a grill that was hot yesterday
    d.set(x, 1, z, stairs("wood", "west" if x < 65 else "east"))
d.box(69, 1, 18, 71, 1, 19, stairs("wood", "north", True))
for x in (69, 70, 71):
    seat(x, 1, 17, "south")
    seat(x, 1, 20, "north")
d.set(70, 2, 18, "cake[bites=3]")
d.set(68, 1, 22, "campfire[facing=north,lit=false]")
d.box(67, 1, 22, 67, 1, 22, "barrel[facing=up]")
for x in (57, 60, 70, 73):
    d.box(x, 1, 14, x, 1, 14, "wood_leaves[persistent=true]")
for x in (58, 59, 71, 72):
    d.set(x, 0, 14, "grass_block")
    d.set(x, 1, 14, ("rose_bush[half=lower]", "peony[half=lower]")[x % 2])
    d.set(x, 2, 14, ("rose_bush[half=upper]", "peony[half=upper]")[x % 2])

# ================================================================================================ The palm house: a dome of glass between two long wings

PX, PZ = 22, 16


def under_glass(x, y, z):
    r = math.hypot(x - PX, z - PZ)
    wing = 5 <= x <= 39 and (abs(z - PZ) <= 5 and y <= 4 or math.hypot(z - PZ, y - 4) <= 5.4)
    return wing or r <= 8.4 and (y <= 7 or math.hypot(r, (y - 7) * 1.05) <= 8.4)


for x in range(4, 41):
    for z in range(7, 26):
        if not under_glass(x, 0, z):
            continue
        r = math.hypot(x - PX, z - PZ)
        d.set(x, 0, z, "foundation")
        for y in range(1, 17):
            if not under_glass(x, y, z):
                break
            if all(under_glass(x + a, y, z + b) for a, b in SIDES.values()) and under_glass(x, y + 1, z):
                continue
            if r <= 8.5 and abs(z - PZ) <= 8 and (y > 9 or abs(z - PZ) > 5 or r > 7.6 and y > 8):
                turn = math.degrees(math.atan2(z - PZ, x - PX)) % 30
                rib = min(turn, 30 - turn) * math.pi / 180 * r < 0.55 or y in (7, 8) or r < 1.5
            else:
                rib = (x - 5) % 3 == 0 and x not in (5, 39) or z == PZ or y == 5 and abs(z - PZ) > 4 or x in (5, 39) and (z - PZ) % 2 == 0
            d.set(x, y, z, "foundation" if y == 1 else "accent" if rib else "glass")
for x in range(PX - 2, PX + 3):                                        # The lantern
    for z in range(PZ - 2, PZ + 3):
        r = math.hypot(x - PX, z - PZ)
        if r <= 2.3:
            d.clear(x, 14, z, x, 15, z)
            edge = r > 1.5
            for y in (15, 16, 17):
                if edge:
                    d.set(x, y, z, "trim" if x == PX or z == PZ or y == 15 else "glass")
            d.set(x, 18, z, "roof")
            if r <= 1.5:
                d.set(x, 19, z, "roof")
d.set(PX, 20, PZ, "trim_wall")
d.set(PX, 21, PZ, "lightning_rod[facing=up]")
# Doors: the porch to the garden, one in either end
d.box(PX - 2, 1, 24, PX + 3, 4, 26, "trim")
d.clear(PX, 1, 23, PX + 1, 3, 26)
d.box(PX - 2, 5, 24, PX + 3, 5, 26, stairs("trim", "north"))
d.box(PX - 1, 1, 25, PX - 1, 2, 25, GLASS)
d.box(PX + 2, 1, 25, PX + 2, 2, 25, GLASS)
d.door(PX, 1, 24, "north", hinge="left", open=True)
d.door(PX + 1, 1, 24, "north", hinge="right", open=True)
d.box(PX, 3, 24, PX + 1, 3, 24, GLASS)
for x, side in ((5, "east"), (39, "west")):
    d.clear(x, 1, PZ, x, 2, PZ)
    d.door(x, 1, PZ, side)
    d.set(x, 3, PZ, "trim")

# The dome: a pool, four palms, and a gallery in the leaves
for x in range(PX - 8, PX + 9):
    for z in range(PZ - 8, PZ + 9):
        r = math.hypot(x - PX, z - PZ)
        if r > 7.3:
            continue
        turn = math.degrees(math.atan2(z - PZ, x - PX)) % 360
        d.set(x, 0, z, "paving_2" if r <= 5.2 or abs(z - PZ) <= 1 or abs(x - PX - 0.5) < 1 and z > PZ else ("moss_block", "podzol", "moss_block", "mud")[(x * 3 + z) % 4])
        if r <= 2.4:
            d.dig(x, -1, z, x, 0, z)
            d.set(x, -2, z, "prismarine")
            d.box(x, -1, z, x, 0, z, "water")
            if (x * 5 + z * 3) % 7 == 0 and r > 1:
                d.set(x, 1, z, "lily_pad")
        elif r <= 3.3:
            d.set(x, 1, z, slab("trim"))
        elif r > 5.2 and d.get(x, 0, z) != "paving_2":
            d.set(x, 1, z, ("fern", "azalea", None, "large_fern[half=lower]", "flowering_azalea", "bush")[(x * 7 + z * 5) % 6] or "moss_carpet")
            if d.get(x, 1, z) == "large_fern[half=lower]":
                d.set(x, 2, z, "large_fern[half=upper]")
        # The ramp goes up behind the palms, the gallery takes over where it ends
        if 5.3 < r and 192 <= turn <= 336:
            up = min(12, 1 + round((turn - 192) / 144 * 12))                    # In half blocks above the ground
            if up:
                d.clear(x, 1, z, x, 9, z)
                y = (up + 1) // 2
                d.box(x, 0, z, x, y - 1, z, "moss_block") if y <= 2 else d.set(x, y - 1, z, "copper_grate")
                d.set(x, y, z, "waxed_cut_copper" if up % 2 == 0 else "waxed_cut_copper_slab[type=bottom]")
                if r < 6.1 and up > 2:
                    d.set(x, y + 1, z, "copper_bars")
        elif 5.3 < r:
            d.set(x, 6, z, "waxed_cut_copper" if r < 6.1 or r > 6.9 else "copper_grate")
            if r < 6.1:
                d.set(x, 7, z, "copper_bars")
for dx, dz, high in ((-3, -3, 9), (3, -3, 8), (-3, 3, 8), (3, 3, 10)):
    x, z = PX + dx, PZ + dz
    d.set(x, 0, z, "mud")
    d.box(x, 1, z, x, high, z, "jungle_log[axis=y]")
    d.set(x, high + 1, z, "jungle_leaves[persistent=true]")
    for a, b in SIDES.values():
        for step, drop in ((1, 0), (2, 0), (3, -1)):
            if under_glass(x + a * step, high + drop + 1, z + b * step) and (high + drop > 8 or math.hypot(x + a * step - PX, z + b * step - PZ) < 5.2) and d.get(x + a * step, high + drop, z + b * step) is None:
                d.set(x + a * step, high + drop, z + b * step, "jungle_leaves[persistent=true]")
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        d.set(x + a, high + 1, z + b, "jungle_leaves[persistent=true]") if d.get(x + a, high + 1, z + b) is None else None
    d.set(x + (1 if dx < 0 else -1), high - 1, z, "cocoa[age=2,facing=%s]" % ("west" if dx < 0 else "east"))
d.box(PX, 1, PZ, PX, 2, PZ, "trim_wall")
d.set(PX, 3, PZ, "water_cauldron[level=3]")
for x, z in ((PX - 4, PZ), (PX + 4, PZ)):
    d.set(x, 1, z, stairs("wood", "west" if x < PX else "east"))
d.loot(PX + 7, 7, PZ + 1, "books", "west")
d.set(PX + 7, 7, PZ - 1, "wood")
d.set(PX + 7, 8, PZ - 1, candle("green", 2))
# West wing: the desert. East wing: ferns, and the plants that bite
for x in range(6, 14):
    for z in range(12, 21):
        path_here = z == PZ or x in (9,) and 13 < z < 19
        d.set(x, 0, z, "smooth_sandstone" if path_here else "sand" if (x + z) % 5 else "red_sand")
        if not path_here:
            k = (x * 5 + z * 11) % 9
            tall = 1 + (x * z) % 3
            if k == 0 and all(d.get(x + a, y, z + b) is None for a, b in SIDES.values() for y in (1, 2, 3)):
                d.box(x, 1, z, x, tall, z, "cactus")
            elif k == 4:
                d.set(x, 1, z, "dead_bush")
            elif k == 6:
                d.set(x, 1, z, "potted_cactus")
            elif k == 7:
                d.set(x, 1, z, "short_dry_grass")
d.box(7, 1, 12, 8, 1, 12, "sandstone")
d.set(12, 1, 19, "bone_block[axis=x]")
d.set(13, 1, 19, "bone_block[axis=x]")
for x in range(30, 39):
    for z in range(12, 21):
        path_here = z == PZ or x in (34,) and 13 < z < 19
        d.set(x, 0, z, "paving_2" if path_here else "moss_block" if (x + z) % 3 else "rooted_dirt")
        if not path_here:
            k = (x * 7 + z * 5) % 10
            plant = {0: "fern", 1: "large_fern", 2: "pitcher_plant", 3: "moss_carpet", 4: "azalea", 5: "fern", 6: "small_dripleaf", 7: "big_dripleaf[facing=south,tilt=none]", 8: "fern", 9: "crimson_roots"}[k]
            if plant in ("large_fern", "pitcher_plant"):
                d.set(x, 1, z, plant + "[half=lower]")
                d.set(x, 2, z, plant + "[half=upper]")
            elif plant == "small_dripleaf":
                d.set(x, 0, z, "clay")
                d.set(x, 1, z, "small_dripleaf[facing=north,half=lower,waterlogged=false]")
                d.set(x, 2, z, "small_dripleaf[facing=north,half=upper,waterlogged=false]")
            else:
                d.set(x, 1, z, plant)
for x, z in ((31, 13), (36, 19)):
    d.box(x, 1, z, x, 3, z, "mangrove_roots")
    d.set(x, 4, z, "flowering_azalea_leaves[persistent=true]")
    for a, b in SIDES.values():
        d.set(x + a, 4, z + b, "azalea_leaves[persistent=true]")
d.set(34, 1, 13, "wood_stairs[facing=north,half=bottom]")
d.set(34, 1, 19, "wood_stairs[facing=south,half=bottom]")
d.loot(9, 1, 13, "home", "south")
for x in (9, 34):
    hanging(x, PZ, 9, 1)

# The botanic garden in front: beds of medicine and poison, a pond, bees, the gardener's shed
path(4, 25, 40, 25)
path(PX, 25, PX + 1, 33)
path(4, 29, 40, 29)
for x1, x2, z1, z2, plants in ((5, 12, 26, 28, ("allium", "azure_bluet", "cornflower")), (14, 20, 26, 28, ("poppy", "lily_of_the_valley", "wither_rose")), (25, 31, 26, 28, ("dandelion", "orange_tulip", "torchflower")), (14, 20, 30, 32, ("blue_orchid", "oxeye_daisy", "pink_tulip"))):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, 0, z, "grass_block")
            rim = x in (x1, x2)
            d.set(x, 1, z, "wood_leaves[persistent=true]" if rim else plants[(x + z) % 3])
for x in range(24, 40):                                                # The pond
    for z in range(30, 33):
        r = math.hypot((x - 32) / 7, (z - 31) / 1.6)
        d.set(x, 0, z, "water" if r <= 1 else "grass_block")
        if r <= 1:
            d.set(x, -1, z, "mud")
            if (x * 3 + z) % 5 == 0:
                d.set(x, 1, z, "lily_pad")
        elif (x + z) % 2:
            d.set(x, 1, z, ("short_grass", "fern", "blue_orchid")[x % 3])
d.box(31, 1, 30, 32, 1, 32, "wood_slab[type=bottom]")
for x in (34, 37, 40):
    d.box(x, 1, 27, x, 1, 27, "wood_fence")
    d.set(x, 2, 27, "bee_nest[facing=south,honey_level=3]" if x == 37 else "beehive[facing=south,honey_level=2]") if x < 40 else None
d.clear(40, 1, 27, 40, 2, 27)
# Shed
d.box(5, 0, 30, 11, 0, 32, "wood")
d.walls(5, 1, 30, 11, 3, 32, lambda x, y, z: "wood_beam[axis=y]" if x in (5, 8, 11) and z in (30, 32) else "wood")
d.clear(6, 1, 31, 10, 3, 31)
d.set(7, 2, 32, GLASS)
way(9, 30, 0, "south", 1, open=True)
for x in range(4, 13):
    d.set(x, 4, 29, stairs("roof", "south"))
    d.set(x, 4, 33, stairs("roof", "north"))
    d.set(x, 5, 30, stairs("roof", "south"))
    d.set(x, 5, 32, stairs("roof", "north"))
    d.set(x, 6, 31, slab("roof"))
    d.set(x, 5, 31, "wood")
    d.box(x, 4, 30, x, 4, 32, "wood") if x in (5, 11) else (d.set(x, 4, 30, "wood"), d.set(x, 4, 32, "wood")) if 4 < x < 12 else None
d.set(6, 1, 31, "composter[level=6]")
d.loot(10, 1, 31, "tools", "west")
d.set(5, 1, 33, "hay_block")
# Orchard behind the glass
for i, x in enumerate(range(5, 39, 6)):
    d.tree(x, 1, 3, 4, 2.2, "cherry_leaves" if i % 2 else "wood_leaves", "cherry_log" if i % 2 else "wood_log")
for x in range(8, 38, 6):
    d.set(x, 1, 4, ("pumpkin", "barrel[facing=up]", "hay_block")[x % 3])
for x in range(1, 41):
    for z in range(1, 7):
        if d.get(x, 1, z) is None and (x * 13 + z * 7) % 9 == 0:
            d.set(x, 1, z, ("short_grass", "dandelion", "short_grass", "oxeye_daisy")[(x + z) % 4])

# ================================================================================================ The running track, and the balloon society's best afternoon

KX, KZ1, KZ2 = 107.5, 14, 33
for x in range(90, 119):
    for z in range(2, 46):
        r = abs(x - KX) if KZ1 <= z <= KZ2 else math.hypot(x - KX, z - (KZ1 if z < KZ1 else KZ2))
        if 6.9 < r <= 10.9:
            d.set(x, 0, z, WHITE if 10 < r or r <= 7.6 and z == 30 else "red_terracotta")
        elif r <= 6.9:
            d.set(x, 0, z, "grass")
for z in (8, 24, 40):                                                  # The pitch
    for x in range(103, 113):
        d.set(x, 0, z, WHITE)
for z in range(8, 41):
    for x in (103, 112):
        d.set(x, 0, z, WHITE)
for x in range(98, 101):                                               # Start and finish
    d.set(x, 0, 28, WHITE)
    d.set(x, 0, 29, BLACK if x % 2 else WHITE)
d.box(105, 1, 7, 105, 3, 7, "trim_wall")
d.box(110, 1, 7, 110, 3, 7, "trim_wall")
d.box(105, 4, 7, 110, 4, 7, slab("trim"))
d.box(106, 1, 6, 109, 3, 6, BARS)
for z in (13, 17, 21):                                                 # Hurdles
    d.set(115, 1, z, "birch_fence")
    d.set(116, 1, z, "birch_fence")
d.box(109, 0, 11, 110, 0, 19, "red_terracotta")                         # Long jump
d.box(109, 0, 20, 110, 0, 23, "sand")
d.box(104, 1, 14, 106, 1, 16, "blue_wool")                              # High jump
d.box(103, 1, 13, 103, 2, 13, POST)
d.box(107, 1, 13, 107, 2, 13, POST)
d.box(104, 2, 13, 106, 2, 13, "lightning_rod[facing=east]")
for x in (104, 107, 110):                                              # Archery against a bank of straw
    d.set(x, 1, 10, "hay_block")
    d.set(x, 2, 10, "target")
# The balloon, tied down where the second half should have been played
BX, BY, BZ = 107, 17, 33
SKIN = ("red_wool", "yellow_wool", "orange_wool", "yellow_wool")
for x in range(BX - 7, BX + 8):
    for y in range(BY - 9, BY + 8):
        for z in range(BZ - 7, BZ + 8):
            r = math.hypot(x - BX, z - BZ)
            def cloth(y):
                return 6.6 * math.sqrt(max(0, 1 - ((y - BY) / 7.2) ** 2)) if y >= BY - 2 else 6.35 - (BY - 2 - y) * 0.72
            R = cloth(y)
            if r <= R and (r > R - 1.1 or r > cloth(y + 1) or y == BY + 7):
                if y < BY - 6 and r < 1.5:
                    continue
                sector = int((math.degrees(math.atan2(z - BZ, x - BX)) % 360) // 30)
                d.set(x, y, z, "light_blue_wool" if y in (BY, BY + 1) and sector % 2 else SKIN[sector % 4] if y < BY + 6 else "red_wool")
for a in (-1, 1):
    for b in (-1, 1):
        d.box(BX + a, 4, BZ + b, BX + a, 8, BZ + b, "iron_chain[axis=y]")
d.box(BX - 1, 1, BZ - 1, BX + 1, 1, BZ + 1, "wood")
d.walls(BX - 1, 2, BZ - 1, BX + 1, 2, BZ + 1, "bamboo_mosaic")
for a in (-1, 1):
    for b in (-1, 1):
        d.set(BX + a, 3, BZ + b, "bamboo_fence")
d.clear(BX, 2, BZ - 1, BX, 2, BZ - 1)
d.set(BX, 1, BZ - 2, "wood_stairs[facing=south,half=bottom]")
d.box(BX, 6, BZ, BX, 6, BZ, "campfire[facing=north,lit=false]")
d.set(BX, 5, BZ, "iron_chain[axis=y]")
d.loot(BX, 2, BZ + 1, "treasure", "north")
for a, b in ((-5, 0), (5, 0), (0, 5), (-3, -4)):                        # Sandbags and lines
    d.set(BX + a, 1, BZ + b, "brown_wool_slab[type=bottom]")
for x, z in ((102, 28), (111, 28), (104, 38), (111, 38)):
    d.set(x, 1, z, "hay_block")
# The stand, with the changing rooms under it
GZ, GE = 13, 35
d.box(90, 0, GZ, 96, 0, GE, "foundation")
for i in range(5):
    x = 95 - i
    d.box(x, 1, GZ, x, i, GE, "accent") if i else None
    d.box(x, i + 1, GZ, x, i + 1, GE, "trim" if i == 0 else stairs(("blue_wool", "yellow_wool")[i % 2], "west")) if i else d.box(x, 1, GZ, x, 1, GE, stairs("trim", "west"))
    for z in (17, 24, 31):                                             # Steps between the blocks
        d.set(x, i + 1, z, stairs("trim", "west"))
        d.set(x, i + 1, z + 1, stairs("trim", "west"))
d.box(90, 1, GZ, 90, 10, GE, lambda x, y, z: "accent" if (z - GZ) % 4 == 0 else "wall")
d.box(90, 1, GZ, 90, 1, GE, "foundation")
for z in range(GZ, GE + 1):
    for x in range(89, 98):
        d.set(x, 11, z, "roof" if (z - GZ) % 4 else "trim")
    d.set(98, 11, z, slab("roof"))
    if (z - GZ) % 4 == 2:
        d.box(90, 7, z, 90, 9, z, GLASS)
for z in (GZ, 19, 28, GE):
    d.box(94, 3, z, 94, 10, z, "trim_wall")
d.box(91, 2, GZ, 94, 4, GZ, lambda x, y, z: "wall" if y < 96 - x else None)
d.clear(91, 1, GZ + 1, 92, 4, GE - 1)
d.clear(93, 1, GZ + 1, 93, 2, GE - 1)
for z in (20, 27):
    d.box(91, 1, z, 93, 4, z, lambda x, y, z: WHITE if d.get(x, y, z) is None else None)
way(90, 16, 0, "east", 1)
way(90, 23, 0, "east", 1)
way(90, 31, 0, "east", 1, open=True)
chequer(91, GZ + 1, 93, 19, 0, "light_blue_terracotta", WHITE)
chequer(91, 21, 93, 26, 0, "yellow_terracotta", WHITE)
for z in (18, 25):
    d.set(91, 1, z, "wood_slab[type=bottom]")
    d.set(91, 1, z - 4 if z == 18 else z - 3, "wood_slab[type=bottom]")
    d.set(93, 1, z, "water_cauldron[level=1]")
    d.set(91, 3, z, "tripwire_hook[attached=false,facing=east]") if d.get(90, 3, z) else None
d.box(93, 1, 29, 93, 1, 33, mixed("hay_block", "barrel[facing=west]", "red_wool", "barrel[facing=west]"))
d.loot(91, 1, 34, "warehouse", "north")
d.loot(93, 1, 14, "medical", "west")
for x, z in ((116, 5), (116, 43), (98, 5), (98, 43)):                   # Floodlights
    if d.get(x, 0, z) in ("grass", None):
        d.box(x, 1, z, x, 13, z, "trim_wall")
        d.box(x - 1, 14, z, x + 1, 15, z, LAMP)
        d.box(x - 1, 16, z, x + 1, 16, z, slab("trim"))
d.box(104, 1, 3, 104, 3, 3, POST)                                      # The score
d.box(111, 1, 3, 111, 3, 3, POST)
d.box(103, 4, 3, 112, 7, 3, lambda x, y, z: "yellow_concrete" if (x, y) in ((105, 6), (105, 5), (106, 6), (106, 5), (109, 6), (109, 5)) else BLACK)
d.box(103, 8, 3, 112, 8, 3, slab("trim"))

# ================================================================================================ The great court

CX, CZ = 60, 79.5                                                      # In line with the gate
for x in range(46, 75):
    for z in range(64, 96):
        r = math.hypot(x - CX + 0.5, z - CZ)
        cross = 58 <= x <= 61 or 78 <= z <= 81
        slant = abs(abs(x - 59.5) - abs(z - CZ)) < 1.2
        if r <= 5.6:
            d.set(x, 0, z, "paving_2" if r > 4.6 or r < 2.2 else "paving")
        elif cross or slant:
            d.set(x, 0, z, "paving_2" if cross and (x in (58, 61) or z in (78, 81)) else "paving")
        elif x in (46, 74) or z in (64, 95):
            d.set(x, 0, z, "cobbles")
        else:
            d.set(x, 0, z, "grass")
# The founder, reading, on a plinth with steps; the book is always being left open at another page
d.box(57, 1, 77, 62, 1, 82, slab("trim"))
d.box(58, 1, 78, 61, 1, 81, "trim")
d.box(59, 2, 79, 60, 4, 80, "trim")
d.box(58, 5, 78, 61, 5, 81, slab("trim"))
d.box(59, 5, 79, 60, 5, 80, "trim")
BRONZE = "oxidized_copper"
d.box(58, 6, 78, 61, 6, 81, lambda x, y, z: "oxidized_cut_copper_stairs[facing=%s,half=bottom]" % ("south" if z == 78 else "north" if z == 81 else "east" if x == 58 else "west"))
d.box(59, 6, 79, 60, 10, 80, BRONZE)                                   # A long gown, sleeves, and a white book
for x, s in ((58, "east"), (61, "west")):
    d.set(x, 10, 79, f"oxidized_cut_copper_stairs[facing={s},half=bottom]")
    d.set(x, 9, 79, "oxidized_cut_copper")
    d.set(x, 9, 80, "oxidized_cut_copper")
    d.set(x, 9, 81, f"oxidized_cut_copper_stairs[facing={s},half=top]")
d.box(59, 9, 81, 60, 9, 81, "smooth_quartz_slab[type=bottom]")
d.box(59, 11, 79, 60, 12, 80, "weathered_copper")
d.box(58, 13, 78, 61, 13, 81, "weathered_cut_copper_slab[type=bottom]")   # A mortar board
d.set(60, 13, 80, "orange_concrete")  # and a traffic cone, as every spring
d.set(60, 14, 80, "orange_candle[candles=1,lit=false]")
for x, z in ((57, 77), (62, 77), (57, 82), (62, 82)):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, ("potted_red_tulip", "potted_white_tulip")[(x + z) % 2])


def oak(x, z, high, spread, seed):
    """An old tree, with limbs and a crown of several clumps."""
    for a in range(0, 2):
        for b in range(0, 2):
            d.box(x + a, 1, z + b, x + a, high, z + b, "wood_log[axis=y]")
    for a, b in ((-1, 0), (2, 1), (0, 2), (1, -1)):
        d.set(x + a, 1, z + b, "wood_log[axis=%s]" % ("x" if a in (-1, 2) else "z"))
    clumps = [(0.5, high + 2, 0.5, spread * 0.62)]
    for i in range(5):
        turn = math.radians(i * 72 + seed * 31)
        ex, ez, ey = x + 0.5 + math.cos(turn) * spread * 0.62, z + 0.5 + math.sin(turn) * spread * 0.62, high - 1 + (i * seed) % 3
        for step in range(1, 9):
            t = step / 8
            d.set(round(x + 0.5 + (ex - x - 0.5) * t), round(high - 3 + (ey - high + 3) * t), round(z + 0.5 + (ez - z - 0.5) * t), "wood_log[axis=%s]" % ("x" if abs(math.cos(turn)) > 0.7 else "z"))
        clumps.append((ex - x, ey + 0.6, ez - z, spread * 0.5))
    for cx, cy, cz, rad in clumps:
        n = math.ceil(rad)
        for a in range(-n, n + 1):
            for y in range(-n, n + 1):
                for b in range(-n, n + 1):
                    px, py, pz = round(x + cx) + a, round(cy) + y, round(z + cz) + b
                    if math.sqrt(a * a + (y * 1.35) ** 2 + b * b) <= rad - 0.35 * rnd.random() and d.get(px, py, pz) is None:
                        d.set(px, py, pz, "wood_leaves[persistent=true]")


oak(50, 85, 7, 6.5, 2)                                                 # Older than the university
d.box(48, 1, 87, 48, 1, 87, "wood_stairs[facing=west,half=bottom]")
d.box(53, 1, 84, 53, 1, 86, stairs("wood", "west"))
d.set(48, 0, 85, "podzol")
d.set(52, 0, 88, "podzol")
d.set(52, 1, 88, "white_carpet")
# North-east lawn: chess, with pieces as tall as a child
for x in range(64, 72):
    for z in range(66, 74):
        d.set(x, 0, z, "polished_diorite" if (x + z) % 2 else "polished_blackstone")
MEN = {(64, 66): "wT", (66, 67): "wP", (67, 69): "wP", (69, 66): "wK", (70, 68): "wP", (65, 70): "wB", (67, 72): "bB", (68, 71): "bP", (65, 73): "bT", (70, 72): "bK", (71, 71): "bP", (66, 71): "bP"}
for (x, z), man in MEN.items():
    base, wall_ = ("smooth_quartz", "diorite_wall") if man[0] == "w" else ("polished_blackstone", "polished_blackstone_wall")
    if man[1] == "P":
        d.set(x, 1, z, wall_)
    else:
        d.set(x, 1, z, base)
        d.set(x, 2, z, wall_)
        d.set(x, 3, z, {"T": base, "K": "gold_block" if man[0] == "w" else "iron_block", "B": wall_}[man[1]])
for z in (67, 72):
    d.set(73, 1, z, stairs("wood", "east"))
# North-west: a sundial that students can stand on
for i in range(9):
    turn = math.radians(180 + i * 22.5)
    x, z = round(51 + math.cos(turn) * 4), round(72 + math.sin(turn) * 4)
    d.set(x, 0, z, "trim")
    d.set(x, 1, z, slab("trim"))
disc(51, 72, 1.6, 0, "paving_2")
for i in range(3):
    d.set(51, 1 + i, 72 - i, stairs("trim", "north"))
    if i < 2:
        d.box(51, 1, 71 - i, 51, 1 + i, 71 - i, "trim")
# South-east: hats in the air an hour ago; chairs for a graduation and a white canopy
for x in range(64, 73):
    for z in range(85, 94):
        if x in (64, 72) and z in (87, 93):
            d.box(x, 1, z, x, 4, z, "birch_fence")
for x in range(63, 74):
    for z in range(86, 95):
        edge = min(x - 63, 73 - x, z - 86, 94 - z)
        if edge == 0:
            d.set(x, 5, z, "white_wool_slab[type=bottom]" if (x + z) % 2 else "yellow_wool_slab[type=bottom]")
        elif edge <= 2:
            d.set(x, 5 + (edge > 1), z, "white_wool" if edge == 1 else "white_wool_slab[type=bottom]")
        elif edge <= 4:
            d.set(x, 6 if edge == 3 else 7, z, "white_wool" if edge == 3 else "white_wool_slab[type=bottom]")
d.box(66, 1, 93, 70, 1, 93, "wood_slab[type=bottom]")
d.set(68, 1, 93, "lectern[facing=north]")
for x in range(65, 72):
    for z in (87, 89, 91):
        if (x * 3 + z) % 8 and x != 68:
            d.set(x, 1, z, "birch_stairs[facing=north,half=bottom]")
            if (x * z) % 5 == 0:
                d.set(x, 2, z, "black_carpet")
for x, z in ((64, 83), (72, 84), (67, 84)):
    d.set(x, 1, z, "black_carpet")
for x, z in ((46, 68), (46, 92), (74, 76), (74, 83), (56, 65), (63, 65), (55, 94), (64, 95)):  # Lamps round the court
    d.box(x, 1, z, x, 3, z, "trim_wall")
    d.set(x, 4, z, LAMP)
    d.set(x, 5, z, slab("trim"))

# ================================================================================================ The open-air theatre, sunk between the court and the hangar

for z in range(65, 81):
    for x in range(78, 86):
        rim = x in (78, 85) or z in (65, 80)
        if rim:
            d.set(x, 0, z, "trim")
            continue
        level = -3 if z <= 71 else -3 + (z - 72) // 2 + 1
        level = min(level, 0)
        d.dig(x, level + 1, z, x, 0, z) if level < 0 else None
        d.set(x, level, z, "wood" if z <= 68 else "paving_2" if z <= 71 else "trim")
        d.box(x, -4, z, x, level - 1, z, "foundation") if level > -4 else None
        if z >= 72:
            if (z - 72) % 2 == 0 and x not in (81, 82):
                d.set(x, level, z, "foundation")
                d.set(x, level, z, stairs("trim", "south"))
            elif x in (81, 82) and (z - 72) % 2 == 0:
                d.set(x, level, z, stairs("trim", "south"))
for z in range(65, 81):
    for x in (78, 85):
        d.box(x, -4, z, x, -1, z, "foundation")
d.box(78, -4, 65, 85, -1, 65, "foundation")
d.box(79, -2, 66, 84, -2, 68, slab("wood"))                            # The stage, and a painted sea with a boat of planks
d.box(78, 1, 65, 85, 4, 65, lambda x, y, z: "light_blue_concrete" if y > 2 else "blue_concrete" if (x + y) % 3 else "cyan_concrete")
d.box(78, 5, 65, 85, 5, 65, slab("trim"))
d.box(78, 1, 65, 78, 4, 65, "accent")
d.box(85, 1, 65, 85, 4, 65, "accent")
d.box(79, -1, 65, 84, 0, 65, "blue_concrete")
d.set(83, 4, 65, "yellow_concrete")
for x in range(80, 84):
    d.set(x, -1, 67, "wood_stairs[facing=%s,half=top]" % ("west" if x == 80 else "east") if x in (80, 83) else "wood_slab[type=top]")
d.box(82, 0, 67, 82, 2, 67, "wood_fence")
d.box(81, 1, 67, 81, 2, 67, "white_wool")
d.set(81, 0, 67, "white_wool_stairs[facing=east,half=top]")
d.loot(84, -1, 66, "home", "south")
for x, z in ((79, 75), (83, 77), (84, 73)):
    d.set(x, -3 + (z - 72) // 2 + 2, z, ("red_carpet", "yellow_carpet", "white_carpet")[x % 3])
for z in range(66, 81):
    for x in (78, 85):
        d.set(x, 1, z, "wood_leaves[persistent=true]")
d.clear(79, 1, 80, 84, 1, 80)

# ================================================================================================ Towards the street

# A maze of yew between the gate and the union; the way through is not the way to the middle
WX, WZ, WW, WH = 69, 99, 17, 13
open_ = {(1, 1)}
trail = [(1, 1)]
while trail:
    cx, cz = trail[-1]
    ways = [(a, b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)) if 0 < cx + a < WW - 1 and 0 < cz + b < WH - 1 and (cx + a, cz + b) not in open_]
    if not ways:
        trail.pop()
        continue
    a, b = ways[(len(open_) * 7 + cx * 3 + cz) % len(ways)]
    open_ |= {(cx + a // 2, cz + b // 2), (cx + a, cz + b)}
    trail.append((cx + a, cz + b))
open_ |= {(x, z) for x in (7, 8, 9) for z in (5, 6, 7)} | {(3, 0), (13, WH - 1)}
for i in range(WW):
    for k in range(WH):
        x, z = WX + i, WZ + k
        if (i, k) in open_:
            d.set(x, 0, z, "cobbles")
        else:
            d.set(x, 0, z, "grass")
            d.box(x, 1, z, x, 2 if (i, k) != (0, 0) else 3, z, "wood_leaves[persistent=true]")
            if i % 8 == 0 and k % 12 == 0:
                d.box(x, 3, z, x, 4, z, "wood_leaves[persistent=true]")
for i, k in ((2, 0), (4, 0), (12, 12), (14, 12)):
    d.box(WX + i, 1, WZ + k, WX + i, 3, WZ + k, "trim")
    d.set(WX + i, 4, WZ + k, slab("trim"))
d.set(WX + 8, 1, WZ + 6, "trim")
d.set(WX + 8, 2, WZ + 6, "trim_wall")
d.set(WX + 8, 3, WZ + 6, "gold_block")
d.loot(WX + 9, 1, WZ + 5, "treasure", "west")
d.set(WX + 7, 1, WZ + 7, stairs("wood", "south"))

# West of the gate: a coffee cart under a tree, bicycles by the dozen
for x in range(43, 52):
    for z in range(99, 113):
        if d.get(x, 1, z) is None:
            d.set(x, 0, z, "cobbles" if z < 107 and x < 50 else "paving_2")
d.box(45, 1, 100, 47, 1, 100, "wood_slab[type=top]")
d.box(45, 1, 101, 47, 1, 101, "red_wool")
d.box(45, 2, 101, 45, 3, 101, "birch_fence")
d.box(47, 2, 101, 47, 3, 101, "birch_fence")
d.box(44, 4, 100, 48, 4, 102, lambda x, y, z: ("red_wool_slab" if x % 2 else "white_wool_slab") + "[type=bottom]")
d.set(46, 2, 101, "brewing_stand")
d.set(45, 2, 100, candle("brown", 2))
d.loot(46, 1, 99, "kitchen", "south")
for x, z in ((44, 104), (48, 105)):
    table(x, 1, z)
    seat(x, 1, z - 1, "south")
    seat(x + 1, 1, z, "west")
for x in range(43, 50):
    if x not in (45,):
        d.set(x, 1, 108, "iron_trapdoor[facing=west,half=bottom,open=true]" if x % 2 else BARS)
        d.set(x, 1, 109, "iron_trapdoor[facing=east,half=bottom,open=true]") if x % 3 else None
# In front of the museum: beds, flags, a bone from a very large animal to sit on
for x in range(1, 30):
    for z in range(111, 117):
        if d.get(x, 1, z) is None and d.get(x, 0, z) in ("grass", None, "paving"):
            if 19 <= x <= 27:
                d.set(x, 0, z, "paving_2" if x in (19, 27) else "paving")
            elif z in (111, 112):
                d.set(x, 0, z, "grass_block")
                d.set(x, 1, z, ("red_tulip", "orange_tulip", "dandelion", "wood_leaves[persistent=true]")[(x + z) % 4])
            else:
                d.set(x, 0, z, "paving")
for x, side in ((14, "south"), (32, "south")):
    for i, c in enumerate(("orange", "orange", "yellow")):
        d.set(x, 14 - i * 2, 111, c + "_wall_banner[facing=south]") if d.get(x, 14 - i * 2, 111) is None and d.get(x, 14 - i * 2, 110) else None
d.box(6, 1, 114, 10, 1, 114, "bone_block[axis=x]")
for z in (113, 115):
    d.set(5, 1, z, "bone_block[axis=z]")
    d.set(11, 1, z, "bone_block[axis=z]")
# Street trees, railings, a bus shelter, tables before the union
for x in (3, 16, 34, 42, 79, 87):
    d.set(x, 0, 116, "grass_block")
    d.tree(x, 1, 116, 5, 2.4)
for x in list(range(30, 50)) + list(range(69, 86)):
    if d.get(x, 1, 113) is None and x % 12:
        d.set(x, 1, 113, BARS) if x % 4 else d.box(x, 1, 113, x, 2, 113, "trim_wall")
for x in (82, 81, 80):
    d.clear(x, 1, 113, x, 2, 113)
d.box(70, 1, 114, 77, 3, 114, lambda x, y, z: "trim" if x in (70, 77) else GLASS)
d.box(69, 4, 114, 78, 4, 116, slab("roof"))
d.box(70, 1, 116, 70, 3, 116, "trim_wall")
d.box(77, 1, 116, 77, 3, 116, "trim_wall")
d.box(72, 1, 115, 75, 1, 115, stairs("wood", "north"))
d.set(71, 1, 115, "brown_shulker_box")
d.box(79, 1, 118, 79, 3, 118, POST)
d.set(79, 4, 118, "yellow_concrete")
for i, x in enumerate((92, 97, 101, 109, 113)):
    c = ("orange", "yellow")[i % 2]
    d.box(x, 1, 115, x, 3, 115, "wood_fence")
    d.box(x - 1, 4, 114, x + 1, 4, 116, c + "_wool_slab[type=bottom]")
    d.set(x, 4, 115, c + "_wool")
    seat(x - 1, 1, 115, "east") if i != 2 else d.set(x - 1, 1, 116, "wood_stairs[facing=south,half=bottom]")
    seat(x + 1, 1, 115, "west")
    d.set(x, 1, 114, "wood_slab[type=top]")
d.box(89, 0, 112, 118, 0, 116, "paving_2")
for x, z in ((64, 115), (55, 115), (27, 114), (19, 114), (88, 100), (88, 70), (88, 60), (42, 20), (87, 20)):  # Street lamps
    if d.get(x, 1, z) is None:
        d.box(x, 1, z, x, 4, z, "trim_wall")
        d.set(x, 5, z, LAMP)
        d.set(x, 6, z, slab("trim"))

# The edges: a yew hedge to the west, a row of pines to the east, wild corners
for z in range(8, 110):
    if d.get(1, 1, z) is None and z not in (16, 25, 29, 33, 34, 35, 72, 73, 74, 75):
        d.box(1, 1, z, 1, 1 + (z % 9 == 0), z, "wood_leaves[persistent=true]")
for z in range(47, 113, 7):
    if all(d.get(117, y, z) is None for y in range(1, 8)):
        d.set(117, 0, z, "podzol")
        d.box(117, 1, z, 117, 6, z, "wood_log[axis=y]")
        for y in range(2, 9):
            reach = 1.6 if y % 2 == 0 and y < 7 else 1
            for a in range(-1, 2):
                for b in range(-1, 2):
                    if math.hypot(a, b) <= reach and d.get(117 + a, y, z + b) is None:
                        d.set(117 + a, y, z + b, "wood_leaves[persistent=true]")
for x in range(1, 119):                                                # What is left is lawn, never quite plain
    for z in range(1, 113):
        if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and not (62 < x < 75 and 63 < z < 96) and not (96 < x < 118 and z < 46):
            k = (x * 31 + z * 17 + x * z * 7) % 23
            if k in (1, 5):
                d.set(x, 1, z, "short_grass")
            elif k == 9:
                d.set(x, 1, z, ("dandelion", "oxeye_daisy", "azure_bluet")[(x + z) % 3])

# ================================================================================================ And the whole of it again, a twelfth of the size, on the architects' table

x1, z1, x2, z2 = MODEL
heights = {}
for (x, y, z), block in list(d.blocks.items()):
    if block not in ("air", None) and "leaves" not in block and y > heights.get((x, z), (0, ""))[0]:
        heights[x, z] = (y, block)
d.box(x1, 7, z1, x2, 7, z2, "wood")
d.box(x1, 6, z1, x2, 6, z2, "dark_oak_planks")
for i in range(10):
    for k in range(10):
        tile = sorted((heights.get((x, z), (0, "grass")) for x in range(i * 12, i * 12 + 12) for z in range(k * 12, k * 12 + 12)), key=lambda t: t[0])
        tall, block = tile[int(len(tile) * 0.8)]
        tall = min(tall, tile[int(len(tile) * 0.55)][0] + 14)
        half = round(tall / 6)
        paint = "light_gray_concrete" if "roof" in block else "white_concrete"
        if half <= 0:
            d.set(x1 + i, 8, z1 + k, ("lime_carpet" if (i + k) % 3 else "green_carpet") if sum("grass" == d.get(x, 0, z) for x in range(i * 12, i * 12 + 12) for z in range(k * 12, k * 12 + 12)) > 50 else "white_carpet")
            continue
        for y in range(half // 2):
            d.set(x1 + i, 8 + y, z1 + k, "white_concrete" if y < half // 2 - 1 or half % 2 else paint)
        if half % 2:
            d.set(x1 + i, 8 + half // 2, z1 + k, paint + "_slab[type=bottom]")
tx, tz = x1 + 4, z1 + 4                                                # The tower stands up, of course
d.box(tx, 8, tz, tx, 10, tz, "white_concrete")
d.set(tx, 11, tz, "diorite_wall")
d.set(tx, 12, tz, "lightning_rod[facing=up]") if d.get(tx, 12, tz) is None else None
d.save()
