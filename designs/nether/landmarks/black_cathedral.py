"""The black cathedral: a temple in the shape of something that crouches.

  South    a forked tongue of steps leads through the teeth; above the mouth an eye, whose pupil is a balcony; brows and horns
  Middle   the nave is a ribcage, twenty-two high, with gills that glow; petty chapels in the west, confessions in the east
  North    the round choir over a pit of lava: the altar hangs in eight chains; behind it a throne for someone much larger
  Sides    eight spider's legs instead of buttresses, a churchyard in the west and the works yard in the east
  Towers   bells in the west one, an ember held by four talons on the east one
  Below    the undercroft: sleepers, the counting office, the robing room with its bad coffee, and the shore of the lava

The west half is drawn first, with u counting blocks from the middle line outwards (u 0 is x 35), then mirrored; whatever
differs from side to side follows after that.
"""
import itertools
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, SIDES, log, opposite, slab, split, stairs
import sculpt
from sculpt import turned_on_lathe

d = Design("black_cathedral", "Black cathedral", world="nether")

F = 4                                                              # The church floor
G = 13                                                             # The galleries
CRYPT = -3                                                         # The floor of the undercroft, level with the lava
RIBS = (32, 37, 42, 47, 52)                                        # The ribs stand on these z
BAYS = ((33, 36), (38, 41), (43, 46), (48, 51))
CZ = 17                                                            # The choir turns about this z, and x 35.5
SPRING = 22                                                        # Where the vault begins to lean in
EYE = 26                                                           # Height of the great window's middle

DARK, DARKER, RED, FLESH, BONE = "polished_blackstone_bricks", "polished_blackstone", "red_nether_bricks", "nether_wart_block", "smooth_quartz"
CANDLES = "candle[candles=4,lit=true]"
RED_CANDLES = "red_candle[candles=3,lit=true]"
HANGING = "soul_lantern[hanging=true]"
CHAIN = "iron_chain[axis=y]"
LAMP = "redstone_lamp"


# ------------------------------------------------------------------------------------------------ Tools

def s(u, y, z, block):
    d.set(35 - u, y, z, block)


def b(u1, y1, z1, u2, y2, z2, block):
    d.box(35 - u1, y1, z1, 35 - u2, y2, z2, block)


def cut(u1, y1, z1, u2, y2, z2):
    d.clear(35 - u1, y1, z1, 35 - u2, y2, z2)


class Window:
    """Lets the sculptor's knife work on a small part of the plot, with positions counted from there."""

    def __init__(self, x, z, size):
        self.x, self.z, self.size = x, z, size

    def set(self, x, y, z, block):
        if 0 <= x + self.x < d.size and 0 <= z + self.z < d.size:
            d.set(x + self.x, y, z + self.z, block)

    def get(self, x, y, z):
        return d.get(x + self.x, y, z + self.z)


def bend(points, radii):
    """The limbs of a curve through these points, as (from, to, thickness there and there)."""
    limbs = []

    def note(a, b, ra, rb=None):
        limbs.append((a, b, ra, rb))
        return lambda x, y, z: x
    before, sculpt.limb = sculpt.limb, note
    sculpt.curve(points, radii)
    sculpt.limb = before
    return limbs


def carve(parts, **options):
    """Carves limbs, given as (limbs, material), in small cubes, and only those cubes that something passes through."""
    cubes = {}
    for limbs, material in parts:
        for a, c, ra, rb in limbs:
            thick = max(ra, rb or ra) + .1
            for cube in itertools.product(*(range(math.floor((min(a[i], c[i]) - thick) / 8), math.floor((max(a[i], c[i]) + thick) / 8) + 1) for i in range(3))):
                cubes.setdefault(cube, []).append((a, c, ra, rb, material))
    for (cx, cy, cz), limbs in cubes.items():
        here = [(sculpt.moved(sculpt.limb(*each[:4]), (-cx * 8, 0, -cz * 8)), each[4]) for each in limbs]
        sculpt.carve(Window(cx * 8, cz * 8, 8), here, cy * 8, cy * 8 + 7, **options)


def turn_out(x, z, size, low, high, parts):
    """Carves other shapes inside this square."""
    sculpt.carve(Window(x, z, size), [(sculpt.moved(shape, (-x, 0, -z)), material) for shape, material in parts], low, high)


def p(u, y, z):
    """A point for the sculptor: u from the middle line, in the west half."""
    return 36 - u, y, z


def arch(u_width, spring, radius, u):
    """Height above `spring` of a pointed arch, u_width wide on either side, at a distance from its middle; None outside."""
    away = u + radius - u_width
    return math.sqrt(radius * radius - away * away) if away < radius else None


def inside(width, spring, radius, u, y):
    top = arch(width, spring, radius, u)
    return top is not None and y + 0.5 <= spring + top


def polar(u, z):
    return math.hypot(u + 0.5, z - CZ), math.degrees(math.atan2(u + 0.5, CZ - z))


def round_part(r1, r2, y1, y2, block):
    """Everything in the choir between two radii. The block may be a function of u, y, z, r and the angle from north."""
    for z in range(0, 34):
        for u in range(0, 17):
            r, angle = polar(u, z)
            if r1 <= r < r2:
                for y in range(y1, y2 + 1):
                    s(u, y, z, block(u, y, z, r, angle) if callable(block) else block)


def spike(u, y, z, tall=3, base=True):
    """A thorn that stands on something at layer y - 1."""
    if base:
        s(u, y, z, "trim")
        for side, (dx, dz) in SIDES.items():
            if d.get(35 - u + dx, y, z + dz) is None and d.get(35 - u + dx, y - 1, z + dz) is not None:
                s(u - dx, y, z + dz, stairs("trim", opposite(side)))
        y += 1
    b(u, y, z, u, y + tall - 1, z, "trim_wall")


# ------------------------------------------------------------------------------------------------ The ground

b(0, 0, 0, 35, 0, 71, "grass")
b(0, 0, 58, 35, 0, 71, "paving")
b(17, 0, 0, 22, 0, 57, "cobbles")
b(0, 0, 0, 24, 0, 1, "cobbles")
round_part(14, 17.8, 0, 0, "cobbles")

# ------------------------------------------------------------------------------------------------ Undercroft: the empty space

b(0, CRYPT - 1, 27, 16, CRYPT, 57, DARK)
b(0, CRYPT + 1, 27, 16, F - 1, 57, "foundation")
round_part(0, 14.7, CRYPT - 1, CRYPT, "blackstone")
round_part(8.9, 14.7, CRYPT + 1, F - 1, "foundation")
round_part(0, 13, CRYPT + 1, F - 1, "air")
b(0, CRYPT + 1, 29, 7, F - 1, 56, "air")                           # The hall of the sleepers
b(10, CRYPT + 1, 31, 15, F - 1, 40, "air")                         # A room on each side
b(10, CRYPT + 1, 42, 15, F - 1, 56, "air")                         # The lobbies under the stairs
b(8, CRYPT + 1, 44, 9, CRYPT + 3, 45, "air")
b(8, CRYPT + 1, 35, 9, CRYPT + 2, 35, "air")
round_part(0, 8.9, CRYPT, CRYPT, "lava")
round_part(8.9, 13, CRYPT, CRYPT, lambda u, y, z, r, a: "gilded_blackstone" if r < 9.7 and u % 3 == 0 else DARKER)

# ------------------------------------------------------------------------------------------------ Floors

def tiles(x, y, z):
    u = 35 - x
    if u <= 1:
        return RED
    if u == 2:
        return "gilded_blackstone" if z % 5 == 2 else "chiseled_polished_blackstone"
    if u in (8, 9):
        return DARK
    return DARKER if (u + z) % 2 else "blackstone" if u > 9 else "polished_basalt[axis=y]"


