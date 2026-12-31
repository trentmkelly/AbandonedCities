import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
from kit import Design, stairs, slab, log
from sculpt import *

# A silver shell that rises out of the sea bed in the north like a wave and breaks over its gate in the south. The god drives out of it.
S = 27
# BARE=1 draws the statue without its temple, as bare_temple, to look at it from a distance
BARE = os.environ.get("BARE")
d = Design("bare_temple" if BARE else "sea_temple", "Temple of the sea", type="inner", size=S, world="deep")
M = 13.5
RED_GOLD, IVORY, SILVER = "waxed_cut_copper", "smooth_sandstone", "white_concrete"
SKIN, ROBE, FOAM, WHITE = "waxed_oxidized_cut_copper", "dark_prismarine", "prismarine_bricks", "smooth_quartz"
FLOOR = 2          # the layer of the temple's floor
MOUTH = 22.0       # where the shell ends
TALL = 32.5


# ---- The shell: at every z an arch, whose height and width follow the wave

def height(z):
    t = np.clip((MOUTH - z) / 21.6, 0, 1)
    return np.maximum(TALL * (1 - t ** 2.1) ** 0.55, 0.05)


def width(z):
    back = 12.9 * np.sqrt(np.clip(1 - (np.clip(12 - z, 0, None) / 11.8) ** 2, 0, 1))
    return np.maximum(np.where(z < 12, back, 12.9 - 0.021 * (z - 12) ** 2), 0.05)


def shell(shrink, ribs=0.0):
    """Negative inside. `ribs` lets the fan of ribs stand out that far."""
    def field(x, y, z):
        w, h = np.maximum(width(z) - shrink, 0.05), np.maximum(height(z) - shrink, 0.05)
        u, v = np.abs(x - M) / w, np.maximum(y, 0) / h
        k = (u ** 1.8 + v ** 2.2) ** 0.5
        radius = np.hypot(x - M, y)
        result = (k - 1) * np.maximum(radius / np.maximum(k, 0.01), 0.5) * 0.8
        return np.maximum(result - ribs * (rib(x, y, z) < 0.55), z - MOUTH)
    return field


RIBS = [math.radians(a) for a in (20, 40, 57, 74, 90)]


def rib(x, y, z):
    """How far from the closest rib, in blocks. They fan out from the foot of the wave."""
    u, v = np.abs(x - M) / width(z), np.maximum(y, 0) / height(z)
    angle = np.arctan2(v, u)
    return np.min([np.abs(angle - a) for a in RIBS], axis=0) * np.hypot(x - M, y)


is_rib = lambda reach: lambda x, y, z: rib(x, y, z) - reach
low = lambda at: lambda x, y, z: y - at

# ---- The ground: rings that run out from the temple like ripples
def ground(x, y, z):
    r = math.hypot(x - 13, z - 12)
    return "paving_2" if r > 16 else "cobbles" if int(r + 0.5) % 3 == 0 else "paving"


d.box(0, 0, 0, 26, 0, 26, ground)

outer, middle, inner = shell(0, 0.9), shell(1.0), shell(2.0)
# A plinth of two steps in the shape of the shell
for x in range(S):
    for z in range(23):
        wide = float(width(np.float64(z + 0.5)))
        off = abs(x - 13)
        if off <= wide + 0.3:
            d.box(x, 1, z, x, FLOOR, z, "foundation")
        if off <= wide - 1.5 and 2 <= z:
            r = math.hypot(x - 13, z - 10)
            d.set(x, FLOOR, z, "waxed_chiseled_copper" if 9 < r < 9.9 else "waxed_cut_copper" if int(r) % 3 else "smooth_quartz")

carve(d, [
    (minus(shell(0), middle), SILVER),
    (both(minus(outer, middle), is_rib(0.95)), "roof"),
    (minus(middle, inner), IVORY),
    (both(minus(middle, inner), is_rib(0.6)), RED_GOLD),
    (both(minus(middle, inner), low(13.0)), RED_GOLD),
], FLOOR, 35)
# No pinholes: a place inside that touches the sea outside is filled. And the foot of the wave is solid
beyond = lambda x, y, z: float(shell(0)(np.float64(x + .5), np.float64(y + .5), np.float64(z + .5))) >= 0
for x in range(S):
    for y in range(FLOOR + 1, 34):
        for z in range(21):
            if d.get(x, y, z) is None and not beyond(x, y, z) and any(d.get(*at) is None and beyond(*at) for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z))):
                d.set(x, y, z, SILVER)
