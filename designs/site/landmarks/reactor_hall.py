"""The reactor: a round dome of pale concrete in a ring of lower buildings, and a pool in it that still glows a little.

  Middle  the hall under the dome: pool and bridge, two steam generators, the lid of the vessel on its stand, the round crane
  South   way in, changing room, showers, airlock; control room and mess above
  West    diesel engines, workshop; stairs to the roof, and from there over the dome
  North   fuel store under its square lids, loading bay | vent stack
  East    valve house, where the two steam pipes leave for the turbine hall
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs

d = Design("reactor_hall", "Reactor hall", size=61, world="site")

WHITE, PALE, GREY, BLUE, STEEL = "white_concrete", "light_gray_concrete", "gray_concrete", "light_blue_concrete", "polished_andesite"
SKIN, DOME, DARK, LAGGING = "smooth_stone", "smooth_quartz", "polished_deepslate", "smooth_quartz"
LAMP, BARS = "redstone_lamp", "iron_bars"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
CX, CZ = 30, 30.5
OUT, IN = 19, 17                         # The round wall is two thick
SPRING, RISE = 26, 18                    # Where the dome begins, and how high it is
CRANE = 24                               # The ring on which the crane runs


def far(x, z):
    return math.hypot(x - CX, z - CZ)


def angle(x, z):
    """Degrees, clockwise on the map: 0 east, 90 south, 180 west, 270 north."""
    return math.degrees(math.atan2(z - CZ, x - CX)) % 360


def spot(a, r):
    a = math.radians(a)
    return round(CX + r * math.cos(a)), round(CZ + r * math.sin(a))


def ring(y1, y2, inner, outer, block, where=None):
    for x in range(61):
        for z in range(61):
            if inner < far(x, z) <= outer and (where is None or where(x, z)):
                d.box(x, y1, z, x, y2, z, block)


def outer_only(block):
    """Draws only outside the round wall, so that the ring of buildings fits around it."""
    return lambda x, y, z: (block(x, y, z) if callable(block) else block) if far(x, z) > OUT else None


def pipe(points, body=LAGGING, band=PALE, every=6, start=2):
    """A round pipe three blocks thick along these points."""
    for a, b in zip(points, points[1:]):
        axis = next(i for i in range(3) if a[i] != b[i])
        step = 1 if b[axis] > a[axis] else -1
        others = [k for k in range(3) if k != axis]
        for n in range(a[axis], b[axis] + step, step):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    at = list(a)
                    at[axis] = n
                    at[others[0]] += i
                    at[others[1]] += j
                    block = band if (n - start) % every == 0 else body
                    if block == body and i and j and axis != 1:
                        up, side = (i, j) if axis == 0 else (j, i)
                        block = stairs(body, ("east" if side < 0 else "west") if axis == 2 else ("south" if side < 0 else "north"), top=up < 0)
                    d.set(*at, block)
    for x, y, z in points[1:-1]:
        d.box(x - 1, y - 1, z - 1, x + 1, y + 1, z + 1, body)


def face(side, plane):
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def facade(side, plane, a1, a2, top, rows, bay=5, skip=()):
    """Piers standing forward, long windows between them on each of `rows`, (sill, head), and a cornice."""
    put = face(side, plane)
    piers = list(range(a1, a2 - bay // 2, bay)) + [a2]
    for p in piers:
        for y in range(1, top + 1):
            put(p, y, 1, "foundation" if y < 3 else "accent")
        put(p, top + 1, 1, slab("trim"))
    for p, q in zip(piers, piers[1:]):
        for a in range(p + 1, q):
            put(a, top, 1, stairs("trim", opposite(side), top=True))
            for sill, head in rows:
                if (p, sill) in skip or q - p < 3:
                    continue
                for y in range(sill, head + 1):
                    put(a, y, 0, "glass_pane")
                put(a, sill - 1, 0, "trim")
                put(a, sill - 1, 1, slab("trim", top=True))
                put(a, head + 1, 0, "trim")


# ======================================================================== Grounds

d.box(0, 0, 0, 60, 0, 60, "grass")
d.box(0, 0, 0, 60, 0, 1, "paving")
d.box(0, 0, 0, 2, 0, 60, "paving")
d.box(3, 0, 51, 12, 0, 58, "grass")
d.box(0, 0, 59, 60, 0, 60, "paving")
d.box(26, 0, 58, 34, 0, 60, "paving_2")
d.box(48, 0, 42, 60, 0, 58, "cobbles")
d.box(56, 0, 0, 60, 0, 58, "cobbles")
d.box(47, 0, 2, 60, 0, 19, "cobbles")
d.box(3, 0, 2, 11, 0, 15, "cobbles")

# ======================================================================== The round wall and the dome

ring(0, 0, -1, OUT, "foundation")
ring(1, SPRING - 1, 18, OUT, lambda x, y, z: BLUE if y in (21, 22) else WHITE if y in (20, 23) else STEEL if y == 16 else SKIN)
ring(1, SPRING - 1, IN, 18, lambda x, y, z: "cyan_terracotta" if y <= 3 else BLUE if y == 4 else "stone" if y in (12, 20) else WHITE)
ring(SPRING, SPRING, IN - 0.6, OUT + 1, "stone")
ring(SPRING + 1, SPRING + 1, OUT, OUT + 1, slab("smooth_stone"))
ring(SPRING - 1, SPRING - 1, OUT, OUT + 1, slab("smooth_stone", top=True))
for x in range(61):                                                  # Ribs, where the cables in the wall are anchored
    for z in range(61):
        if OUT < far(x, z) <= OUT + 1.15 and (angle(x, z) - 11.8) % 30 < 6.4:
            d.box(x, 1, z, x, SPRING - 1, z, lambda x, y, z: BLUE if y in (21, 22) else WHITE if y in (20, 23) else "stone")
# The corners between the round wall and the western buildings are solid
d.box(13, 0, 40, 18, 12, 46, lambda x, y, z: None if far(x, z) <= OUT else "flat_roof" if y == 12 else "foundation" if y < 1 else "wall")
d.box(13, 0, 14, 18, 12, 21, lambda x, y, z: None if far(x, z) <= OUT else "flat_roof" if y == 12 else "foundation" if y < 1 else "wall")


def crown(r):
    """The height of the dome above its foot at this distance from the middle."""
    return RISE * math.sqrt(max(0, 1 - (r / (OUT + 0.3)) ** 2))


for x in range(61):
    for z in range(61):
        r = far(x, z)
        for up in range(1, RISE + 2):
            solid = [(r / (OUT + 0.3)) ** 2 + ((up - 1 + part) / RISE) ** 2 <= 1 < (r / (OUT - 1.2)) ** 2 + ((up - 1 + part) / (RISE - 1.4)) ** 2 for part in (0.25, 0.75)]
            if any(solid):
                rib = (angle(x, z) + 2) % 30 < 4 and r > 9
                d.set(x, SPRING + up, z, DOME if all(solid) else slab(DOME) if solid[0] else slab(DOME, top=True))

# ======================================================================== The ring of buildings

S, W, N, E = (13, 46, 47, 58), (4, 16, 13, 50), (12, 2, 46, 15), (45, 20, 55, 41)
LOW, FUEL, VALVES = 12, 16, 14           # Their roofs
for (x1, z1, x2, z2), top in ((S, LOW), (W, LOW), (N, FUEL), (E, VALVES)):
    d.box(x1, 0, z1, x2, 0, z2, outer_only("foundation"))
    for y in range(1, top + 1):
        block = "foundation" if y < 3 else "trim" if y == top or y == 6 and top == LOW else "wall"
        d.walls(x1, y, z1, x2, y, z2, outer_only(block))
    d.box(x1 + 1, top, z1 + 1, x2 - 1, top, z2 - 1, outer_only("flat_roof"))
    d.walls(x1, top + 1, z1, x2, top + 1, z2, outer_only("trim_wall"))
# Where south and west overlap
d.box(13, 1, 47, 13, LOW + 1, 49, "air")
d.box(13, 1, 47, 13, LOW, 49, lambda x, y, z: "flat_roof" if y == LOW else WHITE)
d.box(5, LOW + 1, 46, 12, LOW + 1, 46, "air")
d.clear(13, LOW + 1, 47, 13, LOW + 1, 49)

facade("south", 58, 13, 47, LOW, [(2, 4), (8, 10)], bay=5, skip=((28, 2), (23, 2), (33, 2)))
facade("east", 47, 50, 58, LOW, [(8, 10)], bay=4)
facade("west", 13, 51, 58, LOW, [(8, 10)], bay=7)
facade("west", 4, 16, 50, LOW, [(2, 4), (8, 10)], bay=6, skip=((40, 2),))
facade("north", 16, 4, 11, LOW, [(8, 10)], bay=7)
facade("south", 50, 4, 12, LOW, [(2, 4), (8, 10)], bay=8)
facade("north", 2, 12, 46, FUEL, [(10, 13)], bay=5)
facade("west", 12, 2, 15, FUEL, [(12, 13)], bay=13)
facade("east", 46, 2, 15, FUEL, [(4, 7), (10, 13)], bay=6)
facade("east", 55, 20, 41, VALVES, [(2, 4)], bay=5, skip=((25, 2), (30, 2)))
facade("south", 41, 46, 55, VALVES, [(2, 4), (9, 11)], bay=5)
facade("north", 20, 46, 55, VALVES, [(2, 4), (9, 11)], bay=5)

# ======================================================================== The hall

ring(0, 0, -1, IN, lambda x, y, z: SKIN if far(x, z) < 15 else STEEL)
ring(0, 0, 9, 11, WHITE)
POOL = 8.2
ring(-10, 0, POOL, POOL + 1.3, lambda x, y, z: BLUE if y == 0 else WHITE if y % 3 else "stone")
ring(-10, -10, -1, POOL, WHITE)
ring(-9, -9, -1, POOL, lambda x, y, z: PALE if (x + z) % 2 else WHITE)
ring(-8, -1, -1, POOL, "water")
ring(0, 0, -1, POOL, "air")
# The core: lights that never went out, under blue glass, in a grid of dark steel
ring(-10, -10, -1, 4.3, "sea_lantern")
ring(-9, -9, -1, 4.3, lambda x, y, z: DARK if (x - 30) % 3 == 2 and (z - 30) % 3 == 2 else "light_blue_stained_glass")
ring(-9, -8, 4.3, 5.5, DARK)
for k in range(12):
    x, z = spot(30 * k, 5)
    d.set(x, -7, z, "polished_deepslate_wall[waterlogged=true]")
for x, z in ((29, 29), (32, 29), (29, 32), (32, 32), (27, 31), (33, 31)):
    d.box(x, -8, z, x, -6, z, "iron_bars[waterlogged=true]")
# Racks at the bottom, one of them empty, and two ladders out of the water
for z in range(26, 36, 2):
    d.box(23, -8, z, 24, -7, z, lambda x, y, zz: DARK if (x + y) % 2 else "light_blue_stained_glass") if z != 32 else None
for x, z, side in ((30, 22, "south"), (30, 39, "north")):
    zz = z + (1 if side == "south" else -1)
    while far(x, zz) > POOL:
        zz += 1 if side == "south" else -1
    back = zz - (1 if side == "south" else -1)
    d.box(x, -9, back, x, 0, back, WHITE)
    for y in range(-8, 1):
        d.set(x, y, zz, f"ladder[facing={side}" + (",waterlogged=true]" if y < 0 else "]"))
d.loot(36, -8, 34, "treasure", "west")
# The railing, open at the ladders
ring(1, 1, POOL + 0.3, POOL + 1.3, BARS, lambda x, z: x != 30)
for k in range(8):
    x, z = spot(22.5 + 45 * k, POOL + 0.9)
    x, z = spot(22.5 + 45 * k, POOL + 2)
    d.set(x, 0, z, LAMP)

# ---- The refuelling bridge, on rails to the left and right of the pool
for x in (19, 41):
    d.box(x, 0, 23, x, 0, 38, DARK)
    d.box(x, 1, 23, x, 1, 38, "rail[shape=north_south]")
    for z in (22, 39):
        d.set(x, 1, z, STEEL)
    d.box(x, 1, 28, x, 2, 33, BLUE)
    for z in (28, 33):
        d.set(x, 1, z, DARK)
d.box(19, 3, 29, 41, 3, 32, lambda x, y, z: STEEL if z in (29, 32) else "light_blue_stained_glass" if 27 <= x <= 33 and x % 2 else GRATE)
d.box(19, 2, 29, 41, 2, 29, lambda x, y, z: WHITE if (x // 3) % 2 else BLUE)
d.box(19, 2, 32, 41, 2, 32, lambda x, y, z: WHITE if (x // 3) % 2 else BLUE)
for z in (29, 32):
    d.box(19, 4, z, 41, 4, z, BARS)
for i in range(3):                                                   # Steps at the west end
    for z in (30, 31):
        d.set(16 + i, 1 + i, z, stairs(STEEL, "east"))
        if i:
            d.box(16 + i, 1, z, 16 + i, i, z, STEEL)
d.box(19, 3, 30, 19, 3, 31, STEEL)
for z in (29, 32):
    for i in range(3):
        d.set(16 + i, 1 + i, z, STEEL)
        d.set(16 + i, 2 + i, z, BARS)
# Its hoist: a frame on the north side, and the long tube that reaches down into the core
d.box(28, 3, 27, 32, 3, 28, STEEL)
d.set(30, 3, 28, "air")
for x in (28, 32):
    d.box(x, 4, 28, x, 7, 28, BLUE)
d.box(28, 8, 28, 32, 8, 28, BLUE)
d.box(29, 7, 28, 31, 7, 28, DARK)
d.box(30, -3, 28, 30, 6, 28, "polished_deepslate_wall")
d.box(30, -6, 28, 30, -1, 28, "polished_deepslate_wall[waterlogged=true]")
for y in range(-3, 0):
    d.set(30, y, 28, "polished_deepslate_wall[waterlogged=true]")
d.set(30, 2, 29, STEEL)
d.box(28, 4, 27, 32, 4, 27, BARS)
d.set(29, 9, 28, LAMP)
d.set(31, 9, 28, LAMP)
# The desk with the switch, and the chair of whoever drove it
d.box(28, 4, 32, 32, 4, 32, DARK)
d.box(28, 5, 32, 32, 5, 32, lambda x, y, z: LAMP if x in (28, 32) else None)
d.set(29, 5, 32, "stone_button[face=floor,facing=north]")
d.set(31, 5, 32, "stone_button[face=floor,facing=north]")
d.set(30, 4, 32, BLUE)
d.set(30, 5, 32, "lever[face=floor,facing=north]")
d.mark(30, 5, 32, "switch", "north", 1)
d.set(34, 4, 32, "flower_pot")
d.set(34, 3, 32, STEEL)

# ---- Two steam generators, and the pipes that leave them
for gz, pz in ((22, 28), (39, 33)):
    d.cylinder(41, 1, gz, 2.3, 2, DARK)
    d.cylinder(41, 3, gz, 2.9, 12, lambda x, y, z: BLUE if y == 11 else PALE if y in (5, 9) else LAGGING)
    d.cylinder(41, 13, gz, 2.3, 13, LAGGING)
    pipe([(41, 14, gz), (41, 18, gz), (41, 18, pz), (45, 18, pz), (45, 8, pz), (60, 8, pz)], start=3)
    d.mark(60, 8, pz, "pipe", "east", (28, 33).index(pz))
    # A pipe as thick, under the floor, back into the pool
    for x in range(36, 40):
        d.set(x, 1, gz + (1 if gz < 30 else -1), "waxed_cut_copper")
# A platform between them, where the catwalk comes in between the two pipes
d.box(41, 7, 25, 43, 7, 36, GRATE)
d.box(44, 7, 30, 48, 7, 31, GRATE)
d.box(40, 7, 25, 40, 7, 36, STEEL)
d.box(40, 8, 25, 40, 8, 36, BARS)
for z in (26, 35):
    d.box(40, 1, z, 40, 6, z, STEEL)
    d.set(40, 9, z, LAMP)
    d.set(40, 8, z, STEEL)
d.flight(37, 4, 30, "east", 4, width=2, material=STEEL, under=None)
d.clear(40, 8, 30, 40, 11, 31)
for z in (29, 32):
    for i in range(4):
        d.set(37 + i, 4 + i, z, STEEL)
        d.set(37 + i, 5 + i, z, BARS)
d.box(46, 8, 30, 49, 10, 31, "air")
d.box(46, 7, 30, 49, 7, 31, STEEL)

# ---- The lid of the vessel on its stand, with the crane's hook above it
LID = (30, 17)
d.cylinder(*(LID[0], 1, LID[1]), 2.3, 1, DARK)
d.cylinder(LID[0], 2, LID[1], 3.2, 2, STEEL)
d.cylinder(LID[0], 3, LID[1], 2.9, 3, LAGGING)
d.cylinder(LID[0], 4, LID[1], 2.3, 4, LAGGING)
d.cylinder(LID[0], 5, LID[1], 1.1, 5, DARK)
for a in range(0, 360, 45):
    x, z = round(LID[0] + 2.9 * math.cos(math.radians(a))), round(LID[1] + 2.9 * math.sin(math.radians(a)))
    d.set(x, 3, z, "polished_deepslate_wall")
d.box(30, 6, 17, 30, 7, 17, DARK)

# ---- Stairs along the wall, half a block at a time, up to the catwalk of the crane
FIRST, PACE, WALK = 121, 4.3, CRANE - 3
last = FIRST + PACE * (2 * WALK + 1)
for x in range(61):
    for z in range(61):
        r, a = far(x, z), angle(x, z)
        if 13.9 < r <= IN and FIRST <= a < last:
            h = min(2 * WALK + 2, 1 + int((a - FIRST) / PACE) + 1)   # How high one stands, in halves, with the floor as 2
            y = (h - 1) // 2 if h > 2 else 1
            h = max(3, h)
            y = h // 2 if h % 2 else h // 2 - 1
            d.set(x, y, z, slab("smooth_stone") if h % 2 else slab("smooth_stone", top=True) if r > 14.9 else STEEL)
            if r <= 14.9:
                d.set(x, y, z, STEEL)
                d.set(x, y + 1, z, BARS)
ring(WALK, WALK, 14.9, IN, GRATE, lambda x, z: not last - 62 < angle(x, z) < last - 4)
ring(WALK, WALK, 13.9, 14.9, STEEL, lambda x, z: not last - 62 < angle(x, z) < last - 4)
ring(WALK + 1, WALK + 1, 13.9, 14.9, BARS, lambda x, z: not last - 62 < angle(x, z) < last - 1)
for k in range(12):                                                  # Brackets and lamps
    a = 15 + 30 * k
    if not last - 66 < a < last:
        for r, y in ((16.5, WALK - 1), (15.5, WALK - 1), (16.5, WALK - 2)):
            x, z = spot(a, r)
            d.set(x, y, z, "stone") if d.get(x, y, z) is None else None
    x, z = spot(a, 17.5)
    for y in (6, 15):
        d.set(x, y, z, LAMP)

# ---- The round crane
ring(CRANE, CRANE, 15.9, IN, "stone")
ring(CRANE - 1, CRANE - 1, 16.5, IN, "stone")
ring(CRANE + 1, CRANE + 1, 15.9, 16.6, DARK)
for z1, z2 in ((14, 17), (44, 47)):                                  # Carriages
    for x in range(24, 37):
        for z in range(z1, z2 + 1):
            if 14.6 < far(x, z) <= IN:
                d.set(x, CRANE + 2, z, BLUE if (x // 2) % 2 else WHITE)
for x in (26, 27, 33, 34):
    for z in range(14, 48):
        if far(x, z) <= 16.6:
            d.box(x, CRANE + 1, z, x, CRANE + 2, z, BLUE if (z // 4) % 2 else WHITE)
            if x in (26, 34) and far(x, z) < 15.8:
                d.set(x, CRANE + 3, z, BARS)
            elif x in (27, 33) and far(x, z) < 14.6 and z not in (35, 36) and not 15 < z < 20:
                d.set(x, CRANE + 3, z, None)
    d.set(x, CRANE, 25, LAMP)
    d.set(x, CRANE, 36, LAMP)
d.box(26, CRANE + 3, 16, 34, CRANE + 3, 18, GRATE)                   # The trolley, across both
d.box(26, CRANE + 4, 16, 34, CRANE + 4, 18, None)
d.box(28, CRANE + 3, 16, 32, CRANE + 3, 18, STEEL)
d.box(29, CRANE + 4, 16, 31, CRANE + 5, 16, BLUE)
d.box(28, CRANE + 4, 18, 32, CRANE + 4, 18, BARS)
for x in (29, 31):
    d.box(x, 11, 17, x, CRANE + 2, 17, "iron_chain[axis=y]")
d.box(29, 9, 17, 31, 10, 17, BLUE)
d.set(30, 8, 17, "iron_chain[axis=y]")
# From the catwalk up to the crane
for y in range(WALK + 1, CRANE + 3):
    d.set(28, y, 46, "ladder[facing=east]")
    d.set(27, y, 46, STEEL)
d.clear(28, CRANE, 46, 28, CRANE + 4, 46)
for y in range(WALK + 1, CRANE + 3):
    d.set(28, y, 46, "ladder[facing=east]")
d.clear(27, CRANE + 3, 44, 27, CRANE + 4, 46)
d.set(27, CRANE + 2, 46, BLUE)
d.set(26, CRANE + 2, 46, BLUE)

# ======================================================================== The airlock

d.box(28, 0, 46, 32, 0, 52, DARK)
d.box(28, 1, 46, 32, 4, 50, lambda x, y, z: BLUE if z in (46, 50) else STEEL)
d.box(29, 1, 46, 31, 3, 50, "air")
d.box(29, 0, 46, 31, 0, 51, lambda x, y, z: "yellow_concrete" if z in (46, 50) else GRATE if x == 30 else STEEL)
d.box(29, -1, 46, 31, -1, 51, STEEL)
d.set(30, 4, 49, LAMP)
d.set(28, 2, 48, DARK)
d.set(29, 2, 48, "lever[face=wall,facing=east]")


def thick_door(x1, z, side):
    """Three by three and a block thick, swung right back against the wall. `side` is where its wheel looks."""
    d.box(x1, 1, z, x1 + 2, 3, z, lambda x, y, zz: DARK if x != x1 + 1 and y != 2 else LAGGING)
    d.set(x1 + 1, 2, z, BLUE)
    dz = SIDES[side][1]
    d.set(x1 + 1, 2, z + dz, f"iron_trapdoor[facing={side},half=bottom,open=true]")
    for x in (x1, x1 + 2):                                            # Bolts
        d.set(x, 2, z + dz, f"stone_button[face=wall,facing={side}]")


thick_door(33, 51, "south")
thick_door(25, 45, "north")

# ======================================================================== South, ground floor: the way in

TILE = lambda x, y, z: BLUE if x % 3 == 0 and z % 3 == 0 else WHITE if (x + z) % 2 else "smooth_quartz"
inside_s = lambda block: lambda x, y, z: (block(x, y, z) if callable(block) else block) if far(x, z) > OUT and d.get(x, y, z) in (None, "foundation") else None
d.box(14, 0, 47, 46, 0, 57, outer_only(SKIN))
d.box(25, 0, 50, 27, 0, 53, PALE)
d.box(33, 0, 50, 35, 0, 53, PALE)
d.box(28, 0, 52, 32, 0, 53, PALE)
d.box(14, 6, 47, 46, 6, 57, inside_s("floor"))
for x in (24, 36):
    d.box(x, 1, 47, x, 5, 57, inside_s(WHITE))
d.box(37, 1, 55, 46, 5, 55, WHITE)
# The screen with the turnstiles
d.box(25, 1, 54, 35, 3, 54, "glass_pane")
d.box(25, 4, 54, 35, 5, 54, WHITE)
for x in (27, 28, 29, 31, 32, 33):
    d.set(x, 1, 54, STEEL if x in (28, 32) else "air")
    d.box(x, 2, 54, x, 3, 54, "air")
for x in (28, 32):
    d.set(x, 2, 54, LAMP)
d.box(29, 1, 54, 31, 3, 54, "air")
d.set(29, 1, 54, "iron_trapdoor[facing=west,half=bottom,open=true]")
d.set(31, 1, 54, "iron_trapdoor[facing=east,half=bottom,open=true]")
d.set(33, 1, 54, None)
d.clear(33, 1, 54, 33, 3, 54)
d.box(33, 1, 54, 33, 3, 54, lambda x, y, z: DARK if y != 2 else LAGGING)
# The front doors, under a canopy
d.box(28, 1, 58, 32, 4, 58, "trim")
d.box(29, 1, 58, 31, 3, 58, "air")
d.door(29, 1, 58, "north", hinge="left")
d.door(31, 1, 58, "north", hinge="right")
d.door(30, 1, 58, "north", hinge="left", open=True)
d.box(29, 3, 58, 31, 3, 58, "glass_pane")
d.box(26, 5, 59, 34, 5, 60, slab("trim", top=True))
d.box(26, 5, 59, 26, 5, 60, "trim")
d.box(34, 5, 59, 34, 5, 60, "trim")
for x in (26, 34):
    d.box(x, 1, 60, x, 4, 60, "trim_wall")
d.set(30, 5, 59, LAMP)
d.box(25, 2, 58, 27, 4, 58, "glass_pane")
d.box(33, 2, 58, 35, 4, 58, "glass_pane")
# Front desk and waiting chairs
d.box(25, 1, 56, 26, 1, 56, slab("polished_andesite", top=True))
d.set(26, 1, 57, slab("polished_andesite", top=True))
d.set(25, 2, 56, "flower_pot")
d.set(25, 1, 57, "light_blue_wool")
for z in (56, 57):
    d.set(35, 1, z, None)
d.set(34, 1, 57, "potted_fern")
d.set(30, 5, 56, LAMP)
d.set(30, 5, 52, LAMP)

# ---- Changing room. Shoes off on this side of the bench, boots on over there
d.box(14, 0, 47, 23, 0, 57, outer_only(lambda x, y, z: SKIN if z > 53 else BLUE if z == 53 else WHITE))
d.box(24, 1, 55, 24, 2, 56, "air")
d.box(24, 1, 51, 24, 2, 52, "air")
d.box(15, 1, 53, 23, 1, 53, slab("wood"))
d.clear(18, 1, 53, 18, 1, 53)
for x in (15, 16, 17, 20, 21):
    d.box(x, 1, 55, x, 2, 55, lambda xx, y, z: "barrel[facing=south]" if xx % 2 else BLUE)
d.set(16, 2, 55, "barrel[facing=south,open=true]")
for x in range(15, 24, 1):                                           # Overalls on their hooks, boots below
    if x in (18,):
        continue
    d.set(x, 3, 54, slab("smooth_stone", top=True))
d.box(14, 3, 54, 23, 3, 54, STEEL)
d.box(14, 4, 54, 23, 5, 54, WHITE)
for x in range(15, 24):
    if x != 18:
        d.set(x, 3, 53, "white_wall_banner[facing=north]" if x != 21 else None)
d.box(14, 1, 47, 22, 5, 47, inside_s(WHITE))
d.box(14, 1, 48, 14, 5, 57, lambda x, y, z: BLUE if y == 4 else WHITE)
d.box(15, 1, 48, 20, 1, 48, outer_only(slab("polished_andesite", top=True)))
d.box(15, 4, 48, 20, 4, 48, outer_only(STEEL))
for x in range(16, 20):
    d.set(x, 2, 48, f"black_candle[candles=2,lit=false]")
    d.set(x, 3, 48, "white_wall_banner[facing=south]")
for z in range(48, 53):
    d.set(15, 1, z, slab("polished_andesite", top=True))
    if z > 48:
        d.set(15, 2, z, "yellow_candle[candles=2,lit=false]" if z != 50 else None)   # One pair never came back
        d.set(15, 3, z, "white_wall_banner[facing=east]" if z != 50 else None)
d.set(23, 1, 49, "barrel[facing=up]")                                # Used gloves go in here
for x in (17, 21):
    d.set(x, 5, 51, LAMP)
    d.set(x, 5, 56, LAMP)
d.loot(23, 1, 57, "home", "west")

# ---- Showers, for the way back
d.box(37, 0, 47, 46, 0, 54, outer_only(TILE))
d.box(37, 1, 47, 46, 5, 47, inside_s(lambda x, y, z: "white_terracotta" if y != 3 else BLUE))
d.box(36, 1, 52, 36, 2, 53, "air")
for x in range(37, 47):
    for y in (1, 2, 3):
        if d.get(x, y, 55) == WHITE:
            d.set(x, y, 55, BLUE if y == 3 else "white_terracotta")
for i, x in enumerate((38, 40, 42, 44)):
    if x < 44:
        d.box(x + 1, 1, 53, x + 1, 3, 54, "white_stained_glass" if i % 2 else "quartz_block")
    d.set(x, 0, 54, GRATE)
    d.set(x, -1, 54, "stone")
    d.set(x, 3, 54, "tripwire_hook[facing=north]")
d.set(37, 1, 54, "white_terracotta")
d.set(37, 2, 54, "white_terracotta")
d.box(46, 1, 47, 46, 5, 54, lambda x, y, z: BLUE if y == 3 else "white_terracotta")
for z in (49, 50, 51):
    d.set(45, 1, z, "cauldron")
    d.set(45, 2, z, "tripwire_hook[facing=west]")
d.set(45, 1, 48, "barrel[facing=up]")
d.set(44, 1, 48, "smoker[facing=south,lit=false]")
d.set(43, 1, 48, "smoker[facing=south,lit=false]")
d.box(40, 1, 50, 41, 1, 50, slab("wood"))
d.set(42, 5, 51, LAMP)
d.loot(45, 2, 48, "medical", "south")

# ---- Stairs to the upper floor
d.box(36, 1, 56, 36, 4, 57, "air")
d.flight(37, 1, 56, "east", 6, width=2, material=STEEL, under=STEEL)
for x in range(37, 43):
    d.set(x, 7, 55, BARS)
d.door(44, 1, 55, "south")                                           # The broom cupboard below them
d.set(46, 1, 57, "barrel[facing=up]")
d.set(46, 1, 56, "cauldron")

# ======================================================================== South, upper floor

d.box(14, 7, 47, 46, 11, 47, inside_s(WHITE))
d.box(13, 7, 47, 13, 11, 47, None)
for x in (19, 36):
    d.box(x, 7, 47, x, 11, 57, lambda xx, y, z: WHITE if far(xx, z) > OUT and d.get(xx, y, z) is None else None)
d.box(20, 6, 47, 35, 6, 57, lambda x, y, z: GREY if far(x, z) > OUT and d.get(x, y, z) == "floor" else None)
d.box(36, 7, 53, 36, 8, 54, "air")
d.box(19, 7, 53, 19, 8, 54, "air")
d.box(44, 7, 55, 46, 7, 55, None)
# The board: the whole station as a drawing in lamps and lines, bent around the foot of the dome
for x in range(20, 36):
    z = 50
    while far(x, z) <= OUT:
        z += 1
    for zz in range(47, 51):
        if far(x, zz) > OUT:
            d.box(x, 7, zz, x, 11, zz, "cyan_terracotta")
    d.box(x, 7, 50, x, 11, 50, "cyan_terracotta")
    d.set(x, 7, 50, DARK)
    for y in (8, 9, 10):
        if (x * 3 + y * 5) % 7 == 0:
            d.set(x, y, 50, LAMP)
d.box(22, 9, 50, 33, 9, 50, lambda x, y, z: WHITE if x % 4 else LAMP)
d.box(27, 8, 50, 28, 10, 50, BLUE)
# Desks in two rows, a chair to each, and the kettle
for x in list(range(22, 27)) + list(range(29, 34)):
    d.set(x, 7, 52, stairs(STEEL, "south"))
    d.set(x, 7, 53, None)
for x in (23, 25, 30, 32):
    d.set(x, 7, 53, "light_blue_wool" if x != 30 else None)
d.set(28, 7, 54, "spruce_stairs[facing=south,half=bottom]")          # One chair stands the wrong way round
d.box(25, 7, 55, 30, 7, 55, slab("polished_andesite", top=True))
d.set(26, 8, 55, "stone_button[face=floor,facing=north]")
d.set(27, 8, 55, "flower_pot")
d.set(29, 8, 55, "flower_pot")
d.set(30, 8, 55, "lever[face=floor,facing=north]")
d.set(27, 7, 56, "light_blue_wool")
d.set(29, 7, 56, "light_blue_wool")
d.loot(20, 7, 56, "office", "east")
d.box(20, 7, 51, 20, 8, 51, "bookshelf")
d.set(35, 7, 57, "potted_fern")
for x in (23, 28, 33):
    d.set(x, 11, 53, LAMP)
    d.set(x, 11, 56, LAMP)
# Mess: a table, a stove, and the dartboard
d.box(37, 6, 47, 46, 6, 54, lambda x, y, z: WHITE if d.get(x, y, z) == "floor" and (x + z) % 2 else None)
for x in (38, 41):
    d.box(x, 7, 51, x + 1, 7, 51, slab("wood", top=True))
    for xx in (x, x + 1):
        d.set(xx, 7, 50, stairs("wood", "north"))
        d.set(xx, 7, 52, stairs("wood", "south"))
d.set(39, 8, 51, "flower_pot")
d.set(42, 8, 51, "cake[bites=3]")
d.box(46, 7, 47, 46, 11, 54, lambda x, y, z: BLUE if y == 9 else WHITE)
d.set(45, 7, 48, "smoker[facing=west,lit=false]")
d.set(45, 7, 49, "crafting_table")
d.loot(45, 7, 50, "kitchen", "west")
d.set(45, 7, 51, "cauldron")
d.set(37, 9, 52, "target")
d.set(41, 11, 51, LAMP)
# The corner office, and the way to the west building
d.box(14, 6, 47, 18, 6, 57, lambda x, y, z: "light_blue_wool" if d.get(x, y, z) == "floor" and 15 <= x <= 17 and 52 <= z <= 56 else None)
d.box(15, 7, 54, 17, 7, 54, slab("wood", top=True))
d.set(16, 7, 55, stairs("wood", "south"))
d.set(15, 8, 54, "flower_pot")
d.box(14, 7, 57, 14, 9, 57, "bookshelf")
d.loot(18, 7, 57, "books", "north")
d.set(16, 11, 54, LAMP)
d.box(13, 7, 48, 13, 8, 48, "air")

# ======================================================================== West: diesel engines, workshop, stairs

d.box(5, 0, 17, 12, 0, 49, lambda x, y, z: (SKIN if (x + z) % 4 else STEEL) if far(x, z) > OUT else None)
d.box(5, 6, 17, 12, 6, 49, outer_only("floor"))
d.box(5, 1, 28, 12, 5, 28, outer_only(WHITE))
d.box(9, 1, 28, 9, 2, 28, "air")
d.box(4, 1, 42, 4, 3, 43, "air")
d.door(4, 1, 42, "east", hinge="left")
d.door(4, 1, 43, "east", hinge="right")
d.box(4, 3, 42, 4, 3, 43, "glass_pane")
d.box(4, 4, 41, 4, 4, 44, "trim")
d.box(1, 0, 41, 3, 0, 44, "paving_2")
for z in (31, 37):                                                   # Two engines that would start by themselves
    d.box(6, 1, z, 8, 1, z + 4, DARK)
    d.box(6, 2, z, 8, 3, z + 3, lambda x, y, zz: BLUE if x == 7 or y == 2 else WHITE)
    d.box(6, 4, z, 6, 5, z, STEEL)
    d.set(7, 2, z + 4, "blast_furnace[facing=south,lit=false]")
    for zz in range(z, z + 4):
        d.set(8, 3, zz, slab("polished_andesite"))
    d.set(7, 4, z + 1, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.cylinder(9, 1, 47, 1.6, 4, lambda x, y, z: WHITE if y == 3 else BLUE)
d.set(7, 5, 40, LAMP)
d.set(8, 5, 46, LAMP)
d.set(7, 5, 30, LAMP)
d.loot(5, 1, 46, "warehouse", "east")
# Workshop below, drawing office above; the stairs go on to the roof
d.box(5, 1, 17, 5, 1, 19, "crafting_table")
d.set(5, 1, 19, "smithing_table")
d.set(9, 1, 17, "grindstone[face=floor,facing=south]")
d.set(10, 1, 17, "anvil[facing=east]")
d.loot(11, 1, 17, "tools", "south")
d.set(11, 1, 20, "barrel[facing=west]")
d.set(11, 2, 20, "barrel[facing=west]")
d.set(8, 5, 18, LAMP)
d.flight(6, 1, 20, "south", 6, width=2, material=STEEL, under=STEEL)
d.flight(6, 7, 20, "south", 6, width=2, material=STEEL, under=STEEL)
d.box(7, 7, 20, 7, 7, 24, BARS)
d.box(5, 7, 30, 12, 11, 30, outer_only(WHITE))
d.box(9, 7, 30, 9, 8, 30, "air")
for z in (33, 37, 41):                                               # Drawing tables by the windows
    d.box(6, 7, z, 6, 7, z + 1, stairs("wood", "west", top=True))
    d.set(7, 7, z, "light_blue_wool")
    d.set(6, 8, z + 1, "light_gray_carpet")
d.box(5, 7, 46, 5, 9, 49, "bookshelf")
d.loot(6, 7, 49, "office", "north")
d.bed(9, 7, 47, "south", "white")                                    # For the night shift
d.set(10, 7, 48, "barrel[facing=up]")
for z in (19, 34, 42, 47):
    d.set(8, 11, z, LAMP)
# Stair house on the roof
d.walls(4, LOW + 1, 18, 8, LOW + 4, 27, "wall")
d.box(4, LOW + 5, 18, 8, LOW + 5, 27, slab("roof"))
d.walls(4, LOW + 4, 18, 8, LOW + 4, 27, "trim")
d.box(7, LOW + 1, 19, 7, LOW + 1, 24, BARS)
d.box(5, LOW, 26, 7, LOW, 26, "floor")
d.door(8, LOW + 1, 26, "west")
d.set(8, LOW + 4, 24, LAMP)

# ======================================================================== North: fuel store and loading bay

d.box(13, 0, 3, 45, 0, 14, outer_only(SKIN))
d.box(13, 1, 3, 45, 7, 3, lambda x, y, z: BLUE if y == 4 else WHITE)
d.box(22, 1, 11, 24, 3, 17, lambda x, y, z: "air" if far(x, z) > IN - 0.5 else None)
d.box(22, 0, 12, 24, 0, 16, STEEL)
d.box(21, 1, 11, 25, 4, 14, lambda x, y, z: BLUE if OUT < far(x, z) < OUT + 1.1 and not (22 <= x <= 24 and y < 4) else None)
# The grid of square lids, each with its handle. One stands open
for i in range(6):
    for j in range(2):
        x, z = 26 + 3 * i, 4 + 3 * j
        if far(x + 1, z + 1) < OUT + 1:
            continue
        open_ = (i, j) == (3, 1)
        d.box(x - 1, 0, z - 1, x + 2, 0, z + 2, DARK)
for i in range(6):
    for j in range(2):
        x, z = 26 + 3 * i, 4 + 3 * j
        if (i, j) == (3, 1):
            d.box(x, -6, z, x + 1, -6, z + 1, DARK)
            d.box(x - 1, -5, z - 1, x + 2, -1, z + 2, WHITE)
            d.box(x, -5, z, x + 1, -2, z + 1, "water")
            d.box(x, -1, z, x + 1, 0, z + 1, "air")
            d.box(x, -5, z, x, -4, z, "light_blue_stained_glass")
            d.set(x + 1, -1, z, "ladder[facing=west]")
            d.set(x + 1, 0, z, "ladder[facing=west]")
            for y in (-2, -3):
                d.set(x + 1, y, z, "ladder[facing=west,waterlogged=true]")
            d.box(x, 1, z + 3, x + 1, 1, z + 4, BLUE)                # Its lid, beside it
            d.set(x, 2, z + 3, "iron_trapdoor[facing=north,half=bottom,open=false]")
        else:
            d.box(x, 0, z, x + 1, 0, z + 1, BLUE if (i + j) % 3 == 0 else WHITE)
            d.set(x, 1, z, "stone_button[face=floor,facing=north]")
# A small crane over it, on rails along the walls
for x in (35, 38):
    d.box(x, 9, 3, x, 9, 10, BLUE)
d.box(13, 8, 3, 45, 8, 3, STEEL)
d.box(25, 8, 10, 45, 8, 10, outer_only(STEEL))
d.box(35, 9, 6, 38, 9, 7, WHITE)
d.box(36, 3, 7, 36, 8, 7, "iron_chain[axis=y]")
d.set(36, 2, 7, DARK)
for x in range(16, 46, 6):
    d.set(x, 15, 7, LAMP)
    d.set(x, 15, 11, LAMP)
d.box(25, 15, 3, 45, 15, 10, lambda x, y, z: STEEL if x % 6 == 1 and d.get(x, y, z) is None else None)
# The loading bay, with one white cask, and the gate for it
d.box(12, 1, 5, 12, 6, 10, "air")
d.box(12, 7, 4, 12, 7, 11, "trim")
for z in (4, 11):
    d.box(12, 1, z, 12, 6, z, BLUE)
d.box(12, 5, 5, 12, 6, 10, stairs(STEEL, "east", top=True))          # Rolled up as far as it goes
d.box(13, 0, 5, 20, 0, 5, DARK)
d.box(13, 0, 10, 20, 0, 10, DARK)
d.cylinder(17, 1, 7, 1.9, 1, DARK)
d.cylinder(17, 2, 7, 2.3, 6, lambda x, y, z: BLUE if y == 5 else LAGGING)
d.cylinder(17, 7, 7, 1.5, 7, STEEL)
d.loot(14, 1, 13, "warehouse", "north")
d.box(13, 1, 12, 13, 2, 12, "barrel[facing=east]")
d.box(44, 1, 12, 45, 1, 12, "barrel[facing=up]")
d.loot(45, 1, 11, "tools", "west")
d.door(46, 1, 9, "west")
d.box(0, 0, 4, 11, 0, 11, "cobbles")

# ======================================================================== East: the valve house

d.box(46, 0, 21, 54, 0, 40, outer_only(lambda x, y, z: SKIN if (x + z) % 2 else STEEL))
d.box(49, 7, 30, 55, 7, 31, GRATE)
d.box(50, 7, 30, 50, 7, 31, STEEL)
for z in (28, 33):
    pipe([(47, 8, z), (60, 8, z)], start=3)
    for x in (51,):                                                  # Valves as large as a cart, with their wheels
        d.box(x - 1, 6, z - 2 if z < 30 else z - 1, x + 1, 10, z + 1 if z < 30 else z + 2, BLUE)
        d.box(x, 11, z, x, 12, z, "polished_deepslate_wall")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.set(x + dx, 12, z + dz, "iron_trapdoor[facing=north,half=top,open=false]")
        d.box(x, 1, z, x, 5, z, STEEL)
    for x in (53,):                                                  # Blow-off pipes, and their silencers on the roof
        d.box(x, 10, z, x, VALVES, z, STEEL)
        d.cylinder(x, VALVES + 1, z, 1.5, VALVES + 1, DARK)
        d.cylinder(x, VALVES + 2, z, 1.5, VALVES + 5, PALE)
        d.cylinder(x, VALVES + 6, z, 1.1, VALVES + 6, DARK)
    d.box(58, 1, z, 58, 6, z, STEEL)
d.cylinder(50, VALVES + 1, 38, 1.5, VALVES + 2, PALE)
for z, x in ((23, 49), (37, 49)):                                    # Feed pumps
    d.box(x, 1, z, x + 4, 1, z + 1, DARK)
    d.box(x, 2, z, x + 1, 2, z + 1, BLUE)
    d.box(x + 2, 2, z, x + 2, 2, z + 1, STEEL)
    d.box(x + 3, 2, z, x + 4, 2, z + 1, "blast_furnace[facing=east,lit=false]")
d.door(55, 1, 39, "west")
d.set(56, 4, 39, slab("trim", top=True))
# Up to the catwalk from below
d.box(49, 7, 32, 50, 7, 35, None)
for y in range(1, 8):
    d.set(54, y, 30, "ladder[facing=south]")
    d.set(54, y, 29, STEEL)
d.set(54, 7, 31, GRATE)
for z in (24, 37):
    d.set(50, VALVES - 1, z, LAMP)
    d.set(53, VALVES - 1, z + 1, LAMP)
d.loot(54, 1, 21, "warehouse", "west")
# The catwalk outside: a stair, a platform over the pipes, and three steps down between them
d.flight(58, 1, 45, "north", 10, width=2, material=STEEL, under=None)
for i in range(10):
    for x in (57, 60):
        d.set(x, 1 + i, 45 - i, STEEL)
        d.set(x, 2 + i, 45 - i, BARS)
    if i in (4, 8):
        for x in (57, 60):
            d.box(x, 1, 45 - i, x, i, 45 - i, STEEL)
d.box(57, 10, 27, 60, 10, 35, GRATE)
for z in (27, 35):
    d.set(57, 10, z, STEEL)
    d.set(60, 10, z, STEEL)
d.box(60, 11, 27, 60, 11, 35, BARS)
d.box(57, 11, 27, 60, 11, 27, BARS)
d.box(57, 11, 27, 57, 11, 29, BARS)
d.box(57, 11, 32, 57, 11, 35, BARS)
d.set(60, 11, 35, STEEL)
d.set(60, 12, 35, LAMP)
d.box(55, 8, 30, 55, 12, 31, "air")
d.box(55, 13, 29, 55, 13, 32, "trim")
d.flight(54, 8, 30, "east", 3, width=2, material=STEEL, under=STEEL)
d.box(56, 10, 30, 56, 10, 31, stairs(STEEL, "east"))
d.box(56, 8, 30, 56, 9, 31, STEEL)
d.box(54, 7, 31, 54, 7, 31, STEEL)
d.clear(53, 7, 30, 53, 7, 30)
for y in range(1, 8):                                                # The ladder comes up before the steps begin
    d.blocks.pop((54, y, 30), None)
    d.blocks.pop((54, y, 29), None)
    d.set(53, y, 30, "ladder[facing=west]")
    d.set(54, y, 30, STEEL)
d.set(54, 7, 31, STEEL)

# ======================================================================== Roofs, stack, tanks

# Over the dome: a ladder from the western roof, then steps, between two rails
def top_at(x):
    return SPRING + int(crown(far(x, 30.5)))


lane = (30, 31)
for z in lane:
    for y in range(LOW + 1, SPRING + 1):
        d.set(11, y, z, "stone")
        d.set(10, y, z, "ladder[facing=west]")
    d.set(10, SPRING + 1, z, None)
    d.clear(10, SPRING, z, 10, SPRING + 3, z)
    d.set(10, SPRING, z, "ladder[facing=west]")
    d.set(11, SPRING + 1, z, None)
    d.clear(11, SPRING + 1, z, 11, SPRING + 3, z)
previous = SPRING
for x in range(12, 28):
    here = max(previous, top_at(x) + 1)
    for z in lane:
        for y in range(here - 2, here + 1):
            if y > SPRING:
                d.set(x, y, z, DOME)
        d.clear(x, here + 1, z, x, here + 4, z)
        if here - previous == 1:
            d.set(x, here, z, stairs(DOME, "east"))
        elif here > previous:
            for y in range(previous + 1, here + 1):
                d.set(x, y, z, DOME)
                d.set(x - 1, y, z, "ladder[facing=west]")
    for z in (29, 32):
        for y in range(previous - 1, here + 1):
            if y > SPRING:
                d.set(x, y, z, DOME)
        d.set(x, here + 1, z, BARS)
    previous = here
CAP = SPRING + RISE
d.cylinder(30, CAP, 30.5, 4.5, CAP, STEEL)
ring(CAP + 1, CAP + 1, 3.5, 4.5, BARS, lambda x, z: not (x < 30 and z in lane))
d.clear(25, CAP + 1, 30, 27, CAP + 3, 31)
ring(CAP + 1, CAP + 3, -1, 1.6, lambda x, y, z: WHITE if y != CAP + 2 else BLUE)
ring(CAP + 4, CAP + 4, -1, 2.3, slab("smooth_stone"))
for z in lane:
    d.set(30, CAP + 4, z, STEEL)
    d.set(30, CAP + 5, z, LAMP)
d.loot(32, CAP + 1, 31, "treasure", "east")

# The stack beside the fuel store
for y in range(1, 49):
    r = 2.3 if y < 8 else 1.5
    d.cylinder(7, y, 6, r, y, BLUE if y in (42, 43) else WHITE if y in (40, 41, 44, 45) else PALE if y % 8 == 0 else SKIN, inner=0.9)
d.cylinder(7, 8, 6, 2.3, 8, slab("smooth_stone"), inner=1.5)
for y in (24, 46):
    d.cylinder(7, y, 6, 2.5, y, GRATE, inner=1.5)
for y in range(1, 48):
    d.set(7, y, 8, "ladder[facing=south]") if y > 8 else None
for y in range(1, 9):
    d.set(7, y, 9, "ladder[facing=south]")
    d.set(7, y, 8, SKIN)
# Two tanks in the north-east
for z in (6, 14):
    d.cylinder(53, 0, z, 4.3, 0, "foundation")
    d.cylinder(53, 1, z, 3.5, 9, lambda x, y, zz: BLUE if y == 7 else PALE if y == 1 else WHITE, hollow=True)
    d.cylinder(53, 10, z, 3.5, 10, SKIN)
    d.cylinder(53, 11, z, 2.3, 11, slab("smooth_stone"))
d.box(53, 1, 10, 53, 2, 10, BLUE)
for y in range(1, 11):
    d.set(49, y, 14, "ladder[facing=west]")
# The sign on the round wall, above the way in: three rising bars
for i in range(3):
    x = 26 + 3 * i
    for xx in (x, x + 1):
        for z in range(47, 52):
            for y in range(14, 16 + 2 * i):
                if 18 < far(xx, z) <= OUT:
                    d.set(xx, y, z, BLUE)
# Skylights over the fuel store, fans and a bench on the southern roof
d.box(20, FUEL + 1, 5, 40, FUEL + 1, 7, lambda x, y, z: STEEL if x % 5 == 0 or z != 6 else "glass")
d.box(20, FUEL, 6, 40, FUEL, 6, lambda x, y, z: None if x % 5 == 0 else "glass")
for x in (18, 23, 38):
    d.box(x, LOW + 1, 53, x + 2, LOW + 2, 55, lambda xx, y, z: BARS if y == LOW + 1 and xx != x + 1 else STEEL)
    d.set(x + 1, LOW + 3, 54, GRATE)
for x in (29, 30, 31):
    d.set(x, LOW + 1, 55, stairs("wood", "north"))
d.set(32, LOW + 1, 55, "barrel[facing=up]")
d.set(32, LOW + 2, 55, "flower_pot")
# A van by the back door, and steel bottles in a cage
d.box(50, 1, 49, 52, 2, 53, WHITE)
d.box(50, 3, 50, 52, 3, 53, slab("smooth_quartz"))
d.box(50, 2, 49, 52, 2, 49, "light_gray_stained_glass")
d.box(50, 1, 51, 52, 1, 51, BLUE)
d.box(50, 1, 48, 52, 1, 48, slab("polished_andesite"))
for x in (50, 52):
    for z in (49, 53):
        d.set(x, 1, z, "black_concrete")
for x in range(49, 53):
    d.box(x, 1, 43, x, 2, 43, BLUE if x % 2 else "lightning_rod[facing=up]")
d.box(48, 1, 44, 52, 1, 44, BARS)
# In front and beside
d.tree(7, 1, 55, 6, 2.8)
for x in (16, 21, 39, 44):
    d.set(x, 1, 60, None)
for x, z in ((49, 46), (56, 56), (3, 52), (24, 60), (36, 60)):
    d.box(x, 1, z, x, 4, z, "stone_brick_wall")
    d.set(x, 5, z, LAMP)
d.box(10, 1, 53, 11, 1, 53, stairs("wood", "north"))
d.save()
