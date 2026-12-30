"""House of the last chance: a casino run by demons. One walks in over the tongue.

  Front   a grinning head: the foyer in its mouth, the high rollers behind its eyes, the owner under its skull
  Middle  the gaming hall under a roof that is itself a roulette wheel; a stage with the Wheel of Misfortune
  West    the slot machines, the cashier's cage, the vault; above them the counting room and a poker gallery
  East    the bar and the scullery; above them the buffet, the contracts, and the office where debts are settled
  South   a stack of chips with a stair in it, and two dice: the pawn shop for souls
  North   a hand that holds five cards, as tall as the house
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("gambling_den", "House of the last chance", world="nether")

N = d.size
CX, CZ, R = 27.5, 21.5, 16.2                                       # The hall
F, M, T, TOP = 2, 8, 14, 21                                        # Ground floor, upper floor, roof and high rollers, the owner
HX, HY, HZ = 27.5, 15, 38                                          # The head
GOLD, BONE, WHITE, RED, BLACK = "gold_block", "bone_block", "smooth_quartz", "red_concrete", "black_concrete"
LAMP, GLOW, BARS, CHAIN = "redstone_lamp", "shroomlight", "iron_bars", "iron_chain[axis=y]"
FELT = "green_carpet"


# ------------------------------------------------------------------------------------------------ Tools

def at(x, z, cx=CX, cz=CZ):
    """Distance from the middle of the hall, and the angle clockwise from south as seen from above: west is 90."""
    return math.hypot(x - cx, z - cz), math.degrees(math.atan2(cx - x, z - cz)) % 360


def spot(r, a, cx=CX, cz=CZ):
    return math.floor(cx - r * math.sin(math.radians(a)) + 0.5), math.floor(cz + r * math.cos(math.radians(a)) + 0.5)


def apart(a, b):
    return (a - b + 180) % 360 - 180


def between(a, one, two):
    return (a - one) % 360 <= (two - one) % 360


def outwards(x, z, cx=CX, cz=CZ):
    dx, dz = x - cx, z - cz
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


def disc(r1, r2, y1, y2, block, cx=CX, cz=CZ):
    for x in range(max(0, int(cx - r2 - 1)), min(N, int(cx + r2 + 2))):
        for z in range(max(0, int(cz - r2 - 1)), min(N, int(cz + r2 + 2))):
            r, a = at(x, z, cx, cz)
            if r1 < r <= r2:
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block(x, y, z, r, a) if callable(block) else block)


def curve(points, t):
    while len(points) > 1:
        points = [tuple(p + (q - p) * t for p, q in zip(a, b)) for a, b in zip(points, points[1:])]
    return points[0]


def limb(points, thick, thin, block):
    """A horn or a finger along a curve, tapering. `block` gets how far along it is."""
    done = {}
    for i in range(161):
        t = i / 160
        cx, cy, cz = curve(points, t)
        r = thick + (thin - thick) * t
        for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
            for y in range(math.floor(cy - r), math.ceil(cy + r) + 1):
                for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= max(r * r, 0.3):
                        done.setdefault((x, y, z), t)
    for (x, y, z), t in done.items():
        if 0 <= x < N and 0 <= z < N and y >= 0:
            d.set(x, y, z, block(t) if callable(block) else block)


def free(x, y, z, block):
    """Only where there is nothing yet."""
    if d.get(x, y, z) is None:
        d.set(x, y, z, block)


def seat(x, y, z, facing, material="wood"):
    free(x, y, z, stairs(material, opposite(facing)))


def candle(x, y, z, n=2, colour="red"):
    free(x, y, z, f"{colour}_candle[candles={n},lit=true]")


CHIPS = ["light_weighted_pressure_plate", "stone_button[face=floor,facing=north]", "crimson_button[face=floor,facing=east]", "polished_blackstone_button[face=floor,facing=north]",
         "warped_button[face=floor,facing=east]"]


def table(cells, y, seed=0, top="wood", felt=FELT):
    """A gaming table: felt in the middle, chips and cards here and there."""
    for i, (x, z) in enumerate(cells):
        d.set(x, y, z, slab(top, top=True) if i % 3 else top)
        n = (x * 5 + z * 3 + seed) % 5
        d.set(x, y + 1, z, felt if n < 3 else CHIPS[(x + z + seed) % len(CHIPS)])


def round_stair(cx, cz, a1, a2, y1, y2, r1, r2, material="trim", turn=1):
    """Half steps that wind up from angle a1 on floor y1 to a2 on floor y2; turn -1 goes the other way round."""
    steps = (y2 - y1) * 2
    for x in range(math.floor(cx - r2), math.ceil(cx + r2) + 1):
        for z in range(math.floor(cz - r2), math.ceil(cz + r2) + 1):
            r, a = at(x, z, cx, cz)
            part = (a - a1) * turn % 360 / ((a2 - a1) * turn % 360)
            if not r1 < r <= r2 or part >= 1:
                continue
            n = int(part * steps) + 1
            y = y1 + (n + 1) // 2
            for up in range(1, 5):
                if y + up <= y2:
                    d.blocks.pop((x, y + up, z), None)
            d.set(x, y, z, slab(material, top=n % 2 == 0))
            if n % 2 and y - 1 > y1:
                d.set(x, y - 1, z, slab(material, top=True))


def rails(x1, z1, x2, z2, floor, block, skip=lambda x, z: False):
    """A rail on every edge of this floor that falls away."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, floor, z) is None or d.get(x, floor + 1, z) is not None or "slab" in d.get(x, floor, z) or "stairs" in d.get(x, floor, z) or skip(x, z):
                continue
            if any(d.get(x + dx, floor, z + dz) is None and d.get(x + dx, floor + 1, z + dz) is None for dx, dz in SIDES.values()):
                d.set(x, floor + 1, z, block)


# ------------------------------------------------------------------------------------------------ Ground and shell

d.box(0, 0, 0, N - 1, 0, N - 1, lambda x, y, z: "paving" if (x + z) % 2 or z < 47 else "paving_2")
d.box(0, 0, 0, 3, 0, 40, "cobbles"), d.box(52, 0, 0, 55, 0, 40, "cobbles"), d.box(0, 0, 0, 55, 0, 2, "cobbles")
d.box(4, 0, 3, 51, F, 40, "foundation")
d.box(5, F, 4, 50, F, 39, "paving")
d.walls(4, F + 1, 3, 51, T, 40, "wall")
d.walls(4, F + 1, 3, 51, F + 1, 40, "foundation")
d.box(5, M, 4, 50, M, 39, "floor")
d.box(5, T, 4, 50, T, 39, "flat_roof")
for x1, x2 in ((5, 22), (33, 50)):                                 # Walls across the wings
    west = x1 == 5
    d.box(x1, F + 1, 13, x2, M - 1, 13, "nether_bricks" if west else "polished_blackstone_bricks")
    d.box(x1, F + 1, 32, x2, M - 1, 32, "red_nether_bricks" if west else "polished_blackstone_bricks")
    d.box(x1, M + 1, 16, x2, T - 1, 16, "floor"), d.box(x1, M + 1, 29, x2, T - 1, 29, "floor")
for x in (13, 42):
    d.box(x, F + 1, 4, x, M - 1, 12, "polished_blackstone_bricks")
for x in (16, 39):
    d.box(x, M + 1, 4, x, T - 1, 12, "floor")

# The hall: a drum cut out of the block, a gallery round it
disc(-1, R - 1.2, F + 1, T + 12, lambda *_: None)
for x in range(N):
    for z in range(N):
        r, a = at(x, z)
        if r <= R - 1.2:
            d.clear(x, F + 1, z, x, T, z)
disc(R - 1.2, R, F + 1, T, lambda x, y, z, r, a: GOLD if a % 15 < 2.6 and y in (M - 1, T - 1) else "crimson_hyphae[axis=y]" if a % 15 < 4 else "foundation" if y in (F + 1, M, M + 1) else "accent")


