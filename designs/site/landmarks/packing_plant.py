"""The sorting and packing plant of the glasshouses. Everything that grew there came in at the north, went up the tower, down the chutes,
over the tables and left from the platform in the south.

  North    yard and tipping pit | the elevator tower, with winding stairs round the buckets and a room with a gallery on top
  Middle   workshop, lockers, canteen, with the offices above | hall with a saw-tooth roof: high belt, chutes, four lines, one through a drum | cold store
  South    crates stacked high | the platform under its roof | the railway with two wagons | crossing and forecourt

  The floor of the hall and the platform lie on layer 1, offices and catwalk on 6.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs

d = Design("packing_plant", "Packing plant", size=57, world="site")
LIME, WHITE, PALE, GREY, BLACK = "lime_concrete", "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
LAMP, BARS, STEEL, GLASS = "redstone_lamp", "iron_bars", "polished_andesite", "glass_pane"
DECK = "iron_trapdoor[facing=north,half=top,open=false]"
RAIL = "rail[shape=east_west]"
TRACK = 47
W, E, N, S = 3, 43, 8, 39                                            # Walls of the hall
TEETH = (8, 16, 24, 32)
TX, TZ = 48, 13                                                      # Middle of the tower
LINES = (17, 24, 31, 38)


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def chance(x, y, z, salt=0):
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + salt * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65536


def face(side, plane):
    """put(along, layer, out, block); out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def window(side, plane, a1, a2, y1, y2, mullion=3):
    put = face(side, plane)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "accent" if (a - a1) % (mullion + 1) == mullion and a < a2 else GLASS)
        put(a, y2 + 1, 0, "trim")
        put(a, y1 - 1, 1, slab("trim", top=True))


def pier(side, plane, a, y1, y2):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, "foundation" if y < 3 else "accent")
    put(a, y2 + 1, 1, stairs("trim", opposite(side)))


def sign(side, plane, a, y, out=1, back=WHITE, r=4):
    """Two leaves, like a V, on a white board."""
    put = face(side, plane)
    for da in range(-r - 1, r + 2):
        for dy in range(0, 9):
            put(a + da, y + dy, out, back)
    for s in (-1, 1):
        for da, dy in ((1, 1), (1, 2), (2, 2), (1, 3), (2, 3), (3, 3), (2, 4), (3, 4), (4, 4), (2, 5), (3, 5), (4, 5), (3, 6), (4, 6), (4, 7)):
            put(a + s * da, y + dy, out, LIME)
    put(a, y + 1, out, LIME)
    put(a, y + 2, out, LIME)


CRATES = (LIME, LIME, WHITE, WHITE, "birch_planks")


