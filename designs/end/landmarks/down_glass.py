import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..", "..", "monuments")]
import numpy as np
from kit import Design, stairs, slab, SIDES, ORDER, opposite
import sculpt
from sculpt import carve, curve, limb, ball, both, minus, union, turned_on_lathe, half_space, grown, block as brick

plain = sculpt.shaped
sculpt.shaped = lambda material, ending: plain(material.removesuffix("_block"), ending)      # purpur_block, but purpur_stairs

# An observatory that looks the wrong way. Three legs and a stair tower hold up a round house with a dome and a slit, as one would expect; but
# the great barrel comes out of its belly, and hangs over a pit with a dark eye at the bottom.
S = 27
d = Design("down_glass", "Down glass", type="great", size=S, world="end")
C, M = 13, 13.5
PX, PZ, PIT = 19, 13, 6.0                      # The pit
F1, F2, F3, F4 = 14, 20, 26, 33                # Charts, instrument, walk in the dome, top of the tower
TX = TZ = 4                                    # The stair tower
TILT = 0.36
axis_x = lambda y: 16.5 + TILT * (F1 - y)      # Middle of the barrel at this height
CELLS = [(x, z) for x in range(S) for z in range(S)]
r_of = lambda x, z: math.hypot(x - C, z - C)
a_of = lambda x, z: math.degrees(math.atan2(z - C, x - C)) % 360      # 0 east, 90 south
pit_r = lambda x, z: math.hypot(x - PX, z - PZ)
pit_a = lambda x, z: math.degrees(math.atan2(z - PZ, x - PX)) % 360
in_tower = lambda x, z, by=0: max(abs(x - TX), abs(z - TZ)) <= 3 + by and abs(x - TX) + abs(z - TZ) <= 5 + by
BARREL, BAND = "purpur_block", "polished_blackstone"
STONES = "polished_blackstone_bricks"


def free(x, y, z, block):
    if d.get(x, y, z) is None:
        d.set(x, y, z, block)


def towards(x, z, cx, cz):
    """The side of x, z on which cx, cz lies."""
    dx, dz = cx - x, cz - z
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")


# ---------------------------------------------------------------------------- The ground, in rings around the pit
for x, z in CELLS:
    p = pit_r(x, z)
    ring = int(p - PIT)
    corner = r_of(x, z) > 15.6 and not in_tower(x, z)
    d.set(x, 0, z, "grass" if corner else "paving_2" if ring in (1, 5, 9, 13) else "trim" if ring == 0 else "paving")
d.box(11, 0, 24, 15, 0, 26, "paving")
d.box(12, 0, 22, 14, 0, 26, "paving_2")

# ---------------------------------------------------------------------------- The round house
LOW = [(6.6, 1.2), (7.4, 3.2), (8.4, 5.6), (9.5, 7.6), (10.6, 9.2), (12, 10.7), (13.2, 11.7), (14.2, 12.3)]
bowl = turned_on_lathe((M, 0, M), LOW)
DOME = 25
dome_r, dome_h = 12.0, 10.6
outer = lambda x, y, z: np.sqrt(((x - M) / dome_r) ** 2 + ((y - DOME) / dome_h) ** 2 + ((z - M) / dome_r) ** 2) - 1
inner = lambda x, y, z: np.sqrt(((x - M) / (dome_r - 1.25)) ** 2 + ((y - DOME) / (dome_h - 1.2)) ** 2 + ((z - M) / (dome_r - 1.25)) ** 2) - 1
above = half_space((M, DOME, M), (0, -1, 0))


def tube(profile):
    """A round thing along the barrel. The profile gives heights on the axis and radii."""
    long = math.hypot(1, TILT)
    ux, uy = -TILT / long, 1 / long
    heights, radii = zip(*profile)

    def field(x, y, z):
        px, py = x - axis_x(0), y
        t = px * ux + py * uy
        side = np.abs(px * uy - py * ux)
        r = np.hypot(side, z - M)
        h = t / long
        return np.maximum(r - np.interp(h, heights, radii), np.maximum(heights[0] - h, h - heights[-1]))
    return field


RIB_ANGLES = [15 + 30 * k for k in range(12)]


def ribs(angles, wide):
    """Upright planes through the middle, `wide` blocks thick."""
    def field(x, y, z):
        best = None
        for a in angles:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            one = np.maximum(np.abs((x - M) * sa - (z - M) * ca) - wide / 2, -((x - M) * ca + (z - M) * sa))
            best = one if best is None else np.minimum(best, one)
        return best
    return field


