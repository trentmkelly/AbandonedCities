"""Another shed, like all the others, until one goes in. Somebody has lived on the landings: a house one room wide and thirty deep.

  -5 hall | -10 kitchen | -15 bedroom | -20 sitting room, and a small bed | -25 garden | -30 a wall for counting | Bottom  a chair, looking down the tunnel
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ring_kit import *
from kit import Design

d = Design("ring_shed_2", "Shed in the fields, lived in", type="ring_shed", size=15, world="site")
shed(d)
shaft(d, tread="polished_andesite")

for z in range(4, 9):                                             # the same cabinets, but one serves as a larder
    d.box(11, 1, z, 11, 3, z, [PALE, WHITE, PALE, CYAN, PALE][z - 4])
    d.set(10, 2, z, [lever("wall", "west"), button("wall", "west"), None, lever("wall", "west"), button("wall", "west")][z - 4])
d.box(11, 1, 6, 11, 2, 6, "barrel[facing=west]")
d.set(4, 1, 10, "composter"), d.set(11, 1, 10, "wood_slab[type=bottom]"), d.set(10, 1, 10, "wood_slab[type=bottom]")
for z in (4, 7):
    d.set(2, 4, z, LAMP)


def rug(x1, z1, x2, z2, floor, colours):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, floor + 1, z) in (None, "air"):
                d.set(x, floor + 1, z, colours[(x + z) % len(colours)] + "_carpet")


# -5: the hall. A mat, coats, boots, a plant that gets no light
d.box(1, -5, 2, 2, -5, 4, "spruce_planks")
d.box(0, -4, 2, 0, -2, 4, "stripped_spruce_wood")
for z, hook in ((2, "red"), (3, "gray"), (4, "yellow")):
    d.set(1, -3, z, f"{hook}_wall_banner[facing=east]")
d.set(1, -4, 2, "potted_fern")
d.set(3, -4, 3, "brown_carpet")
# -10: the kitchen
d.box(12, -10, 2, 13, -10, 4, "polished_diorite")
d.set(13, -9, 2, "smoker[facing=west,lit=false]"), d.set(13, -9, 3, "crafting_table"), d.set(13, -9, 4, "cauldron")
d.set(13, -8, 3, "flower_pot"), d.set(13, -7, 2, chain()), d.set(13, -8, 2, "stone_pressure_plate")
d.loot(12, -9, 2, "kitchen", "west")
d.set(13, -7, 4, LAMP)
d.set(12, -7, 4, "spruce_trapdoor[facing=north,half=top,open=false]"), d.set(12, -9, 4, "barrel[facing=north]")
# -15: the bedroom, behind a curtain
d.box(8, -15, 11, 13, -15, 13, "spruce_planks")
d.box(8, -14, 14, 13, -12, 14, "stripped_spruce_wood"), d.box(13, -14, 11, 13, -12, 11, "stripped_spruce_wood")
d.bed(12, -14, 13, "east", "cyan"), d.bed(12, -14, 12, "east", "light_gray")
d.set(13, -14, 11, "bookshelf"), d.set(13, -13, 11, "candle[candles=2,lit=false]")
d.set(8, -14, 13, "barrel[facing=east]"), d.set(8, -13, 13, "potted_oxeye_daisy"), d.set(8, -14, 12, "bookshelf"), d.set(8, -13, 12, "bookshelf")
d.box(8, -14, 11, 8, -12, 11, "cyan_wool"), d.box(9, -12, 11, 12, -12, 11, "cyan_wool"), d.box(9, -14, 11, 9, -13, 11, "cyan_wool")
d.loot(9, -14, 13, "home", "north")
rug(10, 12, 11, 13, -15, ("white", "light_gray"))
# -20: the sitting room. Two cups, a game, a small bed in the corner
d.box(1, -20, 11, 6, -20, 13, "spruce_planks")
d.box(0, -19, 11, 0, -17, 13, "bookshelf"), d.box(1, -19, 14, 6, -17, 14, "stripped_spruce_wood")
d.box(1, -19, 11, 1, -19, 13, stairs("spruce", "west"))
d.set(3, -19, 12, "spruce_fence"), d.set(3, -18, 12, "stone_pressure_plate")
d.set(3, -19, 13, "spruce_slab[type=top]"), d.set(3, -18, 13, "flower_pot")
d.set(5, -19, 13, "pink_bed[facing=east,part=foot]"), d.set(6, -19, 13, "pink_bed[facing=east,part=head]")
d.set(6, -19, 11, "yellow_wool"), d.set(6, -18, 11, "carved_pumpkin[facing=west]")
d.set(5, -17, 13, "light_blue_wall_banner[facing=north]")
rug(2, 11, 5, 12, -20, ("orange", "red"))
# -25: the garden, under lamps
d.box(1, -25, 2, 2, -25, 4, "moss_block"), d.box(0, -24, 2, 0, -22, 4, "moss_block"), d.box(1, -21, 2, 1, -21, 4, LAMP)
d.set(1, -24, 2, "flowering_azalea"), d.set(1, -24, 3, "cornflower"), d.set(1, -24, 4, "azalea"), d.set(2, -24, 2, "poppy")
d.set(2, -24, 4, "composter")
for z in (2, 4):
    d.set(1, -22, z, "hanging_roots")
# -30: a wall for counting
for y in range(-29, -26):
    for z in range(2, 5):
        d.set(13, y, z, button("wall", "west", "polished_blackstone") if (y, z) != (-27, 4) else None)
        d.set(14, y, z, WHITE)
d.set(12, -29, 2, stairs("spruce", "north"))
for x, y in ((6, -6), (8, -6)):                                   # the washing
    d.set(x, y, 2, f"{'white' if x == 6 else 'lime'}_wall_banner[facing=south]")

# The bottom: what was piled up in the way, and was taken away again. A chair
d.box(3, -31, 13, 4, -30, 13, "barrel[facing=up]"), d.set(3, -29, 13, "spruce_planks"), d.set(3, -31, 12, "bookshelf")
d.box(10, -31, 13, 11, -31, 13, "spruce_planks"), d.set(11, -30, 13, "barrel[facing=north]")
d.set(6, -31, 11, stairs("spruce", "north")), d.set(5, -31, 11, "spruce_slab[type=top]"), d.set(5, -30, 11, "flower_pot")
phone(d, 11, -30, 12, "west")
d.loot(3, -31, 3, "books", "east"), d.box(3, -31, 6, 3, -30, 7, "bookshelf")
# The cage is the safe
d.loot(6, -16, 6, "treasure", "east"), d.set(8, -16, 5, "cyan_wool"), d.set(8, -15, 5, "candle[candles=3,lit=false]")
d.save()
