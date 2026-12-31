"""Where crystals were grown, cut and tuned. The house itself is cut like a stone, with six leaning sides.

  Middle  the cutting hall, open at the top, because the stone in it is far too tall: rough at the foot, already cut and clear above
  Arms    three of metal, which reach over the roof and still hold it
  Walls   racks with finished stones, one colour to each side, and a gallery where they were tried for their sound
  Below   the growing hall, with its vats in a row from seed to full size, and a crack behind the largest
  Yard    two tuning forks as tall as houses, vats for the longest kinds, and the one that split
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../monuments"))
from kit import Design, slab, stairs
from sculpt import block, both, carve, curve, frame, half_space, limb, np, union

S = 27
d = Design("crystal_works", "Crystal works", type="inner", size=S, world="deep")
C, M = 13, 13.5
COPPER, METAL, GRATE = "waxed_cut_copper", "waxed_copper_block", "waxed_copper_grate"
LIGHT, PEARL = "sea_lantern", "pearlescent_froglight"
CLEAR, WHITE = "light_blue_stained_glass", "white_stained_glass"
GALLERY = 6


def six(dx, dz):
    """Distance from the middle to the side of a hexagon with flat sides to the north and south."""
    return np.maximum(np.abs(dz), np.abs(dx) * math.cos(math.pi / 6) + np.abs(dz) / 2)


def side(dx, dz):
    """Which of the six sides this lies on, and how near it is to a corner: 0 in the middle, 1 at the corner."""
    a = (np.arctan2(dx, dz) / (2 * np.pi) * 6 + .5) % 6
    return a.astype(int) if hasattr(a, "astype") else int(a), np.abs(a % 1 - .5) * 2


def spot(r, turn):
    return int(math.floor(M + r * math.sin(turn * 2 * math.pi))), int(math.floor(M + r * math.cos(turn * 2 * math.pi)))


# ---------------------------------------------------------------------------- The house

WIDE = ((0, 9.6), (1, 9.5), (8, 8.5), (8.01, 9.3), (9, 9.3), (9.01, 8.4), (14, 5.6), (14.01, 0))


def wide(y):
    return np.interp(y, [h for h, _ in WIDE], [r for _, r in WIDE])


def shell(x, y, z):
    h = six(x - M, z - M)
    return np.maximum.reduce([h - wide(y), np.minimum(8.5, wide(np.clip(y, 0, 13.9))) - 1.3 - h, y - 14])


def corners(x, y, z):
    _, near = side(x - M, z - M)
    h = six(x - M, z - M)
    return np.maximum(shell(x, y, z), (1 - near) * h * .577 - .8)


def panes(x, y, z):
    """Every other side of the roof is glass."""
    which, near = side(x - M, z - M)
    return np.maximum.reduce([shell(x, y, z), 9 - y, y - 13, np.where(which % 2 == 0, -1., 1.)])


def rim(x, y, z):
    return np.maximum(shell(x, y, z), np.minimum(np.maximum(7.95 - y, y - 9.05), 13 - y))


# ---------------------------------------------------------------------------- The stone

FOOT = np.array((M - 1.2, 0, M + .8))
AXIS = np.array((.17, 1, -.11))
UP, SIDEWAYS, ACROSS = frame(AXIS, (0, 0, 1))


def local(x, y, z):
    p = [x - FOOT[0], y - FOOT[1], z - FOOT[2]]
    return [p[0] * a[0] + p[1] * a[1] + p[2] * a[2] for a in (UP, SIDEWAYS, ACROSS)]


def rough(x, y, z):
    u, v, w = local(x, y, z)
    bumps = .45 * np.sin(1.3 * v + .9 * u) + .4 * np.sin(1.1 * w - .7 * u + 2) + .3 * np.sin(1.9 * u + v)
    return np.maximum.reduce([np.hypot(v, w) - np.interp(u, (4, 5, 7, 10, 13, 16), (.3, 1.7, 3.1, 3.7, 3.6, 3.2)) - bumps * .7, 4 - u, u - 13.2 - .8 * np.sin(1.2 * v) - .35 * w])


def cut(shrink=0.0):
    def field(x, y, z):
        u, v, w = local(x, y, z)
        return np.maximum(six(v, w) - np.interp(u, (0, 21, 29.5), (3.35, 3.35, .2)) + shrink, np.maximum(u - 29.5 + shrink * 1.5, 9 - u))
    return field


def facet(which):
    def field(x, y, z):
        u, v, w = local(x, y, z)
        return np.maximum(cut()(x, y, z), np.where(side(v, w)[0] % 2 == which, -1., 1.))
    return field


def crust(low):
    return lambda x, y, z: np.maximum(rough(x, y, z), low - local(x, y, z)[0] - .7 * np.sin(1.7 * local(x, y, z)[1] + 1.1 * local(x, y, z)[2]))


def veins(x, y, z):
    u, v, w = local(x, y, z)
    return np.maximum(rough(x, y, z), np.abs(np.sin(.8 * u + 1.1 * v) + np.sin(.9 * w - .6 * u)) - .28)


def grip(turn):
    """Smaller arms, from the floor of the hall to the lowest part of the stone."""
    s, c = math.sin(turn * 2 * math.pi), math.cos(turn * 2 * math.pi)
    return curve([(M + s * r, y, M + c * r) for r, y in ((4.6, .5), (5.0, 3.5), (4.2, 5.8), (2.7, 6.6))], [.7, .6, .55, .45])


def arm(leg):
    """A square leg outside the house, a bow over the roof, and two fingers around the stone."""
    foot = np.array(leg)
    out = (foot - M) / np.linalg.norm(foot - M)
    far = np.linalg.norm(foot - M)
    axis = FOOT + UP * 16

    def p(r, y, pull=0):
        return (M + r * out[0]) * (1 - pull) + axis[0] * pull, y, (M + r * out[1]) * (1 - pull) + axis[2] * pull
    return union(block((leg[0], 4.5, leg[1]), (1, 4.6, 1)), curve([p(far, 8), p(far - .1, 11), p(far - 2.6, 15.6), p(6, 17.4)], [.95, .85, .75, .8]),
                 curve([p(6, 17.4), p(4.4, 16.8, .5), p(4.2, 15, .6)], [.9, .8, .55]),
                 curve([p(6, 17.4), p(5.2, 19, .3), p(4.4, 20.2, .7)], [.9, .7, .45]))


ARMS = ((26, 14), (7, 24), (7, 3))
parts = [(shell, "wall"), (lambda *p: np.maximum(shell(*p), 9 - p[1]), "roof"), (panes, "cyan_stained_glass"), (rim, "trim"), (corners, "trim"),
         (rough, "smooth_basalt"), (veins, "amethyst_block"), (crust(9.4), "calcite"), (crust(10.4), "amethyst_block"),
         (facet(0), CLEAR), (facet(1), WHITE), (cut(.95), "blue_ice"), (cut(2.4), LIGHT)]
carve(d, parts, 1, 30, only_full=("wall", "cyan_stained_glass", "smooth_basalt", "calcite", "amethyst_block", CLEAR, WHITE, "blue_ice", LIGHT))
carve(d, [(union(*map(arm, ARMS), *map(grip, (.08, .42, .75))), COPPER)], 1, 27)


# ---------------------------------------------------------------------------- Floors, doors and windows

for x in range(S):
    for z in range(S):
        dx, dz = x - C, z - C
        h = float(six(np.array(dx), np.array(dz)))
        _, near = side(np.array(float(dx)), np.array(float(dz) + .001))
        d.set(x, 0, z, LIGHT if h < 1.2 else "white_stained_glass" if h < 2.2 else "floor" if h < 4.6 else METAL if h < 5.6 else "floor" if h < 8.4 else "foundation" if h < 9.7
              else "paving_2" if 11 < h < 12 or near > .93 else "paving")

for z, out in ((22, 1), (4, -1)):                                  # A door on each flat side, cut like the house
    for x in range(10, 17):
        for y in range(1, 7):
            edge = abs(x - C) + max(0, y - 3)
            if edge <= 1.5 or edge < 2.5 and y >= 3 and abs(x - C) < 2:
                d.clear(x, y, z - 2, x, y, z + 2)
            elif edge <= 3 and y <= 5:
                d.set(x, y, z + (out if y < 5 else 0), "trim")
    d.set(C, 5, z + out, LIGHT)
WINDOWS = {1: CLEAR, 2: "magenta_stained_glass", 4: WHITE, 5: "pink_stained_glass"}
for x in range(S):                                                 # A long slit in the four other sides, low band and all
    for z in range(S):
        which, near = side(np.array(x + .5 - M), np.array(z + .5 - M))
        for y in range(1, 8):
            if d.get(x, y, z) == "wall":
                if int(which) in WINDOWS and near < .16 and 5 <= y <= 7:
                    d.set(x, y, z, WINDOWS[int(which)])
                elif y == 1:
                    d.set(x, y, z, "accent")
                elif y == 4 and int(which) not in (0, 3):
                    d.set(x, y, z, LIGHT if near > .5 and (x + z) % 3 == 0 else "accent")

# ---------------------------------------------------------------------------- The gallery and its stair

for x in range(S):
    for z in range(S):
        h = float(six(np.array(x + .5 - M), np.array(z + .5 - M)))
        which, near = side(np.array(x + .5 - M), np.array(z + .5 - M))
        if int(which) in (2, 3, 4) and 5.6 < h < 7.9 and d.get(x, GALLERY, z) is None:
            d.set(x, GALLERY, z, "trim" if h < 6.6 else "floor")
            if h < 6.6 and (x, z) not in ((18, 10), (19, 10), (19, 11)) and abs(x - C) > 1:
                d.set(x, GALLERY + 1, z, "waxed_copper_bars")
d.flight(18, 1, 16, "north", 6, 2, "trim", "trim")
for n, x in enumerate(range(9, 18)):                               # Forks from high to low, and what they were struck against
    if x != C:
        d.set(x, GALLERY + 1, 6, "waxed_chiseled_copper" if x % 2 else GRATE)
        d.set(x, GALLERY + 2, 6, "waxed_lightning_rod[facing=up]" if x % 2 else "amethyst_cluster[facing=up]")
d.loot(C, GALLERY + 1, 6, "records", "south")

# ---------------------------------------------------------------------------- The cutting hall

RACKS = {1: ("light_blue_stained_glass", "blue_ice", "packed_ice"), 2: ("purple_stained_glass", "amethyst_block", "magenta_stained_glass"),
         4: ("white_stained_glass", "sea_lantern", "smooth_quartz"), 5: ("pink_stained_glass", "pearlescent_froglight", "red_stained_glass")}
for x in range(S):
    for z in range(S):
        h = float(six(np.array(x + .5 - M), np.array(z + .5 - M)))
        which, near = side(np.array(x + .5 - M), np.array(z + .5 - M))
        which = int(which)
        if which in RACKS and 7.05 < h < 9 and near < .62 and d.get(x, 1, z) is None:
            d.set(x, 1, z, "trim")
            gems = RACKS[which]
            for y in (2, 4):
                pick = (x * 5 + z * 3 + y) % 7
                if d.get(x, y, z) is None:
                    d.set(x, y, z, gems[pick] if pick < 3 else None if pick == 3 else gems[pick % 2])
            if d.get(x, 3, z) is None:
                d.set(x, 3, z, GRATE)
for turn in (.16, .3, .65):                                         # Lances of light, still set to the next cut
    x, z = spot(6.1, turn)
    if d.get(x, 1, z) is None:
        d.box(x, 1, z, x, 2, z, METAL)
        d.set(x, 3, z, "waxed_chiseled_copper")
        d.set(x, 4, z, "end_rod[facing=up]")
for x, z in ((8, 19), (9, 19), (10, 19)):                          # The bench of the last cutter
    d.set(x, 1, z, slab("trim", top=True) if x != 9 else "stonecutter[facing=south]")
d.set(8, 2, 19, "amethyst_cluster[facing=up]")
d.set(10, 2, 19, CLEAR)
d.loot(11, 1, 19, "workshop", "north")
for x, z in ((8, 12), (8, 16), (11, 18), (17, 18), (16, 9), (10, 9)):   # What fell off
    if d.get(x, 1, z) is None:
        d.set(x, 1, z, "large_amethyst_bud[facing=up]" if x % 2 else "amethyst_cluster[facing=up]")
d.life(13, 4, 19, "guardian")

# ---------------------------------------------------------------------------- The growing hall

LOW, TOP = -11, -2
for x in range(S):
    for z in range(S):
        h = float(six(np.array(x + .5 - M), np.array(z + .5 - M)))
        for y in range(LOW, 0):
            r = h + .35 * math.sin(x * 1.3 + y) + .35 * math.sin(z * 1.7 - y * .8) + .28 * max(0, y + 5) ** 1.3
            if LOW < y < TOP and r < 8:
                d.set(x, y, z, "water")
            elif r < 9.2 or y in (LOW, TOP, -1) and h < 9:
                d.set(x, y, z, "smooth_basalt" if y > TOP else "amethyst_block" if r < 8.6 and (x * 7 + y * 5 + z * 3) % 5 < 2 else "calcite")
        if h < 7.9:
            d.set(x, LOW, z, METAL if 2.5 < h < 3.5 else LIGHT if h < .8 else "floor" if h < 7 else "accent")

root = curve([(12.4, -1, 14.2), (12.9, -3.5, 14), (13.5, -7.4, 13.6)], [3.0, 1.9, .3])      # The stone upstairs began here
carve(d, [(root, "smooth_basalt"), (lambda x, y, z: root(x, y, z) + .8, "amethyst_block")], -8, -2, only_full=("smooth_basalt", "amethyst_block"))

STAGES = {(17, 17): 1, (17, 9): 3, (9, 9): 5, (9, 17): 0}
for (cx, cz), grown_ in STAGES.items():
    d.cylinder(cx, LOW + 1, cz, 2.3, LOW + 1, METAL)
    d.cylinder(cx, LOW + 2, cz, 2.3, -5, "light_blue_stained_glass" if grown_ else "tinted_glass", inner=1.5)
    d.cylinder(cx, -4, cz, 2.3, -4, COPPER, inner=1.5)
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        d.box(cx + dx, -3, cz + dz, cx + dx, -3, cz + dz, "waxed_copper_bars")
    d.set(cx, LOW + 1, cz, LIGHT)
    if grown_:
        for up in range(grown_):
            d.set(cx, LOW + 2 + up, cz, "amethyst_block")
        d.set(cx, LOW + 2 + grown_, cz, "amethyst_cluster[facing=up]")
        for dx, dz, face in ((1, 0, "east"), (-1, 0, "west"), (0, 1, "south"), (0, -1, "north")):
            for up in range(grown_):
                if up < grown_ - 2:
                    d.set(cx + dx, LOW + 2 + up, cz + dz, "amethyst_block")
                elif (up + dx) % 2:
                    d.set(cx + dx, LOW + 2 + up, cz + dz, f"amethyst_cluster[facing={face}]")

# The largest vat stands in the north wall. Its glass broke, and the wall behind it
d.dig(10, LOW + 2, 5, 16, -4, 6)
d.cylinder(C, LOW + 1, 5, 2.9, LOW + 1, METAL)
for x in range(9, 18):
    for z in range(1, 9):
        r = math.hypot(x - C, z - 5)
        for y in range(LOW + 2, -3):
            if r <= 1.9:
                d.set(x, y, z, "water")
            elif r <= 2.9:
                d.set(x, y, z, "light_blue_stained_glass" if z >= 5 else "calcite")
        if r <= 2.9:
            d.set(x, -3, z, COPPER if r > 1.9 else LIGHT)
for x, y in ((13, -9), (13, -8), (13, -7), (14, -7), (14, -6), (14, -8), (13, -6), (15, -5)):
    d.dig(x, y, 7, x, y, 8)
d.set(12, LOW + 2, 5, "large_amethyst_bud[facing=up]")
for x in range(9, 18):                                             # A hollow in the rock, all crystal
    for y in range(LOW, -4):
        for z in range(0, 4):
            r = math.dist((x, y * 1.1, z * 1.3), (13.6, -8 * 1.1, 1.6 * 1.3))
            if r < 1.7:
                d.set(x, y, z, "water")
            elif r < 3.0 and d.get(x, y, z) != "water" and z < 3:
                d.set(x, y, z, "amethyst_block")
d.dig(13, -9, 2, 13, -7, 3)
d.dig(14, -8, 2, 14, -8, 3)
d.set(14, -10, 1, LIGHT)
d.loot(14, -9, 1, "vault", "south")
d.life(13, -9, 13, "guardian")

d.dig(19, TOP, 12, 21, 0, 14)                                      # The lift, whose plate stayed below, and a ladder
d.dig(5, TOP, 12, 7, 0, 14)
d.box(19, LOW + 1, 12, 20, LOW + 1, 14, GRATE)
for z in (12, 14):
    d.box(20, LOW + 2, z, 20, -3, z, "waxed_lightning_rod[facing=up]")
for y in range(LOW + 1, 1):
    d.set(5, y, 13, "ladder[facing=east]") if d.get(4, y, 13) not in (None, "water") else None

# ---------------------------------------------------------------------------- The yard

def fork(cx, cz, along, tall, wide_):
    a = (1, 0) if along == "x" else (0, 1)
    c = (cx + .5, cz + .5)

    def p(off, y):
        return c[0] + a[0] * off, y, c[1] + a[1] * off
    d.cylinder(cx, 1, cz, 2.3, 1, "trim")
    d.cylinder(cx, 2, cz, 1.5, 2, COPPER)
    d.set(cx, 1, cz + 2, LIGHT)
    d.set(cx, 1, cz - 2, LIGHT)
    carve(d, [(union(limb(p(0, 2), p(0, 5.5), .62), curve([p(-wide_, 9), p(-wide_ * .85, 7), p(0, 5.5), p(wide_ * .85, 7), p(wide_, 9)], [.6] * 5),
                     limb(p(-wide_, 9), p(-wide_, tall), .6), limb(p(wide_, 9), p(wide_, tall), .6)), COPPER)], 2, tall)


fork(22, 23, "x", 17, 2)
fork(22, 4, "z", 13, 2)

for (cx, cz), tall in (((4, 6), 11), ((2, 2), 7)):     # Two vats in the open, for the longest kinds
    if tall:
        d.cylinder(cx, 1, cz, 1.5, 1, METAL)
        d.cylinder(cx, 2, cz, 1.5, tall, "light_blue_stained_glass", inner=.5)
        d.cylinder(cx, tall + 1, cz, 1.5, tall + 1, COPPER, inner=.5)
        d.box(cx, 2, cz, cx, tall - 2, cz, "amethyst_block" if tall > 8 else "blue_ice")
        d.set(cx, 1, cz, LIGHT)
        d.set(cx, tall - 1, cz, "amethyst_cluster[facing=up]")

# The one that split: two halves that lean apart, dark inside, one of them broken off short
for lean, sign, high in ((-.2, -1, 10.5), (.16, 1, 7)):
    foot = np.array((3.6 + sign * .7, 0, 21.6))
    up, across, deep = frame(np.array((lean, 1, .05)), (0, 0, 1))

    def half(x, y, z, foot=foot, up=up, sign=sign, high=high):
        u = (x - foot[0]) * up[0] + (y - foot[1]) * up[1] + (z - foot[2]) * up[2]
        v = x - foot[0] - up[0] * u
        w = z - foot[2] - up[2] * u
        jag = .35 * np.sin(2.1 * y + 1.3 * z)
        top = u - high if sign < 0 else u - high - .9 * w - .5 * np.sin(3 * x)
        return np.maximum.reduce([six(w, v) - np.interp(u, (0, 6.5, 10.5), (2.5, 2.4, .3)), -(v * sign) + jag, top])
    carve(d, [(half, "purple_stained_glass"), (lambda x, y, z: half(x, y, z) + .75, "amethyst_block")], 1, 12, only_full=("purple_stained_glass", "amethyst_block"))
d.clear(3, 1, 21, 3, 3, 22)
d.set(3, 0, 22, "crying_obsidian")
d.loot(3, 1, 21, "temple", "south")
for x, z in ((7, 21), (6, 24), (1, 25), (5, 25), (3, 25)):
    if d.get(x, 1, z) is None:
        d.set(x, 1, z, "amethyst_cluster[facing=up]" if x % 2 else "purple_stained_glass")

d.save()