GAP = 3.3
carve(d, [(bowl, "roof"), (both(grown(bowl, 0.55), ribs(RIB_ANGLES[::1], 1.1), half_space((M, 7.6, M), (0, -1, 0))), "trim"), (turned_on_lathe((M, 0, M), [(5.6, .6), (6.4, 1.6), (7.7, 3.7)]), "trim")], 5, 14, only_full=())
# The way out for the barrel, with a collar
hole, collar = tube([(2, GAP), (F1 + 1, GAP)]), tube([(9.2, GAP + 1.1), (10.6, GAP + 1.1)])
for x, z in CELLS:
    for y in range(5, 15):
        at = (np.array(x + .5), np.array(y + .5), np.array(z + .5))
        if hole(*at) <= 0:
            d.clear(x, y, z, x, y, z)
        elif collar(*at) <= 0:
            d.set(x, y, z, "trim")

# The belly, hollow, with a floor on layer 10
for x, z in CELLS:
    r = r_of(x, z)
    for y in range(11, 14):
        if r <= {11: 8.0, 12: 9.0, 13: 9.9}[y]:
            d.clear(x, y, z, x, y, z)
    if r <= 7.6 and d.get(x, 10, z) is not None:
        d.set(x, 10, z, STONES)

# The upright part: twelve bays between piers
for x, z in CELLS:
    r = r_of(x, z)
    if not 11 < r <= 13.35:
        continue
    a = a_of(x, z)
    bay = round(a / 30) % 12
    along = ((a - bay * 30 + 180) % 360 - 180) * math.pi / 180 * r
    edge = 15 * math.pi / 180 * r - abs(along)
    for y in range(F1, 25):
        big = math.hypot(along, y - 17)
        if r <= 12:
            block = "wall"
            if big <= 1.75:
                block = "purple_stained_glass"
            elif 21 <= y <= 23 and .6 < abs(along) <= 1.7:
                block = "magenta_stained_glass"
            elif y in (19, 20):
                block = "accent"
            d.set(x, y, z, block)
        elif r <= 13.05:
            if edge < .75:
                d.set(x, y, z, "trim")
            elif 1.75 < big <= 2.45 and y < 20:
                d.set(x, y, z, "accent")
            elif y == 20:
                d.set(x, y, z, "trim")
            elif y == 14:
                d.set(x, y, z, stairs("trim", towards(x, z, C, C), top=True))
            elif y == 24:
                d.set(x, y, z, stairs("trim", towards(x, z, C, C), top=True))
for x, z in CELLS:                              # Floors
    if r_of(x, z) <= 11:
        d.set(x, F1, z, "polished_blackstone")
        d.set(x, F2, z, "floor")
        if r_of(x, z) > 7.2:
            d.set(x, F3, z, "floor")

# Dome with ribs, and eaves that turn up
eaves = turned_on_lathe((M, 0, M), [(24, 11.6), (24.6, 13.0), (25.5, 13.5), (26, 13.5)])
well = turned_on_lathe((M, 0, M), [(24.6, 10.8), (25, 11.4), (26, 12.7), (26.1, 12.9)])
shell = both(outer, above, lambda *p: -inner(*p))
high_rib = both(lambda x, y, z: outer(x, y, z) - .055, above, lambda *p: -inner(*p), ribs(RIB_ANGLES, 1.05), turned_on_lathe((M, 0, M), [(24, 14), (31, 14), (32.4, 9), (36, 2)]))
crown = both(minus(turned_on_lathe((M, 0, M), [(33, 4.7), (34.4, 4.2), (36.2, 2.4), (37.2, 1.3), (38.6, .9), (39.4, 1.5), (40.4, 1.2), (41.4, .35), (42.4, .3)]), inner), above)
carve(d, [(minus(eaves, well), "trim"), (shell, "roof"), (high_rib, "trim"), (crown, "trim")], 25, 43, keep=False)
for x, z in CELLS:                              # The seam between wall and dome
    if 11 < r_of(x, z) <= 12:
        d.set(x, 25, z, "trim")

# The slit in the south, its two rails, and the shutters slid aside
for x in range(6, 21):
    off = abs(x - C)
    for z in range(C + 1, S):
        for y in range(25, 37):
            here = (np.array(x + .5), np.array(y + .5), np.array(z + .5))
            o, i = float(outer(*here)), float(inner(*here))
            if off <= 1:
                if d.get(x, y, z) is not None and z < 25 and y > 25:
                    d.clear(x, y, z, x, y, z)
                if o <= .02 and i > 0 and y > 25:
                    d.set(x, y, z, "purple_stained_glass" if y % 4 else "trim")
            elif off == 2 and i > 0 and o <= .11 and y < 36:
                d.set(x, y, z, "trim")
            elif 3 <= off <= 4 and 0 < o <= .09 and 26 < y < 35:
                d.set(x, y, z, "accent")

