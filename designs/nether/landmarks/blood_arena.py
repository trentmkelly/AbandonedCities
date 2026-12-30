"""The Arena of blood: a bowl of jagged stands lying in the wings of a horned beast, whose open mouth is the overlord's box.

  North    the head. Mouth on layer 10: the box, with a tongue for a carpet. Behind the eyes: the office where next
           week's results are already written down. The neck in the street front holds the private stairs
  South    the street gate between two tusks, and a parade tunnel straight through to the sand; the tally hangs above it
  West     beasts: the ramp, pens behind bars so big that people slip through, fodder and keepers
  East     fighters: cells, armoury, sick room, mess and training hall
  Arena    dug three layers deep: a ring of sand, a moat of lava, an island, four bridges of which one is drawn up

Everything round is placed by `ring` (blocks out from the edge of the sand) and `b` (36 bays, clockwise as seen on a
map: 0 is east, 9 south, 18 west, 27 north). Mirroring west and east turns b into 18 - b.
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
from kit import Design, ORDER, SIDES, mirrored, opposite, slab, stairs
from sculpt import ball, blend, both, carve, curve, egg, half_space, limb, minus, union

d = Design("blood_arena", "Arena of blood", world="nether")
rnd = d.random

CX, CZ, A, B = 55.5, 48.5, 26, 20            # The middle of the arena and half its length and width
FIELD = -3
BONE = "smooth_quartz"
LAMP = "redstone_lamp"
CHAIN = "iron_chain[axis=y]"

# ------------------------------------------------------------------------------------------------ The shape

T = np.linspace(0, math.pi / 2, 3001)
EX, EZ = A * np.cos(T), B * np.sin(T)
NX, NZ = np.cos(T) / A, np.sin(T) / B
NX, NZ = NX / np.hypot(NX, NZ), NZ / np.hypot(NX, NZ)
ANGLE = np.arctan2(NZ, NX)
ARC = np.concatenate([[0], np.cumsum(np.hypot(np.diff(EX), np.diff(EZ)))])
LENGTH = ARC + 12 * ANGLE                     # Bays are equally wide twelve blocks out
BAY = LENGTH[-1] / 9
SLOPE = np.gradient(ANGLE) / np.gradient(ARC)


class Spot:
    def __init__(self, x, z):
        self.x, self.z = x, z
        dx, dz = x - CX, z - CZ
        ax, az = abs(dx), abs(dz)
        i = int(np.argmin((EX - ax) ** 2 + (EZ - az) ** 2))
        self.far = math.copysign(math.hypot(EX[i] - ax, EZ[i] - az), (ax / A) ** 2 + (az / B) ** 2 - 1)
        self.ring = math.floor(self.far + 0.5)
        q = LENGTH[i] / BAY
        self.b = (q if dz > 0 else -q) if dx > 0 else (18 - q if dz > 0 else 18 + q)
        self.b %= 36
        self.wide = BAY * (1 + self.far * SLOPE[i]) / (1 + 12 * SLOPE[i])
        self.bay = round(self.b) % 36
        self.off = (self.b - round(self.b)) * self.wide
        self.edge = self.wide / 2 - abs(self.off)
        gap = round(self.b - 0.5) + 0.5        # The nearest line between two bays
        self.line = gap % 36
        self.side = abs(self.b - gap) * self.wide
        self.rib = self.line in RIBS
        nx, nz = NX[i] * (1 if dx > 0 else -1), NZ[i] * (1 if dz > 0 else -1)
        self.out = ("east" if nx > 0 else "west") if abs(nx) > abs(nz) else ("south" if nz > 0 else "north")
        self.away = opposite(self.out)
        self.turn = ORDER[(ORDER.index(self.out) + 1) % 4]
        self.north = -dz / math.hypot(dx, dz)

    def near(self, b):
        """Blocks along the ring from here to b."""
        return ((self.b - b + 18) % 36 - 18) * self.wide

    def within(self, b1, b2):
        return (self.b - b1) % 36 <= (b2 - b1) % 36


RIBS = {(9 + s * (0.5 + 2 * k)) % 36 for s in (-1, 1) for k in range(9)}
ALL = {(x, z): Spot(x, z) for z in range(112) for x in range(112)}
BOWL = [s for s in ALL.values() if s.ring <= 28]


def place(b, r, off=0):
    """Where b, r lies on the plot, in fractions of blocks (the middle of block 10 is at 10)."""
    b = b % 36
    q = b if b <= 9 else 18 - b if b <= 18 else b - 18 if b <= 27 else 36 - b
    i = int(np.searchsorted(LENGTH, q * BAY))
    i = min(i, 3000)
    sx, sz = 1 if b <= 9 or b > 27 else -1, 1 if b <= 18 else -1
    nx, nz = NX[i] * sx, NZ[i] * sz
    return CX + EX[i] * sx + nx * r - nz * off, CZ + EZ[i] * sz + nz * r + nx * off


def at(b, r, off=0):
    x, z = place(b, r, off)
    return ALL[round(x), round(z)]


def tier(r):
    """The layer people stand on in the stands."""
    return 2 if r <= 3 else r - 1 if r <= 11 else 10 if r == 12 else min(r - 2, 20)


def room(b1, b2, r1, r2, floor, top, ground="paving", lining=None, ceiling=None):
    """Hollows out the solid ring from one bay to another. `top` is the layer of the ceiling, or a function of the ring."""
    for s in BOWL:
        if r1 - 1 <= s.ring <= r2 + 1:
            roof = top(s.ring) if callable(top) else top
            if r1 <= s.ring <= r2 and s.within(b1, b2):
                d.clear(s.x, floor + 1, s.z, s.x, roof - 1, s.z)
                d.dig(s.x, floor + 1, s.z, s.x, 0, s.z) if floor < 0 else None
                d.set(s.x, floor, s.z, ground)
                if ceiling:
                    d.set(s.x, roof, s.z, ceiling)
            elif lining and s.within(b1 - 1.6 / s.wide, b2 + 1.6 / s.wide):
                for y in range(floor + 1, roof):
                    if d.get(s.x, y, s.z) not in (None, "air"):
                        d.set(s.x, y, s.z, lining)


def doorway(b, r1, r2, floor, high=3, wide=1.0, ground=None):
    for s in BOWL:
        if r1 <= s.ring <= r2 and abs(s.near(b)) < wide:
            d.clear(s.x, floor + 1, s.z, s.x, floor + high, s.z)
            if floor < 0:
                d.dig(s.x, floor + 1, s.z, s.x, min(0, floor + high), s.z)
            if ground:
                d.set(s.x, floor, s.z, ground)


class Piece:
    """A corner of the plot for carving in, so that only small boxes have to be sampled. Draws on both halves if asked."""

    def __init__(self, x, z, size, both=True, only=None):
        self.x, self.z, self.size, self.both, self.only = x, z, size, both, only

    def get(self, x, y, z):
        return d.get(x + self.x, y, z + self.z)

    def set(self, x, y, z, block):
        x, z = x + self.x, z + self.z
        if not (0 <= x < 112 and 0 <= z < 112) or self.only and not self.only(x, y, z):
            return
        d.set(x, y, z, block)
        if self.both:
            d.set(111 - x, y, z, mirrored(block, "x"))


def sculpt(x, z, size, low, high, parts, both=True, only=None, **more):
    """Like carve, in a box `size` wide whose north-west corner is x, z. Shapes are given in the plot's own positions."""
    shift = [((lambda f: lambda px, py, pz: f(px + x, py, pz + z))(shape), material) for shape, material in parts]
    carve(Piece(x, z, size, both, only), shift, low, high, **more)


# ------------------------------------------------------------------------------------------------ Ground and sand

d.box(0, 0, 0, 111, 0, 111, lambda x, y, z: "paving_2" if ALL[x, z].ring % 7 == 0 or ALL[x, z].side < 0.6 else "paving")

MOAT = (-11, -8)
for s in BOWL:
    if s.ring > 0:
        continue
    d.dig(s.x, FIELD + 1, s.z, s.x, 0, s.z)
    d.set(s.x, FIELD - 2, s.z, "foundation")
    if MOAT[0] <= s.ring <= MOAT[1]:
        d.set(s.x, FIELD, s.z, "air")
        d.set(s.x, FIELD - 1, s.z, "lava")
    else:
        kerb = s.ring in (MOAT[0] - 1, MOAT[1] + 1)
        d.set(s.x, FIELD - 1, s.z, "foundation")
        d.set(s.x, FIELD, s.z, "foundation" if kerb else "soul_sand" if rnd.random() < 0.7 else "soul_soil")

# ------------------------------------------------------------------------------------------------ The stands

HEAD = lambda s: abs(s.x - CX) < 11 and s.z < CZ         # The seats give way to the head here
DRIP = {k: rnd.choice((1, 2, 2, 3, 4, 6, 7)) for k in range(400)}


def seat(s):
    """Something red runs down the stands from the upper edge of each tier."""
    r = s.ring
    down = (22 if r > 12 else 11) - r
    return "roof" if down < DRIP[int(s.b * 5)] else "trim"


for s in BOWL:
    x, z, r = s.x, s.z, s.ring
    if not 1 <= r <= 23:
        continue
    y = tier(r)
    if r == 1:                                            # The wall round the sand
        d.box(x, FIELD - 1, z, x, 2, z, "foundation")
        d.box(x, -1, z, x, 1, z, "accent" if s.side > 0.7 else "foundation")
        d.set(x, 3, z, "trim")
        if s.side < 0.6:
            d.set(x, 4, z, "trim_wall")
        else:
            d.set(x, 4, z, "nether_brick_fence")
        continue
    if r <= 12:
        d.box(x, 0, z, x, y - 1, z, "foundation" if r < 5 else "wall")
    else:
        d.box(x, 0, z, x, 9, z, "wall")
        d.set(x, 10, z, "paving" if s.side > 0.6 else "paving_2")
        d.box(x, y - 1 if r > 16 else 11, z, x, y - 1, z, "accent" if s.side < 0.6 else "wall")
    if r in (2, 3, 11, 12, 22, 23):
        d.set(x, y, z, "paving")
    else:
        d.set(x, y, z, stairs("trim" if s.side < 0.8 and not s.rib else seat(s), s.out))
    if s.rib and s.side < 0.6 and r not in (2, 3, 12):       # Spines run down from the great claws, like saws
        high = (r + 1) % 3
        d.box(x, y, z, x, y + high, z, "accent")
        d.set(x, y + high + 1, z, stairs("trim", s.out))

