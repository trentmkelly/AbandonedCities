"""A country grain elevator: a tall crib of planks with sloping shoulders and a cupola, seen from far across the fields.

Trucks weigh in beside the office, tip through the grating in the drive shed, and the leg lifts the grain to the top,
from where spouts lead it to four bins, two steel silos and the wagon on the siding.
Inside: work floor (0), bin floors (7, 14, 20), distribution deck (25) and the leg head (30), where somebody kept watch.
A stair winds round the taller silo to the bin floor on layer 14.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("grain_elevator", "Grain elevator", world="town", entrance=21)
S = d.size
rnd = d.random
X1, X2, Z1, Z2 = 11, 23, 9, 19          # the tower; its aisle runs along x 16-18
MID = 17
DECK, HEAD = 25, 30
METAL, METAL_2, RUST = "light_gray_concrete", "polished_andesite", "waxed_exposed_cut_copper"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def pipe(x1, y1, z1, x2, y2, z2, block):
    """A slanting pipe whose blocks all share a face with the next."""
    steps = 60
    last = (x1, y1, z1)
    d.set(*last, block)
    for i in range(1, steps + 1):
        aim = [round(a + (b - a) * i / steps) for a, b in ((x1, x2), (y1, y2), (z1, z2))]
        for axis in (0, 2, 1):
            if last[axis] != aim[axis]:
                last = tuple(aim[k] if k == axis else last[k] for k in range(3))
                d.set(*last, block)


# ---------------------------------------------------------------- the ground

def ground(x, y, z):
    if z <= 4 - (x % 5 == 2):
        return "gravel" if 0 < z or x % 3 else "coarse_dirt"
    if 4 <= x <= 9 and z >= 4 or x <= 9 and 4 <= z <= 7 and x + z > 6:        # the drive: in at the south, out at the west
        return "dirt_path" if x in (5, 8) else "gravel"
    edge = min(x, S - 1 - x) + (rnd.random() < 0.4)
    if edge < 2:
        return "grass"
    if x >= 24 and (z >= 29 or z < 6):
        return "grass"
    return rnd.choice(["gravel", "gravel", "coarse_dirt", "gravel", "dirt_path"]) if 10 <= x <= 25 or z > 27 else rnd.choice(["coarse_dirt", "grass"])


d.box(0, 0, 0, S - 1, 0, S - 1, ground)

# ---------------------------------------------------------------- the siding, with a wagon waiting for its load

for x in range(0, 33):
    if x % 2 == 0:
        d.box(x, 0, 1, x, 0, 3, log("wood_beam", "z"))
    d.set(x, 1, 2, "rail[shape=east_west]")
d.box(33, 1, 1, 33, 1, 3, "wood_beam[axis=z]")            # buffer stop
d.box(33, 2, 1, 33, 2, 3, "wood_beam[axis=z]")
d.box(34, 1, 2, 34, 1, 2, stairs("wood", "west"))
d.set(32, 2, 1, trap("iron", "west", open=True))
d.set(32, 2, 3, trap("iron", "west", open=True))
for x in (13, 14, 20, 21):
    for z in (1, 3):
        d.set(x, 1, z, "polished_blackstone")
    d.set(x, 1, 2, "polished_blackstone")
d.box(12, 2, 1, 22, 2, 3, "gray_concrete")
d.walls(12, 3, 1, 22, 5, 3, lambda x, y, z: "brown_terracotta" if x % 2 == 0 else RUST)
d.box(13, 3, 2, 21, 4, 2, "hay_block")
d.box(18, 5, 2, 18, 5, 2, "hay_block")
for x in (11, 23):
    d.set(x, 2, 2, "gray_concrete")
d.box(24, 1, 2, 24, 1, 2, "rail[shape=east_west]")
for y in (2, 3, 4, 5):
    d.set(23, y, 3, "ladder[facing=east]")
d.set(23, 1, 3, "ladder[facing=east]")
d.set(22, 1, 3, "gray_concrete")

# ---------------------------------------------------------------- the tower


def wing(x):
    """Layer of the shoulders above this column."""
    return DECK + min(x - (X1 - 1), (X2 + 1) - x)


d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
d.box(X1 + 1, 0, Z1 + 1, X2 - 1, 0, Z2 - 1, "floor")
d.walls(X1, 1, Z1, X2, DECK, Z2, "wood")
d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
for z in (Z1, Z2):
    for x in range(X1, X2 + 1):
        d.box(x, DECK + 1, z, x, max(wing(x) - 1, DECK + 1), z, "wood")
    d.clear(X1, DECK + 1, z, X1, DECK + 1, z)
    d.clear(X2, DECK + 1, z, X2, DECK + 1, z)
# Cupola, narrower than the body, as deep as it
d.box(14, DECK + 1, Z1, 20, 34, Z1, "wood")
d.box(14, DECK + 1, Z2, 20, 34, Z2, "wood")
d.box(14, 29, Z1, 14, 34, Z2, "wood")
d.box(20, 29, Z1, 20, 34, Z2, "wood")
for x in range(14, 21):
    top = 34 + min(x - 13, 21 - x)
    for z in (Z1, Z2):
        d.box(x, 34, z, x, top - 1, z, "wood")
# Floors
d.box(X1 + 1, 7, Z1 + 1, X2 - 1, 7, Z2 - 1, "floor")
for f in (14, 20):
    d.box(16, f, Z1 + 1, 18, f, Z2 - 1, "floor")
d.box(X1 + 1, DECK, Z1 + 1, X2 - 1, DECK, Z2 - 1, "floor")
d.box(15, HEAD, Z1 + 1, 19, HEAD, Z2 - 1, "floor")
# The frame outside: corner posts, and skirts of boards that throw a shadow
for x in (X1, X2):
    for z in (Z1, Z2):
        d.box(x, 2, z, x, DECK, z, "wood_beam")
for x in (14, 20):
    for z in (Z1, Z2):
        d.box(x, 29, z, x, 34, z, "wood_beam")
for y in (7, 14, 20):
    for z in (Z1, Z2):
        d.box(X1 + 1, y, z, X2 - 1, y, z, log("wood_beam", "x"))
    for x in (X1, X2):
        d.box(x, y, Z1 + 1, x, y, Z2 - 1, log("wood_beam", "z"))
for y in (7, 20):
    d.box(X1 - 1, y, Z1 - 1, X2 + 1, y, Z1 - 1, trap("wood", "north"))
    d.box(X1 - 1, y, Z2 + 1, X2 + 1, y, Z2 + 1, trap("wood", "south"))
    if y == 20:
        d.box(X1 - 1, y, Z1, X1 - 1, y, Z2, trap("wood", "west"))
        d.box(X2 + 1, y, Z1, X2 + 1, y, Z2, trap("wood", "east"))
# Two walls were mended with sheets of iron
for x1, y1, z1, x2, y2, z2 in ((X2, 21, 11, X2, 24, 13), (X2, 16, 14, X2, 18, 18), (X1, 15, 11, X1, 19, 13), (X1, 21, 15, X1, 23, 18), (12, 21, Z1, 14, 24, Z1)):
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: RUST if (x + z) % 3 else "brown_terracotta")

# Roofs
for z in range(Z1 - 1, Z2 + 2):
    for i in range(4):
        d.set(X1 - 1 + i, DECK + i, z, stairs("roof", "east"))
        d.set(X2 + 1 - i, DECK + i, z, stairs("roof", "west"))
        if i and Z1 <= z <= Z2:
            d.set(X1 - 1 + i, DECK + i - 1, z, "wood" if i > 1 or z in (Z1, Z2) else "wood_beam[axis=z]")
            d.set(X2 + 1 - i, DECK + i - 1, z, "wood" if i > 1 or z in (Z1, Z2) else "wood_beam[axis=z]")
    if Z1 < z < Z2:                                          # the shoulders are open to the deck below
        for x in (12, 13, 21, 22):
            d.clear(x, DECK + 1, z, x, wing(x) - 1, z)
d.gable_roof(13, Z1 - 1, 21, Z2 + 1, 34, ridge="z", gable=None)
d.set(MID, 39, Z1, "lightning_rod[facing=up]")
d.set(MID, 39, Z2, "lightning_rod[facing=up]")

# Painted on the side that faces the street, and on the back for the trains: one ear of wheat
EAR = ["...#...",
       "#..#..#",
       "##.#.##",
       ".#####.",
       "#..#..#",
       "##.#.##",
       ".#####.",
       "#..#..#",
       "##.#.##",
       ".#####.",
       "...|..."]
for z in (Z1, Z2):
    d.box(13, 8, z, 21, 19, z, lambda x, y, z: "white_concrete" if rnd.random() < 0.8 else "calcite")
    for row, line in enumerate(EAR):
        for i, mark in enumerate(line):
            if mark != ".":
                d.set(14 + i, 18 - row, z, "yellow_terracotta" if mark == "#" else "green_terracotta")

# Windows
for z in (Z1, Z2):
    d.box(16, 22, z, 18, 23, z, "glass_pane")
    d.box(16, 31, z, 18, 33, z, "glass_pane")
    d.set(MID, 36, z, "glass_pane")
    out = 1 if z == Z2 else -1
    d.box(15, 30, z + out, 19, 30, z + out, trap("wood", "south" if out > 0 else "north"))
    d.set(15, 31, z + out, trap("wood", "south" if out > 0 else "north", open=True))
    d.set(19, 31, z + out, trap("wood", "south" if out > 0 else "north", open=True))
    d.set(15, 32, z + out, trap("wood", "south" if out > 0 else "north", open=True))
    d.set(19, 32, z + out, trap("wood", "south" if out > 0 else "north", open=True))
for x in (14, 20):
    for z in (11, 14, 17):
        d.box(x, 31, z, x, 32, z, "glass_pane")

# ---------------------------------------------------------------- inside: aisle, bins, leg

for x in (15, 19):
    d.box(x, 8, Z1 + 1, x, DECK - 1, Z2 - 1, "wood")
    for z in (Z1 + 1, 14, Z2 - 1):
        d.box(x, 1, z, x, 6, z, "wood_beam")                 # posts carry the bins
        d.set(x, 6, z, "wood_beam[axis=z]")
d.box(12, 8, 14, 14, DECK - 1, 14, "wood")
d.box(20, 8, 14, 22, DECK - 1, 14, "wood")
for x in (15, 19):
    for f, colour in ((7, "lime_terracotta"), (14, "light_blue_terracotta"), (20, "yellow_terracotta")):
        d.box(x, f + 1, 12, x, f + 3, Z2 - 1, "white_terracotta")       # whitewash, with a stripe for each floor
        d.box(x, f + 2, 12, x, f + 2, Z2 - 1, colour)
# Hoppers hang from the bins
for x1 in (12, 20):
    for z1 in (10, 15):
        if (x1, z1) == (20, 15):
            continue
        for x in range(x1, x1 + 3):
            d.set(x, 6, z1, stairs("wood", "north", top=True))
            d.set(x, 6, z1 + 3, stairs("wood", "south", top=True))
        for z in (z1 + 1, z1 + 2):
            d.set(x1, 6, z, stairs("wood", "west", top=True))
            d.set(x1 + 2, 6, z, stairs("wood", "east", top=True))
            d.set(x1 + 1, 6, z, METAL)
        d.set(x1 + 1, 5, z1 + 1, "hopper[facing=down]")
d.box(12, 8, 10, 14, DECK - 1, 13, "hay_block")              # north-west: full to the brim
d.box(20, 8, 10, 22, 14, 13, "hay_block")                    # north-east: half full, and a way out to the silo
d.box(12, 8, 15, 14, 8, 18, "hay_block")                     # south-west: almost empty
# South-east: empty all the way down, with a soft landing. The crib has burst at the bottom.
d.clear(20, 7, 15, 22, DECK - 1, 18)
d.box(19, 1, 14, 19, 7, 18, "wood")
d.box(20, 1, 14, 22, 7, 14, "wood")
d.box(20, 0, 15, 22, 1, 18, "hay_block")
d.box(21, 2, 16, 22, 2, 18, "hay_block")
d.clear(19, 1, 16, 19, 3, 17)
d.set(19, 1, 16, "hay_block")
d.set(18, 1, 17, "hay_block[axis=x]")
d.set(18, 1, 16, "yellow_carpet")
d.set(17, 1, 17, "yellow_carpet")
d.set(18, 1, 18, "yellow_carpet")

# The leg: two casings with the belt in them, and the man-lift running between
for x in (16, 18):
    d.box(x, 1, 10, x, HEAD + 2, 10, lambda x, y, z: METAL_2 if y % 6 == 0 else METAL)
d.clear(MID, 1, 10, MID, HEAD, 10)
d.box(MID, 2, 10, MID, HEAD + 2, 10, "iron_chain[axis=y]")
d.set(MID, 1, 10, "smooth_stone_slab[type=bottom]")
for f in (14, DECK):
    d.set(MID, f + 1, 10, slab("wood"))                      # its little steps
for f in (7, 14, 20, DECK, HEAD):
    d.set(MID, f, 11, "yellow_terracotta")                   # mind the gap
d.box(16, HEAD + 3, 10, 18, HEAD + 3, 11, METAL)
d.set(MID, HEAD + 3, 11, "waxed_copper_grate")
# Ladders up the casings, a different side on each floor
last = 0
for f, x in ((7, 16), (14, 18), (20, 16), (DECK, 18), (HEAD, 16)):
    for y in range(last + 1, f + 1):
        d.set(x, y, 11, "ladder[facing=south]")
    last = f

# Work floor
d.box(X1, 1, 13, X1, 3, 15, "air")
for z in (12, 16):
    d.set(12, 1, z, "wood_beam")
d.clear(X1, 1, 13, X1, 3, 15)
d.clear(16, 1, Z2, 18, 3, Z2)
d.door(16, 1, Z2, "north", hinge="left", open=True)
d.set(16, 3, Z2, "glass_pane")
d.set(18, 3, Z2, "glass_pane")
d.box(18, 1, Z2, 18, 2, Z2, "wood")
d.set(MID, 3, Z2, "wood_beam[axis=x]")
d.clear(16, 1, Z2, 16, 2, Z2)
d.door(MID, 1, Z2, "north", open=True)
d.box(16, 1, Z2, 16, 2, Z2, "wood")
d.clear(20, 1, Z1, 21, 3, Z1)                                # sliding door to the siding
d.set(22, 1, 10, "barrel[facing=up]")
d.set(22, 2, 10, "barrel[facing=up]")
d.set(22, 1, 11, "barrel[facing=up]")
d.loot(22, 1, 13, "warehouse", "west")
d.set(12, 1, 10, "crafting_table")
d.set(13, 1, 10, "smithing_table")
d.loot(14, 1, 10, "tools", "south")
d.set(12, 1, 11, "grindstone[face=floor,facing=east]")
for z in (17, 18):                                           # sacks
    d.set(12, 1, z, "white_wool")
d.set(12, 2, 18, "white_wool_slab[type=bottom]")
d.set(13, 1, 18, "white_wool")
d.set(14, 1, 18, "white_wool_slab[type=bottom]")
d.box(20, 0, 10, 22, 0, 13, "smooth_stone")

# Bin floors: hatches at the level of the grain
d.clear(15, 8, 16, 15, 10, 16)                               # 7: into the nearly empty bin
d.loot(12, 9, 18, "warehouse", "north")
d.set(14, 9, 18, "composter[level=3]")
d.set(12, 9, 15, "yellow_carpet")
d.set(15, 9, 12, "glass")
d.set(19, 9, 12, "glass")
d.clear(19, 15, 12, 19, 16, 12)                              # 14: over the grain to the silo
d.clear(X2, 15, 11, X2, 16, 11)
d.set(15, 16, 12, "glass")
d.set(15, 16, 16, "glass")
d.set(19, 16, 16, "glass")
d.set(15, 22, 12, "glass")
d.set(19, 22, 16, "glass")
for f in (7, 14, 20):
    d.set(MID, f + (4 if f == 20 else 5 if f == 14 else 6), 15, "redstone_lamp")
d.set(16, 8, 18, "barrel[facing=up]")
d.set(18, 8, 18, "cauldron")
d.set(18, 15, 18, stairs("wood", "south"))
d.set(16, 15, 18, "lectern[facing=north]")
d.set(18, 21, 18, "barrel[facing=up]")
d.set(18, 21, 17, "white_wool_slab[type=bottom]")

# Distribution deck: a turning spout under the leg head, hatches over the bins, and a plank over the empty one
for x, z in ((13, 11), (13, 16), (21, 11)):
    for dx in (0, 1):
        for dz in (0, 1):
            d.set(x - dx + (x < MID), DECK + 1, z + dz, trap("wood", "north" if dz else "south"))
d.box(MID, DECK + 3, 14, MID, DECK + 4, 14, METAL)
d.line(16, DECK + 3, 13, 14, DECK + 1, 12, METAL)
d.line(18, DECK + 3, 13, 20, DECK + 1, 12, METAL)
d.line(16, DECK + 3, 15, 14, DECK + 1, 16, METAL)
d.clear(20, DECK, 15, 22, DECK, 17)
d.set(20, DECK, 16, slab("wood", top=True))
d.set(21, DECK, 16, slab("wood", top=True))                  # a diving board
d.set(19, DECK + 1, 15, "wood_fence")
d.set(19, DECK + 1, 17, "wood_fence")
d.set(22, DECK, 18, "floor")
for x, z in ((14, 13), (13, 13), (19, 12), (19, 13), (14, 15), (17, 15)):
    d.set(x, DECK + 1, z, "yellow_carpet")
d.loot(12, DECK + 1, 14, "tools", "east")
d.set(16, DECK + 1, 18, "barrel[facing=up]")

# Leg head: whoever stayed on kept watch from here
d.bed(15, HEAD + 1, 17, "south", "straw")
d.set(15, HEAD + 1, 15, "campfire[lit=false]")
d.set(15, HEAD, 15, "smooth_stone")
d.set(19, HEAD + 1, 18, "wood_beam[axis=x]")
d.set(19, HEAD + 2, 18, "flower_pot")
d.set(17, HEAD + 1, 17, stairs("wood", "north"))
d.set(19, HEAD + 1, 17, "cartography_table")
d.loot(19, HEAD + 1, 12, "treasure", "west")
d.set(19, HEAD + 1, 13, "bookshelf")
d.set(19, HEAD + 2, 13, "candle[candles=3,lit=false]")
d.set(18, HEAD + 1, 15, "lime_carpet")
d.set(17, HEAD + 1, 15, "lime_carpet")
d.set(18, HEAD + 1, 14, "lime_carpet")
d.set(17, HEAD + 1, 14, "lime_carpet")

# ---------------------------------------------------------------- drive shed, on the west side

d.box(4, 0, 9, 10, 0, 20, lambda x, y, z: "smooth_stone" if x in (5, 6, 9, 10) else "wood")
d.box(4, 0, 9, 4, 0, 20, "foundation")
d.box(6, -2, 13, 9, -1, 16, "hay_block")
d.box(6, -1, 13, 9, -1, 14, "air")
d.box(6, 0, 13, 9, 0, 16, "waxed_exposed_copper_grate")
d.walls(4, 1, 9, 4, 5, 20, "accent")
for z in (9, 13, 16, 20):
    d.box(4, 1, z, 4, 5, z, "wood_beam")
d.box(4, 3, 11, 4, 4, 11, "glass_pane")
d.box(4, 3, 14, 4, 4, 15, "glass_pane")
d.box(4, 3, 18, 4, 4, 18, "glass_pane")


def lean(x):
    """Height of the shed roof in halves."""
    return 12 + (x - 3)


for x in range(3, 11):
    h = lean(x)
    for z in range(8, 22):
        d.set(x, h // 2, z, slab("roof") if h % 2 == 0 else "roof")
    for z in (9, 20):
        if x > 3:
            d.box(x, 5, z, x, h // 2 - 1, z, "accent")
for z in (9, 20):
    d.box(10, 1, z, 10, 5, z, "wood_beam")
    d.box(4, 5, z, 10, 5, z, log("wood_beam", "x"))
d.clear(5, 1, 20, 9, 4, 20)
for y in (1, 2, 3, 4):                                       # doors slid aside
    d.set(3, y, 21, trap("wood", "south", open=True))
    d.set(10, y, 21, trap("wood", "south", open=True))
d.set(7, 5, 15, "redstone_lamp")
d.box(7, 6, 15, 7, 6, 15, "iron_chain[axis=y]")
d.set(5, 1, 10, "barrel[facing=up]")
d.set(5, 1, 11, "white_wool_slab[type=bottom]")
d.set(8, 1, 13, "yellow_carpet")
d.set(9, 1, 17, "yellow_carpet")
d.set(7, 1, 17, "yellow_carpet")
d.set(5, 2, 17, "lever[face=wall,facing=east]")

# Loading dock and a canopy at the siding
d.box(18, 1, 6, 23, 1, 8, slab("wood", top=True))
for x in (18, 23):
    d.set(x, 1, 6, "wood_beam")
d.set(17, 1, 7, stairs("wood", "east"))
d.set(17, 1, 8, stairs("wood", "east"))
d.set(22, 2, 8, "white_wool")
d.set(23, 2, 8, "white_wool_slab[type=bottom]")
d.box(19, 5, 7, 22, 5, 8, slab("roof"))
d.box(20, 1, Z1, 21, 1, Z1, "wood")
d.clear(20, 2, Z1, 21, 4, Z1)
d.set(20, 1, 10, stairs("wood", "north"))
d.set(21, 1, 10, stairs("wood", "north"))
# The spout for the wagons
pipe(MID, 24, 8, MID, 8, 3, METAL)
d.box(MID, 25, 8, MID, 25, 8, METAL)
d.box(MID, 6, 2, MID, 8, 2, METAL_2)
d.set(MID, 7, 2, "iron_chain[axis=y]")
d.set(MID, 6, 2, "hopper[facing=down]")
d.box(MID, 15, 6, MID, 15, 8, log("wood_beam", "z"))

# ---------------------------------------------------------------- silos


def steel(x, y, z):
    return "trim" if y % 4 == 0 else METAL


def cone(cx, cz, r, y):
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
            far = math.hypot(x - cx, z - cz)
            if far <= r + 0.01:
                h = 2 * y + int((r - far) * 1.3) + 1
                d.box(x, y, z, x, h // 2 - 1, z, "smooth_stone") if h // 2 > y else None
                if h % 2:
                    d.set(x, h // 2, z, "smooth_stone_slab[type=bottom]")
    return y + int(r * 1.3) // 2


AX, AZ, BX, BZ, R = 29.5, 10.5, 29.5, 22.5, 4.8
d.cylinder(AX, 0, AZ, R, 0, "smooth_stone")
d.cylinder(AX, 1, AZ, R, 14, steel, hollow=True)
d.cylinder(AX, 1, AZ, R - 1, 14, "hay_block")
topA = cone(AX, AZ, R, 15)
d.cylinder(BX, 0, BZ, R, 0, "smooth_stone")
d.cylinder(BX, 1, BZ, R, 10, steel, hollow=True)
topB = cone(BX, BZ, R, 11)
d.box(29, topA, 10, 30, topA, 11, METAL_2)
d.box(29, topB, 22, 30, topB, 23, METAL_2)

# The stair round the northern silo
body = {(x, z) for x in range(S) for z in range(S) if math.hypot(x - AX, z - AZ) <= R + 0.01}
ring = {(x + a, z + b) for x, z in body for a in (-1, 0, 1) for b in (-1, 0, 1)} - body
ring = sorted(ring, key=lambda at: math.atan2(at[1] - AZ, at[0] - AX))      # clockwise from the west
start = next(i for i, at in enumerate(ring) if at == (24, 11))
path = [ring[(start - 27 + i) % len(ring)] for i in range(28)]    # ends beside the tower
for i, (x, z) in enumerate(path):
    h = i + 3                                                # its top, in halves
    d.set(x, (h - 1) // 2, z, slab("wood", top=h % 2 == 0))
    if i % 4 == 3:
        d.box(x, 1, z, x, (h - 1) // 2 - 1, z, "wood_fence")
d.set(24, 14, 10, slab("wood", top=True))
d.set(24, 14, 12, slab("wood", top=True))
d.set(24, 15, 12, "wood_fence")

# The southern one gave way at a seam. Children had already dug themselves a den in the grain.
inside = [(x, z) for x in range(25, 35) for z in range(18, 28) if math.hypot(x - BX, z - BZ) <= R - 1]
for x, z in inside:
    h = max(0, min(7, round((x - 27) * 1.0 + (22 - z) * 0.35 + 1.2)))
    if x <= 27 and z >= 21:
        h = 0
    if h:
        d.box(x, 1, z, x, h, z, "hay_block")
d.clear(25, 1, 22, 26, 2, 23)
d.set(25, 3, 22, trap("iron", "west", open=True))
d.set(25, 3, 23, trap("iron", "west", open=True))
d.box(30, 1, 20, 32, 2, 22, "air")
d.box(27, 1, 21, 29, 2, 21, "air")
d.clear(30, 1, 20, 32, 2, 22)
d.clear(27, 1, 21, 29, 2, 21)
d.box(28, 3, 20, 32, 3, 22, "hay_block")
for x in (28, 29):
    d.box(x, 1, 20, x, 3, 20, "hay_block")
    d.box(x, 1, 22, x, 2, 22, "hay_block")
d.box(30, 1, 20, 32, 1, 22, "red_carpet")
d.set(31, 1, 21, "yellow_carpet")
d.set(32, 1, 21, "yellow_wool_slab[type=bottom]")
d.set(32, 1, 20, "bookshelf")
d.set(32, 2, 20, "candle[candles=2,lit=false]")
d.loot(32, 1, 22, "home", "west")
d.set(30, 1, 22, "blue_carpet")
for y in range(1, 6):                                        # the seam, and what ran out of it
    d.clear(31 - (y < 4), y, 26, 32, y, 27)
    d.clear(31, y, 27, 31, y, 27)
for x in range(28, 35):
    for z in range(25, 32):
        h = round(4.2 - math.hypot(x - 31, (z - 26) * 0.9) * 1.05)
        if h >= 1 and math.hypot(x - BX, z - BZ) > R - 1 and (30 <= x <= 32 or z > 27) and d.get(x, 1, z) is None:
            d.box(x, 1, z, x, min(h, 3), z, "hay_block")
        elif h == 0 and z > 27 and d.get(x, 1, z) is None:
            d.set(x, 1, z, "yellow_carpet")

# Spouts from the headhouse to both, a landmark by themselves
pipe(21, 30, 13, 29, topA + 1, 11, METAL)
pipe(21, 30, 15, 29, topB + 1, 22, METAL)
d.box(29, topB, 22, 29, topB + 1, 22, METAL)
d.set(21, 30, 14, METAL)

# ---------------------------------------------------------------- the scale and its office

d.box(4, 0, 23, 9, 0, 33, "wood_beam[axis=z]")
d.box(5, 0, 24, 8, 0, 32, "wood")
for z in (23, 33):
    d.box(4, 0, z, 9, 0, z, "yellow_terracotta")
d.box(3, 1, 23, 3, 1, 23, "wood_fence")
d.box(3, 1, 33, 3, 1, 33, "wood_fence")

# A farm truck on it, tarpaulin half off
d.box(5, 1, 25, 8, 1, 31, "air")
d.clear(5, 1, 25, 8, 1, 31)
for z in (26, 30):
    for x in (5, 8):
        d.set(x, 1, z, "black_terracotta")
d.box(6, 1, 25, 7, 1, 31, "gray_terracotta")
d.box(5, 2, 24, 8, 2, 27, "light_blue_terracotta")            # bonnet and cab
d.box(5, 1, 24, 8, 1, 24, "light_gray_concrete")
d.box(5, 3, 26, 8, 3, 26, "gray_stained_glass_pane")
d.box(5, 3, 27, 8, 3, 27, "light_blue_terracotta")
d.box(5, 4, 26, 8, 4, 27, "light_gray_concrete_slab[type=bottom]")
d.box(5, 2, 28, 8, 2, 32, "wood")
d.walls(5, 3, 28, 8, 3, 32, "wood_fence")
d.box(6, 3, 29, 7, 3, 31, "hay_block")
d.box(5, 4, 29, 8, 4, 30, "green_carpet")
d.set(6, 4, 31, "hay_block")
for x in (5, 8):
    d.set(x, 1, 31, "black_terracotta")

OX1, OZ1, OX2, OZ2 = 11, 24, 18, 30
d.box(OX1, 0, OZ1, OX2, 0, OZ2, "floor")
d.walls(OX1, 1, OZ1, OX2, 4, OZ2, "wall")
d.walls(OX1, 1, OZ1, OX2, 1, OZ2, "foundation")
for x in (OX1, OX2):
    for z in (OZ1, OZ2):
        d.box(x, 1, z, x, 4, z, "wood_beam")
d.gable_roof(OX1 - 1, OZ1 - 1, OX2 + 1, OZ2 + 1, 4, ridge="x", gable="wall")
d.box(OX1, 2, 26, OX1, 3, 28, "glass_pane")                   # looks out on the scale
for z in range(25, 30):
    d.set(OX1 - 1, 1, z, slab("wood") if z in (25, 29) else None)
d.set(OX1 - 1, 1, 27, "wood_fence")                           # the big dial
d.set(OX1 - 1, 2, 27, "target")
d.box(13, 2, OZ2, 14, 3, OZ2, "glass_pane")
d.box(13, 2, OZ1, 14, 3, OZ1, "glass_pane")
d.box(OX2, 2, 27, OX2, 3, 27, "glass_pane")
d.door(16, 1, OZ2, "north")
d.box(11, 0, 31, 18, 0, 32, "wood")
d.box(10, 4, 31, 19, 4, 31, "roof")
d.box(10, 4, 32, 19, 4, 32, slab("roof"))
for x in (11, 15, 18):
    d.box(x, 1, 32, x, 3, 32, "wood_fence")
d.set(12, 1, 31, stairs("wood", "north"))
d.set(13, 1, 31, stairs("wood", "north"))
d.set(17, 1, 31, "barrel[facing=up]")
d.set(17, 2, 31, "potted_dandelion")
# Inside the office
d.box(12, 1, 26, 12, 1, 28, "wood_beam[axis=z]")
d.set(12, 2, 27, "heavy_weighted_pressure_plate")
d.set(13, 1, 27, stairs("wood", "east"))
d.box(12, 3, 25, 12, 3, 25, "wood_shelf[facing=east]")
d.set(12, 1, 25, "decorated_pot[facing=east]")
d.set(14, 1, 25, "wood")
d.set(15, 1, 25, "wood")
d.set(14, 2, 25, "decorated_pot[facing=south]")
d.set(15, 2, 25, "wood_pressure_plate")
d.loot(17, 1, 25, "office", "west")
d.set(17, 1, 26, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_3_occupied=true,slot_4_occupied=true]")
d.set(17, 2, 26, "lever[face=floor,facing=west]")
d.set(17, 1, 28, "furnace[facing=west,lit=false]")
d.box(17, 2, 28, 17, 6, 28, "polished_blackstone_wall")
d.box(17, 7, 28, 17, 8, 28, "trim_wall")
d.set(14, 1, 28, "orange_carpet")
d.set(15, 1, 28, "orange_carpet")
d.set(14, 1, 27, "orange_carpet")
d.set(15, 1, 27, "orange_carpet")
d.box(12, 4, 27, 17, 4, 27, log("wood_beam", "x"))
d.set(15, 4, 27, "redstone_lamp")

# The yard dog
d.box(20, 1, 24, 21, 1, 25, "wood")
d.clear(20, 1, 25, 21, 1, 25)
d.box(20, 1, 25, 20, 1, 25, "wood")
d.box(20, 2, 24, 20, 2, 25, stairs("roof", "east"))
d.box(21, 2, 24, 21, 2, 25, stairs("roof", "west"))
d.set(21, 1, 26, "light_weighted_pressure_plate")
d.set(20, 1, 26, "gray_carpet")

# Grass creeps in along the edges
for x in range(S):
    for z in range(4, S):
        if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass" and rnd.random() < 0.4:
            d.set(x, 1, z, rnd.choice(["short_grass", "short_grass", "fern", "short_dry_grass"]))
for x, z in ((34, 29), (33, 33), (25, 31), (1, 11), (1, 26)):
    if d.get(x, 1, z) in (None, "short_grass", "fern", "short_dry_grass"):
        d.set(x, 1, z, "bush")
d.save()