def stack(x1, z1, x2, z2, high, ragged=True, y=2, salt=0):
    """Crates on pallets, each column as high as `high`, some lower."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = x in (x1, x2) or z in (z1, z2)
            top = high - (int(chance(x, 0, z, 90 + salt) * 2.6) if ragged and edge else 0)
            d.set(x, y, z, slab("spruce", top=True))
            for up in range(1, max(2, top)):
                d.set(x, y + up, z, CRATES[int(chance(x // 2, (y + up), z // 2, 91 + salt) * 5)])


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 56, 0, 56, lambda x, y, z: "grass" if chance(x, 0, z, 1) < 0.9 else "coarse_dirt")
d.box(0, 0, 0, 56, 0, 7, lambda x, y, z: "cobbles" if chance(x // 2, 0, z // 2, 2) < 0.3 else "paving")
d.box(25, 0, 0, 31, 0, 7, "road")
d.box(0, 0, 45, 56, 0, 49, "gravel")
for x in range(0, 57, 2):
    d.box(x, 0, TRACK - 1, x, 0, TRACK + 1, log("spruce_log", "z"))
d.box(0, 1, TRACK, 56, 1, TRACK, RAIL)
d.box(25, 0, 45, 31, 0, 49, "spruce_planks")                          # The crossing
d.box(25, 0, 50, 31, 0, 56, "road")
d.box(5, 0, 50, 24, 0, 52, "paving")
d.box(32, 0, 50, 52, 0, 52, "paving")
d.box(0, 0, 8, 1, 0, 44, "paving")
d.box(54, 0, 18, 56, 0, 44, "paving")
d.mark(0, 1, TRACK, "rail", "west")
d.mark(56, 1, TRACK, "rail", "east")
d.mark(28, 1, 0, "road", "north")

# ------------------------------------------------------------------------------------------------ The hall

d.box(W, 1, N, E, 1, S, lambda x, y, z: "smooth_stone" if chance(x // 3, 1, z // 3, 3) < 0.8 else "polished_andesite")
d.walls(W, 1, N, E, 1, S, "foundation")
d.walls(W, 2, N, E, 9, S, "wall")
d.walls(W, 9, N, E, 9, S, "trim")
d.walls(W, 6, N, E, 6, S, "trim")
# Saw teeth: glass towards the north, tiles that fall away to the south
for z0 in TEETH:
    for n in range(8):
        y = 13 - n // 2
        d.box(W - 1, y, z0 + n, E + 1, y, z0 + n, slab("roof", top=n % 2 == 0))
        for x in (W, E):
            d.box(x, 10, z0 + n, x, y - 1, z0 + n, "wall")
    for x in range(W, E + 1):
        for y in range(10, 13):
            d.set(x, y, z0, WHITE if (x - W) % 5 == 0 else "glass")
    d.box(W, 9, z0, E, 9, z0, STEEL if z0 != N else "trim")
    for x in range(W - 1, E + 2):                                    # The gutter at its foot
        d.set(x, 10, z0 + 7, slab("roof", top=True))
    if z0 != N:                                                       # Rungs from one tooth to the next
        d.box(23, 11, z0 - 1, 23, 13, z0 - 1, "ladder[facing=north]")
for z in TEETH[1:]:                                                   # Columns with lime bands
    for x in (21, 28, 36):
        d.box(x, 2, z, x, 8, z, WHITE)
        d.set(x, 3, z, LIME)
        d.set(x, 2, z, STEEL)
        for s, side in ((-1, "east"), (1, "west")):
            d.set(x + s, 8, z, stairs(STEEL, side, top=True))
    for x in range(16, 42, 6):                                       # Lamps under every beam
        if d.get(x, 8, z) is None:
            d.set(x, 8, z, chain())
            d.set(x, 7, z, LAMP)
# South front: three gates with half-drawn shutters
for x in range(W, E + 1, 8):
    pier("south", S, x, 1, 8)
for a in (18, 28, 38):
    for x in range(a - 3, a + 4):
        for y in range(2, 9):
            d.set(x, y, S, "trim" if abs(x - a) == 3 or y == 8 else "air")
    for x in range(a - 2, a + 3):
        for y in range(5 if a == 18 else 6, 8):
            d.set(x, y, S, LIME if y % 2 else WHITE)
        d.set(x, 1, S, "smooth_stone")
    d.set(a, 9, S + 1, LAMP)
    d.set(a, 10, S + 1, slab("trim"))
# West front: rooms below, offices above
for z in range(N, S + 1, 6):
    pier("west", W, z, 1, 8)
for z1, z2 in ((10, 12), (16, 18), (22, 24), (28, 30), (34, 36)):
    window("west", W, z1, z2, 3, 4)
    window("west", W, z1, z2, 7, 8)
for x in range(W + 2, E, 7):
    pier("north", N, x, 1, 8)
for x in (6, 13, 20, 34):
    window("north", N, x, x + 4, 7, 8, 5)
window("north", N, 6, 10, 3, 4, 5)
window("south", S, 7, 10, 3, 4, 4)
# North gate for the carts
for x in range(25, 32):
    for y in range(2, 6):
        d.set(x, y, N, "trim" if x in (25, 31) or y == 5 else "air")
d.box(26, 1, N, 30, 1, N, "smooth_stone")
d.box(26, 1, 7, 30, 1, 7, stairs("trim", "south"))
d.set(28, 6, 7, LAMP)
d.box(25, 7, 6, 31, 7, 7, slab("roof"))
for x in (25, 31):
    d.set(x, 6, 7, stairs("trim", "south", top=True))

# ------------------------------------------------------------------------------------------------ The tower

x1, x2, z1, z2 = TX - 4, TX + 4, TZ - 4, TZ + 4
TOP = 17
d.box(x1, 1, z1, x2, 1, z2, "smooth_stone")
d.clear(x1, 2, z1, x2, 21, z2)
d.walls(x1, 1, z1, x2, 21, z2, "wall")
d.walls(x1, 1, z1, x2, 2, z2, "foundation")
for x in (x1, x2):
    for z in (z1, z2):
        d.box(x, 3, z, x, 21, z, "accent")
for y in (7, TOP):
    d.walls(x1, y, z1, x2, y, z2, "trim")
d.box(x1 + 1, TOP, z1 + 1, x2 - 1, TOP, z2 - 1, "floor")
for side, plane, mid in (("north", z1, TX), ("east", x2, TZ), ("south", z2, TX), ("west", x1, TZ)):
    put = face(side, plane)
    for a in range(mid - 2, mid + 3):                                 # The top room looks out on all sides
        for y in (TOP + 2, TOP + 3):
            put(a, y, 0, GLASS)
        put(a, TOP + 1, 0, "trim")
    for y in (4, 5):
        if side == "east":
            put(mid, y, 0, GLASS)
ring = [(0, 3), (-1, 3), (-2, 3), (-3, 3)] + [(-3, dz) for dz in range(2, -4, -1)] + [(dx, -3) for dx in range(-2, 4)] + [(3, dz) for dz in range(-2, 4)] + [(2, 3), (1, 3)]
for dx in range(-2, 3):                                               # The cage of the bucket elevator
    for dz in range(-2, 3):
        if max(abs(dx), abs(dz)) == 2:
            d.box(TX + dx, 2, TZ + dz, TX + dx, TOP - 1, TZ + dz, BARS)
            d.set(TX + dx, TOP, TZ + dz, STEEL)
            if abs(dx) == abs(dz):
                d.box(TX + dx, 2, TZ + dz, TX + dx, TOP - 1, TZ + dz, WHITE)
        else:
            d.set(TX + dx, TOP, TZ + dz, "air")
for y in range(2, TOP + 3):
    d.set(TX - 1, y, TZ, chain())
    d.set(TX + 1, y, TZ, chain())
    if y % 3 == 0 and y < TOP + 2:
        d.set(TX - 1, y, TZ + (1 if y % 2 else -1), "hopper[facing=down]")
        d.set(TX + 1, y + 1, TZ, "cauldron")
        d.set(TX - 1, y, TZ, "cauldron")
d.box(TX - 1, 2, TZ - 1, TX + 1, 2, TZ + 1, STEEL)
for j in range(0, 2 * (TOP - 1) + 1):                                 # Half a step for every block, along the walls
    dx, dz = ring[(22 + j) % 24]
    y = 1 + (j + 1) // 2
    if y < TOP or j == 2 * (TOP - 1):
        d.set(TX + dx, y, TZ + dz, "trim" if j % 2 == 0 and j else slab("trim") if j else "trim")
    for up in range(1, 4):
        if y + up == TOP and j < 2 * (TOP - 1):
            d.set(TX + dx, TOP, TZ + dz, "air")
        elif y + up < TOP:
            d.clear(TX + dx, y + up, TZ + dz, TX + dx, y + up, TZ + dz)
# Railing of the stairwell in the top room, the head of the elevator
for j in range(2 * (TOP - 1) - 7, 2 * (TOP - 1)):
    dx, dz = ring[(22 + j) % 24]
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        at = (TX + dx + a, TOP + 1, TZ + dz + b)
        if max(abs(dx + a), abs(dz + b)) == 2 and d.get(*at) is None:
            d.set(*at, BARS)
d.box(TX - 1, TOP + 2, TZ - 1, TX + 1, TOP + 2, TZ + 1, lambda x, y, z: LIME if x == TX else STEEL)
d.box(TX - 1, TOP + 1, TZ - 1, TX + 1, TOP + 1, TZ + 1, lambda x, y, z: BARS if z == TZ + 1 or x != TX else None)
d.set(TX, TOP + 1, TZ - 1, STEEL)
d.set(TX, TOP + 3, TZ, LAMP)
# Roof, gallery and mast
d.walls(x1 - 1, 21, z1 - 1, x2 + 1, 21, z2 + 1, stairs("trim", "north", top=True))
d.walls(x1, 21, z1, x2, 21, z2, "trim")
for z in range(z1 - 1, z2 + 2):
    d.set(x1 - 1, 21, z, stairs("trim", "east", top=True))
    d.set(x2 + 1, 21, z, stairs("trim", "west", top=True))
for x in range(x1, x2 + 1):
    d.set(x, 21, z1 - 1, stairs("trim", "south", top=True))
d.hip_roof(x1 - 1, z1 - 1, x2 + 1, z2 + 1, 22, height=2)
d.box(TX - 2, 24, TZ - 2, TX + 2, 24, TZ + 2, "roof")
d.box(TX - 2, 25, TZ - 2, TX + 2, 25, TZ + 2, slab("roof"))
d.box(TX, 25, TZ, TX, 26, TZ, "iron_bars")
d.set(TX, 27, TZ, LAMP)
# A gallery along the west side, and rungs down from it to the roof of the hall
d.box(x1 - 2, TOP, z1, x1 - 1, TOP, z2, DECK)
for z in (z1, TZ, z2):
    d.set(x1 - 1, TOP, z, STEEL)
    d.set(x1 - 1, TOP - 1, z, stairs(STEEL, "east", top=True))
d.box(x1 - 2, TOP + 1, z1, x1 - 2, TOP + 1, z2, BARS)
d.set(x1 - 1, TOP + 1, z1, BARS)
d.set(x1 - 1, TOP + 1, z2, BARS)
d.door(x1, TOP + 1, 12, "east")
d.set(x1, TOP + 3, 12, "trim")
d.set(x1 - 1, TOP + 3, 12, LAMP)
d.box(x1 - 1, 11, 15, x1 - 1, TOP, 15, "ladder[facing=west]")
# What was up there: a desk with a view, a chart, a telescope of sorts
d.box(50, TOP + 1, 10, 51, TOP + 1, 10, slab("wood", top=True))
d.set(50, TOP + 1, 11, stairs("wood", "south"))
d.set(51, TOP + 2, 10, "flower_pot")
d.set(50, TOP + 2, 10, "white_candle[candles=1]")
d.set(51, TOP + 1, 13, "lightning_rod[facing=up]")
d.loot(51, TOP + 1, 15, "treasure", "west")
d.set(51, TOP + 1, 14, "barrel[facing=up]")
# The two leaves, large, towards the glass in the north and the fields in the east
for side, plane, mid, low in (("north", z1, TX, 7), ("east", x2, TZ, 7)):
    sign(side, plane, mid, low)
    put = face(side, plane)
    for a in range(mid - 5, mid + 6):                                 # A rim around the board
        put(a, low - 1, 1, stairs("trim", opposite(side), top=True))
        put(a, low + 9, 1, stairs("trim", opposite(side)))
put = face("south", z2)
for a in (TX - 2, TX, TX + 2):                                        # Long slits in the south
    for y in range(12, 16):
        put(a, y, 0, GLASS)
# Doors: from the hall, above from the catwalk, and the tipping pit in the north
for y in (2, 3, 4):
    d.box(E, y, 10, x1, y, 11, "air")
d.box(E, 7, 10, x1, 9, 11, "air")
d.box(E, 6, 10, x1, 6, 11, STEEL)
d.box(x1 + 1, 6, 10, x1 + 1, 6, 10, "trim")
d.box(TX - 1, 2, z1, TX + 1, 4, z1, "air")
d.box(TX - 1, 2, z1 + 2, TX + 1, 3, z1 + 2, LIME)
d.box(TX - 2, 5, z1 - 1, TX + 2, 5, z1 - 1, slab("trim"))
for dx in (-1, 0, 1):
    d.set(TX + dx, 1, z1 - 1, stairs("trim", "south"))
d.dig(TX - 3, -2, 3, TX + 3, 0, 7)
d.box(TX - 4, -3, 2, TX + 4, -3, 8, "foundation")
d.walls(TX - 4, -2, 2, TX + 4, 0, 8, "foundation")
d.box(TX - 3, 0, 3, TX + 3, 0, 7, "iron_trapdoor[facing=north,half=top,open=false]")
d.box(TX - 3, -2, 3, TX + 3, -2, 7, lambda x, y, z: "hay_block[axis=y]" if chance(x, 0, z, 5) < 0.3 else "pumpkin" if chance(x, 1, z, 5) < 0.3 else "coarse_dirt")
d.set(TX + 3, 0, 5, "air")
for y in (-2, -1, 0):
    d.set(TX + 3, y, 5, "ladder[facing=west]")
for x in (TX - 4, TX + 4):                                            # A roof over the pit
    for z in (2, 7):
        d.box(x, 1, z, x, 4, z, "wood_beam[axis=y]")
d.box(TX - 5, 5, 1, TX + 5, 5, 7, lambda x, y, z: slab("roof", top=z >= 4))
d.box(TX - 4, 1, 1, TX - 4, 1, 1, LIME)
d.box(TX + 4, 1, 1, TX + 4, 1, 1, LIME)
# An open cart, tipped over the grating
d.box(TX - 1, 1, 3, TX + 1, 1, 4, stairs("birch", "north"))
d.box(TX - 1, 1, 5, TX + 1, 1, 5, "pumpkin")
d.set(TX, 1, 5, None)

# ------------------------------------------------------------------------------------------------ The high belt, the catwalk, the lines

for x in range(15, x1 + 2):
    for z in (13, 14):
        if d.get(x, 8, z) is None or x >= E:
            d.set(x, 8, z, BLACK)
            if x > 15 and x < E and chance(x // 2, 9, z, 6) < 0.3:
                d.set(x, 9, z, "pumpkin" if chance(x, 1, z, 6) < 0.5 else "melon")
    if x >= E:
        d.box(x, 9, 13, x, 9, 14, "air")
    if 15 <= x < E:
        d.set(x, 7, 13, slab("smooth_stone", top=True) if x % 4 else STEEL)
        if x % 7 == 1:
            d.set(x, 9, 15, chain())
d.box(15, 9, 13, 15, 9, 14, LIME)
for x in range(14, E):                                                # The catwalk along the north wall
    d.box(x, 6, 9, x, 6, 11, DECK if x % 5 else STEEL)
    d.set(x, 7, 12, BARS)
    d.set(x, 6, 12, STEEL)
    if x % 5 == 0:
        d.set(x, 5, 9, stairs(STEEL, "north", top=True))
        d.set(x, 5, 12, LAMP if x % 10 == 0 else None)
for n, x in enumerate(LINES):
    for i, y in enumerate(range(8, 2, -1)):                           # Chutes with lime sides
        z = 15 + i
        for dx in (0, 1):
            d.clear(x + dx, y, z, x + dx, y + 2, z)
            d.set(x + dx, y, z, stairs("smooth_quartz", "north"))
            d.set(x + dx, y - 1, z, stairs("smooth_quartz", "south", top=True))
        for dx in (-1, 2):
            d.set(x + dx, y, z, LIME)
            d.set(x + dx, y + 1, z, slab("smooth_stone"))
    for dx in (-1, 2):
        d.box(x + dx, 2, 18, x + dx, 4, 18, BARS)


def line(x, z1, z2, load):
    """A belt at table height, where people stood on both sides."""
    for z in range(z1, z2 + 1):
        for dx in (0, 1):
            d.set(x + dx, 2, z, STEEL if (z - z1) % 4 == 0 else slab("smooth_stone", top=True))
            what = load(x + dx, z)
            d.set(x + dx, 3, z, what or "black_carpet")
    for dx in (0, 1):
        d.set(x + dx, 2, z2 + 1, stairs(STEEL, "north", top=True))


def table(x, z, side):
    """A sorting table with a stool, a lamp over it and a box beside it."""
    dx = SIDES[side][0]
    d.set(x, 2, z, slab("birch", top=True))
    d.set(x, 2, z + 1, slab("birch", top=True))
    d.set(x + dx, 2, z, stairs("birch", side))


line(17, 21, 30, lambda x, z: "melon" if chance(x, 1, z, 7) < 0.25 else "hay_block[axis=x]" if chance(x, 1, z, 7) > 0.93 else None)
line(24, 21, 30, lambda x, z: "pumpkin" if chance(x, 1, z, 8) < 0.22 else LIME if chance(x, 2, z, 8) < 0.12 else None)
line(38, 21, 30, lambda x, z: (LIME if z % 4 < 2 else WHITE) if z > 24 and chance(x // 3, 1, z // 2, 9) < 0.6 else None)
for x, side in ((16, "west"), (19, "east"), (23, "west"), (26, "east"), (37, "west"), (40, "east")):
    for z in (23, 26, 29):
        if chance(x, 3, z, 10) < 0.85:
            table(x, z, side)
            d.set(x, 3, z, ("flower_pot", "heavy_weighted_pressure_plate", "white_carpet", "lime_carpet")[int(chance(x, 4, z, 10) * 4)])
for x in (17, 24, 38):                                                # Lights and screens over the lines
    for z in (22, 27):
        d.box(x, 6, z, x + 1, 6, z + 1, LAMP)
        d.box(x, 7, z, x + 1, 7, z + 1, slab("smooth_stone"))
        y = 8
        while d.get(x, y, z) is None and y < 14:
            d.set(x, y, z, chain())
            y += 1
# The drum: everything of one size fell through its bars. Somebody put steps at both ends
for z in range(21, 30):
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            n = math.hypot(dx, dy)
            at = (32 + dx, 5 + dy, z)
            if 2.3 < n <= 3.3:
                d.set(*at, LIME if z in (21, 25, 29) else BARS if dy > -2 else "iron_bars" if dy == -2 and abs(dx) > 1 else STEEL)
for z in range(21, 30):
    for dx in (-1, 0, 1):
        d.set(32 + dx, 2, z, STEEL)
        d.box(32 + dx, 3, z, 32 + dx, 6, z, None)
        for y in range(3, 7):
            d.clear(32 + dx, y, z, 32 + dx, y, z)
for z in (21, 29):
    for dx in (-3, 3):
        d.box(32 + dx, 2, z, 32 + dx, 4, z, STEEL)
for dx in (-1, 0, 1):
    d.set(32 + dx, 2, 30, stairs(STEEL, "north"))
d.box(33, 2, 20, 33, 2, 20, stairs(STEEL, "south"))
for dx in (0, 1):                                                     # Its chute ends above the mouth
    d.clear(31 + dx, 2, 20, 31 + dx, 3, 20)
d.set(31, 2, 20, stairs(STEEL, "south"))
d.set(32, 2, 20, stairs(STEEL, "south"))
d.set(32, 3, 25, "pumpkin")
d.set(31, 3, 27, "melon")
d.set(36, 2, 25, STEEL)                                               # Its motor
d.set(36, 3, 25, GREY)
d.set(36, 3, 26, "lever[face=wall,facing=south]")

# ------------------------------------------------------------------------------------------------ Crates and scales

stack(22, 34, 24, 37, 7, salt=1)
stack(32, 34, 34, 37, 6, salt=2)
stack(41, 32, 42, 37, 8, salt=3)
stack(14, 33, 14, 37, 5, salt=4)
stack(41, 17, 42, 24, 5, salt=5)
stack(14, 24, 14, 29, 4, salt=6)
# One pile is hollow, and somebody was glad of it
d.clear(23, 2, 35, 23, 5, 36)
d.clear(23, 2, 37, 23, 3, 37)
d.set(23, 2, 36, "lime_carpet")
d.loot(23, 2, 35, "home", "south")
d.set(23, 4, 37, LIME)
# A way up the other pile: small crates as steps
for x, z, h in ((31, 36, 1), (31, 35, 2), (31, 34, 3)):
    for y in range(2, 2 + h):
        d.set(x, y, z, "barrel[facing=up]" if y == h + 1 else WHITE)
d.box(32, 6, 35, 33, 9, 37, None)
for x in (32, 33):
    for z in (34, 35, 36):
        for y in range(6, 9):
            d.clear(x, y, z, x, y, z)
        for y in range(3, 6):
            d.set(x, y, z, LIME if (x + y) % 2 else WHITE)
d.set(33, 6, 34, stairs("birch", "east"))
# Scales: a steel plate in the floor and a dial on a post
for x, z in ((20, 33), (30, 33)):
    d.box(x, 1, z, x + 1, 1, z + 1, STEEL)
    d.box(x, 2, z, x + 1, 2, z + 1, "heavy_weighted_pressure_plate")
d.box(20, 2, 32, 20, 3, 32, WHITE)
d.set(20, 4, 32, "target")
d.box(31, 2, 32, 31, 3, 32, WHITE)
d.set(31, 4, 32, "target")
# A fork-lift, its fork under a crate
d.box(27, 2, 13, 29, 2, 15, LIME)
d.set(27, 2, 15, BLACK), d.set(29, 2, 15, BLACK), d.set(27, 2, 13, BLACK), d.set(29, 2, 13, BLACK)
d.set(28, 3, 14, stairs("polished_blackstone", "north"))
d.set(28, 3, 15, "lever[face=floor,facing=south]")
d.box(27, 2, 16, 27, 5, 16, chain())
d.box(29, 2, 16, 29, 5, 16, chain())
d.box(27, 2, 17, 29, 2, 17, slab("smooth_stone", top=True))
d.box(27, 3, 17, 29, 3, 17, WHITE)
d.set(28, 3, 17, LIME)
d.box(27, 5, 13, 29, 5, 14, slab("polished_blackstone"))
for x in (27, 29):
    d.box(x, 3, 13, x, 4, 13, BARS)
# The way for feet, painted on the floor
for z in range(9, 39):
    if d.get(28, 1, z) in ("smooth_stone", "polished_andesite", STEEL):
        d.set(28, 1, z, "lime_terracotta")

# ------------------------------------------------------------------------------------------------ Workshop, lockers, canteen, offices

P = 13
d.box(P, 2, N + 1, P, 5, S - 1, WHITE)
d.box(P, 2, N + 1, P, 2, S - 1, LIME)
d.box(W + 1, 6, N + 1, P, 6, S - 1, "floor")
d.box(P, 6, N + 1, P, 6, S - 1, "trim")
for z in (17, 26):
    d.box(W + 1, 2, z, P - 1, 5, z, WHITE)
d.box(W + 1, 1, 18, P - 1, 1, 25, lambda x, y, z: "white_terracotta" if (x + z) % 2 else PALE)
d.box(W + 1, 1, 27, P - 1, 1, 38, lambda x, y, z: "birch_planks")
# The workshop, open to the hall
d.box(P, 2, 11, P, 4, 14, "air")
d.box(4, 2, 9, 8, 2, 9, "smooth_stone")
d.set(5, 3, 9, "grindstone[face=floor,facing=south]")
d.set(4, 2, 10, "crafting_table")
d.set(4, 2, 11, "smithing_table")
d.set(7, 3, 9, "lever[face=floor,facing=south]")
d.loot(8, 3, 9, "tools", "south")
d.box(4, 2, 14, 4, 4, 16, "barrel[facing=east]")
d.set(4, 3, 15, None)
d.box(8, 2, 13, 9, 2, 14, STEEL)                                      # A motor in pieces on a stand
d.set(8, 3, 13, "piston[facing=up,extended=false]")
d.set(9, 3, 14, "hopper[facing=down]")
d.set(9, 2, 15, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(8, 5, 12, LAMP)
# Lockers and washbasins
d.box(P, 2, 19, P, 3, 19, "air")
d.door(P, 2, 19, "west")
for z in range(20, 26):
    d.box(12, 2, z, 12, 3, z, LIME if z % 2 else WHITE)
    if z != 22:
        d.set(11, 2, z, "iron_trapdoor[facing=west,half=bottom,open=true]")
        d.set(11, 3, z, "iron_trapdoor[facing=west,half=top,open=true]")
d.box(8, 2, 21, 8, 2, 24, slab("birch"))
for x in (7, 9, 11):
    d.set(x, 2, 18, "water_cauldron[level=1]" if x == 9 else "cauldron")
    d.set(x, 3, 18, "tripwire_hook[facing=south]")
d.set(8, 5, 21, LAMP)
d.flight(4, 2, 24, "north", 5, width=2)
# The canteen
d.door(P, 2, 27, "west")
d.door(5, 2, S, "north")
d.set(5, 1, S, "smooth_stone")
d.box(8, 2, 29, 12, 2, 29, slab("smooth_quartz", top=True))           # Counter, stove, a hatch
d.box(6, 2, 27, 9, 2, 27, "smooth_quartz")
d.set(6, 2, 27, "smoker[facing=south,lit=false]")
d.set(7, 2, 27, "furnace[facing=south,lit=false]")
d.set(8, 3, 27, "cauldron")
d.set(9, 3, 29, "cake[bites=3]")
d.set(11, 3, 29, "flower_pot")
d.box(4, 2, 27, 4, 4, 28, "barrel[facing=east]")
d.set(4, 4, 27, None)
d.loot(4, 2, 29, "kitchen", "east")
for z in (32, 35):
    d.box(6, 2, z, 9, 2, z, slab("birch", top=True))
    for x in range(6, 10):
        d.set(x, 2, z - 1, stairs("birch", "north")) if x != 8 else None
        d.set(x, 2, z + 1, stairs("birch", "south")) if x != 7 or z == 32 else None
d.set(6, 3, 32, "flower_pot")
d.set(9, 3, 32, "heavy_weighted_pressure_plate")
d.set(7, 3, 35, "potted_oxeye_daisy")
d.set(8, 3, 35, "white_candle[candles=1]")
d.set(4, 2, 37, "jukebox")
d.set(4, 2, 36, "barrel[facing=up]")
for z in (31, 34, 37):
    d.set(7, 5, z, LAMP)
# The wall of the children: a ruler, and one colour for each of them, higher every year
for z in range(31, 39):
    d.box(P, 2, z, P, 5, z, "smooth_quartz")
for y in range(2, 6):
    d.set(P, y, 31, "white_terracotta" if y % 2 else "black_terracotta")
for z, marks in ((32, ((2, "oak"), (3, "oak"), (4, "oak"))), (33, ((2, "cherry"), (3, "cherry"))), (34, ((2, "warped"), (3, "warped"), (4, "warped"))),
                 (35, ((2, "crimson"),)), (36, ((2, "birch"), (3, "birch"))), (37, ((2, "dark_oak"),))):
    for y, wood in marks:
        d.set(P - 1, y, z, f"{wood}_button[face=wall,facing=west]")
d.set(12, 2, 38, slab("birch"))                                       # The step for the smallest, and what was left on it
d.set(12, 2, 30, "lime_carpet")

# Upstairs: the landing of the catwalk, the dispatchers with their window over the hall, the manager
d.box(P, 7, N + 1, P, 9, S - 1, "wall")
d.box(P, 9, N + 1, P, 9, S - 1, "trim")
d.box(P, 7, 9, P, 9, 11, "air")
d.box(W + 1, 7, 26, P - 1, 9, 26, WHITE)
d.door(8, 7, 26, "south")
for z0 in TEETH:                                                      # Inner walls reach up into the roof
    for n in range(8):
        if n < 6:
            d.box(P, 10, z0 + n, P, 12 - n // 2, z0 + n, "wall")
d.box(W + 1, 10, 26, P - 1, 11, 26, WHITE)
d.clear(P, 7, 15, P + 2, 9, 25)
d.box(P, 6, 15, P + 2, 6, 25, lambda x, y, z: LIME if x == P + 2 or z in (15, 25) else "floor")   # The bay
for z in range(15, 26):
    for x in (P, P + 1, P + 2):
        if x == P + 2 or z in (15, 25):
            d.box(x, 7, z, x, 8, z, WHITE if x == P + 2 and z % 5 == 0 else "glass")
d.box(P, 9, 15, P + 2, 9, 25, "trim")
for z in (16, 20, 24):
    d.set(P + 2, 5, z, stairs("trim", "west", top=True))
    d.set(P + 1, 9, z, LAMP)
d.box(14, 7, 17, 14, 7, 23, slab("birch", top=True))                  # Desks along the window
for z, what in ((17, "flower_pot"), (19, "white_candle[candles=1]"), (20, "heavy_weighted_pressure_plate"), (22, "lectern[facing=west]"), (23, "potted_fern")):
    d.set(14, 8 if "lectern" not in what else 7, z, what)
for z in (18, 21):
    d.set(13, 7, z, stairs("birch", "west"))
d.set(12, 7, 24, "chiseled_bookshelf[facing=west]")
d.set(12, 7, 25, "bookshelf")
d.set(12, 8, 25, "bookshelf")
d.loot(11, 7, 25, "office", "north")
d.box(6, 7, 20, 6, 7, 24, BARS)                                       # Round the stairwell
d.box(4, 7, 25, 6, 7, 25, BARS)
d.box(4, 7, 9, 4, 9, 11, "green_terracotta")                          # The board with all the trains of the week
for y, z in ((8, 9), (9, 10), (7, 11), (8, 11)):
    d.set(5, y, z, "birch_button[face=wall,facing=east]")
d.box(8, 7, 9, 10, 7, 9, slab("birch", top=True))
d.set(8, 8, 9, "potted_azalea_bush")
d.set(10, 8, 9, "flower_pot")
d.box(7, 7, 14, 9, 7, 15, slab("birch", top=True))
d.set(8, 8, 14, "white_carpet")
d.set(8, 7, 16, stairs("birch", "south"))
d.set(6, 9, 16, LAMP)
# The manager
d.box(W + 1, 6, 27, P - 1, 6, 38, lambda x, y, z: "dark_oak_planks")
d.box(6, 7, 31, 10, 7, 35, "green_carpet")
d.box(7, 7, 33, 9, 7, 33, slab("dark_oak", top=True))
d.set(8, 7, 34, stairs("dark_oak", "south"))
d.set(7, 8, 33, "potted_white_tulip")
d.set(9, 8, 33, "heavy_weighted_pressure_plate")
d.set(7, 7, 31, stairs("dark_oak", "north"))
d.set(9, 7, 31, stairs("dark_oak", "north"))
d.box(4, 7, 37, 4, 9, 38, "bookshelf")
d.box(12, 7, 29, 12, 8, 32, "bookshelf")
d.set(12, 8, 30, "chiseled_bookshelf[facing=west]")
d.loot(12, 7, 37, "office", "west")
d.set(12, 7, 36, "decorated_pot[facing=west]")
for z in (30, 36):
    d.set(8, 9, z, LAMP)
    y = 10
    while d.get(8, y, z) is None and y < 14:
        d.set(8, y, z, chain())
        y += 1
window("south", S, 5, 11, 7, 8, 8)

# ------------------------------------------------------------------------------------------------ The cold store

C1, C2, CZ1, CZ2 = 44, 53, 20, 38
d.box(C1, 1, CZ1, C2, 1, CZ2, "foundation")
d.walls(C1, 2, CZ1, C2, 10, CZ2, WHITE)
d.walls(C1, 10, CZ1, C2, 10, CZ2, LIME)
d.box(C1, 9, CZ1, C2, 9, CZ2, WHITE)
d.walls(C1 + 1, 2, CZ1 + 1, C2 - 1, 8, CZ2 - 1, lambda x, y, z: "packed_ice" if chance(x, y, z, 12) < 0.75 else "blue_ice" if chance(x, y, z, 13) < 0.4 else "snow_block")
d.box(C1 + 1, 8, CZ1 + 1, C2 - 1, 8, CZ2 - 1, lambda x, y, z: "packed_ice" if x % 3 else LAMP if z % 5 == 0 and x == 48 else "snow_block")
d.box(C1 + 2, 1, CZ1 + 2, C2 - 2, 1, CZ2 - 2, lambda x, y, z: "packed_ice" if chance(x // 2, 0, z // 2, 14) < 0.5 else "snow_block")
for z in range(CZ1, CZ2 + 1, 6):                                      # Ribs on the outside
    for y in range(1, 10):
        d.set(C2 + 1, y, z, "foundation" if y < 3 else PALE)
    d.set(C2 + 1, 10, z, slab("smooth_stone"))
# Heavy doors: one slab rolled aside, one iron door that stands open
for z in (27, 28, 29):
    for y in (2, 3, 4):
        d.box(E, y, z, C1 + 1, y, z, "air")
    d.box(E, 1, z, C1 + 1, 1, z, STEEL)
for z in (30, 31, 32):
    for y in (2, 3, 4):
        d.set(E - 1, y, z, PALE if (y, z) != (3, 31) else LIME)
d.box(E - 1, 5, 26, E - 1, 5, 33, log("polished_basalt", "z"))
for x in (48, 49):
    for z in (CZ2 - 1, CZ2):
        d.box(x, 2, z, x, 3, z, "air")
        d.set(x, 1, z, STEEL)
    for y, half in ((2, "lower"), (3, "upper")):
        d.set(x, y, CZ2, f"iron_door[facing=north,half={half},hinge={'left' if x == 48 else 'right'},open=true]")
d.box(47, 4, CZ2 + 1, 50, 4, CZ2 + 1, slab("trim"))
# Inside: crates in rows with frost on them, a snowman in the far corner
for x in (46, 47, 50, 51):
    for z in range(23, 36):
        if z in (27, 28, 29) or x in (50, 51) and z == 32:
            continue
        high = 2 + int(chance(x, 2, z // 2, 15) * 4)
        for y in range(2, high + 1):
            d.set(x, y, z, CRATES[int(chance(x // 2, y, z // 2, 16) * 5)])
        d.set(x, high + 1, z, "snow[layers=1]" if chance(x, 3, z, 15) < 0.5 else None)
for x in range(48, 50):
    for z in range(22, 36):
        if chance(x, 4, z, 15) < 0.25 and d.get(x, 2, z) is None:
            d.set(x, 2, z, "snow[layers=1]")
d.clear(46, 2, 22, 51, 6, 22)
d.clear(50, 2, 23, 51, 6, 24)
d.set(51, 2, 22, "snow_block")
d.set(51, 3, 22, "snow_block")
d.set(51, 4, 22, "carved_pumpkin[facing=south]")
d.set(50, 3, 22, "lever[face=wall,facing=west]")
d.set(51, 2, 24, "barrel[facing=up]")
d.loot(46, 2, 22, "warehouse", "east")
# The cooling machines on its roof
for z in (23, 29, 34):
    d.box(46, 11, z, 50, 12, z + 2, lambda x, y, zz: BARS if x in (46, 50) else PALE)
    for x in (47, 48, 49):
        d.box(x, 13, z, x, 13, z + 2, "iron_trapdoor[facing=north,half=bottom,open=false]" if x != 48 else slab("smooth_stone"))
d.box(51, 11, 22, 51, 11, 36, "andesite_wall")
d.box(51, 11, 21, 51, 12, 21, "andesite_wall")
for y in range(1, 11):                                                # A ladder up its back, and on to the tower's board
    d.set(49, y, CZ1 - 1, "ladder[facing=north]")
d.walls(C1, 11, CZ1, C2, 11, CZ2, slab("smooth_stone"))
d.clear(49, 11, CZ1, 49, 11, CZ1)
d.box(44, 0, 18, 53, 0, 19, "paving")
d.box(44, 1, 18, 44, 2, 19, LIME)
d.box(45, 1, 18, 45, 1, 18, WHITE)
d.loot(46, 1, 18, "tools", "south")

# ------------------------------------------------------------------------------------------------ Platform, railway

d.box(3, 1, S + 1, 53, 1, 44, lambda x, y, z: "paving" if z < 44 else "paving_2")
d.box(3, 1, 43, 53, 1, 43, lambda x, y, z: LIME if x % 4 < 2 else WHITE)
for x in range(W, E + 1, 8):
    d.set(x, 1, S + 1, "foundation")
d.box(26, 1, 44, 30, 1, 44, stairs("trim", "north"))
d.box(26, 1, 43, 30, 1, 43, "paving")
for z in range(S + 1, 45):
    d.set(2, 1, z, stairs("trim", "east"))
    d.set(54, 1, z, stairs("trim", "west"))
for x in range(5, 54, 8):                                             # The roof of the platform
    d.box(x, 2, 42, x, 7, 42, "wood_beam[axis=y]")
    d.set(x, 2, 42, "trim")
    for s, side in ((-1, "south"), (1, "north")):
        d.set(x, 7, 42 + s, stairs("wood", side, top=True))
    for s, side in ((-1, "east"), (1, "west")):
        d.set(x + s, 7, 42, stairs("wood", side, top=True))
d.box(3, 8, 42, 53, 8, 42, log("wood_beam", "x"))
for x in range(2, 55):
    for z, y, t in ((40, 9, True), (41, 9, False), (42, 8, True), (43, 9, False), (44, 9, True), (45, 10, False)):
        if d.get(x, y, z) is None:
            d.set(x, y, z, slab("roof", top=t))
    d.set(x, 9, 45, LIME if x % 6 < 3 else WHITE)
    d.set(x, 10, 45, slab("roof"))
for x in range(9, 54, 8):
    d.set(x, 8, 43, LAMP)
    d.set(x, 9, 43, slab("roof"))
for x, kind in ((12, "bench"), (34, "bench"), (45, "bench")):
    d.box(x, 2, 40, x + 2, 2, 40, stairs("wood", "north"))
stack(21, 41, 23, 42, 4, salt=7)
stack(50, 40, 52, 42, 4, salt=8)
stack(7, 41, 8, 42, 3, salt=9)
d.box(33, 2, 42, 34, 2, 42, slab("smooth_stone", top=True))           # A hand cart
d.box(33, 3, 42, 34, 3, 42, WHITE)
d.set(35, 2, 42, "iron_trapdoor[facing=east,half=bottom,open=true]")
d.set(43, 2, 41, "target")
d.set(43, 1, 42, STEEL)
d.set(43, 2, 42, "heavy_weighted_pressure_plate")


def wagon(x1, x2, closed):
    """Three wide on the track; its floor is as high as the platform."""
    d.box(x1, 1, 46, x2, 1, 48, GREY)
    for x in range(x1 + 1, x2, 1):
        if (x - x1) % 7 in (1, 2) or x2 - x in (1, 2):
            d.set(x, 1, 46, BLACK)
            d.set(x, 1, 48, BLACK)
    d.box(x1 - 1, 1, 47, x1 - 1, 1, 47, STEEL)
    d.box(x2 + 1, 1, 47, x2 + 1, 1, 47, STEEL)
    d.box(x1, 1, 45, x2, 1, 45, None)
    if closed:
        d.walls(x1, 2, 46, x2, 5, 48, lambda x, y, z: LIME if y == 4 else WHITE)
        for x in range(x1, x2 + 1, 4):
            d.box(x, 2, 46, x, 5, 46, PALE)
            d.box(x, 2, 48, x, 5, 48, PALE)
        d.box(x1, 6, 46, x2, 6, 48, slab("smooth_stone"))
        d.box(x1, 6, 47, x2, 6, 47, "smooth_stone")
        mid = (x1 + x2) // 2
        d.box(mid - 1, 2, 46, mid + 1, 4, 46, "air")
        d.box(mid + 2, 2, 45, mid + 4, 4, 45, lambda x, y, z: LIME if y == 3 else WHITE)
        d.box(mid - 1, 1, 45, mid + 1, 1, 45, "spruce_planks")
        for x in list(range(x1 + 1, mid - 2)) + list(range(mid + 3, x2)):
            high = 2 + int(chance(x, 0, 47, 17) * 3)
            d.box(x, 2, 47, x, high, 47, CRATES[int(chance(x, 1, 47, 17) * 5)])
        d.loot(mid + 2, 2, 47, "warehouse", "west")
    else:
        d.walls(x1, 2, 46, x2, 2, 48, lambda x, y, z: "spruce_fence" if (x - x1) % 3 else LIME)
        for x in range(x1 + 1, x2):
            d.set(x, 2, 47, CRATES[int(chance(x // 2, 1, 47, 18) * 5)])
            if chance(x, 2, 47, 18) < 0.6:
                d.set(x, 3, 47, CRATES[int(chance(x // 2, 3, 47, 18) * 5)])


wagon(8, 21, True)
wagon(36, 47, False)

# A raised front over the middle gate, with the sign, to be seen over the roof of the platform
d.box(21, 9, S, 35, 10, S, "wall")
for x in range(21, 36):
    high = 20 - max(0, abs(x - 28) - 4) * 2
    d.box(x, 9, S, x, high, S, "wall")
    d.set(x, high + 1, S, slab("trim") if abs(x - 28) < 5 else stairs("trim", "east" if x < 28 else "west"))
    d.set(x, high, S, "trim")
d.box(23, 11, S - 1, 33, 19, S - 1, "wall")
d.box(23, 20, S - 1, 33, 20, S - 1, slab("trim"))
for z0 in TEETH:                                                      # Cowls on the slopes, white with a lime ring
    for x in (9, 31, 39) if z0 != 32 else (9, 15, 39):
        d.set(x, 12, z0 + 4, LIME)
        d.set(x, 13, z0 + 4, WHITE)
        d.set(x, 14, z0 + 4, "iron_trapdoor[facing=north,half=bottom,open=false]")
for x in (22, 34):
    d.box(x, 10, S - 1, x, 13, S - 1, "accent")
    d.set(x, 14, S - 1, stairs("trim", "south"))
sign("south", S, 28, 11)
for x in range(23, 34):
    d.set(x, 20, S + 1, slab("trim"))

# ------------------------------------------------------------------------------------------------ Forecourt

for x in range(0, 57):
    if not 23 <= x <= 33:
        if x % 6 == 0:
            d.box(x, 1, 54, x, 2, 54, "trim_wall")
        else:
            d.set(x, 1, 54, "oak_leaves[persistent=true]" if chance(x, 1, 54, 19) < 0.85 else None)
        d.set(x, 0, 54, "grass")
for x in (23, 33):                                                    # Gate posts with the colours of the place
    d.box(x, 1, 53, x, 4, 54, "trim")
    d.box(x, 5, 53, x, 5, 54, LIME)
    d.box(x, 6, 53, x, 6, 54, slab("trim"))
    d.set(x + (1 if x == 23 else -1), 4, 53, LAMP)
for x in (24, 32):                                                    # Barriers of the crossing, up for good
    d.set(x, 1, 50, "trim")
    for y in range(2, 8):
        d.set(x, y, 50, WHITE if y % 2 else LIME)
    d.set(x, 1, 51, LAMP)
for x in range(37, 46, 2):                                            # Bicycles were left here
    d.set(x, 1, 51, BARS)
    d.set(x, 1, 52, BARS)
d.box(36, 3, 50, 46, 3, 52, slab("wood"))
for x in (36, 46):
    d.box(x, 1, 50, x, 2, 50, "wood_fence")
    d.box(x, 1, 52, x, 2, 52, "wood_fence")
d.tree(8, 1, 52, 5)
d.tree(16, 1, 53, 4, 2.0)
d.tree(51, 1, 52, 5)
for z in range(9, 40, 2):
    if d.get(0, 1, z) is None:
        d.set(0, 1, z, "oak_leaves[persistent=true]")
# The yard in the north: carts, boxes, a trough
stack(3, 2, 6, 4, 4, y=1, salt=20)
stack(12, 1, 14, 3, 3, y=1, salt=21)
stack(36, 1, 38, 3, 5, y=1, salt=22)
d.box(19, 1, 3, 21, 1, 4, "barrel[facing=up]")
d.set(20, 2, 3, "barrel[facing=up]")
for x in (1, 41):
    d.box(x, 1, 1, x, 5, 1, "trim_wall")
    d.set(x, 6, 1, LAMP)
    d.set(x, 7, 1, slab("trim"))
d.save()