# ------------------------------------------------------------------------------------------------ The outer wall

SHUT = {b for b in range(36)} - {9, 0, 18, 4, 14, 20, 34}


def rim(s):
    return int(24 + 3.2 * max(0, s.north) + 0.5)


for s in BOWL:
    x, z, r = s.x, s.z, s.ring
    if r not in (24, 25) or HEAD(s):
        continue
    off = abs(s.off)
    top = rim(s)
    tooth = top + max(0, round(3.4 - off * 1.1))            # A crest of teeth
    if r == 24:
        d.box(x, 0, z, x, tooth, z, "wall")
        d.box(x, 1, z, x, 2, z, "foundation")
        for y in (10, 19, top):
            d.set(x, y, z, "accent")
        arch = 8 - off ** 1.45
        if off < 2.8:
            if s.bay not in SHUT:
                d.clear(x, 1, z, x, int(arch), z)
            else:                                         # Three narrow slits
                d.box(x, 1, z, x, int(arch), z, "accent")
                if abs(off - 1.6) < 0.5 or off < 0.5:
                    d.box(x, 3, z, x, int(arch) - 1, z, "iron_bars")
        look = 0 if s.bay in (9, 27) else (1 if s.near(9) > 0 else -1) * -0.8        # Every eye looks towards the gate
        lid = 2.3 * (1 - (off / 3.4) ** 2)
        for y in range(12, 18):
            if abs(y - 14.5) < lid:
                pupil = abs(s.off - look)
                d.set(x, y, z, "obsidian" if pupil < 0.55 else "shroomlight" if pupil < 1.6 else "iron_bars")
    else:
        lid = 2.3 * (1 - (off / 3.4) ** 2)
        if s.side < 1.1:                                 # Piers
            d.box(x, 0, z, x, 20, z, "accent")
            d.box(x, 1, z, x, 2, z, "foundation")
            d.set(x, 21, z, stairs("trim", s.away))
        else:
            for y in (9, 19):
                d.set(x, y, z, stairs("trim", s.away, top=True))
            d.set(x, 10, z, slab("trim"))
            d.set(x, 20, z, slab("trim"))
            if off < 3.6:                                 # Heavy brows and lids
                d.set(x, 17 if off < 1.6 else 16, z, stairs("trim", s.away, top=True))
                d.set(x, 12 if off < 1.6 else 13, z, stairs("trim", s.away)) if off < 2.8 else None
        d.set(x, top, z, stairs("trim", s.away, top=True))

# ---- The arcade on the ground and the passage over it

for s in BOWL:
    x, z, r = s.x, s.z, s.ring
    if not 17 <= r <= 23:
        continue
    d.clear(x, 11, z, x, tier(r) - 2, z)
    if r < 19:
        continue
    d.clear(x, 1, z, x, 9, z)
    d.set(x, 0, z, "paving_2" if s.side < 0.6 or r == 21 else "cobbles")
    if s.side < 0.6:                                      # Ribs, as inside a whale
        d.set(x, 9, z, "trim")
        if r in (19, 23):
            d.box(x, 7, z, x, 8, z, "trim")
            d.set(x, 6, z, stairs("trim", s.out if r == 23 else s.away, top=True))
    if r == 21 and abs(s.off) < 0.55 and s.bay % 2:
        d.set(x, 9, z, CHAIN)
        d.set(x, 8, z, CHAIN)
        d.set(x, 7, z, "soul_lantern[hanging=true]")

# ------------------------------------------------------------------------------------------------ Claws and wings

RADII = [26.4, 27.2, 27, 25.6, 21, 14.5, 9.5]
HEIGHTS = [0, 10, 22, 30, 39, 45, 46.5]
THICK = [2.0, 1.7, 1.6, 1.5, 1.3, 0.95, 0.25]


def lift(b):
    """How high the claws stretch: they grow from the gate to the head."""
    turn = min(abs((b - 9) % 36), abs((9 - b) % 36)) / 16.5
    return 0.6 + 0.5 * turn ** 1.3


def claw(b):
    g = lift(b)
    pts = []
    for r, y in zip(RADII, HEIGHTS):
        px, pz = place(b, r)
        pts.append((px + 0.5, 22 + (y - 22) * g if y > 22 else y, pz + 0.5))
    return pts


for line in sorted(RIBS):
    if 9.6 < line < 27:
        pts = claw(line)
        xs, zs = [p[0] for p in pts], [p[2] for p in pts]
        x0, z0 = int(min(xs)) - 3, int(min(zs)) - 3
        size = int(max(max(xs) - x0, max(zs) - z0)) + 4
        sculpt(x0, z0, size, 1, 54, [(curve(pts, THICK, 5), "trim"), (curve(pts[4:], [1.3, 1.0, 0.3], 5), BONE)],
               only=lambda x, y, z: ALL[x, z].ring >= 24 or y > tier(ALL[x, z].ring) + 3)
        x, y, z = pts[-2]                                 # A cage of light hangs from every claw
        x, y, z = int(x), int(y) - 2, int(z)
        for side in (x, 111 - x):
            d.box(side, y - 4, z, side, y + 1, z, CHAIN)
            d.box(side - 1, y - 7, z - 1, side + 1, y - 5, z + 1, "iron_bars")
            d.set(side, y - 5, z, "trim")
            d.set(side, y - 6, z, "shroomlight")
            d.set(side, y - 7, z, "magma_block")

WINGS = [19.5, 21.5, 23.5, 25.5]
for s in BOWL:
    b = s.b if s.x < 56 else (18 - s.b) % 36
    if not (WINGS[0] <= b <= WINGS[-1]) or s.ring < 10:
        continue
    v = (b - WINGS[0]) % 2 / 2
    inner = 14 + 7.5 * math.sin(math.pi * v) ** 0.7 + (3 if b < 21.5 else 0) * (1 - v)
    if s.far < inner or s.far > 26:
        continue
    g = lift(b)

    def sail(r):
        y = np.interp(-r, [-q for q in RADII[3:]], HEIGHTS[3:])
        return 22 + (y - 22) * g - 1.6 * math.sin(math.pi * v)

    low, high = sail(min(26, s.far + 0.6)), sail(s.far - 0.6)
    if s.far > 24.9:
        low = rim(s) + 1
    for y in range(round(low), max(round(low), round(high) - 1) + 1):
        if d.get(s.x, y, s.z) is None:
            d.set(s.x, y, s.z, "roof")

# ------------------------------------------------------------------------------------------------ The head

RED, GUM = "nether_wart_block", "red_nether_bricks"

for s in BOWL:                                            # Out with the seats, in with a tower to carry it
    if HEAD(s) and s.ring >= 4:
        x, z = s.x, s.z
        d.clear(x, 1, z, x, 60, z)
        if z < 4:
            d.set(x, 0, z, "paving")
            continue
        d.box(x, 0, z, x, 9, z, "wall")
        d.set(x, 10, z, "paving_2" if z > 14 else "paving")
        if x in (45, 66) or z == 4:
            d.box(x, 11, z, x, 20 if z < 20 else 15, z, "wall")
        if z == 24:
            d.box(x, 3, z, x, 9, z, "accent" if x % 4 in (1, 2) else "wall")

cranium = egg((56, 28, 14.5), (11.6, 10, 11.6))
snout = egg((56, 22.4, 24.5), (8.6, 4.7, 9.5))
skull = blend(3, cranium, snout, limb((45.6, 27, 17), (45.8, 17, 15), 2.6, 2.2), limb((54.2, 27.6, 27.5), (45.5, 33.5, 19.5), 1.7, 1.5),
              egg((56, 25.4, 31), (4.6, 2.2, 2.6)))
skull = minus(skull, ball((49.8, 28.9, 26.8), 3.2), ball((53.4, 26.6, 32.6), 1.0), half_space((56, 17.8, 0), (0, 1, 0)))
eye = egg((50.0, 28.5, 22.9), (3.4, 2.9, 2.6))
jaw = curve([(46, 18, 13), (45.8, 12.5, 19), (47.6, 9.6, 26), (51.5, 8.9, 31), (56, 8.7, 32.6)], [2.5, 2.3, 2.0, 1.8, 1.8])
WEST = lambda x, y, z: x < 56
sculpt(30, 0, 40, 6, 61, [
    (eye, "shroomlight"), (skull, "roof"), (jaw, "roof"),
    (curve([(47.5, 34.5, 14), (41, 39.5, 11.5), (36.5, 46, 13), (37.5, 53, 18.5), (42, 57, 24)], [2.7, 2.4, 1.9, 1.2, 0.3]), "trim"),
    (union(*(curve([(56, y, z), (56, y + h * 0.7, z - 1.2), (56, y + h, z - 3.4)], [1.3, 0.9, 0.3]) for y, z, h in ((36.5, 20, 5), (37, 15, 6), (35, 9.5, 6)))), "trim"),
], only=WEST, only_full=("shroomlight",))

d.box(47, 10, 3, 64, 30, 3, "wall")                       # The neck, with the stairs in it
d.box(47, 10, 3, 47, 30, 9, "wall")
d.box(64, 10, 3, 64, 30, 9, "wall")
d.box(47, 0, 3, 64, 9, 3, "wall")
for x in (47, 51, 60, 64):
    d.box(x, 1, 2, x, 28, 2, "accent")
    d.set(x, 29, 2, stairs("trim", "south"))
d.box(47, 31, 3, 64, 31, 9, lambda x, y, z: None if d.get(x, y, z) else "roof")
for y in (9, 19, 27):
    d.box(48, y, 2, 63, y, 2, lambda x, y, z: d.get(x, y, z) or stairs("trim", "south", top=True))
sculpt(50, 0, 12, 12, 40, [(union(*(curve([(56, y, 4), (56, y + 1.6, 1.8), (56, y + 4, 0.4)], [1.5, 1.0, 0.3]) for y in (13, 20, 27))), "trim")], only=WEST)

def mouth(x, z):
    """Half the width of the mouth at this depth."""
    return abs(x - 55.5) < (9 if z < 25 else 9 - (z - 24) * 0.75)


