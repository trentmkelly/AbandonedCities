"""The poor farm: a shack on stilts, a long hen house, a plastic tunnel and a wind pump that turns over all of it.

Everything is low and patched except the pump, whose platform has a chair and a view. The mound in the middle is the root
cellar. Somebody wintered there, and whoever looks behind the last shelf finds out what really paid the bills.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("farmstead_2", "Farm", type="farmstead", world="town", entrance=21)
S = d.size
rnd = d.random
TIN, RUST = "light_gray_concrete", "waxed_exposed_cut_copper"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def tin(x, z, halves):
    """A sheet of the roof, whose top lies this many halves above layer 0. Many are not the first ones."""
    patch = rnd.random()
    kind = "roof" if patch < 0.8 else RUST if patch < 0.93 else TIN
    d.set(x, (halves - 1) // 2, z, kind if halves % 2 == 0 else f"{kind}_slab[type=bottom]")


# ---------------------------------------------------------------- the ground

def track(z):
    """Middle of the drive: from the road to the wind pump, with a bend."""
    return 21 + (1 if z < 26 else 0) + (1 if z < 18 else 0) + (1 if z < 13 else 0)


def ground(x, y, z):
    off = x - track(z)
    if z >= 6 and abs(off) == 1:
        return "dirt_path" if rnd.random() < 0.85 else "coarse_dirt"
    if z >= 6 and off == 0:
        return rnd.choice(["grass", "grass", "coarse_dirt"])
    if 12 <= x <= 20 and 21 <= z <= 30:
        return rnd.choice(["coarse_dirt", "grass", "dirt_path"])
    if 2 <= x <= 12 and 7 <= z <= 11:
        return rnd.choice(["coarse_dirt", "coarse_dirt", "dirt_path", "gravel"])
    return "coarse_dirt" if rnd.random() < 0.07 else "grass"


d.box(0, 0, 0, S - 1, 0, S - 1, ground)

# ---------------------------------------------------------------- the wind pump

PX, PZ, TOP, HUB = 29, 8, 17, 22
for y in range(1, TOP + 1):                                    # heavy feet, then thin legs that lean in
    half = 3 if y <= 5 else 2 if y <= 14 else 1
    for x in (PX - half, PX + half):
        for z in (PZ - half, PZ + half):
            d.set(x, y, z, "wood_beam" if y <= 5 else "wood_fence")
    if y in (3, 5, 8, 11, 14):
        for a in range(-half + 1, half):
            for x, z, axis in ((PX + a, PZ - half, "x"), (PX + a, PZ + half, "x"), (PX - half, PZ + a, "z"), (PX + half, PZ + a, "z")):
                d.set(x, y, z, log("wood_beam", axis) if y == 5 else "wood_fence")
d.clear(PX, 3, PZ + 3, PX, 3, PZ + 3)
for y in (1, 2):
    d.clear(PX, y, PZ + 3, PX, y, PZ + 3)
d.box(PX - 1, 0, PZ - 1, PX + 1, 0, PZ + 1, "cobbles")
d.box(PX, 1, PZ, PX, HUB, PZ, "wood_log")
d.box(PX - 2, TOP, PZ - 2, PX + 2, TOP, PZ + 2, "wood")
for a in range(-2, 3):
    for x, z in ((PX + a, PZ - 2), (PX - 2, PZ + a), (PX + 2, PZ + a), (PX + a, PZ + 2)):
        d.set(x, TOP + 1, z, "wood_fence")
for y in range(1, TOP + 1):
    d.set(PX, y, PZ + 1, "ladder[facing=south]")
d.set(PX - 1, TOP + 1, PZ - 1, stairs("wood", "west"))         # the chair with the view
d.loot(PX + 1, TOP + 1, PZ - 1, "treasure", "south")
d.set(PX + 1, TOP + 1, PZ, "barrel[facing=up]")
d.set(PX + 1, TOP + 2, PZ, "candle[candles=2,lit=false]")
# The wheel looks south, the tail points north
FACE = PZ + 4
d.box(PX, HUB, PZ + 1, PX, HUB, FACE, log("wood_beam", "z"))
d.set(PX, HUB, FACE, "gray_concrete")
for dx in range(-4, 5):
    for dy in range(-4, 5):
        far = math.hypot(dx, dy)
        if 0 < far <= 4.3:
            if dx == 0 or dy == 0:
                block = "wood" if far < 3 else trap("iron", "south", open=True)
            elif abs(dx) == abs(dy) and far < 2:
                block = "wood"
            elif far < 1.9 or (dx, dy) in ((3, -2), (2, -3)):   # two blades have gone
                continue
            else:
                block = trap("iron", "south", open=True)
            d.set(PX + dx, HUB + dy, FACE, block)
d.box(PX, HUB, PZ - 1, PX, HUB, PZ - 6, log("wood_beam", "z"))
for z, tall in ((PZ - 4, 1), (PZ - 5, 1), (PZ - 6, 2), (PZ - 7, 2)):
    d.box(PX, HUB - tall + (tall == 1), z, PX, HUB + tall - (tall == 1), z, "red_terracotta" if z % 2 else "white_terracotta")
    d.box(PX, HUB - 1, z, PX, HUB + 1, z, "red_terracotta" if z % 2 else "white_terracotta")
# Its tank on legs, and the troughs
d.box(24, 1, 4, 24, 3, 4, "wood_beam")
for x in (22, 25):
    for z in (3, 6):
        d.box(x, 1, z, x, 3, z, "wood_beam")
d.clear(24, 1, 4, 24, 3, 4)
d.cylinder(23.5, 4, 4.5, 2.2, 7, lambda x, y, z: "wood" if y != 6 else "accent")
d.cylinder(23.5, 8, 4.5, 2.2, 8, slab("roof"))
d.box(26, 4, 5, 28, 4, 5, "lightning_rod[facing=east]")
d.box(27, 1, 14, 29, 1, 14, "water_cauldron[level=2]")
d.set(30, 1, 14, "cauldron")
d.set(28, 1, 12, "iron_bars")

# ---------------------------------------------------------------- the hen house, x 1-20, z 1-6

HX1, HX2, HZ1, HZ2 = 1, 20, 2, 6
d.box(HX1, 0, HZ1, HX2, 0, HZ2, "cobbles")
d.box(HX1 + 1, 0, HZ1 + 1, HX2 - 1, 0, HZ2 - 1, "coarse_dirt")
d.walls(HX1, 1, HZ1, HX2, 3, HZ2, "wood")
d.box(HX1, 4, HZ2, HX2, 4, HZ2, log("wood_beam", "x"))
for x in (HX1, HX2):
    d.box(x, 4, HZ1 + 2, x, 4, HZ2, "wood")
for x in range(HX1, HX2 + 1, 1):
    if (x - HX1) % 4 == 0 or x == HX2:
        for z in (HZ1, HZ2):
            d.box(x, 1, z, x, 3, z, "wood_beam")
for x in range(HX1 - 1, HX2 + 2):
    for z in range(HZ1 - 1, HZ2 + 2):
        tin(x, z, 8 + (z - HZ1 + 1) // 2)                      # low at the back, high towards the sun
d.box(HX1 + 1, 0, HZ1 + 1, 5, 0, HZ2 - 1, "floor")
d.box(18, 0, HZ1 + 1, HX2 - 1, 0, HZ2 - 1, "floor")
for x in (6, 17):
    d.box(x, 1, HZ1 + 1, x, 3, HZ2 - 1, "wood")
    d.clear(x, 1, 4, x, 2, 4)
for x in range(HX1 + 1, HX2):                                  # the long strip of netting and glass
    if (x - HX1) % 4 and x not in (3, 19):
        d.set(x, 2, HZ2, "iron_bars" if 6 < x < 17 else "glass_pane")
        d.set(x, 3, HZ2, "glass_pane" if x % 4 != 3 else trap("wood", "south", half="top"))
for x in (4, 8, 12, 16):
    d.set(x, 2, HZ1, "glass_pane")
d.door(3, 1, HZ2, "north")
d.set(3, 3, HZ2, "wood")
d.set(19, 3, HZ2, "wood")
d.door(19, 1, HZ2, "north", open=True)
d.set(10, 1, HZ2, trap("wood", "south", open=True))            # pop holes, with their little ramps
d.set(14, 1, HZ2, trap("wood", "south", open=True))
d.set(10, 1, HZ2 + 1, slab("wood"))
# Feed room
d.box(2, 1, 3, 2, 1, 4, "white_wool")
d.set(2, 2, 3, "white_wool_slab[type=bottom]")
d.set(4, 1, 3, "composter[level=6]")
d.set(5, 1, 3, "barrel[facing=up]")
d.loot(2, 1, 5, "tools", "east")
# Hens: nests at the back in two rows, perches at the front
for x in range(7, 17):
    d.set(x, 1, 3, "hay_block[axis=x]")
    if x not in (11,):
        d.set(x, 2, 3, "wood_shelf[facing=south]")
    if x not in (10, 14):
        d.set(x, 1, 5, "wood_fence")
    if x % 3 == 1:
        d.set(x, 1, 4, "yellow_carpet")
for x in (8, 13):
    d.set(x, 2, 3, trap("wood", "north"))
d.set(11, 2, 3, "white_candle[candles=4,lit=false]")           # a clutch nobody collected
d.set(12, 3, 5, "redstone_lamp")
# Egg room: a sorting table and boxes for the market
d.box(18, 1, 3, 19, 1, 3, "wood")
d.set(18, 2, 3, "white_candle[candles=3,lit=false]")
d.set(19, 2, 3, "white_candle[candles=2,lit=false]")
d.loot(18, 1, 5, "warehouse", "north")
# The run
for x in range(1, 13):
    d.set(x, 1, 12, "wood_beam" if x % 4 == 1 else "iron_bars")
    d.set(x, 2, 12, "wood_beam" if x % 4 == 1 else "iron_bars")
for z in range(7, 12):
    for x in (1, 13):
        if (x, z) != (13, 9):
            d.set(x, 1, z, "iron_bars")
            d.set(x, 2, z, "iron_bars")
d.box(13, 1, 12, 13, 2, 12, "wood_beam")
d.set(13, 1, 9, "wood_fence_gate[facing=east,open=true]")
d.set(5, 1, 10, "cauldron")
d.set(8, 1, 9, "hay_block")
d.set(7, 1, 9, "yellow_carpet")
d.set(3, 1, 8, "wood_log[axis=z]")
d.set(3, 1, 9, "wood_log[axis=z]")

# ---------------------------------------------------------------- the root cellar

CX = 17
for x in range(11, 24):
    for z in range(7, 22):
        up = 1 - ((x - CX) / 5.3) ** 2 - ((z - 14.2) / 7.6) ** 2
        if up > 0:
            h = round(5.2 * math.sqrt(up))
            if z >= 20 and 15 <= x <= 19:
                h = 0
            if h > 0 and not (x >= 22 and z > 16):
                d.box(x, 0, z, x, h, z, "dirt")
                d.set(x, h, z, "grass")
d.box(14, 0, 8, 20, 3, 19, "foundation")
for x in range(14, 21):
    for z in range(8, 20):
        d.set(x, 4, z, d.get(x, 4, z) or ("grass" if z < 19 else None))
d.box(15, -1, 9, 19, -1, 18, "cobbles")
d.box(15, 0, 9, 19, 2, 18, "air")
d.box(15, 3, 9, 19, 3, 18, lambda x, y, z: "wood_beam[axis=x]" if z % 3 == 0 else "wood")
# The front: a stone face with wing walls, and one step down
d.box(13, 1, 19, 21, 3, 19, "foundation")
d.box(14, 4, 19, 20, 4, 19, "foundation")
d.box(15, 5, 19, 19, 5, 19, "cobbles_slab[type=bottom]")
for x in (14, 20):
    d.box(x, 1, 20, x, 2, 20, "foundation")
    d.set(x, 1, 21, "foundation")
    d.set(x, 3, 20, "cobbles_slab[type=bottom]")
    d.set(x, 2, 21, "cobbles_slab[type=bottom]")
d.box(15, 0, 19, 19, 0, 20, "cobbles")
d.box(16, 0, 19, 18, 2, 20, "air")
d.box(16, -1, 19, 18, -1, 20, "cobbles")
d.box(16, 0, 21, 18, 0, 21, stairs("trim", "south"))
d.box(16, 0, 19, 18, 2, 19, "wood_beam")
d.box(17, 0, 19, 17, 1, 19, "air")
d.door(17, 0, 19, "north", open=True)
d.box(16, 3, 20, 18, 3, 20, slab("roof"))
d.box(17, 5, 15, 17, 7, 15, "trim_wall")                       # an air pipe through the turf
d.set(17, 4, 15, "trim")
# Inside: preserves, potatoes, and somebody's winter
d.box(15, 0, 11, 19, 2, 11, "wood")
for z in (12, 13, 16, 17):
    d.set(19, 0, z, "barrel[facing=west]")
    d.set(19, 1, z, "wood_shelf[facing=west]")
    d.set(19, 2, z, "wood_shelf[facing=west]")
d.set(19, 0, 14, "decorated_pot[facing=west]")
d.set(19, 0, 15, "decorated_pot[facing=west]")
d.loot(19, 0, 18, "kitchen", "west")
d.bed(15, 0, 14, "north", "straw")
d.set(15, 0, 12, "bookshelf")
d.set(15, 1, 12, "candle[candles=3,lit=false]")
d.set(15, 0, 16, "smooth_stone")
d.set(15, 1, 16, "campfire[lit=false]")
d.set(15, 0, 17, "wood")
d.set(15, 0, 18, "wood")
d.set(16, 0, 14, "brown_carpet")
d.set(16, 0, 15, "brown_carpet")
for x, y in ((16, 1), (17, 1), (18, 1), (16, 2), (17, 2), (18, 2)):
    d.set(x, y, 12, "wood_shelf[facing=south]")
d.box(16, 0, 12, 17, 0, 12, "composter[level=5]")
# The last shelf hides a door; behind it, the still
d.clear(18, 0, 11, 18, 2, 12)
d.box(18, 0, 11, 18, 1, 11, "air")
d.box(18, 0, 12, 18, 0, 12, "air")
d.set(18, 2, 11, "wood")
d.door(18, 0, 11, "north")
d.set(18, 2, 12, "wood_shelf[facing=south]")
d.box(15, 0, 9, 15, 0, 9, "waxed_cut_copper")
d.set(15, 1, 9, "waxed_cut_copper")
d.set(15, 2, 9, "waxed_lightning_rod[facing=up]")
d.set(16, 2, 9, "waxed_copper_chain[axis=x]")
d.set(17, 2, 9, "waxed_copper_chain[axis=x]")
d.set(17, 1, 9, "waxed_copper_chain[axis=y]")
d.set(17, 0, 9, "water_cauldron[level=3]")
d.set(16, 0, 9, "brewing_stand")
d.set(15, 0, 10, "furnace[facing=east,lit=false]")
d.set(19, 0, 9, "barrel[facing=up]")
d.set(19, 1, 9, "barrel[facing=up]")
d.loot(19, 0, 10, "treasure", "west")

# ---------------------------------------------------------------- the shack on its stones, x 5-11, z 17-26, floor on 1

X1, X2, Z1, Z2 = 5, 11, 17, 26
d.box(X1, 1, Z1, X2, 1, Z2 + 2, "wood")
d.box(X1 + 1, 1, Z1 + 1, X2 - 1, 1, Z2 - 1, "floor")
for x in (X1, 8, X2):
    for z in (Z1, 21, Z2, Z2 + 2):
        d.set(x, 1, z, "floor" if (x, z) == (8, 21) else "foundation")
d.walls(X1, 2, Z1, X2, 5, Z2, "wood")
for x in (X1, X2):
    for z in (Z1, Z2):
        d.box(x, 2, z, x, 5, z, "wood_beam")
for x in range(X1 - 1, X2 + 2):
    for z in range(Z1 - 1, Z2 + 4):
        h = 11 + min(x - X1 + 1, X2 + 1 - x)
        tin(x, z, h)
for z in (Z1, Z2):
    for x in range(X1 + 1, X2):
        for y in (5, 6):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "wood")
for x in range(X1 + 1, X2):                                    # open to the rafters
    d.clear(x, 5, Z1 + 1, x, 5, Z2 - 1) if d.get(x, 5, Z1 + 1) == "wood" else None
for x in (X1, X2):
    d.box(x, 2, Z2 + 2, x, 4, Z2 + 2, "wood_beam")
d.box(X1 + 1, 5, Z2 + 2, X2 - 1, 5, Z2 + 2, log("wood_beam", "x"))
d.box(7, 6, Z2 + 2, 9, 6, Z2 + 2, lambda x, y, z: d.get(x, y, z) or "wood")
for x in (6, 10):
    d.set(x, 2, Z2 + 2, "wood_fence")
d.set(8, 1, Z2 + 3, stairs("wood", "north"))
d.set(7, 1, Z2 + 3, stairs("wood", "north"))
d.set(9, 1, Z2 + 3, stairs("wood", "north"))
d.door(8, 2, Z2, "north")
d.set(8, 4, Z2, "wood")
d.set(6, 3, Z2, "glass_pane")
d.set(10, 3, Z2, "glass_pane")
d.set(10, 2, Z2 + 1, stairs("wood", "east"))                   # rocking chair, radio on a crate
d.set(6, 2, Z2 + 1, "barrel[facing=up]")
d.set(6, 3, Z2 + 1, "note_block")
for z in (19, 23, 24):
    d.set(X2, 3, z, "glass_pane")
for z in (18, 20, 22, 25):
    d.box(X2 + 1, 3, z, X2 + 1, 3, z, trap("wood", "east", open=True))
d.set(X1, 3, 25, "glass_pane")
d.box(7, 3, Z1, 9, 3, Z1, "glass_pane")
d.box(6, 2, Z1, 6, 4, Z1, "accent")                            # boards from another house
d.box(X2, 2, 21, X2, 4, 21, "accent")
# Stovepipe
d.set(6, 2, 24, "smoker[facing=east,lit=false]")
d.box(6, 3, 24, 6, 8, 24, "polished_blackstone_wall")
# Living end
d.box(8, 1, 23, 9, 1, 24, "red_wool")
d.set(10, 2, 22, "wood_fence")
d.set(10, 3, 22, "wood_pressure_plate")
d.set(10, 2, 23, stairs("wood", "south"))
d.set(10, 2, 25, "bookshelf")
d.set(6, 2, 25, "barrel[facing=east]")
d.loot(6, 2, 22, "home", "east")
# Three to a room behind the partition, which wears the last of the wallpaper
d.box(X1 + 1, 2, 21, X2 - 1, 4, 21, "light_blue_terracotta")
for x in range(X1 + 1, X2):
    if d.get(x, 5, 21) is None:
        d.set(x, 5, 21, "light_blue_terracotta")
d.clear(8, 2, 21, 8, 3, 21)
d.bed(9, 2, 18, "east", "straw")
d.bed(9, 2, 20, "east", "green")
d.bed(7, 2, 18, "west", "straw")
d.set(10, 2, 19, "wood")
d.set(10, 3, 19, "potted_cornflower")
d.set(8, 2, 19, "orange_carpet")
d.set(7, 2, 19, "orange_carpet")
d.loot(6, 2, 19, "home", "east")
# The wash house leans against it, one step down
d.box(1, 0, 18, 4, 0, 23, "cobbles")
d.box(1, 1, 18, 1, 3, 23, "wood")
d.box(2, 1, 18, 4, 4, 18, "wood")
d.box(2, 1, 23, 4, 4, 23, "wood")
for x in range(0, 4):
    for z in range(17, 25):
        tin(x, z, 8 + x)
for z in (18, 23):
    d.box(1, 1, z, 1, 3, z, "wood_beam")
d.clear(X1, 2, 20, X1, 3, 20)
d.set(X1, 1, 20, stairs("wood", "east"))
d.set(X1, 2, 21, "wood")
d.set(1, 2, 20, "glass_pane")
d.set(1, 2, 21, "glass_pane")
d.door(3, 1, 23, "north")
d.set(2, 1, 19, "water_cauldron[level=2]")
d.set(2, 1, 20, "white_concrete")
d.set(2, 1, 22, "white_concrete_stairs[facing=west,half=bottom]")
d.set(4, 1, 22, "barrel[facing=up]")
d.set(3, 1, 21, "light_blue_carpet")
# Rain butt and firewood
d.set(12, 1, 27, "barrel[facing=up]")
for z in range(18, 21):
    d.set(12, 1, z, "wood_log[axis=x]")
d.set(12, 2, 18, "wood_log[axis=x]")
d.set(12, 2, 19, "wood_log[axis=x]")

# ---------------------------------------------------------------- the tunnel, x 25-33, z 17-28

GX, G1, G2 = 29, 17, 28
HOOP = {0: (5, 5), 1: (5, 5), 2: (4, 5), 3: (3, 4), 4: (1, 3)}
for z in range(G1, G2 + 1):
    rib = (z - G1) % 3 == 0 or z == G2
    for x in range(GX - 4, GX + 5):
        low, high = HOOP[abs(x - GX)]
        if abs(x - GX) == 2:
            high = 4
        if abs(x - GX) == 3:
            high = 3
        if abs(x - GX) == 4:
            high = 2
        for y in range(low, high + 1):
            d.set(x, y, z, "wood" if rib else "white_stained_glass" if rnd.random() < 0.93 else None)
        if rib and abs(x - GX) == 2:
            d.set(x, 5, z, slab("wood"))
        if rib and abs(x - GX) == 3:
            d.set(x, 4, z, slab("wood"))
        if rib and abs(x - GX) == 4:
            d.set(x, 3, z, slab("wood"))
        if z in (G1, G2):                                       # the ends
            for y in range(1, low):
                d.set(x, y, z, "white_stained_glass_pane" if y > 1 else "wood")
    d.set(GX - 4, 1, z, "wood")
    d.set(GX + 4, 1, z, "wood")
for z in (G1, G2):
    d.box(GX - 1, 1, z, GX - 1, 4, z, "wood_beam")
    d.box(GX + 1, 1, z, GX + 1, 4, z, "wood_beam")
    d.clear(GX, 1, z, GX, 2, z)
    d.set(GX, 3, z, "wood")
d.box(GX, 0, G1, GX, 0, G2, "dirt_path")
for z in range(G1 + 1, G2):
    for x in (GX - 3, GX - 2, GX + 2, GX + 3):
        d.set(x, 0, z, "farmland[moisture=0]")
    for x in (GX - 1, GX + 1):
        d.set(x, 0, z, "gravel")
    west, east = ("tomato", "beans") if z < 23 else ("melon", "wild")
    for x in (GX - 3, GX - 2):                                  # still alive in here, and no longer in rows
        if west == "tomato":
            d.set(x, 1, z, "sweet_berry_bush[age=3]" if rnd.random() < 0.8 else "bush")
        else:
            d.set(x, 1, z, rnd.choice(["melon", "melon_stem[age=5]", "melon_stem[age=7]", "pumpkin"]))
    for x in (GX + 2, GX + 3):
        if east == "beans":
            d.set(x, 1, z, "wood_fence" if z % 2 else "potatoes[age=7]")
            if z % 2:
                d.set(x, 2, z, "wood_leaves[persistent=true]" if rnd.random() < 0.7 else "wood_fence")
        else:
            d.set(x, 1, z, rnd.choice(["carrots[age=7]", "beetroots[age=3]", "beetroots[age=3]", "potatoes[age=7]"]))
d.set(GX + 1, 1, G2 - 1, "composter[level=7]")
d.set(GX - 1, 1, G1 + 1, "water_cauldron[level=1]")
d.set(GX, 5, 23, "wood")
d.set(GX, 4, 23, "iron_chain[axis=y]")

# ---------------------------------------------------------------- outside: rows, scarecrow, truck, orchard, privy

for x in range(1, 15):
    for z in (30, 31, 32, 33, 34):
        if z == 32:
            d.set(x, 0, z, "dirt_path" if x % 4 else "coarse_dirt")
            continue
        d.set(x, 0, z, "farmland[moisture=0]")
        if rnd.random() < 0.85:
            d.set(x, 1, z, {30: "beetroots[age=3]", 31: "carrots[age=7]", 33: "potatoes[age=7]", 34: "wheat[age=7]"}[z])
for x in (3, 7, 11, 13):
    d.set(x, 1, 33, rnd.choice(["pumpkin", "melon"]))
d.box(9, 1, 32, 9, 2, 32, "wood_fence")                        # the scarecrow wears his good coat
d.set(9, 3, 32, "red_wool")
d.set(8, 3, 32, "wood_fence")
d.set(10, 3, 32, "wood_fence")
d.set(9, 4, 32, "carved_pumpkin[facing=south]")
d.set(9, 5, 32, "brown_wool_slab[type=bottom]")

# A pickup without wheels. The hens had moved in.
for x in (14, 16):
    for z in (24, 28):
        d.set(x, 1, z, "cobbles")
d.box(15, 1, 24, 15, 1, 28, "gray_concrete")
d.box(14, 2, 23, 16, 2, 25, "orange_terracotta")
d.box(14, 2, 26, 16, 2, 26, "orange_terracotta")
d.box(14, 3, 25, 14, 3, 26, "gray_stained_glass_pane")
d.box(16, 3, 25, 16, 3, 26, "gray_stained_glass_pane")
d.set(15, 3, 25, "gray_stained_glass_pane")
d.set(15, 3, 26, "hay_block")
d.box(14, 4, 25, 16, 4, 26, "orange_terracotta")
d.box(14, 2, 27, 16, 2, 29, "orange_terracotta")
d.box(14, 3, 27, 14, 3, 29, trap("iron", "west", open=True))
d.box(16, 3, 27, 16, 3, 29, trap("iron", "east", open=True))
d.set(15, 3, 28, "hay_block[axis=x]")
d.set(15, 3, 29, "white_candle[candles=3,lit=false]")
d.set(15, 3, 27, "yellow_carpet")
d.set(13, 1, 26, "black_wool_slab[type=bottom]")
d.set(13, 1, 25, "black_wool_slab[type=bottom]")

for x, z, h in ((26, 32, 3), (32, 32, 4), (33, 3, 4), (4, 15, 3)):
    d.tree(x, 1, z, height=h, radius=1.7)
for x, z in ((29, 31), (29, 33)):                               # hives between the apple trees
    d.set(x, 1, z, "wood")
    d.set(x, 2, z, "beehive[facing=south,honey_level=0]")
    d.set(x, 3, z, slab("roof"))
d.loot(34, 1, 30, "home", "west")
d.set(34, 1, 31, "barrel[facing=up]")

# Privy behind the shack, door ajar
d.box(8, 0, 13, 10, 0, 15, "wood")
d.walls(8, 1, 13, 10, 3, 15, "wood")
d.clear(9, 1, 15, 9, 2, 15)
d.door(9, 1, 15, "north", open=True)
d.set(9, 1, 13, "wood")
for x in range(7, 12):
    for z in range(12, 17):
        if 8 <= x <= 10 and 13 <= z <= 15:
            tin(x, z, 9 if z == 13 else 10 if z == 14 else 11)

# Washing between the shack and the cellar, a fence towards the road with gaps
for x in list(range(0, 18, 1)) + list(range(25, S)):
    if x % 6 in (0, 1, 2, 3) or rnd.random() < 0.3:
        d.set(x, 1, 35, "wood_fence")
d.box(18, 1, 35, 18, 2, 35, "wood_beam")
d.box(24, 1, 35, 24, 2, 35, "wood_beam")
d.set(24, 3, 35, "barrel[facing=south]")
for x in range(S):
    for z in range(S):
        if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass" and rnd.random() < 0.38:
            d.set(x, 1, z, rnd.choice(["short_grass", "short_grass", "short_dry_grass", "fern", "bush", "dandelion"]))
        elif 11 <= x <= 23 and 7 <= z <= 21:
            for y in range(5, 0, -1):
                if d.get(x, y, z) == "grass" and d.get(x, y + 1, z) is None and rnd.random() < 0.3:
                    d.set(x, y + 1, z, rnd.choice(["short_grass", "fern", "poppy", "short_grass"]))
d.save()
