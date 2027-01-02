"""The radio telescope that all dishes of the array share: pedestal, alidade, and a paraboloid at any elevation.

Everything that tilts is worked out from the axis of the dish. A point is given as (s, u, w): s along the axis from the vertex towards the
focus, u to the east, w "up" within the plane of the dish. The dish looks south; elevation 0 is the horizon and 90 the zenith.
"""
import itertools
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import NOT_FULL, SIDES, ORDER, log, opposite, slab, split, stairs

SKIN = "smooth_quartz"
STEEL, PALE, DARK = "white_concrete", "smooth_stone", "gray_concrete"
BLUE = "blue_concrete"
RIB = "light_gray_concrete"
LAMP = "redstone_lamp"
BARS = "iron_bars"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"
TREAD = "polished_andesite"

CX = 18
R, FOCUS = 14.0, 10.0
DECK, PIVOT = 11, 30            # the turning frame's floor, and the axle the dish tips about
WALK = PIVOT - 1                # the catwalk behind the dish


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def chain(axis):
    return f"iron_chain[axis={axis}]"


# ---------------------------------------------------------------- shapes that follow a slope

def _shapes():
    """Every shape a block of the skin can have, as the eighths it fills: (x, y, z), each 0 or 1."""
    eighths = list(itertools.product((0, 1), repeat=3))
    found = [(frozenset(eighths), SKIN)]
    for half, full in (("bottom", 0), ("top", 1)):
        found.append((frozenset(e for e in eighths if e[1] == full), slab(SKIN, full == 1)))
        for facing, (dx, dz) in SIDES.items():
            tall = lambda e, side: e[0] == (side[0] + 1) // 2 if side[0] else e[2] == (side[1] + 1) // 2
            left = SIDES[ORDER[(ORDER.index(facing) + 3) % 4]]
            for shape, test in (("straight", lambda e: tall(e, (dx, dz))), ("outer_left", lambda e: tall(e, (dx, dz)) and tall(e, left)),
                                ("inner_left", lambda e: tall(e, (dx, dz)) or tall(e, left))):
                found.append((frozenset(e for e in eighths if e[1] == full or test(e)), f"{SKIN}_stairs[facing={facing},half={half},shape={shape}]"))
    return found


SHAPES = _shapes()
CALM = [shape for shape in SHAPES if "stairs" not in shape[1]]         # corners of stairs make a slope look like an egg box