for z in range(15, 33):
    for x in range(45, 67):
        if mouth(x, z):
            d.clear(x, 11, z, x, 17, z)
            d.set(x, 10, z, GUM)
            d.set(x, 9, z, "roof") if z > 24 else None
            for y in (18, 19):
                if d.get(x, y, z):
                    d.set(x, y, z, RED if z % 3 else GUM)
                    break
        elif z < 25 and x in (46, 65) and d.get(x, 13, z):
            d.box(x, 11, z, x, 17, z, RED)
fangs = [limb((x, 19, z), (x - 0.1, 19 - h, z + 0.3), r, 0.2) for x, z, h, r in
         ((47.9, 25.5, 5.5, 1.1), (49.2, 29, 8.6, 1.5), (51.6, 31.8, 4.6, 1.0), (54.4, 33, 3.6, 0.9))]
fangs += [limb((x, 9.6, z), (x, 9.6 + h, z + 0.2), r, 0.2) for x, z, h, r in
          ((46.4, 23, 4.8, 1.0), (47.6, 27, 6.2, 1.2), (50.8, 30.8, 4.6, 1.0), (53.4, 32.4, 3.4, 0.8))]
sculpt(44, 20, 14, 8, 20, [(union(*fangs), BONE)], only=WEST)
for x in range(53, 59):                                   # The tongue hangs out over the arena
    for z in range(14, 36):
        half = 2 if z < 33 else 1
        if abs(x - 55.5) < half + 0.6:
            y = 10 if z < 33 else 43 - z
            d.set(x, y, z, "nether_wart_block" if abs(x - 55.5) > 0.6 else "red_concrete")
            d.box(x, 11, z, x, 12, z, "air") if z > 30 else None
for x in (55, 56):
    d.clear(x, 11, 30, x, 13, 34)

# ------------------------------------------------------------------------------------------------ Ways in

def put(b, r, y, block, off=0):
    s = at(b, r, off)
    d.set(s.x, y, s.z, block(s) if callable(block) else block)
    return s


def ramp(b1, b2, r1, r2, low, rise, block="paving", rail=True):
    """A slope along the ring, half a block up for every block, from bay b1 towards b2."""
    way = 1 if (b2 - b1) % 36 < 18 else -1
    middle = at(b1, (r1 + r2) / 2).wide
    for s in BOWL:
        if not r1 - 1 <= s.ring <= r2:
            continue
        u = ((s.b - b1 + 18) % 36 - 18) * way * middle
        if not 0 <= u < rise * 2 + 1:
            continue
        halves = min(rise * 2, int(u) + 1)
        y = low + halves // 2 if halves % 2 == 0 else low + halves // 2 + 1
        if s.ring < r1:                                   # A rail on the inside
            if rail and halves >= rise * 2 - 9:
                d.set(s.x, low + rise + 1, s.z, "trim_wall")
            continue
        d.clear(s.x, y, s.z, s.x, y + 3, s.z)
        d.set(s.x, y, s.z, block if halves % 2 == 0 else slab("paving"))
        d.box(s.x, max(low + 1, y - 2) if y > low + 4 else low + 1, s.z, s.x, y - 1, s.z, "accent")


def rows(x1, x2, z1, z2):
    return [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]


def lane(cells, ground):
    """A gate of the arena: from the street, down three steps behind the stands and out onto the sand."""
    for x, z in cells:
        s = ALL[x, z]
        r = s.ring
        if r < 1 or r > 23:
            continue
        y = min(0, max(FIELD, r - 15))
        top = 9 if r > 12 else max(2, tier(r) - 1) if r > 3 else 2
        d.clear(x, 1, z, x, top - 1 if r <= 12 else 9, z)
        d.dig(x, y + 1, z, x, 0, z)
        d.set(x, y, z, stairs("trim", s.out) if 12 <= r <= 14 else ground)


def grille(cells, low, high, block="iron_bars"):
    for x, z in cells:
        d.box(x, low, z, x, high, z, block)


for b1, b2 in ((7.5, 4.8), (10.5, 13.2), (33.5, 30.9), (20.5, 23.1)):
    ramp(b1, b2, 21, 23, 0, 10)

SOUTH = rows(52, 59, 68, 93)
lane(SOUTH, "paving_2")
lane(rows(4, 32, 46, 51), "cobbles")
lane(rows(79, 107, 47, 50), "paving")
for x in range(52, 60):
    z = next(z for z in range(68, 74) if ALL[x, z].ring == 1)
    d.box(x, 1 if x % 2 else 0, z, x, 1, z, "iron_bars")
for z in range(46, 52):
    x = next(x for x in range(33, 26, -1) if ALL[x, z].ring == 1)
    d.box(x, 1, z, x, 1, z, "polished_basalt[axis=y]") if z % 2 else None
for x, z in rows(3, 7, 46, 51) + rows(104, 108, 47, 50):   # Doors to the street
    if ALL[x, z].ring >= 24:
        d.clear(x, 1, z, x, 7, z)
        d.set(x, 0, z, "cobbles")
        d.set(x, 7, z, "iron_bars")
        if z % 2 and ALL[x, z].ring == 24:
            d.set(x, 6, z, "iron_bars")

for b in (3.5, 14.5, 22.5, 31.5):                         # Low ways, to the front row
    for s in BOWL:
        r, off = s.ring, abs(s.near(b))
        if 4 <= r <= 18 and off < 1.15:
            y = {4: 2, 5: 1}.get(r, 0)
            d.clear(s.x, y + 1, s.z, s.x, max(3, tier(r) + 4) if r < 6 else 3, s.z)
            d.set(s.x, y, s.z, stairs("trim", s.away) if y else "paving_2")
        elif r in (4, 5) and off < 2.2:
            d.set(s.x, tier(r), s.z, "trim")
            d.set(s.x, tier(r) + 1, s.z, "trim_wall")
for b in (5.5, 12.5, 7.5, 10.5, 20.5, 33.5, 24.5, 29.5, 18.5, 35.5):     # High ways, from the passage to the middle of the stands
    for s in BOWL:
        r, off = s.ring, abs(s.near(b))
        if 13 <= r <= 16 and off < 1.15:
            d.clear(s.x, 11, s.z, s.x, 13 if r == 16 else 19, s.z)
            d.set(s.x, 10, s.z, "paving_2")
        elif 13 <= r <= 15 and off < 2.2:
            d.box(s.x, 11, s.z, s.x, tier(r), s.z, "trim")
            d.set(s.x, tier(r) + 1, s.z, "trim_wall")

# ------------------------------------------------------------------------------------------------ Below the stands: beasts in the west, fighters in the east

under = lambda r: 2 if r <= 4 else tier(r) - 1
low = lambda r: min(under(r), 3)
room(14.95, 21.4, 2, 8, FIELD, under, "soul_soil")
room(14.95, 21.4, 10, 11, FIELD, 2, "cobbles")
room(32.75, 3.05, 2, 8, FIELD, low, "paving")
room(32.75, 3.05, 10, 11, FIELD, 2, "paving_2", "polished_blackstone_bricks")


def bars(b1, b2, r, low, high, block, gap=2):
    """Bars as thick as a leg. Anything smaller than a beast walks between them."""
    for s in BOWL:
        if s.ring == r and s.within(b1, b2):
            solid = (s.z if s.out in ("east", "west") else s.x) % gap == 0
            for y in range(low, high + 1):
                d.set(s.x, y, s.z, block if solid else "air") if y <= 0 else d.set(s.x, y, s.z, block) if solid else d.clear(s.x, y, s.z, s.x, y, s.z)


def wall_off(b, r1, r2, low, high, block):
    for s in BOWL:
        if r1 <= s.ring <= r2 and abs(s.near(b)) < 0.71:
            for y in range(low, high(s.ring) if callable(high) else high + 1):
                d.set(s.x, y, s.z, block)


BASALT = "polished_basalt[axis=y]"
for b in (15.75, 17.45, 18.55, 19.55):
    wall_off(b, 2, 9, FIELD + 1, under, "foundation")
for b1, b2 in ((15.05, 15.6), (15.95, 17.3), (18.7, 19.4), (19.8, 21.2)):
    bars(b1, b2, 9, FIELD + 1, 1, BASALT)
    bars(b1, b2, 1, FIELD + 1, 1, BASALT)
for b in (16.55, 16.65):                                  # Something has bent the bars of the largest pen
    s = at(b, 9)
    d.set(s.x, -1, s.z, "air"), d.set(s.x, -2, s.z, "air"), d.set(s.x, 0, s.z, "air")
for b in (0.55, 1.4, 2.25, 35.45, 34.05):
    wall_off(b, 2, 9, FIELD + 1, low, "polished_blackstone_bricks")
for b in (0.95, 1.8, 2.65, 34.75, 33.4):
    for s in BOWL:
        if s.ring == 9 and abs(s.near(b)) < 1.3:
            d.box(s.x, FIELD + 1, s.z, s.x, 0, s.z, "iron_bars" if abs(s.near(b)) > 0.6 else "air")
            d.set(s.x, FIELD, s.z, "paving")
for b1, b2 in ((0.7, 1.25), (1.55, 2.1), (2.4, 2.95)):    # From the cells one can see how the others are doing
    for s in BOWL:
        if s.ring == 1 and s.within(b1, b2):
            d.set(s.x, -1, s.z, "iron_bars"), d.set(s.x, 0, s.z, "iron_bars")

# ------------------------------------------------------------------------------------------------ Rooms on the street

