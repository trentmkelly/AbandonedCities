"""The breakers' yard: everything that came off the ships, sorted, and the people who took it off.

  North    two winches as large as houses, their cables running out to the beach | anchors and chain between them
  Middle   plates in heaps, by size | the crane that was a mast | the propeller | cabins stacked four high
  South    the canteen in half a hull, upside down | the lane with bells, wheels, portholes and doors for sale | the office with the models
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrecks_kit import *

d = Ship("breakers_yard", "Breakers' yard", size=57, world="site")
rust = Rust("yard", 4, 4, 4)
soil = Noise("yard-ground", 6, 1, 6)
LANE = (25, 31)
SIDE = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}


def ground(x, y, z):
    n = soil.share(x, 0, z)
    if LANE[0] <= x <= LANE[1] and z > 14 or 31 <= z <= 34 and x > 2:
        return "cobbles" if n < 0.8 else "gravel"
    beach = (17 - z) / 12                                           # Sand, the nearer to the sea the more of it
    return "sand" if n < beach else "gravel" if n < 0.35 + beach else "coarse_dirt" if n < 0.72 else "brown_terracotta" if n > 0.93 else "cobbles"


d.box(0, 0, 0, 56, 0, 56, ground)


def lamppost(x, z, height=6):
    d.box(x, 1, z, x, height, z, "spruce_fence")
    d.set(x, 1, z, "wood_log[axis=y]")
    d.set(x, height + 1, z, LAMP)
    d.set(x, height + 2, z, "waxed_cut_copper_slab[type=bottom]")


# ------------------------------------------------------------------------------------------------ The winches

def disc(x, cy, cz, radius, block, hole=-1):
    """A wheel that stands upright, its axle along x."""
    for y in range(1, math.ceil(cy + radius) + 1):
        for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
            r = math.hypot(y - cy, z - cz)
            if hole < r <= radius + 0.2:
                d.set(x, y, z, block)


def winch(x, flip):
    """Thirteen wide, from x on. Its cable leaves from the top of the drum."""
    X = (lambda a: x + 12 - a) if flip else (lambda a: x + a)
    cy, cz = 5, 9
    for a in range(0, 13):
        for z in range(4, 15):
            d.set(X(a), 0, z, "foundation" if a in (0, 12) or z in (4, 14) else "polished_andesite")
    for a in (1, 9):                                                # The frames that carry it
        for z in range(5, 14):
            d.set(X(a), 1, z, rust.on("brown_concrete", X(a), 1, z, 0.4))
            high = 6 - abs(z - cz)
            if high > 1:
                d.box(X(a), 2, z, X(a), high, z, lambda x, y, z: rust.on(BROWN if y % 2 else "red_terracotta", x, y, z, 0.3))
    for a in range(2, 9):                                           # Drum, full of cable
        disc(X(a), cy, cz, 2.9, "polished_basalt[axis=x]" if a % 2 else "smooth_basalt")
    for a in (2, 8):
        disc(X(a), cy, cz, 4.1, lambda x, y, z: rust.on(BROWN, x, y, z, 0.5))
        for z, y in ((cz, 7), (cz, 3), (cz - 2, 5), (cz + 2, 5)):
            d.set(X(a), y, z, "orange_terracotta")
    for y, z in ((cy, cz),):
        for a in (0, 1, 9, 10):
            d.set(X(a), y, z, STEEL)
    disc(X(10), cy, cz, 4.1, "waxed_weathered_cut_copper", 2.4)      # The great gear, with teeth, and its pinion
    for i in range(12):
        t = math.tau * i / 12
        y, z = round(cy + 4.9 * math.sin(t)), round(cz + 4.9 * math.cos(t))
        if y > 0 and i % 2 == 0:
            d.set(X(10), y, z, "waxed_weathered_cut_copper")
    for k in range(-2, 3):
        d.set(X(10), cy + k, cz, "polished_blackstone")
        d.set(X(10), cy, cz + k, "polished_blackstone")
    d.box(X(10), 1, 14, X(12), 3, 14, "green_terracotta")           # The engine
    d.box(X(11), 1, 7, X(12), 2, 12, "green_terracotta")
    d.box(X(11), 3, 8, X(12), 3, 11, lambda x, y, z: STEEL if z % 2 else "green_terracotta")
    d.box(X(12), 4, 10, X(12), 9, 10, "polished_basalt[axis=y]")
    d.set(X(12), 10, 10, "iron_trapdoor[facing=north,half=bottom,open=true]")
    d.set(X(11), 4, 9, "lever[face=floor,facing=north]")
    # The driver's stand: up a stair, behind the drum, looking out to sea over it
    for a in range(2, 9):
        for z in range(14, 17):
            d.set(X(a), 7, z, "spruce_planks")
            if z == 16 or a in (2, 8):
                if not (a == 8 and z == 15):
                    d.set(X(a), 8, z, "spruce_fence")
    for a in (2, 8):
        for z in (14, 16):
            d.box(X(a), 1, z, X(a), 6, z, "spruce_log[axis=y]")
            d.box(X(a), 8, z, X(a), 10, z, "spruce_fence")
    for a in range(1, 10):
        for z in range(13, 18):
            d.set(X(a), 11, z, rust.on("waxed_weathered_cut_copper", X(a), 11, z, 0.5) if a not in (1, 9) and z not in (13, 17) else "waxed_weathered_cut_copper_slab[type=bottom]")
    d.box(X(4), 8, 14, X(6), 8, 14, STEEL)
    d.mark(X(5), 9, 14, "switch", None, 1 if flip else 0)
    d.set(X(4), 9, 14, "lever[face=floor,facing=north]")
    d.set(X(5), 9, 14, "lever[face=floor,facing=north]")
    d.set(X(6), 9, 14, chip("stone"))
    d.set(X(5), 8, 15, None)
    d.set(X(3), 8, 14, "barrel[facing=up]")
    d.set(X(3), 9, 14, "flower_pot")
    d.set(X(5), 10, 15, LAMP)
    up = "west" if flip else "east"                                 # Stairs along its back, from the outer end
    for i in range(7):
        px = X(15 - i)
        if 0 <= px < 57:
            d.set(px, 1 + i, 15, stairs("spruce", "east" if flip else "west"))
            if i:
                d.set(px, i, 15, "spruce_planks")
    d.clear(X(9), 8, 15, X(8), 9, 15)
    # The cable: from the top of the drum down to the edge of the yard
    for z in range(0, 10):
        y = round(3 + (8 - 3) * (z / 8)) if z < 8 else 8
        d.set(X(5), y, z, "polished_basalt[axis=z]")
        d.set(X(5), y - 1, z, "polished_basalt[axis=z]") if z < 7 and round(3 + 5 * ((z + 1) / 8)) != y and z else None
    d.box(X(4), 1, 1, X(4), 2, 1, "polished_blackstone")            # A roller on two stands
    d.box(X(6), 1, 1, X(6), 2, 1, "polished_blackstone")
    d.set(X(5), 2, 1, "polished_basalt[axis=x]")
    d.mark(X(5), 3, 0, "cable", "north", 1 if flip else 0)
    for a in (3, 7):                                                # Warning stripes before it
        d.set(X(a), 1, 2, "yellow_concrete")
        d.set(X(a), 2, 2, "black_concrete")
        d.set(X(a), 3, 2, "yellow_concrete")


winch(4, False)
winch(40, True)

# ------------------------------------------------------------------------------------------------ Anchors and chain between them

def anchor(x, z, high, tilt=0, block="polished_blackstone", axis="x"):
    """An anchor that stands on its crown, its arms along the axis."""
    def put(a, y, b=0, what=block):
        d.set(x + (a if axis == "x" else b), y, z + (b if axis == "x" else a), what)
    for y in range(1, high + 1):
        put(0, y)
    for a in range(1, 4):
        for side in (-1, 1):
            put(side * a, 1 + (a * a) // 4)
    for side in (-1, 1):
        put(side * 3, 4)
        put(side * 2, 4, 0, stairs(block, {1: "east", -1: "west"}[side] if axis == "x" else {1: "south", -1: "north"}[side], top=True))
        put(side * 1, high - 1, 0, "dark_oak_log[axis=%s]" % axis)
        put(side * 2, high - 1, 0, "dark_oak_log[axis=%s]" % axis)
    put(0, high - 1, 0, "dark_oak_log[axis=%s]" % axis)


anchor(23, 9, 8)
anchor(30, 6, 9)
anchor(35, 11, 7)
for cx, cz, r in ((26, 4, 2.3), (33, 15, 1.8), (22, 13, 1.7)):      # Chain, link on link
    for x in range(int(cx - 3), int(cx + 4)):
        for z in range(int(cz - 3), int(cz + 4)):
            away = math.hypot(x - cx, z - cz)
            for y in range(1, 1 + max(0, round(r - away + 0.4))):
                d.set(x, y, z, "chiseled_deepslate" if (x + y + z) % 2 else "polished_deepslate")
            if r - 0.4 < away < r + 0.6 and d.get(x, 1, z) is None:
                d.set(x, 1, z, chain("x" if (x + z) % 2 else "z"))

# ------------------------------------------------------------------------------------------------ Plates, from the largest to the smallest

def plates(x, z, w, l, n, seed):
    """A heap of them, none quite on top of the other."""
    for i in range(n):
        ox, oz = (i * 7 + seed) % 2, (i * 5 + seed) % 2
        colour = ("cyan_concrete", "brown_concrete", "red_terracotta", "white_concrete", "blue_concrete", "red_terracotta", "black_concrete")[(i * 3 + seed) % 7]
        for a in range(w):
            for c in range(l):
                d.set(x + a + ox, 1 + i, z + c + oz, rust.on(colour, x + a, i * 9 + seed, z + c, 0.5))


plates(2, 20, 7, 8, 5, 1)
plates(12, 24, 5, 5, 4, 4)
plates(12, 19, 4, 3, 3, 2)
plates(18, 27, 2, 2, 5, 3)
plates(18, 23, 2, 2, 3, 0)
plates(18, 19, 2, 2, 2, 6)
for i in range(3):                                                  # Ribs and pipes in a rack
    d.box(2, 1 + i, 29, 10 - i, 1 + i, 29, "waxed_exposed_cut_copper" if i % 2 else "polished_basalt[axis=x]")
d.box(1, 1, 29, 1, 3, 29, "spruce_log[axis=y]")
d.box(11, 1, 29, 11, 3, 29, "spruce_log[axis=y]")
d.box(21, 1, 30, 22, 1, 30, "spruce_slab[type=top]")
d.set(21, 2, 30, "tripwire_hook[facing=north]")
d.set(22, 2, 30, chip("stone"))
d.set(23, 1, 29, "waxed_weathered_copper")
d.set(23, 2, 29, "lightning_rod[facing=up]")
d.set(23, 1, 28, "red_concrete")
d.set(23, 2, 28, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ The crane, once a mast

MX, MZ = 28, 22
d.cylinder(MX, 1, MZ, 2.6, 1, "foundation")
d.cylinder(MX, 2, MZ, 1.5, 2, "polished_deepslate")
d.set(MX, 1, MZ + 3, "wood_stairs[facing=north,half=bottom]")
for y in range(3, 24):
    d.set(MX, y, MZ, f"{'dark_oak_log' if y % 7 == 0 else 'stripped_spruce_log'}[axis=y]")
    if y < 14:
        for a, b in ((1, 0), (-1, 0), (0, -1)):
            d.set(MX + a, y, MZ + b, f"{'dark_oak_log' if y % 7 == 0 else 'stripped_spruce_log'}[axis=y]")
ladder(d, MX, 3, 17, MZ + 1, "south")
d.set(MX, 2, MZ + 2, "spruce_slab[type=bottom]")
for a in range(-2, 3):                                              # The top, still with its rail, and a chair in it
    for b in range(-2, 3):
        if abs(a) + abs(b) < 4 and (a, b) not in ((0, 0), (0, 1)):
            d.set(MX + a, 17, MZ + b, "spruce_planks")
            if max(abs(a), abs(b)) == 2:
                d.set(MX + a, 18, MZ + b, "spruce_fence")
d.set(MX - 1, 18, MZ, "spruce_stairs[facing=south,half=bottom]")
d.set(MX + 1, 18, MZ, "barrel[facing=up]")
d.set(MX + 1, 19, MZ, "flower_pot")
d.box(MX - 6, 21, MZ, MX + 6, 21, MZ, "stripped_dark_oak_log[axis=x]")   # A yard it kept
d.set(MX, 24, MZ, LAMP)
for side in (-1, 1):
    d.set(MX + side * 6, 20, MZ, LAMP)
tip = (13, 17, 17)                                                  # Its jib, out over the heaps
d.line(MX - 2, 4, MZ - 1, *tip, lambda x, y, z: "yellow_terracotta" if (x // 2) % 2 else "brown_concrete")
d.line(MX - 2, 5, MZ - 1, tip[0], tip[1] + 1, tip[2], lambda x, y, z: "brown_concrete" if (x // 2) % 2 else "yellow_terracotta")
at = [MX - 1, 21, MZ + 1]                                           # Its stay, link by link
goal = (tip[0], tip[1] + 2, tip[2])
d.set(MX, 21, MZ + 1, "stripped_dark_oak_log[axis=z]")
whole = [goal[k] - at[k] for k in range(3)]
for i in range(1, 27):
    for k, axis in ((1, "y"), (2, "z"), (0, "x")):
        want = round((MX - 1, 21, MZ + 1)[k] + whole[k] * i / 26)
        if want != at[k]:
            at[k] = want
            if d.get(*at) is None:
                d.set(*at, chain(axis))
d.box(tip[0], 9, tip[2], tip[0], tip[1] - 1, tip[2], chain())
d.set(tip[0], 8, tip[2], "polished_blackstone")
for a in range(-2, 3):
    for b in range(-1, 2):
        d.set(tip[0] + a, 7, tip[2] + b, rust.on("cyan_concrete", tip[0] + a, 7, tip[2] + b, 0.5))
# The house of its winch, turning with it
d.box(MX + 2, 2, MZ - 1, MX + 5, 2, MZ + 1, "polished_deepslate")
d.box(MX + 3, 1, MZ - 1, MX + 5, 1, MZ + 1, "foundation")
d.box(MX + 3, 3, MZ - 1, MX + 3, 4, MZ - 1, "accent")
d.box(MX + 5, 3, MZ - 1, MX + 5, 5, MZ + 1, "accent")
d.box(MX + 3, 3, MZ - 1, MX + 5, 5, MZ - 1, lambda x, y, z: PANE if y == 4 and x == MX + 4 else "accent")
d.box(MX + 2, 6, MZ - 2, MX + 6, 6, MZ + 2, "roof_slab[type=bottom]")
d.set(MX + 4, 3, MZ, "polished_blackstone")
d.set(MX + 4, 4, MZ, "lever[face=floor,facing=west]")
d.box(MX + 2, 3, MZ + 1, MX + 2, 5, MZ + 1, "spruce_fence")
d.set(MX + 3, 1, MZ + 2, "wood_stairs[facing=north,half=bottom]")
d.set(MX + 4, 1, MZ + 2, "wood_stairs[facing=north,half=bottom]")

# ------------------------------------------------------------------------------------------------ The propeller

px, pz = 35, 26
for y in range(1, 10):
    for z in range(pz - 5, pz + 6):
        r, t = math.hypot(y - 5, z - pz), math.atan2(y - 5, z - pz)
        if r <= 1.3:
            d.box(px - 1, y, z, px + 1, y, z, "waxed_cut_copper")
        elif r < 4.6 and math.cos(4 * (t - 0.5 - r * 0.1)) > 0.05 + 0.12 * abs(r - 3):
            twist = 1 if math.sin(4 * (t - 0.5 - r * 0.1)) > 0 else 0
            d.set(px + twist, y, z, "waxed_cut_copper" if rust.noise.share(px, y, z) < 0.6 else "waxed_exposed_cut_copper")
for z in (pz - 1, pz, pz + 1):
    for y in range(1, 4):
        if d.get(px, y, z) is None and y < 3:
            d.set(px, y, z, "spruce_log[axis=x]")
for x in (px - 1, px + 2):
    d.box(x, 1, pz - 2, x, 1, pz + 2, "spruce_log[axis=z]")

# ------------------------------------------------------------------------------------------------ The canteen: half a hull, upside down

CX = 10
NORTH, BOW = 36, 55


def half(y, z):
    """Upside down, so that she is widest at the bottom."""
    wide = {2: 7.5, 3: 7.5, 4: 7.3, 5: 6.9, 6: 6.1, 7: 4.9, 8: 3.4, 9: 1.6}.get(y, -1)
    tip = BOW + 0.4 - 0.55 * (y - 2)
    if z < NORTH or z > tip:
        return -1
    return wide * (1 - (1 - min(1, (tip - z + 0.5) / 11)) ** 2.1)


cells = {(x, y, z) for y in range(2, 10) for z in range(NORTH, BOW + 1) for x in range(0, 21) if half(y, z) >= 0 and abs(x - CX) <= max(half(y, z), 0.4)}
for x, y, z in cells:
    shell = any((x + a, y, z + b) not in cells for a in (-1, 0, 1) for b in (-1, 0, 1)) or (x, y + 1, z) not in cells
    if y == 2:                                                      # Floor and footing follow her outline
        d.set(x, 0, z, "floor")
        if any((x + a, y, z + b) not in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
            d.set(x, 1, z, "foundation")
    if not shell:
        continue
    if z == NORTH and any((x + a, y, z) in cells and (x, y + 1, z) in cells for a in (-1,)) and (x - 1, y, z) in cells and (x + 1, y, z) in cells and (x, y + 1, z) in cells:
        d.set(x, y, z, "wall")
    else:
        d.set(x, y, z, rust.on("black_concrete" if y < 5 else WHITE if y == 5 else "red_terracotta", x, y, z, 0.3 if y < 6 else 0.22) if y != 5 or True else None)
for z in range(NORTH, BOW - 3):                                     # Her keel, with windows either side of it
    d.set(CX, 10, z, "dark_oak_log[axis=z]")
    if z % 5 in (2, 3) and z < 49:
        for x in (CX - 2, CX + 2):
            d.set(x, 9 if (x, 9, z) in cells else 8, z, "glass")
        for x in (CX - 3, CX + 3):
            d.set(x, 8, z, "glass") if (x, 9, z) not in cells else None
# The cut, filled in with a wall: door, windows, a lamp
for x in range(CX - 6, CX + 7):
    d.set(x, 1, NORTH, "wall")
d.clear(CX - 1, 1, NORTH, CX + 1, 3, NORTH)
for x in (CX - 2, CX + 2):
    d.box(x, 1, NORTH, x, 4, NORTH, "accent")
d.box(CX - 1, 4, NORTH, CX + 1, 4, NORTH, "accent")
for x in (CX - 5, CX - 4, CX + 4, CX + 5):
    d.box(x, 2, NORTH, x, 3, NORTH, PANE)
for x in range(CX - 2, CX + 3):
    d.set(x, 6, NORTH, PANE if x != CX else "wall")
d.set(CX, 5, NORTH - 1, LAMP)
d.door(CX - 1, 1, NORTH, "south", "wood", open=True)
d.door(CX + 1, 1, NORTH, "south", "wood", hinge="right", open=True)
d.box(CX - 1, 3, NORTH, CX + 1, 3, NORTH, "glass")
# A second door towards the lane, and portholes
DOOR = 43
ex = max(x for x, y, z in cells if y == 2 and z == DOOR)
for z in (DOOR - 1, DOOR, DOOR + 1):
    d.box(ex - 1, 1, z, ex, 4, z, "accent" if z != DOOR else None)
d.clear(ex - 1, 1, DOOR, ex, 2, DOOR)
d.box(ex - 1, 3, DOOR, ex, 4, DOOR, "accent")
d.set(ex + 1, 4, DOOR, "trim_slab[type=bottom]")
d.door(ex, 1, DOOR, "west", "wood")
for z in range(38, 52, 3):
    for side in (-1, 1):
        if side > 0 and abs(z - DOOR) < 2:
            continue
        xs = [x for x, y, c in cells if y == 3 and c == z]
        x = min(xs) if side < 0 else max(xs)
        d.set(x, 3, z, "glass")
        d.set(x + side, 3, z, "iron_trapdoor[facing=%s,half=bottom,open=true]" % ("east" if side > 0 else "west"))
# Her ribs, inside
shells = {at for at in cells if any((at[0] + a, at[1], at[2] + b) not in cells for a in (-1, 0, 1) for b in (-1, 0, 1)) or (at[0], at[1] + 1, at[2]) not in cells}
for z in (40, 45, 49):
    for x, y, c in cells:
        if c == z and (x, y, c) not in shells and any(each in shells for each in ((x - 1, y, z), (x + 1, y, z), (x, y + 1, z))):
            d.set(x, y, z, "dark_oak_planks")
            if y == 2:
                d.set(x, 1, z, "dark_oak_planks")
for z in (38, 42, 47):                                          # Lamps on a chain
    d.box(CX, 7, z, CX, 8, z, chain())
    d.set(CX, 6, z, LAMP)
# Long tables with benches
for z in range(38, 46):
    if z == DOOR or z == DOOR + 1:
        continue
    for x in (CX - 4, CX + 2):
        d.set(x, 1, z, "spruce_trapdoor[facing=north,half=top,open=false]")
        d.set(x - 1, 1, z, "spruce_stairs[facing=west,half=bottom]")
        d.set(x + 1, 1, z, "spruce_stairs[facing=east,half=bottom]")
for x, z, block in ((CX - 4, 38, "flower_pot"), (CX - 4, 40, "heavy_weighted_pressure_plate"), (CX - 4, 44, chip("spruce")), (CX + 2, 39, "heavy_weighted_pressure_plate"), (CX + 2, 41, "flower_pot"), (CX + 2, 45, "cake[bites=4]"), (CX - 4, 45, "heavy_weighted_pressure_plate")):
    d.set(x, 2, z, block)
# Counter and kitchen in the bow
for x in range(CX - 5, CX + 6):
    if d.get(x, 1, 47) is None:
        d.set(x, 1, 47, "smooth_quartz" if x != CX + 4 else None)
for x, block in ((-3, "decorated_pot[facing=north]"), (-1, "heavy_weighted_pressure_plate"), (1, "flower_pot")):
    d.set(CX + x, 2, 47, block)
d.set(CX - 5, 1, 48, None)
for z in range(48, 54):
    for x in range(CX - 6, CX + 7):
        if (x, 2, z) in cells:
            d.set(x, 0, z, "white_terracotta" if (x + z) % 2 else "light_gray_terracotta")
for x, block in ((-2, "furnace[facing=north,lit=false]"), (-1, "smoker[facing=north,lit=false]"), (0, "smoker[facing=north,lit=false]"), (1, "water_cauldron[level=1]"), (2, "smooth_quartz")):
    d.set(CX + x, 1, 51, block)
d.box(CX - 1, 2, 51, CX - 1, 8, 51, "polished_basalt[axis=y]")
d.box(CX - 1, 9, 50, CX - 1, 12, 50, "brick_wall")
d.set(CX - 1, 8, 50, "polished_basalt[axis=z]")
d.loot(CX + 3, 1, 50, "kitchen", "west")
d.set(CX - 3, 1, 50, "barrel[facing=up]")
d.set(CX - 3, 2, 50, "hay_block[axis=y]")
d.set(CX - 4, 1, 49, "barrel[facing=up]")
d.box(CX, 6, 48, CX, 8, 48, chain())
d.set(CX, 5, 48, LAMP)
# Benches and a washing trough outside
for x in (4, 5, 6, 14, 15, 16):
    d.set(x, 1, 35, "wood_stairs[facing=south,half=bottom]")
d.box(1, 1, 38, 1, 1, 42, "water_cauldron[level=3]")
d.box(0, 1, 38, 0, 2, 42, "foundation")

# ------------------------------------------------------------------------------------------------ The lane: for sale

def awning(x1, z1, x2, z2, colour, high=5):
    for x in (x1, x2):
        for z in (z1, z2):
            d.box(x, 1, z, x, high - 1, z, "spruce_fence")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, high, z, colour if (z // 2) % 2 else "white_wool")


def wheel(x, y, z, axis="x"):
    """A ship's wheel, five across, that stands on its stand."""
    for a in range(-2, 3):
        for b in range(-2, 3):
            r = abs(a) + abs(b)
            at = (x, y + b, z + a) if axis == "x" else (x + a, y + b, z)
            if r == 0:
                d.set(*at, "dark_oak_log[axis=%s]" % axis)
            elif (abs(a) == 2) != (abs(b) == 2) and r == 2:
                d.set(*at, "spruce_fence")
            elif max(abs(a), abs(b)) == 1:
                d.set(*at, "spruce_planks" if r == 2 else "spruce_fence")


