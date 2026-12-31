import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
import numpy as np
from kit import Design, stairs, slab, log
from sculpt import ball, blend, both, carve, curve, egg, half_space, limb, minus, path, union

# The grove of the sea god, where trees of wonderful height grew and bulls went free. What grows there now is coral, and it has grown as high as
# the trees did. Two springs water it, a cold one and a warm one: they rise together in the north, run apart around the garden on a round
# aqueduct, fall into two pools, and wind back to each other under the pavilion in the middle.
S = 35
C = 17
d = Design("grove", "The grove", type="outer", size=S, world="deep")
R = d.random
GLOW, RIM = "sea_lantern", "pearlescent_froglight[axis=y]"
COLD, WARM = ("light_blue_stained_glass", GLOW), ("orange_stained_glass", "ochre_froglight[axis=y]")
CORAL = {"tube", "brain", "bubble", "fire", "horn"}


def disc(r, inner=-1.0, x=C, z=C):
    return [(a, b) for a in range(S) for b in range(S) if inner < math.hypot(a - x, b - z) <= r]


def polar(bearing, r, x=C, z=C):
    a = math.radians(bearing)
    return x + r * math.sin(a), z - r * math.cos(a)


def bearing(x, z):
    return math.degrees(math.atan2(x - C, C - z)) % 360


def bend(points, steps=14):
    """Points along a smooth line through these."""
    pts = [np.array(p, float) for p in points]
    pts = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    out = []
    for p0, p1, p2, p3 in zip(pts, pts[1:], pts[2:], pts[3:]):
        for s in range(steps + 1):
            t = s / steps
            out.append(tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return out


def along(points, wide):
    line = bend(points)
    return [(x, z) for x in range(S) for z in range(S) if min(math.hypot(x - a, z - b) for a, b in line) <= wide]


GRID = np.meshgrid(np.arange(S) + .5, np.arange(1, 42) + .5, np.arange(S) + .5, indexing="ij")


def grow(shape, kind, over=False):
    """Fills a shape with whole blocks of living coral."""
    inside = shape(*GRID) <= 0
    for x, y, z in zip(*np.nonzero(inside)):
        at = (int(x), int(y) + 1, int(z))
        if over or at not in d.blocks:
            d.blocks[at] = kind + "_coral_block"


# ---- The ground: sand, winding paths, and the two streams
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "paving" if r > 18.2 and R.random() < .35 else "grass")
PATHS = [[(17, 34), (17, 32), (11, 30.5), (9.5, 26.5), (13, 22.5), (17, 21)], [(17, 32), (23, 30.5), (24.5, 27), (21, 22.5), (17, 21)], [(17, 22), (17, 17), (15, 12), (18.5, 8), (17, 3)],
         [(9.5, 27), (4, 28), (2, 32)], [(12, 17), (6, 15), (0, 17)], [(21, 14), (27, 14), (30, 11), (34, 12)], [(24, 28), (30, 29), (34, 32)]]
for each in PATHS:
    for x, z in along(each, 1.35):
        d.set(x, 0, z, "paving_2" if R.random() < .8 else "paving")


def stream(points, kind, wide=1.0):
    glass, light = kind
    for x, z in along(points, wide + .8):
        d.set(x, 0, z, "trim")
    for i, (x, z) in enumerate(along(points, wide)):
        d.set(x, 0, z, glass)
        d.set(x, -1, z, light if (x + z) % 2 == 0 else "wall")


WEST, EAST = polar(248, 14.5), polar(104, 14.5)
stream([WEST, (7, 20.5), (10.5, 18), (13.5, 19), (16, 17)], COLD)
stream([EAST, (27.5, 18.5), (24.5, 16), (21, 18), (18, 17)], WARM)
for (px, pz), (glass, light) in ((WEST, COLD), (EAST, WARM)):
    for x, z in disc(3.6, x=px, z=pz):
        far = math.hypot(x - px, z - pz)
        if far > 2.6:
            d.set(x, 1, z, slab("trim"))
            d.set(x, 0, z, "trim")
        else:
            d.set(x, 0, z, glass)
            d.set(x, -1, z, light)

