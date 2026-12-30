"""The works: the whole town made garden gnomes. The kiln is a gnome thirty-odd metres tall whose hat was the chimney.

From east to west: clay, presses and drying racks in a hall with a sawtooth roof, a conveyor that runs into the kiln
through the gnome's side, the paint shop, and a storeroom with far too many. Offices to the south-east, joined to the
hall by a bridge: showroom below, director and boardroom above. Gatehouse with the time clock by the street. The last
batch is on its way out of the gate.

Potted mushrooms are gnomes as they left the line: empty pots are fresh from the mould, brown ones are fired, red ones
are painted.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, SIDES

d = Design("company_works", "The works", world="town")
S = d.size
RAW, FIRED, DONE = "flower_pot", "potted_brown_mushroom", "potted_red_mushroom"


# ---------------------------------------------------------------- helpers

def half_slab(x, z, base, halves, material="roof"):
    d.set(x, base + halves // 2, z, slab(material, top=halves % 2 == 1))


def button(facing, kind="polished_blackstone"):
    return f"{kind}_button[face=wall,facing={facing}]"


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


POST = "[north=false,east=false,south=false,west=false]"


def gnome(x, y, z, coat="blue", facing="south", hat=True, small=False):
    """A gnome from the big range: coat, beard with a nose, pointed hat. The small ones are all beard and hat. `hat` may
    be a block of its own, or False for one that never got any."""
    dx, dz = SIDES[facing]
    if not small:
        d.set(x, y, z, f"{coat}_concrete")
        y += 1
    d.set(x, y, z, "white_wool")
    d.set(x + dx, y, z + dz, button(facing, "cherry"))
    if hat is True:
        d.set(x, y + 1, z, "red_concrete")
        d.set(x, y + 2, z, "mangrove_fence" + POST)
    elif hat:
        d.set(x, y + 1, z, hat)


def rack(x1, z1, x2, z2, levels, content, y=1):
    """Shelves, with whatever content(x, level, z) says standing on them."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            end = (x in (x1, x2) and x1 != x2 or z in (z1, z2) and x1 == x2)
            for n in range(levels):
                if end:
                    d.box(x, y + 2 * n, z, x, y + 2 * n + 1, z, "wood_fence")
                else:
                    d.set(x, y + 2 * n, z, "wood_slab[type=top]")
                    d.set(x, y + 2 * n + 1, z, content(x, n, z))


# ---------------------------------------------------------------- the ground

KX, KZ = 12, 25                                             # the middle of the kiln


def ground(x, y, z):
    n = (x * 7 + z * 11 + x * z * 3) % 13
    if min(x, z, S - 1 - x) == 0:
        return "grass" if n < 10 else "coarse_dirt"
    if z > 46 and x < 23 or z > 36 and x < 5 + n % 3 or z > 47 and x > 39:
        return "grass" if n < 12 else "coarse_dirt"
    return "cobbles" if n < 8 else "gravel" if n < 11 else "coarse_dirt"


d.box(0, 0, 0, S - 1, 0, S - 1, ground)
d.box(26, 0, 28, 31, 0, S - 1, lambda x, y, z: "road" if (x * 5 + z * 3) % 11 else "gravel")

# ---------------------------------------------------------------- the hall with its sawtooth roof

