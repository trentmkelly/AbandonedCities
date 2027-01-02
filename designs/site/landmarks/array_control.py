"""Where the people of the array lived and listened: a low house around a courtyard with a sundial.

  North   receiver room, rows of cabinets | control room with one long window | tower to the roof terrace and the lookout
  West    machine hall with a piece of a dish in repair, generator at its end | workshop
  East    the room with the strips of paper | library
  South   kitchen with a wall of mugs | hall | dormitory with blackout curtains

Corridors run around the courtyard behind glass. In the control room one desk has been turned to face the wall.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("array_control", "Control house of the array", size=49, world="site")
S = d.size
rnd = d.random
WHITE, PALE, GREY, BLUE, LAMP = "white_concrete", "light_gray_concrete", "gray_concrete", "blue_concrete", "redstone_lamp"
BARS, PANE = "iron_bars", "glass_pane"
OUT = (4, 5, 44, 43)                 # outer walls
COURT = (15, 17, 33, 31)             # glass walls around the courtyard
HALL = (2, 13, 11, 28)               # machine hall, taller than the rest
CTRL = (19, 3, 37, 13)               # control room, with a flat roof to sit on
TOWER = (38, 5, 44, 11)


def within(x, z, box, grow=0):
    return box[0] - grow <= x <= box[2] + grow and box[1] - grow <= z <= box[3] + grow


def ring_roof(x, z):
    """Height of the low roof around the courtyard, in halves above layer 6, or None."""
    outer = min(x - OUT[0], OUT[2] - x, z - OUT[1], OUT[3] - z) + 2
    inner = max(COURT[0] + 2 - x, x - COURT[2] + 2, COURT[1] + 2 - z, z - COURT[3] + 2)
    if outer < 1 or inner < 1 or within(x, z, HALL) or within(x, z, CTRL) or within(x, z, TOWER):
        return None
    return min(outer, inner, 9) - 1


def top(x, z):
    """The layer on which the roof lies here."""
    v = ring_roof(x, z)
    return 6 + v // 2 if v is not None else 7


def wall(x1, z1, x2, z2, block):
    """An inner or outer wall up to the roof."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.box(x, 1, z, x, top(x, z) - 1, z, block)


def opening(x1, z1, x2, z2, high=3):
    d.clear(x1, 1, z1, x2, high, z2)


def rug(x1, z1, x2, z2, block):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, 1, z) is None:
                d.set(x, 1, z, block)


# ------------------------------------------------------------------------------------------------ grounds

d.box(0, 0, 0, S - 1, 0, S - 1, "grass")
d.box(20, 0, 44, 28, 0, 48, "paving")
d.box(3, 0, 4, 45, 0, 44, "paving_2")
d.box(5, 0, 44, 19, 0, 44, "paving_2"), d.box(29, 0, 44, 45, 0, 44, "paving_2")
d.box(0, 0, 18, 2, 0, 23, "cobbles")
d.box(23, 0, 0, 25, 0, 2, "paving")
d.box(26, 0, 1, 40, 0, 2, "paving"), d.box(39, 0, 1, 41, 0, 4, "paving"), d.box(0, 0, 0, 0, 0, 0, "grass")

# ------------------------------------------------------------------------------------------------ floors and walls

d.box(5, 0, 6, 43, 0, 42, "floor")
for x in range(12, 37):
    for z in range(14, 35):
        if not within(x, z, COURT):
            d.set(x, 0, z, "smooth_stone" if (x + z) % 2 else "polished_andesite")
wall(4, 5, 44, 5, "wall"), wall(4, 43, 44, 43, "wall"), wall(4, 5, 4, 43, "wall"), wall(44, 5, 44, 43, "wall")
PLASTER = "calcite"
# Corridor walls and partitions
wall(11, 13, 18, 13, PLASTER), wall(38, 13, 43, 13, PLASTER)                                  # north
wall(12, 35, 36, 35, PLASTER), wall(5, 35, 11, 35, PLASTER), wall(37, 35, 43, 35, PLASTER)     # south
wall(37, 14, 37, 34, PLASTER), wall(38, 25, 43, 25, PLASTER)                                  # east
wall(11, 29, 11, 34, PLASTER)
wall(19, 36, 19, 42, PLASTER), wall(29, 36, 29, 42, PLASTER)                                  # hall
# The glass around the courtyard, with a post every four blocks
for x in range(15, 34):
    for z in range(17, 32):
        if x in (15, 33) or z in (17, 31):
            post = (x - 15) % 6 == 0 and z in (17, 31) or (z - 17) % 7 == 0 and x in (15, 33)
            d.box(x, 1, z, x, top(x, z) - 1, z, "wood_beam[axis=y]" if post else PANE)
            d.set(x, 0, z, "trim")
            if not post:
                d.set(x, 5, z, "wood")

