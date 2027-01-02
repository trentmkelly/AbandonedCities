"""The way into the old park: a castle wall, and a giant who looks over it to see who is coming.

  South   a smiling star of hedges and flowers | the way in | car park booth and the director's car
  Middle  tower with the wardrobe | ticket office, turnstiles, ticket office; on top the giant | tower with the clockwork
  North   balloon shop | the map of the park, to walk on | the room for lost children
The towers wind up to the wall walk. A door in the back of the giant's collar leads into his head, where somebody made him speak; from
there a ladder goes up behind his eyes.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from park_kit import *

d = Design("park_gate", "Gate of the old park", size=41, world="site")
S, C = d.size, 20
rnd = d.random
SKIN, BLUSH, HAIR = "white_terracotta", "cherry_planks", "orange_wool"

# ------------------------------------------------------------------------------------------------ Grounds
d.box(0, 0, 0, 40, 0, 40, "grass")
d.box(14, 0, 0, 26, 0, 13, "paving")
d.box(12, 0, 27, 28, 0, 40, "paving")
d.box(1, 0, 27, 39, 0, 28, "paving")
for x in range(12, 29):
    for z in range(27, 41):
        if x in (16, 24) or 16 < x < 24 and (x + z) % 4 == 0 and (x - z) % 4 == 0:
            d.set(x, 0, z, "paving_2")
d.box(0, 0, 14, 9, 0, 17, "cobbles"), d.box(31, 0, 14, 40, 0, 17, "cobbles")
d.box(32, 0, 29, 38, 0, 40, "road")

# ------------------------------------------------------------------------------------------------ Gatehouse, x 10-30, z 14-26
d.box(10, 0, 14, 30, 0, 26, "foundation")
d.walls(10, 1, 14, 30, 7, 26, "wall")
d.box(15, 1, 14, 15, 7, 26, "wall"), d.box(25, 1, 14, 25, 7, 26, "wall")
d.box(10, 8, 13, 30, 8, 26, "trim")
d.box(10, 1, 27, 30, 1, 27, "foundation")
for x in (11, 12, 13, 14, 26, 27, 28, 29):
    d.box(x, 0, 15, x, 0, 25, "floor")
for z in range(14, 27):                                        # the passage
    d.box(16, 1, z, 24, 6, z, "air")
    d.box(16, 0, z, 24, 0, z, lambda x, y, z: "paving" if (x + z) % 2 else "paving_2")
    for x, side in ((16, "west"), (24, "east")):
        d.set(x, 6, z, stairs("trim", side, top=True))
    d.box(17, 7, z, 23, 7, z, "pink_wool" if z % 4 < 2 else "yellow_wool")
for z in (17, 20, 23):
    d.set(20, 7, z, LAMP)
for z in (14, 26):
    for x in (15, 25):
        d.box(x, 1, z, x, 7, z, "trim")
out = 27                                                       # the arch stands forward, studded with lamps
for x in range(14, 27):
    for y in range(1, 9):
        edge = max(abs(x - C) - 4, 0) + 0
        if abs(x - C) > 4 or y > 6 or abs(x - C) == 4 and y == 6:
            if abs(x - C) <= 5 or y < 2:
                d.set(x, y, out, LAMP if (x + y) % 3 == 0 and y > 1 else YELLOW if abs(x - C) <= 5 and y > 1 else "foundation")
d.box(10, 1, 27, 13, 1, 27, slab("trim")), d.box(27, 1, 27, 30, 1, 27, slab("trim"))
d.box(16, 1, 27, 24, 6, 27, "air")
# corbels under the walk at the back, and the walk's parapets
for x in range(10, 31, 2):
    d.set(x, 7, 13, stairs("trim", "south", top=True))
d.box(10, 9, 13, 30, 9, 13, "trim_wall")
for x in (*range(10, 15), *range(26, 31)):
    d.set(x, 9, 26, "wall")
# turnstiles: three to come in, one wide gate for prams
for x in (17, 19, 21):
    d.box(x, 1, 21, x, 1, 23, "light_gray_concrete")
    d.box(x, 2, 21, x, 2, 23, slab("smooth_stone"))
    d.set(x, 2, 22, "yellow_concrete")
for x in (16, 18, 20):
    d.set(x, 1, 22, trap("west", open=True, kind="iron"))
d.set(22, 1, 22, "oak_fence_gate[facing=north,open=true]"), d.set(23, 1, 22, None), d.set(24, 1, 22, "oak_fence_gate[facing=north,open=true]")
d.set(21, 3, 21, "bell[attachment=floor,facing=north]")

# ------------------------------------------------------------------------------------------------ Ticket offices
for west in (True, False):
    m = (lambda x: x) if west else (lambda x: 40 - x)
    e, w = ("east", "west") if west else ("west", "east")
    for z in (26,):                                            # two windows to the forecourt, one into the passage
        for x in (11, 13):
            d.set(m(x), 2, z, slab("trim", top=True)), d.set(m(x), 3, z, BARS if x == 13 else "air"), d.set(m(x), 4, z, "glass_pane")
        d.set(m(12), 2, z, "trim"), d.set(m(12), 3, z, "trim"), d.set(m(12), 4, z, "trim")
    for x in range(10, 15):                                    # awning
        cloth = "pink_wool" if x % 2 else "yellow_wool"
        d.set(m(x), 6, 27, cloth), d.set(m(x), 5, 28, cloth)
    d.set(m(15), 2, 24, slab("trim", top=True)), d.set(m(15), 3, 24, BARS)
    d.door(m(15), 1, 17, w, hinge="left" if west else "right")
    d.box(m(11), 7, 15, m(14), 7, 25, slab("wood", top=True))
    d.box(m(11), 1, 25, m(14), 1, 25, "wood")                  # desks under the windows, each with its roll of tickets
    d.set(m(14), 1, 24, "wood")
    d.set(m(11), 1, 24, stairs("wood", "north")), d.set(m(13), 1, 24, stairs("wood", "north"))
    d.set(m(12), 2, 25, "red_candle[candles=3]" if west else "flower_pot"), d.set(m(14), 2, 25, "pink_carpet")
    d.set(m(14), 1, 20, "barrel[facing=up]"), d.set(m(14), 1, 21, "barrel[facing=up]"), d.set(m(14), 2, 21, "barrel[facing=up]")
    d.set(m(14), 1, 19, "crafting_table")
    d.box(m(11), 1, 15, m(11), 3, 16, f"bookshelf") if west else d.box(m(11), 1, 15, m(11), 2, 17, "chest[facing=west]")
    d.set(m(12), 6, 20, LAMP), d.set(m(12), 7, 20, "wood")
    d.set(m(13), 6, 24, LAMP), d.set(m(13), 7, 24, "wood")
d.loot(11, 1, 19, "office", "east")
d.set(14, 2, 19, "cake[bites=3]")
d.bed(27, 1, 20, "south", "yellow"), d.set(26, 1, 23, None)
d.set(27, 1, 19, "cauldron")

# ------------------------------------------------------------------------------------------------ Towers
CZ = 22


def tower(cx, west):
    for x, z, r, a in polar(cx, CZ, 5.3):
        if r <= 4.3:
            d.set(x, 0, z, "foundation")
            if r > 3.35:
                for y in range(1, 16):
                    d.set(x, y, z, "foundation" if y < 2 else "trim" if y in (8, 15) else "wall")
            else:
                d.set(x, 8, z, "floor")
        elif r <= 5.1:
            d.set(x, 1, z, "trim") if x not in (10, 30) and z < 27 and 0 <= x <= 40 else None
            d.set(x, 15, z, stairs("trim", "west" if abs(x - cx) > abs(z - CZ) and x > cx else "east" if abs(x - cx) > abs(z - CZ) else "north" if z > CZ else "south", top=True))
    cone(d, cx, 16, CZ, 5.3, 9, [PINK, YELLOW], 12, bend=1.15)
    d.set(cx, 26, CZ, YELLOW), d.set(cx, 27, CZ, "lightning_rod[facing=up]")
    inner = 1 if west else -1
    spiral(d, cx, 0, CZ, 8, start=4, mirror=west)
    for x in (cx + 4 * inner, cx + 5 * inner):                 # doors: from the office below, to the walk above
        d.clear(x, 1, CZ, x, 2, CZ), d.clear(x, 9, CZ, x, 11, CZ)
    d.box(cx + 3 * inner, 0, CZ, cx + 3 * inner, 0, CZ, "foundation")
    d.door(cx + 5 * inner, 1, CZ, "west" if west else "east")
    d.box(cx + 4 * inner, 8, CZ, cx + 5 * inner, 8, CZ, "trim")
    for x, z in ((cx - 4 * inner, CZ), (cx, CZ - 4)):          # slits, and windows above
        for y in (4, 5, 11, 12):
            d.set(x, y, z, "glass_pane")
        d.set(x, 13, z, "trim")


tower(5, True), tower(35, False)
# a painted face for each: the clock on the east tower, the star on the west one
for cx in (5, 35):
    for x in range(cx - 5, cx + 6):
        for y in range(8, 20):
            r = math.hypot(x - cx, y - 13.0)
            if r <= 5.3:
                edge = r > 4.4
                d.set(x, y, 27, PINK if edge else "white_concrete" if cx == 35 else "light_blue_concrete")
                if d.get(x, y, 26) is None and r < 4.4:
                    d.set(x, y, 26, "wall")
    d.box(cx - 1, 7, 27, cx + 1, 7, 27, stairs("trim", "north", top=True))
d.set(5, 7, 26, "trim")
sign(d, lambda x, y, b: d.set(x, y, 28, b), 5, 13)
for k in range(12):
    a = math.radians(30 * k)
    d.set(round(35 + 4 * math.sin(a)), round(13 + 4 * math.cos(a)), 27, BLACK if k % 3 else "red_concrete")
d.line(35, 13, 28, 35, 16, 28, BLACK), d.line(35, 13, 28, 33, 12, 28, BLACK), d.set(35, 13, 28, YELLOW)
# clockwork in the east tower: wheels behind the dial, the weights down the well
for y in range(9, 14):
    for z in (24,):
        r = math.hypot(y - 11, 0)
for x in range(34, 38):
    for y in range(9, 13):
        r = math.hypot(x - 35.5, y - 10.5)
        if r < 2.2:
            d.set(x, y, 24, "waxed_cut_copper" if r > 1 else "gold_block" if (x, y) == (35, 10) else "waxed_copper_block")
d.box(35, 10, 25, 35, 13, 25, log("stripped_dark_oak_log", "z")), d.set(35, 12, 24, "waxed_copper_block"), d.set(35, 13, 24, "waxed_cut_copper")
d.box(34, 14, 22, 36, 14, 24, slab("wood", top=True)), d.box(35, 13, 21, 35, 14, 21, None)
d.box(35, 9, 22, 35, 9, 22, "crafting_table")
d.loot(33, 9, 20, "tools", "south")
# wardrobe in the west tower: the star's costume waits on its stand
d.set(3, 9, 24, "wood_fence"), d.set(3, 10, 24, "yellow_wool"), d.set(3, 11, 24, "carved_pumpkin[facing=east]"), d.set(4, 10, 24, "yellow_carpet"), d.set(4, 9, 24, "yellow_wool")
d.set(3, 10, 25, "yellow_wool"), d.set(3, 9, 25, "pink_wool")
d.set(3, 9, 20, "pink_wool"), d.set(4, 9, 20, "loom[facing=south]"), d.set(5, 9, 22, stairs("wood", "east"))
d.loot(6, 9, 20, "home", "south")

# ------------------------------------------------------------------------------------------------ The giant
GX, GY, GZ, RX, RY, RZ = 20, 14.5, 20.5, 7.2, 8.0, 6.3


def within(x, y, z, less=0.0):
    e = 2.7
    return (abs(x - GX) / (RX - less)) ** e + (abs(y - GY) / (RY - less)) ** e + (abs(z - GZ) / (RZ - less)) ** e <= 1


surface = {}
for x in range(12, 29):
    for y in range(9, 23):
        for z in range(13, 29):
            if within(x, y, z):
                if not within(x, y, z, 1.25):
                    surface[x, y, z] = True
for (x, y, z) in surface:
    dx = abs(x - GX)
    hair = z < 20 and y > 11 or dx >= 7 and y >= 15 or z < 18
    d.set(x, y, z, HAIR if hair else SKIN)
front = {}
for (x, y, z) in surface:
    front[x, y] = max(front.get((x, y), 0), z)


def paint(x, y, block, out=0):
    if (x, y) in front:
        d.set(x, y, front[x, y] + out, block)


for side in (-1, 1):
    for dx in range(1, 7):                                     # eyes, wide open, and through their pupils one can look out
        for y in range(14, 20):
            r = math.hypot((dx - 3.5) / 2.6, (y - 16.5) / 2.9)
            if r <= 1:
                paint(GX + side * dx, y, WHITE)
    for dx in (2, 3, 4):
        for y in (15, 16, 17):
            paint(GX + side * dx, y, "light_blue_concrete")
    for y in (16, 17):
        for z in range(24, 28):
            d.blocks.pop((GX + side * 3, y, z), None)
    for dx, y in ((5, 12), (5, 13), (6, 13), (6, 12), (4, 13)):
        paint(GX + side * dx, y, BLUSH)
    for y in range(13, 18):                                    # ears
        for z in range(20, 22):
            d.set(GX + side * 8, y, z, SKIN if y != 15 else BLUSH)
    d.set(GX + side * 8, 12, 21, YELLOW)                       # ear rings
for dx in range(-5, 6):                                        # the grin, just above the wall
    base = 10 + (dx * dx) // 12
    for y, b in ((base - 1, "red_concrete"), (base, WHITE), (base + 1, WHITE if abs(dx) < 5 else "red_concrete"), (base + 2, "red_concrete" if abs(dx) < 5 else None)):
        paint(GX + dx, y, b) if b else None
paint(18, 10, BLACK), paint(18, 11, BLACK)                     # one tooth is gone
d.box(19, 13, 27, 21, 14, 28, BLUSH), d.set(20, 15, 27, BLUSH), d.box(19, 13, 28, 21, 14, 28, BLUSH), d.set(20, 13, 29, BLUSH), d.set(20, 14, 29, BLUSH)
# his hat: a brim, then a nightcap's point that falls to the east, with a bell
for x, z, r, a in polar(GX, GZ, 8.3):
    d.set(x, 20 if r > 6.6 else 21, z, YELLOW if r > 6.6 else PINK) if r > 5.4 else None
cone(d, GX, 21, 20, 6.4, 5, [PINK, PINK, YELLOW], 12, bend=0.6, lean=(1.5, 0))
for x, y, z in ((22, 27, 20), (23, 27, 20), (24, 27, 20), (25, 27, 20), (26, 27, 20), (27, 26, 20), (28, 26, 20), (29, 25, 20), (29, 24, 20), (24, 27, 21), (25, 27, 21), (26, 26, 21), (27, 25, 20), (28, 25, 20), (25, 26, 20), (26, 26, 20), (24, 26, 20), (24, 26, 21), (23, 26, 20)):
    d.set(x, y, z, PINK)
d.box(29, 22, 20, 30, 23, 21, YELLOW)
# three fingers of each hand over the wall, with painted nails
for side in (-1, 1):
    for k, f in enumerate((6, 8, 10)):
        x = C + side * f
        d.box(x, 9, 25, x, 10, 26, SKIN), d.box(x, 7, 27, x, 10, 27, SKIN), d.set(x, 7, 27, PINK), d.box(x, 9, 28, x, 9, 28, SKIN)
        d.set(x, 8, 28, SKIN)
    a, b = sorted((C + side * 6, C + side * 10))
    d.box(a, 9, 24, b, 9, 25, SKIN)

# inside his head
d.clear(20, 9, 13, 20, 11, 17)
d.set(20, 9, 13, "trim_wall")
d.box(19, 9, 16, 21, 12, 16, HAIR), d.clear(20, 9, 15, 20, 10, 16)
d.door(20, 9, 16, "south")
for x in range(14, 27):
    for z in range(15, 27):
        if within(x, 13, z, 1.25):
            d.set(x, 13, z, "floor")
            d.set(x, 8, z, "floor")
d.box(24, 9, 21, 24, 13, 21, "ladder[facing=west]"), d.box(25, 9, 21, 25, 13, 21, "wood")
d.set(23, 14, 20, "wood_fence"), d.set(23, 14, 22, "wood_fence"), d.set(24, 14, 20, "wood_fence"), d.set(24, 14, 22, "wood_fence")
d.box(18, 9, 24, 22, 9, 24, "wood")                            # the desk from which he spoke
for x, b in ((18, "note_block"), (19, "lever[face=floor,facing=north]"), (20, "lightning_rod[facing=up]"), (21, "lever[face=floor,facing=north]"), (22, "note_block")):
    d.set(x, 10, 24, b)
d.set(20, 9, 22, stairs("red_nether_brick", "north"))
d.box(16, 9, 23, 16, 11, 23, "note_block"), d.set(17, 9, 24, "barrel[facing=up]")
d.box(20, 12, 19, 20, 12, 20, LAMP), d.set(20, 20, 20, LAMP), d.box(20, 21, 20, 20, 25, 20, "wood")
for y in range(14, 20):                                        # black cloth behind the eyes, so that they look dark
    for x in range(13, 28):
        for z in range(16, 23):
            if within(x, y, z, 1.25) and not within(x, y, z, 2.25) and d.get(x, y, z) is None:
                d.set(x, y, z, "black_wool")
d.loot(16, 9, 20, "treasure", "east"), d.set(16, 9, 19, "pink_wool")
d.set(18, 14, 22, stairs("wood", "north")), d.set(22, 14, 23, "barrel[facing=up]"), d.set(22, 15, 23, "flower_pot")
d.bed(17, 14, 18, "west", "blue")

# ------------------------------------------------------------------------------------------------ The two wings


def wing(x1, x2, court):
    """A gabled hall between z 2 and 13 with its shop front on x = court."""
    d.box(x1, 0, 2, x2, 0, 13, "foundation")
    d.box(x1 + 1, 0, 3, x2 - 1, 0, 12, "floor")
    d.walls(x1, 1, 2, x2, 5, 13, "wall")
    for x in (x1, x2):
        for z in (2, 13):
            d.box(x, 1, z, x, 5, z, "trim")
    d.box(x1, 6, 2, x2, 6, 13, "wood")
    d.gable_roof(x1 - 1, 1, x2 + 1, 14, 6, ridge="x")
    d.box(x1 - 1, 6, 14, x2 + 1, 6, 14, None)
    for z in (14,):
        for x in range(10, 31):
            if d.get(x, 6, 14) and "roof" in d.get(x, 6, 14):
                d.set(x, 6, 14, "wall")
    far = x1 if court == x2 else x2
    for x in range(x1 + 2, x2 - 1, 4):                         # north windows
        d.box(x, 2, 2, x + 1, 3, 2, "glass_pane"), d.box(x, 1, 1, x + 1, 1, 1, "wood_trapdoor[facing=north,half=top,open=false]")
        d.box(x, 4, 2, x + 1, 4, 2, "trim")
    for z in (5, 6, 9, 10):
        d.box(far, 2, z, far, 3, z, "glass_pane"), d.set(far, 4, z, "trim")


wing(1, 13, 13), wing(27, 39, 27)
for court, out, e, w in ((13, 14, "east", "west"), (27, 26, "west", "east")):
    d.box(court, 1, 7, court, 3, 8, "air")                     # wide doorway between two show windows
    for z in (4, 5, 10, 11):
        d.box(court, 2, z, court, 3, z, "glass_pane")
    for z in (3, 6, 9, 12):
        d.box(court, 1, z, court, 4, z, "trim")
    d.box(court, 4, 4, court, 4, 11, "trim")
    for z in range(3, 13):
        d.set(out, 5, z, ("pink_wool" if z % 2 else "yellow_wool") if court == 13 else ("light_blue_wool" if z % 2 else "white_wool"))
    x = court
    for z, y in ((7, 8), (8, 8), (7, 9), (8, 9)):              # a round window in the gable
        d.set(x, y, z, "glass")
    d.door(12 if court == 13 else 28, 1, 13, "north"), d.clear(12 if court == 13 else 28, 1, 14, 12 if court == 13 else 28, 2, 14)

for x, s in ((12, "west"), (28, "east")):                       # lofts under the roofs
    d.box(x, 1, 6, x, 6, 6, f"ladder[facing={s}]")
d.set(4, 7, 10, "pink_wool"), d.set(5, 7, 10, "white_wool"), d.set(8, 7, 11, "barrel[facing=up]"), d.set(9, 7, 11, "barrel[facing=up]"), d.loot(3, 7, 5, "warehouse", "south")
for x, z, b in ((29, 5, "chest[facing=south]"), (30, 5, "red_wool"), (34, 10, "yellow_wool"), (35, 10, "brown_wool"), (35, 11, "lime_wool"), (31, 10, "barrel[facing=up]"), (36, 10, stairs("birch", "north"))):
    d.set(x, 7, z, b)                                          # everything nobody came back for
d.loot(33, 7, 11, "home", "north")
# balloon shop
for z in (4, 5, 6, 9, 10, 11):
    d.set(2, 1, z, "wood"), d.set(2, 2, z, ["pink", "lime", "orange", "light_blue", "yellow", "red"][z % 6] + "_wool"), d.set(2, 3, z, slab("wood", top=True)), d.set(2, 4, z, ["white", "brown", "purple", "cyan"][z % 4] + "_wool" if z % 3 else "player_head[rotation=4]")
d.clear(2, 2, 4, 2, 4, 4)
d.box(5, 1, 11, 9, 1, 11, "wood"), d.box(9, 1, 12, 9, 1, 12, "wood_fence_gate[facing=east,open=true]"), d.set(5, 1, 12, "wood")
d.set(6, 2, 11, "red_carpet"), d.set(8, 2, 11, "flower_pot"), d.set(5, 2, 11, "cake")
d.loot(7, 1, 12, "shop", "north")
d.box(5, 1, 6, 8, 1, 7, lambda x, y, z: "pink_wool" if (x + z) % 2 else "yellow_wool")
for i, (x, z, c) in enumerate(((5, 6, "red"), (6, 7, "light_blue"), (7, 6, "yellow"), (8, 7, "lime"), (11, 4, "pink"), (11, 11, "orange"), (4, 3, "purple"), (8, 3, "cyan"))):
    rope = 1 + (i * 2) % 3
    if x == 11 or z == 3:
        d.set(x, 1, z, "barrel[facing=up]")
    balloon(d, x, 2 + rope, z, c, rope)
d.set(4, 5, 8, LAMP), d.set(10, 5, 8, LAMP)
# the great bunch over the roof, tied to the chimney
d.box(4, 7, 8, 4, 14, 8, "trim"), d.set(4, 15, 8, "trim_wall")
for x, y, z, c in ((4, 18, 8, "red"), (2, 15, 7, "yellow"), (7, 16, 8, "light_blue"), (4, 15, 5, "lime"), (4, 17, 11, "orange"), (2, 20, 5, "purple"), (6, 20, 6, "pink"), (7, 20, 10, "white")):
    balloon(d, x, y, z, c, 1, big=True)
    d.line(4, 14, 8, x, y - 1, z, CHAIN) if (x, z) != (4, 8) else d.box(4, 16, 8, 4, 17, 8, CHAIN)

# plaster inside, where there are neither windows nor doors
for x1, x2, colour in ((2, 12, "pink_terracotta"), (28, 38, "white_wool")):
    for x in range(x1, x2 + 1):
        for z in range(3, 13):
            for dx, dz in SIDES.values():
                if x in (x1, x2) and dx and not x1 <= x + dx <= x2 or z in (3, 12) and dz and not 3 <= z + dz <= 12:
                    for y in range(1, 6):
                        if d.get(x + dx, y, z + dz) in ("wall", "wood") and (y > 0):
                            d.set(x + dx, y, z + dz, "smooth_quartz" if y > 1 else colour) if (x + dx) not in (1, 39) and z + dz != 2 else None

# the room for lost children
d.box(28, 0, 3, 38, 0, 12, lambda x, y, z: "light_blue_wool" if (x // 2 + z // 2) % 2 else "white_wool")
for y in range(1, 6):
    for x in range(28, 39):
        d.set(x, y, 12, d.get(x, y, 12) or None)
for k, x in enumerate((30, 31, 32, 33, 34, 35)):               # how tall are you?
    d.box(x, 1, 13, x, 1 + k // 2, 13, RAINBOW[k] + "_concrete")
for x in (30, 32, 34, 36):                                     # small chairs in a row along the wall, all but one
    d.set(x, 1, 3, stairs("birch", "north"))
d.set(37, 1, 6, stairs("birch", "west")), d.set(38, 1, 7, "yellow_wool"), balloon(d, 37, 4, 7, "red", 2), d.set(37, 1, 7, "birch_fence")
for x, z in ((31, 7), (34, 8)):                                # low tables with bricks and paper
    d.box(x, 1, z, x + 1, 1, z, slab("birch"))
    d.set(x - 1, 1, z, slab("cherry")), d.set(x + 2, 1, z, slab("cherry"))
d.set(31, 1, 9, "red_concrete"), d.set(32, 1, 10, "blue_concrete"), d.set(32, 2, 10, "yellow_concrete"), d.set(36, 1, 5, "lime_concrete")
d.box(28, 1, 11, 30, 1, 11, "wood"), d.set(30, 1, 12, None), d.set(29, 2, 11, "bell[attachment=floor,facing=north]"), d.set(30, 2, 11, "note_block")
d.box(37, 1, 11, 38, 1, 11, "wood"), d.bed(37, 1, 12, "east", "light_blue")
d.set(36, 1, 12, "barrel[facing=up]"), d.loot(38, 1, 10, "medical", "west"), d.set(37, 1, 11, "wood")
for z, b in ((4, "yellow_glazed_terracotta"), (7, "pink_glazed_terracotta"), (8, "light_blue_glazed_terracotta"), (11, "lime_glazed_terracotta")):
    d.set(39, 3, z, b + "[facing=east]") if z in (7, 8) else None
for x in (31, 35):
    d.set(x, 5, 8, LAMP)
d.set(33, 2, 3, "wood_wall_sign[facing=south]")

# ------------------------------------------------------------------------------------------------ The map, to walk on
MAP = ["GGGGGGGGGGGGG",
       "GrrrrGGGGpppG",
       "GrGGrrrrGpopG",
       "GrrGGyGrGpppG",
       "GGrryyGrryyGG",
       "GOGryGyGGGyGG",
       "GOyyygggyyyGG",
       "GOGwwwwgGyPYG",
       "GGwbbbbwGyYPG",
       "GGwbrbbwyyGGG",
       "GGwbbbbwyGGGG",
       "GGGwwwwyyGGGG"]
COLOURS = {"G": "green_concrete", "g": "lime_concrete", "r": "red_concrete", "y": "smooth_sandstone", "p": "purple_concrete", "o": "yellow_concrete", "O": "orange_concrete", "w": "white_concrete",
           "b": "light_blue_concrete", "P": PINK, "Y": YELLOW}
for i, row in enumerate(MAP):
    for j, letter in enumerate(row):
        d.set(14 + j, 0, 1 + i, COLOURS[letter])
d.box(19, 0, 13, 21, 0, 13, "smooth_sandstone"), d.set(20, 0, 12, "smooth_sandstone"), d.set(20, 0, 13, "red_concrete")

# ------------------------------------------------------------------------------------------------ Forecourt
SX, SZ = 6, 34
for x in range(0, 13):
    for z in range(28, 41):
        dx, dz = x - SX, SZ - z
        inside = in_star(dx, dz, 7.2, 0.5)
        if inside:
            rim = any(not in_star(dx + a, dz + b, 7.2, 0.5) for a, b in SIDES.values())
            d.set(x, 0, z, "grass" if rim else "yellow_concrete_powder")    # coloured grit
            if rim:
                d.set(x, 1, z, "flowering_azalea_leaves[persistent=true]")
for x, z in ((4, 33), (8, 33)):
    d.box(x, 0, z, x, 0, z, "moss_block"), d.box(x, 1, z, x, 1, z, "azalea_leaves[persistent=true]")
for x, z in ((4, 35), (5, 36), (6, 36), (7, 36), (8, 35)):
    d.set(x, 0, z, "moss_block"), d.set(x, 1, z, "red_tulip")
# booth, barrier and the director's car
d.box(28, 0, 33, 31, 0, 36, "foundation")
d.walls(28, 1, 33, 30, 3, 35, "wall"), d.box(28, 0, 33, 30, 0, 35, "floor")
for x, z in ((28, 33), (30, 33), (28, 35), (30, 35)):
    d.box(x, 1, z, x, 3, z, PINK)
d.set(29, 1, 34, "air"), d.set(29, 2, 35, "glass_pane"), d.set(29, 3, 35, "glass_pane"), d.set(30, 2, 34, slab("trim", top=True)), d.set(30, 3, 34, "air"), d.door(29, 1, 33, "south"), d.set(28, 2, 34, "glass_pane"), d.set(28, 3, 34, "glass_pane")
d.box(27, 4, 32, 31, 4, 36, slab("roof")), d.box(28, 4, 33, 30, 4, 35, YELLOW), d.set(29, 5, 34, LAMP), d.set(29, 1, 34, stairs("wood", "west"))
d.set(31, 1, 37, PINK), d.set(31, 2, 37, PINK), d.set(31, 3, 37, LAMP)
for i in range(6):
    d.set(32 + i, 3 + i, 37, WHITE if i % 2 else PINK)
d.set(32, 2, 37, PINK), d.set(39, 1, 37, PINK), d.set(39, 2, 37, slab("trim"))
for x in (32, 35, 38):
    d.box(x, 0, 29, x, 0, 33, WHITE)
d.box(33, 1, 29, 34, 1, 33, PINK), d.box(33, 2, 30, 34, 2, 32, "light_blue_stained_glass"), d.box(33, 3, 30, 34, 3, 32, slab("quartz")), d.set(33, 2, 31, PINK), d.set(34, 2, 31, PINK)
for x in (33, 34):
    d.set(x, 1, 29, stairs("cherry", "south")), d.set(x, 1, 33, "pink_concrete")
for z in (30, 32):
    d.set(33, 1, z, BLACK), d.set(34, 1, z, BLACK)
d.set(33, 3, 31, YELLOW)
# lamps, benches, flagpoles
for x, z in ((15, 30), (25, 30), (15, 38), (25, 38)):
    lamp_post(d, x, z)
bench(d, 14, 32, "east"), bench(d, 14, 35, "east"), bench(d, 26, 32, "west")
d.set(13, 1, 30, "cauldron"), d.set(26, 1, 36, "cauldron")
# the yards behind the towers: bins, a ladder, the gardener's things
d.set(2, 1, 15, "composter"), d.set(3, 1, 15, "composter"), d.set(8, 1, 16, "barrel[facing=up]"), d.box(5, 1, 15, 6, 1, 15, "hay_block[axis=x]")
d.set(33, 1, 15, "barrel[facing=up]"), d.set(38, 1, 16, "composter"), d.set(37, 1, 15, "cauldron")

d.mark(20, 1, 0, "path", "north")
d.save()
