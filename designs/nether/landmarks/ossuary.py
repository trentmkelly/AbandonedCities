"""The great ossuary: a round palace of the dead, clutched by eight spines.

  Below    the crypt, floor on layer -4: rows of sarcophagi round the tomb of the first of them
  Ground   portal between two thigh bones; porter (south-west), souvenirs (south-east), sorting room (north-east),
           the caretaker's flat (north-west); all round them the ambulatory
  Above    a ramp climbs three times round the inside, past niches, 8 layers a turn: to the terrace (10), the galleries
           over the door (8 and 16) and the ring under the dome (24), with a balcony outside
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("ossuary", "Great ossuary", world="nether")
CX, CZ = 19.5, 17.5                                                 # The middle of the rotunda lies between four blocks
RISE, TURNS, SPRING, TERRACE = 8, 3, 24, 10
BONE, BONE_X, BONE_Z = "bone_block[axis=y]", "bone_block[axis=x]", "bone_block[axis=z]"
SOUL, SOUL_UP = "soul_lantern[hanging=true]", "soul_lantern[hanging=false]"
CHAIN, BARS, LAMP = "iron_chain[axis=y]", "iron_bars", "redstone_lamp"
PALE = "smooth_quartz"


# ------------------------------------------------------------------------------------------------ Tools

def radius(x, z):
    return math.hypot(x - CX, z - CZ)


def part(x, z):
    """How far round this is, from 0 to 1: south, west, north, east."""
    return (math.atan2(-(x - CX), z - CZ) / (2 * math.pi)) % 1


def at(f, r):
    """The place at this part of the circle and this distance."""
    return CX - math.sin(2 * math.pi * f) * r, CZ + math.cos(2 * math.pi * f) * r


def cell(f, r):
    x, z = at(f, r)
    return round(x), round(z)


def ring(r1, r2):
    """All columns with r1 < distance <= r2."""
    for x in range(0, 40):
        for z in range(0, 40):
            if r1 < radius(x, z) <= r2:
                yield x, z


def outward(x, z):
    """The side of the compass that points away from the middle."""
    a, b = x - CX, z - CZ
    return ("east" if a > 0 else "west") if abs(a) > abs(b) else ("south" if b > 0 else "north")


def ends(x, z):
    """Long bones stacked with their ends towards the middle."""
    return BONE_X if outward(x, z) in ("east", "west") else BONE_Z


FLAT = 0.055                                                        # Landings on the axis of the door


def climb(f):
    """Height of the ramp within one turn, in half layers."""
    t = min(1, max(0, (f - FLAT) / (1 - 2 * FLAT)))
    return round(t * RISE * 2) / 2


def face(side, plane):
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def checker(one, two, size=1):
    return lambda x, y, z: one if (x // size + z // size) % 2 else two


def curve(*points, steps=16):
    result = []
    for i in range(steps + 1):
        t, line = i / steps, list(points)
        while len(line) > 1:
            line = [tuple(a[k] + (b[k] - a[k]) * t for k in range(3)) for a, b in zip(line, line[1:])]
        result.append(line[0])
    return result


def tube(points, r1, r2, block):
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total, done = sum(lengths), 0
    for (a, b), length in zip(zip(points, points[1:]), lengths):
        steps = max(1, int(length * 3))
        for i in range(steps + 1):
            t = i / steps
            r = r1 + (r2 - r1) * (done + length * t) / total
            p = [a[k] + (b[k] - a[k]) * t for k in range(3)]
            if r <= 0.55:
                d.set(*(round(v) for v in p), block)
                continue
            for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1):
                for y in range(math.floor(p[1] - r), math.ceil(p[1] + r) + 1):
                    for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1):
                        if math.dist((x, y, z), p) <= r:
                            d.set(x, y, z, block)
        done += length


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 39, 0, 39, "paving")
d.box(1, 0, 34, 38, 0, 38, checker("paving", "paving_2", 2))

# ------------------------------------------------------------------------------------------------ The square base

X1, X2, Z1, Z2 = 2, 37, 2, 33


def room(x, z):
    """The four corners outside the drum."""
    return X1 < x < X2 and Z1 < z < Z2 and radius(x, z) > 15.1 and not (abs(x - CX) < 5 or abs(z - CZ) < 4)


for x in range(X1, X2 + 1):
    for z in range(Z1, Z2 + 1):
        if room(x, z):
            d.set(x, 0, z, "floor")
            d.set(x, TERRACE, z, "flat_roof")
        elif radius(x, z) > 13:
            d.box(x, 1, z, x, TERRACE - 1, z, "foundation" if X1 < x < X2 and Z1 < z < Z2 else "wall")
            d.set(x, TERRACE, z, "flat_roof")
        d.set(x, 1, z, "foundation") if x in (X1, X2) or z in (Z1, Z2) else None
        if x in (X1, X2) or z in (Z1, Z2):
            d.set(x, 2, z, "foundation")
            d.set(x, TERRACE, z, "trim")

SKULLS = {side: f"skeleton_wall_skull[facing={side}]" for side in ORDER}
BAYS = {"north": (7, 13, 20, 26, 32), "south": (6, 11, 28, 33), "west": (6, 12, 18, 24, 30), "east": (6, 12, 18, 24, 30)}


def bay(side, plane, a, window=True):
    """Stacked thigh bones behind a pointed arch; a window where there is a room behind."""
    put = face(side, plane)
    low, high = ("north", "south") if SIDES[side][0] else ("west", "east")
    grain = BONE_X if SIDES[side][0] else BONE_Z
    for i in range(-1, 2):
        for y in range(3, 8 - abs(i)):
            put(a + i, y, 0, grain)
        put(a + i, 2, 1, slab("trim", top=True))
    if window:
        for y in (4, 5, 6):
            put(a, y, 0, "nether_brick_fence" if y != 5 else BARS)
    else:
        put(a, 4, 0, grain)
        put(a, 5, 1, SKULLS[side])
        put(a - 1, 4, 1, SKULLS[side])
        put(a + 1, 4, 1, SKULLS[side])
        put(a, 3, 1, SKULLS[side])
    for i, y in ((-1, 7), (1, 7)):
        put(a + i, y, 0, "trim")
        put(a + i, y, 1, stairs("trim", high if i < 0 else low))
    put(a, 8, 0, "trim")
    put(a, 8, 1, "trim")
    for i in (-2, 2):
        for y in range(3, 7):
            put(a + i, y, 1, "trim_wall")
        put(a + i, 2, 1, "trim")
        put(a + i, 7, 1, "trim")


def pier(side, plane, a):
    """A femur set upright, with its knuckles at both ends."""
    put = face(side, plane)
    for y in range(1, TERRACE):
        put(a, y, 1, "foundation" if y == 1 else "accent" if y not in (2, TERRACE - 1) else "trim")
    put(a, TERRACE, 1, "trim")
    put(a, TERRACE + 1, 1, "trim_wall")


for side, plane, lo, hi in (("north", Z1, X1, X2), ("south", Z2, X1, X2), ("west", X1, Z1, Z2), ("east", X2, Z1, Z2)):
    put = face(side, plane)
    for a in range(lo, hi + 1):
        put(a, TERRACE, 1, stairs("trim", opposite(side), top=True))
        put(a, TERRACE + 1, 0, "trim_wall")
        if (a - lo) % 5 == 0:
            put(a, TERRACE + 1, 0, "trim")
            put(a, TERRACE + 2, 0, "skeleton_skull[rotation=%d]" % {"south": 0, "west": 4, "north": 8, "east": 12}[side])
    for a in range(lo + 1, hi, 2):
        put(a, TERRACE - 1, 1, SKULLS[side])
    for a in range(lo + 1, hi):
        put(a, TERRACE - 2, 0, "accent")
    middles = BAYS[side]
    for a in middles:
        dx, dz = SIDES[side]
        behind = (plane - dx, a) if dx else (a, plane - dz)
        bay(side, plane, a, room(*behind))
    spots = sorted({(p + q) // 2 for p, q in zip(middles, middles[1:]) if 5 < q - p <= 8} | {lo + 1, hi - 1})
    for a in spots:
        pier(side, plane, a)


# ------------------------------------------------------------------------------------------------ The drum, the dome

for x, z in ring(13, 15):
    inside = radius(x, z) <= 14
    for y in range(-3, SPRING + 1):
        if inside:
            post = abs((part(x, z) * 12) % 1 - 0.5) * 2 * math.pi * 13.5 / 12
            d.set(x, y, z, "accent" if y in (0, 7, 8, 15, 16, 23) else "trim" if post < 0.9 else ends(x, z))
        elif y >= TERRACE:
            d.set(x, y, z, "foundation" if y == TERRACE + 1 else "trim" if y in (TERRACE + 2, 21) else "wall")
        else:
            d.set(x, y, z, "foundation")
for f8 in range(8):                                                 # Tall windows between the spines
    f = f8 / 8
    for x, z in ring(13, 15):
        away = abs((part(x, z) - f + 0.5) % 1 - 0.5) * 2 * math.pi * 14
        if away < 1.45:
            tall = 19 if away < 0.75 else 18
            for y in range(TERRACE + 4, tall + 1):
                if radius(x, z) > 14:
                    d.set(x, y, z, "cyan_stained_glass" if (y - TERRACE) % 3 else "nether_brick_fence")
                else:
                    d.clear(x, y, z, x, y, z)
        elif away < 2.6 and radius(x, z) > 14:
            d.box(x, TERRACE + 3, z, x, 19, z, "accent")
for x, z in ring(15, 16.2):                                         # Plinth, sills and cornice, each a step further out
    d.set(x, TERRACE + 1, z, slab("trim"))
    d.set(x, 21, z, slab("trim", top=True))
    d.set(x, 22, z, "trim")
    d.set(x, 23, z, "accent")
for x, z in ring(16.2, 17.2):
    d.set(x, 23, z, stairs("trim", opposite(outward(x, z)), top=True))
for x, z in ring(14, 17.2):
    d.set(x, SPRING, z, "trim")
for x, z in ring(16.2, 17.2):
    d.set(x, SPRING + 1, z, "trim_wall")
for i in range(32):                                                 # Skulls look down from under the cornice
    x, z = cell((i + 0.5) / 32, 15.7)
    d.set(x, 21, z, "trim")
    x, z = cell((i + 0.5) / 32, 16.7)
    if d.get(x, 22, z) is None:
        d.set(x, 22, z, SKULLS[outward(x, z)])

d.dome(CX, SPRING, CZ, 14.2, "roof", height=13)
for x in range(4, 36):                                              # Within, a night sky that nobody down here has ever seen
    for z in range(2, 34):
        for up in range(0, 14):
            r = (radius(x, z) / 13.4) ** 2 + (up / 12.2) ** 2
            if r <= 1 and up:
                if d.get(x, SPRING + up, z) == "roof":
                    continue
                shell = (radius(x, z) / 13.4) ** 2 + ((up + 1.0) / 12.2) ** 2 > 1 or ((radius(x, z) + 1.0) / 13.4) ** 2 + (up / 12.2) ** 2 > 1
                if shell:
                    rib = min(abs((part(x, z) * 12 + 0.5) % 1 - 0.5), 1) * 2 * math.pi * radius(x, z) / 12
                    star = (x * 73 + z * 151 + up * 37 + x * z) % 19 == 0
                    d.set(x, SPRING + up, z, BONE if rib < 0.6 and radius(x, z) > 4 else "glowstone" if star else "black_concrete")
                else:
                    d.clear(x, SPRING + up, z, x, SPRING + up, z)

# Eight spines climb out of the terrace and close over the dome
for k in range(8):
    f = (k + 0.5) / 8
    line = []
    for r, y in ((17.6, TERRACE + 1), (17.9, 15), (17.8, 21), (17.2, 25), (15.6, 29), (12.8, 33), (9.4, 36), (5.6, 38.4), (3.6, 39.6)):
        x, z = at(f, r)
        line.append((x, y, z))
    steps = []
    for a, b in zip(line, line[1:]):
        n = max(1, int(math.dist(a, b) * 2))
        steps += [tuple(a[j] + (b[j] - a[j]) * i / n for j in range(3)) for i in range(n)]
    seen = []
    for p in steps:
        c = tuple(round(v) for v in p)
        if c not in seen:
            seen.append(c)
    for i, (x, y, z) in enumerate(seen):
        if not (0 <= x < 40 and 0 <= z < 40):
            continue
        d.set(x, y, z, BONE)
        if i % 3 == 1:                                              # A vertebra: wings to the sides and a thorn outwards
            tx, tz = math.cos(2 * math.pi * f), math.sin(2 * math.pi * f)
            for s in (-1, 1):
                d.set(round(x + tx * s), y, round(z + tz * s), "trim")
            ox, oz = -math.sin(2 * math.pi * f), math.cos(2 * math.pi * f)
            tip = round(x + ox * 1.2), y + (1 if y > 26 else 0), round(z + oz * 1.2)
            if 0 <= tip[0] < 40 and 0 <= tip[2] < 40:
                d.set(*tip, "trim")
    x, z = cell(f, 17.6)
    d.box(x - 1, TERRACE + 1, z - 1, x + 1, TERRACE + 1, z + 1, lambda a, y, b: "trim" if X1 < a < X2 and Z1 < b < Z2 else None)

# The lantern on top: a bowl of soul fire in a crown of horns
d.cylinder(CX, 36, CZ, 3.9, 38, "trim")
d.cylinder(CX, 39, CZ, 3.2, 39, "soul_soil")
d.cylinder(CX, 39, CZ, 3.9, 40, "trim", inner=2.6)
d.cylinder(CX, 40, CZ, 2.4, 40, "soul_fire")
d.cylinder(CX, 40, CZ, 1.0, 40, "soul_soil")
d.cylinder(CX, 41, CZ, 1.0, 41, "soul_fire")
for k in range(8):
    f = k / 8
    (a, b), (e, g), (h, i) = at(f, 3.6), at(f, 6.6), at(f, 3.0)
    tube(curve((a, 40, b), (e, 43, g), (h, 49 if k % 2 == 0 else 47, i), steps=12), 0.5, 0.4, "trim" if k % 2 else BONE)

# ------------------------------------------------------------------------------------------------ The hollow inside

for x, z in ring(-1, 13):
    d.box(x, -3, z, x, 0, z, "air")
    d.clear(x, 1, z, x, SPRING, z)
    d.set(x, -4, z, "polished_blackstone" if radius(x, z) > 9 else "red_nether_bricks" if (x + z) % 4 == 0 else "polished_blackstone_bricks")
    if radius(x, z) > 9:                                            # The ambulatory, over the galleries of the crypt
        r = radius(x, z)
        d.set(x, 0, z, PALE if r <= 10 or r > 12.2 else checker("red_nether_bricks", "polished_blackstone")(x, 0, z))
for f12 in range(12):                                               # Twelve pillars of long bones, tied with stone rings
    f = (f12 + 0.5) / 12
    x, z = cell(f, 9.3)
    d.box(x, -3, z, x, SPRING + 1, z, BONE)
    for y in (-3, 0, 7, 8, 15, 16, SPRING):
        d.set(x, y, z, "trim")
PILLARS = {cell((i + 0.5) / 12, 9.3) for i in range(12)}

# The ramp. The last turn ends on the ring under the dome
for turn in range(TURNS + 1):
    for x, z in ring(9, 13):
        f = part(x, z)
        if turn == TURNS and not (f <= 0.5 or f >= 1 - FLAT):
            continue
        h = turn * RISE + (climb(f) if turn < TURNS else 0)
        if turn == TURNS and f >= 1 - FLAT:
            continue
        if turn == 0 and f <= FLAT + 0.01:
            continue
        if h <= 0 or (x, z) in PILLARS:
            continue
        r = radius(x, z)
        whole = h == int(h)
        edge = r <= 10 or r > 12.2
        if whole:
            d.set(x, int(h), z, "trim" if edge else "roof")
        else:
            d.set(x, int(h), z, "trim")
            d.set(x, int(h) + 1, z, slab("trim" if edge else "roof"))
        if h >= 1 and r <= 10:                                      # Balustrade, and stone under the edge
            d.set(x, int(h) + (1 if whole else 2), z, "polished_calcite_wall")
        if int(h) > 1 and d.get(x, int(h) - 1, z) is None and edge and r > 12.2:
            d.set(x, int(h) - 1, z, "trim")
for x, z in ring(9, 10):                                            # Round the hole in the ground floor
    if (x, z) not in PILLARS and d.get(x, 1, z) is None and not (z > CZ and abs(x - CX) < 2):
        d.set(x, 1, z, "polished_calcite_wall")
# Where the ring under the dome ends, a rail
for x, z in ring(9, 13):
    if 0.485 < part(x, z) <= 0.5 and d.get(x, SPRING, z):
        d.set(x, SPRING + 1, z, "polished_calcite_wall")

# Niches in the wall of bones, each with a tenant
TENANTS = ["skeleton_skull", "skeleton_skull", "candle", "skeleton_skull", "wither_skeleton_skull", "pot", "skeleton_skull", "soul", "skeleton_skull", "empty", "piglin_head", "skeleton_skull", "candle", "gold"]
count = 0
for turn in range(TURNS):
    for i in range(28):
        f = (i + 0.5) / 28
        x, z = cell(f, 13.5)
        a, b = cell(f, 12.5)
        if not 13 < radius(x, z) <= 14:
            continue
        window = min(abs((f * 8 + 0.5) % 1 - 0.5), 1) < 0.17
        feet = turn * RISE + climb(f) + 1
        y = math.ceil(feet) + 1
        if turn == 0 and (f < 0.09 or f > 0.93) or window and TERRACE < y < 20 or y > SPRING - 3:
            continue
        who = TENANTS[count % len(TENANTS)]
        count += 1
        d.clear(x, y, z, x, y + 1, z)
        turned = round(f * 16 + 8) % 16                             # They all look to the middle
        if who.endswith(("skull", "head")):
            d.set(x, y, z, f"{who}[rotation={turned}]")
        elif who == "candle":
            d.set(x, y, z, f"candle[candles={1 + count % 4},lit=true]")
        elif who == "pot":
            d.set(x, y, z, "decorated_pot[facing=north]")
        elif who == "soul":
            d.set(x, y, z, SOUL_UP)
        elif who == "gold":
            d.set(x, y, z, "gold_block")
            d.set(x, y + 1, z, f"skeleton_skull[rotation={turned}]")
for i in range(40):                                                 # Down in the crypt they lie in rows
    x, z = cell((i + 0.5) / 40, 13.5)
    if 13 < radius(x, z) <= 14 and i % 2 == 0 and part(x, z):
        d.clear(x, -2, z, x, -2, z)
        d.set(x, -2, z, f"skeleton_skull[rotation={round((i + 0.5) / 40 * 16 + 8) % 16}]" if i % 6 else SOUL_UP)

# ---- The crypt: a wide stair, two aisles of sarcophagi, and the first of them in the middle
d.box(18, 0, 26, 21, 0, 27, "air")
for i in range(4):
    for x in range(18, 22):
        d.set(x, -3 + i, 23 + i, stairs("trim", "south"))
        if i:
            d.box(x, -3, 23 + i, x, -4 + i, 23 + i, "trim")
d.box(18, 0, 27, 21, 0, 27, PALE)
for x in (17, 22):
    for i in range(4):
        d.box(x, -3, 23 + i, x, -3 + i, 23 + i, "trim")
        d.set(x, -2 + i, 23 + i, "polished_calcite_wall") if d.get(x, -2 + i, 23 + i) in (None, "air") else None


def sarcophagus(x, z, length=3, lid="closed", y=-3, body="trim", top="trim"):
    """A stone coffin along z, its head to the north."""
    for i in range(length):
        d.box(x, y, z + i, x + 1, y, z + i, body)
        if lid == "closed" or lid == "ajar" and i:
            d.set(x, y + 1, z + i, slab(top))
            d.set(x + 1, y + 1, z + i, slab(top))
    if lid == "closed":
        d.set(x, y + 1, z, "skeleton_skull[rotation=8]")
        d.set(x + 1, y + 1, z, slab(top))
    if lid == "ajar":
        d.set(x, y, z, "soul_sand")
        d.set(x + 1, y, z, "soul_sand")


LIDS = iter(["closed", "closed", "ajar", "closed", "closed", "open", "closed", "closed"])
for x in (12, 26):
    for z in (12, 17, 22):
        lid = next(LIDS)
        sarcophagus(x, z, 3, lid if lid != "open" else "ajar")
for x in (15, 23):
    sarcophagus(x, 9, 3, next(LIDS))
d.box(16, -4, 13, 23, -4, 20, "gilded_blackstone")
d.box(17, -3, 14, 22, -3, 19, "trim")                               # The first of them, on a step
for x in range(16, 24):
    d.set(x, -3, 20, stairs("trim", "north"))
    d.set(x, -3, 13, stairs("trim", "south"))
for z in range(14, 20):
    d.set(16, -3, z, stairs("trim", "east"))
    d.set(23, -3, z, stairs("trim", "west"))
d.box(19, -2, 15, 20, -2, 18, "crying_obsidian")
d.box(19, -1, 15, 20, -1, 17, slab("polished_blackstone"))
d.loot(20, -2, 18, "treasure", "south")
d.set(19, -2, 18, "gold_block")
for x in (17, 22):
    for z in (14, 19):
        d.set(x, -2, z, "polished_blackstone_wall")
        d.set(x, -1, z, "gilded_blackstone")
        d.set(x, 0, z, "candle[candles=4,lit=true]")
for x, z in ((8, 14), (31, 14), (8, 20), (31, 20), (14, 6), (25, 6), (13, 28), (26, 28)):
    d.set(x, -1, z, SOUL)
d.loot(19, -3, 5, "treasure", "south")
d.set(20, -3, 5, "decorated_pot[facing=south]")
d.set(29, -3, 26, "wood")                                           # The caretaker's broom and bucket
d.set(29, -2, 26, "candle[candles=1,lit=false]")
d.set(28, -3, 27, "cauldron")

# ---- The chandelier: three rings of bones, a skull to every candle
d.box(19, 21, 17, 20, 35, 18, lambda x, y, z: CHAIN if (x, z) == (20, 18) else None)
for r, y in ((5.3, 13), (3.4, 16), (1.8, 19)):
    for x, z in ring(r - 0.95, r):
        f = part(x, z)
        d.set(x, y, z, BONE_X if outward(x, z) in ("north", "south") else BONE_Z)
        if (x + z) % 2 == 0:
            d.set(x, y + 1, z, "candle[candles=3,lit=true]" if (x * 3 + z) % 4 else f"skeleton_skull[rotation={round(f * 16) % 16}]")
        elif r > 3 and (x - z) % 3 == 0:
            d.set(x, y - 1, z, "trim_wall")
            d.set(x, y - 2, z, SOUL) if r > 5 else None
for a, axis in ((1, BONE_X), (-1, BONE_X)):
    for i in range(1, 6):
        d.set(round(CX + a * (i - 0.5)), 13, 17 if a > 0 else 18, BONE_X)
        d.set(19 if a > 0 else 20, 13, round(CZ + a * (i - 0.5)), BONE_Z)
for y, r in ((14, 4.4), (15, 3.9), (17, 2.6), (18, 2.2)):
    for f in (0.125, 0.375, 0.625, 0.875):
        x, z = cell(f, r)
        d.set(x, y, z, BONE)
d.box(19, 12, 17, 20, 21, 18, lambda x, y, z: BONE if y < 21 else "trim")
d.box(19, 11, 17, 20, 11, 18, "shroomlight")
d.box(19, 10, 17, 20, 10, 18, "trim_wall")

# ------------------------------------------------------------------------------------------------ The portal

d.box(16, 0, 27, 23, 0, 38, "paving_2")
d.box(18, 0, 28, 21, 0, 39, "red_nether_bricks")
d.box(16, 1, 28, 23, 7, 33, lambda x, y, z: "foundation" if z < 33 and (x in (16, 23) or y == 7) and radius(x, z) > 13 else None)
for z in range(29, 34):
    for x in range(17, 23):
        for y in range(1, 7):
            if y <= 4 or abs(x - CX) < 3 - (y - 4):
                d.clear(x, y, z, x, y, z)
            else:
                d.set(x, y, z, "foundation" if z < 33 else "trim") if radius(x, z) > 13 else None
for x, z in ring(12.9, 15.1):                                       # Clear the threshold of the drum itself
    if z > 25 and abs(x - CX) < 3:
        d.clear(x, 1, z, x, 4, z)
        d.set(x, 0, z, "red_nether_bricks" if abs(x - CX) < 2 else "paving_2")
d.box(15, 0, 34, 24, 0, 37, "trim")
d.box(18, 0, 34, 21, 0, 37, "red_nether_bricks")
d.box(14, 7, 34, 25, 8, 36, "trim")
d.box(15, 7, 34, 24, 7, 35, "accent")
for x in range(13, 27):
    d.set(x, 9, 37, stairs("trim", "north"))
    d.set(x, 9, 36, "trim")
d.box(14, 9, 33, 25, 9, 36, "trim")
for a in (15, 23):                                                  # Two thigh bones carry the lintel
    d.box(a, 1, 35, a + 1, 6, 36, BONE)
    d.box(a - 1, 1, 34, a + 2, 1, 37, "trim")
    for x in (a - 1, a + 2):
        d.box(x, 6, 35, x, 7, 36, BONE)
        d.box(x, 2, 35, x, 2, 36, BONE)
    d.box(a, 6, 37, a + 1, 7, 37, BONE_Z)
    d.box(a, 2, 37, a + 1, 2, 37, BONE_Z)
    d.box(a, 7, 35, a + 1, 7, 36, BONE)
for x in range(17, 23):                                             # Teeth under the lintel
    d.set(x, 6, 36, "trim_wall")
d.set(18, 5, 36, "trim_wall")
d.set(21, 5, 36, "trim_wall")
d.set(19, 6, 34, SOUL)
# On top of it a skull over crossed bones, five metres high
for i in range(-6, 7):
    for s in (-1, 1):
        x, y = CX + i * s * 1.35, 15.5 + i * 0.85
        d.set(math.floor(x + 0.5), round(y), 35, BONE)
        d.set(math.floor(x + 0.5), round(y) + 1, 35, BONE)
for x0 in (11, 28):
    for y0 in (11, 20):
        d.box(x0 - (x0 < 20), y0 - 1, 35, x0 + (x0 > 20), y0 + 1, 35, BONE)
        d.set(x0 + (1 if x0 < 20 else -1), y0 + (1 if y0 > 15 else -1), 35, BONE)
FACE = ["...######...",
        ".##########.",
        "############",
        "############",
        "############",
        "##oo####oo##",
        "#oooo##oooo#",
        "#oooo##oooo#",
        "##oo####oo##",
        "#####oo#####",
        ".###oooo###.",
        "..########..",
        "..#t#tt#t#..",
        "..#t#tt#t#..",
        "...######..."]
for row, line in enumerate(FACE):
    y = 24 - row
    for i, c in enumerate(line):
        x = 14 + i
        if c == ".":
            continue
        deep = 36 if 1 < row < 11 and 1 < i < 10 else 35            # The middle of the face stands forward
        for z in range(34, 38):
            d.set(x, y, z, None)
        d.set(x, y, 33, "trim")
        d.set(x, y, 34, "black_concrete" if c == "o" else "trim")
        if c == "#":
            for z in range(35, deep + 1):
                d.set(x, y, z, BONE_Z if (row, z) != (0, 35) else BONE_X)
        elif c == "t":
            d.set(x, y, 35, "trim")
        else:
            d.clear(x, y, 35, x, y, 36)
for i in range(3):                                                  # Brows and cheekbones cast the shadows
    for x in (15 + i, 24 - i):
        d.set(x, 20, 37, BONE_X)
        if i:
            d.set(x, 15, 37, BONE_X)
d.box(18, 21, 37, 21, 21, 37, BONE_X)
for x in (16, 17, 22, 23):
    d.set(x, 16, 35, "soul_soil")
    d.set(x, 17, 35, "soul_fire")
for z in (33, 34):                                                  # The skull leans back against the drum
    d.box(16, 10, z, 23, 12, z, "trim")
for y in range(12, 24):
    for x in range(16, 24):
        for z in range(31, 34):
            if radius(x, z) > 15 and d.get(x, y, z) is None:
                d.set(x, y, z, "accent")

# ------------------------------------------------------------------------------------------------ The four corners

def tunnel(f, r1, r2, y1, y2, wide=1.2, floor=None):
    """A passage through the wall of the drum, along a radius."""
    ox, oz = -math.sin(2 * math.pi * f), math.cos(2 * math.pi * f)
    for x, z in ring(r1, r2):
        a, b = x - CX, z - CZ
        if a * ox + b * oz > 0 and abs(a * oz - b * ox) <= wide:
            d.clear(x, y1, z, x, y2, z)
            d.set(x, y2 + 1, z, "trim")
            if floor:
                d.set(x, y1 - 1, z, floor)


def lay(x1, z1, x2, z2, y, block, only=room):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if only(x, z):
                d.set(x, y, z, block)


# Ceilings, and floors half way up in the two northern corners
for x in range(X1 + 1, X2):
    for z in range(Z1 + 1, Z2):
        if room(x, z):
            d.set(x, TERRACE, z, "flat_roof")
            if z < CZ:
                d.set(x, 5, z, "floor")

# South-west: the porter, his keys, and a wardrobe for the coats that were never fetched
for x0, s in ((14, -1), (25, 1)):                                   # Doors from the porch
    d.clear(min(16, 23) if s < 0 else 23, 1, 31, 16 if s < 0 else 23, 3, 32)
    d.box(14 if s < 0 else 23, 0, 31, 16 if s < 0 else 25, 0, 32, "floor")
    d.clear(14 if s < 0 else 23, 1, 31, 16 if s < 0 else 25, 3, 32)
lay(3, 21, 15, 32, 0, checker("polished_blackstone", "red_nether_bricks"))
for x in (3, 4, 5, 6, 7, 8):
    d.set(x, 5, 32, "wood_beam[axis=x]")
    if x % 2 == 0:
        for y in (2, 3, 4):
            d.set(x, y, 32, "iron_chain[axis=y]")
        d.set(x, 2, 32, ("gray_wool", "black_wool", "red_wool")[x // 2 % 3])
        d.set(x, 3, 32, ("gray_wool", "black_wool", "red_wool")[x // 2 % 3])
d.box(7, 1, 29, 7, 1, 30, "wood")
d.set(7, 2, 30, "bell[attachment=floor,facing=east]")
d.set(7, 2, 29, "candle[candles=2,lit=false]")
d.set(6, 1, 30, stairs("wood", "west"))
d.box(3, 1, 22, 3, 3, 23, "wood")
d.box(3, 2, 22, 3, 3, 23, "chiseled_bookshelf[facing=east,slot_1_occupied=true]")
d.loot(3, 1, 25, "office", "east")
d.box(3, 1, 27, 3, 1, 28, "smooth_quartz")                          # A bench for the bereaved
d.set(3, 1, 29, "potted_wither_rose")
# A tall case with somebody's prize giant in it
for y in range(1, 9):
    d.set(5, y, 27, BONE if y in (1, 2, 3, 4, 5, 6) else None)
d.box(4, 5, 27, 6, 5, 27, BONE_X)
d.set(4, 4, 27, BONE)
d.set(6, 4, 27, BONE)
d.set(5, 7, 27, BONE)
d.set(5, 8, 27, "wither_skeleton_skull[rotation=0]")
d.set(5, 1, 27, "gilded_blackstone")

# South-east: souvenirs. Everybody's grandmother has one of these little skulls
lay(24, 21, 36, 32, 0, checker("smooth_quartz", "cyan_terracotta"))
for z in (23, 25, 27, 29):
    d.box(36, 1, z, 36, 3, z + 1, "wood")
    for y in (1, 2, 3):
        if (y + z) % 3:
            d.set(36, y, z, "wood_shelf[facing=west]")
        else:
            d.set(36, y, z, "chiseled_bookshelf[facing=west]")
    d.set(36, 4, z, "skeleton_skull[rotation=4]")
    d.set(36, 4, z + 1, "flower_pot" if z % 4 == 1 else "decorated_pot[facing=west]")
d.box(30, 1, 30, 30, 1, 31, "wood")
d.set(30, 2, 30, "light_weighted_pressure_plate")
d.set(30, 2, 31, "skeleton_skull[rotation=12]")
d.set(31, 1, 31, stairs("wood", "east"))
for x, z, top in ((33, 27, "piglin_head[rotation=2]"), (34, 30, "creeper_head[rotation=6]"), (32, 29, "candle[candles=3,lit=true]")):
    d.set(x, 1, z, "gilded_blackstone")
    d.set(x, 2, z, top)
d.loot(35, 1, 32, "shop", "north")
d.set(34, 1, 32, "decorated_pot[facing=north]")
for x, z in ((5, 29), (32, 29), (4, 24), (35, 24)):
    d.box(x, 9, z, x, 9, z, CHAIN)
    d.set(x, 8, z, LAMP if x > 20 else "shroomlight")

# North-east: the sorting room. Legs left, arms right, heads on the shelf
tunnel(0.625, 12.9, 16.6, 1, 3, 1.3, "paving_2")
lay(24, 3, 36, 14, 0, "polished_blackstone_bricks")
for z, block in ((5, BONE_X), (8, BONE_Z), (11, "bone_block[axis=y]")):
    d.box(35, 1, z, 36, 1, z + 1, block)
    d.box(36, 2, z, 36, 2, z + 1, block)
    d.box(34, 1, z, 34, 1, z + 1, slab("wood", top=True))
for x in (24, 25, 26):
    d.set(x, 1, 3, "wood")
    d.set(x, 2, 3, "skeleton_skull[rotation=0]")
d.box(32, 1, 8, 32, 1, 10, "smooth_quartz")                         # The table, with a job half done
d.set(32, 2, 8, "skeleton_skull[rotation=3]")
d.set(32, 2, 9, slab("quartz"))
d.set(32, 2, 10, "candle[candles=2,lit=true]")
d.set(32, 4, 8, LAMP)
d.loot(33, 1, 13, "tools", "north")
d.flight(33, 1, 3, "west", 5, 1)
# Over it: the archive. Everybody has a drawer
for z in range(5, 13, 2):
    d.box(35, 6, z, 36, 8, z, "barrel[facing=north]")
for x in range(34, 36):
    d.set(x, 6, 3, "chiseled_bookshelf[facing=south,slot_2_occupied=true]")
    d.set(x, 7, 3, "chiseled_bookshelf[facing=south]")
d.box(31, 6, 7, 31, 6, 9, "wood")
d.set(32, 6, 8, stairs("wood", "east"))
d.set(31, 7, 7, "candle[candles=3,lit=true]")
d.set(31, 7, 9, "chiseled_bookshelf[facing=east]")
for x in range(29, 33):
    d.set(x, 6, 4, "wood_fence")
d.loot(36, 6, 14 - 1, "books", "west")
d.set(33, 9, 7, LAMP)

# North-west: the caretaker. Kitchen below, parlour above, and nobody has ever kept a warmer room
d.clear(X1 - 1, 1, 8, X1 - 1, 4, 10)
d.box(X1, 1, 8, X1, 4, 10, "trim")
d.door(X1, 1, 9, "east")
d.set(X1, 3, 9, "orange_stained_glass")
for z, facing in ((8, "south"), (10, "north")):
    d.set(X1 - 1, 4, z, stairs("trim", facing, top=True))
d.set(X1 - 1, 4, 9, "lantern[hanging=true]")
d.set(X1 - 1, 1, 8, "potted_warped_fungus")
lay(3, 3, 15, 14, 0, checker("warped_planks", "crimson_planks"))
lay(3, 3, 15, 14, 5, "crimson_planks")
d.box(3, 1, 13, 3, 1, 14, "wood")
d.set(3, 1, 12, "smoker[facing=east]")
d.set(3, 2, 14, "flower_pot")
d.set(3, 2, 13, "decorated_pot[facing=east]")
d.box(3, 3, 12, 3, 4, 14, "wood")
d.set(6, 1, 11, "wood_fence")
d.set(6, 2, 11, "red_carpet")
d.set(6, 1, 12, stairs("wood", "south"))
d.set(6, 1, 10, stairs("wood", "north"))
d.set(8, 1, 8, "cauldron")
d.set(3, 1, 5, "composter")
d.set(3, 1, 4, "brown_mushroom")
d.loot(3, 1, 7, "kitchen", "east")
d.set(5, 4, 9, "lantern[hanging=true]")
d.flight(6, 1, 3, "east", 5, 1)
for x in range(6, 10):
    d.set(x, 6, 4, "wood_fence")
# The parlour: hearth, armchair, slippers' worth of carpet, books, a tidy coffin with a quilt
d.box(3, 6, 9, 3, 9, 11, "red_nether_bricks")
d.set(3, 6, 10, "campfire[lit=true,facing=east]")
d.clear(3, 7, 10, 3, 7, 10)
d.set(3, 8, 10, "gilded_blackstone")
d.set(4, 8, 10, "wood_slab[type=top]")
d.set(4, 9, 10, "candle[candles=2,lit=true]")
d.set(6, 6, 10, stairs("wood", "east"))
d.set(5, 6, 8, "wood_fence")
d.set(5, 7, 8, "candle[candles=1,lit=true]")
d.box(3, 6, 6, 3, 8, 7, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]")
d.box(8, 6, 7, 9, 6, 7, "wood")
d.set(9, 6, 6, "wood")
d.set(8, 6, 6, "smooth_quartz")
d.set(11, 6, 4, "loom[facing=south]")
d.set(12, 6, 3, "potted_crimson_fungus")
d.set(13, 6, 3, "jukebox")
d.loot(3, 6, 5, "home", "east")
d.box(3, 6, 4, 3, TERRACE, 4, "ladder[facing=east]")                 # A hatch to his garden on the roof
d.set(6, 9, 7, "lantern[hanging=true]")
d.set(11, 9, 4, "lantern[hanging=true]")
d.box(3, 6, 13, 4, 6, 14, "wood")                                   # Bed, on top of two drawers
d.box(3, 7, 13, 4, 7, 14, slab("red_nether_brick"))
d.set(3, 7, 14, slab("smooth_quartz"))

# ------------------------------------------------------------------------------------------------ The terrace

f_door = next(f / 400 for f in range(20, 300) if climb(f / 400) >= TERRACE - RISE)
tunnel(f_door + 0.012, 12.9, 15.4, TERRACE + 1, TERRACE + 3, 1.3, "trim")

tunnel(0.2, 12.9, 15.3, SPRING + 1, SPRING + 3, 1.3, "trim")        # Out to the balcony under the dome


def paper(x1, z1, x2, z2, y1, y2, block, dado=None):
    """Lines the round wall of a corner room, where rough stone would show."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, y1, z) == "foundation" and any(room(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                for y in range(y1, y2 + 1):
                    if d.get(x, y, z) == "foundation":
                        d.set(x, y, z, dado if dado and y == y1 else block)


