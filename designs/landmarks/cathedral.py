"""The cathedral of the Sun, the River and the Stars.

  South    a forecourt with a pool, three portals, a rose window for the sun, two towers of which one was never finished
  Middle   the nave: a river runs down the floor, the vault is a night sky, the glass is cool in the west and warm in the east
  Crossing a lantern with a sun that still works, hung fifty metres above the floor
  North    the choir over its crypt, the ambulatory and five chapels; the chapter house in the corner
  Above    the timber "forest" over the vaults, the bells, the watchman's room, and the stair inside the spire

Drawn in three steps. The west half first, with u counting blocks from the middle line outwards (u 0 is x 31) and layers
counted from the church floor; then the mirror image; then all of it goes up two layers, onto its steps, and the rest follows.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, log, opposite, slab, split, stairs

d = Design("cathedral", "Cathedral")

INNER, RIB, POST = "calcite", "polished_calcite", "polished_calcite_wall[east=none,north=none,south=none,up=true,west=none]"
NIGHT, STAR, GOLD = "blue_concrete", "honeycomb_block", "bamboo_mosaic"
LAMP = "redstone_lamp"
CANDLE = "candle[candles=3,lit=false]"
PIERS = (35, 40, 45)                                               # The piers of the nave stand on these z
BAYS = ((31, 34), (36, 39), (41, 44))
MID = 23.5                                                         # The middle of the transept
APSE = 17.5                                                        # The apse and everything round it turn about this z
SPRING, EAVES = 24, 34


# ------------------------------------------------------------------------------------------------ Tools

def s(u, y, z, block):
    d.set(31 - u, y, z, block)


def b(u1, y1, z1, u2, y2, z2, block):
    d.box(31 - u1, y1, z1, 31 - u2, y2, z2, block)


def cut(u1, y1, z1, u2, y2, z2):
    d.clear(31 - u1, y1, z1, 31 - u2, y2, z2)


def pointed(a, half=5.0):
    """How high a pointed arch or vault stands above its springing, at distance a from its middle. Exactly as tall as it is
    wide divided by 1.15, like an equilateral arch."""
    a = abs(a) * 5 / half
    return math.sqrt(max(0, 100 - (5 + a) ** 2)) * half / 5


def pane(colour):
    return colour + "_stained_glass_pane"


def arch(put, first, last, bottom, spring, fill=None, frame=None, low="west", high="east", rise=None, corner="trim"):
    """Opens an arch in a wall: put(along, y, block), None meaning air. The curve is smoothed with upside-down stairs."""
    middle, half = (first + last) / 2, (last - first + 1) / 2
    tops = {a: spring + round(pointed(a - middle, half) * (rise or 1)) for a in range(first, last + 1)}
    for a in range(first, last + 1):
        for y in range(bottom, tops[a] + 1):
            put(a, y, fill(a - middle, y) if callable(fill) else fill)
        side = low if a < middle else high
        if a != middle and tops.get(a + (-1 if a < middle else 1), spring - 1) < tops[a]:
            put(a, tops[a], stairs(corner, side, top=True))
        if frame:
            put(a, tops[a] + 1, frame)
    return tops


def plane_z(z):
    """A pen for walls that run west to east, in u."""
    def put(u, y, block):
        d.blocks.pop((31 - int(u), y, z), None) if block is None else s(u, y, z, block)
    return put


def plane_u(u):
    def put(z, y, block):
        d.blocks.pop((31 - u, y, z), None) if block is None else s(u, y, z, block)
    return put


def lancet(v, y, half=2, seed=0):
    """Stained glass: a border, medallions strung on a stem. Drawn in cool colours; the east side is recoloured later."""
    edge = abs(v) > half - 1
    n = (y + seed) % 6
    if edge:
        return pane("blue" if n not in (0, 3) else "light_blue")
    if n in (1, 2):
        return pane("cyan" if n == 1 else "white")
    if n in (4, 5):
        return pane("light_blue" if n == 4 else "purple")
    return pane("blue")


def polar(u, z):
    """Distance from the middle of the apse and the angle from due north, in degrees."""
    return math.hypot(u + 0.5, APSE - z), math.degrees(math.atan2(u + 0.5, APSE - z))


def inwards(u, z):
    """The side on which the middle of the apse lies."""
    return "south" if APSE - z > u + 0.5 else "east"


def ring(r1, r2, y1, y2, block, u_max=20):
    """Everything in the apse between two radii."""
    for z in range(0, 18):
        for u in range(0, u_max):
            r, angle = polar(u, z)
            if r1 <= r < r2:
                for y in range(y1, y2 + 1):
                    s(u, y, z, block(u, y, z, r, angle) if callable(block) else block)


def octagon(dx, dz):
    return max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * 0.7071)


# ------------------------------------------------------------------------------------------------ The body of the church

FLOOR = "smooth_quartz"

# Floors
b(0, 0, 17, 6, 0, 56, RIB)
b(7, 0, 30, 15, 0, 45, RIB)
b(5, 0, 46, 15, 0, 56, RIB)
b(0, 0, 57, 15, 0, 58, RIB)
b(7, 0, 17, 23, 0, 30, RIB)
ring(0, 13, 0, 0, RIB)

# Nave: arcade, triforium, clerestory
b(5, 1, 29, 5, EAVES, 45, INNER)
b(6, 1, 29, 6, EAVES, 45, lambda x, y, z: "wall" if y > 20 else INNER)
b(12, 1, 31, 12, 16, 45, lambda x, y, z: "wall" if y > 9 else INNER)
b(7, 11, 31, 11, 12, 45, RIB)
for a, e in BAYS:
    for u in (5, 6):
        arch(plane_u(u), a, e, 1, 6, low="north", high="south", corner="polished_calcite")
    for z in range(a, e + 1):                                      # The gallery over the aisle
        s(5, 13, z, "polished_calcite_wall")
        s(6, 13, z, None)
        for y in (13, 14, 15, 16):
            d.blocks.pop((31 - 6, y, z), None)
        for y in (14, 15, 16):
            d.blocks.pop((31 - 5, y, z), None)
    s(5, 16, a, stairs(RIB, "north", top=True))
    s(5, 16, e, stairs(RIB, "south", top=True))
    s(5, 16, a + 1, stairs(RIB, "south", top=True))
    s(5, 16, a + 2, stairs(RIB, "north", top=True))
    for z in range(a, e + 1):                                      # Bands in the wall
        s(5, 12, z, RIB)
        s(5, 18, z, RIB)
    tops = arch(plane_u(5), a, e, 21, SPRING + 3, lambda v, y: lancet(v, y), low="north", high="south")
    arch(plane_u(6), a, e, 21, SPRING + 3, low="north", high="south")
    b(7, 21, a, 7, 21, e, slab("trim", top=True))
for z in (29, 30) + PIERS:
    b(5, 1, z, 6, EAVES, z, lambda x, y, z: RIB if x == 26 else "accent" if y > 20 else RIB)
    if z != 29:
        b(4, 1, z, 4, SPRING, z, POST)
        s(4, 0, z, RIB)
        s(4, SPRING, z, RIB)
        s(4, 11, z, RIB)
        s(4, 1, z, RIB)

# Aisle vaults
for z in range(31, 46):
    for u in range(7, 12):
        v = min(abs(z - (a + e) / 2) for a, e in BAYS)
        across, along = pointed(u - 9, 2.5), pointed(v, 2.5)
        height = across if z in PIERS else max(across, along)
        rib = z in PIERS or abs(across - along) < 0.7
        for y in range(6 + round(height), 11):
            s(u, y, z, RIB if rib else INNER)

# Side chapels between the buttresses, each under its own gable
b(12, 0, 31, 16, 0, 45, RIB)
for a, e in BAYS:
    b(13, 1, a - 1, 16, 9, e + 1, lambda x, y, z: "wall" if x == 15 else INNER)
    cut(13, 1, a, 15, 8, e)
    arch(plane_u(12), a, e, 1, 5, low="north", high="south", corner="polished_calcite")
    arch(plane_u(16), a, e, 3, 5, lambda v, y: lancet(v, y, seed=2), low="north", high="south")
    b(17, 2, a, 17, 2, e, slab("trim", top=True))
    for u in range(12, 18):
        for i in range(3):
            y = 9 + i
            north, south = a - 1 + i, e + 1 - i
            if u < 17:
                b(u, y, north + 1, u, y, south - 1, "wall" if u == 16 else INNER if i == 0 else None) if u in (12, 16) else None
            s(u, y, north, stairs("roof", "south"))
            s(u, y, south, stairs("roof", "north"))
    s(17, 12, a + 1, slab("roof")), s(17, 12, a + 2, slab("roof"))
    b(12, 12, a + 1, 17, 12, a + 2, slab("roof"))
    s(16, 12, a + 1, "trim"), s(16, 12, a + 2, "trim")
    # Windows of the gallery, above the chapels
    for z in (a + 1, a + 2):
        b(12, 14, z, 12, 15, z, pane("light_blue"))
b(12, 9, 31, 12, 16, 45, lambda x, y, z: "wall" if d.get(x, y, z) is None else None)

# Lean-to roof of the gallery
for i in range(7):
    b(13 - i, 16 + i, 31, 13 - i, 16 + i, 45, stairs("roof", "east"))
b(13, 15, 31, 13, 15, 45, stairs("trim", "east", top=True))
b(12, 16, 31, 12, 16, 45, "wall")

# Buttresses: a pier with set-offs, a flying arch, a pinnacle
def pinnacle(u, y, z, tall=3):
    s(u, y, z, "trim")
    for side, (dx, dz) in SIDES.items():
        s(u - dx, y, z + dz, stairs("trim", opposite(side))) if d.get(31 - u + dx, y, z + dz) is None else None
    b(u, y + 1, z, u, y + tall, z, "trim_wall")
    s(u, y + tall + 1, z, "lightning_rod[facing=up]")


def flyer(z, u_pier=15, u_wall=7, low=20):
    """An arch from the pier up to the wall of the nave."""
    n = u_pier - u_wall
    for i in range(n + 1):
        u, y = u_pier - i, low + i
        s(u, y, z, "accent")
        s(u, y + 1, z, stairs("trim", "east"))
        s(u, y - 1, z, stairs("trim", "west", top=True) if i > 1 else "accent")
    b(u_wall, low + n - 4, z, u_wall, low + n, z, "accent")
    s(u_wall, low + n - 5, z, stairs("trim", "east", top=True))


for z in PIERS:
    b(17, 1, z, 18, 8, z, "accent")
    s(18, 9, z, stairs("trim", "east"))
    b(17, 9, z, 17, 14, z, "accent")
    s(17, 15, z, stairs("trim", "east"))
    b(16, 9, z, 16, 23, z, "accent")
    b(15, 9, z, 15, 22, z, "accent")
    b(12, 9, z, 14, 12, z, "accent")
    b(18, 1, z, 18, 1, z, "foundation")
    flyer(z)
    pinnacle(16, 24, z)

# Transept: walls two deep, tall windows, a rose at the end
for z, block in ((18, INNER), (17, "wall"), (29, INNER), (30, "wall")):
    b(7, 1, z, 23, EAVES, z, block)
b(22, 1, 19, 22, EAVES, 28, INNER)
b(23, 1, 17, 23, EAVES, 30, "wall")
for z in (17, 18, 29, 30):                                          # Crossing piers
    b(5, 1, z, 6, EAVES, z, RIB)
b(4, 1, 19, 4, SPRING, 19, POST), b(4, 1, 28, 4, SPRING, 28, POST)
for u in (12, 17):
    for z, out in ((19, 16), (28, 31)):
        b(u, 1, z, u, SPRING, z, POST)
        for y in (1, 11, SPRING):
            s(u, y, z, RIB)
        b(u, 1, out, u, EAVES - 3, out, "accent")
        s(u, EAVES - 2, out, stairs("trim", "south" if out < 20 else "north"))
for u in range(7, 23):
    for z in (18, 29):
        s(u, 12, z, RIB)
    if u not in (12, 17):
        for z in (18, 29):
            s(u, 18, z, RIB)


def open_bay(first, last, z_in, z_out, bottom, spring, seed=0):
    arch(plane_z(z_in), first, last, bottom, spring, lambda v, y: lancet(v, y, seed=seed), low="east", high="west")
    arch(plane_z(z_out), first, last, bottom, spring, low="east", high="west")
    out = z_out + (1 if z_out > z_in else -1)
    b(first, bottom - 1, out, last, bottom - 1, out, slab("trim", top=True))


for z_in, z_out in ((18, 17), (29, 30)):
    open_bay(8, 11, z_in, z_out, 23, SPRING + 3)
    open_bay(13, 16, z_in, z_out, 17, SPRING + 3, 3)
    open_bay(18, 21, z_in, z_out, 5, SPRING + 3, 1)
    b(18, 13, z_in, 21, 13, z_in, RIB), b(18, 13, z_out, 21, 13, z_out, "trim")
    for z in (z_in, z_out):                                        # Into the aisle and the ambulatory
        arch(plane_z(z), 7, 11, 1, 6, low="east", high="west", corner="polished_calcite")


def rose(put, middle, radius, sun=True):
    """A round window in two layers: put(a, y, out, block), a and y from its middle, which lies between four blocks."""
    n = math.ceil(radius)
    for i in range(-n, n):
        for j in range(-n, n):
            a, y = i + 0.5, j + 0.5
            r = math.hypot(a, y)
            if r > radius + 0.35:
                continue
            r *= 5 / radius
            spoke = abs(abs(a) - abs(y)) < 0.5
            if r > 4:
                put(i, j, 0, "trim"), put(i, j, 1, "trim")
                continue
            put(i, j, 1, None)
            if r < 1:
                block = pane("yellow")
            elif spoke and r > 1.5:
                block = "trim"
            elif r < 2.2:
                block = pane("orange" if sun else "white")
            elif r < 3:
                block = pane("red" if sun else "light_blue")
            else:
                block = pane("yellow" if sun else "blue")
            put(i, j, 0, block)


def rose_u(i, j, out, block):
    plane_u(22 + out)(int(MID + 0.5) + i, 23 + j, block)


rose(rose_u, 0, 5, sun=False)

# Vaults
def stars(x, z):
    return (x * 7 + z * 11 + x * z * 3) % 7 == 0


def vault(u, z, height, rib):
    for y in range(SPRING + round(height), SPRING + round(height) + 3):
        if y <= EAVES:
            s(u, y, z, RIB if rib else STAR if stars(31 - u, z) else NIGHT)


for z in range(29, 56):
    for u in range(0, 5):
        across = pointed(u + 0.5)
        middle = 32.5 + 5 * round((z - 32.5) / 5)
        along = pointed(abs(z - middle) * 2)
        if z in (29, 30):
            vault(u, z, across - 1, True)
        elif z % 5 == 0:
            vault(u, z, across - 0.6, True)
        else:
            vault(u, z, max(across, along), abs(across - along) < 0.75)
for u in range(5, 22):
    for z in range(19, 29):
        across = pointed(z - MID)
        middle = 9.5 + 5 * round((u - 9.5) / 5)
        along = pointed(abs(u - middle) * 2)
        if u in (5, 6):
            vault(u, z, across - 1, True)
        elif u in (7, 12, 17):
            vault(u, z, across - 0.6, True)
        else:
            vault(u, z, max(across, along), abs(across - along) < 0.75)
for z in (17, 18):
    for u in range(0, 5):
        vault(u, z, pointed(u + 0.5) - 1, True)

# ------------------------------------------------------------------------------------------------ The apse

COLUMNS = (18, 54, 90)                                             # Angles of the piers round the choir


def bay_offset(r, angle):
    """How far a place is from the middle of its bay of the apse, along the curve."""
    middle = min((0, 36, 72), key=lambda each: abs(each - angle))
    return r * math.sin(math.radians(angle - middle)), middle


def hemicycle(u, y, z, r, angle):
    off, middle = bay_offset(r, angle)
    inner = r < 6
    a = abs(off)
    if y <= 9 and a < 1.45 and y <= 6 + pointed(a, 1.5):
        return None
    if 13 <= y <= 15 and a < 1.2:
        return "light_blue_terracotta" if not inner else None
    if 21 <= y and a < 1.45 and y <= SPRING + 4 + pointed(a, 1.5):
        if not inner:
            return None
        return pane("yellow" if middle == 0 and y in (25, 26) else "white" if (y + round(off)) % 7 == 0 else "blue" if a < 0.8 else "purple")
    if y in (12, 18) and inner:
        return RIB
    if a > 1.45:
        return RIB if inner or y < 21 else "accent"
    return INNER if inner or y < 21 else "wall"


for z in range(0, 18):
    for u in range(0, 8):
        r, angle = polar(u, z)
        if 5 <= r < 7:
            for y in range(1, EAVES + 1):
                block = hemicycle(u, y, z, r, angle)
                if block:
                    s(u, y, z, block)
        elif r < 5:
            off, middle = bay_offset(max(r, 3), angle)
            vault(u, z, pointed(r), abs(off) > max(r, 3) * 0.31 - 0.5 and r > 1)

# Ambulatory and its vault; a wall with chapels behind
def ambulatory(u, y, z, r, angle):
    off, _ = bay_offset(9.5, angle)
    height = max(pointed(r - 9.5, 2.5), pointed(off * 0.83, 2.6))
    if y < 6 + round(height):
        return None
    return RIB if abs(off) > 2.4 or abs(pointed(r - 9.5, 2.5) - pointed(off * 0.83, 2.6)) < 0.5 else INNER


ring(7, 12, 1, 11, ambulatory)
ring(12, 13, 1, 12, "wall")
ring(12, 13.4, 13, 13, stairs("trim", "south", top=True))


def cone(r_low, r_high, y_low, y_high):
    """A lean-to roof round the apse."""
    def put(u, y, z, r, angle):
        height = y_high - (r - r_low) * (y_high - y_low) / (r_high - r_low)
        if height - 1.6 < y <= height:
            return stairs("roof", inwards(u, z)) if y + 1 > height else "roof"
        return None
    ring(r_low, r_high, y_low - 1, y_high, put)


ring(7, 12, 12, 15, INNER)                                         # No room for anyone in there
cone(7, 13.6, 13, 20)

CHAPELS = (0, 36, 72)
SPOTS = [(13 * math.sin(math.radians(t)), 13 * math.cos(math.radians(t)), t) for t in CHAPELS]
for px, pz, t in SPOTS:
    cells = {}
    for z in range(0, 17):
        for u in range(0, 18):
            r = math.hypot(u + 0.5 - px, APSE - z - pz)
            r0, _ = polar(u, z)
            if r < 3.5 and r0 >= 11.6:
                cells[u, z] = r, r0
    for (u, z), (r, r0) in cells.items():
        s(u, 0, z, RIB)
        if r >= 2.5:
            if r0 >= 12:
                b(u, 1, z, u, 8, z, "wall")
                s(u, 9, z, "trim")
        else:
            cut(u, 1, z, u, 8, z)
            b(u, 8, z, u, 9, z, NIGHT)
        rise = 3.9 - r
        for y in range(9, 9 + max(1, round(rise * 1.7)) + 1):
            if r0 > 12.2 and (y >= 9 + round(rise * 1.7) - 1):
                s(u, y, z, "roof")
    # A window in each wall that looks out
    for (u, z), (r, r0) in cells.items():
        if r >= 2.5 and r0 > 14 and (abs(u + 0.5 - px) < 0.8 or abs(APSE - z - pz) < 0.8 or abs(abs(u + 0.5 - px) - abs(APSE - z - pz)) < 0.45):
            b(u, 3, z, u, 6, z, lambda x, y, z: pane(("blue", "cyan", "purple", "light_blue")[y % 4]))

for t in (18, 54):                                                 # Flying buttresses of the choir
    si, co = math.sin(math.radians(t)), math.cos(math.radians(t))
    for k in range(0, 33):
        r = 7 + k / 4
        u, z = math.floor(r * si), math.floor(APSE - r * co + 0.5)
        y = round(28 - (r - 7))
        s(u, y, z, "accent"), s(u, y - 1, z, "accent" if r > 13 or r < 8 else stairs("trim", opposite(inwards(u, z)), top=True))
        s(u, y + 1, z, stairs("trim", inwards(u, z)))
    for r in (13.2, 14, 14.8):
        u, z = math.floor(r * si), math.floor(APSE - r * co + 0.5)
        b(u, 1, z, u, 21 if r < 14.5 else 13, z, "accent")
        if r > 14.5:
            s(u, 14, z, stairs("trim", inwards(u, z)))
    u, z = math.floor(14 * si), math.floor(APSE - 14 * co + 0.5)
    b(u, 21, z, u, 23, z, "accent")
    pinnacle(u, 24, z)

# ------------------------------------------------------------------------------------------------ Roofs

def roof_height(u, z):
    """The surface of the steep roofs, or None outside them."""
    found = []
    if z >= 18 and (u <= 7 and z < 46 or u <= 4 and z <= 56):
        found.append(EAVES + 2 * (7 - u))
    if z < 18:
        r, _ = polar(u, z)
        if r < 7.9:
            found.append(EAVES + 2 * (7.3 - r))
    if 16 <= z <= 31 and u <= 24:
        found.append(EAVES + 2 * (7 - (abs(z - MID) - 0.5)))
    return max(found) if found else None


for z in range(0, 57):
    for u in range(0, 25):
        here = roof_height(u, z)
        if here is None:
            continue
        beside = {side: roof_height(abs(u - dx) if u - dx >= 0 else 0, z + dz) for side, (dx, dz) in SIDES.items()}
        lowest = min([h if h is not None else EAVES for h in beside.values()])
        up = max((side for side in beside if beside[side] is not None), key=lambda side: beside[side])
        top = math.floor(here) + 1
        for y in range(max(EAVES, math.floor(lowest) + 1), top + 1):
            s(u, y, z, "roof" if y < top else stairs("roof", up) if beside[up] > here else "roof")
for u in range(0, 7):
    for z in range(10, 56):
        inside = z >= 18 and (z < 46 or u < 5) or z < 18 and polar(u, z)[0] < 6
        if inside:
            s(u, EAVES, z, "wood")
b(7, EAVES, 18, 22, EAVES, 29, "wood")
b(23, EAVES, 17, 23, EAVES, 30, "wall")
for z in range(17, 31):                                            # The gable over the rose
    top = EAVES + 2 * (7 - int(abs(z - MID) - 0.5)) - 1
    b(23, EAVES, z, 23, top, z, "wall")
for z, y in ((21, 38), (26, 38)):
    b(23, 37, 22, 23, 41, 25, lambda x, y, z: pane("white"))
b(24, 36, 22, 24, 36, 25, slab("trim", top=True))
for z in range(30, 46):                                            # Cornice under the eaves
    s(7, EAVES - 1, z, stairs("trim", "east", top=True))
for u in range(8, 23):
    for z, side in ((16, "south"), (31, "north")):
        if d.get(31 - u, EAVES - 1, z) is None:
            s(u, EAVES - 1, z, stairs("trim", side, top=True))

# Corner turrets of the transept
for z in (17, 30):
    out = 16 if z == 17 else 31
    b(22, 1, out, 23, 40, out, "accent"), b(24, 1, z, 24, 40, z, "accent")
    b(23, EAVES, z, 23, 42, z, "accent")
    b(24, 1, out, 24, 20, out, "accent")
    s(24, 21, out, slab("trim"))
    pinnacle(23, 43, z, 4)
    s(22, 41, out, slab("trim")), s(23, 41, out, slab("trim")), s(24, 41, z, slab("trim"))
    b(24, 1, z, 24, 1, z, "foundation")

# ------------------------------------------------------------------------------------------------ The two towers, up to layer 34

TOWER, TZ = 10, 51                                                 # u and z of the middle


def tower_faces(y1, y2, body, sides=("south", "west", "north", "east")):
    """Runs body(put, side): put(a, y, out, block), a from -5 to 5 across the face."""
    for side in sides:
        dx, dz = SIDES[side]

        def put(a, y, out, block, dx=dx, dz=dz):
            u = TOWER - dx * (5 + out) if dx else TOWER + a
            z = TZ + dz * (5 + out) if dz else TZ + a
            d.blocks.pop((31 - u, y, z), None) if block is None else s(u, y, z, block)
        ends = ("north", "south") if dx else ("east", "west")
        body(put, side, ends)


def twin(put, side, ends, bottom, spring, glass):
    """Two tall lancets side by side, with a shaft between them."""
    for first in (-3, 1):
        arch(lambda a, y, block: put(a, y, 0, block), first, first + 2, bottom, spring, glass, low=ends[0], high=ends[1])
        for a in range(first, first + 3):
            put(a, bottom - 1, 1, slab("trim", top=True))


d.walls(31 - 15, 1, 46, 31 - 5, 44, 56, "wall")
d.walls(31 - 15, 1, 46, 31 - 5, 1, 56, "foundation")
b(5, 1, 46, 5, 33, 55, lambda x, y, z: RIB if z == 46 or y in (1, 12, 18) else INNER)


def corner_piers(y1, y2, out=1, block="accent", sides=("south", "west", "north", "east")):
    tower_faces(y1, y2, lambda put, side, ends: [put(a, y, out, block) for a in (-5, -4, 4, 5) for y in range(y1, y2 + 1)], sides)


def string(y, block, out=1, sides=("south", "west", "north", "east"), reach=5):
    def body(put, side, ends):
        for a in range(-reach, reach + 1):
            put(a, y, out, block if isinstance(block, str) else block(side))
    tower_faces(y, y, body, sides)


def ledge(side):
    return stairs("trim", opposite(side), top=True)


OUTER = ("south", "west")
clear_glass = lambda v, y: "glass_pane"
# Lower stage: on the front a portal, on the side windows
corner_piers(1, 50, sides=("south", "west"))
corner_piers(17, 50, sides=("north",)), corner_piers(35, 50, sides=("east",))
corner_piers(1, 1, 1, "foundation", ("south", "west"))
tower_faces(0, 0, lambda put, side, ends: [put(a, y, 2, "accent" if y > 1 else "foundation") for a in (-5, 5) for y in range(1, 18)], OUTER)
tower_faces(0, 0, lambda put, side, ends: [put(a, 18, 2, stairs("trim", opposite(side))) for a in (-5, 5)], OUTER)
tower_faces(0, 0, lambda put, side, ends: twin(put, side, ends, 4, 8, clear_glass), ("west",))
string(12, ledge, 1, OUTER, 3)
tower_faces(0, 0, lambda put, side, ends: twin(put, side, ends, 20, 28, clear_glass), OUTER)
tower_faces(0, 0, lambda put, side, ends: twin(put, side, ends, 24, 28, clear_glass), ("north",))
tower_faces(0, 0, lambda put, side, ends: [put(0, y, 1, "trim") for y in range(19, 33)], OUTER + ("north",))
string(33, ledge, 1, OUTER + ("north",), 3)
string(34, "trim", 1, OUTER + ("north",), 5)
tower_faces(0, 0, lambda put, side, ends: twin(put, side, ends, 37, 44, lambda v, y: "glass_pane" if y > 36 else None), OUTER + ("north",))
tower_faces(0, 0, lambda put, side, ends: [put(0, y, 1, "trim") for y in range(35, 48)], OUTER + ("north",))

# The row of figures: the founders, on a ledge right across the front
for u in range(0, 16):
    if u in (5, 6, 14, 15):
        continue
    s(u, 13, 57, "trim")
    s(u, 12, 57, stairs("trim", "north", top=True))
    s(u, 17, 57, "trim")
    s(u, 18, 57, slab("trim"))
    if u % 2:
        b(u, 14, 57, u, 16, 57, "trim_wall")
    else:
        s(u, 14, 57, "trim")
        s(u, 15, 57, "trim_wall")
        s(u, 16, 57, slab("trim"))
    b(u, 14, 56, u, 16, 56, "accent")

# Portal of each tower
b(8, 1, 57, 12, 9, 57, "trim")
b(8, 1, 58, 8, 7, 58, "trim_wall"), b(12, 1, 58, 12, 7, 58, "trim_wall")
s(8, 1, 58, "foundation"), s(12, 1, 58, "foundation")
arch(plane_z(57), 9, 11, 1, 5, low="east", high="west")
arch(plane_z(56), 9, 11, 1, 5, low="east", high="west")
b(9, 4, 56, 11, 8, 56, lambda x, y, z: pane("light_blue") if d.get(x, y, z) is None else None)
for i, y in enumerate((8, 9, 10, 11)):                             # Its gable
    for u in (8 + i - 1, 12 - i + 1):
        if u == 10 or i == 3:
            s(10, 10, 58, "trim"), s(10, 11, 58, "trim_wall")
        else:
            s(u, y, 58, stairs("trim", "east" if u > 10 else "west"))
    b(8 + i, y, 58, 12 - i, y, 58, "trim") if i < 3 else None
d.door(21, 1, 56, "north")
for u in (9, 11):
    b(u, 1, 56, u, 3, 56, "wood")
s(10, 3, 56, "wood")
s(10, 8, 58, NIGHT), s(10, 9, 58, GOLD)
s(9, 7, 58, stairs("trim", "east", top=True)), s(11, 7, 58, stairs("trim", "west", top=True))

# Middle of the front: two layers of wall, the great portal, the rose
b(0, 1, 55, 4, EAVES, 55, INNER)
b(0, 1, 56, 4, EAVES, 56, "wall")
b(0, 1, 57, 4, 13, 58, "trim")
for z, half in ((55, 2), (56, 2), (57, 3), (58, 4)):
    for u in range(0, half + 1):
        height = 5 + round(pointed(u + 0.5, half + 1) * (0.75 if half == 4 else 1))
        cut(u, 1, z, u, height, z)
        lower = 5 + round(pointed(u + 1.5, half + 1) * (0.75 if half == 4 else 1)) if u < half else 5
        if lower < height:
            s(u, height, z, stairs("trim" if half > 2 else RIB, "west", top=True))
for u in range(0, 3):                                              # Tympanum: a sun rising from the river
    for y in range(4, 11):
        if d.get(31 - u, y, 56) is None:
            r = math.hypot(u + 0.5, y - 5.5)
            s(u, y, 56, "prismarine_bricks" if y == 5 else "trim" if y == 4 else "waxed_cut_copper" if r < 1.7 else GOLD if r < 2.6 or u == 0 else "light_blue_terracotta")
        if d.get(31 - u, y, 55) is None:
            s(u, y, 55, INNER)
for u in (1, 2):
    d.door(31 - u, 1, 56, "north", hinge="left" if u == 2 else "right", open=u == 1)
    s(u, 3, 56, "glass_pane")
b(0, 1, 56, 0, 3, 56, "iron_bars")
for i in range(0, 5):                                              # The gable over the great portal
    y = 14 + i
    s(4 - i, y, 58, stairs("trim", "east"))
    for u in range(0, 4 - i):
        s(u, y, 58, "trim")
for y in (15, 16):
    s(0, y, 58, NIGHT if y == 15 else GOLD)
s(1, 15, 58, NIGHT)
b(5, 13, 57, 5, 13, 58, "trim")


def rose_front(i, j, out, block):
    if i < 0:
        plane_z(55 + out)(-1 - i, 24 + j, block)


b(0, 18, 57, 4, 18, 57, slab("trim"))
rose(rose_front, 0, 5)
for u in range(0, 5):                                              # Arcade over the rose, then the gable
    b(u, 29, 57, u, 29, 57, slab("trim", top=True))
    for y in (30, 31, 32):
        s(u, y, 57, "trim_wall" if u % 2 == 0 else None)
    b(u, 30, 56, u, 32, 56, "accent")
    s(u, 33, 57, "trim")
    s(u, 34, 57, "trim_slab[type=bottom]")
    top = roof_height(u, 56)
    b(u, EAVES, 56, u, top - 1, 56, "wall")
    s(u, top + 1, 56, stairs("trim", "east")), s(u, top, 56, "trim")
for y in range(37, 44):
    for u in range(0, 2):
        if math.hypot(u + 0.5, y - 40) < 2.2:
            s(u, y, 56, pane("yellow"))
b(0, 50, 56, 0, 51, 56, "trim_wall")

# ---- Inside the towers: a stair round the walls, a grating in the middle for the ropes

def climb(x0, z0, y, start, rises, material="wood"):
    """Stairs two blocks wide round the inside of a square room of 9 x 9 from x0, z0, clockwise seen from above. `start`:
    the wall of the first flight; rises: the height of every flight, at most five, with a landing in every corner."""
    order = ["west", "north", "east", "south"]
    at = order.index(start)
    for n, rise in enumerate(rises):
        wall = order[at % 4]
        x, z, facing = {"west": (x0, z0 + 6, "north"), "north": (x0 + 2, z0, "east"), "east": (x0 + 8, z0 + 2, "south"), "south": (x0 + 6, z0 + 8, "west")}[wall]
        if n:
            lx, lz = {"west": (x0, z0 + 7), "north": (x0, z0), "east": (x0 + 7, z0), "south": (x0 + 7, z0 + 7)}[wall]
            d.clear(lx, y, lz, lx + 1, y + 3, lz + 1)
            d.box(lx, y - 1, lz, lx + 1, y - 1, lz + 1, "floor")
        d.flight(x, y, z, facing, rise, 2, material, under=None)
        dx, dz = SIDES[facing]
        wx, wz = {"north": (1, 0), "east": (0, 1), "south": (-1, 0), "west": (0, -1)}[facing]
        for i in range(rise):
            for w in (0, 1):
                if i:
                    d.set(x + dx * i + wx * w, y + i - 1, z + dz * i + wz * w, stairs(material, opposite(facing), top=True))
        y += rise
        at += 1
    return y


WX, WZ = 17, 47                                                    # The inside of the west tower: x 17-25, z 47-55


def storey(x0, level, block="floor"):
    d.box(x0, level, WZ, x0 + 8, level, WZ + 8, block)
    d.box(x0 + 3, level, WZ + 3, x0 + 5, level, WZ + 5, "waxed_copper_grate")   # One looks down through these, all the way


for level in (12, 24, 34):
    storey(WX, level)
climb(WX, WZ, 1, "west", (5, 5, 2))
climb(WX, WZ, 13, "south", (5, 5, 2))
climb(WX, WZ, 25, "east", (5, 5))
arch(plane_u(5), 49, 53, 1, 6, low="north", high="south", corner=RIB)    # From the nave
for level, z in ((12, 50), (12, 51), (34, 49), (34, 50)):
    cut(4, level + 1, z, 5, level + 3, z)
cut(11, 13, 46, 11, 15, 46)                                        # To the gallery

# ---- The organ gallery over the entrance
b(0, 11, 46, 4, 12, 54, RIB)
for z in range(46, 55):
    for u in range(0, 5):
        across = pointed((u + 0.5) * 0.8, 4) * 0.7
        if across > 4 and z not in (46, 50, 54):
            s(u, 11, z, None)
            d.blocks.pop((31 - u, 11, z), None)
        if across < 3.6:
            b(u, 7 + round(across), z, u, 10, z, RIB if z in (46, 50, 54) else INNER)
b(0, 12, 45, 2, 12, 45, RIB), b(0, 11, 45, 2, 11, 45, stairs(RIB, "south", top=True))
b(3, 13, 46, 4, 13, 46, "polished_calcite_wall"), b(0, 13, 45, 2, 13, 45, "polished_calcite_wall")

# ------------------------------------------------------------------------------------------------ The other half

d.mirror()
WARM = {"blue": "red", "light_blue": "orange", "cyan": "yellow", "purple": "magenta"}
for (x, y, z), block in list(d.blocks.items()):                    # Evening in the west, morning in the east
    if x > 31 and block.endswith("_stained_glass_pane") and 18 <= z < 54:
        colour = block[:-len("_stained_glass_pane")]
        d.blocks[x, y, z] = pane(WARM.get(colour, colour))

# ---- The finished tower
CX, CZ = 21, 51


def west_faces(body, sides=("south", "west", "north", "east")):
    tower_faces(0, 0, body, sides)


for y in range(45, 69):
    d.walls(16, y, 46, 26, y, 56, "wall")
ALL = ("south", "west", "north", "east")
arcs = lambda put, side, ends: twin(put, side, ends, 37, 44, clear_glass)
west_faces(arcs, OUTER + ("north",))
corner_piers(45, 50)
west_faces(lambda put, side, ends: [put(0, y, 1, "trim") for y in range(45, 50)], OUTER + ("north",))
string(49, ledge, 1, ALL, 3), string(50, "trim", 1, ALL, 5)
corner_piers(51, 66)
west_faces(lambda put, side, ends: twin(put, side, ends, 53, 61, None))
west_faces(lambda put, side, ends: [put(a, 53, 0, "trim_wall") for a in (-3, -2, -1, 1, 2, 3)])
west_faces(lambda put, side, ends: [put(0, y, 1, "trim") for y in range(51, 67)])
west_faces(lambda put, side, ends: [put(a, y, 1, "trim") for a in range(-3, 4) for y in (65, 66) if a])
storey(WX, 50), storey(WX, 68)
climb(WX, WZ, 35, "west", (5, 5, 5, 1))
climb(WX, WZ, 51, "west", (5, 5, 5, 3))
# The gallery at the foot of the spire
for x in range(CX - 7, CX + 8):
    for z in range(CZ - 7, CZ + 8):
        far = max(abs(x - CX), abs(z - CZ))
        side = "south" if z - CZ == far else "north" if CZ - z == far else "east" if x - CX == far else "west"
        if far == 7:
            d.set(x, 67, z, stairs("trim", opposite(side), top=True))
            d.set(x, 68, z, "trim")
            d.set(x, 69, z, "trim_wall")
        elif far >= 5:
            if far == 6:
                d.set(x, 66, z, stairs("trim", opposite(side), top=True)) if d.get(x, 66, z) is None else None
                d.set(x, 67, z, "trim")
            d.set(x, 68, z, "paving")

BASE, APEX, WIDE = 69, 106, 5.6


def spire(y):
    return WIDE * (APEX - y) / (APEX - BASE)


for y in range(BASE, APEX + 1):
    reach = max(spire(y), 0.5)
    for x in range(CX - 6, CX + 7):
        for z in range(CZ - 6, CZ + 7):
            dx, dz = x - CX, z - CZ
            o = octagon(dx, dz)
            if o <= reach and (o > reach - 1.05 or reach < 2.2):
                face = 0 in (dx, dz) or abs(dx) == abs(dz)         # The middle of each of the eight sides is open work
                if not (face and (y - BASE) % 4 in (1, 2) and reach > 2.2):
                    d.set(x, y, z, "trim")
    if (y - BASE) % 4 == 3 and 1 < reach < 5:                      # Crockets
        n = math.floor(reach) + 1
        for side, (ax, az) in SIDES.items():
            if d.get(CX + ax * (n - 1), y, CZ + az * (n - 1)):
                d.set(CX + ax * n, y, CZ + az * n, stairs("trim", opposite(side)))
d.box(CX, APEX + 1, CZ, CX, APEX + 2, CZ, "lightning_rod[facing=up]")
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = CX + 6 * sx, CZ + 6 * sz
        d.box(x, 69, z, x, 75, z, "accent")
        d.set(x, 76, z, "trim")
        for side, (ax, az) in SIDES.items():
            d.set(x + ax, 75, z + az, stairs("trim", opposite(side)))
            d.set(x + ax, 74, z + az, stairs("trim", opposite(side), top=True))
        d.box(x, 77, z, x, 79, z, "trim_wall")
        d.set(x, 80, z, "lightning_rod[facing=up]")
        d.line(x - sx, 73, z - sz, x - sx * 2, 75, z - sz * 2, "trim")

# The stair inside the spire, to the crow's nest
NEST = 86
steps = [(1, 1, "west"), (0, 1, "west"), (-1, 1, "north"), (-1, 0, "north"), (-1, -1, "east"), (0, -1, "east"), (1, -1, "south"), (1, 0, "south")]
d.box(CX, 69, CZ, CX, NEST, CZ, "wood_log")
d.box(CX - 1, 68, CZ - 1, CX + 1, 68, CZ + 1, "floor")
for i in range(NEST - 68):
    dx, dz, facing = steps[i % 8]
    d.set(CX + dx, 69 + i, CZ + dz, stairs("wood", facing))
last = (NEST - 68 - 1) % 8
for x in range(CX - 5, CX + 6):
    for z in range(CZ - 5, CZ + 6):
        o = octagon(x - CX, z - CZ)
        if 1.9 < o <= 4.3:
            d.set(x, NEST, z, "trim")
            if o > 3.4:
                d.set(x, NEST - 1, z, stairs("trim", "south" if z - CZ < -abs(x - CX) else "north" if z - CZ > abs(x - CX) else "east" if x < CX else "west", top=True))
                d.set(x, NEST + 1, z, "trim_wall")
for side, (dx, dz) in SIDES.items():
    for n in (2, 3):
        d.clear(CX + dx * n, NEST + 1, CZ + dz * n, CX + dx * n, NEST + 2, CZ + dz * n)

# ---- The tower that was never finished: walls that stop, scaffolding, and the crane that has stood there ever since
EX, EZ = 42, 51
rough = {}
for x in range(35, 50):
    for z in range(44, 60):
        near = min(abs(x - 37) + abs(z - 46), 14)                  # Highest in the north-west corner
        rough[x, z] = 51 - near // 3 + d.random.randrange(-1, 2)
for x in range(35, 50):
    for z in range(44, 60):
        wall = x in (37, 47) and 46 <= z <= 56 or z in (46, 56) and 37 <= x <= 47
        for y in range(44, 53):
            if wall and 44 <= y <= rough[x, z]:
                if d.get(x, y, z) is None and y > 44 and (abs(x - EX) in (0, 4, 5) and abs(z - EZ) == 5 or abs(z - EZ) in (0, 4, 5) and abs(x - EX) == 5):
                    d.set(x, y, z, "wall")
            elif y > max(44, rough[x, z]):
                d.blocks.pop((x, y, z), None)
for x in range(38, 47):
    for z in range(47, 56):
        if (x * 5 + z * 3) % 11 or 40 <= x <= 45:
            d.set(x, 44, z, "wood")
climb(38, WZ, 35, "west", (5, 5))
d.box(39, 45, 49, 43, 45, 49, lambda x, y, z: "wood_fence" if d.get(x, 45, z) is None else None)
for x, z in ((49, 47), (49, 51), (49, 55), (38, 59), (42, 59), (46, 59)):   # Scaffold poles and their boards
    d.box(x, 34, z, x, 50, z, "wood_fence")
for y in (38, 43, 48):
    d.box(48, y, 47, 49, y, 55, lambda x, y, z: None if d.get(x, y, z) and x == 48 else "wood_slab[type=top]" if x == 48 else log("wood_beam", "z"))
    d.box(38, y, 58, 46, y, 59, lambda x, y, z: None if d.get(x, y, z) and z == 58 else "wood_slab[type=top]" if z == 58 else log("wood_beam", "x"))
d.box(48, 34, 47, 49, 34, 55, "wood_slab[type=top]"), d.box(38, 34, 58, 46, 34, 59, "wood_slab[type=top]")
# The crane: a mast, a treadwheel a man walks in, and a jib out over the forecourt
MX, MZ = 43, 52
d.box(MX, 45, MZ, MX, 64, MZ, log("wood_beam"))
for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
    d.line(MX + dx, 45, MZ + dz, MX, 49, MZ, "wood_log")
for z in range(47, 56):
    for y in range(45, 54):
        r = math.hypot(z - 51, y - 49)
        if 3.4 < r <= 4.4:
            d.box(40, y, z, 41, y, z, "wood")
        elif r < 0.5:
            d.box(39, y, z, 43, y, z, log("wood_log", "x"))
        elif r <= 3.4 and (z == 51 or y == 49):
            d.set(41, y, z, "wood_fence")
for i in range(0, 11):                                             # Jib
    d.set(MX, 58 + i, MZ - 1 + i, log("wood_beam", "z"))
    d.set(MX, 57 + i, MZ - 1 + i, stairs("wood", "north", top=True)) if i else None
d.line(MX, 64, MZ, MX, 68, 62, "iron_chain[axis=z]")
d.line(MX, 58, MZ - 1, MX, 55, MZ - 6, log("wood_beam", "z"))
d.box(MX, 53, MZ - 6, MX, 55, MZ - 6, "cobblestone")               # Counterweight
d.set(MX, 68, 62, "wood"), d.box(MX, 42, 62, MX, 67, 62, "iron_chain[axis=y]")
d.set(MX, 41, 62, "trim_wall"), d.set(MX, 40, 62, "trim")          # The finial that was on its way up
for side, (dx, dz) in SIDES.items():
    d.set(MX + dx, 40, 62 + dz, stairs("trim", opposite(side)))
    d.set(MX + dx, 39, 62 + dz, stairs("trim", opposite(side), top=True))
d.set(MX, 39, 62, "trim"), d.set(MX, 38, 62, "trim_wall")
for i in range(3):                                                 # A little roof on the mast
    d.box(MX - 2 + i, 64 + i, MZ - 2 + i, MX + 2 - i, 64 + i, MZ + 2 - i, lambda x, y, z, i=i: None if (abs(x - MX), abs(z - MZ)) != (0, 0) and max(abs(x - MX), abs(z - MZ)) < 2 - i else
          "wood" if i == 2 else stairs("wood", "south" if z == MZ - 2 + i else "north" if z == MZ + 2 - i else "east" if x < MX else "west"))
for x, z in ((38, 47), (39, 47), (38, 48)):                        # Cut stones waiting
    d.set(x, 45, z, "trim" if x == 38 else "accent")
d.set(38, 46, 47, "accent")

# ------------------------------------------------------------------------------------------------ The lantern

ALONG = {}
for x in range(24, 40):
    for z in range(16, 32):
        dx, dz = abs(x - 31.5), abs(z - MID)
        o = octagon(dx, dz)
        if o > 6:
            continue
        for y in range(33, 64):
            d.blocks.pop((x, y, z), None)
        if o > 5 or max(dx, dz) > 5:
            corner = sorted((dx, dz)) == [2.5, 5.5]
            diagonal = sorted((dx, dz)) in ([3.5, 4.5], [4.5, 4.5])
            for y in range(33, 62):
                glazed = 52 <= y <= (59 if min(dx, dz) < 1 else 58) and not corner or diagonal and 42 <= y <= 47
                block = "accent" if corner or y in (50, 60, 61) else "trim" if y in (51, 49) else "wall" if y > 38 else INNER
                if glazed:
                    block = pane("yellow" if y in (55, 56) else "orange" if y in (52, 59) else "white")
                if 35 <= y <= 38 and min(dx, dz) < 2:
                    block = stairs(RIB, "west" if x < 32 else "east", top=True) if y == 38 and min(dx, dz) > 1 and dz > 5 else stairs(RIB, "north" if z < 24 else "south", top=True) if y == 38 and min(dx, dz) > 1 else None
                if block:
                    d.set(x, y, z, block)
        elif o > 3:
            d.set(x, EAVES, z, RIB), d.set(x, EAVES - 1, z, RIB)
            d.set(x, 50, z, "wood")
            if o <= 3.9:
                d.set(x, EAVES + 1, z, "wood_fence"), d.set(x, 51, z, "wood_fence")
            else:
                ALONG[dx, dz] = True
# Half a step at a time, once round the inside, up to the gallery under the glass
walk = [(4.5, a - 2.5) for a in range(6)] + [(3.5, 2.5), (3.5, 3.5), (2.5, 3.5)] + [(2.5 - a, 4.5) for a in range(6)] + [(-2.5, 3.5), (-3.5, 3.5), (-3.5, 2.5)]
walk += [(-x, -z) for x, z in walk]
walk = walk[4:] + walk[:4]
for i in range(32):
    dx, dz = walk[i]
    x, z = int(31.5 + dx), int(MID + dz)
    y = EAVES + 1 + i // 2
    for up in range(1, 5):
        if y + up in (50, 51) and y + up > y:
            d.blocks.pop((x, y + up, z), None)
    d.set(x, y, z, slab("wood", top=i % 2 == 1))
for x in range(23, 41):                                            # Cornice and cap
    for z in range(15, 33):
        dx, dz = x - 31.5, z - MID
        o = octagon(dx, dz)
        if 6 < o <= 7:
            side = "south" if dz < -abs(dx) else "north" if dz > abs(dx) else "east" if dx < 0 else "west"
            d.set(x, 61, z, stairs("trim", side, top=True))
            d.set(x, 50, z, slab("trim", top=True)) if d.get(x, 50, z) is None and o <= 6.6 else None
        for y in range(62, 79):
            reach = max(0.8, 6.7 * (79 - y) / 17)
            if o <= reach and (o > reach - 1.3 or y > 75):
                d.set(x, y, z, "roof" if y > 62 else "trim")
d.box(31, 79, 23, 32, 80, 24, "trim"), d.box(31, 81, 23, 32, 81, 24, "trim_slab[type=bottom]")
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = int(31.5 + 4.5 * sx), int(MID + 4.5 * sz)
        d.box(x, 40, z, x, 61, z, "accent")
        d.box(x, 62, z, x, 64, z, "trim_wall"), d.set(x, 65, z, "lightning_rod[facing=up]")
# The sun: lamps in a copper cage. A pull on one of its levers and it burns again
for x in range(30, 34):
    for y in range(53, 57):
        for z in range(22, 26):
            edges = (x in (30, 33)) + (y in (53, 56)) + (z in (22, 25))
            if edges < 2:
                d.set(x, y, z, LAMP)
            elif edges == 2:
                d.set(x, y, z, "waxed_copper_grate")
for x, z, side in ((29, 23, "west"), (34, 24, "east"), (31, 26, "south"), (32, 21, "north")):
    d.set(x, 54, z, f"lever[face=wall,facing={side},powered=false]")
d.box(31, 57, 23, 32, 78, 24, lambda x, y, z: "iron_chain[axis=y]" if (x, z) in ((31, 23), (32, 24)) else None)
d.box(31, 52, 23, 32, 52, 24, "waxed_lightning_rod[facing=down]")

# ------------------------------------------------------------------------------------------------ Inside the church

def seat(x, y, z, facing, material="wood"):
    """`facing` is where the sitter looks."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def candles(x, y, z, colour="", n=None):
    n = n or 1 + (x * 7 + z * 11 + y) % 4
    d.set(x, y, z, f"{colour + '_' if colour else ''}candle[candles={n},lit=false]")