for x in range(S):
    for y in range(FLOOR, 12):
        for z in range(3):
            if d.get(x, y, z) is None and shell(0.3)(np.float64(x + .5), np.float64(y + .5), np.float64(z + .5)) < 0:
                d.set(x, y, z, "roof")

# ---- The gate: a thick arch, two square pillars far too large, and the sun between them
arch = lambda grow: lambda x, y, z: ((np.abs(x - M) / (10.9 + grow)) ** 1.8 + (np.maximum(y, 0) / (TALL + grow)) ** 2.2 - 1)
between = lambda z1, z2: lambda x, y, z: np.maximum(z1 - z, z - z2)
carve(d, [
    (both(minus(arch(0.6), arch(-1.3)), between(20.5, 24)), SILVER),
    (both(minus(arch(1.5), arch(0.2)), between(21, 23)), SILVER),
], 1, 36)
for x in range(S):
    for y in range(1, 32):
        inside = lambda grow: (abs(x - 13) / (10.9 + grow)) ** 1.8 + ((y + 0.5) / (TALL + grow)) ** 2.2 <= 1
        if inside(-1.2) and not inside(-2.2):
            d.set(x, y, 21, "sea_lantern" if y % 5 else RED_GOLD)

for x in (5, 19):
    d.box(x, 1, 20, x + 2, 16, 22, "wall")
    d.box(x, 1, 20, x + 2, 1, 22, "foundation")
    for y in (6, 11):
        d.box(x, y, 20, x + 2, y, 22, "waxed_chiseled_copper")
    d.box(x + 1, 3, 22, x + 1, 15, 22, lambda a, y, c: "sea_lantern" if y % 5 != 1 else None)
d.box(4, 17, 20, 22, 18, 22, "wall")
d.box(4, 19, 21, 22, 19, 21, "accent")
d.box(5, 17, 22, 21, 17, 22, "waxed_chiseled_copper")

SUN = (13, 25)
for x in range(4, 23):
    for y in range(20, 33):
        r = math.hypot(x - SUN[0], y - SUN[1])
        inside = ((abs(x - 13) / 9.0) ** 1.8 + ((y + 0.5) / 30.5) ** 2.2) <= 1
        ray = abs((math.degrees(math.atan2(y - SUN[1], x - SUN[0])) % 30) - 15) > 11
        if r <= 5.3:
            d.set(x, y, 22, "waxed_copper_block" if r > 4.4 else "ochre_froglight" if r > 2.6 else "waxed_chiseled_copper" if r > 1.5 else "gold_block" if r < 1.1 else "ochre_froglight")
            if 2.6 < r < 4.4:
                d.set(x, y, 21, "waxed_cut_copper")
        elif inside and d.get(x, y, 21) is None:
            d.set(x, y, 21, "yellow_stained_glass" if ray else "light_blue_stained_glass" if r < 9 else "blue_stained_glass")

# Steps up to the gate
for i, z in enumerate((25, 24)):
    d.box(3 + i, 1 + i, z, 23 - i, 1 + i, z, stairs("trim", "north"))
    if i:
        d.box(3 + i, 1, z, 23 - i, 1, z, "trim")
d.box(8, FLOOR, 20, 18, FLOOR, 23, "waxed_cut_copper")
d.box(8, 1, 20, 18, 1, 23, "foundation")

# ---- The trident on the crest
crest = union(limb((M, 30, 20.5), (M, 34.5, 21.5), 1.6, 0.9), limb((M, 34, 21.5), (M, 39.5, 21.5), 0.75, 0.5),
              *(curve([(M, 34.3, 21.5), (M + 2.4 * i, 34.8, 21.5), (M + 3 * i, 36.5, 21.5), (M + 3 * i, 38, 21.5)], [.7, .6, .55, .5], 4) for i in (-1, 1)))
carve(d, [(crest, RED_GOLD)], 31, 39)
for x, y in ((13, 40), (10, 38), (16, 38)):
    d.set(x, y, 21, "gold_block")


