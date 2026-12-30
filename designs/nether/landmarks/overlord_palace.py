"""The overlord's palace. Seen from the street or from above the whole citadel is one enormous throne: a high back with a
crest of horns, a seat, and two arms that end in claws around glowing balls. Behind, a spine runs down into the moat.

  Ground     petitions office, barracks, kitchens, staff rooms, and the treasury, sunk under the throne
  Layer 6    the throne hall, trophy gallery (west arm), banquet hall (east arm), war room
  Layer 11   servants' passages, as low and narrow as the rest is not, with peepholes
  Layer 15   the bedchamber, dressing room and bath; the speech balcony; walks on the arms to the watch rooms in the balls
  Layer 23   study and library; the garden on the seat of the throne
  Layer 32   nursery, the great chessboard, the lumber room of former overlords
  Layer 41   the roof, and a ladder into the eye of the crest

The north-west tower is the overlord's ramp. The north-east one holds the staff stair and the staff.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, NOT_FULL, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("overlord_palace", "Overlord's palace", world="nether")
rnd = d.random

G, P, M, B, S, C, R = 0, 6, 11, 15, 23, 32, 41
LAMP = "redstone_lamp"
PANE = "red_stained_glass_pane"
GLOW, OLD, GOLD, BONE, DARK = "shroomlight", "crying_obsidian", "gold_block", "bone_block[axis=y]", "polished_blackstone"
BACK, FRONT = (16, 17), (16, 60)                 # The middles of the west towers


# ================================================================================================ Tools

def pen(side, plane):
    """put(along, layer, out, block): out 0 is the wall itself, 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def bezier(points, t):
    while len(points) > 1:
        points = [tuple(a + (b - a) * t for a, b in zip(p, q)) for p, q in zip(points, points[1:])]
    return points[0]


def ball(cx, cy, cz, r, block, inner=-1, only_new=False):
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for y in range(math.floor(cy - r), math.ceil(cy + r) + 1):
            for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
                q = math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
                if inner < q <= r and not (only_new and d.get(x, y, z)):
                    d.set(x, y, z, block)


def horn(points, r1, r2, block, tip=None, from_=0.86, knuckles=()):
    """A tapering curve through the air: a claw, a tusk, a horn."""
    for i in range(121):
        t = i / 120
        r = r1 + (r2 - r1) * t + max([0.55 - 6 * abs(t - k) for k in knuckles] + [0])
        ball(*bezier(points, t), max(r, 0.55), tip if tip and t >= from_ else block)


def lancet(side, plane, a, b, y1, y2, glass=PANE, sill=True, teeth=False, hood=True, light=False):
    """A narrow pointed window from a to b."""
    put, (low, high) = pen(side, plane), ends(side)
    for i in range(a, b + 1):
        for y in range(y1, y2 + 1):
            put(i, y, 0, glass)
        if sill:
            put(i, y1 - 1, 1, slab("trim", True))
            if teeth:
                put(i, y1 - 2, 1, "trim_wall")
    if b > a:
        put(a, y2, 0, stairs("trim", low, True))
        put(b, y2, 0, stairs("trim", high, True))
    if hood:
        put(a - 1, y2, 1, stairs("trim", opposite(side), True))
        put(b + 1, y2, 1, stairs("trim", opposite(side), True))
        put(a - 1, y2 + 1, 1, stairs("trim", high))
        put(b + 1, y2 + 1, 1, stairs("trim", low))
        for i in range(a, b + 1):
            put(i, y2 + 1, 1, "trim")
        if b - a == 1:
            put(a, y2 + 2, 1, stairs("trim", high))
            put(b, y2 + 2, 1, stairs("trim", low))
        else:
            for i in range(a, b + 1):
                put(i, y2 + 2, 1, slab("trim"))
    if light:
        for i in range(a, b + 1):
            put(i, y1, 0, GLOW)


def spike(x, y, z, high=3, foot="trim"):
    """A pinnacle: a block, posts, and a point."""
    d.set(x, y, z, foot)
    for up in range(1, high):
        d.set(x, y + up, z, "trim_wall")
    d.set(x, y + high, z, "lightning_rod[facing=up]")


def battlement(side, plane, a1, a2, y, step=5, first=0):
    """Corbels, a walk and merlons like teeth, on top of a wall that ends on layer y."""
    put = pen(side, plane)
    for a in range(a1, a2 + 1):
        put(a, y - 1, 1, stairs("trim", opposite(side), True))
        put(a, y, 1, "trim")
        k = (a - a1 - first) % step
        put(a, y + 1, 1, "trim" if k in (0, 1) else "trim_wall")
        if k in (0, 1):
            put(a, y + 2, 1, stairs("trim", ends(side)[1 - k]))


def ring(centre, inner, outer, y1, y2, block, test=None):
    cx, cz = centre
    reach = math.ceil(outer) + 1
    for x in range(cx - reach, cx + reach + 1):
        for z in range(cz - reach, cz + reach + 1):
            if inner < math.hypot(x - cx, z - cz) <= outer and (test is None or test(x, z)):
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block)


def opening(x1, z1, x2, z2, floor, height=3):
    d.clear(x1, floor + 1, z1, x2, floor + height, z2)


# ================================================================================================ Ground and moat

def pavement(x, y, z):
    if 39 <= x <= 48:
        return "paving_2" if x in (39, 48) or z % 4 == 0 else "paving"
    return "paving_2" if x % 6 == 0 or z % 6 == 3 else "paving"


d.box(0, 0, 0, 43, 0, 87, pavement)
for x in range(0, 44):
    for z in range(0, 78):
        lava = x >= 3 and 3 <= z <= 75 and not (x >= 8 and 8 <= z <= 69)
        bank = x >= 2 and 2 <= z <= 76 and not (x >= 9 and 9 <= z <= 68)
        if lava:
            d.set(x, -3, z, "foundation")
            d.box(x, -2, z, x, -1, z, "lava")
            d.set(x, 0, z, "air")
        elif bank:
            d.box(x, -3, z, x, 0, z, "foundation")
for a in range(2, 77):                                               # The rail along the bank
    post = (a - 2) % 6 == 0
    d.set(2, 1, a, "trim" if post else "trim_wall")
    if post:
        d.set(2, 2, a, "trim_wall")
        d.set(2, 3, a, "trim_wall")
        d.set(2, 4, a, "soul_lantern" if (a - 2) % 12 == 0 else "lightning_rod[facing=up]")
for a in range(3, 44):
    post = (a - 2) % 6 == 0
    for z in (2, 76):
        if z == 76 and a > 36:
            continue
        d.set(a, 1, z, "trim" if post else "trim_wall")
        if post:
            d.set(a, 2, z, "trim_wall")
            d.set(a, 3, z, "trim_wall")
            d.set(a, 4, z, "soul_lantern" if (a - 2) % 12 == 0 else "lightning_rod[facing=up]")

# ================================================================================================ The arms of the throne

AX1, AX2 = 10, 22
d.box(AX1, 0, 22, AX2, 0, 55, "foundation")
d.walls(AX1, 1, 20, AX2, B, 56, "wall")
d.box(AX1, 1, 24, AX1, 2, 53, "foundation")
d.box(11, G, 22, 21, G, 55, "floor")
d.box(11, P, 22, 21, P, 55, "floor")
d.box(11, B, 22, 21, B, 55, lambda x, y, z: "paving_2" if (x in (13, 19)) else "paving")
d.box(8, 0, 24, 9, 1, 54, "foundation")
d.box(8, 2, 24, 8, 2, 54, stairs("trim", "east"))
d.box(9, 2, 24, 9, 2, 54, "foundation")
d.box(9, 3, 24, 9, 3, 54, stairs("trim", "east"))
RIBS_W = (27, 32, 37, 42, 47, 52)
battlement("west", AX1, 25, 53, B, first=1)
for i, a in enumerate(RIBS_W):
    d.box(8, 0, a, 9, 8, a, "accent")
    d.set(8, 0, a, "foundation")
    d.set(8, 8, a, stairs("trim", "east"))
    d.box(9, 9, a, 9, 12, a, "accent")
    d.set(8, 4, a, "trim")
    d.set(9, 13, a, "trim")
    d.set(8, 13, a, stairs("trim", "east", True))
    d.box(8, 14, a, 9, 14, a, "trim")
    d.set(8, 15, a, "trim")
    spike(8, 16, a, 4)
    if i < 5:
        lancet("west", AX1, a + 2, a + 3, 8, 12, teeth=True)
        for z in (a + 2, a + 3):
            d.set(10, 4, z, "iron_bars")
            d.set(9, 5, z, slab("trim", True))
        for z in (a + 1, a + 4):
            d.set(9, 6, z, slab("trim", True))
        d.box(9, 6, a + 1, 9, 6, a + 4, slab("trim", True))

# ================================================================================================ Towers

RIB_ANGLES = [math.radians(22.5 + 45 * k) for k in range(8)]


def tower(centre, top, levels, bands):
    cx, cz = centre
    ring(centre, -1, 8.2, 1, top + 1, "air")
    ring(centre, -1, 8.2, 0, 0, "foundation")
    ring(centre, 7, 8.2, 1, top, "wall")
    ring(centre, 7, 9.2, 0, 2, "foundation")
    ring(centre, 8.2, 9.2, 3, 3, slab("trim"))
    for level in levels:
        ring(centre, -1, 7, level, level, "floor")
    for y in bands:
        ring(centre, 8.2, 9.2, y, y, slab("trim", True))
        ring(centre, 7, 8.2, y, y, "trim")
    for angle in RIB_ANGLES:
        ring(centre, 8.2, 9.3, 3, top - 2, "accent", lambda x, z: abs((math.atan2(z - cz, x - cx) - angle + math.pi) % (2 * math.pi) - math.pi) < 0.1)
    # The crown: two steps of corbels and a parapet
    ring(centre, 8.2, 9.2, top - 1, top, "trim")
    ring(centre, 9.2, 10.2, top, top, slab("trim", True))
    ring(centre, 9.2, 10.2, top + 1, top + 1, "trim_wall")
    ring(centre, -1, 9.2, top, top, "flat_roof")
    ring(centre, 9.2, 10.2, top + 1, top + 2, "trim", lambda x, z: min(abs(x - cx), abs(z - cz)) <= 1)
    for sx, sz in ((10, 0), (-10, 0), (0, 10), (0, -10)):
        if d.get(cx + sx, top + 2, cz + sz):
            spike(cx + sx, top + 2, cz + sz, 3)


def claws(centre, foot, reach, height, radius, orb):
    """Four fingers around a glowing ball."""
    cx, cz = centre
    ball(cx, orb[0], cz, orb[1], lambda x, y, z: eyeball(x - cx, y - orb[0], z - cz, orb[1]), orb[1] - 1.05)
    for sx in (-1, 1):
        for sz in (-1, 1):
            at = lambda r, y: (cx + sx * r * 0.7071, y, cz + sz * r * 0.7071)
            horn([at(8.3, foot), at(reach + 4, foot + height * 0.25), at(reach + 2.5, foot + height * 0.95), at(1.8, foot + height)], radius, 0.6, "trim",
                 OLD, 0.88, (0.33, 0.62))


def eyeball(x, y, z, r):
    """Red glass with glowing veins, and enough flesh to stay a ball when the glass is gone."""
    if abs(y) < 0.6 or min(abs(x), abs(z)) < 0.6 and abs(y) > r * 0.45:
        return GLOW
    if abs(y) > r * 0.75:
        return "magma_block"
    return "nether_wart_block" if min(abs(x), abs(z)) > r * 0.5 or abs(y) < 1.6 and (x + z) % 2 else "red_stained_glass"


