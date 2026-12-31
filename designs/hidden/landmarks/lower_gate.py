"""Whoever comes by rail gets out here: first low and dark, past slits in the wall and a wheel of stone, and then all at once the sky.

  Behind   the passage from the platform, watched from both sides and from above
  Door     a disc of stone in its slot, on the city's side
  Hall     round, high and warm, open to the terrace and the whole of the city
  Wings    the guards' kitchen, and the clothes in which some of them went up there
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "..")]
from kit import Design, SIDES, log, opposite, slab, stairs
from warm import *

S = 25
d = Design("lower_gate", "Lower gate", type="gate", size=S, world="hidden")
WARM, PLASTER, PLANK = "mud_bricks", "terracotta", "mangrove_planks"
MX, MZ, HALL = 12, 15, 5.4
ROOF = 15
CELLS = [(x, z) for x in range(S) for z in range(S)]
hall = lambda x, z: math.hypot(x - MX, z - MZ)
WEST, EAST = (4, 19), (20, 19)


def tower(x, z):
    """Distance from the middle of the closer tower."""
    return min(math.hypot(x - WEST[0], z - WEST[1]), math.hypot(x - EAST[0], z - EAST[1]))


# ---------------------------------------------------------------------------- One solid mass, out of which everything is cut
for x, z in CELLS:
    d.set(x, 0, z, "paving" if z > 21 or 8 <= x <= 16 else "grass")
for x, z in CELLS:
    if z <= 21 and (1 <= x <= 23 or z <= 14):
        d.box(x, 1, z, x, ROOF - 1, z, lambda x, y, z: "trim" if y <= 2 or y == ROOF - 1 else "accent")
        d.set(x, ROOF, z, "paving")
    if x in (0, 24) and 9 <= z <= 14 and z % 3 == 1:                 # Piers on the sides
        d.box(x, 1, z, x, ROOF - 1, z, "trim")
    if z <= 7:                                                     # The slope behind: here the house turns into rock again
        high = 21 - z + int(2 * math.sin(x * .7) + math.sin(x * 1.9 + z))
        d.box(x, ROOF, z, x, high - 1, z, lambda x, y, z: "cobbles" if (x * 5 + y * 3 + z * 7) % 4 else "foundation")
        d.set(x, high, z, "grass")
        roll = d.random.random()
        if roll < .55:
            d.set(x, high + 1, z, "azalea" if roll < .12 else "flowering_azalea" if roll < .2 else "fern" if roll < .4 else "short_grass")

# Two towers, thicker at the foot
for (cx, cz), top in ((WEST, 20), (EAST, 16)):
    for x, z in CELLS:
        r = math.hypot(x - cx, z - cz)
        for y in range(1, top + 1):
            wide = 4.6 if y <= 2 else 4.25 if y <= 7 else 3.95
            if r <= wide:
                rib = sorted((abs(x - cx), abs(z - cz))) == [2, 3]
                d.set(x, y, z, "trim" if y <= 3 or y in (8, ROOF - 1, top) or rib else WARM)
            elif 7 < y <= 8 and r <= 4.25 or y == 3 and r <= 4.6:
                d.set(x, y, z, stairs("trim", "east" if x - cx < -abs(z - cz) else "west" if x - cx > abs(z - cz) else "south" if z < cz else "north"))
        if r <= 3.95:
            d.set(x, top, z, "trim")

# ---------------------------------------------------------------------------- Cutting it out
def hollow(cells, y1, y2, floor=None, lining=None):
    cells = set(cells)
    for x, z in cells:
        d.clear(x, y1, z, x, y2, z)
        if floor:
            d.set(x, y1 - 1, z, floor(x, z) if callable(floor) else floor)
    if lining:
        for x, z in cells:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if (x + dx, z + dz) not in cells:
                        for y in range(y1, y2 + 1):
                            if d.get(x + dx, y, z + dz) in ("accent", "trim", WARM) and 0 < x + dx < S - 1 and z + dz < 21:
                                d.set(x + dx, y, z + dz, lining(y) if callable(lining) else lining)


rect = lambda x1, z1, x2, z2: [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]
# The hall
hollow([c for c in CELLS if hall(*c) <= HALL], 1, ROOF, lambda x, z: "resin_bricks" if 3.4 < hall(x, z) < 4.4 else PLASTER if hall(x, z) < 1.5 else "packed_mud" if hall(x, z) < 3.4 else "terracotta",
       lambda y: "trim" if y in (1, 2, 11) else "white_terracotta" if y > 11 else PLASTER)
for x, z in CELLS:                                                  # Above the way in, the hall is only a balcony wide
    if hall(x, z) <= HALL and z <= 11:
        d.box(x, 1, z, x, 7, z, "trim" if abs(x - MX) == 3 else PLASTER)
        d.set(x, 8, z, PLANK)
# The way from the platform
hollow(rect(10, 0, 14, 6), 1, 4, lambda x, z: "paving_2" if x == 12 else "cobbles")
hollow(rect(10, 8, 14, 11), 1, 4, lambda x, z: "paving_2" if x == 12 else "cobbles")
for x in range(10, 15):
    for y in range(1, 5):
        if horseshoe(x - 12, y, 2, 4):
            d.clear(x, y, 7, x, y, 7)
        else:
            d.set(x, y, 7, "trim")
        for z in (0, 3, 6, 9, 11):                                   # Ribs that make it lower still
            if y == 4 and x in (10, 14):
                d.set(x, y, z, stairs("trim", "west" if x == 10 else "east", top=True))
    d.set(x, 0, 7, "trim")
# Slot and bay of the door
hollow(rect(9, 8, 21, 8), 1, 7)
hollow(rect(15, 9, 21, 10), 1, 7, PLANK)
d.box(9, 0, 8, 21, 0, 8, "waxed_cut_copper")
d.box(9, 1, 8, 14, 4, 8, lambda x, y, z: None)
for x in range(9, 15):                                              # Above the passage the slot is closed again
    for y in (5, 6, 7):
        d.set(x, y, 8, "trim")
d.box(9, 1, 8, 9, 4, 8, "trim")
for x in range(15, 22):
    for y in range(1, 8):
        r = math.hypot(x - 18, y - 4)
        if r <= 3.45:
            d.set(x, y, 8, "waxed_chiseled_copper" if r < .5 else "waxed_cut_copper" if 1.5 < r < 2.3 and (x == 18 or y == 4) else "foundation" if r > 2.5 else "chiseled_tuff_bricks" if r > 1.6 else "polished_deepslate")
d.set(14, 1, 8, "foundation")                                       # The wedge that keeps it open
d.set(21, 1, 10, "waxed_copper_block")                              # And the crank that lets it go
d.set(21, 2, 10, "grindstone[face=wall,facing=west]")
d.set(21, 3, 10, "waxed_copper_block")
d.box(21, 4, 10, 21, 6, 10, "iron_chain[axis=y]")
d.box(21, 7, 9, 21, 7, 10, "iron_chain[axis=z]")
d.set(15, 7, 10, BULB)
d.box(17, 1, 10, 19, 1, 10, "mangrove_slab[type=top]")                 # Bars for it, on a rack
d.box(17, 2, 10, 19, 2, 10, "waxed_lightning_rod[facing=east]")
d.life(15, 1, 10, "copper_golem")

# ---------------------------------------------------------------------------- The guards: where they look, eat and sleep
hollow(rect(2, 2, 8, 6), 1, 4, PLANK, lambda y: "trim" if y == 1 else "packed_mud")
for z in (2, 4):                                                    # Slits onto the passage
    d.set(9, 2, z, "waxed_copper_bars")
    d.set(9, 3, z, "packed_mud")
d.box(9, 1, 0, 9, 1, 6, "trim")
for x, y, z, block in ((8, 1, 2, stairs("mangrove", "west")), (8, 1, 4, stairs("mangrove", "west")), (8, 1, 3, "barrel[facing=up]"), (8, 2, 3, "candle[candles=1,lit=true]"), (6, 1, 2, "mangrove_slab[type=top]"), (5, 1, 2, "mangrove_slab[type=top]"),
                       (5, 2, 2, "bell[attachment=floor,facing=south]"), (6, 2, 2, "potted_red_mushroom"), (2, 1, 6, "barrel[facing=east]"), (4, 4, 4, BULB)):
    d.set(x, y, z, block)
d.loot(2, 1, 4, "records", "east")
hollow(rect(3, 7, 3, 8), 1, 2, PLANK)
d.door(3, 1, 7, "north", "mangrove", open=True)
hollow(rect(1, 9, 5, 14), 1, 4, lambda x, z: "resin_bricks" if (x + z) % 2 else PLASTER, lambda y: "packed_mud")
d.clear(6, 1, 13, 7, 3, 14)
d.box(6, 0, 13, 7, 0, 14, PLANK)
for z, block in ((9, "barrel[facing=up]"), (10, "smoker[facing=east,lit=true]"), (11, "campfire[facing=east,lit=true]"), (12, "water_cauldron[level=3]"), (13, "crafting_table")):
    d.set(1, 1, z, block)
d.set(1, 2, 11, "cauldron")                                          # The kettle is on
d.set(1, 2, 9, "decorated_pot[facing=east]")
d.set(1, 2, 13, "cake[bites=4]")
d.set(1, 3, 12, "mangrove_shelf[facing=east]")
d.box(3, 1, 11, 4, 1, 12, "mangrove_slab[type=top]")
d.set(3, 2, 11, CANDLES)
d.set(4, 2, 12, "cake[bites=2]")
d.set(4, 2, 11, "red_carpet")
for x, z, back in ((3, 10, "north"), (5, 11, "east"), (3, 13, "south"), (5, 13, "south")):
    d.set(x, 1, z, stairs("mangrove", back))
d.loot(5, 1, 9, "pantry", "south")
d.set(4, 4, 12, BULB)


# The west tower: a ramp that winds all the way up around a thick core
RAMP = [(2, z) for z in range(-1, 3)] + [(x, 2) for x in range(1, -3, -1)] + [(-2, z) for z in range(1, -3, -1)] + [(x, -2) for x in range(-1, 3)]
hollow([(WEST[0] + x, WEST[1] + z) for x, z in RAMP], 1, 20, PLANK)
hollow(rect(4, 15, 4, 16), 1, 3, PLANK)
for i in range(40):
    dx, dz = RAMP[(14 + i) % 16]
    x, y, z = WEST[0] + dx, 1 + i // 2, WEST[1] + dz
    d.set(x, y, z, slab("mangrove", top=i % 2 == 1))
    if i > 5 and i % 2 == 0:                                         # What carries it is seen from below
        d.set(x, y - 1, z, slab("mangrove", top=True)) if d.get(x, y - 1, z) is None else None
for i in range(40, 48):
    dx, dz = RAMP[(14 + i) % 16]
    d.set(WEST[0] + dx, 20, WEST[1] + dz, PLANK)
for y, dx, dz in ((3, 0, -1), (7, 1, 0), (11, 0, 1), (15, -1, 0), (18, 0, -1)):
    d.set(WEST[0] + dx, y, WEST[1] + dz, BULB)
for y in (5, 10, 16):                                                # Windows that look at the city, one above the other
    for x, z, glass in ((4, 22, 1), (4, 23, 0), (0, 19, 0), (1, 19, 1), (20, 22, 1), (20, 23, 0), (24, 19, 0), (23, 19, 1)):
        if y == 16 and x > 12 or not glass and y > 7:
            continue
        d.clear(x, y, z, x, y + 1, z)
        if glass:
            d.set(x, y, z, "orange_stained_glass")
            d.set(x, y + 1, z, "yellow_stained_glass")

# ---------------------------------------------------------------------------- Above the passage
UP = 8
hollow(rect(1, 9, 5, 14), UP + 1, UP + 5, PLANK, "packed_mud")
hollow(rect(4, 15, 4, 16), UP + 1, UP + 2, PLANK)
hollow(rect(2, 1, 22, 6), UP + 1, UP + 4, PLANK, "packed_mud")
hollow(rect(19, 9, 23, 14), UP + 1, UP + 5, PLANK, PLASTER)
for x in range(10, 15):
    for y in range(1, 5):
        if horseshoe(x - 12, y, 2, 4):
            d.clear(x, UP + y, 7, x, UP + y, 8)
hollow(rect(3, 7, 3, 8), UP + 1, UP + 2, PLANK)
hollow(rect(21, 7, 21, 8), UP + 1, UP + 2, PLANK)
for x in range(7, 18):                                              # The balcony over the way in
    if hall(x, 11) <= HALL:
        d.set(x, UP + 1, 11, "trim_wall" if abs(x - MX) % 2 == 0 else "grass")
        if abs(x - MX) % 2:
            d.set(x, UP + 2, 11, "fern" if x < MX else "azalea")
            vines(d, x, UP, 12, 2)
for z in (2, 5):                                                    # What they can do to those they do not like: listen, first of all
    for x in (11, 12, 13):
        for y in range(5, UP):
            d.clear(x, y, z, x, y, z)
        d.set(x, UP, z, "waxed_copper_grate")
for x, z in ((6, 3), (17, 3)):
    d.box(x, UP + 1, z, x, UP + 4, z, "trim")
    capital(d, x, UP + 4, z)
d.box(8, UP + 1, 1, 9, UP + 2, 1, "waxed_copper_block")              # The drum that winds the wheel back
d.set(8, UP + 1, 2, "grindstone[face=wall,facing=south]")
d.box(10, UP + 2, 1, 14, UP + 2, 1, "iron_chain[axis=x]")
d.box(15, UP + 1, 1, 16, UP + 2, 1, "waxed_copper_block")
d.set(16, UP + 1, 2, "waxed_copper_bulb[lit=true]")
for x, z, block in ((20, 2, "barrel[facing=up]"), (21, 2, "barrel[facing=up]"), (22, 2, "barrel[facing=south]"), (22, 4, "mangrove_slab[type=top]"), (22, 5, "mangrove_slab[type=top]"), (21, 4, stairs("mangrove", "west")),
                    (3, 2, "bookshelf"), (4, 2, "bookshelf"), (2, 4, "mangrove_slab[type=top]"), (3, 4, stairs("mangrove", "east"))):
    d.set(x, UP + 1, z, block)
d.set(22, UP + 2, 4, "white_carpet")
d.set(22, UP + 2, 5, CANDLES)
d.set(2, UP + 2, 4, "candle[candles=2,lit=true]")
d.loot(20, UP + 1, 6, "workshop", "north")
for x, z in ((6, 5), (17, 5)):
    d.set(x, UP + 4, z, BULB)
# Where the guards sleep
for z, colour in ((9, "orange"), (11, "brown"), (13, "yellow")):
    d.bed(2, UP + 1, z, "west", colour)
d.set(1, UP + 1, 10, "barrel[facing=up]")
d.set(1, UP + 2, 10, "candle[candles=1,lit=true]")
d.set(1, UP + 1, 12, "mangrove_slab[type=top]")
d.set(1, UP + 2, 12, "potted_fern")
d.loot(5, UP + 1, 12, "home", "west")
d.box(3, UP + 1, 10, 3, UP + 1, 13, "orange_carpet")
d.set(4, UP + 5, 11, BULB)
# And where those spend their first night who arrive late
d.bed(22, UP + 1, 13, "east", "white")
d.set(23, UP + 1, 12, "mangrove_slab[type=top]")
d.set(23, UP + 2, 12, CANDLES)
d.set(23, UP + 1, 14, "potted_flowering_azalea_bush")
d.box(20, UP + 1, 11, 21, UP + 1, 13, "yellow_carpet")
d.set(19, UP + 1, 14, stairs("mangrove", "west"))
d.set(20, UP + 1, 14, "mangrove_slab[type=top]")
d.set(20, UP + 2, 14, "cake[bites=1]")
d.set(22, UP + 1, 9, "water_cauldron[level=3]")
d.set(23, UP + 1, 9, "white_wool")
d.set(23, UP + 2, 9, "orange_carpet")
d.set(21, UP + 5, 11, BULB)
for x in (0, 24):                                                   # Windows in both outer walls
    for z in (11, 12, 14):
        for low in ((3, UP + 2) if x == 0 else (UP + 2,)):
            d.set(x, low, z, "orange_stained_glass")
            d.set(x, low + 1, z, "yellow_stained_glass")

# ---------------------------------------------------------------------------- The clothes, and what is behind them
hollow(rect(19, 12, 23, 15), 1, 4, PLANK, "packed_mud")
hollow([c for c in CELLS if math.hypot(c[0] - EAST[0], c[1] - EAST[1]) <= 2.9], 1, 5, lambda x, z: "orange_terracotta" if math.hypot(x - 20, z - 19) < 1.5 else PLASTER, "packed_mud")
hollow(rect(19, 16, 21, 16), 1, 3, PLANK)
hollow(rect(18, 13, 18, 14), 1, 3, PLANK)
d.clear(17, 1, 13, 17, 3, 14)
COATS = ["gray", "brown", "green", "light_gray", "black", "white", "red", "brown", "cyan"]
for i, x in enumerate(range(19, 24)):                                # Along the wall, what they wore up there: grey, mostly
    d.set(x, 3, 12, f"{COATS[i]}_wall_banner[facing=south]")
    d.set(x, 1, 12, ("brown_carpet", "black_carpet", "gray_carpet", "brown_carpet", "black_carpet")[i])
for z in (13, 14, 15):
    d.set(23, 3, z, f"{COATS[z - 8]}_wall_banner[facing=west]")
for x, z, block in ((19, 19, "mangrove_fence"), (19, 20, "mangrove_fence"), (21, 21, "loom[facing=north]"), (22, 20, "brown_wool"), (22, 18, "mangrove_slab[type=top]"), (18, 18, "mangrove_fence"), (20, 21, "barrel[facing=up]")):
    d.set(x, 1, z, block)
d.set(19, 2, 19, "black_carpet")                                     # Hats
d.set(19, 2, 20, "brown_carpet")
d.set(18, 2, 18, "gray_carpet")
d.set(22, 2, 18, "decorated_pot[facing=west]")
d.set(22, 2, 20, "light_gray_carpet")
d.set(20, 2, 21, "tinted_glass")
d.box(18, 1, 20, 18, 2, 20, "black_wool")                              # The darkest of them, in front of the way out
d.set(18, 3, 20, "waxed_copper_bars")
d.loot(20, 1, 15, "home", "north")
d.set(20, 4, 14, BULB)
d.set(20, 5, 19, BULB)
# Behind the last coat
d.box(24, 1, 9, 24, 7, 14, lambda x, y, z: "foundation" if d.get(x, y, z) is None else None)
hollow(rect(23, 3, 23, 11), 1, 2, "cobbles")
hollow(rect(16, 3, 23, 3), 1, 2, "cobbles")
for z in (1, 3, 5):                                                  # Three doors in the wall of the passage. Two are for brooms
    d.door(15, 1, z, "west", "waxed_copper", hinge="left", open=False)
    d.set(15, 3, z, "waxed_cut_copper")
    if z != 3:
        d.clear(16, 1, z, 16, 2, z)
        d.set(16, 0, z, "cobbles")
d.set(16, 1, 1, "barrel[facing=west]")
d.set(16, 1, 5, "decorated_pot[facing=west]")
for z in (2, 4):
    d.box(15, 1, z, 15, 3, z, "waxed_cut_copper")
hollow(rect(17, 5, 21, 6), 1, 3, "polished_deepslate", "mud_bricks")
hollow(rect(18, 4, 18, 4), 1, 2, "cobbles")
d.set(18, 3, 5, "orange_wall_banner[facing=south]")
d.loot(21, 1, 5, "vault", "west")
d.set(21, 1, 6, "barrel[facing=up]")
d.set(17, 1, 6, "white_wool")
d.set(17, 2, 6, "white_carpet")
d.set(20, 1, 6, "decorated_pot[facing=north]")
d.set(21, 2, 6, "candle[candles=2,lit=true]")
d.set(23, 1, 3, "candle[candles=1,lit=true]")

# ---------------------------------------------------------------------------- The arch, and everything around it
for x in range(7, 18):
    for y in range(1, 14):
        for z in range(18, 24):
            if horseshoe(x - 12, y, 4, 12):
                d.clear(x, y, z, x, y, z)
            elif z == 22 and math.hypot(x - 12, y - 8) < 5.7 and y > 7:
                d.set(x, y, z, "roof")
            elif z in (21,) and d.get(x, y, z):
                d.set(x, y, z, "trim")
            elif z == 22 and y < 8 and abs(x - 12) == 4 and y >= 2:
                d.set(x, y, z, "trim")
for x in range(8, 17):
    d.set(x, ROOF - 1, 22, stairs("trim", "north", top=True))
    d.set(x, ROOF, 22, "trim")
    d.set(x, ROOF + 1, 22, "grass" if x % 4 else "trim")
    if x % 4:
        d.set(x, ROOF + 2, 22, "flowering_azalea" if x % 2 else "torchflower")
        vines(d, x, ROOF, 23, 2) if x % 3 else vines(d, x, ROOF, 23, 1)
    else:
        d.set(x, ROOF + 2, 22, BULB)
        d.set(x, ROOF + 3, 22, slab("roof"))
d.box(8, 0, 20, 16, 0, 24, lambda x, y, z: "resin_bricks" if x in (9, 15) else "paving_2" if x == 12 else "paving")

# ---------------------------------------------------------------------------- The dome over the hall
for x, z in CELLS:
    r = hall(x, z)
    if HALL < r <= HALL + 1.05 and tower(x, z) > 3.95:
        d.box(x, ROOF, z, x, ROOF + 2, z, lambda x, y, z: "trim" if y != ROOF + 1 or (x + z) % 3 else "orange_stained_glass")
d.dome(MX, ROOF + 3, MZ, HALL + .9, lambda x, y, z: "roof" if tower(x, z) > 3.95 else None, height=4.4)
d.clear(MX - 1, ROOF + 7, MZ - 1, MX + 1, ROOF + 8, MZ + 1)
d.box(MX - 1, ROOF + 7, MZ - 1, MX + 1, ROOF + 7, MZ + 1, "waxed_copper_grate")
d.box(MX - 1, ROOF + 8, MZ - 1, MX + 1, ROOF + 8, MZ + 1, lambda x, y, z: BULB if x == MX and z == MZ else "trim_wall" if x != MX and z != MZ else None)
d.box(MX - 1, ROOF + 9, MZ - 1, MX + 1, ROOF + 9, MZ + 1, slab("roof"))
d.set(MX, ROOF + 9, MZ, "roof")
d.set(MX, ROOF + 10, MZ, "waxed_lightning_rod[facing=up]")
# A wheel of light under it
d.box(MX, ROOF - 3, MZ, MX, ROOF + 6, MZ, "iron_chain[axis=y]")
for a in range(16):
    x, z = MX + round(2.6 * math.cos(a * math.pi / 8)), MZ + round(2.6 * math.sin(a * math.pi / 8))
    d.set(x, ROOF - 3, z, BULB if a % 4 == 0 else "waxed_cut_copper_slab[type=bottom]")
for side, (dx, dz) in SIDES.items():
    d.set(MX + dx, ROOF - 3, MZ + dz, f"iron_chain[axis={'x' if dx else 'z'}]")
    d.set(MX + dx * 2, ROOF - 3, MZ + dz * 2, BULB)
    d.set(MX + dx * 2, ROOF - 4, MZ + dz * 2, HANGING)

# What stands in the hall: water to wash off the dust of the road, benches, and two porters
for side, (dx, dz) in SIDES.items():
    d.set(9 + dx, 1, 18 + dz, stairs("trim", opposite(side)))
d.set(9, 1, 18, "trim")
d.set(9, 2, 18, "water_cauldron[level=3]")
d.set(12, 4, 5, HANGING)
free(d, 12, 5, 5, "iron_chain[axis=y]")
for x, z, back in ((8, 16, "west"), (8, 17, "west"), (16, 16, "east"), (16, 17, "east")):
    d.set(x, 1, z, stairs("mangrove", back))
d.set(16, 1, 15, "barrel[facing=up]")
d.set(16, 1, 18, "azalea")
d.life(8, 1, 12, "copper_golem")
d.life(16, 1, 12, "copper_golem")

# ---------------------------------------------------------------------------- The roof
hollow(rect(3, 15, 3, 16), ROOF + 1, ROOF + 3)
for z in range(8, 15):
    for x in (1, 23):
        if d.get(x, ROOF, z):
            d.set(x, ROOF + 1, z, "trim_wall" if z % 3 else "trim")
            if z % 3 == 0:
                d.set(x, ROOF + 2, z, BULB if z == 12 else "potted_fern")
    for x in (2, 22):
        if z % 2:
            d.set(x, ROOF + 1, z, "grass")
            d.set(x, ROOF + 2, z, ("flowering_azalea", "fern", "torchflower")[z % 3])
d.set(4, ROOF + 1, 11, "beehive[facing=east]")
d.box(20, ROOF + 1, 10, 20, ROOF + 1, 11, "mangrove_slab[type=top]")
d.set(20, ROOF + 2, 10, "decorated_pot[facing=west]")
d.set(19, ROOF + 1, 9, stairs("mangrove", "north"))
# The top of the west tower, from which they watch the whole city
top = 20
for x, z in CELLS:
    r = math.hypot(x - WEST[0], z - WEST[1])
    if 2.9 < r <= 3.95:
        post = min(abs(x - WEST[0]), abs(z - WEST[1])) == 2
        d.set(x, top + 1, z, "trim" if post else "trim_wall")
        if post:
            d.box(x, top + 1, z, x, top + 3, z, "trim")
        else:
            d.clear(x, top + 2, z, x, top + 3, z)
    if r <= 4.5:
        d.set(x, top + 4, z, "trim" if r <= 3.95 else slab("roof")) if r > 2.9 else None
d.dome(WEST[0], top + 5, WEST[1], 3.6, "roof", height=2.4)
d.set(WEST[0], top + 8, WEST[1], "waxed_lightning_rod[facing=up]") if d.get(WEST[0], top + 7, WEST[1]) else None
d.set(4, top + 4, 19, BULB)
d.set(4, top + 5, 19, "waxed_copper_chain[axis=y]")
d.set(4, top + 6, 19, "waxed_copper_chain[axis=y]")
d.set(5, top + 1, 20, "mangrove_fence")
d.set(5, top + 2, 20, "waxed_lightning_rod[facing=south]")
# The top of the east tower: an arbour
top = 16
for x, z in CELLS:
    r = math.hypot(x - EAST[0], z - EAST[1])
    if 2.9 < r <= 3.95:
        d.set(x, top + 1, z, "grass" if (x + z) % 3 else "trim")
        if (x + z) % 3:
            d.set(x, top + 2, z, ("fern", "flowering_azalea", "short_grass", "azalea")[(x + 2 * z) % 4])
    elif r <= 2.9:
        d.set(x, top, z, "floor")
d.clear(20, top + 1, 15, 20, top + 3, 16)
d.set(20, top, 15, stairs("trim", "south"))
d.set(20, top, 16, "trim")
for x in (18, 22):
    for z in (17, 21):
        d.box(x, top + 1, z, x, top + 4, z, log("wood_log") if False else "mangrove_log[axis=y]")
for z in range(16, 23):
    for x in (18, 22):
        d.set(x, top + 5, z, "mangrove_log[axis=z]")
for z in range(16, 23, 2):
    d.box(17, top + 6, z, 23, top + 6, z, "mangrove_slab[type=bottom]")
    for x in range(17, 24):
        if d.random.random() < .4:
            vines(d, x, top + 5, z, d.random.randint(1, 3))
d.set(20, top + 1, 19, "mangrove_fence")
d.set(20, top + 2, 19, "orange_carpet")
d.set(21, top + 1, 19, stairs("mangrove", "east"))
d.set(19, top + 1, 20, stairs("mangrove", "west"))
for x in (7, 17):                                                    # The sides of the arch
    for z in range(18, 22):
        d.box(x, 1, z, x, 12, z, lambda x, y, z: "accent" if d.get(x, y, z) in (PLASTER, "white_terracotta") else None)
for x, z in CELLS:                                                  # Green in the corners
    if z > 17 and d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None:
        free(d, x, 1, z, ("flowering_azalea", "fern", "short_grass", "torchflower", "azalea", "fern")[(x * 5 + z * 3) % 6])
settle(d)
d.save()