WEST, EAST = 21, 34                                                 # Where the two rows stand
# Bells under a beam, from the largest to the smallest
d.box(WEST, 1, 52, WEST, 4, 52, "wood_log[axis=y]")
d.box(WEST, 1, 46, WEST, 4, 46, "wood_log[axis=y]")
d.box(WEST, 5, 45, WEST, 5, 53, "wood_beam[axis=z]")
for z, y in ((51, 2), (50, 3), (49, 3), (48, 4), (47, 4)):
    d.set(WEST, y, z, "bell[attachment=ceiling,facing=east]")
    for h in range(y + 1, 5):
        d.set(WEST, h, z, chain())
d.set(WEST, 1, 51, "waxed_cut_copper_slab[type=bottom]")
d.set(WEST + 1, 1, 49, "barrel[facing=up]")
d.set(WEST + 1, 2, 49, "bell[attachment=floor,facing=east]")
# Wheels
for z in (41, 36):
    wheel(WEST, 4, z)
    d.set(WEST, 1, z, "wood_log[axis=y]")
    d.set(WEST, 2, z, "spruce_fence")
d.set(WEST, 1, 39, "barrel[facing=up]")
d.set(WEST, 2, 39, "lodestone")
# Portholes in racks
for z in range(37, 44):
    for y in range(1, 6):
        edge = y in (1, 3, 5) or z % 2 == 1
        d.set(EAST + 1, y, z, "wood" if edge else "glass")
        if not edge:
            d.set(EAST, y, z, "waxed_copper_trapdoor[facing=west,half=bottom,open=true]" if y == 2 or z == 40 else "iron_trapdoor[facing=west,half=bottom,open=true]")