b(0, F, 27, 16, F, 57, tiles)
round_part(8.9, 14.7, F, F, lambda u, y, z, r, a: DARK if r < 9.9 else "foundation" if r > 13.6 and z < 28 else RED if int(a // 11.25) % 2 else DARKER)
b(0, F, 26, 2, F, 30, tiles)

# ------------------------------------------------------------------------------------------------ The body

b(8, F + 1, 29, 9, 26, 56, DARK)                                   # The wall of the nave
b(16, 1, 28, 16, 19, 57, "wall")
b(9, 1, 28, 16, 25, 28, "wall")
b(17, 1, 29, 17, 1, 46, "foundation")
b(10, G, 29, 15, G, 56, "floor")                           # Gallery floors
b(10, G - 1, 31, 15, G - 1, 56, lambda x, y, z: DARK if z in RIBS else None)

b(16, 1, 28, 16, F - 1, 46, "foundation")

INNER, OUTER = (8.3, SPRING, 17), (10.3, SPRING, 19)


def gill(z):
    return any(a + 1 <= z <= e - 1 for a, e in BAYS)


for z in range(27, 53):                                            # The vault: flesh inside, plates outside, gills between
    for u in range(0, 11):
        for y in range(SPRING, 44):
            if inside(*OUTER, u + 0.5, y) and not inside(*INNER, u + 0.5, y):
                out = not inside(OUTER[0] - 1.1, SPRING, OUTER[2] - 1.1, u + 0.5, y)
                if gill(z) and 26 < y < 35:
                    s(u, y, z, "red_stained_glass" if out else "shroomlight" if (y + z) % 4 == 0 else "orange_stained_glass")
                else:
                    s(u, y, z, "roof" if out else FLESH)
        tops = [y for y in range(SPRING, 44) if inside(*OUTER, u + 0.5, y)]
        if tops and not (gill(z) and 26 < max(tops) < 35):
            s(u, max(tops) + 1, z, stairs("roof", "east") if u and arch(*OUTER, u - 0.5) - arch(*OUTER, u + 0.5) > 0.4 else slab("roof"))
for i in range(7):                                                 # The lean-to roof over the galleries
    b(16 - i, 19 + i, 28, 16 - i, 19 + i, 52, stairs("roof", "east"))
    b(16 - i, 18 + i, 29, 16 - i, 18 + i, 52, DARKER) if i else None
b(17, 18, 29, 17, 18, 46, stairs("trim", "east", top=True))

for z in RIBS[:4]:                                                 # Ribs outside
    for u in range(0, 13):
        for y in range(SPRING, 46):
            if inside(11.6, SPRING, 20.3, u + 0.5, y) and not inside(*OUTER, u + 0.5, y):
                s(u, y, z, "trim")
    for i in range(7):
        s(16 - i, 20 + i, z, stairs("trim", "east"))
for a, e in BAYS:                                                  # The nave opens to aisles and galleries
    for u in (8, 9):
        for z in range(a, e + 1):
            edge = z in (a, e)
            cut(u, F + 1, z, u, 10 if edge else 11, z)
            cut(u, G + 2 if u == 8 else G + 1, z, u, 17 if edge else 18, z)
            if edge:
                s(u, 10, z, stairs("polished_blackstone_brick", "north" if z == a else "south", top=True))
                s(u, 17, z, stairs("polished_blackstone_brick", "north" if z == a else "south", top=True))
        b(u, 12, a, u, 12, e, "chiseled_polished_blackstone")
    if a < 48:
        b(8, G + 1, a, 8, G + 1, e, "nether_brick_wall")
    b(8, 19, a, 8, 19, e, RED)

for z in RIBS[:4]:                                                 # Piers outside, and three chapels between them
    b(17, 1, z, 20, 9, z, "accent")
    b(17, 10, z, 18, 13, z, "accent"), b(17, 14, z, 17, 17, z, "accent")
    s(20, 10, z, stairs("trim", "east")), s(19, 10, z, "trim"), s(18, 14, z, stairs("trim", "east"))
    spike(19, 11, z, 3, base=False)
    b(21, 1, z, 21, 2, z, "foundation"), s(21, 3, z, stairs("trim", "east"))
for a, e in BAYS[:3]:
    b(16, F, a, 20, F, e, RED)
    b(17, 1, a, 20, F - 1, e, "foundation")
    b(20, F + 1, a, 20, 9, e, "wall")
    b(17, F + 1, a, 19, 8, e, "air"), cut(16, F + 1, a, 19, 9, e)
    s(16, 9, a, stairs("polished_blackstone_brick", "north", top=True)), s(16, 9, e, stairs("polished_blackstone_brick", "south", top=True))
    for i in range(4):
        b(20 - i, 9 + i, a, 20 - i, 9 + i, e, stairs("roof", "east"))
        b(19 - i, 9 + i, a, 19 - i, 9 + i, e, DARK) if i < 3 else None
    b(20, 5, a + 1, 20, 8, a + 2, "red_stained_glass")             # An eye half shut
    s(20, 9, a + 1, "trim"), s(20, 9, a + 2, "trim")
    b(21, F, a, 21, F, e, stairs("trim", "east", top=True))
    s(20, 8, a, "accent"), s(20, 8, e, "accent")
    for z in (a + 1, a + 2):                                       # Gallery windows
        b(16, 14, z, 16, 16, z, "red_stained_glass")
        s(17, 13, z, slab("trim", top=True))
    b(16, 17, a + 1, 16, 17, a + 2, "accent")
    for z in (a, e):
        s(20, 2, z, "iron_bars")                                   # Air for the undercroft

# ------------------------------------------------------------------------------------------------ The choir

def choir_wall(u, y, z, r, angle):
    return DARK if r < 13.6 else "accent" if angle % 45 < 5 or angle % 45 > 40 else "wall"


round_part(12.7, 14.7, F + 1, 24, lambda u, y, z, r, a: choir_wall(u, y, z, r, a) if z < 31 else None)
round_part(14.7, 15.6, 1, 2, lambda u, y, z, r, a: "foundation" if z < 28 else None)
round_part(14.7, 15.5, 24, 24, lambda u, y, z, r, a: "trim" if z < 28 else None)
round_part(14.7, 15.5, 13, 13, lambda u, y, z, r, a: slab("trim", top=True) if z < 28 else None)
DOME, DOME_IN = (14.9, 24, 18.6), (13.2, 24, 17.4)
for z in range(0, 34):
    for u in range(0, 17):
        r, angle = polar(u, z)
        if r < 3.2:
            continue
        for y in range(24, 44):
            if inside(*DOME, r, y) and not inside(*DOME_IN, r, y) and d.get(35 - u, y, z) in (None, "trim"):
                out = not inside(DOME[0] - 1.1, 24, DOME[2] - 1.1, r, y)
                if z < 28 or y > 31 or r < 12:
                    s(u, y, z, "roof" if out else FLESH)
cut(0, F + 1, 28, 6, 30, 32)                                       # The great arch between nave and choir
for z in (28, 29, 30):
    for u in range(0, 10):
        for y in range(F + 1, 40):
            if inside(7.6, 20, 15, u + 0.5, y):
                cut(u, y, z, u, y, z)
            elif inside(9.4, 20, 17, u + 0.5, y) and (d.get(35 - u, y, z) is not None or inside(*OUTER, u + 0.5, y)):
                s(u, y, z, "chiseled_polished_blackstone" if (u + y) % 3 == 0 else DARK)
for z in range(20, 28):                                            # The corners between the church and the choir
    for u in range(8, 15):
        if polar(u, z)[0] >= 12.7:
            b(u, 1, z, u, 19, z, lambda x, y, zz: ("foundation" if y < 4 else "wall") if d.get(x, y, zz) is None or y < 4 and d.get(x, y, zz) == "foundation" else None)
            s(u, 20, z, stairs("roof", "east") if u == 14 else "roof") if d.get(35 - u, 20, z) is None else None
for z in range(22, 31):                                            # From the aisles into the ring round the pit
    for u in (10, 11, 12):
        if polar(u, z)[0] > 12.5 or z > 27:
            cut(u, F + 1, z, u, F + 5, z), cut(u, G + 1, z, u, G + 4, z)
            s(u, F, z, DARKER)
for z in range(20, 28):
    b(15, 13, z, 15, 13, z, slab("trim", top=True))
    s(15, 19, z, stairs("trim", "east", top=True))
b(15, 1, 24, 15, 11, 24, "accent"), s(15, 12, 24, stairs("trim", "east")), b(15, 1, 21, 15, 3, 27, "foundation")
for z in (22, 26):
    b(13, 6, z, 14, 9, z, "red_stained_glass"), b(13, 14, z, 14, 17, z, "red_stained_glass"), s(15, 5, z, slab("trim", top=True))
for y in range(3, 26):                                             # Outside, a spine runs down the back of the choir and ends in a tail
    s(0, y, 2, "accent"), s(1, y, 2, "trim" if y % 3 == 0 else None)
    s(0, y, 1, ("trim", stairs("trim", "south", top=True), stairs("trim", "south"))[y % 3])
    s(0, y, 0, "trim_wall") if y % 3 == 0 else None
round_part(9.9, 13, G, G, lambda u, y, z, r, a: "floor" if r > 10.8 else "chiseled_nether_bricks")
b(8, G, 24, 13, G, 31, lambda x, y, z: "floor" if polar(35 - x, z)[0] > 9.9 else None)
round_part(9.9, 10.9, G + 1, G + 1, lambda u, y, z, r, a: "nether_brick_wall" if u > 4 or z > CZ else None)
round_part(9, 9.95, F + 1, F + 1, lambda u, y, z, r, a: "nether_brick_wall" if u > 2 or z < CZ else None)
round_part(9, 9.95, CRYPT + 1, CRYPT + 1, "iron_bars")
cut(0, G, 26, 7, G + 1, 31)
for angle in (67.5, 112.5, 145):                             # Slender supports of the gallery, a window in every bay above
    a = math.radians(angle)
    u, z = round(math.sin(a) * 10.4 - 0.5), round(CZ - math.cos(a) * 10.4)
    b(u, CRYPT + 1, z, u, F - 1, z, "polished_basalt[axis=y]")
    if angle < 140:
        b(u, F + 1, z, u, G - 1, z, "polished_basalt[axis=y]")
        s(u, F + 1, z, "gilded_blackstone"), s(u, G + 1, z, "gilded_blackstone"), s(u, G + 2, z, CANDLES)
for angle in (0, 22.5, 45, 67.5, 90, 112.5):                       # Lancets
    a = math.radians(angle)
    for r in (12.9, 13.4, 13.9, 14.4):
        u, z = math.sin(a) * r - 0.5, CZ - math.cos(a) * r
        u, z = max(0, round(u)), round(z)
        for y1, y2 in ((6, 10), (15, 21)):
            if angle == 0:
                continue
            for y in range(y1, y2 + 1):
                if d.get(35 - u, y, z) is not None:
                    s(u, y, z, "red_stained_glass" if (y - y1) % 3 else "purple_stained_glass")

# Ribs and claws of the dome
claws, bones = [], []
for angle in (22.5, 67.5, 112.5, 157.5):
    a = math.radians(angle)

    def at(r, y, a=a):
        return p(math.sin(a) * r, y, CZ + 0.5 - math.cos(a) * r)

    claws.append(bend([at(15, 23.5), at(14.6, 28), at(12.4, 33.5), at(9, 38), at(5.6, 41), at(5.7, 45), at(4.6, 49.5), at(1.6, 53.8)], [.9, .9, .9, .9, .9, .8, .6, .2]))
    bones.append(bend([at(12.6, 5), at(12.7, 14), at(12.7, 24), at(10.9, 32), at(7.2, 37), at(3.2, 40)], [.6, .6, .7, .7, .7, .7]))
carve([(sum(bones, []), BONE)])
carve([(sum(claws, []), "trim")])
round_part(3.0, 4.6, 41, 41, "soul_soil"), round_part(3.0, 4.6, 40, 40, DARK), round_part(3.0, 4.6, 42, 42, "soul_fire")
round_part(4.6, 5.6, 41, 42, lambda u, y, z, r, a: "trim" if y == 41 else "trim_wall")

# The rock that hangs over the lava, and its altar
for z in range(CZ - 6, CZ + 7):
    for u in range(0, 6):
        r, angle = polar(u, z)
        wide = (5.3, 5.3, 4.5, 3.9, 2.9, 1.8, .9)
        for i, w in enumerate(wide):
            if r + math.sin(angle / 14 + i) * .35 * (i > 1) < w:
                s(u, F - i, z, (RED if r < 4.2 else "gilded_blackstone") if i == 0 else DARK if i == 1 else "magma_block" if (u * 5 + z * 3 + i) % 6 == 0 else "blackstone")
b(0, F, 22, 1, F, 26, tiles), b(0, F - 1, 22, 1, F - 1, 26, DARK)
for z in (23, 25):
    s(1, F + 1, z, None)
b(2, F, 22, 2, F, 26, DARK), b(2, F + 1, 22, 2, F + 1, 26, "nether_brick_fence")
for u, z in ((2, 13), (4, 15), (4, 19), (3, 21)):                  # Chains up to the dome
    s(u, F + 1, z, "gilded_blackstone")
    for y in range(F + 2, 42):
        if d.get(35 - u, y, z) is not None:
            break
        s(u, y, z, CHAIN)
b(0, F + 1, 14, 2, F + 1, 16, DARK)
b(0, F + 1, 17, 2, F + 1, 17, stairs("polished_blackstone_brick", "north"))
b(0, F + 2, 15, 1, F + 2, 15, "crying_obsidian")                   # The altar proper
b(0, F + 3, 15, 1, F + 3, 15, slab(DARKER)), s(2, F + 2, 15, "gilded_blackstone"), s(2, F + 3, 15, CANDLES)
b(0, F + 2, 14, 1, F + 3, 14, DARK), b(0, F + 4, 14, 0, F + 4, 14, "soul_soil"), s(0, F + 5, 14, "soul_fire")
s(1, F + 4, 14, "polished_blackstone_wall"), s(1, F + 5, 14, CANDLES), s(2, F + 2, 14, "soul_soil"), s(2, F + 3, 14, "soul_fire")

# The throne: its legs stand in the walk, and the walk goes under the seat
for z in (5, 8):
    b(4, F + 1, z, 4, G - 1, z, "polished_blackstone")
    s(4, F + 1, z, "gilded_blackstone"), s(4, G - 1, z, "gilded_blackstone")
    s(3, G - 1, z, stairs("polished_blackstone_brick", "west", top=True))
b(0, G, 4, 4, G, 8, lambda x, y, z: "gilded_blackstone" if z == 8 or x == 31 else FLESH)
b(5, G, 5, 5, G, 8, "nether_bricks")
for u in range(0, 6):                                              # The back, fanned out in thorns
    top = 27 - abs(u - 1) if u < 5 else 21
    b(u, G, 4, u, top, 4, FLESH if u in (0, 1, 2) and u < 3 else DARKER)
    s(u, top + 1, 4, "gilded_blackstone" if u < 5 else DARKER)
    if u % 2 == 0:
        b(u, top + 2, 4, u, top + 4 - u // 2, 4, "polished_blackstone_wall")
b(3, G + 1, 4, 3, 24, 4, "gilded_blackstone")
b(4, G + 4, 5, 5, G + 4, 8, DARKER), b(4, G + 5, 5, 5, G + 5, 7, slab(DARKER))     # Arms high enough to walk under
b(5, G + 1, 4, 5, G + 4, 4, DARKER)
s(4, G + 5, 8, BONE), s(5, G + 5, 8, BONE), s(4, G + 4, 9, stairs(BONE, "north", top=True)), s(5, G + 4, 9, stairs(BONE, "north", top=True))
s(4, G + 3, 8, CHAIN), s(4, G + 2, 8, HANGING)

# ------------------------------------------------------------------------------------------------ Inside the nave: the ribcage

for z in RIBS:
    m = z + .5
    carve([(bend([p(0, 35.6, m), p(4, 32.8, m), p(7.2, 27, m), p(8.2, 19, m), p(7.7, 11, m), p(6.5, 6, m), p(5.6, 4.4, m)],
                                            [.9, .85, .85, .85, .85, .75, .4]), BONE)])
    b(0, 33, z, 0, 34, z, BONE), s(0, 32, z, stairs(BONE, "west", top=True))
    s(1, 34, z - 1, BONE), s(1, 34, z + 1, BONE)
b(0, 35, 31, 0, 35, 52, BONE)
for a, e in BAYS[:3]:                                              # Lanterns down the middle, high up
    z = a + 1
    if z != 34:
        b(1, 27, z, 1, 34, z, CHAIN), s(1, 26, z, HANGING)

# ------------------------------------------------------------------------------------------------ The face

def gable(u):
    return round(46 - 1.25 * u)


for u in range(0, 17):
    b(u, 1, 57, u, gable(u), 57, lambda x, y, z: "wall")
    b(u, SPRING if u < 8 else 19, 52, u, gable(u), 52, lambda x, y, z: "wall" if d.get(x, y, z) is None and not inside(*INNER, 35.5 - x, y) else None)
    for z in range(52, 58):
        for y in range(gable(u) - 1, gable(u) + 1):
            s(u, y, z, "roof")
        s(u, gable(u) + 1, z, stairs("roof", "east") if u else slab("roof"))
b(9, 22, 53, 16, 22, 56, DARK), b(8, 27, 53, 16, 27, 56, DARK)       # The passage from the tower to the eye
b(8, SPRING, 53, 9, 27, 56, DARK)
cut(8, 23, 54, 16, 26, 56)
b(10, 21, 53, 15, 21, 56, DARKER)
for u in range(8, 17):                                             # Solid between the vault and the roof
    b(u, 28, 53, u, gable(u) - 2, 56, lambda x, y, z: DARK if d.get(x, y, z) is None else None)
for u in range(0, 9):                                              # A vault over the last bay as well
    for y in range(SPRING, 41):
        if inside(10.3, SPRING, 19, u + .5, y) and not inside(*INNER, u + .5, y):
            b(u, y, 53, u, y, 56, FLESH)
cut(8, 23, 54, 9, 26, 56)
b(0, G, 47, 9, G, 56, "floor"), b(0, G, 47, 9, G, 47, "chiseled_nether_bricks"), b(0, G + 1, 47, 7, G + 1, 47, "nether_brick_wall")
b(0, 22, 55, 8, 22, 56, "nether_bricks"), b(0, 23, 55, 7, 23, 55, "iron_bars")
cut(8, G + 1, 54, 9, G + 3, 55)

# The mouth: five lips, each wider than the last
for k in range(5):
    z = 57 + k
    width, top = 4.6 + k * 1.15, 10.2 + k * .9
    for u in range(0, 12):
        for y in range(1, 22):
            opens = inside(width, top - 5, width + 2.6, u + .5, y)
            lip = inside(width + 1.7, top - 5, width + 4.2, u + .5, y)
            if y <= F:
                if lip:
                    s(u, y, z, "foundation" if y < F else FLESH if u < 3 else DARK)
            elif opens:
                cut(u, y, z, u, y, z)
            elif lip:
                s(u, y, z, "accent" if k % 2 else "roof")
cut(0, F + 1, 57, 3, 10, 57)


def tooth(u, y, z, length, up=False):
    way = 1 if up else -1
    for i in range(length):
        s(u, y + i * way, z, "bone_block" if i < length - 1 else "polished_calcite_wall")


for z, row in ((61, ((0, 3), (2, 2), (3, 5), (5, 3), (7, 2))), (59, ((1, 2), (3, 2), (4, 3), (5, 2)))):
    for u, length in row:
        roof = next(y for y in range(8, 24) if d.get(35 - u, y, z) is not None)
        tooth(u, roof - 1, z, length)
for i in range(4):                                                 # Steps, the tongue in the middle
    z, y = 62 + i, F - i
    b(0, 1, z, 9, y, z, "foundation")
    b(3, y, z, 9, y, z, stairs("trim", "north"))
    b(0, y, z, 2, y, z, stairs("red_nether_brick", "north"))
b(0, F, 58, 2, F, 61, RED)
for u, z, tall in ((9, 62, 3), (9, 64, 2), (8, 62, 2)):            # The lower jaw
    b(u, 1, z, u, F, z, "trim"), tooth(u, F + 1, z, tall, up=True)
b(10, 1, 58, 11, 3, 65, "foundation"), b(10, 4, 62, 11, 4, 65, "trim"), b(10, 1, 66, 11, 2, 66, "foundation")
b(10, 3, 66, 11, 3, 66, stairs("trim", "north")), b(9, 1, 66, 9, 1, 66, "trim")
s(10, 5, 64, "soul_soil"), s(10, 6, 64, "soul_fire"), s(11, 5, 64, stairs("trim", "east")), s(10, 5, 65, stairs("trim", "north")), s(10, 5, 63, stairs("trim", "south"))
b(0, 0, 66, 2, 0, 67, RED), b(1, 0, 68, 3, 0, 68, RED), b(2, 0, 69, 3, 0, 69, RED), b(3, 0, 70, 4, 0, 70, RED), s(4, 0, 71, RED)

# The eye
for u in range(0, 10):
    for y in range(EYE - 10, EYE + 11):
        across, up = u + .5, y + .5 - EYE - .5
        r = math.hypot(across, up)
        if r > 9.2:
            continue
        lid = 5.6 * (1 - (across / 8.4) ** 2) if across < 8.4 else 0
        if abs(up) < lid:                                          # Between the lids
            cut(u, y, 56, u, y, 59) if y != 22 else cut(u, y, 57, u, y, 59)
            if across < 1 and abs(up) <= 3:
                block = None                                       # The pupil is a door
            elif across < 2 and abs(up) <= 3 or across < 1:
                block = "black_concrete"
            elif r < 3.3:
                block = "shroomlight" if (u + y) % 2 else "yellow_stained_glass"
            elif r < 4.6:
                block = "orange_stained_glass" if (u + y) % 3 else "shroomlight"
            elif r < 5.4:
                block = "black_concrete"
            else:
                block = FLESH if (u + y) % 2 else "red_stained_glass"
            if block:
                s(u, y, 57, block)
        else:
            s(u, y, 57, "wall")
            if abs(up) < lid + 1.6 and across < 8.6:
                b(u, y, 58, u, y, 59 if up > 0 else 58, "trim")    # The lids stand out furthest
            elif r > 7.8:
                s(u, y, 58, "accent")
            else:
                s(u, y, 58, "wall")
b(0, 22, 58, 1, 22, 59, slab("trim", top=True)), b(0, 23, 60, 1, 23, 60, None), cut(0, 23, 58, 1, 28, 60)
b(0, 23, 59, 1, 23, 59, "iron_bars"), s(1, 23, 58, "iron_bars"), b(0, 21, 58, 0, 21, 58, stairs("trim", "north", top=True))
b(0, 30, 53, 1, 30, 56, "black_concrete")                          # So that the pupil is black from below
face = [(bend([p(-.5, 34.6, 59.6), p(4, 36, 60), p(8.5, 39.2, 59), p(11.5, 40, 58)], [1.1, 1.3, 1.1, .4]), "accent"),       # Brows
        (bend([p(9.5, 35, 57.5), p(13.6, 38, 59.5), p(15.6, 43.5, 60), p(14, 49, 59), p(10.6, 53.5, 58)], [2, 1.9, 1.5, 1.0, .25]), "trim")]  # Horns
carve(face, only_full=("accent",))
for u, tall in ((0, 5), (3, 3), (6, 3)):                           # The crest of the gable
    for z in (57, 54) if u else (57, 55, 53):
        s(u, gable(u) + 1, z, "trim"), b(u, gable(u) + 2, z, u, gable(u) + 1 + tall, z, "trim_wall")
for u in (12, 14):                                                 # Narrow windows beside the mouth and the eye
    b(u, 8, 57, u, 11, 57, "red_stained_glass"), s(u, 7, 58, slab("trim", top=True)), s(u, 12, 58, slab("trim"))
    b(u, 23, 57, u, 26, 57, "red_stained_glass") if u == 12 else None
b(10, 13, 58, 15, 13, 58, lambda x, y, z: "trim" if d.get(x, y, z) is None else None)
b(10, 1, 58, 15, 2, 58, "foundation")
s(13, 14, 58, "trim"), b(13, 15, 58, 13, 16, 58, "accent"), s(13, 17, 58, "wither_skeleton_skull[rotation=0]")      # One of the founders, and his canopy
s(13, 20, 58, "trim"), s(12, 20, 58, stairs("trim", "west", top=True)), s(14, 20, 58, stairs("trim", "east", top=True)), b(13, 21, 58, 13, 23, 58, "trim_wall")
for u in (12, 14):
    b(u, 15, 58, u, 19, 58, "trim_wall")

# ------------------------------------------------------------------------------------------------ The towers, up to their tops

T1, T2 = 47, 57                                                    # The towers stand on these z, and u 16 to 26
for u1, z1, u2, z2 in ((16, T1, 26, T1), (16, T2, 26, T2), (26, T1, 26, T2), (16, T1, 16, T2)):
    b(u1, 1, z1, u2, 31, z2, "wall")
b(17, 0, 48, 25, 0, 56, "foundation")
b(17, 1, 48, 25, F - 1, 56, "foundation")
b(16, 1, T1, 26, 3, T2, lambda x, y, z: "foundation" if d.get(x, y, z) == "wall" else None)
for y, floor in ((F, DARKER), (G, "floor"), (22, "floor"), (31, DARK)):
    b(17, y, 48, 25, y, 56, floor)
    if y > F:
        for u, z in ((26, None), (None, T2), (None, T1)):          # String courses
            if u:
                b(27, y, T1 - 1, 27, y, T2 + 1, stairs("trim", "east", top=True))
            else:
                out = z + (1 if z == T2 else -1)
                b(17, y, out, 27, y, out, stairs("trim", "north" if z == T2 else "south", top=True))
for u, z in ((26, T1), (26, T2), (16, T2), (21, T2), (26, 52)):    # Piers on the corners and in the middle of each face
    du, dz = (1 if u == 26 else 0), (1 if z == T2 else -1 if z == T1 else 0)
    corner = u in (16, 26) and z in (T1, T2)
    top = 30 if corner else 21
    for a, c in {(du, 0), (0, dz), (du, dz)} - {(0, 0)}:
        b(u + a, 1, z + c, u + a, top, z + c, "accent")
        b(u + a, 1, z + c, u + a, 3, z + c, "foundation")
for y in (6, 15, 24):                                              # Lancets, two to a face and floor
    for n in (2, 8):
        for z in (T1, T2):
            u = 16 + n
            b(u, y, z, u, y + 4, z, "red_stained_glass")
            out = 1 if z == T2 else -1
            s(u, y - 1, z + out, slab("trim", top=True)), s(u, y + 5, z + out, stairs("trim", "north" if out > 0 else "south", top=True))
        z = T1 + n
        b(26, y, z, 26, y + 4, z, "red_stained_glass")
        s(27, y - 1, z, slab("trim", top=True)), s(27, y + 5, z, stairs("trim", "east", top=True))
for y in (F, G, 22):                                               # Doors from the church, on three floors
    cut(16, y + 1, 54, 16, y + 3, 55)
    s(16, y + 3, 54, stairs("polished_blackstone_brick", "north", top=True)), s(16, y + 3, 55, stairs("polished_blackstone_brick", "south", top=True))


def tower_stairs(floor, second=False):
    """Nine layers up, round two sides of the tower. The next floor continues on the other two."""
    if not second:
        d.flight(15, floor + 1, 56, "west", 4, 2, material="polished_blackstone_brick", under=DARK)
        d.box(10, floor + 4, 55, 11, floor + 4, 56, DARK)
        d.flight(10, floor + 5, 54, "north", 5, 2, material="polished_blackstone_brick", under=DARK)
        d.line(12, floor + 10, 50, 12, floor + 10, 54, "nether_brick_fence")
        d.line(10, floor + 10, 55, 12, floor + 10, 55, "nether_brick_fence")
    else:
        d.flight(13, floor + 1, 48, "east", 4, 2, material="polished_blackstone_brick", under=DARK)
        d.box(17, floor + 4, 48, 18, floor + 4, 49, DARK)
        d.flight(18, floor + 5, 50, "south", 5, 2, material="polished_blackstone_brick", under=DARK)
        d.line(16, floor + 10, 50, 16, floor + 10, 54, "nether_brick_fence")
        d.line(16, floor + 10, 49, 18, floor + 10, 49, "nether_brick_fence")


tower_stairs(F), tower_stairs(G, True), tower_stairs(22)

# Down to the undercroft, out of the last bay of the aisle
d.flight(21, CRYPT + 1, 47, "south", 7, 2, material="polished_blackstone_brick", under=DARK)
d.line(22, F + 1, 48, 22, F + 1, 52, "nether_brick_fence"), d.line(20, F + 1, 48, 21, F + 1, 48, "nether_brick_fence")
for x in (20, 21):
    for y in range(CRYPT, 1):
        for z in range(42, 57):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "air")

# ------------------------------------------------------------------------------------------------ The legs

def leg(points, radii):
    places = [p(*q) for q in points]
    knee = max(places, key=lambda q: q[1])
    carve([(bend(places, radii), "trim")], keep=True)
    kx, ky, kz = (int(v) for v in knee)
    for up in range(1, 9):                                         # A thorn on the knee, plates down the shin
        if d.get(kx, ky + up, kz) is None:
            d.set(kx, ky + up, kz, "trim"), d.box(kx, ky + up + 1, kz, kx, ky + up + 3, kz, "trim_wall")
            break


THICK = [1.2, 1.35, 1.6, 1.35, 1.0, .5]
leg([(10, 25, 42.5), (17, 32, 43), (23.5, 35.5, 43.2), (28.5, 28, 43.6), (32, 13, 44), (33.2, .5, 44.3)], THICK)
leg([(10, 25, 32.5), (17, 32, 32.2), (23.5, 36, 31.8), (29, 28, 31.4), (32.5, 13, 31), (33.8, .5, 30.7)], THICK)
leg([(13.5, 24, 19), (18, 31, 18), (23.5, 34, 17), (28.5, 26, 16), (31.5, 12, 15), (32.8, .5, 14.4)], THICK)
leg([(8, 24, 6.5), (12.5, 30.5, 5), (17.5, 32, 4.2), (22, 25, 3.4), (25.2, 11, 2.6), (26.6, .5, 2.2)], THICK)
for u, z in ((33, 44), (33, 30), (32, 14), (26, 2)):               # Each claw has cracked the ground it stands on
    for du in range(-2, 3):
        for dz in range(-2, 3):
            if 1 < abs(du) + abs(dz) + (u + z + du * dz) % 2 < 4 and u + du < 36:
                s(u + du, 0, z + dz, "blackstone")
            elif abs(du) + abs(dz) <= 1:
                s(u + du, 0, z + dz, "foundation")

for i, z in enumerate((29, 34, 39, 44, 49)):                       # Thorns along the spine, leaning back
    carve([([((36, 38.5, z + .5), (36, 43.4 + i * .5, z + 2.5), 1.0, .3)], "trim")], keep=True)

# ------------------------------------------------------------------------------------------------ The other half

d.mirror("x")

# ------------------------------------------------------------------------------------------------ West tower: the bells

for y in (32, 40, 41, 42):                                         # The belfry: open lancets between piers
    d.walls(9, y, T1, 19, y, T2, "wall")
d.box(9, 43, T1, 19, 43, T2, DARK)
for z in (T1, T2):
    for x in (9, 14, 19):
        d.box(x, 33, z, x, 39, z, "accent")
for x in (9, 19):
    for z in (T1, 52, T2):
        d.box(x, 33, z, x, 39, z, "accent")
for a in (10, 11, 12, 13, 15, 16, 17, 18):
    edge = a in (10, 13, 15, 18)
    side = ("west", "east") if a in (10, 15) else ("east", "west")
    for z in (T1, T2):
        d.set(a, 33, z, "trim_wall")
        d.set(a, 39, z, stairs("trim", side[0], top=True) if edge else None)
    for x in (9, 19):
        z = a + 38
        d.set(x, 33, z, "trim_wall")
        d.set(x, 39, z, stairs("trim", "north" if a in (10, 15) else "south", top=True) if edge else None)
for x1, z1, x2, z2, side in ((8, T1 - 1, 20, T1 - 1, "south"), (8, T2 + 1, 20, T2 + 1, "north"), (8, T1 - 1, 8, T2 + 1, "east"), (20, T1 - 1, 20, T2 + 1, "west")):
    for y in (31, 42):
        d.box(x1, y, z1, x2, y, z2, lambda x, y, z: stairs("trim", side, top=True) if d.get(x, y, z) in (None,) or split(d.get(x, y, z))[0] == "trim_stairs" else None)
for x in (8, 20):                                                  # Corner turrets
    for z in (T1 - 1, T2 + 1):
        d.box(x, 31, z, x, 43, z, "accent")
        for y in range(44, 47):
            d.set(x, y, z, "trim")
        d.box(x, 47, z, x, 51, z, "trim_wall")
spire = turned_on_lathe((14.5, 44, 52.5), [(0, 5.6), (1.5, 5.0), (4, 3.6), (8, 2.2), (12, 1.2), (16, .55), (17, .3)])
twist = []
for k in range(4):                                                 # Four thorny ridges wind up round it
    points = []
    for i in range(7):
        t = i / 6
        a = math.radians(45 + 90 * k + 150 * t)
        r = 5.6 * (1 - t) ** 1.5 + .5
        points.append((14.5 + math.sin(a) * r, 44 + 15.5 * t, 52.5 + math.cos(a) * r))
    twist.append(bend(points, [1.0, .9, .85, .8, .7, .6, .4]))
turn_out(6, 44, 17, 44, 61, [(spire, "roof")]), carve([(sum(twist, []), "trim")])
d.box(14, 60, 52, 14, 62, 52, "trim_wall")
for x, z in ((14, 48), (14, 56), (10, 52), (18, 52)):              # Lucarnes with a light
    if d.get(x, 45, z):
        d.set(x, 45, z, "shroomlight"), d.set(x, 46, z, "trim")

bell = turned_on_lathe((14.5, 35, 52.5), [(0, 3.2), (.9, 2.9), (1.8, 2.3), (4, 1.9), (5, 1.0), (5.4, .5)])
hollow = turned_on_lathe((14.5, 34, 52.5), [(0, 2.3), (2, 1.6), (4.4, 1.1)])
turn_out(6, 44, 17, 35, 40, [(sculpt.minus(bell, hollow), "exposed_cut_copper")])
d.box(10, 41, 52, 18, 41, 52, log("polished_basalt", "x")), d.box(14, 40, 52, 14, 40, 52, CHAIN)
d.set(14, 39, 52, CHAIN), d.box(14, 34, 52, 14, 38, 52, CHAIN), d.set(14, 33, 52, "polished_blackstone")
for y in (31, 22, G):                                              # The rope goes down through every floor
    d.clear(14, y, 52, 14, y, 52)
for y in range(F + 4, 33):
    d.set(14, y, 52, CHAIN)

# ------------------------------------------------------------------------------------------------ East tower: the ember

E = 57                                                             # Its middle
for x in range(52, 63):
    for z in range(T1, T2 + 1):
        if x in (52, 62) or z in (T1, T2):
            d.set(x, 32, z, "trim_wall")
for x1, z1, x2, z2, side in ((51, T1 - 1, 63, T1 - 1, "south"), (51, T2 + 1, 63, T2 + 1, "north"), (51, T1 - 1, 51, T2 + 1, "east"), (63, T1 - 1, 63, T2 + 1, "west")):
    d.box(x1, 31, z1, x2, 31, z2, lambda x, y, z: stairs("trim", side, top=True) if d.get(x, y, z) is None or split(d.get(x, y, z))[0] == "trim_stairs" else None)
talons = []
for sx in (-1, 1):
    for sz in (-1, 1):
        def out(r, y, sx=sx, sz=sz):
            return E + .5 + sx * r, y, 52.5 + sz * r
        talons.append(bend([out(5.6, 28), out(5.9, 33), out(5.8, 38), out(4.6, 43), out(2.6, 46), out(.9, 47)], [1.3, 1.35, 1.25, 1.1, .8, .25]))
carve([(sum(talons, []), "trim")])
for x in range(E - 4, E + 5):
    for y in range(34, 44):
        for z in range(48, 57):
            if math.dist((x, y, z), (E, 38.6, 52)) < 3.75:
                d.set(x, y, z, "shroomlight" if (x * 3 + y * 5 + z * 7) % 6 < 2 else "magma_block")
d.box(E - 1, 32, 51, E + 1, 32, 53, DARK), d.box(E, 33, 52, E, 34, 52, "gilded_blackstone")
for dx, dz in SIDES.values():
    d.set(E + dx, 33, 52 + dz, stairs("polished_blackstone_brick", next(k for k, v in SIDES.items() if v == (-dx, -dz))))

# ------------------------------------------------------------------------------------------------ Inside the church

def put(x, y, z, *column):
    """A column of blocks, from y upwards; None leaves a gap."""
    for i, block in enumerate(column):
        d.set(x, y + i, z, block)


def seat(x, y, z, back, material="wood"):
    d.set(x, y, z, stairs(material, back))


ONE = F + 1                                                        # The layer on which people's feet stand
for x in (31, 40):                                                 # At the door: basins of lava, to dip a claw in
    put(x, ONE, 54, "polished_blackstone_wall", "lava_cauldron")
for x in (32, 39):
    put(x, ONE, 56, DARK, RED_CANDLES)
for row, z in enumerate((34, 36, 39, 41, 44, 46)):                 # Pews
    for x in range(30, 42):
        if x in (34, 35, 36, 37) or d.get(x, ONE, z) is not None:
            continue
        if row == 0:                                               # The front row is reserved
            d.set(x, ONE, z, "gilded_blackstone" if x in (33, 38) else stairs("polished_blackstone_brick", "south"))
        else:
            d.set(x, ONE, z, stairs("wood", "south"))
d.set(32, ONE, 39, slab("wood")), d.set(32, ONE + 1, 39, "skeleton_skull[rotation=0]")     # He stayed for the whole sermon
d.set(39, ONE, 44, slab("wood")), d.set(39, ONE + 1, 44, "candle[candles=1,lit=false]")

d.flight(31, ONE, 28, "south", 3, 1, material="polished_blackstone_brick", under=DARK)      # The pulpit, on a claw
d.box(31, ONE + 2, 31, 32, ONE + 2, 32, DARK), d.box(32, ONE, 31, 32, ONE + 1, 31, BONE), d.set(31, ONE + 1, 32, stairs(BONE, "north", top=True))
d.set(33, ONE + 2, 31, stairs(BONE, "west", top=True)), d.set(32, ONE + 1, 32, stairs(BONE, "north", top=True))
d.set(31, ONE + 3, 32, "lectern[facing=north]"), d.set(32, ONE + 3, 32, "nether_brick_fence"), d.set(33, ONE + 3, 31, CANDLES), d.set(32, ONE + 4, 32, CANDLES)
d.set(30, ONE + 3, 31, "nether_brick_fence"), d.set(30, ONE + 2, 31, BONE)

for x, out in ((29, 1), (42, -1)):                                 # Racks of candles by the piers
    for z in (37, 42):
        for dz in (-1, 0, 1):
            wall = x - 4 * out
            if d.get(wall, ONE, z + dz) is None:
                put(wall, ONE, z + dz, stairs("polished_blackstone_brick", "east" if out > 0 else "west"), None)
                d.set(wall, ONE + 1, z + dz, "candle[candles=%d,lit=%s]" % (2 + (z + dz) % 3, "true" if dz else "false"))

# The petty chapels, west: greed, gluttony, sloth
d.box(19, ONE, 33, 19, ONE + 2, 36, "iron_bars"), d.clear(19, ONE, 35, 19, ONE + 1, 35)
put(16, ONE, 33, "raw_gold_block", "gilded_blackstone", "light_weighted_pressure_plate"), put(16, ONE, 34, "gilded_blackstone", "light_weighted_pressure_plate")
put(17, ONE, 33, "gilded_blackstone", "light_weighted_pressure_plate"), put(16, ONE, 36, "gilded_blackstone", "decorated_pot")
d.loot(16, ONE, 35, "shop", "east"), d.set(18, ONE, 36, "light_weighted_pressure_plate"), d.set(18, ONE, 33, "hopper[facing=down]")
d.box(16, ONE, 39, 16, ONE, 40, "wood"), put(16, ONE + 1, 39, "cake[bites=4]"), put(16, ONE + 1, 40, "red_candle_cake[lit=true]")
put(16, ONE, 38, "smoker[facing=east]", "decorated_pot"), put(16, ONE, 41, "barrel[facing=up]", "cake[bites=0]")
put(18, ONE, 38, "barrel[facing=up]"), d.loot(17, ONE, 41, "kitchen", "north"), seat(17, ONE, 39, "east"), seat(17, ONE, 40, "east")
d.box(16, ONE, 43, 16, ONE, 46, stairs("wood", "west")), seat(17, ONE, 43, "north"), d.set(17, ONE, 46, "gray_wool"), d.set(17, ONE, 45, "gray_carpet"), d.set(17, ONE, 44, "red_carpet")
d.set(18, ONE, 46, "wood_slab[type=bottom]"), put(16, ONE + 1, 45, "white_carpet")
for z in (35, 39, 44):
    d.set(17, 8, z, HANGING)

# Confessions, east: ordinary, express, and one that is out of order
for n, (a, e) in enumerate(BAYS[:3]):
    d.box(52, ONE, a + 1, 54, ONE + 2, a + 1, "wood")              # A wall with a grille between the two seats
    d.set(53, ONE + 1, a + 1, "iron_bars")
    d.set(54, ONE, a, stairs("wood", "east")), d.set(54, ONE, a + 2, stairs("wood", "east")), d.set(54, ONE, e, "wood")
    d.set(54, ONE + 1, e, "candle[candles=2,lit=%s]" % ("true" if n < 2 else "false"))
    d.set(52, ONE + 3, a + 2, HANGING if n < 2 else LAMP)
    d.set(52, ONE, a + 1, "gilded_blackstone")
d.box(52, ONE, 43, 52, ONE + 1, 46, "iron_bars"), d.set(53, ONE, 45, "cobweb"), d.set(52, ONE + 1, 45, "iron_bars"), d.clear(52, ONE, 46, 52, ONE + 1, 46)
d.box(53, ONE, 40, 53, ONE, 40, "hopper[facing=east]")             # Express: name, sin, next
for z in (33, 38):                                                 # Take a number
    put(47, ONE, z, "polished_blackstone_wall", "dispenser[facing=west]")
for z in (35, 37, 39):
    d.set(48, ONE, z, "nether_brick_fence"), d.set(50, ONE, z, "nether_brick_fence")
    d.set(49, ONE, z, "iron_chain[axis=x]") if z != 37 else None

# The toll counter by the door
d.box(41, ONE, 54, 41, ONE, 56, "polished_blackstone"), d.set(42, ONE, 54, "polished_blackstone")
d.set(41, ONE + 1, 55, "bell[attachment=floor,facing=west]"), d.set(41, ONE + 1, 56, "light_weighted_pressure_plate"), d.set(41, ONE + 1, 54, "iron_bars")
d.set(42, ONE, 56, "polished_blackstone_brick_stairs[facing=south,half=bottom]")
d.box(30, ONE, 55, 30, ONE, 56, stairs("wood", "west"))

# The organ, on the loft under the eye
for u in range(2, 7):
    for x in (35 - u, 36 + u):
        tall = (4, 5, 7, 6, 5)[u - 2]
        d.set(x, G + 1, 53, DARK), d.set(x, G + 2, 53, "polished_blackstone_brick_slab[type=top]")
        for y in range(G + 3, G + 2 + tall):
            d.set(x, y, 53, "quartz_pillar[axis=y]" if u % 2 else "polished_basalt[axis=y]")
        d.set(x, G + 2 + tall, 53, "polished_calcite_wall" if u % 2 else "polished_blackstone_wall")
        d.set(x, G + 1, 52, stairs("polished_blackstone_brick", "south")) if d.get(x, G + 1, 52) is None else None
d.box(33, G + 1, 51, 38, G + 1, 51, "note_block"), d.box(34, G + 2, 51, 37, G + 2, 51, "white_carpet")
d.set(33, G + 2, 51, CANDLES), d.set(38, G + 2, 51, CANDLES), d.box(35, G + 1, 50, 36, G + 1, 50, stairs("wood", "north"))
d.box(34, G + 1, 53, 37, G + 1, 53, DARK), d.box(34, G + 2, 53, 37, G + 2, 53, "lodestone")
for x in (30, 41):
    seat(x, G + 1, 49, "north"), d.set(x, G + 1, 50, "wood_fence")

# Galleries. West: the former archdeacons, and a pedestal that waits. East: the choir, and the spare candles
for i, z in enumerate((32, 35, 38, 41, 44)):
    put(20, G + 1, z, "polished_blackstone", "polished_blackstone_wall" if i == 3 else "gilded_blackstone")
    d.set(20, G + 3, z, None if i == 3 else "wither_skeleton_skull[rotation=4]" if i % 2 else "skeleton_skull[rotation=4]")
for z in (34, 40, 45):
    d.box(23, G + 1, z, 24, G + 1, z, stairs("wood", "south"))
d.loot(20, G + 1, 47, "books", "east"), d.set(20, G + 1, 48, "lectern[facing=east]"), d.set(20, G + 1, 50, "barrel[facing=up]")
for z in (33, 35, 38, 40):
    d.set(50, G + 1, z, "note_block" if z % 5 == 0 else "lectern[facing=west]"), d.set(51, G + 1, z, "wood_slab[type=bottom]")
for z, tall in ((43, 3), (44, 5), (45, 2), (46, 4), (48, 3)):
    d.box(51, G + 1, z, 51, G + tall, z, "calcite")
    d.set(51, G + 1 + tall, z, "candle[candles=1,lit=false]")
d.loot(50, G + 1, 45, "warehouse", "west")

# The seat of the throne: they had to put a chair on it
seat(35, G + 1, 6, "north", "wood"), d.set(36, G + 1, 6, "wood_fence"), d.set(36, G + 2, 6, "wood_pressure_plate")
d.loot(37, G + 1, 5, "treasure", "south"), d.set(34, G + 1, 5, "flower_pot"), d.box(33, G + 1, 7, 33, G + 1, 7, "soul_lantern[hanging=false]")
d.set(35, G + 1, 7, "red_carpet")

for angle in (45, 90, 135, 225, 270, 315):                         # Bowls of soul fire round the pit
    a = math.radians(angle)
    x, z = round(35.5 + math.sin(a) * 11.8), round(CZ - math.cos(a) * 11.8)
    if d.get(x, ONE, z) is None:
        put(x, ONE, z, "polished_blackstone_wall", "soul_soil", "soul_fire")

# ------------------------------------------------------------------------------------------------ The undercroft

LOW = CRYPT + 1
for z in RIBS:
    for x in (30, 41):
        d.box(x, LOW, z, x, F - 1, z, "polished_basalt[axis=y]"), d.set(x, LOW, z, "gilded_blackstone")
        d.set(x - 1, F - 1, z, stairs("polished_blackstone_brick", "east", top=True)), d.set(x + 1, F - 1, z, stairs("polished_blackstone_brick", "west", top=True))
    d.set(35, F - 1, z, CHAIN), d.set(35, F - 2, z, HANGING if z != 42 else LAMP)
for x1, x2, head in ((26, 27, 1), (44, 45, -1)):                   # Demons asleep on two shelves
    for a in (38, 47, 52):
        for y in (LOW, LOW + 3):
            for z in range(a, a + 4):
                for x in (x1, x2):
                    d.set(x, y, z, "air" if y <= 0 else None), d.set(x, y + 1, z, "air" if y + 1 <= 0 else None)
                    if y + 1 > 0:
                        d.clear(x, y + 1, z, x, y + 1, z)
            inner, outer = (x1, x2) if head > 0 else (x2, x1)
            for z in range(a, a + 4):
                d.set(inner, y, z, DARK if y < 0 else DARKER)
                d.set(outer, y, z, "blackstone_slab[type=bottom]" if (a + y) % 2 else "crimson_slab[type=bottom]")
            d.set(inner, y + 1, a, "skeleton_skull[rotation=%d]" % (4 if head > 0 else 12)) if (a + y + x1) % 3 else d.set(inner, y + 1, a, "candle[candles=1,lit=false]")
for z1, block in ((38, "polished_blackstone"), (47, "gilded_blackstone")):                 # Two founders in the middle; one lid is ajar
    d.box(35, LOW, z1, 36, LOW, z1 + 3, block)
    d.box(35, LOW + 1, z1, 36, LOW + 1, z1 + 3, slab("polished_blackstone_brick"))
    d.set(35, LOW + 1, z1 + 4, None), d.set(35, LOW, z1 - 1, "polished_blackstone_wall"), d.set(35, LOW + 1, z1 - 1, CANDLES)
d.loot(35, LOW, 50, "armory", "west"), d.set(35, LOW + 1, 50, "air")
d.set(34, LOW, 49, "polished_blackstone_brick_slab[type=bottom]")

# West: where the acolytes change, and wait, and drink something black
d.box(20, LOW, 41, 25, F - 1, 41, DARK), d.box(46, LOW, 41, 51, F - 1, 41, DARK)
for z, banner in ((32, "black"), (33, "red"), (34, "black"), (36, "black")):
    d.set(20, LOW + 1, z, banner + "_wall_banner[facing=east]")
d.box(20, LOW, 37, 20, LOW, 39, "barrel[facing=east]"), d.set(20, LOW + 1, 38, "flower_pot"), d.set(20, LOW + 1, 37, "wither_skeleton_skull[rotation=4]")
d.box(22, LOW, 40, 24, LOW, 40, "polished_blackstone"), d.set(22, LOW + 1, 40, "brewing_stand"), d.set(23, LOW + 1, 40, "flower_pot"), d.set(24, LOW, 40, "cauldron"), d.set(21, LOW, 40, "smoker[facing=north]")
put(23, LOW, 36, "wood_fence", "wood_pressure_plate"), put(23, LOW, 37, "wood_fence", "wood_pressure_plate")
seat(22, LOW, 36, "west"), seat(24, LOW, 37, "east"), seat(22, LOW, 37, "west")
d.box(21, LOW, 31, 23, LOW, 31, stairs("wood", "north")), d.loot(25, LOW, 31, "home", "south"), d.set(23, F - 1, 34, "soul_lantern[hanging=true]"), d.set(23, F - 1, 38, LAMP)
d.loot(25, LOW, 40, "kitchen", "north")
# East: the counting office
d.box(46, LOW, 36, 47, F - 1, 36, "air")
d.box(48, LOW, 33, 49, LOW, 33, "wood"), d.box(48, LOW, 37, 49, LOW, 37, "wood"), seat(48, LOW, 32, "north"), seat(49, LOW, 38, "south")
d.set(48, LOW + 1, 33, "light_weighted_pressure_plate"), d.set(49, LOW + 1, 33, CANDLES), d.set(48, LOW + 1, 37, "light_weighted_pressure_plate"), d.set(49, LOW + 1, 37, "lantern[hanging=false]")
d.box(51, LOW, 34, 51, LOW + 1, 38, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
d.box(48, LOW, 40, 51, LOW + 2, 40, "iron_bars"), d.box(48, LOW, 39, 48, LOW + 2, 40, "iron_bars"), d.clear(48, LOW, 39, 51, LOW + 2, 40)
d.box(47, LOW, 39, 51, LOW + 2, 39, "iron_bars"), d.set(49, LOW, 39, "air"), d.set(49, LOW + 1, 39, "air"), d.box(47, LOW, 40, 47, LOW + 2, 40, "iron_bars")
for y in (LOW, LOW + 1, LOW + 2):
    for x in range(48, 52):
        d.set(x, y, 40, "air" if y <= 0 else None)
d.loot(51, LOW, 40, "treasure", "north"), d.set(50, LOW, 40, "raw_gold_block"), d.set(50, LOW + 1, 40, "light_weighted_pressure_plate")
d.loot(46, LOW, 31, "office", "south"), d.set(49, F - 1, 35, "soul_lantern[hanging=true]")
# Beside the stairs: spare candles in the west, lost property in the east
for x, z, tall in ((25, 50, 3), (25, 51, 4), (24, 51, 2), (25, 52, 2), (25, 54, 4), (24, 55, 3), (25, 56, 5), (23, 56, 2)):
    d.box(x, LOW, z, x, LOW + tall - 1, z, "calcite"), d.set(x, LOW + tall, z, "candle[candles=1,lit=false]")
d.loot(22, LOW, 56, "warehouse", "north"), d.set(25, LOW, 47, "barrel[facing=up]"), d.set(25, LOW, 48, "barrel[facing=up]"), d.set(25, LOW + 1, 48, "white_candle[candles=4,lit=false]")
for z, block in ((48, "barrel[facing=up]"), (49, "decorated_pot"), (51, "wood_shelf[facing=east]"), (52, "barrel[facing=up]"), (54, "jukebox"), (55, "target"), (56, "barrel[facing=up]")):
    d.set(46, LOW, z, block)
d.set(46, LOW + 1, 48, "skeleton_skull[rotation=5]"), d.set(46, LOW + 1, 52, "lightning_rod[facing=up]"), d.set(46, LOW + 1, 56, "red_carpet"), d.set(46, LOW + 1, 55, "copper_lantern[hanging=false]")
d.loot(49, LOW, 56, "home", "north"), d.set(47, LOW, 56, "note_block"), d.set(48, LOW, 56, "cauldron")
for x in (23, 48):
    d.set(x, F - 1, 45, "soul_lantern[hanging=true]"), d.set(x, F - 1, 52, LAMP)
put(37, LOW, 27, "wood_slab[type=bottom]"), put(38, LOW, 28, "polished_blackstone", "lantern[hanging=false]")       # Somebody fishes here

# ------------------------------------------------------------------------------------------------ Rooms in the towers

def table(x, y, z, top="wood_pressure_plate"):
    put(x, y, z, "wood_fence", top)


# West, ground: the ropes; then the ringers' room; then the workshop; then the bell itself
d.box(13, ONE, 48, 16, ONE, 48, stairs("wood", "north")), d.set(17, ONE, 48, "barrel[facing=up]"), d.set(17, ONE + 1, 48, "lantern[hanging=false]")
d.set(13, ONE, 51, "polished_blackstone_wall"), d.set(15, ONE, 53, "polished_blackstone_wall"), d.set(13, ONE, 53, "polished_blackstone_wall"), d.set(15, ONE, 51, "polished_blackstone_wall")
d.loot(18, ONE, 51, "tools", "west"), d.set(18, F + 6, 52, "soul_wall_torch[facing=west]")
table(14, G + 1, 54), seat(13, G + 1, 54, "west"), seat(15, G + 1, 54, "east"), d.set(15, G + 1, 56, "polished_blackstone"), d.set(15, G + 2, 56, "brewing_stand")
d.set(14, G + 1, 56, "smoker[facing=north]"), d.set(16, G + 1, 56, "cauldron"), d.loot(13, G + 1, 56, "kitchen", "north"), d.set(13, 21, 53, CHAIN), d.set(13, 20, 53, HANGING)
for x in (13, 16):                                                 # Something soft for the ears
    d.set(x, G + 1, 51, "gray_wool"), d.set(x, G + 2, 51, "red_carpet")
d.set(16, 23, 49, "smithing_table"), d.set(15, 23, 49, "grindstone[face=floor,facing=south]"), d.set(14, 23, 49, "damaged_anvil[facing=east]")
d.set(13, 23, 49, "bell[attachment=floor,facing=south]"), d.loot(18, 23, 48, "tools", "south"), d.set(18, 23, 49, "exposed_cut_copper"), d.set(18, 24, 49, "bell[attachment=floor,facing=west]")
d.set(15, 30, 50, CHAIN), d.set(15, 29, 50, HANGING), d.set(17, 23, 50, "exposed_cut_copper_stairs[facing=west,half=bottom]")
d.loot(18, 32, 48, "treasure", "west"), d.set(17, 32, 48, "wood_slab[type=bottom]"), d.set(18, 32, 56, "barrel[facing=up]"), d.set(18, 33, 56, "lantern[hanging=false]")

# East, ground: the shop, for who would leave without a souvenir; the choir's room; the sacristan; the ember
d.box(55, ONE, 51, 55, ONE, 53, "wood"), d.box(56, ONE, 51, 57, ONE, 51, "wood"), d.set(55, ONE + 1, 52, "bell[attachment=floor,facing=west]"), d.set(55, ONE + 1, 53, RED_CANDLES), d.set(56, ONE + 1, 51, "skeleton_skull[rotation=8]")
for x in range(55, 60):
    d.set(x, ONE, 48, "wood"), d.set(x, ONE + 1, 48, ("candle[candles=4,lit=false]", "red_candle[candles=3,lit=false]", "skeleton_skull[rotation=8]", "black_candle[candles=2,lit=false]", "decorated_pot")[x - 55])
    d.set(x, ONE + 2, 48, "wood_slab[type=top]"), d.set(x, ONE + 3, 48, ("lantern[hanging=false]", "wither_skeleton_skull[rotation=8]", "soul_lantern[hanging=false]", "purple_candle[candles=3,lit=false]", "red_candle[candles=1,lit=false]")[x - 55])
d.loot(57, ONE, 53, "shop", "west"), d.set(58, ONE, 52, "barrel[facing=up]"), d.set(56, F + 5, 52, HANGING), d.box(56, F + 6, 52, 56, G - 1, 52, CHAIN)
for x, z in ((57, 51), (57, 53), (55, 51), (55, 53)):
    d.set(x, G + 1, z, "lectern[facing=%s]" % ("north" if z == 53 else "south"))
d.set(56, G + 1, 52, "jukebox"), d.set(57, G + 1, 56, "note_block"), d.set(56, G + 1, 56, "note_block"), d.loot(58, G + 1, 56, "books", "north"), d.set(55, G + 1, 56, "wood"), d.set(55, G + 2, 56, RED_CANDLES)
d.set(56, 21, 52, CHAIN), d.set(56, 20, 52, LAMP)
d.box(55, 23, 50, 57, 23, 50, "crimson_slab[type=bottom]"), d.set(58, 23, 50, "polished_blackstone"), d.set(58, 24, 50, "candle[candles=1,lit=true]"), d.set(55, 23, 49, "wood"), d.set(56, 23, 49, "wood"), d.set(57, 23, 49, "wood"), d.set(55, 24, 50, "skeleton_skull[rotation=12]")
table(56, 23, 53), seat(57, 23, 53, "east"), d.loot(53, 23, 48, "home", "south"), d.set(54, 23, 48, "wood_shelf[facing=south]"), d.set(56, 29, 52, HANGING), d.set(56, 30, 52, CHAIN), d.set(56, 24, 53, "flower_pot")

# Something on the bare walls and floors of the towers
for x, z, facing, colour in ((14, 56, "north", "red"), (12, 48, "south", "black")):
    d.set(x, G + 4, z, f"{colour}_wall_banner[facing={facing}]")
for x1, z1, x2, z2, y, colour in ((13, 52, 16, 53, G, "red"), (53, 51, 53, 54, G, "purple"), (57, 52, 59, 54, 22, "orange"), (13, 50, 17, 52, 22, "gray")):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, y + 1, z) is None and d.get(x, y, z) == "floor":
                d.set(x, y + 1, z, ("black" if (x + z) % 4 == 0 else colour) + "_carpet")
for x, y, z, facing, colour in ((57, 25, 48, "south", "orange"), (55, 25, 48, "south", "black"), (57, 16, 56, "north", "purple"), (59, 16, 56, "north", "purple"), (16, 25, 48, "south", "red"),
                                (61, 7, 52, "west", "red"), (61, 25, 52, "west", "orange"), (10, 25, 52, "east", "gray"), (10, 7, 49, "east", "red"), (12, 7, 48, "south", "black")):
    d.set(x, y, z, f"{colour}_wall_banner[facing={facing}]") if d.get(x, y, z) is None and d.get(x, y - 1, z) is None else None
for x, y, z in ((16, 21, 54), (56, 21, 54), (12, 12, 53), (58, 12, 54), (53, 30, 54), (12, 30, 54)):
    d.set(x, y, z, "lantern[hanging=true]") if d.get(x, y, z) is None else None

# ------------------------------------------------------------------------------------------------ Outside

def free(x, z, high=3):
    return all(d.get(x, y, z) is None for y in range(1, high + 1))


def fence(x, z, tall):
    if free(x, z):
        d.set(x, 1, z, "foundation"), d.box(x, 2, z, x, 1 + tall, z, "trim_wall")


for z in range(0, 72):                                             # A low wall with teeth round the whole plot
    if z not in (23, 24, 25, 60, 61, 62):
        fence(0, z, 3 if z % 4 == 0 else 1), fence(71, z, 3 if z % 4 == 0 else 1)
for x in list(range(1, 25)) + list(range(47, 71)):
    fence(x, 71, 4 if x % 4 == 0 else 1)
for x in range(1, 71):
    if x not in range(33, 39):
        fence(x, 0, 3 if x % 4 == 0 else 1)
for x, inward in ((25, 1), (46, -1)):                              # Gateposts: jaws set on end
    d.box(x - inward, 1, 69, x, 1, 71, "foundation"), d.box(x - inward, 2, 69, x, 4, 70, "accent")
    put(x, 5, 70, "trim", "bone_block", "polished_calcite_wall"), put(x - inward, 5, 70, "bone_block", "bone_block", "bone_block", "polished_calcite_wall")
    put(x, 5, 69, "lantern[hanging=false]"), put(x - inward, 5, 69, "trim_slab[type=bottom]")

for x1 in (4, 54):                                                 # Two pools of lava, with teeth in them
    d.box(x1, -1, 62, x1 + 13, -1, 66, "blackstone"), d.box(x1 - 1, -1, 61, x1 + 14, 0, 67, "foundation"), d.box(x1, 0, 62, x1 + 13, 0, 66, "lava")
    d.walls(x1 - 1, 1, 61, x1 + 14, 1, 67, "trim_wall")
    for x in (x1 - 1, x1 + 14):
        for z in (61, 67):
            put(x, 1, z, "trim", "soul_soil", "soul_fire")
    for i, x in enumerate(range(x1 + 1, x1 + 13, 2)):
        d.set(x, 0, 64, "bone_block"), d.box(x, 1, 64, x, (2, 3, 4, 4, 3, 2)[i], 64, "bone_block"), d.set(x, (3, 4, 5, 5, 4, 3)[i], 64, "polished_calcite_wall")
for z in (66, 68):                                                 # The queue for the service before last
    for x in (39, 41, 43):
        d.set(x, 1, z, "nether_brick_fence")
    for x in (40, 42):
        d.set(x, 1, z, "iron_chain[axis=x]")
d.box(47, 1, 68, 51, 1, 70, "air")                                 # Pardons, one window, cash only
d.walls(48, 1, 68, 52, 3, 70, "wood"), d.box(49, 2, 68, 51, 3, 68, "air"), d.box(49, 1, 69, 51, 3, 69, "air"), d.set(52, 1, 69, "air"), d.set(52, 2, 69, "air")
d.box(47, 4, 67, 53, 4, 70, slab("roof")), d.box(48, 5, 69, 52, 5, 69, slab("roof")), d.set(50, 5, 69, "trim"), d.set(50, 6, 69, "trim_wall")
d.loot(49, 1, 69, "shop", "east"), d.set(50, 2, 68, "light_weighted_pressure_plate"), d.set(51, 2, 68, "candle[candles=2,lit=false]")

# The churchyard
graves = 0
for z in range(17, 45, 5):
    for x in range(4, 13, 3):
        if all(free(x + a, z + c) for a in (0, 1) for c in (0, 1, 2)) and not (z == 27 and x == 7):
            kind = (x * 5 + z * 3) % 6
            put(x, 1, z, *(("trim", "trim_wall"), ("accent", "trim", "trim_slab[type=bottom]"), ("trim_wall", "trim_wall", "trim_wall"), ("foundation", "trim_stairs[facing=west,half=bottom]"),
                           ("accent", "wither_skeleton_skull[rotation=0]"), ("trim_slab[type=bottom]",))[kind])
            d.set(x, 0, z + 1, "soul_soil"), d.set(x, 0, z + 2, "soul_soil")
            d.set(x, 1, z + 1, "red_candle[candles=2,lit=true]") if kind == 1 else None
            graves += 1
d.dig(7, -2, 28, 8, 0, 30), d.set(7, 0, 30, "ladder[facing=north]"), d.set(7, -1, 30, "ladder[facing=north]"), d.set(7, -2, 30, "ladder[facing=north]")
d.box(6, 1, 31, 8, 1, 31, "netherrack"), d.set(7, 2, 31, "netherrack"), d.set(8, -2, 28, stairs("wood", "east"))         # The digger reads down there
d.set(7, -2, 28, "lantern[hanging=false]"), d.set(9, 1, 28, "barrel[facing=up]"), put(6, 1, 27, "trim", "trim_wall")
d.box(4, 1, 6, 10, 5, 12, "wall"), d.box(5, 1, 7, 9, 4, 11, "air"), d.box(5, 0, 7, 9, 0, 11, RED)      # A tomb with a door
d.box(7, 1, 12, 7, 3, 12, "air"), d.box(4, 1, 6, 4, 6, 6, "accent"), d.box(10, 1, 6, 10, 6, 6, "accent"), d.box(4, 1, 12, 4, 6, 12, "accent"), d.box(10, 1, 12, 10, 6, 12, "accent")
d.hip_roof(4, 6, 10, 12, 6)
for x in (4, 10):
    for z in (6, 12):
        put(x, 6, z, "trim", "trim_wall", "trim_wall")
put(7, 10, 9, "trim_wall", "trim_wall"), d.set(6, 3, 12, "accent"), d.set(8, 3, 12, "accent"), d.set(7, 4, 13, stairs("trim", "north", top=True)), d.set(6, 4, 13, stairs("trim", "north", top=True)), d.set(8, 4, 13, stairs("trim", "north", top=True))
d.box(6, 1, 8, 8, 1, 9, DARK), d.box(6, 2, 8, 8, 2, 9, slab("polished_blackstone_brick")), d.loot(5, 1, 7, "armory", "south"), d.set(9, 1, 7, "polished_blackstone"), d.set(9, 2, 7, CANDLES), d.set(5, 1, 11, "decorated_pot")

# The works yard: vats of wax, a rack of candles, the hearse, and the corner where one smokes
for z in (20, 24):
    d.box(62, 1, z, 64, 1, z + 2, "foundation"), d.set(63, 1, z + 1, "magma_block"), d.walls(62, 2, z, 64, 2, z + 2, "accent"), d.set(63, 2, z + 1, "calcite")
    d.set(63, 3, z + 1, "candle[candles=1,lit=false]"), d.set(61, 1, z + 1, stairs("trim", "east"))
d.box(66, 1, 19, 66, 3, 19, "wood_fence"), d.box(66, 1, 27, 66, 3, 27, "wood_fence"), d.box(66, 4, 19, 66, 4, 27, log("wood_log", "z"))
for z in range(20, 27):
    d.set(66, 3, z, CHAIN), d.set(66, 2, z, "polished_calcite_wall") if z % 2 else d.set(66, 2, z, CHAIN)
d.box(61, 1, 33, 64, 1, 39, "air")
for z in (34, 38):
    d.set(61, 1, z, "wood_trapdoor[facing=west,half=bottom,open=true]"), d.set(65, 1, z, "wood_trapdoor[facing=east,half=bottom,open=true]")
d.box(62, 1, 34, 64, 1, 34, log("wood_log", "x")), d.box(62, 1, 38, 64, 1, 38, log("wood_log", "x")), d.box(62, 2, 33, 64, 2, 39, "wood_slab[type=bottom]")
d.box(63, 3, 34, 63, 3, 37, "polished_blackstone"), d.set(63, 4, 34, "wither_skeleton_skull[rotation=0]"), d.set(62, 3, 33, "wood_fence"), d.set(64, 3, 33, "wood_fence"), d.set(62, 3, 39, "wood_fence"), d.set(64, 3, 39, "wood_fence")
d.box(62, 4, 33, 64, 4, 33, slab("wood")), d.set(62, 4, 39, "lantern[hanging=false]"), d.set(64, 4, 39, "lantern[hanging=false]"), d.box(63, 2, 40, 63, 2, 42, "wood_fence")
d.set(64, 1, 8, "soul_campfire[lit=true]")
for x, z, block in ((62, 8, log("wood_log", "z")), (64, 6, log("wood_log", "x")), (66, 9, stairs("wood", "east")), (64, 10, "barrel[facing=up]"), (65, 6, log("wood_log", "x"))):
    d.set(x, 1, z, block) if free(x, z) else None
for z in (12, 13):
    d.set(59, 1, z, "cauldron") if free(59, z) else None
for x, z in ((57, 20), (57, 26)):
    d.set(x, 1, z, stairs("wood", "west")), d.set(x, 1, z + 1, stairs("wood", "west"))
d.save()
