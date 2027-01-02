"""The mast that stands every sixty steps from the power station to the city.

Four feet, a lattice that leans in, three pairs of arms of which the middle one is the widest, and a ladder up the middle.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design
from grid_kit import *


def mast(d, heads=((25, {4: (2, 3)}), (31, {7: (0, 5)}), (37, {5: (1, 4)})), top=39, peak=True):
    """The whole standard mast. `heads` are its arms: the layer, and for each distance from the middle the wires that hang there, west and east."""
    c = d.size // 2
    feet(d, c, c, 5)
    half = lattice(d, c, c, [(1, 5.2), (21, 1), (top, 1)], top, [1, 11, 16, 21], upper="andesite_wall", upper_from=22, ring=None)
    for y, k in ((11, 3), (16, 2), (21, 1)):                      # Rings where the legs step in
        for u in range(-k + 1, k):
            for s in (-1, 1):
                d.set(c + u, y, c + s * k, STEEL if y != 16 else "andesite_wall")
                d.set(c + s * k, y, c + u, STEEL if y != 16 else "andesite_wall")
    for y in range(22, top + 1):                                  # The slender part: a zigzag
        for side, (dx, dz) in SIDES.items():
            if y % 2 == 0 or dx == 0:
                d.set(c + dx, y, c + dz, plate(side))
    for y, wires in heads:
        reach = max(wires)
        for x in range(c - 1, c + 2):
            for z in (c - 1, c + 1):
                d.set(x, y, z, STEEL)
        for s in (-1, 1):
            d.clear(c + s, y + 1, c, c + s, y + 2, c)
        arm(d, c, c, y, reach)
        for far, (west, east) in wires.items():
            d.set(c - far, y, c, STEEL)
            d.set(c + far, y, c, STEEL)
            insulator(d, c - far, y, c, number=west)
            insulator(d, c + far, y, c, number=east)
    if peak:
        for dx, dz in SIDES.values():
            d.set(c + dx, top + 1, c + dz, STEEL)
        d.set(c, top + 1, c, STEEL)
        d.set(c, top + 2, c, LAMP)
        d.set(c, top + 3, c, ROD)
    climb(d, c, c, 1, heads[-1][0])
    for y in (11, 16):                                            # Resting places
        k = half[y] - 1
        deck(d, c - k, c - k, c + k, c + k, y)
        rail(d, c - k, c - k, c + k, c + k, y + 1)
    for s in (-1, 1):                                             # The company's colours, at eye height
        d.set(c + s * half[3], 3, c + half[3], BLUE)
        d.set(c + s * half[4], 4, c + half[4], WHITE)
    return half


if __name__ == "__main__":
    d = Design("pylon_tall", "Pylon", size=15, world="site")
    mast(d)
    d.save()
