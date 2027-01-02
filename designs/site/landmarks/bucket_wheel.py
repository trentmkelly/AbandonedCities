"""A bucket-wheel excavator, parked on the floor of the pit at the end of an ordinary shift.

The crawlers stand square to the plot, as the machine drove in from the south. Everything above the slewing ring is turned: its
axis runs from the south-west, where the wheel rests on the ground, to the north-east, where the counterweight hangs. That half
is drawn in slices: every column x is the same drawing, pushed south by C(x). v counts from the axis, positive to the south.

On foot: up the stairs between the front crawlers, along them, up the long flight and over the bridge to the slewing deck. The
tower climbs from there: layer 20 for the wheel boom, the shop, the canteen and the counterweight, 25 for the roof, 45 for the
top. A hatch in the engine hall leads down into the slewing ring and out along the discharge boom, which has its own stairs to
the ground. At the far end of the wheel boom one steps over into a bucket.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, SIDES, ORDER, family, split

d = Design("bucket_wheel", "Bucket-wheel excavator", size=79, world="site")
S = d.size

ORANGE, BLACK, WORN = "orange_concrete", "black_concrete", "orange_terracotta"
PALE, GREY, DARK = "light_gray_concrete", "gray_concrete", "polished_deepslate"
LAMP, RAIL, BARS = "redstone_lamp", "acacia_fence", "iron_bars"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
STEP = "polished_andesite"
CHAIN = "iron_chain[axis=y]"
ROLLER_X, ROLLER_Z = "polished_basalt[axis=x]", "polished_basalt[axis=z]"

PX, PZ = 52, 35                                 # the slewing axis
DECK, UPPER, ROOF, TOP = 15, 20, 25, 45


def C(x):
    """Where the axis of the turned half lies in this column."""
    return PZ + (PX - x) // 2


# ---------------------------------------------------------------- noise and paint

def chance(*at):
    n = 2166136261
    for each in at:
        n = ((n ^ (int(each) & 0xffff)) * 16777619) & 0xffffffff
        n ^= n >> 13
    return (n * 2654435761 & 0xffffffff) / 2 ** 32


def smooth(x, z, scale, seed=0):
    gx, gz = math.floor(x / scale), math.floor(z / scale)
    fx, fz = x / scale - gx, z / scale - gz
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a, b = (chance(gx, gz + k, seed) * (1 - fx) + chance(gx + 1, gz + k, seed) * fx for k in (0, 1))
    return a * (1 - fz) + b * fz


def paint(x, y, z):
    """Orange, with plates that the sun has bleached."""
    return WORN if chance(x // 3, y // 3, z // 3, 5) < 0.09 else ORANGE


def siding(x, y, z):
    """White sheets on the house and the foot of the tower, some of them newer or older than the rest."""
    return PALE if chance(x // 2, y // 5, z // 2, 9) < 0.14 else "white_concrete"


def steel(x, y, z):
    """What has been through a lot of rock."""
    return "smooth_stone" if chance(x, y, z, 6) < 0.2 else PALE


def hazard(x, y, z):
    return ORANGE if (x + y + z) // 2 % 2 else BLACK


def put(x, y, v, block):
    d.set(x, y, C(x) + v, block)


def fill(x1, y1, v1, x2, y2, v2, block):
    for x in range(x1, x2 + 1):
        d.box(x, y1, C(x) + v1, x, y2, C(x) + v2, block)


def rod(x1, y1, z1, x2, y2, z2, block, thick=0):
    steps = 2 * max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1), 1)
    for i in range(steps + 1):
        x, y, z = (round(a + (b - a) * i / steps) for a, b in ((x1, x2), (y1, y2), (z1, z2)))
        d.box(x - thick, y - thick, z - thick, x + thick, y + thick, z + thick, block)


def disc(cx, cz, radius, inner=-1):
    for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
        for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
            if inner < math.hypot(x - cx, z - cz) <= radius:
                yield x, z


# ---------------------------------------------------------------- floors, and railings that find their own way

floors = {}                                     # (x, half layers, z) -> whether its edge wants a railing


def floor(x, y, z, block=GRATE, rail=True, half=False):
    """Somewhere to walk. With `half` it is a slab, and one stands in the middle of layer y."""
    d.set(x, y, z, block)
    floors[x, y * 2 + (1 if half else 2), z] = rail


def hole(x, y, z):
    d.clear(x, y, z, x, y, z)
    floors.pop((x, y * 2 + 2, z), None)
    floors.pop((x, y * 2 + 1, z), None)


def run(x, y, z, facing, rise, across, edge=True, material=STEP, under=None):
    """Stairs, the first step at x, y, z. `across` lists the lanes, counted to the right; the outer two carry the railing."""
    dx, dz = SIDES[facing]
    wx, wz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    for i in range(rise):
        for w in across:
            px, pz = x + dx * i + wx * w, z + dz * i + wz * w
            rim = edge and w in (across[0], across[-1])
            d.set(px, y + i, pz, paint if rim else stairs(material, facing))
            if under and i:
                d.set(px, y + i - 1, pz, under)
            floors[px, (y + i) * 2 + 2, pz] = False
            if rim:
                d.set(px, y + i + 1, pz, RAIL)


def railings():
    for (x, h, z), rail in floors.items():
        if not rail:
            continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (a or b) and not any((x + a, h + k, z + b) in floors for k in (-2, -1, 0, 1, 2)):
                    beside = d.get(x + a, (h + 1) // 2, z + b)
                    if beside is None or family(split(beside)[0]) != "full":
                        break
            else:
                continue
            y = (h + 1) // 2
            if h % 2:
                d.set(x, y - 1, z, STEP)
            if d.get(x, y, z) is None:
                d.set(x, y, z, RAIL)
            break


# ---------------------------------------------------------------- the floor of the pit

CRAWLERS = [(x0 + 4 * i, z0) for x0, z0 in ((36, 39), (54, 39), (45, 19)) for i in range(4)]
LONG = 13

for x in range(S):
    for z in range(S):
        n = smooth(x, z, 9, 1) * 0.7 + smooth(x, z, 4, 2) * 0.3 + (chance(x, z, 3) - 0.5) * 0.16
        block = "gravel" if n < 0.45 else "coarse_dirt" if n < 0.68 else "tuff" if n < 0.76 else "gravel"
        behind = [z0 for x0, z0 in CRAWLERS if x0 <= x <= x0 + 2 and z > z0 + 4]
        if behind and smooth(x, z, 7, 4) > (z - 60) / 45:
            block = "coarse_dirt" if z % 3 else "packed_mud"
        d.set(x, 0, z, block)


# ---------------------------------------------------------------- crawlers

def crawler(x0, z0):
    """Three wide, five high. The plates go round the rim; wheels and rollers show in the flanks."""
    for i in range(LONG):
        for y in range(1, 6):
            e = min(i, LONG - 1 - i)
            cut = (e == 0 and y in (1, 5))
            if cut:
                half = "bottom" if y == 5 else "top"
                for x in range(x0, x0 + 3):
                    d.set(x, y, z0 + i, f"polished_blackstone_stairs[facing={'south' if i == 0 else 'north'},half={half}]")
                continue
            rim = y in (1, 5) or e == 0 or (e == 1 and y in (1, 5))
            if rim:
                plate = BLACK if (i + (y > 2)) % 2 else "polished_blackstone_bricks"
                d.box(x0, y, z0 + i, x0 + 2, y, z0 + i, plate)
                continue
            d.set(x0 + 1, y, z0 + i, GREY)
            for x in (x0, x0 + 2):
                sprocket = math.hypot(e - 2, y - 3)
                if sprocket < 1.5:
                    block = ROLLER_X if sprocket == 0 else DARK
                elif y == 2:
                    block = ROLLER_X if i % 2 == 0 else None
                elif y == 3:
                    block = paint
                else:
                    block = ROLLER_X if i % 4 == 2 else None
                if block:
                    d.set(x, y, z0 + i, block)


for x0, z0 in CRAWLERS:
    crawler(x0, z0)

for x0, z0 in ((36, 39), (54, 39), (45, 19)):           # what spreads the weight over each four of them
    mid = z0 + 6
    for pair in (x0, x0 + 8):
        d.box(pair + 1, 5, mid - 2, pair + 5, 6, mid + 1, GREY)
        d.box(pair + 3, 2, mid - 2, pair + 3, 4, mid + 2, GREY)
        for x in (pair + 1, pair + 5):
            d.set(x, 6, mid - 3, stairs("polished_blackstone", "south")), d.set(x, 6, mid + 2, stairs("polished_blackstone", "north"))
    d.box(x0, 7, mid - 1, x0 + 14, 9, mid + 1, paint)
    for x in range(x0 + 1, x0 + 14):
        d.box(x, 8, mid - 1, x, 8, mid + 1, paint if (x - x0) % 4 == 3 else DARK)
    for x in (x0, x0 + 14):
        d.box(x, 7, mid - 1, x, 9, mid + 1, hazard)

# The legs that carry the ring
for (ax, az), (bx, bz) in (((43, 45), (46, 41)), ((61, 45), (58, 41))):
    rod(ax, 10, az, bx, 11, bz, paint, 1)
for x in (46, 58):
    rod(x, 10, 25, x, 11, 29, paint, 1)

# ---------------------------------------------------------------- the slewing ring, with a room inside it

for x, z in disc(PX, PZ, 9.6):
    r = math.hypot(x - PX, z - PZ)
    if r <= 8.2:
        d.set(x, 9, z, paint if abs(x - PX) in (0, 5) or abs(z - PZ) in (0, 5) else None)
        floor(x, 10, z, "polished_andesite" if r > 7 else GRATE, rail=False)
    else:
        d.box(x, 9, z, x, 13, z, GREY)
        d.set(x, 13, z, PALE)
for x, z in disc(PX, PZ, 10.6, 9.6):
    tooth = int(math.degrees(math.atan2(z - PZ, x - PX)) // 7) % 2
    d.set(x, 12, z, DARK if tooth else None)
    d.set(x, 11, z, "polished_blackstone" if tooth else DARK)

# The deck above
for x, z in disc(PX, PZ, 12.3):
    r = math.hypot(x - PX, z - PZ)
    d.set(x, 14, z, GREY if r > 11.2 else paint if r < 9 and (x % 4 == 0 or z % 4 == 0) else GREY if r > 8.2 else None)
    floor(x, DECK, z, paint if r > 11.3 else STEP if (x // 2 + z // 2) % 5 else "smooth_stone")

# ---------------------------------------------------------------- the way up over the crawlers

run(52, 1, 59, "north", 5, (-2, -1, 0, 1, 2), under="gray_concrete")
for x in range(50, 55):
    for z in range(47, 55):
        floor(x, 6, z)
for x in range(35, 70):
    for z in range(47, 51):
        floor(x, 6, z)
for x in (50, 54):
    d.box(x, 1, 53, x, 5, 53, paint)
run(29, 1, 48, "east", 6, (-1, 0, 1, 2), under="gray_concrete")
run(75, 1, 49, "west", 6, (-1, 0, 1, 2), under="gray_concrete")
run(55, 7, 52, "east", 9, (-1, 0, 1))
for x in range(62, 67):
    for z in range(41, 54):
        if x < 66:
            floor(x, DECK, z, GRATE if z > 41 and x not in (62, 65) else paint)
for z in (53, 45):                                       # the bridge stands on the south-eastern crawlers
    for x in (62, 65):
        d.box(x, 10 if z == 45 else 1, z, x, 14, z, GREY)
rod(62, 7, 53, 65, 13, 53, GREY), rod(65, 7, 53, 62, 13, 53, GREY)
d.box(62, 14, 42, 62, 14, 53, paint), d.box(65, 14, 42, 65, 14, 53, paint)

# ---------------------------------------------------------------- the wheel

WX, WY = 14, 11


def polar(x, y):
    dx, dy = (x - WX) * 1.118, y - WY
    return math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 360


for x in range(WX - 10, WX + 11):
    for y in range(1, WY + 12):
        r, angle = polar(x, y)
        a = (angle + 22.5) % 45 - 22.5                   # from the middle of the nearest of eight; the wheel turns towards negative
        if r <= 2.5:
            fill(x, y, -3 if r < 1.6 else -1, x, y, 3 if r < 1.6 else 1, GREY if r < 1.6 else DARK)
        elif r < 5.9:
            if abs(math.radians(a) * r) < 0.8:
                fill(x, y, -1, x, y, 1, ORANGE)
        elif r < 7.3:
            fill(x, y, -2, x, y, 2, ORANGE)
        elif r < 10.65:
            if -9 <= a <= 14:
                if r >= 9.55 or a > 7:
                    fill(x, y, -2, x, y, 2, steel)
                elif a > -4 or r > 8.6:
                    put(x, y, -2, steel), put(x, y, 2, steel)
            elif -15 <= a < -9 and r >= 9.4:
                for v in (-2, 0, 2):
                    put(x, y, v, DARK)

# Two arms hold it: a slim one on the sunny side, and on the other the drive and the way out to the front
for x in range(13, 27):
    put(x, 11, 4, paint), put(x, 10, 4, paint if x > 16 else None), put(x, 9, 4, paint if x > 21 else None)
for x in range(WX - 2, WX + 3):
    for y in range(WY - 2, WY + 3):
        r = polar(x, y)[0]
        if r <= 2.5:
            put(x, y, 4, paint if r > 1.3 else BLACK), put(x, y, 3, GREY if r < 1.6 else None)
for x in range(4, 27):
    fill(x, 8, -4, x, 10, -4, paint)
    if x % 4 and x > 5:
        put(x, 9, -4, GREY)
for x in range(WX - 3, WX + 4):
    for y in range(WY - 3, WY + 4):
        r = polar(x, y)[0]
        if r <= 3.3:
            fill(x, y, -5, x, y, -4, paint if r > 2.2 else GREY if r > 1 else BLACK)
fill(18, 11, -5, 22, 12, -4, GREY), fill(18, 13, -5, 22, 13, -5, stairs("polished_deepslate", "south")), fill(18, 13, -4, 22, 13, -4, stairs("polished_deepslate", "north"))
put(20, 13, -5, "iron_trapdoor[facing=north,half=bottom,open=false]"), put(20, 13, -4, "iron_trapdoor[facing=north,half=bottom,open=false]")

# The platform beside it, out to the front, where one steps into a bucket
for x in range(4, 27):
    for v in range(-8, -3):
        under_gear = v >= -5 and abs(x - WX) <= 3
        floor(x, 10, C(x) + v, d.get(x, 10, C(x) + v) if under_gear and d.get(x, 10, C(x) + v) else paint if v in (-8, -4) else GRATE, rail=not under_gear)
for x in (5, 9, 17, 23):
    fill(x, 9, -8, x, 9, -4, paint)
for x in (6, 7):
    for v in (-1, 0, 1):
        d.clear(x, 10, C(x) + v, x, 14, C(x) + v)
        floor(x, 9, C(x) + v, "coarse_dirt", rail=False)
        put(x, 8, v, steel)
    d.clear(x, 11, C(x) - 2, x, 14, C(x) - 2)
    floor(x, 10, C(x) - 2, steel, rail=False), floor(x, 10, C(x) - 3, GRATE, rail=False)
for x in (5, 8):
    floor(x, 10, C(x) - 3, paint)
fill(8, 9, -2, 8, 10, 2, ORANGE)
d.clear(4, 12, C(5) - 1, 5, 15, C(5) + 1)                  # its lip is worn down, so one looks out over the pit
put(6, 10, 1, "loot:tools[facing=north]")

# ---------------------------------------------------------------- the wheel boom

B1, B2 = 26, 44


def h(x):
    """Surface of the boom's floor in half layers."""
    return UPPER * 2 + 2 - min(20, max(0, B2 - x))