class Dish:
    """A paraboloid with its vertex at (vy, vz), looking up at `elevation` degrees towards the south."""

    def __init__(self, d, elevation, vy, vz):
        self.d, self.vy, self.vz = d, vy, vz
        self.sin, self.cos = math.sin(math.radians(elevation)), math.cos(math.radians(elevation))
        self.skin, self.body = set(), set()

    def point(self, s, u, w):
        """Where something lies on the plot."""
        return CX + u, self.vy + s * self.sin + w * self.cos, self.vz + s * self.cos - w * self.sin

    def block(self, s, u, w):
        return tuple(math.floor(c + 0.5) for c in self.point(s, u, w))

    def local(self, x, y, z):
        y, z = y - self.vy, z - self.vz
        return y * self.sin + z * self.cos, x - CX, y * self.cos - z * self.sin

    def near(self, reach=17):
        """Every block around the dish, with its place as the dish sees it."""
        size = self.d.size
        for x in range(max(0, CX - reach), min(size, CX + reach + 1)):
            for y in range(max(1, int(self.vy) - reach), int(self.vy) + reach + 1):
                for z in range(max(0, int(self.vz) - reach), min(size, int(self.vz) + reach + 1)):
                    yield (x, y, z), self.local(x, y, z)

    def front(self, x, y, z):
        """How far before the surface a point lies, along the axis."""
        s, u, w = self.local(x, y, z)
        return s - (u * u + w * w) / (4 * FOCUS)

    def surface(self, shapes=CALM):
        """The shell: of all that lies behind the paraboloid, only what can be seen from in front, with slopes where they fit."""
        solid = {}
        for at, (s, u, w) in self.near(18):
            x, y, z = at
            if math.hypot(u, w) > R + 2.5 or abs(self.front(*at)) > 4:
                continue
            filled = frozenset(e for e in itertools.product((0, 1), repeat=3) if self.front(x + e[0] / 2 - .25, y + e[1] / 2 - .25, z + e[2] / 2 - .25) < 0)
            if len(filled) >= 7:
                self.body.add(at)
            if len(filled) >= 4:
                solid[at] = min(shapes, key=lambda shape: len(shape[0] ^ filled) + 1.1 * ("inner" in shape[1] or "outer" in shape[1]))
        for (x, y, z), (filled, block) in solid.items():
            s, u, w = self.local(x, y, z)
            if math.hypot(u, w) > R + 0.35 or self.front(x, y, z) < -3:
                continue
            if len(filled) == 8:
                seen = False
                for axis, side in itertools.product(range(3), (0, 1)):
                    beside = [x, y, z]
                    beside[axis] += side * 2 - 1
                    other = solid.get(tuple(beside))
                    if other is None or any(e[axis] == 1 - side for e in frozenset(itertools.product((0, 1), repeat=3)) - other[0]):
                        if other is not None or self.front(*beside) > self.front(x, y, z):
                            seen = True
                if not seen:
                    continue
            self.d.set(x, y, z, block)
            self.skin.add((x, y, z))

    def ribs(self, count=10):
        """What holds the shell from behind, to draw after it: ribs that grow deeper towards the hub, and a hoop around the middle."""
        for at, (s, u, w) in self.near():
            r, behind = math.hypot(u, w), -self.front(*at)
            if r > R + 0.3 or at in self.skin or at not in self.body:
                continue
            angle = math.atan2(w, u)
            nearest = (math.floor(angle / math.tau * count) + 0.5) * math.tau / count
            aside = abs(math.sin(angle - nearest)) * r
            if r > 2 and aside <= 0.52 and behind <= 1.6 + 3.2 * (1 - r / R):
                self.d.set(*at, RIB)
            elif abs(r - 8.5) <= 0.5 and behind <= 2:
                self.d.set(*at, RIB)

    def hub(self, s1=-6.2, s2=-0.8, radius=3.3, block=STEEL, inner=-1.0):
        for at, (s, u, w) in self.near():
            if at not in self.skin and s1 <= s <= s2 and inner < math.hypot(u, w) <= radius:
                self.d.set(*at, BLUE if abs(s - s1 - 1) < 0.5 else block)

    def strut(self, a, b, block):
        """A straight member between two places, both as (s, u, w)."""
        a, b = self.point(*a), self.point(*b)
        steps = math.ceil(max(abs(q - p) for p, q in zip(a, b)))
        for i in range(steps + 1):
            self.d.set(*(math.floor(p + (q - p) * i / steps + 0.5) for p, q in zip(a, b)), block)

    def legs(self, r=10.5, top=FOCUS - 0.5, width=1.3, block=SKIN, angles=(45, 135, 225, 315)):
        for a in angles:
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            self.strut((r * r / (4 * FOCUS), r * c, r * s), (top, width * c, width * s), block)

    def receiver(self):
        for at, (s, u, w) in self.near(20):
            r = math.hypot(u, w)
            if FOCUS - 0.6 <= s <= FOCUS + 3 and r <= 1.45:
                self.d.set(*at, BLUE if abs(s - FOCUS - 1.3) < 0.5 else STEEL)
            elif FOCUS - 2 <= s < FOCUS - 0.6 and r <= 0.75:
                self.d.set(*at, DARK)


def tipping(d, elevation, cz, reach=7.0, gear=True):
    """What turns with the dish around its axle: arms to the hub, a toothed wheel and two counterweights."""
    sin, cos = math.sin(math.radians(elevation)), math.cos(math.radians(elevation))
    for y in range(PIVOT - 10, PIVOT + 11):
        for z in range(max(0, cz - 10), cz + 11):
            a, b = y - PIVOT, z - cz
            s, w, r = a * sin + b * cos, a * cos - b * sin, math.hypot(a, b)
            angle = math.degrees(math.atan2(w, -s))
            if gear and abs(angle) <= 88:
                if 6.5 < r <= 8.4:
                    tooth = r > 7.5 and round((angle + 90) / 7.2) % 2
                    d.set(CX, y, z, None if tooth else DARK)
                elif r <= 6.6 and min(abs(angle - k) * math.pi / 180 * r for k in (-60, 0, 60)) < 0.6:
                    d.set(CX, y, z, PALE)
            if gear and -9.3 <= s <= -5.6 and abs(w) <= 1.6:
                d.box(CX + 2, y, z, CX + 3, y, z, STEEL), d.box(CX - 3, y, z, CX - 2, y, z, STEEL)
            if -6 < s <= reach - 1 and abs(w) <= 0.8:
                d.set(CX + 2, y, z, PALE), d.set(CX - 2, y, z, PALE)
    d.box(CX - 8, PIVOT, cz, CX + 8, PIVOT, cz, log("polished_basalt", "x"))
    d.box(CX - 2, PIVOT - 1, cz - 1, CX + 2, PIVOT + 1, cz + 1, STEEL)