# ---- The aqueduct: a trough on legs that flare at both ends, too thin for what they carry
HIGH = 9
for x, z in disc(16.1, 12.9):
    way, r = (bearing(x, z) + 180) % 360 - 180, math.hypot(x - C, z - C)
    if not -112 < way < 104:
        continue
    glass, light = COLD if way < 0 else WARM
    if r <= 15.3 and r > 13.7:
        d.set(x, HIGH, z, glass)
        d.set(x, HIGH - 1, z, light if (x + z) % 2 == 0 else "wall")
    else:
        d.set(x, HIGH, z, "wall")
        d.set(x, HIGH - 1, z, slab("trim", top=True))
        d.set(x, HIGH + 1, z, slab("trim"))
for way in (-100, -72, -44, -16, 16, 44, 72, 94):
    px, pz = polar(way, 14.5)
    for y, r in ((1, 1.6), (2, 1.1), (3, .75), (4, .75), (5, .75), (6, 1.1), (7, 1.6)):
        for x, z in disc(r, x=px, z=pz):
            d.set(x, y, z, "wall" if y not in (1, 7) else "trim")
# Where each arm ends, its water falls, or would
for (px, pz), (glass, light) in ((WEST, COLD), (EAST, WARM)):
    for x, z in disc(1.0, x=px, z=pz):
        for y in range(1, HIGH + 1):
            d.set(x, y, z, light if y % 3 == 0 and math.hypot(x - px, z - pz) < .7 else glass)
# The springs: two basins under one shell
for (sx, kind) in ((-1, COLD), (1, WARM)):
    for x, z in disc(2.4, x=C + sx * 2.5, z=2.5):
        far = math.hypot(x - C - sx * 2.5, z - 2.5)
        d.set(x, HIGH, z, kind[0] if far < 1.6 else "wall")
        d.set(x, HIGH - 1, z, kind[1] if far < 1.6 else "wall")
        if far >= 1.6:
            d.set(x, HIGH + 1, z, "trim")

# ---- The pavilion: a shell on six crystals, over the place where the waters meet
PX, PZ = 17, 17
for x, z in disc(5.6, x=PX, z=PZ):
    far = math.hypot(x - PX, z - PZ)
    if far > 4.6 and d.get(x, 0, z) in ("grass", "paving_2", "paving"):
        d.set(x, 0, z, "trim")
    elif far <= 2.6:
        d.set(x, 0, z, "trim" if far > 1.7 else COLD[0] if x < PX or x == PX and z < PZ else WARM[0])
        d.set(x, -1, z, COLD[1] if x < PX or x == PX and z < PZ else WARM[1])
    elif d.get(x, 0, z) in ("grass", "paving"):
        d.set(x, 0, z, "floor")
for k in range(6):
    x, z = (round(v) for v in polar(30 + 60 * k, 4.7, PX, PZ))
    d.set(x, 1, z, "roof")
    d.box(x, 2, z, x, 5, z, "white_stained_glass")
    d.set(x, 3 + k % 2, z, GLOW)
    d.set(x, 6, z, "roof")
for y, r, inner in ((7, 6.3, 4.3), (8, 5.4, 3.4), (9, 4.5, 2.3), (10, 3.2, 1.4)):
    for x, z in disc(r, inner, PX, PZ):
        petal = math.cos(math.radians(bearing(x, z) * 6))
        far = math.hypot(x - PX, z - PZ)
        if far <= r - (.0 if petal < .2 else 1.0 if y == 7 else .5):
            d.set(x, y, z, "roof" if petal > .75 else "wall")

# ---- The trees
BRAIN, FIRE, HORN, TUBE, BUBBLE = (24, 10), (8, 10), (7, 26), (27, 26), (14, 5)
x, z = (v + .5 for v in BRAIN)
trunk = union(limb((x, 0, z), (x, 26, z), 3.6, 3.4), *(limb((x, 4.5, z), (x + 5.5 * math.sin(a), .4, z + 5.5 * math.cos(a)), 1.6, .7) for a in np.arange(5) * math.tau / 5 + .5))
boughs = union(*(curve([(x, 13 + k * 1.5, z), (x + 4 * math.sin(a), 17 + k * 1.5, z + 4 * math.cos(a)), (x + 6.3 * math.sin(a), 21 + k, z + 6.3 * math.cos(a))], [1.3, 1.0, .8]) for k, a in enumerate((.3, 2.5, 4.4))))
crown = union(egg((x, 28.5, z), (6.2, 5.2, 6.2)), *(egg((x + r * math.sin(a), y, z + r * math.cos(a)), (3.6, 2.6, 3.6)) for a, r, y in
                                                 ((.3, 5.6, 24), (1.4, 5.2, 27.5), (2.5, 5.6, 25), (3.5, 5.0, 29), (4.4, 5.8, 25.5), (5.5, 5.2, 28))), ball((x + 1, 33, z - 1), 2.6))
