"""The great coaster of the park: wood for the hills, steel for the turns, and one loop of track that a cart really rides.

From the platform (pink and yellow, in the middle of the south side) the track runs through the woods in the west and climbs in two steps along the
north side. At the top it stops for three seconds with its nose over the edge. Then it falls at the pond in the south-east corner, into a slot in the
bank and along a glass tunnel under the water, up over the heads of whoever comes in by the gate, round the west, into the mouth of a giant and
through the bones in his belly, up again under its own lift hill, around an old tree, and down a helix to the platform.

Everything that carries or lines the track is worked out from the list of its cells. `prove` walks the finished track, `ride` rides it with the
arithmetic of the game. Where the cart must stop and go on by itself, it waits on rails that are off and slope down: a detector before them sends a
pulse through a row of repeaters, which takes 2.8 seconds. On the platform a button does the same.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, SIDES, ORDER, opposite, split
from park_coaster_kit import Track, BRAKE, SENSOR, POWER, prove, prove_dry, prove_timer, ride, timer

d = Design("park_coaster", "Roller coaster", size=95, world="site")
S = d.size
rnd = d.random
PINK, YELLOW, WHITE = "pink_concrete", "yellow_concrete", "white_concrete"
LAMP = "redstone_lamp"
STEEL = "light_gray_concrete"


def beam(axis):
    return f"wood_beam[axis={axis}]"


def chance(x, y, z, salt=0):
    """A number from 0 to 1 that is always the same for this place."""
    n = (x * 73856093 ^ y * 19349663 ^ z * 83492791 ^ salt * 49979687) & 0xFFFFFFFF
    for _ in range(2):
        n = ((n ^ n >> 15) * 0x2C1B3C6D) & 0xFFFFFFFF
        n = ((n ^ n >> 12) * 0x297A2D39) & 0xFFFFFFFF
    return (n ^ n >> 15) / 2 ** 32


def smooth(x, z, size, salt=0):
    """The same, but it changes slowly."""
    gx, gz = math.floor(x / size), math.floor(z / size)
    fx, fz = x / size - gx, z / size - gz
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a = chance(gx, 7, gz, salt) * (1 - fx) + chance(gx + 1, 7, gz, salt) * fx
    b = chance(gx, 7, gz + 1, salt) * (1 - fx) + chance(gx + 1, 7, gz + 1, salt) * fx
    return a * (1 - fz) + b * fz


# ---------------------------------------------------------------- the route

def route():
    """The whole ride, cell by cell, clockwise from the platform. Returns the track and the cell where the cart waits."""
    t = Track(60, 4, 66, "west")
    t.tag = "station"
    t.flat(13).down(1).kind(BRAKE).down(1).kind(BRAKE).down(1).kind(BRAKE)    # (46 to 44, 66): here the cart waits, nose down
    t.flat(2).kind(POWER).flat(10)                       # (32, 66), on the ground
    t.tag = "woods"
    t.flat(24).diag("north", 3).flat(44).diag("east", 3).flat(1)
    t.tag = "lift"
    t.up(23).flat(2).kind(SENSOR).flat(1).down(1).kind(BRAKE).down(1).kind(BRAKE)     # (37, 16): a rest halfway
    t.flat(2).kind(POWER).up(26)                         # (65, 16), layer 48
    t.tag = "crest"
    t.flat(3).kind(POWER).flat(1).kind(POWER).diag("south").flat(1).kind(SENSOR).flat(1).down(1).kind(BRAKE).down(1).kind(BRAKE)
    t.tag = "drop"
    t.down(51)                                           # (70, 72), layer -5
    t.tag = "tunnel"
    t.flat(7).diag("west", 3).flat(1)
    t.tag = "front"
    t.up(21).flat(3).down(11).flat(2).up(7).flat(2).down(4).flat(2).diag("north", 3)
    t.tag = "west"
    t.flat(2).up(4).flat(1).down(5).flat(8).diag("east", 3).flat(9).diag("north", 3)
    t.tag = "giant"
    t.flat(15).diag("east", 5).flat(10).diag("north", 3)
    t.tag = "tree"
    t.flat(1).up(20).flat(2).diag("east", 3).flat(6).diag("south", 3).flat(2).down(6).flat(1).up(5).flat(1)
    t.diag("east", 7).step("south")                      # (63, 30), layer 26
    t.tag = "helix"
    t.flat(9)
    for _ in range(3):
        t.slope(6, 2).diag("west", 6).slope(6, 1).diag("north", 6).slope(6, 2).diag("east", 6).slope(6, 1).diag("south", 6)
    t.tag = "return"
    t.down(1).flat(10).down(3).flat(10).diag("west", 3)
    return t.close()


t = route()
t.power(6)
START = (46, 3, 66)
CELLS = t.cells
N = len(CELLS)
where = {c.at: i for i, c in enumerate(CELLS)}
RAILS = {}                                              # (x, z) -> the layers on which there are rails
for c in CELLS:
    RAILS.setdefault((c.x, c.z), []).append(c.y)
NEAR = {}                                               # the same for everything within one block
for (x, z), ys in RAILS.items():
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            NEAR.setdefault((x + a, z + b), []).extend(ys)


def on_track(x, y, z):
    """In the way of the cart."""
    return any(r <= y <= r + 3 for r in RAILS.get((x, z), ()))


def near_track(x, y, z):
    return any(r - 1 <= y <= r + 3 for r in NEAR.get((x, z), ()))


FREE = set()                                            # where nobody wants a post: stairs, rooms, paths


def keep(x1, y1, z1, x2, y2, z2):
    FREE.update((x, y, z) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1) for z in range(z1, z2 + 1))


def inside(x, z):
    return 0 <= x < S and 0 <= z < S


def put(x, y, z, block):
    """For whatever has to make way for the cart: trestles, trees, rocks. Draws nothing where there is something already."""
    x, y, z = round(x), round(y), round(z)
    if inside(x, z) and not near_track(x, y, z) and (x, y, z) not in FREE and d.get(x, y, z) is None:
        d.set(x, y, z, block)


def run(x1, y1, z1, x2, y2, z2, block):
    steps = math.ceil(max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1), 1))
    for i in range(steps + 1):
        put(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps, z1 + (z2 - z1) * i / steps, block)


def rest(x, y, z, block, low=0, limit=99):
    """A post from here down to whatever there is. It ends above a track that passes below."""
    while y > low and limit:
        if near_track(x, y, z) or (x, y, z) in FREE or d.get(x, y, z) is not None:
            break
        d.set(x, y, z, block)
        y, limit = y - 1, limit - 1


# ---------------------------------------------------------------- the ground

def ellipse(x, z, cx, cz, rx, rz):
    return math.hypot((x - cx) / rx, (z - cz) / rz)


def pond(x, z):
    """Depth of the water, 0 for dry land."""
    e = ellipse(x, z, 77.5, 79.5, 11.5, 9.8) + (smooth(x, z, 5, 3) - 0.5) * 0.24
    if e >= 1 or z < 73 and 67 <= x <= 73 or x < 67 or z > 91:
        return 0
    return min(5, 1 + int((1 - e) * 9))


PATHS = [  # x1, z1, x2, z2
    (43, 76, 51, 94), (47, 73, 59, 79), (30, 85, 50, 88), (30, 54, 33, 88), (30, 54, 61, 59), (0, 46, 11, 48), (9, 47, 12, 53), (10, 51, 33, 53),
    (46, 0, 48, 55), (48, 43, 60, 41), (60, 46, 94, 48), (52, 45, 62, 48), (74, 47, 76, 66), (72, 56, 84, 60), (84, 58, 87, 76), (50, 86, 90, 89), (88, 76, 90, 88),
    (47, 22, 76, 24),
]


def trodden(x, z):
    wobble = (smooth(x, z, 4, 9) - 0.5) * 1.6
    return any(min(a, c) - wobble <= x <= max(a, c) + wobble and min(b, e) - wobble <= z <= max(b, e) + wobble for a, b, c, e in PATHS)


for x in range(S):
    for z in range(S):
        n, wild = chance(x, 0, z), smooth(x, z, 9, 5)
        if trodden(x, z):
            good = 43 <= x <= 59 and z >= 73
            block = "paving" if good and n < 0.9 else "cobbles" if n < 0.3 else "dirt_path" if n < 0.72 else "gravel" if n < 0.86 else "coarse_dirt"
        else:
            block = "podzol" if wild > 0.62 and n < 0.8 else "moss_block" if wild < 0.2 and n < 0.7 else "coarse_dirt" if n > 0.94 else "grass"
        d.set(x, 0, z, block)
for x in range(S):
    for z in range(S):
        deep = pond(x, z)
        if deep:
            d.box(x, -deep + 1, z, x, 0, z, "water")
            d.set(x, -deep, z, "gravel" if chance(x, 1, z) < 0.3 else "clay" if chance(x, 2, z) < 0.5 else "mud")


# ---------------------------------------------------------------- the track itself: rails, sleepers, side boards, railings

METAL = ("tree", "helix")


def beside(i):
    """The columns to the left and the right of a cell; on bends also those it only touches."""
    c = CELLS[i]
    back, on = t.sides(i)
    return [(c.x + SIDES[s][0], c.z + SIDES[s][1]) for s in ORDER if s not in (back, on)]


def lay_track():
    for i, c in enumerate(CELLS):
        d.set(c.x, c.y, c.z, t.block(i))
        across = t.sides(i)[0] in ("east", "west")
        steel = c.tag in METAL
        tie = PINK if steel else beam("x" if across else "z")
        d.set(c.x, c.y - 1, c.z, "redstone_block" if c.kind == POWER else tie)
        for up in range(3 if t.climbs(i) or t.falls(i) else 2):
            if d.get(c.x, c.y + 1 + up, c.z) is not None:
                d.clear(c.x, c.y + 1 + up, c.z, c.x, c.y + 1 + up, c.z) if c.y + 1 + up > 0 else d.set(c.x, c.y + 1 + up, c.z, "air")
    for i, c in enumerate(CELLS):
        steel = c.tag in METAL
        if c.tag in ("station", "woods", "tunnel") or c.y <= 1:
            continue
        for x, z in beside(i):
            if on_track(x, c.y - 1, z) or any(r - 1 == c.y - 1 for r in RAILS.get((x, z), ())):
                continue
            if steel:
                d.set(x, c.y - 1, z, YELLOW if (i // 2) % 2 or t.curve(i) else WHITE)
                continue
            d.set(x, c.y - 1, z, "wood")
            if c.y > 3 and not on_track(x, c.y, z) and d.get(x, c.y, z) is None:
                d.set(x, c.y, z, "wood_fence")


# ---------------------------------------------------------------- down in the bank, under the pond and out again

def tunnel():
    cells = [c for c in CELLS if c.tag in ("drop", "tunnel", "front") and c.y <= 2 and c.z >= 62 and c.x >= 58]
    hollow = {}
    for c in cells:
        slope = c.tag != "tunnel"
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if c.tag == "tunnel" or c.tag == "drop" and b == 0 or c.tag == "front" and a == 0:
                    at = (c.x + a, c.z + b)
                    low = c.y if at not in hollow else min(c.y, hollow[at][0])
                    high = c.y + (3 if slope else 2)
                    high = high if at not in hollow else max(high, hollow[at][1])
                    hollow[at] = (low, high)
    open_air = lambda x, z: z <= 69 or x <= 63 and z >= 80
    for (x, z), (low, high) in hollow.items():
        if low > 0:
            continue
        d.set(x, low - 1, z, "foundation" if (x + z) % 3 else "cobbles")
        d.box(x, low, z, x, 0 if open_air(x, z) else high, z, "air")
        if not open_air(x, z):
            wet = pond(x, z) > 0
            rib = (x + z) % 4 == 0
            d.set(x, high + 1, z, ("prismarine_bricks" if rib else "light_blue_stained_glass") if wet else "foundation")
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                wall = (x + a, z + b)
                if wall in hollow and hollow[wall][0] <= 0 or not (a or b):
                    continue
                top = 0 if open_air(x, z) else high + 1
                for y in range(low - 1, top + 1):
                    wet = pond(*wall) and y > -pond(*wall) and y < high + 1
                    if y > 0 and not open_air(x, z) and high + 1 <= 0:
                        continue
                    d.set(wall[0], y, wall[1], ("prismarine_bricks" if (wall[0] + wall[1]) % 4 == 0 else "light_blue_stained_glass") if wet else "foundation")
    return hollow


HOLLOW = tunnel()
lay_track()

# ---------------------------------------------------------------- wood: bents every few blocks, tied together and braced

class Trestle:
    """Everything below one straight piece of track. `axis` is the way it runs, `middle` its row, `height` the layer where the legs start to spread."""

    def __init__(self, axis, middle, places, low_side=2, high_side=2, height=48, spread=12, most=(9, 9), light=False):
        self.axis, self.middle, self.height, self.spread, self.most = axis, middle, height, spread, most
        self.near, self.light = (low_side, high_side), light
        self.tops = {}
        for c in CELLS:
            along, across = (c.x, c.z) if axis == "x" else (c.z, c.x)
            if across == middle and along in places:
                self.tops[along] = c.y - 1
        self.build()

    def leg(self, side, y):
        out = self.near[side] + min(self.most[side], max(0, self.height - y) // self.spread)
        return self.middle + (out if side else -out)

    def put(self, along, y, across, block):
        put(*((along, y, across) if self.axis == "x" else (across, y, along)), block)

    def run(self, a1, y1, c1, a2, y2, c2, block):
        run(*((a1, y1, c1, a2, y2, c2) if self.axis == "x" else (c1, y1, a1, c2, y2, a2)), block)

    def build(self):
        cross = "z" if self.axis == "x" else "x"
        order = sorted(self.tops)
        for a in order:
            top = self.tops[a] - 1
            if top < 1:
                continue
            self.run(a, top, self.leg(0, top), a, top, self.leg(1, top), beam(cross))
            for side in (0, 1):
                for y in range(top, 0, -1):
                    self.put(a, y, self.leg(side, y), beam("y"))
                    if self.leg(side, y) != self.leg(side, y - 1):
                        self.put(a, y - 1, self.leg(side, y), beam("y"))
                self.put(a, 1, self.leg(side, 1), "foundation")
            for y in range(top - 1, 0, -1) if not self.light else ():
                self.put(a, y, self.middle, beam("y"))
            for y in range(6, top - 1, 6):
                self.run(a, y, self.leg(0, y), a, y, self.leg(1, y), beam(cross))
            for y in range(0, top - 2, 6) if not self.light else ():
                low, high = self.leg(0, y), self.leg(1, y + 6)
                if (y // 6 + a) % 2:
                    low, high = self.leg(1, y), self.leg(0, y + 6)
                self.run(a, max(1, y), low, a, min(top, y + 6), high, "wood")
        for n, (a, b) in enumerate(zip(order, order[1:])):
            low = min(self.tops[a], self.tops[b]) - 1
            if b - a > 8:
                continue
            for side in (0, 1):
                for y in range(6, low, 6):
                    self.run(a, y, self.leg(side, y), b, y, self.leg(side, y), beam(self.axis))
                    if y % 12 == 0:
                        self.run(a, y + 1, self.leg(side, y), b, y + 1, self.leg(side, y), "wood_fence")
                for y in range(0, low, 6):
                    up = y + 6
                    p, q = (a, b) if (n + y // 6) % 2 else (b, a)
                    if up <= max(self.tops[q] - 1, 0) and low >= 3:
                        self.run(p, max(1, y), self.leg(side, y), q, up, self.leg(side, up), "wood") if not self.light else None


def bend(cells, every=3):
    """Below a bend: a post under every third block, with ties from one to the next."""
    last = None
    for c in cells[1::every]:
        rest(c.x, c.y - 2, c.z, beam("y"))
        for y in range(6, c.y - 2, 6):
            if last and max(abs(last.x - c.x), abs(last.z - c.z)) < 5 and y < last.y - 2:
                run(last.x, y, last.z, c.x, y, c.z, "wood")
        last = c


def tagged(*tags):
    return [c for c in CELLS if c.tag in tags]


STAIR = (18, 19)
ROW = [(i, c) for i, c in enumerate(CELLS) if c.z == 16 and 9 <= c.x <= 69 and c.tag in ("woods", "lift", "crest")]
for i, c in ROW:
    keep(c.x, c.y - 1, 18, c.x, c.y + 3, 19)
keep(64, 47, 17, 69, 52, 23)
keep(34, 1, 60, 61, 16, 73), keep(78, 1, 23, 93, 13, 39), keep(76, 1, 60, 86, 10, 68), keep(39, 1, 88, 55, 22, 94), keep(79, 1, 41, 92, 6, 43), keep(60, 1, 66, 76, 7, 72), keep(60, 1, 80, 64, 7, 84), keep(82, 1, 76, 90, 5, 79), keep(43, 1, 73, 59, 5, 79), keep(18, 1, 28, 38, 20, 48)
for x1, z1, x2, z2 in PATHS[1:]:
    keep(x1, 1, z1, x2, 4, z2)
for x in range(40, 56):                                 # the way in is an arch
    for z in range(78, 87):
        if abs(x - 47) <= 2:
            keep(x, 1, z, x, 9 - abs(x - 47) // 2, z)

Trestle("x", 16, [*range(14, 64, 4), 66, 69], 2, 5, most=(2, 4))
Trestle("z", 70, range(17, 66, 4), 2, 2, most=(2, 9))
Trestle("x", 82, [58, 54, 50, 44, 40, 36, 28, 24, 20, 16], height=14, spread=9, light=True)
Trestle("z", 11, [77, 73, 69, 63], height=10, spread=9, light=True)
Trestle("x", 56, [16, 20], height=8, spread=9, light=True)
Trestle("z", 26, [52], height=8, spread=9, light=True)
Trestle("z", 63, [43, 49, 55, 60], height=8, spread=9)
bend([c for c in CELLS if c.tag in ("front", "west", "giant") and t.curve(where[c.at])])

# ---------------------------------------------------------------- steel: slanting legs and arms


def post(x, y, z, block=STEEL):
    """A round leg with a pink collar on top, and its foot in concrete."""
    rest(x, y, z, block)
    put(x, y, z, PINK)


def straddle(c, across, lean=5):
    """Two legs below one cell of steel track, `across` from it."""
    dx, dz = SIDES[across]
    wide = max(2, (c.y - 2) // lean)
    for sign in (-1, 1):
        run(c.x, c.y - 2, c.z, c.x + dx * wide * sign, 1, c.z + dz * wide * sign, STEEL)
        put(c.x + dx * (wide + 1) * sign, 1, c.z + dz * (wide + 1) * sign, "foundation")
    d.set(c.x, c.y - 2, c.z, PINK) if d.get(c.x, c.y - 2, c.z) else None


for c in tagged("giant", "tree"):
    if (c.x, c.z) in ((44, 27), (44, 22), (44, 12), (44, 8), (56, 9), (56, 13), (56, 21)):
        straddle(c, "east")
    if (c.x, c.z) in ((48, 4), (52, 4)):
        straddle(c, "south", 9)
for c in tagged("tree", "helix"):
    if (c.x, c.z) in ((60, 26),):
        straddle(c, "south", 9)
HX, HZ = 54, 42                                         # the middle of the helix
for x, z in ((65, 42), (43, 42), (54, 53), (54, 31), (61, 49), (61, 35), (47, 49), (47, 35)):
    inner = abs(x - HX) == abs(z - HZ)
    ox, oz = (0 if x == HX else 1 if x < HX else -1), (0 if z == HZ else 1 if z < HZ else -1)
    if inner:
        x, z = x + (1 if x > HX else -1), z + (1 if z > HZ else -1)
    passes = sorted((c.y for c in tagged("helix") if abs(c.x - x) <= 2 and abs(c.z - z) <= 2), reverse=True)
    top = passes[0]
    for y in range(top, 0, -1):
        put(x, y, z, PINK if y % 6 == 1 else STEEL) if not on_track(x, y, z) else None
    for dy in passes:
        for k in (1, 2):
            at = (x + ox * k, dy - 1, z + oz * k)
            if not on_track(*at) and d.get(*at) is None and any(c.y == dy and abs(c.x - at[0]) + abs(c.z - at[2]) <= 1 for c in tagged("helix")):
                d.set(*at, PINK)
    put(x - ox, 1, z, "foundation"), put(x, 1, z - oz, "foundation")

# ---------------------------------------------------------------- the stairs beside the lift hill

for i, c in ROW:
    x, y = c.x, c.y
    for z in (*STAIR, 20):
        d.clear(x, y, z, x, y + 2, z)
    if t.climbs(i) or t.falls(i):
        for z in STAIR:
            d.set(x, y, z, stairs("wood", "east" if t.climbs(i) else "west"))
            if y > 1:
                d.set(x, y - 1, z, "wood")
        d.set(x, y, 20, "wood"), d.set(x, y + 1, 20, "wood_fence")
    elif y > 1:
        d.box(x, y - 1, 18, x, y - 1, 20, "wood")
        d.set(x, y, 20, "wood_fence")
    if x % 8 == 2 and y > 1:                            # lamps along the way up
        high = y + 2 if t.climbs(i) or t.falls(i) else y + 1
        d.set(x, high, 20, "wood_fence"), d.set(x, high + 1, 20, LAMP)

# halfway: a landing with a bench and a view
d.box(32, 23, 20, 35, 23, 23, "wood")
d.clear(33, 24, 20, 34, 24, 20)
for x, z in ((32, 21), (32, 22), (32, 23), (33, 23), (34, 23), (35, 23), (35, 22), (35, 21), (35, 20)):
    d.set(x, 24, z, "wood_fence")
d.set(33, 24, 22, stairs("wood", "south")), d.set(34, 24, 22, stairs("wood", "south"))
run(32, 22, 22, 32, 18, 21, "wood"), run(35, 22, 22, 35, 18, 21, "wood")
d.box(32, 22, 20, 32, 22, 23, beam("z")), d.box(35, 22, 20, 35, 22, 23, beam("z"))

# ---------------------------------------------------------------- the top

d.box(64, 47, 17, 69, 47, 24, "wood")
d.clear(64, 48, 17, 69, 51, 24)
for x in range(65, 70):
    d.set(x, 48, 24, "wood_fence")
d.box(65, 48, 20, 65, 48, 23, "wood_fence"), d.set(64, 48, 20, "wood_fence")
d.box(64, 47, 21, 64, 47, 24, None), d.clear(64, 47, 21, 64, 47, 24)
for x in range(64, 69):
    d.set(x, 48, 17, "wood_fence")
d.box(69, 48, 21, 69, 48, 23, "wood_fence"), d.box(69, 48, 18, 69, 48, 19, "wood_fence"), d.set(69, 48, 17, "wood_fence")
d.set(69, 47, 20, beam("y"))                            # planks may turn to dust one day, beams do not
d.set(69, 48, 20, "stone_button[face=floor,facing=north]")
for x, z in ((65, 24), (69, 24)):
    d.box(x, 46, z, x, 41, z, beam("y")), d.box(x, 48, z, x, 50, z, beam("y")), d.set(x, 51, z, LAMP)
run(65, 46, 23, 65, 42, 21, "wood"), run(69, 46, 23, 69, 42, 21, "wood")
d.set(66, 48, 23, stairs("wood", "south")), d.set(67, 48, 23, stairs("wood", "south"))
d.set(68, 48, 23, "wood_fence"), d.set(68, 49, 23, "observer[facing=north]")
d.loot(66, 48, 20, "treasure", "east"), d.set(66, 48, 21, "barrel[facing=up]"), d.set(66, 49, 21, "potted_poppy")

TIMERS = [timer(d, t, where[34, 24, 16], "north"), timer(d, t, where[70, 48, 18], "east")]
for x in range(33, 38):                                 # both stand on a shelf of their own, behind a rail
    d.set(x, 23, 11, "wood_fence") if x < 37 else None
d.box(35, 22, 13, 35, 22, 15, "wood"), d.box(33, 22, 12, 33, 22, 14, "wood")
for z in range(17, 22):
    d.set(75, 47, z, "wood_fence"), d.set(75, 46, z, "wood")
d.box(71, 46, 19, 73, 46, 19, "wood"), d.box(71, 46, 17, 74, 46, 17, "wood"), d.box(71, 46, 21, 74, 46, 21, "wood")
for x in range(72, 75):
    d.set(x, 47, 17, "wood_fence"), d.set(x, 47, 21, "wood_fence")
run(74, 45, 18, 72, 43, 18, "wood"), run(74, 45, 20, 72, 43, 20, "wood")
run(34, 21, 12, 34, 19, 13, "wood"), run(36, 21, 12, 36, 19, 13, "wood")

# a star with a face, over everything
SX, SY = 67, 54


def star(cx, cy, r, paint, points=5):
    """A star standing upright: calls paint(x, y, edge) for all of its blocks."""
    def deep(x, y):
        a = (math.degrees(math.atan2(x - cx, y - cy)) % 72 + 72) % 72
        a = min(a, 72 - a)
        rad = math.hypot(x - cx, y - cy)
        # the distance to the slanting line from a tip to the next notch
        tip, notch = (0, r), (math.sin(math.radians(36)) * r * 0.5, math.cos(math.radians(36)) * r * 0.5)
        px, py = math.sin(math.radians(a)) * rad, math.cos(math.radians(a)) * rad
        nx, ny = tip[1] - notch[1], notch[0] - tip[0]
        size = math.hypot(nx, ny)
        return ((tip[0] - px) * nx + (tip[1] - py) * ny) / size
    for x in range(math.floor(cx - r) - 1, math.ceil(cx + r) + 2):
        for y in range(math.floor(cy - r) - 1, math.ceil(cy + r) + 2):
            inner = deep(x, y)
            if inner > -0.45:
                paint(x, y, inner < 0.75)


def face(x, y, edge):
    d.set(x, y, 13, PINK if edge else YELLOW)
    d.set(x, y, 12, PINK if edge else YELLOW)


star(SX, SY, 7.4, face)
for z in (13, 12):
    for sign in (-1, 1):
        d.box(SX + 2 * sign, SY + 1, z, SX + 2 * sign, SY + 2, z, "black_concrete")
    for x, y in ((-2, -1), (-1, -2), (0, -2), (1, -2), (2, -1)):
        d.set(SX + x, SY + y, z, "black_concrete")
for x in (SX - 3, SX + 3):
    rest(x, SY, 14, beam("y"))
for z in (14, 11):
    for x, y in ((SX, SY + 6), (SX - 6, SY + 2), (SX + 6, SY + 2)):
        d.set(x, y, z, LAMP)



# ---------------------------------------------------------------- leaves and trunks

LEAF = "wood_leaves[persistent=true]"


def blob(cx, cy, cz, r, flat=1.3, block=LEAF):
    """A cloud of leaves that makes way for everything."""
    for x in range(math.floor(cx - r - 1), math.ceil(cx + r + 2)):
        for y in range(math.floor(cy - r), math.ceil(cy + r + 1)):
            for z in range(math.floor(cz - r - 1), math.ceil(cz + r + 2)):
                if y > 1 and math.sqrt((x - cx) ** 2 + ((y - cy) * flat) ** 2 + (z - cz) ** 2) <= r - 0.9 + chance(x, y, z, 21) * 1.2:
                    put(x, y, z, block)


def old_tree(x, z, high, wide=3.2, lean=0):
    """A forest tree: bare below, a crown of several clouds."""
    if not inside(x, z) or any(d.get(x, y, z) for y in (1, 2)) or near_track(x, 2, z):
        return
    for y in range(1, high + 1):
        put(x + round(lean * y / high), y, z, log("wood_log"))
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if chance(x + a, 3, z + b) < 0.45:
            put(x + a, 1, z + b, log("wood_log"))
    for k in range(3 if high > 9 else 2):
        a = chance(x, k, z, 31) * 6.28
        out = wide * 0.55 * (k > 0)
        cx, cy, cz = x + lean + math.cos(a) * out, high - k * 1.7 + 0.5, z + math.sin(a) * out
        if k:
            run(x + lean, cy - 2, z, round(cx), round(cy), round(cz), log("wood_log"))
        blob(cx, cy, cz, wide * (1 - k * 0.1))


# ---------------------------------------------------------------- the giant in the mountain

GX, GZ = 27.5, 36.5
TOP = 24


def rock_height(x, z):
    e = ellipse(x, z, GX, GZ, 14.2, 11.2)
    return -1 if e >= 1 else TOP * (1 - e * e) ** 0.55 * (0.86 + smooth(x, z, 4, 12) * 0.28)


HEIGHT = {(x, z): rock_height(x, z) for x in range(8, 48) for z in range(20, 54)}


def solid(x, y, z):
    return y <= HEIGHT.get((x, z), -1)


def stone(x, y, z):
    n = chance(x, y, z, 2) * 0.5 + smooth(x + y, z - y, 4, 14) * 0.5
    return "stone" if n < 0.34 else "andesite" if n < 0.5 else "cobblestone" if n < 0.6 else "mossy_cobblestone" if n < 0.7 else "tuff"


CAVE = set()
for (x, z), high in HEIGHT.items():
    for y in range(1, math.ceil(high) + 1):
        if not solid(x, y, z):
            continue
        if all(solid(x + a, y + b, z + c) for a, b, c in ((2, 0, 0), (-2, 0, 0), (0, 0, 2), (0, 0, -2), (0, 2, 0), (1, 1, 1), (-1, 1, 1), (1, 1, -1), (-1, 1, -1))):
            CAVE.add((x, y, z))
        elif not near_track(x, y, z) and d.get(x, y, z) in (None, "wood_fence"):
            d.set(x, y, z, stone)
        elif d.get(x, y, z) in (beam("y"), beam("x"), beam("z"), "wood") and not near_track(x, y, z):
            d.set(x, y, z, stone)
for x, y, z in CAVE:
    if y == 1:
        d.set(x, 0, z, ("deepslate", "tuff", "cobbled_deepslate", "smooth_basalt")[int(chance(x, 0, z, 6) * 4)])
    if (x, y + 1, z) not in CAVE and chance(x, y, z, 8) < 0.16 and not near_track(x, y - 1, z) and y > 6:
        d.set(x, y, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")

# his face looks south, over the station
FX, FY = 26, 11


def front(x, y):
    g = 1 - ((x - FX) / 9.6) ** 2 - ((y - FY) / 12.5) ** 2
    return None if g < 0 else 45 + round(4.4 * math.sqrt(g))


mouth = lambda x, y: ((x - FX) / 5.6) ** 2 + ((y - 7.6) / 4.6) ** 2
for x in range(16, 37):
    for y in range(1, 24):
        f = front(x, y)
        if f is None:
            continue
        for z in range(42, f + 1):
            if mouth(x, y) <= 1:
                if not near_track(x, y, z) and d.get(x, y, z) != "wood":
                    d.clear(x, y, z, x, y, z)
                continue
            if near_track(x, y, z):
                continue
            hair = y < 4 or abs(x - FX) > 6.5 and y < 13 - (x + y) % 2
            block = "white_terracotta" if z > 43 else stone(x, y, z)
            if mouth(x, y) <= 1.55 and z >= f - 1:
                block = "red_terracotta"
            elif mouth(x, y) <= 1.5:
                block = "crimson_planks" if (x + y) % 3 else "red_terracotta"
            elif hair and z >= f - 1:
                block = "moss_block" if chance(x, y, z, 9) < 0.35 else LEAF
            d.set(x, y, z, block)
        if f and mouth(x, y) > 1.55 and (y < 5 or abs(x - FX) > 6) and y < 12 and chance(x, y, 1, 9) < 0.75:
            put(x, y, f + 1, LEAF)                       # his beard sticks out
for x in range(FX - 2, FX + 3):                         # his tongue, with the track on it
    for z in range(43, 54):
        y = 5 if z < 52 else 4
        d.set(x, y, z, "pink_terracotta" if x != FX else "red_terracotta")
        if z == 53:
            d.set(x, 3, z, "pink_terracotta")
for x, y, tall in ((22, 11, 1), (23, 11, 2), (25, 12, 1), (27, 12, 1), (29, 11, 2), (30, 11, 1)):
    f = front(x, y + 1) or 48
    for k in range(tall):
        if not near_track(x, y - k, f):
            d.set(x, y - k, f, "quartz_block"), d.set(x, y - k, f - 1, "quartz_block")
for x in (22, 23, 29, 30):
    f = front(x, 4)
    d.set(x, 5, f, "quartz_block"), d.set(x, 4, f, "red_terracotta")
PUPILS = []
for sign in (-1, 1):
    ex = FX + 4.5 * sign
    for x in range(math.floor(ex - 3), math.ceil(ex + 4)):
        for y in range(13, 21):
            r = math.hypot(x - ex, (y - 17) * 1.1)
            f = front(x, y) or 46
            if r < 2.7:
                d.box(x, y, 45, x, y, f, WHITE)
                d.clear(x, y, f, x, y, f) if r < 1.7 else None
    px = round(ex - 0.5 * sign)
    for a in (0, 1):                                    # he squints at his own nose
        for b in (16, 17, 18):
            x = px - a * sign
            f = front(x, b) or 47
            d.clear(x, b, f, x, b, f + 1), d.set(x, b, f - 1, LAMP if (a, b) == (0, 18) else "iron_bars" if b == 16 else "black_concrete")
            PUPILS.append((x, b, f - 1)) if b == 16 else None
    for k in range(6):                                  # bushy brows
        x = round(ex - 2.5 + k)
        for y in (20, 21):
            f = (front(x, y) or 45) + 1
            d.set(x, y + (k in (2, 3)) * (sign > 0), f, LEAF), d.set(x, y, f - 1, LEAF)
for y in range(12, 18):                                 # a nose like a potato
    for x in range(FX - 2, FX + 3):
        for z in range(47, 54):
            if ((x - FX) / 2.4) ** 2 + ((y - 14) / 2.5) ** 2 + ((z - 49) / 3.6) ** 2 < 1:
                d.set(x, y, z, "pink_terracotta")
for c in CELLS:                                         # nothing of him may reach into the way
    if c.tag == "giant" and c.z > 41:
        for a in (-1, 0, 1):
            d.clear(c.x + a, c.y if a == 0 else c.y + 1, c.z, c.x + a, c.y + 3, c.z) if a else d.clear(c.x, c.y + 1, c.z, c.x, c.y + 3, c.z)

# inside: a trestle, and what is left of a dragon
for c in tagged("giant"):
    if (c.x, c.y, c.z) in CAVE and (c.x + c.z) % 4 == 0:
        rest(c.x, c.y - 2, c.z, beam("y"))
BONE = lambda axis: f"bone_block[axis={axis}]"
for x in (32, 34, 36, 38):
    for k in range(0, 200):
        a = math.pi * k / 199
        z, y = 33 - math.cos(a) * 4.6, 1 + math.sin(a) * 11.4
        at = (x, round(y), round(z))
        if not near_track(*at) or abs(at[2] - 33) > 1 and not on_track(*at):
            if d.get(*at) is None:
                d.set(*at, BONE("y") if y < 9 else BONE("z"))
for x in range(31, 40):
    if solid(x, 13, 33):
        d.set(x, 13, 33, BONE("x")), d.set(x, 14, 33, "bone_block[axis=y]") if x % 2 else None
for (x, y), (x2, y2) in (((31, 12), (30, 11)), ((30, 11), (29, 8)), ((29, 8), (28, 5))):
    run(x, y, 31, x2, y2, 30, BONE("y"))
d.box(26, 1, 28, 29, 3, 31, "bone_block"), d.box(22, 1, 29, 25, 1, 30, "bone_block"), d.box(22, 3, 29, 25, 3, 30, "bone_block")
d.set(27, 3, 28, LAMP), d.set(27, 3, 31, LAMP), d.set(26, 3, 28, "black_concrete"), d.set(26, 3, 31, "black_concrete")
for x in (22, 24):
    d.set(x, 2, 29, "quartz_block"), d.set(x, 2, 30, "quartz_block")
d.set(29, 4, 28, BONE("y")), d.set(29, 4, 31, BONE("y")), d.set(30, 5, 28, BONE("x")), d.set(30, 5, 31, BONE("x"))
for x, y, z in ((34, 1, 31), (35, 1, 31), (35, 1, 32), (36, 1, 32), (34, 1, 34), (35, 1, 34), (36, 1, 35), (36, 1, 31), (35, 2, 31), (37, 1, 34)):
    d.set(x, y, z, "yellow_glazed_terracotta" if (x + z) % 2 else YELLOW)      # the hoard, of plaster
d.loot(34, 1, 32, "home", "west")
for x, z, tall, colour in ((21, 33, 4, "purple"), (22, 33, 2, "magenta"), (30, 39, 5, "pink"), (31, 39, 3, "purple"), (31, 40, 2, "magenta"), (36, 38, 3, "light_blue"), (22, 40, 3, "pink")):
    if (x, 1, z) in CAVE:
        d.box(x, 1, z, x, tall, z, colour + "_stained_glass"), d.set(x, 1, z, "amethyst_block"), d.set(x, 2, z, LAMP)
FREE |= CAVE
# a stair behind the scenery, up to a room behind his eyes
d.box(19, 14, 38, 33, 14, 43, lambda x, y, z: None if near_track(x, y, z) else "wood")
d.box(19, 15, 38, 33, 19, 44, lambda x, y, z: d.clear(x, y, z, x, y, z) if d.get(x, y, z) and not split(d.get(x, y, z))[0].startswith(("white", "black", "redstone")) and z < 44 else None)
d.walls(18, 14, 37, 34, 20, 44, lambda x, y, z: "wood" if d.get(x, y, z) is None or z == 37 else None)
d.box(18, 20, 37, 34, 20, 44, lambda x, y, z: "wood" if d.get(x, y, z) is None else None)
d.flight(20, 1, 30, "south", 14, 2, "wood", "wood")
for i in range(13):
    d.set(21, 2 + i, 30 + i, "wood_fence") if i > 1 else None
d.box(21, 15, 38, 21, 15, 41, "wood_fence")
for x, y, z in PUPILS:                                  # one sees out below the pupils
    d.clear(x, y, 44, x, y, z - 1)
for sign in (-1, 1):
    d.set(FX + (7 if sign > 0 else -6), 16, 44, "barrel[facing=up]") if sign > 0 else d.set(24, 15, 42, stairs("wood", "north"))
d.bed(31, 15, 39, "east", "pink"), d.set(33, 15, 41, "crafting_table"), d.set(33, 16, 41, "flower_pot"), d.loot(28, 15, 38, "home", "south")
d.set(27, 15, 38, "bookshelf"), d.set(27, 16, 38, "potted_fern"), d.set(26, 19, 41, LAMP)
d.box(25, 15, 40, 29, 15, 41, lambda x, y, z: "yellow_carpet" if (x + z) % 2 else "pink_carpet")
# two ways in on foot: a door for the staff in the west, and the back, where he is only laths and canvas
for x in range(12, 20):
    for y in (1, 2, 3):
        d.clear(x, y, 36, x, y, 37)
    d.set(x, 0, 36, "dirt_path"), d.set(x, 0, 37, "dirt_path")
for y in (1, 2, 3):
    d.set(15, y, 35, beam("y")), d.set(15, y, 38, beam("y"))
d.box(15, 4, 35, 15, 4, 38, beam("z")), d.set(14, 4, 36, LAMP)
for z in range(23, 31):
    d.clear(31, 1, z, 32, 3, z)
    d.set(31, 0, z, "dirt_path"), d.set(32, 0, z, "dirt_path")
for x in range(18, 41, 4):
    high = max((HEIGHT.get((x, z), -1) for z in range(25, 30)), default=0)
    for y in range(1, int(high)):
        z = next((z for z in range(22, 34) if solid(x, y, z)), 30) - 1
        put(x, y, z, beam("y"))
        if y % 4 == 0:
            for a in (1, 2, 3):
                zz = next((k for k in range(22, 34) if solid(x + a, y, k)), 30) - 1
                put(x + a, y, zz, "wood_fence")

# ---------------------------------------------------------------- the old tree that the track runs around

TX, TZ = 50, 10
for y in range(1, 44):
    r = 3.6 - y * 0.45 if y < 3 else max(1.0, 2.6 - y * 0.035)
    cx, cz = TX + math.sin(y / 9) * 0.9, TZ + math.cos(y / 11) * 0.7
    for x in range(TX - 5, TX + 6):
        for z in range(TZ - 5, TZ + 6):
            if math.hypot(x - cx, z - cz) <= r and not near_track(x, y, z):
                d.set(x, y, z, log("wood_log"))
for a, y, out, up, r in ((20, 20, 8, 5, 3.6), (95, 27, 9, 6, 4.6), (150, 22, 7, 5, 3.6), (215, 29, 8, 5, 4.4), (275, 24, 7, 7, 4.2), (330, 31, 8, 4, 4.4), (60, 35, 9, 4, 4.8), (120, 36, 8, 4, 4.4), (250, 37, 6, 4, 4.2), (0, 39, 5, 3, 4.2)):
    bx, bz = TX + math.cos(math.radians(a)) * out, TZ + math.sin(math.radians(a)) * out
    bz = max(3, bz)
    for w in (0, 1):
        run(TX, y + w, TZ, bx, y + up, bz, log("wood_log"))
    blob(bx, y + up + 1, bz, r + 0.9)
blob(TX, 46, TZ, 6), blob(TX + 4, 42, TZ + 3, 6), blob(TX - 5, 42, TZ + 1, 5.6)
for a in range(0, 360, 45):                             # roots
    run(TX + 3 * math.cos(math.radians(a)), 1, TZ + 3 * math.sin(math.radians(a)), TX + (5 + a % 2) * math.cos(math.radians(a)), 1, TZ + 5 * math.sin(math.radians(a)), log("wood_log", "x" if a % 180 < 45 else "z"))


# ---------------------------------------------------------------- the station

def striped(x):
    return PINK if x // 3 % 2 else YELLOW


d.box(35, 1, 61, 58, 2, 72, "foundation"), d.box(35, 3, 61, 58, 3, 72, lambda x, y, z: YELLOW if z in (65, 67) else "paving" if 62 <= z <= 71 and 36 <= x <= 57 else "trim")
d.clear(35, 1, 66, 46, 3, 66)
for x in range(35, 60):
    for c in CELLS:
        if c.z == 66 and c.x == x and c.tag == "station":
            d.set(x, c.y, 66, t.block(where[c.at]))
            d.set(x, c.y - 1, 66, "redstone_block" if c.kind == POWER else beam("x"))
            d.box(x, 1, 66, x, c.y - 2, 66, "foundation") if c.y > 2 else None
for x in range(35, 59):                                 # a low rail along the edges
    for z in (61, 72):
        if not (z == 61 and 37 <= x <= 40 or z == 72 and (55 <= x <= 57 or 36 <= x <= 38)):
            d.set(x, 4, z, "trim_wall")
for z in (*range(62, 65), *range(68, 72)):
    d.set(58, 4, z, "trim_wall"), d.set(35, 4, z, "trim_wall")
for z in (61, 72):                                      # steps down on both sides
    for x in (*range(37, 41),) if z == 61 else (*range(36, 39), *range(55, 58)):
        for k in range(3):
            at = (x, 3 - k, z + (k + 1) * (1 if z == 72 else -1))
            d.clear(at[0], 1, at[2], at[0], 5, at[2])
            d.set(*at, stairs("trim", "north" if z == 72 else "south"))
            d.box(at[0], 1, at[2], at[0], at[1] - 1, at[2], "foundation") if at[1] > 1 else None
# columns and a roof like half a barrel, in stripes
for x in (36, 41, 47, 52, 57):
    for z in (61, 72):
        d.box(x, 4, z, x, 12, z, WHITE), d.set(x, 4, z, "trim")
        inward = 1 if z == 61 else -1
        d.set(x, 8, z + inward, stairs("wood", "north" if z == 61 else "south", True)), d.set(x, 9, z + inward, beam("y"))
ARCH = {}
for z in range(59, 75):
    g = 1 - ((z - 66.5) / 7.9) ** 2
    ARCH[z] = 8 + round(6.4 * math.sqrt(max(0, g)))
for x in range(34, 60):
    for z, y in ARCH.items():
        beyond = ARCH.get(z - 1 if z < 66.5 else z + 1, y - 1)
        edge = x in (34, 59)
        for h in range(min(y, beyond + 1), y + 1):
            d.set(x, h, z, WHITE if edge else striped(x))
        if x in (36, 41, 47, 52, 57):
            d.set(x, y - 1, z, "wood") if 61 <= z <= 72 else None
    if x % 3 == 0:
        d.set(x, 13, 66, LAMP)
for x in (36, 41, 47, 52, 57):
    d.box(x, 8, 61, x, 8, 72, lambda x, y, z: "iron_chain[axis=z]" if 62 < z < 71 else None)
star(47, 15, 5.6, lambda x, y, edge: (d.set(x, y, 73, PINK if edge else YELLOW), d.set(x, y, 72, PINK)))
for x in (45, 49):
    d.box(x, 15, 73, x, 16, 73, "black_concrete")
for x, y in ((45, 14), (46, 13), (47, 13), (48, 13), (49, 14)):
    d.set(x, y, 73, "black_concrete")
# the edge of the platform: fences, gates, the button
for x in range(36, 58):
    if x < 44:
        d.set(x, 4, 65, "wood_fence"), d.set(x, 4, 67, "wood_fence")
    gate = x in (45, 47, 50, 53, 56)
    d.set(x, 4, 69, "wood_fence_gate[facing=north,open=" + ("true" if x in (47, 53) else "false") + "]" if gate else "wood_fence") if x > 42 else None
d.set(43, 4, 68, "wood_fence"), d.set(57, 4, 68, "wood_fence")
d.set(46, 4, 67, "stone_button[face=floor,facing=north]")
d.mark(46, 3, 66, "rail", "west", 0)
for x in (39, 44, 51):
    d.set(x, 4, 71, stairs("wood", "south")), d.set(x + 1, 4, 71, stairs("wood", "south"))
d.set(53, 4, 71, "composter"), d.set(41, 4, 71, "potted_pink_tulip"), d.set(49, 4, 71, "hay_block[axis=y]")
for x in (42, 43):
    d.set(x, 4, 62, stairs("wood", "north"))
d.set(46, 4, 62, "barrel[facing=up]"), d.set(46, 5, 62, "green_carpet"), d.set(45, 4, 62, "barrel[facing=up]"), d.set(45, 5, 62, "red_carpet")
# the man who pressed the button sat here, in a box of glass
d.box(49, 4, 61, 54, 4, 61, "wood"), d.box(49, 4, 63, 54, 4, 63, "wood"), d.box(49, 4, 61, 49, 4, 63, "wood"), d.box(54, 4, 61, 54, 4, 63, "wood")
d.walls(49, 5, 61, 54, 6, 63, "glass_pane"), d.box(48, 7, 61, 55, 7, 64, slab("wood"))
for x in (49, 54):
    for z in (61, 63):
        d.box(x, 4, z, x, 6, z, beam("y"))
d.door(49, 4, 62, "east"), d.set(49, 6, 62, "glass_pane")
for x in (51, 52, 53):
    d.set(x, 4, 63, "smooth_quartz")
d.clear(51, 5, 63, 53, 6, 63)
d.set(51, 5, 63, "lever[face=floor,facing=north,powered=false]"), d.set(52, 5, 63, "stone_button[face=floor,facing=north]"), d.set(53, 5, 63, "flower_pot")
d.set(52, 4, 62, stairs("wood", "north")), d.set(53, 4, 62, "barrel[facing=west]"), d.set(50, 7, 62, LAMP)
d.set(53, 5, 62, "bell[attachment=floor,facing=north]")

# ---------------------------------------------------------------- before the station: the queue

d.clear(45, 1, 73, 54, 3, 79)
for x in range(45, 55):
    for z in (73, 75, 77, 79):
        if not (z == 75 and x == 54 or z == 77 and x == 46):
            d.set(x, 1, z, "wood_fence")
for z in range(74, 80):
    if z != 74:
        d.set(45, 1, z, "wood_fence")
    if z != 78:
        d.set(54, 1, z, "wood_fence")
d.clear(54, 1, 78, 54, 1, 78)
for x, z in ((45, 75), (54, 77), (45, 79), (54, 73), (45, 73)):
    d.set(x, 2, z, PINK if (x + z) % 4 else YELLOW), d.set(x, 3, z, LAMP)
d.box(43, 1, 75, 43, 3, 75, "wood_fence"), d.set(43, 4, 75, YELLOW), d.set(44, 2, 75, "wood_fence"), d.set(43, 2, 74, "wood_fence")    # this tall
for x, z, colour in ((48, 76, "red"), (51, 74, "blue"), (47, 78, "orange")):
    d.set(x, 1, z, colour + "_carpet")
for x in (50, 51):                                      # people got bored at the corner
    d.set(x, 1, 76, "brown_mushroom") if x == 50 else d.set(x, 1, 78, "flower_pot")

# ---------------------------------------------------------------- the gate

for x1 in (40, 52):
    for y in range(1, 8):
        d.walls(x1, y, 90, x1 + 2, y, 92, PINK if y // 2 % 2 else YELLOW)
    d.box(x1, 1, 90, x1 + 2, 1, 92, "foundation")
    d.box(x1, 8, 90, x1 + 2, 8, 92, lambda x, y, z: stairs("trim", "south") if z == 90 else stairs("trim", "north") if z == 92 else "trim")
    d.set(x1 + 1, 9, 91, LAMP)
    side = x1 + 2 if x1 < 47 else x1
    d.clear(side, 2, 91, side, 3, 91), d.set(side, 1, 91, "smooth_quartz"), d.clear(x1 + 1, 1, 90, x1 + 1, 2, 90)      # a window for the tickets, and a door behind
    d.set(x1 + 1, 7, 91, "wood"), d.set(x1 + 1, 6, 91, LAMP), d.set(x1 + 1, 0, 91, "wood")
for x in range(43, 52):
    y = 6 + round(2 * math.sqrt(max(0, 1 - ((x - 47) / 4.8) ** 2)))
    d.box(x, y, 91, x, y + 1, 91, PINK if x % 2 else YELLOW)
star(47, 11, 4.4, lambda x, y, edge: d.set(x, y, 92, PINK if edge else YELLOW))
for x, y in ((46, 12), (48, 12), (46, 10), (47, 10), (48, 10)):
    d.set(x, y, 92, "black_concrete")
for x in (44, 47, 50):
    d.box(x, 1, 91, x, 2, 91, "iron_bars") if x != 47 else d.set(x, 1, 91, "wood_fence_gate[facing=north,open=true]")
for x in (43, 45, 46, 48, 49, 51):
    d.set(x, 1, 91, "wood_fence_gate[facing=north,open=" + ("true" if x in (45, 46, 48) else "false") + "]")
for x in range(1, 94):                                  # the fence, where the forest left it standing
    if not 40 <= x <= 54 and d.get(x, 1, 92) is None and smooth(x, 92, 6, 17) > 0.36:
        d.box(x, 1, 92, x, 3 if x % 6 == 0 else 2, 92, (PINK if x % 12 else YELLOW) if x % 6 == 0 else "iron_bars")
        d.set(x, 4, 92, "trim_slab[type=bottom]") if x % 6 == 0 else None

# ---------------------------------------------------------------- the slots in the bank

for a in range(-3, 4):                                  # the first: a pink hoop around the hole
    for y in range(1, 6):
        r = math.hypot(a, (y - 1) * 0.95)
        if 2.3 < r < 3.6 and not on_track(70 + a, y, 70):
            d.set(70 + a, y, 70, PINK if (a + y) % 2 else YELLOW)
d.box(69, 1, 70, 71, 1, 70, None)
for x in range(65, 76):
    for z in range(70, 74):
        if not pond(x, z) and (abs(x - 70) > 1 or z > 70):
            h = 2 - abs(x - 70) // 2 if z > 70 else 1 if 3 < abs(x - 70) < 5 else 0
            for y in range(1, h + 1):
                if d.get(x, y, z) is None and not on_track(x, y, z):
                    d.set(x, y, z, "grass" if y == h else "coarse_dirt")
for c in (1, -1):
    for z in range(66, 70):
        d.set(70 + 2 * c, 1, z, "trim_wall")
for x in range(60, 64):                                 # the second
    d.set(x, 1, 80, "trim_wall"), d.set(x, 1, 84, "trim_wall")
for z in range(80, 85):
    for y in (1, 2, 3):
        if not near_track(64, y, z) or abs(z - 82) > 1:
            d.set(64, y, z, YELLOW if (z + y) % 2 else PINK)
d.box(64, 3, 81, 64, 3, 83, PINK), d.set(64, 4, 82, YELLOW)

# the pump room, behind a door down there
d.box(61, -6, 84, 67, -2, 89, "foundation"), d.box(62, -5, 85, 66, -3, 88, "air"), d.box(62, -6, 85, 66, -6, 88, "waxed_cut_copper")
d.door(66, -5, 84, "south")
d.set(62, -5, 88, "cauldron"), d.box(62, -5, 86, 62, -4, 87, "waxed_copper_block"), d.set(63, -5, 87, "piston[facing=up]"), d.set(63, -5, 86, "iron_trapdoor[facing=east,half=bottom,open=true]")
d.set(62, -3, 87, "lightning_rod[facing=up]"), d.set(64, -2, 86, LAMP), d.set(62, -3, 86, "lightning_rod[facing=up]")
d.loot(65, -5, 88, "tools", "north"), d.set(66, -5, 88, "barrel[facing=up]"), d.set(66, -4, 88, "orange_carpet"), d.set(64, -5, 88, stairs("wood", "south"))

# ---------------------------------------------------------------- the pond: a landing and two swans

for x in range(83, 91):
    for z in (77, 78):
        d.set(x, 0, z, slab("wood", True) if pond(x, z) else "wood")
    if x % 3 == 2:
        d.box(x, -2 if pond(x, 76) else 1, 76, x, 1, 76, beam("y")), d.set(x, 2, 76, LAMP if x == 86 else slab("wood"))
d.set(83, 1, 77, "wood_fence")


def swan(x, z, facing, tint=PINK):
    """A boat for two with pedals. Its breast looks towards `facing`."""
    (fx, fz), (wx, wz) = SIDES[facing], SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    at = lambda f, y, w, block: d.set(x + fx * f + wx * w, y, z + fz * f + wz * w, block)
    for f in range(-2, 3):
        for w in (-1, 0, 1):
            if abs(f) < 2 or w == 0:
                at(f, 0, w, WHITE)
        for w in (-1, 1):
            if abs(f) < 2:
                at(f, 1, w, WHITE)
    at(-2, 1, 0, WHITE), at(-3, 2, 0, "quartz_slab[type=bottom]"), at(-3, 1, 0, WHITE), at(2, 1, 0, WHITE)
    at(-1, 1, 0, stairs("birch", opposite(facing))), at(0, 1, 0, "light_gray_carpet")
    for y in (2, 3, 4):
        at(2 + (y == 2), y, 0, WHITE)
    at(3, 1, 0, WHITE), at(3, 4, 0, "orange_concrete"), at(1, 2, 0, tint)


swan(79, 74, "west"), swan(80, 85, "north", YELLOW)
for x in range(66, 92):
    for z in range(68, 92):
        if pond(x, z) and d.get(x, 1, z) is None and d.get(x, 0, z) == "water" and chance(x, 4, z) < 0.09 and d.get(x, 0, z + 1) == "water":
            d.set(x, 1, z, "lily_pad")

# ---------------------------------------------------------------- the picture of the fall, for those who wanted to pay for it

d.box(77, 0, 61, 85, 0, 67, "wood"), d.walls(77, 1, 61, 85, 4, 67, "wall")
d.box(78, 1, 62, 84, 4, 66, None), d.clear(78, 1, 62, 84, 4, 66)
d.box(79, 2, 61, 83, 3, 61, None), d.clear(79, 2, 61, 83, 3, 61), d.box(79, 1, 61, 83, 1, 61, "smooth_quartz")
d.box(78, 4, 60, 84, 4, 60, lambda x, y, z: slab("wood", True))
d.gable_roof(76, 60, 86, 68, 5, "x", "roof", "wall")
d.door(77, 1, 64, "east"), d.clear(77, 1, 65, 77, 2, 65)
for x in range(79, 84):                                 # the pictures themselves
    for y in (2, 3):
        d.set(x, y, 66, ("pink_glazed_terracotta", "light_blue_glazed_terracotta", "lime_glazed_terracotta", "magenta_glazed_terracotta", "gray_concrete")[(x * 3 + y * 2) % 5])
d.box(79, 1, 65, 80, 1, 65, "bookshelf"), d.set(84, 1, 63, "barrel[facing=up]"), d.set(84, 2, 63, "red_candle[candles=2,lit=false]"), d.set(84, 1, 66, "cauldron"), d.set(83, 1, 65, stairs("wood", "south"))
d.box(81, 5, 64, 81, 9, 64, "wood"), d.set(81, 4, 64, LAMP)
d.box(73, 1, 62, 73, 2, 62, "wood_fence"), d.set(73, 3, 62, "observer[facing=west]"), d.set(74, 3, 62, "iron_trapdoor[facing=east,half=top,open=false]")     # aimed at the track
d.box(81, 1, 58, 81, 3, 58, "light_blue_concrete"), d.box(82, 1, 58, 82, 3, 58, PINK), d.box(83, 1, 58, 83, 3, 58, "light_blue_concrete"), d.clear(82, 2, 58, 82, 2, 58)   # put your head through here

# ---------------------------------------------------------------- the workshop

WX1, WZ1, WX2, WZ2 = 79, 24, 92, 38
d.box(WX1, 0, WZ1, WX2, 0, WZ2, lambda x, y, z: "paving_2" if (x + z) % 5 else "paving"), d.walls(WX1, 1, WZ1, WX2, 6, WZ2, "wall")
for z in (WZ1, WZ2):
    for x in (WX1, 83, 88, WX2):
        d.box(x, 1, z, x, 6, z, "accent")
    for x in (85, 86, 90):
        d.box(x, 3, z, x, 4, z, "glass_pane")
for z in (WZ1, 28, 34, WZ2):
    d.box(WX2, 1, z, WX2, 6, z, "accent")
for z in (30, 31, 32, 36):
    d.box(WX2, 3, z, WX2, 4, z, "glass_pane")
d.clear(WX1, 1, 28, WX1, 4, 33), d.box(WX1, 5, 27, WX1, 5, 34, beam("z")), d.box(WX1, 1, 27, WX1, 5, 27, beam("y")), d.box(WX1, 1, 34, WX1, 5, 34, beam("y"))
for k, z in enumerate((26, 35)):                        # its doors, slid aside
    d.box(WX1 - 1, 1, z - 1, WX1 - 1, 4, z + 1, "wood")
    d.box(WX1 - 1, 2, z - 1, WX1 - 1, 2, z + 1, PINK)
d.gable_roof(WX1 - 1, WZ1 - 1, WX2 + 1, WZ2 + 1, 7, "x", "roof", "wall")
for x in (82, 86, 90):
    d.box(x, 7, WZ1 + 1, x, 7, WZ2 - 1, beam("z")), d.set(x, 6, 31, LAMP)
d.door(85, 1, WZ2, "north")


def car(x, y, z):
    """One car of the train, four long, its nose in the west."""
    d.box(x, y, z, x + 3, y, z + 2, PINK), d.box(x + 1, y + 1, z + 1, x + 3, y + 1, z + 1, None)
    d.set(x, y + 1, z, PINK), d.set(x, y + 1, z + 2, PINK), d.set(x, y + 1, z + 1, YELLOW), d.set(x - 1, y, z + 1, YELLOW)
    for w in (0, 2):
        d.box(x + 1, y + 1, z + w, x + 3, y + 1, z + w, YELLOW)
    d.set(x + 1, y + 1, z + 1, stairs("crimson", "east")), d.set(x + 3, y + 1, z + 1, stairs("crimson", "east"))
    d.set(x + 2, y + 1, z + 1, "iron_bars")
    for a in (0, 3):
        for w in (0, 2):
            d.set(x + a, y - 1, z + w, "polished_blackstone_wall")


car(84, 3, 30)
d.box(83, 1, 30, 88, 1, 30, "iron_block"), d.box(83, 1, 32, 88, 1, 32, "iron_block"), d.set(84, 1, 31, "barrel[facing=up]")
d.set(85, 2, 29, "scaffolding[bottom=false,distance=0]"), d.set(85, 1, 29, "scaffolding[bottom=false,distance=0]"), d.set(86, 1, 33, stairs("wood", "north"))
for z, block in ((25, "stonecutter[facing=south]"), (26, "anvil[facing=south]"), (27, "crafting_table"), (36, "grindstone[face=floor,facing=west]"), (37, "smithing_table")):
    d.set(91, 1, z, block)
d.set(91, 1, 29, "barrel[facing=up]"), d.set(91, 2, 29, "barrel[facing=west]"), d.set(91, 2, 37, "flower_pot"), d.loot(90, 1, 25, "tools", "south")
for x in (81, 82, 83):                                  # spare wheels and a heap of timber
    d.set(x, 1, 25, "polished_blackstone_wall") if x < 83 else d.set(x, 1, 25, "black_concrete")
d.set(82, 2, 25, "black_concrete"), d.box(80, 1, 36, 83, 1, 37, beam("x")), d.box(80, 2, 37, 83, 2, 37, beam("x"))
d.set(88, 1, 37, stairs("wood", "south")), d.set(89, 1, 37, "wood_fence"), d.set(89, 2, 37, "wood_pressure_plate"), d.set(90, 1, 37, stairs("wood", "south"))
# between its corner and a pole: what people lost up there, washed and hung out
d.box(80, 1, 42, 80, 5, 42, beam("y")), d.box(91, 1, 42, 91, 5, 42, beam("y")), d.box(86, 1, 42, 86, 4, 42, "wood_fence")
d.box(81, 5, 42, 90, 5, 42, "iron_chain[axis=x]")
for x, colour in ((81, "red"), (82, "yellow"), (83, "black"), (85, "light_blue"), (87, "white"), (88, "pink"), (89, "lime"), (90, "brown")):
    d.set(x, 6, 42, colour + "_carpet")
d.set(84, 1, 43, "barrel[facing=up]"), d.set(84, 2, 43, "orange_carpet"), d.set(83, 1, 43, "cauldron"), d.set(88, 1, 43, "orange_carpet")


# ---------------------------------------------------------------- where paths cross the track, and where they leave the plot

for x1, z1, x2, z2 in ((3, 45, 7, 49), (29, 64, 34, 68)):
    west = x1 == 3
    for x, z in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        if d.get(x, 1, z) is None:
            d.box(x, 1, z, x, 3, z, WHITE), d.set(x, 2, z, PINK), d.set(x, 4, z, LAMP)
    for x in range(x1, x2 + 1):
        for z in range(z1 + 1, z2):
            if not RAILS.get((x, z)):
                d.set(x, 0, z, "wood")
d.set(3, 1, 46, "wood_fence_gate[facing=east,open=true]"), d.set(7, 1, 48, "wood_fence_gate[facing=east,open=true]"), d.set(7, 1, 46, "wood_fence")
d.mark(0, 1, 47, "path", "west"), d.mark(47, 1, 0, "path", "north"), d.mark(94, 1, 47, "path", "east")
for x, z in ((1, 44), (1, 50), (44, 1), (50, 1), (93, 45), (93, 49)):
    d.box(x, 1, z, x, 3, z, beam("y")), d.set(x, 4, z, LAMP), d.set(x, 5, z, slab("wood"))

# ---------------------------------------------------------------- the way through the woods: arbours over the track, and somebody who watches

for z in (*range(21, 44, 4), *range(52, 63, 4)):
    for x in (3, 7):
        d.box(x, 1, z, x, 4, z, "wood_fence")
    d.box(3, 5, z, 7, 5, z, beam("x"))
    for k in range(3):
        for x in range(2, 9):
            if chance(x, k, z, 41) < 0.72:
                put(x, 5 + (x in (4, 5, 6)), z + k - 1, LEAF)
    if z % 8 == 5:
        d.set(5, 4, z, LAMP)
for c in CELLS:
    if c.tag == "woods":
        for x, z in beside(where[c.at]):
            if not RAILS.get((x, z)) and not trodden(x, z):
                d.set(x, 0, z, "gravel" if chance(x, 0, z, 42) < 0.7 else "coarse_dirt")
for x, z, tall, colour in ((1, 27, 3, "red"), (1, 31, 2, "brown"), (2, 37, 4, "red"), (9, 24, 2, "red"), (9, 33, 3, "brown")):
    d.box(x, 1, z, x, tall, z, "mushroom_stem"), d.box(x - 1, tall + 1, z - 1, x + 1, tall + 1, z + 1, colour + "_mushroom_block")
    if tall > 2:
        d.set(x, tall + 2, z, colour + "_mushroom_block")
d.box(9, 1, 39, 9, 2, 39, YELLOW), d.set(9, 3, 39, "carved_pumpkin[facing=west]"), d.set(9, 4, 39, "pink_carpet"), d.set(9, 1, 40, "melon"), d.set(9, 1, 41, "potted_red_tulip")

# a stall and a picnic between the hills in the south-west
d.box(18, 1, 68, 22, 1, 70, "wood"), d.clear(19, 1, 69, 21, 1, 69), d.clear(20, 1, 70, 20, 1, 70)
for x in (18, 22):
    for z in (68, 70):
        d.box(x, 1, z, x, 3, z, beam("y"))
d.box(17, 4, 67, 23, 4, 71, lambda x, y, z: "pink_wool" if x % 2 else "yellow_wool"), d.box(18, 5, 68, 22, 5, 70, lambda x, y, z: "pink_wool" if x % 2 else "yellow_wool")
d.set(19, 2, 68, "cauldron"), d.set(21, 2, 68, "white_candle[candles=3,lit=false]"), d.set(20, 2, 68, "flower_pot"), d.set(20, 6, 69, "white_wool"), d.set(19, 6, 69, YELLOW)
d.set(20, 3, 69, LAMP)
for x, z in ((17, 74), (23, 75), (24, 69)):
    d.set(x, 1, z, "wood_fence"), d.set(x, 2, z, "wood_pressure_plate"), d.set(x - 1, 1, z, stairs("wood", "west")), d.set(x + 1, 1, z, stairs("wood", "east"))
# under the helix: benches around a bed of flowers
for x in range(51, 58):
    for z in range(38, 41):
        if ellipse(x, z, 54, 39, 3.2, 1.6) < 1:
            d.set(x, 1, z, "pink_petals[facing=north,flower_amount=4]" if (x + z) % 2 else "allium"), d.set(x, 0, z, "grass")
for x, f in ((52, "north"), (53, "north"), (55, "north"), (56, "north")):
    d.set(x, 1, 36, stairs("wood", f)) if d.get(x, 1, 36) is None else None
d.box(54, 1, 39, 54, 2, 39, "trim"), d.set(54, 3, 39, YELLOW), d.set(54, 4, 39, PINK), d.set(53, 3, 39, PINK), d.set(55, 3, 39, PINK)

# ---------------------------------------------------------------- the forest takes it back

def wild_ground(x, z, clear=1):
    return all(d.get(x + a, 1, z + b) is None and d.get(x + a, 2, z + b) is None and not trodden(x + a, z + b) and not pond(x + a, z + b) and (x + a, 1, z + b) not in FREE
               and (x + a, z + b) not in HOLLOW and (x + a, z + b) not in NEAR for a in range(-clear, clear + 1) for b in range(-clear, clear + 1) if inside(x + a, z + b))


trees = []
spots = sorted(((x, z) for x in range(1, S - 1) for z in range(1, S - 1)), key=lambda p: chance(p[0], 50, p[1], 50))
for x, z in spots:
    edge = min(x, z, S - 1 - x, S - 1 - z)
    if edge < 3:
        continue
    dense = 4.6 if x < 14 or z < 10 or x > 74 and z < 62 else 7 if edge < 12 else 9
    if z > 84 and 26 < x < 68 or 15 < x < 37 and 44 < z < 64 or 64 < x < 79 and 14 < z < 60 and chance(x, 54, z) < 0.9 or 14 < x < 66 and 9 < z < 24 and chance(x, 54, z) < 0.8 or not wild_ground(x, z) or any(math.hypot(x - a, z - b) < dense for a, b in trees):
        continue
    trees.append((x, z))
    tall = 7 + int(chance(x, 51, z, 51) * (10 if edge < 14 else 5))
    if z > 70:                                          # nothing may hide the hills from the gate
        tall = min(tall, 6 + int(chance(x, 53, z) * 3))
    elif x < 30:
        tall = min(tall, 12)
    old_tree(x, z, tall, min(edge, 2.6 + tall * 0.09), round((chance(x, 52, z, 52) - 0.5) * 3))
for x in range(S):
    for z in range(S):
        here = d.get(x, 0, z)
        if d.get(x, 1, z) is not None or here not in ("grass", "podzol", "moss_block", "coarse_dirt") or (x, z) in HOLLOW or RAILS.get((x, z)) and min(RAILS[x, z]) < 3:
            continue
        n, shade = chance(x, 60, z, 60), smooth(x, z, 6, 61)
        if x in (0, S - 1) or z in (0, S - 1) or trodden(x, z):
            continue
        if n < 0.05 + shade * 0.1:
            d.set(x, 1, z, "fern")
        elif n < 0.1 + shade * 0.3:
            d.set(x, 1, z, "short_grass")
        elif n > 0.975:
            put(x, 1, z, LEAF), put(x, 2, z, LEAF) if n > 0.99 else None
        elif n > 0.955:
            d.set(x, 1, z, ("poppy", "oxeye_daisy", "cornflower", "red_mushroom")[int(chance(x, 62, z) * 4)] if here != "coarse_dirt" else "dead_bush")
for i, c in enumerate(CELLS):                           # creepers climb the legs of the low hills
    if c.tag in ("front", "west", "giant") and i % 4 == 0 and c.y > 5:
        for a in (-2, 2):
            for b in (-2, 2):
                if chance(c.x + a, c.y, c.z + b, 63) < 0.3:
                    blob(c.x + a, 2, c.z + b, 1.4)

# ---------------------------------------------------------------- the proof

path, rails, on = prove(d, START)
for rider in (True, False):
    times = []
    for place in (0.1, 0.3, 0.5, 0.7, 0.9):              # wherever exactly it stands
        for start in (START, (45, 2, 66), (44, 1, 66)):
            ticks, low, end = ride(path, rails, on, start, rider, place=place)
            if not ticks or end not in ((46, 3, 66), (45, 2, 66), (44, 1, 66)):
                raise SystemExit(f"The cart from {start} gets stuck at {end}")
            times.append(ticks / 20)
    print("Ride", "with somebody in it:" if rider else "of an empty cart:", f"{min(times):.0f} to {max(times):.0f} seconds, back to the platform every time")
prove_dry(d)
for sensor, brake in TIMERS:
    print("A cart waits at", brake, "for", prove_timer(d, sensor, brake) / 20, "seconds")

d.save()