def feed_deck(d, dish, y):
    """A railed floor around the receiver, and a ladder up to it from the surface of the dish. Returns its middle."""
    z = round(dish.point(FOCUS + 0.5, 0, 0)[2])
    cells = {(x, c) for x, c in area(CX - 3, z - 3, CX + 3, z + 3) if abs(x - CX) + abs(c - z) < 6}
    return z, cells


def climb(d, dish, cz):
    """For a dish that looks up: from the top of the stairs forwards to a hatch in the low side of the bowl, and back over the axle to a
    ladder, a door high in the bowl, and the bridge from there to the receiver."""
    skin = lambda x, z: max((y for a, y, c in dish.skin if (a, c) == (x, z)), default=None)
    a, b = CX + 6, CX + 5
    # Forwards, below the bowl
    hx, hz = b - 1, cz + 11
    way = area(b, cz + 4, a, cz + 4) | area(b, cz + 5, b, hz) | {(hx, hz)}
    for x, z in way:
        for y in range(WALK + 1, WALK + 3):
            if (x, y, z) not in dish.skin:
                d.blocks.pop((x, y, z), None)
    floor(d, way, WALK)
    d.set(a, WALK + 1, cz + 3, None), d.blocks.pop((a, WALK + 1, cz + 3), None)
    top = skin(hx, hz)
    for y in range(WALK + 1, top + 1):
        d.set(hx, y, hz + 1, PALE if y < top else d.get(hx, y, hz + 1))
        d.set(hx, y, hz, "ladder[facing=north]")
    d.set(hx, top, hz, trap("birch", "north", open=True))
    # Back over the axle
    stile(d, cz, cz - 5, cz + 3)
    lx, lz = CX + 3, cz - 5
    floor(d, area(lx, lz, b, lz), WALK)
    for y in range(WALK + 1, WALK + 2):
        d.blocks.pop((b - 1, y, lz), None)
    d.box(a, WALK + 1, cz - 5, a, WALK + 1, cz - 3, BARS), d.box(a, WALK, cz - 5, a, WALK, cz - 3, GRATING)
    # The bridge lies on the layer of the deck around the receiver
    fz, deck = feed_deck(d, dish, 0)
    level = math.floor(dish.point(FOCUS - 2, 0, 0)[1] + .5) - 1
    gate = max(z for x, y, z in dish.skin if x == CX and y in (level + 1, level + 2))
    back = area(CX, lz, lx, lz) | area(CX, lz, CX, gate)
    for x, z in back:
        for y in (level + 1, level + 2):
            d.blocks.pop((x, y, z), None)
    d.box(lx, WALK + 1, lz - 1, lx, level, lz - 1, PALE)
    for y in range(WALK + 1, level + 1):
        d.set(lx, y, lz, "ladder[facing=south]")
    floor(d, back - {(lx, lz)}, level)
    for x, y in ((lx + 1, level + 1), (lx, level + 1)):
        for z in (lz, lz - 1, lz + 1):
            if d.get(x, y, z) is None and (x, z) != (lx, lz):
                d.set(x, y, z, BARS)
    d.door(CX, level + 1, gate, "south", "birch")
    bridge = area(CX, gate + 1, CX, fz)
    for x, z in bridge:
        for y in range(level + 1, level + 3):
            if (x, y, z) in dish.skin:
                d.blocks.pop((x, y, z), None)
    floor(d, deck | bridge, level)
    # And a ladder from the bowl
    foot = skin(CX, fz - 2)
    d.box(CX, foot, fz - 1, CX, level, fz - 1, STEEL)
    for y in range(foot + 1, level + 1):
        d.set(CX, y, fz - 2, "ladder[facing=north]")
    dish.receiver()
    for x, z in ((CX - 3, fz + 2), (CX + 3, fz + 2), (CX - 1, gate + 1), (CX + 1, gate + 1)):
        d.set(x, level + 2, z, LAMP)
        d.set(x, level + 1, z, STEEL)
    return level, fz, gate, (hx, top, hz)


