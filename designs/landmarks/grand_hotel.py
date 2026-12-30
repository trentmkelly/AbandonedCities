"""A grand hotel: two wings with domed corner towers around a forecourt, and a glass dome over the lobby.

  Ground   lobby and great stair | dining room, kitchen | ballroom, bar | palm court | pool, service yard
  1st      rooms west; east the ballroom's gallery, and a card room that has windows but no door
  2nd, 3rd rooms, each with the story of whoever left it
  Attic    staff quarters and lost property in the west, the royal suite in the east, the roof between them
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, mirrored, opposite, slab, split, stairs

d = Design("grand_hotel", "Grand hotel")

LAMP = "redstone_lamp"
CREAM, MARBLE, BLACK = "polished_calcite", "smooth_quartz", "polished_blackstone"
BRASS = "waxed_cut_copper"
BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
FLOORS = (0, 7, 12, 17, 22)
CX, CZ = 27.5, 23                                                   # The middle of the lobby


# ------------------------------------------------------------------------------------------------ Tools

def pen(side, plane):
    """put(along, layer, out, block) for one façade; out 0 is its face, 1 stands before it, -1 lies behind."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def tabletop(x, y, z, top="white_carpet", leg="wood_fence"):
    d.set(x, y, z, leg)
    d.set(x, y + 1, z, top)


