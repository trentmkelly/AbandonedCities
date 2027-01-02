"""The hall over the one place where the machine shows itself, and the cavern below it.

  Above    a hall under one great arch, its crane over an open shaft, a balcony for visitors, spare magnets, a model of the fields
  Shaft    stairs along its walls, down to the top gallery | East  a closed stairwell with a door on every level
  Cavern   44 long, 37 wide, 32 high. The detector lies along x, its axis on layer -29, z 28. Its east end is drawn back: one walks into the gap, and through its heart
  Levels   -44 floor, tanks, pumps | -38 counting room | -32 the ring, the rails, a platform, the way through the machine | -26 control gallery | -20 top gallery, a bridge onto its back

  x  0 tunnel | 6 west bay | 10 end cap | 14 barrel, parted at 23 | 35 gap | 41 the other end cap, on its carriage | 46 east bay | 50 tunnel, stairwell
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ring_kit import *
from kit import Design

d = Design("ring_hall", "Ring hall", size=61, world="site")
AY, AZ = -29, 28                                                  # the axis of the machine
LEVELS = [-38, -32, -26, -20]
FLOOR = -44

# ------------------------------------------------------------------------------------------------ Everything that is hollow under the ground

hollow = {}


def room(x1, y1, z1, x2, y2, z2, lining):
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                hollow.setdefault((x, y, z), lining)


def crown(z):
    """The highest layer of air under the vault of the cavern."""
    return -19 + round(7 * math.sqrt(max(0, 1 - ((z - AZ) / 19) ** 2)))


def rock(x, y, z):
    if y <= FLOOR:
        return SMOOTH
    if (x - 9) % 8 == 0 and 5 < x < 50 or z in (16, 24, 32, 40) and x in (5, 50):
        return PALE
    return GREY if y < -41 else CYAN if y in (-41, -18) and z in (9, 47) else WHITE


def plain(x, y, z):
    return WHITE


def tunnel(x, y, z):
    return PALE if x % 6 == 2 else SMOOTH


for z in range(10, 47):
    room(6, -43, z, 49, crown(z), z, rock)
room(0, -31, 27, 5, -27, 33, tunnel)
room(50, -31, 27, 60, -27, 33, tunnel)
room(33, -16, 19, 47, -1, 37, lambda x, y, z: CYAN if y in (-2, -9) else PALE if (x + z) % 6 == 2 else WHITE)
room(51, -43, 36, 55, -1, 42, lambda x, y, z: CYAN if y in (-41, -35, -29, -23, -17, -11, -5) else WHITE)
room(16, -25, 48, 37, -19, 53, plain)                             # control gallery
room(39, -25, 48, 48, -22, 53, plain)                             # the room behind it
room(14, -37, 48, 41, -34, 52, lambda x, y, z: PALE)              # counting room
room(11, -43, 3, 43, -39, 9, lambda x, y, z: PALE)                # tanks
for (x, y, z), lining in hollow.items():
    d.set(x, y, z, "air")
for (x, y, z), lining in hollow.items():
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                at = (x + a, y + b, z + c)
                if at not in hollow and at not in d.blocks and 0 <= at[0] < 61 and at[1] < 0:
                    d.set(*at, lining(*at))

# ------------------------------------------------------------------------------------------------ The cavern

for x in range(6, 50):                                            # its floor
    for z in range(10, 47):
        d.set(x, FLOOR, z, STEEL if (x // 3 + z // 3) % 2 else SMOOTH)
for z in (13, 43):
    d.box(9, FLOOR, z, 46, FLOOR, z, CYAN)
for x in (9, 46):
    d.box(x, FLOOR, 13, x, FLOOR, 43, CYAN)
d.box(11, FLOOR, 3, 43, FLOOR, 9, STEEL)


def deck(x1, z1, x2, z2, y, edge=()):
    """Gratings in a frame. Lamps lie in the frame."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            border = x in (x1, x2) or z in (z1, z2)
            d.set(x, y, z, (LAMP if (x + 2 * z) % 6 == 0 and (x, z) not in ((x1, z1),) and not (x1 == 6 and x == 6) else "smooth_stone_slab[type=top]") if border else MESH)


def rail(x1, z1, x2, z2, y):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, y, z, "andesite_wall" if (x + z) % 16 == 0 else BARS)


def gate(x1, z1, x2, z2, y):
    d.dig(x1, y, z1, x2, y, z2)


for y in LEVELS:
    for z in (10, 44):
        deck(6, z, 49, z + 2, y)
    if y == -32:
        deck(6, 13, 9, 43, y), deck(46, 13, 49, 43, y)
        d.box(6, y, 41, 49, y, 43, SMOOTH)
        rail(10, 41, 45, 41, y + 1)
        rail(10, 12, 45, 12, y + 1)
        rail(9, 13, 9, 41, y + 1), rail(46, 13, 46, 41, y + 1)
    else:
        deck(6, 13, 8, 43, y), deck(47, 13, 49, 43, y)
        rail(8, 12, 47, 12, y + 1), rail(8, 44, 47, 44, y + 1)
        rail(8, 12, 8, 44, y + 1), rail(47, 12, 47, 44, y + 1)
    for x in range(9, 48, 8):                                     # what holds them up
        for z in (12, 44):
            d.box(x, y - 5, z, x, y - 1, z, "andesite_wall")
            d.set(x, y, z, STEEL)
            d.set(x, y - 1, 10 if z == 12 else 46, stairs("polished_andesite", "north" if z == 12 else "south", top=True))
            d.set(x, y - 1, 11 if z == 12 else 45, slab("polished_andesite", top=True))
    for z in (16, 24, 32, 40):
        for x in (6, 49):
            d.set(x, y - 1, z, stairs("polished_andesite", "west" if x == 6 else "east", top=True))
for y in LEVELS:                                                  # a ladder in the corner, for those in a hurry
    d.set(6, y, 46, "air")
d.box(6, -43, 46, 6, -20, 46, "ladder[facing=east]")
d.box(5, -43, 46, 5, -19, 46, PALE)