# ---------------------------------------------------------------------------- Three legs, each with a branch under the belly
def leg(a, foot=15.0):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    at = lambda far, y: (M + far * ca, y, M + far * sa)
    return [curve([at(foot, 0), at(foot - .1, 4), at(foot - 1.2, 9), at(12.3, 14.5)], [1.75, 1.3, 1.15, 1.2]),
            curve([at(foot - .3, 4.5), at(11.6, 7.2), at(8.6, 9.0)], [1.05, .85, .9]),
            limb(at(foot, -1), at(foot, 1.0), 2.3, 2.1)]


legs = [each for a in (45, 135, 315) for each in leg(a)]
carve(d, [(union(*legs), "trim")], 0, 14, keep=True)
for a in (45, 135, 315):
    x, z = round(C + 14.9 * math.cos(math.radians(a))), round(C + 14.9 * math.sin(math.radians(a)))
    d.set(x, 5, z, "accent")
# And one from the tower
carve(d, [(curve([(7, 6.5, 7), (8, 7.6, 8), (9.2, 9.2, 9.2)], [1.0, .9, 1.0]), "trim")], 5, 10, keep=True)

# ---------------------------------------------------------------------------- The stair tower
for x, z in CELLS:
    if in_tower(x, z) and not (abs(x - TX) <= 2 and abs(z - TZ) <= 2):
        inside_house = r_of(x, z) <= 11
        for y in range(0, F4 + 1):
            side = abs(x - TX) == 3 and abs(z - TZ) <= 2 or abs(z - TZ) == 3
            middle = x == TX or z == TZ
            block = "trim" if y in (0, 1, 13, 14, 25, 26) and not inside_house else "accent" if middle and y % 8 != 4 else "wall"
            d.set(x, y, z, block)
    if in_tower(x, z):
        d.set(x, 0, z, "trim")
        for y in range(1, F4 + 1):
            if abs(x - TX) <= 2 and abs(z - TZ) <= 2:
                d.clear(x, y, z, x, y, z)
# Tall slits that climb with the stairs
for k, y in enumerate((3, 9, 17, 23, 29)):
    for dx, dz in ((-3, 0), (0, -3), (3, 0), (0, 3)):
        x, z = TX + dx, TZ + dz
        if r_of(x, z) > 12.4 or y > 27 or y < 10:
            if (y < 10 or (dx, dz) in ((-3, 0), (0, -3)) or y > 27) and not ((dx, dz) == (0, 3) and y < 6):
                d.box(x, y, z, x, y + 2, z, "magenta_stained_glass")
                for up, top in ((-1, True), (3, False)):
                    if 0 <= x + (dx > 0) - (dx < 0) < S:
                        free(x + (dx > 0) - (dx < 0), y + up, z + (dz > 0) - (dz < 0), slab("trim", top=top))
WIND = [(0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2)]
d.box(TX - 1, 0, TZ - 1, TX + 1, F4 + 3, TZ + 1, "accent")
for y in range(3, F4, 4):
    for dx, dz in ((1, 0), (-1, 0)) if y % 8 == 3 else ((0, 1), (0, -1)):
        d.set(TX + dx, y, TZ + dz, "lamp")
height, steps = 0, []                           # In halves; each step is half a block, but the landings are flat
for turn in range(5):
    for i in range(16):
        n = turn * 16 + i
        steps.append((WIND[i], height))
        landing = height in (F1 * 2, F2 * 2, F3 * 2) and i in (12, 13, 14, 15)
        if height < F4 * 2 and not landing:
            height += 1
    if height >= F4 * 2:
        break
for (dx, dz), h in steps:
    y = (h + 1) // 2
    if y:
        d.set(TX + dx, y, TZ + dz, "trim" if h % 2 == 0 else slab("trim"))
# Its door, and the ones upstairs
d.clear(TX, 1, TZ + 3, TX, 3, TZ + 3)
for x in (TX - 1, TX + 1):
    d.box(x, 1, TZ + 4, x, 4, TZ + 4, "trim")
d.box(TX - 1, 4, TZ + 4, TX + 1, 4, TZ + 4, "trim")
d.set(TX, 5, TZ + 4, "lamp")
d.set(TX, 6, TZ + 4, slab("trim"))
for x in (TX - 1, TX + 1):
    d.set(x, 5, TZ + 4, stairs("trim", "east" if x < TX else "west"))
for f in (F1, F2, F3):
    d.clear(TX + 3, f + 1, TZ + 1, TX + 3, f + 3, TZ + 2)
    d.box(TX + 3, f, TZ + 1, TX + 3, f, TZ + 2, "trim")
    d.box(TX + 3, f + 4, TZ + 1, TX + 3, f + 4, TZ + 2, "lamp" if f != F3 else "trim")

