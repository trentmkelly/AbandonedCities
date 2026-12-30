"""A giant hen standing over her nest, painted plaster on a frame, with an egg stall between her feet.

Under her: the stall, from which a ladder goes up through the belly. In the belly (layer 8): the hatching room with its warm
lamps, and a loft (layer 13) where the owner slept, under the tail. Up the neck a second ladder leads to the head (layer 22),
where one can step out into the open beak. The largest egg in the nest is hollow, and somebody lived in it.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("roadside_giant_3", "Giant hen", type="roadside_giant", world="town")
S = d.size
C = 11.5                                   # she is symmetrical about this
BELLY, LOFT, HEAD = 8, 13, 18              # floors


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- the ground

for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - 10.5) + d.random.random() * 1.6
        d.set(x, 0, z, "coarse_dirt" if r < 11.2 else "grass")
for x in range(3, 22):                     # where the cars pull in
    for z in range(18, S):
        if abs(x - 12) + d.random.random() * 2 < 9.5 - (z < 20) * 2:
            d.set(x, 0, z, "gravel" if d.random.random() < 0.8 else "coarse_dirt")
for z in range(17, S):
    d.box(10, 0, z, 13, 0, z, "dirt_path" if z < 22 else "paving")

# ---------------------------------------------------------------- the shape of the hen


def ball(x, y, z, cx, cy, cz, rx, ry, rz):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2


def capsule(x, y, z, a, b, ra, rb):
    """Distance to a rod that tapers from a to b, less its radius there."""
    ab = [q - p for p, q in zip(a, b)]
    ap = [q - p for p, q in zip(a, (x, y, z))]
    t = max(0, min(1, sum(p * q for p, q in zip(ab, ap)) / sum(p * p for p in ab)))
    return math.dist((x, y, z), [p + t * q for p, q in zip(a, ab)]) - (ra + (rb - ra) * t)


def trunk(x, y, z):
    """Body, breast, rump and thighs, melted together."""
    pull = sum(max(0, 1.6 - ball(x, y, z, *each)) ** 2 for each in (
        (C, 12, 10.2, 6.9, 6.3, 7.8), (C, 11.8, 14, 5.9, 6, 4.8), (C, 14.6, 5.6, 4.4, 4.0, 4.2)))
    if pull > 0.40:
        return True
    return any(ball(x, y, z, cx, 7.2, 12.2, 2.4, 3.0, 2.9) < 1 for cx in (C - 5, C + 5))


def neck(x, y, z):
    return capsule(x, y, z, (C, 13.5, 13.8), (C, 19.6, 16.7), 5.9, 3.5) < 0


def head(x, y, z):
    return ball(x, y, z, C, 21.3, 17.0, 3.75, 3.7, 4.1) < 1


body = {}
for x in range(S):
    for y in range(4, 31):
        for z in range(S):
            part = "head" if head(x, y, z) else "neck" if neck(x, y, z) and y > 13 - (z > 15) * 2 else "trunk" if trunk(x, y, z) else None
            if part:
                body[x, y, z] = part

WHITE, SHADE, BLACK = "white_concrete", "light_gray_concrete", "black_concrete"


def plumage(x, y, z, part):
    side = abs(x - C)
    if part == "head":
        return WHITE
    if part == "neck":                     # the hackle: white feathers with a dark stripe, longer towards the breast
        around = round(math.degrees(math.atan2(x - C, z - 15.5)) / 21)
        return "gray_concrete" if around % 2 and 13.5 + abs(around) % 3 <= y < 19 else WHITE
    if y <= 6:
        return SHADE
    row = y // 2                            # rows of feathers, each a scallop with a shaded edge
    along = z + (row % 2) * 2 if side > 3.2 else x + (row % 2) * 2
    return SHADE if y % 2 == 0 and along % 4 in (0, 1) else "smooth_quartz" if along % 4 == 2 else WHITE


for (x, y, z), part in body.items():
    inside = all(at in body for at in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)))
    if not inside:
        d.set(x, y, z, plumage(x, y, z, part))
hollow = {at for at in body if at not in d.blocks}

# Wings, folded: a shield with three rows of feathers that run to a point under the tail
for x in range(S):
    side = abs(x - C)
    for y in range(6, 18):
        for z in range(2, 17):
            u, v = 15.5 - z, y - (11.4 + (15.5 - z) * 0.2)       # along the wing from the shoulder, and up from its middle
            reach = 3.9 * math.sqrt(max(0, 1 - ((u - 5) / 6.2) ** 2)) if u < 5 else 3.9 * (1 - ((u - 5) / 8.3) ** 1.7) if u < 13.3 else 0
            if abs(v) < reach and (x, y, z) not in body and side < 8.6 and side > 3:
                near = any((x + (1 if x < C else -1) * i, y, z) in body for i in ((1, 2) if abs(v) < reach - 1.2 else (1,)))
                if near:
                    edge = v < -reach + 1.3
                    block = "gray_concrete" if edge and u > 3 else SHADE if v < 0 and z % 3 == 0 else "light_gray_concrete" if v < 0 and u > 8 else WHITE
                    d.set(x, y, z, block)

# The tail: a steep fan of dark feathers
for side in range(4):
    for n, (angle, length) in enumerate(((78, 10.5), (62, 11), (46, 10.5), (30, 8.5))):
        length -= side * 1.5
        angle -= side * 3
        a = (0, 15.5, 6.2)
        b = (0, 15.5 + math.sin(math.radians(angle)) * length, max(0.6, 6.2 - math.cos(math.radians(angle)) * length))
        for y in range(14, 28):
            for z in range(0, 9):
                if capsule(0, y, z, a, b, 1.0, 0.95) < 0:
                    for x in (11 - side, 12 + side):
                        if (x, y, z) not in body:
                            tip = math.dist((y, z), (b[1], b[2])) < 1.3
                            d.set(x, y, z, "gray_concrete" if tip or side == 3 else BLACK if n % 2 == side % 2 else "black_terracotta")

# Comb, eyes, ear lobes, wattles
for z, low, high in ((13, 22, 24), (14, 23, 26), (15, 24, 25), (16, 24, 27), (17, 24, 25), (18, 24, 27), (19, 24, 25), (20, 23, 26), (21, 23, 24)):
    for x in (11, 12):
        for y in range(low, high + 1):
            if (x, y, z) not in body or (x, y, z) in d.blocks:
                d.set(x, y, z, "red_concrete" if y > low else "red_terracotta")
for sign in (-1, 1):
    for z in (17, 18, 19):
        for y in (21, 22, 23):
            x = next(x for x in (range(7, 11) if sign < 0 else range(16, 12, -1)) if (x, y, z) in body)
            d.set(x, y, z, "black_concrete" if (y, z) == (22, 18) else "orange_concrete")
    x = 8 if sign < 0 else 15
    d.box(x, 19, 16, x, 20, 16, "red_terracotta")

# The beak, wide open: a window to step into
d.clear(11, 19, 20, 12, 20, 22)
for x in range(10, 14):
    d.box(x, 21, 21, x, 21, 22, "yellow_concrete")
    d.box(x, 18, 21, x, 18, 22, "orange_concrete")
d.box(11, 22, 21, 12, 22, 21, "yellow_concrete")
d.set(10, 22, 21, "yellow_concrete"), d.set(13, 22, 21, "yellow_concrete")
d.box(11, 21, 23, 12, 21, 23, "yellow_concrete")
d.box(11, 18, 23, 12, 18, 23, "orange_concrete")
for x in (10, 13):
    d.box(x, 19, 21, x, 20, 21, "yellow_concrete")
    d.box(x, 15, 21, x, 17, 21, "red_concrete")
    d.box(x, 15, 22, x, 16, 22, "red_concrete")
    d.box(x, 15, 20, x, 17, 20, "red_terracotta")
    d.set(x, 19, 22, "wood_fence")
d.box(11, 19, 23, 12, 19, 23, "wood_fence")

# Legs and feet
for sign in (-1, 1):
    m = (lambda x: x) if sign < 0 else (lambda x: 23 - x)
    for x in (5, 6):
        for z in (13, 14):
            for y in range(1, 6):
                d.set(m(x), y, z, "orange_terracotta" if y % 2 == 0 else "yellow_terracotta")
    toes = [[(5, 15), (6, 15), (5, 16), (6, 16), (6, 17), (6, 18), (6, 19)], [(4, 15), (4, 16), (3, 16), (3, 17), (2, 17), (2, 18)],
            [(7, 14), (7, 15), (8, 16), (8, 17), (9, 18)], [(5, 12), (5, 11), (5, 10)]]
    for toe in toes:
        for i, (x, z) in enumerate(toe):
            d.set(m(x), 1, z, "polished_blackstone_slab[type=bottom]" if i == len(toe) - 1 else "orange_terracotta" if i % 2 else "yellow_terracotta")
    d.box(m(5), 2, 15, m(6), 2, 15, stairs("smooth_sandstone", "north"))

# ---------------------------------------------------------------- the nest

for x in range(S):
    for z in range(S):
        r, angle = math.hypot(x - C, z - 10.5), math.degrees(math.atan2(x - C, z - 10.5))
        if abs(angle) < 62 or (x, 1, z) in d.blocks:
            continue
        r += math.sin(angle / 9) * 0.45
        if 7.8 < r < 10.9:
            d.set(x, 1, z, "hay_block[axis=" + d.random.choice("xyz") + "]")
            if 8.8 < r < 10.1:
                d.set(x, 2, z, "hay_block[axis=" + d.random.choice("xz") + "]")
        elif r <= 7.8 and z < 14:
            d.set(x, 0, z, "hay_block[axis=y]" if d.random.random() < 0.6 else "coarse_dirt")
for x1, z1, x2, z2, y in ((0, 9, 3, 5, 2), (1, 14, 0, 11, 1), (2, 4, 6, 1, 3), (8, 0, 14, 0, 2), (17, 1, 21, 4, 3), (22, 7, 23, 11, 2), (20, 14, 22, 13, 2), (3, 14, 2, 10, 3)):
    axis = "x" if abs(x2 - x1) >= abs(z2 - z1) else "z"
    d.line(x1, y, z1, x2, y, z2, log("wood_log", axis))      # sticks
for x, z in ((1, 6), (4, 2), (19, 2), (22, 9), (22, 5)):
    if (x, 2, z) in d.blocks and (x, 3, z) not in d.blocks:
        d.set(x, 3, z, "wood_fence")


def egg(cx, cz, radii, block, hollow_=False):
    shell = {(x, y + 1, z) for x in range(S) for z in range(S) for y, r in enumerate(radii) if math.hypot(x - cx, z - cz) <= r}
    for x, y, z in shell:
        rim = any(at not in shell for at in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y, z + 1), (x, y, z - 1)))
        if rim or not hollow_:
            d.set(x, y, z, block(x, y, z) if callable(block) else block)
        else:
            d.clear(x, y, z, x, y, z)


egg(C, 4, (3.2, 3.55, 3.65, 3.55, 3.1, 2.5, 1.6), lambda x, y, z: "smooth_sandstone" if (x * 7 + y * 5 + z * 11) % 17 else "white_terracotta", True)
egg(3, 8, (1.1, 1.5, 1.5, 1.1), "smooth_quartz")
egg(20, 9, (1.1, 1.5, 1.5, 1.1), "smooth_sandstone")
egg(18, 5, (1.1, 1.5, 1.5, 1.1), "smooth_quartz")

# Somebody cut a door in the big one, on the side away from the road
d.clear(8, 1, 4, 9, 2, 5)
d.blocks.pop((8, 3, 5), None)
d.box(9, 0, 2, 14, 0, 6, "wood")
d.box(7, 0, 4, 8, 0, 5, "coarse_dirt")
d.bed(12, 1, 3, "east", "yellow")
d.set(13, 1, 5, "barrel[facing=up]"), d.set(13, 2, 5, "candle[candles=2]")
d.set(12, 1, 6, "decorated_pot[facing=north]"), d.set(12, 1, 5, "yellow_carpet")
d.loot(11, 1, 6, "home", "north")
for x in range(9, 13):
    if (x, 1, 4) not in d.blocks:
        d.set(x, 1, 4, "white_carpet")

# ---------------------------------------------------------------- the egg stall between her feet

X1, X2, Z1, Z2 = 8, 15, 8, 15
d.box(X1, 0, Z1, X2, 0, Z2 + 1, "floor")
d.walls(X1, 1, Z1, X2, 4, Z2, "wood")
for x in (X1, X2):
    for z in (Z1, Z2):
        d.box(x, 1, z, x, 5, z, "wood_beam[axis=y]")
d.box(X1, 5, Z1, X2, 5, Z2, "wood")
for z in (10, 12):                         # shutters and little windows in the sides
    for x, out in ((X1, "west"), (X2, "east")):
        d.set(x, 3, z, "glass_pane")
d.clear(9, 1, Z2, 14, 4, Z2)
d.box(9, 1, Z2, 12, 1, Z2, "barrel[facing=south]")
d.box(9, 2, Z2, 12, 2, Z2, slab("wood"))
d.box(9, 4, Z2, 14, 4, Z2, trap("north", "top"))
for x in range(X1, X2 + 1):                # the awning
    for z, y in ((16, 5), (17, 4)):
        colour = "red" if (x // 2) % 2 == 0 else "white"
        d.set(x, y, z, colour + "_wool")
for x in (X1, X2):
    d.box(x, 1, 17, x, 3, 17, "wood_fence")
d.set(11, 2, Z2, "wood"), d.set(11, 3, Z2, "bell[attachment=floor,facing=east]")
# shelves with trays of eggs, all sizes
for z in (10, 11, 12, 13):
    d.set(9, 1, z, "barrel[facing=up]" if z % 2 else "composter")
    d.set(9, 2, z, ["turtle_egg[eggs=4]", "turtle_egg[eggs=3]", "turtle_egg[eggs=1]", "turtle_egg[eggs=4]"][z - 10] if z % 2 else "hay_block")
    d.set(9, 4, z, trap("east", "top") if z != 11 else slab("wood", True))
d.set(9, 3, 10, "turtle_egg[eggs=2]"), d.set(9, 3, 12, "turtle_egg[eggs=4]")
d.set(14, 1, 9, "smoker[facing=west]"), d.set(14, 2, 9, "heavy_weighted_pressure_plate")
d.set(14, 1, 10, "water_cauldron[level=2]"), d.loot(14, 1, 12, "kitchen", "west")
d.set(14, 1, 13, "wood_stairs[facing=east,half=bottom]")
d.set(12, 5, 12, "redstone_lamp")
d.set(9, 1, 9, "hay_block"), d.set(10, 1, 9, "white_carpet")
d.box(10, 1, 11, 13, 1, 11, "yellow_carpet")

# ---------------------------------------------------------------- the belly: hatching room

for x, y, z in hollow:
    if y == BELLY:
        d.set(x, y, z, "floor")
    if y < BELLY:
        d.set(x, y, z, "wood")
    if y == LOFT and z <= 8:
        d.set(x, y, z, "floor")
    if y == HEAD and z >= 12:
        d.set(x, y, z, "wood")
d.clear(12, 5, 9, 12, BELLY, 9)
d.box(12, 1, Z1, 12, BELLY, Z1, "wood")
d.box(12, 1, 9, 12, BELLY, 9, "ladder[facing=south]")
d.set(12, BELLY + 1, 9, trap("north", open=True))

# the frame she is built on, showing under the plaster
for x, y, z in hollow:
    if z in (7, 11, 15) and 16 <= y < HEAD and (x, y, z) not in d.blocks and any(at in body and at not in hollow for at in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z))):
        d.set(x, y, z, "wood_beam[axis=x]")


def pane(y, z, sides=(0, 1)):
    """A window of white glass in her flank, hard to see from outside."""
    row = sorted(x for x, h, w in body if h == y and w == z)
    for side in sides:
        x = row[0] if side == 0 else row[-1]
        while (x, y, z) not in hollow and 0 < x < S - 1:
            d.set(x, y, z, "white_stained_glass")
            x += 1 if side == 0 else -1


for y, z in ((16, 5), (16, 6), (11, 16)):
    pane(y, z)
for x, y in ((11, 11), (12, 11), (11, 10), (12, 10)):
    d.set(x, y, 18, "white_stained_glass")

# stairs up to the loft, and the ladder up the neck
d.flight(7, BELLY + 1, 13, "north", 5)
d.box(11, BELLY + 1, 12, 12, HEAD, 12, "wood")
d.clear(11, BELLY + 1, 13, 12, HEAD + 2, 13)
d.box(11, BELLY + 1, 13, 12, HEAD, 13, "ladder[facing=south]")

# the hatch under the tail, through which the biggest egg was laid
d.clear(11, 5, 6, 12, 7, 6)
d.set(11, BELLY, 6, trap("east", "top", open=True)), d.set(12, BELLY, 6, trap("west", "top"))
for x in (10, 13):
    d.set(x, BELLY + 1, 6, "wood_fence")

# trays of eggs under dead heat lamps
for z in (9, 11, 13):
    d.set(16, BELLY + 1, z, "hay_block"), d.set(16, BELLY + 2, z, "turtle_egg[eggs=%d]" % (1 + z % 4))
for z in (10, 12):
    d.set(16, BELLY + 1, z, "barrel[facing=up]"), d.set(16, BELLY + 2, z, "red_carpet")
for z in (9, 12):
    d.set(15, 13, z, "redstone_lamp")
    for y in (14, 15, 16, 17):
        if (15, y, z) in hollow and (15, y, z) not in d.blocks:
            d.set(15, y, z, "iron_chain[axis=y]")
d.set(17, BELLY + 1, 12, "hay_block")

# a second giant, never finished: the chick that was to stand beside her
for x in (13, 14, 15):
    for z in (15, 16):
        d.box(x, BELLY + 1, z, x, BELLY + 2, z, "yellow_concrete")
d.box(13, BELLY + 3, 15, 14, BELLY + 4, 16, "yellow_concrete")
d.set(15, BELLY + 2, 16, "yellow_wool"), d.set(15, BELLY + 2, 15, "wood_fence")
d.set(13, BELLY + 4, 15, "black_concrete"), d.set(12, BELLY + 3, 15, "orange_wool"), d.set(14, BELLY + 5, 16, "red_wool")
d.set(14, BELLY + 4, 16, "wood_fence")
d.set(9, BELLY + 1, 17, "crafting_table"), d.set(8, BELLY + 1, 16, "wood"), d.set(8, BELLY + 2, 16, "yellow_candle[candles=3]")
d.set(7, BELLY + 1, 15, "cauldron"), d.loot(10, BELLY + 1, 17, "tools", "north")
d.box(9, BELLY + 1, 10, 13, BELLY + 1, 11, "yellow_carpet")

# the loft: bed, desk and wireless
for x in range(9, 17):
    d.set(x, LOFT + 1, 8, "wood_fence")
d.bed(14, LOFT + 1, 5, "north", "red")
d.set(13, LOFT + 1, 4, "wood"), d.set(13, LOFT + 2, 4, "potted_dandelion")
d.set(9, LOFT + 1, 5, "wood"), d.set(9, LOFT + 1, 6, "note_block"), d.set(9, LOFT + 2, 5, "candle")
d.set(10, LOFT + 1, 5, stairs("wood", "east"))
d.set(10, LOFT + 1, 4, "bookshelf"), d.set(10, LOFT + 2, 4, "white_wool"), d.set(10, LOFT + 3, 4, "red_carpet")   # a toy hen
d.box(11, LOFT + 1, 5, 12, LOFT + 1, 7, "orange_carpet")
d.loot(15, LOFT + 1, 7, "home", "north")

# the head: a seat behind the beak, and what she was keeping there
d.set(9, HEAD + 1, 17, stairs("wood", "west")), d.set(14, HEAD + 1, 17, "barrel[facing=up]")
d.set(14, HEAD + 2, 17, "candle[candles=1]")
d.loot(14, HEAD + 1, 15, "treasure", "west")
d.set(9, HEAD + 1, 15, "hay_block"), d.set(9, HEAD + 1, 16, "white_carpet"), d.set(9, HEAD + 2, 15, "raw_gold_block")   # the golden egg

# ---------------------------------------------------------------- round about

# a board to put one's face through, painted as a chick
for x in (1, 2, 3):
    for y in (1, 2, 3):
        if (x, y) != (2, 2):
            d.set(x, y, 21, "yellow_concrete" if y > 1 else "yellow_wool")
d.set(2, 4, 21, "red_concrete"), d.set(0, 1, 21, "wood_fence"), d.set(4, 1, 21, "wood_fence")
d.set(0, 2, 21, "yellow_wool"), d.set(4, 2, 21, "yellow_wool")
d.set(2, 1, 20, slab("wood"))
# the sign that promises eggs
for x in (18, 22):
    d.box(x, 1, 21, x, 2, 21, "wood_fence")
d.box(18, 3, 21, 22, 8, 21, "wood")
d.box(19, 4, 21, 21, 6, 21, "white_concrete"), d.set(20, 7, 21, "white_concrete")
d.box(18, 9, 21, 22, 9, 21, slab("wood"))
# the hens she was named after lived here
for x in (20, 22):
    for z in (0, 2):
        d.set(x, 1, z, "wood_fence")
d.box(20, 2, 0, 22, 2, 2, "wood"), d.box(20, 3, 0, 22, 3, 2, "wood")
d.set(21, 3, 1, "hay_block"), d.clear(21, 3, 2, 21, 3, 2), d.set(21, 3, 2, trap("south", open=True))
for z in range(0, 3):
    d.set(20, 4, z, stairs("roof", "east")), d.set(21, 4, z, "wood"), d.set(22, 4, z, stairs("roof", "west"))
    d.set(21, 5, z, slab("roof"))
d.set(21, 2, 3, slab("wood")), d.set(21, 1, 4, slab("wood"))
d.set(23, 1, 3, "composter")
# a table to eat an omelette at
d.set(1, 1, 1, "wood_fence"), d.set(1, 2, 1, "wood_pressure_plate"), d.set(0, 1, 1, stairs("wood", "west")), d.set(2, 1, 1, stairs("wood", "east"))
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) == "grass" and (x, 1, z) not in d.blocks and d.random.random() < 0.16:
            d.set(x, 1, z, d.random.choice(["short_grass", "short_grass", "fern", "oxeye_daisy", "dandelion"]))
d.save()
