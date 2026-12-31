"""An inn that nobody built all at once: it moved into a mushroom, and both went on growing.

  Foot     the tap room in the stem, and a kitchen that bulges out of its side
  Outside  a ramp that winds around the stem, tables under the brim
  Cap      three rooms for guests, each a slice, and no two alike
  Above    the hollow under the crown, which only the innkeeper knew
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "..")]
from kit import Design, SIDES, opposite, slab, stairs
from warm import *

S, C = 13, 6
d = Design("mushroom_inn", "Mushroom inn", type="garden", size=S, world="hidden")
ALL = "[down=true,east=true,north=true,south=true,up=true,west=true]"
STEM, SKIN, PLANK = "mushroom_stem" + ALL, "red_mushroom_block" + ALL, "mangrove_planks"
PORES = "mushroom_stem" + ALL.replace("true", "false")
FLOOR = 8                                                            # Of the rooms in the cap
CELLS = [(x, z) for x in range(S) for z in range(S)]
far = lambda x, z, cx=C, cz=C: math.hypot(x - cx, z - cz)
KITCHEN = (9.6, 5.4)
turn = lambda x, z: math.degrees(math.atan2(C - x, z - C)) % 360      # 0 is south, and on through west, north and east

# ---------------------------------------------------------------------------- Ground
for x, z in CELLS:
    d.set(x, 0, z, "paving" if abs(x - C) <= 1 and z > C or far(x, z) < 5.8 and z > 7 and x > 5 else "grass")

# ---------------------------------------------------------------------------- Stem
def thick(y):
    return 4.35 if y == 1 else 4.05 if y <= 4 else 3.2 if y <= 6 else 4.05


for x, z in CELLS:
    r = far(x, z)
    for y in range(1, FLOOR):
        if r <= thick(y):
            inner = 3.1 if y < 5 else -1
            if r > inner:
                d.set(x, y, z, "foundation" if y == 1 else STEM)
    if r <= 3.1:
        d.set(x, 0, z, PLANK if (x + z) % 2 else "stripped_mangrove_wood")
# The kitchen
kx, kz = KITCHEN
for x, z in CELLS:
    r = far(x, z, kx, kz)
    if r <= 3.3:
        if r <= 2.3:
            d.set(x, 0, z, "terracotta" if (x + z) % 2 else "mud_bricks")
            d.clear(x, 1, z, x, 3, z)
        elif far(x, z) > 3.1:
            d.box(x, 1, z, x, 3, z, lambda x, y, z: "foundation" if y == 1 else "wall")
        if far(x, z) > 3.6:
            d.set(x, 4, z, "roof" if r <= 2.5 else slab("roof"))
            if r <= 1.6:
                d.set(x, 5, z, "grass" if r < 1.2 else slab("roof"))
for x, z in CELLS:                                                   # An arch between the two
    if far(x, z) <= 4.4 and x > 7 and abs(z - 5.5) < 1.1:
        d.clear(x, 1, z, x, 3, z)
        d.set(x, 0, z, PLANK)

# ---------------------------------------------------------------------------- Cap
WIDE = {7: 6.45, 8: 6.45, 9: 6.45, 10: 6.3, 11: 5.9, 12: 5.4, 13: 4.9, 14: 4.2, 15: 3.3, 16: 1.5}
ROOM = {9: 5.4, 10: 5.3, 11: 4.9, 13: 3.7, 14: 3.2}
for x, z in CELLS:
    r = far(x, z)
    for y, wide in WIDE.items():
        if r > wide or y == 7 and r < 5.3 or y in ROOM and r <= ROOM[y]:
            continue
        if y == 7:                                                   # The brim curls down
            d.set(x, y, z, "roof" if r > 5.7 else slab("roof", top=True))
        elif y == 8:
            d.set(x, y, z, "roof" if r > 5.7 else PLANK)
        elif y == 12 and r <= 4.6:
            d.set(x, y, z, PLANK)
        else:
            d.set(x, y, z, SKIN)
    if 3.9 < r < 5.3 and d.get(x, 7, z) is None:
        d.set(x, 7, z, "wood" if round(math.degrees(math.atan2(x - C, z - C)) / 18) % 2 else slab("wood", top=True))                       # Gills
SPOTS = [(5, 16, 4.5), (3, 13.5, 8.5), (9.5, 13, 8), (6, 12, 11.5), (10.5, 12.5, 3), (2, 12.5, 3), (.2, 10.5, 7), (12, 10.6, 5.5), (10.6, 10, 10.6), (2, 10, 11), (6, 10.6, 0), (9.5, 10, 1), (2, 10, 1.6)]
for sx, sy, sz in SPOTS:
    for (x, y, z), block in list(d.blocks.items()):
        if block == SKIN and math.dist((x, y, z), (sx, sy, sz)) <= 1.35:
            d.set(x, y, z, "calcite")

# ---------------------------------------------------------------------------- The ramp around the stem
ring_ = []
for a in range(0, 720):
    t = math.radians(28 + a * .5)
    x, z = round(C - 4.9 * math.sin(t)), round(C + 4.9 * math.cos(t))
    if ring_ and ring_[-1] == (x, z):
        continue
    if ring_ and abs(ring_[-1][0] - x) + abs(ring_[-1][1] - z) == 2:
        px, pz = ring_[-1]
        ring_.append((px, z) if far(px, z) > far(x, pz) else (x, pz))
    ring_.append((x, z))
STEPS = ring_[:15]
for i, (x, z) in enumerate(STEPS):
    y = 1 + i // 2
    d.clear(x, y, z, x, min(y + 3, 11) if i > 8 else min(y + 3, 7), z)
    d.set(x, y, z, slab("wood", top=i % 2 == 1))
    if i >= 9:
        for dx, dz in SIDES.values():                                # A rail in the hall above
            a, b = x + dx, z + dz
            if far(a, b) < far(x, z) and (a, b) not in STEPS and i < 13 and d.get(a, 8, b):
                free(d, a, 9, b, "mangrove_fence")
    elif i > 1:
        for dx, dz in SIDES.values():                                # And one outside
            a, b = x + dx, z + dz
            if 0 <= a < S and 0 <= b < S and far(a, b) > far(x, z) and (a, b) not in STEPS:
                free(d, a, y, b, "wood_fence" if i % 2 == 0 else slab("wood", top=True)) if i % 2 == 0 else free(d, a, y + 1, b, "wood_fence")
d.set(STEPS[0][0], 0, STEPS[0][1], "paving")

# ---------------------------------------------------------------------------- Tap room
for y in (1, 2, 3):
    d.clear(6, y, 9, 6, y, 10)
d.set(6, 0, 9, "trim")
d.set(6, 0, 10, "trim")
d.door(6, 1, 9, "north", "wood", open=True)
d.set(6, 3, 9, "orange_stained_glass")
for x, z in ((5, 10), (7, 10)):
    d.box(x, 1, z, x, 3, z, "wood_log[axis=y]")
d.box(5, 4, 10, 7, 4, 11, slab("roof"))
d.set(6, 4, 10, "roof")
d.set(6, 3, 10, HANGING)
for x, z, glass in ((2, 6, "yellow"), (4, 3, "orange"), (6, 2, "yellow"), (3, 8, "orange")):   # Small round windows
    for a, b in ((x, z), (x - 1, z), (x, z - 1), (x + 1, z), (x, z + 1)):
        if 3.1 < far(a, b) <= 4.1 and d.get(a, 2, b) == STEM and (a == x or b == z) and math.atan2(a - 6, b - 6) == math.atan2(x - 6, z - 6):
            d.set(a, 2, b, glass + "_stained_glass")
# The bar stands between the guests and the kitchen
d.set(8, 1, 4, "barrel[facing=west]")
d.set(8, 2, 4, "decorated_pot[facing=west]")
d.set(8, 1, 7, "mangrove_slab[type=top]")
d.set(8, 2, 7, CANDLES)
d.set(7, 1, 8, "mangrove_slab[type=top]")
d.set(7, 2, 8, "cake[bites=5]")
d.set(4, 1, 6, "mangrove_fence")
d.set(4, 2, 6, "orange_carpet")
d.set(3, 1, 6, stairs("mangrove", "west"))
d.set(4, 1, 7, stairs("mangrove", "south"))
d.set(5, 1, 4, "mangrove_fence")
d.set(5, 2, 4, "brown_carpet")
d.set(5, 1, 3, stairs("mangrove", "north"))
d.set(4, 1, 4, stairs("mangrove", "west"))
d.set(6, 1, 3, "note_block")
d.set(6, 4, 6, BULB)
# Kitchen
for x, z, block in ((9, 3, "smoker[facing=south,lit=true]"), (10, 3, "campfire[facing=south,lit=true]"), (11, 4, "water_cauldron[level=3]"), (11, 5, "mangrove_slab[type=top]"), (11, 6, "crafting_table"), (10, 7, "barrel[facing=up]"),
                    (9, 7, "barrel[facing=north]")):
    if far(x, z, kx, kz) <= 2.6:
        d.set(x, 1, z, block)
        d.set(x, 0, z, "terracotta")
d.set(10, 2, 3, "cauldron")
for x in (9, 10):                                                    # The back of the oven shows outside
    d.box(x, 1, 2, x, 2, 2, "mud_bricks")
    d.set(x, 3, 2, stairs("mud_brick", "south"))
for z in range(4, 8):                                                # Where the stem leans over the counter
    free(d, 8, 4, z, STEM)
for z in (3, 8):
    d.set(9, 4, z, "roof")
d.set(11, 2, 5, "cake[bites=0]")
d.set(11, 2, 6, "potted_brown_mushroom")
d.loot(10, 2, 7, "pantry", "north")
d.set(9, 3, 5, None)
d.set(12, 2, 5, "orange_stained_glass")
d.set(10, 4, 5, BULB)

# ---------------------------------------------------------------------------- The rooms in the cap: a hall where the ramp arrives, and three slices
UP = FLOOR + 1
inside = lambda x, z: far(x, z) <= 5.4 and (x, z) not in STEPS
grown = lambda x, y, z: d.get(x, y, z) if d.get(x, y, z) or not inside(x, z) else PORES if y > UP else "stripped_mangrove_log[axis=y]"
d.box(7, UP, 1, 7, UP + 2, 6, grown)
d.box(8, UP, 6, 11, UP + 2, 6, grown)
d.box(1, UP, 6, 4, UP + 2, 6, grown)
d.box(1, UP + 1, 6, 1, UP + 2, 6, PORES)
d.set(1, UP, 6, "stripped_mangrove_log[axis=y]")
d.box(5, UP, 6, 5, UP + 2, 7, grown)
d.box(7, UP, 7, 7, UP + 2, 7, grown)
d.box(6, UP, 8, 6, UP + 2, 11, grown)
d.door(7, UP, 4, "east", "mangrove", open=False)
d.door(7, UP, 7, "east", "mangrove", open=True)
d.door(5, UP, 7, "west", "mangrove", open=False)
# Hall
d.box(4, UP, 3, 5, UP, 5, "brown_carpet")
d.box(6, UP, 2, 6, UP, 6, "orange_carpet")
d.set(4, UP, 5, "bookshelf")
d.set(4, UP + 1, 5, "potted_fern")
d.set(5, UP + 2, 4, BULB)
# North-east, for those who can pay: a bath, a stove and a wardrobe
d.bed(8, UP, 3, "north", "orange")
d.set(9, UP, 2, "mangrove_slab[type=top]")
d.set(9, UP + 1, 2, CANDLES)
d.set(10, UP, 3, "campfire[facing=west,lit=true]")
d.box(10, UP + 1, 3, 10, 14, 3, "mud_brick_wall")
d.set(10, 15, 3, "campfire[lit=true]")
d.set(11, UP, 4, "water_cauldron[level=3]")
d.set(11, UP, 5, "white_wool")
d.set(10, UP, 4, "white_carpet")
d.set(10, UP, 5, "white_carpet")
d.box(8, UP, 5, 8, UP + 2, 5, PLANK)
d.set(8, UP + 1, 5, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]")
d.door(9, UP, 4, "south", "mangrove", open=False)
d.set(9, UP + 2, 4, PLANK)
d.box(10, UP + 1, 5, 10, UP + 2, 5, PLANK)
d.set(10, UP, 5, PLANK)
for y in range(UP, UP + 4):                                          # which has no back
    d.set(9, y, 5, "ladder[facing=north]")
# South-east, for a family: three beds and a game on the floor
d.bed(10, UP, 7, "east", "yellow")
d.bed(9, UP, 9, "east", "brown")
d.bed(7, UP, 10, "south", "red")
d.set(10, UP, 8, "mangrove_slab[type=top]")
d.set(10, UP + 1, 8, "candle[candles=2,lit=true]")
d.set(8, UP, 8, "white_carpet")
d.set(7, UP, 8, "orange_carpet")
d.set(8, UP, 9, "orange_carpet")
d.loot(8, UP, 10, "home", "north")
d.set(8, UP + 2, 8, BULB)
# South-west: a painter, who has been here since spring
d.bed(2, UP, 8, "west", "white")
d.set(3, UP, 10, "loom[facing=north]")
d.set(3, UP + 1, 10, "potted_red_tulip")
d.set(5, UP, 9, "mangrove_fence")
d.set(5, UP + 1, 9, "yellow_carpet")
d.set(4, UP, 9, "red_carpet")
d.set(4, UP, 8, "light_blue_carpet")
d.set(5, UP, 10, "water_cauldron[level=1]")
d.set(4, UP + 2, 8, BULB)
# Round windows
for angle, y0 in ((23, 9), (75, 9), (337, 9), (285, 9), (240, 10), (187, 9), (140, 10)):
    t = math.radians(angle)
    wx, wz = C - 5.9 * math.sin(t), C + 5.9 * math.cos(t)
    for x, z in CELLS:
        for y in (y0, y0 + 1):
            if math.hypot(x - wx, z - wz) <= .95 and d.get(x, y, z) in (SKIN, "calcite"):
                d.set(x, y, z, ("orange" if y == y0 else "yellow") + "_stained_glass")
# Under the crown
AT = 13
for x, z in ((5, 5), (6, 5), (7, 5), (6, 6), (5, 6), (7, 6), (6, 7)):
    d.set(x, AT, z, "orange_carpet" if (x + z) % 2 else "brown_carpet")
d.loot(4, AT, 6, "vault", "east")
d.set(4, AT, 7, "decorated_pot[facing=east]")
d.set(4, AT, 5, "barrel[facing=up]")
d.set(5, AT, 8, "red_mushroom")
d.set(7, AT, 8, "brown_mushroom")
d.set(6, AT, 8, "candle[candles=2,lit=true]")
d.set(6, 15, 6, BULB)
# ---------------------------------------------------------------------------- Under the brim
d.set(10, 1, 10, "wood_fence")
d.set(10, 2, 10, "orange_carpet")
d.set(9, 1, 10, stairs("wood", "west"))
d.set(11, 1, 10, stairs("wood", "east")) if far(11, 10) < 9 else None
d.set(9, 1, 11, "barrel[facing=up]")
d.set(9, 2, 11, "candle[candles=2,lit=true]")
for x, z in ((9, 11), (2, 2), (11, 8), (4, 12), (8, 0)):
    low = next((y for y in range(7, 4, -1) if d.get(x, y, z) is None and d.get(x, y + 1, z) is not None), None)
    if low:
        d.set(x, low, z, "iron_chain[axis=y]")
        d.set(x, low - 1, z, HANGING)
for x, z in ((1, 9), (3, 1), (10, 1), (12, 8)):
    top = next((y for y in range(7, 4, -1) if d.get(x, y, z) is None and d.get(x, y + 1, z) is not None), None)
    if top:
        vines(d, x, top, z, 2)
d.life(6, 1, 7, "copper_golem")
for x, z in CELLS:                                                   # Smaller ones, and ferns
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and (x * 5 + z * 3) % 7 < 4 and (x, z) not in STEPS[:2]:
        d.set(x, 1, z, ("red_mushroom", "fern", "azalea", "brown_mushroom", "short_grass", "flowering_azalea")[(x + 2 * z) % 6])
d.save()
