"""One of a dozen dishes, all looking up at the same place in the southern sky. Stairs, a hatch, a ladder and a narrow bridge lead to the receiver."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, log, slab, stairs
from dish_kit import *

d = Design("dish", "Dish", size=37, world="site")
CZ = 15
base(d, CZ, "watch")
dish, (level, fz, gate, hatch) = looking_up(d, CZ)

# Somebody used to eat up here, with the best view in the valley
d.set(CX + 2, level + 1, fz + 1, stairs("birch", "north")), d.set(CX + 2, level + 1, fz, "barrel[facing=up]"), d.set(CX + 2, level + 2, fz, "flower_pot")
d.save()
