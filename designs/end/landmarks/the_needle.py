"""The heart of the broken city: the machine that carried them here, and that they never stopped mending.

  Needle     hollow from the root to the tip. The beam rises in the column at 22, 22, where nothing but air and glass may ever stand,
             and shows through four slits. A stair winds round the lower half, up to a gallery in the middle of the rings
  Rings      three, each turning in the next one about the line where their planes cross, and the gallery as the fourth, innermost one.
             The oldest is the smallest. All are patched with whatever stone there was, with a collar at every seam
  Cradles    north-east and south-west two towers with a stair inside carry the axle of the great ring between a pair of horns.
             South-east it lies in a saddle, north-west a crooked finger was put behind it, long afterwards, to keep it from falling over
  Undercroft a round hall under the needle, with a passage around it. The stair down starts in the north
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..", "..", "monuments")]
from kit import Design, ORDER, SIDES, WINDING, log, opposite, slab, stairs, turned
import numpy as np
from sculpt import CORNERS, MATRIX, PATTERNS, ball, block, both, curve, grown, limb, minus, ring, shaped, union

d = Design("the_needle", "The needle", type="heart", size=45, world="end")

S, C, M = 45, 22, 22.5                                  # Middle block, and the middle of it for sculpt
H = 24.5                                                # The height at which all rings have their middle
NE, SE, SW, NW = 45, 135, 225, 315
STRAW, WHITE, GREEN, SEA = "end_stone_bricks", "smooth_quartz", "waxed_oxidized_cut_copper", "prismarine_bricks"
VIOLET, PINK = "purple_stained_glass", "magenta_stained_glass"
UP = np.array((0, 1.0, 0))
ZERO = np.array((M, H, M))


# ------------------------------------------------------------------------------------------------ Tools

def off(a, b):
    """Degrees from b to a, between -180 and 180."""
    return (a - b + 180) % 360 - 180


def toward(a):
    """A step along this compass bearing (0 north, 90 east)."""
    return np.array((math.sin(math.radians(a)), 0, -math.cos(math.radians(a))))


def P(a, r):
    v = toward(a) * r
    return round(C + v[0]), round(C + v[2])


CELLS = [(x, z, math.hypot(x - C, z - C), math.degrees(math.atan2(x - C, C - z)) % 360) for x in range(S) for z in range(S)]


def disc(r1, r2, y1, y2, what, where=None):
    """Everything between two radii. `what` may be a function of x, y, z, r, bearing; None clears."""
    for x, z, r, a in CELLS:
        if r1 < r <= r2 and (where is None or where(x, z, r, a)):
            for y in range(y1, y2 + 1):
                if what is None:
                    d.blocks.pop((x, y, z), None)
                else:
                    d.set(x, y, z, what(x, y, z, r, a) if callable(what) else what)


def out(x, z):
    """The side that looks away from the middle."""
    dx, dz = x - C, z - C
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


def inn(x, z):
    return opposite(out(x, z))


PLAIN = {"wall", "lamp", "foundation", "obsidian", "accent"}


def carve(parts, low, high, bias=.5):
    """As in sculpt, but a few layers at a time, and it spares whatever is there. Parts are (shape, material), the last one on top;
    a material may be a function of the middle of the block."""
    fine = (np.arange(S * 4, dtype=np.float32) + .5) / 4
    full = np.array(MATRIX, np.float32)
    amount = full.sum(axis=1)
    for y0 in range(low, high + 1, 3):
        tall = min(3, high + 1 - y0)
        x, y, z = np.meshgrid(fine, y0 + fine[:tall * 4], fine, indexing="ij", sparse=True)
        owner = np.full((S * 4, tall * 4, S * 4), -1, np.int8)
        for i, (shape, _) in enumerate(parts):
            owner[np.broadcast_to(shape(x, y, z), owner.shape) <= 0] = i
        corners = (owner >= 0).reshape(S * 2, 2, tall * 2, 2, S * 2, 2).mean(axis=(1, 3, 5), dtype=np.float32)
        cells = np.stack([corners[a::2, b::2, c::2] for a, b, c in CORNERS], axis=-1)
        for bx, by, bz in np.argwhere(cells.max(axis=-1) > bias):
            at = int(bx), int(by) + y0, int(bz)
            gain = full @ (cells[bx, by, bz] - bias) - .001 * amount
            best = int(np.argmax(gain))
            if gain[best] <= .12 or at in d.blocks:
                continue
            cell = owner[bx * 4:bx * 4 + 4, by * 4:by * 4 + 4, bz * 4:bz * 4 + 4]
            material = parts[int(np.bincount(cell[cell >= 0]).argmax())][1]
            if callable(material):
                material = material(at[0] + .5, at[1] + .5, at[2] + .5)
            d.set(*at, material if best == 0 or material in PLAIN else shaped(material, PATTERNS[best][0]))


class Ring:
    """A great hoop around the middle. It leans by `tilt` degrees and is lowest towards the bearing `low`."""

    def __init__(self, radius, thick, wide, tilt, low, patches, face, edge, teeth=0, light=0):
        t = math.radians(tilt)
        self.radius, self.thick, self.wide, self.patches, self.face, self.edge, self.light = radius, thick, wide, patches, face, edge, light
        self.normal = toward(low) * math.sin(t) + UP * math.cos(t)
        self.across = toward(low + 90)
        self.down = toward(low) * math.cos(t) - UP * math.sin(t)
        axes = self.across, self.normal, self.down
        self.body = ring(ZERO, radius, thick, axes, wide=wide)
        self.extra = []
        for a, b, _ in patches:
            for end in (a, b):
                at, along = self.at(end), self.along(end)
                self.extra.append(block(at, (.7, thick + .55, wide + .55), (along, self.out(end), self.normal)))
        self.teeth = [block(self.at(k * 360 / teeth + 360 / teeth / 2, radius + thick), (.8, .9, .8), (self.along(k * 360 / teeth + 180 / teeth), self.out(k * 360 / teeth + 180 / teeth), self.normal)) for k in range(teeth)]

    def out(self, a):
        a = math.radians(a)
        return self.across * math.cos(a) + self.down * math.sin(a)

    def along(self, a):
        a = math.radians(a)
        return self.down * math.cos(a) - self.across * math.sin(a)

    def at(self, a, radius=None):
        """The point of the hoop at this angle: 90 is the lowest one, 270 the highest, 0 and 180 are level with the middle."""
        return ZERO + self.out(a) * (radius or self.radius)

    def material(self, x, y, z):
        p = np.array((x, y, z)) - ZERO
        u, v, w = p @ self.across, p @ self.normal, p @ self.down
        angle, far = math.degrees(math.atan2(w, u)) % 360, math.hypot(u, w)
        if self.light and abs(v) < .62 and far < self.radius - self.thick + 1.1 and angle % self.light < self.light * .6:
            return "lamp"
        for a, b, stone in self.patches:
            if (angle - a) % 360 < (b - a) % 360:
                return stone
        return self.edge if abs(v) > self.wide - .95 else self.face

    def parts(self):
        return [(union(*self.teeth), self.edge)] * bool(self.teeth) + [(self.body, self.material)] + [(union(*self.extra), "trim")] * bool(self.extra)

    def pins(self, other, thick):
        """What joins it to a smaller one: an axle on the line in which both lie."""
        line = np.cross(self.normal, other.normal)
        line /= np.linalg.norm(line)
        return union(*(limb(ZERO + line * s * (self.radius - self.thick - .5), ZERO + line * s * (other.radius + other.thick - .5), thick) for s in (-1, 1)),
                     *(limb(ZERO + line * s * (self.radius + self.thick - .3), ZERO + line * s * (self.radius + self.thick + .7), thick + .5) for s in (-1, 1)))


GREAT = Ring(19.2, 1.5, 2.4, 64, SE, [(28, 50, STRAW), (208, 233, STRAW), (300, 318, GREEN)], "trim", "roof", teeth=24, light=9)
SECOND = Ring(14.6, 1.5, 1.5, 48, NW, [(190, 222, "roof")], STRAW, STRAW, light=14)
THIRD = Ring(10.5, 1.5, 1.4, 27, SW, [(30, 62, "roof")], WHITE, GREEN, light=0)

# ------------------------------------------------------------------------------------------------ The ground

def tiles(x, y, z, r, a):
    ray = abs(off(a, round(a / 45) * 45)) * r / 57.3
    if r > 22.4:
        return "cobbles"
    if r > 21.4:
        return "trim"
    if 19.4 < r <= 20.4:
        return "lamp" if abs(off(a, round(a / 15) * 15)) * r / 57.3 < .55 and ray > 2 else "paving_2"
    if 16.6 < r <= 17.4:
        return "trim"
    return "paving_2" if ray < .6 else "paving"


disc(-1, 40, 0, 0, tiles)
disc(-1, 13.4, 1, 1, lambda x, y, z, r, a: "trim" if r > 12.4 else "paving_2" if 10.2 < r <= 11.2 else "paving")
disc(13.4, 14.5, 1, 1, slab("trim"))

# ------------------------------------------------------------------------------------------------ Two towers for the axle. The north-eastern one, then a copy

def tower():
    tx, tz = C + 18, C - 18
    square = lambda half, y1, y2, what: d.box(tx - half, y1, tz - half, tx + half, y2, tz + half, what)
    square(4, 1, 4, "wall")
    square(3, 5, 20, "wall")
    for y, half in ((1, 5), (5, 4)):                    # Two sloping feet
        for x in range(tx - half, tx + half + 1):
            for z in range(tz - half, tz + half + 1):
                dx, dz = x - tx, z - tz
                if max(abs(dx), abs(dz)) == half and 0 <= x < S and 0 <= z < S:
                    side = ("west" if dx > 0 else "east") if abs(dx) >= abs(dz) else "north" if dz > 0 else "south"
                    d.set(x, y, z, stairs("trim", side))
    for s in (-1, 1):                                   # Ribs up all four sides
        for t in (-2, 2):
            for a, b in ((4 * s, t), (t, 4 * s)):
                d.box(tx + a, 5, tz + b, tx + a, 17, tz + b, "trim")
    for x in range(tx - 4, tx + 5):
        for z in range(tz - 4, tz + 5):
            if max(abs(x - tx), abs(z - tz)) == 4:
                if d.get(x, 16, z) is None:
                    d.set(x, 16, z, stairs("roof", ("west" if x > tx else "east") if abs(x - tx) >= abs(z - tz) else "north" if z > tz else "south", top=True))
                d.set(x, 17, z, "roof")
    square(4, 18, 19, "wall")
    square(4, 20, 20, "trim")
    # The stair, two and a half times round, from the south to the north
    square(2, 1, 20, "air")
    square(1, 0, 19, "wall")
    square(2, 20, 20, "paving")
    for x, z in WINDING[1:9]:
        d.set(tx + x, 20, tz + z, "air")
    for j in range(0, 41):
        x, z = WINDING[j % 16]
        d.set(tx + x, (j + 1) // 2, tz + z, "trim" if j % 2 == 0 else slab("trim"))
    for y in (4, 12):
        for x, z in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            d.set(tx + x, y, tz + z, "lamp")
    for y in (7, 12):                                   # Slits, above eye level
        for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3)):
            d.box(tx + a, y, tz + b, tx + a, y + 2, tz + b, VIOLET if y == 7 else PINK)
    d.box(tx - 1, 1, tz + 3, tx + 1, 5, tz + 5, "trim")
    d.box(tx, 1, tz + 3, tx, 4, tz + 5, "air")
    d.set(tx, 5, tz + 4, "lamp")


tower()
part = d.copy(C + 13, 1, 0, S - 1, 20, C - 13)
d.paste(part, 0, 1, C + 13, turns=2)
near = grown(union(GREAT.body, *GREAT.teeth, *GREAT.extra), .8)
for at in [at for at in d.blocks if at[1] > 2]:
    if near(*(np.array([c + .5]) for c in at))[0] < 0:
        del d.blocks[at]


def horns(a):
    """A pair on each tower, left and right of the axle, bent towards the needle."""
    o, s = toward(a), toward(a + 90)
    at = lambda r, y, side: (M + o[0] * r + s[0] * side, y, M + o[2] * r + s[2] * side)
    return union(*(curve([at(25.4, 17, 5.3 * k), at(26.2, 24, 5.4 * k), at(25.2, 30, 4.8 * k), at(20.6, 36, 3.6 * k)], [1.6, 1.75, 1.4, .5]) for k in (-1, 1)))


def diagonal(a, points, radii):
    """A bent limb over one diagonal, from (distance, height) pairs."""
    o = toward(a)
    return curve([(M + o[0] * r, y, M + o[2] * r) for r, y in points], radii)


def patched(x, y, z):
    return "trim" if (y + (x + z) * .15) % 11 < 2 else STRAW


free = grown(GREAT.body, .15)
axle = union(limb(GREAT.at(0, 20), GREAT.at(0, 25), 1.5), limb(GREAT.at(180, 20), GREAT.at(180, 25), 1.5),
             limb(GREAT.at(0, 24.6), GREAT.at(0, 25.2), 2.2), limb(GREAT.at(180, 24.6), GREAT.at(180, 25.2), 2.2))
bed = union(*(block(GREAT.at(a, 24.4) - UP * 2.4, (.9, 2.3, 1.3), (GREAT.across, UP, toward(SE))) for a in (0, 180)))
finger = diagonal(NW, [(26, 0), (27, 11), (26.4, 23), (21.5, 34), (11.5, 40.6)], [3.3, 2.8, 2.4, 2.0, 1.7])
shoe = block(ZERO + toward(NW) * 11.2 + UP * 16.0, (1.0, 2.2, 3.6), (GREAT.normal, GREAT.down, GREAT.across))
o = toward(SE)
saddle = union(*(block((M + o[0] * r, 0, M + o[2] * r), (1.6, high, wide), (o, UP, toward(SE + 90))) for r, high, wide in ((8.6, 9, 4.3), (11, 8, 4.3), (13.2, 5.6, 3.4), (15.2, 3.4, 2.5))))


def bearer(x, y, z):
    """The saddle has ribs of the lighter stone."""
    side = abs((x - M) * o[2] - (z - M) * o[0])
    return "roof" if side < .75 or 2.2 < side < 3.3 else "trim"


# A new piece for the great ring, never used, on its trestles, and the crane that should have lifted it
flat = np.array((1.0, 0, 0)), UP, np.array((0, 0, 1.0))
cut = lambda a: both(lambda x, y, z: (x - M) * toward(a + 90)[0] + (z - M) * toward(a + 90)[2])
between = lambda shape, a, b: both(shape, lambda x, y, z: -cut(a)(x, y, z), cut(b))
deep = lambda y: np.array((M, y, M))
SPARE = lambda x, y, z: "roof" if abs(y - 4.5) > 1.4 else "trim"
spare = union(between(ring(deep(4.5), 25.5, 1.5, flat, wide=2.0), 112, 151), *(block((M + toward(a)[0] * 27.2, 4.5, M + toward(a)[2] * 27.2), (.8, .8, .9), (toward(a + 90), UP, toward(a))) for a in range(115, 150, 8)))
spare = minus(spare, *(block((M + toward(a)[0] * 24, 4.5, M + toward(a)[2] * 24), (1.1, .5, 1.1), (toward(a + 90), UP, toward(a))) for a in range(115, 150, 5)))
trestles = union(*(between(ring(deep(1.8), 25.5, 2.4, flat, wide=.95), a, a + 3.6) for a in (115, 130, 145)))
crane = union(limb((42.5, 0, 31.5), (42.5, 14, 31.5), 1.3, 1.0), limb((43.6, 11.5, 30.4), (36.5, 19.5, 38), 1.0, .7), limb((42.5, 14, 31.5), (39, 16, 35), .7))
carve([(minus(finger, free), patched), (minus(shoe, free), "trim"), (minus(saddle, free), bearer), (trestles, STRAW), (spare, SPARE), (crane, "trim"),
       (bed, "trim"), (union(horns(NE), horns(SW)), lambda x, y, z: "roof" if y > 29 else "trim"),
       (GREAT.pins(SECOND, 1.0), "trim"), (SECOND.pins(THIRD, .9), "trim"), (axle, "roof")]
      + GREAT.parts() + SECOND.parts() + THIRD.parts(), 1, 50)

# ------------------------------------------------------------------------------------------------ The needle

PROFILE = [(1, 3.7), (4, 3.2), (12, 2.9), (21, 3.0), (24, 3.4), (29, 4.6), (32, 4.7), (37, 4.1), (45, 3.0), (51, 1.9), (54, 1.45), (55, 1.1), (58, 1.0), (59, .3), (62, .3)]
COLLARS = {35: STRAW, 36: STRAW, 43: "trim", 50: GREEN}


def thick(y):
    return float(np.interp(y, *zip(*PROFILE)))


def needle(x, y, z):
    dx, dz = abs(x - C), abs(z - C)
    r, R = math.hypot(dx, dz), thick(y)
    if r == 0:
        return VIOLET if y in (12, 24, 36, 48) or y >= 57 and y < 60 else PINK if y in (18, 30, 42, 54) or y >= 60 else "air"
    if r > R + (.7 if y in COLLARS else 0):
        return None
    if dx and dz:
        return COLLARS.get(y) if r > R - 1 and y in COLLARS else "roof" if y > 36 or min(dx, dz) == 1 and r > R - 1 else "wall"
    far = max(dx, dz)
    if y > 50:
        return "lamp" if y % 4 else PINK
    if y in COLLARS:
        return COLLARS[y]
    if far + 1 > R:
        return "lamp" if y % 6 == 3 or y > 30 and y % 3 == 0 else PINK if y % 6 in (2, 4) else VIOLET
    return "air"


disc(-1, 6, 1, 62, lambda x, y, z, r, a: needle(x, y, z))
for side, (dx, dz) in SIDES.items():
    d.set(C + dx, 59, C + dz, "end_rod[facing=up]"), d.set(C + dx, 60, C + dz, "end_rod[facing=up]")

# The stair around it, in steps of half a block
START, TURN, STEPS = 255, 12.6, 44
for x, z, r, a in CELLS:
    if r > 6.2:
        continue
    for lap in range(2):
        s = (a - START) % 360 + 360 * lap
        k = int(s / TURN) + 1
        if k > STEPS:
            continue
        y = 1 + (k + 1) // 2
        if r <= thick(y) + .1:
            continue
        rim = r > 5.35
        if rim:
            d.box(x, y - 1, z, x, y + (k + 1) % 2, z, "roof")
            d.set(x, y + 1, z, "roof" if k % 2 == 0 else slab("roof"))
        else:
            d.set(x, y - 1, z, "trim") if y > 2 else None
            d.set(x, y, z, slab("trim") if k % 2 else "trim")

# The gallery
for x, z, r, a in CELLS:
    if thick(23) < r <= 7.4:
        over = off(a, START + TURN * STEPS)
        if r <= 6.2 and -95 < over < 0:
            continue
        d.set(x, 23, z, WHITE if r > 6.4 else "paving")
        if r > 6.4:
            d.set(x, 22, z, stairs("trim", inn(x, z), top=True))
            d.set(x, 24, z, "trim_wall")

# ------------------------------------------------------------------------------------------------ The undercroft

DOWN, FALL, OPEN = 333, 8.2, 88                         # The stair starts at this bearing, and drops half a block every so many degrees
FLOOR = -9
WALL, WAY, LINING = 4.7, 5.6, 8.3                       # Radii: the hall, the wall around it, the passage

disc(-1, 9.3, FLOOR, -1, "wall")
disc(-1, 9.3, FLOOR, FLOOR, lambda x, y, z, r, a: "paving_2" if WALL < r <= WAY or 2.9 < r <= 3.6 else "paving")
disc(-1, WALL, FLOOR + 1, -1, "air")
disc(WALL, 9.3, FLOOR + 7, FLOOR + 7, "roof")
disc(WAY, LINING, FLOOR + 1, -1, "air")
disc(-1, 9.3, 0, 0, "trim")
# The hall opens to the passage in the south and west, and has small windows towards the stair
for a in (165, 210, 255):
    disc(WALL, WAY, FLOOR + 1, FLOOR + 5, "air", lambda x, z, r, b, a=a: abs(off(b, a)) < 13)
    for b in (-15, 15):
        x, z = P(a + b, 5.1)
        d.box(x, FLOOR + 1, z, x, FLOOR + 5, z, "roof")
for a in (20, 75, 120, 300):
    x, z = P(a, 5.1)
    d.box(x, -5, z, x, -3, z, VIOLET)
disc(3.9, WALL, -1, -1, "trim")
disc(WAY, LINING, -1, -1, "trim", lambda x, z, r, a: abs(off(a, round(a / 30) * 30)) < 5)
# The root of the needle comes through the ceiling
for y, R in ((-1, 2.9), (-2, 2.3), (-3, 1.5)):
    disc(.5, R, y, y, lambda x, y, z, r, a: "lamp" if y == -3 and (x == C or z == C) else "roof" if y == -2 else "trim")
d.box(C, -6, C, C, 4, C, "air")
d.set(C, 1, C, PINK)
d.box(C - 1, FLOOR + 1, C - 1, C + 1, FLOOR + 1, C + 1, "gold_block")
d.set(C, FLOOR + 2, C, "beacon")
for i in (-1, 0, 1):
    for x, z, side in ((i, -2, "south"), (i, 2, "north"), (-2, i, "east"), (2, i, "west")):
        d.set(C + x, FLOOR + 1, C + z, stairs("trim", side))
# The stair
for x, z, r, a in CELLS:
    if WAY < r <= LINING:
        s = (a - DOWN) % 360
        k = int(s / FALL) + 1
        if s < OPEN:
            d.set(x, 0, z, "air"), d.set(x, 1, z, "air")
        if k < 20:
            h = 4 - k
            y = h // 2 - 1 if h % 2 == 0 else (h - 1) // 2
            d.set(x, y, z, "roof" if h % 2 == 0 else slab("roof"))
            d.box(x, y - 1, z, x, FLOOR + 1 if k > 11 else y - 1, z, "wall") if y - 1 > FLOOR else None
    if DOWN + 4 <= a or a < DOWN + OPEN - 360 + 3:
        if LINING < r <= 9.2 or 4.9 < r <= WAY:
            d.set(x, 2, z, "trim_wall")
    if WAY < r <= LINING and 0 <= off(a, DOWN + OPEN) < 8 and d.get(x, 1, z) not in (None, "air"):
        d.set(x, 2, z, "trim_wall")
# Pieces of home, in the wall of the passage
HOME = ["grass_block", "sand", "clay", "podzol", "melon", "gravel", "mycelium"]
for i, a in enumerate((150, 170, 190, 210, 230, 250, 270)):
    x, z = P(a, 8.8)
    for y in (FLOOR + 1, FLOOR + 2, FLOOR + 5):
        d.set(x, y, z, "roof")
    d.set(x, FLOOR + 3, z, HOME[i]), d.set(x, FLOOR + 4, z, "lamp")
# A curtain, and the end of the passage, under the stair
for x, z, r, a in CELLS:
    if WAY < r <= LINING and abs(off(a, 312)) < 4.5:
        d.box(x, FLOOR + (1 if r > 6.7 else 4), z, x, -2, z, "purple_wool")
x, z = P(52, 7)
d.loot(x, FLOOR + 1, z, "vault", "north")

# ------------------------------------------------------------------------------------------------ Three pedestals

STONES = [("smooth_quartz", "smooth_quartz", SEA, "prismarine"), ("tuff_bricks", "tuff_brick", "waxed_cut_copper", "resin_bricks"), ("purpur_block", "purpur", "obsidian", "purpur_pillar[axis=y]")]
for n, a in enumerate((75, 195, 315)):
    x, z = P(a, 7.2)
    full, shape, heart, tile = STONES[n]
    for i in range(-1, 2):
        for k in range(-1, 2):
            d.set(x + i, 1, z + k, full if i and k else tile)
            if i and k:
                d.set(x + i, 2, z + k, slab(shape))
    for side, (dx, dz) in SIDES.items():
        d.set(x + dx, 2, z + dz, stairs(shape, opposite(side)))
    d.set(x, 2, z, heart)
    d.socket(x, 3, z, n)

# ------------------------------------------------------------------------------------------------ What they left lying about

d.box(36, 12, 37, 36, 17, 37, "iron_chain[axis=y]")
d.box(36, 11, 37, 36, 11, 37, STRAW)


def pile(x, z, *stones):
    """Cut blocks, sorted by what they were taken from."""
    for i, (dx, y, dz) in enumerate([(0, 1, 0), (1, 1, 0), (0, 1, 1), (1, 1, 1), (0, 2, 0), (1, 2, 0), (0, 2, 1)]):
        if i < 7 - (x + z) % 3:
            d.set(x + dx, y, z + dz, stones[i % len(stones)])


def tall_seat(x, z, side, y=1):
    """Two high, with a back."""
    dx, dz = SIDES[opposite(side)]
    d.set(x, y, z, "wall"), d.set(x, y + 1, z, slab("wood", top=True))
    d.box(x + dx, y, z + dz, x + dx, y + 3, z + dz, "trim_wall")


# North-west, beside the finger: what is left of the stones, and the last one of its kind
pile(3, 10, STRAW), pile(3, 13, WHITE, "calcite"), pile(6, 11, SEA), pile(6, 14, GREEN, "waxed_weathered_cut_copper")
# North: they used it up to come here
for x in range(29, 34):
    for z in range(2, 7):
        far = max(abs(x - 31), abs(z - 4))
        d.set(x, 1, z, "trim" if far < 2 else slab("trim"))
for x, z, tall in ((30, 3, 4), (31, 3, 3), (32, 3, 2), (30, 4, 3), (30, 5, 1), (32, 4, 1), (33, 2, 1), (29, 2, 2)):
    d.box(x, 2, z, x, 1 + tall, z, "amethyst_block")
d.set(31, 2, 4, None), d.set(31, 1, 4, "obsidian")
# South-west: the bench of the menders, three high, with a small one of what it should have been
d.box(11, 1, 38, 11, 2, 40, "trim_wall"), d.box(15, 1, 38, 15, 2, 40, "trim_wall")
d.box(11, 3, 38, 15, 3, 40, slab("wood", top=True))
d.set(13, 4, 39, "end_rod[facing=up]"), d.set(13, 5, 39, "end_rod[facing=up]")
for dx, dz, side in ((0, -1, "north"), (0, 1, "south"), (-1, 0, "west"), (1, 0, "east")):
    d.set(13 + dx, 4, 39 + dz, f"waxed_exposed_copper_trapdoor[facing={side},half=bottom,open=true]")
d.set(11, 4, 40, "stonecutter[facing=south]"), d.set(15, 4, 38, "purple_shulker_box[facing=up]"), d.set(15, 4, 39, "black_shulker_box[facing=up]")
tall_seat(12, 36, "south"), tall_seat(14, 36, "south")
d.set(16, 1, 36, "smithing_table"), d.set(17, 1, 36, "grindstone[face=floor,facing=south]")
d.loot(10, 1, 36, "hall", "south")

# The gallery: a seat before a window in the floor, and a glass to look down through
for a in (195, 240, 285, 330):
    x, z = P(a, 6)
    d.set(x, 23, z, "tinted_glass")
x, z = P(330, 6)
d.set(x, 24, z, "end_rod[facing=down]"), d.set(x, 25, z, "waxed_lightning_rod[facing=down]")
x, z = P(285, 5.6)
d.loot(x, 24, z, "records", "west")
x, z = P(262, 5.6)
d.set(x, 24, z, "chiseled_bookshelf[facing=west]"), d.set(x, 25, z, "chiseled_bookshelf[facing=west]"), d.set(x, 26, z, "chiseled_bookshelf[facing=west]")

# The decks of the towers
d.loot(C + 22, 21, C - 20, "hall", "west")
d.life(C + 22, 21, C - 22, "shulker")
d.set(C + 22, 21, C - 19, "magenta_shulker_box[facing=up]")
tall_seat(C - 20, C + 22, "east", 21)
d.set(C - 22, 21, C + 19, "waxed_lightning_rod[facing=up]")

for y in range(FLOOR + 3, 63):
    assert (d.get(C, y, C) or "air") == "air" or d.get(C, y, C).endswith("stained_glass"), f"The beam is blocked at {y}"
d.save()