# ---------------------------------------------------------------- what does not turn

def ring(cx, cz, radius, start, clockwise=True):
    """Cells around a centre, each beside the last, beginning at an angle: 0 east, 90 south."""
    path, angle = [], math.radians(start)
    while True:
        x, z = math.floor(cx + radius * math.cos(angle) + .5), math.floor(cz + radius * math.sin(angle) + .5)
        if not path or (x, z) != path[-1]:
            if path and x != path[-1][0] and z != path[-1][1]:
                yield max((x, path[-1][1]), (path[-1][0], z), key=lambda at: -math.hypot(at[0] - cx, at[1] - cz))
            path.append((x, z))
            yield x, z
        angle += 0.01 if clockwise else -0.01


def winding(d, cz, radius, start, low, high, clockwise=True, material="smooth_stone"):
    """Half steps along the inside of the round wall, from the floor on layer `low` to the one on layer `high`. Returns the cells."""
    cells = []
    for i, (x, z) in zip(range(2 * (high - low) - 1), ring(CX, cz, radius, start, clockwise)):
        half = i + 1
        y = low + 1 + half // 2
        for up in range(0, 4):
            d.blocks.pop((x, y + up, z), None)
        d.set(x, y if half % 2 else y - 1, z, slab(material) if half % 2 else material)
        cells.append((x, z, low + half / 2))
    return cells


def flight(d, x, y, z, facing, rise, rails=()):
    """Open steel steps. `rails` are the sides (dx, dz) that have a railing."""
    dx, dz = SIDES[facing]
    for i in range(rise):
        px, pz = x + dx * i, z + dz * i
        d.set(px, y + i, pz, stairs(TREAD, facing))
        for rx, rz in rails:
            for up in (0, 1):
                if d.get(px + rx, y + i + up, pz + rz) is None:
                    d.set(px + rx, y + i + up, pz + rz, BARS)


def floor(d, cells, y, rail=True, block=GRATING):
    """A catwalk over these cells, with a railing along every edge that stays open. Steps and doors are cut afterwards."""
    cells = set(cells)
    for x, z in cells:
        d.set(x, y, z, block)
    if rail:
        for x, z in cells:
            for dx, dz in SIDES.values():
                at = (x + dx, y + 1, z + dz)
                if at[::2] not in cells and d.get(*at) is None and 0 <= at[0] < d.size and 0 <= at[2] < d.size:
                    d.set(*at, BARS)
                    if d.get(at[0], y, at[2]) is None:
                        d.set(at[0], y, at[2], GRATING)


def area(x1, z1, x2, z2):
    return {(x, z) for x in range(min(x1, x2), max(x1, x2) + 1) for z in range(min(z1, z2), max(z1, z2) + 1)}


def ground(d, cz):
    """A gravelled clearing, the way in, and the cover of the cable trench that leaves westwards."""
    for x in range(d.size):
        for z in range(d.size):
            r = math.hypot(x - CX, z - cz)
            n = d.random.random()
            d.set(x, 0, z, "gravel" if r <= 10.5 else "coarse_dirt" if r < 12 and n < .5 else "grass")
    d.cylinder(CX, 0, cz, 8.6, 0, "paving")
    d.box(CX - 1, 0, cz + 8, CX + 1, 0, d.size - 1, "paving")
    for x in range(0, CX - 7):
        d.set(x, 0, cz, "paving_2" if x % 3 else DARK)
        d.set(x, 1, cz, slab("paving") if x % 3 else None)
    # Posts along the path, and the grey box that every dish has beside it
    for z in range(cz + 11, d.size, 5):
        for x in (CX - 2, CX + 2):
            d.set(x, 1, z, STEEL), d.set(x, 2, z, LAMP if x < CX else BLUE)
    d.box(CX + 12, 0, cz - 1, CX + 16, 0, cz + 3, "paving")
    d.box(CX + 13, 1, cz, CX + 15, 2, cz + 1, STEEL), d.box(CX + 13, 3, cz, CX + 15, 3, cz + 1, slab(PALE))
    d.box(CX + 13, 2, cz, CX + 15, 2, cz + 1, BLUE)
    d.set(CX + 13, 1, cz + 2, "lever[face=wall,facing=south]"), d.set(CX + 15, 1, cz + 2, "birch_wall_sign[facing=south]")
    for z in (cz - 1, cz + 3):
        d.box(CX + 12, 1, z, CX + 16, 1, z, BARS) if z < cz else None
    d.box(CX + 12, 1, cz - 1, CX + 12, 1, cz + 2, BARS), d.box(CX + 16, 1, cz - 1, CX + 16, 1, cz + 2, BARS)
    for x in range(d.size):
        for z in range(d.size):
            if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and d.random.random() < 0.13:
                d.set(x, 1, z, d.random.choice(["short_grass"] * 5 + ["fern", "oxeye_daisy"]))