# ---- Dome-capped towers, high beside the gate and low where the wave begins
def tower(x, z, r, tall):
    d.cylinder(x, 1, z, r, 1, "foundation")
    d.cylinder(x, 2, z, r, tall, "wall")
    for y in range(6, tall - 3, 6):
        d.cylinder(x, y, z, r, y, "waxed_chiseled_copper")
    d.cylinder(x, tall - 1, z, r, tall - 1, "sea_lantern")
    d.cylinder(x, tall, z, r, tall, "accent")
    for up, wide in enumerate((r + .5, r + .5, r, r - .9)):
        d.cylinder(x, tall + 1 + up, z, wide, tall + 1 + up, "roof")


for x in (2, 24):
    tower(x, 22, 2.3, 22)
    d.box(x, 27, 22, x, 28, 22, lambda a, y, c: "waxed_copper_block" if y == 27 else "gold_block")

# ---- The god and his team
if BARE:
    d.clear(0, 3, 0, 26, 40, 26)
two = lambda f: union(f(-1), f(1))
G = 9.9
god_robe = blend(1.0, limb((M, 5, G), (M, 13.5, G), 3.1, 2.7), limb((M, 13, G), (M, 17, G), 2.6, 2.9))
folds = lambda x, y, z: np.sin(np.arctan2(z - G, x - M) * 9) * 0.28
robe = lambda x, y, z: god_robe(x, y, z) + folds(x, y, z)
chest = blend(1.2, egg((M, 18.0, G), (3.5, 3.0, 2.5)), limb((M - 3, 19.4, G), (M + 3, 19.4, G), 1.5))
head = blend(0.4, egg((M, 23.2, G + 0.5), (1.75, 2.1, 1.9)), limb((M, 20, G), (M, 22, G), 1.1))
trident_arm = path([(M - 3.6, 19.4, G), (M - 6.0, 16.6, G + 1.2), (M - 5.6, 18.6, G + 3.4)], [1.35, 1.1, 0.8])
rein_arm = path([(M + 3.6, 19.4, G), (M + 5.6, 16.2, G + 1.0), (M + 3.6, 15.6, G + 4.4)], [1.35, 1.1, 0.8])
beard = blend(0.5, egg((M, 20.6, G + 2.2), (1.5, 1.2, 0.9)), limb((M, 20.4, G + 2.4), (M, 17.6, G + 3.0), 1.0, 0.4))
hair = union(both(egg((M, 23.2, G - 0.3), (2.0, 2.3, 1.9)), half_space((M, 23, G + 0.4), (0, -0.4, 1))), egg((M, 20.6, G - 2.0), (2.0, 2.0, 0.9)))
sash = both(grown(chest, 0.35), block((M, 17.5, G), (6, 0.9, 6), frame((0.7, 0.7, 0))))
carve(d, [(robe, ROBE), (union(chest, trident_arm, rein_arm, head), SKIN), (sash, RED_GOLD), (union(beard, hair), WHITE)], 3, 26)

# The chariot is half a shell, open behind, on two great wheels
car = both(minus(turned_on_lathe((M, 4, G), [(0, 3.2), (2, 4.0), (5, 4.6), (6, 4.9)]), turned_on_lathe((M, 5, G), [(0, 2.4), (1, 3.1), (4, 3.7), (6, 4.0)])), half_space((M, 0, G - 1.6), (0, 0, -1)))
wheel = lambda s: union(ring((M + s * 5.4, 6.0, G - 0.4), 2.7, 0.45, frame((0, 0, 1), (1, 0, 0)), 0.5), *(limb((M + s * 5.4, 6 - 2.6 * math.sin(a), G - .4 - 2.6 * math.cos(a)), (M + s * 5.4, 6 + 2.6 * math.sin(a), G - .4 + 2.6 * math.cos(a)), .3) for a in (0, math.pi / 3, 2 * math.pi / 3)))
carve(d, [(turned_on_lathe((M, 3, G), [(0, 3.4), (2, 3.2)]), RED_GOLD), (car, RED_GOLD), (two(wheel), WHITE)], 3, 10, keep=True)

