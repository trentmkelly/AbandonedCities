"""Where the chairs turn round: a great wheel lying in the air under a gantry with the sign on it, the hut of the man who counted the guests, a queue that never ended."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ski_lift_kit import *

d = plot("ski_lift_end", "Lift station", size=13)
R, CZ = 6, 4                                                       # Height of the rope, middle of the wheel
d.box(2, 0, 0, 10, 0, 7, "smooth_stone")
d.box(3, 0, 0, 4, 0, 7, "spruce_planks")                           # Where the seats come by: matting for the skis
d.box(8, 0, 0, 9, 0, 7, "spruce_planks")
d.box(6, 0, 8, 7, 0, 12, "cobbles")

# ---------------------------------------------------------------- The wheel
d.box(5, 1, 3, 7, 1, 5, "smooth_stone")
d.set(6, 1, 4, DARK)
d.box(6, 2, CZ, 6, R - 1, CZ, STEEL)
d.box(6, 2, CZ, 6, 3, CZ, RED)
for dx in range(-2, 3):
    for dz in range(-2, 3):
        r = abs(dx) + abs(dz)
        if r == 4:
            continue
        rim = max(abs(dx), abs(dz)) == 2
        if rim or dx == 0 or dz == 0:
            d.set(6 + dx, R, CZ + dz, "yellow_concrete" if rim else DARK if r == 0 else "iron_bars")
rope(d, 4, R, 0, 2)
rope(d, 8, R, 0, 2)
d.box(5, R + 1, 4, 7, R + 1, 4, DARK)                              # Motor and gear on top of it
d.set(6, R + 1, 5, "blast_furnace[facing=south,lit=false]")
d.set(6, R + 1, 3, "polished_deepslate_slab[type=bottom]")

# ---------------------------------------------------------------- The gantry that holds it, and the sign of the resort on top, to be seen from the valley
for x, out in ((1, "east"), (11, "west")):
    d.box(x, 1, 4, x, 7, 4, STEEL)
    d.box(x, 0, 3, x, 0, 5, "smooth_stone")
    for z, side in ((3, "south"), (5, "north")):
        d.set(x, 1, z, stairs("polished_andesite", side))
    d.box(x, 2, 4, x, 3, 4, RED)
d.box(1, 8, 4, 11, 8, 4, RED)
d.box(2, 8, 5, 10, 8, 5, slab("smooth_stone", top=True))           # A gangway behind the board, for greasing
d.box(2, 9, 5, 9, 9, 5, "iron_bars")
d.box(2, 9, 4, 10, 12, 4, CREAM)
for up, row in enumerate(reversed(["...#.....", "..###.#..", ".#######.", "#########"])):
    for i, cell in enumerate(row):
        if cell == "#":
            d.set(2 + i, 9 + up, 4, RED)
for x in (1, 11):
    d.set(x, 9, 4, LAMP)
d.box(11, 1, 5, 11, 8, 5, "ladder[facing=south]")
d.set(3, 7, 4, LAMP)
d.set(9, 7, 4, LAMP)

# ---------------------------------------------------------------- Chairs: two in use, one in the turn, one taken down and never mended
chair(d, 4, R, 1, "north", -1, hang=3)
chair(d, 8, R, 0, "south", 1, hang=3)
d.set(6, R - 1, 6, "iron_chain[axis=y]")
d.box(6, R - 3, 6, 6, R - 1, 6, "iron_chain[axis=y]")
d.set(6, 2, 6, panel("west", "mangrove"))
d.set(6, 1, 6, stairs("mangrove", "east"))
d.set(11, 1, 9, stairs("mangrove", "east"))
d.set(11, 1, 10, stairs("mangrove", "east"))
d.set(12, 1, 9, panel("west", "mangrove"))
d.set(12, 1, 10, panel("west", "mangrove"))
d.set(10, 1, 10, "iron_chain[axis=x]")

# ---------------------------------------------------------------- The hut, with its window on the wheel
d.box(0, 0, 8, 5, 0, 12, "foundation")
d.box(1, 0, 9, 4, 0, 11, "floor")
d.walls(0, 1, 8, 5, 4, 12, lambda x, y, z: "foundation" if y == 1 else "wood")
for x in (0, 5):
    for z in (8, 12):
        d.box(x, 1, z, x, 4, z, log())
window(d, "north", 8, 2, 3, 2, 3, shutter=None, sill=False)
window(d, "south", 12, 2, 3, 2, 3, sill=False, shutter=None)
window(d, "west", 0, 10, 10, 2, 3, sill=False, shutter=None)
d.door(5, 1, 10, "west", "wood")
d.set(5, 3, 10, CREAM)
for x in range(0, 7):
    for z in range(9, 13):                                         # Its roof leans against the other one
        h = 5 + (12 - z) // 2
        full = (12 - z) % 2 == 1
        d.set(x, h, z, "roof" if full else slab("roof"))
for x in (0, 5):
    for z in range(8, 12):
        for y in range(5, 5 + (12 - z) // 2):
            d.set(x, y, z, "wood")
for x in range(0, 6):
    d.box(x, 5, 8, x, 6, 8, "wood")
d.set(1, 1, 9, "wood")                                             # The console: start, stop, slowly
d.set(2, 1, 9, "wood")
d.set(3, 1, 9, "wood")
d.set(2, 2, 9, "lever[face=floor,facing=north,powered=false]")
d.set(1, 2, 9, "brown_candle[candles=1,lit=false]")
d.set(3, 2, 9, "stone_button[face=floor,facing=north,powered=false]")
d.set(2, 1, 10, stairs("wood", "south"))
d.set(4, 1, 9, "barrel[facing=up]")
d.set(4, 2, 9, "note_block")
d.set(1, 1, 11, "blast_furnace[facing=east,lit=false]")
d.box(1, 2, 11, 1, 8, 11, "stone_brick_wall")
d.loot(3, 1, 11, "tools", "north")
d.set(4, 3, 11, slab("wood", top=True))
d.set(2, 4, 10, LAMP)
boots(d, [(4, 11)])

# ---------------------------------------------------------------- Rails for the queue, a shovel, a rack with skis
for z in (9, 11):
    d.box(8, 1, z, 10, 1, z, "wood_fence")
d.set(6, 4, 12, "air")
d.box(8, 1, 12, 8, 3, 12, "wood_fence")
d.set(8, 4, 12, LAMP)
for i, colour in enumerate(("red", "yellow")):
    ski(d, 10 + i, 1, 12, colour)
for number, x in enumerate((4, 8)):
    d.mark(x, R, 0, "cable", "north", number)
for x in range(1, 5):                                              # Snow on the hut
    for z in (9, 10, 11):
        if x > 1 or z < 10:
            h = 5 + (12 - z) // 2
            d.set(x, h, z, "roof")
            d.set(x, h + 1, z, "snow_block" if (12 - z) % 2 else "snow[layers=5]")
drifts(d, lambda x, z: 2 < x < 10 and z < 9)
d.save()