def pedestal(d, cz):
    """A round tower of concrete, two rooms high, with the cables of the whole dish coming down through its middle."""
    for y in range(1, DECK):
        radius = 8.3 if y == 1 else 7.3
        d.cylinder(CX, y, cz, radius, y, "foundation" if y == 1 else STEEL if y in (5, 9) else BLUE if y == 8 else PALE, inner=6.3)
    d.cylinder(CX, 0, cz, 6.3, 0, "smooth_stone")
    d.cylinder(CX, 5, cz, 6.3, 5, "smooth_stone")
    d.cylinder(CX, DECK - 1, cz, 8.3, DECK - 1, DARK, inner=6.3)
    d.cylinder(CX, DECK - 1, cz, 6.3, DECK - 1, PALE)
    # Ribs of the concrete that carry the wider floor above
    for a in range(0, 360, 30):
        x, z = round(CX + 8.1 * math.cos(math.radians(a + 15))), round(cz + 8.1 * math.sin(math.radians(a + 15)))
        d.box(x, 1, z, x, DECK - 2, z, STEEL)
    # Cables down the middle, wrapped so that the frame can turn
    for y in range(1, DECK + 1):
        if y != 5:
            for (dx, dz), colour in zip(((0, -1), (1, 0), (0, 1), (-1, 0)), ("black", "blue", "light_gray", "black")):
                d.set(CX + dx, y, cz + dz, colour + "_wool")
        d.set(CX, y, cz, log("polished_basalt", "y"))


def windows(d, cz, angles, y1, y2):
    for a in angles:
        x, z = round(CX + 6.9 * math.cos(math.radians(a))), round(cz + 6.9 * math.sin(math.radians(a)))
        for y in range(y1, y2 + 1):
            d.set(x, y, z, "glass_pane")


def door(d, cz):
    """The door on the south side, below the sign of the array: a half circle, open to the top."""
    z = cz + 7
    d.clear(CX, 1, z - 1, CX, 2, z + 2)
    d.set(CX, 3, z, PALE)
    d.door(CX, 1, z, "north", "birch")
    d.box(CX - 1, 1, z + 1, CX - 1, 4, z + 1, STEEL), d.box(CX + 1, 1, z + 1, CX + 1, 4, z + 1, STEEL)
    d.box(CX - 2, 4, z + 1, CX + 2, 4, z + 2, slab("trim", True))
    d.set(CX, 3, z + 1, LAMP)
    d.box(CX - 2, 5, z + 1, CX + 2, 8, z + 1, STEEL)
    for x, y in ((-2, 8), (-2, 7), (-1, 6), (0, 6), (1, 6), (2, 7), (2, 8)):
        d.set(CX + x, y, z + 1, BLUE)


def back_stairs(d, cz):
    """Steps along the back of the pedestal, from the ground to the turning frame, with a landing half way."""
    z = cz - 8
    flight(d, CX - 7, 1, z, "east", 6, ((0, -1),))
    floor(d, area(CX - 1, z, CX, z), 6, rail=False)
    d.box(CX - 1, 7, z - 1, CX, 7, z - 1, BARS), d.box(CX - 1, 6, z - 1, CX, 6, z - 1, GRATING)
    flight(d, CX + 1, 7, z, "east", 5, ((0, -1),))
    d.box(CX, 1, z, CX, 5, z, PALE), d.box(CX + 4, 1, z, CX + 4, 9, z, PALE)
    d.set(CX - 1, 7, z - 1, LAMP)