def tiles(x1, z1, x2, z2, y, one, two, every=1):
    d.box(x1, y, z1, x2, y, z2, lambda x, _, z: one if (x // every + z // every) % 2 else two)


def lamps(y, *spots):
    for x, z in spots:
        d.set(x, y, z, LAMP)


def basin(x, y, z, facing):
    d.set(x, y, z, "water_cauldron[level=2]")
    d.set(x, y + 1, z, f"tripwire_hook[attached=false,facing={facing}]")


def candles(colour, n=1):
    return f"{colour}_candle[candles={n},lit=false]"


def case(colour, lying="up"):
    """A suitcase."""
    return f"{colour}_shulker_box[facing={lying}]"


def dogleg(x, way, z, levels, material="trim", floor="floor", steps=None):
    """A staircase in 9 x 5 blocks. It starts from the landing at x and goes `way` (1 east, -1 west), turns half way up
    and comes back. Storeys may be five or seven high."""
    out, back = ("east", "west") if way > 0 else ("west", "east")
    at = lambda i: x + way * i
    steps = steps or material
    for low, high in zip(levels, levels[1:]):
        half = 3 if high - low == 5 else 4
        d.clear(at(4), high, z, at(8), high, z + 4)
        for i in range(half):
            d.box(at(3 + i), low + 1 + i, z, at(3 + i), low + 1 + i, z + 1, stairs(steps, out))
            if i:
                d.box(at(3 + i), low + i, z, at(3 + i), low + i, z + 1, stairs(material, back, top=True))
        d.box(at(3 + half), low + half, z, at(8), low + half, z + 4, material)
        for i in range(high - low - half):
            column = at(2 + half - i)
            d.box(column, low + half + 1 + i, z + 3, column, low + half + 1 + i, z + 4, stairs(steps, back))
            d.box(column, low + half + i, z + 3, column, low + half + i, z + 4, stairs(material, out, top=True))
        d.box(at(4), low + 1, z + 2, at(2 + half), high + 1, z + 2, BARS)
    top = levels[-1]
    d.box(at(4), top + 1, z, at(4), top + 1, z + 1, BARS)
    d.clear(at(5), top + 1, z + 2, at(8), top + 1, z + 2)


# ------------------------------------------------------------------------------------------------ Footprint

W_TOWER, E_TOWER = (7.5, 43.5), (47.5, 43.5)


def inside(x, z):
    if 11 <= z <= 44 and (3 <= x <= 18 or 37 <= x <= 52) or 11 <= z <= 34 and 18 <= x <= 37:
        return True
    return any(math.hypot(x - cx, z - cz) <= 6.25 for cx, cz in (W_TOWER, E_TOWER))


PLAN = {(x, z) for x in range(56) for z in range(56) if inside(x, z)}
OUTER = {(x, z) for x, z in PLAN if any((x + a, z + b) not in PLAN for a, b in SIDES.values())}
AROUND = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
LINING = {(x, z) for x, z in PLAN - OUTER if any((x + a, z + b) in OUTER for a, b in AROUND)}
ROOM = PLAN - OUTER - LINING

d.box(0, 0, 0, 55, 0, 55, "grass")
for x, z in PLAN:
    d.set(x, 0, z, "foundation" if (x, z) not in ROOM else "floor")
    for y in FLOORS[1:]:
        d.set(x, y, z, "wall" if (x, z) in OUTER else CREAM if (x, z) in LINING else "floor")
    if (x, z) in OUTER:
        d.box(x, 1, z, x, 21, z, "wall")
        d.set(x, 1, z, "foundation")
    elif (x, z) in LINING:
        d.box(x, 1, z, x, 21, z, CREAM)


# ------------------------------------------------------------------------------------------------ Façades

def window(side, plane, first, last, bottom, top, sill=True, head="arch", glass="glass_pane", hood=True):
    """A window set back behind its frame. Bottom and top are the layers of its lowest and highest glass."""
    put = pen(side, plane)
    low, high = ends(side)
    for a in range(first, last + 1):
        for y in range(bottom, top + 1):
            put(a, y, 0, "air")
            put(a, y, -1, glass(a, y) if callable(glass) else glass)
        put(a, top + 1, 0, "trim")
    for a in (first - 1, last + 1):
        for y in range(bottom, top + 1):
            put(a, y, 0, "trim" if y in (bottom, top) else "accent")
    if head == "arch" and last > first:
        put(first, top, 0, stairs("trim", low, top=True))
        put(last, top, 0, stairs("trim", high, top=True))
    if sill:
        for a in range(first - 1, last + 2):
            put(a, bottom - 1, 1, slab("trim", top=True))
    if hood:
        for a in range(first - 1, last + 2):
            put(a, top + 2, 1, slab("trim"))


def balcony(side, plane, first, last, floor, rail="trim_wall"):
    """One step deep. The rail stands on its edge."""
    put = pen(side, plane)
    for a in range(first, last + 1):
        put(a, floor, 1, "trim")
        put(a, floor, 2, stairs("trim", opposite(side), top=True))
        put(a, floor + 1, 2, rail)
    for a in (first, last):
        put(a, floor + 1, 1, rail)
        put(a, floor - 1, 1, stairs("trim", opposite(side), top=True))


def french(side, plane, first, last, floor, tall=3, **more):
    """A window down to the floor, with a way out through its middle."""
    window(side, plane, first, last, floor + 1, floor + tall, sill=False, **more)
    put = pen(side, plane)
    if last - first > 2:
        first, last = first + 1, last - 1
    for a, hinge in ((first, "left"), (last, "right")):
        for y, half in ((1, "lower"), (2, "upper")):
            put(a, floor + y, -1, f"wood_door[facing={opposite(side)},half={half},hinge={hinge},open=false]")


def awning(side, plane, first, last, y, colours=("red", "white")):
    """Striped cloth on a frame, two steps deep."""
    put = pen(side, plane)
    for a in range(first, last + 1):
        put(a, y, 1, stairs(colours[a % 2] + "_wool", opposite(side)))
        put(a, y - 1, 2, slab(colours[a % 2] + "_wool", top=True))


def course(y, block, where=None):
    """Runs round the whole building, one step out."""
    for x in range(56):
        for z in range(56):
            if (x, z) in PLAN or d.get(x, y, z) is not None or where and not where(x, z):
                continue
            for side, (dx, dz) in SIDES.items():
                if (x - dx, z - dz) in OUTER:
                    d.set(x, y, z, stairs(block, opposite(side), top=True) if block == "trim" else block)
                    break
            else:
                if any((x + a, z + b) in OUTER for a, b in AROUND):
                    near = next(side for side, (dx, dz) in SIDES.items() if any((x - dx + a, z - dz + b) in OUTER for a, b in SIDES.values()))
                    d.set(x, y, z, stairs(block, opposite(near), top=True) if block == "trim" else block)


BAYS = ((20, 23), (27, 30), (34, 37))
for side, plane in (("west", 3), ("east", 52)):
    put = pen(side, plane)
    for z in (11, 18, 25, 32, 38):                                  # Giant pilasters
        for y in range(1, 21):
            put(z, y, 1, "foundation" if y < 2 else "trim" if y in (6, 20) else "accent")
        put(z, 7, 1, "trim")
        put(z, 21, 1, "trim")
    for n, (a, b) in enumerate(BAYS):
        for floor in FLOORS[1:4]:
            if side == "east" and floor == 7 and n:
                continue                                            # The ballroom's windows go through
            if floor == 7:
                french(side, plane, a, b, floor)
                balcony(side, plane, a - 1, b + 1, floor)
            elif floor == 12:
                french(side, plane, a + 1, b - 1, floor, head="flat")
                balcony(side, plane, a, b, floor, BARS)
            else:
                window(side, plane, a + 1, b - 1, floor + 2, floor + 3, head="arch", hood=False)
                for z in (a + 1, b - 1):
                    put(z, floor + 2, 1, ("potted_red_tulip", "potted_fern", "potted_oxeye_daisy", "potted_pink_tulip")[(z + n) % 4])
        if side == "east" and n:
            window(side, plane, a, b, 2, 10)
            for z in (a, b):
                put(z, 9, 0, stairs("trim", ends(side)[z == b], top=True))
            for z in (a + 1, b - 1):
                put(z, 10, 0, "air")
        else:
            window(side, plane, a, b, 2, 5, hood=False)
            if side == "west" and n or side == "east":
                awning(side, plane, a - 1, b + 1, 6)
    for z, y in ((13, 3), (14, 3), (15, 9), (16, 9), (13, 14), (14, 14), (15, 19), (16, 19)):   # The stairs' windows climb with them
        for up in (0, 1):
            put(z, y + up, 0, "air")
            put(z, y + up, -1, "glass_pane")
        put(z, y - 1, 1, slab("trim", top=True))
        put(z, y + 2, 0, "trim")

for (cx, cz), spread in ((W_TOWER, (200, 155, 110, 65)), (E_TOWER, (-20, 25, 70, 115))):   # Round towers, all windows
    ring = sorted(((x, z) for x, z in OUTER if 5.2 < math.hypot(x - cx, z - cz) <= 6.25), key=lambda at: math.atan2(at[1] - cz, at[0] - cx))
    for x, z in ring:
        angle = math.degrees(math.atan2(z - cz, x - cx)) % 360
        n = min(abs((angle - s + 180) % 360 - 180) for s in spread)
        inner = [(x + a, z + b) for a, b in AROUND if (x + a, z + b) in LINING and math.hypot(x + a - cx, z + b - cz) < math.hypot(x - cx, z - cz)]
        for floor in FLOORS[:4]:
            low, high = (2, 5) if floor == 0 else (floor + 2, floor + 4)
            if n < 15:
                for y in range(low, high):
                    d.set(x, y, z, "air")
                    for at in inner:
                        d.set(at[0], y, at[1], "glass_pane")
                d.set(x, high, z, "trim")
                d.set(x, low - 1, z, "trim")
            else:
                d.box(x, floor + 1 + (floor == 0), z, x, high, z, "accent" if n > 19 else "wall")

course(7, "trim")
for cx, cz in (W_TOWER, E_TOWER):                                    # A balcony runs round each tower
    for x in range(56):
        for z in range(39, 54):
            far = math.hypot(x - cx, z - cz)
            if far <= 8.2 and (x, z) not in PLAN and not (13 < x < 42 and z < 45):
                d.set(x, 12, z, "trim_slab[type=top]")
                if far > 7.2:
                    d.set(x, 13, z, BARS)
course(21, "trim_slab[type=top]")
course(22, "trim")

# Ends of the wings towards the forecourt, and the corridors' windows
for side, plane in (("east", 18), ("west", 37)):
    for a in (36, 40):
        window(side, plane, a, a + 2, 2, 5, hood=False)
        for floor in (7, 12, 17):
            if floor == 7 and side == "west":
                continue
            window(side, plane, a, a + 2, floor + 2, floor + 3 + (floor == 7), hood=False)
        if side == "west":
            window(side, plane, a, a + 2, 9, 10, hood=False)
for a, b in ((15, 16), (39, 40)):
    for floor in (0, 7, 12, 17):
        window("south", 44, a, b, floor + 2, floor + 4, hood=False)

# Rear of the wings
for x1 in (6, 10, 43, 47):
    for floor, high in ((0, 4), (7, 11), (12, 15), (17, 20)):
        window("north", 11, x1, x1 + 2, floor + 3, high, hood=False)
for x in (3, 9, 14, 18, 37, 41, 46, 52):
    put = pen("north", 11)
    for y in range(1, 22):
        put(x, y, 1, "foundation" if y < 2 else "trim" if y in (6, 21) else "accent")

# ---- The middle of the front: four giant half columns and three windows as high as the lobby

put = pen("south", 34)
for x in (19, 24, 31, 36):
    for y in range(8, 21):
        put(x, y, 1, "trim" if y in (8, 20) else "accent")
    put(x, 21, 1, "trim")
for a, b in ((20, 23), (25, 30), (32, 35)):
    for y in range(8, 21):
        for x in range(a, b + 1):
            put(x, y, 0, "trim" if y in (12, 17) else "air")
            put(x, y, -1, CREAM if y in (12, 17) else "glass_pane")
    put(a, 20, 0, stairs("trim", "west", top=True))
    put(b, 20, 0, stairs("trim", "east", top=True))
    for floor in (12, 17):
        for x in range(a, b + 1):
            put(x, floor + 1, 0, BARS)
for x in range(25, 31):
    put(x, 19, 0, stairs("trim", "west", top=True) if x == 25 else stairs("trim", "east", top=True) if x == 30 else "air")
    put(x, 20, 0, "trim")
for a, b in ((20, 22), (33, 35)):
    window("south", 34, a, b, 2, 5, hood=False)

# ------------------------------------------------------------------------------------------------ Roofs

def mansard(x1, z1, x2, z2, y, paper):
    """Steep slopes round an attic four high, and a flat deck above it."""
    def ring(k, h, block):
        d.box(x1 + k, h, z1 + k, x2 - k, h, z1 + k, stairs("roof", "south") if block == "s" else block)
        d.box(x1 + k, h, z2 - k, x2 - k, h, z2 - k, stairs("roof", "north") if block == "s" else block)
        d.box(x1 + k, h, z1 + k, x1 + k, h, z2 - k, stairs("roof", "east") if block == "s" else block)
        d.box(x2 - k, h, z1 + k, x2 - k, h, z2 - k, stairs("roof", "west") if block == "s" else block)
        if block == "s":
            for x in (x1 + k, x2 - k):
                d.set(x, h, z1 + k, stairs("roof", "south"))
                d.set(x, h, z2 - k, stairs("roof", "north"))
    ring(0, y + 1, "s")
    for h in (1, 2):
        ring(1, y + h, "roof")
        ring(2, y + h, paper)
    ring(1, y + 3, "s")
    for h in (3, 4):
        ring(2, y + h, "roof")
    ring(2, y + 5, "trim")
    d.box(x1 + 3, y + 5, z1 + 3, x2 - 3, y + 5, z2 - 3, "flat_roof")
    ring(2, y + 6, lambda x, _, z: BARS if (x + z) % 4 else "trim_wall")


def dormer(side, plane, middle, y, wide=1):
    """A window in the mansard with its own little gable. `plane` is that of the wall below."""
    put = pen(side, plane)
    low, high = ends(side)
    for a in range(middle - wide - 1, middle + wide + 2):
        edge = abs(a - middle) == wide + 1
        for h in (1, 2, 3):
            put(a, y + h, 0, "wall" if edge else "air")
            put(a, y + h, -1, "wall" if edge else "glass_pane" if h > 1 else "wall")
            put(a, y + h, -2, "white_terracotta" if edge else "air")
        if not edge:
            put(a, y + 1, 0, slab("trim"))
    for i in range(wide + 2):
        for out in (1, 0, -1, -2):
            for a, facing in ((middle - wide - 1 + i, high), (middle + wide + 1 - i, low)):
                put(a, y + 4 + i, out, slab("roof") if i == wide + 1 else stairs("roof", facing))
                if out < 1 and i:
                    for h in range(4, 4 + i):
                        put(a, y + h, out, "trim" if h == 4 and out == 0 else "wall")


mansard(3, 11, 18, 44, 22, "white_terracotta")
mansard(37, 11, 52, 44, 22, "light_blue_terracotta")
for side, plane in (("west", 3), ("east", 52)):
    for a, b in BAYS:
        dormer(side, plane, (a + b) // 2, 22)
    dormer(side, plane, 14, 22, 0)
for x in (8, 13, 42, 47):
    dormer("north", 11, x, 22)
for side, plane in (("east", 18), ("west", 37)):
    dormer(side, plane, 39, 22)

for cx, cz in (W_TOWER, E_TOWER):                                    # The towers' top rooms and domes
    for x in range(0, 56):
        for z in range(36, 51):
            far = math.hypot(x - cx, z - cz)
            if far <= 6.25:
                d.set(x, 22, z, "floor" if far <= 4.3 else "trim")
                for y in range(23, 29):
                    d.blocks.pop((x, y, z), None)
            if 4.3 < far <= 5.3:
                angle = math.degrees(math.atan2(z - cz, x - cx)) % 45
                d.box(x, 23, z, x, 26, z, "accent" if abs(angle - 22.5) > 9 else "glass_pane")
                d.set(x, 23, z, "accent")
            if 5.3 < far <= 6.3:
                d.set(x, 23, z, "trim_wall")
                d.set(x, 27, z, slab("trim", top=True))
    d.cylinder(cx, 27, cz, 5.3, 27, "trim")
    d.dome(cx, 28, cz, 5.3, "roof", height=7)
    d.dome(cx, 28, cz, 4.3, "white_terracotta", height=6)
    for x, z in ((cx - 0.5, cz + 5.5), (cx + 0.5, cz + 5.5), (cx - 5.5, cz - 0.5), (cx - 5.5, cz + 0.5), (cx + 5.5, cz - 0.5), (cx + 5.5, cz + 0.5)):
        x, z = int(x), int(z)                                       # Round eyes in the dome
        for y in (29, 30):
            d.set(x, y, z, "glass_pane")
    for x, z in ((cx, cz + 5.5), (cx - 5.5, cz), (cx + 5.5, cz)):
        wide = abs(z - cz) > 1
        for e in (-1.5, -0.5, 0.5, 1.5):
            at = (int(x + e), int(z)) if wide else (int(x), int(z + e))
            for y in (28, 31) if abs(e) < 1 else (28, 29, 30):
                d.set(at[0], y, at[1], "trim")
    d.cylinder(cx, 35, cz, 1.6, 35, "trim")
    d.cylinder(cx, 36, cz, 0.8, 37, "trim_wall")
    d.cylinder(cx, 38, cz, 1.2, 38, slab("roof"))
    for y in (39, 40, 41):
        d.set(7 if cx < 20 else 48, y, 43, "waxed_lightning_rod[facing=up]")

# The way through from the attics to the towers
for a, b in ((7, 9), (46, 48)):
    d.clear(a, 23, 37, b, 25, 42)
    d.box(a - 1, 23, 38, a - 1, 26, 40, "white_terracotta")
    d.box(b + 1, 23, 38, b + 1, 26, 40, "white_terracotta")
    d.box(a - 1, 26, 38, b + 1, 26, 40, "roof")

# ---- The deck between the wings, with the glass dome

d.box(19, 22, 11, 36, 22, 34, "flat_roof")
for z in (11, 34):
    for x in range(19, 37):
        d.set(x, 22, z, "trim")
        d.set(x, 23, z, "wall" if z == 34 else "trim_wall")
        if z == 34:
            d.set(x, 24, z, "trim")


def glazing(x, y, z):
    """Eight thin ribs and two hoops; the coloured panes lie at the foot and round the crown."""
    dx, dz = abs(x - CX), abs(z - CZ)
    if y in (25, 29) or dx < 0.6 or dz < 0.1 or abs(dx - dz) < 0.6 or math.hypot(dx, dz) < 1.6:
        return "trim"
    return "light_blue_stained_glass" if y == 26 else "yellow_stained_glass" if y == 30 else "glass"


for x in range(19, 37):
    for z in range(15, 32):
        far = math.hypot(x - CX, z - CZ)
        if far <= 6.6:
            d.blocks.pop((x, 22, z), None)
        elif far <= 7.7:
            d.set(x, 22, z, "trim")
            d.box(x, 23, z, x, 24, z, "trim")
d.dome(CX, 25, CZ, 7.3, glazing, height=7)
d.cylinder(CX, 32, CZ, 1.5, 33, "trim")
d.cylinder(CX, 34, CZ, 0.8, 35, "trim")
d.set(27, 36, 23, "waxed_lightning_rod[facing=up]")
d.set(28, 36, 23, "waxed_lightning_rod[facing=up]")

# The front between the wings: a steep roof with three windows, and above it HOTEL on a steel frame
d.box(19, 23, 31, 36, 26, 33, "roof")
d.box(19, 23, 31, 36, 25, 31, "wall")
d.box(19, 23, 34, 36, 23, 34, stairs("roof", "north"))
d.box(19, 25, 33, 36, 25, 33, stairs("roof", "north"))
d.box(19, 26, 31, 36, 26, 33, "air")
d.box(19, 26, 31, 36, 26, 32, "trim")
d.box(19, 24, 34, 36, 24, 34, "air")
for middle, wide in ((21, 1), (27, 2), (34, 1)):
    last = middle + wide + (middle == 27)
    for x in range(middle - wide, last + 1):
        edge = x in (middle - wide, last)
        d.box(x, 23, 34, x, 25, 34, "trim" if edge else "wall")
        if not edge:
            d.box(x, 24, 34, x, 25, 34, "black_stained_glass")
            d.set(x, 23, 35, slab("trim", top=True))
        d.set(x, 26, 34, "trim")
        d.set(x, 27, 34, slab("trim") if edge or wide == 1 else "trim")
        d.set(x, 26, 33, "roof")
LETTERS = {"H": ("#.#", "#.#", "###", "#.#", "#.#"), "O": ("###", "#.#", "#.#", "#.#", "###"), "T": ("###", ".#.", ".#.", ".#.", ".#."),
           "E": ("###", "#..", "##.", "#..", "###"), "L": ("#..", "#..", "#..", "#..", "###")}
for x in range(18, 37):
    for y in (30, 36):
        d.set(x, y, 32, BARS)
    if x % 4 == 1:
        d.box(x, 27, 32, x, 36, 32, BARS)
        d.box(x, 27, 31, x, 30, 31, BARS)
for n, letter in enumerate("HOTEL"):
    for row, dots in enumerate(LETTERS[letter]):
        for i, dot in enumerate(dots):
            if dot == "#":
                d.set(18 + n * 4 + i, 35 - row, 33, "yellow_concrete")

# Chimneys
for x1, z1 in ((4, 17), (4, 31), (15, 13), (15, 33), (50, 17), (50, 31), (39, 13), (39, 33)):
    d.box(x1, 24, z1, x1 + 1, 30, z1 + 2, "wall")
    d.box(x1, 31, z1, x1 + 1, 31, z1 + 2, "trim")
    for z in (z1, z1 + 2):
        d.box(x1, 32, z, x1 + 1, 32, z, "trim_wall")

# ------------------------------------------------------------------------------------------------ Inside: walls and floors

ARCADE = (16, 20, 24, 28, 32)
for x in (17, 38):                                                  # Between the lobby and the wings
    d.box(x, 1, 13, x, 21, 33, CREAM)
    for floor in FLOORS[1:4]:
        for a, b in ((13, 15), (17, 19), (21, 23), (25, 27), (29, 31)):
            d.clear(x, floor + 1, a, x, floor + 3, b)
            d.set(x, floor + 3, a, stairs("smooth_quartz", "north", top=True))
            d.set(x, floor + 3, b, stairs("smooth_quartz", "south", top=True))
d.box(18, 1, 33, 37, 21, 33, CREAM)
for a, b in ((20, 23), (25, 30), (32, 35)):
    for floor, high in ((7, 11), (12, 16), (17, 20)):
        d.box(a, floor + 1, 33, b, high, 33, "glass_pane")
for a, b in ((20, 22), (33, 35)):
    d.box(a, 2, 33, b, 5, 33, "glass_pane")
d.box(18, 1, 12, 37, 21, 12, CREAM)

VOID = (21, 17, 34, 29)
for floor in FLOORS[1:4]:
    d.clear(VOID[0], floor, VOID[1], VOID[2], floor, VOID[3])
    d.walls(VOID[0] - 1, floor, VOID[1] - 1, VOID[2] + 1, floor, VOID[3] + 1, "trim")
    d.walls(VOID[0] - 1, floor + 1, VOID[1] - 1, VOID[2] + 1, floor + 1, VOID[3] + 1, "waxed_copper_bars")
d.clear(41, 7, 26, 50, 7, 43)                                       # The ballroom is two storeys high
for x, z in ROOM:
    if x > 40 and z > 25:
        d.blocks.pop((x, 7, z), None)

for x, x2, way in ((14, 13, -1), (41, 42, 1)):
    for floor in FLOORS[1:4]:
        if x == 41 and floor == 7:
            d.box(x, 8, 13, x, 11, 25, CREAM)
            continue
        d.box(x, floor + 1, 12, x, floor + 4, 43, CREAM)
    d.box(x, 1, 13, x, 6, 18, CREAM)
    last = 4 if way < 0 else 51
    for z in (18, 25, 32, 39):
        for floor in FLOORS[1:4]:
            if way > 0 and floor == 7 and z > 25:
                continue
            d.box(x, floor + 1, z, last, floor + 4, z, "white_terracotta")
    d.box(x2, 1, 18, last, 6, 18, CREAM)
    d.box(5 if way < 0 else 39, 1, 25, 16 if way < 0 else 50, 6, 25, CREAM)
    dogleg(x2, way, 13, FLOORS)
    for floor in FLOORS[:4]:
        d.clear(x, floor + 1, 15, x, floor + 3, 16)
d.box(39, 8, 41, 40, 8, 41, BARS)


# ---- The lobby

def marble(x, z):
    """A compass rose, with a border that runs round the room."""
    dx, dz = abs(x - CX), abs(z - 27)
    far = math.hypot(dx, dz)
    if x in (18, 37) or z in (13, 32):
        return BLACK
    if far < 5.2 and z > 23:
        if 4.2 < far:
            return "green_terracotta"
        return "yellow_terracotta" if min(dx, dz) < 0.6 else BLACK if abs(dx - dz) < 0.6 else MARBLE
    return MARBLE if (x // 2 + z // 2) % 2 else "light_gray_terracotta"


d.box(18, 0, 13, 37, 0, 32, lambda x, _, z: marble(x, z))
d.box(17, 0, 13, 17, 0, 32, MARBLE)
d.box(38, 0, 13, 38, 0, 32, MARBLE)


def column(x, z, low, high):
    d.box(x, low, z, x, high, z, "quartz_pillar[axis=y]")
    d.set(x, low, z, BRASS)
    d.set(x, high, z, "chiseled_quartz_block")


for low, high in ((1, 6), (8, 11), (13, 16), (18, 21)):
    for x, z in ((20, 16), (20, 21), (20, 25), (20, 30), (35, 16), (35, 21), (35, 25), (35, 30), (25, 30), (30, 30), (25, 16), (30, 16)):
        column(x, z, low, high)
for x in range(20, 36):                                             # An architrave below the dome
    for z in (16, 30):
        d.set(x, 21, z, "chiseled_quartz_block" if x % 5 == 0 else MARBLE)
for z in range(16, 31):
    for x in (20, 35):
        d.set(x, 21, z, "chiseled_quartz_block" if z % 5 == 0 else MARBLE)

# The great stair: up to a landing, then left and right
RED = "red_wool"
for i in range(4):
    z = 24 - i
    for x in range(23 if i == 0 else 24, 33 if i == 0 else 32):
        d.set(x, 1 + i, z, stairs(RED if 25 < x < 30 else "smooth_quartz", "north"))
        d.box(x, 0, z, x, i, z, MARBLE)
d.box(24, 4, 17, 31, 4, 20, lambda x, _, z: RED if 25 < x < 30 or z in (18,) else MARBLE)
for side, x0, way in (("west", 23, -1), ("east", 32, 1)):
    for i in range(3):
        for z in (17, 18, 19):
            d.set(x0 + way * i, 5 + i, z, stairs(RED if z == 18 else "smooth_quartz", side))
            d.set(x0 + way * i, 4 + i, z, stairs("smooth_quartz", opposite(side), top=True))
        d.set(x0 + way * i, 5 + i, 20, MARBLE)                       # Balustrade
        d.set(x0 + way * i, 6 + i, 20, "waxed_copper_bars")
        d.set(x0 + way * i, 5 + i, 16, MARBLE) if i < 2 else None
        d.set(x0 + way * i, 6 + i, 16, "waxed_copper_bars")
    d.clear(x0 + way * 3, 8, 17, x0 + way * 3, 8, 19)
for x in (24, 31):
    for i in range(3):
        d.box(x, 2 + i, 23 - i, x, 2 + i, 23 - i, MARBLE)
        d.set(x, 3 + i, 23 - i, "waxed_copper_bars")
    d.set(x, 5, 20, MARBLE)
    d.set(x, 6, 20, "waxed_copper_bars")
    d.set(x, 1, 25, BRASS)
    d.set(x, 2, 25, LAMP)
    d.set(x, 3, 25, "light_weighted_pressure_plate[power=0]")
    d.set(x, 2, 23, BRASS)
    d.set(x, 3, 23, "waxed_copper_bars")
d.box(25, 5, 17, 30, 5, 17, stairs("wood", "north"))
d.box(27, 5, 17, 28, 5, 17, BRASS)
d.set(27, 6, 17, "waxed_copper_golem_statue[facing=south]")
d.set(28, 6, 17, "waxed_copper_golem_statue[facing=south]")
d.set(24, 5, 17, "potted_fern")
d.set(31, 5, 17, "potted_fern")
d.box(24, 1, 20, 31, 3, 20, MARBLE)                                 # Telephone boxes under the landing
for x in (24, 26, 28, 30):
    d.box(x, 1, 17, x, 3, 19, "wood")
    d.box(x + 1, 3, 17, x + 1, 3, 17, "wood")
    if x < 30:
        d.set(x + 1, 1, 19, stairs("wood", "south"))
        d.set(x + 1, 2, 19, "tripwire_hook[attached=false,facing=north]")
        d.door(x + 1, 1, 17, "south", open=x == 26)
d.box(31, 1, 17, 31, 3, 19, "wood")

# Upstairs, flights climb along the north wall, to both sides of the window
for floor in (7, 12):
    for x0, way, side in ((25, -1, "west"), (30, 1, "east")):
        d.clear(x0 + way, floor + 5, 13, x0 + way * 4, floor + 5, 14)
        for i in range(5):
            x = x0 + way * i
            d.set(x, floor + 1 + i, 13, stairs("smooth_quartz", side))
            d.set(x, floor + 1 + i, 14, stairs(RED, side))
            if i:
                for z in (13, 14):
                    d.set(x, floor + i, z, stairs("smooth_quartz", opposite(side), top=True))
        for i in range(1, 5):
            d.set(x0 + way * i, floor + 6, 15, "waxed_copper_bars")
        d.box(x0 + way, floor + 6, 13, x0 + way, floor + 6, 14, "waxed_copper_bars")


def sunset(x, y):
    """The great window: a sun going down into the sea."""
    dx = abs(x - 27.5)
    if y < 12:
        return ("blue", "light_blue", "cyan", "blue")[(x + y * 2) % 4]
    if math.hypot(dx, (y - 12) * 0.9) < 3.1:
        return "yellow" if math.hypot(dx, y - 12) < 2.2 else "orange"
    ray = math.degrees(math.atan2(y - 12, dx))
    return ("red", "orange", "pink", "magenta")[int(ray // 15) % 2 + (2 if y > 17 else 0)]


for x in range(24, 32):
    for y in range(9, 21):
        d.set(x, y, 11, "trim" if y in (12, 17) else "air")
        d.set(x, y, 12, MARBLE if y in (12, 17) else sunset(x, y) + "_stained_glass_pane")
for x in (23, 32):
    d.box(x, 9, 11, x, 20, 11, "accent")
    d.box(x, 9, 10, x, 20, 10, "trim")
d.box(23, 21, 10, 32, 21, 10, "trim")
for x, side in ((24, "west"), (31, "east")):
    d.set(x, 20, 11, stairs("trim", side, top=True))
for floor in (7, 12, 17):
    for x in (19, 34):
        window("north", 11, x, x + 2, floor + 2, floor + 3, hood=False)

# Two birdcage lifts. One waits downstairs; the other never arrived
for x0, x1 in ((21, 23), (32, 34)):
    d.walls(x0, 1, 22, x1, 21, 24, "waxed_exposed_copper_bars")
    for x in (x0, x1):
        for z in (22, 24):
            d.box(x, 1, z, x, 21, z, "waxed_exposed_copper_bars")
    for floor in (7, 12, 17):
        d.walls(x0, floor, 22, x1, floor, 24, BRASS)
    d.box(x0, 22, 22, x1, 22, 24, "trim")
    mid = x0 + 1
    d.clear(mid, 1, 24, mid, 3, 24)
d.box(22, 5, 23, 22, 21, 23, "waxed_copper_chain[axis=y]")
d.box(21, 4, 22, 23, 4, 24, BRASS)
d.set(22, 0, 23, "red_wool")
d.box(34, 1, 23, 34, 21, 23, BRASS)
d.box(33, 1, 23, 33, 18, 23, "ladder[facing=west]")
d.box(33, 19, 23, 33, 21, 23, "waxed_copper_chain[axis=y]")
d.walls(32, 13, 22, 34, 13, 24, BRASS)
d.walls(32, 17, 22, 34, 17, 24, BRASS)
for z in (22, 24):
    d.box(32, 14, z, 33, 16, z, "wood")
d.clear(32, 14, 23, 32, 16, 23)
for x in (32, 33, 34):
    for z in (22, 24):
        d.box(x, 18, z, x, 21, z, "air")
        d.blocks.pop((x, 18, z), None)
for y in range(18, 22):
    for x, z in ((32, 22), (33, 22), (34, 22), (32, 24), (33, 24), (34, 24), (32, 23)):
        d.blocks.pop((x, y, z), None)
d.loot(32, 18, 22, "treasure", "south")
d.set(34, 18, 22, case("brown"))
d.clear(35, 18, 23, 35, 18, 23)

# The chandelier
d.box(27, 21, 23, 28, 31, 23, "waxed_copper_chain[axis=y]")
for radius, y in ((1.3, 20), (3.6, 18), (2.3, 16), (1, 15)):
    for x in range(22, 34):
        for z in range(18, 29):
            far = math.hypot(x - CX, z - CZ)
            if radius - 0.85 < far <= radius + 0.1:
                d.set(x, y, z, "waxed_copper_grate" if y != 18 else BRASS)
                if y == 18:
                    d.set(x, y + 1, z, candles("white", 1 + (x + z) % 4))
                elif y == 16:
                    d.set(x, y - 1, z, "glass_pane" if (x + z) % 2 else "yellow_stained_glass_pane")
d.box(27, 14, 23, 28, 20, 23, LAMP)
d.box(24, 18, 23, 31, 18, 23, BRASS)
d.box(27, 18, 20, 28, 18, 26, BRASS)
d.box(27, 13, 23, 28, 13, 23, "waxed_copper_grate")

# Reception: the desk, the keys on their hooks, the pigeonholes
d.box(21, 1, 26, 21, 1, 31, "wood")
d.box(21, 2, 26, 21, 2, 31, slab("smooth_quartz"))
d.box(18, 1, 26, 20, 1, 26, "wood")
d.box(19, 2, 26, 20, 2, 26, slab("smooth_quartz"))
d.clear(18, 1, 26, 18, 2, 26)
d.box(17, 1, 27, 17, 5, 31, "wood")
for z in range(27, 32):
    for y in (2, 3, 4):
        if (y, z) not in ((3, 28), (2, 31), (4, 30)):               # Three keys were never handed back
            d.set(18, y, z, "tripwire_hook[attached=false,facing=east]")
d.set(21, 2, 28, "lectern[facing=west,has_book=true]")
d.set(21, 2, 31, "bell[attachment=floor,facing=east]")
d.set(19, 1, 32, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]")
d.set(19, 2, 32, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
d.loot(18, 1, 32, "office", "east")
# A fire, sofas and newspapers on the other side
d.box(37, 1, 27, 37, 5, 31, "polished_blackstone_bricks")
d.box(37, 1, 28, 37, 2, 30, "air")
d.set(37, 1, 29, "campfire[facing=west,lit=false,signal_fire=false]")
for z, thing in ((28, candles("white", 3)), (29, "potted_blue_orchid"), (30, candles("white", 2))):
    d.set(36, 4, z, thing)
    d.set(36, 3, z, slab("smooth_quartz", top=True))
d.box(33, 1, 28, 36, 1, 30, "green_carpet")
for x, z, side in ((34, 32, "north"), (35, 32, "north"), (33, 32, "north"), (34, 26, "south"), (35, 26, "south"), (33, 26, "south")):
    seat(x, 1, z, side, "green_wool")
d.set(33, 1, 29, slab("wood", top=True))
d.set(33, 2, 29, "white_carpet")
# A mountain of luggage, waiting for a coach that did not come
PILE = ["brown", "black", "red", "blue", "gray", "green", "brown", "orange", "cyan", "white", "brown", "purple"]
for x in range(23, 27):
    for z in range(27, 32):
        high = 4 - abs(x - 24) - abs(z - 30)
        for y in range(1, high + 1):
            d.set(x, y, z, "barrel[facing=up]" if (x * 3 + y * 5 + z) % 7 == 0 else case(PILE[(x * 5 + y * 3 + z * 7) % 12], ("up", "north", "east")[(x + y + z) % 3]))
d.set(26, 1, 30, case("yellow"))
d.set(26, 1, 28, "red_wool")
d.loot(24, 1, 27, "home", "north")
lamps(7, (19, 14), (36, 14), (19, 19), (36, 19), (28, 14), (27, 14), (19, 28), (36, 28), (23, 31), (32, 31))
for floor in (12, 17, 22):
    lamps(floor, (19, 18), (36, 18), (19, 28), (36, 28), (24, 31), (31, 31))
for floor, colour in ((7, "red"), (12, "blue"), (17, "green")):      # Runners in the colour of the storey
    d.box(18, floor + 1, 15, 18, floor + 1, 32, colour + "_carpet")
    d.box(37, floor + 1, 15, 37, floor + 1, 32, colour + "_carpet")
    d.box(19, floor + 1, 32, 36, floor + 1, 32, colour + "_carpet")
    for x in (24, 31):
        d.set(x, floor + 1, 31, "potted_fern")
    for x in (26, 28):
        seat(x, floor + 1, 32, "north", colour + "_wool")
        seat(x + 1, floor + 1, 32, "north", colour + "_wool")

# The front door, under its canopy
d.box(25, 1, 33, 30, 5, 34, "air")
d.box(25, 1, 33, 30, 4, 33, "glass_pane")
d.box(25, 5, 33, 30, 5, 33, "wood")
for x, hinge in ((26, "left"), (27, "right"), (28, "left"), (29, "right")):
    d.door(x, 1, 33, "north", hinge=hinge, open=x == 28)
    d.set(x, 0, 33, MARBLE)
d.box(25, 0, 34, 30, 0, 34, MARBLE)
d.box(24, 1, 34, 24, 6, 34, "trim")
d.box(31, 1, 34, 31, 6, 34, "trim")
d.set(25, 5, 34, stairs("trim", "west", top=True))
d.set(30, 5, 34, stairs("trim", "east", top=True))
d.box(26, 1, 31, 29, 1, 32, "red_carpet")
d.box(22, 7, 35, 33, 7, 42, "trim")
for x in range(21, 35):
    d.set(x, 7, 42, stairs("trim", "north", top=True))
for z in range(36, 43):
    d.set(21, 7, z, stairs("trim", "east", top=True))
    d.set(34, 7, z, stairs("trim", "west", top=True))
for x in range(22, 34):
    d.set(x, 8, 41, "trim_wall")
    d.set(x, 6, 41, "accent")
for z in range(35, 42):
    d.set(22, 8, z, "trim_wall")
    d.set(33, 8, z, "trim_wall")
    d.set(22, 6, z, "accent")
    d.set(33, 6, z, "accent")
for x in (22, 25, 30, 33):
    d.box(x, 1, 41, x, 5, 41, "trim")
    d.set(x, 1, 41, "foundation")
    d.set(x, 9, 41, LAMP)
for x in (22, 33):
    d.box(x, 1, 36, x, 5, 36, "trim")
lamps(6, (25, 38), (30, 38))
d.box(24, 7, 36, 31, 7, 39, "trim")
for x, open in ((27, False), (28, True)):                            # Out onto the canopy
    for y in (8, 9, 10):
        d.blocks.pop((x, y, 34), None)
    d.door(x, 8, 33, "north", hinge="left" if x == 27 else "right", open=open)
    d.set(x, 8, 32, "red_carpet")
for x, z, side in ((24, 37, "south"), (31, 37, "south"), (24, 39, "east"), (31, 39, "west")):
    seat(x, 8, z, side)
d.box(23, 8, 35, 23, 8, 35, "potted_flowering_azalea_bush")
d.box(32, 8, 35, 32, 8, 35, "potted_flowering_azalea_bush")

# ------------------------------------------------------------------------------------------------ Bedrooms

class Room:
    """A hotel room drawn as if it lay in the west wing: u runs from its window (0) to the corridor (8), v from north (0)
    to south (5), h is the height above the floor. The same drawing can be mirrored for the other wing or the other side."""

    def __init__(self, number, floor, z, east=False, flip=False):
        self.floor, self.z, self.east, self.flip = floor, z, east, flip
        self.number = number

    def at(self, u, v):
        return 50 - u if self.east else 5 + u, self.z + (5 - v if self.flip else v)

    def set(self, u, h, v, block):
        if block is not None and block != "air":
            block = mirrored(block, "x") if self.east else block
            block = mirrored(block, "z") if self.flip else block
        x, z = self.at(u, v)
        if block == "air":
            d.blocks.pop((x, self.floor + h, z), None)
        else:
            d.set(x, self.floor + h, z, block)

    def box(self, u1, h1, v1, u2, h2, v2, block):
        for u in range(u1, u2 + 1):
            for h in range(h1, h2 + 1):
                for v in range(v1, v2 + 1):
                    self.set(u, h, v, block(u, h, v) if callable(block) else block)

    def seat(self, u, v, facing, material="wood"):
        self.set(u, 1, v, stairs(material, opposite(facing)))

    def bed(self, u, v, facing="south", colour="white"):
        dx, dz = SIDES[facing]
        self.set(u, 1, v, f"{colour}_bed[facing={facing},part=foot]")
        self.set(u + dx, 1, v + dz, f"{colour}_bed[facing={facing},part=head]")

    def table(self, u, v, top="white_carpet", leg="wood_fence"):
        self.set(u, 1, v, leg)
        self.set(u, 2, v, top)

    def loot(self, u, v, table, facing):
        self.set(u, 1, v, f"loot:{table}[facing={facing}]")

    def shell(self, paper, carpet=None, curtains="red", second=None):
        """Wallpaper, bathroom, curtains, a lamp and a carpet. What is left to draw is what the guest did."""
        for v in range(6):
            for h in range(1, 5):
                x, z = self.at(-1, v)
                if d.get(x, self.floor + h, z) == CREAM:
                    self.set(-1, h, v, paper)
                self.set(5, h, v, paper) if v > 1 else None
        for u in range(5, 9):
            self.box(u, 1, 2, u, 4, 2, paper)
        for v in (-1, 6):                                           # The party walls take the colour of the last room
            for u in range(0, 5):
                for h in range(1, 5):
                    self.set(u, h, v, (second or paper) if h > 1 else "wood")
        if self.floor > 7:                                          # Below the first floor people would see it from the tables
            self.box(6, 0, 3, 8, 0, 5, lambda u, h, v: "white_concrete" if (u + v) % 2 else "light_blue_terracotta")
        self.set(7, 1, 2, "wood_door[facing=south,half=lower,hinge=left,open=false]")
        self.set(7, 2, 2, "wood_door[facing=south,half=upper,hinge=left,open=false]")
        self.set(6, 1, 5, "smooth_quartz_stairs[facing=west,half=bottom]")
        self.set(7, 1, 5, "smooth_quartz_stairs[facing=east,half=bottom]")
        self.set(6, 2, 4, "tripwire_hook[attached=false,facing=east]")
        self.set(8, 1, 5, "quartz_stairs[facing=south,half=bottom]")
        self.set(8, 1, 3, "water_cauldron[level=1]")
        self.set(7, 4, 4, LAMP)
        self.set(2, 4, 2, LAMP)
        self.set(9, 1, 1, "wood_door[facing=west,half=lower,hinge=left,open=false]")
        self.set(9, 2, 1, "wood_door[facing=west,half=upper,hinge=left,open=false]")
        if curtains:
            for v in (0, 5):
                self.set(0, 3, v, f"{curtains}_wall_banner[facing=east]")
        if carpet:
            self.box(1, 1, 1, 3, 1, 3, carpet + "_carpet")

    def bare(self, u1, v1, u2, v2):
        """Takes the carpet up."""
        self.box(u1, 1, v1, u2, 1, v2, "air")


def lost(room):
    """1st floor, first door: the housekeeper's store, with a trolley that never went out."""
    room.shell("white_terracotta", None, None)
    room.box(0, 1, 0, 4, 1, 0, lambda u, h, v: "barrel[facing=south]" if u % 2 else "white_wool")
    room.box(0, 2, 0, 4, 2, 0, lambda u, h, v: ("white_wool", "light_blue_wool", "white_wool", "pink_wool", "white_wool")[u])
    room.box(0, 3, 0, 4, 3, 0, "wood_slab[type=bottom]")
    room.box(0, 4, 0, 3, 4, 0, lambda u, h, v: "white_carpet")
    room.set(2, 1, 3, "smooth_quartz_slab[type=top]")                # The trolley
    room.set(3, 1, 3, "smooth_quartz_slab[type=top]")
    room.set(2, 2, 3, candles("white", 4))
    room.set(3, 2, 3, "cake[bites=1]")
    room.set(0, 1, 5, "water_cauldron[level=3]")
    room.set(1, 1, 5, "water_cauldron[level=2]")
    room.set(2, 1, 5, "powder_snow_cauldron[level=3]")
    room.seat(4, 5, "west")
    room.loot(0, 3, "warehouse", "east")


def honeymoon(room):
    """Red everywhere, petals, two glasses, one of them hardly touched."""
    room.shell("pink_terracotta", "red", "red", "white_terracotta")
    room.bed(1, 4, "south", "red")
    room.bed(2, 4, "south", "red")
    for u in (0, 3):
        room.table(u, 5, candles("red", 3), "wood")
    for u, v in ((1, 3), (0, 3), (3, 2), (2, 2), (4, 4), (4, 1), (5, 0)):
        room.set(u, 1, v, "pink_petals[facing=north,flower_amount=3]" if (u + v) % 2 else "pink_petals[facing=east,flower_amount=2]")
    room.table(4, 0, "white_carpet")
    room.seat(3, 0, "east", "red_wool")
    room.set(1, 1, 0, "wood")
    room.set(1, 2, 0, "potted_red_tulip")
    room.set(2, 1, 0, "water_cauldron[level=3]")                     # The wine cooler
    room.set(2, 2, 0, None)
    room.set(0, 1, 0, case("white"))
    room.set(0, 1, 1, case("black"))


def fort(room):
    """The children moved the furniture and built a castle of blankets."""
    room.shell("yellow_terracotta", None, "orange", "light_blue_terracotta")
    room.box(0, 1, 3, 3, 3, 5, lambda u, h, v: ("blue_wool", "yellow_wool", "lime_wool", "red_wool")[(u + v + h) % 4] if u in (0, 3) or h == 3 or v == 3 else "air")
    room.set(2, 1, 3, "air")
    room.set(2, 2, 3, "air")
    room.set(1, 1, 5, candles("white", 2))
    room.set(1, 1, 4, "yellow_carpet")
    room.set(2, 1, 4, "white_carpet")
    room.set(2, 1, 5, "red_carpet")
    room.set(0, 4, 5, "red_banner[rotation=8]")
    room.bed(0, 0, "east", "white")
    for u, v, block in ((4, 0, "yellow_wool"), (4, 1, "red_concrete"), (3, 1, "rail[shape=east_west]"), (2, 1, "rail[shape=east_west]"), (1, 1, "rail[shape=east_west]"), (4, 3, "blue_concrete_slab[type=bottom]"),
                        (3, 0, "creeper_head[rotation=9]")):
        room.set(u, 1, v, block)
    room.set(4, 1, 5, case("yellow"))


def musician(room):
    """A cellist who wrote music on whatever there was."""
    room.shell("cyan_terracotta", None, "blue")
    room.bed(0, 4, "south", "blue")
    room.set(4, 1, 5, "jukebox")
    room.set(3, 1, 5, "note_block")
    room.set(4, 2, 5, candles("white", 1))
    room.seat(2, 1, "east")
    room.set(3, 1, 1, "lectern[facing=west,has_book=true]")
    for u, v in ((1, 1), (1, 2), (2, 2), (3, 2), (3, 3), (0, 1), (4, 2)):
        room.set(u, 1, v, "white_carpet")
    room.set(0, 1, 0, "dark_oak_planks")                             # The instrument in its corner
    room.set(0, 2, 0, "dark_oak_fence")
    room.set(0, 3, 0, "dark_oak_button[face=floor,facing=north]")
    room.set(2, 1, 0, "note_block")
    room.set(1, 1, 5, "wood")
    room.set(1, 2, 5, "potted_dead_bush")
    room.set(4, 1, 0, case("black", "south"))


def writer(room):
    """The ending did not come. Nor did the cleaners, after a while."""
    room.shell("green_terracotta", None, "green", "brown_terracotta")
    room.box(0, 1, 1, 0, 1, 2, "wood_stairs[facing=east,half=top]")
    room.set(0, 2, 1, "white_candle[candles=1,lit=false]")
    room.set(0, 2, 2, "white_carpet")
    room.seat(1, 2, "west")
    for u, v, high in ((0, 0, 3), (1, 0, 2), (0, 3, 2), (2, 0, 1), (4, 3, 2)):
        room.box(u, 1, v, u, high, v, "bookshelf")
    for u, v in ((1, 1), (2, 1), (2, 2), (3, 2), (3, 1), (1, 3), (3, 3), (4, 2), (4, 1), (5, 0), (6, 1)):
        room.set(u, 1, v, "white_carpet")
    room.bed(2, 4, "south", "brown")
    for u, v, colour in ((1, 5, "green"), (1, 4, "brown"), (3, 5, "green"), (3, 4, "green"), (4, 5, "brown")):
        room.set(u, 1, v, candles(colour, 1 + (u + v) % 4))          # Bottles
    room.set(3, 1, 0, "composter[level=8]")
    room.loot(4, 0, "books", "south")


def botanist(room):
    """Everything that would hold earth is planted, the bath too."""
    room.shell("lime_terracotta", None, "green", "white_terracotta")
    plants = ("potted_fern", "potted_bamboo", "potted_azalea_bush", "potted_cactus", "potted_flowering_azalea_bush", "potted_blue_orchid", "potted_lily_of_the_valley")
    for i, (u, v) in enumerate(((0, 1), (0, 4), (4, 5), (4, 0), (3, 0), (1, 5))):
        room.set(u, 1, v, "wood" if i % 2 else "barrel[facing=up]")
        room.set(u, 2, v, plants[i])
    for u in (1, 2):
        room.set(u, 1, 0, "moss_block")
        room.set(u, 2, 0, "large_fern[half=lower]" if u == 1 else "azalea")
        if u == 1:
            room.set(u, 3, 0, "large_fern[half=upper]")
    room.box(0, 1, 5, 0, 1, 5, "podzol")
    room.box(0, 2, 5, 0, 4, 5, "bamboo[age=1,leaves=small,stage=0]")
    room.bed(2, 4, "south", "lime")
    room.set(3, 1, 5, "crafting_table")
    room.set(3, 2, 5, "potted_red_mushroom")
    room.set(2, 1, 2, "moss_carpet")
    room.set(3, 1, 2, "moss_carpet")
    room.set(3, 1, 3, "leaf_litter[facing=north,segment_amount=3]")
    room.set(6, 1, 5, "grass_block")
    room.set(7, 1, 5, "grass_block")
    room.set(6, 2, 5, "sunflower[half=lower]")
    room.set(6, 3, 5, "sunflower[half=upper]")
    room.set(7, 2, 5, "poppy")
    room.set(6, 1, 4, "moss_carpet")
    room.set(0, 3, 1, None)


def renovation(room):
    """The painters had stopped for lunch."""
    room.shell("white_terracotta", None, None, "orange_terracotta")
    room.box(-1, 1, 3, -1, 2, 5, lambda u, h, v: "orange_terracotta" if d.get(*((room.at(u, v)[0], room.floor + h, room.at(u, v)[1]))) == "white_terracotta" else None)
    room.box(1, 1, 4, 1, 3, 4, "scaffolding[bottom=false,distance=0]")
    room.box(2, 1, 4, 2, 3, 4, "scaffolding[bottom=false,distance=0]")
    for u, v, block in ((3, 3, "cauldron"), (4, 4, "water_cauldron[level=2]"), (4, 5, "orange_terracotta"), (0, 0, "crafting_table"), (4, 0, "white_terracotta"), (4, 1, "wood_slab[type=bottom]"),
                        (1, 1, "wood_slab[type=bottom]"), (2, 1, "wood_slab[type=bottom]"), (3, 1, "wood_slab[type=bottom]"), (1, 0, "barrel[facing=up]")):
        room.set(u, 1, v, block)
    room.set(4, 2, 0, "orange_terracotta")
    room.set(2, 2, 1, "cake[bites=3]")
    room.set(0, 2, 0, "stonecutter[facing=south]")
    for u, v in ((1, 2), (2, 2), (3, 2), (0, 3), (2, 3)):
        room.set(u, 1, v, "white_carpet")                            # Dust sheets
    room.loot(0, 5, "tools", "east")


def barricade(room):
    """Somebody held this room for a long time, and left by the window."""
    room.shell("gray_terracotta", None, None, "brown_terracotta")
    room.box(6, 1, 0, 7, 1, 0, "wood")
    room.box(6, 1, 1, 6, 2, 1, "barrel[facing=up]")
    room.set(6, 2, 0, "wood_stairs[facing=west,half=bottom]")
    room.set(6, 1, 1, "air")
    room.set(6, 2, 1, "air")
    for v in (1, 4):
        room.set(-1, 3, v, None)
    room.box(0, 1, 0, 0, 3, 0, "barrel[facing=east]")
    room.set(1, 1, 0, "barrel[facing=south]")
    room.set(2, 1, 0, "barrel[facing=south]")
    room.set(1, 2, 0, candles("white", 2))
    room.bed(1, 5, "west", "gray")
    room.set(3, 1, 5, "brown_wool")
    room.set(2, 1, 3, "campfire[facing=north,lit=false,signal_fire=false]")
    room.set(3, 1, 3, "cauldron")
    room.set(4, 1, 5, "cobblestone")
    room.set(4, 1, 4, "wood_stairs[facing=east,half=bottom]")
    for h in (2, 3):                                                 # One mark for every day
        for u in (2, 3, 4):
            room.set(u, h, 5, "polished_blackstone_button[face=wall,facing=north]")
    room.loot(3, 0, "armory", "south")


def birds(room):
    """A telescope at the window and a map of nests."""
    room.shell("light_blue_terracotta", "brown", "white", "cyan_terracotta")
    room.set(0, 1, 2, "wood_fence")
    room.set(0, 2, 2, "waxed_lightning_rod[facing=west]")
    room.seat(1, 2, "west")
    room.bed(3, 4, "south", "cyan")
    room.set(0, 1, 5, "wood_fence")                                  # A perch, a cage
    room.set(0, 2, 5, "hay_block")
    room.box(0, 1, 0, 0, 2, 0, "waxed_copper_bars")
    room.set(0, 3, 0, "wood_slab[type=bottom]")
    room.set(1, 1, 5, "wood")
    room.set(1, 2, 5, "turtle_egg[eggs=3,hatch=0]")
    room.box(4, 1, 5, 4, 2, 5, "chiseled_bookshelf[facing=west]")
    room.box(1, 1, 0, 2, 1, 0, "cartography_table")
    room.set(1, 2, 0, "white_carpet")
    room.set(2, 2, 0, candles("white", 1))
    room.set(4, 1, 0, case("green"))


def magician(room):
    """Cards, a hat, a cabinet with no back."""
    room.shell("purple_terracotta", "black", "purple", "magenta_terracotta")
    room.bed(1, 4, "south", "purple")
    room.box(3, 1, 5, 4, 3, 5, "wood")
    room.set(3, 1, 5, "wood_door[facing=south,half=lower,hinge=left,open=true]")
    room.set(3, 2, 5, "wood_door[facing=south,half=upper,hinge=left,open=true]")
    room.set(0, 1, 0, "black_wool")
    room.set(0, 2, 0, "black_carpet")
    room.table(2, 0, "red_carpet")
    room.table(1, 0, "white_carpet")
    room.set(3, 1, 0, "enchanting_table")
    room.set(4, 1, 0, "waxed_copper_bars")
    room.set(4, 2, 0, "white_wool")                                  # The dove is still here
    room.set(4, 3, 0, "wood_slab[type=bottom]")
    room.set(0, 1, 5, "ender_chest[facing=east]")
    room.set(0, 2, 5, "skeleton_skull[rotation=12]")
    room.set(0, 1, 3, "red_carpet")


def salesman(room):
    """Twelve kinds of carpet, and nobody left to buy one."""
    room.shell("light_gray_terracotta", None, "gray", "white_terracotta")
    colours = ("red", "orange", "yellow", "lime", "green", "cyan", "light_blue", "blue", "purple", "magenta", "pink", "brown")
    room.box(0, 1, 1, 3, 1, 3, lambda u, h, v: colours[(v - 1) * 4 + u] + "_carpet")
    for i, u in enumerate((0, 1, 2)):
        room.box(u, 1, 0, u, 1 + i % 2, 0, lambda a, h, v: colours[(a * 3 + h * 5) % 12] + "_wool")
    room.set(4, 1, 0, case("brown", "south"))
    room.set(4, 2, 0, case("gray", "south"))
    room.bed(1, 5, "west", "light_gray")
    room.set(3, 1, 5, "loom[facing=north]")
    room.table(4, 5, "white_carpet")
    room.set(3, 1, 0, "barrel[facing=south]")
    room.set(3, 2, 0, candles("yellow", 2))


def sick(room):
    """The hotel's doctor came to this door for three weeks."""
    room.shell("white_terracotta", None, "white", "light_blue_terracotta")
    room.bed(2, 4, "south", "white")
    room.box(1, 1, 3, 1, 3, 5, "white_stained_glass_pane")
    room.set(3, 1, 5, "smooth_quartz")
    room.set(3, 2, 5, "brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=false]")
    room.set(3, 1, 4, POST)
    room.set(3, 2, 4, POST)
    room.set(4, 1, 5, "water_cauldron[level=2]")
    room.seat(4, 3, "west")
    room.set(0, 1, 5, "smooth_quartz")
    room.set(0, 2, 5, "potted_wither_rose")
    room.set(0, 1, 0, "smooth_quartz")
    room.set(0, 2, 0, candles("light_blue", 3))
    room.set(1, 1, 0, "smooth_quartz")
    room.set(1, 2, 0, candles("brown", 4))
    room.set(3, 1, 0, "white_wool")
    room.set(3, 2, 0, "white_carpet")
    room.loot(2, 0, "medical", "south")


def upside_down(room):
    """Nobody ever found out how."""
    room.shell("magenta_terracotta", None, "magenta", "yellow_terracotta")
    room.box(1, 4, 1, 3, 4, 3, "magenta_wool")
    room.set(2, 4, 2, LAMP)
    room.box(1, 4, 4, 2, 4, 5, "red_wool_slab[type=top]")
    room.box(1, 3, 5, 2, 3, 5, "white_wool_slab[type=top]")
    room.box(1, 4, 5, 2, 4, 5, "wood")
    room.set(4, 4, 1, "wood_stairs[facing=east,half=top]")
    room.set(4, 4, 3, "wood_stairs[facing=east,half=top]")
    room.set(4, 4, 2, "wood_fence")
    room.set(4, 3, 2, "wood_trapdoor[facing=north,half=top,open=false]")
    room.set(0, 4, 0, "wood")
    room.set(0, 3, 0, "wood")
    room.set(3, 4, 5, "wood")
    room.set(3, 3, 5, "iron_chain[axis=y]")
    room.set(2, 1, 2, "redstone_lamp")
    room.set(2, 2, 2, "iron_chain[axis=y]")


def explorer(room):
    """A map of the world on the floor, with pins where they had been."""
    room.shell("brown_terracotta", None, "yellow", "white_terracotta")
    land = ("bgbbg", "ggbgg", "bgbbg")
    room.box(0, 1, 1, 4, 1, 3, lambda u, h, v: "light_blue_carpet" if land[v - 1][u] == "b" else ("lime_carpet" if (u + v) % 2 else "yellow_carpet"))
    room.set(1, 1, 2, "red_candle[candles=1,lit=false]")
    room.set(3, 1, 2, "red_candle[candles=1,lit=false]")
    room.bed(1, 5, "west", "yellow")
    room.box(0, 1, 0, 1, 1, 0, "cartography_table")
    room.set(0, 2, 0, "decorated_pot[cracked=false,facing=south]")
    room.set(2, 1, 0, case("brown", "south"))
    room.set(2, 2, 0, case("orange", "south"))
    room.set(4, 1, 5, "bone_block[axis=y]")
    room.set(4, 2, 5, "skeleton_skull[rotation=6]")
    room.set(3, 1, 5, "barrel[facing=north]")
    room.loot(4, 0, "home", "south")


def untouched(room):
    """The bed is made. A case stands packed beside the door. Do not disturb."""
    room.shell("white_terracotta", "blue", "blue", "blue_terracotta")
    room.bed(1, 4, "south", "white")
    room.bed(2, 4, "south", "white")
    for u in (0, 3):
        room.table(u, 5, candles("blue", 1), "wood")
    room.box(1, 1, 0, 3, 1, 0, "wood_stairs[facing=south,half=top]")
    room.set(2, 2, 0, "potted_white_tulip")
    room.seat(2, 1, "north", "blue_wool")
    room.box(4, 1, 4, 4, 3, 5, "wood")
    room.set(8, 1, 0, case("blue"))


HALLS = [(19, True), (26, False), (33, True)]
STORIES = {(7, False): (lost, honeymoon, fort), (12, False): (musician, writer, botanist), (17, False): (renovation, barricade, birds),
           (12, True): (magician, salesman, sick), (17, True): (upside_down, explorer, untouched)}
number = 0
for (floor, east), guests in STORIES.items():
    for (z, flip), guest in zip(HALLS, guests):
        guest(Room(number, floor, z, east, flip))
# The sheets, knotted, out of the barricaded room's window
for y in range(13, 19):
    d.set(2, y, 27, "white_wall_banner[facing=west]") if d.get(3, y, 27) not in (None, "air") and d.get(2, y, 27) is None else None


class Tower(Room):
    """The round room at the end of a wing. u and v run from 0 to 7; the way in is at the north, by the corridor."""

    def at(self, u, v):
        return 51 - u if self.east else 4 + u, 40 + v

    def shell(self, paper, lamp=True):
        for x, z in LINING:
            if z > 38 and (x > 41 if self.east else x < 14):
                for h in range(1, 5):
                    if d.get(x, self.floor + h, z) == CREAM:
                        d.set(x, self.floor + h, z, paper)
        for h, half in ((1, "lower"), (2, "upper")):
            self.set(10, h, 2, f"wood_door[facing=west,half={half},hinge=left,open=false]")
        for u, v in ((3, 3), (4, 3), (3, 4), (4, 4)):
            self.set(u, 4, v, LAMP)
        self.box(6, 1, 0, 7, 3, 0, "wood")                          # A wardrobe


def chess(room):
    """A game broken off in the middle, and nobody has touched the pieces."""
    room.shell("red_terracotta")
    room.box(2, 1, 2, 5, 1, 5, lambda u, h, v: "white_carpet" if (u + v) % 2 else "black_carpet")
    for u, v, piece in ((2, 2, "white_candle[candles=1,lit=false]"), (4, 2, "white_candle[candles=2,lit=false]"), (3, 3, "white_candle[candles=1,lit=false]"),
                        (4, 4, "black_candle[candles=1,lit=false]"), (3, 5, "black_candle[candles=3,lit=false]"), (5, 4, "black_candle[candles=1,lit=false]"), (5, 5, "black_candle[candles=2,lit=false]")):
        room.set(u, 1, v, piece)
    room.seat(3, 1, "south", "red_wool")
    room.seat(4, 1, "south", "red_wool")
    room.seat(3, 6, "north", "red_wool")
    room.seat(4, 6, "north", "red_wool")
    room.bed(8, 3, "east", "red")
    room.set(9, 1, 0, "barrel[facing=south]")
    room.set(9, 2, 0, candles("white", 2))
    room.set(0, 1, 2, "wood")
    room.set(0, 2, 2, "potted_bamboo")
    room.set(7, 1, 5, case("red"))


def painter(room):
    """The same view, eleven times."""
    room.shell("white_terracotta")
    works = ("light_blue_glazed_terracotta", "yellow_glazed_terracotta", "cyan_glazed_terracotta", "orange_glazed_terracotta", "blue_glazed_terracotta")
    for i, (u, v, side) in enumerate(((1, 1, "south"), (2, 6, "north"), (5, 6, "north"), (6, 4, "west"), (0, 4, "east"))):
        room.set(u, 1, v, "wood_fence")
        room.set(u, 2, v, works[i] + f"[facing={side}]")
    room.set(3, 1, 3, "wood_fence")
    room.set(3, 2, 3, "white_wool")
    room.seat(3, 2, "south")
    for u, v, colour in ((4, 3, "red"), (4, 2, "yellow"), (2, 3, "blue"), (4, 5, "orange"), (2, 4, "cyan"), (3, 5, "white")):
        room.set(u, 1, v, f"{colour}_carpet")
    room.set(5, 1, 2, "water_cauldron[level=1]")
    room.bed(8, 3, "east", "yellow")
    room.box(9, 1, 0, 9, 2, 0, lambda u, h, v: works[h] + "[facing=south]")
    room.set(8, 1, 0, "crafting_table")
    room.set(8, 2, 0, candles("orange", 3))


def cats(room):
    """She came for a week and stayed for thirty years. The bowls are full."""
    room.shell("pink_terracotta")
    room.box(2, 1, 2, 5, 1, 5, "purple_carpet")
    room.box(3, 1, 3, 4, 1, 4, "pink_carpet")
    room.seat(3, 1, "south", "purple_wool")
    room.seat(5, 4, "west", "pink_wool")
    room.set(6, 1, 5, "wood")
    room.set(6, 2, 5, "potted_pink_tulip")
    room.set(3, 1, 6, "stripped_birch_log[axis=y]")                  # Something to scratch
    room.set(3, 2, 6, "stripped_birch_log[axis=y]")
    room.set(3, 3, 6, "white_wool_slab[type=bottom]")
    for u, v, block in ((1, 5, "flower_pot"), (1, 4, "flower_pot"), (1, 3, "flower_pot"), (0, 2, "yellow_wool_slab[type=bottom]"), (4, 6, "light_blue_wool_slab[type=bottom]"), (5, 2, "red_wool_slab[type=bottom]")):
        room.set(u, 1, v, block)
    room.box(1, 1, 1, 2, 3, 0, "bookshelf")
    room.bed(8, 3, "east", "pink")
    room.box(9, 1, 0, 9, 3, 0, "dark_oak_planks")                    # The grandfather clock she brought along
    room.set(9, 3, 0, "chiseled_bookshelf[facing=south]")
    room.set(9, 4, 0, "dark_oak_slab[type=bottom]")
    room.loot(8, 0, "home", "south")


def party(room):
    """The last night. Nobody cleared the glasses away."""
    room.shell("blue_terracotta")
    room.box(3, 1, 3, 4, 1, 4, "green_wool")
    for u, v, block in ((3, 3, "red_carpet"), (4, 4, candles("green", 3)), (3, 4, "white_carpet"), (4, 3, candles("brown", 2))):
        room.set(u, 2, v, block)
    for u, v, side in ((3, 2, "south"), (5, 3, "west"), (4, 5, "north"), (2, 4, "east")):
        room.seat(u, v, side)
    room.set(6, 1, 5, "wood_stairs[facing=west,half=top]")            # One chair fell over
    for u, v, colour, n in ((1, 2, "green", 2), (5, 6, "brown", 1), (2, 6, "green", 4), (0, 5, "white", 1), (6, 2, "brown", 3), (7, 3, "green", 1)):
        room.set(u, 1, v, candles(colour, n))
    for u, v, colour in ((1, 4, "yellow"), (5, 1, "red"), (2, 1, "light_blue"), (6, 6, "lime")):
        room.set(u, 1, v, colour + "_carpet")
    room.set(0, 1, 2, "jukebox")
    room.bed(8, 3, "east", "black")
    room.set(9, 1, 0, "barrel[facing=south]")
    room.set(8, 1, 0, "barrel[facing=south]")


def captain(room):
    """A model of the ship he lost, and every chart he owned."""
    room.shell("cyan_terracotta")
    for u in range(1, 6):
        room.set(u, 1, 4, "wood_fence" if u in (1, 5) else None)
        room.set(u, 2, 4, "wood_stairs[facing=west,half=top]" if u == 1 else "wood_stairs[facing=east,half=top]" if u == 5 else "wood")
    room.box(2, 3, 4, 2, 4, 4, "wood_fence")
    room.set(4, 3, 4, "wood_fence")
    room.set(3, 3, 4, "white_wool")
    room.set(3, 4, 4, "white_wool_slab[type=bottom]")
    room.set(1, 3, 4, "white_wool_slab[type=bottom]")
    room.box(2, 1, 0, 4, 1, 0, "cartography_table")
    room.set(3, 2, 0, "white_carpet")
    room.seat(3, 1, "north")
    room.set(0, 1, 2, "wood_fence")
    room.set(0, 2, 2, "waxed_lightning_rod[facing=west]")
    room.set(6, 1, 5, "lodestone")
    room.bed(8, 3, "east", "blue")
    room.set(9, 1, 0, "barrel[facing=south]")
    room.set(9, 2, 0, "tube_coral_fan")
    room.loot(8, 0, "treasure", "south")


for floor, east, guest in ((7, False, chess), (12, False, painter), (17, False, cats), (12, True, party), (17, True, captain)):
    guest(Tower(0, floor, 40, east))

# Corridors: a runner, plants at the end, and what stood outside the doors
for a, b in ((15, 16), (39, 40)):
    for floor, colour in ((7, "red"), (12, "blue"), (17, "green")):
        d.box(a, floor + 1, 13, b, floor + 1, 42, lambda x, y, z: colour + "_carpet" if x == (15 if a == 15 else 40) else None)
        d.set(a if a == 39 else b, floor + 1, 43, "potted_fern" if floor != 12 else "potted_bamboo")
        for z in (15, 22, 29, 36, 41):
            d.set(16 if a == 15 else 39, floor + 5, z, LAMP)
    lamps(7, (a, 21), (a, 28), (a, 35))
d.set(16, 13, 35, "smooth_quartz_slab[type=top]")                    # Room service
d.set(16, 14, 35, "cake[bites=2]")
d.set(16, 13, 24, case("green"))
d.set(39, 18, 34, case("black"))
d.set(39, 13, 37, "white_wool")
d.set(39, 13, 26, "wood_stairs[facing=west,half=bottom]")
d.set(16, 18, 29, "barrel[facing=up]")                               # What the barricade was made of
d.set(16, 18, 30, "wood_stairs[facing=north,half=bottom]")
d.set(16, 19, 29, "wood_slab[type=bottom]")

# ------------------------------------------------------------------------------------------------ Dining room and kitchen

def cloth_table(x1, z1, x2, z2, laid=True):
    d.box(x1, 1, z1, x2, 1, z2, "white_wool")
    if laid:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                d.set(x, 2, z, candles("white", 3) if (x + z) % 5 == 0 else "light_weighted_pressure_plate[power=0]" if (x + z) % 2 else None)


tiles(5, 26, 16, 43, 0, "floor", "dark_oak_planks", 2)
for x, z in ROOM:
    if x < 17 and z > 25 and d.get(x, 0, z) in ("floor", "dark_oak_planks") and (x == 5 or x == 16 or z == 26):
        d.set(x, 0, z, "green_terracotta")
d.clear(17, 1, 28, 17, 3, 30)                                       # From the lobby
for x, z in ((17, 28), (17, 30)):
    d.set(x, 4, z, "wood")
d.box(17, 4, 28, 17, 4, 30, "wood")
d.set(16, 1, 31, "lectern[facing=east]")                             # Please wait to be seated
for z in (30, 36, 42):                                              # Beams
    d.box(5, 6, z, 16, 6, z, log("wood_beam", "x"))
for x, z in ((8, 28), (13, 28), (8, 33), (13, 34), (13, 39)):
    d.set(x, 7, z, LAMP)
    d.set(x, 6, z, "waxed_copper_grate")
    d.box(x, 5, z, x, 5, z, "waxed_copper_chain[axis=y]")
    d.set(x, 4, z, LAMP)
for x, z, laid in ((7, 28, True), (11, 28, True), (7, 33, False), (12, 33, True), (12, 38, True), (7, 38, False)):
    cloth_table(x, z, x + 1, z, laid)
    seat(x, 1, z - 1, "south", "green_wool")
    seat(x + 1, 1, z - 1, "south", "green_wool")
    seat(x, 1, z + 1, "north", "green_wool")
    if laid:
        seat(x + 1, 1, z + 1, "north", "green_wool")
    else:
        d.set(x, 2, z, "wood_stairs[facing=east,half=top]")          # Chairs put up for the night
        d.set(x + 1, 2, z, "wood_stairs[facing=west,half=top]")
for x in range(3, 13):                                               # The captain's table in the bay
    for z in range(41, 49):
        far = math.hypot(x - 7.5, z - 43.5)
        if far < 1.7:
            d.set(x, 1, z, "white_wool")
            d.set(x, 2, z, candles("red", 2) if (x + z) % 2 else "light_weighted_pressure_plate[power=0]")
        elif abs(far - 2.55) < 0.12:
            side = "south" if z < 42 else "north" if z > 44 else "east" if x < 7 else "west"
            seat(x, 1, z, side, "red_wool")
d.set(7, 2, 43, "potted_white_tulip")
d.set(16, 1, 41, "wood")                                             # A piano
d.set(16, 1, 42, "note_block")
d.set(16, 2, 42, "white_carpet")
d.set(16, 1, 40, "note_block")
d.set(16, 2, 41, "black_carpet")
seat(15, 1, 41, "east")

# Kitchen, larder, and the board with a bell for every floor
tiles(5, 19, 16, 24, 0, "white_concrete", "light_gray_concrete")
tiles(15, 13, 16, 18, 0, "light_gray_concrete", "gray_concrete")
d.box(6, 1, 25, 13, 6, 25, lambda x, y, z: "white_concrete" if y > 1 else "light_blue_terracotta")
d.box(8, 2, 25, 11, 3, 25, "air")                                    # The hatch
d.box(8, 1, 25, 11, 1, 25, "smooth_quartz")
d.set(9, 2, 25, "light_weighted_pressure_plate[power=0]")
d.set(10, 2, 25, "bell[attachment=floor,facing=south]")
d.clear(15, 1, 25, 16, 3, 25)
d.door(15, 1, 25, "south", hinge="right")
d.door(16, 1, 25, "south", hinge="left", open=True)
d.box(15, 3, 25, 16, 3, 25, "wood")
for x, thing in zip(range(5, 13), ("smoker[facing=south,lit=false]", "furnace[facing=south,lit=false]", "blast_furnace[facing=south,lit=false]", "furnace[facing=south,lit=false]",
                                   "smoker[facing=south,lit=false]", "smooth_quartz", "barrel[facing=south]", "barrel[facing=south]")):
    d.set(x, 1, 19, thing)
d.box(5, 4, 19, 9, 4, 20, "waxed_copper_block")                      # Hood
d.box(6, 5, 19, 8, 6, 19, "waxed_copper_block")
d.set(6, 2, 19, "cauldron")
d.set(8, 2, 19, "water_cauldron[level=2]")
d.box(7, 1, 22, 11, 1, 22, "smooth_quartz")
for x, thing in ((7, "stonecutter[facing=south]"), (8, "melon"), (9, "decorated_pot[cracked=false,facing=north]"), (11, "cake[bites=0]")):
    d.set(x, 2, 22, thing)
d.box(5, 5, 22, 13, 5, 22, "iron_chain[axis=x]")
d.box(8, 4, 22, 8, 4, 22, "waxed_copper_trapdoor[facing=north,half=top,open=false]")
d.box(10, 4, 22, 10, 4, 22, "waxed_copper_trapdoor[facing=north,half=top,open=false]")
basin(5, 1, 23, "east")
basin(5, 1, 24, "east")
d.box(13, 1, 19, 13, 4, 21, "iron_block")                            # Cold room
d.set(13, 1, 23, "composter[level=6]")
d.loot(12, 1, 24, "kitchen", "north")
d.set(13, 1, 24, "barrel[facing=north]")
d.set(13, 2, 24, "barrel[facing=north]")
d.set(12, 2, 19, "decorated_pot[cracked=false,facing=south]")
d.box(12, 4, 19, 12, 6, 19, "accent")                                # The dumb waiter goes up to the housekeeper
d.set(12, 3, 19, "wood_trapdoor[facing=south,half=top,open=false]")
lamps(7, (7, 21), (10, 23), (15, 21), (15, 15))
d.clear(17, 1, 14, 17, 2, 14)
d.door(17, 1, 14, "west")
d.box(7, 1, 13, 7, 3, 17, "wood")                                    # The boot boy's corner under the stairs
d.clear(7, 1, 16, 7, 2, 16)
d.set(5, 1, 13, "barrel[facing=up]")
d.set(6, 1, 13, "crafting_table")
d.set(5, 2, 13, candles("black", 2))
d.set(6, 2, 13, candles("brown", 1))
d.loot(5, 1, 15, "tools", "east")
d.bed(5, 1, 17, "east", "gray")

# ------------------------------------------------------------------------------------------------ Bar, and what is behind it

tiles(39, 13, 50, 24, 0, "dark_oak_planks", "floor")
d.clear(38, 1, 22, 38, 3, 23)
d.clear(38, 1, 14, 38, 3, 15)
d.box(40, 1, 19, 40, 6, 21, "wood")                                  # The store
d.box(41, 1, 21, 44, 6, 21, "wood")
d.box(44, 1, 19, 44, 6, 21, "wood")
d.clear(39, 1, 18, 40, 3, 18)
d.box(39, 1, 13, 40, 1, 17, "green_carpet")
d.clear(44, 1, 20, 44, 2, 20)
d.door(44, 1, 20, "west", hinge="right")
d.box(41, 1, 19, 41, 2, 19, "barrel[facing=south]")
d.box(41, 1, 20, 41, 1, 20, "barrel[facing=east]")
d.set(43, 1, 19, "barrel[facing=south]")
d.box(42, 1, 19, 42, 7, 19, "ladder[facing=south]")                  # Up to the room without a door
d.box(42, 1, 18, 42, 8, 18, "wood")
d.box(45, 1, 18, 50, 5, 18, "dark_oak_planks")
for x in range(45, 51):                                              # Bottles before a mirror
    d.set(x, 1, 19, "barrel[facing=south]" if x % 2 else "dark_oak_planks")
    d.set(x, 2, 19, candles(("green", "brown", "white", "red", "yellow", "brown")[x - 45], 1 + x % 4))
    d.set(x, 3, 19, "dark_oak_slab[type=top]")
    d.set(x, 4, 19, candles(("brown", "white", "green", "orange", "green", "blue")[x - 45], 1 + (x * 3) % 4))
    d.set(x, 5, 19, "dark_oak_slab[type=top]")
    d.set(x, 1, 21, "dark_oak_stairs[facing=south,half=top]" if x < 50 else None)
    if x < 50:
        d.set(x, 2, 21, "smooth_quartz_slab[type=bottom]")
d.box(45, 6, 21, 50, 6, 21, "dark_oak_planks")
for x in (45, 47, 49):
    d.set(x, 1, 22, "wood_fence")
    d.set(x, 2, 22, "red_carpet")
d.set(46, 3, 21, candles("green", 1))
d.set(48, 3, 21, "light_weighted_pressure_plate[power=0]")
for x, z in ((42, 23), (46, 24)):
    tabletop(x, 1, z, "wood_pressure_plate")
    seat(x - 1, 1, z, "east", "red_wool")
    seat(x + 1, 1, z, "west", "red_wool")
d.set(49, 1, 24, "jukebox")
d.set(50, 1, 24, "potted_bamboo")
lamps(7, (47, 20), (43, 23), (47, 23), (40, 16))
d.box(48, 1, 13, 48, 3, 17, "white_concrete")                        # Washrooms under the stairs
d.clear(48, 1, 16, 48, 2, 16)
d.door(48, 1, 16, "east")
tiles(49, 13, 50, 17, 0, "white_concrete", "pink_terracotta")
d.set(49, 1, 13, "quartz_stairs[facing=north,half=bottom]")
d.set(50, 1, 13, "quartz_stairs[facing=north,half=bottom]")
basin(50, 1, 17, "west")

# The card room. Its windows show from the street, but no corridor leads to it
CARD = 7
for x, z in LINING | {(x, 18) for x in range(42, 51)} | {(x, 25) for x in range(42, 51)} | {(41, z) for z in range(18, 26)}:
    if x > 40 and 18 <= z <= 25:
        for y in range(8, 12):
            if d.get(x, y, z) in (CREAM, "white_terracotta", "wood", "wall"):
                d.set(x, y, z, "red_terracotta" if y > 8 else "dark_oak_planks")
for z in (20, 23):
    for y in (8, 9, 10):
        d.set(51, y, z, "black_wool")                                # Curtained, day and night
for z in (21, 22):
    d.set(51, 10, z, "black_wool")
d.box(43, 8, 20, 49, 8, 23, "red_carpet")
d.box(45, 8, 21, 48, 8, 22, "green_wool")                            # The wheel, the layout, the chips
d.set(45, 9, 21, "red_carpet")
d.set(46, 9, 21, "black_carpet")
d.set(45, 9, 22, "black_carpet")
d.set(46, 9, 22, "red_carpet")
d.set(48, 9, 21, "waxed_copper_grate")
d.set(48, 9, 22, candles("yellow", 4))
d.set(47, 9, 22, candles("red", 3))
for x, z, side in ((45, 20, "south"), (47, 20, "south"), (46, 23, "north"), (48, 23, "north"), (44, 22, "east")):
    seat(x, 8, z, side)
d.box(48, 8, 19, 50, 8, 19, "dark_oak_planks")
d.set(48, 9, 19, candles("green", 3))
d.set(49, 9, 19, candles("brown", 4))
d.box(42, 8, 24, 42, 8, 24, "barrel[facing=north]")
d.box(43, 8, 23, 44, 10, 23, BARS)                                   # The bank
d.box(43, 8, 24, 43, 8, 24, "gold_block")
d.box(45, 8, 23, 45, 10, 24, BARS)
d.clear(45, 8, 24, 45, 9, 24)
d.loot(44, 8, 24, "treasure", "north")
d.set(49, 8, 24, "jukebox")
d.box(47, 10, 25, 48, 10, 25, "black_stained_glass")                 # They could watch the dancers
lamps(12, (46, 22), (47, 22))

# ------------------------------------------------------------------------------------------------ Ballroom

for x, z in ROOM:
    if x > 38 and z > 25:
        edge = any((x + a, z + b) not in ROOM for a, b in AROUND)
        d.set(x, 0, z, "dark_oak_planks" if edge else "birch_planks" if (x + z) % 4 < 2 else "stripped_birch_log[axis=x]")
        d.set(x, 11, z, slab("smooth_quartz", top=True) if (x - 39) % 4 == 0 or z % 4 == 3 else None)
for z in (29, 30):
    d.clear(38, 1, z, 38, 4, z)
for z in (28, 31):
    d.box(38, 1, z, 38, 6, z, "quartz_pillar[axis=y]")
d.box(38, 5, 28, 38, 5, 31, BRASS)
for z in range(26, 42, 5):                                          # Columns carry the gallery
    column(41, z, 1, 6)
d.box(41, 7, 26, 41, 7, 43, "trim")
d.box(41, 8, 26, 41, 8, 43, "waxed_copper_bars")
for z in (28, 33, 38):
    d.set(42, 7, z, f"{'red' if z != 33 else 'yellow'}_wall_banner[facing=east]")
for z in (28, 34, 40):                                              # Chandeliers
    d.box(46, 8, z, 46, 11, z, "waxed_copper_chain[axis=y]")
    d.set(46, 7, z, BRASS)
    d.set(46, 6, z, LAMP)
    d.set(46, 5, z, "waxed_copper_grate")
    for side, (dx, dz) in SIDES.items():
        d.set(46 + dx, 7, z + dz, stairs("waxed_cut_copper", opposite(side), top=True))
        d.set(46 + dx, 8, z + dz, candles("white", 4))
        d.set(46 + dx * 2, 7, z + dz * 2, "waxed_cut_copper_slab[type=top]")
        d.set(46 + dx * 2, 8, z + dz * 2, candles("white", 2))
for x, z in ROOM:                                                    # Bandstand in the bay
    if x > 41 and z >= 43:
        d.set(x, 1, z, "red_wool")
for x in range(43, 51):
    d.set(x, 1, 42, "wood_slab[type=bottom]")
d.box(44, 2, 46, 45, 2, 46, "dark_oak_planks")                       # Grand piano
d.set(44, 3, 46, "black_carpet")
d.set(45, 3, 46, "black_carpet")
d.set(46, 2, 46, "note_block")
seat(46, 2, 45, "south")
d.set(48, 2, 45, "waxed_copper_grate")                               # Drums
d.set(49, 2, 45, "white_wool")
d.set(48, 3, 45, "heavy_weighted_pressure_plate[power=0]")
d.set(50, 2, 44, "note_block")
d.set(47, 2, 43, "lectern[facing=south]")
d.set(45, 2, 43, "lectern[facing=south]")
d.box(50, 2, 43, 50, 3, 43, "dark_oak_fence")
seat(49, 2, 46, "north")
for x, z, colour, y in ((43, 31, "red", 9), (44, 31, "yellow", 10), (43, 32, "blue", 10), (49, 36, "lime", 9), (50, 36, "red", 10), (49, 37, "yellow", 10), (43, 38, "pink", 9), (44, 37, "light_blue", 10), (49, 28, "orange", 9), (50, 29, "purple", 10)):
    d.set(x, y, z, colour + "_wool")                                 # Balloons that rose to the ceiling
    d.set(x, y - 1, z, "iron_chain[axis=y]")
    if y < 10:
        d.set(x, y + 1, z, slab("smooth_quartz", top=True))
for x, z in ((44, 30), (47, 31), (45, 33), (48, 36), (46, 38), (43, 35), (49, 32), (47, 39), (44, 39), (48, 29)):
    d.set(x, 1, z, ("yellow", "pink", "light_blue", "red", "lime")[(x + z) % 5] + "_carpet")   # Confetti
for z in (28, 29, 33, 34, 35, 38, 39):                              # Supper along the wall of windows
    d.set(50, 1, z, "white_wool")
    d.set(50, 2, z, {28: candles("white", 4), 29: "cake[bites=4]", 33: "light_weighted_pressure_plate[power=0]", 34: "cake[bites=0]", 35: "decorated_pot[cracked=false,facing=west]", 38: "water_cauldron[level=2]", 39: candles("green", 4)}[z])
for z in (31, 36, 40):
    seat(39, 1, z, "east", "red_wool")
    seat(39, 1, z + 1, "east", "red_wool")
d.box(39, 1, 27, 40, 1, 27, "barrel[facing=south]")
d.set(39, 1, 26, "barrel[facing=east]")
d.loot(39, 8, 27, "home", "east")
for z in (30, 34, 38):
    seat(39, 8, z, "east", "red_wool")
lamps(7, (39, 28), (39, 34), (39, 40))

# Doors from the round rooms to their balconies
for x in (5, 50):
    for y in (13, 14):
        for z in range(44, 52):
            if (x, z) in OUTER | LINING:
                d.blocks.pop((x, y, z), None)

# ------------------------------------------------------------------------------------------------ Under the roofs

for a, side in ((16, 1), (39, -1)):                                  # Ways out to the deck by the glass dome
    for i in range(3):
        x = a + side * i
        d.clear(x, 23, 21, x, 25, 22)
        for z in (20, 23):
            d.box(x, 23, z, x, 25, z, "wall")
        d.box(x, 26, 20, x, 26, 23, "trim")
    for z, hinge in ((21, "left"), (22, "right")):
        d.door(a + side * 2, 23, z, "west" if side > 0 else "east", hinge=hinge if side < 0 else ("right" if hinge == "left" else "left"), open=z == 21)

for y in range(23, 26):                                              # Partitions
    for z in (19, 26, 34):
        d.box(6, y, z, 15, y, z, "white_terracotta")
    d.box(40, y, 19, 49, y, 19, "light_blue_terracotta")
    d.box(40, y, 31, 49, y, 31, "light_blue_terracotta")
d.box(6, 26, 19, 15, 26, 19, "wood")
d.box(6, 26, 26, 15, 26, 26, "wood")
d.box(6, 26, 34, 15, 26, 34, "wood")
for z in (19, 31):
    d.box(40, 26, z, 49, 26, z, "wood")
for z in (19, 26, 34):
    d.clear(13, 23, z, 14, 24, z)
for x, open in ((13, False), (14, True)):
    d.door(x, 23, 19, "south", hinge="right" if x == 13 else "left", open=open)

# Laundry
tiles(6, 20, 15, 25, 22, "white_concrete", "light_gray_concrete")
for x in (6, 7, 8):
    d.set(x, 23, 25, "water_cauldron[level=3]")
d.set(9, 23, 25, "smooth_quartz")
d.set(9, 24, 25, "white_wool")
d.box(6, 25, 21, 12, 25, 21, "iron_chain[axis=x]")
d.box(6, 25, 23, 12, 25, 23, "iron_chain[axis=x]")
for x, z, c in ((7, 21, "white"), (8, 21, "white"), (10, 21, "light_blue"), (11, 21, "white"), (6, 23, "white"), (9, 23, "pink"), (10, 23, "white")):
    d.set(x, 24, z, f"{c}_stained_glass_pane[east=true,north=false,south=false,west=true]")
    d.set(x, 23, z, f"{c}_stained_glass_pane[east=true,north=false,south=false,west=true]") if x % 2 else None
d.box(12, 23, 25, 12, 24, 25, "white_wool")
d.set(15, 23, 25, "furnace[facing=west,lit=false]")
d.set(15, 23, 24, "loom[facing=west]")
# Staff: five beds, one of them slept in to the end
for x, colour in ((6, "white"), (8, "white"), (10, "light_gray"), (12, "white")):
    d.bed(x, 23, 28, "north", colour)
    d.set(x + 1, 23, 27, "barrel[facing=up]" if x != 10 else "wood")
d.set(11, 24, 27, candles("white", 4))
d.bed(6, 23, 32, "south", "white")
d.box(7, 23, 33, 9, 23, 33, "barrel[facing=north]")
d.set(8, 24, 33, "potted_dandelion")
tabletop(11, 23, 31, "wood_pressure_plate")
seat(10, 23, 31, "east")
seat(12, 23, 31, "west")
d.loot(6, 23, 30, "home", "east")
d.box(15, 23, 28, 15, 27, 28, "ladder[facing=west]")                 # And up to the leads
d.box(16, 23, 28, 16, 26, 28, "wood")
# Lost property: everything a hundred summers forgot
COLOURS = ["brown", "black", "red", "blue", "gray", "green", "orange", "cyan", "white", "purple", "yellow", "lime"]
for z in range(35, 42):
    for y in (23, 24, 25):
        d.set(15, y, z, case(COLOURS[(z * 5 + y * 7) % 12], "west") if (z + y) % 4 else "barrel[facing=west]")
        if z in (35, 36):
            d.set(6, y, z, case(COLOURS[(z * 3 + y * 5) % 12], "east"))
for x in (12, 13):
    for z in (36, 38, 39):
        d.set(x, 23, z, case(COLOURS[(x * 3 + z) % 12]) if (x + z) % 3 else "barrel[facing=up]")
d.set(12, 24, 38, "brown_wool")                                      # A bear
d.set(12, 25, 38, "brown_carpet")
d.set(12, 24, 36, "carved_pumpkin[facing=west]")
d.set(11, 23, 41, "waxed_lightning_rod[facing=up]")                  # Umbrellas
d.set(12, 23, 41, "waxed_lightning_rod[facing=up]")
d.set(13, 23, 41, "decorated_pot[cracked=false,facing=north]")
d.set(11, 23, 35, "loom[facing=south]")
d.loot(14, 23, 41, "home", "north")
lamps(26, (12, 16), (10, 22), (10, 30), (10, 36), (43, 16), (44, 24), (44, 35))

# The towers' top rooms look up into their domes
for cx, cz in (W_TOWER, E_TOWER):
    for x in range(56):
        for z in range(38, 50):
            far = math.hypot(x - cx, z - cz)
            if far <= 4.2:
                d.blocks.pop((x, 27, z), None)
            if far <= 4.6 and cx > 20:                               # Night sky over the royal bath
                for y in range(28, 36):
                    if d.get(x, y, z) == "white_terracotta":
                        d.set(x, y, z, "yellow_concrete" if (x * 7 + y * 5 + z * 11) % 13 == 0 else "blue_concrete")
# West: the porter's pigeons, and his telescope
for z in (41, 46):
    d.set(4, 23, z, "hay_block")
    d.set(4, 24, z, "wood_slab[type=bottom]")
d.box(5, 27, 41, 10, 27, 41, "wood_fence")
d.box(5, 27, 46, 10, 27, 46, "wood_fence")
for x, z in ((6, 47), (9, 47), (10, 45)):
    d.set(x, 23, z, "barrel[facing=up]" if x == 9 else "hay_block")
d.set(9, 24, 47, "turtle_egg[eggs=2,hatch=0]")
for x, z in ((6, 43), (8, 45), (9, 42), (5, 44), (7, 46)):
    d.set(x, 23, z, "white_carpet" if x % 2 else "leaf_litter[facing=north,segment_amount=2]")
d.set(7, 23, 44, "wood_fence")
d.set(7, 24, 44, "waxed_lightning_rod[facing=south]")
seat(7, 23, 43, "south")

# The royal suite
d.box(40, 26, 20, 49, 26, 41, lambda x, y, z: None if d.get(x, y, z) else "dark_oak_planks" if x in (40, 49) or z in (20, 30, 32, 41) or x % 3 == 2 else "white_concrete")
d.box(40, 22, 20, 49, 22, 30, lambda x, y, z: "dark_oak_planks" if (x + z) % 2 else "stripped_dark_oak_log[axis=x]")
d.clear(44, 23, 19, 45, 24, 19)
d.door(44, 23, 19, "south", hinge="right", open=True)
d.door(45, 23, 19, "south", hinge="left", open=True)
d.box(42, 23, 22, 47, 23, 28, lambda x, y, z: "yellow_carpet" if x in (42, 47) or z in (22, 28) else "blue_carpet")
d.box(49, 23, 23, 49, 26, 27, MARBLE)
d.box(49, 23, 24, 49, 24, 26, "air")
d.set(50, 23, 25, "polished_blackstone")
d.set(49, 23, 25, "campfire[facing=west,lit=false,signal_fire=false]")
d.set(48, 25, 24, slab("smooth_quartz"))
d.set(48, 25, 25, slab("smooth_quartz"))
d.set(48, 25, 26, slab("smooth_quartz"))
for z, block in ((24, candles("white", 3)), (25, "potted_torchflower"), (26, candles("white", 3))):
    d.set(48, 26, z, block)
for z in (24, 25, 26):
    seat(44, 23, z, "east", "yellow_wool")
seat(46, 23, 22, "south", "yellow_wool")
seat(46, 23, 28, "north", "yellow_wool")
d.set(46, 23, 25, slab("dark_oak", top=True))
d.set(46, 24, 25, "cake[bites=1]")
d.box(40, 23, 28, 41, 23, 29, "black_concrete")                      # A white and black piano
d.set(40, 24, 29, "black_carpet")
d.set(40, 24, 28, "black_carpet")
d.set(41, 24, 28, "white_carpet")
d.set(42, 23, 29, "note_block") if d.get(42, 23, 29) is None else None
d.box(40, 23, 25, 40, 25, 26, "bookshelf")
d.set(49, 23, 21, "potted_bamboo")
d.set(49, 23, 29, "dark_oak_planks")
d.set(49, 24, 29, "decorated_pot[cracked=false,facing=west]")
d.clear(43, 23, 31, 44, 24, 31)
# Bedroom, and a dressing room behind the wardrobe
d.box(40, 22, 32, 49, 22, 41, lambda x, y, z: "dark_oak_planks" if (x + z) % 2 else "stripped_dark_oak_log[axis=x]")
d.box(43, 23, 36, 46, 23, 40, "yellow_carpet")
d.bed(44, 23, 38, "south", "blue")
d.bed(45, 23, 38, "south", "blue")
for x in (43, 46):
    d.box(x, 23, 40, x, 25, 40, "dark_oak_fence")
    d.box(x, 23, 37, x, 25, 37, "dark_oak_fence")
d.box(43, 26, 37, 46, 26, 40, "blue_wool")
d.box(43, 23, 41, 46, 25, 41, "blue_wool")
d.box(42, 23, 36, 42, 26, 41, "dark_oak_planks")                     # The wardrobe
d.box(40, 23, 36, 41, 26, 36, "dark_oak_planks")
d.box(42, 23, 37, 42, 24, 37, "air")
for y, half in ((23, "lower"), (24, "upper")):
    d.set(42, y, 37, f"dark_oak_door[facing=west,half={half},hinge=left,open=false]")
d.box(40, 23, 40, 40, 24, 41, lambda x, y, z: ("red_wool", "purple_wool", "white_wool", "green_wool")[(y * 2 + z) % 4])
d.set(41, 23, 41, "waxed_copper_block")
d.set(41, 24, 41, candles("yellow", 1))
d.loot(40, 23, 38, "treasure", "east")
d.box(47, 23, 32, 49, 23, 32, "dark_oak_stairs[facing=north,half=top]")
d.set(48, 24, 32, "potted_pink_tulip")
d.set(49, 24, 32, candles("white", 4))
seat(48, 23, 33, "north", "blue_wool")
d.box(40, 23, 33, 40, 23, 34, "blue_wool_stairs[facing=west,half=bottom]")
for x, z in ROOM:                                                    # A bath under the stars
    if x > 41 and z > 38 and math.hypot(x - 47.5, z - 43.5) <= 4.4:
        far = math.hypot(x - 47.5, z - 43.5)
        d.set(x, 22, z, "white_concrete" if (x + z) % 2 else "blue_terracotta")
        if far < 2.2:
            d.set(x, 22, z, "blue_glazed_terracotta[facing=north]")
            d.set(x, 23, z, "water" if far < 1.7 else MARBLE)
for x, z in ((46, 42), (49, 45), (46, 45)):
    d.set(x, 24, z, candles("white", 3)) if d.get(x, 23, z) == MARBLE else None
d.set(51, 23, 44, "potted_blue_orchid")

# Between the wings: iron tables, tubs, and the walk round the dome
for x, z in ((21, 13), (34, 13), (25, 13), (30, 13)):
    d.set(x, 23, z, "waxed_copper_grate" if x in (25, 30) else "wood_fence")
    d.set(x, 24, z, "wood_pressure_plate" if x in (21, 34) else "potted_azalea_bush")
    if x in (21, 34):
        seat(x - 1, 23, z, "east")
        seat(x + 1, 23, z, "west")
d.box(19, 23, 28, 19, 23, 30, "barrel[facing=up]")
d.box(36, 23, 28, 36, 23, 30, "barrel[facing=up]")

# ---- On the leads. West: the garden of the last guests
DECK = 27
d.clear(15, DECK, 28, 15, DECK, 28)
d.set(15, DECK, 28, "ladder[facing=west]")
for x1, z1, crop in ((8, 16, "potatoes[age=7]"), (11, 16, "carrots[age=7]"), (8, 21, "wheat[age=7]"), (11, 21, "beetroots[age=3]")):
    d.walls(x1 - 1, DECK + 1, z1 - 1, x1 + 2, DECK + 1, z1 + 3, "wood")
    d.box(x1, DECK + 1, z1, x1 + 1, DECK + 1, z1 + 2, "farmland[moisture=0]")
    d.box(x1, DECK + 2, z1, x1 + 1, DECK + 2, z1 + 2, crop)
for z in (26, 27, 28):
    d.set(7, DECK + 1, z, "water_cauldron[level=3]" if z != 27 else "cauldron")
for i, z in enumerate(range(31, 36)):                                # A tent of hotel sheets
    for x, y, b in ((8, 1, "white_wool_stairs[facing=east,half=bottom]"), (9, 2, "white_wool_stairs[facing=east,half=bottom]"), (10, 3, "white_wool_slab[type=bottom]"),
                    (11, 2, "white_wool_stairs[facing=west,half=bottom]"), (12, 1, "white_wool_stairs[facing=west,half=bottom]")):
        d.set(x, DECK + y, z, b)
d.set(10, DECK + 2, 35, "white_wool")
d.bed(10, DECK + 1, 33, "south", "white")
d.set(9, DECK + 1, 34, candles("white", 1))
d.loot(11, DECK + 1, 34, "tools", "north")
d.set(10, DECK + 1, 29, "campfire[facing=north,lit=false,signal_fire=false]")
seat(12, DECK + 1, 29, "west")
seat(10, DECK + 1, 27, "south")
# East: the tank and the bees
for x in (43, 46):
    for z in (19, 22):
        d.box(x, DECK + 1, z, x, DECK + 3, z, "wood_fence")
d.cylinder(44.5, DECK + 4, 20.5, 2.6, DECK + 4, "wood")
d.cylinder(44.5, DECK + 5, 20.5, 2.6, DECK + 8, "wood_beam[axis=y]", hollow=True)
d.cylinder(44.5, DECK + 5, 20.5, 1.7, DECK + 5, "water")
d.cylinder(44.5, DECK + 9, 20.5, 2.8, DECK + 9, slab("roof"))
d.cylinder(44.5, DECK + 9, 20.5, 1.4, DECK + 9, "roof")
d.cylinder(44.5, DECK + 10, 20.5, 0.8, DECK + 10, slab("roof"))
for z in (29, 31, 33):
    d.set(43, DECK + 1, z, "beehive[facing=west,honey_level=0]")
    d.set(43, DECK + 2, z, "wood_slab[type=bottom]")
d.box(40, 23, 15, 40, 27, 15, "ladder[facing=east]")
d.box(39, 23, 15, 39, 26, 15, "wood")
d.box(46, DECK + 1, 28, 47, DECK + 1, 28, "red_wool_slab[type=bottom]")
d.set(48, DECK + 1, 28, "red_wool_stairs[facing=east,half=bottom]")

# ------------------------------------------------------------------------------------------------ Palm court

def glasshouse(x, y, z):
    angle = math.degrees(math.atan2(10.5 - z, x - 27.5)) % 180
    near = abs((angle + 11.25) % 22.5 - 11.25)
    return "trim" if near * math.hypot(x - 27.5, z - 10.5) < 40 or y == 6 else "glass"


COURT = {(x, z) for x in range(18, 38) for z in range(1, 11) if math.hypot(x - 27.5, z - 10.5) <= 9.05}
for x, z in COURT:
    far = math.hypot(x - 27.5, z - 10.5)
    d.set(x, 0, z, "smooth_quartz" if (x + z) % 2 else "green_terracotta")
    if far > 8.05:
        d.set(x, 0, z, "foundation")
        d.set(x, 1, z, "trim")
        for y in range(2, 6):
            d.set(x, y, z, glasshouse(x, y, z) if glasshouse(x, y, z) == "trim" else "glass_pane")
        d.set(x, 6, z, "trim")
for x in range(18, 38):
    for z in range(1, 11):
        for y in range(0, 6):
            r = lambda a, b, c: ((a - 27.5) / 8.9) ** 2 + ((c - 10.5) / 8.9) ** 2 + (b / 5.4) ** 2 <= 1
            if r(x, y, z) and not all(r(*at) for at in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y, z - 1))):
                d.set(x, 6 + y, z, glasshouse(x, 7 + y, z))
for x in range(26, 30):                                              # Way out to the garden
    d.clear(x, 1, 1, x, 4, 3) if 26 < x < 29 else None
for x in (27, 28):
    d.set(x, 1, 2, None)
for a, b in ((21, 23), (26, 29), (32, 34)):                          # Three arches from the lobby
    d.clear(a, 1, 11, b, 4, 12)
    d.box(a, 0, 11, b, 0, 12, MARBLE)
    for x, side in ((a, "west"), (b, "east")):
        d.set(x, 4, 11, stairs("trim", side, top=True))
        d.set(x, 4, 12, stairs("smooth_quartz", side, top=True))
d.cylinder(27.5, 1, 7.5, 1.9, 1, MARBLE)                             # A fountain with a shell
d.box(27, 1, 7, 28, 1, 8, "water")
d.box(27, 0, 7, 28, 0, 8, "blue_glazed_terracotta[facing=north]")
for x, z, high in ((21, 8, 6), (34, 8, 6), (23, 4, 5), (32, 4, 5)):  # Palms in tubs
    d.set(x, 1, z, "decorated_pot[cracked=false,facing=south]")
    d.set(x, 1, z, "podzol")
    d.box(x, 2, z, x, high, z, "stripped_jungle_log[axis=y]")
    d.set(x, high + 1, z, "jungle_leaves[persistent=true]")
    for dx, dz in SIDES.values():
        for far, y in ((1, high + 1), (2, high)):
            if (x + dx * far, z + dz * far) in COURT and d.get(x + dx * far, y, z + dz * far) is None:
                d.set(x + dx * far, y, z + dz * far, "jungle_leaves[persistent=true]")
    for dx, dz in SIDES.values():
        if d.get(x + dx, 1, z + dz) is None:
            d.set(x + dx, 1, z + dz, "fern")
            d.set(x + dx, 0, z + dz, "podzol")
for x, z in ((24, 9), (31, 9), (25, 5), (30, 5), (26, 3)):
    if d.get(x, 1, z) is None or "fern" in d.get(x, 1, z):
        tabletop(x, 1, z, "white_carpet", "bamboo_fence")
        for dx, side in ((-1, "east"), (1, "west")):
            if (x + dx, z) in COURT and d.get(x + dx, 1, z) is None:
                seat(x + dx, 1, z, side, "bamboo")

# ------------------------------------------------------------------------------------------------ Grounds

def flowers(x1, z1, x2, z2, kinds):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, 1, z) is None and d.get(x, 0, z) in ("grass", None):
                d.set(x, 0, z, "grass")
                d.set(x, 1, z, kinds[(x * 3 + z * 5 + x * z) % len(kinds)])


def palm(x, z, high):
    d.box(x, 1, z, x, high, z, "wood_log[axis=y]")
    d.set(x, high + 1, z, "wood_leaves[persistent=true]")
    for dx, dz in SIDES.values():
        for far, y in ((1, high + 1), (2, high + 1), (3, high)):
            if 0 <= x + dx * far < 56 and 0 <= z + dz * far < 56 and d.get(x + dx * far, y, z + dz * far) is None:
                d.set(x + dx * far, y, z + dz * far, "wood_leaves[persistent=true]")
    for dx in (-1, 1):
        for dz in (-1, 1):
            if 0 <= x + dx < 56 and 0 <= z + dz < 56 and d.get(x + dx, high, z + dz) is None:
                d.set(x + dx, high, z + dz, "wood_leaves[persistent=true]")


# Forecourt: a drive in a ring round a fountain
for x in range(14, 42):
    for z in range(35, 56):
        if (x, z) in PLAN:
            continue
        far = math.hypot(x - 27.5, z - 49.5)
        d.set(x, 0, z, "paving_2" if (x + z) % 5 == 0 else "paving")
        if 3.95 < far <= 8.4 or z > 52 and abs(abs(x - 27.5) - 6.3) < 2:
            d.set(x, 0, z, "cobbles")
        elif far <= 3.95:
            d.set(x, 0, z, "trim" if far > 3 else "blue_terracotta")
            if far > 3:
                d.set(x, 1, z, "trim")
            elif far > 0.8:
                d.set(x, 1, z, "water")
            else:
                d.box(x, 1, z, x, 3, z, "trim")
for x in range(20, 36):
    for z in range(41, 56):
        far = math.hypot(x - 27.5, z - 49.5)
        if far <= 2.3:
            d.set(x, 4, z, "trim" if far < 1.6 else slab("trim", top=True))
        if far <= 1:
            d.box(x, 5, z, x, 6, z, "trim_wall")
d.cylinder(27.5, 7, 49.5, 1.6, 7, slab("trim"))
d.box(27, 8, 49, 28, 8, 50, "trim_slab")
d.box(22, 0, 35, 33, 0, 41, lambda x, y, z: "trim" if x in (22, 33) or z == 41 else "paving_2")
d.box(26, 1, 35, 29, 1, 40, "red_carpet")
for x in (17, 38):                                                   # Gate piers
    d.box(x, 1, 54, x, 4, 54, "trim")
    d.set(x, 5, 54, LAMP)
    d.set(x, 6, 54, slab("trim"))
for x, z in ((23, 43), (32, 43)):
    d.box(x, 1, z, x, 3, z, "trim_wall")
    d.set(x, 4, z, LAMP)


def taxi(x, z, colour, east=True):
    """A car six long, seen from its side, nose to the east or west."""
    side = "east" if east else "west"
    at = (lambda i: x + i) if east else (lambda i: x + 5 - i)
    for i in range(6):
        for w in range(3):
            wheel = i in (1, 4) and w in (0, 2)
            d.set(at(i), 1, z + w, "black_concrete" if wheel else f"{colour}_concrete")
    for w in range(3):
        d.set(at(5), 1, z + w, stairs(colour + "_concrete", opposite(side))) if w == 1 else None
        d.set(at(0), 2, z + w, slab(colour + "_concrete"))
        d.set(at(4), 2, z + w, slab(colour + "_concrete"))
        d.set(at(5), 2, z + w, slab(colour + "_concrete"))
        d.set(at(1), 2, z + w, stairs(colour + "_concrete", side) if w == 1 else "black_stained_glass")
        for i in (2, 3):
            d.set(at(i), 2, z + w, "black_stained_glass" if w != 1 else None) if w != 1 else None
        for i in (1, 2, 3):
            d.set(at(i), 3, z + w, slab(colour + "_concrete"))
    d.set(at(3), 2, z + 1, "black_stained_glass")
    d.set(at(2), 2, z + 1, "gray_wool")


taxi(24, 42, "black")
d.set(25, 4, 43, case("brown", "east"))
d.set(26, 4, 42, case("red", "north"))
d.set(26, 4, 44, case("gray"))
d.set(25, 4, 44, "barrel[facing=east]")
d.set(24, 1, 40, "waxed_copper_grate")                               # The porter's trolley
d.set(24, 2, 40, case("brown"))
d.set(24, 3, 40, case("blue"))
d.set(31, 1, 40, "potted_flowering_azalea_bush")

# Lawns either side, under the towers
for x1, x2 in ((0, 13), (42, 55)):
    for z in range(51, 56):
        for x in range(x1, x2 + 1):
            if d.get(x, 0, z) == "grass" and z == 55:
                d.set(x, 1, z, "wood_leaves[persistent=true]")
for x in (13, 42):
    d.box(x, 1, 51, x, 1, 55, "wood_leaves[persistent=true]")
flowers(3, 53, 11, 53, ("red_tulip", "white_tulip", "short_grass", "red_tulip"))
flowers(44, 53, 52, 53, ("red_tulip", "white_tulip", "short_grass", "red_tulip"))
palm(3, 52, 6)
palm(12, 53, 5)
palm(52, 52, 6)
palm(43, 53, 5)
for x in (0, 55):
    d.box(x, 0, 0, x, 0, 50, "paving")
    for z in range(12, 40):
        if d.get(1 if x == 0 else 54, 1, z) is None:
            at = 1 if x == 0 else 54
            d.set(at, 1, z, "azalea" if z % 4 == 0 else "bush" if z % 4 == 2 else "short_grass")
            at = 2 if x == 0 else 53
            d.set(at, 1, z, "wood_leaves[persistent=true]") if d.get(at, 1, z) is None else None

# North-west: the tradesmen's yard
d.box(1, 0, 0, 18, 0, 10, "cobbles")
d.box(0, 1, 0, 17, 2, 0, "wall")
d.box(0, 3, 0, 17, 3, 0, slab("trim"))
d.box(8, 1, 0, 12, 3, 0, "air")
for x in (7, 13):
    d.box(x, 1, 0, x, 3, 0, "accent")
    d.set(x, 4, 0, slab("trim"))
d.clear(15, 1, 11, 16, 3, 12)
d.box(15, 3, 11, 16, 3, 12, "trim")
d.door(15, 1, 11, "south", hinge="right", open=True)
d.door(16, 1, 11, "south", hinge="left")
d.box(14, 4, 10, 17, 4, 10, slab("wood", top=True))
for x, z, b in ((2, 9, "composter[level=8]"), (3, 9, "composter[level=5]"), (4, 9, "barrel[facing=up]"), (2, 8, "composter[level=2]"), (16, 1, "coal_block"), (17, 1, "coal_block"), (17, 2, "coal_block"),
                (12, 9, "barrel[facing=up]"), (12, 8, "barrel[facing=south]"), (11, 9, "barrel[facing=west]"), (17, 9, "wood")):
    d.set(x, 1, z, b)
d.set(17, 2, 1, "coal_block")
d.set(12, 2, 9, "barrel[facing=up]")
for z in (2, 5):                                                     # Sheets on the line
    d.box(1, 1, z, 1, 3, z, "wood_fence")
    d.box(6, 1, z, 6, 3, z, "wood_fence")
    d.box(2, 3, z, 5, 3, z, "iron_chain[axis=x]")
    for x in (2, 3, 5):
        d.set(x, 2, z, "white_stained_glass_pane[east=true,north=false,south=false,west=true]")
for i, z in enumerate(range(2, 8)):                                  # The delivery van
    for x in (8, 9, 10):
        d.set(x, 1, z, "black_concrete" if z in (3, 6) and x != 9 else "white_concrete")
        if z > 3:
            d.set(x, 2, z, "white_concrete" if x != 9 or z == 4 else None)
            d.set(x, 3, z, "white_concrete")
        elif z == 3:
            d.set(x, 2, z, "black_stained_glass")
            d.set(x, 3, z, slab("white_concrete"))
        else:
            d.set(x, 2, z, slab("white_concrete"))
d.set(9, 2, 5, "barrel[facing=south]")
d.loot(9, 2, 6, "kitchen", "south")
d.box(8, 2, 5, 8, 2, 6, "light_blue_concrete")
d.box(10, 2, 5, 10, 2, 6, "light_blue_concrete")

# North-east: the swimming pool
d.box(37, 0, 0, 55, 0, 10, lambda x, y, z: "paving" if (x + z) % 4 else "paving_2")
d.dig(42, 0, 3, 51, 0, 7)
d.dig(42, -1, 3, 51, -1, 7)
d.dig(46, -2, 3, 51, -2, 7)
d.box(41, -3, 2, 52, -3, 8, "light_blue_terracotta")
d.box(42, -2, 3, 45, -2, 7, "light_blue_terracotta")
for x in range(41, 53):
    for z in range(2, 9):
        if x in (41, 52) or z in (2, 8):
            d.box(x, -2, z, x, -1, z, "light_blue_terracotta")
            d.set(x, 0, z, MARBLE)
        else:
            d.set(x, 0, z, "water")
            d.set(x, -1, z, "water")
            if x > 45:
                d.set(x, -2, z, "water")
                d.set(x, -3, z, "blue_terracotta" if z == 5 else "light_blue_terracotta")
for z in (4, 5, 6):                                                  # Steps down into it
    d.set(42, -1, z, "smooth_quartz")
    d.set(42, 0, z, "smooth_quartz_stairs[facing=west,half=bottom]")
    d.set(43, -1, z, "smooth_quartz_stairs[facing=west,half=bottom]")
    d.set(46, -2, z, "smooth_quartz_stairs[facing=west,half=bottom]")
d.box(53, 1, 5, 53, 2, 5, "trim")                                    # Diving board
d.box(51, 3, 5, 53, 3, 5, slab("smooth_quartz"))
d.set(54, 1, 5, stairs("trim", "west"))
for x, colour in ((43, "red"), (46, "blue"), (49, "yellow")):
    d.set(x, 1, 10, f"{colour}_wool_stairs[facing=south,half=bottom]")
    d.set(x, 1, 9, f"{colour}_wool_slab[type=bottom]")
    if x != 46:
        px = x + 1
        d.box(px, 1, 10, px, 3, 10, "wood_fence")
        for a in (-1, 0, 1):
            for b in (-1, 0):
                d.set(px + a, 4, 10 + b, f"{colour if (a + b) % 2 else 'white'}_wool_slab[type=bottom]")
d.box(37, 1, 0, 55, 1, 0, "wall")
d.box(37, 2, 0, 55, 2, 0, lambda x, y, z: "trim" if x % 4 == 1 else "trim_wall")
d.box(55, 1, 0, 55, 1, 10, "wall")
d.box(55, 2, 0, 55, 2, 10, lambda x, y, z: "trim" if z % 4 == 0 else "trim_wall")
d.clear(39, 1, 11, 40, 3, 12)
d.box(39, 3, 11, 40, 3, 12, "trim")
d.door(39, 1, 11, "south", hinge="right")
d.door(40, 1, 11, "south", hinge="left", open=True)
d.set(38, 1, 2, "white_wool")
d.set(38, 2, 2, "light_blue_wool")
d.set(38, 1, 3, "white_wool")
palm(38, 5, 5)
for x in range(19, 37):                                              # Behind the palm court
    for z in range(0, 2):
        if (x, z) not in COURT:
            d.set(x, 0, z, "paving")


# ------------------------------------------------------------------------------------------------ Wallpaper

def paper(x1, y1, z1, x2, y2, z2, block):
    """Colours the bare lining in one room. The doors, panes and columns stay as they are."""
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: block(x, y, z) if d.get(x, y, z) == CREAM else None)


paper(2, 1, 25, 16, 6, 50, lambda x, y, z: "wood" if y < 3 else "wood_beam[axis=y]" if (x + z) % 7 == 0 else "green_terracotta")
paper(4, 1, 18, 14, 6, 24, lambda x, y, z: "light_blue_terracotta" if y == 3 else "white_concrete")
paper(39, 1, 26, 54, 11, 50, lambda x, y, z: "wood" if y == 1 else MARBLE if (x + z) % 6 == 0 or y in (6, 11) else "yellow_terracotta" if y == 2 else "light_blue_terracotta")
paper(41, 1, 25, 50, 6, 25, lambda x, y, z: "wood" if y == 1 else MARBLE if x % 4 == 1 or y == 6 else "yellow_terracotta" if y == 2 else "light_blue_terracotta")
paper(39, 1, 13, 51, 6, 24, lambda x, y, z: "wood" if y < 3 else "red_terracotta")
for floor in (7, 12, 17):
    for a, b in ((14, 17), (38, 41)):
        paper(a, floor + 1, 12, b, floor + 1, 43, lambda x, y, z: "wood")
        paper(a, floor + 4, 12, b, floor + 4, 43, lambda x, y, z: "wood_beam[axis=z]")
        paper(a, floor + 1, 12, b, floor + 4, 13, lambda x, y, z: "wood")
for floor in FLOORS[:4]:                                            # A dado of wood wherever nothing better was found
    paper(0, floor + 1, 0, 55, floor + 1, 55, lambda x, y, z: "wood")
paper(17, 6, 12, 38, 6, 33, lambda x, y, z: "wood")

d.save()
