"""Shared by everything on the power line: steel lattice, arms that can be walked, insulators.

The six wires are numbered from west to east, 0 to 5, and keep their places on every mast: 0 and 5 are the outermost, 1 and 4 hang from the
upper arm, 2 and 3 are the innermost and hang low. So they never cross, whatever stands next to what.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import SIDES, log, opposite, slab, stairs

STEEL, GREY, WHITE, BLUE = "light_gray_concrete", "gray_concrete", "white_concrete", "light_blue_concrete"
LAMP, BARS, CHAIN = "redstone_lamp", "iron_bars", "iron_chain[axis=y]"
CONCRETE = "smooth_stone"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
ROD = "lightning_rod[facing=up]"
CLAY = "brown_terracotta"
DISC = "granite_wall"


def plate(side):
    """A sheet of lattice that closes this side of its block."""
    return f"iron_trapdoor[facing={opposite(side)},half=bottom,open=true]"


def between(points, y):
    """The value at this height on a line through (height, value) points."""
    for (a, p), (b, q) in zip(points, points[1:]):
        if a <= y <= b:
            return p + (q - p) * (y - a) / (b - a)
    return points[-1][1] if y > points[-1][0] else points[0][1]


def lattice(d, cx, cz, profile, top, panels, leg=STEEL, upper=None, upper_from=999, ring=STEEL, rings=True):
    """Four legs that lean in as `profile` says, with crossed lattice between the heights in `panels`. Returns half the width at each height."""
    half = {y: round(between(profile, y)) for y in range(1, top + 1)}
    for y, k in half.items():
        block = upper if upper and y >= upper_from else leg
        for sx in (-1, 1):
            for sz in (-1, 1):
                d.set(cx + sx * k, y, cz + sz * k, block)
                if half.get(y + 1, k) != k:                       # Where a leg steps in, both halves of the joint
                    d.set(cx + sx * half[y + 1], y, cz + sz * half[y + 1], block)
    for a, b in zip(panels, panels[1:]):
        wide, narrow = between(profile, a), between(profile, b)
        for y in range(a, b):
            t = (y - a) / (b - a)
            for turn in (1, -1):
                u = round(turn * (-wide + (wide + narrow) * t))
                if abs(u) < half[y]:
                    brace(d, cx, cz, half[y], u, y)
        if rings and ring:
            for u in range(-half[b] + 1, half[b]):
                for s in (-1, 1):
                    d.set(cx + u, b, cz + s * half[b], ring)
                    d.set(cx + s * half[b], b, cz + u, ring)
    return half


def brace(d, cx, cz, k, u, y):
    """The same plate on all four faces, `u` off their middle."""
    for side, (dx, dz) in SIDES.items():
        at = (cx + dx * k, y, cz + u) if dx else (cx + u, y, cz + dz * k)
        if d.get(*at) is None:
            d.set(*at, plate(side))


def insulator(d, x, y, z, length=3, number=None, facing=None):
    """Hangs down from just below layer y; the wire is fixed to its lowest block."""
    for i in range(1, length + 1):
        d.set(x, y - i, z, CHAIN if i == 1 and length > 2 else CLAY if i < length else DISC)
    if number is not None:
        d.mark(x, y - length, z, "wire", facing, number)


def arm(d, cx, cz, y, reach, rise=3, root=1, deep=1, steel=STEEL, skip=()):
    """Arms to the west and the east, a walk of grating between two lattice trusses that run out to a point. They start at `root`."""
    for s in (-1, 1):
        if s in skip:
            continue
        for a in range(root, reach + 1):
            x = cx + s * a
            k = deep if a <= reach - 2 else 0
            if k:
                d.box(x, y, cz - k + 1, x, y, cz + k - 1, GRATE)
                high = max(1, round(rise * (reach - a) / (reach - root)))
                for z, side in ((cz - k, "north"), (cz + k, "south")):
                    d.set(x, y, z, steel)
                    for up in range(1, high + 1):
                        if d.get(x, y + up, z) is None:
                            d.set(x, y + up, z, plate(side))
            else:
                d.set(x, y, cz, steel)


def climb(d, x, z, y1, y2, side="north"):
    """A ladder on a narrow strip of plate. `side` is where the strip stands; one climbs on the other side of it."""
    dx, dz = SIDES[side]
    for y in range(y1, y2 + 1):
        d.set(x, y, z, f"ladder[facing={opposite(side)}]")
        behind = d.get(x + dx, y, z + dz)
        if behind is None or behind.startswith("iron_trapdoor"):
            d.set(x + dx, y, z + dz, plate(opposite(side)))


def deck(d, x1, z1, x2, z2, y, holes=()):
    """Grating to stand on, wherever nothing else is."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x, z) not in holes and d.get(x, y, z) is None:
                d.set(x, y, z, GRATE)