def horse(x, up, z, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    p = lambda a, b, f: (x + a * c + f * s, up + b, z + f * c - a * s)
    each = lambda f: union(f(-1), f(1))
    body = blend(0.5, limb(p(0, 3.0, -1.7), p(0, 3.9, 0.9), 1.15, 1.2), limb(p(0, 4.4, 1.1), p(0, 7.0, 2.3), 0.95, 0.6))
    skull = limb(p(0, 7.3, 2.3), p(0, 6.2, 3.9), 0.7, 0.45)
    hind = each(lambda i: path([p(.6 * i, 2.8, -1.9), p(.6 * i, 1.5, -1.2), p(.6 * i, 0, -2.0)], [.7, .45, .4]))
    fore = union(path([p(-.6, 3.6, 1.2), p(-.7, 4.0, 3.0), p(-.7, 2.6, 3.5)], [.6, .45, .4]), path([p(.6, 3.4, 1.2), p(.7, 3.0, 2.9), p(.7, 1.6, 3.0)], [.6, .45, .4]))
    mane = curve([p(0, 8.1, 1.9), p(0, 6.9, 1.2), p(0, 5.2, .1)], [.35, .5, .4], 4)
    tail = curve([p(0, 3.6, -2.7), p(0, 3.4, -3.8), p(0, 1.6, -4.2)], [.45, .5, .35], 4)
    wings = each(lambda i: union(*(limb(p(1.1 * i, 4.7, .3), p((1.2 + .35 * n / 2) * i, b, f), .5, .32) for n, (b, f) in enumerate([(10.2, -1.4), (9.2, -2.7), (7.8, -3.5), (6.3, -3.7)]))))
    return union(body, skull, hind, fore), union(mane, tail), wings


team = [horse(M + s * off, up, z, s * yaw) for off, up, z, yaw in ((1.8, 5.0, 16.2, 0), (5.0, 4.2, 15.0, 10), (8.1, 3.4, 13.2, 22)) for s in (-1, 1)]
# They come out of a wave
wave = lambda x, y, z: y - 3 - (1.6 - 0.10 * np.abs(x - M)) * np.exp(-((z - 14.8 + 0.03 * (x - M) ** 2) / 2.6) ** 2) - 0.25 * np.sin(x * 1.7 + z)
wave = both(wave, inner, half_space((0, 0, 19.2), (0, 0, 1)), half_space((0, 0, 9), (0, 0, -1)))
carve(d, [(wave, FOAM), (union(*(h[2] for h in team)), RED_GOLD), (union(*(h[0] for h in team)), WHITE), (union(*(h[1] for h in team)), SKIN)], 3, 15, keep=True)

# His trident, his crown and his eyes, by hand, because they carry the whole face
TX, TZ = 7, 13
d.box(TX, 4, TZ, TX, 20, TZ, "waxed_copper_block")
d.box(TX - 1, 20, TZ, TX + 1, 20, TZ, "waxed_copper_block")
for x in (TX - 1, TX + 1):
    d.set(x, 21, TZ, "waxed_copper_block")
    d.set(x, 22, TZ, "lightning_rod")
d.box(TX, 21, TZ, TX, 22, TZ, "waxed_copper_block")
d.set(TX, 23, TZ, "lightning_rod")

# The face: glowing eyes under a brow, a nose, and a crown with points
for x in (12, 14):
    d.clear(x, 23, 12, x, 23, 13)
    d.set(x, 23, 11, "sea_lantern")
    d.set(x, 22, 12, WHITE)
d.box(12, 24, 12, 14, 24, 12, stairs(SKIN, "north"))
d.box(13, 22, 12, 13, 23, 12, SKIN)
d.set(13, 22, 13, stairs(SKIN, "north", top=True))
d.box(12, 21, 12, 14, 21, 12, WHITE)
for x, z in ((11, 11), (15, 11), (11, 9), (15, 9), (13, 12)):
    for y, block in ((25, "waxed_cut_copper"), (26, "waxed_copper_block" if x == 13 else slab(RED_GOLD))):
        # The tips at the back disappear into the ceiling
        if BARE or d.get(x, y, z) is None and shell(2.0)(x + .5, y + .5, z + .5) < 0:
            d.set(x, y, z, block)
d.box(12, 25, 10, 14, 25, 11, lambda x, y, z: "waxed_cut_copper" if BARE or d.get(x, y, z) is None else None)

# ---- An arch of water stands behind him, and the daughters of the sea ride on it
flow = union(*(union(curve([(M + 9.4 * i, 3, 12), (M + 8.8 * i, 6.0, 8.5), (M + 6.0 * i, 10.0, 6.0), (M, 12.6, 5.0)], [.9, .8, .7, .7], 6),
                     curve([(M + 10.2 * i, 3, 13), (M + 10.2 * i, 8, 13.4), (M + 9.4 * i, 12.4, 15.0)], [.9, .75, .7], 6)) for i in (-1, 1)))
carve(d, [(both(flow, shell(1.2)), "packed_ice_bricks")], 3, 16, keep=True)


def rider(x, y, z, way):
    """A dolphin that leaps south and down, with someone on its back. `way` is the side it turns to."""
    p = lambda a, b, f: (x + a - way * f * f * 0.05, y + b, z + f)
    fish = union(curve([p(0, .4, -2.6), p(0, 1.0, -1.2), p(0, .8, .8), p(0, -.5, 2.2)], [.3, .85, .95, .5], 5), limb(p(0, -.5, 2.2), p(0, -1.0, 3.0), .4, .3),
                 limb(p(-.8, .3, -2.9), p(.8, .3, -2.9), .4), limb(p(0, 1.7, -.6), p(0, 2.3, -1.2), .4, .3))
    girl = union(limb(p(0, 1.6, .6), p(0, 3.0, .4), .5, .6), ball(p(0, 4.0, .5), .6), limb(p(0, 3.1, .5), p(-way * 1.2, 4.2, .9), .35))
    return fish, girl


riders = [rider(M + 8.4 * i, 6.6, 8.6, i) for i in (-1, 1)] + [rider(M + 8.2 * i, 13.6, 16.6, i) for i in (-1, 1)]
carve(d, [(union(*(both(r[0], shell(1.6)) for r in riders)), "light_blue_concrete"), (union(*(both(r[1], shell(1.6)) for r in riders)), WHITE)], 4, 20)

# ---- Below: a round crypt among pillars, around the root of the statue
CX, CZ = 13, 12
away = lambda x, z: math.hypot(x - CX, z - CZ)


def tiles(x, y, z):
    r = away(x, z)
    return "sea_lantern" if 6.6 < r < 7.4 and (x + z) % 3 == 0 else "waxed_cut_copper" if int(r) % 3 else "polished_calcite"


d.cylinder(CX, -11, CZ, 9.5, -1, "wall")
d.cylinder(CX, -10, CZ, 8.5, -10, tiles)
d.cylinder(CX, -9, CZ, 8.5, -3, "water")
d.cylinder(CX, -2, CZ, 8.5, -2, IVORY)
d.cylinder(CX, -9, CZ, 9.5, -9, "dark_prismarine", inner=8.5)
d.cylinder(CX, -3, CZ, 8.5, -3, IVORY, inner=7.3)
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = CX + 6 * sx, CZ + 6 * sz
        d.box(x - 1, -9, z - 1, x + 1, -3, z + 1, "waxed_cut_copper")
        d.box(x - 1, -3, z - 1, x + 1, -3, z + 1, "waxed_chiseled_copper")
        d.box(x - 1, -9, z - 1, x + 1, -9, z + 1, "waxed_chiseled_copper")
        for y in range(-8, -3):
            d.set(x - sx, y, z - sz, "sea_lantern" if y % 2 else "purple_stained_glass")

# The root of the statue: a square pillar with four niches. Three hold a crystal; the one away from the stairs leads up
d.box(10, -9, 7, 16, -2, 13, "dark_prismarine")
for y in (-9, -3):
    d.walls(10, y, 7, 16, y, 13, "waxed_chiseled_copper")
for x, z, side in ((13, 7, "north"), (10, 10, "west"), (16, 10, "east")):
    d.box(x, -8, z, x, -6, z, "water")
    d.set(x, -8, z, "amethyst_block")
    d.set(x, -7, z, "amethyst_cluster[facing=up]")
    d.set(x, -5, z, "sea_lantern")
hollow = [(x, y, z) for x in (12, 13, 14) for y in range(-8, 15) for z in (9, 10)] + [(x, y, z) for x in (12, 13, 14) for y in range(15, 19) for z in (9, 10, 11)]
hollow += [(x, y, z) for x in (12, 13, 14) for y in (-8, -7, -6) for z in (11, 12, 13)]
free = set(hollow)
for x, y, z in hollow:
    d.set(x, y, z, "water")
    if y > 2:
        for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)):
            if at not in free:
                now = d.get(*at)
                if now is None or "_s" in now and ("slab" in now or "stairs" in now) or now == "water":
                    d.set(*at, ROBE if y < 15 else SKIN)
