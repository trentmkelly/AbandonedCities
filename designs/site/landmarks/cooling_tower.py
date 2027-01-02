"""A cooling tower: a curve of thin concrete on slanting legs, and the emptiness inside it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from cooling_tower_kit import *
from kit import Design

d = Design("cooling_tower", "Cooling tower", size=49, world="site")

# ---------------------------------------------------------------- Grounds

d.box(0, 0, 0, 48, 0, 48, "grass")
d.box(18, 0, 41, 47, 0, 48, "paving")
d.box(44, 0, 26, 47, 0, 41, "paving")
d.box(0, 0, 21, 3, 0, 27, "paving")


def pump_house(x, z):
    """Seven by seven, flat-roofed, with the valve of the big pipe in it."""
    d.box(x, 0, z, x + 7, 0, z + 6, "foundation")
    d.walls(x, 1, z, x + 7, 4, z + 6, "wall")
    d.walls(x, 1, z, x + 7, 1, z + 6, "foundation")
    for px in (x, x + 7):
        for pz in (z, z + 6):
            d.box(px, 1, pz, px, 5, pz, "trim")
    d.box(x + 1, 0, z + 1, x + 6, 0, z + 5, "smooth_stone")
    d.box(x, 5, z, x + 7, 5, z + 6, "flat_roof")
    d.walls(x, 5, z, x + 7, 5, z + 6, "trim")
    d.walls(x, 6, z, x + 7, 6, z + 6, slab("trim"))
    for pz in (z + 2, z + 3, z + 4):
        d.set(x + 7, 3, pz, "glass_pane")
        d.set(x + 7, 2, pz, "glass_pane")
    for px in (x + 4, x + 5):
        d.set(px, 3, z + 6, "glass_pane")
    d.door(x, 1, z + 4, "east")
    d.set(x - 1, 3, z + 4, slab("trim", top=True))
    d.set(x + 3, 5, z + 3, LAMP)
    # Two pumps and their motors
    for pz in (z + 1, z + 3):
        d.set(x + 3, 1, pz, "polished_andesite")
        d.set(x + 4, 1, pz, BLUE)
        d.set(x + 4, 2, pz, slab("polished_andesite"))
        d.set(x + 5, 1, pz, "blast_furnace[facing=west,lit=false]")
        d.set(x + 3, 2, pz, "iron_trapdoor[facing=west,half=bottom,open=true]")
        d.box(x + 6, 1, pz, x + 6, 2, pz, "polished_andesite")
    d.set(x + 1, 1, z + 1, "crafting_table")
    d.loot(x + 1, 1, z + 2, "tools", "south")
    d.set(x + 2, 6, z + 2, "polished_andesite")
    d.set(x + 2, 7, z + 2, slab("polished_andesite"))


pump_house(40, 41)
# Two small tanks for what was mixed into the water
for z in (4, 10):
    d.cylinder(43, 0, z, 2.9, 0, "paving_2")
    d.cylinder(43, 1, z, 2.3, 5, lambda x, y, z: BLUE if y == 4 else WHITE)
    d.cylinder(43, 6, z, 1.5, 6, "smooth_stone")
d.box(43, 1, 7, 43, 1, 7, "polished_andesite")
d.set(43, 2, 7, "lever[face=floor,facing=north]")
d.box(41, 0, 6, 45, 0, 8, "paving_2")
d.box(45, 0, 7, 46, 0, 25, "paving")
for y in range(1, 7):
    d.set(40, y, 10, "ladder[facing=west]")
# A tree, a bench and the bicycles
d.tree(6, 1, 6, 6, 2.8)
d.box(3, 0, 9, 9, 0, 11, "paving")
for x in (5, 6, 7):
    d.set(x, 1, 9, stairs("wood", "north"))
for x in (3, 5, 7):
    d.set(x, 1, 43, "iron_bars[north=true,south=true]")
    d.set(x, 1, 44, "iron_bars[north=true,south=true]")
d.box(2, 0, 42, 17, 0, 46, "paving")
for x in (2, 8):
    d.box(x, 1, 42, x, 3, 42, "trim_wall")
d.box(1, 4, 41, 9, 4, 45, slab("roof"))
for x, z in ((20, 47), (28, 47), (12, 47)):
    d.box(x, 1, z, x, 4, z, "stone_brick_wall")
    d.set(x, 5, z, LAMP)


def paint(y):
    return BLUE if 67 <= y <= 70 else WHITE if y in (65, 66, 71, 72) else rings(y)


legs(d)
shell(d, FOOT, RIM, paint)
basin(d)
deck(d)
riser(d)
lamps(d, (12, 40, 73))
rim_walk(d)
long_ladder(d, (8, 20, 32, 44, 56, 66), RIM)
deck_stair(d)
deck_ladder(d)

# Three rising bars, large enough to be read from the next hill
for i, high in enumerate((5, 9, 13)):
    for x in range(17 + 5 * i, 21 + 5 * i):
        for y in range(38, 38 + high):
            for z in range(C + 8, 48):
                if d.get(x, y, z):
                    d.set(x, y, z, BLUE)

# In the very middle, where every sound comes back: somebody used to play here in the breaks
disc(d, 0, -1, 2.9, "smooth_stone")
disc(d, 0, -1, 1.5, "polished_andesite")
d.set(24, 1, 23, "lectern[facing=south,has_book=true]")
d.set(24, 1, 25, "spruce_stairs[facing=south,half=bottom]")
d.set(22, 1, 24, "note_block")
d.loot(26, 1, 24, "home", "west")
d.set(25, 1, 26, "flower_pot")
d.save()