for z in range(36, 45):
    d.set(EAST + 1, 6, z, "roof_slab[type=bottom]")
    d.set(EAST, 6, z, "roof_slab[type=bottom]")
# Doors that lead nowhere
for i, (z, kind) in enumerate(((46, "crimson"), (48, "birch"), (50, "dark_oak"), (52, "warped"), (54, "spruce"))):
    d.door(EAST, 1, z, "east", kind, open=i == 2)
    d.set(EAST, 3, z, "wood_slab[type=bottom]")
    d.box(EAST, 1, z - 1, EAST, 2, z - 1, "wood_log[axis=y]")
    d.set(EAST, 3, z - 1, "wood_log[axis=y]")
d.box(EAST, 1, 55, EAST, 3, 55, "wood_log[axis=y]")
# Lanterns, red and green and white, and a table with the till
d.box(33, 1, 30, 36, 1, 30, "wood_slab[type=top]")
for i, glass in enumerate(("red_stained_glass", "lime_stained_glass", "yellow_stained_glass")):
    d.set(33 + i, 2, 30, LAMP)
    d.set(33 + i, 3, 30, glass)
d.set(36, 2, 30, "target")
# Two anchors at the gate, and the company's sign between them
for side, x in ((-1, 23), (1, 33)):
    d.box(x, 1, 55, x, 8, 55, "wood_log[axis=y]")
    d.set(x, 1, 55, "foundation")
    d.set(x, 9, 55, LAMP)
