"""An observatory, for a hill above the lights of the town.

  Middle  a round hall with an orrery wound round the great pier; over it the observing floor, the dome with its slit
          open to the south, and a telescope so large that a stair runs up inside it, out through the slit
  West    the library, and over it the room where the sums were done
  East    kitchen and bedrooms of people who slept by day; a terrace with the little dome for students
  North   the meridian room, cut open along one line of the sky
  South   a portico; a sundial one can climb, and an armillary sphere
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("observatory", "Observatory")

CX, CZ = 19.5, 17.5                                                # Everything turns about this point
F, GALLERY, DECK, RAIL = 2, 7, 13, 17                              # Floor of the hall, its gallery, the observing floor, the foot of the dome
NIGHT, STAR, GOLD = "blue_concrete", "honeycomb_block", "bamboo_mosaic"
WHITE, PALE, DARK = "polished_calcite", "calcite", "black_concrete"
BRASS, BRASS_2 = "waxed_cut_copper", "waxed_copper_block"
LAMP = "redstone_lamp"


# ------------------------------------------------------------------------------------------------ Tools

def at(x, z):
    """Distance from the middle, and the angle clockwise from south as seen from above: west is 90."""
    return math.hypot(x - CX, z - CZ), math.degrees(math.atan2(CX - x, z - CZ)) % 360


def disc(r1, r2, y1, y2, block, a1=0, a2=360):
    """All blocks between two radii, and between two angles."""
    for x in range(0, 40):
        for z in range(0, 40):
            r, angle = at(x, z)
            if r1 < r <= r2 and (a1 <= angle <= a2 or a1 <= angle + 360 <= a2):
                for y in range(y1, y2 + 1):
                    if callable(block):
                        d.set(x, y, z, block(x, y, z, r, angle))
                    elif block is None:
                        d.blocks.pop((x, y, z), None)
                    else:
                        d.set(x, y, z, block)


def outwards(x, z, cx=CX, cz=CZ):
    dx, dz = x - cx, z - cz
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


def candles(x, y, z, colour="", n=None):
    d.set(x, y, z, f"{colour + '_' if colour else ''}candle[candles={n or 1 + (x * 7 + z * 11 + y) % 4},lit=false]")


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def lectern(x, y, z, facing):
    d.set(x, y, z, f"lectern[facing={facing},has_book=true]")


def books(x1, y1, z1, x2, y2, z2, facing):
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: f"chiseled_bookshelf[facing={facing}]" if (x * 3 + y * 5 + z * 7) % 4 == 0 else "bookshelf")


def window(axis, plane, first, last, bottom, top, out, glass="glass_pane"):
    """An arched window with a sill; axis x runs west to east. `out` is the side of the open air."""
    dx, dz = SIDES[out]
    low, high = ("west", "east") if axis == "x" else ("north", "south")

    def put(a, y, block, off=0):
        d.set(a if axis == "x" else plane + dx * off, y, plane + dz * off if axis == "x" else a, block)
    for a in range(first, last + 1):
        for y in range(bottom, top + 1):
            put(a, y, glass)
        put(a, bottom - 1, slab("trim", top=True), 1)
        put(a, top + 1, slab("trim", top=True), 1)
    if last > first:
        put(first, top, stairs("trim", low, top=True)), put(last, top, stairs("trim", high, top=True))


def round_stair(a1, a2, y1, y2, r1, r2, material="wood"):
    """Steps of half a block along the wall of the hall, from angle a1 on layer y1 to a2 on layer y2 (floors both)."""
    steps = (y2 - y1) * 2
    for x in range(0, 40):
        for z in range(0, 40):
            r, angle = at(x, z)
            if not r1 < r <= r2:
                continue
            part = (angle - a1) / (a2 - a1)
            if not 0 <= part < 1:
                continue
            n = int(part * steps) + 1                              # Halves above the lower floor
            y = y1 + (n + 1) // 2
            for up in range(1, 5):
                if d.get(x, y + up, z) in ("floor", "trim", NIGHT, STAR, WHITE, "wood_fence", GOLD):
                    d.blocks.pop((x, y + up, z), None)
            d.set(x, y, z, slab(material, top=n % 2 == 0))


# ------------------------------------------------------------------------------------------------ Hill and terrace

d.box(0, 0, 0, 39, 0, 39, "grass")
d.box(13, 0, 34, 26, 0, 39, "paving")
disc(-1, 11.6, 0, F, "foundation")

# ------------------------------------------------------------------------------------------------ The wings

def block_of(x1, z1, x2, z2, top, floors):
    d.box(x1, 0, z1, x2, F, z2, "foundation")
    d.walls(x1, F + 1, z1, x2, top, z2, "wall")
    d.walls(x1, F + 1, z1, x2, F + 1, z2, "foundation")
    for y in floors:
        d.box(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "floor")
    for x in (x1, x2):
        for z in (z1, z2):
            d.box(x, F + 1, z, x, top, z, "accent")


block_of(1, 11, 11, 24, 12, (F, 7, 12))                            # West
block_of(28, 11, 38, 24, 12, (F, 7, 12))                           # East
block_of(13, 1, 26, 9, 9, (F,))                                    # North
block_of(13, 27, 26, 30, 12, (F, 12))                              # South

# ------------------------------------------------------------------------------------------------ The drum

disc(-1, 10.5, F + 1, 40, None)
disc(10.5, 11.6, F + 1, RAIL, "wall")
disc(10.5, 11.6, F + 1, F + 1, "foundation")
disc(-1, 10.5, F, F, lambda x, y, z, r, a: NIGHT if 6.6 < r <= 7.6 else GOLD if 7.6 < r < 8.3 and a % 30 < 7 else "paving_2" if r > 6.6 and (x + z) % 2 else "paving")
disc(6.4, 10.5, GALLERY, GALLERY, "floor")
disc(6.4, 7.4, GALLERY + 1, GALLERY + 1, "wood_fence")
disc(-1, 10.5, DECK, DECK, "floor")


def sky(x, y, z, r, a):                                            # The ceiling of the hall: the sky of one winter night
    return STAR if (x * 13 + z * 7 + x * z * 5) % 11 == 0 else NIGHT


disc(-1, 10.5, DECK - 1, DECK - 1, sky)

# Doors from the hall into the wings, wherever wall stands between
def passage(x1, z1, x2, z2, floor, height=3):
    d.clear(x1, floor + 1, z1, x2, floor + height, z2)
    d.box(x1, floor, z1, x2, floor, z2, "paving")


# Outside of the drum, above the wings: pilasters, a balcony all round, and the ring the dome runs on
disc(10.5, 11.6, 8, RAIL, lambda x, y, z, r, a: "accent" if (a + 7.5) % 30 < 11 else None)
disc(10.5, 11.6, DECK + 1, DECK + 3, lambda x, y, z, r, a: "glass_pane" if 11 <= (a + 7.5) % 30 and 5 < (a + 7.5 - 11) % 30 < 14 else None)
disc(10.5, 11.6, F + 3, DECK - 3, lambda x, y, z, r, a: "glass_pane" if abs(a % 90 - 45) < 6 and y not in (GALLERY, GALLERY + 1) else "trim" if abs(a % 90 - 45) < 6 else None)
disc(11.6, 14.2, DECK, DECK, "trim")
disc(11.6, 13.2, DECK - 1, DECK - 1, lambda x, y, z, r, a: stairs("trim", opposite(outwards(x, z)), top=True) if d.get(x, y, z) is None else None)
disc(13.2, 14.2, DECK + 1, DECK + 1, "trim_wall")
disc(11.6, 12.4, RAIL, RAIL, lambda x, y, z, r, a: slab("trim", top=True))
disc(10.5, 11.6, RAIL, RAIL, BRASS)

passage(17, 27, 22, 30, F, 4)
passage(17, 6, 22, 9, F)
passage(8, 16, 11, 19, F), passage(28, 16, 31, 19, F)
passage(8, 17, 11, 18, GALLERY), passage(28, 17, 31, 18, GALLERY)
for x1, x2, z1, z2 in ((8, 11, 16, 19), (28, 31, 16, 19)):
    d.box(x1, F + 4, z1, x2, F + 4, z2, "trim")

# ------------------------------------------------------------------------------------------------ The dome and its slit

SLIT = 3.6


def shell(radius, high, thick, x, y, z):
    v = ((x - CX) ** 2 + (z - CZ) ** 2) / radius ** 2 + (y / high) ** 2
    w = ((x - CX) ** 2 + (z - CZ) ** 2) / (radius - thick) ** 2 + (y / (high - thick)) ** 2
    return v <= 1 < w


for x in range(5, 35):
    for z in range(3, 33):
        for up in range(0, 15):
            y = RAIL + 1 + up
            dx, dz = x - CX, z - CZ
            slit = abs(dx) < SLIT and dz > -3.6
            if shell(11.7, 12.2, 1.25, x, up, z) and not slit:
                r, a = at(x, z)
                d.set(x, y, z, "trim" if abs(dx) < SLIT + 1 and dz > -4.6 or min(abs(dx), abs(dz)) < 0.6 and up < 11 else "accent" if abs(abs(dx) - abs(dz)) < 0.6 and up < 10 else "roof")
            # The two shutters, rolled aside on their rails, one block proud of the dome
            if shell(12.8, 13.2, 1.15, x, up, z) and SLIT + 1 < abs(dx) < 7.9 and dz > -5.6 and up > 1:
                d.set(x, y, z, "accent" if abs(dx) < 5 or abs(dx) > 7 else "wood" if (y % 4) else "accent")
# ------------------------------------------------------------------------------------------------ The telescope

PY, PZ = 21.5, 18.0                                                # The axis on which it tips
HALF = math.sqrt(0.5)
TUBE, TUBE_2 = "smooth_quartz", "quartz_bricks"
FIRST, LAST = -13.0, 19.0


def tube(x, y, z):
    """Along the telescope, and across it."""
    dy, dz = y - PY, z - PZ
    return (dy + dz) * HALF, math.hypot(x - CX, (dy - dz) * HALF)


for x in range(15, 25):
    for y in range(DECK + 1, 45):
        for z in range(4, 40):
            t, r = tube(x, y, z)
            wide = 3.35 if t < 14.5 else 3.75                      # A dew cap at the upper end
            if not FIRST < t < LAST or r > wide:
                continue
            n = math.floor(t)
            if r > wide - 1.05:
                d.set(x, y, z, BRASS if n in (-6, -5, 4, 5, 14, 18) else GOLD if n in (-7, 6, 13) else TUBE_2 if n % 4 == 0 else TUBE)
            elif n == 16 and r <= wide - 1.05:
                d.set(x, y, z, "light_blue_stained_glass")
            else:
                d.blocks.pop((x, y, z), None)
for z in range(4, 36):                                             # The stair inside it
    y = round(z + PY - PZ - 3.6)
    t, _ = tube(CX, y + 1, z)
    if y <= DECK or t > 14.5:
        continue
    for x in range(18, 22):
        d.set(x, y, z, stairs("waxed_exposed_cut_copper", "south"))
        if y - 1 > DECK:
            d.set(x, y - 1, z, BRASS)
        for up in range(1, 4):
            if tube(x, y + up, z)[1] < 3.3 and d.get(x, y + up, z) in (TUBE, TUBE_2, BRASS, GOLD):
                d.blocks.pop((x, y + up, z), None)
for i in range(11):                                                # The finder, riding on its back
    d.box(19, 23 + i, 13 + i, 20, 23 + i, 13 + i, BRASS if i % 5 else GOLD)
for x in (17, 22):                                                 # The way in, where the mirror was changed
    d.clear(x, DECK + 1, 10, x, DECK + 2, 11), d.box(x, DECK + 3, 10, x, DECK + 3, 11, BRASS), d.box(x, DECK + 1, 12, x, DECK + 3, 12, BRASS)
# The fork that carries it, on the top of the pier
for side in (-1, 1):
    x = int(CX + 4.5 * side)
    for y in range(DECK + 1, 22):
        half = 2.6 - (y - DECK) * 0.13
        for z in range(14, 23):
            if abs(z - PZ) <= half:
                d.set(x, y, z, "polished_deepslate" if abs(z - PZ) > half - 1 or y % 3 == 0 else "deepslate_tiles")
    for y in range(17, 27):
        for z in range(13, 24):
            r = math.hypot(y - PY, z - PZ)
            angle = math.degrees(math.atan2(y - PY, z - PZ)) % 45
            if r < 1.6 or 2.9 < r < 4.1:
                d.set(x, y, z, BRASS if r > 2 else GOLD)
            elif r < 2.9 and min(angle, 45 - angle) < 10:
                d.set(x, y, z, BRASS_2)
d.box(16, DECK, 15, 23, DECK, 20, "polished_deepslate")

# ------------------------------------------------------------------------------------------------ Stairs of the hall

for one, two in ((165, 102), (195, 258)):
    round_stair(one, two, F, GALLERY, 8.9, 10.5)
for one, two in ((78, 10), (282, 350)):
    round_stair(one, two, GALLERY, DECK, 8.9, 10.5)
    low, high = sorted((one, two))
    for x in range(8, 32):                                         # A rail where the floor is open
        for z in range(6, 30):
            r, angle = at(x, z)
            if 7.9 < r <= 8.9 and low - 2 < angle < high + 2 and d.get(x, DECK, z) and any(d.get(x + dx, DECK, z + dz) is None for dx, dz in SIDES.values()):
                d.set(x, DECK + 1, z, "wood_fence")

# ------------------------------------------------------------------------------------------------ The great pier and the orrery round it

d.box(19, F + 1, 17, 20, DECK - 1, 18, "quartz_pillar[axis=y]")
disc(-1, 2.2, F + 1, F + 1, lambda x, y, z, r, a: "polished_deepslate" if r > 1 else None)
SUN = 8.5
for x in range(18, 22):
    for y in range(7, 11):
        for z in range(16, 20):
            edges = (abs(x - CX) > 1) + (abs(y - SUN) > 1) + (abs(z - CZ) > 1)
            if edges in (1, 2):
                d.set(x, y, z, LAMP if edges == 1 or y == 7 else GOLD)
for x, z in ((18, 17), (21, 18), (19, 19), (20, 16)):              # Someone may still want to show the children
    d.set(x, 6, z, "lever[face=ceiling,facing=north,powered=false]")


def orbit(radius, y):
    """A thin ring of copper rods."""
    disc(radius - 0.5, radius + 0.5, y, y, lambda x, yy, z, r, a: f"waxed_lightning_rod[facing={'east' if abs(z - CZ) > abs(x - CX) else 'south'}]" if d.get(x, yy, z) is None else None)


def planet(radius, angle, y, blocks, size=1):
    x, z = round(CX - radius * math.sin(math.radians(angle))), round(CZ + radius * math.cos(math.radians(angle)))
    for dx in range(size):
        for dy in range(size):
            for dz in range(size):
                d.set(x + dx, y + dy, z + dz, blocks[dy % len(blocks)])
    d.box(x, y + size, z, x, DECK - 2, z, lambda px, py, pz: "iron_chain[axis=y]" if d.get(px, py, pz) is None else None)
    return x, z


orbit(3.6, 6), orbit(4.7, 9), orbit(5.7, 11)
planet(3.6, 40, 6, ["light_gray_concrete"]), planet(3.6, 215, 6, ["yellow_terracotta"])
x, z = planet(4.7, 120, 9, ["blue_glazed_terracotta"])
d.set(x - 1, 9, z, "polished_calcite_wall")
planet(4.7, 300, 9, ["red_terracotta"])
planet(5.4, 60, 10, ["terracotta", "white_terracotta"], 2)
x, z = planet(5.4, 205, 11, ["smooth_sandstone"])
for dx in (-1, 0, 1):
    for dz in (-1, 0, 1):
        if dx or dz:
            d.set(x + dx, 11, z + dz, "smooth_sandstone_slab[type=bottom]")

# ---- Round the hall: the stones that fell, the globes, the maps of the sky
def star_map(a1, a2, y1, y2, seed):
    def put(x, y, z, r, a):
        if d.get(x, y, z) in ("wall", "accent", "foundation") and any(d.get(x + dx, y, z + dz) is None for dx, dz in SIDES.values()):
            return STAR if (x * 5 + y * 11 + z * 7 + seed) % 9 == 0 else "light_blue_terracotta" if (x + y * 2 + z + seed) % 11 == 0 else DARK
        return None
    disc(10.5, 11.2, y1, y2, put, a1, a2)


for a1, a2, seed in ((18, 36, 1), (56, 74, 4), (106, 126, 2), (144, 162, 6), (198, 216, 3), (234, 254, 5), (286, 304, 7), (324, 342, 8)):
    star_map(a1, a2, GALLERY + 1, DECK - 2, seed)
    star_map(a1, a2, F + 2, F + 4, seed + 2) if a1 < 90 or a1 > 270 else None
for x, z, block in ((13, 23, "crying_obsidian"), (26, 23, "raw_iron_block"), (12, 21, "blackstone")):
    d.set(x, F + 1, z, "polished_andesite"), d.set(x, F + 2, z, block)
for x, z, block in ((27, 21, "blue_glazed_terracotta"), (14, 25, "white_glazed_terracotta")):
    d.set(x, F + 1, z, "dark_oak_fence"), d.set(x, F + 2, z, block)
d.box(16, F + 1, 25, 16, F + 1, 25, "dark_oak_planks"), d.set(16, F + 2, 25, "decorated_pot")
for x, z, side in ((15, 21, "east"), (24, 21, "west"), (15, 14, "east"), (24, 14, "west")):
    seat(x, F + 1, z, side, "dark_oak"), seat(x, F + 1, z - 1, side, "dark_oak")
lectern(22, F + 1, 24, "south")

def plaster(x, y, z, r, a):
    """The inside of the hall is white, except where the same wall is also the outside."""
    if d.get(x, y, z) not in ("wall", "accent"):
        return None
    for dx, dz in SIDES.values():
        px, pz = x + dx, z + dz
        covered = 11 <= pz <= 24 and (px <= 11 or px >= 28) or 13 <= px <= 26 and (pz <= 9 and y < 9 or pz >= 27)
        if at(px, pz)[0] > 11.6 and not covered:
            return None
    return PALE


disc(10.5, 11.6, F + 2, DECK - 2, plaster)

# ------------------------------------------------------------------------------------------------ Outside of the wings

for z in (13, 16, 19):                                             # West
    for lo, hi in ((4, 5), (9, 10)):
        window("z", 1, z, z + 1 if z != 16 else z + 2, lo, hi + (1 if lo == 9 else 0), "west")
        window("z", 38, z, z + 1 if z != 16 else z + 2, lo, hi + (1 if lo == 9 else 0), "east")
window("z", 1, 22, 22, 4, 5, "west"), window("z", 38, 22, 22, 4, 5, "east"), window("z", 1, 22, 22, 9, 11, "west"), window("z", 38, 22, 22, 9, 11, "east")
for x in (3, 7, 31, 35):
    for lo in (4, 9):
        window("x", 24, x, x + 1, lo, lo + (1 if lo == 4 else 2), "south"), window("x", 11, x, x + 1, lo, lo + (1 if lo == 4 else 2), "north")
for z in (15, 20):
    for y in range(F + 1, 13):
        d.set(0, y, z, "accent"), d.set(39, y, z, "accent")
    d.set(0, F + 1, z, "foundation"), d.set(39, F + 1, z, "foundation")
for x in (2, 5, 34, 37):
    if x in (5, 34):
        for z in (10, 25):
            d.box(x, F + 1, z, x, 12, z, "accent"), d.set(x, F + 1, z, "foundation")


def around(x1, z1, x2, z2, y, make, skip=lambda x, z: False):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x in (x1, x2) or z in (z1, z2)) and not skip(x, z) and d.get(x, y, z) is None:
                side = "north" if z == z1 else "south" if z == z2 else "west" if x == x1 else "east"
                d.set(x, y, z, make(side))


near = lambda x, z: at(x, z)[0] < 14.2
for x1, x2 in ((0, 12), (27, 39)):
    around(x1, 10, x2, 25, 7, lambda side: slab("trim"), near)
    around(x1, 10, x2, 25, 12, lambda side: stairs("trim", opposite(side), top=True), near)
for x1, x2 in ((1, 11), (28, 38)):                                 # Parapets
    for x in range(x1, x2 + 1):
        for z in range(11, 25):
            if (x in (x1, x2) or z in (11, 24)) and at(x, z)[0] > 14.2:
                post = x in (x1, x2, 5, 34) and z in (11, 24) or z in (15, 20)
                d.set(x, 13, z, "accent" if post else "trim_wall"), d.set(x, 14, z, slab("trim")) if post else None

# South: the portico
d.box(13, 0, 31, 26, 1, 32, "foundation"), d.box(13, F, 31, 26, F, 32, "paving")
for x in range(13, 27):
    d.box(x, 0, 33, x, 0, 34, "foundation")
    d.set(x, 1, 33, "foundation"), d.set(x, F, 33, stairs("trim", "north")), d.set(x, 1, 34, stairs("trim", "north"))
for x in (13, 26):
    d.box(x, 1, 33, x, F, 34, "foundation"), d.set(x, F + 1, 33, "trim"), d.set(x, F + 2, 33, LAMP), d.set(x, F + 3, 33, slab("trim"))
for x in (14, 17, 22, 25):
    d.set(x, F + 1, 32, "trim"), d.box(x, F + 2, 32, x, 9, 32, "trim_wall"), d.set(x, 9, 32, "trim")
    d.box(x, F + 1, 31, x, 9, 31, "accent")
d.box(13, 10, 31, 26, 11, 32, "trim"), d.box(13, 10, 33, 26, 10, 33, stairs("trim", "north", top=True)), d.box(13, 11, 33, 26, 11, 33, slab("trim"))
d.box(15, 10, 31, 16, 10, 31, "wood"), d.box(18, 10, 31, 21, 10, 31, "wood")
d.box(13, 12, 31, 26, 12, 32, "trim")
for i in range(6):
    for z in (31, 32):
        d.set(14 + i, 13 + i, z, stairs("trim", "east"))
        d.set(26 - i - 1, 13 + i, z, stairs("trim", "west"))
        d.box(15 + i, 13 + i, z, 24 - i, 13 + i, z, "accent" if z == 32 else "wall") if 15 + i <= 24 - i else None
d.box(18, 14, 32, 21, 17, 32, lambda x, y, z: NIGHT if d.get(x, y, z) not in (None,) and "stairs" not in d.get(x, y, z) else None)
d.box(19, 14, 33, 20, 16, 33, GOLD), d.set(18, 15, 33, GOLD), d.set(21, 15, 33, GOLD)
d.box(19, 15, 33, 20, 15, 33, "waxed_copper_block")
d.box(19, 19, 31, 20, 19, 32, slab("trim"))
for x in (15, 23):
    window("x", 30, x, x + 1, 4, 7, "south")
d.box(17, F + 1, 30, 22, F + 4, 30, "trim"), d.box(18, F + 1, 30, 21, F + 3, 30, "air"), d.clear(18, F + 1, 30, 21, F + 3, 30)
d.box(18, F + 3, 30, 21, F + 3, 30, "glass_pane")
for x, hinge in ((18, "left"), (19, "right"), (20, "left"), (21, "right")):
    d.door(x, F + 1, 30, "north", hinge=hinge, open=x in (19, 20))
d.box(14, 12, 28, 25, 12, 29, "flat_roof")
for z in range(28, 31):
    for x in (12, 27):
        d.set(x, 12, z, stairs("trim", "east" if x == 12 else "west", top=True)) if d.get(x, 12, z) is None else None

# North: the meridian room, open along one line
d.box(14, 9, 2, 25, 9, 8, "flat_roof")
around(12, 0, 27, 9, 9, lambda side: stairs("trim", opposite(side), top=True), near)
for x in range(13, 27):
    for z in range(1, 9):
        if (x in (13, 26) or z == 1) and near(x, z) is False:
            d.set(x, 10, z, "wall" if x % 13 else "accent"), d.set(x, 11, z, slab("trim"))
for z in (4,):
    window("z", 13, z, z + 1, 4, 6, "west"), window("z", 26, z, z + 1, 4, 6, "east")
d.box(19, 9, 0, 20, 12, 9, None)
d.clear(19, 4, 1, 20, 12, 6), d.clear(19, 9, 0, 20, 9, 0)
for z in range(1, 7):                                              # The shutter lies open beside the slot
    d.set(18, 10, z, "trim"), d.set(21, 10, z, "trim"), d.set(17, 11, z, BRASS + "_slab[type=bottom]"), d.set(17, 10, z, BRASS)
d.box(18, 9, 1, 18, 10, 1, "trim"), d.box(21, 9, 1, 21, 10, 1, "trim")
for x in (18, 21):
    d.box(x, F + 1, 0, x, 10, 0, "accent"), d.set(x, F + 1, 0, "foundation")
d.set(19, 3, 1, "wall"), d.set(20, 3, 1, "wall")
d.box(19, F, 2, 20, F, 30, lambda x, y, z: BRASS if x == 19 and z not in (17, 18) else None)   # The meridian runs right through the house
d.box(14, F, 2, 25, F, 8, lambda x, y, z: "polished_andesite" if x not in (19, 20) and (x + z) % 2 else BRASS if x == 19 else WHITE)
for x in (17, 22):
    d.box(x, F + 1, 4, x, F + 2, 5, "polished_andesite"), d.set(x, F + 3, 4, "polished_calcite_wall"), d.set(x, F + 3, 5, "polished_calcite_wall")
d.box(18, F + 3, 4, 21, F + 3, 4, BRASS)
for i, (y, z) in enumerate(((F + 1, 6), (F + 2, 5), (F + 3, 4), (F + 4, 3), (F + 5, 3), (F + 6, 2))):
    d.box(19, y, z, 20, y, z, GOLD if i in (0, 5) else BRASS)
d.box(14, F + 1, 2, 14, F + 3, 2, "dark_oak_planks"), d.set(14, F + 3, 3, "dark_oak_trapdoor[facing=south,half=bottom,open=true]"), d.set(14, F + 4, 2, "dark_oak_slab[type=bottom]")
d.box(24, F + 1, 2, 25, F + 1, 2, "dark_oak_planks"), candles(24, F + 2, 2), lectern(25, F + 1, 5, "west"), d.loot(25, F + 1, 7, "tools", "west"), d.set(14, F + 1, 7, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ West: library, and the room of sums

for y in (F, 7):
    d.box(2, y, 12, 10, y, 23, lambda x, y, z: ("dark_oak_planks" if (x + z) % 2 else "spruce_planks") if at(x, z)[0] > 11.6 else None)
books(2, F + 1, 12, 2, F + 1, 23, "east")
books(2, F + 1, 12, 9, F + 3, 12, "south"), books(2, F + 1, 23, 8, F + 3, 23, "north")
for x, z in ((3, 12), (4, 12), (7, 12), (8, 12), (3, 23), (4, 23), (7, 23), (8, 23)):   # Not in front of the windows
    d.clear(x, F + 2, z, x, F + 3, z), d.set(x, F + 1, z, "dark_oak_slab[type=top]")
d.box(4, F + 1, 15, 4, F + 1, 20, "dark_oak_planks"), d.box(5, F + 1, 15, 5, F + 1, 20, "dark_oak_planks")
for z in (15, 18, 20):
    seat(3, F + 1, z, "east"), seat(6, F + 1, z, "west")
d.box(3, F, 14, 6, F, 21, "blue_terracotta")
candles(4, F + 2, 16), d.set(5, F + 2, 19, "white_carpet"), d.set(4, F + 2, 19, "white_carpet"), d.set(5, F + 2, 15, "decorated_pot")
d.loot(2, F + 1, 22, "books", "east")
for z in (13, 16, 19):                                             # Upstairs: rows of desks, one slate for the whole room
    for x in (3, 6):
        d.box(x, 8, z, x + 1, 8, z, stairs("dark_oak", "south", top=True))
        seat(x, 8, z + 1, "north")
        (candles(x + 1, 9, z) if (x + z) % 2 else d.set(x + 1, 9, z, "white_carpet"))
d.box(3, 9, 23, 7, 10, 23, DARK), d.box(3, 8, 23, 7, 8, 23, "dark_oak_slab[type=top]")
for x, y in ((3, 10), (5, 9), (6, 10)):
    d.set(x, y, 23, "gray_concrete")
d.loot(2, 8, 23, "office", "east"), d.set(9, 8, 23, "barrel[facing=up]"), books(9, 8, 12, 9, 10, 12, "south"), d.set(2, 8, 12, "crafting_table")

# ------------------------------------------------------------------------------------------------ East: the people who slept by day

d.box(29, F, 12, 37, F, 23, lambda x, y, z: ("white_terracotta" if (x + z) % 2 else "light_blue_terracotta") if at(x, z)[0] > 11.6 and z < 17 else None)
d.box(32, F + 1, 12, 37, F + 1, 12, "smooth_quartz"), d.set(33, F + 1, 12, "furnace[facing=south,lit=false]"), d.set(34, F + 1, 12, "smoker[facing=south,lit=false]"), d.set(36, F + 1, 12, "water_cauldron[level=2]")
d.set(37, F + 1, 13, "barrel[facing=up]"), d.set(37, F + 1, 14, "barrel[facing=up]"), d.set(37, F + 2, 14, "decorated_pot"), d.loot(30, F + 1, 12, "kitchen", "south")
d.box(34, F + 1, 19, 34, F + 1, 21, "wood_fence"), d.box(34, F + 2, 19, 34, F + 2, 21, "wood_slab[type=bottom]")
for z in (19, 21):
    seat(33, F + 1, z, "east"), seat(35, F + 1, z, "west")
candles(34, F + 3, 20)
d.box(31, F + 1, 23, 33, F + 1, 23, stairs("dark_oak", "south")), d.set(36, F + 1, 23, "bookshelf"), d.set(37, F + 1, 23, "jukebox"), d.box(33, F, 18, 35, F, 22, "red_terracotta")
# Upstairs: four bedrooms along the outer wall, black cloth over the windows
d.box(29, 7, 12, 37, 7, 23, lambda x, y, z: "spruce_planks" if at(x, z)[0] > 11.6 else None)
for z in (15, 20):
    d.box(33, 8, z, 37, 11, z, PALE)
d.box(33, 8, 12, 33, 11, 23, lambda x, y, z: PALE if z not in (13, 17, 22) or y > 9 else None)
for z, colour, foot in ((13, "blue", 36), (16, "orange", 36), (18, "green", 36), (22, "purple", 36)):
    d.bed(foot, 8, z, "east", colour)
for z in (13, 17, 22):
    d.door(33, 8, z, "east")
d.set(37, 8, 12, "barrel[facing=up]"), candles(37, 9, 12), d.set(35, 8, 12, "dark_oak_planks"), d.set(35, 9, 12, "decorated_pot"), d.set(37, 8, 17, "barrel[facing=up]"), d.set(37, 9, 17, "potted_blue_orchid")
d.set(34, 8, 19, "bookshelf"), d.set(34, 9, 19, "bookshelf"), d.loot(37, 8, 23, "home", "west"), d.set(37, 8, 21, "dark_oak_planks"), d.set(34, 8, 23, "white_wool")
for z in (13, 14, 19, 20, 22):
    d.set(37, 10, z, "black_wool") if d.get(37, 10, z) is None and z != 20 else None

# ---- The terraces
for x1, x2 in ((2, 10), (29, 37)):
    d.box(x1, 12, 12, x2, 12, 23, lambda x, y, z: ("paving" if (x + z) % 2 else "paving_2") if at(x, z)[0] > 11.6 else None)
for x, side in ((6, "east"), (33, "west")):                        # From the balcony down
    for z in (17, 18):
        d.blocks.pop((x, DECK + 1, z), None), d.blocks.pop((x + (1 if x < 20 else -1), DECK + 1, z), None)
        d.set(x, DECK, z, stairs("trim", side))
for a in (90, 270):
    disc(10.5, 11.6, DECK + 1, DECK + 2, None, a - 6, a + 6)
# The students' dome
SX, SZ = 34.5, 20.5
for x in range(30, 39):
    for z in range(16, 26):
        r = math.hypot(x - SX, z - SZ)
        if 1.9 < r <= 3 and at(x, z)[0] > 14.2:
            d.box(x, 13, z, x, 14, z, "wall")
        for up in range(0, 4):
            if 3.2 >= math.sqrt(r * r + up * up) > 2.1 and at(x, z)[0] > 14.2 and not (abs(z - SZ) < 1 and x < SX + 1 and up):
                d.set(x, 15 + up, z, "roof")
d.clear(34, 13, 18, 34, 14, 18), d.clear(35, 13, 18, 35, 14, 18)
d.set(34, 13, 20, "polished_calcite_wall"), d.line(35, 14, 20, 31, 18, 20, BRASS_2), d.set(31, 18, 20, GOLD)
# The weather tower
d.box(1, 13, 11, 5, 18, 15, lambda x, y, z: ("accent" if x in (1, 5) and z in (11, 15) else "wall") if x in (1, 5) or z in (11, 15) else None)
d.clear(3, 13, 15, 3, 14, 15)
d.box(2, 16, 11, 4, 17, 11, "glass_pane"), d.box(2, 16, 15, 4, 17, 15, "glass_pane"), d.box(1, 16, 12, 1, 17, 14, "glass_pane"), d.box(5, 16, 12, 5, 17, 14, "glass_pane")
around(0, 10, 6, 16, 18, lambda side: stairs("trim", opposite(side), top=True))
peak = d.hip_roof(0, 10, 6, 16, 19)
d.box(3, peak, 13, 3, peak + 4, 13, "lightning_rod[facing=up]"), d.set(2, peak + 3, 13, "waxed_copper_bars[east=true,north=false,south=false,west=true]"), d.set(4, peak + 3, 13, "waxed_copper_bars[east=true,north=false,south=false,west=true]")
d.set(2, 13, 12, "water_cauldron[level=1]"), d.set(4, 13, 12, "daylight_detector"), lectern(2, 13, 14, "east"), d.set(4, 13, 13, "decorated_pot")
for z in (18, 21):                                                 # Couches for the meteor watch
    d.set(3, 13, z, "blue_carpet"), d.set(4, 13, z, "blue_carpet"), d.set(2, 13, z, "white_wool")

# ------------------------------------------------------------------------------------------------ The observing floor

d.box(12, DECK + 1, 21, 12, DECK + 1, 23, stairs("dark_oak", "east", top=True)), d.set(12, DECK + 2, 22, "white_carpet"), candles(12, DECK + 2, 21, "red"), seat(13, DECK + 1, 22, "west")
lectern(25, DECK + 1, 12, "west"), d.set(26, DECK + 1, 13, "cartography_table"), d.loot(27, DECK + 1, 14, "treasure", "west"), d.set(27, DECK + 1, 15, "barrel[facing=up]")
books(12, DECK + 1, 12, 13, DECK + 2, 11, "south"), d.set(24, DECK + 1, 10, "white_wool"), d.set(25, DECK + 1, 10, "gray_carpet")
for i in range(3):                                                 # Observers' steps on wheels
    d.set(27, DECK + 1 + i, 21 - i, stairs("wood", "north"))
    d.box(27, DECK + 1, 21 - i, 27, DECK + i, 21 - i, "wood_fence") if i else None

# ------------------------------------------------------------------------------------------------ The grounds

d.box(18, 0, 35, 21, 0, 39, "paving_2")
d.box(0, 0, 25, 12, 0, 39, lambda x, y, z: "paving" if (x + z) % 5 else "paving_2")
d.box(27, 0, 25, 39, 0, 39, "grass")
for x in range(27, 40):
    for z in range(25, 40):
        r = math.hypot(x - 33.5, z - 32.5)
        d.set(x, 0, z, "paving" if r < 5.7 or z == 39 else "paving_2" if r < 6.6 else "grass")
# The sundial. Its high edge is a stair, and points at the still star over the north
for i in range(10):
    z = 38 - i
    d.box(5, 1, z, 6, i, z, "wall") if i else None
    d.box(5, i + 1, z, 6, i + 1, z, stairs("trim", "north"))
d.box(5, 1, 27, 6, 10, 28, "wall"), d.box(4, 10, 26, 7, 10, 28, "trim"), d.box(4, 9, 26, 7, 9, 26, stairs("trim", "south", top=True))
for z in (27, 28):
    d.set(4, 9, z, stairs("trim", "east", top=True)), d.set(7, 9, z, stairs("trim", "west", top=True))
d.box(5, 1, 28, 6, 3, 28, "accent"), d.box(5, 1, 32, 6, 2, 33, None)
for x in (4, 7):
    for z in (26, 28):
        d.box(x, 11, z, x, 12, z, "trim_wall"), d.set(x, 13, z, "trim")
d.box(5, 13, 26, 6, 13, 28, "trim"), d.box(4, 13, 27, 7, 13, 27, "trim"), d.box(4, 14, 26, 7, 14, 28, slab("roof")), d.box(5, 14, 27, 6, 15, 27, "roof"), d.set(5, 16, 27, "lightning_rod[facing=up]")
for x in range(0, 12):                                             # The arc on which its shadow counts the hours
    for y in range(1, 8):
        r = math.hypot(x - 5.5, y - 7.5)
        if 5 < r <= 6.4:
            for z in (32, 33, 34):
                if d.get(x, y, z) is None:
                    d.set(x, y, z, "trim" if z != 33 else GOLD if (x * 2 + y) % 3 == 0 else NIGHT)
# The armillary sphere
AX, AY, AZ = 33, 7, 32
for x in range(27, 40):
    for y in range(1, 14):
        for z in range(26, 39):
            dx, dy, dz = x - AX, y - AY, z - AZ
            r = math.sqrt(dx * dx + dy * dy + dz * dz)
            if 4.6 < r <= 5.5 and dx == 0:
                d.set(x, y, z, BRASS)                              # Meridian
            elif 4.6 < r <= 5.5 and dy == 0:
                d.set(x, y, z, GOLD)                               # Horizon
            elif 3.5 < r <= 4.4 and abs(dz + dy * 0.6) < 0.62:
                d.set(x, y, z, "waxed_oxidized_copper")            # The road of the sun
d.set(33, 7, 32, NIGHT), d.box(33, 3, 32, 33, 6, 32, "waxed_lightning_rod[facing=up]"), d.box(33, 8, 32, 33, 11, 32, "waxed_lightning_rod[facing=up]")
for side, (dx, dz) in SIDES.items():
    d.set(33 + dx, 7, 32 + dz, NIGHT)
d.set(33, 6, 32, NIGHT), d.set(33, 8, 32, NIGHT), d.box(32, 1, 31, 34, 1, 33, "trim")
for x in (31, 35):
    d.box(x, 1, 31, x, 1, 33, stairs("trim", "east" if x < 33 else "west"))
for z in (30, 34):
    d.box(31, 1, z, 35, 1, z, stairs("trim", "south" if z < 32 else "north"))
# Lamps and hedges by the path; the lamps wear hoods, so as not to spoil the dark
for z in (36, 38):
    for x in (13, 26):
        d.set(x, 1, z, "wood_leaves[persistent=true]") if z == 38 else (d.set(x, 1, z, "trim_wall"), d.set(x, 2, z, LAMP), d.set(x, 3, z, "roof_slab[type=bottom]"))
for x in range(28, 39, 2):
    d.set(x, 1, 26, "wood_leaves[persistent=true]")
# North-east: the hole that a stone from the sky made, the year the house was begun
for x in range(27, 40):
    for z in range(0, 10):
        r = math.hypot(x - 33, z - 5)
        if r < 4.3 and d.get(x, 0, z) == "grass":
            deep = round(2.8 * (1 - (r / 4.3) ** 2))
            for y in range(-deep, 1):
                d.set(x, y, z, "air" if deep and y > -deep else "coarse_dirt" if r > 2 else "blackstone")
        elif 4.3 <= r < 5.2 and d.get(x, 0, z) == "grass" and (x + z) % 3:
            d.set(x, 1, z, "wood_fence")
d.set(33, -2, 5, "crying_obsidian"), d.set(32, -2, 5, "blackstone")
# North-west: water and wood
d.box(3, 1, 2, 8, 1, 7, lambda x, y, z: "wood_log" if x in (4, 7) and z in (3, 6) else None)
for x in (4, 7):
    for z in (3, 6):
        d.box(x, 1, z, x, 5, z, "wood_log")
d.cylinder(5.5, 6, 4.5, 2.6, 6, "wood"), d.cylinder(5.5, 7, 4.5, 2.6, 9, "wood", hollow=True), d.cylinder(5.5, 7, 4.5, 1.6, 8, "water")
d.cylinder(5.5, 10, 4.5, 3.3, 10, "roof_slab[type=bottom]"), d.cylinder(5.5, 10, 4.5, 2, 10, "roof"), d.cylinder(5.5, 11, 4.5, 1, 11, "roof_slab[type=bottom]")
d.box(9, 1, 3, 11, 1, 3, log("wood_log", "x")), d.box(9, 1, 4, 11, 1, 4, log("wood_log", "x")), d.set(10, 2, 3, log("wood_log", "x"))
for x, z in ((1, 8), (10, 8), (28, 9), (1, 1)):
    d.set(x, 1, z, "wood_leaves[persistent=true]") if d.get(x, 1, z) is None else None
d.save()
