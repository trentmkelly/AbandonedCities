"""The hanging garden: a vaulted glasshouse of panes from everywhere, a lawn with a fruit tree and bees, and a tower with
the gardener's room, a water tank and a wind wheel in four colours. More of it hangs in troughs under the floor.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_garden", "The hanging garden", type="villager_hut", size=11, world="outpost")
BEAM, LOG = "wood_beam", "wood_log"
rnd = d.random
AZALEA, LEAVES = "flowering_azalea_leaves[persistent=true]", "wood_leaves[persistent=true]"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def strut(x, y, z, n):
    """A brace that leaves the bridge at layer y and climbs away from it, n blocks to the north and up."""
    d.box(x, y, z, x, -1, z, log(LOG))
    for i in range(n):
        d.set(x, y + i, z - i, stairs("wood", "north"))
        d.set(x, y + i, z - i - 1, stairs("wood", "south", top=True))


def berries(x, y, z, n):
    """Glow berries hanging from the block above layer y. They have stopped growing."""
    for i in range(n):
        fruit = str((i + x + z) % 2 == 0).lower()
        d.set(x, y - i, z, f"cave_vines[age=25,berries={fruit}]" if i == n - 1 else f"cave_vines_plant[berries={fruit}]")


def pane(x, y, z):
    return rnd.choice(["glass", "glass", "glass", "glass", "white_stained_glass", "light_blue_stained_glass", "lime_stained_glass", "yellow_stained_glass", "light_blue_stained_glass", "orange_stained_glass"])


# ---------------------------------------------------------------- what holds it up

for x in (1, 5, 9):
    d.box(x, -2, 0, x, -2, 10, log(BEAM, "z"))
    strut(x, -6, 10, 4)
d.box(1, -1, 1, 9, -1, 10, "wood")
d.box(0, 0, 0, 10, 0, 10, "wood"), d.clear(5, 0, 0, 10, 0, 0)

# ---------------------------------------------------------------- the glasshouse, its vault running north to south

CX = 7
ARC = [(3, 1), (3, 2), (3, 3), (3, 4), (2, 5), (1, 6), (0, 6)]                # Distance from the middle, and layer
for z in range(1, 9):
    rib = z in (1, 4, 8)
    for off, y in ARC:
        for x in {CX - off, CX + off}:
            d.set(x, y, z, log(LOG) if rib and off == 3 else "wood" if rib else pane)
    for x in (4, 10):
        d.set(x, 0, z, log(BEAM, "z"))
        if not rib:
            d.set(x, 1, z, ("wall", "accent", "red_concrete", "red_concrete", "wall", "accent")[(z + x) % 6])
    d.set(4, 5, z, stairs("wood", "east") if rib else None), d.set(10, 5, z, stairs("wood", "west") if rib else None)
    d.set(5, 6, z, stairs("wood", "east") if rib else None), d.set(9, 6, z, stairs("wood", "west") if rib else None)
    d.set(CX, 7, z, slab("wood"))
for z in (1, 8):
    d.box(5, 1, z, 9, 1, z, "accent" if z == 8 else "wall")
    for x in range(5, 10):
        for y in range(2, 6):
            if y < 5 or 6 <= x <= 8:
                d.set(x, y, z, pane if (x, y) != (CX, 4) else "magenta_stained_glass")
    d.set(5, 5, z, "wood"), d.set(9, 5, z, "wood")
d.set(7, 7, 8, "wood"), d.set(7, 8, 8, "wood_fence"), d.set(7, 7, 1, "wood")
d.box(6, 1, 8, 6, 3, 8, log(LOG)), d.box(8, 1, 8, 8, 3, 8, log(LOG)), d.set(7, 3, 8, "yellow_stained_glass")
d.door(7, 1, 8, "north", open=True)
for x in (4, 10):                                                           # one pane stands open on each side
    d.blocks.pop((x, 3, 6)), d.set(x, 4, 6, trap("wood", "north", "bottom"))

# beds on both sides of a path, with two ponds between them
CROPS = {5: "wheat[age=7]", 6: "carrots[age=7]", 8: "potatoes[age=6]", 9: "wheat[age=5]"}
for x, crop in CROPS.items():
    for z in range(2, 8):
        d.set(x, 0, z, "farmland[moisture=7]")
        d.set(x, 1, z, "beetroots[age=3]" if z < 4 and x > 7 else crop)
for x in (5, 6):                                                            # the way to the tower
    d.set(x, 0, 3, "wood"), d.clear(x, 1, 3, x, 1, 3)
for x, z in ((5, 5), (9, 5)):
    d.set(x, 0, z, "water"), d.set(x, 1, z, "lily_pad")
d.box(7, 0, 2, 7, 0, 8, "dirt_path"), d.set(7, 0, 8, "wood")
d.set(7, 1, 2, "composter[level=5]")
d.set(5, 0, 2, "moss_block"), d.set(5, 1, 2, "azalea"), d.set(9, 0, 2, "rooted_dirt"), d.set(9, 1, 2, "pumpkin")
d.set(5, 0, 4, "moss_block"), d.box(5, 1, 4, 5, 3, 4, "sugar_cane"), d.set(5, 0, 4, "grass_block")
for x, z in ((7, 3), (7, 6)):
    d.set(x, 5, z, "lantern[hanging=true]")
berries(6, 5, 5, 2), berries(8, 5, 4, 2)

# ---------------------------------------------------------------- the tower: a room, a tank, a wind wheel

d.walls(0, 1, 0, 4, 3, 4, "wall")
for x, z in ((0, 0), (4, 0), (0, 4), (4, 4)):
    d.box(x, 1, z, x, 4, z, log(LOG))
d.box(0, 1, 1, 0, 3, 3, "accent"), d.set(0, 2, 2, "glass_pane"), d.set(0, 1, 2, "yellow_concrete"), d.set(0, 1, 3, "yellow_concrete"), d.set(0, 2, 3, "yellow_concrete"), d.set(2, 2, 0, "light_blue_stained_glass_pane"), d.set(3, 2, 0, "light_blue_stained_glass_pane")
d.box(0, 4, 0, 4, 4, 4, "wood")
for a in range(5):
    d.set(a, 4, 0, log(BEAM, "x")), d.set(a, 4, 4, log(BEAM, "x")), d.set(0, 4, a, log(BEAM, "z")), d.set(4, 4, a, log(BEAM, "z"))
d.door(1, 1, 4, "north"), d.door(4, 1, 3, "west", open=True)
d.set(2, 2, 4, "orange_stained_glass_pane")
d.bed(2, 1, 1, "west", "green"), d.set(3, 1, 1, "barrel[facing=up]"), d.set(3, 2, 1, "candle[candles=3,lit=true]")
d.loot(1, 1, 2, "home", "east"), d.box(2, 1, 2, 3, 1, 3, "lime_carpet"), d.set(1, 1, 3, "lime_carpet")
d.set(2, 3, 2, "lantern[hanging=true]"), d.set(1, 3, 1, "hanging_roots[waterlogged=false]"), d.set(3, 3, 3, "hanging_roots[waterlogged=false]")
d.box(1, 5, 0, 3, 7, 2, "wood"), d.box(1, 6, 0, 3, 6, 2, "waxed_weathered_cut_copper")
for x, z in ((1, 0), (3, 0), (1, 2), (3, 2)):
    d.box(x, 5, z, x, 7, z, log(BEAM))
d.set(2, 7, 1, "water")
d.set(3, 5, 3, "wood"), d.box(3, 6, 3, 3, 8, 3, log(BEAM))
for x, z in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (2, 4), (4, 0), (4, 1), (4, 2), (4, 3), (4, 4)):
    d.set(x, 5, z, "wood_fence")
d.box(3, 1, 5, 3, 4, 5, "ladder[facing=south]"), d.set(3, 5, 4, "wood_fence_gate[facing=south,open=true]")
HX, HY = 3, 11
d.box(3, 9, 3, 3, HY, 3, log(BEAM)), d.set(HX, HY, 4, log(LOG, "z")), d.set(HX, HY, 2, log(LOG, "z")), d.set(HX, HY, 1, log(LOG, "z")), d.box(HX, HY, 0, HX, HY + 1, 0, "waxed_weathered_cut_copper")
for (dx, dy), (sx, sy), colour in (((0, 1), (1, 0), "red"), ((1, 0), (0, -1), "yellow"), ((0, -1), (-1, 0), "light_blue"), ((-1, 0), (0, 1), "white")):
    for i in range(1, 4):
        d.set(HX + dx * i, HY + dy * i, 4, "wood_fence")
        d.set(HX + dx * i + sx, HY + dy * i + sy, 4, colour + "_wool")

# ---------------------------------------------------------------- the lawn, the tree, the bees

d.box(1, 0, 5, 3, 0, 9, "moss_block"), d.box(2, 0, 5, 2, 0, 9, "dirt_path"), d.set(3, 0, 5, "wood"), d.set(1, 0, 5, "wood")
d.box(0, 1, 5, 0, 1, 10, "wood_fence"), d.box(10, 1, 9, 10, 1, 10, "wood_fence"), d.set(1, 1, 10, "wood_fence")
d.box(1, 1, 8, 1, 3, 8, log(LOG))
for x in range(0, 4):
    for z in range(6, 11):
        for y in range(3, 7):
            r = math.sqrt((x - 1) ** 2 + (z - 8) ** 2 + (y - 4.4) ** 2 * 1.3)
            if r < 1.9 and d.get(x, y, z) is None:
                d.set(x, y, z, AZALEA if rnd.random() < .4 else LEAVES)
d.set(1, 1, 7, "cornflower"), d.set(1, 1, 6, "poppy"), d.set(1, 1, 9, "orange_tulip"), d.set(3, 1, 7, "sunflower[half=lower]"), d.set(3, 2, 7, "sunflower[half=upper]")
d.set(3, 1, 9, "allium"), d.set(3, 1, 8, "oxeye_daisy")
d.set(3, 1, 6, "beehive[facing=west,honey_level=5]")
d.set(3, 1, 10, "lantern")
# rain barrels beside the door
d.set(9, 1, 9, "barrel[facing=up]"), d.set(9, 2, 9, "water_cauldron[level=3]"), d.set(8, 1, 9, "water_cauldron[level=3]"), d.box(10, 2, 9, 10, 4, 9, "waxed_weathered_copper_bars"), d.set(10, 5, 9, trap("waxed_weathered_copper", "south"))
d.set(5, 1, 9, "barrel[facing=up]"), d.set(5, 2, 9, "potted_flowering_azalea_bush"), d.set(4, 1, 9, "decorated_pot[facing=south]")
d.box(9, 0, 10, 10, 0, 10, "wood")

# ---------------------------------------------------------------- a shelf behind, and what hangs below

d.box(5, 0, 0, 9, 0, 0, trap("wood", "north", "top"))
for x, plant in ((5, "potted_fern"), (6, "potted_allium"), (8, "potted_red_tulip"), (9, "potted_azalea_bush")):
    d.set(x, 1, 0, plant)
for x1, x2, y, z in ((2, 4, -4, 2), (6, 8, -5, 4), (6, 8, -4, 1)):
    d.box(x1, y, z, x2, y, z, "rooted_dirt"), d.box(x1, y, z - 1, x2, y, z - 1, trap("wood", "north", open=True)), d.box(x1, y, z + 1, x2, y, z + 1, trap("wood", "south", open=True))
    for x in (x1, x2):
        d.box(x, y + 1, z, x, -2, z, "iron_chain[axis=y]")
    d.set((x1 + x2) // 2, y + 1, z, AZALEA)
    if y > -5:
        d.set(x1, y - 1, z, "hanging_roots[waterlogged=false]"), berries(x2, y - 1, z, 2)
berries(0, -1, 1, 4), berries(0, -1, 6, 2), berries(10, -1, 3, 4), berries(10, -1, 6, 2), berries(3, -1, 0, 2), berries(10, -1, 8, 1)
d.set(0, -1, 3, AZALEA), d.set(0, -1, 4, LEAVES), d.set(0, -2, 4, LEAVES), d.set(10, -1, 4, AZALEA), d.set(10, -1, 5, LEAVES)
d.box(0, 0, 0, 0, 0, 10, log(BEAM, "z")), d.box(0, 0, 0, 4, 0, 0, log(BEAM, "x"))
d.life(7, 1, 5, "villager", "farmer"), d.life(2, 1, 7, "bee")
d.save()