grow(union(trunk, boughs, crown), "brain")

x, z = (v + .5 for v in FIRE)
stem = curve([(x + 1, 0, z), (x - 1.5, 8, z - 1), (x + .5, 17, z + .5), (x - .5, 28, z - .5)], [2.0, 1.4, 1.2, .9])
arms = union(curve([(x - 1, 9, z - 1), (x + 3, 13, z + 3), (x + 4, 15.5, z + 4)], [1.0, .8, .7]), curve([(x, 13, z), (x - 3, 17.5, z + 2), (x - 3.5, 20, z + 2.5)], [.9, .8, .7]))
tables = union(egg((x - .5, 28.6, z - .5), (7.2, 1.2, 7.2)), egg((x + 4.5, 16.2, z + 4.5), (4.7, 1.0, 4.7)), egg((x - 3.4, 21, z + 2.5), (4.4, 1.0, 4.4)), egg((x + 2, 23.5, z - 3.5), (4.2, 1.0, 4.2)))
grow(union(stem, arms, tables), "fire")


# A ring of stone around every trunk, from the days when somebody weeded here
for (a, b), r in ((BRAIN, 7.2), (FIRE, 4.4), (HORN, 4.4), (TUBE, 4.4), (BUBBLE, 3.6)):
    for x, z in disc(r, r - 1, a, b):
        if (x, 1, z) not in d.blocks and d.get(x, 0, z) in ('grass', 'paving'):
            d.set(x, 0, z, 'trim')
            d.set(x, 1, z, slab('trim'))


def antler(at, way, up, length, thick, depth, out):
    """Branches that fork and fork again."""
    a = np.array(at, float)
    b = a + length * np.array((math.cos(up) * math.sin(way), math.sin(up), math.cos(up) * math.cos(way)))
    out.append(limb(a, b, thick, thick * .8))
    if depth:
        for turned in (-.75, .75):
            antler(b, way + turned + R.uniform(-.25, .25), min(1.45, up + R.uniform(-.1, .28)), length * R.uniform(.66, .8), thick * .8, depth - 1, out)


horns = []
x, z = (v + .5 for v in HORN)
for k in range(4):
    antler((x, 5, z), k * math.tau / 4 + .5, 1.05, 7.5, .95, 2, horns)
grow(union(curve([(x, 0, z), (x + .4, 3, z), (x, 6, z)], [2.2, 1.5, 1.5]), *horns), "horn")

x, z = (v + .5 for v in TUBE)
weeping = [curve([(x, 0, z), (x + .6, 8, z - .4), (x, 19, z)], [2.0, 1.4, 1.1])]
for k in range(9):
    a, r, low = k * math.tau / 9, 4.4 + (k % 3) * .9, (7, 11, 9)[k % 3]
    weeping.append(curve([(x, 17 + k % 2, z), (x + .55 * r * math.sin(a), 22.5 - k % 3, z + .55 * r * math.cos(a)), (x + r * math.sin(a), 17.5, z + r * math.cos(a)), (x + 1.02 * r * math.sin(a), low, z + 1.02 * r * math.cos(a))], [.9, .8, .7, .62]))
grow(union(*weeping), "tube")

x, z = (v + .5 for v in BUBBLE)
grow(union(curve([(x, 0, z), (x + 1, 6, z + .5), (x, 13, z)], [1.4, .9, .8]), ball((x, 14.5, z), 2.6), ball((x + 3, 11.5, z + 1), 2.0), ball((x - 2.4, 11, z - 1), 1.7), limb((x + .7, 7, z), (x + 3, 11, z + 1), .7),
           limb((x + .7, 6, z), (x - 2.4, 11, z - 1), .7), ball((x + .5, 17.5, z + .5), 1.3)), "bubble")

# A twig that rounding has cut off
d.clear(1, 19, 31, 1, 19, 31)

# ---- The largest tree is hollow. Between two roots at the back a gap leads into the trunk, and the trunk leads up into the crown
BX, BZ = BRAIN
for y in range(1, 25):
    for x, z in disc(2.3, x=BX, z=BZ):
        d.clear(x, y, z, x, y, z)
for x, z in disc(2.3, x=BX, z=BZ):
    d.set(x, 0, z, RIM if (x, z) == BRAIN else "floor")