def alidade(d, cz, north=False):
    """The turning frame: a floor, two A-shaped sides that carry the axle, and the stairs up to it."""
    deck = {(x, z) for x, z in area(CX - 9, cz - 7, CX + 9, cz + 7) if abs(x - CX) + abs(z - cz) <= 14}
    for x, z in deck:
        d.set(x, DECK, z, "smooth_stone" if abs(x - CX) < 9 and abs(z - cz) < 7 else STEEL)
        edge = any((x + a, z + b) not in deck for a, b in SIDES.values())
        if edge:
            d.set(x, DECK + 1, z, BARS)
    for side in (-1, 1):
        x = CX + 8 * side
        for z in range(cz - 6, cz + 7):
            d.set(x, DECK - 1, z, PALE)
        for front in (-1, 1):
            d.line(x, DECK + 1, cz + 6 * front, x, PIVOT - 2, cz + front, STEEL)
            d.line(x, DECK + 1, cz + 5 * front, x, PIVOT - 2, cz + front, STEEL)
        for y in (DECK + 6, DECK + 12):
            reach = 6 - round((y - DECK) * 5 / 17)
            d.box(x, y, cz - reach, x, y, cz + reach, PALE)
            d.line(x, y - 5, cz - reach - 1, x, y - 1, cz + reach - 1, PALE)
        d.box(x, PIVOT - 2, cz - 2, x, PIVOT + 1, cz + 2, STEEL)
        d.box(x, PIVOT + 2, cz - 1, x, PIVOT + 2, cz + 1, STEEL)
        d.box(x + side, PIVOT - 1, cz - 1, x + side, PIVOT + 1, cz + 1, BLUE)
        d.set(x + side, PIVOT, cz, STEEL)
    # Three flights within the eastern side. They begin towards the south, or towards the north where the dish is in the way
    a, b = CX + 6, CX + 5
    low, high, on = (cz - 2, cz + 3, "south") if not north else (cz, cz - 5, "north")
    step = 1 if not north else -1
    flight(d, a, DECK + 1, low, on, 6, ((1, 0),))
    floor(d, area(b, high + step, a, high + step), DECK + 6, rail=False)
    flight(d, b, DECK + 7, high, opposite(on), 6, ((-1, 0),))
    floor(d, area(b, low - step, a, low - step), DECK + 12, rail=False)
    flight(d, a, DECK + 13, low, on, 6, ((1, 0),))
    floor(d, area(b, high + step, a, high + step), WALK, rail=False)
    for y, z, out in ((DECK + 7, high + 2 * step, step), (DECK + 13, low - 2 * step, -step)):
        d.box(b, y, z, a, y, z, BARS), d.box(b, y - 1, z, a, y - 1, z, GRATING)
        d.set(b - 1, y, z - out, BARS), d.set(b - 1, y - 1, z - out, GRATING)
        d.set(a + 1, y, z - out, BARS), d.set(a + 1, y - 1, z - out, GRATING)
        d.set(b - 1, y, z, LAMP), d.set(b - 1, y - 1, z, PALE)


def stile(d, cz, z1, z2):
    """The way across the axle, along the inner lane, for z1 to z2."""
    b = CX + 5
    for z in range(z1, z2 + 1):
        d.set(b, WALK, z, GRATING)
        for y in range(WALK + 1, WALK + 3 + (abs(z - cz) <= 1)):
            if y != PIVOT or z != cz:
                d.blocks.pop((b, y, z), None)
        if d.get(b - 1, WALK, z) is None:
            d.set(b - 1, WALK, z, GRATING)
        for y in range(WALK + 1, WALK + 2 + (abs(z - cz) <= 1)):
            if d.get(b - 1, y, z) is None:
                d.set(b - 1, y, z, BARS)
    d.set(b, PIVOT, cz + 1, stairs(TREAD, "north")), d.set(b, PIVOT, cz - 1, stairs(TREAD, "south"))