for corner in ((3, 3, 15, 14), (24, 3, 36, 14), (3, 21, 15, 32), (24, 21, 36, 32)):
    x1, z1, x2, z2 = corner
    if z1 > 10:
        paper(x1, z1, x2, z2, 1, 9, "polished_blackstone" if x1 == 3 else "smooth_quartz", "gilded_blackstone" if x1 == 3 else "cyan_terracotta")
    elif x1 == 3:
        paper(x1, z1, x2, z2, 1, 4, "white_terracotta", "warped_planks")
        paper(x1, z1, x2, z2, 6, 9, "yellow_terracotta", "crimson_planks")
    else:
        paper(x1, z1, x2, z2, 1, 4, "smooth_quartz", "polished_blackstone")
        paper(x1, z1, x2, z2, 6, 9, "light_gray_terracotta", "crimson_planks")

for x, z in ring(14, 15.2):                                         # A dark ground for the skull over the door
    if z > 27 and abs(x - CX) < 9:
        for y in range(TERRACE + 1, 23):
            if d.get(x, y, z) in ("wall", "trim", "foundation"):
                d.set(x, y, z, "foundation")

# The parlour gets its rug, its quilt and its lamps
for x in range(4, 9):
    for z in range(8, 13):
        if room(x, z) and d.get(x, 6, z) is None and x > 4:
            d.set(x, 6, z, ("red" if (x + z) % 2 else "orange") + "_carpet")
