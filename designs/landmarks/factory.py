"""The great duck works: a factory that made rubber ducks, and nothing else, for as long as anyone can remember.

  North    pigment silos | compound house, where the rubber is boiled | engine and boiler house | two chimneys
  Middle   canteen | the sawtooth hall, where you can follow a duck from the press to the crate | warehouse, loading docks
  South    offices with a round corner | gate and forecourt | the water tower: a bath on legs, with someone in it

The line in the hall: presses, trimming bench, overhead chain, spray booths, the test pool, inspection, packing.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("factory", "Great factory", entrance=42)

WHITE, PALE, GREY, BLACK = "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
DUCK, BEAK = "yellow_concrete", "orange_concrete"
TEAL = "waxed_oxidized_cut_copper"            # Everything the works painted itself is this green
TEAL_BARS = "waxed_oxidized_copper_bars"
STEEL = "polished_deepslate"
TUBE = "polished_basalt"
LAMP = "redstone_lamp"
BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
GLASS = "glass_pane"
DADO = "dark_prismarine"


# ------------------------------------------------------------------------------------------------ Tools

def face(side, plane):
    """A pen for one façade: put(along, layer, out, block); out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    """The directions of lower and higher `along` on this façade."""
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def right(side, turns=1):
    return ORDER[(ORDER.index(side) + turns) % 4]


def checker(one, two, size=1):
    return lambda x, y, z: one if (x // size + z // size) % 2 else two


def deep_window(side, plane, a1, a2, y1, y2, arch=True, glass=GLASS):
    """A big window through a double wall: frame in the outer skin, glass in the inner one."""
    put = face(side, plane)
    low, high = ends(side)
    middle, half = (a1 + a2) / 2, (a2 - a1 + 1) / 2
    for a in range(a1, a2 + 1):
        crown = y2 if not arch else math.floor(y2 - half + math.sqrt(half ** 2 - (a - middle) ** 2) + 0.5)
        for y in range(y1, crown + 1):
            put(a, y, 0, "air")
            put(a, y, -1, glass)
        put(a, crown + 1, 0, "trim")
        if arch and crown < y2:
            put(a, crown, 0, stairs("trim", low if a < middle else high, top=True))
        put(a, y1 - 1, 0, "trim")
        put(a, y1 - 1, 1, slab("trim", top=True))
    for a in (a1 - 1, a2 + 1):
        for y in range(y1 - 1, y2 - (2 if arch else 0) + 1):
            put(a, y, 0, "trim" if y % 3 == 0 or y == y1 - 1 else "accent")


def window(side, plane, a1, a2, y1, y2, sill=True, head=True, glass=GLASS):
    """A plain window in a single wall, with a stone sill and head."""
    put = face(side, plane)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, glass)
        if sill:
            put(a, y1 - 1, 1, slab("trim", top=True))
        if head:
            put(a, y2 + 1, 0, "trim")


def pier(side, plane, a, y1, y2, out=1, block="accent", cap=True):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, out, block)
    if y1 <= 1:
        put(a, 1, out, "foundation")
    if cap:
        put(a, y2 + 1, out, slab("trim"))


def course(side, plane, a1, a2, y, block=None, out=1):
    """A string course; it leaves alone what already stands there."""
    dx, dz = SIDES[side]
    for a in range(a1, a2 + 1):
        at = (plane + dx * out, y, a) if dx else (a, y, plane + dz * out)
        if d.get(*at) is None:
            d.set(*at, block or slab("trim"))


def cornice(side, plane, a1, a2, y, out=1):
    course(side, plane, a1, a2, y, stairs("trim", opposite(side), top=True), out)


def low_gable(x1, z1, x2, z2, y, ridge="z", material="roof", gable="wall", inset=1):
    """A roof that rises one layer for every two blocks. Returns the layer of the ridge."""
    a1, a2 = (x1, x2) if ridge == "z" else (z1, z2)
    n1, n2 = (z1, z2) if ridge == "z" else (x1, x2)
    top = y
    for a in range(a1, a2 + 1):
        i = min(a - a1, a2 - a)
        h = y + i // 2
        top = max(top, h)
        for n in range(n1, n2 + 1):
            at = (a, h, n) if ridge == "z" else (n, h, a)
            d.set(*at, material if i % 2 else slab(material))
            if gable and n in (n1 + inset, n2 - inset) and i:
                for up in range(y, h):
                    d.set(at[0], up, at[2], gable)
    return top


def parapet(x1, z1, x2, z2, y, skip=lambda x, z: False, block="wall"):
    def put(x, _, z):
        if not skip(x, z):
            d.set(x, y + 1, z, block)
            d.set(x, y + 2, z, slab("trim"))
    d.walls(x1, y + 1, z1, x2, y + 1, z2, put)


def sculpt(x1, y1, z1, x2, y2, z2, fn, hollow=False):
    """Fills the cells for which fn(x, y, z) names a block, in half steps so that slopes come out smooth. Blocks named
    here must have slabs. `hollow` leaves a shell."""
    cells = {}
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(y1, y2 + 1):
                low, high = fn(x, y - 0.25, z), fn(x, y + 0.25, z)
                if low or high:
                    cells[x, y, z] = (low or high, bool(low), bool(high))
    full = {at for at, (_, low, high) in cells.items() if low and high}
    for (x, y, z), (block, low, high) in cells.items():
        if hollow and all((x + a, y + b, z + c) in full for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            d.blocks.pop((x, y, z), None)
            continue
        d.set(x, y, z, block if low and high else slab(block, top=high))


def duck(cx, y, cz, a, facing, body=DUCK, beak=BEAK, eye=BLACK, hollow=False, bare=False):
    """A duck sitting on layer y - 1, `a` half as long as its body. About 2.2 a long, 1.4 a wide and 1.8 a high."""
    fx, fz = SIDES[facing]
    sx, sz = SIDES[right(facing)]

    def ball(u, v, w, cu, cv, cw, ru, rv, rw):
        return ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2 + ((w - cw) / rw) ** 2 <= 1

    def fn(x, h, z):
        u = ((x - cx) * fx + (z - cz) * fz) / a
        w = abs((x - cx) * sx + (z - cz) * sz) / a
        v = (h - y + 0.5) / a
        if not bare:
            if ball(u, v, w, 0.84, 1.50, 0.34, 0.13, 0.13, 0.11):
                return eye
            if ball(u, v, w, 1.0, 1.18, 0, 0.36, 0.13, 0.30):
                return beak
        if ball(u, v, w, 0.52, 1.30, 0, 0.50, 0.50, 0.50):
            return body
        if ball(u, v, w, 0.0, 0.46, 0, 1.0, 0.56, 0.72) or ball(u, v, w, 0.3, 0.7, 0, 0.6, 0.5, 0.5):
            return body
        if ball(u, v, w, -0.86, 0.80 + (-0.86 - u) * 0.35, 0, 0.36, 0.26, 0.26):
            return body
        if ball(u, v, w, -0.18, 0.62, 0.66, 0.52, 0.27, 0.16):
            return body
        return None

    r = math.ceil(a * 1.5) + 1
    sculpt(math.floor(cx) - r, y, math.floor(cz) - r, math.ceil(cx) + r, y + math.ceil(a * 1.9), math.ceil(cz) + r, fn, hollow)


def mduck(x, y, z, facing, stage=3, body="yellow", beak="orange"):
    """A duck as it comes down the line, three blocks long, its middle at x, z. Stage 0 has come out of the press
    without a tail, 1 is trimmed, 2 has a beak, 3 has eyes and is finished."""
    dx, dz = SIDES[facing]
    if stage or stage is None:
        d.set(x - dx, y, z - dz, stairs(body + "_concrete", facing))
    d.set(x, y, z, body + "_concrete")
    d.set(x + dx, y, z + dz, stairs(body + "_concrete", opposite(facing), top=True))
    d.set(x, y + 1, z, body + "_concrete")
    if stage >= 2:
        d.set(x + dx, y + 1, z + dz, slab(beak + "_concrete"))
    if stage >= 3:
        for side in (right(facing), right(facing, 3)):
            sx, sz = SIDES[side]
            d.set(x + sx, y + 1, z + sz, f"polished_blackstone_button[face=wall,facing={side}]")


def stair(x, z, floors, main="north", floor="floor", cage=BARS):
    """A staircase with a turn on every half storey, in 5 x 7 blocks from x, z; the main landings lie on the `main` side."""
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
                d.box(x + 2, level + 1, at(row), x + 2, level + 5, at(row), cage)


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 87, 0, 87, "paving")
d.box(2, 0, 3, 21, 0, 25, "grass")                                  # The workers' garden
d.box(2, 0, 47, 3, 0, 83, "grass")
d.box(22, 0, 68, 76, 0, 83, "cobbles")
d.box(77, 0, 0, 86, 0, 87, "road")                                  # Lorries: in from the south, out to the north
d.box(22, 0, 0, 76, 0, 5, "cobbles")
d.box(46, 0, 6, 76, 0, 29, "cobbles")

# ------------------------------------------------------------------------------------------------ The sawtooth hall

HX1, HX2, HZ1, HZ2 = 21, 62, 28, 67
TEETH = [22 + 8 * i for i in range(5)]


def ridge(x):
    """The layer of the roof above x."""
    return 19 - (x - 22) % 8


d.box(HX1, 0, HZ1, HX2, 0, HZ2, "foundation")
d.box(HX1 + 2, 0, HZ1 + 2, HX2 - 2, 0, HZ2 - 2, PALE)
for x in range(HX1, HX2 + 1):
    top = 12 if x == HX1 else 19 if x == HX2 else ridge(x)
    for z in range(HZ1, HZ2 + 1):
        edge = x in (HX1, HX2) or z in (HZ1, HZ2)
        lining = x in (HX1 + 1, HX2 - 1) or z in (HZ1 + 1, HZ2 - 1)
        if edge:
            d.box(x, 1, z, x, top - 1 if x not in (HX1, HX2) else 11, z, "wall")
            d.set(x, 1, z, "foundation")
        elif lining:
            d.box(x, 1, z, x, top - 1, z, lambda x, y, z: DADO if y <= 2 else "smooth_quartz" if y == 3 else WHITE)
for x0 in TEETH:
    for z in range(HZ1, HZ2 + 1):
        frame = z in (HZ1, HZ1 + 1, HZ2 - 1, HZ2)
        mullion = (z - HZ1) % 8 == 0
        d.set(x0, 12, z, "accent")
        for y in range(13, 19):
            d.set(x0, y, z, "wall" if frame else log("wood_beam") if mullion else GLASS)
        d.set(x0, 19, z, "roof")
        d.set(x0 - 1, 19, z, stairs("roof", "east"))
        for k in range(1, 8):
            d.set(x0 + k, 19 - k, z, stairs("roof", "west"))
        if (z - HZ1) % 8 == 0 and not frame:                        # Rafters
            for k in range(1, 8):
                d.set(x0 + k, 18 - k, z, stairs("wood", "east", top=True))
    for z in (HZ1, HZ2):                                            # Raking copings on both gables
        for k in range(1, 8):
            d.set(x0 + k, 19 - k, z, "wall")
            d.set(x0 + k, 20 - k, z, stairs("trim", "west"))
        d.box(x0, 1, z, x0, 20, z, "accent")
        d.set(x0, 21, z, "trim")
        d.set(x0 - 1, 19, z, None)
        d.set(x0, 22, z, slab("trim"))
d.box(HX2, 12, HZ1, HX2, 13, HZ2, "wall")
d.box(HX2, 14, HZ1, HX2, 14, HZ2, slab("trim"))
d.box(HX2 - 1, 12, HZ1, HX2 - 1, 12, HZ2, stairs("roof", "west"))
d.box(HX2 - 1, 13, HZ1, HX2 - 1, 13, HZ2, None)

for side, plane in (("south", HZ2), ("north", HZ1)):
    for x in TEETH + [HX2]:
        if side == "south" and x == 38 or side == "north" and x < 47:
            continue
        pier(side, plane, x, 1, 20 if x != HX2 else 13)
        face(side, plane)(x, 8, 1, "trim")
    for x0 in TEETH:
        if side == "south" and x0 == 38 or side == "north" and x0 < 46:
            continue
        deep_window(side, plane, x0 + 2, x0 + 6, 4, 10)
        put = face(side, plane)
        for a, y in ((x0 + 1, 14), (x0 + 2, 14), (x0 + 1, 15), (x0 + 2, 15)):   # A pair of lights in the tall end
            put(a, y, 0, GLASS)
            put(a, y, -1, "air")
        for a in (x0 + 1, x0 + 2):
            put(a, 13, 1, slab("trim", top=True))
            put(a, 16, 0, "trim")

# The frontispiece over the main door: an arch, the clock, stepped shoulders and a gilded duck
FX, FZ = 42, 69
d.box(36, 0, 66, 48, 0, 70, "foundation")
d.box(36, 1, 67, 48, 20, 69, "wall")
d.box(37, 1, 66, 47, 11, 66, "wall")
for x in (36, 37, 47, 48):
    d.box(x, 1, 69, x, 22, 70, "accent")
    d.box(x, 1, 69, x, 2, 70, "foundation")
    d.box(x, 9, 70, x, 9, 70, "trim")
    d.box(x, 23, 69, x, 23, 70, slab("trim"))
for x, y in [(x, 21) for x in range(38, 47)] + [(x, 22) for x in range(38, 47)] + [(x, 23) for x in range(39, 46)] + [(x, 24) for x in range(40, 45)]:
    d.box(x, y, 68, x, y, 69, "wall" if y < 24 else "trim")
for x in (38, 46):
    d.box(x, 23, 68, x, 23, 69, slab("trim"))
for x in (39, 45):
    d.box(x, 24, 68, x, 24, 69, slab("trim"))
for x in (40, 44, 41, 43, 42):
    d.box(x, 25, 68, x, 25, 69, slab("trim"))
for y in range(1, 10):                                             # The arch, three deep, and a glazed fanlight
    for x in range(37, 48):
        r = math.hypot(x - 42, max(0, y - 6))
        if r <= 3.3 and x in range(39, 46):
            d.box(x, y, 66, x, y, 70, "air")
            if y >= 6:
                d.set(x, y, 67, GLASS)
        elif r <= 4.4 and 38 <= x <= 46:
            d.set(x, y, 69, "trim")
            d.set(x, y, 70, "trim" if (x + y) % 2 or y < 6 else "accent")
d.box(39, 5, 67, 45, 5, 67, "trim")
for x in range(37, 48):
    d.set(x, 11, 70, stairs("trim", "north", top=True))
    d.set(x, 20, 70, stairs("trim", "north", top=True))
for x in range(38, 47):                                            # The works clock, ten past four
    for y in range(11, 20):
        r = math.hypot(x - 42, y - 15.5 + 0.5)
        if r <= 2.9:
            d.set(x, y, 70, WHITE)
        elif r <= 4.1:
            d.set(x, y, 70, "trim")
for x, y in ((42, 18), (42, 12), (39, 15), (45, 15)):
    d.set(x, y, 70, "trim")
for x, y in ((42, 15), (42, 16), (42, 17), (43, 14), (44, 14)):
    d.set(x, y, 70, BLACK)
duck(42, 26, 68.5, 2.1, "west", "yellow_concrete")

# ------------------------------------------------------------------------------------------------ Offices

OX1, OX2, OZ1, OZ2 = 4, 21, 47, 79
ROUND = (11, 72)                                                    # The middle of the round corner


def office(x, z, grow=0):
    """Is this inside the offices? The south-west corner is round."""
    if not (OX1 - grow <= x <= OX2 + grow and OZ1 - grow <= z <= OZ2 + grow):
        return False
    return not (x < 11 and z > 72) or math.hypot(x - 11, z - 72) <= 7.35 + grow


