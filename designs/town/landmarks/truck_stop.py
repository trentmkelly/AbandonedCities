"""A truck stop where nobody left in time: a butterfly canopy over the diesel pumps, a yard full of stranded lorries, an
all-night restaurant with bunk rooms behind it, a repair bay, and a tyre with knife and fork forty metres up.

Lorries: one container is a home, one carries a museum and is wedged in by its neighbours (over the tanker, in through the
roof), one brings garden gnomes, one a boat. Building on the east side: restaurant (front), lobby, showers and laundry
below, bunk rooms and drivers' lounge above, terrace on the restaurant's roof.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("truck_stop", "Truck stop", world="town")
S = d.size
UP = 6                     # the upper floor, and the restaurant's roof


# ---------------------------------------------------------------- helpers

def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def button(facing, kind="polished_blackstone"):
    return f"{kind}_button[face=wall,facing={facing}]"


def half_slab(x, z, base, halves, material="roof"):
    """One piece of a shallow roof, so many half blocks above the bottom of layer `base`."""
    d.set(x, base + halves // 2, z, slab(material, top=halves % 2 == 1))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def lorry(colour, load, length=11, cab=True, wheels=True):
    """An articulated lorry that faces south, 4 wide and length + 4 long, its rear on z 0. `load` draws on the bed (layer 2)."""
    p = Design("truck_stop", "", world="town")
    paint = f"{colour}_concrete"
    p.box(0, 2, 0, 3, 2, length - 1, "gray_concrete")
    p.box(1, 1, 0, 2, 1, 0, "gray_concrete")
    for z in (1, 2, 4) if length > 9 else (1, 2):
        for x in (0, 3):
            p.set(x, 1, z, "black_concrete")
    for x in (0, 3):
        p.set(x, 2, 0, "red_terracotta")
    if not cab:
        for x in (0, 3):
            p.set(x, 1, length - 3, "iron_bars")
        load(p, length)
        return p.blocks
    n = length                                    # the tractor: chassis, sleeper, seats, nose
    p.box(1, 1, n - 3, 2, 1, n + 2, "gray_concrete")
    p.box(0, 2, n, 3, 2, n, "gray_concrete")
    for z in (n - 3, n - 1, n + 2):
        for x in (0, 3):
            p.set(x, 1, z, "black_concrete")
    p.box(0, 1, n + 1, 0, 1, n + 1, "light_gray_concrete")
    p.box(3, 1, n + 1, 3, 1, n + 1, "light_gray_concrete")
    p.box(0, 2, n + 1, 3, 5, n + 3, paint)
    p.box(1, 3, n + 1, 2, 4, n + 2, None)
    p.clear(1, 3, n + 1, 2, 4, n + 2)
    p.box(0, 1, n + 3, 3, 1, n + 3, "light_gray_concrete")
    p.set(0, 2, n + 3, "chiseled_quartz_block")
    p.set(3, 2, n + 3, "chiseled_quartz_block")
    p.box(1, 2, n + 3, 2, 2, n + 3, "polished_blackstone")
    p.box(0, 3, n + 3, 3, 4, n + 3, "black_stained_glass")
    for x in (0, 3):
        p.set(x, 3, n + 2, "black_stained_glass")
        p.set(x, 4, n + 2, "black_stained_glass")
        p.box(x, 3, n, x, 6, n, "iron_bars")
        p.set(x, 7, n, "iron_bars")
        p.set(x, 5, n + 3, "orange_terracotta")
    p.set(1, 3, n + 2, stairs("polished_blackstone", "north"))
    p.set(2, 3, n + 2, stairs("polished_blackstone", "north"))
    for x in range(4):
        p.set(x, 6, n + 1, "smooth_quartz")
        p.set(x, 6, n + 2, stairs("smooth_quartz", "north"))
    load(p, length)
    return p.blocks


def container(colour, second=None):
    """A corrugated box with doors at its rear."""
    def load(p, n):
        ridge = lambda x, y, z: f"{colour}_{'concrete' if (x + z) % 2 else second or 'wool'}"
        p.walls(0, 3, 0, 3, 5, n - 1, ridge)
        p.box(0, 6, 0, 3, 6, n - 1, f"{colour}_concrete")
        for x in (0, 3):
            for z in (0, n - 1):
                p.box(x, 3, z, x, 6, z, "light_gray_concrete")
    return load


# ---------------------------------------------------------------- the ground

def yard(x, y, z):
    """Gravel where the lorries sleep, asphalt where they drive, and nobody agrees where one ends."""
    wobble = 1.6 * math.sin(x * 0.45) + 1.1 * math.sin(z * 0.6 + x * 0.2)
    if x + wobble < 1.5 or z + wobble < 0.6 and x < 36:
        return "grass"
    if z + wobble < 23 and x < 36:
        return "coarse_dirt" if (x * 7 + z * 13 + x * z) % 11 == 0 else "cobbles" if (x * 5 + z * 3) % 17 == 0 else "gravel"
    return "road"


d.box(0, 0, 0, S - 1, 0, S - 1, yard)
d.box(37, 0, 0, S - 1, 0, 16, lambda x, y, z: "gravel" if (x + 2 * z) % 5 else "coarse_dirt")
for x in range(0, S):                                        # verge towards the street, with three ways across it
    for z in range(51, S):
        if not (4 <= x <= 13 or 24 <= x <= 33):
            d.set(x, 0, z, "grass")
d.box(33, 0, 45, 53, 0, 46, "paving")
d.box(31, 0, 17, 32, 0, 46, "paving")
d.box(54, 0, 17, 55, 0, 50, "grass")
for x in range(34, 55, 4):                                   # car park in front of the restaurant
    d.box(x, 0, 47, x, 0, 50, "white_concrete")
for z in (26, 27):                                           # way in, painted for people on foot
    for x in range(24, 31, 2):
        d.set(x, 0, z, "white_concrete")
for z in range(29, 52, 4):
    d.box(28, 0, z, 28, 0, z + 1, "yellow_terracotta")
for x, z in ((15, 52), (18, 53), (21, 52), (37, 53), (54, 30), (55, 24), (1, 40), (0, 33), (1, 26), (55, 46), (0, 48), (52, 53)):
    d.set(x, 1, z, "short_grass")
for x, z, plant in ((17, 52, "poppy"), (19, 52, "cornflower"), (38, 53, "oxeye_daisy")):       # tyres as flower beds
    d.set(x, 1, z, "black_concrete")
    d.set(x, 1, z, "potted_" + plant)

# ---------------------------------------------------------------- diesel canopy, two wings that rise to the sides

CX1, CZ1, CX2, CZ2 = 3, 29, 26, 45


def wing(x):
    return int(abs(x - 14.5) / 1.5)


for x in range(CX1, CX2 + 1):
    for z in range(CZ1, CZ2 + 1):
        edge = z in (CZ1, CZ2) or x in (CX1, CX2)
        half_slab(x, z, 9, wing(x))
        if edge:
            d.set(x, 9 + wing(x) // 2, z, "accent")
            if z in (CZ1, CZ2):
                d.set(x, 10 + wing(x) // 2, z, slab("trim"))
for island in (5, 13, 21):
    d.box(island, 1, 32, island + 1, 1, 42, slab("trim"))
    for z in (32, 42):
        for x in (island, island + 1):
            top = 8 + wing(x) // 2
            d.box(x, 1, z, x, top, z, "accent")
            d.set(x, 1, z, "foundation")
            d.set(x, 2, z, "yellow_concrete")
            for side, dz in (("north", 1), ("south", -1)):
                d.set(x, top, z + dz, stairs("trim", side, top=True))
    for z in (34, 40):                                       # pumps, with hoses to both sides
        for x, side in ((island, "west"), (island + 1, "east")):
            d.set(x, 1, z, "red_concrete")
            d.set(x, 2, z, "red_concrete")
            d.set(x, 3, z, "white_concrete")
            step = -1 if side == "west" else 1
            d.set(x + step, 2, z, f"tripwire_hook[facing={side}]")
            d.set(x + step, 3, z, button(side))
    d.set(island, 2, 36, "cauldron")
    d.set(island, 1, 36, "accent")
for x in (9, 18):
    for z in (31, 35, 39, 43):
        d.set(x, 8 + wing(x) // 2, z, "redstone_lamp")
d.box(5, 0, 32, 6, 0, 42, "paving_2")

# ---------------------------------------------------------------- the lorries


def home(p, n):
    """The container somebody moved into: windows sawn out, stove, bed, shelves."""
    container("orange", "terracotta")(p, n)
    p.box(1, 2, 1, 2, 2, n - 2, "floor")
    p.set(0, 3, 5, None)
    p.clear(0, 3, 5, 0, 4, 5)
    for z in (2, 8):
        p.set(0, 4, z, "glass_pane")
        p.set(3, 4, z, "glass_pane")
        p.set(3, 4, z + 1, "glass_pane")
    p.bed(2, 3, 2, "north", "lime")
    p.set(2, 5, 1, "wood_slab[type=top]")
    p.set(1, 3, 1, "bookshelf")
    p.set(1, 4, 1, "potted_fern")
    p.set(2, 3, 4, "barrel[facing=west]")
    p.set(2, 4, 4, "potted_cactus")
    p.set(2, 3, 7, "smoker[facing=west]")
    p.box(2, 4, 7, 2, 7, 7, "cobblestone_wall")
    p.set(2, 8, 7, "cobblestone_slab[type=bottom]")
    p.set(2, 3, 8, "wood_slab[type=top]")
    p.set(2, 3, 9, "loot:home[facing=west]")
    p.set(1, 3, 9, stairs("wood", "south"))
    for z in (3, 5, 6):
        p.set(1, 3, z, "light_blue_carpet")


def logs(p, n):
    for z in range(0, n):
        for x in range(4):
            p.set(x, 3, z, "wood_log[axis=z]")
            p.set(x, 4, z, "wood_log[axis=z]")
        if z > 0:
            p.set(1, 5, z, "wood_log[axis=z]")
            p.set(2, 5, z, "wood_log[axis=z]")
    for z in (2, 8):
        for x in (0, 3):
            p.box(x, 3, z, x, 5, z, "iron_bars")


def tanker(p, n):
    p.box(1, 2, 0, 2, 2, n - 1, "gray_concrete")
    p.box(0, 3, 0, 3, 5, n - 1, "smooth_quartz")
    for z in range(0, n):
        p.set(0, 2, z, "gray_concrete" if z % 5 == 0 else stairs("smooth_quartz", "east", top=True))
        p.set(3, 2, z, "gray_concrete" if z % 5 == 0 else stairs("smooth_quartz", "west", top=True))
        p.set(0, 6, z, stairs("smooth_quartz", "east"))
        p.set(3, 6, z, stairs("smooth_quartz", "west"))
        p.set(1, 6, z, "smooth_quartz")
        p.set(2, 6, z, "smooth_quartz")
        for x in (0, 3):
            p.set(x, 4, z, "green_concrete")
    for z in (3, 8):
        p.set(2, 7, z, trap("iron", "north"))


def museum(p, n):
    """Statues and vases on their way to somewhere safer."""
    container("blue")(p, n)
    p.box(1, 2, 1, 2, 2, n - 2, "red_wool")
    p.clear(1, 6, n - 2, 1, 6, n - 2)
    p.box(1, 3, n - 2, 1, 6, n - 2, "ladder[facing=north]")
    p.set(1, 3, 1, "loot:treasure[facing=south]")
    p.set(2, 3, 1, "chiseled_quartz_block")
    p.set(2, 4, 1, "gold_block")
    p.set(2, 3, 3, "hay_block")
    p.set(2, 4, 3, "decorated_pot")
    p.set(2, 3, 4, "decorated_pot")
    p.box(2, 3, 6, 2, 4, 6, "quartz_pillar[axis=y]")
    p.set(2, 5, 6, "potted_blue_orchid")
    p.set(2, 3, 8, "loot:books[facing=west]")
    p.set(2, 3, 9, "hay_block")
    p.set(2, 4, 9, "white_glazed_terracotta")


def gnomes(p, n):
    """A curtain-sided trailer, one curtain drawn: the last delivery from the works two towns on."""
    p.box(0, 6, 0, 3, 6, n - 1, "white_concrete")
    p.box(0, 3, n - 1, 3, 5, n - 1, "white_concrete")
    for z in range(0, n - 1):
        p.box(0, 3, z, 0, 5, z, "red_wool" if z % 4 < 2 else "white_wool")
        if z > 5:
            p.box(3, 3, z, 3, 5, z, "red_wool" if z % 4 < 2 else "white_wool")
        elif z == 0:
            p.box(3, 3, z, 3, 5, z, "iron_bars")
        for x in (1, 2, 3):
            if 0 < z < 6 and (x < 3 or z % 3):
                p.set(x, 3, z, "barrel[facing=up]" if x == 1 else "wood_slab[type=bottom]" if x == 2 and z % 2 else "potted_red_mushroom")
                if x == 1:
                    p.set(x, 4, z, "potted_red_mushroom")
    p.box(1, 3, 0, 2, 5, 0, "light_gray_concrete")


def boat(p, n):
    """A little yacht that was supposed to see the sea."""
    for z in range(0, n):
        narrow = z >= n - 2
        for x in range(4):
            if narrow and x in (0, 3):
                continue
            p.set(x, 4, z, "white_concrete")
            if x in (0, 3) or z in (0, n - 1) or narrow:
                p.set(x, 5, z, "light_blue_concrete")
        if not narrow:
            p.set(0, 3, z, "wood_fence" if z in (2, 7) else None)
            p.set(3, 3, z, "wood_fence" if z in (2, 7) else None)
        p.set(1, 3, z, "blue_concrete")
        p.set(2, 3, z, "blue_concrete")
    p.box(0, 6, 4, 3, 6, 7, "white_concrete")
    p.set(0, 6, 5, "light_blue_stained_glass")
    p.set(3, 6, 5, "light_blue_stained_glass")
    p.set(0, 6, 6, "light_blue_stained_glass")
    p.set(3, 6, 6, "light_blue_stained_glass")
    p.clear(1, 6, 4, 2, 6, 4)
    p.box(1, 5, 1, 2, 5, 3, None)
    p.set(1, 5, 1, stairs("wood", "north"))
    p.set(2, 5, 1, stairs("wood", "north"))


def melons(p, n):
    """Left without its lorry, doors open: what remains of the harvest."""
    container("green")(p, n)
    p.clear(1, 3, 0, 2, 5, 0)
    for z in range(3, n - 1):
        for x in (1, 2):
            p.set(x, 3, z, "melon" if (x + z) % 3 else "pumpkin")
            if z > 6:
                p.set(x, 4, z, "melon" if (x * z) % 3 else "hay_block")


d.paste(lorry("light_blue", home), 5, 0, 3)
d.paste(lorry("brown", logs), 11, 0, 5)
d.paste(lorry("green", tanker), 17, 0, 6)
d.paste(lorry("yellow", museum), 21, 0, 5)
d.paste(lorry("red", gnomes), 25, 0, 6)
d.paste(lorry("green", melons, length=13, cab=False), 20, 0, 1, turns=3)
d.paste(lorry("white", boat), 8, 0, 30)
d.box(18, 1, 5, 18, 6, 5, "ladder[facing=north]")
d.set(18, 0, 5, "gravel")

d.box(10, 1, 29, 10, 5, 29, "ladder[facing=north]")           # aboard the yacht
d.set(10, 1, 30, "gray_concrete")
d.set(10, 3, 30, "blue_concrete")
d.set(29, 1, 9, "barrel[facing=up]")
d.set(19, 1, 3, "wood_slab[type=top]")
d.set(19, 1, 2, "wood_slab[type=bottom]")

# The front garden of the container home: deck, awning, vegetables in tyres, washing line, the dog
d.box(2, 2, 5, 4, 2, 10, "wood")
for x in (2, 4):
    for z in (5, 10):
        d.set(x, 1, z, "wood_log")
d.box(2, 3, 5, 2, 3, 10, "wood_fence")
d.box(2, 3, 5, 4, 3, 5, "wood_fence")
d.set(3, 1, 12, stairs("wood", "north"))
d.set(4, 1, 12, stairs("wood", "north"))
d.box(3, 1, 11, 4, 1, 11, "wood")
d.box(3, 2, 11, 4, 2, 11, stairs("wood", "north"))
d.set(2, 1, 11, "wood_fence")
for z in range(5, 11):
    for x in range(2, 5):
        d.set(x, 6, z, "white_wool" if z % 2 else "lime_wool")
for z in (5, 10):
    d.box(2, 4, z, 2, 5, z, "wood_fence")
d.set(3, 3, 6, stairs("wood", "west"))
d.set(4, 3, 6, "potted_red_tulip")
d.set(1, 0, 14, "farmland[moisture=7]")
for x, z in ((1, 14), (2, 14), (1, 15), (2, 15), (1, 16), (2, 16)):
    d.set(x, 0, z, "farmland[moisture=7]")
    d.set(x, 1, z, "carrots[age=7]" if z == 15 else "potatoes[age=6]")
d.set(3, 1, 17, "composter[level=5]")
d.box(1, 1, 19, 1, 3, 19, "wood_fence")
d.box(1, 1, 23, 1, 3, 23, "wood_fence")
d.box(1, 3, 20, 1, 3, 22, "iron_chain[axis=z]")
d.set(1, 2, 20, "white_wall_banner[facing=west]")
for z, colour in ((20, "white"), (22, "light_blue")):
    d.set(1, 2, z, f"{colour}_wool")
d.set(9, 1, 9, "barrel[facing=up]")
d.set(9, 1, 7, "water_cauldron[level=3]")
d.set(3, 1, 14, "heavy_core")                              # his bowl
d.set(4, 1, 14, stairs("wood", "south", top=True))

# ---------------------------------------------------------------- building: shells

RX1, RZ1, RX2, RZ2 = 33, 31, 53, 44                        # restaurant
MZ1 = 17                                                   # wing behind it
d.box(34, 0, 32, 52, 0, 43, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "red_terracotta")
d.walls(RX1, 1, RZ1, RX2, UP - 1, RZ2, "wall")
d.walls(RX1, 1, RZ1, RX2, 1, RZ2, "foundation")
d.box(31, UP, RZ1, 54, UP, 46, "flat_roof")
for x in range(31, 55):
    d.set(x, UP, 46, "trim" if x % 6 else "redstone_lamp")
for z in range(RZ1, 47):
    d.set(31, UP, z, "trim" if z % 5 else "redstone_lamp")
    d.set(54, UP, z, "trim")
d.box(31, UP + 1, 46, 54, UP + 1, 46, "wood_fence")
d.box(31, UP + 1, 32, 31, UP + 1, 46, "wood_fence")
d.box(54, UP + 1, 32, 54, UP + 1, 46, "wood_fence")
# Tall windows between piers, right round the corner
for a, b in ((39, 41), (43, 45), (47, 49), (51, 52)):
    d.box(a, 2, RZ2, b, 4, RZ2, "glass_pane")
for x in (38, 42, 46, 50, 53, 33):
    d.box(x, 1, 45, x, UP - 1, 45, "accent")
    d.set(x, UP - 1, 46, stairs("trim", "north", top=True))
for a, b in ((33, 35), (37, 39), (41, 42)):
    d.box(RX1, 2, a, RX1, 4, b, "glass_pane")
for z in (36, 40, 43):
    d.box(32, 1, z, 32, UP - 1, z, "accent")
    d.set(31, UP - 1, z, stairs("trim", "east", top=True))
for a, b in ((38, 40), (42, 43)):
    d.box(RX2, 2, a, RX2, 4, b, "glass_pane")
d.box(39, 1, 45, 41, 1, 45, "wood_leaves[persistent=true]")
d.box(43, 1, 45, 45, 1, 45, "wood_leaves[persistent=true]")
d.box(47, 1, 45, 49, 1, 45, "wood_leaves[persistent=true]")
d.clear(35, 1, RZ2, 36, 3, RZ2)                              # street door
d.door(35, 1, RZ2, "north", hinge="left")
d.door(36, 1, RZ2, "north", hinge="right")
d.box(35, 3, RZ2, 36, 3, RZ2, "glass_pane")
d.box(34, 4, 45, 37, 4, 45, "red_concrete")

# The wing: two storeys under one shallow roof that tips up towards the road
d.box(34, 0, 18, 52, 0, 30, "floor")
d.walls(RX1, 1, MZ1, RX2, 12, RZ1, "wall")
d.walls(RX1, 1, MZ1, RX2, 1, RZ1, "foundation")
d.box(34, UP, 18, 52, UP, 30, "floor")
d.walls(RX1, UP, MZ1, RX2, UP, RZ1, "trim")


def wing_roof():
    for x in range(32, 55):
        for z in range(16, 34):
            half_slab(x, z, 11, (z - 16) // 3)
            for y in range(11, 15):                              # nothing pokes through
                if y > 11 + (z - 16) // 6:
                    d.blocks.pop((x, y, z), None)
            if x in (32, 54) or z in (16, 33):
                d.set(x, 11 + (z - 16) // 6, z, "trim")


for x in (RX1, RX2):
    for z in range(MZ1, RZ1 + 1):
        d.box(x, 11, z, x, 10 + (z - 16) // 6, z, "wall")

# ---------------------------------------------------------------- restaurant

d.box(34, UP - 1, 32, 52, UP - 1, 43, "white_terracotta")     # a plaster ceiling with a red line round it
d.walls(34, UP - 1, 32, 52, UP - 1, 43, "red_terracotta")
d.clear(36, 1, RZ1, 37, 3, RZ1)                              # to the lobby
d.box(36, 3, RZ1, 37, 3, RZ1, "trim")
for i, x in enumerate((39, 42, 45, 48)):                     # booths, each with its own telephone
    d.box(x, 1, 42, x, 1, 43, stairs("crimson", "west"))
    d.box(x + 2, 1, 42, x + 2, 1, 43, stairs("crimson", "east"))
    d.set(x + 1, 1, 42, "wood_fence")
    d.set(x + 1, 1, 43, "wood_fence")
    d.box(x + 1, 2, 42, x + 1, 2, 43, "white_carpet" if i != 2 else "light_gray_carpet")
for x in (42, 46, 50):
    d.set(x, 3, 43, "tripwire_hook[facing=north]")
for z in (39, 41):                                           # window tables on the west side
    table(35, 1, z)
    d.set(34, 1, z, stairs("crimson", "west"))
    d.set(36, 1, z, stairs("wood", "east"))
# The regulars' round table under the map
d.box(35, 1, 34, 36, 1, 35, "wood_slab[type=top]")
d.set(35, 2, 34, "candle[candles=2,lit=false]")
d.set(36, 2, 35, "flower_pot")
for x, z, side in ((34, 34, "west"), (34, 35, "west"), (35, 36, "south"), (36, 36, "south"), (37, 35, "east")):
    d.set(x, 1, z, stairs("wood", side))
sea = {(38, 2), (38, 3), (39, 4), (38, 4)}
for x in range(38, 43):
    for y in range(2, 5):
        d.set(x, y, 31, "light_blue_terracotta" if (x, y) in sea else "yellow_terracotta" if (x + y) % 4 == 0 else "lime_terracotta")
for x, y in ((39, 3), (41, 4), (42, 2), (40, 2)):
    d.set(x, y, 32, button("south", "crimson"))
# Counter, stools, coffee, and the shelf where every regular had a mug
d.box(43, 1, 37, 51, 1, 37, "red_terracotta")
d.box(43, 2, 37, 51, 2, 37, "smooth_quartz_slab[type=bottom]")
for x in range(43, 52, 2):
    d.set(x, 1, 38, "crimson_fence")
    d.set(x, 2, 38, "red_carpet")
d.box(43, 1, 35, 52, 5, 35, "white_terracotta")
d.clear(43, 1, 35, 43, 2, 35)                                # kitchen door
d.clear(46, 2, 35, 49, 3, 35)                                # the pass
d.box(46, 2, 35, 49, 2, 35, "smooth_quartz_slab[type=bottom]")
d.box(44, 4, 36, 51, 4, 36, "wood_slab[type=bottom]")
for x in range(44, 52):
    d.set(x, 5, 36, "flower_pot" if x not in (47, 50) else None)
d.set(50, 1, 36, "barrel[facing=south]")
d.set(51, 1, 36, "loot:shop[facing=west]")
d.box(42, 1, 32, 42, 5, 35, "white_terracotta")
d.box(43, 0, 32, 52, 0, 34, "light_gray_concrete")
for x, block in ((44, "smoker[facing=south]"), (45, "smoker[facing=south]"), (46, "blast_furnace[facing=south]"), (47, "smooth_quartz"), (48, "water_cauldron[level=2]"), (49, "smooth_quartz"), (50, "iron_block"), (51, "loot:kitchen[facing=south]")):
    d.set(x, 1, 32, block)
d.set(47, 2, 32, "cake[bites=3]")
d.box(44, 4, 32, 46, 4, 32, "iron_bars")
d.box(44, 5, 32, 46, 5, 32, "light_gray_concrete")
d.box(50, 2, 32, 50, 3, 32, "iron_block")
d.box(52, 1, 33, 52, 1, 34, "barrel[facing=up]")
for x, z in ((36, 38), (41, 40), (46, 40), (50, 40)):        # ceiling lamps
    d.set(x, 5, z, "redstone_lamp")
d.box(52, 1, 39, 52, 2, 39, "jukebox")
d.set(52, 2, 39, "note_block")
d.set(52, 1, 40, "decorated_pot")

# ---------------------------------------------------------------- lobby, showers, laundry

d.clear(33, 1, 27, 33, 3, 28)                                # door to the yard, under its own little roof
d.door(33, 1, 27, "east", hinge="left")
d.door(33, 1, 28, "east", hinge="right")
d.box(33, 3, 27, 33, 3, 28, "glass_pane")
d.box(31, 4, 26, 32, 4, 29, slab("roof"))
d.set(31, 1, 26, "wood_fence"); d.set(31, 2, 26, "wood_fence"); d.set(31, 3, 26, "wood_fence")
d.set(31, 1, 29, "wood_fence"); d.set(31, 2, 29, "wood_fence"); d.set(31, 3, 29, "wood_fence")
d.box(33, 2, 20, 33, 4, 23, "glass_pane")
d.box(40, 1, 18, 40, UP - 1, 30, "white_terracotta")
d.clear(40, 1, 24, 40, 3, 25)
d.box(41, 1, 23, 52, UP - 1, 23, "white_terracotta")
d.box(41, 1, 26, 52, UP - 1, 26, "white_terracotta")
d.box(41, 0, 24, 52, 0, 25, "light_gray_concrete")
d.box(41, 0, 18, 52, 0, 22, lambda x, y, z: "cyan_terracotta" if (x + z) % 2 else "prismarine_bricks")
d.box(41, 0, 27, 52, 0, 30, "polished_diorite")
# The desk: keys to nine bunks and three showers
d.box(37, 1, 28, 39, 1, 28, "wood")
d.set(37, 2, 28, "bell[attachment=floor,facing=west]")
d.set(39, 1, 28, None)
d.set(38, 1, 29, stairs("wood", "south"))
for x in range(37, 40):
    for y in (2, 3):
        d.set(x, y, 30, "tripwire_hook[facing=north]") if (x, y) not in ((38, 2), (39, 3)) else None
d.set(39, 1, 30, "loot:shop[facing=west]")
d.clear(36, 1, 28, 36, 3, 30)
for z in (18, 19):                                           # shelves with things forgotten at home
    d.set(34, 1, z, "barrel[facing=east]")
    d.set(34, 2, z, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_3_occupied=true]")
d.set(34, 1, 21, stairs("wood", "west"))
d.set(34, 1, 22, stairs("wood", "west"))
for i, x in enumerate((41, 45, 49)):                         # showers, each a little different
    if i:
        d.box(x - 1, 1, 18, x - 1, UP - 1, 22, "white_terracotta")
    d.door(x + 1, 1, 23, "north", hinge="right")
    d.set(x + 2, 4, 18, "lightning_rod[facing=down]")
    d.set(x + 2, 5, 18, "iron_chain[axis=y]")
    d.box(x + 2, 1, 19, x + 2, 2, 19, "light_blue_stained_glass_pane")
    d.set(x + 2, 1, 21, "cauldron")
    d.set(x, 1, 21, "wood_slab[type=bottom]")
    d.set(x, 2, 21, ("white", "lime", "magenta")[i] + "_carpet")
    d.set(x, 1, 18, "smooth_quartz_stairs[facing=north]")
    d.box(x + 1, 4, 17, x + 1, 4, 17, "glass_pane")
d.box(47, 1, 27, 47, UP - 1, 30, "white_terracotta")         # laundry | toilets
d.clear(43, 1, 26, 44, 2, 26)
d.door(49, 1, 26, "south")
for x in (41, 42, 43, 44):
    d.set(x, 1, 30, "smooth_quartz")
    d.set(x, 2, 30, "dropper[facing=north]")
d.set(46, 1, 28, "loot:home[facing=west]")
d.set(46, 1, 30, "yellow_wool")
d.set(46, 1, 29, "light_blue_wool")
d.set(41, 1, 27, stairs("wood", "west"))
for x in (48, 50, 52):
    d.set(x, 1, 30, "smooth_quartz_stairs[facing=south]")
    if x < 52:
        d.box(x + 1, 1, 29, x + 1, 2, 30, "white_terracotta")
d.set(52, 1, 27, "water_cauldron[level=1]")
for x in (43, 49):
    d.set(x, 5, 24, "redstone_lamp")
for a in (19, 21):
    d.box(53, 3, a, 53, 4, a, "glass_pane")
d.box(53, 2, 24, 53, 4, 25, "glass_pane")
d.box(53, 3, 28, 53, 4, 29, "glass_pane")

d.box(33, 0, 27, 33, 0, 28, "floor")
d.box(35, 0, RZ2, 36, 0, RZ2, "white_terracotta")
d.box(35, 1, 23, 36, 1, 27, lambda x, y, z: "orange_carpet" if z % 2 else "brown_carpet")
for z, colour in ((23, "red"), (22, "light_blue")):         # machines for cold drinks and hot soup
    d.box(39, 1, z + 3, 39, 2, z + 3, f"{colour}_concrete")
    d.set(38, 2, z + 3, button("west"))
d.box(34, 1, 30, 35, 1, 30, "chiseled_bookshelf[facing=north,slot_1_occupied=true,slot_2_occupied=true,slot_4_occupied=true]")
d.set(34, 2, 30, "potted_fern")
d.box(34, 5, 25, 39, 5, 25, "wood_beam[axis=x]")
d.set(36, 4, 25, "redstone_lamp")

# ---------------------------------------------------------------- upstairs: lounge and bunk rooms

d.flight(39, 1, 24, "north", 6, width=1)
d.flight(38, 1, 24, "north", 6, width=1)
for z in range(19, 25):
    d.set(37, UP + 1, z, "wood_fence")
d.box(37, UP + 1, 25, 39, UP + 1, 25, "wood_fence")
F = UP + 1
d.box(40, F, 18, 40, 11, 30, "white_terracotta")
d.clear(40, F, 26, 40, F + 1, 27)
d.box(41, F, 24, 52, 11, 24, "wood")
# North side: three bunk rooms. South side: a dormitory that shares one long window
d.clear(41, F, 25, 52, F + 3, 30)
for x in (44, 48):
    d.box(x, F, 18, x, 11, 23, "wood")
for i, x in enumerate((41, 45, 49)):
    d.door(x + (1 if i < 2 else 2), F, 24, "north", hinge="left")
    d.box(x + 1, F + 1, 17, x + 1, F + 2, 17, "glass_pane")
for x, colour, second in ((41, "red", "gray"), (45, "blue", "yellow"), (49, "green", "white")):
    d.bed(x, F, 19, "north", colour)
    if x != 45:                                              # the berth above
        d.box(x, F + 1, 18, x, F + 1, 19, None)
        d.bed(x, F + 2, 19, "north", second) if x == 41 else None
        if x == 41:
            d.box(x, F + 1, 18, x, F + 1, 19, "wood_slab[type=top]")
d.set(43, F, 18, "barrel[facing=up]")
d.set(43, F + 1, 18, "candle[candles=1,lit=false]")
d.set(43, F, 22, stairs("wood", "east"))
d.set(47, F, 18, "bookshelf")
d.set(47, F + 1, 18, "potted_blue_orchid")
d.bed(47, F, 21, "south", "yellow")
d.set(52, F, 18, "crafting_table")
d.set(52, F, 20, "loot:home[facing=west]")
d.box(50, F, 20, 51, F, 21, "green_carpet")
d.box(42, F, 20, 42, F, 21, "red_carpet")
# Dormitory: curtained berths along the wall to the terrace
for i, x in enumerate((43, 46, 49)):
    d.bed(x, F, 30, "east", ("orange", "cyan", "purple")[i])
    d.box(x + 2, F, 30, x + 2, F + 2, 30, "wood")
d.box(42, F, 30, 42, F + 2, 30, "wood")
d.box(42, F + 2, 30, 51, F + 2, 30, "wood_slab[type=top]")
for x in (43, 47, 49, 50):
    d.set(x, F + 3, 30, "barrel[facing=north]" if x % 2 else "white_wool")
d.box(41, F + 1, 31, 41, F + 2, 31, "glass_pane")
for x in (43, 44, 46, 47, 49, 50):
    d.set(x, F + 1, 31, "glass_pane")
d.box(53, F + 1, 26, 53, F + 2, 28, "glass_pane")
d.box(53, F + 1, 20, 53, F + 2, 21, "glass_pane")
d.box(41, F, 26, 51, F, 27, "gray_carpet")
# Lounge: a sofa before the television, books, and the way out to the terrace
d.box(33, F + 1, 20, 33, F + 2, 23, "glass_pane")
d.box(33, F + 1, 26, 33, F + 2, 28, "glass_pane")
d.set(34, F, 30, "wood"); d.set(35, F, 30, "wood")
d.set(34, F + 1, 30, "black_concrete"); d.set(35, F + 1, 30, "gray_stained_glass")
d.box(34, F, 27, 35, F, 27, stairs("warped", "north"))
d.box(34, F, 28, 35, F, 28, "cyan_carpet")
d.set(34, F, 18, "bookshelf"); d.set(35, F, 18, "bookshelf"); d.set(34, F + 1, 18, "bookshelf")
d.set(34, F, 19, "loot:books[facing=east]")
table(35, F, 22)
d.set(35, F, 23, stairs("wood", "south"))
d.set(35, F, 21, stairs("wood", "north"))
d.door(38, F, 31, "north")

# The terrace: deckchairs facing the road, crates of herbs, a barbecue, and the vent of the kitchen
for x in (39, 42, 45):
    d.set(x, F, 42, stairs("wood", "north"))
    d.set(x, F, 43, slab("wood"))
d.set(43, F, 42, "barrel[facing=up]")
d.set(33, F, 34, "smoker[facing=east]")
d.box(33, F, 36, 33, F, 39, "composter[level=8]")
d.box(44, F, 33, 47, F + 1, 35, "light_gray_concrete")
d.box(45, F + 2, 34, 46, F + 2, 34, "iron_bars")
d.box(49, F, 34, 51, F, 36, "light_gray_concrete")
d.box(49, F + 1, 34, 51, F + 1, 36, "smooth_stone_slab[type=bottom]")
# Fire escape down the east side
d.clear(54, UP, 32, 54, UP + 1, 39)
d.box(54, UP, 39, 54, UP, 40, "flat_roof")
d.clear(54, UP + 1, 39, 54, UP + 1, 40)
d.flight(54, 1, 33, "south", 6, under=None)
d.box(55, UP + 1, 38, 55, UP + 1, 41, None)
d.box(53, UP + 1, 32, 53, UP + 1, 38, "wood_fence")
d.box(54, 0, 30, 55, 0, 33, "paving")

# ---------------------------------------------------------------- repair bay

GX1, GZ1, GX2, GZ2 = 37, 1, 53, 13
d.box(GX1, 0, GZ1, GX2, 0, GZ2, "light_gray_concrete")
d.walls(GX1, 1, GZ1, GX2, 8, GZ2, "wall")
d.walls(GX1, 1, GZ1, GX2, 1, GZ2, "foundation")
for x in range(GX1, GX2 + 1, 4):                             # buttresses
    d.box(x, 1, GZ1 - 1, x, 7, GZ1 - 1, "accent")
    d.box(x, 1, GZ2 + 1, x, 7, GZ2 + 1, "accent")
    if x < GX2:
        d.box(x + 1, 4, GZ1, x + 3, 6, GZ1, "glass_pane")
        d.box(x + 1, 4, GZ2, x + 3, 6, GZ2, "glass_pane")
for x in range(GX1 - 1, GX2 + 2):
    for z in range(GZ1 - 1, GZ2 + 2):
        h = min(z - GZ1 + 1, GZ2 + 1 - z)
        half_slab(x, z, 9, h)
        if x in (GX1, GX2):
            d.box(x, 9, z, x, 8 + h // 2, z, "wall") if h > 1 else None
for x in range(41, 51):                                      # skylights and the ventilator
    d.set(x, 11, 5, "glass")
    d.set(x, 11, 9, "glass")
d.box(45, 13, 7, 46, 13, 7, "iron_bars")
d.box(44, 14, 7, 47, 14, 7, slab("roof"))
d.box(45, 12, 7, 46, 12, 7, "accent")
d.clear(GX1, 1, 4, GX1, 6, 10)                               # roller door, stuck half-way up
d.box(GX1, 5, 4, GX1, 6, 10, lambda x, y, z: "light_gray_concrete" if y % 2 else "white_concrete")
d.box(GX1 - 1, 7, 3, GX1 - 1, 7, 11, "accent")
d.box(GX1 - 1, 1, 3, GX1 - 1, 6, 3, "yellow_concrete")
d.box(GX1 - 1, 1, 11, GX1 - 1, 6, 11, "yellow_concrete")
d.box(32, 0, 4, 36, 0, 10, "road")
# The pit, and the tractor that stands over it with its cab tipped forward
d.dig(42, -1, 6, 49, 0, 7)
d.box(42, -2, 6, 49, -2, 7, "polished_andesite")
d.box(48, -1, 6, 48, -1, 7, stairs("stone_brick", "east"))
d.box(49, -1, 6, 49, -1, 7, "stone_bricks")
d.box(49, 0, 6, 49, 0, 7, stairs("stone_brick", "east"))
d.box(41, 0, 5, 50, 0, 5, "yellow_concrete")
d.box(41, 0, 8, 50, 0, 8, "yellow_concrete")
d.set(42, -1, 6, "cauldron")
d.box(41, 2, 5, 48, 2, 5, "gray_concrete")
d.box(41, 2, 8, 48, 2, 8, "gray_concrete")
for x in (42, 46, 48):
    d.set(x, 1, 5, "black_concrete")
    d.set(x, 1, 8, "black_concrete")
d.box(42, 2, 6, 43, 3, 7, "polished_andesite")              # the engine
d.box(42, 4, 6, 42, 4, 7, "copper_block")
for y in range(2, 6):                                        # the cab, on its nose
    d.box(39, y, 5, 40, y, 8, "purple_concrete")
d.box(38, 3, 5, 38, 4, 8, "gray_stained_glass")
d.box(38, 5, 5, 38, 5, 8, "purple_concrete")
d.box(38, 2, 5, 38, 2, 8, "purple_concrete")
d.clear(39, 3, 6, 40, 4, 7)
# Tyres, benches, compressor, parts loft
for x in range(39, 46):
    d.set(x, 1, 2, "black_concrete")
    if x not in (41, 42):
        d.set(x, 2, 2, "black_concrete" if x % 2 else "polished_blackstone_slab[type=bottom]")
for x, block in ((39, "crafting_table"), (40, "smithing_table"), (41, "wood"), (42, "loot:tools[facing=north]"), (43, "wood"), (44, "anvil[facing=east]")):
    d.set(x, 1, 12, block)
d.set(41, 2, 12, "grindstone[face=floor,facing=east]")
for x in (39, 40, 43):
    d.set(x, 3, 12, "tripwire_hook[facing=north]")
d.box(47, 5, 2, 52, 5, 12, "wood")
d.clear(47, 5, 5, 48, 5, 8)
d.flight(52, 1, 7, "north", 5, material="wood")
d.box(47, 6, 9, 47, 6, 12, "wood_fence")
d.box(47, 6, 2, 47, 6, 4, "wood_fence")
d.box(49, 6, 5, 49, 6, 8, "wood_fence")
d.box(48, 6, 4, 48, 6, 4, "wood_fence")
d.box(48, 6, 9, 48, 6, 9, "wood_fence")
d.box(51, 6, 4, 51, 6, 7, "wood_fence")
d.set(49, 6, 12, "loot:warehouse[facing=north]")
for x, z in ((50, 12), (52, 12), (52, 11), (48, 12), (48, 11), (48, 2), (49, 2), (49, 3)):
    d.set(x, 6, z, "barrel[facing=up]")
d.set(52, 7, 12, "barrel[facing=north]")
d.set(50, 7, 12, "black_concrete")
d.box(50, 1, 11, 51, 2, 12, "light_blue_concrete")         # compressor
d.set(50, 3, 12, "lever[face=floor,facing=north]")
d.set(46, 8, 7, None)
for x in (40, 44, 48):                                       # crane rail and hook
    d.box(x, 8, 2, x, 8, 12, "wood_beam[axis=z]")
d.box(44, 5, 7, 44, 7, 7, "iron_chain[axis=y]")
d.door(46, 1, GZ2, "north")                                  # to the alley
d.box(38, 1, 15, 38, 1, 15, "black_concrete")
for x, y, z in ((39, 1, 15), (40, 1, 15), (39, 2, 15), (50, 1, 15), (51, 1, 15), (51, 2, 15), (52, 1, 15)):
    d.set(x, y, z, "black_concrete")

# ---------------------------------------------------------------- the sign, forty metres up

SX, SY, SZ = 45.5, 33, 50
for x in (42, 49):                                           # two legs with rungs of steel between them
    d.box(x, 1, SZ, x, 25, SZ, "accent")
    d.box(x - 1, 1, SZ, x + 1, 1, SZ, "foundation")
    d.set(x, 1, SZ - 1, "foundation")
    d.set(x, 1, SZ + 1, "foundation")
for y in (6, 25):
    d.box(43, y, SZ, 48, y, SZ, "accent")
for x in range(37, 55):
    for y in range(25, 42):
        r = math.hypot(x - SX, y - SY)
        if r <= 7.7:
            if r > 5.6:                                      # the tyre, with treads
                for z in range(SZ - 1, SZ + 2):
                    if not (r > 7 and z != SZ):
                        d.set(x, y, z, "black_concrete" if r > 6.4 or z == SZ else "gray_concrete")
            else:
                d.set(x, y, SZ, "white_concrete")
for z in (SZ - 1, SZ + 1):                                   # fork and knife
    for x, y1, y2 in ((41, 34, 36), (43, 29, 36), (45, 34, 36), (48, 29, 37), (49, 32, 36)):
        d.box(x, y1, z, x, y2, z, "red_concrete")
    d.box(41, 33, z, 45, 33, z, "red_concrete")
# The arrow with its bulbs: down there, by the pumps
for x in range(36, 53):
    for y in range(17, 24):
        head = x < 41 and abs(y - 20) <= x - 36
        if head or x >= 41 and abs(y - 20) <= 1:
            d.set(x, y, SZ, "yellow_concrete")
            rim = head and abs(y - 20) == x - 36 or x >= 41 and abs(y - 20) == 1 and x % 2 or x == 52
            if rim:
                d.set(x, y, SZ - 1, "redstone_lamp")
                d.set(x, y, SZ + 1, "redstone_lamp")
# Prices, for as long as there were any
for y, colour in ((9, "white"), (11, "white"), (13, "white")):
    d.box(43, y, SZ, 48, y, SZ, f"{colour}_concrete")
    d.box(43, y + 1, SZ, 48, y + 1, SZ, "accent")
    for x in (45, 46, 48):
        d.set(x, y, SZ - 1, button("north"))
        d.set(x, y, SZ + 1, button("south"))
    d.set(43, y, SZ, ("red", "green", "yellow")[(y - 9) // 2] + "_concrete")
# A ladder to the fitter's platform, where someone kept watch
d.box(50, 1, SZ, 50, 24, SZ, "ladder[facing=east]")
d.clear(51, 1, SZ, 51, 1, SZ)
d.box(50, 0, SZ, 51, 0, SZ, "paving")
d.box(43, 24, SZ, 52, 24, SZ, "wood")
d.box(43, 24, SZ - 2, 52, 24, SZ - 1, "wood")
d.box(43, 24, SZ + 1, 52, 24, SZ + 1, "wood")
d.set(50, 24, SZ, "ladder[facing=east]")
wing_roof()                                                  # last, so that no partition shows through
d.save()
