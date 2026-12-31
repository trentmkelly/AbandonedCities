"""The heart of the sunken city: a hill in terraces, a palace built into it, and on the summit the house of the great crystal.

  Summit   a round hall under a dome of curved leaves that turn about two hubs, north and south. The western leaves are up,
           the eastern ones rolled down over each other, so the crystal stands in the open to the east and above
  Crystal  a hollow glass, cut in facets, over a beacon; four arms hold the capstone over its tip. The beam runs up the
           column at 32, 32, where nothing but glass and water may ever stand
  Terrace  gardens of glass, leaning pylons, flying ribs. Cascades fall on the diagonals from four springs. Two of the springs
           are wells: north-east (cold) to a dry garden, south-west (hot) to the crypt under everything
  Palace   lower rooms on layer 0, upper ones on layer 5. North-east baths and the bedchamber, south-east the hall of the ten thrones,
           south-west the crystal cutters and the shipwrights, north-west the archive; smaller rooms on the axes
  Engine   round, under the hall, two storeys of the palace deep and one below ground. Its ceiling is open around the pillar, and leads up into the crystal
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..", "..", "monuments")]
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs, turned
import numpy as np
from sculpt import CORNERS, MATRIX, PATTERNS, curve, limb, minus, ring, shaped, turned_on_lathe, union

d = Design("crystal_house", "House of the great crystal", type="heart", size=65, world="deep")

C, M = 32, 32.5                                         # Middle block, and the middle of it for sculpt
COP, CUT, GRATE, CHIS = "waxed_copper_block", "waxed_cut_copper", "waxed_copper_grate", "waxed_chiseled_copper"
BULB = "waxed_copper_bulb[lit=true]"
LAMP, PEARL, GOLD = "sea_lantern", "pearlescent_froglight", "gold_block"
SKY, WHITE, CYAN, BLUE, VIOLET, PINK = (c + "_stained_glass" for c in ("light_blue", "white", "cyan", "blue", "purple", "magenta"))
LINING, AMETHYST = "calcite", "amethyst_block"
NE, SE, SW, NW = 45, 135, 225, 315

CELLS = []
for x in range(65):
    for z in range(65):
        r = math.hypot(x - C, z - C)
        if r < 32:
            CELLS.append((x, z, x - C, z - C, r, math.degrees(math.atan2(x - C, C - z)) % 360))


# ------------------------------------------------------------------------------------------------ Tools

def put(x, y, z, block):
    """Like d.set, but keeps to the round plot."""
    if math.hypot(x - C, z - C) < 32:
        d.set(x, y, z, block)


def off(a, b):
    """Degrees from b to a, between -180 and 180."""
    return (a - b + 180) % 360 - 180


def P(a, r):
    """The block at this compass bearing (0 north, 90 east) and distance."""
    return round(C + r * math.sin(math.radians(a))), round(C - r * math.cos(math.radians(a)))


def disc(r1, r2, y1, y2, block, where=None):
    """Everything between two radii. `block` may be a function of x, y, z, r, angle; None clears."""
    for x, z, dx, dz, r, a in CELLS:
        if r1 < r <= r2 and (where is None or where(dx, dz, r, a)):
            for y in range(y1, y2 + 1):
                if block is None:
                    d.blocks.pop((x, y, z), None)
                else:
                    d.set(x, y, z, block(x, y, z, r, a) if callable(block) else block)


def spoke(a, r1, r2, half, y1, y2, block):
    """A straight strip along bearing a, `half` blocks to each side of its middle line."""
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
    disc(0, 32.01, y1, y2, block, lambda dx, dz, r, _: r1 < dx * s + dz * c <= r2 and abs(dx * c - dz * s) <= half)


def out(x, z):
    """The side that looks away from the middle."""
    dx, dz = x - C, z - C
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


def inn(x, z):
    return opposite(out(x, z))


def four(dx, y, dz, block):
    """Draws in the south and, turned, on the other three sides."""
    for turn in range(4):
        put(C + dx, y, C + dz, turned(block, turn) if isinstance(block, str) else block)
        dx, dz = -dz, dx


def carve(parts, low, high, only_full=(), bias=.5, span=32):
    """As in sculpt, but quick, a few layers at a time, and it spares whatever is there. Parts are (shape, material), the last one on top."""
    n = 2 * span + 1
    fine = (np.arange(n * 4, dtype=np.float32) + .5) / 4
    full = np.array(MATRIX, np.float32)
    size = full.sum(axis=1)
    for y0 in range(low, high + 1, 3):
        tall = min(3, high + 1 - y0)
        x, y, z = np.meshgrid(C - span + fine, y0 + fine[:tall * 4], C - span + fine, indexing="ij", sparse=True)
        owner = np.full((n * 4, tall * 4, n * 4), -1, np.int8)
        for i, (shape, _) in enumerate(parts):
            owner[np.broadcast_to(shape(x, y, z), owner.shape) <= 0] = i
        corners = (owner >= 0).reshape(n * 2, 2, tall * 2, 2, n * 2, 2).mean(axis=(1, 3, 5), dtype=np.float32)
        cells = np.stack([corners[a::2, b::2, c::2] for a, b, c in CORNERS], axis=-1)
        for bx, by, bz in np.argwhere(cells.max(axis=-1) > bias):
            at = int(bx) + C - span, int(by) + y0, int(bz) + C - span
            gain = full @ (cells[bx, by, bz] - bias) - .001 * size
            best = int(np.argmax(gain))
            if gain[best] <= .12 or at in d.blocks:
                continue
            cell = owner[bx * 4:bx * 4 + 4, by * 4:by * 4 + 4, bz * 4:bz * 4 + 4]
            material = parts[int(np.bincount(cell[cell >= 0]).argmax())][1]
            put(*at, material if best == 0 or material in only_full else shaped(material, PATTERNS[best][0]))


def lathe(profile):
    return turned_on_lathe((M, 0, M), profile)


def crystal(base, tip, radius, glass, core=None, taper=.4, sides=6, twist=0):
    """A leaning crystal of glass cut with facets, the same glass on every facet, its heart of another block."""
    b, t = np.array(base, float), np.array(tip, float)
    axis = t - b
    length = np.linalg.norm(axis)
    axis /= length
    side = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < .9 else (1.0, 0, 0))
    side /= np.linalg.norm(side)
    other = np.cross(axis, side)
    reach = int(radius + 2)
    for x in range(int(min(b[0], t[0])) - reach, int(max(b[0], t[0])) + reach + 1):
        for z in range(int(min(b[2], t[2])) - reach, int(max(b[2], t[2])) + reach + 1):
            for y in range(int(min(b[1], t[1])), int(max(b[1], t[1])) + 1):
                p = np.array((x, y, z)) - b
                along = p @ axis / length
                if not 0 <= along <= 1.01:
                    continue
                u, v = p @ side, p @ other
                angle = math.degrees(math.atan2(v, u)) + twist
                facet = 360 / sides
                size = math.hypot(u, v) * math.cos(math.radians((angle % facet) - facet / 2))
                limit = max(.45, radius * min(1, (1.02 - along) / taper))
                if size <= limit:
                    put(x, y, z, core if core and size < .6 and along < .86 else glass[int(angle // facet) % len(glass)])


def door(a, r1, r2, half, y1, y2):
    spoke(a, r1, r2, half, y1, y2, None)


# ------------------------------------------------------------------------------------------------ The ground

axis = lambda dx, dz: min(abs(dx), abs(dz))
stair_side = lambda dx, dz, r, a: axis(dx, dz) > 5

disc(-1, 32.01, 0, 0, lambda x, y, z, r, a: "trim" if r > 31 or 28.4 < r <= 29.3 else "paving_2" if r > 24.5 else "floor")
disc(-1, 32.01, -1, -1, "foundation")
# The ring canal, its bed of blue ice with lights at even distances
disc(29.3, 31, 0, 0, "water", stair_side)
disc(29.3, 31, -1, -1, lambda x, y, z, r, a: LAMP if a % 11.25 < 2 else "blue_ice", stair_side)
disc(29.3, 31, -2, -2, "foundation", stair_side)
# Seams of light in the gallery's floor
disc(25.2, 26.2, 0, 0, lambda x, y, z, r, a: LAMP if a % 9 < 2 else CUT)

# ------------------------------------------------------------------------------------------------ Terraces and walls of the palace

LOW, UP = 5, 10                                         # Layers of the terrace and of the summit
disc(-1, 27.9, LOW, LOW, lambda x, y, z, r, a: "paving" if 23 < r <= 23.9 else "paving_2")
disc(-1, 21.9, UP, UP, "paving_2")
disc(23.4, 24.6, 1, 4, "wall")
disc(20.5, 21.7, 6, 9, "wall")
# Inside, the walls are lined
for y1, y2, rim in ((1, 4, 24.6), (6, 9, 21.7)):
    disc(12.4, rim, y1, y2, "accent", lambda dx, dz, r, a: axis(dx, dz) == 5)
# Pillars of the gallery: square, huge and too far apart
for a in range(0, 360, 15):
    if 14 < min(a % 90, 90 - a % 90) < 40:
        x, z = P(a, 26.9)
        disc(25.9, 27.9, 1, 4, "trim", lambda dx, dz, r, b, a=a: abs(off(b, a)) <= 2.3)

# The engine room's shell, from its floor on layer -8 to the ceiling on 9
FLOOR = -8
disc(-1, 11, FLOOR + 1, 0, "water")
disc(-1, 11, 1, 9, None)
disc(11, 12.4, FLOOR, 9, "foundation")
disc(-1, 12.4, 9, 9, "foundation")
# The palace's side of it is lined, with a dado of metal
disc(11.6, 12.4, 1, 9, lambda x, y, z, r, a: CUT if y in (1, 6) else LINING)
disc(-1, 11, FLOOR, FLOOR, "foundation")

# ------------------------------------------------------------------------------------------------ Four ways up

for side in range(-5, 6):
    edge = abs(side) == 5
    for i in range(5):
        # From the avenue to the terrace, with cheeks that glow
        four(side, 1 + i, 31 - i, stairs("trim", "north") if not edge else "accent")
        for y in range(1, 1 + i):
            four(side, y, 31 - i, "accent")
        # From the terrace to the summit
        four(side, 6 + i, 24 - i, stairs("trim", "north") if not edge else "accent")
        for y in range(6, 6 + i):
            four(side, y, 24 - i, "accent")
        for y in range(6 + i + 1, 11):
            if not edge:
                for turn in ((side, 24 - i), (-(24 - i), side), (-side, -(24 - i)), (24 - i, -side)):
                    d.blocks.pop((C + turn[0], y, C + turn[1]), None)
for side in (-5, 5):
    for i in range(5):
        if i in (1, 3):
            four(side, 1 + i, 31 - i, LAMP)
        four(side, 2 + i, 31 - i, slab("trim"))
        four(side, 7 + i, 24 - i, slab("trim"))
        if i in (0, 2):
            four(side, 6 + i, 24 - i, LAMP)

# ------------------------------------------------------------------------------------------------ The hall and its floor

HALL = UP + 1


def hall_floor(x, y, z, r, a):
    if r > 15.6:
        return "paving_2"
    if 14.4 < r:
        return "trim"
    if 13.4 < r <= 14.4:
        return CUT
    if min(a % 45, 45 - a % 45) * r < 40 and 7.5 < r:
        return CUT
    if 10 < r <= 11:
        return LAMP if a % 15 < 7 else "trim"
    if 7.4 < r <= 8.4:
        return COP
    return "white_concrete" if r > 11 else "polished_calcite"


disc(-1, 17.4, UP, UP, hall_floor)
disc(15.6, 17.2, HALL, 18, "wall")
disc(15.0, 15.9, HALL, 18, LINING)


PIER = lambda a: abs((a + 11.25) % 22.5 - 11.25)          # Degrees to the next of sixteen piers

# Glass between the piers; in the east every other pane stands open
disc(15.0, 17.2, 12, 16, None, lambda dx, dz, r, a: PIER(a) > 4.5 and axis(dx, dz) > 4)
disc(15.9, 17.0, 12, 16, lambda x, y, z, r, a: WHITE if y in (12, 16) else SKY,
     lambda dx, dz, r, a: PIER(a) > 4.5 and axis(dx, dz) > 4 and not 45 < a < 67 and not 113 < a < 135)
for a in np.arange(22.5, 360, 22.5):
    if min(a % 90, 90 - a % 90) > 12:
        disc(17.2, 18.5, HALL, 18, "accent", lambda dx, dz, r, b, a=a: abs(off(b, a)) <= 3.4)
for a in (0, 90, 180, 270):
    door(a, 14, 20, 3, HALL, 17)
    for s in (-4, 4):
        spoke(a, 15, 18, 0, HALL, HALL, None)
# The track on which the leaves turn
disc(14.6, 18.6, 18, 18, CUT)
disc(15.4, 17.6, 17, 17, lambda x, y, z, r, a: LAMP if a % 6 < 3 else None, lambda dx, dz, r, a: axis(dx, dz) > 4)

# ------------------------------------------------------------------------------------------------ The dome

BASE, WIDE, HIGH = 19, 17.2, 25.6


def leaf(scale, low, high):
    """One leaf of the dome: a slice of an egg shell between two angles about the axis from north to south; 0 is east, 90 the zenith.
    Gives the shell, its copper rim and the slits of glass."""
    def parts(x, y, z):
        u, v, w = (x - M) / (WIDE * scale), (y - BASE) / (HIGH * scale), (z - M) / (WIDE * scale)
        k = np.sqrt(u * u + v * v + w * w) + 1e-9
        grow = np.sqrt((u / WIDE) ** 2 + (v / HIGH) ** 2 + (w / WIDE) ** 2) / k
        shell = (k - 1) / grow
        angle = np.degrees(np.arctan2(v, u))
        away = np.hypot(u, v) * 20                      # Blocks from the axis, about
        return shell, angle, away, w

    def shell(x, y, z):
        s, angle, away, w = parts(x, y, z)
        out = np.maximum(np.abs(s + .45) - .85, np.maximum(low - angle, angle - high) * .3)
        return np.maximum(out, BASE - .5 - y)

    lead = high if high < 90 else low

    def rim(x, y, z):
        s, angle, away, w = parts(x, y, z)
        edge = np.radians(np.abs(angle - lead)) * away - .5
        return np.maximum(np.maximum(np.abs(s + .3) - 1.1, edge), BASE - .5 - y)

    def seam(x, y, z):
        s, angle, away, w = parts(x, y, z)
        edge = np.abs(np.radians(angle - lead) * away * (1 if lead > 90 else -1) - 1.1) - .6
        return np.maximum(np.maximum(np.maximum(np.abs(s + .3) - .75, edge), np.abs(w) - .8), BASE - .5 - y)

    def glass(x, y, z):
        s, angle, away, w = parts(x, y, z)
        middle = (low + high) / 2
        lens = np.radians(np.abs(angle - middle)) * away - 1.5 * np.sqrt(np.maximum(0, 1 - (w / .62) ** 2)) + .25
        return np.maximum(np.maximum(np.abs(s + .45) - .95, lens), np.abs(w) - .62)
    return shell, rim, glass, seam


WEST = [leaf(1.08, 152, 186), leaf(.98, 132, 156), leaf(.88, 111, 136)]
EAST = [leaf(1.08, -6, 5), leaf(.98, -6, 11), leaf(.88, -6, 17)]
parts = []
for shell, rim, glass, seam in reversed(WEST):
    parts += [(shell, "wall"), (glass, SKY), (seam, LAMP), (rim, CUT)]
for shell, rim, glass, seam in reversed(EAST):
    parts += [(shell, "wall"), (seam, LAMP), (rim, CUT)]
carve(parts, 19, 42, only_full=(SKY, LAMP, "wall"), span=20)

# Hubs: circles within circles, over the north and south gates
for z, s in ((C - 18, -1), (C + 18, 1)):
    for x in range(C - 5, C + 6):
        for y in range(14, 26):
            r = math.hypot(x - C, y - 19.5)
            if r <= 5 and y > 17:
                d.set(x, y, z, CUT if r > 3.9 else "trim" if r > 2.6 else LAMP if r > 1.6 else COP)
            if r <= 3.2 and y > 17:
                d.set(x, y, z - s, "trim")
            if r <= 1.6:
                d.set(x, y, z + s, GOLD if r < .8 else CUT)

# ------------------------------------------------------------------------------------------------ The crystal

FOOT, TIP = 11, 34
# The socket: steps of metal around an open ring, through which one can swim up from the engine
disc(-1, 3.7, 9, UP, None)
disc(3.7, 6.9, UP, UP, COP)
disc(3.7, 6.4, HALL, HALL, lambda x, y, z, r, a: CUT)
disc(5.5, 6.4, HALL, HALL, lambda x, y, z, r, a: stairs("waxed_cut_copper", inn(x, z)))
disc(4.3, 5.5, HALL + 1, HALL + 1, lambda x, y, z, r, a: LAMP if a % 30 < 12 else CUT)

FACETS = [SKY, WHITE, SKY, VIOLET, SKY, WHITE, SKY, PINK]


def reach(y):
    """Distance of the upright facets, and of the crown's facets between them."""
    waist = np.interp(y, [11, 15, 26, 34], [3.7, 4.35, 4.35, 3.7])
    crown = np.interp(y, [11, 26, 34], [9, 5.0, 1.1])
    return waist, crown