# The head of the tower opens like a bud
head = turned_on_lathe((TX + .5, 0, TZ + .5), [(28.6, 3.2), (30.4, 3.5), (32.2, 4.5), (33.4, 4.6)])
spire = turned_on_lathe((TX + .5, 0, TZ + .5), [(38.1, 4.6), (38.8, 3.6), (39.8, 2.5), (41.2, 1.5), (43, .8), (44.2, .4)])
carve(d, [(minus(head, brick((TX + .5, 31, TZ + .5), (2.5, 9, 2.5))), "trim")], 28, 33, keep=True)
carve(d, [(spire, "roof")], 38, 44)
for x, z in CELLS:
    dist = math.hypot(x - TX, z - TZ)
    if dist <= 4.3:
        within = max(abs(x - TX), abs(z - TZ)) <= 2
        if not within:
            d.set(x, F4, z, "trim")
        if 3.4 < dist:
            post = abs(abs(x - TX) - abs(z - TZ)) <= 1 or dist > 4.2
            for y in range(F4 + 1, F4 + 6):
                d.set(x, y, z, "trim" if post or y == F4 + 5 else "wall" if y == F4 + 1 else "purple_stained_glass" if y < F4 + 5 else "trim")
        else:
            d.clear(x, F4 + 1, z, x, F4 + 4, z)
d.box(TX - 1, F4, TZ - 1, TX + 1, F4, TZ + 1, "accent")
for x, z in ((0, 4), (8, 4), (4, 0), (4, 8)):   # Eaves that turn up on four sides
    side = towards(x, z, 4, 4)
    free(x, 38, z, stairs("roof", opposite(side)))


