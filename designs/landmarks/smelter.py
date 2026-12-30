"""An ironworks with its insides on the outside: one great blast furnace and everything that feeds it.

  North   ore bins on a trestle, the skip bridge that climbs to the furnace top, two chimneys
  West    four hot-blast stoves with domes; one of them became somebody's home
  Middle  the furnace, wrapped in platforms, and its stair tower; the casting hall on stilts, ladle wagons below it
  East    dust catcher, gas washer, the slag heap with a secret inside
  South   offices, laboratory and wash room; an old ladle as a monument
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("smelter", "Smelter", entrance=30)

WHITE, PALE, GREY, STEEL = "white_concrete", "light_gray_concrete", "gray_concrete", "polished_deepslate"
LAMP, BARS = "redstone_lamp", "iron_bars"
RUST = "waxed_exposed_cut_copper"
RAILING = "waxed_exposed_copper_bars"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"
IRON = "iron_block"


def wire(axis):
    return f"iron_chain[axis={axis}]"


def face(side, plane):
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def shell(cx, cz, y, inner, outer, block, keep=False):
    """One ring of a round wall. `keep` fills only what is still empty."""
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(x - cx, z - cz) <= outer and 0 <= x < 64 and 0 <= z < 64 and not (keep and d.get(x, y, z)):
                d.set(x, y, z, block)


def tube(points, radius, block, keep=True, flange=None, every=6):
    """A pipe that runs through these points, as thick as you like. A `flange` block every few steps."""
    count = 0
    for (x1, y1, z1), (x2, y2, z2) in zip(points, points[1:]):
        length = max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1))
        steps = max(1, int(length * 2))
        for i in range(steps + 1):
            t = i / steps
            x, y, z = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, z1 + (z2 - z1) * t
            count += 1
            use = flange if flange and count // 2 % every == 0 else block
            for px in range(math.floor(x - radius), math.ceil(x + radius) + 1):
                for py in range(math.floor(y - radius), math.ceil(y + radius) + 1):
                    for pz in range(math.floor(z - radius), math.ceil(z + radius) + 1):
                        if (px - x) ** 2 + (py - y) ** 2 + (pz - z) ** 2 <= radius ** 2 + 0.1 and not (keep and d.get(px, py, pz)):
                            d.set(px, py, pz, use)


def rail_round(cells, y, block=RAILING):
    """Railings along the outer edge of a set of (x, z) places on this layer, standing outside them where air is."""
    for x, z in cells:
        for dx, dz in SIDES.values():
            at = x + dx, z + dz
            if at not in cells and d.get(at[0], y, at[1]) is None and d.get(at[0], y - 1, at[1]) is None and 0 <= at[0] < 64 and 0 <= at[1] < 64:
                d.set(at[0], y, at[1], block)


# ------------------------------------------------------------------------------------------------ Grounds

FX, FZ = 32, 30                                                   # The furnace

d.box(0, 0, 0, 63, 0, 63, "cobbles")
d.box(0, 0, 0, 63, 0, 0, "paving")
d.box(0, 0, 63, 63, 0, 63, "paving")
d.box(0, 0, 0, 0, 0, 63, "paving")
d.box(63, 0, 0, 63, 0, 63, "paving")
d.box(27, 0, 57, 34, 0, 63, "paving")
d.box(19, 0, 57, 26, 0, 62, "paving_2")
d.box(35, 0, 57, 46, 0, 62, "paving_2")
d.box(1, 0, 41, 20, 0, 43, "road")

# ------------------------------------------------------------------------------------------------ The furnace


def girth(y):
    """Its outline: a straight hearth, a belly, and a long taper to the throat."""
    if y <= 10:
        return 5.2
    if y <= 14:
        return 5.2 + (y - 10) * 0.28
    if y <= 17:
        return 6.3
    if y <= 39:
        return 6.3 - (y - 17) * 0.105
    return 4.0


for y in range(1, 7):
    shell(FX, FZ, y, -1, 6.9 if y < 6 else 6.5, "foundation")
for y in range(7, 41):
    r = girth(y)
    ring = y in (7, 10, 14, 17, 22, 27, 32, 37, 40)
    shell(FX, FZ, y, r - 1.3, r + 0.3, "accent" if ring else "roof")
    if ring:
        shell(FX, FZ, y, r + 0.3, r + 0.9, slab("trim", top=True))
shell(FX, FZ, 6, -1, 4.0, "blackstone")
for y in range(7, 14):                                            # The firebrick lining, half torn out
    shell(FX, FZ, y, girth(y) - 2.2, girth(y) - 1.3, lambda x, y, z: "bricks" if (x * 3 + y * 5 + z * 7) % 9 < 6 and x < FX + 2 else None)
shell(FX, FZ, 7, -1, 2.6, lambda x, y, z: IRON if (x + z) % 3 == 0 else "raw_iron_block" if (x * z) % 3 else None)
# The throat: a hopper with its bell, on top of the shell
for i, y in enumerate(range(41, 46)):
    r = 2.6 + i * 0.55
    shell(FX, FZ, y, r - 1, r + 0.2, "roof" if y < 45 else "accent")
shell(FX, FZ, 43, -1, 1.2, STEEL)
d.box(FX, 44, FZ, FX, 50, FZ, wire("y"))

# ------------------------------------------------------------------------------------------------ Platforms

LEVELS = (18, 24, 30, 36)
for level in LEVELS:
    for x in range(FX - 9, FX + 10):
        for z in range(FZ - 9, FZ + 10):
            r = math.hypot(x - FX, z - FZ)
            if girth(level) + 0.3 < r <= 8.3:
                d.set(x, level, z, GRATING)
for a in range(8):                                                # Columns that carry them
    t = math.tau * (a + 0.5) / 8
    x, z = round(FX + 7.9 * math.cos(t)), round(FZ + 7.9 * math.sin(t))
    d.box(x, 7, z, x, 42, z, lambda x, y, z: STEEL if y % 6 == 0 else "polished_blackstone_wall")

# ------------------------------------------------------------------------------------------------ The casting hall

X1, X2, Z1, Z2, FLOOR, EAVES = 19, 45, 38, 56, 6, 17
for x in range(X1, X2 + 1):
    for z in range(22, Z2 + 1):
        near = math.hypot(x - FX, z - FZ)
        if z >= Z1 - 1 or 6.5 < near <= 9.4 or z >= 34 and near < 13:
            d.set(x, FLOOR, z, "paving" if z >= Z1 - 1 else "paving_2")
for x in (19, 26, 38, 45):                                        # Brick legs under it
    for z in (38, 44, 50, 56):
        d.box(x, 1, z, x + (1 if x < 32 else 0) - (0 if x < 32 else 1), 5, z, "foundation")
        d.box(min(x, x + (1 if x < 32 else -1)), 5, z, max(x, x + (1 if x < 32 else -1)), 5, z, "trim")


def low_roof(x1, x2, z1, z2, y, gap=None):
    """Sheet iron at half a block per step, ridge along z. `gap` columns stay open under the monitor. Returns the ridge."""
    middle = (x1 + x2) / 2
    top = y
    for x in range(x1, x2 + 1):
        h = int(min(x - x1, x2 - x))
        if gap and abs(x - middle) <= gap:
            continue
        level = y + h // 2
        for z in range(z1, z2 + 1):
            d.set(x, level, z, "roof" if h % 2 else slab("roof"))
            if h % 2 == 0 and h:
                d.set(x, level - 1, z, "roof")
        top = max(top, level)
    return top


def under(x):
    """The first layer that the hall's roof takes at this x."""
    h = min(x - (X1 - 1), (X2 + 1) - x)
    return EAVES + 1 + h // 2 - (1 if h % 2 == 0 and h else 0)