def lectern(x, y, z, facing, book=True):
    d.set(x, y, z, f"lectern[facing={facing},has_book={str(book).lower()}]")


# The river: from the shell on the choir down its steps, through the church and out under the great door
for z in range(21, 59):
    d.box(31, 0, z, 32, 0, z, "water")
for z in (23, 25, 34, 37, 41, 44, 48, 52):                         # What grows in it still gives a little light
    x = 31 + z % 2
    d.set(x, 0, z, f"sea_pickle[pickles={2 + z % 3},waterlogged=true]")
for z in (30, 40, 46):                                             # Bridges
    d.box(31, 0, z, 32, 0, z, "polished_calcite_slab[type=top,waterlogged=true]")
for z in range(29, 57):
    for x in (30, 33):
        d.set(x, 0, z, NIGHT if z % 5 else GOLD)
for x in list(range(20, 25)) + list(range(39, 44)):                # Tiles in the aisles
    for z in range(29, 46):
        if (x + z) % 2 == 0:
            d.set(x, 0, z, "polished_andesite")
for u in range(5, 22):                                             # and in the transept
    for z in range(20, 28):
        for x in (31 - u, 32 + u):
            if z in (20, 27) or u == 21:
                d.set(x, 0, z, NIGHT)
            elif (x + z) % 2 == 0:
                d.set(x, 0, z, "polished_andesite")
