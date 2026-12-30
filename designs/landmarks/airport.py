"""A small city airport on one plot, with a terminal like a great bird that has just come down.

  North    the runway, with an airliner that never took off; the taxiway
  Middle   the apron: two airliners at their gates, a propeller plane, the vehicles that look after them
  West     the hangar, where somebody was making an old plane ready; the flying club and its light aircraft
  East     fire station, fuel farm, control tower
  South    the terminal: hall, check-in and the belts behind it, security, lounges, reclaim, lost property;
           then the drive, a garden around a biplane, the car park and a compass one can only read from the tower
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("airport", "Airport", entrance=100)
R = d.random
LAST = d.size - 1

LAMP = "redstone_lamp"
BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
WHITE, PALE, DARK, BLACK, YELLOW, RED = ("white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete", "yellow_concrete", "red_concrete")
LEAF = "wood_leaves[persistent=true]"
TYRE = "polished_blackstone"


# ------------------------------------------------------------------------------------------------ Tools

def spline(points, step=0.25):
    result = []
    n = len(points)
    for i in range(n - 1):
        p = [points[max(0, i - 1)], points[i], points[i + 1], points[min(n - 1, i + 2)]]
        count = max(1, int(math.dist(p[1], p[2]) / step))
        for k in range(count):
            t = k / count
            result.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(*p)))
    result.append(tuple(map(float, points[-1])))
    return result


def stroke(points, width, block, keep=()):
    half = width / 2
    for px, pz in spline(points, 0.5):
        for x in range(math.floor(px - half), math.ceil(px + half) + 1):
            for z in range(math.floor(pz - half), math.ceil(pz + half) + 1):
                if math.hypot(x - px, z - pz) <= half and 0 <= x <= LAST and 0 <= z <= LAST and d.get(x, 0, z) not in keep:
                    d.set(x, 0, z, block)


def between(x, table):
    """A value read from a table of (x, value), in straight lines."""
    if x <= table[0][0]:
        return table[0][1]
    for (a, va), (b, vb) in zip(table, table[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return table[-1][1]


def halves(h):
    return math.floor(h * 2 + 0.5) / 2


def helix(cx, cz, inner, outer, y0, y1, pitch, start=0.0, turn=1, material="trim", landing=None):
    """A winding stair of half steps from a floor on layer y0 to one on layer y1."""
    total = (y1 - y0) / pitch * 360
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            r = math.hypot(x - cx, z - cz)
            if not inner < r <= outer:
                continue
            angle = (turn * (math.degrees(math.atan2(z - cz, x - cx)) - start)) % 360
            last = None
            while angle < total + 1e-6:
                h = min(halves(y0 + pitch * angle / 360 + 0.5), y1)
                y = math.ceil(h)
                d.clear(x, y + 1, z, x, y + 3, z)
                d.set(x, y, z, slab(material, top=h == y))
                last = h
                angle += 360
            if landing and (last is None or y1 - last >= 3.5):
                d.set(x, y1, z, landing)


def tree(x, z, height=5, wide=2.8, tall=2.2):
    lobes = [(0, 0, 0, 1.0)] + [(math.cos(a) * wide * 0.55, R.uniform(-0.8, 0.3), math.sin(a) * wide * 0.55, 0.62) for a in (R.random() * 6, R.random() * 6)]
    for ox, oy, oz, share in lobes:
        rx, ry = wide * share + 0.3, tall * share + 0.3
        for lx in range(-5, 6):
            for lz in range(-5, 6):
                for ly in range(-4, 5):
                    at = (x + lx, 1 + height + ly, z + lz)
                    if ((lx - ox) / rx) ** 2 + ((ly - oy) / ry) ** 2 + ((lz - oz) / rx) ** 2 <= 1 and at not in d.blocks and 0 <= at[0] <= LAST and 0 <= at[2] <= LAST:
                        d.blocks[at] = LEAF
    d.box(x, 1, z, x, 1 + height, z, "wood_log[axis=y]")


def bench(x1, z1, x2, z2, facing, y=1, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def lamppost(x, z, height=5):
    d.set(x, 1, z, "trim_wall")
    d.box(x, 2, z, x, height, z, POST)
    d.set(x, height + 1, z, LAMP)
    d.set(x, height + 2, z, slab("trim"))


def fence_run(x1, z1, x2, z2, skip=lambda x, z: False):
    """The fence around the airfield: posts, mesh, a rail on top."""
    dx, dz = (1, 0) if z1 == z2 else (0, 1)
    for i in range(max(x2 - x1, z2 - z1) + 1):
        x, z = x1 + dx * i, z1 + dz * i
        if skip(x, z):
            continue
        if i % 8 == 0:
            d.box(x, 1, z, x, 4, z, "trim_wall")
            d.set(x, 1, z, "foundation")
        else:
            d.set(x, 1, z, slab("cobbles"))
            d.box(x, 2, z, x, 3, z, BARS)


GLYPHS = {"0": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"), "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
          "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"), "7": ("11111", "00001", "00010", "00010", "00100", "00100", "00100")}

# ------------------------------------------------------------------------------------------------ Aircraft, drawn once with the nose to the south

T = Design("hangar", "Aircraft", type="park", size=70)
C = 35                                                               # Their middle line


def fresh():
    T.blocks = {}


def slabbed(x, h, z, name):
    """A thin sheet at height h, in half steps."""
    h = halves(h)
    T.set(x, math.ceil(h), z, slab(name, top=h == math.ceil(h)))


def airliner(stripe, tail, seats, hump=False, engines=(10,), span=23, slides=False, cabin="passengers"):
    """46 blocks long, a cabin five wide with an aisle. The floor is level with layer 5, as the terminal's upper floor."""
    fresh()
    nose, end = 62, 16
    for z in range(end, nose + 1):
        i, j = nose - z, z - end
        r = 3.55 * math.sqrt(max(0.02, 1 - max(0, (7 - i) / 7.6) ** 2)) if i < 7 else 3.55 if j > 15 else 0.9 + 2.65 * (j / 15) ** 0.75
        cy = 7 - (0.5 if i < 3 else 0) + (max(0, 15 - j) / 15) ** 1.5 * 2.6
        for x in range(C - 4, C + 5):
            for y in range(2, 16):
                f = math.hypot(x - C, y - cy)
                up = hump and 6 <= i <= 21 and math.hypot((x - C) / 2.7, (y - 9.6) / (3.3 * math.sqrt(max(0, 1 - ((i - 13.5) / 9) ** 2)) + 0.01)) <= 1
                if f <= r or up:
                    T.set(x, y, z, PALE if y <= 5 else stripe if y == 6 else WHITE)
                    if f <= r - 1 and y >= 6 and 1 < i and j > 9:
                        T.set(x, y, z, None)
                        T.blocks.pop((x, y, z), None)
                    elif f <= r - 1 and y == 5:
                        T.set(x, y, z, "smooth_stone")
                    elif 8 <= i <= 34 and y == 8 and abs(x - C) >= 3 and i % 2 == 0:
                        T.set(x, y, z, "light_blue_stained_glass")
                    elif i <= 4 and y in (8, 9) and i >= 2 or i == 5 and y == 9 and False:
                        T.set(x, y, z, "black_stained_glass")
    for z in range(end, nose + 1):                                    # Flat ceiling lights
        if (C, 11, z) in T.blocks and (nose - z) % 6 == 0 and 8 < nose - z < 34:
            T.set(C, 10, z, LAMP)
    # Wings
    for side in (-1, 1):
        for a in range(3, span + 1):
            t = (a - 3) / (span - 3)
            front, back = 46 - 14 * t, 33 - 4.5 * t
            for z in range(round(back), round(front) + 1):
                h = 4.5 + a * 0.07
                slabbed(C + side * a, h, z, "smooth_quartz" if z > back + 1 else "smooth_stone")
                if a < 9 and back + 2 < z < front - 2:
                    slabbed(C + side * a, h - 1, z, "smooth_stone")
        for up in range(3):
            T.set(C + side * span, 7 + up, 29 - up, tail)
            T.set(C + side * span, 7 + up, 28 - up, tail) if up < 2 else None
        for a in engines:
            t = (a - 3) / (span - 3)
            front = round(46 - 14 * t)
            for z in range(front - 4, front + 4):
                for x in range(-2, 3):
                    for y in range(-2, 3):
                        r = math.hypot(x, y)
                        big = 1.9 if z > front - 2 else 1.5
                        if r <= big:
                            ring = z == front + 3
                            T.set(C + side * a + x, 3 + y, z, "black_concrete" if ring and r < 1.2 else PALE if ring else WHITE if z > front - 3 else DARK)
            T.set(C + side * a, 5, front - 1, PALE)
        for a in range(1, 10):                                        # Tailplane
            t = a / 9
            for z in range(round(17 - 2 * t), round(24 - 5 * t) + 1):
                slabbed(C + side * a, 10 + a * 0.08, z, "smooth_quartz")
        for x in (3, 4):                                              # Wheels
            for z in (36, 37, 39, 40):
                T.set(C + side * x, 1, z, TYRE)
        T.box(C + side * 3, 2, 38, C + side * 3, 4, 38, "iron_block")
        T.box(C + side * 3, 2, 37, C + side * 3, 2, 39, "iron_block")
    for y in range(10, 21):                                           # Fin
        t = (y - 10) / 10
        for z in range(round(16 - 3 * t), round(25 - 9 * t) + 1):
            T.set(C, y, z, tail if y > 11 else WHITE)
    T.box(C, 2, 55, C, 4, 55, "iron_block")
    T.set(C - 1, 1, 55, TYRE)
    T.set(C + 1, 1, 55, TYRE)
    T.set(C, 1, 55, "iron_block")
    # Doors: the open one is to the east, near the nose
    for z, side, open_ in ((52, 1, True), (52, -1, slides), (30, 1, slides), (30, -1, slides)):
        x = C + side * 3
        for y in (6, 7, 8):
            T.set(x + side, y, z, None)
            T.blocks.pop((x + side, y, z), None)
            if open_:
                T.blocks.pop((x, y, z), None)
            else:
                T.set(x, y, z, PALE)
        for zz in (z - 1, z + 1):
            T.set(x, 8, zz, WHITE)
        T.set(x, 5, z, "smooth_stone")
    if slides:
        for z, side in ((52, 1), (52, -1), (30, 1)):
            for i in range(5):
                for w in (0, -1):
                    T.set(C + side * (4 + i), 5 - i, z + w, "yellow_wool" if i % 5 == 9 else stairs("sulfur", "west" if side > 0 else "east"))
                    if i < 4:
                        T.set(C + side * (4 + i), 4 - i, z + w, stairs("sulfur", "east" if side > 0 else "west", top=True))
    # Inside
    cab = [z for z in range(27, 57)]
    for y in range(6, 10):                                            # Cockpit wall
        for x in (-2, -1, 1, 2):
            if (C + x, y, 56) not in T.blocks:
                T.set(C + x, y, 56, PALE)
    if (C, 9, 56) not in T.blocks:
        T.set(C, 9, 56, PALE)
    T.set(C, 8, 56, PALE)
    for x in (-1, 1):
        T.set(C + x, 6, 58, stairs("polished_blackstone", "north"))
        T.set(C + x, 6, 59, "polished_blackstone_slab[type=top]")
        T.set(C + x, 7, 59, f"lever[face=floor,facing=south,powered=false]")
    T.set(C, 6, 59, "note_block")
    T.set(C - 2, 6, 58, "observer[facing=east]") if (C - 2, 6, 58) not in T.blocks else None
    if cabin == "passengers":
        for z in range(31, 50, 2):
            for x in (-2, -1, 1, 2):
                if (C + x, 6, z) not in T.blocks:
                    T.set(C + x, 6, z, stairs(seats, "north"))
        for z in range(27, 52):
            T.set(C, 6, z, split(stripe)[0].replace("_concrete", "") + "_carpet")
        for x in (-2, -1):
            T.set(C + x, 6, 54, "barrel[facing=north]")                # Galley
            T.set(C + x, 7, 54, "smoker[facing=north]" if x == -2 else "brewing_stand")
        T.box(C + 1, 6, 29, C + 2, 8, 29, PALE)
        T.set(C + 2, 6, 28, stairs("quartz", "east"))
    return {at: b for at, b in T.blocks.items() if b is not None}


def dress(part):
    """The aircraft moved so that its lowest corner is 0, 0, 0; and where its middle line and nose are then."""
    x0, z0 = min(a[0] for a in part), min(a[2] for a in part)
    return {(x - x0, y - 1, z - z0): b for (x, y, z), b in part.items()}


