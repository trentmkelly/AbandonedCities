"""The good farm: a gambrel barn with a loft, a stave silo and a white-porched house round one yard.

Everything they owned is on the trailer behind the tractor, pointing at the road. It never left. Up in the loft is what
somebody built through the winters: an aeroplane, wider than any door of the barn.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("farmstead_1", "Farm", type="farmstead", world="town", entrance=15)
S = d.size
rnd = d.random
RED, WHITE = "mangrove_planks", "white_concrete"          # barn paint


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- the ground

def ground(x, y, z):
    if z <= 4:
        return "grass" if 23 <= x <= 27 or x == 0 or x == S - 1 else "farmland[moisture=0]"
    if 14 <= x <= 16 and z >= 25:
        return "dirt_path" if x != 15 else rnd.choice(["coarse_dirt", "grass", "dirt_path"])
    if 13 <= x <= 32 and 26 <= z <= 32 or 12 <= x <= 17 and z >= 14:
        return rnd.choice(["gravel", "dirt_path", "coarse_dirt", "gravel"] if min(x - 12, 33 - x, 33 - z) > 0 else ["coarse_dirt", "grass"])
    if 23 <= x <= 27 and z < 8:
        return "dirt_path"
    return "coarse_dirt" if rnd.random() < 0.06 else "grass"


d.box(0, 0, 0, S - 1, 0, S - 1, ground)
for x in range(23, 28):
    for z in range(0, 5):
        d.set(x, 0, z, "dirt_path" if x in (24, 26) else rnd.choice(["grass", "coarse_dirt"]))
for x in range(1, S - 1):                                    # the last sowing, never cut
    for z in range(0, 5):
        if not 23 <= x <= 27 and rnd.random() < 0.88:
            d.set(x, 1, z, f"wheat[age={rnd.choice([7, 7, 7, 6, 5])}]")
for x in range(0, S):
    if not 24 <= x <= 26 and x not in (6, 7):
        d.set(x, 1, 6, "wood_fence")
for x in (24, 25, 26):
    d.set(x, 1, 6, "wood_fence_gate[facing=south,open=true]")

# ---------------------------------------------------------------- the barn, x 18-32, z 8-25, gable to the yard

BX1, BX2, BZ1, BZ2, RIDGE, LOFT = 18, 32, 8, 25, 25, 6


def bottom(x):
    """The lowest layer of the roof above this column."""
    i = 8 - abs(x - RIDGE)
    return (6, 7, 9, 11, 13, 13, 14, 14, 15)[i]


def roof_at(x, z):
    i, low = 8 - abs(x - RIDGE), bottom(x)
    up = "east" if x < RIDGE else "west"
    if i == 0:
        d.set(x, low, z, stairs("roof", up))
    elif i <= 3:
        d.set(x, low, z, "roof")
        d.set(x, low + 1, z, stairs("roof", up))
    else:
        d.set(x, low, z, slab("roof") if i % 2 == 0 else "roof")


d.box(BX1, 0, BZ1, BX2, 0, BZ2, "foundation")
d.box(19, 0, 9, 31, 0, 24, "packed_mud")
d.box(23, 0, 8, 27, 0, 25, "cobbles")
d.walls(BX1, 1, BZ1, BX2, 6, BZ2, RED)
d.walls(BX1, 1, BZ1, BX2, 1, BZ2, "foundation")
for x in range(BX1, BX2 + 1):
    for z in (BZ1, BZ2):
        d.box(x, 2, z, x, bottom(x) - 1, z, RED)
d.box(19, LOFT, 9, 31, LOFT, 24, "floor")
for x in range(17, 34):
    for z in range(7, 27):
        roof_at(x, z)
# White boards at the corners, and the beam of the loft
for z, out in ((BZ1, -1), (BZ2, 1)):
    for x in (BX1, BX2):
        d.box(x, 2, z, x, 6, z, WHITE)
    d.box(BX1 + 1, LOFT, z, BX2 - 1, LOFT, z, log("wood_beam", "x"))
# Posts carry the eaves
for z in (9, 13, 17, 21, 24):
    for x in (17, 33):
        d.box(x, 1, z, x, 5, z, "wood_beam")
for z in range(10, 25):
    if z in (11, 15, 19, 23):
        for x in (BX1, BX2):
            d.set(x, 3, z, "glass_pane")
            d.set(x + (1 if x == BX2 else -1), 4, z, trap("wood", "east" if x == BX2 else "west"))

# The great door: two leaves slid aside, red with white braces
d.clear(23, 1, BZ2, 27, 4, BZ2)
d.box(22, 5, BZ2, 28, 5, BZ2, WHITE)
for x1 in (19, 28):
    for i in range(3):
        for y in range(1, 5):
            brace = i == (y - 1) if x1 == 19 else 3 - i == y
            d.set(x1 + i, y, BZ2 + 1, RED if brace or y == 4 and i == 1 else WHITE)
d.box(19, 5, BZ2 + 1, 30, 5, BZ2 + 1, slab("wood", top=True))
# The loft door under its hood, and the beam to hoist hay
d.clear(24, 8, BZ2, 26, 10, BZ2)
for y in (7, 8, 9, 10, 11):
    for x in (23, 27):
        d.set(x, y, BZ2, WHITE)
d.box(24, 11, BZ2, 26, 11, BZ2, WHITE)
d.box(24, 7, BZ2, 26, 7, BZ2, "wood_beam[axis=x]")
for x in (22, 28):
    for y in (8, 9, 10):
        d.set(x, y, BZ2 + 1, trap("wood", "south", open=True))
for z in (27, 28):
    for x in (24, 25, 26):
        roof_at(x, z)
d.set(24, 14, 28, slab("roof"))
d.set(26, 14, 28, slab("roof"))
d.box(RIDGE, 13, 24, RIDGE, 13, 28, log("wood_beam", "z"))
d.box(RIDGE, 14, 25, RIDGE, 14, 28, log("wood_beam", "z"))
d.set(RIDGE, 12, 28, "iron_chain[axis=y]")
d.set(RIDGE, 11, 28, "iron_chain[axis=y]")
d.set(RIDGE, 10, 28, "hay_block")
# Back door to the field, and a round-headed light above
d.clear(24, 1, BZ1, 26, 3, BZ1)
d.box(23, 1, BZ1, 23, 4, BZ1, WHITE)
d.box(27, 1, BZ1, 27, 4, BZ1, WHITE)
d.box(24, 4, BZ1, 26, 4, BZ1, WHITE)
d.box(24, 9, BZ1, 26, 10, BZ1, "glass_pane")
d.box(23, 8, BZ1, 27, 8, BZ1, WHITE)
# Ventilator with a weather vane
d.box(24, 15, 15, 26, 15, 17, "wood")
d.walls(24, 16, 15, 26, 17, 17, trap("wood", "north", open=True))
for x in (24, 26):
    for z in (15, 17):
        d.box(x, 15, z, x, 17, z, WHITE)
d.box(25, 16, 16, 25, 17, 16, "wood_beam")
d.box(24, 18, 15, 26, 18, 17, slab("roof"))
d.set(25, 18, 16, "roof")
d.set(25, 19, 16, slab("roof"))
d.set(25, 20, 16, "lightning_rod[facing=up]")

# ---- Inside: an aisle, stalls to the west, stairs, bench and pens to the east
for x in (22, 28):
    for z in (11, 14, 17, 20, 23):
        d.box(x, 1, z, x, LOFT - 1, z, "wood_beam")
for z in (11, 14, 17, 20, 23):
    d.box(23, 5, z, 27, 5, z, log("wood_beam", "x"))
for z in (11, 14, 17, 20, 23):
    d.box(19, 1, z, 21, 1, z, "wood")
    d.box(19, 2, z, 21, 2, z, "wood_fence")
for z1, z2, kind in ((9, 10, "calf"), (12, 13, "cow"), (15, 16, "cow"), (18, 19, "horse"), (21, 22, "feed")):
    if kind == "feed":
        d.box(19, 1, z1, 20, 1, z2, "white_wool")
        d.box(19, 2, z1, 19, 2, z2, "white_wool")
        d.set(20, 2, z2, "white_wool_slab[type=bottom]")
        d.loot(21, 1, z1, "warehouse", "east")
        continue
    d.set(22, 1, z1, "wood_fence_gate[facing=east,open=true]")
    d.set(22, 1, z2, "wood_fence")
    d.set(19, 1, z1, "composter[level=4]" if kind == "cow" else "water_cauldron[level=2]")
    for x in (20, 21):
        for z in (z1, z2):
            if rnd.random() < 0.6:
                d.set(x, 1, z, "yellow_carpet")
    d.set(19, 1, z2, {"cow": "hay_block", "calf": "hay_block", "horse": "hay_block[axis=x]"}[kind])
d.set(21, 1, 13, "cauldron")                                 # milking: pail and stool
d.set(20, 1, 13, slab("wood"))
d.set(19, 1, 24, "hay_block")
d.set(20, 1, 24, "hay_block[axis=x]")
d.set(19, 2, 24, "hay_block[axis=z]")
# East: pen with a trough, bench, and the stairs along the wall
d.box(28, 1, 20, 28, 1, 20, "wood_beam")
for z in (21, 22):
    d.set(28, 1, z, "wood_fence" if z == 22 else "wood_fence_gate[facing=west,open=true]")
d.box(29, 1, 20, 31, 1, 20, "wood")
d.box(29, 2, 20, 31, 2, 20, "wood_fence")
d.box(29, 1, 23, 31, 1, 23, "wood")
d.box(31, 1, 21, 31, 1, 22, "water_cauldron[level=1]")
d.set(30, 1, 22, "yellow_carpet")
d.set(29, 1, 21, "yellow_carpet")
d.set(31, 1, 24, "barrel[facing=up]")
d.set(30, 1, 24, "barrel[facing=up]")
d.set(31, 2, 24, "barrel[facing=south]")
d.flight(31, 1, 18, "north", LOFT, width=1)
for i, z in enumerate(range(17, 12, -1)):
    d.set(30, LOFT + 1, z, "wood_fence")
d.set(30, LOFT + 1, 18, "wood_fence")
d.set(31, LOFT + 1, 19, "wood_fence")
d.set(30, LOFT + 1, 19, "wood_fence")
d.set(29, 1, 9, "crafting_table")                            # the bench: propeller blanks and an engine in bits
d.set(30, 1, 9, "smithing_table")
d.set(31, 1, 9, "wood")
d.set(31, 2, 9, "wood_slab[type=bottom]")
d.set(28, 1, 9, "barrel[facing=up]")
d.loot(31, 1, 10, "tools", "west")
d.set(29, 1, 12, "anvil[facing=north]")
d.set(29, 2, 9, "lightning_rod[facing=east]")
d.set(30, 3, 9, "wood_shelf[facing=south]")
d.set(29, 3, 9, "wood_shelf[facing=south]")
d.set(28, 1, 15, "light_gray_concrete")
d.set(28, 1, 16, "gray_concrete")
d.set(28, 2, 16, "hopper[facing=down]")
for z in (12, 18):
    d.set(25, 5, z + 0, "wood_beam[axis=z]")
    d.set(25, 5, z, "redstone_lamp")
    d.box(24, 5, z, 24, 5, z, "wood_beam[axis=x]")
    d.box(26, 5, z, 26, 5, z, "wood_beam[axis=x]")
    d.set(23, 5, z, "wood_beam[axis=x]")
    d.set(27, 5, z, "wood_beam[axis=x]")

# ---- The loft: hay at the front, a trap to throw it down, and the aeroplane
d.clear(24, LOFT, 20, 26, LOFT, 21)
for x in range(23, 28):
    for z in (19, 22):
        if x != 25 or z == 19:
            d.set(x, LOFT + 1, z, "wood_fence")
for z in (20, 21):
    d.set(23, LOFT + 1, z, "wood_fence")
    d.set(27, LOFT + 1, z, "wood_fence")
for x, z, h in ((19, 24, 2), (20, 24, 3), (21, 24, 2), (22, 24, 1), (19, 23, 2), (20, 23, 2), (21, 23, 1), (19, 22, 1), (20, 22, 1), (19, 21, 1), (28, 24, 1), (29, 24, 3), (30, 24, 2), (31, 24, 2), (30, 23, 2), (31, 23, 1), (31, 22, 1)):
    for y in range(h):
        d.set(x, LOFT + 1 + y, z, f"hay_block[axis={rnd.choice('xyz')}]")
P = LOFT + 1
d.box(25, P + 1, 10, 25, P + 1, 17, "white_wool")             # fuselage, nose to the south
d.box(25, P + 2, 14, 25, P + 2, 14, trap("wood", "south", open=True))
d.set(25, P + 1, 13, "brown_wool_stairs[facing=north,half=bottom]")
d.set(25, P + 1, 17, "light_gray_concrete")
d.set(25, P, 16, "polished_blackstone_wall")
d.box(20, P + 1, 15, 24, P + 1, 16, "white_wool_slab[type=top]")
d.box(26, P + 1, 15, 28, P + 1, 16, "white_wool_slab[type=top]")
d.box(29, P + 1, 15, 29, P + 1, 16, "wood_fence")             # the last ribs have no cloth yet
d.set(25, P + 2, 10, "red_wool")                              # tail
d.set(25, P + 2, 11, "red_wool_slab[type=bottom]")
d.set(24, P + 1, 10, "red_wool_slab[type=top]")
d.set(26, P + 1, 10, "red_wool_slab[type=top]")
d.set(25, P, 11, "wood_fence")
d.set(21, P, 14, "wood")                                      # a trestle to work from
d.set(23, P, 16, "black_terracotta")
d.set(27, P, 16, "black_terracotta")
for x in (24, 26):
    d.set(x, P + 1, 18, trap("wood", "south", open=True))      # propeller
d.set(25, P + 1, 18, "iron_trapdoor[facing=south,half=bottom,open=true]")
d.set(21, P, 10, "cartography_table")
d.set(20, P, 10, "lectern[facing=south]")
d.set(22, P, 10, "loom[facing=south]")
d.set(20, P, 12, "white_wool")
d.set(19, P, 12, "white_wool")
d.set(19, P + 1, 12, "red_wool_slab[type=bottom]")
d.loot(29, P, 10, "treasure", "south")
d.set(28, P, 10, "barrel[facing=up]")
d.set(28, P + 1, 10, "candle[candles=2,lit=false]")

# ---------------------------------------------------------------- the silo

CX, CZ, R, SH = 13, 11, 3.3, 17
d.cylinder(CX, 0, CZ, R, 0, "smooth_stone")
d.cylinder(CX, 1, CZ, R, SH, lambda x, y, z: "trim" if y % 4 == 1 else "accent", hollow=True, inner=2.3)
d.cylinder(CX, 1, CZ, 2.3, 13, "hay_block")
for x in range(CX - 3, CX + 4):
    for z in range(CZ - 3, CZ + 4):
        far = math.hypot(x - CX, z - CZ)
        if far <= R:
            h = round(6.6 * math.sqrt(max(0, 1 - (far / 3.6) ** 2)))   # a cap of sheet iron, in halves
            d.box(x, SH + 1, z, x, SH + h // 2, z, "light_gray_concrete") if h > 1 else None
            if h % 2:
                d.set(x, SH + 1 + h // 2, z, "light_gray_concrete_slab[type=bottom]")
d.set(CX, SH + 4, CZ, "light_gray_concrete")
d.set(CX, SH + 5, CZ, "lightning_rod[facing=up]")
for y in range(1, 17):
    d.set(CX, y, CZ + 4, "ladder[facing=south]")
    if y > 3:
        d.set(CX - 1, y, CZ + 4, trap("iron", "west", open=True)) if y % 3 == 0 else None
        d.set(CX + 1, y, CZ + 4, trap("iron", "east", open=True)) if y % 3 == 0 else None
d.clear(CX, 14, CZ + 3, CX, 16, CZ + 3)
d.loot(CX - 2, 14, CZ, "home", "east")
d.set(CX + 1, 14, CZ - 1, "red_carpet")
d.set(CX, 14, CZ - 1, "red_carpet")
d.set(CX + 2, 14, CZ, "bookshelf")
d.set(CX + 2, 15, CZ, "candle[candles=1,lit=false]")
# A roofed way from the silo to the barn
d.box(16, 0, 13, 17, 0, 15, "cobbles")

# ---------------------------------------------------------------- the house, x 3-11, z 17-25

HX1, HX2, HZ1, HZ2, F = 3, 11, 17, 25, 5
d.box(HX1, 0, HZ1, HX2, 0, HZ2, "floor")
d.walls(HX1, 1, HZ1, HX2, 9, HZ2, "wall")
d.walls(HX1, 1, HZ1, HX2, 1, HZ2, "foundation")
d.box(HX1 + 1, F, HZ1 + 1, HX2 - 1, F, HZ2 - 1, "floor")
for x in range(HX1, HX2 + 1):                                 # gables north and south
    top = 9 + min(x - HX1 + 1, HX2 + 1 - x)
    for z in (HZ1, HZ2):
        d.box(x, 10, z, x, top - 1, z, "wall")
d.gable_roof(HX1 - 1, HZ1 - 1, HX2 + 1, HZ2 + 1, 9, ridge="z", gable=None)
for x in (HX1, HX2):
    for z in (HZ1, HZ2):
        d.box(x, 1, z, x, 9, z, "wood_beam")
for z in (HZ1, HZ2):
    d.box(HX1 + 1, F, z, HX2 - 1, F, z, log("wood_beam", "x"))
for x in (HX1, HX2):
    d.box(x, F, HZ1 + 1, x, F, HZ2 - 1, log("wood_beam", "z"))
d.box(HX1 + 1, 10, HZ1 + 4, HX2 - 1, 10, HZ1 + 4, log("wood_beam", "x"))

# Kitchen wing behind, one storey
KX1, KX2, KZ1 = 4, 10, 12
d.box(KX1, 0, KZ1, KX2, 0, HZ1, "polished_andesite")
d.box(KX1, 1, KZ1, KX2, 4, KZ1, "wall")
for x in (KX1, KX2):
    d.box(x, 1, KZ1, x, 4, HZ1 - 1, "wall")
    d.box(x, 1, KZ1, x, 4, KZ1, "wood_beam")
for i, z in enumerate(range(11, HZ1)):
    h = 9 + i
    d.box(KX1 - 1, h // 2, z, KX2 + 1, h // 2, z, "roof" if h % 2 else slab("roof"))
    if z >= KZ1:
        for x in (KX1, KX2):
            d.box(x, 4, z, x, h // 2 - 1, z, "wall")
for x in range(KX1 + 1, KX2):
    d.set(x, 4, KZ1, "wood_beam[axis=x]")

# Porch: south and east, on low steps
d.box(2, 0, 26, 13, 0, 28, "wood")
d.box(12, 0, 17, 13, 0, 28, "wood")
d.box(1, 5, 28, 14, 5, 28, slab("roof"))
d.box(1, 5, 27, 14, 5, 27, slab("roof", top=True))
d.box(2, 6, 26, 13, 6, 26, slab("roof"))
d.box(14, 5, 16, 14, 5, 28, slab("roof"))
d.box(13, 5, 16, 13, 5, 27, slab("roof", top=True))
d.box(12, 6, 17, 12, 6, 26, slab("roof"))
for x, z in ((2, 28), (6, 28), (10, 28), (13, 28), (13, 23), (13, 17)):
    d.box(x, 1, z, x, 4, z, "wood_beam")
for x in range(3, 13):
    if x not in (6, 7, 8, 9, 10):
        d.set(x, 1, 28, "wood_fence")
for z in range(18, 28):
    if z not in (20, 21, 22, 23):
        d.set(13, 1, z, "wood_fence")
d.set(4, 1, 26, stairs("wood", "north"))                      # two chairs, one with a cushion
d.set(5, 1, 26, "wood_fence")
d.set(5, 2, 26, "wood_pressure_plate")
d.set(12, 1, 18, "barrel[facing=up]")
d.set(12, 2, 18, "potted_azalea_bush")
d.set(12, 1, 19, "white_wool_slab[type=bottom]")               # packed, and left standing by the door
d.set(12, 1, 24, "barrel[facing=east]")

# Windows with sills and painted shutters
SHUTTER = "warped"
def window(x, y, z, side, wide=1, tall=2):
    along = side in ("north", "south")
    ox, oz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[side]
    for i in range(wide):
        for up in range(tall):
            d.set(x + i * along, y + up, z + i * (not along), "glass_pane")
    for i in (-1, wide):
        for up in range(tall):
            d.set(x + i * along + ox, y + up, z + i * (not along) + oz, trap(SHUTTER, side, open=True))


window(4, 2, HZ2, "south", 2)
window(5, 7, HZ2, "south", 1)
window(9, 7, HZ2, "south", 1)
window(7, 11, HZ2, "south", 1)
window(6, 7, HZ1, "north", 3)
window(9, 2, HZ2, "south", 1)
window(HX2, 7, 19, "east", 2)
window(HX2, 7, 23, "east", 1)
window(HX2, 2, 19, "east", 2)
window(HX1, 7, 23, "west", 1)
window(HX1, 7, 19, "west", 1)
window(HX1, 2, 20, "west", 2)
window(KX1, 2, 14, "west", 1)
window(KX2, 2, 14, "east", 1)
window(6, 2, KZ1, "north", 3, 2)
d.door(7, 1, HZ2, "north", open=False)
d.set(7, 3, HZ2, "glass_pane")
d.door(HX2, 1, 22, "west", hinge="right")
# Chimney on the west side
d.box(2, 1, 21, 2, 14, 22, "trim")
d.box(1, 1, 21, 1, 5, 22, "trim")
d.box(1, 6, 21, 1, 6, 22, stairs("trim", "east"))
d.box(2, 15, 21, 2, 15, 22, "trim_wall")

# ---- Rooms. Living room, with the stairs at the back
d.set(3, 1, 21, "campfire[lit=false,facing=east]")
d.set(3, 1, 22, "campfire[lit=false,facing=east]")
d.box(3, 2, 21, 3, 2, 22, "air")
d.clear(3, 2, 21, 3, 2, 22)
d.box(3, 3, 20, 3, 3, 23, "trim")
d.set(3, 2, 20, "trim")
d.set(3, 2, 23, "trim")
d.flight(9, 1, 18, "west", F, width=1)
for x in range(6, 10):
    d.set(x, F + 1, 19, "wood_fence")
d.box(5, 0, 20, 8, 0, 23, "light_blue_wool")
d.set(6, 1, 23, "blue_wool_stairs[facing=south,half=bottom]")
d.set(5, 1, 23, "blue_wool_stairs[facing=south,half=bottom]")
d.set(9, 1, 24, "bookshelf")
d.set(10, 1, 24, "bookshelf")
d.set(10, 2, 24, "jukebox")
d.set(10, 1, 20, "note_block")                                # the piano
d.set(10, 1, 19, "note_block")
d.set(9, 1, 20, slab("wood"))
d.set(4, 1, 24, "potted_fern")
d.set(7, 4, 21, "redstone_lamp")
# Kitchen: six places laid, one chair pushed back
d.clear(6, 1, HZ1, 7, 3, HZ1)
d.box(6, 4, HZ1, 7, 4, HZ1, "wood_beam[axis=x]")
d.box(5, 1, 13, 5, 1, 16, "white_concrete")
d.set(5, 1, 14, "water_cauldron[level=1]")
d.set(5, 1, 16, "smoker[facing=east,lit=false]")
d.set(5, 2, 13, "decorated_pot[facing=east]")
d.set(5, 3, 13, "wood_shelf[facing=east]")
d.set(5, 3, 15, "wood_shelf[facing=east]")
d.loot(9, 1, 16, "kitchen", "west")
d.set(9, 2, 16, "flower_pot")
d.box(8, 1, 14, 8, 1, 14, "wood_fence")
d.box(7, 1, 14, 7, 1, 14, "wood_fence")
d.box(7, 2, 14, 8, 2, 14, "white_carpet")
d.set(7, 1, 13, stairs("wood", "north"))
d.set(8, 1, 13, stairs("wood", "north"))
d.set(9, 1, 14, stairs("wood", "east"))
d.set(7, 1, 15, stairs("wood", "south"))
# Upstairs: a landing, the parents' room and the child's
d.box(4, F + 1, 21, 10, F + 4, 21, "white_terracotta")
d.box(7, F + 1, 22, 7, F + 4, 24, "white_terracotta")
for x in (5, 9):
    d.clear(x, F + 1, 21, x, F + 2, 21)
d.box(4, F + 1, 21, 4, F + 2, 21, "white_terracotta")
d.bed(5, F + 1, 24, "west", "red")
d.bed(5, F + 1, 23, "west", "red")
d.set(4, F + 1, 22, "wood")
d.set(4, F + 2, 22, "candle[candles=1,lit=false]")
d.loot(6, F + 1, 24, "home", "north")
d.set(6, F + 1, 22, "pink_carpet")
d.set(6, F + 1, 23, "pink_carpet")
d.bed(9, F + 1, 24, "east", "yellow")
d.set(10, F + 1, 22, "bookshelf")
d.set(10, F + 2, 22, "white_wool_slab[type=bottom]")
d.box(9, F + 1, 22, 9, F + 1, 23, "lime_carpet")
d.set(8, F + 1, 24, "note_block")
d.set(10, F + 1, 20, "loom[facing=west]")
d.set(10, F + 1, 19, "bookshelf")
d.box(5, F + 1, 20, 8, F + 1, 20, "red_carpet")
d.set(4, F + 1, 20, "red_carpet")
d.set(7, 10, 20, "wood_beam[axis=x]")
d.set(7, 9, 21, "white_terracotta")

# ---------------------------------------------------------------- the yard: ready to go, pointing at the road

Z = 30
for x, y in ((22, 1), (23, 1), (22, 2), (23, 2), (19, 1)):
    d.set(x, y, Z - 1, "black_concrete")
    d.set(x, y, Z + 1, "black_concrete")
d.box(19, 1, Z, 22, 1, Z, "gray_concrete")
d.box(18, 2, Z, 21, 2, Z, "red_concrete")
d.set(18, 1, Z, "iron_bars")
d.set(22, 2, Z, "red_concrete")
d.set(23, 2, Z, "black_wool_stairs[facing=east,half=bottom]")
d.set(23, 1, Z, "gray_concrete")
d.set(22, 3, Z, "lever[face=floor,facing=west]")
for x in (22, 23):
    for z in (Z - 1, Z + 1):
        d.set(x, 3, z, "red_concrete_slab[type=bottom]")
d.set(19, 3, Z, "polished_blackstone_wall")
d.set(24, 1, Z, "iron_chain[axis=x]")
for x in (26, 30):
    for z in (Z - 1, Z + 1):
        d.set(x, 1, z, "black_concrete")
d.box(25, 1, Z, 30, 1, Z, "gray_concrete")
d.box(25, 2, Z - 1, 31, 2, Z + 1, slab("wood"))
for x in range(25, 32):
    for z in (Z - 1, Z + 1):
        d.set(x, 2, z, "wood")
d.set(31, 2, Z, "wood")
d.set(25, 2, Z, "wood")
d.box(26, 2, Z, 30, 2, Z, "wood")
d.box(26, 3, Z, 27, 3, Z + 1, "white_wool")                   # a mattress, a chest, a wardrobe on its back
d.box(26, 4, Z, 27, 4, Z + 1, "red_wool_slab[type=bottom]")
d.loot(29, 3, Z, "home", "south")
d.box(30, 3, Z - 1, 31, 3, Z - 1, "wood_beam[axis=x]")
d.set(31, 3, Z, "bookshelf")
d.set(31, 3, Z + 1, stairs("wood", "west"))
d.set(30, 4, Z - 1, "potted_poppy")
d.set(28, 3, Z - 1, "barrel[facing=up]")
d.set(29, 3, Z + 1, "jukebox")
d.box(30, 3, Z, 30, 3, Z, "brown_wool_stairs[facing=east,half=bottom]")

# The old tree in front of the house, a tyre on a chain, and the grave of a good dog
d.tree(5, 1, 32, height=6, radius=2.4)
d.box(6, 6, 32, 7, 6, 32, log("wood_log", "x"))
d.set(7, 5, 32, "iron_chain[axis=y]")
d.set(7, 4, 32, "iron_chain[axis=y]")
d.set(7, 3, 32, "iron_chain[axis=y]")
d.set(7, 2, 32, "black_wool_slab[type=bottom]")
d.set(2, 1, 32, "cobbles_slab[type=bottom]")
d.set(2, 1, 31, "trim_wall")
d.set(3, 1, 32, "poppy")
d.set(2, 1, 33, "light_weighted_pressure_plate")

# Vegetables behind the kitchen, washing, and the pump
for x in range(1, 9):
    for z in (7, 8, 9, 10):
        if x in (3, 6):
            d.set(x, 0, z, "dirt_path")
            continue
        d.set(x, 0, z, "farmland[moisture=0]")
        if rnd.random() < 0.85:
            d.set(x, 1, z, {1: "carrots[age=7]", 2: "carrots[age=5]", 4: "potatoes[age=7]", 5: "beetroots[age=3]", 7: "potatoes[age=4]", 8: "beetroots[age=2]"}[x])
d.set(4, 1, 8, "pumpkin")
d.set(5, 1, 10, "pumpkin")
for z in (12, 16):
    d.box(1, 1, z, 1, 3, z, "wood_fence")
d.box(1, 3, 13, 1, 3, 15, "iron_chain[axis=z]")
d.set(1, 2, 13, "white_wool_slab[type=top]")
d.set(1, 2, 14, "light_blue_wool_slab[type=top]")
d.set(1, 2, 15, "white_wool_slab[type=top]")
d.set(16, 1, 18, "trim_wall")
d.set(16, 2, 18, "lever[face=floor,facing=north]")
d.set(16, 1, 19, "water_cauldron[level=3]")
# Behind the barn and along its far side
d.box(34, 1, 10, 34, 1, 12, "hay_block[axis=z]")
d.box(34, 2, 10, 34, 2, 11, "hay_block[axis=z]")
d.box(34, 1, 15, 35, 1, 15, "wood_beam[axis=x]")
d.set(34, 1, 18, "grindstone[face=floor,facing=east]")
for z in range(20, 24):
    d.set(34, 1, z, "iron_bars" if z % 2 else "gray_concrete")
for x in (17, 18, 19, 20):                                    # and a rail fence towards the road
    d.set(x, 1, 34, "wood_fence")
for x in range(21, 35):
    if x % 5 != 3:
        d.set(x, 1, 34, "wood_fence")
for x in range(8, 13):
    d.set(x, 1, 34, "wood_fence")
d.box(13, 1, 34, 13, 2, 34, "wood_beam")
d.box(17, 1, 34, 17, 2, 34, "wood_beam")
d.set(12, 1, 33, "barrel[facing=south]")                      # letter box
for x in range(S):
    for z in range(5, S):
        if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass" and rnd.random() < 0.3:
            d.set(x, 1, z, rnd.choice(["short_grass", "short_grass", "short_grass", "fern", "oxeye_daisy", "bush"]))
d.save()