# ---------------------------------------------------------------------------- The pit, and the eye at the bottom of it
half_down = lambda a: min(10, max(0, math.ceil((180 - a) / 15)))       # Steps along its wall: from the west over the south to the east
for x, z in CELLS:
    p, a = pit_r(x, z), pit_a(x, z)
    if p <= PIT:
        d.dig(x, -4, z, x, 0, z)
        if p <= 1.6:
            top, under = "tinted_glass", "black_concrete"
        elif p <= 2.5:
            top, under = "magenta_stained_glass", "lamp" if (x + z) % 2 == 0 else "purple_concrete"
        elif p <= 3.5:
            top, under = "purple_stained_glass", "purple_concrete" if int(a / 22.5) % 2 else "black_concrete"
        else:
            top, under = "black_stained_glass" if p < 5.4 else "obsidian", "black_concrete"
        d.set(x, -5, z, top)
        d.set(x, -6, z, under)
        if p > 4.3 and 12 < a <= 188:
            h = half_down(a)
            if h < 10:
                for y in range(-4, 1):
                    if y * 2 <= -h:
                        d.set(x, y, z, "trim" if y * 2 < -h + 1 and h % 2 == 0 and y * 2 == -h else STONES)
                if h % 2:
                    d.set(x, -(h // 2), z, slab("trim"))
    elif p <= PIT + 1.3:
        for y in range(-5, 0):
            d.set(x, y, z, "lamp" if y == -3 and (a + 7.5) % 45 < 11 and 190 < a else "trim" if y == -1 else STONES)
SEATS = []
for x, z in CELLS:                              # The rail
    p, a = pit_r(x, z), pit_a(x, z)
    if PIT < p <= PIT + .75 and not 163 < a < 197:
        d.set(x, 1, z, "trim_wall")
for a in (40, 68, 208, 232, 256, 280, 304, 328):      # Seats that hang out over it
    x, z = round(PX + 5.4 * math.cos(math.radians(a))), round(PZ + 5.4 * math.sin(math.radians(a)))
    back = opposite(towards(x, z, PX, PZ))
    dx, dz = SIDES[back]
    d.set(x, 0, z, stairs("trim", back, top=True))
    d.set(x, 1, z, stairs("purpur", back))
    d.set(x + dx, 1, z + dz, "purpur_block")
    d.set(x + dx, 2, z + dz, slab("purpur"))

# ---------------------------------------------------------------------------- The instrument
tubes = [(tube([(2.2, 3.6), (3.9, 3.5), (5.1, 2.7), (6, 2.1), (24, 2.05), (24.6, 1.75), (29.4, 1.6), (30.2, 1.2), (30.9, .5)]), BARREL)]
tubes += [(tube([(y, r), (y + h, r)]), BAND) for y, h, r in ((2.2, 1, 3.95), (6, .9, 2.6), (12.2, .8, 2.5), (18.4, .8, 2.5), (22.4, 1, 2.6), (26.6, .9, 2.3), (29.2, .8, 2.0))]
tubes += [(tube([(3.6, 2.7), (4.3, 2.4)]), "magenta_stained_glass"), (tube([(4.3, 1.6), (5.3, 1.5)]), "lamp")]
bore = tube([(0, 2.75), (3.6, 2.7)])
carve(d, [(minus(shape, bore), stone) for shape, stone in tubes], 0, 32, only_full=("magenta_stained_glass", "lamp"))

# Ways through the floors
for x, z in CELLS:
    if math.hypot(x - 16, z - 13) <= 3.5 and "blackstone" in str(d.get(x, F1, z)) and not tubes[0][0](np.array(x + .5), np.array(F1 + .5), np.array(z + .5)) <= .3:
        d.clear(x, F1, z, x, F1, z)
    if math.hypot(x - 14, z - 13) <= 4.6 and d.get(x, F2, z) == "floor":
        d.clear(x, F2, z, x, F2, z)

PIVOT = (axis_x(24) - .5, 24)
frames = []
for z in (7.5, 19.5):                           # The cradle
    px = PIVOT[0] + .5
    frames += [limb((px - 3.6, 20.5, z), (px, 25, z), .8, .7), limb((px + 3.6, 20.5, z), (px, 25, z), .8, .7), limb((px - 2.3, 22.2, z), (px + 2.3, 22.2, z), .5)]
carve(d, [(union(*frames), "trim")], 21, 26, keep=True)
for z in list(range(6, 12)) + list(range(16, 22)):
    d.set(round(PIVOT[0]), 24, z, "purpur_pillar[axis=z]" if z not in (6, 21) else "gold_block")
for z in (10, 17):                              # Its two great wheels, and a small one that drives them
    cx, cy = round(PIVOT[0]), 24
    for x in range(cx - 6, cx + 7):
        for y in range(18, 31):
            far, a = math.hypot(x - cx, y - cy), math.degrees(math.atan2(y - cy, x - cx)) % 360
            tooth = 4.4 < far <= 5.3 and (a + 9) % 36 < 18
            if (3.3 < far <= 4.4 or tooth) and d.get(x, y, z) is None:
                d.set(x, y, z, "end_stone_bricks")
            elif far <= 3.3 and (x == cx or y == cy) and d.get(x, y, z) is None:
                d.set(x, y, z, "purpur_pillar[axis=" + ("y" if x == cx else "x") + "]")
    for x in range(cx + 5, cx + 9):
        for y in range(20, 24):
            if math.hypot(x - cx - 6.5, y - 21.5) < 1.7 and y > 20 and r_of(x, z) < 11:
                d.set(x, y, z, "purpur_block")
# Weights on a yoke at the upper end, to hold it in balance
top_x = axis_x(28)
for z in (13.5 - 4.6, 13.5 + 4.6):
    carve(d, [(limb((top_x, 28, 13.5), (top_x - .3, 28.4, z), .6), "trim"), (ball((top_x - .3, 28, z), 1.75), "obsidian")], 25, 31, keep=True, only_full=("obsidian",))
# And two more on chains from the dome
for x, z, low in ((19, 9, 24), (19, 17, 27)):
    y = low + 3
    while y < 36 and d.get(x, y, z) is None:
        d.set(x, y, z, "iron_chain[axis=y]")
        y += 1
    d.box(x, low, z, x, low + 2, z, "obsidian")
    for dx, dz in SIDES.values():
        d.set(x + dx, low + 1, z + dz, stairs("purpur", towards(x + dx, z + dz, x, z), top=True))
        d.set(x + dx, low + 2, z + dz, stairs("purpur", towards(x + dx, z + dz, x, z)))

# ---------------------------------------------------------------------------- Around the instrument: a rail, and seats that lean over it
def rail(cx, cz, y, r1, r2, seats, gap=lambda a: False):
    taken = set()
    for a in seats:
        x, z = round(cx + (r1 - .5) * math.cos(math.radians(a))), round(cz + (r1 - .5) * math.sin(math.radians(a)))
        back = opposite(towards(x, z, cx, cz))
        dx, dz = SIDES[back]
        if d.get(x, y + 1, z) is None and d.get(x, y, z) in (None, "floor"):
            d.set(x, y, z, stairs("purpur", back, top=True))
            d.set(x, y + 1, z, stairs("purpur", back))
            d.set(x + dx, y, z + dz, "floor")
            d.set(x + dx, y + 1, z + dz, "purpur_block")
            d.set(x + dx, y + 2, z + dz, "purpur_block")
            d.set(x + dx, y + 3, z + dz, slab("purpur"))
            taken.add((x + dx, z + dz))
    for x, z in CELLS:
        p, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx)) % 360
        if r1 < p <= r2 and (x, z) not in taken and not gap(a) and d.get(x, y, z) is not None:
            free(x, y + 1, z, "trim_wall")


