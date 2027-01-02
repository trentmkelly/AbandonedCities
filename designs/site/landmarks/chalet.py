"""The family's chalet: a kitchen and a corner bench below, parents and two children under the roof, apples and a toy railway in the cellar."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *

d = plot("chalet", "Family chalet", type="chalet")

# ---------------------------------------------------------------- The stone base, which the slope may lay bare, with a cellar in it
d.box(2, -4, 1, 14, 0, 13, "foundation")
d.box(2, 0, 12, 14, 0, 13, "paving_2")
d.box(7, 0, 14, 9, 0, 16, "cobbles")
shell(d, 3, 2, 13, 11, [5], 8)
cellar(d, 4, 3, 12, 10)

# ---------------------------------------------------------------- Roof
roof = Roof(d, 1, 0, 15, 14, 8)
roof.gable(2, 3, 13, 9)
roof.gable(11, 3, 13, 9)
roof.beams([3, 8, 13])
roof.beams([5, 11], 12, 13)
roof.beams([5, 11], 1, 1)
for z in (0, 14):
    d.set(8, 12, z, "wood_fence")

# ---------------------------------------------------------------- Stairs, one over the other along the north wall
flight(d, 6, -3, 3, "east", 4, "cobblestone", "foundation")
flight(d, 5, 1, 3, "east", 5, clear=4)
d.box(5, 1, 4, 9, 1, 4, "wood")
d.box(6, 2, 4, 9, 2, 4, "wood")
d.box(7, 3, 4, 9, 3, 4, "wood")
d.box(8, 4, 4, 9, 4, 4, "wood")
d.box(5, 6, 4, 9, 6, 4, "wood_fence")

# ---------------------------------------------------------------- Front: door, windows, balcony
doorway(d, "south", 11, 8)
window(d, "south", 11, 4, 5, 2, 3)
window(d, "south", 11, 11, 12, 2, 3)
balcony(d, "south", 11, 2, 14, 5, posts=(6, 10))
for x in (2, 14):                                                  # Posts carry its corners
    d.box(x, 1, 13, x, 4, 13, log())
    d.set(x, 1, 13, "trim")
for x in (6, 10):
    d.door(x, 6, 11, "north", "wood")
    d.set(x, 8, 11, CREAM)
window(d, "south", 11, 4, 4, 7, 7, box=False, frame=None, sill=False, shutter=None)
window(d, "south", 11, 12, 12, 7, 7, box=False, frame=None, sill=False, shutter=None)
window(d, "south", 11, 8, 8, 6, 7, shutter="mangrove", sill=False)
d.set(8, 9, 11, "red_stained_glass_pane")                          # A little heart of red glass in the gable
for x in (3, 7, 9, 13):
    d.set(x, 6, 13, "wood_fence")
    d.set(x, 7, 13, "potted_spruce_sapling")
lamp(d, 8, 4, 12)
# Sides and back
for z1, z2 in ((5, 6), (8, 9)):
    window(d, "west", 3, z1, z2, 2, 3)
window(d, "east", 13, 8, 9, 2, 3)
for side, plane in (("west", 3), ("east", 13)):
    window(d, side, plane, 8, 9, 7, 7, shutter="mangrove")
    window(d, side, plane, 4, 4, 7, 7, shutter="mangrove")
window(d, "north", 2, 11, 11, 2, 3)
window(d, "north", 2, 7, 9, 7, 8)
firewood(d, 2, 4, 2, 4, 1, 3, "x")
firewood(d, 4, 1, 9, 1, 1, 3, "z")
firewood(d, 5, 1, 8, 1, 4, 4, "z", neat=False)
d.set(10, 1, 1, "spruce_log[axis=y]")                              # The block for splitting
d.set(14, 1, 10, "wood_trapdoor[facing=west,half=bottom,open=true]")

# ---------------------------------------------------------------- Ground floor. West the kitchen, east the corner with the bench
d.box(4, 0, 5, 6, 0, 10, lambda x, y, z: "polished_diorite" if (x + z) % 2 else "polished_granite")
d.box(4, 1, 5, 4, 1, 9, "smooth_sandstone")
d.set(4, 1, 6, "smoker[facing=east,lit=false]")
d.set(4, 2, 6, "iron_trapdoor[facing=east,half=bottom,open=false]")
d.set(4, 1, 8, "water_cauldron[level=3]")
d.set(4, 1, 5, "barrel[facing=east]")
d.set(4, 2, 5, "flower_pot")
d.set(4, 2, 9, "cake")
d.set(4, 4, 5, "wood_slab[type=top]")
d.loot(4, 1, 10, "kitchen", "east")
stove(d, 11, 1, 5, "west", tile="green_terracotta", rim="dark_prismarine")
d.box(12, 3, 6, 12, 10, 6, "foundation")
d.box(11, 1, 7, 12, 1, 7, slab("wood", top=True))                  # The bench behind the stove, where the cat slept
d.set(12, 2, 7, "red_carpet")
chimney(d, 12, 6, 13, 6, 9, 14)
d.box(13, 1, 6, 13, 8, 6, "foundation")
for z in (9, 10):
    d.set(12, 1, z, stairs("wood", "east"))
d.set(11, 1, 10, stairs("wood", "south"))
d.set(10, 1, 10, stairs("wood", "south"))
d.set(11, 1, 9, "wood_fence")
d.set(11, 2, 9, "red_carpet")
d.set(10, 1, 9, "wood_fence")
d.set(10, 2, 9, "white_carpet")
d.set(10, 1, 8, "birch_fence")                                     # The high chair
d.set(10, 2, 8, "birch_trapdoor[facing=north,half=bottom,open=true]")
d.box(8, 1, 7, 9, 1, 8, "red_carpet")
d.box(8, 1, 6, 9, 1, 6, "white_carpet")
boots(d, [(7, 10), (6, 10), (9, 10)])
d.set(6, 3, 10, "wood_trapdoor[facing=north,half=top,open=false]")
d.set(11, 1, 3, "barrel[facing=up]")
d.set(12, 1, 3, "barrel[facing=south]")
d.set(12, 2, 3, "barrel[facing=up]")
d.set(12, 3, 3, "potted_spruce_sapling")
d.set(8, 4, 8, LAMP)

# ---------------------------------------------------------------- Under the roof: parents west, children east
for x in range(4, 13):
    for y in range(6, roof.at(x)):
        d.set(x, y, 6, "wood" if x != 8 else log())
for z in range(7, 11):
    d.box(8, 6, z, 8, roof.at(8) - 2, z, CREAM)
for x in (6, 10):
    d.door(x, 6, 6, "south", "wood", open=True)
d.box(4, 6, 7, 7, 6, 10, "white_carpet")
d.bed(5, 6, 9, "west", "red")
d.bed(5, 6, 8, "west", "red")
d.set(4, 6, 10, "barrel[facing=up]")
d.set(4, 7, 10, "candle[candles=2,lit=false]")
d.set(4, 6, 7, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_2_occupied=true]")
d.loot(7, 6, 7, "home", "west")
bunk(d, 12, 6, 9, "south", "light_blue", "yellow")
d.set(11, 6, 10, "ladder[facing=north]")
d.set(11, 7, 10, "ladder[facing=north]")
d.set(9, 6, 10, "red_wool")                                        # Building blocks, a tower half done
d.set(9, 7, 10, "yellow_carpet")
d.set(9, 6, 8, "light_blue_carpet")
d.set(9, 6, 9, "lime_carpet")
d.set(12, 6, 7, "loom[facing=north]")
d.set(11, 6, 4, "barrel[facing=up]")
d.set(12, 6, 4, "white_wool")
d.set(12, 7, 4, "red_wool")
d.set(4, 6, 3, "barrel[facing=east]")
d.set(4, 6, 5, "potted_fern")
d.set(6, 9, 5, LAMP)

# ---------------------------------------------------------------- Cellar: apples, cheese, and a railway that was not finished for the birthday
d.box(4, -3, 10, 5, -3, 10, "barrel[facing=up]")
d.box(4, -2, 10, 4, -2, 10, "barrel[facing=north]")
d.set(4, -3, 9, "barrel[facing=east]")
for x in range(7, 13):
    for z in range(7, 11):
        edge = x in (7, 12) or z in (7, 10)
        if z < 10 or x > 7:
            d.set(x, -3, z, slab("spruce", top=True))
track = {(8, 8): "south_east", (9, 8): "east_west", (10, 8): "east_west", (11, 8): "south_west", (11, 9): "north_south", (11, 10): "north_west", (10, 10): "east_west", (9, 10): "east_west", (8, 10): "north_east"}
for (x, z), shape in track.items():                                # One piece of the loop is missing
    d.set(x, -2, z, f"rail[shape={shape}]")
d.set(12, -2, 8, "potted_spruce_sapling")
d.set(12, -2, 10, "red_candle[candles=1,lit=false]")
d.set(9, -2, 9, "snow[layers=3]")
d.set(10, -2, 9, "snow[layers=5]")
d.set(7, -2, 9, "barrel[facing=up]")
d.set(7, -2, 8, "rail[shape=north_south]")
d.box(4, -3, 5, 4, -3, 7, "hay_block[axis=x]")
d.set(4, -2, 6, "red_carpet")
d.loot(12, -3, 5, "home", "west")
d.box(12, -3, 3, 12, -2, 3, "barrel[facing=west]")
d.set(8, -1, 6, slab("spruce", top=True))
d.set(8, 0, 6, LAMP)

# ---------------------------------------------------------------- Outside: a snowman, a small sledge
snowman(d, 2, 15)
d.set(12, 1, 15, "red_carpet")
d.set(13, 1, 15, slab("mangrove"))
d.set(14, 1, 15, slab("mangrove"))
roof.cover(4)
drifts(d, lambda x, z: 7 <= x <= 9 and z > 13)
d.save()
