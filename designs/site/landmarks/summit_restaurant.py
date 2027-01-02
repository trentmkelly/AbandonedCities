"""The round restaurant on the very top: a saucer of glass on a stalk, whose floor turns once an hour, or did.

  Layer 0    lobby with cloakroom, toilet, cold store and the back door | terrace all round, with coin telescopes and deck chairs
  Layer 5    the hot kitchen, and two steps up into the space under the turning floor: rollers, a motor, and a crank for when it failed
  Layer 10   the restaurant: bar in the fixed middle, tables on the ring that turns, a fixed sill along the windows
  Layer 18   the lookout on the roof, around the foot of the mast
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable_kit import *
from kit import Design, log

d = Design("summit_restaurant", "Summit restaurant", size=33, world="site")
C = 16
STALK, RIM = 7.4, 13.4


def far(x, z):
    return math.hypot(x - C, z - C)


def angle(x, z):
    """Degrees clockwise from north, seen from above."""
    return math.degrees(math.atan2(x - C, C - z)) % 360


def near(x, z, step, width, offset=0):
    """Is this within `width` blocks of one of the rays that leave the middle every `step` degrees?"""
    turn = (angle(x, z) - offset + step / 2) % step - step / 2
    return abs(far(x, z) * math.sin(math.radians(turn))) <= width


def disc(y, outer, block, inner=-1):
    for x in range(33):
        for z in range(33):
            if inner < far(x, z) <= outer:
                d.set(x, y, z, block)


def inward(x, z):
    """The side on which the middle lies."""
    dx, dz = C - x, C - z
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")


# ------------------------------------------------------------------------------------------------ Terrace

disc(0, 16.3, lambda x, y, z: "foundation" if far(x, z) > 15.3 else "paving_2" if near(x, z, 45, 0.6) or 10.5 < far(x, z) <= 11.5 else "paving")
for x in range(33):
    for z in range(33):
        r = far(x, z)
        if 15.3 < r <= 16.3 and not (z > C and abs(x - C) < 4):
            post = near(x, z, 30, 0.5, 15)
            d.set(x, 1, z, "trim" if post else "trim_wall")
            if post:
                d.set(x, 2, z, slab("trim"))
for x in (12, 20):
    d.set(x, 1, 31, "trim")
    d.set(x, 2, 31, LAMP)
d.box(13, 0, 23, 19, 0, 32, lambda x, y, z: "paving" if abs(x - C) < 3 else "paving_2")
d.box(13, 0, 32, 19, 0, 32, "paving")
telescope(d, 16, 1, 2, "north")
telescope(d, 2, 1, 16, "west")
telescope(d, 30, 1, 16, "east")
telescope(d, 26, 1, 5, "north")
telescope(d, 6, 1, 5, "north")
for x, z, way in ((6, 23, "west"), (5, 21, "west"), (26, 23, "east"), (27, 21, "east"), (4, 11, "west"), (28, 11, "east")):   # Deck chairs
    dx = -1 if way == "west" else 1
    d.set(x, 1, z, slab("mangrove"))
    d.set(x - dx, 1, z, stairs("mangrove", opposite(way)))
for x, z in ((10, 27), (22, 27)):                                   # Tubs beside the way in
    d.set(x, 1, z, "mangrove_planks")
    d.set(x, 2, z, "spruce_leaves[persistent=true]")
    d.set(x, 3, z, "spruce_leaves[persistent=true]")
for x, z in ((8, 26), (24, 26)):
    d.set(x, 1, z, "wood_fence")
    d.set(x, 2, z, "wood_pressure_plate")
    seat(d, x - 1, 1, z, "west")
    seat(d, x + 1, 1, z, "east")

# ------------------------------------------------------------------------------------------------ Stalk

disc(0, STALK, "foundation")
disc(0, STALK - 1, lambda x, y, z: RED if far(x, z) > 5.4 else CREAM if (x + z) % 2 else "polished_granite")
for y in range(1, 10):
    disc(y, STALK, "foundation" if y < 2 else "trim" if y == 5 else "wall", STALK - 1)
disc(5, STALK - 1, lambda x, y, z: "smooth_stone" if (x + z) % 2 else "white_concrete")
# Ribs that spread to carry the saucer
for y in range(1, 10):
    for x in range(33):
        for z in range(33):
            if STALK < far(x, z) <= STALK + (1.3 if y < 4 else 1.3 + (y - 3) * 0.95) and near(x, z, 45, 0.55, 22.5):
                d.set(x, y, z, "foundation" if y < 2 else "accent")
# From layer 6 up the bowl hides the wall, so the kitchen can have its tiles
for y in range(6, 10):
    disc(y, STALK, lambda x, y, z: RED if y == 8 else "smooth_quartz", STALK - 1)
# The underside: a bowl that opens in steps
BOWL = {6: 9.0, 7: 11.0, 8: 12.4, 9: 13.4}
for y, r in BOWL.items():
    lower = BOWL.get(y - 1, STALK)
    disc(y, r, lambda x, y, z: "trim" if y == 9 else "accent" if near(x, z, 45, 0.55, 22.5) else "wall", lower - 1)
disc(7, 10.0, "smooth_stone", STALK - 1)                            # The floor of the space between
for x in range(33):
    for z in range(33):
        r = far(x, z)
        if 13.4 < r <= 14.3:                                        # A lip with lamps
            d.set(x, 10, z, LAMP if near(x, z, 30, 0.5) else slab("trim", top=True))
        for y, out in ((6, 9.9), (7, 11.8), (8, 13.2)):
            if BOWL[y] < r <= out and d.get(x, y, z) is None:
                d.set(x, y, z, stairs("trim", inward(x, z), top=True))

# ------------------------------------------------------------------------------------------------ The saucer

SEAMS = ((5.4, 6.3), (11.4, 12.3))


def floor(x, y, z):
    r = far(x, z)
    if r > 12.3:
        return "polished_granite"
    if r > 11.4 or 5.4 < r <= 6.3:
        return GRATING if near(x, z, 30, 0.8) else STEEL
    if r > 6.3:                                                     # The ring that turns, in wedges
        return "birch_planks" if int(angle(x, z) // 15) % 2 else "spruce_planks"
    return "red_terracotta" if (x + z) % 2 else "polished_granite"


disc(10, RIM, floor)
for x in range(33):
    for z in range(33):
        r = far(x, z)
        if RIM - 1 < r <= RIM:
            post = near(x, z, 22.5, 0.5, 11.25)
            d.set(x, 11, z, RED)
            for y in (12, 13, 14):
                d.set(x, y, z, log("wood_beam") if post else "glass")
        if r <= 14.6:                                               # Roof: a shallow cone, hollow above a white ceiling
            top = 15.5 + max(0, 14.6 - r) * 0.33
            if r > 4.4:
                half = round(top * 2)
                for h in (half - 2, half - 1):
                    low = h % 2 == 0
                    both = half % 2 == 0
                    d.set(x, h // 2, z, "roof" if both else slab("roof", top=not low))
            if r <= RIM - 1 and d.get(x, 15, z) is None:
                d.set(x, 15, z, "smooth_quartz" if int(r) % 3 else "wood")
        if 13.6 < r <= 14.6:
            d.set(x, 15, z, RED)
for turn in range(0, 360, 30):                                      # Lamps in the ceiling, over every table
    x, z = round(C + 9.3 * math.sin(math.radians(turn))), round(C - 9.3 * math.cos(math.radians(turn)))
    d.set(x, 15, z, LAMP)

# The lookout: a smaller drum that breaks through the roof
for y in range(16, 19):
    disc(y, 5.4, lambda x, y, z: "wall" if y < 18 else "trim", 4.4)
disc(18, 4.4, "paving")
for x in range(33):
    for z in range(33):
        if 4.4 < far(x, z) <= 5.4:
            d.set(x, 19, z, RED if not near(x, z, 45, 0.5) else CREAM)

# ------------------------------------------------------------------------------------------------ Stairs

d.clear(14, 15, 13, 15, 17, 20)
d.flight(14, 1, 19, "north", 5, width=2, material="wood", under="wood")
d.flight(18, 6, 13, "south", 5, width=2, material="wood", under=None)
d.flight(14, 11, 20, "north", 8, width=2, material="wood", under="wood")
for z in range(14, 20):
    d.set(16, 6, z, BARS)
for z in range(15, 20):
    d.set(13, 6, z, BARS)
d.box(14, 6, 20, 15, 6, 20, BARS)
for z in range(13, 18):                                             # Around the well in the restaurant
    d.set(16, 11, z, "mangrove_planks")
    d.set(19, 11, z, "mangrove_planks")
d.box(16, 11, 12, 19, 11, 12, "mangrove_planks")
for z in range(16, 21):                                             # Around the well on the roof
    d.set(16, 19, z, BARS)
d.box(14, 15, 21, 15, 17, 21, "wall")

# ------------------------------------------------------------------------------------------------ Mast

for y in range(18, 24):
    d.set(17, y, 15, RED if (y // 2) % 2 else CREAM)
for y in (20, 22):
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(17 + dx, y, 15 + dz, BARS)
d.set(17, 24, 15, LAMP)
d.set(17, 25, 15, "lightning_rod[facing=up]")
telescope(d, 16, 19, 12, "north", step=False)
telescope(d, 20, 19, 17, "east", step=False)
d.set(18, 19, 19, stairs("wood", "south"))
d.set(17, 19, 19, stairs("wood", "south"))

for x in (10, 22):                                                  # Boxes on the roof, to climb back in by
    d.set(x, 18, 16, "wood")

# ------------------------------------------------------------------------------------------------ Lobby, cloakroom, toilet, cold store

for y in range(1, 5):                                               # Main door, in a porch
    d.box(13, y, 23, 19, y, 24, "trim")
d.box(14, 1, 22, 18, 3, 24, "air")
d.clear(14, 1, 22, 18, 3, 24)
d.box(13, 5, 23, 19, 5, 24, slab("trim"))
for x in (14, 18):
    d.door(x, 1, 23, "north", hinge="left" if x == 14 else "right", open=True)
    d.set(x, 3, 24, stairs("trim", "west" if x == 14 else "east", top=True))
d.set(16, 4, 24, LAMP)
peaks(pen(d, "south", 22), 13, 18, big=False)                       # On the roof, where the whole valley saw it
for x in (13, 19):
    d.set(x, 18, 23, stairs("polished_deepslate", "north"))
    d.set(x, 22, 22, LAMP)
d.box(10, 1, 14, 22, 4, 14, lambda x, y, z: "wood" if d.get(x, y, z) is None and far(x, z) < 6.4 else None)
d.door(20, 1, 14, "north", open=True)
d.box(13, 1, 15, 13, 4, 20, "wood")                                 # The toilet lies west of the stairs
d.door(13, 1, 20, "west", open=True)
d.set(13, 3, 20, "wood")
d.set(10, 1, 16, "cauldron")
d.set(10, 1, 18, "water_cauldron[level=2]")
d.set(11, 1, 15, stairs("smooth_quartz", "north"))
d.box(11, 0, 15, 12, 0, 20, "white_concrete")
d.set(12, 4, 17, LAMP)
for z in (16, 17, 18, 19):                                          # Coats
    d.set(21 if z < 19 else 20, 1, z, slab("wood", top=True))
for z, c in ((16, "red"), (17, "brown"), (18, "light_gray")):
    d.set(21, 2, z, c + "_wool")
d.loot(20, 1, 19, "home", "west")
d.set(18, 1, 16, "lectern[facing=south]")
d.set(17, 4, 19, LAMP)
# North: cold store and back door
d.box(11, 1, 10, 12, 1, 12, "barrel[facing=up]")
d.set(11, 2, 11, "barrel[facing=east]")
d.set(12, 1, 10, "packed_ice")
d.set(13, 1, 10, "packed_ice")
d.set(13, 2, 10, "packed_ice")
d.loot(18, 1, 10, "kitchen", "south")
d.set(19, 1, 11, "hay_block")
d.set(20, 1, 11, "melon")
d.set(20, 1, 12, "composter")
d.box(16, 1, 9, 16, 2, 9, "air")
d.door(16, 1, 9, "south", open=True)
d.set(16, 4, 12, LAMP)
d.box(17, 1, 7, 18, 1, 7, "barrel[facing=up]")
d.set(14, 1, 7, "composter")
for y in range(1, 15):                                              # The dumb waiter, from the store up to the bar
    d.set(14, y, 12, chain() if y not in (1,) else "barrel[facing=north]")
for y in (1, 2, 3, 4):
    d.set(13, y, 12, "wood")
    d.set(15, y, 12, "wood")
    d.set(14, y, 13, "wood")

# ------------------------------------------------------------------------------------------------ The hot kitchen

for x, z, block in ((10, 14, "smoker[facing=east]"), (10, 15, "blast_furnace[facing=east]"), (10, 16, "smoker[facing=east]"), (10, 17, "furnace[facing=east]"), (10, 18, "barrel[facing=east]"),
                    (12, 11, "water_cauldron[level=3]"), (11, 12, "cauldron"), (17, 10, "crafting_table"), (18, 10, "barrel[facing=south]"), (12, 21, "barrel[facing=up]"), (20, 20, "barrel[facing=up]"), (11, 20, "barrel[facing=up]")):
    d.set(x, 6, z, block)
for z in range(14, 18):                                             # The hood over the range
    d.set(10, 9, z, "waxed_cut_copper")
    d.set(11, 9, z, "waxed_cut_copper_stairs[facing=west,half=top]")
for z in (15, 16, 17):
    d.set(12, 6, z, "smooth_quartz_slab[type=top]")
d.set(12, 7, 15, "cake[bites=4]")
d.set(12, 7, 17, "flower_pot")
d.box(15, 6, 21, 18, 6, 21, "smooth_quartz_slab[type=top]")
d.set(16, 7, 21, "decorated_pot")
d.set(18, 7, 21, "brown_candle[candles=3,lit=false]")
d.loot(19, 6, 21, "kitchen", "north")
d.set(14, 6, 12, "barrel[facing=north]")
for y in (7, 8, 9):
    d.set(14, y, 12, chain())
for x, z in ((12, 13), (20, 18), (16, 11)):
    d.set(x, 9, z, LAMP)
for side, plane in (("west", 9), ("east", 23)):                     # Small windows in the lobby floor
    window(d, side, plane, 15, 17, 2, 3)

# ------------------------------------------------------------------------------------------------ Under the turning floor

disc(8, 11.3, "air", STALK)
disc(9, 12.3, "air", STALK)
for x in range(33):
    for z in range(33):
        r = far(x, z)
        if STALK < r <= 11.3 and d.get(x, 8, z) == "air":
            d.clear(x, 8, z, x, 8, z)
        if STALK < r <= 12.3 and d.get(x, 9, z) == "air":
            d.clear(x, 9, z, x, 9, z)
        if 10.0 < r <= 11.3:
            d.set(x, 7, z, d.get(x, 7, z) or "smooth_stone")
            d.set(x, 8, z, STEEL if near(x, z, 30, 0.8) else None)
            d.set(x, 9, z, "grindstone[face=floor,facing=" + ("east" if abs(x - C) > abs(z - C) else "north") + "]" if near(x, z, 30, 0.5) else None)
d.set(21, 6, 16, stairs("polished_andesite", "east"))
d.set(22, 7, 16, stairs("polished_andesite", "east"))
d.set(22, 6, 16, stairs("polished_andesite", "west", top=True))
d.set(23, 7, 16, "smooth_stone")
d.box(23, 8, 16, 23, 9, 16, "air")
d.clear(21, 7, 16, 21, 9, 16)
d.clear(22, 8, 16, 23, 9, 16)
# The motor, and the crank that somebody fitted when it stopped
d.box(24, 8, 20, 25, 8, 21, RED)
d.set(24, 9, 21, rod("x"))
d.set(25, 9, 21, BRASS)
d.set(25, 9, 20, LAMP)
d.set(25, 8, 13, STEEL)
d.set(25, 9, 13, "grindstone[face=floor,facing=north]")
d.set(24, 8, 12, stairs("spruce", "north"))
d.set(23, 8, 11, "barrel[facing=up]")
d.set(23, 9, 11, "flower_pot")
d.loot(9, 8, 20, "treasure", "north")
d.set(8, 8, 19, "red_carpet")
d.set(8, 8, 18, "white_carpet")

# ------------------------------------------------------------------------------------------------ The restaurant

for x in range(17, 21):                                             # The bar, south of the stairs, and its shelves
    d.set(x, 11, 20, "mangrove_planks")
d.set(20, 11, 19, "mangrove_planks")
d.set(20, 11, 18, "mangrove_planks")
d.set(18, 12, 20, "decorated_pot")
d.set(20, 12, 19, "brewing_stand")
d.set(17, 12, 20, "flower_pot")
d.set(16, 11, 18, "barrel[facing=south]")
d.set(16, 11, 19, "barrel[facing=east]")
d.set(16, 12, 18, "chiseled_bookshelf[facing=east]")
d.set(16, 12, 19, "chiseled_bookshelf[facing=east]")
d.loot(16, 11, 20, "shop", "east")
d.box(13, 11, 12, 13, 11, 17, "mangrove_planks")                    # Serving table by the dumb waiter
d.set(13, 12, 14, "cake")
d.set(13, 12, 16, "decorated_pot")
d.set(14, 11, 12, "barrel[facing=north]")
for y in (12, 13, 14):
    d.set(14, y, 12, chain())
d.set(12, 11, 18, "note_block")                                     # A small stage for the trio
d.set(12, 11, 19, "jukebox")
d.set(12, 11, 20, "bell[attachment=floor,facing=west]")
CLOTH = ("red_carpet", "white_carpet")
for i in range(12):                                                 # Twelve tables on the ring
    t = math.radians(i * 30 + 15)
    x, z = round(C + 9.0 * math.sin(t)), round(C - 9.0 * math.cos(t))
    along = abs(x - C) < abs(z - C)
    if i == 4:                                                      # Three tables pushed aside, and blankets on the floor
        d.box(x, 11, z, x, 11, z, "red_carpet")
        d.set(x + 1, 11, z, "white_carpet")
        d.set(x, 11, z + 1, "brown_carpet")
        d.set(x - 1, 11, z, "white_wool")
        d.set(x, 11, z - 1, "candle[candles=2,lit=false]")
        continue
    d.set(x, 11, z, "wood_fence")
    d.set(x, 12, z, CLOTH[i % 2])
    for s in (-1, 1):
        if i == 7 and s > 0:
            continue                                                # Somebody ate alone
        if along:
            seat(d, x + s, 11, z, "west" if s < 0 else "east")
        else:
            seat(d, x, 11, z + s, "north" if s < 0 else "south")
for turn in range(0, 360, 45):                                      # On the sill: plants and small telescopes
    x, z = round(C + 11.9 * math.sin(math.radians(turn))), round(C - 11.9 * math.cos(math.radians(turn)))
    if d.get(x, 11, z) is None:
        d.set(x, 11, z, "potted_spruce_sapling" if turn % 90 else "polished_deepslate_wall")
        if turn % 90 == 0:
            d.set(x, 12, z, f"lightning_rod[facing={['north', 'east', 'south', 'west'][turn // 90]}]")
d.save()