def drive_house(d, cz):
    """The cabin on the frame that tips the dish: motors below, and a small toothed wheel that reaches up to the large one."""
    x1, x2, z1, z2 = CX - 4, CX + 3, cz - 6, cz - 1
    d.box(x1, DECK + 1, z1, x2, DECK + 4, z2, STEEL)
    d.clear(x1 + 1, DECK + 1, z1 + 1, x2 - 1, DECK + 4, z2 - 1)
    d.box(x1, DECK + 5, z1, x2, DECK + 5, z2, PALE)
    d.box(x1, DECK + 4, z1, x2, DECK + 4, z1, BLUE), d.box(x1, DECK + 4, z2, x2, DECK + 4, z2, BLUE)
    d.box(x1, DECK + 4, z1, x1, DECK + 4, z2, BLUE), d.box(x2, DECK + 4, z1, x2, DECK + 4, z2, BLUE)
    d.door(x1 + 1, DECK + 1, z2, "north", "birch")
    d.set(x1 + 1, DECK + 3, z2 + 1, None)
    for x in (x1 + 3, x1 + 5):
        d.set(x, DECK + 3, z2, "glass_pane")
        d.set(x - 1, DECK + 3, z1, "glass_pane")
    # The gearbox on its roof, up to the big wheel
    d.box(CX - 1, DECK + 6, cz - 6, CX + 1, DECK + 8, cz - 4, DARK)
    d.box(CX, DECK + 9, cz - 6, CX, DECK + 10, cz - 5, STEEL)
    for y, z in ((DECK + 10, cz - 6), (DECK + 11, cz - 5), (DECK + 11, cz - 6)):
        d.set(CX, y, z, BLUE)
    d.set(CX - 2, DECK + 6, cz - 5, log("polished_basalt", "x")), d.set(CX + 2, DECK + 6, cz - 5, log("polished_basalt", "x"))
    for y in range(DECK + 1, DECK + 6):
        d.set(CX + 2, y, cz, "ladder[facing=south]")


def motors(d, cz, cut=False):
    """Inside the cabin: two motors, each with a belt that runs up through the ceiling, and a desk for whoever looks after them."""
    y, z = DECK + 1, cz - 4
    for x in (CX - 1, CX + 2):
        d.set(x - 1, y, z, log("polished_basalt", "x"))
        d.set(x, y, z, BLUE)
        d.set(x - 1, y + 1, z, slab(PALE))
        for up in range(1, 4):
            d.set(x, y + up, z, chain("y") if not cut or up == 3 else None)
        if cut:
            d.set(x, y + 1, z, "black_carpet"), d.set(x, y, z + 1, "black_carpet")
    d.set(CX + 2, y, cz - 2, "crafting_table"), d.set(CX + 2, y + 1, cz - 2, "lever[face=floor,facing=north]" if cut else "flower_pot")
    d.set(CX + 1, y, cz - 2, stairs("birch", "west"))
    d.loot(CX - 3, y, cz - 5, "tools", "south")
    d.set(CX, DECK + 4, cz - 2, LAMP), d.set(CX - 3, DECK + 4, cz - 3, LAMP)


def inside(d, cz):
    """Both winding stairs of the pedestal and its windows. Returns helpers that put things on either floor."""
    ring_in = 5.55
    first = winding(d, cz, ring_in, 250, 0, 5)
    second = winding(d, cz, ring_in, 128, 5, DECK)
    for cells, y, skip in ((first, 6, 2), (second, DECK + 1, 2)):
        # A railing around what the stairs opened
        open_ = {(x, z) for x, z, h in cells if d.get(x, y - 1, z) is None or h > y - 1.6}
        for x, z in open_:
            for dx, dz in SIDES.values():
                at = (x + dx, y, z + dz)
                if at[::2] not in open_ and math.hypot(at[0] - CX, at[2] - cz) < 6.2 and d.get(at[0], y - 1, at[2]) is not None and d.get(*at) is None \
                        and at[::2] not in {(a + e, b + f) for a, b, h in cells[-1:] for e, f in SIDES.values()}:
                    d.set(*at, BARS)
    windows(d, cz, (0, 180), 2, 3)
    windows(d, cz, (0, 45, 225, 315), 7, 8)
    for a in (45, 225):
        x, z = round(CX + 2.5 * math.cos(math.radians(a))), round(cz + 2.5 * math.sin(math.radians(a)))
        d.set(x, 5, z, LAMP), d.set(x, DECK - 1, z, LAMP)


def cabinet(d, x, y, z, facing, lamp=True):
    """A switch cabinet, two high, with its handle on the front."""
    dx, dz = SIDES[facing]
    d.set(x, y, z, STEEL), d.set(x, y + 1, z, LAMP if lamp else STEEL)
    d.set(x + dx, y, z + dz, f"lever[face=wall,facing={facing}]")