d.box(21, 7, 55, 35, 7, 55, "wood_beam[axis=x]")
for a, y in ((0, 12), (-1, 12), (1, 12), (0, 11), (0, 10), (0, 9), (0, 8), (-1, 8), (1, 8), (-2, 9), (2, 9), (-3, 10), (3, 10), (-2, 10), (2, 10)):
    d.set(28 + a, y, 55, BROWN if (a + y) % 3 else OXIDE)
for x in (24, 32):
    d.box(x, 5, 55, x, 6, 55, chain())
    d.set(x, 4, 55, "bell[attachment=ceiling,facing=north]" if x == 32 else LAMP)

# ------------------------------------------------------------------------------------------------ Cabins stacked like boxes

def cabin(x, y, z, colour, trim, inside, layout, window=PANE, doorwood="birch"):
    """Seven deep and five wide, cut out of some ship in one piece. Its door looks west."""
    for a in range(7):
        for c in range(5):
            for h in range(5):
                side = a in (0, 6) or c in (0, 4)
                corner = a in (0, 6) and c in (0, 4)
                px, py, pz = x + a, y + h, z + c
                if h == 0:
                    d.set(px, py, pz, trim if side else inside)
                elif h == 4:
                    d.set(px, py, pz, trim if side else WHITE)
                elif side:
                    d.set(px, py, pz, rust.on(trim if corner else colour, px, py, pz, 0.22))
    d.door(x, y + 1, z + 1, "east", doorwood)
    d.set(x, y + 2, z + 3, window)
    d.set(x + 6, y + 2, z + 1, window)
    d.set(x + 6, y + 2, z + 3, window)
    d.set(x + 2, y + 3, z + 2, LAMP)
    layout(x, y + 1, z)


