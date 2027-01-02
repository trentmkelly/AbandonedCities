"""The ice rink. Boards, benches, a band pavilion over the ice, a wall of skates with one pair missing, lamps on strings, and in the ice the track
of the last dance: round and round in loops, each smaller than the one before, until it ends in the middle."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *

d = plot("ice_rink", "Ice rink", size=41)
CX, CZ, A, B, ROUND = 20, 20, 14, 9, 7                             # Middle of the ice, half its length and width, its corners


def inside(x, z, grow=0):
    dx, dz = max(0, abs(x - CX) - (A - ROUND)), max(0, abs(z - CZ) - (B - ROUND))
    return math.hypot(dx, dz) <= ROUND + grow + 0.3


# ---------------------------------------------------------------- Ice, boards, a walk of planks all round
for x in range(41):
    for z in range(41):
        if inside(x, z):
            d.set(x, -1, z, "packed_ice")
            d.set(x, 0, z, "packed_ice")
        elif inside(x, z, 1):
            d.set(x, 0, z, "foundation")
            d.set(x, 1, z, CREAM)
            d.set(x, 2, z, slab("mangrove"))
        elif inside(x, z, 3.2):
            d.set(x, 0, z, "spruce_planks")
for x in range(CX - 1, CX + 2):                                    # The way on
    for z in range(CZ + B, CZ + B + 3):
        if d.get(x, 1, z):
            d.clear(x, 1, z, x, 2, z)
            d.set(x, 0, z, "red_concrete")
for x in (CX - 2, CX + 2):
    z = CZ + B + 1
    d.box(x, 1, z, x, 2, z, RED)
    d.set(x, 3, z, LAMP)
# Snow that the skates threw up, in the corners
for x in range(41):
    for z in range(41):
        if inside(x, z) and not inside(x, z, -1.2) and (x * 7 + z * 11) % 9 < 2 and abs(x - CX) > 3:
            d.set(x, 0, z, "snow_block")
        elif inside(x, z) and math.sin(x * 0.5 + z * 0.35) + math.sin(z * 0.6 - x * 0.2) > 1.1:
            d.set(x, 0, z, "blue_ice")                             # Where the water froze last
# The last dance, a white line: in from the gate, round and round, and it ends in the middle
for i in range(0, 4001):
    t = i / 4000
    turn = math.pi / 2 - t * 2 * math.pi * 2.5
    left = 1 - t
    x, z = CX + 12.4 * left * math.cos(turn), CZ + 7.6 * left * math.sin(turn)
    d.set(round(x), 0, round(z), "snow_block")
for z in range(CZ + 8, CZ + B + 1):
    d.set(CX, 0, z, "snow_block")
d.set(CX, 0, CZ, "blue_ice")

# ---------------------------------------------------------------- Strings of lamps across the ice, from eight masts
POSTS = [5, 13, 27, 35]
for x in POSTS:
    north = next(z for z in range(0, 20) if inside(x, z + 1, 1))
    south = 40 - north
    for z in (north, south):
        d.box(x, 0, z, x, 9, z, "wood_log[axis=y]")
        d.set(x, 1, z, "trim")
        d.set(x, 10, z, slab("wood"))
    for z in range(north + 1, south):
        u = (z - north) / (south - north)
        y = round(9 - 2.4 * 4 * u * (1 - u))
        d.set(x, y, z, "iron_chain[axis=z]")
        if (z - CZ) % 4 == 0:
            d.set(x, y, z, LAMP)
for z in (CZ - 4, CZ + 4):                                         # And two along it
    for x in range(POSTS[0] + 1, POSTS[-1]):
        near = min(abs(x - p) for p in POSTS)
        if near:
            y = 7 if near < 3 else 6
            d.set(x, y, z, LAMP if (x - CX) % 4 == 0 and near > 2 else "iron_chain[axis=x]")

# ---------------------------------------------------------------- The pavilion of the band, its floor above the boards
PX, PZ, PR = 20, 5, 4.6
for x in range(PX - 5, PX + 6):
    for z in range(0, 11):
        r = math.hypot(x - PX, z - PZ)
        if r <= PR + 0.2:
            d.set(x, 0, z, "foundation")
            d.set(x, 1, z, "trim")
            d.set(x, 2, z, "spruce_planks")
            if r > PR - 0.75:
                d.set(x, 1, z, "foundation")
                d.set(x, 2, z, "trim")
                d.set(x, 3, z, "wood_fence")
for sx, sz in ((-4, -2), (-4, 2), (4, -2), (4, 2), (-2, -4), (2, -4), (-2, 4), (2, 4)):
    d.box(PX + sx, 3, PZ + sz, PX + sx, 7, PZ + sz, log())
    d.set(PX + sx, 3, PZ + sz, RED)
for i, r in enumerate((5.3, 4.3, 3.3, 2.3, 1.3)):                  # A roof like a bell
    y = 8 + (0, 0, 1, 2, 3)[i]
    for x in range(PX - 6, PX + 7):
        for z in range(-1, 12):
            q = math.hypot(x - PX, z - PZ)
            if q <= r + 0.2 and q > r - 1.3 and z >= 0:
                d.set(x, y + (1 if i == 1 else 0), z, slab("roof") if i == 0 else "roof")
d.box(PX - 1, 11, PZ - 1, PX + 1, 11, PZ + 1, "roof")
d.set(PX, 12, PZ, "wood_fence")
for sx, sz in ((-4, 0), (4, 0), (0, -4), (0, 4)):
    d.set(PX + sx, 7, PZ + sz, LAMP)
d.set(PX, 8, PZ, LAMP)
d.box(PX, 9, PZ, PX, 10, PZ, "wood_fence")
for s, side in ((-1, "east"), (1, "west")):
    d.set(PX + s * 4, 3, PZ, "air")
    d.set(PX + s * 5, 1, PZ, "trim")
    d.set(PX + s * 5, 2, PZ, stairs("wood", side))
    d.set(PX + s * 6, 1, PZ, stairs("wood", side))
    d.box(PX + s * 7, 0, 3, PX + s * 9, 0, 9, "spruce_planks")
# Five chairs and what was played on them
for x, z, side in ((PX - 2, PZ - 1, "west"), (PX - 1, PZ - 3, "north"), (PX + 1, PZ - 3, "north"), (PX + 2, PZ - 1, "east")):
    d.set(x, 3, z, stairs("spruce", side))
d.set(PX - 1, 3, PZ - 1, "lectern[facing=north]")
d.set(PX + 1, 3, PZ - 1, "lectern[facing=north]")
d.set(PX, 3, PZ - 2, "barrel[facing=up]")                          # Drum
d.set(PX, 4, PZ - 2, "white_carpet")
d.set(PX + 2, 3, PZ + 1, "note_block")
d.set(PX + 3, 3, PZ + 1, "jukebox")
d.set(PX - 3, 3, PZ + 1, "bell[attachment=floor,facing=north]")
d.set(PX, 3, PZ + 2, slab("wood"))                                 # The place of the man with the stick
d.loot(PX - 2, 3, PZ + 2, "home", "north")

# ---------------------------------------------------------------- Benches at both ends, three steps high, one end under a roof
for s, edge, side in ((-1, 2, "west"), (1, 38, "east")):
    for k in range(3):
        x = edge + s * (k - 1)
        for z in range(13, 28):
            if k:
                d.box(x, 1, z, x, k, z, "foundation" if z in (13, 27) else "accent")
            d.set(x, 0, z, "foundation")
            d.set(x, k + 1, z, stairs("trim" if z == 20 else "wood", side))
for z in (13, 20, 27):                                             # Roof over the eastern one
    d.box(40, 4, z, 40, 7, z, log())
    d.set(39, 7, z, log(axis="x"))
    d.set(38, 7, z, log(axis="x"))
d.box(40, 4, 13, 40, 4, 27, "wood_fence")
for z in (13, 20, 27):
    d.set(40, 4, z, log())
for z in range(12, 29):
    d.set(40, 8, z, "roof")
    d.set(39, 8, z, slab("roof"))
    d.set(38, 7, z, "roof") if z not in (13, 20, 27) else d.set(38, 8, z, slab("roof"))
    d.set(37, 7, z, slab("mangrove"))
    if 14 < z < 26:
        d.set(40, 9, z, "snow[layers=4]")
d.set(0, 4, 17, "red_carpet")                                      # A blanket somebody forgot
d.set(2, 2, 24, "brown_candle[candles=1,lit=false]")

# ---------------------------------------------------------------- West of the gate: the warm hut
d.box(2, 0, 32, 15, 0, 39, "foundation")
d.box(3, 0, 33, 14, 0, 38, lambda x, y, z: "spruce_planks" if (x + z) % 2 else "birch_planks")
d.walls(2, 1, 32, 15, 4, 39, lambda x, y, z: "foundation" if y == 1 else "wall")
for x in (2, 15):
    for z in (32, 39):
        d.box(x, 1, z, x, 4, z, "trim")
hut = Roof(d, 0, 31, 17, 40, 5, ridge="x")
for x in (2, 15):
    hut.gable(x, 32, 39, 5)
for x1, x2 in ((4, 5), (8, 9), (12, 13)):
    window(d, "north", 32, x1, x2, 2, 3)
    window(d, "south", 39, x1, x2, 2, 3)
window(d, "west", 2, 35, 36, 2, 3)
doorway(d, "east", 15, 36)
d.box(16, 0, 35, 18, 0, 37, "spruce_planks")
stove(d, 8, 1, 36, "south", tile="red_glazed_terracotta", rim="red_terracotta", top="smooth_sandstone_slab[type=bottom]")
d.set(7, 1, 35, slab("wood", top=True))                            # Wet gloves were put on it
d.set(7, 1, 36, slab("wood", top=True))
d.set(7, 2, 36, "light_gray_carpet")
d.set(10, 1, 35, slab("wood", top=True)) if d.get(10, 1, 35) is None else None
d.box(8, 3, 35, 8, 9, 35, "stone_brick_wall")
for x in (11, 13):
    for z in (34, 37):
        d.set(x, 1, z, "wood_fence")
        d.set(x, 2, z, "red_carpet" if x == 11 else "white_carpet")
        d.set(x, 1, z - 1, stairs("wood", "north"))
        d.set(x, 1, z + 1, stairs("wood", "south"))
d.set(13, 3, 37, "air")
d.set(11, 2, 34, "cake[bites=5]")
for z in range(33, 37):                                            # Cocoa
    d.set(5, 1, z, "spruce_planks" if z % 2 else "barrel[facing=east]")
d.set(5, 2, 34, "white_candle[candles=3,lit=false]")
d.set(5, 2, 33, "flower_pot")
d.set(3, 1, 33, "smoker[facing=east,lit=false]")
d.set(3, 1, 34, "water_cauldron[level=2]")
d.set(3, 1, 35, "barrel[facing=up]")
d.loot(3, 1, 36, "kitchen", "east")
d.box(3, 3, 33, 3, 3, 34, slab("wood", top=True))
d.set(3, 4, 33, "flower_pot")
d.set(3, 4, 34, "potted_red_tulip")
d.set(6, 5, 36, LAMP)
d.set(12, 5, 36, LAMP)
for x in (6, 12):
    d.box(x, 5, 33, x, 5, 38, log(axis="z"))
    d.set(x, 5, 36, LAMP)
boots(d, [(14, 38), (14, 33)])

# ---------------------------------------------------------------- East of the gate: the skates, pair by pair
d.box(25, 0, 32, 38, 0, 39, "foundation")
d.box(26, 0, 33, 37, 0, 38, "spruce_planks")
d.walls(25, 1, 32, 38, 4, 39, lambda x, y, z: "foundation" if y == 1 else "wood")
for x in (25, 38):
    for z in (32, 39):
        d.box(x, 1, z, x, 4, z, log())
shop = Roof(d, 23, 31, 40, 40, 5, ridge="x")
for x in (25, 38):
    shop.gable(x, 32, 39, 5)
d.box(28, 2, 32, 34, 3, 32, "air")                                 # An open counter to the ice
for x in range(28, 35):
    d.set(x, 1, 32, "spruce_planks")
    d.set(x, 2, 32, "red_carpet" if x in (30, 31) else None) if x in (30, 31) else None
    d.set(x, 4, 31, slab("mangrove" if x % 2 else "smooth_sandstone", top=True))
doorway(d, "west", 25, 36)
d.box(22, 0, 35, 24, 0, 37, "spruce_planks")
window(d, "south", 39, 28, 29, 2, 3)
window(d, "south", 39, 33, 34, 2, 3)
window(d, "east", 38, 35, 36, 2, 3)
pairs = 0                                                          # Shelves in the middle of the room
for z in (36,):
    for x in range(29, 36):
        d.set(x, 1, z, slab("spruce", top=True))
        d.set(x, 3, z, slab("spruce", top=True))
        for y in (2, 4):
            pairs += 1
            if pairs != 9:                                         # This pair is out on the ice
                d.set(x, y, z, f"{('white', 'black', 'brown', 'white', 'light_gray')[(x + y) % 5]}_candle[candles=2,lit=false]")
for x in range(29, 36):                                            # And under the windows
    d.set(x, 1, 38, slab("spruce", top=True))
    if x % 2:
        d.set(x, 2, 38, f"{('white', 'black')[(x // 2) % 2]}_candle[candles=2,lit=false]")
d.set(27, 1, 38, stairs("wood", "south"))
d.set(26, 1, 38, stairs("wood", "south"))
d.set(26, 1, 33, "grindstone[face=floor,facing=east]")
d.set(27, 1, 33, "barrel[facing=up]")
d.loot(37, 1, 33, "shop", "west")
d.set(37, 1, 34, "barrel[facing=west]")
d.set(36, 1, 33, "lectern[facing=north]")
d.loot(37, 1, 38, "tools", "west")
for x in (28, 34):
    d.box(x, 5, 33, x, 5, 38, log(axis="z"))
    d.set(x, 5, 35, LAMP)

# ---------------------------------------------------------------- The way in, benches for lacing up, a few firs
d.box(18, 0, 32, 22, 0, 40, "cobbles")
d.box(19, 0, 30, 21, 0, 33, "spruce_planks")
for x, side in ((18, "west"), (22, "east")):
    d.set(x, 1, 33, stairs("wood", side))
    d.set(x, 1, 34, stairs("wood", side)) if x == 18 else None
boots(d, [(18, 32)])                                               # Somebody's own, still waiting
for x in (18, 22):
    d.box(x, 1, 39, x, 5, 39, log())
    d.set(x, 6, 39, LAMP)
d.box(18, 7, 39, 22, 7, 39, slab("roof"))
for i, (x, y) in enumerate(((19, 6), (20, 6), (21, 6))):
    d.set(x, y, 39, RED if x != 20 else CREAM)
hut.cover(3, reach=4)
shop.cover(3, reach=4)
for x, z, high in ((3, 4, 11), (8, 2, 8), (37, 4, 10), (32, 2, 8)):
    fir(d, x, 1, z, high - 1)
drifts(d, lambda x, z: 17 < x < 23 and z > 30, deepest=3)
d.save()