def ground_room(d, cz):
    """Where everybody comes in: switch cabinets, a bench with a vice, boots and coats."""
    for i, z in enumerate((-1, 0, 1, 2)):
        d.set(CX + 6, 1, cz + z, STEEL)
        cabinet(d, CX + 5, 1, cz + z, "west", i % 2 == 0)
    d.set(CX - 5, 1, cz - 2, "smithing_table"), d.set(CX - 5, 1, cz - 1, "crafting_table"), d.set(CX - 5, 2, cz - 1, "flower_pot")
    d.set(CX - 5, 1, cz, "grindstone[face=floor,facing=east]")
    d.loot(CX - 5, 1, cz + 1, "tools", "east")
    for x, z in ((-4, 4), (-3, 5), (3, 5), (4, 4)):
        d.set(CX + x, 1, cz + z, "barrel[facing=up]")
        d.set(CX + x, 2, cz + z, "birch_trapdoor[facing=south,half=bottom,open=false]")
    d.set(CX + 2, 1, cz + 5, stairs("birch", "south"))


def upper_room(d, cz, kind):
    """The room under the frame, where whoever had the night slept or listened."""
    f = 6
    if kind == "watch":
        d.bed(CX - 1, f, cz - 5, "east", "blue"), d.set(CX - 2, f, cz - 5, "birch_planks"), d.set(CX - 2, f + 1, cz - 5, "flower_pot")
        d.set(CX + 5, f, cz + 1, "jukebox"), d.set(CX + 5, f, cz, "birch_planks"), d.set(CX + 5, f, cz - 1, "birch_planks"), d.set(CX + 5, f + 1, cz - 1, "potted_fern")
        d.set(CX + 4, f, cz, stairs("birch", "west"))
        d.box(CX + 2, f, cz + 2, CX + 3, f, cz + 3, "light_blue_carpet")
    elif kind == "mend":
        for x, z in ((-1, -5), (0, -5), (1, -5)):
            d.set(CX + x, f, cz + z, slab(SKIN))
        d.set(CX + 2, f, cz - 5, "barrel[facing=up]"), d.set(CX - 2, f, cz - 5, "stonecutter[facing=south]")
        d.set(CX + 5, f, cz, "crafting_table"), d.set(CX + 5, f, cz + 1, "barrel[facing=west]"), d.set(CX + 5, f + 1, cz, "flower_pot")
        d.set(CX + 4, f, cz + 2, stairs("birch", "south"))
    elif kind == "plan":
        # Somebody worked out an angle here, over and over
        for x in (-1, 0, 1):
            d.set(CX + x, f, cz - 5, "cartography_table" if x == 0 else "birch_planks")
        d.set(CX - 1, f + 1, cz - 5, "white_carpet"), d.set(CX + 1, f + 1, cz - 5, "white_carpet")
        d.set(CX, f, cz - 4, stairs("birch", "south"))
        for x, z in ((2, -3), (3, -2), (3, 1), (2, 3), (-2, -3), (1, 3)):
            d.set(CX + x, f, cz + z, "white_carpet")
        d.bed(CX + 5, f, cz, "south", "light_gray"), d.set(CX + 5, f, cz - 1, "barrel[facing=up]"), d.set(CX + 5, f + 1, cz - 1, "candle[candles=3,lit=false]")
    elif kind == "many":
        # Blankets for more people than the room was made for, side by side
        for x, z in ((-2, -5), (0, -5), (2, -5)):
            d.box(CX + x, f, cz + z, CX + x, f, cz + z + 1, "light_gray_carpet")
        for z in (-1, 1):
            d.box(CX + 4, f, cz + z, CX + 5, f, cz + z, "light_gray_carpet")
        d.set(CX + 5, f, cz + 3, None)
        d.set(CX + 3, f, cz + 4, "barrel[facing=up]"), d.set(CX + 3, f + 1, cz + 4, "candle[candles=4,lit=false]")
    d.loot(CX + 1, f, cz + 5, {"watch": "home", "mend": "tools", "plan": "books", "many": "home"}[kind], "north")


def base(d, cz, kind, north=False, cut=False):
    """Everything below the dish."""
    ground(d, cz), pedestal(d, cz), alidade(d, cz, north), drive_house(d, cz), motors(d, cz, cut)
    back_stairs(d, cz), inside(d, cz), door(d, cz), ground_room(d, cz), upper_room(d, cz, kind)


def looking_up(d, cz, elevation=52, legs=(45, 135, 225, 315)):
    """The dish as it should be. Returns it, with what `climb` found out."""
    sin, cos = math.sin(math.radians(elevation)), math.cos(math.radians(elevation))
    dish = Dish(d, elevation, PIVOT + 7 * sin, cz + 7 * cos)
    tipping(d, elevation, cz), dish.surface(), dish.ribs(), dish.hub(), dish.legs(angles=legs)
    return dish, climb(d, dish, cz)