room(10.55, 13.75, 13, 17, 0, 5, "crimson_planks", "dark_prismarine", "floor")             # Betting office, and the money above it
room(10.55, 13.75, 13, 17, 5, 10, "polished_blackstone", "polished_blackstone_bricks")
room(4.2, 7.4, 13, 17, 0, 5, "polished_deepslate", "red_nether_bricks", "floor")           # Kitchen and canteen, the critics upstairs
room(4.2, 7.4, 13, 17, 5, 10, "floor", "stripped_crimson_hyphae")
room(0.65, 2.75, 13, 17, 0, 6, "cobbles", "polished_blackstone")                           # Mess
room(33.8, 35.4, 13, 17, 0, 9, "soul_sand", "deepslate_bricks")                            # Training hall
room(32.25, 33.35, 13, 17, 0, 5, "polished_blackstone", "smooth_quartz")                   # Latrines
room(20.75, 21.75, 13, 17, 0, 5, "polished_blackstone", "smooth_quartz")
room(15.25, 17.35, 13, 17, 0, 6, "cobbles", "red_nether_bricks")                           # Fodder
room(18.6, 20.4, 13, 17, 0, 5, "wood", "stripped_warped_hyphae")                           # Keepers
room(23.2, 25.1, 13, 17, 0, 6, "polished_blackstone", "crimson_planks")                    # The overlord's guard
room(28.9, 30.8, 13, 17, 0, 6, "polished_deepslate", "polished_blackstone_bricks")         # The overlord's kitchen
for b, wide in ((11.0, 1.3), (12.0, 1.3), (4.7, 1.3), (6.8, 1.3), (1.0, 1.1), (2.3, 1.1), (34.5, 1.6), (32.8, 0.8), (21.2, 0.8), (16.3, 1.6),
                (19.5, 1.1), (24.2, 1.1), (29.8, 1.1)):
    doorway(b, 18, 18, 0, 3, wide)
ramp(7.35, 5.8, 13, 14, 0, 5, rail=False)
ramp(13.7, 12.1, 13, 14, 0, 5, rail=False)

# ------------------------------------------------------------------------------------------------ Inside the neck and the skull

d.clear(46, 1, 5, 65, 9, 14)                              # The private hall
d.box(46, 0, 5, 65, 0, 14, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "red_nether_bricks")
d.box(46, 1, 15, 65, 9, 15, lambda x, y, z: "polished_blackstone_bricks" if x % 5 else "gilded_blackstone")
d.clear(48, 11, 4, 63, 29, 8)
d.clear(47, 11, 9, 64, 16, 14)
d.box(46, 11, 10, 65, 17, 14, lambda x, y, z: "polished_blackstone_bricks" if x in (46, 65) else None)
d.box(47, 17, 9, 64, 17, 14, "polished_blackstone")
d.box(48, 17, 9, 63, 30, 9, "wall")
d.box(47, 10, 4, 64, 10, 14, "polished_blackstone")
d.box(48, 30, 4, 63, 30, 8, "wall")
d.clear(54, 1, 2, 57, 5, 4)                               # Its door to the street, for those who do not queue
d.box(54, 0, 0, 57, 0, 4, "gilded_blackstone")
for x, hinge in ((54, None), (55, "left"), (56, "right"), (57, None)):
    if hinge:
        d.door(x, 1, 3, "south", "wood", hinge)
        d.set(x, 3, 3, "red_stained_glass")
    else:
        d.box(x, 1, 3, x, 3, 3, "accent")
d.box(54, 4, 3, 57, 5, 3, "accent")
for x in (53, 58):
    d.box(x, 1, 1, x, 3, 1, "trim_wall")
    d.set(x, 4, 1, "soul_lantern")

d.flight(49, 1, 6, "east", 10, 2, "trim", "trim")
d.flight(49, 11, 7, "east", 8, 2, "trim", "trim")
d.box(57, 18, 4, 63, 18, 8, "polished_blackstone")
d.flight(56, 19, 5, "west", 7, 2, "trim", "trim")
d.box(48, 25, 4, 49, 25, 8, "polished_blackstone")
d.box(50, 26, 6, 56, 26, 6, "iron_bars")
for x in range(53, 59):
    d.set(x, 11, 5, "trim_wall"), d.set(x, 11, 8, "trim_wall") if d.get(x, 11, 8) is None else None

hollow = lambda x, y, z: ((x - 55.5) / 9.8) ** 2 + ((y - 27.5) / 8.2) ** 2 + ((z - 14.0) / 9.6) ** 2 < 1
for y in range(26, 33):                                   # The office behind the eyes
    for z in range(9, 23):
        for x in range(46, 66):
            if hollow(x, y, z) and z >= 10:
                d.clear(x, y, z, x, y, z)
                if not hollow(x, y + 1, z) or y == 32:
                    d.set(x, y + 1, z, "crimson_planks" if x % 4 else "stripped_crimson_hyphae[axis=z]")
                if y == 26:
                    d.set(x, 25, z, "dark_prismarine" if (x + z) % 2 else "polished_blackstone")
d.clear(48, 26, 9, 49, 27, 10)
d.box(48, 25, 9, 49, 25, 10, "polished_blackstone")
for x in (49, 62):                                        # Whoever looks out through the pupils sees the whole arena
    d.clear(x, 27, 20, x, 30, 27)
    d.box(x, 26, 20, x, 26, 23, "roof")

# ---- The box: a throne, a sideboard, and a lid in the tongue for petitions that have been turned down
d.box(53, 11, 14, 58, 11, 15, "gilded_blackstone")
d.box(53, 11, 16, 58, 11, 16, stairs("polished_blackstone_brick", "north"))
d.box(54, 12, 14, 57, 15, 14, "gold_block")
d.box(55, 12, 14, 56, 16, 14, "crimson_hyphae")
d.set(55, 12, 15, stairs("crimson", "north")), d.set(56, 12, 15, stairs("crimson", "north"))
for x in (54, 57):
    d.set(x, 12, 15, "gilded_blackstone")
    d.set(x, 13, 15, "wither_skeleton_skull[rotation=8]")
    d.set(x, 16, 14, "polished_blackstone_wall"), d.set(x, 17, 14, None)
for x in (49, 50, 61, 62):                                # Behind the throne on both sides
    d.clear(x, 11, 13, x, 13, 16)
for x in (48, 63):
    for z in (17, 20, 23):
        d.set(x, 11, z, "polished_blackstone_wall"), d.set(x, 12, z, "candle[candles=3,lit=true]")
for z in (18, 19):
    d.set(48, 11, z, "polished_blackstone"), d.set(63, 11, z, "polished_blackstone")
d.set(48, 12, 18, "brewing_stand"), d.set(48, 12, 19, "decorated_pot"), d.set(63, 12, 18, "bell[attachment=floor]"), d.set(63, 12, 19, "cake")
for x in (51, 60):                                        # Lesser chairs for lesser lords
    for z in (21, 24):
        d.set(x, 11, z, stairs("crimson", "north"))
for x in (55, 56):                                        # The uvula burns
    d.set(x, 18, 21, RED)
d.box(55, 17, 20, 56, 17, 21, RED), d.box(55, 15, 21, 56, 16, 21, "shroomlight")
for x in (48, 63):
    d.set(x, 18, 22, "shroomlight"), d.set(x, 18, 17, "shroomlight")
for y in range(3, 11):
    d.clear(55, y, 18, 56, y, 19)
    d.set(55, y, 18, "ladder[facing=south]")
d.box(56, 3, 18, 56, 9, 18, "polished_blackstone_bricks")
d.set(55, 10, 18, "crimson_trapdoor[facing=south,half=top,open=false]")
for x, z in ((56, 18), (55, 19), (56, 19)):
    d.set(x, 10, z, "crimson_trapdoor[facing=south,half=top,open=false]")

# ---- The office: whatever the crowd shouts, the season has been written down up here
LAST = ["rrwrrrrr", "rrrrwrrr", "rwrrrrrr", "rrrrrrwr"]


def results(cells, rows):
    """A board with a line of coloured squares for each day: red if the beast won."""
    for (x, z, y), c in zip(cells, "".join(rows)):
        d.set(x, y, z, {"r": "red_concrete", "w": "white_concrete", ".": "black_concrete"}[c])


results([(52 + i, 9, 30 - j) for j in range(4) for i in range(8)], LAST)
for x in range(53, 59):
    d.set(x, 26, 14, "crimson_slab[type=top]")
d.set(53, 26, 14, "crimson_planks"), d.set(58, 26, 14, "crimson_planks")
d.set(55, 26, 13, stairs("crimson", "north")), d.set(57, 27, 14, "candle[candles=2,lit=true]"), d.set(54, 27, 14, "decorated_pot"), d.set(56, 27, 14, "bell[attachment=floor]")
for x in (51, 60):
    d.set(x, 26, 11, "bookshelf"), d.set(x, 27, 11, "bookshelf"), d.set(x, 26, 12, "lectern[facing=south]")
d.loot(62, 26, 13, "treasure", "west"), d.loot(62, 26, 12, "books", "west")
d.set(49, 26, 15, "brewing_stand"), d.set(49, 26, 14, "cauldron"), d.set(49, 26, 16, "decorated_pot")
d.set(55, 31, 14, CHAIN), d.set(55, 30, 14, "soul_lantern[hanging=true]"), d.set(55, 32, 14, CHAIN)
for x, z in rows(53, 58, 17, 20):                         # The arena as a model on a low table, with every bridge where it will be needed
    edge = x in (53, 58) or z in (17, 20)
    d.set(x, 26, z, "polished_blackstone" if edge else "soul_sand")
    if edge and (x + z) % 2:
        d.set(x, 27, z, "polished_blackstone_wall")
d.set(55, 27, 18, "wither_skeleton_skull[rotation=2]"), d.set(56, 27, 19, "skeleton_skull[rotation=10]")

# ---- Down the throat, and the two rooms beside it
d.box(53, 0, 13, 58, 0, 13, "gilded_blackstone")
lane(rows(53, 58, 14, 28), "polished_blackstone")
d.box(53, 1, 14, 58, 6, 16, lambda x, y, z: "air")
for z in range(17, 25):
    for x in range(53, 59):
        d.clear(x, 1, z, x, 2 if (x, z) in ((55, 18), (56, 19), (55, 19)) else 1, z)
for x in range(53, 59):                                   # Half-drawn bars, like the baleen of a whale
    d.box(x, 0 if x % 2 else 1, 27, x, 1, 27, "iron_bars")
for x1, x2, lining in ((46, 51, "soul_soil"), (60, 65, "polished_deepslate")):
    d.box(x1, FIELD, 17, x2, FIELD, 24, lining)
    d.dig(x1, FIELD + 1, 17, x2, 0, 24)
    d.clear(x1, 1, 17, x2, 1, 24)
for x in (52, 59):
    d.box(x, FIELD + 1, 20, x, -1, 21, "air")
    d.box(x, FIELD, 20, x, FIELD, 21, "polished_blackstone")
for i, (x, z) in enumerate(((46, 17), (48, 17), (50, 17), (46, 22), (48, 22), (50, 22))):         # Coffins, stacked by size
    d.box(x, -2, z, x, -2, z + 1, "crimson_planks" if i % 2 else "warped_planks")
    if i != 4:
        d.box(x, -1, z, x, -1, z + 1, slab("blackstone"))