for x in range(26, 38):                                            # Under the lantern: a sun and its rays
    for z in range(19, 29):
        dx, dz = x - 31.5, z - MID
        r, angle = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 45
        if x in (31, 32):
            continue
        if r <= 5.6:
            d.set(x, 0, z, GOLD if r < 2.4 else NIGHT if r > 4.7 else "waxed_cut_copper" if min(angle, 45 - angle) < 12 else RIB)

# Choir: two steps up, over the crypt
for z in range(11, 19):
    for u in range(0, 6):
        if polar(u, min(z, 17))[0] < 5.2 or z == 18 and u < 5:
            for x in (31 - u, 32 + u):
                d.set(x, 1, z, RIB), d.set(x, 2, z, RIB if u != 1 else GOLD)
for u in range(0, 5):
    for x in (31 - u, 32 + u):
        d.set(x, 2, 19, stairs(RIB, "north")), d.set(x, 1, 19, RIB)
        d.set(x, 1, 20, stairs(RIB, "north"))
for x in (30, 33):                                                 # Curbs of the cascade
    d.box(x, 1, 19, x, 2, 20, RIB)
    d.box(x, 1, 21, x, 1, 21, RIB)
    candles(x, 3, 20), candles(x, 2, 21)
d.box(31, 1, 14, 32, 1, 20, RIB)
d.box(31, 2, 15, 32, 2, 19, "water")
d.box(31, 1, 20, 32, 2, 20, "water[level=8]")
d.box(31, 0, 20, 32, 0, 20, "water")
for u in range(3, 6):                                              # Screen between the choir and the ambulatory
    for z in range(11, 18):
        r = polar(u, z)[0]
        if 5 <= r < 6.2:
            for x in (31 - u, 32 + u):
                if d.get(x, 3, z) is None and d.get(x, 5, z) is None:
                    d.set(x, 1, z, RIB), d.set(x, 2, z, RIB), d.set(x, 3, z, "waxed_copper_bars")