def cut(x, y, z, shrink=0.0):
    waist, crown = reach(y)
    best = (-9, 0)
    for i in range(16):
        t = math.radians(i * 22.5)
        dist = (x - C) * math.sin(t) - (z - C) * math.cos(t) - (waist if i % 2 == 0 else crown if y > 26 else waist * 1.045)
        if dist > best[0] - 1e-6:
            best = (dist, i)
    return best


for x in range(C - 5, C + 6):
    for z in range(C - 5, C + 6):
        for y in range(FOOT, TIP + 1):
            dist, i = cut(x, y, z)
            if dist <= 0.05:
                if dist > -1.0 or y >= TIP - 2:
                    d.set(x, y, z, FACETS[i // 2 % 8] if i % 2 == 0 else (WHITE if y <= 26 else [VIOLET, SKY, PINK, SKY][i // 2 % 4]))
                else:
                    d.blocks.pop((x, y, z), None)
# Two strands of light wind up inside it
for y in range(13, 28):
    for s in (0, 14, 28, 180, 194, 208):
        x, z = P(y * 20 + s, 2.8)
        if d.get(x, y, z) is None:
            d.set(x, y, z, PEARL if y % 4 == 0 else LAMP)

# Seven sockets around its foot, and all of them in use
for number in range(7):
    x, z = P(number * 360 / 7, 5)
    d.socket(x, HALL + 1, z, number)
    d.blocks.pop((x, HALL + 2, z), None)

# The pillar, nine blocks of gold, and the lamp whose beam leaves the sea
d.box(C - 1, 9, C - 1, C + 1, 10, C + 1, COP)
d.box(C - 1, 11, C - 1, C + 1, 11, C + 1, GOLD)
d.set(C, 12, C, "beacon")

# The capstone: a glass turned point down, in a ring of metal
for y, r in ((36, .8), (37, 1.9), (38, 3.0), (39, 3.4)):
    disc(-1, r, y, y, lambda x, y, z, r, a: [VIOLET, SKY, PINK, SKY][int(a // 45) % 4] if r > .5 else SKY if y == 36 else VIOLET)
disc(3.0, 4.6, 39, 39, CUT)
disc(3.4, 5.3, 38, 38, CUT)
disc(2.4, 3.6, 40, 40, lambda x, y, z, r, a: CUT)
for a in (0, 90, 180, 270):
    x, z = P(a, 4)
    d.set(x, 40, z, GOLD)
    d.set(x, 41, z, "end_rod[facing=up]")
for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):         # Sparks that never go out
    d.set(C + x, 35, C + z, "end_rod[facing=up]")
    d.set(C + x, 36, C + z, "end_rod[facing=down]")
arms = union(*(curve([(M + s * math.sin(math.radians(a)), y, M - s * math.cos(math.radians(a))) for s, y in ((13.6, 17), (13.0, 25), (9.8, 33), (4.8, 38.4))], [1.0, .85, .75, .75], 6)
               for a in (12, 168, 228, 312)))
carve([(arms, CUT)], 18, 39, span=16)

# ------------------------------------------------------------------------------------------------ Edges, ribs, pylons

for rim, y in ((27.9, LOW), (21.9, UP)):
    disc(rim, rim + .95, y, y, "trim", stair_side)
    disc(rim, rim + .95, y - 1, y - 1, lambda x, y, z, r, a: stairs("trim", inn(x, z), top=True), stair_side)
# A band of red light along both edges
disc(26.5, 27.9, 5, 5, "roof", stair_side)
disc(20.6, 21.9, 10, 10, "roof", stair_side)

CREST = 12                                              # Below it the ribs are too steep for slabs
ribs = union(*(curve([(M + s * math.sin(math.radians(a)), y, M - s * math.cos(math.radians(a))) for s, y in ((27, 5), (26.6, 11), (23.5, 16.5), (17.8, 19.2))], [1.3, 1.1, .9, .85], 6)
               for q in range(0, 360, 90) for a in (q + 24, q + 66)))
carve([(ribs, "trim")], 6, CREST, only_full=("trim",))
carve([(ribs, "trim")], CREST + 1, 20)

for q in (NE, SE, SW, NW):
    for s in (-1, 1):
        a = q + s * 11.5
        x, z = P(a, 25)
        tx, tz = P(a + s * 1.5, 27.2)
        for ax in range(x - 2, x + 3):
            for az in range(z - 2, z + 3):
                if math.hypot(ax - x, az - z) < 2.3:
                    put(ax, 6, az, CUT)
        crystal((x, 6, z), (tx, 19 if s > 0 else 16, tz), 1.75, [SKY, WHITE, CYAN, SKY, WHITE, SKY], LAMP)

# ------------------------------------------------------------------------------------------------ Springs and cascades

water = lambda x, y, z, r, a: WHITE if (x * 5 + z * 3) % 7 < 2 else SKY if (x + z) % 3 else CYAN
for q in (NE, SE, SW, NW):
    spoke(q, 17.5, 22.2, 2, UP, UP, water)
    for r1, r2, top in ((21.8, 22.8, 10), (22.8, 23.6, 8), (23.6, 24.4, 6)):
        spoke(q, r1, r2, 2, 6, top, water)
    spoke(q, 21, 21.9, 2, 7, 8, LAMP)
    spoke(q, 24.0, 28, 2, LOW, LOW, water)
    for r1, r2, top in ((27.6, 28.8, 5), (28.8, 29.6, 3), (29.6, 30.5, 1)):
        spoke(q, r1, r2, 2, 1, top, water)
        spoke(q, r1, r2, 2, 0, 0, "blue_ice")

for q in (SE, NW):                                      # Where no well opens, the spring is a crystal
    x, z = P(q, 19)
    for ax, az in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(x + ax, UP + 1, z + az, CUT)
    crystal((x, UP + 2, z), (x, UP + 7, z), 1.2, [SKY, WHITE, VIOLET, WHITE], PEARL, sides=4)
for q in (NE, SE, SW, NW):                              # Beds where crystals were grown like flowers
    for s in (-1, 1):
        for i, (a, r) in enumerate(((31, 24), (31, 25.2), (29.5, 26.3), (31.5, 26.3))):
            x, z = P(q + s * a, r)
            if axis(x - C, z - C) > 5 and d.get(x, 6, z) is None:
                d.set(x, 6, z, [AMETHYST, "sea_pickle[pickles=4]", AMETHYST, "sea_pickle[pickles=3]"][i])
                if i % 2 == 0:
                    d.set(x, 7, z, "amethyst_cluster[facing=up]")

# ------------------------------------------------------------------------------------------------ Doors

for q in (NE, SE, SW, NW):
    for s in (-1, 1):
        if q != SE:
            door(q + s * 11, 23, 25, 1, 1, 3)           # From the gallery
        door(q + s * 20, 20, 22.4, 1, 6, 8)             # From the terrace
        for r1, r2, y1 in ((23.4, 24.6, 2), (20.5, 21.7, 7)):
            for a in ((q + s * 4, q + s * 18) if y1 == 2 else (q + s * 12,)):
                disc(r1, r2, y1, y1 + 1, SKY, lambda dx, dz, r, b, a=a: abs(off(b, a)) < 2.4)
door(SE, 23, 25, 1, 1, 3)
for a in (0, 90, 180, 270):
    door(a, 23, 25, 1, 1, 3)
for k in (-5, 5):                                       # Between the rooms
    for m in (16, 17):
        for y in (1, 2, 3, 6, 7, 8):
            for x, z in ((k, m), (k, -m), (m, k), (-m, k)):
                d.blocks.pop((C + x, y, C + z), None)

# ------------------------------------------------------------------------------------------------ The two wells


def well(sx, sz, depth, pipe, bands):
    """A shaft two blocks wide from the summit down, inside a pipe that crosses the rooms of the palace."""
    for x in range(12, 16):
        for z in range(12, 16):
            corner = x in (12, 15) and z in (12, 15)
            inside = 12 < x < 15 and 12 < z < 15
            for y in range(depth, UP + 2):
                at = C + sx * x, y, C + sz * z
                if inside:
                    if y > 0:
                        d.blocks.pop(at, None)
                    else:
                        d.set(*at, "water" if y > depth else "foundation")
                elif y <= 0:
                    d.set(*at, "foundation")
                elif y == UP + 1:
                    d.set(*at, AMETHYST if corner else slab("waxed_cut_copper"))
                elif not corner:
                    d.set(*at, bands if y in (1, 5, 9, 10) else pipe)
                elif y in (5, 10):
                    d.set(*at, bands)
            if corner:
                d.set(C + sx * x, UP + 2, C + sz * z, "amethyst_cluster[facing=up]")


# ---- Cold: a garden that never got wet
GX, GZ, SOIL = C + 18, C - 18, -9
in_garden = lambda x, z: math.hypot(x - GX, z - GZ)
for x in range(GX - 7, GX + 8):
    for z in range(GZ - 7, GZ + 8):
        r = in_garden(x, z)
        if r <= 6.45:
            for y in range(-12, -2):
                if r > 5.4 and -9 < y < -3:
                    put(x, y, z, "moss_block" if (x * 5 + z * 3 + y * y) % 5 < 2 else LINING if (x + z) % 4 else PEARL if y == -6 else LINING)
                    continue
                wide = 5.4 if y < -4 else 4.4
                put(x, y, z, "air" if r <= wide and SOIL < y < -3 else LINING if y >= -4 else "foundation")
            if r <= 5.4:
                d.set(x, SOIL, z, "moss_block" if r > 2 else "grass_block")
well(1, -1, -12, SKY, CUT)
for x in range(13, 18):                                 # From the foot of the well to a pool in the garden
    for z in range(13, 18):
        if abs(x - z) <= 1:
            for y in (-11, -10):
                d.set(C + x, y, C - z, "water")
pool = [(C + x, C - z) for x, z in ((16, 16), (16, 17), (17, 16), (17, 17))]
for x, z in pool:
    d.set(x, SOIL, z, "water")
for x in range(C + 15, C + 19):
    for z in range(C - 18, C - 14):
        if (x, z) not in pool and in_garden(x, z) <= 5.4:
            d.set(x, SOIL, z, CUT)
by_pool = lambda x, z: any(abs(x - px) + abs(z - pz) <= 1 for px, pz in pool)
for x in range(GX - 5, GX + 6):
    for z in range(GZ - 5, GZ + 6):
        r = in_garden(x, z)
        if d.get(x, SOIL + 1, z) == "air" and d.get(x, SOIL, z) in ("moss_block", "grass_block") and not by_pool(x, z):
            pick = (x * 7 + z * 13 + x * z) % 11
            if r > 3.2:
                d.set(x, SOIL + 1, z, ["flowering_azalea", "blue_orchid", "allium", "azalea", "short_grass", "white_tulip", "short_grass", "fern", "cornflower", "blue_orchid", "moss_carpet"][pick])
            elif pick < 3:
                d.set(x, SOIL + 1, z, "short_grass")
        if 4.4 < r <= 5.4 and d.get(x, -4, z) == LINING and (x + z) % 3 == 0:
            d.set(x, -4, z, PEARL)
d.set(GX, -3, GZ, LAMP)
tx, tz = GX + 2, GZ - 1
for lx in range(-2, 3):
    for ly in (-6, -5, -4):
        for lz in range(-2, 3):
            if math.hypot(lx, lz) < (2.4 if ly == -5 else 1.6) and d.get(tx + lx, ly, tz + lz) == "air":
                d.set(tx + lx, ly, tz + lz, "cherry_leaves[persistent=true]")
for y in (-8, -7, -6, -5):
    d.set(tx, y, tz, log("cherry_log"))
d.bed(GX + 1, SOIL + 1, GZ + 3, "east", "light_blue")
d.loot(GX - 3, SOIL + 1, GZ - 2, "temple", "south")
d.set(GX - 1, SOIL + 1, GZ - 1, "wood_fence")
d.set(GX - 1, SOIL + 2, GZ - 1, "wood_pressure_plate")
d.set(GX - 1, SOIL + 1, GZ - 2, stairs("wood", "north"))
d.set(GX + 3, SOIL + 1, GZ + 2, "candle[candles=3,lit=true]")

# ---- Hot: the crypt under the engine, with the first crystal they ever cut
disc(-1, 6.7, -12, -9, "foundation")
spoke(SW, 4, 21, 2, -12, -9, "foundation")
spoke(SW, 4, 19.5, 1, -11, -9, "water")
disc(-1, 5.4, -11, -9, "water")
well(-1, 1, -12, COP, BULB)
spoke(SW, 4, 18.5, 1, -11, -9, "water")
disc(3.0, 4.6, FLOOR, FLOOR, GRATE)
disc(4.9, 5.9, -12, -12, lambda x, y, z, r, a: PEARL if a % 45 < 9 else CUT)
for a in range(0, 360, 45):
    if a != SW and a != NE:
        x, z = P(a, 5)
        d.box(x, -11, z, x, -9, z, COP)
disc(-1, 1.5, -12, -12, LAMP)
disc(-1, 1.5, -11, -11, lambda x, y, z, r, a: LAMP if r < 1 else VIOLET if a % 90 else SKY)
disc(-1, 1.1, -10, -10, lambda x, y, z, r, a: PEARL if r < 1 else SKY, lambda dx, dz, r, a: dx + dz < 1)
d.set(C, -9, C, WHITE)
for a in (0, 90, 180, 270):
    x, z = P(a, 2)
    d.set(x, -11, z, f"amethyst_cluster[facing={ORDER[a // 90]}]")
x, z = P(NE, 5.6)
d.set(x, -11, z, "water"), d.set(x, -10, z, "water")
d.loot(x, -11, z, "vault", "west")
x, z = P(120, 3)
d.life(x, -10, z, "guardian")

# ------------------------------------------------------------------------------------------------ The engine

for y in range(FLOOR + 1, 9):
    disc(-1, 2.3 if y < 8 else 1.6, y, y, CHIS if y % 5 == 2 else COP)
    if y % 5 == 2:
        for a in (0, 90, 180, 270):
            x, z = P(a, 2)
            d.set(x, y, z, BULB)
for y in (-5, 0, 5):                                    # Coils
    disc(4.4, 5.5, y, y, CUT)
    for a in (0, 90, 180, 270) if y else (45, 135, 225, 315):
        spoke(a, 2, 5, 0, y, y, GRATE)
        x, z = P(a, 5)
        d.set(x, y, z, BULB)
disc(9.4, 11, 0, 0, GRATE)
disc(8.5, 9.4, 0, 0, CUT)
disc(8.5, 9.4, 1, 1, "waxed_copper_bars", lambda dx, dz, r, a: not 80 < a % 180 < 100)
for a in range(0, 360, 30):                             # Ribs and strips of light on its wall
    disc(11, 11.9, FLOOR + 1, 8, lambda x, y, z, r, b: LAMP if (y + 9) % 4 else CUT, lambda dx, dz, r, b, a=a: abs(off(b, a)) < 2.6)
disc(11, 11.9, 3, 3, CUT), disc(11, 11.9, -3, -3, CUT)
for i, a in enumerate(range(0, 360, 45)):               # What the crystal gave, kept in smaller ones
    x, z = P(a + 22.5, 7)
    for ax, az in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(x + ax, FLOOR + 1, z + az, CUT)
    crystal((x, FLOOR + 2, z), (x, [2, -1, 4, 0, 3, -2, 4, 1][i], z), 1.2, [SKY, VIOLET, WHITE, SKY], PEARL if i % 3 else AMETHYST, sides=4)
disc(6, 7, 9, 9, lambda x, y, z, r, a: LAMP if a % 30 < 15 else CUT)
disc(-1, 11, FLOOR, FLOOR, lambda x, y, z, r, a: CUT if 7.5 < r <= 8.5 else LAMP if 9.6 < r < 10.6 and a % 30 < 7 else None, lambda dx, dz, r, a: r > 5)
x, z = P(200, 10)
d.loot(x, FLOOR + 1, z, "armory", "north")
d.life(P(100, 7)[0], 4, P(100, 7)[1], "guardian")
for a in (SE + 14, NW - 14):                            # Ways in, for those who look behind the pillars
    door(a, 10, 13, 1, 1, 3)
    disc(12.4, 14, 1, 4, None, lambda dx, dz, r, b, a=a: abs(off(b, a)) < 9)

# ------------------------------------------------------------------------------------------------ In the crystal's tip

d.set(C + 2, 28, C, SKY)
d.loot(C + 2, 29, C, "vault", "west")

# ------------------------------------------------------------------------------------------------ The keeper's cabin, hung in the west of the dome

KX, KY, KZ = 20, 24, 32
near = lambda x, y, z: ((x - KX) / 3.5) ** 2 + ((y - KY) / 3.3) ** 2 + ((z - KZ) / 3.5) ** 2 <= 1
for x in range(KX - 4, KX + 5):
    for y in range(KY - 4, KY + 5):
        for z in range(KZ - 4, KZ + 5):
            if near(x, y, z):
                sealed = near(x + 1, y, z) and near(x - 1, y, z) and near(x, y, z + 1) and near(x, y, z - 1) and near(x, y + 1, z)
                d.set(x, y, z, "air" if sealed and y > 22 else CUT if y <= 22 or z == KZ and x < KX else WHITE if y > 25 else SKY)
for y in (20, 21, 22):
    for z in (KZ - 1, KZ - 2):
        if y > 21:
            d.set(KX, y, z, "water"), d.set(KX + 1, y, z, "water")
        else:
            d.blocks.pop((KX, y, z), None), d.blocks.pop((KX + 1, y, z), None)
carve([(curve([(15.5, 19, 32.5), (17, 20.3, 32.5), (20.5, 21.3, 32.5)], [1.2, 1, .8]), CUT)], 18, 21, span=18)
d.set(KX + 2, 23, KZ + 1, "lectern[facing=east,has_book=true]")
d.set(KX + 1, 23, KZ + 1, stairs("wood", "west"))
d.set(KX - 1, 23, KZ + 2, "candle[candles=4,lit=true]")
d.loot(KX - 2, 23, KZ, "records", "east")
d.set(KX, 26, KZ, PEARL)

d.life(42, 22, 32, "elder_guardian")

# ------------------------------------------------------------------------------------------------ Rooms of the palace


def place(a, r, y, block):
    """One block at a bearing and distance; None if something is there already."""
    x, z = P(a, r)
    if d.get(x, y, z) is None:
        d.set(x, y, z, block(x, z) if callable(block) else block)


in_pipe = lambda dx, dz: dx * dz < 0 and dx > 0 and 12 <= dx <= 15 and 12 <= -dz <= 15 or dx < 0 < dz and 12 <= -dx <= 15 and 12 <= dz <= 15


def room(q, r1, r2, y1, y2, block, a1=-45, a2=45, wall=5):
    """Part of a quarter of the palace, between two distances and two angles from its middle."""
    disc(r1, r2, y1, y2, block, lambda dx, dz, r, a: axis(dx, dz) > wall and a1 <= off(a, q) <= a2 and not in_pipe(dx, dz))


seat = lambda x, z: stairs("trim", out(x, z))
# Floors of their own, and a strip of light under every ceiling
for q, tone in ((NE, "prismarine_bricks"), (SE, "red_nether_bricks"), (SW, "polished_andesite"), (NW, "blue_terracotta")):
    room(q, 13.4, 22.4, 0, 0, lambda x, y, z, r, a, tone=tone: tone if int(r) % 3 else "trim")
    room(q, 21.4, 22.4, 5, 5, lambda x, y, z, r, a: LAMP if a % 12 < 3 else None)
    room(q, 13.4, 19.6, 5, 5, lambda x, y, z, r, a, tone=tone: "floor" if int(r) % 3 else tone)
    room(q, 13.4, 14.4, 10, 10, lambda x, y, z, r, a: LAMP if a % 12 < 3 else None)

# ---- North-east, below: the baths, one cold and one hot
for s, bed, tint, glow in ((-1, "blue_ice", SKY, LAMP), (1, "ochre_froglight", "orange_stained_glass", "ochre_froglight")):
    lo, hi = sorted((s * 8, s * 27))
    room(NE, 14.5, 21.5, 0, 0, CUT, lo - 1, hi + 1)
    room(NE, 15.5, 20.5, -1, 0, "water", lo + 1, hi - 1, 6)
    room(NE, 15.5, 20.5, -2, -2, lambda x, y, z, r, a, bed=bed, tint=tint: bed if (x + z) % 3 == 0 else tint, lo + 1, hi - 1, 6)
    room(NE, 15.5, 20.5, -3, -3, lambda x, y, z, r, a, glow=glow: glow, lo + 1, hi - 1, 6)
    for a in (12, 19):
        place(NE + s * a, 13.6, 1, lambda x, z: stairs("trim", inn(x, z)))
    place(NE + s * 5, 13.4, 1, AMETHYST), place(NE + s * 5, 13.4, 2, "amethyst_cluster[facing=up]")
for a in (-23, -16, 16, 23):                            # Couches to lie on afterwards
    place(NE + a, 22.3, 1, seat)
# ---- North-east, above: where the king slept
for a in range(-10, 11, 2):
    room(NE, 12.4, 13.6, 6, 9, lambda x, y, z, r, a: "purple_wool" if y > 6 and (x + z) % 2 else "magenta_wool", -9, 9)
BX, BZ = P(NE, 15)
room(NE, 13.4, 17.2, 6, 6, slab("trim"), -13, 13)
for x, z, up in ((BX, BZ + 1, 7), (BX + 1, BZ + 1, 7)):
    d.set(x, 6, z, "trim"), d.set(x, 6, z - 1, "trim"), d.set(x, 6, z + 1, "trim")
    d.bed(x, up, z, "south", "purple")
for x, z in ((BX - 1, BZ - 1), (BX + 2, BZ - 1), (BX - 1, BZ + 3), (BX + 2, BZ + 3)):
    for y in (6, 7, 8):
        d.set(x, y, z, "end_rod[facing=up]" if y > 6 else COP)
for a, r in ((-20, 18.5), (-16, 19.4), (20, 18.5)):
    for y in (6, 7, 8):
        place(NE + a, r, y, "wood" if y < 8 else slab("wood"))
place(NE + 14, 13.8, 6, "wood"), place(NE + 14, 13.8, 7, "decorated_pot[facing=north]")
x, z = P(NE - 19, 14.6)
d.loot(x, 6, z, "home", "south")

# ---- South-east: the hall of the ten thrones, as high as the palace
room(SE, 12.4, 18.9, 5, 5, None)
room(SE, 18.6, 19.5, 6, 6, "waxed_copper_bars")
room(SE, 18.6, 19.5, 5, 5, CUT)
CROWNS = [SKY, PINK, WHITE, VIOLET, CYAN, "lime_stained_glass", "yellow_stained_glass", "orange_stained_glass", BLUE, "red_stained_glass"]
for i, a in enumerate((-24, -19.6, -15.2, -10.8, -6.4, 6.4, 10.8, 15.2, 19.6, 24)):
    x, z = P(SE + a, 21.6)
    bx, bz = P(SE + a, 22.7)
    d.set(x, 1, z, stairs("waxed_cut_copper", out(x, z)))
    for y in (1, 2, 3):
        d.set(bx, y, bz, LAMP if y == 1 else CROWNS[i])
room(SE, 20.2, 21.2, 0, 0, lambda x, y, z, r, a: LAMP if (x + z) % 2 else CUT)
px, pz = P(SE, 15.3)
for x in range(px - 1, px + 2):
    for z in range(pz - 1, pz + 2):
        d.set(x, 1, z, CUT if (x, z) != (px, pz) else COP)
for y in (2, 3, 4):
    d.set(px, y, pz, COP if y < 4 else CHIS)
# The bull on its pillar looks towards the thrones, with horns of light
for x, y, z, b in ((0, 5, 0, COP), (0, 6, 0, COP), (1, 5, 1, "waxed_cut_copper_slab[type=top]"), (1, 5, 0, COP), (0, 5, 1, COP), (0, 7, 0, slab("waxed_cut_copper")),
                   (-1, 6, 0, slab("trim", top=True)), (0, 6, 1, slab("trim", top=True)), (0, 6, -1, slab("trim", top=True)), (1, 6, 0, slab("trim", top=True)),
                   (-1, 6, 1, "trim"), (1, 6, -1, "trim"), (-2, 7, 2, "trim"), (2, 7, -2, "trim"),
                   (-2, 8, 2, "end_rod[facing=up]"), (2, 8, -2, "end_rod[facing=up]")):
    d.set(px + x, y, pz + z, b)
x, z = P(SE - 12, 13.6)
d.loot(x, 1, z, "temple", "south")
for a in (-14, 14):                                     # Two great curtains of stone hide what is behind
    room(SE, 13.4, 14.4, 1, 9, "trim", *sorted((a * .55, a * .95)))
    room(SE, 14.4, 15.0, 3, 8, lambda x, y, z, r, b: LAMP if y in (3, 8) else CYAN, a - 2, a + 2)
d.life(px + 3, 7, pz - 1, "guardian")

# ---- South-west, below: the cutters. A great crystal lies in its cradle, half finished
crystal((C - 7, 3, C + 19), (C - 7, 3, C + 12), 1.4, [SKY, WHITE, SKY, VIOLET], AMETHYST, taper=.5, sides=4)
for z in (C + 18, C + 15):
    for x in range(C - 9, C - 5):
        d.set(x, 1, z, CUT)
for i, a in enumerate(range(6, 27, 3)):
    place(SW + a, 13.8, 1, ["smithing_table", CUT, "stonecutter[facing=south]", "grindstone[face=floor,facing=south]", CUT, AMETHYST, "crafting_table"][i])
for i, a in enumerate((9, 14, 19, 24)):                 # Tanks in which they grew
    x, z = P(SW + a, 21.8)
    d.set(x, 1, z, CUT)
    d.set(x, 2, z, [AMETHYST, "blue_ice", AMETHYST, "packed_ice"][i])
    d.set(x, 3, z, "amethyst_cluster[facing=up]" if i % 2 == 0 else "large_amethyst_bud[facing=up]")
for a in (-3, 3):
    place(SW + a, 13.8, 1, CUT), place(SW + a, 13.8, 2, "amethyst_cluster[facing=up]")
x, z = P(SW + 24, 17.5)
d.loot(x, 1, z, "workshop", "east")
# ---- South-west, above: the shipwrights, with a model of what flew
sx, sz = C - 9, C + 12
for i in range(-3, 5):
    half = [0, 1, 1, 1, 1, 1, 0, 0][i + 3]
    for k in range(-half, half + 1):
        d.set(sx + k, 8, sz + i, "trim" if k == 0 else slab("trim", top=True))
d.set(sx, 9, sz - 1, SKY), d.set(sx, 9, sz, SKY), d.set(sx, 9, sz + 1, slab("waxed_cut_copper"))
for k in (-2, 2):
    d.set(sx + k, 8, sz + 1, slab("waxed_cut_copper", top=True)), d.set(sx + k, 8, sz + 2, slab("waxed_cut_copper", top=True))
d.set(sx, 8, sz + 5, "end_rod[facing=south]"), d.set(sx, 7, sz, "waxed_copper_bars"), d.set(sx, 6, sz, CUT)
for i, a in enumerate((8, 12, 16, 20)):
    place(SW + a, 13.7, 6, ["cartography_table", "wood", "wood", "loom[facing=south]"][i])
    place(SW + a, 13.7, 7, [None, "waxed_lightning_rod[facing=up]", "amethyst_cluster[facing=up]", None][i] or "water")
for a in (10, 13):
    place(SW + a, 19.3, 6, "wood_stairs[facing=west,half=bottom]")

# ---- North-west: the archive, two storeys round a well of light
room(NW, 14.6, 17.6, 5, 5, None, -14, 14)
MEMORY = ["chiseled_bookshelf[facing=%s]", AMETHYST, "chiseled_bookshelf[facing=%s]", SKY]
for a in (-21, 21):
    for r in np.arange(18.2, 22.6, .7):
        for y in range(1, 5):
            if abs(off(a, 0)) > 11:
                place(NW + a, r, y, lambda x, z, y=y, r=r: "wood" if y == 4 else LAMP if (int(r * 1.5) + y) % 6 == 0 else MEMORY[(int(r * 1.5) + y) % 4].replace("%s", "south" if a > 0 else "east"))
for a in range(-26, 27, 2):
    if abs(a) not in (20, 22, 18, 14, 16):
        for y in (6, 7, 8):
            place(NW + a, 19.7, y, lambda x, z, y=y: LAMP if (x + y) % 5 == 0 else f"chiseled_bookshelf[facing={inn(x, z)}]" if (x + z + y) % 3 else VIOLET)
room(NW, 17.6, 18.3, 6, 6, "waxed_copper_bars", -13, 13)
x, z = P(NW, 16)
crystal((x, 1, z), (x, 8, z), 1.3, [SKY, WHITE, VIOLET, WHITE], PEARL, sides=4)
disc(0, 32, 0, 0, CUT, lambda dx, dz, r, a: 1.5 < math.hypot(C + dx - x, C + dz - z) < 2.7)
for a in (-7, 7):
    x, z = P(NW + a, 20)
    d.set(x, 1, z, f"lectern[facing={inn(x, z)},has_book=true]")
    place(NW + a, 21.3, 1, seat)
x, z = P(NW + 23, 16.6)
d.loot(x, 6, z, "records", "south")

# ---- On the axes, below
ON_AXIS = lambda dx, dz, r, a: axis(dx, dz) <= 4 and not (dx > 13 and -4 < dz < 0)
for y, far in ((0, 23.4), (5, 19.5)):
    def tiles(x, y, z, r, a, middle=18 if y == 0 else 16):
        along, side = max(abs(x - C), abs(z - C)), axis(x - C, z - C)
        ring = math.hypot(along - middle, side)
        return "trim" if side == 4 else LAMP if ring < .8 else "prismarine_bricks" if ring < 1.7 else CUT if 2.5 < ring <= 3.5 else "polished_calcite" if ring <= 2.5 else "smooth_quartz"
    disc(12.4, far, y, y, tiles, ON_AXIS)
for a in (0, 90, 180, 270):
    for r in (15, 21):
        for y in (5, 10):
            for s in (-4, 4):
                x, z = C + round(r * math.sin(math.radians(a)) + s * math.cos(math.radians(a))), C + round(-r * math.cos(math.radians(a)) + s * math.sin(math.radians(a)))
                if (y == 5 or r < 20) and d.get(x, y, z) is not None:
                    d.set(x, y, z, LAMP)
# North: the kitchen
for i, b in enumerate(["barrel[facing=up,open=false]", "water_cauldron[level=3]", "smoker[facing=south,lit=false]", "furnace[facing=south,lit=false]", CUT, "barrel[facing=up,open=false]", "barrel[facing=up,open=false]"]):
    d.set(C - 3 + i, 1, C - 13, b)
d.box(C - 1, 1, C - 19, C + 1, 1, C - 16, slab("trim", top=True))
d.set(C, 2, C - 18, "sea_pickle[pickles=3]"), d.set(C - 1, 2, C - 16, "decorated_pot[facing=north]")
for z in (C - 19, C - 17):
    d.set(C - 2, 1, z, stairs("wood", "west")), d.set(C + 2, 1, z, stairs("wood", "east"))
# East: the stairs
d.flight(C + 19, 1, C - 3, "west", 5, width=3, material="trim", under="trim")
for x in range(C + 15, C + 20):
    d.set(x, 6, C, "waxed_copper_bars")
d.box(C + 14, 1, C + 2, C + 14, 1, C + 4, AMETHYST)
d.set(C + 14, 2, C + 3, "amethyst_cluster[facing=up]")
# South: the guard, with its tridents
for x in (C - 4, C + 4):
    for z in (C + 14, C + 19, C + 21):
        d.set(x, 1, z, CUT)
        d.set(x, 2, z, "waxed_lightning_rod[facing=up]"), d.set(x, 3, z, "waxed_lightning_rod[facing=up]")
d.box(C - 1, 1, C + 15, C + 1, 1, C + 18, slab("wood", top=True))
for z in (C + 15, C + 18):
    d.set(C - 2, 1, z, stairs("wood", "west")), d.set(C + 2, 1, z, stairs("wood", "east"))
d.set(C, 2, C + 16, "sea_pickle[pickles=4]")
# West: an open hand that holds a ball of crystal
hx = C - 16
d.box(hx - 1, 1, C - 1, hx + 1, 1, C + 1, "trim")
d.set(hx, 2, C, "trim")
for x, z in ((-1, -1), (-1, 0), (-1, 1), (0, 2), (1, -1)):
    d.set(hx + x, 2, C + z, "trim_stairs[facing=%s,half=top]" % ("west" if x < 0 else "south" if z > 0 else "east"))
for x, z in ((-1, -1), (-1, 0), (-1, 1)):
    d.set(hx + x, 3, C + z, "trim_wall")
d.set(hx + 1, 3, C - 1, "trim_wall")
d.set(hx, 3, C, PEARL)

# ---- On the axes, above. South: the city itself, small, on a round table
for x in range(-3, 4):
    for z in range(-3, 4):
        r = math.hypot(x, z)
        if r <= 3.4:
            d.set(C + x, 6, C + 16 + z, "blue_ice" if 1.2 < r <= 2.1 or r > 2.9 else "trim")
d.set(C, 7, C + 16, "amethyst_cluster[facing=up]")
for x, z in ((2, 1), (-2, 1), (1, -2), (-1, 2), (2, -1)):
    d.set(C + x, 7, C + 16 + z, "end_rod[facing=up]")
# North: the table of the house. West: shells and living light
d.box(C - 2, 6, C - 17, C + 2, 6, C - 15, slab("wood", top=True))
for x in (C - 2, C, C + 2):
    d.set(x, 6, C - 18, stairs("wood", "north")), d.set(x, 6, C - 14, stairs("wood", "south"))
d.set(C, 7, C - 16, "sea_pickle[pickles=4]"), d.set(C + 2, 7, C - 16, "decorated_pot[facing=north]")
for z in (C - 3, C + 3):
    for x in (C - 14, C - 16, C - 18):
        d.set(x, 6, z, "trim")
        d.set(x, 7, z, ["tube_coral[waterlogged=true]", "sea_pickle[pickles=4,waterlogged=true]", "bubble_coral[waterlogged=true]"][(x // 2 + z) % 3])
for y in range(13, 43):
    assert (d.get(C, y, C) or "water") == "water" or d.get(C, y, C).endswith("stained_glass"), f"The beam is blocked at {y}"
d.save()