for y in range(24, 32):
    for x, z in disc(4.4 * math.sqrt(max(0, 1 - ((y - 26) / 5.3) ** 2)), x=BX, z=BZ):
        far = math.hypot(x - BX, z - BZ)
        d.clear(x, y, z, x, y, z)
        if y == 24 and far > 2.3:
            d.set(x, y, z, "trim" if far < 3.3 else "floor")
gx, gz = polar(35, 1, 0, 0)
for y in (1, 2, 3):
    for k in range(4, 15):
        px, pz = BX + gx * k / 2, BZ + gz * k / 2
        d.clear(math.floor(px), y, math.floor(pz), math.floor(px) + 1, y, math.floor(pz) + 1)
for y in (6, 13, 20):  # a glow in the bark, for the climb
    x, z = (round(v) for v in polar(y * 50, 2.8, BX, BZ))
    d.set(x, y, z, "ochre_froglight[axis=y]")
for k, thing in enumerate(("roof", "amethyst_block", "roof", None, "roof", "amethyst_block")):
    x, z = (round(v) for v in polar(60 * k + 15, 3.4, BX, BZ))
    if thing:
        d.set(x, 25, z, thing)
        d.set(x, 26, z, "amethyst_cluster[facing=up]" if thing == "roof" else "end_rod[facing=up]")
    else:
        d.loot(x, 25, z, "vault", "north")
d.set(BX, 31, BZ, RIM)
d.life(BX, 28, BZ, "guardian")

# ---- Glass spheres hang between the branches: one was the gardener's, one was full of seedlings, the others hold nothing but light


def sphere(x, y, z, r, glass, floor=None, door=None):
    for a in range(x - 4, x + 5):
        for b in range(y - 4, y + 5):
            for c in range(z - 4, z + 5):
                far = math.dist((a, b, c), (x, y, z))
                if far <= r and 0 <= a < S and 0 <= c < S:
                    d.clear(a, b, c, a, b, c)
                    if far > r - 1:
                        d.set(a, b, c, "roof" if b == y and r > 3 and (a == x or c == z or abs(a - x) == abs(c - z)) else glass)
                    elif floor and b == y - 1:
                        d.set(a, b, c, floor)
    if door:
        a, c = SIDES_OF[door]
        for up in (0, 1):
            for w in (0, 1):
                for k in (2, 3, 4):
                    d.clear(x + a * k + abs(c) * w, y + up, z + c * k + abs(a) * w, x + a * k + abs(c) * w, y + up, z + c * k + abs(a) * w)


SIDES_OF = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
hx, hz = HORN
sphere(hx, 18, hz, 3.75, "white_stained_glass", "floor", "east")
d.bed(hx - 1, 18, hz - 1, "west", "cyan")
d.set(hx, 18, hz - 2, "amethyst_block")
d.set(hx, 19, hz - 2, "amethyst_cluster[facing=up]")
d.loot(hx - 1, 18, hz + 2, "home", "north")
d.set(hx + 1, 18, hz + 2, stairs("wood", "south"))
d.set(hx, 18, hz + 2, slab("trim", top=True))
d.set(hx, 21, hz, "waxed_copper_bulb[lit=true]")
sphere(17, 22, 11, 3.75, "light_blue_stained_glass", "floor", "south")
d.box(17, 26, 11, 17, 27, 11, "waxed_copper_chain[axis=y]")
d.box(12, 28, 11, 17, 28, 11, "roof")
for x, z, pot in ((15, 10, "tube"), (15, 11, "brain"), (15, 12, "horn"), (19, 10, "fire"), (19, 11, "bubble")):
    d.set(x, 22, z, pot + "_coral_block")
    d.set(x, 23, z, f"{pot}_coral[waterlogged=true]")
d.loot(17, 22, 9, "workshop", "south")
d.set(16, 22, 9, "barrel[facing=up]")
d.set(18, 22, 9, "composter[level=8]")
d.set(17, 25, 11, "waxed_copper_bulb[lit=true]")
for x, y, z, glass in ((20, 16, 22, "magenta_stained_glass"), (12, 9, 25, "light_blue_stained_glass"), (30, 19, 19, "white_stained_glass"), (13, 17, 19, "yellow_stained_glass")):
    sphere(x, y, z, 2.3, glass)
    d.set(x, y, z, GLOW)
    d.set(x, y + 3, z, "waxed_copper_chain[axis=y]")

# ---- Under the pavilion: an altar where the two waters met
d.set(17, 1, 13, "roof")
d.set(17, 2, 13, "amethyst_cluster[facing=up]")
d.loot(16, 1, 13, "temple", "south")
d.set(18, 1, 13, "decorated_pot")
d.life(17, 5, 17, "guardian")

