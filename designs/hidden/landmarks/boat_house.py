"""Round boats, woven like baskets. The largest has been turned over and is the roof. The lanterns were to go out on the lake tonight.

  Under it   one boat with its ribs still bare, one that waits for its tar, one hung up to dry
  Outside    one that floats, with the first lights already in it
  Hanging    a fish made of light, finished as far as the tail
  Below      last year's lanterns, and what the builder did not want to be asked about
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, ".."), os.path.join(HERE, "../../monuments")]
from kit import Design, SIDES, opposite, slab, stairs
from sculpt import both, carve, egg, half_space, limb, minus, np, ring, union
from warm import *

S, C = 13, 6
d = Design("boat_house", "Boat house", type="garden", size=S, world="hidden")
CELLS = [(x, z) for x in range(S) for z in range(S)]
far = lambda x, z: math.hypot(x - C, z - C)
POND = (9.4, 2.4, 3.5)
pond = lambda x, z: math.hypot(x - POND[0], z - POND[1])


def boat(x, y, z, material="wood", seat_="wood", bare=False):
    """A round boat, three blocks wide, whose middle is here."""
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx == dz == 0:
                d.set(x, y, z, slab(seat_))
            elif bare:
                d.set(x + dx, y, z + dz, "wood_fence" if dx and dz else slab(material))
            else:
                side = ("east" if dx > 0 else "west") if dx else ("south" if dz > 0 else "north")
                d.set(x + dx, y, z + dz, stairs(material, side))


# ---------------------------------------------------------------------------- Ground, deck and water
for x, z in CELLS:
    r = far(x, z)
    d.set(x, 0, z, "wood" if r <= 5.6 else "paving" if abs(x - C) <= 1 and z > C else "grass")
    if 5.0 < r <= 5.6:
        d.set(x, 0, z, "trim")
for x, z in CELLS:
    if pond(x, z) <= POND[2]:
        d.box(x, -2, z, x, 0, z, "water")
        d.set(x, -3, z, "clay" if (x + z) % 3 else "gravel")
        for dx, dz in SIDES.values():
            a, b = x + dx, z + dz
            if 0 <= a < S and 0 <= b < S and pond(a, b) > POND[2]:
                d.box(a, -3, b, a, -1, b, "cobbles")
                if d.get(a, 0, b) == "grass":
                    d.set(a, 0, b, "cobbles")

# ---------------------------------------------------------------------------- The roof is a boat upside down
RIM = 6
M = 6.5
hull = minus(egg((M, RIM + .4, M), (6.5, 4.7, 6.5)), egg((M, RIM - .2, M), (5.5, 4.2, 5.5)))
hull = both(hull, half_space((M, RIM, M), (0, -1, 0)))
bands = both(minus(egg((M, RIM + .4, M), (6.75, 4.9, 6.75)), egg((M, RIM, M), (5.6, 4.3, 5.6))), half_space((M, RIM, M), (0, -1, 0)),
             lambda x, y, z: np.minimum(np.abs(x - M), np.abs(z - M)) - .5)
gunwale = ring((M, RIM + .5, M), 6.1, .6, wide=.5)
carve(d, [(hull, "wood"), (bands, "roof"), (gunwale, "roof")], RIM, 12, only_full=())
# What was once its bottom has become a garden
for x, z in CELLS:
    r = far(x, z)
    top = max((y for y in range(RIM, 13) if d.get(x, y, z)), default=None)
    if r <= 2.3 and top:
        d.set(x, top, z, "grass")
        d.set(x, top + 1, z, "short_grass" if (x, z) != (C, C) else "flowering_azalea")
        if (x + 2 * z) % 4 == 1:
            d.set(x, top + 1, z, "azalea" if x % 2 else "torchflower")
POSTS = []
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    x, z = C + round(5.3 * math.cos(a)), C + round(5.3 * math.sin(a))
    POSTS.append((x, z))
    deep = -2 if pond(x, z) <= POND[2] else 1
    d.box(x, deep, z, x, RIM - 1, z, "wood_log[axis=y]")
    d.set(x, 1, z, "trim") if deep == 1 else None
    for side, (dx, dz) in SIDES.items():
        if far(x + dx, z + dz) <= 6.45:
            free(d, x + dx, RIM - 1, z + dz, stairs("wood", opposite(side), top=True))

# ---------------------------------------------------------------------------- Boats
boat(9, 0, 2, "wood", "wood")
d.set(9, 1, 2, "candle[candles=3,lit=true]")
d.set(8, 1, 1, "honeycomb_block")
d.set(10, 1, 3, None)
d.set(12, 1, 2, "lily_pad") if d.get(12, 0, 2) == "water" else None
d.set(8, 1, 5, "lily_pad") if d.get(8, 0, 5) == "water" else None
for x, z in ((11, 5), (12, 0)):
    if d.get(x, 0, z) == "water":
        d.set(x, 1, z, "lily_pad")
# On trestles, bare ribs
d.set(2, 1, 5, "wood_fence")
d.set(4, 1, 5, "wood_fence")
d.set(2, 1, 7, "wood_fence")
d.set(4, 1, 7, "wood_fence")
boat(3, 2, 6)
for z in (5, 6, 7):                                                  # One side of it is nothing but ribs yet
    d.set(4, 2, z, "wood_fence")
d.set(3, 2, 7, slab("wood"))
# Upside down, with a pot of tar beside it
for dx in (-1, 0, 1):
    for dz in (-1, 0, 1):
        side = ("west" if dx > 0 else "east") if dx else ("north" if dz > 0 else "south")
        d.set(9 + dx, 1, 8 + dz, slab("wood", top=True) if dx == dz == 0 else stairs("wood" if dx > 0 or dz > 0 else "blackstone", side))
d.set(9, 2, 8, "black_carpet")
d.set(7, 1, 10, "campfire[facing=south,lit=true]")
d.set(7, 2, 10, "cauldron")
# And one that is ready, out on the grass
boat(11, 1, 11, "wood", "roof")
d.set(11, 2, 11, "orange_carpet")

# ---------------------------------------------------------------------------- The fish: five blocks long, for the bow of the first boat
FY = 5
FISH = {(3, 0): "orange_stained_glass", (4, 0): BULB, (5, 0): BULB, (6, 0): "yellow_stained_glass", (2, 0): "honeycomb_block",
        (3, 1): "orange_stained_glass", (4, 1): "orange_stained_glass", (5, 1): "yellow_stained_glass", (4, -1): "yellow_stained_glass", (3, -1): "orange_stained_glass", (5, -1): "orange_stained_glass",
        (7, 0): "bamboo_fence", (8, 0): "bamboo_fence", (8, 1): "bamboo_fence", (8, -1): "bamboo_fence", (7, 1): "bamboo_fence", (4, 2): "resin_brick_slab[type=bottom]"}
for (x, dy), block in FISH.items():
    d.set(x, FY + dy, 6, block)
for x in (3, 7):
    for y in range(FY + (2 if x != 4 else 3), 12):
        if d.get(x, y, 6) is not None:
            break
        d.set(x, y, 6, "iron_chain[axis=y]")

# ---------------------------------------------------------------------------- The bench where they make the lights
d.box(3, 1, 9, 5, 1, 9, "mangrove_slab[type=top]")
d.set(3, 2, 9, "candle[candles=2,lit=true]")
d.set(4, 2, 9, "orange_carpet")
d.set(5, 2, 9, "potted_torchflower")
d.set(4, 1, 10, stairs("mangrove", "south"))
d.set(2, 1, 8, "orange_wool")
d.set(2, 2, 8, "yellow_carpet")
d.loot(1, 1, 5, "workshop", "east") if far(1, 5) <= 5.6 and d.get(1, 1, 5) is None else None
d.loot(10, 1, 6, "home", "west") if d.get(10, 1, 6) is None else None
d.set(5, 1, 2, "barrel[facing=up]")
d.set(5, 2, 2, "decorated_pot[facing=south]")
d.set(6, 1, 1, "barrel[facing=south]")
d.box(4, 1, 2, 4, 2, 2, "stripped_mangrove_log[axis=y]")
d.set(3, 1, 3, "stripped_mangrove_log[axis=x]")
d.life(6, 1, 4, "copper_golem")

# ---------------------------------------------------------------------------- Lanterns along the rim, no two alike, and three that still lack their skin
KINDS = ["honeycomb_block", "shroomlight", "orange_stained_glass", "ochre_froglight", "yellow_stained_glass", BULB, "bamboo_fence", "ochre_froglight", "orange_stained_glass", "shroomlight", "bamboo_fence", "honeycomb_block"]
k = 0
for a in range(0, 360, 24):
    x, z = C + round(5.95 * math.cos(math.radians(a))), C + round(5.95 * math.sin(math.radians(a)))
    if not (0 <= x < S and 0 <= z < S) or d.get(x, RIM, z) is None or d.get(x, RIM - 1, z) is not None or abs(x - C) <= 1 and z > 9:
        continue
    long = 1 + k % 2
    for y in range(RIM - long, RIM):
        d.set(x, y, z, "iron_chain[axis=y]")
    if d.get(x, RIM - long - 1, z) is None:
        d.set(x, RIM - long - 1, z, KINDS[k % len(KINDS)])
    k += 1

# ---------------------------------------------------------------------------- Under the deck
d.box(1, -5, 5, 6, -1, 10, lambda x, y, z: "mud_bricks" if (x + y + z) % 3 else "packed_mud")
d.dig(2, -4, 6, 5, -2, 9)
for y in range(-4, 1):
    d.set(2, y, 9, "ladder[facing=east]")
    d.set(1, y, 9, "mud_bricks")
d.set(2, 1, 9, "mangrove_trapdoor[facing=east,half=bottom,open=false]")
for x, y, z, block in ((5, -4, 9, "honeycomb_block"), (5, -3, 9, "shroomlight"), (4, -4, 9, "yellow_stained_glass"), (5, -4, 8, "orange_stained_glass"), (3, -4, 6, "barrel[facing=up]"), (2, -4, 6, "barrel[facing=south]"), (2, -3, 6, "decorated_pot[facing=south]")):
    d.set(x, y, z, block)
d.loot(5, -4, 6, "vault", "west")
for x, z in CELLS:                                                    # Green around it
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and (x * 5 + z * 3) % 7 < 4:
        d.set(x, 1, z, ("fern", "azalea", "short_grass", "flowering_azalea", "torchflower")[(x + 2 * z) % 5])
d.save()
