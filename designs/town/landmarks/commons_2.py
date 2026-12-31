"""The commons of a town where people live: a garage for buses that has become everybody's house.

Three great doors under an arched roof. The middle one never closes, behind the left one is the kitchen with a hatch to the yard, under the half-open
shutter on the right the workshop. Inside, the lorry that broke down here is the stage, the inspection pit is the warmest seat in town, and
over both aisles run the sleeping lofts, joined by a gallery behind the big window. In the yard a fire, the bell, the vegetable
patch, and the tanker that keeps the rain from the roof. A wheel made of car doors turns on the ridge.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("commons_2", "Great hall", world="town", entrance=14)
S = d.size
rnd = d.random
LANTERN = "lantern[hanging=true]"
STANDING = "lantern[hanging=false]"
X1, Z1, X2, Z2 = 2, 2, 25, 17                          # the outer walls
RIBS = (2, 6, 10, 14, 17)
LOFT = 5


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def candles(n, colour="white"):
    return f"{colour}_candle[candles={n},lit=true]"


def smoking(x, y, z):
    """The top of a chimney in use: embers inside four sheets, so that the smoke is seen from the road."""
    d.set(x, y, z, "campfire[facing=north,lit=true]")
    for side, (a, c) in {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}.items():
        d.set(x + a, y, z + c, trap(side, open=True, kind="iron"))


def hang(x, y, z, length=1):
    """A lantern on a chain under layer y."""
    for n in range(1, length + 1):
        d.set(x, y - n, z, "iron_chain[axis=y]")
    d.set(x, y - length - 1, z, LANTERN)


def vault(x):
    """The upper side of the roof over x, in half blocks."""
    return round(2 * (7 + 6 * math.sqrt(max(0, 1 - ((x - 13.5) / 13.1) ** 2))))


# ---------------------------------------------------------------- the ground

for x in range(S):
    for z in range(S):
        n = rnd.random()
        yard = z > Z2 and (11 <= x <= 17 or z < 20 and 3 <= x <= 23 or math.hypot(x - 5.5, z - 23) < 3.7 + n * 0.5)
        beside = z == 1 or x in (1, 26) and z < 19
        if yard:
            block = "cobbles" if n < 0.55 else "paving_2" if n < 0.75 else "dirt_path"
        elif beside:
            block = "dirt_path" if n < 0.4 else "coarse_dirt" if n < 0.5 else "grass"
        else:
            block = "dirt_path" if n < 0.06 else "grass"
            if block == "grass" and 0.1 < n < 0.36:
                d.set(x, 1, z, "short_grass" if n < 0.27 else "fern" if n < 0.31 else "oxeye_daisy" if n < 0.335 else "cornflower")
        d.set(x, 0, z, block)


# ---------------------------------------------------------------- the shell

def shell():
    d.clear(X1 - 1, 1, Z1, X2 + 1, 20, Z2 + 1)
    # an old workshop floor, with the yellow lines still on it, and boards where people live
    d.box(X1, 0, Z1, X2, 0, Z2, lambda x, y, z: "floor" if x < 9 or x > 18 else "yellow_terracotta" if x in (9, 18) else "smooth_stone" if (x // 3 + z // 3) % 2 else "polished_andesite")
    for x in range(X1, X2 + 1):
        top = (vault(x) - 1) // 2
        d.box(x, 1, Z1, x, top, Z1, "wall"), d.box(x, 1, Z2, x, top, Z2, "wall")
    d.box(X1, 1, Z1, X1, 9, Z2, "wall"), d.box(X2, 1, Z1, X2, 9, Z2, "wall")
    d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
    # long sides: piers, and a window of another house in every bay
    panes = ["glass_pane", "light_blue_stained_glass_pane", "glass_pane", "glass_pane", "yellow_stained_glass_pane", "glass_pane", "lime_stained_glass_pane"]
    for side, (x, out) in enumerate(((X1, X1 - 1), (X2, X2 + 1))):
        for z in RIBS:
            d.box(out, 1, z, out, 6, z, "accent"), d.set(out, 7, z, stairs("trim", "east" if side == 0 else "west")), d.set(out, 1, z, "foundation")
        for i, (a, b) in enumerate(((3, 5), (7, 9), (11, 13), (15, 16))):
            for z in range(a, b + 1):
                if (z - a) % 4 != 3:
                    d.set(x, 3, z, panes[(i * 3 + side + z % 2) % 7]), d.set(x, 2, z, "wood" if i % 2 else "accent"), d.set(x, 7, z, panes[(i + side * 2 + (z == a)) % 7] if z != b or i == 3 else "wood")
                d.set(x, 4, z, panes[(i + side) % 7] if (i + side) % 2 else "wood")
            d.box(out, 5, a, out, 5, b, trap("west" if side == 0 else "east", "top") if (i + side) % 2 else None)
            if (i + side) % 2 == 0:
                d.box(out, 2, a, out, 2, b, slab("wood", True)), d.set(out, 3, a, ("potted_red_tulip", "potted_cornflower")[side]), d.set(out, 3, b, ("potted_oxeye_daisy", "potted_allium")[side])
    # ribs: posts along the nave, ties across it
    for z in RIBS[1:-1]:
        for x in (8, 19):
            d.box(x, 1, z, x, (vault(x) - 1) // 2, z, log())
        d.box(9, 10, z, 18, 10, z, log(axis="x"))
        for x, side in ((9, "west"), (18, "east")):
            d.set(x, 9, z, stairs("wood", side, True))
        d.set(13, 11, z, log()), d.set(14, 11, z, log())
    # the roof, in sheets; some are new
    for x in range(X1 - 1, X2 + 2):
        here = vault(x)
        lower = min(vault(x - 1) if x > X1 - 1 else here, vault(x + 1) if x < X2 + 1 else here)
        for z in range(Z1 - 1, Z2 + 2):
            patch = (x // 3 * 7 + z // 4 * 5) % 13
            sheet = "waxed_weathered_cut_copper" if patch == 4 else "wood" if patch == 9 else "roof"
            y, double = (here - 1) // 2, f"{sheet}_slab[type=double]"          # whole blocks of roof can look different from the slabs
            d.set(x, y, z, double if here % 2 == 0 and here - lower > 1 else slab(sheet, here % 2 == 0))
            if here - lower > 2 or here % 2 and here - lower > 1:
                d.set(x, y - 1, z, double)
    # a skylight along the ridge
    d.clear(12, 12, 4, 15, 13, 15)
    d.box(12, 12, 4, 15, 12, 15, None)
    for z in range(4, 16):
        for x in (12, 15):
            d.set(x, 12, z, "glass" if z % 4 else "wood"), d.set(x, 13, z, slab("roof"))
        d.set(13, 13, z, slab("roof", True) if z % 4 == 0 else "glass"), d.set(14, 13, z, slab("roof", True) if z % 4 == 0 else "glass")
    d.box(12, 12, 4, 15, 12, 4, "wood"), d.box(12, 12, 15, 15, 12, 15, "wood")


def front():
    z = Z2
    # piers standing forward
    for a, b in ((2, 3), (9, 10), (17, 18), (24, 25)):
        d.box(a, 1, z, b, 6, z + 1, "accent"), d.box(a, 1, z + 1, b, 1, z + 1, "foundation")
        d.box(a, 7, z + 1, b, 7, z + 1, stairs("trim", "north"))
    d.box(X1, LOFT, z, X2, LOFT, z, "foundation"), d.box(4, LOFT, z + 1, 23, LOFT, z + 1, None)
    # the window over the doors: an arch full of whatever panes fitted
    colours = ["", "", "yellow_stained_", "", "light_blue_stained_", "", "", "orange_stained_", "", "", "white_stained_", "", "lime_stained_"]
    for x in range(5, 23):
        for y in range(6, (vault(x) - 1) // 2 - 1):
            d.set(x, y, z, log() if x in (7, 10, 17, 20) else log(axis="x") if y == 9 and 10 < x < 17 else f"{colours[(x * 5 + y * 3) % 13]}glass_pane")
    for x in (4, 23):
        d.set(x, 7, z, "glass_pane")
    # the middle door, folded back for good
    d.clear(11, 1, z, 16, 4, z)
    for x, side in ((11, "west"), (16, "east")):
        for c in (1, 2):
            d.box(x, 1, z + c, x, 4, z + c, lambda x, y, zz: "wood" if y != 3 else "glass_pane")
        d.set(x, 5, z + 1, slab("wood")), d.set(x, 5, z + 2, slab("wood"))
        d.set(x, 1, z + 3, "barrel[facing=up]"), d.set(x, 2, z + 3, "potted_flowering_azalea_bush" if x == 11 else "potted_azalea_bush")
    for x in (12, 15):
        d.set(x, 4, z + 1, None), d.set(x, 4, z, stairs("wood", "west" if x == 12 else "east", True))
    # left: closed with parts of four houses, and a hatch where the soup comes out
    d.box(4, 1, z, 8, 4, z, lambda x, y, zz: "foundation" if y == 1 else ("wood", "wall", "wood", "accent", "wood")[x - 4])
    d.box(5, 2, z, 7, 3, z, None), d.clear(5, 2, z, 7, 3, z), d.box(5, 1, z, 7, 1, z, "wood"), d.box(5, 1, z + 1, 7, 1, z + 1, slab("wood", True))
    d.set(5, 2, z + 1, candles(3, "orange")), d.set(7, 2, z + 1, "decorated_pot[facing=south]"), d.set(4, 3, z, "yellow_stained_glass_pane"), d.set(8, 3, z, "glass_pane")
    for x in range(4, 9):
        d.set(x, 4, z + 1, f"{'red' if x % 2 else 'white'}_wool_slab[type=top]"), d.set(x, 4, z + 2, f"{'red' if x % 2 else 'white'}_wool_slab[type=bottom]")
    # right: the shutter, stuck half-way since they moved in
    d.clear(19, 1, z, 23, 4, z)
    d.box(19, 4, z, 23, 4, z, "iron_trapdoor[facing=south,half=bottom,open=true]"), d.box(19, 4, z, 23, 4, z, "light_gray_concrete"), d.box(19, 5, z + 1, 23, 5, z + 1, "light_gray_concrete_slab[type=bottom]")
    d.box(19, 0, z, 23, 0, z, "smooth_stone")
    d.set(10, 4, z + 2, None)
    for x in (9, 18):
        d.set(x, 3, z + 2, "lantern[hanging=true]"), d.set(x, 4, z + 2, slab("trim", True))


def back():
    z = Z1
    d.box(X1 + 4, 1, z, X1 + 4, 2, z, None)
    for x in (2, 8, 13, 14, 19, 25):
        d.box(x, 1, z - 1, x, 6, z - 1, "accent"), d.set(x, 7, z - 1, stairs("trim", "south")), d.set(x, 1, z - 1, "foundation")
    d.box(10, 8, z, 17, 10, z, lambda x, y, zz: "wood" if x in (13, 14) else "glass_pane" if (x + y) % 5 else "light_blue_stained_glass_pane")
    for a in (4, 21):
        d.box(a, 7, z, a + 2, 7, z, "glass_pane")
    # wood for the winter and a hen-house without hens: hives
    d.box(9, 1, z - 1, 18, 7, z - 1, lambda x, y, zz: "accent" if x in (13, 14) else "foundation" if y == 1 else "wood" if (x + y // 3) % 4 else "wall")
    for x in range(9, 13):
        d.box(x, 1, z - 2, x, 3 if x % 2 else 2, z - 2, log("wood_log", "z"))
    d.box(9, 4, z - 2, 12, 4, z - 2, slab("roof"))
    z -= 1
    d.set(15, 1, z - 1, "wood"), d.set(15, 2, z - 1, "beehive[facing=north,honey_level=5]"), d.set(17, 1, z - 1, "wood"), d.set(17, 2, z - 1, "beehive[facing=north,honey_level=2]"), d.set(16, 0, z - 1, "grass"), d.set(16, 1, z - 1, "poppy")
    z += 1
    for x, f in ((3, "allium"), (4, "poppy"), (5, "oxeye_daisy"), (15, None), (22, "azure_bluet"), (23, "cornflower"), (24, "fern")):
        if f:
            d.set(x, 0, z - 1, "grass"), d.set(x, 1, z - 1, f)
    # the kitchen chimney, outside on the west wall
    d.box(X1 - 1, 1, 11, X1 - 1, 9, 12, "wall"), d.box(X1 - 1, 1, 11, X1 - 1, 1, 12, "foundation"), d.set(X1 - 1, 10, 12, "wall"), d.set(X1 - 1, 10, 11, stairs("trim", "south")), d.set(X1 - 1, 11, 12, "wall")
    smoking(X1 - 1, 12, 12)


# ---------------------------------------------------------------- lofts: over both aisles, with a gallery behind the window

def lofts():
    d.box(3, LOFT, 3, 8, LOFT, 16, "floor"), d.box(19, LOFT, 3, 24, LOFT, 16, "floor"), d.box(9, LOFT, 14, 18, LOFT, 16, "floor")
    d.box(8, LOFT, 3, 8, LOFT, 14, log(axis="z")), d.box(19, LOFT, 3, 19, LOFT, 14, log(axis="z")), d.box(8, LOFT, 14, 19, LOFT, 14, log(axis="x"))
    d.flight(7, 1, 3, "west", 5), d.flight(20, 1, 3, "east", 5)
    for x in (8, 19):
        for z in range(3, 14):
            if z not in RIBS:
                d.set(x, LOFT + 1, z, "wood_fence")
    d.box(9, LOFT + 1, 14, 18, LOFT + 1, 14, "wood_fence")
    d.box(4, LOFT + 1, 4, 7, LOFT + 1, 4, "wood_fence"), d.box(20, LOFT + 1, 4, 23, LOFT + 1, 4, "wood_fence")
    # three berths on each side, behind curtains
    y = LOFT + 1
    for x, into, side, sets in ((3, 1, "east", (("orange", "yellow"), ("light_blue", "white"), ("green", "lime"))), (24, -1, "west", (("red", "pink"), ("purple", "magenta"), ("cyan", "light_blue")))):
        for i, (cover, rug) in enumerate(sets):
            z = 7 + 4 * i
            d.box(x, y, z - 1, x + into, y + 1, z - 1, f"{cover}_wool")
            d.bed(x, y, z + 1, "north", cover)
            d.set(x + into, y, z, f"{rug}_carpet"), d.set(x + into, y, z + 1, f"{rug}_carpet"), d.set(x + 2 * into, y, z, f"{rug}_carpet"), d.set(x + 2 * into, y, z + 1, f"{rug}_carpet")
            if i == 1:
                d.set(x, y, z + 2, "barrel[facing=up]"), d.set(x, y + 1, z + 2, candles(1 + i))
            elif i == 0 and into == 1:
                d.loot(x, y, z + 2, "home", side)
            elif i == 0:
                d.set(x, y, z + 2, "crafting_table"), d.set(x, y + 1, z + 2, "potted_fern")
    # the gallery: a sofa towards the window, books, plants that like the sun
    d.box(12, y, 15, 13, y, 15, "red_wool_stairs[facing=north,half=bottom]"), d.set(14, y, 15, "orange_wool_stairs[facing=north,half=bottom]")
    d.set(10, y, 15, "wood"), d.set(10, y + 1, 15, "potted_oak_sapling"), d.set(17, y, 15, "lectern[facing=south]"), d.box(18, y, 15, 18, y + 1, 15, "bookshelf"), d.set(9, y, 15, "bookshelf"), d.set(9, y + 1, 15, STANDING)
    d.set(11, y, 15, "barrel[facing=up]"), d.set(11, y + 1, 15, "potted_red_tulip"), d.set(15, y, 15, slab("wood", True)), d.set(15, y + 1, 15, candles(4))
    d.loot(9, y, 16, "treasure", "east")


# ---------------------------------------------------------------- the ground floor

def stage():
    """A lorry, eleven long. It drives west and has not moved for years; its bed is the stage."""
    z1, z2 = 3, 5
    d.box(8, 1, z1, 18, 1, z2, "light_gray_concrete"), d.box(11, 1, z1, 18, 1, z2, "wood")
    for x in (9, 12, 16, 17):
        d.set(x, 1, z2, "black_concrete")
    d.box(8, 2, z1, 10, 3, z2, "orange_concrete"), d.box(8, 3, z1 + 1, 8, 3, z2 - 1, "glass"), d.set(9, 3, z2, "glass_pane")
    d.clear(9, 2, 4, 10, 3, 4), d.set(9, 2, 4, stairs("wood", "east")), d.box(8, 4, z1, 10, 4, z2, "orange_concrete_slab[type=bottom]")
    d.box(8, 2, z1, 8, 2, z2, "orange_concrete"), d.set(8, 1, 5, "copper_bulb[lit=true]")
    # the painted backdrop: hills, a sun, a road that leads somewhere
    scene = ["bbbbbyyb", "wwbbbyyb", "bbbbbbbb", "blggbbgg", "llgsggll", "llsslggl"]
    colours = {"b": "light_blue_wool", "y": "yellow_wool", "w": "white_wool", "g": "green_wool", "l": "lime_wool", "s": "brown_wool"}
    for row, line in enumerate(scene):
        for i, c in enumerate(line):
            d.set(11 + i, 7 - row, Z1, colours[c])
    # curtains
    d.box(11, 8, 5, 18, 8, 5, log(axis="x")), d.box(11, 7, 5, 18, 7, 5, "red_wool_slab[type=top]")
    d.box(18, 2, 3, 18, 7, 3, "red_wool"), d.box(18, 2, 5, 18, 7, 5, "red_wool"), d.box(11, 2, 5, 11, 7, 5, "red_wool"), d.box(11, 5, 3, 11, 7, 3, "red_wool")
    d.set(14, 2, 3, "jukebox"), d.set(16, 2, 3, "note_block"), d.set(17, 2, 3, stairs("wood", "east")), d.set(12, 2, 3, "barrel[facing=up]"), d.set(12, 3, 3, "potted_dandelion")
    for x in (12, 13, 16, 17):
        d.set(x, 2, 5, candles(2 + x % 2))
    d.set(17, 2, 5, None)
    d.box(14, 1, 6, 15, 1, 6, slab("wood")), hang(14, 8, 5, 0)
    d.set(14, 7, 5, "red_wool_slab[type=top]"), d.set(14, 6, 5, LANTERN)


def pit():
    """Where the mechanics stood: one step down now, seats all round, a fire under a hood."""
    x1, z1 = 14, 8
    d.dig(x1, 0, z1, x1 + 4, 0, z1 + 4)
    d.box(x1, -1, z1, x1 + 4, -1, z1 + 4, "cobbles")
    seat = lambda c, side: f"{c}_wool_stairs[facing={side},half=bottom]"
    cushions = ["red", "orange", "yellow", "pink", "purple", "red", "cyan", "orange"]
    for i in range(5):
        if i != 2:
            d.set(x1 + i, 0, z1, seat(cushions[i], "north")), d.set(x1 + i, 0, z1 + 4, seat(cushions[i + 3], "south"))
        else:
            d.set(x1 + i, 0, z1, stairs("wood", "north")), d.set(x1 + i, 0, z1 + 4, stairs("wood", "south"))
        if 0 < i < 4:
            d.set(x1, 0, z1 + i, seat(cushions[i + 2], "west")), d.set(x1 + 4, 0, z1 + i, seat(cushions[i + 1], "east"))
    x, z = x1 + 2, z1 + 2
    d.set(x, -1, z, "hay_block"), d.set(x, 0, z, "campfire[facing=south,lit=true]")
    d.set(x, 4, z, "waxed_cut_copper")
    for side, (a, c) in {"north": (0, 1), "south": (0, -1), "west": (1, 0), "east": (-1, 0)}.items():
        d.set(x + a, 4, z + c, f"waxed_cut_copper_stairs[facing={side},half=bottom]")
    d.box(x, 5, z, x, 14, z, "trim_wall")
    smoking(x, 15, z)


def table():
    """Doors laid on trestles, end to end."""
    kinds = ["wood", "wood", "spruce", "spruce", "wood", "birch", "birch"]
    for i, kind in enumerate(kinds):
        for x in (10, 11):
            d.set(x, 1, 7 + i, slab(kind, True))
        if i != 3:
            d.set(9, 1, 7 + i, slab("wood") if i < 3 else stairs("dark_oak", "west") if i == 5 else slab("spruce"))
            d.set(12, 1, 7 + i, slab("spruce") if i < 3 else stairs("wood", "east") if i == 4 else "white_wool_slab[type=bottom]" if i == 5 else slab("wood"))
    for x, z, thing in ((10, 7, candles(3)), (11, 8, "cake[bites=1]"), (10, 9, "potted_poppy"), (11, 10, candles(4, "yellow")), (10, 11, "decorated_pot[facing=east]"), (11, 12, "flower_pot"), (10, 13, candles(2)), (11, 13, "cake[bites=4]")):
        d.set(x, 2, z, thing)


def kitchen():
    """West aisle, front: the stoves under the chimney, the hatch to the yard, a counter to the hall."""
    d.box(3, 0, 10, 7, 0, 16, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "light_blue_terracotta")
    for z, block in ((10, "barrel[facing=up]"), (11, "smoker[facing=east,lit=true]"), (12, "furnace[facing=east,lit=true]"), (13, slab("smooth_stone", True)), (14, "water_cauldron[level=3]"), (15, slab("smooth_stone", True)), (16, "barrel[facing=east]")):
        d.set(3, 1, z, block)
    d.box(2, 2, 11, 2, 4, 12, "wall"), d.set(3, 3, 11, slab("trim", True)), d.set(3, 3, 12, slab("trim", True)), d.set(3, 2, 10, "potted_red_mushroom"), d.set(3, 2, 13, "cake[bites=0]"), d.set(3, 2, 15, "potted_fern"), d.set(3, 2, 16, "melon")
    d.set(4, 1, 16, "hay_block[axis=x]"), d.set(4, 1, 16, None)
    for z in (11, 12, 13):
        d.set(7, 1, z, slab("wood", True))
    d.set(7, 1, 11, "barrel[facing=west]"), d.set(7, 2, 11, STANDING), d.set(7, 2, 13, "decorated_pot[facing=east]"), d.set(7, 2, 12, "potted_brown_mushroom")
    d.loot(7, 1, 16, "kitchen", "west")
    d.box(4, 4, 13, 6, 4, 13, "iron_chain[axis=x]")
    d.set(5, 4, 11, LANTERN), d.set(5, 4, 15, LANTERN), d.set(4, 3, 13, "hanging_roots"), d.set(6, 3, 13, "hanging_roots")
    d.set(4, 4, 9, None)


def herbs():
    """West aisle, back: whoever is ill comes here."""
    d.box(3, 0, 4, 7, 0, 8, "white_terracotta")
    d.box(3, 1, 9, 6, 3, 9, lambda x, y, z: "white_wool" if y < 3 else "white_wool_slab[type=bottom]")
    d.set(3, 1, 6, "wood"), d.set(3, 2, 6, "brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=false]"), d.set(3, 1, 5, "water_cauldron[level=2]"), d.set(3, 1, 7, slab("wood", True)), d.set(3, 2, 7, "potted_allium")
    d.set(3, 1, 8, "bookshelf"), d.set(3, 2, 8, "potted_lily_of_the_valley"), d.loot(4, 1, 8, "medical", "north"), d.set(5, 1, 8, slab("wood", True)), d.set(5, 2, 8, candles(2, "green")), d.set(6, 1, 8, "potted_fern")
    d.box(4, 1, 6, 5, 1, 6, "lime_carpet"), d.set(5, 4, 6, LANTERN)
    d.set(3, 1, 4, "potted_azalea_bush")


def maps():
    """East aisle, back: a table with the whole valley on it, made of scraps."""
    d.set(24, 1, 5, "cartography_table"), d.set(24, 1, 6, "bookshelf"), d.set(24, 1, 7, "bookshelf"), d.set(24, 2, 6, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]"), d.set(24, 2, 5, STANDING)
    d.box(21, 1, 6, 22, 1, 7, slab("wood", True)), d.set(21, 1, 8, slab("wood", True)), d.set(22, 1, 8, slab("wood", True))
    d.set(21, 2, 6, "moss_carpet"), d.set(22, 2, 6, "stone_button[face=floor,facing=north]"), d.set(21, 2, 7, "light_blue_carpet"), d.set(22, 2, 7, "white_candle[candles=4,lit=false]"), d.set(21, 2, 8, "green_carpet"), d.set(22, 2, 8, "small_amethyst_bud[facing=up]")
    d.set(22, 4, 7, LANTERN), d.set(20, 1, 7, None), d.set(24, 1, 8, "barrel[facing=west]")
    d.box(22, 1, 9, 24, 3, 9, lambda x, y, z: "wood" if y < 3 else slab("wood")), d.set(23, 2, 9, "bookshelf")


def workshop():
    """East aisle, front: stone and iron, open to the yard."""
    d.box(20, 0, 10, 24, 0, 16, lambda x, y, z: "polished_andesite" if (x + z) % 2 else "smooth_stone")
    d.set(24, 1, 10, "smithing_table"), d.set(24, 1, 11, slab("wood", True)), d.set(24, 2, 11, "copper_bulb[lit=true]"), d.set(24, 1, 12, "stonecutter[facing=west]"), d.set(24, 1, 13, "wall"), d.set(24, 1, 14, "barrel[facing=up]"), d.set(24, 2, 14, "lightning_rod[facing=up]")
    d.set(24, 1, 15, "blast_furnace[facing=west,lit=true]"), d.set(24, 1, 16, "trim"), d.set(24, 2, 16, slab("trim")), d.set(23, 1, 10, "crafting_table"), d.set(24, 2, 10, "decorated_pot[facing=west]")
    d.set(20, 1, 12, "anvil[facing=north]"), d.set(20, 1, 11, "grindstone[face=floor,facing=north]"), d.loot(22, 1, 10, "tools", "south"), d.set(20, 1, 15, "trim_wall"), d.set(20, 1, 16, "accent")
    d.set(22, 4, 12, LANTERN), d.set(22, 4, 15, LANTERN)


# ---------------------------------------------------------------- the yard

def fire(x=5, z=23):
    d.clear(x - 4, 1, z - 3, x + 4, 1, z + 3)
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "foundation")
    d.set(x, 1, z, "campfire[facing=south,lit=true]")
    for a, c in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.set(x + a, 1, z + c, slab("cobbles"))
    d.box(x - 1, 1, z, x - 1, 4, z, "wood_fence"), d.box(x + 1, 1, z, x + 1, 4, z, "wood_fence"), d.set(x, 4, z, log(axis="x")), d.set(x, 3, z, "iron_chain[axis=y]"), d.set(x, 2, z, "cauldron")
    d.box(x - 1, 1, z - 3, x + 1, 1, z - 3, slab("wood", True)), d.box(x - 1, 1, z - 3, x + 1, 1, z - 3, log("wood_log", "x"))
    d.box(x - 4, 1, z - 1, x - 4, 1, z, log("wood_log", "z")), d.set(x - 3, 1, z + 2, stairs("wood", "west")), d.set(x, 1, z + 3, stairs("birch", "south")), d.set(x + 2, 1, z + 3, "light_blue_wool"), d.set(x + 3, 1, z - 2, stairs("spruce", "east"))
    # a line of washing along the pavement side
    d.box(1, 1, 26, 1, 3, 26, "wood_fence"), d.box(8, 1, 26, 8, 3, 26, "wood_fence"), d.box(1, 4, 26, 8, 4, 26, "wood_fence")
    for a, colour in ((2, "white"), (3, "light_blue"), (5, "yellow"), (6, "white"), (7, "pink")):
        d.set(a, 4, 27, f"{colour}_wall_banner[facing=south]")


def bell(x=10, z=24):
    d.clear(x - 1, 1, z - 1, x + 1, 1, z + 1)
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "paving_2")
    for c in (-1, 1):
        d.set(x, 1, z + c, "foundation"), d.box(x, 2, z + c, x, 4, z + c, log())
    d.box(x, 5, z - 1, x, 5, z + 1, log(axis="z")), d.set(x, 4, z, "bell[attachment=ceiling,facing=east]")
    for c in (-1, 0, 1):
        d.set(x - 1, 5, z + c, stairs("roof", "east")), d.set(x + 1, 5, z + c, stairs("roof", "west")), d.set(x, 6, z + c, slab("roof"))


def patch():
    """Four rows, watered from the tanker, and someone to frighten the birds."""
    x1, z1, x2, z2 = 18, 21, 21, 26
    d.clear(x1 - 1, 1, z1 - 1, x2 + 1, 1, z2 + 1)
    crops = ["carrots[age=7]", "wheat[age=7]", None, "beetroots[age=3]", "potatoes[age=7]", "wheat[age=4]"]
    for i, z in enumerate(range(z1, z2 + 1)):
        for x in range(x1, x2 + 1):
            d.set(x, 0, z, "farmland[moisture=7]" if i != 2 else "water[level=0]" if x == x2 else "coarse_dirt")
            if i != 2 and crops[i]:
                d.set(x, 1, z, crops[i])
    d.set(x2, 1, z1 + 2, trap("west"))
    d.box(x1 - 1, 0, z1 - 1, x1 - 1, 0, z2, "dirt_path")
    d.box(x1, 1, z2 + 1, x2, 1, z2 + 1, "wood_fence")
    x, z = 19, 23
    d.set(x, 1, z, "wood_fence"), d.set(x, 2, z, "blue_wool"), d.set(x, 3, z, "carved_pumpkin[facing=south]"), d.set(x - 1, 2, z, trap("east", "top")), d.set(x + 1, 2, z, trap("west", "top")), d.set(x, 4, z, "brown_wool_slab[type=bottom]")
    d.set(17, 1, 20, "composter[level=6]"), d.set(18, 1, 20, "barrel[facing=up]"), d.set(18, 2, 20, "pumpkin"), d.set(19, 1, 20, "hay_block[axis=x]")


def tanker(x1=23, z1=19):
    """It keeps the rain. Nose to the street, a pipe from the gutter in at the hatch, a tap at its side."""
    x2 = x1 + 3
    d.clear(x1 - 1, 1, z1, x2 + 1, 6, 27)
    paint = lambda x, y, z: "white_concrete" if z % 3 or y != 3 else "light_blue_concrete"
    d.box(x1 + 1, 1, z1, x2 - 1, 1, 25, "gray_concrete")
    for z in (z1 + 1, z1 + 2, 25):
        d.set(x1, 1, z, "black_concrete"), d.set(x2, 1, z, "black_concrete")
    for z in range(z1, 24):
        band = "light_blue_concrete" if z in (z1 + 1, 22) else "white_concrete"
        d.box(x1, 3, z, x2, 3, z, band), d.box(x1 + 1, 2, z, x2 - 1, 4, z, band)
        d.set(x1, 2, z, f"{band}_stairs[facing=east,half=top]"), d.set(x2, 2, z, f"{band}_stairs[facing=west,half=top]"), d.set(x1, 4, z, f"{band}_stairs[facing=east,half=bottom]"), d.set(x2, 4, z, f"{band}_stairs[facing=west,half=bottom]")
    # hatch, gutter and pipe, tap, ladder
    d.set(x1 + 1, 4, z1 + 2, "water[level=0]"), d.set(x1 + 1, 5, z1 + 2, None), d.set(x1 + 1, 5, z1 + 3, trap("south", open=True, kind="iron"))
    d.box(26, 6, 18, 26, 6, 18, None)
    d.box(x1 + 1, 7, 18, x1 + 1, 7, 18, None)
    d.set(x1 + 1, 6, 19, "waxed_lightning_rod[facing=south]"), d.set(x1 + 1, 6, 20, "waxed_lightning_rod[facing=south]"), d.set(x1 + 1, 6, 21, "waxed_copper_block"), d.set(x1 + 1, 5, 21, "waxed_lightning_rod[facing=down]")
    d.set(x1 - 1, 2, 23, "lever[face=wall,facing=west]"), d.set(x1 - 1, 2, 23, "tripwire_hook[facing=west]"), d.set(x1, 2, 23, "white_concrete"), d.set(x1 - 1, 1, 23, "water_cauldron[level=3]")
    d.box(x2 + 1, 1, 21, x2 + 1, 4, 21, "ladder[facing=east]"), d.set(x2, 2, 21, "white_concrete"), d.set(x2, 4, 21, "white_concrete")
    # the cab
    d.box(x1, 1, 25, x2, 1, 27, "red_concrete"), d.box(x1, 2, 25, x2, 2, 27, "red_concrete"), d.box(x1, 3, 25, x2, 3, 27, "glass_pane"), d.box(x1, 3, 25, x2, 3, 25, "red_concrete"), d.box(x1, 4, 25, x2, 4, 27, "red_concrete_slab[type=bottom]")
    d.box(x1 + 1, 2, 26, x2 - 1, 3, 26, None), d.clear(x1 + 1, 2, 26, x2 - 1, 3, 26), d.set(x1, 1, 26, "black_concrete"), d.set(x2, 1, 26, "black_concrete"), d.box(x1 + 1, 1, 27, x2 - 1, 1, 27, "iron_bars")
    d.clear(x1, 2, 26, x1, 3, 26), d.set(x1 - 1, 1, 26, slab("wood")), d.set(x1 + 2, 2, 26, "white_wool"), d.set(x1 + 1, 2, 26, "red_carpet")
    d.set(x1, 2, 27, "copper_bulb[lit=true]"), d.set(x2, 2, 27, "copper_bulb[lit=true]")
    d.box(x1 + 1, 2, 24, x2 - 1, 2, 24, "iron_bars")
    d.set(x1 + 1, 5, 26, None)


def wheel(x=13, y=17, z=16):
    """Four car doors on a bus's front axle."""
    d.box(x, 13, z, x, y, z, log()), d.set(x, 13, z - 1, stairs("wood", "south")), d.set(x, 13, z + 1, None)
    d.set(x, y, z + 1, "waxed_copper_block")
    blades = [("red", 0, 1), ("white", 1, 0), ("light_blue", 0, -1), ("yellow", -1, 0)]
    for colour, a, b in blades:
        d.set(x + a, y + b, z + 1, "wood_fence" if b else log(axis="x"))
        for n in (2, 3):
            d.set(x + a * n, y + b * n, z + 1, f"{colour}_concrete"), d.set(x + a * n + b, y + b * n - a, z + 1, f"{colour}_concrete")
    # its tail
    d.box(x, y, z - 3, x, y, z - 1, log(axis="z")), d.set(x, y + 1, z - 3, "orange_wool"), d.set(x, y, z - 4, "orange_wool"), d.set(x, y + 1, z - 4, "orange_wool")


shell()
front()
back()
lofts()
stage()
pit()
table()
kitchen()
herbs()
maps()
workshop()
fire()
bell()
patch()
tanker()
wheel()
for x, z, n in ((11, 10, 1), (13, 6, 1), (16, 14, 1), (11, 14, 1), (13, 10, 1)):
    hang(x, 10, z, n)

d.life(5, 1, 6, "villager", "cleric")
d.life(22, 1, 13, "villager", "mason")
d.life(17, 1, 23, "villager", "farmer")
d.life(23, 1, 6, "villager", "cartographer")
d.life(22, 1, 11, "villager", "toolsmith")
d.life(14, 1, 22, "iron_golem")
d.life(13, 1, 13, "cat")

d.save()