# One long stair along the north wall, from the floor to the top
for i, y in enumerate([FLOOR] + LEVELS[:-1]):
    x = 12 + i * 8
    flight(d, x, y + 1, 13, "east", 6, width=2)
    deck(x + 6, 13, x + 7, 14, y + 6)
    gate(x + 6, 12, x + 7, 12, y + 7)
    d.box(x + 6, y + 7, 15, x + 7, y + 7, 15, BARS)
    for n in range(6):
        if n:
            d.set(x + n, y + 1 + n, 15, BARS)
        d.set(x + n, y + 2 + n, 15, BARS)
    d.box(x + 8, y + 7, 13, x + 8, y + 7, 14, None)
    for a in (x + 6, x + 7):
        for z in (13, 14):
            if a == x + 7:
                d.box(a, y, z, a, y + 5, z, None)
    d.set(x + 7, y + 5, 15, LAMP), d.set(x + 7, y + 6, 15, STEEL)
d.box(44, -19, 13, 44, -19, 15, BARS)
for i in range(4):                                                # the landings hang on rods
    d.box(19 + i * 8, LEVELS[i] + 2, 15, 19 + i * 8, crown(15), 15, chain())

# ------------------------------------------------------------------------------------------------ The detector

SKINS = [  # from, to, block, how deep this ring lies back in the gap
    (3.4, 4.4, None, -1), (4.4, 5.4, "waxed_cut_copper", 3), (5.4, 6.4, COPPER, 3), (6.4, 7.4, "light_blue_stained_glass", 2), (7.4, 8.4, WHITE, 2),
    (8.4, 9.4, GREY, 1), (9.4, 10.4, PALE, 1), (10.4, 11.4, CYAN, 0)]


def ring_of(r):
    return next((each for each in SKINS if each[0] < r <= each[1]), None)


def block_at(y, z):
    """What the machine is made of at this distance from its axis, and the ring it belongs to."""
    r, angle = math.hypot(y - AY, z - AZ), math.degrees(math.atan2(y - AY, z - AZ)) % 30
    each = ring_of(r)
    if not each:
        return None, None
    block = each[2]
    spoke = min(angle, 30 - angle) * math.pi / 180 * r < 0.5
    if r > 7.4 and spoke:
        block = DARK
    elif each[0] == 8.4 and abs(angle - 15) * math.pi / 180 * r < 0.8:
        block = LAMP
    elif each[0] == 4.4 and (y + z) % 2:
        block = "yellow_concrete"                                 # gold where one can touch it
    return block, each


def tube_at(x, y, z):
    """The innermost tube: lamps, glass and gold, as one sees them from inside."""
    if 19 <= x <= 27:
        return "gold_block" if x in (19, 27) else LAMP if (x + y + z) % 2 else "cyan_stained_glass"
    return PALE if x % 4 == 2 else LAMP if x % 4 == 0 and (y + z) % 2 else "light_blue_stained_glass"


def segment(x1, x2, open_west=False, open_east=False, nose=False):
    for y in range(AY - 12, AY + 13):
        for z in range(AZ - 12, AZ + 13):
            block, each = block_at(y, z)
            if not each:
                continue
            a, b = x1, x2
            if open_east:
                b -= each[3]
            if nose:
                a -= {3: 2, 2: 1}.get(each[3], 0)
            for x in range(a, b + 1):
                face = open_east and x == b or nose and x == a
                d.set(x, y, z, tube_at(x, y, z) if each[2] is None else "gold_block" if face and block == "yellow_concrete" else block)


segment(10, 13)
segment(14, 33, open_east=True)
segment(41, 45, nose=True)
drum(d, 23, 24, AY, AZ, 4.4, 12.5, "air")                         # where the two halves of the barrel part
for x in (10, 14, 18, 22, 25, 29, 33, 41, 45):                    # ribs
    drum(d, x, x, AY, AZ, 11.4, 12.4, PALE)
for x in (13,):
    drum(d, x, x, AY, AZ, 10.4, 11.4, DARK)
for x, y, z in [at for at, block in d.blocks.items() if block == LAMP and 10 <= at[0] <= 45 and math.hypot(at[1] - AY, at[2] - AZ) < 11]:
    if all((d.get(*at) or "air") not in ("air",) for at in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1))) and math.hypot(y - AY, z - AZ) > 4.4:
        d.set(x, y, z, GREY)                                      # nobody would ever see it

# What it stands on
for x1, x2 in ((11, 12), (15, 17), (19, 21), (26, 28), (30, 32), (42, 44)):
    for z in list(range(17, 22)) + list(range(35, 40)):
        low = next(y for y in range(-43, -20) if (d.get(x1, y, z) or "air") != "air")
        for y in range(-43, low):
            if x1 == 42 and y == -43:
                d.box(x1, y, z, x2, y, z, "polished_deepslate" if z in (18, 20, 36, 38) else None)
            else:
                d.box(x1, y, z, x2, y, z, CYAN if y in (low - 1, -40) else PALE if y > -43 else STEEL)
for z in (18, 20, 36, 38):                                        # the rails on which the end was drawn back, and the rods that did it
    d.box(34, -43, z, 48, -43, z, slab("polished_deepslate"))
    d.box(42, -43, z, 44, -43, z, DARK)
for z in (19, 37):
    d.box(33, -42, z, 41, -42, z, chain("x"))
    d.box(48, -43, z - 1, 48, -42, z + 1, CYAN), d.set(47, -42, z, "grindstone[face=wall,facing=west]")

# The pipe in which everything ran: thick in the tunnel, thin in here, and broken off in the very middle
d.box(6, AY, AZ, 20, AY, AZ, "quartz_pillar[axis=x]")
d.box(26, AY, AZ, 49, AY, AZ, "quartz_pillar[axis=x]")
d.set(20, AY, AZ, "gold_block"), d.set(26, AY, AZ, "gold_block")
for x in (16, 30, 43):
    d.box(x, AY + 1, AZ, x, AY + 2, AZ, chain())
d.box(10, -32, 27, 45, -32, 29, GRATE)                            # the way through
d.box(14, -32, 27, 34, -32, 27, CUT), d.box(14, -32, 29, 34, -32, 29, CUT)
d.box(9, -32, 27, 9, -32, 29, GRATE), d.box(46, -32, 27, 46, -32, 29, GRATE)
gate(9, 27, 9, 29, -31), gate(46, 27, 46, 29, -31)
for x1, x2, side in ((0, 5, 1), (50, 60, -1)):
    for x in range(x1, x2 + 1):
        body = PALE if x % 6 in (2, 3) else CYAN
        for y in (-30, -29, -28):
            for z in (27, 28, 29):
                corner = y != -29 and z != 28
                d.set(x, y, z, stairs("polished_andesite", "south" if z == 27 else "north", top=y == -30) if corner and x % 6 not in (2, 3) else body)
        if x % 6 in (2, 3):
            d.box(x, -31, 27, x, -31, 29, STEEL)
    d.box(5 if side == 1 else 50, -31, 27, 5 if side == 1 else 50, -27, 29, lambda x, y, z: PALE if (y, z) != (-29, 28) else "quartz_pillar[axis=x]")

