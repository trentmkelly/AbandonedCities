"""The great wheel of the old park, over its pond.

Sixteen cabins, each in another colour, hang between two rims on two great A-frames. Broad steps lead up to a deck above the water. From there
a ladder climbs each A-frame, with a landing halfway, into the nose of the hub, and one looks out through the mouth of the park's star. The
lowest cabin is at the deck, and through its roof goes a second way up. In the hub the ways part: catwalks left and right, two long stairs
along the slanting spokes, and a ladder straight on to the topmost cabin and the crown above it. The motor is in a room under the deck.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from park_kit import *

d = Design("park_wheel", "Great wheel", size=51, world="site")
rnd = d.random
CX, CY, CZ = 25, 35, 25
RIM, PIVOT = 24, 22
NEAR, FAR = 28, 22                                             # the planes of the two rims
DECK = 8
COLOURS = ["red_concrete", "orange_concrete", "orange_terracotta", "yellow_concrete", "lime_concrete", "green_concrete", "warped_planks", "cyan_concrete", "light_blue_concrete", "blue_concrete",
           "purple_concrete", "magenta_concrete", "crimson_planks", "cherry_planks", "white_concrete", "pink_concrete"]

# ------------------------------------------------------------------------------------------------ Grounds and pond
d.box(0, 0, 0, 50, 0, 50, "grass")


def pond(x, z):
    """Below 1 inside the pond, which bulges a little here and there."""
    a = math.atan2(z - 25, x - 25)
    return math.hypot((x - 25) / 21.5, (z - 25) / 17.5) / (1 + 0.05 * math.sin(3 * a + 1) + 0.03 * math.sin(5 * a))


for x in range(51):
    for z in range(51):
        p = pond(x, z)
        if p < 1:
            d.set(x, 0, z, "water"), d.set(x, -1, z, "water" if p < 0.94 else "mossy_cobblestone")
            d.set(x, -2, z, "water" if p < 0.72 else "clay" if rnd.random() < 0.5 else "gravel"), d.set(x, -3, z, "clay" if rnd.random() < 0.4 else "gravel") if p < 0.72 else None
            if p > 0.8 and rnd.random() < 0.07:
                d.set(x, 1, z, "lily_pad")
        elif p < 1.06:
            d.set(x, 0, z, "trim")
        elif p < 1.2:
            d.set(x, 0, z, "paving" if (x + z) % 5 else "paving_2")
d.box(19, 0, 43, 31, 0, 50, "paving"), d.box(22, 0, 0, 28, 0, 7, "paving")
for z in range(43, 51):
    d.set(19, 0, z, "paving_2"), d.set(31, 0, z, "paving_2")

# ------------------------------------------------------------------------------------------------ Deck over the water
for z1, z2 in ((28, 35), (15, 22)):
    d.box(15, DECK, z1, 35, DECK, z2, "wood")
    for x in (15, 35):
        d.box(x, DECK, z1, x, DECK, z2, log("wood_beam", "z"))
    for z in (z1, z2):
        d.box(15, DECK, z, 35, DECK, z, log("wood_beam", "x"))
    for x in (15, 20, 30, 35):
        for z in (z1 + 1, z2 - 1):
            d.box(x, -2, z, x, DECK - 1, z, "trim")
            for dx in (-1, 1):
                if 15 <= x + dx <= 35:
                    d.set(x + dx, DECK - 1, z, stairs("wood", "west" if dx > 0 else "east", top=True))
d.box(21, DECK, 23, 29, DECK, 27, None)
for x in range(15, 36):                                        # balustrades; towards the wheel only bars, where no cabin stands
    for z in (35, 15):
        if not 22 <= x <= 28:
            d.set(x, DECK + 1, z, "wood_fence")
    for z in (28, 22):
        if abs(x - CX) > 2:
            d.set(x, DECK + 1, z, BARS)
for z in (*range(29, 35), *range(16, 22)):
    d.set(15, DECK + 1, z, "wood_fence"), d.set(35, DECK + 1, z, "wood_fence")
for x in (15, 22, 28, 35):
    for z in (35, 15):
        d.set(x, DECK + 1, z, log("wood_beam")), d.set(x, DECK + 2, z, LAMP)
d.flight(22, 1, 43, "north", 8, 7, material="trim", under="trim")
d.flight(28, 1, 7, "south", 8, 7, material="trim", under="trim")
for z, s in ((43, -1), (7, 1)):
    for i in range(8):
        for x in (21, 29):
            d.box(x, 0, z + s * i, x, 1 + i, z + s * i, "accent")
            d.set(x, 2 + i, z + s * i, "trim_wall")
    for x in (21, 29):
        d.set(x, 2, z, "trim"), d.set(x, 3, z, LAMP)

# ------------------------------------------------------------------------------------------------ The two A-frames
def leg(side, hand):
    """From the nose of the hub down to a foot in the pond: three blocks square, banded in pink."""
    for y in range(-2, CY + 1):
        t = (CY - y) / (CY)
        x, z = round(CX + hand * 17 * t), round(CZ + side * (5.5 + 6.5 * t))
        size = 1
        for dx in range(-size, size + 1):
            for dz in range(0, 2):
                corner = abs(dx) == 1
                d.set(x + dx, y, z + side * dz, PINK if y % 7 in (0, 1) else WHITE)
    fx, fz = CX + hand * 17, CZ + side * 12
    d.box(fx - 3, -3, fz - 2, fx + 3, 1, fz + 3, "foundation") if side > 0 else d.box(fx - 3, -3, fz - 3, fx + 3, 1, fz + 2, "foundation")
    d.box(fx - 3, 2, fz - 2, fx + 3, 2, fz + 2, lambda x, y, z: "trim_slab[type=bottom]" if d.get(x, y, z) is None else None)


for side in (-1, 1):
    for hand in (-1, 1):
        leg(side, hand)
    for y, half in ((20, 8), (28, 4)):                         # crossbars with lamps
        z = CZ + side * round(5.5 + 6.5 * (CY - y) / CY)
        d.box(CX - half, y, z, CX + half, y, z, WHITE)
        for x in range(CX - half + 2, CX + half, 3):
            d.set(x, y - 1, z, LAMP)

# ------------------------------------------------------------------------------------------------ The wheel
def at(angle, r):
    return CX + r * math.sin(math.radians(angle)), CY + r * math.cos(math.radians(angle))


for z in (NEAR, FAR):
    for k in range(16):                                        # spokes, strung with lamps
        a = 22.5 * k
        for i in range(5 * 2, 23 * 2):
            x, y = at(a, i / 2)
            d.set(round(x), round(y), z, LAMP if i % 8 == 0 else PINK if k % 2 else WHITE)
    for x in range(51):
        for y in range(8, 62):
            r, a = math.hypot(x - CX, y - CY), math.degrees(math.atan2(x - CX, y - CY)) % 360
            if 23.4 < r <= 24.45:
                d.set(x, y, z, LAMP if int(a / 2.5) % 3 == 0 and False else PINK if int((a + 5.6) / 11.25) % 2 else YELLOW)
            elif abs(r - 13) < 0.5:
                d.set(x, y, z, WHITE)
for k in range(16):                                            # ties between the rims
    x, y = at(22.5 * k + 11.25, 24)
    d.box(round(x), round(y), FAR, round(x), round(y), NEAR, WHITE)
    x, y = at(22.5 * k + 11.25, 24)
    for z in (FAR - 1, NEAR + 1):
        d.set(round(x), round(y), z, LAMP)
SHELL = 5.6


def drum(z1, z2, radius, block):
    for x in range(CX - 7, CX + 8):
        for y in range(CY - 7, CY + 8):
            r = math.hypot(x - CX, y - CY)
            for z in range(z1, z2 + 1):
                if r <= radius:
                    d.set(x, y, z, block(x, y, z) if r > radius - 1.1 or z in (z1, z2) else "air")


drum(FAR, NEAR, SHELL, lambda x, y, z: PINK if z in (FAR, NEAR) else WHITE)
drum(NEAR + 1, NEAR + 5, 4.6, lambda x, y, z: WHITE), drum(FAR - 5, FAR - 1, 4.6, lambda x, y, z: WHITE)
d.box(23, CY - 4, FAR - 5, 27, CY - 4, NEAR + 5, "smooth_stone"), d.box(22, CY - 4, FAR + 1, 28, CY - 4, NEAR - 1, "smooth_stone")
for z in (FAR, NEAR, FAR - 1, NEAR + 1):
    d.box(24, CY - 3, z, 26, CY - 1, z, "air")
for z, out in ((NEAR + 6, 1), (FAR - 6, -1)):                  # the star on the nose: its mouth is a window
    for x in range(CX - 8, CX + 9):
        for y in range(CY - 8, CY + 9):
            dx, dy = x - CX, y - CY
            r = math.hypot(dx, dy)
            if r <= 7.6:
                d.set(x, y, z, LAMP if r > 6.7 and (x + y) % 2 == 0 else PINK if r > 6.6 else "light_blue_concrete")
            if in_star(dx, dy, 8.4, 0.52) and r < 7.9:
                d.set(x, y, z, YELLOW), d.set(x, y, z + out, YELLOW)
    for s in (-1, 1):
        d.box(CX + s * 2, CY, z, CX + s * 2, CY + 1, z + out, BLACK), d.set(CX + s * 2, CY + 1, z + out, WHITE)
        d.set(CX + s * 3, CY - 1, z + out, PINK)
    d.box(CX - 1, CY - 2, z - out, CX + 1, CY - 2, z + out, "air")
    for dx, dy in ((-2, -1), (2, -1), (-1, -3), (0, -3), (1, -3), (-2, -2), (2, -2)):
        d.set(CX + dx, CY + dy, z + out, "red_concrete")
for side in (-1, 1):                                           # a mast with a ladder in every A-frame
    zm, zl = CZ + side * 6, CZ + side * 7
    face = "south" if side > 0 else "north"
    d.box(CX, DECK + 1, zm, CX, CY - 5, zm, WHITE)
    for y in range(DECK + 3, CY - 4):                          # its cage
        if y % 4 == 3:
            for x, z in ((CX - 1, zl), (CX + 1, zl), (CX, zl + side), (CX - 1, zl + side), (CX + 1, zl + side)):
                d.set(x, y, z, BARS)
    z1, z2 = sorted((zm, zm + side * 3))
    d.box(CX - 2, 20, z1, CX + 2, 20, z2, slab("smooth_stone", top=True))
    for x in range(CX - 2, CX + 3):
        for z in range(z1, z2 + 1):
            d.blocks.pop((x, 21, z), None)
            if x in (CX - 2, CX + 2) or z == zm + side * 3:
                d.set(x, 21, z, BARS)
    d.set(CX, 21, zm, WHITE)
    d.box(CX, DECK + 1, zl, CX, CY - 4, zl, f"ladder[facing={face}]"), d.set(CX, CY - 4, zm, "smooth_stone")
    d.set(CX + 1, 21, zl, stairs("wood", "east"))              # somewhere to get one's breath back

# ------------------------------------------------------------------------------------------------ Cabins
EDGE = [(x, z) for x in range(-2, 3) for z in range(-2, 3) if max(abs(x), abs(z)) == 2 and abs(x) + abs(z) < 4]


def cabin(k):
    fx, fy = at(22.5 * k, PIVOT)
    x, y, name = round(fx), round(fy), COLOURS[k]
    body = name
    d.clear(x - 2, y - 5, CZ - 2, x + 2, y, CZ + 2)
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) < 4:
                d.set(x + dx, y - 5, CZ + dz, body), d.set(x + dx, y - 1, CZ + dz, body)
    d.box(x - 1, y - 5, CZ - 1, x + 1, y - 5, CZ + 1, "floor")
    d.box(x - 1, y - 6, CZ - 1, x + 1, y - 6, CZ + 1, lambda a, b, c: slab("quartz", top=True) if d.get(a, b, c) is None else None) if k not in (0, 8, 2, 14, 4, 12) else None
    for dx, dz in EDGE:
        d.set(x + dx, y - 4, CZ + dz, body if name != WHITE else "red_terracotta")
        post = abs(dx) == 2 and abs(dz) == 1
        for h in (3, 2):
            d.set(x + dx, y - h, CZ + dz, body if post else "glass_pane" if k % 2 else None)
    d.box(x - 1, y, CZ - 1, x + 1, y, CZ + 1, slab("quartz"))
    d.box(x, y, FAR, x, y, NEAR, "light_gray_concrete")
    for z, s in ((CZ - 1, "north"), (CZ + 1, "south")):
        for dx in (-1, 0, 1):
            d.set(x + dx, y - 4, z, stairs("cherry", s))
    return x, y


spots = [cabin(k) for k in range(16)]

# ------------------------------------------------------------------------------------------------ The ways inside the wheel


def bars(x, y, z):
    if d.get(x, y, z) is None:
        d.set(x, y, z, BARS)


for hand, zs, zc in ((1, 24, 26), (-1, 26, 24)):               # east: stair on z 24, catwalk on z 26; west the other way round
    side = "east" if hand > 0 else "west"
    for i in range(15):                                        # the stair along the slanting spoke
        x, y = CX + hand * (i - 1), CY - 3 + i
        for up in range(1, 5):
            if d.get(x, y + up, zs) is not None:
                d.set(x, y + up, zs, "air")
        d.set(x, y, zs, stairs("quartz", side)), d.set(x, y - 1, zs, LAMP if i % 4 == 3 else WHITE) if i else None
        if math.hypot(x - CX, y + 1 - CY) > SHELL - 0.5:
            for z in (zs - 1, zs + 1):
                bars(x, y + 1, z), bars(x, y + 2, z)
    for i in range(3, 20):                                     # the catwalk
        x, y = CX + hand * i, CY - 4
        d.set(x, y, zc, LAMP if i % 5 == 3 and i > 5 else "smooth_stone")
        for up in range(1, 4):
            if d.get(x, y + up, zc) is not None:
                d.set(x, y + up, zc, "air")
        if i > 5:
            for z in (zc - 1, zc + 1):
                bars(x, y, z), bars(x, y + 1, z)
    (ex, ey), (sx, sy) = spots[4 if hand > 0 else 12], spots[2 if hand > 0 else 14]
    d.box(ex - 2 * hand, ey - 4, zc, ex - hand, ey - 2, zc, "air"), d.box(sx - 2 * hand, sy - 4, zs, sx - hand, sy - 2, zs, "air")
# straight up and straight down: one ladder from the lowest cabin through the hub to the highest
d.box(CX + 1, 9, CZ, CX + 1, 52, CZ, WHITE)
for y in range(13, 52):
    if not CY - 5 <= y <= CY + 5:
        for dx, dz in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 1)):
            if dx and dz or y % 3 == 0:
                bars(CX + dx, y, CZ + dz)
d.box(CX, 9, CZ, CX, 52, CZ, "ladder[facing=west]")
for s, z in ((1, 27), (-1, 23)):                               # the lowest cabin is open to both sides of the deck
    d.box(CX - 1, 9, z - s, CX + 1, 9, z - s, "air"), d.box(CX - 1, 9, z, CX + 1, 11, z, "air")
d.set(CX + 1, 9, CZ, WHITE)
# the crown over the topmost cabin
d.box(CX - 3, 60, FAR, CX + 3, 60, NEAR, lambda x, y, z: PINK if x in (22, 28) or z in (FAR, NEAR) else "smooth_stone")
for x in range(22, 29):
    for z in range(22, 29):
        if x in (22, 28) or z in (22, 28):
            d.set(x, 61, z, LAMP if x in (22, 28) and z in (22, 28) else BARS)
d.box(23, 53, 24, 23, 60, 24, WHITE), d.box(24, 53, 24, 24, 60, 24, "ladder[facing=east]")
d.box(25, 58, 25, 25, 59, 25, WHITE), d.box(25, 61, 25, 25, 61, 25, YELLOW), d.set(25, 62, 25, "lightning_rod[facing=up]")
# things left behind in the cabins one can reach
d.loot(CX + 1, 53, CZ + 1, "treasure", "west"), d.set(CX - 1, 53, CZ + 1, "red_wool"), d.set(CX - 1, 54, CZ + 1, "candle[candles=2]")
ex, ey = spots[4]
d.set(ex + 1, ey - 4, CZ - 1, "brown_wool"), d.loot(ex + 1, ey - 4, CZ, "home", "west")
ex, ey = spots[12]
d.bed(ex - 1, ey - 4, CZ, "north", "lime"), d.set(ex, ey - 4, CZ + 1, "barrel[facing=up]"), d.set(ex, ey - 3, CZ + 1, "flower_pot")
ex, ey = spots[14]
d.set(ex - 1, ey - 4, CZ - 1, "jukebox"), d.set(ex - 1, ey - 4, CZ, "pink_carpet")
ex, ey = spots[2]
d.set(ex + 1, ey - 4, CZ + 1, "pink_wool"), d.set(ex + 1, ey - 3, CZ + 1, "player_head[rotation=4]")
# in the hub: grease, a bucket, a lamp
d.set(22, CY - 3, 25, "barrel[facing=up]")
d.set(28, CY - 3, 25, "crafting_table")
for z in (23, 27):
    d.set(CX, CY + 4, z, LAMP)

# ------------------------------------------------------------------------------------------------ On the deck
# the operator's hut, with the motor room beneath it
d.box(30, -3, 29, 34, DECK, 34, "foundation"), d.box(31, 1, 30, 33, DECK - 1, 33, "air"), d.walls(30, 1, 29, 34, DECK - 1, 34, "wall")
for x in (30, 34):
    for z in (29, 34):
        d.box(x, 1, z, x, DECK - 1, z, "trim")
d.box(31, 0, 30, 33, 0, 33, "smooth_stone"), d.box(30, DECK, 29, 34, DECK, 34, "wood")
d.walls(30, 9, 30, 34, 11, 34, "wall"), d.box(30, 12, 29, 34, 12, 34, slab("roof")), d.box(31, 12, 30, 33, 12, 33, PINK), d.set(32, 13, 32, LAMP)
for x in range(31, 34):
    d.set(x, 9, 30, PINK), d.set(x, 10, 30, "glass_pane"), d.set(x, 11, 30, YELLOW)
for z in (31, 32, 33):
    d.set(34, 10, z, "glass_pane"), d.set(34, 11, z, "glass_pane")
d.set(32, 10, 34, "glass_pane")
d.door(30, 9, 32, "east")
d.box(31, 9, 31, 33, 9, 31, "smooth_quartz"), d.set(31, 10, 31, "lever[face=floor,facing=north]"), d.set(32, 10, 31, "stone_button[face=floor,facing=north]"), d.set(33, 10, 31, "lever[face=floor,facing=north]")
d.set(32, 9, 32, stairs("wood", "south")), d.set(33, 9, 33, "barrel[facing=up]"), d.set(33, 10, 33, "red_candle")
d.box(31, 1, 33, 31, DECK, 33, "ladder[facing=east]")
d.box(30, 1, 33, 30, DECK, 33, "wall")
d.clear(31, 9, 33, 31, 11, 33)
d.box(32, 1, 30, 33, 2, 31, "waxed_copper_block"), d.box(32, 3, 30, 33, 3, 31, "cut_copper_slab[type=bottom]".replace("cut", "waxed_cut"))
for x in range(31, 34):
    for y in range(4, 7):
        d.set(x, y, 30, "gray_concrete" if (x, y) != (32, 5) else YELLOW)
d.set(31, 1, 30, "iron_bars"), d.set(33, 7, 32, LAMP), d.loot(33, 1, 33, "tools", "west"), d.set(33, 1, 32, "anvil[facing=north]")
d.box(34, 4, 31, 34, 5, 32, BARS)
# a striped tent over the benches, and the queue
for x, z in ((16, 29), (20, 29), (16, 33), (20, 33)):
    d.box(x, 9, z, x, 12, z, "stripped_birch_log[axis=y]")
cone(d, 18, 13, 31, 3.4, 3, [PINK, WHITE, YELLOW, WHITE], 8)
bench(d, 17, 33, "north", 3, 9), d.set(18, 12, 31, LAMP)
# on the far side: the photographer's corner, and a rail to lean on
bench(d, 17, 20, "north", 3, 9, "cherry"), d.set(32, 9, 17, "wood_fence"), d.set(32, 10, 17, "observer[facing=south]"), d.box(31, 9, 21, 33, 11, 21, "light_blue_wool"), d.set(32, 10, 21, "white_wool"), d.set(33, 11, 21, "yellow_wool")
d.set(30, 9, 19, "barrel[facing=up]"), d.loot(16, 9, 16, "shop", "south")

# ------------------------------------------------------------------------------------------------ Swans on the pond


def swan(x, z, turn, colour="white", chest=None):
    """A pedal boat, its head towards this quarter turn from north."""
    c = colour + "_concrete"
    beak = "orange_concrete" if colour != "pink" else "black_concrete"
    parts = {}
    for dx in (-1, 0, 1):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) < 3:
                parts[dx, 0, dz] = c
                if dx or abs(dz) == 2:
                    parts[dx, 1, dz] = c
    for dz in (-1, 1):
        parts[0, 1, dz] = stairs("quartz", "south" if dz > 0 else "north") if dz > 0 else None
    parts.update({(0, 1, -2): c, (0, 2, -2): c, (0, 3, -2): c, (0, 4, -2): c, (0, 4, -3): beak, (-1, 2, 1): c, (1, 2, 1): c, (0, 2, 2): c, (0, 3, 3): None})
    for (dx, y, dz), block in parts.items():
        if block:
            for _ in range(turn):
                dx, dz = -dz, dx
            d.set(x + dx, y, z + dz, turned(block, turn))
    if chest:
        d.loot(x, 1, z, chest, ORDER[(turn + 3) % 4])


from kit import ORDER, turned
swan(12, 24, 1), swan(38, 23, 2, "pink"), swan(17, 11, 3, "black", "home")
swan(33, 38, 1)

# ------------------------------------------------------------------------------------------------ Around the pond
for x, z in ((18, 47), (32, 47), (3, 36), (47, 36), (3, 14), (47, 14), (20, 3), (30, 3), (9, 44), (37, 47)):
    lamp_post(d, x, z)
for x in (14, 15, 16):
    d.box(x, 1, 46, x, 1, 46, "wood_fence")
bench(d, 11, 47, "north"), bench(d, 1, 23, "east"), bench(d, 48, 23, "west"), bench(d, 12, 2, "south"), bench(d, 36, 2, "south")
# a kiosk in the shape of a cone with three scoops
KX, KZ = 43, 45
d.box(KX - 2, 0, KZ - 2, KX + 2, 0, KZ + 2, "paving_2")
d.walls(KX - 2, 1, KZ - 2, KX + 2, 3, KZ + 2, PINK), d.box(KX - 1, 2, KZ + 2, KX + 1, 3, KZ + 2, "air"), d.box(KX - 1, 1, KZ + 2, KX + 1, 1, KZ + 2, "smooth_quartz")
for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
    d.box(KX + x, 1, KZ + z, KX + x, 3, KZ + z, WHITE)
d.box(KX - 2, 4, KZ - 2, KX + 2, 4, KZ + 2, WHITE)
for x in range(-2, 3):
    d.set(KX + x, 3, KZ + 3, "pink_wool" if x % 2 else "white_wool")
for y, r in ((5, 0.8), (6, 1.2), (7, 1.5), (8, 2.0)):
    for x, z, _, _ in polar(KX, KZ, r):
        d.set(x, y, z, "orange_terracotta" if (x + z + y) % 2 else "yellow_terracotta")
for cx, cy, cz, c in ((-1, 10, 0, "pink_wool"), (1, 10, 0, "brown_wool"), (0, 12, 0, "white_wool")):
    for x in range(-2, 3):
        for y in range(-1, 2):
            for z in range(-2, 3):
                if x * x + y * y * 1.3 + z * z <= 3.3:
                    d.set(KX + cx + x, cy + y, KZ + cz + z, c)
d.set(KX, 14, KZ, "red_concrete"), d.set(KX + 2, 12, KZ, "brown_terracotta"), d.set(KX + 2, 13, KZ, "brown_terracotta")
d.door(KX, 1, KZ - 2, "south"), d.set(KX - 1, 1, KZ - 1, "cauldron"), d.set(KX + 1, 1, KZ - 1, "barrel[facing=up]"), d.loot(KX + 1, 1, KZ, "kitchen", "west")
# trees and bushes that have come closer
for x, z, h in ((5, 5, 7), (45, 6, 6), (4, 46, 6), (46, 30, 5)):
    if pond(x, z) > 1.2 or x > 40:
        d.tree(x, 1, z, h, 2.9)
for x in range(51):
    for z in range(51):
        if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None:
            n = rnd.random()
            if n < 0.25:
                d.set(x, 1, z, "short_grass" if n < 0.12 else "fern" if n < 0.17 else "pink_tulip" if n < 0.2 else "dandelion" if n < 0.23 else "azalea_leaves[persistent=true]")
d.save()