def sleeper(colour, *things, both=True):
    def layout(x, y, z):
        d.bed(x + 4, y, z + 3, "east", colour)
        if both:
            d.bed(x + 4, y, z + 1, "east", colour)
        d.set(x + 5, y, z + 2, "barrel[facing=up]")
        for a, h, c, block in things:
            d.set(x + a, y + h, z + c, block)
    return layout


def washroom(x, y, z):
    for a in (2, 4):
        d.set(x + a, y, z + 3, "water_cauldron[level=1]")
        d.set(x + a, y + 1, z + 3, "tripwire_hook[facing=north]")
    for a in (3, 5):
        d.set(x + a, y, z + 1, "smooth_quartz_stairs[facing=north,half=bottom]")
        d.set(x + a - 1, y, z + 1, "birch_trapdoor[facing=west,half=bottom,open=true]") if a == 5 else None
    d.set(x + 5, y, z + 2, "cauldron")


S = 20
ROWS = (S, S + 5, S + 10)
boxes = {
    (0, 0): (47, WHITE, "gray_concrete", "white_terracotta", washroom),
    (0, 1): (48, "cyan_concrete", WHITE, "birch_planks", sleeper("red", (2, 0, 3, "spruce_stairs[facing=south,half=bottom]"), (1, 0, 3, "jukebox"))),
    (0, 2): (47, "red_terracotta", "brown_concrete", "spruce_planks", sleeper("gray", (1, 0, 3, "crafting_table"), (1, 1, 3, "flower_pot"), (2, 0, 3, "anvil[facing=east]"))),
    (1, 0): (48, "green_terracotta", WHITE, "spruce_planks", sleeper("lime", (1, 0, 3, "potted_fern"), (2, 0, 3, "azalea"), (1, 1, 3, None))),
    (1, 1): (47, WHITE, "light_blue_concrete", "birch_planks", sleeper("light_blue", (1, 0, 3, "spruce_planks"), (1, 1, 3, "cake[bites=5]"), (2, 0, 3, "spruce_stairs[facing=east,half=bottom]"))),
    (1, 2): (48, "yellow_terracotta", "brown_concrete", "dark_oak_planks", sleeper("yellow", (1, 0, 3, "chiseled_bookshelf[facing=east]"), (1, 1, 3, None), (2, 0, 3, "lectern[facing=north]"), both=False)),
    (2, 0): (47, "blue_concrete", WHITE, "birch_planks", sleeper("white", (1, 0, 3, "loom[facing=north]"), (2, 0, 3, "spruce_stairs[facing=west,half=bottom]"))),
    (2, 1): (48, "light_gray_concrete", "red_terracotta", "spruce_planks", sleeper("orange", (1, 0, 3, "note_block"), (2, 0, 3, "barrel[facing=up]"), (2, 1, 3, chip("birch")))),
    (2, 2): (47, WHITE, "gray_concrete", "dark_oak_planks", sleeper("black", (1, 0, 3, "decorated_pot[facing=north]"), (2, 0, 3, "bookshelf"), both=False)),
}
for (level, row), (x, colour, trim, inside, layout) in sorted(boxes.items()):
    cabin(x, level * 5, ROWS[row], colour, trim, inside, layout, doorwood=("birch", "spruce", "dark_oak")[(level + row) % 3], window="glass" if (level + row) % 2 else PANE)
