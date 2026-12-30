"""A zoo where every house is its animal, around a hollow mountain.

  South    two elephants whose trunks meet over the gate; the station of the little railway; the keepers' yard
  Middle   merry-go-round and penguin pool; the lake with its bandstand and swans, and a glass tunnel under the water
  North    the mountain: waterfall, ocean hall with a whale, stairs to the summit, polar bears on its flank
  West     the savanna with a giraffe one can climb; the reptile house inside a coiled snake; the tortoise café
  East     the aviary, a birdcage thirty blocks high; the cat house with its broken cage; the butterfly house
  Around   the railway, along the wall and right through the mountain
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, family, log, opposite, slab, split, stairs

d = Design("zoo", "Zoo", entrance=64)
R = d.random
LAST = d.size - 1

LAMP = "redstone_lamp"
BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
BONE, BONE_X, BONE_Z = "bone_block[axis=y]", "bone_block[axis=x]", "bone_block[axis=z]"
IVORY = "smooth_quartz"
LEAF = "wood_leaves[persistent=true]"
CHAIN = "iron_chain[axis=y]"


# ------------------------------------------------------------------------------------------------ Tools

def put(x, y, z, block):
    x, y, z = math.floor(x + 0.5), math.floor(y + 0.5), math.floor(z + 0.5)
    if 0 <= x <= LAST and 0 <= z <= LAST:
        d.set(x, y, z, block)


def wave(x, z, scale=9.0, seed=0.0):
    """Smooth, from -1 to 1, the same on every run."""
    a = math.sin(x / scale + seed * 1.7) * math.cos(z / scale * 1.13 - seed)
    b = math.sin((x + z) / scale * 0.61 + seed * 2.3) * math.sin((x - z) / scale * 0.83 + seed * 0.7)
    return (a + b) / 1.6


def ellipsoid(cx, cy, cz, rx, ry, rz, block, hollow=0.0, only=None):
    """`hollow` is the share of the radius that stays empty (it is cleared)."""
    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
        for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
            for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
                t = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                if t <= 1 and (only is None or only(x, y, z)):
                    if hollow and ((x - cx) / (rx - hollow)) ** 2 + ((y - cy) / (ry - hollow)) ** 2 + ((z - cz) / (rz - hollow)) ** 2 <= 1:
                        d.blocks.pop((x, y, z), None)
                    else:
                        put(x, y, z, block)


def spline(points, step=0.25):
    """Points along a smooth curve through the given ones, about `step` apart."""
    result = []
    n = len(points)
    for i in range(n - 1):
        p = [points[max(0, i - 1)], points[i], points[i + 1], points[min(n - 1, i + 2)]]
        length = math.dist(p[1], p[2])
        count = max(1, int(length / step))
        for k in range(count):
            t = k / count
            result.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)
                                for a, b, c, e in zip(*p)))
    result.append(tuple(map(float, points[-1])))
    return result


def tube(points, radius, block, hollow=0.0):
    """A thick curve. `radius` may be a function of the share of the way along it."""
    path = spline(points, 0.5)
    for i, p in enumerate(path):
        r = radius(i / len(path)) if callable(radius) else radius
        for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1):
            for y in range(math.floor(p[1] - r), math.ceil(p[1] + r) + 1):
                for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1):
                    if math.dist((x, y, z), p) <= r:
                        put(x, y, z, block)


def stroke(points, width, block, edge=None, keep=()):
    """A path along a smooth curve on the ground."""
    path = spline(points, 0.5)
    half = width / 2
    cells = {}
    for px, pz in path:
        for x in range(math.floor(px - half - 2), math.ceil(px + half + 2) + 1):
            for z in range(math.floor(pz - half - 2), math.ceil(pz + half + 2) + 1):
                far = math.hypot(x - px, z - pz)
                if far < cells.get((x, z), 99):
                    cells[x, z] = far
    for (x, z), far in cells.items():
        if d.get(x, 0, z) in keep:
            continue
        if far <= half:
            put(x, 0, z, block)
        elif edge and far <= half + 1 and d.get(x, 0, z) == "grass":
            put(x, 0, z, edge)


def helix(cx, cz, inner, outer, y0, y1, pitch, start=0.0, turn=1, material="trim", landing=None, top_floor=True):
    """A winding stair of half steps, standing on layer y0 and ending level with a floor on layer y1. `start` is the angle of the
    first step in degrees, `turn` 1 or -1. The floor at the top is drawn where there is room under it."""
    total = (y1 - y0) / pitch * 360
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            r = math.hypot(x - cx, z - cz)
            if not inner < r <= outer:
                continue
            angle = (turn * (math.degrees(math.atan2(z - cz, x - cx)) - start)) % 360
            last = None
            while angle < total + 1e-6:
                h = y0 + pitch * angle / 360 + 0.5
                h = min(math.floor(h * 2 + 0.5) / 2, y1)
                y = math.ceil(h)
                for up in range(1, 4):
                    d.blocks.pop((x, y + up, z), None)
                put(x, y, z, slab(material, top=h == y))
                last = h
                angle += 360
            if top_floor and landing and (last is None or y1 - last >= 3.5):
                put(x, y1, z, landing)


def tree(x, z, height=5, wide=2.6, tall=2.2, y=1):
    """A round tree, but only where there is grass and nothing in the way."""
    if d.get(x, y - 1, z) not in ("grass", "moss_block", "podzol", "coarse_dirt") or any(d.get(x, y + i, z) for i in range(height)):
        return
    lobes = [(0, 0, 0, 1.0)] + [(math.cos(a) * wide * 0.55, R.uniform(-0.8, 0.3), math.sin(a) * wide * 0.55, 0.62) for a in (R.random() * 6, R.random() * 6)]
    for ox, oy, oz, share in lobes:
        rx, ry = wide * share + 0.3, tall * share + 0.3
        for lx in range(-5, 6):
            for lz in range(-5, 6):
                for ly in range(-4, 5):
                    if ((lx - ox) / rx) ** 2 + ((ly - oy) / ry) ** 2 + ((lz - oz) / rx) ** 2 <= 1:
                        at = (x + lx, y + height + ly, z + lz)
                        if at not in d.blocks and 0 <= at[0] <= LAST and 0 <= at[2] <= LAST:
                            d.blocks[at] = LEAF
    for up in range(height + 1):
        d.set(x, y + up, z, "wood_log[axis=y]")


def acacia(x, z, height=6, lean=(1, 0), wide=4):
    """A flat-topped tree of the savanna."""
    for up in range(height + 1):
        k = 0 if up < height * 0.5 else min(2, up - int(height * 0.5))
        d.set(x + lean[0] * k, 1 + up, z + lean[1] * k, "acacia_log[axis=y]")
    cx, cz = x + lean[0] * 2, z + lean[1] * 2
    for ly, r in ((0, wide + 0.3), (1, wide - 1.6)):
        for lx in range(-wide - 1, wide + 2):
            for lz in range(-wide - 1, wide + 2):
                if math.hypot(lx, lz) <= r and d.get(cx + lx, 1 + height + ly, cz + lz) is None:
                    put(cx + lx, 1 + height + ly, cz + lz, "acacia_leaves[persistent=true]")


def bench(x1, z1, x2, z2, facing, y=1):
    d.box(x1, y, z1, x2, y, z2, stairs("wood", opposite(facing)))


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def lamppost(x, z, height=4):
    d.set(x, 1, z, "trim_wall")
    d.box(x, 2, z, x, height, z, POST)
    d.set(x, height + 1, z, LAMP)
    d.set(x, height + 2, z, slab("trim"))


def rubbish(x, z):
    d.set(x, 1, z, "composter[level=3]")


def rail_around(cells, y, block="wood_fence", inside=lambda x, z: False, skip=()):
    """Fences along the open edges of a deck."""
    for x, z in cells:
        for dx, dz in SIDES.values():
            if (x + dx, z + dz) not in cells and not inside(x + dx, z + dz) and (x, z) not in skip and d.get(x, y, z) is None:
                d.set(x, y, z, block)


def deck(points, width, block=None, posts=6, post="wood_log[axis=y]"):
    """A raised walkway along points (x, y, z), y being the layer walked on, which may slope gently. Fences on both sides."""
    path = spline(points, 0.5)
    half = width / 2
    best = {}
    for i, (px, py, pz) in enumerate(path):
        for x in range(math.floor(px - half - 1), math.ceil(px + half + 1) + 1):
            for z in range(math.floor(pz - half - 1), math.ceil(pz + half + 1) + 1):
                far = math.hypot(x - px, z - pz)
                if far <= half + 0.95 and far < best.get((x, z), (99,))[0]:
                    best[x, z] = (far, math.floor(py * 2 + 0.5) / 2, i)
    for (x, z), (far, h, i) in best.items():
        if far > half and (i < 3 or i > len(path) - 4):
            continue
        for up in range(1, 4):
            d.blocks.pop((x, math.ceil(h) + up, z), None)
        put(x, math.ceil(h), z, block or slab("wood", top=h == math.ceil(h)))
        if far > half and 3 < i < len(path) - 5:
            put(x, math.ceil(h) + 1, z, "wood_fence")
    if posts:
        run = 0
        for i in range(8, len(path) - 8):
            run += math.dist(path[i], path[i - 1])
            if run >= posts:
                run = 0
                px, py, pz = path[i]
                x, z, y = round(px), round(pz), math.ceil(py) - 1
                while y > 0 and d.get(x, y, z) is None:
                    d.set(x, y, z, post)
                    y -= 1
    return best


# ------------------------------------------------------------------------------------------------ The plan

LAKE = (65, 69, 19, 15.5)
TUNNEL = 64
SNAKE = (24, 66)
CAGE = (105, 25)


def in_lake(x, z, grow=0.0):
    cx, cz, rx, rz = LAKE
    angle = math.atan2(z - cz, x - cx)
    wobble = 1 + 0.06 * math.sin(3 * angle + 1) + 0.04 * math.sin(5 * angle)
    if math.hypot((x - cx) / (rx + grow), (z - cz) / (rz + grow)) <= wobble:
        return True
    return abs(x - 64) <= 8 + grow - max(0, 50 - z) * 0.4 and 45 - grow <= z <= 62


d.box(0, 0, 0, LAST, 0, LAST, "grass")
d.walls(0, 0, 0, LAST, 0, LAST, "paving")
d.walls(1, 0, 1, LAST - 1, 0, LAST - 1, "paving")

# The forecourt, in rings around the middle of the gate
for x in range(2, 126):
    for z in range(114, 128):
        r = math.hypot(x - 64, z - 114)
        if r < 36 or z > 124:
            d.set(x, 0, z, "paving_2" if int(r) % 6 == 0 and z <= 124 else "paving")

# Paths
MAIN, SIDE = "paving", "paving_2"
for x in range(40, 89):                                             # The plaza
    for z in range(85, 116):
        r = math.hypot((x - 64) / 1.55, z - 96)
        if r < 14.5 or abs(x - 64) < 7 and z > 96:
            d.set(x, 0, z, "cobbles" if int(r) in (13,) else "paving_2" if int(r) == 9 else MAIN)
WEST_WALK = [(50, 88), (44, 80), (42.5, 69), (43, 58), (41, 48), (39, 36), (39, 20), (39, 10), (46, 8)]
EAST_WALK = [(78, 88), (86, 81), (88.5, 71), (88.5, 60), (91.5, 50), (91.5, 44), (89, 36), (88, 25), (89, 14), (92, 8)]
stroke(WEST_WALK, 5, MAIN, "cobbles")
stroke(EAST_WALK, 5, MAIN, "cobbles")
stroke([(43, 82), (34, 85), (22, 83), (9.5, 78), (8, 66), (9, 53), (20, 49), (32, 49), (41, 50)], 3.4, SIDE, "cobbles")
stroke([(41, 96), (32, 99), (22, 99.4), (11, 98.4), (8.5, 88), (9.5, 78)], 3, SIDE, "cobbles")
stroke([(86, 96), (95, 98.6), (106, 98.7), (115, 98.4), (118.6, 92), (119, 80), (116, 77), (104, 77), (95, 76.4), (89, 75)], 3, SIDE, "cobbles")
stroke([(119, 78), (119.5, 73), (119, 71)], 1.5, "coarse_dirt")
stroke([(92, 43), (105, 43.4), (118, 44)], 3, SIDE, "cobbles")
stroke([(90, 57), (82, 56), (75, 53), (72, 47)], 3, SIDE, "cobbles")
stroke([(41, 54), (49, 51), (55, 47)], 3, SIDE, "cobbles")

# ------------------------------------------------------------------------------------------------ The mountain

SUMMIT = 41
SHAFT = (54, 27)
SPRING = 25


def profile(t, table):
    for (a, ha), (b, hb) in zip(table, table[1:]):
        if t <= b:
            return ha + (hb - ha) * (t - a) / (b - a)
    return 0


CRAG = ((0, SUMMIT), (0.36, SUMMIT), (0.42, 34), (0.55, 31.5), (0.6, 24), (0.72, 21.5), (0.78, 13), (0.88, 10), (0.94, 3), (1, 0))
HILL = ((0, 1), (0.3, 1), (0.55, 0.72), (0.8, 0.36), (1, 0))


def rock(x, z):
    """The height of the mountain here."""
    def lump(cx, cz, rx, rz, high, table, rough):
        a = math.atan2(z - cz, x - cx)
        r = 1 + rough * (math.sin(5 * a + high) + 0.6 * math.sin(9 * a + cx))
        h = profile(math.hypot((x - cx) / rx, (z - cz) / rz) / r, table)
        return h if table is CRAG else h * high
    h = max(lump(54, 27, 16, 16, 0, CRAG, 0.05), lump(80, 15, 11, 12, 28, HILL, 0.06), lump(48, 42, 8.5, 7, 13, HILL, 0.07),
            lump(65, 9, 21, 8, 13, HILL, 0.05), lump(66, 16, 17, 10, 19, HILL, 0.05), lump(80, 31, 9, 10, 19, HILL, 0.05))
    if 70 <= x <= 79 and 30 <= z <= 44:                              # A shoulder that closes the hall towards the bears
        h = max(h, 15 - max(0, z - 41) * 2 - max(0, x - 77) * 2)
    if ((x - 64) / 11.5) ** 2 + ((z - 36) / 9.7) ** 2 <= 1 + 0.09 * math.sin(x * 1.1):
        h = max(h, SPRING - 1.5 * max(0, abs(x - 64) - 8))
    if 53 <= x <= 79 and 9 <= z <= 23:                               # The roof of the great tank
        h = max(h, 12 + 2 * wave(x, z, 4))
    if h <= 0.4:
        return 0
    if h < SUMMIT - 1 and not (h >= SPRING - 0.1 and z > 26 and x > 57):
        h += 1.3 * wave(x, z, 3.1, 2)
        band = h % 5 / 5
        h = h - h % 5 + 5 * min(1, band * 1.7) if z > 10 or h > 5 else h
    return max(0, round(h))


HIGH = {(x, z): rock(x, z) for x in range(34, 95) for z in range(2, 54)}
for (x, z), h in HIGH.items():
    if h:
        d.box(x, 0, z, x, h, z, "cobbles")
        for y in range(1, h + 1):                                   # Two seams of dressed stone, tilted, like strata
            if (y + round(wave(x, z, 14, 1) * 3 + x * 0.12)) % 13 in (0, 1):
                d.set(x, y, z, "foundation")


def hollow(x, z, floor, ceiling, cover=2):
    """Opens a cave here, but never through the roof of the mountain."""
    top = min(round(ceiling), HIGH.get((x, z), 0) - cover)
    if top >= floor + 3:
        d.clear(x, floor + 1, z, x, top, z)
    return top


# Turf on the ledges
for (x, z), h in HIGH.items():
    if h and 2 < h < SUMMIT - 1:
        flat = sum(HIGH.get((x + a, z + b), 0) == h for a, b in SIDES.values())
        if flat >= 3 and wave(x, z, 5, 4) > -0.25:
            d.set(x, h, z, "grass" if h < 30 else "cobbles")

# ---- The ocean hall
for x in range(48, 82):
    for z in range(22, 45):
        r = math.hypot((x - 66) / 15.5, (z - 33) / 10.5)
        if math.hypot(x - SHAFT[0], z - SHAFT[1]) <= 5.2:
            continue
        if r < 1:
            hollow(x, z, 0, 6 + 12 * math.sqrt(1 - r * r) + wave(x, z, 2.5, 5))
            d.set(x, 0, z, "polished_deepslate" if (x + z) % 7 else "dark_prismarine")
        elif 57 <= x <= 76 and z < 28:
            hollow(x, z, 0, 9)
            d.set(x, 0, z, "polished_deepslate")

# The way in behind the waterfall, and the ledge along the foot of the cliff
for x in range(54, 75):
    for z in range(41, 47):
        if d.get(x, 1, z) and (z >= 44 or 59 <= x <= 69):
            d.clear(x, 1, z, x, 4 + (59 <= x <= 69) + (62 <= x <= 66), z)
            d.set(x, 0, z, "cobbles")
for x in (59, 69):
    for z in (42, 43):
        d.box(x, 1, z, x, 5, z, "trim" if z == 43 else "cobbles")

# The great tank behind its window
TANK = (55, 11, 77, 21)
d.box(54, 0, 10, 78, 10, 22, "dark_prismarine")
d.box(*(TANK[0], 1, TANK[1]), *(TANK[2], 9, TANK[3]), "water")
d.box(55, 0, 11, 77, 0, 21, lambda x, y, z: "sand" if wave(x, z, 4) > -0.3 else "gravel")
for x in range(57, 77):
    for y in range(1, 9):
        d.set(x, y, 22, "trim" if (x - 57) % 5 == 4 and False else "glass")
for x in (57, 62, 67, 71, 76):
    d.box(x, 1, 22, x, 8, 22, "dark_prismarine")
    d.box(x, 1, 23, x, 9, 23, "trim_wall" if x not in (57, 76) else "trim")
d.box(57, 9, 23, 76, 9, 23, "trim")
# Coral gardens, and a wreck
for i, (x, z) in enumerate([(57, 13), (59, 20), (63, 12), (65, 20), (70, 13), (72, 20), (75, 12), (76, 19), (56, 18), (68, 12)]):
    kind = ("tube", "brain", "bubble", "fire", "horn")[i % 5]
    high = (3, 1, 4, 2, 3, 2, 5, 3, 2, 1)[i]
    for up in range(high):
        d.set(x, 1 + up, z, f"dead_{kind}_coral_block" if i % 3 == 2 else f"{kind}_coral_block")
    d.set(x + (1 if i % 2 else -1), 1, z, f"{('horn', 'fire', 'tube', 'brain', 'bubble')[i % 5]}_coral_block") if 56 < x < 76 else None
    if high > 2:
        d.set(x + 1, high, z, f"{kind}_coral_block") if x < 76 else None

# The glass tunnel through the tank: from the hall's east side, west under the sharks, and out to the savanna
d.box(54, 0, 15, 78, 0, 19, "smooth_basalt")
d.box(54, 1, 15, 78, 4, 19, "glass")
for x in (54, 60, 66, 72, 78):
    d.box(x, 1, 15, x, 4, 19, "dark_prismarine")
    d.box(x, 1, 16, x, 3, 18, "air")
d.clear(54, 1, 16, 78, 3, 18)
for x in range(37, 54):
    for z in (16, 17, 18):
        if d.get(x, 1, z):
            d.clear(x, 1, z, x, 3, z)
            d.set(x, 0, z, "smooth_basalt")
for z in range(16, 33):                                             # The passage from the hall
    for x in (79, 80, 81):
        if HIGH.get((x, z), 0) >= 5 or z < 30:
            d.clear(x, 1, z, x, 3, z)
            d.set(x, 0, z, "smooth_basalt")
            for a in (78, 82):
                if d.get(a, 1, z) is None:
                    d.box(a, 1, z, a, 4, z, "cobbles")
            if d.get(x, 4, z) is None:
                d.set(x, 4, z, "cobbles")
for x in range(74, 80):
    for z in (30, 31, 32):
        d.clear(x, 1, z, x, 3, z)
        d.set(x, 0, z, "smooth_basalt")
        if d.get(x, 4, z) is None:
            d.set(x, 4, z, "cobbles")
d.clear(78, 1, 16, 78, 3, 18)

# ---- A whale over the visitors' heads
WZ, WY = 32, 12
for x in range(59, 79):                                             # Backbone, sinking towards the tail in the west
    y = WY - max(0, 66 - x) ** 1.35 * 0.22
    put(x, y, WZ, BONE_X)
    if x % 2 and x > 60:
        put(x, y + 1, WZ, slab("smooth_quartz"))
for i, x in enumerate(range(65, 73, 2)):
    for side in (-1, 1):
        for a, up in (((1, 0), (2, 0), (3, -1), (3, -2), (3, -3), (2, -4)), ((1, 0), (2, 0), (3, -1), (4, -2), (4, -3), (3, -4), (2, -5)))[i in (1, 2)]:
            put(x, WY + up, WZ + side * a, "quartz_pillar[axis=y]" if up else "quartz_pillar[axis=z]")
for side in (-1, 1):                                                # Skull and jaws
    tube([(74, WY, WZ + side), (76, WY - 1, WZ + side * 2), (80, WY - 3, WZ)], 0.8, BONE_X)
    tube([(74, WY - 3, WZ + side * 2), (77, WY - 4, WZ + side * 2), (81, WY - 5, WZ)], 0.6, BONE_X)
    d.set(75, WY - 2, WZ + side * 2, BONE)
    tube([(72, WY - 3, WZ + side * 4), (70, WY - 5, WZ + side * 5), (68, WY - 5, WZ + side * 6)], 0.6, BONE_X)
    tube([(59, WY - 3, WZ), (57.6, WY - 3, WZ + side * 1.5), (57, WY - 3, WZ + side * 3)], 0.55, BONE_Z)
for x in (62, 68, 74):                                              # Hung from the rock
    y = WY + 1
    while y < 24 and (d.get(x, y, WZ) or "") not in ("cobbles", "foundation"):
        d.set(x, y, WZ, CHAIN)
        y += 1

# ---- The stair in the rock
sx, sz = SHAFT
top = SUMMIT
for x in range(sx - 5, sx + 6):
    for z in range(sz - 5, sz + 6):
        r = math.hypot(x - sx, z - sz)
        if r <= 5.2:
            if r > 4.1:
                d.box(x, 0, z, x, 13, z, "wall")
                for y in (4, 8, 12):
                    d.set(x, y, z, "trim")
            else:
                d.clear(x, 1, z, x, top, z)
                d.set(x, 0, z, "trim")
        if r <= 0.8:
            d.box(x, 1, z, x, top + 1, z, "trim")
helix(sx, sz, 0.8, 4.1, 0, top, 8, start=20, landing="trim")
d.clear(sx + 4, 1, sz, sx + 5, 3, sz + 1)                            # From the hall
for x in range(sx + 4, 64):
    for z in (sz, sz + 1):
        d.clear(x, 1, z, x, 3, z)

# ---- Its top: a belvedere, open all round
for x in range(sx - 7, sx + 8):
    for z in range(sz - 7, sz + 8):
        r = math.hypot(x - sx, z - sz)
        if 4.1 < r <= 6.3:
            d.clear(x, top + 1, z, x, top + 4, z)
            d.set(x, top, z, "trim")
            if d.get(x, top - 1, z) is None:
                d.set(x, top - 1, z, stairs("trim", "east" if x < sx - abs(z - sz) else "west" if x > sx + abs(z - sz) else "south" if z < sz else "north", top=True))
        if 5.4 < r <= 6.3:
            d.set(x, top + 1, z, "trim_wall")
for i in range(8):
    a = math.radians(22.5 + 45 * i)
    x, z = round(sx + 5.6 * math.cos(a)), round(sz + 5.6 * math.sin(a))
    d.box(x, top + 1, z, x, top + 5, z, "trim")
for x in range(sx - 7, sx + 8):
    for z in range(sz - 7, sz + 8):
        r = math.hypot(x - sx, z - sz)
        if 4.4 < r <= 6.6:
            d.set(x, top + 6, z, "trim")
d.dome(sx, top + 7, sz, 5, "roof", height=5)
d.box(sx, top + 13, sz, sx, top + 14, sz, "trim_wall")
d.set(sx, top + 15, sz, "lightning_rod[facing=up]")
d.set(sx, top + 1, sz, "trim")
for up in (2, 3, 4):
    d.blocks.pop((sx, top + up, sz), None)
for a, face in ((90, "south"), (0, "east"), (180, "west")):          # Telescopes on the balustrade
    x, z = round(sx + 5 * math.cos(math.radians(a))), round(sz + 5 * math.sin(math.radians(a)))
    d.set(x, top + 1, z, "trim_wall")
    d.set(x, top + 2, z, f"lightning_rod[facing={face}]")

# Windows and ways out of the stair, on to the ledges
def way_out(angle, y, length=9, half=0.8, floor="cobbles"):
    """A passage from the stair at this angle and layer, out through the rock."""
    a = math.radians(angle)
    for i in range(6, length * 2):
        px, pz = sx + math.cos(a) * i / 2, sz + math.sin(a) * i / 2
        for x in range(math.floor(px - half), math.ceil(px + half) + 1):
            for z in range(math.floor(pz - half), math.ceil(pz + half) + 1):
                if math.hypot(x - px, z - pz) <= half and math.hypot(x - sx, z - sz) > 4.1:
                    d.clear(x, y + 1, z, x, y + 3, z)
                    if d.get(x, y, z) is None:
                        d.set(x, y, z, floor)


# The stair stands at layer y at the angle 20 + 45 y
way_out(20 + 45 * 25 - 1080, 25, 11, 1.2)                             # 65 degrees, to the head of the waterfall
way_out(20 + 45 * 32 - 1440, 32, 7)
way_out(20 + 45 * 22 - 720, 22, 9)
for y, dy in ((13, 0), (17, 0), (28, 0), (36, 0), (5, 0)):
    a = math.radians(20 + 45 * y)
    for i in range(9, 34):
        x, z = round(sx + math.cos(a) * i / 2), round(sz + math.sin(a) * i / 2)
        d.clear(x, y + 2, z, x, y + 3, z)

# ------------------------------------------------------------------------------------------------ Water

def island(x, z):
    return math.hypot(x - 55, z - 70) <= 5.4


LAKE_CELLS = {(x, z) for x in range(40, 90) for z in range(44, 90) if in_lake(x, z) and not HIGH.get((x, z)) and not (z <= 45)}
for x, z in LAKE_CELLS:
    if island(x, z):
        continue
    deep = 1 + sum(in_lake(x, z, -g) and not math.hypot(x - 55, z - 70) <= 5.4 + g for g in (1.3, 2.7, 4.4))
    if 57 <= x <= 71 and in_lake(x, z, -0.8):
        deep = 5 if 59 <= x <= 69 else 4
    d.set(x, -deep, z, "clay" if wave(x, z, 4) > 0.3 else "sand" if wave(x, z, 6, 3) > -0.4 else "gravel")
    for y in range(-deep + 1, 1):
        d.set(x, y, z, "water")
    if d.get(x, -deep, z) in ("sand", "gravel") and deep < 5:
        d.set(x, -deep - 1, z, "dirt")

# The tunnel under the lake, from the plaza to the back of the waterfall
for z in range(47, 87):
    d.box(62, -5, z, 66, -5, z, "smooth_basalt")
    if 48 <= z <= 85:
        d.box(62, -4, z, 66, -1, z, "glass")
        if z % 6 == 0:
            d.box(62, -4, z, 66, -1, z, "dark_prismarine")
        d.dig(63, -4, z, 65, -2, z)
for a, b in ((86, 91), (42, 47)):                                   # The stairs at its ends, between tiled walls
    d.box(62, -5, a, 66, 0, b, "dark_prismarine")
for i in range(5):
    for x in (63, 64, 65):
        for z, face in ((86 + i, "south"), (47 - i, "north")):
            for y in range(-4 + i, 1):
                d.dig(x, y, z, x, y, z)
            d.set(x, -4 + i, z, stairs("trim", face))
            d.set(x, -5 + i, z, "trim")
d.box(63, 0, 91, 65, 0, 91, "trim")
d.box(63, 0, 42, 65, 0, 42, "trim")
d.box(62, 0, 47, 66, 0, 47, "glass")
d.box(62, 1, 46, 66, 1, 46, "glass")
for z in (43, 44, 45):
    for x in (62, 66):
        d.set(x, 1, z, "trim_wall")
# Golden carp of glazed stone swim beside it
for cx, cy, cz, turn in ((60, -2, 60, 1), (68, -3, 64, -1), (60, -3, 78, -1), (68, -2, 76, 1), (69, -2, 55, 1)):
    for i, (w, h) in enumerate(((0, 0), (1, 1), (1, 1), (0, 1), (0, 0), (0, 1))):
        z = cz + (i - 2) * turn
        for y in range(h + 1):
            put(cx, cy + y, z, "orange_concrete" if (i + y) % 3 else "white_concrete")
        if w:
            put(cx + (1 if cx > 64 else -1), cy, z, "orange_concrete")

# ---- The waterfall and its spring
for x in range(56, 73):
    for z in range(29, 47):
        r = math.hypot((x - 64) / 4.2, (z - 36) / 3.6)
        if r < 1 or abs(x - 64) <= 2 and 36 < z <= 46:
            d.clear(x, SPRING + 1, z, x, SPRING + 3, z)
            d.box(x, SPRING - 1, z, x, SPRING - 1, z, "cobbles")
            d.set(x, SPRING, z, "water")
for x in range(61, 68):
    d.box(x, SPRING - 2, 46, x, SPRING - 1, 46, "cobbles")
    for z in (46, 47):
        if abs(x - 64) == 3:
            d.set(x, SPRING, z if z == 46 else 46, "cobbles")
d.box(62, 1, 47, 66, SPRING, 47, "water")
d.set(61, SPRING + 1, 45, "cobbles")
d.set(67, SPRING + 1, 44, "cobbles_slab[type=bottom]")
for x in range(52, 78):                                             # Moss and creepers where the spray reaches
    for y in range(1, SPRING):
        for z in range(42, 47):
            if d.get(x, y, z) in ("cobbles", "foundation") and d.get(x, y, z + 1) is None:
                near = abs(x - 64) + 4 * wave(x, y, 3, 2)
                if near < 6:
                    d.set(x, y, z, "moss_block")
                elif wave(x, y, 2.3, 7) > 0.45 and z < 47:
                    d.set(x, y, z + 1, LEAF)

# ---- The bandstand on its island
for x in range(49, 62):
    for z in range(64, 77):
        r = math.hypot(x - 55, z - 70)
        if r <= 5.4:
            d.box(x, -3, z, x, 0, z, "foundation" if r > 4.6 else "grass")
        if r <= 3.7:
            d.set(x, 1, z, "wood")
        if r <= 4.6 and r > 3.7:
            d.set(x, 1, z, slab("trim"))
for i in range(8):
    a = math.radians(22.5 + 45 * i)
    x, z = round(55 + 3.7 * math.cos(a)), round(70 + 3.7 * math.sin(a))
    d.box(x, 2, z, x, 5, z, "trim_wall")
    d.set(x, 1, z, "trim")
for x in range(50, 61):
    for z in range(65, 76):
        r = math.hypot(x - 55, z - 70)
        for level, (inner, outer) in enumerate(((3.3, 4.9), (2.3, 3.6), (1.2, 2.5), (0, 1.5))):
            if inner < r <= outer:
                side = ("west" if x > 55 else "east") if abs(x - 55) > abs(z - 70) else ("north" if z > 70 else "south")
                d.set(x, 6 + level, z, stairs("roof", side) if level < 3 else "roof")
d.set(55, 10, 70, "trim_wall")
d.set(55, 11, 70, "lightning_rod[facing=up]")
d.set(55, 9, 70, LAMP)
for x, z, face in ((53, 69, "south"), (55, 68, "south"), (57, 69, "south"), (54, 71, "north")):   # The players left their chairs
    seat(x, 2, z, face)
d.set(53, 2, 70, "lectern[facing=north]")
d.set(56, 2, 70, "note_block")
d.set(56, 2, 71, "jukebox")
d.box(45, 0, 69, 50, 0, 71, "cobbles")
for x, h in ((45, .5), (46, 1), (47, 1.5), (48, 1.5), (49, 1), (50, 1)):       # A bridge with a back like a cat
    for z in (69, 70, 71):
        d.set(x, math.ceil(h), z, slab("trim", top=h == math.ceil(h)))
        if h > 1:
            d.set(x, 1, z, "trim" if z != 70 else "trim")
    for z in (68, 72):
        d.set(x, 0, z, "cobbles")
        d.set(x, 1, z, "trim")
        d.set(x, 2, z, "trim_wall")
        if h > 1:
            d.set(x, 2, z, "trim")
            d.set(x, 3, z, "trim_wall")


def swan(x, z, facing, y=1):
    """A swan to pedal, three wide, five long, its breast at x, z."""
    dx, dz = SIDES[facing]
    sx, sz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    side = ORDER[(ORDER.index(facing) + 1) % 4]
    def at(a, b, up, block):
        d.set(x - dx * a + sx * b, y + up, z - dz * a + sz * b, block)
    for a in range(1, 5):
        at(a, 0, 0, slab("smooth_quartz"))
        for b in (-1, 1):
            at(a, b, 0, stairs("smooth_quartz", opposite(side) if b > 0 else side, top=True) if a < 4 else stairs("smooth_quartz", facing, top=True))
    for b in (-1, 1):
        at(3, b, 1, stairs("smooth_quartz", facing))
        at(2, b, 1, slab("smooth_quartz"))
    at(0, 0, 0, stairs("smooth_quartz", opposite(facing), top=True))
    at(1, 0, 1, "smooth_quartz")
    at(1, 0, 2, stairs("smooth_quartz", facing, top=True))
    at(0, 0, 2, "smooth_quartz")
    at(0, 0, 3, "smooth_quartz")
    at(-1, 0, 3, f"wood_trapdoor[facing={facing},half=bottom,open=false]")
    at(4, 0, 1, stairs("smooth_quartz", facing, top=True))
    at(3, 0, 1, stairs("red_nether_brick", opposite(facing))) if False else None
    at(3, 0, 0, stairs("wood", opposite(facing)))


swan(76, 63, "west")
swan(74, 74, "north")
swan(80, 67, "west")
swan(71, 81, "east", -1)                                            # This one went down
d.box(78, 1, 69, 86, 1, 70, slab("wood"))                            # The jetty
for x in (78, 82):
    for z in (69, 70):
        d.box(x, -2, z, x, 0, z, "wood_log[axis=y]")
d.set(78, 2, 69, "wood_fence")
d.set(78, 2, 70, "wood_fence")
d.set(86, 0, 71, MAIN)
d.box(85, 1, 65, 87, 3, 67, "wood")                                  # Where one paid for the swans
d.box(85, 2, 66, 87, 3, 66, "air")
d.clear(85, 1, 65, 87, 3, 67)
for x in (85, 88):
    for z in (64, 67):
        d.box(x, 1, z, x, 3, z, "wood_fence")
d.box(84, 4, 63, 89, 4, 68, slab("roof"))
d.box(85, 4, 64, 88, 4, 67, "roof")
d.box(85, 5, 65, 88, 5, 66, slab("roof"))
d.box(85, 1, 64, 88, 1, 64, stairs("wood", "north", top=True))
d.loot(86, 1, 65, "shop", "south")

# ------------------------------------------------------------------------------------------------ Polar bears

def ice(x, y, z):
    w = wave(x + y, z, 3.4, 9)
    return "packed_ice" if w > 0.42 else "calcite" if w > -0.1 else "snow_block"


for x in range(75, 90):
    for z in range(34, 45):
        h = 4 if z == 44 else round(4.6 + (43.5 - z) * 1.15 + 1.4 * wave(x, z, 2.6, 3))
        if x >= 88:
            h = min(h, 5 + (44 - z) // 2)
        old = HIGH.get((x, z), 0)
        if h > old:
            d.box(x, 1, z, x, h, z, ice if z > 35 and x < 89 else "cobbles")
            HIGH[x, z] = h
        elif z > 38:
            d.box(x, max(1, old - 3), z, x, old, z, ice)
d.box(74, 0, 45, 90, 0, 53, "foundation")
d.box(75, 1, 45, 89, 4, 52, "water")
d.box(75, 0, 45, 89, 0, 52, "light_blue_concrete")
d.box(74, 1, 44, 74, 5, 53, "foundation")
for a in range(75, 90):
    d.box(a, 1, 53, a, 4, 53, "glass")
for z in range(44, 54):
    d.box(90, 1, z, 90, 4, z, "glass" if z > 44 else "foundation")
for x, z in [(x, 53) for x in (74, 78, 82, 86, 90)] + [(90, z) for z in (44, 48.5, 53)]:
    d.box(x, 1, int(z), x, 5, int(z), "trim")
for x in range(74, 91):
    d.set(x, 5, 53, slab("trim"))
for z in range(44, 54):
    d.set(90, 5, z, slab("trim"))
for x, z in ((78, 48), (79, 48), (79, 49), (84, 47), (85, 47), (85, 46)):
    d.set(x, 4, z, "packed_ice")
    d.set(x, 3, z, "packed_ice") if x in (79, 85) else None
for x, h in ((86, 3), (87, 2), (88, 1)):
    d.box(x, 1, 45, x, h, 46, "packed_ice")
d.set(83, 5, 44, "red_concrete")                                    # A ball
# The den, and the keepers' stair to it
d.box(80, 5, 37, 88, 9, 41, lambda x, y, z: "cobbles" if d.get(x, y, z) is None else None)
d.box(84, 1, 36, 89, 8, 40, lambda x, y, z: "cobbles" if d.get(x, y, z) is None else None)
d.box(79, 4, 37, 86, 4, 43, "smooth_stone")
d.clear(79, 5, 38, 85, 7, 41)
d.clear(80, 5, 42, 82, 7, 44)
d.box(80, 5, 42, 82, 7, 42, BARS)
d.clear(81, 5, 42, 81, 6, 42)
for i, x in enumerate((89, 88, 87, 86)):
    d.clear(x, i + 1, 38, x, i + 4, 39)
    d.box(x, i + 1, 38, x, i + 1, 39, stairs("cobblestone", "west") if False else stairs("trim", "west"))
    d.box(x, 0, 38, x, i, 39, "cobbles")
d.clear(90, 1, 38, 90, 3, 39)
for z in range(37, 43):
    for y in (5, 6, 7):
        if d.get(78, y, z) is None:
            d.set(78, y, z, "glass")
d.box(79, 5, 38, 80, 5, 39, "hay_block[axis=x]")
d.set(84, 5, 41, "barrel[facing=up]")
d.set(85, 5, 41, "water_cauldron[level=3]")
for x, z in ((82, 38), (83, 40)):
    d.set(x, 5, z, "bone_block[axis=x]")

# ------------------------------------------------------------------------------------------------ The rope bridge and the nest

deck([(71, 25, 32), (74, 24, 27), (76.5, 26, 22.5), (78.6, 28, 19), (79, 28, 16)], 2.2, posts=0)
px, pz = 81, 14
for x in range(76, 87):
    for z in range(9, 21):
        if HIGH.get((x, z), 0) >= 27:
            d.set(x, 28, z, "cobbles")
            d.clear(x, 29, z, x, 33, z)
for x, z in ((79, 12), (83, 12), (79, 16), (83, 16)):
    d.box(x, 29, z, x, 31, z, "wood_log[axis=y]")
d.box(78, 32, 11, 84, 32, 17, slab("wood"))
d.box(79, 32, 12, 83, 32, 16, "wood")
d.box(80, 33, 13, 82, 33, 15, slab("wood"))
bench(80, 12, 82, 12, "south", 29)
d.set(83, 29, 14, "wood_fence")
d.set(83, 30, 14, "lightning_rod[facing=east]")
d.loot(79, 29, 14, "tools", "east")

# ------------------------------------------------------------------------------------------------ The lair

for x in range(79, 91):
    for z in range(8, 15):
        r = math.hypot((x - 85) / 5.2, (z - 11) / 3.5)
        if r < 1:
            top = hollow(x, z, 0, 3 + 2.6 * math.sqrt(1 - r * r))
            d.set(x, 0, z, "coarse_dirt" if wave(x, z, 2) > 0 else "podzol")
d.clear(83, 1, 6, 83, 2, 8)                                         # A crack in the wall of the railway tunnel
d.box(83, 0, 6, 83, 0, 8, "coarse_dirt")
for x, z in ((84, 10), (85, 9), (86, 9), (87, 10), (88, 11), (87, 12), (86, 13), (85, 12)):     # Something very large slept here
    d.set(x, 1, z, "hay_block[axis=y]" if (x + z) % 2 else stairs("wood", "west"))
    d.set(x, 1, z, "hay_block[axis=x]")
d.box(85, 1, 10, 87, 1, 11, "brown_carpet")
d.bed(81, 1, 12, "west", "green")                                    # and the keeper beside it
d.set(82, 1, 13, "barrel[facing=up]")
d.set(82, 2, 13, "candle[candles=2,lit=false]")
d.set(80, 1, 10, BONE_Z)
d.set(80, 1, 9, "bone_block[axis=y]")
d.set(83, 1, 13, "cauldron")
d.loot(84, 1, 13, "treasure", "north")

# ------------------------------------------------------------------------------------------------ The little railway

LEFT, RIGHT, NORTH, SOUTH = 5, 122, 5, 102
for x in range(44, 92):                                             # Its tunnel through the foot of the mountain
    for z in range(NORTH - 1, NORTH + 2):
        h = HIGH.get((x, z), 0)
        if h >= 6:
            d.clear(x, 1, z, x, 4, z)
        elif h:
            d.clear(x, 1, z, x, h, z)
        if h:
            d.set(x, 0, z, "cobbles")
high = [x for x in range(44, 92) if all(HIGH.get((x, z), 0) >= 6 for z in range(NORTH - 1, NORTH + 2))]
for x in (min(high), max(high)):                                    # Portals
    for z in range(NORTH - 2, NORTH + 3):
        for y in range(1, 7):
            if z in (NORTH - 2, NORTH + 2) or y > 4:
                d.set(x, y, z, "trim")
    d.box(x, 7, NORTH, x, 7, NORTH, "trim")


def track(x, z, shape):
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if d.get(x + a, 0, z + b) in ("grass", None):
                d.set(x + a, 0, z + b, "cobbles")
    d.set(x, 1, z, f"rail[shape={shape}]")


for x in range(LEFT + 1, RIGHT):
    track(x, NORTH, "east_west")
    track(x, SOUTH, "east_west")
for z in range(NORTH + 1, SOUTH):
    track(LEFT, z, "north_south")
    track(RIGHT, z, "north_south")
track(LEFT, NORTH, "south_east")
track(RIGHT, NORTH, "south_west")
track(LEFT, SOUTH, "north_east")
track(RIGHT, SOUTH, "north_west")

# ------------------------------------------------------------------------------------------------ The wall

def wall_run(x1, z1, x2, z2, skip=()):
    """Piers every eight blocks; between them railings one can look through, and now and then a solid panel with a niche."""
    dx, dz = (1, 0) if z1 == z2 else (0, 1)
    length = max(x2 - x1, z2 - z1)
    for i in range(length + 1):
        x, z = x1 + dx * i, z1 + dz * i
        if HIGH.get((x, z), 0) > 3 or any(a <= i <= b for a, b in skip):
            continue
        bay, k = i // 8, i % 8
        if k == 0 or i == length:
            d.box(x, 1, z, x, 4, z, "accent")
            d.set(x, 1, z, "foundation")
            d.set(x, 5, z, "trim")
            d.set(x, 6, z, slab("trim"))
        elif bay % 3 == 1:
            d.box(x, 1, z, x, 4, z, "wall")
            d.set(x, 1, z, "foundation")
            d.set(x, 5, z, slab("trim"))
            if 3 <= k <= 5:
                d.set(x, 2, z, "trim")
                d.set(x, 3, z, "wood_leaves[persistent=true]" if k == 4 else "accent")
        else:
            d.set(x, 1, z, "foundation")
            d.set(x, 2, z, "trim_wall")
            d.box(x, 3, z, x, 4, z, BARS)


wall_run(2, 2, 125, 2, skip=((36, 38), (44, 46)))
wall_run(2, 2, 2, 114, skip=((89, 95),))
wall_run(125, 2, 125, 114, skip=((65, 68),))
wall_run(2, 114, 33, 114)
wall_run(95, 114, 125, 114)

# ------------------------------------------------------------------------------------------------ The gate: two elephants

EX, EZ = 33, 114                                                     # Tail of the western one; its trunk ends at x 64
HIDE = "trim"


def cloth(x, y, z):
    u = x - EX
    if 5 <= u <= 14 and y >= 10:
        edge = u in (5, 14) or y == 10
        return "yellow_terracotta" if edge else "red_terracotta"
    return HIDE


for v in (-4, 1):                                                    # Legs
    for u in (3, 13):
        d.box(EX + u, 1, EZ + v, EX + u + 3, 8, EZ + v + 3, HIDE)
        d.box(EX + u + 4, 1, EZ + v, EX + u + 4, 1, EZ + v + 3, slab(HIDE))
        for w in (0, 2):
            d.set(EX + u + 4, 1, EZ + v + w + (v > 0), IVORY + "_slab[type=bottom]")
ellipsoid(EX + 10, 11.5, EZ, 10.6, 6.4, 6.2, cloth, hollow=1.3)
ellipsoid(EX + 21.5, 15.5, EZ, 5.6, 5.6, 4.7, HIDE, hollow=1.3)
for x in range(EX + 1, EX + 21):                                    # Floor of the room inside
    for z in range(EZ - 6, EZ + 7):
        for y in range(5, 8):
            if d.get(x, y, z) is None and ((x - EX - 10) / 10.6) ** 2 + ((y - 11.5) / 6.4) ** 2 + ((z - EZ) / 6.2) ** 2 <= 1:
                d.set(x, y, z, "floor" if y == 7 else HIDE)
for side in (-1, 1):                                                 # The forehead has two domes
    ellipsoid(EX + 22, 20, EZ + side * 1.8, 2.8, 1.9, 2, HIDE)
d.clear(EX + 13, 8, EZ - 2, EX + 15, 14, EZ + 2)
for i in range(5):                                                   # Up into the head
    for z in (EZ - 1, EZ, EZ + 1):
        x = EX + 14 + i
        d.clear(x, 8 + i, z, x, 12 + i, z)
        d.box(x, 7, z, x, 7 + i, z, HIDE)
        d.set(x, 8 + i, z, stairs("trim", "east"))
for x in range(EX + 19, EX + 26):
    for z in range(EZ - 3, EZ + 4):
        if d.get(x, 13, z) is None:
            d.box(x, 11, z, x, 12, z, lambda a, b, c: "floor" if b == 12 else HIDE)
d.clear(EX + 18, 13, EZ - 1, EX + 20, 16, EZ + 1)
tube([(EX + 25.5, 14, EZ), (EX + 28, 12.4, EZ), (EX + 29.6, 14.5, EZ), (EX + 29.2, 17.6, EZ), (EX + 29.8, 20.4, EZ), (EX + 31, 21.6, EZ)],
     lambda t: 2.3 - 1.4 * t, HIDE)
for side in (-1, 1):
    tube([(EX + 25, 12, EZ + side * 3), (EX + 28, 10.4, EZ + side * 3.6), (EX + 30, 11.2, EZ + side * 3.4)], 0.75, IVORY)
    for u in range(11, 24):                                          # Ears, like sails
        for y in range(7, 23):
            if ((u - 17.4) / 5.2) ** 2 + ((y - 15.4) / 6.6) ** 2 <= 1 + 0.12 * math.sin(y * 1.3) and not (u > 19 and y < 11):
                out = 4.7 + (22 - u) * 0.36
                d.set(EX + u, y, EZ + side * round(out), "accent" if ((u - 17.4) / 5.2) ** 2 + ((y - 15.4) / 6.6) ** 2 < 0.55 else HIDE)
                if u >= 20:
                    d.set(EX + u, y, EZ + side * (round(out) - 1), HIDE)
    for x, y, b in ((24, 16, "tinted_glass"), (25, 16, "tinted_glass"), (24, 17, stairs("trim", "east", top=True)), (25, 17, stairs("trim", "west", top=True))):
        zz = EZ + side * (4 if x == 24 else 3)
        d.set(EX + x, y, zz, b)
        d.box(EX + x, 14, EZ + side * 2, EX + x, 16, EZ + side * 2, "air")
        if x == 24:
            d.clear(EX + x, 15, EZ + side * 3, EX + x, 16, EZ + side * 3)
tube([(EX, 13, EZ), (EX - 1.4, 11, EZ), (EX - 1.4, 7, EZ)], 0.6, HIDE)
d.set(EX - 1, 6, EZ, "accent")

# The howdah
hx = EX + 10
d.box(hx - 3, 18, EZ - 3, hx + 3, 18, EZ + 3, "wood")
d.box(hx - 2, 17, EZ - 2, hx + 2, 17, EZ + 2, "wood")
for x in range(hx - 3, hx + 4):
    for z in range(EZ - 3, EZ + 4):
        if abs(x - hx) == 3 or abs(z - EZ) == 3:
            d.set(x, 19, z, "wood_fence")
for x in (hx - 3, hx + 3):
    for z in (EZ - 3, EZ + 3):
        d.box(x, 19, z, x, 21, z, "wood_log[axis=y]")
d.hip_roof(hx - 4, EZ - 4, hx + 4, EZ + 4, 22)
d.set(hx, 27, EZ, "trim_wall")
d.set(hx, 28, EZ, "lightning_rod[facing=up]")
# The way up to it, from the room in the belly
d.box(EX + 5, 8, EZ, EX + 5, 18, EZ, HIDE)
d.box(EX + 6, 8, EZ, EX + 6, 18, EZ, "ladder[facing=east]")
d.clear(EX + 7, 8, EZ, EX + 7, 9, EZ)
d.box(EX + 6, 18, EZ, EX + 6, 18, EZ, "ladder[facing=east]")
d.set(EX + 7, 18, EZ, "wood")
d.clear(EX + 6, 19, EZ, EX + 6, 21, EZ)
d.set(EX + 5, 19, EZ, "wood_fence")
d.set(EX + 5, 18, EZ, "wood")

# Under the belly: turnstiles
for x in range(EX + 7, EX + 13):
    if d.get(x, 1, EZ) is None:
        d.set(x, 1, EZ, POST if (x - EX) % 2 else "wood_fence_gate[facing=south,open=false,in_wall=false]")
d.box(EX + 7, 0, EZ - 7, EX + 12, 0, EZ + 7, MAIN)
d.set(EX + 10, 5, EZ, LAMP)

part = d.copy(EX - 3, 1, EZ - 10, 64, 30, EZ + 10)
d.paste(part, 64, 1, EZ - 10, mirror="x")

# The clock they hold up between them
for x in range(59, 70):
    for y in range(20, 31):
        r = math.hypot(x - 64, y - 25)
        if r <= 3.7:
            d.set(x, y, EZ, "accent" if r <= 2.8 else "trim")
            for z in (EZ - 1, EZ + 1):
                if r <= 2.8:
                    d.set(x, y, z, "white_concrete")
                elif (x + y) % 2 == 0 or True:
                    d.set(x, y, z, "trim")
for z in (EZ - 1, EZ + 1):
    for x, y in ((64, 25), (64, 26), (64, 27), (65 if z > EZ else 63, 25)):
        d.set(x, y, z, "black_concrete")
d.set(64, 29, EZ, "trim")

# The screen between the elephants, two ticket kiosks, and the gates, which stand open
for x in range(EX + 18, 96 - 18 + 1):
    if 58 <= x <= 70:
        continue
    d.set(x, 1, EZ, "foundation")
    d.box(x, 2, EZ, x, 3, EZ, BARS)
for x in (57, 71):
    d.box(x, 1, EZ, x, 5, EZ, "accent")
    d.set(x, 6, EZ, "trim")
    d.set(x, 7, EZ, LAMP)
    d.set(x, 8, EZ, slab("trim"))
    s = 1 if x < 64 else -1
    for i in range(1, 6):
        d.box(x + s, 1, EZ - i, x + s, 4 - (i > 3), EZ - i, BARS)
for cx in (53, 75):
    for x in range(cx - 3, cx + 4):
        for z in range(EZ - 3, EZ + 4):
            r = math.hypot(x - cx, z - EZ)
            if r <= 2.4:
                d.clear(x, 1, z, x, 7, z)
                d.set(x, 0, z, "floor")
                if r > 1.5:
                    d.box(x, 1, z, x, 4, z, "wall")
                    if z == EZ + 2:
                        d.box(x, 2, z, x, 3, z, "glass_pane" if x != cx else "air")
            if r <= 3.3:
                for lev, rr in enumerate((3.3, 2.4, 1.3)):
                    if r <= rr and r > rr - 1.5:
                        d.set(x, 5 + lev, z, "roof" if lev == 2 else stairs("roof", ("west" if x > cx else "east") if abs(x - cx) > abs(z - EZ) else ("north" if z > EZ else "south")))
    d.set(cx, 8, EZ, "trim_wall")
    d.clear(cx, 1, EZ - 2, cx, 2, EZ - 2)
    d.door(cx, 1, EZ - 2, "south")
    d.set(cx, 1, EZ + 1, stairs("wood", "south", top=True))
    seat(cx, 1, EZ, "south")
d.loot(52, 1, EZ, "shop", "east")

# ---- Inside the western one: the founder's cabinet, reached by a flight of steps along its flank
d.flight(EX + 1, 1, EZ - 8, "east", 7, width=2, material="wood", under=None)
d.box(EX + 8, 7, EZ - 8, EX + 11, 7, EZ - 7, "wood")
for i in range(7):
    d.set(EX + 1 + i, 2 + i, EZ - 8, "wood_fence")
for x, y in ((EX + 4, 3), (EX + 7, 6), (EX + 11, 6)):
    d.box(x, 1, EZ - 8, x, y, EZ - 8, "wood_log[axis=y]")
    d.box(x, 1, EZ - 7, x, y, EZ - 7, "wood_log[axis=y]")
d.box(EX + 8, 8, EZ - 8, EX + 11, 8, EZ - 8, "wood_fence")
d.box(EX + 12, 8, EZ - 8, EX + 12, 8, EZ - 7, "wood_fence")
d.set(EX + 12, 7, EZ - 7, "wood")
d.set(EX + 12, 7, EZ - 8, "wood")
d.clear(EX + 9, 8, EZ - 7, EX + 10, 10, EZ - 4)
d.box(EX + 9, 7, EZ - 6, EX + 10, 7, EZ - 4, "floor")
for x, z in ((8, 3), (9, 3), (10, 3)):
    d.set(EX + x, 8, EZ + z, stairs("wood", "south", top=True))
seat(EX + 9, 8, EZ + 4, "north")
d.set(EX + 10, 9, EZ + 3, "candle[candles=3,lit=false]")
d.set(EX + 8, 9, EZ + 3, "flower_pot")
d.box(EX + 9, 8, EZ - 1, EX + 11, 8, EZ + 1, "red_carpet")
d.box(EX + 4, 8, EZ + 2, EX + 5, 10, EZ + 3, "bookshelf")
d.loot(EX + 13, 8, EZ + 3, "books", "north")
d.set(EX + 4, 8, EZ - 2, "lodestone")
seat(EX + 23, 13, EZ, "west")
d.set(EX + 22, 13, EZ + 1, "barrel[facing=up]")
# Inside the eastern one, by a ladder in its hind leg: the takings, and somebody's den
mx = 95                                                              # its tail
d.box(mx - 5, 1, EZ + 2, mx - 5, 8, EZ + 2, "ladder[facing=west]")
d.box(mx - 6, 1, EZ + 2, mx - 6, 2, EZ + 1, "air")
d.clear(mx - 6, 1, EZ + 2, mx - 6, 2, EZ + 2)
d.clear(mx - 5, 9, EZ + 2, mx - 5, 10, EZ + 2)
d.bed(mx - 13, 8, EZ + 2, "west", "yellow")
d.box(mx - 11, 8, EZ - 3, mx - 8, 8, EZ - 3, "barrel[facing=up]")
d.set(mx - 9, 9, EZ - 3, "cake[bites=4]")
d.box(mx - 11, 8, EZ - 1, mx - 9, 8, EZ + 1, "orange_carpet")
d.loot(mx - 23, 13, EZ, "treasure", "east")

# ------------------------------------------------------------------------------------------------ The savanna

def scutes(seeds, seam, patch, line):
    """A hide of large patches with thin lines between them."""
    def pick(x, y, z):
        near = sorted(math.dist((x, y, z), s) for s in seeds)
        return line if near[1] - near[0] < seam else patch
    return pick


def in_savanna(x, z, less=0.0):
    return ((x - 22) / (13.6 - less)) ** 4 + ((z - 28) / (18.2 - less)) ** 4 <= 1


for x in range(7, 38):
    for z in range(8, 49):
        if in_savanna(x, z):
            if z > 20 and not in_savanna(x, z, 3.2) and not (abs(x - 24) <= 1 and z > 40):   # The ditch that needs no bars
                deep = 1 if in_savanna(x, z, 2.2) else 2
                d.set(x, -deep, z, "coarse_dirt")
                d.box(x, -deep + 1, z, x, 0, z, "air")
            else:
                w = wave(x, z, 5.5, 3)
                d.set(x, 0, z, "coarse_dirt" if w > 0.45 else "packed_mud" if w < -0.62 else "grass")
        elif in_savanna(x, z, -1):
            d.box(x, -2, z, x, 0, z, "foundation")
            d.set(x, 1, z, "wood_fence")
d.set(24, 1, 47, "wood_fence_gate[facing=south,open=true,in_wall=false]")
d.set(24, 1, 46, None)
for x in (23, 25):
    d.box(x, 1, 47, x, 2, 47, "wood_log[axis=y]")
for z in range(41, 48):
    d.blocks.pop((24, 1, z), None) if z != 47 else None
stroke([(24, 47), (24, 40)], 1.5, "coarse_dirt")

# ---- The giraffe: a house lying in the grass, with its neck for a tower
GX, GZ = 20, 15
seeds = [(R.uniform(8, 34), R.uniform(0, 27), R.uniform(8, 22)) for _ in range(150)]
kept = []
for s in seeds:
    if all(math.dist(s, k) > 3.4 for k in kept):
        kept.append(s)
hide = scutes(kept, 0.85, "wall", "trim")
d.box(12, 0, 11, 28, 0, 19, "cobbles")
ellipsoid(GX, 1.5, GZ, 9.7, 8, 5.4, lambda x, y, z: hide(x, y, z) if y > 0 else None, hollow=1.25, only=lambda x, y, z: y > 0)
NX, NZ = 29, 15
for y in range(1, 24):
    r = 3.5 - min(y, 9) * 0.08 - (0.35 if y > 14 else 0)
    for x in range(NX - 4, NX + 5):
        for z in range(NZ - 4, NZ + 5):
            f = math.hypot(x - NX, z - NZ)
            if f <= r:
                d.blocks.pop((x, y, z), None)
                if f > 1.9:
                    d.set(x, y, z, hide(x, y, z))
    if y > 5:                                                        # The mane
        d.set(round(NX - r), y, NZ, "brown_terracotta")
d.box(NX, 1, NZ, NX, 23, NZ, "trim")
d.box(NX - 2, 0, NZ - 2, NX + 2, 0, NZ + 2, "trim")
helix(NX, NZ, 0.5, 1.9, 0, 21, 4, start=180, landing="trim")
ellipsoid(NX + 2.5, 24, NZ, 4.4, 3.4, 3.3, hide, hollow=1.1, only=lambda x, y, z: y > 21)     # Head
ellipsoid(NX + 5.5, 23.6, NZ, 3.2, 1.9, 2.1, "trim", hollow=1.0)
for x in range(NX - 1, NX + 8):
    for z in range(NZ - 1, NZ + 2):
        d.clear(x, 22, z, x, 24, z)
        if d.get(x, 21, z) is None and math.hypot(x - NX, z - NZ) > 1.9:
            d.set(x, 21, z, "trim")
d.box(NX, 21, NZ, NX, 21, NZ, "trim")
d.box(NX + 8, 22, NZ - 1, NX + 8, 24, NZ + 1, "air")
for z in (NZ - 1, NZ, NZ + 1):
    d.set(NX + 8, 22, z, "trim_wall")
    d.set(NX + 8, 21, z, "trim")
    d.set(NX + 8, 25, z, slab("trim")) if d.get(NX + 8, 25, z) is None else None
for side in (-1, 1):
    d.set(NX + 3, 24, NZ + side * 3, "black_concrete")               # Eyes, ears, horns
    d.set(NX + 4, 24, NZ + side * 3, "tinted_glass")
    d.set(NX + 3, 25, NZ + side * 3, slab("trim"))
    d.set(NX, 25, NZ + side * 3, "trim")
    d.set(NX - 1, 26, NZ + side * 4, "trim")
    d.set(NX, 26, NZ + side * 4, stairs("trim", "west"))
    d.box(NX + 1, 27, NZ + side, NX + 1, 29, NZ + side, "trim_wall")
    d.set(NX + 1, 30, NZ + side, "brown_terracotta")
    tube([(26, 2, NZ + side * 5), (30, 2, NZ + side * 6.4), (33, 1, NZ + side * 5.4)], 1.1, "trim")   # Folded legs
    d.box(34, 1, round(NZ + side * 5.4), 35, 1, round(NZ + side * 5.4), "brown_terracotta")
    tube([(13, 1, NZ + side * 4), (17, 1.6, NZ + side * 6), (20, 1, NZ + side * 6.4)], 1.2, "trim")
tube([(10.5, 5, NZ), (9, 3, NZ + 1), (9, 1, NZ + 2)], 0.6, "trim")
d.set(9, 1, NZ + 3, "brown_terracotta")
seat(NX + 2, 22, NZ + 1, "east")
d.loot(NX - 1, 22, NZ + 1, "treasure", "north")
# Its inside: tall racks of hay, two stalls, a keeper's corner
for x in range(12, 28):
    for z in range(11, 20):
        if d.get(x, 1, z) is None and ((x - GX) / 9.7) ** 2 + ((z - GZ) / 5.4) ** 2 < 0.8:
            d.set(x, 0, z, "smooth_stone" if abs(z - GZ) <= 1 else "podzol")
for x in (16, 17, 18, 22, 23, 24):                                   # Doors as tall as the animals, to the south
    for z in range(17, 22):
        d.clear(x, 1, z, x, 5, z)
    if d.get(x, 6, 19):
        d.set(x, 6, 19, "trim")
for x in (15, 19, 21, 25):
    d.box(x, 1, 20, x, 6, 20, "trim")
for a in (15, 21):
    d.box(a, 7, 20, a + 4, 7, 20, "trim")
    d.box(a, 6, 19, a + 4, 6, 20, "trim")
d.clear(26, 1, 15, 28, 3, 15)
d.clear(26, 1, 14, 27, 3, 16)
d.box(16, 4, 12, 18, 4, 12, "hay_block[axis=x]")
d.box(22, 4, 12, 24, 4, 12, "hay_block[axis=x]")
d.box(20, 1, 11, 20, 4, 13, BARS)
d.box(14, 1, 13, 14, 1, 16, "hay_block[axis=z]")
d.set(14, 2, 14, "hay_block[axis=z]")
d.set(13, 1, 14, "barrel[facing=up]")
d.set(20, 8, 15, LAMP)
d.loot(15, 1, 12, "warehouse", "south") if d.get(15, 1, 12) is None else None

# ---- A watering place and what lies beside it
for x in range(9, 24):
    for z in range(30, 44):
        r = math.hypot((x - 17) / 4.6, (z - 37.5) / 3.3) + 0.12 * wave(x, z, 2)
        if r < 1:
            d.set(x, 0, z, "water")
            d.set(x, -1, z, "mud" if r > 0.5 else "clay")
            if r < 0.55:
                d.set(x, -1, z, "water")
                d.set(x, -2, z, "clay")
        elif r < 1.3:
            d.set(x, 0, z, "mud" if (x + z) % 3 else "packed_mud")


def bones(x, z, y=1):
    """The great ribs of an elephant lying on its side, head to the east."""
    for i in range(9):
        put(x + i, y + (3 if 1 < i < 7 else 2), z, BONE_X)
    for i in (1, 3, 5, 7):
        high = 3 if i in (3, 5) else 2
        for side in (-1, 1):
            put(x + i, y + high, z + side, BONE_Z)
            for k in range(high):
                put(x + i, y + k, z + side * 2, BONE)
    d.box(x + 10, y, z - 1, x + 12, y + 2, z + 1, "bone_block[axis=y]")
    d.set(x + 10, y + 2, z - 1, None) or d.blocks.pop((x + 10, y + 2, z - 1), None)
    d.set(x + 12, y + 1, z - 1, "black_concrete")
    d.set(x + 12, y + 1, z + 1, "black_concrete")
    d.box(x + 9, y + 1, z, x + 9, y + 1, z, BONE_X)
    for side in (-1, 1):
        tube([(x + 13, y, z + side), (x + 15, y, z + side * 1.6), (x + 16.4, y + 1, z + side * 1.4)], 0.6, IVORY)


bones(14, 32)

# ---- The great tree and the deck around it
TX, TZ = 21, 26
deck([(37.5, 0.5, 30), (34, 2, 30), (31, 3.5, 29.5), (28, 4, 28), (26, 4, 27)], 2.4, posts=4)
for x in range(TX - 6, TX + 7):
    for z in range(TZ - 6, TZ + 7):
        r = math.hypot(x - TX, z - TZ)
        if r <= 5.2:
            d.set(x, 4, z, "wood") if r <= 5.2 else None
            for up in range(5, 8):
                d.blocks.pop((x, up, z), None)
ring = {(x, z) for x in range(TX - 6, TX + 7) for z in range(TZ - 6, TZ + 7) if math.hypot(x - TX, z - TZ) <= 5.2}
rail_around(ring, 5, inside=lambda x, z: x > TX + 3 and TZ - 1 <= z <= TZ + 3 or False)
for x, z in ((TX - 4, TZ - 3), (TX + 4, TZ - 3), (TX - 4, TZ + 3), (TX + 3, TZ + 4)):
    d.box(x, 1, z, x, 3, z, "wood_log[axis=y]")
for y in range(1, 13):                                               # The trunk, swollen like a bottle
    r = 2.7 - 0.12 * abs(y - 3) - (0.4 if y > 9 else 0)
    for x in range(TX - 3, TX + 4):
        for z in range(TZ - 3, TZ + 4):
            if math.hypot(x - TX, z - TZ) <= r:
                d.set(x, y, z, "wood_log[axis=y]")
for i in range(6):
    a = i * math.pi / 3 + 0.4
    ex, ez = TX + math.cos(a) * (6 + i % 2), TZ + math.sin(a) * (6 + i % 2)
    ey = 14 + i % 3
    tube([(TX, 11, TZ), (TX + math.cos(a) * 3, 13, TZ + math.sin(a) * 3), (ex, ey, ez)], 0.7, "wood_log[axis=y]")
    ellipsoid(ex, ey + 1, ez, 3.1, 1.7, 3.1, LEAF, only=lambda x, y, z: (x, y, z) not in d.blocks)
bench(TX - 1, TZ + 4, TX + 1, TZ + 4, "south", 5)
d.loot(TX - 4, 5, TZ, "home", "east")
d.set(TX - 3, 5, TZ + 2, "wood_fence")
d.set(TX - 3, 6, TZ + 2, "lightning_rod[facing=west]")
acacia(31, 40, 6, (0, -1), 3)
acacia(12, 27, 7, (0, 1), 3)
acacia(29, 22, 5, (1, 0), 3)
for x, z, h in ((30, 35, 3), (31, 35, 2), (30, 36, 1), (12, 42, 2), (13, 42, 1)):   # Termites
    d.box(x, 1, z, x, h, z, "packed_mud")
for x, z, h in ((27, 43, 2), (28, 43, 3), (28, 42, 1), (29, 43, 2), (28, 44, 1), (27, 42, 1), (11, 33, 1), (10, 33, 2), (10, 34, 1)):
    d.box(x, 1, z, x, h, z, "cobbles")

# ------------------------------------------------------------------------------------------------ The reptile house

CX, CZ = SNAKE
for x in range(CX - 9, CX + 10):                                    # The hothouse in the coil
    for z in range(CZ - 9, CZ + 10):
        r = math.hypot(x - CX, z - CZ)
        if r <= 8.4:
            d.set(x, 0, z, "podzol" if 5 < r else "paving_2")
            if r > 7.4:
                d.box(x, 1, z, x, 8, z, "wall")
                d.set(x, 8, z, "trim")
for x in range(CX - 9, CX + 10):
    for z in range(CZ - 9, CZ + 10):
        for y in range(9, 19):
            r = math.sqrt(((x - CX) / 8.3) ** 2 + ((z - CZ) / 8.3) ** 2 + ((y - 8.5) / 8.0) ** 2)
            if 0.875 < r <= 1.0:
                a = math.degrees(math.atan2(z - CZ, x - CX)) % 45
                rib = abs(a - 22.5) * math.pi / 180 * math.hypot(x - CX, z - CZ) < 0.6 or y == 13
                d.set(x, y, z, "trim" if rib else "glass")

# The snake: its middle line, from the throat once round the house, then over its own neck and up the dome
COIL = []
for i in range(0, 1900):
    a = 36 + i * 0.5
    if a <= 335:
        rr, y, thick = 12.0, 2.0, 3.35
    elif a <= 520:
        t = (a - 335) / 185
        rr, y, thick = 12.0 - 2.9 * min(1, t * 1.3), 2.0 + 8.0 * (3 * t * t - 2 * t ** 3), 3.35 - 1.2 * t
    else:
        t = (a - 520) / 466
        rr, y, thick = 9.1 * (1 - t) ** 0.8, 10.0 + 8.6 * t ** 0.62, 2.15 - 1.5 * t
    COIL.append((CX + rr * math.cos(math.radians(a)), y, CZ + rr * math.sin(math.radians(a)), thick, a))
    if a > 960:
        break
best = {}
length = 0
last = COIL[0]
for p in COIL:
    length += math.dist(p[:3], last[:3])
    last = p
    r = p[3]
    for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1):
        for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1):
            for y in range(max(1, math.floor(p[1] - r)), math.ceil(p[1] + r) + 1):
                far = math.dist((x, y, z), p[:3])
                if far <= r and far / r < best.get((x, y, z), (9,))[0]:
                    best[x, y, z] = (far / r, far, length, p)


def scale(x, y, z, along, p):
    """Diamonds down its back, a pale belly."""
    out = math.hypot(x - CX, z - CZ) - math.hypot(p[0] - CX, p[2] - CZ)
    around = abs(math.degrees(math.atan2(out, y - p[1])))
    if around > 118:
        return "trim"
    v = abs((along / 9) % 1 - 0.5) * 2 + around / 95
    return "yellow_terracotta" if v < 0.42 else "accent" if v < 0.85 else "roof"


for (x, y, z), (share, far, along, p) in best.items():
    if p[4] <= 322 and far < 2.35:
        continue
    if p[4] <= 335 and math.hypot(x - CX, z - CZ) <= 8.4 and y > 1 and False:
        continue
    d.set(x, y, z, scale(x, y, z, along, p))
for (x, y, z), (share, far, along, p) in best.items():               # Inside it: ribs, a floor, portholes
    if p[4] <= 322 and far < 2.35:
        d.blocks.pop((x, y, z), None)
        d.set(x, 0, z, "smooth_red_sandstone" if far < 1.3 else "red_terracotta")
for (x, y, z), (share, far, along, p) in best.items():
    if p[4] <= 318 and p[4] > 44:
        k = p[4] % 13
        if 1.75 < far <= 2.5 and k < 4.2 and y > 0:
            d.set(x, y, z, "bone_block[axis=y]")
        if far > 2.35 and 7 < k < 11 and y in (2, 3) and math.hypot(x - CX, z - CZ) > 13:
            d.set(x, y, z, "glass")
for a in (60, 125, 190, 255):
    x, z = round(CX + 12 * math.cos(math.radians(a))), round(CZ + 12 * math.sin(math.radians(a)))
    d.set(x, 4, z, LAMP)

# The head: the way in is through its mouth
HX, HZ = 37, 73
d.box(32, 0, HZ - 3, 41, 0, HZ + 3, "pink_terracotta")
for x in range(28, 44):
    for z in range(HZ - 5, HZ + 6):
        for y in range(1, 11):
            t = ((x - HX) / 6.2) ** 2 + ((z - HZ) / 4.6) ** 2
            roof_y = 4.2 + (x - 33) * 0.22                             # The upper jaw is thrown open
            up = (y - roof_y) / 3.4
            if t + max(0, up) ** 2 <= 1 and y >= roof_y:
                d.set(x, y, z, "roof" if y > roof_y + 1 or t > 0.8 else "pink_terracotta")
            elif t <= 1 and y <= 4 and x < 36 and abs(z - HZ) > 2:     # Cheeks
                d.set(x, y, z, "roof" if y > 1 else "trim")
            elif t <= 1 and y == 1 and abs(z - HZ) > 2 and x < 42:     # Lower jaw
                d.set(x, y, z, "trim")
for x in range(31, 42):
    for z in (HZ - 1, HZ, HZ + 1):
        d.clear(x, 1, z, x, 3, z)
for side in (-1, 1):
    fy = 6
    for y in range(3, 8):                                             # Fangs
        if d.get(41, y, HZ + side * 2) is None and y < 6:
            d.set(41, y, HZ + side * 2, IVORY)
    d.set(41, 6, HZ + side * 2, "pink_terracotta")
    d.set(41, 2, HZ + side * 2, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    d.set(39, 2, HZ + side * 3, IVORY)
    for x, y, b in ((38, 7, "yellow_concrete"), (39, 7, "black_concrete"), (40, 7, "yellow_concrete"), (38, 8, "yellow_concrete"), (39, 8, "black_concrete"), (40, 8, "yellow_concrete")):
        d.set(x, y, HZ + side * 4, b)
        d.set(x, y, HZ + side * 3, "roof")
        d.set(x, 9, HZ + side * 4, slab("roof"))
        d.set(x, 9, HZ + side * 3, "roof")
        d.set(x, 6, HZ + side * 4, "roof")
    d.set(43, 7, HZ + side, "black_concrete") if d.get(43, 7, HZ + side) else None
for x in range(35, 43):
    d.set(x, 1, HZ, "red_carpet")
for x, z in ((43, HZ - 1), (44, HZ - 1), (45, HZ - 2), (43, HZ + 1), (44, HZ + 1), (45, HZ + 2)):
    d.set(x, 1, z, "red_carpet")

# From its far end into the hothouse, and a way out to the north
for a in (300, 303, 306, 309, 312):
    for i in range(13, 34):
        x, z = round(CX + i / 2 * math.cos(math.radians(a))), round(CZ + i / 2 * math.sin(math.radians(a)))
        if i / 2 <= 16.5:
            d.clear(x, 1, z, x, 3, z)
            d.set(x, 0, z, "paving_2")
for a in (294, 318):
    x, z = round(CX + 16 * math.cos(math.radians(a))), round(CZ + 16 * math.sin(math.radians(a)))
stroke([(32, 55), (34, 50)], 3, SIDE)

# Hothouse: a pool for crocodiles under a bridge, palms, glass cases along the wall
for x in range(CX - 7, CX + 8):
    for z in range(CZ - 7, CZ + 8):
        r = math.hypot(x - CX, z - CZ)
        if r <= 7.4:
            p = math.hypot((x - CX + 1) / 3.9, (z - CZ - 1) / 3.2)
            w = wave(x, z, 2.4, 1)
            d.set(x, 0, z, "water" if p < 1 else "mud" if p < 1.25 else "moss_block" if r > 4.6 and w > -0.2 else "paving_2")
            if p < 1:
                d.set(x, -1, z, "mud")
                if p < 0.6:
                    d.set(x, -1, z, "water")
                    d.set(x, -2, z, "mud")
for i, z in enumerate(range(CZ - 3, CZ + 6)):
    for x in (CX - 1, CX):
        d.set(x, 1, z, slab("wood", top=2 < i < 6))
    if i % 2 == 0:
        for x in (CX - 2, CX + 1):
            d.set(x, 1, z, "wood_fence")
for x, z, h in ((CX - 5, CZ - 3, 8), (CX + 4, CZ - 3, 10), (CX + 4, CZ + 4, 7), (CX - 4, CZ + 4, 9)):
    lx, lz = (1 if x < CX else -1), (1 if z < CZ else -1)
    for up in range(h):
        d.set(x + (lx if up > h * 0.6 else 0), 1 + up, z, "jungle_log[axis=y]")
    tx, ty = x + lx, h + 1
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in range(1, 4 if dx * dz == 0 else 3):
            at = (tx + dx * k, ty - (k > 2) - (k > 1 and dx * dz != 0), z + dz * k)
            if at not in d.blocks:
                d.blocks[at] = "jungle_leaves[persistent=true]"
    d.set(tx, ty, z, "jungle_leaves[persistent=true]")
for i in range(12):                                                  # The cases
    a = 15 + i * 30
    if 285 <= a <= 330:
        continue
    x, z = round(CX + 6.6 * math.cos(math.radians(a))), round(CZ + 6.6 * math.sin(math.radians(a)))
    if d.get(x, 1, z) is not None:
        continue
    d.set(x, 1, z, ("sand", "red_sand", "moss_block", "sand", "podzol")[i % 5])
    d.set(x, 2, z, ("dead_bush", "cactus", "fern", "short_dry_grass", "brown_mushroom")[i % 5])
    d.set(x, 3, z, LAMP)
    vx, vz = x + (0 if abs(math.cos(math.radians(a))) < 0.6 else -1 if x > CX else 1), z + (0 if abs(math.sin(math.radians(a))) < 0.6 else -1 if z > CZ else 1)
    if d.get(vx, 1, vz) is None and i != 4:
        d.set(vx, 2, vz, "glass_pane")
        d.set(vx, 1, vz, slab("wood", top=True))
for a in range(0, 360, 30):                                           # Its wall: tall slits, seen above the coil
    x, z = round(CX + 8 * math.cos(math.radians(a))), round(CZ + 8 * math.sin(math.radians(a)))
    d.box(x, 5, z, x, 7, z, "glass")
d.loot(CX + 6, 1, CZ + 1, "medical", "west") if d.get(CX + 6, 1, CZ + 1) is None else d.loot(CX + 5, 1, CZ + 1, "medical", "west")

# ------------------------------------------------------------------------------------------------ The tortoise: a café

QX, QZ = 22, 90.5
seeds = [(QX, 9, QZ)] + [(QX + 5.2 * math.cos(a), 7, QZ + 4 * math.sin(a)) for a in [i * math.pi / 3 for i in range(6)]] + \
        [(QX + 8.8 * math.cos(a), 3, QZ + 7 * math.sin(a)) for a in [(i + 0.5) * math.pi / 6 for i in range(12)]]
shell = scutes(seeds, 0.75, "roof", "trim")
for x in range(12, 34):
    for z in range(82, 100):
        r = math.hypot((x - QX) / 9.4, (z - QZ) / 7.4)
        if r <= 1:
            d.set(x, 0, z, "white_terracotta" if (x + z) % 2 else "cyan_terracotta")
        if 0.88 < r <= 1.0:
            d.box(x, 1, z, x, 2, z, "accent")
        if 0.93 < r <= 1.09:
            d.set(x, 3, z, "trim")
ellipsoid(QX, 3, QZ, 9.4, 6.6, 7.4, shell, hollow=1.1, only=lambda x, y, z: y >= 3)
ellipsoid(34.5, 4.4, QZ, 2.9, 2.5, 2.4, "wall")                       # Head and neck
tube([(30.5, 2.4, QZ), (33, 3.6, QZ)], 1.7, "wall")
for side in (-1, 1):
    d.set(36, 5, round(QZ + side * 2 - 0.1), "black_concrete")
    d.set(36, 6, round(QZ + side * 1.6), slab("trim"))
    for x, r in ((28, 2.2), (15, 2.0)):
        ellipsoid(x + (1 if x > 20 else -1), 0.6, QZ + side * 7.2, 2.6, 2.4, r, "wall", only=lambda x, y, z: y > 0)
        for k in (0, 1, 2):
            put(x + (3.4 if x > 20 else -1) - k * 0.8, 1, QZ + side * (8 + k * 0.6), slab("trim")) if False else None
tube([(12.5, 2, QZ), (10.4, 1, QZ)], 0.8, "wall")
for x in range(35, 38):
    d.set(x, 3, 90, "trim") if d.get(x, 3, 90) else None
    d.set(x, 3, 91, "trim") if d.get(x, 3, 91) else None
# Its door, in the south flank
d.box(20, 1, 97, 24, 4, 99, "accent")
d.box(19, 5, 97, 25, 5, 99, slab("roof"))
d.box(20, 5, 97, 24, 5, 98, "roof")
d.clear(21, 1, 95, 23, 3, 99)
d.box(21, 0, 97, 23, 0, 99, "paving_2")
for x, h in ((21, "right"), (23, "left")):
    d.door(x, 1, 98, "north", hinge=h, open=x == 21)
d.box(22, 1, 98, 22, 2, 98, "air")
d.box(21, 3, 98, 23, 3, 98, "glass_pane")
for a in (20, 55, 125, 160, 200, 235, 305, 340):                       # Windows between the scutes
    x, z = QX + 8.9 * math.cos(math.radians(a)), QZ + 7 * math.sin(math.radians(a))
    x, z = round(x), round(z)
    for dx in ((0, 1) if abs(math.sin(math.radians(a))) > 0.7 else (0,)):
        d.set(x + dx, 2, z, "glass_pane")
ellipsoid(QX, 3, QZ, 9.4, 6.6, 7.4, "glass", only=lambda x, y, z: y > 8 and math.hypot(x - QX, z - QZ) < 2.6)
# Counter, kitchen, tables
d.box(17, 1, 87, 26, 1, 87, stairs("wood", "north", top=True))
d.box(17, 1, 86, 17, 1, 86, stairs("wood", "east", top=True))
d.set(20, 2, 87, "cake")
d.set(22, 2, 87, "decorated_pot")
d.set(24, 2, 87, "brewing_stand")
d.box(18, 1, 84, 19, 1, 84, "smoker[facing=south]")
d.set(20, 1, 84, "crafting_table")
d.set(21, 1, 84, "water_cauldron[level=1]")
d.box(23, 1, 84, 23, 3, 84, "white_concrete")
d.loot(24, 1, 84, "kitchen", "south")
for x in (18, 20, 22, 24):
    d.set(x, 1, 88, "wood_fence")
    d.set(x, 2, 88, "red_carpet")
for x, z in ((16, 92), (19, 93), (26, 90), (26, 93)):
    table(x, 1, z)
    seat(x - 1, 1, z, "east")
    if d.get(x + 1, 1, z) is None:
        seat(x + 1, 1, z, "west")
d.set(27, 1, 88, "jukebox")
d.set(22, 8, 90, LAMP)
for x, z, colour in ((31, 94, "orange"), (35, 95.4, "light_blue"), (38, 92, "yellow")):   # Tables in the sun
    z = int(z)
    d.box(x, 1, z, x, 2, z, "wood_fence")
    d.set(x, 3, z, "wood_fence")
    d.box(x - 1, 4, z - 1, x + 1, 4, z + 1, colour + "_carpet")
    d.box(x - 1, 4, z - 1, x + 1, 4, z + 1, colour + "_wool") if False else None
    d.set(x, 4, z, colour + "_wool")
    for dx, dz in SIDES.values():
        d.set(x + dx, 4, z + dz, colour + "_wool")
    d.box(x - 1, 4, z - 1, x + 1, 4, z + 1, lambda a, b, c: colour + "_wool")
    seat(x - 1, 1, z, "east")
    seat(x + 1, 1, z, "west")
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, SIDE)

# ------------------------------------------------------------------------------------------------ The station

d.box(8, 0, 104, 31, 0, 112, SIDE)
d.box(8, 1, 104, 31, 1, 105, slab("paving"))
d.box(8, 1, 104, 31, 1, 104, slab("trim"))
d.box(12, 0, 107, 26, 0, 112, "floor")
d.walls(12, 1, 107, 26, 4, 112, "wall")
d.walls(12, 1, 107, 26, 1, 112, "foundation")
for x in (12, 17, 21, 26):
    for z in (107, 112):
        d.box(x, 1, z, x, 4, z, "accent")
for x in (14, 15, 23, 24):
    for z in (107, 112):
        d.box(x, 2, z, x, 3, z, "glass_pane")
for z in (109, 110):
    for x in (12, 26):
        d.box(x, 2, z, x, 3, z, "glass_pane")
d.clear(18, 1, 107, 20, 3, 107)
d.gable_roof(10, 103, 28, 114, 5, ridge="x")
d.box(11, 5, 106, 27, 5, 106, "wood")
for x in (11, 16, 22, 27):
    d.box(x, 2, 105, x, 4, 105, "wood_fence")
    d.set(x, 1, 105, "trim")
d.box(17, 11, 107, 21, 14, 110, "wall")
d.walls(17, 14, 107, 21, 14, 110, "trim")
for z, s in ((106, "south"), (111, "north")):
    for x in (18, 19, 20):
        d.box(x, 12, z, x, 13, z, "white_concrete")
    d.set(19, 13, z, "black_concrete")
    d.set(19, 12, z, "black_concrete")
d.hip_roof(16, 106, 22, 111, 15)
bench(13, 111, 16, 111, "north")
bench(22, 111, 25, 111, "north")
d.box(13, 1, 109, 15, 1, 109, stairs("wood", "north", top=True)) if False else None
d.box(23, 1, 108, 25, 1, 108, "wood_fence") if False else None
d.loot(25, 1, 108, "home", "west")
d.set(19, 1, 111, "lectern[facing=north]")
for x in (8, 31):
    lamppost(x, 106)
bench(28, 107, 30, 107, "north")

# The train: a caterpillar with three coaches
def coach(x, colour, seats=True):
    d.box(x, 1, 101, x + 4, 1, 103, slab("polished_blackstone", top=True))
    d.box(x, 2, 101, x + 4, 2, 103, colour + "_terracotta")
    d.clear(x + 1, 2, 101, x + 3, 2, 103)
    d.box(x + 1, 1, 101, x + 3, 1, 103, "wood")
    for a in (x, x + 4):
        for b in (101, 103):
            d.box(a, 3, b, a, 4, b, "wood_fence")
    d.box(x, 5, 101, x + 4, 5, 103, colour + "_terracotta")
    d.box(x, 6, 102, x + 4, 6, 102, slab("trim"))
    for b in (101, 102, 103):
        d.set(x + 3, 2, b, stairs("wood", "west"))
    d.set(x, 1, 101, "polished_blackstone")
    d.set(x + 4, 1, 103, "polished_blackstone")


coach(9, "orange")
coach(15, "light_blue")
coach(21, "lime")
for x in (14, 20, 26):
    d.set(x, 1, 102, "polished_blackstone_slab[type=top]")
d.box(27, 1, 101, 33, 1, 103, "polished_blackstone")
d.box(27, 2, 101, 29, 5, 103, "green_terracotta")
d.clear(28, 2, 101, 28, 4, 103)
d.box(27, 3, 102, 27, 4, 102, "air")
d.clear(27, 3, 102, 27, 4, 102)
d.box(29, 4, 101, 29, 4, 103, "glass_pane")
d.box(26, 6, 101, 30, 6, 103, slab("green_nether_brick")) if False else d.box(27, 6, 101, 30, 6, 103, slab("trim"))
d.box(30, 2, 101, 33, 3, 103, "green_concrete")
d.box(30, 4, 102, 33, 4, 102, "green_concrete")
for x in (31, 33):
    d.set(x, 4, 101, stairs("polished_blackstone", "south"))
    d.set(x, 4, 103, stairs("polished_blackstone", "north"))
d.box(32, 5, 102, 32, 6, 102, "polished_blackstone_wall")
d.set(30, 5, 102, "yellow_terracotta")
d.set(34, 2, 102, LAMP)
d.set(34, 3, 101, "yellow_concrete")
d.set(34, 3, 103, "yellow_concrete")
d.set(34, 1, 102, stairs("polished_blackstone", "west"))
d.set(28, 2, 102, "blast_furnace[facing=west]")

# ------------------------------------------------------------------------------------------------ The aviary

AX, AZ = CAGE
WIDE = 14


def cage_radius(y):
    return WIDE if y <= 14 else WIDE * math.sqrt(max(0, 1 - ((y - 14) / 14.5) ** 2))


for x in range(AX - 15, AX + 16):
    for z in range(AZ - 15, AZ + 16):
        r = math.hypot(x - AX, z - AZ)
        if r <= 14.5:
            d.set(x, 0, z, "foundation" if r > 13.4 else "grass" if wave(x, z, 4, 6) > -0.3 else "moss_block")
for y in range(1, 30):
    r1, r2 = cage_radius(y - 0.5), cage_radius(y + 0.5)
    for x in range(AX - 15, AX + 16):
        for z in range(AZ - 15, AZ + 16):
            r = math.hypot(x - AX, z - AZ)
            if not min(r1 - 0.5, r2 - 0.5) < r <= r1 + 0.5 or y > 14 and r <= r2 - 0.5:
                continue
            a = math.degrees(math.atan2(z - AZ, x - AX)) % 360
            rib = abs((a + 11.25) % 22.5 - 11.25) * math.pi / 180 * r < (0.62 if r > 5 else 0.4)
            hoop = y in (1, 8, 14, 22, 28)
            if hoop or rib:
                d.set(x, y, z, "foundation" if y == 1 else "trim")
            elif y < 5 or (x + z) % 2 == 0 and y < 14 or y > 14 and (x + z) % 2 == 0:
                d.set(x, y, z, BARS if y < 5 else POST)
for y, r in ((14, 15), (8, 15)):                                     # Mouldings where the hoops are
    for x in range(AX - 16, AX + 17):
        for z in range(AZ - 16, AZ + 17):
            f = math.hypot(x - AX, z - AZ)
            if 14.5 < f <= 15.4 and y == 14:
                d.set(x, y, z, slab("trim"))
for x in range(AX - 3, AX + 4):                                      # The ring to hang it by
    for y in range(28, 37):
        r = math.hypot(x - AX, y - 32.4)
        if 2.2 < r <= 3.4:
            d.set(x, y, AZ, "yellow_terracotta")
ellipsoid(AX, 28.5, AZ, 2, 1.3, 2, "trim")
# The door, as tall as a house and open
for z in range(AZ - 3, AZ + 4):
    for y in range(1, 9):
        for x in range(AX - 15, AX - 11):
            if abs(z - AZ) <= 2 and y <= 7 - (abs(z - AZ) == 2):
                d.blocks.pop((x, y, z), None)
                d.set(x, 0, z, SIDE)
            elif (d.get(x, y, z) or x == AX - 14) and x == AX - 14:
                d.set(x, y, z, "trim")
for i in range(6):
    for y in range(1, 8):
        edge = i in (0, 5) or y in (1, 7, 4)
        if not (i == 5 and y == 7):
            d.set(AX - 15 - i, y, AZ + 4, "trim" if edge else BARS)
d.set(AX - 21, 4, AZ + 4, "yellow_terracotta")

# The tree in the middle, with a stair around it
for x in range(AX - 4, AX + 5):
    for z in range(AZ - 4, AZ + 5):
        for y in range(1, 24):
            r = 2.3 - 0.05 * y + max(0, 3 - y) * 0.35 + 0.2 * math.sin(4 * math.atan2(z - AZ, x - AX) + y * 0.4)
            if math.hypot(x - AX, z - AZ) <= r:
                d.set(x, y, z, "wood_log[axis=y]")
helix(AX, AZ, 2.3, 4.3, 0, 17, 8, start=185, material="wood", landing="wood")
hub = {(x, z) for x in range(AX - 7, AX + 8) for z in range(AZ - 7, AZ + 8) if math.hypot(x - AX, z - AZ) <= 5.6}
for x, z in hub:
    if math.hypot(x - AX, z - AZ) > 4.3:
        d.set(x, 17, z, "wood")
rail_around(hub, 18)
for y in range(1, 17):                                                # A rope along the outside of the stair
    for x in range(AX - 6, AX + 7):
        for z in range(AZ - 6, AZ + 7):
            r = math.hypot(x - AX, z - AZ)
            if 4.3 < r <= 5.1 and (x + z) % 2 == 0:
                for dx, dz in SIDES.values():
                    b = d.get(x + dx, y - 1, z + dz) or ""
                    if b.startswith("wood_slab") and math.hypot(x + dx - AX, z + dz - AZ) <= 4.3 and d.get(x, y, z) is None and y > 2 and not (y in (9, 10, 11) and x > AX):
                        d.set(x, y - 1, z, "wood_log[axis=y]") if False else d.set(x, y, z, "wood_fence")
                        d.set(x, y - 1, z, "wood_fence")
                        break
for a, y, long, up in ((20, 13, 9, 2), (75, 15, 8, 2), (130, 11, 9, 3), (175, 19, 7, 3), (230, 14, 9, 2), (290, 12, 10, 3), (330, 20, 6, 3), (100, 21, 5, 3)):
    a = math.radians(a)
    end = (AX + math.cos(a) * long, y + up, AZ + math.sin(a) * long)
    for p in spline([(AX, y - 1, AZ), (AX + math.cos(a) * long * 0.6, y + 0.4, AZ + math.sin(a) * long * 0.6), end], 0.4):
        x, yy, z = (math.floor(v + 0.5) for v in p)
        if d.get(x, yy, z) is None and d.get(x, yy - 1, z) is None and d.get(x, yy - 2, z) is None:
            d.set(x, yy, z, log("wood_log", "x" if abs(math.cos(a)) > 0.7 else "z"))
        elif d.get(x, yy, z) is None and math.hypot(x - AX, z - AZ) > 5.7:
            d.set(x, yy, z, log("wood_log", "x" if abs(math.cos(a)) > 0.7 else "z"))
    if up == 3:
        ellipsoid(*end, 2.8, 1.6, 2.8, LEAF, only=lambda x, y, z: (x, y, z) not in d.blocks and math.hypot(x - AX, z - AZ) < cage_radius(y) - 1)
# Somebody's nest at the top, far too large
for x in range(AX - 4, AX + 5):
    for z in range(AZ - 4, AZ + 5):
        r = math.hypot(x - AX, z - AZ)
        if r <= 3.6:
            d.box(x, 22, z, x, 23, z, "wood_log[axis=x]" if (x + z) % 2 else "wood_log[axis=z]") if r > 1 or True else None
            if 2.4 < r:
                d.set(x, 24, z, "wood_log[axis=x]" if (x * 3 + z) % 3 else "hay_block[axis=z]")
            else:
                d.set(x, 23, z, "hay_block[axis=y]")
for x, z in ((AX - 1, AZ - 1), (AX + 1, AZ), (AX - 1, AZ + 1)):
    d.set(x, 24, z, "smooth_quartz")
    d.set(x, 25, z, slab("smooth_quartz"))
d.loot(AX, 24, AZ - 1, "treasure", "south")
d.box(AX + 5, 18, AZ - 1, AX + 5, 25, AZ - 1, "ladder[facing=east]") if False else None
for y in range(18, 25):                                               # The rungs to it
    d.set(AX + 4, y, AZ, "wood_log[axis=y]") if y < 24 else None
    d.set(AX + 5, y, AZ, "ladder[facing=east]")
d.blocks.pop((AX + 4, 24, AZ), None)
d.blocks.pop((AX + 3, 24, AZ), None)
for z in (AZ - 1, AZ + 1):
    d.blocks.pop((AX + 5, 18, z), None)
# The swing
for z in (AZ + 4, AZ + 10):
    pass
for x in (AX + 6, AX + 10):
    y = 11
    while y < 30 and d.get(x, y, AZ + 6) is None:
        d.set(x, y, AZ + 6, CHAIN)
        y += 1
    if d.get(x, y, AZ + 6) is None:
        d.set(x, y, AZ + 6, "trim")
d.box(AX + 5, 10, AZ + 6, AX + 11, 10, AZ + 6, "wood_beam[axis=x]")
# Below: a pond, a bird bath, boxes on poles, bushes
for x in range(AX - 12, AX + 13):
    for z in range(AZ - 12, AZ + 13):
        r = math.hypot((x - AX - 6) / 4.2, (z - AZ + 6) / 3) + 0.1 * wave(x, z, 2)
        if r < 1:
            d.set(x, 0, z, "water")
            d.set(x, -1, z, "clay")
        elif r < 1.25 and d.get(x, 1, z) is None:
            d.set(x, 0, z, "sand")
            d.set(x, -1, z, "dirt")
        f = math.hypot(x - AX, z - AZ)
        if 5.6 < f < 7.4 and d.get(x, 1, z) is None:
            d.set(x, 0, z, SIDE)
        elif 10.4 < f < 13 and wave(x, z, 2.1, 8) > 0.62 and d.get(x, 1, z) is None and x > AX - 10 and d.get(x, 0, z) != "water":
            d.set(x, 1, z, LEAF)
stroke([(AX - 14, AZ), (AX - 6, AZ)], 3, SIDE)
d.set(AX - 8, 1, AZ + 6, "trim_wall")
d.set(AX - 8, 2, AZ + 6, "water_cauldron[level=2]")
for x, z, h in ((AX + 9, AZ - 1, 4), (AX - 3, AZ + 10, 3), (AX - 6, AZ - 9, 5)):
    d.box(x, 1, z, x, h, z, "wood_fence")
    d.set(x, h + 1, z, "bee_nest[facing=west]" if h == 4 else "wood_log[axis=y]")
    d.set(x, h + 2, z, slab("roof"))
bench(AX - 1, AZ + 8, AX + 1, AZ + 8, "south") if d.get(AX, 1, AZ + 8) is None else None

# ------------------------------------------------------------------------------------------------ The cat house

# Its yard, seen from the north across a drop
for x in range(91, 121):
    for z in range(45, 62):
        r = ((x - 105.5) / 13.5) ** 4 + ((z - 54) / 7.6) ** 4
        if r <= 1 or 94 <= x <= 117 and 56 <= z <= 61:
            deep = 3 if z < 55 else 3 - (z - 54) // 2
            deep = max(0, min(3, deep))
            if deep:
                d.box(x, -deep + 1, z, x, 0, z, "air")
            d.set(x, -deep, z, "sand" if wave(x, z, 4, 2) > 0 else "coarse_dirt")
            if d.get(x, -deep, z) == "sand" and deep < 3:
                d.set(x, -deep - 1, z, "dirt")
        elif ((x - 105.5) / 14.5) ** 4 + ((z - 54) / 8.6) ** 4 <= 1 and z < 62:
            d.box(x, -3, z, x, 0, z, "foundation")
            d.set(x, 1, z, "trim_wall")
for x in range(96, 116):                                               # Rock in the middle with a sunning ledge
    for z in range(48, 56):
        h = 4.6 - 0.9 * math.hypot((x - 107) / 1.7, z - 51.5) + wave(x, z, 2, 4)
        if h > 0.4 and z < 55:
            d.box(x, -2, z, x, -3 + round(h * 1.35), z, "cobbles")
        w = math.hypot((x - 98.5) / 3, (z - 51) / 2)
        if w < 1:
            d.set(x, -3, z, "water")
            d.set(x, -4, z, "clay")
tube([(101, -2, 50), (103, 0, 49), (104, 3, 48.6)], 0.6, "wood_log[axis=y]")
d.set(112, -2, 50, BONE_X)
d.set(113, -2, 50, BONE_X)
d.set(113, -2, 51, BONE)

W1, W2, F1, F2 = 93, 119, 62, 72                                       # The house itself
d.box(W1, 0, F1, W2, 0, F2, "foundation")
d.walls(W1, 1, F1, W2, 7, F2, "wall")
d.walls(W1, 1, F1, W2, 1, F2, "foundation")
d.box(W1, 7, F1, W2, 7, F2, "flat_roof")
d.walls(W1, 7, F1, W2, 7, F2, "trim")
d.box(W1 + 1, 0, F1 + 5, W2 - 1, 0, F2 - 1, lambda x, y, z: "yellow_terracotta" if (x + z) % 2 and z in (F1 + 5, F2 - 1) else "smooth_sandstone" if (x // 2 + z // 2) % 2 else "white_terracotta")
d.walls(W1 + 1, 1, F1 + 5, W2 - 1, 6, F2 - 1, lambda x, y, z: "yellow_terracotta" if y == 1 and z > F1 + 5 or z == F2 - 1 and y == 6 else "white_terracotta" if x in (W1 + 1, W2 - 1) and z > F1 + 5 else None)
for x in range(W1, W2 + 1):                                             # A parapet, open towards the yard
    d.set(x, 8, F2, "wall")
    d.set(x, 9, F2, slab("trim"))
    d.set(x, 8, F1, "trim_wall")
for z in range(F1, F2 + 1):
    d.set(W2, 8, z, "trim_wall" if F1 < z < F2 else "trim")
    d.set(W1, 8, z, "trim_wall" if z > 67 else None)
for x in range(W1, W2 + 1, 4):                                         # Buttresses like legs
    if not 101 <= x <= 111:
        d.box(x, 1, F2 + 1, x, 6, F2 + 1, "accent")
        d.set(x, 7, F2 + 1, stairs("trim", "north"))
        d.set(x, 1, F2 + 1, "foundation")
for x in (94, 98, 114, 118):
    mid = x + 1 if x < 100 else x - 1
    for a in (mid, mid + 1) if x < 100 else (mid - 1, mid):
        d.box(a, 2, F2, a, 5, F2, "glass_pane")
        d.set(a, 6, F2, "trim")
        d.set(a, 1, F2 + 1, slab("trim", top=True))
# The way up to the roof
d.flight(W1 - 2, 1, F2 - 1, "north", 7, width=2, material="trim", under="trim")
d.box(W1 - 2, 7, F1, W1 - 1, 7, F2 - 8, "trim")
for i in range(7):
    d.box(W1 - 3, 1, F2 - 1 - i, W1 - 3, 1 + i, F2 - 1 - i, "wall")
    d.set(W1 - 3, 2 + i, F2 - 1 - i, "trim_wall")
d.box(W1 - 3, 1, F1, W1 - 3, 7, F2 - 8, "wall")
d.box(W1 - 3, 8, F1, W1 - 3, 8, F2 - 8, "trim_wall")
d.box(W1 - 3, 8, F1, W1 - 1, 8, F1, "trim_wall")
d.box(W1 - 2, 1, F1, W1 - 1, 6, F1, "wall")
bench(100, 65, 103, 65, "north", 8)
bench(107, 65, 110, 65, "north", 8)

# Its face
FX = 106
d.box(FX - 5, 1, F2 + 1, FX + 5, 11, F2 + 2, "wall")
d.box(FX - 5, 1, F2 + 1, FX + 5, 1, F2 + 2, "foundation")
d.box(FX - 5, 7, F2 - 2, FX + 5, 11, F2, "wall")
d.box(FX - 4, 12, F2 - 2, FX + 4, 12, F2 + 2, "wall")
for side in (-1, 1):                                                    # Ears
    for i, (a, b) in enumerate(((2, 5), (3, 5), (3, 5), (4, 5), (4, 4))):
        for k in range(a, b + 1):
            d.box(FX + side * k, 12 + i, F2, FX + side * k, 12 + i, F2 + 2, "wall")
        if 0 < i < 4:
            d.set(FX + side * 4, 12 + i, F2 + 2, "pink_terracotta")
    d.box(FX + side * 2, 8, F2 + 2, FX + side * 4, 9, F2 + 2, "yellow_stained_glass")   # Eyes
    d.box(FX + side * 3, 8, F2 + 2, FX + side * 3, 9, F2 + 2, "black_concrete")
    for k in (2, 3, 4):
        d.set(FX + side * k, 10, F2 + 3, slab("trim", top=False)) if k != 4 else d.set(FX + side * k, 10, F2 + 3, slab("trim", top=True))
    for dy, y in enumerate((5, 6)):                                     # Whiskers
        for k in range(3, 8):
            d.set(FX + side * k, y + (dy if k > 5 else 0), F2 + 3, "wood_fence") if k < 6 or dy < 2 else None
    d.box(FX + side * 2, 4, F2 + 3, FX + side * 1, 6, F2 + 3, "accent")     # Muzzle
    d.set(FX + side * 2, 3, F2 + 3, IVORY + "_slab[type=top]") if False else d.set(FX + side * 2, 3, F2 + 3, "pointed_dripstone[vertical_direction=down,thickness=tip]")
d.box(FX, 5, F2 + 3, FX, 6, F2 + 3, "accent")
d.box(FX - 1, 7, F2 + 3, FX + 1, 7, F2 + 3, "pink_terracotta")
d.set(FX, 6, F2 + 3, "pink_terracotta")
d.box(FX - 1, 13, F2 + 1, FX + 1, 13, F2 + 1, slab("trim"))
d.clear(FX - 2, 1, F2, FX + 2, 4, F2 + 2)
d.clear(FX - 2, 1, F2 - 1, FX + 2, 5, F2 - 1)
d.box(FX - 2, 0, F2, FX + 2, 0, F2 + 3, "red_terracotta")
tube([(W2, 7, F1 + 2), (W2 + 1, 11, F1 + 2), (W2, 15, F1 + 2), (W2 - 3, 17.5, F1 + 2), (W2 - 5, 16, F1 + 2)], 0.8, "wall")   # A tail
d.set(W2 - 5, 15, F1 + 2, "accent")
d.set(W2 - 5, 16, F1 + 2, "accent")

# The cages: bars to the visitors, a hatch to the yard
CAGES = ((94, 97, "sand"), (99, 103, "podzol"), (105, 109, "smooth_stone"), (111, 113, "coarse_dirt"), (115, 118, "coarse_dirt"))
for a, b, ground in CAGES:
    d.box(a, 0, F1 + 1, b, 0, F1 + 3, ground)
    d.box(a, 1, F1 + 4, b, 5, F1 + 4, BARS)
    d.box(a, 6, F1 + 4, b, 6, F1 + 4, "trim")
    d.clear(a, 1, F1, a, 2, F1)
    for x in (a - 1, b + 1):
        if W1 < x < W2:
            d.box(x, 1, F1 + 1, x, 6, F1 + 4, "white_terracotta")
    d.box(a, 7, F1 + 1, b, 7, F1 + 3, "glass")
    for x in range(a - 1, b + 2):
        for z in (F1 + 1, F1 + 3):
            pass
    d.box(b, 1, F1 + 4, b, 2, F1 + 4, "air")
    d.clear(b, 1, F1 + 4, b, 2, F1 + 4)
d.set(97, 1, 66, "wood_fence_gate[facing=south,open=false,in_wall=false]")
d.set(103, 1, 66, "wood_fence_gate[facing=south,open=true,in_wall=false]")
d.set(109, 1, 66, "wood_fence_gate[facing=south,open=true,in_wall=false]")
d.set(113, 1, 66, "wood_fence_gate[facing=south,open=false,in_wall=false]")
d.box(95, 1, 64, 96, 1, 64, slab("wood"))
d.box(101, 1, 64, 101, 5, 64, "wood_log[axis=y]")
d.box(99, 3, 64, 100, 3, 64, "wood_log[axis=x]")
d.box(102, 4, 63, 103, 4, 64, slab("wood"))
d.box(106, 0, 63, 108, 0, 64, "water")
d.box(105, -1, 62, 109, -1, 65, "smooth_stone")
d.box(111, 1, 63, 113, 5, 63, lambda x, y, z: d.get(x, y, z) or None)
d.box(112, 1, 63, 113, 1, 63, slab("polished_blackstone", top=True))
d.set(98, 6, 69, LAMP)
d.set(106, 6, 68, LAMP)
d.set(114, 6, 69, LAMP)
# The last one had no name on it. Bars bent outwards, and a hole where the wall was
d.clear(115, 1, 66, 118, 4, 66)
d.set(115, 1, 66, BARS)
d.box(118, 3, 66, 118, 4, 66, BARS)
d.set(115, 1, 67, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(116, 1, 68, "iron_trapdoor[facing=east,half=bottom,open=false]")
d.set(117, 1, 67, "iron_trapdoor[facing=west,half=bottom,open=false]")
d.clear(W2, 1, 63, W2, 4, 65)
d.clear(W2, 5, 64, W2, 5, 64)
for x, z in ((120, 63), (121, 65), (120, 66)):
    d.set(x, 1, z, "wall")
d.set(120, 1, 65, slab("trim"))
d.set(116, 1, 63, BONE_X)
d.set(117, 1, 63, "hay_block[axis=x]")
for z in range(65, 69):                                                 # It went through the outer wall as well
    d.box(125, 1, z, 125, 1, z, slab("foundation") if False else None)
d.set(126, 1, 66, "accent")
d.set(126, 1, 68, slab("trim"))
d.set(127, 1, 67, "wall")
for x, z in ((121, 64), (123, 65), (124, 67), (126, 65), (120, 61), (121, 58), (120, 55), (121, 51), (120, 48)):
    if d.get(x, 0, z) in ("grass", "paving"):
        d.set(x, 0, z, "coarse_dirt")
bench(95, 71, 97, 71, "north")
bench(114, 71, 116, 71, "north")
d.box(99, 1, 71, 100, 1, 71, "barrel[facing=up]")
d.set(112, 1, 71, "lectern[facing=north]")
d.loot(118, 1, 71, "tools", "west")
d.clear(W1, 1, 69, W1, 3, 70)                                           # A keepers' door under the outer stair
d.door(W1, 1, 69, "east")
d.box(W1, 1, 70, W1, 3, 70, "wall")
d.set(W1, 3, 69, "wall")
d.clear(W1 - 2, 1, 63, W1 - 1, 3, 67)
d.box(W1 - 2, 0, 63, W1 - 1, 0, 70, "cobbles")

# ------------------------------------------------------------------------------------------------ The butterfly house

BX, BZ = 105, 87.5


def wing(x, z):
    """How far out on a wing this is: below 1 inside, or None. Second: which wing."""
    dx = abs(x - BX)
    a, b = dx - 7.0, z - 84.6
    u, v = a * 0.94 - b * 0.34, a * 0.34 + b * 0.94
    upper = math.hypot(u / 6.9, v / 4.5)
    a, b = dx - 5.0, z - 92.4
    u, v = a * 0.86 + b * 0.5, -a * 0.5 + b * 0.86
    lower = math.hypot(u / 5.6, v / 3.9)
    return min((upper, 0), (lower, 1))


WINGS = {(x, z): wing(x, z) for x in range(90, 121) for z in range(78, 98) if wing(x, z)[0] <= 1 or abs(x - BX) <= 2 and 80 <= z <= 96}


def wing_top(x):
    return round(5 + max(0, abs(x - BX) - 2) * 0.42)


for (x, z), (r, which) in WINGS.items():
    edge = any((x + a, z + b) not in WINGS for a, b in SIDES.values())
    body = abs(x - BX) <= 2
    d.set(x, 0, z, "paving_2" if body else "moss_block" if wave(x, z, 3, 2) > -0.35 else "podzol")
    top = 6 if body else wing_top(x)
    if edge:
        d.set(x, 1, z, "wall")
        for y in range(2, top):
            d.set(x, y, z, "trim_wall" if (x * 3 + z * 5) % 8 == 0 and False else "glass_pane")
        d.set(x, top, z, "trim")
    elif not body:
        dx, dz = abs(x - BX), z - (84.6 if which == 0 else 92.4)
        ray = math.degrees(math.atan2(z - 88.5, dx)) % 24
        far = math.hypot(dx, z - 88.5)
        vein = min(ray, 24 - ray) * math.pi / 180 * far < 0.42
        spot = math.hypot(dx - (9.2 if which == 0 else 6.6), z - (83 if which == 0 else 93.4))
        if spot < 1.3:
            b = "blue_stained_glass"
        elif spot < 2.2:
            b = "white_concrete"
        elif vein:
            b = "roof"
        elif r > 0.74:
            b = "red_terracotta"
        elif r > 0.45:
            b = "orange_terracotta"
        else:
            b = "yellow_stained_glass"
        d.set(x, top, z, b)
        if top > wing_top(abs(x - BX) + BX - 1) and d.get(x + (1 if x < BX else -1), top - 1, z) != None and False:
            pass
for z in range(80, 97):                                                 # The body: a ribbed vault, over the wings
    for dx, y in ((-2, 6), (-1, 7), (0, 8), (1, 7), (2, 6)):
        ringed = z % 3 == 0
        d.set(BX + dx, y, z, "trim" if ringed or dx == 0 else "glass")
    for dx in (-2, 2):
        if z % 3 == 0:
            d.box(BX + dx, 1, z, BX + dx, 5, z, "trim_wall")
for z in (80, 96):
    for x in range(BX - 2, BX + 3):
        for y in range(1, 8 - (abs(x - BX) == 2) + 0):
            if y < 6 or abs(x - BX) < 2:
                d.set(x, y, z, "wall")
    d.clear(BX - 1, 1, z, BX + 1, 3, z)
    d.box(BX - 1, 4, z, BX + 1, 5, z, "glass_pane")
ellipsoid(BX, 6.5, 78.6, 2.4, 2.4, 2.2, "wall")                           # Head, eyes, feelers
d.clear(BX - 1, 1, 76, BX + 1, 3, 80)
for side in (-1, 1):
    d.box(BX + side * 2, 6, 77, BX + side * 2, 7, 78, "black_stained_glass")
    tube([(BX + side, 8.6, 78.4), (BX + side * 2, 11.5, 77), (BX + side * 4.4, 13.4, 76)], 0.5, "trim_wall") if False else None
    for i, (a, y) in enumerate(((1, 9), (1, 10), (2, 10), (2, 11), (3, 11), (3, 12), (4, 12), (4, 13))):
        d.set(BX + side * a, y, 78, "wood_fence")
    d.set(BX + side * 4, 14, 78, "yellow_terracotta")
d.box(BX - 1, 0, 76, BX + 1, 0, 80, SIDE)
# Planting: crooked paths, flowers in drifts, dishes of fruit, a pool
FLOWERS = ("pink_tulip", "allium", "oxeye_daisy", "cornflower", "orange_tulip", "azure_bluet")
for (x, z), (r, which) in WINGS.items():
    if abs(x - BX) <= 2 or r > 0.86 or d.get(x, 1, z) is not None:
        continue
    way = abs(math.hypot(abs(x - BX) - 6.4, z - (84.6 if which == 0 else 92.2)) - (2.1 if which == 0 else 1.6)) < 0.6 or abs(z - (84 if which == 0 else 92)) < 1 and abs(x - BX) < 5
    if way:
        d.set(x, 0, z, "paving")
    elif (x * 7 + z * 11) % 5 < 3:
        d.set(x, 1, z, FLOWERS[int((wave(x, z, 2.7, 3) + 1) * 2.99)])
for side in (-1, 1):
    for dx, z, b in ((6, 85, "azalea"), (7, 84, "flowering_azalea"), (6, 92, "azalea")):
        d.set(BX + side * dx, 0, z, "moss_block")
        d.set(BX + side * dx, 1, z, b)
    x = BX + side * 11
    d.set(x, 0, 81, "moss_block")
    d.box(x, 1, 82, x, 3, 82, "wood_log[axis=y]")
    d.set(x, 4, 82, "flowering_azalea_leaves[persistent=true]")
    for a, b in SIDES.values():
        if d.get(x + a, 4, 82 + b) is None:
            d.set(x + a, 4, 82 + b, "flowering_azalea_leaves[persistent=true]")
        if d.get(x + a, 3, 82 + b) is None:
            d.set(x + a, 3, 82 + b, "flowering_azalea_leaves[persistent=true]")
for x, z in ((BX - 3, 88), (BX + 3, 88)):
    d.set(x, 1, z, "chiseled_bookshelf[facing=north]") if False else d.set(x, 1, z, "wood_shelf[facing=" + ("east" if x < BX else "west") + "]") if False else None
bench(BX - 2, 90, BX - 2, 91, "east")
d.loot(BX + 2, 1, 91, "books", "west")

# ------------------------------------------------------------------------------------------------ The plaza

# ---- A merry-go-round
MX, MZ = 49, 95
for x in range(MX - 8, MX + 9):
    for z in range(MZ - 8, MZ + 9):
        r = math.hypot(x - MX, z - MZ)
        a = math.degrees(math.atan2(z - MZ, x - MX)) % 360
        if r <= 6.4:
            d.set(x, 1, z, slab("trim") if r > 5.6 else slab("wood") if r > 1.6 else "wood")
        if r <= 7.0:
            stripe = "red_terracotta" if int(a / 22.5) % 2 else "white_terracotta"
            h = 6 + max(0, (6.6 - r)) * 0.62
            d.set(x, round(h), z, stripe if r < 5.9 else "trim")
            if r > 6.1:
                d.set(x, 5, z, slab("trim", top=True))
        if r <= 1.6:
            d.box(x, 2, z, x, 6, z, "glass" if r > 1.1 else "yellow_terracotta")
            d.set(x, 2, z, "red_terracotta")
        elif r <= 1.6:
            pass
d.set(MX, 11, MZ, "trim")
d.set(MX, 12, MZ, "trim_wall")
d.set(MX, 13, MZ, "yellow_terracotta")
for i in range(8):
    a = math.radians(22.5 + i * 45)
    x, z = round(MX + 6 * math.cos(a)), round(MZ + 6 * math.sin(a))
    d.box(x, 2, z, x, 5, z, POST)


def mount(i, body, head, crest):
    """An animal on its pole, facing clockwise."""
    a = math.radians(i * 45)
    x, z = round(MX + 4.2 * math.cos(a)), round(MZ + 4.2 * math.sin(a))
    face = ("south", "west", "west", "north", "north", "east", "east", "south")[i]
    dx, dz = SIDES[face]
    up = i % 2
    d.box(x, 2, z, x, 6, z, CHAIN)
    d.set(x, 2 + up, z, body)
    if up:
        d.set(x, 2, z, CHAIN)
    d.set(x + dx, 2 + up, z + dz, body) if d.get(x + dx, 2 + up, z + dz) is None else None
    d.set(x + dx, 3 + up, z + dz, head)
    if crest:
        d.set(x + dx, 4 + up, z + dz, crest)
    d.set(x, 3 + up, z, "red_carpet") if False else None


for i, (body, head, crest) in enumerate((("white_concrete", "white_concrete", "red_candle[candles=3,lit=false]"), ("orange_terracotta", "yellow_terracotta", None),
                                         ("light_gray_concrete", "light_gray_concrete", None), ("pink_concrete", "pink_concrete", "pink_candle[candles=1,lit=false]"),
                                         ("black_concrete", "white_concrete", None), ("yellow_concrete", "yellow_concrete", "brown_candle[candles=2,lit=false]"),
                                         ("lime_terracotta", "green_terracotta", None), ("light_blue_concrete", "light_blue_concrete", "white_candle[candles=1,lit=false]"))):
    mount(i, body, head, crest)

# ---- The penguins: two ramps wound about each other over a blue pool
PX, PZ = 79, 95
for x in range(PX - 10, PX + 11):
    for z in range(PZ - 8, PZ + 9):
        r = math.hypot((x - PX) / 8.6, (z - PZ) / 6.6)
        if r <= 0.88:
            d.set(x, 0, z, "water")
            d.set(x, -1, z, "light_blue_concrete")
            if r < 0.55:
                d.set(x, -1, z, "water")
                d.set(x, -2, z, "light_blue_concrete")
        elif r <= 1.02:
            d.set(x, 0, z, "white_concrete")
            high = 2 if z > PZ + 2 else 3 if z > PZ - 3 else 4
            d.box(x, 1, z, x, high, z, "white_concrete")
            if z > PZ + 2:
                d.set(x, 2, z, slab("smooth_quartz"))
            elif abs(x - PX) in (3, 4) and z < PZ - 3:
                d.set(x, 2, z, "air")
                d.set(x, 3, z, "air")
        elif r <= 1.14 and z < PZ + 3:
            d.set(x, 0, z, "white_concrete")
d.box(PX - 1, 1, PZ - 7, PX + 1, 2, PZ - 6, lambda x, y, z: d.get(x, y, z))
for k in (0, 1):
    for i in range(0, 131):
        t = i / 130
        a = math.radians(200 + 180 * k + 235 * t)
        for w in (0, 0.5, 0.9):
            x, z = round(PX + (5.0 - w - t * 0.3) * 1.25 * math.cos(a)), round(PZ + (4.3 - w - t * 0.3) * math.sin(a))
            h = math.floor((4.4 - 4 * t) * 2 + 0.5) / 2
            if d.get(x, 1, z) in (None, "air") or True:
                y = math.ceil(h)
                if h > 0 and d.get(x, y, z) is None:
                    d.set(x, y, z, slab("smooth_quartz", top=h == y))
for side in (-1, 1):                                                     # Where the ramps begin
    d.box(PX + side * 7 - 1, 4, PZ - side * 2 - 1, PX + side * 7 + 1, 4, PZ - side * 2 + 1, lambda x, y, z: slab("smooth_quartz", top=True) if d.get(x, y, z) is None else None)
    d.box(PX + side * 7, 0, PZ - side * 2, PX + side * 7, 3, PZ - side * 2, "white_concrete")
d.box(PX - 1, 1, PZ + 7, PX + 1, 1, PZ + 7, lambda x, y, z: d.get(x, y, z))
d.set(PX + 9, 1, PZ + 4, "barrel[facing=up]")
d.clear(PX + 8, 1, PZ + 2, PX + 9, 4, PZ + 2)
d.set(PX + 8, 0, PZ + 2, "white_concrete")
d.set(PX + 8, 1, PZ + 2, "wood_fence_gate[facing=east,open=true,in_wall=false]") if False else None

# ---- The way down to the tunnel, between two leaping carp
for z in range(85, 92):
    for x in (61, 67):
        d.set(x, 1, z, "trim_wall")
        d.set(x, 0, z, "dark_prismarine")
d.box(61, 1, 85, 67, 1, 85, "trim_wall")
for x in (61, 67):
    d.box(x, 1, 92, x, 2, 92, "accent")
    d.set(x, 3, 92, slab("trim"))
    d.box(x, 1, 85, x, 2, 85, "accent")
    out = 1 if x > 64 else -1
    for i, (o, y, b) in enumerate(((0, 3, "orange_concrete"), (0, 4, "orange_concrete"), (1, 5, "white_concrete"), (1, 6, "orange_concrete"), (0, 7, "orange_concrete"), (1, 4, "orange_concrete"))):
        d.set(x + out * o, y, 92, b)
    d.set(x, 2, 92, "accent")
    d.set(x - out, 7, 92, stairs("quartz", "west" if out > 0 else "east", top=True)) if False else None

# ------------------------------------------------------------------------------------------------ The keepers' yard

d.box(99, 0, 104, 123, 0, 113, "cobbles")
d.box(102, 0, 107, 119, 0, 112, "smooth_stone")
d.walls(102, 1, 107, 119, 4, 112, "wall")
d.walls(102, 1, 107, 119, 1, 112, "foundation")
for x in (102, 108, 114, 119):
    for z in (107, 112):
        d.box(x, 1, z, x, 4, z, "accent")
d.gable_roof(100, 105, 121, 114, 5, ridge="x")
for x in (108, 114):
    d.box(x, 1, 108, x, 5, 111, "white_concrete")
d.box(103, 5, 108, 118, 5, 111, lambda x, y, z: "floor" if x < 114 else None)
for x, z in ((104, 107), (106, 107), (110, 107), (112, 107), (116, 107), (104, 112), (105, 112), (111, 112), (116, 112), (117, 112)):
    d.box(x, 2, z, x, 3, z, "glass_pane")
d.door(105, 1, 107, "south")
d.door(111, 1, 107, "south", open=True)
d.door(117, 1, 107, "south")
d.clear(108, 1, 109, 108, 2, 109)
d.clear(114, 1, 110, 114, 2, 110)
# Kitchen for the animals
d.box(103, 1, 111, 106, 1, 111, stairs("wood", "south", top=True))
d.set(103, 2, 111, "pumpkin")
d.set(105, 2, 111, "melon")
d.set(106, 2, 111, "decorated_pot")
d.box(103, 1, 108, 103, 2, 109, "barrel[facing=east]")
d.set(107, 1, 111, "smoker[facing=west]")
d.set(107, 1, 108, "water_cauldron[level=2]")
d.loot(103, 1, 110, "kitchen", "east")
# The vet
d.box(110, 1, 110, 111, 1, 110, slab("iron_block") if False else "smooth_quartz_slab[type=top]")
d.set(111, 4, 110, LAMP)
d.box(113, 1, 111, 113, 2, 111, "bookshelf")
d.set(109, 1, 111, "brewing_stand")
d.set(110, 1, 111, "smooth_quartz")
d.set(109, 1, 108, "water_cauldron[level=1]")
d.loot(112, 1, 111, "medical", "north")
d.box(112, 1, 108, 113, 2, 108, BARS)
# A bed for whoever has the night watch, and a map of the grounds on the floor
d.bed(118, 1, 111, "west", "blue")
d.set(118, 1, 109, "barrel[facing=up]")
d.set(118, 2, 109, "candle[candles=1,lit=false]")
d.set(115, 1, 108, "furnace[facing=south]")
d.box(115, 6, 109, 115, 11, 109, "wall") if False else None
d.loot(115, 1, 111, "home", "north")
for x, z, w, h in ((100, 105, 2, 2), (121, 105, 2, 3), (121, 108, 2, 2)):    # Crates with bars
    d.box(x, 1, z, x + w - 1, h, z + 1, "wood")
    d.box(x, 1, z, x + w - 1, h - 1, z, BARS)
d.box(121, 1, 111, 123, 2, 112, "hay_block[axis=x]")
d.set(122, 3, 112, "hay_block[axis=x]")
d.box(107, 1, 110, 107, 6, 110, "ladder[facing=west]")                    # Up to the hay
d.box(103, 6, 110, 104, 7, 111, "hay_block[axis=x]")
d.box(112, 6, 109, 113, 6, 110, "hay_block[axis=x]")
d.box(97, 0, 100, 99, 0, 106, "cobbles")

# ------------------------------------------------------------------------------------------------ Planting

def topiary(parts, x, z):
    for ox, oy, oz, rx, ry, rz in parts:
        ellipsoid(x + ox, oy, z + oz, rx, ry, rz, LEAF, only=lambda a, b, c: b > 0 and d.get(a, b, c) is None)


for x, z in ((55, 85), (73, 85)):
    s = 1 if x < 64 else -1
    d.set(x, 0, z, "grass")
topiary([(0, 2, 0, 2.2, 2, 1.8), (0, 4.6, 0.6, 1.5, 1.4, 1.4), (-0.9, 7, 0, 0.6, 1.8, 0.6), (0.9, 7, 0, 0.6, 1.8, 0.6), (0, 1.6, -2, 0.8, 0.8, 0.8)], 54, 104 - 18) if False else None


def free(x, z, r):
    return all(d.get(x + a, 0, z + b) == "grass" and d.get(x + a, 1, z + b) is None for a in range(-r, r + 1) for b in range(-r, r + 1))


def beast(x, z, parts):
    for a in range(-1, 2):
        for b in range(-1, 2):
            if d.get(x + a, 0, z + b) == "grass":
                pass
    topiary(parts, x, z)


HARE = [(0, 2, 0, 2.3, 2.1, 2), (0, 4.9, 1, 1.6, 1.5, 1.5), (-0.9, 7.4, 0.6, 0.6, 1.9, 0.6), (0.9, 7.4, 0.6, 0.6, 1.9, 0.6)]
BEAR = [(0, 2.6, 0, 2.6, 2.8, 2.2), (0, 6.2, 0.4, 1.9, 1.7, 1.7), (-1.6, 7.8, 0.3, 0.7, 0.7, 0.6), (1.6, 7.8, 0.3, 0.7, 0.7, 0.6), (-2.2, 4, 1.4, 0.9, 1.5, 0.9), (2.2, 4, 1.4, 0.9, 1.5, 0.9)]
DUCK = [(0, 1.8, 0, 3.2, 1.8, 2), (2.2, 4.4, 0, 1.4, 1.5, 1.3), (4.1, 4.2, 0, 1, 0.5, 0.7), (-3.2, 2.8, 0, 1, 0.9, 1)]
for name, x, z in ((HARE, 57, 85), (BEAR, 71, 85), (DUCK, 40, 91), (HARE, 92, 90)):
    beast(x, z, name)

spots = 0
for tries in range(4000):
    x, z = R.randrange(4, 124), R.randrange(4, 127)
    if not free(x, z, 1) or any((d.get(x + a, y, z + b) or "").startswith("wood_log") for a in range(-3, 4) for b in range(-3, 4) for y in (1, 3)):
        continue
    if in_savanna(x, z, -1) or math.hypot(x - AX, z - AZ) < 15 or abs(x - 64) < 9 and z > 60:
        continue
    kind = R.random()
    if kind < 0.55 and free(x, z, 2):
        tree(x, z, R.choice((4, 5, 5, 6, 7)), R.uniform(2.2, 3.4), R.uniform(1.8, 2.6))
    elif kind < 0.8:
        ellipsoid(x, 0.6, z, R.uniform(1, 2), R.uniform(1, 2), R.uniform(1, 2), LEAF, only=lambda a, b, c: b > 0 and d.get(a, b, c) is None and d.get(a, 0, c) == "grass")
    else:
        for i in range(7):
            a, b = x + R.randrange(-2, 3), z + R.randrange(-2, 3)
            if d.get(a, 0, b) == "grass" and d.get(a, 1, b) is None:
                d.set(a, 1, b, R.choice(("short_grass", "short_grass", "fern", "poppy", "oxeye_daisy", "azure_bluet")))
    spots += 1
    if spots > 230:
        break
# On the mountain: pines on the ledges, and creepers
for (x, z), h in HIGH.items():
    if h > 4 and d.get(x, h, z) == "grass" and d.get(x, h + 1, z) is None:
        roll = R.random()
        if roll < 0.045:
            tall = R.randrange(3, 7)
            for k in range(tall + 1):
                r = (tall - k) * 0.42 + 0.3 if k > 0 else 0
                for a in range(-2, 3):
                    for b in range(-2, 3):
                        if math.hypot(a, b) <= r and d.get(x + a, h + 1 + k, z + b) is None:
                            put(x + a, h + 1 + k, z + b, "spruce_leaves[persistent=true]")
                d.set(x, h + 1 + k, z, "spruce_log[axis=y]" if k < tall else "spruce_leaves[persistent=true]")
        elif roll < 0.2:
            d.set(x, h + 1, z, LEAF)
        elif roll < 0.4:
            d.set(x, h + 1, z, "short_grass")

# Lamps, seats and bins along the walks
for x, z in ((46, 84), (39, 75), (39, 62), (44, 50), (42, 29), (83, 84), (92, 78), (92, 64), (94, 48), (86, 28), (52, 107), (76, 107), (56, 88), (72, 88)):
    if d.get(x, 1, z) is None and d.get(x, 3, z) is None:
        lamppost(x, z)
for x1, z1, x2, z2, face in ((45, 77, 45, 79, "east"), (84, 76, 84, 78, "west"), (58, 103, 61, 103, "north"), (67, 103, 70, 103, "north"), (57, 84, 60, 84, "north"), (91, 66, 91, 68, "west")):
    if all(d.get(x, 1, z) is None for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)):
        bench(x1, z1, x2, z2, face)
for x, z in ((57, 103), (71, 103), (45, 81), (90, 69)):
    if d.get(x, 1, z) is None:
        rubbish(x, z)

# The forecourt: hedges, flagpoles, bicycles, a shelter for the bus
for a, b in ((4, 26), (102, 124)):
    d.box(a, 1, 117, b, 1, 117, lambda x, y, z: LEAF if (x - a) % 12 not in (5, 6) else None)
    d.box(a, 0, 118, b, 0, 120, lambda x, y, z: "grass")
    for x in range(a, b + 1):
        if (x - a) % 2 == 0 and d.get(x, 1, 119) is None:
            d.set(x, 1, 119, ("red_tulip", "white_tulip", "orange_tulip")[(x // 4) % 3])
for x in (30, 34, 94, 98):
    d.box(x, 1, 122, x, 9, 122, POST)
    d.set(x, 1, 122, "trim")
    d.set(x, 10, 122, "lightning_rod[facing=up]")
    d.box(x + 1, 8, 122, x + 3, 9, 122, ("red", "yellow", "light_blue", "lime")[(x // 4) % 4] + "_wool")
for x in range(108, 118, 2):
    d.box(x, 1, 122, x, 1, 123, BARS)
d.box(12, 0, 122, 20, 0, 125, SIDE)
d.box(12, 1, 122, 20, 3, 122, "glass_pane")
for x in (12, 16, 20):
    d.box(x, 1, 122, x, 3, 122, "trim_wall")
d.box(11, 4, 121, 21, 4, 124, slab("roof"))
bench(13, 123, 19, 123, "south")

# The back of the cat house, towards the yard: rock below, piers between the dens, a hood over each hatch
for x in (93, 98, 104, 110, 114, 119):
    d.box(x, 1, F1 - 1, x, 6, F1 - 1, "accent")
    d.set(x, 7, F1 - 1, stairs("trim", "south"))
for a, b, _ in CAGES:
    d.box(a, 1, F1, a, 2, F1, "air")
    for x, block in ((a - 1, "trim"), (a + 1, "trim")):
        if d.get(x, 1, F1 - 1) is None:
            d.box(x, 1, F1 - 1, x, 2, F1 - 1, "trim_wall")
    for x in range(a - 1, a + 2):
        d.set(x, 3, F1 - 1, slab("trim"))
    for x in range(a + 1, b + 1):
        d.box(x, 4, F1, x, 5, F1, BARS)
for x in range(93, 120):
    if d.get(x, 7, F1 - 1) is None:
        d.set(x, 7, F1 - 1, slab("trim", top=True))

# ------------------------------------------------------------------------------------------------ Last touches in the ocean hall

for cx, cz in ((73, 27), (61, 39)):                                       # Pillars of water, for jellyfish
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            r = math.hypot(x - cx, z - cz)
            if r <= 2.3:
                d.set(x, 1, z, "dark_prismarine")
                d.box(x, 2, z, x, 6, z, "glass" if r > 1.2 else "water")
                y = 7
                d.set(x, y, z, "dark_prismarine")
                while y < 20 and d.get(x, y + 1, z) is None and r <= 1.2:
                    y += 1
                    d.set(x, y, z, "dark_prismarine")
    d.set(cx, 4, cz, "pink_stained_glass")
    d.set(cx, 3, cz, "pink_stained_glass_pane")
    d.set(cx, 5, cz - 1, "magenta_stained_glass")
bench(65, 28, 68, 28, "north")
bench(66, 38, 70, 38, "north")
for i, z in enumerate((19, 22, 25, 28)):                                    # Small tanks along the passage
    d.box(82, 2, z, 82, 3, z + 1, "glass")
    d.box(83, 1, z - 1, 84, 4, z + 2, "dark_prismarine")
    d.box(83, 2, z, 83, 3, z + 1, "water")
    kind = ("tube", "fire", "brain", "horn")[i]
    d.set(83, 2, z + i % 2, kind + "_coral_block")
    d.set(83, 4, z, LAMP)
d.set(80, 4, 18, LAMP)
d.set(80, 4, 26, LAMP)
d.loot(76, 1, 26, "office", "west") if d.get(76, 1, 26) is None else None
d.save()