tower(FRONT, 21, (G, P, B), (6, 14))
tower(BACK, 38, (G, P), (6, 14, 23, 32))
claws(FRONT, 17, 8, 18, 1.75, (27, 5.2))
claws(BACK, 34, 7.5, 18, 1.7, (44, 4.6))
# Windows, on the faces that look out
for (cx, cz), sides, rows in ((FRONT, "wse", ((8, 12), (17, 19))), (BACK, "wn", ((9, 12), (17, 21), (26, 30), (34, 36)))):
    for low, high in rows:
        for side in sides:
            for i in (-1, 0, 1):
                x, z = {"w": (cx - 8, cz + i), "e": (cx + 8, cz + i), "s": (cx + i, cz + 8), "n": (cx + i, cz - 8)}[side]
                along = {"w": ("north", "south"), "e": ("north", "south"), "s": ("west", "east"), "n": ("west", "east")}[side]
                for y in range(low, high + 1):
                    d.set(x, y, z, PANE)
                if i:
                    d.set(x, high, z, stairs("trim", along[(i + 1) // 2], True))
                ox, oz = {"w": (-1, 0), "e": (1, 0), "s": (0, 1), "n": (0, -1)}[side]
                d.set(x + ox, low - 1, z + oz, "trim")
                d.set(x + ox, low - 2, z + oz, "trim_wall" if i else stairs("trim", {"w": "east", "e": "west", "s": "north", "n": "south"}[side], True))
                d.set(x + ox, high + 1, z + oz, "trim" if i == 0 else slab("trim"))
    for side in sides:                                               # Slits below
        x, z = {"w": (cx - 8, cz), "e": (cx + 8, cz), "s": (cx, cz + 8), "n": (cx, cz - 8)}[side]
        d.box(x, 3, z, x, 4, z, "iron_bars")

# ================================================================================================ The seat: hall and aisles

HX = 32                                                              # West wall of the hall
d.box(22, 0, 27, 43, 0, 54, "foundation")
d.box(23, 1, 54, HX, B, 54, "wall")                                  # Front of the aisle
d.box(HX, 1, 28, HX, S, 54, "wall")
d.box(HX, 1, 54, 43, S, 54, "wall")
d.box(23, G, 28, 31, G, 53, "floor")
d.box(33, G, 28, 43, G, 53, "floor")
d.box(23, P, 28, 31, P, 53, "floor")
d.box(33, P, 28, 43, P, 53, DARK)
d.box(23, M, 28, 31, M, 53, "floor")
d.box(22, B, 27, 31, B, 54, lambda x, y, z: "paving_2" if (x + z) % 5 == 0 else "paving")
d.box(33, S, 28, 43, S, 53, "paving")

# Clerestory, and ribs that lean against it like fingers
RIBS_H = (29, 35, 41, 47, 53)
for i, z in enumerate(RIBS_H):
    d.box(31, 16, z, 31, 21, z, "accent")
    horn([(25, 15, z), (25, 23, z), (31, 23, z)], 0.75, 0.75, "trim")
    d.box(24, 16, z, 25, 17, z, "trim")
    spike(25, 20, z, 3)
    if i < 4:
        lancet("west", HX, z + 2, z + 4, 17, 20, sill=True)
for z in range(28, 55):                                              # Parapet of the garden
    d.set(31, 22, z, stairs("trim", "east", True))
    d.set(31, 23, z, "trim")
    d.set(31, 24, z, "trim" if (z - 29) % 6 == 0 else "trim_wall")
    if (z - 29) % 6 == 0:
        spike(31, 25, z, 2)

# Front of the aisles, to the court
for a in (24, 31):
    d.box(a, 1, 55, a, 13, 55, "accent")
    d.set(a, 1, 55, "foundation")
    d.set(a, 14, 55, "trim")
for a in range(23, 32):
    d.set(a, 6, 55, slab("trim", True))
    d.set(a, 14, 55, stairs("trim", "north", True))
    d.set(a, 15, 55, "trim")
    d.set(a, 16, 55, "trim" if a in (24, 25, 27, 28, 30, 31) else "trim_wall")
for a in (24, 28, 31):
    spike(a, 17, 55, 3)
lancet("south", 54, 27, 28, 8, 12, teeth=False)

# ---- The front of the hall: a face. The door is the mouth, the balcony the upper jaw
for a in (32, 33):
    d.box(a, 1, 55, a, 22, 55, "accent")
FACE = 28                                                            # The face rises above the garden
d.box(HX, S + 1, 54, 43, FACE - 1, 54, "wall")
for a in range(31, 44):
    top = FACE - max(0, 34 - a) * 2
    d.box(a, S + 1, 54, a, top, 54, "wall")
    d.set(a, top, 55, "trim")
    d.set(a, top, 54, "trim")
    d.set(a, top, 56, stairs("trim", "north", True))
    if a % 3 == 1:
        d.set(a, top + 1, 54, "trim")
        spike(a, top + 2, 54, 1 + (a - 28) // 5)
    else:
        d.set(a, top + 1, 54, "trim_wall")
for a in (32, 33):
    d.box(a, 1, 55, a, FACE - 5 + 2 * (a - 32), 55, "accent")


def eye(x, y):
    """An almond, slanting down to the nose: 0 outside, 1 rim, 2 white, 3 iris, 4 pupil."""
    u, v = (x - 37) / 4.4, (y - 22.2 + (x - 37) * 0.55) / 2.7
    q = abs(u) ** 1.6 + abs(v) ** 1.6
    if q > 1.55:
        return 0
    if q > 0.95:
        return 1
    w = math.hypot(x - 37.4, y - 21.8)
    return 4 if abs(x - 37.4) < 0.5 and w < 2.3 else 3 if w < 1.9 else 2


for x in range(32, 43):
    for y in range(17, FACE):
        kind = eye(x, y)
        if kind == 1:
            d.set(x, y, 55, "trim")
        elif kind:
            d.set(x, y, 54, {2: "red_stained_glass", 3: GLOW, 4: "obsidian"}[kind])
            d.blocks.pop((x, y, 55), None)
            if kind > 2:
                d.set(x, y, 55, {3: "orange_stained_glass", 4: "obsidian"}[kind])
for x in range(33, 43):                                              # The brow
    y = round(27.4 - (x - 32) * 0.55)
    for up in (0, 1):
        d.set(x, y + up, 55, "trim")
        d.set(x, y + up, 56, "trim")
    d.set(x, y, 57, stairs("trim", "north", True))
    d.set(x, y + 1, 57, slab("trim"))
d.box(43, 20, 55, 43, 26, 55, "trim")                                # The nose
d.box(42, 20, 55, 42, 23, 55, "trim")
d.box(43, 20, 56, 43, 22, 56, "trim")
d.set(43, 23, 56, stairs("trim", "north"))
d.set(43, 20, 57, stairs("trim", "north", True))
d.box(42, 16, 54, 43, 19, 54, None)
d.clear(42, 16, 54, 43, 19, 55)
d.set(41, 19, 55, "trim")
d.box(41, 16, 55, 41, 18, 55, "trim_wall")
# The mouth
for x in range(38, 44):
    for y in range(7, 14):
        edge = x - 38
        if x >= 40 and y <= 12 + (x > 41):
            d.clear(x, y, 54, x, y, 54)
        else:
            d.set(x, y, 54, "trim")
            d.set(x, y, 55, "trim")
for x in (40, 41, 42, 43):
    d.set(x, 13 if x < 42 else 14, 54, "trim")
d.set(40, 12, 54, "trim_wall")
d.set(41, 12, 54, stairs("trim", "west", True))
d.set(42, 13, 54, "trim_wall")
d.box(36, 7, 55, 37, 13, 55, "accent")

# ---- The balcony for speeches
d.box(37, 15, 55, 43, 15, 58, "trim")
d.box(38, 15, 59, 43, 15, 59, "trim")
d.box(41, 15, 60, 43, 15, 60, "trim")
d.box(38, 14, 55, 43, 14, 58, "accent")
d.box(41, 14, 59, 43, 14, 59, "accent")
for x, z in ((37, 58), (38, 59), (39, 59), (40, 59), (41, 60), (42, 60), (43, 60), (37, 57), (37, 56), (37, 55)):
    d.set(x, 16, z, "trim" if (x + z) % 2 else "trim_wall")
    if (x + z) % 2:
        d.set(x, 17, z, slab("trim"))
for x, z, long in ((38, 58, 2), (40, 58, 1), (41, 59, 3), (43, 59, 1), (38, 56, 1)):         # Teeth
    for n in range(long):
        d.set(x, 13 - n, z, BONE if n < long - 1 or long == 1 else "end_rod[facing=down]")
horn([(38, 7, 55), (37, 10, 58), (38, 14, 57)], 0.9, 0.9, "trim")

# ---- Steps for the overlord, and between them steps for everybody else
d.box(33, 1, 55, 43, 5, 58, "foundation")
d.box(33, 6, 55, 43, 6, 58, "paving_2")
for n, (z1, z2, top) in enumerate(((59, 61, 4), (62, 64, 2))):
    d.box(33, 1, z1, 39, top, z2, "foundation")
    d.box(33, top, z1, 39, top, z2, "paving")
    d.box(33, top, z2, 39, top, z2, "trim")
for i in range(6):
    d.box(40, 1, 59 + i, 43, 6 - i, 59 + i, "foundation")
    d.box(40, 6 - i, 59 + i, 43, 6 - i, 59 + i, stairs("trim", "north"))
for z, y in ((57, 7), (60, 5), (63, 3)):                             # Braziers up the side
    d.box(33, y, z, 34, y, z + 1, "trim")
    d.box(33, y + 1, z, 34, y + 1, z + 1, "trim_wall")
    d.box(33, y + 2, z, 34, y + 2, z + 1, "netherrack")
    d.box(33, y + 3, z, 34, y + 3, z + 1, "fire")

# ================================================================================================ The back of the throne

KX, KZ1, KZ2 = 24, 9, 27
d.box(KX, 0, KZ1, 43, 0, KZ2, "foundation")
d.box(KX, 1, KZ1, 43, R, KZ1, "wall")
d.box(KX, 1, KZ2, 43, R, KZ2, "wall")
for z in range(KZ1, KZ2 + 1):
    if math.hypot(KX - BACK[0], z - BACK[1]) > 8.2:
        d.box(KX, 1, z, KX, R, z, "wall")
    else:
        d.box(KX, 1, z, KX, 38, z, "wall")
        d.box(KX, 39, z, KX, R, z, "wall")
for level in (G, P, B, S, C):
    d.box(KX + 1, level, KZ1 + 1, 43, level, KZ2 - 1, "floor")
d.box(KX, R, KZ1, 43, R, KZ2, "flat_roof")

# ---- Behind: buttresses like ribs, standing in the moat, with windows between them
RIBS_N = (26, 32, 38)
for i, a in enumerate(RIBS_N):
    d.box(a, -3, 6, a + 1, 0, 8, "foundation")
    d.box(a, 1, 8, a + 1, 34, 8, "accent")
    d.box(a, 1, 7, a + 1, 20, 7, "accent")
    d.box(a, 1, 6, a + 1, 9, 6, "accent")
    for y, z in ((10, 6), (21, 7), (35, 8)):
        d.box(a, y, z, a + 1, y, z, stairs("trim", "south"))
    for y in (6, 15, 23, 32):
        d.box(a, y, 8, a + 1, y, 8, "trim")
    horn([(a + 0.5, 33, 8), (a + 0.5, 38, 4), (a + 0.5, 46, 5)], 1.25, 0.55, "trim", OLD, 0.85)
    for low, high in ((9, 12), (17, 20), (26, 30), (35, 38)):
        lancet("north", KZ1, a + (3 if i < 2 else 2), a + (4 if i < 2 else 3), low, high, teeth=low > 20)
for x in range(KX, 44):
    for y in (P, B, S, C):
        if not d.get(x, y, 8):
            d.set(x, y, 8, slab("trim", True))
    d.set(x, 0, 8, "foundation")
    if not d.get(x, 40, 8):
        d.set(x, 40, 8, stairs("trim", "south", True))
    d.set(x, 41, 8, "trim")
    if not d.get(x, 42, 8):
        d.set(x, 42, 8, "trim" if x % 3 else "trim_wall")
    if not d.get(x, 43, 8) and x % 3 == 1:
        d.set(x, 43, 8, stairs("trim", "east"))
    if not d.get(x, 43, 8) and x % 3 == 2:
        d.set(x, 43, 8, stairs("trim", "west"))

# ---- In front, above the garden: tall panels between ribs
for a in (25, 31, 37):
    d.box(a, 16 if a < 32 else 24, 28, a + 1, 37, 28, "accent")
    for y in (24, 32):
        d.box(a, y, 28, a + 1, y, 28, "trim")
    d.box(a, 38, 28, a + 1, 41, 29, "trim")
    d.box(a, 37, 29, a + 1, 37, 29, stairs("trim", "north", True))
for a in (28, 34):
    lancet("south", KZ2, a, a + 1, 26, 30)
    lancet("south", KZ2, a, a + 1, 34, 37, sill=True, teeth=True)
lancet("south", KZ2, 28, 29, 18, 21)
for x in range(KX, 44):
    for y, block in ((40, stairs("trim", "north", True)), (41, "trim")):
        if not d.get(x, y, 28):
            d.set(x, y, 28, block)
    if not d.get(x, 32, 28):
        d.set(x, 32, 28, slab("trim", True))
# The middle bay: a window as high as three storeys, over the door to the garden
for x in range(39, 44):
    d.box(x, 24, 28, x, 39, 28, "accent" if x == 39 else None)
    top = 37 + (x > 40) + (x > 42)
    if x > 39:
        d.box(x, 33, 27, x, top, 27, PANE)
        d.set(x, top + 1, 28, "trim")
        d.set(x, top, 28, stairs("trim", "west", True))
        d.box(x, 32, 27, x, 32, 28, "trim")
    d.set(x, 31, 28, "trim_wall" if x % 2 else BONE)

# ---- The crest
for x in range(KX, 44):
    u = 43.5 - x
    top = round(43 + 4.5 * max(0, 1 - u / 12) ** 0.8 + (1 if x % 4 in (0, 1) else 0))
    d.box(x, R + 1, 25, x, top, 27, "wall")
    d.box(x, R + 1, 28, x, top - 1, 28, "accent" if x % 4 in (0, 1) else None)
    d.box(x, top, 25, x, top, 27, "trim")
    if x % 4 == 0:
        for px in (x, x + 1):
            high = top + 3 + round(3 * abs(math.sin(x)))
            d.box(px, top + 1, 26, px, high if px == x else high - 1, 26, "trim")
        d.set(x, high + 1, 26, "trim_wall")
        d.set(x, high + 2, 26, "lightning_rod[facing=up]")
CREST = (43.5, 49.5, 26)
ring_ = 6.4
for x in range(36, 44):
    for y in range(42, 58):
        q = math.hypot(x - 43.5, y - 49.5)
        if q <= ring_:
            for z in (24, 25, 26, 27, 28):
                if q > 4.6 and (z in (25, 26, 27) or q > 5.4):
                    d.set(x, y, z, "trim")
                elif q <= 4.6:
                    d.blocks.pop((x, y, z), None)


def iris(x, y, z):
    across, up = abs(x - 43.5), y - 49.5
    if across < 1 and abs(up) < 3.4:
        return "black_stained_glass"
    q = math.hypot(across, up)
    return GLOW if q < 2.7 else "orange_stained_glass" if q < 3.6 else "red_stained_glass"


for x in range(37, 44):
    for y in range(44, 56):
        q = math.hypot(x - 43.5, y - 49.5)
        bulge = 0 if q > 4.6 else 1 if q > 3.3 else 2
        if q <= 4.7:
            d.set(x, y, 27 + bulge, iris(x, y, 0))
            d.set(x, y, 25 - bulge, "obsidian" if x == 43 and abs(y - 49.5) < 3.4 else iris(x, y, 0))
            if bulge == 2 and q > 2.4:
                d.set(x, y, 28, iris(x, y, 0))
                d.set(x, y, 24, iris(x, y, 0))
            if bulge == 1 and q > 3.9:
                d.set(x, y, 27, "red_stained_glass")
                d.set(x, y, 25, "red_stained_glass")
horn([(38.5, 49, 26), (24, 43, 26), (22, 56, 26), (31, 61, 26)], 2.5, 0.6, "trim", OLD, 0.9, (0.25, 0.42, 0.58))
horn([(41, 55, 26), (39, 58, 26), (41, 61, 26)], 1.3, 0.6, "trim")

# ================================================================================================ The other half
d.mirror("x")

# ================================================================================================ Tools for the rooms


def m(x):
    """The same place in the other half."""
    return 87 - x


def lay(x1, z1, x2, z2, level, block):
    d.box(x1, level, z1, x2, level, z2, block)


def wall(x1, z1, x2, z2, y1, y2, block):
    d.box(x1, y1, z1, x2, y2, z2, block)


def gate(x1, x2, z, floor, high):
    """A doorway for the overlord in a wall along x, with a frame and a point."""
    d.clear(x1, floor + 1, z, x2, floor + high, z)
    d.set(x1, floor + high, z, stairs("trim", "west", True))
    d.set(x2, floor + high, z, stairs("trim", "east", True))


def gate_z(x, z1, z2, floor, high):
    d.clear(x, floor + 1, z1, x, floor + high, z2)
    d.set(x, floor + high, z1, stairs("trim", "north", True))
    d.set(x, floor + high, z2, stairs("trim", "south", True))


def hatch(x, z, floor):
    """A doorway for servants: one wide, two high."""
    d.clear(x, floor + 1, z, x, floor + 2, z)


def hung(x, top, z, chain, light="soul_lantern"):
    """A light on a chain; `top` is the layer right under the ceiling."""
    for n in range(chain):
        d.set(x, top - n, z, "iron_chain[axis=y]")
    d.set(x, top - chain, z, light + "[hanging=true]" if light.endswith("lantern") else light)


def chandelier(x, top, z, chain, r=2):
    """A wheel of candles, or of bones."""
    for n in range(chain):
        d.set(x, top - n, z, "iron_chain[axis=y]")
    y = top - chain
    d.set(x, y, z, "bone_block[axis=y]")
    for dx, dz in SIDES.values():
        for n in range(1, r + 1):
            d.set(x + dx * n, y, z + dz * n, "bone_block[axis=" + ("x" if dx else "z") + "]" if n < r else "polished_blackstone")
        d.set(x + dx * r, y + 1, z + dz * r, "red_candle[candles=3,lit=true]")
        d.set(x + dx * r, y - 1, z + dz * r, "soul_lantern[hanging=true]")


def table(x1, z1, x2, z2, floor, top="crimson_slab[type=top]", leg="crimson_fence"):
    lay(x1, z1, x2, z2, floor + 1, top)
    for x in {x1, x2}:
        for z in {z1, z2}:
            if leg == "full":
                d.set(x, floor + 1, z, "crimson_planks")


def seat(x, z, floor, facing, material="crimson"):
    """A chair; whoever sits on it looks towards `facing`."""
    d.set(x, floor + 1, z, stairs(material, opposite(facing)))


def desk(x, z, floor, facing, busy=0):
    """A clerk's desk, two or three wide along x, the clerk looking towards `facing` (north or south)."""
    s = 1 if facing == "south" else -1
    d.box(x, floor + 1, z, x + 1, floor + 1, z, "polished_blackstone_slab[type=top]")
    d.set(x + 2, floor + 1, z, "barrel[facing=" + opposite(facing) + "]")
    seat(x + busy % 2, z - s, floor, facing)
    d.set(x + 2, floor + 2, z, ("candle[candles=2,lit=true]", "red_candle[candles=1,lit=true]", "potted_wither_rose", "decorated_pot")[busy % 4])
    d.set(x + 1 - busy % 2, floor + 2, z, ("stone_pressure_plate", "crimson_button[face=floor,facing=north]", "heavy_weighted_pressure_plate")[busy % 3])


def cage_bunk(x, z, floor, facing, high=2, made=True):
    """What demons call a bed: a cage two long, one above the other. The open side is towards `facing` (east or west)."""
    dx = SIDES[facing][0]
    for n in range(high):
        y = floor + 1 + 2 * n
        for i in (0, 1):
            d.set(x, y, z + i, "soul_soil" if n == 0 else "polished_blackstone_slab[type=top]")
            d.set(x, y + 1, z + i, "red_nether_brick_slab[type=bottom]" if n == 0 and i == 0 and made else None)


def coffin(x, z, floor, axis="z", lid=True):
    for i in range(3):
        px, pz = (x, z + i) if axis == "z" else (x + i, z)
        d.set(px, floor + 1, pz, "polished_blackstone" if i < 2 or lid else "crimson_slab[type=bottom]")
        if i < 2 and lid:
            d.set(px, floor + 2, pz, "polished_blackstone_slab[type=bottom]")
    d.set(*((x, floor + 2, z + 2) if axis == "z" else (x + 2, floor + 2, z)), "candle[candles=1,lit=true]" if lid else None)


def rack(x, y, z, facing, kind=0):
    """Weapons on a wall."""
    d.set(x, y, z, ("tripwire_hook[facing=%s]", "iron_bars", "lightning_rod[facing=up]", "end_rod[facing=up]")[kind % 4] % facing if kind % 4 == 0 else ("", "iron_bars", "lightning_rod[facing=up]", "iron_chain[axis=y]")[kind % 4])


def pillar(x, z, y1, y2, block="polished_basalt[axis=y]", foot="polished_blackstone", head="chiseled_nether_bricks"):
    d.box(x, y1, z, x, y2, z, block)
    d.set(x, y1, z, foot)
    d.set(x, y2, z, head)


def around(x1, z1, x2, z2, y, block, every=1):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                if (x + z) % every == 0:
                    d.set(x, y, z, block)


# ================================================================================================ Partitions

# The keep: a wide room in the middle and a narrow one on each side
for level, top in ((G, P), (P, B), (B, S), (S, C)):
    for x in (32, 55):
        wall(x, KZ1 + 1, x, KZ2 - 1, level + 1, top - 1, "polished_blackstone_bricks" if level != B else "red_nether_bricks")
for x in (34, 53):
    wall(x, KZ1 + 1, x, KZ2 - 1, C + 1, R - 1, "polished_blackstone_bricks")

# The aisles: a lobby in the middle of each, stairs to the south, low passages above
for k in (0, 1):
    f = m if k else lambda x: x
    x1, x2 = sorted((f(23), f(31)))
    d.clear(x1, P + 1, 28, x2, B - 1, 53)
    wall(x1, 45, x2, 45, P + 1, B - 1, "wall")
    wall(x1, 38, x2, 38, P + 1, B - 1, "wall")
    lay(x1, 46, x2, 53, M, "floor")
    if k:
        lay(x1, 28, x2, 37, M, "floor")
    # Lobby: from the hall to the arm
    gate_z(f(32), 39, 44, P, 7)
    gate_z(f(22), 39, 44, P, 7)
    hatch(f(30), 45, P)
    hatch(f(28), 38, P)
    d.flight(24 if not k else 64, G + 1, 46, "south", 6, 2, "polished_blackstone", "polished_blackstone")
    d.flight(f(26), P + 1, 51, "north", 5, 1, "crimson", None)
    d.flight(f(28), M + 1, 48, "south", 4, 1, "crimson", None)
    for z in range(46, 52):                                          # Railings
        if z < 52:
            d.set(f(25), P + 1, z, "crimson_fence")
    d.set(f(25), P + 1, 46, None)
    d.box(f(25), M + 1, 48, f(25), M + 1, 51, "crimson_fence")
    d.box(f(27), M + 1, 49, f(27), M + 1, 50, "crimson_fence")
    # The stair comes out on the terrace in a little hut
    for z in range(47, 54):
        d.box(f(27), B + 1, z, f(27), B + 3, z, "wall")
        d.box(f(29), B + 1, z, f(29), B + 3, z, "wall")
        d.set(f(28), B + 4, z, "roof")
        d.set(f(27), B + 4, z, stairs("roof", "east" if not k else "west"))
        d.set(f(29), B + 4, z, stairs("roof", "west" if not k else "east"))
    d.box(f(28), B + 1, 47, f(28), B + 3, 47, "wall")
    d.box(f(28), B + 1, 53, f(28), B + 3, 53, "wall")
    d.clear(f(27), B + 1, 52, f(27), B + 2, 52)
    d.clear(f(26), B + 1, 52, f(26), B + 3, 53)
    # From the terrace into the gallery of the hall
    for z in (34, 52):
        d.clear(f(31), B + 1, z, f(32), B + 2, z)
    # Ground: doors between aisle, arm, keep and court
    for z in (36, 37):
        hatch(f(22), z, G)
    for x in (28, 29):
        hatch(f(x), 27, G)
    d.box(f(27), 1, 54, f(28), 3, 54, None)
    d.clear(f(27), 1, 54, f(28), 3, 54)
    d.set(f(27), 3, 54, stairs("trim", "west" if not k else "east", True))
    d.set(f(28), 3, 54, stairs("trim", "east" if not k else "west", True))
    for x in (26, 29):
        d.box(f(x), 1, 55, f(x), 3, 55, "trim")
    d.box(f(26), 4, 55, f(29), 4, 55, "trim")
    d.box(f(27), 5, 55, f(28), 5, 55, slab("trim"))
    # Layer 6: robing room and pantry to the rooms behind
    hatch(f(28), 27, P)
    d.clear(f(29), P + 1, 27, f(29), P + 2, 27)
    # Arms to the front towers
    for level, high in ((G, 3), (P, 5), (B, 3)):
        d.clear(f(17), level + 1, 51, f(15), level + high, 53)
        for z in (51, 52, 53):
            lay(*sorted((f(15), f(17)))[:1], z, max(f(15), f(17)), z, level, "floor" if level < B else "paving")
    # From the terraces over the arms to those over the aisles there is no wall: one long walk
    d.clear(f(22), B + 1, 28, f(22), B + 1, 51)

# Behind the throne, into the war room, and above it from the bedchamber to the galleries
for x1, x2 in ((33, 35), (52, 54)):
    d.clear(x1, P + 1, 27, x2, P + 5, 27)
    d.clear(x1, B + 1, 27, x2 , B + 5, 27)
# Between the rooms of the keep
for x in (32, 55):
    for level, high in ((G, 3), (P, 6 if x < 40 else 4), (B, 5), (S, 6)):
        gate_z(x, 16, 19, level, high)
for x in (34, 53):
    gate_z(x, 16, 19, C, 6)
# The way out to the garden
d.clear(41, S + 1, 27, 46, S + 7, 28)
for x, s in ((41, "west"), (46, "east")):
    d.set(x, S + 7, 27, stairs("trim", s, True))
    d.box(x, S + 1, 27, x, S + 6, 27, "trim")

# ================================================================================================ The overlord's ramp, north-west tower

cx, cz = BACK
STOPS = [G, P, B, S, C]
for x in range(cx - 7, cx + 8):
    for z in range(cz - 7, cz + 8):
        q = math.hypot(x - cx, z - cz)
        if q > 7:
            continue
        for y in range(1, 38):
            d.blocks.pop((x, y, z), None)
        d.set(x, 0, z, "polished_blackstone")
        if q <= 1.5:
            d.box(x, 1, z, x, 37, z, lambda x, y, z: GLOW if y % 5 == 3 and q < 1.1 and q > 0 else "polished_basalt[axis=y]")
            continue
        turn = (math.atan2(z - cz, x - cx) / (2 * math.pi) - 0.045) % 1        # From the door in the east, by the south, round to it again
        for n, (low, high) in enumerate(zip(STOPS, STOPS[1:])):
            part = min(1, max(0, (turn - 0.0) / 0.91))
            half = round((low + (high - low) * part) * 2)
            if half % 2 == 0:
                d.set(x, half // 2, z, "polished_blackstone")
            else:
                d.set(x, half // 2 + 1, z, "polished_blackstone_slab[type=bottom]")
                d.set(x, half // 2, z, "polished_blackstone")
for level, high in ((G, 3), (P, 6), (B, 5), (S, 6), (C, 6)):
    d.clear(22, level + 1, 16, 24, level + high, 18)
    d.box(23, level, 15, 24, level, 19, "polished_blackstone")

# ================================================================================================ The staff tower, north-east

tx = m(cx)
WARREN = [G, P, M, B, 19, S, 28, C]
STARTS = [(68, 1), (73, -1), (69, 1), (72, -1), (69, 1), (72, -1), (68, 1)]
for level in WARREN[2:] + [37]:
    ring((tx, cz), -1, 7, level, level, "floor")
for low, high in zip(WARREN, WARREN[1:] + [38]):
    for z in (15, 18):
        for x in range(tx - 7, tx + 8):
            if math.hypot(x - tx, z - cz) <= 7:
                d.box(x, low + 1, z, x, high - 1, z, "nether_bricks")
    for z in (15, 18):
        for x in ((66,) if low != C else (66, 75)):
            hatch(x, z, low)
        d.clear(75, low + 1, z, 75, low + 2, z)
for low, high, (start, way) in zip(WARREN, WARREN[1:], STARTS):
    d.flight(start, low + 1, 16 if way > 0 else 17, "east" if way > 0 else "west", high - low, 1, "crimson", None)
for level in (G, P, M, B, S, C):
    for z in (16, 17):
        hatch(63, z, level)
        hatch(64, z, level)

# ================================================================================================ The throne hall

lay(33, 28, 54, 53, P, lambda x, y, z: "red_nether_bricks" if 41 <= x <= 46 else "gilded_blackstone" if x in (40, 47) else "chiseled_polished_blackstone" if x % 5 == 1 and z % 5 == 2 else DARK)
for f in (lambda x: x, m):                                           # Galleries on both sides and across the front
    d.box(f(33), B, 28, f(36), B, 53, "floor")
    d.box(f(37), B, 28, f(37), B, 49, "polished_blackstone_brick_slab[type=top]")
    d.box(f(36), B + 1, 28, f(36), B + 1, 49, "polished_blackstone_wall")
d.box(37, B, 50, 50, B, 53, "floor")
d.box(36, B + 1, 49, 51, B + 1, 49, "polished_blackstone_wall")
d.box(37, B, 49, 50, B, 49, "polished_blackstone_brick_slab[type=top]")
COLUMNS = (32, 37, 42, 47)
for f in (lambda x: x, m):
    for z in COLUMNS:
        for x, zz in ((36, z), (36, z + 1), (37, z), (37, z + 1)):
            d.box(f(x), P + 1, zz, f(x), B, zz, "polished_basalt[axis=y]")
            d.set(f(x), P + 1, zz, "chiseled_nether_bricks")
        # Ribs, from the columns to the spine
        for zz in (z, z + 1):
            for x, y1, y2 in ((36, 16, 18), (37, 17, 20), (38, 19, 21), (39, 20, 21), (40, 21, 22), (41, 21, 22), (42, 22, 22)):
                if zz == z or y1 > 18:
                    d.box(f(x), y1, zz, f(x), y2, zz, BONE if x < 39 else "bone_block[axis=x]")
        d.set(f(38), B - 2, z, "soul_wall_torch[facing=" + ("east" if f is not m else "west") + "]")
    for z in range(28, 54):                                          # The spine
        d.set(f(43), 22, z, "bone_block[axis=z]")
        if z % 5 in (2, 3):
            d.set(f(43), 21, z, "bone_block[axis=z]")
            d.set(f(43), 20, z, "smooth_quartz_stairs[facing=" + ("south" if z % 5 == 2 else "north") + ",half=top]")
for z in (40, 45):
    chandelier(43, 21, z, 3, 2)
# Lining of the long walls
for f in (lambda x: x, m):
    for z in range(28, 54):
        for y in range(P + 1, B):
            if d.get(f(32), y, z) == "wall":
                d.set(f(32), y, z, "polished_blackstone_bricks" if y < P + 3 else "red_nether_bricks")
    for z in (30, 35, 50):                                           # Watching faces in the wall
        d.set(f(33), 11, z, "wither_skeleton_wall_skull[facing=" + ("east" if f is not m else "west") + "]")
    for z in (47, 50):                                               # Benches for those who may sit
        d.box(f(33), P + 1, z, f(33), P + 1, z + 1, stairs("polished_blackstone", "west" if f is not m else "east"))

# ---- The dais and the throne
for n, (x1, z2) in enumerate(((38, 39), (39, 38), (40, 37))):
    d.box(x1, P + 1 + n, 28, m(x1), P + 1 + n, z2, "polished_blackstone_bricks")
    d.box(x1, P + 1 + n, z2, m(x1), P + 1 + n, z2, "gilded_blackstone")
    d.box(42, P + 1 + n, z2 + 0, 45, P + 1 + n, z2, stairs("polished_blackstone_brick", "north"))
top = P + 3
d.box(40, top + 1, 28, 47, top + 3, 33, "polished_blackstone")       # The block of the seat, the size of a kitchen
d.box(42, top + 3, 30, 45, top + 3, 33, "nether_wart_block")
d.box(40, top + 1, 34, 47, top + 1, 34, stairs("polished_blackstone", "north"))
for x in (40, 47):
    d.box(x, top + 4, 29, x, top + 5, 33, "polished_blackstone")
    d.set(x, top + 6, 33, "wither_skeleton_skull[rotation=0]")
    d.box(x, top + 6, 29, x, top + 6, 32, "polished_blackstone_slab[type=bottom]")
    d.set(x, top + 5, 34, "gold_block")
    d.set(x, top + 4, 34, "polished_blackstone_stairs[facing=north,half=top]")
for x in range(40, 48):                                              # The back of it, with horns of its own
    u = abs(x - 43.5)
    high = 21 - round(u * 0.9)
    d.box(x, top + 4, 28, x, high, 28, "polished_blackstone" if u > 2 else "nether_wart_block")
    d.set(x, high, 28, "gold_block" if u < 1 else "gilded_blackstone")
    if u < 3:
        d.box(x, top + 4, 29, x, high - 3, 29, "nether_wart_block" if u < 2 else "polished_blackstone")
for f in (lambda x: x, m):
    for x, y in ((39, 17), (39, 18), (38, 18), (38, 19), (37, 19), (37, 20), (37, 21)):
        d.set(f(x), y, 28, BONE if y < 21 else "end_rod[facing=up]")
d.set(43, 16, 30, GLOW)
d.set(44, 16, 30, GLOW)
# Servants' steps to dust it: hidden on the left, and beside them the door of the whisperer
d.box(39, top + 1, 31, 39, top + 1, 31, stairs("crimson", "south"))
d.box(39, top + 1, 32, 39, top + 1, 32, "crimson_planks")
d.set(39, top + 2, 32, stairs("crimson", "south"))
d.box(39, top + 1, 33, 39, top + 2, 33, "crimson_planks")
d.set(39, top + 3, 33, "crimson_slab[type=bottom]")
# Inside the block of the seat: a stool, an ear trumpet, and a ladder down to the money
d.clear(44, top + 1, 29, 46, top + 2, 32)
d.clear(47, top + 1, 30, 47, top + 2, 30)
d.set(46, top + 1, 32, stairs("crimson", "south"))
d.set(44, top + 2, 32, "candle[candles=1,lit=true]")
d.set(44, top + 1, 32, "barrel[facing=north]")
d.set(45, top + 2, 33, "hopper[facing=north]")
for y in range(1, top + 1):
    d.set(44, y, 28, "polished_blackstone_bricks")
    d.blocks.pop((44, y, 29), None)
    d.set(44, y, 29, "ladder[facing=south]")
    if y < P:
        for x, z in ((43, 29), (45, 29), (43, 28), (45, 28), (44, 30)):
            if y > 2 or x != 45:
                d.set(x, y, z, "polished_blackstone_bricks")
d.loot(46, top + 1, 29, "treasure", "south")

# The giant's door, folded back, and the queue
for f in (lambda x: x, m):
    d.box(f(38), P + 1, 52, f(38), P + 6, 53, "crimson_planks")
    d.box(f(39), P + 1, 53, f(39), P + 6, 53, "crimson_planks")
    d.set(f(39), P + 3, 52, "gold_block")
for z in (44, 46, 48):
    d.set(39, P + 1, z, "nether_brick_fence")
    d.set(48, P + 1, z, "nether_brick_fence")

# ================================================================================================ The treasury, under the throne

lay(33, 28, 54, 53, G, "polished_blackstone_bricks")
for f in (lambda x: x, m):
    for z in COLUMNS:
        d.box(f(36), 1, z, f(36), 5, z, "polished_basalt[axis=y]")
        d.set(f(36), 5, z, "chiseled_nether_bricks")
d.box(38, -4, 33, 49, 0, 48, "air")
d.box(38, -4, 33, 49, -4, 48, "gilded_blackstone")
for x in range(37, 51):
    for z in range(32, 50):
        if x in (37, 50) or z in (32, 49):
            d.box(x, -4, z, x, 0, z, "polished_blackstone_bricks")
            d.set(x, 1, z, "nether_brick_fence" if not (x in (43, 44) and z == 49) else None)
HEAPS = ((41.5, 38, 6.2, 3.4), (46, 44, 5.0, 3.0), (42, 45.5, 4.6, 2.6), (47, 36.5, 5.6, 2.8))
height_of = {}
for x in range(38, 50):
    for z in range(33, 49):
        h = max(t * (1 - math.hypot(x - a, z - b) / (t * 1.1)) for a, b, t, _ in HEAPS)
        h = max(0, round(h + rnd.random() * 0.8 - 0.4))
        if x in (43, 44) and z > 44:
            h = min(h, 48 - z)
        height_of[x, z] = h
        for y in range(h):
            last = y == h - 1
            pick = rnd.random()
            d.set(x, -3 + y, z, "yellow_terracotta" if not last else GOLD if pick < 0.13 else "gilded_blackstone" if pick < 0.2 else "honeycomb_block" if pick < 0.3 else "yellow_concrete")
        if h and rnd.random() < 0.2:
            d.set(x, -3 + h, z, "light_weighted_pressure_plate")
for x, z, what in ((40, 41, "bell[attachment=floor,facing=south]"), (46, 40, "lodestone"), (44, 38, "decorated_pot"), (48, 47, "lightning_rod[facing=up]"), (39, 47, "enchanting_table")):
    d.set(x, -3 + height_of[x, z], z, what)
for x in (43, 44):
    for i in range(4):
        d.clear(x, -3 + i + 1, 45 + i, x, 1, 45 + i)
        d.box(x, -3, 45 + i, x, -3 + i, 45 + i, "polished_blackstone_bricks")
        d.set(x, -3 + i, 45 + i, stairs("polished_blackstone_brick", "south"))
d.box(43, 0, 49, 44, 0, 49, "polished_blackstone_bricks")
# Behind the heap: how it is done
for x, y, z, what in ((53, 1, 52, "yellow_concrete_powder"), (54, 1, 52, "yellow_concrete_powder"), (54, 2, 52, "yellow_concrete_powder"), (54, 1, 51, "cauldron"), (54, 1, 50, "scaffolding[bottom=false,distance=0]"), (54, 2, 50, "scaffolding[bottom=false,distance=0]"),
                      (53, 1, 53, "barrel[facing=up]"), (54, 1, 53, "yellow_terracotta"), (54, 2, 53, "yellow_candle[candles=3]"), (52, 1, 53, "yellow_terracotta")):
    d.set(x, y, z, what)
# Strong boxes along the walls
for z in range(30, 51, 3):
    for x, s in ((33, "east"), (54, "west")):
        if z < 49 or x == 33:
            d.box(x, 1, z, x, 3, z + 1, lambda x, y, z: "polished_tuff" if (y + z) % 5 else "barrel[facing=" + s + "]")
            d.set(x, 4, z, "gilded_blackstone")
d.loot(33, 1, 53, "treasure", "north")
for x, z in ((40, 30), (47, 30), (40, 51), (47, 51)):
    hung(x, 5, z, 1, "lantern")
# The great round door, left open
for x in range(40, 48):
    for y in range(1, 6):
        q = math.hypot(x - 43.5, y - 2.6)
        d.set(x, y, 27, "cut_copper" if q > 2.6 else "air")
        if q <= 2.6:
            d.blocks.pop((x, y, 27), None)
d.box(40, 1, 24, 40, 4, 26, lambda x, y, z: "cut_copper" if (y + z) % 2 else "chiseled_copper")
d.set(41, 2, 25, "lever[face=wall,facing=east]")
d.box(43, 0, 27, 44, 0, 27, "cut_copper")

# ================================================================================================ Ground: the staff, and the public

# ---- In front of the vault: scales, a guard's desk, a turnstile
lay(33, 10, 54, 26, G, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "polished_blackstone_bricks")
for x in (37, 50):
    for z in (13, 22):
        pillar(x, z, 1, 5)
d.box(43, 1, 14, 44, 1, 14, "polished_blackstone")                   # The scales
d.box(43, 2, 14, 44, 2, 14, "polished_blackstone_wall")
for x in range(41, 47):
    d.set(x, 3, 14, "iron_chain[axis=x]" if x not in (41, 46) else "gilded_blackstone")
for x in (41, 46):
    d.set(x, 2, 14, "iron_chain[axis=y]")
    d.set(x, 1, 14, "light_weighted_pressure_plate" if x == 41 else "gilded_blackstone")
d.box(43, 3, 14, 44, 3, 14, "polished_blackstone")
for x in (38, 39, 48, 49):
    d.set(x, 1, 21, "nether_brick_fence")
d.box(47, 1, 24, 49, 1, 24, "polished_blackstone_slab[type=top]")
seat(48, 25, G, "north")
d.set(47, 2, 24, "candle[candles=2,lit=true]")
d.set(49, 2, 24, "stone_pressure_plate")
for x in (35, 52):
    d.box(x, 1, 10, x + (1 if x > 40 else -1), 2, 10, "barrel[facing=south]")
d.box(40, 1, 10, 47, 1, 10, stairs("polished_blackstone", "north"))
for x in (36, 43, 51):
    hung(x, 5, 18, 1, "lantern")
d.loot(33, 1, 25, "armory", "east")

# ---- Cellar, west of it: bottles for the overlord, a cask for the rest
lay(25, 10, 31, 26, G, "blackstone")
for z in range(10, 26, 2):
    if z not in (16, 18):
        for y in (1, 2, 3):
            d.set(25, y, z, "barrel[facing=east]")
            d.set(25, y, z + 1, "red_nether_bricks")
        d.set(25, 4, z, "polished_blackstone_slab[type=bottom]")
        d.set(25, 4, z + 1, "potted_crimson_fungus" if z % 4 else "decorated_pot")
for z in (11, 14, 22):                                               # Casks on their sides
    for x in (30, 31):
        d.box(x, 1, z, x, 2, z + 1, "stripped_crimson_hyphae[axis=x]")
    d.set(29, 1, z, "tripwire_hook[facing=west]")
    d.set(28, 1, z, "cauldron")
d.set(27, 1, 12, "crimson_fence")
d.set(27, 2, 12, "red_candle[candles=2,lit=true]")
d.loot(31, 1, 25, "kitchen", "west")
hung(28, 5, 13, 1)
hung(28, 5, 22, 1)

# ---- Kitchen, east: a pot for the overlord's soup, a pan for everyone else's
lay(56, 10, 62, 26, G, lambda x, y, z: "red_nether_bricks" if (x + z) % 2 else "polished_blackstone")
for x in range(56, 63):
    for y in range(1, 6):
        for z in (10,):
            if d.get(x, y, z) is None and x not in (57, 58) and y in (4, 5):
                d.set(x, y, z, "crimson_slab[type=bottom]" if y == 4 else None)
d.box(61, 1, 20, 62, 3, 25, "red_nether_bricks")                     # The range: embers behind bars
for z in (21, 24):
    d.set(62, 1, z, "magma_block")
    d.set(61, 1, z, "iron_bars")
    d.set(61, 2, z, "smoker[facing=west]")
d.box(61, 4, 20, 62, 5, 25, "polished_blackstone_bricks")
d.box(61, 3, 21, 61, 3, 24, "polished_blackstone_stairs[facing=east,half=top]")
for x in range(56, 60):                                              # The great pot, with a ladder for the cook
    for z in range(21, 25):
        edge = x in (56, 59) or z in (21, 24)
        corner = x in (56, 59) and z in (21, 24)
        d.set(x, 1, z, "magma_block" if not edge else "polished_blackstone_wall" if corner else None)
        d.set(x, 2, z, "polished_blackstone")
        d.set(x, 3, z, "polished_blackstone" if edge and not corner else "nether_wart_block" if not edge else "polished_blackstone_slab[type=bottom]")
d.set(58, 4, 23, "crimson_fence")
d.set(58, 5, 23, "crimson_fence")
d.set(57, 1, 25, "crimson_planks")
d.set(56, 1, 25, stairs("crimson", "east"))
d.set(57, 2, 25, "crimson_slab[type=bottom]")
d.box(58, 1, 13, 60, 1, 14, "polished_blackstone_slab[type=top]")   # Chopping
for x, z, what in ((58, 13, "crimson_fungus"), (59, 14, "heavy_weighted_pressure_plate"), (60, 13, "cake[bites=3]"), (59, 13, "stonecutter[facing=south]")):
    d.set(x, 2, z, what if "fungus" not in what else "potted_crimson_fungus")
for z, what in ((10, "barrel[facing=west]"), (11, "furnace[facing=west]"), (12, "furnace[facing=west]"), (13, "cauldron"), (14, "crafting_table")):
    d.set(62, 1, z, what)
    d.set(62, 3, z, "crimson_slab[type=top]")
    d.set(62, 4, z, "decorated_pot" if z % 2 else "potted_warped_fungus")
d.loot(56, 1, 19, "kitchen", "east")
hung(59, 5, 17, 1, "lantern")
hung(57, 5, 12, 1, "lantern")
for x in (56, 57, 58):                                               # Hams, probably
    d.set(x, 5, 26, "iron_chain[axis=y]")
    d.set(x, 4, 26, "nether_wart_block" if x % 2 else "bone_block[axis=y]")
# Back door for deliveries, over a plank bridge
for x, s in ((57, "left"), (58, "right")):
    d.clear(x, 1, 9, x, 2, 9)
    d.door(x, 1, 9, "south", hinge=s)
    d.set(x, 3, 9, "trim")
d.box(56, 0, 3, 59, 0, 8, lambda x, y, z: "wood" if 56 < x < 59 else "foundation")
d.box(57, -1, 3, 58, -1, 7, log("wood_beam", "z"))
for z in range(3, 9, 2):
    for x in (56, 59):
        d.set(x, 1, z, "wood_fence")
for x in (56, 59):
    d.set(x, 1, 2, "trim")
    d.set(x, 2, 2, "soul_lantern")
d.clear(57, 1, 2, 58, 3, 2)
for x, z in ((61, 1), (62, 1), (62, 0)):
    d.set(x, 1, z, "polished_basalt[axis=y]")
d.set(61, 2, 1, "decorated_pot")
d.set(54, 1, 1, "cauldron")

# ---- Staff canteen, under the west aisle
lay(23, 28, 31, 53, G, lambda x, y, z: "warped_planks" if z % 4 < 2 else "floor")
for z in (30, 33):
    d.box(24, 1, z, 26, 1, z, "crimson_slab[type=top]")
    for x in (24, 26):
        seat(x, z - 1, G, "south")
        if z < 33 or x == 24:
            seat(x, z + 1, G, "north")
    d.set(25, 2, z, "red_candle[candles=1,lit=true]")
    d.set(26, 2, z, "stone_pressure_plate")
d.box(24, 1, 40, 26, 1, 42, "crimson_slab[type=top]")
for x, z, s in ((25, 39, "south"), (25, 43, "north"), (27, 41, "west"), (27, 40, "west")):
    seat(x, z, G, s)
d.set(25, 2, 41, "skeleton_skull[rotation=5]")                       # Still waiting for his break to end
d.set(24, 2, 40, "heavy_weighted_pressure_plate")
d.box(31, 1, 29, 31, 1, 35, "polished_blackstone")                   # The counter and what they call coffee
for z, what in ((29, "cauldron"), (30, "brewing_stand"), (31, "brewing_stand"), (32, "flower_pot"), (34, "soul_lantern"), (35, "cake[bites=5]")):
    d.set(31, 2, z, what)
d.set(31, 1, 29, "soul_soil")
d.box(31, 4, 29, 31, 4, 33, "crimson_slab[type=bottom]")
for z in range(38, 45):                                              # Lockers, all alike but one
    d.box(31, 1, z, 31, 3, z, "polished_basalt[axis=y]" if z % 2 else "barrel[facing=west]")
d.set(31, 2, 42, "chiseled_nether_bricks")
d.set(30, 1, 45, "composter")
d.box(30, 1, 50, 30, 2, 50, "crimson_fence")
d.loot(31, 1, 46, "home", "west")
d.set(23, 3, 40, "warped_wall_sign[facing=east]")
d.set(23, 3, 41, "crimson_wall_sign[facing=east]")
d.set(23, 2, 41, "warped_wall_sign[facing=east]")
for z in (31, 41, 49):
    d.set(28, 5, z, LAMP)
    d.set(27, 5, z, LAMP) if z == 41 else None

# ---- Barracks and armoury in the west arm
lay(11, 24, 21, 51, G, "polished_blackstone_bricks")
for z in range(39, 51, 3):                                           # Cages to sleep in, on both sides of a gangway
    for x, s in ((12, "east"), (20, "west")):
        if x == 20 and z < 40:
            continue
        out = 1 if x == 20 else -1
        cage_bunk(x, z, G, s)
        d.box(x + out, 1, z, x + out, 4, z + 1, "iron_bars")
        d.box(x, 1, z + 2, x, 4, z + 2, "iron_bars")
        d.set(x - out, 1, z + 2, "barrel[facing=up]")
        if (z + x) % 2:
            d.set(x - out, 2, z + 2, "skeleton_skull[rotation=%d]" % (z % 16))
for z in (42, 48):
    d.box(16, 1, z, 16, 1, z + 1, "crimson_slab[type=top]")
    seat(15, z, G, "east")
    seat(17, z + 1, G, "west")
    d.set(16, 2, z, "stone_pressure_plate")
wall(11, 34, 21, 34, 1, 5, "polished_blackstone_bricks")             # The armoury has bars
for x in range(13, 20):
    d.box(x, 1, 34, x, 4, 34, "iron_bars")
d.clear(16, 1, 34, 16, 2, 34)
d.set(16, 3, 34, "polished_blackstone")
for z in range(25, 34, 2):
    for x, s in ((11, "east"), (21, "west")):
        d.set(x, 1, z, "polished_blackstone_slab[type=bottom]" if z % 4 == 1 else "barrel[facing=%s]" % s)
        d.set(x, 2, z, "lightning_rod[facing=up]" if z % 4 == 1 else "iron_chain[axis=y]")
        d.set(x, 3, z, "lightning_rod[facing=up]" if z % 4 == 1 else "tripwire_hook[facing=%s]" % s)
d.set(14, 1, 28, "smithing_table")
d.set(15, 1, 28, "damaged_anvil[facing=west]")
d.set(17, 1, 28, "grindstone[face=floor,facing=north]")
d.set(18, 1, 28, "smithing_table")
d.box(14, 1, 31, 14, 2, 31, "target")
d.loot(12, 1, 33, "armory", "north")
d.loot(20, 1, 33, "armory", "north")
for z in (27, 32, 40, 47):
    d.set(16, 5, z, LAMP)

# ---- Guard room, south-west tower
fx, fz = FRONT
lay(12, 56, 20, 64, G, lambda x, y, z: "polished_blackstone" if math.hypot(x - fx, z - fz) < 3 else None)
for x, z in ((15, 60), (16, 60), (17, 60), (16, 59), (16, 61)):
    d.set(x, 1, z, "polished_blackstone_slab[type=top]")
for x, z, s in ((13, 60, "east"), (19, 60, "west"), (16, 57, "south"), (16, 63, "north")):
    seat(x, z, G, s)
for x, z, what in ((15, 60, "stone_pressure_plate"), (17, 60, "light_weighted_pressure_plate"), (16, 60, "red_candle[candles=4,lit=true]"), (16, 61, "heavy_weighted_pressure_plate")):
    d.set(x, 2, z, what)
for x, z in ((11, 57), (10, 59), (10, 61), (11, 63), (21, 57), (22, 61)):
    d.set(x, 1, z, "barrel[facing=up]" if z % 4 == 1 else "polished_blackstone_wall")
    d.set(x, 2, z, "lightning_rod[facing=up]")
d.box(13, 1, 66, 14, 1, 66, "barrel[facing=north]")
d.set(18, 1, 66, "soul_campfire[facing=north,lit=true]")
d.loot(19, 1, 65, "armory", "north")
hung(16, 5, 60, 0)

# ---- Petitions, under the east aisle: a long queue for one window out of three
lay(56, 28, 64, 53, G, lambda x, y, z: "polished_blackstone" if z > 36 else "floor")
wall(56, 35, 64, 35, 1, 5, "polished_blackstone_bricks")
for n, x in enumerate((57, 60, 63)):
    d.box(x - 1, 1, 35, x, 1, 35, "polished_blackstone")
    d.box(x - 1, 2, 35, x, 3, 35, "iron_bars" if n != 1 else None)
    if n == 1:
        d.clear(x - 1, 2, 35, x, 3, 35)
        d.set(x, 2, 35, "bell[attachment=floor,facing=north]")
        d.set(x - 1, 2, 35, "stone_pressure_plate")
    d.set(x, 4, 36, LAMP if n != 1 else "redstone_lamp")
hatch(64, 35, G)
for z, (x1, x2) in ((38, (57, 62)), (40, (56, 61)), (42, (57, 62)), (44, (56, 61))):
    d.box(x1, 1, z, x2, 1, z, "nether_brick_fence")
d.set(58, 1, 41, "skeleton_skull[rotation=8]")                       # Next, please
for z in (47, 49, 51):
    d.set(56, 1, z, stairs("crimson", "west"))
d.set(56, 1, 48, "skeleton_skull[rotation=4]")
d.set(56, 1, 50, "potted_dead_bush")
d.box(61, 1, 52, 61, 2, 52, "polished_blackstone")                   # Take a number
d.set(61, 3, 52, "crimson_button[face=floor,facing=north]")
d.set(56, 3, 44, "crimson_wall_sign[facing=east]")
d.set(56, 3, 45, "warped_wall_sign[facing=east]")
# Behind the window: a tray, a chute, a furnace. That is the procedure
seat(59, 33, G, "south")
d.set(58, 1, 33, "hopper[facing=west]")
d.set(57, 1, 33, "copper_block")
d.set(56, 1, 33, "copper_block")
d.set(56, 1, 32, "copper_block")
d.box(56, 1, 29, 58, 4, 31, "red_nether_bricks")
d.set(57, 1, 31, "iron_bars")
d.set(57, 2, 31, "iron_bars")
d.set(57, 1, 30, "soul_soil")
d.set(57, 2, 30, "soul_fire")
d.set(57, 3, 30, "air")
desk(61, 31, G, "south", 1)
d.set(61, 1, 28, "barrel[facing=south]")
d.set(62, 1, 28, "barrel[facing=south]")
d.box(61, 2, 28, 62, 2, 28, "decorated_pot")
for z in (31, 39, 43, 50):
    d.set(60, 5, z, LAMP)

# ---- Registry, in the east arm: everything ever refused
lay(66, 24, 76, 51, G, lambda x, y, z: "polished_blackstone_bricks" if x == 71 else "floor")
for z in range(25, 36, 2):
    for x1, x2 in ((66, 69), (73, 76)):
        if z == 29 and x1 == 66:
            continue
        d.box(x1, 1, z, x2, 4, z, lambda x, y, z: "barrel[facing=south]" if (x * 7 + y * 3 + z) % 4 else "chiseled_polished_blackstone")
d.box(66, 1, 29, 67, 1, 29, "crimson_slab[type=top]")
d.box(69, 1, 29, 69, 3, 29, "ladder[facing=south]")
d.box(69, 1, 28, 69, 4, 28, "crimson_planks")
for n, (x, z) in enumerate(((67, 41), (73, 41), (67, 45), (73, 45), (73, 49))):
    desk(x, z, G, "south", n)
d.set(68, 2, 45, "skeleton_skull[rotation=2]")
wall(66, 37, 76, 37, 1, 1, "polished_blackstone")
d.clear(70, 1, 37, 72, 1, 37)
d.clear(66, 1, 37, 66, 1, 37)
d.box(66, 1, 49, 68, 3, 49, "chiseled_polished_blackstone")          # Pigeonholes
d.box(66, 2, 49, 68, 2, 49, "barrel[facing=south]")
d.loot(76, 1, 38, "office", "west")
d.loot(76, 1, 24, "books", "south") if d.get(76, 1, 24) is None else None
for z in (28, 33, 42, 48):
    d.set(71, 5, z, LAMP)

# ---- Waiting room, south-east tower
wx = m(fx)
lay(67, 56, 75, 64, G, lambda x, y, z: "red_nether_bricks" if math.hypot(x - wx, z - fz) < 3.2 else None)
for angle in range(0, 360, 24):
    x, z = round(wx + 5.6 * math.cos(math.radians(angle))), round(fz + 5.6 * math.sin(math.radians(angle)))
    if z > 55:
        s = ("east" if x > wx else "west") if abs(x - wx) > abs(z - fz) else ("south" if z > fz else "north")
        d.set(x, 1, z, stairs("crimson", s))
        if angle in (48, 192):
            d.set(x, 1, z, "crimson_slab[type=bottom]")
d.set(66, 1, 57, "skeleton_skull[rotation=6]")
d.set(76, 1, 63, "potted_dead_bush")
d.box(wx, 1, fz, wx, 1, fz, "polished_blackstone")
d.set(wx, 2, fz, "potted_wither_rose")
for x, z in ((wx - 1, fz), (wx + 1, fz)):
    d.set(x, 1, z, "stone_pressure_plate")
hung(wx, 5, fz + 2, 0)

# ================================================================================================ Layer 6

# ---- War room: the world above, to be conquered next quarter
lay(33, 10, 54, 26, P, lambda x, y, z: "polished_blackstone" if x in (34, 53) or z in (11, 25) else "red_nether_bricks")
d.box(36, P + 1, 13, 51, P + 1, 23, "polished_blackstone")


def country(x, z):
    """Height and colour of the map: an island continent with a snowy range, a desert and a river."""
    u, v = (x - 43.6) / 6.6, (z - 18) / 4.3
    coast = math.hypot(u, v) + 0.16 * math.sin(3.1 * x) + 0.14 * math.sin(2.3 * z + x)
    if coast > 0.98:
        return 0, "blue_concrete" if coast > 1.2 else "light_blue_concrete"
    ridge = abs((x - 44) * 0.55 + (z - 17)) + abs(x - 45) * 0.18
    if ridge < 0.7:
        return 2, "snow_block"
    if ridge < 1.6:
        return 1, "stone"
    if x > 47:
        return 0, "smooth_sandstone"
    if x in (40,) and z > 16:
        return 0, "light_blue_concrete"
    return 0, "green_concrete" if (x * 5 + z * 3) % 7 < 3 else "lime_concrete"


for x in range(37, 51):
    for z in range(14, 23):
        high, what = country(x, z)
        d.set(x, P + 1, z, what if high == 0 else "stone")
        for up in range(high):
            d.set(x, P + 2 + up, z, what if up == high - 1 else "stone")
for x, z, what in ((39, 17, "red_candle[candles=3,lit=true]"), (41, 19, "stone_brick_wall"), (42, 20, "red_candle[candles=1,lit=true]"), (48, 19, "sandstone_wall"), (49, 18, "red_candle[candles=2,lit=true]"),
                   (38, 21, "lightning_rod[facing=up]"), (50, 14, "end_rod[facing=up]"), (39, 19, "crimson_button[face=floor,facing=north]"), (37, 15, "wither_skeleton_skull[rotation=10]")):
    if d.get(x, P + 2, z) is None:
        d.set(x, P + 2, z, what)
for x in range(37, 51, 3):                                           # Steps for generals of ordinary size
    d.set(x, P + 1, 24, "polished_blackstone_slab[type=bottom]")
    d.set(x + 1, P + 1, 24, "polished_blackstone_slab[type=bottom]")
d.box(41, P + 1, 10, 46, P + 2, 11, "polished_blackstone")           # The overlord's chair, back to the window
d.box(41, P + 3, 10, 46, P + 5, 10, "polished_blackstone")
d.box(42, P + 2, 11, 45, P + 2, 11, "nether_wart_block")
d.box(42, P + 3, 10, 45, P + 4, 10, "nether_wart_block")
for x in (41, 46):
    d.set(x, P + 6, 10, BONE)
    d.set(x, P + 7, 10, "end_rod[facing=up]")
    d.set(x, P + 3, 11, "gilded_blackstone")
for x, s in ((33, "east"), (54, "west")):                            # Plans, and what became of them
    for z in (11, 12, 13, 22, 23, 24):
        d.box(x, P + 1, z, x, P + 4, z, lambda x, y, z: "barrel[facing=%s]" % s if (y + z) % 3 else "chiseled_polished_blackstone")
d.set(35, P + 1, 11, "composter")
d.set(52, P + 1, 11, "lectern[facing=west]")
chandelier(39, 14, 18, 3)
chandelier(48, 14, 18, 3)
d.loot(54, P + 1, 25, "armory", "west")
for f in (lambda x: x, m):
    d.box(f(37), P + 1, 26, f(37), B - 1, 26, "polished_basalt[axis=y]")

# ---- Antechamber: where one waits for the overlord to come down
lay(25, 10, 31, 26, P, lambda x, y, z: "red_nether_bricks" if 15 <= z <= 19 else "polished_blackstone")
for z in (11, 23):
    d.box(26, P + 1, z, 27, P + 1, z + 1, "polished_blackstone")     # Two former ministers, kept for reference
    d.box(26, P + 2, z, 27, P + 2, z, "polished_basalt[axis=y]")
    d.box(26, P + 3, z, 27, P + 4, z, "smooth_basalt")
    d.set(26, P + 5, z, "wither_skeleton_skull[rotation=0]")
    d.set(27, P + 5, z, "wither_skeleton_skull[rotation=15]")
for z in (12, 13, 21, 22):
    d.set(31, P + 1, z, stairs("crimson", "east"))
d.set(31, P + 1, 11, "potted_wither_rose")
chandelier(28, 14, 17, 2, 1)

# ---- Behind the war room, east: clerks below, a passage above
lay(56, 10, 62, 26, M, "floor")
desk(57, 12, P, "south", 2)
desk(57, 22, P, "north", 0)
d.box(56, P + 1, 25, 56, P + 3, 26, "barrel[facing=east]")
d.box(62, P + 1, 10, 62, P + 3, 12, "barrel[facing=west]")
d.set(60, P + 4, 18, LAMP)
d.set(60, P + 4, 12, LAMP)
wall(59, 18, 59, 26, M + 1, B - 1, "polished_blackstone_bricks")
hatch(59, 19, M)
hatch(60, 27, M)
for z in (13, 21):
    d.set(55, M + 2, z, "iron_bars")                                 # They hear everything
for x, z in ((56, 11), (56, 12), (56, 24), (56, 25)):
    d.set(x, M + 1, z, "polished_blackstone_slab[type=bottom]")
d.set(57, M + 1, 24, "barrel[facing=up]")
d.set(57, M + 2, 24, "candle[candles=1,lit=true]")
d.set(56, M + 1, 22, "skeleton_skull[rotation=12]")
d.set(60, M + 1, 11, "cauldron")

# ---- The robing room, west of the throne
lay(23, 28, 31, 37, P, "red_nether_bricks")
for z in range(29, 37, 2):
    d.set(23, P + 1, z, "polished_blackstone")
    d.set(23, P + 4, z, "crimson_planks")
    d.set(24, P + 4, z, "black_wall_banner[facing=east]" if z % 4 == 1 else "red_wall_banner[facing=east]")
d.box(26, P + 1, 32, 27, P + 1, 33, "polished_blackstone_slab[type=top]")
d.set(26, P + 2, 32, "wither_skeleton_skull[rotation=3]")
d.set(27, P + 2, 33, "red_candle[candles=2,lit=true]")
d.box(31, P + 1, 31, 31, P + 5, 34, "tinted_glass")
d.box(31, P + 1, 30, 31, P + 6, 30, "gilded_blackstone")
d.box(31, P + 1, 35, 31, P + 6, 35, "gilded_blackstone")
d.box(31, P + 6, 31, 31, P + 6, 34, "gilded_blackstone")
chandelier(27, 14, 33, 2, 1)

# ---- The pantry, east: dishes go out as large as cartwheels
lay(56, 28, 64, 37, P, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "red_nether_bricks")
d.box(56, P + 1, 30, 56, P + 1, 35, "polished_blackstone")
for z, what in ((30, "cauldron"), (31, "heavy_weighted_pressure_plate"), (32, "heavy_weighted_pressure_plate"), (33, "brewing_stand"), (35, "decorated_pot")):
    d.set(56, P + 2, z, what)
d.box(60, P + 1, 31, 61, P + 1, 34, "polished_blackstone_slab[type=top]")
for z, what in ((31, "cake[bites=0]"), (32, "stone_pressure_plate"), (33, "potted_crimson_fungus"), (34, "red_candle[candles=3,lit=true]")):
    d.set(60, P + 2, z, what)
d.box(64, P + 1, 29, 64, P + 2, 32, "barrel[facing=west]")
d.loot(64, P + 1, 34, "kitchen", "west")
d.set(60, P + 4, 30, LAMP)
d.set(60, P + 4, 36, LAMP)
# Up there: linen, and a hole to listen through
for z in (30, 33, 36):
    d.box(64, M + 1, z, 64, M + 2, z, "barrel[facing=west]")
    d.set(55, M + 2, z, "iron_bars")
    d.set(56, M + 1, z, stairs("crimson", "east"))
d.box(61, M + 1, 34, 62, M + 1, 34, "white_terracotta")
d.box(61, M + 1, 31, 62, M + 2, 31, "white_terracotta")
d.loot(58, M + 1, 28, "home", "south")
d.set(59, M + 1, 36, "candle[candles=2,lit=true]")

# ---- South of the lobbies: cloaks (west) and trumpets (east); above them the smallest offices in the city
for f, k in ((lambda x: x, 0), (m, 1)):
    way = "west" if not k else "east"
    d.set(f(30), P + 1, 52, "barrel[facing=up]")
    d.set(f(31), P + 1, 52, "barrel[facing=up]")
    d.set(f(30), P + 2, 52, "soul_lantern")
    for z in (47, 49):
        d.set(f(31), P + 1, z, "polished_blackstone_wall" if not k else "note_block")
        d.set(f(31), P + 2, z, "polished_blackstone_wall" if not k else "lightning_rod[facing=up]")
        d.set(f(31), P + 3, z, "wither_skeleton_skull[rotation=4]" if not k else None)
    d.set(f(29), P + 4, 49, LAMP)
    d.set(f(31), M + 1, 47, "crimson_slab[type=top]")
    d.set(f(31), M + 2, 47, "candle[candles=1,lit=true]")
    d.set(f(30), M + 1, 47, stairs("crimson", opposite(way)))
    d.set(f(32), M + 2, 50, "iron_bars")
    d.set(f(22), M + 2, 50, "iron_bars")
    d.set(f(23), M + 1, 51, "polished_blackstone_slab[type=bottom]")
    d.set(f(23), M + 1, 52, "polished_blackstone_slab[type=bottom]")
    d.set(f(24), M + 1, 53, "barrel[facing=up]")
    d.loot(f(30), M + 1, 53, "books" if k else "office", "north")
# Lobbies
for f in (lambda x: x, m):
    lay(*sorted((f(23), f(31)))[:1], 39, max(f(23), f(31)), 44, P, lambda x, y, z: "polished_blackstone" if z in (39, 44) else "red_nether_bricks")
    hung(f(27), 14, 41, 3)
    hung(f(27), 14, 42, 3)
    for z in (39, 44):
        d.set(f(26), P + 1, z, "polished_blackstone")
        d.set(f(26), P + 2, z, "wither_skeleton_skull[rotation=%d]" % (0 if z < 41 else 8))

# ---- The trophy gallery, west arm: souvenirs of the world above
lay(11, 24, 21, 51, P, lambda x, y, z: "polished_blackstone" if x in (12, 20) or z % 9 == 0 else "floor")


def case(x1, z1, x2, z2, high):
    """A glass case on a plinth."""
    d.box(x1, P + 1, z1, x2, P + 1, z2, "polished_blackstone_bricks")
    for x in (x1, x2):
        for z in (z1, z2):
            d.box(x, P + 2, z, x, P + high, z, "polished_blackstone_wall")
    for y in range(P + 2, P + high):
        for x in range(x1 + 1, x2):
            d.set(x, y, z1, "glass")
            d.set(x, y, z2, "glass")
        for z in range(z1 + 1, z2):
            d.set(x1, y, z, "glass")
            d.set(x2, y, z, "glass")
    d.box(x1 + 1, P + high, z1 + 1, x2 - 1, P + high, z2 - 1, "glass")
    around(x1, z1, x2, z2, P + high, "polished_blackstone_slab[type=bottom]")


# A dwelling, complete, with its inhabitants' geraniums
case(13, 26, 19, 32, 8)
d.box(14, P + 1, 27, 18, P + 1, 31, "grass_block")
d.box(14, P + 2, 27, 17, P + 4, 30, None)
d.walls(14, P + 2, 27, 17, P + 4, 30, "cobblestone")
d.walls(14, P + 3, 27, 17, P + 4, 30, "white_terracotta")
for x in (14, 17):
    for z in (27, 30):
        d.box(x, P + 2, z, x, P + 4, z, "oak_log[axis=y]")
for i in range(2):
    d.box(14, P + 5 + i, 27 + i, 17, P + 5 + i, 27 + i, stairs("oak", "south"))
    d.box(14, P + 5 + i, 30 - i, 17, P + 5 + i, 30 - i, stairs("oak", "north"))
d.box(14, P + 5, 28, 14, P + 5, 29, "white_terracotta")
d.box(17, P + 5, 28, 17, P + 5, 29, "white_terracotta")
d.door(16, P + 2, 30, "north", material="oak")
d.set(17, P + 3, 29, "glass_pane")
d.set(18, P + 2, 29, "poppy")
d.set(18, P + 2, 28, "oak_fence")
d.set(15, P + 2, 31, "dandelion")
d.set(14, P + 2, 31, "poppy")
# A tree
case(14, 35, 18, 39, 8)
d.box(15, P + 1, 36, 17, P + 1, 38, "grass_block")
d.box(16, P + 2, 37, 16, P + 5, 37, "oak_log[axis=y]")
for x in range(15, 18):
    for z in range(36, 39):
        for y in (P + 5, P + 6, P + 7):
            if d.get(x, y, z) is None and not (y == P + 7 and (x != 16 and z != 37)):
                d.set(x, y, z, "oak_leaves[persistent=true]")
d.set(15, P + 2, 36, "oak_sapling")
# A fishing boat, hung from the ceiling, sail and all
for z in range(43, 50):
    wide = 0 if z in (43, 49) else 1
    for x in range(16 - wide, 17 + wide):
        d.set(x, P + 4 + (z in (43, 49)), z, "spruce_planks" if x == 16 or wide == 0 else stairs("spruce", "east" if x < 16 else "west", True))
    if wide:
        d.set(15, P + 5, z, "spruce_trapdoor[facing=west,half=bottom,open=true]")
        d.set(17, P + 5, z, "spruce_trapdoor[facing=east,half=bottom,open=true]")
d.box(16, P + 5, 46, 16, P + 8, 46, "spruce_fence")
for z in (44, 45):
    d.box(16, P + 6, z, 16, P + 7, z, "white_terracotta")
for z in (44, 48):
    d.box(16, P + 5, z, 16, P + 8, z, "iron_chain[axis=y]")
# Along the walls: heads of state
for z, what in ((25, "bell[attachment=floor,facing=west]"), (31, "carved_pumpkin[facing=east]"), (36, "anvil[facing=north]"), (41, "lightning_rod[facing=up]"), (46, "jukebox"), (50, "decorated_pot")):
    d.set(11, P + 1, z, "polished_blackstone_bricks")
    d.set(11, P + 2, z, what)
for z, what in ((25, "zombie_head[rotation=4]"), (28, "creeper_head[rotation=4]"), (31, "piglin_head[rotation=5]"), (34, "potted_oak_sapling"), (47, "player_head[rotation=4]"), (50, "sea_lantern")):
    d.set(21, P + 1, z, "polished_blackstone_bricks")
    d.set(21, P + 2, z, what)
for z in (34, 41, 50):
    chandelier(16, 14, z, 1, 1)
d.loot(21, P + 1, 49, "treasure", "west")

# ---- At its end, the skull of something that disagreed
d.box(14, P + 1, 58, 18, P + 1, 63, "polished_blackstone")
d.box(14, P + 2, 58, 18, P + 5, 61, "bone_block[axis=y]")
d.box(15, P + 2, 62, 17, P + 3, 64, "bone_block[axis=z]")
d.box(15, P + 4, 62, 17, P + 4, 62, "smooth_quartz_stairs[facing=north,half=bottom]")
for x in (15, 17):
    d.set(x, P + 5, 61, GLOW)                                        # A light left on inside
    d.set(x, P + 3, 64, "obsidian")
    d.set(x, P + 2, 65, "end_rod[facing=down]")
    d.set(x, P + 6, 60, "bone_block[axis=y]")
    d.set(x + (1 if x > 16 else -1), P + 7, 59, "bone_block[axis=z]")
    d.set(x + (1 if x > 16 else -1), P + 8, 58, "end_rod[facing=up]")
d.set(16, P + 2, 65, "polished_blackstone_wall")
d.set(16, P + 3, 65, "polished_blackstone_slab[type=bottom]")
for x in (14, 18):                                                    # Round the brow, hollow the cheeks
    for y, z in ((P + 5, 58), (P + 5, 59), (P + 5, 60), (P + 5, 61), (P + 4, 58), (P + 2, 61), (P + 2, 60)):
        d.blocks.pop((x, y, z), None)
    d.set(x, P + 5, 60, "smooth_quartz_stairs[facing=%s]" % ("east" if x < 16 else "west"))
    d.set(x, P + 5, 59, "smooth_quartz_stairs[facing=%s]" % ("east" if x < 16 else "west"))
skull = d.copy(13, P + 1, 58, 19, P + 8, 65)                         # It looks at whoever comes down the gallery
d.clear(13, P + 1, 58, 19, P + 8, 65)
d.paste(skull, 13, P + 1, 57, mirror="z")
for x, z in ((12, 57), (20, 57), (12, 64), (20, 64)):
    d.set(x, P + 1, z, "polished_blackstone_wall")
    d.set(x, P + 2, z, "soul_lantern")

# ---- The banquet hall, east arm
lay(66, 24, 76, 51, P, lambda x, y, z: "red_nether_bricks" if (x // 2 + z // 2) % 2 else "polished_blackstone")
d.box(70, P + 3, 31, 72, P + 3, 46, "crimson_slab[type=top]")
for z in (31, 36, 41, 46):
    for x in (70, 72):
        d.box(x, P + 1, z, x, P + 3, z, "stripped_crimson_stem[axis=y]")
for z in range(32, 46):
    what = {32: "heavy_weighted_pressure_plate", 34: "red_candle[candles=4,lit=true]", 35: "cake[bites=2]", 37: "potted_crimson_fungus", 38: "decorated_pot", 40: "red_candle[candles=3,lit=true]", 42: "skeleton_skull[rotation=7]", 44: "red_candle[candles=4,lit=true]"}.get(z)
    if what:
        d.set(71, P + 4, z, what)
    if z % 3 == 0:
        d.set(70, P + 4, z, "heavy_weighted_pressure_plate")
        d.set(72, P + 4, z + 1 if z < 45 else z, "heavy_weighted_pressure_plate")
for z in (33, 36, 39, 42, 45):                                       # High chairs for guests, with ladders
    for x, s in ((68, "west"), (74, "east")):
        if x == 68 and 39 <= z <= 44:
            continue
        d.box(x, P + 1, z, x, P + 2, z, "crimson_planks")
        d.set(x, P + 3, z, stairs("crimson", s))
        d.box(x, P + 1, z - 1, x, P + 2, z - 1, "ladder[facing=north]")
# The host's chair, and his cup
d.box(69, P + 1, 26, 73, P + 2, 28, "polished_blackstone")
d.box(70, P + 2, 27, 72, P + 2, 28, "nether_wart_block")
d.box(69, P + 3, 26, 73, P + 6, 26, "polished_blackstone")
d.box(70, P + 3, 26, 72, P + 5, 26, "nether_wart_block")
for x in (69, 73):
    d.set(x, P + 7, 26, BONE)
    d.set(x, P + 3, 28, "gilded_blackstone")
d.box(70, P + 4, 31, 70, P + 5, 31, "gold_block")
d.set(70, P + 5, 31, "cauldron")
# In the corner a table of ordinary size, for ambassadors
d.box(75, P + 1, 48, 75, P + 1, 49, "crimson_slab[type=top]")
seat(75, 47, P, "south")
seat(75, 50, P, "north")
d.set(75, P + 2, 48, "candle[candles=1,lit=true]")
for z in (30, 37, 44):
    chandelier(71, 14, z, 2, 2)
for z in (27, 32, 37, 42, 47):
    d.set(76, 12, z, "wither_skeleton_wall_skull[facing=west]")
d.loot(76, P + 1, 51, "kitchen", "west") if d.get(76, P, 51) else None

# ---- The smoking room at its end
for x in range(wx - 7, wx + 8):
    for z in range(fz - 7, fz + 8):
        if 5.4 < math.hypot(x - wx, z - fz) <= 7 and z < 66 and x > wx + 2 and abs(z - fz) > 1:
            d.set(x, P + 1, z, stairs("crimson", "east"))
d.box(wx - 1, P + 1, fz - 1, wx + 1, P + 1, fz + 1, "polished_blackstone")
d.set(wx, P + 1, fz, "netherrack")
d.set(wx, P + 2, fz, "soul_campfire[facing=north,lit=true]")
for dx, dz in SIDES.values():
    d.set(wx + dx, P + 2, fz + dz, "iron_bars")
d.box(65, P + 1, 59, 65, P + 1, 62, "polished_blackstone")
for z, what in ((59, "brewing_stand"), (60, "decorated_pot"), (62, "soul_lantern")):
    d.set(65, P + 2, z, what)
d.box(64, P + 1, 59, 64, P + 3, 61, "barrel[facing=east]")
for y in range(P + 5, B):
    d.set(wx, y, fz, "polished_basalt[axis=y]") if y > P + 6 else None

# ================================================================================================ Layer 15: where the overlord sleeps

lay(33, 10, 54, 26, B, lambda x, y, z: "red_nether_bricks" if 37 <= x <= 50 and 12 <= z <= 24 else "polished_blackstone")
d.box(39, B + 1, 11, 48, B + 1, 20, "polished_blackstone")           # A bed like a tomb
d.box(40, B + 2, 12, 47, B + 2, 20, "nether_wart_block")
d.box(39, B + 2, 14, 48, B + 2, 19, "red_nether_bricks")
d.box(39, B + 2, 14, 48, B + 2, 14, "chiseled_nether_bricks")
d.box(40, B + 3, 12, 42, B + 3, 13, "smooth_quartz_slab[type=bottom]")
d.box(45, B + 3, 12, 47, B + 3, 13, "smooth_quartz_slab[type=bottom]")
d.box(39, B + 1, 10, 48, B + 5, 10, lambda x, y, z: "polished_blackstone" if d.get(x, y, z) is None else None)
d.box(42, B + 5, 11, 45, B + 5, 11, "gilded_blackstone")
for x in (39, 48):
    for z in (11, 20):
        d.box(x, B + 1, z, x, B + 7, z, "polished_basalt[axis=y]")
    d.box(x, B + 7, 12, x, B + 7, 19, "crimson_planks")
    for z in (12, 13, 17, 18, 19):
        d.box(x, B + (5 if z % 2 else 4), z, x, B + 6, z, "iron_chain[axis=y]")
for z in (11, 20):
    d.box(40, B + 7, z, 47, B + 7, z, "crimson_planks")
d.box(42, B + 3, 16, 44, B + 5, 18, "white_concrete")               # Mr Weeps, who comes along on campaigns
d.set(42, B + 4, 19, None)
for x in (42, 44):
    d.set(x, B + 4, 18, "gray_concrete")
d.set(43, B + 3, 18, "red_concrete")
for x in (42, 44):
    d.set(x, B + 3, 19, "white_candle[candles=1]")
d.set(47, B + 3, 19, "crimson_slab[type=bottom]")
for x in (40, 45):                                                   # Slippers
    d.box(x, B + 1, 22, x + 1, B + 1, 24, "red_nether_brick_slab[type=bottom]")
    d.box(x, B + 1, 23, x + 1, B + 1, 23, stairs("red_nether_brick", "south"))
    d.box(x, B + 1, 24, x + 1, B + 1, 24, "red_nether_bricks")
    d.box(x, B + 2, 24, x + 1, B + 2, 24, "smooth_quartz_slab[type=bottom]")
d.box(50, B + 1, 11, 52, B + 2, 13, "crimson_planks")                # Bedside table: a night light, a mug, the list for tomorrow
d.box(50, B + 1, 14, 52, B + 1, 14, stairs("crimson", "north"))
d.set(51, B + 3, 12, "gilded_blackstone")
d.set(51, B + 4, 12, "soul_lantern")
d.set(50, B + 3, 13, "cauldron")
d.set(52, B + 3, 13, "stone_pressure_plate")
d.box(35, B + 1, 11, 37, B + 2, 12, "crimson_planks")
d.set(36, B + 3, 11, "bell[attachment=floor,facing=south]")
d.set(35, B + 3, 12, "red_candle[candles=2,lit=true]")
d.set(37, B + 1, 13, stairs("crimson", "north"))
d.set(49, B + 1, 17, stairs("crimson", "west"))                      # The maid's step
for f in (lambda x: x, m):                                           # Hearths on both sides of the way out
    d.box(f(38), B + 1, 25, f(41), B + 5, 26, "polished_blackstone_bricks")
    d.set(f(39), B + 1, 25, "soul_soil")
    d.set(f(40), B + 1, 25, "soul_soil")
    d.set(f(39), B + 2, 25, "soul_fire")
    d.set(f(40), B + 2, 25, "soul_fire")
    d.set(f(39), B + 3, 25, "polished_blackstone_stairs[facing=%s,half=top]" % ("west" if f is not m else "east"))
    d.set(f(40), B + 3, 25, "polished_blackstone_stairs[facing=%s,half=top]" % ("east" if f is not m else "west"))
d.box(42, B + 1, 26, 45, B + 5, 26, "gilded_blackstone")
d.box(42, B + 2, 26, 45, B + 4, 26, "tinted_glass")
d.loot(33, B + 1, 11, "treasure", "east")
for x in (36, 51):
    chandelier(x, 22, 21, 2, 1)

# ---- Dressing room
lay(25, 10, 31, 26, B, "floor")
for z in (11, 12, 13, 14, 21, 22, 23, 24):                           # Capes on a rail
    d.set(25, B + 6, z, "iron_chain[axis=z]")
    if z % 2:
        d.set(25, B + 5, z, "crimson_planks")
        d.set(26, B + 5, z, ("red_wall_banner", "black_wall_banner", "orange_wall_banner", "purple_wall_banner")[(z // 2) % 4] + "[facing=east]")
for z in (11, 13):                                                   # Boots, a metre and a half high
    d.box(30, B + 1, z, 31, B + 1, z, "polished_blackstone")
    d.set(31, B + 2, z, "polished_blackstone")
    d.set(30, B + 1, z, stairs("polished_blackstone", "east"))
    d.set(31, B + 3, z, "polished_blackstone_slab[type=bottom]")
d.box(31, B + 1, 22, 31, B + 5, 24, "tinted_glass")
for z in (21, 25):
    d.box(31, B + 1, z, 31, B + 6, z, "gilded_blackstone")
d.box(31, B + 6, 22, 31, B + 6, 24, "gilded_blackstone")
d.set(28, B + 1, 25, "grindstone[face=floor,facing=east]")           # For the horns
d.set(29, B + 1, 26, "barrel[facing=up]")
d.set(29, B + 2, 26, "honey_block")
d.box(27, B + 1, 10, 28, B + 1, 10, "polished_blackstone_bricks")
d.set(27, B + 2, 10, "wither_skeleton_skull[rotation=0]")
d.set(28, B + 2, 10, "gold_block")
d.loot(25, B + 1, 25, "home", "east")
chandelier(28, 22, 18, 2, 1)

# ---- Bath: lava at body temperature, with a duck
lay(56, 10, 62, 26, B, lambda x, y, z: "smooth_quartz" if (x + z) % 2 else "polished_blackstone")
d.box(56, B + 1, 10, 62, B + 1, 14, "smooth_quartz")
d.box(57, B + 1, 11, 61, B + 1, 13, "lava")
for x, z in ((56, 14), (62, 14)):
    d.set(x, B + 2, z, "gilded_blackstone")
d.box(58, B + 1, 15, 60, B + 1, 15, "smooth_quartz_stairs[facing=north]")
d.set(60, B + 1, 12, "yellow_concrete")
d.set(60, B + 2, 12, "yellow_concrete")
d.set(61, B + 2, 12, "orange_terracotta")
d.set(59, B + 1, 12, "yellow_terracotta")
d.set(56, B + 2, 11, "copper_block")
d.set(56, B + 3, 11, "copper_block")
d.set(57, B + 3, 11, "lightning_rod[facing=east]")
d.box(58, B + 1, 23, 60, B + 1, 25, "smooth_quartz")                 # The smaller throne
d.box(58, B + 2, 23, 60, B + 2, 25, "smooth_quartz_slab[type=bottom]")
d.set(59, B + 1, 24, "black_concrete")
d.blocks.pop((59, B + 2, 24), None)
d.box(58, B + 2, 26, 60, B + 4, 26, "smooth_quartz")
d.set(60, B + 4, 25, "lever[face=wall,facing=north]")
d.box(56, B + 1, 24, 56, B + 1, 25, "barrel[facing=up]")
d.set(56, B + 2, 24, "white_candle[candles=2]")
d.box(62, B + 1, 20, 62, B + 3, 21, "crimson_planks")
d.set(61, B + 1, 21, "cauldron")
d.set(56, B + 1, 21, "polished_blackstone")
d.set(56, B + 2, 21, "cauldron")
d.set(59, 22, 18, "iron_chain[axis=y]")
d.set(59, 21, 18, "soul_lantern[hanging=true]")

# ---- The watch rooms: up a ladder into the ball that the claw holds
for tcx, west in ((fx, True), (wx, False)):
    ball(tcx, 27, fz, 4.15, "air")
    for at in [at for at, block in d.blocks.items() if block == "air" and at[1] > 0 and 21 < at[1] < 33]:
        del d.blocks[at]
    ring((tcx, fz), -1, 3.4, 24, 24, "polished_blackstone")
    for y in range(B + 1, 25):
        d.set(tcx, y, fz - 1, "polished_basalt[axis=y]" if y < 24 else "polished_blackstone")
        d.set(tcx, y, fz, "ladder[facing=south]")
    for y in (22, 23):
        for x in (tcx - 1, tcx + 1):
            d.box(x, y, fz, x, y, fz + 3, "polished_blackstone_bricks")
    d.clear(tcx, 22, fz + 1, tcx, 23, fz + 5)                        # A way out to the roof
    d.set(tcx + 2, 25, fz, stairs("crimson", "west"))
    d.set(tcx - 2, 25, fz - 1, "polished_blackstone")
    d.set(tcx - 2, 26, fz - 1, "brewing_stand" if west else "stone_pressure_plate")
    d.set(tcx - 1, 25, fz + 2, "lightning_rod[facing=south]" if west else "barrel[facing=up]")
    d.set(tcx + 1, 25, fz + 2, stairs("crimson", "south"))
    # The room below
    for x, z, what in ((tcx - 5, fz - 2, "barrel[facing=east]"), (tcx - 5, fz + 2, "barrel[facing=east]"), (tcx + 4, fz + 3, "polished_blackstone_slab[type=top]"), (tcx + 3, fz + 4, stairs("crimson", "west")), (tcx - 4, fz + 4, "cauldron")):
        d.set(x, B + 1, z, what)
    d.set(tcx + 4, B + 2, fz + 3, "candle[candles=3,lit=true]")
    d.box(tcx + 5, B + 1, fz - 3, tcx + 5, B + 1, fz - 2, "polished_blackstone_slab[type=bottom]")
    d.loot(tcx, B + 1, fz + 6, "armory" if west else "tools", "north")
    d.set(tcx, 20, fz + 3, LAMP)
    d.set(tcx + 3, 20, fz, LAMP)
d.box(wx - 3, B + 1, fz - 4, wx - 3, B + 3, fz - 4, "copper_block")  # East: the alarm

# ================================================================================================ Layer 23: work

lay(33, 10, 54, 26, S, lambda x, y, z: "red_nether_bricks" if 40 <= x <= 47 and z > 17 else "floor")
for x, s in ((33, "east"), (54, "west")):                            # Books to the ceiling
    for z in list(range(10, 15)) + list(range(21, 27)):
        for y in range(S + 1, S + 8):
            d.set(x, y, z, "chiseled_nether_bricks" if y == S + 7 or z in (14, 21) else "crimson_planks" if y == S + 4 else "bookshelf")
    for z in (12, 24):
        d.box(x + (1 if x < 40 else -1), S + 1, z, x + (1 if x < 40 else -1), S + 6, z, "ladder[facing=%s]" % s)
d.box(38, S + 3, 13, 49, S + 3, 16, "polished_blackstone")           # The desk
for x in (38, 39, 48, 49):
    d.box(x, S + 1, 13, x, S + 2, 16, "polished_blackstone_bricks")
d.box(40, S + 1, 16, 47, S + 2, 16, "crimson_planks")
d.set(50, S + 1, 14, "crimson_planks")
d.set(50, S + 1, 15, stairs("crimson", "north"))
d.set(50, S + 2, 13, "crimson_slab[type=top]")
d.set(50, S + 1, 13, "crimson_planks")
d.box(41, S + 1, 10, 46, S + 2, 11, "polished_blackstone")
d.box(42, S + 2, 11, 45, S + 2, 11, "nether_wart_block")
d.box(42, S + 3, 10, 45, S + 6, 10, "nether_wart_block")
for x in (41, 46):
    d.box(x, S + 3, 10, x, S + 7, 10, "polished_blackstone")
    d.set(x, S + 3, 11, "gilded_blackstone")
d.box(39, S + 4, 14, 40, S + 7, 15, "smooth_quartz")                 # IN
d.box(39, S + 7, 14, 40, S + 7, 15, "smooth_quartz_slab[type=bottom]")
d.box(47, S + 4, 14, 48, S + 4, 15, "polished_blackstone_slab[type=bottom]")   # OUT
d.box(43, S + 4, 14, 44, S + 4, 14, "smooth_quartz_slab[type=bottom]")
d.set(45, S + 4, 15, "black_concrete")                               # Ink, and the feather of something large
d.set(45, S + 5, 15, "bone_block[axis=y]")
d.set(45, S + 6, 15, "end_rod[facing=up]")
d.set(42, S + 4, 15, "cauldron")
d.set(46, S + 4, 13, "red_candle[candles=3,lit=true]")
for x in (36, 51):                                                   # Secretaries
    d.box(x, S + 1, 20, x + 1, S + 1, 20, "crimson_slab[type=top]")
    d.set(x, S + 1, 21, stairs("crimson", "south"))
    d.set(x, S + 2, 20, "candle[candles=2,lit=true]")
    d.set(x + 1, S + 2, 20, "stone_pressure_plate")
d.box(37, S + 1, 25, 38, S + 1, 25, "polished_blackstone")           # A globe of the cavern, inside out
d.box(37, S + 2, 25, 38, S + 2, 25, "polished_blackstone_wall")
ball(37.5, S + 4, 24.5, 1.5, "red_nether_bricks")
d.set(50, S + 1, 25, "lectern[facing=north]")
d.loot(38, S + 1, 12, "office", "north")
d.loot(52, S + 1, 26, "books", "north")
chandelier(43, 31, 20, 2, 2)
for x in (36, 51):
    chandelier(x, 31, 15, 2, 1)

# ---- The gymnasium, west: a present from the physician
lay(25, 10, 31, 26, S, "polished_blackstone")
d.box(26, S + 1, 11, 30, S + 1, 13, "smooth_basalt")
d.box(26, S + 2, 12, 30, S + 2, 12, "iron_chain[axis=x]")
for x in (26, 30):
    d.box(x, S + 2, 11, x, S + 3, 13, "polished_blackstone")
    d.box(x, S + 2, 12, x, S + 2, 12, "polished_blackstone")
d.set(28, S + 2, 11, "cobweb")
d.set(29, S + 3, 12, "cobweb")
d.set(28, 31, 23, "iron_chain[axis=y]")
d.set(28, 30, 23, "iron_chain[axis=y]")
d.box(28, S + 4, 23, 28, 29, 23, "nether_wart_block")
d.set(27, 29, 23, "cobweb")
d.box(30, S + 1, 21, 31, S + 1, 25, "black_concrete")                # A treadmill
d.box(31, S + 2, 25, 31, S + 3, 25, "crimson_fence")
d.set(30, S + 2, 25, "crimson_fence")
d.set(30, S + 3, 25, "crimson_fence")
d.set(25, S + 1, 25, "barrel[facing=up]")
d.set(25, S + 2, 25, "cake[bites=6]")
d.set(25, S + 1, 11, "polished_blackstone_slab[type=bottom]")
hung(28, 31, 17, 2)

# ---- The music room, east: an organ of bones
lay(56, 10, 62, 26, S, "floor")
for x in range(56, 63):
    high = 31 - abs(x - 59)
    d.box(x, S + 1, 10, x, S + 2, 10, "crimson_planks")
    d.box(x, S + 3, 10, x, high, 10, "bone_block[axis=y]" if x % 2 else "polished_basalt[axis=y]")
d.box(57, S + 1, 11, 61, S + 1, 11, "crimson_planks")
d.box(57, S + 2, 11, 61, S + 2, 11, lambda x, y, z: "polished_blackstone_slab[type=bottom]" if x % 2 else "smooth_quartz_slab[type=bottom]")
d.box(58, S + 1, 13, 60, S + 1, 13, stairs("crimson", "south"))
for z, x in ((20, 57), (20, 59), (20, 61), (23, 57), (23, 61)):
    d.set(x, S + 1, z, stairs("crimson", "south"))
d.set(59, S + 1, 23, "skeleton_skull[rotation=0]")                   # The critic
d.set(56, S + 1, 14, "note_block")
d.set(62, S + 1, 25, "jukebox")
d.loot(56, S + 1, 26, "home", "east")
hung(59, 31, 18, 2)

# ---- The garden on the seat
lay(33, 28, 54, 53, S, lambda x, y, z: "paving" if 42 <= x <= 45 or z in (39, 40) or x in (33, 54) or z in (28, 53) else "crimson_nylium" if x < 43 else "warped_nylium")


def fungus(x, y, z, high, kind, r=2):
    d.box(x, y, z, x, y + high - 1, z, kind + "_stem[axis=y]")
    cap = "nether_wart_block" if kind == "crimson" else "warped_wart_block"
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            far = max(abs(dx), abs(dz))
            for up in range(-1, 3):
                if abs(dx) + abs(dz) == 2 * r and up != 0 or far == r and up not in (-1, 0) or up == 2 and far > r - 2 or far < r and up < 1 and (dx or dz):
                    continue
                if d.get(x + dx, y + high + up - 1, z + dz) is None:
                    d.set(x + dx, y + high + up - 1, z + dz, GLOW if (dx * 3 + dz * 5 + up) % 11 == 4 else cap)


fungus(37, S + 1, 33, 6, "crimson")
fungus(39, S + 1, 47, 5, "crimson")
fungus(50, S + 1, 34, 5, "warped")
fungus(49, S + 1, 47, 6, "warped", 2)
for x in range(34, 54):
    for z in range(29, 53):
        if d.get(x, S, z) in ("crimson_nylium", "warped_nylium") and d.get(x, S + 1, z) is None and rnd.random() < 0.3:
            k = "crimson" if x < 43 else "warped"
            d.set(x, S + 1, z, rnd.choice([k + "_roots", k + "_roots", k + "_fungus", k + "_roots"]))
d.box(34, S + 1, 41, 37, S + 1, 43, "crimson_slab[type=bottom]")     # A lounger facing the city, or what is on top of the garden wall of it
d.box(34, S + 1, 41, 34, S + 2, 43, "crimson_planks")
d.set(38, S + 1, 41, "polished_blackstone")
d.set(38, S + 2, 41, "decorated_pot")
d.box(49, S + 1, 41, 51, S + 1, 43, "polished_blackstone")           # A pond
d.box(50, S + 1, 42, 50, S + 1, 42, "lava")
for x in (41, 46):
    for z in (30, 36, 43, 51):
        d.set(x, S + 1, z, "trim")
        d.set(x, S + 2, z, "soul_lantern")
for x in range(41, 47):
    d.set(x, S + 1, 53, stairs("trim", "south") if x in (42, 45) else None)

# ================================================================================================ Layer 32: leisure

for x in range(35, 53):
    for z in range(10, 27):
        on = 36 <= x <= 51 and z <= 25
        d.set(x, C, z, ("polished_blackstone" if ((x - 36) // 2 + (z - 10) // 2) % 2 else "smooth_quartz") if on else "gilded_blackstone" if (x + z) % 3 == 0 else "red_nether_bricks")


def piece(col, row, kind, light):
    """A chessman on its square, two wide."""
    x, z = 36 + 2 * col, 10 + 2 * row
    body, step = ("bone_block[axis=y]", "smooth_quartz") if light else ("polished_basalt[axis=y]", "polished_blackstone")
    if kind == "pawn":
        d.set(x, C + 1, z, body)
        d.set(x, C + 2, z, "skeleton_skull[rotation=0]" if light else "wither_skeleton_skull[rotation=8]")
        return
    d.box(x, C + 1, z, x + 1, C + 1, z + 1, body)
    tall = {"rook": 2, "knight": 2, "bishop": 3, "queen": 4, "king": 4}[kind]
    d.box(x, C + 2, z, x + 1, C + tall, z + 1, body if kind == "rook" else None)
    if kind != "rook":
        d.box(x, C + 2, z, x, C + tall, z, body)
        d.set(x + 1, C + 2, z, stairs(step, "west"))
        d.set(x, C + 2, z + 1, stairs(step, "north"))
    if kind == "rook":
        for a, b in ((0, 0), (1, 1)):
            d.set(x + a, C + 3, z + b, step + "_slab[type=bottom]")
    d.set(x, C + tall + 1, z, {"rook": step + "_slab[type=bottom]", "knight": step + "_stairs[facing=south]", "bishop": "end_rod[facing=up]", "queen": "gold_block", "king": "wither_skeleton_skull[rotation=0]"}[kind])


for col, row, kind, light in ((0, 0, "rook", False), (4, 0, "king", False), (3, 2, "queen", False), (5, 1, "pawn", False), (6, 1, "pawn", False), (1, 2, "pawn", False), (6, 3, "knight", False), (3, 4, "pawn", False),
                              (2, 5, "bishop", True), (5, 6, "king", True), (7, 7, "rook", True), (4, 4, "pawn", True), (6, 5, "pawn", True), (0, 6, "pawn", True), (5, 4, "queen", True)):
    piece(col, row, kind, light)
for z in (11, 13):                                                   # Taken
    d.set(52, C + 1, z, "skeleton_skull[rotation=%d]" % z)
d.set(35, C + 1, 12, "wither_skeleton_skull[rotation=2]")
d.box(45, R, 16, 48, R, 20, None)
for x in (39, 48):
    chandelier(x, 40, 13, 1, 2)
    chandelier(x, 40, 22, 1, 2)
# A skylight over the board
for i in range(3):
    around(40 + i, 14 + i, 47 - i, 21 - i, R + i, "red_stained_glass" if i else "trim")
    if i:
        d.set(40 + i, R + i, 14 + i, "trim")
        d.set(47 - i, R + i, 14 + i, "trim")
        d.set(40 + i, R + i, 21 - i, "trim")
        d.set(47 - i, R + i, 21 - i, "trim")
d.clear(41, R, 15, 46, R, 20)
d.box(43, R + 3, 17, 44, R + 3, 18, "orange_stained_glass")

# ---- Nursery, west
lay(25, 10, 33, 26, C, lambda x, y, z: "floor" if (x + z) % 4 < 2 else "warped_planks")
d.box(26, C + 1, 11, 29, C + 1, 14, "polished_blackstone")           # A cradle hung from chains
d.box(27, C + 1, 12, 28, C + 1, 13, "nether_wart_block")
around(26, 11, 29, 14, C + 2, "iron_bars")
d.box(27, C + 2, 14, 28, C + 2, 14, None)
for x in (26, 29):
    for z in (11, 14):
        d.box(x, C + 2, z, x, R - 1, z, "iron_chain[axis=y]")
d.set(28, C + 2, 12, "wither_skeleton_skull[rotation=2]")
d.set(28, R - 1, 13, "iron_chain[axis=y]")                           # A mobile
d.set(28, R - 2, 13, "soul_lantern[hanging=true]")
for x, y, z, c in ((31, 1, 11, "red"), (31, 1, 13, "yellow"), (31, 3, 12, "purple"), (32, 1, 24, "orange")):         # Building blocks
    d.box(x, C + y, z, x + 1, C + y + (1 if z < 20 else 0), z + 1, c + "_terracotta")
d.box(26, C + 1, 22, 26, C + 1, 25, "crimson_planks")                # A hoglin to rock on
d.box(28, C + 1, 22, 28, C + 1, 25, "crimson_planks")
d.box(26, C + 2, 23, 28, C + 3, 24, "pink_terracotta")
d.box(27, C + 3, 25, 27, C + 3, 25, "pink_terracotta")
d.box(27, C + 4, 23, 27, C + 4, 24, "brown_terracotta")
d.set(26, C + 3, 25, "end_rod[facing=up]")
d.set(28, C + 3, 25, "end_rod[facing=up]")
for x in range(30, 34):                                              # A town of blocks, half trodden down
    d.set(x, C + 1, 21, "stone_brick_wall" if x % 2 else "white_terracotta")
d.set(30, C + 2, 21, "red_nether_brick_slab[type=bottom]")
d.loot(33, C + 1, 25, "home", "west")
d.set(25, C + 1, 20, "note_block")

# ---- East: the chairs of former overlords, under sheets, each larger than the one before
lay(54, 10, 62, 26, C, "floor")
for n, (x, z) in enumerate(((55, 11), (55, 14), (55, 21), (57, 24))):
    big = n > 1
    d.box(x, C + 1, z, x + 1 + big, C + 1, z + 1, "white_concrete" if n % 2 else "polished_blackstone")
    d.box(x, C + 2, z, x, C + 2 + n, z + 1, "white_concrete" if n % 2 else "polished_blackstone")
    if n == 2:
        d.set(x, C + 5, z, "gilded_blackstone")
d.set(58, C + 1, 11, "decorated_pot")
d.set(58, C + 1, 12, "barrel[facing=up]")
d.box(59, C + 1, 21, 59, C + 1, 22, "barrel[facing=up]")
d.set(59, C + 2, 21, "wither_skeleton_skull[rotation=7]")
d.set(56, C + 1, 19, "cobweb")
d.set(56, C + 2, 14, "cobweb")
d.loot(60, C + 1, 25, "treasure", "north")
d.set(57, R - 1, 17, LAMP)
d.flight(62, C + 1, 11, "south", 9, 2, "crimson", "crimson_planks")

# ================================================================================================ The roof

d.box(60, R + 1, 11, 63, R + 4, 11, "wall")                          # A house over the stair
for z in range(12, 23):
    for x in (60, 63):
        d.box(x, R + 1, z, x, R + 3, z, "wall")
for z in range(10, 23):
    d.set(60, R + 4, z, stairs("roof", "east"))
    d.set(63, R + 4, z, stairs("roof", "west"))
    d.box(61, R + 5, z, 62, R + 5, z, slab("roof"))
    d.box(61, R + 4, z, 62, R + 4, z, "roof" if z in (10, 11, 22) else None)
d.box(61, R + 1, 11, 62, R + 3, 11, "wall")
d.box(61, R + 1, 22, 62, R + 3, 22, "wall")
d.clear(61, R + 1, 22, 62, R + 2, 22)
d.box(60, R, 12, 60, R, 20, "flat_roof")
for x, z in ((27, 13), (27, 20)):                                    # Chimneys like broken teeth
    d.box(x, R + 1, z, x + 2, R + 5, z + 2, "accent")
    around(x - 1, z - 1, x + 3, z + 3, R + 5, slab("trim", True))
    around(x, z, x + 2, z + 2, R + 6, "trim")
    d.set(x, R + 7, z, "trim_wall")
    d.set(x + 2, R + 7, z + 2, "trim_wall")
    d.set(x + 2, R + 7, z, "trim_wall")
    d.set(x + 1, R + 6, z + 1, "soul_campfire[facing=north,lit=true]")
for x, z in ((34, 12), (53, 12), (34, 21), (53, 21)):
    spike(x, R + 1, z, 5)
# Into the eye
for f in (lambda x: x, m):
    d.box(f(41), 46, 25, f(43), 46, 27, "polished_blackstone")
    d.box(f(42), R + 1, 24, f(42), 46, 24, "trim")
for y in range(R + 1, 47):
    d.set(43, y, 27, "trim")
    d.set(44, y, 27, "trim")
    d.set(43, y, 26, "ladder[facing=north]")
    d.box(44, y, 26, 44, y, 26, "trim")
d.clear(43, R + 1, 23, 43, R + 3, 25)
d.clear(43, 47, 25, 44, 48, 27)
d.box(44, R + 1, 25, 44, 45, 25, "trim")
d.set(41, 47, 26, stairs("crimson", "west"))
d.loot(46, 47, 26, "treasure", "west")

# ================================================================================================ Behind: the spine, and the tail in the moat

horn([(43.5, 45, 22), (43.5, 50, 9), (43.5, 40, 6.5)], 1.6, 1.5, "trim")
for y in range(1, 42):
    d.box(42, y, 8, 45, y, 8, "trim" if y % 4 else "accent")
    if y % 4 in (1, 2):
        d.box(43, y, 7, 44, y, 7, "trim")
    if y % 4 == 1:
        d.box(43, y, 6, 44, y, 6, stairs("trim", "south", True))
        for f in (lambda x: x, m):
            d.set(f(41), y, 8, GLOW if y % 8 == 5 else "trim")
            d.set(f(40), y, 8, stairs("trim", "east", True)) if d.get(f(40), y, 8) is None else None
d.box(42, -3, 6, 45, 0, 8, "foundation")
horn([(43.5, 4, 7), (43.5, -1, 4), (47, -2.5, 5)], 1.7, 1.6, "trim")
horn([(66, -3, 5), (70, 7, 5), (75, -4, 5)], 1.5, 1.3, "trim")
horn([(77, -3, 5), (84, -1, 4), (83, 8, 6), (80, 9, 6)], 1.4, 0.6, "trim", OLD, 0.8)
for x, y in ((70, 3), (72, 3)):
    d.set(x, y, 5, "trim_wall")

# ================================================================================================ In front: bridge, tusks and forecourt

d.box(39, -2, 70, 48, -1, 75, "foundation")
d.box(38, 0, 70, 49, 0, 75, "trim")
d.box(39, 0, 70, 48, 0, 75, pavement)
for x in (38, 49):
    d.box(x, 1, 69, x, 1, 76, "trim_wall")
    for z in (69, 76):
        d.set(x, 1, z, "trim")
for z, high, wide in ((77, 8, 4), (73, 10, 5), (69, 12, 6)):
    for f in (lambda x: x, m):
        d.box(f(37), 1, z, f(36), 1, z, "trim")
        d.box(f(37), -3, z, f(36), 0, z, "foundation")
        horn([(f(36.5), 1, z), (f(36.5 - wide), high * 0.5, z), (f(35.5 - wide * 0.4), high * 1.0, z), (f(37.5), high * 1.05, z)], 1.2, 0.55, "trim", OLD, 0.93)

# Sentry boxes with a mouth
for f, k in ((lambda x: x, 0), (m, 1)):
    x1, x2 = sorted((f(31), f(33)))
    d.box(x1, 1, 78, x2, 4, 80, "wall")
    d.clear(x1 + 1, 1, 79, x2 - 1, 3, 80)
    d.box(x1, 5, 78, x2, 5, 78, stairs("roof", "south"))
    d.box(x1, 5, 80, x2, 5, 80, stairs("roof", "north"))
    d.box(x1, 5, 79, x2, 5, 79, "roof")
    spike(x1 + 1, 6, 79, 2)
    for x in (x1, x2):
        d.set(x, 5, 81, "trim_wall")
        d.set(x, 4, 81, "trim_wall")
    d.box(x1, 5, 81, x2, 5, 81, slab("trim"))
    d.set(x1 + 1, 1, 79, "wood_slab[type=bottom]")

# Beds of fungus
for f, k in ((lambda x: x, "crimson"), (m, "warped")):
    x1, x2 = sorted((f(4), f(26)))
    for z1, z2 in ((79, 81),):
        d.box(x1, 1, z1, x2, 1, z2, "trim")
        d.box(x1 + 1, 1, z1 + 1, x2 - 1, 1, z2 - 1, "grass")
        for x in range(x1 + 1, x2):
            if rnd.random() < 0.6:
                d.set(x, 2, z1 + 1, k + "_roots" if rnd.random() < 0.7 else k + "_fungus")
    for x, high in ((f(7), 5), (f(14), 4)):
        fungus(x, 2, 80, high, k)
# The queue: from the east, round, round again, and over the bridge
for z, x1, x2 in ((83, 53, 76), (85, 55, 78)):
    for x in range(x1, x2 + 1):
        d.set(x, 1, z, "trim" if (x - x1) % 6 == 0 else "trim_wall" if (x - x1) % 6 in (1, 5) else "iron_chain[axis=x]")
d.set(66, 1, 84, "skeleton_skull[rotation=4]")
d.set(63, 1, 84, "skeleton_skull[rotation=4]")
d.box(80, 1, 83, 82, 1, 85, "wood")                                  # Refreshments
d.clear(81, 1, 84, 81, 1, 84)
d.clear(81, 1, 83, 81, 1, 83)
for x in (80, 82):
    for z in (83, 85):
        d.box(x, 2, z, x, 3, z, "wood_fence")
d.box(79, 4, 82, 83, 4, 86, lambda x, y, z: "red_nether_brick_slab[type=bottom]" if x % 2 else "smooth_quartz_slab[type=bottom]")
d.set(80, 2, 84, "brewing_stand")
d.set(82, 2, 84, "cauldron")
# The state coach, west: horns in front, no beast to be seen
d.box(9, 2, 84, 14, 2, 86, "wood")
for x in (9, 14):
    for z in (84, 86):
        d.set(x, 1, z, "polished_basalt[axis=z]")
d.box(10, 3, 84, 13, 5, 86, "gilded_blackstone")
d.box(10, 4, 84, 13, 4, 86, lambda x, y, z: "red_stained_glass" if x in (11, 12) or z == 85 else "gilded_blackstone")
d.clear(11, 3, 85, 12, 4, 85)
d.box(10, 6, 84, 13, 6, 86, slab("roof"))
d.set(11, 6, 85, "gold_block")
for z in (84, 86):
    d.set(8, 2, z, "soul_lantern")
d.set(14, 3, 85, stairs("wood", "west"))
d.box(15, 1, 85, 19, 1, 85, log("wood_beam", "x"))
for x in (17, 19):
    d.box(x, 1, 84, x, 1, 86, "wood_fence")
# Benches and bins along the pavement
for x in (22, 28, 57, 63):
    d.box(x, 1, 77, x + 2, 1, 77, stairs("trim", "north")) if x < 32 or x > 55 else None
d.set(26, 1, 77, "cauldron")
d.set(61, 1, 77, "cauldron")

# ---- The court: staff to the left, petitions to the right
for x, z in ((26, 66), (28, 67), (26, 68)):
    d.set(x, 1, z, "wood_slab[type=bottom]")
d.set(27, 1, 67, "soul_campfire[facing=north,lit=true]")
d.box(31, 1, 65, 31, 1, 67, "polished_basalt[axis=y]")
d.set(31, 2, 66, "decorated_pot")
d.box(61, 1, 57, 61, 3, 57, "trim_wall")                              # Notices
for z in (62, 64, 66):
    d.box(57, 1, z, 61, 1, z, "nether_brick_fence")
d.box(56, 1, 68, 60, 1, 68, stairs("trim", "north"))
d.set(58, 1, 68, "trim")

# ---- The walks on the arms: ballistas, crates and the ropes of the staff's washing
for f, s in ((lambda x: x, "west"), (m, "east")):
    for z in (30, 45):
        d.box(f(14), B + 1, z, f(15), B + 1, z, "wood")
        d.set(f(13), B + 1, z, "wood_fence")
        d.box(f(14), B + 2, z - 1, f(14), B + 2, z + 1, log("wood_beam", "z"))
        d.box(f(13), B + 2, z, f(16), B + 2, z, log("wood_beam", "x"))
        d.set(f(12), B + 2, z, "lightning_rod[facing=%s]" % s)
        d.set(f(14), B + 2, z - 2, stairs("wood", "south", True))
        d.set(f(14), B + 2, z + 2, stairs("wood", "north", True))
    d.box(f(12), B + 1, 37, f(12), B + 1, 39, "barrel[facing=up]")
    d.set(f(12), B + 2, 38, "barrel[facing=up]")
    d.set(f(19), B + 1, 34, "trim_wall")
    d.set(f(19), B + 1, 40, "trim_wall")
    for z in (34, 40):
        d.set(f(19), B + 2, z, "trim_wall")
    d.box(f(19), B + 3, 34, f(19), B + 3, 40, "iron_chain[axis=z]")
# Megaphone and stand on the balcony
d.box(43, B + 1, 59, 44, B + 1, 59, "polished_blackstone")
d.set(43, B + 2, 59, "lectern[facing=north]")
d.set(44, B + 2, 59, "lightning_rod[facing=south]")

# ================================================================================================ The staff's own rooms, in the north-east tower

QUIET = (("bunks", "broom"), ("break", "post"), ("bunks", "lost"), ("linen", "bunks"), ("bunks", "wash"), ("altar", "bunks"), ("bunks", "chairs"), ("bunks", "attic"))
for level, kinds in zip(WARREN, QUIET):
    for north, kind in zip((True, False), kinds):
        z0 = 12 if north else 21                                     # The middle of the room, seven to nine wide
        far = 10 if north else 24
        s = "south" if north else "north"
        if kind == "bunks":
            for x in (68, 71, 74):
                for n in range(2):
                    d.box(x, level + 1 + 2 * n if n == 0 else level + 2, far + (1 if north else -1), x + 1, level + 1 if n == 0 else level + 2, far + (1 if north else -1), "soul_soil" if n == 0 else "red_nether_brick_slab[type=bottom]")
                d.set(x + 2, level + 1, far + (1 if north else -1), "barrel[facing=up]") if x < 74 else None
            d.set(70, level + 2, far + (1 if north else -1), "candle[candles=1,lit=true]")
        elif kind in ("broom", "attic", "linen", "lost"):
            for x in (67, 69, 72, 74):
                d.set(x, level + 1, z0 + (0 if x % 2 else (1 if not north else -1)), {"broom": "barrel[facing=up]", "attic": "crimson_planks", "linen": "white_terracotta", "lost": "decorated_pot"}[kind])
            d.set(74, level + 2, z0 + (1 if not north else -1), {"broom": "cauldron", "attic": "cobweb", "linen": "candle[candles=2]", "lost": "player_head[rotation=3]"}[kind])
            d.loot(71, level + 1, z0 + (2 if not north else -1), {"broom": "tools", "attic": "home", "linen": "home", "lost": "shop"}[kind], s)
        elif kind == "break":
            d.box(70, level + 1, z0, 72, level + 1, z0, "crimson_slab[type=top]")
            seat(69, z0, level, "east")
            seat(73, z0, level, "west")
            d.set(71, level + 2, z0, "brewing_stand")
            d.set(75, level + 1, z0, "cauldron")
        elif kind == "post":
            d.box(68, level + 1, 23, 74, level + 3, 23, lambda x, y, z: "barrel[facing=north]" if (x + y) % 2 else "crimson_planks")
            d.box(70, level + 1, 20, 72, level + 1, 20, "crimson_slab[type=top]")
            d.set(71, level + 2, 20, "stone_pressure_plate")
        elif kind == "wash":
            for x in (68, 70, 72):
                d.set(x, level + 1, 23, "cauldron")
        elif kind == "altar":
            d.set(71, level + 1, 11, "polished_blackstone")          # Employee of the century
            d.set(71, level + 2, 11, "wither_skeleton_skull[rotation=0]")
            d.set(70, level + 1, 11, "red_candle[candles=3,lit=true]")
            d.set(72, level + 1, 11, "red_candle[candles=3,lit=true]")
        elif kind == "chairs":
            for x in (69, 71, 73):
                seat(x, 21, level, "south")
            d.set(71, level + 1, 23, "jukebox")
for at in [at for at in d.blocks if at[1] < -3 and not (38 <= at[0] <= 49 and 33 <= at[2] <= 48)]:
    del d.blocks[at]
for tcx in (cx, tx):                                                 # What the balls on the back towers stand on
    ring((tcx, cz), -1, 2.2, 39, 40, "trim")

# ================================================================================================ Linings: walls that have rooms on both sides


def line_wall(x, z1, z2, y1, y2, pick):
    for z in range(min(z1, z2), max(z1, z2) + 1):
        for y in range(y1, y2 + 1):
            if d.get(x, y, z) in ("wall", "polished_blackstone_bricks", "nether_bricks", "red_nether_bricks"):
                d.set(x, y, z, pick(y, z))


OFFICE = lambda y, z: "green_terracotta" if y < 3 else "black_terracotta" if y == 3 else "light_gray_terracotta"
line_wall(65, 28, 51, 1, 5, OFFICE)
line_wall(55, 28, 53, 1, 5, OFFICE)
line_wall(22, 28, 51, 1, 5, lambda y, z: "smooth_basalt" if y < 5 else "polished_basalt[axis=z]")
line_wall(22, 25, 51, P + 1, B - 1, lambda y, z: "polished_basalt[axis=y]" if z % 5 == 2 else "chiseled_polished_blackstone" if y == P + 1 else "gilded_blackstone" if y == B - 1 else "warped_planks")
line_wall(65, 25, 51, P + 1, B - 1, lambda y, z: "polished_basalt[axis=y]" if z % 5 == 2 else "chiseled_nether_bricks" if y == P + 1 else "gilded_blackstone" if y == B - 1 else "crimson_hyphae[axis=y]")
line_wall(63, 10, 24, 1, 5, lambda y, z: "smooth_quartz" if y < 5 else "polished_blackstone")
line_wall(63, 10, 24, B + 1, S - 1, lambda y, z: "smooth_quartz" if y != B + 4 else "polished_blackstone")
line_wall(24, 10, 24, B + 1, S - 1, lambda y, z: "crimson_planks" if z % 4 else "stripped_crimson_stem[axis=y]")
line_wall(24, 10, 24, C + 1, 38, lambda y, z: "purple_terracotta" if y < C + 3 else "magenta_terracotta" if (y + z) % 6 == 0 else "pink_terracotta")
line_wall(63, 10, 24, S + 1, C - 1, lambda y, z: "stripped_crimson_hyphae[axis=y]" if z % 3 else "polished_blackstone")
line_wall(32, 10, 26, P + 1, B - 1, lambda y, z: "polished_blackstone_bricks" if y > P + 1 else "chiseled_polished_blackstone")
for x, y, z in ((56, 0, 10), (59, 0, 10), (60, 0, 10), (61, 0, 10), (62, 0, 10)):
    for up in range(B + 2, S):
        if d.get(x, up, z) is None:
            d.set(x, up, z, "smooth_quartz" if up != B + 4 else "polished_blackstone")
d.loot(68, P + 1, 51, "kitchen", "north")
d.loot(25, C + 1, 10, "shop", "south")
d.loot(27, S + 1, 26, "medical", "north")
d.loot(36, B + 1, 53, "office", "north")
d.loot(12, 1, 37, "home", "east") if d.get(12, 1, 37) is None else None
d.loot(20, B + 1, 47, "armory", "west")
d.loot(67, B + 1, 48, "tools", "east")

d.save()