# ---- the roof around the courtyard
for x in range(S):
    for z in range(S):
        v = ring_roof(x, z)
        if v is not None:
            d.set(x, 6 + v // 2, z, "roof" if v % 2 else slab("roof"))

# On the roof: glass over the corridors, the kitchen chimney, and small turrets that let the warm air out
for x in (17, 18, 23, 24, 25, 30, 31):
    d.set(x, top(x, 33), 33, "glass")
for z in (20, 21, 26, 27):
    d.set(35, top(35, z), z, "glass"), d.set(13, top(13, z), z, "glass")
for x, z in ((14, 39), (34, 39), (40, 30), (40, 19)):
    y = top(x, z)
    d.box(x, y, z, x + 1, y + 1, z + 1, "trim"), d.box(x - 1, y + 2, z - 1, x + 2, y + 2, z + 2, slab("roof"))
    d.box(x, y + 2, z, x + 1, y + 2, z + 1, "roof")

# ---- façades: piers under the eaves, and windows set between them
for z, out, a1, a2 in ((43, 44, 4, 44), (5, 4, 4, 18)):
    for x in range(a1, a2 + 1, 5) if z == 43 else (4, 9, 14, 18):
        if not 21 <= x <= 27:
            d.box(x, 1, out, x, 5, out, "trim"), d.set(x, 5, out, stairs("trim", "north" if out > z else "south", top=True))
            d.set(x, 1, out, "foundation")
for z in range(14, 44, 5):
    d.box(45, 1, z, 45, 4, z, "trim"), d.set(45, 5, z, stairs("trim", "west", top=True)), d.set(45, 1, z, "foundation")
for z in (30, 34, 39, 43):
    d.box(3, 1, z, 3, 4, z, "trim"), d.set(3, 5, z, stairs("trim", "east", top=True)), d.set(3, 1, z, "foundation")
for side, plane, spots in (("south", 43, [(6, 7), (11, 12), (16, 17), (31, 32), (36, 37), (41, 42)]), ("north", 5, [(6, 7), (11, 12), (16, 17)]),
                           ("east", 44, [(16, 17), (21, 22), (26, 27), (31, 32), (36, 37), (40, 41)]), ("west", 4, [(7, 8), (11, 11), (31, 32), (36, 37), (40, 41)])):
    dx, dz = SIDES[side]
    for a1, a2 in spots:
        for a in range(a1, a2 + 1):
            x, z = (plane, a) if dx else (a, plane)
            for y in (2, 3, 4):
                d.set(x, y, z, PANE)
            d.set(x + dx, 1, z + dz, slab("trim", True)), d.set(x, 5, z, "accent")
d.box(5, 1, 43, 18, 1, 43, "accent"), d.box(30, 1, 43, 43, 1, 43, "accent"), d.box(44, 1, 13, 44, 1, 42, "accent")

# ------------------------------------------------------------------------------------------------ the front

d.box(22, 1, 43, 26, 4, 43, PANE), d.box(21, 1, 43, 21, 6, 43, "trim"), d.box(27, 1, 43, 27, 6, 43, "trim")
d.box(22, 5, 43, 26, 5, 43, "trim")
opening(23, 43, 25, 43)
d.box(23, 4, 43, 25, 4, 43, "trim")
for x in (23, 25):
    d.door(x, 1, 43, "north", hinge="left" if x == 23 else "right")
d.set(24, 3, 43, PANE), d.box(23, 3, 43, 25, 3, 43, PANE)
d.door(24, 1, 43, "north")
# A porch with the sign of the array standing on it
for x in (20, 28):
    d.box(x, 1, 46, x, 5, 46, "wood_beam[axis=y]"), d.set(x, 1, 46, "foundation")
d.box(19, 6, 44, 29, 6, 47, slab("roof", True)), d.box(19, 6, 47, 29, 6, 47, "trim"), d.box(21, 6, 45, 27, 6, 45, "wood")
d.set(22, 5, 45, LAMP), d.set(26, 5, 45, LAMP)
d.box(22, 7, 46, 26, 10, 46, WHITE)
for x, y in ((-2, 10), (-2, 9), (-2, 8), (-1, 7), (0, 7), (1, 7), (2, 8), (2, 9), (2, 10)):
    d.set(24 + x, y, 46, BLUE)
for x in (22, 26):
    d.box(x, 7, 45, x, 8, 45, "trim_wall")

# ------------------------------------------------------------------------------------------------ hall

for z in range(36, 43):
    for x in range(20, 29):
        d.set(x, 0, z, "polished_andesite" if x in (20, 28) or z in (36, 42) else "smooth_stone")
opening(23, 35, 25, 35), opening(19, 38, 19, 39), opening(29, 38, 29, 39)
# A model of the valley: a dish for each candle
d.box(21, 1, 37, 21, 1, 41, "birch_planks")
d.box(20, 1, 37, 20, 1, 41, "birch_planks")
for x, z, n in ((20, 37, 1), (21, 37, 2), (20, 38, 2), (21, 39, 1), (20, 40, 1), (21, 41, 2), (20, 41, 1)):
    d.set(x, 2, z, f"white_candle[candles={n},lit=false]")
d.set(21, 2, 40, "blue_candle[candles=1,lit=false]")
# Felt slippers under the bench, coats above it
d.box(28, 1, 40, 28, 1, 42, slab("birch")), d.box(28, 1, 36, 28, 1, 37, slab("birch"))
for z in (40, 41, 42, 36, 37):
    d.set(28, 3, z, "tripwire_hook[facing=west]")
d.set(28, 2, 41, "blue_carpet")
rug(22, 37, 26, 42, "light_gray_carpet")
d.set(24, top(24, 39) - 1, 39, LAMP)

# ------------------------------------------------------------------------------------------------ kitchen, x 5-18

d.box(5, 0, 36, 18, 0, 42, "white_terracotta")
for x in range(5, 19):
    for z in range(36, 43):
        if (x + z) % 2:
            d.set(x, 0, z, "light_gray_terracotta")
# The wall of mugs: one for everybody who ever worked here, and a gap
plants = {(9, 2): "potted_fern", (14, 4): "potted_oxeye_daisy"}
for x in range(6, 17):
    d.set(x, 1, 36, "birch_planks"), d.set(x, 3, 36, slab("birch", True)), d.set(x, 5, 36, slab("birch", True))
    for y in (2, 4, 6):
        if (x, y) not in ((12, 4), (7, 6)) and y < top(x, 36):
            d.set(x, y, 36, plants.get((x, y), "flower_pot"))
opening(17, 35, 17, 35)
d.set(5, 1, 38, "smoker[facing=east]"), d.set(5, 1, 39, "furnace[facing=east]"), d.set(5, 1, 37, "birch_planks"), d.set(5, 1, 40, "birch_planks")
d.set(5, 1, 41, "water_cauldron[level=2]"), d.set(5, 1, 42, "birch_planks"), d.set(5, 2, 40, "flower_pot"), d.set(5, 2, 42, "cake")
d.box(5, 4, 38, 5, 9, 39, "accent"), d.box(5, 10, 38, 5, 10, 39, "trim_wall")
d.loot(5, 1, 36, "kitchen", "south")
d.box(9, 1, 39, 15, 1, 40, slab("birch", True))
for x in (9, 11, 13, 15):
    d.set(x, 1, 38, stairs("birch", "north")), d.set(x, 1, 41, stairs("birch", "south"))
for x, z in ((9, 39), (11, 40), (13, 39)):
    d.set(x, 2, z, "flower_pot")
d.set(12, 2, 40, "light_gray_carpet"), d.set(14, 2, 39, "candle[candles=2,lit=false]")
for x in (9, 15):
    d.set(x, top(x, 39) - 1, 39, LAMP)

# ------------------------------------------------------------------------------------------------ dormitory, x 30-43

rug(30, 39, 43, 39, "blue_carpet")
for i, x in enumerate((31, 34, 37, 40)):
    d.bed(x, 1, 37, "north", ("light_gray", "blue", "white", "blue")[i]), d.set(x + 1, 1, 36, "barrel[facing=up]")
    if i != 2:
        d.set(x + 1, 2, 36, ("flower_pot", "candle[lit=false]", "", "potted_cornflower")[i])
    d.box(x + 2, 1, 36, x + 2, 3, 37, "black_wool") if x < 40 else None
for i, x in enumerate((32, 37, 42)):
    d.bed(x - 1, 1, 41, "south", ("white", "light_gray", "blue")[i]), d.set(x, 1, 41, "barrel[facing=up]") if i != 1 else None
# Curtains: black, heavy, drawn on every window but one
for x in (31, 32, 36, 37):
    d.box(x, 2, 42, x, 4, 42, "black_wool") if d.get(x, 2, 42) is None else None
d.box(43, 2, 36, 43, 4, 37, "black_wool"), d.box(43, 2, 40, 43, 4, 40, "black_wool")
d.box(30, 2, 42, 30, 4, 42, "black_wool"), d.box(38, 2, 42, 38, 4, 42, "black_wool"), d.box(40, 2, 42, 40, 4, 42, "black_wool")
d.loot(43, 1, 38, "home", "west")
opening(33, 35, 33, 35)
d.set(36, top(36, 39) - 1, 39, LAMP)

# ------------------------------------------------------------------------------------------------ library, x 38-43, z 26-34

for z in range(26, 35):
    if z not in (30,):
        d.box(38, 1, z, 38, 4, z, "bookshelf")
opening(37, 30, 37, 30)
for z in (28, 33):
    d.set(38, 2, z, "chiseled_bookshelf[facing=east]")
d.box(39, 1, 34, 42, 3, 34, "bookshelf"), d.box(40, 1, 26, 43, 3, 26, "bookshelf"), d.set(41, 2, 26, "chiseled_bookshelf[facing=south]")
d.box(41, 1, 29, 41, 1, 31, "birch_planks"), d.set(41, 2, 29, "candle[lit=false]")
d.set(41, 2, 30, "flower_pot"), d.set(41, 2, 31, "white_carpet")
for z in (29, 31):
    d.set(40, 1, z, stairs("birch", "west")), d.set(42, 1, z, stairs("birch", "east"))
d.set(43, 1, 27, "lectern[facing=west]"), d.set(43, 1, 33, "cartography_table"), d.loot(43, 1, 34, "books", "west")
rug(39, 27, 42, 33, "light_blue_carpet")
d.set(41, top(41, 30) - 1, 30, LAMP)
d.set(43, 1, 31, slab("birch")), d.set(43, 1, 32, slab("birch"))

# ------------------------------------------------------------------------------------------------ the strips, x 38-43, z 14-24

# The same line on every strip: still, a rise, a fall, still. Only the last, beside the door, is quite flat
TRACE = (0, 1, -1, 0)
strips = [[(x, 14) for x in range(39, 43)], [(43, z) for z in range(15, 19)], [(43, z) for z in range(20, 24)], [(x, 24) for x in range(42, 38, -1)],
          [(38, z) for z in range(23, 19, -1)], [(38, z) for z in range(19, 15, -1)]]
for x, z in {(x, z) for x in range(38, 44) for z in range(14, 25) if x in (38, 43) or z in (14, 24)}:
    d.box(x, 1, z, x, 4, z, "birch_planks"), d.box(x, 5, z, x, top(x, z) - 1, z, PLASTER)
for number, strip in enumerate(strips):
    for (x, z), up in zip(strip, TRACE if number < len(strips) - 1 else (0, 0, 0, 0)):
        d.box(x, 2, z, x, 4, z, "clay" if number % 2 else WHITE), d.set(x, 3 + up, z, BLUE)
d.clear(37, 1, 15, 38, 2, 15), d.box(37, 3, 15, 38, 3, 15, "birch_planks")
d.box(40, 1, 18, 41, 1, 20, "birch_planks"), d.set(40, 2, 18, "white_carpet"), d.set(41, 2, 19, "white_carpet"), d.set(40, 2, 20, "flower_pot")
d.set(40, 1, 21, stairs("birch", "south")), d.set(42, 1, 22, "barrel[facing=up]"), d.set(42, 2, 22, "white_carpet")
d.set(41, 1, 17, "white_carpet"), d.set(39, 1, 20, "white_carpet")
d.set(40, top(40, 19) - 1, 19, LAMP)

# ------------------------------------------------------------------------------------------------ receiver room, x 5-18, z 6-12

d.box(5, 0, 6, 18, 0, 12, "polished_deepslate")
for x in range(5, 19):
    for z in (6, 9, 12):
        d.set(x, 0, z, "smooth_stone")
opening(13, 13, 14, 13), opening(19, 9, 19, 9)
for z, facing in ((7, "south"), (8, "north"), (10, "north"), (11, "south")):
    for x in range(6, 17):
        if x == 11 or z == 11 and x in (12, 13, 14) or z == 11:
            continue
        kind = (x * 3 + z * 5) % 7
        d.set(x, 1, z, WHITE), d.set(x, 2, z, LAMP if kind in (0, 3) else "light_blue_concrete" if kind == 5 else WHITE), d.set(x, 3, z, WHITE if kind != 2 else BLUE)
    # Trays of cable above the rows
for z in (7, 8, 10):
    d.box(5, 5, z, 18, 5, z, GREY)
    for x in range(6, 17, 3):
        d.set(x, 4, z, "blue_wool" if z == 8 else "black_wool")
for x in (7, 9, 13, 15):
    d.set(x, 2, 9, "stone_button[face=wall,facing=south]") if d.get(x, 2, 9) is None else None
    d.set(x + 1, 1, 9, "lever[face=wall,facing=north]")
# One cabinet has been emptied; its insides lie in rows on the floor
d.clear(16, 1, 10, 16, 3, 10), d.set(16, 4, 10, "black_wool"), d.set(16, 1, 10, "black_carpet")
for x in (14, 15, 16, 17):
    d.set(x, 1, 12, "stone_button[face=floor,facing=north]" if x % 2 else "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(5, 1, 12, "crafting_table"), d.set(6, 1, 12, stairs("birch", "east")), d.loot(5, 1, 11, "office", "east")

# ------------------------------------------------------------------------------------------------ control room

x1, z1, x2, z2 = CTRL
d.box(x1, 0, z1, x2, 0, z2, "foundation"), d.box(20, 0, 4, 36, 0, 12, "smooth_stone")
d.walls(x1, 1, z1, x2, 7, z2, "wall")
d.box(20, 1, 13, 36, 7, 13, PLASTER)
d.clear(20, 1, 4, 36, 7, 12)
d.box(x1, 8, z1, x2, 8, z2, "flat_roof"), d.box(20, 7, 4, 36, 7, 12, PLASTER)
for x in range(x1 - 1, x2 + 2):
    d.set(x, 8, z1 - 1, slab("trim", True)) if x1 - 1 <= x <= x2 else None
d.walls(x1, 8, z1, x2, 8, z2, "trim")
d.walls(x1, 9, z1, x2, 9, z2, "trim_wall")
# The long window: one view of the whole array
for x in range(20, 37):
    frame = (x - 20) % 4 == 0
    d.box(x, 2, z1, x, 5, z1, "trim" if frame else "glass")
    d.set(x, 1, z1, "accent"), d.set(x, 6, z1, "accent")
    if frame:
        d.box(x, 1, z1 - 1, x, 7, z1 - 1, "trim")
    else:
        d.set(x, 2, z1 - 1, slab("trim"))
# The way out to the north
for x in (24,):
    opening(x, 2, x, 3)
    d.clear(x, 1, 2, x, 7, 2), d.set(x, 3, 2, LAMP), d.set(x, 4, 2, "trim"), d.box(x, 5, 2, x, 7, 2, "trim")
    d.door(x, 1, 3, "south"), d.set(x, 3, 3, "glass")
d.box(23, 1, 2, 23, 2, 2, None), d.blocks.pop((23, 2, 2), None), d.blocks.pop((25, 2, 2), None)


def desk(x, z, facing):
    """A console of two blocks with its chair; whoever sits there looks towards `facing`."""
    dx, dz = SIDES[facing]
    for a in (0, 1):
        d.set(x + a, 1, z, WHITE)
    d.set(x, 2, z, stairs("smooth_quartz", facing)), d.set(x + 1, 2, z, LAMP)
    d.set(x, 1, z - dz, stairs("birch", opposite(facing)))


for x in (27, 31, 34):
    desk(x, 5, "north")
desk(20, 5, "north")
# The second row stands higher
d.box(26, 1, 8, 35, 1, 10, slab("birch"))
for x in (27, 30, 33):
    d.set(x, 1, 8, WHITE), d.set(x + 1, 1, 8, WHITE), d.set(x, 2, 8, "flower_pot" if x == 30 else LAMP), d.set(x + 1, 2, 8, WHITE)
    d.set(x, 1, 9, stairs("birch", "south"))
# And one desk that somebody turned round
d.box(22, 1, 11, 23, 1, 11, WHITE), d.set(22, 2, 11, stairs("smooth_quartz", "south")), d.set(23, 2, 11, LAMP), d.set(22, 1, 10, stairs("birch", "north"))
d.set(23, 1, 10, "light_gray_carpet")
d.box(28, 2, 12, 34, 5, 12, GREY)
for x, y in ((28, 4), (29, 4), (30, 5), (31, 3), (32, 4), (33, 4), (34, 4)):
    d.set(x, y, 12, BLUE)
d.box(28, 1, 12, 34, 1, 12, WHITE)
for x in (22, 28, 34):
    d.set(x, 7, 6, LAMP), d.set(x, 7, 10, LAMP)
opening(25, 13, 26, 13)
d.loot(36, 1, 12, "office", "west")

# ------------------------------------------------------------------------------------------------ the tower

x1, z1, x2, z2 = TOWER
cx, cz = 41, 8
ROOM = 16
d.box(x1, 0, z1, x2, 0, z2, "smooth_stone")
d.walls(x1, 1, z1, x2, ROOM - 1, z2, "wall")
for x in (x1, x2):
    for z in (z1, z2):
        d.box(x, 1, z, x, ROOM - 1, z, "trim")
d.clear(x1 + 1, 1, z1 + 1, x2 - 1, ROOM + 3, z2 - 1)
d.box(cx - 1, 1, cz - 1, cx + 1, ROOM, cz + 1, "accent")
turn = [(-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-2, 1)]
# The lookout is wider than the tower below it
d.box(x1 - 1, ROOM, z1 - 1, x2 + 1, ROOM, z2 + 1, "trim"), d.box(x1, ROOM, z1, x2, ROOM, z2, "floor")
for x in range(x1 - 1, x2 + 2):
    for z in (z1 - 1, z2 + 1):
        d.set(x, ROOM - 1, z, stairs("trim", "south" if z < cz else "north", top=True))
for z in range(z1, z2 + 1):
    for x in (x1 - 1, x2 + 1):
        d.set(x, ROOM - 1, z, stairs("trim", "east" if x < cx else "west", top=True))
for i in range(1, 32):
    dx, dz = turn[i % 16]
    h = i / 2                                       # how high one stands above layer 0
    x, z = cx + dx, cz + dz
    y = int(h)
    if y > ROOM - 4:
        d.set(x, ROOM, z, None), d.blocks.pop((x, ROOM, z), None)
    d.set(x, y + 1 if i % 2 else y, z, slab("trim") if i % 2 else "trim")
d.set(cx - 2, ROOM, cz, "trim"), d.set(cx - 2, 8, cz, "trim")
# Windows that climb with the stairs
for x, y, z in ((44, 5, 8), (44, 13, 8), (41, 3, 5), (41, 11, 5), (41, 7, 11), (41, 14, 11)):
    d.box(x, y, z, x, y + 1, z, PANE)
opening(38, 8, 38, 8, 2), opening(37, 8, 37, 8, 2)
d.clear(38, 9, 8, 38, 10, 8), d.door(38, 9, 8, "east"), d.clear(37, 9, 8, 37, 10, 8)
# The lookout
d.walls(x1 - 1, ROOM + 1, z1 - 1, x2 + 1, ROOM + 3, z2 + 1, PANE), d.walls(x1 - 1, ROOM + 1, z1 - 1, x2 + 1, ROOM + 1, z2 + 1, "wall")
for x in (x1 - 1, cx, x2 + 1):
    for z in (z1 - 1, cz, z2 + 1):
        if (x, z) != (cx, cz):
            d.box(x, ROOM + 1, z, x, ROOM + 3, z, "wood_beam[axis=y]")
d.box(x1 - 2, ROOM + 4, z1 - 2, x2 + 2, ROOM + 4, z2 + 2, slab("roof")), d.box(x1 - 1, ROOM + 4, z1 - 1, x2 + 1, ROOM + 4, z2 + 1, "roof")
d.box(x1 + 1, ROOM + 5, z1 + 1, x2 - 1, ROOM + 5, z2 - 1, slab("roof")), d.box(cx, ROOM + 5, cz, cx, ROOM + 5, cz, "trim"), d.set(cx, ROOM + 6, cz, "lightning_rod[facing=up]")
d.set(cx, ROOM + 1, cz, "trim_wall"), d.set(cx, ROOM + 2, cz, "grindstone[face=floor,facing=north]")
d.set(x2 + 0, ROOM + 1, z1, stairs("birch", "south")), d.set(x1, ROOM + 1, z1, "barrel[facing=up]"), d.set(x1, ROOM + 2, z1, "flower_pot")
d.loot(x2, ROOM + 1, z2, "treasure", "west")
d.set(cx, ROOM + 4, cz, LAMP)

# The terrace on the control room
for x in (22, 27, 32):
    d.set(x, 9, 11, stairs("birch", "south")), d.set(x + 1, 9, 11, stairs("birch", "south"))
d.set(25, 9, 11, "barrel[facing=up]"), d.set(25, 10, 11, "flower_pot")
d.box(21, 9, 5, 21, 10, 5, "trim_wall"), d.set(21, 11, 5, slab("smooth_quartz")), d.box(20, 11, 5, 22, 11, 5, slab("smooth_quartz"))
d.box(30, 9, 6, 30, 9, 6, "trim_wall"), d.set(30, 10, 6, "grindstone[face=floor,facing=east]")

# ------------------------------------------------------------------------------------------------ machine hall

x1, z1, x2, z2 = HALL
d.box(x1, 0, z1, x2, 0, z2, "foundation"), d.box(x1 + 1, 0, z1 + 1, x2 - 1, 0, z2 - 1, "smooth_stone")
d.walls(x1, 1, z1, x2, 8, z2, "wall"), d.clear(x1 + 1, 1, z1 + 1, x2 - 1, 8, z2 - 1)
d.gable_roof(x1 - 1, z1 - 1, x2 + 1, z2 + 1, 9, ridge="z")
for z in (13, 17, 24, 28):
    d.box(1, 1, z, 1, 7, z, "trim"), d.set(1, 8, z, stairs("trim", "east", top=True)), d.set(1, 1, z, "foundation")
# The great door, pushed open
d.clear(2, 1, 18, 2, 5, 23), d.box(2, 6, 17, 2, 6, 24, "trim")
d.box(1, 1, 16, 1, 5, 16, "wood"), d.box(1, 1, 14, 1, 5, 15, "wood"), d.box(1, 1, 25, 1, 5, 26, "wood")
d.set(1, 7, 21, LAMP), d.set(1, 7, 20, LAMP)
for z in (15, 20, 21, 26):
    d.set(2, 7, z, PANE), d.set(11, 8, z, PANE)
for x in (5, 6, 7, 8):
    d.box(x, 8, 13, x, 9, 13, PANE), d.box(x, 8, 28, x, 9, 28, PANE)
opening(11, 15, 11, 16), opening(8, 28, 8, 28)
# A crane along the roof
d.box(3, 8, 14, 3, 8, 27, GREY), d.box(10, 8, 14, 10, 8, 27, GREY), d.box(3, 8, 20, 10, 8, 20, BLUE)
d.box(6, 5, 20, 6, 7, 20, "iron_chain[axis=y]")
# A slice of a dish in its cradle: white before, ribs behind
for z in range(15, 24):
    for y in range(1, 7):
        r2 = (z - 19) ** 2 + (y - 3.5) ** 2
        if r2 <= 21:
            x = 7 + round(r2 / 14)
            x = min(x, 8)
            if not (z in (17, 18) and y in (3, 4)):
                d.set(x if r2 > 7 else 7, y, z, "smooth_quartz")
            if (z - 19) % 2 == 0 and y < 6:
                d.set(x + 1 if r2 > 7 else 8, y, z, PALE)
for z in (15, 23):
    d.set(7, 1, z, log("spruce_log", "x")), d.set(6, 1, z, log("spruce_log", "x"))
d.box(5, 1, 17, 5, 1, 18, slab("smooth_quartz")), d.set(5, 1, 20, "stonecutter[facing=west]")
d.set(3, 1, 15, "barrel[facing=up]"), d.set(4, 1, 14, "anvil[facing=east]"), d.set(3, 1, 14, "smithing_table"), d.set(3, 2, 14, "flower_pot")
# The generator, and the switch that starts it
d.box(4, 1, 25, 6, 2, 26, BLUE), d.set(5, 3, 25, GREY), d.set(5, 3, 26, GREY), d.box(5, 4, 26, 5, 8, 26, "polished_basalt[axis=y]")
d.box(5, 9, 26, 5, 14, 26, "polished_basalt[axis=y]")
d.set(3, 1, 25, log("polished_basalt", "x")), d.set(3, 1, 26, log("polished_basalt", "x"))
d.set(7, 1, 26, WHITE), d.set(7, 1, 25, WHITE), d.set(7, 2, 25, BARS), d.set(7, 2, 26, BARS)
d.set(10, 1, 25, WHITE), d.set(10, 2, 25, LAMP), d.set(10, 1, 24, WHITE), d.set(10, 2, 24, WHITE), d.set(10, 3, 24, LAMP), d.set(10, 3, 25, LAMP)
d.set(9, 2, 24, "lever[face=wall,facing=west]")
d.box(9, 0, 23, 9, 0, 26, BLUE)
d.mark(9, 2, 24, "switch", number=0)
d.loot(10, 1, 27, "warehouse", "west")

# ------------------------------------------------------------------------------------------------ workshop, x 5-10, z 29-34

opening(11, 32, 11, 32)
d.box(5, 1, 34, 9, 1, 34, "birch_planks")
d.set(5, 2, 34, "flower_pot"), d.set(7, 2, 34, "lever[face=floor,facing=east]"), d.set(8, 2, 34, "stone_button[face=floor,facing=north]")
d.box(5, 3, 34, 9, 4, 34, "stripped_birch_log[axis=x]")
for x in (5, 6, 8, 9):
    d.set(x, 3, 33, "tripwire_hook[facing=north]")
d.set(5, 1, 30, "crafting_table"), d.set(5, 1, 31, "grindstone[face=floor,facing=east]"), d.set(5, 1, 32, "stonecutter[facing=east]")
d.loot(10, 1, 34, "tools", "north"), d.set(10, 1, 30, "barrel[facing=west]"), d.set(10, 2, 30, "barrel[facing=west]"), d.set(5, 1, 29, "barrel[facing=up]")
d.set(8, top(8, 31) - 1, 31, LAMP)

# ------------------------------------------------------------------------------------------------ corridors

for x, z in ((18, 15), (30, 15), (13, 24), (35, 20), (35, 28), (18, 33), (30, 33), (13, 31)):
    d.set(x, top(x, z) - 1, z, LAMP)
d.box(12, 1, 20, 12, 1, 22, slab("birch")), d.box(36, 1, 26, 36, 1, 28, slab("birch"))
d.set(12, 1, 34, "barrel[facing=up]")
d.set(12, 2, 34, "potted_fern"), d.set(36, 1, 34, "barrel[facing=up]")
rug(13, 15, 35, 15, "light_gray_carpet"), rug(13, 33, 35, 33, "light_gray_carpet"), rug(13, 16, 13, 32, "light_gray_carpet"), rug(35, 16, 35, 32, "light_gray_carpet")

# ------------------------------------------------------------------------------------------------ the courtyard

for x in range(16, 33):
    for z in range(18, 31):
        d.set(x, 0, z, "paving_2" if x in (16, 32) or z in (18, 30) else "grass")
for z, side in ((17, "south"), (31, "north")):
    opening(24, z, 24, z, 2), d.door(24, 1, z, side)
d.box(24, 0, 18, 24, 0, 30, "paving")
d.cylinder(24, 0, 24, 4.4, 0, "paving"), d.cylinder(24, 0, 24, 3.2, 0, "smooth_sandstone"), d.cylinder(24, 0, 24, 1.1, 0, "paving_2")
# The sundial: its blade leans towards the north, and a stone stands for every hour
d.set(24, 1, 24, stairs("smooth_quartz", "north")), d.set(24, 1, 23, "smooth_quartz"), d.set(24, 2, 23, stairs("smooth_quartz", "north")), d.set(24, 1, 22, "smooth_quartz")
d.set(24, 2, 22, "smooth_quartz"), d.set(24, 3, 22, stairs("smooth_quartz", "north"))
d.blocks.pop((24, 1, 25), None)
for i in range(13):
    a = math.radians(180 + 15 * i)
    x, z = round(24 + 4.4 * math.cos(a)), round(24 + 4.4 * math.sin(a))
    if x != 24:
        d.set(x, 1, z, slab("trim") if i % 3 else "trim")
d.tree(18, 1, 20, 5, 2.2, leaves="birch_leaves", trunk="birch_log[axis=y]"), d.tree(30, 1, 28, 6, 2.3, leaves="birch_leaves", trunk="birch_log[axis=y]")
d.box(17, 1, 27, 17, 1, 28, slab("wood")), d.box(31, 1, 20, 31, 1, 22, slab("wood"))
d.box(28, 0, 19, 30, 0, 20, "water"), d.set(30, 0, 20, "moss_block"), d.set(28, 0, 19, "mossy_cobblestone")
for x in range(17, 32):
    for z in range(19, 30):
        if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and rnd.random() < .3:
            d.set(x, 1, z, rnd.choice(["short_grass", "short_grass", "fern", "oxeye_daisy", "cornflower"]))

# ------------------------------------------------------------------------------------------------ around the house

for x, z, h in ((2, 46, 5), (10, 47, 6), (46, 46, 5), (38, 47, 5), (47, 24, 6), (2, 3, 5), (11, 1, 6), (47, 15, 5)):
    d.tree(x, 1, z, h, 2.1, leaves="birch_leaves", trunk="birch_log[axis=y]")
d.box(31, 1, 46, 36, 1, 46, "wood_leaves[persistent=true]"), d.box(12, 1, 46, 17, 1, 46, "wood_leaves[persistent=true]")
# A lamp on either side of the way in
for x in (19, 29):
    d.set(x, 1, 48, WHITE), d.set(x, 2, 48, LAMP)
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and not within(x, z, COURT) and rnd.random() < .12:
            d.set(x, 1, z, rnd.choice(["short_grass"] * 4 + ["oxeye_daisy"]))
d.mark(24, 1, 0, "path", "north")
d.mark(0, 1, 20, "path", "west")
d.save()