d.set(51, -2, 19, "soul_lantern"), d.set(46, -2, 20, "stonecutter[facing=east]"), d.loot(46, -2, 19, "armory", "east")
for i in range(8):                                        # Lost property: helmets, and boots that no longer make a pair
    z = 17 + i
    d.set(65, -2, z, "crimson_planks" if i % 3 else "barrel[facing=west]")
    d.set(65, -1, z, ("skeleton_skull[rotation=4]", "decorated_pot", "wither_skeleton_skull[rotation=4]", "candle", "skeleton_skull[rotation=6]")[i % 5])
d.box(61, -2, 24, 64, -2, 24, "polished_blackstone_slab[type=top]"), d.set(62, -1, 24, "bell[attachment=floor]"), d.set(60, -2, 17, "chiseled_bookshelf[facing=south]")
d.loot(64, -2, 17, "home", "south"), d.set(60, -2, 22, "soul_lantern")

# ---- The private hall
for x in (46, 65):
    for z in (6, 10, 13):
        d.box(x, 1, z, x, 9, z, "gilded_blackstone" if z == 10 else "polished_blackstone")
for x in (52, 59):
    d.box(x, 6, 11, x, 9, 11, CHAIN), d.set(x, 5, 11, "soul_lantern[hanging=true]")
d.box(61, 1, 12, 63, 1, 12, "polished_blackstone_slab[type=top]"), d.set(62, 2, 12, "bell[attachment=floor]")
for z in (8, 9, 10):                                      # The line of those waiting for a word. One of them waited long
    d.set(64, 1, z, stairs("crimson", "east"))
d.set(64, 2, 9, "skeleton_skull[rotation=4]")
d.box(47, 1, 11, 47, 3, 13, "bookshelf"), d.loot(48, 1, 14, "treasure", "north")
d.box(51, 11, 10, 53, 11, 10, "crimson_planks"), d.set(52, 12, 10, "brewing_stand"), d.set(53, 12, 10, "decorated_pot"), d.set(51, 12, 10, "candle[candles=4,lit=true]")
for x in (52, 59):
    d.set(x, 16, 12, "soul_lantern[hanging=true]")

# ------------------------------------------------------------------------------------------------ The street gate

for s in BOWL:
    if 44 <= s.x <= 67 and s.z > 90 and s.ring >= 24:
        d.clear(s.x, 1, s.z, s.x, 40, s.z)
for x, z in rows(44, 67, 92, 97):
    off = abs(x - 55.5)
    arch = 9.4 - max(0, off - 0.5) ** 1.35 * 0.55
    if z > 95 and off > 10:
        continue
    d.box(x, 0, z, x, 0, z, "paving_2")
    if off < 4 + (z - 93) * 0.5:
        d.box(x, round(arch + (z - 93) * 0.7) + 1, z, x, 23, z, "wall")
    else:
        d.box(x, 1, z, x, 23, z, "accent" if off > 9 and z < 96 or 5.9 + (z - 94) * 0.5 > off else "wall")
        d.box(x, 1, z, x, 2, z, "foundation")
for x in range(44, 68):
    off = abs(x - 55.5)
    front = 97 if off <= 10 else 95
    for y in range(3, 22):                                # Darker behind the teeth
        if d.get(x, y, front) == "wall" and off < 9:
            d.set(x, y, front, "accent")
    for y in (12, 22):
        d.set(x, y, front + 1, stairs("trim", "north", top=True))
    d.set(x, 13, front + 1, slab("trim"))
    d.box(x, 23, 92, x, 23, front, "trim")
    for y in range(14, 21):                               # The largest of the eyes, which looks at whoever comes
        lid = 3.4 * (1 - (off / 8.2) ** 2)
        if off < 8.2 and abs(y - 17) < lid:
            far = math.hypot(off, y - 17)
            d.set(x, y, front, "obsidian" if off < 1.2 and abs(y - 17) < 2.6 else "shroomlight" if far < 3.4 else BONE)
            d.set(x, y, front + 1, None)
        elif off < 9 and abs(y - 17) < lid + 1.3:
            d.set(x, y, front + 1, stairs("trim", "north", top=y > 17))
sculpt(44, 92, 14, 1, 16, [(union(*(limb((x, y, 98), (x + 0.2, y - h, 98.4), r, 0.2) for x, y, h, r in
       ((47.6, 5.4, 3.2, 1.0), (49.6, 9.4, 4.2, 1.2), (52.2, 12, 5.0, 1.4), (55.0, 12.6, 3.0, 1.0)))), BONE)], only=WEST)        # Teeth in the arch
for x in (47, 64):                                        # Cracks for guards to look through
    d.box(x, 4, 97, x, 8, 97, "red_stained_glass")
sculpt(36, 92, 20, 1, 34, [
    (curve([(43.5, 0, 101), (40.5, 8, 102.5), (40.8, 15, 102.5), (44.5, 21.5, 101.5), (50.5, 26, 100.5)], [2.3, 2.2, 1.9, 1.4, 0.3]), BONE),
    (curve([(43.5, 0, 101), (41.8, 3.5, 101.8)], [3.0, 2.7]), "trim")], only=WEST)
for x in (46, 65):
    d.set(x, 1, 99, "foundation"), d.set(x, 2, 99, "trim_wall"), d.set(x, 3, 99, "netherrack"), d.set(x, 4, 99, "fire")

# ---- The tally above it, for the stands to read: beasts eight, fighters one
BOARD = ["r...r.w.w.w.w..w.w.w.w",
         "rrrrr.w.w.w.w..w.w.w.w",
         "r.r.r.w.w.w.w..w.w.w.w",
         ".rrr..w.w.w.w..w.w.w.w",
         ".r.r..................",
         "......................",
         ".ggg..w...............",
         "ggggg.w...............",
         "g.g.g.w...............",
         "ggggg.w..............."]
d.box(44, 24, 92, 67, 35, 93, "accent")
d.walls(44, 24, 92, 67, 35, 92, "trim")
d.box(44, 24, 91, 67, 24, 91, stairs("trim", "south", top=True))
for j, line in enumerate(BOARD):
    for i, c in enumerate(line):
        d.set(66 - i, 34 - j, 92, {"r": "red_concrete", "w": "white_concrete", "g": "light_gray_concrete", ".": "black_concrete"}[c])
for x in range(44, 68):
    off = abs(x - 55.5)
    high = 36 + round(max(0, 4.5 - off * 0.9)) + (2 if off > 9 else 0) + (off > 10.9) * 2
    d.box(x, 36, 92, x, high, 93, "accent")
    d.set(x, high + 1, 92, stairs("trim", "south")), d.set(x, high + 1, 93, stairs("trim", "north"))
for x in (44, 45, 50, 55, 56, 61, 66, 67):                # Buttresses behind it
    d.box(x, 24, 94, x, 31, 94, "trim"), d.box(x, 24, 95, x, 27, 95, "trim"), d.set(x, 32, 94, stairs("trim", "north")), d.set(x, 28, 95, stairs("trim", "north"))
for x in (47, 53, 58, 64):
    d.set(x, 24, 95, "netherrack"), d.set(x, 25, 95, "fire")
FACE = ["b.......b", "bb.....bb", ".bbbbbbb.", ".b..b..b.", ".bbbbbbb.", "..bbbbb..", "..b.b.b.."]
for j, line in enumerate(FACE):                           # And a face on its back, for the street
    for i, c in enumerate(line):
        if c == "b":
            d.set(51 + i + (i > 4), 34 - j, 94, "roof")
            if i == 4:
                d.set(56, 34 - j, 94, "roof")
        elif j == 3:
            d.set(51 + i + (i > 4), 34 - j, 94, "shroomlight")

# ------------------------------------------------------------------------------------------------ The arena

def bridge(cells, posts, stub, gap=()):
    for x, z in cells:
        s = ALL[x, z]
        if MOAT[0] - 1 <= s.ring <= MOAT[1] + 1 and (x, z) not in gap:
            d.set(x, FIELD, z, "wood" if (x + z) % 5 else "wood_beam[axis=y]")
    for (x, z), (hx, hz) in zip(posts, stub):
        d.box(x, FIELD + 1, z, x, 2, z, "trim")
        d.line(x, 2, z, hx, 2, hz, "trim")
        d.set(x, 3, z, "trim_wall")
        d.box(hx, FIELD + 1, hz, hx, 1, hz, CHAIN)


bridge(rows(54, 57, 56, 63), [(53, 62), (58, 62)], [(53, 59), (58, 59)])
bridge(rows(30, 46, 47, 50), [(35, 46), (35, 51)], [(38, 46), (38, 51)])
bridge(rows(66, 80, 47, 50), [(76, 46), (76, 51)], [(73, 46), (73, 51)], gap=rows(73, 73, 47, 50))       # Drawn back by one block. One can jump
for x, z in rows(54, 57, 34, 36):                         # The northern one is up. Nobody leaves through the throat
    if ALL[x, z].ring == -7:
        d.box(x, FIELD + 1, z, x, 2, z, "wood" if x in (55, 56) else "wood_beam[axis=y]")
for x in (53, 58):
    d.box(x, FIELD + 1, 35, x, 3, 35, "trim"), d.set(x, 4, 35, "trim_wall")
    d.box(x, FIELD + 1, 34, x, 2, 34, CHAIN), d.set(x, 3, 34, "trim")

for x, side in ((48, 1), (63, -1)):                       # Something drips from the corners of the mouth into a gutter that feeds the moat
    z = 30
    under_jaw = min(y for y in range(4, 14) if d.get(x, y, z)) if any(d.get(x, y, z) for y in range(4, 14)) else 9
    for y in (under_jaw, under_jaw + 1):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            d.set(x + dx, y, z + dz, "roof")
    d.set(x, under_jaw, z, "lava")
    d.box(x, FIELD, z, x, under_jaw - 1, z, "lava[level=8]")
    for cz in range(29, 41):
        for cx in (x, x + side):
            s = ALL[cx, cz]
            if s.ring <= 0 and s.ring > MOAT[1] - 0:
                d.set(cx, FIELD, cz, "air") if (cx, cz) != (x, z) else None
                d.set(cx, FIELD - 1, cz, "lava")
        for cx in (x - side, x + side * 2):
            if 0 >= ALL[cx, cz].ring > MOAT[1]:
                d.set(cx, FIELD, cz, "foundation")
    d.box(min(x, x + side), FIELD, 32, max(x, x + side), FIELD, 32, "polished_blackstone")

