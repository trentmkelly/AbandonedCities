"""A small-town radio station: a low studio building with a taller transmitter wing, and a guyed lattice mast in the yard.

Front: porch and reception, control room, studio with a window to the street. Wing: record library, transmitter hall, and a
roof with the sign and the solar panels. The mast has a ladder inside, a platform on layer 30, and a drum aerial or two.
Somebody lived in the studio after the end and marked on the wall map who still answered.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("radio_station", "Radio station", world="town")
S = d.size
MX, MZ = 12, 8                              # the middle of the mast
PLATFORM, TIP = 30, 42


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def button(facing, kind="stone", face="wall"):
    return f"{kind}_button[face={face},facing={facing}]"


# ---------------------------------------------------------------- the hilltop

for x in range(S):
    for z in range(S):
        n = d.random.random()
        d.set(x, 0, z, "grass" if n < 0.88 else "coarse_dirt")
for x in range(0, S):
    for z in range(27, S):
        edge = min(x, S - 1 - x) + d.random.random() * 2.5
        if edge > 1.5:
            d.set(x, 0, z, "gravel" if d.random.random() < 0.85 else "coarse_dirt")
for z in range(27, S):
    d.box(15, 0, z, 17, 0, z, "paving")
for x, z in [(x, 16) for x in range(8, 21)] + [(x, 15) for x in range(10, 21)] + [(12, z) for z in range(11, 16)] + [(13, z) for z in range(11, 16)]:
    d.set(x, 0, z, "dirt_path" if d.random.random() < 0.85 else "coarse_dirt")
for z in range(2, 11):
    d.set(20, 0, z, "dirt_path"), d.set(19, 0, z, "dirt_path" if z % 3 else "grass")

# ---------------------------------------------------------------- the main block: x 2 to 20, z 17 to 26

X1, X2, Z1, Z2 = 2, 20, 17, 26
d.box(X1, 0, Z1, X2, 0, Z2, "floor")
d.walls(X1, 1, Z1, X2, 4, Z2, "wall")
d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
d.box(X1, 5, Z1, X2, 5, Z2, "white_concrete")
for x in range(X1 - 1, X2 + 1):              # a low roof, half a step for each block
    for z in range(Z1 - 1, Z2 + 2):
        k = min(z - Z1 + 1, Z2 + 1 - z)
        d.set(x, 5 + k // 2, z, "roof_slab[type=double]" if k % 2 else slab("roof"))
for x in (X1, X2):
    d.box(x, 5, Z1 + 1, x, 5, Z2 - 1, "wall"), d.box(x, 6, Z1 + 3, x, 6, Z2 - 3, "wall")
# corner piers and a break between studio and reception
for x, z in ((X1, Z2), (9, Z2), (14, Z2), (X1, Z1), (9, Z1)):
    d.box(x, 1, z, x, 4, z, "accent")

# ---------------------------------------------------------------- the transmitter wing: x 21 to 29, z 11 to 25

W1, W2, N1, N2, WR = 21, 29, 11, 25, 7
d.box(W1, 0, N1, W2, 0, N2, "floor")
d.clear(W1, 1, N1, W2, 9, N2)
d.walls(W1, 1, N1, W2, WR + 1, N2, "wall")
d.walls(W1, 1, N1, W2, 1, N2, "foundation")
d.box(W1 + 1, WR, N1 + 1, W2 - 1, WR, N2 - 1, "accent")
d.walls(W1, WR, N1, W2, WR, N2, "accent")
d.walls(W1, WR + 2, N1, W2, WR + 2, N2, "trim_slab[type=bottom]")
for x in (W1, 25, W2):                       # piers
    d.box(x, 1, N2 + 1, x, WR, N2 + 1, "accent"), d.set(x, WR + 1, N2 + 1, slab("trim"))
for z in (N1, 18, N2):
    d.box(W2 + 1, 1, z, W2 + 1, WR, z, "accent"), d.set(W2 + 1, WR + 1, z, slab("trim"))
for x1, x2 in ((22, 24), (26, 28)):          # street windows of the library, high above the shelves
    d.box(x1, 4, N2, x2, 5, N2, "glass_pane")
    d.box(x1, 3, N2 + 1, x2, 3, N2 + 1, stairs("trim", "north", True))
    d.box(x1, 6, N2 + 1, x2, 6, N2 + 1, slab("wood", True))
for z1, z2 in ((20, 23), (13, 16)):
    d.box(W2, 4, z1, W2, 5, z2, "glass_pane")
    d.box(W2 + 1, 3, z1, W2 + 1, 3, z2, stairs("trim", "west", True))
for x in (23, 24, 26, 27):                   # louvres that cool the transmitter
    for y in (2, 3, 5, 6):
        d.set(x, y, N1, "copper_grate")
d.box(22, 1, N1 - 1, 23, 1, N1 - 1, "foundation"), d.box(22, 2, N1 - 1, 23, 2, N1 - 1, slab("trim"))

# ---------------------------------------------------------------- the front

# porch
d.box(14, 0, 27, 18, 0, 29, "paving")
for x in (14, 18):
    d.box(x, 1, 29, x, 3, 29, "wood_beam[axis=y]")
    d.set(x, 1, 29, "accent")
d.box(13, 4, 27, 19, 4, 30, slab("wood", True))
d.box(13, 5, 28, 19, 5, 30, slab("roof")), d.box(13, 5, 27, 19, 5, 27, "roof_slab[type=double]")
d.clear(15, 1, Z2, 17, 3, Z2)
d.box(15, 3, Z2, 17, 3, Z2, "glass_pane")
d.door(16, 1, Z2, "north")
d.box(15, 1, Z2, 15, 2, Z2, "glass_pane"), d.box(17, 1, Z2, 17, 2, Z2, "glass_pane")
d.box(19, 2, Z2, 19, 3, Z2, "glass_pane")
d.set(14, 1, 28, "barrel[facing=up]"), d.set(18, 1, 27, stairs("wood", "north")), d.set(18, 1, 28, stairs("wood", "east"))
d.set(16, 4, Z2, "redstone_lamp")
# the studio window, a bay on the street, so that people could wave at the announcer
d.box(4, 1, Z2 + 1, 7, 1, Z2 + 1, "foundation")
d.box(4, 2, Z2 + 1, 7, 3, Z2 + 1, "glass_pane")
for x in (3, 8):
    d.box(x, 1, Z2 + 1, x, 4, Z2 + 1, "wood_beam[axis=y]")
d.box(4, 4, Z2 + 1, 7, 4, Z2 + 1, "wood_beam[axis=x]")
d.clear(4, 1, Z2, 7, 3, Z2), d.box(4, 0, Z2, 7, 0, Z2, "floor"), d.box(4, 4, Z2, 7, 4, Z2, "wood")
d.box(3, 5, Z2 + 1, 8, 5, Z2 + 1, "roof_slab[type=double]"), d.box(3, 5, Z2 + 2, 8, 5, Z2 + 2, slab("roof"))
# control room windows
d.box(11, 2, Z2, 12, 3, Z2, "glass_pane"), d.box(11, 1, Z2 + 1, 12, 1, Z2 + 1, "wood_leaves[persistent=true]")
d.box(10, 1, Z2 + 1, 13, 1, Z2 + 1, "wood_leaves[persistent=true]")
# west and north sides
for z1, z2 in ((22, 24),):
    d.box(X1, 2, z1, X1, 3, z2, "glass_pane")
    d.box(X1 - 1, 1, z1, X1 - 1, 1, z2, stairs("wood", "east", True))
d.box(11, 3, Z1, 11, 3, Z1, "glass_pane"), d.box(16, 3, Z1, 16, 3, Z1, "glass_pane"), d.box(18, 3, Z1, 19, 3, Z1, "glass_pane")
d.box(4, 1, Z1 - 1, 7, 1, Z1 - 1, log("wood_log", "x")), d.box(4, 2, Z1 - 1, 6, 2, Z1 - 1, log("wood_log", "x"))

# ---------------------------------------------------------------- rooms of the main block

d.box(9, 1, 18, 9, 4, 25, "white_terracotta")         # studio | control
d.box(14, 1, 18, 14, 4, 25, "wood")                    # control | reception
d.box(15, 1, 20, 19, 4, 20, "white_terracotta")       # reception | kitchen and washroom
d.box(17, 1, 18, 17, 4, 19, "white_terracotta")

# --- studio, lined with felt
d.box(3, 0, 18, 8, 0, 26, "gray_wool")
for z in range(18, 26):
    for y in range(1, 5):
        if not (22 <= z <= 24 and 2 <= y <= 3):
            d.set(3, y, z, "brown_wool" if (z + y // 2) % 2 else "orange_wool")
        d.set(9, y, z, "orange_wool" if (z + y // 2) % 2 else "brown_wool")
d.box(9, 2, 21, 9, 3, 24, "glass")
d.clear(9, 1, 19, 9, 2, 19), d.door(9, 1, 19, "west")
d.set(8, 4, 20, "redstone_lamp"), d.set(5, 4, 23, "redstone_lamp"), d.set(10, 4, 19, "redstone_lamp")
# the map of who still answered: land, water, and pins for the voices
MAP = ("ggywbb", "gyyggb", "wwggyg")
COLOUR = {"g": "lime_terracotta", "y": "yellow_terracotta", "b": "cyan_wool", "w": "light_blue_wool"}
for row, line in enumerate(MAP):
    for i, letter in enumerate(line):
        d.set(3 + i, 4 - row, 18, COLOUR[letter])
d.box(3, 1, 18, 8, 1, 18, "wood")
for x, y, kind in ((6, 3, "crimson"), (7, 3, "crimson"), (5, 2, "crimson"), (7, 2, "crimson"), (4, 3, "stone"), (8, 2, "stone"), (4, 4, "crimson")):
    d.set(x, y, 19, button("south", kind))
# where they slept
d.bed(5, 1, 20, "west", "gray")
d.set(4, 1, 19, "barrel[facing=up]"), d.set(6, 1, 19, "flower_pot"), d.set(7, 1, 19, "flower_pot"), d.set(5, 1, 19, "flower_pot")
d.set(4, 2, 19, "candle[candles=3]")
d.loot(8, 1, 20, "home", "west")
# the table with the microphones
d.box(5, 1, 24, 6, 1, 24, "wood"), d.box(5, 1, 23, 6, 1, 23, "wood")
d.set(5, 2, 24, "lightning_rod[facing=up]"), d.set(6, 2, 23, "lightning_rod[facing=up]"), d.set(5, 2, 23, "white_carpet"), d.set(6, 2, 24, "candle")
d.set(5, 1, 25, stairs("wood", "south")), d.set(7, 1, 23, stairs("wood", "east")), d.set(4, 1, 23, stairs("wood", "west"))
d.set(8, 1, 25, "note_block"), d.set(8, 2, 25, "potted_fern"), d.set(4, 1, 26, "decorated_pot[facing=south]")

# --- control room
d.box(10, 0, 18, 13, 0, 25, "polished_andesite")
for z in range(21, 25):                       # the desk under the glass
    d.set(10, 1, z, "gray_concrete" if z % 2 else "black_concrete")
d.set(10, 2, 21, "repeater[facing=west,delay=3]"), d.set(10, 2, 22, "comparator[facing=west]"), d.set(10, 2, 23, "lever[face=floor,facing=west]")
d.set(10, 2, 24, button("west", "stone", "floor"))
d.set(10, 1, 25, "jukebox"), d.set(11, 1, 25, "jukebox"), d.set(10, 1, 20, "jukebox")
d.set(11, 1, 23, stairs("dark_oak", "east")), d.set(12, 1, 25, "light_gray_wool")
for z in (18, 19, 20):                        # tape machines
    d.set(13, 1, z, "iron_block"), d.set(13, 2, z, "dispenser[facing=west]" if z % 2 else "observer[facing=west]"), d.set(13, 3, z, "iron_block" if z % 2 else "copper_grate")
d.set(13, 4, 19, "copper_grate")
d.set(12, 1, 18, "barrel[facing=south]")
d.set(12, 2, 18, "heavy_weighted_pressure_plate")
d.clear(14, 1, 22, 14, 2, 22), d.door(14, 1, 22, "west", hinge="right")
d.box(14, 2, 24, 14, 3, 24, "glass_pane")
d.set(14, 3, 22, "wood")
d.door(10, 1, Z1, "south"), d.set(10, 0, Z1, "wood")

# --- reception
d.box(15, 0, 21, 19, 0, 25, "polished_diorite")
d.box(16, 1, 23, 17, 1, 25, "red_carpet")
d.box(18, 1, 21, 18, 1, 22, "wood"), d.set(18, 2, 21, "potted_red_tulip"), d.set(18, 2, 22, "bell[attachment=floor,facing=east]")
d.set(19, 1, 21, stairs("dark_oak", "east"))
d.box(15, 1, 24, 15, 1, 25, stairs("red_nether_brick", "west"))
for x, block in ((15, "yellow_glazed_terracotta"), (16, "black_glazed_terracotta"), (17, "yellow_glazed_terracotta")):   # golden records
    d.set(x, 3, 20, block)
d.set(19, 1, 25, "white_wool"), d.set(19, 2, 25, "white_carpet"), d.set(18, 1, 25, "white_carpet"), d.set(19, 1, 24, "white_carpet")   # sacks of letters
d.set(17, 4, 23, "redstone_lamp")

# --- kitchen corner and washroom
d.box(15, 0, 18, 16, 0, 19, "white_glazed_terracotta"), d.box(18, 0, 18, 19, 0, 19, "light_blue_terracotta")
d.clear(15, 1, 20, 15, 2, 20), d.door(15, 1, 20, "north")
d.set(16, 1, 18, "smoker[facing=south]"), d.set(16, 2, 18, "decorated_pot[facing=south]"), d.set(15, 1, 18, "water_cauldron[level=1]")
d.set(16, 1, 19, "barrel[facing=west]")
d.clear(19, 1, 20, 19, 2, 20)
d.set(18, 1, 21, "wood"), d.door(19, 1, 20, "north")
d.clear(19, 1, 21, 19, 1, 21)
d.set(18, 1, 18, stairs("quartz", "west")), d.set(19, 1, 18, "water_cauldron[level=1]")

# ---------------------------------------------------------------- record library

for x in (20, 21):
    d.clear(x, 1, 23, x, 3, 23)
    d.set(x, 0, 23, "floor")
d.box(22, 1, 18, 28, WR - 1, 18, "white_terracotta")
d.box(22, 0, 19, 28, 0, 24, "floor")


def shelf(x, y, z, facing):
    slots = ",".join(f"slot_{i}_occupied={str(d.random.random() < 0.8).lower()}" for i in range(6))
    d.set(x, y, z, f"chiseled_bookshelf[facing={facing},{slots}]")


for x in range(22, 29):
    for y in (1, 2, 3):
        shelf(x, y, 24, "north")
for z in range(20, 24):
    for y in (1, 2, 3):
        shelf(28, y, z, "west")
for x in (24, 25, 26):                        # an island one can walk round
    shelf(x, 1, 21, "south"), shelf(x, 2, 21, "south")
d.set(26, 3, 21, "jukebox"), d.set(24, 3, 21, "potted_cactus")
d.box(23, 1, 22, 26, 1, 22, "green_carpet"), d.box(22, 1, 21, 22, 1, 22, "green_carpet")
d.box(22, 1, 19, 22, 1, 19, stairs("dark_oak", "west"))
d.set(28, 1, 19, "jukebox"), d.set(27, 1, 19, "note_block"), d.loot(26, 1, 19, "books", "south")
d.set(25, 6, 22, "redstone_lamp")

# ---------------------------------------------------------------- transmitter hall

d.box(22, 0, 12, 28, 0, 17, "light_gray_concrete")
d.box(22, 0, 14, 28, 0, 14, lambda x, y, z: "yellow_concrete" if x % 2 else "black_concrete")
d.clear(24, 1, 18, 24, 2, 18), d.door(24, 1, 18, "north")
for x in range(23, 29):                       # the cabinets
    d.box(x, 1, 12, x, 4, 12, "green_terracotta")
    if x in (24, 27):
        d.set(x, 2, 12, "copper_grate"), d.set(x, 3, 12, "copper_grate"), d.set(x, 4, 12, "green_terracotta")
    else:
        d.set(x, 3, 12, "observer[facing=south]" if x % 2 else "dispenser[facing=south]"), d.set(x, 2, 13, "lever[face=wall,facing=south]")
        d.set(x, 1, 13, button("south"))
d.set(25, 5, 12, "copper_block"), d.set(26, 5, 12, "copper_block")
d.box(22, 5, 12, 24, 5, 12, "iron_chain[axis=x]")
d.set(27, 5, 12, "redstone_torch")            # it is still on the air
for z in (15, 16, 17):                        # car batteries, wired to the panels upstairs
    d.set(28, 1, z, "polished_blackstone"), d.set(28, 2, z, "heavy_weighted_pressure_plate")
d.box(28, 3, 17, 28, 6, 17, "iron_chain[axis=y]")
d.set(27, 1, 17, "polished_blackstone"), d.loot(26, 1, 17, "tools", "north")
d.set(22, 1, 17, "cauldron"), d.set(25, 6, 15, "redstone_lamp")
d.door(W1, 1, 15, "east"), d.set(W1, 0, 15, "wood"), d.set(20, 0, 15, "paving")

# feeder line to the mast, on its posts
d.set(W1, 5, 12, "copper_block")
d.box(13, 5, 12, 20, 5, 12, "iron_chain[axis=x]")
d.box(12, 5, 10, 12, 5, 11, "iron_chain[axis=z]"), d.set(12, 5, 12, "copper_block")
for x in (12, 18):
    d.box(x, 1, 12, x, 4, 12, "wood_fence")

# ---------------------------------------------------------------- the wing's roof

d.box(25, 1, N1 - 1, 25, WR + 1, N1 - 1, "ladder[facing=north]")
d.clear(25, WR + 1, N1, 25, WR + 2, N1)
for x in (23, 24, 26, 27):                    # panels that kept the batteries going
    for z in (14, 17):
        d.set(x, WR + 1, z, stairs("wood", "north"))
        d.set(x, WR + 1, z - 1, "wood"), d.set(x, WR + 2, z - 1, "daylight_detector")
d.set(28, WR + 1, 17, "iron_chain[axis=y]")
d.set(22, WR + 1, 19, "barrel[facing=up]")
d.set(28, WR + 1, 13, "copper_grate"), d.set(28, WR + 2, 13, trap("north", kind="iron"))
# the sign: waves that spread from a point
cx, cy = 22, WR + 2
for x in range(21, 31):
    for y in range(cy, cy + 9):
        r = math.hypot(x - cx, y - cy)
        for radius, colour in ((0, "red_concrete"), (3, "red_concrete"), (5.2, "orange_concrete"), (7.4, "yellow_concrete")):
            if abs(r - radius) < 0.62 and x - cx >= 0 and y >= cy:
                d.set(x, y, 24, colour)
for x in (22, 25, 28):
    for y in range(WR + 1, cy + 8):
        if (x, y, 24) not in d.blocks and y < cy + 7.5 - (x - 22) * 0.35:
            d.set(x, y, 24, "iron_bars")
for x in (25, 28):
    d.set(x, WR + 1, 23, stairs("wood", "south")), d.set(x, WR + 2, 23, "iron_bars")
for x in range(22, 30):
    if (x, cy, 24) not in d.blocks:
        d.set(x, cy, 24, "iron_bars")

# ---------------------------------------------------------------- the mast


def band(y):
    return "red_sandstone_wall" if (y // 6) % 2 == 0 else "trim_wall"


d.box(MX - 2, 0, MZ - 2, MX + 2, 0, MZ + 2, "foundation")
for y in range(1, PLATFORM + 5):
    for x in (MX - 1, MX + 1):
        for z in (MZ - 1, MZ + 1):
            d.set(x, y, z, band(y))
    d.set(MX, y, MZ - 1, "exposed_copper_grate" if y % 6 else "copper_grate")
    d.set(MX, y, MZ, "ladder[facing=south]")
    if y % 3 == 0:
        d.set(MX - 1, y, MZ, "iron_bars"), d.set(MX + 1, y, MZ, "iron_bars")
        d.set(MX, y, MZ + 1, "iron_bars")
d.clear(MX, 1, MZ + 1, MX, 2, MZ + 1), d.set(MX, 3, MZ + 1, "iron_bars")
# platform, with somebody's seat and a view of the whole valley
for x in range(MX - 3, MX + 4):
    for z in range(MZ - 3, MZ + 4):
        if max(abs(x - MX), abs(z - MZ)) >= 2 or (x, PLATFORM, z) not in d.blocks:
            d.set(x, PLATFORM, z, slab("wood", True))
        if max(abs(x - MX), abs(z - MZ)) == 3:
            d.set(x, PLATFORM + 1, z, "wood_fence")
d.set(MX, PLATFORM, MZ, "ladder[facing=south]")
d.clear(MX, PLATFORM + 1, MZ + 1, MX, PLATFORM + 2, MZ + 1)
for sign in (-1, 1):
    d.set(MX + 2 * sign, PLATFORM - 1, MZ, stairs("wood", "west" if sign > 0 else "east", True))
    d.set(MX, PLATFORM - 1, MZ + 2 * sign, stairs("wood", "north" if sign > 0 else "south", True))
d.set(MX - 2, PLATFORM + 1, MZ + 2, stairs("wood", "west")), d.set(MX + 2, PLATFORM + 1, MZ + 2, "barrel[facing=up]")
d.set(MX + 2, PLATFORM + 2, MZ + 2, "candle[candles=2]"), d.loot(MX - 2, PLATFORM + 1, MZ - 2, "treasure", "south")
# the top: a slender pole with its elements
top = PLATFORM + 5
d.box(MX - 1, top, MZ - 1, MX + 1, top, MZ + 1, slab("trim"))
d.box(MX, top, MZ, MX, TIP - 1, MZ, lambda x, y, z: band(y))
d.set(MX, top, MZ, "trim")
for y in (top + 2, top + 5):
    for i in (1, 2):
        d.set(MX - i, y, MZ, "iron_bars"), d.set(MX + i, y, MZ, "iron_bars")
        if y == top + 2:
            d.set(MX, y, MZ - i, "iron_bars"), d.set(MX, y, MZ + i, "iron_bars")
d.set(MX, TIP - 1, MZ, "redstone_lamp"), d.set(MX, TIP, MZ, "lightning_rod[facing=up]")
# drum aerials
for y, x, z in ((22, MX + 2, MZ), (17, MX - 2, MZ)):
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if abs(a) + abs(b) < 2:
                d.set(x, y + a, z + b, "white_concrete")
# guys: chains that step outward as they come down
for sx in (-1, 1):
    for sz in (-1, 1):
        ax, az = MX + sx * 8, MZ + sz * 8 if sz > 0 else MZ - 8
        d.set(ax, 0, az, "foundation"), d.set(ax, 1, az, "foundation")
        for high in (28, 16):
            for y in range(2, high + 1):
                k = 2 + round((high - y) / (high - 2) * 6)
                x, z = MX + sx * k, MZ + sz * k
                if (x, y, z) not in d.blocks:
                    d.set(x, y, z, "iron_chain[axis=y]")
# a fence round the foot
for x in range(MX - 4, MX + 5):
    for z in (MZ - 4, MZ + 4):
        d.set(x, 1, z, "wood_fence") if (x, 1, z) not in d.blocks else None
for z in range(MZ - 4, MZ + 5):
    for x in (MX - 4, MX + 4):
        d.set(x, 1, z, "wood_fence") if (x, 1, z) not in d.blocks else None
d.set(MX, 1, MZ + 4, "wood_fence_gate[facing=south,open=true]"), d.set(MX + 1, 1, MZ + 4, "wood_fence_gate[facing=south,open=false]")

# ---------------------------------------------------------------- the yard

# a dish that listens to the sky
DX, DZ = 26, 4
d.box(DX - 1, 0, DZ - 1, DX + 1, 0, DZ + 1, "foundation")
d.box(DX, 1, DZ, DX, 3, DZ, "accent")
for x in range(DX - 4, DX + 5):
    for z in range(DZ - 4, DZ + 5):
        r = math.hypot(x - DX, z - DZ)
        if r < 4.3:
            y = 3 if r < 1.5 else 4 if r < 2.9 else 5
            d.set(x, y, z, "white_concrete" if r < 3.7 else "light_gray_concrete") if (x, y, z) != (DX, 3, DZ) else None
d.box(DX, 4, DZ, DX, 6, DZ, "iron_bars"), d.set(DX, 7, DZ, "red_terracotta")
d.set(DX - 1, 1, DZ + 1, "iron_block"), d.set(DX - 1, 1, DZ + 2, "lever[face=wall,facing=south]")
# a plot of vegetables that somebody kept up
d.box(1, 0, 5, 5, 0, 10, "farmland[moisture=0]")
d.box(3, 0, 5, 3, 0, 10, "dirt_path")
for z in range(5, 11):
    for x, crop in ((1, "potatoes[age=7]"), (2, "carrots[age=7]"), (4, "wheat[age=7]"), (5, "beetroots[age=3]")):
        if d.random.random() < 0.7:
            d.set(x, 1, z, crop)
d.set(6, 1, 5, "composter"), d.set(6, 1, 9, "barrel[facing=up]")
d.set(4, 1, 3, "wood_fence"), d.set(4, 2, 3, "carved_pumpkin[facing=south]")     # a scarecrow
# the dog: a kennel, a bowl, and a mound with a bone
d.box(2, 1, 13, 4, 1, 14, "wood"), d.clear(3, 1, 13, 3, 1, 14)
for z in (13, 14):
    d.set(2, 2, z, stairs("roof", "east")), d.set(4, 2, z, stairs("roof", "west")), d.set(3, 2, z, "wood")
d.set(3, 1, 13, "wood"), d.set(5, 1, 15, "heavy_weighted_pressure_plate")
d.set(1, 0, 1, "podzol"), d.set(2, 0, 1, "podzol"), d.set(1, 1, 1, "poppy"), d.set(0, 1, 1, "bone_block")
# boulders and grass
for x, z, r in ((29, 9, 1.2), (0, 20, 1.0), (31, 27, 1.1), (17, 1, 1.1)):
    for a in range(-1, 2):
        for b in range(-1, 2):
            for y in range(1, 3):
                if 0 <= x + a < S and 0 <= z + b < S and math.hypot(a, b, (y - 1) * 1.1) <= r and (x + a, y, z + b) not in d.blocks:
                    d.set(x + a, y, z + b, "cobbles" if (a + b) % 2 else "foundation")
# the outside-broadcast van
d.box(3, 1, 29, 7, 1, 30, "orange_terracotta"), d.box(3, 2, 29, 7, 2, 30, "white_concrete")
for x in (4, 7):
    d.box(x, 1, 29, x, 1, 30, "black_concrete")
d.box(8, 1, 29, 8, 1, 30, stairs("smooth_red_sandstone", "west"))
d.box(7, 2, 29, 7, 2, 30, "gray_stained_glass"), d.box(5, 2, 29, 5, 2, 30, "gray_stained_glass")
d.box(3, 3, 29, 7, 3, 30, slab("smooth_quartz"))
d.set(4, 3, 29, "smooth_quartz"), d.set(4, 4, 29, "iron_bars"), d.set(4, 5, 29, "white_concrete"), d.set(5, 5, 29, "iron_bars")
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) == "grass" and (x, 1, z) not in d.blocks and d.random.random() < 0.2:
            d.set(x, 1, z, d.random.choice(["short_grass", "short_grass", "short_grass", "fern", "cornflower", "oxeye_daisy"]))
d.save()