for (level, row) in ((0, 1), (1, 0), (1, 2), (2, 1)):               # Thresholds before those that stand further back
    for c in range(5):
        d.set(47, level * 5, ROWS[row] + c, "spruce_planks")
d.loot(49, 6, 33, "home", "north")
d.loot(48, 1, 32, "tools", "east")
# Galleries and stairs
for y in (5, 10, 15):
    for x in range(43, 47):
        for z in range(18, 36):
            d.set(x, y, z, "spruce_planks" if x < 46 else "spruce_planks")
    for x in range(43, 47):
        for z in (18, 35):
            d.set(x, y + 1, z, BARS)
    for z in range(18, 36):
        d.set(42, y, z, "spruce_slab[type=top]")
        d.set(42, y + 1, z, BARS)
    d.set(42, y + 1, 18, BARS)
for z in (18, 26, 35):
    d.box(42, 1, z, 42, 14, z, "spruce_log[axis=y]")
    for y in (4, 9, 14):
        d.set(44, y, z if z != 18 else 19, LAMP)
d.flight(43, 1, 34, "north", 5, 1, "spruce", "spruce_planks")
d.flight(43, 6, 29, "north", 5, 1, "spruce", "spruce_planks")
d.flight(43, 11, 24, "north", 5, 1, "spruce", "spruce_planks")
for y, z1, z2 in ((5, 31, 34), (10, 26, 29), (15, 21, 24)):         # Rails beside the stairwells
    for z in range(z1, z2 + 1):
        d.set(44, y + 1, z, BARS)
    d.set(43, y + 1, z2 + 1, BARS)
for z in range(18, 20):
    d.set(43, 16, 18, BARS)
# On the very top the wheelhouse of a tug, which everybody shares
for x in range(47, 55):
    for z in range(18, 36):
        if d.get(x, 15, z) is None and z > 19 and z < 35:
            d.set(x, 15, z, "spruce_planks")
for x in range(47, 55):
    for z in range(20, 35):
        if (x in (47, 54) or z in (20, 34)) and not 24 <= z <= 30:
            d.set(x, 16, z, BARS) if x != 47 else None
d.clear(47, 16, 20, 47, 16, 23)
for a in range(0, 7):
    for c in range(0, 7):
        x, z = 48 + a, 24 + c
        if a in (0, 6) and c in (0, 6):
            continue
        rim = a in (0, 6) or c in (0, 6) or (a in (1, 5) and c in (0, 6))
        if rim:
            for y in range(16, 19):
                d.set(x, y, z, PANE if y == 17 and (a + c) % 3 else rust.on("red_concrete" if y == 16 else WHITE, x, y, z, 0.15))
        d.set(x, 15, z, "birch_planks")
        d.set(x, 19, z, rust.on(WHITE, x, 19, z, 0.2))
for a in range(-1, 8):
    for c in range(-1, 8):
        if d.get(48 + a, 19, 24 + c) is None and not (a in (-1, 7) and c in (-1, 7)) and 48 + a < 57:
            d.set(48 + a, 19, 24 + c, "red_nether_brick_slab[type=top]")
d.clear(48, 16, 27, 48, 17, 27)
d.door(48, 16, 27, "east", "spruce", open=True)
d.set(51, 16, 27, "spruce_trapdoor[facing=north,half=top,open=false]")
d.set(51, 16, 28, "spruce_trapdoor[facing=north,half=top,open=false]")
d.set(51, 17, 27, chip("birch"))
d.set(51, 17, 28, "flower_pot")
d.set(50, 16, 27, "spruce_stairs[facing=west,half=bottom]")
d.set(52, 16, 28, "spruce_stairs[facing=east,half=bottom]")
d.set(51, 16, 26, "spruce_stairs[facing=north,half=bottom]")
d.set(53, 17, 27, "target")
d.set(51, 16, 29, "jukebox")
d.set(51, 18, 27, LAMP)
d.box(51, 20, 28, 51, 22, 28, "red_concrete")
d.set(51, 23, 28, LAMP)
d.box(49, 20, 26, 49, 20, 28, "orange_wool")
# Washing between the cabins and the crane, a bench below
d.set(41, 1, 27, "wood_stairs[facing=east,half=bottom]")
d.set(41, 1, 28, "wood_stairs[facing=east,half=bottom]")
d.set(41, 1, 29, "barrel[facing=up]")
d.set(41, 2, 29, "flower_pot")