for x, z in ((40, 62), (71, 62), (36, 36), (75, 36), (48, 53), (63, 44)):         # Stones to hide behind, for a while
    if ALL[x, z].ring > 0 or MOAT[0] <= ALL[x, z].ring <= MOAT[1]:
        continue
    d.box(x, -2, z, x + 1, -1, z + 1, "accent"), d.set(x, 0, z, "trim"), d.set(x + 1, 0, z + 1, stairs("trim", "west")), d.set(x, 1, z, "pointed_dripstone[thickness=tip,vertical_direction=up]")
    d.set(x, -1, z + 1, stairs("trim", "north"))
for x, z in rows(55, 56, 48, 49):                         # The champion's stake
    d.box(x, -2, z, x, 4, z, "trim"), d.set(x, 5, z, "wither_skeleton_skull[rotation=%d]" % rnd.randrange(16))
for x, z, f in ((54, 48, "east"), (57, 49, "west"), (55, 50, "north"), (56, 47, "south")):
    d.set(x, 4, z, stairs("trim", f, top=True)), d.box(x, 0, z, x, 3, z, CHAIN), d.set(x, -2, z, stairs("trim", f))
# The last evening: fighters and beasts sat down to eat on the island. One bowl is much larger than the others
FIRE = (64, 50)
d.set(FIRE[0], -2, FIRE[1], "soul_campfire[lit=true]"), d.set(FIRE[0] + 1, -2, FIRE[1], "campfire[lit=true]")
for x, z, b in ((62, 49, "south"), (62, 51, "north"), (63, 53, "north"), (65, 53, "north"), (67, 51, "west")):
    d.set(x, -2, z, stairs("crimson", opposite(b)))
for x, z in ((61, 50), (64, 52), (67, 50)):
    d.set(x, -2, z, "decorated_pot")
for x, z in rows(63, 66, 45, 48):
    edge = x in (63, 66) or z in (45, 48)
    d.set(x, -2, z, "cauldron" if not edge else "polished_blackstone_wall" if (x in (63, 66)) != (z in (45, 48)) else None)
for x, z in rows(45, 49, 47, 51):                         # Where the largest of them slept: a nest of nets and shields, and beside it a small one
    far = math.hypot(x - 47, z - 49)
    if far > 1.6:
        d.set(x, -2, z, rnd.choice(("bone_block", "crimson_slab", "warped_wart_block", "nether_wart_block")) if x > 45 or z != 49 else None)
