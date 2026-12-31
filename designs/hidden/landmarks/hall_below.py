import math
from greathouse import *

# What they wanted to remember hangs outside for everybody to see: knots in cords, as long as a house. Inside, a shaft goes down past pictures, books
# and clay to a floor on which somebody has laid out, whole and in small, the place they came from.
S = 25
d = Design("hall_below", "Hall below", type="great", size=S, world="hidden")
C, CZ = 12, 10
SHAFT, RAIL, WALK, OUT = 4.2, 5.2, 7.3, 9.55
FRONT = 18                                          # the front wall of the hall; the cords hang before it
r_of = lambda x, z: math.hypot(x - C, z - CZ)
a_of = lambda x, z: math.degrees(math.atan2(z - CZ, x - C)) % 360      # 0 east, 90 south, 180 west, 270 north


def ring(r1, r2):
    return area(d, lambda x, z: r1 < r_of(x, z) <= r2)


def spot(angle, r):
    return round(C + r * math.cos(math.radians(angle))), round(CZ + r * math.sin(math.radians(angle)))


def outward(angle):
    return ["east", "south", "west", "north"][int(((angle + 45) % 360) // 90)]


# ---- The mass
d.box(0, 0, 0, 24, 0, 24, "paving")
d.box(0, 1, 0, 24, 13, FRONT, "wall")
for x in range(S):
    for z in range(0, 10):
        for y in range(14, 25):
            if z < 8 - 0.45 * (y - 13) + 2 * noise(x // 3, y // 3, 1) + (abs(x - C) / 12) ** 3 * 3:
                d.set(x, y, z, "cobbles")
# The dome, with a lantern on top
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        for y in range(14, 24):
            out = (r / 10.6) ** 2 + ((y - 13) / 8.6) ** 2
            inn = (r / 9.6) ** 2 + ((y - 13) / 7.6) ** 2
            if z <= FRONT and out <= 1:
                d.set(x, y, z, "air" if inn <= 1 else "trim" if int((a_of(x, z) + 7.5) / 15) % 2 == 0 and r > 3 and abs((a_of(x, z) + 7.5) % 15 - 7.5) < 260 / (r * 6.28 + 1) * 0.5 else "roof")
for x, z in ring(-1, 3.3):
    if r_of(x, z) > 2.2:
        d.set(x, 22, z, "trim")
        if x in (C - 2, C + 2) and abs(z - CZ) == 2 or x == C or z == CZ:
            d.box(x, 23, z, x, 25, z, "trim_wall")
    else:
        d.box(x, 20, z, x, 25, z, "air")
    d.set(x, 26, z, "roof" if r_of(x, z) <= 2.2 else slab("roof"))
d.set(C, 27, CZ, "roof")
d.set(C, 28, CZ, slab("roof"))

# ---- Outside: two leaning piers, a yoke across them, and the cords
for y in range(1, 14):
    lean = (y - 1) * 0.11
    for left in (True, False):
        for x in range(0, 6):
            for z in range(14, 24):
                if x <= 5.2 - lean and z <= 23.2 - lean and x + (23 - z) >= 0.6 and not (x > 4.4 - lean and z > 22.4 - lean):
                    d.set(x if left else 24 - x, y, z, "foundation" if y < 3 else "accent" if y == 9 else "wall")
bow = lambda x: 16.4 - 3.6 * (abs(x - C) / 12) ** 2.2
for x in range(S):
    high = round(bow(x) * 2) / 2
    base = math.floor(high)
    for z in range(18, 24):
        d.box(x, base, z, x, base + 1, z, "trim" if z != 23 or x % 3 else "accent")
        d.set(x, base + 2, z, "roof" if high % 1 else slab("roof"))
        if z in (19, 23):
            d.set(x, base + (3 if high % 1 else 2), z, slab("roof") if high % 1 else "roof")
    if d.get(x, base - 1, 23) is None:
        d.set(x, base - 1, 23, stairs("trim", "north", top=True))
for x in (2, 22):                                   # lamps in the piers, behind small arches
    d.box(x, 4, 22, x, 6, 23, "air")
    d.set(x, 4, 22, BULB)

# The wall behind the cords: niches for clay
d.box(5, 1, 18, 19, 1, 18, "foundation")
for x in range(5, 20):
    for y in range(3, 13):
        if y % 3 != 2 and x % 2 == 0 and not (abs(x - C) < 4 and y < 7):
            d.set(x, y, 18, "decorated_pot" if y % 3 == 0 and noise(x, y, 4) > 0.5 else slab("resin_brick") if y % 3 == 0 and noise(x, y, 4) > 0.2 else "air")
            d.set(x, y, 17, "accent")
KNOTS = ["brown_wool", "orange_terracotta", "yellow_wool", "red_terracotta", "honeycomb_block", "orange_wool", "white_terracotta", "brown_terracotta"]


def cord(x, z, top, low, salt, rope="wood_fence", glow=0.0):
    """A cord with knots. The gaps between them mean something."""
    y, gap = top, 2 + salt % 3
    d.box(x, low, z, x, top, z, rope)
    while y - gap >= low:
        y -= gap
        n = noise(x, y, z, salt)
        d.set(x, y, z, "shroomlight" if n < glow else KNOTS[int(n * 997) % len(KNOTS)])
        if n > 0.72 and y - 1 >= low:
            y -= 1
            d.set(x, y, z, d.get(x, y + 1, z))
        gap = 2 + int(noise(x, y, z, salt + 9) * 4)


ENDS = {6: 3, 7: 5, 8: 2, 9: 6, 10: 8, 11: 9, 12: 10, 13: 9, 14: 7, 15: 6, 16: 3, 17: 4, 18: 2}
for x, low in ENDS.items():
    cord(x, 21 + (1 if x % 2 else 0), math.floor(round(bow(x) * 2) / 2) - 1, low, x)
# Pictures of knots are not enough: at the ends of the yoke hang plants
for x in (0, 1, 4, 20, 23, 24):
    y = math.floor(round(bow(x) * 2) / 2) - 1
    d.set(x, y, 23, None)
    d.blocks.pop((x, y, 23), None)
    vines(d, x, y, 23, 3 + x % 4)

# ---- Inside: hall, gallery and dome
hall = area(d, lambda x, z: r_of(x, z) <= OUT and z < FRONT)
room(d, hall, 0, 13, floor=lambda x, y, z: "trim" if r_of(x, z) <= RAIL else "wood" if r_of(x, z) > WALK else "bamboo_mosaic", lining="smooth_sandstone")
for x, z in hall:
    if r_of(x, z) > RAIL:
        d.set(x, 6, z, "trim" if r_of(x, z) <= RAIL + 1 else "floor")

# ---- The shaft and its galleries
LINING = {-4: "wood", -8: "terracotta", -12: "smooth_sandstone"}
FLOOR = {-4: "floor", -8: "mud_bricks", -12: "polished_tuff"}
for f in (-4, -8, -12):
    for x, z in ring(-1, OUT):
        r = r_of(x, z)
        d.box(x, f + 1, z, x, f + 3, z, "air")
        d.set(x, f + 4, z, "air" if r <= SHAFT and f > -20 else d.get(x, f + 4, z))
        d.set(x, f, z, "air" if r <= SHAFT and f > -12 else "trim" if r <= RAIL else FLOOR[f])
    for x, z in ring(OUT, OUT + 1.4):
        d.box(x, f, z, x, f + 3, z, LINING[f])
for x, z in ring(-1, SHAFT):
    d.set(x, 0, z, "air")
for f in (6, 0, -4, -8):
    for x, z in ring(SHAFT, RAIL):
        if f != 6:
            d.set(x, f + 1, z, "wood_fence")
for x, z in ring(RAIL, RAIL + 0.95):
    if z < FRONT:
        d.set(x, 7, z, "wood_fence")

# Stairs wind down along the outer wall, a quarter of the way round on every floor
taken = {}


def spiral(f, start, turn, halves, up=False):
    """From floor f down (or up) `halves` half steps, starting at this angle; `turn` is how far, clockwise if positive."""
    cells = set()
    for x, z in ring(WALK, OUT):
        at = (a_of(x, z) - start) * (1 if turn > 0 else -1) % 360
        if at < abs(turn):
            step = int(at / abs(turn) * halves) + 1
            high = f * 2 + (step if up else -step)          # in halves, 0 being the top of layer f
            low = f * 2 if up else f * 2 - halves
            y = (high + 1) // 2
            top = max(f, f + halves // 2) if up else f
            for clear in range(y + 1, y + 4):
                if d.get(x, clear, z) and clear <= top + 3:
                    d.set(x, clear, z, "air")
            for under in range(low // 2 + 1, y):
                d.set(x, under, z, "trim")
            d.set(x, y, z, slab("trim") if high % 2 else "trim")
            cells.add((x, z))
    taken[f if not up else f + halves // 2] = cells
    return cells


for f, start, turn, halves, up in ((0, 175, 95, 8, False), (-4, 300, 95, 8, False), (-8, 60, 95, 8, False)):
    spiral(f, start, turn, halves, up)
rise = spiral(0, 25, -100, 12, True)
for f in (0, -4, -8):                               # a rail beside every stairwell, except where one steps down
    well = taken[f]
    first = {0: 175, -4: 300, -8: 60}[f]
    for x, z in ring(WALK - 0.95, WALK):
        if any((x + a, z + b) in well for a, b in STEP.values()) and 22 < (a_of(x, z) - first) % 360 < 95 and d.get(x, f + 1, z) == "air":
            d.set(x, f + 1, z, "trim_wall")
for x, z in ring(WALK - 0.95, WALK):
    if any((x + a, z + b) in rise for a, b in STEP.values()) and 0 < (25 - a_of(x, z)) % 360 < 78:
        d.set(x, 7, z, "wood_fence")


def shelved(f, block, high=3, skip=()):
    """Shelves let into the outer wall, except behind the stairs and in the gaps."""
    for x, z in ring(OUT, OUT + 1.0):
        if f >= 0 and z >= FRONT:
            continue
        a = a_of(x, z)
        below = any((x + p, z + q) in taken.get(f, ()) or (x + p, z + q) in taken.get(f + 4, ()) for p, q in STEP.values())
        if below or any((a - s) % 360 < w for s, w in skip):
            continue
        for up in range(1, high + 1):
            d.set(x, f + up, z, block(x, f + up, z, outward((a + 180) % 360)))


def books(x, y, z, to):
    n = noise(x, y, z, 2)
    if int(a_of(x, z) / 9) % 4 == 0:
        return "wood_log[axis=y]"
    return "bookshelf" if n < 0.6 else f"chiseled_bookshelf[facing={to},slot_0_occupied=true,slot_1_occupied={str(n > 0.7).lower()},slot_2_occupied=true,slot_3_occupied={str(n > 0.8).lower()},slot_4_occupied=true,slot_5_occupied=false]"


def clay(x, y, z, to):
    n = noise(x, y, z, 3)
    if int(a_of(x, z) / 9) % 4 == 0:
        return "mud_bricks"
    return "decorated_pot" if n < 0.3 else "chiseled_sandstone" if n < 0.45 else slab("resin_brick") if n < 0.55 else slab("mud_brick") if n < 0.75 else "chiseled_red_sandstone" if n < 0.85 else "cut_sandstone"


shelved(-4, books)
shelved(-8, clay)
for f, count in ((-4, 8), (-8, 8), (-12, 6)):       # lamps in the ceiling of every gallery
    for i in range(count):
        x, z = spot(i * 360 / count + 20, 6.2)
        d.set(x, f + 4, z, BULB)


def stack(f, angle, block, long=1):
    """A bookcase that stands out from the wall like a spoke."""
    for r in (8.2, 9.2):
        x, z = spot(angle, r)
        for up in (1, 2, 3):
            d.set(x, f + up, z, block(x, f + up, z, outward((angle + 90) % 360)))


for angle in (50, 72, 95, 118, 140):
    stack(-4, angle, books)
for angle in (185, 208, 230, 252, 275):
    stack(-8, angle, clay)

# Books: a nest to read in, with a candle that still burns
x, z = spot(168, 8.6)
d.set(x, -3, z, "orange_carpet")
d.set(x, -3, z + 1, "brown_wool")
d.set(x, -3, z - 1, "candle[candles=3,lit=true]")
x, z = spot(28, 8.4)
d.set(x, -3, z, "lectern[facing=west,has_book=true]")
d.loot(*[(p, -3, q) for p, q in [spot(106, 9)]][0], "records", "north")
# Clay: the place where they were pressed and fired
for angle, block in ((290, "crafting_table"), (300, "clay"), (310, "clay"), (322, "blast_furnace[facing=south,lit=true]")):
    x, z = spot(angle, 8.9)
    d.set(x, -7, z, block)
x, z = spot(300, 8.9)
d.set(x, -6, z, slab("resin_brick"))
x, z = spot(310, 8.9)
d.set(x, -6, z, "wood_button[face=floor]")
x, z = spot(303, 7.4)
d.set(x, -7, z, stairs("wood", "south"))
x, z = spot(20, 9)
d.life(x, -7, z, "copper_golem")
x, z = spot(340, 9)
d.loot(x, -7, z, "records", "west")

# ---- The floor of the deepest room. Rings within rings, and not a crack in it
for x, z in ring(-1, OUT):
    r = r_of(x, z)
    if r <= 7.2:
        d.set(x, -13, z, "polished_deepslate")
        way = x == C or z == CZ
        water = 1.5 < r <= 2.45 or 3.5 < r <= 4.45 or 5.75 < r <= 6.75
        d.set(x, -12, z, "polished_diorite" if water and way else "water" if water else "white_terracotta" if r <= 1.5 else "black_terracotta" if r <= 3.5 else "red_terracotta" if r <= 5.75 else "white_terracotta")
        if not water and not way and 1.5 < r <= 5.75 and noise(x, 0, z, 6) < 0.62:
            n = noise(x, 1, z, 6)
            d.set(x, -11, z, "polished_blackstone_button[face=floor]" if n < 0.3 else "stone_button[face=floor]" if n < 0.55 else "wood_button[face=floor]" if n < 0.75 else "white_candle[candles=1,lit=true]" if n < 0.86 else slab("smooth_quartz") if n < 0.9 else "red_candle[candles=1,lit=true]")
d.set(C, -11, CZ, "end_rod[facing=up]")
for angle in (0, 180, 270, 325, 215):               # benches around it, and mats
    x, z = spot(angle, 9)
    d.set(x, -11, z, stairs("trim", outward(angle)))
x, z = spot(270, 8)
d.set(x, -11, z, "brown_carpet")
x, z = spot(290, 9)
d.set(x, -11, z, "orange_candle[candles=2,lit=true]")
d.set(x - 1, -11, z, "decorated_pot")
x, z = spot(20, 9)
d.set(x, -11, z, "bamboo_shelf[facing=west]")

# ---- The great bundle of cords that hangs down the whole shaft
d.box(C, 9, CZ, C, 24, CZ, "waxed_copper_chain[axis=y]")
d.set(C, 25, CZ, "waxed_copper_block")
d.set(C, 24, CZ, BULB)
for x, z in ring(-1, 3.6):
    if r_of(x, z) > 2.5 or x == C or z == CZ:
        d.set(x, 9, z, "waxed_cut_copper")
for i, (a, b, low) in enumerate(((0, -3, -7), (2, -2, -3), (3, 1, 2), (1, 3, -5), (-2, 2, 4), (-3, -1, -8), (-1, 0, -6), (1, 1, 0))):
    cord(C + a, CZ + b, 8, low, 30 + i, rope="waxed_copper_chain[axis=y]", glow=0.14)
    d.set(C + a, 9, CZ + b, "waxed_cut_copper")
d.set(C, 9, CZ, "waxed_copper_block")

for x in range(5, 20):                              # that wall is thin, and its lining would show
    for y in range(1, 14):
        if d.get(x, y, FRONT) == "smooth_sandstone":
            d.set(x, y, FRONT, "wall")
# ---- The way in, with the stone that shuts it
for z in (FRONT,):
    for x in range(8, 17):
        for y in range(1, 8):
            far = math.hypot(x - C, y - 2.4)
            if y == 1 and abs(x - C) <= 2 or far <= 2.4 and y > 0:
                d.set(x, y, z, "air")
            elif far <= 3.6:
                d.set(x, y, z, "trim")
for x in range(9, 16):
    d.set(x, 0, FRONT, "trim")
rolling_stone(d, 8, 3, 17)
d.box(6, 0, 17, 14, 0, 17, "waxed_cut_copper")
# Hall: a desk with an index of cords, and coats
d.box(17, 1, 14, 17, 1, 15, "wood")
d.set(17, 2, 14, "lantern")
d.set(17, 2, 15, "wood_pressure_plate")
d.set(18, 1, 15, stairs("wood", "east"))
for angle in (150, 163):
    x, z = spot(angle, 9)
    d.set(x, 1, z, "wood_shelf[facing=east]")
    d.set(x, 2, z, "wood_shelf[facing=east]")

# ---- Pictures on the upper floor: what the older ones still knew
ART = {"o": "orange_terracotta", "y": "yellow_terracotta", "b": "light_blue_terracotta", "g": "green_terracotta", "w": "white_terracotta", "r": "red_terracotta", "n": "brown_terracotta", "k": "black_terracotta"}
PICTURES = {270: ("bbyyb", "bbyyb", "gbbbg", "ggggg"), 180: ("bbbbb", "bwbbb", "bnnnb", "bbbbb"), 0: ("kkkkk", "kowok", "korok", "kkkkk")}
for angle, rows in PICTURES.items():
    side = outward(angle)
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            off = j - 2
            x, z = {"north": (C + off, 0), "west": (2 - 1, CZ - off), "east": (23 - 0, CZ + off)}[side]
            for depth in range(0, 3):
                dx, dz = SIDES[side]
                p, q = x - dx * depth, z - dz * depth
                if d.get(p, 10 - i, q) not in (None, "air") and d.get(p - dx, 10 - i, q - dz) in (None, "air"):
                    d.set(p, 10 - i, q, ART[c])
d.set(5, 7, 11, stairs("wood", "west"))
d.set(6, 7, 14, "lectern[facing=north,has_book=true]")
d.set(12, 7, 17, stairs("wood", "south"))
d.set(11, 7, 17, "yellow_carpet")
d.set(13, 7, 17, "wood_fence")
d.set(13, 8, 17, "orange_candle[candles=2,lit=true]")
d.set(8, 7, 3, "wood_fence")                        # somebody was painting a new one
d.set(8, 8, 3, "white_wool")
d.set(7, 7, 4, stairs("wood", "south"))
for angle in (100, 130, 160, 190, 220, 250):
    x, z = spot(angle, 9.2)
    if z < FRONT and d.get(x, 12, z):
        d.set(x, 12, z, BULB)
for angle in (180, 215, 325, 0, 145, 35):
    x, z = spot(angle, 10.2)
    if z < FRONT:
        d.set(x, 4, z, BULB)

# ---- A room that is not on the way to anything: behind a hanging cloth on the lowest floor
room(d, rounded(1, 19, 5, 23), -12, 3, floor="wood", lining="brown_terracotta", ceiling="wood")
for i in range(6):
    x, z = round(8 - i * 0.7), round(17.5 + i * 0.45)
for x, z in ((6, 17), (5, 17), (5, 18), (4, 18)):
    d.box(x, -11, z, x, -10, z, "air")
    d.set(x, -12, z, "wood")
    if d.get(x, -9, z) is None:
        d.set(x, -9, z, "wood")
d.set(5, -11, 18, "brown_banner[rotation=14]")
d.loot(1, -11, 21, "vault", "east")
d.set(3, -9, 21, "lantern[hanging=true]")
d.set(4, -11, 23, "bookshelf")
d.set(3, -11, 23, "bookshelf")
d.set(4, -10, 23, "decorated_pot")
d.set(2, -11, 19, "brown_carpet")
d.set(3, -11, 19, "brown_carpet")
d.set(5, -11, 21, "wood_shelf[facing=west]")
# The second way out: a ladder up into the western pier, and a cloth among the cords
d.box(1, -11, 20, 1, -1, 20, "ladder[facing=east]")
d.set(1, 0, 20, "wood_trapdoor[facing=east,half=top,open=false]")
room(d, rect(1, 18, 3, 20), 0, 3, floor=lambda x, y, z: None if (x, z) == (1, 20) else "floor")
d.set(3, 3, 18, "lantern[hanging=true]")
d.set(1, 1, 18, "decorated_pot")
d.box(4, 1, 19, 5, 2, 19, "air")
d.box(4, 0, 19, 5, 0, 19, "floor")
d.set(5, 1, 19, "brown_banner[rotation=12]")

# ---- Forecourt
garden(d, rect(7, 19, 8, 20) | rect(16, 19, 17, 20) | rect(0, 23, 4, 24) | rect(20, 23, 24, 24), 0, 8)
d.box(10, 0, 19, 14, 0, 24, "paving_2")
for x in (6, 18):
    d.set(x, 1, 24, "decorated_pot")
for x1 in (7, 15):
    for x in range(x1, x1 + 3):
        d.set(x, 1, 24, stairs("trim", "south"))
d.save()