d.set(3, 7, 14, slab("smooth_quartz"))
d.set(5, 6, 14, "wood")
d.set(5, 7, 14, "candle[candles=2,lit=true]")
d.set(8, 7, 7, "flower_pot")
d.set(9, 7, 7, "cake")
d.set(8, 9, 5, "lantern[hanging=true]")
d.set(13, 9, 3, "lantern[hanging=true]")
d.set(9, 4, 6, "lantern[hanging=true]")

# ---- Terrace: his mushrooms, his washing, his chair; elsewhere the older graves
d.box(4, TERRACE + 1, 6, 5, TERRACE + 1, 8, "trim")
for z, plant in ((6, "crimson_fungus"), (7, "warped_fungus"), (8, "crimson_roots")):
    d.set(4, TERRACE + 1, z, "crimson_nylium")
    d.set(5, TERRACE + 1, z, "warped_nylium")
    d.set(4, TERRACE + 2, z, plant)
    d.set(5, TERRACE + 2, z, "warped_roots" if z != 7 else "crimson_fungus")
for x in (6, 11):
    d.box(x, TERRACE + 1, 4, x, TERRACE + 3, 4, "wood_fence")
d.box(7, TERRACE + 3, 4, 10, TERRACE + 3, 4, "iron_chain[axis=x]")
for x, c in ((7, "white"), (8, "red"), (10, "black")):
    d.set(x, TERRACE + 2, 4, c + "_wool")
