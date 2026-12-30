"""A livestock market: an eight-sided auction ring under a two-tiered barn roof with a bull for a weathercock.

Steep benches climb from the ring (rows on layers 1 to 4) to a gallery (layer 5) with a corridor underneath. Animals came
in and went out under the auctioneer's box on the north side. Behind lie the pens, with walkways above them that lead
into the gallery. Canteen to the west of the porch, office and weighbridge to the east. In the last weeks people sold
what they had: the pens are full of households, and the last lot in the ring is a piano.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("livestock_auction", "Livestock auction", world="town")
S = d.size
CX, CZ = 21.5, 24.5
GALLERY, BOX, WALK = 5, 4, 4                                # floors of the gallery, the auctioneer and the walkways


# ---------------------------------------------------------------- helpers

def reach(x, z):
    """How far out a place lies, in rings with eight sides: 0 to 3 is the arena, 12 the outer wall."""
    a, b = abs(x - CX), abs(z - CZ)
    return max(a, b, (a + b) * 0.7072)


def ring(x, z):
    return int(reach(x, z))


def outward(x, z):
    a, b = x - CX, z - CZ
    if abs(a) > abs(b):
        return "east" if a > 0 else "west"
    return "south" if b > 0 else "north"


def everywhere(first, last):
    for x in range(S):
        for z in range(S):
            if first <= ring(x, z) <= last:
                yield x, z, ring(x, z)


def half_slab(x, z, base, halves, material="roof"):
    d.set(x, base + halves // 2, z, slab(material, top=halves % 2 == 1))


def button(facing, kind="polished_blackstone"):
    return f"{kind}_button[face=wall,facing={facing}]"


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def stage(x, z):
    """The slice on the north side that belongs to the animals and the auctioneer."""
    return 17 <= x <= 26 and z < 20


# ---------------------------------------------------------------- the ground

def field(x, y, z):
    n = (x * 7 + z * 11 + x * z * 3) % 13
    if z > 40 or z > 37 and 15 < x < 28:
        return "cobbles" if n < 3 else "gravel"
    if min(x, z, S - 1 - x) == 0:
        return "grass" if n < 9 else "coarse_dirt"
    return "coarse_dirt" if n < 6 else "dirt_path" if n < 8 and z < 12 else "gravel" if n < 10 else "grass"


d.box(0, 0, 0, S - 1, 0, S - 1, field)
d.box(18, 0, 38, 25, 0, 43, "paving")
for x, z in ((0, 43), (3, 43), (6, 42), (14, 43), (30, 43), (39, 42), (43, 40), (43, 31), (0, 33), (0, 36), (43, 12), (8, 0), (25, 0)):
    d.set(x, 0, z, "grass")
    d.set(x, 1, z, "short_grass")

# ---------------------------------------------------------------- the ring, its benches and the gallery

for x, z, r in everywhere(0, 12):
    if r < 4:
        d.set(x, 0, z, "sand" if (x * 5 + z * 7) % 9 else "coarse_dirt")
    elif r < 12:
        d.set(x, 0, z, "floor" if r >= 10 else "cobbles")
    else:
        d.set(x, 0, z, "foundation")
        d.box(x, 1, z, x, 10, z, "wall")
        d.box(x, 1, z, x, 2, z, "foundation")
    if stage(x, z):
        continue
    if r == 4:
        d.box(x, 1, z, x, 2, z, "wood_fence")
    if 6 <= r <= 9:
        aisle = abs(z - 22.5) < 1 and r != 9
        painted = {1: "crimson", 4: "warped"}.get((x * 5 + z * 3) % 23)          # some regulars had seats of their own
        d.box(x, 1, z, x, r - 5, z, "wood")
        d.set(x, r - 5, z, stairs("trim" if aisle else painted or "wood", outward(x, z)))
    if 10 <= r <= 11:
        d.set(x, GALLERY, z, "floor")
for x, z, r in everywhere(9, 9):
    if not stage(x, z):
        d.box(x, 1, z, x, 3, z, "white_terracotta")
# The way in from the porch cuts through the benches
d.clear(20, 1, 30, 23, 4, 34)
d.box(20, 0, 30, 23, 0, 37, "paving_2")
for x in (19, 24):
    d.box(x, 1, 31, x, 3, 34, "wood")
    for z in (31, 32, 33, 34):
        d.box(x, 1, z, x, z - 30, z, "wood")
        d.set(x, z - 29, z, "wood_fence")
d.box(20, GALLERY + 1, 35, 23, GALLERY + 1, 35, "wood_fence")
d.clear(21, 1, 29, 22, 2, 29)                                 # a wicket for whoever had won
d.set(21, 1, 29, "wood_fence_gate[facing=south,open=false]")
d.set(22, 1, 29, "wood_fence_gate[facing=south,open=false]")

# ---------------------------------------------------------------- outer walls: piers on the corners, a band of windows

for x, z, r in everywhere(12, 12):
    d.set(x, GALLERY, z, "accent")
    d.set(x, 10, z, "trim")
for a in (17, 18, 21, 22, 25, 26):
    for lo in (6,):
        for s in ("n", "s", "w", "e"):
            at = {"n": (a, 12), "s": (a, 37), "w": (9, a + 3), "e": (34, a + 3)}[s]
            d.box(at[0], lo + 1, at[1], at[0], lo + 2, at[1], "glass_pane")
for x, z in ((11, 17), (12, 16), (14, 14), (11, 32), (12, 33), (14, 35), (32, 17), (31, 16), (29, 14), (32, 32), (31, 33), (29, 35)):
    if ring(x, z) == 12:
        d.box(x, 7, z, x, 8, z, "glass_pane")
for a in (16, 19, 24, 27):                                   # piers
    d.box(a, 1, 11, a, 9, 11, "accent") if a in (16, 27) else None
    d.box(a, 1, 38, a, 9, 38, "accent") if a in (16, 27) else None
for a in (19, 24, 30):
    d.box(8, 1, a, 8, 9, a, "accent")
    d.box(35, 1, a, 35, 9, a, "accent")

# ---------------------------------------------------------------- roof in two tiers, a lantern, and the bull

for x, z, r in everywhere(8, 13):
    half_slab(x, z, 10, 13 - r)
    if r == 13:
        d.set(x, 10, z, slab("trim"))
for x, z, r in everywhere(7, 7):                             # clerestory
    d.box(x, 12, z, x, 15, z, "wall")
    corner = abs(abs(x - CX) - abs(z - CZ)) in (4, 5)
    if not corner:
        d.box(x, 13, z, x, 14, z, "glass_pane")
for x, z, r in everywhere(0, 8):
    half_slab(x, z, 15, 8 - r)
    if r == 8:
        d.set(x, 15, z, slab("trim"))
for x, z in ((14, 21), (14, 28), (29, 21), (29, 28), (18, 32), (25, 32), (18, 17), (25, 17)):     # posts that carry it
    top = 12
    d.box(x, 1 if stage(x, z) else ring(x, z) - 4, z, x, top, z, "wood_beam")
for x, z, r in everywhere(8, 8):
    d.set(x, 11, z, log("wood_beam", "x" if outward(x, z) in ("north", "south") else "z"))
for x in (18, 25):                                           # tie beams with lamps over the ring
    d.box(x, 12, 18, x, 12, 31, "wood_beam[axis=z]")
for x in (19, 24):
    for z in (22, 27):
        d.set(x, 12, z, "wood_beam[axis=x]")
        d.set(x, 11, z, "redstone_lamp")
d.box(20, 18, 23, 23, 20, 26, "wall")                         # ventilator
d.clear(20, 18, 23, 23, 20, 26)
for x in (20, 23):
    for z in (23, 26):
        d.box(x, 18, z, x, 21, z, "wood_beam")
for x, z in ((21, 23), (22, 23), (21, 26), (22, 26), (20, 24), (20, 25), (23, 24), (23, 25)):
    for y in (19, 20, 21):
        d.set(x, y, z, "wood_fence")
d.hip_roof(19, 22, 24, 27, 22)
d.box(21, 24, 24, 22, 25, 25, "accent")
BULL = ["....####.......",
        "..###########..",
        "##############.",
        "###############",
        "###.#########.#",
        ".##.#########.#",
        "....#########.#",
        "....##.#..##.#.",
        "....##.....##..",
        "....#......#...",
        "...##.....##..."]
for row, line in enumerate(BULL):
    for col, mark in enumerate(line):
        if mark == "#":
            y = 25 + len(BULL) - row
            d.set(14 + col, y, 24, "cut_copper")
            if 1 < row < 6 and 4 < col < 12:                 # a chest and a belly
                d.set(14 + col, y, 23, "cut_copper")
                d.set(14 + col, y, 25, "cut_copper")
for z in (23, 25):
    d.set(16, 34, z, "smooth_quartz")
    d.set(16, 35, z + (z - 24), "smooth_quartz")
    d.set(16, 34, z + (z - 24), "smooth_quartz")

d.box(22, 26, 24, 22, 29, 24, "wood_beam")

# Up to the lantern: rungs on a post, along the lamp beams, up the king post, and the whole county lies below
d.box(18, 5, 18, 18, 11, 18, "wood_beam")
d.box(18, 5, 19, 18, 12, 19, "ladder[facing=south]")
d.box(18, 12, 24, 25, 12, 25, "wood")
d.box(22, 13, 24, 22, 18, 24, "wood_beam")
d.box(20, 18, 23, 23, 18, 26, "wood")
for x in (20, 23):
    for z in (23, 26):
        d.set(x, 18, z, "wood_beam")
d.box(21, 13, 24, 21, 18, 24, "ladder[facing=west]")
d.set(22, 19, 25, "loot:treasure[facing=west]")
d.set(22, 19, 24, "candle[candles=1,lit=false]")

# ---------------------------------------------------------------- the animals' side: two passages, the box above them

d.box(17, 0, 12, 26, 0, 20, "coarse_dirt")
for x in (17, 26):
    d.box(x, 1, 13, x, 3, 19, "wood")
d.box(17, BOX, 13, 26, BOX, 19, "floor")
for x in (20, 23):
    d.box(x, 1, 13, x, 3, 19, "wood")
for a in (18, 24):                                           # through the wall and into the ring
    d.clear(a, 1, 12, a + 1, 3, 12)
    d.set(a, 1, 20, "wood_fence_gate[facing=south,open=false]")
    d.set(a + 1, 1, 20, "wood_fence_gate[facing=south,open=false]")
    d.set(a, 1, 12, "wood_fence_gate[facing=south,open=true]")
    d.set(a + 1, 1, 12, "wood_fence_gate[facing=south,open=true]")
d.clear(18, 2, 20, 19, 3, 20)
d.clear(24, 2, 20, 25, 3, 20)
d.box(20, 0, 13, 23, 0, 19, "floor")
d.box(20, 1, 20, 23, 3, 20, "wood")
d.set(17, 1, 20, "wood"); d.set(26, 1, 20, "wood")
d.box(17, 2, 20, 17, 3, 20, "wood"); d.box(26, 2, 20, 26, 3, 20, "wood")
d.clear(20, 1, 13, 20, 2, 13)                                 # the clerk's cubby under the stairs
d.clear(23, 1, 13, 23, 2, 13)
d.flight(22, 1, 18, "north", 4)
d.set(21, 1, 19, "loot:office[facing=north]")
d.set(22, 1, 19, "barrel[facing=up]")
d.set(21, 1, 17, stairs("wood", "south"))
# The box: panelled front, three desks, the hammer, and the board with lot and price
d.box(17, BOX, 20, 26, BOX, 20, "trim")
d.box(17, BOX + 1, 20, 26, BOX + 1, 20, "wood")
d.box(17, BOX + 1, 19, 17, BOX + 1, 19, "wood")
d.box(26, BOX + 1, 19, 26, BOX + 1, 19, "wood")
d.set(21, BOX + 2, 20, "bell[attachment=floor,facing=south]")
d.set(22, BOX + 2, 20, "heavy_core")
d.set(19, BOX + 2, 20, "candle[candles=3,lit=false]")
d.set(24, BOX + 2, 20, "potted_dandelion")
for x, kind in ((19, "wood"), (21, "crimson"), (24, "wood")):
    d.set(x, BOX + 1, 18, stairs(kind, "north"))
d.box(23, BOX + 1, 15, 23, BOX + 1, 18, "wood_fence")
d.box(21, BOX + 1, 15, 21, BOX + 1, 18, "wood_fence")
d.set(21, BOX + 1, 18, stairs("crimson", "north"))
d.box(18, 12, 20, 25, 12, 20, "wood_beam[axis=x]")
d.box(19, 9, 20, 24, 11, 20, "black_terracotta")            # lot board: number and price
for x, y in ((20, 10), (22, 10), (23, 10)):
    d.set(x, y, 20, "redstone_lamp" if x < 21 else "white_concrete")
d.box(17, BOX + 1, 13, 18, BOX + 2, 13, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]")
d.set(25, BOX + 1, 13, "barrel[facing=south]")
d.set(26, BOX + 1, 13, "barrel[facing=south]")

# The last lot: a piano, with its stool
d.box(20, 1, 24, 22, 1, 24, "polished_blackstone")
d.box(20, 2, 24, 22, 2, 24, "note_block")
d.box(20, 1, 25, 22, 1, 25, "smooth_quartz_slab[type=top]")
d.set(20, 3, 24, "candle[candles=1,lit=false]")
d.set(22, 3, 24, "potted_azure_bluet")
d.set(21, 1, 26, "crimson_slab[type=bottom]")

# Under the benches: corridor with posters, spittoon, benches; lavatories on the west side
for x, z in ((11, 23), (11, 27), (32, 23), (32, 27)):
    if ring(x, z) in (10, 11):
        d.set(x, 4, z, "redstone_lamp")
for z in (22, 23, 26, 27):
    d.set(33, 1, z, stairs("wood", "east"))
for z, colour in ((22, "yellow"), (24, "light_blue"), (26, "red"), (28, "lime")):
    d.box(31, 2, z, 31, 3, z, colour + "_terracotta") if ring(31, z) == 9 else None
for z in (20, 24, 28):                                       # two cabins
    d.box(10, 1, z, 11, 4, z, "white_terracotta")
for z in (21, 25):
    d.box(11, 1, z, 11, 4, z + 2, "white_terracotta")
    d.box(12, 1, z - 1, 12, 4, z + 3, None)
d.clear(10, 1, 20, 11, 4, 28)
for z in (20, 24):
    d.box(10, 1, z, 10, 4, z, "white_terracotta")
    d.set(10, 1, z - 1 if z == 24 else z + 1, "smooth_quartz_stairs[facing=west]")
d.set(10, 1, 25, "water_cauldron[level=1]")
d.set(10, 1, 22, "smooth_quartz_stairs[facing=west]")

# ---------------------------------------------------------------- porch, with horns over the door

d.clear(20, 1, 37, 23, 3, 37)
for x, hinge in ((21, "left"), (22, "right")):
    d.door(x, 1, 37, "north", hinge=hinge, open=True)
d.box(20, 1, 37, 20, 3, 37, "wood")
d.box(23, 1, 37, 23, 3, 37, "wood")
d.box(21, 3, 37, 22, 3, 37, "glass_pane")
for x in (18, 25):
    for z in (40,):
        d.box(x, 1, z, x, 4, z, "wood_beam")
        d.set(x, 1, z, "foundation")
d.box(18, 5, 38, 25, 5, 40, None)
d.gable_roof(17, 38, 26, 41, 5, ridge="z", gable=None)
for x in range(19, 25):
    d.box(x, 5, 40, x, 5 + min(x - 18, 25 - x) - 1, 40, "wood")
d.box(18, 5, 38, 18, 5, 40, "wood_beam[axis=z]")
d.box(25, 5, 38, 25, 5, 40, "wood_beam[axis=z]")
HORN = [(21, 10), (22, 10), (20, 10), (23, 10), (19, 10), (24, 10), (18, 11), (25, 11), (18, 12), (25, 12), (19, 13), (24, 13)]
for x, y in HORN:
    d.set(x, y, 41, "smooth_quartz")
d.box(21, 8, 41, 22, 10, 41, "smooth_quartz")
d.box(21, 7, 41, 22, 7, 41, "black_concrete")
d.box(21, 7, 41, 22, 9, 41, "smooth_quartz")
d.box(21, 6, 41, 22, 6, 41, "wood_beam")
d.box(21, 9, 40, 22, 11, 40, "wood")
d.set(20, 9, 41, "black_concrete"); d.set(23, 9, 41, "black_concrete")
for x in (19, 24):
    d.set(x, 1, 38, "barrel[facing=up]")
    d.set(x, 2, 38, "potted_" + ("poppy" if x == 19 else "cornflower"))
d.box(12, 1, 42, 16, 1, 42, "wood_fence")                     # hitching rail and trough
d.box(28, 1, 42, 31, 1, 42, "water_cauldron[level=2]")

# ---------------------------------------------------------------- the two wings: canteen and office

def wing(x1, x2, z1, z2, floor):
    """A low building that leans against the octagon. Its roof falls away towards the street."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if ring(x, z) < 13:
                continue
            edge = x in (x1, x2) or z in (z1, z2)
            d.set(x, 0, z, "foundation" if edge else floor)
            d.clear(x, 1, z, x, 4, z)
            if edge:
                d.box(x, 1, z, x, 5 + (z2 - z) // 4, z, "wall")
                d.set(x, 1, z, "foundation")
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if 0 <= x < S and ring(x, z) >= 13:
                d.clear(x, 6 + (z2 + 1 - z) // 4, z, x, 9, z)
                half_slab(x, z, 5, (z2 + 1 - z) // 2 + 1)
                if z == z2 + 1 or x in (x1 - 1, x2 + 1) and z % 3 == 0:
                    d.set(x, 5 + ((z2 + 1 - z) // 2 + 1) // 2, z, "trim" if z != z2 + 1 else slab("trim", top=True))


CZ2 = 39
wing(1, 14, 31, CZ2, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "green_terracotta")
wing(29, 41, 30, CZ2, "floor")
for x, z, r in everywhere(12, 12):                             # plaster where the slanting wall shows inside
    if z >= 32 and (x < 14 or x > 29):
        d.box(x, 1, z, x, 4, z, "white_terracotta")
        d.set(x, 1, z, "green_terracotta" if x < 14 else "light_gray_terracotta")
# Doors from the ring's corridor through the slanting wall
for x, z in ((12, 33), (12, 34), (13, 34), (13, 35), (11, 33), (11, 32), (12, 32), (13, 33), (14, 34)):
    if ring(x, z) == 12:
        d.clear(x, 1, z, x, 3, z)
        d.set(x, 0, z, "floor")
for x, z in ((31, 33), (31, 34), (30, 34), (30, 35), (32, 33), (32, 32), (31, 32), (30, 33), (29, 34)):
    if ring(x, z) == 12:
        d.clear(x, 1, z, x, 3, z)
        d.set(x, 0, z, "floor")
# Canteen
d.box(3, 2, CZ2, 5, 3, CZ2, "glass_pane")
d.box(8, 2, CZ2, 10, 3, CZ2, "glass_pane")
for x in (2, 6, 7, 11):
    d.set(x, 1, CZ2 + 1, "accent"); d.set(x, 2, CZ2 + 1, "accent"); d.set(x, 3, CZ2 + 1, "accent"); d.set(x, 4, CZ2 + 1, "accent")
d.box(1, 2, 33, 1, 3, 34, "glass_pane")
d.clear(14, 1, 38, 14, 2, 38)
d.door(14, 1, 38, "west")
d.set(13, 1, CZ2, "wall")
for x in (4, 7, 10):                                         # long tables with checked cloths
    for z in (37, 38):
        d.set(x, 1, z, "wood_fence")
        d.set(x, 2, z, "red_carpet" if (x + z) % 2 else "white_carpet")
        d.set(x - 1, 1, z, stairs("wood", "west"))
        d.set(x + 1, 1, z, stairs("wood", "east"))
d.box(2, 1, 35, 8, 1, 35, "wood")                             # counter; the kitchen behind
d.box(2, 2, 35, 6, 2, 35, "smooth_quartz_slab[type=bottom]")
d.clear(8, 1, 35, 8, 1, 35)
d.set(5, 3, 35, None)
d.set(3, 3, 35, None)
for x, block in ((2, "smoker[facing=south]"), (3, "smoker[facing=south]"), (4, "water_cauldron[level=1]"), (5, "wood"), (6, "loot:kitchen[facing=south]")):
    d.set(x, 1, 32, block)
d.set(5, 2, 32, "cake[bites=2]")
d.box(2, 3, 32, 3, 3, 32, "iron_bars")
d.box(4, 3, 32, 6, 3, 32, "wood_slab[type=bottom]")
d.box(2, 5, 32, 2, 10, 32, "bricks")                          # stove pipe of the kitchen
d.set(2, 11, 32, "brick_wall")
d.set(5, 5, 37, "redstone_lamp"); d.set(9, 5, 37, "redstone_lamp")
d.set(2, 1, 36, "heavy_core")                                 # the dog's bowl, and its blanket by the stove
d.set(7, 1, 32, "brown_carpet")
table(9, 1, 33); d.set(8, 1, 33, stairs("wood", "west")); d.set(9, 1, 34, stairs("wood", "south"))
d.set(12, 1, 38, "jukebox"); d.set(12, 2, 38, "potted_allium")
d.set(1, 2, 37, "glass_pane"); d.set(1, 3, 37, "glass_pane")
# Office: the cashier's window, desks, the safe, and the champion of the best year, stuffed
d.box(32, 2, CZ2, 34, 3, CZ2, "glass_pane")
d.box(37, 2, CZ2, 39, 3, CZ2, "glass_pane")
for x in (31, 35, 36, 40):
    d.box(x, 1, CZ2 + 1, x, 4, CZ2 + 1, "accent")
d.box(41, 2, 36, 41, 3, 37, "glass_pane")
d.box(41, 2, 32, 41, 3, 33, "glass_pane")
d.door(29, 1, 38, "east")
d.box(36, 1, 31, 36, 4, 38, "white_terracotta")
d.clear(36, 1, 37, 36, 2, 37)
d.set(36, 1, 34, "wood"); d.clear(36, 2, 34, 36, 3, 34); d.set(36, 2, 34, "iron_bars")
d.box(37, 1, 33, 37, 1, 35, None)
d.set(37, 1, 34, stairs("wood", "east"))
d.box(39, 1, 34, 40, 1, 34, "wood_slab[type=top]")
d.set(40, 2, 34, "candle[candles=2,lit=false]")
d.set(39, 1, 33, stairs("wood", "north"))
d.set(40, 1, 38, "loot:office[facing=west]")
d.set(40, 1, 37, "bookshelf"); d.set(40, 2, 37, "bookshelf");
d.box(38, 1, 38, 38, 2, 38, "iron_block")                     # the safe
d.set(38, 1, 37, None)
d.set(38, 2, 37, button("north", "stone"))
d.box(37, 1, 31, 40, 1, 31, "wood_slab[type=top]")            # weighing desk under its window
d.box(37, 2, 30, 40, 3, 30, "glass_pane")
d.box(37, 0, 32, 40, 0, 33, "floor")
for x in range(31, 35):                                      # the champion on his red cloth
    d.set(x, 1, 37, "red_carpet")
    d.set(x, 2, 37, "brown_terracotta")
    d.set(x, 3, 37, "brown_terracotta" if x > 31 else "white_terracotta")
for x in (31, 34):
    d.set(x, 1, 37, "brown_terracotta")
d.set(30, 3, 37, "white_terracotta")
d.set(30, 3, 36, "smooth_quartz_slab[type=top]")
d.set(30, 3, 38, "smooth_quartz_slab[type=top]")
d.set(33, 4, 37, "blue_carpet")
d.box(33, 1, 31, 34, 1, 31, stairs("wood", "north"))
d.set(35, 1, 31, "potted_fern"); d.set(35, 1, 35, "loot:books[facing=west]")
d.box(33, 1, 32, 35, 1, 33, "light_gray_carpet")
d.box(33, 1, 35, 34, 1, 35, "wood_fence")
d.set(32, 5, 37, "redstone_lamp"); d.set(38, 5, 37, "redstone_lamp")

# ---------------------------------------------------------------- weighbridge, its great dial, and the lorry on it

d.box(35, 0, 13, 42, 0, 29, lambda x, y, z: "gravel" if (x * 3 + z * 5) % 7 else "cobbles")
d.box(36, 0, 15, 41, 0, 28, "stone_bricks")
d.box(37, 0, 16, 40, 0, 27, "iron_block")
for x in range(35, 42):
    for y in range(6, 13):
        r = math.hypot(x - 38, y - 9)
        if r <= 3.4:
            d.set(x, y, 30, "accent")
            for z in (29, 31):
                d.set(x, y, z, "white_concrete" if r < 2.6 else "trim")
d.box(37, 5, 30, 39, 6, 30, "accent")
for x, y in ((38, 9), (39, 10), (40, 10)):
    for z in (29, 31):
        d.set(x, y, z, "red_concrete" if x > 38 else "black_concrete")
for x, y in ((38, 11), (36, 9), (40, 8), (38, 7)):
    d.set(x, y, 28, button("north"))
    d.set(x, y, 32, button("south"))


def cattle_truck(x, z):
    """A small lorry with slatted sides, facing south."""
    for a in range(4):
        d.box(x + a, 2, z, x + a, 2, z + 7, "gray_concrete")
        d.box(x + a, 2, z + 8, x + a, 4, z + 10, "light_blue_concrete")
        d.box(x + a, 3, z + 10, x + a, 4, z + 10, "black_stained_glass")
        d.set(x + a, 1, z + 10, "light_gray_concrete")
        d.set(x + a, 5, z + 8, slab("wood"))
        d.set(x + a, 5, z + 9, "smooth_quartz_slab[type=bottom]")
    d.clear(x + 1, 3, z + 8, x + 2, 4, z + 9)
    for a in (0, 3):
        for b in (1, 2, 9):
            d.set(x + a, 1, z + b, "black_concrete")
        d.set(x + a, 3, z + 9, "black_stained_glass"); d.set(x + a, 4, z + 9, "black_stained_glass")
        for b in range(0, 8):
            d.set(x + a, 3, z + b, "wood"); d.set(x + a, 4, z + b, "wood_fence"); d.set(x + a, 5, z + b, "wood")
        d.set(x + a, 2, z + 10, "chiseled_quartz_block")
    d.box(x + 1, 3, z + 7, x + 2, 5, z + 7, "wood")
    d.set(x + 1, 3, z + 5, "hay_block"); d.set(x + 2, 3, z + 5, "hay_block")
    d.set(x + 2, 3, z + 4, "loot:tools[facing=north]")
    d.box(x + 1, 1, z - 1, x + 2, 1, z - 1, stairs("wood", "south"))      # its ramp is down
    d.box(x + 1, 1, z, x + 2, 1, z, "wood")
    d.box(x + 1, 2, z, x + 2, 2, z, stairs("wood", "south"))


cattle_truck(37, 16)

# ---------------------------------------------------------------- pens

def fence(x1, z1, x2, z2):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            post = (x - x1 + z - z1) % 5 == 0 or (x, z) == (x2, z2)
            if ring(x, z) > 12:
                d.set(x, 1, z, "wood_log" if post else "wood_fence")
                if post:
                    d.set(x, 2, z, "wood_fence")


ALLEY = (5, 6)
fence(1, 0, 41, 0)
fence(1, 4, 36, 4)
fence(1, 7, 14, 7)
fence(29, 7, 41, 7)
for x in range(1, 42, 5):
    fence(x, 0, x, 4) if x < 40 else fence(x, 0, x, 3)
for x in (1, 7, 13):
    fence(x, 7, x, 12)
for x in (30, 36, 42):
    fence(x, 7, x, 12)
fence(1, 12, 9, 12); fence(34, 12, 42, 12)
fence(15, 7, 15, 11); fence(28, 7, 28, 11)
for z in (18, 24, 30):
    fence(0, z, 7, z)
fence(0, 12, 0, 30)
fence(7, 12, 7, 30)
for x in (3, 8, 13, 18, 23, 28, 33):                         # gates, some still shut
    d.set(x, 1, 4, f"wood_fence_gate[facing=south,open={str(x % 2 == 0).lower()}]")
for x in (4, 10, 33, 39):
    d.set(x, 1, 7, f"wood_fence_gate[facing=south,open={str(x % 3 == 0).lower()}]")
for z in (15, 21, 27):
    d.set(7, 1, z, f"wood_fence_gate[facing=east,open={str(z != 21).lower()}]")
    d.set(7, 2, z, None)
d.set(4, 1, 12, "wood_fence_gate[facing=south,open=true]")
for x in (3, 8, 13, 18, 23, 28, 33):                         # lot numbers on the posts
    d.set(x + 1, 2, 4, "wood_sign[rotation=0]") if d.get(x + 1, 2, 4) is None and d.get(x + 1, 1, 4) else None

# Lots 1 to 7 along the north: one family's bedroom, somebody's kitchen, a study, a nursery ...
d.bed(3, 1, 2, "north", "pink"); d.bed(4, 1, 2, "north", "pink")
d.box(2, 1, 1, 2, 2, 1, "wood"); d.set(5, 1, 1, "barrel[facing=up]"); d.set(5, 2, 1, "candle[candles=2,lit=false]")
d.set(5, 1, 3, "loot:home[facing=north]")
d.set(7, 1, 1, "smoker[facing=south]"); d.set(8, 1, 1, "cauldron"); d.set(9, 1, 1, "crafting_table"); d.set(9, 2, 1, "decorated_pot")
table(9, 1, 3); d.set(10, 1, 3, stairs("wood", "east"))
for x, y in ((12, 1), (13, 1), (12, 2), (15, 1)):
    d.set(x, y, 1, "bookshelf")
d.set(14, 1, 1, "lectern[facing=south]"); d.set(12, 1, 3, stairs("dark_oak", "west")); d.set(15, 1, 2, "light_blue_glazed_terracotta")
d.box(17, 1, 1, 18, 1, 1, "hay_block"); d.set(20, 1, 1, "water_cauldron[level=3]"); d.set(20, 1, 2, "hay_block"); d.set(17, 2, 1, "hay_block")
for x, y, colour in ((22, 1, "red"), (23, 1, "yellow"), (22, 2, "lime"), (25, 1, "light_blue")):
    d.set(x, y, 1, colour + "_wool")
d.bed(25, 1, 3, "north", "light_blue"); d.set(22, 1, 3, "wood_slab[type=bottom]")
for x in (27, 28, 30):                                       # a lifetime's worth of clocks
    d.box(x, 1, 1, x, 2, 1, "dark_oak_planks"); d.set(x, 3, 1, "chiseled_quartz_block")
    d.set(x, 2, 2, button("south", "oak"))
d.set(32, 1, 1, "cauldron"); d.box(33, 1, 1, 34, 1, 1, "smooth_quartz_slab[type=bottom]"); d.set(35, 1, 1, "barrel[facing=up]"); d.set(35, 1, 2, "white_wool")
d.set(37, 1, 1, "hay_block"); d.set(38, 1, 1, "hay_block"); d.set(37, 2, 1, "hay_block"); d.set(37, 1, 2, "hay_block")
# South-west: sofas round a carpet, set out as if at home. South-east: ordinary pens
d.box(9, 1, 11, 11, 1, 11, stairs("warped", "south"))
d.box(9, 1, 9, 11, 1, 10, "magenta_carpet"); d.set(8, 1, 9, stairs("warped", "west")); d.set(12, 1, 9, "jukebox"); d.set(8, 1, 11, "potted_fern")
d.box(2, 1, 11, 3, 1, 11, "hay_block"); d.set(6, 1, 11, "water_cauldron[level=2]")
d.box(31, 1, 11, 32, 1, 11, "hay_block"); d.set(35, 1, 8, "cauldron")
d.set(41, 1, 11, "hay_block"); d.set(41, 2, 11, "hay_block"); d.set(40, 1, 11, "hay_block"); d.set(37, 1, 11, "water_cauldron[level=2]")
# West: a shed over two pens. In the first, someone moved in among the straw and stayed a while
for x in range(0, 7):
    for z in range(12, 25):
        half_slab(x, z, 5, x // 2)
for x, top in ((0, 4), (6, 5)):
    for z in (12, 18, 24):
        d.box(x, 1, z, x, top, z, "wood_log")
d.box(0, 1, 13, 0, 3, 17, "wood")
d.set(0, 2, 15, "glass_pane")
d.box(1, 1, 18, 5, 2, 18, "wood")
d.bed(1, 1, 14, "north", "brown")
d.set(2, 1, 13, "hay_block"); d.set(3, 1, 13, "hay_block"); d.set(2, 2, 13, "potted_oxeye_daisy")
d.set(3, 1, 15, "campfire[lit=false]")
d.set(1, 1, 17, "loot:home[facing=north]"); d.set(2, 1, 17, "barrel[facing=up]"); d.set(4, 1, 17, stairs("wood", "south"))
d.set(1, 3, 17, "wood_slab[type=top]"); d.set(1, 4, 17, "flower_pot")
for z in (19, 20, 23):
    d.set(1, 1, z, "hay_block")
d.set(1, 2, 19, "hay_block"); d.set(5, 1, 23, "water_cauldron[level=3]")
d.box(1, 1, 29, 3, 1, 29, "wood_slab[type=top]"); d.set(1, 1, 26, "hay_block")

# ---------------------------------------------------------------- walkways above the pens

d.box(6, WALK, 5, 36, WALK, 6, "wood")
d.flight(2, 1, 5, "east", 4, width=2)
for x in range(6, 37):
    for z, out in ((4, "n"), (7, "s")):
        if not (z == 7 and x in (13, 14, 29, 30)):
            d.set(x, WALK + 1, z, "wood_fence")
            d.set(x, WALK, z, "wood_slab[type=top]")
for z in (4, 5, 6, 7):
    d.set(37, WALK + 1, z, "wood_fence"); d.set(37, WALK, z, "wood_slab[type=top]")
for x in (6, 12, 18, 25, 31, 36):
    d.box(x, 1, 4, x, WALK, 4, "wood_beam")
    d.box(x, 1, 7, x, WALK, 7, "wood_beam")
for a, b in ((13, 14), (29, 30)):                            # two bridges to the gallery
    for x in (a, b):
        for z in range(7, 18):
            if ring(x, z) > 12:
                d.set(x, WALK, z, "wood")
            elif ring(x, z) == 12:
                d.set(x, WALK, z, "wood"); d.clear(x, WALK + 1, z, x, WALK + 3, z)
    for x in (a - 1, b + 1):
        for z in range(8, 18):
            if ring(x, z) > 12:
                d.set(x, WALK, z, "wood_slab[type=top]")
                d.set(x, WALK + 1, z, "wood_fence")
    d.box(a if a > 20 else b, 1, 11, a if a > 20 else b, 3, 11, "wood_beam")
for x in (9, 21, 33):                                        # crooks and a bench for those who only came to look
    d.set(x, WALK + 1, 5, stairs("wood", "north"))

# ---------------------------------------------------------------- loading ramps on the east side

for z in ALLEY:
    d.set(38, 1, z, slab("cobbles"))
    d.set(39, 1, z, "cobbles")
    d.set(40, 1, z, "cobbles"); d.set(40, 2, z, slab("cobbles"))
    d.set(41, 1, z, "cobbles"); d.set(41, 2, z, "cobbles")
    d.set(42, 1, z, "cobbles"); d.set(42, 2, z, "cobbles")
for x in range(38, 43):
    for z in (4, 7):
        d.box(x, 1, z, x, 1 + (x > 39), z, "wood")
        d.set(x, 2 + (x > 39), z, "wood_fence")
d.box(43, 0, 3, 43, 0, 9, "gravel")

d.save()