def base(x):
    return (h(x) - 1) // 2


def ramp(x, v, block=GRATE, rail=True):
    if h(x) % 2:
        floor(x, base(x), C(x) + v, slab(STEP), rail, half=True)
    else:
        floor(x, base(x), C(x) + v, block, rail)


for x in range(24, B2 + 1):                              # the truss, the belt and a narrow way in it, a wide one on the north side
    b = base(x)
    k = (x - B1) % 6
    if x >= B1:
        for v in (-3, 3):
            put(x, b, v, paint), put(x, b + 6, v, paint)
            if k == 0:
                fill(x, b - 1, v, x, b + 5, v, paint)
        if k == 0:
            fill(x, b + 6, -3, x, b + 6, 3, paint), fill(x, b - 1, -7, x, b - 1, 3, GREY)
            put(x, b + 6, -1, LAMP)
    for v in range(0, 3):
        put(x, b, v, GREY)
        put(x, b + 1, v, BLACK if v == 1 else ROLLER_X if x % 3 == 0 else "blackstone_slab[type=bottom]")
    for v in (-1, -2):
        ramp(x, v, rail=False)
    if chance(x, 77) < 0.55 and x > 26:
        put(x, b + 2, 1, ("coarse_dirt", "tuff", "deepslate_coal_ore", "gravel")[int(chance(x, 78) * 4)])
    for v in range(-7, -3):
        ramp(x, v, paint if v == -7 else GRATE)
