"""The world's largest teapot: a tea room in the belly of a blue and white pot, standing on its own saucer.

Ground: door, two tables, counter and the stove whose pipe leaves through the spout. Upstairs (layer 5): the owner lived
here, under the lid, with a ladder to the seat beside its knob and a secret in the root of the spout. Outside a cup to sit in, sugar cubes, one
of which is the dog's, a copper spoon as tall as a house, and a board with a hole for your face.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, SIDES

d = Design("roadside_giant_2", "World's largest teapot", type="roadside_giant", world="town", entrance=11)
S = d.size
CX, CZ = 11, 10
WHITE, BLUE, PALE, SUGAR, COPPER = "smooth_quartz", "blue_concrete", "light_blue_concrete", "snow_block", "waxed_copper_block"
UP, LID = 5, 12                      # floor of the bedroom, top of the lid


def far(x, z):
    return math.hypot(x - CX, z - CZ)


# ---------------------------------------------------------------- the ground and the saucer

for x in range(S):
    for z in range(S):
        r = far(x, z)
        if r <= 9.6:
            d.set(x, 0, z, "blue_terracotta" if 7.4 < r <= 8.4 else "paving")
            if r > 8.7:
                d.set(x, 1, z, slab("smooth_quartz"))
        elif z > 17 and x > 7:
            d.set(x, 0, z, "gravel" if d.random.random() < 0.85 else "coarse_dirt")
        else:
            d.set(x, 0, z, "grass")
            if d.random.random() < 0.25:
                d.set(x, 1, z, "short_grass")
d.clear(9, 1, 17, 13, 1, S - 1)
d.box(10, 0, 16, 12, 0, S - 1, "paving")

# ---------------------------------------------------------------- the pot

BODY = {1: 5.4, 2: 6.35, 3: 7.05, 4: 7.3, 5: 7.3, 6: 7.3, 7: 7.05, 8: 6.35, 9: 5.4, 10: 5.4, 11: 4.75, 12: 3.7}


def full(x, y, z):
    return y in BODY and far(x, z) <= BODY[y] or y == 0


FLOWER = ["..B..", ".BLB.", "BLYLB", ".BLB.", "..B.."]
LETTERS = {"B": BLUE, "L": PALE, "Y": "yellow_terracotta"}


def glaze(x, y, z):
    """The painting on the pot: a blue foot, a blue shoulder, and flowers between the windows."""
    if y in (1, 8, 10):
        return BLUE
    for turn in (45, -45, 135, -135):
        a = math.radians(turn)
        u, v = round((x - CX) * math.cos(a) - (z - CZ) * math.sin(a)), 5 - y
        if (x - CX) * math.sin(a) + (z - CZ) * math.cos(a) > 0 and abs(u) <= 2 and abs(v) <= 2 and FLOWER[v + 2][u + 2] != ".":
            return LETTERS[FLOWER[v + 2][u + 2]]
    return WHITE


shell = {}
for y in BODY:
    for x in range(S):
        for z in range(S):
            if full(x, y, z):
                beside = [(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)]
                if any(not full(*at) for at in beside):
                    shell[x, y, z] = glaze(x, y, z)
inside = {(x, y, z) for y in BODY for x in range(S) for z in range(S) if full(x, y, z)} - set(shell)


def tube(path, r1, r2, block):
    """A thick curved line through these points, r1 wide at its start and r2 at its end."""
    for n in range(len(path) - 1):
        for t in range(12):
            part = (n + t / 12) / (len(path) - 1)
            px, py = (path[n][i] + (path[n + 1][i] - path[n][i]) * t / 12 for i in (0, 1))
            r = r1 + (r2 - r1) * part
            for x in range(int(px - 3), int(px + 4)):
                for y in range(int(py - 3), int(py + 4)):
                    for z in range(CZ - 3, CZ + 4):
                        if 0 <= x < S and y > 0 and math.dist((x, y, z), (px, py, CZ)) <= r and (x, y, z) not in inside:
                            d.set(x, y, z, block)


tube([(17, 4), (18.5, 5), (19.8, 6.6), (20.6, 8.6), (21.4, 10.6), (22, 12)], 2.1, 1.15, WHITE)
for x in range(20, S):
    for z in range(CZ - 2, CZ + 3):
        for y in (12, 13):
            if d.get(x, y, z) == WHITE:
                d.set(x, y, z, BLUE)
HANDLE = [(4 - 3.1 * math.sin(math.radians(a)), 6 + 3.6 * math.cos(math.radians(a))) for a in range(0, 181, 15)]
tube(HANDLE, 1.3, 1.3, BLUE)
for at, block in shell.items():
    d.set(*at, block)

# the knob of the lid
d.box(CX, 13, CZ, CX, 13, CZ, BLUE)
d.box(CX - 1, 14, CZ - 1, CX + 1, 15, CZ + 1, BLUE)
d.set(CX, 16, CZ, slab("smooth_quartz"))

# steam, of painted tin, on the pipe of the stove
d.box(22, 13, CZ, 22, 15, CZ, "polished_deepslate_wall")
for x, y, z, r in ((22, 16, 10, 1.05), (21, 18, 10, 1.5), (19.5, 20.7, 10, 2.2)):
    for a in range(int(x - 3), min(S, int(x + 4))):
        for b in range(int(y - 3), int(y + 4)):
            for c in range(int(z - 3), int(z + 4)):
                if math.dist((a, b, c), (x, y, z)) <= r:
                    d.set(a, b, c, "white_wool")

# ---------------------------------------------------------------- floors and stairs

for x in range(S):
    for z in range(S):
        if far(x, z) < 5:
            d.set(x, 0, z, "white_terracotta" if (x + z) % 2 else "light_blue_terracotta")
        if (x, UP, z) in inside:
            d.set(x, UP, z, "floor")
d.flight(9, 1, 6, "east", UP, under=None)
for x in range(9, 13):
    d.set(x, UP + 1, 7, "wood_fence")
d.set(8, UP + 1, 7, "wood_fence"), d.set(8, UP + 1, 6, "wood_fence")

# ---------------------------------------------------------------- door and windows

for y in (1, 2, 3):
    d.clear(10, y, 14, 12, y, 18)
for z in (15, 16, 17):
    for y in (1, 2, 3):
        d.set(10, y, z, BLUE), d.set(12, y, z, BLUE)
    d.set(11, 3, z, BLUE)
d.set(11, 3, 17, "yellow_terracotta")
d.box(10, 4, 18, 12, 4, 18, slab("smooth_quartz"))
d.set(11, 4, 17, WHITE), d.set(10, 4, 17, WHITE), d.set(12, 4, 17, WHITE)
d.door(11, 1, 15, "north", hinge="left")
for x in (9, 13):
    d.set(x, 1, 18, "wood_leaves[persistent=true]"), d.set(x, 0, 18, "grass")


def porthole(angle, y, wide=1, frame=True):
    """A round window: glass where the shell is, in a blue frame."""
    for (x, h, z) in shell:
        u = math.radians((math.degrees(math.atan2(x - CX, z - CZ)) - angle + 180) % 360 - 180) * BODY[h]
        if h in (y, y + 1) and abs(u) <= wide:
            d.set(x, h, z, "light_blue_stained_glass")
        elif frame and y - 1 <= h <= y + 1 and abs(u) <= wide + 1.05:
            d.set(x, h, z, BLUE)


porthole(0, 6, 1.6), porthole(180, 6, 1.6)
porthole(-90, 2, 0.8, False)
porthole(-37, 2, 0.8, False), porthole(37, 2, 0.8, False)
d.door(11, 1, 15, "north", hinge="left")

# ---------------------------------------------------------------- the tea room

for z in (9, 10, 11):
    d.set(13, 1, z, slab("smooth_quartz", top=True))
d.set(13, 1, 8, "barrel[facing=up]")
d.set(13, 2, 9, "cake[bites=3]"), d.set(13, 2, 11, "flower_pot"), d.set(13, 2, 8, "potted_azure_bluet")
d.set(15, 1, 10, "smoker[facing=west]"), d.set(15, 2, 10, "decorated_pot[facing=west]")
d.set(15, 1, 9, "furnace[facing=west]")
for y in (2, 3):
    d.set(15, y, 9, "polished_deepslate_wall")
d.box(15, 4, 9, 16, 4, 9, "polished_deepslate"), d.set(16, 4, 10, "polished_deepslate"), d.set(17, 4, 10, "polished_deepslate")
d.set(15, 1, 11, "water_cauldron[level=1]")
d.loot(14, 1, 7, "kitchen", "south")
for x, z, sides in ((8, 10, ("north", "south")), (9, 13, ("west",))):
    d.set(x, 1, z, "wood_fence"), d.set(x, 2, z, "white_carpet")
    for side in sides:
        d.set(x + SIDES[side][0], 1, z + SIDES[side][1], stairs("wood", side))
d.set(7, 1, 10, slab("wood"))
d.set(11, 4, 10, "iron_chain[axis=y]"), d.set(11, 3, 10, "redstone_lamp")
d.set(12, 1, 6, "barrel[facing=south]"), d.set(13, 1, 6, "barrel[facing=south]"), d.set(13, 2, 6, "decorated_pot[facing=south]")
d.set(13, 1, 13, "decorated_pot[facing=west]")
# sixty years of other people's teapots, on a shelf round the wall
for (x, y, z) in sorted(inside):
    if y == 4 and (x, 4, z) in inside and any((x + a, 4, z + b) in shell for a, b in SIDES.values()) and x < 9 and z > 6 and abs(z - 10) > 1:
        d.set(x, 3, z, slab("wood", top=True)) if d.get(x, 3, z) is None else None
        d.set(x, 4, z, d.random.choice(["flower_pot", "decorated_pot[facing=east]", "potted_cornflower", "white_candle[candles=2]"]))

# ---------------------------------------------------------------- the owner's room

for x in range(S):
    for z in range(S):
        if far(x, z) < 3.2:
            d.set(x, UP + 1, z, "blue_carpet" if far(x, z) > 2.3 else "white_carpet")
F = UP + 1
d.bed(6, F, 12, "north", "light_blue")
d.set(6, F, 13, "barrel[facing=up]")
d.set(6, F + 1, 13, "white_candle[candles=2]")
d.set(7, F, 14, "bookshelf"), d.set(7, F + 1, 14, "bookshelf"), d.set(8, F, 14, "bookshelf"), d.set(8, F + 1, 14, "potted_fern")
d.set(10, F, 15, stairs("wood", "west")), d.set(12, F, 15, stairs("wood", "east")), d.set(11, F, 15, "wood_fence"), d.set(11, F + 1, 15, "flower_pot")
d.set(15, F, 13, "crafting_table"), d.set(15, F, 12, stairs("wood", "east")), d.set(16, F, 11, "jukebox")
d.loot(16, F, 9, "home", "west")
d.set(15, F, 8, "loom[facing=west]"), d.set(14, F, 14, "decorated_pot[facing=north]")
d.set(5, F, 9, "chiseled_bookshelf[facing=east]"), d.set(5, F, 8, "bookshelf"), d.set(5, F + 1, 9, "decorated_pot[facing=east]")
# tea for three, still laid
d.set(12, F, 10, slab("wood", top=True)), d.set(12, F, 11, slab("wood", top=True)), d.set(12, F + 1, 10, "decorated_pot[facing=south]"), d.set(12, F + 1, 11, "flower_pot")
d.set(12, F, 9, stairs("wood", "north")), d.set(12, F, 12, stairs("wood", "south")), d.set(13, F, 11, stairs("wood", "east"))
# through the lid, to the best seat in town
d.box(7, F, 10, 7, LID - 1, 10, log("wood_beam"))
for y in range(F, LID):
    d.set(8, y, 10, "ladder[facing=east]")
d.set(8, LID, 10, "ladder[facing=west]")
d.set(12, LID, 13, stairs("wood", "north"))
d.box(12, 10, 10, 12, 11, 10, "iron_chain[axis=y]"), d.set(12, 9, 10, "redstone_lamp")
# the strainer, and what is behind it
for y in (F, F + 1):
    d.set(17, y, 10, None), d.set(18, y, 10, "iron_trapdoor[facing=west,half=bottom,open=true]" if y > F else None)
d.blocks.pop((18, F, 10), None)
d.loot(18, F, 10, "treasure", "west")

# ---------------------------------------------------------------- a cup to sit in

KX, KZ = 4, 20
for y, r in ((1, 1.6), (2, 2.3), (3, 2.7)):
    for x in range(0, 9):
        for z in range(16, S):
            q = math.hypot(x - KX, z - KZ)
            if q <= r + 0.05 and (y == 1 or q > r - 1):
                d.set(x, y, z, WHITE if y == 3 else "yellow_terracotta" if y == 2 else "yellow_concrete")
d.clear(6, 1, 20, 7, 3, 20)
d.set(6, 1, 20, "paving_slab")
for y, x in ((3, 0), (2, 0), (1, 1)):
    d.set(x, y, KZ, "yellow_concrete")
d.set(4, 2, 18 + 1, None)
d.set(KX, 2, KZ, "wood_pressure_plate"), d.set(3, 2, 19, "white_candle[candles=1]")

# ---------------------------------------------------------------- sugar, spoon, a board with a hole in it

d.box(21, 1, 14, 23, 3, 16, SUGAR)
d.box(21, 4, 15, 22, 5, 16, SUGAR)
d.box(20, 1, 20, 22, 3, 22, SUGAR)                                 # the dog's
d.clear(21, 1, 21, 21, 2, 22), d.set(21, 1, 21, "red_carpet"), d.set(19, 1, 23, "flower_pot"), d.set(23, 1, 23, "bone_block[axis=x]")
# the spoon, its bowl on the gravel and its handle on the dog's roof
CUT = "waxed_cut_copper"
for x, half in ((13, 1), (14, 2), (15, 2), (16, 2), (17, 1)):
    for z in range(20 - half, 21 + half):
        edge = abs(z - 20) == half or x in (13, 17)
        d.set(x, 1, z, COPPER if edge else slab(CUT))
for x, y in ((18, 1), (19, 2), (20, 3)):
    d.set(x, y, 20, stairs(CUT, "east")), d.set(x, y - 1, 20, stairs(CUT, "west", top=True)) if y > 1 else None
d.set(18, 2, 20, None), d.set(20, 4, 20, stairs(CUT, "east")), d.set(20, 3, 20, SUGAR)
d.box(21, 4, 20, 22, 4, 20, COPPER), d.box(23, 4, 19, 23, 4, 21, COPPER)

for x in (7, 8, 9):                                                # be the queen
    d.set(x, 1, 22, "red_concrete"), d.set(x, 2, 22, "brown_terracotta"), d.set(x, 3, 22, "brown_terracotta")
    d.set(x, 4, 22, slab(CUT) if x == 8 else "yellow_candle[candles=1]")
d.set(8, 2, 22, "air")
d.set(8, 1, 21, slab("wood"))

# ---------------------------------------------------------------- behind: mint, gas, a line of tea towels

for x in range(0, 4):
    for z in range(0, 4):
        if far(x, z) > 9.8:
            d.set(x, 0, z, "farmland[moisture=7]" if z % 2 else "coarse_dirt")
            d.set(x, 1, z, "sweet_berry_bush[age=1]" if z % 2 else None)
d.box(20, 0, 0, 23, 0, 2, "gravel")
d.box(20, 1, 1, 22, 1, 1, "white_concrete"), d.set(21, 2, 1, "lever[face=floor,facing=north]")
d.save()