# His heart
d.box(12, 14, 10, 14, 14, 10, "waxed_copper_block")
d.set(12, 19, 9, "sea_lantern")
d.set(14, 19, 9, "sea_lantern")
d.loot(13, 15, 10, "vault", "north")

# The way down, behind him: a ring of light around a round hole, with a ladder
d.box(12, -3, 3, 14, 2, 5, "water")
for x, z in ((11, 3), (11, 5), (15, 3), (15, 5)):
    d.set(x, FLOOR, z, "sea_lantern")
for y in range(-9, FLOOR + 1):
    d.set(13, y, 3, "ladder[facing=south]") if y > -3 else None
d.box(12, -9, 3, 14, -3, 3, lambda x, y, z: "ladder[facing=south]" if x == 13 else None)

# Niches in the wall of the crypt, for what was given to the sea
for x, side in ((4, "east"), (22, "west")):
    out = -1 if x < 13 else 1
    d.box(x, -8, 11, x, -6, 13, "water")
    d.box(x + out, -9, 10, x + out, -5, 14, "wall")
    d.box(x, -9, 11, x, -9, 13, "waxed_copper_block")
    d.set(x + out, -7, 12, "sea_lantern")
    d.loot(x, -8, 12, "temple", side)
    for z in (11, 13):
        d.set(x, -8, z, "amethyst_cluster[facing=up]")