def propeller_plane():
    """An old airliner with two propellers, resting on its tail wheel. 24 long, 31 across."""
    fresh()
    nose, end = 50, 26
    for z in range(end, nose + 1):
        i, j = nose - z, z - end
        r = 2.45 * math.sqrt(max(0.03, 1 - max(0, (5 - i) / 5.4) ** 2)) if i < 5 else 2.45 if j > 8 else 0.8 + 1.65 * (j / 8) ** 0.8
        cy = 4.6 - max(0, 9 - j) * 0.06
        for x in range(C - 3, C + 4):
            for y in range(1, 9):
                f = math.hypot(x - C, y - cy)
                if f <= r:
                    T.set(x, y, z, "polished_andesite" if y > 3 else "smooth_stone")
                    if y == 5 and abs(x - C) == 2 and 5 < i < 17:
                        T.set(x, y, z, "glass" if i % 2 else "cyan_terracotta")
                    if i in (2, 3) and y >= 6 or i == 1 and y == 5:
                        T.set(x, y, z, "glass")
                    if f <= r - 0.95 and i > 1 and j > 6:
                        T.blocks.pop((x, y, z), None)
                        if y == 3:
                            T.set(x, y, z, "floor")
    for z in range(end + 7, nose - 2):
        for x in (-1, 0, 1):
            T.set(C + x, 3, z, "floor")
            for y in (4, 5):
                T.blocks.pop((C + x, y, z), None)
            if (C + x, 6, z) in T.blocks and x == 0:
                T.blocks.pop((C, 6, z), None)
                T.set(C, 7, z, "polished_andesite")
    for side in (-1, 1):
        for a in range(2, 16):
            t = (a - 2) / 13
            for z in range(round(37 + 1.5 * t), round(44 - 2.5 * t) + 1):
                slabbed(C + side * a, 3 + a * 0.09, z, "smooth_stone")
        for z in range(40, 48):
            for x in range(-1, 2):
                for y in range(-1, 2):
                    if abs(x) + abs(y) < 2 or z < 46:
                        T.set(C + side * 6 + x, 3 + y, z, "polished_andesite" if z < 47 else BLACK)
        T.set(C + side * 6, 3, 48, "yellow_concrete")
        for k in (-2, -1, 1, 2):
            T.set(C + side * 6, 3 + k, 48, POST if abs(k) < 3 else None)
        T.set(C + side * 6, 1, 43, TYRE)
        for a in range(1, 7):
            for z in range(27, 31 - (a > 4)):
                slabbed(C + side * a, 5, z, "smooth_stone")
    for y in range(5, 11):
        for z in range(26, 32 - (y - 5) * 2 // 3):
            T.set(C, y, z, "cyan_terracotta" if y > 7 else "polished_andesite")
    T.set(C, 1, 28, TYRE)
    T.set(C, 2, 28, POST)
    for y in (4, 5):
        T.blocks.pop((C + 2, y, 36), None)
    T.set(C + 2, 3, 36, "floor")
    return dict(T.blocks)


def light_plane(colour, wing="top"):
    """Two seats, eleven across, nine long."""
    fresh()
    for z in range(30, 39):
        T.set(C, 2, z, colour)
        if z in (34, 35, 36):
            T.set(C, 3, z, "glass")
            T.set(C, 2, z, colour)
    T.set(C, 2, 39, stairs("polished_blackstone", "north"))
    T.set(C, 3, 37, slab("smooth_quartz"))
    T.set(C, 3, 30, colour)
    T.set(C, 4, 30, colour)
    T.set(C, 3, 31, slab("smooth_quartz"))
    for side in (-1, 1):
        for a in range(0 if wing == "top" else 1, 7):
            for z in ((34, 35) if a < 6 else (34,)):
                T.set(C + side * a, 4 if wing == "top" else 2, z, slab("smooth_quartz", top=False))
        T.set(C + side, 2, 30, slab("smooth_quartz", top=True))
        T.set(C + side * 2, 2, 30, slab("smooth_quartz", top=True))
        T.set(C + side, 1, 35, "polished_blackstone_button[face=floor,facing=north,powered=false]") if False else T.set(C + side, 1, 35, "polished_blackstone_wall[up=true]")
        if wing == "top":
            T.set(C + side * 2, 3, 35, POST)
            T.set(C + side, 2, 35, slab("smooth_quartz", top=True))
            T.set(C + side * 2, 2, 35, slab("smooth_quartz", top=True))
    T.set(C, 1, 31, "polished_blackstone_wall[up=true]")
    T.set(C, 1, 37, "polished_blackstone_wall[up=true]")
    T.box(C, 1, 40, C, 3, 40, POST)
    return dict(T.blocks)


# ------------------------------------------------------------------------------------------------ The airfield

d.box(0, 0, 0, LAST, 0, LAST, "grass")
d.box(0, 0, 195, LAST, 0, LAST, "paving")

RW1, RW2 = 10, 30
d.box(4, 0, RW1, 195, 0, RW2, "road")
for z in (RW1 + 1, RW2 - 1):
    d.box(4, 0, z, 195, 0, z, WHITE)
for x in range(38, 162, 12):
    d.box(x, 0, 20, x + 6, 0, 20, WHITE)
for a, s in ((9, 1), (190, -1)):                                      # Thresholds, numbers, aiming points
    for z in (13, 15, 17, 23, 25, 27):
        d.box(a, 0, z, a + 8 * s, 0, z, WHITE)
    for z1, z2 in ((14, 16), (24, 26)):
        d.box(a + 37 * s, 0, z1, a + 45 * s, 0, z2, WHITE)
    for off in (27, 55):
        for z in (15, 25):
            d.box(a + off * s, 0, z, a + (off + 5) * s, 0, z, WHITE)
    word = "09" if s > 0 else "27"
    for n, digit in enumerate(word):
        for row, line in enumerate(GLYPHS[digit]):
            for col, bit in enumerate(line):
                if bit == "1":
                    side = (n * 7 + col - 5.5) * s
                    d.set(a + (13 + 6 - row) * s, 0, round(20.5 + side) if s > 0 else round(19.5 + side), WHITE)
for x in range(50, 80):                                               # Black rubber where wheels touch down
    for z in (17, 18, 22, 23):
        if d.get(x, 0, z) == "road" and (x * 7 + z * 13) % 9 > abs(x - 64) // 3:
            d.set(x, 0, z, BLACK)
for x in range(4, 196, 9):
    for z in (RW1 - 1, RW2 + 1):
        d.set(x, 0, z, LAMP)
for z in range(RW1, RW2 + 1, 2):
    d.set(3, 0, z, LAMP)
    d.set(196, 0, z, LAMP)

d.box(6, 0, 42, 193, 0, 50, "road")                                   # The taxiway
for a, b in ((8, 18), (94, 106), (181, 191)):
    d.box(a, 0, 31, b, 0, 42, "road")
    for k in range(1, 4):                                              # Rounded corners
        for z, w in ((31, 4 - k), (41, 4 - k)):
            zz = z + k - 1 if z == 31 else z - k + 1
            d.box(a - w, 0, zz, b + w, 0, zz, "road")
    d.box(a, 0, 34, b, 0, 34, YELLOW)
    d.box(a, 0, 36, b, 0, 36, lambda x, y, z: YELLOW if x % 3 else None)
    for x in (a - 2, b + 2):
        d.set(x, 1, 35, "red_concrete")
        d.set(x, 2, 35, "white_concrete")

d.box(40, 0, 51, 164, 0, 106, "paving")                                # The apron
for x in range(40, 165, 12):
    d.box(x, 0, 51, x, 0, 103, "paving_2")
for z in range(55, 103, 12):
    d.box(40, 0, z, 164, 0, z, "paving_2")
d.box(6, 0, 46, 193, 0, 46, YELLOW)
for a, b in ((13, 1), (100, 1), (186, 1)):
    d.box(a, 0, 20, a, 0, 46, YELLOW)
GATE1, GATE2, GATE3 = 66, 134, 100
for x in (GATE1, GATE2, GATE3):
    d.box(x, 0, 46, x, 0, 100, YELLOW)
    d.box(x - 2, 0, 100, x + 2, 0, 100, YELLOW)
d.box(40, 0, 53, 164, 0, 53, lambda x, y, z: RED if d.get(x, 0, z) != YELLOW else None)
d.box(3, 0, 56, 39, 0, 104, "paving")
d.box(165, 0, 51, 196, 0, 126, "paving")
d.box(38, 0, 80, 66, 0, 80, YELLOW)
for x in range(6, 194, 11):                                             # Blue lights along the taxiway
    for z in (41, 51):
        if d.get(x, 0, z) == "grass":
            d.set(x, 0, z, "blue_stained_glass")
for i, x in enumerate((36, 39, 42, 45)):                                # The four lights that show the way down
    d.set(x, 1, 7, LAMP)
    d.set(x, 1, 6, "yellow_concrete")

# ------------------------------------------------------------------------------------------------ The terminal: a bird with its wings spread

MID, SPAN = 100, 62
PEAK = ((93, 12.5), (104, 15), (112, 20), (122, 24), (131, 25.5), (137, 24), (142, 20), (147, 15), (152, 11.5), (156, 9.5))
WIDTH = ((93, 15), (99, 12.5), (104, 12), (114, 14.5), (124, 14), (132, 12), (138, 9.5), (143, 7), (148, 4.5), (153, 2.2), (156, 0.8))
BASE = ((93, 11), (104, 12), (134, 12), (140, 11.5), (156, 8.5))


def front_edge(dx):
    return 141 - 0.27 * abs(dx)


def shell(x, z):
    """Height of the roof, and which part of the bird this is."""
    dx = abs(x - MID)
    best = (None, None)
    if 10 <= dx <= SPAN and 101 <= z <= front_edge(dx):
        mid, half = (101 + front_edge(dx)) / 2, (front_edge(dx) - 101) / 2
        h = 12 + 10 * max(0, (dx - 12) / 50) ** 1.4 - 2.8 * ((z - mid) / half) ** 2
        best = (h, "wing")
    if 93 <= z <= 156:
        w = between(z, WIDTH)
        if z < 101 and (dx + z) % 5 == 0 and z < 97:                     # Feathers
            w = 0
        if dx <= w:
            base = between(z, BASE)
            h = base + (between(z, PEAK) - base) * math.sqrt(max(0, 1 - (dx / (w + 0.4)) ** 2))
            if best[0] is None or h >= best[0]:
                best = (h, "beak" if z >= 145 else "body")
    return best


SHELL = {(x, z): shell(x, z) for x in range(MID - 66, MID + 67) for z in range(92, 158)}
SHELL = {at: (halves(h), kind) for at, (h, kind) in SHELL.items() if h is not None}
FRONT = {x: (136 if abs(x - MID) <= 13 else round(front_edge(x - MID)) - 3) for x in range(42, 159)}


def ceiling(x, z):
    return math.floor(SHELL[x, z][0]) - 1


def indoors(x, z):
    return 42 < x < 158 and 104 < z < FRONT[x]


d.box(42, 0, 104, 158, 0, 141, lambda x, y, z: ("smooth_quartz" if (x // 3 + z // 3) % 2 else "polished_diorite") if indoors(x, z) else "paving")
# Walls of glass between slim piers, solid below
for x in range(42, 159):
    dx = abs(x - MID)
    for z, face in ((FRONT[x], "front"), (104, "back")):
        top = ceiling(x, z)
        for y in range(1, top + 1):
            if face == "back" and y <= 5:
                block = "wall" if y < 5 else "trim"
            elif y == 1:
                block = "wall"
            elif dx % 6 == 1 or dx == 58:
                block = "trim"
            elif y in (7, 13):
                block = "trim"
            else:
                block = "glass_pane"
            d.set(x, y, z, block)
        if x < 158 and face == "front" and FRONT[x] != FRONT[x + 1]:      # Where the wall steps back
            low, high = sorted((FRONT[x], FRONT[x + 1]))
            side = x if FRONT[x] > FRONT[x + 1] else x + 1
            for z2 in range(low, high):
                d.box(side, 1, z2, side, ceiling(side, z2), z2, "trim")
for x in (42, 158):
    for z in range(104, FRONT[x] + 1):
        for y in range(1, ceiling(x, z) + 1):
            d.set(x, y, z, "wall" if y <= 5 and y != 5 else "trim" if (z - 104) % 5 == 0 or y in (5, 11, z == 104) else "glass_pane")
for x in range(46, 156, 12):                                                # Buttresses on the street side, leaning in
    dx = abs(x - MID)
    if dx > 16:
        z = FRONT[x]
        d.box(x, 1, z + 1, x, ceiling(x, z + 1), z + 1, "accent")
        d.box(x, 1, z + 2, x, 6, z + 2, "accent")
        d.set(x, 7, z + 2, stairs("trim", "north"))
        d.box(x, 1, z + 1, x, 1, z + 2, "foundation")
# The shell itself: whole blocks, with half ones where it curves
for (x, z), (h, kind) in SHELL.items():
    around = [SHELL[x + a, z + b][0] for a, b in SIDES.values() if (x + a, z + b) in SHELL]
    edge = len(around) < 4
    y = math.floor(h)
    low = min([y] + [math.floor(n) + 1 for n in around])
    dx = abs(x - MID)
    slit = kind == "body" and 105 <= z <= 134 and dx > between(z, WIDTH) - 1.3
    block = "accent" if edge or kind == "beak" else "glass" if slit else "accent" if kind == "wing" and dx % 12 == 2 else "trim"
    if kind == "body" and dx == 0 and 108 <= z <= 134 and z % 4 != 0:
        block = "glass"
    d.box(x, low, z, x, y, z, block)
    if indoors(x, z) and block != "glass" and d.get(x, low - 1, z) is None:     # White plaster below, to throw the light about
        d.set(x, low - 1, z, "white_concrete")
    if edge and kind != "beak":
        d.set(x, y - 1, z, "accent") if d.get(x, y - 1, z) is None else None
    if h > y and block != "glass" and not edge:
        d.set(x, y + 1, z, slab("trim") if block != "accent" else slab("trim"))
for side in (-1, 1):                                                          # Its eyes
    for y in range(15, 20):
        for z in range(138, 143):
            if math.hypot(y - 17, z - 140) <= 2.3:
                x = MID + side * 12
                while abs(x - MID) > 3 and not (d.get(x, y, z) or "").startswith(("trim", "accent", "glass")):
                    x -= side
                if abs(x - MID) > 3:
                    d.set(x, y, z, "black_concrete" if math.hypot(y - 17, z - 140) <= 1.2 else "yellow_terracotta")
for x in (MID - 3, MID + 3):                                                  # Slim struts under the beak
    for y in range(1, 30):
        if d.get(x, y, 150) is not None:
            break
        d.set(x, y, 150, "trim_wall")
    d.set(x, 1, 150, "foundation")

# Four pillars that open like trees where wings and body meet
for side in (-1, 1):
    for z in (111, 129):
        cx = MID + side * 15
        for y in range(1, 20):
            r = 1.5 + max(0, y - 7) ** 1.4 * 0.16
            for x in range(cx - 7, cx + 8):
                for zz in range(z - 7, z + 8):
                    if math.hypot(x - cx, zz - z) <= r and indoors(x, zz) and y <= ceiling(x, zz):
                        d.set(x, y, zz, "smooth_quartz")

# ---- The upper floor along the airfield, and the stairs to it
UP = 5
for x in range(43, 158):
    for z in range(105, 118):
        if d.get(x, UP, z) is None:
            d.set(x, UP, z, "floor" if z < 117 else "trim")
        if d.get(x, UP + 1, z) is None and z == 117 and not 94 < x < 106:
            d.set(x, UP + 1, z, "glass_pane" if x % 6 else "trim_wall")
for x in range(43, 158):
    for z in range(106, 116):
        if d.get(x, UP, z) == "floor":
            if x < 88 and 107 <= z <= 109 or x > 112 and 107 <= z <= 109:
                d.set(x, UP, z, "polished_diorite")
            elif 88 <= x <= 112:
                d.set(x, UP, z, "smooth_quartz" if (x + z) % 2 else "light_gray_concrete")
            elif x < 88:
                d.set(x, UP, z, "blue_terracotta" if (x // 2 + z // 2) % 2 else "light_blue_terracotta")
d.flight(95, 1, 122, "north", 5, width=11, material="trim", under="trim")
for x in (94, 98, 102, 106):
    for i in range(5):
        d.box(x, 1, 122 - i, x, 1 + i, 122 - i, "trim")
        d.set(x, 2 + i, 122 - i, "trim_wall")
    d.set(x, UP + 1, 117, "trim_wall") if x in (94, 106) else d.set(x, UP + 1, 117, None) or d.blocks.pop((x, UP + 1, 117), None)
for x, width in ((46, 2), (153, 2)):                                         # Two more at the ends
    d.flight(x, 1, 122, "north", 5, width=width, material="trim", under="trim")
    for a in (x, x + 1):
        d.blocks.pop((a, UP + 1, 117), None)
    for a in (x - 1, x + 2):
        for i in range(5):
            d.set(a, 1 + i, 122 - i, "trim_wall")

# ---- The wall between the hall and the rooms at the back
LINED = "white_terracotta"
for x in range(43, 158):
    if d.get(x, 1, 116) is None:
        d.box(x, 1, 116, x, 4, 116, LINED)
for x in (81, 91, 101, 111, 120):
    for z in range(105, 116):
        if d.get(x, 1, z) is None:
            d.box(x, 1, z, x, 4, z, LINED)


def opening(x1, z1, x2, z2, y=1, height=3):
    d.clear(x1, y, z1, x2, y + height - 1, z2)


# ---- Check-in, and the belt behind the desks
d.box(48, 0, 117, 82, 0, 122, "blue_terracotta")
d.box(47, 1, 117, 82, 1, 117, slab("polished_blackstone", top=True))
d.box(47, 1, 116, 47, 1, 117, slab("polished_blackstone", top=True))
d.clear(47, 2, 116, 47, 3, 116)
for i, x in enumerate(range(50, 82, 4)):
    d.set(x, 1, 120, stairs("smooth_quartz", "north", top=True))
    d.set(x + 1, 1, 120, stairs("smooth_quartz", "north", top=True))
    d.set(x + 2, 1, 120, slab("polished_blackstone", top=False))
    d.box(x + 2, 1, 118, x + 2, 1, 119, slab("polished_blackstone", top=True))
    d.set(x, 1, 119, stairs("blue_nether_brick", "south")) if False else d.set(x, 1, 119, stairs("wood", "north"))
    d.set(x + 1, 2, 120, "black_stained_glass_pane[east=true,north=false,south=false,west=true]")
    d.set(x + 3, 1, 120, "trim_wall")
    if i in (1, 4, 6):
        d.set(x + 2, 2, 119, ("brown_wool", "red_terracotta", "green_terracotta")[i % 3])
d.box(49, 4, 120, 82, 4, 120, BLACK)
d.box(49, 5, 120, 82, 5, 120, BLACK)
for i, x in enumerate(range(50, 82, 4)):
    d.box(x, 4, 121, x + 1, 5, 121, LAMP if i % 3 else YELLOW)
for x in (49, 65, 82):
    d.box(x, 1, 120, x, 3, 120, "trim")
for x in range(52, 80, 4):                                                    # Ropes for the queue
    if x % 8 == 4:
        d.box(x, 1, 123, x + 6, 1, 123, "wood_fence")
    else:
        d.box(x, 1, 125, x + 6, 1, 125, "wood_fence")
for x in (56, 60, 64, 68, 72, 76):                                            # Machines that print one's pass
    d.set(x, 1, 128, "smooth_quartz")
    d.set(x, 2, 128, stairs("smooth_quartz", "north"))
for x, z, b in ((57, 124, "brown_wool"), (58, 124, "gray_wool"), (70, 126, "red_wool"), (74, 124, "cyan_terracotta"), (66, 124, "brown_terracotta")):
    d.set(x, 1, z, b)

# ---- The hall
for x in range(MID - 6, MID + 7):                                              # A compass in the floor
    for z in range(122, 136):
        a, b = x - MID, z - 129
        r = math.hypot(a, b)
        if d.get(x, 0, z) and 5.2 < r <= 6.2:
            d.set(x, 0, z, "blue_concrete")
        elif r <= 5.2 and (abs(a) * abs(b) == 0 or abs(a) == abs(b) and r < 3.6 or abs(a) + abs(b) * 4 < 5 or abs(b) + abs(a) * 4 < 5):
            d.set(x, 0, z, "yellow_terracotta")
for x in range(MID - 3, MID + 4):                                              # Information, in the round
    for z in range(126, 133):
        r = math.hypot(x - MID, z - 129)
        if 2.2 < r <= 3.3 and not (x == MID and z < 129):
            side = ("west" if x > MID else "east") if abs(x - MID) > abs(z - 129) else ("north" if z > 129 else "south")
            d.set(x, 1, z, stairs("smooth_quartz", side, top=True))
d.set(MID, 1, 129, "trim")
d.box(MID, 2, 129, MID, 5, 129, "trim_wall")
for x in range(-1, 2):                                                         # A globe over the desk
    for y in range(-1, 2):
        for z in range(-1, 2):
            if abs(x) + abs(y) + abs(z) < 3:                                       # Low, to leave the board in view
                d.set(MID + x, 4 + y, 129 + z, "blue_concrete" if (x * 2 + y + z) % 3 else "lime_terracotta")
d.set(MID - 2, 2, 130, "candle[candles=2,lit=false]")
d.box(90, 10, 118, 110, 16, 118, BLACK)                                         # Departures: everything cancelled but one
d.box(89, 9, 118, 111, 9, 118, "trim")
d.box(89, 17, 118, 111, 17, 118, "trim")
for x in (89, 111):
    d.box(x, 10, 118, x, 16, 118, "trim")
    for y in range(18, 30):
        if d.get(x, y, 118) is not None:
            break
        d.set(x, y, 118, "iron_chain[axis=y]")
for row, y in enumerate((15, 13, 11)):
    for x in range(91, 110):
        k = x - 91
        if k in (0, 1, 3, 4, 5, 6, 7, 9, 10) and (row * 5 + k * 3) % 11:
            d.set(x, y, 118, "light_gray_concrete" if row != 1 else "white_concrete")
        elif k in (13, 14, 15, 16, 17):
            d.set(x, y, 118, "red_concrete" if row != 1 else "lime_concrete")
glider = light_plane("red_concrete")                                             # The first machine that ever flew from here
part = dress(glider)
d.paste(part, MID - 6, 15, 121)
for x, z in ((MID - 4, 126), (MID + 4, 126), (MID, 123)):
    y = 20
    for y in range(16, 30):
        if d.get(x, y, z) is None and (d.get(x, y - 1, z) or y > 17) and y > 15:
            under = d.get(x, y - 1, z)
            if under and under != "iron_chain[axis=y]" and SHELL[x, z][0] - 1 <= y - 1:
                break
            if under:
                d.set(x, y, z, "iron_chain[axis=y]")
for x0, colour in ((114, "red"), (83, "green")):                                    # Papers and sweets; and a desk that hired out cars
    d.box(x0, 1, 119, x0 + 3, 1, 121, stairs("wood", "north", top=True))
    d.clear(x0 + 1, 1, 119, x0 + 2, 1, 120)
    for x in (x0, x0 + 3):
        d.box(x, 1, 119, x, 3, 119, "trim_wall")
        d.box(x, 2, 121, x, 3, 121, "trim_wall")
    d.box(x0 - 1, 4, 118, x0 + 4, 4, 122, colour + "_wool")
    d.box(x0, 4, 119, x0 + 3, 4, 121, "white_wool")
    d.set(x0 + 1, 2, 121, "decorated_pot" if x0 > 100 else "candle[candles=1,lit=false]")
d.box(114, 1, 119, 114, 2, 119, "chiseled_bookshelf[facing=west]")
d.loot(115, 1, 119, "shop", "south")
# Doors to the street
for x in (93, 94, 98, 99, 100, 101, 102, 106, 107):
    d.clear(x, 1, 136, x, 3, 136)
for x in (92, 95, 97, 103, 105, 108):
    d.box(x, 1, 136, x, 6, 136, "trim")
d.box(92, 4, 136, 108, 4, 136, "trim")
d.box(91, 0, 133, 109, 0, 139, DARK)
bench(88, 124, 88, 127, "east", material="smooth_quartz")
bench(112, 124, 112, 127, "west", material="smooth_quartz")
d.set(88, 1, 122, "composter[level=2]")

# ---- Baggage: belts, chutes, carts, and the way out to the apron
d.box(43, 0, 105, 80, 0, 115, "smooth_stone")
for a, b in ((50, 55), (63, 68)):
    d.clear(a, 1, 104, b, 4, 104)
    d.box(a - 1, 1, 104, a - 1, 4, 104, "trim")
    d.box(b + 1, 1, 104, b + 1, 4, 104, "trim")
    d.box(a, 0, 104, b, 0, 104, YELLOW)
BELT = slab("polished_blackstone", top=True)
CASES = ("brown_wool", "gray_wool", "red_terracotta", "blue_wool", "brown_terracotta", "green_terracotta", "black_wool", "orange_terracotta", "barrel[facing=up]")
d.box(47, 1, 113, 47, 1, 116, BELT)
d.box(47, 1, 113, 78, 1, 113, BELT)
for x in (53, 60, 67, 74):
    d.box(x, 1, 110, x, 1, 112, BELT)
    d.set(x, 1, 109, stairs("polished_blackstone", "south"))
    d.set(x, 2, 113, POST)
for x, z, b in ((49, 113, "brown_wool"), (56, 113, "red_terracotta"), (57, 113, "gray_wool"), (60, 111, "green_wool"), (67, 110, "brown_terracotta"), (72, 113, "blue_wool"), (77, 113, "brown_wool"), (74, 111, "orange_terracotta")):
    d.set(x, 2, z, b)
for x0, z in ((57, 107), (70, 108), (45, 109)):                                       # Carts that were never emptied
    n = 3
    if x0 == 45:
        d.box(x0, 1, z - 2, x0, 1, z, "polished_andesite_slab[type=top]")
        d.box(x0, 2, z - 2, x0, 3, z, lambda p, q, w: CASES[(w * 3 + q) % 7] if (w + q) % 3 else None)
    else:
        d.box(x0, 1, z - 1, x0 + n, 1, z, "polished_andesite_slab[type=top]")
        d.box(x0, 2, z - 1, x0 + n, 3, z, lambda p, q, w: CASES[(p * 3 + w * 2 + q) % 7] if (p + w + q) % 3 and (q == 2 or (p + w) % 2) else None)
        d.box(x0 + n + 1, 1, z, x0 + n + 1, 1, z, "iron_chain[axis=x]")
d.box(79, 1, 106, 79, 2, 108, "barrel[facing=west]")
d.loot(79, 1, 110, "warehouse", "west")
for x in (48, 62, 76):
    d.set(x, 4, 110, LAMP)

# ---- Staff, toilets, lost property
d.box(82, 0, 105, 90, 0, 115, "cyan_terracotta")
opening(86, 116, 86, 116, height=2)
d.door(86, 1, 116, "north")
for x in (83, 86, 89):
    d.set(x, 1, 107, stairs("wood", "north", top=True))
    d.set(x, 2, 107, "black_stained_glass_pane[east=true,north=false,south=false,west=true]")
    d.set(x, 1, 108, stairs("wood", "south"))
d.box(83, 1, 114, 84, 3, 114, "iron_block")
d.loot(89, 1, 114, "armory", "west")
opening(81, 110, 81, 111, height=3)
d.box(92, 0, 105, 100, 0, 115, "white_terracotta")
d.box(96, 1, 105, 96, 4, 113, "light_blue_terracotta")
for x in (93, 99):
    opening(x, 116, x, 116, height=2)
    for z in (106, 109, 112):
        s = "west" if x == 93 else "east"
        d.set(92 if x == 93 else 100, 1, z, stairs("quartz", s))
        for q in (z + 1,):
            d.box(92 if x == 93 else 99, 1, q, 93 if x == 93 else 100, 2, q, "light_blue_terracotta") if q != 113 else None
    for z in (107, 110):
        d.set(95 if x == 93 else 97, 1, z, "water_cauldron[level=1]")
d.box(102, 0, 105, 110, 0, 115, "yellow_terracotta")                            # Nobody ever fetched these
opening(106, 116, 107, 116, height=3)
d.box(102, 1, 113, 109, 1, 113, stairs("wood", "south", top=True))
d.clear(110, 1, 113, 110, 1, 113)
for z in (106, 108, 110):
    for x in range(102, 110):
        for y in (1, 2, 3):
            n = (x * 7 + z * 5 + y * 11) % 13
            if n < 9 and not (y > 1 and d.get(x, y - 1, z) is None):
                d.set(x, y, z, CASES[n])
d.loot(110, 1, 105, "treasure", "west")
d.set(104, 2, 113, "bell[attachment=floor,facing=south,powered=false]")
d.set(102, 1, 111, "skeleton_skull[rotation=6]")
d.box(112, 0, 105, 119, 0, 115, "smooth_stone")                                  # Plant and the way to the apron
opening(115, 116, 116, 116)
opening(115, 104, 116, 104)
d.box(112, 1, 106, 113, 3, 110, "iron_block")
d.box(118, 1, 106, 119, 2, 108, "copper_block")
for y in (3, 4):
    d.box(118, y, 107, 118, y, 107, "lightning_rod[facing=up]")

# ---- Reclaim: two carousels
d.box(121, 0, 105, 157, 0, 128, lambda x, y, z: "orange_terracotta" if indoors(x, z) and (x // 3 + z // 3) % 2 else "white_terracotta" if indoors(x, z) else None)
for z in range(117, 132):
    if indoors(120, z) and d.get(120, 1, z) is None:
        d.box(120, 1, z, 120, 5, z, LINED if not 121 <= z <= 126 else "glass_pane")
opening(120, 123, 120, 125)
opening(122, 116, 151, 116, height=4)
for x in (127, 134, 141, 148):
    d.box(x, 1, 116, x, 4, 116, "trim")
for cx in (131, 145):
    for x in range(cx - 5, cx + 6):
        for z in range(107, 116):
            r = math.hypot(max(0, abs(x - cx) - 2.5), (z - 111) * 0.95)
            if 1.7 < r <= 2.9:
                d.set(x, 1, z, BELT)
                if (x * 5 + z * 3) % 7 == 0:
                    d.set(x, 2, z, CASES[(x + z) % 8])
            elif r <= 1.7:
                d.set(x, 1, z, "smooth_quartz")
    d.box(cx, 1, 105, cx, 1, 108, BELT)
    d.clear(cx, 2, 105, cx, 3, 106)
    d.box(cx, 1, 104, cx, 3, 104, "air")
    d.clear(cx, 1, 104, cx, 3, 104)
    d.set(cx, 1, 104, BELT)
    d.box(cx - 1, 4, 111, cx + 1, 4, 111, LAMP)
for z in (119, 121):                                                               # Trolleys, one inside the other
    for x in range(136, 143):
        d.set(x, 1, z, "iron_bars[east=true,north=false,south=false,west=true]")
d.box(148, 1, 120, 151, 1, 120, stairs("smooth_quartz", "north", top=True))
d.box(125, 1, 121, 128, 1, 121, stairs("smooth_quartz", "south", top=True))
d.loot(149, 1, 121, "warehouse", "north")

# ---- Upstairs: security
for x in range(89, 112):
    if d.get(x, UP + 1, 113) is None:
        d.box(x, UP + 1, 113, x, UP + 2, 113, "glass_pane")
for x in (89, 111):
    for z in (114, 115, 116):
        if d.get(x, UP + 1, z) is None:
            d.box(x, UP + 1, z, x, UP + 2, z, "glass_pane")
for x in (95, 105):
    d.clear(x, UP + 1, 113, x, UP + 3, 113)
    for a in (x - 1, x + 1):
        d.box(a, UP + 1, 113, a, UP + 3, 113, "iron_block")
    d.box(x - 1, UP + 4, 113, x + 1, UP + 4, 113, "iron_block")
    s = 1 if x < MID else -1
    d.box(x + 3 * s, UP + 1, 110, x + 3 * s, UP + 1, 116, BELT)
    d.box(x + 3 * s, UP + 2, 112, x + 3 * s, UP + 3, 114, DARK)
    d.box(x + 3 * s, UP + 2, 112, x + 3 * s, UP + 2, 114, "black_wool")
    d.set(x + 3 * s, UP + 2, 110, "brown_wool" if s > 0 else "decorated_pot")
    d.set(x + 4 * s, UP + 1, 111, stairs("wood", "east" if s > 0 else "west")) if x + 4 * s != MID else None
# People blocked the way with what they had
for x, y, z, b in ((93, 1, 112, "brown_wool"), (93, 2, 112, "gray_wool"), (94, 1, 112, "red_terracotta"), (94, 1, 111, "wood"), (93, 1, 111, "blue_wool"), (95, 1, 112, "brown_terracotta"), (95, 1, 111, stairs("wood", "south"))):
    if d.get(x, UP + y, z) is None:
        d.set(x, UP + y, z, b)
d.set(MID, UP + 1, 114, "lectern[facing=south]")


# ---- Upstairs: the lounges
def seats(x, z, n, colour):
    """Two rows of chairs, back to back."""
    d.box(x, UP + 1, z, x + n, UP + 1, z, stairs(colour, "south"))
    d.box(x, UP + 1, z + 1, x + n, UP + 1, z + 1, stairs(colour, "north"))
    d.set(x + n + 1, UP + 1, z, "wood_pressure_plate") if False else None


for x in (56, 68):
    seats(x, 111, 6, "dark_prismarine")
    seats(x, 114, 6, "dark_prismarine") if x == 56 else None
d.bed(69, UP + 1, 114, "east", "blue")                                              # Those who waited longest
d.bed(72, UP + 1, 115, "east", "red")
d.bed(69, UP + 1, 116, "east", "white")
d.box(75, UP + 1, 113, 75, UP + 2, 115, CASES[2])
d.set(75, UP + 1, 114, CASES[1])
d.set(74, UP + 1, 113, "campfire[lit=false,facing=north,signal_fire=false]")
d.set(71, UP + 1, 113, "barrel[facing=up]")
for x in (54, 66, 78):                                                              # Palms in tubs
    d.set(x, UP + 1, 116, "decorated_pot") if x != 66 else d.set(x, UP + 1, 116, "potted_bamboo") if False else None
    d.set(x, UP + 1, 110, "smooth_quartz")
    d.box(x, UP + 2, 110, x, UP + 4, 110, "jungle_log[axis=y]")
    for a, b in SIDES.values():
        for k in (1, 2):
            if d.get(x + a * k, UP + 6 - k, 110 + b * k) is None:
                d.set(x + a * k, UP + 6 - k, 110 + b * k, "jungle_leaves[persistent=true]")
    d.set(x, UP + 5, 110, "jungle_leaves[persistent=true]")
# The quiet lounge at the end of the wing: a piano, a bar, armchairs
for z in range(105, 117):
    if d.get(52, UP + 1, z) is None:
        d.box(52, UP + 1, z, 52, UP + 3, z, "dark_oak_planks" if z % 3 else "tinted_glass")
        d.set(52, UP + 4, z, slab("dark_oak"))
opening(52, 107, 52, 108, UP + 1)
d.box(43, UP, 105, 51, UP, 115, "red_terracotta")
d.box(43, UP + 1, 106, 46, UP + 1, 106, stairs("dark_oak", "north", top=True))
d.box(43, UP + 1, 105, 46, UP + 2, 105, "bookshelf") if False else None
d.set(44, UP + 2, 106, "brewing_stand")
d.set(46, UP + 2, 106, "decorated_pot")
d.box(48, UP + 1, 114, 50, UP + 1, 114, "black_concrete")
d.box(48, UP + 1, 113, 50, UP + 1, 113, stairs("quartz", "south", top=True))
d.set(50, UP + 1, 115, "black_concrete")
d.set(49, UP + 2, 114, "note_block")
d.set(49, UP + 1, 112, stairs("dark_oak", "south")) if False else d.set(49, UP + 1, 111, stairs("dark_oak", "north"))
for x, z, f in ((44, 110, "east"), (47, 110, "west"), (44, 112, "east")):
    d.set(x, UP + 1, z, stairs("resin_brick", opposite(f)))
d.set(45, UP + 1, 110, "red_carpet")
d.loot(43, UP + 1, 115, "treasure", "east")
# East: a shop everyone had to walk through, and the café
for x in range(114, 125):
    for z in (110, 116):
        pass
for z in (111, 113, 115):
    for x in range(115, 124):
        if d.get(x, UP + 1, z) is None and x != 119:
            d.set(x, UP + 1, z, "chiseled_bookshelf[facing=north]" if (x + z) % 4 == 0 else "wood")
            d.set(x, UP + 2, z, ("red_candle[candles=3,lit=false]", "decorated_pot", "blue_candle[candles=4,lit=false]", "green_candle[candles=2,lit=false]", None, "cyan_candle[candles=1,lit=false]")[(x * 5 + z) % 6])
d.box(113, UP, 110, 125, UP, 116, lambda x, y, z: "purple_terracotta" if d.get(x, y, z) == "floor" else None)
d.loot(125, UP + 1, 115, "shop", "west")
d.box(143, UP, 110, 157, UP, 116, lambda x, y, z: ("white_terracotta" if (x + z) % 2 else "red_terracotta") if d.get(x, y, z) == "floor" else None)
d.box(152, UP + 1, 111, 152, UP + 1, 115, stairs("wood", "east", top=True))
d.box(156, UP + 1, 111, 156, UP + 1, 113, "smoker[facing=west]")
d.set(156, UP + 1, 114, "water_cauldron[level=2]")
d.loot(156, UP + 1, 115, "kitchen", "west")
d.set(152, UP + 2, 112, "cake")
d.set(152, UP + 2, 114, "decorated_pot")
for x, z in ((144, 112), (148, 112), (146, 115), (150, 115)):
    d.set(x, UP + 1, z, "wood_fence")
    d.set(x, UP + 2, z, "wood_pressure_plate")
    d.set(x - 1, UP + 1, z, stairs("wood", "west"))
    d.set(x + 1, UP + 1, z, stairs("wood", "east"))
seats(128, 111, 6, "resin_brick")
seats(128, 114, 6, "resin_brick")
for x in range(60, 150, 8):
    if d.get(x, UP + 1, 117):
        d.set(x, UP + 1, 117, "trim")
        d.set(x, UP + 2, 117, LAMP)

# ---- Up through one of the pillars, on to the bird's back
px, pz = MID - 15, 111
d.box(px, UP + 1, pz, px, 30, pz, "ladder[facing=north]")
for y in range(UP + 1, 31):
    if d.get(px, y, pz + 1) is None:
        d.blocks.pop((px, y, pz), None)
top = max(y for y in range(6, 30) if d.get(px, y, pz + 1))
for y in range(top, 31):
    d.blocks.pop((px, y, pz), None)
d.clear(px, UP + 1, pz - 3, px, UP + 2, pz - 1)
d.set(px, top, pz, "ladder[facing=north]")
d.clear(px, top + 1, pz - 1, px, top + 3, pz + 1)

# ------------------------------------------------------------------------------------------------ The aircraft on the apron

def park(part, x, y, z, turns=0):
    part = dress(part)
    if turns == 0:
        for (px, py, pz), block in part.items():
            d.set(x + px, y + py, z + pz, block)
    else:
        d.paste(part, x, y, z, turns)


park(airliner("blue_concrete", "blue_concrete", "dark_prismarine"), GATE1 - 23, 1, 51)
park(airliner("orange_concrete", "orange_concrete", "resin_brick", hump=True, engines=(8, 16), span=25), GATE2 - 25, 1, 51)
park(propeller_plane(), GATE3 - 15, 1, 66)
for i in range(3):                                                             # Steps up to its door
    d.set(GATE3 + 5 - i, 1 + i, 76, stairs("cut_copper", "west"))
    d.box(GATE3 + 5 - i, 1, 76, GATE3 + 5 - i, i, 76, "iron_block") if i else None


def jetty(gx):
    """The covered way from the upper floor to the aircraft's door."""
    a = gx + 9
    d.box(a - 1, UP, 88, a + 1, UP, 103, "polished_andesite")
    for z in range(88, 104):
        for x in (a - 2, a + 2):
            d.set(x, UP, z, "trim")
            d.box(x, UP + 1, z, x, UP + 3, z, "glass" if z % 4 and z not in (89, 90, 91) else "wall")
        d.box(a - 2, UP + 4, z, a + 2, UP + 4, z, "roof" if z % 4 else "trim")
    d.box(a - 2, UP, 87, a + 2, UP + 4, 87, "wall")
    d.box(gx + 4, UP, 89, a - 2, UP, 91, "polished_andesite")
    d.box(gx + 4, UP + 4, 89, a - 2, UP + 4, 91, DARK)
    for x in range(gx + 4, a - 1):
        for z in (89, 91):
            d.box(x, UP + 1, z, x, UP + 3, z, DARK)
        d.clear(x, UP + 1, 90, x, UP + 3, 90)
    d.clear(gx + 3, UP + 1, 90, gx + 3, UP + 3, 90)
    d.clear(a - 1, UP + 1, 104, a + 1, UP + 3, 104)
    d.box(a - 2, UP + 1, 104, a - 2, UP + 4, 104, "trim")
    d.box(a + 2, UP + 1, 104, a + 2, UP + 4, 104, "trim")
    d.box(a - 1, UP + 4, 104, a + 1, UP + 4, 104, "trim")
    d.box(a, 1, 89, a, UP - 1, 89, "iron_block")
    d.box(a - 1, 1, 89, a + 1, 1, 89, TYRE)
    d.box(a, 1, 97, a, UP - 1, 97, "trim")
    d.set(a - 3, UP + 1, 106, stairs("smooth_quartz", "south", top=True))
    d.set(a - 3, UP + 2, 106, "black_stained_glass_pane[east=true,north=false,south=false,west=true]")
    d.box(a - 4, UP + 5, 105, a - 2, UP + 6, 105, "yellow_concrete")
    d.set(a - 3, UP + 5, 105, BLACK)
    # Stairs down to the ground beside it, for the crew
    d.flight(a + 3, 1, 95, "north", UP, width=1, material="cut_copper", under=None)
    d.box(a + 3, UP, 88, a + 3, UP, 90, "cut_copper")
    d.box(a + 4, UP + 1, 88, a + 4, UP + 1, 90, BARS)
    d.box(a + 4, UP, 88, a + 4, UP, 90, "cut_copper")
    d.clear(a + 2, UP + 1, 89, a + 2, UP + 2, 89)


jetty(GATE1)
jetty(GATE2)

# ---- The one on the runway: lined up, doors open, slides out
park(airliner("purple_concrete", "purple_concrete", "purpur", slides=True, engines=(9,), span=18), 36, 1, 2, 3)

# ------------------------------------------------------------------------------------------------ The hangar

HX1, HX2, HZ = 3, 38, 80


def arch(z, wide=23.5, high=18.5):
    t = abs(z - HZ) / wide
    return high * (1 - t ** 2.6) ** (1 / 2.2) if t < 1 else 0


for x in range(HX1, HX2 + 1):
    for z in range(HZ - 23, HZ + 24):
        h = halves(arch(z))
        inner = max(0, min(arch(z - 1), arch(z + 1)))
        y = math.floor(h)
        rib = (x - HX1) % 7 == 0
        d.box(x, max(1, min(y, math.floor(inner) + 1)), z, x, y, z, "trim" if rib else "roof")
        if h > y:
            d.set(x, y + 1, z, slab("trim" if rib else "roof"))
        if abs(z - HZ) in (8, 9, 10) and not rib:
            d.set(x, y, z, "glass")
            if d.get(x, y + 1, z):
                d.blocks.pop((x, y + 1, z), None)
        if abs(z - HZ) >= 21 and d.get(x, 1, z):
            d.set(x, 1, z, "foundation")
d.box(HX1 + 1, 0, HZ - 22, HX2, 0, HZ + 22, lambda x, y, z: "light_gray_concrete" if (x // 6 + z // 6) % 2 else "smooth_stone")
for z in range(HZ - 22, HZ + 23):                                              # The back wall, and the front with its doors
    top = math.floor(arch(z)) - 1
    for y in range(1, top + 1):
        pillar = (z - HZ) % 6 == 0
        d.set(HX1 + 1, y, z, "accent" if pillar else "glass_pane" if y in (9, 10, 11, 12, 14, 15) else "wall")
        d.set(HX1, y, z, "accent") if pillar and y <= top else None
        if y > 11:
            d.set(HX2 - 1, y, z, "trim" if y == 12 or (z - HZ) % 6 == 0 else "glass_pane" if y in (14, 15) else "wall")
        elif abs(z - HZ) > 19:
            d.set(HX2 - 1, y, z, "wall")
    if top >= 12:
        d.set(HX2, 12, z, slab("trim"))
for z1, z2, x in ((61, 66, HX2 - 2), (64, 69, HX2 - 3), (93, 98, HX2 - 2)):       # Sliding leaves, most of them pushed aside
    for z in range(z1, z2 + 1):
        for y in range(1, min(12, math.floor(arch(z)) - 1)):
            d.set(x, y, z, "trim" if z in (z1, z2) or y in (1, 6, 11) else "glass_pane" if y in (8, 9) else "accent")


def flying_boat():
    """A high wing with four engines over a boat's hull, on a cradle. 26 long, 31 across; its nose to the south."""
    fresh()
    nose, end = 52, 26
    for z in range(end, nose + 1):
        i, j = nose - z, z - end
        w = min(2.6, 0.9 + i * 0.5) if i < 4 else 2.6 if j > 12 else 0.7 + 1.9 * j / 12
        keel = 3 + (max(0, 3 - i) * 0.7) + (max(0, 12 - j) * 0.28)
        roof = 7.4 - (1.6 if i < 2 else 0.8 if i < 4 else 0)
        for x in range(-3, 4):
            for y in range(2, 9):
                low = keel + max(0, abs(x) - 1) * 0.6
                if abs(x) <= w and low <= y <= roof - max(0, abs(x) - 1.6):
                    skin = abs(x) > w - 1 or y < low + 1 or y > roof - max(0, abs(x) - 1.6) - 1 or i < 1 or j < 7
                    if skin:
                        T.set(C + x, y, z, "red_terracotta" if y <= 3 else "white_terracotta" if y > 4 else "yellow_terracotta")
                    if y == 6 and abs(x) >= 2 and 5 < i < 17 and i % 3 == 1 or i in (2, 3) and y == 6:
                        T.set(C + x, y, z, "glass")
    for z in range(34, 50):
        for x in (-1, 0, 1):
            T.set(C + x, 3, z, "wood")
            for y in (4, 5, 6):
                T.blocks.pop((C + x, y, z), None)
            T.set(C + x, 7, z, "white_terracotta")
    for side in (-1, 1):
        for a in range(0, 16):
            t = a / 15
            for z in range(round(37 + t * 2), round(44 - t * 2) + 1):
                slabbed(C + side * a, 8.5, z, "smooth_quartz")
        for a in (5, 10):
            for z in range(41, 48):
                for x in (-1, 0, 1):
                    for y in (-1, 0, 1):
                        if abs(x) + abs(y) < 2:
                            T.set(C + side * a + x, 9 + y, z, "white_terracotta" if z < 46 else BLACK)
            T.set(C + side * a, 9, 48, "red_terracotta")
            for k in (-2, -1, 1, 2):
                T.set(C + side * a, 9 + k, 48, POST) if not (side > 0 and a == 5) else None
        T.box(C + side * 12, 3, 38, C + side * 12, 3, 43, "red_terracotta")          # Floats
        T.box(C + side * 12, 4, 40, C + side * 12, 8, 40, POST)
        for y in range(4, 8):
            T.set(C + side * (2 + (y > 5)), y, 40, "white_terracotta") if y < 8 else None
        for a in range(1, 6):
            T.box(C + side * a, 9, 27, C + side * a, 9, 30, slab("smooth_quartz"))
        T.box(C + side * 2, 1, 33, C + side * 2, 2, 33, "wood_log[axis=y]")
        T.box(C + side * 2, 1, 44, C + side * 2, 2, 44, "wood_log[axis=y]")
    T.box(C, 7, 26, C, 8, 31, "white_terracotta")
    T.box(C - 1, 8, 36, C + 1, 8, 45, "white_terracotta")
    for y in range(9, 15):
        T.box(C, y, 26, C, y, 31 - (y - 9) // 2, "red_terracotta" if y > 11 else "white_terracotta")
    for y in (4, 5):
        T.blocks.pop((C + 2, y, 42), None)
        T.blocks.pop((C + 2, y, 41), None)
    T.set(C + 2, 3, 42, "wood")
    # Made ready for a long journey
    T.set(C, 4, 49, stairs("wood", "north"))
    T.set(C, 4, 50, "polished_blackstone") if False else None
    T.set(C - 1, 4, 35, "red_bed[facing=south,part=head]") if False else None
    T.set(C - 1, 4, 36, "green_bed[facing=north,part=foot]")
    T.set(C - 1, 4, 35, "green_bed[facing=north,part=head]")
    T.set(C + 1, 4, 34, "barrel[facing=up]")
    T.set(C + 1, 5, 34, "barrel[facing=up]")
    T.set(C - 1, 4, 47, "cartography_table")
    T.set(C - 1, 4, 45, "hay_block[axis=y]")
    T.set(C - 1, 4, 44, "potted_oak_sapling")
    T.set(C - 1, 4, 43, "potted_wheat") if False else T.set(C - 1, 4, 43, "potted_poppy")
    T.set(C - 1, 4, 40, "smoker[facing=east]")
    T.set(C - 1, 4, 39, "loot:treasure[facing=east]")
    T.set(C - 1, 4, 38, "loot:kitchen[facing=east]")
    return {at: b for at, b in T.blocks.items() if b is not None}


park(flying_boat(), 10, 1, HZ - 16, 3)
cx = 10 + (42 - 26)                                                               # Its door is now to the north
d.flight(cx, 1, HZ - 5, "south", 3, width=2, material="wood", under="wood") if False else None
for i in range(3):
    for x in (25, 26):
        if d.get(x, 1 + i, HZ - 5 + i) is None or True:
            d.set(x, 1 + i, HZ - 6 + i + 1, stairs("wood", "south"))
            if i:
                d.box(x, 1, HZ - 5 + i, x, i, HZ - 5 + i, "wood")
d.box(28, 0, HZ - 12, 33, 0, HZ - 6, YELLOW)                                      # The engine it still lacks, on a stand
d.box(29, 0, HZ - 11, 32, 0, HZ - 7, "smooth_stone")
d.box(30, 1, HZ - 10, 31, 1, HZ - 10, "wood_fence")
d.box(30, 2, HZ - 10, 31, 3, HZ - 8, "white_terracotta")
d.box(30, 2, HZ - 7, 31, 3, HZ - 7, BLACK)
d.box(30, 1, HZ - 8, 31, 1, HZ - 8, "wood_fence")
for z in range(HZ - 14, HZ + 15):                                                 # A crane under the roof
    d.set(20, 15, z, "yellow_terracotta")
for z in (HZ - 15, HZ + 15):
    d.box(6, 14, z, 35, 14, z, "iron_block")
    d.set(20, 15, z, "yellow_terracotta")
    for x in (6, 20, 35):
        y = 13
        while y > 0 and d.get(x, y, z) is None:
            d.set(x, y, z, "iron_bars[east=false,north=false,south=false,west=false]" if False else "trim_wall")
            y -= 1
d.box(20, 10, HZ - 9, 20, 14, HZ - 9, "iron_chain[axis=y]")
d.set(20, 9, HZ - 9, "grindstone[face=ceiling,facing=north]")
# Benches, racks and drums; an office on posts in the corner
d.box(5, 1, 74, 5, 1, 88, stairs("wood", "west", top=True))
for z, b in ((75, "anvil[facing=north]"), (77, "grindstone[face=floor,facing=east]"), (79, "smithing_table"), (82, "stonecutter[facing=east]"), (85, "crafting_table"), (87, "lever[face=floor,facing=east,powered=false]")):
    d.set(5, 2 if "table" not in b else 1, z, b)
d.box(5, 3, 73, 5, 4, 89, lambda x, y, z: "chiseled_bookshelf[facing=east]" if (z * 3 + y) % 5 == 0 else "wood_trapdoor[facing=east,half=top,open=true]" if (z + y) % 3 else None)
d.loot(5, 1, 91, "tools", "east")
d.loot(5, 1, 92, "tools", "east")
for x, z, c in ((8, 97, "red"), (9, 97, "red"), (8, 98, "blue"), (10, 98, "yellow"), (11, 97, "red")):
    d.box(x, 1, z, x, 1 + (x + z) % 2, z, c + "_terracotta")
d.box(5, 6, 60, 13, 6, 71, "floor")
for x, z in ((13, 71), (13, 65), (5, 71)):
    d.box(x, 1, z, x, 5, z, "wood_log[axis=y]")
for x in range(5, 14):
    for y in range(7, 10):
        if d.get(x, y, 71) is None:
            d.set(x, y, 71, "white_terracotta" if y == 7 else "glass_pane" if x % 3 else "white_terracotta")
for z in range(60, 72):
    for y in range(7, 10):
        if d.get(13, y, z) is None:
            d.set(13, y, z, "white_terracotta" if y == 7 or z % 4 == 0 else "glass_pane")
d.clear(13, 7, 69, 13, 8, 69)
d.flight(20, 1, 69, "west", 6, width=2, material="wood", under=None) if False else None
for i in range(6):
    for z in (69, 70):
        d.set(19 - i, 1 + i, z, stairs("wood", "west"))
    d.set(19 - i, 2 + i, 71, "wood_fence")
    d.set(19 - i, 1 + i, 71, "wood")
d.clear(13, 7, 69, 13, 8, 70)
d.box(8, 7, 65, 10, 7, 65, stairs("wood", "south", top=True))
d.set(9, 7, 64, stairs("wood", "north"))
d.set(8, 8, 65, "candle[candles=3,lit=false]")
d.bed(6, 7, 68, "north", "gray")
d.loot(6, 7, 70, "office", "east")
d.set(12, 7, 63, "cartography_table") if d.get(12, 7, 63) is None else None

# ------------------------------------------------------------------------------------------------ The flying club

d.box(2, 0, 107, 39, 0, 142, "grass")
for x, z, colour, wing, turns in ((5, 110, "red_concrete", "top", 0), (21, 109, "yellow_concrete", "low", 0), (24, 124, "light_blue_concrete", "top", 1)):
    part = dress(light_plane(colour, wing))
    d.paste(part, x, 1, z, turns)
d.box(5, 0, 128, 20, 0, 140, "floor")
d.walls(5, 1, 130, 20, 4, 140, "wall")
d.walls(5, 1, 130, 20, 1, 140, "foundation")
for x in (5, 10, 15, 20):
    for z in (130, 140):
        d.box(x, 1, z, x, 4, z, "wood_log[axis=y]")
for x in (7, 8, 17, 18):
    for z in (130, 140):
        d.box(x, 2, z, x, 3, z, "glass_pane")
for x in (5, 20):
    d.box(x, 2, 134, x, 3, 136, "glass_pane")
d.clear(12, 1, 130, 13, 3, 130)
d.gable_roof(4, 126, 21, 142, 5, ridge="x")
for x in (5, 10, 15, 20):
    d.box(x, 1, 127, x, 5, 127, "wood_fence")
bench(6, 128, 9, 128, "north")
d.box(6, 1, 137, 11, 1, 137, stairs("wood", "south", top=True))
d.set(11, 1, 138, stairs("wood", "west", top=True))
d.set(8, 2, 137, "brewing_stand")
d.box(6, 1, 139, 9, 2, 139, "bookshelf")
d.loot(10, 1, 139, "home", "north")
for x in (6, 8, 10):
    d.set(x, 1, 135, "wood_fence")
    d.set(x, 2, 135, "green_carpet")
d.set(17, 1, 137, "wood_fence")
d.set(17, 2, 137, "wood_pressure_plate")
for x, f in ((16, "east"), (18, "west")):
    d.set(x, 1, 137, stairs("wood", opposite(f)))
d.box(9, 5, 134, 15, 5, 134, "wood_beam[axis=x]")                                      # An old propeller over the bar
d.set(12, 5, 134, "yellow_terracotta")
for x in (10, 14):                                                                     # On chains from the rafters
    for y in range(6, 20):
        if d.get(x, y, 134) is not None:
            break
        d.set(x, y, 134, "iron_chain[axis=y]")
d.box(24, 1, 138, 24, 9, 138, POST)                                                 # Windsock
d.box(25, 9, 138, 25, 9, 138, "orange_wool")
d.set(26, 9, 138, "white_wool")
d.set(27, 9, 138, "orange_wool")
d.set(28, 8, 138, "white_wool")
stroke([(12.5, 127), (16, 122), (22, 118), (36, 106)], 3, "dirt_path")

# ------------------------------------------------------------------------------------------------ The control tower

VX, VZ = 178, 117
d.box(168, 0, 109, 194, 0, 126, "paving_2")
d.box(169, 0, 110, 193, 0, 124, "cyan_terracotta")
d.walls(169, 1, 110, 193, 5, 124, "wall")
d.walls(169, 1, 110, 193, 1, 124, "foundation")
d.box(169, 5, 110, 193, 5, 124, "flat_roof")
d.walls(168, 5, 109, 194, 5, 125, slab("trim", top=True))
d.walls(169, 6, 110, 193, 6, 124, slab("trim"))
for x in range(171, 192, 4):
    for z in (110, 124):
        d.box(x, 2, z, x + 1, 3, z, "glass_pane")
        d.box(x - 1, 1, z + (1 if z > 117 else -1), x - 1, 4, z + (1 if z > 117 else -1), "accent")
for z in (113, 116, 120):
    d.box(193, 2, z, 193, 3, z + 1, "glass_pane")
TALL = 40
for x in range(VX - 10, VX + 11):
    for z in range(VZ - 10, VZ + 11):
        r = math.hypot(x - VX, z - VZ)
        for y in range(1, TALL + 1):
            outer = 4.4 + max(0, y - 33) ** 1.5 * 0.22
            if r <= outer and r > 3.2:
                d.set(x, y, z, "wall" if r <= 4.4 and y < 34 else "trim")
            elif r <= 3.2:
                d.blocks.pop((x, y, z), None)
        if r <= 3.2:
            d.set(x, 0, z, "trim")
for y in range(1, TALL + 1):                                                          # Four fins that thin out as they climb
    reach = 4 + 5.5 * max(0, 1 - y / 26) ** 1.6 + (0.6 if y < 34 else 0)
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        for k in range(20, round(reach * 10) + 1):
            x, z = round(VX + dx * k / 10 * 0.707), round(VZ + dz * k / 10 * 0.707)
            if math.hypot(x - VX, z - VZ) > 3.3:
                d.set(x, y, z, "accent")
for y in range(4, 34):                                                                  # Slots of light
    if y % 5:
        for x, z in ((VX, VZ + 4), (VX, VZ - 4), (VX - 4, VZ), (VX + 4, VZ)):
            d.set(x, y, z, "glass_pane")
CAB = 7.4
for x in range(VX - 12, VX + 13):
    for z in range(VZ - 12, VZ + 13):
        r = math.hypot(x - VX, z - VZ)
        if r <= 9.4:
            d.set(x, TALL, z, "trim" if r > 3.2 else None) if r > 3.2 else None
            if r > 8.5:
                d.set(x, TALL + 1, z, "trim_wall")
        for y in range(TALL + 1, TALL + 7):
            lean = 6.4 + (y - TALL - 1) * 0.32
            if lean - 1 < r <= lean:
                a = math.degrees(math.atan2(z - VZ, x - VX)) % 45
                d.set(x, y, z, "trim" if y == TALL + 1 else "accent" if min(a, 45 - a) * math.pi / 180 * r < 0.6 else "light_blue_stained_glass")
        if r <= 9.3:
            d.set(x, TALL + 7, z, "trim")
        if r <= 8.3:
            d.set(x, TALL + 8, z, "roof" if r <= 7.3 else slab("roof"))
        if r <= 5:
            d.set(x, TALL + 9, z, slab("roof") if r > 3 else "roof")
helix(VX, VZ, 0.7, 3.2, 0, TALL, 8, start=90, material="trim", landing="trim")
d.box(VX, 1, VZ, VX, TALL, VZ, "trim")
d.set(VX, TALL + 1, VZ, "trim_wall")
for x in range(VX - 5, VX + 6):                                                         # The desk that looks all round
    for z in range(VZ - 5, VZ + 6):
        r = math.hypot(x - VX, z - VZ)
        if 4.3 < r <= 5.35 and z < VZ + 4:
            face = ("west" if x < VX else "east") if abs(x - VX) > abs(z - VZ) else ("north" if z < VZ else "south")
            d.set(x, TALL + 1, z, stairs("polished_blackstone", face, top=True))
            if (x * 3 + z) % 4 == 0:
                d.set(x, TALL + 2, z, "black_stained_glass_pane")
            elif (x + z) % 5 == 0:
                d.set(x, TALL + 2, z, "repeater[facing=north,delay=2,locked=false,powered=false]") if False else d.set(x, TALL + 2, z, "polished_blackstone_button[face=floor,facing=north,powered=false]")
d.clear(VX - 1, TALL + 1, VZ + 5, VX, TALL + 3, VZ + 7)
d.loot(VX + 2, TALL + 1, VZ + 4, "office", "north")
d.set(VX + 3, TALL + 1, VZ + 4, "lectern[facing=north]")
d.set(VX - 3, TALL + 1, VZ + 4, "campfire[lit=false,facing=north,signal_fire=false]")
for x in range(VX - 1, VX + 2):
    d.set(x, TALL + 10, VZ, "iron_block")
d.box(VX, TALL + 11, VZ, VX, TALL + 14, VZ, "trim_wall")
for x in range(VX - 5, VX + 6):                                                          # Its radar has stopped
    d.set(x, TALL + 15, VZ, "iron_bars[east=true,north=false,south=false,west=true]")
    d.set(x, TALL + 16, VZ - 1 if abs(x - VX) > 3 else VZ, "white_concrete") if abs(x - VX) < 5 else None
    if 3 < abs(x - VX) < 5:
        d.set(x, TALL + 15, VZ - 1, "white_concrete")
for x, z in ((VX + 4, VZ + 3), (VX - 4, VZ - 3)):
    d.box(x, TALL + 9, z, x, TALL + 13, z, "lightning_rod[facing=up]")
d.set(VX, TALL + 17, VZ, "red_concrete")
# Doors, and the rooms at its foot
d.clear(VX - 5, 1, VZ, VX - 3, 3, VZ + 1)
d.clear(169, 1, 119, 169, 3, 120)
d.clear(VX + 3, 1, VZ - 1, VX + 5, 2, VZ - 1)
d.clear(180, 1, 124, 180, 2, 124)
d.box(184, 1, 111, 184, 4, 117, "white_terracotta")
d.clear(184, 1, 113, 184, 2, 113)
d.box(187, 1, 111, 192, 1, 111, stairs("polished_blackstone", "north", top=True))
d.box(187, 2, 111, 192, 2, 111, "black_stained_glass_pane")
for x in (188, 191):
    d.set(x, 1, 112, stairs("wood", "south"))
d.box(192, 1, 121, 192, 3, 123, "iron_block")
d.box(186, 1, 123, 189, 2, 123, "bookshelf")
d.loot(191, 1, 123, "books", "north")
d.box(170, 1, 123, 173, 1, 123, stairs("wood", "south"))
d.set(171, 1, 121, "wood_fence")
d.set(171, 2, 121, "wood_pressure_plate")
d.bed(170, 1, 111, "south", "blue")
d.box(172, 1, 111, 172, 3, 114, "white_terracotta")

# ------------------------------------------------------------------------------------------------ The fire station

d.box(172, 0, 55, 196, 0, 76, "smooth_stone")
d.walls(172, 1, 55, 196, 9, 76, "wall")
d.walls(172, 1, 55, 196, 1, 76, "foundation")
d.box(173, 9, 56, 195, 9, 75, "flat_roof")
d.walls(172, 9, 55, 196, 9, 76, "trim")
d.walls(172, 10, 55, 196, 10, 76, "accent")
d.walls(172, 11, 55, 196, 11, 76, slab("trim"))
for i, z in enumerate((57, 64, 71)):                                                       # Three doors towards the airfield
    d.clear(172, 1, z - 1 if z > 57 else z, 172, 6, z + 4)
    z0 = z if z == 57 else z - 1
    for zz in range(z0, z + 5):
        d.set(172, 7, zz, "trim")
        up = (1, 6, 4)[i]
        for y in range(up, 7):
            if i != 1:
                d.set(172, y, zz, RED if y != 4 else "glass")
        d.box(166, 0, zz, 171, 0, zz, DARK)
    for y in range(1, 9):
        d.set(171, y, z0 - 1, "accent")
d.box(171, 1, 76, 171, 8, 76, "accent")
d.box(170, 8, 55, 171, 8, 76, slab("trim"))
for x in (176, 180, 184, 188, 192):
    for z in (55, 76):
        d.box(x, 3, z, x + 1, 6, z, "glass_pane")
for z in range(58, 75, 4):
    d.box(196, 2, z, 196, 3, z + 1, "glass_pane")
    d.box(196, 6, z, 196, 7, z + 1, "glass_pane")


def fire_engine(colour="lime_terracotta"):
    """Eleven long, its nose to the south; it can be climbed into."""
    fresh()
    T.box(C - 1, 2, 30, C + 1, 4, 40, colour)
    T.box(C - 1, 1, 30, C + 1, 1, 40, DARK)
    for side in (-1, 1):
        for z in (31, 33, 38):
            T.set(C + side, 1, z, TYRE)
            T.set(C + side, 1, z + 0, TYRE)
        T.box(C + side, 4, 38, C + side, 4, 39, "glass")
        T.box(C + side, 3, 31, C + side, 3, 36, WHITE)
        T.set(C + side, 3, 39, None)
        T.blocks.pop((C + side, 3, 39), None)
        T.set(C + side, 2, 39, stairs("smooth_quartz", "east" if side < 0 else "west"))
    for y in (2, 3, 4):
        T.blocks.pop((C, y, 39), None)
        T.set(C, y, 40, "glass" if y == 4 else colour)
    T.box(C - 1, 5, 38, C + 1, 5, 40, colour)
    T.set(C, 2, 38, stairs("wood", "north"))
    T.box(C - 1, 5, 31, C + 1, 5, 36, slab("smooth_quartz"))
    T.set(C, 6, 39, LAMP)
    T.box(C, 6, 36, C, 6, 36, "red_concrete")
    T.box(C, 6, 37, C, 6, 38, "lightning_rod[facing=south]")
    return {at: b for at, b in T.blocks.items() if b is not None}


park(fire_engine(), 175, 1, 58, 1)
park(fire_engine(), 157, 1, 64, 1)
park(fire_engine("red_concrete"), 176, 1, 71, 1)
d.box(188, 1, 56, 188, 8, 75, "white_terracotta")                                          # Two floors behind the bays
d.box(189, 5, 56, 195, 5, 75, "floor")
d.box(189, 0, 56, 195, 0, 75, "red_terracotta")
for z in (63, 69):
    d.box(189, 1, z, 195, 4, z, "white_terracotta")
    d.clear(191, 1, z, 191, 2, z)
d.clear(188, 1, 60, 188, 3, 61)
d.clear(188, 1, 72, 188, 3, 72)
d.flight(194, 1, 74, "north", 5, width=2, material="wood", under=None)
d.box(192, 6, 69, 192, 6, 74, "wood_fence")
d.box(189, 1, 57, 189, 1, 59, "barrel[facing=up]")
d.box(192, 1, 56, 195, 1, 56, stairs("wood", "north", top=True))
for z in (57, 60, 63):
    d.bed(194, 6, z, "east", ("red", "white", "red")[z % 3]) if d.get(195, 6, z) is None else None
d.loot(195, 6, 58, "armory", "west")
d.set(191, 1, 66, "wood_fence")
d.set(191, 2, 66, "wood_pressure_plate")
for a, b in SIDES.items():
    d.set(191 + b[0], 1, 66 + b[1], stairs("wood", a))
d.loot(195, 1, 71, "medical", "west")
d.clear(188, 6, 66, 188, 7, 66)                                                              # and a pole to slide down
d.box(187, 1, 66, 187, 8, 66, POST)
d.box(187, 5, 65, 187, 5, 67, "wood")
d.set(187, 5, 66, POST)
d.box(192, 10, 57, 195, 15, 60, "wall")                                                     # Tower to dry the hoses
d.box(193, 10, 58, 194, 15, 59, "air")
d.clear(193, 10, 58, 194, 15, 59)
for y in (12, 13, 14):
    for x, z in ((192, 58), (195, 58), (193, 57), (193, 60)):
        d.set(x, y, z, BARS)
d.hip_roof(191, 56, 196, 61, 16)

# ------------------------------------------------------------------------------------------------ The fuel farm

d.box(172, 0, 81, 196, 0, 104, "cobbles")
d.walls(172, 1, 81, 196, 1, 104, "foundation")
d.walls(172, 2, 81, 196, 2, 104, slab("trim"))
d.clear(172, 1, 91, 172, 2, 94)
for i, (tx, tz, high) in enumerate(((180, 87, 8), (190, 88, 10), (184, 98, 7))):
    for x in range(tx - 5, tx + 6):
        for z in range(tz - 5, tz + 6):
            r = math.hypot(x - tx, z - tz)
            if r <= 4.4:
                for y in range(1, high + 1):
                    if True:
                        d.set(x, y, z, ("red_concrete", "yellow_concrete", "blue_concrete")[i] if y == high - 2 and r > 3.4 else "trim")
                if r > 3.4:
                    d.set(x, high + 1, z, "trim_wall")
    d.set(tx, high + 1, tz, "trim")
    d.set(tx, high + 2, tz, "cut_copper_slab[type=bottom]")
for y in range(1, 9):                                                                      # Ladder, and a gangway between the tanks
    d.set(180, y, 92, "ladder[facing=south]")
d.blocks.pop((180, 9, 91), None)
d.clear(184, 9, 87, 184, 9, 88)
d.box(185, 8, 87, 185, 8, 88, "cut_copper")
d.box(184, 9, 87, 184, 11, 88, "air")
d.clear(184, 9, 87, 185, 11, 88)
d.box(186, 9, 87, 186, 9, 88, stairs("trim", "east"))
d.clear(186, 10, 87, 186, 12, 88)
d.box(187, 11, 87, 187, 11, 88, "air")
d.clear(187, 11, 87, 187, 11, 88)
for x in (185,):
    d.set(x, 9, 86, "trim_wall")
    d.set(x, 9, 89, "trim_wall")
for z in range(93, 97):
    d.set(176, 1, z, "copper_block" if z % 2 else "cut_copper")
d.box(176, 2, 93, 176, 2, 96, "lightning_rod[facing=up]")
d.box(176, 1, 87, 176, 1, 92, "cut_copper")
d.box(177, 1, 96, 180, 1, 96, "cut_copper")
d.set(176, 3, 94, LAMP)


def bowser():
    """The lorry that brings fuel to the aircraft."""
    fresh()
    T.box(C - 1, 1, 30, C + 1, 1, 39, DARK)
    for side in (-1, 1):
        for z in (31, 33, 38):
            T.set(C + side, 1, z, TYRE)
    T.box(C - 1, 2, 30, C + 1, 4, 36, "white_terracotta")
    T.box(C - 1, 3, 30, C + 1, 3, 36, "red_terracotta")
    T.box(C - 1, 2, 38, C + 1, 3, 39, "yellow_terracotta")
    T.box(C - 1, 3, 39, C + 1, 3, 39, "glass_pane")
    T.box(C - 1, 4, 38, C + 1, 4, 39, slab("smooth_quartz"))
    return dict(T.blocks)


park(bowser(), 157, 1, 88, 0)
park(bowser(), 174, 1, 100, 1) if False else None


def tug(x, z, n, colour="yellow_terracotta"):
    """A tractor with n baggage carts behind it, heading west."""
    d.box(x, 1, z, x + 1, 1, z, colour)
    d.set(x + 1, 2, z, stairs(colour.replace("_terracotta", "_concrete") if False else "polished_blackstone", "east"))
    d.set(x, 2, z, POST)
    for i in range(n):
        a = x + 3 + i * 4
        d.set(a - 1, 1, z, "iron_chain[axis=x]")
        d.box(a, 1, z, a + 2, 1, z, "polished_andesite_slab[type=top]")
        d.box(a, 2, z, a + 2, 2, z, lambda p, q, r: CASES[(p * 3 + r + i) % 7] if (p + i) % 4 else None)
        d.set(a, 3, z, POST) if False else None


tug(82, 98, 3)
tug(113, 95, 2)
for x, z in ((60, 98), (72, 98), (128, 98), (147, 97)):                                       # Cones and chocks
    d.set(x, 1, z, "orange_terracotta") if False else d.set(x, 1, z, "red_candle[candles=1,lit=false]")

# ------------------------------------------------------------------------------------------------ The street side: the drive, following the wings

DRIVE = [(54, 203), (54, 166), (60, 148), (78, 142.5), (100, 144.5), (122, 142.5), (140, 148), (146, 166), (146, 203)]
for x in range(42, 159):                                                         # A pavement along the front
    d.box(x, 0, FRONT[x] + 1, x, 0, 146, "paving")
d.box(36, 0, 124, 41, 0, 146, "paving")
stroke(DRIVE, 13.5, "paving", keep=("smooth_quartz", "polished_diorite", DARK))
stroke(DRIVE, 9, "road", keep=("smooth_quartz", "polished_diorite"))
line = spline(DRIVE, 1.0)
for i, (x, z) in enumerate(line):
    if i % 7 < 3 and z < 199.5:
        d.set(round(x), 0, round(z), WHITE)
d.box(91, 0, 137, 109, 0, 139, "polished_diorite")
for x in range(94, 107, 2):                                                      # A crossing
    d.box(x, 0, 140, x, 0, 149, WHITE) if False else d.box(x, 0, 141, x, 0, 148, WHITE)
for x in (93, 107):
    d.box(x, 0, 140, x, 0, 149, "road")


def car(colour, taxi=False):
    """Three wide, five long, its nose to the south."""
    fresh()
    T.box(C - 1, 1, 30, C + 1, 1, 34, colour)
    for side in (-1, 1):
        for z in (31, 33):
            T.set(C + side, 1, z, TYRE)
    T.box(C - 1, 2, 31, C + 1, 2, 32, "black_stained_glass")
    T.box(C - 1, 3, 31, C + 1, 3, 32, colour.replace("_terracotta", "").replace("_concrete", "") + "_carpet")
    T.box(C - 1, 2, 30, C + 1, 2, 30, "polished_blackstone_slab[type=bottom]") if False else None
    T.box(C - 1, 2, 33, C + 1, 2, 33, "black_stained_glass_pane[east=true,north=false,south=false,west=true]") if False else None
    if taxi:
        T.set(C, 3, 31, LAMP)
    return dict(T.blocks)


def bus(colour):
    """Eleven long; one can sit in it. Its nose to the south."""
    fresh()
    T.box(C - 1, 1, 28, C + 1, 4, 38, colour)
    T.box(C, 2, 29, C, 3, 37, "air")
    T.box(C - 1, 3, 29, C + 1, 3, 37, "glass_pane")
    T.box(C, 1, 28, C, 1, 38, DARK)
    T.box(C, 3, 38, C, 3, 38, "glass")
    T.box(C - 1, 3, 38, C + 1, 3, 38, "glass")
    T.box(C, 2, 29, C, 3, 37, "air")
    for side in (-1, 1):
        for z in (30, 35):
            T.set(C + side, 1, z, TYRE)
        for z in (30, 32, 34):
            T.set(C + side, 2, z, stairs("wood", "north"))
    for z in (36, 31):
        for y in (2, 3):
            T.set(C - 1, y, z, "air")
        T.set(C - 1, 1, z, DARK)
    T.set(C, 2, 37, stairs("wood", "north"))
    T.box(C - 1, 5, 29, C + 1, 5, 37, slab("smooth_quartz"))
    return {at: b for at, b in T.blocks.items() if b != "air"}


# ---- The car park
d.box(4, 0, 147, 45, 0, 194, "road")
d.walls(3, 0, 146, 46, 0, 195, "paving")
d.box(44, 0, 166, 52, 0, 172, "road")
for z in (152, 159, 171, 178, 190):
    pass
COLOURS = ("red_terracotta", "white_concrete", "blue_terracotta", "light_gray_concrete", "black_concrete", "green_terracotta", "yellow_terracotta", "cyan_terracotta", "brown_terracotta", "orange_terracotta")
for row, (z, turn) in enumerate(((148, 0), (160, 2), (166, 0), (178, 2), (184, 0))):
    for i in range(9):
        x = 5 + i * 4
        d.box(x + 3, 0, z, x + 3, 0, z + 4, WHITE) if i < 8 else None
        if (i * 7 + row * 5) % 11 in (0, 3, 4, 7, 9) and not (row == 3 and i > 6):
            park(car(COLOURS[(i * 3 + row * 7) % 10]), x, 1, z, turn)
for x in range(8, 42, 8):                                                          # Trees between the rows
    d.box(x - 1, 0, 165, x + 1, 0, 165, "grass")
    d.box(x - 1, 0, 183, x + 1, 0, 183, "grass")
for x in (12, 28, 40):
    d.set(x, 0, 165, "grass")
    tree(x, 165, 5, 2.6, 2)
    d.set(x, 0, 183, "grass")
    tree(x, 183, 4, 2.4, 2)
for z in (168, 170):                                                                # The barrier; somebody drove through it
    d.set(47, 1, 167 if z == 168 else 171, "trim_wall")
d.set(47, 2, 171, "red_concrete")
d.box(47, 1, 174, 49, 3, 176, "wall") if False else None
d.box(46, 1, 168, 46, 1, 169, "red_terracotta") if False else None
d.set(48, 1, 169, "end_rod[facing=west]") if False else None
for z in (150, 158, 176, 188):
    lamppost(44, z)

# ---- The garden on the way in: a biplane that climbs for ever
d.box(62, 0, 153, 138, 0, 194, lambda x, y, z: "grass" if d.get(x, 0, z) not in ("road", "paving", WHITE) else None)
d.box(97, 0, 149, 103, 0, 199, "paving")
for x in range(MID - 15, MID + 16):                                                     # On the axis nothing but still water, so that the bird can see itself
    for z in range(158, 191):
        r = math.hypot(x - MID, z - 174)
        if r <= 14.5:
            d.set(x, 0, z, "paving" if r > 9.4 else "trim" if r > 8.4 else "water")
            if r <= 8.4:
                d.set(x, -1, z, "blue_terracotta" if r > 4 else "light_blue_terracotta")
        if 8.4 < r <= 9.4:
            d.set(x, 1, z, slab("trim"))
        elif 12.6 < r <= 13.6 and abs(x - MID) > 4 and abs(z - 174) > 3:
            d.set(x, 1, z, LEAF)
BX, BZ = 76, 176
for x in range(BX - 8, BX + 9):
    for z in range(BZ - 9, BZ + 8):
        r = math.hypot(x - BX, z - BZ + 1)
        if r <= 6.5:
            d.set(x, 0, z, "paving_2" if r > 4 else "foundation")
stroke([(BX + 6, 175), (87, 174)], 3, "paving")
for y in range(1, 24):                                                                 # A blade of stone that lifts it
    for z in range(166, 192):
        a = BZ - 2 + (y - 7) * 0.3
        if abs(z - a) <= max(0.8, 3 - y * 0.16) and (z - BZ + 7) * 0.5 + 12 >= y:
            d.set(BX, y, z, "trim")
            if y < 5:
                d.set(BX - 1, y, z, "trim")
                d.set(BX + 1, y, z, "trim")


def biplane(cx, cy, cz):
    """Nose to the south and well up: it gains a block for every two."""
    for i in range(-7, 8):
        z, y = cz + i, cy + math.floor((i + 7) * 0.5)
        d.set(cx, y, z, "red_terracotta")
        if -4 < i < 7:
            d.set(cx, y + 1, z, "red_terracotta" if i not in (-1, -2) else None)
        if 0 < i < 7:
            for s in (-1, 1):
                d.set(cx + s, y, z, "red_terracotta" if i < 5 else "black_concrete")
                d.set(cx + s, y + 1, z, "red_terracotta" if i < 5 else "black_concrete")
        for low in (0, 3):
            if 0 <= i - (1 if low else 0) < 4:
                for s in range(-9, 10):
                    if abs(s) > 1 or low:
                        d.set(cx + s, y + low, z, "white_terracotta" if abs(s) < 8 else "red_terracotta")
        if i == 2:
            for s in (-7, -4, 4, 7):
                d.box(cx + s, y + 1, z, cx + s, y + 3, z, "wood_fence")
            for s in (-1, 1):
                d.box(cx + s, y + 2, z, cx + s, y + 2, z, "wood_fence")
        if i <= -6:
            for s in range(-4, 5):
                d.set(cx + s, y + 1, z, "white_terracotta")
            d.box(cx, y + 1, z, cx, y + (4 if i == -7 else 3), z, "white_terracotta" if False else "red_terracotta")
    y = cy + 7
    d.set(cx, y, cz + 8, "yellow_terracotta")
    for s in (-3, -2, -1, 1, 2, 3):
        d.set(cx + s, y, cz + 8, "wood_beam[axis=x]")
    for s in (-2, 2):
        d.set(cx + s, cy + 3, cz + 3, POST)
        d.set(cx + s, cy + 2, cz + 3, TYRE)


biplane(BX, 12, BZ)
for side in (-1, 1):                                                                    # Beds like feathers, flags, trees
    for i in range(5):
        x0 = MID + side * (18 + i * 4)
        if side < 0:
            continue
        d.line(x0, 0, 158 + i, x0 + side * 9, 0, 186 - i * 3, "coarse_dirt")
        d.line(x0, 1, 158 + i, x0 + side * 9, 1, 186 - i * 3, LEAF)
        d.line(x0 + side, 1, 159 + i, x0 + side * 10, 1, 186 - i * 3, ("oxeye_daisy", "cornflower", "poppy", "allium", "azure_bluet")[i])
    for i, colour in enumerate(("red", "yellow", "light_blue", "white")):
        x = MID + side * (10 + i * 6)
        d.box(x, 1, 192, x, 9, 192, POST)
        d.set(x, 1, 192, "trim")
        d.set(x, 10, 192, "lightning_rod[facing=up]")
        d.box(x + 1, 8, 192, x + 3, 9, 192, colour + "_wool")
    for z in (156, 190):
        lamppost(MID + side * 5, z)
    for z1 in (166, 180):
        bench(MID + side * 11, z1, MID + side * 11, z1 + 2, "west" if side > 0 else "east")
for x, z in ((65, 188), (69, 190), (134, 190), (129, 187), (68, 158), (132, 158), (74, 155), (83, 156)):
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None:
        tree(x, z, R.choice((5, 6, 7)), 3.2, 2.5)

# ---- Buses and taxis
park(bus("light_blue_terracotta"), 48, 1, 150, 0) if False else None
d.box(41, 0, 146, 47, 0, 165, "paving")
park(bus("red_terracotta"), 48, 1, 176, 0)
d.box(147, 0, 176, 152, 0, 192, "paving")
for z in (172, 179, 186):
    park(car("yellow_concrete", True), 148, 1, z, 2)
d.box(62, 0, 170, 64, 0, 182, "paving")
d.box(153, 1, 176, 153, 3, 186, "glass_pane")
for z in (176, 181, 186):
    d.box(153, 1, z, 153, 3, z, "trim_wall")
d.box(151, 4, 175, 154, 4, 187, slab("roof"))
bench(152, 178, 152, 184, "west")

# ---- A compass that only the tower can read
KX, KZ = 176, 164
for x in range(KX - 22, KX + 20):
    for z in range(KZ - 20, KZ + 21):
        a, b = x - KX, z - KZ
        r = math.hypot(a, b)
        if r <= 18.5 and x <= 197:
            t = math.degrees(math.atan2(a, -b)) % 360
            block = "grass"
            if 17 < r:
                block = "paving"
            elif 14.6 < r <= 15.6:
                block = "blue_terracotta"
            elif r <= 14.6:
                eighth = (t + 22.5) % 45 - 22.5
                main = int(((t + 22.5) % 360) // 45) % 2 == 0
                reach = 14.6 if main else 9
                half = (1 - r / reach) * (9 if main else 8) if r < reach else -1
                wide = abs(math.sin(math.radians(eighth)) * r)
                along = math.cos(math.radians(eighth)) * r
                if along < reach and wide <= (reach - along) * 0.27:
                    block = ("red_terracotta" if t < 23 or t > 337 else "white_terracotta") if eighth < 0 else ("black_concrete" if main else "gray_concrete")
                else:
                    block = "paving_2" if r <= 5 else "grass"
            d.set(x, 0, z, block)
            if 15.6 < r <= 16.6 and int(t) % 45 > 9 and int(t) % 45 < 36:
                d.set(x, 1, z, LEAF)
d.box(KX, 1, KZ, KX, 2, KZ, "trim")                                                        # with a sundial for those on foot
d.set(KX, 3, KZ, "lightning_rod[facing=up]")
for a, b in SIDES.values():
    stroke([(KX + a * 14, KZ + b * 14), (KX + a * 18, KZ + b * 18)], 3, "paving")
stroke([(152, 164), (159, 164)], 3, "paving")
stroke([(176, 182), (176, 197)], 3, "paving")
for x, z in ((160, 150), (192, 148), (159, 178), (193, 180), (165, 188), (186, 190), (156, 154), (196, 164)):
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None:
        tree(x, z, R.choice((5, 6)), 3.0, 2.4)
for x1, z1, x2, z2, f in ((174, 183, 172, 183, "north"), (180, 183, 182, 183, "north"), (157, 160, 157, 162, "east")):
    bench(min(x1, x2), z1, max(x1, x2), z2, f)

# ---- Freight: a shed between tower and garden
d.box(170, 0, 129, 197, 0, 142, "paving_2")
d.box(172, 0, 130, 194, 0, 138, "smooth_stone")
d.walls(172, 1, 130, 194, 6, 138, "wall")
d.walls(172, 1, 130, 194, 1, 138, "foundation")
d.gable_roof(170, 128, 196, 140, 7, ridge="x")
for x in (172, 178, 183, 188, 194):
    for z in (130, 138):
        d.box(x, 1, z, x, 6, z, "accent")
for i, x in enumerate((174, 179, 184, 190)):
    d.clear(x, 1, 138, x + 2, 4, 138)
    if i in (0, 2):
        d.box(x, 1 if i == 0 else 3, 138, x + 2, 4, 138, "iron_block" if False else "cyan_terracotta")
for x in (175, 185, 191):
    d.box(x, 3, 130, x + 1, 4, 130, "glass_pane")
for x, z, h in ((174, 132, 3), (175, 132, 2), (174, 133, 2), (180, 133, 2), (181, 133, 1), (180, 134, 1), (186, 132, 3), (187, 132, 3), (186, 133, 2), (192, 132, 2), (192, 134, 1)):
    d.box(x, 1, z, x, h, z, "wood" if (x + z) % 3 else "barrel[facing=up]")
d.box(189, 1, 135, 191, 2, 136, BARS)                                                         # A cage: what was in it had stripes
d.box(190, 1, 135, 190, 1, 136, "hay_block[axis=x]")
d.loot(193, 1, 131, "warehouse", "west")
d.loot(176, 1, 131, "shop", "south")
park(bowser(), 160, 1, 128, 3) if False else None

# ------------------------------------------------------------------------------------------------ Fences, grass and wind

fence_run(1, 1, 198, 1)
fence_run(1, 1, 1, 144)
fence_run(198, 1, 198, 127)
fence_run(1, 144, 40, 144)
fence_run(40, 126, 40, 144, skip=lambda x, z: 133 <= z <= 135)
fence_run(159, 126, 198, 126, skip=lambda x, z: 168 <= x <= 194 or d.get(x, 1, z) is not None or 161 <= x <= 163)
for tries in range(520):
    x, z = R.randrange(3, 197), R.choice((R.randrange(3, 9), R.randrange(32, 41), R.randrange(106, 142), R.randrange(145, 198)))
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None:
        for i in range(R.randrange(2, 7)):
            a, b = x + R.randrange(-2, 3), z + R.randrange(-1, 2)
            if d.get(a, 0, b) == "grass" and d.get(a, 1, b) is None:
                d.set(a, 1, b, "short_grass" if i else R.choice(("short_grass", "fern", "oxeye_daisy", "poppy")))
for x in (170, 172):                                                                           # The aerials that led them down in fog
    pass
for z in range(14, 27, 2):
    d.box(197, 1, z, 197, 3, z, "red_concrete" if z % 4 else "white_concrete")
d.box(150, 1, 5, 150, 9, 5, POST)
for i, b in enumerate(("orange_wool", "white_wool", "orange_wool")):
    d.set(151 + i, 9, 5, b)
d.save()