def carpet(x, y, z, r, a):
    """Loud, so that nobody looks up."""
    if r < 5.6:
        return RED if r > 4.6 else "paving"
    if r > 14:
        return GOLD if (x + z) % 4 == 0 else BLACK
    n = int((a + r * 6) // 15) % 3
    return ("red_terracotta", BLACK, "red_nether_bricks")[n] if (x * 3 + z * 5) % 13 else "gilded_blackstone"


disc(-1, R - 1.2, F, F, carpet)
STAGE = lambda a: between(a, 141, 219)
disc(9.0, R - 1.2, M, M, lambda x, y, z, r, a: None if STAGE(a) else "floor" if r > 10.0 else "wood")
for a in (22, 46, 70, 95, 120, 141, 219, 240, 265, 290, 314, 338):
    x, z = spot(9.6, a)
    d.box(x, F + 1, z, x, M - 1, z, "polished_basalt[axis=y]"), d.set(x, F + 1, z, GOLD), d.set(x, M - 1, z, GOLD)
    d.set(x, M + 1, z, "polished_blackstone"), d.set(x, M + 2, z, "lantern[hanging=false]")


def opening(a, wide, y1, y2):
    """Takes the wall of the hall away between two layers."""
    for x in range(N):
        for z in range(N):
            r, b = at(x, z)
            if R - 1.3 < r <= R + 0.8 and abs(apart(b, a)) < 90 and abs((x - CX) * math.cos(math.radians(a)) + (z - CZ) * math.sin(math.radians(a))) <= wide:
                d.clear(x, y1, z, x, y2, z)


opening(0, 5, F + 1, F + 5)                                        # The throat
for a in (90, 270):
    opening(a, 7, F + 1, F + 4), opening(a, 5.6, M + 1, M + 4)
    for z in (17, 26):
        for y in (F + 1, M + 1):
            x = 11 if a == 90 else 44
            d.box(x, y, z, x, y + 3, z, "polished_basalt[axis=y]")

# ------------------------------------------------------------------------------------------------ The roof: a roulette wheel

for x in range(N):
    for z in range(N):
        r, a = at(x, z)
        if r > R + 1.1:
            continue
        y = T + round((R + 1 - r) * 0.5)
        n = int(a // 15)
        if r > R:
            out, y = GOLD, T + 1
        elif r > 11.2:                                             # The pockets
            out = "trim" if min(a % 15, 15 - a % 15) * math.pi / 180 * r < 0.5 else RED if n % 2 else "roof"
        elif r > 10.2:
            out = GOLD
        elif r > 3.4:                                              # The track, with its studs
            out = GOLD if r > 6 and r < 7.6 and abs(apart(a % 45, 22.5)) * math.pi / 180 * r < 0.8 else "wood"
        else:
            out = GOLD if (x - 27.5) ** 2 < 0.4 or (z - 21.5) ** 2 < 0.4 else "roof"
        d.set(x, y, z, out)
        if r <= R - 1.2:
            d.set(x, y - 1, z, LAMP if r > 5 and n % 2 == 0 and abs(a % 15 - 7.5) < 4 and int(r) % 4 == 0 else BLACK if n % 2 else "red_nether_bricks")
        elif r <= R:
            d.box(x, T, z, x, y - 1, z, "wall")
disc(-1, 2.3, 22, 24, "accent"), disc(2.3, 3.3, 22, 22, GOLD), disc(-1, 1.6, 25, 27, "trim"), disc(-1, 2.3, 28, 28, GOLD)
d.box(27, 29, 21, 28, 30, 22, GOLD), d.box(27, 31, 21, 28, 31, 22, "accent"), d.set(27, 32, 21, "lightning_rod[facing=up]")
for dx, dz in SIDES.values():                                      # The cross that one spins it by
    for i in range(2, 7):
        for o in (0, 1):
            x, z = 27 + o * abs(dz) + (dx * i if dx <= 0 else 1 + dx * i), 21 + o * abs(dx) + (dz * i if dz <= 0 else 1 + dz * i)
            d.set(x, 26, z, GOLD if i in (5, 6) else "trim")
bx, bz = spot(13.4, 52)
d.box(bx - 1, T + 2, bz - 1, bx + 1, T + 4, bz + 1, lambda x, y, z: WHITE if (x != bx) + (y != T + 3) + (z != bz) < 3 else None)    # The ball. It lies on black

# ------------------------------------------------------------------------------------------------ Stairs in the hall

round_stair(CX, CZ, 24, 66, F, M, 13.0, 15.0), round_stair(CX, CZ, 336, 294, F, M, 13.0, 15.0, turn=-1)

# ------------------------------------------------------------------------------------------------ The head

def head(x, y, z, grow=0.0):
    """Below 1 inside, above 1 outside. A heavy jaw, a rounder skull."""
    deep, wide = 9.6 if z > HZ else 4.2, 14.2
    up = ((y - HY) / (13.6 + grow)) ** 2 if y > HY else ((HY - y) / (15.5 + grow)) ** 4
    return ((x - HX) / (wide + grow)) ** 2 + up + ((z - HZ) / (deep + grow)) ** 2


def face(x, y):
    """The layer of the face here, seen from the street."""
    return next((z for z in range(49, 36, -1) if head(x, y, z) <= 1), None)


for y in range(F + 1, T):                                          # The foyer, from the throat to the teeth
    for x in range(15, 41):
        for z in range(33, 41):
            if at(x, z)[0] > R:
                if 16 <= x <= 39:
                    d.blocks.pop((x, y, z), None)
                elif z < 40:
                    d.set(x, y, z, "red_nether_bricks" if d.get(x, y, z) != "wall" else None)
for x in range(12, 44):
    for y in range(1, 30):
        for z in range(33, 49):
            if head(x, y, z) > 1 or y < T and z < 40 or y < T and z == 40 and not 15 < x < 40:
                continue
            if head(x, y, z, -1.3) > 1 and (z > 40 or y >= T):
                d.set(x, y, z, "foundation" if y <= F else "accent" if y > 26 else "wall")
            elif y == F:
                d.set(x, y, z, "red_nether_bricks" if (x + z) % 2 else "paving")
            elif y == T:
                d.set(x, y, z, "floor")
            elif y == T - 1:
                d.set(x, y, z, "red_nether_bricks")
            elif y == TOP:
                d.set(x, y, z, "warped_planks")
            elif y > F:
                d.blocks.pop((x, y, z), None)
for x in range(16, 40):
    for z in range(36, 41):
        if at(x, z)[0] > R:
            d.set(x, T - 1, z, "red_nether_bricks"), d.set(x, T, z, "floor"), d.set(x, F, z, "red_nether_bricks" if (x + z) % 2 else "paving")

for x in range(13, 43):                                            # Where the jaw is narrower than the foyer
    for y in range(1, T):
        if d.get(x, y, 41) is None and head(x, y, 41, -1.3) > 1:
            d.set(x, y, 41, "accent")

GRIN = 11.2


def lips(x):
    e = abs(x - HX) / GRIN
    return 2.4 + 9.3 * e * e, 8.7 + 3.0 * e * e


def front(x, y, off, block):
    z = face(x, y)
    if z is not None:
        d.set(x, y, z + off, block)


for x in range(14, 42):                                            # The mouth
    low, high = lips(x)
    e = abs(x - HX)
    for y in range(F + 1, 15):
        z = face(x, y)
        inside = e < GRIN and low < y <= high
        if inside:
            d.clear(x, y, 40, x, y, 49)
            k = int(e - 0.5)                                       # Every tooth is two wide, or one, with a gap after it
            fang = 4 if k == 5 else 3 if k == 6 else 2
            if y > high - fang and k % 3 != 1:
                d.set(x, y, z, GOLD if x in (30, 31) else BONE)
            elif e > 4 and y <= low + (2 if k % 2 else 1) and k % 3 != 0:
                d.set(x, y, z, BONE)
        elif e < GRIN + 1.2 and low - 1.5 < y <= high + 1.4 and (y > F + 1 or e > 4):
            d.set(x, y, z + 1, GLOW if (x + y) % 3 == 0 else GOLD)
    if e < 4.5:
        d.clear(x, F + 1, 40, x, F + 4, 49)

for side in (-1, 1):                                               # Eyes, slanted, under heavy brows
    for x in range(12, 44):
        for y in range(14, 25):
            u, v = (x - HX) * side - 6.3, y - 17.9
            u, v = u * 0.94 + v * 0.34, v * 0.94 - u * 0.34
            z = face(x, y)
            if z is None or (x - HX) * side < 0.4:
                continue
            q = (u / 4.4) ** 2 + (v / 2.75) ** 2
            if q <= 1:
                d.blocks.pop((x, y, z), None)
                d.set(x, y, z - 1, "tinted_glass" if abs((x - HX) * side - 6) < 1.1 else GLOW if abs(u) < 3.3 else RED)
                d.blocks.pop((x, y, z - 2), None)
            elif 0 < v < 4.6 - abs(u) * 0.2 and abs(u) < 5.6:
                d.box(x, y, z, x, y, z + 1, "accent")
            elif v < 0 and q < 1.9:
                d.set(x, y, z + 1, "trim")
for y in range(12, 18):                                            # A nose like a hatchet, with embers in it
    half = 0.6 + (17 - y) * 0.42
    for x in range(24, 32):
        if abs(x - HX) <= half:
            z = face(x, y)
            d.box(x, y, z, x, y, z + (1 if y > 15 else 2 if y > 13 else 3), "accent" if abs(x - HX) < 1 else "wall")
for x in (26, 29):
    d.set(x, 12, face(x, 12) + 3, "magma_block")

# The forehead: seven, skull, seven. So near!
SEVEN = ("RRR", "WWR", "WRW", "WRW", "WRW")
LOST = ("WWWW", "KWWK", "WWWW", "WKKW", "WWWW")
d.box(21, 22, 40, 34, 28, 46, lambda x, y, z: GOLD if z == 46 and (x in (21, 25, 30, 34) or y in (22, 28)) else "accent" if z < 46 and head(x, y, z) > 1 or z == 45 else None)
for left, art in ((22, SEVEN), (26, LOST), (31, SEVEN)):
    for row, line in enumerate(art):
        for i, c in enumerate(line):
            d.set(left + i, 27 - row, 45, {"R": RED, "W": WHITE, "K": BLACK}[c])
for x in range(21, 35, 2):
    d.set(x, 29, 46, GLOW)
for x in range(21, 35):
    d.box(x, 29, 40, x, 29, 45, "accent")
# One arm, as such machines have
d.box(41, 15, 39, 45, 16, 40, "trim"), d.box(45, 17, 39, 45, 24, 40, "trim"), d.box(44, 14, 38, 46, 17, 41, GOLD)
for x in range(43, 49):
    for y in range(24, 29):
        for z in range(37, 43):
            if math.dist((x, y, z), (45, 26, 39.5)) < 2.1:
                d.set(x, y, z, RED)
for side in (-1, 1):                                               # Horns
    limb([(HX + side * 9.5, 24, 38), (HX + side * 20, 23, 38), (HX + side * 21, 36, 37), (HX + side * 12.5, 43, 41)], 2.6, 0.7,
         lambda t: BONE if t > 0.7 else GOLD if t > 0.65 or 0.2 < t < 0.25 else "trim" if int(t * 16) % 3 == 0 else "roof")

# The tongue, all the way to the pavement
for z in range(38, 55):
    half = 3.6 if z < 52 else 3.6 - (z - 51) * 0.9
    for x in range(15, 41):
        e = abs(x - CX)
        level = 4 if z < 47 else max(0, 4 - (z - 46))              # In half blocks
        if e <= half:
            colour = "red_concrete" if e > 1 else "pink_concrete"
            d.box(x, 0, z, x, level // 2, z, colour)
            if level % 2:
                d.set(x, level // 2 + 1, z, "red_concrete_slab[type=bottom]" if e > 1 else "pink_concrete_slab[type=bottom]")
        elif z > 45 and e < 9 and level:                           # and steps beside it, for the proud
            if face(x, F) is None or z > face(x, F):
                d.box(x, 0, z, x, level // 2, z, "foundation")
                if level % 2:
                    d.set(x, level // 2 + 1, z, slab("trim"))

# ------------------------------------------------------------------------------------------------ Five cards in a hand

def suit(kind, s, t):
    """Is this spot, across and up from the middle, part of the sign? About five blocks wide."""
    a = abs(s)
    if kind == "diamond":
        return a / 2.4 + abs(t) / 3.4 <= 1
    if kind == "heart":
        return math.hypot(a - 1.3, t - 1.0) <= 1.55 or t <= 1 and a <= 2.7 - (1 - t) * 0.72 and t > -3
    if kind == "spade":
        return math.hypot(a - 1.3, t + 0.7) <= 1.5 or -0.7 <= t and a <= 2.6 - (t + 0.7) * 0.75 or a < 0.6 and -3.2 < t < 0
    if kind == "club":
        return math.hypot(a - 1.6, t + 0.6) <= 1.4 or math.hypot(a, t - 1.5) <= 1.5 or a < 0.6 and -3.2 < t < 0
    return (a <= 2.6 and 0 <= t <= 3 or a <= 1.6 and -2.2 <= t < 0) and not (0.7 < a < 2 and 0.6 < t < 2.2) and not (t < -1 and int(a + 0.5) % 2)


PX, PY = 27.5, 13
for lean, kind in ((-54, "spade"), (54, "diamond"), (-27, "heart"), (27, "club"), (0, "skull")):
    c, q = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    for x in range(2, 54):
        for y in range(T, 42):
            s, t = (x - PX) * c - (y - PY) * q, (x - PX) * q + (y - PY) * c
            if abs(s) <= 4.7 and 8 <= t <= 24.4 and not (abs(s) > 4.1 and t > 23.8):
                edge = abs(s) > 3.9 or t > 23.6
                sign = suit(kind, s, t - 18) or abs(s + 3) < 0.6 and abs(t - 22.6) < 0.8
                d.set(x, y, 4, "accent" if edge else (RED if kind in ("heart", "diamond", "skull") else BLACK) if sign else WHITE)
                d.set(x, y, 3, "trim" if edge else "wood" if (round(s) + round(t)) % 3 else GOLD if abs(s) < 1 else "accent")
for x in range(16, 40):                                            # The hand
    for y in range(T + 1, 24):
        if math.hypot(x - PX, (y - PY)) <= 9.4:
            d.box(x, y, 3, x, y, 5 if math.hypot(x - PX, y - PY) < 7 else 4, "wall")
for i, a in enumerate((-60, -36, -12, 12, 36, 60)):
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
    limb([(PX + 6 * q, PY + 5 * c, 5), (PX + 9 * q, PY + 9 * c, 8), (PX + 13 * q, PY + 13.5 * c, 5.2)], 1.3, 0.6, lambda t: BONE if t > 0.72 else "accent")
    limb([(PX + 6 * q, PY + 5 * c, 3), (PX + 9 * q, PY + 9 * c, 1), (PX + 12 * q, PY + 12 * c, 2)], 1.1, 0.6, lambda t: BONE if t > 0.72 else "accent") if i in (1, 4) else None

# ------------------------------------------------------------------------------------------------ A stack of chips, with a stair in it

TX, TZ, TR = 8, 47.5, 5.6
STACK = [(0, 0), (0.3, -0.2), (-0.4, 0.2), (0.4, 0.3), (0, -0.4), (-0.5, 0), (0.3, 0.4), (0.4, -0.3), (-0.3, 0.2), (0.2, 0), (0, 0.3)]
CHIP = [("wall", WHITE), ("roof", GOLD), ("accent", RED), ("wall", GOLD), ("wood", WHITE)]


def stack(cx, cz, radius_, y, chips, hollow=None):
    for i in range(chips):
        ox, oz = STACK[(i + int(cx)) % len(STACK)]
        body, mark = CHIP[(i + int(cz)) % len(CHIP)]
        for x in range(N):
            for z in range(N):
                r, a = at(x, z, cx + ox * (radius_ > 3), cz + oz * (radius_ > 3))
                if r <= radius_ and (hollow is None or at(x, z, cx, cz)[0] > hollow):
                    for up in (0, 1):
                        d.set(x, y + i * 2 + up, z, mark if (a + i * 17) % 45 < 15 else body)


disc(-1, TR + 0.6, 0, 0, "paving_2", TX, TZ)
stack(TX, TZ, TR, 1, 10, 4.4)
disc(4.4, 5.35, 1, 20, lambda x, y, z, r, a: "wall" if d.get(x, y, z) is None else None, TX, TZ)

d.box(TX - 3, 1, 41, TX + 3, T, 43, lambda x, y, z: "foundation" if y <= F else "wall" if d.get(x, y, z) is None and at(x, z, TX, TZ)[0] > 4.4 else None)
disc(-1, 4.4, 0, 0, "paving", TX, TZ)
for f in (M, T, 20):
    disc(-1, 4.4, f, f, "floor" if f < 20 else "flat_roof", TX, TZ)
round_stair(TX, TZ, 300, 200, 0, M, 2.1, 4.4), round_stair(TX, TZ, 225, 95, M, T, 2.1, 4.4), round_stair(TX, TZ, 215, 70, T, 20, 2.1, 4.4)
for x in range(TX - 1, TX + 2):                                    # Ways from the tower to the upper floor and to the roof
    for f in (M, T):
        d.box(x, f, 40, x, f, 43, "floor"), d.clear(x, f + 1, 40, x, f + 3, 43)
d.box(TX - 3, T + 1, 41, TX + 3, T + 4, 42, lambda x, y, z: None if abs(x - TX) < 2 and y < T + 4 else "accent")
d.clear(12, 1, 47, 14, 3, 48), d.box(12, 0, 47, 14, 0, 48, "paving_2"), d.box(14, 4, 46, 14, 4, 49, slab("trim", top=True)), d.box(12, 4, 46, 13, 4, 49, lambda x, y, z: "wall" if d.get(x, y, z) is None or x == 13 else None)
for f in (M, T, 20):
    rails(3, 43, 13, 52, f, "nether_brick_fence", lambda x, z: at(x, z, TX, TZ)[0] > 2.9)
disc(4.4, 5.6, 21, 21, lambda x, y, z, r, a: "trim_wall" if d.get(x, 20, z) else None, TX, TZ)
d.set(TX, 1, 48, "polished_blackstone"), d.set(TX, 1, 47, "polished_blackstone"), candle(TX, 2, 48, 3), d.set(TX, 2, 47, "gold_block")
d.set(TX - 1, 1, 48, "decorated_pot")
d.set(10, 1, 45, "barrel[facing=up]"), d.set(10, 2, 45, "potted_crimson_fungus"), d.set(11, 1, 49, "wood"), d.set(11, 2, 49, "gold_block") if d.get(11, 2, 49) is None else None
d.loot(6, T + 1, 47, "shop", "east")
seat(9, 21, 49, "west"), seat(6, 21, 49, "east"), d.set(7, 21, 50, "wood_fence"), d.set(7, 22, 50, "wood_pressure_plate")

# ------------------------------------------------------------------------------------------------ Two dice

def die(x1, y1, z1, size, body, faces, big):
    """A die with rounded edges. `faces` gives the number on each side."""
    e = size - 1
    for x in range(size):
        for y in range(size):
            for z in range(size):
                on = sum(v in (0, e) for v in (x, y, z))
                if on == 1 or on >= 2 and y == 0:
                    d.set(x1 + x, y1 + y, z1 + z, body)
                elif on >= 2:
                    d.blocks.pop((x1 + x, y1 + y, z1 + z), None)
                    if on == 2:
                        d.set(x1 + min(max(x, 1), e - 1), y1 + min(max(y, 1), e - 1), z1 + min(max(z, 1), e - 1), body)
    lo, mid, hi = (2, 5, 8) if big else (1, 3, 5)
    spots = {1: [(mid, mid)], 2: [(lo, lo), (hi, hi)], 3: [(lo, lo), (mid, mid), (hi, hi)], 4: [(lo, lo), (lo, hi), (hi, lo), (hi, hi)],
             5: [(lo, lo), (lo, hi), (hi, lo), (hi, hi), (mid, mid)], 6: [(a, b) for a in (lo, hi) for b in (lo, mid, hi)]}
    for side, n in faces.items():
        for a, b in spots[n]:
            for i in range(2 if big else 1):
                for j in range(2 if big else 1):
                    u, v = a + i - (1 if big and a == hi else 0), b + j
                    at_ = {"south": (u, v, e), "north": (u, v, 0), "west": (0, v, u), "east": (e, v, u), "top": (u, e, b + j)}[side]
                    d.set(x1 + at_[0], y1 + at_[1], z1 + at_[2], GLOW)


d.box(43, 0, 43, 53, 0, 53, "floor")
die(43, 0, 43, 11, "trim", {"south": 6, "east": 5, "west": 3, "north": 4, "top": 1}, True)
d.box(44, 6, 44, 52, 6, 52, "floor")
die(46, 11, 44, 7, "accent", {"south": 5, "east": 3, "west": 6, "north": 2, "top": 4}, False)
d.box(47, 11, 45, 51, 11, 49, "floor")
d.clear(48, 1, 53, 48, 2, 53), d.door(48, 1, 53, "north", open=True), d.box(47, 3, 54, 49, 3, 54, slab("wood", top=True))
d.box(43, 0, 54, 53, 0, 55, "paving_2")
d.flight(51, 1, 44, "west", 6)
d.box(47, 7, 49, 47, 11, 49, "floor"), d.box(48, 7, 49, 48, 11, 49, "ladder[facing=east]")
d.box(44, 1, 48, 50, 1, 48, "polished_blackstone"), d.box(44, 2, 48, 46, 3, 48, BARS), d.set(48, 2, 48, "light_weighted_pressure_plate"), d.set(47, 2, 48, "grindstone[face=floor,facing=north]")
d.set(50, 2, 48, "soul_lantern[hanging=false]")
for y in (1, 2, 3, 4):                                             # Unredeemed goods
    d.box(44, y, 45, 44, y, 47, lambda x, y, z: "decorated_pot" if (y + z) % 4 == 0 else "soul_lantern[hanging=false]" if (y + z) % 2 else "chiseled_bookshelf[facing=east]")
for x, z, block in ((44, 50, "jukebox"), (44, 51, "anvil[facing=east]"), (44, 52, "lodestone"), (52, 50, "decorated_pot"), (52, 51, "barrel[facing=up]"), (52, 52, "bell[attachment=floor,facing=west]")):
    d.set(x, 1, z, block)
d.set(44, 2, 50, "wither_skeleton_skull[rotation=12]"), d.set(44, 2, 52, "piglin_head[rotation=12]")
d.loot(52, 1, 48, "shop", "west")
for x in (45, 47, 49, 51):                                         # Souls, by the shelf. Every ticket has run out
    for z in (47, 48, 50, 51) if x != 47 and x != 49 else (51,):
        d.set(x, 7, z, slab("wood", top=True)), d.set(x, 8, z, "soul_lantern[hanging=false]" if (x * z) % 5 else "decorated_pot")
        d.set(x, 9, z, slab("wood", top=True)), d.set(x, 10, z, "soul_lantern[hanging=false]" if (x + z) % 3 else "purple_candle[candles=2,lit=true]")
rails(44, 44, 52, 52, 6, "nether_brick_fence", lambda x, z: x < 46 or z > 46)
d.set(50, 12, 45, "wood"), d.set(51, 12, 45, "lectern[facing=west,has_book=true]"), seat(50, 12, 46, "north"), candle(50, 13, 45, 4, "black"), d.loot(47, 12, 45, "treasure", "south")
d.set(51, 12, 48, "decorated_pot")

# ------------------------------------------------------------------------------------------------ The sides of the house

SIGNS = {"club": (".###.", ".###.", "#####", "#####", "#.#.#", "..#..", ".###."), "spade": ("..#..", ".###.", "#####", "#####", "#.#.#", "..#..", ".###."),
         "diamond": ("..#..", ".###.", "#####", "#####", "#####", ".###.", "..#.."), "heart": (".#.#.", "#####", "#####", "#####", ".###.", ".###.", "..#.."),
         "skull": (".###.", "#####", "#.#.#", "#####", ".###.", ".###.", ".#.#.")}
for x, out in ((4, -1), (51, 1)):
    side = "west" if out < 0 else "east"
    for z in (3, 10, 17, 24, 31, 38):
        for w in (0, 1):
            d.box(x + out, 0, z + w, x + out, T, z + w, lambda px, y, pz: "foundation" if y < 3 else "accent")
            d.set(x + out, T + 1, z + w, "trim"), d.set(x, T + 1, z + w, "trim"), d.set(x + out * 2, 1, z + w, stairs("trim", opposite(side))), d.set(x + out * 2, T, z + w, stairs("trim", opposite(side), top=True))
        d.set(x, T + 2, z, "trim_wall"), d.set(x, T + 3, z, "trim_wall"), d.set(x, T + 2, z + 1, GOLD)
    for i, z1 in enumerate((5, 12, 19, 26, 33)):
        d.box(x + out, 1, z1, x + out, 2, z1 + 4, "foundation"), d.box(x + out, 3, z1, x + out, 3, z1 + 4, slab("trim"))
        d.box(x + out, T, z1, x + out, T, z1 + 4, "trim"), d.box(x + out, T - 1, z1, x + out, T - 1, z1 + 4, stairs("trim", opposite(side), top=True))
        d.box(x, T + 1, z1, x, T + 1, z1 + 4, "trim_wall")
        kind = ("club", "heart", "spade", "diamond", "skull")[i if out < 0 else 4 - i]
        for row, line in enumerate(SIGNS[kind]):
            for i, c in enumerate(line):
                if c == "#":
                    d.set(x, 11 - row, z1 + i, BONE if kind == "skull" else GOLD)
d.box(5, T + 1, 40, 12, T + 1, 40, lambda x, y, z: "trim_wall" if d.get(x, y, z) is None and abs(x - TX) > 1 else None), d.box(43, T + 1, 40, 50, T + 1, 40, lambda x, y, z: "trim_wall" if d.get(x, y, z) is None else None)
for x in range(4, 52):                                             # The back, with the door nobody is meant to see
    bay = (x - 4) % 8
    if bay in (0, 7):
        d.box(x, 1, 2, x, T, 2, lambda px, y, pz: "foundation" if y < 3 else "accent"), d.set(x, 1, 1, stairs("trim", "south"))
    else:
        d.set(x, T, 2, "trim"), d.set(x, T - 1, 2, stairs("trim", "south", top=True)), d.box(x, 1, 2, x, 2, 2, "foundation"), d.set(x, 3, 2, slab("trim"))
        if bay in (3, 4) and not 24 < x < 31:
            d.box(x, M + 2, 3, x, M + 4, 3, BARS), d.set(x, M + 1, 2, slab("trim", top=True)), d.set(x, M + 5, 2, slab("trim", top=True))
            d.box(x, F + 3, 3, x, F + 4, 3, BARS)
d.clear(27, 1, 0, 28, 5, 2), d.clear(27, 3, 3, 28, 4, 3), d.box(27, 0, 1, 28, F, 2, "foundation")
for x, hinge in ((27, "right"), (28, "left")):
    d.door(x, 3, 3, "south", hinge=hinge)
    d.set(x, 2, 1, stairs("trim", "south")), d.set(x, 1, 1, "foundation"), d.set(x, 1, 0, stairs("trim", "south"))
d.box(26, 5, 2, 29, 5, 2, slab("trim", top=True)), d.set(26, 4, 2, "soul_lantern[hanging=true]")
for x, block in ((30, "barrel[facing=up]"), (31, "barrel[facing=up]"), (34, "decorated_pot"), (24, "composter")):
    d.set(x, 1, 1, block)
d.set(23, 1, 1, "skeleton_skull[rotation=9]")
stack(47.5, 10.5, 2.6, T + 1, 4), stack(44, 8, 2.1, T + 1, 2), stack(8.5, 9.5, 2.6, T + 1, 2)

# ------------------------------------------------------------------------------------------------ The forecourt

for cx in (17.5, 37.5):                                            # Gold on a pillar over a pool of lava. Touching brings luck, once
    disc(-1, 2.9, -1, -1, "foundation", cx, 52), disc(-1, 2.9, 0, 0, "foundation", cx, 52), disc(-1, 1.95, 0, 0, "lava", cx, 52), disc(1.95, 2.9, 1, 1, "trim", cx, 52)
    a, b = int(cx), int(cx) + 1
    d.box(a, 0, 52, b, 1, 52, "accent"), d.box(a, 2, 52, b, 3, 52, GOLD), d.set(a, 4, 52, "piglin_head[rotation=0]"), d.set(b, 4, 52, "piglin_head[rotation=0]")
for x in (22, 33):
    d.set(x, 1, 54, "trim"), d.set(x, 2, 54, "trim_wall"), d.set(x, 3, 54, "trim_wall"), d.set(x, 4, 54, GOLD), d.set(x, 5, 54, "lantern[hanging=false]")

# ------------------------------------------------------------------------------------------------ Up into the head

d.flight(29, M + 1, 36, "south", 6, width=4, material="trim", under="accent")
for x in (25, 30):
    d.box(x, T + 1, 37, x, T + 1, 41, "nether_brick_fence")
d.box(26, T + 1, 36, 29, T + 1, 36, "nether_brick_fence")
d.flight(36, T + 1, 37, "west", 7, width=2, material="wood", under="floor")
d.box(29, TOP + 1, 38, 36, TOP + 1, 38, "nether_brick_fence")
d.box(28, T + 1, 35, 37, 26, 35, lambda x, y, z: "wall" if d.get(x, y, z) is None else None)

# ------------------------------------------------------------------------------------------------ The stage, and the Wheel of Misfortune

for x in range(17, 39):
    for z in range(5, 14):
        r, a = at(x, z)
        if r <= R - 1.2 and z <= 12:
            d.set(x, F + 1, z, "floor" if z < 12 else GLOW if x % 2 else GOLD)
        elif r <= R - 1.2 and x in (19, 20, 35, 36):
            d.set(x, F + 1, z, slab("wood"))
for x in (18, 19, 20, 35, 36, 37):                                 # Curtains
    for z in (9, 10):
        if at(x, z)[0] < R - 1.2:
            d.box(x, F + 2, z, x, 12 if x in (18, 37) else 13, z, "red_wool" if (x + z) % 2 else "crimson_hyphae[axis=y]")
for x in range(18, 38):
    if at(x, 11)[0] < R - 1.2:
        d.box(x, 12 if abs(x - CX) > 6 else 13, 11, x, 13, 11, "red_wool" if x % 2 else GOLD)
WX, WY, WZ = 27.5, 9.5, 8
PRIZES = ("red_concrete", "black_concrete", "purple_concrete", "black_concrete")
for x in range(20, 36):
    for y in range(4, 16):
        r, turn = math.hypot(x - WX, y - WY), math.degrees(math.atan2(y - WY, x - WX)) % 360
        n = int(turn // 30)
        if r <= 5.6:
            d.set(x, y, WZ, GOLD if r > 4.9 or r < 1 else "gold_block" if n == 7 else PRIZES[n % 4])
            if r > 4.9 and (x + y) % 3 == 0:
                d.set(x, y, WZ, GLOW)
for n in range(12):                                                # Eleven skulls and one grin
    t = math.radians(n * 30 + 15)
    x, y = round(WX + 3.5 * math.cos(t)), round(WY + 3.5 * math.sin(t))
    if d.get(x, y, WZ + 1) is None:
        d.set(x, y, WZ + 1, "piglin_wall_head[facing=south]" if n == 7 else "wither_skeleton_wall_skull[facing=south]" if n % 2 else "skeleton_wall_skull[facing=south]")
d.box(27, F + 2, WZ, 28, F + 2, WZ, "polished_basalt[axis=y]"), d.box(26, F + 2, WZ, 29, F + 2, WZ, "polished_blackstone")
d.set(27, 9, WZ + 1, "lever[face=wall,facing=south,powered=false]")
d.set(24, F + 2, 10, "lectern[facing=south,has_book=true]"), seat(31, F + 2, 10, "south", "polished_blackstone"), candle(33, F + 2, 11, 4), candle(22, F + 2, 11, 3)
for x in (22, 33):                                                 # Doors behind the scenes
    d.clear(x, F + 2, 6, x, F + 3, 8), d.box(x, F, 6, x, F + 1, 7, "floor")

# ------------------------------------------------------------------------------------------------ The gaming floor

for x in range(24, 32):                                            # Roulette for sixteen
    for z in range(18, 26):
        r, a = at(x, z)
        if r <= 3.6:
            d.set(x, F + 1, z, "wood" if r > 2.6 else (RED if int(a // 30) % 2 else BLACK) if r > 1.5 else GOLD)
            if r > 2.6:
                d.set(x, F + 2, z, CHIPS[(x * 3 + z) % 5] if (x + z) % 3 == 0 else FELT)
d.box(27, F + 2, 21, 28, F + 2, 22, "gold_block"), d.set(27, F + 3, 21, "lightning_rod[facing=up]"), d.set(25, F + 2, 22, "skeleton_skull[rotation=3]")
for a in range(0, 360, 36):
    x, z = spot(4.8, a + 18)
    seat(x, F + 1, z, opposite(outwards(x, z)), "crimson")


def blackjack(x, z, facing, seed):
    """A half moon with the dealer behind it, four stools before it. `facing` is where the players sit."""
    dx, dz = SIDES[facing]
    sx, sz = abs(dz), abs(dx)
    cells = [(x + sx * i, z + sz * i) for i in range(-1, 3)] + [(x + dx + sx * i, z + dz + sz * i) for i in range(0, 2)]
    table(cells, F + 1 if FLOOR == F else FLOOR + 1, seed)
    for i in (-1, 2):
        seat(x + dx + sx * i, FLOOR + 1, z + dz + sz * i, opposite(facing))
    for i in (0, 1):
        seat(x + 2 * dx + sx * i, FLOOR + 1, z + 2 * dz + sz * i, opposite(facing))


FLOOR = F
blackjack(19, 27, "north", 1), blackjack(35, 27, "north", 3)
for x0, seed in ((18, 2), (34, 4)):                                # Craps, with a rim to stop the bones
    for i in range(5):
        for j in range(3):
            x, z = x0 + i - (1 if x0 == 34 else 0), 15 + j
            rim = i in (0, 4) or j in (0, 2)
            d.set(x, F + 1, z, "floor" if rim else "green_wool")
            d.set(x, F + 2, z, "crimson_trapdoor[facing=north,half=bottom,open=false]" if rim else "skeleton_skull[rotation=6]" if (i, j) == (1, 1) else CHIPS[(i + seed) % 5] if i == 3 else None)
# A door marked with every lamp there is. Behind it is wall
x, z = 39, 14
d.box(x - 1, F + 1, z - 1, x + 1, F + 4, z - 1, GOLD), d.box(x - 1, F + 1, z, x - 1, F + 4, z, GLOW), d.box(x + 1, F + 1, z, x + 1, F + 4, z, GLOW), d.box(x - 1, F + 4, z, x + 1, F + 4, z, GLOW)
d.box(x, F + 1, z - 1, x, F + 2, z - 1, "bricks"), d.door(x, F + 1, z, "north", "crimson"), d.set(x, F + 3, z, "verdant_froglight[axis=y]")
# The chandelier: chips on chains, upside down
for i, (r1, y) in enumerate(((3.6, 14), (2.6, 13), (1.6, 12))):
    disc(r1 - 1.1, r1, y, y, lambda x, y, z, r, a: GOLD if (x + z + y) % 2 else GLOW if (x * z) % 3 else RED)
    disc(r1 - 1.1, r1, y - 1, y - 1, lambda x, yy, z, r, a: "soul_lantern[hanging=true]" if (x * 3 + z) % 4 == 0 and d.get(x, yy, z) is None else None)
for x, z in ((25, 20), (30, 20), (25, 23), (30, 23)):
    d.box(x, 15, z, x, 20, z, lambda px, y, pz: CHAIN if d.get(px, y, pz) is None else None)
for x in range(22, 34):
    for z in range(16, 28):
        for y in (12, 13, 14):
            if d.get(x, y, z) in (GOLD, GLOW, RED) and d.get(x, y + 1, z) is None and at(x, z)[0] < 4:
                candle(x, y + 1, z, 1 + (x + z) % 3)
rails(11, 5, 44, 38, M, "trim_wall", lambda x, z: at(x, z)[0] > R - 1.2)

# The foyer: a doorman's desk, two benches for second thoughts, and what hangs at the back of any throat
limb([(27.5, 13, 43.5), (27.5, 11, 43.5), (27.5, 9.6, 43.5)], 0.8, 1.6, lambda t: "nether_wart_block" if t < 0.75 else "pink_concrete")
for x in (17, 38):
    d.set(x, F + 1, 38, GOLD), d.set(x, F + 2, 38, "piglin_head[rotation=8]"), d.set(x, F + 1, 43, "potted_crimson_fungus")
    for z in (40, 41, 42):
        seat(x, F + 1, z, "east" if x < 28 else "west", "polished_blackstone")
d.set(38, F + 2, 41, "wither_skeleton_skull[rotation=4]")
for x in (22, 33):
    for z in (39, 41, 43):
        d.set(x, F + 1, z, "nether_brick_fence")
    d.set(x, F + 1, 40, "iron_chain[axis=z]"), d.set(x, F + 1, 42, "iron_chain[axis=z]")
d.box(19, F + 1, 40, 19, F + 1, 42, "wood"), d.set(19, F + 2, 41, "lectern[facing=east,has_book=true]"), candle(19, F + 2, 40, 3)
d.set(36, F + 1, 41, "barrel[facing=up]"), d.set(36, F + 2, 41, "light_weighted_pressure_plate")

# ------------------------------------------------------------------------------------------------ Slot machines

REELS = ["magenta_glazed_terracotta", "yellow_glazed_terracotta", "orange_glazed_terracotta", "red_glazed_terracotta", "lime_glazed_terracotta", "purple_glazed_terracotta"]


def slot(x, z, facing, floor=F, stool=True, lever=True):
    dx, dz = SIDES[facing]
    d.set(x, floor + 1, z, "chiseled_polished_blackstone"), d.set(x, floor + 2, z, f"{REELS[(x + z // 2 + z // 5) % 6]}[facing={facing}]"), d.set(x, floor + 3, z, GOLD if (x + z) % 4 else LAMP)
    if lever:
        side = "south" if dx else "east"
        lx, lz = x + SIDES[side][0], z + SIDES[side][1]
        free(lx, floor + 1, lz, GOLD), free(lx, floor + 2, lz, f"lever[face=wall,facing={side},powered={'true' if (x + z) % 3 == 0 else 'false'}]")
    if stool:
        seat(x + dx, floor + 1, z + dz, opposite(facing), "crimson")


for z in range(15, 31, 2):
    slot(5, z, "east")
for z in (18, 20, 23, 25):
    slot(9, z, "west"), slot(10, z, "east", lever=False)
    d.box(9, F + 1, z + 1, 10, F + 1, z + 1, "chiseled_polished_blackstone") if z in (18, 23) else None
d.set(6, F + 2, 23, "skeleton_skull[rotation=4]")                  # Still sure that the next one will pay
d.set(7, F + 1, 23, "decorated_pot"), d.set(6, F + 2, 17, "piglin_head[rotation=4]")

# ------------------------------------------------------------------------------------------------ The cashier's cage and the vault

for x in range(6, 10):
    d.set(x, F + 1, 32, "chiseled_polished_blackstone"), d.box(x, F + 2, 32, x, F + 3, 32, BARS if x % 2 else "copper_bars"), d.set(x, F + 1, 33, "crimson_slab[type=top]")
d.set(7, F + 2, 32, "light_weighted_pressure_plate"), d.set(7, F + 3, 32, BARS)
d.clear(11, F + 1, 32, 11, F + 2, 32), d.door(11, F + 1, 32, "south", "crimson", open=True)
seat(7, F + 1, 34, "north"), d.set(9, F + 2, 33, "bell[attachment=floor,facing=north]"), d.set(6, F + 2, 33, "raw_gold_block")
for z in range(34, 40):
    d.box(5, F + 1, z, 5, F + 4, z, lambda x, y, z: "barrel[facing=east]" if (y + z) % 3 else "chiseled_bookshelf[facing=east]")
d.box(8, F + 1, 37, 10, F + 1, 37, "floor"), d.set(8, F + 2, 37, "raw_gold_block"), d.set(9, F + 2, 37, "light_weighted_pressure_plate"), candle(10, F + 2, 37, 2), seat(9, F + 1, 38, "north")
d.loot(12, F + 1, 39, "shop", "north"), d.set(13, F + 1, 39, "decorated_pot"), d.set(14, F + 1, 39, "barrel[facing=up]"), d.set(14, F + 1, 38, "gold_block")
d.set(11, F, 36, LAMP), d.set(8, F, 35, LAMP)

d.box(5, F, 4, 12, F, 12, lambda x, y, z: "gilded_blackstone" if (x + z) % 2 else "polished_blackstone")
d.walls(5, F + 1, 4, 12, M - 1, 12, lambda x, y, z: "netherite_block" if (x + z) % 4 == 0 and y == 5 else "polished_blackstone_bricks")
for x in range(5, 13):                                             # A round door as thick as an arm
    for y in range(F + 1, M):
        r = math.hypot(x - 8.5, y - 5)
        for z in (12, 13):
            if r <= 2.2:
                d.blocks.pop((x, y, z), None)
            elif r <= 3.4:
                d.set(x, y, z, "iron_block" if (x + y) % 2 or z == 12 else "waxed_copper_block")
for z in range(14, 18):                                            # It stands open. That should worry people
    for y in range(F + 1, M):
        r = math.hypot(z - 15.5, y - 5)
        if r <= 2.3 and d.get(11, y, z) != "polished_basalt[axis=y]":
            d.set(11, y, z, GOLD if r < 1 else "iron_block")
for y in range(F + 1, M - 1):
    for z in range(5, 11):
        d.set(6, y, z, "barrel[facing=east]" if (y * 2 + z) % 3 else "chiseled_copper" if (y + z) % 2 else "iron_trapdoor[facing=east,half=bottom,open=true]") if z != 8 else None
for x, z, h in ((9, 5, 3), (10, 5, 4), (11, 5, 3), (10, 6, 2), (11, 6, 3), (9, 6, 1), (11, 7, 2), (8, 5, 1), (11, 8, 1)):
    d.box(x, F + 1, z, x, F + h, z, lambda px, y, pz: "raw_gold_block" if (px + y + pz) % 3 == 0 else GOLD)
    d.set(x, F + h + 1, z, CHIPS[(x + z) % 2]) if h < 4 else None
d.loot(10, F + 3, 6, "treasure", "south"), d.loot(7, F + 1, 5, "treasure", "south"), d.set(9, F + 1, 7, "piglin_head[rotation=2]")
for x in (7, 10):
    d.set(x, M - 1, 9, "lantern[hanging=true]")

# ------------------------------------------------------------------------------------------------ Bar and scullery

d.box(5, F, 14, 10, F, 31, lambda x, y, z: RED if (x + z) % 2 else BLACK)
d.box(45, F, 14, 50, F, 31, lambda x, y, z: "warped_planks" if x > 46 else "polished_blackstone" if z % 2 else "warped_planks")
d.box(47, F + 1, 17, 47, F + 1, 27, lambda x, y, z: "warped_planks" if z % 3 else GOLD), d.box(47, F + 1, 17, 49, F + 1, 17, "warped_planks")
for z in range(17, 28):
    d.set(47, F + 2, z, slab("warped"))
    if z % 2:
        seat(46, F + 1, z, "east", "crimson")
for z in range(16, 29):                                            # Bottles
    d.set(50, F + 1, z, "barrel[facing=west]" if z % 2 else "warped_planks"), d.set(50, F + 2, z, ("brewing_stand", "red_stained_glass", "decorated_pot", "lime_stained_glass", "purple_stained_glass", "potted_crimson_fungus", "orange_stained_glass")[z % 7])
    d.set(50, F + 3, z, slab("warped")), d.set(50, F + 4, z, ("orange_candle[candles=3,lit=true]", "potted_warped_fungus", "purple_candle[candles=4,lit=true]", "red_candle[candles=2,lit=true]", "flower_pot")[z % 5])
d.box(50, F + 2, 21, 50, F + 4, 23, GOLD), d.set(50, F + 3, 22, "wither_skeleton_skull[rotation=4]"), d.set(50, F + 4, 22, GOLD)
d.set(48, F + 1, 27, "lava_cauldron"), d.set(48, F + 1, 18, "cauldron"), d.set(49, F + 1, 18, "smoker[facing=west,lit=false]")
d.loot(49, F + 1, 27, "kitchen", "north")
for x, z in ((45, 30), (49, 30), (46, 15)):
    d.set(x, F + 1, z, "crimson_fence"), d.set(x, F + 2, z, "crimson_pressure_plate"), seat(x - 1, F + 1, z, "east", "crimson"), seat(x + 1, F + 1, z, "west", "crimson")
d.set(50, F + 1, 31, "jukebox")

d.box(43, F, 4, 50, F, 12, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "smooth_quartz")
d.clear(49, F + 1, 13, 49, F + 2, 13), d.door(49, F + 1, 13, "north", "crimson")
d.clear(42, F + 1, 5, 42, F + 2, 5)
for z in (5, 6, 8, 9, 11):                                         # Where a debt can also be paid: three centuries of dishes
    d.set(50, F + 1, z, "cauldron")
for z, h in ((4, 3), (7, 2), (10, 3), (12, 1)):
    d.box(50, F + 1, z, 50, F + h, z, lambda x, y, z: "smooth_quartz_slab[type=double]" if y % 2 else "quartz_block")
d.box(44, F + 1, 11, 47, F + 1, 11, slab("crimson", top=True))
for x, block in ((44, "decorated_pot"), (45, "flower_pot"), (46, "brown_candle[candles=4,lit=false]"), (47, "flower_pot")):
    d.set(x, F + 2, 11, block)
d.set(43, F + 1, 8, "furnace[facing=east,lit=false]"), d.set(43, F + 1, 9, "smoker[facing=east,lit=false]"), d.set(43, F + 1, 10, "barrel[facing=up]"), d.loot(43, F + 1, 12, "kitchen", "east")
d.box(46, F + 1, 7, 47, F + 1, 8, "nether_wart_block"), d.box(45, F + 1, 7, 45, F + 1, 7, slab("crimson"))    # Sacks, for those who arrive from above
d.set(46, F, 10, LAMP), d.set(48, F, 5, LAMP)

# Behind the stage
for x, z in ((14, 7), (14, 9), (41, 7), (41, 9)):
    side = "east" if x == 14 else "west"
    d.set(x, F + 1, z, slab("crimson", top=True)), d.set(x, F + 2, z, "red_candle[candles=2,lit=true]"), seat(x + (1 if x == 14 else -1), F + 1, z, side)
d.box(14, F + 1, 11, 14, F + 3, 11, "red_wool"), d.box(41, F + 1, 11, 41, F + 3, 11, "purple_wool"), d.loot(17, F + 1, 4, "home", "south")
d.set(19, F + 1, 4, "decorated_pot"), d.set(20, F + 1, 4, "piglin_head[rotation=8]"), d.set(36, F + 1, 4, "barrel[facing=up]"), d.set(37, F + 1, 4, "note_block")
for x in (18, 25, 31, 38):
    d.set(x, M, 5, LAMP)

# Cloakroom and closets
d.clear(44, F + 1, 32, 44, F + 3, 32)
d.box(41, F, 33, 50, F, 39, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "red_nether_bricks")
for i, z in enumerate((34, 36, 38)):                               # Three closets; the last is for customers with tails
    d.box(48, F + 1, z + 1, 50, F + 4, z + 1, "floor"), d.set(50, F + 1, z, "hopper[facing=down]" if i < 2 else "cauldron"), d.set(50, F + 2, z, "iron_trapdoor[facing=west,half=bottom,open=true]")
    d.door(48, F + 1, z, "east", "crimson", open=i == 1), d.set(48, F + 3, z, "floor"), d.set(48, F + 4, z, "floor")
d.set(49, F + 1, 33, "cauldron"), d.set(50, F + 1, 33, "cauldron"), d.box(48, F + 1, 33, 48, F + 4, 33, "floor")
d.clear(48, F + 1, 33, 48, F + 2, 33)
for z in (35, 36, 37, 38):
    d.set(43, F + 1, z, "crimson_slab[type=top]") if z != 38 else None
for x in (41, 42):
    d.set(x, F + 1, 39, "crimson_fence"), d.set(x, F + 2, 39, ("skeleton_skull[rotation=8]", "piglin_head[rotation=8]")[x % 2])
d.set(43, F + 2, 36, "bell[attachment=floor,facing=west]"), d.loot(41, F + 1, 36, "home", "east")
d.set(46, F, 36, LAMP)

# ------------------------------------------------------------------------------------------------ Upstairs, west: poker, croupiers, the counting room

FLOOR = M
d.box(5, M, 17, 10, M, 28, "floor"), d.box(6, M, 18, 10, M, 27, lambda x, y, z: "green_terracotta" if (x + z) % 5 else GOLD)
blackjack(7, 19, "south", 2), blackjack(7, 25, "north", 5)
for z in range(18, 28, 2):                                         # The wall of fame: customers of the month
    d.set(5, M + 2, z, "polished_blackstone"), d.set(5, M + 3, z, ("skeleton_skull[rotation=12]", "wither_skeleton_skull[rotation=12]", "piglin_head[rotation=12]")[z // 2 % 3]), d.set(5, M + 1, z, "polished_blackstone")
    d.set(5, M + 4, z, GOLD)
d.box(5, M, 30, 15, M, 39, lambda x, y, z: "warped_planks" if (x // 2 + z // 2) % 2 else "floor")
d.clear(8, M + 1, 29, 8, M + 3, 29), d.box(8, M + 3, 29, 8, M + 3, 29, "floor"), d.door(8, M + 1, 29, "south", "crimson", open=True)
for z in range(31, 36):                                            # Lockers of the croupiers
    d.box(5, M + 1, z, 5, M + 3, z, lambda x, y, z: "barrel[facing=east]" if (y + z) % 2 else "copper_trapdoor[facing=east,half=bottom,open=true]") if z % 2 else d.box(5, M + 1, z, 5, M + 3, z, "barrel[facing=east]")
table([(10, 33), (11, 33), (12, 33), (10, 34), (11, 34), (12, 34)], M + 1, 1), seat(11, M + 1, 35, "north"), seat(9, M + 1, 33, "east"), seat(13, M + 1, 34, "west")
d.box(11, M + 1, 38, 14, M + 1, 38, slab("crimson", top=True)), candle(12, M + 2, 38), d.set(13, M + 2, 38, "decorated_pot"), d.set(14, M + 2, 38, "flower_pot"), d.loot(14, M + 1, 36, "home", "west")
d.set(8, M, 34, LAMP), d.set(8, T, 22, LAMP), d.set(8, T, 34, LAMP)

opening(128, 1.1, M + 1, M + 3), opening(232, 1.1, M + 1, M + 3)
for x, z in ((14, 11), (15, 11), (14, 12), (15, 12), (40, 11), (41, 11), (40, 12), (41, 12), (13, 12), (42, 12)):
    d.clear(x, M + 1, z, x, M + 3, z), free(x, M, z, "floor")
d.clear(16, M + 1, 5, 16, M + 3, 5), d.clear(39, M + 1, 5, 39, M + 3, 5)
d.box(5, M, 4, 15, M, 10, lambda x, y, z: "polished_blackstone" if (x + z) % 3 else "gilded_blackstone")
for z in (6, 9, 13):                                               # Counting tables. The heaps are sorted by regret
    for x in range(7, 12):
        d.set(x, M + 1, z, slab("wood", top=True)), d.set(x, M + 2, z, CHIPS[0] if (x + z) % 3 else "raw_gold_block" if x % 2 else "stone_button[face=floor,facing=north]")
    seat(8, M + 1, z - 1, "south"), seat(10, M + 1, z - 1, "south")
d.set(10, M + 2, 8, "skeleton_skull[rotation=0]"), d.set(9, M + 2, 13, "grindstone[face=floor,facing=east]")
d.set(5, M + 1, 5, "hopper[facing=down]"), d.set(5, M + 1, 4, GOLD), d.set(6, M + 1, 4, GOLD), d.set(5, M, 5, "iron_block")
d.box(5, M + 1, 8, 5, M + 3, 11, lambda x, y, z: "barrel[facing=east]" if (y + z) % 2 else "bookshelf"), d.loot(5, M + 1, 14, "office", "east"), d.set(13, M + 1, 5, "blast_furnace[facing=south,lit=false]"), d.set(14, M + 1, 4, "raw_gold_block")
d.set(9, T, 7, LAMP), d.set(9, T, 11, LAMP)
for x in (20, 27, 34):                                             # The money corridor
    d.set(x, T, 5, LAMP), d.set(x + 2, M + 1, 4, "barrel[facing=up]")
d.set(24, M + 1, 4, "decorated_pot"), d.set(31, M + 1, 4, "raw_gold_block")

# ------------------------------------------------------------------------------------------------ Upstairs, east: buffet, contracts, debts

d.box(45, M, 17, 50, M, 28, lambda x, y, z: "purple_terracotta" if (x + z) % 5 else GOLD)
d.box(49, M + 1, 18, 49, M + 1, 27, "polished_blackstone")
for z in range(18, 28):                                            # All you can eat. All, meaning everything
    d.set(49, M + 2, z, ("cake[bites=0]", "decorated_pot", "cake[bites=3]", "red_candle[candles=3,lit=true]", "potted_crimson_fungus", "jack_o_lantern[facing=west]", "cake[bites=5]")[z % 7])
d.set(49, M + 2, 22, "smooth_quartz"), d.set(49, M + 3, 22, "piglin_head[rotation=4]")
for z in (19, 23, 27):
    d.set(46, M + 1, z, "crimson_fence"), d.set(46, M + 2, z, "crimson_pressure_plate"), seat(46, M + 1, z - 1, "south", "crimson"), seat(46, M + 1, z + 1, "north", "crimson") if z < 27 else None
d.clear(47, M + 1, 29, 47, M + 2, 29), d.door(47, M + 1, 29, "south", "crimson", open=True)
d.box(41, M, 30, 50, M, 39, "polished_blackstone"), d.box(46, M, 30, 48, M, 36, "red_terracotta")
d.box(45, M + 1, 36, 48, M + 1, 36, "polished_blackstone_bricks"), d.set(46, M + 2, 36, "lectern[facing=north,has_book=true]"), candle(45, M + 2, 36, 4), candle(48, M + 2, 36, 3), d.set(47, M + 2, 36, "stone_button[face=floor,facing=north]")
d.set(46, M + 1, 38, stairs("polished_blackstone", "south")), d.box(45, M + 1, 38, 45, M + 3, 38, BONE), d.box(47, M + 1, 38, 47, M + 3, 38, BONE), d.box(45, M + 4, 39, 47, M + 4, 39, GOLD)
for z in range(31, 40):                                            # The contracts, all in order
    d.box(50, M + 1, z, 50, M + 4, z, lambda x, y, z: "chiseled_bookshelf[facing=west]" if (y * 3 + z) % 4 else "bookshelf")
for z in (31, 33):
    d.set(43, M + 1, z, stairs("polished_blackstone", "west"))
d.set(43, M + 2, 33, "skeleton_skull[rotation=4]"), d.loot(42, M + 1, 38, "books", "east"), d.set(44, M + 1, 34, "decorated_pot")
d.set(47, T, 33, LAMP), d.set(47, T, 22, LAMP)

d.box(40, M, 4, 50, M, 15, lambda x, y, z: "red_nether_bricks" if (x + z) % 2 else "polished_blackstone")
d.box(45, M + 1, 6, 49, M + 1, 6, "floor"), d.box(45, M + 1, 7, 45, M + 1, 7, "floor")
d.set(47, M + 1, 5, stairs("crimson", "north")), d.box(46, M + 1, 4, 48, M + 4, 4, "nether_wart_block"), d.set(46, M + 1, 5, "crimson_fence"), d.set(48, M + 1, 5, "crimson_fence")
d.set(47, M + 1, 5, stairs("crimson", "north")), candle(45, M + 2, 6, 3), d.set(46, M + 2, 6, "grindstone[face=floor,facing=south]"), d.set(48, M + 2, 6, "lever[face=floor,facing=north,powered=false]"), d.set(49, M + 2, 6, "wither_skeleton_skull[rotation=0]")
for x in (46, 47):                                                 # The chair for visitors stood here. So did the visitors
    for z in (8, 9):
        d.blocks.pop((x, M, z), None), d.set(x, M, z, f"iron_trapdoor[facing={'west' if x == 46 else 'east'},half=top,open=true]")
for z in (12, 14):
    seat(49, M + 1, z, "west", "polished_blackstone"), d.set(50, M + 1, z, "crimson_fence")
d.box(50, M + 1, 7, 50, M + 3, 10, lambda x, y, z: "bookshelf" if (y + z) % 3 else "barrel[facing=west]")
d.set(41, M + 1, 7, "anvil[facing=north]"), d.set(41, M + 1, 6, "smithing_table"), d.set(41, M + 1, 8, "stonecutter[facing=east]"), d.set(43, M + 1, 4, "decorated_pot"), d.loot(44, M + 1, 4, "armory", "south")
d.set(43, T, 8, LAMP), d.set(47, T, 12, LAMP)

# ------------------------------------------------------------------------------------------------ Behind the eyes: the high rollers

for x in range(15, 41):
    for z in range(35, 48):
        if d.get(x, T, z) == "floor" and (x * 2 + z) % 7 == 0:
            d.set(x, T, z, GOLD)
FLOOR = T
table([(x, z) for x in range(24, 32) for z in (44,)] + [(x, 45) for x in range(25, 31)], T + 1, 3)
for x in (24, 26, 29, 31):
    seat(x, T + 1, 43, "south", "crimson")
for x0 in (18, 34):
    table([(x0, 41), (x0 + 1, 41), (x0 + 2, 41), (x0, 42), (x0 + 1, 42), (x0 + 2, 42)], T + 1, x0)
    seat(x0 + 1, T + 1, 40, "south", "crimson"), seat(x0 - 1, T + 1, 41, "east", "crimson"), seat(x0 + 3, T + 1, 42, "west", "crimson")
d.box(18, T + 1, 36, 22, T + 1, 36, GOLD), d.set(19, T + 2, 36, "brewing_stand"), d.set(21, T + 2, 36, "decorated_pot"), candle(18, T + 2, 36, 4), d.loot(22, T + 2, 36, "treasure", "south")
d.set(16, T + 1, 38, GOLD), d.set(16, T + 2, 38, "piglin_head[rotation=12]"), d.set(38, T + 1, 40, GOLD), d.set(38, T + 2, 40, "piglin_head[rotation=4]")
for x, z in ((21, 39), (33, 40), (28, 45)):
    d.set(x, TOP - 1, z, "lantern[hanging=true]")

# Under the skull: the owner. From here the seven, the skull and the seven are set by hand
d.box(25, TOP + 1, 40, 30, TOP + 1, 40, GOLD), d.set(25, TOP + 2, 40, "red_candle[candles=4,lit=true]"), d.set(30, TOP + 2, 40, "skeleton_skull[rotation=8]"), d.set(28, TOP + 2, 40, CHIPS[0])
d.box(27, TOP + 1, 42, 28, TOP + 1, 42, stairs("polished_blackstone", "south")), d.box(26, TOP + 1, 42, 26, TOP + 3, 42, GOLD), d.box(29, TOP + 1, 42, 29, TOP + 3, 42, GOLD)
for x in (22, 24, 31, 33):
    d.set(x, TOP + 1, 43, "grindstone[face=floor,facing=east]")
for x in (23, 32):
    d.set(x, TOP + 1, 43, "polished_blackstone"), d.set(x, TOP + 2, 43, "lever[face=floor,facing=north,powered=false]")
d.loot(21, TOP + 1, 39, "treasure", "east"), d.box(21, TOP + 1, 40, 21, TOP + 2, 40, "iron_block"), d.box(21, TOP + 1, 38, 21, TOP + 2, 38, "iron_block"), d.box(21, TOP + 2, 39, 21, TOP + 2, 39, "iron_block")
d.set(34, TOP + 1, 40, "respawn_anchor[charges=0]"), d.set(34, TOP + 1, 41, "decorated_pot")

for x in range(5, 51):
    for z in (3, 4):
        free(x, T + 1, z, "trim_wall")

# On the roof, for those who need air
for x, z in ((8, 34), (12, 36), (46, 30), (46, 20)):
    d.set(x, T + 1, z, "wood_fence"), d.set(x, T + 2, z, "wood_pressure_plate"), seat(x - 1, T + 1, z, "east"), seat(x + 1, T + 1, z, "west")
d.save()