rail(14, 13, F2, 4.6, 5.45, (18, 45, 135, 162, 198, 225, 315, 342))
rail(16, 13, F1, 3.5, 4.3, ())
for x, z in CELLS:                              # The walk in the dome, on brackets, and the place of the one who looks
    r = r_of(x, z)
    if x <= 8 and 11 <= z <= 15 and r <= 10.6 and r > 4.6:
        d.set(x, F3, z, "floor")
    elif (7.2 if not 195 < a_of(x, z) < 255 else 6.2) < r <= 11 and d.get(x, F3, z) is None:
        d.set(x, F3, z, "floor")
    elif r <= 7.2 and d.get(x, F3, z) == "floor":
        d.clear(x, F3, z, x, F3, z)
    if 7.2 < r <= 10.7 and (a_of(x, z) + 4) % 30 < 8 and not in_tower(x, z, 1):
        free(x, F3 - 1, z, stairs("trim", opposite(towards(x, z, C, C)), top=True))
for x, z in CELLS:
    if d.get(x, F3, z) == "floor" and any(d.get(x + dx, F3, z + dz) is None for dx, dz in SIDES.values()) and not in_tower(x, z, 1):
        free(x, F3 + 1, z, "trim_wall")
carve(d, [(limb((axis_x(28.4), 28.6, 13.5), (7.9, 28.5, 13.5), .8, .62), BARREL), (limb((8.4, 28.5, 13.5), (7.9, 28.5, 13.5), .9), BAND)], 27, 30, keep=True)
d.set(7, 28, 13, "end_rod[facing=west]")
d.set(5, 27, 13, stairs("purpur", "west"))
d.box(4, 27, 13, 4, 28, 13, "purpur_block")
d.set(4, 29, 13, slab("purpur"))
d.set(5, 27, 11, "purple_shulker_box[facing=up]")
d.set(5, 27, 15, "lamp")
d.set(5, 28, 15, "lectern[facing=east]")

# ---------------------------------------------------------------------------- Light in the dome and below the belly
for k in range(12):
    a = math.radians(30 * k)
    x, z = round(C + 10.4 * math.cos(a)), round(C + 10.4 * math.sin(a))
    if not in_tower(x, z, 1) and k != 3:
        d.set(x, 24, z, "lamp") if k % 2 else None
for k in range(12):
    a = math.radians(30 * k)
    for far, y in ((8.6, 10), (4.4, 8)):
        x, z = round(C + far * math.cos(a)), round(C + far * math.sin(a))
        if d.get(x, y, z) is not None and k % 2 == (y == 8) and not in_tower(x, z, 1):
            d.set(x, y, z, "lamp")
d.set(13, 5, 13, "end_rod[facing=down]")

# ---------------------------------------------------------------------------- The chart room: three cities in the floor
SEA, WHITE, CLAY, SUN, PLUM = "cyan_concrete", "smooth_quartz", "brown_terracotta", "orange_terracotta", "purple_terracotta"


def medallion(cx, cz, half, paint):
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            if math.hypot(x - cx, z - cz) <= half + .2 and r_of(x, z) <= 11:
                d.set(x, F1, z, paint(x - cx, z - cz, math.hypot(x - cx, z - cz)))


BITE = lambda dx, dz: math.hypot(dx - 2.9, dz - 2.9) <= 1.75
medallion(7, 13, 4.5, lambda dx, dz, p: "polished_blackstone" if BITE(dx, dz) else WHITE if 3.4 < p or 1.2 < p <= 2.3 else SEA if p > .5 else "quartz_pillar[axis=y]")
medallion(14, 6, 3.6, lambda dx, dz, p: CLAY if p > 2.5 else "black_terracotta" if p > 1.5 else SUN if p > .5 else "yellow_terracotta")
medallion(14, 20, 3.6, lambda dx, dz, p: ("black_concrete" if min(abs(dx), abs(dz)) < 1 and p > 2.5 or 1.5 < p <= 2.5 else PLUM) if p > 1.5 else WHITE)
for x, z in ((7, 13), (14, 6), (14, 20)):       # A needle in the middle of each
    d.set(x, F1 + 1, z, "end_rod[facing=up]")

# The watcher's office, behind a wall, in the east
for x, z in CELLS:
    if r_of(x, z) > 11:
        continue
    p = math.hypot(x - 16, z - 13)
    office = x >= 20 and 7 < z < 19
    if x >= 20 and z in (7, 19) or x == 20 and 7 <= z <= 19:
        d.box(x, F1 + 1, z, x, F2 - 1, z, lambda x, y, z: STONES if y != F1 + 4 else "purpur_block")
        if x == 20 and 10 <= z <= 14:
            d.box(x, F1 + 2, z, x, F1 + 3, z, "tinted_glass")
