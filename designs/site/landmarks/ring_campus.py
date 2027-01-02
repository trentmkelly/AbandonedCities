"""Laboratory and offices beside the ring hall.

  North-west  two storeys: laboratories below, the control room above | North-east  a tower with stairs and the clock wall
  East        canteen below, offices above, a terrace on top | South-west  the lecture hall, a drum sunk into the ground, and the library between it and the rest
  Middle      a lawn with a ring of stones | South  bicycles | Under the north wing  a cellar with a very good door

  Floors  -5 cellar | 0 | 5 | 10 | 15 | 20 roof of the tower
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ring_kit import *
from kit import Design

d = Design("ring_campus", "Ring campus", size=57, world="site")
BLACK = "black_concrete"
LX, LZ, LR = 13, 37, 11                                           # the lecture hall
SX, SZ = 34, 32                                                   # the ring of stones
MISSING = 1                                                       # of twelve, clockwise from the north

# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 56, 0, 56, "grass")
d.box(26, 0, 15, 28, 0, 56, "paving"), d.box(29, 0, 42, 30, 0, 56, "paving")
d.box(20, 0, 15, 41, 0, 17, "paving")
d.box(26, 0, 42, 56, 0, 46, "paving"), d.box(40, 0, 17, 41, 0, 46, "paving")
d.box(30, 0, 48, 54, 0, 55, "paving_2")
d.box(24, 0, 36, 26, 0, 40, "paving")
d.box(0, 0, 0, 56, 0, 1, "gravel"), d.box(55, 0, 0, 56, 0, 41, "gravel"), d.box(0, 0, 0, 0, 0, 24, "gravel")
for z in range(18, 42):                                           # worn by people who would not walk around
    for x in range(29, 40):
        if abs((x - 30) * 3 - (z - 18)) < 2 and math.hypot(x - SX, z - SZ) > 3:
            d.set(x, 0, z, "dirt_path")


def facade(side, plane, a1, a2, floors, top, bay=5, glass=True, start=0, skip=()):
    """A wall with piers in front of it. Between them wide windows over a sill, a band of panels under each floor."""
    dx, dz = SIDES[side]

    def put(a, y, out, block):
        d.set(plane + dx * out if dx else a, y, a if dx else plane + dz * out, block)
    for a in range(a1, a2 + 1):
        pier = (a - a1 - start) % bay == 0 or a == a2
        for y in range(1, top + 1):
            floor = max((f for f in floors if f < y), default=0)
            if (a, floor) in skip:
                continue
            if pier:
                put(a, y, 0, "wall"), put(a, y, 1, "foundation" if y == 1 else "accent")
            elif y in floors or y == top:
                put(a, y, 0, "trim"), put(a, y, 1, slab("trim", top=True))
            elif y - floor == 1 or not glass:
                put(a, y, 0, "wall")
            elif y - floor == 2:
                put(a, y, 0, "glass"), put(a, y - 1, 1, slab("trim", top=True))
            else:
                put(a, y, 0, "glass")
        if pier:
            put(a, top, 1, "trim")


def storey(x1, z1, x2, z2, y, floor, ceiling=WHITE):
    """A slab: what one walks on, with what one sees from below under it where there is room."""
    d.box(x1, y, z1, x2, y, z2, floor)


def tiles(a, b, step=1):
    return lambda x, y, z: a if (x // step + z // step) % 2 else b


# ------------------------------------------------------------------------------------------------ Masses

# North wing, west part: laboratories, and the control room on top
storey(4, 4, 30, 13, 0, tiles(SMOOTH, "polished_diorite", 2))
storey(3, 3, 31, 14, 5, tiles("cyan_terracotta", "light_gray_terracotta", 4))
d.box(3, 17, 3, 31, 17, 14, "flat_roof"), d.box(4, 16, 4, 30, 16, 13, WHITE)
d.walls(3, 0, 3, 31, 0, 14, "foundation")
facade("north", 3, 3, 31, (0, 5), 17, bay=4, glass=False)
for a in range(3, 31, 4):                                         # laboratory windows to the north
    d.box(a + 1, 3, 3, a + 3, 4, 3, "glass")
facade("west", 3, 3, 14, (0, 5), 17, bay=11, glass=False)
d.box(3, 2, 6, 3, 4, 11, "glass")
facade("south", 14, 3, 31, (0, 5), 17, bay=4)
for a in range(3, 31):                                            # above, the control room has only a strip of light
    if (a - 3) % 4:
        for y in range(6, 17):
            d.set(a, y, 14, "glass" if y in (14, 15) else "wall")
        d.set(a, 6, 15, None)
        d.set(a, 13, 15, slab("trim", top=True))
        d.blocks.pop((a, 6, 15), None)
d.box(3, 18, 3, 31, 18, 14, None), d.walls(3, 18, 3, 31, 18, 14, "trim_slab[type=bottom]")
# North wing, middle: offices, three storeys
for y, floor in ((0, tiles(SMOOTH, "polished_diorite", 2)), (5, "floor"), (10, "floor")):
    storey(32, 4, 41, 13, y, floor)
d.box(32, 15, 3, 41, 15, 14, "flat_roof"), d.box(32, 14, 4, 41, 14, 13, WHITE)
facade("north", 3, 32, 41, (0, 5, 10), 15, bay=5)
facade("south", 14, 32, 41, (0, 5, 10), 15, bay=5)
d.walls(31, 16, 3, 42, 16, 14, None), d.box(32, 16, 3, 41, 16, 3, "trim_slab"), d.box(32, 16, 14, 41, 16, 14, "trim_slab")
d.box(31, 1, 3, 31, 4, 3, "wall")
# The tower
for y in (0, 5, 10, 15):
    storey(42, 4, 52, 13, y, tiles(SMOOTH, "polished_diorite", 2) if y == 0 else tiles("light_gray_terracotta", "white_terracotta", 1) if y == 10 else "floor")
d.box(42, 20, 3, 53, 20, 14, "flat_roof"), d.box(43, 19, 4, 52, 19, 13, WHITE)
facade("north", 3, 42, 53, (0, 5, 10, 15), 20, bay=11)
facade("east", 53, 3, 14, (0, 5, 10, 15), 20, bay=11)
facade("west", 42, 3, 14, (0, 5, 10, 15), 20, bay=11)
d.box(42, 1, 4, 42, 14, 13, WHITE), d.box(41, 0, 3, 41, 20, 3, None)
facade("south", 14, 42, 53, (0, 5, 10, 15), 20, bay=11, glass=False)
d.walls(42, 21, 3, 53, 21, 14, "trim_slab")
for y in range(1, 15):                                            # piers that would stand inside the office wing
    for z in (3, 14):
        d.set(41, y, z, "wall") if y > 0 else None
# East wing: canteen and offices, a terrace on top
storey(43, 15, 52, 37, 0, tiles("white_terracotta", "orange_terracotta", 1))
storey(42, 15, 53, 38, 5, "floor")
d.box(42, 10, 15, 53, 10, 38, "paving"), d.box(43, 9, 15, 52, 9, 37, WHITE)
d.walls(42, 0, 15, 53, 0, 38, "foundation")
facade("west", 42, 15, 38, (0, 5), 10, bay=4, start=3)
facade("east", 53, 15, 38, (0, 5), 10, bay=4, start=3)
facade("south", 38, 42, 53, (0, 5), 10, bay=11)
for z in range(15, 39):
    for x in (42, 53):
        d.set(x, 11, z, "glass_pane" if z % 4 else "trim_wall")
for x in range(42, 54):
    d.set(x, 11, 38, "glass_pane" if x % 4 else "trim_wall")
# The library, between the drum and the north wing
storey(7, 15, 19, 27, 0, "floor")
d.box(6, 6, 15, 20, 6, 27, "flat_roof"), d.box(7, 5, 15, 19, 5, 27, WHITE)
d.box(6, 0, 15, 6, 0, 27, "foundation"), d.box(20, 0, 15, 20, 0, 27, "foundation")
facade("west", 6, 15, 27, (0,), 6, bay=4)
facade("east", 20, 15, 27, (0,), 6, bay=4)
d.box(6, 7, 15, 6, 7, 27, "trim_slab"), d.box(20, 7, 15, 20, 7, 27, "trim_slab")

# ------------------------------------------------------------------------------------------------ The lecture hall


def tier(x, z):
    """The floor of the lecture hall sinks towards the speaker."""
    return max(-4, min(0, -((z - 30) // 2)))


TOP = 11
for x in range(1, 26):
    for z in range(25, 50):
        r = math.hypot(x - LX, z - LZ)
        if r <= 10.4:
            f = tier(x, z)
            d.box(x, -5, z, x, f, z, "floor" if f > -4 else "wood")
            d.dig(x, f + 1, z, x, 0, z)
            for y in range(1, TOP + 1):
                d.blocks.pop((x, y, z), None)
        elif r <= 11.4:
            angle = math.degrees(math.atan2(x - LX, LZ - z)) % 360
            d.box(x, -5, z, x, 0, z, "foundation")
            fin = angle % 20 < 5.6
            for y in range(1, TOP + 1):
                d.set(x, y, z, "foundation" if y == 1 else "wall" if fin or y < 7 else "trim" if y == TOP else "glass")
        elif r <= 12.4:
            angle = math.degrees(math.atan2(x - LX, LZ - z)) % 360
            if angle % 20 < 5.6 and not (z < 28):
                d.box(x, 1, z, x, TOP, z, "accent"), d.set(x, 1, z, "foundation")
            if z >= 28 or abs(x - LX) > 8:
                d.set(x, TOP, z, "trim"), d.set(x, 6, z, slab("trim", top=True)) if d.get(x, 6, z) is None else None
for x in range(1, 26):                                            # its roof: a flat cap, with a ring of glass in it
    for z in range(25, 50):
        r = math.hypot(x - LX, z - LZ)
        if r <= 11.4:
            rise = 3.4 * math.sqrt(max(0, 1 - (r / 12) ** 2))
            y = TOP + 1 + int(rise)
            edge = max(int(3.4 * math.sqrt(max(0, 1 - ((r + 1.6) / 12) ** 2))), 0)
            d.box(x, TOP + 1 + min(edge, int(rise)), z, x, y, z, "glass" if 3.2 < r < 4.6 else "roof")
            if rise % 1 > 0.5:
                d.set(x, y + 1, z, slab("roof") if not 3.2 < r < 4.6 else None)
            if 4.6 < r <= 10.4:
                d.set(x, TOP, z, WHITE if round(r) % 3 else LAMP if (x + z) % 2 == 0 else "wood")
d.box(LX, TOP + 5, LZ, LX, TOP + 7, LZ, "lightning_rod[facing=up]")
# Four rows of benches, an aisle down the middle
for n, z in enumerate((30, 32, 34, 36)):
    for x in range(3, 24):
        r = math.hypot(x - LX, z - LZ)
        if 12 <= x <= 14:
            if n:
                d.set(x, 1 - n, z, stairs("wood", "north"))
        elif math.hypot(x - LX, z - LZ) < 9.4 and math.hypot(x - LX, z + 1 - LZ) < 9.4 and x < 20:
            d.set(x, 1 - n, z, stairs("warped", "north"))
            d.set(x, 1 - n, z + 1, "smooth_quartz_slab[type=top]")
            if (x * 5 + z) % 9 == 0:
                d.set(x, 2 - n, z + 1, ["flower_pot", "light_gray_carpet", "candle[candles=1,lit=false]"][(x + n) % 3])
for x in (12, 13, 14):
    d.set(x, -3, 38, stairs("wood", "north"))
d.box(6, -4, 44, 20, -4, 47, None)
for x in range(6, 21):                                            # the great blackboard
    for z in range(44, 48):
        if math.hypot(x - LX, z - LZ) <= 10.4 and z == 46:
            d.box(x, -3, z, x, 4, z, "wood"), d.box(x, -2, z, x, 3, z, "black_concrete")
for i in range(16):                                               # a circle, something that leaves it, a few small things
    a = math.radians(22.5 * i)
    if i != 2:
        d.set(round(10 + 2.3 * math.sin(a)), round(0.5 + 2.3 * math.cos(a)), 46, WHITE)
d.line(13, 2, 46, 18, -1, 46, "light_gray_concrete"), d.set(18, 2, 46, "cyan_concrete"), d.box(15, 3, 46, 18, 3, 46, WHITE), d.set(13, 2, 46, "cyan_concrete")
d.box(15, -3, 42, 17, -3, 42, "wood_slab[type=top]"), d.set(15, -2, 42, "flower_pot"), d.set(17, -2, 42, "stone_pressure_plate"), d.set(16, -3, 43, stairs("wood", "south"))
d.box(9, -3, 43, 9, -3, 43, "wood_fence"), d.set(9, -2, 43, "lectern[facing=north]")
d.set(5, -3, 42, "barrel[facing=up]")
d.box(6, 2, 48, 20, 11, 49, lambda x, y, z: None if z == 49 and not 7 <= x <= 19 else "accent" if y > 2 else "trim")
d.box(6, 11, 49, 20, 11, 50, slab("trim"))
sign(lambda a, y, block: d.set(a, y, 50, block), 11, 7, r=3, gap=4)
# Doors: from the library, and from the path
d.clear(12, 1, 26, 14, 3, 27), d.box(12, 0, 26, 14, 0, 28, "floor")
for z in range(36, 41):
    for x in range(22, 27):
        if 37 <= z <= 38:
            d.clear(x, 1, z, x, 3, z)
for x in range(20, 26):                                           # steps down from the side door
    f = {25: 0, 24: 0, 23: -1, 22: -2, 21: -3, 20: -4}[x]
    for z in (37, 38):
        d.dig(x, f + 1, z, x, 0, z), d.clear(x, 1, z, x, 3, z)
        d.box(x, -5, z, x, f, z, "wood")
        if x < 24:
            d.set(x, f + 1, z, stairs("wood", "east"))
d.box(25, 4, 36, 26, 4, 39, "trim"), d.box(25, 1, 36, 25, 3, 36, "trim"), d.box(25, 1, 39, 25, 3, 39, "trim"), d.set(26, 3, 37, None)

# ------------------------------------------------------------------------------------------------ Stairs


def climb(x, z, y):
    """From the floor on layer y to the next, towards the north."""
    flight(d, x, y + 1, z, "north", 5, width=2, material="polished_andesite", room=4)
    for i in range(5):
        for a in (x, x + 1):
            for up in range(1, 5):
                if y + 1 + i + up > 0:
                    d.blocks.pop((a, y + 1 + i + up, z - i), None)


for y in (0, 5, 10, 15):
    climb(51, 11, y)
    d.box(50, y + 1, 7, 50, y + 2, 11, lambda x, yy, z: CYAN if yy == y + 1 else BARS)
    if y:
        d.box(50, y + 1, 7, 50, y + 1, 11, BARS), d.clear(50, y + 2, 7, 50, y + 2, 11)
        d.box(51, y + 1, 12, 52, y + 1, 12, None)
d.box(50, 21, 7, 50, 21, 11, BARS), d.box(51, 21, 12, 52, 21, 12, BARS), d.box(50, 21, 12, 50, 21, 12, BARS)
for y in (4, 9, 14, 19):
    d.set(46, y, 7, LAMP), d.set(46, y, 11, LAMP)

# ------------------------------------------------------------------------------------------------ The ground floor of the north wing

d.box(4, 1, 9, 24, 4, 9, WHITE)                                   # rooms to the north, a corridor to the south
d.box(34, 1, 9, 41, 4, 9, WHITE)
for x in (13, 24, 34):
    d.box(x, 1, 4, x, 4, 9, WHITE)
for x in (11, 22, 36):
    d.clear(x, 1, 9, x + 1, 3, 9)
d.clear(42, 1, 10, 42, 3, 12), d.clear(28, 1, 14, 29, 4, 14), d.box(27, 1, 14, 30, 4, 14, lambda x, y, z: "glass_pane" if x in (27, 30) else None)
for x in range(27, 31):
    d.clear(x, 1, 15, x, 4, 15)
d.box(25, 5, 15, 32, 5, 18, "trim"), d.box(25, 6, 15, 32, 6, 18, slab("trim"))
for x in (25, 32):
    d.box(x, 1, 18, x, 4, 18, "accent")
d.box(28, 5, 16, 29, 5, 17, LAMP)
d.clear(12, 1, 14, 15, 3, 14), d.box(12, 0, 14, 15, 0, 14, SMOOTH)   # to the library
d.box(27, 0, 14, 30, 0, 14, SMOOTH)


def board(x1, x2, z, y, seed, out=1):
    """A blackboard on a wall, full of shapes. People look at it from the south."""
    d.box(x1, y, z, x2, y + 2, z, BLACK)
    for x in range(x1, x2 + 1):
        n = (x * 7 + seed * 5) % 11
        if n in (0, 4):
            d.set(x, y + n % 3, z, WHITE)
        elif n == 2:
            d.set(x, y + 1, z, "black_glazed_terracotta[facing=north]")
        elif n == 7:
            d.set(x, y + 2, z, "light_gray_concrete"), d.set(x, y, z, CYAN)
        elif n in (5, 9):
            d.set(x, y + 1, z + out, lever("wall", "south") if n == 5 else button("wall", "south"))
        elif n == 8:
            d.set(x, y, z, "chiseled_deepslate"), d.set(x, y + 2, z, WHITE)
    for x in range(x1, x2 + 1, 2):
        if d.get(x, y - 1, z + out) is None:
            d.set(x, y - 1, z + out, "iron_trapdoor[facing=south,half=top,open=false]")


board(4, 10, 9, 2, 1), board(14, 21, 9, 2, 2), board(38, 41, 9, 2, 3)
for x in range(6, 41, 5):
    d.set(x, 5, 11, LAMP)
# Laboratory one: cold things. Laboratory two: benches full of wire
for x in range(5, 12):
    d.set(x, 1, 4, "smooth_quartz"), d.set(x, 2, 4, ["brewing_stand", None, "stone_pressure_plate", "flower_pot", None, lever("floor"), "brewing_stand"][x - 5])
d.box(7, 1, 7, 10, 1, 7, "smooth_quartz"), d.set(7, 2, 7, "cauldron"), d.set(9, 2, 7, "grindstone[face=floor,facing=east]"), d.set(10, 2, 7, LAMP)
d.box(4, 1, 7, 4, 3, 8, "packed_ice"), d.set(5, 1, 8, COPPER), d.set(5, 2, 8, "lightning_rod[facing=up]")
d.set(8, 1, 8, stairs("wood", "south"))
d.loot(12, 1, 4, "medical", "west")
for x in range(14, 24):
    d.set(x, 1, 4, "wood"), d.set(x, 2, 4, [LAMP, "observer[facing=south]", None, "repeater[facing=east]", "repeater[facing=west]", stairs("polished_blackstone", "north"), None, "observer[facing=south]", "flower_pot", COPPER][x - 14])
d.box(16, 1, 6, 20, 1, 6, "wood"), d.set(16, 2, 6, "comparator[facing=east]"), d.set(18, 2, 6, LAMP), d.set(20, 2, 6, COPPER)
d.set(17, 1, 7, stairs("wood", "south")), d.set(20, 1, 7, stairs("wood", "south"))
d.loot(14, 1, 7, "tools", "east")
# The foyer: a desk, a bench, a piece of the machine on a stand
d.box(26, 1, 6, 32, 1, 6, "smooth_quartz"), d.box(26, 1, 5, 26, 1, 6, "smooth_quartz"), d.box(28, 1, 6, 30, 1, 6, CYAN)
d.set(29, 1, 5, stairs("wood", "north")), d.set(31, 2, 6, "flower_pot"), d.set(27, 2, 6, stairs("polished_blackstone", "south"))
d.box(25, 1, 4, 33, 4, 4, lambda x, y, z: PALE if y < 4 else WHITE)
sign(lambda a, y, block: d.set(a, y, 4, block), 28, 3, r=1, gap=2)
for x in (25, 26):
    d.set(x, 1, 13, stairs("wood", "south"))
for y, zz in ((5, 11), (10, 11)):
    d.set(37, y, zz, LAMP)
# The office beside the stairs: nobody has cleared this desk
d.box(36, 1, 5, 38, 1, 5, "wood_slab[type=top]"), d.set(37, 1, 4, stairs("dark_oak", "north")), d.set(36, 2, 5, stairs("polished_blackstone", "south")), d.set(38, 2, 5, "flower_pot")
d.box(40, 1, 4, 41, 3, 4, "bookshelf"), d.box(41, 1, 5, 41, 3, 6, "bookshelf"), d.set(35, 1, 8, "potted_fern"), d.set(40, 1, 7, "light_gray_carpet")

# ---- The cellar
d.box(24, -5, 3, 42, -1, 14, "foundation")
d.box(25, -5, 4, 41, -5, 13, tiles("cobblestone", "stone", 1))
d.dig(25, -4, 4, 41, -1, 13)
flight(d, 36, -4, 12, "east", 5, width=2)
for x in range(36, 41):
    for z in (12, 13):
        for y in range(1, 4):
            d.blocks.pop((x, y, z), None)
d.box(35, 1, 12, 35, 1, 13, BARS), d.box(35, 1, 11, 40, 1, 11, BARS)
d.box(35, 0, 12, 35, 0, 13, SMOOTH)
for x in (29, 33):                                                # shelves, pipes, a boiler
    d.box(x, -4, 5, x, -2, 9, lambda xx, y, z: "bookshelf" if (y + z) % 3 else "barrel[facing=east]")
d.box(25, -1, 5, 41, -1, 5, CUT), d.box(25, -1, 12, 34, -1, 12, chain("x"))
d.box(37, -4, 4, 40, -2, 7, COPPER), d.set(38, -3, 8, "grindstone[face=wall,facing=south]"), d.set(39, -3, 8, lever("wall", "south")), d.box(38, -1, 5, 39, -1, 5, CUT)
d.loot(29, -4, 10, "books", "south"), d.box(25, -4, 12, 26, -4, 13, "barrel[facing=up]"), d.set(25, -3, 13, "barrel[facing=up]")
for x in (27, 31, 35):
    d.set(x, 0, 9, LAMP)
# The door. West wall, by itself
d.box(23, -5, 6, 24, 0, 10, "polished_blackstone_bricks")
d.box(24, -4, 7, 24, -1, 9, "chiseled_polished_blackstone"), d.box(24, -4, 7, 24, -2, 7, "quartz_pillar[axis=y]"), d.box(24, -4, 9, 24, -2, 9, "quartz_pillar[axis=y]")
d.box(25, -5, 7, 26, -5, 9, "polished_blackstone"), d.set(25, -5, 8, "chiseled_quartz_block")
d.door(24, -4, 8, "west", material="dark_oak")
d.set(24, -2, 8, "gold_block"), d.set(25, -1, 8, LAMP)
d.dig(23, -4, 8, 23, -3, 8), d.set(23, -5, 8, "chiseled_quartz_block"), d.box(22, -4, 8, 22, -3, 8, "polished_blackstone"), d.set(23, -2, 8, "polished_blackstone")
for z in (6, 10):
    d.set(25, -4, z, "polished_blackstone_wall")

# ------------------------------------------------------------------------------------------------ The control room

d.box(4, 6, 4, 30, 16, 4, GREY)
PICTURE = [(1, 0), (2, 0), (3, 0), (0, 1), (0, 2), (0, 3), (4, 1), (4, 2), (4, 3), (1, 4), (2, 4)]   # (3, 4) is missing
for row in (0, 1):
    for n in range(4):
        x0, y0 = 6 + n * 6, 6 + row * 5 + (row > 0)
        d.box(x0, y0, 4, x0 + 4, y0 + 4, 4, BLACK)
        for i, j in PICTURE:
            d.set(x0 + i, y0 + j, 4, CYAN)
d.box(4, 5, 5, 30, 5, 5, BLACK)
d.box(4, 6, 10, 30, 6, 13, tiles("cyan_terracotta", "light_gray_terracotta", 4))      # the back rows stand higher
for a in (4, 15, 16, 30):
    d.set(a, 6, 9, stairs("polished_andesite", "south"))
for z, y in ((8, 6), (11, 7)):
    for x in range(6, 30):
        if x in (15, 16):
            continue
        d.set(x, y, z, "smooth_quartz" if x % 6 else PALE)
        k = (x + z) % 6
        if k in (1, 2, 4):
            d.set(x, y + 1, z, stairs("polished_blackstone", "north"))
        elif k == 3:
            d.set(x, y + 1, z, lever("floor")) if x % 4 else d.set(x, y + 1, z, "flower_pot")
        if k == 1 or k == 4:
            d.set(x, y, z + 1, stairs("dark_oak", "south"))
for x in (8, 14, 20, 26):
    d.box(x, 15, 7, x, 15, 13, LAMP)
d.box(31, 6, 4, 31, 15, 13, WHITE), d.clear(31, 7, 11, 31, 9, 12), d.box(31, 6, 11, 31, 6, 12, SMOOTH), d.box(32, 6, 11, 32, 6, 12, stairs("polished_andesite", "west"))
d.loot(4, 7, 13, "office", "east"), d.box(5, 7, 13, 7, 7, 13, "barrel[facing=north]")
d.box(28, 7, 13, 29, 7, 13, stairs("wood", "south")), d.set(30, 7, 13, "potted_fern")

# ------------------------------------------------------------------------------------------------ Offices, and boards along every corridor

for y in (5, 10):
    d.box(33, y + 1, 9, 41, y + 4, 9, WHITE), d.box(37, y + 1, 4, 37, y + 4, 8, WHITE)
    for x in (35, 39):
        d.clear(x, y + 1, 9, x, y + 2, 9)
    d.clear(42, y + 1, 10, 42, y + 3, 12)
    board(40, 41, 9, y + 2, y), board(36, 38, 9, y + 2, y + 1)
    for x1 in (32, 38):
        d.box(x1 + 1, y + 1, 5, x1 + 2, y + 1, 5, "wood_slab[type=top]"), d.set(x1 + 1, y + 2, 5, stairs("polished_blackstone", "south")), d.set(x1 + 2, y + 2, 5, "flower_pot" if x1 == 32 else "candle[candles=2,lit=false]")
        d.set(x1 + 1, y + 1, 4, stairs("dark_oak", "north"))
        d.box(x1 + 3, y + 1, 4, x1 + 3, y + 2 + (y > 5), 4, "bookshelf")
    d.set(36, y + 1, 8, "cyan_carpet")
d.box(31, 11, 4, 31, 14, 13, WHITE)
d.bed(33, 11, 7, "south", "gray"), d.loot(41, 11, 8, "home", "west")          # he slept here as well
for x in (33, 41):
    d.set(x, 11, 13, "potted_dead_bush" if x == 33 else "potted_azalea_bush")
# The tower rooms: seats around a board | a round table | the highest room, with a telescope
d.box(43, 1, 4, 43, 3, 7, lambda x, y, z: [PALE, CYAN, WHITE][z % 3]), d.box(44, 1, 4, 47, 1, 4, stairs("wood", "north"))
d.box(43, 6, 4, 43, 8, 8, BLACK)
for z, y in ((5, 7), (6, 8), (7, 7), (6, 6)):
    d.set(43, y, z, WHITE)
d.box(46, 6, 6, 47, 6, 7, "wood"), d.set(46, 7, 6, "flower_pot"), d.set(47, 7, 7, "white_carpet")
for x, z, s in ((46, 5, "north"), (47, 8, "south"), (48, 6, "east")):
    d.set(x, 6, z, stairs("wood", s))
d.box(43, 11, 4, 43, 13, 8, "bookshelf"), d.box(45, 11, 5, 48, 11, 6, "wood_slab[type=top]"), d.set(45, 12, 5, "white_carpet"), d.set(46, 12, 6, "light_gray_carpet"), d.set(48, 12, 5, "flower_pot")
d.set(46, 11, 4, stairs("wood", "north")), d.set(47, 11, 7, stairs("wood", "south"))
d.clear(43, 11, 14, 44, 12, 14), d.box(43, 13, 14, 44, 13, 14, "trim")       # out onto the terrace
d.set(44, 16, 5, "trim_wall"), d.set(44, 17, 5, "lightning_rod[facing=north]"), d.box(46, 16, 4, 48, 16, 4, stairs("wood", "north"))
d.box(43, 16, 13, 47, 17, 13, "bookshelf"), d.loot(48, 16, 13, "treasure", "north"), d.box(44, 16, 8, 46, 16, 10, "cyan_carpet"), d.set(45, 16, 9, "wood_slab[type=top]"), d.set(45, 17, 9, "flower_pot")

# ---- The clock wall. Four clocks, four times, and one of them has no hands
d.box(42, 13, 14, 53, 24, 14, GREY)
d.box(42, 24, 14, 53, 24, 14, "trim"), d.box(42, 24, 15, 53, 24, 15, slab("trim"))
for x in (42, 53):
    d.box(x, 11, 15, x, 12, 15, "accent")
HANDS = [((0, 1), (-1, 0)), ((1, 0), (0, -1)), None, ((-1, 0), (1, 1))]
for n, (cx, cy) in enumerate(((44, 21), (51, 21), (44, 15), (51, 15))):
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                d.set(cx + i, cy + j, 15, "smooth_quartz")
    d.set(cx, cy, 15, CYAN)
    if HANDS[n]:
        (a, b), (e, f) = HANDS[n]
        d.set(cx + a, cy + b, 15, BLACK), d.set(cx + 2 * a, cy + 2 * b, 15, BLACK), d.set(cx + e, cy + f, 15, BLACK)
d.box(46, 21, 6, 46, 23, 6, "trim_wall"), d.set(46, 24, 6, LAMP)               # on the roof
d.box(44, 21, 9, 47, 21, 9, stairs("wood", "south"))

# ------------------------------------------------------------------------------------------------ The canteen

d.box(42, 1, 15, 42, 4, 18, None)
d.clear(44, 1, 14, 48, 3, 14), d.box(44, 0, 14, 48, 0, 14, SMOOTH)
d.clear(42, 1, 28, 42, 3, 29), d.clear(41, 1, 27, 41, 1, 30), d.box(42, 0, 28, 42, 0, 29, SMOOTH)
d.box(43, 1, 31, 50, 1, 31, "smooth_quartz"), d.box(43, 4, 31, 52, 4, 31, LAMP)
for x, b in ((44, "flower_pot"), (46, "cake"), (48, "stone_pressure_plate"), (49, "stone_pressure_plate")):
    d.set(x, 2, 31, b)
d.box(43, 1, 37, 51, 1, 37, lambda x, y, z: ["smoker[facing=north,lit=false]", "smooth_quartz", "furnace[facing=north,lit=false]", "cauldron", "smooth_quartz", "barrel[facing=north]"][x % 6])
d.box(43, 3, 37, 52, 3, 37, lambda x, y, z: "spruce_trapdoor[facing=north,half=top,open=false]" if x % 3 else "barrel[facing=north]")
d.loot(52, 1, 37, "kitchen", "north"), d.box(46, 1, 34, 48, 1, 34, "smooth_quartz"), d.set(47, 2, 34, "flower_pot")
d.box(42, 1, 32, 42, 4, 37, lambda x, y, z: WHITE if y < 3 else None)


def table(x, z, n):
    d.set(x, 1, z, "wood_fence"), d.set(x, 2, z, "white_carpet" if n % 3 else "orange_carpet")
    d.set(x + 1, 1, z, "wood_fence"), d.set(x + 1, 2, z, "white_carpet" if n % 3 else "orange_carpet")
    d.set(x - 1, 1, z, stairs("wood", "west")), d.set(x + 2, 1, z, stairs("wood", "east"))


for n, (x, z) in enumerate(((45, 17), (45, 20), (45, 26), (49, 17), (49, 28), (45, 29))):
    table(x, z, n)
# The game: a board of four by four, both chairs still turned towards it
for x in range(48, 52):
    for z in range(21, 25):
        d.set(x, 1, z, "smooth_quartz" if (x + z) % 2 else BLACK)
for x, z, b in ((48, 22, "white_candle[candles=1,lit=false]"), (48, 24, "white_candle[candles=3,lit=false]"), (49, 21, "stone_button[face=floor,facing=north]"), (50, 23, "black_candle[candles=1,lit=false]"),
                (51, 21, "black_candle[candles=3,lit=false]"), (51, 22, "polished_blackstone_button[face=floor,facing=north]"), (49, 23, "stone_button[face=floor,facing=north]")):
    d.set(x, 2, z, b)
d.box(47, 1, 22, 47, 1, 22, stairs("wood", "west")), d.set(52, 1, 23, stairs("wood", "east")), d.set(52, 1, 21, "smooth_quartz_slab[type=top]"), d.set(52, 2, 21, "flower_pot")
for z in (18, 23, 28):
    d.set(47, 5, z, LAMP), d.set(50, 5, z, LAMP)
# Upstairs: a corridor to the west, three rooms
d.clear(44, 6, 14, 45, 8, 14)
d.box(46, 6, 15, 46, 8, 37, WHITE), d.box(46, 9, 15, 46, 9, 37, WHITE)
for z in (22, 30):
    d.box(47, 6, z, 52, 9, z, WHITE)
for n, z in enumerate((15, 23, 31)):
    d.clear(46, 6, z + 5, 46, 7, z + 5)
    d.box(46, 6, z + 1, 46, 8, z + 3, BLACK), d.set(46, 7, z + 2, [WHITE, "black_glazed_terracotta[facing=north]", CYAN][n]), d.set(46, 8, z + 1, WHITE), d.set(46, 6, z + 3, PALE)
    d.set(48, 6, z + 1, stairs("dark_oak", "north")), d.box(48, 6, z + 2, 50, 6, z + 2, "wood_slab[type=top]"), d.set(48, 7, z + 2, stairs("polished_blackstone", "south")), d.set(50, 7, z + 2, "flower_pot")
    d.box(52, 6, z + 4, 52, 7, z + 5, "bookshelf"), d.set(52, 6, z + 1, ["potted_fern", "potted_cactus", "barrel[facing=up]"][n])
    d.set(49, 9, z + 3, LAMP), d.set(44, 9, z + 3, LAMP)
d.loot(52, 6, 36, "office", "west")
# The terrace
for x, z in ((44, 20), (50, 20), (44, 32), (50, 32)):
    d.box(x, 11, z, x + 1, 11, z + 3, "trim"), d.box(x, 12, z, x + 1, 12, z + 3, "wood_leaves[persistent=true]")
d.box(47, 11, 24, 48, 11, 24, stairs("wood", "north")), d.box(47, 11, 28, 48, 11, 28, stairs("wood", "south")), d.box(47, 11, 26, 48, 11, 26, "wood_slab[type=top]"), d.set(47, 12, 26, "flower_pot")

# ------------------------------------------------------------------------------------------------ The library

d.clear(12, 1, 26, 14, 3, 27)
d.box(7, 1, 27, 11, 4, 27, "bookshelf"), d.box(15, 1, 27, 19, 4, 27, "bookshelf"), d.box(7, 1, 15, 10, 4, 15, "bookshelf"), d.box(17, 1, 15, 19, 4, 15, "bookshelf")
for z in (18, 21):
    d.box(7, 1, z, 9, 3, z, "bookshelf")
for z in (18, 21):
    d.box(17, 1, z, 19, 3, z, "bookshelf")
d.box(8, 1, 24, 9, 1, 24, "wood_slab[type=top]"), d.set(8, 2, 24, "candle[candles=1,lit=false]"), d.set(9, 2, 24, "white_carpet"), d.set(10, 1, 24, stairs("wood", "east")), d.set(7, 1, 24, stairs("wood", "west"))
d.set(18, 1, 24, stairs("wood", "east")), d.set(18, 1, 25, "bookshelf"), d.set(18, 2, 25, "flower_pot")
d.box(11, 1, 17, 15, 1, 25, lambda x, y, z: "red_carpet" if x in (12, 13, 14) else None)
d.loot(7, 1, 19, "books", "east"), d.set(16, 1, 20, "lectern[facing=west]")
for z in (17, 20, 23):
    d.set(13, 5, z, LAMP)

# ------------------------------------------------------------------------------------------------ Outside

# A ring of stones. Eleven of them
STONES = ["cobblestone", "mossy_cobblestone", "andesite", "stone", "cobblestone", "andesite"]
spots = [(round(SX + 5 * math.sin(math.radians(30 * i))), round(SZ - 5 * math.cos(math.radians(30 * i)))) for i in range(12)]
for i, (x, z) in enumerate(spots):
    if i == MISSING:
        d.set(x, 0, z, "coarse_dirt")
        continue
    h = [3, 0, 2, 3, 3, 2, 3, 3, 2, 3, 2, 3][i]
    for y in range(1, h + 1):
        d.set(x, y, z, STONES[(i * 5 + y) % 6])
for a, b in ((3, 4), (6, 7)):                                     # two of them still carry a lintel
    (x1, z1), (x2, z2) = spots[a], spots[b]
    for n in range(0, 7):
        d.set(round(x1 + (x2 - x1) * n / 6), 4, round(z1 + (z2 - z1) * n / 6), "andesite")
d.set(SX, 1, SZ, "andesite"), d.set(SX, 2, SZ, "flower_pot")
d.set(SX - 2, 1, SZ + 1, stairs("wood", "west")), d.set(SX + 1, 1, SZ + 2, stairs("wood", "south"))
# Bicycles by the dozen
COLOURS = ["red", "light_blue", "white", "yellow", "black", "lime", "gray", "orange", "blue", "green", "cyan", "brown"]
for n, x in enumerate(range(31, 54, 2)):
    for row, z in enumerate((48, 53)):
        if (n, row) in ((4, 0), (9, 1), (10, 1)):
            continue
        bike(d, x, 1, z, "z", COLOURS[(n * 5 + row * 3) % 12])
d.box(30, 1, 51, 54, 1, 51, None)
for x in (30, 38, 46, 54):                                        # a roof over the first row
    d.box(x, 1, 47, x, 3, 47, "trim_wall")
d.box(30, 4, 47, 54, 4, 49, slab("roof")), d.box(30, 4, 47, 54, 4, 47, slab("trim"))
for x in (34, 42, 50):
    d.set(x, 4, 48, LAMP)
bike(d, 31, 1, 20, "x", "red")                                    # somebody was in a hurry
for x, z, h in ((23, 20, 6), (36, 21, 5), (23, 53, 6), (4, 53, 5), (37, 39, 5), (3, 21, 5)):
    d.tree(x, 1, z, height=h, radius=2.5)
for x, z in ((25, 24), (25, 30), (31, 45), (41, 47), (25, 44), (25, 52)):
    d.box(x, 1, z, x, 3, z, "trim_wall"), d.set(x, 4, z, LAMP)
for z in (26, 27, 28, 33, 34):
    d.set(25, 1, z, stairs("wood", "west"))
d.box(8, 1, 52, 18, 1, 52, "wood_leaves[persistent=true]"), d.box(8, 1, 54, 18, 1, 54, "wood_leaves[persistent=true]"), d.box(8, 0, 53, 18, 0, 53, "paving")
for x, w, h in ((8, 3, 2), (18, 4, 1), (25, 2, 3)):               # on the roof of the control room
    d.box(x, 18, 7, x + w - 1, 17 + h, 9, PALE), d.box(x, 18 + h, 7, x + w - 1, 18 + h, 9, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.box(34, 16, 7, 36, 17, 9, PALE)
d.mark(56, 1, 44, "path", "east")

d.save()
