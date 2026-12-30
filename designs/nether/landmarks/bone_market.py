"""The bone market. A beast as long as a street died here, with a sword as tall as a tower in its back. Nobody could move
it, so they moved in: stalls under the ribs, shops against its flank, a tavern in the skull.

  North   storerooms and workshops between the rib feet, with a gallery of better shops on their roof
  Middle  the hall under the ribs: bones, souls, fungus, trinkets, limbs as good as new, and an auction round the blade
  East    the butcher, with his smokehouse and a chimney
  South   the folded wing, a canopy for the cheap stalls | the way in, where a rib is missing | the skull, a tavern
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs

d = Design("bone_market", "Bone market", world="nether", entrance=23)
R = d.random
N = d.size
BONE, OLD = "bone_block[axis=y]", "bone_block[axis=x]"
CHAIN, LAMP, BARS = "iron_chain[axis=y]", "redstone_lamp", "iron_bars"
ZC = 15                                                             # The spine lies over this row


def put(x, y, z, block, over=True):
    if 0 <= x < N and 0 <= z < N and (over or d.get(x, y, z) is None):
        d.set(x, y, z, block)


def ball(p, r, block, over=True):
    for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1):
        for y in range(max(1, math.floor(p[1] - r)), math.ceil(p[1] + r) + 1):
            for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1):
                if math.dist((x, y, z), p) <= r:
                    put(x, y, z, block, over)


def curve(points, step=0.3):
    ends = [points[0]] + list(points) + [points[-1]]
    result = []
    for a, b, c, e in zip(ends, ends[1:], ends[2:], ends[3:]):
        count = max(2, int(math.dist(b, c) / step))
        for i in range(count):
            t = i / count
            result.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                                for p, q, r, s in zip(a, b, c, e)))
    return result + [tuple(points[-1])]


def bone(points, r1, r2=None, block=BONE, over=True):
    path = curve(points)
    for i, p in enumerate(path):
        ball(p, r1 + ((r1 if r2 is None else r2) - r1) * i / len(path), block, over)


def check(a, b, size=1):
    return lambda x, y, z: a if (x // size + z // size) % 2 else b


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 43, 0, 43, "paving")
d.box(1, 0, 1, 42, 0, 42, "cobbles")
d.box(5, 0, 4, 35, 0, 27, check("paving", "paving_2", 2))
d.box(5, 0, 15, 35, 0, 18, "paving")
d.box(20, 0, 19, 26, 0, 43, "road")
for z in range(19, 44):
    for x in (19, 27):
        d.set(x, 0, z, "paving_2")

# ------------------------------------------------------------------------------------------------ The shops against the northern flank

G = 6
d.box(5, 1, 4, 35, 5, 9, "wall")
d.box(5, 1, 4, 35, 1, 9, "foundation")
d.box(4, G, 3, 36, G, 9, "trim")
d.box(5, G, 4, 35, G, 9, "floor")
ROOMS = [(6, 10), (12, 16), (18, 22), (24, 28), (30, 34)]
for x1, x2 in ROOMS:
    d.clear(x1, 1, 5, x2, 5, 8)
    d.box(x1, 0, 5, x2, 0, 8, "floor")
for i, (x1, x2) in enumerate(ROOMS):                                # Northern front: arched hatches between the feet of the ribs
    m = (x1 + x2) // 2
    for x in range(x1 - 1, x2 + 2):
        d.set(x, 5, 4, "accent")
        d.set(x, 5, 3, stairs("trim", "south", top=True))
        d.set(x, 1, 3, stairs("trim", "south"))
    if i in (1, 3):                                                # Doors for deliveries
        d.clear(m, 1, 3, m, 2, 4)
        d.box(m - 1, 1, 3, m - 1, 3, 3, "trim"); d.box(m + 1, 1, 3, m + 1, 3, 3, "trim"); d.set(m, 3, 3, "trim")
        d.door(m, 1, 4, "south")
        d.set(m, 4, 3, slab("trim")); d.set(m - 1, 4, 3, BONE); d.set(m + 1, 4, 3, BONE)
    else:
        for x in (m - 1, m, m + 1):
            for y in (2, 3):
                d.set(x, y, 4, BARS)
            d.set(x, 1, 4, "accent")
            d.set(x, 1, 3, "trim_slab[type=top]")
            d.set(x, 4, 3, "roof_slab[type=bottom]"); d.set(x, 4, 2, "roof_slab[type=bottom]")
        d.set(m - 2, 4, 3, "trim"); d.set(m + 2, 4, 3, "trim")
for i, (x1, x2) in enumerate(ROOMS):                                # Doors to the hall
    m = (x1 + x2) // 2 + (1 if i % 2 else 0)
    d.clear(m, 1, 9, m, 2, 9)
    d.door(m, 1, 9, "north") if i in (1, 3, 4) else None
    d.set(m, 3, 9, "trim")
    d.set(m - 1, 3, 9, "trim"); d.set(m + 1, 3, 9, "trim")
    if i in (0, 2):
        d.set(m + 1, 2, 9, BARS)
d.box(4, 1, 4, 4, 5, 5, "accent"); d.box(4, 1, 8, 4, 5, 9, "accent")        # West gable of the row
d.box(5, 2, 6, 5, 3, 7, BARS); d.box(4, 1, 6, 4, 1, 7, "trim_slab[type=top]"); d.box(4, 4, 6, 4, 4, 7, "roof_slab[type=bottom]")
d.box(4, G, 4, 4, G, 11, "trim"); d.box(5, G, 10, 6, G, 11, "floor"); d.box(35, G, 10, 36, G, 11, "trim")
d.box(35, G, 10, 35, G, 11, "floor")
d.box(5, 1, 12, 5, 5, 12, "wood_log"); d.box(36, 1, 12, 36, 5, 12, "wood_log"); d.set(5, G, 12, "trim"); d.set(36, G, 12, "trim"); d.set(4, G, 12, "trim"); d.set(6, G, 12, "trim"); d.set(35, G, 12, "trim")
d.flight(12, 1, 11, "west", 6, width=2, material="wood", under="wood")
d.flight(29, 1, 10, "east", 6, width=2, material="wood", under="wood")
for x in range(7, 35):                                             # Railings of the gallery
    d.set(x, G + 1, 9, "wood_fence")
for x in (4, 36):
    d.box(x, G + 1, 3, x, G + 1, 12, "trim_wall")
d.box(4, G + 1, 3, 36, G + 1, 3, "trim_wall")
d.box(4, G + 1, 12, 6, G + 1, 12, "wood_fence"); d.box(35, G + 1, 12, 36, G + 1, 12, "wood_fence")

# ------------------------------------------------------------------------------------------------ The butcher's house

d.box(37, 0, 3, 42, 0, 21, check("smooth_quartz", "red_nether_bricks"))
d.walls(36, 1, 3, 42, 6, 21, "wall")
d.walls(36, 1, 3, 42, 1, 21, "foundation")
for x, z in ((36, 3), (42, 3), (36, 21), (42, 21), (42, 9), (42, 15), (36, 14)):
    d.box(x, 1, z, x, 6, z, "accent")
for z in (3, 9, 15, 21):
    d.box(43, 1, z, 43, 4, z, "accent"); d.set(43, 5, z, stairs("trim", "west"))
d.box(36, 7, 3, 42, 7, 21, "trim")
top = d.gable_roof(35, 2, 43, 22, 7, ridge="z", gable="wall")
d.box(37, 7, 4, 41, 7, 20, "air")
for x in range(37, 42):
    for z in range(4, 21):
        if d.get(x, 7, z) == "air":
            d.clear(x, 7, z, x, 7, z)
for z in range(2, 23, 4):                                           # Spikes on the ridge
    d.set(39, top + 1, z, BONE); d.set(39, top + 2, z, "pointed_dripstone[thickness=tip,vertical_direction=up]")
for z in (6, 12, 18):                                               # East windows, deep, with hoods
    d.box(42, 2, z - 1, 42, 4, z + 1, "red_stained_glass_pane")
    d.box(43, 1, z - 1, 43, 1, z + 1, "trim_slab[type=top]")
    d.box(43, 5, z - 1, 43, 5, z + 1, "roof_slab[type=bottom]")
    d.set(42, 5, z, "accent")
d.box(38, 2, 3, 40, 4, 3, BARS); d.box(38, 1, 2, 40, 1, 2, "trim_slab[type=top]"); d.box(37, 5, 2, 41, 5, 2, "roof_slab[type=bottom]")
d.box(37, 1, 9, 41, 6, 9, "smooth_quartz"); d.clear(38, 1, 9, 38, 2, 9)
d.box(37, 1, 14, 41, 6, 14, "smooth_quartz"); d.clear(40, 1, 14, 40, 3, 14); d.box(38, 2, 14, 38, 3, 14, BARS)
d.clear(36, 1, 17, 36, 3, 18); d.set(36, 4, 17, "trim"); d.set(36, 4, 18, "trim")        # The shop is open to the hall
d.box(36, 2, 15, 36, 3, 15, "red_stained_glass_pane"); d.box(36, 2, 20, 36, 3, 20, "red_stained_glass_pane")
d.box(39, 1, 15, 39, 1, 19, "smooth_quartz_slab[type=top]"); d.set(39, 1, 20, "smooth_quartz")
d.set(39, 2, 15, "pink_terracotta"); d.set(39, 2, 16, "red_nether_brick_slab[type=bottom]"); d.set(39, 2, 18, "bell[attachment=floor,facing=west]"); d.set(39, 2, 19, "piglin_head[rotation=4]")
for z, block in ((15, "nether_wart_block"), (17, "pink_terracotta"), (19, "red_terracotta")):       # What hangs here has no name on it
    d.set(41, 5, z, CHAIN); d.set(41, 6, z, CHAIN); d.set(41, 4, z, block); d.set(41, 3, z, block if z != 17 else "bone_block[axis=y]")
    d.set(41, 7, z, CHAIN); d.set(41, 8, z, "roof")
d.loot(41, 1, 20, "kitchen", "north"); d.set(38, 5, 17, LAMP); d.box(38, 6, 17, 38, 8, 17, CHAIN)
d.box(37, 1, 11, 37, 1, 12, "wood_log"); d.set(37, 2, 12, "wood_slab[type=bottom]"); d.set(41, 1, 10, "cauldron"); d.set(41, 1, 11, "grindstone[face=floor,facing=west]"); d.set(41, 1, 12, "smooth_quartz"); d.set(41, 1, 13, "smooth_quartz"); d.set(41, 2, 13, "red_nether_brick_slab[type=bottom]")
d.set(39, 0, 12, "waxed_copper_grate"); d.set(39, 5, 11, LAMP); d.box(39, 6, 11, 39, 9, 11, CHAIN)
for x in (37, 39, 41):                                              # Smokehouse
    d.set(x, 5, 5, CHAIN); d.set(x, 6, 5, CHAIN); d.set(x, 7, 5, CHAIN); d.set(x, 4, 5, "pink_terracotta" if x != 39 else "nether_wart_block"); d.set(x, 8, 5, "roof") if x != 39 else None
d.box(39, 8, 5, 39, 10, 5, CHAIN)
d.set(40, 1, 5, "campfire[facing=west,lit=true]"); d.set(38, 1, 5, "campfire[facing=west,lit=true]"); d.set(40, 0, 5, "blackstone"); d.set(38, 0, 5, "blackstone")
d.set(41, 1, 8, "barrel[facing=up]"); d.set(37, 1, 8, "smoker[facing=east,lit=false]")
d.box(40, 7, 4, 42, 17, 6, "accent"); d.box(41, 7, 5, 41, 18, 5, "air"); d.box(40, 18, 4, 42, 18, 6, "trim"); d.box(40, 13, 4, 42, 13, 6, "trim")      # Its chimney
d.clear(41, 9, 5, 41, 18, 5); d.set(41, 8, 5, "roof"); d.set(41, 15, 5, "netherrack"); d.set(41, 16, 5, "campfire[facing=west,lit=true]")
for x, z in ((40, 4), (42, 4), (40, 6), (42, 6)):
    d.set(x, 19, z, BONE)

# ------------------------------------------------------------------------------------------------ The skeleton

RIBS = [8, 13, 18, 23, 28, 33]


def span(x):
    """Height of the spine and half the width of the chest at this column."""
    t = (x - 21) / 14
    return 23.5 - 4.5 * t * t, 12.4 - 2.2 * t * t


def rib(x, angle, shrink=0.0):
    """A point on a rib: 90 is under the spine, 0 is where it turns down to its foot."""
    top, half = span(x)
    a = math.radians(angle)
    return 3 + (top - 3 - shrink) * math.sin(a) ** 0.85, (half - shrink) * math.cos(a) ** 0.75


SPINE = [(35.5, 11, 29), (35.5, 16, 25), (34, 20.5, 20), (29, 22.6, 16), (23, 23.8, ZC), (16, 23.2, ZC), (9, 20.3, ZC), (4.8, 15.5, 16.5), (2.6, 9, 21), (2.2, 3.4, 28), (2.4, 1.6, 34), (4.5, 1.2, 39.5), (10, 1, 41.6)]

for x in RIBS:
    for side in (-1, 1):
        if x == 23 and side == 1:                                  # The missing rib: its stump, and the way in
            angles = range(90, 47, -2)
        else:
            angles = range(90, -1, -2)
        for n, a in enumerate(angles):
            y, z = rib(x, a)
            wave = 0.5 * math.sin(a / 14 + x)
            ball((x + wave * 0.4, y, ZC + side * z), 1.3 - 0.003 * (90 - a), BONE)
        if len(angles) > 30:
            y, z = rib(x, 0)
            ball((x, 2, ZC + side * z), 1.3, BONE)
            for a in range(-1, 2):
                for b in range(-1, 2):
                    put(x + a, 1, round(ZC + side * (z - 0.2)) + b, BONE if a == b == 0 else "trim")
path = curve(SPINE)
far, last = 0, path[0]
for i, p in enumerate(path):
    t = i / len(path)
    far += math.dist(p, last)
    last = p
    r = 1.9 if t < 0.5 else 1.9 - 1.25 * (t - 0.5) / 0.5
    ball(p, max(0.75, r * (1.0 if far % 3 < 1.9 else 0.62)), BONE if far % 3 < 1.9 else "trim")
marks, far, last = [], 0, path[0]
for i, p in enumerate(path):
    far += math.dist(p, last)
    last = p
    if far >= 3 * (len(marks) + 1):
        marks.append((p, i / len(path)))
for p, t in marks:                                                  # Spikes along the back
    high = 5.2 - abs(t - 0.36) * 9
    if high > 0.8:
        before = path[max(0, int(t * len(path)) - 8)]
        bone([(p[0], p[1] + 1, p[2]), (p[0] - high * 0.35, p[1] + 1.5 + high, p[2])], 0.95, 0.45)

# What is stretched between the ribs: hide long gone, now tiles and boards, no bay like another
for i, (a, b) in enumerate(zip(RIBS, RIBS[1:])):
    cover = {0: ((32, 86), (30, 84)), 1: ((20, 82), (36, 86)), 2: ((36, 86), (46, 80)), 3: ((20, 86), (62, 86)), 4: ((30, 86), (28, 86))}[i]
    for x in range(a, b + 1):
        for side, (low, high) in zip((-1, 1), cover):
            for k in range(low * 2, high * 2):
                angle = k / 2
                y, z = rib(x, angle, 0.4)
                sag = 0.9 * math.sin(math.pi * (x - a) / (b - a))
                y, zz = round(y - sag), round(ZC + side * z)
                block = "wood" if (i + side) % 3 == 0 else "roof"
                edge = k < low * 2 + 4
                put(x, y, zz, "trim" if edge else block, over=False)

# The sword that did it, down through the spine and into the floor
def blade(y):
    return 15.5 + (y - 1) * 0.02, 17.5 - (y - 1) * 0.1


for y in range(1, 39):
    cx, cz = blade(y)
    z = round(cz)
    if y <= 30:
        w = 2 if y > 4 else 1 if y > 1 else 0
        for x in range(round(cx) - w, round(cx) + w + 1):
            d.set(x, y, z, "polished_deepslate" if abs(x - round(cx)) == w and y > 4 else "smooth_basalt" if x == round(cx) else "polished_basalt[axis=y]")
            if z != round(blade(y + 1)[1]):
                d.set(x, y, z - 1, "polished_basalt[axis=y]")
    elif y <= 32:
        w = 6 if y == 31 else 5
        d.box(round(cx) - w, y, z - 1, round(cx) + w, y, z + 1, "gilded_blackstone" if y == 31 else "trim")
        if y == 32:
            for s in (-1, 1):
                d.box(round(cx) + s * 6, 31, z - 1, round(cx) + s * 6, 34, z + 1, "trim")
                d.set(round(cx) + s * 6, 35, z, BONE)
    else:
        d.box(round(cx) - 1, y, z - 1, round(cx) + 1, y, z, "red_nether_bricks" if y % 2 else "polished_blackstone")
        if y == 38:
            d.box(round(cx) - 1, 38, z - 1, round(cx) + 1, 39, z, "gilded_blackstone")
            d.box(round(cx), 40, z - 1, round(cx), 40, z, "crying_obsidian")

# ------------------------------------------------------------------------------------------------ The folded wing, a canopy

WRIST, TIPS = (20.5, 15.5, 28.5), [(7.5, 6.5, 29), (8.5, 5.5, 37.5), (17.5, 6, 40)]
bone([(27, 18, 24), (24.5, 19.5, 27), WRIST], 1.4, 1.2)
for tip, foot in zip(TIPS, ((6.2, 1, 30), (7, 1, 38.6), (18, 1, 41.5))):
    middle = tuple((a + b) / 2 + (1.4 if k == 1 else 0) for k, (a, b) in enumerate(zip(WRIST, tip)))
    bone([WRIST, middle, tip, foot], 1.05, 0.7)
bone([WRIST, (22, 18.5, 30.5), (22.5, 20.5, 33)], 0.9, 0.4)           # The thumb claw
for a, b in zip(TIPS, TIPS[1:]):
    for i in range(61):
        for j in range(61 - i):
            u, v = i / 60, j / 60
            w = 1 - u - v
            p = [w * W + u * A + v * B for W, A, B in zip(WRIST, a, b)]
            sag = 3.2 * (u * v * 4) * 0.6 + 1.0 * w * (1 - w) * 4 * 0.2
            out = (u + v)
            if out > 0.985 and (i % 7 < 2):
                continue
            put(round(p[0]), round(p[1] - sag), round(p[2]), "roof" if (round(p[0]) + round(p[2])) % 11 else "wood", over=False)

# ------------------------------------------------------------------------------------------------ The skull

SX = 35.5


def skull(x, y, z, thin=0.0):
    """Inside the head, seen from outside. `thin` moves the surface inwards."""
    u = abs(x - SX)
    case = (u / (7.9 - thin)) ** 2 + ((z - 32.3) / (6.4 - thin)) ** 2 + (max(0, y - 8) / (7.0 - thin)) ** 2 <= 1
    face = 34 <= z <= 38.4 - thin and u <= 7.6 - thin - max(0, y - 10) ** 1.5 * 0.5 and 5 + thin <= y <= 13.4 - thin
    return case or face


for x in range(27, 44):
    for y in range(1, 16):
        for z in range(25, 40):
            if skull(x, y, z):
                if skull(x, y, z, 1.25):
                    d.clear(x, y, z, x, y, z)
                elif y > 4:
                    d.set(x, y, z, BONE)
                elif z < 38:                                        # The head rests on walls; it was too low for customers
                    d.set(x, y, z, "foundation" if y == 1 else "accent" if (x + z) % 5 == 0 else "wall")
EYE = {(5, 11), (6, 11), (3, 10), (4, 10), (5, 10), (6, 10), (2, 9), (3, 9), (4, 9), (5, 9), (6, 9), (2, 8), (3, 8), (4, 8), (5, 8)}
BROW = [(1, 10), (2, 11), (3, 11), (4, 12), (5, 12), (6, 12), (7, 12), (7, 11), (6, 13)]
CHEEK = [(7, 10), (7, 9), (6, 8), (7, 8), (5, 7), (6, 7), (4, 7), (7, 7), (6, 6), (5, 6), (3, 7), (2, 7)]
for west in (True, False):
    m = (lambda u: 35 - u) if west else (lambda u: 36 + u)
    for u, y in EYE:                                                # Something still burns in the sockets
        d.clear(m(u), y, 37, m(u), y, 41)
        d.set(m(u), y, 37, "shroomlight" if (u, y) in ((3, 9), (4, 9), (4, 10)) else "orange_stained_glass" if (u, y) in ((5, 10), (3, 8), (4, 8), (5, 9), (3, 10)) else "blackstone")
        if d.get(m(u), y, 36):
            d.clear(m(u), y, 36, m(u), y, 36)
    for u, y in BROW:
        for z in (38, 39, 40) if y < 13 else (38,):
            d.set(m(u), y, z, BONE)
    for u, y in CHEEK:
        d.set(m(u), y, 38, BONE); d.set(m(u), y, 39, BONE)
    for z in range(39, 44):                                         # The snout
        for u in range(0, 6):
            for y in range(5, 10):
                if u <= 4.6 - (z - 39) * 0.32 - max(0, y - 6) * 0.55 and y <= 9.4 - (z - 39) * 0.55:
                    d.set(m(u), y, z, BONE)
    for u, y in ((0, 7), (1, 7), (0, 8), (1, 6)):                   # The hole where the nose was
        for z in (41, 42, 43):
            d.clear(m(u), y, z, m(u), y, z)
        d.set(m(u), y, 41, "blackstone")
    for u, z, long in ((1, 43, 1), (3, 43, 3), (2, 42, 1), (4, 41, 2), (4, 39, 1)):              # Teeth, and gaps between them
        for y in range(long):
            d.set(m(u), 4 - y, z, BONE)
        if long > 1:
            d.set(m(u), 4 - long, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")
    for z in range(37, 44):                                         # The lower jaw has come loose and lies flat
        u = 6 if z < 40 else 5
        d.set(m(u), 1, z, BONE)
        if z == 38:
            d.box(m(6), 1, z, m(6), 4, z, BONE)
        elif z % 2:
            d.set(m(u), 2, z, BONE); d.set(m(u), 3, z, "pointed_dripstone[thickness=tip,vertical_direction=up]")
    d.box(m(7), 2, 32, m(7), 3, 33, "red_stained_glass_pane")
    if west:                                                        # On the other side the plot ends
        d.box(27, 4, 31, 27, 4, 34, "roof_slab[type=bottom]")
    side = -1 if west else 1
    bone([(35.5 + side * 5, 13, 31), (35.5 + side * 6.6, 17, 29), (35.5 + side * 6.4, 22, 28), (35.5 + side * 4, 27, 29.5)], 1.9, 0.6, block="trim")          # Horns
d.clear(33, 1, 36, 38, 4, 38)
d.box(32, 1, 37, 32, 4, 38, "trim"); d.box(39, 1, 37, 39, 4, 38, "trim")
d.box(32, 0, 36, 39, 0, 43, "nether_wart_block"); d.box(34, 0, 38, 37, 0, 43, "red_terracotta")           # The tongue is the doormat

# ------------------------------------------------------------------------------------------------ The tavern in it

for x in range(28, 44):
    for z in range(26, 39):
        if skull(x, 3, z, 1.25):
            d.set(x, 0, z, check("crimson_planks", "stripped_crimson_stem[axis=x]")(x, 0, z))
        if skull(x, 6, z, 1.25) and z < 37:
            d.set(x, 6, z, "wood")
        if skull(x, 12, z, 2.2) and (x, z) in ((33, 32), (38, 32)):
            y = min(y for y in range(9, 17) if d.get(x, y, z)) - 1
            d.box(x, 10, z, x, y, z, CHAIN); d.set(x, 9, z, "soul_lantern[hanging=true]")
d.clear(36, 1, 24, 37, 2, 28)                                       # The back door, under the neck
d.box(35, 1, 26, 35, 3, 26, "trim"); d.box(38, 1, 26, 38, 3, 26, "trim"); d.box(35, 3, 26, 38, 3, 26, "trim"); d.box(36, 0, 24, 37, 0, 28, "paving")
d.flight(32, 1, 29, "east", 6, material="wood", under="wood")
for x in range(32, 37):
    d.set(x, 7, 30, "wood_fence")
d.set(31, 7, 30, "wood_fence")
for z in range(31, 36):                                             # The bar
    d.set(38, 1, z, "wood_slab[type=top]" if z % 2 else "crimson_planks")
    if z > 31:
        d.set(37, 1, z, "wood_fence" if z % 2 == 0 else "air") if z % 2 == 0 else None
        if z % 2 == 0:
            d.set(37, 2, z, "crimson_pressure_plate")
d.set(38, 1, 35, "wood"); d.set(39, 1, 35, "wood_slab[type=top]")
d.set(38, 2, 32, "flower_pot"); d.set(38, 2, 33, "candle[candles=2,lit=true]"); d.set(38, 2, 35, "flower_pot"); d.set(38, 2, 34, "bell[attachment=floor,facing=west]")
for z in range(30, 35):
    if d.get(41, 1, z) is None:
        d.set(41, 1, z, "barrel[facing=west]"); d.set(41, 2, z, "barrel[facing=west]" if z % 2 else "crimson_shelf[facing=west]"); d.set(41, 3, z, "crimson_shelf[facing=west]")
d.set(41, 4, 32, "dead_brain_coral_block")                          # Speciality of the house
d.set(40, 1, 30, "brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]"); d.loot(39, 1, 30, "kitchen", "south")
for x, z in ((32, 32), (32, 35)):
    d.set(x, 1, z, "wood_fence"); d.set(x, 2, z, "wood_pressure_plate")
    d.set(x - 1, 1, z, stairs("wood", "west")); d.set(x + 1, 1, z, stairs("wood", "east")); d.set(x, 1, z - 1, stairs("wood", "north"))
d.set(33, 5, 33, LAMP); d.set(37, 5, 33, LAMP); d.set(35, 5, 37, "soul_lantern[hanging=true]") if d.get(35, 6, 37) else None
for x in (31, 40):                                                  # Upstairs, tables behind the eyes
    d.set(x, 7, 35, "wood_fence"); d.set(x, 8, 35, "wood_pressure_plate")
    d.set(x, 7, 34, stairs("wood", "north"))
d.set(32, 7, 35, stairs("wood", "east")); d.set(39, 7, 35, stairs("wood", "west"))
d.box(35, 7, 34, 36, 7, 34, "wood_slab[type=top]"); d.set(35, 8, 34, "dead_brain_coral_block"); d.set(36, 8, 34, "candle[candles=4,lit=true]")
d.set(34, 7, 34, stairs("wood", "west")); d.set(37, 7, 34, stairs("wood", "east"))
d.loot(41, 7, 32, "home", "west"); d.set(30, 7, 32, "decorated_pot[facing=east]"); d.set(41, 7, 31, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ Stalls


def stall(x1, x2, z, front, light, dark, post="wood_fence"):
    """Three deep. `z` is the row of the counter; the awning leans out over it. Returns the rows behind the counter."""
    back = -1 if front == "south" else 1
    for x in (x1, x2):
        d.box(x, 1, z, x, 3, z, post); d.box(x, 1, z + 3 * back, x, 4, z + 3 * back, post)
    for x in range(x1, x2 + 1):                                     # The awning: thin, striped, with a fringe
        block = light if (x - x1) % 2 else dark
        for row, y, half in ((0, 4, "bottom"), (back, 4, "top"), (2 * back, 5, "bottom"), (3 * back, 5, "bottom")):
            d.set(x, y, z + row, f"{block}_trapdoor[facing={front},half={half},open=false]")
        d.set(x, 4, z - back, f"{block}_trapdoor[facing={front},half=bottom,open=true]")
        if x1 < x < x2 - 1:
            d.set(x, 1, z, "wood_slab[type=top]")
    d.set(x1, 4, z + 3 * back, post); d.set(x2, 4, z + 3 * back, post)
    return z + back, z + 2 * back, z + 3 * back


# Bones, sorted
a, b, c = stall(14, 19, 14, "south", "iron", "crimson")
d.set(15, 2, 14, "skeleton_skull[rotation=0]"); d.set(16, 2, 14, "skeleton_skull[rotation=1]"); d.set(17, 2, 14, "wither_skeleton_skull[rotation=15]")
for x, h in ((15, 1), (16, 2), (17, 2), (18, 1)):
    d.box(x, 1, c, x, h, c, OLD if x % 2 else "bone_block[axis=z]")
d.set(18, 1, b, "barrel[facing=up]"); d.set(18, 2, b, "skeleton_skull[rotation=5]")
# Souls, by the lantern. The good ones are kept in the cage.
a, b, c = stall(21, 25, 14, "south", "warped", "waxed_oxidized_copper")
for x in (22, 23, 24):
    d.set(x, 3, 15, "soul_lantern[hanging=true]"); d.set(x, 3, 14, "soul_lantern[hanging=true]") if x != 23 else None
    d.set(x, 1, c, "soul_sand"); d.set(x, 2, c, "soul_lantern[hanging=false]")
d.set(22, 2, 14, "soul_lantern[hanging=false]"); d.set(23, 2, 14, "flower_pot")
# Fungus
a, b, c = stall(7, 11, 21, "north", "crimson", "warped")
for x, bed, plant in ((8, "crimson_nylium", "crimson_fungus"), (9, "warped_nylium", "warped_fungus"), (10, "crimson_nylium", "crimson_roots")):
    d.set(x, 1, c, bed); d.set(x, 2, c, plant)
d.set(8, 2, 21, "warped_fungus"); d.set(9, 2, 21, "crimson_fungus"); d.set(7, 1, 20, "shroomlight"); d.set(11, 1, 20, "red_mushroom_block"); d.set(11, 2, 20, "brown_mushroom_block")
# Limbs, second hand, sorted by left and right
a, b, c = stall(13, 18, 22, "north", "waxed_exposed_copper", "crimson")
for x, block in ((14, "bone_block[axis=y]"), (15, "stripped_crimson_hyphae[axis=y]"), (16, "pink_terracotta"), (17, "bone_block[axis=y]")):
    d.set(x, 4, c, CHAIN); d.set(x, 3, c, block) ; d.set(x, 2, c, "waxed_copper_bars" if x % 2 else BARS)
d.set(14, 2, 22, "lightning_rod[facing=north]"); d.set(15, 2, 22, "lightning_rod[facing=north]"); d.set(16, 2, 22, "piglin_head[rotation=8]")
d.set(13, 1, 21, "barrel[facing=up]"); d.set(13, 2, 21, "end_rod[facing=up]"); d.set(18, 1, 21, "barrel[facing=up]"); d.set(18, 2, 21, "lightning_rod[facing=up]")
# Trinkets with something wrong with them
a, b, c = stall(28, 32, 21, "north", "iron", "warped")
d.set(29, 2, 21, "decorated_pot[facing=north]"); d.set(30, 2, 21, "heavy_core"); d.set(28, 1, 20, "carved_pumpkin[facing=north]")
d.set(29, 1, c, "crying_obsidian"); d.set(30, 1, c, "lodestone"); d.set(31, 1, c, "gilded_blackstone"); d.set(29, 2, c, "amethyst_cluster[facing=up]"); d.set(30, 2, c, "wither_skeleton_skull[rotation=8]"); d.set(31, 2, c, "candle[candles=3,lit=true]")
d.set(32, 1, 20, "polished_blackstone"); d.set(32, 2, 20, "respawn_anchor[charges=1]")
d.loot(31, 1, 22, "shop", "north")

# The auction, round the blade
d.box(12, 1, 17, 19, 1, 18, "trim"); d.box(12, 1, 16, 19, 1, 16, stairs("trim", "south")); d.box(12, 1, 19, 19, 1, 19, stairs("trim", "north"))
for y in range(1, 5):
    cx, cz = blade(y)
    for x in range(14, 19):
        if abs(x - round(cx)) <= (0 if y == 1 else 1 if y < 5 else 2):
            d.set(x, y, round(cz), "smooth_basalt" if x == round(cx) else "polished_deepslate")
d.set(13, 2, 18, "lectern[facing=south]"); d.set(18, 2, 18, "bell[attachment=floor,facing=south]"); d.set(18, 2, 17, "wood"); d.set(12, 2, 17, "skeleton_skull[rotation=6]")

# The money changer: a strongbox with a window
d.box(28, 0, 14, 32, 0, 18, "polished_blackstone")
d.walls(28, 1, 14, 32, 4, 18, "accent")
for x, z in ((28, 14), (32, 14), (28, 18), (32, 18)):
    d.box(x, 1, z, x, 5, z, "trim"); d.set(x, 6, z, BONE)
d.box(28, 5, 14, 32, 5, 18, "trim"); d.box(29, 6, 15, 31, 6, 17, "roof_slab[type=bottom]"); d.set(30, 6, 16, "gold_block"); d.set(30, 7, 16, "wither_skeleton_skull[rotation=4]")
d.box(28, 2, 15, 28, 3, 17, "waxed_exposed_copper_bars"); d.set(28, 2, 16, "air"); d.box(27, 1, 15, 27, 1, 17, "trim_slab[type=top]")
d.clear(28, 2, 16, 28, 2, 16)
d.clear(31, 1, 18, 31, 2, 18); d.door(31, 1, 18, "north")
d.set(31, 1, 15, "gold_block"); d.set(30, 1, 15, "raw_gold_block"); d.set(31, 2, 15, "gold_block"); d.set(29, 1, 15, "heavy_core"); d.loot(31, 1, 16, "treasure", "west"); d.set(29, 1, 17, stairs("wood", "south")); d.set(30, 4, 16, LAMP)

# ------------------------------------------------------------------------------------------------ Storerooms and the gallery on their roof

for i, (x1, x2) in enumerate(ROOMS):
    d.set((x1 + x2) // 2, 5, 7, LAMP)
    d.set((x1 + x2) // 2, 6, 7, "floor")
x1, x2 = ROOMS[0]                                                   # Mushrooms like it dark
for x in range(6, 11):
    d.set(x, 1, 5, "crimson_nylium" if x % 2 else "warped_nylium"); d.set(x, 2, 5, "crimson_fungus" if x % 2 else "warped_fungus"); d.set(x, 3, 5, slab("wood", top=True)) if x not in (7, 8, 9) else None
d.set(6, 1, 7, "composter"); d.set(6, 1, 8, "composter"); d.set(10, 1, 7, "brown_mushroom_block"); d.loot(10, 1, 6, "warehouse", "west")
for x in range(12, 17):                                             # Bones, unsorted
    if x != 14:
        d.set(x, 1, 5, OLD); d.set(x, 2, 5, "bone_block[axis=z]" if x % 2 else OLD)
d.set(12, 1, 6, OLD); d.set(12, 1, 7, "bone_block[axis=z]"); d.set(12, 2, 6, "skeleton_skull[rotation=4]"); d.set(16, 1, 6, OLD); d.set(16, 2, 6, "skeleton_skull[rotation=13]"); d.set(12, 1, 8, "grindstone[face=floor,facing=east]")
d.box(18, 1, 5, 22, 1, 5, "wood_slab[type=top]"); d.set(19, 2, 5, "stonecutter[facing=south]"); d.set(21, 2, 5, "bone_block[axis=x]"); d.set(18, 1, 7, "anvil[facing=north]")     # Limbs being fitted
d.set(22, 1, 7, "smooth_quartz_slab[type=bottom]"); d.set(22, 1, 8, "smooth_quartz_slab[type=bottom]"); d.set(18, 1, 8, "barrel[facing=up]"); d.loot(18, 1, 6, "tools", "east"); d.set(22, 1, 6, "polished_blackstone"); d.set(22, 2, 6, "lightning_rod[facing=up]")
for x in (24, 25, 27, 28):                                          # Souls in stock, behind bars
    d.set(x, 1, 5, "soul_soil"); d.set(x, 2, 5, "soul_lantern[hanging=false]"); d.set(x, 1, 6, BARS); d.set(x, 2, 6, BARS); d.set(x, 3, 5, "soul_soil"); d.set(x, 4, 5, "soul_lantern[hanging=false]")
d.set(24, 1, 8, "barrel[facing=up]"); d.set(24, 2, 8, "decorated_pot[facing=east]")
d.box(31, 1, 6, 33, 1, 6, "wood_slab[type=top]"); d.set(32, 1, 5, stairs("wood", "north")); d.set(31, 2, 6, "candle[candles=2,lit=false]"); d.set(33, 2, 6, "flower_pot")       # The market office
d.set(30, 1, 5, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_3_occupied=true]"); d.set(30, 2, 5, "bookshelf"); d.set(34, 1, 5, "bookshelf"); d.set(34, 2, 5, "bookshelf"); d.loot(34, 1, 8, "office", "west"); d.set(30, 1, 8, stairs("wood", "west"))

for x, wood in ((10, "crimson"), (15, "warped"), (20, "crimson")):  # Better shops upstairs: kiosks against the parapet
    d.box(x - 1, 7, 4, x + 1, 9, 4, wood + "_planks")
    d.box(x - 1, 10, 4, x + 1, 10, 6, wood + "_slab[type=bottom]")
    d.set(x - 1, 7, 6, wood + "_fence"); d.set(x + 1, 7, 6, wood + "_fence"); d.set(x - 1, 8, 6, wood + "_fence"); d.set(x + 1, 8, 6, wood + "_fence"); d.set(x - 1, 9, 6, wood + "_fence"); d.set(x + 1, 9, 6, wood + "_fence")
    d.set(x, 7, 6, wood + "_slab[type=top]")
    d.set(x + 1, 7, 5, "barrel[facing=up]")
d.set(10, 8, 6, "decorated_pot[facing=south]"); d.set(15, 8, 6, "bell[attachment=floor,facing=south]"); d.set(20, 8, 6, "wither_skeleton_skull[rotation=0]")
d.loot(14, 7, 5, "shop", "east")
for x in (29, 32):                                                  # A place to sit with a hot drink above the crowd
    d.set(x, 7, 6, "wood_fence"); d.set(x, 8, 6, "wood_pressure_plate"); d.set(x - 1, 7, 6, stairs("wood", "west")); d.set(x + 1, 7, 6, stairs("wood", "east"))
d.set(30, 7, 4, "polished_blackstone_bricks"); d.set(31, 7, 4, "polished_blackstone_bricks"); d.set(30, 8, 4, "brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]"); d.set(31, 8, 4, "flower_pot"); d.set(33, 7, 4, "cauldron")

# The lookout under the spine, from where the thief-taker watched the crowd
d.box(26, 1, 10, 26, 19, 10, "wood_log")
for y in range(7, 19):
    d.set(26, y, 9, "ladder[facing=north]")
d.clear(26, 7, 8, 26, 9, 8)
d.box(24, 17, 10, 28, 17, 14, "wood"); d.clear(26, 18, 10, 26, 19, 10); d.set(26, 17, 10, "wood")
for x in range(24, 29):
    for z in range(10, 15):
        if (x in (24, 28) or z in (10, 14)) and (x, z) != (26, 10):
            d.set(x, 18, z, "wood_fence")
for x, z in ((24, 14), (28, 14), (24, 10), (28, 10)):
    for y in range(19, 26):
        if d.get(x, y, z) is not None:
            break
        d.set(x, y, z, CHAIN)
d.loot(27, 18, 13, "treasure", "north"); d.set(25, 18, 13, stairs("wood", "west")); d.set(25, 18, 11, "skeleton_skull[rotation=2]")

# ------------------------------------------------------------------------------------------------ Under the wing, and round about

a, b, c = stall(9, 13, 32, "south", "waxed_exposed_copper", "warped")        # Rags, spoons, single shoes
d.set(10, 2, 32, "decorated_pot[facing=south]"); d.set(11, 2, 32, "flower_pot"); d.set(9, 1, 30, "barrel[facing=up]"); d.set(12, 1, 29, "polished_blackstone"); d.set(11, 1, 29, "barrel[facing=south]")
d.set(15, 0, 34, "blackstone"); d.set(15, 1, 34, "soul_campfire[facing=south,lit=true]"); d.set(14, 1, 34, "cauldron"); d.set(16, 1, 34, "polished_blackstone_bricks"); d.set(16, 2, 34, "flower_pot")       # The soup kitchen
for x, z, s in ((13, 36, "south"), (15, 36, "south"), (16, 36, "south"), (12, 35, "west")):
    d.set(x, 1, z, stairs("polished_blackstone", s))
for x, z in ((19, 42), (27, 42), (19, 29), (27, 27)):                # Lamps along the way in
    if d.get(x, 1, z) is None:
        d.box(x, 1, z, x, 2, z, "trim_wall"); d.set(x, 3, z, "soul_lantern[hanging=false]")
for x, z in ((41, 23), (42, 23), (42, 24), (39, 23)):
    d.set(x, 1, z, "wood"); 
d.set(42, 2, 23, "wood"); d.set(41, 1, 24, "barrel[facing=up]")
for x, z in ((12, 13), (22, 19), (24, 19), (10, 17)):                # Lamps hang from the ribs
    y = next((y for y in range(8, 26) if d.get(x, y, z) is not None), None)
    if y:
        d.box(x, 9, z, x, y - 1, z, CHAIN); d.set(x, 8, z, LAMP)
bone([(24, 1, 27.5), (27, 1.2, 31), (27.3, 1, 36)], 0.95, 0.7)       # The missing rib: a bench for whoever waits
for x, z in ((1, 4), (1, 12), (42, 1), (30, 1), (14, 1)):
    d.box(x, 1, z, x, 2, z, "trim_wall"); d.set(x, 3, z, "soul_lantern[hanging=false]")
d.box(2, 1, 7, 2, 1, 9, "wood"); d.set(2, 2, 8, "wood"); d.set(3, 1, 9, "barrel[facing=up]")
# Everything on this side costs one coin
for x, z, block in ((10, 38, "barrel[facing=up]"), (11, 38, "wood"), (12, 38, "wood"), (12, 39, "barrel[facing=south]"), (13, 38, "polished_blackstone"), (14, 39, "wood_slab[type=bottom]"), (15, 39, "wood_slab[type=bottom]")):
    put(x, 1, z, block, over=False)
for x, z, block in ((10, 38, "flower_pot"), (11, 38, "decorated_pot[facing=south]"), (12, 38, "skeleton_skull[rotation=14]"), (13, 38, "lightning_rod[facing=up]")):
    put(x, 2, z, block, over=False)
for x in (4, 5, 6):                                                 # A cage by the tail, its door open, whatever it held long gone
    for z in (24, 25, 26):
        if (x, z) not in ((5, 25), (6, 25)):
            d.box(x, 1, z, x, 2, z, BARS) if d.get(x, 1, z) is None else None
        d.set(x, 3, z, "wood_slab[type=bottom]") if d.get(x, 3, z) is None else None
put(5, 1, 25, "bone_block[axis=x]", over=False)
d.save()