for u in range(0, 3):
    for z in range(11, 13):
        if 5 <= polar(u, z)[0] < 6.2:
            for x in (31 - u, 32 + u):
                if d.get(x, 5, z) is None:
                    d.set(x, 1, z, RIB), d.set(x, 2, z, RIB), d.set(x, 3, z, "waxed_copper_bars")
# The shell where the river begins, and the sun of the choir above it
d.box(30, 3, 13, 33, 3, 13, "prismarine_bricks"), d.box(31, 3, 14, 32, 3, 14, "water")
for x, side in ((30, "west"), (33, "east")):
    d.set(x, 3, 14, stairs("prismarine_brick", side, top=True)), d.set(x, 2, 14, "prismarine_bricks")
d.box(31, 2, 14, 32, 2, 14, "prismarine_bricks"), d.box(31, 4, 13, 32, 5, 13, "water[level=8]")
d.set(31, 6, 13, "prismarine_bricks"), d.set(32, 6, 13, "prismarine_bricks")
d.set(30, 4, 13, "prismarine_bricks"), d.set(33, 4, 13, "prismarine_bricks"), d.box(30, 5, 13, 33, 5, 13, lambda x, y, z: "prismarine_slab" if x in (30, 33) else None)
d.box(31, 3, 12, 32, 6, 12, "prismarine_bricks")
for x in range(26, 38):
    for y in range(8, 21):
        dx, dy = x - 31.5, y - 13.5
        r, angle = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 45
        off = min(angle, 45 - angle)
        if r < 1:
            d.set(x, y, 13, "gold_block")
        elif r < 1.7:
            d.set(x, y, 13, GOLD)
        elif r < 3:
            d.set(x, y, 13, "waxed_cut_copper" if r < 2.4 else GOLD)
        elif min(abs(dx), abs(dy)) < 1 and 3.8 < r < 6 or abs(dx) == abs(dy) and r < 5.2:
            d.set(x, y, 13, GOLD if r < 5.5 else "waxed_copper_grate")
