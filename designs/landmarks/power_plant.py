"""A coal power plant: two cooling towers, a turbine hall like a cathedral, and a chimney to find your way home by.

  North   cooling tower with a stair round it to the rim | the drained tower, where people lived | coal yard
  Middle  turbine hall, three machines on an upper floor | stair tower | boiler house, two furnaces, coal bunkers
  South   switchyard and pylons | transformers | control building with its glass ceiling | filters and chimney
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("power_plant", "Power plant", entrance=36)

WHITE, PALE, GREY, STEEL = "white_concrete", "light_gray_concrete", "gray_concrete", "polished_deepslate"
LAMP = "redstone_lamp"
BARS = "iron_bars"
RUST = "waxed_exposed_copper_bars"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"
INSULATOR = "cinnabar_brick_wall"
TUBE = "polished_basalt"


def wire(axis):
    return f"iron_chain[axis={axis}]"


def face(side, plane):
    """A pen for one façade: put(along, layer, out, block), where out 0 is the plane and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    """The directions of lower and higher `along` on this façade."""
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def tall_window(side, plane, a1, a2, y1, y2, arch=True, sill=True, mullions=True):
    """A deep window through two skins: the opening in the outer skin (plane), the glass in the inner one."""
    put = face(side, plane)
    low, high = ends(side)
    middle, half = (a1 + a2) / 2, (a2 - a1 + 1) / 2
    for a in range(a1, a2 + 1):
        crown = y2 if not arch else round(y2 - half + math.sqrt(max(0, half ** 2 - (a - middle) ** 2)))
        for y in range(y1, crown + 1):
            put(a, y, 0, "air")
            bar = mullions and ((y - y1) % 5 == 4 or a2 - a1 >= 5 and a in (a1 + (a2 - a1) // 2 - 1, a2 - (a2 - a1) // 2 + 1) and y < y2 - 1)
            put(a, y, -1, BARS if bar else "glass_pane")
        if arch and crown < y2 and half >= 2:
            put(a, crown, 0, stairs("trim", low if a < middle else high, top=True))
        if sill:
            put(a, y1 - 1, 0, "trim")
            put(a, y1 - 1, 1, slab("trim", top=True))


def cornice(side, plane, a1, a2, y, material="trim"):
    put = face(side, plane)
    for a in range(a1, a2 + 1):
        put(a, y, 1, stairs(material, opposite(side), top=True))


def shell(cx, cz, y, inner, outer, block):
    """One ring of a round wall: every block whose middle lies between these distances."""
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(x - cx, z - cz) <= outer:
                d.set(x, y, z, block)


def pipe(x1, y1, z1, x2, y2, z2, block):
    """A pipe along one axis, with a flange now and then."""
    d.line(x1, y1, z1, x2, y2, z2, block)


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 79, 0, 79, "paving")
d.box(1, 0, 1, 78, 0, 78, "cobbles")
d.box(0, 0, 29, 79, 0, 30, "road")
d.box(56, 0, 1, 56, 0, 30, "road")
d.box(47, 0, 63, 57, 0, 79, "road")
d.box(53, 0, 55, 78, 0, 62, "road")
d.box(58, 0, 63, 78, 0, 78, "grass")
d.box(30, 0, 64, 43, 0, 78, "grass")
d.box(33, 0, 64, 38, 0, 79, "paving")
d.box(1, 0, 62, 28, 0, 78, "gravel")

# ------------------------------------------------------------------------------------------------ Cooling towers

RIM = 54


def girth(y):
    """The radius of a tower at this height: wide feet, a waist two thirds up, a lip that opens again."""
    return math.sqrt(7.9 ** 2 + ((y - 40) * (0.27 if y < 40 else 0.36)) ** 2)


def cooling_tower(cx, cz):
    foot = girth(5)
    shell(cx, cz, 0, -1, foot + 1.3, "paving")
    for k in range(18):
        a = math.tau * k / 18
        for turn in (-1, 1):
            b = a + turn * math.tau / 36
            d.line(round(cx + (foot + 0.4) * math.cos(a)), 1, round(cz + (foot + 0.4) * math.sin(a)),
                   round(cx + (foot - 0.2) * math.cos(b)), 5, round(cz + (foot - 0.2) * math.sin(b)), "trim")
    for y in range(5, RIM + 1):
        block = "paving_2" if y in (5, 6, 22, 40, RIM - 1) else "paving"
        shell(cx, cz, y, girth(y) - 0.95, girth(y) + 0.25, block)
    shell(cx, cz, 5, foot - 1.0, foot + 1.0, "trim")
    shell(cx, cz, RIM, girth(RIM) - 1, girth(RIM) + 1.4, "paving")


def round_stair(cx, cz, start, floor=0):
    """Steps of half a block, winding up the outside of a tower from this angle to its rim."""
    path, angle = [], start

    def tread(x, z):
        if (x, z) in path[-8:]:                                   # The tower narrows, so the path sometimes doubles back
            while path[-1] != (x, z):
                path.pop()
        else:
            path.append((x, z))

    while len(path) <= 2 * (RIM - floor) + 1:
        r = girth(max(5, floor + len(path) / 2)) + 1.15
        x, z = round(cx + r * math.cos(angle)), round(cz + r * math.sin(angle))
        if path and x != path[-1][0] and z != path[-1][1]:        # Never cut a corner: the block on the outer side first
            tread(*max((x, path[-1][1]), (path[-1][0], z), key=lambda at: math.hypot(at[0] - cx, at[1] - cz)))
        tread(x, z)
        angle += 0.01
    trail = [(x, z, 2 * floor + 1 + i) for i, (x, z) in enumerate(path)]
    steps = {(x, z) for x, z, _ in trail}
    for x, z, h in trail:
        y = (h - 1) // 2
        for up in range(1, 4):
            if d.get(x, y + up, z):
                d.clear(x, y + up, z, x, y + up, z)
        d.set(x, y, z, slab("paving", top=h % 2 == 0))
        if y <= 5:
            for under in range(1, y):
                d.set(x, under, z, "paving_2")
    for x, z, h in trail:
        y = (h - 1) // 2
        for dx, dz in SIDES.values():
            ox, oz = x + dx, z + dz
            if (ox, oz) not in steps and math.hypot(ox - cx, oz - cz) > math.hypot(x - cx, z - cz) and 0 <= ox <= 79 and 0 <= oz <= 79:
                for up in (0, 1):
                    if d.get(ox, y + up, oz) is None:
                        d.set(ox, y + up, oz, RUST)
    return trail


A, B = (14, 15), (42, 15)
cooling_tower(*A)
cooling_tower(*B)

# ------------------------------------------------------------------------------------------------ Turbine hall

HALL = (3, 32, 52, 51)
PIERS = [3, 11, 19, 27, 35, 43, 51]
EAVES = 21


def vault(x1, x2, z1, z2, y, rise, block="roof"):
    """A roof like a flat barrel along x. Returns the height of its top above each z."""
    middle, half = (z1 + z2) / 2, (z2 - z1) / 2 + 0.5
    radius = (half ** 2 + rise ** 2) / (2 * rise)
    halves = {z: round(2 * (math.sqrt(radius ** 2 - (z - middle) ** 2) - radius + rise)) for z in range(z1, z2 + 1)}
    for z, h in halves.items():
        outer = halves.get(z - 1 if z < middle else z + 1, 0)
        low = min(min(h, outer) // 2 - (1 if h % 2 else 0), h // 2 - 1)
        for up in range(max(0, low), h // 2):
            d.box(x1, y + up, z, x2, y + up, z, block)
        if h % 2:
            d.box(x1, y + h // 2, z, x2, y + h // 2, z, slab(block))
            d.box(x1, y + max(0, h // 2 - 1), z, x2, y + max(0, h // 2 - 1), z, block)
    return halves


d.box(3, 0, 32, 52, 0, 51, "foundation")
d.box(5, 0, 34, 50, 0, 49, lambda x, y, z: "polished_andesite" if (x // 2 + z // 2) % 2 else "smooth_stone")
d.walls(4, 1, 33, 51, EAVES + 1, 50, lambda x, y, z: "cyan_terracotta" if 7 <= y <= 8 else "accent")
d.walls(3, 1, 32, 52, EAVES, 51, "wall")
d.walls(3, 1, 32, 52, 1, 51, "foundation")
d.walls(3, 6, 32, 52, 6, 51, "accent")
d.box(5, 6, 34, 50, 6, 49, "polished_diorite")

ROOF = vault(2, 53, 31, 52, EAVES + 1, 6)


def under_roof(z):
    return EAVES + 1 + ROOF[z] // 2 - 1


for x in (3, 4, 51, 52):
    for z in range(32, 52):
        d.box(x, EAVES + 1, z, x, under_roof(z) - 1, z, "wall" if x in (3, 52) else WHITE)

for side, plane in (("north", 32), ("south", 51)):
    put = face(side, plane)
    for p in PIERS:
        for a in (p, p + 1):
            for y in range(1, EAVES):
                put(a, y, 1, "foundation" if y < 3 else "accent")
            put(a, EAVES, 1, "trim")
            put(a, 6, 2, stairs("trim", opposite(side), top=True)) if side == "north" else None
            put(a, 7, 2, slab("trim")) if side == "north" else None
    for p in PIERS[:-1]:
        cornice(side, plane, p + 2, p + 7, EAVES)
        tall_window(side, plane, p + 2, p + 7, 9, 19)
        for a in (p + 3, p + 6):
            for w in (0,):
                tall_window(side, plane, a, a, 2, 4, arch=False, mullions=False)
                put(a, 5, 0, "trim")

# The lantern along the ridge
top = EAVES + 1 + 5
d.clear(8, EAVES + 1, 39, 47, top + 3, 44)
for z in (39, 44):
    d.box(8, top - 1, z, 47, top, z, "roof")
    d.box(8, top + 1, z, 47, top + 2, z, lambda x, y, z: "roof" if (x - 8) % 6 in (0,) or x == 47 else "glass_pane")
for x in (8, 47):
    d.box(x, top - 1, 39, x, top + 2, 44, "roof")
for z, y, half in ((39, top + 3, True), (40, top + 4, False), (41, top + 4, False)):
    for zz in (z, 83 - z):
        d.box(7, y, zz, 48, y, zz, slab("roof", top=half))

# The west end: one enormous window over the great door
west = face("west", 3)
for a in (32, 33, 50, 51):
    for y in range(1, EAVES + 2):
        west(a, y, 1, "foundation" if y < 3 else "accent")
    west(a, EAVES + 2, 1, slab("trim"))
for a in (36, 47):
    for y in range(1, 20):
        west(a, y, 1, "foundation" if y < 3 else "accent")
    west(a, 20, 1, slab("trim"))
tall_window("west", 3, 38, 45, 9, 23)
cornice("west", 3, 34, 35, 6)
cornice("west", 3, 48, 49, 6)
d.box(2, 7, 37, 2, 7, 46, slab("trim"))
d.box(2, 6, 37, 2, 6, 46, stairs("trim", "east", top=True))
d.box(3, 1, 39, 3, 5, 44, "air")
d.box(4, 1, 39, 4, 5, 44, "air")

# ------------------------------------------------------------------------------------------------ Boiler house

BH = (56, 32, 78, 54)
LEVELS = (6, 12, 18, 24)
d.box(56, 0, 32, 78, 0, 54, "foundation")
d.box(58, 0, 34, 76, 0, 52, "paving_2")
d.walls(57, 1, 33, 77, 36, 53, "accent")
d.walls(56, 1, 32, 78, 36, 54, "wall")
d.walls(56, 1, 32, 78, 2, 54, "foundation")
d.box(58, 36, 34, 76, 36, 52, "flat_roof")
# The bunker bay stands higher
d.walls(56, 37, 32, 78, 43, 41, "wall")
d.walls(57, 36, 33, 77, 43, 40, "accent")
d.clear(58, 36, 34, 76, 42, 39)
d.box(57, 43, 33, 77, 43, 40, "flat_roof")
d.walls(56, 44, 32, 78, 44, 41, slab("trim"))
d.walls(56, 37, 41, 78, 37, 54, lambda x, y, z: "wall" if z > 41 else None)
d.walls(56, 38, 42, 78, 38, 54, lambda x, y, z: slab("trim") if z > 42 else None)

BH_X, BH_Z = [56, 61, 66, 71, 76], [32, 37, 42, 47, 52]
for side, plane, marks in (("north", 32, BH_X), ("south", 54, BH_X), ("east", 78, BH_Z)):
    put = face(side, plane)
    first, last = marks[0], marks[-1] + 2
    high = 43 if side == "north" else 36
    for m in marks:
        for a in range(m, m + 3):
            if a > last:
                continue
        a1, a2 = (m, m + 1) if m == marks[0] else (m + 1, m + 2) if m == marks[-1] else (m + 1, m + 1)
        for a in range(a1, a2 + 1):
            peak = 43 if side == "east" and a <= 41 else high
            for y in range(1, peak + 2):
                put(a, y, 1, "foundation" if y < 4 else "trim" if y >= peak else "accent")
            put(a, peak + 2, 1, slab("trim"))
    for i, m in enumerate(marks[:-1]):
        a1 = m + 2
        a2 = marks[i + 1] + (0 if i < len(marks) - 2 else 0)
        for y1, y2 in ((8, 28),):
            tall_window(side, plane, a1, a2, y1, y2)
        tall_window(side, plane, a1, a2, 31, 33, arch=False)
        cornice(side, plane, a1, a2, 36)
        if side == "north" or side == "east" and a2 <= 41:
            for a in range(a1, a2 + 1):
                for y in (38, 39, 40, 41):
                    put(a, y, 0, stairs("roof", opposite(side), top=True))   # Louvres
            cornice(side, plane, a1, a2, 43)

# ------------------------------------------------------------------------------------------------ Stair tower between them

d.box(53, 0, 35, 55, 0, 48, "paving_2")
d.box(52, 1, 34, 56, 41, 34, "wall")
d.box(52, 1, 49, 56, 41, 49, "wall")
d.box(52, 22, 34, 52, 41, 49, "wall")
d.box(56, 37, 34, 56, 41, 49, "wall")
d.box(52, 41, 34, 56, 41, 49, "flat_roof")
d.walls(52, 42, 34, 56, 42, 49, slab("trim"))
for z, side in ((34, "north"), (49, "south")):
    d.box(54, 3, z, 54, 39, z, lambda x, y, z: "trim" if y % 6 == 0 else "glass_pane")


def link_floor(level):
    if level in (6, 18, 30):
        d.box(53, level, 43, 55, level, 48, "smooth_stone")
    else:
        d.box(53, level, 35, 55, level, 36, "smooth_stone")


for level in (6, 12, 18, 24, 30, 36):
    link_floor(level)
d.box(53, 36, 37, 54, 36, 48, "smooth_stone")
d.box(55, 36, 43, 55, 36, 48, "smooth_stone")
for i, level in enumerate((0, 6, 12, 18, 24, 30)):
    if i % 2 == 0:
        d.flight(53, level + 1, 37, "south", 6, material="polished_andesite", under="polished_andesite")
    else:
        d.flight(55, level + 1, 42, "north", 6, material="polished_andesite", under="polished_andesite")
for level in (0, 6, 12, 18, 24, 30):
    for i in range(6):
        z = 37 + i
        d.box(54, level + 1, z, 54, level + 6, z, BARS)

# ------------------------------------------------------------------------------------------------ Coal conveyor

for z in range(4, 34):
    y = z - 2                                                     # The layer of the step at this z
    if y > 30:
        y = 30
    d.box(59, y - 1, z, 64, y + 5, z, "roof")
    d.box(60, y + 1, z, 63, y + 4, z, "air")
    if z < 32:
        d.clear(60, y + 1, z, 63, y + 4, z)
        for x in (59, 64):
            if z % 4 != 0:
                d.set(x, y + 2, z, "glass_pane")
                d.set(x, y + 3, z, "glass_pane")
        for x in (58, 65):
            d.set(x, y + 5, z, slab("roof", top=True))
for z in (10, 17, 24):
    y = z - 4
    for x in (59, 64):
        d.box(x, 1, z, x, y, z, "accent")
        d.box(x, 1, z, x, 1, z, "foundation")
    for yy in range(3, y, 4):
        d.box(60, yy, z, 63, yy, z, "trim")

# The transfer house at its foot, and the mouth into the bunkers at its head
d.box(57, 0, 1, 66, 0, 9, "foundation")
d.walls(57, 1, 1, 66, 7, 9, "wall")
d.walls(57, 1, 1, 66, 1, 9, "foundation")
d.box(58, 1, 2, 65, 7, 8, "air")
for z in range(2, 9):
    y = z - 2
    if y >= 1:
        d.box(59, 1, z, 59, y, z, "accent")
        d.box(64, 1, z, 64, y, z, "accent")
        d.box(60, 1, z, 63, y, z, "accent")
for z in range(4, 10):                                            # The gallery grows out of the roof
    for x in range(60, 64):
        for y in range(z - 1, z + 3):
            d.set(x, y, z, "air")
for x1, x2 in ((57, 58), (65, 66)):
    d.box(x1, 8, 1, x2, 8, 9, "flat_roof")
d.box(59, 8, 1, 64, 8, 5, "flat_roof")
d.walls(57, 8, 1, 66, 8, 9, lambda x, y, z: None if 59 <= x <= 64 and z == 9 else "trim")
for z in (3, 6):
    d.box(66, 3, z, 66, 4, z, "glass_pane")
for x in (59, 61, 63):
    d.box(x, 3, 1, x, 5, 1, "glass_pane")
    d.set(x, 2, 0, slab("trim", top=True))
d.box(57, 1, 3, 57, 3, 4, "air")
d.flight(62, 1, 3, "south", 30, width=1, material="polished_andesite", under="polished_andesite")
for z in range(3, 33):                                            # The belt, still loaded
    y = z - 2
    d.set(62, y, z, stairs("polished_andesite", "south"))
    d.set(63, y, z, stairs("polished_andesite", "south"))
    if y > 1:
        d.set(63, y - 1, z, "polished_andesite")
    d.clear(63, y + 1, z, 63, y + 4, z)
    for x in (60, 61):
        d.set(x, y, z, GREY)
        d.set(x, y + 1, z, "coal_block" if (x * 3 + z * 7) % 5 < 2 else "black_carpet")

# ------------------------------------------------------------------------------------------------ Chimney

CX, CZ, TOP = 67, 69, 92


def flue(y):
    return 4.4 - 1.2 * min(1, max(0, y - 9) / (TOP - 14))


shell(CX, CZ, 0, -1, 6.6, "foundation")
for y in range(1, 10):
    shell(CX, CZ, y, 3.4, 5.6 if y < 9 else 6.2, "foundation" if y < 3 else "trim" if y in (8, 9) else "accent")
for y in range(10, TOP + 1):
    r = flue(y)
    band = 62 <= y < TOP - 3
    block = ("red_concrete" if (y - 62) // 7 % 2 == 0 else WHITE) if band else "trim" if y % 18 == 10 or y >= TOP - 3 else "wall"
    shell(CX, CZ, y, r - 1.2, r + (1.0 if y in (TOP - 3, TOP - 2) else 0.3), block)
RUNGS = CZ + 5
d.box(CX - 1, 1, RUNGS, CX + 1, 9, RUNGS + 2, "air")
for y in range(1, TOP - 4):
    for z in range(CZ + 3, RUNGS):
        d.set(CX, y, z, d.get(CX - 1, y, CZ + 3) if y >= 10 and d.get(CX - 1, y, CZ + 3) else "accent")
    d.set(CX, y, RUNGS, "ladder[facing=south]")
    if y > 3 and not 9 <= y <= 12:
        d.set(CX - 1, y, RUNGS, BARS)
        d.set(CX + 1, y, RUNGS, BARS)


def crow_nest(y):
    """A ring of grating round the chimney with a hole for the ladder."""
    outer = flue(y) + 2.35
    for x in range(CX - 9, CX + 10):
        for z in range(CZ - 9, CZ + 10):
            r = math.hypot(x - CX, z - CZ)
            if flue(y) - 1.2 < r <= outer and (x, z) != (CX, RUNGS):
                if d.get(x, y, z) in (None, BARS):
                    d.set(x, y, z, GRATING)
                if d.get(x, y + 1, z) == BARS:
                    d.clear(x, y + 1, z, x, y + 3, z)
            if outer < r <= outer + 1 and d.get(x, y, z) is None:
                d.set(x, y, z, BARS)
                d.set(x, y + 1, z, BARS)
    shell(CX, CZ, y - 1, flue(y), flue(y) + 1.0, lambda x, y, z: d.get(x, y, z) or slab("trim", top=True))


for y in (31, 61, TOP - 5):
    crow_nest(y)
    d.set(CX, y, RUNGS, "ladder[facing=south]")
for x, z in ((CX - 2, CZ), (CX + 2, CZ), (CX, CZ - 2)):
    d.box(x, TOP + 1, z, x, TOP + 3, z, "lightning_rod[facing=up]")
# The soot door
d.box(CX - 6, 1, CZ, CX - 4, 2, CZ, "air")
d.box(CX - 6, 0, CZ, CX - 4, 0, CZ, "foundation")
shell(CX, CZ, 0, -1, 3.4, "blackstone")

# ------------------------------------------------------------------------------------------------ Round the first tower

round_stair(*A, math.pi / 2 - 0.12)
for x in range(0, 29):
    for z in range(0, 30):
        r = math.hypot(x - A[0], z - A[1])
        if girth(RIM) + 0.4 < r <= girth(RIM) + 1.4 and d.get(x, RIM, z) == "paving":
            d.set(x, RIM + 1, z, "trim_wall")


def basin(cx, cz, depth, fill):
    radius = girth(5) - 1.6
    for y in range(depth, 1):
        shell(cx, cz, y, radius, radius + 1.1, "foundation")
    shell(cx, cz, 1, radius, radius + 1.1, slab("trim"))
    for y in range(depth, 1):
        shell(cx, cz, y, -1, radius, "foundation" if y == depth else fill if y < 0 else "air")


basin(*A, -3, "water")
cx, cz = A
d.box(cx - 11, 0, cz, cx + 11, 0, cz, slab("paving", top=True))
d.box(cx, 0, cz - 11, cx, 0, cz + 11, slab("paving", top=True))
for x, z in ((cx - 6, cz), (cx + 6, cz), (cx, cz - 6), (cx, cz + 6)):
    d.box(x, -2, z, x, -1, z, "foundation")
for i in range(-11, 12):
    if abs(i) > 11 - 1:
        d.clear(cx + i, 1, cz, cx + i, 1, cz)
        d.clear(cx, 1, cz + i, cx, 1, cz + i)
shell(cx, cz, 0, -1, 3.3, "paving")
for y in range(-2, 0):
    shell(cx, cz, y, -1, 2.3, "foundation")
for y in range(1, 9):
    shell(cx, cz, y, -1, 1.2, "cyan_terracotta" if y not in (2, 7) else "iron_block")
for k in range(8):                                               # Spray pipes
    a = math.tau * k / 8
    for r in range(1, 12):
        x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
        if math.hypot(x - cx, z - cz) <= girth(8) - 0.8:
            d.set(x, 8, z, "cyan_terracotta")
            if r % 3 == 1 and r > 2:
                d.set(x, 7, z, "lightning_rod[facing=down]")
for y in (8,):
    shell(cx, cz, y, 6.4, 7.4, "cyan_terracotta")

# ------------------------------------------------------------------------------------------------ The turbines

TEAL, NAVY, CREAM = "cyan_concrete", "blue_concrete", "white_terracotta"


def drum(x1, x2, cy, cz, radius, block, half=None, inner=-1):
    """A cylinder that lies along x. `half` keeps only the lower or the upper part."""
    for y in range(math.floor(cy - radius), math.ceil(cy + radius) + 1):
        for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
            r = math.hypot(y - cy, z - cz)
            if inner < r <= radius and (half is None or (y < cy) == (half == "lower")):
                d.box(x1, y, z, x2, y, z, block)
            elif radius < r and inner < 0 and block.endswith("concrete") and half != "lower" and y > cy:
                # Stairs round off the shoulders
                side = "south" if z < cz else "north"
                if math.hypot(y - 1 - cy, z - cz) <= radius and math.hypot(y - cy, z + SIDES[side][1] - cz) <= radius:
                    d.box(x1, y, z, x2, y, z, stairs(block, side))


def machine(x, open_casing=False):
    """A turbine and its generator, twelve long, on the upper floor. West to east: exciter, generator, turbine, valves."""
    y, z = 9.5, 41.5
    d.box(x - 1, 6, 38, x + 12, 6, 45, "smooth_stone")
    d.box(x, 7, 39, x + 11, 7, 44, PALE)
    d.box(x + 1, 7, 38, x + 4, 7, 45, slab("light_gray_concrete"))
    drum(x, x, y, z, 1.6, STEEL)
    drum(x + 1, x + 4, y, z, 2.6, "light_blue_terracotta" if x % 2 else "light_gray_concrete")
    for xx in (x + 1, x + 4):
        drum(xx, xx, y, z, 2.6, NAVY)
    d.box(x + 2, 12, 41, x + 3, 12, 42, slab("gray_concrete"))
    drum(x + 5, x + 5, y, z, 1.0, "iron_block")
    d.box(x + 5, 11, 41, x + 5, 11, 42, GRATING)
    d.set(x + 5, 8, 41, STEEL)
    d.set(x + 5, 8, 42, STEEL)
    half = "lower" if open_casing else None
    drum(x + 6, x + 9, y, z, 3.6, TEAL, half)
    drum(x + 10, x + 11, y, z, 2.6, TEAL, half)
    if open_casing:
        drum(x + 6, x + 11, y, z, 2.3, "air")
        d.box(x + 6, 9, 38, x + 9, 9, 38, "iron_block")
        d.box(x + 6, 9, 45, x + 9, 9, 45, "iron_block")
        d.box(x + 5, 9, 41, x + 11, 10, 42, "iron_block")
        for i, r in ((6, 2.6), (8, 2.6), (10, 1.6)):
            for yy in range(6, 14):
                for zz in range(37, 47):
                    if 1.0 < math.hypot(yy - y, zz - z) <= r + 0.4 and yy >= 8:
                        d.set(x + i, yy, zz, "waxed_copper_grate")
    else:
        d.box(x + 6, 9, 38, x + 9, 9, 38, "iron_block")          # The flange where the two halves meet
        d.box(x + 6, 9, 45, x + 9, 9, 45, "iron_block")
        drum(x + 7, x + 7, y, z, 3.6, "iron_block")
        drum(x + 7, x + 7, y, z, 2.7, TEAL)
        for zz in (40, 43):                                      # Cross-over pipes from the high to the low pressure side
            d.box(x + 8, 13, zz, x + 8, 14, zz, PALE)
            d.box(x + 8, 14, zz, x + 11, 14, zz, PALE)
            d.box(x + 11, 12, zz, x + 11, 14, zz, PALE)
    for zz in (39, 44):                                          # Stop valves with their hand wheels
        d.set(x + 11, 8, zz, "iron_block")
        d.set(x + 11, 9, zz, "red_concrete")
        d.set(x + 11, 10, zz, "lightning_rod[facing=up]")


UNITS = (8, 22, 37)
for n, x in enumerate(UNITS):
    machine(x, open_casing=n == 2)
    d.box(x + 12, 7, 41, x + 12, 9 if n == 2 else 12, 41, "ladder[facing=east]")

# Openings in the floor on the north side, so that one sees the pipes below
for x1, x2 in ((8, 18), (23, 33), (38, 47)):
    d.clear(x1, 6, 36, x2, 6, 37)
    d.walls(x1 - 1, 7, 35, x2 + 1, 7, 38, lambda x, y, z: BARS if d.get(x, y, z) is None else None)
d.clear(5, 6, 39, 6, 6, 44)                                       # The hatch over the loading bay
d.box(7, 7, 38, 7, 7, 45, BARS)
d.box(5, 7, 38, 6, 7, 38, BARS)
d.box(5, 7, 45, 6, 7, 45, BARS)
for x in (20, 21, 35, 36):                                        # A dark border to each machine's island
    d.box(x, 6, 38, x, 6, 45, "polished_andesite")
d.box(5, 6, 46, 50, 6, 46, "cyan_terracotta")
d.box(5, 6, 49, 50, 6, 49, "cyan_terracotta")

# Gauge boards beside each machine
for x in UNITS:
    d.box(x + 1, 7, 34, x + 6, 9, 34, CREAM)
    for i in range(1, 7):
        d.set(x + i, 8, 35, "polished_blackstone_button[face=wall,facing=south]" if i % 2 else "lever[face=wall,facing=south]")
        if i % 3 == 1:
            d.set(x + i, 9, 34, "observer[facing=south]")
    d.box(x + 1, 10, 34, x + 6, 10, 34, slab("polished_deepslate"))

# The crane that lifts the last machine's casing
for z in (34, 49):
    d.box(5, 17, z, 50, 17, z, STEEL)
    for p in PIERS[1:-1]:
        d.box(p, 16, z, p + 1, 16, z, stairs("polished_deepslate", "north" if z == 34 else "south", top=True))
    d.box(5, 18, z, 50, 18, z, "rail[shape=east_west]")
d.box(5, 17, 48, 50, 17, 48, GRATING)                             # The walk along the crane rail
d.box(5, 18, 47, 50, 18, 47, BARS)
d.box(5, 17, 47, 50, 17, 47, GRATING)
HOOK = 44
for x in (HOOK - 2, HOOK + 1):
    d.box(x, 19, 34, x, 19, 49, "yellow_concrete")
    d.box(x, 18, 35, x, 18, 46, stairs("yellow_concrete", "west" if x < HOOK else "east", top=True))
d.box(HOOK - 1, 19, 34, HOOK, 19, 49, GRATING)
d.box(HOOK - 2, 20, 35, HOOK - 2, 20, 46, BARS)
d.box(HOOK + 1, 20, 35, HOOK + 1, 20, 46, BARS)
d.box(HOOK - 1, 20, 40, HOOK, 21, 43, GREY)
d.box(HOOK - 1, 20, 41, HOOK, 20, 42, "iron_block")
d.clear(HOOK - 2, 18, 47, HOOK + 1, 18, 47)
for x in (HOOK - 1, HOOK):
    d.box(x, 16, 41 if x == HOOK else 42, x, 18, 41 if x == HOOK else 42, wire("y"))
d.clear(HOOK - 3, 18, 47, HOOK - 3, 18, 47)
# The casing hangs on its chains, a shell open below
for y in range(13, 16):
    for z in range(37, 47):
        r = math.hypot(y - 11.5, z - 41.5)
        if 2.4 < r <= 3.7:
            d.box(HOOK - 2, y, z, HOOK + 1, y, z, TEAL)
d.box(HOOK - 2, 12, 38, HOOK + 1, 12, 38, "iron_block")
d.box(HOOK - 2, 12, 45, HOOK + 1, 12, 45, "iron_block")
d.box(HOOK - 1, 16, 41, HOOK, 16, 42, STEEL)
# The crane driver's cabin, hung under the bridge
d.box(HOOK - 2, 15, 35, HOOK + 1, 15, 37, "yellow_concrete")
d.walls(HOOK - 2, 16, 35, HOOK + 1, 17, 37, "glass_pane")
for x in (HOOK - 2, HOOK + 1):
    for z in (35, 37):
        d.box(x, 16, z, x, 18, z, "yellow_concrete")
d.set(HOOK - 1, 16, 36, stairs("gray_concrete", "north"))
d.set(HOOK, 16, 36, "lever[face=floor,facing=south]")
d.box(HOOK, 16, 35, HOOK, 19, 35, "ladder[facing=south]")
d.box(HOOK, 16, 34, HOOK, 19, 34, STEEL)

# Rotor blades and tools laid out on the floor beside the open machine
d.box(38, 7, 47, 41, 7, 47, log("wood_beam", "x"))
d.box(38, 8, 47, 41, 8, 47, "waxed_copper_grate")
d.set(43, 7, 48, "crafting_table")
d.set(44, 7, 48, "anvil[facing=east]")
d.loot(45, 7, 49, "tools", "north")
d.set(46, 7, 49, "barrel[facing=up]")

# Up from the ground floor
d.flight(14, 1, 48, "east", 6, width=2, material="polished_andesite", under="polished_andesite")
d.clear(14, 6, 48, 18, 6, 49)
d.box(13, 7, 47, 19, 7, 47, BARS)
d.box(13, 7, 48, 13, 7, 49, BARS)

# ------------------------------------------------------------------------------------------------ Under the machines

for n, x in enumerate(UNITS):
    a, b = x + 1, x + 10
    for y in range(1, 6):                                        # The condenser: a boiler-shaped box with bolted ends
        inset = 1 if y in (1, 5) else 0
        d.box(a, y, 39 + inset, b, y, 44 - inset, "green_terracotta")
    for xx in (a, b):
        for y in range(1, 6):
            inset = 1 if y in (1, 5) else 0
            d.box(xx, y, 39 + inset, xx, y, 44 - inset, "waxed_weathered_copper")
    for xx in (a + 3, a + 6):
        for y in range(1, 6):
            inset = 1 if y in (1, 5) else 0
            d.box(xx, y, 39 + inset, xx, y, 44 - inset, GREY)
    d.set(a - 1, 2, 41, "lever[face=wall,facing=west]")
    # Cooling water, as thick as a man is tall, in from the towers and back
    for xx in (a, b - 1):
        d.box(xx, 2, 34, xx + 1, 3, 38, NAVY)
        d.box(xx, 2, 36, xx + 1, 3, 36, "iron_block")
        d.box(xx, 2, 31, xx + 1, 3, 33, NAVY)
        d.box(xx, 1, 31, xx + 1, 1, 31, "foundation")
        d.box(xx, 4, 36, xx, 4, 36, "lightning_rod[facing=up]")
        d.set(xx + 1, 4, 36, "red_concrete")
    # Feed pumps between them
    m = a + 4
    d.box(m, 1, 35, m + 1, 1, 36, "smooth_stone")
    d.box(m, 2, 35, m, 2, 36, "green_concrete")
    d.box(m + 1, 2, 35, m + 1, 2, 36, "iron_block")
    d.box(m, 3, 35, m, 5, 35, "red_terracotta")
for z, block in ((34, "red_terracotta"), (35, "yellow_terracotta")):  # Steam and condensate mains under the ceiling
    d.box(5, 5, z, 50, 5, z, block)
    for x in range(8, 50, 7):
        d.set(x, 5, z, "iron_block")
d.box(5, 5, 46, 50, 5, 46, "light_blue_terracotta")
for x in range(6, 50, 6):
    d.set(x, 5, 47, LAMP)
# The loading bay with its flat wagon
d.box(0, 0, 41, 8, 0, 42, "paving_2")
d.box(0, 1, 41, 8, 1, 41, "rail[shape=east_west]")
d.box(5, 1, 42, 7, 1, 42, slab("wood"))
d.loot(6, 1, 36, "warehouse", "south")
for x, z, y in ((5, 36, 1), (5, 36, 2), (5, 35, 1), (7, 36, 1)):
    d.set(x, y, z, "barrel[facing=up]")
# The workshop in the south-west corner
d.box(5, 1, 49, 8, 1, 49, stairs("wood", "south", top=True))
d.set(9, 1, 49, "smithing_table")
d.set(10, 1, 49, "grindstone[face=floor,facing=north]")
d.set(11, 1, 49, "stonecutter[facing=north]")
d.set(5, 2, 49, "iron_trapdoor[facing=north,half=bottom,open=true]")
d.loot(12, 1, 49, "tools", "north")
for x in (6, 8):
    d.set(x, 2, 49, "lever[face=floor,facing=north]")
# Switch cabinets along the south wall
for x in range(21, 34):
    d.box(x, 1, 49, x, 3, 49, "light_gray_concrete" if x % 3 else GREY)
    d.set(x, 2, 48, "lever[face=wall,facing=north]" if x % 3 == 1 else "stone_button[face=wall,facing=north]")
for x in range(38, 50):
    d.box(x, 1, 49, x, 3, 49, "light_gray_concrete" if x % 3 else GREY)
    if x % 3 != 0:
        d.set(x, 2, 48, "stone_button[face=wall,facing=north]")

# Doors: to the stair tower below and above, and from the crane walk
d.box(51, 1, 35, 52, 3, 36, "air")
d.box(51, 7, 44, 52, 9, 47, "air")
d.box(51, 6, 44, 52, 6, 47, "smooth_stone")
d.box(51, 18, 47, 52, 20, 48, "air")
d.set(53, 18, 48, "smooth_stone")
d.clear(50, 18, 47, 50, 18, 47)

# ------------------------------------------------------------------------------------------------ The boilers

d.box(56, 1, 35, 57, 3, 36, "air")                                # Doors from the stair tower
d.box(56, 1, 34, 56, 3, 34, "wall")
for level in LEVELS + (30,):
    z = 45 if level in (6, 18, 30) else 35
    d.box(56, level + 1, z, 57, level + 3, z + 1, "air")
    d.box(56, level, z, 57, level, z + 1, "smooth_stone")
d.box(56, 37, 45, 56, 39, 46, "air")

FIRES = ((59, 65), (69, 75))
for level in LEVELS:
    high = level > 12
    d.box(58, level, 34, 76, level, 52, GRATING)
    d.clear(60, level, 48, 74, level, 50)                         # The shaft where the flues come down
    if high:
        d.clear(59, level, 34, 75, level, 37)
    d.walls(59, level + 1, 47, 75, level + 1, 51, BARS)
    if high:
        d.box(59, level + 1, 34, 59, level + 1, 37, BARS)
        d.box(75, level + 1, 34, 75, level + 1, 37, BARS)
        d.box(66, level + 1, 37, 68, level + 1, 37, BARS)
for level in LEVELS:                                              # Keep the walk in front of the shaft two wide
    d.clear(59, level + 1, 47, 75, level + 1, 47)
    d.box(59, level + 1, 48, 75, level + 1, 48, BARS)
    d.clear(59, level + 1, 51, 75, level + 1, 51)
    d.box(59, level + 1, 51, 75, level + 1, 51, BARS)
    d.clear(59, level + 1, 49, 59, level + 1, 50)
    d.clear(75, level + 1, 49, 75, level + 1, 50)
    d.box(59, level + 1, 49, 59, level + 1, 50, BARS)
    d.box(75, level + 1, 49, 75, level + 1, 50, BARS)

for n, (x1, x2) in enumerate(FIRES):
    d.box(x1, 1, 38, x2, 29, 46, "air")
    d.walls(x1, 1, 38, x2, 29, 46, lambda x, y, z: "light_gray_concrete" if (x + z) % 4 else GREY)
    d.box(x1, 29, 38, x2, 29, 46, STEEL)
    for y in (4, 11, 17, 23, 28):                                 # Buckstays, the steel belts that keep it from bursting
        d.walls(x1, y, 38, x2, y, 46, STEEL)
    for x in (x1, x2):
        for z in (38, 46):
            d.box(x, 1, z, x, 29, z, STEEL)
    d.walls(x1 + 1, 6, 39, x2 - 1, 28, 45, TUBE + "[axis=y]")
    d.walls(x1 + 1, 1, 39, x2 - 1, 5, 45, "blackstone")
    d.box(x1 + 1, 0, 39, x2 - 1, 0, 45, "blackstone")
    # Burners on the north face and round the flanks at two levels
    for y in (8, 14):
        for x in (x1 + 2, x2 - 2):
            d.set(x, y, 38, "blast_furnace[facing=north]")
            d.set(x, y, 39, "air")
        for z in (41, 43):
            side = x2 if n == 0 else x1
            d.set(side, y, z, f"blast_furnace[facing={'east' if n == 0 else 'west'}]")
    # Pendant tubes that hang in the heat
    for z in range(40, 45, 2):
        d.box(x1 + 2, 22, z, x2 - 2, 28, z, "iron_chain[axis=y]")
    # The ash door
    mid = (x1 + x2) // 2
    for z in (38, 39):
        d.box(mid, 1, z, mid, 2, z, "air")
        d.set(mid, 3, z, stairs("polished_deepslate", "north", top=True))
    d.set(mid - 1, 2, 37, "lever[face=wall,facing=north]")
    # An open hatch on level 12 to look into the fire
    side = x2 if n == 0 else x1
    for x in (side, side - 1 if n == 0 else side + 1):
        d.box(x, 13, 42, x, 14, 42, "air")
    for x in range(x1 + 2, x2 - 1):
        for z in range(40, 45):
            if (x * 5 + z * 3) % 4 == 0 and (z > 41 or x != mid):
                d.set(x, 1, z, ["gray_concrete_powder", "coal_block", "blackstone_slab[type=bottom]"][(x + z) % 3])
    # Uptake and flue: out at the back, down the shaft, through the south wall
    m1, m2 = x1 + 1, x2 - 1
    d.box(m1, 21, 47, m2, 23, 47, "roof")
    d.box(m1, 9, 48, m2, 23, 50, "roof")
    for y in (10, 14, 18, 22):
        d.walls(m1, y, 48, m2, y, 50, STEEL)
    d.box(m1, 9, 51, m2, 14, 54, "roof")
    # Its drum under the ceiling
    for y in range(30, 33):
        d.box(x1 + 1, y, 43, x2 - 1, y, 45, "light_blue_terracotta" if y != 31 else PALE)
    for x in (x1, x2):
        d.set(x, 31, 44, "iron_block")

# Coal mills on the ground, chutes from the bunkers above them
for x in (61, 64, 70, 73):
    d.box(x - 0, 1, 35, x + 1, 1, 36, "smooth_stone")
    d.box(x, 2, 35, x + 1, 3, 36, "green_concrete")
    d.box(x, 4, 35, x + 1, 4, 36, GREY)
    d.box(x, 5, 35, x, 20, 35, "polished_deepslate")
    d.box(x, 6, 36, x, 6, 36, GRATING)
for x1, x2 in FIRES:                                              # Bunkers: hoppers of steel plate, full of coal
    for i, y in enumerate(range(20, 31)):
        inset = max(0, 3 - i)
        a, b = x1 + inset, x2 - inset
        z1, z2 = 34 + min(1, inset), 37 - min(1, inset)
        d.box(a, y, z1, b, y, z2, "coal_block")
        d.walls(a, y, z1, b, y, z2, "gray_concrete" if y % 4 else STEEL)

# The conveyor floor
d.box(58, 30, 34, 76, 30, 52, "smooth_stone")
for x1, x2 in FIRES:
    d.box(x1 + 1, 30, 35, x2 - 1, 30, 36, "coal_block")
    d.walls(x1, 31, 34, x2, 31, 37, BARS)
d.clear(60, 31, 34, 63, 31, 34)
d.box(60, 30, 33, 63, 30, 34, "smooth_stone")
d.box(60, 31, 32, 63, 34, 33, "air")
d.box(59, 31, 38, 75, 31, 39, GREY)                              # The tripper belt over the bunkers
d.box(59, 32, 38, 75, 32, 39, lambda x, y, z: "coal_block" if (x * 5 + z) % 4 == 0 else "black_carpet")
d.box(66, 31, 38, 68, 32, 39, "yellow_concrete")
d.clear(67, 31, 38, 67, 32, 39)
for x in range(60, 76, 5):
    d.set(x, 35, 48, LAMP)
d.set(76, 31, 34, "barrel[facing=up]")
d.loot(76, 31, 50, "warehouse", "west")
d.set(76, 31, 51, "barrel[facing=up]")
d.box(58, 31, 52, 62, 31, 52, stairs("wood", "south"))           # Where the coal men ate
d.set(60, 31, 50, "wood_fence")
d.set(60, 32, 50, "wood_pressure_plate")
for level in LEVELS:
    for x in (58, 76):
        d.set(x, level + 5, 40, LAMP)
for x in (66, 68):
    d.set(x, 5, 42, LAMP)

# ------------------------------------------------------------------------------------------------ The control building

LEFT, RIGHT, FRONT = 27, 44, 63


def block_of(x1, z1, x2, z2, top, lining):
    """An outer skin of wall and a lining one block inside it, on three sides; the north side leans on the hall."""
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.box(x1 + 1, 1, z1, x2 - 1, top, z2 - 1, lining)
    d.box(x1 + 2, 1, z1, x2 - 2, top, z2 - 2, "air")
    d.box(x1, 1, z1, x1, top, z2, "wall")
    d.box(x2, 1, z1, x2, top, z2, "wall")
    d.box(x1, 1, z2, x2, top, z2, "wall")
    for x in (x1, x2):
        d.box(x, 1, z1, x, 1, z2, "foundation")
    d.box(x1, 1, z2, x2, 1, z2, "foundation")


def painted(dado, upper=WHITE):
    return lambda x, y, z: dado if y in (1, 2, 7, 8) else upper


# Keep the turbine hall's piers: they end where the roofs begin
for x1, x2, z2, top, dado in ((19, 28, 60, 12, "lime_terracotta"), (43, 52, 60, 12, "light_blue_terracotta"), (27, 44, FRONT, 14, "cyan_terracotta")):
    block_of(x1, 52, x2, z2, top, painted(dado))
for x1, x2, z2, top in ((21, 26, 58, 12), (45, 50, 58, 12), (29, 42, 61, 14)):
    d.box(x1, 0, 52, x2, 0, z2, "floor")
    d.box(x1, 6, 52, x2, 6, z2, "floor")
    d.box(x1 - 1, top, 52, x2 + 1, top, z2 + 1, "flat_roof")
for x1, x2, z2, top in ((19, 27, 60, 12), (44, 52, 60, 12), (27, 44, FRONT, 14)):
    for x in (x1, x2):
        if x in (LEFT, RIGHT) and top == 12:
            continue
        d.box(x, top + 1, 52, x, top + 1, z2, "wall")
        d.box(x, top + 2, 52, x, top + 2, z2, slab("trim"))
    d.box(x1, top + 1, z2, x2, top + 1, z2, "wall")
    d.box(x1, top + 2, z2, x2, top + 2, z2, slab("trim"))
d.box(35, 7, 52, 36, 14, 52, "accent")

south = face("south", 60)
for x1, x2 in ((19, 26), (45, 52)):                               # The wings
    for a in (x1, x2):
        for y in range(1, 13):
            south(a, y, 1, "foundation" if y < 3 else "accent")
    cornice("south", 60, x1 + 1, x2 - 1, 12)
    for a in range(x1 + 1, x2):
        south(a, 6, 1, slab("trim"))
    for y1, y2 in ((2, 4), (8, 10)):
        for a in (x1 + 2, x1 + 5) if x1 == 19 else (x1 + 1, x1 + 4):
            tall_window("south", 60, a, a + 1, y1, y2, arch=False, mullions=False)
            for b in (a, a + 1):
                south(b, y2 + 1, 0, "trim")
for side, plane in (("west", 19), ("east", 52)):
    put = face(side, plane)
    for a in (52, 60):
        for y in range(1, 13):
            put(a, y, 1, "foundation" if y < 3 else "accent")
    cornice(side, plane, 53, 59, 12)
    for y1, y2 in ((2, 4), (8, 10)):
        tall_window(side, plane, 54, 57, y1, y2, arch=False, mullions=False)
        for b in range(54, 58):
            put(b, y2 + 1, 0, "trim")

south = face("south", FRONT)                                      # The front of the middle: four giant pilasters
for a in (27, 28, 32, 33, 38, 39, 43, 44):
    for y in range(1, 14):
        south(a, y, 1, "foundation" if y < 3 else "trim" if y in (3, 13) else "accent")
for side, plane in (("west", 27), ("east", 44)):
    put = face(side, plane)
    for y in range(1, 15):
        for a in (62, 63):
            put(a, y, 1, "foundation" if y < 3 else "trim" if y in (3, 13) else "accent")
for a in range(27, 45):
    south(a, 14, 1, "trim")
    south(a, 14, 2, stairs("trim", "north", top=True))
    south(a, 15, 1, slab("trim"))
for a1, a2 in ((29, 31), (34, 37), (40, 42)):
    tall_window("south", FRONT, a1, a2, 8, 12, mullions=False)
for a1, a2 in ((29, 31), (40, 42)):
    tall_window("south", FRONT, a1, a2, 2, 4, arch=False, mullions=False)
    for a in range(a1, a2 + 1):
        south(a, 5, 0, "trim")
d.box(32, 15, FRONT, 39, 21, FRONT, "wall")                       # An attic with a lightning bolt over the door
d.box(32, 15, FRONT, 32, 18, FRONT, "accent")
d.box(39, 15, FRONT, 39, 18, FRONT, "accent")
for x in (32, 39):
    d.box(x, 19, FRONT, x, 21, FRONT, "air")
    d.set(x, 19, FRONT, stairs("trim", "east" if x < 35 else "west"))
d.box(33, 22, FRONT, 38, 22, FRONT, slab("trim"))
for row, line in enumerate(("..XX.", ".XX..", "XXXX.", "..XX.", ".XX..", ".X...")):
    for i, dot in enumerate(line):
        d.set(33 + i + (0 if i < 5 else 0), 21 - row, FRONT, "yellow_concrete" if dot == "X" else "wall")
d.box(33, 15, FRONT + 1, 38, 15, FRONT + 1, stairs("trim", "north"))

for x in (30, 41):
    d.box(x, 15, FRONT, x, 16, FRONT, "trim")
    d.box(x, 17, FRONT, x, 21, FRONT, "lightning_rod[facing=up]")

# The porch
d.box(34, 1, FRONT, 37, 4, FRONT, "air")
d.box(34, 1, FRONT - 1, 37, 4, FRONT - 1, "air")
d.box(34, 4, FRONT - 1, 37, 4, FRONT - 1, "glass_pane")
d.box(33, 0, 64, 38, 0, 67, "trim")
for x in (33, 38):
    d.box(x, 1, 66, x, 5, 66, "trim_wall")
    d.set(x, 1, 66, "trim")
d.box(32, 6, 64, 39, 6, 67, "trim")
d.box(32, 6, 67, 39, 6, 67, stairs("trim", "north", top=True))
d.box(31, 6, 64, 31, 6, 67, stairs("trim", "east", top=True))
d.box(40, 6, 64, 40, 6, 67, stairs("trim", "west", top=True))
d.box(31, 7, 64, 40, 7, 67, slab("trim"))
d.box(34, 6, 65, 37, 6, 65, LAMP)
for x, hinge in ((34, "left"), (35, "right"), (36, "left"), (37, "right")):
    d.door(x, 1, FRONT - 1, "north", hinge=hinge, open=x in (35, 36))

# ---- The lobby
d.box(29, 0, 52, 42, 0, 61, lambda x, y, z: "polished_andesite" if (x + z) % 2 else "smooth_quartz")
d.box(35, 0, 50, 36, 0, 61, "cyan_terracotta")
d.box(35, 1, 50, 36, 3, 52, "air")
d.box(29, 6, 52, 42, 6, 61, "floor")
for x in (31, 40):
    for z in (54, 59):
        d.box(x, 1, z, x, 5, z, "trim")
for x in range(30, 42, 3):
    d.set(x, 5, 56, LAMP)
d.box(39, 1, 56, 41, 1, 56, stairs("wood", "south", top=True))   # The porter's desk
d.box(39, 1, 57, 39, 1, 58, stairs("wood", "east", top=True))
d.set(39, 2, 56, "wood_pressure_plate")
d.set(41, 2, 56, "light_gray_candle[candles=2,lit=false]")
d.set(41, 1, 58, stairs("wood", "south"))
d.box(42, 1, 59, 42, 2, 61, "bookshelf")
# A model of the whole plant under the visitors' noses: pots for towers, a rod for the chimney
d.box(30, 1, 56, 33, 1, 58, "wood")
d.set(30, 2, 56, "decorated_pot[facing=south]")
d.set(31, 2, 56, "decorated_pot[facing=south]")
d.box(30, 2, 57, 31, 2, 57, "deepslate_tile_slab[type=bottom]")
d.set(32, 2, 57, "deepslate_tiles")
d.set(33, 2, 58, "lightning_rod[facing=up]")
d.set(33, 3, 58, "lightning_rod[facing=up]")
d.set(33, 2, 56, "polished_blackstone_button[face=floor,facing=south]")
d.set(32, 2, 56, "deepslate_tile_stairs[facing=south,half=bottom]")
d.set(30, 2, 58, "green_carpet")
d.set(31, 2, 58, "white_candle[candles=3,lit=false]")
d.set(32, 2, 58, "green_carpet")
d.box(33, 1, 53, 34, 1, 53, BARS)                                 # Gates into the works
d.box(37, 1, 53, 38, 1, 53, BARS)
d.box(29, 1, 53, 30, 1, 53, BARS)
d.box(41, 1, 53, 42, 1, 53, BARS)
d.set(35, 1, 53, "wood_fence_gate[facing=north,open=true]")
d.set(36, 1, 53, "wood_fence_gate[facing=north,open=true]")
for x, colour in ((37, "green"), (38, "green"), (39, "green"), (40, "white"), (41, "red")):
    d.set(x, 3, 51, colour + "_concrete")                         # Days without an accident
d.set(29, 1, 61, "potted_fern")
d.set(33, 1, 61, "potted_azalea_bush")
d.set(38, 1, 61, "potted_fern")
d.box(29, 1, 54, 29, 1, 55, stairs("wood", "west"))
d.box(27, 1, 55, 28, 3, 56, "air")                                # To the canteen
d.box(43, 1, 54, 44, 3, 55, "air")                                # To the lockers and the stair
for x in (27, 28, 43, 44):
    d.box(x, 0, 54, x, 0, 56, "floor")

# ---- The canteen
d.box(21, 0, 52, 26, 0, 58, lambda x, y, z: "yellow_terracotta" if (x + z) % 2 else "white_terracotta")
for i, block in enumerate(("smoker[facing=south,lit=false]", "smooth_quartz", "water_cauldron[level=2]", "smooth_quartz", "furnace[facing=south,lit=false]")):
    d.set(21 + i, 1, 52, block)
d.set(22, 2, 52, "cake[bites=3]")
d.set(24, 2, 52, "flower_pot")
d.box(21, 4, 52, 25, 4, 52, slab("wood"))
d.loot(26, 1, 52, "kitchen", "west")
d.box(21, 1, 54, 24, 1, 54, stairs("quartz", "north", top=True))
for x, z in ((22, 57), (25, 57)):
    d.set(x, 1, z, "wood_fence")
    d.set(x, 2, z, "white_carpet")
    d.set(x - 1, 1, z, stairs("wood", "west"))
    d.set(x + 1, 1, z, stairs("wood", "east")) if x == 25 else None
d.set(25, 1, 58, stairs("wood", "south"))
d.set(22, 1, 58, stairs("wood", "south"))
d.set(24, 5, 55, LAMP)

# ---- Lockers, washroom and the stair up
d.box(45, 0, 52, 50, 0, 58, "polished_andesite")
d.flight(49, 1, 57, "north", 6, width=2, material="polished_andesite", under="polished_andesite")
d.box(48, 7, 53, 48, 7, 58, BARS)
d.box(49, 7, 58, 50, 7, 58, BARS)
for z in range(56, 59):
    d.box(45, 1, z, 45, 2, z, "light_blue_terracotta" if z % 2 else "light_gray_concrete")
    d.set(46, 2, z, f"stone_button[face=wall,facing=east]")
d.set(47, 1, 58, stairs("wood", "south"))
d.set(45, 1, 52, "water_cauldron[level=1]")
d.set(46, 1, 52, "water_cauldron[level=2]")
d.set(45, 2, 52, "tripwire_hook[facing=south]")
d.set(46, 2, 52, "tripwire_hook[facing=south]")
d.set(47, 5, 55, LAMP)

# ---- Upstairs, east: the landing, the relay room, and a door to the machines
d.box(46, 7, 50, 47, 9, 52, "air")
d.box(46, 6, 50, 47, 6, 52, "smooth_stone")
d.box(43, 7, 54, 44, 9, 55, "air")
d.box(43, 6, 54, 44, 6, 55, "floor")
d.box(45, 7, 57, 47, 9, 58, "bookshelf")
d.box(45, 7, 57, 45, 8, 57, "chiseled_bookshelf[facing=north]")
d.loot(46, 7, 56, "office", "north")
d.set(47, 7, 56, "barrel[facing=up]")
d.set(46, 11, 54, LAMP)

# ---- Upstairs, west: the chief engineer, who slept here in the end
d.box(27, 7, 54, 28, 9, 54, "air")
d.box(27, 6, 54, 28, 6, 54, "floor")
d.door(27, 7, 54, "west")
d.box(22, 7, 53, 25, 7, 57, "green_carpet")
d.box(22, 7, 55, 24, 7, 55, stairs("wood", "south", top=True))
d.set(22, 8, 55, "green_candle[candles=1,lit=false]")
d.set(24, 8, 55, "wood_pressure_plate")
d.set(23, 7, 56, stairs("wood", "south"))
d.bed(25, 7, 58, "east", "gray")
d.set(24, 7, 58, "crafting_table")
d.box(21, 7, 52, 21, 9, 52, "bookshelf")
d.box(22, 7, 52, 23, 9, 52, "bookshelf")
d.loot(24, 7, 52, "books", "south")
d.box(26, 7, 52, 26, 12, 52, "ladder[facing=west]")               # Up to the roof
d.box(27, 7, 52, 27, 12, 52, "wall")
d.set(23, 11, 55, LAMP)
d.box(22, 13, 55, 23, 13, 56, "composter[level=7]")              # And his tomatoes on it
d.set(25, 13, 58, stairs("wood", "south"))
d.set(24, 13, 58, "barrel[facing=up]")

# ---- The control room under its glass sky
CR = (29, 52, 42, 61)
d.box(29, 6, 52, 42, 6, 61, lambda x, y, z: "polished_diorite" if ((x - 35.5) / 6) ** 2 + ((z - 56.5) / 4) ** 2 > 1 else "lime_terracotta" if ((x - 35.5) / 4.4) ** 2 + ((z - 56.5) / 2.6) ** 2 > 1 else "smooth_quartz")
for a1, a2 in ((29, 34), (37, 42)):                               # The great windows of the hall serve as its window onto the machines
    d.box(a1, 8, 51, a2, 8, 51, "air")
    d.box(a1, 8, 50, a2, 8, 50, "glass_pane")
    d.box(a1, 7, 51, a2, 7, 51, "trim")
    for y in (9, 10, 11, 12):
        for x in range(a1, a2 + 1):
            if d.get(x, y, 50) == BARS and y < 12:
                d.set(x, y, 50, "glass_pane")
    d.box(a1, 8, 52, a2, 8, 52, "air")
d.box(29, 13, 51, 42, 14, 51, lambda x, y, z: "air" if d.get(x, y, z) in (None, "air") and y > 14 else d.get(x, y, z))
for x in range(28, 44):
    for z in range(52, 63):
        r = ((x - 35.5) / 6.2) ** 2 + ((z - 56.5) / 4.3) ** 2
        if 29 <= x <= 42 and z <= 61:
            if r <= 1:
                d.set(x, 14, z, "air")
                ring = math.sqrt(r)
                rib = abs((math.atan2(z - 56.5, x - 35.5) / math.tau * 12) % 1 - 0.5) < 0.16
                colour = "white" if ring > 0.8 else "lime" if ring > 0.62 else "yellow" if ring > 0.3 else "white"
                d.set(x, 15 if ring > 0.62 else 16, z, "trim" if rib and ring > 0.62 else colour + "_stained_glass")
            else:
                d.set(x, 14, z, "flat_roof")
                d.set(x, 13, z, "smooth_quartz" if (x + z) % 2 else "redstone_lamp" if r > 1.7 else "smooth_quartz")
# Boards along both side walls: dials, switches, and the plan of the network in coloured lines
for x, side in ((29, "east"), (42, "west")):
    for z in range(56, 62):
        for y in (7, 8, 9, 10):
            block = "lime_terracotta"
            if y == 10:
                block = "observer[facing=" + side + "]" if z % 2 else "lime_terracotta"
            elif y == 9:
                block = "waxed_copper_bulb[lit=false]" if z % 3 == 0 else "light_gray_concrete"
            elif y == 8:
                block = ["red_concrete", "yellow_concrete", "light_gray_concrete"][(z + x) % 3]
            d.set(x, y, z, block)
        d.set(x, 11, z, slab("polished_deepslate"))
        d.set(x + (1 if side == "east" else -1), 8 if z % 2 else 9, z, f"lever[face=wall,facing={side}]" if z % 2 else f"stone_button[face=wall,facing={side}]")
for x in (32, 33, 38, 39):                                        # Cabinets between the front windows
    d.box(x, 7, 61, x, 10, 61, lambda x, y, z: "light_gray_concrete" if y != 9 else "observer[facing=north]")
    d.set(x, 8, 60, "stone_button[face=wall,facing=north]")
# The horseshoe desk
desk = [(31, 56, "west"), (31, 55, "west"), (31, 54, "south"), (32, 54, "south"), (33, 54, "south"), (34, 54, "south"), (35, 54, "south"),
        (36, 54, "south"), (37, 54, "south"), (38, 54, "south"), (39, 54, "south"), (40, 54, "south"), (40, 55, "east"), (40, 56, "east")]
for n, (x, z, side) in enumerate(desk):
    d.set(x, 7, z, stairs("light_gray_concrete", opposite(side) if side != "south" else "south", top=True))
    d.set(x, 8, z, ["lever[face=floor,facing=north]", "stone_button[face=floor,facing=north]", "daylight_detector", "comparator[facing=north]", "polished_blackstone_button[face=floor,facing=north]"][n % 5])
for x in (33, 36, 38):
    d.set(x, 7, 56, stairs("gray_concrete", "south"))
d.loot(41, 7, 53, "office", "west")
d.set(30, 7, 53, "potted_dead_bush")

# ------------------------------------------------------------------------------------------------ Transformers

for x in (4, 9, 14):
    d.box(x, 0, 53, x + 4, 0, 59, "gravel")
for x in (3, 8, 13, 18):                                          # Walls that keep a fire to one of them
    d.box(x, 1, 53, x, 5, 59, "accent")
    d.box(x, 6, 53, x, 6, 59, slab("trim"))
    d.set(x, 1, 60, "foundation")
    d.box(x, 1, 60, x, 5, 60, "trim")
    d.set(x, 6, 60, slab("trim"))
for n, x in enumerate((4, 9, 14)):
    d.box(x + 1, 1, 55, x + 2, 1, 58, "polished_deepslate")
    d.box(x + 1, 2, 55, x + 2, 4, 58, "green_terracotta")
    for z in range(55, 59):
        d.box(x, 2, z, x, 3, z, "waxed_weathered_copper_trapdoor[facing=west,half=bottom,open=true]" if z % 2 else BARS)
        d.box(x + 3, 2, z, x + 3, 3, z, "waxed_weathered_copper_trapdoor[facing=east,half=bottom,open=true]" if z % 2 else BARS)
    for z in (55, 57):
        d.set(x + 1, 5, z, INSULATOR)
        d.set(x + 1, 6, z, INSULATOR)
        d.set(x + 1, 7, z, "lightning_rod[facing=up]")
    d.box(x + 2, 5, 58, x + 2, 5, 58, "iron_block")
    d.box(x + 2, 6, 57, x + 2, 6, 58, "polished_basalt[axis=z]")
    for z in range(53, 55):                                       # Bus ducts from the generators
        d.box(x + 1, 4, z, x + 2, 4, z, "light_gray_concrete")
    d.box(x + 1, 8, 55, x + 1, 8, 66, wire("z"))

# ------------------------------------------------------------------------------------------------ Switchyard

for z in (66, 75):                                                # Portals that carry the busbars
    for x in (2, 10, 18, 26):
        d.box(x, 1, z, x, 9, z, "polished_blackstone_wall")
        d.set(x, 1, z, "foundation")
    d.box(2, 9, z, 26, 9, z, "polished_deepslate_slab[type=bottom]")
    d.box(2, 8, z, 26, 8, z, BARS)
for x in (5, 7, 13, 15, 21, 23):
    d.box(x, 7, 67, x, 7, 74, wire("z"))
    for z in (66, 75):
        d.set(x, 7, z, INSULATOR)
for z in (69, 72):                                                # Breakers and isolators in rows
    for x in (5, 7, 13, 15, 21, 23):
        d.set(x, 1, z, "smooth_stone")
        d.box(x, 2, z, x, 4, z, INSULATOR)
        d.box(x, 5, z, x, 6, z, "lightning_rod[facing=up]")
    for x in (6, 14, 22):
        d.set(x, 1, z, GREY)
        d.set(x, 2, z, "iron_block")
for x in range(1, 30):
    d.set(x, 1, 62, "trim" if x % 4 == 1 else BARS)
    d.set(x, 2, 62, slab("trim") if x % 4 == 1 else BARS)
for z in range(63, 79):
    d.set(29, 1, z, "trim" if z % 4 == 2 else BARS)
    d.set(29, 2, z, slab("trim") if z % 4 == 2 else BARS)
d.set(29, 1, 70, "wood_fence_gate[facing=west,open=true]")
d.clear(29, 2, 70, 29, 2, 70)


def pylon(cx, cz, high):
    """A lattice tower with three pairs of arms along z."""
    for y in range(1, high + 1):
        r = 2 if y < 11 else 1 if y < high - 3 else 0
        for a in (-r, r):
            for b in (-r, r):
                d.set(cx + a, y, cz + b, "polished_blackstone_wall" if y < 11 else "nether_brick_fence")
        if y == 10:
            d.walls(cx - 2, y, cz - 2, cx + 2, y, cz + 2, "polished_deepslate_slab[type=top]")
        elif r == 2:                                              # Crossed braces, thin as wires
            t = max(-1, min(1, round((y - 5) / 2.6)))
            for sign in (-1, 1) if t else (1,):
                for s in (-2, 2):
                    d.set(cx + sign * t, y, cz + s, wire("y"))
                    d.set(cx + s, y, cz + sign * t, wire("y"))
        elif r == 1 and y % 4 == 3:
            d.walls(cx - 1, y, cz - 1, cx + 1, y, cz + 1, "nether_brick_fence")
        elif r == 1 and y % 4 == 1:
            for s in (-1, 1):
                d.set(cx, y, cz + s, wire("y"))
                d.set(cx + s, y, cz, wire("y"))
    d.walls(cx - 1, high - 3, cz - 1, cx + 1, high - 3, cz + 1, "nether_brick_fence")
    for y, reach in ((high - 12, 4), (high - 8, 5), (high - 4, 3)):
        d.box(cx, y, cz - reach, cx, y, cz + reach, "polished_deepslate_slab[type=bottom]")
        d.box(cx, y + 1, cz - reach + 1, cx, y + 1, cz + reach - 1, "nether_brick_fence")
        for z in (cz - reach, cz + reach):
            d.box(cx, y - 2, z, cx, y - 1, z, INSULATOR)
    d.set(cx, high + 1, cz, "lightning_rod[facing=up]")


P1, P2 = (5, 71), (26, 71)
pylon(*P1, 33)
pylon(*P2, 33)
for y, reach in ((21, 4), (25, 5), (29, 3)):                      # The lines sag between them
    for z in (71 - reach, 71 + reach):
        before = None
        for x in range(P1[0], P2[0] + 1):
            t = (x - P1[0]) / (P2[0] - P1[0])
            h = y - 3 - round(3.2 * 4 * t * (1 - t))
            d.set(x, h, z, wire("x"))
            if before is not None and h != before:
                d.set(x if h > before else x - 1, min(h, before), z, wire("x"))
            before = h

# ------------------------------------------------------------------------------------------------ Dust filters, up on legs over the road

d.box(59, 8, 56, 75, 17, 61, "roof")
d.box(60, 8, 57, 74, 16, 60, "air")
for x in (59, 63, 67, 71, 75):
    for z in (56, 61):
        d.box(x, 1, z, x, 7, z, "accent")
        d.set(x, 1, z, "foundation")
    d.box(x, 8, 62, x, 17, 62, "trim")
d.box(59, 7, 56, 75, 7, 56, "trim")
d.box(59, 7, 61, 75, 7, 61, "trim")
d.box(59, 18, 56, 75, 18, 61, slab("roof"))
for x in (61, 65, 69, 73):
    d.box(x - 1, 7, 57, x + 1, 7, 60, "roof")                     # Dust hoppers
    d.box(x, 6, 58, x, 6, 59, "roof")
    d.box(x - 1, 6, 58, x - 1, 6, 59, stairs("roof", "east", top=True))
    d.box(x + 1, 6, 58, x + 1, 6, 59, stairs("roof", "west", top=True))
    d.set(x, 5, 58, "hopper[facing=down]")
    d.set(x, 5, 59, "hopper[facing=down]")
    for z in (57, 60):
        d.set(x, 18, z, "roof")
        d.box(x, 19, z, x, 20, z, INSULATOR)
        d.set(x, 21, z, "lightning_rod[facing=up]")
d.box(60, 8, 57, 74, 16, 60, "roof")
d.box(64, 9, 62, 70, 14, 65, lambda x, y, z: d.get(x, y, z) or "roof")
d.box(63, 11, 62, 63, 12, 64, stairs("roof", "east", top=True))
d.box(71, 11, 62, 71, 12, 64, stairs("roof", "west", top=True))
d.box(61, 1, 58, 65, 1, 59, "gray_concrete_powder")               # Ash that nobody carted away
d.set(62, 2, 58, "gray_concrete_powder")
d.set(69, 1, 58, "gray_concrete_powder")

# ------------------------------------------------------------------------------------------------ Coal yard

d.box(65, 0, 8, 78, 0, 28, "gravel")
for x in range(67, 78):                                           # The stockpile, a long ridge
    for z in range(10, 28):
        r = math.hypot(x - 72, max(0, 14 - z, z - 23) * 1.0)
        h = round(6.6 - r * 1.25 + math.sin(x * 1.7 + z * 0.9) * 0.6)
        for y in range(1, h + 1):
            d.set(x, y, z, "coal_block" if y < h or (x * 7 + z * 5) % 3 else "black_concrete_powder")
        if h == 0 and (x + z) % 3 == 0:
            d.set(x, 1, z, "blackstone_slab[type=bottom]")
for x in (66, 78):                                                # The grab crane strides over it
    d.box(x, 0, 8, x, 0, 28, "paving_2")
    d.box(x, 1, 8, x, 1, 28, "rail[shape=north_south]")
    for z in (17, 21):
        d.box(x, 1, z, x, 13, z, "polished_deepslate")
        d.set(x, 1, z, "iron_block")
    d.box(x, 2, 18, x, 2, 20, "polished_deepslate_slab[type=top]")
    d.box(x, 8, 18, x, 8, 20, "polished_deepslate_slab[type=top]")
    for y in range(3, 8):
        d.set(x, y, 17 + max(1, min(3, y - 3)) if y > 3 else 18, wire("y"))
d.box(65, 14, 17, 79, 14, 17, "yellow_concrete")
d.box(65, 14, 21, 79, 14, 21, "yellow_concrete")
d.box(65, 14, 18, 79, 14, 20, GRATING)
d.box(65, 15, 17, 79, 15, 17, BARS)
d.box(65, 15, 21, 79, 15, 21, BARS)
d.box(65, 15, 18, 65, 15, 20, BARS)
d.box(79, 15, 18, 79, 15, 20, BARS)
d.box(72, 15, 18, 74, 17, 20, "yellow_concrete")
d.box(72, 16, 18, 72, 16, 20, "glass_pane")
d.box(74, 15, 19, 74, 16, 19, "air")
d.box(73, 15, 19, 73, 16, 19, "air")
d.box(71, 18, 17, 75, 18, 21, slab("roof"))
d.box(72, 10, 19, 72, 14, 19, wire("y"))
d.box(71, 8, 18, 73, 9, 20, "polished_deepslate")
d.set(72, 7, 19, "coal_block")
for dx, dz, side in ((-1, 0, "east"), (1, 0, "west"), (0, -1, "south"), (0, 1, "north")):
    d.set(72 + dx, 7, 19 + dz, stairs("polished_deepslate", side, top=True))
d.box(67, 1, 21, 67, 14, 21, "ladder[facing=east]")
d.clear(67, 15, 21, 67, 15, 21)
d.box(66, 1, 21, 66, 13, 21, "polished_deepslate")

d.box(67, 0, 4, 79, 0, 4, "paving_2")                             # Wagons at the tip
d.box(67, 1, 4, 79, 1, 4, "rail[shape=east_west]")
for x in (68, 74):
    d.box(x, 2, 3, x + 4, 2, 5, "polished_deepslate")
    d.walls(x, 3, 3, x + 4, 4, 5, "roof")
    d.box(x + 1, 3, 4, x + 3, 4, 4, "coal_block" if x > 70 else "air")
    for xx in (x, x + 4):
        for z in (3, 5):
            d.set(xx, 1, z, "grindstone[face=floor,facing=north]")

# ------------------------------------------------------------------------------------------------ The people in the drained tower

cx, cz = B
basin(cx, cz, -2, "air")
shell(cx, cz, -2, -1, girth(5) - 1.6, "packed_mud")
for z, y in ((cz + 10, 0), (cz + 9, -1)):                         # Two steps down on the south side
    d.box(cx - 1, y, z, cx + 1, y, z, stairs("trim", "south"))
d.box(cx - 1, 1, cz + 10, cx + 1, 1, cz + 12, "air")
d.box(cx - 1, 0, cz + 11, cx + 1, 0, cz + 12, "paving")
d.box(cx, -2, cz - 3, cx, -2, cz + 8, "coarse_dirt")
shell(cx, cz, -2, -1, 3.4, "coarse_dirt")
d.set(cx, -1, cz, "campfire[lit=false,facing=north]")
for dx, dz in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
    d.set(cx + dx, -1, cz + dz, "cobbles_slab[type=bottom]")
for dx, dz, axis in ((-3, 0, "z"), (3, 0, "z"), (0, -3, "x")):
    for i in (-1, 0, 1):
        d.set(cx + dx + (i if axis == "x" else 0), -1, cz + dz + (i if axis == "z" else 0), log("wood_log", axis))


def tent(x, z, facing, colour, bed="white"):
    """A lean-to of blankets three wide, open towards `facing`, with a bed in it."""
    dx, dz = SIDES[facing]
    wx, wz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    for w in (-1, 0, 1):
        for depth in range(3):
            d.set(x + wx * w - dx * depth, 1 if depth < 2 else 0, z + wz * w - dz * depth, colour + "_wool" if depth == 2 else colour + "_carpet")
            if depth < 2:
                d.set(x + wx * w - dx * depth, 0, z + wz * w - dz * depth, "wood_trapdoor[facing=north,half=top,open=false]")
        d.set(x + wx * w - dx * 2, -1, z + wz * w - dz * 2, colour + "_wool")
    for w in (-1, 1):
        d.set(x + wx * w, -1, z + wz * w, "wood_fence")


def shelter(x, z, colour, items):
    """A blanket roof on four poles, three by three, nailed together from doors and boards."""
    for a in (0, 3):
        for b in (0, 3):
            d.box(x + a, -1, z + b, x + a, 0, z + b, "wood_fence")
    d.box(x, 1, z, x + 3, 1, z + 3, lambda x, y, z: slab("wood") if (x + z) % 5 == 0 else colour + "_wool")
    for (a, b), block in items.items():
        if callable(block):
            block(x + a, z + b)
        else:
            d.set(x + a, -1, z + b, block)


shelter(33, 8, "orange", {(1, 0): lambda x, z: d.bed(x, -1, z, "east", "orange"), (0, 2): "barrel[facing=up]", (1, 3): "bookshelf", (2, 3): "bookshelf"})
shelter(33, 17, "light_blue", {(1, 3): lambda x, z: d.bed(x, -1, z, "east", "blue"), (1, 0): lambda x, z: d.bed(x, -1, z, "east", "light_blue"), (0, 1): "crafting_table"})
shelter(46, 18, "red", {(1, 3): "barrel[facing=up]", (2, 3): "smoker[facing=north,lit=false]", (3, 1): "water_cauldron[level=1]"})
d.loot(46, -1, 20, "home", "east")
for x in range(47, 52):                                           # The vegetable garden
    for z in range(9, 14):
        if x == 49 and z != 8:
            continue
        d.set(x, -2, z, "farmland[moisture=0]")
        d.set(x, -1, z, ["dead_bush", None, "pumpkin", "short_dry_grass", None, "potatoes[age=7]"][(x * 5 + z * 7) % 6])
d.set(49, -1, 14, "composter[level=4]")
d.set(50, -1, 15, "hay_block[axis=x]")
d.set(39, -1, 5, "lectern[facing=south]")                         # A school: a lectern, benches, a blackboard
d.box(40, -1, 4, 44, 0, 4, "black_concrete")
d.box(40, 1, 4, 44, 1, 4, slab("wood"))
d.box(40, -1, 7, 41, -1, 7, stairs("wood", "south"))
d.box(43, -1, 7, 44, -1, 7, stairs("wood", "south"))
d.box(40, -1, 9, 41, -1, 9, stairs("wood", "south"))
d.box(43, -1, 9, 44, -1, 9, stairs("wood", "south"))
for x, z in ((38, 23), (46, 23)):                                 # Washing on a line
    d.box(x, -1, z, x, 1, z, "wood_fence")
# The children painted a sun as high as the ladder would reach
PAINT = {}
for x in range(28, 57):
    for y in range(7, 25):
        for z in range(2, 14):
            if d.get(x, y, z) in ("paving", "paving_2") and math.hypot(x - cx, z - cz) < girth(y) + 0.3:
                r, a = math.hypot(x - cx, y - 9), math.atan2(y - 9, x - cx)
                ray = abs((a / math.pi * 7) % 1 - 0.5) > 0.27
                if y >= 9 and r <= 4.3:
                    PAINT[x, y, z] = "yellow_concrete"
                elif y >= 9 and 5.5 < r <= 10.5 and ray:
                    PAINT[x, y, z] = "orange_concrete"
                elif y in (7, 8) and abs(x - cx) < 9:
                    PAINT[x, y, z] = "light_blue_concrete" if (x + y) % 4 else WHITE
for (x, y, z), colour in PAINT.items():                           # Only what faces the inside, and never through to the street
    inward = [(x, y, z + 1), (x + (1 if x < cx else -1), y, z)]
    if any(d.get(*at) is None and math.hypot(at[0] - cx, at[2] - cz) < math.hypot(x - cx, z - cz) for at in inward):
        d.set(x, y, z, colour)
        for at in ((x, y, z - 1), (x - (1 if x < cx else -1), y, z)):
            if d.get(*at) is None and at[2] > 0:
                d.set(*at, "paving")

# ------------------------------------------------------------------------------------------------ Fences, gates, trees, cars


def fence_run(x1, z1, x2, z2):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if any(d.get(x, y, z) for y in (1, 2, 3)):
                continue
            n = x if z1 == z2 else z
            if n % 5 == 0:
                d.box(x, 1, z, x, 2, z, "trim")
                d.set(x, 3, z, slab("trim"))
            else:
                d.set(x, 1, z, "foundation")
                d.set(x, 2, z, BARS)


fence_run(0, 79, 32, 79)
fence_run(39, 79, 46, 79)
fence_run(58, 79, 79, 79)
fence_run(0, 0, 55, 0)
fence_run(57, 0, 79, 0)
for z1, z2 in ((1, 28), (31, 38), (45, 78)):
    fence_run(0, z1, 0, z2)
for z1, z2 in ((1, 3), (5, 28), (31, 53), (63, 78)):
    fence_run(79, z1, 79, z2)
for x in (32, 39, 46, 58):                                        # Gate piers
    d.box(x, 1, 79, x, 3, 79, "trim")
    d.set(x, 4, 79, slab("trim"))
d.box(43, 0, 73, 46, 0, 77, "foundation")                         # The gatekeeper's lodge
d.walls(43, 1, 73, 46, 4, 77, "wall")
d.box(44, 0, 74, 45, 0, 76, "floor")
d.box(42, 5, 72, 47, 5, 78, slab("roof"))
d.box(43, 5, 73, 46, 5, 77, "roof")
d.box(43, 6, 74, 46, 6, 76, slab("roof"))
d.box(46, 2, 74, 46, 3, 76, "glass_pane")
d.box(44, 2, 77, 45, 3, 77, "glass_pane")
d.door(43, 1, 75, "east")
d.box(45, 1, 74, 45, 1, 76, stairs("wood", "east", top=True))
d.set(45, 2, 75, "wood_button[face=floor,facing=east]")
d.set(44, 1, 76, stairs("wood", "south"))
d.box(42, 0, 75, 42, 0, 75, "paving")
d.box(39, 0, 75, 41, 0, 75, "paving")
d.set(47, 1, 76, "foundation")                                    # The barrier stands open
for y in range(2, 9):
    d.set(47, y, 76, "wood_fence")


def car(x, z, colour, along="z"):
    """A small car, two wide and four long, nose to the south."""
    for a in (0, 1):
        d.set(x + a, 1, z, stairs(colour + "_concrete", "south"))
        d.box(x + a, 1, z + 1, x + a, 1, z + 2, colour + "_concrete")
        d.set(x + a, 1, z + 3, slab(colour + "_concrete"))
        d.box(x + a, 2, z + 1, x + a, 2, z + 2, "gray_stained_glass")
        d.box(x + a, 3, z + 1, x + a, 3, z + 2, colour + "_carpet")


for z in range(64, 74):
    for x in (54, 57):
        d.set(x, 0, z, "white_concrete") if z < 69 else None
d.box(50, 0, 64, 50, 0, 77, lambda x, y, z: "white_concrete" if z % 4 < 2 else "road")
car(55, 64, "light_blue")
for x, z in ((31, 72), (41, 68), (60, 76), (75, 76), (76, 65)):
    d.tree(x, 1, z, height=5 if x % 2 else 4)
for z in range(64, 79):
    for x in (32, 39):
        if d.get(x, 1, z) is None and z > 67:
            d.set(x, 1, z, "wood_leaves[persistent=true]")
for z in (69, 74):
    d.set(33, 1, z, stairs("wood", "west"))
    d.set(38, 1, z, stairs("wood", "east"))
d.loot(27, 1, 63, "warehouse", "west")

# ------------------------------------------------------------------------------------------------ Last touches

d.box(35, 7, FRONT - 1, 36, 9, FRONT, "air")                      # From the control room onto the balcony over the door
d.box(31, 8, 67, 40, 8, 67, "trim_wall")
d.box(31, 8, 64, 31, 8, 66, "trim_wall")
d.box(40, 8, 64, 40, 8, 66, "trim_wall")

# A lookout's place on the rim of the tower: someone kept watch here until the end
def on_rim(a):
    r = girth(RIM) + 0.1
    return round(A[0] + r * math.cos(a)), round(A[1] + r * math.sin(a))


x, z = on_rim(-0.35 * math.pi)
d.loot(x, RIM + 1, z, "treasure", "south")
x, z = on_rim(0.30 * math.pi)
d.set(x, RIM + 1, z, stairs("wood", "north"))
x, z = on_rim(0.36 * math.pi)
d.set(x, RIM + 1, z, "barrel[facing=up]")
d.set(x, RIM + 2, z, "waxed_lightning_rod[facing=south]")

d.loot(CX, TOP - 4, CZ - 4, "treasure", "north")
d.loot(58, 1, 8, "tools", "north")
d.loot(72, 1, 44, "warehouse", "north")
d.loot(76, 13, 51, "tools", "west")
for x in range(10, 48, 8):                                        # Lamps on long rods from the hall roof
    for z in (37, 46):
        d.box(x, 21, z, x, 26, z, wire("y"))
        d.set(x, 20, z, LAMP)
for x in (6, 24, 40):
    d.set(x, 5, 40 if x == 6 else 47, LAMP)

d.save()