for z in (7, 19):
    d.clear(21, F1 + 1, z, 21, F1 + 3, z)
    d.set(21, F1, z, "purpur_block")
d.clear(20, F1 + 1, 16, 20, F1 + 3, 17)
d.set(20, F1 + 4, 17, "purpur_block")
for x, z in CELLS:                              # Purple carpet, and a window to look through at the ground
    if x > 20 and 7 < z < 19 and r_of(x, z) <= 11:
        d.set(x, F1, z, "purple_terracotta" if (x + z) % 2 else "magenta_glazed_terracotta[facing=north]")
for x, z in ((22, 12), (22, 13), (22, 14), (23, 13)):
    for y in range(10, F1 + 1):
        if d.get(x, y, z) is not None or y == F1:
            d.set(x, y, z, "magenta_stained_glass")
d.set(23, F1 + 1, 12, stairs("purpur", "north"))      # The chair leans over it
d.set(23, F1 + 1, 14, "purpur_block")
d.set(23, F1 + 2, 14, "purple_carpet")
for y in (1, 2, 3):                             # Books, shelves too high for us
    for z in (9, 10):
        d.set(23, F1 + y, z, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_5_occupied=true]")
d.set(22, F1 + 1, 8, "chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_2_occupied=true]")
d.box(22, F1 + 2, 8, 22, F1 + 4, 8, "bookshelf")
d.loot(21, F1 + 1, 8, "records", "south")
d.clear(21, F1 + 1, 7, 21, F1 + 3, 7)
d.loot(23, F1 + 1, 11, "records", "west")
d.clear(21, F1 + 1, 8, 21, F1 + 1, 8)
for z in (16, 17, 18):                          # A narrow bed
    d.set(22, F1 + 1, z, "smooth_quartz_slab[type=bottom]" if z < 18 else "white_wool")
    if z < 18:
        d.set(22, F1 + 1, z, "purple_wool")
d.set(22, F1 + 2, 18, "white_carpet")
d.set(23, F1 + 1, 16, "black_shulker_box[facing=up]")
d.set(23, F1 + 2, 16, "lamp")
d.set(21, F1 + 4, 13, "lamp")
d.set(21, F1 + 5, 13, "purpur_pillar[axis=y]")
# A hatch by the wall, into the belly
d.box(21, 11, 16, 21, 13, 16, STONES)
for y in range(11, F1):
    d.set(20, y, 16, "ladder[facing=west]")
d.set(20, F1, 16, "ladder[facing=west]")
d.set(20, F1 + 1, 16, "crimson_trapdoor[facing=east,half=bottom,open=false]")
d.set(21, F1, 16, "purpur_block")

# Racks with rolled charts, a table higher than our waist, and lamps
def rack(x, z, side):
    d.set(x, F1 + 1, z, "purpur_block")
    for y in (2, 3):
        d.set(x, F1 + y, z, "chiseled_bookshelf[facing=" + side + ",slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]" if (x + y + z) % 2 else "stripped_birch_log[axis=" + ("x" if side in ("east", "west") else "z") + "]")
    d.set(x, F1 + 4, z, slab("purpur"))


for x, z in CELLS:
    r, a = r_of(x, z), a_of(x, z)
    if 10 < r <= 11 and x < 20 and not in_tower(x, z, 1) and (112 < a < 158 or 292 < a < 312 or 60 < a < 70) and any(r_of(x + dx, z + dz) <= 10 for dx, dz in SIDES.values()):
        if d.get(x, F1 + 1, z) is None:
            rack(x, z, towards(x, z, C, C))
for x in range(7, 10):
    for z in (19, 20):
        d.set(x, F1 + 1, z, "purpur_pillar[axis=y]" if (x, z) in ((7, 19), (9, 20)) else None)
        d.set(x, F1 + 2, z, "purpur_slab[type=top]")
d.set(8, F1 + 3, 19, "cyan_carpet")
d.set(9, F1 + 3, 20, "white_carpet")
d.set(7, F1 + 3, 20, "lightning_rod[facing=east]")
for x, z in ((10, 9), (10, 17), (18, 8), (18, 18), (4, 13), (13, 3), (13, 23)):
    d.set(x, F2 - 1, z, "lamp")
for x, z in ((11, 10), (11, 16)):
    d.box(x, F1 + 1, z, x, F1 + 4, z, "purpur_pillar[axis=y]")
    d.set(x, F2 - 1, z, "lamp")