d.set(8, TERRACE + 1, 6, stairs("wood", "south"))
d.set(7, TERRACE + 1, 6, "wood_fence")
d.set(7, TERRACE + 2, 6, "wood_pressure_plate")


def grave(x, y, z, facing, kind=0):
    """A small headstone and its slab."""
    dx, dz = SIDES[facing]
    d.set(x, y, z, "trim")
    d.set(x, y + 1, z, "trim" if kind % 2 else "trim_wall")
    if kind % 3 == 0:
        d.set(x, y + 2, z, "skeleton_skull[rotation=%d]" % (ORDER.index(facing) * 4 + 8 & 15))
    d.set(x + dx, y, z + dz, slab("trim"))
    if kind % 3 == 1:
        d.set(x + dx * 2, y, z + dz * 2, "candle[candles=2,lit=true]")


for i, (x, z, side) in enumerate(((33, 5, "south"), (35, 5, "south"), (31, 4, "south"), (35, 9, "west"), (4, 28, "south"), (6, 30, "north"), (4, 24, "south"), (35, 28, "south"), (33, 30, "north"), (35, 24, "south"))):
    grave(x, TERRACE + 1, z, side, i)
x, z = next((x, z) for x, z in ring(11, 12) if 0.455 < part(x, z) < 0.475)
d.loot(x, SPRING + 1, z, "treasure", "south")                       # For whoever walks all the way round to the end