d.box(31, 7, 13, 32, 7, 13, GOLD)
d.box(31, 20, 13, 32, 32, 13, lambda x, y, z: "iron_chain[axis=y]" if d.get(x, y, z) is None else None)
for x, side in ((27, "east"), (28, "east"), (35, "west"), (36, "west")):   # Choir stalls
    for z in (15, 16, 17):
        if x in (27, 36):
            seat(x, 3, z, side, "dark_oak")

# Pews, and the wheels of candles over them
for z in (32, 33, 36, 38, 39, 42, 43):
    for x in (27, 28, 29, 34, 35, 36):
        if (x, z) not in ((34, 33), (35, 33), (36, 33), (27, 43), (36, 42), (35, 42)):
            seat(x, 1, z, "north", "dark_oak")
for x, z in ((34, 43), (35, 44)):                                  # One lies askew, a rug beside it
    seat(x, 1, z, "west", "dark_oak")
for z in (33, 38, 43):
    for x in range(29, 35):
        for dz in range(-2, 4):
            r = math.hypot(x - 31.5, dz - 0.5)
            if 2 < r < 3:
                d.set(x, 19, z + dz, "waxed_copper_bars")
                candles(x, 20, z + dz, "yellow" if (x + dz) % 2 else "", 3)
            elif r < 2 and (r < 1 or abs(x - 31.5) > 1):
                d.set(x, 19, z + dz, "waxed_copper_bars")
    for x, dz in ((31, 0), (32, 1)):
        d.box(x, 20, z + dz, x, 31, z + dz, "iron_chain[axis=y]")
# The pulpit, wound round a pier: a lighthouse for words
d.box(28, 1, 34, 28, 3, 34, "dark_oak_log"), d.box(27, 3, 33, 29, 3, 35, "dark_oak_planks"), d.box(28, 4, 34, 28, 4, 34, "air")
d.clear(28, 4, 34, 28, 4, 34)
for x, z in ((29, 33), (29, 34), (29, 35), (28, 33), (27, 33)):
    d.set(x, 4, z, "dark_oak_fence")
lectern(29, 4, 34, "west")
for i, z in enumerate((38, 37, 36)):
    d.set(28, 1 + i, z, stairs("dark_oak", "north"))
    if i:
        d.set(28, i, z, "dark_oak_planks")
    d.blocks.pop((27, 1, z), None) if z == 36 else None
d.box(27, 8, 33, 29, 8, 35, "dark_oak_slab[type=bottom]"), d.set(28, 9, 34, GOLD), d.set(27, 8, 35, RIB), d.set(27, 9, 35, "dark_oak_planks")
d.box(28, 5, 36, 28, 7, 38, "air"), d.clear(28, 5, 36, 28, 7, 38), d.clear(28, 4, 37, 28, 4, 38)

# ---- The great clock under the western rose. It shows the hours, the moon, and the river's tide
for z in range(19, 29):
    dz = z - MID
    d.box(10, 1, z, 10, 16, z, "dark_oak_planks" if abs(dz) < 4 else "stripped_dark_oak_log")
    top = 17 + max(0, 3 - int(abs(dz)))
    d.box(10, 17, z, 10, top, z, "dark_oak_planks"), d.set(10, top + 1, z, stairs("dark_oak", "south" if dz < 0 else "north"))
    d.set(11, 5, z, "dark_oak_slab[type=top]"), d.set(11, 16, z, "dark_oak_slab[type=bottom]")
    d.set(11, 1, z, "dark_oak_planks"), d.set(11, 2, z, None if abs(dz) < 4 else "dark_oak_fence")
