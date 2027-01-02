"""A drilling rig at the bottom of the deepest pits, far too large for the hole anyone would need.

  North   three mud tanks with a walkway over them, and the shakers
  Middle  house of the driller: lockers below, the gauge above | the derrick on its high floor | three generators
  South   trays with the rock from each depth | ramp and stairs to the drill floor | pipe, each 20 long

Below the floor stands the valve stack, and around the string a winding stair goes down to layer -43, where the shaft goes on.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depths_kit import *
from kit import Design

d = Design("drill_rig", "Drill rig", size=45, world="site")
C = 22
F = 9                                                             # The drill floor
CROWN = 54
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"
POST = "iron_bars[east=false,north=false,south=false,west=false]"


def turned4(dx, dz, k):
    for _ in range(k % 4):
        dx, dz = -dz, dx
    return dx, dz


def rail(x1, z1, x2, z2, y, block=BARS):
    d.box(x1, y, z1, x2, y, z2, lambda x, yy, z: block if d.get(x, yy, z) is None else None)


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 44, 0, 44, lambda x, y, z: pick(((.5, "gravel"), (.25, "cobbles"), (.25, "packed_mud")), lumps(x, 0, z, 3.5) * 1.6 - .3))
d.box(9, 0, 9, 35, 0, 35, lambda x, y, z: "paving" if x % 6 and z % 6 else "paving_2")
d.box(18, 0, 35, 28, 0, 44, "paving")
d.box(12, 0, 8, 12, 0, 36, "paving_2")

# ------------------------------------------------------------------------------------------------ Substructure and drill floor

STAND = (10, 11, 12), (32, 33, 34)
for xs in STAND:
    for zs in STAND:
        for x in xs:
            for z in zs:
                d.box(x, 1, z, x, F - 1, z, STEEL if x in (10, 12, 32, 34) and z in (10, 12, 32, 34) else GREY)
        d.box(xs[0], 1, zs[0], xs[2], 1, zs[2], "foundation")
        d.box(xs[0], 5, zs[0], xs[2], 5, zs[2], ORANGE)
for a in (11, 33):                                                # Girders and their braces
    d.box(13, F - 1, a, 31, F - 1, a, STEEL)
    d.box(a, F - 1, 13, a, F - 1, 31, STEEL)
    for side in (0, 1):
        for i in range(7):
            p, q = (13 + i, 31 - i)
            y = 1 + i
            for t in (p, q):
                if side == 0:
                    d.set(t, y, a, GREY)
                elif not (a == 11 and 17 < t < 31):
                    d.set(a, y, t, GREY)
d.box(16, F - 1, 12, 16, F - 1, 32, GREY)
d.box(28, F - 1, 12, 28, F - 1, 32, GREY)
d.box(12, F - 1, 16, 32, F - 1, 16, GREY)
d.box(12, F - 1, 28, 32, F - 1, 28, GREY)
d.box(10, F, 10, 34, F, 34, lambda x, y, z: STEEL if x in (10, 34) or z in (10, 34) else "polished_andesite" if (x // 3 + z // 3) % 2 else "smooth_stone")
d.walls(10, F + 1, 10, 34, F + 1, 34, BARS)
for k in range(4):                                                # Lamps under the floor
    dx, dz = turned4(7, 7, k)
    d.set(C + dx, F - 1, C + dz, LAMP)
    dx, dz = turned4(0, 8, k)
    d.set(C + dx, F - 1, C + dz, LAMP)

# ------------------------------------------------------------------------------------------------ The derrick


def half(y):
    return 11 - (y - F) * 8 / (CROWN - F)


LEVELS = [F, 19, 28, 36, 43, 49, CROWN]
W = [round(half(y)) for y in LEVELS]


def paint(y):
    """Orange, with a black band below every level."""
    return BLACK if any(level - 3 < y <= level for level in LEVELS[1:]) else ORANGE


for k in range(4):                                                # Each corner leg, and the face to its right
    for y in range(F + 1, CROWN + 1):
        w = round(half(y))
        for a, b in ((0, 0), (1, 0), (0, 1)) + (((1, 1),) if y < 28 else ()) if y < 43 else ((0, 0), ((1, 0), (0, 1))[k % 2]):
            dx, dz = turned4(w - a, w - b, k)
            d.set(C + dx, y, C + dz, paint(y))
    for (y1, w1), (y2, w2) in zip(zip(LEVELS, W), list(zip(LEVELS, W))[1:]):
        for t in range(-w2, w2 + 1):                              # A girder on every level
            dx, dz = turned4(t, w2, k)
            d.set(C + dx, y2, C + dz, STEEL if y2 < CROWN else ORANGE)
        n = (y2 - y1) * 2
        for i in range(n + 1):                                    # And a cross below it
            y = y1 + (y2 - y1) * i / n
            w = half(y)
            for s in (-1, 1) if y1 < 36 else ((-1) ** (k + LEVELS.index(y1)),):
                t = s * (w - 1) * (2 * i / n - 1)
                dx, dz = turned4(round(t), round(w), k)
                if y > F + .5 and d.get(C + dx, round(y), C + dz) is None and not (y < F + 5 and abs(t) < 4):
                    d.set(C + dx, round(y), C + dz, GREY)

# Walks around the inside on every level, and ladders that change sides
for i, (y, w) in enumerate(list(zip(LEVELS, W))[1:], 1):
    deep = 3 if w >= 8 else 2
    if y == CROWN:
        deep = 9
    for dx in range(-w + 1, w):
        for dz in range(-w + 1, w):
            far = max(abs(dx), abs(dz))
            if far >= w - deep and True:
                d.set(C + dx, y, C + dz, GRATING if y < CROWN else GRATE if far == 0 else STEEL)
            elif far == w - deep - 1 and y < CROWN:
                d.set(C + dx, y + 1, C + dz, BARS)
    for k in range(4):
        for t in range(-w, w + 1):                                # Railing on the girder itself
            dx, dz = turned4(t, w, k)
            if d.get(C + dx, y + 1, C + dz) is None:
                d.set(C + dx, y + 1, C + dz, BARS)
        dx, dz = turned4(w - 2, w - 1, k)
        if y < CROWN:
            d.set(C + dx, y - 1, C + dz, LAMP)
LADDERS = []
for i in range(len(LEVELS) - 1):
    low, high, w = LEVELS[i], LEVELS[i + 1], W[i + 1]
    k = 2 if i % 2 == 0 else 0                                    # North, then south, and so on
    side = ("south", "west", "north", "east")[k]
    dx, dz = turned4(0, w - 1, k)
    mx, mz = turned4(0, w, k)
    for y in range(low + 1, high + 1):
        if y < high:
            d.set(C + mx, y, C + mz, STEEL)
        d.set(C + dx, y, C + dz, f"ladder[facing={opposite(side)}]")
    LADDERS.append((C + dx, high, C + dz))

# The crown: sheaves, a small roof over them, a mast with a light
for x in (C - 2, C + 2):
    for a in range(-2, 3):
        for b in range(-2, 3):
            if 1.5 < math.hypot(a, b) < 2.6 or a == 0 or b == 0:
                d.set(x, CROWN + 3 + b, C + a, COPPER if (a + b) % 2 else CUT)
    d.set(x, CROWN + 3, C, STEEL)
    d.set(x, CROWN + 1, C, STEEL)
d.box(C - 1, CROWN + 3, C, C + 1, CROWN + 3, C, STEEL)
d.box(C, CROWN + 4, C, C, CROWN + 5, C, ORANGE)
d.set(C, 60, C, LAMP)
d.set(C - 2, CROWN + 6, C, "lightning_rod[facing=up]")
d.set(C + 2, CROWN + 6, C, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ What hangs in it

STRING = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]


def string(y1, y2):
    """The drill string: three across, with a collar on every tenth layer."""
    for y in range(y1, y2 + 1):
        at = y % 10
        for dx, dz in STRING:
            d.set(C + dx, y, C + dz, COPPER if at == 0 else CUT if at == 9 else ORANGE if at == 1 else f"{TUBE}[axis=y]")
        if at in (0, 9):
            for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                d.set(C + dx, y, C + dz, STEEL)


# The travelling block, and the motor that turned it all
for y in range(33, 40):
    wide = 2
    for dx in range(-wide, wide + 1):
        for dz in range(-1, 2):
            if abs(dx) == 2 and y in (33, 39):
                continue
            d.set(C + dx, y, C + dz, STEEL if y in (33, 39) else hazard(C + dx, y, 0) if abs(dz) == 1 else ORANGE)
for y in range(30, 33):
    d.set(C, y, C, "waxed_cut_copper")
for y in range(25, 30):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) < 4:
                d.set(C + dx, y, C + dz, ORANGE if y in (26, 29) else STEEL if (dx + dz) % 2 else GREY)
for dx, dz in ((-2, 0), (2, 0), (-1, 1), (1, 1), (-1, -1), (1, -1)):
    d.box(C + dx, 40, C + dz, C + dx, CROWN - 1, C + dz, CHAIN)
string(F + 2, 24)

# Pipe standing in the derrick, leaning on the board
for s in (-1, 1):
    for n, dz in enumerate(range(-4, 5)):
        for i in range(20):
            dx = round(7.4 - 3.3 * i / 19) - (n % 2)
            d.set(C + s * dx, F + 1 + i, C + dz, CUT if i in (0, 19) else f"{TUBE}[axis=y]")

# ------------------------------------------------------------------------------------------------ The drill floor

disc(d, C, F, C, -1, 6.3, lambda x, y, z: STEEL)
disc(d, C, F, C, -1, 5.3, lambda x, y, z: CUT if (abs(x - C) == abs(z - C) or x == C or z == C) else "waxed_exposed_cut_copper")
disc(d, C, F, C, -1, 2.3, STEEL)
disc(d, C, F + 1, C, -1, 2.3, lambda x, y, z: slab("polished_blackstone"))
string(F - 1, F + 1)
# The winch, a house on its own: its cable runs up to the crown
for x in range(18, 27):
    for a in range(-2, 3):
        for b in range(-2, 3):
            r = math.hypot(a, b)
            if r < (2.7 if x in (18, 22, 26) else 1.9):
                d.set(x, F + 3 + b, 14 + a, ORANGE if x in (18, 22, 26) and r > 1.9 else STEEL if x in (18, 22, 26) else "deepslate_bricks" if x % 2 else "polished_basalt[axis=x]")
d.box(17, F + 1, 12, 17, F + 4, 16, GREY)
d.box(27, F + 1, 12, 27, F + 4, 16, GREY)
d.box(28, F + 1, 13, 29, F + 3, 15, ORANGE)
d.set(30, F + 2, 14, BARS)
# The driller's place, facing the table
d.box(26, F + 1, 18, 28, F + 1, 18, STEEL)
for x, b in ((26, "lever[face=floor,facing=north,powered=false]"), (27, "daylight_detector"), (28, "lever[face=floor,facing=north,powered=false]")):
    d.set(x, F + 2, 18, b)
d.set(27, F + 1, 17, "wood_stairs[facing=north,half=bottom]")
# Tongs on their chains, a hole for the next pipe, tools
for x, z in ((18, 27), (26, 27)):
    top = next(y for y in range(F + 5, 40) if d.get(x, y, z)) if any(d.get(x, y, z) for y in range(F + 5, 40)) else None
    if top:
        d.box(x, F + 3, z, x, top - 1, z, CHAIN)
        d.set(x, F + 2, z, "waxed_cut_copper")
d.box(25, F + 1, 26, 25, F + 3, 26, f"{TUBE}[axis=y]")
d.set(25, F + 4, 26, COPPER)
d.loot(13, F + 1, 27, "tools", "east")
d.set(13, F + 1, 26, "anvil[facing=east]")
d.set(13, F + 1, 25, "smithing_table")
d.set(13, F + 1, 28, "barrel[facing=up]")
for x, z in ((31, 30), (31, 29), (32, 30)):
    d.set(x, F + 1, z, "barrel[facing=up]")
d.set(31, F + 2, 30, "flower_pot")
for x in (16, 28):                                                # Lamps on posts, facing the table
    d.box(x, F + 1, 31, x, F + 4, 31, POST)
    d.set(x, F + 5, 31, LAMP)

# ------------------------------------------------------------------------------------------------ The valve stack below the floor

for y in range(3, F - 1):
    disc(d, C, y, C, 1.2, 2.3 if y in (3, 5, 7) else 1.9, lambda x, y, z: "red_concrete" if y in (4, 6) else STEEL)
for y, c in ((4, "red_concrete"), (6, "red_concrete")):           # Rams left and right
    for s in (-1, 1):
        d.box(C + 2 * s, y, C, C + 5 * s, y, C, c)
        d.set(C + 6 * s, y, C, STEEL)
        d.box(C + 3 * s, y, C - 1, C + 4 * s, y, C + 1, c)
string(-3, F - 2)
d.line(C, 7, C - 3, C, 7, 8, f"{TUBE}[axis=z]")                   # The mud comes back to the tanks through this
for z in (17, 12):
    d.set(C, 7, z, COPPER)
for dx in (-7, 7):                                                # Hangers
    d.box(C + dx, 1, C, C + dx, 6, C, GREY)

# ------------------------------------------------------------------------------------------------ The borehole

LANDING = -43
RING = [(3, t) for t in range(-2, 3)] + [(2, 2)] + [(t, 3) for t in range(2, -3, -1)] + [(-2, 2)] + [(-3, t) for t in range(2, -3, -1)] + [(-2, -2)] + [(t, -3) for t in range(-2, 3)] + [(2, -2)]
INNER = [(s * 2, t) for s in (-1, 1) for t in (-1, 0, 1)] + [(t, s * 2) for s in (-1, 1) for t in (-1, 0, 1)]
START = 8                                                         # The stair begins in the south


def cladding(x, y, z):
    n, a = lumps(x, y, z, 2.2, 5), round(math.atan2(z - C, x - C) * 6)
    if y > -3:
        return STEEL if y == 0 else GREY
    if y % 7 == 0:
        return ORANGE if y > -28 else "waxed_oxidized_cut_copper" if y > -35 else "polished_blackstone_bricks"
    if y % 7 in (1, 6):
        return STEEL if y > -30 else "polished_blackstone"
    if y > -14:
        return CUT if a % 4 == 0 else "iron_block" if a % 4 == 2 and y % 7 in (3, 4) else PALE
    if y > -26:
        return pick(((.35, "deepslate"), (.3, "waxed_exposed_cut_copper"), (.2, CUT), (.15, PALE)), n * 1.7 - .35)
    if y > -35:
        return pick(((.35, "blackstone"), (.3, "waxed_weathered_cut_copper"), (.35, "smooth_basalt")), n * 1.7 - .35)
    return pick(((.3, "magma_block"), (.45, "blackstone"), (.25, "basalt[axis=y]")), n * 1.7 - .35)


def rock(x, y, z):
    n = lumps(x, y, z, 3, 8)
    if y > -12:
        return "stone" if n < .55 else "andesite"
    if y > -26:
        return "deepslate" if n < .6 else "tuff"
    return "blackstone" if n < .55 else "magma_block" if y < -36 and n > .7 else "smooth_basalt"


for y in range(LANDING - 2, 1):
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            if abs(dx) <= 4 and abs(dz) <= 4 and math.hypot(dx, dz) < 5.2:
                d.set(C + dx, y, C + dz, cladding)
    for dx, dz in RING + INNER:
        d.set(C + dx, y, C + dz, "air")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(C + dx, y, C + dz, "air")
string(LANDING + 4, F - 2)
d.box(C, LANDING + 3, C, C, LANDING + 3, C, "waxed_cut_copper")
d.set(C, LANDING + 2, C, "lightning_rod[facing=down]")


def stuff(y):
    return "waxed_cut_copper" if y > -26 else "polished_blackstone"


steps = 2 * -LANDING
where = {}
for i in range(1, steps + 1):
    dx, dz = RING[(START + i) % 24]
    halves = 2 - i                                                # Height of the tread, in halves
    y = (halves - 1) // 2
    d.set(C + dx, y, C + dz, slab(stuff(y), top=halves % 2 == 0))
    where[i] = (dx, dz, y, halves)
for i, (dx, dz, y, halves) in where.items():                      # Railing towards the middle, a lamp now and then in the wall
    for ix, iz in INNER:
        if abs(ix - dx) + abs(iz - dz) == 1:
            for up in (0, 1, 2):
                if d.get(C + ix, y + up, C + iz) == "air":
                    d.set(C + ix, y + up, C + iz, BARS)
    if i % 12 == 5:
        wx, wz = (4 * (dx > 0) - 4 * (dx < 0), dz) if abs(dx) == 3 else (dx, 4 * (dz > 0) - 4 * (dz < 0))
        d.set(C + wx, y + 3, C + wz, LAMP)
# The lowest landing: a floor all around, and below it a narrower shaft
for dx, dz in RING:
    for y in range(LANDING - 2, LANDING + 1):
        d.set(C + dx, y, C + dz, "polished_blackstone_bricks" if y == LANDING else cladding)
for dx, dz in INNER:
    for y in range(LANDING + 1, LANDING + 2):
        d.set(C + dx, y, C + dz, BARS if (dx, dz) != (0, -2) else "air")
d.box(C, LANDING - 2, C - 2, C, LANDING, C - 2, "ladder[facing=south]")
d.box(C, LANDING + 1, C - 2, C, LANDING + 3, C - 2, "air")
d.mark(C, LANDING - 2, C, "tunnel")
# Nobody falls in from above
mouth = [(4, t) for t in range(-3, 4)] + [(-4, t) for t in range(-3, 4)] + [(t, 4) for t in range(-3, 4)] + [(t, -4) for t in range(-3, 4)] + [(3, 3), (-3, 3), (3, -3), (-3, -3)]
first = [RING[(START + i) % 24] for i in (0, 1)]
for dx, dz in mouth:
    if not (dz == 4 and dx in (-1, 0, 1, 2)):
        d.set(C + dx, 1, C + dz, BARS)
d.set(C + first[0][0], 0, C + first[0][1], STEEL)


def niche(i, deep, wide, tall=3):
    """A small room off the stair at this step. Returns a pen: put(out, across, up, block), 0 up being the floor."""
    dx, dz, y, halves = where[i]
    out = (1 if dx > 0 else -1, 0) if abs(dx) == 3 else (0, 1 if dz > 0 else -1)
    side = (-out[1], out[0])
    y = halves // 2 - 1

    def put(o, a, up, block):
        d.set(C + out[0] * (3 + o) + side[0] * a, y + up, C + out[1] * (3 + o) + side[1] * a, block)
    for o in range(1, deep + 2):
        for a in range(-wide - 1, wide + 2):
            for up in range(0, tall + 2):
                edge = o == deep + 1 or abs(a) == wide + 1 or up in (0, tall + 1)
                put(o, a, up, (stuff(y) if up == 0 and abs(a) <= wide else rock(a, y + up, o) if up else STEEL) if edge else "air")
    face = next(s for s, v in SIDES.items() if v == out)
    return put, face, y


def at_middle(depth, near):
    """The step closest to this depth that lies in the middle of one side."""
    return min((i for i, (dx, dz, y, h) in where.items() if h % 2 == 0 and 0 in (dx, dz)), key=lambda i: abs(where[i][2] - depth))


# A bench and a kettle, where the shift changed
put, f, y = niche(at_middle(-11, 0), 3, 2)
back = opposite(f)
for a in (-2, -1):
    put(3, a, 1, stairs("wood", f))
put(3, 1, 1, "wood_slab[type=top]")
put(3, 1, 2, "flower_pot")
put(3, 2, 1, "barrel[facing=up]")
put(3, 2, 2, "brewing_stand")
put(2, 0, 4, LAMP)
# Instruments: gauges in a row, and a chair turned to the wall
put, f, y = niche(at_middle(-22, 0), 3, 2)
back = opposite(f)
for a in (-2, -1, 0, 1, 2):
    put(4, a, 2, "waxed_cut_copper" if a % 2 else "observer[facing=%s]" % back)
    put(4, a, 3, LAMP if a % 2 == 0 else BLACK)
put(3, 0, 1, stairs("polished_deepslate", f))
put(3, -2, 1, f"loot:office[facing={back}]")
put(3, 2, 1, "cauldron")
# The last place to wait: buckets of water, coats, gloves
put, f, y = niche(at_middle(-33, 0), 3, 2)
back = opposite(f)
for a in (-1, 1):
    put(3, a, 1, "water_cauldron[level=3]")
put(3, 0, 1, f"loot:treasure[facing={back}]")
put(3, -2, 1, stairs("polished_blackstone", "north"))
put(4, 0, 3, LAMP)
put(3, 2, 1, "iron_bars")

# ------------------------------------------------------------------------------------------------ The way up: ramp and stairs

for i in range(8):                                                # Ramp, with a pipe halfway up
    z, y = 43 - i, 1 + i
    for x in (20, 21, 22, 23, 24):
        d.set(x, y, z, stairs("polished_deepslate", "north"))
        if y > 1:
            d.set(x, y - 1, z, STEEL if x in (20, 24) else None)
    for x in (19,):
        d.set(x, y, z, STEEL)
        d.set(x, y + 1, z, BARS)
for i in range(8):
    z, y = 43 - i, 1 + i
    for x in (26, 27):
        d.set(x, y, z, stairs("trim", "north"))
        if y > 1:
            d.set(x, y - 1, z, "trim")
    for x in (25, 28):
        d.set(x, y, z, STEEL)
        d.set(x, y + 1, z, BARS)
for x, y1 in ((19, F - 1), (25, F - 1), (28, F - 1)):
    d.box(x, 1, 36, x, y1, 36, STEEL)
d.box(19, F, 35, 28, F, 35, STEEL)
for x in (19, 28):
    d.set(x, F + 1, 35, BARS)
for x in list(range(20, 25)) + [26, 27]:
    d.clear(x, F + 1, 34, x, F + 1, 34)
for i in range(20):                                               # It was on its way
    d.set(22, 2 + round(i * .95), 43 - i, CUT if i in (0, 19) else f"{TUBE}[axis=z]")
d.box(22, 21, 24, 22, 23, 24, CHAIN)

# ------------------------------------------------------------------------------------------------ Pipe racks in the east, each pipe 20 long

for z in (25, 32, 40):
    d.box(36, 1, z, 43, 1, z, "wood_beam[axis=x]")
    for x in (35, 44):
        d.box(x, 1, z, x, 5, z, ORANGE if z != 32 else STEEL)
for layer in range(4):
    for n in range(8 - layer):
        x, gone = 36 + n, layer == 3 and n in (0, 3, 4) or layer == 2 and n == 5
        if gone or layer % 2 and n == 7:
            continue
        for i in range(20):
            d.set(x, 2 + layer, 23 + i, CUT if i in (0, 19) else f"{TUBE}[axis=z]" if (n + layer) % 3 else "basalt[axis=z]")
# What everybody else drills with: three bits on a pallet, no higher than a child
d.box(30, 1, 39, 32, 1, 42, "wood_slab[type=bottom]")
for z in (39, 41):
    d.set(31, 1, z, "wood")
    d.set(31, 2, z, "hopper[facing=down]")
    d.set(31, 3, z, f"{TUBE}[axis=y]")
    d.set(31, 4, z, "lightning_rod[facing=up]")
d.set(33, 1, 37, "barrel[facing=up]")
d.set(32, 1, 37, "barrel[facing=east]")
d.set(33, 2, 37, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ Generators

for n, z in enumerate((2, 9, 16)):
    d.box(36, 1, z, 43, 4, z + 5, ORANGE if n == 1 else PALE)
    d.box(36, 1, z, 43, 1, z + 5, GREY)
    d.box(36, 4, z, 43, 4, z + 5, STEEL)
    for x in (36, 39, 43):
        d.box(x, 1, z, x, 4, z + 5, STEEL)
    d.box(37, 2, z + 1, 42, 3, z + 4, "air")
    d.box(37, 1, z + 1, 42, 1, z + 4, "polished_andesite")
    d.box(38, 2, z + 2, 41, 3, z + 3, lambda x, y, zz: "waxed_weathered_cut_copper" if x in (38, 41) else STEEL)
    d.box(40, 3, z + 2, 40, 3, z + 3, "observer[facing=east]")
    for zz in range(z + 1, z + 5):                                # Louvres at both ends
        d.set(43, 2, zz, BARS)
        d.set(43, 3, zz, BARS)
    for yy in (2, 3):
        d.set(36, yy, z + 1, "air")
        d.set(36, yy, z + 3, BARS)
        d.set(36, yy, z + 4, BARS)
    d.set(36, 1, z + 1, "polished_andesite")
    d.set(35, 1, z + 1, slab("trim"))
    d.set(36, 4, z + 1, LAMP)
    d.box(41, 5, z + 2, 41, 8 + n % 2, z + 2, "waxed_exposed_cut_copper")  # Exhaust, its flap open
    d.set(41, 9 + n % 2, z + 2, "iron_trapdoor[facing=east,half=bottom,open=true]")
    d.box(38, 5, z + 2, 39, 5, z + 3, GREY)
    d.box(38, 6, z + 2, 39, 6, z + 3, BARS)
d.loot(37, 2, 4, "tools", "east") if d.get(37, 2, 4) == "air" else None
d.set(37, 2, 13, "barrel[facing=up]")
d.set(42, 2, 17, "wood_stairs[facing=east]")
d.set(42, 2, 18, "barrel[facing=up]")
d.set(42, 3, 18, "flower_pot")
for z in (4, 11, 18):                                             # Cables to the rig
    d.box(35, 4, z, 35, 4, z, BLACK)
d.box(35, 4, 4, 35, 4, 24, BLACK)
d.box(35, 1, 24, 35, 4, 24, STEEL)
d.box(35, 4, 22, 34, 4, 22, BLACK)
d.box(34, 4, 22, 34, 8, 22, BLACK)

# ------------------------------------------------------------------------------------------------ Mud tanks in the north

for n, x in enumerate((2, 12, 22)):
    d.walls(x, 1, 1, x + 10, 4, 7, lambda x, y, z: STEEL if y == 4 or (x - 2) % 5 == 0 and z in (1, 7) else PALE if y != 3 else ORANGE if z in (1, 7) else PALE)
    d.box(x + 1, 0, 2, x + 9, 0, 6, GREY)
    if n < 2:
        d.box(x + 1, 1, 2, x + 9, 3, 6, lambda x, y, z: "mud" if lumps(x, y, z, 2) < .6 else "packed_mud" if y < 3 else "mud")
    d.box(x + 1, 4, 4, x + 9, 4, 4, GRATING)
    d.box(x, 4, 4, x, 4, 4, STEEL)
    for a in (x + 3, x + 7):                                      # Stirrers
        if n < 2:
            d.set(a, 4, 3, STEEL)
            d.set(a, 5, 3, ORANGE)
            d.set(a, 6, 3, STEEL)
            d.set(a, 5, 2, None)
    for a in range(x, x + 11):
        d.set(a, 5, 5, BARS) if n < 2 and a % 5 else None
d.box(2, 5, 5, 31, 5, 5, lambda x, y, z: BARS if x not in (21, 22, 23) else None)
for x, side in ((1, "west"), (33, "east")):
    d.box(x, 1, 4, x, 4, 4, f"ladder[facing={side}]")
# The last one is empty. Its manhole stands open
d.box(32, 1, 5, 32, 2, 5, "air")
d.set(32, 3, 5, ORANGE)
d.box(23, 1, 2, 31, 1, 6, lambda x, y, z: "mud" if lumps(x, 0, z, 2, 3) > .62 else None)
d.set(24, 1, 3, "loot:warehouse[facing=east]")
d.set(25, 1, 5, "wood_stairs[facing=west]")
d.set(24, 1, 5, "barrel[facing=up]")
d.set(24, 2, 5, "flower_pot")
d.box(31, 1, 2, 31, 3, 2, "ladder[facing=south]")
# Shakers, where the pipe from the well comes in
d.box(20, 5, 6, 24, 5, 8, STEEL)
d.box(20, 6, 8, 24, 7, 8, GREY)
d.box(21, 6, 6, 23, 6, 7, "waxed_copper_grate")
for x in (20, 24):
    d.box(x, 6, 6, x, 6, 7, ORANGE)
    d.box(x, 1, 8, x, 4, 8, STEEL)

# ------------------------------------------------------------------------------------------------ The driller's house in the west

X1, X2, Z1, Z2 = 1, 8, 17, 31
d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
d.box(X1, 1, Z1, X2, 18, Z2, "wall")
d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
d.walls(X1, 5, Z1, X2, 5, Z2, "accent")
d.walls(X1, 9, Z1, X2, 9, Z2, "trim")
for x in (X1, X2):
    for z in (Z1, Z2):
        d.box(x, 1, z, x, 18, z, "accent")
d.box(X1 + 1, 1, Z1 + 1, X2 - 1, 17, Z2 - 1, "air")
for y in (5, 9):
    d.box(X1 + 1, y, Z1 + 1, X2 - 1, y, Z2 - 1, "floor")
d.box(X1 + 1, 0, Z1 + 1, X2 - 1, 0, Z2 - 1, "polished_andesite")
d.box(X1, 18, Z1, X2, 18, Z2, "flat_roof")
d.walls(X1, 19, Z1, X2, 19, Z2, slab("trim"))
d.walls(X1, 17, Z1, X2, 17, Z2, "trim")
# The bridge to the drill floor, and a roof over the door
d.box(9, F, 22, 9, F, 26, STEEL)
d.clear(10, F + 1, 23, 10, F + 1, 25)
for z in (22, 26):
    d.set(9, F + 1, z, BARS)
d.box(8, F + 1, 24, 8, F + 2, 24, "air")
d.door(8, F + 1, 24, "west")
d.box(9, F + 4, 22, 9, F + 4, 26, slab("trim", top=True))
d.set(9, F + 3, 24, LAMP)
d.set(9, F + 4, 24, "trim")
d.door(8, 1, 28, "west")
d.box(9, 4, 27, 9, 4, 29, slab("trim", top=True))
# Windows: one long one towards the derrick, slanting out; others smaller
for z in list(range(19, 23)) + list(range(26, 30)):
    for y in range(11, 16):
        d.set(8, y, z, "glass_pane")
    d.set(9, 10, z, slab("trim", top=True))
    d.set(9, 16, z, slab("trim", top=True))
for z in (18, 23, 25, 30):
    d.box(8, 10, z, 8, 17, z, "accent")
d.set(8, 13, 24, "glass_pane"), d.set(8, 14, 24, "glass_pane"), d.set(8, 15, 24, "glass_pane")
for x in range(3, 7):
    for y in range(11, 16):
        d.set(x, y, 31, "glass_pane")
    d.set(x, 7, 31, "glass_pane")
for x in range(2, 8):
    d.set(x, 10, 31, "accent")
for z in (20, 21, 25, 26):
    for y in (7,):
        d.set(1, y, z, "glass_pane")
        d.set(8, y, z, "glass_pane")
    d.set(1, 3, z, "glass_pane")
for z in range(20, 29, 4):
    for y in range(12, 15):
        d.box(1, y, z, 1, y, z + 1, "glass_pane")
# Stairs
d.flight(2, 1, 29, "north", 5, material="wood", under=None)
d.flight(2, 6, 23, "north", 4, material="wood", under=None)
for z in range(25, 30):
    d.set(3, 6, z, "wood_fence")
for z in range(20, 24):
    d.set(3, 10, z, "wood_fence")
d.set(2, 10, 24, "wood_fence")
d.set(2, 6, 30, "wood_fence") if d.get(2, 5, 30) else None
# Lockers and a bench below
for z in range(19, 24):
    d.box(7, 1, z, 7, 2, z, ORANGE if z % 2 else GREY)
    d.set(6, 1, z, "iron_trapdoor[facing=west,half=bottom,open=true]")
    d.set(6, 2, z, "iron_trapdoor[facing=west,half=bottom,open=true]" if z != 21 else "air")
d.set(7, 2, 21, "loot:tools[facing=west]")
d.set(7, 1, 21, GREY)
for z in range(21, 24):
    d.set(4, 1, z, "wood_slab[type=bottom]")
d.set(7, 1, 26, "cauldron")
d.set(7, 1, 25, "water_cauldron[level=2]")
# The mess: table, kettle, a game that was not finished
d.box(5, 6, 26, 5, 6, 28, "wood_fence")
d.box(5, 7, 26, 5, 7, 28, "white_carpet")
for z in (26, 28):
    d.set(4, 6, z, stairs("wood", "west")), d.set(6, 6, z, stairs("wood", "east"))
d.set(5, 7, 27, "cake[bites=2]")
d.set(7, 6, 30, "furnace[facing=west]")
d.set(6, 6, 30, "barrel[facing=up]"), d.set(5, 6, 30, "water_cauldron[level=1]")
d.set(7, 7, 30, "flower_pot")
d.loot(7, 6, 22, "kitchen", "west")
d.set(7, 7, 24, "target")
d.set(7, 6, 24, "barrel[facing=up]")
d.set(4, 8, 27, LAMP), d.set(4, 4, 24, LAMP)
# The control room. The desk runs under the window
for z in list(range(19, 23)) + list(range(26, 30)):
    d.set(7, 10, z, STEEL if z not in (20, 27) else LAMP)
    d.set(7, 11, z, ("lever[face=floor,facing=east,powered=false]", "daylight_detector", "stone_button[face=floor,facing=east]", "repeater[facing=east]", "comparator[facing=east]")[z % 5])
for z in (20, 28):
    d.set(6, 10, z, stairs("wood", "west"))
d.set(7, 11, 29, "flower_pot")
d.set(4, 10, 30, "lectern[facing=north]")
d.loot(6, 10, 30, "office", "north")
d.set(5, 10, 30, "chiseled_bookshelf[facing=north]"), d.set(3, 10, 30, "chiseled_bookshelf[facing=north]")
for z in (20, 24, 28):
    d.set(5, 17, z, LAMP)
# The gauge: a white scale on the north wall. The column ran off its end, through the floor, and on
d.box(3, 10, 17, 7, 16, 17, WHITE)
d.box(3, 10, 17, 3, 16, 17, STEEL), d.box(7, 10, 17, 7, 16, 17, STEEL)
for y in (11, 13, 15):
    d.set(4, y, 17, BLACK), d.set(6, y, 17, BLACK)
d.set(4, 12, 17, "red_concrete"), d.set(6, 12, 17, "red_concrete"), d.set(4, 11, 17, "red_concrete"), d.set(6, 11, 17, "red_concrete")
for y in range(-4, 17):
    if 12 <= y or y < 12:
        d.set(5, y, 18, ORANGE)
for y in (0, 5, 9):                                               # Sawn through by hand
    d.set(4, y, 18, STEEL), d.set(6, y, 18, STEEL), d.set(5, y, 19, STEEL)
d.box(4, 10, 18, 4, 10, 18, BARS), d.box(6, 10, 18, 6, 10, 18, BARS)
d.set(4, 10, 20, None)
# A bay of glass over the yard, and the sign on the other side
d.box(2, 9, 32, 7, 9, 32, "trim")
d.box(2, 8, 32, 7, 8, 32, stairs("trim", "north", top=True))
d.box(3, 10, 31, 6, 16, 31, "air")
d.box(3, 9, 31, 6, 9, 31, "floor")
d.box(2, 10, 32, 7, 16, 32, lambda x, y, z: "accent" if x in (2, 7) or y == 10 else "glass_pane")
d.box(2, 17, 32, 7, 17, 32, "trim")
d.set(5, 10, 30, "air"), d.set(4, 10, 30, "air"), d.set(4, 10, 31, "lectern[facing=north]"), d.set(3, 10, 31, "flower_pot")
sign(d, "west", 0, 24, 13)
for z in (20, 28):
    for y in range(12, 15):
        d.box(1, y, z - 1, 1, y, z, "wall")
for z in (17, 31):
    d.box(0, 1, z, 0, 17, z, "accent")
for z in (22, 26):
    d.box(0, 1, z, 0, 7, z, "accent")
    d.set(0, 8, z, slab("trim"))
d.box(0, 18, 16, 9, 18, 16, slab("trim", top=True)), d.box(0, 18, 16, 0, 18, 33, slab("trim", top=True))
d.box(0, 18, 33, 9, 18, 33, slab("trim", top=True)), d.box(9, 18, 16, 9, 18, 33, slab("trim", top=True)), d.box(1, 18, 32, 8, 18, 32, slab("trim", top=True))
# On the roof
d.box(3, 19, 20, 5, 20, 22, GREY)
d.box(3, 21, 20, 5, 21, 22, BARS)
d.box(6, 19, 28, 6, 24, 28, POST)
d.set(6, 25, 28, LAMP)
d.box(5, 23, 28, 7, 23, 28, BARS)

# ------------------------------------------------------------------------------------------------ The rock from each depth, laid out in the south-west

CORES = ["dirt", "dirt", "gravel", "stone", "stone", "coal_ore", "andesite", "stone", "granite", "stone", "iron_ore", "stone", "tuff", "deepslate",
         "deepslate", "deepslate", "tuff", "deepslate", "deepslate_redstone_ore", "deepslate", "cobbled_deepslate", "smooth_basalt", "deepslate", "blackstone", "smooth_basalt", "magma_block", "blackstone", "blackstone",
         "blackstone", "netherrack", "blackstone", "netherrack", "netherrack", "nether_quartz_ore", "netherrack", "soul_soil", "netherrack", "bone_block[axis=x]"]
for row, z in enumerate((36, 39, 42)):
    for n in range(14):
        x = 2 + n
        k = row * 14 + n
        d.set(x, 1, z, CORES[k] if k < len(CORES) else "wood_slab[type=bottom]")
        for side in (-1, 1):
            d.set(x, 1, z + side, "wood_trapdoor[facing=%s,half=bottom,open=true]" % ("north" if side < 0 else "south"))
    for x in (1, 16):
        d.set(x, 1, z, "wood")
d.box(13, 1, 40, 14, 1, 41, "air")
d.set(14, 1, 43, "air")
d.set(17, 1, 42, "wood_stairs[facing=east]")
for x in (1, 17):
    d.box(x, 1, 34, x, 4, 34, POST)
    d.set(x, 5, 34, LAMP)
for x in (17, 30):                                                # Lamps at the gate
    d.box(x, 1, 44, x, 3, 44, STEEL)
    d.set(x, 4, 44, LAMP)
    d.set(x, 5, 44, ORANGE)
line_rock(d, rock, lowest=LANDING - 2)
leaks(d)
d.save()