# ---- Forecourt: lamps on finger bones, a hearse that is still loaded, and plots to let
for x in (12, 27):
    d.set(x, 1, 38, "trim")
    d.box(x, 2, 38, x, 4, 38, "trim_wall")
    d.set(x, 5, 38, "trim")
    for a in (-1, 1):
        d.set(x + a, 5, 38, stairs("trim", "east" if a < 0 else "west", top=True))
        d.set(x + a, 4, 38, SOUL)
    d.set(x, 6, 38, "skeleton_skull[rotation=0]")
d.box(4, 2, 36, 8, 2, 37, "wood")                                   # The hearse
for x in (4, 8):
    for z in (35, 38):
        d.set(x, 1, z, "wood_trapdoor[facing=%s,half=bottom,open=true]" % ("north" if z == 35 else "south"))
        d.set(x, 1, z + (1 if z == 35 else -1), "polished_blackstone_wall")
for x in range(5, 8):
    d.set(x, 3, 36, "polished_blackstone")
    d.set(x, 3, 37, "polished_blackstone")
    d.set(x, 4, 36, slab("trim"))
    d.set(x, 4, 37, slab("trim"))
for x in (4, 8):
    for z in (36, 37):
        d.box(x, 3, z, x, 5, z, "trim_wall")
d.box(4, 6, 36, 8, 6, 37, slab("roof"))
d.box(9, 2, 36, 10, 2, 36, "wood_fence")
d.box(31, 0, 35, 37, 0, 38, "grass")                                # To let
for x in range(30, 39):
    d.set(x, 0, 34, "trim")
for i, x in enumerate((32, 34, 36)):
    d.set(x, 1, 35, "trim")
    d.set(x, 2, 35, "trim_wall")
    if i < 2:
        d.box(x, 1, 36, x, 1, 37, slab("trim"))
    else:                                                           # This one is ready
        d.box(x, 0, 36, x, 0, 37, "air")
        d.box(x, -1, 36, x, -1, 37, "soul_sand")
        d.set(x + 1, 1, 37, "soul_soil")
        d.set(x + 1, 1, 36, "soul_soil")
for x in range(30, 39, 2):
    d.set(x, 1, 38, "trim_wall")
d.box(30, 1, 35, 30, 1, 35, "trim_wall")

hot = [p for p, block in d.blocks.items() if split(block)[0] in ("fire", "soul_fire", "lava")]
for p, block in d.blocks.items():
    if any(word in block for word in ("loot:", "_wool", "_carpet", "barrel", "bookshelf", "loom", "composter")):
        assert all(max(abs(p[i] - q[i]) for i in range(3)) >= 4 for q in hot), f"{block} at {p} would burn"

d.save()