# ------------------------------------------------------------------------------------------------ The office

OX, OZ, OE, OS = 38, 40, 55, 54
GREEN = "white_terracotta"
d.box(OX, 0, OZ, OE, 0, OS, "floor")
d.walls(OX, 1, OZ, OE, 9, OS, "wall")
d.walls(OX, 1, OZ, OE, 1, OS, "foundation")
d.box(OX + 1, 5, OZ + 1, OE - 1, 5, OS - 1, "floor")
for x in range(OX - 1, OE + 2):                                     # Bands and a cornice
    for z in (OZ - 1, OS + 1):
        d.set(x, 5, z, "trim_slab[type=top]")
for z in range(OZ - 1, OS + 2):
    for x in (OX - 1, OE + 1):
        d.set(x, 5, z, "trim_slab[type=top]")
for x in (OX, 42, 51, OE):                                          # Piers
    for z, out in ((OZ, -1), (OS, 1)):
        d.box(x, 1, z + out, x, 9, z + out, "accent")
        d.set(x, 1, z + out, "foundation")
for z in (OZ + 1, 47, OS - 1):
    for x, out in ((OX, -1), (OE, 1)):
        d.box(x + out, 1, z, x + out, 9, z, "accent")
        d.set(x + out, 1, z, "foundation")
top = d.hip_roof(OX - 1, OZ - 1, OE + 1, OS + 1, 10, height=6)
d.box(OX, 10, OZ, OE, 10, OS, lambda x, y, z: "floor" if d.get(x, y, z) is None else None)
for x in range(44, 50):                                             # A skylight, and two chimneys
    d.set(x, top, 47, "glass") if d.get(x, top, 47) else None
d.box(41, 11, 43, 41, top + 2, 43, "accent")
d.set(41, top + 3, 43, "trim_slab[type=bottom]")


def window(side, along, y):
    """Two high, with a round head like a porthole's, and a sill."""
    for a in (0, 1):
        if side in ("north", "south"):
            z, out = (OZ, OZ - 1) if side == "north" else (OS, OS + 1)
            d.box(along + a, y, z, along + a, y + 1, z, PANE)
            d.set(along + a, y - 1, out, "trim_slab[type=top]")
            d.set(along + a, y + 2, z, "trim")
        else:
            x, out = (OX, OX - 1) if side == "west" else (OE, OE + 1)
            d.box(x, y, along + a, x, y + 1, along + a, PANE)
            d.set(out, y - 1, along + a, "trim_slab[type=top]")
            d.set(x, y + 2, along + a, "trim")


for x in (40, 53 - 1):
    window("south", x, 2)
    window("south", x, 7)
for x in (44, 48):
    window("south", x, 7)
for z in (43, 50):
    window("west", z, 2)
    window("west", z, 7)
    window("east", z, 7)
window("east", 50, 2)
for x in range(43, 51):                                             # The director's window: the whole beach
    d.box(x, 7, OZ, x, 8, OZ, PANE)
    d.set(x, 6, OZ - 1, "trim_slab[type=top]")
    d.set(x, 9, OZ, "trim")
# Front door, under a boat
d.clear(46, 1, OS, 47, 3, OS)
d.door(46, 1, OS, "north", "wood")
d.door(47, 1, OS, "north", "wood", hinge="right")
d.box(46, 3, OS, 47, 3, OS, PANE)
for x in (44, 49):
    d.box(x, 1, 56, x, 3, 56, "trim_wall")
    d.set(x, 1, OS, "foundation")
for x, block in ((43, "stairs"), (44, "full"), (45, "full"), (46, "full"), (47, "full"), (48, "full"), (49, "full"), (50, "stairs")):
    for z in (55, 56):
        d.set(x, 4, z, "white_concrete" if block == "full" else stairs("smooth_quartz", "east" if x < 46 else "west"))
d.box(44, 5, 56, 49, 5, 56, "waxed_cut_copper_slab[type=bottom]")
d.set(45, 3, 56, LAMP)
d.set(48, 3, 56, LAMP)
d.box(43, 0, 55, 50, 0, 56, "paving")
d.box(32, 0, 56, 43, 0, 56, "paving")

# Ground floor: a hall with the wall of models in the north, the pay window in the west, lockers and wash place in the east
d.box(OX + 1, 1, 46, 42, 4, 46, "wood")
d.box(43, 1, 46, 43, 4, 53, "wood")
d.clear(43, 2, 49, 43, 3, 51)
d.box(43, 1, 49, 43, 1, 51, "wood")
d.clear(40, 1, 46, 40, 2, 46)
d.door(40, 1, 46, "south", "wood")
for z in (49, 50, 51):
    d.set(43, 2, z, BARS if z != 50 else None)
for x, y, z, block in ((42, 1, 50, "spruce_stairs[facing=west,half=bottom]"), (39, 1, 53, "chiseled_bookshelf[facing=east]"), (39, 2, 53, "bookshelf"), (39, 1, 52, "barrel[facing=east]"), (39, 2, 52, "barrel[facing=east]"),
                       (42, 1, 53, "iron_block"), (41, 1, 53, "spruce_planks"), (41, 2, 53, "flower_pot"), (39, 1, 48, "potted_dead_bush"), (41, 4, 50, LAMP)):
    d.set(x, y, z, block)
d.loot(42, 1, 48, "office", "west")
d.box(50, 1, 46, OE - 1, 4, 46, "wood")
d.box(50, 1, 47, 50, 4, 53, "wood")
d.clear(50, 1, 48, 50, 2, 48)
for z in range(50, 54):                                             # Lockers, a bench, helmets
    d.set(54, 1, z, "iron_trapdoor[facing=west,half=bottom,open=true]")
    d.set(54, 2, z, "iron_trapdoor[facing=west,half=bottom,open=true]")
for z in (51, 52):
    d.set(52, 1, z, "spruce_slab[type=bottom]")
    d.set(51, 3, z, "tripwire_hook[facing=east]")
