"""A railway carriage that became a diner: chrome and turquoise, round at both ends, a counter with stools, booths at the
windows. The stub of its track still sticks out at the west end. The kitchen stands behind it, and its chimney ends in a
giant cup of coffee, which has a ladder inside.

Somebody slept in the last booth, and kept watch from the cup.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, SIDES, opposite

d = Design("diner", "Diner", world="town")
S = d.size
R = d.random
BLACK, RED, WHITE, CHROME, STRIPE = "black_concrete", "red_concrete", "white_concrete", "iron_block", "cyan_concrete"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def car(colour, roof=None, pickup=False):
    """3 wide and 5 long, its nose to the north."""
    roof = roof or colour
    c = Design("car", "Car", size=9, monument=True)
    c.box(0, 0, 0, 2, 0, 4, colour + "_concrete")
    for x, z in ((0, 1), (2, 1), (0, 3), (2, 3)):
        c.set(x, 0, z, BLACK)
    for x in range(3):
        c.set(x, 0, 0, "light_gray_concrete" if x == 1 else colour + "_concrete")
        c.set(x, 1, 1, stairs("gray_concrete", "south"))
        c.set(x, 1, 2, "gray_stained_glass" if x != 1 else stairs("brown_wool", "south"))
        c.set(x, 2, 2, slab(roof + "_concrete"))
        if pickup:
            c.set(x, 1, 4, trap("iron", "north", open=True) if x == 1 else None)
        else:
            c.set(x, 1, 3, "gray_stained_glass" if x != 1 else stairs("brown_wool", "south"))
            c.set(x, 2, 3, slab(roof + "_concrete"))
            c.set(x, 1, 4, slab(colour + "_concrete"))
    if pickup:
        c.set(0, 1, 3, trap("iron", "east", open=True)), c.set(2, 1, 3, trap("iron", "west", open=True))
        c.set(1, 1, 3, "hay_block[axis=x]")
    return {at: b for at, b in c.blocks.items() if b != "air"}


# ---------------------------------------------------------------- ground

d.box(0, 0, 0, S - 1, 0, S - 1, lambda x, y, z: "grass" if R.random() < .8 else "coarse_dirt")
d.box(0, 0, 18, S - 1, 0, S - 1, lambda x, y, z: "gravel" if R.random() < .85 else "coarse_dirt")
d.box(1, 0, 18, 22, 0, 18, "paving")
d.box(10, 0, 19, 14, 0, 23, "paving")
for x in (4, 8, 16, 20):                                        # Parking lines, painted on railway sleepers
    d.box(x, 0, 20, x, 0, 23, log("wood_beam", "z"))
d.box(0, 0, 1, 3, 0, 8, lambda x, y, z: R.choice(["dirt_path", "dirt_path", "gravel", "coarse_dirt"]))

# ---------------------------------------------------------------- the carriage

SHAPE = {(x, z) for x in range(2, 23) for z in range(9, 18)
         if min(x - 2, 22 - x) + min(z - 9, 17 - z) >= 2}


def inset(x, z):
    """How many blocks from the edge of the carriage, and which side is nearest."""
    for n in range(5):
        for side, (a, b) in SIDES.items():
            if (x + a * (n + 1), z + b * (n + 1)) not in SHAPE:
                return n, side
    return 5, "north"


for x, z in SHAPE:
    n, side = inset(x, z)
    d.set(x, 0, z, "cobbles")
    if n == 0:
        end = x < 5 or x > 19
        post = (x - 12) % 3 == 0 if not end else (x, z) in ((4, 9), (4, 17), (20, 9), (20, 17), (2, 11), (2, 15), (22, 11), (22, 15))
        d.set(x, 1, z, "foundation")
        d.set(x, 2, z, CHROME)
        d.box(x, 3, z, x, 4, z, "glass" if (x, z) in ((3, 10), (3, 16), (21, 10), (21, 16)) else CHROME if post else "glass_pane")
        d.set(x, 5, z, STRIPE)
        d.set(x, 6, z, stairs("roof", opposite(side)))
    else:
        d.set(x, 1, z, BLACK if (x + z) % 2 else "paving")
        d.set(x, 6, z, "wood" if n > 1 else "roof")
        d.set(x, 7, z, stairs("roof", opposite(side)) if n == 1 else "roof")
        if n >= 3:
            d.set(x, 8, z, slab("roof"))
for x in (4, 6, 17, 19):                                         # Its wheels never came off
    d.set(x, 1, 17, "polished_blackstone")
    d.set(x, 1, 18, "polished_blackstone_button[face=wall,facing=south]")
d.box(5, 1, 17, 5, 1, 17, CHROME), d.box(18, 1, 17, 18, 1, 17, CHROME)
for x in (0, 1):
    d.set(x, 0, 13, "gravel"), d.set(x, 0, 12, "gravel"), d.set(x, 0, 14, "gravel")
    d.set(x, 1, 13, "rail[shape=east_west]")
d.set(0, 1, 12, "wood_beam[axis=y]"), d.set(0, 1, 14, "wood_beam[axis=y]")
d.box(0, 2, 12, 0, 2, 14, lambda x, y, z: WHITE if z == 13 else RED)      # The buffer stop
d.set(1, 2, 12, "stone_button[face=wall,facing=east]"), d.set(1, 2, 14, "stone_button[face=wall,facing=east]")

# The porch
d.box(10, 1, 18, 14, 1, 19, "foundation")
d.box(11, 1, 17, 13, 1, 18, "paving")
d.box(10, 2, 18, 14, 2, 19, CHROME), d.box(10, 3, 18, 14, 4, 19, "glass_pane")
d.box(10, 2, 19, 10, 4, 19, "accent"), d.box(14, 2, 19, 14, 4, 19, "accent")
d.box(10, 5, 18, 14, 5, 19, STRIPE)
d.clear(11, 2, 17, 13, 4, 18)
d.box(11, 5, 17, 13, 5, 18, "wood")
d.set(12, 5, 18, "redstone_lamp")
d.box(12, 2, 19, 12, 3, 19, None), d.clear(12, 2, 19, 12, 3, 19)
d.set(12, 4, 19, "glass_pane")
d.door(12, 2, 19, "north")
d.box(9, 6, 18, 15, 6, 20, slab("roof")), d.box(10, 6, 18, 14, 6, 19, "roof")
d.box(9, 5, 20, 15, 5, 20, slab(RED, top=True)), d.set(9, 5, 19, slab(RED, top=True)), d.set(15, 5, 19, slab(RED, top=True))
d.set(9, 5, 18, slab(RED, top=True)), d.set(15, 5, 18, slab(RED, top=True))
d.box(11, 1, 20, 13, 1, 20, stairs("trim", "north"))
d.set(10, 1, 20, "wood_fence"), d.set(14, 1, 20, "wood_fence")
d.set(9, 1, 19, "composter"), d.set(15, 1, 19, "blue_concrete"), d.set(15, 2, 19, slab("light_blue_concrete"))   # A bin, a newspaper box
d.set(9, 1, 18, None)

# ---------------------------------------------------------------- the kitchen behind

X1, X2, Z1 = 4, 21, 2
d.box(X1, 0, Z1, X2, 0, 8, "cobbles")
d.box(X1, 1, Z1, X2, 1, 8, "foundation")
d.box(5, 1, 3, 20, 1, 8, lambda x, y, z: "paving_2" if (x + z) % 2 else "polished_diorite")
d.box(X1, 2, Z1, X2, 5, Z1, "wall"), d.box(X1, 2, Z1, X1, 5, 8, "wall"), d.box(X2, 2, Z1, X2, 5, 8, "wall")
d.box(5, 5, 3, 20, 5, 8, "flat_roof")
d.box(X1, 6, Z1, X2, 6, Z1, slab("trim")), d.box(X1, 6, Z1, X1, 6, 8, slab("trim")), d.box(X2, 6, Z1, X2, 6, 8, slab("trim"))
for x in (4, 13, 17, 21):
    d.box(x, 1, 1, x, 4, 1, "accent")
    d.set(x, 5, 1, slab("trim"))
d.box(5, 2, 9, 20, 5, 9, lambda x, y, z: "white_terracotta" if y > 2 else "light_blue_terracotta")
d.box(13, 2, 3, 13, 4, 8, "wall"), d.box(17, 2, 3, 17, 4, 8, "wall")
# windows and the back door
for a, b in ((6, 7), (10, 11)):
    d.box(a, 3, Z1, b, 4, Z1, "glass_pane")
    d.box(a, 2, 1, b, 2, 1, slab("trim", top=True))
d.box(19, 4, Z1, 19, 4, Z1, "iron_bars")
d.box(X2, 3, 7, X2, 4, 7, "glass_pane")
d.door(X1, 2, 6, "east")
d.set(3, 1, 6, stairs("wood", "east")), d.set(3, 1, 7, slab("wood")), d.set(3, 1, 5, slab("wood"))
d.box(2, 5, 5, 3, 5, 7, slab("roof")), d.set(2, 4, 5, "wood_fence"), d.set(2, 4, 7, "wood_fence")
d.box(2, 1, 5, 2, 3, 5, "wood_fence"), d.box(2, 1, 7, 2, 3, 7, "wood_fence")

# ---------------------------------------------------------------- inside the carriage

d.clear(6, 2, 9, 6, 3, 9), d.door(6, 2, 9, "north")              # To the kitchen
d.clear(19, 2, 9, 19, 3, 9), d.door(19, 2, 9, "north")           # To the lavatory
d.clear(9, 3, 9, 12, 4, 9)                                      # The hatch for the plates
d.box(9, 4, 9, 12, 4, 9, trap("iron", "south", half="top"))
d.set(10, 3, 9, "white_carpet"), d.set(12, 3, 9, "flower_pot")
for x in range(8, 18):                                          # Behind the counter
    d.set(x, 2, 10, "smooth_quartz")
for x, block in ((8, "brewing_stand"), (13, "brewing_stand"), (14, "decorated_pot[facing=south]"), (15, "cake"), (16, "smooth_quartz")):
    d.set(x, 3, 10, block)
d.set(16, 4, 10, slab("smooth_quartz"))
d.box(14, 4, 10, 15, 4, 10, "birch_shelf[facing=south]")
for x in range(7, 18):                                          # The counter
    d.set(x, 2, 12, stairs("smooth_quartz", "north", top=True) if x < 17 else "smooth_quartz")
    if x % 2 == 0:
        d.set(x, 2, 13, slab(RED))
d.set(17, 2, 11, "smooth_quartz"), d.set(17, 2, 10, "smooth_quartz")
for x, block in ((7, "red_candle[candles=2,lit=false]"), (9, "flower_pot"), (12, "cake[bites=3]"), (14, "red_candle[candles=2,lit=false]"), (17, trap("iron", "north"))):
    d.set(x, 3, 12, block)
d.loot(16, 2, 10, "shop", "south")
d.clear(16, 3, 10, 16, 4, 10)

for a in (4, 7, 15, 18):                                        # Booths
    for z in (15, 16):
        if (a, z) == (4, 16):
            d.set(4, 2, 16, None)
        d.set(a, 2, z, stairs("red_wool", "west"))
        d.set(a + 2, 2, z, stairs("red_wool", "east"))
        d.set(a + 1, 2, z, slab("smooth_quartz", top=True))
    d.set(a + 1, 3, 16, R.choice(["flower_pot", "potted_poppy", "red_candle[candles=2,lit=false]"]))
d.set(16, 3, 15, "light_weighted_pressure_plate"), d.set(19, 3, 15, "heavy_weighted_pressure_plate")
# The last booth on the left became somebody's bed
for x in (4, 5, 6):
    for z in (15, 16):
        d.clear(x, 2, z, x, 3, z)
d.bed(5, 2, 16, "west", "gray"), d.set(6, 2, 16, "barrel[facing=up]"), d.set(6, 3, 16, "candle[candles=3,lit=false]")
d.set(4, 2, 15, "brown_carpet"), d.set(6, 2, 15, "barrel[facing=north]")
for x in (5, 6, 7):                                             # Boards over those windows, from the inside
    d.set(x, 3, 17, trap("spruce", "south", open=True) if x == 6 else "glass_pane")
d.loot(3, 2, 14, "home", "east")

d.box(21, 2, 13, 21, 2, 13, "jukebox")                          # The jukebox, lit up like an altar
d.set(21, 3, 13, "yellow_stained_glass"), d.set(21, 2, 12, "orange_concrete"), d.set(21, 2, 14, "orange_concrete")
d.set(21, 3, 12, stairs("orange_concrete", "south")), d.set(21, 3, 14, stairs("orange_concrete", "north"))
d.set(21, 4, 13, slab("red_concrete"))
d.box(3, 2, 12, 3, 2, 12, "note_block"), d.set(3, 3, 12, "potted_fern")
for x in (5, 9, 15, 19):
    d.set(x, 6, 14, "redstone_lamp")
for x in (8, 12, 16):
    d.set(x, 6, 12, "redstone_lamp")

# ---------------------------------------------------------------- kitchen, larder and lavatory

for x, block in ((5, "blast_furnace[facing=south,lit=false]"), (6, "smoker[facing=south,lit=false]"), (7, "smoker[facing=south,lit=false]"),
                 (8, CHROME), (9, "cauldron"), (10, "water_cauldron[level=1]"), (11, "smooth_quartz"), (12, "smooth_quartz")):
    d.set(x, 2, 3, block)
d.box(5, 4, 3, 8, 4, 3, slab("light_gray_concrete"))
d.set(8, 3, 3, "heavy_weighted_pressure_plate"), d.set(11, 3, 3, "melon"), d.set(12, 3, 3, "potted_red_mushroom")
d.box(8, 2, 5, 11, 2, 5, slab("smooth_quartz", top=True))       # The table in the middle
d.box(9, 2, 8, 12, 2, 8, "smooth_quartz")
d.set(9, 3, 5, "cake[bites=2]"), d.set(11, 3, 5, "flower_pot")
d.box(8, 1, 1, 8, 5, 1, "ladder[facing=north]"), d.clear(8, 6, 2, 8, 6, 2)    # Up to the kitchen roof, from the back
d.loot(8, 2, 8, "kitchen", "north")
d.box(5, 2, 8, 5, 3, 8, WHITE), d.set(5, 4, 8, slab(WHITE))
d.door(13, 2, 7, "east")
d.set(9, 5, 5, "redstone_lamp"), d.set(15, 5, 7, "redstone_lamp"), d.set(19, 5, 6, "redstone_lamp")
# The larder. Behind the sacks a ladder goes up
d.box(14, 2, 8, 16, 2, 8, "barrel[facing=north]"), d.set(16, 3, 8, "barrel[facing=north]"), d.set(14, 3, 8, "hay_block[axis=x]")
d.box(16, 2, 3, 16, 3, 5, "barrel[facing=west]")
d.set(16, 4, 4, "barrel[facing=west]")
d.set(14, 2, 5, "white_wool"), d.set(14, 3, 5, slab("white_wool"))
# The lavatory
d.box(18, 2, 5, 20, 4, 5, "light_blue_terracotta")
d.clear(19, 2, 5, 19, 3, 5), d.door(19, 2, 5, "north")
d.set(19, 2, 3, "quartz_stairs[facing=north,half=bottom]"), d.set(18, 2, 3, "birch_shelf[facing=south]")
d.set(20, 2, 7, "cauldron"), d.set(20, 2, 8, "smooth_quartz"), d.set(20, 3, 8, "potted_blue_orchid")

# ---------------------------------------------------------------- the chimney and the cup

CX, CZ = 15, 5
SAUCER = 17
CUP, COFFEE, RIM = SAUCER + 1, SAUCER + 4, SAUCER + 5
d.box(14, 5, 4, 16, SAUCER, 6, lambda x, y, z: "accent" if y in (7, 13) else "wall")
d.box(CX, 2, 4, CX, 4, 4, "accent")
d.clear(CX, 5, CZ, CX, SAUCER, CZ)
for y in (9, 11, 15):
    d.set(CX, y, 6, "iron_bars")
d.cylinder(CX, SAUCER, CZ, 4.3, SAUCER, slab(WHITE, top=True), inner=1.9)
d.cylinder(CX, SAUCER, CZ, 2.3, SAUCER, WHITE)
d.cylinder(CX, CUP, CZ, 2.3, CUP, WHITE)
for y in range(CUP + 1, RIM + 1):
    d.cylinder(CX, y, CZ, 3.2, y, STRIPE if y == CUP + 2 else WHITE, inner=2.2)
d.cylinder(CX, COFFEE - 1, CZ, 2.21, COFFEE, "brown_concrete")
d.set(11, COFFEE, CZ, WHITE), d.set(10, COFFEE, CZ, stairs(WHITE, "east")), d.set(10, COFFEE - 1, CZ, WHITE)     # The handle
d.set(10, CUP + 1, CZ, stairs(WHITE, "east", top=True)), d.set(11, CUP + 1, CZ, WHITE)
for up, x, more in ((0, 14, None), (1, 14, (15, "west", True)), (2, 15, (14, "east", False)), (3, 16, (15, "east", True)), (4, 16, (15, "east", True)),
                    (5, 15, (16, "west", False)), (6, 14, (15, "west", False))):     # One slow curl of steam
    d.set(x, RIM + up, 4, "white_wool" if up < 6 else slab("white_wool"))
    if more and up not in (4, 6):
        d.set(more[0], RIM + up, 4, stairs("white_wool", more[1], top=more[2]))
d.set(14, RIM + 5, 4, stairs("white_wool", "east", top=True))
d.box(CX, 2, CZ, CX, COFFEE, CZ, "ladder[facing=south]")
d.loot(13, RIM, 5, "treasure", "east")
d.set(15, RIM, 7, stairs("spruce", "south"))
d.set(16, RIM, 6, "barrel[facing=up]"), d.set(16, RIM + 1, 6, "candle[candles=1,lit=false]")

# ---------------------------------------------------------------- the sign

LETTERS = {"D": ["###.", "#..#", "#..#", "#..#", "###."], "I": ["#"] * 5, "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
           "E": ["###", "#..", "##.", "#..", "###"], "R": ["###.", "#..#", "###.", "#.#.", "#..#"]}
x = 2
for letter in "DINER":
    rows = LETTERS[letter]
    for r, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "#":
                d.set(x + i, 14 - r, 14, RED)
    x += len(rows[0]) + 1
d.box(2, 9, 14, 22, 9, 14, "wood_fence")
d.box(2, 9, 13, 21, 9, 13, None)
for x in (3, 7, 12, 17, 20):                                     # Struts
    d.set(x, 8, 14, "roof")
    d.set(x, 9, 14, "wood_beam[axis=y]")
d.box(2, 15, 14, 21, 15, 14, None)

# ---------------------------------------------------------------- outside

d.paste(car("pink", "white"), 1, 1, 19)
d.paste(car("light_blue"), 5, 1, 19)
d.paste(car("green", pickup=True), 17, 1, 19)
# Out at the back: bins, crates, and the cook's chair next to the cat's bowl
d.box(0, 1, 2, 1, 1, 2, "green_concrete"), d.set(0, 2, 2, trap("spruce", "north")), d.set(1, 2, 2, trap("spruce", "north", open=True))
d.set(0, 1, 4, "cauldron"), d.set(2, 1, 1, "black_wool"), d.set(2, 1, 2, slab("black_wool")), d.set(3, 1, 1, "black_wool")
d.set(3, 1, 3, "barrel[facing=up]"), d.set(3, 2, 3, "barrel[facing=south]"), d.set(3, 1, 2, "barrel[facing=west]")
d.set(1, 1, 7, stairs("spruce", "west")), d.set(1, 1, 8, "flower_pot"), d.set(0, 1, 6, "composter")
d.box(6, 1, 0, 9, 1, 0, None)
for x, z in ((6, 0), (9, 0), (12, 1), (15, 0), (19, 1), (23, 3), (23, 6), (22, 1), (23, 11), (0, 9), (1, 10), (0, 16), (23, 15), (22, 8), (2, 0)):
    if d.get(x, 1, z) is None:
        d.set(x, 0, z, "grass")
        d.set(x, 1, z, R.choice(["short_grass", "short_grass", "fern", "dandelion", "oxeye_daisy"]))
d.box(22, 1, 3, 22, 1, 5, "white_concrete"), d.set(22, 2, 4, "lever[face=floor,facing=north]")   # Gas bottle
d.set(22, 1, 3, slab("white_concrete")), d.set(22, 1, 5, slab("white_concrete"))
d.box(22, 0, 19, 23, 0, 23, "grass")
d.tree(22, 1, 21, height=4, radius=1.6)
d.set(23, 1, 19, "short_grass"), d.set(23, 1, 23, "dandelion")

d.save()