for n, x in enumerate((26, 32, 38)):
    for v in (-3, 3):
        rod(x, base(x) + 6 * (1 - n % 2), C(x) + v, x + 6, base(x + 6) + 6 * (n % 2), C(x + 6) + v, paint)
for x in (24, 25, 27, 28, 42, 43):                       # ways between the two walks
    d.clear(x, base(x) + 1, C(x) - 3, x, base(x) + 3, C(x) - 3)
    ramp(x, -3, paint, rail=False)
# Where the buckets empty themselves: a mouth beside the top of the wheel, over the start of the belt
for x in range(23, 28):
    top = 17 - max(0, x - 25)
    fill(x, 13, 3, x, top, 3, GREY), fill(x, 14, -1, x, top, -1, GREY), fill(x, top, 0, x, top, 2, GREY if x > 24 else None)
fill(28, 13, 0, 28, 15, 2, GREY)
fill(23, 11, 0, 23, 12, 3, GREY), fill(24, 10, 3, 25, 12, 3, GREY)
fill(23, 17, -1, 23, 18, 3, hazard), fill(23, 17, 0, 23, 18, 2, None)
fill(24, 13, -1, 24, 13, -1, LAMP)

# ---------------------------------------------------------------- the driver's cab, hung out beside the wheel

for x in range(17, 24):
    for v in range(-13, -8):
        edge, corner = v in (-13, -9) or x in (17, 23), v in (-13, -9) and x in (17, 23)
        floor(x, 10, C(x) + v, paint if edge else GREY, rail=False)
        put(x, 14, v, paint if edge else PALE)
        if edge:
            fill(x, 11, v, x, 13, v, paint if corner or x == 23 or v == -9 and x > 20 else "light_gray_stained_glass")
