"""The ski teacher's chalet: a wall of cups, a workshop for skis at the side, and a row of very short ones for the smallest."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *

d = plot("chalet_3", "Ski teacher's chalet", type="chalet")

# ---------------------------------------------------------------- Base. The cellar was blasted for bottles and is no bigger than that
d.box(1, -4, 1, 15, 0, 13, "foundation")
d.box(1, 0, 12, 15, 0, 13, "paving_2")
d.box(5, 0, 14, 7, 0, 16, "cobbles")
shell(d, 2, 2, 10, 11, [5], 8)
cellar(d, 4, 3, 9, 6)

# ---------------------------------------------------------------- The ski room at the side, under a roof of its own
d.box(11, 0, 4, 14, 0, 11, "cobbles")
d.walls(11, 1, 4, 15, 4, 11, lambda x, y, z: "foundation" if y == 1 else "wood")
d.box(10, 1, 4, 10, 4, 11, "wall")
d.box(12, 1, 11, 14, 3, 11, "air")
for x in (11, 15):
    for z in (4, 11):
        d.box(x, 1, z, x, 4, z, log())
d.box(12, 4, 11, 14, 4, 11, log(axis="x"))
for x in range(11, 17):
    h, full = 5 + (16 - x) // 2, (16 - x) % 2 == 1
    for z in range(3, 13):
        name = "wood" if z in (3, 12) else "roof"
        d.set(x, h, z, name if full else slab(name))
        if 3 < z < 12 and 5 < z + x % 3 < 10:
            d.set(x, h, z, "roof")
            d.set(x, h + 1, z, "snow_block" if full else "snow[layers=5]")
    for z in (4, 11):
        for y in range(5, h):
            if x < 16:
                d.set(x, y, z, "wood")

# ---------------------------------------------------------------- Roof
roof = Roof(d, 0, 0, 12, 14, 8)
roof.gable(2, 2, 10, 9)
roof.gable(11, 2, 10, 9)
roof.beams([2, 6, 10])
roof.beams([4, 8], 12, 13)
for z in (0, 14):
    d.set(6, 12, z, "wood_fence")

# ---------------------------------------------------------------- Stairs
flight(d, 5, -3, 3, "east", 4, "cobblestone", "foundation")
flight(d, 4, 1, 3, "east", 5, clear=4)
d.box(4, 1, 4, 8, 1, 4, "wood")
for x in range(5, 9):
    d.box(x, 2, 4, x, x - 4, 4, "wood")
d.box(4, 6, 4, 8, 6, 4, "wood_fence")

# ---------------------------------------------------------------- Front
doorway(d, "south", 11, 6)
window(d, "south", 11, 3, 4, 2, 3, box=True)
window(d, "south", 11, 8, 9, 2, 3, box=True)
balcony(d, "south", 11, 1, 11, 5, posts=(4, 8))
d.door(6, 6, 11, "north", "wood")
d.set(6, 8, 11, CREAM)
window(d, "south", 11, 4, 4, 6, 7, frame=None, sill=False)
window(d, "south", 11, 8, 8, 6, 7, frame=None, sill=False)
lamp(d, 6, 4, 12)
for i, colour in enumerate(("red", "yellow", "light_blue", "lime", "orange", "red", "light_blue")):     # Short skis for short people, along the terrace
    if i not in (2, 3, 4):
        ski(d, 2 + i * 1 + (1 if i > 4 else 0), 1, 13, colour, 1)
for z1, z2 in ((5, 6), (8, 9)):
    window(d, "west", 2, z1, z2, 2, 3)
    window(d, "west", 2, z1, z2, 7, 7, frame=None)
window(d, "north", 2, 9, 9, 2, 3)
window(d, "north", 2, 5, 7, 7, 8, frame=None)
window(d, "east", 15, 7, 8, 2, 3, frame=None)
firewood(d, 1, 3, 1, 4, 1, 3, "x")
firewood(d, 3, 1, 7, 1, 1, 2, "z")
for x in (3, 9):                                                  # Crossed above the door once; now they hold the flag cord
    d.box(x, 6, 13, x, 7, 13, "wood_fence")
    d.set(x, 8, 13, "red_wool" if x == 3 else "white_wool")

# ---------------------------------------------------------------- The room: cups all along the east wall, one of them taken down to be polished
for z in range(6, 11):
    d.set(9, 1, z, "wood" if z % 2 else "barrel[facing=west]")
    for y in (2, 3):
        d.set(9, y, z, slab("wood", top=True) if y == 3 else "air")
CUPS = ["yellow_candle[candles=1,lit=false]", "bell[attachment=floor,facing=west]", "yellow_candle[candles=3,lit=false]", None, "decorated_pot[facing=west]"]
HIGH = ["decorated_pot[facing=west]", "yellow_candle[candles=2,lit=false]", "potted_dandelion", "yellow_candle[candles=4,lit=false]", "bell[attachment=floor,facing=west]"]
for i in range(5):
    d.set(9, 2, 6 + i, CUPS[i])
    d.set(9, 4, 6 + i, HIGH[i])
d.set(6, 1, 7, "wood_fence")
d.set(6, 2, 7, "yellow_candle[candles=2,lit=false]")               # This one
d.set(7, 1, 7, "wood_fence")
d.set(7, 2, 7, "white_carpet")
d.set(6, 1, 8, stairs("wood", "south"))
d.set(7, 1, 6, stairs("wood", "north"))
stove(d, 4, 1, 6, "east", tile="red_glazed_terracotta", rim="red_terracotta", top="smooth_sandstone_slab[type=bottom]")
d.box(3, 3, 7, 3, 10, 7, "foundation")
chimney(d, 2, 6, 3, 7, 9, 13)
d.box(3, 1, 8, 4, 1, 8, slab("wood", top=True))
d.set(3, 2, 8, "white_carpet")
d.set(3, 1, 5, "smoker[facing=east,lit=false]")
d.set(3, 1, 4, "barrel[facing=east]")
d.set(3, 2, 4, "flower_pot")
d.loot(3, 1, 3, "kitchen", "south")
boots(d, [(3, 10), (4, 10), (7, 10)])
d.box(5, 1, 9, 7, 1, 9, "red_carpet")
d.set(6, 4, 8, LAMP)

# ---------------------------------------------------------------- Under the roof: one room, one bed, and a guest bed for the champion
d.bed(3, 6, 9, "south", "red")
d.bed(9, 6, 9, "south", "white")
d.set(4, 6, 10, "barrel[facing=up]")
d.set(4, 7, 10, "white_candle[candles=2,lit=false]")
d.box(5, 6, 6, 7, 6, 9, "red_carpet")
d.box(6, 6, 7, 6, 6, 8, "white_carpet")
d.set(3, 6, 5, "barrel[facing=east]")
d.set(9, 6, 6, "lectern[facing=west]")
d.set(9, 6, 7, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_5_occupied=true]")
d.loot(9, 6, 5, "home", "west")
d.set(3, 6, 4, "loom[facing=east]")
ski(d, 3, 6, 3, "orange")
d.set(6, 9, 6, LAMP)

# ---------------------------------------------------------------- The ski room: racks, a bench for waxing, straps
for i, colour in enumerate(("red", "blue", "white", "orange", "light_blue", "black")):
    ski(d, 11, 1, 5 + i, colour)
    d.set(11, 3, 5 + i, slab("wood", top=True))
d.box(14, 1, 5, 14, 1, 9, slab("wood", top=True))
d.set(14, 2, 5, "orange_candle[candles=3,lit=false]")
d.set(14, 2, 7, "red_carpet")
d.set(14, 2, 6, "red_carpet")
d.set(14, 2, 9, "grindstone[face=floor,facing=west]")
d.set(12, 1, 5, "anvil[facing=west]")
d.loot(13, 1, 5, "tools", "south")
d.set(13, 5, 7, LAMP)

# ---------------------------------------------------------------- The cellar
d.box(4, -3, 6, 9, -3, 6, "barrel[facing=north]")
for x in (4, 6, 7, 9):
    d.set(x, -2, 6, "barrel[facing=north]")
d.set(5, -2, 6, "green_candle[candles=3,lit=false]")
d.set(8, -2, 6, "green_candle[candles=4,lit=false]")
d.set(4, -3, 3, "barrel[facing=up]")
d.loot(4, -3, 4, "treasure", "east")
d.set(7, 0, 5, LAMP)

# ---------------------------------------------------------------- Outside: gates for the beginners
for x, colour in ((10, "red"), (14, "blue")):
    for side in (0, 2):
        d.box(x + side, 1, 15, x + side, 3, 15, "wood_fence")
    d.set(x + 1, 3, 15, colour + "_wool")
roof.cover(4)
drifts(d, lambda x, z: 5 <= x <= 7 and z > 13 or 11 < x < 15 and z < 12)
d.save()
