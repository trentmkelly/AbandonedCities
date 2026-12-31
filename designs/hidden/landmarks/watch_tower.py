"""From here somebody watched the shafts that lead up to the surface, and never once looked down.

  14  a basket under the rock. The only way up is inside the bundle of tubes, behind two loose plates
   6  the deck, with a telescope that points at the roof of the world
   0  the watch room: a lamp for every shaft, a horn for every shaft
  -6  bunks and a stove
 -11  a place for one, with a floor of glass. So they did look down, after all
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from hung import *
from kit import slab
from sculpt import limb, path, union

d = tower("watch_tower", "Watch tower")
R = d.random

# ---------------------------------------------------------------- the body, like a spinning top

BODY = [(-12, 2.6), (-11, 3.5), (-8, 4.8), (-5, 5.3), (0, 5.6), (3, 5.7), (4.5, 6.3), (6, 7.3), (7, 7.45), (8, 7.45)]
radius = lambda y: float(np.interp(y, [h for h, _ in BODY], [r for _, r in BODY]))
heights = [-12, -11, -8, -5, 0, 3, 4.5, 6]
ribs = []
for k in range(8):
    turn = (k + .5) / 8 * 2 * math.pi
    ribs.append(path([(M + (radius(h) / .955) * math.sin(turn), h, M + (radius(h) / .955) * math.cos(turn)) for h in heights], [.62] * len(heights)))
carve(d, [(octagon(BODY), "wall"), (union(*ribs), "trim")], -12, 6, only_full=("wall",))
carve(d, [(octagon([(5.2, 6.9), (6, 7.4), (8, 7.4)]), "trim")], 5, 6)


carve(d, [(octagon([(-1.6, 5.7), (-.8, 6.3), (1, 6.3)]), "trim")], -2, 0)
carve(d, [(octagon([(-7.4, 5.2), (-6.6, 5.8), (-5, 5.8)]), "trim")], -8, -6)


def room(low, high, thick=1.3):
    for y in range(low, high + 1):
        for x, z in eight(min(radius(y), radius(y + 1)) - thick):
            void(d, x, y, z)


room(1, 5), room(-5, -1), room(-10, -7)
for x, z in eight(6.0):
    d.set(x, 6, z, "paving" if (x + z) % 4 else "paving_2")
for x, z in eight(radius(0) - 1.2):
    d.set(x, 0, z, "floor")
for x, z in eight(radius(-6) - 1.2):
    d.set(x, -6, z, "floor")
for x, z in rim(eight(7.4)):
    d.set(x, 7, z, "trim_wall")

# ---------------------------------------------------------------- tubes from every shaft, and the hollow between them

COPPERS = ("waxed_copper_block", "waxed_weathered_copper", "waxed_exposed_copper", "waxed_oxidized_copper")
ring = square_ring(1)
for i, (x, z) in enumerate(ring):
    side = outward(x, z) if x == C or z == C else ("east" if x > C else "west") if i % 4 == 1 else ("south" if z > C else "north")
    a, b = SIDES[side]
    bend, far = (17, 19, 18, 20)[i % 4] + (i // 4 == 1), (3, 5, 4, 3, 5, 3, 5, 4)[i]
    d.box(x, 7, z, x, bend, z, COPPERS[i % 4])
    d.box(x, bend, z, x + a * far, bend, z + b * far, COPPERS[i % 4])
    d.box(x + a * far, bend, z + b * far, x + a * far, 22, z + b * far, COPPERS[i % 4])
    if bend - 1 > 16:
        d.set(x + a * far, bend - 1, z + b * far, "waxed_copper_grate")
for y in (9, 13):                                                  # Straps
    for x, z in cells(2.3, 1.5):
        d.set(x, y, z, stairs("trim", opposite(outward(x, z)), top=True))
d.box(C, 18, C, C, 22, C, "trim")
d.box(C, 7, C, C, 15, C, "ladder[facing=south]")
for y in (7, 8):                                                   # Two loose plates
    d.set(C, y, C + 1, "waxed_copper_trapdoor[facing=south,half=bottom,open=true]")

# The basket
for x, z in cells(3.7, 1.5):
    d.set(x, 14, z, "wood")
for x, z in rim(cells(3.7)):
    d.set(x, 15, z, "wood_fence")
    d.set(x, 13, z, stairs("wood", opposite(outward(x, z)), top=True))
for y in (15, 16):
    void(d, C, y, C - 1)
void(d, C, 16, C)
d.set(C, 14, C - 1, "wood")

# ---------------------------------------------------------------- the telescope

carve(d, [(limb((10.4, 8.2, 10.6), (11.4, 11.6, 11.4), .95, 1.2), "waxed_exposed_cut_copper"), (limb((11.4, 11.6, 11.4), (13.1, 17.6, 12.8), 1.25, 1.55), "waxed_exposed_cut_copper"),
          (limb((13.0, 17.2, 12.7), (13.2, 18.1, 12.9), 1.75), "waxed_cut_copper"), (limb((11.3, 11.2, 11.3), (11.5, 11.9, 11.5), 1.6), "waxed_cut_copper"),
          (limb((13.3, 18.4, 13.0), (13.3, 18.9, 13.0), 1.2), "yellow_stained_glass")], 7, 20, keep=True, only_full=("yellow_stained_glass",))
for x, z in ((12, 9), (9, 12)):
    d.box(x, 7, z, x, 10, z, "trim_wall") if empty(d, x, 7, z) else None

# ---------------------------------------------------------------- the porch, and stairs along the walls

d.box(5, 0, 12, 9, 0, 14, "trim"), d.box(6, 0, 11, 8, 0, 14, "paving")
for x in (6, 7, 8):
    for y in (1, 2, 3):
        for z in (12, 13):
            void(d, x, y, z)
    d.set(x, 3, 12, stairs("trim", "north", top=True) if x == 7 else "trim")
for x in (5, 9):
    d.box(x, 1, 13, x, 1, 14, "trim_wall"), d.box(x, 1, 13, x, 5, 13, "trim_wall")
    for z in (13, 14):
        d.set(x, -1, z, stairs("trim", "north", top=True))
    d.set(x, 5, 14, "lantern[hanging=true]")
climb(d, [(11, 9), (11, 8), (11, 7), (11, 6), (11, 5), (10, 5)], 1)
climb(d, [(4, z) for z in range(9, 3, -1)], -5)
for x, z in ((12, 5), (12, 6), (12, 7), (10, 6), (10, 7)):
    put(d, [(x, 7, z, "wood_fence")]) if x == 10 else None
for x, z in ((5, 4), (5, 5), (5, 6), (3, 6)):
    put(d, [(x, 1, z, "wood_fence")]) if x == 5 and z > 4 else None

# Windows: two big ones that look down, small ones for the sleepers
for turn in (.25, .75):
    window(d, turn, 2.5, 5.4, 2.3, "orange_stained_glass", "trim", depth=1.5, band=.3)
for turn in (0, .125, .375, .5, .625, .875):
    window(d, turn, -3, 5, .5, "yellow_stained_glass", None, depth=1.6)

# The place at the very bottom, with claws around it that carry lamps
for x, z in cells(2.3):
    d.set(x, -11, z, "white_stained_glass" if math.hypot(x - C, z - C) < 1.5 else "trim")
    void(d, x, -12, z)
for turn in range(4):
    a, b = ((2, 0), (0, 2), (-2, 0), (0, -2))[turn]
    d.set(C + a, -12, C + b, "trim"), d.set(C + a, -13, C + b, "roof"), d.set(C + a // 2, -14, C + b // 2, LAMP), d.set(C + a, -14, C + b, stairs("roof", outward(C - a, C - b), top=True))
for k in range(8):
    window(d, k / 8, -9, 4, .6, "yellow_stained_glass", None, depth=1.5)
d.box(C, -10, 9, C, -6, 9, "ladder[facing=north]")

# ---------------------------------------------------------------- the watch room

lit = {(5, 4), (6, 2), (8, 3), (9, 4), (7, 4), (9, 2)}
for x in range(5, 10):
    for y in (2, 3, 4):
        d.set(x, y, 2, LAMP if (x, y) in lit else "waxed_copper_bulb[lit=false]")
    d.set(x, 1, 3, stairs("waxed_cut_copper", "north"))
for x, z in cells(2.3, 1.6):                                       # Something round was cut out of this floor
    d.set(x, 0, z, "tuff" if (x + 2 * z) % 3 else "cobbled_deepslate")
for x, z in ((7, 5), (7, 9), (5, 7), (9, 7), (7, 7)):
    d.set(x, 0, z, "tuff")
for i, (x, z) in enumerate(ring):                                  # The tubes come through the ceiling, each with its horn
    h = 3 if i % 2 else 4
    for y in range(h + 1, 6):
        d.set(x, y, z, "waxed_lightning_rod[facing=up]")
    d.set(x, h, z, "bell[attachment=ceiling,facing=north]")
put(d, [(7, 1, 7, "cartography_table"), (7, 1, 4, stairs("wood", "south")), (9, 1, 4, stairs("wood", "east")), (5, 1, 7, "wood_fence"), (4, 1, 8, "wood_fence"), (5, 1, 8, "wood_fence"),
        (3, 1, 9, "bookshelf"), (3, 2, 9, "bookshelf"), (4, 1, 10, "barrel[facing=up]"), (4, 2, 10, "candle[candles=3,lit=true]"), (10, 1, 10, "lectern[facing=west,has_book=true]"),
        (9, 1, 11, "decorated_pot"), (5, 1, 11, "decorated_pot"), (3, 1, 5, "brown_carpet"), (3, 1, 6, "brown_carpet"), (3, 1, 7, "brown_carpet"), (4, 1, 4, "brown_carpet"), (5, 1, 4, "brown_carpet")])
d.loot(3, 1, 8, "records", "east")
d.life(9, 1, 9, "copper_golem")
for x, z in ((4, 6), (10, 8), (7, 10)):
    d.set(x, 6, z, LAMP) if z != 6 else None

# ---------------------------------------------------------------- the deck

for x, z, side in ((2, 5, "west"), (2, 6, "west"), (1, 8, "west"), (1, 9, "west"), (6, 1, "north"), (7, 1, "north"), (8, 1, "north")):
    put(d, [(x, 7, z, stairs("wood", side))])
put(d, [(9, 7, 9, stairs("wood", "north")), (8, 7, 11, slab("wood", top=True)), (8, 8, 11, "candle[candles=2,lit=true]"), (7, 7, 11, "lectern[facing=north,has_book=true]"),
        (3, 7, 3, "azalea"), (11, 7, 3, "flowering_azalea"), (3, 7, 11, "flowering_azalea"), (10, 7, 4, "wood_fence"), (11, 7, 4, "wood_fence"), (10, 7, 8, "wood_fence"), (4, 7, 2, "decorated_pot")])
for x, z in ((3, 3), (11, 3), (3, 11)):
    d.set(x, 6, z, "moss_block")
gate = lambda x, z: z > 11 and 4 < x < 10
drape(d, rim(eight(7.4)), 4, 6, .4, 10, gate)
drape(d, rim(eight(5.7)), -8, -6, .22, 5)
glow(d, 3, 6, 6.3, 8, 1 / 16)

# ---------------------------------------------------------------- bunks, a stove, and a game that is not over

for y, colour in ((-5, "brown"), (-3, "orange")):
    d.bed(11, y, 8, "north", colour)
d.set(11, -4, 7, slab("wood", top=True)), d.set(11, -4, 8, slab("wood", top=True))
put(d, [(11, -5, 6, "barrel[facing=up]"), (11, -4, 6, "candle[candles=1,lit=true]"), (7, -5, 3, "furnace[facing=south,lit=true]"), (6, -5, 3, "wood_log[axis=x]"), (6, -4, 3, "wood_log[axis=x]"),
        (8, -5, 3, "water_cauldron[level=3]"), (7, -4, 3, "waxed_lightning_rod[facing=up]"), (7, -3, 3, "waxed_lightning_rod[facing=up]"), (7, -2, 3, "waxed_lightning_rod[facing=up]"),
        (8, -5, 6, slab("wood", top=True)), (8, -4, 6, "light_weighted_pressure_plate"), (7, -5, 6, slab("wood", top=True)), (7, -4, 6, "candle[candles=3,lit=true]"),
        (6, -5, 6, stairs("wood", "west")), (9, -5, 6, stairs("wood", "north")), (3, -5, 7, "barrel[facing=east]"), (3, -5, 6, "decorated_pot"), (3, -5, 8, "barrel[facing=up]"),
        (9, -5, 10, "bookshelf"), (5, -5, 10, "loom[facing=north]"), (9, -1, 8, "lantern[hanging=true]"), (6, -1, 9, "lantern[hanging=true]"), (7, -5, 7, "orange_carpet"), (8, -5, 7, "orange_carpet"), (6, -5, 7, "orange_carpet")])
d.loot(9, -5, 4, "home", "south")

# The place for one
put(d, [(5, -10, 7, stairs("wood", "west")), (6, -10, 6, "yellow_carpet"), (6, -10, 7, "yellow_carpet"), (7, -10, 5, "potted_flowering_azalea_bush"), (9, -10, 7, "candle[candles=2,lit=true]"), (8, -10, 5, "decorated_pot")])

# The basket
d.loot(5, 15, 5, "vault", "south")
put(d, [(9, 15, 9, "yellow_carpet"), (9, 15, 8, "yellow_carpet"), (9, 15, 5, "barrel[facing=up]"), (9, 16, 5, "lantern"), (7, 13, 4, None) if False else (5, 15, 9, "decorated_pot")])
finish(d, -11)
