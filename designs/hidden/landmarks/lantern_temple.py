"""Where the light is kept. A hill that somebody built, with a garden on every step.

  Front    two stairs that part and meet, part and meet, up to the crown
  Crown    seven sockets: six that are equal, and one in the middle that nobody kneels at any more
  Below    a hall for everybody, a gallery, the keepers of the light, and what lies under the hearth
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "..")]
from kit import Design, SIDES, log, opposite, slab, stairs
from warm import *

S, C = 31, 15
d = Design("lantern_temple", "House of the lamp", type="heart", size=S, world="hidden")
WARM, METAL = "mud_bricks", "waxed_copper_block"
# How far each step reaches to the sides and back, how far to the front, and its layers
STEPS = [(15, 12, 0, 5), (12, 9, 5, 10), (9, 6, 10, 16), (6, 6, 16, 21)]
CROWN = 21


def within(x, z, half, front):
    dz = z - C
    return rounded(x - C, dz * half / front if dz > 0 else dz) <= half + .5


def ring(step, x, z):
    """0 for the outermost cells of a step, 1 for the next, and so on, -1 outside."""
    half, front = STEPS[step][:2]
    if not within(x, z, half, front):
        return -1
    n = 0
    while n < 4 and within(x, z, half - n - 1, front - n - 1):
        n += 1
    return n


def side_of(x, z):
    dx, dz = x - C, z - C
    if abs(dx) > abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


CELLS = [(x, z) for x in range(S) for z in range(S)]

# ---------------------------------------------------------------------------- The ground
for x, z in CELLS:
    n = ring(0, x, z)
    d.set(x, 0, z, "floor" if n >= 1 else "paving" if abs(x - C) <= 2 or abs(z - C) <= 2 and n < 1 else "grass")

# ---------------------------------------------------------------------------- Four steps, each with piers, a wall behind them, and a garden along its edge
for step, (half, front, low, high) in enumerate(STEPS):
    for x, z in CELLS:
        n = ring(step, x, z)
        if n < 0:
            continue
        along = (z if side_of(x, z) in ("east", "west") else x) - C
        corner = min(abs(x - C), abs(z - C)) > half * .62
        pier = along % 4 == 2 or corner and (x + z) % 2 == 0
        d.set(x, high, z, "trim" if n == 0 else "paving" if step < 3 else "paving_2")
        if n == 0:
            if pier and step < 3:
                d.box(x, low + 1, z, x, high - 1, z, "trim")
            elif step < 3:
                d.set(x, high, z, "trim")
        elif n == 1:
            d.box(x, low + 1, z, x, high - 1, z, "trim" if pier else "accent")
            if step == 3 and not pier:
                d.box(x, 18, z, x, 20, z, WARM if along % 4 else lambda x, y, z: "orange_stained_glass" if y < 20 else WARM)
            if step < 3 and not pier:
                d.box(x, low + 2, z, x, high - 1, z, WARM)
                if along % 4 == 0 and not corner:
                    d.set(x, low + 2, z, "orange_stained_glass")
                    d.set(x, low + 3, z, "yellow_stained_glass")
# The hollows between the piers end in arches, and things hang down in them
for step, (half, front, low, high) in enumerate(STEPS[:3]):
    for x, z in CELLS:
        side = side_of(x, z)
        if ring(step, x, z) != 0 or d.get(x, high - 1, z) is not None or side == "south":
            continue
        along = (z if side in ("east", "west") else x) - C
        if along % 4 == 0 and min(abs(x - C), abs(z - C)) < half * .62:
            continue
        up, down = ("south", "north") if side in ("east", "west") else ("east", "west")
        if min(abs(x - C), abs(z - C)) < half * .62:
            d.set(x, high - 1, z, stairs("trim", up if along % 4 == 1 else down, top=True))
# The body of the crown leans out towards its edge
for x, z in CELLS:
    n = ring(3, x, z)
    if n == 0:
        d.box(x, 17, z, x, 20, z, lambda x, y, z: stairs("trim", opposite(side_of(x, z)), top=True) if y == 20 else None)

# ---------------------------------------------------------------------------- The stairs at the front, drawn on the west and mirrored
def raking(x1, x2, z, base, rise):
    """The wall beside a flight along x. It climbs with it, and is capped with copper."""
    dx = 1 if x2 > x1 else -1
    for i, x in enumerate(range(x1, x2 + dx, dx)):
        d.box(x, base, z, x, rise + i, z, lambda x, y, z: "trim" if y == base else WARM)
        d.set(x, rise + i + 1, z, stairs("roof", "east" if dx > 0 else "west"))


def body(x1, y1, z1, x2, y2, z2, block=WARM):
    d.box(x1, y1, z1, x2, y2, z2, block)


# From the ground outwards, to the first step
for i, x in enumerate(range(12, 7, -1)):
    body(x, 1, 28, x, 1 + i, 29)
    d.box(x, 1 + i, 28, x, 1 + i, 29, stairs("trim", "west"))
raking(12, 8, 30, 1, 1)
body(5, 1, 28, 7, 5, 30)
d.box(5, 5, 28, 7, 5, 29, "paving")
# Inwards, to the balcony in the middle
for i, x in enumerate(range(8, 13)):
    d.clear(x, 6, 25, x, 12, 27)
    body(x, 6, 25, x, 6 + i, 26)
    d.box(x, 6 + i, 25, x, 6 + i, 26, stairs("trim", "east"))
raking(8, 12, 27, 6, 6)
# Outwards again
for i, x in enumerate(range(12, 6, -1)):
    d.clear(x, 11, 22, x, 18, 24)
    body(x, 11, 22, x, 11 + i, 23)
    d.box(x, 11 + i, 22, x, 11 + i, 23, stairs("trim", "west"))
raking(12, 7, 24, 11, 11)
body(5, 11, 20, 6, 16, 24)
body(7, 16, 20, 8, 16, 23)
d.box(5, 16, 20, 8, 16, 23, "paving")
# And along the side of the crown
for i, z in enumerate(range(20, 15, -1)):
    d.clear(6, 17, z, 8, 23, z)
    body(7, 17, z, 8, 17 + i, z)
    d.box(7, 17 + i, z, 8, 17 + i, z, stairs("trim", "north"))
    d.box(6, 17, z, 6, 17 + i, z, WARM)
    d.set(6, 18 + i, z, stairs("roof", "north"))

# Landings: a niche with a lamp in each, and a rail with something green on it
def niche(x, y, z, side, tall=3):
    """A lit hollow in a wall that faces `side`."""
    dx, dz = SIDES[side]
    d.set(x, y - 1, z, "trim")
    for up in range(tall):
        d.clear(x, y + up, z, x, y + up, z)
        d.set(x - dx, y + up, z - dz, "trim")
    d.set(x, y + tall - 1, z, stairs("trim", opposite(side), top=True))
    d.set(x, y, z, BULB)


niche(6, 2, 30, "south")
niche(5, 12, 24, "south")
d.box(5, 5, 30, 7, 5, 30, "trim")
d.box(5, 6, 30, 7, 6, 30, "grass")
d.set(5, 6, 29, "trim")
d.set(5, 7, 29, BULB)
d.set(5, 8, 29, slab("roof"))
d.box(5, 16, 24, 6, 16, 24, "trim")
d.box(5, 17, 24, 6, 17, 24, "grass")
d.box(4, 16, 21, 4, 17, 23, "grass")
d.box(4, 15, 21, 4, 15, 23, stairs("trim", "east", top=True))

# ---------------------------------------------------------------------------- Gardens along the edges
def edge(step):
    """What stands on the outermost cells of a step."""
    half, front, low, high = STEPS[step]
    for x, z in CELLS:
        if ring(step, x, z) != 0 or d.get(x, high + 1, z) is not None or z > C + front - 1 and abs(x - C) < 11:
            continue
        side = side_of(x, z)
        along = (z if side in ("east", "west") else x) - C
        corner = min(abs(x - C), abs(z - C)) > half * .62
        if along % 4 == 2 and not corner:
            d.set(x, high + 1, z, "trim")
            d.set(x, high + 2, z, BULB if along % 8 == 2 else slab("trim"))
            if along % 8 == 2:
                d.set(x, high + 3, z, slab("roof"))
        else:
            d.set(x, high + 1, z, "grass")
            roll = d.random.random()
            plant = "flowering_azalea" if roll < .22 else "azalea" if roll < .42 else "torchflower" if roll < .55 else "fern" if roll < .72 else "short_grass" if roll < .85 else None
            if plant:
                d.set(x, high + 2, z, plant)


for step in (0, 1, 2):
    edge(step)

# ---------------------------------------------------------------------------- The middle of the front: one tall arch, and the balcony on it
d.clear(13, 1, 24, 18, 9, 27)
for x in (12,):
    d.box(x, 1, 24, x, 9, 24, "trim")
    d.box(x, 1, 25, x, 5, 27, "trim")
for x in range(13, 16):
    for y in range(1, 10):
        if not horseshoe(x - C, y, 2.4, 9):
            d.set(x, y, 27, "trim")
            d.set(x, y, 26, "trim")
        # The wall at the back of it, with a door below and a window above
        d.set(x, y, 24, "trim" if y in (5, 9) or x == 13 and y > 4 else "trim" if not horseshoe(x - C, y, 1, 4) and y < 5 else None)
        d.clear(x, y, 23, x, y, 23) if y < 5 and horseshoe(x - C, y, 1, 4) else None
        if 5 < y < 9:
            d.set(x, y, 23, "orange_stained_glass" if x % 2 else "yellow_stained_glass")
d.box(13, 10, 22, 17, 10, 27, lambda x, y, z: "trim" if z == 27 else "paving")
d.set(12, 11, 27, "trim")
d.set(12, 12, 27, BULB)
d.set(12, 13, 27, slab("roof"))
d.box(13, 11, 27, 17, 11, 27, "trim_wall")
d.mirror("x")
d.set(15, 11, 27, "trim")
d.set(15, 12, 27, "potted_flowering_azalea_bush")

# ---------------------------------------------------------------------------- The hall for everybody
PLANK, SEAT = "mangrove_planks", "mangrove_stairs"
HX, HZ = 15, 14
around = lambda x, z: math.hypot(x - HX, z - HZ)
for x, z in CELLS:
    r = around(x, z)
    n0, n1, n2 = (ring(k, x, z) for k in (0, 1, 2))
    if n0 >= 2 and z < 26:
        if 8.7 < r <= 9.7:
            d.box(x, 1, z, x, 4, z, lambda x, y, z: "trim" if y in (1, 4) else "packed_mud")
        d.set(x, 0, z, "resin_bricks" if int(r) in (2, 6) else "terracotta" if r <= 8.7 else "packed_mud")
    if n1 >= 1:
        d.set(x, 5, z, PLANK if r > 6.4 else "trim" if r > 5.6 else None)
        if r <= 5.6:
            d.clear(x, 5, z, x, 5, z)
    if n2 >= 1:
        d.set(x, 10, z, PLANK)
    if ring(3, x, z) >= 1:
        d.set(x, 16, z, "waxed_cut_copper" if (x + z) % 5 else "waxed_copper_grate")
for x, z in ((11, 0), (19, 0)):                                      # Walls between the rooms around it
    d.box(x, 1, 2, x, 4, 5, "packed_mud")
for z in (10, 18):
    for x1, x2 in ((2, 6), (24, 28)):
        d.box(x1, 1, z, x2, 4, z, "packed_mud")
for x in (11, 19):
    d.box(x, 1, 21, x, 4, 25, "packed_mud")


def opening(tx, tz, wide=1.1, tall=3):
    """A way through the round wall, in the direction of tx, tz."""
    ux, uz = tx - HX, tz - HZ
    long = math.hypot(ux, uz)
    for x, z in CELLS:
        r = around(x, z)
        if 8.6 < r <= 9.8 and abs((x - HX) * uz - (z - HZ) * ux) / long <= wide and (x - HX) * ux + (z - HZ) * uz > 0:
            d.clear(x, 1, z, x, tall, z)


opening(15, 5, 1.1, 4)
opening(15, 23, 1.1, 4)
opening(6, 14, 1.1)
opening(22, 7, 1.3)
opening(21, 21, 1.3)
opening(9, 21, 1.3)
d.clear(24, 1, 11, 24, 3, 12)
d.clear(3, 1, 10, 4, 3, 10)
d.box(14, 0, 22, 16, 0, 24, "floor")
d.clear(14, 1, 23, 16, 4, 24)
for x in (14, 16):
    d.set(x, 4, 24, stairs("trim", "west" if x == 14 else "east", top=True))
# The back door, towards the other causeway
d.clear(14, 1, 0, 16, 4, 1)
for x in (14, 16):
    for z in (0, 1):
        d.set(x, 4, z, stairs("trim", "west" if x == 14 else "east", top=True))
d.box(12, 0, 0, 18, 0, 5, "paving")

for dx, dz in ((6, 2), (2, 6)):                                      # Eight columns, thick at the foot, like ferns at the top
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = HX + dx * sx, HZ + dz * sz
            d.box(x, 1, z, x, 9, z, "trim")
            capital(d, x, 9, z, tips=leaf())
            capital(d, x, 4, z)
            if (x, z) != (21, 16):
                for side, (ax, az) in SIDES.items():
                    free(d, x + ax, 1, z + az, stairs("trim", opposite(side)))
            d.set(x, 7, z, "waxed_copper_block")
for x, z in CELLS:
    if 5.6 < around(x, z) <= 6.4:
        free(d, x, 6, z, "trim_wall")

# The fire, the kettle over it, the round table, and the light above
d.box(14, 0, 13, 16, 0, 15, "waxed_copper_block")
for x in range(14, 17):
    for z in range(13, 16):
        d.set(x, 1, z, "campfire[facing=north,lit=true]" if (x, z) == (15, 14) else slab("roof") if (x + z) % 2 else "waxed_copper_grate")
d.set(15, 3, 14, "water_cauldron[level=3]")
d.box(15, 4, 14, 15, 9, 14, "iron_chain[axis=y]")
SUPPER = [CANDLES, "cake[bites=3]", "potted_fern", None, "candle[candles=1,lit=true]", "cake[bites=5]", None, "decorated_pot[facing=south]", CANDLES, "potted_red_mushroom", None, "cake[bites=1]"]
n = 0
for x, z in CELLS:
    r = around(x, z)
    if 2.9 < r <= 3.7 and abs(x - HX) > 1 - (abs(z - HZ) < 2) * 0 and abs(z - HZ) > 0:
        d.set(x, 1, z, "mangrove_slab[type=top]")
        if SUPPER[n % 12]:
            d.set(x, 2, z, SUPPER[n % 12])
        n += 1
    elif 4.4 < r <= 5.05 and abs(x - HX) > 1 and abs(z - HZ) > 1:
        d.set(x, 1, z, stairs("mangrove", "east" if x > HX and abs(x - HX) >= abs(z - HZ) else "west" if abs(x - HX) >= abs(z - HZ) else "south" if z > HZ else "north"))
for a in range(8):
    x, z = HX + round(3.3 * math.cos(a * math.pi / 4)), HZ + round(3.3 * math.sin(a * math.pi / 4))
    d.set(x, 9, z, "iron_chain[axis=y]")
    d.set(x, 8, z, "iron_chain[axis=y]")
    d.set(x, 7, z, BULB if a % 2 else HANGING)

# Up to the gallery
d.box(21, 1, 17, 21, 1, 17, "terracotta") if False else None
d.flight(22, 1, 17, "north", 5, 2, "mangrove", PLANK)
d.box(21, 6, 13, 21, 6, 17, "trim_wall")
d.box(22, 6, 18, 23, 6, 18, "trim_wall")

# ---------------------------------------------------------------------------- The rooms around the hall
# West: the kitchen, in the middle of supper. North-west: what it cooks
for z, block in enumerate(("smoker[facing=east,lit=true]", "smoker[facing=east,lit=true]", "barrel[facing=up]", "water_cauldron[level=3]", "waxed_copper_block", "furnace[facing=east,lit=true]", "crafting_table"), 11):
    d.set(2, 1, z, block)
d.set(2, 2, 15, "campfire[facing=east,lit=true]")
d.set(2, 3, 15, "cauldron")
d.set(2, 3, 13, "mangrove_shelf[facing=east]")
d.set(2, 2, 13, "potted_brown_mushroom")
d.set(2, 2, 17, "cake[bites=0]")
d.box(4, 1, 15, 4, 1, 16, "mangrove_slab[type=top]")
d.set(4, 2, 15, "melon")
d.set(4, 2, 16, "decorated_pot[facing=east]")
d.set(3, 4, 13, BULB)
for x, z, high in ((3, 5, 2), (4, 4, 1), (5, 3, 2), (6, 2, 3), (7, 2, 1), (8, 2, 2), (2, 7, 1)):
    for y in range(1, high + 1):
        d.set(x, y, z, "barrel[facing=up]" if (x + y) % 3 else "decorated_pot[facing=south]" if y == high else "barrel[facing=south]")
d.box(9, 1, 2, 10, 2, 2, "hay_block")
d.set(10, 1, 3, "pumpkin")
d.set(9, 1, 5, "composter")
d.loot(2, 1, 8, "pantry", "east")
for x, z in ((5, 6), (7, 5)):
    d.set(x, 4, z, "hanging_roots" if x == 5 else BULB)
# North-east: where they mend things. The cupboard has a floor of hatches
for x, z, block in ((20, 2, "loom[facing=south]"), (21, 2, "loom[facing=south]"), (22, 2, "orange_wool"), (23, 2, "yellow_wool"), (20, 3, "brown_carpet"), (23, 3, "yellow_carpet"), (24, 3, "white_wool"),
                    (22, 5, "mangrove_slab[type=top]"), (23, 5, "mangrove_slab[type=top]"), (25, 4, "barrel[facing=up]"), (22, 6, stairs("mangrove", "south")), (26, 5, "terracotta")):
    d.set(x, 1, z, block)
d.set(22, 2, 2, "brown_wool")
d.set(22, 2, 5, "orange_carpet")
d.set(23, 2, 5, CANDLES)
d.set(24, 4, 5, BULB)
d.box(26, 1, 7, 28, 4, 9, lambda x, y, z: PLANK if x == 26 or z == 7 else None)
d.door(26, 1, 8, "east", "mangrove", open=False)
for x in (27, 28):
    for z in (8, 9):
        d.set(x, 1, z, "mangrove_trapdoor[facing=west,half=bottom,open=false]")
d.set(27, 3, 9, "brown_wall_banner[facing=north]") if False else None
# East: a bath
for x in range(25, 29):
    for z in range(11, 18):
        d.set(x, 0, z, "resin_bricks")
        d.set(x, -1, z, "terracotta")
for z in range(13, 17):
    for x in range(26, 29):
        d.set(x, 0, z, "water")
        d.set(x, -1, z, FROG if (x, z) in ((27, 13), (27, 16)) else "orange_terracotta")
d.box(28, 1, 13, 28, 1, 16, "azalea")
d.box(28, 0, 13, 28, 0, 16, "moss_block")
d.set(28, 1, 12, "white_wool")
d.set(28, 2, 12, "orange_carpet")
d.set(28, 1, 11, "water_cauldron[level=3]")
d.set(25, 1, 17, stairs("mangrove", "south"))
d.set(26, 1, 17, "yellow_carpet")
d.set(26, 4, 14, BULB)
# South-east: what they wrote down, every day
for x, z in ((20, 25), (21, 25), (23, 25), (24, 25), (28, 19), (28, 20), (28, 22)):
    d.box(x, 1, z, x, 3, z, lambda x, y, z: "bookshelf" if (x * y + z) % 5 else "chiseled_bookshelf[facing=" + ("north" if z == 25 else "west") + "]")
d.loot(22, 1, 25, "records", "north")
d.set(24, 1, 22, "mangrove_slab[type=top]")
d.set(25, 1, 22, "mangrove_slab[type=top]")
d.set(24, 2, 22, CANDLES)
d.set(25, 1, 21, stairs("mangrove", "north"))
d.set(26, 1, 24, "lectern[facing=west,has_book=true]")
d.set(24, 4, 21, BULB)
# South-west: the servants wait here between two errands
for z in (19, 21):
    d.box(2, 1, z, 2, 3, z, "trim")
for z in (20, 22):
    d.set(2, 3, z, stairs("trim", "west", top=True)) if ring(0, 2, z) >= 2 else None
d.life(2, 1, 20, "copper_golem")
d.life(3, 1, 22, "copper_golem")
d.box(6, 1, 25, 9, 1, 25, "waxed_cut_copper_slab[type=top]")
d.set(6, 2, 25, "potted_torchflower")
d.set(8, 2, 25, "waxed_copper_grate")
d.set(10, 1, 25, "crafting_table")
d.set(4, 1, 24, "waxed_exposed_copper_block") if False else None
d.loot(10, 1, 24, "workshop", "west")
d.set(6, 4, 21, BULB)

# ---------------------------------------------------------------------------- The gallery: for those who would rather look on
for x, z, block in ((6, 9, "orange_carpet"), (6, 10, "orange_carpet"), (7, 9, "brown_carpet"), (7, 10, "brown_carpet"), (6, 12, "yellow_carpet"), (7, 12, "orange_carpet"),
                    (20, 6, "note_block"), (21, 6, "note_block"), (22, 7, "note_block"), (20, 8, stairs("mangrove", "south")), (23, 8, "decorated_pot[facing=west]"),
                    (9, 5, "bookshelf"), (10, 5, "bookshelf"), (11, 5, "bookshelf"), (12, 6, stairs("mangrove", "north")), (24, 10, stairs("mangrove", "east")), (24, 11, stairs("mangrove", "east")), (24, 14, stairs("mangrove", "east")),
                    (17, 21, "mangrove_slab[type=top]"), (18, 21, "mangrove_slab[type=top]"), (17, 22, stairs("mangrove", "south")), (18, 20, stairs("mangrove", "north")),
                    (10, 21, "potted_flowering_azalea_bush"), (12, 21, stairs("mangrove", "south")), (13, 21, stairs("mangrove", "south"))):
    d.set(x, 6, z, block)
d.set(20, 7, 6, "bell[attachment=floor,facing=south]")
d.set(22, 7, 7, "waxed_lightning_rod[facing=up]")
d.set(10, 7, 5, CANDLES)
d.set(17, 7, 21, "white_carpet")                                   # A game that nobody finished
d.set(18, 7, 21, "candle[candles=2,lit=true]")
for x, z in ((7, 7), (23, 7), (7, 20), (22, 20)):
    d.set(x, 9, z, BULB)

# ---------------------------------------------------------------------------- The keepers of the light
d.flight(8, 6, 17, "north", 5, 1, "mangrove", PLANK)
d.box(9, 11, 13, 9, 11, 17, "mangrove_fence")
d.set(8, 11, 18, "mangrove_fence")
d.flight(20, 11, 12, "west", 6, 1, "mangrove", PLANK)
d.box(15, 17, 11, 19, 17, 11, "waxed_copper_bars")
d.box(17, 17, 13, 19, 17, 13, "waxed_copper_bars")
# From their room straight out to the balcony
for x in range(14, 17):
    for z in (20, 21):
        d.clear(x, 11, z, x, 13, z)
        d.set(x, 14, z, "trim" if x == 15 else stairs("trim", "west" if x == 14 else "east", top=True))
d.set(15, 14, 20, "yellow_stained_glass")
# Their beds: six
for x in (10, 12, 18, 20):
    d.bed(x, 11, 18, "south", "orange" if x % 4 else "yellow")
for z in (14, 16):
    d.bed(21, 11, z, "east", "brown" if z == 14 else "orange")
for x, block in ((9, "barrel[facing=up]"), (11, "mangrove_slab[type=top]"), (19, "mangrove_slab[type=top]")):
    d.set(x, 11, 19, block)
d.set(11, 12, 19, CANDLES)
d.set(19, 12, 19, "potted_torchflower")
d.set(22, 11, 15, "mangrove_slab[type=top]")
d.set(22, 12, 15, "candle[candles=2,lit=true]")
d.loot(21, 11, 19, "home", "north") if False else None
d.box(13, 11, 15, 17, 11, 17, "orange_carpet")
d.box(14, 11, 16, 16, 11, 16, "yellow_carpet")
# The window through which they look at their work: the roof is glass here, and so is the wall
for x in range(12, 19):
    d.box(x, 16, 7, x, 16, 9, lambda x, y, z: "waxed_cut_copper" if x in (12, 15, 18) else "yellow_stained_glass" if z == 8 else "orange_stained_glass")
    if x not in (12, 15, 18):
        d.box(x, 12, 7, x, 15, 7, "yellow_stained_glass")
for x in (13, 14, 16, 17):                                         # Couches to lie on, and look up
    d.set(x, 11, 9, stairs("mangrove", "south"))
    d.set(x, 11, 8, "mangrove_slab[type=bottom]")
d.set(15, 11, 9, "mangrove_fence")                                 # A dark glass on a stand
d.set(15, 12, 9, "tinted_glass")
d.set(15, 12, 8, "waxed_lightning_rod[facing=north]")
# The workshop, the spare shutters, and a small sun to practise on
for x, z, block in ((8, 8, None), (9, 8, "crafting_table"), (10, 8, "stonecutter[facing=south]"), (11, 8, "grindstone[face=floor,facing=south]"), (8, 10, "smithing_table")):
    if block:
        d.set(x, 11, z, block)
d.loot(8, 11, 11, "workshop", "east")
d.set(9, 13, 8, "mangrove_shelf[facing=south]")
d.box(20, 11, 8, 21, 11, 8, "waxed_oxidized_cut_copper")
d.box(20, 12, 8, 21, 12, 8, "waxed_weathered_cut_copper_slab[type=bottom]")
d.set(19, 11, 8, "waxed_copper_trapdoor[facing=south,half=bottom,open=true]")
d.set(22, 11, 9, "waxed_oxidized_cut_copper")
d.set(22, 12, 9, "waxed_oxidized_cut_copper")
d.set(22, 11, 10, "waxed_exposed_cut_copper_stairs[facing=east,half=bottom]")
d.loot(22, 11, 11, "temple", "west")
d.set(11, 11, 12, "mangrove_fence")
d.set(11, 12, 12, FROG)
for side, (dx, dz) in SIDES.items():
    d.set(11 + dx, 12, 12 + dz, f"waxed_{'oxidized_' if side != 'south' else ''}copper_trapdoor[facing={side},half=bottom,open=true]")
d.life(17, 11, 19, "copper_golem")
for x, z in ((12, 17), (18, 15), (10, 10)):
    d.set(x, 15, z, BULB)

# ---------------------------------------------------------------------------- Above them, what carries the light down. One pipe has been cut
SOCKETS = [(15, 19), (12, 17), (12, 13), (15, 11), (18, 13), (18, 17)]
for x, z in SOCKETS:
    d.box(x, 18, z, x, 20, z, "waxed_copper_block" if z != 11 else "waxed_cut_copper")
    d.set(x, 17, z, BULB)
d.set(15, 20, 15, "waxed_chiseled_copper")
d.set(15, 19, 15, "waxed_oxidized_copper")
d.set(15, 17, 15, "waxed_oxidized_copper")
d.set(14, 17, 15, "brown_carpet")
d.set(16, 17, 16, "grindstone[face=floor,facing=south]")
for side, (dx, dz) in SIDES.items():
    d.set(15 + dx, 16, 15 + dz, "waxed_oxidized_cut_copper")

# ---------------------------------------------------------------------------- The crown
for x, z in CELLS:
    n = ring(3, x, z)
    if n < 0:
        continue
    r = math.hypot(x - C, z - C)
    if n >= 1:                                                     # Rings within rings around a needle: somebody took a chisel to it
        d.set(x, CROWN, z, "waxed_cut_copper" if n == 1 else "paving_2" if r >= 3.3 else ("cobbled_deepslate" if (x * 3 + z) % 4 else "tuff") if 2.2 <= r < 3.3
              else "paving" if r > 1.5 else "cobbled_deepslate")
    else:
        side = side_of(x, z)
        along = (z if side in ("east", "west") else x) - C
        if z == 16 and x in (9, 21) or z == 15 and x in (9, 21):
            d.set(x, CROWN, z, "paving")
            continue
        d.set(x, CROWN + 1, z, "trim" if abs(along) == 2 or min(abs(x - C), abs(z - C)) > 4 else "grass")
        if abs(along) == 2 and side in ("north", "south"):
            d.set(x, CROWN + 2, z, "trim_wall")
            d.set(x, CROWN + 3, z, BULB)
            d.set(x, CROWN + 4, z, slab("roof"))
        elif abs(along) < 2 or abs(along) == 3 or abs(along) == 4:
            d.set(x, CROWN + 2, z, ("flowering_azalea", "fern", "azalea", "torchflower", "short_grass")[(x * 7 + z * 3) % 5])
for x, z in ((12, 14), (17, 12), (13, 17), (18, 16)):
    d.set(x, CROWN, z, "tuff")
for number, (x, z) in enumerate(SOCKETS):
    d.socket(x, CROWN + 1, z, number)
    # The step on which people knelt, hollowed out by their knees
    sx, sz = (x, z + (1 if z > C else -1)) if x == C else (x + (1 if x > C else -1), z)
    d.set(sx, CROWN, sz, "paving_slab[type=bottom]")
for a in range(48):                                                # A low ring of stone from one to the next
    x, z = round(C + 3.75 * math.sin(a * math.pi / 24)), round(C + 3.75 * math.cos(a * math.pi / 24))
    free(d, x, CROWN + 1, z, slab("trim"))
for x, z in ((15, 18), (15, 12)):
    d.clear(x, CROWN + 1, z, x, CROWN + 1, z)
# The seventh stands higher than the others. Its steps are as sharp as on the first day
d.set(C, CROWN + 1, C, "waxed_chiseled_copper")
d.socket(C, CROWN + 2, C, 6)
for side, (dx, dz) in SIDES.items():
    d.set(C + dx, CROWN + 1, C + dz, stairs("trim", opposite(side)))
d.set(14, CROWN + 1, 14, "cobbled_deepslate_slab[type=bottom]")
d.set(16, CROWN + 1, 16, "trim_slab[type=bottom]")
d.set(16, CROWN + 1, 14, "trim_slab[type=bottom]")
for side in (-1, 1):                                                 # Chained from two sides, to anchors in the ring
    d.box(C + side, CROWN + 2, C, C + 3 * side, CROWN + 2, C, "iron_chain[axis=x]")
    d.set(C + 4 * side, CROWN + 1, C, "waxed_copper_block")
    d.set(C + 4 * side, CROWN + 2, C, "trim")
d.set(16, CROWN + 1, 18, CANDLES)                                   # Something for the six, nothing for the one
d.set(12, CROWN + 1, 18, "candle[candles=2,lit=true]")
d.set(19, CROWN + 1, 17, "potted_torchflower")

# ---------------------------------------------------------------------------- Under the cupboard
def tunnel(x1, y1, z1, x2, y2, z2):
    d.dig(x1, y1, z1, x2, y2, z2)


for y in range(-4, 1):
    d.set(28, y, 9, "ladder[facing=west]")
    d.set(29, y, 9, "wall")
d.set(28, -5, 9, "cobbled_deepslate")
tunnel(20, -4, 9, 27, -3, 9)
tunnel(20, -4, 9, 20, -3, 14)
VAULT = [(x, z) for x, z in CELLS if around(x, z) <= 4.4]
for x, z in VAULT:
    tunnel(x, -5, z, x, -2, z)
    r = around(x, z)
    d.set(x, -6, z, "gold_block" if r < .5 else "polished_blackstone" if r < 1.3 else "waxed_copper_block" if r < 2.2 else "polished_blackstone" if r < 3.2 else "waxed_copper_block" if r < 4 else "polished_deepslate")
d.set(20, -5, 14, "mud_bricks")
d.set(19, -5, 14, stairs("mud_brick", "east"))
d.set(20, -4, 14, "air")
for y in (-5, -4, -3):                                             # A curtain in the doorway
    pass
d.set(19, -2, 14, "mud_bricks")
# The rings are polished here, and lie under a carpet that covers most of them
for x, z in VAULT:
    r = around(x, z)
    if r <= 3.3 and not (x > 15 and z > 15) and r > .5:
        d.set(x, -5, z, "brown_carpet" if (x + z) % 3 else "orange_carpet")
# What they were afraid of: wrapped up warm, and turned to the wall
d.set(12, -5, 14, "packed_mud")
d.set(12, -4, 14, "amethyst_block")
for x, y, z in ((12, -4, 13), (12, -4, 15), (13, -4, 14), (12, -3, 14)):
    d.set(x, y, z, "white_wool" if y == -4 else "light_gray_wool")
d.clear(13, -4, 14, 13, -4, 14)
d.set(13, -4, 14, "air")
d.set(12, -5, 13, "white_wool")
d.set(12, -5, 15, "white_wool")
d.set(13, -5, 14, stairs("mud_brick", "west"))
d.set(12, -2, 14, "iron_chain[axis=y]")
d.loot(15, -5, 10, "vault", "south")
d.set(15, -5, 18, "decorated_pot[facing=north]")
d.set(17, -5, 17, "candle[candles=1,lit=true]")
d.set(13, -5, 17, "decorated_pot[facing=east]")
d.set(18, -2, 12, BULB)
d.set(24, -2, 9, BULB)
for (x, y, z), block in list(d.blocks.items()):                    # No bare earth
    if y < 0 and (block == "air" or block.startswith("ladder")):
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            free(d, x + a, y + b, z + c, "mud_bricks" if (x + y + z) % 3 else "packed_mud")

# ---------------------------------------------------------------------------- Two kiosks at the back corners, and what hangs down everywhere
for cx in (4, 26):
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        x, z = cx + dx, 4 + dz
        if ring(0, x, z) >= 0 and ring(1, x, z) < 1:
            d.clear(x, 6, z, x, 8, z)
            d.box(x, 6, z, x, 8, z, "trim_wall")
    for x in range(cx - 3, cx + 4):
        for z in range(1, 8):
            r = math.hypot(x - cx, z - 4)
            if r <= 2.6:
                d.set(x, 9, z, "roof" if r > 1.5 else None)
                if r > 1.5:
                    continue
                d.set(x, 10, z, "roof")
            elif r < 3.3:
                d.set(x, 9, z, slab("roof"))
    d.set(cx, 11, 4, slab("roof"))
    d.set(cx, 9, 4, HANGING)
    d.clear(cx - 1, 6, 3, cx + 1, 8, 5)
d.set(4, 6, 4, "beehive[facing=south]")
d.set(3, 6, 3, "torchflower") if d.get(3, 5, 3) == "grass" else None
d.set(26, 6, 4, "mangrove_slab[type=top]")
d.set(26, 7, 4, "cake[bites=2]")
for step, (half, front, low, high) in enumerate(STEPS[:3]):
    for x, z in CELLS:
        if ring(step, x, z) == 0 and z < 25 and d.random.random() < .5:
            vines(d, x, high - 1, z, d.random.randint(1, 3))
        for dx, dz in SIDES.values():                              # Over the edge, where the wall ends
            a, b = x + dx, z + dz
            if ring(step, x, z) == 0 and ring(step, a, b) < 0 and 0 <= a < S and 0 <= b < 27 and d.get(x, high + 1, z) == "grass" and d.random.random() < .35:
                if d.get(a, high + 1, b) is None and d.get(a, high, b) is None and step:
                    d.set(a, high + 1, b, leaf("azalea" if d.random.random() < .6 else "flowering_azalea"))
                    vines(d, a, high, b, d.random.randint(1, 2))
for z, low, xs in ((28, 7, (8, 9, 10, 11, 5, 6)), (25, 12, (7, 8, 9, 10, 11, 5, 6))):   # Creepers on the walls beside the stairs
    for x in [*xs, *(30 - x for x in xs)]:
        top = max((y for y in range(low, 24) if d.get(x, y, z - 1) in (WARM, "trim") and d.get(x, y, z) is None), default=None)
        if top and d.random.random() < .75:
            for y in range(top, max(low - 1, top - d.random.randint(1, 4)), -1):
                if d.get(x, y, z) is not None or d.get(x, y, z - 1) not in (WARM, "trim"):
                    break
                d.set(x, y, z, "vine[north=true]")
settle(d)
d.save()