# Its innermost point. Somebody used to sit here
d.box(22, -31, 30, 22, -27, 30, PALE)
d.set(21, -31, 26, stairs("wood", "west")), d.set(22, -31, 26, "potted_blue_orchid"), d.set(25, -31, 30, "candle[candles=3,lit=false]")

# The bridge through the gap, from one side of the cavern to the other
d.box(36, -32, 13, 37, -32, 40, GRATE)
gate(36, 12, 37, 12, -31), gate(36, 41, 37, 41, -31)
for x in (35, 38):
    for z in range(13, 41):
        if (d.get(x, -32, z) or "air") == "air" and not (x == 38 and z == 25):
            d.set(x, -32, z, LAMP if z % 5 == 0 else "smooth_stone_slab[type=top]")
            d.set(x, -31, z, BARS)
d.set(38, -32, 23, "air"), d.set(38, -31, 23, "air")              # and a ladder from it down to the floor
d.box(38, -43, 23, 38, -32, 23, "ladder[facing=west]"), d.box(39, -43, 23, 39, -33, 23, STEEL)
d.set(39, -32, 23, STEEL), d.set(39, -31, 23, BARS)

# Up to its back, and down between the halves
for i, y in enumerate((-19, -18, -17)):
    d.box(20, y, 13 + i, 21, y, 13 + i, stairs("polished_andesite", "south"))
    for x in (19, 22):
        d.set(x, y, 13 + i, STEEL), d.set(x, y + 1, 13 + i, BARS)
gate(20, 12, 21, 12, -19)
d.box(20, -17, 16, 21, -17, 26, GRATE)
for x in (19, 22):
    d.box(x, -17, 16, x, -17, 25, "smooth_stone_slab[type=top]"), d.box(x, -16, 16, x, -16, 25, BARS)
d.box(14, -17, 27, 33, -17, 30, GRATE)
d.box(14, -17, 26, 33, -17, 26, lambda x, y, z: LAMP if x % 5 == 2 else "smooth_stone_slab[type=top]")
d.box(14, -17, 31, 33, -17, 31, lambda x, y, z: LAMP if x % 5 == 2 else "smooth_stone_slab[type=top]")
d.box(14, -16, 26, 33, -16, 26, BARS), d.box(14, -16, 31, 33, -16, 31, BARS)
d.box(14, -16, 27, 14, -16, 30, BARS), d.box(33, -16, 27, 33, -16, 30, BARS)
gate(20, 26, 21, 26, -16)
for y in range(-31, -16):
    d.set(23, y, 30, "ladder[facing=east]")
    if (d.get(22, y, 30) or "air") == "air":
        d.set(22, y, 30, PALE)
d.set(24, -17, 30, "air"), d.set(24, -26, 30, "air")
for y in (-20, -23):
    d.set(24, y, 28, LAMP) if d.get(24, y, 28) is None else None