def edge(x, z, inside=office):
    return inside(x, z) and any(not inside(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1))


def glazed(x, z):
    """Does this part of the outer wall have windows?"""
    if x < 11 and z > 72:
        return True
    if x == OX1:
        return 49 <= z <= 71 and z % 6 not in (0, 1)
    if z == OZ2:
        return x not in (11, 13, 18, 21)
    return x == OX2 and z > 71 and z not in (75, 79)


LININGS = {0: (DADO, WHITE), 5: ("yellow_terracotta", "white_terracotta"), 10: ("dark_oak_planks", "stripped_spruce_wood")}
for x in range(0, 24):
    for z in range(45, 83):
        if edge(x, z):
            d.set(x, 0, z, "foundation")
            d.box(x, 1, z, x, 15, z, "wall")
            d.set(x, 1, z, "foundation")
            d.set(x, 16, z, "wall")
            d.set(x, 17, z, slab("trim"))
            if glazed(x, z):
                for level in (0, 5, 10):
                    d.box(x, level + 2, z, x, level + 4, z, GLASS)
        elif office(x, z):
            for level in (0, 5, 10):
                d.set(x, level, z, "floor")
            d.set(x, 15, z, "flat_roof")
            beside = [(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if edge(x + a, z + b)]
            if beside:                                              # Plaster and panelling, with deep window sills
                for level, (dado, plain) in LININGS.items():
                    d.set(x, level + 1, z, dado)
                    if not any(glazed(*at) for at in beside):
                        d.box(x, level + 2, z, x, level + 4, z, plain)
        elif office(x, z, 1) and not (x == OX2 + 1 and z < 71) and z > 46:
            if x > 3 or z > 72:
                d.set(x, 1, z, "foundation")
            for level in (5, 10):
                d.set(x, level, z, slab("trim", top=True))
                d.set(x, level + 1, z, slab("trim", top=True))
            d.set(x, 1, z, slab("trim", top=True) if x == 3 and z <= 72 else None)
            d.set(x, 15, z, "trim")
            d.set(x, 14, z, stairs("trim", "east" if x < OX1 else "north" if z > OZ2 else "west", top=True))
for z in (48, 54, 60, 66, 72):
    pier("west", OX1, z, 1, 17)
    pier("west", OX1, z + 1, 1, 17) if z < 72 else None
for x in (13, 18, 21):
    pier("south", OZ2, x, 1, 17)
for z in (71, 75, 79):
    pier("east", OX2, z, 1, 17)
d.box(22, 1, 80, 22, 17, 80, "accent")
d.set(22, 18, 80, slab("trim"))


def rotunda(x, z, r):
    return math.hypot(x - ROUND[0], z - ROUND[1]) <= r


# The drawing office: a round lantern of glass over the corner, under its own dome
for x in range(2, 21):
    for z in range(63, 82):
        wall = rotunda(x, z, 7.35) and not rotunda(x, z, 6.35)
        if wall:
            turn = round(math.degrees(math.atan2(z - 72, x - 11)) / 30) * 30
            post = math.hypot(x - 11 - 6.9 * math.cos(math.radians(turn)), z - 72 - 6.9 * math.sin(math.radians(turn))) < 0.75
            d.box(x, 16, z, x, 21, z, lambda x, y, z: "wall" if y == 16 else "accent" if post or y == 21 else GLASS)
        elif rotunda(x, z, 7.35):
            d.set(x, 15, z, "floor")
            d.clear(x, 16, z, x, 17, z)
        if rotunda(x, z, 8.4) and not rotunda(x, z, 7.35):
            d.set(x, 21, z, slab("trim", top=True))
            if office(x, z):
                d.clear(x, 16, z, x, 17, z) if edge(x, z) and x > 11 else None
sculpt(2, 22, 63, 20, 28, 81, lambda x, y, z: "roof" if (math.hypot(x - 11, z - 72) / 7.9) ** 2 + ((y - 21.5) / 5.6) ** 2 <= 1 else None, hollow=True)
for x in range(2, 21):                                              # Leave the inside of the dome white and open
    for z in range(63, 82):
        if rotunda(x, z, 6.35) and d.get(x, 22, z) == "roof":
            d.clear(x, 22, z, x, 22, z)
d.cylinder(11, 27, 72, 1.5, 28, "accent")
d.cylinder(11, 29, 72, 1.5, 29, slab("roof"))
d.box(11, 29, 72, 11, 30, 72, "trim")
d.box(11, 31, 72, 11, 33, 72, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ Canteen

CX1, CX2, CZ1, CZ2 = 4, 20, 26, 46
d.box(CX1, 0, CZ1, CX2, 0, CZ2, "foundation")
d.walls(CX1, 1, CZ1, CX2, 7, CZ2, "wall")
d.walls(CX1, 1, CZ1, CX2, 1, CZ2, "foundation")
low_gable(CX1 - 1, CZ1 - 1, CX2 + 1, CZ2, 8, "z", inset=1)
d.box(CX1 + 1, 8, CZ2, CX2 - 1, 11, CZ2, "wall")
d.box(9, 11, 30, 15, 13, 42, lambda x, y, z: ("accent" if z in (30, 42) or (z - 30) % 4 == 0 else GLASS) if x in (9, 15) or z in (30, 42) else None)
for x in range(10, 15):                                            # Open the roof below the lantern
    d.clear(x, 8, 31, x, 12, 41)
low_gable(8, 29, 16, 43, 14, "z")
for z in range(26, 47, 5):
    pier("west", CX1, z, 1, 8 if z < 46 else 7)
    d.set(3, 9, z, None)
for z in range(27, 46, 5):
    window("west", CX1, z + 1, z + 2, 3, 6)
    d.box(CX1, 2, z + 1, CX1, 2, z + 2, "wall")
for x in (4, 8, 16, 20):
    pier("north", CZ1, x, 1, 8)
for x1, x2 in ((5, 7), (17, 19)):
    window("north", CZ1, x1, x2, 3, 5)
d.box(10, 9, 26, 14, 10, 26, GLASS)

# ------------------------------------------------------------------------------------------------ Compound house

MX1, MX2, MZ1, MZ2 = 22, 45, 6, 27
d.box(MX1, 0, MZ1, MX2, 0, MZ2, "foundation")
d.walls(MX1, 1, MZ1, MX2, 22, MZ2, "wall")
d.walls(MX1, 1, MZ1, MX2, 1, MZ2, "foundation")
d.box(MX1 + 1, 21, MZ1 + 1, MX2 - 1, 21, MZ2 - 1, "flat_roof")
parapet(MX1, MZ1, MX2, MZ2, 22)
for side, plane, piers in (("north", MZ1, (22, 26, 30, 37, 41, 45)), ("west", MX1, (6, 11, 16, 21, 27)), ("east", MX2, (6, 11, 16, 21, 27))):
    for a in piers:
        pier(side, plane, a, 1, 24)
    for a, b in zip(piers, piers[1:]):
        cornice(side, plane, a + 1, b - 1, 21)
        course(side, plane, a + 1, b - 1, 7)
        for y1, y2 in ((3, 5), (9, 12), (15, 18)):
            if side == "north" and a == 30 or side == "west" and y1 == 15 and a == 11:
                continue
            window(side, plane, a + 2, b - 2, y1, y2)
cornice("south", MZ2, MX1, MX2, 21)
# The hoist: a gabled head that hangs over the railway siding
d.box(30, 1, 4, 37, 1, 6, "cobbles")
d.box(31, 2, 6, 36, 5, 6, "air")
d.box(31, 6, 6, 36, 6, 6, "trim")
for level in (7, 14):
    d.box(32, level + 1, 6, 35, level + 3, 6, "air")
    d.box(32, level + 4, 6, 35, level + 4, 6, "trim")
    d.box(31, level, 5, 36, level, 5, "trim")
d.box(30, 21, 3, 37, 21, 12, "wood")
d.walls(30, 22, 3, 37, 26, 12, "wall")
for x in (30, 37):
    for z in (3, 12):
        d.box(x, 22, z, x, 26, z, "accent")
    for z in (3, 4, 5):
        d.set(x, 20 - (5 - z) // 2 - (1 if z == 5 else 0), z, stairs("trim", "south", top=True))
d.gable_roof(29, 2, 38, 13, 27, "z")
for x in (32, 33, 34, 35):
    d.box(x, 23, 3, x, 25, 3, GLASS)
d.box(33, 28, 3, 34, 29, 3, GLASS)

# ------------------------------------------------------------------------------------------------ Boiler house

BX1, BX2, BZ1, BZ2 = 48, 69, 7, 27
d.box(BX1, 0, BZ1, BX2, 0, BZ2, "foundation")
d.walls(BX1, 1, BZ1, BX2, 11, BZ2, "wall")
d.walls(BX1, 1, BZ1, BX2, 1, BZ2, "foundation")
top = low_gable(BX1 - 1, BZ1 - 1, BX2 + 1, BZ2 + 1, 12, "x")
d.clear(53, 15, 16, 64, 17, 18)
d.box(52, 16, 15, 65, 18, 19, lambda x, y, z: ("accent" if x in (52, 65) else "wood_trapdoor[facing=north,half=bottom,open=true]" if z == 15 else "wood_trapdoor[facing=south,half=bottom,open=true]") if x in (52, 65) or z in (15, 19) else None)
low_gable(51, 14, 66, 20, 19, "x", gable=None)
for x in range(BX1, BX2 + 1, 7):
    for side, plane in (("north", BZ1), ("south", BZ2)):
        pier(side, plane, x, 1, 11, cap=False)
for x0 in (49, 56, 63):
    for side, plane in (("north", BZ1), ("south", BZ2)):
        put = face(side, plane)
        for a in range(x0 + 1, x0 + 5):
            for y in range(4, 10):
                if y < 9 or a in (x0 + 2, x0 + 3):
                    put(a, y, 0, BARS if y == 6 else GLASS)
                else:
                    put(a, y, 0, stairs("trim", "west" if a == x0 + 1 else "east", top=True))
            put(a, 3, 1, slab("trim", top=True))
            put(a, 10, 0, "trim")
for z in (7, 12, 17, 22, 27):
    pier("east", BX2, z, 1, 11, cap=False)
    pier("west", BX1, z, 1, 11, cap=False)
for z in (8, 13, 18, 23):
    window("east", BX2, z + 1, z + 2, 4, 8)
d.box(BX1, 12, 14, BX1, 14, 20, "wall")

# Chimneys: a square foot, a round shaft that narrows, bands of the other stone and a flared crown
def chimney(cx, cz, height):
    d.box(cx - 4, 0, cz - 4, cx + 4, 0, cz + 4, "foundation")
    d.walls(cx - 4, 1, cz - 4, cx + 4, 9, cz + 4, "wall")
    d.walls(cx - 4, 1, cz - 4, cx + 4, 1, cz + 4, "foundation")
    for x in (cx - 4, cx + 4):
        for z in (cz - 4, cz + 4):
            d.box(x, 1, z, x, 9, z, "accent")
    d.box(cx - 3, 10, cz - 3, cx + 3, 10, cz + 3, "wall")
    for y in range(9, 11):
        for i in range(-4, 5):
            for x, z, f in ((cx + i, cz - 4, "south"), (cx + i, cz + 4, "north"), (cx - 4, cz + i, "east"), (cx + 4, cz + i, "west")):
                d.set(x, 10, z, stairs("trim", f))
    for y in range(11, height + 1):
        t = (y - 11) / (height - 11)
        r = 3.55 if t < 0.35 else 3.0 if t < 0.72 else 2.55
        band = y in (12, 13) or t > 0.35 and y - round(11 + 0.35 * (height - 11)) in (1, 2) or t > 0.72 and y - round(11 + 0.72 * (height - 11)) in (1, 2)
        d.cylinder(cx, y, cz, r, y, "accent" if band else "wall", inner=1.5)
    for y, r, block in ((height - 3, 3.2, "trim"), (height - 1, 3.2, "accent"), (height, 3.8, "trim"), (height + 1, 3.2, "wall")):
        d.cylinder(cx, y, cz, r, y, block, inner=1.5)
    d.clear(cx - 1, 1, cz - 1, cx + 1, height + 3, cz + 1)


chimney(74, 23, 56)
chimney(74, 11, 48)

# ------------------------------------------------------------------------------------------------ Warehouse and docks

WX1, WX2, WZ1, WZ2 = 62, 76, 31, 66
d.box(WX1 + 1, 0, WZ1, WX2, 1, WZ2, "foundation")
d.walls(WX1 + 1, 2, WZ1, WX2, 10, WZ2, "wall")
d.box(WX1 + 1, 10, WZ1 + 1, WX2 - 1, 10, WZ2 - 1, "flat_roof")
parapet(WX1 + 1, WZ1, WX2, WZ2, 10, lambda x, z: x == WX1 + 1)
for z in (31, 38, 45, 52, 59, 66):
    pier("east", WX2, z, 1, 11)
for x in (63, 67, 72, 76):
    pier("south", WZ2, x, 1, 11)
    pier("north", WZ1, x, 1, 11)
for x1, x2 in ((64, 66), (73, 75)):
    window("south", WZ2, x1, x2, 5, 7)
    window("north", WZ1, x1, x2, 5, 7)
DOORS = (32, 39, 46, 53, 60)
for z in DOORS:
    if z == 60:
        window("east", WX2, 61, 64, 5, 7)
        continue
    d.box(WX2, 2, z + 1, WX2, 5, z + 4, "air")
    d.box(WX2, 6, z + 1, WX2, 6, z + 4, "trim")
    d.box(WX2, 5 if z != 46 else 3, z + 1, WX2, 5, z + 4, f"iron_trapdoor[facing=east,half=bottom,open=true]")
    d.box(WX2 + 1, 1, z + 1, WX2 + 1, 1, z + 4, slab("trim", top=True))
d.box(77, 8, 32, 79, 8, 59, slab("roof", top=True))                # One long canopy
d.box(80, 8, 32, 80, 8, 59, "wood")
for z in (38, 45, 52, 59, 31):
    d.set(77, 7, z, stairs("wood", "west", top=True))
    d.set(78, 7, z, slab("wood", top=True))

# ------------------------------------------------------------------------------------------------ The water tower

TX, TZ, TUB = 66, 76, 22


def tub(x, y, z, grow=0.0):
    """Inside the bath? Its walls lean outwards and its ends are round."""
    lean = (y - TUB) * 0.14
    half_x, half_z = 9.2 + lean + grow, 5.2 + lean * 0.8 + grow
    if y < TUB:
        return False
    straight = half_x - half_z
    dx = max(0, abs(x - TX) - straight)
    return math.hypot(dx, z - TZ) <= half_z


for y in range(TUB, TUB + 8):
    for x in range(TX - 13, TX + 14):
        for z in range(TZ - 9, TZ + 10):
            if y < TUB + 7 and tub(x, y, z) and (y == TUB or not tub(x, y, z, -1.1)):
                d.set(x, y, z, WHITE)
            elif y == TUB + 6 and tub(x, y, z, 1.0) and not tub(x, y, z, 0):
                d.set(x, y, z, slab("smooth_quartz", top=True))    # The rolled rim
            elif TUB < y <= TUB + 4 and tub(x, y, z, -1.1):
                d.set(x, y, z, "water")
            elif TUB < y < TUB + 7 and tub(x, y, z, -1.1):
                d.clear(x, y, z, x, y, z)
duck(TX - 1, TUB + 3, TZ, 7.6, "west", hollow=True)


for x in range(TX - 13, TX + 14):                                   # Windows for eyes
    for y in range(TUB + 10, TUB + 18):
        for z in range(TZ - 9, TZ + 10):
            if (d.get(x, y, z) or "").startswith(BLACK):
                d.set(x, y, z, "tinted_glass")

# Its legs end in claws, as the legs of a bath should
LEGS = [(TX - 8, TZ - 5, "west", "north"), (TX + 7, TZ - 5, "east", "north"), (TX - 8, TZ + 4, "west", "south"), (TX + 7, TZ + 4, "east", "south")]
for x, z, we, ns in LEGS:
    ex, sz = SIDES[we][0], SIDES[ns][1]
    d.box(x, 1, z, x + 1, 21, z + 1, "accent")
    for y in (6, 12, 17):
        d.box(x, y, z, x + 1, y, z + 1, "trim")
    ox, oz = (x if ex < 0 else x + 1), (z if sz < 0 else z + 1)
    for y, reach in ((21, 1), (20, 1), (1, 2), (2, 1)):
        if y > 5:
            d.box(ox + ex, y, z, ox + ex, y, z + 1, "trim" if y == 21 else stairs("trim", opposite(we), top=True))
            d.box(x, y, oz + sz, x + 1, y, oz + sz, "trim" if y == 21 else stairs("trim", opposite(ns), top=True))
        else:
            d.box(ox + ex * reach, y, z, ox + ex * reach, y, z + 1, stairs("trim", opposite(we)))
            d.box(x, y, oz + sz * reach, x + 1, y, oz + sz * reach, stairs("trim", opposite(ns)))
            if reach == 2:
                d.box(ox + ex, 1, z, ox + ex, 1, z + 1, "trim")
                d.box(x, 1, oz + sz, x + 1, 1, oz + sz, "trim")
                d.set(ox + ex, 1, oz + sz, stairs("trim", opposite(ns)))
    for y, reach in ((21, 3), (20, 2), (19, 1)):                    # Arched braces under the bath
        for i in range(1, reach + 1):
            last = i == reach
            d.box(x + (0 if ex > 0 else 1) - ex * i, y, z, x + (0 if ex > 0 else 1) - ex * i, y, z + 1, stairs("trim", we, top=True) if last else "trim")
for z in (TZ - 5, TZ + 5):
    d.box(TX - 6, 17, z, TX + 6, 17, z, log("wood_beam", "x"))
for x in (TX - 8, TX + 8):
    d.box(x, 17, TZ - 3, x, 17, TZ + 3, log("wood_beam", "z"))
for z in (TZ - 2, TZ + 2):
    d.box(TX - 7, 17, z, TX + 7, 17, z, log("wood_beam", "x"))

# The stair winds up round the water pipe
steps = {}
ring = [("north", [(-2, 1), (-2, 0), (-2, -1)], (-2, -2)), ("east", [(-1, -2), (0, -2), (1, -2)], (2, -2)),
        ("south", [(2, -1), (2, 0), (2, 1)], (2, 2)), ("west", [(1, 2), (0, 2), (-1, 2)], (-2, 2))]
d.box(TX - 3, 17, TZ - 3, TX + 3, 17, TZ + 3, "wood")
y = 0
for k in range(6):
    way, cells, corner = ring[k % 4]
    for a, b in cells:
        if y < 17:
            y += 1
            for up in range(1, 4):
                d.clear(TX + a, y + up, TZ + b, TX + a, y + up, TZ + b)
            d.set(TX + a, y, TZ + b, stairs("trim", way))
            d.set(TX + a, y - 1, TZ + b, stairs("trim", opposite(way), top=True)) if y > 1 else None
            oa, ob = (3 if a == 2 else -3 if a == -2 else a), (3 if b == 2 else -3 if b == -2 else b)
            if y < 16:
                d.set(TX + oa, y + 1, TZ + ob, TEAL_BARS)
                d.set(TX + oa, y, TZ + ob, TEAL_BARS)
    if y < 17:
        a, b = corner
        for up in range(1, 4):
            d.clear(TX + a, y + up, TZ + b, TX + a, y + up, TZ + b)
        d.set(TX + a, y, TZ + b, "trim")
        for oa, ob in ((a * 3 // 2, b), (a, b * 3 // 2)):
            if y < 15:
                d.set(TX + oa, y + 1, TZ + ob, TEAL_BARS)
for x in range(TX - 3, TX + 4):
    for z in range(TZ - 3, TZ + 4):
        if max(abs(x - TX), abs(z - TZ)) == 3:
            d.set(x, 18, z, TEAL_BARS)
d.clear(TX - 1, 18, TZ - 2, TX - 1, 18, TZ - 2)
d.box(TX, 0, TZ, TX, TUB + 3, TZ, "waxed_exposed_cut_copper")
d.box(TX - 1, TUB + 1, TZ, TX + 1, TUB + 2, TZ + 2, WHITE)
d.box(TX, 18, TZ + 1, TX, TUB + 3, TZ + 1, "ladder[facing=south]")
d.box(TX, 1, TZ, TX, TUB + 2, TZ, "waxed_exposed_cut_copper")

# Inside the duck: somebody moved in, and slept in its belly
DY = TUB + 3                                                        # The layer of its floor
d.set(TX, DY, TZ, DUCK)
d.box(TX - 5, DY + 1, TZ - 2, TX + 4, DY + 1, TZ + 3, lambda x, y, z: "orange_carpet" if d.get(x, y, z) is None and d.get(x, y - 1, z) == DUCK else None)
NECK = TX - 5
d.box(NECK, DY + 1, TZ, NECK, DY + 7, TZ, DUCK)
d.box(NECK + 1, DY + 1, TZ, NECK + 1, DY + 7, TZ, "ladder[facing=east]")
for x in range(TX - 11, TX):                                        # A floor in its head
    for z in range(TZ - 4, TZ + 5):
        if d.get(x, DY + 7, z) is None and math.hypot(x - (TX - 5), z - TZ) < 4 and (x, z) != (NECK + 1, TZ):
            d.set(x, DY + 7, z, "white_wool")
d.box(NECK + 1, DY + 7, TZ, NECK + 1, DY + 7, TZ, "ladder[facing=east]")
d.bed(TX + 2, DY + 1, TZ - 2, "west", "light_blue")
d.bed(TX + 5, DY + 1, TZ + 1, "north", "pink")
d.set(TX + 4, DY + 1, TZ + 3, "barrel[facing=up]")
d.set(TX + 4, DY + 2, TZ + 3, "white_candle[candles=3,lit=false]")
d.set(TX + 2, DY + 1, TZ + 3, "jukebox")
d.set(TX - 2, DY + 1, TZ - 3, "barrel[facing=up]")
d.set(TX - 3, DY + 1, TZ - 3, "barrel[facing=south]")
d.set(TX - 3, DY + 2, TZ - 3, "potted_dandelion")
d.loot(TX - 1, DY + 1, TZ + 3, "home", "north")
d.loot(NECK, DY + 8, TZ - 2, "treasure", "south")
d.set(NECK - 1, DY + 8, TZ - 2, "yellow_candle[candles=4,lit=false]")
# Out through the back of the neck on to its back, and through the face on to the beak
d.clear(TX - 11, DY + 10, TZ, TX - 8, DY + 11, TZ)

# Taps and a shower at the other end of the bath
COPPER = "waxed_cut_copper"
d.box(TX + 11, TUB + 6, TZ - 1, TX + 11, TUB + 7, TZ + 1, COPPER)
d.box(TX + 12, TUB + 2, TZ, TX + 12, TUB + 21, TZ, COPPER)
d.box(TX + 11, TUB + 2, TZ, TX + 11, TUB + 2, TZ, COPPER)
d.box(TX + 7, TUB + 21, TZ, TX + 12, TUB + 21, TZ, COPPER)
d.box(TX + 6, TUB + 20, TZ - 1, TX + 8, TUB + 20, TZ + 1, COPPER)
d.box(TX + 5, TUB + 19, TZ - 2, TX + 9, TUB + 19, TZ + 2, slab("waxed_cut_copper", top=True))
for side in (-1, 1):
    d.box(TX + 11, TUB + 8, TZ + 2 * side, TX + 11, TUB + 8, TZ + 2 * side, COPPER)
    d.set(TX + 11, TUB + 7, TZ + 2 * side, COPPER)
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(TX + 11 + a, TUB + 9, TZ + 2 * side + b, slab("smooth_quartz") if a or b else "red_concrete" if side < 0 else "blue_concrete")
d.box(TX + 9, TUB + 8, TZ, TX + 11, TUB + 8, TZ, COPPER)
d.set(TX + 9, TUB + 7, TZ, COPPER)
for x, z, r in ((TX + 7, TZ + 3, 1.6), (TX + 6, TZ - 4, 1.4), (TX - 7, TZ + 4, 1.7), (TX - 3, TZ - 5, 1.2), (TX + 8, TZ - 1, 1.2)):  # Foam
    sculpt(int(x - 3), TUB + 5, int(z - 3), int(x + 3), TUB + 6, int(z + 3), lambda a, b, c: "white_wool" if math.hypot(a - x, (b - TUB - 4.6) * 1.2, c - z) <= r and not (d.get(a, round(b), c) or "").startswith("yellow") else None)

# ------------------------------------------------------------------------------------------------ Grounds

def bench(x1, z1, x2, z2, facing, y=1, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def lamppost(x, z, height=4):
    d.box(x, 1, z, x, height, z, "trim_wall")
    d.set(x, 1, z, "trim")
    d.set(x, height + 1, z, LAMP)
    d.set(x, height + 2, z, slab("trim"))


def boundary(side, plane, a1, a2):
    """A low wall with railings and piers."""
    put = face(side, plane)
    for a in range(a1, a2 + 1):
        if (a - a1) % 6 == 0 or a == a2:
            put(a, 1, 0, "foundation")
            put(a, 2, 0, "wall")
            put(a, 3, 0, "trim")
            put(a, 4, 0, slab("trim"))
        else:
            put(a, 1, 0, "wall")
            put(a, 2, 0, BARS)
            put(a, 3, 0, BARS)


d.box(37, 0, 71, 47, 0, 87, "paving")
d.box(41, 0, 71, 43, 0, 87, "paving_2")
d.box(23, 0, 72, 36, 0, 82, "grass")
d.box(14, 0, 80, 17, 0, 87, "paving_2")
d.box(4, 0, 80, 13, 0, 83, lambda x, y, z: None if office(x, z, 1) else "grass")
d.box(18, 0, 81, 21, 0, 83, "grass")
boundary("south", 83, 18, 36)
boundary("south", 83, 48, 76)
boundary("north", 0, 2, 20)
boundary("east", 87, 2, 28)
boundary("east", 87, 66, 84)
boundary("west", 1, 2, 44)

# The gate: two piers with lamps, an iron arch, and a duck in the middle of it
for x in (37, 46):
    d.box(x, 1, 82, x + 1, 7, 83, "accent")
    d.box(x, 1, 82, x + 1, 1, 83, "foundation")
    d.box(x, 4, 82, x + 1, 4, 83, "trim")
    d.box(x, 8, 82, x + 1, 8, 83, "trim")
    d.box(x - 1, 8, 81, x + 2, 8, 84, lambda a, y, z: d.get(a, y, z) or slab("trim", top=True))
    d.box(x, 9, 82, x + 1, 9, 83, LAMP)
    d.box(x, 10, 82, x + 1, 10, 83, slab("trim"))
for x in range(39, 46):
    rise = (0, 1, 2, 2, 2, 1, 0)[x - 39]
    d.set(x, 7 + rise, 83, TEAL)
    d.set(x, 6 + rise, 83, TEAL_BARS)
    if rise and rise < 2:
        d.set(x, 6 + rise, 83, TEAL)
mduck(42, 10, 83, "west")
for x in (39, 45):                                                  # The leaves of the gate, standing open
    d.box(x, 1, 79, x, 4, 82, TEAL_BARS)

# The gatekeeper's lodge
d.box(49, 0, 76, 54, 0, 81, "floor")
d.walls(49, 1, 76, 54, 4, 81, "wall")
d.walls(49, 1, 76, 54, 1, 81, "foundation")
for x in (49, 54):
    for z in (76, 81):
        d.box(x, 1, z, x, 4, z, "accent")
d.box(50, 2, 81, 53, 3, 81, GLASS)
d.box(49, 2, 79, 49, 3, 80, GLASS)
d.door(49, 1, 78, "east")
d.walls(48, 5, 75, 55, 5, 82, slab("trim", top=True))
d.hip_roof(48, 75, 55, 82, 5)
d.box(48, 5, 75, 55, 5, 82, lambda x, y, z: None)
d.box(52, 6, 76, 52, 9, 76, "wall")
d.set(52, 10, 76, "flower_pot")
d.box(50, 1, 80, 53, 1, 80, stairs("wood", "south", top=True))
d.set(51, 2, 80, "bell[attachment=floor,facing=south]")
d.set(53, 2, 80, "potted_poppy")
d.set(51, 1, 79, stairs("wood", "north"))
d.set(53, 1, 77, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_3_occupied=true]")
d.set(53, 2, 77, "chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_4_occupied=true]")
d.set(51, 1, 77, "smoker[facing=south,lit=false]")
d.box(50, 1, 78, 52, 1, 78, "yellow_carpet")

# A duck clipped from a hedge, on the lawn
duck(30, 1, 77, 3.4, "east", body="wood", beak="wood", eye="wood")
for x in range(23, 38):
    for y in range(1, 10):
        for z in range(70, 83):
            block = d.get(x, y, z)
            if block and block.startswith("wood") and z > 70:
                if block == "wood":
                    d.set(x, y, z, "wood_leaves[persistent=true]")
                else:
                    d.clear(x, y, z, x, y, z)
for x in range(24, 37):
    for z in (73, 81):
        if x not in (29, 30, 31):
            d.set(x, 1, z, ("orange_tulip", "azure_bluet", "dandelion", "oxeye_daisy")[(x * 3 + z) % 4] if x % 5 else "wood_leaves[persistent=true]")
d.box(27, 0, 82, 33, 0, 82, "paving")
bench(28, 82, 32, 82, "north")
for z in (73, 78):
    for x in (38, 46):
        lamppost(x, z)
for x, z in ((38, 75), (38, 76), (46, 75)):
    d.set(x, 1, z, "wood_leaves[persistent=true]")
for x in (5, 7, 9, 20, 19):
    d.set(x, 1, 83 if x < 18 else 82, "wood_leaves[persistent=true]" if x % 2 else "orange_tulip")

# Bicycles under the bath
d.box(57, 0, 72, 75, 0, 80, "paving")
d.box(63, 0, 73, 69, 0, 79, "paving_2")
for z in (74, 76, 78):
    d.box(60, 1, z, 62, 1, z, BARS)
    if z != 76:
        d.set(61, 1, z, BARS)
d.box(71, 1, 74, 71, 1, 78, lambda x, y, z: "trim_wall" if z % 2 == 0 else BARS)

# The office door
d.box(15, 1, 79, 16, 2, 79, "air")
d.box(15, 3, 79, 16, 4, 79, GLASS)
d.door(15, 1, 79, "north", hinge="left")
d.door(16, 1, 79, "north", hinge="right", open=True)
d.box(14, 1, 80, 17, 1, 80, "air")
d.box(12, 5, 80, 19, 5, 82, "trim")
d.box(12, 6, 80, 19, 6, 82, slab("trim"))
for x in (12, 19):
    d.box(x, 1, 82, x, 4, 82, "trim_wall")
    d.set(x, 1, 82, "trim")
    d.set(x, 4, 82, "trim")
mduck(16, 7, 81, "west")

# ---- The siding: bales of raw rubber come in under the hoist

d.box(2, 0, 1, 76, 0, 3, "cobbles")
d.box(3, 1, 2, 75, 1, 2, "rail[shape=east_west]")
for x in (2, 76):
    d.box(x, 1, 1, x, 2, 3, log("wood_beam", "z"))


def wagon(x, kind):
    d.box(x, 1, 1, x + 8, 1, 3, lambda a, y, z: STEEL if a - x in (1, 2, 6, 7) and z != 2 else slab(STEEL, top=True))
    d.box(x, 2, 1, x + 8, 2, 3, "wood")
    if kind == "bales":
        for a in range(x + 1, x + 8):
            d.box(a, 3, 1, a, 4 if a - x < 5 else 3, 3, "mushroom_stem" if a - x not in (3, 6) else "packed_mud")
        for a in (x, x + 8):
            d.box(a, 3, 1, a, 4, 3, "wood_fence")
    else:
        d.box(x, 3, 1, x + 8, 5, 3, lambda a, y, z: log("wood_beam") if a in (x, x + 4, x + 8) else "wood")
        d.box(x + 3, 3, 1, x + 5, 4, 3, "air")
        d.box(x, 6, 1, x + 8, 6, 3, lambda a, y, z: slab("roof") if z != 2 else "roof")
        d.set(x + 5, 3, 2, "mushroom_stem")


wagon(29, "bales")
wagon(40, "box")
wagon(8, "box")


# ------------------------------------------------------------------------------------------------ The hall: making a duck

LINE = "yellow_concrete"                                            # Painted lines mark where it is safe to walk
d.box(23, 0, 30, 60, 0, 65, lambda x, y, z: PALE if (x - 22) % 4 and (z - 28) % 4 else "smooth_stone")
d.box(40, 0, 43, 44, 0, 66, lambda x, y, z: LINE if x in (40, 44) and z % 5 else "smooth_quartz")
d.box(39, 0, 67, 45, 0, 70, "paving_2")
for x in (30, 38, 46, 54):
    for z in (36, 44, 52, 60):
        d.box(x, 1, z, x, 11, z, "quartz_pillar[axis=y]")
        d.box(x, 1, z, x, 2, z, TEAL)
        d.set(x, 11, z, TEAL)
        for side in SIDES:
            dx, dz = SIDES[side]
            d.set(x + dx, 11, z + dz, stairs("waxed_oxidized_cut_copper", opposite(side), top=True))
for x in (39, 45):                                                  # Sliding doors, pushed aside
    d.box(x, 1, 66, x, 4, 66, "wood")


def belt(x1, z1, x2, z2, rail=STEEL):
    """A conveyor one duck wide, with its frame."""
    along_x = z1 == z2
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for w in (-1, 0, 1):
                at = (x, 1, z + w) if along_x else (x + w, 1, z)
                n = x if along_x else z
                if w == 0:
                    d.set(*at, BLACK)
                elif (d.get(*at) or "") not in (BLACK, TEAL):
                    d.set(*at, rail if n % 4 == 0 else slab(rail, top=True))


def press(cx, cz, shut):
    """A moulding press: a bed with the lower half of the mould, four columns, and the upper half on its ram."""
    d.box(cx - 2, 1, cz - 2, cx + 2, 1, cz + 2, STEEL)
    for x in (cx - 2, cx + 2):
        for z in (cz - 2, cz + 2):
            d.box(x, 2, z, x, 7, z, TUBE)
    d.box(cx - 1, 2, cz - 2, cx + 1, 2, cz + 2, TEAL)
    low = 3 if shut else 5
    d.box(cx - 1, low, cz - 2, cx + 1, low, cz + 2, TEAL)
    d.box(cx, low + 1, cz, cx, 7, cz, "quartz_pillar[axis=y]")
    if not shut:                                                    # The two hollows, and a duck just out of them
        d.box(cx, 2, cz - 1, cx, 2, cz + 1, DUCK)
        mduck(cx, 3, cz, "south", 0)
        d.set(cx, 5, cz, stairs("yellow_concrete", "south", top=True))
    else:
        d.box(cx, 3, cz - 1, cx, 3, cz + 1, stairs("yellow_concrete", "south", top=True))
        d.box(cx - 1, 3, cz - 2, cx + 1, 3, cz + 2, lambda x, y, z: TEAL if x != cx or abs(z - cz) == 2 else None)
    d.box(cx - 2, 8, cz - 2, cx + 2, 8, cz + 2, TEAL)
    d.box(cx - 1, 9, cz - 1, cx + 1, 9, cz + 1, STEEL)
    d.box(cx, 10, cz, cx, 10, cz, COPPER)
    d.box(cx, 10, cz - 4, cx, 10, cz, COPPER)
    d.set(cx + 2, 4, cz + 3, "polished_blackstone_button[face=wall,facing=south]")
    d.set(cx - 2, 4, cz + 3, "lever[face=wall,facing=south,powered=false]")
    d.set(cx + 2, 3, cz + 3, "stone_button[face=wall,facing=south]")


press(27, 32, False)
press(34, 32, True)
for x in (27, 34):                                                  # Chutes down to the belt
    d.set(x, 1, 35, STEEL)
    d.set(x, 2, 35, stairs("yellow_concrete", "north"))
    for side in (-1, 1):
        d.set(x + side, 1, 35, STEEL)
        d.set(x + side, 2, 35, slab(STEEL))
belt(25, 37, 34, 37)
belt(34, 37, 34, 58)
d.set(34, 1, 37, BLACK)
mduck(32, 2, 37, "east", 0)
for z, stage in ((40, 0), (44, 0), (48, 1), (53, 1), (57, 1)):
    mduck(34, 2, z, "south", stage)
# Trimming: benches on both sides, scraps in tubs under them, a stool for each pair of hands
for z, tool in ((40, "grindstone[face=floor,facing=east]"), (44, "stonecutter[facing=west]"), (49, "grindstone[face=floor,facing=east]"), (54, "stonecutter[facing=west]")):
    d.box(32, 1, z - 1, 32, 1, z + 1, stairs("wood", "west", top=True))
    d.set(32, 2, z, tool)
    d.set(32, 2, z + 1, slab("yellow_wool"))
    d.set(31, 1, z, stairs("wood", "west"))
    d.set(31, 1, z + 1, "composter[level=7]")
    d.set(36, 1, z + 1, stairs("wood", "east"))
    d.box(35, 2, z, 35, 2, z, slab("yellow_wool")) if z in (44, 54) else None
for z in (42, 47, 51, 56):
    d.set(36, 1, z, "barrel[facing=up]")
    d.set(36, 2, z, ("yellow_wool", "yellow_wool_slab", "yellow_wool", "yellow_wool_slab")[z % 4])
d.set(36, 1, 38, "cartography_table")

# The overhead chain: from the end of the bench, across the main aisle, and north through the spray booths
RAIL = 10
d.box(33, RAIL, 59, 50, RAIL, 59, STEEL)
d.box(50, RAIL, 41, 50, RAIL, 59, STEEL)
d.box(34, RAIL, 55, 34, RAIL, 59, STEEL)
for x in (36, 40, 44, 48):
    d.set(x, 11, 59, "iron_chain[axis=y]")
    d.set(x, 12, 59, "accent") if d.get(x, 12, 59) is None and ridge(x) > 12 else None
    for up in range(12, ridge(x)):
        d.set(x, up, 59, "iron_chain[axis=y]")
for z in (43, 47, 51, 55):
    for up in range(11, ridge(50)):
        d.set(50, up, z, "iron_chain[axis=y]")


def hung(x, y, z, facing, stage):
    mduck(x, y, z, facing, stage)
    d.box(x, y + 2, z, x, RAIL - 1, z, "iron_chain[axis=y]")


hung(37, 5, 59, "east", 1)
hung(42, 7, 59, "east", 1)
hung(47, 7, 59, "east", 1)
hung(50, 6, 57, "north", 1)
hung(50, 3, 51, "north", 2)
hung(50, 5, 45, "north", 3)
d.box(33, 1, 60, 35, 3, 61, TEAL)                                   # The winding gear of the chain
d.box(34, 4, 60, 34, 9, 60, TUBE)
d.set(33, 4, 61, "waxed_oxidized_copper_grate")
d.set(35, 4, 61, "waxed_oxidized_copper_grate")


def booth(z1, colour, other):
    """A spray booth, splashed with its colour inside."""
    z2 = z1 + 3
    splash = lambda x, y, z: colour + "_concrete" if (x * 5 + y * 3 + z * 7) % 5 < (3 if y < 4 else 1) else "white_concrete"
    d.box(47, 0, z1, 53, 0, z2, lambda x, y, z: colour + "_concrete" if (x * 3 + z * 5) % 4 else PALE)
    d.box(47, 1, z1, 47, 6, z2, splash)
    d.box(53, 1, z1, 53, 6, z2, splash)
    for z in (z1, z2):
        d.box(48, 1, z, 52, 6, z, splash)
        d.box(49, 1, z, 51, 5, z, "air")
        d.box(50, 6, z, 50, 6, z, "air")
    for x in (48, 49, 51, 52):
        d.box(x, 7, z1, x, 7, z2, TEAL if x in (49, 51) else slab("waxed_oxidized_cut_copper"))
    d.box(47, 7, z1, 47, 7, z2, slab("waxed_oxidized_cut_copper"))
    d.box(53, 7, z1, 53, 7, z2, slab("waxed_oxidized_cut_copper"))
    for z in (z1 + 1, z1 + 2):
        for x, facing in ((48, "east"), (52, "west")):
            d.set(x, 3, z, f"tripwire_hook[attached=false,facing={facing}]")
            d.set(x, 1, z, "cauldron" if z == z1 + 1 else colour + "_concrete_powder")
    d.box(54, 6, z1 + 1, 55, 6, z1 + 1, COPPER)                      # The fumes go out over the roof
    d.box(55, 7, z1 + 1, 55, 20, z1 + 1, COPPER)
    d.set(55, 21, z1 + 1, slab("waxed_cut_copper"))


booth(53, "orange", "red")
booth(46, "black", "gray")

# The test pool: every duck had to float, and somebody sat on a high chair to see that it did
d.box(47, 0, 33, 53, 0, 43, "light_blue_concrete")
for x in range(47, 54):
    for z in range(33, 44):
        rim = x in (47, 53) or z in (33, 43)
        post = x in (47, 53) and z in (33, 38, 43) or z in (33, 43) and x == 50
        if rim:
            d.box(x, 1, z, x, 2, z, TEAL if post else "glass")
            d.set(x, 3, z, slab("smooth_quartz"))
        else:
            d.box(x, 1, z, x, 2, z, "water")
for x, z, f in ((49, 41, "north"), (51, 38, "west"), (49, 36, "north"), (52, 35, "north")):
    dx, dz = SIDES[f]
    d.set(x, 2, z, DUCK)
    d.set(x - dx, 2, z - dz, stairs("yellow_concrete", f) if 48 <= x - dx <= 52 and 34 <= z - dz <= 42 else None)
    d.set(x, 3, z, DUCK)
    d.set(x + dx, 3, z + dz, slab("orange_concrete"))
    for side in (right(f), right(f, 3)):
        d.set(x + SIDES[side][0], 3, z + SIDES[side][1], f"polished_blackstone_button[face=wall,facing={side}]")
d.box(48, 1, 38, 49, 1, 38, DUCK)                                   # This one did not
d.set(48, 1, 39, slab("orange_concrete"))
for z in (40, 41):
    d.box(55, 1, z, 55, 4, z, "wood_fence")
d.box(55, 5, 40, 55, 5, 41, slab("wood"))
d.set(55, 5, 40, stairs("wood", "east"))
d.box(55, 1, 42, 55, 4, 42, "ladder[facing=south]")
d.box(55, 1, 41, 55, 4, 41, "wood")

# Inspection at the north end, then the packing line south
belt(50, 31, 57, 31)
belt(57, 31, 57, 58)
d.set(57, 1, 31, BLACK)
mduck(52, 2, 31, "east", 3)
mduck(56, 2, 31, "east", 3)
d.box(50, 1, 32, 50, 2, 32, STEEL)
for z in (36, 40):
    mduck(57, 2, z, "south", 3)
d.box(59, 1, 33, 60, 1, 41, lambda x, y, z: stairs("wood", "east", top=True) if x == 59 else "wood")
for z, thing in ((34, "lectern[facing=west]"), (36, "wood_fence"), (38, "jukebox"), (40, "wood_fence")):
    d.set(60, 2, z, thing)
for z in (36, 40):                                                  # Lamps on brackets
    d.set(60, 3, z, "wood_fence")
    d.set(59, 3, z, slab("wood", top=True))
    d.set(59, 2, z, "yellow_wool_slab")
d.set(60, 2, 37, "white_candle[candles=1,lit=false]")


def crate(x, y, z, open=True, facing="south", size=3):
    """A crate 3 x 3 x 3; an open one shows its duck in the straw."""
    for a in range(3):
        for b in range(3):
            for h in range(3):
                corner = a in (0, 2) and b in (0, 2)
                side = a in (0, 2) or b in (0, 2)
                if h == 2:
                    if open:
                        d.set(x + a, y + h, z + b, slab("wood") if side else "yellow_wool")
                    else:
                        d.set(x + a, y + h, z + b, log("wood_beam", "x") if b in (0, 2) else "wood")
                elif side:
                    d.set(x + a, y + h, z + b, log("wood_beam") if corner else "wood")
                else:
                    d.set(x + a, y + h, z + b, "hay_block" if open else None)
    if open:
        dx, dz = SIDES[facing]
        d.set(x + 1, y + 2, z + 1, DUCK)
        d.set(x + 1 + dx, y + 2, z + 1 + dz, slab("orange_concrete", top=True))


for z in (44, 48, 52):
    d.set(60, 1, z, "hay_block")
    d.set(60, 1, z + 1, "barrel[facing=up]")
    d.set(60, 2, z, slab("wood")) if z != 48 else d.set(60, 2, z, "hay_block")
for z in (45, 50):                                                  # Straw below, a duck in it
    d.set(57, 2, z - 1, "hay_block")
    d.set(57, 2, z, "hay_block")
    d.set(57, 2, z + 1, "hay_block")
    d.set(57, 3, z, DUCK)
    d.set(57, 3, z + 1, slab("orange_concrete"))
d.box(57, 2, 54, 57, 3, 56, "wood")
d.box(57, 2, 54, 57, 3, 54, log("wood_beam"))
d.box(57, 2, 56, 57, 3, 56, log("wood_beam"))
crate(55, 1, 62, True, "west")
crate(58, 1, 62, False)
crate(58, 4, 62, False)
d.box(51, 1, 64, 53, 1, 65, "hay_block")
d.box(52, 2, 65, 53, 2, 65, "hay_block")
d.loot(59, 1, 60, "warehouse", "west")

# Through the wall into the warehouse
belt(57, 58, 63, 58)
d.set(57, 1, 58, BLACK)
d.box(61, 2, 57, 63, 4, 59, "air")
d.box(61, 1, 57, 61, 5, 57, TEAL)
d.box(61, 1, 59, 61, 5, 59, TEAL)
d.box(61, 5, 58, 61, 5, 58, TEAL)
d.box(61, 4, 58, 61, 4, 58, "gray_stained_glass_pane")
d.box(61, 1, 47, 63, 4, 49, "air")
d.box(61, 5, 46, 61, 5, 50, "wood")
d.box(61, 1, 46, 61, 5, 46, log("wood_beam"))
d.box(61, 1, 50, 61, 5, 50, log("wood_beam"))
d.box(61, 0, 47, 63, 0, 49, "smooth_stone")
d.box(63, 1, 47, 63, 1, 49, stairs("trim", "east"))

# ---- The great duck: one for the parade, ten metres long, nearly done

GX, GZ = 42, 36
duck(GX, 2, GZ, 4.4, "south", hollow=True)
for x in range(GX - 6, GX + 7):                                     # Its stern is still white plaster, with ribs showing
    for z in range(30, GZ - 1):
        for y in range(2, 12):
            block = d.get(x, y, z)
            if block and block.startswith("yellow_concrete") and 38 < x < 46:
                if z <= 31 and x % 2 or z == 33 and x % 3 == 0:
                    d.set(x, y, z, "wood_fence" if block == DUCK else None)
                else:
                    d.set(x, y, z, block.replace("yellow", "white"))
d.box(GX - 2, 1, 32, GX + 2, 1, 40, "wood")
for z in (33, 39):
    for x in (GX - 3, GX + 3):
        d.set(x, 1, z, log("polished_basalt", "x"))
d.clear(GX, 3, 30, GX, 4, 33)
d.set(GX, 1, 31, stairs("wood", "south"))
d.set(GX, 2, 32, stairs("wood", "south"))
d.box(GX - 1, 2, 35, GX + 1, 2, 38, "wood")
d.set(GX - 2, 3, 35, stairs("wood", "west"))
d.set(GX + 2, 3, 35, stairs("wood", "east"))
d.set(GX, 3, 38, "lectern[facing=north]")
for y in range(1, 9):                                               # Scaffolding beside it
    d.set(39, y, 31, "scaffolding[bottom=false,distance=0]")
    d.set(39, y, 32, "scaffolding[bottom=false,distance=0]") if y > 4 else None
# Its hat has only just been put on; the chain is still there
top = max(y for x, y, z in d.blocks if (x, z) == (GX, GZ + 2) and y < 12)
sculpt(GX - 3, top, GZ - 1, GX + 3, top + 3, GZ + 5, lambda x, y, z: None if y > top + 3.2 else "red_concrete" if math.hypot(x - GX, z - GZ - 2) <= (2.3 if y <= top + 0.8 else 1.5) else None)
d.box(GX, top + 4, GZ + 2, GX, ridge(GX) - 1, GZ + 2, "iron_chain[axis=y]")
for x in (39, 40, 44, 45):
    d.box(x, 1, 44, x, 1, 44, "wood_fence")
for x in range(39, 46):
    d.set(x, 1, 43, "wood_fence" if x % 3 == 0 else BARS)
d.set(44, 1, 41, "yellow_concrete_powder")
d.set(39, 1, 41, "cauldron")
d.box(45, 1, 30, 45, 1, 31, "white_wool")

# ---- Gallery, foreman's box and the way across

GRATE = slab("waxed_oxidized_cut_copper", top=True)
d.box(23, 5, 36, 24, 5, 65, GRATE)
d.flight(24, 1, 31, "south", 5, 2, material="waxed_oxidized_cut_copper", under=None)
d.box(25, 6, 46, 25, 6, 65, TEAL_BARS)
d.box(25, 6, 36, 25, 6, 38, TEAL_BARS)
for z in (36, 47, 54, 60):
    d.set(24, 4, z, stairs("waxed_oxidized_cut_copper", "west", top=True))
    d.set(23, 4, z, TEAL)
for y in range(1, 6):
    d.set(25, y + 1, 30 + y, TEAL_BARS)
# The box from which the foreman saw everything
d.box(23, 5, 39, 28, 5, 45, "wood")
d.walls(23, 6, 39, 28, 8, 45, lambda x, y, z: None if x == 23 else log("wood_beam") if x in (28,) and z in (39, 42, 45) else "wood" if y == 6 else GLASS)
d.box(23, 9, 39, 28, 9, 45, slab("wood"))
d.box(24, 6, 39, 24, 7, 39, "air")
d.box(24, 6, 45, 24, 7, 45, "air")
d.box(24, 8, 39, 24, 8, 39, "wood")
d.box(24, 8, 45, 24, 8, 45, "wood")
for z in (39, 45):
    d.box(28, 1, z, 28, 4, z, TUBE)
d.box(27, 6, 40, 27, 6, 43, stairs("wood", "east", top=True))
d.set(27, 7, 41, "lectern[facing=west]")
d.set(27, 7, 43, "bell[attachment=floor,facing=west]")
d.set(26, 6, 41, stairs("wood", "west"))
d.set(27, 6, 44, "barrel[facing=up]")
d.set(27, 7, 44, "potted_fern")
d.loot(26, 6, 44, "office", "north")
d.box(25, 5, 45, 47, 5, 46, GRATE)                                  # Over the belt and the aisle to the pool
for x in range(29, 45):
    for z in (44, 47):
        d.set(x, 6, z, TEAL_BARS)
d.box(44, 5, 45, 46, 5, 46, GRATE)
d.box(47, 5, 45, 47, 5, 46, None)
d.flight(45, 1, 51, "north", 5, 1, material="waxed_oxidized_cut_copper", under=None)
d.set(44, 6, 47, TEAL_BARS)
for x in (45, 46):
    d.set(x, 6, 44, TEAL_BARS)
d.set(47, 6, 45, TEAL_BARS)
d.set(47, 6, 46, TEAL_BARS)
for x in (32, 36, 41):
    d.set(x, 4, 45, TEAL)
    d.set(x, 4, 46, TEAL)

# ---- The slide: from the director's landing to the duck pit

d.box(23, 10, 48, 27, 10, 52, "wood")
for x in range(23, 28):
    d.set(x, 11, 48, TEAL_BARS)
for z in range(48, 53):
    d.set(27, 11, z, TEAL_BARS)
for x in (23, 24, 25):
    d.set(x, 11, 52, TEAL_BARS)
for x in (24, 27):
    d.box(x, 9, 48, x, 9, 52, log("wood_beam", "z"))
for i in range(10):
    z, y = 53 + i, 10 - i
    d.set(26, y, z, stairs("yellow_concrete", "north"))
    if y > 1:
        d.set(26, y - 1, z, stairs("yellow_concrete", "south", top=True))
    for x in (25, 27):
        d.set(x, y + 1, z, stairs("orange_concrete", "north"))
        d.set(x, y, z, "orange_concrete")
    if i in (3, 7):
        for x in (25, 27):
            d.box(x, 1, z, x, y - 1, z, TUBE)
d.box(23, 1, 62, 30, 1, 65, lambda x, y, z: "yellow_wool" if (x * 7 + z * 5) % 4 else "yellow_wool_slab")
for x, z, f in ((24, 64, "east"), (29, 63, "west"), (27, 65, "north")):
    d.set(x, 2, z, DUCK)
    d.set(x + SIDES[f][0], 2, z + SIDES[f][1], slab("orange_concrete"))
d.box(31, 1, 62, 31, 1, 65, "orange_concrete")
d.box(28, 1, 61, 31, 1, 61, "orange_concrete")
d.box(23, 1, 61, 25, 1, 61, "orange_concrete")
d.box(26, 1, 62, 26, 1, 62, stairs("yellow_concrete", "north"))

# Lamps over the floor
for x0 in TEETH:
    for z in (34, 42, 50, 58):
        x = x0 + 4
        if d.get(x, 13, z) is None and d.get(x, 11, z) is None:
            d.set(x, 14, z, "iron_chain[axis=y]")
            d.set(x, 13, z, "iron_chain[axis=y]")
            d.set(x, 12, z, LAMP)


# ------------------------------------------------------------------------------------------------ Offices, inside

def wall(x1, z1, x2, z2, floor, dado="yellow_terracotta", plain=WHITE, height=4):
    d.box(x1, floor + 1, z1, x2, floor + height, z2, lambda x, y, z: dado if y == floor + 1 else plain)


def doorway(x1, z1, x2, z2, floor, height=2):
    d.box(x1, floor + 1, z1, x2, floor + height, z2, "air")


def lamps(floor, *spots, height=4):
    for x, z in spots:
        d.set(x, floor + height, z, LAMP)


def desk(x1, z1, x2, z2, y, facing="south", material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def rug(x1, z1, x2, z2, floor, colour, border=None):
    """Carpet wherever nothing stands yet, so lay it last."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, floor + 1, z) is None and d.get(x, floor, z):
                d.set(x, floor + 1, z, (border if border and (x in (x1, x2) or z in (z1, z2)) else colour) + "_carpet")


def plinth(x, y, z, facing, body="yellow", beak="orange", hat=None):
    """A duck on show."""
    dx, dz = SIDES[facing]
    for i in (-1, 0, 1):
        d.set(x + dx * i, y, z + dz * i, "smooth_quartz")
    mduck(x, y + 1, z, facing, 3, body, beak)
    if hat:
        d.set(x, y + 3, z, hat)


def picture(side, plane, a, y, rows, colours):
    """A mural: rows of letters from top to bottom, drawn on the wall itself, read from the front."""
    put = face(side, plane)
    for i, row in enumerate(rows):
        for j, letter in enumerate(row):
            if letter in colours:
                put(a + j if side in ("south", "west") else a - j, y - i, 0, colours[letter])


stair(6, 49, (0, 5, 10, 15), "north")
for level, colour in ((0, "smooth_quartz"), (5, "floor"), (10, "floor")):
    dado, plain = LININGS[level]
    wall(6, 56, 19, 56, level, dado, plain)
    wall(11, 52, 11, 55, level, dado, plain)
    d.box(11, level + 1, 49, 11, level + 4, 51, "air")
    doorway(12, 56, 13, 56, level, 3)
    lamps(level, (13, 51), (13, 54))
tile = checker("smooth_quartz", TEAL)
d.box(11, 0, 49, 19, 0, 55, tile)
# Ground floor. Toilets
wall(15, 52, 19, 52, 0, DADO)
wall(15, 52, 15, 55, 0, DADO)
d.door(15, 1, 53, "east")
d.box(16, 0, 53, 19, 0, 55, checker("light_blue_terracotta", WHITE))
for x in (17, 19):
    d.set(x, 1, 55, stairs("quartz", "south"))
d.box(18, 1, 55, 18, 2, 55, "white_concrete")
d.set(16, 1, 55, "water_cauldron[level=2]")
d.set(16, 2, 55, "tripwire_hook[attached=false,facing=north]")
d.set(18, 4, 53, LAMP)
d.box(12, 1, 46, 13, 3, 48, "air")                                  # To the canteen
d.box(12, 0, 46, 13, 0, 48, "smooth_quartz")

# The way to work: in from the west street, past the clock, out on to the floor
d.box(5, 0, 57, 19, 0, 64, lambda x, y, z: LINE if z in (59, 62) else PALE)
wall(6, 65, 19, 65, 0, DADO)
doorway(12, 65, 13, 65, 0, 3)
d.box(4, 1, 60, 5, 2, 61, "air")
d.box(4, 3, 60, 4, 4, 61, "trim")
d.door(4, 1, 60, "east", hinge="right")
d.door(4, 1, 61, "east", hinge="left", open=True)
d.box(3, 4, 59, 3, 4, 62, slab("trim", top=True))
d.box(2, 0, 58, 3, 0, 63, "paving")
d.box(3, 1, 60, 3, 1, 61, "air")
d.box(20, 1, 60, 22, 3, 61, "air")
d.box(20, 0, 60, 22, 0, 61, "smooth_quartz")
for z in (57, 58):
    d.set(10, 1, z, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]") if z == 57 else None
for x in (8, 9, 10, 11):                                            # Cards, the clock, cards
    d.box(x, 2, 57, x, 3, 57, f"chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_{1 + x % 3}_occupied=true,slot_{3 + x % 3}_occupied=true]")
    d.set(x, 1, 57, "wood")
d.box(10, 2, 57, 10, 3, 57, "wood")
d.set(10, 2, 57, "note_block")
d.set(10, 3, 57, "target")
for x in (15, 16, 17, 18, 19):                                      # Lockers, and benches to change shoes on
    d.box(x, 1, 57, x, 2, 57, "waxed_oxidized_copper" if x % 2 else TEAL)
    d.set(x, 2, 58, "stone_button[face=wall,facing=south]")
    d.set(x, 3, 57, slab("smooth_quartz")) if x != 17 else d.set(x, 3, 57, slab("yellow_concrete"))
d.box(16, 1, 64, 19, 1, 64, stairs("wood", "south"))
d.box(6, 1, 64, 10, 1, 64, stairs("wood", "south"))
lamps(0, (8, 60), (13, 61), (17, 60))

# Reception, and the ducks through the ages in the round window
d.box(5, 0, 66, 20, 0, 78, lambda x, y, z: tile(x, y, z) if office(x, z) and not edge(x, z) else None)
d.box(13, 0, 70, 18, 0, 77, "yellow_wool")
d.box(14, 0, 71, 17, 0, 76, "cyan_wool")
desk(8, 68, 10, 68, 1, "north")
d.box(8, 1, 68, 10, 1, 68, "quartz_pillar[axis=x]")
d.set(11, 1, 68, "quartz_pillar[axis=y]")
d.set(11, 1, 67, "quartz_pillar[axis=z]")
d.box(8, 2, 68, 10, 2, 68, slab("smooth_quartz"))
d.set(11, 2, 68, slab("smooth_quartz"))
d.set(11, 2, 67, slab("smooth_quartz"))
d.set(10, 2, 68, "bell[attachment=floor,facing=south]")
d.set(8, 2, 68, "potted_orange_tulip")
d.set(9, 1, 66, stairs("wood", "north"))
bench(19, 70, 19, 74, "west", material="yellow_wool")
table(18, 1, 68)
plinth(8, 1, 75, "west", "white", "yellow")
plinth(9, 1, 72, "west", "yellow")
plinth(11, 1, 77, "west", "pink", "red")
d.set(6, 1, 70, "smooth_quartz")
d.set(6, 2, 70, "yellow_wool")
d.set(6, 3, 70, slab("yellow_wool"))
lamps(0, (8, 74), (12, 74), (16, 73), (9, 67), (17, 67))

# First floor: wages and typists
wall(15, 52, 19, 52, 5, *LININGS[5])
wall(15, 52, 15, 55, 5, *LININGS[5])
d.door(15, 6, 53, "east")
for x, z in ((17, 55), (18, 55), (19, 55), (19, 53), (19, 54)):
    d.box(x, 6, z, x, 8, z, "bookshelf" if (x + z) % 2 else "chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]")
d.loot(17, 6, 53, "books", "west")
d.box(20, 6, 49, 22, 8, 51, "air")
d.box(20, 5, 49, 22, 5, 51, GRATE)
for i, (x, z) in enumerate(((8, 59), (12, 59), (16, 59), (8, 63), (12, 63), (16, 63), (8, 67), (12, 67))):
    desk(x, z, x + 1, z, 6, "north")
    d.set(x, 7, z, "gray_concrete_slab")
    d.set(x + 1, 7, z, ("yellow_wool_slab", "potted_dandelion", "white_carpet", "white_candle[candles=1,lit=false]", "white_carpet")[i % 5])
    d.set(x, 6, z + 1, stairs("yellow_wool" if i % 2 else "orange_wool", "south"))
d.box(14, 6, 69, 14, 9, 78, lambda x, y, z: "wood" if y == 6 else BARS if y < 9 else "wood")   # The wages cage
d.box(15, 6, 69, 19, 9, 69, lambda x, y, z: "wood" if y == 6 else BARS if y < 9 else "wood")
d.box(14, 6, 71, 14, 7, 71, "air")
d.door(14, 6, 71, "east", hinge="right", open=True)
d.box(16, 6, 69, 17, 6, 69, stairs("wood", "north", top=True))
d.box(16, 7, 69, 17, 7, 69, "air")
d.set(16, 6, 71, stairs("wood", "south"))
d.box(18, 6, 77, 19, 7, 77, STEEL)
d.box(18, 6, 76, 18, 7, 76, STEEL)
d.loot(19, 6, 76, "treasure", "north")
desk(17, 74, 19, 74, 6, "north")
d.set(18, 7, 74, "light_weighted_pressure_plate")
d.set(17, 7, 74, "white_candle[candles=2,lit=false]")
d.set(8, 6, 74, stairs("light_blue_wool", "west"))
d.set(8, 6, 73, stairs("light_blue_wool", "west"))
d.set(11, 6, 75, stairs("light_blue_wool", "south"))
d.set(10, 6, 75, stairs("light_blue_wool", "south"))
table(10, 6, 73, "white_carpet")
rug(6, 70, 12, 76, 5, "light_blue", "white")
lamps(5, (9, 61), (15, 61), (9, 66), (15, 66), (9, 73), (17, 73))

# Second floor: the director, his secretary, his bath
d.box(20, 11, 49, 22, 13, 51, "air")
d.box(20, 10, 49, 22, 10, 51, "wood")
d.box(5, 10, 57, 20, 10, 78, lambda x, y, z: "dark_oak_planks" if office(x, z) and not edge(x, z) else None)
wall(6, 63, 19, 63, 10, *LININGS[10])
wall(14, 57, 14, 62, 10, *LININGS[10])
doorway(12, 63, 13, 63, 10, 3)
desk(8, 60, 10, 60, 11, "north")
d.set(8, 12, 60, "gray_concrete_slab")
d.set(10, 12, 60, "bell[attachment=floor,facing=south]")
d.set(9, 11, 61, stairs("orange_wool", "south"))
bench(7, 57, 10, 57, "south", 11, "dark_oak")
d.set(6, 11, 62, "bookshelf")
d.set(6, 12, 62, "potted_fern")
d.loot(7, 11, 62, "office", "north")
# The director's room
desk(10, 72, 13, 72, 11, "south", "dark_oak")
d.set(10, 11, 72, "dark_oak_planks")
d.set(13, 11, 72, "dark_oak_planks")
d.set(11, 12, 72, slab("yellow_concrete"))
d.set(13, 12, 72, "potted_flowering_azalea_bush")
d.set(10, 12, 72, "white_candle[candles=1,lit=false]")
d.set(11, 11, 74, stairs("orange_wool", "south"))
for x in (10, 13):
    d.set(x, 11, 69, stairs("orange_wool", "north"))
bench(18, 66, 18, 69, "west", 11, "orange_wool")
table(16, 11, 67)
plinth(17, 11, 75, "north", "white", "orange", "black_wool")
d.box(6, 11, 64, 9, 13, 64, "bookshelf")
d.set(8, 12, 64, "chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_3_occupied=true]")
picture("south", 63, 14, 14, ["dddddd", "dyyydd", "dbyood", "yyyydd"], {"y": DUCK, "b": BLACK, "o": BEAK, "d": "light_blue_concrete"})
rug(6, 58, 13, 61, 10, "orange")
rug(8, 66, 17, 75, 10, "yellow", "white")
lamps(10, (9, 60), (12, 70), (8, 70), (16, 70), (12, 76), (17, 60))
# His bathroom: a bath with lion's feet, and behind the curtain a door that is on no plan
d.box(15, 10, 57, 19, 10, 62, checker(WHITE, "black_terracotta"))
d.door(14, 11, 61, "east")
for x in (17, 18, 19):
    d.set(x, 11, 62, stairs("quartz", "south" if x == 18 else "east" if x == 17 else "west", top=False))
d.box(17, 11, 61, 19, 11, 62, "water_cauldron[level=3]")
d.set(16, 11, 62, "quartz_pillar[axis=y]")
d.set(16, 12, 62, "yellow_wool_slab")
d.set(15, 11, 59, stairs("quartz", "west"))
d.set(19, 11, 58, "water_cauldron[level=2]")
d.box(18, 11, 56, 18, 12, 56, "air")
d.set(18, 12, 57, "white_wall_banner[facing=south]")
d.set(17, 12, 57, "white_wall_banner[facing=south]")
d.box(15, 11, 52, 19, 14, 52, "stone_bricks")
d.box(15, 11, 52, 15, 14, 56, "stone_bricks")
d.box(16, 11, 56, 19, 14, 56, lambda x, y, z: d.get(x, y, z) if x == 18 and y < 13 else LININGS[10][1])
d.box(16, 10, 53, 19, 10, 55, "red_wool")
d.box(17, 11, 54, 19, 11, 54, "chiseled_quartz_block")              # The first duck, cast in gold
d.set(19, 12, 54, "gold_block")
d.set(18, 12, 54, "gold_block")
d.set(18, 13, 54, "gold_block")
d.set(17, 13, 54, slab("orange_concrete"))
d.loot(16, 11, 53, "treasure", "east")
d.set(19, 11, 53, "yellow_candle[candles=3,lit=false]")
d.set(17, 14, 54, LAMP)

# Under the dome: where the ducks were drawn
d.box(6, 16, 49, 10, 19, 55, lambda x, y, z: "wall" if x in (6, 10) or z in (55,) else None)
d.box(5, 16, 48, 11, 19, 56, lambda x, y, z: "wall" if x in (5, 11) or z in (48, 56) else None)
d.box(6, 16, 49, 10, 19, 55, "air")
d.box(5, 20, 48, 11, 20, 56, "roof")
d.hip_roof(4, 47, 12, 57, 20)
d.box(11, 16, 50, 11, 17, 50, "air")
d.door(11, 16, 50, "west", open=True)
d.box(6, 17, 48, 9, 18, 48, GLASS)
d.box(5, 17, 52, 5, 18, 54, GLASS)
stair(6, 49, (10, 15), "north")
for x, z in ((11, 65), (12, 65), (10, 65)):
    d.box(x, 16, z, x, 18, z, "air" if x != 10 else GLASS)
d.box(11, 15, 57, 13, 15, 65, "wood")
for angle in range(30, 360, 60):                                    # Drawing boards round the window
    x, z = round(11 + 5 * math.cos(math.radians(angle - 90 + 30))), round(72 + 5 * math.sin(math.radians(angle - 90 + 30)))
    if (x, z) != (11, 67):
        d.set(x, 16, z, "wood_fence")
        d.set(x, 17, z, "white_carpet")
        d.set(round(11 + 3.6 * math.cos(math.radians(angle - 60))), 16, round(72 + 3.6 * math.sin(math.radians(angle - 60))), "cyan_wool_slab")
duck(11, 16, 71.5, 2.3, "south", body="white_concrete", beak="white_concrete", eye="white_concrete")   # The model in plaster
d.loot(16, 16, 70, "tools", "west")

# The roof terrace, for people with a pass
for x, z in ((14, 58), (17, 58), (17, 62)):
    d.set(x, 16, z, "wood_fence")
    d.set(x, 17, z, "wood_fence")
    d.set(x, 18, z, "wood_fence")
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            d.set(x + a, 19, z + b, slab("yellow_wool" if (a + b) % 2 else "white_wool"))
    d.set(x + 1, 16, z, stairs("wood", "east"))
    d.set(x - 1, 16, z, stairs("wood", "west"))
for z in range(50, 56, 2):
    d.set(19, 16, z, "wood_leaves[persistent=true]")
    d.set(18, 16, z, "potted_orange_tulip")


# ------------------------------------------------------------------------------------------------ Canteen

d.box(5, 0, 27, 19, 0, 45, lambda x, y, z: checker("yellow_terracotta", "white_terracotta", 2)(x, y, z) if z > 32 else checker(WHITE, PALE)(x, y, z))
for x in range(5, 20):                                              # Lining
    for z in range(27, 46):
        if x in (5, 19) or z in (27, 45):
            beside = [at for at in ((x - 1, 4, z), (x + 1, 4, z), (x, 4, z - 1), (x, 4, z + 1)) if d.get(*at) == GLASS]
            d.set(x, 1, z, "orange_terracotta")
            d.box(x, 2, z, x, 7, z, lambda a, y, b: None if beside and 3 <= y <= 6 else "yellow_terracotta" if y == 2 else WHITE)
d.box(12, 1, 45, 13, 3, 45, "air")
for z in (30, 34, 38, 42):                                          # Tie beams below the open roof
    d.box(5, 8, z, 19, 8, z, log("wood_beam", "x"))
    d.box(12, 9, z, 12, 12, z, log("wood_beam"))
MURAL = ["bbbbbbbbbbb", "bbbbbyyybbb", "bbbbyykyoob", "bbbbyyyyobb", "bybbbyyybbb", "byyyyyyyybb", "wbyyyyyywbw", "wwwwwwwwwww"]
picture("north", 46, 18, 8, MURAL, {"y": DUCK, "k": BLACK, "o": BEAK, "b": "light_blue_concrete", "w": WHITE})
d.clear(8, 4, 45, 18, 8, 45)
d.box(7, 4, 45, 7, 8, 45, WHITE)
# The kitchen behind its counter
d.box(5, 1, 33, 15, 1, 33, "quartz_pillar[axis=x]")
d.box(6, 1, 33, 15, 1, 33, lambda x, y, z: "smooth_quartz")
d.box(8, 2, 33, 14, 2, 33, lambda x, y, z: ("cauldron", slab("smooth_quartz"), "white_carpet", "cake[bites=2]", slab("smooth_quartz"), "heavy_weighted_pressure_plate", "potted_dandelion")[x - 8])
d.box(6, 5, 33, 15, 6, 33, WHITE)
d.box(16, 5, 33, 18, 6, 33, WHITE)
d.box(6, 4, 33, 18, 4, 33, slab("yellow_concrete", top=True))
for x, thing in ((6, "smoker[facing=south,lit=false]"), (7, "smoker[facing=south,lit=false]"), (8, "furnace[facing=south,lit=false]"), (9, "water_cauldron[level=3]"), (10, "smooth_quartz"),
                 (13, "smooth_quartz"), (14, "crafting_table"), (15, "barrel[facing=south]"), (16, "barrel[facing=south]")):
    d.set(x, 1, 28, thing)
d.box(6, 4, 28, 9, 4, 28, slab("smooth_quartz", top=True))
d.box(7, 5, 28, 8, 8, 28, "smooth_quartz")
d.set(10, 2, 28, "white_candle[candles=2,lit=false]")
d.set(13, 2, 28, slab("wood"))
d.loot(17, 1, 28, "kitchen", "south")
d.box(18, 1, 28, 18, 2, 30, "smooth_quartz")
d.box(9, 1, 30, 13, 1, 30, "wood")
d.set(11, 2, 30, "cake[bites=0]")
d.set(9, 2, 30, "potted_red_mushroom")
d.box(11, 1, 26, 12, 2, 27, "air")
d.door(11, 1, 26, "south", hinge="right")
d.door(12, 1, 26, "south", hinge="left", open=True)
d.box(11, 3, 26, 12, 3, 27, "trim")
d.box(10, 4, 25, 13, 4, 25, slab("trim", top=True))
# Long tables, laid for the late shift; one still has its birthday cake
for x in (8, 11, 16):
    for z in range(35, 44):
        if x == 11 and z in (39,):
            continue
        d.set(x, 1, z, "wood_fence")
        d.set(x, 2, z, "yellow_carpet" if x != 11 else "white_carpet")
        if x != 11 and z % 2 or x == 11 and z % 2 == 0:
            d.set(x - 1, 1, z, stairs("wood", "west"))
            d.set(x + 1, 1, z, stairs("wood", "east"))
d.set(8, 2, 38, "potted_oxeye_daisy")
d.set(16, 1, 39, "wood")
d.set(16, 2, 39, "yellow_candle_cake[lit=false]")
d.box(6, 1, 44, 7, 1, 44, "note_block")                             # The piano
d.box(6, 2, 44, 7, 2, 44, slab("dark_oak"))
d.set(6, 1, 43, stairs("dark_oak", "south"))
for x, z in ((8, 34), (16, 34), (8, 42), (16, 42), (12, 38)):
    d.set(x, 7, z, LAMP)
d.set(12, 8, 38, "wood")
for x in (8, 16):
    d.set(x, 8, 38, "wood")
d.box(20, 1, 35, 22, 3, 36, "air")                                  # And a way through to the floor
d.box(19, 1, 35, 19, 3, 36, "air")
d.box(19, 0, 35, 22, 0, 36, "smooth_quartz")
d.box(12, 8, 30, 12, 8, 42, None)

# ------------------------------------------------------------------------------------------------ Compound house: from bale to batter

L2, L3 = 7, 14
d.box(23, 0, 7, 44, 0, 26, checker("smooth_stone", PALE, 2))
d.walls(23, 1, 7, 44, 20, 26, lambda x, y, z: None)
for x in range(23, 45):                                             # Whitewash
    for z in range(7, 27):
        if x in (23, 44) or z in (7, 26):
            out = [(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if x + a in (22, 45) or z + b in (6, 27)]
            for y in range(1, 21):
                if all(d.get(a, y, b) == "wall" or d.get(a, y, b) == "foundation" or d.get(a, y, b) == "trim" for a, b in out):
                    d.set(x, y, z, "cyan_terracotta" if y <= 2 else WHITE if y <= 7 else d.get(x, y, z))
d.box(23, L2, 7, 44, L2, 26, "wood")
d.box(23, L3, 7, 44, L3, 26, "wood")
VATS = [(28, "mushroom_stem", "white_concrete"), (34, "white_glazed_terracotta", "yellow"), (40, DUCK, "yellow")]
for x, brew, _ in VATS:
    d.cylinder(x, 1, 14, 2.9, 9, TEAL, inner=2.1)
    d.cylinder(x, 1, 14, 2.1, 8, brew)
    if x == 34:                                                     # The colour is just being folded in
        for a in range(-2, 3):
            for b in range(-2, 3):
                if math.hypot(a, b) <= 2.1:
                    swirl = (math.atan2(b, a) * 2 + math.hypot(a, b) * 1.8) % math.tau < math.pi
                    d.set(x + a, 8, 14 + b, DUCK if swirl else WHITE)
    for y in (3, 6):
        d.cylinder(x, y, 14, 2.9, y, "waxed_exposed_cut_copper", inner=2.1)
    d.cylinder(x, 9, 14, 2.9, 9, slab("waxed_oxidized_cut_copper"), inner=2.1)
    d.box(x, 9, 14, x, 13, 14, TUBE)
    d.box(x - 1, 9, 14, x + 1, 9, 14, log("wood_beam", "x"))
    d.box(x, 11, 14, x, 11, 14, "waxed_exposed_copper")
    # Hoppers through the floor above
    d.box(x + 1, 12, 16, x + 1, 13, 16, TEAL)
    d.box(x, L3 + 1, 16, x + 2, L3 + 1, 18, lambda a, y, b: TEAL if a != x + 1 or b != 17 else "hopper[facing=down]")
    d.set(x + 1, 13, 17, "hopper[facing=north]")
    d.set(x + 1, 11, 16, stairs("waxed_oxidized_cut_copper", "south"))
    # Taps at the foot, and the pipe that takes the rubber to the presses
    d.set(x, 1, 17, "waxed_exposed_copper")
    d.set(x, 2, 17, "lever[face=floor,facing=north,powered=false]")
d.box(28, 1, 18, 40, 1, 18, "waxed_cut_copper")
d.box(34, 1, 18, 34, 1, 22, "waxed_cut_copper")
d.box(34, 2, 22, 34, 10, 22, "waxed_cut_copper")
d.box(27, 10, 22, 34, 10, 22, "waxed_cut_copper")
for x in (27, 34):
    d.box(x, 10, 22, x, 10, 32, "waxed_cut_copper")
# Ground: bales by the big door, scales, the colour kitchen
for x, z, h in ((24, 8, 3), (25, 8, 2), (26, 8, 2), (24, 9, 2), (25, 9, 1), (43, 8, 3), (42, 8, 2), (41, 8, 1), (43, 9, 2), (27, 8, 1)):
    d.box(x, 1, z, x, h, z, "mushroom_stem")
d.set(38, 1, 8, "mushroom_stem")
d.box(37, 1, 8, 37, 1, 9, "smooth_stone_slab")
d.set(38, 1, 9, "heavy_weighted_pressure_plate")
for i, x in enumerate(range(24, 30, 2)):
    colour = ("yellow", "orange", "black")[i]
    d.box(x, 1, 24, x + 1, 1, 25, colour + "_concrete_powder")
    d.set(x, 2, 25, colour + "_concrete_powder")
for x in (26, 28):
    d.set(x, 1, 23, "barrel[facing=up]")
d.box(36, 1, 25, 41, 1, 25, stairs("wood", "south", top=True))
for x, thing in ((36, "brewing_stand[has_bottle_0=true,has_bottle_1=true]"), (37, "yellow_candle[candles=3,lit=false]"), (38, "orange_candle[candles=4,lit=false]"), (40, "brewing_stand[has_bottle_2=true]"), (41, "lectern[facing=north]")):
    d.set(x, 2, 25, thing)
d.box(36, 4, 25, 41, 4, 25, slab("wood"))
for x in range(36, 42):
    d.set(x, 5, 25, ("red", "yellow", "lime", "light_blue", "purple", "pink")[x - 36] + "_candle[candles=" + str(1 + x % 4) + ",lit=false]")
d.set(38, 1, 23, stairs("wood", "north"))
d.loot(33, 1, 25, "tools", "north")
d.box(31, 1, 26, 32, 3, 29, "air")                                  # Doors to the hall
d.box(31, 0, 26, 32, 0, 29, "smooth_stone")
d.box(44, 1, 23, 45, 3, 24, "air")                                  # And to the boiler house
d.box(44, 0, 23, 45, 0, 24, "smooth_stone")
d.box(31, 1, 6, 36, 5, 7, "air")
d.box(29, 0, 4, 38, 0, 5, "smooth_stone")
# Up to the vats, up to the hoppers, up to the roof
d.flight(42, 1, 24, "north", L2, 2, material="trim", under=None)
d.box(41, L2 + 1, 19, 41, L2 + 1, 24, BARS)
d.flight(24, L2 + 1, 25, "north", 7, 2, material="trim", under=None)
d.box(26, L3 + 1, 19, 26, L3 + 1, 25, BARS)
d.box(24, L3 + 1, 26, 25, L3 + 1, 26, None)
for x in (31, 37):
    d.set(x, L2 + 1, 11, "barrel[facing=up]")
    d.set(x, L2 + 1, 17, "yellow_concrete_powder" if x == 31 else "wood_beam[axis=y]")
d.box(28, L2 + 1, 24, 32, L2 + 1, 24, stairs("wood", "south", top=True))
for x, thing in ((28, "bell[attachment=floor,facing=north]"), (30, "lectern[facing=north]"), (32, "yellow_wool_slab")):
    d.set(x, L2 + 2, 24, thing)
d.set(30, L2 + 1, 22, stairs("wood", "north"))
d.box(36, L2 + 1, 25, 39, L2 + 2, 26, lambda x, y, z: "mushroom_stem" if (x + y + z) % 3 else "packed_mud")
# The hopper loft
for i, (x, z) in enumerate(((29, 9), (31, 9), (37, 9), (39, 9), (41, 9), (41, 12), (29, 12), (36, 24), (38, 24), (40, 24))):
    colour = ("yellow", "yellow", "yellow", "orange", "black", "white", "yellow", "orange", "yellow", "yellow")[i]
    d.box(x, L3 + 1, z, x + (i % 2), L3 + 1, z + 1, colour + "_wool")
    if i % 3 == 0:
        d.set(x, L3 + 2, z, colour + "_wool_slab")
for level in (L2, L3):                                              # The hoist runs through trapdoors in every floor
    d.box(33, level, 8, 34, level, 9, "wood_trapdoor[facing=south,half=top,open=false]")
    d.box(32, level + 1, 7, 35, level + 3, 7, "air")
d.box(33, 26, 3, 34, 26, 12, log("wood_beam", "z"))
d.box(33, 21, 4, 33, 21, 4, None)
d.loot(43, L3 + 1, 8, "warehouse", "west")
d.flight(42, L3 + 1, 25, "north", 7, 2, material="trim", under=None)
d.clear(42, 21, 19, 43, 25, 25)
for i in range(7):
    d.box(42, L3 + 1 + i, 25 - i, 43, L3 + 1 + i, 25 - i, stairs("trim", "north"))
d.box(41, L3 + 1, 20, 41, L3 + 1, 24, BARS)
d.box(41, 22, 18, 44, 25, 26, lambda x, y, z: "wall" if x in (41, 44) or z in (18, 26) else None)
d.box(42, 22, 18, 43, 23, 18, "air")
d.box(40, 26, 17, 45, 26, 27, slab("roof"))
d.box(41, 26, 18, 44, 26, 26, "roof")
d.box(33, 22, 12, 34, 23, 12, "air")
for x, z in ((27, 8), (27, 12), (27, 20), (38, 9), (30, 15), (36, 15)):
    d.set(x, 20, z, LAMP)
    d.set(x, L3 - 1, z, LAMP) if d.get(x, L3 - 1, z) is None else None
    d.set(x, L2 - 1, z, LAMP) if d.get(x, L2 - 1, z) is None else None
# On the roof: extractor cowls over the vats, and skylights
for x, _, _ in VATS[:2]:
    d.cylinder(x, 22, 18, 1.5, 24, "waxed_exposed_cut_copper", inner=0.5)
    d.cylinder(x, 25, 18, 2.3, 25, slab("waxed_exposed_cut_copper"))
    d.cylinder(x, 26, 18, 1.0, 26, "waxed_exposed_cut_copper")
d.box(26, 22, 22, 38, 22, 24, lambda x, y, z: "accent" if x in (26, 38) or z in (22, 24) else None)
d.box(26, 23, 22, 38, 23, 24, lambda x, y, z: "glass")
d.box(27, 21, 23, 37, 21, 23, "glass")

# ---- Silos for the colours, with a gangway along their tops

for i, z in enumerate((8, 15, 22)):
    d.cylinder(17, 0, z, 3.3, 0, "foundation")
    d.cylinder(17, 1, z, 3.05, 17, "accent" if i != 1 else "wall", inner=2.0)
    for y in (1, 6, 11, 16):
        d.cylinder(17, y, z, 3.05, y, "trim", inner=2.0)
    d.cylinder(17, 18, z, 3.05, 18, "roof")
    d.cylinder(17, 19, z, 2.1, 19, "roof")
    d.cylinder(17, 8, z, 3.05, 9, ("yellow_concrete", "orange_concrete", "black_concrete")[i], inner=2.0)
    d.cylinder(17, 1, z, 2.0, (9, 5, 12)[i], ("yellow", "orange", "black")[i] + "_concrete_powder")
d.box(16, 20, 5, 18, 20, 25, "wood")
for z in range(5, 26):
    for x in (15, 19):
        if not (x == 19 and 14 <= z <= 16):
            d.set(x, 21, z, "wood_fence")
            d.set(x, 20, z, slab("wood", top=True))
for x in (16, 17, 18):
    d.set(x, 21, 4, "wood_fence")
    d.set(x, 21, 26, "wood_fence")
    d.set(x, 20, 4, slab("wood", top=True))
    d.set(x, 20, 26, slab("wood", top=True))
d.box(19, 20, 14, 21, 20, 16, "wood")
d.box(19, 21, 13, 21, 21, 13, "wood_fence")
d.box(19, 21, 17, 21, 21, 17, "wood_fence")
d.box(22, 21, 14, 22, 22, 16, "air")
d.box(23, 21, 14, 23, 21, 16, "flat_roof")
d.set(22, 21, 14, "air")
d.set(22, 21, 15, stairs("trim", "east"))
d.set(22, 21, 16, "wall")
d.set(22, 21, 14, "wall")
d.set(22, 22, 14, "wall")
d.set(22, 22, 16, "wall")


for x, z, h in ((37, 20, 2), (38, 20, 1), (39, 21, 1), (28, 20, 1), (29, 20, 2), (30, 21, 1), (30, 13, 1), (36, 11, 2)):   # Sacks waiting in the loft
    d.box(x, L3 + 1, z, x, L3 + h, z, ("brown_wool", "white_wool", "brown_wool")[(x + z) % 3])
d.set(33, L3 + 1, 12, "cauldron")                                   # A barrow
d.set(33, L3 + 1, 13, "wood_trapdoor[facing=north,half=bottom,open=false]")
d.box(31, L3 + 1, 8, 31, L3 + 1, 8, "wood_fence")
d.box(36, L3 + 1, 8, 36, L3 + 1, 8, "wood_fence")

# ------------------------------------------------------------------------------------------------ Boiler house

d.box(49, 0, 8, 68, 0, 26, checker("smooth_stone", "polished_andesite", 2))
d.box(49, 1, 8, 68, 11, 26, lambda x, y, z: None)
d.box(46, 0, 23, 47, 0, 24, "smooth_stone")
d.box(48, 1, 23, 48, 3, 24, "air")
d.box(48, 0, 23, 48, 0, 24, "smooth_stone")
d.box(64, 1, 27, 65, 3, 27, "air")                                  # South, to the yard
d.box(64, 0, 27, 65, 0, 27, "smooth_stone")
for x0 in (46, 54):                                                 # The hall and the engine look at each other through glass
    for x in range(x0 + 1, x0 + 8):
        for y in range(3, 11):
            if 49 <= x <= 61:
                block = d.get(x, y, 28)
                d.set(x, y, 27, "air" if block in (None, "air") else "wall")
for x in (55, 62):
    d.box(x, 12, 8, x, 12, 26, log("wood_beam", "z"))
    d.box(x, 13, 17, x, 16, 17, log("wood_beam"))
BRASS = "waxed_exposed_cut_copper"
for cx in (58, 64):                                                 # Two boilers, with their fire doors to the south
    for z in range(10, 20):
        for x in range(cx - 3, cx + 4):
            for y in range(2, 9):
                r = math.hypot(x - cx, y - 5)
                if r <= 3.1:
                    d.set(x, y, z, BRASS if z in (10, 13, 16) else STEEL if z == 19 else TEAL)
    d.box(cx - 3, 1, 10, cx + 3, 2, 19, "polished_blackstone_bricks")
    d.box(cx - 3, 3, 19, cx + 3, 3, 19, "polished_blackstone_bricks")
    for x in (cx - 1, cx + 1):
        d.set(x, 2, 20, "blast_furnace[facing=south,lit=false]")
        d.set(x, 1, 20, "polished_blackstone_bricks")
        d.set(x, 3, 20, "iron_trapdoor[facing=south,half=bottom,open=true]")
    d.set(cx, 1, 20, "polished_blackstone_bricks")
    d.set(cx, 2, 20, "polished_blackstone_bricks")
    d.set(cx, 6, 20, "target")                                      # The gauge
    d.set(cx, 6, 19, STEEL)
    for x in (cx - 2, cx + 2):
        d.set(x, 5, 20, "lever[face=wall,facing=south,powered=false]")
    d.box(cx, 9, 12, cx, 10, 12, "waxed_cut_copper")
    d.box(cx, 9, 17, cx, 9, 17, "red_concrete")
    d.box(cx, 9, 10, cx, 9, 10, TUBE)
d.box(51, 10, 12, 64, 10, 12, "waxed_cut_copper")                   # Steam to the engine
d.box(51, 7, 12, 51, 10, 12, "waxed_cut_copper")
d.box(58, 9, 10, 70, 9, 10, STEEL)                                  # Smoke to the chimneys
d.box(64, 9, 10, 64, 9, 10, STEEL)
# Coal, with a barrow run from the yard
d.box(66, 1, 21, 68, 3, 26, lambda x, y, z: "coal_block" if y <= 1 + (68 - x < 2) + (68 - x < 1 and z % 3 > 0) else None)
d.box(65, 1, 21, 65, 1, 26, "wood")
d.set(65, 1, 23, slab("wood"))
d.set(62, 1, 22, "cauldron")
# The engine: a cylinder, a crank and a flywheel twice as tall as the man who oiled it
WX, WY, WZ = 52, 6, 14
d.box(50, 0, 9, 54, 0, 21, "polished_blackstone_bricks")
for y in range(1, 12):
    for z in range(8, 21):
        r = math.hypot(y - WY, z - WZ)
        if 4.0 < r <= 5.1:
            d.set(WX, y, z, "red_concrete")
        elif r <= 0.7:
            d.set(WX, y, z, STEEL)
        elif r <= 4.0 and (y == WY or z == WZ or abs(abs(y - WY) - abs(z - WZ)) == 0):
            d.set(WX, y, z, "waxed_cut_copper")
d.box(50, WY, WZ, 54, WY, WZ, TUBE + "[axis=x]")
for x in (50, 54):
    d.box(x, 1, WZ, x, WY - 1, WZ, STEEL)
    d.box(x, 1, WZ - 1, x, 2, WZ + 1, STEEL)
d.box(50, 6, 15, 50, 6, 18, "quartz_pillar[axis=z]")
d.box(49, 1, 19, 51, 3, 22, STEEL)
d.box(49, 4, 19, 51, 7, 22, TEAL)
d.box(49, 7, 19, 51, 7, 22, BRASS)
d.set(50, 8, 20, "waxed_copper_bulb[lit=false,powered=false]")
d.box(53, 1, 9, 53, 2, 9, BARS)
for z in (9, 19):
    d.box(54, 1, z, 54, 1, z, BARS)
d.box(53, 6, 15, 53, 6, 28, TUBE + "[axis=z]")                      # The shaft that drives the hall
d.box(53, 6, 14, 53, 6, 14, TUBE + "[axis=x]")
d.set(53, 5, 24, STEEL)
d.set(53, 7, 24, STEEL)
# The stokers' corner: a table, a stool, a kettle
d.set(55, 1, 25, "smoker[facing=north,lit=false]")
d.set(54, 1, 25, "wood_fence")
d.set(54, 2, 25, "white_candle[candles=1,lit=false]")
d.set(53, 1, 25, stairs("wood", "west"))
d.loot(56, 1, 26, "tools", "north")
d.box(61, 1, 26, 62, 1, 26, "wood")
for x, z in ((55, 23), (62, 23), (62, 9)):
    d.set(x, 11, z, LAMP)

# One chimney can be climbed from the inside, up a very long ladder; storks live on the other
for cz in (11, 23):
    d.clear(71, 1, cz - 3, 77, 8, cz + 3)
    d.box(71, 0, cz - 3, 77, 0, cz + 3, "polished_blackstone_bricks")
    d.box(71, 9, cz - 3, 77, 9, cz + 3, lambda x, y, z: None if abs(x - 74) <= 1 and abs(z - cz) <= 1 else "polished_blackstone_bricks")
    d.set(71, 1, cz + 3, slab("polished_blackstone"))
d.box(70, 6, 10, 70, 8, 12, STEEL)
d.box(70, 6, 22, 70, 8, 24, STEEL)
d.box(69, 6, 22, 69, 8, 24, STEEL)
d.box(70, 9, 9, 70, 9, 13, d.get(70, 8, 8))
d.box(78, 1, 23, 78, 2, 23, "air")
d.box(78, 1, 11, 78, 2, 11, "air")
d.set(78, 3, 11, "trim")
d.box(72, 1, 8, 73, 1, 13, lambda x, y, z: slab("polished_blackstone") if (x + z) % 3 else "coal_block")
d.set(78, 3, 23, "trim")
d.box(79, 3, 22, 79, 3, 24, slab("trim", top=True))
d.box(74, 1, 22, 74, 57, 22, "ladder[facing=south]")
d.box(74, 1, 21, 74, 10, 21, "polished_blackstone_bricks")
d.box(74, 10, 21, 74, 57, 21, lambda x, y, z: d.get(x, y, z) or "wall")
d.box(71, 1, 26, 72, 1, 26, "coal_block")
d.set(77, 1, 26, "campfire[lit=false,facing=north,signal_fire=false]")
d.bed(77, 1, 21, "north", "gray")
d.loot(71, 1, 20, "home", "east")
for a in range(-3, 4):                                              # The nest
    for b in range(-3, 4):
        r = math.hypot(a, b)
        if r <= 3.0:
            d.set(74 + a, 50, 11 + b, "hay_block" if r > 1.6 else "brown_wool")
        if 1.9 < r <= 3.3:
            d.set(74 + a, 51, 11 + b, "wood_leaves[persistent=true]" if (a * 3 + b) % 3 == 0 else slab("wood"))
d.set(74, 51, 11, slab("smooth_quartz"))
d.set(73, 51, 12, slab("smooth_quartz"))

# ------------------------------------------------------------------------------------------------ Warehouse

d.box(64, 1, 32, 75, 1, 65, checker("smooth_stone", PALE, 2))
for z in range(32, 66):                                             # Whitewash above a green dado
    d.box(64, 2, z, 64, 9, z, lambda x, y, z: DADO if y < 4 else "wall")
d.box(64, 2, 32, 75, 9, 32, lambda x, y, z: DADO if y < 4 else "wall")
d.box(64, 2, 65, 75, 9, 65, lambda x, y, z: DADO if y < 4 else "wall")
for side_z in (32, 65):
    for x1, x2 in ((65, 66), (73, 75)):
        d.box(x1, 5, side_z, x2, 7, side_z, "air")
d.box(63, 2, 47, 64, 4, 49, "air")
d.box(63, 5, 47, 64, 5, 49, "trim")
d.box(63, 1, 47, 63, 1, 49, stairs("trim", "east"))
d.box(63, 2, 57, 64, 4, 59, "air")
d.box(64, 1, 57, 70, 1, 59, lambda x, y, z: BLACK if z == 58 else STEEL)
for x in (70, 75):
    for z in (38, 45, 52, 59):
        if x == 70:
            d.box(x, 2, z, x, 9, z, "quartz_pillar[axis=y]")
            d.box(x, 2, z, x, 3, z, TEAL)
for z in (38, 45, 52, 59):
    d.box(64, 9, z, 75, 9, z, log("wood_beam", "x"))


def box_of(x, y, z):
    """What stands on a shelf: boxes, tins of ducks, a few gaps."""
    n = (x * 7 + y * 13 + z * 5 + x * z) % 11
    return ("wood", "barrel[facing=up]", "wood", DUCK, "barrel[facing=west]", None, "yellow_wool", "wood", log("wood_beam", "x"), None, "composter")[n]


def rack(x1, x2, z1, z2, top):
    for z in range(z1, z2 + 1):
        for x in range(x1, x2 + 1):
            for y in range(2, top + 1):
                if (z - z1) % 4 == 0:
                    d.set(x, y, z, "wood_fence" if y < top else log("wood_beam", "x"))
                elif (y - 2) % 3 == 2:
                    d.set(x, y, z, slab("wood", top=True))
                elif (y - 2) % 3 == 0 or (x + y + z) % 3 == 0 and box_of(x, y - 1, z):
                    d.set(x, y, z, box_of(x, y, z))


rack(66, 67, 39, 45, 8)
rack(66, 67, 50, 54, 8)
rack(70, 71, 39, 47, 8)
d.box(70, 2, 45, 70, 9, 45, "quartz_pillar[axis=y]")
crate(72, 2, 36, False)
crate(66, 2, 61, True, "north")
crate(69, 2, 61, False)
crate(69, 5, 61, True, "west")
d.set(68, 2, 58, "wood")
d.set(70, 2, 58, "wood")
d.set(66, 2, 58, "hay_block")
d.set(66, 3, 58, DUCK)
d.set(67, 3, 58, slab("orange_concrete"))
# A truck with a fork, left with its load up
TRUCK = "orange_concrete"
d.box(72, 2, 50, 73, 2, 52, TRUCK)
d.set(72, 3, 52, TRUCK)
d.set(73, 3, 52, TRUCK)
d.set(72, 3, 51, stairs(BLACK, "south"))
for x in (72, 73):
    d.box(x, 3, 49, x, 5, 49, BARS)
    d.box(x, 4, 52, x, 4, 52, BARS)
d.box(72, 5, 50, 73, 5, 52, slab(BLACK))
d.box(72, 4, 47, 73, 4, 48, slab("wood"))
d.box(72, 5, 47, 73, 5, 48, "barrel[facing=up]")
d.set(72, 4, 49, STEEL)
d.set(73, 4, 49, STEEL)
d.loot(65, 2, 64, "warehouse", "north")
d.loot(74, 2, 44, "warehouse", "west")
# The dispatcher's window
d.box(65, 2, 34, 65, 2, 34, None)

# The cabinet of failures: every duck that was too strange to sell, and nobody had the heart to melt
d.box(64, 2, 38, 71, 6, 38, lambda x, y, z: DADO if y < 4 else WHITE)
d.box(71, 2, 33, 71, 6, 38, lambda x, y, z: DADO if y < 4 else WHITE)
d.box(65, 7, 33, 71, 7, 38, slab("wood"))
d.box(65, 1, 33, 70, 1, 37, checker("purple_terracotta", "black_terracotta"))
d.door(71, 2, 35, "west")
for x in (66, 69):
    d.box(x - 1, 2, 33, x + 1, 2, 33, "purple_wool")
d.box(65, 2, 33, 70, 2, 33, "purple_wool")
d.box(65, 2, 37, 70, 2, 37, "purple_wool")
mduck(66, 3, 33, "east", 3, "light_blue", "red")
mduck(69, 3, 33, "east", 3, "lime", "purple")
d.set(69, 5, 33, "lime_concrete")                                   # Two heads
d.set(70, 5, 33, slab("purple_concrete"))
mduck(66, 3, 37, "east", 3, "black", "black")
d.set(68, 3, 37, stairs("yellow_concrete", "east"))                 # No head at all
d.set(69, 3, 37, DUCK)
d.set(70, 3, 37, stairs("yellow_concrete", "west"))
d.set(65, 2, 35, "purple_wool")
d.set(65, 3, 35, "green_concrete")
d.set(65, 4, 35, slab("green_concrete"))
d.loot(65, 2, 34, "treasure", "east")
d.set(65, 2, 36, "potted_wither_rose")
d.set(68, 6, 35, LAMP)

# Stairs along the dock wall to the roof
d.flight(75, 2, 64, "north", 9, 1, material="trim", under="trim")
for i in range(1, 9):
    d.clear(75, 2, 64 - i, 75, i, 64 - i) if i > 2 else None
d.box(73, 11, 53, 76, 14, 65, lambda x, y, z: "wall" if x in (73, 76) or z in (53, 65) else None)
d.box(74, 11, 53, 75, 12, 53, "air")
d.box(74, 11, 56, 74, 11, 64, BARS)
d.box(74, 10, 54, 74, 10, 64, "flat_roof")
d.box(72, 15, 52, 77, 15, 66, "roof")
d.box(73, 16, 53, 76, 16, 65, slab("roof"))
for z in (57, 58, 61, 62):
    d.box(76, 12, z, 76, 13, z, GLASS)
    d.box(73, 12, z, 73, 13, z, GLASS)

# The roof: vegetables, hives and deck chairs, for the night shift coming off
for z1 in (34, 39):
    d.box(66, 11, z1, 73, 11, z1 + 2, lambda x, y, z: "wood" if x in (66, 73) or z in (z1, z1 + 2) else "farmland[moisture=0]")
    for x in range(67, 73):
        d.set(x, 12, z1 + 1, ("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]")[(x + z1) // 2 % 3])
d.box(66, 11, 44, 66, 11, 46, "beehive[facing=east,honey_level=0]")
d.box(67, 11, 48, 72, 11, 51, lambda x, y, z: "accent" if x in (67, 72) or z in (48, 51) else None)   # Skylight
d.box(67, 12, 48, 72, 12, 51, lambda x, y, z: slab("trim") if x in (67, 72) or z in (48, 51) else "glass")
d.box(68, 10, 49, 71, 10, 50, "glass")
d.box(67, 11, 55, 71, 11, 57, lambda x, y, z: "accent" if x in (67, 71) or z in (55, 57) else None)
d.box(67, 12, 55, 71, 12, 57, lambda x, y, z: slab("trim") if x in (67, 71) or z in (55, 57) else "glass")
d.box(68, 10, 56, 70, 10, 56, "glass")
for z in (60, 62, 64):
    d.set(67, 11, z, stairs(("yellow", "white", "orange")[z % 3] + "_wool", "west"))
    d.set(68, 11, z, slab(("yellow", "white", "orange")[z % 3] + "_wool"))
d.set(66, 11, 61, "barrel[facing=up]")
d.set(66, 12, 61, "potted_dandelion")
d.set(70, 11, 44, "water_cauldron[level=3]")
d.box(74, 11, 34, 74, 12, 36, "wood_leaves[persistent=true]")

# ---- Lorries

# Backed up to the first dock, its load half in
d.box(77, 1, 33, 78, 1, 36, slab("trim", top=True))
d.box(79, 1, 33, 83, 1, 36, lambda x, y, z: BLACK if z in (33, 36) and x in (80, 82) else slab(STEEL, top=True))
d.box(79, 2, 33, 83, 5, 36, lambda x, y, z: None if y < 5 and z in (34, 35) and x < 83 else ("white_concrete" if not (y == 4 and x in (80, 81, 82)) else DUCK))
d.box(79, 2, 33, 79, 4, 36, lambda x, y, z: None if z in (34, 35) else WHITE)
d.box(80, 2, 34, 82, 2, 35, lambda x, y, z: "barrel[facing=up]" if (x + z) % 2 else "yellow_wool")
d.box(84, 1, 33, 86, 1, 36, lambda x, y, z: BLACK if z in (33, 36) and x == 85 else "red_concrete")
d.box(84, 2, 33, 86, 2, 36, "red_concrete")
d.box(84, 3, 33, 85, 3, 36, lambda x, y, z: "red_concrete" if x == 84 else "gray_stained_glass")
d.box(84, 4, 33, 85, 4, 36, slab("red_concrete"))
d.box(87, 2, 34, 87, 2, 35, None)
d.set(86, 2, 33, "redstone_lamp")
d.set(86, 2, 36, "redstone_lamp")
# And the one that was to take the big order: a duck on a flat bed, roped down
d.box(79, 1, 60, 83, 1, 74, lambda x, y, z: BLACK if x in (79, 83) and z in (61, 66, 67, 73) else slab(STEEL, top=True))
d.box(79, 2, 65, 83, 2, 75, "wood")
d.box(79, 2, 59, 83, 2, 63, "green_concrete")
d.box(79, 1, 59, 83, 1, 60, lambda x, y, z: "green_concrete" if z == 59 else d.get(x, y, z))
d.box(79, 3, 61, 83, 3, 63, lambda x, y, z: "green_concrete" if z == 63 else "gray_stained_glass" if z == 61 or x in (79, 83) else None)
d.box(79, 4, 61, 83, 4, 63, "green_concrete")
d.box(79, 5, 62, 83, 5, 63, slab("green_concrete"))
d.set(79, 2, 59, "redstone_lamp")
d.set(83, 2, 59, "redstone_lamp")
duck(81, 3, 70, 3.1, "north")
for z in range(4, 86, 5):                                           # Lane markings
    if not 28 < z < 66:
        d.box(82, 0, z, 82, 0, z + 1, WHITE)
# The barrier at the lorry gate
d.box(78, 1, 84, 78, 2, 84, STEEL)
for i in range(1, 7):
    d.set(78 + i, 2, 84, "red_concrete_slab[type=bottom]" if i % 2 else "white_concrete_slab[type=bottom]")

# ------------------------------------------------------------------------------------------------ The garden

d.box(8, 0, 4, 9, 0, 25, "paving_2")
d.box(2, 0, 14, 13, 0, 15, "paving_2")
d.box(9, 0, 24, 13, 0, 25, "paving_2")
for x in range(2, 8):                                               # A pond, with a house for its real ducks
    for z in range(5, 14):
        r = math.hypot((x - 4.5) / 3.0, (z - 9) / 4.0)
        if r <= 0.95:
            d.set(x, 0, z, "water")
            d.set(x, -1, z, "clay")
        elif r <= 1.35:
            d.set(x, 0, z, "cobbles")
d.set(3, 1, 7, "lily_pad")
d.set(5, 1, 11, "lily_pad")
for x, z in ((2, 6), (7, 12), (2, 12)):
    d.box(x, 1, z, x, 2, z, "sugar_cane") if (x, z) != (2, 6) else None
d.box(4, 0, 9, 5, 0, 9, "wood")
d.box(4, 1, 9, 5, 1, 9, "wood")
d.set(4, 1, 9, "wood_trapdoor[facing=south,half=bottom,open=true]")
d.box(4, 2, 8, 5, 2, 10, lambda x, y, z: slab("roof") if z != 9 else "roof")
for x, z in ((4, 19), (12, 9), (4, 23), (12, 20)):
    d.tree(x, 1, z, 5, 2.4)
bench(7, 18, 7, 20, "east")
bench(10, 6, 10, 8, "west")
bench(10, 11, 10, 12, "west")
for z in range(16, 24):
    d.set(2, 1, z, "wood_leaves[persistent=true]") if z % 4 else None
for x, z in ((6, 16), (5, 16), (3, 17), (10, 16), (11, 16), (10, 17), (6, 24), (5, 25), (11, 5), (12, 5), (10, 21), (10, 22), (7, 23), (3, 21)):
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None:
        d.set(x, 1, z, ("dandelion", "oxeye_daisy", "azure_bluet", "poppy")[(x + z) % 4])
lamppost(10, 13)
lamppost(7, 4)

# Between the boiler house and the hall: pipes overhead, drums below
d.box(46, 9, 12, 47, 9, 12, "waxed_cut_copper")
d.box(46, 5, 18, 47, 6, 18, "waxed_cut_copper")
for x, z in ((46, 8), (47, 8), (46, 9), (47, 20), (64, 29), (65, 29), (52, 29)):
    d.set(x, 1, z, ("orange_concrete", "barrel[facing=up]", "cyan_concrete")[(x + z) % 3])


# ------------------------------------------------------------------------------------------------ Ways up and over

# On top of the boilers
d.box(61, 1, 19, 61, 8, 19, STEEL)
d.box(61, 1, 20, 61, 8, 20, "ladder[facing=south]")
d.box(57, 8, 14, 65, 8, 15, GRATE)
# Out of the duck's flank, over the rim of the bath
for i, z in enumerate((75, 74, 73)):
    d.set(67, DY + 1 + i, z, stairs("orange_concrete", "north"))
    d.box(67, DY + 1, z, 67, DY + i, z, "orange_concrete") if i else None
d.box(67, DY + 1, 72, 67, DY + 3, 72, "orange_concrete")
d.clear(67, DY + 4, 69, 67, DY + 5, 75)
d.set(67, DY + 3, 71, DUCK)
# The sweep's path across the roofs: compound house, five teeth, warehouse
d.clear(23, 22, 27, 24, 23, 27)
d.box(23, 21, 27, 24, 21, 27, "trim")
for x0 in TEETH[1:]:
    d.box(x0 - 1, 13, 44, x0 - 1, 19, 44, "ladder[facing=west]")
    d.set(x0, 19, 44, "roof")
d.clear(62, 14, 45, 62, 14, 47)

# What people kept in corners: by the gate, in the shop, among the powders, first aid in the hall, and so on
for x, y, z, table, facing in ((53, 1, 79, "office", "west"), (17, 1, 80, "shop", "west"), (43, 1, 10, "warehouse", "west"), (60, 1, 30, "medical", "south"),
                               (19, 6, 68, "books", "north"), (18, 1, 44, "home", "west"), (3, 1, 25, "tools", "north"), (49, 1, 8, "tools", "south"),
                               (74, 12, 64, "home", "north"), (72, 2, 33, "warehouse", "south"), (7, 1, 1, "warehouse", "south")):
    d.loot(x, y, z, table, facing)

d.save()
