"""The commons of a town where people live: a market square under a big old tree, sails and strings of lanterns.

West the tinker with everything the dead towns still give, the greengrocer with her beds, the oven. East the weaver under her
steep roof, and a bus that has become a library with two bunks. In the middle one long table made of six different ones,
with no two seats alike. By the pavement the well, the bell, and the corner that belongs to the children; so does the house in the tree.

Everything on a slant is made by `sail`: a triangle of cloth between three points, hanging through a little, in half blocks.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("commons_1", "Market square", world="town", entrance=14)
S = d.size
rnd = d.random
LANTERN = "lantern[hanging=true]"
STANDING = "lantern[hanging=false]"


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def candles(n, colour="white"):
    return f"{colour}_candle[candles={n},lit=true]"


def cloth(x, y, z, facing, colour):
    """A cloth hanging down from layer y, on something behind it. Two layers high."""
    d.set(x, y, z, f"{colour}_wall_banner[facing={facing}]")


def smoking(x, y, z):
    """The top of a chimney in use: embers inside four sheets, so that the smoke is seen from the road."""
    d.set(x, y, z, "campfire[facing=north,lit=true]")
    for side, (a, c) in {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}.items():
        d.set(x + a, y, z + c, trap(side, open=True, kind="iron"))


def free(x, y, z, block):
    if d.get(x, y, z) is None:
        d.set(x, y, z, block)


# ---------------------------------------------------------------- the ground: old paving in the middle, trodden earth, grass

def worn(x, z):
    """0 in the middle of the square, 1 where the grass begins."""
    square = (abs((x - 13.5) / 9.5) ** 3 + abs((z - 15) / 9.5) ** 3) ** (1 / 3)
    street = max(abs(x - 14) / 5.5, 0 if z > 15 else 9)
    north = max(abs(x - 13.5) / 2.6, 0 if z < 12 else 9)
    return min(square, street, north)


for x in range(S):
    for z in range(S):
        r, n = worn(x, z) + rnd.uniform(-0.12, 0.12), rnd.random()
        if r < 0.86:
            ring = int(math.hypot(x - 13.5, z - 9.5))                       # laid in rings round the tree, mended with whatever was there
            block = "cobbles" if n < 0.13 else "dirt_path" if n < 0.17 else "paving_2" if ring % 4 == 0 else "paving"
        elif r < 1.06:
            block = "dirt_path" if n < 0.6 else "coarse_dirt" if n < 0.75 else "cobbles"
        else:
            block = "dirt_path" if n < 0.08 else "grass"
            if block == "grass" and 0.1 < n < 0.36 and 0 < x < S:
                d.set(x, 1, z, "short_grass" if n < 0.27 else "fern" if n < 0.31 else "oxeye_daisy" if n < 0.335 else "dandelion")
        d.set(x, 0, z, block)


# ---------------------------------------------------------------- the tinker: salvage below, his room and balcony above

def tinker(x1=1, z1=1, x2=8, z2=7):
    d.clear(x1, 1, z1, x2 + 1, 12, z2 + 1)
    d.box(x1, 0, z1, x2, 0, z2, lambda x, y, z: "foundation" if (x + z) % 3 else "cobbles")
    # below: open to the square, the other sides from whatever came in on the cart
    sheets = ["accent", "wall", "light_gray_concrete", "wall", "accent", "wood"]
    d.box(x1, 1, z1, x2, 4, z1, lambda x, y, z: sheets[(x // 2 + 1) % 6] if y > 1 else "foundation")
    d.box(x1, 1, z1, x1, 4, z2 - 1, lambda x, y, z: sheets[(z // 2 + 2 * (y > 2)) % 6] if y > 1 else "foundation")
    d.box(x1, 3, 4, x1, 3, 5, "light_blue_stained_glass_pane"), d.box(4, 3, z1, 5, 3, z1, "glass_pane"), d.set(7, 3, z1, "lime_stained_glass_pane")
    d.box(x2, 1, z1, x2, 4, 3, lambda x, y, z: "wood" if y > 1 else "foundation"), d.set(x2, 3, 2, "glass_pane")
    for x in (x1, x2):
        d.box(x, 1, z2 - 1, x, 4, z2 - 1, log())
    d.box(x1, 5, z1, x2, 5, z2, "floor"), d.box(x1, 5, z2, x2, 5, z2, slab("wood", True))
    d.box(x1, 5, z2 - 1, x2, 5, z2 - 1, log(axis="x"))
    d.flight(7, 1, 2, "west", 5)
    d.box(4, 1, 2, 5, 1, 2, None)
    # the counter and what is on it
    d.box(2, 1, 6, 5, 1, 6, slab("wood", True)), d.set(3, 1, 6, "barrel[facing=south]"), d.set(5, 1, 6, "barrel[facing=south]")
    d.set(2, 2, 6, "copper_bulb[lit=true]"), d.set(3, 2, 6, "decorated_pot[facing=south]"), d.set(5, 2, 6, STANDING)
    d.set(4, 2, 6, trap("north", kind="copper"))
    d.set(2, 1, 5, "smithing_table"), d.set(2, 1, 4, "anvil[facing=west]"), d.set(2, 1, 3, "blast_furnace[facing=east,lit=true]"), d.set(2, 2, 3, "lightning_rod[facing=up]")
    d.loot(7, 1, 3, "tools", "south"), d.set(6, 1, 3, "grindstone[face=floor,facing=west]"), d.set(5, 1, 3, "barrel[facing=up]"), d.set(5, 2, 3, "hopper[facing=down]")
    d.set(4, 4, 4, LANTERN)
    # wheels, a car door and a radiator lean at the side of the stall
    d.box(9, 1, 2, 9, 1, 3, "black_concrete"), d.set(9, 2, 3, "black_concrete_slab[type=bottom]"), d.set(9, 1, 4, trap("east", open=True, kind="iron"))
    d.set(9, 2, 2, "potted_red_tulip")
    # above
    wall = lambda x, y, z: "wall" if (x + z) % 5 else "accent"
    d.walls(x1, 6, z1, x2, 7, z2 - 1, wall)
    d.box(x1, 8, 2, x1, 8, z2 - 1, "wood"), d.box(x2, 8, 2, x2, 8, z2 - 1, "wood"), d.box(x1, 9, 4, x1, 9, z2 - 1, "wood"), d.box(x2, 9, 4, x2, 9, z2 - 1, "wood")
    d.box(x1, 6, z2 - 1, x2, 9, z2 - 1, "wood")
    for x in (x1, x2):
        d.box(x, 6, z2 - 1, x, 9, z2 - 1, log())
    d.box(3, 7, 6, 5, 8, 6, "glass_pane"), d.set(4, 7, 6, "yellow_stained_glass_pane"), d.set(3, 8, 6, "light_blue_stained_glass_pane")
    d.door(7, 6, 6, "north")
    d.set(x1, 7, 4, "glass_pane"), d.set(x2, 7, 4, "orange_stained_glass_pane"), d.set(3, 7, z1, "glass_pane"), d.set(6, 7, z1, "glass_pane")
    d.box(4, 6, 3, 7, 6, 3, "wood_fence")
    d.bed(3, 6, 5, "west", "orange"), d.set(5, 6, 5, "crafting_table"), d.set(5, 7, 5, STANDING), d.loot(2, 6, 4, "home", "east")
    d.set(4, 6, 4, "orange_carpet"), d.set(5, 6, 4, "orange_carpet"), d.set(6, 6, 4, "red_carpet"), d.set(6, 6, 5, "red_carpet"), d.set(3, 6, 4, "red_carpet")
    d.box(x1, 6, z2, x2, 6, z2, "wood_fence"), d.set(3, 6, z2, "iron_bars"), d.set(4, 6, z2, "iron_bars")
    d.set(2, 7, z2, "potted_red_tulip"), d.set(5, 7, z2, "potted_blue_orchid"), d.set(x1, 7, z2, STANDING)
    # one slope, high towards the square, in three different sheets
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            half = 16 + max(0, z - z1 + 1)
            sheet = "roof" if x < 3 or 5 < x < 8 else "waxed_weathered_cut_copper" if x < 6 else "wood"
            d.set(x, half // 2, z, slab(sheet, half % 2 == 1))
    d.box(2, 10, 3, 2, 12, 3, "trim_wall"), d.set(2, 13, 3, trap("north", "bottom", kind="iron"))


# ---------------------------------------------------------------- the weaver: dyes and cloth below, a steep attic above

def weaver(x1=18, z1=1, x2=26, z2=6):
    d.clear(x1 - 1, 1, z1 - 1, x2 + 1, 12, z2 + 2)
    mid = (x1 + x2) // 2
    d.box(x1, 0, z1, x2, 0, z2, "floor")
    d.walls(x1, 1, z1, x2, 4, z2, lambda x, y, z: "wood" if y > 1 else "foundation")
    d.box(x1 + 2, 1, z1, x2 - 2, 4, z1, lambda x, y, z: "wall" if y > 1 else "foundation"), d.box(21, 3, z1, 23, 3, z1, "glass_pane")
    d.clear(x1 + 1, 1, z2, x2 - 1, 4, z2), d.clear(x1, 1, z2 - 1, x1, 3, z2 - 1), d.clear(x1, 1, 4, x1, 3, 4)
    for x in (x1, x2):
        d.box(x, 1, z2, x, 4, z2, log())
    d.set(x2, 3, 3, "magenta_stained_glass_pane"), d.set(x2, 3, 4, "glass_pane")
    d.box(x1, 5, z1, x2, 5, z2, "floor"), d.box(x1, 5, z2, x2, 5, z2, log(axis="x"))
    d.flight(x1 + 1, 1, 2, "east", 5)
    # shelves of cloth, the loom, the dye pots
    for i, c in enumerate(("red", "orange", "yellow", "lime", "cyan", "blue", "purple", "pink")):
        d.set(25, 1 + i // 4, 2 + i % 4, f"{c}_wool")
    d.set(24, 1, 3, "loom[facing=south]"), d.set(23, 1, 3, stairs("wood", "west")), d.set(24, 1, 2, "white_wool"), d.set(24, 2, 2, "light_gray_wool")
    d.box(22, 1, 6, 24, 1, 6, slab("wood", True)), d.set(22, 2, 6, "yellow_carpet"), d.set(23, 2, 6, "cyan_carpet"), d.set(24, 2, 6, STANDING)
    d.set(22, 4, 4, LANTERN), d.loot(20, 1, 3, "shop", "south"), d.set(21, 1, 3, "barrel[facing=south]"), d.set(21, 2, 3, "pink_wool")
    # the attic
    top = d.gable_roof(x1 - 1, z1 - 1, x2 + 1, z2 + 1, 5, ridge="z", gable=None)
    for i in range(1, 6):
        for z in (z1, z2):
            d.box(x1 - 1 + i, 4 + i, z, x2 + 1 - i, 4 + i, z, "wood" if z == z2 else "wall")
    d.box(x1, 5, z1, x1, 5, z2, "floor"), d.box(x2, 5, z1, x2, 5, z2, "floor")
    d.box(x1, 5, z2, x2, 5, z2, log(axis="x"))
    for i in range(6):                                                       # a painted edge along the gable
        d.set(x1 - 1 + i, 5 + i, z2 + 1, stairs("roof", "east")), d.set(x2 + 1 - i, 5 + i, z2 + 1, stairs("roof", "west"))
    d.set(mid, 10, z2 + 1, log(axis="z")), d.set(mid, 9, z2 + 1, "iron_chain[axis=y]"), d.set(mid, 8, z2 + 1, LANTERN)
    d.box(mid - 1, 6, z2, mid + 1, 7, z2, "glass_pane"), d.set(mid, 7, z2, "pink_stained_glass_pane"), d.set(mid - 1, 6, z2, "yellow_stained_glass_pane"), d.set(mid, 8, z2, "glass_pane")
    d.box(mid - 1, 7, z1, mid + 1, 7, z1, "glass_pane")
    d.box(mid - 1, 5, z2 + 1, mid + 1, 5, z2 + 1, slab("wood", True))
    for x, f in ((mid - 1, "potted_allium"), (mid, "potted_white_tulip"), (mid + 1, "potted_cornflower")):
        d.set(x, 6, z2 + 1, f)
    d.box(20, 6, 3, 22, 6, 3, "wood_fence"), d.set(20, 6, 4, "barrel[facing=up]"), d.set(20, 6, 5, "magenta_wool")
    d.bed(24, 6, 4, "south", "magenta"), d.set(23, 6, 5, "loom[facing=north]"), d.set(23, 6, 4, "purple_carpet"), d.set(22, 6, 4, "purple_carpet"), d.set(22, 6, 5, "purple_carpet"), d.set(21, 6, 5, "pink_carpet"), d.set(21, 6, 4, "pink_carpet")
    d.set(24, 6, 2, "pink_carpet"), d.set(24, 6, 3, "pink_carpet")
    d.set(mid, 9, 4, LANTERN)
    # an awning of remnants
    for x in range(x1, x2 + 1):
        d.set(x, 4, z2 + 1, f"{('white', 'magenta', 'white', 'yellow', 'white', 'cyan', 'white', 'magenta', 'white')[x - x1]}_wool_slab[type=top]")


# ---------------------------------------------------------------- the greengrocer: beds along the western edge, a stall with a striped roof

def greengrocer():
    crops = ["carrots[age=7]", "wheat[age=7]", "potatoes[age=7]", "beetroots[age=3]", "wheat[age=5]"]
    d.clear(0, 1, 9, 2, 1, 24)
    for z in range(10, 24):
        for x in (0, 1):
            wet = x == 1 and z in (13, 20)
            d.set(x, 0, z, "water[level=0]" if wet else "farmland[moisture=7]")
            d.set(x, 1, z, None if wet else crops[(z - 10) // 3])
            if wet:
                d.set(x, 1, z, trap("east", "bottom"))
        d.set(2, 0, z, "coarse_dirt" if z % 3 else "dirt_path")
    for x in (0, 1, 2):
        d.set(x, 1, 9, slab("cobbles")), d.set(x, 1, 24, slab("cobbles"))
    d.set(1, 1, 15, "wood_fence"), d.set(1, 2, 15, "hay_block"), d.set(1, 3, 15, "carved_pumpkin[facing=east]"), d.set(0, 2, 15, trap("south")), d.set(1, 2, 14, trap("south")), d.set(1, 2, 16, trap("north"))
    d.set(0, 2, 15, None)
    # the stall
    x1, z1, x2, z2 = 3, 10, 7, 14
    d.clear(x1, 1, z1, x2, 1, z2)
    d.box(x1, 0, z1, x2, 0, z2, "wood")
    for x, z in ((x1, z1), (x1, z2)):
        d.box(x, 1, z, x, 4, z, "wood_fence")
    for z in (z1, z2):
        d.box(x2 - 1, 1, z, x2 - 1, 4, z, "wood_fence")
    for z in range(z1 - 1, z2 + 2):
        for i, x in enumerate(range(x1 - 1, x2 + 2)):
            half = 10 - max(0, i - 1) // 2
            d.set(x, half // 2, z, f"{'white' if z % 2 else 'green'}_wool_slab[type={'top' if half % 2 else 'bottom'}]")
    # crates on two steps towards the square, sorted by colour
    d.box(6, 1, 11, 6, 1, 13, "composter[level=7]"), d.box(5, 1, 11, 5, 1, 13, None)
    d.set(6, 1, 11, "barrel[facing=up]"), d.set(6, 1, 13, "barrel[facing=up]"), d.set(6, 1, 12, "composter[level=8]")
    d.set(6, 2, 11, "melon"), d.set(6, 2, 13, "pumpkin")
    d.set(7, 1, 11, slab("wood")), d.set(7, 1, 13, slab("wood")), d.set(7, 1, 10, "hay_block[axis=x]"), d.set(7, 2, 10, STANDING), d.set(7, 1, 14, "pumpkin")
    d.set(4, 1, 10, "barrel[facing=south]"), d.set(5, 1, 10, "hay_block[axis=x]"), d.set(4, 2, 10, "potted_red_mushroom"), d.set(5, 2, 10, "potted_brown_mushroom")
    d.set(4, 1, 14, "water_cauldron[level=3]"), d.loot(5, 1, 14, "kitchen", "north")
    d.set(5, 3, 12, LANTERN), d.set(5, 4, 12, "iron_chain[axis=y]")


# ---------------------------------------------------------------- the oven that everyone bakes in

def oven():
    d.clear(3, 1, 16, 6, 5, 19)
    d.box(3, 0, 16, 5, 0, 19, "cobbles")
    d.box(3, 1, 16, 5, 1, 18, "foundation")
    d.box(3, 2, 16, 5, 2, 18, "wall"), d.set(5, 2, 17, "furnace[facing=east,lit=true]"), d.set(5, 1, 17, "campfire[facing=east,lit=true]")
    d.set(5, 1, 17, "smoker[facing=east,lit=true]")
    d.set(5, 2, 16, stairs("trim", "west")), d.set(5, 2, 18, stairs("trim", "west"))
    d.set(4, 3, 16, stairs("trim", "south")), d.set(4, 3, 18, stairs("trim", "north")), d.set(5, 3, 17, stairs("trim", "west"))
    d.box(4, 3, 17, 4, 4, 17, "wall"), d.set(3, 3, 17, stairs("trim", "east")), d.set(4, 5, 17, "trim_wall"), smoking(4, 6, 17)
    d.set(3, 3, 16, slab("trim")), d.set(3, 3, 18, slab("trim"))
    # wood to one side, dough and bread to the other
    d.box(3, 1, 19, 4, 1, 19, log("wood_log", "z")), d.set(3, 2, 19, log("wood_log", "z"))
    d.set(5, 1, 19, slab("wood", True)), d.set(5, 2, 19, "cake[bites=0]")


# ---------------------------------------------------------------- the bus: a library in front, two bunks behind

def bus(x1=22, z1=9, z2=18):
    x2 = x1 + 3
    d.clear(x1 - 1, 1, z1 - 1, x2 + 1, 8, z2 + 1)
    d.box(x1, 1, z1, x2, 1, z2, "light_gray_concrete"), d.box(x1 + 1, 1, z1 + 1, x2 - 1, 1, z2 - 1, "floor")
    for x in (x1, x2):
        for z in range(z1, z2 + 1):
            d.set(x, 2, z, "cyan_concrete"), d.set(x, 3, z, "wood" if z in (z1, z2 - 2, z1 + 4) else "glass_pane"), d.set(x, 4, z, "white_concrete")
        for z in (z1 + 2, z2 - 1):
            d.set(x, 1, z, "black_concrete")
    for x in (x1 + 1, x1 + 2):
        d.set(x, 2, z1, "cyan_concrete"), d.set(x, 3, z1, "light_blue_stained_glass_pane"), d.set(x, 4, z1, "white_concrete")
        d.set(x, 2, z2, "cyan_concrete"), d.set(x, 3, z2, "glass_pane"), d.set(x, 4, z2, "glass_pane")
    d.box(x1, 5, z1, x2, 5, z2, slab("wood")), d.box(x1 + 1, 5, z1 + 1, x2 - 1, 5, z2 - 1, "wood")
    d.set(x1, 3, z2, "white_concrete"), d.set(x2, 3, z2, "white_concrete")
    # nose
    d.box(x1, 1, z2 + 1, x2, 1, z2 + 1, "cyan_concrete"), d.box(x1 + 1, 1, z2 + 1, x2 - 1, 1, z2 + 1, "iron_bars")
    d.box(x1, 2, z2 + 1, x2, 2, z2 + 1, "cyan_concrete_slab[type=bottom]"), d.set(x1, 2, z2 + 1, STANDING), d.set(x2, 2, z2 + 1, STANDING)
    # doors: one in the middle of the side, with a step and a mat
    d.clear(x1, 2, z2 - 2, x1, 3, z2 - 2), d.box(x1 - 1, 1, z2 - 3, x1 - 1, 1, z2 - 1, slab("wood"))
    # inside
    d.bed(x1 + 1, 2, z1 + 2, "north", "blue"), d.bed(x1 + 2, 2, z1 + 2, "north", "green")
    d.set(x1 + 2, 2, z1 + 3, "barrel[facing=up]"), d.set(x1 + 2, 3, z1 + 3, candles(2)), d.set(x1 + 1, 2, z1 + 3, "light_blue_carpet")
    d.set(x1 + 2, 2, z1 + 4, "wood"), d.set(x1 + 2, 3, z1 + 4, "blue_wool"), d.set(x1 + 2, 4, z1 + 4, "blue_wool"), d.set(x1 + 1, 4, z1 + 4, "blue_wool")
    for z in (z1 + 5, z1 + 6):
        d.box(x1 + 2, 2, z, x1 + 2, 4, z, "bookshelf")
    d.set(x1 + 2, 3, z1 + 6, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]")
    d.set(x1 + 2, 2, z2 - 2, "lectern[facing=west]"), d.loot(x1 + 2, 2, z2 - 1, "books", "west"), d.set(x1 + 1, 2, z2 - 1, stairs("wood", "south"))
    d.set(x1 + 1, 4, z2 - 3, LANTERN), d.box(x1 + 1, 2, z1 + 5, x1 + 1, 2, z2 - 2, "red_carpet")
    # a garden on the roof, watered from the tap at the back, and a chair in it
    d.box(x1, 6, z1, x2, 6, z2, None)
    for z in range(z1 + 1, z2 - 2, 2):
        d.set(x2 - 1, 6, z, "composter[level=7]"), d.set(x2 - 1, 7, z, ("sweet_berry_bush[age=3]", "fern", "sweet_berry_bush[age=2]", "poppy")[(z // 2) % 4])
    d.box(x2, 6, z1, x2, 6, z2, "wood_fence"), d.box(x1, 6, z1, x2, 6, z1, "wood_fence"), d.box(x1, 6, z2, x2, 6, z2, "wood_fence"), d.box(x1, 6, z1, x1, 6, z2, "wood_fence")
    d.set(x1 + 1, 6, z2 - 1, stairs("wood", "north")), d.set(x1 + 2, 6, z2 - 1, STANDING)
    for y in range(1, 6):
        d.set(x1 + 1, y, z1 - 1, "ladder[facing=north]")
    d.set(x1 + 1, 6, z1, "wood_fence_gate[facing=north,open=false]"), d.set(x1 + 1, 5, z1, "wood")
    d.set(x2 + 1, 1, z1 + 1, "water_cauldron[level=3]"), d.set(x2 + 1, 1, z1 + 5, "wood"), d.set(x2 + 1, 2, z1 + 5, "potted_fern")


# ---------------------------------------------------------------- the tree, its bench, the children's house

TX, TZ = 13, 9            # the north-western block of the trunk


def tree():
    d.clear(TX - 2, 1, TZ - 2, TX + 3, 1, TZ + 3)
    d.box(TX - 1, 0, TZ - 1, TX + 2, 0, TZ + 2, "coarse_dirt")
    d.box(TX, 1, TZ, TX + 1, 12, TZ + 1, log("wood_log"))
    for x, z, top in ((TX - 1, TZ, 2), (TX + 2, TZ + 1, 3), (TX, TZ + 2, 1), (TX + 1, TZ - 1, 2)):
        d.box(x, 1, z, x, top, z, "wood_log[axis=y]")
    # branches
    for (x, y, z), axis in (((TX - 3, 9, TZ), "x"), ((TX + 4, 8, TZ + 1), "x"), ((TX + 1, 9, TZ + 5), "z"), ((TX, 10, TZ - 4), "z")):
        start = (TX if x < TX else TX + 1 if x > TX + 1 else x, y - 1, TZ if z < TZ else TZ + 1 if z > TZ + 1 else z)
        d.line(*start, x, y, z, log("wood_log", axis))
    d.box(TX + 2, 8, TZ + 1, TX + 6, 8, TZ + 1, log("wood_log", "x"))
    # the crown: a few round heaps of leaves, open in between
    heaps = [(13.5, 13, 9.5, 4.3, 3.0), (9.5, 10.8, 9, 3.0, 1.9), (18, 10.6, 10.5, 3.2, 1.9), (13.8, 11.2, 14.2, 3.1, 1.8), (13, 12.2, 5.2, 3.0, 2.0), (17.5, 12.6, 6.8, 2.4, 1.7)]
    for x in range(S):
        for z in range(S):
            for y in range(9, 18):
                for cx, cy, cz, wide, tall in heaps:
                    r = ((x - cx) / wide) ** 2 + ((z - cz) / wide) ** 2 + ((y - cy) / tall) ** 2
                    if r < 0.92 + rnd.random() * 0.22 and d.get(x, y, z) is None:
                        d.set(x, y, z, "wood_leaves[persistent=true]")
    # the bench goes all the way round, with a gap on each side
    a, b, c, e = TX - 2, TZ - 2, TX + 3, TZ + 3
    d.box(a + 1, 1, b, c - 1, 1, b, stairs("wood", "south")), d.box(a + 1, 1, e, c - 1, 1, e, stairs("wood", "north"))
    d.box(a, 1, b + 1, a, 1, e - 1, stairs("wood", "east")), d.box(c, 1, b + 1, c, 1, e - 1, stairs("wood", "west"))
    d.set(a + 2, 1, b, None), d.set(a, 1, b, "potted_fern"), d.set(c, 1, e, "potted_azalea_bush"), d.set(a, 1, e, STANDING), d.set(c, 1, b, STANDING)
    for x, z, f in ((TX - 1, TZ - 1, "poppy"), (TX + 2, TZ - 1, "fern"), (TX - 1, TZ + 2, "cornflower"), (TX + 2, TZ + 2, "azure_bluet"), (TX - 1, TZ + 1, "oxeye_daisy"), (TX + 2, TZ, "dandelion"), (TX + 1, TZ + 2, "allium")):
        if d.get(x, 1, z) is None:
            d.set(x, 0, z, "grass"), d.set(x, 1, z, f)


def tree_house():
    """On the north side: up the trunk, through a hatch."""
    x1, z1, x2, z2 = 11, 4, 16, 8
    for y in range(1, 13):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if y > 5 and "leaves" in (d.get(x, y, z) or "") and y < 9:
                    d.clear(x, y, z, x, y, z)
    d.box(x1, 6, z1, x2, 6, z2, "wood")
    for x in (x1, x2):
        d.box(x, 1, z1, x, 5, z1, log()), d.set(x, 5, z1 + 1, stairs("wood", "north", True))
    d.box(x1, 5, z1, x2, 5, z1, log(axis="x"))
    for y in range(1, 7):
        d.set(TX, y, TZ - 1, "ladder[facing=north]")
    d.clear(TX, 1, TZ - 2, TX, 1, TZ - 2)
    # railing, a hut on one half of it, a bucket on a chain, a flag
    d.box(x1, 7, z1, x2, 7, z1, "wood_fence"), d.box(x1, 7, z1, x1, 7, z2, "wood_fence"), d.box(x2, 7, z1, x2, 7, z2, "wood_fence"), d.set(x1, 7, z2, "wood_fence"), d.set(x1 + 1, 7, z2, "wood_fence"), d.box(TX + 2, 7, z2, x2, 7, z2, "wood_fence")
    for x in (14, 15, 16):
        for z in (4, 5, 6, 7):
            if x == 16 or z in (4, 7):
                d.set(x, 7, z, "wood" if (x + z) % 3 else "red_concrete"), d.set(x, 8, z, "accent" if (x + z) % 2 else "wood")
    d.set(16, 8, 5, "yellow_stained_glass_pane"), d.set(15, 8, 4, "glass_pane"), d.clear(14, 7, 6, 14, 8, 6), d.clear(14, 7, 5, 14, 8, 5)
    for x, y, s in ((13, 9, False), (14, 9, True), (15, 9, True), (16, 9, False), (17, 8, True)):
        for z in range(3, 9):
            d.set(x, y, z, slab("roof", s))
    d.set(15, 7, 5, "red_carpet"), d.set(15, 7, 6, "yellow_wool"), d.set(14, 8, 7, "wood")
    d.set(12, 7, 7, None), d.set(11, 8, 4, STANDING)
    d.box(10, 6, 5, 10, 6, 5, log(axis="x")), d.box(10, 3, 5, 10, 5, 5, "iron_chain[axis=y]"), d.set(10, 2, 5, trap("north", "bottom", kind="wood"))


# ---------------------------------------------------------------- the long table

def table(z=18):
    tops = ["wood", "wood", "spruce", "spruce", "wood", "wood", "birch", "birch", "wood", "wood", "dark_oak", "dark_oak"]
    x1 = 8
    d.clear(x1 - 1, 1, z - 1, x1 + 12, 2, z + 2)
    for i, kind in enumerate(tops):
        for v in (0, 1):
            d.set(x1 + i, 1, z + v, slab(kind, True))
    things = {(0, 0): "potted_dandelion", (1, 1): "decorated_pot[facing=south]", (2, 0): candles(3), (3, 1): "cake[bites=2]", (5, 0): "flower_pot", (6, 1): candles(2, "yellow"), (7, 0): "potted_poppy", (9, 1): "cake[bites=0]",
              (9, 0): candles(4), (11, 1): "potted_oxeye_daisy", (4, 1): "brewing_stand[has_bottle_0=true,has_bottle_1=true]"}
    del things[4, 1]
    for (i, v), thing in things.items():
        d.set(x1 + i, 2, z + v, thing)
    chair = lambda kind, side: stairs(kind, "south" if side > 0 else "north")
    seats = {(0, -1): chair("spruce", -1), (1, -1): slab("spruce"), (3, -1): slab("wood"), (4, -1): slab("wood"), (5, -1): slab("wood"), (7, -1): chair("birch", -1), (8, -1): "red_concrete_slab[type=bottom]",
             (10, -1): chair("dark_oak", -1), (11, -1): "yellow_wool_slab[type=bottom]",
             (0, 2): slab("wood"), (1, 2): slab("wood"), (3, 2): chair("dark_oak", 1), (4, 2): "light_blue_concrete_slab[type=bottom]", (6, 2): slab("birch"), (8, 2): chair("wood", 1), (9, 2): slab("spruce"), (10, 2): slab("spruce")}
    for (i, v), seat in seats.items():
        d.set(x1 + i, 1, z + v, seat)


# ---------------------------------------------------------------- by the street: the well, the bell, the children's corner, the gate of lanterns

def well(x=6, z=23):
    d.clear(x - 2, 1, z - 2, x + 2, 1, z + 2)
    d.box(x - 2, 0, z - 2, x + 2, 0, z + 2, "cobbles")
    d.box(x - 1, 1, z - 1, x + 1, 1, z + 1, "foundation"), d.set(x, 1, z, None)
    d.box(x, -3, z, x, 0, z, "water[level=0]"), d.box(x - 1, -3, z - 1, x + 1, -1, z + 1, lambda a, y, c: None if (a, c) == (x, z) else "cobbles"), d.set(x, -4, z, "cobbles")
    for a, c, s in ((0, -1, "south"), (0, 1, "north")):
        d.set(x + a, 1, z + c, "foundation")
    for a in (-1, 1):
        d.box(x + a, 2, z, x + a, 4, z, "wood_fence")
        d.set(x + a, 2, z - 1, slab("trim")), d.set(x + a, 2, z + 1, slab("trim"))
    d.set(x, 4, z, log(axis="x")), d.box(x, 3, z, x, 3, z, "iron_chain[axis=y]"), d.set(x, 2, z, "cauldron")
    d.set(x, 2, z, LANTERN)
    for a in range(-2, 3):
        d.set(x + a, 5, z - 1, stairs("roof", "south")), d.set(x + a, 5, z + 1, stairs("roof", "north")), d.set(x + a, 5, z, "wood"), d.set(x + a, 6, z, slab("roof"))
    # a bath with a pipe from the roof: the trough
    d.set(x + 2, 1, z + 1, "water_cauldron[level=3]"), d.set(x + 2, 1, z - 1, "water_cauldron[level=2]"), d.set(x - 2, 1, z, "barrel[facing=up]"), d.set(x - 2, 2, z, "potted_blue_orchid")


def bell(x=20, z=23):
    d.clear(x - 2, 1, z - 2, x + 2, 1, z + 2)
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "paving_2")
    for a in (-1, 1):
        d.set(x + a, 1, z, "foundation"), d.box(x + a, 2, z, x + a, 4, z, log())
        d.set(x + a, 1, z - 1, slab("trim")), d.set(x + a, 1, z + 1, slab("trim"))
    d.box(x - 1, 5, z, x + 1, 5, z, log(axis="x"))
    d.set(x, 4, z, "bell[attachment=ceiling,facing=north]")
    d.box(x, 3, z, x, 3, z, None)
    for c in range(-2, 3):
        d.set(x - 2, 5, z + c, stairs("roof", "east")), d.set(x + 2, 5, z + c, stairs("roof", "west")), d.set(x - 1, 6, z + c, stairs("roof", "east")), d.set(x + 1, 6, z + c, stairs("roof", "west")), d.set(x, 7, z + c, slab("roof"))
        d.set(x, 6, z + c, "wood")
    for c in (-2, 2):
        d.box(x - 1, 5, z + c, x + 1, 5, z + c, None)
    for c in (-1, 1):
        d.set(x - 1, 5, z + c, stairs("wood", "west", True)), d.set(x + 1, 5, z + c, stairs("wood", "east", True))
    d.set(x, 8, z, "lightning_rod[facing=up]")


def children():
    # sand with a castle in it, and somebody's wooden horse
    x1, z1 = 23, 21
    d.clear(x1, 1, z1, 27, 1, 27)
    d.box(x1, 0, z1, x1 + 3, 0, z1 + 4, "sand")
    d.walls(x1, 1, z1, x1 + 3, 1, z1 + 4, slab("wood")), d.clear(x1, 1, z1 + 2, x1, 1, z1 + 2)
    d.set(x1 + 2, 1, z1 + 1, "sandstone_wall"), d.set(x1 + 1, 1, z1 + 1, "sandstone_slab[type=bottom]"), d.set(x1 + 2, 1, z1 + 2, "sandstone_slab[type=bottom]"), d.set(x1 + 2, 2, z1 + 1, "yellow_carpet")
    d.set(x1 + 1, 1, z1 + 3, "red_candle[candles=1,lit=false]")
    # an animal to ride on
    d.box(24, 1, 26, 25, 1, 26, "wood_fence"), d.set(24, 2, 26, "brown_wool"), d.set(25, 2, 26, "brown_wool"), d.set(26, 2, 26, None), d.set(26, 3, 26, None)
    d.set(23, 2, 26, "brown_wool_stairs[facing=east,half=top]"), d.set(24, 3, 26, None), d.set(23, 3, 26, "brown_wool_slab[type=bottom]"), d.set(25, 3, 26, "red_carpet")
    # hopscotch in chalk
    d.box(10, 0, 22, 11, 0, 27, "paving")
    for i, (x, z) in enumerate(((10, 27), (10, 26), (11, 25), (10, 25), (10, 24), (11, 23), (10, 23), (10, 22))):
        d.set(x, 0, z, f"{('white', 'yellow', 'pink', 'light_blue')[i % 4]}_concrete")
    # the swing hangs from the lowest branch
    x, z = TX + 6, TZ + 1
    d.box(x - 1, 2, z, x - 1, 7, z, "iron_chain[axis=y]")
    d.set(x - 1, 1, z, slab("wood", True))


def gate():
    """Two masts at the pavement, a string of lanterns between them, pennants on the masts, pots at their feet."""
    for x, colour in ((9, "orange"), (18, "cyan")):
        d.box(x, 1, 26, x, 1, 26, "foundation"), d.box(x, 2, 26, x, 3, 26, log()), d.box(x, 4, 26, x, 8, 26, "wood_fence"), d.set(x, 9, 26, f"{colour}_banner[rotation={2 if x < 14 else 14}]")
        side = 1 if x < 14 else -1
        d.set(x - side, 1, 26, "barrel[facing=up]"), d.set(x - side, 2, 26, "potted_flowering_azalea_bush"), d.set(x - side, 1, 25, slab("cobbles"))
    string(9, 18, 26, 7, "x", (2, 5, 7), sag=1)


def string(a, b, c, y, axis, lights, sag=0):
    """A chain from a to b along an axis, at c on the other one, and lanterns at these distances from a."""
    for n in range(a + 1, b):
        t = (n - a) / (b - a)
        h = y - (sag if 0.25 < t < 0.75 else 0)
        x, z = (n, c) if axis == "x" else (c, n)
        free(x, h, z, f"iron_chain[axis={axis}]")
        if n - a in lights:
            free(x, h - 1, z, LANTERN)


def sail(p, q, r, colours, sag=1.0, stripe="x"):
    """Cloth between three points; the height is that of its upper side, in blocks."""
    det = (q[2] - r[2]) * (p[0] - r[0]) + (r[0] - q[0]) * (p[2] - r[2])
    for x in range(S):
        for z in range(S):
            a = ((q[2] - r[2]) * (x - r[0]) + (r[0] - q[0]) * (z - r[2])) / det
            b = ((r[2] - p[2]) * (x - r[0]) + (p[0] - r[0]) * (z - r[2])) / det
            c = 1 - a - b
            if min(a, b, c) < -0.04:
                continue
            h = a * p[1] + b * q[1] + c * r[1] - sag * 27 * max(0, a) * max(0, b) * max(0, c)
            half = round(h * 2)
            n = {"x": x, "z": z, "d": x + z, "e": x - z}[stripe]
            free(x, (half - 1) // 2, z, f"{colours[n // 2 % len(colours)]}_wool_slab[type={'top' if half % 2 == 0 else 'bottom'}]")


def mast(x, z, top):
    d.clear(x, 1, z, x, top, z)
    d.set(x, 1, z, "foundation"), d.box(x, 2, z, x, top - 2, z, log()), d.box(x, top - 1, z, x, top, z, "wood_fence")


d.box(17, 0, 7, 21, 0, 8, lambda x, y, z: "dirt_path" if rnd.random() < 0.7 else "cobbles"), d.clear(17, 1, 7, 22, 1, 8)
tinker()
weaver()
greengrocer()
oven()
bus()
tree()
tree_house()
table()
well()
bell()
children()
gate()
mast(7, 21, 7), mast(20, 20, 7)
sail((13, 9.5, 11), (7, 7, 21), (20, 7, 20), ("orange", "white"), 0.7)
sail((12, 7.5, 10), (8, 7, 8), (7.6, 6, 15), ("light_blue", "white"), 0.1, "z")
sail((15, 7.5, 12), (21, 6.5, 8), (21, 6.5, 17), ("yellow", "red"), 0.2, "z")

# more lanterns: over the table, between the balcony and the tree, and on chains from the branches
string(7, 20, 21, 6, "x", (2, 5, 8, 11), sag=1)
string(8, 13, 7, 8, "x", (2,))
for x, y, z, length in ((17, 8, 10, 2), (19, 8, 10, 1), (10, 9, 9, 1), (14, 8, 14, 1)):
    for n in range(1, length + 1):
        d.set(x, y - n, z, "iron_chain[axis=y]")
    d.set(x, y - length - 1, z, LANTERN)

# washing and dyed cloth on two lines behind the tree, the way out to the fields
for x in (9, 17):
    d.box(x, 1, 1, x, 3, 1, "wood_fence")
d.box(9, 4, 1, 17, 4, 1, "wood_fence")
for i, colour in enumerate(("white", "light_blue", None, "pink", None, "white", "lime")):
    if colour:
        cloth(10 + i, 4, 2, "south", colour)

# ---------------------------------------------------------------- who lives here

d.life(4, 1, 5, "villager", "toolsmith")
d.life(22, 1, 4, "villager", "shepherd")
d.life(5, 1, 12, "villager", "farmer")
d.life(23, 2, 15, "villager", "librarian")
d.life(15, 1, 22, "iron_golem")
d.life(7, 1, 17, "cat")

d.save()
