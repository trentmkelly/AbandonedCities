"""Where the crew sleeps: under a boat, carried up here and set down keel uppermost on a low wall. Six bunks along the back, a brazier and a card
game left on the table outside, and the bright flags of other people's bridges on the wall, so that it looks cheerful from afar. A ladder in
the stern leads up under the keel, where they hide things from each other.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("held_bunks", "Bunkhouse", type="pillager_hut", size=11, world="outpost", entrance=7)
R = d.random


def trap(kind, facing, half="bottom", open=False):
    """An open one stands against the side it does not face."""
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- the outline of a boat, stern to the west, bow to the east

MID = 3
HALF = {1: 3.2, 2: 3.5, 3: 3.5, 4: 3.5, 5: 3.5, 6: 3.5, 7: 3.1, 8: 2.6, 9: 1.9, 10: 0.9}    # Half its beam, for each x
DEPTH = {1: 4.0, 2: 4.2, 3: 4.4, 4: 4.5, 5: 4.5, 6: 4.5, 7: 4.4, 8: 4.2, 9: 3.6, 10: 2.6}   # How deep the hull is there
GUNWALE = {9: 3, 10: 3}                                          # It dips towards the bow


def inside(x, z):
    return x in HALF and abs(z - MID) < HALF[x]


def top(x, z):
    """The height of the hull above the bottom of layer 4, in half blocks."""
    return max(1, round(2 * DEPTH[x] * math.sqrt(max(0, 1 - (abs(z - MID) / (HALF[x] + 0.3)) ** 2.4))))


hull = [(x, z) for x in HALF for z in range(7) if inside(x, z)]
NEXT = ((1, 0), (-1, 0), (0, 1), (0, -1))
rim = {(x, z) for x, z in hull if not all(inside(x + a, z + b) for a, b in NEXT)}

# ---------------------------------------------------------------- what carries it

for x in (1, 5, 9):
    d.box(x, -5, 10, x, -1, 10, log("wood_log"))
    d.box(x, -1, 1, x, -1, 9, log("wood_beam", "z"))
    for i in range(4):
        d.set(x, i - 5, 9 - i, stairs("wood", "north")), d.set(x, i - 5, 8 - i, stairs("wood", "south", top=True))
for z in (2, 6):
    d.box(0 if z == 6 else 1, -1, z, 10 if z == 6 else 9, -1, z, log("wood_log", "x"))
d.box(3, -3, 2, 3, -2, 2, "iron_chain[axis=y]"), d.set(3, -4, 2, "cauldron")    # Their washing water
d.box(7, -2, 2, 7, -2, 2, "iron_chain[axis=y]"), d.set(7, -3, 2, "hay_block[axis=x]")

# ---------------------------------------------------------------- floor and walls

for x, z in hull:
    d.set(x, 0, z, "wood" if (x, z) in rim else "floor")
d.box(0, 0, 7, 10, 0, 10, lambda x, y, z: "floor" if z % 2 else "wood")
d.set(0, 0, 6, "wood"), d.set(10, 0, 6, "wood"), d.set(9, 0, 6, "wood")
for x, z in rim:
    d.box(x, 1, z, x, 3, z, "wall" if x < 4 else "wood" if x < 7 else "accent")
for x, z in ((1, 0), (4, 0), (7, 0), (1, 6), (4, 6), (7, 6)):
    d.box(x, 1, z, x, 3, z, log("dark_oak_log"))
d.clear(5, 1, 6, 6, 2, 6)
d.box(5, 3, 6, 6, 3, 6, log("dark_oak_log", "x"))
for x, z in ((2, 0), (6, 0), (1, 3), (2, 6), (9, 4)):             # Slits
    d.set(x, 2, z, "iron_bars")

# ---------------------------------------------------------------- the hull

for x, z in hull:
    t = top(x, z)
    y = 4 + (t - 1) // 2
    low = min(top(x + a, z + b) if inside(x + a, z + b) else 0 for a, b in NEXT)
    for up in range(min(4 + max(0, low // 2 - 1), y), y + 1):
        paint = log("wood_beam", "x") if up == 4 else "wood" if up == 5 else "roof"
        d.set(x, up, z, slab("roof") if up == y and t % 2 else paint)
for x, z in ((9, 2), (9, 4), (10, 3)):
    d.set(x, 3, z, log("wood_beam", "x"))
for x in range(1, 9):                                            # The keel
    d.set(x, max(y for y in range(4, 10) if d.get(x, y, 3)), 3, log("wood_beam", "x"))
    d.set(x, max(y for y in range(4, 10) if d.get(x, y, 3)) + 1, 3, slab("wood"))
d.box(0, 8, 3, 0, 9, 3, "wood"), d.set(0, 7, 3, "wood")           # Rudder, and the screw below it
d.set(0, 5, 3, "waxed_copper_block")
for y, z in ((4, 3), (6, 3), (5, 2), (5, 4)):
    d.set(0, y, z, trap("waxed_copper", "west", open=True))
d.box(3, 5, 6, 4, 5, 6, "green_terracotta")                      # A car door over the hole

# ---------------------------------------------------------------- six bunks

for x in (2, 4, 6):
    for y, colour in ((1, ["gray", "brown", "black"][x // 2 - 1]), (3, ["brown", "red", "gray"][x // 2 - 1])):
        d.bed(x, y, 1, "east", colour)
d.set(8, 1, 4, "barrel[facing=up]"), d.set(8, 2, 4, "candle[candles=2,lit=true]")
d.loot(9, 1, 3, "home", "west")
d.set(8, 1, 2, "barrel[facing=up]"), d.set(8, 2, 2, "carved_pumpkin[facing=west]")    # Trophies: a scarecrow's head, a bell
d.set(4, 4, 3, "black_wall_banner[facing=east]"), d.set(4, 4, 5, "bell[attachment=single_wall,facing=south]")
d.set(7, 4, 3, "iron_chain[axis=y]"), d.set(7, 5, 3, "iron_chain[axis=y]"), d.set(7, 6, 3, "iron_chain[axis=y]")
d.set(7, 3, 3, "lantern[hanging=true]")
d.set(4, 1, 5, "barrel[facing=north]"), d.set(4, 2, 5, "decorated_pot")
d.set(7, 1, 5, "crafting_table"), d.set(7, 2, 5, "grindstone[face=floor,facing=east]")
d.set(3, 3, 5, "tripwire_hook[facing=north]"), d.set(2, 3, 5, "tripwire_hook[facing=north]")
d.box(3, 0, 3, 6, 0, 3, "floor"), d.box(4, 1, 3, 6, 1, 3, "red_carpet")

# Up under the keel
for x in (2, 3):
    d.box(x, 4, 2, x, 4, 4, "wood")
d.clear(2, 4, 4, 2, 4, 4)
d.box(2, 1, 4, 2, 4, 4, "ladder[facing=east]")
d.loot(2, 5, 2, "armory", "south"), d.clear(2, 6, 2, 2, 6, 2), d.set(2, 7, 2, "roof")
d.set(3, 5, 2, "gray_wool"), d.set(3, 6, 2, None)

# ---------------------------------------------------------------- outside: the awning, the table, the brazier

for x in range(1, 8):
    cloth = x in (3, 4, 5)
    d.set(x, 4, 7, stairs("gray_wool" if cloth else "roof", "north"))
    d.set(x, 4, 8, None if x == 6 else slab("gray_wool" if cloth else "roof"))
    d.set(x, 3, 9, None if x > 5 else slab("black_wool" if x == 4 else "gray_wool" if cloth else "roof", top=True))
for x, h in ((1, 2), (5, 2)):
    d.box(x, 1, 9, x, h, 9, "dark_oak_fence")
d.box(7, 1, 8, 7, 3, 8, "dark_oak_fence")
for x, colour in ((2, "yellow"), (3, "light_blue"), (4, "lime")):
    d.set(x, 3, 7, f"{colour}_wall_banner[facing=south]")
d.set(3, 1, 8, slab("dark_oak", top=True)), d.set(2, 1, 8, slab("dark_oak", top=True))
d.set(3, 2, 8, "light_weighted_pressure_plate"), d.set(2, 2, 8, "candle[candles=3,lit=true]")
d.set(1, 1, 8, stairs("dark_oak", "west")), d.set(4, 1, 8, stairs("dark_oak", "east"))
d.set(2, 1, 9, None), d.set(3, 1, 10, stairs("dark_oak", "south", top=True))   # One went over backwards
d.set(9, 0, 8, "foundation"), d.set(9, 1, 8, "campfire[facing=south,lit=true,signal_fire=false]")
for x, z, side in ((8, 8, "west"), (10, 8, "east"), (9, 7, "north"), (9, 9, "south")):
    d.set(x, 1, z, trap("iron", side, open=True))

# Railings, sharpened
for x, z, h in ((0, 7, 2), (0, 8, 1), (0, 9, 1), (0, 10, 2), (1, 10, 1), (2, 10, 1), (4, 10, 1), (9, 10, 2), (10, 10, 1), (10, 7, 1), (10, 6, 2)):
    d.box(x, 1, z, x, h, z, "wood_fence")
d.life(3, 1, 4, "pillager")
d.life(7, 1, 9, "pillager")

d.save()