# Bents of steel and cladding between them; the lower part of the sides stays open for air
BENTS = (38, 44, 50, 56)
for z in range(Z1, Z2 + 1):
    for x in (X1, X2):
        if z in BENTS:
            d.box(x, FLOOR + 1, z, x, EAVES, z, "accent")
            out = -1 if x == X1 else 1
            d.box(x + out, 1, z, x + out, EAVES - 2, z, "accent")
            d.set(x + out, EAVES - 1, z, stairs("trim", "east" if x == X1 else "west"))
            d.box(x + out, 1, z, x + out, 2, z, "foundation")
        else:
            d.box(x, FLOOR + 7, z, x, EAVES, z, "wall")
            d.set(x, FLOOR + 6, z, slab("trim", top=True))
            d.box(x, FLOOR + 8, z, x, FLOOR + 9, z, "glass_pane")
            d.set(x, FLOOR + 1, z, "trim_wall")
low_roof(X1 - 1, X2 + 1, Z1 - 1, Z2 + 1, EAVES + 1, gap=4)
R = EAVES + 1 + 9 // 2
for x in (FX - 5, FX + 5):
    d.box(x, R, Z1, x, R + 2, Z2, lambda x, y, z: "roof" if z in BENTS or y == R else "glass_pane")
for x in range(FX - 6, FX + 7):
    h = 6 - abs(x - FX)
    d.box(x, R + 3 + h // 2, Z1 - 1, x, R + 3 + h // 2, Z2 + 1, slab("roof", top=h % 2 == 1))
for z in BENTS:                                                   # Trusses
    d.box(X1 + 1, EAVES, z, X2 - 1, EAVES, z, "polished_deepslate_slab[type=top]")
    for x in range(X1 + 3, X2 - 2, 3):
        d.box(x, EAVES + 1, z, x, max(EAVES + 1, min(under(x) - 1, R - 1)), z, "nether_brick_fence")
    d.box(FX - 5, R, z, FX + 5, R, z, "polished_deepslate_slab[type=bottom]")

# The front: brick with a ribbon of glass, sheet iron above, and one tall slot through which the crane reaches out
south = face("south", Z2)
for x in range(X1, X2 + 1):
    away = abs(x - FX)
    crown = R + 2 if away <= 5 else under(x) - 1
    for y in range(FLOOR + 1, crown + 1):
        d.set(x, y, Z2, "wall" if y <= EAVES - 2 else "roof")
    if 6 <= away <= 11:
        for y in range(FLOOR + 4, FLOOR + 8):
            d.set(x, y, Z2, BARS if away == 9 or away == 6 else "glass_pane")
        south(x, FLOOR + 3, 1, slab("trim", top=True))
        south(x, FLOOR + 8, 0, "trim")
    if away <= 11:
        south(x, EAVES - 1, 1, stairs("roof", "north", top=True))
    if away in (6, 7, 8) and crown > EAVES + 1:
        d.set(x, EAVES + 1, Z2, stairs("roof", "north", top=True))
for x in (X1, X2, FX - 4, FX + 4):
    for y in range(1, EAVES + 1 if x in (X1, X2) else EAVES + 4):
        south(x, y, 1, "foundation" if y < 3 else "accent")
    south(x, EAVES + 1 if x in (X1, X2) else EAVES + 4, 1, slab("trim"))
d.box(FX - 3, FLOOR + 1, Z2, FX + 3, EAVES + 1, Z2, "air")        # The slot
d.box(FX - 3, EAVES + 2, Z2, FX + 3, EAVES + 2, Z2, "trim")
d.box(FX - 3, EAVES + 4, Z2, FX + 3, R + 1, Z2, lambda x, y, z: "glass_pane" if x % 3 else BARS)
for x in range(X1 + 1, X2):
    if d.get(x, FLOOR - 1, Z2) is None:
        d.set(x, FLOOR - 1, Z2, slab("trim", top=True))
d.box(FX - 3, 0, 57, FX + 3, 0, 62, "paving")
d.flight(FX - 3, 1, 62, "north", 6, width=7, material="trim", under="foundation")
for x in (FX - 4, FX + 4):
    for i in range(6):
        d.box(x, 1, 62 - i, x, 1 + i, 62 - i, "foundation")
        d.set(x, 2 + i, 62 - i, slab("trim"))
    d.set(x, 2, 62, "trim")
    d.set(x, 3, 62, slab("trim"))

# ------------------------------------------------------------------------------------------------ Stoves

STOVES = (9, 18, 27, 36)
SX, SR, STOP = 8, 3.45, 27
for n, z in enumerate(STOVES):
    shell(SX, z, 0, -1, 4.3, "foundation")
    for y in range(1, STOP + 1):
        band = y in (1, 2, 9, 17, 25)
        shell(SX, z, y, SR - 1.1, SR + 0.25, "foundation" if y < 3 else "accent" if band else "wall")
        if y in (9, 17):
            shell(SX, z, y, SR + 0.25, SR + 1.0, slab("trim"), keep=True)
    if z != 27:                                                   # Three are packed with brickwork, one is not
        for y in range(1, STOP + 3):
            shell(SX, z, y, -1, SR - 1.1, "bricks")
    shell(SX, z, STOP, SR, SR + 1.0, "trim", keep=True)
    d.dome(SX, STOP + 1, z, SR, "roof", height=4)
    d.set(SX, STOP + 6, z, "roof")
    d.set(SX, STOP + 7, z, slab("roof"))
    # Hot-blast valve: from each stove to the main
    tube([(SX + 3, 11, z), (17, 11, z)], 1.0, RUST)
    d.box(14, 10, z, 14, 12, z, STEEL)
    d.box(14, 13, z, 14, 14, z, "lightning_rod[facing=up]")
    d.set(14, 15, z, "red_concrete")
    # The cold blast and gas below
    d.box(12, 3, z, 13, 3, z, "cyan_terracotta")

tube([(17, 11, 6), (17, 11, 35), (26, 11, 35)], 1.5, RUST, flange=STEEL)   # The hot-blast main
tube([(13, 3, 6), (13, 3, 39)], 0.6, "cyan_terracotta")
for z in (8, 16, 24, 34):
    d.box(17, 1, z, 17, 9, z, STEEL)
    d.box(16, 9, z, 18, 9, z, STEEL)
for k in range(72):                                               # The bustle pipe that hands it round
    t = math.tau * k / 72
    x, z = FX + 7.4 * math.cos(t), FZ + 7.4 * math.sin(t)
    tube([(x, 12.5, z), (x, 12.5, z)], 1.0, RUST)
for k in range(10):
    t = math.tau * (k + 0.5) / 10
    d.line(round(FX + 6.8 * math.cos(t)), 11, round(FZ + 6.8 * math.sin(t)), round(FX + 5.6 * math.cos(t)), 9, round(FZ + 5.6 * math.sin(t)), IRON)

# ------------------------------------------------------------------------------------------------ Gas: uptakes, downcomer, dust catcher

for sx in (-3, 3):
    for sz in (-3, 3):
        tube([(FX + sx, 38, FZ + sz), (FX + sx, 49, FZ + sz)], 0.75, "roof", flange="accent", every=4)
    tube([(FX + sx, 50, FZ - 3), (FX + sx, 50, FZ + 3)], 1.1, "roof")
tube([(FX - 3, 51, FZ), (FX + 3, 51, FZ)], 1.1, "roof")
DX, DZ = 52, 30
tube([(FX + 3, 51, FZ), (DX - 1, 28, DZ)], 1.6, "roof", flange="accent", every=7)
for x in (FX - 3, FX + 3):
    for z in (FZ - 3, FZ + 3):
        d.box(x, 51, z, x, 53, z, "lightning_rod[facing=up]")

for y in range(8, 29):                                            # The dust catcher: a bottle on six legs
    r = 4.2 if 13 <= y <= 24 else 4.2 - (13 - y) * 0.6 if y < 13 else 4.2 - (y - 24) * 0.75
    shell(DX, DZ, y, -1 if y in (8, 28) else r - 1.4, r, "accent" if y in (13, 24) else "roof")
for a in range(6):
    t = math.tau * a / 6
    x, z = round(DX + 4.1 * math.cos(t)), round(DZ + 4.1 * math.sin(t))
    d.box(x, 1, z, x, 13, z, STEEL)
shell(DX, DZ, 0, -1, 5.3, "foundation")
d.box(DX, 6, DZ, DX, 7, DZ, "roof")
d.set(DX, 5, DZ, "hopper[facing=down]")
d.box(DX - 1, 1, DZ - 1, DX + 1, 1, DZ + 1, "gray_concrete_powder")
d.set(DX, 2, DZ, "gray_concrete_powder")

WX, WZ = 56, 18                                                   # The washer, and the main that leaves it
for y in range(1, 31):
    r = 3.0 if y < 27 else 3.0 - (y - 26) * 0.6
    shell(WX, WZ, y, r - 1.2, r + 0.2, "foundation" if y < 3 else "accent" if y % 8 == 2 else "wall" if y < 27 else "roof")
tube([(DX, 26, DZ), (DX, 31, DZ), (WX, 31, DZ - 2), (WX, 31, WZ), (WX, 29, WZ)], 1.2, "roof", flange="accent")

# ------------------------------------------------------------------------------------------------ Chimneys


def stack(cx, cz, top, r1, r2):
    for y in range(1, top + 1):
        r = r1 + (r2 - r1) * y / top
        if y < 8:
            r = r1 + 0.8
        block = "foundation" if y < 4 else "accent" if y < 7 else "trim" if y == 7 or y >= top - 2 or y % 14 == 0 else "wall"
        shell(cx, cz, y, r - 1.1, r + (0.9 if y in (top - 2, top - 1) else 0.25), block)
    shell(cx, cz, 0, -1, r1 + 1.5, "foundation")
    shell(cx, cz, 0, -1, r1 - 0.8, "blackstone")
    d.box(cx, 1, cz + 2, cx, 2, cz + 5, "air")                    # The soot door: stand inside and look up
    d.set(cx, 3, cz + 4, "trim")


stack(20, 7, 74, 3.3, 2.1)
stack(45, 14, 58, 3.0, 2.0)

# ------------------------------------------------------------------------------------------------ The stair tower and the walks

TX, TZ, TOP = 20, 23, 42


def grate(x1, z1, x2, z2, y):
    d.box(x1, y, z1, x2, y, z2, lambda x, y, z: GRATING if d.get(x, y, z) in (None, "air") else None)


for x in (TX, TX + 2):                                            # Its frame
    for z in (TZ, TZ + 9):
        d.box(x, 1, z, x, TOP + 5, z, lambda x, y, z: STEEL if y % 6 == 0 else "polished_blackstone_wall")
d.box(TX, 0, TZ, TX + 2, 0, TZ + 9, "foundation")
for i, level in enumerate(range(6, TOP + 1, 6)):
    if i % 2 == 0:
        d.box(TX, level, TZ + 8, TX + 2, level, TZ + 9, "smooth_stone")
        d.flight(TX, level - 5, TZ + 2, "south", 6, material="polished_andesite", under=None)
    else:
        d.box(TX, level, TZ, TX + 2, level, TZ + 1, "smooth_stone")
        d.flight(TX + 2, level - 5, TZ + 7, "north", 6, material="polished_andesite", under=None)
for y in range(2, TOP + 1):                                       # Wire between the flights and along the outside
    for z in range(TZ + 2, TZ + 8):
        if d.get(TX + 1, y, z) is None and (y - 1) % 6 in (0, 1, 2, 3, 4, 5):
            d.set(TX + 1, y, z, wire("y")) if (z - TZ) % 2 else None
for level in range(6, TOP + 1, 6):
    z = TZ + 9 if (level // 6) % 2 else TZ
    for x in range(TX, TX + 3):
        side = z + (1 if z > TZ else -1)
        if level != 6:
            d.set(x, level + 1, side, RAILING)
            d.set(x, level, side, slab("polished_deepslate", top=True))
d.box(TX - 1, TOP + 6, TZ - 1, TX + 3, TOP + 6, TZ + 10, slab("roof"))
d.box(TX, TOP + 6, TZ, TX + 2, TOP + 6, TZ + 9, "roof")
d.box(TX, TOP + 7, TZ + 1, TX + 2, TOP + 7, TZ + 8, slab("roof"))

walks = {}
grate(23, 31, 24, 32, 18)
grate(23, 31, 24, 32, 30)
grate(23, 23, 27, 24, 24)
grate(23, 23, 27, 24, 36)
d.box(24, 42, 24, 40, 42, 36, lambda x, y, z: GRATING if d.get(x, y, z) is None and math.hypot(x - FX, z - FZ) > 2.4 else None)   # The charging deck
d.box(23, 42, 31, 23, 42, 32, GRATING)
for level in LEVELS + (42,):
    cells = {(x, z) for x in range(14, 42) for z in range(20, 41) if d.get(x, level, z) == GRATING}
    cells |= {(x, z) for x in range(TX, TX + 3) for z in range(TZ, TZ + 10)}
    rail_round(cells, level + 1)

# Along the stoves, high up, and across to the tower
d.box(13, 24, 5, 14, 24, 41, GRATING)
grate(12, 26, 12, 28, 24)
grate(15, 23, 19, 24, 24)
cells = {(x, z) for x in range(11, 21) for z in range(4, 43) if d.get(x, 24, z) == GRATING}
rail_round(cells, 25)
d.clear(20, 25, 23, 20, 26, 24)
for z in (5, 14, 23, 32, 41):
    d.box(15, 1, z, 15, 23, z, lambda x, y, z: d.get(x, y, z) or (STEEL if y % 6 == 0 else "polished_blackstone_wall"))
d.box(14, 1, 42, 14, 24, 42, "ladder[facing=south]")              # The quick way down
d.box(14, 1, 41, 14, 23, 41, STEEL)
d.clear(14, 25, 42, 14, 26, 42)
for z in STOVES:                                                  # Ladders to the domes
    if z != 27:
        d.box(12, 24, z, 12, 24, z, GRATING)

# ------------------------------------------------------------------------------------------------ The skip bridge

SKIP = 32


def climb(z):
    return 1 + (z - 1) * 1.86


for z in range(1, 26):
    y1, y2 = math.floor(climb(z)), math.floor(climb(z + 1))
    for y in range(y1, max(y1, y2 - 1) + 1):
        for x in (SKIP - 2, SKIP + 2):
            d.set(x, y, z, "roof")
            if y == y2 - 1 and z < 24:
                d.set(x, y + 1, z, stairs("roof", "south"))
        for x in (SKIP - 1, SKIP + 1):
            d.set(x, y, z, slab("polished_deepslate", top=y % 2 == 0))
    if z % 2 == 0:
        d.set(SKIP, y1, z, "wood_slab[type=bottom]")
for z in (9, 16, 21):
    for x in (SKIP - 2, SKIP + 2):
        d.box(x, 1, z, x, math.floor(climb(z)) - 1, z, "accent")
        d.set(x, 1, z, "foundation")
    for y in range(6, math.floor(climb(z)) - 1, 7):
        d.box(SKIP - 1, y, z, SKIP + 1, y, z, "trim")
zz = 13                                                           # A skip stuck halfway for ever
y = math.floor(climb(zz))
d.box(SKIP - 1, y + 1, zz - 1, SKIP + 1, y + 1, zz + 1, RUST)
d.walls(SKIP - 1, y + 2, zz - 1, SKIP + 1, y + 3, zz + 1, RUST)
d.set(SKIP, y + 2, zz, "raw_iron_block")
for x in (SKIP - 1, SKIP + 1):                                    # Head sheaves on their frame
    for y in range(43, 48):
        d.set(x * 1, y, 25, "polished_blackstone_wall")
    for a in range(12):
        t = math.tau * a / 12
        d.set(x, round(49 + 1.6 * math.sin(t)), round(25 + 1.6 * math.cos(t)), STEEL)
    d.set(x, 49, 25, IRON)
d.clear(SKIP - 1, 43, 26, SKIP + 1, 44, 26)

# ------------------------------------------------------------------------------------------------ Ore bins under their trestle

for x in range(37, 63):
    for z in range(2, 9):
        d.set(x, 8, z, "paving_2" if z in (2, 8) else "wood" if x % 2 else "cobbles")
for i, x in enumerate((37, 42, 47, 52, 57, 62)):
    for z in (2, 5, 8):
        d.box(x, 1, z, x, 7, z, "accent")
        d.set(x, 1, z, "foundation")
    d.box(x, 7, 2, x, 7, 8, "trim")
    if i < 5:
        ore = ["raw_iron_block", "coal_block", "calcite", "raw_iron_block", "coal_block"][i]
        d.box(x, 1, 2, x, 4, 5, "foundation")
        for xx in range(x + 1, x + 5):
            for z in range(1, 8):
                h = round(5.4 - max(0, z - 2.5) * 1.15 - abs(xx - x - 2.5) * 0.5)
                for y in range(1, h + 1):
                    if z >= 2:
                        d.set(xx, y, z, ore)
        d.box(x + 1, 1, 1, x + 4, 6, 1, "wall")
        d.box(x + 1, 7, 1, x + 4, 7, 1, slab("trim"))
        d.box(x + 2, 8, 4, x + 3, 8, 5, GRATING)
d.box(62, 1, 1, 62, 6, 1, "wall")
d.box(37, 1, 1, 37, 6, 1, "wall")
for z in (3, 6):
    d.box(37, 9, z, 62, 9, z, "rail[shape=east_west]")
for x, z, load in ((40, 6, "raw_iron_block"), (44, 6, None), (55, 3, "coal_block")):
    d.box(x, 10, z, x + 2, 10, z, "roof")
    d.box(x, 9, z, x + 2, 9, z, slab("polished_deepslate", top=True))
    d.box(x, 11, z, x + 2, 11, z, load + "" if load else "iron_trapdoor[facing=north,half=bottom,open=false]")
cells = {(x, z) for x in range(37, 63) for z in range(2, 9)}
for x, z in cells:
    for dx, dz in SIDES.values():
        if (x + dx, z + dz) not in cells and 0 <= z + dz and x + dx < 63:
            d.set(x + dx, 9, z + dz, "trim_wall" if (x + z) % 4 == 0 else RAILING)
            d.set(x + dx, 8, z + dz, "trim_slab[type=top]")
# Up to it from the yard
d.flight(54, 1, 9, "east", 8, material="polished_andesite", under="accent")
d.clear(61, 9, 9, 62, 10, 9)
d.box(62, 8, 9, 62, 8, 9, "paving_2")
d.box(63, 8, 9, 63, 8, 9, "trim_slab[type=top]")
d.set(63, 9, 9, "trim_wall")
for i in range(8):
    d.set(54 + i, 2 + i, 10, RAILING)
    d.set(54 + i, 1 + i, 10, slab("polished_deepslate", top=True))
d.set(62, 9, 10, RAILING)
d.set(62, 8, 10, slab("polished_deepslate", top=True))
# The pit where the skip was filled
d.dig(SKIP - 1, -1, 1, SKIP + 1, 0, 2)
d.box(SKIP - 1, -2, 1, SKIP + 1, -2, 2, "foundation")
d.box(33, 0, 3, 37, 0, 5, "paving_2")
d.box(34, 1, 4, 36, 1, 4, "rail[shape=east_west]")

# ------------------------------------------------------------------------------------------------ Inside the casting hall

d.box(21, 5, 42, 29, 5, 53, "foundation")                         # The pig bed: iron left to cool in sand
d.box(21, 6, 42, 29, 6, 53, "sand")
d.box(25, 6, 41, 25, 6, 53, IRON)
for z in range(43, 54, 2):
    d.box(22, 6, z, 28, 6, z, IRON)
for x, z in ((26, 51), (27, 51), (28, 51), (26, 53), (27, 53)):   # The last cast was half lifted
    d.set(x, 6, z, "sand")
d.box(27, 7, 54, 28, 7, 55, IRON)
d.set(27, 8, 54, IRON)


def runner(x1, z1, x2, z2, y=5, metal=IRON, wall=None):
    """A gutter sunk into the floor with metal frozen in it."""
    d.box(x1, y + 1, z1, x2, y + 1, z2, "air")
    d.box(x1, y, z1, x2, y, z2, metal)


for x1, z1, x2, z2 in ((32, 37, 32, 41), (26, 41, 32, 41), (32, 41, 40, 41), (40, 41, 40, 46), (33, 39, 46, 39)):
    for x in range(min(x1, x2) - 1, max(x1, x2) + 2):
        for z in range(min(z1, z2) - 1, max(z1, z2) + 2):
            if d.get(x, 6, z) in ("paving", "paving_2"):
                d.set(x, 6, z, STEEL)
runner(33, 39, 46, 39, metal="blackstone")
runner(26, 41, 40, 41)
runner(40, 41, 40, 45)
runner(32, 37, 32, 41)
d.set(25, 6, 41, IRON)
d.clear(40, 5, 46, 40, 6, 47)
d.clear(39, 6, 47, 41, 6, 48)
d.box(39, 6, 48, 41, 6, 48, GRATING)
d.set(40, 5, 45, IRON)
for x, z, side in ((39, 46, "east"), (41, 46, "west")):
    d.set(x, 7, z, RAILING)
d.set(40, 4, 46, "pointed_dripstone[thickness=tip,vertical_direction=down]")
d.set(40, 5, 46, IRON)
d.set(40, 6, 46, "air")
d.box(46, 5, 39, 47, 5, 39, "blackstone")
d.set(47, 4, 39, "blackstone")
d.set(47, 3, 39, "pointed_dripstone[thickness=tip,vertical_direction=down]")
d.box(45, 7, 39, 45, 8, 39, "air")
for x in (34, 37):                                                # Planks across the gutters
    d.box(x, 6, 41, x, 6, 41, "wood_trapdoor[facing=north,half=top,open=false]")
d.set(29, 6, 41, "wood_trapdoor[facing=north,half=top,open=false]")
d.box(36, 6, 39, 37, 6, 39, "wood_trapdoor[facing=north,half=top,open=false]")
d.set(43, 6, 39, "wood_trapdoor[facing=north,half=top,open=false]")

# The tap hole, wide enough to walk into since the lining was torn out
d.box(31, 7, 33, 33, 9, 37, "air")
for x, side in ((31, "west"), (33, "east")):
    d.box(x, 9, 34, x, 9, 36, stairs("polished_deepslate", side, top=True))
# The clay gun on its swing arm, and the drill
d.box(27, 7, 38, 27, 9, 38, "polished_blackstone_wall")
d.box(28, 9, 38, 29, 9, 38, "yellow_concrete")
d.box(29, 8, 38, 30, 8, 38, IRON)
d.set(31, 8, 38, "lightning_rod[facing=east]")
d.box(36, 7, 37, 36, 8, 37, "yellow_concrete")
d.set(35, 8, 37, "lightning_rod[facing=west]")
d.set(36, 9, 37, "lever[face=floor,facing=north]")

# Ladle wagons on the track underneath
d.box(20, 0, 46, 47, 0, 48, "gravel")
d.box(20, 1, 47, 47, 1, 47, "rail[shape=east_west]")


def ladle(x, y, z, r=1.5, high=3, block=RUST, load=None):
    for up in range(high):
        shell(x, z, y + up, -1 if up == 0 else r - 1, r - (0.5 if up == 0 else 0), block)
    shell(x, z, y + high, r - 1, r, slab("polished_deepslate"))
    if load:
        shell(x, z, y + high - 1, -1, r - 1, load)


for x, load in ((40, IRON), (34, IRON), (23, None)):
    d.box(x - 2, 1, 47, x + 2, 1, 47, "polished_deepslate_slab[type=top]")
    ladle(x, 2, 47, 1.45, 3, RUST, load)
ladle(48, 1, 39, 1.45, 2, "polished_blackstone_bricks", "blackstone")
# People come through below too: a store of moulds and tongs
for x, z in ((21, 40), (22, 40), (21, 41), (24, 53), (43, 53), (42, 53), (43, 52)):
    d.set(x, 1, z, "barrel[facing=up]" if (x + z) % 2 else IRON)
d.set(21, 2, 40, "barrel[facing=up]")
d.loot(42, 1, 41, "warehouse", "west")
d.loot(24, 1, 39, "tools", "south")
for x in (22, 32, 42):
    d.set(x, 5, 45, LAMP)
    d.set(x, 5, 53, LAMP)

# The foreman's glass cabin
d.box(41, 7, 52, 44, 10, 55, "air")
d.walls(41, 7, 52, 44, 10, 55, lambda x, y, z: "wood" if y in (7, 10) else "glass_pane")
for x in (41, 44):
    for z in (52, 55):
        d.box(x, 7, z, x, 10, z, "wood_beam[axis=y]")
d.box(41, 11, 52, 44, 11, 55, slab("roof"))
d.door(41, 7, 54, "east")
d.box(43, 7, 53, 43, 7, 54, stairs("wood", "east", top=True))
d.set(43, 8, 53, "lever[face=floor,facing=west]")
d.set(43, 8, 54, "wood_button[face=floor,facing=west]")
d.set(42, 7, 53, stairs("wood", "north"))
# Lockers, water and a bench by the west wall
for z in range(39, 41):
    d.box(20, 7, z, 20, 8, z, "cyan_terracotta" if z % 2 else GREY)
d.set(21, 7, 39, "water_cauldron[level=3]")
d.loot(44, 7, 41, "tools", "west")
d.set(44, 7, 42, "smithing_table")
d.set(44, 7, 43, "anvil[facing=north]")
d.set(44, 7, 44, "grindstone[face=floor,facing=west]")
d.box(20, 7, 55, 22, 7, 55, stairs("wood", "south"))
d.box(45, 7, 47, 45, 12, 49, "air")                               # Out to the slag bridge

# ---- The crane that reaches out of the front, a ladle on its hook
d.box(31, 18, 39, 31, 18, 62, "yellow_concrete")
d.box(33, 18, 39, 33, 18, 62, "yellow_concrete")
d.box(32, 18, 39, 32, 18, 62, GRATING)
d.box(31, 18, 63, 33, 18, 63, stairs("yellow_concrete", "north", top=True))
for x in (31, 33):
    d.line(x, 24, 58, x, 19, 62, wire("y"))
for z in (44, 50):
    for x in (31, 33):
        d.box(x, 19, z, x, R - 1, z, wire("y"))
d.box(31, 17, 59, 33, 17, 61, STEEL)
d.box(30, 16, 60, 34, 16, 60, STEEL)
for x in (30, 34):
    d.box(x, 13, 60, x, 15, 60, wire("y"))
    d.set(x, 12, 60, STEEL)
ladle(32, 10, 60, 2.45, 4, RUST)

# ------------------------------------------------------------------------------------------------ Inside the furnace

for level in (18, 30):
    for x in range(FX - 6, FX + 1):
        for z in range(FZ - 6, FZ + 7):
            if math.hypot(x - FX, z - FZ) <= girth(level) - 1.2:
                d.set(x, level, z, "wood_slab[type=top]" if (x + z) % 5 else None)
d.box(30, 8, 30, 30, 40, 30, "scaffolding[bottom=false,distance=0]")
d.set(30, 7, 30, "blackstone")
d.box(29, 19, 32, 29, 19, 32, "barrel[facing=up]")
d.loot(29, 31, 29, "warehouse", "east")
for y in (31, 32):
    d.box(25, y, 30, 27, y, 30, "air")                            # A manhole from the outer platform
d.box(26, 30, 30, 27, 30, 30, GRATING)

# ------------------------------------------------------------------------------------------------ The home inside the third stove

HZ = 27
for level in (6, 12, 18, 24):
    shell(SX, HZ, level, -1, 2.35, "floor")
shell(SX, HZ, 0, -1, 2.35, "wood")
d.box(SX, 1, HZ - 2, SX, 24, HZ - 2, "ladder[facing=south]")
d.box(4, 1, HZ, 5, 2, HZ, "air")
d.door(5, 1, HZ, "east")
d.box(1, 0, HZ, 3, 0, HZ, "paving")
for level in (6, 12, 18):
    for z in (HZ - 1, HZ, HZ + 1):
        if z == HZ or level == 18:
            d.box(4, level + 2, z, 5, level + 3, z, "air")
            d.box(5, level + 2, z, 5, level + 3, z, "glass_pane")
d.box(11, 25, HZ, 12, 26, HZ, "air")
d.set(SX, 5, HZ, LAMP)
d.set(7, 1, HZ + 2, "barrel[facing=up]")                          # Ground: wood and stores
d.set(8, 1, HZ + 2, "barrel[facing=up]")
d.set(8, 2, HZ + 2, "barrel[facing=up]")
d.set(10, 1, HZ + 1, log("wood_log", "z"))
d.set(10, 1, HZ, log("wood_log", "z"))
d.set(10, 7, HZ, "furnace[facing=west,lit=false]")                # Kitchen
d.set(10, 7, HZ + 1, "water_cauldron[level=1]")
d.set(8, 7, HZ + 2, "crafting_table")
d.set(7, 7, HZ + 2, "barrel[facing=up]")
d.set(6, 7, HZ, stairs("wood", "west"))
d.loot(9, 7, HZ + 2, "kitchen", "north")
d.bed(8, 13, HZ + 2, "east", "purple")                            # Bedroom
d.set(7, 13, HZ + 2, "potted_cactus")
d.set(10, 13, HZ, "barrel[facing=up]")
d.box(7, 13, HZ, 8, 13, HZ, "purple_carpet")
d.box(10, 19, HZ - 1, 10, 21, HZ + 1, "bookshelf")                # Library
d.box(7, 19, HZ + 2, 9, 20, HZ + 2, "bookshelf")
d.set(6, 19, HZ, "lectern[facing=east]")
d.loot(9, 19, HZ + 1, "books", "north")
for x in range(SX - 4, SX + 5):                                   # A dome of glass to look at the stars
    for z in range(HZ - 4, HZ + 5):
        for y in (29, 30, 31):
            if d.get(x, y, z) == "roof" and (x + z) % 2 == 0:
                d.set(x, y, z, "glass")
d.set(6, 25, HZ, stairs("wood", "west"))
d.set(7, 25, HZ + 2, "wood_fence")
d.set(7, 26, HZ + 2, "waxed_lightning_rod[facing=west]")
d.set(9, 25, HZ + 2, "barrel[facing=up]")

d.flight(14, 1, 7, "south", 3, material="polished_andesite", under="paving_2")

# ------------------------------------------------------------------------------------------------ The slag heap

HX, HZ2 = 54, 48


def heap(x, z):
    r = math.hypot(x - HX, z - HZ2)
    return round(12.4 * (1 - min(1, r / 9.8) ** 1.15) + 0.7 * math.sin(x * 1.3) * math.cos(z * 1.7))


def slag(x, y, z):
    n = math.sin(x * 0.55 + y * 0.8) + math.cos(z * 0.6 - y * 0.5) + ((x * 13 + z * 7 + y * 5) % 11) / 14
    return "blackstone" if n > 1.35 else "smooth_basalt" if n < -0.75 else "cobbles"


for x in range(47, 63):
    for z in range(38, 59):
        for y in range(1, heap(x, z) + 1):
            if d.get(x, y, z) is None or y < 5 and x > 48:
                d.set(x, y, z, slag(x, y, z))
for start, turn in ((0.2, 0.5), (1.7, -0.4), (3.0, 0.3), (4.4, 0.45)):   # Tongues of slag that froze as they ran
    for i in range(18):
        r, a = i * 0.55, start + turn * i / 9
        for w in (0, 0.18):
            x, z = round(HX + r * math.cos(a + w)), round(HZ2 + r * math.sin(a + w))
            if 47 <= x <= 62 and 38 <= z <= 60 and heap(x, z) > 0:
                d.set(x, heap(x, z), z, "obsidian" if i % 5 else "blackstone")
# The track on which the pots came, straight out of the casting hall
d.box(46, 6, 47, 50, 6, 49, "wood")
d.box(46, 5, 47, 46, 5, 49, stairs("trim", "west", top=True))
for x in (48,):
    for z in (47, 49):
        d.box(x, 1, z, x, 5, z, "accent")
d.box(46, 7, 48, 50, 7, 48, "rail[shape=east_west]")
for x in range(47, 50):
    for z in (46, 50):
        if d.get(x, 7, z) is None:
            d.set(x, 7, z, RAILING)
            if d.get(x, 6, z) is None:
                d.set(x, 6, z, slab("wood", top=True))
for x in range(51, 54):
    d.clear(x, 7, 47, x, 14, 49)
d.box(51, 6, 47, 53, 6, 49, "cobbles")
d.box(51, 7, 48, 51, 7, 48, "rail[shape=east_west]")
for up in range(3):                                               # A pot, tipped and left
    shell(52.5, 48, 7 + up, -1 if up < 1 else 0.6, 1.3, "polished_blackstone_bricks")
# Under it all, a miner's tunnel into the heap, and what the children made of the glass they found there
d.box(55, 0, 38, 56, 0, 44, "coarse_dirt")
d.box(55, 1, 38, 56, 2, 44, "air")
for z in (39, 42):
    d.box(54, 1, z, 54, 2, z, "wood_fence")
    d.box(57, 1, z, 57, 2, z, "wood_fence")
    d.box(54, 3, z, 57, 3, z, "wood_beam[axis=x]")
d.box(51, 0, 44, 58, 0, 51, "coarse_dirt")
for x in range(51, 59):
    for z in range(44, 52):
        for y in range(1, 5):
            q = ((x - 54.5) / 3.6) ** 2 + ((z - 47.5) / 3.6) ** 2 + ((y - 1) / 4.2) ** 2
            if q < 1:
                d.set(x, y, z, "air")
            elif q < 2.3 and (x * 3 + y * 5 + z * 7) % 5 < 3:
                d.set(x, y, z, ["light_blue_stained_glass", "green_stained_glass", "cyan_stained_glass", "amethyst_block"][(x + y * 3 + z) % 4])
d.loot(54, 1, 50, "treasure", "north")
d.bed(52, 1, 48, "north", "light_blue")
d.set(56, 1, 48, "wood_fence")
d.set(56, 2, 48, "white_candle[candles=3,lit=false]")
d.set(57, 1, 47, stairs("wood", "east"))
d.set(53, 1, 50, "amethyst_cluster[facing=up]")

# ------------------------------------------------------------------------------------------------ Offices, wash room, drawing office

OX1, OX2, OZ1, OZ2 = 2, 16, 46, 60
d.box(OX1, 0, OZ1, OX2, 0, OZ2, "foundation")
d.walls(OX1, 1, OZ1, OX2, 9, OZ2, "wall")
d.walls(OX1, 1, OZ1, OX2, 1, OZ2, "foundation")
d.box(3, 0, 47, 15, 0, 59, "polished_andesite")
d.box(3, 5, 47, 15, 5, 59, "floor")
for side, plane, a1, a2 in (("north", OZ1, OX1, OX2), ("south", OZ2, OX1, OX2), ("west", OX1, OZ1, OZ2), ("east", OX2, OZ1, OZ2)):
    put = face(side, plane)
    for i, a in enumerate(range(a1, a2 + 1, 7)):
        for y in range(1, 10):
            put(a, y, 1, "foundation" if y < 2 else "accent")
    for a in range(a1, a2 + 1):
        if (a - a1) % 7:
            put(a, 5, 1, slab("trim", top=True))
            put(a, 9, 1, stairs("trim", opposite(side), top=True))
    for m in (a1 + 2, a1 + 9):
        for y1, y2 in ((2, 3), (7, 8)):
            for a in range(m, m + 4):
                for y in range(y1, y2 + 1):
                    put(a, y, 0, "glass_pane")
                put(a, y1 - 1, 1, slab("trim", top=True))
            for a in (m - 1, m + 4):
                put(a, y2, 1, None)
for tooth in range(3):                                            # Three teeth of a saw: glass to the north, sheet iron to the south
    z = OZ1 + tooth * 5
    d.box(OX1, 10, z, OX2, 11, z, lambda x, y, z: "accent" if x in (OX1, OX2) or (x - OX1) % 7 == 0 else "glass_pane")
    d.box(OX1 - 1, 12, z, OX2 + 1, 12, z, "roof")
    d.box(OX1 - 1, 12, z - 1, OX2 + 1, 12, z - 1, slab("roof", top=True)) if tooth else d.box(OX1 - 1, 12, z - 1, OX2 + 1, 12, z - 1, slab("roof", top=True))
    for i, y in enumerate((12, 11, 10)):
        d.box(OX1 - 1, y, z + 1 + i, OX2 + 1, y, z + 1 + i, stairs("roof", "north"))
        for x in (OX1, OX2):
            d.box(x, 10, z + 1 + i, x, y - 1, z + 1 + i, "wall") if y > 10 else None
    d.box(OX1 - 1, 10, z + 4, OX2 + 1, 10, z + 4, slab("roof")) if tooth < 2 else None
    d.box(OX1 + 1, 9, z + 4, OX2 - 1, 9, z + 4, "wood") if tooth < 2 else None
d.box(OX1 - 1, 10, OZ2, OX2 + 1, 10, OZ2, slab("roof"))
d.box(OX1 + 1, 9, OZ2 - 0, OX2 - 1, 9, OZ2, "wall")
for x, z in ((4, 48),):                                           # The chimney of the assay furnace
    d.box(x, 10, z, x, 15, z, "wall")
    d.set(x, 16, z, slab("trim"))

# The door to the yard, with a canopy; the workers' door to the north
for z in (57, 58):
    d.box(OX2, 1, z, OX2, 3, z, "air")
d.door(OX2, 1, 57, "west", hinge="right")
d.door(OX2, 1, 58, "west", hinge="left", open=True)
d.box(OX2, 3, 57, OX2, 3, 58, "glass_pane")
d.box(OX2 + 1, 4, 56, OX2 + 3, 4, 59, slab("trim", top=True))
for z in (56, 59):
    d.box(OX2 + 3, 1, z, OX2 + 3, 3, z, "trim_wall")
d.box(OX2 + 1, 0, 57, 18, 0, 58, "paving")
d.box(12, 1, OZ1 - 1, 12, 3, OZ1, "air")
d.door(12, 1, OZ1, "south")
d.set(12, 3, OZ1, "glass_pane")

d.box(3, 1, 53, 15, 4, 53, lambda x, y, z: "white_concrete" if y > 1 else "light_blue_terracotta")
d.box(8, 1, 53, 9, 3, 53, "air")
# The clerk behind his window counts heads
d.box(10, 1, 54, 10, 4, 56, lambda x, y, z: "wood" if y in (1, 4) else "glass_pane")
d.box(11, 1, 56, 13, 4, 56, lambda x, y, z: "wood" if y in (1, 4) else "glass_pane")
d.box(14, 1, 56, 14, 2, 56, "air")
d.box(15, 1, 56, 15, 4, 56, "wood")
d.box(14, 3, 56, 14, 4, 56, "wood")
d.set(10, 2, 55, "air")
d.box(11, 1, 55, 11, 1, 55, stairs("wood", "west", top=True))
d.set(12, 1, 55, stairs("wood", "east"))
d.box(13, 1, 54, 15, 2, 54, "bookshelf")
d.loot(12, 1, 54, "office", "south")
for z in (57, 58, 59):                                            # Pigeon holes for the time cards
    d.set(3, 2, z, "chiseled_bookshelf[facing=east]")
    d.set(3, 1, z, "wood")
d.box(5, 1, 59, 8, 1, 59, stairs("wood", "south"))
d.box(11, 0, 57, 15, 0, 58, "brown_terracotta")
# Up to the drawing office
d.flight(8, 1, 54, "west", 5, width=1, material="wood", under="wood")
d.box(3, 6, 55, 8, 6, 55, "wood_fence")
d.box(8, 6, 54, 8, 6, 54, "wood_fence")
# The wash room: a round trough, lockers, showers
shell(6, 50, 1, -1, 1.5, "smooth_quartz")
d.set(6, 1, 50, "smooth_quartz")
d.box(6, 2, 50, 6, 3, 50, "polished_basalt[axis=y]")
for x, z in ((5, 50), (7, 50), (6, 49), (6, 51)):
    d.set(x, 1, z, "water_cauldron[level=1]")
for x, z, side in ((5, 50, "west"), (7, 50, "east"), (6, 49, "north"), (6, 51, "south")):
    d.set(x, 2, z, f"tripwire_hook[facing={side}]")
for z in range(47, 52):
    d.box(15, 1, z, 15, 2, z, "cyan_terracotta" if z % 2 else "light_gray_concrete")
    d.set(14, 2, z, "stone_button[face=wall,facing=west]") if z % 2 else None
d.box(13, 1, 49, 13, 1, 51, stairs("wood", "east"))
for x in (3, 5, 7, 9):
    d.box(x, 1, 47, x, 2, 47, "white_stained_glass_pane") if x < 9 else None
for x in (4, 6):
    d.set(x, 4, 47, "iron_trapdoor[facing=north,half=top,open=false]")
for x, z in ((6, 50), (12, 50), (13, 57), (6, 57)):
    d.set(x, 4, z, LAMP)

# Upstairs: drawing boards under the north light, and the assayer's corner
d.box(3, 6, 51, 15, 8, 51, lambda x, y, z: "white_concrete" if y > 6 else "green_terracotta")
d.box(10, 6, 51, 11, 8, 51, "air")
for x, z in ((10, 54), (13, 54), (10, 57), (13, 57), (6, 58)):
    d.box(x, 6, z, x + 1, 6, z, stairs("wood", "north", top=True))
    d.box(x, 7, z, x + 1, 7, z, "wood_trapdoor[facing=south,half=bottom,open=false]")
    d.set(x, 6, z + 1, stairs("wood", "south"))
d.box(3, 6, 57, 3, 8, 59, "bookshelf")
d.loot(4, 6, 59, "books", "north")
d.box(15, 6, 59, 15, 7, 59, "barrel[facing=up]")
d.set(4, 6, 48, "blast_furnace[facing=south,lit=false]")
d.box(4, 7, 48, 4, 9, 48, "wall")
d.box(6, 6, 47, 14, 6, 47, stairs("quartz", "north", top=True))
for x, block in ((6, "brewing_stand"), (7, "raw_iron_block"), (9, "light_blue_candle[candles=3,lit=false]"), (10, "raw_copper_block"), (12, "green_candle[candles=2,lit=false]"), (13, "coal_block")):
    d.set(x, 7, 47, block)
d.box(8, 6, 49, 11, 6, 49, stairs("quartz", "south", top=True))
d.set(9, 7, 49, "comparator[facing=north]")
d.set(14, 6, 49, "cauldron")
d.loot(15, 6, 49, "medical", "west")

# ------------------------------------------------------------------------------------------------ Forecourt and fence

d.box(39, 1, 58, 43, 1, 62, "trim")                               # The first ladle, on a plinth
d.box(40, 2, 59, 42, 2, 61, "trim")
for x in (39, 43):
    for z in (58, 62):
        d.set(x, 2, z, slab("trim"))
ladle(41, 3, 60, 1.45, 3, "roof")
for x in (39, 43):
    d.set(x, 2, 60, "trim_wall")
    d.box(x, 3, 60, x, 5, 60, "trim_wall")
d.box(35 + 2, 0, 57, 45, 0, 62, "paving")
for x in (20, 22, 24):                                            # Bicycle racks
    d.box(x, 1, 59, x, 1, 61, BARS)


def fence_run(x1, z1, x2, z2):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if any(d.get(x, y, z) for y in (1, 2)):
                continue
            n = x if z1 == z2 else z
            if n % 6 == 0:
                d.box(x, 1, z, x, 3, z, "accent")
                d.set(x, 1, z, "foundation")
                d.set(x, 4, z, slab("trim"))
            else:
                d.set(x, 1, z, "wall")
                d.set(x, 2, z, "trim_wall")


fence_run(0, 63, 25, 63)
fence_run(37, 63, 62, 63)
fence_run(0, 0, 63, 0)
fence_run(0, 1, 0, 40)
fence_run(0, 44, 0, 62)
fence_run(63, 1, 63, 7)
fence_run(63, 11, 63, 63)
for x in (26, 36):                                                # The gate, under an iron arch
    d.box(x, 1, 63, x, 6, 63, "accent")
    d.set(x, 1, 63, "foundation")
    d.set(x, 7, 63, "trim")
    d.set(x, 8, 63, slab("trim"))
for x in range(27, 36):
    y = 7 + round(2.2 * math.sin(math.pi * (x - 26) / 10))
    d.set(x, y, 63, "polished_deepslate_slab[type=bottom]")
    d.set(x, y - 1, 63, "nether_brick_fence")
d.set(31, 9, 63, "yellow_concrete")
d.tree(48, 1, 60, 5)
d.tree(60, 1, 60, 4)

# ------------------------------------------------------------------------------------------------ The works railway

d.box(39, 0, 22, 62, 0, 24, "gravel")
d.box(39, 1, 23, 62, 1, 23, "rail[shape=east_west]")
d.box(42, 1, 22, 48, 1, 24, "polished_deepslate_slab[type=top]")   # A tank engine, cab to the west
for x in (43, 45, 47):
    for z in (22, 24):
        d.set(x, 1, z, "grindstone[face=wall,facing=north]")
d.box(44, 2, 22, 48, 3, 24, "green_concrete")
d.box(44, 4, 23, 48, 4, 23, "green_concrete")
for z, side in ((22, "south"), (24, "north")):
    d.box(44, 4, z, 48, 4, z, stairs("green_concrete", side))
d.box(49, 2, 23, 49, 3, 23, STEEL)
d.box(48, 5, 23, 48, 6, 23, "polished_blackstone_wall")
d.set(46, 5, 23, "waxed_copper_bulb[lit=false]")
d.box(41, 2, 22, 43, 5, 24, "green_concrete")
d.box(41, 2, 23, 42, 4, 23, "air")
for z in (22, 24):
    d.box(42, 4, z, 42, 4, z, "air")
d.box(40, 6, 21, 44, 6, 25, slab("polished_deepslate"))
d.set(43, 3, 23, "blast_furnace[facing=west,lit=false]")
d.box(49, 1, 22, 49, 1, 24, stairs("red_concrete", "west"))
d.set(41, 1, 23, "polished_deepslate_slab[type=top]")
d.box(50, 1, 23, 51, 1, 23, "polished_deepslate_slab[type=top]")
for x in (53, 58):
    d.box(x - 1, 1, 23, x + 2, 1, 23, "polished_deepslate_slab[type=top]")
    ladle(x, 2, 23, 1.45, 2, "polished_blackstone_bricks", "blackstone" if x == 53 else None)
for z in (13, 15):
    d.box(23, 1, z, 27, 1, z, "roof")
d.box(23, 1, 14, 27, 1, 14, "roof")
d.box(23, 2, 14, 27, 2, 14, "roof")
for up, r in enumerate((2.3, 1.8, 1.2, 0.5)):
    shell(38, 14, 1 + up, r - 1, r, STEEL if up else IRON)

d.loot(39, 43, 35, "treasure", "west")                            # Left on the charging deck, forty metres up
d.loot(61, 9, 7, "warehouse", "west")
d.loot(13, 25, 5, "tools", "south")
d.set(39, 43, 34, "barrel[facing=up]")

d.save()
