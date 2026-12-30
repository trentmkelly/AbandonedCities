"""A city hospital: wings around a healing garden.

  North    morgue and laboratory | chapel | kitchen, laundry | boiler house and chimney
  West     ambulance bay, emergency; operating theatre with a students' gallery; the anatomy collection
  Middle   the entrance hall; children's ward; the director; an attic
  East     canteen, pharmacy and pool; maternity; the long ward; isolation; a helicopter on the roof
  Between  the garden, the stair tower with its lookout, and lines on the floor that show the way
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("hospital", "Hospital")

WHITE, TILE, GREY = "white_concrete", "smooth_quartz", "light_gray_concrete"
RED, BLUE, GREEN, YELLOW, VIOLET = "red_concrete", "blue_concrete", "green_concrete", "yellow_concrete", "purple_concrete"
LAMP = "redstone_lamp"
BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
CURTAIN, CURTAIN_2 = "light_blue_stained_glass_pane", "white_stained_glass_pane"


# ------------------------------------------------------------------------------------------------ Tools

def face(side, plane):
    """A pen for one façade: put(along, layer, out, block), where out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    """The directions of lower and higher `along` on this façade."""
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def window(side, plane, middle, floor, style="arch", half=1, glass="glass_pane"):
    """A window 2 * half + 1 wide in the storey that stands on layer `floor`; a middle at .5 makes an even width."""
    put = face(side, plane)
    low, high = ends(side)
    first, last = math.ceil(middle - half), math.floor(middle + half)
    bottom, top = {"arch": (2, 4), "square": (2, 3), "high": (3, 4), "tall": (1, 4), "door": (1, 3), "low": (1, 3)}[style]
    for a in range(first, last + 1):
        for y in range(bottom, top + 1):
            put(a, floor + y, 0, glass)
        if bottom > 1:
            put(a, floor + bottom - 1, 1, slab("trim", top=True))
        if style in ("square", "door", "low"):
            put(a, floor + top + 1, 0, "trim")
    if style in ("arch", "tall") and half:
        put(first, floor + top, 0, stairs("trim", low, top=True))
        put(last, floor + top, 0, stairs("trim", high, top=True))
    if style == "door":
        for y in (1, 2):
            for a in {math.floor(middle), math.ceil(middle)}:
                put(a, floor + y, 0, "air")


def pier(side, plane, at, bottom, top, block="accent"):
    put = face(side, plane)
    for y in range(bottom, top + 1):
        put(at, y, 1, block)
    put(at, bottom, 1, "foundation")


def course(side, plane, first, last, y, block=None):
    """A string course along a façade, running round whatever already stands there."""
    dx, dz = SIDES[side]
    for a in range(first, last + 1):
        at = (plane + dx, y, a) if dx else (a, y, plane + dz)
        if d.get(*at) is None:
            d.set(*at, block or slab("trim"))


def cornice(side, plane, first, last, y):
    course(side, plane, first, last, y, stairs("trim", opposite(side), top=True))


def parapet(x1, z1, x2, z2, y, skip=lambda x, z: False):
    """A low wall with a coping round a flat roof on layer y."""
    def put(x, _, z):
        if not skip(x, z):
            d.set(x, y + 1, z, "wall")
            d.set(x, y + 2, z, slab("trim"))
    d.walls(x1, y + 1, z1, x2, y + 1, z2, put)


def partition(x1, z1, x2, z2, floor, band="cyan_terracotta", height=4):
    """An inner wall: a painted dado below, white above."""
    d.box(x1, floor + 1, z1, x2, floor + height, z2, lambda x, y, z: band if y <= floor + 1 else WHITE)


def opening(x1, z1, x2, z2, floor, height=3):
    d.clear(x1, floor + 1, z1, x2, floor + height, z2)


def tiles(x1, z1, x2, z2, y, one=WHITE, two=GREY):
    d.box(x1, y, z1, x2, y, z2, lambda x, _, z: one if (x + z) % 2 else two)


def lamps(floor, *spots):
    for x, z in spots:
        d.set(x, floor + 4, z, LAMP)


def stair(x, z, floors, main="north", floor="floor", cage=True):
    """A staircase with a turn on every half storey, inside 5 x 7 blocks from x, z. The main landings, three deep, lie
    on the `main` side. `floors` are the layers to stop at, five apart."""
    def at(row):
        return z + row if main == "north" else z + 6 - row
    away = opposite(main)
    for level in floors:
        for row in range(0, 3):
            d.box(x, level, at(row), x + 4, level, at(row), floor)
    for level in floors[:-1]:
        for row in range(3, 7):
            d.clear(x, level + 5, at(row), x + 4, level + 5, at(row))
    for level in floors[:-1]:
        for i in range(3):
            for w in (0, 1):
                d.set(x + w, level + 1 + i, at(2 + i), stairs("trim", away))
                if i:
                    d.set(x + w, level + i, at(2 + i), stairs("trim", main, top=True))
        d.box(x, level + 3, at(5), x + 4, level + 3, at(6), "trim")
        for i in range(2):
            for w in (3, 4):
                d.set(x + w, level + 4 + i, at(4 - i), stairs("trim", main))
                d.set(x + w, level + 3 + i, at(4 - i), stairs("trim", away, top=True))
        if cage:
            for row in (3, 4):
                d.box(x + 2, level + 1, at(row), x + 2, level + 5, at(row), BARS)


# ---- Furniture

