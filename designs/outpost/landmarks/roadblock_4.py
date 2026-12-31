"""A painted living wagon with a broken axle, halfway through its repair. Red flags warn whoever comes along, and there is tea.

A couple travels in it: a leatherworker, who has the harness to mend anyway, and the other one, who carves the new axle. The cat owns
the porch. The cauldron is the only block here that gives anybody a job, so keep barrels, looms and the like out of it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("roadblock_4", "Broken axle", type="roadblock", size=17, world="outpost")


def trap(kind, facing, half="bottom", open=True):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def wheel(x, z, kind="bamboo"):
    """Three high, seen from the north or south; x is its hub."""
    for side, dx in (("east", -1), ("west", 1)):
        d.set(x + dx, 1, z, stairs("dark_oak", side, top=True))
        d.set(x + dx, 2, z, f"{kind}_planks")
        d.set(x + dx, 3, z, stairs("dark_oak", side))
    d.set(x, 1, z, f"{kind}_planks")
    d.set(x, 3, z, f"{kind}_planks")
    d.set(x, 2, z, "wood_log[axis=z]")


# ---------------------------------------------------------------- the wagon, x 4-10, z 4-8, its door and shafts to the east
def side(x, y, z):
    if y == 3:
        return "wood_beam[axis=x]" if z in (4, 8) else "wood_beam[axis=z]"
    return "mangrove_planks"


d.box(4, 2, 4, 11, 2, 8, "wood")
for z in (4, 8):
    d.box(4, 2, z, 11, 2, z, log("wood_beam", "x"))
d.walls(4, 3, 4, 10, 5, 8, side)
for x in (4, 10):
    for z in (4, 8):
        d.box(x, 3, z, x, 5, z, "wood_log")
for z in (4, 8):                                               # windows with shutters and flower boxes
    out, facing = (z - 1, "north") if z == 4 else (z + 1, "south")
    d.box(7, 4, z, 7, 4, z, "glass_pane")
    d.set(6, 4, out, trap("warped", facing))
    d.set(8, 4, out, trap("warped", facing))
    d.set(7, 3, out, slab("wood", top=True))
    d.set(7, 4, out, "potted_red_tulip" if z == 4 else "potted_oxeye_daisy")
d.set(4, 4, 6, "yellow_stained_glass_pane")
d.box(3, 3, 5, 3, 3, 7, trap("warped", "west"))
d.set(3, 2, 6, slab("wood", top=True))                         # rack at the back, with what does not fit inside
d.set(3, 2, 5, slab("wood", top=True))
d.set(3, 3, 5, "hay_block")
d.set(3, 3, 6, "brown_wool")
d.clear(3, 3, 7, 3, 3, 7)
# Bowed roof of tarred canvas
for x in range(3, 12):
    d.set(x, 6, 3, stairs("warped", "south"))
    d.set(x, 6, 9, stairs("warped", "north"))
    d.box(x, 6, 4, x, 6, 8, "white_wool" if x not in (3, 11) else "wood")
    d.set(x, 7, 5, "white_wool" if x not in (3, 11) else slab("wood"))
    d.set(x, 7, 6, "white_wool" if x not in (3, 11) else slab("wood"))
    d.set(x, 7, 7, "white_wool" if x not in (3, 11) else slab("wood"))
    d.set(x, 7, 4, stairs("smooth_quartz", "south") if x not in (3, 11) else None)
    d.set(x, 7, 8, stairs("smooth_quartz", "north") if x not in (3, 11) else None)
d.set(6, 7, 7, "light_gray_wool")
d.set(6, 6, 8, "light_gray_wool")
d.box(9, 6, 5, 9, 7, 5, "cobblestone")
d.set(9, 8, 5, "cobblestone_wall")
d.set(9, 9, 5, trap("iron", "north", open=False))

# Porch, steps and the shafts lying on the road
d.door(10, 3, 6, "west", "warped")
d.set(10, 5, 6, "wood_beam[axis=y]")
d.set(11, 3, 4, "wood_fence")
d.set(11, 3, 8, "wood_fence")
d.box(11, 4, 4, 11, 5, 4, "wood_fence")
d.box(11, 4, 8, 11, 5, 8, "wood_fence")
d.set(11, 5, 7, "lantern[hanging=true]")
d.flight(13, 1, 6, "west", 2)
d.set(11, 3, 5, stairs("wood", "north"))
d.box(12, 1, 4, 14, 1, 4, "wood_log[axis=x]")
d.box(12, 1, 8, 15, 1, 8, "wood_log[axis=x]")
d.set(14, 1, 5, "iron_chain[axis=z]")
d.set(14, 1, 7, "iron_chain[axis=z]")
d.life(11, 3, 7, "cat")

# Wheels: three on, one off
wheel(5, 3)
wheel(9, 3)
wheel(5, 9)
d.box(5, 1, 4, 5, 1, 8, "wood_log[axis=z]")
d.box(9, 1, 4, 9, 1, 5, "wood_log[axis=z]")                    # snapped
d.set(8, 1, 7, "wood_log[axis=x]")
d.set(10, 1, 8, "cobblestone")                                 # propped up on whatever was solid
d.set(9, 1, 8, "stone_bricks")
d.set(9, 1, 9, "cobblestone_slab")

# Inside: two beds, a stove, everything in its place
d.box(5, 2, 5, 9, 2, 7, "wood")
d.bed(6, 3, 5, "west", "light_blue")
d.bed(6, 3, 7, "west", "yellow")
d.loot(5, 3, 6, "home", "east")
d.set(5, 5, 5, "wood_slab[type=top]")
d.set(5, 5, 7, "wood_slab[type=top]")
d.set(9, 3, 5, "furnace[facing=south,lit=true]")
d.box(9, 4, 5, 9, 5, 5, "cobblestone_wall")
d.set(8, 3, 5, "bookshelf")
d.set(8, 4, 5, "candle[candles=2,lit=true]")
d.set(9, 3, 7, "crafting_table")
d.set(9, 4, 7, "potted_fern")
d.set(7, 3, 6, "orange_carpet")
d.set(8, 3, 6, "orange_carpet")
d.set(7, 5, 6, "lantern[hanging=true]")

# ---------------------------------------------------------------- south side: awning, table, tea
for x in range(3, 9):
    cloth = "yellow_wool" if x % 2 else "white_wool"
    d.set(x, 5, 10, cloth)
    d.set(x, 5, 11, cloth)
    d.set(x, 4, 12, cloth)
    d.set(x, 5, 9, cloth)
for x in (3, 8):
    d.box(x, 1, 12, x, 3, 12, "wood_fence")
d.box(5, 1, 11, 6, 1, 11, "wood_slab[type=top]")
d.set(5, 2, 11, "cake")
d.set(6, 2, 11, "flower_pot")
d.set(4, 1, 11, stairs("wood", "west"))
d.set(7, 1, 11, stairs("wood", "east"))
d.set(5, 1, 13, stairs("wood", "south"))                       # a chair for whoever comes by
d.set(5, 4, 11, "lantern[hanging=true]")
d.set(5, 5, 11, "yellow_wool")
d.box(4, 1, 12, 7, 1, 12, "green_carpet")
d.set(9, 1, 14, "campfire[lit=true,facing=west]")
d.set(9, 2, 14, "decorated_pot")
d.life(7, 1, 13, "villager")

# The wheel that came off, the new axle on trestles, the harness
wheel(12, 10)
d.box(11, 1, 12, 13, 1, 12, None)
for x in (11, 13):
    d.set(x, 1, 12, "wood_fence")
d.box(11, 2, 12, 13, 2, 12, log("wood_beam", "x"))
d.set(12, 1, 13, "wood_pressure_plate")
d.set(11, 1, 13, "leaf_litter[facing=north,segment_amount=3]")
d.set(12, 1, 12, "leaf_litter[facing=east,segment_amount=2]")
d.set(13, 1, 13, "wood_log[axis=z]")
d.set(2, 1, 9, "water_cauldron[level=3]")
d.box(2, 1, 6, 2, 2, 6, "wood_fence")
d.box(2, 1, 8, 2, 2, 8, "wood_fence")
d.box(2, 3, 6, 2, 3, 8, log("wood_beam", "z"))
d.set(2, 2, 7, "iron_chain[axis=y]")
d.set(1, 3, 7, "tripwire_hook[facing=west]")
d.set(1, 3, 6, "brown_wall_banner[facing=west]")
d.set(1, 1, 5, "hay_block")
d.set(2, 1, 5, "hay_block")
d.life(2, 1, 10, "villager", "leatherworker")

# ---------------------------------------------------------------- north side: the washing, and bunches of herbs
for x in (4, 10):
    d.box(x, 1, 2, x, 3, 2, "wood_fence")
d.box(5, 3, 2, 9, 3, 2, "wood_fence")
for x, colour in ((5, "white"), (6, "light_blue"), (8, "white"), (9, "orange")):
    d.set(x, 3, 1, f"{colour}_wall_banner[facing=north]")
d.set(7, 1, 3, "wood_slab[type=bottom]")
d.set(12, 1, 3, "wood_fence")
d.set(12, 2, 3, "lantern")

# ---------------------------------------------------------------- flags, so that nobody drives into them
d.set(5, 1, 15, "red_banner[rotation=0]")
d.set(11, 1, 15, "cobblestone")
d.set(11, 2, 15, "lantern")
d.set(8, 1, 0, "red_banner[rotation=8]")
d.set(11, 1, 1, "cobblestone")
for x, z in ((8, 10), (9, 10), (9, 11)):
    d.set(x, 0, z, "coarse_dirt")

d.save()
