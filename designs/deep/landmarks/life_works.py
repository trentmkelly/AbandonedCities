"""The house where they were made. A shell coiled like a nautilus: whoever comes in by the wide mouth follows the light in
the floor through ever smaller chambers, back to where it began. A keeper watched all of it from the tower in the middle."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import sculpt
from kit import Design, SIDES, stairs, slab, log

d = Design("life_works", "House of the made ones", world="deep", type="outer", size=35, entrance=26)
CX, CZ = 14, 17                          # the middle of the coil
WIDE, TURN = 18.9, 2.6                   # its reach at the east, and how much wider it gets with every turn
B = math.log(TURN) / (2 * math.pi)
MOUTH, END = 0.46, -6.0                  # angles of the mouth and of the end of the innermost chamber
NECK = 5.2                               # radius of the tower in the middle
COPPER, CUT, GRATE, BARS = "waxed_copper_block", "waxed_cut_copper", "waxed_copper_grate", "waxed_copper_bars"
GLOW, DARK, PANE, WHITE = "sea_lantern", "dark_prismarine", "light_blue_stained_glass", "smooth_quartz"


def solid(x, y, z):
    return d.get(x, y, z) not in (None, "water", "air")


def beside(x, y, z):
    return (x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)


# ---- The coil

def reach(turn):
    return WIDE * math.exp(B * turn)


def inner(turn):
    before = turn - 2 * math.pi
    return reach(before) if before >= END and reach(before) > NECK else NECK


def place(x, z):
    """Where a column lies: (angle along the coil, distance from the middle, inner edge, outer edge), or None outside."""
    r = max(math.hypot(x - CX, z - CZ), 0.01)
    turn = math.atan2(z - CZ, x - CX)
    first = math.log(r / WIDE) / B
    turn += 2 * math.pi * math.ceil((first - turn) / (2 * math.pi))
    if turn < END:                       # the coil stops here, and the last chamber reaches in to the tower
        turn += 2 * math.pi
    return (turn, r, inner(turn), reach(turn)) if turn <= MOUTH and r > NECK else None


def tall(turn):
    return 13.5 * math.exp(0.105 * min(turn, 0.2))


def inside(x, y, z, off=0.0):
    """True within the coil, or within one that is thicker by `off`."""
    at = place(x, z)
    if at is None:
        return False
    turn, r, near, far = at
    if near == NECK:                     # here the tower is the inner wall
        near -= 1.3
    half = (far - near) / 2
    return y > 0 and (abs(r - near - half) / max(half + off, 0.1)) ** 2.6 + ((y - 0.5) / max(tall(turn) + off, 0.1)) ** 2.6 <= 1


def spot(turn, across):
    """The block at this angle, `across` blocks in from the outer edge."""
    r = reach(turn) - across
    return round(CX + r * math.cos(turn)), round(CZ + r * math.sin(turn))


body = {(x, y, z) for x in range(35) for z in range(35) for y in range(1, 17) if inside(x, y, z)}
rooms = set()
for x, y, z in body:
    turn = place(x, z)[0]
    if inside(x, y, z, -1.15) and all(b in body or b[1] == 0 or math.hypot(b[0] - CX, b[2] - CZ) <= NECK or turn > 0.2 and place(b[0], b[2]) is None for b in beside(x, y, z)):
        rooms.add((x, y, z))


def skin(x, y, z):
    turn, r, near, far = place(x, z)
    if (turn - 0.1) % 0.44 < 0.24 * (y / tall(turn)) ** 0.7 and turn < 0.1 and y > tall(turn) * 0.3:
        return "roof"                    # flames of red metal, wide on the back and pointed below
    return "wall"


for x, y, z in body - rooms:
    turn, r, near, far = place(x, z)
    crest = abs(r - (near + far) / 2) < 1.7 and y > tall(turn) * 0.8
    d.set(x, y, z, PANE if crest and -3.2 < turn < -0.6 and (turn - 0.1) % 0.44 >= 0.24 else skin(x, y, z))
# The lip of the mouth
for x in range(35):
    for z in range(35):
        at = place(x, z)
        for y in range(1, 17):
            if at and at[0] > MOUTH - 0.12 and inside(x, y, z, 1.0) and not inside(x, y, z, -0.6):
                d.set(x, y, z, "trim")


# ---- The floor: a line of light that leads all the way in

def paint(x, z, block):
    if 0 <= x < 35 and 0 <= z < 35:
        d.set(x, 0, z, block)


for x in range(35):
    for z in range(35):
        at = place(x, z)
        paint(x, z, "paving" if at is None and math.hypot(x - CX, z - CZ) > NECK else DARK if at and int((at[0] + 9) / 0.22) % 2 else "polished_deepslate")
steps = 900
for i in range(steps):
    turn = END + (MOUTH - END) * i / steps
    near, far = inner(turn), reach(turn)
    r = near + (far - near) * 0.36
    paint(round(CX + r * math.cos(turn)), round(CZ + r * math.sin(turn)), GLOW if int(turn * r / 1.6) % 3 else COPPER)
for x in range(20, 31):                  # and out to the street
    for z in range(20, 35):
        if place(x, z) is None and abs(math.hypot(x - 9, z - 35.5) - 17.2) < 0.55:
            paint(x, z, GLOW if z % 3 else COPPER)
            paint(x + 1, z, "paving_2")
            paint(x - 1, z, "paving_2")


# ---- The tower: a neck, and on it a head that is nearly all eye

HEAD = 16.6


def head(x, y, z, off=0.0):
    return ((x - CX) / (7.0 + off)) ** 2 + ((z - CZ) / (7.0 + off)) ** 2 + ((y - HEAD) / (5.0 + off)) ** 2 <= 1


for x in range(CX - 9, CX + 10):
    for z in range(CZ - 9, CZ + 10):
        r = math.hypot(x - CX, z - CZ)
        for y in range(1, 13):
            if NECK - 1 < r <= NECK and (x, y, z) not in rooms:
                d.set(x, y, z, GLOW if y in (4, 8) and (x == CX or z == CZ) else "trim")
            elif r <= NECK - 1:
                d.clear(x, y, z, x, y, z)
skull = {(x, y, z) for x in range(CX - 8, CX + 9) for z in range(CZ - 8, CZ + 9) for y in range(10, 24) if head(x, y, z)}
gallery = {at for at in skull if all(b in skull for b in beside(*at))}
for x, y, z in skull:
    r = math.hypot(x - CX, z - CZ)
    if (x, y, z) in gallery:
        d.set(x, y, z, "air" if y >= 14 else "floor")
    elif 15 <= y <= 17 and round(math.atan2(z - CZ, x - CX) / (math.pi / 8)) % 4 != 2:
        d.set(x, y, z, PANE)
    elif y >= 19 and r <= 4.2:
        d.set(x, y, z, "purple_stained_glass" if r > 1.6 else "magenta_stained_glass")
    elif y >= 19 and r <= 5.3:
        d.set(x, y, z, COPPER)
    else:
        d.set(x, y, z, "wall")
# The neck is open below; through its middle goes the oldest of the cylinders, which ends in the gallery as a well
for x in range(CX - 4, CX + 5):
    for z in range(CZ - 4, CZ + 5):
        r = math.hypot(x - CX, z - CZ)
        if r <= NECK - 1:
            d.clear(x, 1, z, x, 12, z)
            paint(x, z, COPPER)
        if r < 1.5:
            d.box(x, 1, z, x, 13, z, "water")
        elif r < 2.3:
            for y in range(1, 13):
                d.set(x, y, z, "cyan_stained_glass" if y % 4 else CUT)
            d.set(x, 13, z, COPPER)
for z in (16, 17, 18):
    d.set(CX + 3, 13, z, "water")
# Steps that wind up around it, for those who walked
for i in range(24):
    a = i * 0.36 + 1.6
    x, z = round(CX + 3.9 * math.cos(a)), round(CZ + 3.9 * math.sin(a))
    if not solid(x, 1 + i // 2, z) and (x, z) not in ((CX + 3, 16), (CX + 3, 17), (CX + 3, 18)) and 1 + i // 2 < 12:
        d.set(x, 1 + i // 2, z, slab(CUT, top=i % 2 == 1))


# ---- The partitions between the chambers: thin crystal, each with a round way through

def partition(turn, glass, way=1.9):
    r0 = inner(turn) + (reach(turn) - inner(turn)) * 0.36
    for x, y, z in rooms:
        at = place(x, z)
        if abs(at[0] - turn) * at[1] <= 0.72:
            hole = math.hypot(at[1] - r0, y - 2.4)
            if hole > way:
                d.set(x, y, z, COPPER if hole <= way + 0.9 else glass)


partition(-0.52, "white_stained_glass", 2.3)
partition(-2.06, "light_blue_stained_glass", 2.1)
partition(-3.32, "purple_stained_glass", 1.9)
partition(-4.6, "tinted_glass", 1.6)
for x, y, z in rooms:                    # the coil ends in dark glass, behind which one sees the entrance hall
    turn, r, near, far = place(x, z)
    if turn < END + 0.13 or 0 <= turn - END - 2 * math.pi < 0.13 and r < reach(END) + 0.5:
        d.set(x, y, z, "tinted_glass" if y < 6 else "wall")
for x in range(CX, CX + 7):              # from the last chamber into the neck
    for z in range(CZ, CZ + 7):
        r, a = math.hypot(x - CX, z - CZ), math.atan2(z - CZ, x - CX)
        if NECK - 1.2 < r <= NECK + 0.4 and 0.6 < a < 1.15:
            d.clear(x, 1, z, x, 3, z)


# ---- Cylinders and what is in them

def tank(x0, z0, high, r=2.3, glass="light_blue_stained_glass", lid=True):
    """A cylinder of glass on a foot of copper, with a pipe from its lid to the roof."""
    for x in range(math.floor(x0 - r), math.ceil(x0 + r) + 1):
        for z in range(math.floor(z0 - r), math.ceil(z0 + r) + 1):
            m = math.hypot(x - x0, z - z0)
            if m > r + 0.01:
                continue
            d.set(x, 1, z, CUT if m > r - 1 else GLOW if m < 0.5 else COPPER)
            for y in range(2, high + 1):
                if m > r - 1:
                    d.set(x, y, z, glass)
            if lid:
                d.set(x, high + 1, z, CUT if m > r - 1 else GLOW if m < 0.5 else GRATE)
    if lid:
        y = high + 2
        while y < 16 and not solid(x0, y, z0):
            d.set(x0, y, z0, "waxed_copper_chain[axis=y]" if r < 2 else COPPER)
            y += 1


def worker(x, y, z):
    """One of copper."""
    d.set(x, y, z, "waxed_copper_chain[axis=y]")
    d.box(x, y + 1, z, x, y + 2, z, COPPER)
    d.set(x, y + 3, z, "waxed_chiseled_copper")
    d.set(x, y + 4, z, "waxed_lightning_rod[facing=up]")
    for side in (-1, 1):
        d.set(x + side, y + 2, z, "waxed_lightning_rod[facing=down]")


def horned(x, y, z):
    """One that stands upright, and has horns."""
    d.box(x, y, z, x, y, z, "bone_block[axis=y]")
    d.box(x, y + 1, z, x, y + 2, z, "brain_coral_block")
    d.set(x, y + 3, z, "bone_block[axis=z]")
    d.set(x - 1, y + 3, z, "horn_coral_wall_fan[facing=west]")
    d.set(x + 1, y + 3, z, "horn_coral_wall_fan[facing=east]")
    d.set(x, y + 1, z + 1, "sculk_vein[north=true]")


# The entrance hall. The largest was the last; it broke from inside, and something went out by the mouth
bx, bz = spot(0.0, 5.6)
tank(bx, bz, 8, 2.9)
for x in range(bx - 3, bx + 4):
    for z in range(bz - 3, bz + 4):
        for y in range(2, 9):
            m, a = math.hypot(x - bx, z - bz), math.atan2(z - bz, x - bx)
            if 1.9 < m <= 2.91 and abs(a - 1.75) < (1.6 if 4 <= y <= 6 else (x * 5 + z * 3) % 4 * 0.5):
                d.clear(x, y, z, x, y, z)
for x, z in ((bx - 2, bz + 4), (bx, bz + 4), (bx - 1, bz + 5), (bx - 3, bz + 5)):
    if not solid(x, 1, z) and solid(x, 0, z):
        d.set(x, 1, z, "light_blue_stained_glass_pane" if x % 2 else PANE)
for i in range(12):
    x, z = round(bx - 0.5 - i * 0.28), bz + 3 + i
    if z < 35 and d.get(x, 0, z) != GLOW:
        paint(x, z, "smooth_basalt")
# Where they were signed out: a bent desk before the tower
for i in range(24):
    a = -0.55 + i * 0.04
    x, z = round(CX + 8.0 * math.cos(a)), round(CZ + 8.0 * math.sin(a))
    if (x, 1, z) in rooms and not solid(x, 1, z) and d.get(x, 0, z) not in (GLOW,):
        d.set(x, 1, z, WHITE)
        if i % 9 == 4:
            d.set(x, 2, z, "amethyst_cluster[facing=up]")
        elif i % 9 == 8:
            d.set(x, 2, z, "waxed_copper_bulb[lit=true]")
d.loot(CX + 5, 1, CZ - 2, "armory", "east")
d.life(CX + 9, 9, CZ - 1, "guardian")

# The hall of cylinders
for turn, high, who in ((-0.86, 8, worker), (-1.29, 7, horned), (-1.74, 7, None)):
    x, z = spot(turn, 4.6)
    tank(x, z, high, glass="white_stained_glass" if who else PANE)
    if who:
        who(x, 2, z)
    else:                                # clean, lit, its door open
        for zz in range(z + 1, z + 4):
            d.clear(x, 2, zz, x, 4, zz)
for i in range(6):                       # along the tower, a row of beginnings
    a = -0.95 - i * 0.2
    x, z = round(CX + (NECK + 1.1) * math.cos(a)), round(CZ + (NECK + 1.1) * math.sin(a))
    if not solid(x, 1, z) and d.get(x, 0, z) != GLOW:
        d.set(x, 1, z, COPPER)
        d.set(x, 2, z, f"sea_pickle[pickles={1 + i % 4},waterlogged=true]" if i % 2 else "cyan_stained_glass")
gx, gz = spot(-1.08, 7.6)
d.life(gx, 8, gz, "guardian")

# The pens. The floors are worn into tracks
def pen_wall(turn):
    for back in range(8, 45):
        r = reach(turn) - back / 10
        x, z = round(CX + r * math.cos(turn)), round(CZ + r * math.sin(turn))
        if (x, 1, z) in rooms:
            d.box(x, 1, z, x, 4, z, "trim")


PENS = (-2.18, -2.55, -2.92, -3.27)
for turn in PENS[:-1]:
    pen_wall(turn)
for x in range(35):
    for z in range(35):
        at = place(x, z)
        if at and PENS[-1] < at[0] < PENS[0] and (x, 1, z) in rooms and d.get(x, 0, z) != GLOW:
            back = at[3] - at[1]
            which = next(i for i in range(3) if at[0] >= PENS[i + 1])
            middle = (PENS[which] + PENS[which + 1]) / 2
            if 4.0 <= back < 4.95 and not solid(x, 1, z) and abs(at[0] - middle) * at[1] > 0.6:
                d.box(x, 1, z, x, 4, z, BARS)
            elif back < 4.0 and not solid(x, 1, z):
                paint(x, z, "polished_deepslate")
                if 1.9 < back < 3.4 or abs(at[0] - middle) * at[1] < 0.6 and back >= 1.9:
                    paint(x, z, "polished_deepslate_slab[type=bottom]")
x, z = spot((PENS[0] + PENS[1]) / 2, 1.9)      # a shelf to lie on
d.set(x, 1, z, "smooth_quartz_slab[type=bottom]")
x, z = spot((PENS[1] + PENS[2]) / 2, 1.9)      # a ring in the wall
d.set(x, 2, z, "waxed_copper_chain[axis=y]")
d.set(x, 1, z, "waxed_copper_chain[axis=y]")
x, z = spot((PENS[2] + PENS[3]) / 2 - 0.12, 1.9)      # and in the last, somebody kept a garden
d.set(x, 1, z, "fire_coral")
x, z = spot((PENS[2] + PENS[3]) / 2 + 0.08, 1.9)
d.set(x, 1, z, "sea_pickle[pickles=2,waterlogged=true]")

# Where they were put together: a table, a mould, racks
x, z = spot(-3.75, 2.6)
for a in (-1, 0, 1):
    d.set(x + (a if abs(math.sin(-3.75)) > 0.7 else 0), 1, z + (0 if abs(math.sin(-3.75)) > 0.7 else a), "smooth_quartz_slab[type=top]")
d.set(x, 5, z, GLOW)
d.box(x, 6, z, x, 8, z, "waxed_copper_chain[axis=y]")
for turn, block in ((-4.05, "amethyst_block"), (-4.2, GRATE), (-4.35, COPPER)):
    x, z = spot(turn, 1.9)
    if not solid(x, 1, z):
        d.set(x, 1, z, block)
        d.set(x, 2, z, "amethyst_cluster[facing=up]" if block != COPPER else "waxed_lightning_rod[facing=up]")
x, z = spot(-3.45, 1.9)
d.loot(x, 1, z, "workshop", "south")

# ---- The gallery in the head: dry, warm, and somebody's home

def put(x, y, z, block):
    if d.get(x, y, z) != "air":
        raise ValueError(f"no room for {block} at {x, y, z}: {d.get(x, y, z)}")
    d.set(x, y, z, block)


for x, y, z in sorted(gallery):          # desks under the four windows
    r = math.hypot(x - CX, z - CZ)
    if y == 14 and r > 4.6 and (abs(x - CX) <= 2 and z < CZ or abs(z - CZ) <= 2 and x < CX):
        put(x, y, z, "warped_slab[type=top]")
put(CX, 15, CZ - 5, "waxed_lightning_rod[facing=north]")
put(CX - 1, 15, CZ - 5, "candle[candles=2,lit=true]")
put(CX + 1, 15, CZ - 5, "potted_warped_roots")
put(CX, 14, CZ - 4, stairs("warped", "south"))
put(CX - 5, 15, CZ + 1, "lantern[hanging=false]")
put(CX - 5, 15, CZ - 1, "amethyst_cluster[facing=up]")
put(CX - 4, 14, CZ, stairs("warped", "east"))
d.bed(CX + 1, 14, CZ + 4, "west", "white")
d.loot(CX + 2, 14, CZ + 4, "records", "north")
for x, z in ((CX - 3, CZ - 3), (CX - 4, CZ - 2), (CX + 3, CZ - 3), (CX + 4, CZ - 2)):
    put(x, 14, z, "bookshelf")
    put(x, 15, z, "bookshelf")
put(CX - 4, 14, CZ + 2, "water_cauldron[level=2]")
put(CX - 3, 14, CZ + 3, "barrel[facing=up,open=false]")
put(CX, 14, CZ + 3, "white_carpet")
put(CX + 1, 14, CZ + 3, "white_carpet")
for x, z in ((CX - 3, CZ), (CX - 3, CZ - 1), (CX, CZ - 3), (CX + 1, CZ - 3)):
    put(x, 14, z, "purple_carpet")

# ---- Under the tower, where the well leads: the first eight, or seven of them

for x in range(CX - 6, CX + 7):
    for z in range(CZ - 6, CZ + 7):
        r = math.hypot(x - CX, z - CZ)
        for y in range(-9, 0):
            if r <= 4.7 and -8 <= y <= -2:
                d.set(x, y, z, "water")
            elif r <= 5.8:
                d.set(x, y, z, DARK if y > -9 or int(r) % 2 else "polished_deepslate")
        if r < 1.5:
            d.box(x, -1, z, x, 0, z, "water")
AGES = ("waxed_", "waxed_exposed_", "waxed_weathered_", "waxed_oxidized_")
for i in range(8):                       # small ones of copper, each older than the last, all turned to the middle
    a = i * math.pi / 4
    x, z = round(CX + 4 * math.cos(a) * (0.8 if i % 2 else 1)), round(CZ + 4 * math.sin(a) * (0.8 if i % 2 else 1))
    d.set(x, -8, z, "chiseled_deepslate")
    d.set(x, -9, z, GLOW)
    if i != 2:
        d.set(x, -7, z, AGES[i % 4] + "cut_copper")
        d.set(x, -6, z, AGES[i % 4] + "chiseled_copper")
        d.set(x, -5, z, AGES[i % 4] + "lightning_rod[facing=up]")
d.box(CX - 1, -9, CZ - 1, CX + 1, -9, CZ + 1, "purple_stained_glass")
d.set(CX, -10, CZ, GLOW)
d.set(CX, -8, CZ, "amethyst_block")
d.loot(CX, -7, CZ, "vault", "south")

# ---- Outside: a ring to walk in, round and round

for x in range(2, 12):
    for z in range(26, 35):
        r = math.hypot(x - 6, z - 30)
        if r <= 4.3:
            paint(x, z, "paving_2" if r > 3.3 else "polished_deepslate_slab[type=bottom]" if 1.6 < r <= 2.6 else "polished_deepslate")
            if 3.2 < r <= 4.3 and not (x > 8 and abs(z - 30) <= 1):
                d.set(x, 1, z, BARS)
                d.set(x, 2, z, BARS)
d.box(6, 1, 30, 6, 3, 30, "trim_wall")
d.set(6, 4, 30, GLOW)

if "map" in sys.argv:
    for y in (2, 6):
        print("layer", y)
        for z in range(35):
            print(f"{z:2}", "".join("." if not solid(x, y, z) else {"wall": "#", "trim": "T", "roof": "R", "tinted_glass": "?"}.get(d.get(x, y, z), "o") for x in range(35)))
d.save()