for v in range(-13, -8):
    put(16, 14, v, stairs("polished_blackstone", "east", top=True)), put(16, 10, v, stairs("polished_blackstone", "east", top=True))
fill(18, 9, -11, 22, 9, -11, paint)
d.door(21, 11, C(21) - 9, "north", "acacia", open=True)
put(19, 11, -11, stairs("dark_oak", "east"))
for v in (-12, -11, -10):
    put(18, 11, v, GREY)
put(18, 12, -12, "lever[face=floor,facing=west]"), put(18, 12, -10, "lever[face=floor,facing=west]"), put(18, 12, -11, "stone_button[face=floor,facing=west]")
put(22, 11, -12, "jukebox"), put(22, 12, -12, "potted_cactus"), put(22, 11, -11, "loot:home[facing=west]")
put(20, 14, -11, LAMP), put(17, 15, -10, LAMP), put(17, 15, -12, LAMP)
fill(22, 15, -11, 22, 16, -11, RAIL)

# ---------------------------------------------------------------- the tower, from the deck to the top

TX1, TX2, TZ = 45, 49, 37                                # five by eleven, square to the plot


def level(y):
    """Landings lie at the south end on layers 15, 25... and at the north end on 20, 30..."""
    return (TZ - 4, TZ - 3) if (y - DECK) // 5 % 2 else (TZ + 3, TZ + 4)