d.set(49, -1, 47, "wither_skeleton_skull[rotation=6]"), d.set(50, -2, 52, "crimson_slab"), d.set(51, -2, 52, "crimson_slab")
d.loot(46, -2, 53, "armory", "south")
for b, r in ((3.2, -3), (6.5, -4), (11.5, -4), (14.6, -3), (22.4, -3), (31.6, -3)):          # Racks of weapons that were never quite long enough
    s = at(b, r)
    for i, (dx, dz) in enumerate(((0, 0), (1, 0), (2, 0))):
        if ALL[s.x + dx, s.z].ring <= 0 and ALL[s.x + dx, s.z].ring > -6:
            d.set(s.x + dx, -2, s.z, ("grindstone[face=floor,facing=north]", "crimson_fence", "anvil[facing=east]")[i])
            if i == 1:
                d.set(s.x + dx, -1, s.z, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ Beasts

def scatter(b1, b2, r1, r2, y, blocks, share):
    for s in BOWL:
        if r1 <= s.ring <= r2 and s.within(b1, b2) and rnd.random() < share and d.get(s.x, y, s.z) in (None, "air"):
            d.set(s.x, y, s.z, rnd.choice(blocks))


def lamp(b, r, y, block=LAMP):
    s = at(b, r)
    if block == LAMP and (s.x + s.z) % 2:
        block = "shroomlight"                             # Some are still fed by whatever feeds them
    if d.get(s.x, y, s.z) not in (None, "air"):
        d.set(s.x, y, s.z, block)


for s in BOWL:
    r = s.ring
    if s.within(15, 15.65) and 3 <= r <= 7:               # Magma cubes: a hot plate
        d.set(s.x, FIELD, s.z, "magma_block" if rnd.random() < 0.7 else "netherrack")
    elif s.within(19.65, 21.4) and 2 <= r <= 8:           # Hoglins: a wallow among the mushrooms
        d.set(s.x, FIELD, s.z, "crimson_nylium" if rnd.random() < 0.7 else "netherrack")
    elif s.within(18.6, 19.5) and 2 <= r <= 8:            # The strider, who is afraid of the cold and has everything
        d.set(s.x, FIELD, s.z, "warped_nylium" if r < 6 else "warped_planks")
scatter(19.7, 21.3, 2, 8, -2, ["crimson_fungus", "crimson_roots", "crimson_fungus"], 0.22)
for b in (20.2, 20.9):
    for o in (-1, 0):
        put(b, 7, -2, "cauldron" if o else "composter", o)
put(19.0, 7, -2, "warped_wart_block"), put(19.15, 7, -2, "warped_wart_block"), put(19.0, 6, -2, "warped_slab"), put(19.2, 5, -2, "soul_campfire[lit=true]")
put(18.8, 5, -2, "warped_fungus"), put(18.85, 7, -2, "warped_fungus"), put(19.35, 7, -2, "decorated_pot")
scatter(16.0, 17.2, 2, 7, -2, ["bone_block[axis=x]", "bone_block[axis=z]", "skeleton_skull[rotation=3]", "bone_block"], 0.13)      # The largest pen
for o in (-2, 2):
    s = at(16.6, 6, o)
    d.box(s.x, -2, s.z, s.x, under(s.ring) - 1, s.z, CHAIN)
put(16.6, 4, -2, "heavy_core"), put(16.6, 3, -2, "skeleton_skull[rotation=12]")
for b in (15.3, 16.6, 19.05, 20.5):
    s = at(b, 7)
    d.set(s.x, under(s.ring), s.z, "shroomlight" if b != 16.6 else "crying_obsidian")
for b in (15.6, 17.0, 19.0, 20.4):
    lamp(b, 10, 2)
    put(b, 11, -2, "barrel[facing=up]"), put(b + 0.2, 11, -2, "cauldron")

# ------------------------------------------------------------------------------------------------ Fighters

for i, b in enumerate((0.95, 1.85, 2.7)):                 # The beginner, the old hand, and the champion with the cat flap
    lamp(b, 6, 3 if i < 2 else 3, LAMP if i < 2 else "shroomlight")
    side = -1.6 if i != 1 else 1.4
    for r in (5, 6):
        put(b, r, -2, ("blackstone_slab", "polished_blackstone_slab", "gold_block")[i], side)
    put(b, 7, -2, "cauldron", -side * 0.8)
    if i:
        put(b, 3, -2, "crimson_fence"), put(b, 3, -1, "crimson_pressure_plate")
    if i == 2:
        put(b, 4, -2, "red_carpet"), put(b, 5, -2, "red_carpet"), put(b, 6, -2, "red_carpet"), put(b, 2, -2, "skeleton_skull[rotation=0]", -1)
        s = at(b, 5, 1.6)
        d.loot(s.x, -2, s.z, "treasure", "west")
for b, block in ((0.75, "chiseled_bookshelf[facing=west]"), (1.2, "target"), (2.05, "decorated_pot"), (2.9, "decorated_pot")):
    put(b, 11, -2, block)
for r in range(2, 8):                                     # Armoury
    put(35.3, r, -2, ("smithing_table", "crimson_fence", "grindstone[face=floor,facing=north]", "crimson_fence", "anvil[facing=east]", "crimson_fence")[r - 2])
    if r % 2:
        put(35.3, r, -1, "lightning_rod[facing=up]")
    put(34.25, r, -2, ("barrel[facing=up]", "crimson_shelf[facing=south]", "chiseled_bookshelf[facing=south]")[r % 3])
put(34.75, 3, -2, "blast_furnace[facing=east,lit=true]"), put(34.7, 5, -2, "lava_cauldron")
s = at(34.3, 8)
d.loot(s.x, -2, s.z, "armory", "south")
lamp(34.8, 6, 3), lamp(33.5, 6, 3, "sea_lantern")
for b in (33.1, 33.75):                                   # Sick room: two slabs, one curtain, and a sewing table
    for r in (3, 4, 6, 7):
        put(b, r, -2, "smooth_quartz_slab" if r in (3, 6) else "quartz_block")
put(33.4, 2, -2, "loom[facing=east]"), put(33.4, 3, -2, "brewing_stand")
s = at(33.1, 8)
d.loot(s.x, -2, s.z, "medical", "south")
for b in (0.9, 2.0, 34.8, 33.6):
    lamp(b, 10, 2)

# ------------------------------------------------------------------------------------------------ Rooms on the street

def line(b1, b2, r, y, block, step=1.0):
    """Blocks along the ring. `block` may depend on the number and the spot."""
    seen = []
    n = int(((b2 - b1) % 36) * at((b1 + b2) / 2, r).wide * 2)
    for i in range(n + 1):
        s = at(b1 + ((b2 - b1) % 36) * i / max(1, n), r)
        if s not in seen and s.ring == r:
            seen.append(s)
    for i, s in enumerate(seen):
        made = block(i, s) if callable(block) else block
        if made:
            d.set(s.x, y, s.z, made)
    return seen


# The betting office. All windows but one are shut; the odds are on the wall
def counter(i, s):
    return "gilded_blackstone" if i % 4 == 0 else "polished_blackstone"


line(10.75, 11.95, 15, 1, counter), line(10.75, 11.95, 15, 2, lambda i, s: "gilded_blackstone" if i % 4 == 0 else "iron_bars" if i % 4 != 2 else None)
line(10.75, 11.95, 15, 3, lambda i, s: "iron_bars" if i % 4 else "gilded_blackstone")
line(10.7, 11.9, 13, 1, lambda i, s: ("barrel[facing=up]", None, "crimson_planks", "lectern[facing=%s]" % s.away)[i % 4])
odds = line(10.6, 12.0, 12, 2, None)
for j, text in enumerate(("rrwrrrrr........", "rrrrwrrr........")):    # What is on the board here has already happened
    for i, s in enumerate(odds[:9]):
        d.set(s.x, 3 - j, s.z, {"r": "red_concrete", "w": "white_concrete", ".": "black_concrete"}[(text + "." * 20)[i]])
for i, b in enumerate((12.5, 12.9, 13.3)):
    put(b, 16, 1, "crimson_fence"), put(b, 16, 2, "crimson_pressure_plate"), put(b, 17, 1, lambda s: stairs("crimson", s.out))
scatter(11, 13.5, 16, 17, 1, ["light_gray_carpet"], 0.12)
for b in (11.1, 12.1, 13.1):
    lamp(b, 16, 5)
# Upstairs: the counting room and the safe
line(10.6, 11.7, 13, 6, lambda i, s: ("gold_block", "barrel[facing=up]", "raw_gold_block", None)[i % 4])
line(10.6, 11.4, 13, 7, lambda i, s: "gold_block" if i % 4 == 0 else None)
wall_off(11.8, 13, 17, 6, 9, "iron_block")
for r in (15, 16):
    s = at(11.8, r)
for s in BOWL:
    if 15 <= s.ring <= 16 and abs(s.near(11.8)) < 0.9:
        d.clear(s.x, 6, s.z, s.x, 8, s.z)
s = at(10.65, 15)
d.loot(s.x, 6, s.z, "treasure", s.out), d.loot(*(lambda t: (t.x, 6, t.z))(at(10.65, 17)), "treasure", "east")
for b in (12.3, 12.8, 13.3):
    put(b, 16, 6, "polished_blackstone_slab[type=top]"), put(b, 17, 6, lambda s: stairs("crimson", s.out)), put(b, 16, 7, "candle[candles=3,lit=true]" if b == 12.8 else "bell[attachment=floor]" if b < 12.5 else "decorated_pot")
for b in (11.2, 12.7):
    lamp(b, 15, 10)

# Kitchen with its hatches, and the critics above it
line(4.35, 5.6, 13, 1, lambda i, s: ("smoker[facing=%s,lit=false]" % s.out, "furnace[facing=%s]" % s.out, "cauldron", "polished_deepslate")[i % 4])
line(4.3, 5.6, 16, 1, "polished_deepslate"), line(4.5, 5.6, 16, 2, lambda i, s: "decorated_pot" if i % 5 == 1 else None)
for b in (5.2, 5.6):
    doorway(b, 18, 18, 1, 2, 1.1)
for b in (6.1, 6.55, 7.0):
    put(b, 16, 1, "crimson_fence"), put(b, 16, 2, "crimson_pressure_plate"), put(b, 17, 1, lambda s: stairs("crimson", s.out)), put(b, 15, 1, lambda s: stairs("crimson", s.away))
s = at(4.35, 15)
d.loot(s.x, 1, s.z, "kitchen", "west")
for b in (4.8, 5.8, 6.9):
    lamp(b, 15, 5)
for i, b in enumerate((4.5, 4.95, 5.4)):                  # Four critics, one coffee machine
    put(b, 16, 6, "crimson_planks"), put(b, 17, 6, lambda s: stairs("crimson", s.out)), put(b, 16, 7, ("lectern[facing=north]", "candle[lit=true]", "decorated_pot")[i])
    put(b, 13, 6, "bookshelf"), put(b, 13, 7, "bookshelf" if i else None)
for b in (6.4, 6.9):
    put(b, 16, 6, "crimson_planks"), put(b, 17, 6, lambda s: stairs("crimson", s.out))
put(7.25, 16, 6, "brewing_stand"), put(7.25, 17, 6, "cauldron")
s = at(4.3, 15)
d.loot(s.x, 6, s.z, "books", "west")
for b in (4.8, 6.4):
    lamp(b, 15, 10)

for b in (0.95, 1.5, 2.05, 2.55):                         # Mess: long benches, and the high table of those who have won twice
    for r in (14, 15):
        put(b, r, 1, "crimson_slab[type=top]")
        put(b, r, 1, lambda s: stairs("crimson", s.turn), 1.2) if b < 2.5 else None
    put(b, 14, 2, "decorated_pot" if b < 2 else "gold_block")
for b in (1.2, 2.2):
    lamp(b, 15, 6)
line(0.75, 2.6, 13, 1, lambda i, s: ("barrel[facing=up]", None, None, "cauldron", None)[i % 5])

for b in (34.0, 34.5, 35.0):                              # Training: dummies that hang from chains, and a very large footprint
    s = at(b, 14)
    d.box(s.x, 4, s.z, s.x, 8, s.z, CHAIN), d.set(s.x, 3, s.z, "target"), d.set(s.x, 2, s.z, "crimson_planks")
    lamp(b, 16, 9)
put(35.25, 16, 1, "heavy_core"), put(35.25, 15, 1, "heavy_core"), put(33.95, 16, 1, "target"), put(33.95, 16, 2, "target")
s = at(35.3, 13)
d.loot(s.x, 1, s.z, "armory", "south")

for b1, b2 in ((32.3, 33.25), (20.8, 21.7)):              # Latrines: three doors, sizes small, large and unreasonable
    line(b1, b2, 13, 1, lambda i, s: "cauldron" if i % 2 else "quartz_block")
    line(b1, b2, 14, 1, lambda i, s: None if i % 2 else "warped_planks"), line(b1, b2, 14, 2, lambda i, s: None if i % 2 else "warped_planks")
    lamp((b1 + b2) / 2, 16, 5)
    put(b1 + 0.02, 17, 1, "cauldron")

line(15.35, 17.25, 13, 1, lambda i, s: ("barrel[facing=up]", "nether_wart_block", "barrel[facing=up]", "crimson_planks", None)[i % 5])          # Fodder: hooks, scales, and a hatch to the pens
line(15.35, 17.25, 13, 2, lambda i, s: ("nether_wart_block", None, None)[i % 3])
for b in (15.8, 16.3, 16.8):
    s = at(b, 15)
    d.box(s.x, 4, s.z, s.x, 5, s.z, CHAIN), d.set(s.x, 3, s.z, "bone_block" if b != 16.3 else "lodestone")
put(15.5, 16, 1, "stonecutter[facing=south]"), put(17.2, 16, 1, "composter")
s = at(15.35, 15)
d.loot(s.x, 1, s.z, "warehouse", "west")
lamp(15.7, 16, 6), lamp(16.9, 16, 6)

for b, block in ((18.75, "crimson_planks"), (19.0, "crimson_planks"), (20.2, "warped_wart_block")):          # Keepers: a desk, a rack of very long poles, one good chair
    put(b, 14, 1, block)
put(18.75, 14, 2, "bell[attachment=floor]"), put(18.9, 13, 1, "crimson_stairs[facing=west]"), put(19.0, 14, 2, "candle[lit=true]")
line(19.3, 20.2, 13, 1, lambda i, s: "crimson_fence" if i % 2 else "barrel[facing=up]"), line(19.3, 20.2, 13, 2, lambda i, s: "lightning_rod[facing=up]" if i % 2 else None)
s = at(20.3, 16)
d.loot(s.x, 1, s.z, "tools", "south")
lamp(19.5, 16, 5)

for b in (23.4, 23.8, 24.2, 24.6, 25.0):                  # The guard: cages to sleep in, a table for cards
    s = at(b, 13)
    d.box(s.x, 1, s.z, s.x, 3, s.z, "iron_bars"), put(b + 0.18, 13, 1, "blackstone_slab"), put(b + 0.18, 13, 3, "iron_bars")
put(24.6, 16, 1, "crimson_fence"), put(24.6, 16, 2, "crimson_pressure_plate"), put(24.45, 16, 1, lambda s: stairs("crimson", s.out)), put(24.78, 16, 1, lambda s: stairs("crimson", s.out))
s = at(23.35, 16)
d.loot(s.x, 1, s.z, "armory", "east")
lamp(24.2, 15, 6)
line(29.0, 30.7, 13, 1, lambda i, s: ("smoker[facing=%s,lit=false]" % s.out, "polished_blackstone", "cauldron", "lava_cauldron", "polished_blackstone", "barrel[facing=up]")[i % 6])          # The overlord's kitchen: one cake
line(29.4, 30.3, 15, 1, "polished_blackstone_slab[type=top]")
put(29.6, 15, 2, "cake"), put(30.1, 15, 2, "decorated_pot")
s = at(30.65, 16)
d.loot(s.x, 1, s.z, "kitchen", "west")
lamp(29.8, 16, 6)

# ------------------------------------------------------------------------------------------------ Stalls on the upper passage and life in the arcade

def stall(b, cloth, goods, top):
    """A counter in front of the back wall, with an awning on two posts."""
    for s in BOWL:
        o = s.near(b)
        if s.ring in (17, 18, 19) and abs(o) < 2.6:
            if s.ring == 19:
                d.set(s.x, 13, s.z, slab(cloth))
                if abs(o) < 1.7:
                    d.set(s.x, 11, s.z, "wood")
                    if rnd.random() < 0.5:
                        d.set(s.x, 12, s.z, rnd.choice(top))
                elif d.get(s.x, 11, s.z) is None:
                    d.box(s.x, 11, s.z, s.x, 12, s.z, "wood_fence")
            elif s.ring == 17 and abs(o) < 1.8:
                d.set(s.x, 11, s.z, rnd.choice(goods))


stall(8.5, "crimson", ["smoker[facing=south,lit=false]", "barrel[facing=up]"], ["decorated_pot", "candle[candles=2,lit=true]"])                                 # Things on sticks
stall(9.5, "warped", ["brewing_stand", "barrel[facing=up]", "cauldron"], ["brewing_stand", "decorated_pot"])                                                    # Drinks
stall(3.0, "crimson", ["barrel[facing=up]", "chiseled_bookshelf[facing=east]"], ["skeleton_skull[rotation=4]", "wither_skeleton_skull[rotation=4]", "decorated_pot"])         # Souvenirs
stall(15.4, "warped", ["barrel[facing=up]", "nether_wart_block"], ["crimson_fungus", "warped_fungus"])                              # Sweets
stall(16.7, "crimson", ["barrel[facing=up]", "furnace[facing=west]"], ["candle[candles=4,lit=true]", "cake"])
stall(1.2, "warped", ["cauldron", "brewing_stand"], ["decorated_pot"])
stall(34.4, "crimson", ["barrel[facing=up]", "smithing_table"], ["skeleton_skull[rotation=2]", "decorated_pot"])                                                 # Left weapons
stall(19.6, "warped", ["smoker[facing=west,lit=false]", "barrel[facing=up]"], ["decorated_pot", "cake"])
s = at(3.0, 17, 2.2)
d.loot(s.x, 11, s.z, "shop", "east")
s = at(16.7, 17, 2.2)
d.loot(s.x, 11, s.z, "shop", "west")
for b in range(36):
    if b in (25, 26, 27, 28, 29):
        continue
    s = at(b + 0.5, 21)
    if b % 2 and d.get(s.x, 10, s.z):
        roof = min(y for y in range(12, 24) if d.get(s.x, y, s.z))
        d.box(s.x, 15, s.z, s.x, roof - 1, s.z, CHAIN)
        d.set(s.x, 14, s.z, "soul_lantern[hanging=true]")
    if b % 3 == 0:
        put(b + 0.1, 23, 11, lambda s: stairs("wood", s.out)), put(b - 0.1, 23, 11, lambda s: stairs("wood", s.out))
for b in (2, 14, 16, 22, 34, 1, 32):                      # Benches and bins under the arches
    s = at(b, 19, 2.2)
    if d.get(s.x, 1, s.z) in (None, "air") and d.get(s.x, 0, s.z) != "air":
        d.set(s.x, 1, s.z, "composter")

# ------------------------------------------------------------------------------------------------ The corners of the plot

def hand(x, z):
    """Four talons out of the ground, holding a bowl of fire."""
    fingers = [curve([(x + 2.4 * a, 0, z + 2.4 * c), (x + 3.4 * a, 3, z + 3.4 * c), (x + 2.9 * a, 5.5, z + 2.9 * c), (x + 1.6 * a, 7.6, z + 1.6 * c)], [1.0, 0.9, 0.7, 0.2])
               for a, c in ((0.8, 0.8), (-0.8, 0.8), (0.8, -0.8), (-0.8, -0.8))]
    sculpt(x - 7, z - 7, 14, 1, 9, [(union(*fingers), "trim")])
    for px, pz in rows(x - 2, x + 1, z - 2, z + 1):
        for qx in (px, 111 - px):
            d.box(qx, 1, pz, qx, 3, pz, "foundation")
            inner = px in (x - 1, x) and pz in (z - 1, z)
            d.set(qx, 3, pz, "netherrack" if inner else "trim")
            d.set(qx, 4, pz, "fire" if inner else slab("trim"))


hand(8, 104)

# South-west: the queue. It was laid out for thousands, and one window is open
for z in (100, 103, 106, 109):
    for x in range(17, 38):
        if (x < 35 if z % 2 else x > 19):
            d.set(x, 1, z, "trim_wall" if x % 4 == 1 else CHAIN.replace("axis=y", "axis=x"))

# South-east: be a champion for a day. The hole is for the face
PHOTO = ["...yyy...",
         "...y.y...",
         "...yyy...",
         "ggpppppgg",
         "p.ppppp.p",
         "pppprpppp",
         "...rrr...",
         "...p.p...",
         "...g.g..."]
COLOURS = {"y": "gold_block", "g": "polished_blackstone", "p": "pink_terracotta", "r": "red_terracotta"}
for j, text in enumerate(PHOTO):
    for i, c in enumerate(text):
        if c != ".":
            d.set(86 + i, 9 - j, 102, COLOURS[c])
        elif (i, j) != (4, 1):
            d.set(86 + i, 9 - j, 102, "black_terracotta")
d.box(85, 1, 102, 85, 10, 102, "wood_beam[axis=y]"), d.box(95, 1, 102, 95, 10, 102, "wood_beam[axis=y]"), d.box(85, 10, 102, 95, 10, 102, "wood_beam[axis=x]")
d.box(88, 1, 101, 92, 5, 101, "wood"), d.box(87, 1, 100, 87, 1, 101, "wood")
d.clear(90, 7, 101, 90, 8, 101), d.set(90, 6, 101, "wood")
for i in range(5):                                        # Steps up behind it
    d.box(93 + 0, 1, 101, 93, 5, 101, "wood") if i == 0 else None
    d.set(94 + i, 5 - i, 101, stairs("wood", "west")), d.box(94 + i, 1, 101, 94 + i, 4 - i, 101, "wood") if i < 4 else None
d.clear(93, 6, 101, 93, 9, 101)

# ---- The parade tunnel: ribs, and light from between them
for z in range(73, 92, 3):
    r = ALL[55, z].ring
    top = 9 if r > 12 else tier(r) - 2
    base = 0 if r > 14 else FIELD
    for x in (52, 59):
        d.box(x, base + 1, z, x, top, z, "trim")
        d.set(x + (1 if x == 52 else -1), top, z, stairs("trim", "west" if x == 52 else "east", top=True))
    if z % 2:
        for x in (55, 56):
            d.set(x, top + 1, z, "shroomlight")
    elif r > 14:
        for x in (52, 59):
            d.set(x, 4, z, "shroomlight")

# ---- South-west: tickets are sold out of a skull; behind it sits one chair
sculpt(14, 84, 20, 1, 10, [(minus(union(egg((24, 5.2, 94), (4.6, 4.0, 4.6)), egg((24, 2.6, 97), (3.0, 2.4, 3.0))),
                                  ball((22.0, 5.8, 98.2), 1.7), ball((26.0, 5.8, 98.2), 1.7), egg((24, 3.9, 100), (0.7, 0.9, 1.2)),
                                  egg((24, 3.6, 93.6), (3.4, 2.9, 3.4))), BONE)], both=False)
d.box(21, 0, 91, 26, 0, 97, "crimson_planks")
d.box(23, 1, 95, 24, 1, 95, "crimson_planks"), d.box(22, 1, 97, 25, 4, 99, lambda x, y, z: "air" if y == 2 else None)
d.box(23, 2, 96, 24, 2, 99, "air")
d.box(23, 1, 88, 24, 2, 92, "air"), d.box(23, 1, 93, 23, 1, 93, stairs("crimson", "north"))
d.box(21, 1, 92, 22, 2, 92, None), d.set(21, 1, 94, "barrel[facing=up]"), d.set(26, 1, 94, "lectern[facing=north]"), d.set(24, 6, 94, "soul_lantern[hanging=true]")
d.set(22, 5, 97, "shroomlight"), d.set(25, 5, 97, "shroomlight")
d.loot(26, 1, 93, "shop", "west")

# ---- South-east: soup of the day, since the first day
d.cylinder(87.5, 1, 93.5, 3.6, 1, "foundation"), d.cylinder(87.5, 2, 93.5, 4.3, 4, "polished_blackstone", hollow=True), d.cylinder(87.5, 1, 93.5, 3.4, 2, "polished_blackstone")
d.cylinder(87.5, 5, 93.5, 4.6, 5, slab("polished_blackstone_brick"), inner=3.2)
d.cylinder(87.5, 3, 93.5, 3.2, 3, "blackstone"), d.cylinder(87.5, 4, 93.5, 3.2, 4, "lava")
d.box(87, 5, 92, 87, 5, 92, "bone_block[axis=y]"), d.set(87, 4, 92, "bone_block[axis=y]"), d.box(87, 6, 92, 87, 8, 92, "bone_block[axis=y]"), d.set(87, 9, 92, "bone_block[axis=y]")       # The ladle
for x in (83, 85, 90, 92):
    d.set(x, 1, 99 if x in (85, 90) else 98, "crimson_fence"), d.set(x, 2, 99 if x in (85, 90) else 98, "crimson_pressure_plate")

# ---- North-west: a cage on wheels for the next delivery, already open. North-east: those who lost, by height
d.box(2, 2, 3, 12, 2, 8, "wood"), d.box(2, 7, 3, 12, 7, 8, "wood")
for x in range(2, 13, 2):
    for z in (3, 8):
        d.box(x, 3, z, x, 6, z, BASALT)
for z in (3, 8):
    d.box(2, 3, z, 2, 6, z, BASALT)
d.box(2, 3, 5, 2, 6, 5, BASALT)
for x in (4, 10):
    for z in (2, 9):                                      # Wheels
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            d.set(x + dx, 2 + dy, z, "wood_beam[axis=z]" if not (dx or dy) else "trim")
d.box(13, 1, 5, 14, 1, 6, stairs("wood", "west")), d.box(13, 1, 5, 13, 1, 6, "wood"), d.set(13, 2, 5, slab("wood")), d.set(13, 2, 6, slab("wood"))
d.set(4, 3, 5, "bone_block[axis=x]"), d.set(5, 3, 6, "cauldron"), d.box(7, 5, 5, 7, 6, 5, CHAIN), d.set(7, 8, 5, "trim_wall"), d.set(7, 9, 5, "soul_lantern")
for x, z in ((3, 12), (4, 12), (3, 13)):
    d.set(x, 1, z, "barrel[facing=up]")
d.set(3, 2, 12, "barrel[facing=up]")
d.box(95, 0, 1, 110, 0, 13, lambda x, y, z: "soul_soil" if ALL[x, z].ring > 29 and (x + z) % 9 else None)
for i, x in enumerate(range(96, 110, 3)):
    for j, z in enumerate((3, 7, 11)):
        if ALL[x, z].ring < 30 or (i, j) == (2, 1):
            continue
        high = 1 + (i * 2 + j * 3) % 4
        d.box(x, 1, z, x, high, z, "trim" if (i + j) % 2 else "accent")
        d.set(x, high + 1, z, ("skeleton_skull[rotation=0]", "trim_wall", stairs("trim", "north"), "wither_skeleton_skull[rotation=0]")[(i + j) % 4])
        if (i + j) % 3 == 0:
            d.set(x, 1, z + 1, "candle[candles=3,lit=true]")
d.set(102, 1, 7, "heavy_core")

# No raw earth in the walls of what was dug
for (x, y, z), block in list(d.blocks.items()):
    if y <= 0 and block in ("air", "lava") or y < 0 and "lava" in block:
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            if d.get(x + dx, y + dy, z + dz) is None:
                d.set(x + dx, y + dy, z + dz, "foundation")

d.save()