# Cables, in bundles, from its back to the galleries
for x in (16, 20, 27, 31):
    for n, (y, z) in enumerate(((-21, 36), (-21, 37), (-21, 38), (-21, 39), (-21, 40), (-21, 41), (-21, 42), (-21, 43))):
        d.set(x, y - (1 if 2 <= n <= 5 else 0), z, ["black_wool", "orange_wool", "gray_wool", "cyan_wool"][(x // 2) % 4])
        d.set(x + 1, y - (1 if 2 <= n <= 5 else 0), z, "gray_wool")

# ---- The track, and its platform
track(d, [(0, 33), (8, 33), (8, 42), (47, 42), (47, 33), (60, 33)], -31, every=5, bed=STEEL, start=3)
d.box(10, -32, 43, 45, -32, 43, CYAN)
for x in (17, 29):                                                # benches, lockers, a phone
    for a in range(x, x + 3):
        d.set(a, -31, 46, stairs("smooth_quartz", "south"))
for i, x in enumerate((21, 22, 23, 33, 34)):
    locker(d, x, -31, 46, "north", i)
phone(d, 25, -30, 46, "north")
d.box(13, -31, 46, 14, -30, 46, "barrel[facing=north]"), d.set(13, -29, 46, "barrel[facing=up]")
d.loot(39, -31, 46, "tools", "north")
for x in (12, 20, 28, 36, 44):
    d.set(x, -27, 45, LAMP)

# ---- The floor: what makes it cold, what sucks it empty
for z in (5,):
    for x1, x2 in ((13, 21), (24, 32)):
        drum(d, x1, x2, -41, z, -1, 2.3, WHITE)
        for x in (x1, x2):
            drum(d, x, x, -41, z, -1, 1.5, PALE)
        for x in (x1 + 1, x2 - 1):
            drum(d, x, x, -41, z, 1.5, 2.4, CYAN)
        d.box((x1 + x2) // 2, -39, 7, (x1 + x2) // 2, -39, 10, CUT)
for x in (35, 38, 41):
    d.box(x, -43, 4, x + 1, -43, 6, STEEL), d.box(x, -42, 4, x + 1, -42, 5, COPPER), d.set(x, -42, 6, "grindstone[face=floor,facing=north]"), d.set(x + 1, -42, 6, lever("floor"))
    d.box(x, -41, 4, x, -40, 4, CUT)
d.box(34, -40, 4, 43, -40, 4, CUT)
d.box(11, -43, 3, 11, -42, 9, lambda x, y, z: "barrel[facing=east]" if (y + z) % 3 else PALE)
for x in (14, 22, 30, 38):
    d.set(x, -38, 6, LAMP)
for x, z, side in ((11, 44, "north"), (12, 44, "north"), (13, 44, "north"), (25, 44, "north"), (26, 44, "north"), (27, 44, "north"), (28, 44, "north")):
    d.box(x, -43, z + 1, x, -41, z + 1, [PALE, CYAN, PALE][x % 3]), d.set(x, -42, z, [lever("wall", side), flap(side), button("wall", side)][x % 3])
d.box(33, -43, 45, 36, -43, 46, "barrel[facing=up]"), d.box(34, -42, 46, 35, -42, 46, "barrel[facing=north]"), d.loot(38, -43, 46, "warehouse", "north")
for x, z in ((20, 28), (29, 28)):                                 # a creeper lies under the barrel: somebody worked here, on his back
    d.set(x, -43, z, "light_gray_carpet"), d.set(x + 1, -43, z, "light_gray_carpet")
d.set(22, -43, 27, "barrel[facing=up]"), d.set(22, -42, 27, "flower_pot")

for x, z in ((8, 17), (48, 33)):                                  # towers on wheels, to reach its sides
    for a in (x - 1, x + 1):
        for c in (z, z + 2):
            d.box(a, -43, c, a, -40, c, BARS)
    d.box(x - 1, -39, z, x + 1, -39, z + 2, "spruce_slab[type=top]")
    d.box(x, -43, z + 1, x, -40, z + 1, "ladder[facing=north]"), d.box(x, -43, z + 2, x, -40, z + 2, "spruce_planks")
    d.set(x, -39, z + 1, "ladder[facing=north]"), d.set(x - 1, -38, z + 2, "barrel[facing=up]") if x == 8 else None
d.box(24, -43, 42, 24, -43, 42, "barrel[facing=up]"), d.set(23, -43, 42, CYAN), d.set(23, -42, 42, "flower_pot")
d.box(39, -43, 40, 41, -43, 41, "spruce_slab[type=bottom]"), d.box(40, -42, 40, 41, -42, 41, None)

# ------------------------------------------------------------------------------------------------ Rooms in the rock

# The control gallery: a long window onto the machine
d.box(16, -26, 48, 37, -26, 53, lambda x, y, z: "cyan_terracotta" if z in (48, 53) or x in (16, 37) else PALE)
d.box(17, -24, 47, 32, -21, 47, lambda x, y, z: STEEL if x in (22, 27) else "glass")
d.dig(34, -25, 47, 35, -23, 47)
d.box(16, -18, 48, 37, -18, 53, lambda x, y, z: LAMP if z in (50, 51) and x % 4 in (1, 2) else WHITE)
for x in range(18, 32):                                           # the front desk
    d.set(x, -25, 49, CYAN if x % 5 == 0 else "smooth_quartz")
    if x not in (24, 25):
        d.set(x, -24, 49, [stairs("polished_blackstone", "north"), lever("floor", "north"), button("floor", "north"), "stone_pressure_plate", stairs("polished_blackstone", "north")][x % 5])
    if x % 3 == 0:
        d.set(x, -25, 51, stairs("dark_oak", "south"))
d.box(24, -25, 49, 25, -25, 49, CYAN)                             # and in its middle the switch
d.set(24, -24, 49, lever("floor", "north")), d.set(25, -24, 49, LAMP)
d.mark(24, -24, 49, "switch", None, 0)
d.box(16, -25, 54, 37, -19, 54, lambda x, y, z: "black_concrete" if 18 <= x <= 35 else PALE)
for cx in (27,):                                                  # the ring on the wall. Each lamp is a shed
    for i in range(24):
        a = math.radians(15 * i)
        d.set(round(cx + 3 * math.sin(a)), round(-22 + 3 * math.cos(a)), 54, LAMP)
    d.set(cx, -25, 54, CYAN)
for cx in (20, 34):                                               # curves
    for i, h in enumerate((-24, -23, -21, -23, -24)):
        d.set(cx - 2 + i if cx == 20 else cx - 3 + i, h, 54, "light_blue_concrete" if cx == 20 else "yellow_concrete")
for x in (17, 18, 19, 22, 23):
    d.set(x, -25, 53, "smooth_quartz_slab[type=top]"), d.set(x, -24, 53, ["flower_pot", "stone_pressure_plate", "candle[candles=1,lit=false]"][x % 3])
d.set(36, -25, 53, "bookshelf"), d.set(36, -24, 53, "bookshelf"), d.set(37, -25, 53, "bookshelf")
d.loot(16, -25, 50, "office", "east"), phone(d, 16, -23, 52, "east")
# Behind it: a kitchen, a sofa, a bunk, darts
d.box(39, -26, 48, 48, -26, 53, "wood")
d.dig(38, -25, 50, 38, -23, 51), d.dig(42, -25, 47, 43, -23, 47)
d.box(39, -25, 54, 48, -22, 54, "yellow_terracotta")
d.box(44, -25, 53, 46, -25, 53, stairs("wood", "south"))
d.set(39, -25, 53, "furnace[facing=north]"), d.set(40, -25, 53, "cauldron"), d.set(41, -25, 53, "smooth_quartz_slab[type=top]"), d.set(41, -24, 53, "flower_pot")
d.set(39, -23, 53, "spruce_trapdoor[facing=north,half=top,open=false]")
d.box(45, -25, 51, 45, -25, 51, "wood_fence"), d.set(45, -24, 51, "stone_pressure_plate")
d.set(49, -23, 51, "target"), d.set(48, -23, 50, button("wall", "west"))
d.box(41, -25, 50, 42, -25, 50, "wood_slab[type=top]"), d.set(41, -24, 50, "flower_pot"), d.set(42, -24, 50, "cake")
d.set(41, -25, 49, stairs("wood", "north")), d.set(43, -25, 50, stairs("wood", "east")), d.box(44, -25, 52, 46, -25, 52, "orange_carpet"), d.set(48, -25, 52, "barrel[facing=west]"), d.set(48, -24, 52, "potted_cactus")
d.bed(48, -25, 48, "south", "cyan"), d.set(47, -25, 48, "barrel[facing=up]"), d.set(47, -24, 48, "candle[candles=2,lit=false]")
d.loot(39, -25, 48, "kitchen", "east")
d.box(41, -21, 50, 44, -21, 51, LAMP)

# The counting room: rows of racks
d.box(14, -38, 48, 41, -38, 52, lambda x, y, z: "white_concrete" if (x + z) % 2 else PALE)
for a, b in ((16, 17), (38, 39)):
    d.dig(a, -37, 47, b, -35, 47)
for x in range(19, 37, 3):
    for z in (49, 50, 51, 52):
        d.box(x, -37, z, x, -35, z, GREY)
        d.set(x, -36 + (x + z) % 2, z, LAMP if (x + z) % 3 else "observer[facing=east]")
        d.set(x + 1, -37 + (x * z) % 3, z, [flap("east"), lever("wall", "east"), button("wall", "east")][(x + z) % 3])
    d.set(x, -33, 48, LAMP)
d.loot(41, -37, 52, "books", "north"), d.set(40, -37, 52, "smooth_quartz_slab[type=top]"), d.set(40, -36, 52, "flower_pot")
d.set(14, -37, 52, "barrel[facing=up]"), d.set(14, -37, 51, stairs("wood", "west"))

# ---- The closed stairwell
d.box(53, -43, 38, 53, 0, 40, CYAN)
for y in [FLOOR] + LEVELS + [-14, -8]:
    d.box(51, y + 6, 36, 55, y + 6, 37, SMOOTH)
    d.box(51, y + 3, 41, 55, y + 3, 42, SMOOTH)
    flight(d, 52, y + 1, 38, "south", 3, width=2, under="polished_andesite", room=3)
    flight(d, 54, y + 4, 40, "north", 3, width=2, under="polished_andesite", room=3)
    d.set(53, y + 7, 42, LAMP) if y < -8 else None
    if y <= -20:
        d.dig(50, y + 1, 36, 50, y + 3, 37)
        d.set(50, y + 4, 36, LAMP), d.set(50, y + 4, 37, LAMP)
d.box(51, FLOOR, 36, 55, FLOOR, 42, SMOOTH)
for y in (-14, -8):                                               # two landings without a door: somebody put a bench there
    d.set(55, y + 1, 36, stairs("smooth_quartz", "east")), d.set(55, y + 1, 37, stairs("smooth_quartz", "east"))
    phone(d, 51, y + 2, 36, "east")
d.box(53, -2, 36, 53, -2, 37, SMOOTH)
flight(d, 52, -1, 38, "south", 2, width=2, room=3)

# ------------------------------------------------------------------------------------------------ The hall: ground and arch

d.box(0, 0, 0, 60, 0, 60, "grass")
d.box(3, 0, 0, 57, 0, 6, "cobbles")
d.box(0, 0, 47, 60, 0, 49, "paving")
d.box(25, 0, 47, 35, 0, 60, "paving"), d.box(26, 0, 50, 26, 0, 60, "paving_2"), d.box(34, 0, 50, 34, 0, 60, "paving_2")
d.box(0, 0, 33, 4, 0, 36, "paving"), d.box(0, 0, 37, 2, 0, 48, "paving"), d.box(58, 0, 0, 58, 0, 48, "paving")
SHAFT = (33, 19, 47, 37)


def over_shaft(x, z):
    return 33 <= x <= 47 and 19 <= z <= 37


def in_well(x, z):
    return 51 <= x <= 55 and 36 <= z <= 39


for x in range(3, 58):
    for z in range(7, 45):
        if over_shaft(x, z):
            d.set(x, 0, z, "air")
        elif in_well(x, z):
            d.set(x, 0, z, "air")
        else:
            edge = 32 <= x <= 48 and 18 <= z <= 38
            d.set(x, 0, z, CYAN if edge else STEEL if x % 6 == 0 or z % 6 == 1 else SMOOTH)
            if x > 50 and 35 < z < 43:
                d.set(x, -1, z, None)
    for z in (7, 44):
        d.set(x, 0, z, "foundation")
flight(d, 52, -1, 38, "south", 2, width=2, room=3)
d.box(51, 0, 40, 55, 0, 42, SMOOTH)


def inside(x, y, a, b):
    return y >= 0 and ((x - 30) / a) ** 2 + (y / b) ** 2 <= 1


RIBS = [5, 13, 21, 29, 37, 45]
for z in range(5, 47):
    rib = z in RIBS or z - 1 in RIBS
    for x in range(0, 61):
        for y in range(1, 33):
            if inside(x, y, 27.5, 29.4) and not inside(x, y, 25.6, 27.5):
                outer = not (inside(x - 1, y, 27.5, 29.4) and inside(x + 1, y, 27.5, 29.4) and inside(x, y + 1, 27.5, 29.4))
                light = not rib and (8 <= abs(x - 30) <= 12) and 8 <= z <= 43
                d.set(x, y, z, "glass" if light else "foundation" if y < 3 else "roof" if outer or not 8 <= z <= 43 else WHITE)
            elif rib and inside(x, y, 28.9, 30.8) and not inside(x, y, 27.5, 29.4):
                d.set(x, y, z, "trim" if y > 2 else "foundation")
            elif rib and z in RIBS and 8 < z < 44 and inside(x, y, 25.6, 27.5) and not inside(x, y, 24.6, 26.5):
                d.set(x, y, z, PALE)
    if not rib:                                                   # half steps make the curve softer
        for x in range(4, 57):
            top = max((y for y in range(1, 33) if inside(x, y, 27.5, 29.4)), default=0)
            exact = 29.4 * math.sqrt(max(0, 1 - ((x - 30) / 27.5) ** 2))
            if exact - top > 0.45 and top > 12 and not 8 <= abs(x - 30) <= 12:
                d.set(x, top + 1, z, slab("roof"))
for z in RIBS:                                                    # feet
    for x, s in ((1, "east"), (59, "west")):
        d.box(x, 1, z, x, 3, z + 1, "foundation"), d.box(x, 4, z, x, 4, z + 1, stairs("trim", s))

# The ridge: a walk along the top
d.box(29, 30, 7, 31, 30, 44, None)
for z in range(7, 45):
    for x in (28, 32):
        y = 30 if not (z in RIBS or z - 1 in RIBS) else 31
        low = next(yy for yy in range(32, 20, -1) if (x, yy, z) in d.blocks and not d.blocks[x, yy, z].endswith("slab[type=bottom]")) + 1
        d.set(x, low, z, "trim_wall" if z % 8 == 1 else BARS)
for z in (10, 18, 26, 34, 42):
    for x in (27, 33):
        low = next(yy for yy in range(32, 20, -1) if (x, yy, z) in d.blocks and d.blocks[x, yy, z] == "roof")
        d.set(x, low + 1, z, LAMP)

# ---- The two fronts
def front(z, out, glazed):
    for x in range(4, 57):
        for y in range(1, 29):
            if not inside(x, y, 25.6, 27.5):
                continue
            mullion = (x - 30) % 6 == 3 and abs(x - 30) > 3 or y in (7, 13, 19, 25)
            if y <= 7:
                d.set(x, y, z, "foundation" if y < 3 else "wall" if y < 7 else "trim")
            elif glazed(x, y):
                d.set(x, y, z, "trim" if mullion else "glass")
                if mullion and (x - 30) % 6 == 3 and (out < 0 or abs(x - 30) > 11):
                    d.set(x, y, z + out, "accent")
            else:
                d.set(x, y, z, "wall")
            if y < 7 and (x - 30) % 6 == 3 and abs(x - 30) > 3:
                d.set(x, y, z + out, "accent")
            if y == 7 and inside(x, y + 1, 25.6, 27.5):
                d.set(x, y, z + out, stairs("trim", "north" if out > 0 else "south", top=True))


front(44, 1, lambda x, y: True)
front(7, -1, lambda x, y: math.hypot(x - 30, y - 17) < 5.5)
sign(lambda a, y, block: [d.set(a, y, 45, block), d.set(a, y, 46, block)], 26, 17, r=6, gap=8)
for x in (26, 34):                                                # held by rods
    d.box(x, 24, 45, x, 25, 45, "trim"), d.box(x, 10, 45, x, 8, 45, "accent")
hoop(d, 30, 17, 6, 6, 4.6, 6.4, "trim")
# Windows on the ground floor, doors
for x1, x2 in ((10, 14), (16, 20), (40, 44), (46, 48)):
    d.box(x1, 3, 44, x2, 5, 44, "glass_pane"), d.box(x1, 2, 45, x2, 2, 45, slab("trim", top=True))
d.dig(28, 1, 44, 32, 4, 44)
d.box(27, 5, 44, 33, 6, 44, "glass"), d.box(27, 1, 44, 27, 6, 44, "trim"), d.box(33, 1, 44, 33, 6, 44, "trim")
for x in (28, 32):
    d.box(x, 1, 44, x, 4, 44, "glass_pane")
d.box(26, 5, 45, 34, 5, 49, "trim"), d.box(25, 6, 45, 35, 6, 50, slab("trim"))
d.box(28, 5, 46, 32, 5, 48, lambda x, y, z: LAMP if (x + z) % 2 == 0 else "trim")
for x in (26, 34):
    d.box(x, 1, 49, x, 4, 49, "accent")
# North: the great sliding door, left ajar
d.box(19, 1, 7, 41, 12, 7, lambda x, y, z: CYAN if y in (9, 10) else PALE if x % 4 else GREY)
d.box(18, 1, 6, 18, 13, 6, "accent"), d.box(42, 1, 6, 42, 13, 6, "accent"), d.box(18, 13, 6, 42, 13, 6, "trim")
d.clear(32, 1, 7, 36, 11, 7)
d.box(36, 1, 6, 41, 12, 6, lambda x, y, z: CYAN if y in (9, 10) else PALE if x % 4 else GREY)
d.box(19, 14, 6, 41, 14, 6, slab("trim"))
for x in (22, 38):
    d.set(x, 15, 6, LAMP)
# West: the door towards the offices
d.box(2, 1, 32, 5, 5, 36, "trim"), d.box(1, 6, 32, 5, 6, 36, slab("trim")), d.clear(2, 1, 33, 6, 3, 35)
d.box(3, 4, 33, 4, 4, 35, LAMP)
d.mark(0, 1, 34, "path", "west")

# ------------------------------------------------------------------------------------------------ Inside the hall

# Crane: two rails on corbels, a bridge one can walk on, a hook
for x in (10, 50):
    d.box(x, 11, 8, x, 11, 43, GREY), d.box(x, 10, 8, x, 10, 43, PALE)
    for z in RIBS[1:-1]:
        d.box(x, 1, z, x, 9, z, PALE), d.box(x, 1, z, x, 1, z, STEEL), d.set(x, 8, z, CYAN)
        d.set(x + (1 if x == 10 else -1), 9, z, stairs("polished_andesite", "west" if x == 10 else "east", top=True))
d.box(11, 11, 8, 13, 11, 43, lambda x, y, z: MESH if x == 12 else "smooth_stone_slab[type=top]" if x == 11 else STEEL if z % 4 else LAMP)
d.box(13, 12, 10, 13, 12, 43, BARS)
d.box(11, 11, 8, 32, 11, 9, lambda x, y, z: STEEL if z == 9 else MESH)
d.box(14, 12, 10, 32, 12, 10, None), d.box(14, 12, 9, 32, 12, 9, BARS), d.set(13, 12, 9, BARS), d.set(32, 12, 8, BARS)
d.set(13, 12, 9, BARS), d.set(13, 12, 10, BARS)
for z in (25, 31):
    d.box(9, 12, z, 51, 12, z, "yellow_concrete"), d.box(9, 11, z, 51, 11, z, lambda x, y, zz: None if x in (10, 50) or 11 <= x <= 13 else "yellow_concrete")
    d.box(14, 13, z, 49, 13, z, BARS)
d.box(9, 12, 26, 51, 12, 30, lambda x, y, z: MESH if x % 6 else "yellow_concrete")
for z, s in ((32, "north"), (24, "south")):                       # up onto it and down again, where it crosses the catwalk
    d.box(11, 12, z, 12, 12, z, stairs("polished_andesite", s))
d.clear(13, 12, 26, 13, 12, 30), d.box(13, 12, 26, 13, 12, 30, MESH)
for x in (9, 51):
    d.box(x, 12, 25, x, 12, 31, GREY)
    d.box(x, 13, 25, x, 13, 31, BARS)
d.box(38, 13, 27, 42, 13, 29, PALE), d.box(39, 14, 27, 41, 14, 29, CYAN), d.set(40, 15, 28, LAMP), d.box(38, 14, 28, 38, 14, 28, slab("polished_deepslate"))
d.box(40, 11, 27, 40, 11, 29, DARK)
for z in (27, 29):
    d.box(40, 10, z, 40, 10, z, chain())
d.set(40, 11, 28, DARK), d.set(40, 10, 28, DARK)
# What hangs on it: a slice of the machine
CX, CY = 40, 4
for lo, hi, block in ((5.4, 6.4, CYAN), (4.4, 5.4, COPPER), (3.4, 4.4, "waxed_cut_copper"), (2.4, 3.4, WHITE)):
    hoop(d, CX, CY, 27, 29, lo, hi, block)
hoop(d, CX, CY, 28, 28, 5.4, 6.4, PALE)
for i in range(8):
    a = math.radians(45 * i + 22.5)
    for z in (27, 29):
        d.set(round(CX + 4.9 * math.sin(a)), round(CY + 4.9 * math.cos(a)), z, LAMP)

# The shaft: a railing, and stairs along its walls down to the top gallery
for x in range(32, 49):
    for z in range(18, 39):
        if (x in (32, 48) or z in (18, 38)):
            d.set(x, 1, z, "andesite_wall" if (x + z) % 12 == 2 else BARS)
d.clear(32, 1, 19, 32, 1, 20)
d.box(33, 0, 19, 34, 0, 20, SMOOTH), d.box(33, -1, 19, 34, -1, 20, STEEL)
d.box(33, 1, 21, 34, 1, 21, BARS), d.box(33, 0, 21, 34, 0, 21, STEEL)


def descend(x, z, side, top, n):
    """Steps going down towards `side`, two wide, with a railing over the drop."""
    dx, dz = SIDES[side]
    for i in range(n):
        for w in (0, 1):
            a, c = x + dx * i + (w if dz else 0), z + dz * i + (w if dx else 0)
            d.set(a, top - i, c, stairs("polished_andesite", opposite(side)))
            d.set(a, top - i - 1, c, stairs("polished_andesite", side, top=True))
        a, c = (x + dx * i, z + 2) if dx else (x - 1, z + dz * i)
        d.set(a, top - i, c, STEEL), d.set(a, top - i + 1, c, BARS)
        if i % 4 == 2:
            d.set(a, top - i, c, LAMP)


descend(35, 19, "east", 0, 10)
d.box(45, -10, 19, 47, -10, 20, SMOOTH), d.box(45, -10, 21, 45, -10, 21, STEEL), d.box(45, -9, 21, 45, -9, 21, BARS)
descend(46, 21, "south", -10, 10)
d.box(46, -20, 31, 48, -20, 33, SMOOTH), d.dig(46, -19, 31, 49, -17, 33)
d.box(45, -19, 31, 45, -19, 34, None), d.box(46, -19, 34, 46, -19, 34, BARS), d.box(45, -20, 31, 45, -20, 33, STEEL), d.box(45, -19, 31, 45, -19, 33, BARS)
d.box(46, -20, 34, 46, -20, 34, STEEL)
for z in range(21, 31):                                           # nothing in the way where it reaches the gallery
    y = -10 - (z - 21)
    for x in (46, 47):
        for up in range(1, 4):
            if (d.get(x, y + up, z) or "") in (BARS, "andesite_wall"):
                d.set(x, y + up, z, "air")

# The balcony for visitors, with a floor of glass over the shaft
d.box(12, 6, 38, 48, 6, 43, lambda x, y, z: "trim" if z == 38 else "floor")
d.box(12, 5, 38, 48, 5, 38, lambda x, y, z: LAMP if x % 6 == 3 else "accent")
d.box(14, 7, 38, 48, 7, 38, BARS), d.box(48, 7, 38, 48, 7, 43, BARS)
d.box(35, 6, 32, 45, 6, 37, lambda x, y, z: CYAN if x in (35, 45) or z == 32 else PALE if x == 40 else "light_blue_stained_glass")
d.box(35, 7, 32, 45, 7, 32, BARS), d.box(35, 7, 32, 35, 7, 37, BARS), d.box(45, 7, 32, 45, 7, 37, BARS), d.clear(36, 7, 38, 44, 7, 38)
for x in (35, 45):
    d.box(x, 5, 34, x, 5, 37, stairs("polished_andesite", "south", top=True))
for x in (15, 21, 27, 33, 39, 45):
    for z in (38,):
        d.box(x, 1, z, x, 4, z, "accent" if not 32 <= x <= 48 else PALE)
for a, b in ((23, "west"), (37, "east")):                         # two stairs up to it
    for w in (42, 43):
        for i in range(6):
            x = a - i if b == "west" else a + i
            d.clear(x, 2 + i, w, x, 6 + i, w)
            d.set(x, 1 + i, w, stairs("trim", b))
            if i:
                d.set(x, i, w, "trim")
    lo, hi = (18, 23) if b == "west" else (37, 42)
    d.box(lo, 7, 41, hi, 7, 41, BARS)
    d.set(24 if b == "west" else 36, 7, 42, BARS), d.set(24 if b == "west" else 36, 7, 43, BARS)
    d.set(24 if b == "west" else 36, 7, 41, BARS)
for x in (28, 30, 32):                                            # telescopes, benches
    d.set(x, 7, 39, "trim_wall"), d.set(x, 8, 39, "lightning_rod[facing=north]")
for x in (26, 27, 33, 34):
    d.set(x, 7, 43, stairs("wood", "south"))
# A ladder from the balcony to the crane
d.box(12, 7, 39, 12, 12, 39, "ladder[facing=east]"), d.box(11, 7, 39, 11, 11, 39, PALE), d.set(12, 11, 39, "ladder[facing=east]")
d.set(13, 12, 39, BARS)
# And from the crane to the ridge
d.box(30, 12, 8, 30, 30, 8, "ladder[facing=south]")
for y in range(12, 31):
    if d.get(30, y, 7) in (None, "glass"):
        d.set(30, y, 7, "trim")
d.clear(30, 30, 9, 30, 31, 9), d.set(30, 31, 8, None)
d.blocks.pop((30, 31, 8), None)

# Under the balcony. West: helmets and coats, a washroom. East: tickets, and the way down
d.box(24, 1, 38, 24, 5, 41, "glass_pane"), d.clear(24, 1, 39, 24, 3, 40), d.box(36, 1, 38, 36, 5, 41, "glass_pane"), d.clear(36, 1, 39, 36, 3, 40)
d.box(12, 1, 38, 23, 5, 38, lambda x, y, z: "glass" if y > 1 else CYAN), d.clear(22, 1, 38, 23, 3, 38)
for i, x in enumerate(range(17, 22)):
    d.set(x, 1, 39, PALE), d.set(x, 2, 39, ["cyan", "white", "cyan", "light_gray", "cyan"][i] + "_carpet")
d.box(16, 1, 39, 16, 5, 43, WHITE), d.clear(16, 1, 41, 16, 2, 41)
d.box(12, 1, 38, 12, 5, 43, WHITE)
for z in (39, 43):
    d.set(13, 1, z, "smooth_quartz_stairs[facing=west,half=bottom]" if z == 43 else "cauldron"), d.set(15, 1, z, "cauldron" if z == 39 else "smooth_quartz_stairs[facing=east,half=bottom]")
d.box(13, 1, 42, 13, 2, 42, None), d.set(14, 5, 41, LAMP)
d.box(43, 1, 40, 45, 1, 40, "smooth_quartz"), d.set(44, 2, 40, "flower_pot"), d.set(44, 1, 42, stairs("wood", "south")), d.set(46, 1, 40, "smooth_quartz")
d.loot(48, 1, 43, "shop", "west"), d.box(46, 1, 43, 47, 2, 43, "bookshelf")
d.box(50, 1, 35, 50, 5, 43, WHITE), d.box(50, 1, 35, 55, 5, 35, WHITE), d.box(50, 1, 43, 55, 5, 43, WHITE)
d.box(50, 6, 35, 54, 6, 43, PALE)
d.clear(50, 1, 40, 50, 3, 41), d.set(50, 4, 40, CYAN), d.set(50, 4, 41, PALE)
d.box(53, 1, 39, 55, 1, 39, BARS), d.box(53, 1, 36, 53, 1, 38, BARS), d.box(51, 1, 36, 51, 1, 36, None)
d.set(53, 5, 41, LAMP)
d.box(49, 1, 38, 49, 1, 38, BARS)

# The floor of the hall, west: two spare magnets, one cut open
for z, cut in ((12, False), (16, True)):
    drum(d, 15, 29, 3, z, -1, 1.5, CYAN)
    for x in (15, 20, 24, 29):
        drum(d, x, x, 3, z, -1, 1.5, PALE), d.box(x, 1, z - 1, x, 1, z + 1, STEEL)
    for x in (14, 30):
        d.set(x, 3, z, "quartz_pillar[axis=x]")
    if cut:
        for x in (21, 22, 23):
            d.clear(x, 4, z, x, 4, z + 1), d.clear(x, 3, z + 1, x, 3, z + 1)
            d.set(x, 3, z, COPPER), d.set(x, 2, z + 1, "gold_block" if x == 22 else COPPER)
# A model of the fields under which it all lies: a button for every shed
for x in range(17, 28):
    for z in range(22, 33):
        r = math.hypot(x - 22, z - 27)
        if r <= 5.4:
            d.set(x, 1, z, "moss_block" if r > 4.5 or (x * 3 + z) % 4 else "lime_terracotta")
            if r > 4.6:
                d.set(x, 1, z, "wood")
for i in range(12):
    a = math.radians(30 * i)
    d.set(round(22 + 3.6 * math.sin(a)), 2, round(27 + 3.6 * math.cos(a)), button("floor") if i else "cyan_carpet")
for x, z in ((16, 21), (28, 21), (16, 33), (28, 33)):
    d.box(x, 1, z, x, 1, z, "trim_wall")
# Along the walls: benches with tools, crates, gas
for z in (23, 24, 25, 26):
    d.set(7, 1, z, "smithing_table" if z % 2 else "crafting_table")
d.set(7, 2, 24, "stone_pressure_plate"), d.loot(7, 1, 22, "tools", "east")
for i, z in enumerate(range(9, 13)):
    locker(d, 7, 1, z, "east", i)
for x, y, z in ((36, 1, 10), (37, 1, 10), (36, 1, 11), (37, 2, 10), (36, 2, 10), (41, 1, 10), (42, 1, 10), (42, 1, 11), (45, 1, 12), (46, 1, 12), (45, 1, 13), (45, 2, 12)):
    d.set(x, y, z, "barrel[facing=up]" if (x + z) % 2 else PALE)
d.box(51, 1, 14, 53, 3, 19, lambda x, y, z: CYAN if y == 2 else PALE), d.box(51, 4, 15, 52, 4, 18, slab("polished_andesite"))
d.set(50, 2, 16, lever("wall", "west")) if d.get(50, 2, 16) is None else None
d.loot(47, 1, 12, "warehouse", "south")
for z in (23, 25, 27):
    d.box(53, 1, z, 53, 3, z, "waxed_copper_block" if z == 25 else WHITE), d.set(53, 4, z, button("floor"))

# ------------------------------------------------------------------------------------------------ Outside

drum(d, 8, 19, 3, 54, -1, 1.5, CYAN)                              # a magnet on the lawn
for x in (8, 11, 16, 19):
    drum(d, x, x, 3, 54, -1, 1.5, PALE)
for x in (10, 17):
    d.box(x, 1, 53, x, 1, 55, "trim")
d.box(7, 0, 51, 20, 0, 57, "gravel"), d.set(7, 3, 54, COPPER), d.set(20, 3, 54, COPPER)
for x, z in ((5, 58), (22, 57), (41, 54), (48, 57), (55, 52), (54, 58)):
    d.tree(x, 1, z, height=5 + x % 2, radius=2.4)
for x in (38, 43, 46):
    d.box(x, 1, 50, x + 1, 1, 50, stairs("wood", "south"))
for x in (23, 37):
    for z in (52, 58):
        d.box(x, 1, z, x, 3, z, "trim_wall"), d.set(x, 4, z, LAMP)
for x, c in ((39, "red"), (41, "light_blue"), (43, "yellow"), (45, "lime"), (50, "white"), (52, "red")):
    bike(d, x, 1, 46, "z", c)
d.box(38, 1, 49, 53, 1, 49, None)
for x, z in ((5, 2), (6, 2), (5, 3), (50, 2), (51, 2), (51, 3)):  # the yard: crates, bottles
    d.box(x, 1, z, x, 1 + (x + z) % 2, z, "barrel[facing=up]" if x < 10 else PALE)
drum(d, 46, 47, 2, 3, -1, 1.1, WHITE)
for x in (15, 45):
    d.box(x, 1, 1, x, 4, 1, "trim_wall"), d.set(x, 5, 1, LAMP)

d.mark(0, -31, 30, "tunnel", "west"), d.mark(60, -31, 30, "tunnel", "east")
d.mark(0, -31, 33, "rail", "west"), d.mark(60, -31, 33, "rail", "east")
d.mark(0, -29, 28, "pipe", "west"), d.mark(60, -29, 28, "pipe", "east")
d.save()
