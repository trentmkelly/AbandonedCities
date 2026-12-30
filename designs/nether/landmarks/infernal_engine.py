"""The Infernal Engine: the machine that powers the city, too large and half alive. It crouches over its plot like a beast.

  Front    two forelegs with claws: lava turbines in the west one, the canteen and the sleeping cages in the east one
  Middle   a maw of teeth and ribs with the furnace heart hanging in it; above it the bridge, a head with gauges for eyes
           and chimneys for horns; gearwheels for shoulders
  Back     the long boiler: engine hall on a machine bed full of crawlways | crankshaft and pistons | bellows for lungs
           and at the very end the firebox, where the coal goes in

Layers: machine bed 0 (crawlways 5), engine hall 9, gallery and gantry to the heart 16, bridge 32, spine walk 31.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("infernal_engine", "Infernal Engine", world="nether")
R = d.random

C = 39.5                                      # The axis of the beast, between columns 39 and 40
BY, BR = 17, 13                               # Axis and radius of the boiler
BONE, FLESH, GLOW = "bone_block[axis=y]", "nether_wart_block", "shroomlight"
BRASS, BRASS_PLAIN = "waxed_exposed_cut_copper", "waxed_exposed_copper"
STEEL, TUBE = "polished_deepslate", "polished_basalt"
PLATE = "paving"
BARS, RAIL = "iron_bars", "waxed_exposed_copper_bars"
LAMP = "redstone_lamp"
CHAIN = "iron_chain[axis={}]"
DARK = "polished_blackstone"
GRATE = "waxed_exposed_copper_grate"


# ------------------------------------------------------------------------------------------------ Tools

def put(x, y, z, block, over=True):
    if 0 <= x < 80 and 0 <= z < 80 and (over or d.get(x, y, z) is None):
        d.set(x, y, z, block)


def curve(points, step=0.35):
    """Points along a smooth line through all of these."""
    ends = [points[0]] + list(points) + [points[-1]]
    result = []
    for a, b, c, e in zip(ends, ends[1:], ends[2:], ends[3:]):
        count = max(2, int(math.dist(b, c) / step))
        for i in range(count):
            t = i / count
            result.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                                for p, q, r, s in zip(a, b, c, e)))
    return result + [tuple(points[-1])]


def tube(points, r1, r2=None, block=FLESH, ring=None, every=6, over=False, lowest=0):
    """A round pipe through these points, from radius r1 to r2, with a flange now and then."""
    path = curve(points)
    r2 = r1 if r2 is None else r2
    far, last, rings = 0, path[0], []
    for i, p in enumerate(path):
        far += math.dist(p, last)
        last = p
        r = r1 + (r2 - r1) * i / len(path)
        if ring and far >= every * (len(rings) + 1):
            rings.append((p, r + 0.75, path[max(0, i - 1)]))
        ball(p, r, block, over, lowest)
    for p, r, before in rings:
        n = [a - b for a, b in zip(p, before)]
        size = math.hypot(*n) or 1
        n = [a / size for a in n]
        for x, y, z in near(p, r + 1):
            v = (x - p[0], y - p[1], z - p[2])
            along = sum(a * b for a, b in zip(v, n))
            if abs(along) <= 0.6 and math.sqrt(max(0, sum(a * a for a in v) - along ** 2)) <= r and y >= lowest:
                old = d.get(x, y, z)
                if over or old is None or old == block:
                    put(x, y, z, ring)


def near(p, r):
    return ((x, y, z) for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1) for y in range(math.floor(p[1] - r), math.ceil(p[1] + r) + 1)
            for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1))


def ball(p, r, block, over=True, lowest=0):
    for x, y, z in near(p, r):
        if y >= lowest and math.dist((x, y, z), p) <= r:
            put(x, y, z, block, over)


def both(draw):
    """Draws something for the west and again, mirrored, for the east. `draw` gets m(x), which gives the column, and s."""
    draw(lambda x: x, 1)
    draw(lambda x: 79 - x, -1)


def side_of(name, s):
    return name if s == 1 or name in ("north", "south") else opposite(name)


def gear(cx, cy, z1, z2, radius, teeth, phase=0.0, spokes=6, tooth=2.2, rim=2.6, hub=3.2):
    """An upright gearwheel that faces north and south."""
    for x in range(math.floor(cx - radius - tooth), math.ceil(cx + radius + tooth) + 1):
        for y in range(max(1, math.floor(cy - radius - tooth)), math.ceil(cy + radius + tooth) + 1):
            dx, dy = x - cx, y - cy
            r, a = math.hypot(dx, dy), math.atan2(dy, dx) / math.tau
            if r <= radius + tooth:
                for z in range(z1, z2 + 1):
                    face = z in (z1, z2)
                    if r > radius:
                        if ((a + phase) * teeth) % 1 < 0.54:
                            put(x, y, z, BRASS)
                    elif r > radius - rim:
                        put(x, y, z, "roof")
                    elif r <= hub:
                        put(x, y, z, BRASS if r > hub - 1 else "trim")
                    elif not face:
                        # Spokes that grow wider towards the hub
                        off = abs(((a + phase) * spokes) % 1 - 0.5) * math.tau / spokes * r
                        if off < 1.1 + 0.5 * (1 - r / radius):
                            put(x, y, z, "roof")


def dial(side, plane, a, y, r, needle=60, face="white_concrete"):
    """A pressure gauge on a wall. The needle is in degrees from upright, clockwise as you look at it. Red from 40 on."""
    dx, dz = SIDES[side]
    flip = {"south": 1, "north": -1, "east": -1, "west": 1}[side]
    for u in range(math.floor(-r - 1), math.ceil(r + 1) + 1):
        for v in range(math.floor(-r - 1), math.ceil(r + 1) + 1):
            au, av = a + u, y + v
            u0, v0 = au - a, av - y
            dist = math.hypot(u0, v0)
            if dist > r + 0.9:
                continue
            angle = math.degrees(math.atan2(u0 * flip, v0))
            if dist > r - 0.1:
                block, out = BRASS_PLAIN, 1
            elif 40 < angle < 140 and dist > 1.2:
                block, out = "red_concrete", 0
            else:
                block, out = face, 0
            x, z = (plane + dx * out, au) if dx else (au, plane + dz * out)
            put(int(x), int(av), int(z), block)
    for i in range(int(2 * r)):
        t = i / 2 - 0.5
        u, v = t * math.sin(math.radians(needle)) * flip, t * math.cos(math.radians(needle))
        x, z = (plane, round(a + u)) if dx else (round(a + u), plane)
        put(int(x), round(y + v), int(z), "black_concrete" if t < 0.6 else "red_concrete")


def ring_z(z, cx, cy, inner, outer, block, low=-99, high=99):
    """A ring across the beast: every block of this slice whose middle lies between these distances."""
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for y in range(max(low, math.floor(cy - outer)), min(high, math.ceil(cy + outer)) + 1):
            if inner < math.hypot(x - cx, y - cy) <= outer:
                put(x, y, z, block)


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 79, 0, 79, "paving")
d.box(1, 0, 1, 78, 0, 78, "cobbles")
d.box(22, 0, 60, 57, 0, 78, "paving")
d.box(36, 0, 60, 43, 0, 79, "road")
d.box(35, 0, 60, 35, 0, 79, "paving_2")
d.box(44, 0, 60, 44, 0, 79, "paving_2")
d.box(1, 0, 1, 78, 0, 5, "road")
d.box(1, 0, 40, 5, 0, 78, "road")
d.box(74, 0, 40, 78, 0, 78, "road")
for x in range(80):
    for z in range(80):
        if d.get(x, 0, z) == "cobbles" and R.random() < 0.06:
            d.set(x, 0, z, "paving_2")

# ------------------------------------------------------------------------------------------------ Machine bed

X1, X2, Z1, Z2 = 24, 55, 8, 60
d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
d.box(X1, 1, Z1, X2, 9, Z2, "foundation")
for z in range(Z1, Z2 + 1):
    for x in (X1, X2):
        d.set(x, 9, z, "trim")
        if z % 6 == 2:                                             # Buttresses like clenched knuckles
            out = -1 if x == X1 else 1
            for y in range(1, 9):
                d.set(x + out, y, z, "accent")
                d.set(x + out, y, z + 1, "accent")
            for zz in (z, z + 1) if x == X1 or z > 40 else ():     # The alley beside the lungs is narrow
                d.box(x + 2 * out, 1, zz, x + 2 * out, 5, zz, "accent")
                d.set(x + 2 * out, 6, zz, stairs("trim", "east" if out < 0 else "west"))
                d.set(x + out, 9, zz, stairs("trim", "east" if out < 0 else "west"))
for x in range(X1, X2 + 1):
    for z in (Z1, Z2):
        d.set(x, 9, z, "trim")

# ------------------------------------------------------------------------------------------------ Boiler

for z in range(Z1, 44):
    band = (z - Z1) % 7 in (0, 1)
    ring_z(z, C, BY, BR - 1.1, BR + (0.85 if band else 0.2), "trim" if band else "wall", low=9)
    for x in range(28, 52):                                         # Air first: what lies inside is cut out of the bed
        for y in range(10, 31):
            if math.hypot(x - C, y - BY) <= BR - 1.1:
                d.clear(x, y, z, x, y, z)
    if band:
        for k in range(12):                                         # Bolts on the bands
            a = math.tau * (k + 0.5) / 24
            for x in (C - (BR + 1.4) * math.cos(a), C + (BR + 1.4) * math.cos(a)):
                y = round(BY + (BR + 1.4) * math.sin(a))
                if k % 2 == z % 2 and y > 12:
                    put(round(x), y, z, slab("trim"), over=False)
# A belt of plates of another colour along the flanks
for z in range(Z1 + 2, 43):
    if (z - Z1) % 7 not in (0, 1):
        for x in (26, 53):
            for y in (15, 16, 17, 18, 19):
                if d.get(x, y, z) == "wall":
                    d.set(x, y, z, "accent")
        for x in (27, 52):
            if (z - Z1) % 7 in (3, 5):
                for y in (21, 22):
                    if d.get(x, y, z):
                        d.set(x, y, z, "red_stained_glass")

d.box(31, 9, 13, 48, 9, 43, lambda x, y, z: "paving_2" if (x + z) % 4 == 0 or x in (31, 48) else PLATE)

# The bulkhead towards the heart
for z in (43,):
    for x in range(26, 54):
        for y in range(10, 31):
            r = math.hypot(x - C, y - BY)
            if r <= BR + 0.2:
                d.set(x, y, z, "accent" if r < BR - 2 else "trim")
# The bulkhead towards the fire, and the end of the boiler, a shallow dome
ring_z(13, C, BY, -1, BR - 1, "accent", low=10)
for z, r in ((8, BR - 0.3), (7, BR - 1.6), (6, BR - 4.2)):
    ring_z(z, C, BY, -1, r, "wall", low=9)
for z in (9, 10, 11, 12):
    ring_z(z, C, BY, -1, BR - 1.1, "blackstone", low=10)

# ------------------------------------------------------------------------------------------------ Firebox at the back

for x in range(34, 46):                                            # The hole all the way through, round like a mouth
    for y in range(10, 20):
        r = math.hypot((x - C) / 1.15, y - 14)
        if r <= 4.6:
            for z in range(5, 14):
                d.clear(x, y, z, x, y, z)
        if 4.6 < r <= 5.6:
            d.set(x, y, 5, BRASS)
            d.set(x, y, 6, BRASS)
            d.set(x, y, 13, BRASS)
for x in range(34, 46):                                            # The fire: a heap of embers with flames on top
    for z in range(8, 12):
        d.set(x, 9, z, "magma_block")
        high = round(3.4 - abs(x - C) * 0.5 + 0.8 * math.sin(x * 2.1 + z * 1.7) - (z in (8, 11)))
        for y in range(10, 10 + high):
            if d.get(x, y, z) is None:
                d.set(x, y, z, GLOW if (x * 5 + y * 3 + z * 7) % 4 == 0 else "blackstone" if (x + y * 2 + z) % 5 == 0 else "magma_block")
        y = 10 + max(0, high)
        if d.get(x, y, z) is None and d.get(x, y - 1, z) == "magma_block":
            d.set(x, y, z, "fire")
for x in range(35, 45):                                            # Teeth on both sides of the fire
    for z in (6, 13):
        if x % 2:
            d.set(x, 10, z, "bone_block[axis=y]")
            d.set(x, 11, z, "pointed_dripstone[thickness=tip,vertical_direction=up]") if z == 6 else d.set(x, 11, z, BARS)
        else:
            top = max((y for y in range(10, 20) if d.get(x, y, z) is None), default=18)
            d.set(x, top, z, BONE)
            d.set(x, top - 1, z, BONE if abs(x - C) > 2 else BARS)
        if d.get(x, 10, z) is None:
            d.set(x, 10, z, BARS)


for m in (lambda x: x, lambda x: 79 - x):
    for x, y in ((34, 22), (35, 22), (35, 21), (36, 21)):
        d.set(m(x), y, 6, "air")
        d.set(m(x), y, 7, GLOW)
        d.set(m(x), y, 8, GLOW)

# The coal platform, with stairs up from the yard on both sides
d.box(31, 1, 2, 48, 8, 5, "foundation")
d.box(30, 9, 1, 49, 9, 6, "paving")
for x in range(32, 48, 5):
    d.box(x, 1, 1, x + 1, 8, 1, "accent")
for x in range(34, 46):
    for y in range(1, 6):
        if math.hypot(x - C, y - 1) < 4.6:
            d.clear(x, y, 1, x, y, 4)
d.flight(21, 1, 2, "east", 9, width=3, material="trim", under="foundation")
d.flight(58, 1, 4, "west", 9, width=3, material="trim", under="foundation")
d.box(30, 10, 1, 49, 10, 1, RAIL)
for x in (30, 49):
    d.set(x, 10, 5, RAIL)
    d.set(x, 10, 6, RAIL)
for m in (lambda x: x, lambda x: 79 - x):                          # Doors for the stokers beside the mouth
    for z in range(6, 14):
        d.clear(m(32), 10, z, m(33), 12, z)
        d.box(m(32), 9, z, m(33), 9, z, STEEL)
        for y in (10, 11, 12):
            if z in (7, 8, 9, 10, 11, 12):
                d.set(m(31), y, z, "blackstone") if d.get(m(31), y, z) is None else None
        d.box(m(32), 13, z, m(33), 13, z, "blackstone")
    d.box(m(32), 13, 6, m(33), 13, 6, "trim")
    d.set(m(31), 10, 6, "trim"); d.set(m(31), 11, 6, "trim"); d.set(m(31), 12, 6, "trim")

# ------------------------------------------------------------------------------------------------ Heart and maw

HX, HY, HZ = C, 17, 51
HEART = {}


def in_heart(x, y, z, grow=0.0):
    """Two lobes, a body and a tip that hangs a little to one side."""
    def egg(cx, cy, cz, a, b, c):
        return ((x - cx) / (a + grow)) ** 2 + ((y - cy) / (b + grow)) ** 2 + ((z - cz) / (c + grow)) ** 2 <= 1
    return egg(35.6, 20.4, 50.5, 4.6, 4.6, 5.4) or egg(43.2, 19.8, 50.5, 4.9, 4.8, 5.6) or egg(39.6, 17.2, 51, 6.9, 5.4, 6.2) or egg(41, 13.6, 51.5, 4.0, 3.9, 4.0)


def flesh(x, y, z):
    """Dark muscle with veins that glow."""
    vein = abs(math.sin(x * 0.62 + math.sin(y * 0.5) * 1.6 + z * 0.35)) < 0.16 or abs(math.sin(y * 0.55 - x * 0.3 + math.cos(z * 0.6))) < 0.09
    if vein:
        return GLOW if (x * 3 + y * 5 + z * 7) % 3 else "magma_block"
    return "red_nether_bricks" if (x * 5 + y * 3 + z * 11) % 9 == 0 else FLESH


# The deck around the pit, and the pit through the machine bed
for x in range(X1 + 1, X2):
    for z in range(44, Z2 + 1):
        r = math.hypot(x - C, z - HZ)
        d.set(x, 9, z, "trim" if r < 7.6 else "paving_2" if (x + z) % 4 == 0 else "paving")

d.box(26, 1, 45, 53, 8, 59, None)
d.clear(26, 1, 45, 53, 8, 59)
d.box(25, 0, 44, 54, 0, 59, lambda x, y, z: "paving_2" if (x // 2 + z // 2) % 2 else "paving")
for x in range(31, 49):
    for z in range(42, 60):
        r = math.hypot(x - C, z - HZ)
        if r <= 4.2:
            d.set(x, -2, z, "blackstone")
            d.set(x, -1, z, "lava")
            d.set(x, 0, z, "lava")
        elif r <= 5.2:
            for y in (-2, -1, 0, 1):
                d.set(x, y, z, "blackstone" if y < 1 else "chiseled_polished_blackstone" if (x + z) % 3 == 0 else "paving")
            d.set(x, 2, z, BARS)
        if r <= 6.1:
            d.clear(x, 9, z, x, 9, z)
        elif r <= 7.1:
            d.set(x, 10, z, RAIL)
for x, z in ((30, 47), (48, 47), (30, 55), (48, 55)):              # Columns under the deck
    d.box(x, 1, z, x + 1, 8, z + 1, TUBE + "[axis=y]")
    d.box(x, 1, z, x + 1, 1, z + 1, "paving")
    d.box(x, 8, z, x + 1, 8, z + 1, "chiseled_polished_blackstone")

# Ribs lean forward as they come down. Between them one sees the heart.
for z0 in (46, 50, 54):
    for x in range(24, 56):
        for y in range(10, 32):
            r = math.hypot((x - C) / 1.04, y - BY)
            if 11.9 < r <= 13.6:
                z = z0 + round(2.2 * ((31 - y) / 21) ** 1.5)
                put(x, y, z, BONE)
                put(x, y, z + 1, BONE if r > 12.7 else None)
# The lips of the maw, with teeth all round
for z in (59, 60):
    ring_z(z, C, BY, 12, 14.3 if z == 59 else 13.6, "roof", low=10)
for k in range(24):
    a = math.tau * k / 24 + math.tau / 48
    if math.sin(a) > -0.55:
        length = [5.2, 3.2][k % 2] if math.sin(a) > 0.2 else 3
        for i in range(int(length * 2) + 1):
            t = i / (length * 2)
            r = 12.4 - length * t
            for zz in (59, 60) if t < 0.5 else (60,):
                x, y = round(C + r * math.cos(a)), round(BY + r * math.sin(a))
                put(x, y, zz, BONE)
                if t < 0.35:
                    put(round(C + r * math.cos(a + 0.09)), round(BY + r * math.sin(a + 0.09)), zz, BONE)
for x in range(29, 51, 3):                                         # The lower row stands on the edge of the deck
    if abs(x - C) > 3:
        for w in (0, 1):
            d.box(x + w, 10, 60, x + w, 12 if w == (x < C) else 11, 60, BONE)
for x in range(25, 55):
    if d.get(x, 10, 60) is None:
        d.set(x, 10, 60, RAIL)
for z in range(44, 60):
    for x in (25, 54):
        if d.get(x, 10, z) is None:
            d.set(x, 10, z, RAIL)

for x in range(28, 52):                                            # The heart itself, hollow
    for y in range(8, 28):
        for z in range(42, 60):
            if in_heart(x, y, z):
                if in_heart(x, y, z, -1.5) and y > 15:
                    d.clear(x, y, z, x, y, z)
                    HEART[x, y, z] = True
                elif y > 13 or not in_heart(x, y, z, -1.2):
                    d.set(x, y, z, flesh(x, y, z))
for x, y, z in HEART:
    if y == 16:
        d.set(x, 15, z, "magma_block" if (x + z) % 5 == 0 else "crimson_hyphae[axis=x]")
    for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)):
        if at not in HEART and d.get(*at) == FLESH and (at[0] + at[1] + at[2]) % 4 == 0:
            d.set(*at, "red_glazed_terracotta" if at[1] % 2 else "red_nether_bricks")

# ------------------------------------------------------------------------------------------------ Gallery, spine and stairs

G = 16
for z in range(14, 43):
    for x in list(range(28, 32)) + list(range(48, 52)):
        d.set(x, G, z, GRATE if x in (31, 48) else PLATE if (x + z) % 5 else BRASS_PLAIN)
    d.set(31, G + 1, z, RAIL)
    d.set(48, G + 1, z, RAIL)
    if z % 7 == 1:
        for x in (31, 48):
            d.box(x, 10, z, x, G - 1, z, "polished_blackstone_wall")
d.box(32, G, 14, 47, G, 16, lambda x, y, z: GRATE if z == 16 else PLATE)
d.box(32, G + 1, 16, 47, G + 1, 16, RAIL)
d.clear(31, G + 1, 14, 31, G + 1, 15)
d.clear(48, G + 1, 14, 48, G + 1, 15)

AORTA = (38, 36, 41, 39)
d.box(38, 1, 36, 41, 40, 39, lambda x, y, z: flesh(x, y, z) if not (x in (38, 41) and z in (36, 39)) else BRASS_PLAIN if y % 6 == 3 else FLESH)
for y in range(3, 40, 6):
    d.walls(38, y, 36, 41, y, 39, BRASS)

# Neck: a turret on the ridge of the boiler, in which the stair arrives
d.box(34, 28, 31, 45, 31, 44, lambda x, y, z: "accent" if d.get(x, y, z) is None or y > 29 else None)
d.box(34, 32, 31, 45, 40, 44, "accent")
d.clear(35, 33, 32, 44, 39, 43)
d.box(35, 32, 32, 44, 32, 44, PLATE)
d.clear(36, 28, 34, 43, 39, 41)
d.box(38, 28, 36, 41, 40, 39, flesh)
for z in range(31, 45, 3):                                         # Vertebrae
    d.box(33, 32, z, 33, 38, z, "trim"); d.box(46, 32, z, 46, 38, z, "trim")
    d.set(33, 39, z, stairs("trim", "east")); d.set(46, 39, z, stairs("trim", "west"))
    d.box(34, 41, z, 45, 41, z, "trim")
    d.box(37, 42, z, 42, 42, z, "trim")
    d.box(39, 43, z, 40, 44, z, BONE)
    d.set(33, 31, z, stairs("trim", "east", top=True)); d.set(46, 31, z, stairs("trim", "west", top=True))

for y in (16,):                                                    # Landing at the height of the galleries
    d.box(32, G, 40, 47, G, 41, GRATE)
    d.clear(31, G + 1, 40, 31, G + 1, 41)
    d.clear(48, G + 1, 40, 48, G + 1, 41)
    d.box(32, G + 1, 39, 35, G + 1, 39, RAIL)
    d.box(44, G + 1, 39, 47, G + 1, 39, RAIL)
    d.box(32, G, 42, 47, G, 42, STEEL)
for x1, z1, y in ((42, 34, 13), (42, 40, 16), (36, 40, 16), (36, 34, 20), (42, 34, 24), (42, 40, 28)):
    d.box(x1, y, z1, x1 + 1, y, z1 + 1, STEEL)
d.box(36, 32, 40, 37, 32, 41, STEEL)
d.box(42, 16, 39, 43, 16, 39, STEEL)
d.flight(38, 10, 34, "east", 4, width=2, material="polished_blackstone", under=None)
d.flight(43, 14, 36, "south", 3, width=2, material="polished_blackstone", under=None)
d.flight(36, 17, 39, "north", 4, width=2, material="polished_blackstone", under=None)
d.flight(38, 21, 34, "east", 4, width=2, material="polished_blackstone", under=None)
d.flight(43, 25, 36, "south", 4, width=2, material="polished_blackstone", under=None)
d.flight(41, 29, 41, "west", 4, width=2, material="polished_blackstone", under=None)
for (x, y, z), block in list(d.blocks.items()):                    # Railings on the outside of the spiral
    if 36 <= x <= 43 and 34 <= z <= 41 and 10 < y < 31 and y != 16 and not (38 <= x <= 41 and 36 <= z <= 39):
        for a, b, x2, z2 in ((x == 36, 0, 35, z), (x == 43, 0, 44, z), (z == 34, 0, x, 33), (z == 41, 0, x, 42)):
            if a and d.get(x2, y + 1, z2) is None:
                d.set(x2, y + 1, z2, RAIL)
                if d.get(x2, y, z2) is None:
                    d.set(x2, y, z2, RAIL)
for x, z in ((36, 33), (37, 33), (36, 34), (35, 34), (35, 35)):
    for y in (10, 11, 12):
        d.clear(x, y, z, x, y, z)
d.box(38, 33, 42, 43, 33, 42, RAIL)                                # Around the stairwell in the neck
d.box(44, 33, 34, 44, 33, 41, RAIL)
d.box(36, 33, 33, 43, 33, 33, RAIL)
d.box(35, 33, 34, 35, 33, 39, RAIL)

# The gantry to the heart, and the hatch in its back
d.clear(39, G + 1, 43, 40, G + 3, 43)
d.box(38, G + 4, 43, 41, G + 4, 43, BRASS)
for z in range(43, 47):
    for x in (39, 40):
        d.set(x, G, z, GRATE)
        d.clear(x, G + 1, z, x, G + 2, z)
    for x in (38, 41):
        if z > 43 and not in_heart(x, G + 1, z):
            d.set(x, G, z, "polished_blackstone_slab[type=top]")
            d.set(x, G + 1, z, RAIL)
for m in (lambda x: x, lambda x: 79 - x):
    d.clear(m(34), 10, 43, m(35), 12, 43)                          # Doors to the deck
    d.box(m(33), 10, 43, m(33), 13, 43, BRASS)
    d.box(m(36), 10, 43, m(36), 13, 43, BRASS)
    d.box(m(33), 13, 43, m(36), 13, 43, BRASS)
    for x in range(30, 37):                                        # Tall windows through which the hall glows red
        for y in range(18, 28):
            if x % 3 and math.hypot(x - C, y - BY) < 10.6:
                d.set(m(x), y, 43, "red_stained_glass")

# Inside the heart: one stoker, one stool, one shovel. The whole city hangs on him.
d.box(38, 16, 55, 41, 16, 55, None)
d.set(39, 16, 54, "blast_furnace[facing=north,lit=true]")
d.set(40, 16, 54, "blast_furnace[facing=north,lit=true]")
d.set(39, 17, 54, "respawn_anchor[charges=4]")
d.set(40, 17, 54, "respawn_anchor[charges=4]")
d.set(39, 16, 52, "wood_stairs[facing=south,half=bottom]")
d.set(43, 16, 52, "coal_block"); d.set(44, 16, 51, "coal_block"); d.set(44, 16, 52, "coal_block"); d.set(44, 17, 52, "coal_block")
d.set(43, 16, 51, "lightning_rod[facing=up]")
d.set(36, 16, 52, "wood_slab[type=top]"); d.set(36, 17, 52, "flower_pot"); d.set(35, 16, 51, "barrel[facing=up]"); d.set(35, 17, 51, "candle[candles=3,lit=true]")
d.loot(35, 16, 50, "treasure", "east")
d.set(39, 22, 50, "iron_chain[axis=y]"); d.set(39, 21, 50, "soul_lantern[hanging=true]")

# ------------------------------------------------------------------------------------------------ The bridge: a head


def head(x, y, z):
    """How the skull is filled: 0 outside, 1 plate, 2 room."""
    if not 44 <= z <= 64 or not 31 <= y <= 44:
        return 0
    w = 9.6 - max(0, 48 - z) * 0.55 - max(0, z - 60) * 0.35
    top = 42.6 + min(0, (z - 50) * 0.25) - max(0, z - 61) * 0.5
    u = abs(x - C)

    def full(by):
        lift = max(0, y - (top - by - 3.4)) / 3.4
        drop = max(0, 33 + by - y) * 0.9
        return u <= w - by - lift ** 1.7 * 3.2 - drop and 31 + by <= y <= top - by
    if not full(0):
        return 0
    return 2 if full(1.2) and 45 <= z <= 62 and y > 32 else 1


for x in range(27, 53):
    for y in range(31, 45):
        for z in range(44, 65):
            kind = head(x, y, z)
            if kind == 1:
                seam = z in (49, 55, 61)
                d.set(x, y, z, "trim" if seam else "accent" if y > 39 else "wall")
            elif kind == 2:
                d.clear(x, y, z, x, y, z)
                if y == 33:
                    d.set(x, 32, z, "paving_2" if (x // 2 + z // 2) % 2 else PLATE)
d.clear(38, 33, 43, 41, 36, 45)
d.box(38, 32, 43, 41, 32, 46, STEEL)
for z in (49, 55, 61):                                             # Raised seams with bolts
    for x in range(27, 53):
        for y in range(33, 45):
            if head(x, y, z) == 0 and (head(x - 1, y, z) == 1 or head(x + 1, y, z) == 1 or head(x, y - 1, z) == 1):
                put(x, y, z, "trim_slab[type=bottom]" if head(x, y - 1, z) == 1 and y > 40 else "trim", over=False)

for m, s in ((lambda x: x, 1), (lambda x: 79 - x, -1)):            # Eyes: gauges whose needle is a slit
    for x in range(30, 39):
        for y in range(34, 44):
            r = math.hypot(x - 34, y - 38)
            if r <= 3.7:
                d.set(m(x), y, 64, BRASS_PLAIN if r > 2.9 else GLOW if r > 1.9 else "orange_stained_glass")
                d.set(m(x), y, 65, BRASS if r > 2.9 else None)
                if r <= 2.9:
                    d.clear(m(x), y, 63, m(x), y, 63)
    for dy, x in ((-2, 34), (-1, 34), (0, 34), (1, 34), (2, 35)):
        d.set(m(x), 38 + dy, 64, "black_concrete")
    for t in range(2, 12):                                         # Brows, low towards the nose
        x, y = 28.5 + t * 0.95, 43.4 - t * 0.42
        for z in (65, 66, 67):
            for up in (0, 1):
                put(m(round(x)), round(y) + up, z, "roof" if z < 67 or up else None)
for x in range(34, 46):                                            # The snout, with nostrils that steam
    for y in range(31, 37):
        for z in range(65, 70):
            w = 5.6 - (z - 65) * 0.35 - max(0, y - 33) * 0.55
            if abs(x - C) <= w and y <= 36 - (z - 65) * 0.6:
                d.set(x, y, z, "wall" if y > 32 else "roof")
for x in (37, 38, 41, 42):
    d.set(x, 33, 69, BARS)
    d.set(x, 33, 68, GLOW)
for x in range(33, 47):                                            # Fangs under it
    long = {34: 5, 35: 4, 37: 2, 39: 1, 40: 1, 42: 2, 44: 4, 45: 5}.get(x, 0)
    z = 67 if abs(x - C) < 5 else 65
    for y in range(long):
        put(x, 30 - y, z, BONE)
        if y < 2:
            put(x, 30 - y, z - 1, BONE)
    d.box(x, 31, 60, x, 31, 67 if abs(x - C) < 5 else 65, "roof")

# Horns: the chimneys
for m in (lambda x: x, lambda x: 79 - x):
    path = [(32, 39, 55), (26, 41, 54), (18, 44, 52), (12.5, 49, 51), (12, 55, 51), (15.5, 60, 52)]
    path = [(m(x), y, z) for x, y, z in path]
    tube(path, 3.1, 1.3, block="roof", ring="trim", every=5)
    top = path[-1]
    x, z = round(top[0]), 52
    d.box(x - 1, 60, z - 1, x + 1, 61, z + 1, "trim")
    d.set(x, 61, z, "campfire[facing=north,lit=true]")
    d.set(x, 60, z, "magma_block")
# ------------------------------------------------------------------------------------------------ On the bridge

F = 33
for x in range(30, 50):                                            # A platform before the eyes, high enough to look out
    for z in range(56, 63):
        if d.get(x, F, z) is None:
            d.set(x, F, z, stairs("polished_blackstone", "south") if z == 56 else "paving")
        if z > 56 and d.get(x, F + 1, z) is None:
            d.set(x, F + 1, z, stairs("polished_blackstone", "south") if z == 57 else "paving")
for m, s in ((lambda x: x, 1), (lambda x: 79 - x, -1)):            # Consoles under the eyes
    for i, x in enumerate(range(32, 38)):
        d.set(m(x), F + 2, 62, "polished_blackstone_stairs[facing=south,half=top]")
        d.set(m(x), F + 3, 62, ["lever[face=floor,facing=south]", "comparator[facing=south]", "lever[face=floor,facing=north]", "polished_blackstone_button[face=floor,facing=south]",
                                "repeater[facing=south]", "polished_blackstone_pressure_plate"][i])
    d.set(m(34), F + 2, 60, stairs("wood", "north"))
    d.set(m(37), F + 2, 60, stairs("wood", "north"))
    for z in (51, 53, 56, 58):                                     # Gauges on the walls
        x = m(30)
        if d.get(x, 37, z):
            d.set(x, 37, z, "white_concrete"); d.set(x, 38, z, "white_glazed_terracotta"); d.set(x, 36, z, "red_concrete" if z % 2 else BRASS_PLAIN)
# The chief engineer sits on a dais in the middle, higher than is needed
d.box(37, F, 51, 42, F, 56, "paving")
d.box(36, F, 52, 36, F, 55, "polished_blackstone_brick_stairs[facing=east]"); d.box(43, F, 52, 43, F, 55, "polished_blackstone_brick_stairs[facing=west]")
d.box(39, F + 1, 52, 40, F + 1, 52, "crimson_stairs[facing=north]")
d.box(38, F + 1, 51, 41, F + 3, 51, "polished_blackstone")
d.box(39, F + 1, 51, 40, F + 4, 51, "gilded_blackstone")
d.set(38, F + 4, 51, "wither_skeleton_skull[rotation=0]"); d.set(41, F + 4, 51, "wither_skeleton_skull[rotation=0]")
d.set(38, F + 1, 52, "polished_blackstone_wall"); d.set(41, F + 1, 52, "polished_blackstone_wall")
d.set(38, F + 1, 54, "bell[attachment=floor,facing=south]")
d.set(41, F + 1, 54, "lectern[facing=north]")
for x, z in ((33, 48), (46, 48)):
    d.set(x, 40, z, LAMP)
for x, z in ((36, 57), (43, 57), (36, 49), (43, 49)):
    d.set(x, 41, z, "iron_chain[axis=y]"); d.set(x, 40, z, "iron_chain[axis=y]"); d.set(x, 39, z, LAMP)
# Bad coffee, a plan of the pipes, the log books
d.set(47, F, 53, "paving"); d.set(47, F + 1, 53, "brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=false]")
d.set(47, F, 54, "paving"); d.set(47, F + 1, 54, "flower_pot")
d.set(47, F, 55, "cauldron"); d.set(47, F, 52, "barrel[facing=west]"); d.set(47, F + 1, 52, "flower_pot")
d.box(32, F, 51, 32, F, 55, "wood_slab[type=top]")
for z, block in zip(range(51, 56), ("red_carpet", "white_carpet", "red_carpet", "black_carpet", "white_carpet")):
    d.set(32, F + 1, z, block)
d.loot(33, F, 49, "office", "east")
d.set(32, F, 49, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_3_occupied=true]") ; d.set(32, F, 50, "chiseled_bookshelf[facing=east,slot_1_occupied=true]")
d.set(47, F, 49, "chiseled_bookshelf[facing=west,slot_2_occupied=true]"); d.set(47, F, 50, "chiseled_bookshelf[facing=west,slot_4_occupied=true]")

# ------------------------------------------------------------------------------------------------ Engine hall


def dynamo(z1, z2, cy=13, r=2.9):
    for z in range(z1, z2 + 1):
        ring = (z - z1) % 3 == 0
        ring_z(z, C, cy, -1, r + (0.6 if ring else 0), BRASS if ring else "polished_deepslate" if (z - z1) % 3 == 1 else "waxed_oxidized_cut_copper", low=10)
    d.box(36, 10, z1, 43, 10, z2, "paving")


dynamo(20, 29)
tube([(C, 13, 29), (C, 13, 33), (C, 14, 36)], 1.6, block=FLESH, ring=BRASS, every=3)
d.box(39, 13, 18, 40, 13, 19, TUBE + "[axis=z]")
d.box(38, 12, 18, 41, 14, 18, BRASS)
d.set(39, 13, 17, "lever[face=wall,facing=north]")
for m, s in ((lambda x: x, 1), (lambda x: 79 - x, -1)):
    west, east = side_of("west", s), side_of("east", s)
    # Pipes along the walls under the gallery, with gauges between them
    for z in range(15, 42):
        for y in (14, 15):
            if z % 7 != 1:
                d.set(m(30), y, z, (TUBE + "[axis=z]") if y == 15 else "waxed_exposed_copper" if z % 5 else BRASS)
        for y in (10, 11, 12, 13):
            if d.get(m(30), y, z) is None:
                d.set(m(30), y, z, "paving" if y < 12 else "accent")
            for x in (28, 29):
                if d.get(m(x), y, z) is None and math.hypot(x - C, y - BY) < BR - 1:
                    d.set(m(x), y, z, "blackstone")
        for x in (28, 29, 30):
            for y in (14, 15):
                if d.get(m(x), y, z) is None:
                    d.set(m(x), y, z, "blackstone")
    for z in (18, 25, 32, 39):
        for zz in (-1, 0, 1):
            for y in (11, 12, 13):
                edge = abs(zz) + abs(y - 12) == 2
                d.set(m(30), y, z + zz, BRASS_PLAIN if edge else "white_concrete" if (zz, y) != (1, 12) else "red_concrete")
        d.set(m(31), 12, z, "lever[face=wall,facing=" + east + "]") if z != 25 else None
    for z in (17, 24, 31, 38):                                     # Lamps on chains
        d.set(m(34), 26, z, "iron_chain[axis=y]"); d.set(m(34), 25, z, "iron_chain[axis=y]"); d.set(m(34), 24, z, LAMP)
        d.set(m(34), 27, z, "iron_chain[axis=y]")
    # On the gallery: tanks and valves against the shell
    for z in (18, 25, 32):
        d.box(m(28), G + 1, z, m(28), G + 3, z + 1, "waxed_weathered_copper")
        d.set(m(28), G + 4, z, "lightning_rod[facing=up]")
        d.set(m(29), G + 2, z, "iron_trapdoor[facing=" + east + ",half=bottom,open=true]")
# Stokers' end: bunkers and barrows
for x, y, z in ((36, 10, 15), (37, 10, 15), (36, 11, 15), (36, 10, 16), (42, 10, 15), (43, 10, 15), (43, 10, 16), (43, 11, 15)):
    d.set(x, y, z, "coal_block")
d.set(31, 10, 14, "cauldron"); d.set(48, 10, 14, "barrel[facing=up]")
d.loot(31, 10, 16, "tools", "east")
# Desks of the watch, facing the dynamo
for x, z in ((33, 22), (46, 27)):
    d.box(x, 10, z, x, 10, z + 2, "wood_slab[type=top]")
    d.set(x, 11, z, "flower_pot"); d.set(x, 11, z + 2, "candle[candles=2,lit=false]")
    d.set(x + (1 if x > 40 else -1), 10, z + 1, stairs("wood", "west" if x < 40 else "east"))
d.flight(47, 10, 17, "south", 7, width=2, material="polished_blackstone", under="paving")
d.box(46, G, 24, 47, G, 25, GRATE)
d.box(46, G, 24, 47, G, 25, STEEL)
d.clear(48, G + 1, 24, 48, G + 1, 25)
d.box(46, G + 1, 26, 47, G + 1, 26, RAIL)
d.box(45, G + 1, 23, 45, G + 1, 25, RAIL)
d.box(48, G + 1, 17, 48, G + 1, 23, RAIL)

# ------------------------------------------------------------------------------------------------ Rooms in the machine bed


def room(x1, z1, x2, z2, top, wall=None, floor=None):
    """Cuts a room out of the bed and lines it."""
    d.clear(x1, 1, z1, x2, top, z2)
    if wall:
        d.walls(x1 - 1, 1, z1 - 1, x2 + 1, top, z2 + 1, lambda x, y, z: wall if d.get(x, y, z) in ("foundation", None) and X1 < x < X2 and d.get(x, y, z) else None)
    if floor:
        d.box(x1, 0, z1, x2, 0, z2, floor)


CHECK = lambda a, b: lambda x, y, z: a if (x + z) % 2 else b
d.clear(38, 1, 9, 41, 8, 35)                                       # The corridor under the boiler, and the root of the aorta
d.box(38, 0, 9, 41, 0, 44, lambda x, y, z: "paving" if x in (38, 41) else DARK)
room(36, 33, 43, 42, 8, "nether_bricks", "paving")
d.box(38, 1, 36, 41, 8, 39, flesh)
d.walls(38, 1, 36, 41, 1, 39, BRASS); d.walls(38, 6, 36, 41, 6, 39, BRASS)
d.clear(38, 1, 43, 41, 4, 44)
d.box(38, 5, 43, 41, 5, 44, "chiseled_polished_blackstone")
for z in range(11, 33, 5):
    for y in (1, 2, 3, 4, 5, 6, 7):
        for x in (37, 42):
            d.set(x, y, z, TUBE + "[axis=y]")
    d.set(39, 8, z, LAMP); d.set(40, 8, z, LAMP)
for z in range(9, 33):
    for x in (37, 42):
        d.set(x, 8, z, BRASS_PLAIN if z % 5 else BRASS)
        d.set(x, 7, z, TUBE + "[axis=z]") if z % 5 != 1 else None

room(26, 24, 36, 31, 4, "paving", CHECK("crimson_planks", "nether_bricks"))        # Lockers, clocking in
room(26, 15, 36, 22, 4, "accent", STEEL)                                                              # Workshop
room(26, 9, 36, 13, 4, None, "blackstone")                                                            # Ashes
room(43, 24, 53, 31, 4, "smooth_quartz", CHECK("white_terracotta", "red_nether_bricks"))              # Sick bay
room(43, 15, 53, 22, 4, "warped_planks", "crimson_planks")                                            # Office of accidents
room(43, 9, 53, 13, 4, None, "blackstone")                                                            # Coal
room(26, 33, 30, 41, 4, "paving", CHECK("black_concrete", "red_nether_bricks"))
room(49, 33, 53, 41, 4, "paving", CHECK("black_concrete", "white_concrete"))
for z in (27, 18, 11):
    for x in (37, 42):
        d.clear(x, 1, z, x, 2, z + 1)
        d.box(x, 3, z, x, 3, z + 1, "polished_blackstone_brick_slab[type=top]")
for m in (lambda x: x, lambda x: 79 - x):
    for z in (26, 29, 17, 20, 35, 38):                             # Slits in the outer wall
        d.box(m(24), 2, z, m(24), 3, z, "air")
        d.box(m(25), 2, z, m(25), 3, z, "red_stained_glass_pane")
        d.set(m(24), 1, z, "trim")
        d.set(m(24), 4, z, stairs("trim", side_of("east", 1 if m(0) == 0 else -1), top=True))
    for z in (42, 43, 44):
        d.clear(m(28), 1, z, m(28), 2, z)

# Lockers
for x in range(27, 36, 2):
    d.set(x, 1, 24, "barrel[facing=south]"); d.set(x, 2, 24, "barrel[facing=south]")
    d.set(x + 1, 1, 24, "wood"); d.set(x + 1, 2, 24, "crimson_shelf[facing=south]" if x % 4 == 3 else "wood")
    d.set(x, 1, 31, slab("wood"))
    d.set(x + 1, 1, 31, slab("wood"))
d.box(28, 1, 27, 32, 1, 27, slab("wood")); d.box(28, 1, 28, 32, 1, 28, slab("wood"))
d.set(36, 1, 26, "paving"); d.set(36, 2, 26, "stonecutter[facing=west]")
d.set(36, 1, 25, "decorated_pot[facing=west]")
d.set(31, 4, 28, LAMP); d.loot(27, 1, 29, "home", "east")
# Workshop
d.set(27, 1, 15, "smithing_table"); d.set(28, 1, 15, "anvil[facing=east]"); d.set(29, 1, 15, "grindstone[face=floor,facing=south]"); d.set(30, 1, 15, "stonecutter[facing=south]")
d.box(32, 1, 15, 35, 1, 15, "wood_slab[type=top]"); d.set(33, 2, 15, "lantern[hanging=false]"); d.set(35, 2, 15, "chipped_anvil[facing=east]")
for a in range(8):                                                 # A gearwheel in for repair, lying on the floor
    x, z = round(30 + 2.4 * math.cos(math.tau * a / 8)), round(19 + 2.4 * math.sin(math.tau * a / 8))
    d.set(x, 1, z, BRASS)
d.box(29, 1, 18, 31, 1, 20, slab("polished_blackstone")); d.set(30, 1, 19, BRASS)
d.loot(26, 1, 21, "tools", "east"); d.set(26, 1, 20, "barrel[facing=east]"); d.set(35, 1, 22, "barrel[facing=up]"); d.set(36, 1, 22, "barrel[facing=up]"); d.set(36, 2, 22, "barrel[facing=up]")
d.set(31, 4, 19, LAMP)
# Ashes, and what was sifted out of them
for x in range(26, 34):
    for z in range(9, 14):
        h = 3 - (x - 26) // 2 - (z % 3 == 1)
        for y in range(1, h + 1):
            d.set(x, y, z, "gray_concrete_powder" if (x + z) % 3 else "soul_soil")
d.set(35, 1, 9, "skeleton_skull[rotation=2]"); d.set(36, 1, 9, "bone_block[axis=x]"); d.set(35, 1, 13, "composter")
d.set(34, 4, 11, LAMP)
# Coal store
for x in range(46, 54):
    for z in range(9, 14):
        h = min(3, (x - 44) // 2) - (z % 3 == 2)
        for y in range(1, h + 1):
            d.set(x, y, z, "coal_block" if (x + 2 * z) % 4 else "blackstone")
d.set(44, 1, 13, "cauldron"); d.set(45, 4, 11, LAMP)
# Sick bay: slabs to lie on, curtains, and a drain
for z in (24, 31):
    for x in (45, 48, 51):
        d.set(x, 1, z, "smooth_quartz_slab[type=bottom]"); d.set(x + 1, 1, z, "smooth_quartz_slab[type=bottom]")
        d.set(x + 2, 1, z, "white_stained_glass_pane") if x < 51 else None
        d.set(x + 2, 2, z, "white_stained_glass_pane") if x < 51 else None
d.set(43, 1, 30, "cauldron"); d.set(43, 1, 25, "smooth_quartz"); d.set(43, 2, 25, "brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=false]")
d.loot(43, 1, 24, "medical", "south"); d.set(48, 0, 28, "waxed_copper_grate"); d.set(48, 4, 28, LAMP); d.set(53, 1, 27, "skeleton_skull[rotation=4]")
d.set(53, 1, 28, "smooth_quartz_stairs[facing=east]")
# Office of accidents: a counter, a queue, and a slot for complaints that leads into the coal store
d.box(47, 1, 16, 47, 1, 22, "wood_slab[type=top]"); d.set(47, 1, 19, "wood"); d.set(47, 2, 19, "bell[attachment=floor,facing=west]"); d.set(47, 2, 17, "flower_pot"); d.set(47, 2, 21, "candle[candles=3,lit=false]")
d.set(49, 1, 17, stairs("wood", "east")); d.set(49, 1, 20, stairs("wood", "east"))
for z in range(15, 23):
    if z not in (17, 20):
        d.box(53, 1, z, 53, 3, z, "bookshelf" if z % 3 else "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_4_occupied=true]")
d.set(52, 1, 15, "barrel[facing=up]"); d.loot(51, 1, 15, "office", "south")
d.box(43, 1, 15, 45, 1, 15, slab("wood")); d.set(45, 1, 14, "iron_trapdoor[facing=south,half=bottom,open=true]"); d.set(48, 4, 18, LAMP)
# Washrooms, one for greater and one for lesser demons
for m, s in ((lambda x: x, 1), (lambda x: 79 - x, -1)):
    for z in (34, 36, 38):
        d.set(m(26), 1, z, "cauldron"); d.box(m(26), 1, z + 1, m(26), 3 if s == 1 else 2, z + 1, "polished_blackstone_wall" if s == 1 else "quartz_block")
    d.set(m(30), 1, 34, "polished_blackstone_brick_stairs[facing=" + side_of("east", s) + "]"); d.set(m(30), 1, 36, "polished_blackstone_brick_stairs[facing=" + side_of("east", s) + "]")
    d.set(m(28), 4, 38, LAMP)

# Stairs up into the hall, on both sides, and from half way into the crawlways
for x1 in (32, 46):
    d.clear(x1, 1, 34, x1 + 1, 9, 44)
    d.flight(x1 + 1, 1, 42, "north", 9, width=1, material="polished_blackstone", under="paving")
    d.flight(x1, 1, 42, "north", 9, width=1, material="polished_blackstone", under="paving")
    d.box(x1, 0, 43, x1 + 1, 0, 44, DARK)
    for i in range(2, 9):
        d.box(x1, 1, 42 - i, x1 + 1, i - 1, 42 - i, "paving")
    for x in (x1 - 1, x1 + 2):
        for z in range(34, 42):
            if d.get(x, 10, z) is None:
                d.set(x, 10, z, RAIL)
for m in (lambda x: x, lambda x: 79 - x):
    for z in range(15, 42):                                        # Crawlways between the pipes
        d.clear(m(28), 6, z, m(29), 8, z)
        for x in (28, 29):
            d.set(m(x), 5, z, GRATE if z % 4 == 0 and z not in (28, 19) else "paving")
        for x in (27, 30):
            d.set(m(x), 6, z, TUBE + "[axis=z]"); d.set(m(x), 7, z, BRASS_PLAIN if z % 6 else BRASS); d.set(m(x), 8, z, "waxed_oxidized_copper" if x == 27 else TUBE + "[axis=z]")
    for y in (6, 7, 8):
        d.clear(m(30), y, 38, m(31), y, 38)
    d.set(m(30), 5, 38, STEEL); d.set(m(31), 5, 38, STEEL)
    d.box(m(30), 5, 20, m(41), 5, 21, STEEL)
    d.clear(m(30), 6, 20, m(41), 8, 21)
for x in range(38, 42):
    d.set(x, 6, 19, RAIL); d.set(x, 6, 22, RAIL)
d.set(28, 6, 15, "wood_slab[type=bottom]"); d.set(28, 6, 16, "wood_slab[type=bottom]"); d.set(29, 6, 15, "candle[candles=2,lit=true]")
d.loot(51, 6, 15, "home", "south"); d.set(50, 6, 15, "skeleton_skull[rotation=9]")

# Around the pit: turnstiles, the clock, benches to wait on for one's turn
d.box(34, 0, 58, 45, 0, 60, DARK)
for x in range(35, 45):                                            # The gate, with teeth
    d.clear(x, 1, 60, x, 6 if 36 < x < 43 else 5, 60)
for y in range(1, 8):
    for x in (34, 45):
        d.box(x, y, 60, x, y, 62, "trim")
        d.set(x + (-1 if x < 40 else 1), y, 61, "accent")
d.box(34, 7, 60, 45, 8, 62, "trim")
d.box(35, 9, 61, 44, 9, 62, "roof")
for x in (34, 45):
    d.box(x, 9, 61, x, 11, 62, "trim"); d.set(x, 12, 62, BONE); d.set(x, 13, 62, BONE)
for x, long in ((35, 3), (37, 2), (38, 1), (41, 1), (42, 2), (44, 3)):
    for y in range(long):
        d.set(x, 6 - y, 62, BONE)
for x in (36, 38, 41, 43):
    d.set(x, 1, 59, "polished_blackstone_wall")
for x in (37, 39, 40, 42):
    d.set(x, 1, 59, "crimson_fence_gate[facing=north,open=true]")
for x in (35, 44):
    d.set(x, 1, 59, "polished_blackstone_wall")
for m, s in ((lambda x: x, 1), (lambda x: 79 - x, -1)):
    d.box(m(27), 1, 59, m(32), 1, 59, slab("wood"))
    for z in (48, 50, 56, 58):
        d.set(m(26), 1, z, "barrel[facing=up]" if z == 58 else stairs("wood", side_of("west", s)))
    for x, z in ((28, 50), (28, 57), (34, 58), (33, 45)):
        d.set(m(x), 8, z, LAMP)
    d.box(m(26), 5, 49, m(26), 7, 51, "white_concrete"); d.set(m(26), 6, 50, "black_concrete"); d.set(m(26), 7, 50, "black_concrete"); d.set(m(26), 6, 51, "red_concrete")
d.set(33, 1, 59, "paving"); d.set(33, 2, 59, "chiseled_polished_blackstone"); d.set(33, 3, 59, "redstone_lamp")
d.set(46, 1, 59, "paving"); d.set(46, 2, 59, "lectern[facing=west]")

# The face of the bed: two great gauges, and pipes
for m, s, needle in ((lambda x: x, 1, 95), (lambda x: 79 - x, -1, 118)):
    dial("south", 61, m(29) , 5, 3.4, needle)
    for x in (25, 33):
        d.box(m(x), 1, 61, m(x), 8, 61, "accent"); d.set(m(x), 9, 61, stairs("trim", "north"))

# ------------------------------------------------------------------------------------------------ Shoulders: the gearwheels

GX, GY = 14, 22                                                    # West: the great wheel on the crankshaft
EX, EY = 62.5, 21                                                  # East: a smaller one, with a pinion above it
gear(GX, GY, 39, 42, 12.3, 22, 0.01, spokes=7)
gear(EX, EY, 39, 42, 9.6, 18, 0.02, spokes=5)
gear(69, 36.5, 39, 41, 5.2, 11, 0.045, spokes=4, tooth=2, rim=2, hub=2)
for cx, cy in ((GX, GY), (EX, EY)):
    for z in range(36, 47):
        if not 39 <= z <= 42:
            ring_z(z, cx, cy, -1, 2.3 if z in (38, 43) else 1.6, BRASS_PLAIN if z in (38, 43) else TUBE + "[axis=z]")
    for y in range(1, 26):                                         # Bearings, in front of the wheels and behind them
        w = 2.6 + max(0, 21 - y) * 0.17
        for x in range(math.floor(cx - w), math.ceil(cx + w) + 1):
            if abs(x - cx) <= w and (abs(x - cx) > w - 1.6 or y > 17 or y % 6 == 0):
                put(x, y, 45, "accent"); put(x, y, 46, "accent")
                if y > 17:
                    put(x, y, 36, "accent")
    ring_z(47, cx, cy, -1, 2.3, BRASS)
    ring_z(47, cx, cy, -1, 1.2, "chiseled_polished_blackstone")
for i in range(40):                                                # The pinion hangs on an arm
    t = i / 39
    for z in (43, 44):
        for w in (-1, 0, 1):
            put(round(EX + 6.5 * t) + w, round(EY + 15.5 * t), z, "trim", over=False)
ring_z(43, 69, 36.5, -1, 2.2, BRASS); ring_z(42, 69, 36.5, -1, 1.2, TUBE + "[axis=z]")
for i in range(12):                                                # A strut from the neck holds the arm
    put(57 + i, 33 + i // 4, 44, "trim", over=False); put(57 + i, 32 + i // 4, 44, "trim", over=False)

# ------------------------------------------------------------------------------------------------ West flank: crankshaft and pistons

LEDGE = 9
for zc, angle in ((31, 95), (21, 215), (11, 335)):
    d.cylinder(GX, 1, zc, 4.2, 9, lambda x, y, z: "trim" if y in (1, 2, 6) else "wall")
    d.cylinder(GX, 9, zc, 4.7, 9, "trim")
    d.cylinder(GX, 10, zc, 2.2, 10, BRASS)
    for k in range(10):
        a = math.tau * k / 10
        put(round(GX + 4.9 * math.cos(a)), 6, round(zc + 4.9 * math.sin(a)), "trim_slab[type=bottom]", over=False)
    px, py = GX + 4.6 * math.cos(math.radians(angle)), GY + 4.6 * math.sin(math.radians(angle))
    knee = 12.5 if py < 20 else 16
    tube([(GX, 10, zc), (GX, knee, zc)], 1.0, block=TUBE + "[axis=y]", over=True)
    d.box(GX - 1, round(knee) - 1, zc - 1, GX + 1, round(knee), zc + 1, BRASS)
    tube([(GX, knee, zc), (px, py, zc)], 1.15, block="roof", over=True)
    ball((px, py, zc), 1.9, BRASS)
    for z in (zc - 2, zc + 2):                                     # Webs, with a counterweight on the other side
        for i in range(24):
            t = i / 23 * 1.75 - 0.75
            for x, y, _ in near((GX + (px - GX) * t, GY + (py - GY) * t, 0), 1.6 if t > -0.3 else 2.3):
                if _ == 0 and math.hypot(x - GX - (px - GX) * t, y - GY - (py - GY) * t) <= (1.5 if t > -0.3 else 2.2):
                    put(x, y, z, "trim")
for z in range(4, 37):                                             # The shaft itself, broken where the cranks are
    if all(abs(z - zc) > 2 for zc in (31, 21, 11)):
        ring_z(z, GX, GY, -1, 1.6, TUBE + "[axis=z]")
for z in (5, 16, 26):                                              # Trestles like the legs of an insect
    for zz in (z, z + 1):
        for s in (-1, 1):
            for w in (0, 1):
                d.line(GX + s * (6 + w), 1, zz, GX + s * (3 + w), 12, zz, "accent")
                d.line(GX + s * (3 + w), 12, zz, GX + s * (1 + w), 24, zz, "accent")
        d.box(GX - 4, 12, zz, GX + 4, 12, zz, "accent")
        ring_z(zz, GX, GY, 1.6, 3.4, "accent")
        d.set(GX, 26, zz, BONE); d.set(GX, 27, zz, BONE)
    d.box(GX - 8, 1, z, GX - 5, 2, z + 1, "foundation"); d.box(GX + 5, 1, z, GX + 8, 2, z + 1, "foundation")
# A catwalk along the pistons, a bridge from the hall, steps down to the yard
d.box(20, 9, 16, 21, 9, 34, GRATE)
for zc in (31, 21):
    d.box(18, 9, zc - 1, 19, 9, zc + 1, GRATE)
for z in range(16, 35):
    if not any(abs(z - zc) <= 1 for zc in (31, 21)):
        d.set(19, 10, z, RAIL) if d.get(19, 10, z) is None else None
    if z not in (28, 29):
        d.set(22, 10, z, RAIL) if d.get(22, 10, z) is None else None
d.box(19, 9, 35, 22, 9, 35, "trim"); d.box(19, 10, 35, 22, 10, 35, RAIL)
d.box(22, 9, 28, 23, 9, 29, GRATE)
d.clear(22, 10, 28, 23, 12, 29)
for zc in (31, 21):
    for a in range(20):
        x, z = round(GX + 4.6 * math.cos(math.tau * a / 20)), round(zc + 4.6 * math.sin(math.tau * a / 20))
        if x < 18:
            put(x, 10, z, RAIL, over=False)
d.flight(21, 1, 7, "south", 9, width=2, material="trim", under=None)
for z in (10, 13):
    for x in (20, 21):
        d.box(x, 1, z, x, z - 8, z, "accent")
for y in range(1, 10):                                             # The last piston has only a ladder
    for z in (11,):
        d.set(18, y, z, "trim"); d.set(19, y, z, "ladder[facing=east]")
d.clear(19, 10, 11, 19, 12, 11)
for m, zs in ((lambda x: x, (28, 29)), (lambda x: 79 - x, (28, 29))):       # Doors from the hall on to the ledges
    for z in zs:
        for x in range(26, 32):
            d.clear(m(x), 10, z, m(x), 12, z)
            d.set(m(x), 9, z, STEEL)
    for x in (26, 27):
        d.box(m(x), 13, 27, m(x), 13, 30, "trim"); d.box(m(x), 10, 27, m(x), 12, 27, "trim"); d.box(m(x), 10, 30, m(x), 12, 30, "trim")
for z in range(9, 59):                                             # Rails on the ledges
    for x in (24, 55):
        if d.get(x, 10, z) is None and not (x == 24 and z in (28, 29)):
            d.set(x, 10, z, RAIL)

# ------------------------------------------------------------------------------------------------ East flank: the lungs


def bellows(x1, z1, x2, z2, top):
    for y in range(1, top + 1):
        inset = (0, 1, 2, 1)[y % 4]
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                edge = min(x - x1, x2 - x, z - z1, z2 - z)
                corner = min(x - x1, x2 - x) + min(z - z1, z2 - z)
                if edge >= inset and corner >= inset + 2:
                    if edge <= inset + 1 + (y % 4 == 0) or corner <= inset + 3:
                        d.set(x, y, z, "wood" if inset == 0 else "accent" if inset == 1 else FLESH)
                    else:
                        d.clear(x, y, z, x, y, z)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            corner = min(x - x1, x2 - x) + min(z - z1, z2 - z)
            if corner >= 2:
                d.set(x, top + 1, z, "trim" if corner == 2 or min(x - x1, x2 - x, z - z1, z2 - z) == 0 else "roof")
                if corner >= 5 and min(x - x1, x2 - x, z - z1, z2 - z) >= 2:
                    d.set(x, top + 2, z, "roof")
    cx, cz = (x1 + x2) // 2, (z1 + z2) // 2
    d.box(cx - 1, top + 3, cz - 1, cx + 2, top + 3, cz + 1, BRASS)
    d.box(cx, top + 4, cz, cx + 1, top + 4, cz, "lodestone")
    d.box(x1 + 2, 0, z1 + 2, x2 - 2, 0, z2 - 2, "blackstone")
    for y in range(4, top, 4):                                     # Hoops inside, like the rings of a windpipe
        for x in range(x1 + 3, x2 - 2):
            for z in (z1 + 3, z2 - 3):
                put(x, y, z, BONE, over=False)
    return cx, cz


L1, L2 = (58, 23, 73, 35), (58, 7, 73, 19)
bellows(*L1, 21)
bellows(*L2, 9)
for x1, z in ((58, 29), (58, 13)):                                 # Hatches on the side of the alley
    d.clear(x1, 1, z, x1 + 3, 2, z + 1)
    d.box(x1, 3, z - 1, x1 + 1, 3, z + 2, BRASS); d.box(x1, 1, z - 1, x1 + 1, 2, z - 1, BRASS); d.box(x1, 1, z + 2, x1 + 1, 2, z + 2, BRASS)
    d.box(x1, 0, z, x1 + 2, 0, z + 1, "paving")
# The breathing lung: filters, a hammock of chain, a swept floor
for x in range(63, 70):
    for y in range(1, 4):
        if x != 66:
            d.set(x, y, 31, BARS)
d.set(66, 3, 31, BARS)
for x, z in ((64, 28), (68, 28), (64, 33), (68, 33)):
    d.box(x, 9, z, x, 20, z, "iron_chain[axis=y]"); d.set(x, 8, z, LAMP)
    d.set(x, 21, z, "iron_chain[axis=y]")
d.set(70, 1, 32, "cobweb"); d.set(63, 1, 33, "cobweb"); d.loot(69, 1, 33, "warehouse", "west"); d.set(62, 1, 27, "barrel[facing=up]")
# The other one has not breathed for a while: a card table, and the stakes
d.box(65, 1, 12, 66, 1, 13, "wood_fence"); d.box(65, 2, 12, 66, 2, 13, "wood_pressure_plate")
for x, z, s in ((64, 12, "west"), (67, 13, "east"), (65, 11, "north"), (66, 14, "south")):
    d.set(x, 1, z, stairs("wood", s))
d.set(70, 1, 15, "gold_block"); d.set(70, 1, 14, "barrel[facing=up]"); d.set(70, 2, 14, "candle[candles=4,lit=true]"); d.set(69, 1, 16, "skeleton_skull[rotation=11]"); d.loot(70, 1, 12, "treasure", "west")
d.set(61, 1, 16, "barrel[facing=up]"); d.set(62, 1, 16, "barrel[facing=up]"); d.set(61, 2, 16, "flower_pot"); d.set(66, 8, 13, "iron_chain[axis=y]"); d.set(66, 7, 13, LAMP); d.set(66, 9, 13, "iron_chain[axis=y]")

# The beam that lifts them in turn
beam = lambda z: 27.5 + (z - 6) * 0.31
for i in range(0, 125):
    z = 6 + i / 4
    y = beam(z)
    deep = 1.2 + 1.4 * (1 - abs(z - 21) / 16)
    for up in range(-round(deep), round(deep) + 1):
        for x in (65, 66):
            edge = abs(up) == round(deep)
            put(x, round(y) + up, round(z), "trim" if edge else "roof")
for zz in (20, 21, 22):                                            # On an A-shaped trestle
    for s in (-1, 1):
        for w in (0, 1):
            if zz != 21:
                d.line(65.5 + s * 8.5 + s * w, 1, zz, 65.5 + s * 1.5 + s * w, 32, zz, "accent")
for x in range(62, 70):
    d.set(x, 32, 21, TUBE + "[axis=x]")
for x in (61, 62, 63, 68, 69, 70):
    d.box(x, 31, 20, x, 33, 22, "accent")
for x in (62, 69):
    d.set(x, 34, 21, BONE); d.set(x, 35, 21, BONE)
d.box(58, 14, 20, 59, 14, 22, "accent"); d.box(72, 14, 20, 73, 14, 22, "accent")
for z, low in ((29, 25), (13, 13)):                                # Chains to the lids
    high = round(beam(z)) - 2
    d.box(64, round(beam(z)) - 1, z, 67, round(beam(z)) + 1, z, BRASS)
    for x in (64, 65, 66, 67):
        if x in (64, 67):
            d.box(x, low - 1, z, x, high, z, "iron_chain[axis=y]")
    d.box(64, low - 1, z, 67, low - 1, z, BRASS)
pin = (EX + 3.0, EY + 4.2)                                         # The rod from the crank on the wheel
ball((pin[0], pin[1], 37), 1.8, BRASS)
tube([(pin[0], pin[1], 37), (65.5, round(beam(36.5)), 36.5)], 1.0, block="roof", over=True)
ball((65.5, beam(36.5), 36.5), 2.1, BRASS)
# Windpipes
tube([(60, 16, 28), (56, 17.5, 28), (52.5, 20, 28)], 2.2, block="roof", ring=BRASS, every=3)
tube([(60, 6, 11), (57, 7, 11), (57, 13, 11), (53, 17, 11)], 1.7, block="roof", ring=BRASS, every=4)

# ------------------------------------------------------------------------------------------------ Forelegs


def claws(mid, m):
    """Four claws that dig into the forecourt."""
    for off, reach in ((-7, 0), (-3, 1.6), (4, 1.6), (8, 0)):
        x = mid + off - 0.5
        ball((x, 6.5, 73), 2.3, "trim", over=False, lowest=1)
        tube([(x, 6.5, 73), (x + off * 0.03, 8, 75), (x + off * 0.06, 5, 76.4 + reach * 0.6), (x + off * 0.1, 1, 77 + reach * 0.6)], 1.7, 0.4, block=BONE, over=False, lowest=1)


def foreleg(mid, x1, x2):
    """A turbine casing: a round roof on upright sides, with bands and a row of round portholes."""
    d.box(x1, 0, 47, x2, 0, 73, "paving")
    for z in range(47, 74):
        band = (z - 47) % 6 in (0, 1)
        for x in range(x1 - 1, x2 + 2):
            for y in range(1, 14):
                r = math.hypot(x - mid, max(0, y - 4))
                if r <= 6.6:
                    d.clear(x, y, z, x, y, z)
                elif r <= (8.4 if band else 7.6):
                    d.set(x, y, z, "trim" if band else "wall" if y > 3 else "foundation")
    for x in range(x1, x2 + 1):                                    # Both ends
        for y in range(1, 12):
            if math.hypot(x - mid, max(0, y - 4)) <= 7.6:
                for z in (47, 73):
                    d.set(x, y, z, "accent")
    ring_z(74, mid, 5, 5.4, 7.8, "trim", low=1)
    for z in (50, 56, 62, 68):                                     # Portholes, three layers wide
        for x in (x1, x2):
            for zz in (z, z + 1, z + 2):
                for y in (2, 3, 4):
                    if (zz != z + 1) + (y != 3) < 2:
                        d.set(x, y, zz, "red_stained_glass_pane")
                    else:
                        d.set(x, y, zz, "accent")
            out = -1 if x == x1 else 1
            for zz in (z, z + 2):
                d.set(x + out, 5, zz, "trim_slab[type=bottom]")
            d.set(x + out, 5, z + 1, "trim_slab[type=bottom]")
    for z in range(49, 72, 6):                                     # A crest along the top
        d.box(mid, 12, z + 3, mid, 13, z + 3, BONE) if x1 < 40 else d.box(mid, 12, z + 3, mid + 0, 13, z + 3, BONE)


foreleg(14, 7, 21)
foreleg(65, 58, 72)
claws(14, 0)
claws(65, 0)
for mid in (14, 65):                                               # A way in between the claws
    d.clear(mid - 1, 1, 73, mid + 1, 3, 79)
    for z in (74,):
        d.box(mid - 2, 1, z, mid - 2, 4, z, "trim"); d.box(mid + 2, 1, z, mid + 2, 4, z, "trim"); d.box(mid - 1, 4, z, mid + 1, 4, z, "trim")
    d.box(mid - 1, 0, 73, mid + 1, 0, 79, "paving")
    dial("south", 74, mid, 8, 2.4, 70)

# Passages from the bed into both legs
for xs in (range(21, 26), range(54, 59)):
    for x in xs:
        d.box(x, 0, 51, x, 4, 54, "accent")
        d.box(x, 0, 52, x, 0, 53, "paving")
        d.clear(x, 1, 52, x, 3, 53)
        if x in (22, 23, 24, 55, 56, 57):
            d.set(x, 5, 51, "roof_stairs[facing=south]"); d.set(x, 5, 54, "roof_stairs[facing=north]"); d.box(x, 5, 52, x, 5, 53, "roof")

# West: three wheels turning in a channel of lava
d.box(11, -3, 49, 17, 0, 70, "blackstone")
d.box(12, -2, 50, 16, 0, 69, "lava")
d.box(12, -2, 50, 16, -2, 69, "blackstone")
for z in range(49, 71):
    for x in (11, 17):
        d.set(x, 1, z, BARS)
for x in range(11, 18):
    d.set(x, 1, 49, BARS); d.set(x, 1, 70, BARS)
for zc, turn in ((54, 0.0), (60, 0.35), (66, 0.7)):
    for z in range(zc - 5, zc + 6):
        for y in range(-1, 9):
            r, a = math.hypot(y - 3, z - zc), math.atan2(y - 3, z - zc)
            for x in (13, 14, 15):
                if r <= 4.3 and 50 <= z <= 69 and (y > 0 or r <= 3.9):
                    paddle = abs(((a + turn) * 8 / math.tau) % 1 - 0.5) < 0.27
                    if r <= 1.2:
                        d.set(x, y, z, "chiseled_polished_blackstone")
                    elif r <= 2.3 and x == 14 or r > 2.3 and paddle:
                        d.set(x, y, z, "waxed_weathered_cut_copper" if r > 2.3 else BRASS_PLAIN)
    for x in (12, 16):
        d.set(x, 3, zc, TUBE + "[axis=x]")
    for x in (11, 17):
        d.box(x, 1, zc, x, 3, zc, "paving")
        d.set(x, 4, zc, "polished_blackstone_brick_slab[type=bottom]")
for z in (57, 63):                                                 # Gangways across
    for x in range(12, 17):
        d.set(x, 0, z, GRATE)
        d.clear(x, 1, z, x, 3, z)
    for x in (11, 17):
        d.clear(x, 1, z, x, 1, z)
    for x in range(12, 17):
        for zz in (z - 1, z + 1):
            if d.get(x, 1, zz) is None:
                d.set(x, 1, zz, BARS)
for z in (51, 57, 63, 69):
    d.set(14, 10, z, LAMP)
    for x, y in ((9, 7), (19, 7)):
        d.set(x, y, z, "waxed_oxidized_copper")
for z in range(48, 73):
    for x in (8, 20):
        d.set(x, 6, z, TUBE + "[axis=z]")
    for x in (9, 19):
        d.set(x, 8, z, "waxed_oxidized_copper" if z % 6 else BRASS)
d.set(8, 1, 48, "barrel[facing=up]"); d.set(8, 1, 49, "smithing_table"); d.set(20, 1, 48, "blast_furnace[facing=west]")
d.set(8, 1, 60, stairs("wood", "west")); d.set(8, 1, 61, stairs("wood", "west"))
d.loot(8, 1, 71, "tools", "east"); d.set(20, 1, 71, "cauldron"); d.set(20, 1, 58, "lever[face=floor,facing=west]"); d.set(20, 1, 64, "lever[face=floor,facing=west]")

# East: the canteen below, the sleeping cages above
d.box(59, 0, 48, 71, 0, 72, CHECK("paving", "paving_2"))
d.box(59, 5, 48, 71, 5, 72, "crimson_planks")
d.box(59, 1, 55, 71, 4, 55, "paving")
for x in (59, 60, 62, 63, 65, 66, 68):
    d.clear(x, 2, 55, x, 3, 55) if x > 61 else None
d.clear(60, 1, 55, 61, 3, 55)
for x in range(62, 69):                                            # Serving hatch and kitchen
    d.set(x, 1, 56, "wood_slab[type=top]")
d.set(63, 2, 56, "cake"); d.set(65, 2, 56, "flower_pot"); d.set(66, 2, 56, "flower_pot"); d.set(67, 2, 56, "bell[attachment=floor,facing=south]")
for x, block in ((62, "smoker[facing=south,lit=false]"), (63, "smoker[facing=south,lit=false]"), (64, "cauldron"), (65, "smoker[facing=south,lit=false]"), (66, "crafting_table"), (67, "composter"), (68, "barrel[facing=up]")):
    d.set(x, 1, 48, block)
d.box(62, 4, 48, 66, 4, 49, BRASS_PLAIN)
d.loot(69, 1, 48, "kitchen", "south"); d.set(65, 1, 51, "cauldron"); d.set(66, 1, 51, "wood"); d.set(66, 2, 51, "skeleton_skull[rotation=0]")
d.set(64, 1, 51, "wood")
for z in (59, 63, 67):                                             # Long tables
    d.box(61, 1, z, 67, 1, z, "crimson_slab[type=top]")
    for x in range(61, 68):
        if (x + z) % 5:
            d.set(x, 1, z - 1, stairs("wood", "north")); d.set(x, 1, z + 1, stairs("wood", "south"))
    d.set(62, 2, z, "flower_pot"); d.set(65, 2, z, "candle[candles=2,lit=false]"); d.set(67, 2, z, "crimson_fungus" if z == 63 else "flower_pot")
    d.set(64, 4, z, LAMP)
d.set(59, 1, 71, "paving"); d.set(59, 2, 71, "brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]")
d.set(59, 1, 70, "cauldron"); d.set(71, 1, 57, "composter"); d.set(71, 1, 58, "composter")
d.flight(70, 1, 66, "north", 5, width=2, material="polished_blackstone", under="paving")
for z in range(62, 68):
    d.set(69, 6, z, RAIL)
d.box(70, 6, 67, 71, 6, 67, RAIL)
for z in range(49, 72, 3):                                         # Bunks in cages, and coffins for the day shift
    if d.get(60, 5, z) and z < 71:
        d.box(59, 6, z, 61, 6, z, "polished_blackstone_slab[type=bottom]" if z % 2 else "crimson_slab[type=bottom]")
        d.box(59, 6, z + 1, 61, 7, z + 1, BARS)
        d.set(60, 9, z, "iron_chain[axis=y]") if z % 2 else None
        if z in (52, 64):
            d.set(59, 7, z, "skeleton_skull[rotation=12]")
    if z < 60:
        d.box(69, 6, z, 71, 6, z, "crimson_slab[type=bottom]"); d.box(69, 6, z + 1, 71, 7, z + 1, BARS)
for z in (54, 63):
    d.set(65, 10, z, LAMP)
d.set(64, 6, 71, "crimson_shelf[facing=north]"); d.set(66, 6, 71, "barrel[facing=up]"); d.set(66, 7, 71, "candle[candles=1,lit=false]"); d.loot(67, 6, 71, "home", "north")
d.box(64, 5, 59, 66, 5, 61, "red_nether_bricks"); d.set(65, 6, 60, "soul_campfire[facing=north,lit=true]"); d.set(65, 5, 60, "red_nether_bricks")
for x, z, s in ((63, 60, "west"), (67, 60, "east"), (65, 58, "north")):
    d.set(x, 6, z, stairs("polished_blackstone", s))

# Inspection walks: from the deck of the heart over to the crests of the legs
for m, s in ((lambda x: x, 1), (lambda x: 79 - x, -1)):
    for z in (52, 53):
        for x in range(18, 24):
            d.set(m(x), 9, z, GRATE)
            d.clear(m(x), 10, z, m(x), 12, z)
        d.clear(m(24), 10, z, m(24), 12, z)
        d.clear(m(25), 10, z, m(25), 12, z)
        d.set(m(17), 10, z, "trim"); d.set(m(18), 10, z, "trim_slab[type=bottom]")
        d.clear(m(17), 11, z, m(17), 13, z); d.clear(m(16), 12, z, m(16), 14, z)
        d.set(m(16), 11, z, "trim")
    for z in (51, 54):
        for x in range(20, 24):
            if d.get(m(x), 10, z) is None:
                d.set(m(x), 10, z, RAIL)
            if d.get(m(x), 9, z) is None:
                d.set(m(x), 9, z, "trim")
# A ladder on the dynamo, and one to the valves on top of the heart
for y in range(10, 16):
    d.set(37, y, 19, "ladder[facing=north]")
d.box(38, 16, 44, 38, 25, 44, TUBE + "[axis=y]"); d.set(38, 26, 44, BRASS)
for y in range(17, 25):
    d.set(39, y, 44, "ladder[facing=east]")
for z in (45, 46, 47):
    for x in (39, 40):
        d.clear(x, 23, z, x, 25, z)
        d.set(x, 22, z, GRATE)

# ------------------------------------------------------------------------------------------------ Along the spine

d.clear(38, 33, 31, 41, 35, 32)
d.box(38, 32, 31, 41, 32, 32, STEEL)
d.box(37, 33, 31, 37, 36, 31, "trim"); d.box(42, 33, 31, 42, 36, 31, "trim"); d.box(38, 36, 31, 41, 36, 31, "trim")
for z in range(10, 31):
    for x in range(37, 43):
        d.set(x, 31, z, GRATE if 38 <= x <= 41 else "trim")
    for x in (37, 42):
        d.set(x, 32, z, RAIL)
d.box(37, 31, 9, 42, 31, 9, "trim"); d.box(37, 32, 9, 42, 32, 9, RAIL)
for i, z in enumerate((13, 18, 23, 28)):                           # Exhaust pipes, taller towards the head
    for m in (lambda x: x, lambda x: 79 - x):
        tall = 37 + i * 2
        tube([(m(33), 27, z), (m(32), 33, z), (m(30.6), tall, z - 1)], 1.6, block="roof", ring="trim", every=5)
        x, zz = round(m(30.6)), z - 1
        d.set(x, tall + 1, zz, "magma_block")
for z in (12, 20):
    d.set(39, 32, z, "polished_blackstone_wall"); d.set(39, 33, z, "soul_lantern[hanging=false]")
d.set(40, 32, 11, stairs("wood", "south")); d.set(39, 32, 11, stairs("wood", "south"))       # Best seat in the city

# ------------------------------------------------------------------------------------------------ Arteries, spreading over the plot

VEIN = lambda x, y, z: "magma_block" if (x * 3 + y * 7 + z * 5) % 23 == 0 else FLESH
for m in (lambda x: x, lambda x: 79 - x):
    for path, r in (
        ([(24, 6, 57), (21, 13, 58), (15, 16, 59), (6, 13, 60), (3, 6, 61), (3, -1, 62)], 1.35),
        ([(24, 6, 48), (20, 14, 49), (12, 15, 51), (5, 11, 52), (2.5, 5, 50), (2.5, -1, 49)], 1.2),
        ([(26, 7, 61), (25, 8, 65), (25, 5, 70), (26, -1, 74)], 1.15),
        ([(32, 24, 57), (24, 24, 62), (17, 17, 67), (14, 11, 68)], 1.3),
    ):
        tube([(m(x), y, z) for x, y, z in path], r, block=VEIN, ring="trim", every=6)
    for x, z in ((3, 62), (3, 49), (26, 74)):                      # Where they go into the ground
        for a in range(-2, 3):
            for b in range(-2, 3):
                if 1.6 < math.hypot(a, b) <= 2.3:
                    put(round(m(x)) + a, 1, z + b, "trim_slab[type=bottom]", over=False)
tube([(24, 5, 12), (23, 8, 4), (12, 8, 2.5), (4, 5, 3), (3, -1, 5)], 1.2, block=VEIN, ring="trim", every=6)
tube([(73, 6, 32), (76, 7, 33), (76.5, 4, 37), (76.5, -1, 38)], 1.2, block=VEIN, ring="trim", every=6)
tube([(6, 5, 21), (3, 7, 21), (2.5, 3, 22), (2.5, -1, 22)], 1.2, block=VEIN, ring="trim", every=6)
tube([(6, 5, 31), (3, 6, 31), (2.5, 3, 30), (2.5, -1, 30)], 1.2, block=VEIN, ring="trim", every=6)

# ------------------------------------------------------------------------------------------------ Forecourt and yards

for m, s in ((lambda x: x, 1), (lambda x: 79 - x, -1)):            # Basins where the machine drips
    d.box(m(28), 1, 66, m(33), 1, 76, "trim")
    d.box(m(28), -1, 66, m(33), 0, 76, "foundation")
    d.box(m(29), 0, 67, m(32), 1, 75, "lava")
    for z in (66, 71, 76):
        for x in (28, 33):
            d.box(m(x), 1, z, m(x), 2 + (z == 71), z, "accent")
            d.set(m(x), 3 + (z == 71), z, BONE)
    for z in (68, 74):
        d.set(m(30), 0, z, TUBE + "[axis=y]"); d.set(m(30), 1, z, TUBE + "[axis=y]"); d.set(m(30), 2, z, "magma_block")
    d.set(m(35), 1, 64, "trim_wall"); d.set(m(35), 2, 64, "trim_wall"); d.set(m(35), 3, 64, "soul_lantern[hanging=false]")
    d.set(m(35), 1, 77, "trim_wall"); d.set(m(35), 2, 77, "trim_wall"); d.set(m(35), 3, 77, "soul_lantern[hanging=false]")
    for z in range(65, 77, 3):
        d.set(m(35), 1, z + 1, "nether_brick_fence") if z % 2 else None
# Coal in the yard, a barrow way, crates
for cx, cz, r in ((26, 6, 0), (70, 3, 2.6), (75, 5, 2.2), (6, 8, 0)):
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
            h = round(r - math.hypot(x - cx, z - cz) + 0.4)
            for y in range(1, h + 1):
                put(x, y, z, "coal_block" if (x + z) % 5 else "blackstone", over=False)
for z in range(6, 36):
    put(56, 0, z, "road"); put(57, 0, z, "road"); put(23, 0, z, "road") ; put(22, 0, z, "road")
for x, y, z in ((77, 1, 25), (77, 1, 26), (77, 2, 25), (77, 1, 28), (1, 1, 40), (1, 1, 41), (2, 1, 40), (1, 2, 40)):
    put(x, y, z, "wood")
for x, z in ((3, 77), (76, 77), (3, 2), (76, 9), (1, 36), (77, 42)):
    if d.get(x, 1, z) is None:
        d.box(x, 1, z, x, 3, z, "trim_wall"); d.set(x, 4, z, "soul_lantern[hanging=false]")
d.save()