for y in range(DECK + 1, TOP):
    up = (y - DECK) % 5
    for x in (TX1, TX2):
        for z in (TZ - 5, TZ + 5):
            d.set(x, y, z, paint)
        for z in range(TZ - 4, TZ + 5):
            if y <= ROOF:
                d.set(x, y, z, paint if up == 0 else siding if abs(z - TZ) != 2 or up not in (2, 3) else "light_gray_stained_glass")
            elif up == 0:
                d.set(x, y, z, paint)
            elif round(abs(z - TZ) * 5 / 5) == (5 - up if (y // 5) % 2 else up):
                d.set(x, y, z, GREY)
    for z in (TZ - 5, TZ + 5):
        for x in range(TX1 + 1, TX2):
            if y <= ROOF:
                d.set(x, y, z, paint if up == 0 else siding)
            elif up == 0 or x - TX1 == (up if (y // 5) % 2 else 4 - up):
                d.set(x, y, z, paint if up == 0 else GREY)
for n, y in enumerate(range(DECK, TOP, 5)):
    south = n % 2 == 1
    x = 48 if south else 46
    for i in range(5):
        z = TZ - 2 + i if south else TZ + 2 - i
        d.set(x, y + 1 + i, z, stairs(STEP, "south" if south else "north"))
        floors[x, (y + 1 + i) * 2 + 2, z] = False
        d.set(47, y + 1 + i, z, paint), d.set(47, y + 2 + i, z, RAIL)
        side = 49 if south else 45
        if d.get(side, y + 2 + i, z) is None:
            d.set(side, y + 2 + i, z, RAIL)
    if y > DECK:
        for z in level(y):
            for x in (46, 47, 48):
                floor(x, y, z, GRATE, rail=False)
            for x in (45, 49):
                if d.get(x, y + 1, z) is None:
                    d.set(x, y + 1, z, RAIL)
        z = TZ + 5 if level(y)[1] > TZ else TZ - 5
        for x in (46, 47, 48):
            if d.get(x, y + 1, z) is None:
                d.set(x, y + 1, z, RAIL)
        d.set(47, y + 4, level(y)[0] if z < TZ else level(y)[1], LAMP) if y > ROOF else None


def doorway(x1, y, z1, x2, z2, high=3):
    d.clear(x1, y + 1, z1, x2, y + high, z2)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            floor(x, y, z, STEP, rail=False)


doorway(45, DECK, TZ - 4, 45, TZ - 3)
doorway(47, DECK, TZ + 5, 48, TZ + 5)
doorway(45, UPPER, TZ - 4, 45, TZ - 3)

# The platform on top
for x in range(43, 52):
    for z in range(TZ - 7, TZ + 8):
        if x in (43, 51) and abs(z - TZ) > 5:
            continue
        if not (x == 48 and abs(z - TZ) <= 2):
            floor(x, TOP, z, paint if x in (43, 51) or abs(z - TZ) == 7 else GRATE)
        if (x in (45, 49) and abs(z - TZ) < 7) or abs(z - TZ) == 5:
            d.set(x, TOP - 1, z, paint)
d.box(45, 43, TZ - 6, 49, 43, TZ - 6, GREY), d.box(45, 43, TZ + 6, 49, 43, TZ + 6, GREY)
for z in (TZ - 6, TZ + 6):                               # the sheaves that the stays run over
    d.box(44, 44, z, 50, 44, z, GREY)

# ---------------------------------------------------------------- the engine house

HX1, HX2, HV = 50, 62, 6


def cladding(x, y, z):
    return paint(x, y, z) if y == ROOF else GREY if y == DECK + 1 else siding(x, y, z)


for y in (DECK, UPPER, ROOF):
    for x in range(HX1, HX2 + 1):
        for v in range(-HV, HV + 1):
            if y > DECK or d.get(x, y, C(x) + v) is None:
                edge = abs(v) == HV or x == HX2
                floor(x, y, C(x) + v, {UPPER: PALE if edge else "smooth_stone", ROOF: paint if edge else GREY, DECK: GREY if edge else STEP}[y], rail=y == ROOF)
            else:
                floors[x, y * 2 + 2, C(x) + v] = False
for x in range(HX1, HX2 + 1):
    for v in (-HV, HV):
        fill(x, DECK + 1, v, x, ROOF - 1, v, cladding)
        if (x - HX1) % 4 in (2, 3) and x < HX2 - 1:
            fill(x, UPPER + 2, v, x, UPPER + 3, v, "light_gray_stained_glass")
            fill(x, DECK + 2, v, x, DECK + 3, v, "light_gray_stained_glass" if v > 0 else "iron_trapdoor[facing=north,half=bottom,open=true]")
fill(HX2, DECK + 1, -HV, HX2, ROOF - 1, HV, cladding)
for z in range(C(HX1) - HV, C(HX1) + HV + 1):
    for y in range(DECK + 1, ROOF + 1):
        if d.get(TX2, y, z) is None:
            d.set(TX2, y, z, cladding)
# Under the overhang at the back
for x in range(59, 63):
    for v in (-HV, HV):
        put(x, 14, v, paint)
fill(62, 14, -HV, 62, 14, HV, paint)
doorway(49, DECK, TZ + 3, 49, TZ + 4)
doorway(49, UPPER, TZ - 4, 49, TZ - 3)
doorway(49, ROOF, TZ + 3, 49, TZ + 4)

# A gallery along the sunny side, from the shop to the counterweight
for x in range(50, 63):
    for v in range(7, 10):
        floor(x, UPPER, C(x) + v, GREY if v == 9 else GRATE)
    if x % 4 == 2:
        rod(x, 17, C(x) + 6, x, 19, C(x) + 8, GREY)
for x, v in ((63, 5), (63, 6), (63, 7), (64, 5), (64, 6), (64, 7)):
    floor(x, UPPER, C(x) + v, GREY)
for x, v in ((52, 6), (53, 6)):
    d.clear(x, UPPER + 1, C(x) + v, x, UPPER + 3, C(x) + v)
fill(52, UPPER + 1, 6, 53, UPPER + 4, 6, "white_concrete")
d.door(53, UPPER + 1, C(53) + 6, "north", "acacia")
d.clear(54, UPPER + 2, C(54) + 6, 54, UPPER + 3, C(54) + 6), fill(54, UPPER + 2, 6, 55, UPPER + 3, 6, "light_gray_stained_glass")
for x in (57, 58):                                       # and a double door for the hall below
    d.clear(x, DECK + 1, C(x) + 6, x, DECK + 3, C(x) + 6)
    floors[x, DECK * 2 + 2, C(x) + 6] = False

# ---- Engine hall. Winches for the boom, motors, switchboards, the hatch
for x in (52, 56):
    for v in range(-5, 0):
        disk = v in (-5, -1)
        for a in (-1, 0, 1):
            for b in (0, 1, 2):
                put(x + a, DECK + 1 + b, v, (ORANGE if (a, b) != (0, 1) else BLACK) if disk else ("polished_basalt[axis=z]" if (a or b != 1) else GREY))
    d.box(x, DECK + 4, C(x) - 3, x, UPPER - 1, C(x) - 3, CHAIN)
for v in (-3, 1):
    fill(58, DECK + 1, v, 60, DECK + 2, v + 1, GREY)
    for x in (58, 60):
        put(x, DECK + 3, v, stairs("polished_deepslate", "south")), put(x, DECK + 3, v + 1, stairs("polished_deepslate", "north"))
    put(59, DECK + 3, v, "iron_trapdoor[facing=north,half=bottom,open=false]"), put(59, DECK + 3, v + 1, "iron_trapdoor[facing=north,half=bottom,open=false]")
    put(57, DECK + 2, v, ORANGE) if v < 0 else None
for v in range(-5, 6):
    if v in (-1, 3):
        put(61, DECK + 1, v, "barrel[facing=up]")
        continue
    fill(61, DECK + 1, v, 61, DECK + 3, v, PALE)
    put(61, DECK + 3, v, LAMP if v % 3 == 0 else PALE)
    if d.get(60, DECK + 2, C(60) + v) is None:
        put(61, DECK + 2, v, PALE), d.set(60, DECK + 2, C(61) + v, "lever[face=wall,facing=west]" if v % 2 else "stone_button[face=wall,facing=west]")
put(50, DECK + 1, 5, "loot:tools[facing=north]"), put(51, DECK + 1, 5, "barrel[facing=up]") if d.get(51, 16, C(51) + 5) is None else None
for x in (52, 56, 60):
    put(x, UPPER, -2, LAMP)
# The hatch: five steps down into the ring
for i in range(5):
    for z in (35, 36):
        hole(53 + i, DECK, z), hole(53 + i, 14, z)
        d.set(53 + i, 11 + i, z, stairs(STEP, "east"))
        floors[53 + i, (11 + i) * 2 + 2, z] = False
        if i:
            d.set(53 + i, 10 + i, z, GREY)
for x, z in [(52, 34), (52, 35), (52, 36), (52, 37)] + [(x, z) for x in range(53, 58) for z in (34, 37)]:
    if d.get(x, DECK + 1, z) is None:
        d.set(x, DECK + 1, z, RAIL)

# ---- Upper floor: the shop first, then the canteen on the south side and the bunks on the north
fill(55, UPPER + 1, -5, 55, ROOF - 1, 5, "white_concrete")
fill(56, UPPER + 1, -1, 61, ROOF - 1, -1, "white_concrete")
for x in range(56, 62):
    for v in range(-5, 6):
        put(x, UPPER, v, ("yellow_terracotta" if (x + v) % 2 else "white_concrete") if v >= 0 else "spruce_planks" if v < -1 else STEP)
d.door(55, UPPER + 1, C(55) + 3, "east", "acacia", open=True)
d.door(59, UPPER + 1, C(59) - 1, "north", "acacia")
d.door(62, UPPER + 1, C(62) + 1, "east", "acacia", open=True)
# the shop
for x, v, block in ((50, -5, "anvil[facing=west]"), (51, -5, "crafting_table"), (52, -5, "smithing_table"), (53, -5, "crafting_table"), (54, -5, "loot:tools[facing=south]"),
                    (54, -3, "grindstone[face=floor,facing=west]"), (54, -2, "stonecutter[facing=west]"), (54, -1, "barrel[facing=west]"), (54, 0, "barrel[facing=up]"),
                    (51, -1, "blast_furnace[facing=south]"), (50, -2, "cauldron")):
    put(x, UPPER + 1, v, block)
for x in range(51, 54):
    put(x, UPPER + 3, -5, slab("spruce", top=True))
put(51, UPPER + 4, -5, "flower_pot")
put(54, UPPER + 2, 0, "iron_trapdoor[facing=west,half=bottom,open=false]")
for x in (51, 52):                                       # a tooth of the wheel, half repaired, on the bench
    put(x, UPPER + 1, 1, "spruce_slab[type=top]")
put(51, UPPER + 2, 1, PALE), put(52, UPPER + 2, 1, stairs("polished_diorite", "west"))
# the canteen
put(61, UPPER + 1, 5, "barrel[facing=up]"), put(61, UPPER + 1, 4, "smoker[facing=west]"), put(61, UPPER + 1, 3, "cauldron")
put(61, UPPER + 3, 4, "spruce_slab[type=top]"), put(61, UPPER + 3, 5, "loot:kitchen[facing=west]")
for x in (57, 58):
    put(x, UPPER + 1, 4, "spruce_slab[type=top]")
put(57, UPPER + 2, 4, "cake[bites=3]"), put(58, UPPER + 2, 4, "flower_pot")           # somebody's last day, or a birthday
put(56, UPPER + 1, 4, stairs("spruce", "west")), put(59, UPPER + 1, 4, stairs("spruce", "east"))
put(57, UPPER + 1, 2, stairs("spruce", "north")), put(58, UPPER + 1, 5, stairs("spruce", "south"))
put(56, UPPER + 2, 0, "target"), put(56, UPPER + 1, 1, "bookshelf")
# the bunks
for x in (56, 58, 60):
    z = C(x) - 4
    for up, colour in ((1, "orange"), (3, "gray")):
        if (x, up) != (58, 3):
            d.bed(x, UPPER + up, z + 1, "north", colour)
        if up == 3:
            d.set(x, UPPER + 2, z, slab("spruce", top=True)), d.set(x, UPPER + 2, z + 1, slab("spruce", top=True))
put(57, UPPER + 1, -5, "loot:home[facing=south]"), put(61, UPPER + 1, -5, "barrel[facing=south]"), put(61, UPPER + 2, -5, "barrel[facing=south]")
put(61, UPPER + 1, -2, "jukebox")
for x, v in ((52, 2), (58, 2), (58, -3)):
    put(x, ROOF, v, LAMP)

# ---- The roof
fill(53, ROOF + 1, -3, 57, ROOF + 2, 1, PALE), fill(53, ROOF + 3, -3, 57, ROOF + 3, 1, slab(STEP))
for x in range(53, 58):
    put(x, ROOF + 2, 1, GREY if x % 2 else PALE)
for v in (-2, 1):
    fill(60, ROOF + 1, v, 60, ROOF + 4, v, GREY), put(60, ROOF + 5, v, "iron_trapdoor[facing=north,half=bottom,open=false]")
put(52, ROOF + 1, 4, stairs("spruce", "north")), put(54, ROOF + 1, 4, stairs("spruce", "north")), put(53, ROOF + 1, 4, "barrel[facing=up]"), put(53, ROOF + 2, 4, "flower_pot")

# ---------------------------------------------------------------- the counterweight

KX = 77
for x in range(63, KX + 1):
    k = (x - 63) % 4
    for v in range(-4, 5):
        floor(x, UPPER, C(x) + v, paint if abs(v) == 4 or k == 0 else GRATE)
    if x < 70:
        for v in (-4, 4):
            put(x, UPPER - 1, v, paint), put(x, UPPER - 5, v, paint)
            put(x, UPPER - 4 + (0, 1, 2, 1)[k], v, GREY)
            if k == 0:
                fill(x, UPPER - 5, v, x, UPPER, v, paint)
        if k == 0:
            fill(x, UPPER - 5, -4, x, UPPER - 5, 4, paint)
for x in range(69, KX + 1):
    for v in range(-5, 6):
        for y in range(11, UPPER):
            shell = abs(v) == 5 or x in (69, KX) or y in (11, 19)
            core = 72 <= x <= 75 and -3 <= v <= 2 and 14 <= y <= 17
            if not core:
                band = y in (11, 19)
                put(x, y, v, (hazard if y == 11 else paint) if band else GREY if (x - 69) % 4 == 0 and abs(v) == 5 else "light_gray_concrete" if chance(x // 2, y // 2, v // 3, 3) > 0.2 else "smooth_stone")
    for v in (-5, 5):
        floor(x, UPPER, C(x) + v, paint)


def sign(draw):
    """The diamond of the mine, hollow, orange on black."""
    for a in range(-4, 5):
        for b in range(-4, 5):
            far = abs(a) + abs(b)
            draw(a, b, ORANGE if far in (2, 3) else BLACK if far < 5 else None)


sign(lambda a, b, block: d.set(KX, 15 + b, C(KX) + a, block) if abs(b) < 4 else None)
for side in (-6, 6):                                      # and twice on the tower, large enough to be read from the rim
    sign(lambda a, b, block: d.set(47 + a, 31 + b, TZ + side, block))
# Somebody had the ballast poured around a room
d.clear(75, 18, C(75) - 2, 75, UPPER, C(75) - 2)
hole(75, UPPER, C(75) - 2)
for y in range(14, UPPER + 1):
    put(75, y, -2, "ladder[facing=west]")
d.set(75, UPPER, C(75) - 2, "ladder[facing=west]"), floors.update({(75, UPPER * 2 + 2, C(75) - 2): False})
for x in range(72, 76):
    for v in range(-3, 3):
        put(x, 13, v, "spruce_planks")
put(72, 14, 2, "loot:treasure[facing=north]"), put(73, 14, 2, "barrel[facing=up]")
put(73, 14, -1, "crafting_table"), put(73, 15, -1, "candle[candles=2,lit=false]")
put(72, 14, -1, stairs("spruce", "west")), put(74, 14, 0, "spruce_slab[type=bottom]"), put(73, 14, -3, "spruce_slab[type=bottom]"), put(72, 14, -3, "decorated_pot")
put(74, 17, 0, LAMP)
# and a chair with a view on top of it
put(76, UPPER + 1, 1, stairs("spruce", "west")), put(76, UPPER + 1, 2, "barrel[facing=up]"), put(76, UPPER + 2, 2, "potted_red_tulip")

# ---------------------------------------------------------------- struts and stays

for side in (-1, 1):
    rod(49, 43, TZ + 5 * side, 61, ROOF + 1, C(61) + 5 * side, paint)
    d.box(49, 34, TZ + 5 * side, 55, 34, TZ + 5 * side, paint)
    rod(45, 44, TZ + 6 * side, 27, base(27) + 7, C(27) + 3 * side, BLACK)
    rod(45, 44, TZ + 5 * side, 38, base(38) + 7, C(38) + 3 * side, BLACK)
    rod(49, 44, TZ + 6 * side, 74, UPPER + 1, C(74) + 5 * side, BLACK)
    fill(74, UPPER + 1, 5 * side, 75, UPPER + 2, 5 * side, GREY)

# ---------------------------------------------------------------- inside the ring, and the discharge boom


def D(z):
    return PX - max(0, 27 - z) // 4


# The chute from the wheel boom, through the deck and into the ring
d.box(42, 13, 38, 44, UPPER + 1, 41, GREY), d.box(41, 17, 39, 41, 19, 40, paint)
d.clear(44, 11, 38, 46, 13, 39), d.box(42, 11, 38, 43, 13, 39, GREY)
d.box(45, 13, 38, 45, 13, 39, GREY)
for x in range(44, 52):                                  # the belt that takes over from it
    d.set(x, 11, 39, BLACK), d.set(x, 11, 38, BLACK if x % 3 else ROLLER_Z)
for z in range(25, 38):
    for x in (50, 51, 52):
        d.set(x, 11, z, BLACK if x == 51 else ROLLER_X if z % 3 == 0 else "blackstone_slab[type=bottom]")
for x, z, block in ((47, 38, "coarse_dirt"), (49, 39, "tuff"), (51, 31, "coarse_dirt"), (51, 28, "deepslate_coal_ore")):
    d.set(x, 12, z, block)
for x, z in ((46, 30), (58, 31), (57, 40), (47, 41)):    # the motors that turned it all
    d.box(x, 11, z, x, 12, z, ORANGE), d.set(x, 13, z, GREY), d.set(x, 14, z, DARK)
for x, z in ((55, 29), (56, 29), (45, 33)):
    d.set(x, 11, z, "barrel[facing=up]")
d.loot(49, 11, 41, "warehouse", "north")
for x, z in ((48, 38), (55, 33), (54, 41)):
    d.set(x, 14, z, LAMP)

TIP = 8
for z in range(TIP, 28):
    ring = math.hypot(0, z - PZ) < 10.7
    k = (TIP + 1 - z) % 4
    for u in range(-3, 4):
        x = D(z) + u
        if ring:
            if abs(u) < 3:
                d.clear(x, 11, z, x, 13, z)
            floor(x, 10, z, paint if abs(u) == 3 else GREY, rail=False)
            d.set(x, 9, z, paint)
        else:
            floor(x, 10, z, paint if abs(u) == 3 else GREY if u < 1 else GRATE, rail=False)
            if k == 0:
                d.set(x, 9, z, paint), d.set(x, 15, z, paint)
    for u in (-2, -1, 0):
        d.set(D(z) + u, 11, z, BLACK if u == -1 else ROLLER_X if z % 3 == 0 else "blackstone_slab[type=bottom]")
    if chance(z, 79) < 0.5 and z > TIP + 1:
        d.set(D(z) - 1, 12, z, ("coarse_dirt", "tuff", "gravel", "deepslate_coal_ore")[int(chance(z, 80) * 4)])
    if not ring:
        for u in (-3, 3):
            x = D(z) + u
            d.set(x, 15, z, paint)
            d.box(x, 11, z, x, 14, z, paint if k == 0 else None)
            if k:
                d.set(x, 10 + (0, 1, 2, 3)[k] + (1 if z // 4 % 2 else 0), z, GREY)
                if d.get(x, 11, z) is None:
                    d.set(x, 11, z, RAIL)
        if k == 0 and z % 8 == 1:
            d.set(D(z) + 1, 15, z, LAMP)

d.box(48, 10, 24, 48, 13, 25, paint)                     # closes a pocket beside the leg

# The station at its end: a hopper, a belt that leaves to the north, stairs to the ground
for x in range(43, 53):
    for z in range(5, 12):
        if (x, 22, z) in floors or 45 <= x <= 48 and z < TIP:
            continue
        floor(x, 10, z, paint if x in (43, 52) or z in (5, 11) else GRATE)
for x in (43, 52):
    for z in (5, 11):
        d.box(x, 1, z, x, 9, z, paint)
        d.box(x - 1, 1, z - 1, x + 1, 1, z + 1, GREY)
    rod(x, 2, 5, x, 9, 11, GREY), rod(x, 2, 11, x, 9, 5, GREY)
d.box(43, 9, 11, 52, 9, 11, paint), d.box(43, 9, 5, 52, 9, 5, paint)
for y in range(3, 13):
    grow = 1 if y > 8 else 0
    d.walls(45, y, 5 - 0, 48, y, 7, GREY if y < 9 else hazard if y == 12 else paint) if y > 3 else None
d.box(46, 10, 6, 47, 12, 7, None)
d.clear(46, 12, 7, 47, 13, 7), d.clear(46, 4, 6, 47, 12, 6)
d.box(46, 4, 6, 47, 10, 6, "coarse_dirt")                 # full to the brim, so nobody is trapped in it
for z in range(0, 9):
    d.box(46, 2, z, 47, 2, z, BLACK if z % 3 else ROLLER_X)
    d.set(45, 2, z, paint), d.set(48, 2, z, paint)
    if z % 3 == 1:
        d.box(45, 1, z, 48, 1, z, GREY)
d.mark(47, 2, 0, "belt", "north")
run(62, 1, 9, "west", 10, (-1, 0, 1, 2))
d.box(57, 1, 8, 57, 5, 8, paint), d.box(57, 1, 11, 57, 5, 11, paint)

# ---------------------------------------------------------------- what lies around on the floor of the pit

for x in range(0, 13):                                   # the last of the face it was digging
    for z in range(46, 68):
        n = 5.2 - math.hypot((x - 5) / 1.25, (z - 58) / 2.1) * 0.95 + smooth(x, z, 3, 11) * 1.6
        if 1 <= x and polar(x, 3)[0] > 7:
            for y in range(1, int(n) + 1):
                if d.get(x, y, z) is None and not (abs(z - C(x)) <= 3 and polar(x, y)[0] < 10.9):
                    d.set(x, y, z, ("coarse_dirt", "tuff", "deepslate_coal_ore" if chance(x, z, 12) < 0.3 else "coarse_dirt", "gravel" if d.get(x, y - 1, z) else "coarse_dirt")[(y - 1) % 4])


def spare(x0, z0, turn):
    """A bucket of the wheel on two timbers, as large as a car."""
    part = {}
    for z in (0, 4):
        for x in range(0, 5):
            part[x, 0, z] = "spruce_log[axis=x]"
    for x in range(0, 5):
        for z in range(0, 5):
            part[x, 1, z] = paint(x0 + x, 1, z0 + z)
            for y in (2, 3):
                if z in (0, 4) and x + y > 3 or x == 4:
                    part[x, y, z] = paint(x0 + x, y, z0 + z)
    for z in (0, 2, 4):
        part[-1 + 0, 1, z] = PALE
    part = {(x + 1, y, z): block for (x, y, z), block in part.items()}
    d.paste(part, x0, 1, z0, turn)


spare(20, 32, 0), spare(13, 36, 1)

# The drum with the cable that fed it
RX, RZ = 18, 17
for a in range(-5, 6):
    for y in range(1, 12):
        r = math.hypot(a, y - 6)
        for side in (-3, 3):
            if r <= 5.3 and (r > 4.2 or r < 1.5 or a == 0 or y == 6 or abs(a) == abs(y - 6)):
                d.set(RX + a, y, RZ + side, paint if r > 1.5 else GREY)
        if r <= 3.6:
            d.box(RX + a, y, RZ - 2, RX + a, y, RZ + 2, BLACK if (y + a) % 2 else "gray_wool")
for side in (-4, 4):
    rod(RX - 4, 1, RZ + side, RX, 6, RZ + side, GREY), rod(RX + 4, 1, RZ + side, RX, 6, RZ + side, GREY)
    d.box(RX - 5, 1, RZ + side, RX + 5, 1, RZ + side, paint)
z = RZ + 1
d.box(RX + 4, 1, z, RX + 4, 3, z, BLACK)
for x in range(RX + 5, 45):                              # it runs over the ground to the machine
    if chance(x, 90) < 0.35:
        d.set(x, 1, z, "polished_blackstone_slab[type=bottom]")
        z += 1
    d.set(x, 1, z, "polished_blackstone_slab[type=bottom]")
d.box(44, 1, z, 44, 9, z, BLACK)


def flood(x0, z0):
    """Lamps on a mast that can be towed."""
    d.box(x0 - 1, 1, z0 - 1, x0 + 1, 1, z0 + 1, GREY), d.box(x0, 2, z0, x0, 9, z0, "polished_blackstone_wall")
    d.box(x0 - 1, 10, z0, x0 + 1, 11, z0, LAMP), d.box(x0 - 1, 12, z0, x0 + 1, 12, z0, slab(STEP))
    d.set(x0 + 1, 2, z0 + 1, "lever[face=floor,facing=south]")


flood(3, 74), flood(8, 40), flood(74, 60), flood(30, 8)
for x, z in ((70, 58), (71, 59), (70, 60), (71, 57)):
    d.set(x, 1, z, "barrel[facing=up]")
d.set(70, 2, 58, "barrel[facing=up]")
d.box(73, 1, 66, 75, 4, 68, "light_blue_concrete"), d.box(74, 1, 67, 74, 3, 68, "air"), d.clear(74, 1, 67, 74, 3, 68)
d.door(74, 1, 68, "north", "acacia"), d.set(74, 3, 68, "light_blue_concrete"), d.set(74, 1, 67, "cauldron"), d.box(73, 5, 66, 75, 5, 68, "smooth_stone_slab[type=bottom]")
for i in range(4):                                       # plates for the crawlers
    d.box(8 + i % 2, 1 + i, 28, 10 + i % 2, 1 + i, 28, "polished_blackstone_bricks")

# ---------------------------------------------------------------- lamps along the walks

railings()
d.clear(50, ROOF + 1, 40, 50, ROOF + 1, 40)              # the door from the tower to the roof
for x in range(26, 46, 6):
    y = (h(x) + 1) // 2
    d.box(x, y, C(x) - 7, x, y + 1, C(x) - 7, RAIL), put(x, y + 2, -7, LAMP)
for x, z in ((5, C(5) - 8), (12, C(12) - 8)):
    d.box(x, 11, z, x, 12, z, RAIL), d.set(x, 13, z, LAMP)
for x in (64, 69, 76):
    for v in (-5, 5) if x > 69 else (-4, 4):
        fill(x, UPPER + 1, v, x, UPPER + 2, v, RAIL), put(x, UPPER + 3, v, LAMP)
for x, z in ((62, 53), (65, 53), (62, 44), (65, 44)):
    d.box(x, DECK + 1, z, x, DECK + 2, z, RAIL), d.set(x, DECK + 3, z, LAMP)
for x, z in ((35, 47), (35, 50), (69, 47), (69, 50), (50, 54), (54, 54)):
    d.box(x, 7, z, x, 8, z, RAIL), d.set(x, 9, z, LAMP)
for x, z in ((43, 5), (52, 5), (43, 11)):
    d.box(x, 11, z, x, 12, z, RAIL), d.set(x, 13, z, LAMP)
for angle in range(20, 360, 40):
    x, z = PX + round(11.6 * math.cos(math.radians(angle))), PZ + round(11.6 * math.sin(math.radians(angle)))
    if d.get(x, DECK + 1, z) == RAIL and d.get(x, DECK + 2, z) is None:
        d.set(x, DECK + 2, z, RAIL), d.set(x, DECK + 3, z, LAMP)
for z in (TZ - 7, TZ + 7):                               # and the highest of all
    d.box(47, TOP + 1, z, 47, TOP + 2, z, RAIL), d.set(47, TOP + 3, z, LAMP)
d.set(50, TOP + 1, TZ + 5, stairs("spruce", "east")), d.set(50, TOP + 1, TZ + 4, "loot:treasure[facing=west]")

d.save()