for side_x, x, out in ((1, 10, "in"), (-1, 7, "out")):             # A dial inside and another in the street
    for z in range(19, 29):
        for y in range(5, 17):
            dz, dy = z - MID, y - 10.5
            r = math.hypot(dz, dy)
            if r > 5:
                continue
            hour = round(math.degrees(math.atan2(dy, dz)) / 30)
            mark = math.hypot(dz - 4.2 * math.cos(math.radians(hour * 30)), dy - 4.2 * math.sin(math.radians(hour * 30))) < 0.62
            block = "waxed_cut_copper" if r > 4.75 else (GOLD if mark else NIGHT) if r > 3.55 else "waxed_cut_copper" if r > 2.9 else ("light_blue_concrete" if dy > 0 else "black_concrete") if r > 1 else GOLD
            d.set(x, y, z, block)
    for i in range(1, 5):                                          # Seven minutes past ten, for good
        d.set(x + side_x, 10 + i, 23 - i, "dark_oak_fence") if i < 4 else None
        d.set(x + side_x, 10 + (i + 1) // 3, 24 + i, "dark_oak_fence") if i < 3 else None
    d.set(x + side_x, 10, 23, "waxed_copper_block"), d.set(x + side_x, 10, 24, "waxed_copper_block")
    d.set(x + side_x, 11, 23, "waxed_copper_block"), d.set(x + side_x, 11, 24, "waxed_copper_block")
for y in (5, 16):                                                  # Frame of the outer dial
    d.box(7, y, 20, 7, y, 27, "trim")
d.box(6, 17, 20, 6, 17, 27, slab("trim")), d.box(7, 17, 19, 7, 17, 28, "trim")
for z in (19, 28):
    d.box(7, 4, z, 7, 16, z, "trim")
d.box(7, 4, 20, 7, 4, 27, stairs("trim", "east", top=True))
d.box(7, 1, 20, 7, 3, 27, lambda x, y, z: "accent" if z in (20, 23, 24, 27) else None)
for n, z in enumerate((20, 21, 22, 23, 24, 25, 26, 27)):           # The parade of the hours stands below the dial
    d.set(11, 2, z, "dark_oak_slab[type=bottom]")
    d.set(11, 3, z, ("lightning_rod[facing=up]", "iron_bars", "decorated_pot", "polished_calcite_wall", "polished_calcite_wall", "decorated_pot", "iron_bars", "lightning_rod[facing=up]")[n])

# ---- The eastern door
d.clear(53, 1, 22, 54, 5, 25)
for x in (53, 54, 55):
    for z in (21, 26):
        d.box(x, 1, z, x, 6, z, "trim")
d.box(55, 6, 21, 55, 6, 26, "trim"), d.box(53, 5, 22, 54, 5, 25, "trim"), d.box(56, 6, 21, 56, 6, 26, slab("trim"))
for i in range(3):
    d.set(55, 7 + i, 21 + i, stairs("trim", "south")), d.set(55, 7 + i, 26 - i, stairs("trim", "north"))
    d.box(55, 7 + i, 22 + i, 55, 7 + i, 25 - i, "trim")
d.box(54, 3, 22, 54, 4, 25, "glass_pane")
for z, hinge in ((22, "left"), (23, "right"), (24, "left"), (25, "right")):
    d.door(54, 1, z, "west", hinge=hinge, open=z in (23, 24))

# ---- Chapels along the nave. West: the river, the ferrymen, a tomb. East: where people slept
d.box(16, 1, 32, 16, 1, 33, "prismarine_bricks"), d.box(17, 1, 32, 17, 1, 33, "prismarine_brick_stairs[facing=west,half=bottom]")
d.set(16, 2, 32, "water_cauldron[level=3]"), d.set(16, 2, 33, "water_cauldron[level=2]")
candles(16, 1, 31, "light_blue"), candles(16, 1, 34, "blue"), d.set(18, 1, 31, "dark_oak_stairs[facing=north,half=bottom]")
for x in range(16, 19):                                            # A ship, hung up in thanks for a safe return
    d.set(x, 6, 37, "dark_oak_slab[type=top]"), d.set(x, 6, 38, "dark_oak_slab[type=top]")
d.box(17, 7, 37, 17, 8, 37, "dark_oak_fence"), d.set(18, 7, 37, "white_wool"), d.set(16, 7, 37, "white_wool")
d.box(16, 1, 37, 16, 1, 38, "dark_oak_planks"), candles(16, 2, 37, "white"), candles(16, 2, 38, "blue")
d.set(18, 1, 36, "barrel[facing=up]"), d.set(18, 2, 36, "decorated_pot")
d.box(16, 1, 42, 17, 1, 43, "smooth_quartz"), d.box(16, 2, 42, 16, 2, 43, "smooth_quartz_slab[type=bottom]"), d.set(17, 2, 42, "smooth_quartz_slab[type=bottom]"), d.set(17, 2, 43, "smooth_quartz_slab[type=bottom]")
candles(18, 1, 41, "", 4), candles(16, 1, 41, "", 2), d.set(18, 1, 44, "potted_white_tulip"), d.set(16, 1, 44, "potted_red_tulip")
colours = ("red", "yellow", "light_gray", "green", "brown", "orange")
for n, (x, z, side) in enumerate(((46, 32, "east"), (46, 34, "east"), (46, 37, "east"), (46, 39, "east"), (43, 41, "south"), (41, 41, "south"))):
    d.bed(x, 1, z, side, colours[n])
d.set(45, 1, 31, "barrel[facing=up]"), candles(45, 2, 31), d.set(47, 1, 33, "dark_oak_slab[type=bottom]"), d.set(47, 1, 36, "white_wool"), d.set(45, 1, 38, "brown_carpet"), d.set(46, 1, 38, "brown_carpet")
d.box(45, 1, 43, 47, 1, 43, "dark_oak_planks"), d.set(46, 2, 43, "cauldron"), d.set(47, 2, 43, "decorated_pot"), d.set(45, 2, 43, "cake[bites=5]")
d.box(47, 1, 44, 47, 2, 44, "barrel[facing=up]"), d.set(47, 1, 42, "campfire[lit=false,facing=north]")
d.loot(45, 1, 44, "home", "west")
d.box(39, 1, 31, 39, 1, 31, "white_carpet"), d.box(43, 1, 36, 43, 1, 36, "light_gray_carpet")

# Tower rooms on the ground: the ropes in the west, the masons' drawing floor in the east
for x, z in ((20, 50), (22, 50), (21, 52)):
    top = {(20, 50): 55, (22, 50): 56, (21, 52): 54}[x, z]
    d.box(x, 2, z, x, top + 2, z, lambda x, y, z: "iron_chain[axis=y]" if d.get(x, y, z) in (None, "waxed_copper_grate") else None)
seat(23, 1, 47, "south", "dark_oak"), d.set(17, 1, 55, "barrel[facing=up]"), d.set(18, 1, 55, "decorated_pot"), candles(17, 2, 55)
for x in range(40, 47):
    for z in range(48, 55):
        d.set(x, 0, z, "smooth_quartz")
        if (x, z) in ((41, 53), (41, 52), (41, 51), (42, 50), (43, 49), (44, 50), (45, 51), (45, 52), (45, 53), (43, 51), (43, 52), (42, 53), (44, 53)):
            d.set(x, 0, z, "gray_concrete")                        # An arch at full size, cut into the plaster
d.set(38, 1, 55, "stonecutter[facing=north]"), d.set(39, 1, 55, "barrel[facing=up]")
d.loot(40, 1, 55, "tools", "north")

# ---- The organ. Its pipes stand clear of the rose
for x in range(27, 37):
    a = abs(x - 31.5)
    d.box(x, 13, 53, x, 14, 53, "dark_oak_planks")
    tall = {0.5: 16, 1.5: 17, 2.5: 18, 3.5: 25, 4.5: 28}[a]
    d.box(x, 15, 53, x, tall, 53, "quartz_pillar[axis=y]" if a > 3 else "waxed_lightning_rod[facing=up]")
    if a > 3:
        d.set(x, tall + 1, 53, "waxed_cut_copper_slab[type=bottom]")
        d.box(x, 13, 54, x, 14, 54, "dark_oak_planks"), d.box(x, 15, 54, x, 22 if a < 4 else 26, 54, "dark_oak_planks")
        d.box(x, 15, 52, x, 19 if a < 4 else 21, 52, "waxed_lightning_rod[facing=up]"), d.box(x, 13, 52, x, 14, 52, "dark_oak_planks")
d.box(30, 13, 52, 33, 13, 52, stairs("quartz", "south", top=True)), d.set(29, 13, 52, "dark_oak_planks"), d.set(34, 13, 52, "dark_oak_planks")
d.box(31, 13, 50, 32, 13, 50, "dark_oak_slab[type=bottom]"), candles(29, 14, 52), candles(34, 14, 52)
for x, z in ((28, 48), (30, 48), (33, 48), (35, 48)):
    seat(x, 13, z, "north", "dark_oak")
lectern(31, 13, 46, "south")

# ---- The gallery over the aisles: the bishops' chairs, mops, a forgotten nativity of the stars
d.loot(20, 13, 31, "books", "east"), d.set(20, 13, 32, "chiseled_bookshelf[facing=east]"), d.set(20, 13, 40, "barrel[facing=up]"), d.set(20, 13, 41, "decorated_pot")
d.set(43, 13, 31, "white_wool"), d.set(43, 13, 32, "white_wool"), d.set(43, 14, 31, "gray_wool"), d.set(43, 13, 39, "dark_oak_stairs[facing=east,half=bottom]"), d.set(43, 13, 42, "scaffolding")

# ---- Rooms in the towers
def shelf(x, y, z, facing, tall=3):
    for up in range(tall):
        d.set(x, y + up, z, f"chiseled_bookshelf[facing={facing}]" if (x + z + up) % 3 == 0 else "bookshelf")


for x in (19, 20, 21, 22):                                         # West, layer 24: the archive
    shelf(x, 25, 47, "south") if x < 21 else None
for z in (49, 50, 51):
    shelf(17, 25, z, "east")
lectern(18, 25, 53, "north"), d.loot(17, 25, 52, "books", "east"), seat(18, 25, 54, "north")
# East, layer 24: the workshop with the model of the church as it should have been
def model(x, y, z):
    """The whole cathedral in a dozen blocks, both spires on."""
    d.box(x, y, z, x + 2, y, z + 4, "smooth_quartz")
    d.box(x + 1, y + 1, z, x + 1, y + 1, z + 3, "deepslate_tile_slab[type=bottom]")
    d.set(x, y, z + 1, "smooth_quartz"), d.set(x + 2, y, z + 1, "smooth_quartz")
    for tx in (x, x + 2):
        d.box(tx, y, z + 4, tx, y + 1, z + 4, "smooth_quartz")
        d.set(tx, y + 2, z + 4, "polished_calcite_wall"), d.set(tx, y + 3, z + 4, "lightning_rod[facing=up]")
    d.set(x + 1, y + 1, z + 1, "polished_calcite_wall")
d.box(41, 24, 50, 43, 24, 52, "floor")
d.box(41, 25, 49, 43, 25, 53, "wood_slab[type=top]"), model(41, 26, 49)
d.set(46, 25, 49, "cartography_table")
d.set(46, 25, 51, "crafting_table"), d.set(46, 25, 52, "stonecutter[facing=west]"), d.loot(46, 25, 53, "tools", "west"), d.set(46, 25, 50, "barrel[facing=up]"), d.set(46, 26, 50, "wood_trapdoor[facing=west,half=bottom,open=false]")

# ---- The belfry: three great bells on a frame of oak, and small ones that still ring
for z in (49, 53):
    d.box(18, 63, z, 24, 63, z, log("wood_beam", "x"))
for x in (19, 23):
    d.box(x, 64, 48, x, 64, 54, log("wood_beam", "z"))
def bell(x, y, z, size, metal="waxed_cut_copper"):
    """Mouth at layer y, 3 or 5 wide."""
    r = size / 2
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            far = math.hypot(dx, dz)
            for up in range(0, size + 1):
                wide = (2.3 if size > 3 else 1.5) if up == 0 else (1.5 if up < size - 1 else 1.0) if size > 3 else 1.0
                hollow = up < size - 1 and far < wide - 0.6 and far < 1.2
                if far <= wide and not hollow:
                    d.set(x + dx, y + up, z + dz, metal)
    d.set(x, y, z, "polished_deepslate_wall")
    d.box(x, y + 1, z, x, y + size - 2, z, "iron_chain[axis=y]")
bell(21, 57, 51, 5)
for x, z in ((19, 49), (23, 53), (19, 53)):
    d.set(x, 62, z, "bell[attachment=ceiling,facing=north]")
# ---- The watchman lived at the foot of the spire
d.bed(18, 69, 51, "north", "cyan")
d.set(18, 69, 52, "furnace[facing=east]"), d.set(18, 70, 52, "decorated_pot")
d.loot(19, 69, 48, "home", "south"), d.set(20, 69, 48, "barrel[facing=up]"), candles(20, 70, 48)
for side, (dx, dz) in SIDES.items():                               # Four doors to the gallery
    d.clear(CX + dx * 5, 69, CZ + dz * 5, CX + dx * 5, 70, CZ + dz * 5)
d.set(CX, 71, CZ + 5, "trim")

# ---- The forest: the oak frame over the vaults, with the carpenters' things
for z in (32, 37, 42, 47, 52):
    for u in range(0, 7):
        top = roof_height(u, z)
        if top is None:
            continue
        for x in (31 - u, 32 + u):
            if u < 3:
                d.set(x, 42, z, log("wood_beam", "x")) if d.get(x, 42, z) is None else None
            for y in (top - 2, top - 3):
                if y > EAVES and d.get(x, y, z) is None:
                    d.set(x, y, z, log("wood_beam"))
    d.box(31, 43, z, 32, 47, z, log("wood_beam"))
for u in (9, 14, 19):
    for z in range(18, 30):
        top = EAVES + 2 * (7 - int(abs(z - MID) - 0.5))
        for x in (31 - u, 32 + u):
            d.set(x, 42, z, log("wood_beam", "z")) if d.get(x, 42, z) is None and abs(z - MID) < 3 else None
            for y in (top - 2, top - 3):
                if y > EAVES and d.get(x, y, z) is None:
                    d.set(x, y, z, log("wood_beam"))
            if abs(z - MID) < 1:
                d.box(x, 43, z, x, 47, z, log("wood_beam"))
d.clear(31, 31, 38, 32, 34, 38)                                    # The eye in the vault, for hauling and for looking down
for x, z in ((30, 38), (33, 38), (30, 37), (31, 37), (32, 37), (33, 37), (30, 39), (31, 39), (32, 39), (33, 39)):
    d.set(x, 35, z, "wood_fence")
for x, y, z, block in ((28, 35, 34, "crafting_table"), (27, 35, 34, "barrel[facing=up]"), (35, 35, 41, "roof"), (36, 35, 41, "roof"), (36, 36, 41, "roof"), (36, 35, 42, "roof"),
                       (35, 35, 44, log("wood_beam", "z")), (35, 35, 45, log("wood_beam", "z")), (36, 35, 44, log("wood_beam", "z")), (36, 35, 45, log("wood_beam", "z")), (35, 36, 44, log("wood_beam", "z")), (35, 36, 45, log("wood_beam", "z"))):
    d.set(x, y, z, block)
d.loot(29, 35, 34, "warehouse", "south")
for x, z in ((12, 20), (12, 26), (13, 20)):                        # Pigeons, or their nests
    d.set(x, 35, z, "hay_block[axis=y]")
d.loot(11, 35, 20, "treasure", "south")
d.bed(50, 35, 21, "east", "gray"), d.set(50, 35, 20, "barrel[facing=up]"), candles(50, 36, 20), d.loot(51, 35, 27, "home", "north"), d.set(52, 35, 23, "wood_stairs[facing=east,half=bottom]")

# ------------------------------------------------------------------------------------------------ Up onto its steps

d.blocks = {(x, y + 2, z): block for (x, y, z), block in d.blocks.items()}
standing = {(x, z) for x, y, z in d.blocks if y in (2, 3)}
for x, z in standing:
    edge = any((x + dx, z + dz) not in standing for dx, dz in SIDES.values())
    if edge or d.get(x, 2, z) is None:
        d.set(x, 2, z, "foundation" if d.get(x, 2, z) not in ("water",) else None)
    for y in (0, 1):
        if d.get(x, y, z) is None:
            d.set(x, y, z, "foundation")

# ---- The crypt: the oldest part. Under the crossing one looks up through glass into the running river
hollow = [(x, z) for x in range(27, 37) for z in range(12, 29) if z >= 18 or math.hypot(x - 31.5, APSE - z) < 5.2]
hollow += [(x, z) for x in (25, 26, 37, 38) for z in (20, 21)]
hollow += [(x, z) for x in list(range(19, 25)) + list(range(39, 45)) for z in (20, 21)]
for x, z in hollow:
    d.set(x, -4, z, "polished_deepslate" if (x + z) % 2 else "polished_andesite")
    for y in range(-3, 1):
        d.set(x, y, z, "air")
    if 27 <= x <= 36:
        d.set(x, 1, z, "light_blue_stained_glass" if x in (31, 32) and z >= 20 else RIB)
        if z <= 18:
            d.blocks.pop((x, 1, z), None), d.blocks.pop((x, 2, z), None)
        if z == 19:
            d.set(x, 2, z, RIB)
for x, z in hollow:
    for dx, dz in SIDES.values():
        if (x + dx, z + dz) not in hollow:
            for y in range(-4, 2 if z > 18 else 3):
                d.set(x + dx, y, z + dz, "foundation" if y < -2 else INNER if y != 1 else RIB)
for z in (15, 19, 23, 27):
    for x in (29, 34):
        d.set(x, -3, z, RIB), d.box(x, -2, z, x, 0 if z > 18 else 2, z, POST)
        d.set(x, 0 if z > 18 else 2, z, RIB)
        for side, (dx, dz) in SIDES.items():
            d.set(x + dx, 0 if z > 18 else 2, z + dz, stairs(RIB, opposite(side), top=True))
def crypt_stair(x, z, facing):
    d.flight(x, -3, z, facing, 6, 2, RIB, RIB)
    dx = SIDES[facing][0]
    for i in range(6):
        for row in (20, 21):
            for y in range(-3, 1):
                if d.get(x + dx * i, y, row) is None:
                    d.set(x + dx * i, y, row, "air" if y > -3 + i else RIB)
    for i in range(0, 5):
        for row in (19, 22):
            if d.get(x + dx * i, 3, row) is None:
                d.set(x + dx * i, 3, row, "polished_calcite_wall")
    d.box(x, 3, 20, x, 3, 21, "polished_calcite_wall")
crypt_stair(24, 21, "west"), crypt_stair(39, 20, "east")
def tomb(x, z, colour):
    """A stone sleeper on a chest of stone, his head to the north."""
    d.box(x, -3, z, x, -3, z + 2, "smooth_quartz")
    d.set(x, -2, z, "smooth_quartz_slab[type=bottom]"), d.set(x, -2, z + 1, "polished_calcite_slab[type=bottom]"), d.set(x, -2, z + 2, "polished_calcite_slab[type=bottom]")
    candles(x, -3, z + 3, colour)
tomb(27, 24, "white"), tomb(36, 24, "white"), tomb(36, 16, "blue")
d.box(30, -4, 15, 33, -4, 18, "prismarine_bricks"), d.box(31, -4, 16, 32, -4, 17, "water"), d.box(31, -5, 16, 32, -5, 17, "prismarine_bricks")
d.set(31, -4, 16, "sea_pickle[pickles=4,waterlogged=true]"), d.set(32, -4, 17, "sea_pickle[pickles=3,waterlogged=true]")
d.box(30, -3, 14, 33, 0, 14, "waxed_copper_bars"), d.clear(31, -3, 14, 31, -2, 14), d.set(31, -3, 14, "air"), d.set(31, -2, 14, "air")
d.loot(32, -3, 13, "treasure", "south"), d.loot(33, -3, 13, "treasure", "south"), d.set(30, -3, 13, "decorated_pot"), d.set(31, -3, 12, "gold_block"), d.set(31, -2, 12, "amethyst_cluster[facing=up]")
d.set(28, -3, 14, "chiseled_bookshelf[facing=east]"), d.set(27, -3, 17, "decorated_pot"), candles(28, -3, 28), candles(35, -3, 28)

# ---- Five chapels behind the choir: hours of the night, from the last light to the first
def chapel(px, pz, blocks):
    for (dx, y, dz), block in blocks.items():
        d.set(px + dx, 3 + y, pz + dz, block)
chapel(31, 5, {(0, 0, -2): "gold_block", (1, 0, -2): "gold_block", (0, 1, -2): "candle[candles=4,lit=false]", (1, 1, -2): "candle[candles=2,lit=false]", (-1, 0, -1): "potted_cornflower", (2, 0, -1): "potted_azure_bluet"})
chapel(23, 7, {(0, 0, -1): "purple_wool", (0, 1, -1): "amethyst_cluster[facing=up]", (-1, 0, 0): "purple_candle[candles=3,lit=false]", (1, 0, -1): "blue_candle[candles=2,lit=false]"})
chapel(40, 7, {(0, 0, -1): "hay_block[axis=y]", (0, 1, -1): "decorated_pot", (1, 0, 0): "pumpkin", (-1, 0, -1): "yellow_candle[candles=3,lit=false]"})
chapel(19, 13, {(-1, 0, 0): "obsidian", (-1, 1, 0): "white_candle[candles=1,lit=false]", (-1, 0, 1): "potted_wither_rose", (-1, 0, -1): "white_candle[candles=2,lit=false]"})
# The lights for the missing: hundreds were lit here at the end
for x in range(43, 46):
    for z in range(12, 16):
        if d.get(x, 2, z) and d.get(x, 3, z) is None and (x > 43 or z != 13):
            d.set(x, 3, z, f"{('white', 'red', 'yellow', 'white', 'orange')[(x * 3 + z * 5) % 5]}_candle[candles={1 + (x * 5 + z * 7) % 4},lit=false]")

# ------------------------------------------------------------------------------------------------ The chapter house

HX, HZ = 53.5, 8.5
for x in range(46, 62):
    for z in range(1, 16):
        dx, dz = x - HX, z - HZ
        o = octagon(dx, dz)
        if o <= 6:
            d.box(x, 0, z, x, 1, z, "foundation")
            shell = o > 5 or max(abs(dx), abs(dz)) > 5
            corner = sorted((abs(dx), abs(dz))) == [2.5, 5.5]
            d.set(x, 2, z, "foundation" if shell else GOLD if 2 < o < 2.8 else RIB if o < 2 or o > 4.6 else NIGHT if (x + z) % 2 else "waxed_cut_copper")
            if shell:
                for y in range(3, 13):
                    window = 5 <= y <= 9 and not corner and (min(abs(dx), abs(dz)) < 2 or abs(abs(dx) - abs(dz)) < 0.5)
                    d.set(x, y, z, pane(("blue", "purple", "light_blue", "white", "cyan")[(y + x) % 5]) if window else "accent" if corner else "trim" if y in (10, 12) else "wall")
                if corner:
                    d.set(x, 13, z, "trim_wall"), d.set(x, 14, z, "lightning_rod[facing=up]")
        side = "south" if dz < -abs(dx) else "north" if dz > abs(dx) else "east" if dx < 0 else "west"
        if 6 < o <= 7 and 0 < x < 63 and 0 < z < 16 and d.get(x, 12, z) is None:
            d.set(x, 12, z, stairs("trim", side, top=True))
        for y in range(13, 26):
            reach = max(0.8, 6 * (26 - y) / 13)
            if o <= reach and (o > reach - 1.2 or y > 23) and d.get(x, y, z) is None:
                d.set(x, y, z, "roof")
d.box(53, 26, 8, 54, 26, 9, "trim_slab[type=bottom]"), d.set(53, 26, 8, "trim")
d.box(53, 3, 8, 54, 10, 9, "quartz_pillar[axis=y]")                # One pillar that opens like a palm
for x in range(48, 60):
    for z in range(3, 15):
        o = octagon(x - HX, z - HZ)
        if o <= 5 and max(abs(x - HX), abs(z - HZ)) < 5 and not (x in (53, 54) and z in (8, 9)):
            y = 9 + round(1.6 * math.sqrt(max(0, min(o, 5) - 1)))
            for up in range(y, 15):
                d.set(x, up, z, RIB if min(abs(x - HX), abs(z - HZ)) < 1 or abs(abs(x - HX) - abs(z - HZ)) < 0.5 else NIGHT)
            if o > 4.2 and not (z > 11 and x in (51, 52)):         # The bench round the wall
                side = "south" if z - HZ < -abs(x - HX) else "north" if z - HZ > abs(x - HX) else "east" if x < HX else "west"
                if d.get(x, 3, z) is None:
                    seat(x, 3, z, side, "dark_oak")
for x, z, block in ((52, 7, "red"), (55, 10, "blue"), (55, 7, "white")):
    d.set(x, 3, z, block + "_carpet")
lectern(53, 3, 11, "north"), lectern(56, 3, 8, "west"), d.loot(50, 3, 6, "books", "south"), d.set(52, 3, 10, "cartography_table")
d.box(50, 0, 14, 53, 2, 16, "foundation"), d.box(50, 3, 14, 50, 6, 16, "wall"), d.box(53, 3, 15, 53, 6, 16, "wall"), d.box(51, 6, 14, 52, 7, 16, "roof")
d.box(50, 7, 14, 50, 7, 16, stairs("roof", "east")), d.box(53, 7, 14, 53, 7, 16, stairs("roof", "west"))
d.clear(51, 3, 13, 52, 5, 18), d.box(51, 2, 14, 52, 2, 18, RIB)
for x, hinge in ((51, "left"), (52, "right")):
    d.door(x, 3, 17, "north", hinge=hinge, open=True)
    d.set(x, 5, 17, "wood")

# ------------------------------------------------------------------------------------------------ Outside

ground = {(x, z) for x, y, z in d.blocks if y in (0, 1, 2)}


def lay(x1, z1, x2, z2, block):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x, z) not in ground and d.get(x, 0, z) in (None, "grass", "paving", "paving_2", "cobbles"):
                d.set(x, 0, z, block(x, 0, z) if callable(block) else block)


