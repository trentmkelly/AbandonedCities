import math
from greathouse import *

# A house like an egg in a nest, whose windows are eyes about to fall shut. Children were born in it, and whoever was ill could lie here in a bed that rocks.
S = 21
d = Design("sleepers", "House of sleepers", type="great", size=S, world="hidden")
C, CZ = 10, 8.6
HIGH = 22


def egg(x, y, z, grow=0.0):
    v = max(0.0, (y - 6) / (HIGH - 5.5 + grow))
    return (abs(x - C) / (10.4 + grow)) ** 2.15 + (abs(z - CZ) / (9.7 + grow)) ** 2.15 + v ** 2.3


d.box(0, 0, 0, 20, 0, 20, "paving")
for x in range(S):
    for z in range(S):
        for y in range(1, HIGH + 2):
            if egg(x, y, z) <= 1:
                d.set(x, y, z, "foundation" if y == 1 else "wall")
            elif z < 8 and y < 20 and z < 7 - 0.25 * y + 2 * noise(x // 3, y // 3, 1) + (abs(x - C) / 10) ** 4 * 4:
                d.set(x, y, z, "cobbles")
            if egg(x, y, z) <= 1 and y >= 18:
                d.set(x, y, z, "roof")


def inner(y, thick=1.75):
    """The cells inside the wall on this layer."""
    return area(d, lambda x, z: egg(x, y, z, -thick) <= 1)


# ---- Three floors around an open middle, under a roof of leaves
FLOORS = (0, 6, 12)
LINE = {0: "white_terracotta", 6: "yellow_terracotta", 12: "orange_terracotta"}
for y in range(1, HIGH):
    cells = inner(y)
    for x, z in cells:
        d.set(x, y, z, "air")
    for x, z in around(cells):
        if d.get(x, y, z) in ("wall", "accent", "foundation", "roof", "cobbles"):
            if all(d.get(x + a, y, z + b) is not None for a, b in STEP.values()):
                d.set(x, y, z, "smooth_sandstone" if y not in (3, 9, 15) else "pink_terracotta" if y == 3 else "yellow_terracotta")
r_of = lambda x, z: math.hypot(x - C, z - 9)
for x, z in inner(1):
    r = r_of(x, z)
    d.set(x, 0, z, "grass" if r <= 3.4 else "trim" if r <= 4.4 else "floor")
for f in (6, 12):
    for x, z in inner(f):
        r = r_of(x, z)
        if r > 3.4:
            d.set(x, f, z, "trim" if r <= 4.4 else "wood" if r < 6.4 else "floor")
            if r <= 4.4:
                d.set(x, f + 1, z, "wood_fence")

s1 = spiral(d, C, 9, 6.3, 9.2, 0, 12, 165, 95, block="trim")
s2 = spiral(d, C, 9, 6.0, 8.9, 6, 12, 350, -92, block="trim")

# Leaves under the dome, with small lights and plants hanging out of them
for x in range(S):
    for z in range(S):
        for y in range(17, HIGH):
            if d.get(x, y, z) == "air":
                deep = egg(x, y, z, -1.75)
                if deep > 0.72 + 0.15 * noise(x, y, z, 5) or y >= HIGH - 3:
                    n = noise(x, y, z, 8)
                    d.set(x, y, z, "shroomlight" if n < 0.045 else "flowering_azalea_leaves[persistent=true]" if n < 0.35 else "azalea_leaves[persistent=true]")
for x in range(S):
    for z in range(S):
        for y in range(16, HIGH):
            if d.get(x, y, z) == "air" and "leaves" in (d.get(x, y + 1, z) or "") and y > 14:
                n = noise(x, 1, z, 3)
                if n < 0.12:
                    vines(d, x, y, z, 1 + int(n * 17))
                elif n < 0.2:
                    d.set(x, y, z, "spore_blossom")
                elif n < 0.3:
                    d.set(x, y, z, "hanging_roots")


# ---- Windows like closed eyes: a lid of copper, and under it a crescent of warm light
def face(x, y):
    return max([z for z in range(9, S) if d.get(x, y, z) in ("wall", "accent", "roof", "foundation", "smooth_sandstone", "pink_terracotta", "yellow_terracotta")] or [0])


BIG = ("..LLL..", ".LLLLL.", "gLLLLLg", "ggLLLgg", ".ggggg.")
SMALL = (".LLL.", "LLLLL", "gLLLg", ".ggg.")


def eye(cx, top, rows):
    wide = len(rows[0])
    fronts = {(j, i): face(cx - wide // 2 + j, top - i) for i in range(len(rows)) for j in range(wide)}
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            x, y, z = cx - wide // 2 + j, top - i, fronts[j, i]
            if c == "." or not z:
                continue
            if c == "g":
                d.set(x, y, z, "orange_stained_glass" if row[max(0, j - 1)] != "L" and row[min(wide - 1, j + 1)] != "L" or i == len(rows) - 1 else "yellow_stained_glass")
                if d.get(x, y, z - 1) not in (None, "air"):
                    d.set(x, y, z - 1, BULB)
                continue
            d.set(x, y, z, "roof")
            out = z + 1
            high = i == 0 or rows[i - 1][j] != "L"
            low = rows[i + 1][j] != "L"
            side = j in (0, wide - 1) or row[j - 1] != "L" or row[j + 1] != "L"
            if high or side and not low:
                d.set(x, y, out, stairs("roof", "north") if high else "roof" if wide > 5 else None)
            elif low:
                d.set(x, y, out, stairs("roof", "north", top=True) if side else "roof")
            else:
                d.set(x, y, out, "roof")


for cx, top, rows in ((10, 11, BIG), (4, 10, SMALL), (16, 10, SMALL), (6, 17, SMALL), (14, 17, SMALL), (4, 4, SMALL), (16, 4, SMALL)):
    eye(cx, top, rows)

# ---- The way in: a round door under a brow of leaves
for z in range(15, 20):
    for x in range(6, 15):
        for y in range(1, 7):
            far = math.hypot(x - C, y - 2.3)
            if far <= 1.95 or y == 1 and abs(x - C) <= 1:
                d.set(x, y, z, "air")
            elif far <= 3.0 and z >= 17:
                d.set(x, y, z, "trim" if z < 19 else "roof" if y > 3 else None)
for z in range(15, 21):
    d.box(C - 1, 0, z, C + 1, 0, z, "paving_2")
for x, y in ((8, 5), (9, 6), (10, 6), (11, 6), (12, 5), (7, 4), (13, 4)):
    if d.get(x, y, 19 if y > 4 else 18) in (None, "air"):
        d.set(x, y, 19 if y > 4 else 18, "flowering_azalea_leaves[persistent=true]" if x % 2 else "azalea_leaves[persistent=true]")
d.set(8, 2, 18, BULB)
d.set(12, 2, 18, BULB)

# ---- The middle: a little tree in a court of moss, and a pond with a boat for one
d.tree(C, 1, 8, height=5, radius=2.2, leaves="flowering_azalea_leaves", trunk="wood_log[axis=y]")
for x, z in ((9, 11), (10, 11), (9, 10)):
    d.set(x, 0, z, "water")
    d.set(x, -1, z, "smooth_sandstone")
    for p, q in STEP.values():
        if (x + p, z + q) not in ((9, 11), (10, 11), (9, 10)) and d.get(x + p, 0, z + q) == "grass":
            d.set(x + p, 0, z + q, "moss_block")
d.set(9, 1, 11, "lily_pad")
for x, z in ((8, 8), (12, 9), (11, 7), (8, 10), (12, 8), (9, 6)):
    if d.get(x, 1, z) in (None, "air"):
        d.set(x, 1, z, plants(x, 0, z, 9) or "torchflower")
d.set(11, 1, 11, slab("wood"))
d.set(12, 1, 10, slab("wood"))


# ---- Beds
def swing(x, y, z, facing, colour, chain=3, empty=False):
    """A bed that hangs from the ceiling. Its foot is at x, y, z."""
    dx, dz = SIDES[facing]
    for i in (0, 1):
        d.set(x + dx * i, y, z + dz * i, slab("wood", top=True))
    d.bed(x, y + 1, z, facing, colour)
    side = RIGHT[facing]
    sx, sz = SIDES[side]
    for i, s in ((-1, 0), (2, 0)):
        px, pz = x + dx * i, z + dz * i
        if d.get(px, y, pz) == "air":
            d.set(px, y, pz, slab("wood", top=True))
            up = y + 1
            while d.get(px, up, pz) == "air" and up < y + 12:
                d.set(px, up, pz, "waxed_copper_chain[axis=y]")
                up += 1


def cot(x, y, z, facing, colour):
    d.bed(x, y, z, facing, colour)


# Middle floor: the ward
F = 7
for x, z, facing, colour in ((4, 14, "west", "orange"), (15, 14, "east", "yellow"), (11, 16, "west", "brown")):
    if d.get(x, F, z) == "air" and d.get(x + SIDES[facing][0], F, z + SIDES[facing][1]) == "air":
        d.bed(x, F, z, facing, colour)
swing(4, F, 6, "north", "yellow")
swing(16, F, 11, "north", "orange") if d.get(16, F, 11) == "air" and d.get(16, F, 10) == "air" else None
swing(10, F, 2, "west", "white")
swing(14, F, 3, "west", "pink") if d.get(14, F, 3) == "air" else None
d.set(12, F, 2, "wood_fence") if d.get(12, F, 2) == "air" else None
for x, z, block in ((8, 16, "wood_shelf[facing=north]"), (6, 15, "wood"), (13, 15, "wood")):
    if d.get(x, F, z) == "air":
        d.set(x, F, z, block)
        if block == "wood":
            d.set(x, F + 1, z, "potted_torchflower" if x < 10 else "candle[candles=2,lit=true]")

# Top floor: the quietest one. Beds hang between the leaves
F = 13
swing(9, F, 15, "east", "white")
swing(4, F, 9, "north", "light_gray") if d.get(4, F, 9) == "air" else None
swing(5, F, 13, "west", "orange") if False else None
for x, z in ((16, 11), (16, 12)):
    if d.get(x, F, z) == "air":
        d.set(x, F, z, "wood")
d.set(16, F + 1, 11, "lantern")
d.set(16, F + 1, 12, "white_carpet")
seat(d, 15, F, 12, "east")
d.life(6, F, 12, "copper_golem")
d.set(6, F, 6, "wood_fence") if d.get(6, F, 6) == "air" else None

# ---- Ground floor. In the west the nursery
d.box(6, 1, 13, 6, 3, 16, "white_terracotta") if False else None
rug = rect(3, 11, 6, 14)
for x, z in rug:
    if d.get(x, 0, z) == "floor":
        d.set(x, 0, z, "yellow_wool" if (x + z) % 2 else "orange_wool")
for x, z, colour in ((3, 12, "pink"), (3, 14, "lime")):  # cradles
    if d.get(x, 1, z) == "air":
        d.set(x, 1, z, stairs("wood", "west"))
        if d.get(x + 1, 1, z) == "air":
            d.set(x + 1, 1, z, stairs("wood", "east"))
        for p in (x, x + 1):
            pass
d.set(5, 1, 11, "red_wool")                         # bricks to build with, and a horse
d.set(6, 1, 11, "yellow_wool")
d.set(5, 2, 11, "light_blue_wool")
d.set(6, 1, 13, "brown_wool")
d.set(6, 2, 13, "wood_button[face=floor,facing=east]")
d.set(5, 1, 15, "orange_carpet")
d.set(7, 1, 14, "bell[attachment=floor,facing=north]") if d.get(7, 1, 14) == "air" else None
d.life(7, 1, 12, "copper_golem")

# In the east herbs, bandages, and somewhere to sit while it is being done
for x, z, block in ((17, 9, "wood"), (17, 10, "wood"), (17, 8, "wood"), (17, 11, "composter")):
    if d.get(x, 1, z) == "air":
        d.set(x, 1, z, block)
d.set(17, 2, 9, "brewing_stand")
d.set(17, 2, 8, "potted_fern")
d.set(17, 2, 10, "white_wool")
d.set(16, 1, 12, slab("wood", top=True))
d.set(15, 1, 13, slab("wood", top=True)) if d.get(15, 1, 13) == "air" else None
d.set(15, 2, 13, "white_carpet") if d.get(15, 1, 13) != "air" else None
d.set(14, 1, 11, "water_cauldron[level=2]") if d.get(14, 1, 11) == "air" else None
d.loot(16, 1, 13, "home", "west") if d.get(16, 1, 13) == "air" else None

# In the north the kitchen that made soup for everybody
for x in range(7, 14):
    if d.get(x, 1, 1) == "air" or d.get(x, 1, 2) == "air":
        z = 1 if d.get(x, 1, 1) == "air" else 2
        d.set(x, 1, z, "wood" if x in (7, 8, 13) else "smoker[facing=south,lit=true]" if x in (9, 11) else "bricks")
        if x in (9, 11):
            d.set(x, 2, z, "water_cauldron[level=3]")
        if x == 10:
            d.set(x, 1, z, "campfire[lit=true,facing=south]")
            d.set(x, 3, z, "cauldron")
            d.set(x, 4, z, "waxed_copper_chain[axis=y]")
            d.set(x, 5, z, "waxed_copper_chain[axis=y]")
        if x == 7:
            d.set(x, 2, z, "cake[bites=2]")
        if x == 13:
            d.set(x, 2, z, "potted_red_mushroom")
        if x == 8:
            d.set(x, 2, z, "wood_pressure_plate")
for x in (8, 9, 10, 11):                            # bowls, set out on the counter
    d.set(x, 1, 4, slab("wood", top=True))
    d.set(x, 2, 4, ["brown_carpet", "stone_pressure_plate", "stone_pressure_plate", "stone_pressure_plate"][x - 8] if x != 10 else "orange_candle[candles=1,lit=true]")
d.loot(14, 1, 3, "pantry", "south") if d.get(14, 1, 3) == "air" else None
for x, y, z in ((6, 4, 4), (14, 4, 4), (4, 4, 11), (16, 4, 9)):
    if d.get(x, y + 1, z) == "air":
        lamp(d, x, y, z, 1)

# ---- A cupboard with no back: behind the shelves somebody could hide for a while
hide = rect(17, 1, 19, 3)
room(d, hide, 0, 3, floor="wood", lining="brown_terracotta", ceiling="wood")
for x, z in ((16, 4), (16, 3), (15, 4)):
    if d.get(x, 1, z) != "air":
        d.box(x, 1, z, x, 2, z, "air")
        d.set(x, 0, z, "wood")
d.set(16, 1, 3, "wood_shelf[facing=west]")
d.set(16, 2, 3, "wood_shelf[facing=west]")
d.bed(18, 1, 1, "east", "brown")
d.loot(19, 1, 3, "vault", "west")
d.set(17, 1, 1, "candle[candles=1,lit=true]")

# ---- A garden for those who were getting better
yard = {(x, z) for x in range(S) for z in range(11, S) if d.get(x, 1, z) is None and abs(x - C) > 1}
path = {(x, z) for x, z in yard if z == 19 and 3 <= x <= 17 or x in (3, 17) and z in (18, 19)}
garden(d, yard - path, 0, 12)
for x, z in path:
    d.set(x, 0, z, "road")
for x in (1, 19):                                   # a bench that swings between two posts
    d.set(x, 1, 18, "wood_fence") if False else None
d.box(18, 1, 20, 18, 3, 20, "wood_fence")
d.box(15, 1, 20, 15, 3, 20, "wood_fence")
d.box(15, 4, 20, 18, 4, 20, slab("wood"))
for x in (16, 17):
    d.set(x, 1, 20, slab("wood", top=True))
    d.set(x, 2, 20, "waxed_copper_chain[axis=y]")
    d.set(x, 3, 20, "waxed_copper_chain[axis=y]")
d.set(2, 1, 19, "trim")                             # a bath for birds
d.set(2, 2, 19, "water_cauldron[level=3]")
d.set(4, 1, 20, "beehive[facing=north,honey_level=4]")
for x, z in ((0, 15), (20, 15)):
    d.tree(x, 1, z, height=4, radius=1.8, leaves="azalea_leaves", trunk="wood_log[axis=y]")
overgrow(d, 4, 20, 9, 4)
# The nest: leaves and roots over the crown of the egg
for x in range(S):
    for z in range(S):
        ys = [y for y in range(10, HIGH + 2) if d.get(x, y, z) not in (None, "air")]
        if ys and max(ys) >= 18 and noise(x // 2, 0, z // 2, 6) < 0.45:
            d.set(x, max(ys) + 1, z, "azalea_leaves[persistent=true]" if noise(x, 0, z) < 0.7 else "flowering_azalea_leaves[persistent=true]")
d.save()