# The belly: spare glass, stores, and what somebody keeps down here for himself
d.box(9, 11, 9, 9, 13, 9, "purpur_pillar[axis=y]")
d.box(9, 11, 17, 9, 13, 17, "purpur_pillar[axis=y]")
for x, z in ((7, 10), (8, 9)):
    d.set(x, 11, z, "gray_shulker_box[facing=up]")
d.set(12, 11, 7, "purple_stained_glass")
d.set(12, 12, 7, "purple_stained_glass")
d.set(13, 11, 7, "magenta_stained_glass")
d.set(14, 11, 7, "obsidian")
d.box(5, 11, 13, 6, 11, 13, "purpur_block")
d.set(6, 12, 13, "sand")
d.set(6, 13, 13, "glass")
for z in (12, 14):
    d.set(6, 12, z, "glass")
d.set(7, 12, 13, "glass")
d.set(6, 11, 12, "purpur_block")
d.set(6, 11, 14, "purpur_block")
d.set(7, 11, 13, stairs("purpur", "west", top=True))
d.set(9, 11, 13, stairs("purpur", "east"))
d.loot(8, 11, 16, "vault", "north")
d.set(12, F1, 13, "lamp")
d.set(9, F1, 18, "lamp")
d.set(9, F1, 9, "lamp")
d.life(12, 11, 17, "shulker")

# Beside the instrument: the winch, tools, tall lamps
for x in (6, 8):
    d.box(x, F2 + 1, 19, x, F2 + 2, 19, "trim_wall")
d.box(7, F2 + 2, 19, 7, F2 + 2, 19, "purpur_pillar[axis=x]")
d.set(5, F2 + 2, 19, "end_stone_brick_wall")
d.set(9, F2 + 2, 19, "lightning_rod[facing=east]")
d.loot(18, F2 + 1, 21, "workshop", "north")
d.set(17, F2 + 1, 21, "magenta_shulker_box[facing=up]")
d.set(19, F2 + 1, 20, "purpur_block")
d.set(19, F2 + 2, 20, "decorated_pot[facing=north]")
for x, z in ((6, 9), (20, 8), (20, 18), (5, 17), (16, 4), (10, 22)):
    d.box(x, F2 + 1, z, x, F2 + 2, z, "trim_wall")
    d.set(x, F2 + 3, z, "lamp")
for x, z in ((21, 11), (21, 15)):               # Tall desks to write on, standing
    d.set(x, F2 + 1, z, "purpur_pillar[axis=y]")
    d.set(x, F2 + 2, z, "lectern[facing=east]")
d.life(9, F2 + 1, 3, "shulker")

# The room in the head of the tower: one small glass, over the sill, at the island below
for dx, dz in WIND[:8]:
    d.set(TX + dx, F4, TZ + dz, "trim")
d.set(TX - 2, F4 + 1, TZ - 2, "purple_shulker_box[facing=up]")
d.set(TX, F4 + 1, TZ, "end_stone_brick_wall")
d.set(TX, F4 + 2, TZ, "lamp")
d.loot(TX - 1, F4 + 1, TZ - 2, "hall", "south")
d.clear(TX, F4 + 1, TZ - 2, TX, F4 + 1, TZ - 2)
d.set(TX - 2, F4 + 1, TZ + 1, stairs("purpur", "east"))
d.set(TX, F4 + 1, TZ + 2, "end_stone_brick_wall")
d.set(TX, F4 + 2, TZ + 2, "waxed_lightning_rod[facing=down]")

# ---------------------------------------------------------------------------- Beside the door below, for guests, and lamps around the square
d.box(TX + 3, 1, TZ + 5, TX + 3, 2, TZ + 5, "trim_wall")
d.set(TX + 3, 3, TZ + 5, "carved_pumpkin[facing=south]")
d.set(TX + 4, 1, TZ + 4, "carved_pumpkin[facing=east]")
d.set(TX - 2, 1, TZ + 4, "water_cauldron[level=2]")
d.set(TX - 2, 2, TZ + 4, "cherry_trapdoor[facing=south,half=bottom,open=false]")
for x, z in ((9, 24), (17, 24), (2, 17), (13, 1)):
    d.set(x, 1, z, "trim")
    d.box(x, 2, z, x, 3, z, "trim_wall")
    d.set(x, 4, z, "lamp")
    d.set(x, 5, z, slab("trim"))
for x, z in ((1, 20), (1, 25), (25, 1), (20, 25), (25, 25)):
    if d.get(x, 1, z) is None:
        d.set(x, 0, z, "end_stone")
        d.box(x, 1, z, x, 2, z, "chorus_plant[up=true,down=true]")
        d.set(x, 3, z, "chorus_flower[age=5]")
d.save()
