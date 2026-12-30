"""Ferry of the damned: the terminal where the dead arrive by boat.

  North    harbour master's tower with the soul fire | tusks and a footbridge over the sea gate | boat shed with its slip
  Middle   arrivals hall: health check, pens, desks | the ferry in her lava basin | gallows cranes, twin warehouses
  South    hall doors, change office | the skull of the prow over the dock head, toll gate with two coins | counting house

The dead walk off the ferry into the hall, through the pens, past the desks, and pay at the toll gate. x 40 is the axis.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("lava_docks", "Ferry of the damned", world="nether")
CX = 40

BONE, BONE_X, BONE_Z = "bone_block[axis=y]", "bone_block[axis=x]", "bone_block[axis=z]"
HULL, HULL_2 = "smooth_basalt", "polished_basalt[axis=z]"
ROBE, ROBE_2, ROBE_3 = "black_concrete", "blackstone", "deepslate_tiles"
BARS, CHAIN = "iron_bars", "iron_chain[axis=y]"
LAMP = "redstone_lamp"
SOUL = "soul_lantern[hanging=true]"
SOUL_UP = "soul_lantern[hanging=false]"
PANE = "red_stained_glass_pane"
RAIL = "nether_brick_fence"


# ------------------------------------------------------------------------------------------------ Tools

def face(side, plane):
    """A pen for one facade: put(along, layer, out, block); out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    """The low and the high end of a facade."""
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def checker(one, two, size=1):
    return lambda x, y, z: one if (x // size + z // size) % 2 else two


def mix(*blocks):
    return lambda x, y, z: blocks[(x * 7 + y * 5 + z * 3 + (x * z) % 5) % len(blocks)]


def lancet(side, plane, a, half, y1, y2, glass=PANE, frame=True, sill=True):
    """A pointed window or doorway, 2 * half + 1 wide; y2 is the last layer at full width."""
    put = face(side, plane)
    low, high = ends(side)
    for i in range(-half, half + 1):
        top = y2 + (half - abs(i)) * (2 if half < 3 else 1)
        for y in range(y1, top + 1):
            put(a + i, y, 0, glass)
        if glass == "air":
            for y in range(y1, top + 1):
                d.clear(*((plane, y, a + i) if SIDES[side][0] else (a + i, y, plane)) * 2)
        if frame:
            put(a + i, top + 1, 1, "trim")
            put(a + i, top + 2, 1, stairs("trim", high if i < 0 else low) if i else "trim")
        if sill:
            put(a + i, y1 - 1, 1, slab("trim", top=True))
    if frame:
        for i in (-half - 1, half + 1):
            for y in range(y1, y2 + 1):
                put(a + i, y, 1, "trim_wall")
            put(a + i, y2 + 1, 1, "trim")


def spike(x, y, z, height, base="trim", thin="trim_wall"):
    """A pinnacle."""
    d.set(x, y, z, base)
    d.box(x, y + 1, z, x, y + height - 1, z, thin)


def tube(points, r1, r2, block, only=None):
    """A thick line through these points that tapers from r1 to r2."""
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total, done = sum(lengths), 0
    for (a, b), length in zip(zip(points, points[1:]), lengths):
        steps = max(1, int(length * 3))
        for i in range(steps + 1):
            t = i / steps
            r = r1 + (r2 - r1) * (done + length * t) / total
            px, py, pz = (a[k] + (b[k] - a[k]) * t for k in range(3))
            if r <= 0.55:
                at = round(px), round(py), round(pz)
                if only is None or only(*at):
                    d.set(*at, block)
                continue
            for x in range(math.floor(px - r), math.ceil(px + r) + 1):
                for y in range(math.floor(py - r), math.ceil(py + r) + 1):
                    for z in range(math.floor(pz - r), math.ceil(pz + r) + 1):
                        if (x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2 <= r * r and (only is None or only(x, y, z)):
                            d.set(x, y, z, block)
        done += length


def curve(*points, steps=16):
    """Points along a Bezier curve."""
    result = []
    for i in range(steps + 1):
        t, line = i / steps, list(points)
        while len(line) > 1:
            line = [tuple(a[k] + (b[k] - a[k]) * t for k in range(3)) for a, b in zip(line, line[1:])]
        result.append(line[0])
    return result


def curved_roof(ridge, lo, hi, n1, n2, y, heights, gable=None, material="roof"):
    """A roof that grows steeper towards the ridge. heights[i] is where column i from the eaves starts."""
    low, high = ("south", "north") if ridge == "x" else ("east", "west")
    put = (lambda c, h, n, b: d.set(n, h, c, b)) if ridge == "x" else (lambda c, h, n, b: d.set(c, h, n, b))
    half = (hi - lo) // 2
    for i in range(half + 1):
        bottom = y + heights[i]
        top = y + (heights[i + 1] - 1 if i + 1 < len(heights) and i < half else heights[i])
        top = max(top, bottom)
        for n in range(n1, n2 + 1):
            for c, side in ((lo + i, low), (hi - i, high)):
                for h in range(bottom, top):
                    put(c, h, n, material)
                put(c, top, n, stairs(material, side) if lo + i < hi - i else material)
        if gable:
            for n in (n1 + 1, n2 - 1):
                for c in range(lo + i + 1, hi - i):
                    for h in range(bottom, top + 1):
                        put(c, h, n, gable)
    return y + heights[half]


def bench(x1, z1, x2, z2, facing, y=1, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def lamppost(x, z, y=1):
    """A bent bone with a lantern in its claw."""
    d.set(x, y, z, "trim")
    d.box(x, y + 1, z, x, y + 4, z, "trim_wall")
    d.set(x, y + 5, z, "trim")
    for side, (a, b) in SIDES.items():
        d.set(x + a, y + 5, z + b, stairs("trim", opposite(side), top=True))
    for a, b in ((1, 0), (-1, 0)):
        d.set(x + a, y + 4, z + b, SOUL)
    d.set(x, y + 6, z, "trim_wall")


# ------------------------------------------------------------------------------------------------ Ground and lava

d.box(0, 0, 0, 79, 0, 79, "cobbles")
d.box(0, 0, 70, 79, 0, 79, "paving")
d.box(0, 0, 0, 1, 0, 79, "paving")
d.box(78, 0, 0, 79, 0, 79, "paving")
d.box(0, 0, 0, 79, 0, 0, "paving")


def is_lava(x, z):
    if 28 <= x <= 52 and 5 <= z <= 54:
        corner = min(x - 28, 52 - x) + min(z - 5, 54 - z)
        return corner >= 3
    return 33 <= x <= 47 and 2 <= z <= 5 or 53 <= x <= 62 and 9 <= z <= 13


for x in range(26, 65):
    for z in range(1, 58):
        if is_lava(x, z):
            d.set(x, 0, z, "air")
            d.box(x, -3, z, x, -1, z, "lava")
            d.set(x, -4, z, "foundation")
        elif any(is_lava(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            d.set(x, 0, z, "trim")
            d.box(x, -4, z, x, -1, z, "foundation")


# Lanes across the cobbles: a road for carts, and a red line that every arrival has to follow
for z in range(20, 64):
    for x in (59, 60):
        d.set(x, 0, z, "road")
d.box(22, 0, 62, 60, 0, 63, "road")
d.box(18, 0, 20, 26, 0, 21, "paving")
d.box(14, 0, 9, 26, 0, 11, "paving")
d.box(22, 0, 32, 26, 0, 35, "paving")
d.box(9, 0, 62, 24, 0, 65, "paving")
for x in range(21, 27):
    d.set(x, 0, 33, "red_nether_bricks")
for z in range(62, 65):
    d.set(12, 0, z, "red_nether_bricks")
for x in range(12, 41):
    d.set(x, 0, 64 if x < 27 else 63, "red_nether_bricks")
d.box(27, 0, 63, 27, 0, 64, "red_nether_bricks")
d.box(40, 0, 63, 40, 0, 72, "red_nether_bricks")

# ------------------------------------------------------------------------------------------------ The ferry

STERN, BOW, DECK, HIGH = 8, 52, 5, 8


def half_beam(y, z):
    """Half the width of the hull here, or -1 beyond the stem and the stern."""
    end = BOW - 3.5 + 0.55 * min(y, 8)
    if z > end or z < STERN:
        return -1
    fore = 1 - max(0, (z - end + 15) / 15) ** 2.1
    aft = math.sqrt(1 - (max(0, 16 - z) / 9.5) ** 2)
    bilge = {-3: 0.6, -2: 0.8, -1: 0.92}.get(y, 1)
    return (6.2 + 0.09 * max(0, y)) * bilge * fore * aft


def hull(x, y, z):
    w = half_beam(y, z)
    return w >= 0 and abs(x - CX) <= max(w, 0.4)


def deck(z):
    return HIGH if z >= 43 or z <= 21 else DECK


for z in range(STERN, BOW + 3):
    for y in range(-3, HIGH + 2):
        for x in range(CX - 8, CX + 9):
            if not hull(x, y, z) or y > deck(z) + 1:
                continue
            edge = any(not hull(x + a, y, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
            if edge:
                d.set(x, y, z, "blackstone" if y == 1 else HULL if y < deck(z) + 1 else "polished_blackstone")
            elif y < 0:
                d.set(x, y, z, HULL)
            elif y == 0:
                d.set(x, y, z, "wood")
            elif y == deck(z):
                d.set(x, y, z, log("wood_beam", "z") if x % 3 == 1 else "wood")
            else:
                d.clear(x, y, z, x, y, z)
for z in (21, 43):                                                  # Bulkheads where the raised decks begin
    for x in range(CX - 6, CX + 7):
        for y in range(DECK + 1, HIGH):
            if hull(x, y, z) and d.get(x, y, z) is None:
                d.set(x, y, z, HULL)
for side in (-1, 1):                                                # Steps up to both raised decks
    for i in range(3):
        for w in (3, 4):
            for z, facing in ((22 + 2 - i, "north"), (42 - 2 + i, "south")):
                d.set(CX + side * w, DECK + 1 + i, z, stairs("wood", facing))
                if i:
                    d.set(CX + side * w, DECK + i, z, "wood")
    for w in (3, 4):
        for z in (21, 43):
            d.set(CX + side * w, HIGH, z, "wood")

RIBS = range(12, 46, 4)
for z in RIBS:
    w = half_beam(DECK, z)
    for side in (-1, 1):
        for y in range(0, DECK + 2):                                # Over the planking
            d.set(round(CX + side * (half_beam(y, z) + 0.7)), y, z, BONE)
        if z < 24:
            continue
        wide = w + 2.2
        points = []
        for i in range(17):                                         # And on over the deck, like fingers about to close
            a = math.radians(-16 + 88 * i / 16)
            points.append((CX + side * wide * math.cos(a), 8.5 + 9.5 * math.sin(a), z - 0.5 * i / 16))
        tube([(CX + side * (w + 0.7), DECK + 1, z)] + points, 0.5, 0.4, BONE)
OARS = (15, 19, 23, 27, 31, 35, 39)


def gangway(z1, z2, side):
    """Steps from the quay up to the deck; on side -1 from the west."""
    facing = "east" if side < 0 else "west"
    for i in range(5):
        x = CX + side * (12 - i)
        for z in range(z1, z2 + 1):
            d.set(x, 1 + i, z, stairs("wood", facing))
            d.set(x, i, z, stairs("wood", opposite(facing), top=True) if i else log("wood_beam", "x"))
        for z in (z1 - 1, z2 + 1):
            d.set(x, 1 + i, z, log("wood_beam", "x"))
            d.set(x, 2 + i, z, "wood_fence")
    x = CX + side * 7
    for z in range(z1, z2 + 1):
        d.set(x, DECK, z, "wood")
        d.clear(x, DECK + 1, z, x, DECK + 3, z)
        d.set(CX + side * 6, DECK, z, "wood")
        d.clear(CX + side * 6, DECK + 1, z, CX + side * 6, DECK + 1, z)


for z in OARS:
    for side in (-1, 1):
        if side < 0 and z == 35 or side > 0 and z == 31:
            continue                                                # The gangways lie here
        w = round(half_beam(3, z))
        d.set(CX + side * w, 3, z, "wood_beam[axis=x]")
        for i, y in enumerate((3, 2, 1, 0)):
            d.set(CX + side * (w + 1 + i), y, z, "wood_beam[axis=x]")
        d.set(CX + side * (w + 5), -1, z, "wood")
        d.set(CX + side * (w + 5), 0, z, "wood")
gangway(33, 34, -1)
gangway(29, 30, 1)

# ---- The skull of the prow, looking down on whoever leaves

SK = 51


def skull(x, y, z):
    """How deep inside the bone this is; 0 or less is outside."""
    brain = 1 - math.hypot((x - CX) / 6.0, (y - 15) / 5.0, (z - SK) / 5.2)
    t = (z - SK) / 11
    snout = -1
    if 0 <= t <= 1:
        snout = 1 - max(abs(x - CX) / (3.6 - 1.4 * t), abs(y - (12.4 - 1.6 * t)) / (2.7 - 0.9 * t))
    return max(brain, snout + 0.02)


def socket(x, y, z):
    return z >= SK + 1 and math.hypot((abs(x - CX) - 3.9) / 1.9, (y - 15) / 1.9) <= 1


for x in range(CX - 7, CX + 8):
    for y in range(8, 21):
        for z in range(SK - 6, SK + 13):
            if skull(x, y, z) > 0:
                inner = all(skull(x + a, y + b, z + c) > 0 for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                if socket(x, y, z):
                    d.clear(x, y, z, x, y, z)
                elif not inner:
                    d.set(x, y, z, BONE_Z if z > SK + 2 else BONE)
                elif y > HIGH:
                    d.clear(x, y, z, x, y, z)
for x in range(CX - 4, CX + 5):                                     # A floor in the brain, one step above the fore deck
    for z in range(SK - 4, SK + 4):
        if skull(x, 11, z) > 0:
            d.set(x, 9, z, "wood")
            if abs(x - CX) < 4:
                d.clear(x, 10, z, x, 12, z)
d.box(CX - 1, 10, SK - 6, CX + 1, 12, SK - 3, "air")
d.clear(CX - 1, 10, SK - 6, CX + 1, 12, SK - 3)
d.box(CX - 1, 9, SK - 6, CX + 1, 9, SK - 3, "wood")
for side in (-1, 1):
    # Eyes: deep sockets under a heavy brow, with soul fire in them
    for out in (3, 4, 5):
        for z in range(SK + 2, SK + 5):
            if skull(CX + side * out, 13, z) > 0:
                d.set(CX + side * out, 13, z, BONE_Z)
        d.set(CX + side * out, 13, SK + 2, "soul_soil" if out < 5 else BONE)
        if out < 5:
            d.set(CX + side * out, 14, SK + 2, "soul_fire")
        for z in (SK + 3, SK + 4):
            d.set(CX + side * out, 17, z, BONE_Z if out < 5 or z == SK + 3 else None)
    d.set(CX + side * 2, 17, SK + 5, BONE_Z)
    d.set(CX + side * 2, 12, SK + 9, "black_concrete")              # Nostrils
    d.set(CX + side * 2, 12, SK + 10, "black_concrete")
    for z in range(SK + 4, SK + 12, 2):                             # Upper teeth
        t = (z - SK) / 11
        x = CX + side * round(3.6 - 1.4 * t - 0.7)
        y = round(12.4 - 1.6 * t - 2.7 + 0.9 * t)
        d.set(x, y, z, BONE)
        d.set(x, y - 1, z, BONE)
    # Horns that sweep back and up
    tube(curve((CX + side * 5, 17, SK - 1), (CX + side * 12, 16, SK - 4), (CX + side * 14, 23, SK - 7), (CX + side * 11, 29, SK - 2)), 1.7, 0.4, "blackstone")
d.box(CX - 1, 10, SK + 11, CX + 1, 10, SK + 11, BONE_X)
for x, y in ((CX, 12), (CX - 1, 11), (CX + 1, 11), (CX, 11)):       # The hole where a nose was
    if d.get(x, y, SK + 11):
        d.set(x, y, SK + 11, "black_concrete" if (x, y) != (CX, 11) else BONE)
for x in (CX - 1, CX + 1):
    d.set(x, 9, SK + 11, "trim_wall")
# The lower jaw hangs open and holds the bow lantern
for z in range(SK + 1, SK + 10):
    t = (z - SK - 1) / 9
    w = round(3.6 - 1.7 * t)
    y = round(8.4 - 2.2 * t)
    for x in range(CX - w, CX + w + 1):
        d.set(x, y, z, BONE_Z)
        if abs(x - CX) == w:
            d.set(x, y + 1, z, "trim_wall" if z % 2 else BONE if t < 0.3 else None)
d.set(CX, 10, SK + 8, CHAIN)
d.set(CX, 9, SK + 8, SOUL)
d.set(CX, 7, SK + 6, "soul_soil")
d.set(CX, 8, SK + 6, "soul_fire")

# ------------------------------------------------------------------------------------------------ The ferryman

FZ = 14                                                             # Where he stands


def cloth(x, y, z):
    """Folds of a black robe."""
    a = math.atan2(z - FZ, x - CX)
    fold = math.sin(a * 9 + math.sin(y * 0.2) * 1.3)
    return ROBE_3 if fold > 0.45 else ROBE_2 if fold < -0.7 else ROBE


def robe(y):
    """Centre, half width and half depth of the figure at this height."""
    if y <= 28:
        t = (y - 5) / 23
        return FZ + 0.6 * t, 8.6 - 2.8 * t ** 0.7, 7 - 1.8 * t ** 0.8
    t = min(1, (y - 28) / 8)
    if y <= 36:
        return FZ + 0.6 + 1.2 * t, 5.8 + 2.6 * math.sin(t * math.pi * 0.6), 5.2 - 0.3 * t
    t = (y - 36) / 4
    return FZ + 1.8 + 0.6 * t, 8.2 - 4.2 * t, 4.9 - 0.7 * t


def in_robe(x, y, z, less=0.0):
    cz, w, l = robe(y)
    return math.hypot((x - CX) / (w - less), (z - cz) / (l - less)) <= 1


for y in range(5, 41):
    for x in range(CX - 10, CX + 11):
        for z in range(4, 26):
            if in_robe(x, y, z):
                if not in_robe(x, y, z, 1.0):
                    if y >= HIGH or not hull(x, y, z):
                        d.set(x, y, z, cloth)
                elif y > HIGH:
                    d.clear(x, y, z, x, y, z)


def hood(x, y, z):
    """The cowl: a leaning egg."""
    cz = FZ + 3 + (y - 44) * -0.1
    peak = max(0, y - 48) * 0.35                                    # Pinched towards the top
    return math.hypot((x - CX) / (6.2 - peak), (y - 44) / 8.2, (z - cz) / 6.2) <= 1


def mouth(x, y, z, r=1.0):
    """The opening of the cowl, with nothing in it but dark and two eyes."""
    return z > FZ + 5 and math.hypot((x - CX) / (4.1 * r), (y - (43.4 + (0.8 if y > 43 else 0))) / (5.6 * r)) <= 1


for x in range(CX - 7, CX + 8):
    for y in range(36, 54):
        for z in range(6, 26):
            if hood(x, y, z):
                shell = any(not hood(x + a, y + b, z + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                if mouth(x, y, z):
                    d.clear(x, y, z, x, y, z)
                elif shell and (y > 40 or not in_robe(x, y, z)):
                    d.set(x, y, z, "gilded_blackstone" if mouth(x, y, z, 1.28) and z > FZ + 6 else cloth)
                elif y > 40:
                    d.clear(x, y, z, x, y, z)
tube(curve((CX, 50, FZ + 1), (CX, 53, FZ - 2), (CX, 52, FZ - 6)), 2.0, 0.5, cloth)

# Rooms inside him, one over the other
ROOMS = (8, 14, 20, 26, 33, 40)
for f in ROOMS[1:]:
    for x in range(CX - 8, CX + 9):
        for z in range(5, 24):
            if in_robe(x, f, z, 1.0) and (f < 40 or hood(x, f, z)):
                d.set(x, f, z, "wood" if f != 40 else "polished_blackstone")
for f, g, x, z in zip(ROOMS, ROOMS[1:], (CX, CX, CX + 2, CX, CX + 2), (10, 10, 11, 12, 13)):   # Ladders up his spine
    d.box(x, f + 1, z, x, g, z, "ladder[facing=south]")
    d.box(x, f + 1, z - 1, x, g, z - 1, ROBE_2)
for y in range(41, 47):                                             # The void of the face, a step behind the eyes
    for x in range(CX - 4, CX + 5):
        if hood(x, y, FZ + 5) and d.get(x, y, FZ + 5) is None and not (abs(x - CX) in (2,) and y == 44) and not (x == CX and y < 43):
            d.set(x, y, FZ + 5, "black_concrete")
for y in range(47, 51):
    for x in range(CX - 4, CX + 5):
        if hood(x, y, FZ + 5) and d.get(x, y, FZ + 5) is None:
            d.set(x, y, FZ + 5, "black_concrete")
for side in (-1, 1):                                                # Two blue flames for eyes
    for out in (1, 2):
        d.set(CX + side * out, 43, FZ + 6, "soul_soil")
        d.set(CX + side * out, 44, FZ + 6, "soul_fire")
        d.set(CX + side * out, 44, FZ + 5, "black_concrete" if out == 1 else None)
d.box(CX - 1, 9, FZ + 5, CX + 1, 12, FZ + 9, "air")                  # The robe parts at the hem: his front door
for y in range(9, 14):
    for x in (CX - 2, CX + 2):
        for z in range(FZ + 5, FZ + 8):
            if d.get(x, y, z):
                d.set(x, y, z, "gilded_blackstone")
d.box(CX - 1, 8, FZ + 5, CX + 1, 8, FZ + 8, "wood")

d.box(CX, 41, FZ + 5, CX, 42, FZ + 5, RAIL)                         # A slit to look down through, not to fall through

# His left arm: a sleeve you can walk through, and a palm that waits for a coin
HAND = CX + 8


def sleeve(x, y, z, less=0.0):
    t = (z - 14) / 16
    if not 0 <= t <= 1:
        return False
    cx = HAND - 1.6 * (1 - t)
    r = 2.6 + 1.3 * t
    drop = 2.6 + 3.6 * t * t                                        # Wide cuffs hang low
    up = y - 28.4 + 0.0 * t
    return math.hypot((x - cx) / (r - less), up / ((3.3 if up > 0 else drop) - less)) <= 1


for x in range(HAND - 6, HAND + 6):
    for y in range(20, 34):
        for z in range(14, 31):
            if sleeve(x, y, z) and not in_robe(x, y, z, 0.5):
                if y <= 26 and sleeve(x, y, z, 1.0):
                    d.set(x, y, z, "wood" if y == 26 else ROBE) if y >= 25 else None
                elif not sleeve(x, y, z, 1.0):
                    d.set(x, y, z, "gilded_blackstone" if z == 30 else cloth)
                else:
                    d.clear(x, y, z, x, y, z)
d.box(HAND - 5, 27, 14, HAND - 1, 29, 16, "air")                     # From the shoulder into the sleeve
d.box(HAND - 5, 26, 14, HAND - 1, 26, 16, "wood")
for z in range(27, 38):                                             # Wrist and palm
    w = 1 if z < 31 else 3
    d.box(HAND - w, 26, z, HAND + w, 26, z, BONE_Z)
    if z >= 31:
        d.box(HAND - w + 1, 25, z, HAND + w - 1, 25, z, BONE_Z)
for x, reach in ((HAND - 3, 1), (HAND - 1, 3), (HAND + 1, 3), (HAND + 3, 2)):   # Fingers, half closed
    tube([(x, 26, 38), (x, 26, 38 + reach), (x, 28, 40 + reach), (x, 31, 39 + reach)], 0.5, 0.4, BONE_Z)
tube([(HAND - 3, 26, 32), (HAND - 5, 27, 33), (HAND - 6, 29, 35), (HAND - 5, 31, 36)], 0.5, 0.4, BONE)
for x, z, block in ((HAND - 2, 37, "gold_block"), (HAND - 1, 37, "gold_block"), (HAND, 37, "raw_gold_block"), (HAND + 1, 37, "gold_block"), (HAND + 2, 37, "gold_block"),
                    (HAND + 2, 36, "gold_block"), (HAND + 1, 36, "gold_block"), (HAND - 2, 36, "light_weighted_pressure_plate"), (HAND + 2, 35, "light_weighted_pressure_plate"),
                    (HAND, 35, "light_weighted_pressure_plate"), (HAND - 1, 33, "light_weighted_pressure_plate")):
    d.set(x, 27, z, block)
d.set(HAND + 1, 28, 37, "gold_block")
d.set(HAND, 28, 37, "light_weighted_pressure_plate")
d.set(HAND + 2, 28, 37, "light_weighted_pressure_plate")

# His right arm holds the oar, as tall as a house, with its blade in the lava
tube([(CX - 6, 34, 16), (CX - 10, 31, 20), (CX - 11, 30, 25)], 3.0, 3.4, cloth, lambda x, y, z: not in_robe(x, y, z))
d.box(CX - 12, 28, 27, CX - 10, 32, 28, BONE_Z)
for y in (28, 30, 32):                                              # Finger bones round the shaft
    d.box(CX - 12, y, 29, CX - 10, y, 30, BONE_X)
d.box(CX - 11, 0, 29, CX - 11, 50, 29, "wood_beam[axis=y]")
d.box(CX - 11, -3, 28, CX - 11, 4, 30, "wood")
d.box(CX - 11, 50, 29, CX - 11, 51, 29, "trim")                     # A lantern on a crook at the top
d.box(CX - 11, 52, 30, CX - 11, 52, 32, "trim")
d.set(CX - 11, 51, 30, stairs("trim", "north", top=True))
d.set(CX - 11, 51, 32, CHAIN)
d.set(CX - 11, 50, 32, SOUL)

for x in (CX - 2, CX, CX + 2):                                      # Lit windows in the stern
    d.box(x, 2, STERN, x, 3, STERN, "shroomlight")
    d.set(x, 4, STERN, "blackstone")
d.box(CX - 3, 6, STERN, CX + 3, 6, STERN, BONE_X)

# ---- On board

d.flight(CX - 1, 1, 41, "north", 5, 2)                              # Down to the rowers
for x in (CX - 2, CX + 1):
    d.box(x, DECK + 1, 38, x, DECK + 1, 41, RAIL)
for z in (*range(14, 43, 4),):                                      # Rowing benches, with chains but no names
    for side in (-1, 1):
        for out in (3, 4, 5):
            if d.get(CX + side * out, 1, z) is None and abs(half_beam(1, z)) > out:
                d.set(CX + side * out, 1, z, stairs("polished_blackstone", "north"))
        if half_beam(1, z) > 5:
            d.set(CX + side * 5, 2, z + 1, "wood_beam[axis=x]")
            d.set(CX + side * 4, 2, z + 1, "wood_fence")
            d.set(CX + side * 4, 1, z + 1, "wood_fence")
            d.set(CX + side * 3, 1, z + 1, CHAIN)
for y, z in ((7, 17), (4, 25), (4, 33), (7, 45)):
    d.set(CX, y, z, SOUL)
# The drummer sat at the stern; the drum is a skull
d.set(CX, 1, 13, BONE)
d.set(CX, 2, 13, "wither_skeleton_skull[rotation=8]")
d.set(CX, 1, 11, stairs("wood", "north"))
d.set(CX - 2, 1, 11, "chiseled_nether_bricks")
d.loot(CX, 1, 36, "kitchen", "south")                               # Fore peak: the galley, one pot for two hundred
d.set(CX - 2, 1, 45, "cauldron")
d.set(CX - 3, 1, 44, "smoker[facing=east]")
d.set(CX + 2, 1, 45, "nether_wart_block")
d.set(CX + 3, 1, 44, "nether_wart_block")
d.set(CX + 2, 2, 45, "brown_mushroom")

for z in (36, 38, 40):                                              # Steerage: backless benches behind bars
    d.box(CX + 3, DECK + 1, z, CX + 5, DECK + 1, z, slab("wood"))
d.box(CX + 2, DECK + 1, 35, CX + 2, DECK + 2, 41, BARS)
d.clear(CX + 2, DECK + 1, 38, CX + 2, DECK + 2, 39)
d.box(CX + 2, DECK + 1, 35, CX + 5, DECK + 2, 35, BARS)
for z in (36, 38, 40):
    d.box(CX - 5, DECK + 1, z, CX - 4, DECK + 1, z, slab("wood"))
# First class: two seats, a parasol, a bucket, and a chain to keep the others out
for x in (CX - 5, CX - 3):
    d.set(x, DECK + 1, 26, stairs("quartz", "north"))
d.set(CX - 4, DECK + 1, 26, "wood_fence")
d.box(CX - 4, DECK + 2, 26, CX - 4, DECK + 3, 26, "wood_fence")
d.box(CX - 5, DECK + 4, 25, CX - 3, DECK + 4, 27, slab("crimson"))
d.set(CX - 4, DECK + 4, 26, "nether_wart_block")
d.set(CX - 4, DECK + 5, 26, slab("crimson"))
d.box(CX - 6, DECK, 25, CX - 2, DECK, 28, lambda x, y, z: "red_nether_bricks" if (x + z) % 2 else "polished_blackstone" if hull(x, y + 1, z) else None)
d.set(CX - 2, DECK + 1, 25, "gilded_blackstone")
d.set(CX - 2, DECK + 1, 28, "gilded_blackstone")
d.box(CX - 2, DECK + 1, 26, CX - 2, DECK + 1, 27, "iron_chain[axis=z]")
d.set(CX - 5, DECK + 1, 28, "cauldron")
d.set(CX + 5, DECK + 1, 26, "wood_fence")                           # Life rings: three
d.set(CX + 5, DECK + 2, 26, "quartz_slab[type=bottom]")
d.box(CX + 5, DECK + 1, 27, CX + 5, DECK + 2, 27, "wood")
for z in (24, 25):
    d.set(CX + 5, DECK + 1, z, "red_nether_bricks" if z == 24 else "smooth_quartz")
d.box(CX - 1, DECK + 1, 24, CX - 1, DECK + 2, 24, "wood_fence")     # The bell
d.box(CX + 1, DECK + 1, 24, CX + 1, DECK + 2, 24, "wood_fence")
d.box(CX - 1, DECK + 3, 24, CX + 1, DECK + 3, 24, "wood")
d.set(CX, DECK + 2, 24, "bell[attachment=ceiling,facing=south]")
d.set(CX, HIGH + 1, 45, "lodestone")                                # Capstan on the fore deck
d.set(CX - 1, HIGH + 1, 45, None)
# The nest in the skull
d.set(CX + 2, 10, SK - 1, stairs("wood", "west"))
d.set(CX - 2, 10, SK - 2, "wood")
d.set(CX - 2, 11, SK - 2, "candle[candles=2,lit=true]")
d.set(CX, 10, SK + 3, "chiseled_nether_bricks")
d.set(CX, 11, SK + 3, "skeleton_skull[rotation=8]")
d.loot(CX + 2, 10, SK - 3, "treasure", "west")

# ---- At home with the ferryman. Parlour: a chair by the fire, slippers, a kettle
d.box(CX - 6, 8, 10, CX + 6, 8, 18, lambda x, y, z: checker("red_nether_bricks", "polished_blackstone")(x, y, z) if in_robe(x, y, z, 1.0) else None)
d.box(CX - 6, 9, 14, CX - 6, 11, 16, lambda x, y, z: "polished_blackstone_bricks")
d.set(CX - 6, 9, 15, "soul_campfire[lit=true,facing=east]")
d.clear(CX - 6, 10, 15, CX - 6, 10, 15)
d.set(CX - 4, 9, 14, stairs("wood", "east"))
d.set(CX - 4, 9, 17, "wood_fence")
d.set(CX - 4, 10, 17, "brewing_stand")
d.set(CX + 5, 9, 14, "smooth_quartz")
d.set(CX + 5, 10, 14, "flower_pot")
d.set(CX + 5, 9, 15, "potted_wither_rose")
d.set(CX + 5, 9, 13, "cauldron")
d.set(CX + 4, 9, 11, "wood")
d.set(CX + 4, 10, 11, "wood_pressure_plate")
d.loot(CX + 3, 9, 10, "kitchen", "south")
d.set(CX, 13, 15, SOUL)
# Bedroom: a coffin that is a little too short, and one good coat
d.box(CX + 2, 15, 12, CX + 3, 15, 16, "wood")
d.box(CX + 2, 16, 13, CX + 3, 16, 16, slab("red_nether_brick"))
d.box(CX + 2, 16, 12, CX + 3, 16, 12, slab("smooth_quartz"))
d.box(CX - 4, 15, 12, CX - 4, 17, 13, "wood")
d.set(CX - 4, 15, 15, "wood")
d.set(CX - 4, 16, 15, "candle[candles=3,lit=true]")
d.loot(CX - 3, 15, 17, "home", "north")
d.set(CX, 19, 15, SOUL)
# The savings of an eternity
for x, z, h in ((CX - 4, 14, 1), (CX - 4, 15, 2), (CX - 4, 16, 1), (CX - 3, 17, 2), (CX - 3, 16, 1), (CX - 2, 18, 1), (CX + 3, 16, 1), (CX + 3, 17, 2), (CX + 2, 18, 1), (CX + 4, 15, 1)):
    if in_robe(x, 21, z, 1.0):
        d.box(x, 21, z, x, 20 + h, z, "gold_block" if (x + z) % 3 else "raw_gold_block")
for x, z in ((CX - 1, 17), (CX + 1, 17), (CX - 3, 15), (CX + 3, 14)):
    d.set(x, 21, z, "light_weighted_pressure_plate")
d.loot(CX, 21, 18, "treasure", "north")
d.set(CX, 25, 15, SOUL)
d.set(CX - 3, 27, 14, "lectern[facing=east,has_book=false]")         # Where he keeps count before he reaches out
d.set(CX - 3, 27, 16, "wood")
d.set(CX - 3, 28, 16, "candle[candles=1,lit=true]")
d.set(CX, 32, 15, SOUL)
d.box(CX - 4, 34, 17, CX - 3, 35, 18, lambda x, y, z: "chiseled_bookshelf[facing=north]" if in_robe(x, y, z, 1.0) else None)
d.set(CX + 4, 34, 16, "wood")
d.set(CX + 4, 35, 16, "iron_chain[axis=y]")
d.loot(CX + 4, 34, 15, "books", "west")
d.loot(CX - 3, 41, 16, "treasure", "east")

# ------------------------------------------------------------------------------------------------ Quays

for z in range(8, 52, 4):                                           # Bollards and chains along the edges
    for x in (27, 53):
        if x == 53 and 6 <= z <= 16:
            continue
        d.set(x, 1, z, "trim_wall")
        for i in (1, 2, 3):
            if (x, z + i) not in [(27, 33), (27, 34), (53, 29), (53, 30)] and z + i < 52:
                d.set(x, 1, z + i, "iron_chain[axis=z]")
for x in range(31, 50, 3):
    d.set(x, 1, 55, "trim_wall")
    for i in (1, 2):
        if x + i <= 49:
            d.set(x + i, 1, 55, "iron_chain[axis=x]")
d.box(32, 1, 1, 48, 1, 1, "trim_wall")                              # The sea gate, shut
for x in range(32, 49, 4):
    d.set(x, 1, 1, "trim")
    d.set(x, 2, 1, SOUL_UP)
d.box(33, 0, 1, 47, 0, 1, "polished_blackstone")

# Two tusks over the sea gate
for side in (-1, 1):
    x = CX + side * 11
    points = curve((x, 0, 3), (x + side * 9, 12, 3), (x + side * 5, 30, 3), (x - side * 7, 34, 3), steps=24)
    tube(points, 2.5, 0.5, lambda a, y, b: "accent" if y % 6 == 3 and y < 28 else "trim")
    d.box(x - 3, 1, 1, x + 3, 2, 4, lambda a, y, b: "foundation" if not is_lava(a, b) else None)
    d.box(x - 3, 3, 1, x + 3, 3, 4, lambda a, y, b: slab("trim") if d.get(a, 3, b) is None and not is_lava(a, b) else None)
    tip = points[-1]
    d.box(round(tip[0]), 27, 3, round(tip[0]), round(tip[1]) - 1, 3, CHAIN)
    d.box(round(tip[0]) - 1, 24, 2, round(tip[0]) + 1, 26, 4, lambda a, y, b: "shroomlight" if a == round(tip[0]) and b == 3 and y == 25 else BARS if y == 25 else slab("trim", top=y == 24))


# ------------------------------------------------------------------------------------------------ The harbour master's tower

TX, TZ = 8, 9
TF = (0, 5, 10, 15, 20, 25, 30)

d.box(TX - 6, 1, TZ - 6, TX + 6, 2, TZ + 6, lambda x, y, z: "foundation" if abs(x - TX) + abs(z - TZ) <= 9 and (y == 1 or max(abs(x - TX), abs(z - TZ)) < 6) else None)
d.box(TX - 3, 1, TZ - 3, TX + 3, 2, TZ + 3, "air")
d.clear(TX - 3, 1, TZ - 3, TX + 3, 2, TZ + 3)
for y in range(1, 36):
    half = 5 if y <= 8 else 4
    for x in range(TX - half, TX + half + 1):
        for z in range(TZ - half, TZ + half + 1):
            ring = max(abs(x - TX), abs(z - TZ))
            if ring >= 4 and abs(x - TX) + abs(z - TZ) <= half * 2 - (1 if half == 5 else 0):
                corner = abs(x - TX) == abs(z - TZ)
                d.set(x, y, z, "foundation" if y <= 3 else "accent" if corner or y % 10 == 0 else "wall")
for y in range(9, 36):                                              # Buttresses that run up the corners like tendons
    for a in (-1, 1):
        for b in (-1, 1):
            d.set(TX + a * 5, y, TZ + b * 4, "trim" if y < 30 else None)
            d.set(TX + a * 4, y, TZ + b * 5, "trim" if y < 30 else None)
for a in (-1, 1):
    for b in (-1, 1):
        d.box(TX + a * 5, 1, TZ + b * 5, TX + a * 5, 12, TZ + b * 5, "trim")
        spike(TX + a * 5, 13, TZ + b * 5, 4)
for f in TF:
    d.box(TX - 3, f, TZ - 3, TX + 3, f, TZ + 3, "floor" if f else checker("polished_blackstone", "red_nether_bricks"))
SPIN = (("east", -2, -3), ("south", 3, -2), ("west", 2, 3), ("north", -3, 2))
for k, f in enumerate(TF):                                          # Each storey climbs along the next wall
    facing, a, b = SPIN[k % 4]
    if f == TF[-1]:
        break
    d.flight(TX + a, f + 1, TZ + b, facing, 5, 1)
    dx, dz = SIDES[facing]
    ix, iz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    for i in range(0, 4):
        d.set(TX + a + dx * i + ix, f + 6, TZ + b + dz * i + iz, "wood_fence")
for k, f in enumerate(TF):                                          # Slits, two by two, turning with the stairs
    for j, side in enumerate(ORDER):
        plane = {"north": TZ - 4, "south": TZ + 4, "west": TX - 4, "east": TX + 4}[side]
        if f < 10:
            continue
        middle = TX if side in ("north", "south") else TZ
        put = face(side, plane)
        for y in range(f + 2, f + 4):
            put(middle, y, 0, PANE)
        put(middle, f + 4, 1, "trim")
        put(middle, f + 1, 1, slab("trim", top=True))
        put(middle - 1, f + 4, 1, stairs("trim", ends(side)[1], top=True))
        put(middle + 1, f + 4, 1, stairs("trim", ends(side)[0], top=True))
# Lookout: a crown of claws round a bowl of soul fire
d.box(TX - 5, 35, TZ - 5, TX + 5, 35, TZ + 5, "trim")
for side, (dx, dz) in SIDES.items():
    for i in range(-5, 6):
        x, z = TX + dx * 5 + abs(dz) * i, TZ + dz * 5 + abs(dx) * i
        d.set(x, 34, z, stairs("trim", opposite(side), top=True))
        ox, oz = TX + dx * 6 + abs(dz) * i, TZ + dz * 6 + abs(dx) * i
        d.set(ox, 35, oz, stairs("trim", opposite(side), top=True))
        d.set(ox, 36, oz, "trim" if i % 2 else "trim_wall")
        if i % 2:
            d.set(ox, 37, oz, "trim_wall")
d.box(TX - 3, 35, TZ - 3, TX + 3, 35, TZ + 3, "paving_2")
d.box(TX - 3, 31, TZ - 2, TX - 3, 35, TZ - 2, None)
for a in (-1, 1):
    for b in (-1, 1):
        d.box(TX + a * 6, 35, TZ + b * 6, TX + a * 6, 36, TZ + b * 6, "trim")
        tube(curve((TX + a * 6, 36, TZ + b * 6), (TX + a * 8, 44, TZ + b * 8), (TX + a * 3, 50, TZ + b * 3), (TX + a * 1.4, 54, TZ + b * 1.4), steps=20), 0.95, 0.4, "trim", lambda x, y, z: 0 <= x and 0 <= z)
d.box(TX - 1, 36, TZ - 1, TX + 1, 39, TZ + 1, "accent")
d.box(TX - 2, 40, TZ - 2, TX + 2, 40, TZ + 2, "trim")
for side, (dx, dz) in SIDES.items():
    for i in (-1, 0, 1):
        d.set(TX + dx * 2 + abs(dz) * i, 39, TZ + dz * 2 + abs(dx) * i, stairs("trim", opposite(side), top=True))
        d.set(TX + dx * 3 + abs(dz) * i, 40, TZ + dz * 3 + abs(dx) * i, stairs("trim", opposite(side), top=True))
        d.set(TX + dx * 3 + abs(dz) * i, 41, TZ + dz * 3 + abs(dx) * i, slab("trim"))
d.box(TX - 2, 41, TZ - 2, TX + 2, 41, TZ + 2, "soul_soil")
d.box(TX - 1, 42, TZ - 1, TX + 1, 42, TZ + 1, "soul_soil")
for x in range(TX - 2, TX + 3):
    for z in range(TZ - 2, TZ + 3):
        inner = abs(x - TX) < 2 and abs(z - TZ) < 2
        d.set(x, 43 if inner else 42, z, "soul_fire")
d.set(TX, 43, TZ, "soul_soil")
d.set(TX, 44, TZ, "soul_fire")
# The way up through the last floor
facing, a, b = SPIN[2]
d.flight(TX + a, 31, TZ + b, facing, 5, 1)
for i in range(0, 4):
    d.set(TX + a - i, 36, TZ + b - 1, "wood_fence")
    d.set(TX + a - i, 36, TZ + b + 1, "wood_fence")
# Door
d.box(TX + 4, 1, TZ - 1, TX + 6, 3, TZ + 1, "air")
d.clear(TX + 4, 1, TZ - 1, TX + 6, 3, TZ + 1)
d.box(TX + 4, 0, TZ - 1, TX + 6, 0, TZ + 1, "paving_2")
d.box(TX + 5, 4, TZ - 2, TX + 6, 4, TZ + 2, "trim")
d.box(TX + 6, 5, TZ - 1, TX + 6, 5, TZ + 1, slab("trim"))
for z in (TZ - 2, TZ + 2):
    d.box(TX + 6, 1, z, TX + 6, 3, z, "trim")
    d.set(TX + 7, 3, z, SOUL)
    d.set(TX + 7, 4, z, stairs("trim", "west", top=True))
d.set(TX + 6, 3, TZ, "trim_wall")

# Storey by storey: keys, tide tables, a lava gauge, the bed of a man who never slept, the wireless, the long view
d.box(TX + 2, 1, TZ + 2, TX + 2, 2, TZ + 2, "wood")
d.set(TX - 2, 1, TZ + 3, "wood")
d.set(TX - 1, 1, TZ + 3, "wood_shelf[facing=north]")
d.loot(TX - 3, 1, TZ, "tools", "east")
d.set(TX - 3, 1, TZ + 1, "wood")
d.set(TX - 3, 2, TZ + 1, "lantern[hanging=false]")
d.box(TX - 1, 6, TZ, TX + 1, 6, TZ + 1, "wood")                     # Chart table: the lava sea in terracotta
for x, z, c in ((-1, 0, "orange"), (0, 0, "orange"), (1, 0, "black"), (-1, 1, "orange"), (0, 1, "red"), (1, 1, "orange")):
    d.set(TX + x, 6, TZ + z, c + "_terracotta")
d.set(TX, 7, TZ + 1, "candle[candles=2,lit=true]")
d.box(TX - 3, 6, TZ - 1, TX - 3, 8, TZ + 1, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_3_occupied=true]")
d.loot(TX - 1, 6, TZ + 3, "books", "north")
for f, items in ((10, ((-1, 0, "stonecutter[facing=south]"), (0, 0, "wood"), (1, 0, "grindstone[face=floor,facing=north]"), (-3, 3, "cauldron"), (-3, -3, "barrel[facing=up]"))),
                 (15, ((3, 0, "wood"), (3, 1, "wood"), (0, -2, stairs("wood", "south")), (0, 0, "wood_fence"), (-1, 2, "cauldron"))),
                 (20, ((-1, 3, "wood"), (0, 3, "wood"), (1, 3, "wood"), (0, 1, stairs("wood", "south")), (3, 0, "lectern[facing=west]"))),
                 (25, ((3, 3, "cartography_table"), (-3, 3, "barrel[facing=up]"), (0, 0, "respawn_anchor[charges=0]"))),
                 (30, ((0, 3, "wood"), (-1, 0, "wood"), (-1, 1, stairs("wood", "south"))))):
    for x, z, block in items:
        d.set(TX + x, f + 1, TZ + z, block)
d.box(TX + 3, 16, TZ, TX + 3, 16, TZ + 1, "polished_blackstone")     # A stone bed, a skull for a lamp
d.box(TX + 3, 16, TZ + 2, TX + 3, 16, TZ + 2, "smooth_quartz")
d.set(TX, 17, TZ, "candle[candles=1,lit=true]")
d.loot(TX + 3, 16, TZ - 3, "home", "south")
d.set(TX, 22, TZ + 3, "bell[attachment=floor,facing=north]")
d.box(TX - 1, 22, TZ + 3, TX - 1, 22, TZ + 3, "note_block")
d.set(TX + 1, 22, TZ + 3, "candle[candles=3,lit=false]")
d.loot(TX - 3, 26, TZ, "office", "east")
d.set(TX - 1, 32, TZ, "end_rod[facing=south]")                       # The telescope
d.loot(TX - 3, 31, TZ, "treasure", "east")
for f in TF[1:]:
    d.set(TX, f - 1, TZ, SOUL if f % 10 else LAMP)

# ------------------------------------------------------------------------------------------------ The arrivals hall

HX1, HX2, HZ1, HZ2 = 3, 20, 23, 61
PIERS = (24, 30, 36, 42, 48, 54, 60)
BAYS = (27, 33, 39, 45, 51, 57)

d.box(HX1, 0, HZ1, HX2, 0, HZ2, checker("polished_blackstone_bricks", "smooth_basalt", 2))
d.walls(HX1, 1, HZ1, HX2, 12, HZ2, "wall")
d.walls(HX1, 1, HZ1, HX2, 1, HZ2, "foundation")
for side, plane in (("west", HX1), ("east", HX2)):
    put = face(side, plane)
    for z in PIERS:
        for y in range(1, 13):
            put(z, y, 1, "foundation" if y < 3 else "trim" if y in (3, 12) else "accent")
        put(z, 13, 1, "trim")
        for y in range(14, 17):
            put(z, y, 1, "trim_wall")
    for z in BAYS:
        if (side, z) == ("east", 33):
            continue
        lancet(side, plane, z, 1, 3, 7)
        for y in (3, 4, 5, 6, 7, 8, 9):                             # Bars like a comb
            put(z, y, 0, "nether_brick_fence" if y != 5 else BARS)
        for i in (-1, 1):
            put(z + i, 5, 0, BARS)
    for z in range(HZ1, HZ2 + 1):                                   # Teeth under the eaves
        if d.get(plane + SIDES[side][0], 12, z) is None:
            put(z, 12, 1, stairs("trim", opposite(side), top=True))
            if z % 2 == 0 and d.get(plane + SIDES[side][0], 11, z) is None:
                put(z, 11, 1, "trim_wall")
ridge = curved_roof("z", 1, 22, HZ1 - 1, HZ2 + 1, 13, [0, 1, 2, 3, 4, 6, 8, 10, 13, 16, 19], gable="wall")
for x in (HX1 - 1, HX2 + 1):                                        # The pier tops come through the eaves
    for z in PIERS:
        d.set(x, 13, z, "trim")
        d.set(x, 14, z, "trim")
        d.box(x, 15, z, x, 17, z, "trim_wall")
for z in range(HZ1 - 1, HZ2 + 2):                                   # Vertebrae along the ridge
    d.box(11, 32, z, 12, 32, z, "trim" if z % 3 == 0 else slab("trim"))
    if z % 3 == 0:
        d.box(11, 33, z, 12, 33, z, "trim_wall")
        if z % 6 == 0:
            d.box(11, 34, z, 12, 34, z, "trim_wall")
        for x, facing in ((10, "east"), (13, "west")):
            d.set(x, 32, z, stairs("trim", facing, top=True))
for z in (HZ1 - 1, HZ2 + 1):                                        # Horns on the gable ends
    s = 1 if z > 40 else -1
    tube([(11, 32, z), (8, 36, z), (7, 40, z)], 0.9, 0.4, "trim")
    tube([(12, 32, z), (15, 36, z), (16, 40, z)], 0.9, 0.4, "trim")

# The south gable: three doors like open jaws, and over them an eye that never shuts
d.box(9, 1, HZ2, 14, 5, HZ2, "air")
d.clear(9, 1, HZ2, 14, 5, HZ2)
d.box(10, 6, HZ2, 13, 6, HZ2, "air")
d.clear(10, 6, HZ2, 13, 6, HZ2)
d.box(11, 1, HZ2, 12, 6, HZ2, None)
for x in (8, 15):
    d.box(x, 1, HZ2 + 1, x, 6, HZ2 + 1, "trim")
    d.box(x, 1, HZ2 + 2, x, 2, HZ2 + 2, "foundation")
    spike(x, 3, HZ2 + 2, 3)
    d.set(x, 7, HZ2 + 1, "trim")
d.box(9, 6, HZ2 + 1, 9, 7, HZ2 + 1, "trim")
d.box(14, 6, HZ2 + 1, 14, 7, HZ2 + 1, "trim")
d.box(10, 7, HZ2 + 1, 13, 8, HZ2 + 1, "trim")
for x, long in ((9, 1), (10, 2), (11, 1), (12, 1), (13, 2), (14, 1)):  # Teeth over the doorway
    top = 5 if x in (9, 14) else 6
    d.box(x, top - long + 1, HZ2 + 1, x, top, HZ2 + 1, "trim_wall")
for x in (5, 18):
    lancet("south", HZ2, x, 1, 3, 7)
    d.set(x, 5, HZ2, BARS)
EYE = 18
for x in range(3, 21):
    for y in range(12, 25):
        u, v = (x - 11.5) / 6.2, (y - EYE) / 3.7
        lid = u * u + abs(v) ** 1.6
        if lid <= 1:
            r = math.hypot(x - 11.5, y - EYE)
            d.set(x, y, HZ2, "black_concrete" if abs(x - 11.5) < 1 and r < 3.4 else "shroomlight" if r < 2.4 else "orange_stained_glass" if r < 3.6 else "smooth_quartz")
        elif lid <= 1.75:
            d.set(x, y, HZ2 + 1, "trim")
            d.set(x, y, HZ2, "wall")
for x in range(5, 19, 2):                                           # Lashes
    d.set(x, EYE + round(4.2 * max(0, 1 - ((x - 11.5) / 7.4) ** 2) ** 0.62) + 1, HZ2 + 1, "trim_wall")
for z in (HZ1,):
    lancet("north", z, 11, 1, 16, 22)
    lancet("north", z, 7, 1, 3, 6)
    lancet("north", z, 16, 1, 3, 6)

# The east door, where the gangway ends
d.box(HX2, 1, 32, HX2, 4, 34, "air")
d.clear(HX2, 1, 32, HX2, 4, 34)
d.box(HX2, 0, 32, HX2 + 1, 0, 34, "paving_2")
for z in (31, 35):
    d.box(HX2 + 1, 1, z, HX2 + 1, 5, z, "trim")
d.box(HX2 + 1, 5, 32, HX2 + 1, 5, 34, "trim")
d.set(HX2 + 1, 6, 33, "trim")
d.set(HX2 + 1, 4, 32, stairs("trim", "north", top=True))
d.set(HX2 + 1, 4, 34, stairs("trim", "south", top=True))
d.set(HX2 + 1, 4, 33, "trim_wall")
d.box(HX2 + 2, 6, 31, HX2 + 3, 6, 35, "roof")                       # An awning of slate, for the ash
d.box(HX2 + 4, 6, 31, HX2 + 4, 6, 35, slab("roof"))
for z in (31, 35):
    d.set(HX2 + 2, 5, z, stairs("trim", "west", top=True))
    d.set(HX2 + 4, 5, z, SOUL)

for z in PIERS:                                                     # Inside, ribs again: they were swallowed twice
    for side in (-1, 1):
        x0 = 11.5 + side * 7.5
        if z != 24:
            d.box(round(x0), 1, z, round(x0), 9, z, "polished_basalt[axis=y]")
        tube(curve((x0, 9, z), (x0 - side * 0.5, 17, z), (11.5 + side * 2, 24, z), (11.5 + side * 0.5, 29, z)), 0.75, 0.6, "polished_basalt[axis=y]")
for z in BAYS[1:]:
    d.box(11, 19, z, 11, 28, z, CHAIN)
    d.box(10, 18, z, 13, 18, z, slab("trim", top=True))
    d.set(11, 18, z, "trim")
    for x in (9, 14):
        d.set(x, 18, z, "shroomlight")
    d.box(10, 17, z, 13, 17, z, "nether_brick_fence")

for x, back in ((4, "west"), (19, "east")):                         # Bone panelling between the ribs, worn by queues
    for z in range(39, 60):
        if z not in PIERS and not (x == 19 and z > 54) and not (x == 4 and z > 49):
            d.box(x, 1, z, x, 2, z, "smooth_quartz")
            d.set(x, 3, z, slab("red_nether_brick"))
for z in PIERS[2:6]:
    for x in (5, 18):
        d.set(x, 9, z, stairs("trim", "west" if x == 5 else "east", top=True))
        d.set(x, 8, z, SOUL)

# North end: health check and left luggage below, canteen and gallery above
d.box(4, 6, 24, 19, 6, 31, "floor")
d.box(4, 6, 32, 19, 6, 32, "trim")
for x in range(4, 20):
    d.set(x, 7, 32, RAIL)
for x in (7, 12, 16):
    d.box(x, 1, 32, x, 5, 32, "polished_basalt[axis=y]")
d.box(4, 1, 30, 19, 5, 30, "red_nether_bricks")
d.box(11, 1, 24, 11, 5, 29, "red_nether_bricks")
d.box(12, 0, 24, 19, 0, 29, checker("smooth_quartz", "gray_terracotta"))
d.box(4, 0, 24, 10, 0, 29, "polished_blackstone")
for x1, x2 in ((8, 9), (13, 14)):
    d.clear(x1, 1, 30, x2, 3, 30)
    d.box(x1, 4, 30, x2, 4, 30, "chiseled_nether_bricks")
# Left luggage: they were told one bag; it is still here
SUIT = ("brown_terracotta", "wood", "barrel[facing=south]", "red_terracotta", "gray_terracotta", "barrel[facing=up]", "polished_basalt[axis=x]", "wood_shelf[facing=south]")
for y in (1, 2, 3, 4):
    for x in range(4, 11):
        if (x * 3 + y * 7) % 6 or y < 3:
            d.set(x, y, 24, SUIT[(x * 5 + y * 3) % 8])
for x, z, h in ((4, 25, 3), (4, 26, 2), (4, 27, 3), (10, 25, 2), (10, 26, 1)):
    for y in range(1, h + 1):
        d.set(x, y, z, SUIT[(x + y * 5 + z * 3) % 7])
d.box(5, 1, 28, 7, 1, 28, "wood")
d.set(5, 2, 28, "light_weighted_pressure_plate")
d.set(7, 2, 28, "candle[candles=2,lit=true]")
d.loot(4, 1, 29, "home", "east")
# Health check: height, weight, pulse (none), a skeleton to compare with
d.box(16, 1, 24, 17, 1, 26, "smooth_quartz")
d.set(16, 2, 24, slab("red_nether_brick"))
d.set(17, 2, 24, slab("red_nether_brick"))
d.box(19, 1, 24, 19, 1, 25, "bone_block[axis=x]")
d.box(19, 1, 24, 19, 3, 24, BONE)
d.set(19, 4, 24, "skeleton_skull[rotation=0]")
d.clear(19, 1, 25, 19, 1, 25)
d.set(19, 1, 28, "smooth_quartz")
d.set(19, 2, 28, "heavy_weighted_pressure_plate")
d.box(12, 1, 24, 13, 1, 24, "smooth_quartz")
d.set(12, 2, 24, "brewing_stand")
d.box(14, 1, 24, 14, 4, 24, "smooth_quartz")
d.loot(12, 1, 25, "medical", "east")
d.box(15, 1, 27, 15, 3, 27, BARS)
d.box(15, 1, 28, 15, 3, 28, BARS)
d.set(17, 5, 27, LAMP)
d.set(7, 5, 27, LAMP)

# Upstairs: the clerks' canteen. The coffee was made from what was left
d.flight(4, 1, 38, "north", 6, 2)
d.clear(4, 7, 32, 5, 8, 32)
d.box(6, 1, 33, 6, 3, 34, "wood")
for z in range(33, 37):
    d.set(6, 39 - z, z, RAIL)
d.box(6, 7, 28, 19, 10, 28, lambda x, y, z: "crimson_planks" if y in (7, 10) or x in (6, 10, 14, 19) else PANE)
d.box(6, 7, 24, 6, 10, 28, "crimson_planks")
d.clear(12, 7, 28, 13, 8, 28)
d.clear(6, 7, 26, 6, 8, 26)
d.box(7, 6, 24, 18, 6, 27, checker("warped_planks", "blackstone"))
d.box(16, 7, 24, 18, 7, 24, "polished_blackstone")
d.set(16, 8, 24, "cauldron")
d.set(17, 8, 24, "brewing_stand")
d.set(18, 7, 25, "smoker[facing=west]")
for x in (8, 11):
    d.set(x, 7, 25, stairs("wood", "west"))
    d.set(x + 1, 7, 25, "wood_fence")
    d.set(x + 1, 8, 25, "wood_pressure_plate" if x == 8 else "flower_pot")
d.set(7, 7, 24, "wood")
d.set(7, 8, 24, "chiseled_bookshelf[facing=south]")
d.loot(18, 7, 27, "kitchen", "west")
# The supervisor's pulpit over the crowd
d.box(11, 6, 33, 13, 6, 34, "trim")
d.box(11, 5, 33, 13, 5, 33, stairs("trim", "north", top=True))
d.clear(12, 7, 32, 12, 8, 32)
for x, z in ((11, 33), (13, 33), (11, 34), (12, 34), (13, 34)):
    d.set(x, 7, z, "trim_wall" if z == 33 else "gilded_blackstone")
d.set(12, 8, 34, "lectern[facing=north,has_book=false]")
d.set(11, 8, 34, "wither_skeleton_skull[rotation=0]")
d.set(8, 7, 30, "wood")
d.set(8, 7, 31, stairs("wood", "south"))
d.set(8, 8, 30, "candle[candles=2,lit=false]")
d.loot(17, 7, 30, "office", "south")
d.set(18, 7, 30, "chiseled_bookshelf[facing=south,slot_2_occupied=true]")
d.set(16, 7, 30, "wood")

# The pens: six turns for the many, one straight carpet for the few
for i, z in enumerate((39, 41, 43, 45, 47)):
    for x in range(5, 16):
        d.set(x, 1, z, BARS)
        if x % 5 == 0:
            d.set(x, 1, z, "polished_blackstone_wall")
            d.set(x, 2, z, "polished_blackstone_wall")
    d.clear(14 if i % 2 else 5, 1, z, 15 if i % 2 else 6, 2, z)
d.box(16, 1, 37, 16, 2, 47, BARS)
d.clear(16, 1, 46, 16, 2, 46)
for z in range(36, 50):
    d.set(17, 0, z, "gilded_blackstone")
    d.set(18, 0, z, "red_nether_bricks")
    d.set(17, 1, z, None)
    d.set(18, 1, z, "red_carpet")
    d.set(17, 1, z, "red_carpet")
for x, z in ((7, 40), (11, 44), (9, 42)):                           # Benches for those who fell asleep
    d.set(x, 1, z, slab("wood"))
d.set(13, 1, 46, "bone_block[axis=x]")
d.set(12, 1, 46, "skeleton_skull[rotation=4]")
d.set(8, 1, 48, "barrel[facing=up]")

# The desks: you look up, they look down
for x in (4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 17):
    d.set(x, 1, 50, "accent")
    d.set(x, 2, 50, stairs("trim", "south", top=True))
    d.set(x, 1, 51, "polished_blackstone")
for x in (4, 7, 9, 12, 14, 17):
    d.box(x, 1, 50, x, 3, 50, "trim")
    d.set(x, 4, 50, "trim_wall")
for x in (5, 10, 15):
    d.set(x, 2, 51, stairs("wood", "south"))
    d.set(x + 1, 3, 50, "candle[candles=1,lit=true]" if x != 10 else "flower_pot")
d.set(8, 1, 50, None)
d.set(4, 1, 52, stairs("polished_blackstone", "north"))
d.set(9, 1, 52, stairs("polished_blackstone", "north"))
d.set(14, 1, 52, stairs("polished_blackstone", "north"))
d.box(7, 8, 50, 16, 8, 50, "trim")                                  # Three lamps over them: next, next, next
for x in (6, 11, 16):
    d.set(x, 7, 50, SOUL if x == 11 else LAMP)
d.box(4, 8, 50, 19, 8, 50, "trim")
for x in (4, 17):
    d.box(x, 4, 50, x, 7, 50, "trim_wall")
# Beyond: benches, a bad coffee stand, and the money changer, whose rate is one to one minus one
for z in (54, 56):
    bench(10, z, 13, z, "south")
d.box(4, 1, 56, 7, 1, 56, "wood")
d.box(7, 1, 57, 7, 1, 58, "wood")
d.set(4, 2, 56, "cauldron")
d.set(5, 2, 56, "decorated_pot[facing=north]")
d.set(7, 2, 57, "flower_pot")
d.box(4, 1, 60, 6, 1, 60, "wood")
d.set(4, 2, 60, "brewing_stand")
d.set(5, 2, 60, "candle[candles=3,lit=true]")
d.box(4, 5, 55, 8, 5, 58, slab("crimson"))
d.box(8, 1, 55, 8, 4, 55, "wood_fence")
d.set(4, 2, 58, None)
d.loot(4, 1, 58, "kitchen", "east")
d.box(16, 1, 55, 16, 4, 60, lambda x, y, z: "gilded_blackstone" if y in (1, 4) or z in (55, 60) else BARS)
d.box(16, 1, 55, 19, 4, 55, lambda x, y, z: "gilded_blackstone" if y in (1, 4) or x == 16 else "polished_blackstone")
d.box(16, 5, 55, 19, 5, 60, slab("polished_blackstone"))
d.clear(18, 1, 55, 18, 2, 55)
d.set(17, 1, 58, "gold_block")
d.set(17, 2, 58, "light_weighted_pressure_plate")
d.set(18, 1, 58, stairs("wood", "east"))
d.loot(19, 1, 60, "treasure", "north")
d.set(19, 1, 57, "wood")
# The departures board over the doors: many lines, all the same
d.box(8, 8, 60, 15, 12, 60, "black_concrete")
for y in (8, 10, 12):
    for x in range(8, 16):
        d.set(x, y, 60, ("orange_terracotta", "black_concrete", "red_terracotta", "red_terracotta", "red_terracotta", "black_concrete", "smooth_quartz", "shroomlight")[15 - x])
d.box(7, 13, 60, 16, 13, 60, "gilded_blackstone")

# ------------------------------------------------------------------------------------------------ The toll gate

GZ1, GZ2 = 64, 69
BOOTHS = (28, 36, 44, 52)
for x in BOOTHS:
    d.box(x - 1, 0, GZ1, x + 1, 0, GZ2, "foundation")
    d.walls(x - 1, 1, GZ1, x + 1, 6, GZ2, "wall")
    d.box(x - 1, 1, GZ1, x + 1, 1, GZ2, "foundation")
    d.box(x, 1, GZ1 + 1, x, 1, GZ2 - 1, "floor")
    d.clear(x, 2, GZ1 + 1, x, 5, GZ2 - 1)
    for a in (-1, 1):
        for z in (GZ1, GZ2):
            d.box(x + a, 1, z, x + a, 6, z, "accent")
        d.box(x + a, 3, GZ1 + 2, x + a, 4, GZ2 - 2, BARS)           # The window, its sill, the coin tray
        d.box(x + a * 2, 2, GZ1 + 2, x + a * 2, 2, GZ2 - 2, slab("trim", top=True)) if (x, a) not in ((28, -1), (52, 1)) else None
        d.set(x + a, 2, 66, "gold_block")
    d.clear(x, 2, GZ1, x, 3, GZ1)                                   # The clerk's door
    d.set(x, 1, GZ1, stairs("trim", "south"))
    d.set(x, 2, GZ2 - 1, stairs("wood", "south"))
    d.set(x, 5, 66, LAMP if x != 36 else "shroomlight")
    d.box(x, 1, GZ2 + 1, x, 3, GZ2 + 1, "trim")                     # A snarl on the front of every booth
    d.set(x, 4, GZ2 + 1, "trim_wall")
    d.set(x - 1, 4, GZ2, "shroomlight" if x in (36, 44) else LAMP)
    d.set(x + 1, 4, GZ2, "shroomlight" if x in (36, 44) else LAMP)
    d.set(x, 5, GZ2 + 1, stairs("trim", "north", top=True))
d.loot(36, 2, 66, "treasure", "east")
d.loot(52, 2, 66, "office", "west")
d.box(26, 7, GZ1 - 1, 54, 7, GZ2 + 1, "trim")
for z, facing in ((GZ1 - 2, "south"), (GZ2 + 2, "north")):
    d.box(25, 7, z, 55, 7, z, stairs("trim", facing, top=True))
for x, facing in ((25, "east"), (55, "west")):
    d.box(x, 7, GZ1 - 1, x, 7, GZ2 + 1, stairs("trim", facing, top=True))
d.box(26, 8, GZ1, 54, 8, GZ2, "roof")
for z, facing in ((GZ1 - 1, "south"), (GZ2 + 1, "north")):
    d.box(26, 8, z, 54, 8, z, stairs("roof", facing))
d.box(27, 9, GZ1 + 1, 53, 9, GZ2 - 1, slab("roof"))
for x in range(30, 51):                                             # Teeth over the lanes
    if x not in (36, 44, 35, 37, 43, 45):
        d.set(x, 6, GZ2 + 1, "trim_wall")
        if x % 4 == 0:
            d.set(x, 5, GZ2 + 1, "trim_wall")
d.set(40, 5, GZ2 + 1, "trim_wall")
for x in (32, 40, 48):
    d.set(x, 6, 66, LAMP)
    for a in (-1, 1):                                               # Barriers, all up
        d.set(x + a * 2, 1, 68, "polished_blackstone_wall")
        for i in range(4):
            d.set(x + a * 2, 2 + i, 68, "red_terracotta" if i % 2 else "smooth_quartz")
    d.box(x - 2, 0, GZ1, x + 2, 0, GZ2, lambda a, y, b: "red_nether_bricks" if a == 40 else "road")
for x in range(32, 49, 2):
    d.set(x, 9, GZ2, "trim_wall")
# Two hands of bone hold up the fare: a coin for each eye
for side in (-1, 1):
    x = CX + side * 14
    z = 67
    d.box(x - 1, 9, z - 1, x + 1, 9, z + 1, "trim")
    d.box(x - 1, 10, z, x + 1, 12, z, BONE)
    d.box(x - 2, 12, z, x + 2, 12, z, BONE_X)
    for a in (-1, 1):                                               # Fingers behind, a thumb in front
        d.box(x + a * 2, 13, z, x + a * 2, 14, z, BONE)
        d.box(x + a * 3, 14, z, x + a * 4, 15, z, BONE)
        d.box(x + a * 4, 15, z, x + a * 4, 18, z, BONE)
        d.set(x + a * 3, 19, z + 1, BONE_Z)
        d.set(x + a * 4, 19, z + 1, BONE)
        d.box(x + a, 13, z + 1, x + a, 14, z + 1, BONE)
    for a in range(-4, 5):
        for b in range(-4, 5):
            r = math.hypot(a, b)
            if r <= 3.3:
                d.set(x + a, 17 + b, z, "gold_block" if r > 2.3 else "raw_gold_block")
    for a, b in ((-1, 1), (1, 1), (0, -1)):                         # A face with no smile
        for c in (z,):
            d.set(x + a, 17 + b, c, "black_concrete")
# Railings either side, so that nobody leaves without paying
for x1, x2 in ((1, 24), (56, 78)):
    for x in range(x1, x2 + 1):
        d.set(x, 1, 67, "foundation")
        d.set(x, 2, 67, BARS)
        d.set(x, 3, 67, BARS)
        if (x - x1) % 4 == 0 or x == x2:
            d.box(x, 1, 67, x, 3, 67, "trim")
            d.box(x, 4, 67, x, 5, 67, "trim_wall")
d.box(25, 1, 67, 26, 6, 67, "trim")
d.box(54, 1, 67, 55, 6, 67, "trim")

# ------------------------------------------------------------------------------------------------ Twin warehouses

WX1, WX2 = 61, 77
STORES = ((22, 31, "left"), (31, 41, "spares"))
d.box(WX1, 0, 22, WX2, 0, 41, "cobbles")
d.walls(WX1, 1, 22, WX2, 12, 41, "wall")
d.box(WX1, 1, 31, WX2, 14, 31, "wall")
d.walls(WX1, 1, 22, WX2, 2, 41, "foundation")
d.box(WX1 + 1, 6, 23, WX2 - 1, 6, 40, lambda x, y, z: "floor" if z != 31 else None)
for lo, hi in ((21, 31), (31, 42)):
    curved_roof("x", lo, hi, WX1 - 1, WX2 + 1, 13, [0, 1, 3, 5, 8, 11, 14], gable="wall")
d.box(WX1 - 1, 13, 31, WX2 + 1, 13, 31, "trim")
d.box(WX1, 14, 31, WX2, 14, 31, "roof")
for z in (22, 31, 41):                                              # Piers and claws on both street and quay
    for side, plane in (("west", WX1), ("east", WX2)):
        put = face(side, plane)
        for y in range(1, 14):
            put(z, y, 1, "foundation" if y < 3 else "accent" if y % 6 else "trim")
        for y in range(14, 17):
            put(z, y, 1, "trim_wall")
for z0, wide in ((26, 2), (36, 2)):
    for side, plane in (("west", WX1), ("east", WX2)):
        put = face(side, plane)
        if side == "west":                                          # Doors as wide as a cart, and a loading door above
            lancet(side, plane, z0, wide, 1, 3, glass="air", sill=False)
            d.box(plane, 0, z0 - 2, plane - 1, 0, z0 + 2, "paving_2")
            for z in (z0 - 2, z0 + 2):                              # The leaves stand open
                d.box(plane - 1, 1, z, plane - 1, 3, z, None)
        else:
            for a in (-2, 2):
                lancet(side, plane, z0 + a, 0, 3, 4, glass=BARS)
        d.clear(plane, 8, z0 - 1, plane, 10, z0 + 1)
        if side == "east":
            d.box(plane, 8, z0 - 1, plane, 10, z0 + 1, BARS)
        for a in (-2, 2):
            for y in range(7, 12):
                put(z0 + a, y, 1, "trim" if y in (7, 11) else "trim_wall")
        for a in (-1, 0, 1):
            put(z0 + a, 11, 1, "trim")
            put(z0 + a, 7, 1, slab("trim", top=True))
            put(z0 + a, 7, 0, "trim")
        # A skull-shaped gable: two round eyes and a hoist for a tongue
        for a in (-2, 2):
            put(z0 + a, 15, 0, "shroomlight" if side == "west" else LAMP)
            put(z0 + a, 16, 1, "trim")
            put(z0 + a, 14, 1, slab("trim", top=True))
    d.box(WX1 - 4, 13, z0, WX1 - 1, 13, z0, "wood_beam[axis=x]")
    d.set(WX1 - 4, 14, z0, slab("wood"))
    d.box(WX1 - 4, 9 if z0 == 26 else 11, z0, WX1 - 4, 12, z0, CHAIN)
    if z0 == 26:                                                    # A trunk that never came down
        d.box(WX1 - 5, 7, z0 - 1, WX1 - 4, 8, z0, "wood")
        d.set(WX1 - 4, 9, z0, CHAIN)
    tube([(WX1 - 2, 24, z0), (WX1 - 3, 27, z0), (WX1 - 3, 30, z0)], 0.7, 0.4, "trim")
    tube([(WX2 + 1, 24, z0), (WX2 + 1, 27, z0), (WX2 + 2, 30, z0)], 0.7, 0.4, "trim")
for x in range(64, 77, 4):                                          # North side
    lancet("north", 22, x, 1, 3, 5, glass=BARS)
    for y in range(8, 11):
        d.set(x, y, 22, BARS)
    d.set(x, 11, 21, "trim")
    d.set(x + 2, 12, 21, None)
    d.box(x + 2, 1, 21, x + 2, 11, 21, "accent")
    d.set(x + 2, 12, 21, "trim")
for x in range(62, 77, 5):
    for z in (27, 36):
        d.box(x, 1, z, x, 5, z, "wood_beam[axis=y]") if x > 62 else None
        d.box(x, 7, z, x, 12, z, "wood_beam[axis=y]") if x > 62 else None
d.flight(76, 1, 29, "north", 6, 1)
d.flight(76, 1, 38, "north", 6, 1)
for z1, z2 in ((25, 29), (34, 38)):
    d.box(75, 7, z1, 75, 7, z2, "wood_fence")
    d.set(76, 7, z2 + 1 if z2 < 30 else 39, None)
d.clear(65, 7, 31, 66, 9, 31)                                       # A door through the fire wall, upstairs
d.box(65, 6, 31, 66, 6, 31, "floor")
d.box(65, 10, 31, 66, 10, 31, "trim")
for z in (26, 36):
    for x in (65, 71):
        d.set(x, 5, z, LAMP)
        d.set(x, 12, z, None)
        d.box(x, 15, z, x, 22, z, CHAIN)
        d.set(x, 14, z, SOUL)

# "Unclaimed": everything they tried to bring along. Trunks below, treasures above
TRUNK = ("barrel[facing=up]", "wood", "brown_terracotta", "stripped_dark_oak_log[axis=x]", "barrel[facing=south]", "red_terracotta", "gray_terracotta", "stripped_spruce_log[axis=z]")
for x in range(63, 75):
    for z, most in ((23, 4), (24, 2), (30, 3), (29, 1)):
        h = (x * 5 + z * 3) % (most + 1)
        if z == 24:
            h = min(h, 2)
        for y in range(1, h + 1):
            d.set(x, y, z, TRUNK[(x // 2 * 3 + y * 5 + z) % 8])
d.set(70, 1, 28, "iron_block")                                      # Scales: nothing over the limit
d.set(70, 2, 28, "heavy_weighted_pressure_plate")
d.loot(67, 1, 24, "home", "south")
d.loot(74, 1, 24, "home", "south")
# Upstairs: a bath, a throne, a piano, a winged statue, a grandfather clock and a very small horse
d.box(63, 7, 24, 65, 7, 25, "smooth_quartz")
d.box(64, 7, 24, 64, 7, 24, slab("smooth_quartz"))
d.set(66, 7, 24, "waxed_cut_copper")
d.set(66, 8, 24, "lever[face=floor,facing=west]")
d.box(69, 7, 24, 71, 7, 24, "black_concrete")
d.box(69, 8, 24, 71, 8, 24, "black_concrete")
d.box(69, 7, 25, 71, 7, 25, stairs("smooth_quartz", "north", top=True))
d.set(70, 7, 26, stairs("dark_oak", "south"))
d.set(73, 7, 24, "gold_block")
d.set(73, 7, 25, stairs("polished_blackstone", "north"))
d.set(73, 8, 24, "red_wool")
d.set(73, 9, 24, "gold_block")
d.set(68, 7, 29, "smooth_quartz")
d.box(68, 8, 29, 68, 9, 29, "quartz_pillar[axis=y]")
d.set(67, 9, 29, stairs("quartz", "west", top=True))
d.set(69, 9, 29, stairs("quartz", "east", top=True))
d.set(68, 10, 29, "skeleton_skull[rotation=8]")
d.box(71, 7, 29, 71, 9, 29, "stripped_dark_oak_log[axis=y]")
d.set(71, 9, 29, "gold_block")
d.set(63, 7, 29, "wood")
d.set(63, 8, 29, "jukebox")
for x, z, b in ((64, 29, "potted_dead_bush"), (73, 29, "decorated_pot[facing=north]"), (74, 24, "decorated_pot[facing=south]"), (62, 23, "decorated_pot[facing=east]")):
    d.set(x, 7, z, b)
d.loot(66, 7, 30, "treasure", "north")
# Spares: ribs for the ferry, oars, chain and one anchor; upstairs the lamps are filled
for i, z in enumerate((39, 40)):
    d.box(64, 1, z, 72, 1 + i, z, BONE_X)
for x in (65, 68, 71):
    tube(curve((x, 1, 39), (x, 5, 39), (x, 5, 36)), 0.5, 0.4, BONE) if x != 65 else None
for x in range(63, 74, 2):
    d.box(x, 1, 32, x, 4, 32, "wood_beam[axis=y]")
d.box(74, 1, 33, 74, 2, 34, "netherite_block")
for x, z in ((64, 34), (69, 34)):
    d.box(x, 1, z, x + 1, 1, z, "iron_chain[axis=x]")
d.box(63, 1, 34, 63, 1, 34, "lodestone")
d.loot(74, 1, 40, "tools", "west")
d.loot(64, 1, 32, "warehouse", "south")
for x in range(63, 74, 2):
    for z in (39, 33):
        d.set(x, 7, z, "wood")
        d.set(x, 8, z, SOUL_UP if (x + z) % 3 else "decorated_pot[facing=south]")
        d.set(x + 1, 7, z, slab("wood", top=True))
d.box(68, 7, 36, 70, 7, 36, "wood")
d.set(69, 8, 36, "cauldron")
d.set(70, 8, 36, "candle[candles=4,lit=false]")
d.loot(74, 7, 33, "warehouse", "west")

# ------------------------------------------------------------------------------------------------ The counting house

BX1, BZ1, BX2, BZ2 = 61, 45, 77, 61
d.box(BX1, 0, BZ1, BX2, 0, BZ2, checker("polished_blackstone", "smooth_quartz"))
d.walls(BX1, 1, BZ1, BX2, 13, BZ2, "wall")
d.walls(BX1, 1, BZ1, BX2, 4, BZ2, "foundation")
d.box(BX1 + 1, 6, BZ1 + 1, BX2 - 1, 6, BZ2 - 1, "floor")
for side, plane, a1, a2 in (("west", BX1, BZ1, BZ2), ("east", BX2, BZ1, BZ2), ("south", BZ2, BX1, BX2), ("north", BZ1, BX1, BX2)):
    put = face(side, plane)
    m = (a1 + a2) // 2
    for a in range(a1, a2 + 1):
        put(a, 5, 1, slab("trim", top=True))
        put(a, 13, 1, stairs("trim", opposite(side), top=True))
        put(a, 5, 0, "trim")
    for a in (m - 5, m, m + 5):
        for y in range(1, 13):
            if a != m:
                put(a - 0, y, 1, None)
    for a in (m - 4, m, m + 4):
        if side == "west" and a == m:
            continue
        for y in (2, 3):                                            # Slits below, for the guards
            put(a, y, 0, BARS)
        lancet(side, plane, a, 1, 8, 9)
        for y in (8, 9, 10, 11):
            put(a, y, 0, BARS)
    for a in (m - 2, m + 2):
        for y in range(1, 13):
            put(a, y, 1, "foundation" if y < 5 else "accent")
for x in (BX1, BX2):                                                # Fat corner towers with cones of slate
    for z in (BZ1, BZ2):
        d.cylinder(x, 1, z, 2.3, 14, lambda a, y, b: "foundation" if y < 5 else "trim" if y in (5, 13) else "accent")
        for i, r in enumerate((2.9, 2.3, 2.0, 1.5, 1.3, 1.0, 1.0)):
            d.cylinder(x, 15 + i, z, r, 15 + i, "roof")
        d.box(x, 22, z, x, 24, z, "trim_wall")
        d.box(x, 9, z, x, 10, z, None)
d.clear(BX1 + 1, 1, BZ1 + 1, BX2 - 1, 5, BZ2 - 1)
d.clear(BX1 + 1, 7, BZ1 + 1, BX2 - 1, 12, BZ2 - 1)
d.box(BX1 + 1, 6, BZ1 + 1, BX2 - 1, 6, BZ2 - 1, "floor")
d.box(BX1 + 1, 0, BZ1 + 1, BX2 - 1, 0, BZ2 - 1, checker("polished_blackstone", "smooth_quartz"))
d.box(BX1 + 1, 13, BZ1 + 1, BX2 - 1, 13, BZ2 - 1, "flat_roof")
top = d.hip_roof(BX1 + 3, BZ1 + 3, BX2 - 3, BZ2 - 3, 14, height=4)
# The chimney of the mint, always hot
MX, MZ = 69, 53
d.walls(MX - 2, 18, MZ - 2, MX + 2, 24, MZ + 2, "accent")
d.box(MX - 1, 18, MZ - 1, MX + 1, 22, MZ + 1, "wall")
d.box(MX - 2, 17, MZ - 2, MX + 2, 17, MZ + 2, "trim")
for y in (19, 20, 21):
    for a, b in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        d.set(MX + a, y, MZ + b, "shroomlight" if y == 20 else BARS)
d.box(MX - 1, 23, MZ - 1, MX + 1, 23, MZ + 1, "netherrack")
d.box(MX - 1, 24, MZ - 1, MX + 1, 24, MZ + 1, "fire")
d.walls(MX - 3, 25, MZ - 3, MX + 3, 25, MZ + 3, slab("trim"))
d.walls(MX - 2, 25, MZ - 2, MX + 2, 25, MZ + 2, "trim")
for a in (-2, 2):
    for b in (-2, 2):
        d.box(MX + a, 26, MZ + b, MX + a, 28, MZ + b, "trim_wall")
        d.set(MX + a, 26, MZ + b, "trim")
# Door on the quay
d.clear(BX1, 1, MZ - 1, BX1, 3, MZ + 1)
d.box(BX1, 4, MZ - 1, BX1, 4, MZ + 1, "trim")
for z in (MZ - 2, MZ + 2):
    d.box(BX1 - 1, 1, z, BX1 - 1, 5, z, "trim")
    d.set(BX1 - 2, 1, z, "foundation")
    d.box(BX1 - 2, 2, z, BX1 - 2, 3, z, "trim_wall")
    d.set(BX1 - 2, 4, z, SOUL_UP)
d.box(BX1 - 1, 5, MZ - 1, BX1 - 1, 5, MZ + 1, "trim")
d.box(BX1 - 1, 6, MZ - 1, BX1 - 1, 9, MZ + 1, lambda x, y, z: "gold_block" if (y, z) in ((7, MZ), (8, MZ)) else "trim")
d.set(BX1 - 1, 10, MZ, "trim_wall")

# Below: the cash desk, the sorting machine, the vault
d.box(65, 1, 46, 65, 4, 51, lambda x, y, z: "gilded_blackstone" if y == 1 else BARS if y < 4 else "polished_blackstone")
d.box(65, 1, 55, 65, 4, 60, lambda x, y, z: "gilded_blackstone" if y == 1 else BARS if y < 4 else "polished_blackstone")
d.box(65, 4, 52, 65, 4, 54, "polished_blackstone")
for z in (48, 58):
    d.set(65, 2, z, None)
    d.set(65, 3, z, None)
    d.clear(65, 2, z, 65, 3, z)
    d.set(66, 1, z, stairs("wood", "east"))
    d.set(65, 2, z, "light_weighted_pressure_plate")
bench(62, 48, 62, 50, "east")
bench(62, 56, 62, 58, "east")
d.box(68, 1, 47, 70, 1, 48, "polished_deepslate")                   # Coins go in at the top and come out counted
d.box(68, 2, 47, 70, 2, 47, "waxed_cut_copper")
d.set(69, 3, 47, "hopper[facing=down]")
d.box(69, 4, 47, 69, 5, 47, "waxed_copper_block")
d.set(68, 3, 47, "piston[facing=up]")
d.set(70, 2, 48, "light_weighted_pressure_plate")
d.set(68, 2, 48, "light_weighted_pressure_plate")
d.box(71, 1, 53, 76, 5, 53, "obsidian")                             # The vault: obsidian, and its door left open
d.box(71, 1, 53, 71, 5, 60, "obsidian")
d.box(76, 1, 53, 76, 5, 60, "obsidian")
d.box(71, 1, 60, 76, 5, 60, "obsidian")
d.box(72, 5, 54, 75, 5, 59, "obsidian")
d.box(72, 0, 54, 75, 0, 59, "gold_block")
d.clear(71, 1, 56, 71, 3, 57)
d.box(70, 1, 58, 70, 3, 59, "iron_block")
d.set(69, 2, 58, "heavy_core")
for x, z, h in ((75, 54, 3), (75, 55, 2), (74, 54, 2), (75, 56, 1), (75, 59, 3), (74, 59, 2), (75, 58, 1), (72, 59, 1), (73, 54, 1)):
    d.box(x, 1, z, x, h, z, "gold_block" if (x + z) % 3 else "raw_gold_block")
d.set(73, 4, 57, "shroomlight")
d.loot(75, 1, 57, "treasure", "west")
d.loot(73, 1, 59, "treasure", "north")
d.flight(76, 1, 46, "south", 6, 1)
d.box(75, 7, 46, 75, 7, 50, RAIL)
# Above: long tables where every coin was bitten; the cashier general; a slot to drop fines
for z in (54, 57):
    d.box(64, 7, z, 68, 7, z, "wood")
    for x in (64, 66, 68):
        d.set(x, 7, z + 1, stairs("wood", "south"))
        d.set(x, 8, z, "light_weighted_pressure_plate")
    d.set(65, 8, z, "candle[candles=2,lit=true]")
d.box(70, 7, 53, 70, 11, 60, "crimson_planks")
d.box(70, 7, 53, 76, 11, 53, "crimson_planks")
d.box(71, 6, 54, 76, 6, 60, checker("red_nether_bricks", "polished_blackstone"))
d.clear(70, 7, 55, 70, 9, 56)
d.box(73, 7, 57, 75, 7, 57, "gilded_blackstone")
d.set(74, 7, 58, stairs("quartz", "south"))
d.set(73, 8, 57, "candle[candles=1,lit=true]")
d.set(75, 8, 57, "light_weighted_pressure_plate")
d.box(71, 7, 60, 73, 9, 60, "chiseled_bookshelf[facing=north,slot_1_occupied=true,slot_4_occupied=true]")
d.loot(76, 7, 60, "office", "west")
d.loot(63, 7, 47, "office", "south")
for x in (64, 66, 68):
    d.set(x, 7, 47, "wood")
    d.set(x, 8, 47, "chiseled_bookshelf[facing=south,slot_0_occupied=true]")
d.set(68, 12, 51, LAMP)
d.set(66, 12, 57, "shroomlight")
d.set(73, 12, 57, LAMP)
d.set(68, 5, 56, LAMP)
d.set(63, 5, 53, "shroomlight")
d.box(62, 7, 57, 62, 13, 57, "ladder[facing=north]")                # Up to the leads
d.box(62, 7, 58, 62, 13, 58, "accent")

# ------------------------------------------------------------------------------------------------ The boat shed

SX1, SX2, SZ1, SZ2 = 58, 77, 5, 17
d.box(63, 0, SZ1, SX2, 0, SZ2, "wood")
d.walls(63, 1, SZ1, SX2, 7, SZ2, "wood")
d.box(63, 1, SZ1, 63, 7, SZ2, None)
d.clear(63, 1, SZ1 + 1, 63, 7, SZ2 - 1)
d.walls(63, 1, SZ1, SX2, 1, SZ2, "foundation")
d.clear(63, 1, SZ1 + 1, 63, 1, SZ2 - 1)
for x in range(58, 78, 4):                                          # Ribs of old boats hold up the roof
    for z, s in ((SZ1 - 1, 1), (SZ2 + 1, -1)):
        d.box(x, 1, z, x, 8, z, "trim" if x < 77 else "trim")
        d.set(x, 9, z, "trim_wall")
        d.set(x, 1, z, "foundation")
        d.set(x, 7, z + s, "trim")
        d.set(x, 6, z + s, stairs("trim", "north" if s < 0 else "south", top=True)) if x >= 63 else None
ridge = curved_roof("x", 3, 19, 57, 78, 8, [0, 1, 2, 3, 5, 7, 9, 12, 15], gable=None)
for i in range(1, 9):                                               # A gable of planks at the east end, open jaws at the west
    low, h = 3 + i, [0, 1, 2, 3, 5, 7, 9, 12, 15][i]
    d.box(77, 8, low, 77, 7 + h, low, "wood")
    d.box(77, 8, 22 - low, 77, 7 + h, 22 - low, "wood")
    if h > 5:
        d.box(58, 13, low, 58, 7 + h, low, "wood")
        d.box(58, 13, 22 - low, 58, 7 + h, 22 - low, "wood")
for z in range(6, 17):
    d.set(58, 12 if 6 < z < 16 else 11, z, "trim")
    if z % 2:
        d.set(58, 11, z, "trim_wall")
for z in (9, 13):
    d.set(57, 15, z, "shroomlight")
d.set(57, 14, 11, "trim_wall")
for x in range(57, 79):
    d.set(x, 24, 11, "trim" if x % 3 == 0 else slab("trim"))
    if x % 3 == 0:
        d.set(x, 25, 11, "trim_wall")
tube([(57, 24, 11), (55, 26, 11), (55, 29, 11)], 0.8, 0.4, "trim")
for z in (SZ1, SZ2):
    for x in (68, 72):
        d.box(x - 1, 3, z, x + 1, 4, z, BARS)
lancet("east", 77, 8, 1, 3, 4, glass=BARS)
lancet("east", 77, 14, 1, 3, 4, glass=BARS)
lancet("east", 77, 11, 1, 10, 13, glass=PANE)
d.clear(71, 1, SZ2, 72, 3, SZ2)                                     # A door to the yard
d.box(70, 1, SZ2, 70, 4, SZ2, "trim")
d.box(73, 1, SZ2, 73, 4, SZ2, "trim")
d.box(70, 4, SZ2, 73, 4, SZ2, "trim")


def skiff(x, y, z, hull="wood"):
    """A boat for one passenger who does not come back, lying along x."""
    d.box(x + 1, y, z, x + 5, y, z, hull)
    d.box(x + 1, y + 1, z - 1, x + 4, y + 1, z - 1, stairs("wood", "north", top=True))
    d.box(x + 1, y + 1, z + 1, x + 4, y + 1, z + 1, stairs("wood", "south", top=True))
    d.set(x, y + 1, z, stairs("wood", "west", top=True))
    d.set(x + 5, y + 1, z, "wood")
    d.set(x + 5, y + 2, z, "skeleton_skull[rotation=4]")
    d.set(x + 2, y + 1, z, slab("wood"))


skiff(55, -1, 11)
skiff(66, 1, 11)                                                    # One on the slip, half planked
d.clear(69, 2, 12, 70, 2, 12)
d.box(65, 0, 9, 72, 0, 13, "polished_blackstone")
d.set(65, 0, 11, "polished_deepslate")
for x in (67, 70):
    d.set(x, 1, 10, stairs("wood", "south"))
    d.set(x, 1, 12, stairs("wood", "north"))
d.box(63, 6, 6, 76, 6, 6, None)
d.box(71, 6, 6, 76, 6, 16, "wood")                                  # A loft with nets and a hammock of chain
d.flight(66, 1, 6, "east", 6, 1)
d.box(71, 7, 7, 71, 7, 16, "wood_fence")
d.set(71, 7, 6, None)
d.box(74, 7, 14, 76, 7, 14, "iron_chain[axis=x]")
d.box(74, 7, 15, 76, 7, 15, "iron_chain[axis=x]")
d.set(73, 7, 15, "wood_fence")
d.loot(76, 7, 7, "tools", "west")
d.box(73, 1, 15, 76, 1, 16, "wood")
d.set(74, 2, 16, "smithing_table")
d.set(75, 2, 16, "grindstone[face=floor,facing=north]")
d.loot(76, 1, 13, "warehouse", "west")
for i, z in enumerate((7, 9, 10)):
    d.box(76, 1, z, 76, 4 if i else 3, z, "wood_beam[axis=y]")
for x in (66, 72):
    d.box(x, 13, 11, x, 22, 11, CHAIN)
    d.set(x, 12, 11, SOUL)

# ------------------------------------------------------------------------------------------------ Gallows for cargo


def gallows(x, z, high, arm, reach, brace, load):
    """A crane like a gallows on a four-legged stand. `arm` is the side it points to."""
    dx, dz = SIDES[arm]
    axis = "x" if dx else "z"
    for a in (-2, 2):
        for b in (-2, 2):
            d.set(x + a, 1, z + b, "foundation")
            d.box(x + a, 2, z + b, x + a, 5, z + b, "wood_log[axis=y]")
            d.set(x + a, 5, z + b, "trim")
    d.box(x - 2, 6, z - 2, x + 2, 6, z + 2, "wood")
    d.walls(x - 3, 6, z - 3, x + 3, 6, z + 3, lambda a, y, b: slab("wood", top=True))
    d.walls(x - 3, 7, z - 3, x + 3, 7, z + 3, "wood_fence")
    d.box(x, 6, z, x, high, z, "wood_log[axis=y]")
    d.box(x + dz, 6, z + dx, x + dz, high - 4, z + dx, "wood_log[axis=y]")
    for i in range(-3, reach + 1):                                  # The arm, with its strut
        d.set(x + dx * i, high, z + dz * i, f"wood_log[axis={axis}]")
        if i % 3 == 0:
            d.set(x + dx * i, high + 1, z + dz * i, "trim_wall")
        elif i < 0:
            d.set(x + dx * i, high + 1, z + dz * i, slab("wood"))
    for i in range(1, brace + 1):
        d.set(x + dx * i, high - brace - 1 + i, z + dz * i, "wood_beam[axis=y]")
        d.set(x + dx * i, high - brace - 2 + i, z + dz * i, stairs("wood", opposite(arm), top=True))
    d.box(x - dx * 3 - 1, high - 3, z - dz * 3 - 1, x - dx * 3 + 1, high - 1, z - dz * 3 + 1, "foundation")
    # Ladder on the back of the post, a nest for whoever signals
    back = opposite(arm)
    d.box(x - dx, 7, z - dz, x - dx, high - 5, z - dz, f"ladder[facing={back}]")
    # The hook
    ex, ez = x + dx * reach, z + dz * reach
    d.box(ex, load + 4, ez, ex, high - 1, ez, CHAIN)
    return ex, ez


d.set(56, 6, 22, None)
ex, ez = gallows(57, 21, 24, "south", 11, 6, 9)                     # A cage, for livestock or for guests
d.walls(ex - 1, 9, ez - 1, ex + 1, 12, ez + 1, BARS)
d.box(ex - 1, 8, ez - 1, ex + 1, 8, ez + 1, "trim")
d.box(ex - 1, 13, ez - 1, ex + 1, 13, ez + 1, slab("trim"))
d.set(ex, 13, ez, "trim")
d.set(ex, 9, ez, "skeleton_skull[rotation=6]")
ex, ez = gallows(57, 41, 23, "west", 9, 6, 11)                      # And the real thing: a loop of chain over the water's edge
for a, y in ((-1, 14), (1, 14), (-1, 13), (1, 13), (-1, 12), (1, 12)):
    d.set(ex + a, y, ez, CHAIN)
d.box(ex - 1, 15, ez, ex + 1, 15, ez, "wood_beam[axis=x]")
d.box(ex - 1, 11, ez, ex + 1, 11, ez, "wood_beam[axis=x]")


def wheel(x, y, z, r):
    """A treadwheel in the plane of x and y; the prisoners who walked it saw the whole port."""
    for a in range(-r - 1, r + 2):
        for b in range(-r - 1, r + 2):
            if abs(math.hypot(a, b) - r) < 0.55:
                d.set(x + a, y + b, z, "wood_beam[axis=z]")
            elif (a == 0 or b == 0) and math.hypot(a, b) < r:
                d.set(x + a, y + b, z, "wood_fence")
    d.set(x, y, z, "polished_basalt[axis=z]")


wheel(57, 11, 44, 3)
d.box(57, 11, 42, 57, 11, 43, "polished_basalt[axis=z]")
wheel(57, 11, 18, 3)
d.box(57, 11, 19, 57, 11, 20, "polished_basalt[axis=z]")
# A small one by the hall, for luggage
d.box(25, 1, 47, 25, 13, 47, "wood_log[axis=y]")
d.set(25, 1, 47, "foundation")
d.box(24, 14, 47, 31, 14, 47, "wood_log[axis=x]")
for i in range(1, 5):
    d.set(25 + i, 9 + i, 47, "wood_beam[axis=y]")
d.set(25, 15, 47, "trim_wall")
d.set(31, 15, 47, "trim_wall")
d.box(31, 9, 47, 31, 13, 47, CHAIN)
d.box(30, 7, 46, 32, 8, 48, lambda x, y, z: "nether_wart_block" if y == 7 else "nether_brick_fence")

# ------------------------------------------------------------------------------------------------ Yards and forecourt

# Between the tower and the hall: spare anchor, spare bones, a shelter for the night watch
d.box(5, 1, 18, 9, 1, 18, BONE_X)
d.box(5, 1, 19, 8, 1, 19, BONE_X)
d.box(5, 2, 18, 7, 2, 18, BONE_X)
d.box(15, 1, 19, 15, 6, 19, "polished_deepslate")                   # An anchor, points up
d.box(13, 1, 19, 17, 1, 19, "polished_deepslate")
d.set(12, 2, 19, "polished_deepslate")
d.set(18, 2, 19, "polished_deepslate")
d.set(12, 3, 19, stairs("polished_deepslate", "east"))
d.set(18, 3, 19, stairs("polished_deepslate", "west"))
d.box(14, 5, 19, 16, 5, 19, "polished_deepslate")
d.set(15, 7, 19, CHAIN)
d.set(15, 0, 19, "foundation")
for x, z, h in ((24, 24, 2), (25, 24, 1), (24, 25, 1), (24, 57, 1), (58, 58, 2), (57, 58, 1), (58, 59, 1), (57, 33, 1), (58, 33, 2), (59, 33, 1)):
    d.box(x, 1, z, x, h, z, TRUNK[(x + z) % 8] if x > 56 else "wood")
for x, z in ((24, 28), (24, 42), (24, 53), (56, 51)):
    lamppost(x, z)
lamppost(64, 20)
lamppost(20, 19)


def dead_tree(x, z, h, s=1):
    """What passes for a tree here."""
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "grass")
    for a in range(-2, 3):
        for b in range(-2, 3):
            if max(abs(a), abs(b)) == 2:
                d.set(x + a, 0, z + b, "trim")
    tube(curve((x, 1, z), (x + s, h * 0.5, z), (x - s, h, z)), 0.5, 0.4, "wood_log[axis=y]")
    for (a, b), y in zip(((3, 0), (-3, 1), (0, 3), (1, -3)), (h - 3, h - 2, h - 1, h - 2)):
        tube(curve((x, y - 1, z), (x + a, y - 1, z + b), (x + a, y + 2, z + b)), 0.5, 0.4, "wood_log[axis=y]")


for i, (x, z) in enumerate(((5, 75), (74, 75))):
    dead_tree(x, z, 7 - i, 1 if i % 2 else -1)
for x in (28, 52):
    lamppost(x, 74)
for x in (11, 12, 22, 23, 57, 67, 68):
    d.set(x, 1, 72, stairs("wood", "north"))
# The queue spilled out of the gate: rails, and what people put down to pay
for x in (34, 46):
    d.box(x, 1, 72, x, 1, 75, RAIL)
# An hourglass of soul sand where the axis meets the pavement, either side
for x in (22, 58):
    d.box(x - 1, 1, 75, x + 1, 1, 77, "trim")
    d.walls(x - 1, 2, 75, x + 1, 5, 77, lambda a, y, b: "trim_wall" if a != x and b != 76 else None)
    d.set(x, 2, 76, "soul_sand")
    d.set(x, 3, 76, "red_stained_glass")
    d.set(x, 4, 76, "red_stained_glass")
    d.set(x, 5, 76, "red_stained_glass")
    d.box(x - 1, 6, 75, x + 1, 6, 77, "trim")
    d.set(x, 7, 76, "trim")
    d.set(x, 8, 76, "trim_wall")

# ------------------------------------------------------------------------------------------------ Safety

BURNS = ("barrel", "loot:", "bookshelf", "lectern", "loom", "_wool", "_carpet", "smithing_table", "cartography_table", "note_block", "jukebox", "oak", "spruce", "birch", "hay_block", "red_bed", "composter")
hot = [at for at, block in d.blocks.items() if split(block)[0] in ("lava", "fire", "soul_fire")]
for x, y, z in hot:
    if d.blocks[x, y, z] == "lava":
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            beside = d.get(x + a, y + b, z + c)
            assert beside is not None and beside != "air", f"Lava leaks at {x, y, z}"
for (x, y, z), block in d.blocks.items():
    if any(word in block for word in BURNS) and not block.startswith("wood"):
        for a, b, c in hot:
            if max(abs(a - x), abs(b - y), abs(c - z)) < 4:
                print("Would burn:", (x, y, z), block, "near", (a, b, c))
                break

d.save()