# ---- The bull, in bronze. It comes to meet whoever enters, and its back half is already grown over
BRONZE = "waxed_exposed_cut_copper"


def q(ahead, y, side=0.0):
    """A point of the bull, which looks south. `ahead` runs from 10 at the tail to 24 at the horns."""
    return 17.5 + side, y, 33.4 - (23.6 - ahead) * .84


bull = [blend(.6, limb(q(12.8, 6.6), q(18.2, 7.0), 1.7, 2.1), egg(q(18.0, 8.3), (1.4, 1.5, 1.7)), limb(q(19.2, 7.7), q(21.0, 7.0), 1.6, 1.25)),
        limb(q(20.9, 7.3), q(23.0, 5.6), 1.2, .85), curve([q(12.0, 7.6), q(10.9, 7.2, .3), q(10.8, 4.6, .6)], [.45, .4, .55])]
for s in (-1, 1):
    bull.append(path([q(18.6, 5.8, 1.1 * s), q(18.9 + 1.2 * s, 3.8, 1.1 * s), q(18.6 + 1.5 * s, 2, 1.1 * s)], [1.05, .72, .6]))
    bull.append(path([q(12.9, 6.2, s), q(12.3 - .5 * s, 4.0, s), q(12.9 - .7 * s, 2, s)], [1.1, .72, .6]))
tips = [curve([q(21.2, 8.2, .7 * s), q(21.5, 8.6, 2.2 * s), q(22.4, 9.4, 2.9 * s), q(22.8, 10.8, 2.6 * s)], [.55, .55, .45, .35]) for s in (-1, 1)]
for x, z in disc(7, x=17, z=27):
    e = math.hypot((x - 17) / 3.6, (z - 27.2) / 5.4)
    if e <= 1:
        d.set(x, 1, z, "trim" if e < .75 else slab("trim"))
carve(d, [(union(*bull), BRONZE), (union(*tips), "waxed_cut_copper")], 2, 12, keep=True)
for (x, y, z), block in list(d.blocks.items()):
    if BRONZE in block and z + R.uniform(-1.2, 1.2) < 26.4 - (y - 6) * .4:
        kind = "brain" if z < 24 + R.randrange(2) else "fire" if x < 17 else "bubble"
        d.set(x, y, z, kind + "_coral_block")
        if d.get(x, y + 1, z) is None and R.random() < .4:
            d.set(x, y + 1, z, kind + R.choice(["_coral", "_coral_fan"]) + "[waterlogged=true]")

# ---- Living things. Coral stays alive only beside water, so what lies deeper is chalk; and fans grow where there is room
beside = lambda x, y, z: ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z))
grown = [(at, block[:-12]) for at, block in d.blocks.items() if block.endswith("_coral_block")]
for at, kind in grown:
    if all(each in d.blocks for each in beside(*at)):
        d.set(*at, "calcite")
TOPS = {"brain": .16, "fire": .2, "horn": .45, "tube": .4, "bubble": .3}
in_crown = lambda x, y, z: math.hypot(x - BX, z - BZ) < 4.6 and y < 32
for (x, y, z), kind in grown:
    if in_crown(x, y, z) or d.get(x, y, z) == "calcite":
        continue
    if (x, y + 1, z) not in d.blocks:
        roll = R.random()
        if roll < TOPS[kind]:
            d.set(x, y + 1, z, kind + ("_coral_fan" if roll < TOPS[kind] * .7 else "_coral") + "[waterlogged=true]")
        elif roll > .965 and y > 12:
            d.set(x, y, z, "ochre_froglight[axis=y]" if kind in ("fire", "horn") else RIM)
    for side, (a, b) in SIDES_OF.items():
        if (x + a, y, z + b) not in d.blocks and 0 <= x + a < S and 0 <= z + b < S and y > 4 and R.random() < (.05 if kind in ("brain", "fire") else .09):
            d.set(x + a, y, z + b, f"{kind}_coral_wall_fan[facing={side},waterlogged=true]")
# Undergrowth, where nobody walks any more
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) == "grass" and (x, 1, z) not in d.blocks and R.random() < .13:
            kind = R.choice(sorted(CORAL))
            d.set(x, 1, z, kind + R.choice(["_coral", "_coral_fan"]) + "[waterlogged=true]" if R.random() < .75 else kind + "_coral_block")
d.save()
