"""The one who has been everywhere: a small house whose back wall is a map, an eight-sided lookout with windows all round on top
of it, and through the roof a telescope longer than the house is wide. What is too good for the shelves is in the crate under the floor.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_maps", "The mapmaker's lookout", type="villager_hut", size=9, world="outpost")
BEAM, LOG = "wood_beam", "wood_log"
C = 4                                                                        # The middle


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def strut(x, y, z, n):
    """A brace that leaves the bridge at layer y and climbs away from it, n blocks to the north and up."""
    d.box(x, y, z, x, -1, z, log(LOG))
    for i in range(n):
        d.set(x, y + i, z - i, stairs("wood", "north"))
        d.set(x, y + i, z - i - 1, stairs("wood", "south", top=True))


def eight(r, cut):
    """The cells of an eight-sided floor, r blocks from the middle to each side, with `cut` taken off the corners."""
    return {(x, z) for x in range(C - r, C + r + 1) for z in range(C - r, C + r + 1) if abs(x - C) + abs(z - C) <= 2 * r - cut}


def rim(cells):
    return {(x, z) for x, z in cells if any((x + a, z + b) not in cells for a in (-1, 0, 1) for b in (-1, 0, 1))}


def inward(x, z):
    """The side on which the middle lies."""
    dx, dz = x - C, z - C
    return ("west" if dx > 0 else "east") if abs(dx) > abs(dz) else "north" if dz > 0 else "south"


# ---------------------------------------------------------------- what holds it up

for x in (1, 7):
    d.box(x, -1, 0, x, -1, 8, log(BEAM, "z"))
    strut(x, -6, 8, 5)
d.box(0, -1, 5, 8, -1, 5, log(LOG, "x")), d.box(0, -1, 1, 8, -1, 1, log(LOG, "x"))

# ---------------------------------------------------------------- the house

d.box(1, 0, 1, 7, 0, 7, "floor"), d.box(0, 0, 8, 8, 0, 8, "wood")
d.box(1, 1, 7, 7, 4, 7, "wall"), d.box(1, 1, 1, 7, 4, 1, "wood")
d.box(1, 1, 1, 1, 4, 7, "accent"), d.box(7, 1, 1, 7, 4, 7, "wood")
d.box(7, 1, 3, 7, 1, 6, "wall"), d.box(7, 2, 3, 7, 2, 3, "wall")
for x, z in ((1, 1), (7, 1), (1, 7), (7, 7)):
    d.box(x, 1, z, x, 4, z, log(LOG))
d.door(4, 1, 7, "north"), d.set(4, 3, 7, "light_blue_stained_glass")
d.set(2, 2, 7, "glass_pane"), d.set(3, 1, 7, "accent"), d.set(3, 3, 7, "accent")
d.box(6, 2, 7, 6, 2, 7, "orange_stained_glass_pane"), d.set(6, 1, 7, "blue_concrete"), d.set(5, 1, 7, "blue_concrete"), d.set(5, 2, 7, "white_concrete")   # a road sign
d.box(1, 2, 4, 1, 3, 5, "glass_pane"), d.set(1, 3, 4, "yellow_stained_glass_pane"), d.set(7, 3, 4, "glass_pane"), d.set(7, 4, 3, "white_stained_glass_pane")
# the map, seen from both sides
MAP = ["blue light_blue blue blue blue", "light_blue green lime light_blue blue", "blue lime red yellow light_blue", "light_blue green yellow light_blue blue"]
for row, line in enumerate(MAP):
    for i, colour in enumerate(line.split()):
        d.set(2 + i, 4 - row, 1, colour + "_concrete")

# ---------------------------------------------------------------- the lookout

FLOOR = eight(4, 2)
EDGE = rim(FLOOR)
for x, z in FLOOR:
    d.set(x, 5, z, "floor")
for x, z in EDGE:
    d.set(x, 5, z, log(BEAM, "z" if abs(x - C) == 4 else "x"))
    if not (1 <= x <= 7 and 1 <= z <= 7):
        if abs(x - C) == 4 and abs(z - C) in (0, 2) or abs(z - C) == 4 and abs(x - C) in (0, 2):
            d.set(x, 4, z, stairs("wood", inward(x, z), top=True))
    if abs(x - C) + abs(z - C) == 5 and abs(x - C) < 4 and abs(z - C) < 4:
        continue
    slant = abs(x - C) == 3                                                  # The four slanted sides
    post = not slant and abs(x - C) + abs(z - C) == 6
    d.set(x, 6, z, log(LOG) if post else "wood" if slant else "wall" if (x + z) % 2 else "accent")
    for y in (7, 8):
        d.set(x, y, z, log(LOG) if post else ("yellow_stained_glass" if y == 8 else "glass") if slant else "glass_pane")
for x, z, colour in ((4, 8, "yellow"), (0, 3, "light_blue"), (8, 5, "orange"), (5, 0, "lime"), (3, 8, "light_blue"), (0, 5, "magenta")):
    d.set(x, 8, z, colour + "_stained_glass_pane")
for x, z in ((8, 3), (0, 4), (4, 0)):
    d.set(x, 6, z, "red_concrete" if x else "light_blue_concrete")
LAYERS = [(9, eight(4, 2)), (10, eight(3, 1)), (11, eight(2, 1)), (12, eight(1, 0))]
for (y, cells), (_, above) in zip(LAYERS, LAYERS[1:] + [(0, set())]):
    for x, z in cells:
        if (x, z) not in above or (x, z) in rim(cells):
            d.set(x, y, z, stairs("roof", inward(x, z)) if (x, z) in rim(cells) else "roof")
# a sheet of copper where it leaked
d.set(1, 10, 4, stairs("waxed_weathered_cut_copper", "east")), d.set(1, 10, 5, stairs("waxed_weathered_cut_copper", "east")), d.set(0, 9, 4, stairs("waxed_weathered_cut_copper", "east")), d.set(0, 9, 5, stairs("waxed_weathered_cut_copper", "east"))

# ---------------------------------------------------------------- the telescope

TUBE = {2: (11,), 3: (11, 12), 4: (12, 13), 5: (13,), 6: (13, 14), 7: (14, 15), 8: (15,)}   # Thin at the eye, wide at the lens
for x, layers in TUBE.items():
    for y in layers:
        d.set(x, y, C, "gold_block" if x == 5 else "waxed_copper_block" if x % 2 else "waxed_cut_copper")
for y in (14, 15, 16):
    for z in (3, 4, 5):
        d.set(8, y, z, "light_blue_stained_glass" if (y, z) == (15, 4) else "waxed_copper_block" if y == 15 or z == 4 else None)
d.set(7, 13, 4, stairs("waxed_cut_copper", "east", top=True)), d.set(7, 16, 4, stairs("waxed_cut_copper", "east")), d.set(5, 14, 4, stairs("waxed_cut_copper", "east")), d.set(5, 12, 4, stairs("waxed_cut_copper", "east", top=True))
d.box(6, 10, 4, 6, 12, 4, "wood_fence"), d.box(4, 9, 4, 4, 11, 4, "waxed_copper_block")
d.set(4, 9, 4, "waxed_copper_block"), d.set(4, 8, 4, "end_rod[facing=down]")

# ---------------------------------------------------------------- stairs

d.flight(6, 1, 6, "north", 5)
for z in (3, 4, 5, 6):
    d.set(5, 6, z, "wood_fence")
d.set(6, 6, 7, "wood_fence")
for z, thing in ((3, "decorated_pot[facing=west]"), (4, "lodestone"), (5, "chiseled_bookshelf[facing=west]"), (6, "barrel[facing=west]")):
    d.set(7, 6, z, thing)
d.set(7, 7, 4, "potted_cactus"), d.set(7, 7, 6, "lantern")
d.set(6, 1, 2, "chiseled_bookshelf[facing=west]"), d.set(6, 2, 2, "observer[facing=west]"), d.set(6, 1, 3, "chiseled_bookshelf[facing=west]"), d.set(6, 3, 2, "chiseled_bookshelf[facing=west]"), d.set(6, 2, 3, "bookshelf")

# ---------------------------------------------------------------- below: bed, table, shelves

d.bed(2, 1, 5, "south", "yellow"), d.set(2, 1, 4, "barrel[facing=up]"), d.set(2, 2, 4, "candle[candles=3,lit=true]")
d.set(4, 1, 2, "cartography_table"), d.set(3, 1, 2, slab("wood", True)), d.set(2, 1, 2, "jukebox"), d.set(5, 1, 2, "lectern[facing=south]")
d.box(3, 1, 3, 5, 1, 4, "light_blue_carpet"), d.box(3, 1, 5, 5, 1, 6, "blue_carpet"), d.set(2, 1, 3, "light_blue_carpet")
d.set(4, 4, 4, "lantern[hanging=true]")

# ---------------------------------------------------------------- above: a compass on the floor, a chair, a book of what was seen

for x, z, colour in ((4, 4, "white"), (4, 3, "red"), (4, 2, "red"), (4, 5, "light_blue"), (4, 6, "light_blue"), (3, 4, "light_blue"), (2, 4, "light_blue")):
    d.set(x, 5, z, colour + "_concrete")
d.set(3, 6, 2, stairs("wood", "north")), d.set(2, 6, 2, "bookshelf"), d.set(2, 7, 2, "bell[attachment=floor,facing=south]")
d.set(1, 6, 3, "lectern[facing=east]"), d.set(1, 6, 5, "barrel[facing=east]"), d.set(1, 7, 5, "potted_blue_orchid"), d.set(2, 6, 6, "note_block"), d.set(2, 7, 6, "amethyst_cluster[facing=up]")
d.set(4, 6, 7, slab("wood", True)), d.set(3, 6, 7, slab("wood", True)), d.set(3, 7, 7, "cake")

# ---------------------------------------------------------------- the signpost, and the front

d.box(1, 1, 8, 1, 4, 8, log(LOG)), d.set(1, 5, 8, "lantern")
for y, side, x, wood in ((4, "west", 0, "mangrove"), (3, "west", 0, "bamboo"), (2, "west", 0, "warped"), (4, "east", 2, "cherry"), (3, "east", 2, "wood")):
    d.set(x, y, 8, f"{wood}_wall_sign[facing={side}]")
d.set(0, 1, 8, "wood_fence"), d.set(8, 1, 8, "wood_fence"), d.set(7, 1, 8, "barrel[facing=south]"), d.set(7, 2, 8, "potted_dead_bush"), d.set(6, 1, 8, stairs("wood", "east"))

# ---------------------------------------------------------------- the crate under the floor

d.box(3, -4, 1, 5, -4, 4, "wood"), d.box(3, -3, 1, 5, -1, 4, "wood")
d.clear(4, -3, 2, 4, -1, 3)
d.set(3, -2, 2, "glass_pane"), d.set(5, -2, 3, "glass_pane"), d.set(4, -2, 1, "glass_pane")
d.set(4, 0, 3, trap("wood", "north", "top")), d.blocks.pop((4, 1, 3)), d.box(4, -3, 3, 4, -1, 3, "ladder[facing=north]")
d.loot(4, -3, 2, "treasure", "south")
for x, z in ((3, 1), (5, 1), (3, 4), (5, 4)):
    d.set(x, -1, z, log(LOG))
d.box(4, -6, 4, 4, -5, 4, "iron_chain[axis=y]"), d.set(4, -6, 4, "lantern[hanging=true]")
d.life(4, 1, 5, "villager", "cartographer"), d.life(3, 6, 5, "parrot")
d.save()
