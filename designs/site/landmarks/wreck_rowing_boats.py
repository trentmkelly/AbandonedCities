"""Four lifeboats, pulled up high where the sea does not come: a bed, a garden, a kitchen, and one for the children.

  North   the bed | the garden | the kitchen, their bows to the sea and their sterns open to the fire
  South   the swing and the fire | the boat that is a playground, with its slide, its wheel and its crew
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrecks_kit import *

d = Design("wreck_rowing_boats", "Lifeboats on the beach", size=19, world="site")
rust = Rust("rowing-boats", 3, 3, 3)
HALF = [0, 1, 2, 2, 2, 2, 2, 2, 1]                                  # From the bow to the stern


def boat(colour, band, planks, wood, open_stern=True):
    """A lifeboat of five by nine with its bow to the north, as a part to paste. People stand on its boards, on layer 2."""
    part = {}
    for i, half in enumerate(HALF):
        for a in range(-half, half + 1):
            edge = abs(a) == half or i in (0, 8)
            x = a + 2
            if abs(a) < max(half, 1) and i > 0:
                part[x, 0, i] = planks
            elif half == 2 and i not in (2, 7):
                part[x, 0, i] = stairs(wood, "east" if a < 0 else "west", top=True)
            elif i in (0, 1, 2, 7, 8):
                part[x, 0, i] = stairs(wood, "south" if i < 4 else "north", top=True)
            if edge:
                part[x, 1, i] = band if i in (0, 1) else colour
                if i < 3:
                    part[x, 2, i] = slab(wood) if i == 2 else colour if i == 0 else slab(wood)
    part[2, 2, 0] = band
    part[2, 3, 0] = slab(wood)
    if open_stern:
        part.pop((2, 1, 8))
        part[2, 0, 8] = planks
    return part


def deep(x, z):
    """An offset for what belongs to one boat."""
    return lambda a, y, i, block: d.set(x + a, y, z + i, block)


# ------------------------------------------------------------------------------------------------ The bed

d.paste(boat(WHITE, "orange_concrete", "spruce_planks", "spruce"), 1, 1, 1)
b = deep(1, 1)
d.bed(3, 2, 5, "north", "light_blue")
d.bed(2, 2, 5, "north", "yellow")
b(3, 2, 3, "spruce_planks")
b(3, 3, 3, "flower_pot")
b(3, 2, 4, "chiseled_bookshelf[facing=west]")
b(2, 2, 2, "barrel[facing=up]")
b(1, 2, 7, "spruce_stairs[facing=west,half=bottom]")
d.loot(4, 2, 7, "home", "west")
for i in (2, 6):                                                    # A roof of sailcloth on four oars
    for a in (0, 4):
        for y in (3, 4):
            b(a, y, i, "spruce_fence")
for i in range(1, 8):
    for a in range(-1, 6):
        if a in (-1, 5) and i in (1, 7):
            continue
        b(a, 5 if 0 <= a <= 4 else 4, i, ("white_wool" if 1 <= a <= 3 else "smooth_quartz_slab[type=bottom]" if 0 <= a <= 4 else "smooth_quartz_slab[type=top]") if i % 2 else ("orange_wool" if 1 <= a <= 3 else "cut_red_sandstone_slab[type=bottom]" if 0 <= a <= 4 else "cut_red_sandstone_slab[type=top]"))
b(2, 4, 4, LAMP)
b(4, 3, 4, "white_carpet")
for y in (3, 4):
    b(0, y, 3, "white_wool" if y == 4 else None)

# ------------------------------------------------------------------------------------------------ The garden

d.paste(boat("green_concrete", WHITE, "dark_oak_planks", "dark_oak"), 7, 1, 1)
b = deep(7, 1)
for i in range(1, 8):
    for a in range(1, 4):
        if a == 2 and i > 2:
            continue
        if abs(a - 2) < HALF[i]:
            b(a, 2, i, "farmland[moisture=7]" if i > 2 else "moss_block")
for i, left, right in ((3, "carrots[age=7]", "wheat[age=7]"), (4, "carrots[age=6]", "wheat[age=6]"), (5, "beetroots[age=3]", "wheat[age=7]"), (6, "potatoes[age=7]", "pumpkin"), (7, "potatoes[age=4]", "composter")):
    b(1, 3, i, left)
    b(3, 3, i, right) if right != "composter" else b(3, 2, i, right)
b(2, 3, 2, "sweet_berry_bush[age=3]")
b(2, 3, 1, "azalea")
b(1, 3, 2, "poppy")
b(3, 3, 2, "cornflower")
b(2, 2, 3, "spruce_fence")                                          # The captain of the garden
b(2, 3, 3, "spruce_fence")
b(2, 4, 3, "hay_block[axis=y]")
b(1, 4, 3, "spruce_fence")
b(3, 4, 3, "spruce_fence")
b(2, 5, 3, "carved_pumpkin[facing=south]")
b(2, 6, 3, "black_carpet")


d.set(6, 1, 9, "water_cauldron[level=3]")
d.set(12, 1, 6, "flower_pot")

# ------------------------------------------------------------------------------------------------ The kitchen

d.paste(boat("red_concrete", "white_concrete", "birch_planks", "birch"), 13, 1, 1)
b = deep(13, 1)
b(2, 2, 2, "bricks")
b(1, 2, 3, "smoker[facing=south,lit=false]")
b(2, 2, 3, "furnace[facing=south,lit=false]")
b(3, 2, 3, "barrel[facing=south]")
b(2, 3, 2, "bricks")
for y in range(4, 8):
    b(2, y, 2, "polished_basalt[axis=y]")
b(2, 8, 2, "iron_trapdoor[facing=north,half=bottom,open=false]")
b(1, 3, 3, "heavy_weighted_pressure_plate")
b(3, 3, 3, "cake[bites=2]")
for i in (5, 6):
    b(3, 2, i, "birch_trapdoor[facing=north,half=top,open=false]")
b(3, 3, 5, "flower_pot")
b(3, 3, 6, chip("birch"))
b(1, 2, 5, "water_cauldron[level=2]")
d.loot(14, 2, 7, "kitchen", "east")
b(1, 2, 7, "birch_stairs[facing=west,half=bottom]")
for i in (3, 7):                                                    # Its awning
    for a in (0, 4):
        for y in (3, 4):
            b(a, y, i, "birch_fence")
for i in range(3, 10):
    for a in range(0, 5):
        b(a, 5 if i < 7 else 4 if i > 8 else 5, i, "red_wool" if a % 2 == 0 else "white_wool") if i < 8 else b(a, 5, i, "red_nether_brick_slab[type=bottom]" if a % 2 == 0 else "smooth_quartz_slab[type=bottom]") if i == 8 else None
b(2, 4, 5, LAMP)
b(0, 4, 5, "tripwire_hook[facing=west]")
for a, i in ((1, 4), (3, 4)):
    b(a, 4, i, chain())
d.set(18, 1, 7, "barrel[facing=up]")
d.set(18, 1, 8, "spruce_log[axis=z]")
d.set(18, 1, 9, "spruce_log[axis=z]")
d.set(18, 2, 8, "spruce_log[axis=z]")

# ------------------------------------------------------------------------------------------------ The children's ship, its bow to the east

ship = boat("blue_concrete", "yellow_concrete", "oak_planks", "oak", open_stern=True)
d.paste(ship, 8, 1, 12, turns=1)
d.box(12, 2, 14, 12, 7, 14, "stripped_oak_log[axis=y]")             # A mast as high as they dared
for z in range(12, 17):
    d.set(13, 6, z, "stripped_oak_log[axis=z]")
    for y in range(4, 6):
        if z not in (12, 16) or y == 5:
            d.set(13, y, z, "black_wool" if (z + y) % 5 else "white_wool")
d.set(12, 8, 14, LAMP)
ladder(d, 11, 2, 6, 14, "west")
d.set(12, 7, 14, "stripped_oak_log[axis=y]")
for x, z in ((11, 13), (11, 15), (12, 13), (12, 15), (10, 13), (10, 15)):
    d.set(x, 6, z, "oak_slab[type=bottom]") if x > 10 else None
d.set(9, 2, 15, "oak_fence")                                        # A wheel, a cannon that is a drainpipe, a crew
d.set(9, 3, 15, "oak_trapdoor[facing=west,half=bottom,open=true]")
d.set(14, 2, 15, "polished_basalt[axis=z]")
d.set(14, 2, 13, "note_block")
d.set(11, 2, 13, "white_wool")
d.set(11, 3, 13, "orange_carpet")
d.set(10, 2, 15, "brown_wool")
d.set(10, 3, 15, "red_carpet")


d.set(17, 2, 14, "smooth_quartz_stairs[facing=west,half=bottom]")
d.set(18, 1, 14, "smooth_quartz_stairs[facing=west,half=bottom]")
d.set(17, 1, 14, "smooth_quartz")
d.blocks.pop((16, 3, 14), None)
d.blocks.pop((16, 4, 14), None)
d.set(15, 2, 14, "oak_slab[type=bottom]")
d.set(8, 1, 14, "oak_planks")
d.set(7, 1, 14, "oak_slab[type=bottom]")

# ------------------------------------------------------------------------------------------------ Swing and fire

for x in (1, 5):
    d.box(x, 1, 11, x, 4, 11, "oak_log[axis=y]")
d.box(1, 5, 11, 5, 5, 11, "stripped_oak_log[axis=x]")
for x in (2, 4):
    d.box(x, 2, 11, x, 4, 11, chain())
    d.set(x, 1, 11, "oak_slab[type=top]" if x == 2 else "oak_slab[type=bottom]")
d.set(4, 1, 15, "campfire[facing=north,lit=false]")
for x, z in ((3, 15), (5, 15), (4, 14), (4, 16)):
    d.set(x, 0, z, "gravel")
d.set(2, 1, 15, "spruce_log[axis=z]")
d.set(2, 1, 16, "spruce_log[axis=z]")
d.set(4, 1, 17, "spruce_stairs[facing=south,half=bottom]")
d.set(6, 1, 15, "barrel[facing=up]")
d.set(6, 2, 15, chip("spruce"))
d.set(6, 1, 16, "spruce_stairs[facing=east,half=bottom]")
d.set(1, 1, 17, "jukebox")
for x, z in ((14, 17), (15, 17), (15, 18), (17, 17), (16, 17)):     # Castles of sand, with their bucket
    d.set(x, 0, z, "sand")
d.set(15, 1, 17, "chiseled_sandstone")
d.set(14, 1, 17, "sandstone_wall")
d.set(16, 1, 17, "sandstone_wall")
d.set(15, 2, 17, "sandstone_wall")
d.set(17, 1, 18, "flower_pot")

d.save()