lay(0, 0, 63, 63, "grass")
lay(0, 57, 63, 63, lambda x, y, z: "paving_2" if (x - 31.5) ** 2 % 36 < 4 and z % 2 or z in (57, 63) else "paving")
lay(1, 45, 15, 56, "grass"), lay(48, 45, 62, 56, "cobbles")
# The great steps, and the river coming down them into its pool
for x in range(16, 48):
    d.box(x, 0, 59, x, 1, 59, "foundation"), d.set(x, 2, 59, stairs("trim", "north"))
    d.set(x, 0, 60, "foundation"), d.set(x, 1, 60, stairs("trim", "north"))
for x in (15, 48):
    d.box(x, 0, 59, x, 2, 60, "foundation"), d.set(x, 3, 59, "trim"), d.set(x, 4, 59, "trim_wall"), d.set(x, 5, 59, "decorated_pot")
for x in (30, 33):
    d.box(x, 1, 59, x, 2, 60, "trim"), d.set(x, 3, 59, slab("trim"))
d.box(31, 0, 59, 32, 1, 60, "foundation"), d.box(31, 2, 59, 32, 2, 59, "water"), d.box(31, 1, 60, 32, 2, 60, "water[level=8]")
d.box(31, 0, 60, 32, 0, 60, "water")
d.box(27, -1, 61, 36, -1, 62, "prismarine_bricks"), d.box(27, 0, 61, 36, 0, 62, "water"), d.box(31, -1, 60, 32, -1, 60, "prismarine_bricks")
d.box(26, 0, 60, 26, 0, 63, "trim"), d.box(37, 0, 60, 37, 0, 63, "trim"), d.box(27, 0, 63, 36, 0, 63, "trim")
for x in (28, 35):
    d.set(x, 0, 62, "sea_pickle[pickles=3,waterlogged=true]")