HX1, HZ1, HX2, HZ2, EAVES = 21, 3, 54, 27, 8
d.box(HX1, 0, HZ1, HX2, 0, HZ2, lambda x, y, z: "light_gray_concrete" if (x + z) % 7 else "polished_andesite")
d.walls(HX1, 1, HZ1, HX2, EAVES, HZ2, "wall")
d.walls(HX1, 1, HZ1, HX2, 1, HZ2, "foundation")
for tooth in range(4):                                       # glass looks west, the slope runs off to the east
    x0 = 22 + 8 * tooth
    for i in range(8):
        h = 7 - i
        for z in range(HZ1 - 1, HZ2 + 2):
            if h > 1 and z in (HZ1, HZ2):
                d.box(x0 + i, 9, z, x0 + i, 8 + h // 2, z, "wall")
            half_slab(x0 + i, z, 9, h)
    for z in range(HZ1 + 1, HZ2):
        d.box(x0, 9, z, x0, 11, z, "accent" if z % 4 == 3 else "glass_pane")
        d.set(x0, 12, z, "roof")
    for z in (HZ1, HZ2):
        d.box(x0, 9, z, x0, 11, z, "accent")
    for z in range(HZ1 + 4, HZ2, 4):                        # trusses
        d.box(x0, 8, z, x0 + 7, 8, z, "wood_beam[axis=x]")
        d.set(x0 + 4, 7, z, "redstone_lamp") if z in (11, 19) else None
for z in range(HZ1 - 1, HZ2 + 2):
    d.set(HX1, 9, z, "trim"); d.set(HX2, 9, z, "trim")
for x in range(HX1, HX2 + 1):                                # piers and tall windows
    pier = (x - 22) % 8 in (0, 7) and x not in (22, 53) or x in (HX1, HX2)
    if (x - 22) % 8 in (0,) or x == HX2:
        d.box(x, 1, HZ1 - 1, x, EAVES, HZ1 - 1, "accent")
        d.box(x, 1, HZ2 + 1, x, EAVES, HZ2 + 1, "accent")
    elif (x - 22) % 8 in (2, 3, 5, 6):
        d.box(x, 3, HZ1, x, 6, HZ1, "glass_pane")
        d.box(x, 3, HZ2, x, 6, HZ2, "glass_pane")
for z in range(HZ1 + 3, HZ2 - 1, 5):
    d.box(HX2, 3, z, HX2, 6, z + 1, "glass_pane")
    d.box(HX2 + 1, 1, z - 2, HX2 + 1, EAVES, z - 2, "accent")
# Doors: to the yard, wide enough for a cart, and a small one to the lane behind
d.clear(34, 1, HZ2, 36, 4, HZ2)
d.box(33, 1, HZ2 + 1, 33, 4, HZ2 + 1, "wood_beam"); d.box(37, 1, HZ2 + 1, 37, 4, HZ2 + 1, "wood_beam")
d.box(33, 5, HZ2 + 1, 37, 5, HZ2 + 1, "wood_beam[axis=x]")
d.box(31, 1, HZ2 + 1, 33, 4, HZ2 + 1, "wood")                # the sliding leaf
d.door(43, 1, HZ1, "south")

# ---------------------------------------------------------------- storeroom, north-west

SX1, SZ1, SX2, SZ2 = 1, 1, 21, 15
d.box(SX1, 0, SZ1, SX2, 0, SZ2, "floor")
d.walls(SX1, 1, SZ1, SX2, 7, SZ2, "wall")
d.walls(SX1, 1, SZ1, SX2, 1, SZ2, "foundation")
for x in range(SX1 - 1, SX2 + 1):
    for z in range(SZ1 - 1, SZ2 + 2):
        h = min(z - SZ1 + 1, SZ2 + 1 - z)
        half_slab(x, z, 8, h)
        if x in (SX1, SX2) and h > 1:
            d.box(x, 8, z, x, 7 + h // 2, z, "wall")
for x in range(2, 21, 3):
    d.set(x, 6, SZ1, "glass_pane"); d.set(x + 1, 6, SZ1, "glass_pane") if x < 20 else None
    d.set(x, 6, SZ2, "glass_pane"); d.set(x + 1, 6, SZ2, "glass_pane") if x < 20 else None
for x in (1, 6, 11, 16, 20):
    d.box(x, 1, SZ2 + 1, x, 7, SZ2 + 1, "accent")
    d.box(x, 1, 0, x, 7, 0, "accent")


def stock(x, n, z):
    k = (x * 13 + z * 7 + n * 5) % 17
    return "potted_blue_orchid" if k == 0 else FIRED if k == 1 else None if k == 2 and n else DONE


for z in (4, 5, 9, 10):
    rack(4, z, 10, z, 3, stock)
    rack(12, z, 18, z, 3, stock)
rack(3, 14, 18, 14, 2, stock)
d.clear(13, 1, 14, 15, 7, 14)
rack(3, 2, 17, 2, 2, stock)
for i, (x, z) in enumerate(((2, 7), (6, 7), (9, 6), (14, 8), (17, 7), (2, 12), (5, 12), (8, 11), (17, 11), (19, 3), (19, 13), (11, 3), (12, 12))):
    if i % 3 == 2:                                           # no more room on the shelves
        gnome(x, 1, z, ("blue", "green", "yellow", "purple")[i % 4], ("south", "east", "west")[i % 3], small=i % 2 == 0)
    else:
        d.set(x, 1, z, "barrel[facing=up]")
        d.set(x, 2, z, DONE)
for x, z in ((3, 7), (7, 12), (15, 7), (19, 5), (19, 11), (10, 12), (3, 12), (11, 5), (11, 9)):
    d.set(x, 1, z, DONE)
d.set(2, 1, 2, "loot:warehouse[facing=east]")
d.set(18, 1, 2, "loot:warehouse[facing=south]")
d.clear(SX2, 1, 7, SX2, 3, 8)                                # to the paint shop
d.set(SX2, 4, 7, "trim"); d.set(SX2, 4, 8, "trim")
d.clear(SX1, 1, 7, SX1, 3, 8)                                # to the loading dock
d.box(0, 1, 5, 0, 1, 10, "wood_slab[type=bottom]")
d.box(0, 4, 5, 0, 4, 10, slab("roof"))
d.box(13, 1, SZ2, 14, 3, SZ2, None)
d.clear(13, 1, SZ2, 14, 3, SZ2)                              # to the yard and the kiln's back
d.box(12, 4, SZ2 + 1, 15, 4, SZ2 + 1, slab("roof"))

# ---------------------------------------------------------------- the kiln, who is a gnome

def tilt(y):
    """The hat leans a little, and more towards its tip."""
    t = max(0, y - 18) / 17
    return 3.2 * t * t


def hat(y):
    return 6.9 if y == 17 else max(0.7, 6.0 * (1 - (y - 18) / 18.5) ** 0.92)


for y in range(1, 37):
    for x in range(0, 27):
        for z in range(14, 40):
            r = math.hypot(x - KX, z - KZ)
            front = z > KZ
            if y <= 11:                                      # the coat
                out = 7.5 if y <= 2 else 7.2 if y < 9 else 6.9 if y < 11 else 6.2
                if r <= out:
                    if r > 5.2:
                        d.set(x, y, z, "bricks" if r < 6 and y < 10 else "black_concrete" if y in (5, 6) else "accent" if y <= 2 else "wall")
                    else:
                        d.clear(x, y, z, x, y, z)
            elif y <= 16:                                    # the head
                if r <= 5.7:
                    if r > 4.6:
                        d.set(x, y, z, "white_terracotta" if front and y > 12 else "white_concrete")
                    else:
                        d.clear(x, y, z, x, y, z)
            else:                                            # the hat
                r = math.hypot(x - KX - tilt(y), z - KZ)
                if r <= hat(y) and (r > hat(y) - 1.6 or y == 17 and r > 4.6) and y < 36:
                    d.set(x, y, z, "red_terracotta" if y in (17, 18) or y % 6 == 0 else "red_concrete")
# Beard, thick and pointed, nose, and eyes that are windows from inside
for y in range(6, 14):
    w = {13: 5, 12: 5, 11: 4, 10: 4, 9: 3, 8: 2, 7: 1, 6: 0}[y]
    for x in range(KX - w, KX + w + 1):
        if y == 13 and abs(x - KX) < 4:
            continue
        edge = 7.2 if y < 9 else 6.9 if y < 11 else 6.4
        z = KZ + math.sqrt(max(0, edge ** 2 - (x - KX) ** 2))
        for deep in range(0, 3 if y > 10 else 2):
            d.set(x, y, int(z) + 1 - deep, "white_concrete" if (x + y * 2) % 5 else "white_wool")
d.box(KX - 1, 13, KZ + 6, KX + 1, 14, KZ + 6, "pink_terracotta")
d.box(KX - 1, 13, KZ + 7, KX + 1, 13, KZ + 7, "pink_terracotta")
d.set(KX, 14, KZ + 7, "pink_terracotta")
d.box(KX - 3, 12, KZ + 7, KX + 3, 12, KZ + 7, "white_wool")   # moustache
for sx in (-1, 1):
    d.set(KX + 2 * sx, 14, KZ + 5, "black_stained_glass")
    d.set(KX + 2 * sx, 15, KZ + 5, "black_concrete")
    d.box(KX + 3 * sx, 14, KZ + 4, KX + 3 * sx, 15, KZ + 4, "white_concrete")
    d.box(KX + 2 * sx, 16, KZ + 5, KX + 2 * sx, 16, KZ + 6, "white_wool")
    d.box(KX + 3 * sx, 16, KZ + 4, KX + 3 * sx, 16, KZ + 5, "white_wool")
    d.set(KX + 4 * sx, 16, KZ + 4, "white_wool")
for x in range(KX - 2, KX + 3):                              # buckle, below the tip of the beard
    for y in (4, 5, 6):
        if abs(x - KX) == 2 or y == 4:
            d.set(x, y, KZ + 7, "gold_block" if d.get(x, y, KZ + 7) else None)
for sx in (-1, 1):                                           # boots, arms and mittens
    a = KX + sx * 4
    d.box(a - 1, 1, KZ + 6, a + 1, 2, KZ + 9, "brown_terracotta")
    d.box(a - 1, 1, KZ + 10, a + 1, 1, KZ + 10, "brown_terracotta")
    d.box(a - 1, 3, KZ + 7, a + 1, 3, KZ + 7, "brown_terracotta")
    arm = KX + sx * 8
    d.box(arm, 6, KZ - 1, arm, 10, KZ + 2, "wall")
    d.box(arm - sx, 9, KZ - 1, arm - sx, 10, KZ + 1, "wall")
    d.box(arm, 5, KZ + 2, arm, 7, KZ + 4, "wall")
    d.box(arm, 5, KZ + 5, arm, 6, KZ + 6, "white_terracotta")
    d.box(arm, 7, KZ + 4, arm, 7, KZ + 4, "white_wool")
shovel = KX - 8                                              # his spade
d.box(shovel, 3, KZ + 7, shovel, 13, KZ + 7, "wood_beam")
d.box(shovel - 1, 1, KZ + 7, shovel + 1, 3, KZ + 7, "iron_block")
d.box(shovel - 1, 14, KZ + 7, shovel + 1, 14, KZ + 7, "wood_beam[axis=x]")
# Inside: kiln door between the boots, fire boxes, racks full of unpainted gnomes, a ladder up into the head
for x in range(6, 19):
    for z in range(19, 32):
        if math.hypot(x - KX, z - KZ) <= 6.4:
            d.set(x, 0, z, "bricks" if (x + z) % 5 else "polished_blackstone_bricks")
            if math.hypot(x - KX, z - KZ) <= 5.8:
                d.set(x, 12, z, "bricks")
d.clear(KX - 1, 1, KZ + 5, KX + 1, 3, KZ + 8)
d.box(KX - 1, 0, KZ + 5, KX + 1, 0, KZ + 10, "polished_blackstone_bricks")
d.box(KX - 2, 1, KZ + 6, KX - 2, 3, KZ + 6, "polished_blackstone_bricks")
d.box(KX + 2, 1, KZ + 6, KX + 2, 3, KZ + 6, "polished_blackstone_bricks")
d.box(KX - 1, 4, KZ + 6, KX + 1, 4, KZ + 6, "polished_blackstone_bricks")
for x, z, side in ((KX - 5, KZ - 1, "east"), (KX - 5, KZ + 1, "east"), (KX + 4, KZ - 3, "west"), (KX - 3, KZ + 4, "north"), (KX + 3, KZ + 4, "north")):
    d.set(x, 1, z, f"blast_furnace[facing={side}]")
    d.box(x, 2, z, x, 3, z, "bricks")
for x, z in ((KX - 2, KZ - 1), (KX - 2, KZ), (KX - 2, KZ + 1), (KX + 2, KZ - 2), (KX + 1, KZ - 2), (KX - 3, KZ - 3), (KX - 2, KZ - 3)):
    for n in range(3):
        d.set(x, 1 + 2 * n, z, "smooth_stone_slab[type=top]")
        d.set(x, 2 + 2 * n, z, FIRED if (x + z + n) % 6 else None)
for x, z in ((KX - 2, KZ - 1), (KX + 2, KZ - 2), (KX - 3, KZ - 3)):
    d.box(x, 1, z, x, 6, z, "brick_wall")
d.box(KX, 1, KZ - 5, KX, 12, KZ - 5, "bricks")
d.box(KX, 1, KZ - 4, KX, 12, KZ - 4, "ladder[facing=south]")
# In his head: the warmest room in town, and somebody knew
d.bed(KX + 3, 13, KZ, "north", "red")
d.set(KX - 4, 13, KZ, "loot:home[facing=east]")
d.set(KX - 4, 13, KZ + 1, "barrel[facing=up]"); d.set(KX - 4, 14, KZ + 1, "candle[candles=2,lit=false]")
d.set(KX - 3, 13, KZ + 3, stairs("wood", "north")); d.set(KX + 3, 13, KZ + 3, stairs("wood", "north"))
d.set(KX - 3, 13, KZ - 3, "bookshelf"); d.set(KX - 3, 14, KZ - 3, "potted_fern")
d.box(KX - 1, 13, KZ - 1, KX + 1, 13, KZ + 1, "light_gray_carpet")
gnome(KX, 13, KZ + 3, "green", "north", small=True)
# The way in through his side, for the conveyor and the men with the barrows
d.clear(17, 1, 23, 20, 3, 26)
d.clear(HX1, 1, 23, HX1, 3, 26)
d.box(17, 0, 23, 21, 0, 26, "polished_andesite")
for z in (22, 27):
    d.box(20, 1, z, 20, 4, z, "wall")
d.box(20, 4, 23, 20, 4, 26, "wall")
d.box(18, 4, 23, 19, 4, 26, "accent")

# ---------------------------------------------------------------- the line: clay, presses, belt

def belt(x, z, content):
    d.set(x, 1, z, "black_concrete" if (x + z) % 2 else "gray_concrete")
    if content and (x * 3 + z) % 9 not in (0, 1):
        d.set(x, 2, z, content)


for x in range(34, 48):
    belt(x, 14, RAW)
for z in range(15, 25):
    belt(34, z, RAW)
for x in range(16, 35):
    belt(x, 25, RAW if x > 16 else None)
for x, z in ((38, 14), (39, 14), (40, 14), (41, 14), (34, 18), (34, 19), (26, 25), (27, 25)):
    d.clear(x, 2, z, x, 2, z)
for x in (44, 47, 50):                                       # three presses with their dies
    d.box(x - 1, 1, 11, x + 1, 1, 12, "polished_deepslate")
    d.box(x - 1, 2, 11, x - 1, 5, 11, "yellow_concrete"); d.box(x + 1, 2, 11, x + 1, 5, 11, "yellow_concrete")
    d.box(x - 1, 5, 11, x + 1, 5, 12, "yellow_concrete")
    d.set(x, 4, 12, "piston[facing=down,extended=false]"); d.set(x, 4, 11, "iron_block")
    d.set(x, 2, 12, RAW if x != 47 else "decorated_pot")
    d.set(x + 1, 2, 12, "lever[face=floor,facing=north]")
for x in range(47, 54):                                      # the clay comes in at the back
    for z in range(4, 9):
        h = 3 - abs(x - 50) // 2 - (z - 4) // 2
        if h > 0:
            d.box(x, 1, z, x, h, z, lambda x, y, z: "clay" if (x + y + z) % 3 else "packed_mud")
d.cylinder(44.5, 1, 6.5, 1.6, 3, "cut_copper", hollow=True, inner=0.8)
d.box(44, 1, 6, 45, 2, 7, "clay")
d.box(44, 4, 6, 44, 7, 6, "iron_bars")
d.set(46, 1, 9, "water_cauldron[level=2]"); d.set(42, 1, 9, "water_cauldron[level=3]")
rack(35, 5, 35, 12, 3, lambda x, n, z: RAW if (z + n) % 5 else None)       # drying
rack(37, 5, 37, 12, 3, lambda x, n, z: RAW if (z * 2 + n) % 7 else FIRED)
for x in (44, 48, 52):                                       # moulding benches: beards, bellies, hats
    d.box(x - 1, 1, 18, x + 1, 1, 18, "wood")
    d.set(x - 1, 2, 18, RAW); d.set(x + 1, 2, 18, "decorated_pot" if x == 48 else "smooth_quartz_slab[type=bottom]")
    d.set(x, 1, 19, stairs("wood", "south"))
    d.box(x - 1, 1, 22, x + 1, 1, 22, "wood")
    d.set(x, 2, 22, "smooth_quartz_slab[type=bottom]"); d.set(x + 1, 2, 22, RAW)
    d.set(x, 1, 23, stairs("wood", "south"))
d.set(53, 1, 25, "loot:tools[facing=west]"); d.set(53, 1, 24, "crafting_table"); d.set(53, 1, 26, "barrel[facing=west]")
d.box(50, 1, 26, 51, 2, 26, "wood")                           # lockers
d.box(47, 1, 26, 48, 1, 26, "barrel[facing=north]")

# Catwalk for the director, who liked to look down on things
C = 5
d.box(40, C, 11, 41, C, 30, "wood")
d.flight(41, 1, 6, "south", 5, width=2)
for z in range(11, 27):
    d.set(39, C, z, "wood_slab[type=top]"); d.set(42, C, z, "wood_slab[type=top]")
    d.set(39, C + 1, z, "wood_fence"); d.set(42, C + 1, z, "wood_fence")
for z in (13, 21, 26):
    d.box(39, 1, z, 39, C, z, "wood_beam"); d.box(42, 1, z, 42, C, z, "wood_beam")
d.clear(40, C + 1, HZ2, 41, C + 3, HZ2 + 1)
for z in (28, 29, 30):                                       # the covered bridge
    d.box(39, C, z, 42, C, z, "wood")
    for x in (39, 42):
        d.box(x, C + 1, z, x, C + 3, z, "wood" if z != 29 else "glass_pane")
        d.set(x, C + 1, z, "wood")
    d.box(38, C + 4, z, 43, C + 4, z, slab("roof"))
d.box(38, C + 4, 28, 43, C + 4, 28, slab("roof"))

# ---------------------------------------------------------------- paint shop: a glass wall, and colour on everything

d.box(32, 1, 4, 32, 1, 23, "wood"); d.box(32, 2, 4, 32, 5, 23, "glass_pane")
d.box(22, 1, 23, 32, 1, 23, "wood"); d.box(22, 2, 23, 32, 5, 23, "glass_pane")
for z in (4, 10, 17, 23):
    d.box(32, 1, z, 32, 5, z, "wood_beam")
for x in (27,):
    d.box(x, 1, 23, x, 5, 23, "wood_beam")
d.clear(32, 1, 13, 32, 3, 14); d.set(32, 4, 13, "wood"); d.set(32, 4, 14, "wood")
d.clear(24, 1, 23, 25, 3, 23); d.set(24, 4, 23, "wood"); d.set(25, 4, 23, "wood")
PAINT = ["red", "blue", "yellow", "lime", "magenta", "orange", "light_blue", "white"]
for x in range(22, 32):
    for z in range(4, 23):
        k = (x * 31 + z * 17 + x * z * 7) % 19
        d.set(x, 0, z, PAINT[k] + "_terracotta" if k < 5 else "white_terracotta")
for i, z in enumerate((10, 14, 18)):
    d.box(25, 1, z, 29, 1, z, "wood_slab[type=top]")
    for x in range(25, 30):
        d.set(x, 2, z, (FIRED, DONE, f"{PAINT[(x + i) % 8]}_candle[candles=3,lit=false]", DONE, FIRED)[(x + i) % 5])
    d.set(26, 1, z + 1, stairs("wood", "south")); d.set(28, 1, z + 1, stairs("wood", "south"))
for i, z in enumerate(range(10, 22, 2)):                     # vats of paint along the west wall
    d.set(22, 1, z, "cauldron")
    d.set(22, 1, z + 1, PAINT[i] + "_concrete")
rack(23, 4, 31, 4, 2, lambda x, n, z: DONE if (x + n) % 4 else FIRED)
gnome(30, 1, 7, "blue"); gnome(28, 1, 7, "red", hat="white_candle[candles=1,lit=false]"); gnome(26, 1, 7, "white", hat=False)
d.set(31, 1, 20, "loot:shop[facing=west]"); d.set(31, 1, 21, "barrel[facing=west]"); d.set(31, 1, 19, "crafting_table")

# ---------------------------------------------------------------- boiler and its chimney

d.box(48, 1, 0, 52, 5, 2, "wall"); d.box(48, 1, 0, 52, 1, 2, "foundation")
d.box(48, 6, 0, 52, 6, 2, "trim")
for y in range(6, 27):
    if y < 14:
        d.walls(49, y, 0, 51, y, 2, "wall" if y % 5 else "accent")
    else:
        for x, z in ((50, 0), (49, 1), (51, 1), (50, 2)):
            d.set(x, y, z, "wall" if y % 5 else "accent")
d.walls(49, 24, 0, 51, 25, 2, "accent")
d.set(50, 26, 0, None)
for x, z in ((50, 0), (49, 1), (51, 1), (50, 2)):
    d.blocks.pop((x, 26, z), None)

# ---------------------------------------------------------------- offices

OX1, OZ1, OX2, OZ2, UP = 39, 31, 54, 45, 5
d.box(OX1, 0, OZ1, OX2, 0, OZ2, "floor")
d.walls(OX1, 1, OZ1, OX2, 9, OZ2, "wall")
d.walls(OX1, 1, OZ1, OX2, 1, OZ2, "foundation")
d.box(OX1 + 1, UP, OZ1 + 1, OX2 - 1, UP, OZ2 - 1, "floor")
d.walls(OX1, UP, OZ1, OX2, UP, OZ2, "accent")
for i in range(9):                                           # a low hipped roof
    for x in range(OX1 - 1 + i, OX2 + 2 - i):
        for z in range(OZ1 - 1 + i, OZ2 + 2 - i):
            if x in (OX1 - 1 + i, OX2 + 1 - i) or z in (OZ1 - 1 + i, OZ2 + 1 - i):
                if 0 <= x < S:
                    half_slab(x, z, 10, i)
for y in (2, 7):                                             # windows with sills, shutters on the street side
    for a in (41, 45, 49, 52):
        w = 1
        d.box(a, y, OZ2, a + w, y + 1, OZ2, "glass_pane")
        d.box(a, y - 1, OZ2 + 1, a + w, y - 1, OZ2 + 1, "wood_slab[type=top]") if y > 5 else None
        if y > 5:
            d.set(a, y, OZ2 + 1, "potted_red_tulip"); d.set(a + 1, y, OZ2 + 1, RAW)
    for a in (33, 37, 41):
        d.box(OX2, y, a, OX2, y + 1, a + 1, "glass_pane")
        if y > 5 or a != 37:
            d.box(OX1, y, a, OX1, y + 1, a + 1, "glass_pane")
for z in (31, 36, 40, 45):
    d.box(OX1 - 1, 1, z, OX1 - 1, 9, z, "accent")
for x in (39, 43, 47, 51, 54):
    d.box(x, 1, OZ2 + 1, x, 9, OZ2 + 1, "accent")
d.clear(OX1, 1, 38, OX1, 2, 38)                               # front door, to the yard
d.door(OX1, 1, 38, "east")
d.box(36, 4, 37, 38, 4, 39, slab("roof"))
d.set(36, 4, 37, slab("roof"))
for z in (37, 39):
    d.box(36, 1, z, 36, 3, z, "wood_beam")
d.box(32, 0, 37, 39, 0, 39, "paving")
gnome(37, 1, 36, "green", "west"); gnome(37, 1, 40, "blue", "west")

# Ground floor: stairs, showroom with a gnome for every period, the drawing office, a lavatory
d.box(48, 1, 32, 48, UP - 1, 44, "white_terracotta")
d.box(49, 1, 39, 53, UP - 1, 39, "white_terracotta")
d.clear(48, 1, 42, 48, 2, 42); d.clear(50, 1, 39, 50, 2, 39)
d.door(50, 1, 39, "north")
d.flight(47, 1, 33, "west", 5, width=2)
d.box(40, 0, 36, 47, 0, 44, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "lime_terracotta")
for i, (x, z, coat) in enumerate(((41, 43, "brown"), (43, 43, "gray"), (45, 43, "purple"), (47, 41, "cyan"), (47, 38, "orange"))):
    d.set(x, 1, z, "wood")
    gnome(x, 2, z, coat, "north" if z == 43 else "west", hat=("brown_candle[candles=1,lit=false]", "red_concrete", "wood_fence", "red_mushroom_block", "lightning_rod")[i])
d.set(43, 1, 39, "wood"); d.set(44, 1, 39, "wood"); d.set(44, 2, 39, "bell[attachment=floor,facing=west]"); d.set(43, 2, 39, DONE)
d.set(44, 1, 38, stairs("wood", "north"))
d.set(41, 4, 40, "redstone_lamp"); d.set(45, 4, 40, "redstone_lamp"); d.set(51, 4, 42, "redstone_lamp")
d.box(50, 1, 43, 52, 1, 43, "wood_slab[type=top]")           # drawing office
d.set(50, 2, 43, "white_carpet"); d.set(51, 2, 43, "light_blue_carpet"); d.set(52, 2, 43, RAW)
d.set(51, 1, 42, stairs("wood", "north"))
d.box(53, 1, 40, 53, 2, 40, "bookshelf"); d.set(49, 1, 44, "bookshelf"); d.set(49, 2, 44, "potted_fern")
d.set(53, 1, 44, "loot:books[facing=west]")
d.box(49, 1, 34, 53, UP - 1, 34, "white_terracotta")
d.box(49, 0, 32, 53, 0, 38, "polished_diorite")
d.set(53, 1, 35, "water_cauldron[level=1]"); d.set(53, 1, 37, "smooth_quartz_stairs[facing=east]")
d.set(49, 1, 35, "smooth_quartz_stairs[facing=west]")
d.clear(49, 1, 34, 53, UP - 1, 34)
d.box(49, 1, 33, 49, 1, 32, "barrel[facing=up]"); d.set(53, 1, 32, "loot:kitchen[facing=south]"); d.set(51, 1, 32, "smoker[facing=south]"); d.set(52, 1, 32, "water_cauldron[level=1]")

# Upstairs: the landing where the bridge arrives, the boardroom in session, and the director with the first one of all
F = UP + 1
d.clear(40, F, OZ1, 41, F + 1, OZ1)
d.box(43, F, 34, 47, F, 34, "wood_fence")
d.set(48, F, 33, "wood_fence"); d.set(48, F, 32, "wood_fence"); d.set(48, F, 34, "wood_fence")
d.box(40, F, 37, 53, 9, 37, "white_terracotta")
d.box(47, F, 38, 47, 9, 44, "wood")
d.clear(42, F, 37, 42, F + 1, 37); d.door(42, F, 37, "south")
d.clear(51, F, 37, 51, F + 1, 37); d.door(51, F, 37, "south")
d.box(40, UP, 38, 46, UP, 44, "green_terracotta")
d.box(42, F, 41, 45, F, 41, "wood_slab[type=top]")            # the board
for x in (42, 45):
    d.set(x, F + 1, 41, "flower_pot" if x == 45 else "white_carpet")
for x, coat in ((42, "blue"), (43, "gray"), (44, "blue"), (45, "black")):
    gnome(x, F, 43, coat, "north", hat="red_concrete")
for x, coat in ((43, "black"), (44, "brown"), (45, "gray")):
    gnome(x, F, 39, coat, "south", hat="red_concrete")
d.set(46, F, 41, "crimson_stairs[facing=east]")
d.set(40, F, 44, "decorated_pot"); d.set(40, F, 39, "bookshelf")
d.box(48, UP, 38, 53, UP, 44, "polished_blackstone")
d.box(49, F, 39, 52, F, 42, "red_carpet")
d.box(49, F, 41, 51, F, 41, "dark_oak_planks")               # director's desk
d.set(49, F + 1, 41, "candle[candles=1,lit=false]"); d.set(51, F + 1, 41, DONE)
d.set(50, F, 42, "crimson_stairs[facing=south]")
d.set(53, F, 40, "loot:treasure[facing=west]"); d.set(53, F, 41, "bookshelf"); d.set(53, F, 42, "bookshelf")
d.box(48, F, 44, 48, F, 44, "chiseled_quartz_block")         # the golden one, under glass
d.set(48, F + 1, 44, "gold_block"); d.set(48, F + 2, 44, "gold_block"); d.set(48, F + 3, 44, "lightning_rod[facing=up]")
d.set(49, F + 1, 44, "light_blue_stained_glass_pane"); d.set(48, F + 1, 43, "light_blue_stained_glass_pane")
d.set(49, F + 2, 44, "light_blue_stained_glass_pane"); d.set(48, F + 2, 43, "light_blue_stained_glass_pane")
d.set(49, F, 44, "smooth_quartz"); d.set(48, F, 43, "smooth_quartz")
d.box(51, F, 33, 52, F, 33, "wood"); d.set(51, F + 1, 33, "bell[attachment=floor,facing=south]"); d.set(52, F, 32, stairs("wood", "north"))
d.set(53, F, 35, "loot:office[facing=west]"); d.set(53, F, 36, "bookshelf")
d.box(44, F, 35, 49, F, 36, "gray_carpet")
d.set(44, F, 36, stairs("wood", "south")); d.set(45, F, 36, stairs("wood", "south"))

# ---------------------------------------------------------------- gate and gatehouse

GX1, GZ1, GX2, GZ2 = 33, 47, 38, 53
d.box(GX1, 0, GZ1, GX2, 0, GZ2, "floor")
d.walls(GX1, 1, GZ1, GX2, 4, GZ2, "wall")
d.walls(GX1, 1, GZ1, GX2, 1, GZ2, "foundation")
for i in range(4):                                           # a pointed little hat of a roof
    for x in range(GX1 - 1 + i, GX2 + 2 - i):
        for z in range(GZ1 - 1 + i, GZ2 + 2 - i):
            rim = x in (GX1 - 1 + i, GX2 + 1 - i) or z in (GZ1 - 1 + i, GZ2 + 1 - i)
            if rim:
                side = "south" if z == GZ1 - 1 + i else "north" if z == GZ2 + 1 - i else "east" if x == GX1 - 1 + i else "west"
                d.set(x, 5 + i, z, stairs("roof", side))
d.box(35, 9, 49, 36, 9, 51, "roof")
d.box(35, 10, 50, 36, 10, 50, "red_concrete")
d.door(GX1, 1, 48, "east"); d.door(GX2, 1, 48, "west")
d.box(GX1, 2, 50, GX1, 3, 52, "glass_pane")
d.box(35, 2, GZ2, 36, 3, GZ2, "glass_pane")
d.box(34, 1, 50, 34, 1, 52, "wood_slab[type=top]")            # the porter's desk behind the window
d.set(34, 2, 50, "bell[attachment=floor,facing=west]"); d.set(35, 1, 51, stairs("wood", "east"))
d.set(34, 2, 52, "potted_dandelion")
d.set(37, 1, 52, "loot:office[facing=west]")
d.box(37, 1, 50, 37, 1, 51, "wood")                           # the clock, and the rack: whoever is in, puts his gnome up
d.set(37, 2, 50, "chiseled_quartz_block"); d.set(36, 2, 50, button("west"))
d.set(37, 3, 50, "wood_slab[type=bottom]")
d.box(35, 1, 52, 36, 1, 52, "wood")
d.set(35, 2, 52, RAW); d.set(36, 2, 52, DONE)
for x in (25, 32):                                           # gate posts with their own two gnomes, and an arm that no longer comes down
    d.box(x, 1, 53, x, 5, 53, "accent")
    d.set(x, 1, 53, "foundation")
    d.set(x, 6, 53, "trim")
gnome(25, 7, 53, "blue"); gnome(32, 7, 53, "yellow")
d.box(24, 1, 52, 24, 2, 52, "yellow_concrete")
for i in range(6):
    d.set(24 + i // 3, 3 + i, 52, "red_concrete" if i % 2 else "white_concrete")
for x in list(range(12, 24)) + list(range(39, 52)):           # a fence that gives up after a while
    if x not in (15, 21, 46):
        d.set(x, 1, 53, "wood_fence")

# ---------------------------------------------------------------- outside: the last batch leaves, and those who stayed

COATS = ["blue", "green", "yellow", "purple", "cyan", "orange"]
for i in range(9):                                           # two by two, from the kiln to the gate
    x, z = 14 + round(i * 1.45), 37 + round(i * 1.75)
    for side in (0, 2):
        if (i, side) != (6, 2):
            gnome(x + side, 1, z, COATS[(i * 2 + side) % 6], "south" if i > 6 else "east", small=(i + side // 2) % 3 == 1)
gnome(28, 1, 53, "red", "south")
d.set(23, 1, 41, DONE); d.set(9, 1, 38, DONE)
for x, z in ((2, 18), (3, 18), (2, 19), (4, 19), (1, 20), (3, 20), (2, 21)):     # seconds: thrown behind the kiln
    k = (x * 5 + z * 3) % 4
    d.set(x, 1, z, ("decorated_pot", "white_wool", FIRED, "red_concrete")[k])
d.set(3, 2, 18, FIRED); d.set(2, 2, 19, "decorated_pot") if d.get(2, 1, 19) != FIRED else None
gnome(1, 1, 24, "lime", "east", hat=False)
for x, z, coat, side in ((5, 44, "blue", "east"), (8, 44, "red", "west"), (6, 42, "yellow", "south"), (7, 46, "green", "north")):
    gnome(x, 1, z, coat, side, small=coat in ("red", "green"))                         # a picnic nobody will own up to arranging
d.box(6, 1, 44, 7, 1, 44, "red_carpet"); d.set(6, 1, 45, "white_carpet"); d.set(7, 1, 45, "cake[bites=4]")
d.box(1, 1, 52, 3, 1, 53, "wood_leaves[persistent=true]"); d.set(2, 2, 52, "wood_leaves[persistent=true]")
d.tree(49, 1, 51, height=4)
for x, z in ((10, 50), (1, 45), (12, 47), (18, 51), (8, 53), (2, 40), (42, 50), (52, 48), (45, 52), (53, 53), (22, 54), (0, 35), (16, 54)):
    d.set(x, 1, z, "short_grass")
for x, z, flower in ((11, 48, "poppy"), (13, 51, "oxeye_daisy"), (20, 50, "poppy"), (44, 50, "cornflower"), (51, 50, "poppy"), (5, 51, "dandelion")):
    if d.get(x, 1, z) is None:
        d.set(x, 0, z, "grass"); d.set(x, 1, z, flower)
for x in range(41, 48, 2):                                   # bicycles stood here
    d.set(x, 1, 48, "iron_bars")
d.box(41, 0, 47, 47, 0, 49, "gravel")
d.box(44, 1, 29, 46, 1, 29, "barrel[facing=up]"); d.set(45, 2, 29, DONE); d.set(48, 1, 29, "water_cauldron[level=2]")
d.box(50, 1, 29, 52, 1, 30, "wood_slab[type=bottom]"); d.set(51, 2, 29, None)

d.save()
