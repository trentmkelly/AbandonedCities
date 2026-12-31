"""The people who opened and closed the shutters of the sun lived here, among the spare ones.

  11  a loft with the levers
   6  bunks, a table, and a carpet that does not lie quite straight
   0  the workshop: blades in a rack, gears, a bench
  -8  a walkway between the blades that hang outside. One of them is half polished
 -12  the very bottom, inside the closed leaves
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from hung import *
from kit import slab
from sculpt import path, union

d = tower("shutter_works", "Shutter works")
R = d.random
OLD, CUT, NEW = "waxed_oxidized_copper", "waxed_cut_copper", "waxed_copper_block"

# ---------------------------------------------------------------- the bell

BODY = [(-2, 5.6), (-1, 6.8), (0, 7.4), (2, 7.35), (5, 6.9), (7, 6.4), (9, 5.8), (11, 5.1), (13, 4.2), (15, 3.0), (17, 2.1), (19, 1.6), (21, 1.7), (23, 2.6)]
radius = lambda y: float(np.interp(y, [h for h, _ in BODY], [r for _, r in BODY]))
RIB = [0, 2, 5, 6]
turns = [(k + .5) / 8 * 2 * math.pi for k in range(8)]
ribs = union(*(path([(M + (radius(h) + .05) * math.sin(t), h, M + (radius(h) + .05) * math.cos(t)) for h in RIB], [.55] * len(RIB)) for t in turns))
carve(d, [(lathe(BODY), "wall"), (lathe([(h, r) for h, r in BODY if h >= 13]), "trim"), (ribs, "trim")], -2, 22, only_full=("wall",))
carve(d, [(lathe([(-2, 5.7), (-1, 6.9), (0, 7.45), (1, 7.45)]), "trim")], -2, 0)
for y in (6, 11):
    for x, z in rim(cells(radius(y + .5))):
        d.set(x, y, z, "roof")


def room(low, high):
    for y in range(low, high + 1):
        for x, z in cells(min(radius(y), radius(y + 1)) - 1.3):
            void(d, x, y, z)


room(1, 5), room(7, 10), room(12, 14)
for y, block in ((0, "paving"), (6, "floor"), (11, "wood")):
    for x, z in cells(radius(y) - 1.3):
        d.set(x, y, z, block)
d.box(C, -12, C, C, 15, C, "waxed_copper_block")                    # The shaft that turned everything

# ---------------------------------------------------------------- the blades

SHAPE = [(-14, 2.6), (-13, 3.2), (-11, 4.9), (-8.5, 6.2), (-6, 6.9), (-3, 6.7), (-1, 6.2)]
WIDE = [(-14, .4), (-13, .9), (-11, 1.9), (-8, 2.7), (-5, 2.9), (-3, 2.4), (-2, 1.2)]
at = lambda table, y: float(np.interp(y, [h for h, _ in table], [r for _, r in table]))
COLOURS = [None, ("waxed_oxidized_cut_copper", OLD), ("waxed_weathered_cut_copper", "waxed_weathered_copper"), ("waxed_oxidized_cut_copper", OLD), ("waxed_weathered_cut_copper", "waxed_weathered_copper")]
SLOT = [.09 + k / 6 for k in range(6)]
for y in range(-13, -2):
    for x, z in cells(7.4):
        far, turn = math.hypot(x - C, z - C), math.atan2(x - C, z - C) / 2 / math.pi % 1
        inner, outer = sorted((at(SHAPE, y), at(SHAPE, y + 1)))
        if not inner - .45 < far <= outer + .4:
            continue
        for k, slot in enumerate(SLOT[:5]):                         # The sixth is up in the workshop
            off = ((turn - slot + .5) % 1 - .5) * 2 * math.pi * far
            if abs(off) <= at(WIDE, y + .5):
                if COLOURS[k] is None:                             # The half that shines, and the half that does not
                    d.set(x, y, z, NEW if off < 0 else OLD)
                else:
                    d.set(x, y, z, COLOURS[k][1] if abs(off) < .8 else COLOURS[k][0])
for slot in SLOT:                                                  # What they hang on
    x, z = spot(6.2, slot)
    d.set(x, -2, z, CUT)

# The walkway between them, and the nest below it
for x, z in cells(3.7):
    d.set(x, -8, z, "waxed_copper_grate")
for x, z in rim(cells(3.7)):
    d.set(x, -7, z, "wood_fence")
for a, b in ((-3, 0), (3, 0), (0, -3)):
    d.box(C + a, -7, C + b, C + a, -3, C + b, CHAIN)
for x, z in ((8, 11), (9, 11), (8, 12), (9, 12), (9, 13), (10, 12)):   # Boards out to the one they were working on
    if empty(d, x, -8, z):
        d.set(x, -8, z, slab("wood", top=True))
void(d, 8, -7, 10), void(d, 9, -7, 10), void(d, 9, -7, 9) if False else None
disc(d, -12, 2.3, "wood"), disc(d, -13, 1.5, LAMP), disc(d, -14, 1.1, "ochre_froglight")

# ---------------------------------------------------------------- doors, ladders, windows

for x in (6, 7, 8):
    for y in (1, 2, 3):
        for z in (12, 13, 14):
            void(d, x, y, z)
    d.set(x, 0, 14, "paving"), d.set(x, 0, 13, "paving")
    d.set(x, 4, 13, "trim"), d.set(x, 4, 14, "trim") if x == 7 else d.set(x, 4, 14, stairs("trim", "east" if x == 6 else "west"))
for x in (5, 9):
    d.box(x, 1, 13, x, 3, 13, "trim")
    d.box(x, 1, 14, x, 3, 14, "trim")
for x, s in ((6, "west"), (8, "east")):
    d.set(x, 3, 13, stairs("trim", s, top=True))
climb(d, round_path(4.9, .84, .5)[:6], 1)
void(d, C, 0, 8)
d.box(C, -11, 8, C, 0, 8, "ladder[facing=south]")
d.box(C, 7, 6, C, 11, 6, "ladder[facing=north]")
for turn, y, wide in ((.25, 3, 1.5), (.75, 3, 1.5), (0, 9, 1.5), (.5, 9, 1.5), (.75, 9, 1.5)):
    window(d, turn, y, radius(y) - .5, wide, "orange_stained_glass", CUT, depth=1.2)

# ---------------------------------------------------------------- the big wheel outside

for y in range(5, 17):
    for z in range(1, 14):
        far, angle = math.hypot(y - 10.5, z - C), math.atan2(y - 10.5, z - C) / 2 / math.pi % 1
        spoke = min(abs(y - 10.5), abs(z - C)) < .6 or abs(abs(y - 10.5) - abs(z - C)) < .6
        if 2.7 < far <= 3.7 or far <= 1.1 or far < 3 and spoke and (abs(z - C) < .6 or abs(y - 10.5) < .6):
            d.set(13, y, z, "waxed_oxidized_cut_copper" if far > 2.7 else OLD)
        elif 3.7 < far <= 4.75 and abs((angle * 10) % 1 - .5) < .2:
            d.set(13, y, z, OLD)
d.box(8, 10, C, 14, 10, C, "waxed_copper_block"), d.box(12, 11, C, 14, 11, C, CUT)
# ---------------------------------------------------------------- the workshop


def blade(x, y, z, colours, tall=4):
    """A spare one, on two chains."""
    for h in range(tall):
        half = 1 if h in (0, tall - 1) else 2
        for a in range(-half, half + 1):
            d.set(x + a, y + h, z, colours[0] if abs(a) == half else colours[1])
    for a in (-1, 1):
        d.set(x + a, y + tall, z, CHAIN)


blade(7, 1, 2, ("waxed_weathered_cut_copper", "waxed_weathered_copper"))
blade(8, 1, 4, (CUT, NEW))
for x, z in cells(2.9, 1.2):                                       # A gear around the shaft, under the ceiling
    far = math.hypot(x - C, z - C)
    if empty(d, x, 5, z) and (far > 1.9 or x == C or z == C) and (far < 2.4 or (x + z) % 2):
        d.set(x, 5, z, CUT if far > 1.9 else NEW)
void(d, C, 5, 8)
put(d, [(12, 1, 6, slab("wood", top=True)), (12, 1, 7, slab("wood", top=True)), (12, 1, 8, slab("wood", top=True)), (12, 2, 6, "candle[candles=2,lit=true]"), (12, 2, 8, "lever[face=floor,facing=east]"), (12, 2, 7, "potted_torchflower"),
        (12, 1, 9, "smithing_table"), (12, 1, 5, "stonecutter[facing=west]"), (11, 1, 10, "blast_furnace[facing=west,lit=true]"), (11, 2, 10, "waxed_lightning_rod[facing=up]"), (11, 3, 10, "waxed_lightning_rod[facing=up]"),
        (11, 4, 10, "waxed_lightning_rod[facing=up]"), (11, 5, 10, "waxed_lightning_rod[facing=up]"), (10, 1, 11, "water_cauldron[level=3]"), (10, 1, 8, "grindstone[face=floor,facing=north]"), (4, 1, 11, "barrel[facing=up]"), (3, 1, 11, "barrel[facing=north]"),
        (4, 2, 11, "barrel[facing=up]"), (3, 1, 4, "decorated_pot"), (4, 1, 3, "yellow_wool"), (4, 2, 3, "orange_carpet"), (6, 1, 7, "wood_fence"), (8, 1, 8, "wood_fence"), (6, 1, 8, "wood_fence")])
d.loot(7, 1, 3, "workshop", "west")
d.life(9, 1, 6, "copper_golem")
for x, z in ((4, 8), (10, 6)):
    d.set(x, 6, z, LAMP)

# ---------------------------------------------------------------- where they lived

d.box(11, 7, 7, 11, 8, 7, "air") if False else None
d.bed(11, 7, 7, "north", "orange"), d.bed(11, 7, 8, "south", "brown"), d.bed(9, 7, 10, "east", "yellow")
put(d, [(10, 7, 4, "barrel[facing=up]"), (10, 8, 4, "candle[candles=2,lit=true]"), (3, 7, 7, "smoker[facing=east,lit=true]"), (3, 7, 8, "water_cauldron[level=2]"), (3, 7, 9, "barrel[facing=up]"), (3, 8, 9, "decorated_pot"),
        (6, 7, 11, stairs("wood", "west")), (7, 7, 11, slab("wood", top=True)), (8, 7, 11, stairs("wood", "east")), (7, 8, 11, "cake[bites=4]"), (8, 7, 3, "bookshelf"), (8, 8, 3, "potted_azalea_bush"),
        (5, 10, 8, "lantern[hanging=true]"), (9, 10, 9, "lantern[hanging=true]"), (9, 7, 4, "jukebox")])
d.loot(4, 7, 10, "home", "east")
for x, z in cells(3.3, .5):                                        # Under the carpet the floor is of metal
    far = math.hypot(x - C, z - C)
    if d.get(x, 6, z) == "floor":
        d.set(x, 6, z, "waxed_chiseled_copper" if far < 1.5 else "polished_deepslate" if far < 2 else NEW if far < 2.9 else "floor")
        if empty(d, x, 7, z) and not (x > 8 and z > 7) and (x, z) != (C, 6):
            d.set(x, 7, z, "orange_carpet" if far < 1.5 else "brown_carpet" if far < 2.9 else "yellow_carpet")
put(d, [(10, 7, 8, "brown_wool")])

# ---------------------------------------------------------------- the levers, with a window towards the sun

for y, xs in ((13, (6, 7, 8)), (14, (7,))):
    for x in xs:
        for z in (3, 4):
            if not empty(d, x, y, z):
                d.set(x, y, z, "yellow_stained_glass")
for x in range(5, 10):
    d.set(x, 12, 5, stairs("waxed_cut_copper", "north"))
    if x % 2:
        void(d, x, 13, 5), d.set(x, 13, 5, "lever[face=floor,facing=north,powered=%s]" % ("true" if x == 7 else "false"))
put(d, [(5, 12, 9, "decorated_pot"), (7, 12, 9, stairs("wood", "south")), (8, 12, 9, "lectern[facing=north,has_book=true]"), (9, 12, 8, LAMP)])

# ---------------------------------------------------------------- between the blades

d.life(9, -7, 6, "copper_golem")
put(d, [(9, -7, 11, "water_cauldron[level=2]"), (5, -7, 5, "yellow_wool"), (5, -7, 6, "barrel[facing=up]"), (5, -6, 6, "orange_carpet")])
d.loot(6, -11, 7, "vault", "west")
put(d, [(8, -11, 7, "yellow_carpet"), (8, -11, 6, "orange_carpet"), (7, -11, 6, "yellow_carpet"), (6, -11, 6, "candle[candles=3,lit=true]"), (8, -11, 8, "potted_fern")])

gate = lambda x, z: z > 11 and 3 < x < 11
drape(d, rim(cells(7.4)), -2, 0, .35, 5, gate)
glow(d, -2, -1, 4.6, 6, .0), glow(d, -2, 0, 6.5, 6, 1 / 6)
finish(d, 0, 6, 11, -8, -12)