for x in (22, 41):                                                 # Lamp standards at the pool
    d.set(x, 1, 62, "trim"), d.box(x, 2, 62, x, 4, 62, "trim_wall"), d.set(x, 5, 62, LAMP), d.set(x, 6, 62, slab("trim"))
for x, z in ((5, 60), (10, 60), (53, 60), (58, 60)):
    d.box(x, 0, z, x, 0, z, "grass"), d.tree(x, 1, z, 6, 2.4)
for x in (7, 8, 55, 56):
    d.set(x, 1, 58, stairs("wood", "north"))

# Doors on the sides: steps down to the gardens
for x in (56, 57):
    d.box(x, 0, 22, x, 2 - (x - 56), 25, "foundation")
d.box(57, 1, 22, 57, 1, 25, stairs("trim", "west")), d.box(56, 2, 22, 56, 2, 25, stairs("trim", "west")), d.box(56, 1, 22, 56, 1, 25, "foundation")

# The wall round the close
def fence_line(x1, z1, x2, z2):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            n = x - x1 + z - z1
            if n % 6 == 0:
                d.box(x, 1, z, x, 2, z, "trim"), d.set(x, 3, z, slab("trim"))
            else:
                d.set(x, 1, z, "foundation"), d.set(x, 2, z, "iron_bars")


fence_line(0, 0, 63, 0), fence_line(0, 0, 0, 57), fence_line(63, 0, 63, 57)
for x in (0, 63):                                                  # Gates
    d.clear(x, 1, 22, x, 3, 25)
    for z in (21, 26):
        d.box(x, 1, z, x, 3, z, "trim"), d.set(x, 4, z, "trim_wall")
d.clear(4, 1, 0, 7, 3, 0)
lay(58, 22, 63, 25, "paving"), lay(0, 22, 6, 25, "paving")
lay(6, 1, 6, 56, "cobbles"), lay(5, 1, 5, 21, "cobbles")

# West: the graves, under yews
def grave(x, z, kind):
    d.set(x, 0, z + 1, "coarse_dirt")
    if kind == 0:
        d.set(x, 1, z, "trim_wall")
    elif kind == 1:
        d.set(x, 1, z, stairs("trim", "north"))
    elif kind == 2:
        d.set(x, 1, z, "trim"), d.set(x, 2, z, slab("trim"))
    elif kind == 3:
        d.set(x, 1, z, slab("trim")), d.set(x, 1, z + 1, slab("trim"))
    else:
        d.box(x, 1, z, x, 2, z, "trim_wall")
    if (x * 3 + z) % 4 == 0 and kind != 3:
        d.set(x, 1, z + 1, ("dandelion", "azure_bluet", "cornflower", "oxeye_daisy")[(x + z) % 4]), d.set(x, 0, z + 1, "grass")


for i, z in enumerate((29, 33, 37, 41, 48, 52)):
    for j, x in enumerate((2, 4, 8, 10)):
        if (i * 5 + j * 3) % 7 != 2:
            grave(x, z, (i * 3 + j * 5) % 5)
for z in (44, 46):                                                 # The last ones were dug in a hurry
    for x in (8, 10, 12):
        d.set(x, 0, z, "coarse_dirt"), d.set(x, 1, z, "wood_slab[type=bottom]") if x == 12 else None
d.set(12, 1, 48, "wood_fence"), d.set(13, 1, 47, "coarse_dirt"), d.set(13, 1, 48, "coarse_dirt")
d.tree(3, 1, 45, 5, 2.6, "dark_oak_leaves", "dark_oak_log"), d.tree(10, 1, 35, 6, 2.4, "dark_oak_leaves", "dark_oak_log")

# North-west: the ring of stones that stood here before the church did
for k in range(9):
    angle = math.radians(k * 40 + 10)
    x, z = round(8 + 5.6 * math.cos(angle)), round(9 + 5.6 * math.sin(angle))
    tall = (3, 2, 4, 3, 1, 4, 2, 3, 3)[k]
    d.box(x, 1, z, x, tall, z, "mossy_cobblestone" if k % 3 else "stone")
    if tall == 4:
        d.set(x, 1, z, "stone")
lay(4, 5, 12, 13, lambda x, y, z: "cobbles" if 2.4 < math.hypot(x - 8, z - 9) < 3.5 else "grass")
d.set(8, 0, 9, "water"), d.set(8, -1, 9, "mossy_cobblestone")
for x, z in ((7, 9), (9, 9), (8, 8), (8, 10)):
    d.set(x, 0, z, "mossy_cobblestone")
for x, z in ((6, 7), (10, 11), (9, 6), (3, 14), (13, 4), (12, 12)):
    if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass":
        d.set(x, 1, z, "short_grass" if x % 2 else "azure_bluet")
d.tree(2, 1, 3, 6, 2.6)

# East: the masons' yard. They had work here for six hundred years
lay(49, 31, 62, 56, "cobbles")
for x in (53, 57, 61):
    for z in (33, 40):
        d.box(x, 1, z, x, 4, z, log("wood_log"))
d.box(53, 5, 33, 61, 5, 33, log("wood_beam", "x")), d.box(53, 5, 40, 61, 5, 40, log("wood_beam", "x"))
d.gable_roof(52, 32, 62, 41, 5, "x", "wood", None)
d.box(61, 1, 34, 61, 3, 39, "wood"), d.box(53, 1, 33, 60, 2, 33, "wood")
d.set(54, 1, 34, "stonecutter[facing=south]"), d.set(55, 1, 34, "crafting_table"), d.set(58, 1, 34, "grindstone[face=floor,facing=south]"), d.loot(60, 1, 34, "tools", "west"), d.set(60, 1, 35, "barrel[facing=up]")
d.set(56, 1, 37, "trim"), d.set(56, 2, 37, stairs("trim", "east")), d.set(59, 1, 37, "trim"), d.set(59, 2, 37, "trim_wall"), d.set(54, 1, 38, "accent"), d.set(54, 2, 38, slab("trim"))
d.box(60, 1, 38, 60, 1, 39, "accent"), d.set(57, 1, 38, "wood_slab[type=bottom]")
for x, z, high, block in ((51, 47, 2, "accent"), (52, 47, 2, "accent"), (53, 47, 1, "accent"), (51, 49, 1, "trim"), (52, 49, 1, "trim"), (55, 52, 1, "trim"), (55, 53, 3, "trim_wall"), (58, 48, 2, "wall"), (59, 48, 2, "wall"), (60, 48, 1, "wall"), (58, 49, 1, "wall")):
    d.box(x, 1, z, x, high, z, block)
d.box(57, 1, 54, 61, 1, 54, log("wood_log", "x")), d.box(57, 1, 55, 61, 1, 55, log("wood_log", "x")), d.box(58, 2, 54, 60, 2, 54, log("wood_log", "x"))
d.box(50, 1, 53, 51, 1, 54, "gravel")
d.tree(60, 1, 28, 6, 2.6), d.tree(60, 1, 18, 5, 2.4)
for z in range(1, 15, 2):
    if d.get(62, 1, z) is None:
        d.set(62, 1, z, "wood_leaves[persistent=true]")

d.save()
