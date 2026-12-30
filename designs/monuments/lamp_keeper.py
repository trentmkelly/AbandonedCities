import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log
from sculpt import *

# A hooded figure holds out a lantern that has gone out
S = 11
C = 5
M = 5.5
d = Design("lamp_keeper", "The Lamp Keeper", type="park", size=S, monument=True)
STONE, DARK = "trim", "polished_blackstone"
B = 3  # the figure stands on this layer

COPPER = "waxed_oxidized_cut_copper"

# Rough steps in a ring of setts, so that the smooth cloak stands out from them
d.box(0, 0, 0, 10, 0, 10, lambda x, y, z: "cobbles" if math.hypot(x - C, z - C) < 5.6 else "paving")
d.cylinder(C, 1, C, 4.6, 1, slab("cobbles"))
d.cylinder(C, 1, C, 3.7, 1, "accent")
d.cylinder(C, 2, C, 3.7, 2, slab("cobbles"))
d.cylinder(C, 2, C, 2.9, 2, "accent")
d.box(2, 1, 8, 2, 2, 8, "accent")

Z = 5.0


def cloak(x, y, z):
    """A long cloak: wide at the hem, narrow at the waist, falling from broad shoulders."""
    h = y - B
    rx = np.interp(h, [0, .5, 2, 6, 9, 11.4, 12.4, 13.2], [3.4, 3.1, 2.5, 2.0, 2.0, 2.6, 2.4, 1.2])
    rz = np.interp(h, [0, .5, 2, 6, 9, 11.4, 12.4, 13.2], [3.0, 2.7, 2.2, 1.6, 1.6, 1.6, 1.5, 1.1])
    train = np.interp(h, [0, 3, 8], [.8, .3, 0])  # it trails behind him
    zz = np.where(z < Z, (z - Z) / (rz + train), (z - Z) / rz)
    return np.maximum((np.hypot((x - M) / rx, zz) - 1) * 2, np.maximum(-h, h - 13.2))


hood = blend(.5, egg((M, B + 14.1, Z), (1.7, 2.0, 1.75)), limb((M, B + 15.2, Z - .3), (M, B + 15.3, Z - 1.9), 1.0, .55), limb((M, B + 12.6, Z - 1), (M, B + 14, Z - .8), 1.6, 1.5))
sleeve = union(limb((M + 1.9, B + 11.5, Z), (M + 3.0, B + 10.2, Z + 1.4), 1.05), limb((M + 3.0, B + 10.2, Z + 1.4), (M + 3.0, B + 11.6, Z + 3.6), 1.0, .95),
               limb((M + 3.0, B + 10.3, Z + 2.8), (M + 3.0, B + 8.6, Z + 2.9), .9, .5))
hand = limb((M + 3.0, B + 11.6, Z + 3.6), (M + 3.0, B + 11.6, Z + 5.0), .5)
other = union(limb((M - 1.9, B + 11.5, Z), (M - 3.1, B + 9.4, Z + 1.0), 1.0), limb((M - 3.1, B + 9.4, Z + 1), (M - 3, B + 9.6, Z + 2.9), .95, .6),
              limb((M - 3.1, B + 9.0, Z + 1.6), (M - 3.1, B + 7.4, Z + 1.7), .8, .5))
carve(d, [(cloak, STONE), (hood, STONE), (union(sleeve, other, hand), STONE)], B, B + 19)

# Nobody in the hood
for y in (B + 13, B + 14):
    for z in range(10, 4, -1):
        if d.get(C, y, z) is not None and z > 5:
            d.clear(C, y, z, C, y, z)
    d.set(C, y, 5, DARK)

# The lantern, on a chain from his hand
LX, LZ = 8, 9
d.set(LX, 13, LZ, "iron_chain[axis=y]")
d.set(LX, 12, LZ, COPPER)
for facing, (dx, dz) in SIDES.items():
    d.set(LX + dx, 12, LZ + dz, slab(COPPER))
    for y in (10, 11):
        d.set(LX + dx, y, LZ + dz, f"waxed_oxidized_copper_trapdoor[facing={facing},half=bottom,open=true]")
d.box(LX, 10, LZ, LX, 11, LZ, "redstone_lamp")
d.set(LX, 9, LZ, slab(COPPER, top=True))

# The staff
d.box(2, 3, 8, 2, 20, 8, "trim_wall")
d.set(2, 21, 8, COPPER)
d.set(2, 22, 8, slab(COPPER))

# Candles that people left at his feet, burnt out
for x, colour, n in ((2, "white", 2), (3, "white", 4), (4, "red", 1), (6, "white", 3), (8, "white", 1)):
    d.set(x, 1, 10, f"{colour}_candle[candles={n},lit=false]")
d.set(7, 1, 10, "potted_dead_bush")
d.save()
