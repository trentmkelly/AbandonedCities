"""The rescue station: a sledge behind open doors, four beds, a table with the mountain on it, a bell on the roof, and three kennels. One sledge went out."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *

d = plot("chalet_4", "Rescue station", type="chalet")

# ---------------------------------------------------------------- Base
d.box(1, -4, 1, 15, 0, 11, "foundation")
d.box(1, 0, 11, 15, 0, 11, "paving_2")
d.box(7, 0, 12, 9, 0, 16, "cobbles")
shell(d, 2, 2, 14, 10, [5], 8)
d.box(3, 0, 3, 6, 0, 9, "cobbles")
cellar(d, 8, 4, 13, 9)

# ---------------------------------------------------------------- Roof
roof = Roof(d, 0, 0, 16, 12, 8, ridge="x")
for x in (2, 14):
    roof.gable(x, 2, 10, 9)
roof.beams([2, 10])
for c in (4, 6, 8):
    roof.beams([c], 1, 1)
    roof.beams([c], 15, 15)
roof.beams([6], 3, 6)
roof.beams([6], 10, 13)

# ---------------------------------------------------------------- Partitions and stairs
d.box(7, 1, 3, 7, 4, 9, "wood")
d.door(7, 1, 7, "east", "wood", open=True)
d.box(9, 6, 3, 9, 10, 9, "wood")
for z in range(3, 10):
    d.clear(9, roof.at(z) + 1, z, 9, 12, z)
flight(d, 8, 1, 3, "east", 5, clear=4)
d.box(9, 1, 4, 11, 1, 4, "wood")
d.box(10, 2, 4, 11, 2, 4, "wood")
d.box(11, 3, 4, 11, 3, 4, "wood")
for x in range(10, 12):
    d.set(x, 6, 4, "wood_fence")
d.box(9, 6, 3, 9, 8, 3, "wood")
d.box(8, 6, 3, 8, 8, 3, "air")

# ---------------------------------------------------------------- Front: the wide door of the sledges, the small one for people
for x in (3, 7):
    d.box(x, 1, 10, x, 4, 10, log())
d.box(4, 1, 10, 6, 3, 10, "air")
d.box(3, 4, 10, 7, 4, 10, log(axis="x"))
for y in (1, 2, 3):                                                # Its leaves, folded back
    d.set(3, y, 11, panel("south", "mangrove"))
    d.set(7, y, 11, panel("south", "mangrove"))
d.box(4, 0, 10, 6, 0, 11, "cobbles")
doorway(d, "south", 10, 9)
window(d, "south", 10, 11, 12, 2, 3)
for x, y in [(x, y) for x in (9, 10, 11) for y in (5, 6, 7)]:
    d.set(x, y, 10, "white_concrete" if x == 10 or y == 6 else "green_concrete")
window(d, "south", 10, 4, 6, 6, 7, frame=None)
window(d, "south", 10, 13, 13, 6, 7, frame=None, shutter=None)
lamp(d, 8, 4, 11)
window(d, "north", 2, 4, 5, 2, 3)
window(d, "north", 2, 5, 6, 7, 7, frame=None)
window(d, "north", 2, 11, 12, 7, 7, frame=None)
window(d, "west", 2, 5, 7, 6, 7, frame=None)
window(d, "east", 14, 6, 8, 2, 3)
balcony(d, "east", 14, 3, 9, 5)
d.door(14, 6, 7, "west", "wood")
window(d, "east", 14, 4, 5, 6, 7, frame=None, shutter=None, sill=False)
firewood(d, 1, 3, 1, 7, 1, 3, "x")
firewood(d, 1, 8, 1, 9, 1, 1, "x")

chimney(d, 13, 4, 13, 4, 10, 13)
roof.cover(4)
d.clear(7, 12, 5, 9, 12, 7)

# ---------------------------------------------------------------- The bell on the roof, for fog
for x in range(7, 10):
    for z in range(5, 8):
        d.set(x, 11, z, "wood")
        if x != 8 and z != 6:
            d.box(x, 12, z, x, 14, z, log())
        elif (x, z) != (8, 6):
            d.set(x, 12, z, board({(8, 5): "north", (8, 7): "south", (7, 6): "west", (9, 6): "east"}[x, z]))
d.box(6, 15, 4, 10, 15, 8, slab("roof"))
d.box(7, 15, 5, 9, 15, 7, "roof")
d.set(8, 16, 6, slab("roof"))
d.set(8, 14, 5, log(axis="x"))
d.set(8, 14, 7, LAMP)
d.set(9, 14, 6, "bell[attachment=ceiling,facing=west]")
for y in range(6, 12):
    d.set(8, y, 6, "ladder[facing=west]")
d.set(9, 11, 6, "wood")

# ---------------------------------------------------------------- Ground floor, west: one sledge here, the other place empty, with ropes, probes and shovels
sledge(d, 4, 1, 4, "south")
for z in (4, 5, 6):
    d.set(4, 1, z, slab("mangrove"))
d.set(4, 1, 7, stairs("mangrove", "south"))
d.set(4, 1, 3, "barrel[facing=up]")
for z in range(3, 8):                                              # Where the other one always stood
    d.set(6, 0, z, "smooth_stone")
for z, colour in ((3, "orange"), (4, "orange"), (5, "lime")):
    ski(d, 3, 1, z, colour)
d.set(3, 3, 7, "iron_chain[axis=y]")
d.set(3, 2, 7, "iron_chain[axis=y]")
d.set(3, 4, 7, "iron_chain[axis=y]")
d.set(3, 4, 8, "iron_chain[axis=y]")
d.set(3, 3, 8, "iron_chain[axis=y]")
d.loot(3, 1, 9, "tools", "east")
d.set(5, 4, 6, LAMP)

# East: the table with the mountain on it, a radio, the stove
d.box(10, 1, 6, 11, 1, 7, "wood")
d.set(10, 2, 6, slab("smooth_quartz"))
d.set(11, 2, 6, "snow[layers=7]")
d.set(11, 2, 7, "snow[layers=3]")
d.set(10, 2, 7, "red_candle[candles=1,lit=false]")
d.set(12, 1, 6, stairs("wood", "east"))
d.set(10, 1, 8, stairs("wood", "south"))
d.set(13, 1, 5, "blast_furnace[facing=west,lit=false]")
d.set(13, 1, 4, "red_terracotta")
d.box(13, 2, 4, 13, 2, 5, "orange_glazed_terracotta")
d.box(13, 3, 4, 13, 3, 5, "smooth_sandstone_slab[type=bottom]")
d.box(13, 3, 4, 13, 10, 4, "foundation")
d.set(13, 1, 9, "wood")                                            # The radio
d.set(13, 2, 9, "note_block")
d.set(12, 1, 9, "wood")
d.set(12, 2, 9, "lever[face=floor,facing=north,powered=false]")
d.set(13, 3, 9, "lightning_rod[facing=up]")
d.set(11, 1, 9, stairs("wood", "west"))
boots(d, [(8, 9), (8, 8)])
d.set(8, 3, 6, slab("wood", top=True))
d.loot(8, 1, 5, "medical", "east")
d.set(10, 4, 7, LAMP)

# ---------------------------------------------------------------- Upstairs: two bunks west, the watch east
d.door(9, 6, 8, "west", "wood", open=True)
bunk(d, 3, 6, 4, "north", "red", "red")
bunk(d, 3, 6, 8, "south", "red", "red")
d.set(4, 6, 3, "ladder[facing=south]")
d.set(4, 7, 3, "ladder[facing=south]")
d.set(4, 6, 9, "ladder[facing=north]")
d.set(4, 7, 9, "ladder[facing=north]")
d.set(3, 6, 6, "barrel[facing=east]")
d.set(3, 7, 6, "white_candle[candles=3,lit=false]")
d.set(6, 6, 3, "barrel[facing=south]")
d.set(7, 6, 3, "barrel[facing=south]")
d.set(6, 7, 3, "red_carpet")
d.loot(7, 6, 9, "home", "north")
d.box(5, 6, 5, 6, 6, 7, "red_carpet")
d.set(13, 6, 9, "wood")
d.set(13, 7, 9, "brewing_stand")
d.set(12, 6, 9, "wood")
d.set(12, 6, 8, stairs("wood", "north"))
d.set(11, 6, 9, "barrel[facing=north]")
d.set(5, 9, 6, LAMP)
d.set(11, 9, 6, LAMP)

# ---------------------------------------------------------------- Cellar: stretchers, blankets, a cot for whoever was found
for y in range(-3, 1):
    d.set(8, y, 4, "ladder[facing=south]")
d.set(8, 1, 4, "wood_trapdoor[facing=south,half=bottom,open=false]")
d.bed(13, -3, 8, "south", "white")
d.bed(11, -3, 8, "south", "white")
d.set(12, -3, 9, "barrel[facing=up]")
d.set(12, -2, 9, "candle[candles=2,lit=false]")
d.box(13, -3, 4, 13, -3, 6, "red_wool")
d.box(13, -2, 4, 13, -2, 5, "white_wool")
d.loot(10, -3, 4, "medical", "south")
d.set(11, -3, 4, "barrel[facing=south]")
d.set(10, 0, 7, LAMP)

# ---------------------------------------------------------------- Kennels, each with straw, a bowl and its own colour
for i, colour in enumerate(("red", "yellow")):
    x = 11 + i * 3
    d.box(x, 1, 13, x + 2, 2, 15, "wood")
    d.box(x + 1, 1, 14, x + 1, 1, 15, "air")
    d.box(x + 1, 2, 15, x + 1, 2, 15, "air")
    d.set(x + 1, 1, 14, colour + "_carpet")
    d.box(x, 3, 13, x + 2, 3, 15, slab("roof"))
    d.set(x + 1, 3, 14, "snow_block" if i else "roof")
for x in (11, 13, 14, 16):
    for y in (1, 2):
        d.set(x, y, 15, log())
d.set(12, 1, 16, "flower_pot")
d.set(15, 1, 16, "flower_pot")

# ---------------------------------------------------------------- Two lines in the snow lead away from the empty place
drifts(d, lambda x, z: 7 <= x <= 9 and z > 11 or z > 11 and x in (4, 6) or 3 < x < 7 and z < 12)
d.save()
