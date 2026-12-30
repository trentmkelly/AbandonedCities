import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log
from sculpt import *

# A whale dives into the square, and the paving ripples like water
S = 13
d = Design("whales_tail", "Whale's Tail", type="park", size=S, monument=True)
M = 6.5
SKIN = "dark_prismarine"

# The left fluke as seen from the street, one sign for each half block; the right one mirrors it
FLUKE = """
##...........
###..........
#####........
#########....
############.
.###########.
..###########
....#########
......#######
........#####
.........####
..........###""".split()
TOP = 13.5
mask = np.pad(np.array([[c == "#" for c in row + row[::-1]] for row in FLUKE]), 1)


def flukes(x, y, z):
    i = np.clip(np.floor((TOP - y) * 2).astype(int) + 1, 0, mask.shape[0] - 1)
    j = np.clip(np.floor(x * 2).astype(int) + 1, 0, mask.shape[1] - 1)
    out = np.abs(x - M)
    middle = 6.9 + (y - 10) * .25 + out ** 2 * .03  # the tips curl towards the street
    return np.where(mask[i, j], np.abs(z - middle) - np.interp(out, [0, 2, 6.5], [1.1, .75, .5]), 1.0)


stem = curve([(M, -1, 3.4), (M, 2.5, 4.9), (M, 6, 6.2), (M, 9.4, 6.8)], [3.3, 2.7, 1.5, 1.1])

# Water where he broke through, one high wave around it, and a low one beyond
for x in range(S):
    for z in range(S):
        dx, dz = x - 6, z - 6
        r = math.hypot(dx, dz)
        d.set(x, 0, z, "water" if r < 3.7 else "paving_2" if 4.6 <= r < 5.6 else "paving")
        d.set(x, -1, z, "trim")
        inwards = ("west" if dx > 0 else "east") if abs(dx) > abs(dz) else ("north" if dz > 0 else "south")
        if 3.7 <= r < 4.6:
            d.set(x, 1, z, stairs("trim", inwards))
        elif 5.6 <= r < 6.4:
            d.set(x, 1, z, slab("trim"))
carve(d, [(union(stem, flukes), SKIN)], 0, 14)
d.save()