d.set(54, 1, 48, "water_cauldron[level=2]")
d.set(54, 1, 47, "smooth_quartz")
d.set(52, 4, 50, LAMP)
d.set(52, 1, 53, "orange_wool")
d.set(53, 1, 53, "yellow_wool")
# The models along the walls, each with its light. The stand in the middle has its lights too, and nothing on it
for x, z, kind, axis in ((39, 41, "liner", "x"), (43, 41, "tug", "x"), (47, 41, "freighter", "x"), (51, 41, "ferry", "x"), (39, 43, "trawler", "z"), (54, 43, "liner", "z"), (51, 45, "freighter", "x")):
    for i in range(-1, 4):
        at = (x + i, z) if axis == "x" else (x, z + i)
        if not (OX < at[0] < OE and OZ < at[1] < 46) or i in (-1, 3) and axis == "z":
            continue
        d.set(at[0], 1, at[1], LAMP if i == 1 else "dark_oak_planks")
        if z == 41 and i in (-1, 3):
            d.box(at[0], 2, at[1], at[0], 4, at[1], "dark_oak_planks")
    model(d, x, 2, z, kind, axis)
    d.set(x + (1 if axis == "x" else 0), 4, z + (0 if axis == "x" else 1), LAMP)
d.box(44, 1, 43, 48, 1, 45, "smooth_quartz_slab[type=bottom]")
d.box(45, 1, 44, 47, 1, 44, "dark_oak_planks")
d.set(46, 1, 44, LAMP)
d.box(45, 2, 44, 47, 2, 44, "light_gray_carpet")
d.set(46, 4, 44, LAMP)
d.set(46, 4, 49, LAMP)
d.box(44, 1, 52, 44, 1, 53, "wood_stairs[facing=west,half=bottom]")
d.box(45, 1, 47, 48, 1, 53, lambda x, y, z: "red_carpet" if x in (46, 47) else None)
# Stairs up, along the east wall of the hall
d.flight(49, 1, 52, "north", 5, 1, "wood", "wood")
for z in range(48, 53):
    d.set(48, 6, z, "wood_fence")
d.set(49, 6, 53, "wood_fence")
d.set(48, 6, 53, "wood_fence")
# Upstairs: the director before his window, the drawing office, his bed
d.box(OX + 1, 6, 46, OE - 1, 9, 46, "wood")
d.clear(47, 6, 46, 48, 7, 46)
d.box(OX + 1, 5, OZ + 1, OE - 1, 5, 45, "dark_oak_planks")
d.box(44, 6, 42, 49, 6, 44, "green_carpet")
d.box(45, 6, 42, 47, 6, 42, "dark_oak_stairs[facing=south,half=top]")
d.set(46, 6, 43, "dark_oak_stairs[facing=south,half=bottom]")
d.set(45, 7, 42, "flower_pot")
d.set(47, 7, 42, chip("birch"))
d.set(44, 6, 41, "lightning_rod[facing=up]")
d.set(50, 6, 41, "decorated_pot[facing=south]")
d.box(OX + 1, 6, 41, OX + 1, 8, 45, lambda x, y, z: "bookshelf" if (y + z) % 3 else "chiseled_bookshelf[facing=east]")
d.bed(54, 6, 42, "north", "brown")
d.set(54, 6, 43, "dark_oak_planks")
d.set(54, 7, 43, "white_carpet")
d.loot(54, 6, 45, "treasure", "west")
d.set(53, 6, 45, "iron_block")
d.set(46, 9, 43, LAMP)
for x in (40, 41, 44, 45):                                          # Ships on paper, cut into numbered pieces
    d.set(x, 6, 49, "cartography_table" if x % 2 else "spruce_slab[type=top]")
    d.set(x, 7, 49, "white_carpet" if x % 2 == 0 else None)
    d.set(x, 6, 50, "spruce_stairs[facing=south,half=bottom]")
d.box(OX + 1, 6, 53, 45, 7, 53, lambda x, y, z: "chiseled_bookshelf[facing=north]" if (x + y) % 2 else "barrel[facing=north]")
d.loot(53, 6, 52, "office", "west")
d.set(53, 6, 53, "spruce_planks")
d.set(53, 7, 53, "potted_cactus")
d.box(52, 6, 49, 53, 6, 49, "spruce_slab[type=top]")
d.set(42, 9, 50, LAMP)
d.set(52, 9, 50, LAMP)

# The attic: women, lions and kings from the bows of ships, most of them under sheets
ladder(d, OE - 1, 6, 10, 47, "west")
d.clear(OE - 1, 11, 47, OE - 1, 12, 47)
d.set(OE - 1, 11, 47, None)
for i, (x, z, gown, head) in enumerate(((43, 44, "white_wool", "white_wool"), (45, 44, "warped_planks", "white_terracotta"), (47, 44, "white_wool", "white_wool"), (49, 44, "red_terracotta", "yellow_terracotta"), (51, 44, "white_wool", "white_wool"),
                                       (43, 50, "white_wool", "white_wool"), (45, 50, "blue_terracotta", "white_terracotta"), (47, 50, "white_wool", "white_wool"))):
    d.set(x, 11, z, gown)
    d.set(x, 12, z, head)
    d.set(x, 13, z, "white_carpet" if head == "white_wool" else "brown_carpet" if i % 2 else None)
d.loot(50, 11, 50, "warehouse", "north")
d.set(46, 10, 47, LAMP)

# ------------------------------------------------------------------------------------------------ Lamps, a lorry, the rest

for x, z in ((24, 34), (32, 34), (24, 17), (32, 18)):
    lamppost(x, z)
# A lorry, loaded, its nose to the gate
for z in range(31, 34):
    d.box(12, 1, z, 18, 1, z, "polished_blackstone" if z != 32 else "gray_concrete")
    d.box(12, 2, z, 15, 2, z, rust.on("brown_concrete", 12, 2, z, 0.5))
    d.box(17, 2, z, 18, 2, z, "orange_terracotta")
    d.set(17, 3, z, "orange_terracotta")
    d.set(18, 3, z, "black_stained_glass")
d.box(12, 3, 31, 14, 3, 33, "red_terracotta")
d.box(12, 4, 32, 13, 4, 33, "brown_concrete")
d.set(19, 1, 31, button("east", "polished_blackstone"))

d.save()