def rail(d, x1, z1, x2, z2, y, gaps=()):
    """Lattice at hip height round the inside of this rectangle."""
    for x in range(x1, x2 + 1):
        for z, side in ((z1, "north"), (z2, "south")):
            if (x, z) not in gaps and d.get(x, y, z) is None:
                d.set(x, y, z, plate(side))
    for z in range(z1, z2 + 1):
        for x, side in ((x1, "west"), (x2, "east")):
            if (x, z) not in gaps and d.get(x, y, z) is None:
                d.set(x, y, z, plate(side))


def feet(d, cx, cz, k, wide=1):
    """Four separate concrete blocks, one for each leg."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = cx + sx * k, cz + sz * k
            d.box(x - wide, 0, z - wide, x + wide, 0, z + wide, CONCRETE)
            for a in range(-wide, wide + 1):
                for b in range(-wide, wide + 1):
                    if max(abs(a), abs(b)) == wide:
                        d.set(x + a, 1, z + b, slab(CONCRETE) if a and b else stairs("andesite", "west" if a > 0 else "east" if a else "north" if b > 0 else "south"))
            d.box(x - wide + 1, 1, z - wide + 1, x + wide - 1, 1, z + wide - 1, CONCRETE)


# ------------------------------------------------------------------------------------------------ For the yards

POST = "andesite_wall"
TUBE = "diorite_wall"
LID = slab("smooth_stone", top=True)


def column(d, x, z, top, ladder=True):
    """A leg of a portal: three wide, lattice on all sides, hollow, perhaps with a ladder in it. One gets in from the south."""
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, CONCRETE)
    for y in range(1, top + 1):
        for sx in (-1, 1):
            for sz in (-1, 1):
                d.set(x + sx, y, z + sz, CONCRETE if y == 1 else POST)
        for side, (dx, dz) in SIDES.items():
            if y > 2 and (y % 2 == (0 if dx else 1)):
                d.set(x + dx, y, z + dz, plate(side))
    if ladder:
        climb(d, x, z, 1, top + 1)


def high_walk(d, cells, y, legs=(), steel=STEEL):
    """Girders with a walk of grating inside. `cells` is the walk; steel and lattice follow on both sides of it. Ladders in `legs` come up through it."""
    cells = set(cells)
    for x, z in cells:
        if not (d.get(x, y, z) or "").startswith("ladder"):
            d.set(x, y, z, GRATE)
        for up in (1, 2):
            if not (d.get(x, y + up, z) or "").startswith("ladder"):
                d.clear(x, y + up, z, x, y + up, z)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                at = (x + dx, z + dz)
                if at in cells or not (0 <= at[0] < d.size and 0 <= at[1] < d.size):
                    continue
                d.set(at[0], y, at[1], steel)
                if not (dx and dz):
                    side = next(s for s, v in SIDES.items() if v == (dx, dz))
                    d.set(at[0], y + 1, at[1], plate(side))
    for x, z in legs:
        for sx in (-1, 1):
            for sz in (-1, 1):
                d.box(x + sx, y + 1, z + sz, x + sx, y + 3, z + sz, POST)
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            d.set(x + a, y + 4, z + b, GRATE if a and b else steel)
        d.set(x, y + 5, z, ROD)
        d.set(x, y + 3, z, LAMP)


def string(d, x, y, z, side, length=3, number=None):
    """Insulators that lie in the line, away from `side` of a beam. Returns where the wire starts; with a number it is marked there."""
    dx, dz = SIDES[side]
    for i in range(1, length + 1):
        d.set(x + dx * i, y, z + dz * i, CLAY if i < length else DISC)
    at = x + dx * length, y, z + dz * length
    if number is not None:
        d.mark(*at, "wire", side, number)
    return at


def wire(d, x1, y1, z1, x2, y2, z2, sag=0):
    """A wire between two points, drawn with chains. It leaves alone whatever is there."""
    n = max(abs(x2 - x1), abs(z2 - z1))
    if n == 0:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if d.get(x1, y, z1) is None:
                d.set(x1, y, z1, CHAIN)
        return
    axis = "x" if abs(x2 - x1) >= abs(z2 - z1) else "z"
    last = None
    for i in range(n + 1):
        t = i / n
        y = round(y1 + (y2 - y1) * t - 4 * sag * t * (1 - t))
        x, z = round(x1 + (x2 - x1) * t), round(z1 + (z2 - z1) * t)
        if d.get(x, y, z) is None:
            d.set(x, y, z, f"iron_chain[axis={axis}]")
        last = y


def support(d, x, z, y, clay=3):
    """A post insulator: concrete, a stand of steel, and a stack of brown porcelain up to layer y."""
    d.set(x, 1, z, CONCRETE)
    d.box(x, 2, z, x, y - clay, z, POST)
    for i in range(clay):
        d.set(x, y - i, z, CLAY if i % 2 else DISC)


def bushing(d, x, y, z, height=5):
    """A tall insulator with a tip of metal, on top of a machine."""
    d.set(x, y, z, CLAY)
    for i in range(1, height):
        d.set(x, y + i, z, DISC if i % 2 else CLAY)
    d.set(x, y + height, z, ROD)
    return y + height


def transformer(d, x, z, open=False, paint=STEEL):
    """Six wide and ten deep, from its north-west corner. North: the high bushings. Middle: one great one. South: the cooler.
    `open` leaves the tank empty of oil, with a manhole in the west side and the lid off."""
    d.box(x - 1, 1, z, x + 6, 1, z + 9, CONCRETE)
    d.box(x, 2, z + 1, x + 5, 7, z + 6, paint)
    d.box(x, 2, z + 1, x + 5, 2, z + 6, GREY)
    for a in range(1, 7, 2):                                      # Ribs that stiffen the tank
        for side in (x - 1, x + 6):
            d.box(side, 2, z + a, side, 7, z + a, POST)
    d.box(x - 1, 8, z, x + 6, 8, z + 7, "polished_andesite")
    d.box(x, 8, z + 1, x + 5, 8, z + 6, paint)
    # The cooler: upright ribs with air between them, fed by a pipe above and one below
    for a in range(0, 6):
        d.box(x + a, 2, z + 8, x + a, 7, z + 10, WHITE if a in (0, 5) else TUBE)
    for y in (2, 7):
        d.box(x, y, z + 7, x + 5, y, z + 8, GREY)
    for a in (1, 4):                                              # Fans under it
        d.set(x + a, 1, z + 10, GRATE)
    # The oil drum on its stand
    d.box(x - 1, 11, z + 5, x + 6, 12, z + 6, BLUE)
    for a in (-1, 6):
        d.box(x + a, 11, z + 5, x + a, 12, z + 6, WHITE)
    for a in (0, 5):
        d.box(x + a, 9, z + 5, x + a, 10, z + 6, POST)
    d.set(x + 2, 9, z + 6, GREY)
    d.set(x + 2, 10, z + 6, GREY)
    tips = [(x + a, bushing(d, x + a, 9, z + 1), z + 1) for a in (0, 2, 5)]
    great = None if open else (x + 3, bushing(d, x + 3, 9, z + 3, 4), z + 3)
    # A control box at the height of a man, and rungs up the side
    d.set(x + 6, 2, z + 2, WHITE)
    d.set(x + 6, 3, z + 2, BLUE)
    if open:
        d.clear(x + 1, 3, z + 2, x + 4, 8, z + 5)
        d.clear(x - 1, 2, z + 4, x, 4, z + 4)
        d.set(x - 2, 1, z + 4, slab("polished_andesite"))
        d.set(x, 2, z + 4, slab("polished_andesite"))
        for b in (2, 5):                                          # The windings, bare copper round an iron core
            d.box(x + 2, 3, z + b, x + 3, 6, z + b, "waxed_cut_copper")
            d.box(x + 2, 7, z + b, x + 3, 7, z + b, GREY)
        d.box(x + 4, 3, z + 3, x + 4, 8, z + 3, "ladder[facing=west]")
    else:
        for y in range(2, 9):
            d.set(x + 6, y, z + 4, "ladder[facing=east]")
        d.box(x + 5, 2, z + 4, x + 5, 8, z + 4, paint)
    return tips, great


def breaker(d, x, z, tall=9):
    """A drum on legs with two horns: one pole of a circuit breaker, five long from north to south."""
    for a in (0, 4):
        d.set(x, 1, z + a, CONCRETE)
        d.set(x, 2, z + a, POST)
    d.box(x, 3, z, x, 4, z + 4, WHITE)
    d.box(x, 3, z, x, 3, z + 4, STEEL)
    d.set(x, 2, z + 2, BLUE)
    d.set(x, 1, z + 2, CONCRETE)
    for a in (0, 4):
        d.box(x, 5, z + a, x, tall - 1, z + a, lambda px, y, pz: CLAY if y % 2 else DISC)
        d.set(x, tall, z + a, STEEL)


def drum(d, x, y, z, axis="x", cable="black_wool"):
    """A wooden cable drum, three high and three long."""
    for a in range(3):
        for u in range(-1, 2):
            for v in range(-1, 2):
                at = (x + a, y + 1 + v, z + u) if axis == "x" else (x + u, y + 1 + v, z + a)
                end = a in (0, 2)
                if end:
                    d.set(*at, "spruce_planks" if not (u or v) else log("stripped_spruce_wood", "y"))
                elif not (u and v):
                    d.set(*at, cable)


def sign(d, x, y, z):
    """Three rising bars, light blue on white: five wide and four high, seen from the south (or the north)."""
    d.box(x, y, z, x + 6, y + 4, z, WHITE)
    for i in range(3):
        d.box(x + 1 + 2 * i, y + 1, z, x + 1 + 2 * i, y + 1 + i, z, BLUE)


def barrier(d, cells, high=3, every=4):
    """A fence of bars between posts along these cells, in order."""
    for i, (x, z) in enumerate(cells):
        d.set(x, 1, z, CONCRETE)
        for y in range(2, high + 1):
            d.set(x, y, z, POST if i % every == 0 else BARS)
        if i % every == 0:
            d.set(x, high + 1, z, POST)


def poles(d, cx, z, numbers, facing=None, lamp=True):
    """Two wooden poles under one beam, seven wide, with a wire at either end. Rungs on the north side of the east one."""
    for x in (cx - 2, cx + 2):
        d.set(x, 0, z, CONCRETE)
        d.box(x, 1, z, x, 13, z, log("wood_log", "y"))
        d.set(x, 14, z, slab("wood"))
    for x in (cx - 3, cx - 1, cx, cx + 1, cx + 3):
        d.set(x, 12, z, log("wood_log", "x"))
    d.box(cx - 1, 8, z, cx + 1, 8, z, log("wood_beam", "x"))      # A second beam lower down, and brackets in the corners
    for x, side in ((cx - 1, "west"), (cx + 1, "east")):
        d.set(x, 11, z, stairs("wood", side, top=True))
        d.set(x, 7, z, stairs("wood", side, top=True))
    for x, n in ((cx - 3, numbers[0]), (cx + 3, numbers[1])):
        d.set(x, 11, z, CHAIN)
        d.box(x, 9, z, x, 10, z, DISC)
        d.mark(x, 9, z, "wire", facing, n)
    d.set(cx, 13, z, ROD)
    if lamp:
        d.set(cx, 7, z, LAMP)
    d.set(cx - 2, 3, z, BLUE)
    d.set(cx - 2, 4, z, WHITE)
