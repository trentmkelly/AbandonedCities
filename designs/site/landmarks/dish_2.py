"""A dish under repair: some of its panels lie on trestles below, and a cradle hangs before the gap. Somebody slept in the frame."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, log, slab, stairs
from dish_kit import *

d = Design("dish_2", "Dish under repair", type="dish", size=37, world="site")
CZ = 15
base(d, CZ, "mend")
dish, (level, fz, gate, hatch) = looking_up(d, CZ, legs=(135, 225, 315))         # the fourth leg was in the way of the cradle

# Panels taken out, high on the eastern side, so that one sees the ribs from in front
gone = [at for at in dish.skin if 4.5 <= dish.local(*at)[1] <= 11.5 and (1.0 <= dish.local(*at)[2] <= 4.4 or 5.4 <= dish.local(*at)[2] <= 8 and dish.local(*at)[1] <= 8)]
for at in gone:
    if d.get(*at) and SKIN in d.get(*at):
        d.blocks.pop(at)

# The cradle before the gap, and planks across to it from the bridge
ys, zs = [at[1] for at in gone], [at[2] for at in gone]
cz0 = fz - 6
for x in range(CX + 1, CX + 5):
    d.set(x, level, cz0, slab("spruce", True))
d.clear(CX + 1, level + 1, cz0, CX + 4, level + 3, cz0)
d.box(CX + 5, level, cz0 - 1, CX + 9, level, cz0, slab("spruce", True))
for x in range(CX + 5, CX + 10):
    for z in (cz0 - 1, cz0):
        for y in (level + 1, level + 2):
            d.blocks.pop((x, y, z), None)
    d.set(x, level + 1, cz0 + 1, "spruce_fence"), d.set(x, level, cz0 + 1, slab("spruce", True))
for x in (CX + 5, CX + 9):
    top, back = max((y, z) for a, y, z in dish.skin if a == x)
    d.box(x, top + 1, back - 1, x, top + 1, cz0 + 1, log("spruce_log", "z"))
    for y in range(level + 2, top + 1):
        d.set(x, y, cz0 + 1, chain("y"))
d.loot(CX + 9, level + 1, cz0, "tools", "west")
d.set(CX + 9, level + 1, cz0 - 1, "barrel[facing=up]"), d.set(CX + 9, level + 2, cz0 - 1, "flower_pot")

# The panels on trestles beside the way in, one still on the sawhorses
for x in range(25, 33):
    for z in range(27, 33):
        d.set(x, 0, z, "gravel")
for z in (28, 31):
    d.set(25, 1, z, "spruce_fence"), d.set(30, 1, z, "spruce_fence"), d.set(28, 1, z, "spruce_fence")
d.box(25, 2, 28, 30, 2, 31, slab(SKIN))
d.line(2, 1, 33, 13, 1, 33, SKIN), d.set(1, 1, 33, STEEL), d.set(14, 1, 33, STEEL)          # the leg
for i in range(3):
    d.box(27 + 2 * i, 1, 24, 27 + 2 * i, 3, 26, SKIN)
d.set(32, 1, 29, "stonecutter[facing=west]"), d.set(32, 1, 30, "crafting_table"), d.set(32, 1, 31, "barrel[facing=up]")

# A hammock between the legs of the frame, in the shade of the bowl
z = CZ + 5
for x in range(CX - 4, CX + 4):
    d.set(x, DECK + 2, z, log("spruce_log", "y") if x in (CX - 4, CX + 3) else chain("x") if x in (CX - 3, CX + 2) else "blue_wool" if x == CX + 1 else "light_blue_wool")
for x in (CX - 4, CX + 3):
    d.set(x, DECK + 1, z, log("spruce_log", "y"))
d.set(CX + 4, DECK + 1, z, "barrel[facing=up]"), d.set(CX + 4, DECK + 2, z, "potted_cornflower")
d.save()