def seat(x, y, z, facing, material="wood"):
    """A chair or sofa part. `facing` is where the sitter looks."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def bench(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def table(x, y, z, top=None):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top or "wood_pressure_plate")


def desk(x1, z1, x2, z2, y, facing="south"):
    """A desk top on upside-down stairs, seen from `facing`."""
    d.box(x1, y, z1, x2, y, z2, stairs("wood", facing, top=True))


def screen(x, y, z, facing):
    """A monitor: dark glass on its foot."""
    d.set(x, y, z, "black_stained_glass_pane" + ("[east=true,north=false,south=false,west=true]" if facing in ("north", "south") else "[east=false,north=true,south=true,west=false]"))


def drip(x, y, z):
    d.set(x, y, z, POST)
    d.set(x, y + 1, z, POST)


def curtain(x1, z1, x2, z2, y, block=CURTAIN, height=3):
    d.box(x1, y, z1, x2, y + height - 1, z2, block)


def basin(x, y, z, facing):
    """A wash basin with its tap, against the wall behind it."""
    d.set(x, y, z, "water_cauldron[level=2]")
    d.set(x, y + 1, z, f"tripwire_hook[attached=false,facing={facing}]")


def toilet(x, y, z, facing):
    d.set(x, y, z, stairs("quartz", opposite(facing)))


def bottles(x, y, z, facing, n=0):
    """A wall shelf with coloured bottles on it."""
    d.set(x, y, z, f"wood_trapdoor[facing={facing},half=top,open=false]")
    colours = ["brown", "green", "white", "light_blue", "red", "cyan", "yellow", "purple"]
    d.set(x, y + 1, z, f"{colours[(x * 5 + z * 3 + y + n) % 8]}_candle[candles={1 + (x * 7 + z * 11 + y) % 4},lit=false]")


def shelves(x1, z1, x2, z2, y, height, blocks):
    """Full racks, filled from a list in a fixed but irregular order."""
    d.box(x1, y, z1, x2, y + height - 1, z2, lambda x, h, z: blocks[(x * 7 + h * 5 + z * 3 + x * z) % len(blocks)])


def sickbed(x, y, z, facing, colour="white", side=None, stand=True):
    """A hospital bed, its foot at x, z, with a locker and a drip beside its head on the clockwise side (or `side` -1)."""
    d.bed(x, y, z, facing, colour)
    dx, dz = SIDES[facing]
    turn = 1 if side is None else side
    sx, sz = SIDES[ORDER[(ORDER.index(facing) + turn) % 4]]
    d.set(x + dx + sx, y, z + dz + sz, "barrel[facing=up]")
    if stand:
        drip(x + sx, y, z + sz)


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 55, 0, 55, "grass")
d.box(0, 0, 0, 55, 0, 3, "paving")
d.box(0, 0, 0, 0, 0, 55, "paving")
d.box(6, 0, 4, 6, 0, 55, "paving")
d.box(1, 0, 0, 5, 0, 55, "road")                                   # The ambulances' lane, right through
for z in range(2, 54, 4):
    if not 20 <= z <= 30:
        d.box(3, 0, z, 3, 0, z + 1, WHITE)
d.box(49, 0, 14, 55, 0, 55, "paving")
d.box(13, 0, 47, 40, 0, 55, "paving")

# ------------------------------------------------------------------------------------------------ Masses

WEST, EAST = (7, 15, 19, 46), (36, 15, 48, 46)


def mass(x1, z1, x2, z2, top, floors, roof="flat_roof"):
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.walls(x1, 1, z1, x2, top, z2, "wall")
    d.walls(x1, 1, z1, x2, 1, z2, "foundation")
    for level in floors:
        d.box(x1 + 1, level, z1 + 1, x2 - 1, level, z2 - 1, "floor")
    if roof:
        d.box(x1 + 1, top, z1 + 1, x2 - 1, top, z2 - 1, roof)


mass(19, 34, 36, 46, 20, (0, 5, 10, 15), "floor")                  # Middle
mass(*WEST, 15, (0, 5, 10))
mass(*EAST, 20, (0, 5, 10, 15))
mass(7, 4, 22, 15, 10, (0, 5))                                      # Morgue and laboratory
mass(33, 4, 48, 15, 10, (0, 5))                                     # Kitchen and laundry
d.box(19, 16, 34, 19, 20, 46, "wall")

# The bow at the south end of the east wing: a round day room on every floor
BOW = (42, 46)


def bow(inner, outer, y1, y2, block, front=46):
    for x in range(33, 52):
        for z in range(front + 1, 56):
            if inner < math.hypot(x - BOW[0], z - BOW[1]) <= outer:
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block)


bow(-1, 6.05, 0, 0, "floor")
bow(5.05, 6.05, 1, 20, "wall")
bow(5.05, 6.05, 1, 1, "foundation")
for level in (5, 10, 15):
    bow(-1, 5.05, level, level, "floor")
bow(-1, 5.05, 20, 20, "flat_roof")
for level in (0, 5, 10, 15):
    d.clear(37, level + 1, 46, 47, level + 4, 46)
    d.box(37, level, 46, 47, level, 46, "floor")
d.box(37, 20, 46, 47, 20, 46, "flat_roof")

# ------------------------------------------------------------------------------------------------ Stair tower

T = (13, 40, 19, 48)
d.box(13, 0, 40, 19, 0, 48, "floor")
d.walls(13, 1, 40, 19, 29, 48, "wall")
d.clear(14, 1, 41, 18, 40, 47)
stair(14, 41, (0, 5, 10, 15, 20, 25, 30), "north")

# ------------------------------------------------------------------------------------------------ Façades

GLASS = "glass_pane"

# West: piers every four blocks, big arched windows, and the theatre's bow
for top, places in ((16, (46, 42, 38, 34, 30, 20, 16)), (11, (12, 8, 4))):
    for z in places:
        pier("west", 7, z, 1, top)
        d.set(6, top + 1, z, slab("trim"))
for z in (44, 40, 36, 32, 18):
    window("west", 7, z, 0, "square")
    window("west", 7, z, 5, "arch")
    window("west", 7, z, 10, "square")
for z in (14, 10, 6):
    window("west", 7, z, 5, "arch")
window("west", 7, 14, 0, "square")
for y in (5, 10):
    course("west", 7, 4, 46, y)
cornice("west", 7, 15, 46, 15)
cornice("west", 7, 4, 14, 10)

# South end of the west wing
pier("south", 46, 7, 1, 16)
d.set(7, 17, 47, slab("trim"))
for level, style in ((0, "square"), (5, "arch"), (10, "square")):
    window("south", 46, 10, level, style)
for y in (5, 10):
    course("south", 46, 8, 12, y)
cornice("south", 46, 8, 12, 15)

# Tower: corner piers in the second material, tall slots, corbels
for x in (13, 19):
    for z in (40, 48):
        d.box(x, 1, z, x, 29, z, "accent")
d.walls(13, 1, 40, 19, 1, 48, "foundation")
for x in (15, 17):
    d.box(x, 3, 48, x, 18, 48, GLASS)
    d.set(x, 2, 49, slab("trim", top=True))
    d.set(x, 19, 48, "trim")
d.box(16, 3, 48, 16, 18, 48, "accent")
for y in (4, 9, 14):
    d.box(15, y, 48, 17, y, 48, "trim")
for level in (15, 20, 25):
    d.box(13, level + 2, 43, 13, level + 3, 44, GLASS)
# The sign of a hospital, on the two faces that see the street
def emblem(side, plane, middle, y):
    """A board seven blocks square, standing out from the wall."""
    put = face(side, plane)
    for a in range(-3, 4):
        for up in range(-3, 4):
            cross = min(abs(a), abs(up)) == 0 and max(abs(a), abs(up)) < 3
            put(middle + a, y + up, 1, WHITE if cross else GREEN)
        put(middle + a, y + 4, 1, slab("trim"))
        put(middle + a, y - 4, 1, stairs("trim", opposite(side), top=True))
emblem("south", 48, 16, 24)
emblem("west", 13, 44, 24)

# Lookout on top
for x in range(12, 21):
    for z in range(39, 50):
        if x in (12, 20) or z in (39, 49):
            side = "north" if z == 39 else "south" if z == 49 else "west" if x == 12 else "east"
            d.set(x, 29, z, stairs("trim", opposite(side), top=True))
            d.set(x, 30, z, "trim")
        elif not 13 < x < 19 or not 40 < z < 48:
            d.set(x, 30, z, "floor")
d.walls(13, 29, 40, 19, 29, 48, "accent")
for x in range(12, 21):
    for z in range(39, 50):
        if x in (12, 20) or z in (39, 49):
            corner = x in (12, 20) and z in (39, 49)
            post = corner or (x == 16 and z in (39, 49)) or (z == 44 and x in (12, 20))
            if post:
                d.box(x, 31, z, x, 34, z, "accent")
            else:
                d.set(x, 31, z, "trim_wall")
                d.set(x, 34, z, "trim")
for x, z, a in ((13, 39, "west"), (15, 39, "east"), (17, 39, "west"), (19, 39, "east"), (13, 49, "west"), (15, 49, "east"), (17, 49, "west"), (19, 49, "east")):
    d.set(x, 34, z, stairs("trim", a, top=True))
for z, a in ((40, "north"), (43, "south"), (45, "north"), (48, "south")):
    for x in (12, 20):
        d.set(x, 34, z, stairs("trim", a, top=True))
d.box(13, 35, 40, 19, 35, 48, "floor")
peak = d.hip_roof(11, 38, 21, 50, 35)
d.box(12, 35, 39, 20, 35, 49, lambda x, y, z: "wall" if x in (12, 20) or z in (39, 49) else None)
d.box(16, peak, 43, 16, peak + 1, 43, "trim")
d.box(16, peak + 2, 43, 16, peak + 5, 43, "lightning_rod[facing=up]")

# ---- Entrance block

for x in (20, 25, 30, 35):
    pier("south", 46, x, 1, 19)
for a, b in ((21, 24), (31, 34)):                                  # The hall's tall windows
    d.box(a, 2, 46, b, 9, 46, GLASS)
    d.box(a, 5, 46, b, 5, 46, "trim")
    d.set(a, 9, 46, stairs("trim", "west", top=True))
    d.set(b, 9, 46, stairs("trim", "east", top=True))
    d.box(a, 1, 47, b, 1, 47, slab("trim", top=True))
d.box(26, 6, 46, 29, 9, 46, GLASS)
d.set(26, 9, 46, stairs("trim", "west", top=True))
d.set(29, 9, 46, stairs("trim", "east", top=True))
course("south", 46, 20, 35, 10, "trim")
for middle in (22.5, 27.5, 32.5):
    window("south", 46, middle, 10, "arch", 1.5)
    window("south", 46, middle, 15, "door" if middle == 27.5 else "square", 1.5)
course("south", 46, 20, 35, 15)
cornice("south", 46, 20, 35, 19)
d.box(26, 15, 47, 29, 15, 48, slab("trim", top=True))               # The director's balcony
for x in (26, 28, 29):
    d.set(x, 14, 47, stairs("trim", "north", top=True) if x != 28 else None)
d.box(26, 16, 48, 29, 16, 48, "trim_wall")

# The way in and its canopy
d.box(26, 1, 46, 29, 3, 46, "air")
for x, hinge in ((26, "left"), (27, "right"), (28, "left"), (29, "right")):
    d.door(x, 1, 46, "north", hinge=hinge, open=x in (27, 28))
d.box(26, 3, 46, 29, 4, 46, GLASS)
d.box(23, 5, 47, 32, 5, 52, "trim")
d.box(24, 5, 48, 31, 5, 51, "wood")
d.box(24, 6, 48, 31, 6, 51, slab("trim"))
for x in range(23, 33):
    d.set(x, 6, 52, slab("trim"))
for z in range(47, 52):
    d.set(23, 6, z, slab("trim"))
    d.set(32, 6, z, slab("trim"))
for x in (24, 31):
    for z in (48, 52):
        d.box(x, 1, z, x, 4, z, "trim_wall")
        d.set(x, 1, z, "trim")
        d.set(x, 4, z, "trim")
for x in (25, 30):
    d.set(x, 4, 52, stairs("trim", "west" if x == 25 else "east", top=True))
for x in (26, 29):
    for z in (49,):
        d.set(x, 5, z, LAMP)

# ---- The big roof, with a gable to the street

def slope(x, z):
    main = 20 + min(z - 33, 47 - z)
    cross = 22 + min(x - 22, 33 - x) if z >= 40 and 22 <= x <= 33 else 0
    return main, cross


for x in range(19, 38):
    for z in range(33, 48):
        if x <= 20 and z >= 39:
            continue
        main, cross = slope(x, z)
        if cross > main:
            d.set(x, cross, z, stairs("roof", "east" if x < 28 else "west"))
        else:
            d.set(x, main, z, slab("roof") if z == 40 else stairs("roof", "south" if z < 40 else "north"))
        top = max(main, cross)
        if x in (19, 36) or z == 46 and 22 <= x <= 33:
            d.box(x, 21, z, x, top - 1, z, "wall") if 34 <= z <= 46 else None
d.box(20, 21, 40, 20, 26, 46, lambda x, y, z: "wall" if y < slope(x, z)[0] else "roof" if y == slope(x, z)[0] else None)
for x in range(26, 30):                                            # Round window in the gable
    for y in range(22, 26):
        d.set(x, y, 46, GLASS)
for x, side in ((26, "west"), (29, "east")):
    d.set(x, 22, 46, stairs("trim", side))
    d.set(x, 25, 46, stairs("trim", side, top=True))
d.box(26, 21, 47, 29, 21, 47, slab("trim", top=True))
d.box(27, 28, 46, 28, 28, 47, slab("trim"))


def dormer(x):
    """A window in the slope towards the garden."""
    d.clear(x, 21, 35, x, 25, 37)
    for z in (35, 36, 37):
        for side in (-1, 1):
            for y in range(slope(x, z)[0] + 1, 24):
                d.set(x + side, y, z, "wall")
            if z < 37:
                d.set(x + side, 24, z, stairs("roof", "east" if side < 0 else "west"))
        d.set(x, 25, z, slab("roof"))
    d.set(x, 21, 35, "wall")
    d.box(x, 22, 35, x, 23, 35, GLASS)
    d.set(x, 24, 35, "trim")


for x in (24, 31):
    dormer(x)

# ---- East: balconies all along, sweeping round the bow

def rim(x, z):
    """How far this place stands out from the east wing, for the balconies."""
    return math.hypot(x - BOW[0], z - BOW[1]) if z > 46 else x - 42 if x > 48 and z >= 16 else 0


for level in (5, 10, 15, 20):
    for x in range(34, 53):
        for z in range(15, 56):
            r = rim(x, z)
            if 6.05 < r <= (8.6 if level < 20 else 7.3) and x >= 35:
                d.set(x, level, z, slab("trim", top=True))
                if level < 20 and (r > 7.6 or z == 16 and x > 48):
                    d.set(x, level + 1, z, "accent")
for z in range(16, 47, 5):
    d.box(50, 1, z, 50, 19, z, "trim_wall")
    for level in (0, 5, 10, 15):
        d.set(50, level + 1, z, "accent" if level else "foundation")
        d.set(50, level + 4, z, stairs("trim", "west", top=True))
for x, z in ((50, 48), (47, 52), (42, 54), (37, 52)):
    d.box(x, 1, z, x, 4, z, "trim_wall")
    d.set(x, 1, z, "foundation")
for level in (0, 5, 10, 15):
    for z in range(17, 46, 5):
        if level == 0 and z in (32,):
            window("east", 48, z + 1.5, level, "square", 1.5)
            continue
        window("east", 48, z + 1.5, level, "door" if (z // 5 + level // 5) % 2 == 0 or level == 15 else "low", 1.5)
        for a in range(z, z + 4):
            if d.get(49, level + 1, a) == slab("trim", top=True):
                d.clear(49, level + 1, a, 49, level + 1, a)
    bow(5.05, 6.05, level + (1 if level == 0 else 2), level + 3, "glass")
    for x, z in ((36, 47), (48, 47), (37, 50), (47, 50), (39, 52), (45, 52), (38, 51), (46, 51), (36, 48), (48, 48)):
        if level and (x, z) in ((38, 51), (46, 51), (36, 48), (48, 48)):
            continue
        d.box(x, level + 1, z, x, level + 4, z, "accent")
    if level:
        d.set(42, level + 1, 52, "air")
        d.set(42, level + 2, 52, "air")

# ---- North-west block and north-east block: roofs, windows

for x in (7, 14, 18):
    pier("north", 4, x, 1, 11)
    d.set(x, 12, 3, slab("trim"))
for x in (39, 44, 48):
    pier("north", 4, x, 1, 11)
    d.set(x, 12, 3, slab("trim"))
for level in (0, 5):
    course("north", 4, 7, 21, 5)
    course("north", 4, 34, 48, 5)
cornice("north", 4, 7, 21, 10)
cornice("north", 4, 40, 48, 10)
window("north", 4, 16, 5, "arch")
window("north", 4, 20, 5, "arch")
window("north", 4, 41.5, 0, "high", 1.5)
window("north", 4, 41.5, 5, "arch", 1.5)
window("north", 4, 46, 5, "arch")
window("east", 48, 14, 5, "square", 0)

# ---- Chapel

d.box(22, 0, 1, 33, 0, 15, "floor")
d.walls(22, 1, 1, 33, 10, 15, "wall")
d.clear(23, 1, 2, 32, 10, 14)
d.walls(22, 1, 1, 33, 1, 15, "foundation")
d.gable_roof(22, 0, 33, 16, 11, ridge="z", steep=True)
PRISM = ["blue_stained_glass", "light_blue_stained_glass", "red_stained_glass", "yellow_stained_glass", "purple_stained_glass", "blue_stained_glass"]


def stained(x, y, z):
    return PRISM[(int(abs(x - 27.5)) * 2 + y * 3 + (y // 3)) % len(PRISM)]


for a, b, top in ((24, 25, 9), (27, 28, 12), (30, 31, 9)):
    d.box(a, 4, 1, b, top, 1, stained)
    d.set(a, top + 1, 1, stairs("trim", "west", top=True))
    d.set(b, top + 1, 1, stairs("trim", "east", top=True))
    d.box(a, 3, 0, b, 3, 0, stairs("trim", "south", top=True))
for z in (1, 15):                                                  # Rose windows
    for x in range(25, 31):
        for y in range(13, 19):
            far = math.hypot(x - 27.5, y - 16 + (0 if z == 1 else 0.5))
            if far < 1.6:
                d.set(x, y + 1 if z == 1 else y, z, stained)
for x in (22, 26, 29, 33):                                         # Buttresses
    top = 10 if x in (22, 33) else 13
    d.box(x, 1, 0, x, top - 1, 0, "accent")
    d.set(x, 1, 0, "foundation")
    d.set(x, top, 0, stairs("trim", "south"))
for x, side in ((21, "east"), (34, "west")):
    d.box(x, 1, 2, x, 8, 2, "accent")
    d.set(x, 9, 2, stairs("trim", side))
d.box(26, 21, 1, 29, 23, 1, "wall")                                # Bell gable
d.box(26, 21, 0, 29, 21, 0, stairs("trim", "south", top=True))
d.box(26, 24, 1, 26, 25, 1, "accent")
d.box(29, 24, 1, 29, 25, 1, "accent")
d.box(26, 26, 1, 29, 26, 1, "trim")
d.set(27, 25, 1, "bell[attachment=ceiling,facing=north]")
for z in (0, 1, 2):
    d.set(25, 26, z, stairs("roof", "east"))
    d.set(26, 27, z, stairs("roof", "east"))
    d.set(29, 27, z, stairs("roof", "west"))
    d.set(30, 26, z, stairs("roof", "west"))
    d.box(27, 28, z, 28, 28, z, slab("roof"))
    d.box(27, 27, z, 28, 27, z, "roof")

# ---- Parapets of the flat roofs

parapet(7, 15, 19, 46, 15, lambda x, z: z > 33 and x > 12 or z == 46 and x > 12)
parapet(36, 15, 48, 46, 20, lambda x, z: z == 46 or x < 40 and z < 16 or x == 36 and z > 33)
parapet(7, 4, 22, 15, 10, lambda x, z: x == 22 or z == 15)
parapet(33, 4, 48, 15, 10, lambda x, z: x < 40 or z == 15)
bow(5.05, 6.05, 21, 21, "wall")
bow(5.05, 6.05, 22, 22, slab("trim"))

# ---- Stair heads

d.box(33, 1, 4, 39, 24, 15, lambda x, y, z: "wall" if (x in (33, 39) or z in (4, 15)) and (y > 10 or z == 4) else None)
d.clear(34, 1, 5, 38, 24, 14)
for level in (0, 5, 10, 15, 20):
    d.box(34, level, 5, 38, level, 14, "floor")
stair(34, 5, (0, 5, 10, 15, 20), "south")
for x, z in ((33, 4), (39, 4), (39, 15), (33, 15)):
    d.box(x, 11, z, x, 24, z, "accent")
d.box(35, 2, 4, 37, 22, 4, lambda x, y, z: "accent" if x == 36 else "trim" if y % 5 == 4 else GLASS)
for level in (10, 15, 20):
    d.box(39, level + 2, 11, 39, level + 3, 13, GLASS)
    d.set(39, level + 4, 12, "trim")
for x in range(33, 40):
    d.set(x, 24, 3, stairs("trim", "south", top=True))
d.hip_roof(32, 3, 40, 16, 25)

d.box(7, 11, 4, 13, 14, 12, lambda x, y, z: "wall" if x in (7, 13) or z in (4, 12) else None)
d.clear(8, 1, 5, 12, 14, 11)
stair(8, 5, (0, 5, 10), "south")
d.hip_roof(6, 3, 14, 13, 15)
d.box(9, 2, 4, 11, 12, 4, lambda x, y, z: "accent" if x == 10 else "trim" if y % 5 == 4 else GLASS)
d.box(7, 12, 8, 7, 13, 9, GLASS)
d.door(10, 11, 12, "north", open=True)

# ---- Glasshouse for the medicinal herbs, on the laboratory

d.box(14, 11, 4, 21, 11, 11, lambda x, y, z: "accent" if x in (14, 21) or z in (4, 11) else None)
for x in range(14, 22):
    for z in range(4, 12):
        rise = min(z - 4, 11 - z, 2)
        rib = x in (14, 21) and z in (4, 11)
        d.set(x, 14 + rise, z, "glass")
        if rise < 2:
            d.set(x, 14 + rise, z, "glass")
        if x in (14, 21) or z in (4, 11):
            d.box(x, 12, z, x, 13 + rise, z, log("wood_beam") if rib or x in (17, 18) and z == 4 else "glass")
for x in (14, 21):
    for z in range(4, 12):
        d.set(x, 14 + min(z - 4, 11 - z, 2), z, log("wood_beam", "z"))
d.box(14, 16, 7, 21, 16, 8, log("wood_beam", "x"))
d.box(17, 11, 11, 18, 12, 11, "air")
d.box(17, 13, 11, 18, 13, 11, "glass")

# ---- Boiler house and chimney

d.box(48, 0, 3, 54, 0, 13, "cobbles")
d.walls(48, 1, 3, 54, 7, 13, "wall")
d.walls(48, 1, 3, 54, 1, 13, "foundation")
d.box(48, 1, 4, 48, 11, 15, "wall")
for tooth in (2, 6, 10):
    for x in range(48, 56):
        inside = 49 <= x <= 53
        for row, y in ((3, 8), (2, 9), (1, 10)):
            z = tooth + row
            if x == 48 and y < 11:
                continue
            d.set(x, y, z, stairs("roof", "north"))
            if x == 54:
                d.box(x, 8, z, x, y - 1, z, "wall")
        if x > 48:
            d.box(x, 8, tooth, x, 9, tooth, "glass" if inside else "wall")
            d.set(x, 10, tooth, "roof")
            d.set(x, 11, tooth, slab("roof"))
for z in (3, 8, 13):
    d.box(55, 1, z, 55, 7, z, "accent")
    d.set(55, 1, z, "foundation")
    d.set(55, 8, z, slab("trim"))
for z in (5.5, 10.5):
    window("east", 54, z, 1, "arch", 1.5)
window("north", 3, 51, 1, "arch")
window("south", 13, 51, 1, "square")
d.box(50, 1, 4, 53, 26, 7, lambda x, y, z: "accent" if x in (50, 53) and z in (4, 7) or y % 8 == 0 else "wall")
d.box(51, 1, 5, 52, 27, 6, "air")
for y, block in ((24, "trim"), (27, "trim")):
    for x in range(49, 55):
        for z in range(3, 9):
            if x in (49, 54) or z in (3, 8):
                side = "south" if z == 3 else "north" if z == 8 else "east" if x == 49 else "west"
                d.set(x, y, z, stairs("trim", side, top=True) if y == 24 else None)
for x in range(50, 54):
    for z in range(4, 8):
        if x in (50, 53) or z in (4, 7):
            d.set(x, 27, z, "trim")
            d.set(x, 28, z, slab("trim"))

# ---- West: the ambulance bay, with the theatre's great window over it

d.box(0, 5, 20, 6, 5, 30, "trim")
d.box(1, 5, 21, 5, 5, 29, "wood")
for z in range(20, 31):
    d.set(0, 6, z, slab("trim"))
for x in range(0, 6):
    d.set(x, 6, 20, slab("trim"))
    d.set(x, 6, 30, slab("trim"))
for z in (20, 25, 30):
    d.box(0, 1, z, 0, 4, z, "accent")
    d.set(0, 1, z, "foundation")
for z, a in ((21, "north"), (24, "south"), (26, "north"), (29, "south")):
    d.set(0, 4, z, stairs("trim", a, top=True))
for z in (23, 27):
    d.set(3, 5, z, LAMP)
d.box(6, 6, 21, 6, 14, 29, lambda x, y, z: "accent" if z in (21, 29) else "trim" if y in (6, 14) else "accent" if z == 25 else "glass" if y != 10 else "trim")
for z in range(21, 30):
    d.set(6, 15, z, stairs("trim", "east"))
    d.set(5, 14, z, stairs("trim", "east", top=True)) if z not in (21, 29) else None
d.box(7, 1, 24, 7, 3, 26, "air")
d.box(7, 4, 23, 7, 4, 27, "trim")
d.box(6, 4, 22, 6, 4, 28, RED)
for z in (24, 25, 26):
    d.set(6, 4, z, WHITE)

# ---- The cloister behind the garden, with a terrace on it

d.box(20, 0, 16, 35, 0, 18, "paving_2")
for x in range(20, 36):
    d.set(x, 4, 18, "trim")
    d.box(x, 5, 16, x, 5, 18, "trim" if x in (20, 35) else "paving")
    d.set(x, 5, 19, stairs("trim", "north", top=True))
    d.set(x, 6, 18, "trim_wall")
for x in (21, 25, 30, 34):
    d.box(x, 1, 18, x, 4, 18, "accent")
    d.set(x, 1, 18, "foundation")
    d.set(x, 6, 18, "trim")
for a, b in ((22, 24), (26, 29), (31, 33)):
    d.box(a + 1, 4, 18, b - 1, 4, 18, slab("trim", top=True))
    d.set(a, 4, 18, stairs("trim", "west", top=True))
    d.set(b, 4, 18, stairs("trim", "east", top=True))
d.set(20, 4, 18, slab("trim", top=True))
d.set(35, 4, 18, slab("trim", top=True))

# ---- Walls round the garden

for middle in (22, 26, 30):
    for level in (0, 5, 10):
        window("east", 19, middle, level, ("square", "arch", "square")[level // 5])
for middle in (22.5, 27.5, 32.5):
    for level in (0, 5, 10, 15):
        window("west", 36, middle if level != 0 else middle - 1, level, "square" if level in (0, 15) else "arch", 1.5)
for y in (5, 10):
    course("east", 19, 19, 33, y)
for y in (5, 10, 15):
    course("west", 36, 19, 33, y)
cornice("east", 19, 16, 33, 15)
cornice("west", 36, 16, 33, 20)
for x in (20, 25, 30, 35):
    pier("north", 34, x, 1, 19)
d.box(26, 1, 34, 29, 4, 34, GLASS)
d.box(27, 1, 34, 28, 2, 34, "air")
d.box(26, 6, 34, 29, 9, 34, GLASS)
for level, style in ((0, "square"), (5, "arch"), (10, "arch"), (15, "square")):
    for middle in (22.5, 27.5, 32.5):
        if level >= 10 or middle != 27.5:
            window("north", 34, middle, level, style, 1.5)
for y in (5, 10, 15):
    course("north", 34, 20, 35, y)
cornice("north", 34, 20, 35, 19)

# ---- On the west roof: the theatre's skylight, vents, a tank, and a message in blankets

d.clear(9, 15, 22, 14, 15, 28)
d.walls(8, 15, 21, 15, 16, 29, "trim")
d.walls(9, 17, 22, 14, 17, 28, "glass")
d.walls(8, 17, 21, 15, 17, 29, slab("trim"))
d.walls(10, 18, 23, 13, 18, 27, "glass")
d.box(11, 19, 24, 12, 19, 26, "glass")
SOS = ("###.###.###", "#...#.#.#..", "###.#.#.###", "..#.#.#...#", "###.###.###")
for z, row in enumerate(SOS):
    for x, dot in enumerate(row):
        if dot == "#":
            d.set(8 + x, 16, 31 + z, "red_wool")
d.cylinder(16, 16, 18, 1.5, 18, "wood")
d.cylinder(16, 19, 18, 1.5, 19, slab("roof"))
for x, z in ((17, 26), (17, 23)):
    d.set(x, 16, z, "trim")
    d.set(x, 17, z, "copper_grate")
d.box(8, 16, 40, 9, 16, 44, "iron_block")
d.box(8, 17, 41, 9, 17, 43, "iron_trapdoor[facing=north,half=bottom,open=false]")

# ------------------------------------------------------------------------------------------------ Helicopter pad

PAD = (42, 26)


def on_pad(x, z, grow=0):
    a, b = abs(x - PAD[0]), abs(z - PAD[1])
    return max(a, b) <= 8 + grow and a + b <= 11 + grow


for x in range(33, 52):
    for z in range(17, 36):
        if on_pad(x, z):
            edge = not on_pad(x, z, -1)
            letter = abs(x - 42) == 3 and abs(z - 26) <= 4 or z == 26 and abs(x - 42) <= 3
            d.set(x, 23, z, "yellow_concrete" if edge else WHITE if letter else "gray_concrete")
        elif on_pad(x, z, 1):
            d.set(x, 23, z, "iron_trapdoor[facing=north,half=top,open=false]")
for x in (38, 46):
    for z in (19, 26, 33):
        d.box(x, 21, z, x, 22, z, "accent")
    d.box(x, 22, 19, x, 22, 33, "accent")
for x, z in ((39, 18), (45, 18), (34, 23), (34, 29), (50, 23), (50, 29), (39, 34), (45, 34)):
    d.set(x, 23, z, LAMP)
d.box(41, 23, 35, 43, 23, 35, "air")
d.flight(41, 21, 37, "north", 3, 3, material="trim", under="trim")
d.box(40, 24, 34, 40, 24, 34, POST)
d.box(44, 24, 34, 44, 24, 34, POST)


def helicopter(x, y, z):
    """Nose to the south; x, y, z is the middle of the cabin on the layer of its skids."""
    white, red, dark = WHITE, RED, "black_stained_glass"
    for side in (-1, 1):
        d.box(x + side, y, z - 2, x + side, y, z + 3, "polished_blackstone_slab[type=bottom]")
    d.box(x - 1, y + 1, z - 2, x + 1, y + 1, z + 3, red)           # Belly
    d.box(x - 1, y + 2, z - 2, x + 1, y + 2, z + 3, white)
    d.box(x, y + 2, z - 1, x, y + 3, z + 2, "air")
    d.box(x - 1, y + 3, z - 2, x + 1, y + 3, z + 2, white)
    for side in (-1, 1):
        d.box(x + side, y + 3, z + 1, x + side, y + 3, z + 2, dark)
        d.box(x + side, y + 2, z + 2, x + side, y + 2, z + 2, dark)
    d.set(x, y + 3, z + 1, "air")
    d.set(x, y + 3, z, "air")
    d.set(x, y + 3, z - 1, "air")
    d.box(x - 1, y + 2, z, x - 1, y + 3, z, "air")                  # Side door, slid open
    d.set(x - 1, y + 1, z, red)
    d.box(x - 1, y + 2, z + 3, x + 1, y + 2, z + 3, dark)
    d.box(x - 1, y + 3, z + 3, x + 1, y + 3, z + 3, "smooth_quartz_slab[type=bottom]")
    d.set(x, y + 3, z + 2, dark)
    d.box(x - 1, y + 1, z + 4, x + 1, y + 1, z + 4, "smooth_quartz_stairs[facing=north,half=bottom]")
    d.box(x - 1, y + 4, z - 2, x + 1, y + 4, z + 2, "smooth_quartz_slab[type=bottom]")
    d.box(x, y + 4, z - 2, x, y + 4, z, white)
    d.box(x, y + 3, z - 8, x, y + 3, z - 3, white)                 # Tail
    d.box(x, y + 2, z - 4, x, y + 2, z - 3, "smooth_quartz_stairs[facing=south,half=top]")
    d.box(x, y + 4, z - 8, x, y + 5, z - 8, red)
    d.set(x, y + 4, z - 7, "red_nether_brick_stairs[facing=north,half=bottom]")
    d.set(x + 1, y + 4, z - 8, "iron_trapdoor[facing=east,half=bottom,open=true]")
    d.box(x - 1, y + 3, z - 7, x + 1, y + 3, z - 7, "smooth_quartz_slab[type=top]")
    d.set(x, y + 3, z - 7, white)
    d.set(x, y + 5, z, "iron_block")
    for step in range(1, 7):                                       # Rotor, drooping at rest
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.set(x + dx * step, y + 5, z + dz * step, "polished_blackstone_slab[type=" + ("top" if step < 4 else "bottom") + "]")
    d.set(x, y + 6, z, "polished_blackstone_button[face=floor,facing=north,powered=false]")


helicopter(42, 24, 26)
d.set(40, 24, 26, "smooth_quartz_slab[type=top]")                   # A step to climb in
d.loot(42, 26, 25, "medical", "south")
for y in range(21, 28):                                            # Windsock
    d.set(46, y, 43, POST)
for i, sock in enumerate(("orange_wool", "white_wool", "orange_wool", "white_wool_slab[type=top]")):
    d.set(45 - i, 27, 43, sock)

# ---- Sheets on the lines over the laundry

for z in (6, 9, 12):
    for x in (40, 47):
        d.box(x, 11, z, x, 13, z, "wood_fence")
    d.box(41, 13, z, 46, 13, z, "iron_chain[axis=x]")
for x, z, colour in ((41, 6, "white"), (42, 6, "white"), (44, 6, "light_blue"), (45, 6, "light_blue"), (42, 9, "white"), (43, 9, "white"), (46, 9, "white"), (44, 12, "white"), (45, 12, "white")):
    d.box(x, 11 if (x + z) % 3 else 12, z, x, 12, z, colour + "_wool")

# ------------------------------------------------------------------------------------------------ The healing garden

d.box(20, 0, 19, 35, 0, 33, "grass")
d.box(26, 0, 19, 29, 0, 33, "paving")
d.box(20, 0, 32, 35, 0, 33, "paving")
d.box(20, 0, 25, 35, 0, 27, "paving")
d.cylinder(27.5, 0, 26, 5.2, 0, "paving_2")
d.cylinder(27.5, 1, 26, 2.95, 1, "trim")
d.cylinder(27.5, 1, 26, 2.1, 1, "water")
d.box(26, 0, 25, 29, 0, 27, "trim")
d.box(27, 1, 26, 28, 2, 26, "trim")
for x in range(26, 30):                                            # The upper bowl
    d.set(x, 3, 25, stairs("trim", "south", top=True))
    d.set(x, 3, 27, stairs("trim", "north", top=True))
d.set(26, 3, 26, stairs("trim", "east", top=True))
d.set(29, 3, 26, stairs("trim", "west", top=True))
d.box(27, 3, 26, 28, 4, 26, "trim")
d.box(27, 5, 26, 28, 5, 26, slab("trim"))

# ================================================================================================ Inside
# Floors 0, 5, 10, 15 and 20. Rooms are drawn from west to east on each of them.

DOORS = {"north": (1, 0), "south": (1, 0), "east": (0, 1), "west": (0, 1)}


def doorway(x, z, floor, facing, wide=1, open=False, material="wood"):
    """One door, or a pair, in a hole through whatever wall is there."""
    dx, dz = DOORS[facing]
    for i in range(wide):
        first = i == 0
        left = first == (facing in ("north", "east"))
        d.door(x + dx * i, floor + 1, z + dz * i, facing, material, "left" if left or wide == 1 else "right", open)


def seal(floor, *spots):
    """Solid wall where a partition meets a window."""
    for x, z in spots:
        for y in range(floor + 1, floor + 5):
            d.set(x, y, z, "wall")


def pillar(x, z, y1, y2, block="trim"):
    d.box(x, y1, z, x, y2, z, block)


# ---- Entrance hall, two storeys high

tiles(20, 35, 35, 45, 0, TILE, GREY)
for x in range(20, 36):
    for z in range(38, 46):
        a, b = abs(x - 27.5), abs(z - 41)
        if a + b in (5, 5.5) or a + b == 6.5:
            d.set(x, 0, z, "cyan_terracotta")
d.clear(20, 5, 39, 35, 5, 45)
d.box(20, 5, 38, 35, 5, 38, "trim")
d.box(22, 6, 38, 33, 6, 38, "trim_wall")
for x in (25, 30):
    pillar(x, 38, 1, 4, "accent")
    pillar(x, 38, 6, 9, "accent")
    for side, dx in (("west", 1), ("east", -1)):
        d.set(x + dx, 4, 38, stairs("trim", side, top=True))
        d.set(x + dx, 9, 38, stairs("trim", side, top=True))
for x, rail in ((20, 22), (34, 33)):                                # Twin stairs
    d.flight(x, 1, 43, "north", 5, 2, material="trim", under="trim")
    for i in range(5):
        z = 43 - i
        if i > 1:
            d.box(x, 1, z, x + 1, i - 1, z, WHITE)
        d.box(rail, 1, z, rail, i, z, WHITE) if i else None
        d.set(rail, 1 + i, z, "trim_wall")
d.box(20, 5, 39, 21, 5, 39, stairs("trim", "north"))
d.box(34, 5, 39, 35, 5, 39, stairs("trim", "north"))
opening(19, 35, 19, 37, 0)
opening(36, 35, 36, 37, 0)
opening(19, 35, 19, 37, 5)
opening(36, 35, 36, 37, 5)
for floor in (0, 5):
    for x in (19, 36):
        d.set(x, floor + 3, 35, stairs("trim", "north", top=True))
        d.set(x, floor + 3, 37, stairs("trim", "south", top=True))
        d.box(x, floor + 4, 35, x, floor + 4, 37, "trim")
# Reception: an island that everyone has to pass
for x in range(25, 31):
    d.set(x, 1, 43, stairs("wood", "north", top=True))
    d.set(x, 1, 40, stairs("wood", "south", top=True))
for z in range(40, 44):
    d.set(25, 1, z, stairs("wood", "east", top=True))
    d.set(30, 1, z, stairs("wood", "west", top=True))
d.box(27, 1, 40, 28, 1, 40, "air")
seat(27, 1, 42, "south")
seat(29, 1, 41, "east")
d.set(26, 2, 43, "bell[attachment=floor,facing=north]")
screen(28, 2, 43, "north")
d.set(30, 2, 41, "potted_white_tulip")
d.set(25, 2, 42, "lectern[facing=west]")
d.loot(26, 1, 41, "office", "east")
for x in (24, 31):                                                  # Hanging lamps
    d.box(x, 8, 42, x, 9, 42, "iron_chain[axis=y]")
    d.set(x, 7, 42, LAMP)
    for side, (dx, dz) in SIDES.items():
        d.set(x + dx, 7, 42 + dz, f"iron_trapdoor[facing={side},half=bottom,open=true]")
bench(23, 45, 24, 45, 1, "north")
bench(31, 45, 32, 45, 1, "north")
for x in (22, 33):
    d.set(x, 1, 45, "trim")
    d.set(x, 2, 45, "flowering_azalea")
lamps(0, (23, 36), (32, 36), (27, 36), (28, 36))
bench(22, 35, 24, 35, 1, "south")
bench(31, 35, 33, 35, 1, "south")
# A wheelchair stands ready by the door
d.set(24, 1, 40, "polished_blackstone_stairs[facing=west,half=bottom]")
# Gallery
d.box(20, 5, 35, 35, 5, 37, "floor")
bench(22, 35, 23, 35, 6, "south")
bench(32, 35, 33, 35, 6, "south")
for x in (21, 34):
    d.set(x, 6, 35, "trim")
    d.set(x, 7, 35, "potted_fern" if x == 21 else "potted_azalea_bush")
lamps(5, (24, 36), (31, 36))

# ---- Ground floor west: emergency

d.box(8, 0, 33, 18, 0, 39, GREY)
partition(8, 32, 18, 32, 0, "red_terracotta")
partition(8, 40, 12, 40, 0, "red_terracotta")
opening(12, 32, 14, 32, 0)
doorway(15, 40, 0, "south", 2, open=True)
for z in (34, 36):                                                  # Rows of seats in the waiting room
    for x in (9, 10, 11):
        seat(x, 1, z, "south" if z == 34 else "north", "polished_andesite" if x == 10 else "wood")
table(8, 1, 35, "wood_pressure_plate")
d.set(8, 1, 38, RED)                                                # Drinks machine
d.set(8, 2, 38, "light_blue_stained_glass")
d.set(8, 3, 38, RED)
d.set(8, 1, 39, "white_concrete")
d.set(8, 2, 39, "yellow_stained_glass")
d.set(8, 3, 39, "white_concrete")
desk(15, 33, 18, 33, 1, "south")                                    # Triage desk
d.set(18, 1, 34, "chiseled_bookshelf[facing=west]")
screen(16, 2, 33, "south")
d.set(17, 2, 33, "potted_cactus")
lamps(0, (10, 36), (16, 36), (10, 38), (13, 34))

d.box(8, 0, 41, 12, 0, 45, "gray_concrete")                         # X-rays behind lead
doorway(11, 40, 0, "south")
d.box(8, 1, 43, 8, 3, 43, "iron_block")
d.set(9, 3, 43, "iron_block")
d.set(10, 3, 43, "dispenser[facing=down]")
d.box(9, 1, 43, 11, 1, 43, "smooth_quartz_slab[type=top]")
d.box(9, 1, 41, 9, 2, 41, "iron_block")
d.set(9, 3, 41, "tinted_glass")
d.set(8, 1, 41, "lectern[facing=south]")
for z, art in ((42, "skeleton_wall_skull[facing=west]"), (44, "skeleton_wall_skull[facing=west]")):
    d.set(12, 3, z, art)
d.set(12, 1, 45, "barrel[facing=up]")
d.set(8, 1, 45, POST)
d.set(8, 2, 45, "gray_wool")                                        # Lead apron on its stand

tiles(8, 16, 18, 31, 0, WHITE, "light_gray_concrete")
for i, z in enumerate((17, 21, 25, 29)):                            # Cubicles by the garden windows
    d.bed(17, 1, z, "east", ("white", "white", "light_blue", "white")[i])
    d.set(18, 1, z + 1, "barrel[facing=up]")
    drip(17, 1, z - 1) if i != 1 else None
    if i < 3:
        curtain(15, z + 2, 18, z + 2, 1, CURTAIN)
    if i in (0, 2):
        curtain(15, z, 15, z + 1, 1, CURTAIN)
    elif i == 1:
        curtain(15, z - 1, 15, z - 1, 1, CURTAIN)
d.box(18, 1, 31, 18, 3, 31, "white_wool")
d.set(17, 1, 31, "cauldron")
partition(8, 22, 10, 22, 0, "red_terracotta")                       # Resuscitation, straight in from the ambulance
partition(8, 28, 11, 28, 0, "red_terracotta")
for z in (17, 20):
    d.bed(9, 1, z, "west", "red" if z == 20 else "white")
    d.set(8, 1, z + 1, "iron_block")
    screen(8, 2, z + 1, "east")
    drip(9, 1, z - 1)
d.set(10, 4, 20, LAMP)
d.set(10, 4, 17, LAMP)
d.set(8, 1, 16, "barrel[facing=up]")
bottles(8, 2, 16, "east")
d.box(11, 1, 29, 11, 1, 31, WHITE)                                  # Sister's office, behind glass
d.box(11, 2, 29, 11, 3, 31, GLASS)
d.box(11, 4, 29, 11, 4, 31, WHITE)
doorway(11, 30, 0, "west")
desk(8, 31, 9, 31, 1, "north")
d.set(8, 2, 31, "potted_poppy")
d.loot(8, 1, 29, "medical", "south")
bottles(9, 2, 29, "south")
bottles(10, 2, 29, "south")
seat(9, 1, 30, "south")
d.set(9, 1, 27, "polished_blackstone_stairs[facing=south,half=bottom]")
lamps(0, (13, 18), (13, 22), (13, 26), (13, 30), (9, 25), (17, 17), (17, 21), (17, 25))
opening(12, 15, 14, 15, 0)

# ---- Ground floor north-west: the last rooms

d.box(8, 0, 12, 21, 0, 14, GREY)
partition(13, 4, 13, 12, 0, "gray_terracotta")
partition(14, 12, 21, 12, 0, "gray_terracotta")
tiles(14, 5, 18, 11, 0, "light_gray_concrete", "gray_concrete")
d.box(19, 1, 5, 19, 4, 11, "iron_block")
for z in range(5, 12):
    for y in (1, 2, 3):
        d.set(18, y, z, "iron_trapdoor[facing=west,half=bottom,open=true]")
d.set(18, 1, 7, "smooth_quartz_slab[type=top]")                      # One drawer pulled out
d.set(17, 1, 7, "smooth_quartz_slab[type=top]")
d.set(18, 2, 7, "white_carpet")
d.set(17, 2, 7, "white_carpet")
d.box(18, 1, 10, 19, 2, 10, "air")                                  # And one that is no drawer at all
d.set(18, 2, 11, "iron_trapdoor[facing=north,half=bottom,open=true]")
d.set(18, 1, 11, "iron_trapdoor[facing=north,half=bottom,open=true]")
d.box(15, 1, 8, 15, 1, 9, "smooth_quartz_slab[type=top]")           # Post-mortem table
d.set(15, 2, 9, "white_carpet")
d.set(15, 4, 8, LAMP)
d.set(15, 4, 9, LAMP)
basin(14, 1, 6, "east")
d.box(14, 1, 10, 14, 1, 11, "iron_block")
d.set(14, 2, 10, "brewing_stand")
d.set(14, 2, 11, "skeleton_skull[rotation=6]")
doorway(16, 12, 0, "north", 2)
d.box(16, 1, 4, 17, 3, 4, "air")
doorway(16, 4, 0, "south", 2)
d.box(16, 3, 4, 17, 3, 4, GLASS)
d.box(15, 4, 3, 18, 4, 3, slab("trim", top=True))
# The room behind the drawers
d.box(20, 0, 5, 21, 0, 11, "floor")
d.box(20, 1, 4, 21, 4, 4, "wall")
d.bed(20, 1, 6, "north", "purple")
d.set(21, 1, 5, "wood")
d.set(21, 2, 5, "purple_candle[candles=3,lit=false]")
d.loot(21, 1, 7, "treasure", "west")
d.loot(21, 1, 9, "medical", "west")
d.set(21, 2, 11, "purple_wall_banner[facing=north]")
d.set(21, 1, 8, "bookshelf")
d.set(21, 2, 8, "potted_wither_rose")
d.set(20, 4, 8, LAMP)
doorway(20, 15, 0, "north", 2, open=True)
d.set(8, 1, 14, "barrel[facing=up]")
bench(14, 13, 15, 13, 1, "south")
lamps(0, (11, 13), (18, 13))

# Lines on the floor show the way: red to emergency, green to the theatre, blue to the wards, yellow to the canteen.
# And there is a violet one, which nobody at the desk can explain.
def trail(colour, *points):
    for (x1, z1, y1), (x2, z2, y2) in zip(points, points[1:]):
        d.box(x1, y1, z1, x2, y1, z2, colour)


trail(RED, (24, 41, 0), (24, 36, 0), (13, 36, 0), (13, 25, 0), (8, 25, 0))
trail(GREEN, (24, 44, 0), (20, 44, 0))
trail(BLUE, (31, 44, 0), (35, 44, 0))
trail(YELLOW, (31, 41, 0), (31, 36, 0), (38, 36, 0), (38, 28, 0))
trail(VIOLET, (26, 39, 0), (26, 37, 0), (14, 37, 0), (14, 13, 0), (16, 13, 0), (16, 10, 0), (19, 10, 0))

# ---- Chapel

d.box(23, 0, 2, 32, 0, 14, "floor")
d.box(27, 0, 2, 28, 0, 14, "paving_2")
d.box(23, 0, 2, 32, 0, 4, "trim")
for z in (6, 8, 10):
    for a, b in ((23, 25), (30, 32)):
        bench(a, z, b, z, 1, "north")
d.box(26, 1, 3, 29, 1, 3, "trim")
d.box(26, 2, 3, 29, 2, 3, "white_carpet")
d.set(27, 2, 3, "white_candle[candles=3,lit=false]")
d.set(28, 2, 3, "white_candle[candles=2,lit=false]")
d.set(24, 1, 4, "lectern[facing=south]")
d.set(31, 1, 3, "jukebox")
# What people left there
for x, z, thing in ((25, 4, "potted_red_tulip"), (26, 4, "white_candle[candles=4,lit=false]"), (27, 4, "potted_oxeye_daisy"), (28, 4, "red_candle[candles=2,lit=false]"),
                    (29, 4, "white_candle[candles=3,lit=false]"), (30, 4, "potted_white_tulip"), (26, 5, "potted_blue_orchid"), (28, 5, "white_candle[candles=1,lit=false]"),
                    (29, 5, "potted_dandelion"), (25, 5, "yellow_candle[candles=3,lit=false]")):
    d.set(x, 1, z, thing)
for z in (4, 8, 12):                                                # Roof timbers
    d.box(23, 10, z, 32, 10, z, log("wood_beam", "x"))
    d.box(27, 11, z, 28, 19, z, log("wood_beam"))
    for i in range(4):
        d.set(23 + i, 11 + i, z, stairs("wood", "west"))
        d.set(32 - i, 11 + i, z, stairs("wood", "east"))
    for x in (25, 30):
        d.set(x, 9, z, "iron_chain[axis=y]")
        d.set(x, 8, z, LAMP)
for x, side in ((23, "east"), (32, "west")):                         # Hangings between the timbers
    for z, colour in ((6, "blue"), (10, "white")):
        d.set(x, 7, z, f"{colour}_wall_banner[facing={side}]")
        d.set(x, 4, z, slab("trim", top=True))
        d.set(x, 5, z, "white_candle[candles=2,lit=false]")
d.box(23, 5, 12, 32, 5, 14, "wood")                                 # Gallery for patients who cannot come down
d.box(23, 6, 12, 32, 6, 12, "wood_fence")
for x in (25, 30):
    pillar(x, 12, 1, 4, log("wood_beam"))
for i, high in enumerate((3, 5, 4, 4, 5, 3)):                       # The organ
    d.box(25 + i, 7, 14, 25 + i, 6 + high, 14, "quartz_pillar[axis=y]" if i in (1, 4) else "lightning_rod[facing=up]")
    d.set(25 + i, 6, 14, "wood")
d.set(27, 6, 13, "note_block")
d.box(27, 1, 15, 28, 3, 15, "air")
d.set(27, 3, 15, stairs("trim", "west", top=True))
d.set(28, 3, 15, stairs("trim", "east", top=True))
doorway(27, 15, 0, "north", 2, open=True)
doorway(22, 13, 0, "east", 2)
d.clear(22, 1, 14, 22, 2, 14)
doorway(22, 13, 0, "east", 1)
d.box(22, 1, 14, 22, 2, 14, "wall")
d.box(33, 1, 14, 33, 2, 14, "wall")
doorway(33, 13, 0, "west", 1)
d.loot(32, 1, 2, "home", "west")
doorway(22, 13, 5, "east")
doorway(33, 13, 5, "west")

# ---- Ground floor north-east: kitchen, boilers

d.box(34, 0, 12, 38, 0, 14, GREY)
partition(39, 5, 39, 14, 0, "yellow_terracotta")
tiles(40, 5, 47, 14, 0, WHITE, "gray_concrete")
doorway(39, 13, 0, "east")
doorway(34, 15, 0, "north", 2, open=True)
opening(37, 15, 38, 15, 0)
for x, thing in zip(range(40, 45), ("smoker[facing=south,lit=false]", "furnace[facing=south,lit=false]", "smoker[facing=south,lit=false]", "blast_furnace[facing=south,lit=false]", "smooth_quartz")):
    d.set(x, 1, 5, thing)
d.set(41, 2, 5, "cauldron")
d.set(43, 2, 5, "water_cauldron[level=1]")
for x in (40, 42, 44):
    d.set(x, 4, 5, "iron_trapdoor[facing=south,half=top,open=false]")
d.box(41, 4, 5, 43, 4, 5, "iron_block")
d.box(41, 1, 8, 44, 1, 9, "smooth_quartz")                          # Worktop with pots over it
d.set(42, 2, 8, "cake[bites=2]")
d.set(44, 2, 9, "decorated_pot[cracked=false,facing=north]")
d.set(41, 2, 9, "stonecutter[facing=south]")
d.box(41, 4, 8, 44, 4, 8, "iron_chain[axis=x]")
d.box(47, 1, 5, 47, 3, 6, "iron_block")                             # Cold room
d.set(46, 1, 5, "iron_trapdoor[facing=west,half=bottom,open=true]")
d.loot(47, 1, 12, "kitchen", "west")
d.set(47, 1, 13, "barrel[facing=west]")
d.set(47, 2, 13, "barrel[facing=west]")
basin(40, 1, 7, "east")
basin(40, 1, 8, "east")
d.box(41, 2, 15, 46, 3, 15, "air")                                  # Hatch to the canteen
d.box(41, 1, 15, 46, 1, 15, "smooth_quartz")
d.set(43, 2, 15, "white_carpet")
d.set(45, 2, 15, "decorated_pot[cracked=false,facing=south]")
d.box(41, 1, 14, 42, 1, 14, "smooth_quartz")
d.box(45, 1, 4, 46, 2, 4, "air")
doorway(45, 4, 0, "south", 2)
d.box(44, 4, 3, 47, 4, 3, slab("trim", top=True))
lamps(0, (43, 11), (46, 8), (36, 13))

d.box(49, 0, 4, 53, 0, 12, "cobbles")
doorway(48, 11, 0, "east")
d.box(51, 1, 7, 52, 2, 7, "blast_furnace[facing=south,lit=false]")
for x in (50, 53):                                                  # Two boilers against the chimney
    d.box(x, 1, 8, x, 3, 9, "iron_block")
    d.set(x, 1, 9, "furnace[facing=south,lit=false]")
    d.set(x, 4, 8, "cut_copper_slab[type=bottom]")
    d.box(x, 4, 9, x, 6, 9, "copper_bars[east=false,north=false,south=false,west=false]")
d.box(50, 6, 9, 53, 6, 9, "copper_block")
d.box(49, 6, 9, 49, 6, 12, "copper_block")
d.box(53, 1, 11, 53, 1, 12, "coal_block")
d.set(52, 1, 12, "coal_block")
d.set(53, 2, 12, "coal_block")
d.loot(49, 1, 5, "tools", "south")
d.set(49, 1, 4, "anvil[facing=west]")

# ---- Ground floor east: canteen, pharmacy, pool

tiles(37, 16, 47, 27, 0, "floor", "wood")
partition(39, 28, 47, 28, 0, "yellow_terracotta")
opening(36, 21, 36, 22, 0, 2)
for x, z in ((39, 18), (43, 19), (46, 18), (40, 22), (44, 23), (46, 26), (40, 26), (43, 27)):
    if z < 27 and (x, z) != (43, 19):
        table(x, 1, z)
        seat(x, 1, z - 1, "south")
        if (x + z) % 3:
            seat(x, 1, z + 1, "north")
        else:
            d.set(x, 2, z, "potted_oxeye_daisy")
d.box(41, 1, 17, 46, 1, 17, "wood_fence")                           # Queue here
seat(46, 1, 17, "south")
d.set(47, 1, 27, "composter[level=3]")
d.set(47, 1, 16, "barrel[facing=up]")
lamps(0, (42, 19), (39, 24), (45, 24), (42, 26))
partition(39, 29, 39, 33, 0, "green_terracotta")
partition(39, 34, 47, 34, 0, "green_terracotta")
seal(0, (48, 34), (48, 28), (48, 38))
d.box(37, 0, 28, 38, 0, 34, GREY)
opening(37, 34, 38, 34, 0)
tiles(40, 29, 47, 33, 0, WHITE, "lime_terracotta")
d.box(42, 2, 34, 45, 3, 34, GLASS)                                  # Counter
d.box(43, 2, 34, 44, 2, 34, "air")
d.box(42, 1, 34, 45, 1, 34, "smooth_quartz")
d.box(42, 1, 35, 45, 1, 35, slab("wood", top=True))
d.box(41, 4, 35, 46, 4, 35, GREEN)
doorway(40, 34, 0, "north")
for x in (41, 42, 43, 44):                                          # Racks of bottles
    d.box(x, 1, 29, x, 1, 29, "barrel[facing=south]" if x % 2 else "chiseled_bookshelf[facing=south]")
    bottles(x, 2, 29, "south")
    d.set(x, 4, 29, "chiseled_bookshelf[facing=south]")
for z in (31,):
    for x in (42, 43, 44):
        d.set(x, 1, z, "wood")
        d.set(x, 2, z, ("brewing_stand", "green_candle[candles=4,lit=false]", "brown_candle[candles=3,lit=false]")[x - 42])
d.loot(41, 1, 31, "medical", "west")
d.box(46, 1, 29, 46, 3, 31, BARS)                                   # The cage for what is locked away
d.box(46, 1, 31, 46, 2, 31, "air")
d.box(47, 1, 32, 47, 3, 32, BARS)
d.loot(47, 1, 29, "medical", "south")
bottles(47, 3, 29, "south")
d.set(46, 1, 33, "water_cauldron[level=3]")
lamps(0, (42, 32), (45, 30), (42, 36), (38, 31))
d.box(37, 0, 35, 47, 0, 37, GREY)
trail(YELLOW, (31, 36, 0), (38, 36, 0), (38, 28, 0))
d.box(47, 1, 36, 47, 1, 37, stairs("wood", "east"))
d.set(47, 1, 35, "potted_bamboo")

partition(37, 38, 47, 38, 0, "light_blue_terracotta")
partition(37, 42, 47, 42, 0, "light_blue_terracotta")
partition(40, 39, 40, 41, 0, "light_blue_terracotta")
partition(44, 39, 44, 41, 0, "light_blue_terracotta")
opening(41, 38, 43, 38, 0)
opening(41, 42, 43, 42, 0)
tiles(37, 39, 47, 45, 0, WHITE, "light_blue_terracotta")
for x in range(37, 48):
    for z in range(46, 52):
        if math.hypot(x - 42, z - 46) <= 5.05:
            d.set(x, 0, z, WHITE if (x + z) % 2 else "light_blue_terracotta")
doorway(40, 40, 0, "west")
doorway(44, 40, 0, "east")
for x, side in ((37, "east"), (47, "west")):
    toilet(x, 1, 39, side)
    toilet(x, 1, 41, side)
    d.box(x, 1, 40, x, 2, 40, "wood")
basin(39, 1, 39, "south")
basin(45, 1, 39, "south")
lamps(0, (42, 40), (38, 40), (46, 40))
for x in range(38, 47):                                             # The pool, with steps down into it
    for z in range(43, 52):
        far = math.hypot(x - 42, z - 47)
        if far <= 3.2:
            d.set(x, -2, z, "light_blue_terracotta")
            d.set(x, -1, z, "water")
            d.set(x, 0, z, "water")
        elif far <= 4.3:
            d.set(x, -1, z, "light_blue_terracotta")
            d.set(x, 0, z, "smooth_quartz")
d.set(42, 0, 44, "smooth_quartz_stairs[facing=north,half=bottom]")
d.box(41, -1, 45, 43, -1, 45, "smooth_quartz_stairs[facing=north,half=bottom]")
d.box(41, 0, 44, 43, 0, 44, "smooth_quartz_stairs[facing=north,half=bottom]")
for x in (40, 44):
    d.box(x, 1, 43, x, 1, 43, POST)
for z in (43, 44, 45):                                              # Walking bars, wall bars, a ball
    d.set(37, 1, z, "wood_fence")
bench(37, 43, 37, 45, 1, "east")
d.set(38, 1, 48, "white_wool")
d.set(46, 1, 48, "orange_wool")
lamps(0, (39, 45), (45, 45), (42, 50), (42, 43))
d.box(39, 1, 41, 39, 1, 41, "barrel[facing=up]")
d.loot(45, 1, 41, "home", "east")

# ---- First floor west: operating theatre

THEATRE = "cyan_terracotta"
partition(8, 31, 16, 31, 5, THEATRE)
d.box(17, 6, 31, 18, 9, 31, "air")
partition(8, 40, 12, 40, 5, THEATRE)
partition(16, 16, 16, 30, 5, THEATRE)
partition(8, 19, 15, 19, 5, THEATRE)
d.box(8, 5, 16, 18, 5, 31, "light_gray_concrete")
tiles(8, 20, 15, 30, 5, "cyan_terracotta", "light_blue_terracotta")
opening(16, 24, 16, 26, 5)
d.clear(8, 10, 20, 15, 10, 30)
d.clear(7, 6, 22, 7, 13, 28)                                       # All of the great window
for row, z in ((0, 20), (0, 30)):                                   # Raked benches for the students, looking down into the light
    step = 1 if z == 20 else -1
    up = "north" if step > 0 else "south"
    for x in range(8, 16):
        d.set(x, 9, z, "wood")
        d.set(x, 10, z, stairs("wood", up))
        d.set(x, 8, z + step, "wood")
        d.set(x, 9, z + step, stairs("wood", up))
        d.set(x, 8, z + step * 2, "trim")
        d.set(x, 9, z + step * 2, "wood_fence")
    d.box(16, 10, z, 16, 10, z, "floor")
d.box(16, 11, 22, 16, 11, 28, "wood_fence")
d.box(16, 10, 16, 16, 10, 31, "floor")
d.box(11, 6, 25, 12, 6, 25, "smooth_quartz_slab[type=top]")          # The table, and the great lamp above it
d.set(11, 7, 25, "white_carpet")
d.set(12, 7, 25, "light_blue_carpet")
d.box(11, 11, 25, 11, 16, 25, "iron_chain[axis=y]")
d.set(11, 17, 25, "iron_chain[axis=y]")
d.set(11, 18, 25, "iron_chain[axis=y]")
d.set(11, 10, 25, "iron_block")
for dx, dz in SIDES.values():
    d.set(11 + dx, 10, 25 + dz, LAMP)
for x, z, side in ((10, 24, "north"), (12, 24, "north"), (10, 26, "south"), (12, 26, "south")):
    d.set(x, 10, z, "iron_trapdoor[facing=north,half=bottom,open=false]")
drip(13, 6, 24)
drip(10, 6, 24)
d.set(9, 6, 25, "iron_block")                                       # Gas and monitors at the patient's head
screen(9, 7, 25, "east")
d.set(9, 6, 26, "brewing_stand")
d.set(12, 6, 27, "smooth_quartz_slab[type=top]")                     # Instruments
d.set(12, 7, 27, "heavy_weighted_pressure_plate[power=0]")
for x in (9, 11, 13):                                               # Scrubbing up
    basin(x, 6, 20, "south")
d.set(15, 6, 20, "barrel[facing=up]")
d.box(8, 6, 30, 10, 7, 30, "white_concrete")
d.set(9, 7, 30, "light_blue_stained_glass")
d.set(12, 6, 30, "barrel[facing=up]")
d.set(14, 6, 30, "cauldron")
doorway(14, 19, 5, "north")
for x in (8, 9, 10, 11):                                            # Sterile store
    d.set(x, 6, 16, "barrel[facing=south]" if x % 2 else "white_concrete")
    d.set(x, 7, 16, "white_wool" if x % 2 else "light_blue_wool")
    d.set(x, 8, 16, slab("wood"))
d.loot(12, 6, 16, "medical", "south")
d.set(8, 6, 18, "blast_furnace[facing=east,lit=false]")
d.set(8, 7, 18, "smoker[facing=east,lit=false]")
lamps(5, (11, 17), (17, 18), (17, 22), (17, 26), (17, 30), (9, 23), (14, 23), (9, 27), (14, 27))
doorway(19, 17, 5, "east")
opening(17, 15, 18, 15, 5)
bench(18, 20, 18, 20, 6, "west")
d.set(18, 6, 28, "iron_block")                                       # A trolley in the corridor
d.set(18, 6, 27, "smooth_quartz_slab[type=top]")
d.set(18, 7, 27, "white_carpet")
trail(GREEN, (20, 36, 5), (17, 36, 5), (17, 25, 5), (16, 25, 5))

d.box(8, 5, 32, 18, 5, 39, "light_gray_concrete")                    # Recovery
trail(GREEN, (20, 36, 5), (17, 36, 5), (17, 25, 5), (15, 25, 5))
for i, z in enumerate((33, 36, 39)):
    d.bed(9, 6, z, "west", ("white", "cyan", "white")[i])
    d.set(8, 6, z - 1, "iron_block")
    screen(8, 7, z - 1, "east")
    drip(10, 6, z - 1) if i else None
    if i < 2:
        curtain(10, z + 1, 11, z + 1, 6, CURTAIN)
d.box(14, 6, 32, 15, 6, 32, "barrel[facing=up]")
desk(13, 38, 14, 38, 6, "north")
screen(13, 7, 38, "north")
seat(13, 6, 39, "north")
doorway(16, 40, 5, "south", 2, open=True)
doorway(11, 40, 5, "south")
lamps(5, (13, 34), (13, 37), (17, 34))
d.box(8, 5, 41, 12, 5, 45, "floor")                                  # Surgeons' room
bench(8, 43, 8, 44, 6, "east", "wood")
table(10, 6, 44, "wood_pressure_plate")
seat(10, 6, 45, "north")
d.box(12, 6, 43, 12, 8, 45, "wood")
d.loot(8, 6, 45, "home", "east")
d.set(8, 6, 41, "brewing_stand")
d.set(10, 9, 43, LAMP)

# ---- First floor north-west: laboratory

partition(13, 5, 13, 12, 5, "white_terracotta")
tiles(14, 5, 21, 14, 5, WHITE, "white_terracotta")
d.box(14, 5, 12, 21, 5, 14, "light_gray_concrete")
d.box(15, 6, 5, 20, 6, 5, "smooth_quartz")                          # Bench under the windows
for x, thing in zip(range(15, 21), ("brewing_stand", "potted_brown_mushroom", "grindstone[face=floor,facing=south]", "lime_candle[candles=4,lit=false]", "brewing_stand", "potted_warped_fungus")):
    d.set(x, 7, 5, thing)
d.box(16, 6, 8, 19, 6, 9, "smooth_quartz")                          # Island
for x, z, thing in ((16, 8, "brewing_stand"), (17, 9, "cyan_candle[candles=3,lit=false]"), (18, 8, "decorated_pot[cracked=false,facing=north]"), (19, 9, "brewing_stand"), (19, 8, "red_candle[candles=2,lit=false]")):
    d.set(x, 7, z, thing)
d.box(21, 6, 7, 21, 8, 7, "iron_block")                             # Fridge with the samples showing
d.box(21, 6, 8, 21, 8, 9, "light_blue_stained_glass")
d.box(21, 6, 10, 21, 8, 10, "iron_block")
d.set(14, 6, 5, "cauldron")
d.set(14, 6, 7, "chiseled_bookshelf[facing=east]")
d.set(14, 7, 7, "chiseled_bookshelf[facing=east]")
d.loot(14, 6, 9, "medical", "east")
d.set(14, 6, 10, "wood")
d.set(14, 7, 10, "skeleton_skull[rotation=12]")
seat(17, 6, 10, "north")
seat(19, 6, 7, "south")
lamps(5, (17, 8), (19, 12), (15, 12), (10, 13))

# ---- First floor east: mothers and children

partition(37, 34, 47, 34, 5, "pink_terracotta")
partition(37, 38, 47, 38, 5, "pink_terracotta")
opening(37, 34, 39, 34, 5)
opening(41, 38, 43, 38, 5)
partition(44, 35, 44, 37, 5, "pink_terracotta")
seal(5, (48, 34), (48, 38), (48, 27))
doorway(44, 36, 5, "east")
d.box(45, 5, 35, 47, 5, 37, "light_blue_terracotta")
d.box(47, 6, 35, 47, 6, 36, "water_cauldron[level=3]")              # Bathroom
toilet(45, 6, 35, "south")
basin(45, 6, 37, "north")
partition(40, 16, 40, 33, 5, "pink_terracotta")
for z in (21, 27):
    partition(41, z, 47, z, 5, "pink_terracotta")
opening(37, 15, 38, 15, 5)
trail(BLUE, (33, 36, 5), (38, 36, 5), (38, 16, 5))
d.box(40, 7, 29, 40, 8, 32, GLASS)                                  # The nursery behind its glass
doorway(40, 28, 5, "east")
for i, (x, z) in enumerate(((42, 30), (44, 30), (46, 30), (42, 32), (44, 32), (46, 32))):
    d.set(x, 6, z, "powder_snow_cauldron[level=3]" if i != 4 else "cauldron")
d.box(47, 6, 33, 47, 7, 33, "pink_wool")
d.set(41, 6, 33, "white_concrete")
d.set(41, 7, 33, "light_blue_carpet")
d.set(47, 6, 28, "barrel[facing=up]")
seat(45, 6, 28, "south")                                            # A chair to nurse in
d.bed(44, 6, 24, "east", "white")                                   # Delivery room
d.box(46, 6, 24, 46, 6, 24, "iron_block")
drip(45, 6, 23)
basin(41, 6, 26, "north")
d.set(43, 6, 26, "powder_snow_cauldron[level=3]")
d.set(41, 6, 22, "barrel[facing=up]")
d.set(43, 9, 24, LAMP)
d.set(44, 9, 24, LAMP)
doorway(40, 24, 5, "east")
doorway(40, 18, 5, "east")
for x in (43, 46):                                                  # A room for two
    d.bed(x, 6, 18, "north", "pink" if x == 43 else "white")
    d.set(x + 1, 6, 17, "barrel[facing=up]")
    d.set(x - 1, 6, 17, "powder_snow_cauldron[level=3]" if x == 46 else "cauldron")
d.set(44, 7, 17, "potted_pink_tulip")
d.loot(41, 6, 16, "home", "south")
for z in (20, 26, 31):
    bench(37, z, 37, z, 6, "east")
lamps(5, (38, 19), (38, 24), (38, 30), (44, 31), (44, 18), (41, 36))
# The round day room
def round_room(floor, block):
    for x in range(37, 48):
        for z in range(39, 52):
            if z <= 46 or math.hypot(x - 42, z - 46) <= 5.05:
                d.set(x, floor, z, block(x, z) if callable(block) else block)


round_room(5, "floor")
d.cylinder(42, 6, 45, 2.3, 6, "pink_carpet")
for x, z, side in ((39, 45, "east"), (39, 46, "east"), (45, 44, "west"), (45, 45, "west"), (42, 48, "north"), (41, 48, "north")):
    seat(x, 6, z, side)
d.set(42, 6, 45, "wood")
d.set(42, 7, 45, "potted_pink_tulip")
d.set(37, 6, 39, "bookshelf")
d.set(37, 7, 39, "bookshelf")
d.set(47, 6, 40, "jukebox")
d.set(47, 6, 42, "note_block")
d.set(37, 6, 42, "loom[facing=east]")
d.set(37, 6, 43, "white_wool")
lamps(5, (40, 41), (44, 41), (42, 47))

# ---- First floor north-east: laundry

partition(39, 5, 39, 14, 5, "light_blue_terracotta")
tiles(40, 5, 47, 14, 5, "light_gray_concrete", "gray_concrete")
doorway(39, 13, 5, "east")
for x in (40, 41, 43, 44, 45):                                      # Washing machines
    d.set(x, 6, 5, "dispenser[facing=south]")
    d.set(x, 7, 5, "white_concrete_slab[type=bottom]")
d.box(47, 6, 6, 47, 7, 9, lambda x, y, z: ("white_wool", "light_blue_wool", "white_wool", "white_terracotta")[(y * 3 + z) % 4])
d.box(42, 6, 9, 44, 6, 9, "smooth_quartz")                          # Folding table
d.set(42, 7, 9, "white_wool")
d.set(44, 7, 9, "light_blue_carpet")
d.set(40, 6, 9, "water_cauldron[level=2]")
d.set(40, 6, 10, "water_cauldron[level=3]")
d.loot(40, 6, 11, "warehouse", "east")
lamps(5, (43, 8), (43, 12))
# The chute from the wards above, with rungs for whoever has to clear it
d.box(45, 11, 13, 47, 19, 14, "accent")
d.box(45, 20, 13, 47, 20, 14, slab("trim"))
d.box(46, 9, 13, 46, 19, 13, "accent")
d.box(46, 6, 14, 46, 18, 14, "air")
d.box(46, 6, 13, 46, 8, 13, "accent")
d.box(46, 6, 14, 46, 18, 14, "ladder[facing=south]")
d.set(47, 6, 14, "white_wool")
d.set(47, 7, 14, "white_wool")
d.set(45, 6, 14, "white_carpet")
d.set(45, 6, 13, "white_wool")
d.set(47, 6, 13, "light_blue_wool")
d.set(44, 6, 14, "light_blue_carpet")

# ---- Second floor west: the students' end

partition(8, 32, 18, 32, 10, "brown_terracotta")
partition(8, 40, 12, 40, 10, "brown_terracotta")
doorway(17, 32, 10, "north", 2, open=True)
doorway(15, 40, 10, "south", 2, open=True)
doorway(11, 40, 10, "south")
opening(19, 35, 19, 37, 10)
doorway(17, 15, 10, "north", 2)
for x in (9, 11, 13):                                               # Coats and bags outside the gallery
    d.set(x, 11, 16, "wood_fence")
    d.set(x, 12, 16, ("white_wool", "light_gray_wool", "white_wool")[(x - 9) // 2])
bench(8, 18, 12, 18, 11, "north")
d.set(14, 11, 16, "chiseled_bookshelf[facing=south]")
d.set(15, 11, 16, "bookshelf")
lamps(10, (12, 17), (17, 20), (17, 25), (17, 30))
# The anatomy collection: glass cases with a lamp in each, and one bone too many
for x, z, thing in ((10, 34, "skeleton_skull[rotation=8]"), (13, 34, "bone_block[axis=y]"), (10, 37, "dead_brain_coral"), (13, 37, "wither_skeleton_skull[rotation=2]")):
    d.set(x, 11, z, "wood")
    d.set(x, 12, z, "glass")
    d.set(x, 13, z, slab("wood"))
    if "skull" in thing:
        d.set(x, 12, z, thing)
    if thing.startswith("bone"):
        d.set(x, 12, z, thing)
for z in (33, 36, 39):                                              # Jars along the wall
    d.set(8, 11, z, "wood")
    d.set(8, 12, z, ("lime_stained_glass", "yellow_stained_glass", "orange_stained_glass")[(z - 33) // 3])
    d.set(8, 13, z, slab("wood"))
d.box(15, 11, 34, 15, 13, 34, "bone_block[axis=y]")                 # Something large was put together here
d.box(15, 13, 35, 15, 13, 38, "bone_block[axis=z]")
d.box(15, 11, 38, 15, 12, 38, "bone_block[axis=y]")
for z in (35, 36, 37):
    for x in (14, 16):
        d.set(x, 13, z, "quartz_slab[type=top]")
d.set(15, 14, 34, "skeleton_skull[rotation=0]")
d.box(18, 11, 39, 18, 13, 39, "bookshelf")
d.box(18, 11, 33, 18, 13, 33, "bookshelf")
lamps(10, (11, 36), (17, 36))
# The professor's study
d.box(8, 11, 41, 8, 13, 41, "bookshelf")
d.box(12, 11, 42, 12, 13, 45, "bookshelf")
d.set(12, 12, 44, "chiseled_bookshelf[facing=west]")
desk(8, 43, 10, 43, 11, "south")
seat(9, 11, 44, "north")
d.set(8, 12, 43, "skeleton_skull[rotation=5]")
d.set(10, 12, 43, "candle[candles=1,lit=false]")
d.loot(8, 11, 45, "books", "east")
d.set(10, 14, 43, LAMP)

# ---- Second floor, middle: the children's ward

RAINBOW = ["red_carpet", "orange_carpet", "yellow_carpet", "lime_carpet", "light_blue_carpet", "purple_carpet"]
partition(20, 38, 35, 38, 10, "yellow_terracotta")
d.box(22, 12, 38, 25, 13, 38, GLASS)
d.box(30, 12, 38, 33, 13, 38, GLASS)
opening(27, 38, 28, 38, 10)
opening(36, 35, 36, 37, 10)
doorway(19, 42, 10, "east")
bench(22, 35, 24, 35, 11, "south")
lamps(10, (24, 36), (31, 36), (22, 42), (27, 41), (32, 42))
for i, x in enumerate((21, 24)):                                    # Four small beds, no two alike
    d.bed(x, 11, 40, "north", ("orange", "lime")[i])
    d.set(x + 1, 11, 39, "barrel[facing=up]")
    d.bed(x, 11, 44, "south", ("light_blue", "magenta")[i])
    d.set(x + 1, 11, 45, "barrel[facing=up]")
d.set(22, 12, 39, "potted_dandelion")
d.set(25, 12, 45, "potted_orange_tulip")
drip(20, 11, 40)
d.set(23, 11, 41, "brown_wool")                                     # A bear on the floor
d.set(23, 12, 41, "brown_carpet")
for i in range(6):                                                  # A rainbow to play on
    for j in range(5):
        d.set(29 + i, 11, 40 + j, RAINBOW[i])
# A house to hide in, with an upper floor just big enough
d.box(32, 11, 43, 35, 13, 45, "pink_concrete")
d.box(33, 11, 44, 34, 12, 45, "air")
d.box(33, 11, 43, 33, 12, 43, "air")
for z in (43, 44, 45):
    d.set(32, 14, z, "red_nether_brick_stairs[facing=east,half=bottom]")
    d.set(35, 14, z, "red_nether_brick_stairs[facing=west,half=bottom]")
    d.box(33, 14, z, 34, 14, z, "red_nether_bricks")
d.set(34, 12, 43, "yellow_stained_glass")
for x, y, z, colour in ((30, 11, 45, "red"), (29, 11, 45, "blue"), (30, 12, 45, "yellow"), (31, 11, 45, "lime")):
    d.set(x, y, z, colour + "_concrete")                            # Building blocks
d.set(35, 11, 39, "note_block")
d.set(34, 11, 39, "bookshelf")
d.box(30, 12, 39, 32, 13, 39, "black_concrete")                     # Blackboard, with a drawing left on it
d.loot(20, 11, 45, "home", "east")

# ---- Second floor east: the long ward

partition(37, 34, 47, 34, 10, "light_blue_terracotta")
partition(37, 38, 47, 38, 10, "light_blue_terracotta")
partition(44, 35, 44, 37, 10, "light_blue_terracotta")
seal(10, (48, 34), (48, 38))
opening(41, 34, 43, 34, 10)
opening(41, 38, 43, 38, 10)
opening(37, 15, 38, 15, 10)
doorway(44, 36, 10, "east")
d.box(45, 10, 35, 47, 10, 37, WHITE)
toilet(47, 11, 35, "west")
toilet(47, 11, 37, "west")
d.set(47, 11, 36, "wood")
basin(45, 11, 35, "south")
trail(BLUE, (36, 36, 10), (42, 36, 10), (42, 16, 10))
for i, z in enumerate((18, 22, 26, 30)):
    colours = ("white", "light_blue", "white", "white", "cyan", "white", "white", "light_blue")
    for x, side, dx in ((38, "west", -1), (46, "east", 1)):
        d.bed(x, 11, z, side, colours[i * 2 + (dx > 0)])
        d.set(x + dx, 11, z + 1, "barrel[facing=up]")
        if (i + (dx > 0)) % 2:
            drip(x, 11, z - 1)
        if (i, dx) in ((0, -1), (2, 1), (3, -1)):
            d.set(x + dx, 12, z + 1, ("potted_white_tulip", "potted_cornflower", "potted_poppy")[i % 3])
        if i < 3:
            curtain(x + dx, z + 2, x, z + 2, 11, CURTAIN if dx < 0 else CURTAIN_2)
        if (i, dx) in ((1, 1), (2, -1)):                            # Drawn round the bed
            curtain(x - dx, z, x - dx, z + 1, 11, CURTAIN if dx < 0 else CURTAIN_2)
d.box(41, 11, 30, 44, 11, 30, stairs("wood", "south", top=True))     # Nurses' station in the middle of the way
d.box(41, 11, 32, 44, 11, 32, stairs("wood", "north", top=True))
d.set(41, 11, 31, stairs("wood", "east", top=True))
seat(43, 11, 31, "north")
screen(42, 12, 30, "north")
d.set(44, 12, 30, "bell[attachment=floor,facing=north]")
d.set(41, 12, 32, "potted_fern")
table(42, 11, 22, "white_carpet")
table(42, 11, 23, "white_carpet")
seat(42, 11, 21, "south")
seat(42, 11, 24, "north")
seat(41, 11, 22, "east")
d.set(42, 11, 27, "polished_blackstone_stairs[facing=north,half=bottom]")
d.loot(47, 11, 33, "home", "west")
d.loot(37, 11, 33, "medical", "east")
lamps(10, (42, 18), (42, 23), (42, 28), (40, 36), (42, 42), (42, 48))
round_room(10, "floor")
# Day room: a game of chess that somebody meant to finish
for x in range(41, 44):
    for z in range(43, 46):
        d.set(x, 10, z, "light_blue_terracotta")
d.set(42, 11, 44, "wood_fence")
d.set(42, 12, 44, "polished_blackstone_pressure_plate[powered=false]")
seat(41, 11, 44, "east")
seat(43, 11, 44, "west")
d.box(37, 11, 40, 37, 12, 42, "bookshelf")
d.set(47, 11, 41, "jukebox")
bench(39, 48, 40, 48, 11, "south")
bench(44, 48, 45, 48, 11, "south")
d.set(47, 11, 44, "potted_bamboo")
d.set(38, 11, 45, "wood")
d.set(38, 12, 45, "chiseled_bookshelf[facing=east]")

# ---- Third floor, middle: the director, his secretary, the records

partition(20, 38, 35, 38, 15, "green_terracotta")
partition(24, 39, 24, 45, 15, "green_terracotta")
partition(31, 39, 31, 45, 15, "green_terracotta")
opening(36, 35, 36, 37, 15)
doorway(19, 42, 15, "east")
doorway(22, 38, 15, "south", open=True)
doorway(24, 42, 15, "east")
desk(21, 40, 23, 40, 16, "south")
seat(22, 16, 39, "south")
screen(22, 17, 40, "north")
d.set(23, 17, 40, "potted_allium")
bench(20, 45, 22, 45, 16, "north")
d.set(20, 16, 39, "chiseled_bookshelf[facing=south]")
d.box(25, 16, 41, 30, 16, 43, "red_carpet")
d.box(28, 16, 41, 28, 16, 43, stairs("wood", "west", top=True))
d.set(28, 16, 43, "wood")
seat(29, 16, 42, "west")
d.set(28, 17, 43, "candle[candles=2,lit=false]")
seat(26, 16, 41, "east")
seat(26, 16, 43, "east")
for x in (25, 26, 29, 30):
    d.box(x, 16, 39, x, 18, 39, "bookshelf")
d.box(27, 16, 39, 28, 16, 39, "wood")
d.set(27, 17, 39, "decorated_pot[cracked=false,facing=south]")
d.loot(28, 17, 39, "office", "south")
d.box(27, 16, 46, 28, 17, 46, "air")
doorway(27, 46, 15, "south", 2)
# A cupboard for coats; the coats do not hide the ladder very well
partition(32, 40, 33, 40, 15)
partition(32, 42, 33, 42, 15)
partition(33, 41, 33, 41, 15)
doorway(31, 41, 15, "east")
partition(34, 38, 34, 38, 15)
doorway(34, 38, 15, "south")
d.box(35, 16, 40, 35, 18, 45, lambda x, y, z: "chiseled_bookshelf[facing=west]" if (y + z) % 3 else "bookshelf")
d.box(32, 16, 43, 32, 18, 45, lambda x, y, z: "barrel[facing=east]" if (y + z) % 2 else "bookshelf")
d.box(33, 16, 45, 33, 17, 45, "barrel[facing=north]")
d.loot(34, 16, 45, "books", "north")
bench(29, 35, 31, 35, 16, "south")
d.set(26, 16, 35, "trim")
d.set(26, 17, 35, "potted_flowering_azalea_bush")
d.box(20, 15, 35, 35, 15, 37, "light_gray_concrete")
lamps(15, (24, 36), (31, 36), (22, 42), (27, 42), (34, 42))

# ---- Third floor east: isolation

d.box(37, 15, 16, 47, 15, 38, WHITE)
partition(37, 34, 47, 34, 15, "orange_terracotta")
partition(37, 38, 47, 38, 15, "orange_terracotta")
partition(44, 35, 44, 37, 15, "orange_terracotta")
seal(15, (48, 34), (48, 38), (48, 30))
doorway(44, 36, 15, "east")
toilet(47, 16, 35, "west")
basin(45, 16, 35, "south")
opening(37, 15, 38, 15, 15)
opening(41, 34, 43, 34, 15)
opening(41, 38, 43, 38, 15)
for x in (40, 44):
    partition(x, 16, x, 33, 15, "orange_terracotta")
for z in (19, 23, 27, 30):
    partition(37, z, 39, z, 15, "orange_terracotta")
    partition(45, z, 47, z, 15, "orange_terracotta")
opening(40, 16, 40, 17, 15)
for i, z in enumerate((20, 24, 28)):                                # Rooms with a window to the corridor
    for x, side in ((40, "west"), (44, "east")):
        doorway(x, z, 15, side, open=(i, x) in ((0, 40), (2, 44)))
        d.set(x, 17, z + 1, "glass")
        d.set(x, 18, z + 1, "glass")
for x, z, side, colour in ((38, 22, "west", "white"), (38, 26, "west", "white"), (46, 22, "east", "yellow"), (46, 18, "east", "white"), (46, 26, "east", "white")):
    d.bed(x, 16, z, side, colour)
    drip(x, 16, z - 1)
opening(44, 17, 44, 17, 15)
d.set(37, 16, 28, "white_wool")                                     # One room was cleared for blankets
d.set(37, 16, 29, "white_wool")
d.set(37, 17, 29, "light_blue_wool")
d.set(47, 16, 28, "barrel[facing=up]")
d.set(47, 16, 29, "barrel[facing=up]")
d.loot(45, 16, 29, "medical", "north")
d.box(46, 17, 15, 46, 18, 15, "air")                                # The laundry chute
d.set(46, 16, 15, "iron_block")
d.set(46, 19, 14, "accent")
curtain(41, 30, 43, 30, 16, CURTAIN_2, 4)                            # Air lock of plastic sheets
d.clear(42, 16, 30, 42, 17, 30)
curtain(41, 33, 43, 33, 16, CURTAIN_2, 4)
d.clear(41, 16, 33, 41, 17, 33)
opening(40, 32, 40, 32, 15, 2)
opening(44, 32, 44, 32, 15, 2)
for x in (37, 47):                                                  # Showers and gowns
    d.set(x, 16, 31, "cauldron")
    d.set(x, 18, 31, "iron_trapdoor[facing=south,half=top,open=false]")
    d.set(x, 16, 33, "wood_fence")
    d.set(x, 17, 33, "yellow_wool")
# What was pushed in front of the door, and the gap where someone came through
d.set(43, 16, 35, "wood")
d.set(43, 17, 35, stairs("wood", "south", top=True))
d.set(42, 16, 35, "barrel[facing=north]")
d.set(42, 17, 35, "wood_fence")
d.set(43, 18, 35, slab("wood"))
lamps(15, (42, 18), (42, 22), (42, 26), (42, 32), (38, 36), (42, 42), (42, 48))
# Winter garden
def winter(x, z):
    return "paving_2" if x in (41, 42, 43) or z in (44, 45) else "moss_block"


round_room(15, winter)
for x, z, plant in ((38, 40, "flowering_azalea"), (39, 42, "azalea"), (46, 41, "azalea"), (45, 47, "flowering_azalea"), (38, 47, "azalea"), (39, 48, "potted_bamboo"),
                    (45, 40, "fern"), (46, 43, "fern"), (38, 43, "fern"), (39, 47, "fern"), (45, 49, "pink_tulip"), (40, 49, "allium"), (44, 46, "oxeye_daisy"), (40, 41, "pink_tulip"),
                    (37, 41, "fern"), (47, 40, "cornflower"), (40, 47, "oxeye_daisy"), (44, 48, "allium")):
    d.set(x, 16, z, plant)
d.cylinder(42, 15, 44.5, 1.5, 15, "paving")
bench(42, 47, 42, 47, 16, "north")
bench(37, 44, 37, 45, 16, "east")
bench(47, 44, 47, 45, 16, "west")

# ---- Attic: old equipment in front, and behind a wall of planks the place where someone held out

doorway(19, 42, 20, "east", open=True)
d.clear(20, 21, 42, 20, 22, 42)
for z in range(34, 47):
    top = max(slope(29, z))
    for y in range(21, top):
        d.set(29, y, z, "wood")
d.box(22, 21, 37, 22, 22, 37, "barrel[facing=up]")
for x, z, side in ((21, 45, "east"), (21, 44, "east"), (28, 44, "west"), (28, 45, "north")):
    seat(x, 21, z, side)                                           # Chairs, a bath, a cot, bones on a stand
d.set(28, 22, 45, stairs("wood", "north", top=True))
d.set(27, 21, 45, "cauldron")
d.set(26, 21, 45, "powder_snow_cauldron[level=1]")
d.set(20, 21, 38, "wood_fence")
d.set(20, 22, 38, "skeleton_skull[rotation=13]")
d.set(24, 21, 38, "white_wool")
d.set(25, 21, 38, "smooth_quartz_slab[type=bottom]")
d.set(22, 21, 38, "jukebox")
d.set(25, 21, 40, "cobweb")
d.set(23, 21, 37, "barrel[facing=south]")
d.set(25, 21, 45, "wood")
d.bed(24, 21, 44, "east", "gray")
d.bed(24, 21, 43, "east", "gray")
d.set(26, 21, 37, "polished_blackstone_stairs[facing=south,half=bottom]")
d.set(27, 21, 37, "polished_blackstone_stairs[facing=west,half=bottom]")
d.set(28, 21, 41, "loom[facing=west]")
d.set(28, 21, 38, "chiseled_bookshelf[facing=west]")
d.loot(28, 21, 39, "warehouse", "west")
for x in (22, 26, 32):
    d.box(x, 26, 40, x, 26, 40, log("wood_beam", "z"))
d.set(24, 26, 40, LAMP)
d.clear(32, 20, 41, 32, 20, 41)
d.box(32, 16, 41, 32, 20, 41, "ladder[facing=west]")
d.bed(34, 21, 38, "north", "green")
d.bed(33, 21, 38, "north", "brown")
d.set(30, 21, 38, "campfire[facing=north,lit=false]")
d.set(31, 21, 37, "wood")
d.set(31, 22, 37, "candle[candles=3,lit=false]")
d.loot(35, 21, 40, "armory", "west")
d.loot(35, 21, 42, "kitchen", "west")
d.set(30, 21, 43, "wood")
d.set(30, 22, 43, "note_block")
d.set(31, 21, 43, "jukebox")
d.set(34, 21, 43, "white_wool")
d.set(33, 21, 43, "crafting_table")
d.box(36, 22, 39, 36, 23, 41, GLASS)                                # It looks out on the helicopter

# ---- Tower: the pump room, the lookout and what is above it

d.set(14, 21, 41, "barrel[facing=up]")
d.set(14, 26, 41, "copper_block")
d.box(14, 27, 41, 14, 29, 41, "copper_bars[east=false,north=false,south=false,west=false]")
d.set(15, 26, 41, "cauldron")
d.loot(18, 26, 41, "tools", "south")
for level in (5, 10, 15, 20, 25):
    d.set(16, level + 4, 42, LAMP)
d.clear(13, 31, 40, 19, 33, 48)
stair_hole = [(x, z) for x in range(14, 19) for z in range(44, 48)]
for x, z in stair_hole:
    if z > 44 or x < 17:
        d.clear(x, 30, z, x, 34, z)
for x in range(14, 17):
    d.set(x, 31, 43, "wood_fence")
d.box(13, 31, 47, 13, 31, 48, "barrel[facing=up]")
d.set(19, 31, 48, "wood")
d.set(19, 32, 48, "bell[attachment=floor,facing=north]")
desk(13, 41, 13, 42, 31, "east")                                    # Somebody watched the roads from here
d.set(13, 32, 41, "note_block")
d.set(13, 32, 42, "candle[candles=2,lit=false]")
seat(14, 31, 41, "west")
d.bed(18, 31, 40, "east", "gray")
d.box(16, 31, 40, 16, 36, 40, log("wood_beam"))
d.box(16, 31, 41, 16, 35, 41, "ladder[facing=south]")
d.loot(15, 36, 45, "treasure", "north")
d.set(17, 36, 45, "bookshelf")
d.set(17, 36, 44, "candle[candles=4,lit=false]")
d.box(16, 34, 44, 16, 34, 44, LAMP)

# ---- Way out to the roofs

d.box(37, 21, 15, 38, 22, 15, "air")
doorway(37, 15, 20, "south", 2)
doorway(39, 13, 10, "east")
doorway(15, 40, 15, "north", 2)
lamps(10, (36, 13))
lamps(15, (36, 13))
lamps(20, (36, 9))
d.box(36, 25, 9, 36, 28, 9, "iron_chain[axis=y]")
# In the glasshouse
for x in (15, 16, 19, 20):
    for z in (6, 9):
        d.set(x, 11, z, "podzol")
        d.set(x, 12, z, ("allium", "oxeye_daisy", "azure_bluet", "cornflower", "lily_of_the_valley", "fern", "poppy", "dandelion")[(x + z) % 8])
d.box(15, 11, 5, 20, 11, 5, "composter[level=6]")
for x in (15, 17, 20):
    d.set(x, 12, 5, ("potted_allium", "potted_azure_bluet", "potted_red_mushroom")[(x - 15) // 2 if x < 20 else 2])
d.loot(20, 11, 10, "tools", "north")
d.set(15, 11, 10, "water_cauldron[level=3]")

# ================================================================================================ Outside again: the grounds


def ambulance(open=True):
    """Three wide and eight long, its nose to the north."""
    v = Design("ambulance", "Ambulance", type="hospital", size=16)
    v.box(0, 1, 0, 2, 1, 7, WHITE)
    for x in (0, 2):
        v.set(x, 1, 1, "black_concrete")
        v.set(x, 1, 6, "black_concrete")
        v.box(x, 2, 2, x, 2, 7, RED)
        v.box(x, 3, 2, x, 3, 7, WHITE)
        v.set(x, 2, 1, "black_stained_glass")
        v.set(x, 3, 1, "smooth_quartz_slab[type=bottom]")
        v.set(x, 1, 0, "redstone_lamp")
        v.set(x, 3, 3, "white_concrete")
    v.set(1, 1, 0, "light_gray_concrete")
    v.set(1, 2, 1, "black_stained_glass")
    v.set(1, 3, 1, "smooth_quartz_slab[type=bottom]")
    v.box(0, 2, 0, 2, 2, 0, "smooth_quartz_slab[type=bottom]")
    v.box(1, 1, 3, 1, 1, 7, "smooth_quartz_slab[type=bottom]")
    v.box(1, 2, 3, 1, 2, 7, "air")
    v.box(1, 3, 2, 1, 3, 7, "smooth_quartz_slab[type=top]")
    v.set(1, 2, 2, WHITE)
    v.set(1, 3, 2, WHITE)
    v.set(0, 4, 2, "blue_stained_glass")
    v.set(2, 4, 2, "blue_stained_glass")
    v.set(1, 4, 2, "smooth_quartz_slab[type=bottom]")
    if open:
        for y in (1, 2):
            v.set(0, y, 8, "iron_trapdoor[facing=east,half=bottom,open=true]")
            v.set(2, y, 8, "iron_trapdoor[facing=west,half=bottom,open=true]")
    return dict(v.blocks)


d.paste(ambulance(), 2, 0, 20)
d.loot(3, 2, 23, "medical", "south")
d.box(5, 1, 28, 5, 1, 28, "smooth_quartz_slab[type=top]")            # A stretcher left on the way in
d.box(5, 1, 29, 5, 1, 29, "smooth_quartz_slab[type=top]")
d.set(5, 2, 28, "white_carpet")
d.set(5, 2, 29, "red_carpet")


def hedge(x1, z1, x2, z2, high=1):
    d.box(x1, 1, z1, x2, high, z2, "wood_leaves[persistent=true]")


def sow(x1, z1, x2, z2, flowers, every=3):
    """Flowers in a bed, thick and thin."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and (x * 5 + z * 7 + x * z) % every:
                d.set(x, 1, z, flowers[(x * 3 + z * 5 + x // 2) % len(flowers)])


# Forecourt: a short drive under the canopy, round an island with the path from the street
d.box(20, 0, 49, 35, 0, 51, "road")
d.box(20, 0, 52, 22, 0, 55, "road")
d.box(33, 0, 52, 35, 0, 55, "road")
d.box(23, 0, 52, 32, 0, 55, "grass")
d.box(26, 0, 47, 29, 0, 55, "paving")
for x in (26, 28):
    d.box(x, 0, 49, x, 0, 51, WHITE)
for x in (23, 32):
    d.box(x, 0, 52, x, 0, 55, "paving_2")
d.box(24, 1, 53, 24, 1, 55, "wood_leaves[persistent=true]")
d.box(31, 1, 53, 31, 1, 55, "wood_leaves[persistent=true]")
for x in (24, 31):                                                  # Flagpoles
    d.set(x, 1, 54, "trim")
    d.box(x, 2, 54, x, 10, 54, POST)
    d.set(x, 11, 54, "lightning_rod[facing=up]")
sow(25, 53, 25, 55, ["red_tulip", "white_tulip"], 7)
sow(30, 53, 30, 55, ["red_tulip", "white_tulip"], 7)
d.box(13, 0, 50, 19, 0, 55, "grass")
for x, z in ((21, 47), (22, 47), (33, 47), (34, 47)):
    d.set(x, 1, z, slab("trim", top=True))
d.set(24, 1, 47, "polished_blackstone_stairs[facing=south,half=bottom]")
d.set(31, 1, 47, "composter[level=2]")

# Triage tent on the lawn, its open end to the street, cots on both sides
d.box(7, 0, 47, 18, 0, 55, "grass")
for z in range(49, 55):
    for x, side in ((7, "east"), (14, "west")):
        d.set(x, 1, z, "white_wool")
        d.set(x, 2, z, f"white_wool_stairs[facing={side},half=bottom]")
    for x, y, side in ((8, 3, "east"), (13, 3, "west"), (9, 4, "east"), (12, 4, "west")):
        d.set(x, y, z, f"white_wool_stairs[facing={side},half=bottom]")
    for x in (10, 11):
        d.set(x, 4, z, "green_wool" if 50 <= z <= 52 else "white_wool")
for z in (51,):
    d.set(9, 4, z, "green_wool_stairs[facing=east,half=bottom]")
    d.set(12, 4, z, "green_wool_stairs[facing=west,half=bottom]")
for x in (7, 8, 9, 12, 13, 14):                                     # Back wall, with a way through to the building
    for y in range(1, 4):
        if d.get(x, y, 49) is None and y <= {7: 1, 8: 2, 9: 3}[min(x, 21 - x)]:
            d.set(x, y, 49, "white_wool")
d.box(10, 0, 46, 11, 0, 55, "dirt_path")
d.box(10, 0, 47, 18, 0, 47, "dirt_path")
for z, x in ((51, 8), (54, 8), (54, 13)):
    d.set(x, 1, z, "white_wool_slab[type=bottom]")
    d.set(x, 1, z - 1, "smooth_quartz_slab[type=bottom]")
drip(8, 1, 52)
d.loot(13, 1, 51, "medical", "west")
d.set(13, 1, 50, "barrel[facing=up]")
sow(15, 49, 19, 55, ["short_grass", "fern", "short_grass"], 3)

# South-east corner: a tree, benches, bicycles
d.box(35, 0, 55, 55, 0, 55, "paving")
d.box(51, 0, 30, 55, 0, 54, "grass")
d.box(36, 0, 53, 50, 0, 54, "grass")
d.box(52, 0, 30, 53, 0, 55, "paving_2")
for x, z in ((37, 53), (47, 53), (49, 51)):
    d.set(x, 0, z, "grass")
hedge(55, 14, 55, 54)
d.clear(55, 1, 23, 55, 1, 24)
d.clear(55, 1, 36, 55, 1, 37)
d.box(54, 0, 36, 55, 0, 37, "paving")
d.tree(54, 1, 48, 5, 2.4)
d.tree(54, 1, 33, 6, 2.5)
d.tree(54, 1, 41, 4, 1.9)
sow(51, 30, 55, 54, ["short_grass", "oxeye_daisy", "short_grass", "fern", "cornflower"], 2)
sow(37, 53, 50, 54, ["short_grass", "white_tulip", "red_tulip", "fern"], 3)
bench(51, 45, 51, 46, 1, "east")
bench(51, 38, 51, 39, 1, "east")
for z in (49, 51, 53):                                              # Bicycle racks
    d.set(50, 1, z, "iron_bars")
    d.set(51, 1, z, "iron_bars")

# East: the canteen's terrace
d.box(51, 0, 14, 55, 0, 29, "paving")
for x, z in ((52, 17), (52, 20), (53, 27)):
    table(x, 1, z)
    seat(x, 1, z - 1, "south")
    seat(x + 1, 1, z, "west")
    d.box(x, 3, z, x, 3, z, "wood_fence")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(x + dx, 4, z + dz, ("yellow_wool_slab[type=bottom]" if (dx + dz) % 2 else "white_wool_slab[type=bottom]"))
    d.set(x, 2, z, "wood_fence")
for z in (15, 22, 25, 29):
    d.set(54, 1, z, "trim")
    d.set(54, 2, z, "flowering_azalea" if z % 2 else "azalea")

# North: deliveries, bins and the back way out
d.box(8, 0, 1, 13, 0, 2, "grass")
hedge(8, 2, 13, 2)
d.tree(11, 1, 1, 5, 2.0)
sow(8, 1, 13, 1, ["short_grass", "fern", "oxeye_daisy"], 3)
d.box(34, 0, 0, 38, 0, 2, "grass")
hedge(35, 2, 38, 2)
d.tree(37, 1, 1, 5, 2.0)
d.box(40, 0, 0, 47, 0, 3, "cobbles")
d.box(41, 1, 2, 42, 2, 2, "barrel[facing=up]")
d.set(41, 2, 2, "barrel[facing=south]")
d.set(40, 1, 3, "composter[level=5]")
d.box(48, 0, 0, 55, 0, 2, "cobbles")
d.box(49, 1, 1, 50, 1, 1, "coal_block")
d.set(55, 0, 14, "paving")

# The garden: beds of healing plants round the fountain, two trees, seats out of the wind
for x1, z1, x2, z2, herbs in ((21, 20, 24, 23, ["allium", "allium", "lily_of_the_valley"]), (31, 20, 34, 23, ["oxeye_daisy", "azure_bluet"]),
                              (21, 29, 24, 31, ["cornflower", "blue_orchid"]), (31, 29, 34, 31, ["poppy", "red_tulip", "pink_tulip"])):
    for x in (x1 - 1, x2 + 1):
        for z in range(z1 - 1, z2 + 2):
            if d.get(x, 0, z) == "grass":
                d.set(x, 1, z, "wood_leaves[persistent=true]") if x not in (20, 35) and (z - z1) % 4 != 1 else None
    sow(x1, z1, x2, z2, herbs, 5)
d.clear(22, 1, 21, 22, 1, 21)
d.tree(22, 1, 21, 6, 2.6)
d.clear(33, 1, 30, 33, 1, 30)
d.tree(33, 1, 30, 7, 2.6)
for z in (25, 26, 27):
    seat(21, 1, z, "east") if z != 26 else None
    seat(34, 1, z, "west") if z != 26 else None
d.set(21, 1, 26, "wood")
d.set(34, 1, 26, "wood")
# A way down from a window of the long ward: sheets, knotted together
d.clear(35, 10, 25, 35, 10, 25)
for y in (5, 7, 9, 11):
    d.set(35, y, 25, "white_wall_banner[facing=west]" if y != 7 else "light_blue_wall_banner[facing=west]")
d.box(36, 12, 26, 36, 13, 26, "air")

# Bushes stand in earth
for (x, y, z), block in list(d.blocks.items()):
    if block in ("azalea", "flowering_azalea") and d.get(x, y - 1, z) == "trim":
        d.set(x, y - 1, z, "rooted_dirt")

# Branches do not reach over the pavement
d.blocks = {(x, y, z): block for (x, y, z), block in d.blocks.items() if 0 <= x < d.size and 0 <= z < d.size or "leaves" not in block}
d.save()
