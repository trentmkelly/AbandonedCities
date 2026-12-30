import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log
from sculpt import *

# A galleon in full sail on a column. A ladder inside leads up through a hatch to her deck
S = 13
C = 6
d = Design("ship_column", "The Voyage", type="plaza", size=S, monument=True)
SAIL = "smooth_quartz"


def far(x, z):
    return max(abs(x - C), abs(z - C))


def ringed(r, y, material="trim", top=False, cut=0):
    """A square ring of stairs that climb inwards, or an overhanging cornice if `top`. `cut` blocks are left off its corners."""
    for i in range(-r + cut, r - cut + 1):
        for facing, (dx, dz) in SIDES.items():
            side = facing
            d.set(C - dx * r + abs(dz) * i, y, C - dz * r + abs(dx) * i, stairs(material, side, top=top))


def disc(r, y, block):
    d.cylinder(C, y, C, r, y, block)


# A compass rose in the paving
d.box(0, 0, 0, 12, 0, 12, "paving")
for x in range(S):
    for z in range(S):
        a, b = abs(x - C), abs(z - C)
        if a == 0 or b == 0 or a == b:
            d.set(x, 0, z, "paving_2")

# Two steps and the pedestal, with a small room in it
d.box(1, 1, 1, 11, 1, 11, "trim")
ringed(5, 1)
d.box(2, 2, 2, 10, 2, 10, "trim")
ringed(4, 2)
d.box(3, 3, 3, 9, 7, 9, "accent")
for x in (3, 9):
    for z in (3, 9):
        d.box(x, 3, z, x, 7, z, "trim")
ringed(4, 7, top=True)
d.box(3, 7, 3, 9, 7, 9, "trim")
ringed(3, 8)
d.clear(5, 3, 5, 7, 6, 7)
d.clear(6, 3, 8, 6, 4, 9)
d.set(6, 5, 9, stairs("trim", "south", top=True))
d.door(6, 3, 8, "north", open=True)

# Copper tablets on the sides without a door
for x, y in ((5, 5), (6, 5), (7, 5), (5, 4), (6, 4), (7, 4)):
    d.set(x, y, 3, "waxed_oxidized_chiseled_copper")
    d.set(3, y, x, "waxed_oxidized_chiseled_copper")
    d.set(9, y, x, "waxed_oxidized_chiseled_copper")

# The shaft: a square with notched corners, a band halfway, and a capital
TOP = 17
d.box(4, 8, 4, 8, TOP, 8, "trim")
for y in range(10, TOP - 1):
    if y != 13:
        for x in (4, 8):
            for z in (4, 8):
                d.clear(x, y, z, x, y, z)
for z, side in ((3, "south"), (9, "north")):
    d.box(5, 13, z, 7, 13, z, stairs("trim", side, top=True))
for x, side in ((3, "east"), (9, "west")):
    d.box(x, 13, 5, x, 13, 7, stairs("trim", side, top=True))
ringed(3, TOP, top=True)

# The hull. Her bow points west
KEEL, DECK = TOP + 1.0, TOP + 5.0
beam = lambda x: np.interp(x, [1.5, 2.5, 4, 6, 10, 13], [.3, 1.4, 2.3, 2.6, 2.5, 2.1])
rail = lambda x: np.interp(x, [1.5, 3.9, 4, 8.9, 9.0, 13], [2.5, 2.0, 1.0, 1.0, 3.0, 3.5]) + DECK
keel = lambda x: np.interp(x, [1.5, 2.5, 4, 10, 13], [3.0, 1.2, 0, 0, 2]) + KEEL


def hull(x, y, z):
    up = np.clip((y - keel(x)) / (DECK - keel(x)), 0, 1.5)
    half = beam(x) * np.minimum(.4 + .75 * np.sqrt(up), 1)
    return np.maximum(np.maximum(np.abs(z - 6.5) - half, y - rail(x)), np.maximum(keel(x) - y, 1.5 - x))


hold = lambda x, y, z: np.maximum(np.maximum(np.abs(z - 6.5) - 1.5, np.maximum(4 - x, x - 9)), DECK - y)
waves = lambda x, y, z: np.maximum(y - KEEL - .7 - .8 * np.sin(x * 1.25 + 1.2), np.hypot((x - 6.5) / 1.35, z - 6.5) - 3.6)
carve(d, [(waves, "trim"), (minus(hull, hold), "wood")], TOP + 1, TOP + 9)


def sail(x0, z_half, low, high, belly):
    """A square sail, full of wind: flat at the back, round in front."""
    middle, tall = (low + high) / 2, (high - low) / 2

    def field(x, y, z):
        v = np.clip((y - middle) / tall, -1, 1)
        h = np.clip((z - 6.5) / z_half, -1, 1)
        front = x0 - .5 - belly * (1 - v ** 4) * (1 - .7 * h ** 2)
        return np.maximum(np.maximum(np.maximum(front - x, x - x0), np.abs(y - middle) - tall), np.abs(z - 6.5) - z_half)
    return field


sails = []
D = int(DECK)
MASTS = ((4, D + 11, ((3.5, 3, 6, 1.6), (2.5, 6.5, 9, 1.2), (1.5, 9.5, 11, .7))),
         (7, D + 14, ((4.5, 2.5, 6.5, 1.8), (3.5, 7, 10, 1.4), (2.5, 10.5, 12.5, 1.0))),
         (10, D + 10, ((2.5, 5, 7, 1.2), (1.5, 7.5, 9, .8))))
for mast, top, rows in MASTS:
    for half, low, high, belly in rows:
        sails.append((sail(mast + .5, half, D + low, D + high, belly), SAIL))
carve(d, sails, D, D + 16)
for mast, top, _ in MASTS:
    d.box(mast, D, C, mast, top - 1, C, "wood_beam[axis=y]")
    d.set(mast, top, C, "wood_fence")
    d.set(mast, top + 1, C, slab("red_concrete"))
    d.set(mast - 1, top + 1, C, slab("red_concrete"))
# Bowsprit and jib
d.set(1, D + 2, C, stairs("wood", "west", top=True))
d.set(0, D + 3, C, slab("wood"))
for i, high in enumerate((4, 5, 7)):
    d.box(i + 1, D + 3, C, i + 1, D + high, C, SAIL)
    d.set(i + 1, D + high, C, stairs(SAIL, "east"))
# Stern windows
for z in (5, 6, 7):
    d.set(12, D + 1, z, "tinted_glass")

# The way up
for y in range(3, D):
    d.set(5, y, 6, "ladder[facing=east]")
d.set(5, D - 1, 6, "wood_trapdoor[facing=east,half=top,open=true]")
d.loot(8, D, 6, "treasure", "west")
d.save()
