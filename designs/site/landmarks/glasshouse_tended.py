"""One unit of the glasshouse that somebody still looks after. Water runs in from the west in a thin channel; everything else follows from it.

  Quarters  north-west: wheat and roots, ripe | north-east: flowers for cutting | south-west: where somebody lives: hammock, fire, radio
            south-east: the round bed with one plant in it, and a chair
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from glasshouse_kit import *

d = Design("glasshouse_tended", "Glasshouse, tended", size=47, world="site")
shell(d, 5, open_vents=0.3, ladders=((11, 14), (35, 32)), tidy=True)
nw, ne, sw, se = quarters(d)
BOARD = "spruce_trapdoor[facing={},half=bottom,open=true]"


def runnel(cells):
    """Water let into the floor, with a kerb of cut stone."""
    for x, z in cells:
        d.set(x, 0, z, "water")
        d.set(x, -1, z, "smooth_stone")
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if d.get(x + a, 0, z + b) not in ("water", SOIL):
                d.set(x + a, 0, z + b, "smooth_quartz")


# ---- The water: it comes in between boards, drops into the floor and is shared out
for x in range(0, 5):
    d.set(x, 1, 23, "water")
    d.set(x, 1, 22, BOARD.format("north"))
    d.set(x, 1, 24, BOARD.format("south"))
d.set(5, 1, 23, BOARD.format("east"))
d.set(5, 0, 23, "smooth_quartz")
runnel([(x, 23) for x in range(4, 42)])
d.mark(0, 1, 23, "pipe", "west")
for x in (8, 17, 29, 38):                                             # Four branches
    runnel([(x, z) for z in range(8, 38)] if x in (8, 38) else [(x, z) for z in range(8, 23)])
for x, z in ((8, 20), (8, 26), (17, 20), (29, 20), (38, 20), (38, 26)):  # Sluices of wood
    d.set(x, 1, z, "spruce_trapdoor[facing=north,half=bottom,open=true]")
for z in (22, 24):
    d.set(23, 1, z, None)
d.box(22, 1, 23, 24, 1, 23, slab("spruce"))                            # Boards across where people walk most
d.box(8, 1, 30, 8, 1, 31, slab("spruce"))

# ---- Food: soil on both sides of the branches, every plant ripe, not one gap
def plot(x1, z1, x2, z2, plants):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, 0, z, SOIL)
            d.set(x, 1, z, plants(x, z) if callable(plants) else plants)


WHEAT, CARROT, POTATO, BEET = "wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]"
plot(4, 8, 7, 18, lambda x, z: WHEAT)
plot(9, 8, 10, 18, lambda x, z: CARROT if z < 13 else POTATO)
plot(14, 8, 16, 18, lambda x, z: POTATO if z < 13 else BEET)
plot(18, 8, 19, 18, lambda x, z: BEET if z < 13 else CARROT)
for x1, x2 in ((3, 11), (13, 20)):                                    # Melons and gourds along the north
    for x in range(x1, x2):
        if d.get(x, 0, 5) is not None and x not in (11, 12):
            d.set(x, 0, 5, SOIL)
            d.set(x, 0, 4, "moss_block")
            d.set(x, 0, 6, "smooth_quartz")
            d.set(x, 1, 5, "melon_stem[age=7]" if x < 11 else "pumpkin_stem[age=7]")
            if x % 2:
                d.set(x, 1, 4, "melon" if x < 11 else "pumpkin")
trough(ne, 20, 3, 19, leaves=("flowering_azalea_leaves", "azalea_leaves"), gaps=0.02)

# ---- Flowers for cutting, in stripes
FLOWERS = ("red_tulip", "oxeye_daisy", "orange_tulip", "cornflower", "allium", "white_tulip", "poppy", "azure_bluet", "pink_tulip", "lily_of_the_valley")
for x in list(range(30, 34)) + list(range(36, 38)) + [39, 40, 41] + [28]:
    for z in range(8, 19):
        d.set(x, 0, z, "moss_block" if x % 2 else "podzol")
        d.set(x, 1, z, FLOWERS[(x * 3 + (z - 8) // 4) % len(FLOWERS)])
for z in range(3, 20, 2):                                             # Sunflowers and lilac by the outer wall
    for x, kind in ((44, "sunflower"),):
        d.set(x, 0, z, "moss_block")
        d.set(x, 1, z, kind + "[half=lower]")
        d.set(x, 2, z, kind + "[half=upper]")
bench(ne, 6, 9, 3, 4, lambda u, y, v: ("potted_red_tulip", "flower_pot", "potted_fern", "potted_azure_bluet")[(u + v) % 4])
ne.set(5, 1, 3, "barrel[facing=up]")
ne.set(13, 1, 4, "composter[level=7]")
ne.set(14, 1, 4, "composter[level=3]")
ne.box(15, 1, 3, 17, 1, 3, "hay_block[axis=x]")

# ---- Where somebody lives
d.box(2, 0, 33, 10, 0, 44, "spruce_planks")
d.box(3, 0, 38, 6, 0, 41, "packed_mud")
d.box(2, 1, 37, 2, 1, 41, None)
# The fire, a ring of stones, the kettle on its hook
d.set(5, 0, 39, "smooth_stone")
d.set(5, 1, 39, "campfire[lit=true,facing=north]")
d.set(5, 2, 39, "cauldron")
for y in range(3, 6):
    d.set(5, y, 39, chain())
d.box(3, 6, 39, 7, 6, 39, "stripped_spruce_log[axis=x]")
for x in (3, 7):
    d.box(x, 1, 39, x, 5, 39, "spruce_fence")
d.set(5, 1, 37, stairs("spruce", "north"))
d.set(6, 1, 41, slab("spruce"))
d.set(4, 1, 41, slab("spruce"))
# A hammock between two posts
for x in (12, 18):
    d.box(x, 1, 38, x, 3, 38, "stripped_spruce_log[axis=y]")
d.set(12, 4, 38, slab("spruce"))
d.set(18, 4, 38, slab("spruce"))
d.set(13, 2, 38, chain("x"))
d.set(17, 2, 38, chain("x"))
for x, top in ((14, None), (15, True), (16, None)):
    if top:
        d.set(x, 1, 38, slab("smooth_sandstone", top=True))
        d.set(x, 2, 38, "lime_carpet")
    else:
        d.set(x, 2, 38, slab("smooth_sandstone"))
d.box(14, 1, 40, 16, 1, 41, "green_carpet")
d.set(13, 1, 40, "barrel[facing=up]")
d.set(13, 2, 40, "lantern")
d.set(17, 1, 40, "lectern[facing=north]")
# The radio on a crate, an armful of books, the kitchen shelf, the washing
d.set(9, 1, 37, LIME)
d.set(9, 2, 37, "jukebox")
d.set(9, 3, 37, "lightning_rod")
d.box(2, 1, 43, 2, 2, 44, "bookshelf")
d.box(3, 1, 44, 6, 1, 44, slab("spruce", top=True))
for x, what in ((3, "flower_pot"), (4, "potted_red_mushroom"), (5, "cake"), (6, "lantern")):
    d.set(x, 2, 44, what)
d.set(7, 1, 44, "crafting_table")
d.set(8, 1, 44, "water_cauldron[level=3]")
d.loot(9, 1, 44, "kitchen", "north")
d.loot(2, 1, 35, "home", "east")
d.set(2, 1, 36, "barrel[facing=up]")
d.set(2, 2, 36, "lantern")
for n, c in enumerate(("white", None, "lime", "white", None)):         # A line with washing between two frames
    d.set(13 + n, 4, 33, chain("x"))
    if c:
        d.set(13 + n, 3, 33, c + "_wall_banner[facing=south]")
d.box(12, 1, 33, 12, 4, 33, "stripped_spruce_log[axis=y]")
d.box(18, 1, 33, 18, 4, 33, "stripped_spruce_log[axis=y]")
plot(13, 27, 19, 28, lambda x, z: "sweet_berry_bush[age=3]")
for x in range(13, 20):
    d.set(x, 0, 26 + 3, "water")
    d.set(x, 0, 30, "smooth_quartz")
d.set(12, 0, 29, "smooth_quartz")
# Tools, clean and in a row
for n, what in enumerate(("lever[face=wall,facing=south]", "tripwire_hook[facing=south]", "lever[face=wall,facing=south]", "tripwire_hook[facing=south]")):
    d.set(14 + n, 2, 44, "spruce_planks")
    d.set(14 + n, 1, 44, "spruce_planks")
    d.set(14 + n, 2, 43, what.replace("south", "north"))
d.set(13, 1, 44, "grindstone[face=floor,facing=north]")
d.set(18, 1, 44, "barrel[facing=up]")
d.set(18, 2, 44, "lantern")

# ---- The favourite
cx, cz = 33, 36
for x in range(cx - 7, cx + 8):
    for z in range(cz - 7, cz + 8):
        n = math.hypot(x - cx, z - cz)
        if n <= 7.3 and 27 <= x <= 45 and 27 <= z <= 45:
            d.set(x, 0, z, "smooth_quartz" if n <= 2.3 else "gravel" if n <= 3.6 else "smooth_quartz" if n <= 4.4 else "moss_block" if d.get(x, 0, z) != "water" else "water")
            if n > 5.4 and d.get(x, 0, z) == "moss_block" and abs(z - cz) > 1 and abs(x - cx) > 1 and d.get(x, 1, z) is None:
                d.set(x, 1, z, "lily_of_the_valley" if (x + z) % 2 else "white_tulip")
runnel([(36, 36), (37, 36)])                                          # Its own branch of the water
for x in range(cx - 1, cx + 2):
    for z in range(cz - 1, cz + 2):
        corner = x != cx and z != cz
        d.set(x, 1, z, "moss_block" if x == cx and z == cz else slab("smooth_quartz") if corner else stairs("smooth_quartz", {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[x - cx, z - cz]))
d.set(cx, 2, cz, "torchflower")
d.set(cx, 7, cz, None)
d.set(32, 1, 39, stairs("spruce", "south"))                           # The chair looks at it
d.set(31, 1, 39, "barrel[facing=up]")
d.set(31, 2, 39, "lantern")
d.set(33, 1, 39, "water_cauldron[level=1]")
d.set(33, 1, 33, "lantern")
d.set(30, 1, 36, "lantern")
for x, z in ((31, 34), (35, 34), (35, 38)):                           # A screen of glass against the draught
    d.box(x, 1, z, x, 2, z, "glass_pane")
d.set(32, 1, 34, "glass_pane")
d.set(34, 1, 34, "glass_pane")
d.loot(43, 1, 44, "treasure", "north")
d.set(42, 1, 44, "barrel[facing=up]")
d.set(44, 1, 44, "potted_torchflower")
# Lanterns along the ways
for x, z in ((20, 21), (26, 25), (3, 21), (43, 25), (21, 4), (25, 42)):
    if d.get(x, 1, z) is None:
        d.set(x, 1, z, "spruce_fence")
    if d.get(x, 2, z) is None:
        d.set(x, 2, z, "lantern")
for x, z in ((6, 10), (17, 15), (29, 15), (40, 10), (6, 31), (17, 36), (40, 31), (29, 31)):
    if d.get(x, 7, z) == LAMP:
        d.set(x, 6, z, "lantern[hanging=true]")
for z in (10, 36):
    d.set(23, 5, z, "lantern[hanging=true]")
sliding_doors(d)
d.save()
