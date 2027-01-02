"""The pump house that drew the river into the station. Six piers, five mouths, five vaults: what stands in the water goes on over the roof.

  River    racks between the piers, the rake machine on its rails, a fishing chair at the end of a pier. In the first mouth two bars are missing
  Hall     two great pumps; the third hangs on the crane above its open well
  Below    the pump pit with the flooded well, where the swimmer comes up; divers' room, tackle room, and the tunnel to the station
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, log, slab, stairs
from power_small_kit import (BARS, BLACK, BLUE, GLASS, GRATING, GREY, LAMP, PALE, STEEL, WHITE, chain, checker, disc, face, lamp_post, locker, sign, trap, tube,
                             window)

d = Design("power_intake", "Cooling water intake", size=37, world="site", entrance=15, sea=14)
rnd = d.random
RIBS = [3, 9, 15, 21, 27, 33]
BAYS = [6, 12, 18, 24, 30]
PIT, PUMPS, PZ = 8, (17, 26), 23                            # the open well, the pumps, and their common middle line
BED, LOW = -14, -9                                          # floors of the river mouths and of the pump pit
RAIL = "rail[shape=east_west]"

# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 14, 36, 0, 36, "paving")
d.box(0, 0, 31, 36, 0, 36, checker("paving", "paving_2", 3))
d.box(0, 0, 17, 1, 0, 34, "grass")
d.box(35, 0, 17, 36, 0, 29, "grass")
d.box(0, BED, 14, 36, 0, 14, "foundation")                  # the quay wall
d.box(0, 0, 14, 36, 0, 14, "trim")

# ------------------------------------------------------------------------------------------------ Piers, racks and deck

d.box(2, BED, 3, 34, BED, 13, GREY)
for p in RIBS:
    concrete = lambda x, y, z: GREY if y in (-1, 0) else "trim" if y == 3 else PALE
    d.box(p - 1, BED, 4, p + 1, 3, 13, concrete)
    d.box(p, BED, 2, p, 3, 3, concrete)
    d.set(p - 1, 3, 3, slab("trim", True)), d.set(p + 1, 3, 3, slab("trim", True))
    for y in range(BED, 2, 5):                              # iron shoes against the ice
        d.box(p, y, 1, p, y + 1, 1, STEEL) if y < 0 else None
d.box(2, 1, 13, 34, 2, 13, PALE)
for b in BAYS:
    d.box(b - 1, BED + 1, 6, b + 1, 2, 6, lambda x, y, z: STEEL if y in (-10, -6, -2) else BARS)
    d.box(b - 1, 3, 6, b + 1, 3, 13, lambda x, y, z: GRATING if 8 <= z <= 11 else "trim" if z in (6, 13) else PALE)
for p in RIBS[1:-1]:                                        # openings in the piers, so that the mouths share their water
    d.clear(p - 1, -6, 9, p + 1, -5, 10)
d.clear(6, -12, 6, 6, -11, 6)                               # two bars are missing
d.set(5, -13, 8, chain("z")), d.set(7, -13, 9, chain("x"))  # and lie behind the rack
d.box(2, 4, 7, 34, 4, 7, RAIL), d.box(2, 4, 12, 34, 4, 12, RAIL)
d.box(2, 4, 6, 34, 4, 6, BARS), d.box(2, 4, 13, 34, 4, 13, BARS)
for x in (2, 34):
    d.set(x, 4, 7, STEEL), d.set(x, 4, 12, STEEL)           # buffers
    d.box(x, 4, 8, x, 4, 11, BARS)

# steps from the quay, on both sides, and lamps along the deck
for x, side, step in ((34, "west", -1), (2, "east", 1)):
    for i in range(3):
        d.set(x + step * i, 1 + i, 14, stairs("trim", side))
        d.box(x + step * i, 1, 14, x + step * i, i, 14, "foundation") if i else None
    d.box(x + step * 3, 1, 14, x + step * 4, 2, 14, "foundation"), d.box(x + step * 3, 3, 14, x + step * 4, 3, 14, "trim")
    d.clear(x + step * 3, 4, 13, x + step * 4, 4, 13)
    d.set(x + step * 5, 1, 14, BARS)
for p in (9, 15, 27, 33):
    d.set(p, 4, 6, STEEL), d.box(p, 5, 6, p, 7, 6, "andesite_wall"), d.set(p, 8, 6, LAMP), d.set(p, 9, 6, slab("smooth_stone"))

# the fishing place, on the nose of the first pier
d.box(2, 3, 0, 4, 3, 5, "wood")
d.clear(3, 4, 6, 3, 4, 6)
for z in range(1, 6):
    d.set(2, 4, z, "wood_fence"), d.set(4, 4, z, "wood_fence")
d.set(2, 4, 0, "wood_fence"), d.set(4, 4, 0, "wood_fence")
d.set(3, 4, 2, stairs("wood", "south"))
d.set(2, 4, 2, "barrel[facing=up]"), d.set(2, 5, 2, "flower_pot"), d.set(4, 4, 3, "water_cauldron[level=2]")
d.set(4, 5, 0, "wood_fence"), d.set(4, 6, 0, slab("wood")), d.set(3, 6, 0, slab("wood"))
d.box(1, 3, 4, 1, 3, 4, "wood"), d.box(1, -4, 4, 1, 2, 4, chain())        # the eel trap
d.box(0, -7, 3, 2, -5, 5, None)
for x, z in ((0, 3), (1, 3), (0, 5), (1, 5), (0, 4)):
    d.set(x, -6, z, BARS)
d.set(1, -5, 4, slab("wood")), d.set(1, -7, 4, slab("wood", True)), d.loot(1, -6, 4, "kitchen", "north")

# a diver's line leads down to the gap
d.set(6, 1, 4, WHITE), d.set(6, 0, 4, BLUE), d.box(6, -12, 4, 6, -1, 4, chain()), d.set(6, -13, 4, STEEL)

# what the river brought
for x, y, z, axis in ((11, 0, 5, "x"), (12, 0, 5, "x"), (12, 0, 4, "z"), (13, 0, 3, "x"), (14, 0, 1, "x"), (13, 0, 1, "x"), (12, 0, 1, "x"), (18, 0, 5, "x"), (17, 0, 5, "x"),
                      (18, 0, 4, "x"), (29, 0, 5, "x"), (30, 0, 5, "z"), (30, 0, 4, "z"), (31, 0, 2, "x"), (30, 0, 2, "x"), (11, -1, 5, "z"), (18, -1, 5, "x")):
    d.set(x, y, z, log("wood_log", axis))
for x, z in ((13, 5), (13, 4), (19, 5), (19, 4), (31, 5), (31, 4), (11, 4)):
    d.set(x, 0, z, "wood_leaves[persistent=true]")

# ------------------------------------------------------------------------------------------------ The rake machine

for z in (7, 12):
    for x in (22, 26):
        d.set(x, 4, z, BLACK), d.box(x, 5, z, x, 9, z, BLUE)
    d.box(22, 9, z, 26, 9, z, WHITE)
    d.set(23, 8, z, stairs("quartz", "west", True)), d.set(25, 8, z, stairs("quartz", "east", True))
for x in (22, 26):
    d.box(x, 9, 8, x, 9, 11, WHITE), d.box(x, 6, 8, x, 6, 11, BARS)
d.box(21, 10, 6, 27, 10, 13, lambda x, y, z: BLUE if x in (21, 27) or z in (6, 13) else GRATING)
for x in (23, 25):                                          # the boom, its chains, and the rake
    d.box(x, 10, 2, x, 10, 5, BLUE), d.set(x, 11, 5, stairs("quartz", "south")), d.set(x, 9, 5, stairs("quartz", "south", True))
    d.box(x, 1, 4, x, 9, 4, chain())
d.box(23, 10, 2, 25, 10, 2, BLUE), d.set(24, 9, 2, LAMP)
d.box(23, 11, 7, 25, 11, 7, log("polished_basalt", "x")), d.set(22, 11, 7, STEEL), d.set(26, 11, 7, STEEL)
d.box(23, 0, 4, 25, 0, 4, STEEL), d.box(23, -2, 4, 25, -1, 4, BARS), d.set(24, 1, 4, log("wood_log", "x")), d.set(25, 0, 5, "wood_leaves[persistent=true]")
for x in range(21, 28):
    d.set(x, 11, 13, BARS), d.set(x, 11, 6, BARS) if x not in (22, 23, 25, 26) else None
for z in range(6, 14):
    d.set(21, 11, z, BARS) if z != 12 else None
    d.set(27, 11, z, BARS)
# the cab, high up with a window to the water
d.box(25, 11, 9, 27, 13, 12, WHITE), d.box(26, 11, 10, 26, 13, 11, None), d.clear(26, 11, 10, 26, 13, 11)
d.box(25, 14, 9, 27, 14, 12, BLUE), d.box(25, 13, 9, 27, 13, 9, GLASS), d.box(27, 12, 10, 27, 12, 11, GLASS), d.box(26, 12, 9, 26, 12, 9, GLASS)
d.set(25, 11, 11, "air"), d.set(25, 12, 11, "air"), d.clear(25, 11, 11, 25, 12, 11)
d.set(26, 11, 10, stairs("dark_oak", "south")), d.set(26, 13, 11, LAMP)
d.set(26, 15, 10, "lightning_rod[facing=up]")
d.box(20, 4, 12, 20, 4, 12, None)
d.box(21, 4, 12, 21, 10, 12, "ladder[facing=west]")
d.set(21, 4, 12, "ladder[facing=west]")

# a skip with what it pulled out
d.box(28, 4, 9, 32, 5, 11, BLUE), d.clear(29, 5, 10, 31, 5, 10), d.set(30, 5, 9, WHITE)
d.set(29, 5, 10, log("wood_log", "x")), d.set(30, 5, 10, log("wood_log", "x")), d.set(31, 5, 10, "wood_leaves[persistent=true]"), d.set(30, 6, 10, log("wood_log", "z"))
d.set(29, 6, 10, "moss_carpet")

# ------------------------------------------------------------------------------------------------ Below: wells and culverts

def culvert(x1, x2, z1, z2):
    d.box(x1 - 1, BED, z1, x2 + 1, -10, z2, "foundation")


culvert(5, 7, 15, 21), culvert(17, 19, 15, 21), culvert(26, 31, 15, 21)
for cx in (PIT, *PUMPS):
    d.cylinder(cx, BED, PZ, 4, LOW, "foundation")
d.box(3, LOW, 17, 33, LOW, 30, "foundation")
d.box(4, LOW, 18, 32, LOW, 29, checker("polished_andesite", PALE, 2))
d.box(3, LOW, 17, 33, -1, 30, lambda x, y, z: None if 4 <= x <= 32 and 18 <= z <= 29 else BLUE if y == -5 else WHITE if y > -5 else PALE)
d.dig(4, LOW + 1, 18, 32, -1, 29)
d.box(5, -13, 14, 7, -11, 22, "water"), d.box(17, -13, 14, 19, -11, 22, "water")
d.box(29, -13, 14, 31, -11, 19, "water"), d.box(26, -13, 18, 31, -11, 20, "water")
for x, z in disc(PIT, PZ, 3):
    d.box(x, -13, z, x, LOW, z, "water")
for x, z in disc(PIT, PZ, 4):
    if d.get(x, LOW, z) != "water":
        d.set(x, LOW, z, STEEL)
for cx in PUMPS:
    for x, z in disc(cx, PZ, 3):
        d.box(x, -13, z, x, -10, z, "water")
    d.cylinder(cx, -12, PZ, 1.5, -10, STEEL)
# The mouths without a pump are shut with a gate
for b in (12, 24):
    d.box(b - 1, -13, 14, b + 1, -11, 14, BLUE)

# the hall floor, before what goes through it
d.box(3, 0, 16, 33, 0, 30, "foundation")
d.box(4, 0, 17, 32, 0, 29, checker("polished_andesite", "smooth_stone", 2))
for x, z in disc(PIT, PZ, 3.6):
    d.set(x, 0, z, STEEL)
for x, z in disc(PIT, PZ, 3):
    d.set(x, 0, z, "air")
for x in (13, 21):                                          # beams under the floor
    d.box(x, -1, 18, x, -1, 29, STEEL)
    d.set(x, -2, 18, stairs("polished_deepslate", "north", True))

# pump casings and the pipe that collects what they give
for cx in PUMPS:
    d.cylinder(cx, LOW + 1, PZ, 2.5, -1, BLUE)
    for y in (LOW + 1, -5, -1):
        d.cylinder(cx, y, PZ, 2.9, y, WHITE)
for a in range(5, 28):
    for i, j in ((i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
        d.set(a, -3 + j, 28 + i, WHITE if a % 6 == 0 else BLUE)
for a in (12, 20):
    d.box(a, -8, 28, a, -5, 28, STEEL)
for cx in PUMPS:
    d.box(cx - 1, -4, 26, cx + 1, -2, 26, BLUE)
    d.set(cx, -3, 25, BLUE)
d.box(12, -4, 27, 12, -2, 27, WHITE)
for x, z in ((6, 28), (24, 28)):
    d.box(x - 1, -1, z - 1, x + 1, -1, z + 1, BLUE)
# handwheels
for x in (14, 22):
    d.set(x, -8, 26, STEEL), d.set(x, -7, 26, "grindstone[face=floor,facing=east]")
for x in (5, 12, 21, 29):
    for z in (18, 29):
        if (x, z) != (5, 29):
            d.set(x, -4 if z == 18 else -6, z, LAMP) if z == 18 else None
for x in range(6, 30, 6):
    d.set(x, -1, 20, LAMP)
d.box(4, -8, 18, 4, -7, 18, "barrel[facing=up]"), d.set(5, -8, 18, "cauldron"), d.loot(20, -8, 18, "tools", "south"), d.set(21, -8, 18, "anvil[facing=west]")
# railing round the well, open towards the tunnel and the divers' room
for x, z in disc(PIT, PZ, 4.3):
    if math.hypot(x - PIT, z - PZ) > 3.55 and not (x >= 11 and 22 <= z <= 24) and x > 3 and not (z > 26 and 7 <= x <= 9):
        d.set(x, -8, z, BARS)

# ---- the rooms below the yard: z 31 to 35, and the tunnel between them
d.box(3, LOW, 30, 29, -4, 36, "foundation")
d.box(4, LOW, 31, 12, LOW, 35, checker("light_blue_terracotta", WHITE)), d.dig(4, -8, 31, 12, -5, 35)
d.box(18, LOW, 31, 28, LOW, 35, "wood"), d.dig(18, -8, 31, 28, -5, 35)
d.dig(14, -8, 30, 16, -5, 36)
d.box(14, LOW, 30, 16, LOW, 36, lambda x, y, z: BLUE if x == 15 and z % 3 else "smooth_stone")
d.box(13, -8, 31, 13, -5, 36, lambda x, y, z: BLUE if y == -7 else PALE), d.box(17, -8, 31, 17, -5, 36, lambda x, y, z: BLUE if y == -7 else PALE)
d.box(14, -5, 31, 14, -5, 36, log("polished_basalt", "z")), d.box(16, -5, 31, 16, -5, 36, chain("z"))
for z in (32, 35):
    d.set(15, -4, z, LAMP)
d.door(13, -8, 33, "west", "dark_oak"), d.door(17, -8, 33, "east", "dark_oak")
d.mark(15, -8, 36, "tunnel", "south")

for y in range(-8, -4):                                     # white tiles with a blue line in the divers' room
    tile = BLUE if y == -6 else WHITE
    d.box(4, y, 30, 12, y, 30, tile), d.box(4, y, 36, 12, y, 36, tile), d.box(3, y, 31, 3, y, 35, tile)
# divers: suits on the wall, bottles, lamps, a bench, a bath, a line with knots
d.box(4, -8, 31, 12, -5, 31, lambda x, y, z: WHITE if y < -6 else None)
for x in (4, 5, 6, 7, 8):
    locker(d, x, -8, 35, "north", BLUE if x % 2 else WHITE)
d.box(4, -6, 35, 8, -6, 35, WHITE), d.set(5, -5, 35, "waxed_copper_block"), d.set(7, -5, 35, "waxed_copper_block")
for i, x in enumerate((10, 11, 12)):                         # bottles in a rack
    d.set(x, -8, 35, "yellow_concrete" if i != 1 else STEEL), d.set(x, -7, 35, "yellow_concrete" if i != 1 else BARS), d.set(x, -6, 35, "lever[face=floor,facing=east]")
d.set(11, -8, 35, BARS), d.set(11, -7, 35, None), d.clear(11, -6, 35, 11, -6, 35), d.clear(11, -7, 35, 11, -7, 35)
d.box(6, -8, 33, 9, -8, 33, stairs("wood", "north")), d.set(7, -7, 33, "light_blue_carpet") if False else None
d.loot(4, -8, 33, "medical", "east"), d.set(4, -8, 32, "water_cauldron[level=3]"), d.loot(12, -8, 31, "treasure", "west")
d.clear(4, -8, 31, 12, -5, 31), d.dig(4, -8, 31, 12, -5, 31)
d.loot(12, -8, 31, "warehouse", "west"), d.set(11, -8, 31, "barrel[facing=up]"), d.set(11, -7, 31, LAMP)
for x in (4, 6, 8):                                          # suits hung up to dry
    d.set(x, -5, 31, "wood_fence"), d.set(x, -6, 31, "black_wall_banner[facing=south]")
d.set(8, -4, 33, LAMP), d.set(5, -4, 33, LAMP)
d.set(10, -8, 31, "light_blue_carpet")

# tackle: floats, nets, rope, hooks, and a shelf with the best things the river ever brought
d.box(18, -8, 35, 28, -8, 35, "barrel[facing=north]"), d.box(18, -7, 35, 28, -7, 35, slab("wood", True))
for x, block in ((18, "decorated_pot"), (19, "bell[attachment=floor,facing=north]"), (21, "red_wool"), (22, "white_wool"), (24, "decorated_pot"), (25, "skeleton_skull[rotation=0]"),
                 (27, "potted_fern"), (28, "turtle_egg")):
    d.set(x, -6, 35, block)
d.box(28, -8, 31, 28, -8, 33, "hay_block"), d.box(28, -7, 31, 28, -7, 32, "cobweb"), d.set(28, -8, 34, "loom[facing=west]")
for x in (19, 21, 23, 25):
    d.set(x, -5, 31, chain()), d.set(x, -6, 31, "tripwire_hook[facing=south]" if x % 4 == 3 else chain())
d.set(19, -7, 31, BLUE), d.set(25, -7, 31, WHITE)
d.set(22, -8, 33, "wood_fence"), d.set(22, -7, 33, "wood_pressure_plate"), d.set(21, -8, 33, stairs("wood", "west")), d.set(23, -8, 33, stairs("wood", "east"))
d.loot(26, -8, 31, "warehouse", "south"), d.set(24, -8, 31, "crafting_table")
d.set(21, -4, 33, LAMP), d.set(26, -4, 33, LAMP)

# ------------------------------------------------------------------------------------------------ The hall

EAVES = 11
d.box(3, 1, 16, 33, EAVES, 30, lambda x, y, z: None if 4 <= x <= 32 and 17 <= z <= 29 else "foundation" if y == 1 else "accent" if y == EAVES else "wall")
for p in RIBS:
    for z, side in ((15, "south"), (31, "north")):
        d.box(p, 1, z, p, 13, z, lambda x, y, z: "foundation" if y < 3 else "accent")
        d.set(p, 14, z, slab("trim"))
    d.box(p, 12, 16, p, 13, 30, "accent")
    d.box(p, 14, 16, p, 14, 30, slab("trim"))
    for z, side in ((17, "north"), (29, "south")):          # brackets that carry the crane
        d.set(p, 8, z, stairs("polished_deepslate", side, True)) if 3 < p < 33 else None
for b in BAYS:
    for z in range(15, 32):
        d.set(b - 2, 13, z, stairs("roof", "east")), d.set(b + 2, 13, z, stairs("roof", "west"))
        d.box(b - 1, 14, z, b + 1, 14, z, "roof")
    for z in (16, 30):
        d.box(b - 2, 12, z, b + 2, 12, z, "trim")
        d.box(b - 1, 13, z, b + 1, 13, z, GLASS)
    for z in (19, 23, 27):
        d.set(b, 13, z, LAMP)
    window(d, "north", 16, b - 1, b + 1, 7 if b == 18 else 3, 9, sill=b == 18)
for b in (6, 18, 30, 12):
    window(d, "south", 30, b - 1, b + 1, 7 if b != 30 else 3, 9, sill=b != 30)
for side, x in (("west", 3), ("east", 33)):
    put = face(d, side, x)
    for z in (20, 26):
        for y in range(1, EAVES + 1):
            put(z, y, 1, "foundation" if y < 3 else "accent")
        put(z, EAVES + 1, 1, slab("trim"))
    for a, b in ((22, 24), (28, 28) if side == "west" else (28, 28)):
        window(d, side, x, a, b, 3, 9)
    window(d, side, x, 17, 18, 3, 9) if side == "east" else None
    d.box(x, 12, 16, x, 12, 30, "accent")
sign(d, "south", 30, 21, 5)
d.box(21, 5, 30, 21, 10, 30, "wall"), d.box(27, 5, 30, 27, 10, 30, "wall")
for p in (21, 27):
    d.box(p, 1, 31, p, 13, 31, lambda x, y, z: "foundation" if y < 3 else "accent")

# the crane track, and the crane with the third pump on its hook
for z in (17, 29):
    d.box(4, 9, z, 32, 9, z, STEEL)
for x in (6, 10):
    d.box(x, 10, 17, x, 10, 29, BLUE)
d.box(7, 10, 17, 9, 10, 29, lambda x, y, z: GRATING if z not in (17, 29) else WHITE)
d.box(7, 10, 22, 9, 10, 24, WHITE), d.box(7, 11, 23, 9, 11, 23, log("polished_basalt", "x")), d.set(8, 11, 22, STEEL), d.set(8, 11, 24, STEEL)
d.box(8, 8, PZ, 8, 9, PZ, chain())
d.cylinder(8, 7, PZ, 1.5, 7, WHITE), d.cylinder(8, 5, PZ, 2, 6, BLUE), d.cylinder(8, 4, PZ, 1.5, 4, WHITE), d.set(8, 3, PZ, log("polished_basalt", "y"))
for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    d.set(8 + dx, 3, PZ + dz, trap({(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[dx, dz], "top"))
d.box(4, 1, 19, 4, 10, 19, "ladder[facing=east]")
d.box(4, 10, 20, 5, 10, 22, GRATING), d.set(5, 10, 19, GRATING), d.set(4, 11, 22, BARS), d.set(5, 11, 22, BARS), d.set(5, 11, 18, BARS) if False else None
# at the end of the crane somebody had a place for the break
d.set(8, 11, 28, stairs("dark_oak", "south")), d.set(7, 11, 28, "barrel[facing=up]"), d.set(7, 12, 28, "flower_pot"), d.loot(9, 11, 28, "home", "north")

# railing round the well
for x, z in disc(PIT, PZ, 4.3):
    if math.hypot(x - PIT, z - PZ) > 3.55 and 4 <= x and not (z >= 26 and x < 9):
        d.set(x, 1, z, BARS)
d.clear(4, 1, 23, 4, 1, 23), d.clear(PIT + 4, 1, PZ, PIT + 4, 1, PZ)
d.box(PIT + 3, LOW + 1, PZ, PIT + 3, 0, PZ, None)
# a ladder down into it
d.box(PIT + 4, LOW + 1, PZ, PIT + 4, 0, PZ, STEEL), d.set(PIT + 3, LOW, PZ, STEEL), d.box(PIT + 3, LOW + 1, PZ, PIT + 3, 0, PZ, "ladder[facing=west]")

# the two great pumps
for cx in PUMPS:
    d.cylinder(cx, 0, PZ, 3.6, 0, STEEL)
    d.cylinder(cx, 1, PZ, 3, 1, WHITE)
    d.cylinder(cx, 2, PZ, 2.6, 4, BLUE)
    for x, z in disc(cx, PZ, 3):
        if d.get(x, 2, z) is None:
            d.set(x, 2, z, "stone_brick_wall" if (x + z) % 2 else None)
    d.cylinder(cx, 5, PZ, 3, 5, slab("quartz"))
    d.cylinder(cx, 5, PZ, 1.5, 7, WHITE)
    d.cylinder(cx, 6, PZ, 1.5, 6, lambda x, y, z: BARS if abs(x - cx) + abs(z - PZ) == 2 else WHITE)
    d.set(cx, 8, PZ, LAMP), d.cylinder(cx, 8, PZ, 1, 8, lambda x, y, z: slab("quartz") if (x, z) != (cx, PZ) else None)
    # a control post before each of them
    d.set(cx, 1, 28, BLUE), d.set(cx, 2, 28, "lever[face=floor,facing=north]"), d.set(cx + 1, 1, 28, stairs("quartz", "south"))

# the pipes out to the station: hollow, and one has its hatch open
for cx in (6, 24):
    tube(d, "z", 27, 36, cx, 2, BLUE, WHITE, 3)
    d.cylinder(cx, 1, 27, 1.5, 1, BLUE) if False else None
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            d.set(cx + i, 2 + j, 27, WHITE)
    d.box(cx - 2, 0, 31, cx + 2, 0, 36, "paving_2")
    for z in (33, 36):
        for x in (cx - 3, cx + 3):
            if d.get(x, 1, z) is None:
                d.set(x, 1, z, STEEL)
    d.mark(cx, 2, 36, "pipe", "south")
for cx in (6, 24):
    d.clear(cx, 1, 27, cx, 2, 27)
    d.set(cx - 1, 1, 26, None), d.set(cx, 3, 27, WHITE)

# stairs down, along the east wall
d.flight(31, LOW + 1, 27, "north", 9, 2, "polished_andesite", "polished_andesite")
for z in range(20, 29):
    d.set(30, 1, z, BARS)
d.box(31, 1, 28, 32, 1, 28, BARS)
for x in (31, 32):
    for y in range(LOW + 1, 1):
        for z in range(19, 30):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "air")
d.set(30, 1, 19, STEEL), d.set(30, 1, 28, STEEL)

# gallery along the north wall, with a door to the deck
d.flight(13, 1, 17, "east", 5, 2, "polished_andesite", None)
d.box(18, 5, 17, 32, 5, 18, GRATING)
d.box(18, 6, 18, 32, 6, 18, BARS), d.box(32, 6, 17, 32, 6, 17, BARS)
for i in range(5):
    d.set(12 + i, 2 + i, 19, None)
for x in (20, 27):
    d.set(x, 4, 17, stairs("polished_deepslate", "north", True))
d.box(18, 6, 16, 18, 8, 16, None), d.clear(17, 6, 16, 19, 9, 16)
d.box(17, 6, 16, 17, 9, 16, "trim"), d.box(19, 6, 16, 19, 9, 16, "trim"), d.set(18, 8, 16, "trim"), d.set(18, 9, 16, LAMP), d.box(17, 10, 16, 19, 10, 16, "trim")
d.clear(17, 10, 15, 19, 10, 15), d.clear(17, 6, 15, 19, 6, 15)
d.set(18, 5, 16, "trim"), d.door(18, 6, 16, "south", "dark_oak")
d.box(17, 5, 15, 19, 5, 15, "trim"), d.set(18, 4, 14, stairs("trim", "south")), d.set(17, 4, 14, "trim"), d.set(19, 4, 14, "trim"), d.box(17, 3, 14, 19, 3, 14, "trim")
d.box(17, 1, 14, 17, 2, 14, "foundation"), d.box(19, 1, 14, 19, 2, 14, "foundation")
d.set(17, 6, 15, BARS), d.set(19, 6, 15, BARS), d.set(17, 5, 14, BARS), d.set(19, 5, 14, BARS)
d.clear(18, 4, 13, 18, 4, 13)
# a door at the level of the quay, under the west window
for x in (12,):
    d.box(x - 1, 1, 16, x + 1, 2, 16, "trim"), d.door(x, 1, 16, "south", "dark_oak"), d.clear(x, 2, 15, x, 2, 15)
    d.clear(x - 1, 2, 15, x + 1, 2, 15)

# things along the walls: a work bench, spare bearings, buckets
d.box(29, 1, 17, 31, 1, 17, slab("dark_oak", True)), d.set(29, 2, 17, "stonecutter[facing=south]"), d.set(31, 2, 17, "flower_pot"), d.set(32, 1, 17, "barrel[facing=up]")
d.loot(28, 1, 17, "tools", "south"), d.set(27, 1, 17, "smithing_table"), d.set(25, 1, 17, BLUE), d.set(24, 1, 17, BLUE), d.set(24, 2, 17, WHITE)
d.set(4, 1, 17, "barrel[facing=up]"), d.set(5, 1, 17, "barrel[facing=up]"), d.set(4, 2, 17, "barrel[facing=east]"), d.set(7, 1, 17, log("polished_basalt", "x")), d.set(8, 1, 17, log("polished_basalt", "x"))

# ------------------------------------------------------------------------------------------------ The porter's room at the front

d.box(10, 0, 31, 20, 0, 34, checker(WHITE, "light_blue_terracotta"))
d.box(10, 1, 31, 20, 4, 34, lambda x, y, z: None if 11 <= x <= 19 and z < 34 else "foundation" if y == 1 else "accent" if x in (10, 20, 13, 17) else "wall")
d.clear(15, 1, 31, 15, 4, 31)
d.box(9, 5, 31, 21, 5, 35, "trim"), d.box(10, 6, 31, 20, 6, 34, slab("flat_roof") if False else None)
d.box(9, 6, 35, 21, 6, 35, slab("trim"))
d.set(9, 5, 31, "accent"), d.set(21, 5, 31, "accent"), d.set(9, 6, 31, "accent"), d.set(21, 6, 31, "accent")
for p in (9, 21, 15):
    d.box(p, 6, 31, p, 13, 31, "accent")
d.box(14, 1, 34, 16, 3, 34, None), d.clear(14, 1, 34, 16, 3, 34), d.box(14, 4, 34, 16, 4, 34, BLUE)
d.set(14, 1, 34, "trim"), d.set(14, 2, 34, GLASS), d.set(14, 3, 34, GLASS), d.set(16, 1, 34, "trim"), d.set(16, 2, 34, GLASS), d.set(16, 3, 34, GLASS)
d.door(15, 1, 34, "north", "dark_oak"), d.set(15, 3, 34, LAMP)
d.box(11, 2, 34, 12, 3, 34, GLASS), d.box(18, 2, 34, 19, 3, 34, GLASS)
d.box(14, 1, 30, 16, 3, 30, None), d.clear(14, 1, 30, 16, 3, 30), d.box(13, 1, 30, 13, 4, 30, "trim"), d.box(17, 1, 30, 17, 4, 30, "trim"), d.box(14, 4, 30, 16, 4, 30, "trim")
d.clear(14, 1, 29, 16, 2, 29)
d.box(11, 1, 33, 12, 1, 33, stairs("dark_oak", "north", True)), d.set(11, 2, 33, "flower_pot"), d.set(12, 1, 32, stairs("dark_oak", "north")), d.set(11, 1, 32, None)
d.box(11, 1, 31, 12, 1, 31, "bookshelf"), d.set(11, 2, 31, BLACK), d.set(12, 2, 31, BLACK), d.set(13, 4, 32, LAMP), d.set(17, 4, 32, LAMP)
d.set(13, 4, 32, None)
for x in (18, 19):
    locker(d, x, 1, 31, "south", WHITE if x % 2 else BLUE)
d.box(19, 1, 33, 19, 1, 33, stairs("dark_oak", "east")), d.loot(18, 1, 33, "office", "west") if False else d.set(18, 1, 33, stairs("dark_oak", "south"))
d.loot(11, 1, 32, "office", "east")
d.set(13, 5, 32, LAMP), d.set(17, 5, 32, LAMP)
for x in (12, 18):
    d.set(x, 6, 33, "iron_trapdoor[facing=south,half=bottom,open=false]")

# ------------------------------------------------------------------------------------------------ Roof and yard

d.box(34, 1, 29, 34, 13, 29, "ladder[facing=east]")         # a ladder on the east wall leads to the vaults
d.box(33, 13, 29, 33, 13, 29, "accent")
for b in (12, 24):                                          # fans on the roof
    d.box(b - 1, 15, 21, b + 1, 15, 24, lambda x, y, z: PALE), d.box(b - 1, 16, 21, b + 1, 16, 24, GRATING)
d.box(18, 15, 27, 18, 16, 27, "lightning_rod[facing=up]")
d.set(6, 15, 19, LAMP), d.set(30, 15, 19, LAMP)

d.cylinder(32, 1, 33, 1.5, 1, "waxed_cut_copper"), d.set(32, 2, 33, log("polished_basalt", "y")), d.set(32, 3, 33, slab("quartz"))     # a worn impeller
for dx, dz, s in ((0, -1, "west"), (1, 0, "north"), (0, 1, "east"), (-1, 0, "south")):
    d.set(32 + dx, 2, 33 + dz, stairs("waxed_cut_copper", s))
d.box(29, 1, 35, 33, 1, 35, BARS), d.box(29, 2, 35, 33, 2, 35, BARS), d.set(28, 1, 35, STEEL), d.set(34, 1, 35, STEEL), d.set(28, 2, 35, STEEL), d.set(34, 2, 35, STEEL)
lamp_post(d, 12, 36, 4), lamp_post(d, 18, 36, 4)
d.box(0, 1, 17, 0, 1, 34, "wood_leaves[persistent=true]"), d.box(36, 1, 17, 36, 1, 30, "wood_leaves[persistent=true]")
for x in (0, 1, 35, 36):
    d.set(x, 1, 14, BARS)
d.box(35, -3, 13, 35, 0, 13, "ladder[facing=north]"), d.clear(35, 1, 14, 35, 1, 14)
d.set(13, 1, 35, "potted_fern"), d.set(17, 1, 35, "potted_fern")
d.save()
