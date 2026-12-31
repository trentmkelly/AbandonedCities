"""A house for one, which has turned its back. Its window, its chair and its lamp are all on the far side."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../landmarks")]
from kit import Design, SIDES, log, opposite, slab, stairs
from rimwork import *

S, C, M = 9, 4, 5                               # M: the middle of the house, from north to south
d = Design("hermit", "House for one", type="islet", size=S, monument=True, world="end")

d.box(0, 0, 0, 8, 0, 8, "grass")
for x, z in ((4, 8), (3, 8), (2, 8), (1, 8), (1, 7), (0, 7), (0, 6), (1, 6), (0, 5), (1, 5), (0, 4), (0, 3), (1, 3), (1, 2), (2, 1), (3, 1), (4, 1), (5, 1), (4, 2)):
    d.set(x, 0, z, "paving" if (x + z) % 3 else "paving_2")
# ---- Walls that lean out as they rise
d.box(2, 0, 3, 6, 0, 7, "foundation")
d.box(3, 0, 4, 5, 0, 6, "floor")
d.walls(2, 1, 3, 6, 5, 7, "wall")
for x in (2, 6):
    for z in (3, 7):
        d.box(x, 1, z, x, 5, z, "trim")
        d.set(x + (1 if x > 4 else -1), 1, z, stairs("trim", "west" if x > 4 else "east"))
for x, z, side in ring_of(1, 2, 7, 8):
    d.set(x, 5, z, stairs("trim", opposite(side), top=True))
# ---- The hood
for x, z, side in ring_of(1, 2, 7, 8):
    d.set(x, 6, z, stairs("roof", opposite(side)))
for x, z in ((1, 2), (7, 2), (1, 8), (7, 8)):
    d.set(x, 6, z, "roof")
    d.set(x, 7, z, slab("roof"))
for x, z, side in ring_of(2, 3, 6, 7):
    d.set(x, 6, z, "roof")
    d.set(x, 7, z, "roof")
    d.set(x, 8, z, stairs("roof", opposite(side)))
for x, z, side in ring_of(3, 3, 5, 6):          # From here on it leans away from the bridge
    d.set(x, 8, z, "roof")
    d.set(x, 9, z, "roof")
    d.set(x, 10, z, stairs("roof", opposite(side)))
d.box(4, 9, 4, 4, 10, 5, "roof")
d.box(4, 10, 3, 4, 12, 4, "roof")
d.set(4, 11, 5, stairs("roof", "north"))
d.set(4, 12, 4, stairs("roof", "north"))
d.set(4, 13, 3, stairs("roof", "north"))
d.box(4, 12, 2, 4, 13, 2, "roof")
d.set(4, 12, 3, "roof")
d.set(4, 11, 2, stairs("roof", "south", top=True))
d.set(4, 13, 1, slab("roof"))
d.set(4, 12, 1, "roof")
d.box(4, 8, 1, 4, 11, 1, "iron_chain[axis=y]")
d.set(4, 7, 1, "lamp")
d.box(3, 6, 4, 5, 7, 6, "air")
d.clear(3, 6, 4, 5, 7, 6)
# ---- The door is on the side, and taller than it looks
d.clear(2, 1, 5, 2, 3, 5)
d.box(1, 1, 4, 1, 3, 4, "trim_wall")
d.box(1, 1, 6, 1, 3, 6, "trim_wall")
d.box(1, 4, 4, 1, 4, 6, stairs("roof", "east"))
d.box(2, 1, 4, 2, 4, 4, "trim")
d.box(2, 1, 6, 2, 4, 6, "trim")
d.set(2, 4, 5, "trim")
# The one window
round_window(d, 4, 3, 3, "north", 1, deep=0, glass="purple_stained_glass")
d.set(4, 1, 2, None)
d.clear(4, 1, 2, 4, 1, 2)
# What everybody sees who comes over the bridge: a wall, and something to put on before knocking
d.box(3, 2, 7, 5, 4, 7, "accent")
d.set(5, 3, 8, slab("trim", top=True))
d.set(5, 4, 8, "carved_pumpkin[facing=south]")
d.set(4, 5, 7, "trim")
# ---- One bed, one hook, one cup
d.box(5, 1, 4, 5, 1, 6, slab("wood", top=True))
d.set(5, 1, 4, "white_wool")
d.set(5, 2, 4, "white_carpet")
d.box(5, 2, 5, 5, 2, 6, "purple_carpet")
d.loot(4, 1, 6, "home", "north")
d.set(3, 1, 6, "barrel[facing=up]")
d.set(3, 2, 6, "flower_pot")
d.set(3, 4, 6, slab("wood", top=True))
d.set(4, 4, 6, slab("wood", top=True))
d.set(3, 5, 6, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]")
d.set(4, 5, 6, "sand")
d.set(3, 1, 4, "smoker[facing=south,lit=false]")
d.set(3, 2, 4, "decorated_pot")
d.set(5, 4, 5, "tripwire_hook[facing=west]")
d.set(4, 7, 5, "lamp")
# ---- Outside, on the far side: the chair, and company
d.set(5, 1, 1, stairs("wood", "south"))
d.set(6, 1, 1, "wood_fence")
d.set(6, 2, 1, "white_candle[candles=1,lit=false]")
chorus(d, 1, 0, 1, (("east", 3), ("north", 2)), 4)
d.set(7, 1, 0, "trim_wall")
d.set(8, 1, 1, "trim_wall")
d.set(8, 1, 7, "trim_wall")
d.set(8, 0, 4, "sand")
d.save()