# The keeper's room. The passage to it leaves the crypt low in the south, behind the pillar's open niche, and comes up through the floor
d.box(8, -8, 21, 18, -2, 26, "wall")
d.box(8, -11, 21, 18, -8, 25, "wall")
d.box(12, -9, 20, 14, -8, 24, "water")
d.box(12, -10, 21, 14, -10, 24, "waxed_cut_copper")
d.box(9, -7, 22, 17, -7, 25, lambda x, y, z: "warped_planks" if x % 3 else "stripped_warped_hyphae[axis=z]")
d.dry(9, -6, 22, 17, -4, 25)
d.box(9, -3, 22, 17, -3, 25, lambda x, y, z: "sea_lantern" if (x, z) in ((10, 24), (16, 24)) else IVORY)
d.box(12, -7, 23, 14, -7, 24, "water")
d.box(12, -9, 20, 14, -8, 20, "water")
d.bed(9, -6, 23, "south", "cyan")
d.set(9, -6, 22, "waxed_chiseled_copper")
d.set(9, -5, 22, "cyan_candle[candles=3,lit=true]")
d.set(10, -6, 25, "potted_warped_fungus")
d.set(17, -6, 25, "smooth_quartz")
d.set(17, -5, 25, "decorated_pot")
d.set(16, -6, 25, stairs("smooth_quartz", "south", top=True))
d.set(16, -5, 25, "white_candle[candles=2,lit=true]")
d.set(16, -6, 24, stairs("warped", "north"))
d.set(17, -6, 22, "potted_azalea_bush")
d.loot(17, -6, 23, "home", "west")
d.box(10, -6, 22, 11, -6, 24, lambda x, y, z: "light_blue_carpet" if (x + z) % 2 else "white_carpet")

# Crystals in sockets of metal, where the wave begins
for x, lean in ((2, 1), (24, -1)):
    d.cylinder(x, 1, 3, 1.5, 1, "waxed_cut_copper")
    carve(d, [(limb((x + .5, 1.5, 3.5), (x + .5 + lean * 1.4, 7.6, 3.0), 1.3, .35), "amethyst_block")], 2, 8, only_full=("amethyst_block",))
    d.set(x, 2, 3, "sea_lantern")

# Lights: along the ribs of the ceiling, and in the foam under the horses
for (x, y, z), block in list(d.blocks.items()):
    if block == RED_GOLD and y in (14, 19, 24) and z < 20 and d.get(x, y - 1, z) is None and -2.2 < shell(1.0)(np.float64(x + .5), np.float64(y + .5), np.float64(z + .5)) < 0 and rib(np.float64(x + .5), np.float64(y + .5), np.float64(z + .5)) < 0.5:
        d.set(x, y, z, "ochre_froglight")
for x, z in ((13, 16), (10, 17), (16, 17), (7, 15), (19, 15), (5, 13), (21, 13)):
    y = max((y for y in range(3, 7) if FOAM[:-1] in (d.get(x, y, z) or "")), default=None)
    if y:
        d.set(x, y, z, "sea_lantern")

d.life(13, 21, 17, "guardian")
d.life(13, -6, 16, "guardian")
# No bare earth: whatever water touches below the ground is lined
for (x, y, z), block in list(d.blocks.items()):
    if block == "water" and y < 0:
        for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)):
            if d.get(*at) is None and at[1] < 0:
                d.set(*at, "wall")
d.save()
