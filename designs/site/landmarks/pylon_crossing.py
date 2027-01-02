"""One of the two giants that carry the line over a river or a gorge. A winding stair goes up inside as far as a wooden cabin that hangs in
the steel like a nest; from there ladders lead on to three pairs of arms and a lookout under the warning lamp.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid_kit import *
from kit import Design, log

d = Design("pylon_crossing", "River crossing", size=23, world="site")
C = 11
TOP = 81
HOME = 41                                                         # The floor of the cabin
RED = "red_concrete"
PROFILE = [(1, 9.2), (14, 6.3), (28, 4.3), (40, 3), (52, 3), (54, 2), (TOP, 2)]
# ---------------------------------------------------------------- The steel
feet(d, C, C, 9)
half = lattice(d, C, C, PROFILE, TOP, [1, 14, 24, 32, HOME - 1], ring=STEEL)
BEATS = [50, 54, 58, 62, 66, 70, 74, 78]
for a, b in zip(BEATS, BEATS[1:]):
    for y in range(a, b):
        k = half[y]
        t = (y - a) / (b - a)
        for turn in (1, -1):
            u = round(turn * (-k + 2 * k * t))
            if abs(u) < k:
                brace(d, C, C, k, u, y)


def ring(y, block=STEEL):
    k = half[y]
    for u in range(-k, k + 1):
        for s in (-1, 1):
            d.set(C + u, y, C + k * s, block)
            d.set(C + k * s, y, C + u, block)


for y in (50, 53, TOP):
    ring(y)

# ---------------------------------------------------------------- The winding stair, one turn every four layers
TURN = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)]
d.box(C - 1, 0, C - 1, C + 1, 0, C + 1, CONCRETE)
for i in range(2 * HOME):
    dx, dz = TURN[i % 8]
    y = 1 + i // 2
    if y <= HOME:
        d.set(C + dx, y, C + dz, slab("polished_andesite", top=i % 2 == 1))
d.box(C, 1, C, C, HOME, C, "andesite_wall")
d.set(C, 1, C, CONCRETE)
for y in range(1, HOME):                                          # Its cage
    for u in range(-1, 2):
        for side, (dx, dz) in SIDES.items():
            at = (C + 2 * dx, y, C + u) if dx else (C + u, y, C + 2 * dz)
            if d.get(*at) is None and not (side == "south" and y < 4):
                d.set(*at, BARS)
for y in (9, 19, 28, 37):                                           # Ties from the cage to the legs, and a lamp at each
    k = half[y]
    for s in (-1, 1):
        for a in range(3, k):
            d.set(C + s * a, y, C, "andesite_wall")
            d.set(C, y, C + s * a, "andesite_wall")
    d.set(C + 2, y, C + 2, LAMP)
    d.set(C - 2, y, C - 2, LAMP)
for y, s in ((14, -1), (32, 1)):                                  # Gangways out to the steel
    k = half[y]
    for a in range(2, k):
        d.set(C + s * a, y, C, GRATE)
        for z, side in ((C - 1, "north"), (C + 1, "south")):
            if a > 2:
                d.set(C + s * a, y + 1, z, None)
                d.set(C + s * a, y, z, GRATE)
                d.set(C + s * a, y + 1, z, plate(side))
    d.clear(C + 2 * s, y + 1, C, C + 2 * s, y + 2, C)
    d.clear(C + k * s, y + 1, C, C + k * s, y + 2, C)
# A balcony at a third of the way, over the meeting of the legs
for y in (24,):
    k = half[y]
    for x in range(C - k, C + k + 1):
        for z in range(C - k, C + k + 1):
            if max(abs(x - C), abs(z - C)) >= 2 and d.get(x, y, z) in (None, BARS, "andesite_wall"):
                d.set(x, y, z, GRATE)
    rail(d, C - k, C - k, C + k, C + k, y + 1)
    d.clear(C + 2, y + 1, C - 1, C + 2, y + 2, C + 1)

# ---------------------------------------------------------------- The cabin: a hut of planks built round the four legs
W = 4
for x in range(C - W - 2, C + W + 3):
    for z in range(C - W - 2, C + W + 3):
        r = max(abs(x - C), abs(z - C))
        if (abs(x - C), abs(z - C)) != (W + 2, W + 2) and r > 1:
            d.set(x, HOME, z, log("stripped_spruce_log", "x" if abs(z - C) == W + 2 else "z") if r == W + 2 else "spruce_planks")
for x in range(C - 1, C + 2):                                      # The stair arrives in the middle of the room
    for z in range(C - 1, C + 2):
        d.clear(x, HOME + 1, z, x, HOME + 4, z)
for s in (-1, 1):                                                  # Struts
    for a in (-3, 0, 3):
        for i, far in ((1, W + 1), (2, W)):
            d.set(C + s * far, HOME - i, C + a, stairs("spruce", "west" if s > 0 else "east", top=True))
            d.set(C + a, HOME - i, C + s * far, stairs("spruce", "north" if s > 0 else "south", top=True))
for y in range(HOME + 1, HOME + 5):
    for u in range(-W, W + 1):
        for s in (-1, 1):
            post = abs(u) == W
            for at in ((C + u, y, C + s * W), (C + s * W, y, C + u)):
                d.set(*at, log("spruce_log", "y") if post else "light_blue_terracotta" if y == HOME + 1 else "spruce_planks")
for side, (dx, dz) in SIDES.items():                               # Windows look four ways, over the river and along the line
    for u in (-2, -1, 0, 1, 2):
        for y in (HOME + 2, HOME + 3):
            at = (C + W * dx, y, C + u) if dx else (C + u, y, C + W * dz)
            d.set(*at, "glass_pane" if u else "spruce_planks")
d.door(C, HOME + 1, C + W, "north", "spruce", open=False)
d.set(C, HOME + 3, C + W, "spruce_planks")
d.set(C, HOME + 4, C + W + 1, LAMP)
d.set(C + 1, HOME + 4, C + W + 1, slab("spruce", top=True))
d.set(C - 1, HOME + 4, C + W + 1, slab("spruce", top=True))
EAVES = HOME + 5
for i, r in enumerate((W + 1, W, W - 1)):                          # A low roof, open where the steel goes on
    for u in range(-r, r + 1):
        for s, a, b in ((-1, "south", "east"), (1, "north", "west")):
            d.set(C + u, EAVES + i, C + s * r, stairs("dark_oak", a))
            d.set(C + s * r, EAVES + i, C + u, stairs("dark_oak", b))
d.box(C - W + 1, EAVES, C - W + 1, C + W - 1, EAVES, C + W - 1, "spruce_planks")
d.box(C - W + 2, EAVES + 2, C - W + 2, C + W - 2, EAVES + 2, C + W - 2, slab("dark_oak", top=True))
for y in range(HOME + 1, EAVES + 4):                               # The legs run through the room
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.set(C + sx * 3, y, C + sz * 3, STEEL)
d.box(C + 3, EAVES + 1, C + 1, C + 3, EAVES + 3, C + 1, "stone_brick_wall")     # The stovepipe
# A gallery round it
for u in range(-W - 2, W + 3):
    for s in (-1, 1):
        for at in ((C + u, HOME + 1, C + s * (W + 2)), (C + s * (W + 2), HOME + 1, C + u)):
            if abs(u) < W + 2:
                d.set(*at, "spruce_fence")
# Inside: west the bed, north the table, east stove and stores. The stairwell is fenced
F = HOME + 1
for x in range(C - 2, C + 3):
    for z in range(C - 2, C + 3):
        if max(abs(x - C), abs(z - C)) == 2:
            d.set(x, HOME, z, "spruce_planks")
ARRIVE = TURN[(2 * HOME - 1) % 8]
d.bed(C - 3, F, C + 1, "north", "light_blue")
d.set(C - 3, F, C - 1, "barrel[facing=up]")
d.set(C - 3, F + 1, C - 1, "flower_pot")
d.set(C - 1, F, C - 3, "spruce_fence")
d.set(C - 1, F + 1, C - 3, "white_carpet")
d.set(C, F, C - 3, "spruce_fence")
d.set(C, F + 1, C - 3, "white_carpet")
d.set(C + 1, F, C - 3, stairs("spruce", "east"))
d.set(C - 2, F, C - 3, stairs("spruce", "west"))
d.set(C + 2, F, C - 3, "bookshelf")
d.set(C + 2, F + 1, C - 3, "potted_fern")
d.set(C + 3, F, C + 1, "smoker[facing=west,lit=false]")
d.box(C + 3, F + 1, C + 1, C + 3, EAVES, C + 1, "stone_brick_wall")
d.set(C + 3, F, C, "water_cauldron[level=2]")
d.set(C + 3, F, C + 2, "crafting_table")
d.loot(C + 3, F, C - 1, "kitchen", "west")
d.set(C + 3, F, C - 2, "barrel[facing=west]")
d.set(C - 2, F, C + 3, "jukebox")
d.set(C + 2, F, C + 3, stairs("spruce", "east"))
d.set(C - 3, F + 2, C + 2, LAMP)
d.set(C + 3, F + 2, C - 2, LAMP)
# A pulley on the gallery with its basket at the foot of the mast, and plants in tubs
d.set(C + W + 3, F + 2, C, log("stripped_spruce_log", "x"))
d.set(C + W + 2, F + 1, C, "spruce_fence")
d.set(C + W + 2, F + 2, C, log("stripped_spruce_log", "x"))
d.box(C + W + 3, 4, C, C + W + 3, F + 1, C, CHAIN)
d.set(C + W + 3, 3, C, "barrel[facing=up]")
for a in (-2, -1):
    d.set(C + a, F, C + W + 1, "composter[level=7]" if a == -2 else "potted_cornflower")
d.set(C + 3, F, C + W + 1, stairs("spruce", "east"))               # The chair with the view
d.set(C + 3, F, C - W - 1, "barrel[facing=up]")

# ---------------------------------------------------------------- On from the gallery's roof by ladder, in short stages
ARMS = ((59, 7, (2, 3)), (67, 11, (0, 5)), (75, 9, (1, 4)))
DECKS = [50, 59, 67, 75, TOP]


def landing(y):
    k = half[y] - 1
    deck(d, C - k, C - k, C + k, C + k, y)


for y in DECKS:
    landing(y)
for y, reach, wires in ARMS:
    ring(y)
    for s in (-1, 1):
        d.clear(C + 2 * s, y + 1, C - 1, C + 2 * s, y + 3, C + 1)
    arm(d, C, C, y, reach, root=2, rise=5)
    for s in (-1, 1):
        for z, side in ((C - 2, "north"), (C + 2, "south")):       # Deeper where it leaves the body
            for a, high in ((3, 4), (4, 3)):
                d.set(C + s * a, y, z, STEEL)
                for up in range(1, high):
                    d.set(C + s * a, y + up, z, plate(side))
                d.set(C + s * a, y, z + (1 if z < C else -1), GRATE)
                for up in range(1, 6):
                    d.clear(C + s * a, y + up, C - 1, C + s * a, y + up, C + 1)
        d.set(C + s * reach, y, C, STEEL)
        insulator(d, C + s * reach, y, C, 5, wires[0 if s < 0 else 1])
d.clear(C - 1, F, C, C - 1, F, C)


def stage(x, z, y1, y2, side):
    climb(d, x, z, y1, y2, side)


# From the room through its ceiling: the steel of the north side carries the first ladder
d.box(C + 3, F, C - 2, C + 3, 50, C - 2, STEEL)
stage(C + 2, C - 2, F, 50, "east")
d.clear(C + 2, 51, C - 2, C + 2, 52, C - 2)
stage(C - 1, C, 51, 59, "west")
stage(C, C - 1, 60, 67, "north")
stage(C, C + 1, 68, 75, "south")
stage(C, C - 1, 76, TOP, "north")
for y in DECKS:                                                    # Lamps on every landing
    if y > 50:
        d.set(C + half[y], y + 1, C + half[y], LAMP) if y == TOP else d.set(C + 2, y - 1, C + 1, LAMP)

# ---------------------------------------------------------------- The head: a lookout, and the lamp for the airmen
for x in range(C - 3, C + 4):
    for z in range(C - 3, C + 4):
        if max(abs(x - C), abs(z - C)) == 3:
            d.set(x, TOP, z, GRATE)
rail(d, C - 3, C - 3, C + 3, C + 3, TOP + 1)
for sx in (-1, 1):
    for sz in (-1, 1):
        d.box(C + 2 * sx, TOP + 1, C + 2 * sz, C + 2 * sx, TOP + 3, C + 2 * sz, STEEL)
        d.set(C + sx, TOP + 4, C + sz, STEEL)
        d.set(C + 2 * sx, TOP + 4, C + 2 * sz, STEEL)
for u in (-1, 0, 1):
    for s in (-1, 1):
        d.set(C + u, TOP + 4, C + s, STEEL)
        d.set(C + s, TOP + 4, C + u, STEEL)
d.set(C, TOP + 4, C, STEEL)
d.set(C, TOP + 5, C, STEEL)
d.set(C, TOP + 6, C, LAMP)
d.set(C, TOP + 7, C, ROD)

# Bands of warning paint on everything that is steel, and the company's colours at the foot
for (x, y, z), block in list(d.blocks.items()):
    if block == STEEL and y >= 54 and abs(x - C) <= 2 and abs(z - C) <= 2:
        d.set(x, y, z, RED if (y - 54) // 5 % 2 == 0 else WHITE)
    elif block == STEEL and y >= 54 and abs(x - C) > 2:
        d.set(x, y, z, RED if (abs(x - C) // 3) % 2 else WHITE)
for s in (-1, 1):
    d.set(C + s * half[3], 3, C + half[3], BLUE)
    d.set(C + s * half[4], 4, C + half[4], WHITE)
d.save()
