"""The soul foundry: souls go in at the top as sand, and come out at the bottom as ingots.

  North   the Great Furnace with its two horns, its mouth in the hall and its slag running out behind; the stair tower
  Middle  the casting hall, built like a ribcage; its front is a face, and the director sits behind the eyes
  West    two smaller furnaces, the bellows that blow them and the treadwheel that works the bellows
  N-W     bunkers of soul sand and the gullet, a conveyor that climbs to the furnace top
  N-E     the workers' cages above their canteen, and a hole behind the stove
  East    cooling shed and loading lane
  South   the workers' gate with its time clock; the counting house with the vault
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("soul_foundry", "Soul foundry", world="nether", entrance=43)

N = d.size - 1
C = 43.5                                                          # The middle, between x 43 and 44
IRON, DARK, HOT, WARM, BARS, LAMP = "polished_blackstone", "blackstone", "shroomlight", "magma_block", "iron_bars", "redstone_lamp"
TOOTH, TIP = "calcite", "calcite_wall"
COLD = "waxed_oxidized_cut_copper"                                # What a soul looks like when it is an ingot
CHAIN = "iron_chain[axis=y]"
SIDE = ("west", "east")


def noise(x, y, z, of):
    return (x * 7 + y * 13 + z * 5 + x * z) % of


def disc(cx, cz, y, inner, outer, block, keep=False, where=None):
    """One ring of a round wall: everything further than `inner` and at most `outer` from the middle."""
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(x - cx, z - cz) <= outer and 0 <= x <= N and 0 <= z <= N and not (keep and d.get(x, y, z)) and (where is None or where(x, z)):
                d.set(x, y, z, block)


def blob(points, block, band=None, every=5, keep=False):
    """A tapering tube through points (x, y, z, radius), with a `band` every few blocks."""
    walked = 0
    for (x1, y1, z1, r1), (x2, y2, z2, r2) in zip(points, points[1:]):
        length = math.dist((x1, y1, z1), (x2, y2, z2))
        steps = max(1, int(length * 2))
        for i in range(steps + 1):
            t = i / steps
            x, y, z, r = (a + (b - a) * t for a, b in ((x1, x2), (y1, y2), (z1, z2), (r1, r2)))
            use = band if band and int(walked + length * t) % every == 0 else block
            for px in range(math.floor(x - r), math.ceil(x + r) + 1):
                for py in range(math.floor(y - r), math.ceil(y + r) + 1):
                    for pz in range(math.floor(z - r), math.ceil(z + r) + 1):
                        if (px - x) ** 2 + (py - y) ** 2 + (pz - z) ** 2 <= r * r + .1 and 0 <= px <= N and 0 <= pz <= N and not (keep and d.get(px, py, pz)):
                            d.set(px, py, pz, use)
        walked += length


def bend(points, steps=6):
    """The same points with a smooth curve through them."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1:i + 3]
        for n in range(steps):
            t = n / steps
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(p0, p1, p2, p3)))
    return out + [points[-1]]


def face(side, plane):
    """Puts blocks on a façade: along it, up, and so many blocks out."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def spike(x, y, z, height=3, block="trim"):
    """A thorn that stands on layer y."""
    d.box(x, y, z, x, y + height - 2, z, block)
    d.set(x, y + height - 1, z, block + "_wall" if block == "trim" else TIP)


def rail(x1, y, z1, x2, z2, block=BARS):
    d.box(x1, y, z1, x2, y, z2, lambda x, y, z: block if d.get(x, y, z) in (None, "air") else None)


def tooth(put, a, y, out, length, up=False):
    """A fang: whole blocks with a thin tip."""
    for i in range(length):
        put(a, y + i if up else y - i, out, TIP if i == length - 1 else TOOTH)


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, N, 0, N, lambda x, y, z: "paving" if min(x, z, N - x, N - z) == 0 else "cobbles" if noise(x, 0, z, 11) else "foundation")

# ------------------------------------------------------------------------------------------------ The casting hall

W, E, NORTH, SOUTH, G, EAVES = 28, 59, 27, 70, 12, 18
ARCH = [18, 20, 22, 24, 25, 26, 27, 28, 29, 30, 30.5, 31, 32, 32, 32.5, 33]
RIBS = (28, 35, 42, 49, 56, 63, 69)


def arch(x):
    """The layer the roof has reached above this x."""
    return ARCH[min(x - W, E - x)]


d.box(W, 0, NORTH, E, 0, SOUTH, lambda x, y, z: "paving_2" if (x - W) % 6 == 0 or z % 7 == 0 else "paving")
for z in range(NORTH, SOUTH + 1):
    for x in range(W, E + 1):
        k = min(x - W, E - x)
        low = math.floor(ARCH[k - 1]) if k else EAVES
        high = ARCH[k]
        inward = "east" if x < C else "west"
        for y in range(low if k > 9 else low + (1 if k else 0), math.floor(high) + 1):
            d.set(x, y, z, "roof")
        if high != int(high):
            d.set(x, math.floor(high) + 1, z, slab("roof"))
        elif k < 10:
            d.set(x, int(high), z, stairs("roof", inward))
    # The spine: a raised ridge with vents, and a vertebra every few blocks
    for x in (41, 46):
        d.box(x, 33, z, x, 35, z, BARS if z % 7 in (2, 3, 4) and 29 < z < 68 else "roof")
    d.box(42, 32, z, 45, 33, z, "air")
    d.box(40, 36, z, 47, 36, z, lambda x, y, z: slab("roof") if x in (40, 47) else "roof")
    for x in (40, 47):
        d.set(x, 33, z, "trim_wall")
    d.box(42, 37, z, 45, 37, z, lambda x, y, z: stairs("roof", "east") if x == 42 else stairs("roof", "west") if x == 45 else "roof")
for z in range(31, 69, 4):
    d.box(43, 38, z, 44, 38, z, "trim")
    d.box(43, 39, z, 44, 40, z, "trim_wall")
    d.box(43, 38, z + 1, 44, 38, z + 1, stairs("trim", "north"))
for x in (W, E):                                                  # Side walls: narrow windows between the ribs
    put = face(SIDE[x == E], x)
    for z in range(NORTH, SOUTH + 1):
        near = min(abs(z - r) for r in RIBS)
        for y in range(1, EAVES):
            put(z, y, 0, "foundation" if y < 3 else "accent" if y in (3, 17) else "wall")
        if near == 3:
            for y in range(5, 11):
                put(z, y, 0, "red_stained_glass_pane")
                put(z, y + (1 if y > 5 else 0), 1, None)
            put(z, 14, 0, BARS)
            put(z, 15, 0, BARS)
        put(z, EAVES, 1, stairs("trim", SIDE[x == W], top=True))
for z in RIBS:                                                    # The ribs, outside and in
    for x in range(W, E + 1):
        y = math.floor(arch(x))
        k = min(x - W, E - x)
        steep = 2 if k < 4 else 1
        if 41 <= x <= 46:
            continue
        d.box(x, y + 1, z, x, y + steep, z, "trim")
        if k in (3, 7):
            d.set(x, y + steep + 1, z, "trim_wall")
            d.set(x, y + steep + 2, z, "trim_wall")
        if NORTH < z < SOUTH and k:
            below = math.floor(ARCH[k - 1])
            d.box(x, below - (2 if k < 4 else 1), z, x, below, z, "accent")
    for x, out in ((W, -1), (E, 1)):
        d.box(x + out, 1, z, x + out, 19, z, "trim")
        d.box(x + 2 * out, 1, z, x + 2 * out, 14, z, "trim")
        d.set(x + 2 * out, 15, z, stairs("trim", SIDE[out < 0]))
        d.box(x + 3 * out, 1, z, x + 3 * out, 6, z, "foundation")
        d.set(x + 3 * out, 7, z, stairs("trim", SIDE[out < 0]))
        spike(x + out, 20, z, 4)
        d.box(x - out, 1, z, x - out, 16, z, "accent")
        d.set(x - out, 17, z, stairs("trim", SIDE[out > 0], top=True))

# The north wall, which the furnace breaks through
d.box(W, 1, NORTH, E, 35, NORTH, lambda x, y, z: ("foundation" if y < 3 else "wall") if y <= arch(x) or 40 < x < 47 else None)

# ------------------------------------------------------------------------------------------------ The Great Furnace

FZ, TOP = 18, 44


def girth(y):
    if y <= 20:
        return 10.2
    return 10.2 - (y - 20) * .17


for y in range(1, TOP + 1):
    r = girth(y)
    ring = y in (1, 2, 13, 20, 28, 36, 43)
    disc(C, FZ, y, 4.3 if y > 13 else -1, r + (.8 if y < 3 else 0), "foundation" if y < 3 else "accent" if ring else "wall")
    if ring and y > 2:
        disc(C, FZ, y, r, r + 1, slab("trim", top=True), keep=True)
disc(C, FZ, 14, -1, 4.4, "lava")                                  # Look down from the top: it never went out
for a in range(12):                                               # Its own ribs
    t = math.tau * (a + .5) / 12
    for y in range(1, TOP + 1):
        r = girth(y) + (1.4 if y < 14 else .9)
        x, z = round(C + r * math.cos(t)), round(FZ + r * math.sin(t))
        d.set(x, y, z, "trim")
    x, z = round(C + (girth(20) + 1.8) * math.cos(t)), round(FZ + (girth(20) + 1.8) * math.sin(t))
    if z < NORTH - 2:
        d.box(x, 18, z, x, 20, z, "trim")
for a in range(12):                                               # Slits that glow all the way up
    t = math.tau * a / 12
    for low in (23, 31, 38):
        for y in range(low, low + 4):
            r = girth(y) - .3
            x, z = round(C + r * math.cos(t)), round(FZ + r * math.sin(t))
            d.set(x, y, z, HOT if (y + a) % 3 else WARM)


def eyes(put, middle, inner, y, pupil=True, glow=HOT, frame="trim"):
    """Two slanted, furious eyes, five wide and four high, under a heavy brow."""
    for s in (-1, 1):
        for n in range(6):
            a = middle + s * (inner + n)
            top = y + (1 if n == 0 else 2 if n < 3 else 3)
            low = y + (0 if n < 4 else 1 if n == 4 else 2)
            for up in range(low, top + 1):
                put(a, up, 0, IRON if pupil and n == 2 else glow)
                put(a, up, 1, None)
            put(a, top + 1, 1, frame)
            put(a, top + 1, 2, frame if n < 5 else None)
            put(a, top + 2, 1, frame)
            put(a, low - 1, 1, frame if n < 5 else None)
        put(middle + s * (inner + 6), y + 4, 1, frame)
        put(middle + s * (inner + 6), y + 5, 1, frame)


# Its face, inside the hall: a muzzle in front of the round shaft
put = face("south", 28)
d.box(35, 1, 26, 52, 22, 28, lambda x, y, z: "foundation" if y < 3 else "wall")
d.box(36, 1, 29, 51, 13, 29, lambda x, y, z: "foundation" if y < 3 else "wall")
d.box(35, 1, 29, 52, 2, 31, "foundation")
for x in range(38, 50):                                           # The mouth
    high = 11 - max(0, 3 - min(x - 38, 49 - x)) // 1
    d.box(x, 1, 21, x, 1, 28, DARK)
    d.box(x, 2, 22, x, 2, 28, "lava")
    d.box(x, 3, 22, x, high, 29, "air")
    d.box(x, 1, 21, x, high, 21, lambda x, y, z: HOT if noise(x, y, z, 4) else WARM)
    d.box(x, high + 1, 22, x, high + 1, 28, WARM)
    put(x, high + 1, 2, "trim")
    put(x, high + 2, 2, "trim" if 40 <= x <= 47 else None)
for x in (37, 50):
    d.box(x, 3, 22, x, 8, 28, lambda x, y, z: WARM if noise(x, y, z, 3) else HOT)
    d.box(x, 3, 30, x, 9, 30, "trim")
for x in (36, 51):
    d.box(x, 3, 30, x, 12, 30, stairs("trim", "east" if x == 36 else "west"))
for x, length in ((38, 5), (40, 3), (42, 2), (45, 2), (47, 3), (49, 5)):
    tooth(put, x, 11 - max(0, 3 - min(x - 38, 49 - x)), 1, length)
for x, length in ((37, 2), (39, 4), (41, 2), (46, 2), (48, 4), (50, 2)):
    tooth(put, x, 3, 2, length, up=True)
for x in (43, 44):                                                # Its tongue, down which everything runs
    d.box(x, 2, 29, x, 2, 30, HOT)
    d.set(x, 2, 31, WARM)
    d.box(x, 1, 32, x, 1, 32, WARM)
eyes(put, 43.5, 1.5, 16)
for x in (42, 45):
    put(x, 14, 0, HOT)
    put(x, 13, 1, None)
put(43, 14, 1, "trim")
put(44, 14, 1, "trim")
for y in range(15, 20):
    for x in (43, 44):
        put(x, y, 1, "trim")
for x in range(36, 52, 3):                                        # Spines from the brow up to the roof
    for y in range(22, math.floor(arch(x)) - 2):
        put(x, y, 0, "trim")

# Its other end: slag runs out over the back
put = face("north", 8)
d.box(37, 1, 7, 50, 12, 10, lambda x, y, z: "foundation" if y < 3 else "wall")
for x in range(39, 49):
    high = 10 - max(0, 2 - min(x - 39, 48 - x))
    d.box(x, 5, 7, x, high, 10, "air")
    d.box(x, 4, 11, x, high, 11, lambda x, y, z: HOT if noise(x, y, z, 4) else WARM)
    d.box(x, 4, 8, x, 4, 10, WARM)
    d.box(x, 5, 9, x, high, 10, lambda x, y, z: HOT if noise(x, y, z, 4) else WARM)
    put(x, high + 1, 2, "trim")
    put(x, 4, 2, "trim")
for x in (38, 49):
    d.box(x, 4, 6, x, 10, 6, "trim")
for x, length in ((39, 3), (41, 2), (46, 2), (48, 3)):
    tooth(put, x, 10 - max(0, 2 - min(x - 39, 48 - x)), 1, length)
for x, length in ((40, 2), (47, 2)):
    tooth(put, x, 5, 1, length, up=True)
for x in range(42, 46):                                           # Hardened drool, still hot
    d.box(x, 1, 6, x, 4 if x in (43, 44) else 3, 6, lambda x, y, z: HOT if noise(x, y, z, 3) == 0 else WARM)
    d.box(x, 0, 5, x, 1 if x in (43, 44) else 0, 5, WARM)
eyes(put, 43.5, 1.5, 14)
d.box(36, -1, 2, 51, -1, 5, DARK)
d.box(37, 0, 2, 50, 0, 5, lambda x, y, z: None if d.get(x, 0, z) == WARM else "lava")
d.box(36, 1, 1, 51, 1, 1, "trim_wall")
for x in (36, 51):
    d.box(x, 1, 2, x, 1, 6, "trim_wall")

# The crown, the platforms and the horns, which are the chimneys
disc(C, FZ, TOP, 4.3, 9.6, "paving_2")
for y, r in ((TOP - 1, 8.4), (TOP - 2, 7.3)):
    disc(C, FZ, y, girth(y), r, "accent" if y == TOP - 1 else "trim", keep=True)
for a in range(16):
    t = math.tau * (a + .5) / 16
    d.set(round(C + 4.4 * math.cos(t)), TOP + 1, round(FZ + 4.4 * math.sin(t)), "trim_wall")
for x in (39, 40):
    d.clear(x, TOP + 1, FZ - 1, x, TOP + 1, FZ + 2)
d.box(39, TOP + 1, FZ, 40, TOP + 1, FZ + 1, slab("trim"))
disc(C, FZ, TOP + 1, 8.8, 9.6, BARS)
for level in (22, 30):
    disc(C, FZ, level, girth(level) - .1, 13.2, "paving_2", keep=True, where=lambda x, z: z <= 25)
    disc(C, FZ, level - 1, girth(level) + .5, girth(level) + 1.6, "trim", keep=True, where=lambda x, z: z <= 25)
    disc(C, FZ, level + 1, 12.4, 13.2, BARS, keep=True, where=lambda x, z: z <= 25)
    d.box(31, level + 1, 25, 56, level + 1, 25, lambda x, y, z: BARS if d.get(x, y - 1, z) and d.get(x, y, z) is None else None)
for s in (-1, 1):
    base = C + s * 6.5
    horn = bend([(base, TOP - 2, FZ - 1, 2.6), (C + s * 9.5, TOP + 3, FZ - 1, 2.5), (C + s * 13, TOP + 7, FZ - 1, 2.1), (C + s * 13.6, TOP + 12, FZ - 1, 1.5), (C + s * 11.4, TOP + 16.5, FZ - 1, .8)])
    blob(horn, "trim", band="accent", every=4)

# ------------------------------------------------------------------------------------------------ The front of the hall

put = face("south", SOUTH)
for x in range(W, E + 1):
    k = min(x - W, E - x)
    for y in range(1, (math.floor(ARCH[k - 1]) if k else 17) + 1 if k < 13 else 36):
        put(x, y, 0, "foundation" if y < 3 else "wall")
    if k < 13:
        for y in range(1, 13):
            put(x, y, 1, "foundation" if y < 3 else "wall")
        put(x, 13, 1, stairs("trim", "north"))
for x in range(37, 51):                                           # The gate is a mouth
    high = 10 - max(0, 2 - min(x - 37, 50 - x))
    d.box(x, 1, 69, x, high, 72, "air")
    for out in (1, 2):
        put(x, high + 1, out, "trim")
        put(x, high + 2, out, "trim")
    put(x, high + 3, 2, stairs("trim", "north"))
    put(x, 13, 1, "trim")
for x in (35, 36, 51, 52):
    d.box(x, 1, 70, x, 12, 72, lambda x, y, z: "foundation" if y < 3 else "trim")
    put(x, 13, 1, "trim")
    put(x, 13, 2, stairs("trim", "north"))
for x, length in ((37, 5), (39, 4), (41, 3), (43, 2), (44, 2), (46, 3), (48, 4), (50, 5)):
    tooth(put, x, 10 - max(0, 2 - min(x - 37, 50 - x)), 1, length)
for x, length, out in ((37, 3, 2), (36, 4, 3), (38, 2, 3), (36, 3, 5), (50, 3, 2), (51, 4, 3), (49, 2, 3), (51, 3, 5)):
    d.set(x, 1, 70 + out, "foundation")
    tooth(put, x, 2, out, length, up=True)
for x in (35, 36, 51, 52):
    d.box(x, 1, 73, x, 1, 76, "foundation")
for s, x in ((-1, 34), (1, 53)):
    d.box(x, 1, 71, x, 1, 74, stairs("trim", "east" if s < 0 else "west"))
d.box(41, 0, 58, 46, 0, 80, lambda x, y, z: "nether_wart_block" if x not in (43, 44) or z < 60 else "red_nether_bricks")
d.box(42, 0, 81, 45, 0, 81, "nether_wart_block")
eyes(put, 43.5, 3.5, 15, glow="orange_stained_glass")
for x in list(range(35, 41)) + list(range(47, 53)):
    for y in range(20, 14, -1):
        if d.get(x, y, 70) == "orange_stained_glass":
            d.set(x, y, 70, HOT)
            break
for y in range(13, 22):                                           # Nose
    for x in (43, 44):
        put(x, y, 1, "trim")
        put(x, y, 2, "trim" if y < 17 else stairs("trim", "north") if y == 17 else None)
for x, side in ((42, "east"), (45, "west")):
    put(x, 13, 2, stairs("trim", side))
    put(x, 14, 2, stairs("trim", side))
    put(x, 15, 1, "trim")
for n in range(32):                                               # Wrinkles run from the brow to the roof
    x = W + n
    if n % 4 == 1 and 8 < n < 24 or n in (5, 26):
        for y in range(23, math.floor(arch(x)) + 1):
            put(x, y, 1, "trim")
for x in range(38, 50):                                           # A grate in the forehead
    for y in range(24, 36):
        r = math.hypot(x - C, y - 28.5)
        if r <= 3.2:
            put(x, y, 0, BARS)
            put(x, y, 1, None)
        elif r <= 4.4:
            put(x, y, 1, "trim")
for s in (-1, 1):
    horn = bend([(C + s * 12.5, 18, 71, 2.3), (C + s * 17.5, 20.5, 72.5, 2.2), (C + s * 22, 25, 74, 1.8), (C + s * 23, 31, 74.5, 1.2), (C + s * 20.5, 36, 74.5, .6)])
    blob(horn, "trim", band="accent", every=4)

# ------------------------------------------------------------------------------------------------ Gantries, stairs and the crane

d.box(29, G, 59, 58, G, 69, "floor")                              # The floor of the offices
d.box(29, G - 1, 59, 58, G - 1, 59, "accent")
for x1, x2, edge in ((29, 32, 33), (55, 58, 54)):
    d.box(x1, G, 28, x2, G, 58, lambda x, y, z: "paving" if d.get(x, y, z) is None else None)
    d.box(edge, G, 28, edge, G, 58, "trim_slab[type=top]")
    d.box(edge, G + 1, 28, edge, G + 1, 58, BARS)
    for z in RIBS[1:-2]:
        d.set(edge, G - 1, z, stairs("trim", "west" if edge < C else "east", top=True))
        for x in range(x1, x2 + 1):
            if d.get(x, G - 1, z) is None:
                d.set(x, G - 1, z, "accent")
    for z in range(31, 58, 7):
        d.set(edge, G + 2, z, LAMP)
        d.set(edge, G + 1, z, "trim_wall")
for x in (35, 52):                                                # Stair halls on both sides of the gate
    d.box(x, 1, 60, x, G - 1, 69, lambda x, y, z: "foundation" if y < 3 else "wall")
    for z in (62, 63):
        d.box(x, 1, z, x, 3, z, "air")
    d.box(x, 4, 61, x, 4, 64, "trim")
for x in (30, 56):
    d.flight(x, 1, 68, "north", G, width=2, material="trim", under="foundation")
    inner = 32 if x == 30 else 55
    d.box(inner, G + 1, 57, inner, G + 1, 68, lambda x, y, z: BARS if z > 58 and z not in (62, 63, 64) or z == 58 else None)
d.box(43, G - 1, 60, 44, G - 1, 69, "accent")                     # Beams over the gate passage
for z in (62, 66):
    d.box(36, G - 1, z, 51, G - 1, z, "accent")
    for x in (39, 48):
        d.set(x, G - 2, z, "soul_lantern[hanging=true]")
for x in (30, 57):                                                # The crane: rails, two girders, a trolley
    d.box(x, 17, 28, x, 17, 58, "trim")
    d.box(x, 18, 28, x, 18, 58, "polished_blackstone_slab[type=bottom]")
    d.box(x, 18, 45, x, 19, 52, IRON)
for z in (46, 51):
    d.box(30, 19, z, 57, 19, z, IRON)
    d.box(30, 20, z, 57, 20, z, lambda x, y, z: BARS if x % 2 else "polished_blackstone_wall")
    for x in (40, 47):
        d.box(x, 12, z, x, 18, z, CHAIN)
d.box(39, 20, 45, 48, 21, 52, IRON)
d.box(41, 22, 47, 46, 22, 50, "accent")
d.box(43, 23, 48, 44, 24, 49, "polished_blackstone_wall")
bowl = {3: 1.2, 4: 2.5, 5: 3.3, 6: 3.9, 7: 4.2, 8: 4.4, 9: 4.4, 10: 4.4, 11: 4.7}
for y, r in bowl.items():
    disc(C, 48.5, y, -1 if y < 9 else r - 1.3, r, "gilded_blackstone" if y in (7, 11) else IRON)
disc(C, 48.5, 9, -1, 3.1, "lava")
disc(C, 48.5, 8, -1, 3.1, DARK)
for x in (38, 48):
    d.box(x, 8, 48, x + 1, 9, 49, lambda x, y, z: "accent" if x in (38, 49) or d.get(x, y, z) is None else None)
for z in (44, 53):                                                # Lips to pour from
    d.box(43, 10, z, 44, 10, z, stairs("polished_blackstone", "south" if z == 44 else "north", top=True))

# ------------------------------------------------------------------------------------------------ The twins

TWINS = ((38.5, 48), (52.5, 43))
TX = 22


def slim(y):
    return 6.2 if y <= 13 else 6.2 - (y - 13) * .28 if y <= 25 else 2.8


for cz, top in TWINS:
    for y in range(1, top + 1):
        r = slim(y) + (.8 if y in (top - 1, top - 2) else 0)
        ring = y in (13, 20, 25, 32, 39) or y == top - 2
        where = (lambda x, z: x <= W) if y <= 22 else None
        disc(TX, cz, y, -1 if y < 23 else r - 1.5, r + (.7 if y < 3 else 0), "foundation" if y < 3 else "accent" if ring else "wall", where=where)
        if ring and y < top - 2:
            disc(TX, cz, y, r, r + .9, slab("trim", top=True), keep=True, where=lambda x, z: x < W - 1)
    for a in range(8):
        t = math.tau * (a + .5) / 8
        for y in range(1, top - 2):
            r = slim(y) + .9
            x, z = round(TX + r * math.cos(t)), round(cz + r * math.sin(t))
            if x < W and (y < 25 or a % 2 == 0):
                d.set(x, y, z, "trim")
        for y, h in ((14, 3), (26, 2), (33, 2)):
            r = slim(y) + 1.8
            x, z = round(TX + r * math.cos(t)), round(cz + r * math.sin(t))
            if x < W - 1 and (y < 25 or a % 2 == 0):
                d.set(x, y, z, "trim")
                spike(x, y + 1, z, h)
        x, z = round(TX + 3.3 * math.cos(t)), round(cz + 3.3 * math.sin(t))
        d.set(x, top, z, "trim")
        spike(x, top + 1, z, 3 + a % 2)
    z1, z2 = int(cz - 2.5), int(cz + 2.5)
    put = face("east", W)
    d.box(27, 1, z1 - 1, 29, 11, z2 + 1, lambda x, y, z: "foundation" if y < 3 else "wall")
    d.box(30, 1, z1 - 1, 30, 2, z2 + 1, "foundation")
    for z in range(z1, z2 + 1):
        high = 7 - (z in (z1, z2))
        d.box(23, 3, z, 29, high, z, "air")
        d.box(23, 2, z, 27, 2, z, "lava")
        d.box(23, 1, z, 28, 1, z, DARK)
        d.box(28, 2, z, 28, 2, z, "foundation")
        d.box(22, 2, z, 22, high, z, lambda x, y, z: HOT if noise(x, y, z, 3) else WARM)
        put(z, high + 1, 2, "trim")
    for z in (z1 - 1, z2 + 1):
        d.box(30, 3, z, 30, 7, z, "trim")
    for z, length in ((z1, 3), (z1 + 1, 2), (z2 - 1, 2), (z2, 3)):
        tooth(put, z, 7 - (z in (z1, z2)), 1, length)
    for z in (z1, z2):
        tooth(put, z, 3, 2, 2, up=True)
    for s in (-1, 1):
        for n, (low, high) in enumerate(((9, 9), (9, 10), (10, 10))):
            a = cz + s * (1.5 + n)
            for y in range(low, high + 1):
                put(int(a), y, 1, HOT)
            put(int(a), high + 1, 1, "trim")
            put(int(a), high + 1, 2, "trim")
    for z in (int(cz - .5), int(cz + .5)):
        put(z, 9, 2, "trim")
        put(z, 10, 2, "trim")
        d.set(28, 2, z, HOT)
        d.set(29, 2, z, WARM)
        d.set(30, 2, z, WARM)
        d.set(31, 1, z, WARM)

# ------------------------------------------------------------------------------------------------ The casting floor


def channel(x1, z1, x2, z2, edges=True):
    """Lava in the floor, with a kerb that nobody trips over."""
    d.box(x1, -1, z1, x2, -1, z2, DARK)
    d.box(x1, 0, z1, x2, 0, z2, "lava")


def kerbs():
    for (x, y, z), block in list(d.blocks.items()):
        if block == "lava" and y == 0 and W < x < E and NORTH < z < SOUTH:
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if d.get(x + a, 0, z + b) != "lava" and d.get(x + a, 1, z + b) is None:
                        d.set(x + a, 1, z + b, "polished_blackstone_wall")


channel(42, 33, 45, 44)
for x in range(38, 50):
    for z in range(43, 55):
        if math.hypot(x - C, z - 48.5) <= 4.6:
            channel(x, z, x, z)
channel(32, 38, 41, 39)
channel(32, 52, 39, 53)
channel(38, 50, 39, 53)
channel(46, 38, 48, 39)                                           # To the moulds
kerbs()
for x1, z1, x2, z2, side in ((41, 34, 46, 36, "x"), (34, 37, 36, 40, "z"), (34, 51, 36, 54, "z")):   # Humpbacked bridges
    d.box(x1, 1, z1, x2, 1, z2, "paving")
    if side == "x":
        d.box(x1 - 1, 1, z1, x1 - 1, 1, z2, stairs("trim", "east"))
        d.box(x2 + 1, 1, z1, x2 + 1, 1, z2, stairs("trim", "west"))
        for z in (z1 - 1, z2 + 1):
            d.box(x1, 2, z, x2, 2, z, BARS)
            d.box(x1, 1, z, x2, 1, z, lambda x, y, z: d.get(x, y, z) or slab("trim", top=True))
    else:
        d.box(x1, 1, z1 - 1, x2, 1, z1 - 1, stairs("trim", "south"))
        d.box(x1, 1, z2 + 1, x2, 1, z2 + 1, stairs("trim", "north"))
        for x in (x1 - 1, x2 + 1):
            d.box(x, 2, z1, x, 2, z2, BARS)
            d.box(x, 1, z1, x, 1, z2, lambda x, y, z: d.get(x, y, z) or slab("trim", top=True))

# The moulds, each row cooler than the one before it
HEAT = ["lava", HOT, WARM, "waxed_weathered_cut_copper", COLD]
for bed, z in enumerate((31, 37, 43)):
    d.box(49, 1, z, 54, 1, z + 4, DARK)
    for i, x in enumerate(range(49, 55)):
        for j, zz in enumerate((z + 1, z + 3)):
            heat = min(4, max(0, i + j - 1 + (2 - bed)))
            if x < 54:
                d.set(x, 1, zz, HEAT[heat] if heat else HOT)
    for x in (49, 54):
        for zz in (z, z + 2, z + 4):
            d.set(x, 1, zz, "trim")
d.box(47, 1, 41, 48, 1, 41, IRON)

# A ladle that is being mended. Somebody sleeps in it
for y, r in ((2, 2.0), (3, 2.4), (4, 2.6), (5, 2.6)):
    disc(51.5, 53.5, y, -1 if y == 2 else r - 1.1, r, IRON if y < 5 else "gilded_blackstone", where=lambda x, z: not (y > 2 and x < 50 and z in (53, 54)))
d.box(50, 1, 52, 53, 1, 55, "accent")
d.set(49, 1, 53, stairs("trim", "east"))
d.set(49, 1, 54, stairs("trim", "east"))
d.set(49, 2, 53, slab("trim"))
d.set(49, 2, 54, slab("trim"))
d.set(52, 3, 52, "red_nether_brick_slab[type=bottom]")
d.set(53, 3, 53, "red_nether_brick_slab[type=bottom]")
d.set(52, 3, 55, "candle[candles=3,lit=true]")
d.loot(53, 3, 54, "home", "west")

# ------------------------------------------------------------------------------------------------ The director's offices, behind the eyes

for x in range(33, 55):
    d.box(x, G + 1, 59, x, 19, 59, "accent" if (x - 33) % 7 == 0 or x in (41, 46) else lambda x, y, z: "gray_stained_glass_pane" if 14 <= y <= 17 else "polished_blackstone_bricks")
d.box(43, G + 1, 59, 44, G + 3, 59, "air")
for x in (33, 54):
    d.box(x, G + 1, 60, x, 19, 69, "polished_blackstone_bricks")
    d.box(x, G + 1, 63, x, G + 3, 63, "air")
for x in (41, 46):
    d.box(x, G + 1, 60, x, 19, 69, lambda x, y, z: "crimson_planks" if y in (13, 14, 19) else "red_nether_bricks" if y == 15 else "smooth_quartz")
    d.box(x, G + 1, 61, x, G + 2, 61, "air")
d.box(29, 20, 60, 58, 20, 69, lambda x, y, z: "floor" if 32 < x < 55 else None)
d.box(32, 20, 59, 55, 20, 59, "accent")
d.box(33, 21, 59, 54, 21, 59, BARS)
for x in (33, 54):
    d.box(x, 21, 60, x, 21, 69, BARS)
d.flight(45, G + 1, 62, "south", 8, material="wood", under="wood")
for z in (62, 67):
    for x in (37, 50):
        d.set(x, 19, z, LAMP)
# The front room: a bench to wait on, and the coffee, which has been hot for four hundred years
d.box(42, G, 60, 45, G, 69, "polished_blackstone")
d.set(42, 13, 68, "lava_cauldron")
d.set(42, 13, 69, IRON)
d.set(42, 14, 69, "brewing_stand")
d.set(43, 13, 69, "polished_blackstone_slab[type=top]")
d.set(43, 14, 69, "decorated_pot")
d.box(42, 13, 64, 42, 13, 66, stairs("wood", "west"))
d.set(44, 13, 66, "chiseled_bookshelf[facing=west]")
# West: the clerks, elbow to elbow
for z in (62, 65):
    for x in (35, 37, 39):
        d.set(x, 13, z, "wood_slab[type=top]")
        d.set(x, 14, z, "candle[candles=2,lit=true]" if x == 37 else "wood_pressure_plate")
        d.set(x, 13, z + 1, stairs("wood", "south"))
d.box(34, 13, 68, 40, 13, 68, lambda x, y, z: "chiseled_bookshelf[facing=north]" if x % 3 else "barrel[facing=up]")
d.loot(40, 13, 66, "office", "west")
d.set(34, 13, 60, "lectern[facing=east]")
# East: the director, with a desk that makes visitors feel small
d.box(47, G, 60, 53, G, 69, "polished_basalt")
d.box(48, 13, 64, 52, 13, 64, "gilded_blackstone")
d.box(49, 13, 64, 51, 13, 64, "polished_blackstone_slab[type=top]")
d.set(48, 14, 64, "skeleton_skull[rotation=8]")
d.set(52, 14, 64, "candle[candles=4,lit=true]")
d.set(50, 14, 64, "wood_pressure_plate")
d.set(50, 13, 66, "red_nether_brick_stairs[facing=south,half=bottom]")
for x in (49, 51):
    d.box(x, 13, 66, x, 14, 67, "red_nether_bricks")
    d.set(x, 15, 67, TIP)
d.box(50, 13, 67, 50, 15, 67, "red_nether_bricks")
d.set(50, 16, 67, TIP)
d.set(48, 13, 61, "warped_fungus")                                # The only plant in the building
d.set(48, 12, 61, "warped_nylium")
d.box(53, 13, 66, 53, 15, 68, "chiseled_bookshelf[facing=west]")
d.loot(53, 13, 61, "office", "west")
# His pulpit, over the crucible
d.box(41, G, 56, 46, G, 58, "accent")
d.box(42, G, 55, 45, G, 55, "accent")
d.box(42, G - 1, 57, 45, G - 1, 58, "trim")
d.box(42, G - 1, 56, 45, G - 1, 56, stairs("trim", "south", top=True))
for x, z in [(41, z) for z in (56, 57, 58)] + [(46, z) for z in (56, 57, 58)] + [(x, 55) for x in range(42, 46)] + [(41, 56), (46, 56)]:
    d.set(x, G + 1, z, "trim_wall")
d.set(43, G + 1, 56, "lectern[facing=south]")
d.set(44, G + 1, 56, "bell[attachment=floor,facing=north]")

# A plank from the brain to the crane, for whoever dares
d.box(43, 20, 53, 44, 20, 58, "wood")
for x in (42, 45):
    d.box(x, 20, 53, x, 20, 58, slab("trim", top=True))
    d.box(x, 21, 53, x, 21, 58, BARS)
d.clear(43, 21, 59, 44, 21, 59)
d.set(43, 21, 53, stairs("wood", "north"))
d.set(44, 21, 53, stairs("wood", "north"))

# The brain: every contract ever signed, and what burns behind the forehead
for x in (36, 39, 48, 51):
    for z in range(61, 68):
        if z != 64:
            d.box(x, 21, z, x, 23, z, f"chiseled_bookshelf[facing={'west' if x in (39, 51) else 'east'}]")
            d.set(x, 24, z, "wood_slab[type=bottom]")
d.box(43, 21, 68, 44, 25, 68, "trim")
d.box(43, 26, 68, 44, 30, 68, "sea_lantern")
for x in (42, 45):
    d.box(x, 26, 68, x, 30, 68, stairs("trim", "east" if x == 42 else "west"))
d.set(43, 21, 62, "lectern[facing=north]")
d.loot(34, 21, 68, "treasure", "north")
d.loot(53, 21, 68, "books", "north")
d.set(34, 21, 61, "cobweb")

# ------------------------------------------------------------------------------------------------ The stair tower

SX, SZ = 55, 10                                                   # Eight wide; two steps and a landing on every side
d.walls(SX, 1, SZ, SX + 7, 47, SZ + 7, lambda x, y, z: "foundation" if y < 3 else "accent" if y % 11 == 1 else "wall")
d.box(SX, 0, SZ, SX + 7, 0, SZ + 7, "paving_2")
d.box(SX + 3, 1, SZ + 3, SX + 4, 46, SZ + 4, "polished_blackstone_bricks")
LANDINGS = [(SX + 5, SZ + 1), (SX + 5, SZ + 5), (SX + 1, SZ + 5), (SX + 1, SZ + 1)]
FLIGHTS = [(SX + 5, SZ + 3, "south", 1, 0), (SX + 4, SZ + 5, "west", 0, 1), (SX + 1, SZ + 4, "north", 1, 0), (SX + 3, SZ + 1, "east", 0, 1)]
for i in range(23):
    x, z = LANDINGS[i % 4]
    if i:
        d.box(x, 2 * i, z, x + 1, 2 * i, z + 1, "paving")
    if i < 22:
        x, z, way, wide_x, wide_z = FLIGHTS[i % 4]
        dx, dz = SIDES[way]
        for n in range(2):
            d.box(x + dx * n, 2 * i + 1 + n, z + dz * n, x + dx * n + wide_x, 2 * i + 1 + n, z + dz * n + wide_z, stairs("trim", way))
    if i % 4 == 1:
        d.set(SX + 3, 2 * i + 3, SZ + 2, "soul_wall_torch[facing=north]")
d.box(SX, 47, SZ, SX + 7, 47, SZ + 7, "roof")
for x in (SX, SX + 7):                                            # Corner posts, slits, and thorns on top
    for z in (SZ, SZ + 7):
        out_x, out_z = (-1 if x == SX else 1), (-1 if z == SZ else 1)
        d.box(x, 1, z, x, 49, z, "trim")
        spike(x, 50, z, 4)
for y in range(6, 44, 8):
    for a in (3, 4):
        for side, plane in (("north", SZ), ("east", SX + 7), ("south", SZ + 7), ("west", SX)):
            put = face(side, plane)
            along = (SX if side in ("north", "south") else SZ) + a
            if d.get(SX - 1, y, SZ + a) is None or side != "west":
                put(along, y, 0, BARS)
                put(along, y + 1, 0, BARS)
                put(along, y + 2, 1, slab("trim"))
                put(along, y - 1, 1, slab("trim", top=True))
d.hip_roof(SX + 1, SZ + 1, SX + 6, SZ + 6, 48)
for side, plane in (("north", SZ), ("east", SX + 7), ("south", SZ + 7), ("west", SX)):
    put = face(side, plane)
    for a in range(8):
        put((SX if side in ("north", "south") else SZ) + a, 46, 1, slab("trim", top=True))
d.box(SX + 7, 1, SZ + 1, SX + 7, 3, SZ + 2, "air")                # Doors: the yard, the hall, the platforms
d.box(SX + 7, 4, SZ, SX + 7, 4, SZ + 3, "trim")
d.box(SX + 1, G + 1, SZ + 7, SX + 2, G + 3, SZ + 7, "air")
d.box(55, G, SZ + 8, 58, G, NORTH - 1, "paving")
for x in (55, 58):
    d.box(x, G + 1, SZ + 8, x, G + 1, NORTH - 1, BARS)
    d.box(x, G - 1, SZ + 8, x, G - 1, NORTH - 1, "trim")
    d.box(x, 1, 22, x, G - 2, 22, "trim")
    d.set(x, G - 2, 21, stairs("trim", "south", top=True))
    d.set(x, G - 2, 23, stairs("trim", "north", top=True))
d.box(56, G + 1, NORTH, 57, G + 3, NORTH, "air")
d.box(56, 1, NORTH, 57, 3, NORTH, "air")
d.box(55, 4, NORTH - 1, 58, 4, NORTH - 1, "trim")
for level, z, x in ((22, SZ + 1, 51), (30, SZ + 1, 49), (TOP, SZ + 5, 51)):
    d.box(SX, level + 1, z, SX, level + 3, z + 1, "air")
    d.box(x, level, z, SX - 1, level, z + 1, "paving_2")
    d.clear(x, level + 1, z, SX - 1, level + 3, z + 1)
    for zz in (z - 1, z + 2):
        rail(x + 2, level + 1, zz, SX - 1, zz)
        d.box(x + 2, level, zz, SX - 1, level, zz, lambda x, y, z: slab("trim", top=True) if d.get(x, y, z) is None else None)
d.loot(41, TOP + 1, 25, "tools", "north")

# ------------------------------------------------------------------------------------------------ Bunkers of soul sand

LOFT = 15
BAYS = ((4, 10), (12, 18), (20, 25))
for z in (3, 11, 19, 26):
    for x in range(2, 19):
        d.box(x, 1, z, x, 14 if x < 11 else 14 - (x - 10) * 3 // 2, z, "foundation")
        if x >= 11:
            d.set(x, 15 - (x - 10) * 3 // 2, z, stairs("trim", "west"))
    d.box(19, 1, z, 19, 4, z, "trim")
    if z != 26:
        spike(19, 5, z, 3)
d.box(2, 1, 3, 2, 14, 28, lambda x, y, z: "foundation" if y < 6 else "wall")
for z in (3, 11, 19, 28):
    d.box(1, 1, z, 1, 12, z, "trim")
    d.set(1, 13, z, stairs("trim", "east"))
for z in (7, 15, 23):                                             # Slots to look in from the street
    d.box(2, 8, z - 1, 2, 11, z + 1, BARS)
    d.box(1, 12, z - 1, 1, 12, z + 1, slab("trim"))
    d.box(1, 7, z - 1, 1, 7, z + 1, slab("trim", top=True))
for i, (z1, z2) in enumerate(BAYS):
    middle = (z1 + z2) / 2
    for x in range(3, 20):
        for z in range(z1, z2 + 1):
            h = (11.5, 8, 10)[i] - (x - 3) * (.75, .6, .62)[i] - abs(z - middle) * .45 + (noise(x, 1, z, 7) - 3) * .16
            if h >= .5:
                d.box(x, 1, z, x, max(1, round(h)), z, lambda x, y, z: "soul_soil" if noise(x, y, z, 5) == 0 else "soul_sand")
            d.set(x, 0, z, "soul_soil")
d.set(15, 3, 22, "skeleton_skull[rotation=5]")
d.box(1, LOFT, 2, 11, LOFT, 29, "floor")
d.walls(1, LOFT - 1, 2, 11, LOFT, 29, lambda x, y, z: "trim" if y == LOFT else "accent" if d.get(x, y, z) is None else None)
d.walls(2, LOFT + 1, 3, 10, LOFT + 5, 28, lambda x, y, z: "accent" if (z - 3) % 5 == 0 or y == LOFT + 5 or x in (2, 10) and z in (3, 28) else BARS if y in (LOFT + 2, LOFT + 3) else "wall")
for x in (2, 10):
    d.box(x, LOFT + 6, 4, x, LOFT + 7, 27, "wall")
d.box(10, LOFT + 1, 20, 10, LOFT + 5, 23, "air")                  # The gullet leaves here
ridge = d.gable_roof(0, 1, 12, 30, LOFT + 6, ridge="z")
for z in range(3, 30, 5):
    spike(6, ridge + 1, z, 3)
    for x in (0, 12):
        d.set(x, LOFT + 5, z, stairs("trim", "east" if x == 0 else "west", top=True))
d.box(4, 1, 27, 17, 1, 28, "foundation")
d.flight(17, 1, 28, "west", LOFT, width=2, material="trim", under="foundation")
for x in range(4, 18):
    y = 18 - x
    d.box(x, 1, 27, x, max(1, y - 1), 27, "foundation")
    d.box(x, y + 1 if y > 1 else 2, 29, x, y + 1 if y > 1 else 2, 29, None)
d.box(3, LOFT, 3, 9, LOFT, 26, "floor")
for z1, z2 in BAYS:                                               # Hoppers over each bay
    z = (z1 + z2) // 2
    d.box(7, LOFT, z, 8, LOFT, z + 1, "iron_trapdoor[facing=north,half=top,open=false]")
    d.set(9, LOFT + 1, z, "lever[face=floor,facing=north]")
for x in (3, 4):                                                  # Rollers that grind them fine
    d.box(x, LOFT + 1, 16, x, LOFT + 1, 19, "polished_basalt[axis=z]")
    d.box(x, LOFT + 2, 17, x, LOFT + 2, 18, "grindstone[face=floor,facing=east]")
d.box(3, LOFT + 1, 5, 3, LOFT + 1, 8, "wood_slab[type=top]")      # The sorting table: sinners left, others left as well
d.set(3, LOFT + 2, 5, "skeleton_skull[rotation=12]")
d.set(3, LOFT + 2, 7, "candle[candles=3,lit=true]")
for z in (5, 7):
    d.set(4, LOFT + 1, z, stairs("wood", "east"))
d.box(3, LOFT + 1, 10, 3, LOFT + 1, 12, "barrel[facing=up]")
d.box(3, LOFT + 2, 11, 3, LOFT + 2, 11, "barrel[facing=east]")
d.loot(3, LOFT + 1, 25, "tools", "east")

# The gullet: belt and stairs inside a row of ribs, all the way to the furnace top
d.flight(5, LOFT + 1, 22, "east", TOP - LOFT, width=2, material="trim", under="accent")
for x in range(5, 34):
    y = LOFT + 1 + x - 5
    for z in (20, 21):
        d.clear(x, y + 1, z, x, y + 4, z)
        d.set(x, y, z, "polished_basalt[axis=x]")
        d.set(x, y - 1, z, "accent" if x > 5 else None)
        if (x + z) % 4 == 0:
            d.set(x, y + 1, z, "soul_sand")
    if x > 11:
        for z in (19, 24):
            d.box(x, y - 2, z, x, y, z, "trim")
            d.set(x, y + 1, z, stairs("trim", "east") if x % 4 else "trim")
    if x % 4 == 0 and x > 10:                                     # Ribs
        for z in (19, 24):
            d.box(x, y + 2, z, x, y + 4, z, "trim")
            d.set(x, y + 5, z, stairs("trim", "south" if z == 19 else "north"))
        for z in (20, 23):
            d.set(x, y + 5, z, "trim")
            d.set(x, y + 6, z, stairs("trim", "south" if z == 20 else "north"))
        d.box(x, y + 6, 21, x, y + 6, 22, "trim")
        d.box(x, y + 7, 21, x, y + 8, 22, "trim_wall")
    if x > 11:
        d.box(x, y + 6, 21, x, y + 6, 22, "trim")
        d.box(x, y + 5, 21, x, y + 5, 22, lambda x, y, z: "trim" if d.get(x, y, z) is None else None)
d.box(33, TOP, 19, 37, TOP, 24, lambda x, y, z: "paving_2" if d.get(x, y, z) is None else None)
d.clear(34, TOP + 1, 20, 38, TOP + 3, 23)
for x in (18, 26):
    for z in (19, 24):
        d.box(x, 1, z, x, LOFT + x - 7, z, "trim")
        d.box(x, 1, z, x, 2, z, "foundation")
    for y in range(6, LOFT + x - 8, 8):
        d.box(x, y, 20, x, y, 23, "trim")
        d.set(x, y - 1, 20, stairs("trim", "north", top=True))
        d.set(x, y - 1, 23, stairs("trim", "south", top=True))
# Stairs from the yard to the western gantry
d.box(29, G, 24, 33, G, 26, "paving")
d.flight(18, 1, 25, "east", G, width=2, material="trim", under="foundation")
rail(29, G + 1, 24, 33, 24)
rail(33, G + 1, 24, 33, 26)
d.box(33, 1, 24, 33, G - 1, 24, "trim")
d.box(30, G + 1, NORTH, 31, G + 3, NORTH, "air")
d.box(30, 1, NORTH, 31, 3, NORTH, "air")
d.box(29, 4, NORTH - 1, 32, 4, NORTH - 1, "trim")

# ------------------------------------------------------------------------------------------------ Bellows and the treadwheel


def bellows(z1, high):
    """Two boards and a leather bag between them, the snout in the furnace. `high` is where the open end has got to."""
    z2 = z1 + 5
    for x in range(3, 15):
        top = round(5 + (high - 5) * (14 - x) / 11)
        narrow = max(0, (x - 10) // 2)
        a, b = z1 + narrow, z2 - narrow
        d.box(x, 3, a, x, 3, b, "wood")
        for y in range(4, top):
            fold = y % 2
            for z in range(a + 1 - fold, b + fold):
                if x > 3 or fold:
                    d.set(x, y, z, "nether_wart_block" if fold else "red_nether_bricks")
        d.box(x, top, a, x, top, b, "wood")
        for z in (a, b, (a + b) // 2):
            if x % 3 == 0:
                d.set(x, top + 1, z, slab("trim"))
        if x in (4, 9):
            for z in (a, b):
                d.box(x, 1, z, x, 2, z, "trim")
    blob([(14, 4, z1 + 2.5, 1.5), (17, 3.5, z1 + 2.5, 1.1)], IRON, keep=True)
    return high


HX, HY = 9, 8                                                     # The wheel: whoever walks in it blows the fire
for z1, high in ((36, 13), (50, 7)):
    bellows(z1, high)
    d.box(4, high + 1, z1 + 2, 5, high + 1, z1 + 3, IRON)
    d.box(4, high + 2, z1 + 2, 4, 16, z1 + 2, CHAIN)
for x in range(HX - 7, HX + 8):
    for y in range(1, HY + 8):
        r = math.hypot(x - HX, y - HY)
        for z in range(43, 49):
            if 5.4 < r <= 6.5:
                d.set(x, y, z, "trim" if z in (43, 48) or (x + y) % 3 == 0 else "wood")
for a in range(8):
    t = math.tau * (a + .5) / 8
    for z in (43, 48):
        d.line(round(HX + 1.2 * math.cos(t)), round(HY + 1.2 * math.sin(t)), z, round(HX + 5.4 * math.cos(t)), round(HY + 5.4 * math.sin(t)), z, "wood_beam[axis=y]")
d.box(HX, HY, 42, HX, HY, 49, "polished_basalt[axis=z]")
for z in (43, 48):
    d.box(HX - 1, HY - 1, z, HX + 1, HY + 1, z, "accent")
for x in (HX - 2, HX - 1, HX + 1, HX + 2):                        # The way in
    d.clear(x, 3, 48, x, 5, 48)
d.clear(HX, 3, 48, HX, 4, 48)
d.box(HX - 2, 2, 48, HX + 2, 2, 48, "trim")
d.box(HX - 2, 1, 49, HX + 2, 1, 49, lambda x, y, z: stairs("trim", "north"))
for x in (4, 14):                                                 # A-frame and rocking beam
    d.box(x, 1, 42, x, 17, 42, "trim")
for z in (42, 49):
    d.line(HX, HY + 1, z, HX, 16, z, "trim")
    d.line(HX - 5, 1, z, HX, HY, z, lambda x, y, z: "trim" if d.get(x, y, z) is None else None)
    d.line(HX + 5, 1, z, HX, HY, z, lambda x, y, z: "trim" if d.get(x, y, z) is None else None)
d.clear(14, 9, 42, 14, 17, 42)
d.clear(4, 14, 42, 4, 17, 42)
d.box(HX, 16, 42, HX, 16, 49, "accent")
d.box(HX, 17, 36, HX, 17, 55, "wood_beam[axis=z]")
for z in (38, 52):
    d.box(4, 17, z, HX, 17, z, "wood_beam[axis=x]")
d.box(HX, 18, 44, HX, 18, 47, "trim")
spike(HX, 19, 45, 3)
spike(HX, 19, 46, 3)
d.set(HX, 3, 46, "skeleton_skull[rotation=3]")
d.set(1, 1, 45, "trim")
d.box(1, 0, 34, 15, 0, 57, lambda x, y, z: "soul_soil" if noise(x, y, z, 9) < 2 else "foundation")

# ------------------------------------------------------------------------------------------------ The cages, and the canteen under them

QX1, QX2, QZ1, QZ2 = 64, 84, 3, 20
POSTS = (64, 69, 74, 79, 84)
DECKS = (6, 12, 18, 24)
d.box(QX1, 0, QZ1, QX2, 0, QZ2, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "polished_basalt[axis=y]")
d.walls(QX1, 1, QZ1, QX2, 5, QZ2, lambda x, y, z: "foundation" if y < 2 else "wall")
for deck in DECKS:
    whole = deck in (6, 24)
    d.box(QX1, deck, QZ1 if whole else 9, QX2, deck, QZ2 if whole else 14, "paving" if deck != 24 else "accent")
    for x in POSTS:
        d.box(x, deck, QZ1 - 1, x, deck, QZ2 + 1, "trim")
    for z in (QZ1, QZ2):
        d.box(QX1, deck, z, QX2, deck, z, "trim")
for x in POSTS:
    for z, side in ((QZ1, "south"), (QZ2, "north")):
        d.box(x, 1, z, x, 24, z, "trim")
        out = -1 if z == QZ1 else 1
        d.box(x, 1, z + out, x, 9, z + out, "trim")
        d.set(x, 10, z + out, stairs("trim", side))
        for deck in DECKS[1:]:
            d.set(x, deck - 1, z + out, stairs("trim", side, top=True))
        spike(x, 25, z + out, 4)
for z in (8, 15):
    for x in (QX1, QX2):
        d.box(x, 1, z, x, 24, z, "trim")
for z, side in ((QZ1, "north"), (QZ2, "south")):                  # Barred windows between the posts
    put = face(side, z)
    for x in POSTS[:-1]:
        for a in (x + 2, x + 3):
            put(a, 3, 0, BARS)
            put(a, 4, 0, BARS)
        put(x + 2, 5, 1, stairs("trim", opposite(side), top=True))
        put(x + 3, 5, 1, stairs("trim", opposite(side), top=True))
for x, side in ((QX1, "west"), (QX2, "east")):
    put = face(side, x)
    for z in (5, 6, 17, 18):
        put(z, 3, 0, BARS)
        put(z, 4, 0, BARS)
    for z in range(9, 15):
        for deck in DECKS[:3]:
            put(z, deck + 1, 0, BARS)
ridge = d.gable_roof(QX1 - 1, QZ1 - 1, QX2 + 1, QZ2 + 1, 25, gable="wall")
for x in POSTS:
    spike(x, ridge + 1, 11, 3)
    for z, out in ((QZ1 - 1, 0), (QZ2 + 1, 0)):
        spike(x, 25, z, 4)
for x in (QX1, QX2):                                              # Owl holes in the gables
    d.box(x, 28, 10, x, 31, 13, BARS)
for x in (QX1, QX2):                                              # Way in at both ends
    d.box(x, 1, 11, x, 3, 12, "air")
    d.box(x, 4, 10, x, 4, 13, "trim")

AT_HOME = [
    [(0, 1, 0, "iron_chain[axis=x]"), (1, 1, 0, "iron_chain[axis=x]"), (0, 1, 1, "iron_chain[axis=z]"), (1, 1, 1, "skeleton_skull[rotation=9]")],
    [(0, 1, 0, "wood_slab[type=bottom]"), (0, 1, 1, "wood_slab[type=bottom]"), (1, 1, 0, "candle[candles=1,lit=true]")],
    [(0, 1, 0, "barrel[facing=up]"), (0, 2, 0, "crimson_fungus"), (1, 1, 0, "wood_slab[type=bottom]"), (0, 1, 2, "decorated_pot")],
    [(0, 1, 0, "chiseled_bookshelf[facing=south]"), (1, 1, 0, "chiseled_bookshelf[facing=south]"), (0, 2, 0, "chiseled_bookshelf[facing=south]"), (0, 1, 2, "wood_stairs[facing=west,half=bottom]")],
    [(0, 1, 0, "barrel[facing=up]"), (0, 1, 1, "barrel[facing=south]"), (0, 2, 0, "barrel[facing=east]"), (1, 1, 0, "cobweb"), (1, 2, 0, "cobweb"), (1, 1, 1, "barrel[facing=up]")],
    [(0, 1, 0, "note_block"), (1, 1, 0, "jukebox"), (0, 1, 2, "wood_slab[type=bottom]")],
    [(0, 1, 1, "wood_slab[type=top]"), (0, 2, 1, "candle[candles=2,lit=true]"), (0, 1, 2, "wood_stairs[facing=south,half=bottom]"), (0, 1, 0, "wood_stairs[facing=north,half=bottom]")],
    [(0, 1, 0, "nether_wart_block"), (1, 1, 0, "nether_wart_block"), (0, 1, 1, "red_nether_brick_slab[type=bottom]")],
    [(0, 1, 0, "anvil[facing=north]"), (1, 1, 0, "iron_chain[axis=y]"), (1, 2, 0, "iron_chain[axis=y]"), (1, 3, 0, "iron_chain[axis=y]")],
]


def cage(x, z, deck, n, north):
    """Three metres of private space. Bars, a plate to sleep on, and whatever its owner saved up for."""
    back, front = (z, z + 4) if north else (z + 4, z)
    d.box(x, deck, z, x + 3, deck, z + 4, IRON if deck > 6 else "polished_basalt[axis=y]")
    d.walls(x, deck + 1, z, x + 3, deck + 3, z + 4, "waxed_oxidized_copper_bars" if n % 5 == 2 else BARS)
    d.box(x, deck + 4, z, x + 3, deck + 4, z + 4, lambda x, y, z: "polished_blackstone_slab[type=bottom]")
    d.box(x + 1, deck + 5, z + 2, x + 1, deck + 5, z + 2, CHAIN)
    d.box(x + 1, deck + 6, z, x + 1, deck + 6, z + 4, lambda x, y, z: "trim" if d.get(x, y, z) is None else None)
    d.box(x + 1, deck + 1, front, x + 1, deck + 2, front, "air")
    if n == 17:                                                   # This one has left, through the bars
        d.box(x + 1, deck + 1, back, x + 2, deck + 2, back, "air")
        for i in range(5):
            d.set(x + 2, deck - i, back - 1 if north else back + 1, "iron_chain[axis=y]")
        d.set(x + 2, deck + 1, back - 1 if north else back + 1, "iron_chain[axis=z]")
        return
    for a, up, b, block in AT_HOME[n % len(AT_HOME)]:
        b = back + 1 + b if north else back - 1 - b
        if not north and "facing=" in block:
            block = block.replace("facing=north", "facing=S").replace("facing=south", "facing=north").replace("facing=S", "facing=south")
        d.set(x + 1 + a, deck + up, b, block)


n = 0
for deck in DECKS[:3]:
    for x in (65, 70, 75, 80):
        for z, north in ((3, True), (16, False)):
            cage(x, z, deck, n, north)
            n += 1
    for x in POSTS[1:-1]:
        for z in (8, 15):
            d.set(x, deck + 1, z, BARS)
d.loot(81, 19, 17, "home", "north")
d.loot(71, 7, 6, "home", "south")
d.flight(66, 1, 11, "east", 6, width=2, material="wood", under="wood")
d.flight(82, 7, 12, "west", 6, width=2, material="wood", under="wood")
d.flight(66, 13, 11, "east", 6, width=2, material="wood", under="wood")
for x1, deck, out in ((66, 6, 65), (77, 12, 83), (66, 18, 65)):
    for z in (10, 13):
        d.box(x1, deck + 1, z, x1 + 4, deck + 1, z, BARS)
    d.box(out if out < 70 else 82, deck + 1, 11, out if out < 70 else 82, deck + 1, 12, BARS)

# Under the roof: the morning bell. All of them
d.flight(82, 19, 12, "west", 6, width=2, material="wood", under="wood")
for z in (10, 13):
    d.box(77, 25, z, 81, 25, z, BARS)
d.box(82, 25, 11, 82, 25, 12, BARS)
for x in (67, 70, 73):
    d.box(x, 27, 9, x, 27, 14, "wood_beam[axis=z]")
    for z in (9, 14):
        d.box(x, 25, z, x, 26, z, "wood_beam[axis=y]")
    for z in (10, 11, 12, 13):
        d.set(x, 26, z, "bell[attachment=ceiling,facing=north]")
d.loot(65, 25, 8, "tools", "east")
d.box(81, 25, 5, 83, 25, 7, "barrel[facing=up]")
d.box(82, 26, 5, 83, 26, 6, "barrel[facing=up]")

# The canteen: one dish, no seconds
for z in (5, 15, 18):
    d.box(66, 1, z, 74, 1, z, "wood_slab[type=top]")
    for x in range(66, 75, 2):
        d.set(x, 1, z - 1, stairs("wood", "south") if z != 5 else stairs("wood", "south"))
        d.set(x + (z % 2), 1, z + 1, stairs("wood", "north"))
    d.set(68, 2, z, "candle[candles=2,lit=true]")
    d.set(72, 2, z, "flower_pot" if z == 5 else "wood_pressure_plate")
d.box(77, 1, 4, 77, 1, 9, "polished_blackstone_slab[type=top]")
d.box(77, 1, 14, 77, 1, 19, "polished_blackstone_slab[type=top]")
d.box(77, 1, 7, 77, 1, 8, "air")
d.box(77, 4, 4, 77, 5, 19, lambda x, y, z: "red_nether_bricks" if y == 5 or z in (4, 9, 14, 19) else None)
for z in (15, 17):
    d.set(77, 2, z, "decorated_pot")
for z in range(5, 9):                                             # Stoves
    d.set(83, 1, z, "furnace[facing=west,lit=true]" if z % 2 else "smoker[facing=west,lit=true]")
    d.set(83, 5, z, "red_nether_bricks")
d.set(83, 2, 6, "cauldron")
d.set(83, 2, 8, "cauldron")
d.box(80, 1, 5, 80, 1, 7, "polished_blackstone_slab[type=top]")
d.set(80, 2, 5, "skeleton_skull[rotation=4]")
d.box(79, 1, 16, 80, 1, 17, IRON)
d.set(79, 2, 16, "lava_cauldron")
d.set(80, 2, 17, "decorated_pot")
d.loot(78, 1, 19, "kitchen", "north")
for x, z in ((70, 8), (70, 16), (81, 9)):
    d.set(x, 5, z, LAMP)

# The hole behind the pantry shelves. It took them eleven years, and it does not lead out
d.box(83, 1, 15, 83, 3, 15, "barrel[facing=west]")
d.box(82, 1, 15, 82, 2, 15, "barrel[facing=south]")
d.dig(83, -3, 18, 83, 0, 18)
for y in range(-3, 1):
    d.set(83, y, 18, "ladder[facing=north]")
d.set(83, 1, 18, "wood_trapdoor[facing=south,half=bottom,open=true]")
TUNNEL = [(83, 17), (83, 27), (78, 27), (78, 44), (75, 44), (75, 70)]
for (x1, z1), (x2, z2) in zip(TUNNEL, TUNNEL[1:]):
    d.dig(x1, -3, z1, x2, -2, z2)
for z in (31, 37, 50, 57, 63):                                    # Props
    x = 78 if z < 44 else 75
    for a in (x - 1, x + 1):
        d.box(a, -3, z, a, -2, z, "wood_beam[axis=y]")
    d.box(x - 1, -1, z, x + 1, -1, z, "wood_beam[axis=x]")
d.dig(79, -3, 40, 81, -2, 42)                                     # Where they keep what they meant to spend outside
d.loot(81, -3, 41, "treasure", "west")
d.set(81, -3, 40, COLD)
d.set(81, -2, 40, "waxed_oxidized_cut_copper_slab[type=bottom]")
d.set(81, -3, 42, COLD)
d.set(80, -3, 42, "candle[candles=3,lit=true]")
for x, z in ((83, 22), (77, 27), (78, 34), (75, 53), (75, 60)):
    d.set(x, -4, z, "soul_soil")
d.set(78, -3, 28, "decorated_pot")

# ------------------------------------------------------------------------------------------------ The great stack

KX, KZ = 69, 25.5
for y in range(1, 56):
    r = 3.6 - y * .025
    band = y in (9, 10, 22, 34, 46)
    disc(KX, KZ, y, r - 1.3, r + (.6 if y < 4 or y in (52, 53) else 0), "foundation" if y < 4 else "accent" if band or y > 51 else "wall")
    if band:
        disc(KX, KZ, y, r, r + .9, slab("trim", top=True), keep=True)
for a in range(6):
    t = math.tau * a / 6
    for y in range(1, 52):
        r = 4.4 - y * .025
        d.set(round(KX + r * math.cos(t)), y, round(KZ + r * math.sin(t)), "trim")
    for y in (16, 28, 40):
        r = 5.4 - y * .025
        x, z = round(KX + r * math.cos(t)), round(KZ + r * math.sin(t))
        d.set(x, y, z, "trim")
        spike(x, y + 1, z, 3)
    x, z = round(KX + 3.1 * math.cos(t)), round(KZ + 3.1 * math.sin(t))
    spike(x, 56, z, 3 + a % 2)

# ------------------------------------------------------------------------------------------------ The cooling shed

LOW, FAR = 62, 81
d.box(60, 0, 31, FAR, 0, 59, lambda x, y, z: "polished_blackstone" if noise(x, y, z, 3) else "paving_2")
BAYS_Z = (31, 35, 42, 49, 56, 59)


def lean(x):
    return 15 - (x - LOW) * .32


for x in range(60, FAR + 2):
    h = lean(max(x, LOW))
    for z in range(30, 61):
        if d.get(x, math.floor(h), z) is None or x > 62:
            d.set(x, math.floor(h), z, "roof" if h % 1 >= .5 else slab("roof"))
            if h % 1 < .5 and x > 60:
                d.set(x, math.floor(h) - 1, z, "roof")
    for z in BAYS_Z:
        if x > 62:
            d.box(x, math.floor(h) + 1, z, x, math.floor(h) + 1, z, "trim")
            d.set(x, math.floor(h) - 2, z, "accent")
for z in BAYS_Z:
    d.box(FAR, 1, z, FAR, 8, z, "trim")
    d.box(FAR, 1, z, FAR, 2, z, "foundation")
    d.box(FAR + 1, 7, z, FAR + 1, 9, z, "trim")
    d.box(FAR + 2, 4, z, FAR + 2, 8, z, "trim")
    d.set(FAR + 2, 3, z, "trim_wall")
    d.set(FAR + 2, 2, z, "trim_wall")
    spike(FAR + 1, 10, z, 4)
    if z not in (35, 49):
        d.box(71, 1, z, 71, 11, z, "accent")
for z1, z2 in ((31, 32), (45, 46), (59, 60)):                     # Out of the hall
    d.box(E, 1, z1, E, 4, z2, "air")
    d.box(E + 1, 1, z1, E + 1, 4, z2, None)
    d.box(E, 5, z1 - 1, E, 5, z2 + 1, "trim")
for row, z in enumerate((33, 37, 40, 50, 53, 57)):
    for x in range(64, 79):
        if x in (70, 71, 72) or (row, x) in ((3, 77), (3, 78), (1, 78)):
            continue
        way = x - 63 + (row % 3)
        end = x in (64, 69, 73, 78)
        hot = HOT if way < 3 else WARM if way < 5 else None
        d.set(x, 1, z, IRON if end else hot or COLD)
        d.set(x, 2, z, "polished_blackstone_slab[type=bottom]" if not end else "polished_blackstone_wall")
        d.set(x, 3, z, "polished_blackstone_slab[type=bottom]" if not end else "polished_blackstone_wall")
        if not end and noise(x, row, z, 6):
            d.set(x, 2, z, hot or ("waxed_weathered_cut_copper" if way < 8 else COLD))
            d.set(x, 3, z, "waxed_oxidized_cut_copper_slab[type=bottom]" if way > 7 else "waxed_weathered_cut_copper_slab[type=bottom]" if way > 5 else "polished_blackstone_slab[type=bottom]")
d.box(74, 1, 45, 76, 1, 45, "wood_slab[type=top]")                # Inspection: hammer, scales, and the rejects
d.set(75, 2, 45, "waxed_oxidized_cut_copper_slab[type=bottom]")
d.set(74, 1, 47, "anvil[facing=east]")
d.set(76, 1, 47, "grindstone[face=floor,facing=east]")
d.loot(77, 1, 47, "warehouse", "west")

# The lane, and a wagon that was being loaded
d.box(82, 0, 22, 86, 0, 64, "road")
d.box(83, 2, 44, 85, 2, 52, "wood")
for x in (83, 85):
    for z in (45, 46, 50, 51):
        d.set(x, 1, z, "polished_basalt[axis=x]")
for x in (83, 85):
    d.box(x, 3, 44, x, 3, 52, "wood_fence")
d.box(83, 3, 44, 85, 3, 44, "wood_fence")
d.box(84, 3, 45, 84, 4, 48, COLD)
d.box(84, 5, 46, 84, 5, 47, "waxed_oxidized_cut_copper_slab[type=bottom]")
d.box(84, 2, 53, 84, 2, 56, "wood_beam[axis=z]")
d.box(83, 2, 56, 85, 2, 56, "wood_beam[axis=x]")
d.set(84, 1, 56, "trim_wall")

# ------------------------------------------------------------------------------------------------ The counting house


def lancets(side, plane, along, low, high, glass="red_stained_glass_pane"):
    """Narrow windows, set back behind a hood and a sill."""
    put = face(side, plane)
    for a in along:
        for y in range(low, high + 1):
            put(a, y, 0, glass)
        put(a, high + 1, 1, stairs("trim", opposite(side), top=True))
        put(a, low - 1, 1, slab("trim", top=True))


VX1, VX2, VZ1, VZ2 = 65, 83, 66, 82
d.box(VX1, 0, VZ1, VX2, 0, VZ2, "polished_blackstone")
d.box(VX1 + 1, 0, 75, VX2 - 1, 0, 81, lambda x, y, z: "gilded_blackstone" if (x + z) % 4 == 0 else "polished_basalt")
d.walls(VX1, 1, VZ1, VX2, 13, VZ2, lambda x, y, z: "foundation" if y < 4 else "accent" if y == 7 else "wall")
d.box(VX1, 7, VZ1, VX2, 7, VZ2, lambda x, y, z: "floor" if VX1 < x < VX2 and VZ1 < z < VZ2 else None)
d.walls(VX1, 14, VZ1, VX2, 14, VZ2, "accent")
for x in (69, 78):
    d.box(x, 14, VZ1, x, 14, VZ2, "wood_beam[axis=z]")
for x in (VX1, 71, 77, VX2):                                      # Battered piers with claws at their feet
    for z, out, side in ((VZ1, -1, "south"), (VZ2, 1, "north")):
        d.box(x, 1, z + out, x, 13, z + out, "trim")
        d.box(x, 1, z + 2 * out, x, 3, z + 2 * out, "foundation")
        d.set(x, 4, z + 2 * out, stairs("trim", side))
        d.set(x, 14, z + out, "trim")
        spike(x, 15, z + out, 4)
for z in (VZ1, 71, 77, VZ2):
    for x, out, side in ((VX1, -1, "east"), (VX2, 1, "west")):
        d.box(x + out, 1, z, x + out, 13, z, "trim")
        d.set(x + out, 14, z, "trim")
        spike(x + out, 15, z, 4)
lancets("north", VZ1, (67, 69, 73, 75, 79, 81), 9, 12)
lancets("south", VZ2, (67, 69, 79, 81), 3, 5)
lancets("south", VZ2, (67, 69, 73, 75, 79, 81), 9, 12)
lancets("west", VX1, (68, 69, 74, 75, 79, 80), 9, 12)
lancets("east", VX2, (68, 69, 74, 75, 79, 80), 9, 12)
lancets("west", VX1, (79, 80), 3, 5)
top = d.hip_roof(VX1 - 1, VZ1 - 1, VX2 + 1, VZ2 + 1, 15, height=6)
for x in range(VX1 + 5, VX2 - 4):                                 # Cresting
    for z in (71, 77):
        d.set(x, 21, z, "trim_wall" if x % 2 else "trim")
        if x % 2 == 0:
            d.set(x, 22, z, "trim_wall")
d.box(72, 1, VZ2, 76, 5, VZ2, "accent")                           # The door, under a brow with an eye
d.box(73, 1, VZ2, 75, 3, VZ2, "air")
d.box(71, 6, VZ2 + 1, 77, 6, VZ2 + 2, "trim")
d.box(72, 7, VZ2 + 1, 76, 7, VZ2 + 1, stairs("trim", "north"))
for x in (72, 76):
    tooth(face("south", VZ2), x, 5, 2, 2)
d.box(73, 0, VZ2 + 1, 75, 0, N, "paving_2")
# Public side: three windows, one of which was ever open
d.box(66, 1, 78, 82, 1, 78, "polished_blackstone")
d.box(66, 2, 78, 82, 4, 78, lambda x, y, z: BARS if x % 4 or y > 2 else "air")
d.box(66, 5, 78, 82, 5, 78, "accent")
for x in (70, 74, 78):
    d.set(x, 2, 78, "wood_pressure_plate")
    d.set(x, 1, 76, stairs("wood", "north"))
d.box(81, 1, 78, 81, 2, 78, "air")
d.door(81, 1, 78, "north")
for x in (69, 71):                                                # Where the queue goes
    d.box(x, 1, 80, x, 1, 81, "trim_wall")
d.box(66, 1, 80, 66, 1, 81, stairs("wood", "west"))
# The vault, with a door as thick as an argument
d.box(VX1, 1, 73, VX2, 6, 74, lambda x, y, z: "foundation" if VX1 < x < VX2 else None)
for x in range(71, 78):
    for y in range(1, 7):
        if 2.4 < math.hypot(x - 74, y - 3) <= 3.4:
            d.set(x, y, 75, "gilded_blackstone")
        elif math.hypot(x - 74, y - 3) <= 2.4:
            d.box(x, y, 73, x, y, 75, "air")
for x in range(77, 82):                                           # It stands open against the wall
    for y in range(1, 6):
        if math.hypot(x - 79, y - 3) <= 2.4:
            d.set(x, y, 75, IRON if math.hypot(x - 79, y - 3) > .5 else "chiseled_polished_blackstone")
d.set(79, 3, 76, "polished_blackstone_button[face=wall,facing=south]")
d.box(VX1 + 1, 0, VZ1 + 1, VX2 - 1, 0, 72, IRON)
d.box(VX1 + 1, 6, VZ1 + 1, VX2 - 1, 6, 72, "accent")
for x, z, w, h in ((66, 67, 3, 3), (66, 70, 2, 2), (70, 67, 2, 4), (77, 67, 2, 4), (80, 67, 3, 3), (81, 70, 2, 2)):
    for y in range(1, h + 1):                                     # Ingots, stacked the way ingots are
        for a in range(w):
            for b in range(2):
                if (a, b) != (0, 1) or y < h:
                    d.set(x + a, y, z + b, "waxed_oxidized_cut_copper_slab[type=bottom]" if y == h else COLD if (a + b + y) % 5 else "waxed_oxidized_chiseled_copper")
d.loot(82, 1, 72, "treasure", "west")
d.loot(66, 1, 72, "treasure", "east")
d.set(74, 5, 70, "soul_lantern[hanging=true]")
d.dig(75, -3, 70, 75, 0, 70)                                      # And here the hole comes out. Right between the ingots
for y in range(-3, 1):
    d.set(75, y, 70, "ladder[facing=north]")
d.set(74, 1, 71, "cracked_polished_blackstone_bricks")
d.set(76, 1, 70, "polished_blackstone_slab[type=bottom]")
# Upstairs: the assay, and wages
d.flight(66, 1, 79, "east", 7, width=1, material="wood", under=None)
d.clear(66, 1, 80, 66, 1, 81)
d.box(66, 8, 78, 71, 8, 78, BARS)
d.box(66, 8, 80, 71, 8, 80, BARS)
d.box(65, 8, 79, 65, 8, 79, "wall")
d.box(74, 8, 67, 74, 14, 81, lambda x, y, z: "crimson_planks" if y < 10 else "smooth_quartz")
d.box(74, 8, 79, 74, 9, 80, "air")
d.box(66, 8, 70, 70, 8, 70, "polished_blackstone_slab[type=top]")
for x, block in ((66, "brewing_stand"), (67, "soul_sand"), (68, "decorated_pot"), (70, "waxed_oxidized_cut_copper_slab[type=bottom]")):
    d.set(x, 9, 70, block)
d.box(66, 8, 67, 70, 8, 67, lambda x, y, z: "furnace[facing=south,lit=true]" if x % 2 else "polished_blackstone")
d.set(72, 8, 67, "blast_furnace[facing=south,lit=true]")
d.set(68, 8, 74, "lodestone")                                     # The scales: a soul on one side, a feather on the other
d.set(68, 9, 74, "trim_wall")
d.set(68, 10, 74, "trim_slab[type=bottom]")
for x in (66, 70):
    d.set(x, 8, 74, "polished_blackstone_slab[type=bottom]")
    d.box(x, 9, 74, x, 9, 74, "heavy_core")
d.set(67, 10, 74, "iron_chain[axis=x]")
d.set(69, 10, 74, "iron_chain[axis=x]")
d.loot(66, 8, 76, "medical", "east")
for z in (68, 71, 74):
    d.box(77, 8, z, 80, 8, z, "wood_slab[type=top]")
    d.set(77, 9, z, "candle[candles=2,lit=true]")
    d.set(79, 9, z, "wood_pressure_plate")
    for x in (78, 80):
        d.set(x, 8, z - 1, stairs("wood", "north"))
d.box(82, 8, 67, 82, 10, 76, lambda x, y, z: "chiseled_bookshelf[facing=west]" if z % 3 else "barrel[facing=west]")
d.loot(76, 8, 81, "office", "north")
for x, z in ((69, 72), (78, 72), (78, 79)):
    d.set(x, 13, z, LAMP)

# ------------------------------------------------------------------------------------------------ The workers' gate

AX1, AX2, AZ1, AZ2 = 4, 21, 65, 82
d.box(AX1, 0, AZ1, AX2, 0, AZ2, "polished_blackstone")
d.walls(AX1, 1, AZ1, AX2, 12, AZ2, lambda x, y, z: "foundation" if y < 3 else "accent" if y in (6, 12) else "wall")
d.box(AX1 + 1, 6, AZ1 + 1, AX2 - 1, 6, AZ2 - 1, "floor")
for z in (65, 70, 75, 80):                                        # Hooped ribs over a barrel roof
    for x, out, side in ((AX1, -1, "east"), (AX2, 1, "west")):
        d.box(x + out, 1, z, x + out, 11, z, "trim")
        d.set(x + out, 12, z, stairs("trim", side))
ROOF = [13, 15, 16, 17, 18, 18.5, 19, 19.5, 20]
for x in range(AX1, AX2 + 1):
    k = min(x - AX1, AX2 - x)
    h = ROOF[k]
    low = math.floor(ROOF[k - 1]) if k else 13
    for z in range(AZ1, AZ2 + 1):
        for y in range(low if k > 4 else low + (k > 0), math.floor(h) + 1):
            d.set(x, y, z, "roof")
        if h % 1:
            d.set(x, math.floor(h) + 1, z, slab("roof"))
        if z in (AZ1, AZ2):
            d.box(x, 13, z, x, math.floor(h), z, "wall")
    for z in (65, 70, 75, 80):
        d.box(x, math.floor(h) + 1, z, x, math.floor(h) + 1, z, "trim")
for z in range(66, 82, 5):
    d.box(12, 21, z, 13, 21, z, "trim")
    d.box(12, 22, z, 13, 22, z, "trim_wall")
lancets("west", AX1, (67, 68, 72, 73, 77, 78), 8, 10)
lancets("east", AX2, (67, 68, 72, 73, 77, 78), 8, 10)
lancets("north", AZ1, (7, 9, 16, 18), 8, 10)
lancets("north", AZ1, (7, 9, 16, 18), 3, 4)
lancets("south", AZ2, (13, 15, 17, 19), 8, 10)
d.box(11, 14, AZ1, 14, 17, AZ1, BARS)
d.box(AX2, 1, 77, AX2, 3, 79, "air")                              # In from the forecourt, out to the bellows
d.box(AX2 + 1, 4, 76, AX2 + 1, 5, 80, "trim")
for z in (77, 79):
    d.set(AX2 + 1, 3, z, TIP)
d.box(12, 1, AZ1, 13, 3, AZ1, "air")
d.box(11, 4, AZ1 - 1, 14, 4, AZ1 - 1, "trim")
d.box(AX1, 1, 72, AX1, 3, 73, "air")
d.box(AX1 - 1, 4, 71, AX1 - 1, 4, 74, "trim")
# The time clock: go in left, come out never
for z in (75, 78, 81):
    d.box(16, 1, z, 18, 2, z, BARS)
for z in (76, 77, 79, 80):
    d.set(17, 1, z, "wood_fence_gate[facing=west,open=true]" if z in (76, 79) else "wood_fence")
d.box(15, 1, 74, 15, 3, 74, "lodestone")
d.set(15, 2, 75, "polished_blackstone_button[face=wall,facing=south]")
d.box(16, 1, 74, 20, 3, 74, lambda x, y, z: "chiseled_bookshelf[facing=south]" if y > 1 else "wood")
# Lockers and a wash with sand
d.box(5, 1, 66, 5, 2, 70, lambda x, y, z: "barrel[facing=east]" if z % 2 else "wood")
d.box(8, 1, 67, 8, 1, 70, "wood_slab[type=bottom]")
d.box(10, 1, 67, 10, 2, 70, lambda x, y, z: "barrel[facing=west]" if z % 2 else "wood")
d.loot(5, 1, 71, "tools", "east")
d.box(16, 1, 66, 20, 1, 66, "cauldron")
for x in (16, 18, 20):
    d.set(x, 3, 66, "end_rod[facing=down]")
    d.set(x, 0, 67, "soul_sand")
# Complaints are taken here, and go straight down
d.box(16, 1, 69, 16, 1, 72, "polished_blackstone")
d.set(16, 2, 70, "wood_pressure_plate")
d.set(16, 1, 71, "lava_cauldron")
d.set(18, 1, 70, stairs("wood", "east"))
d.box(20, 1, 69, 20, 2, 71, "chiseled_bookshelf[facing=west]")
d.set(20, 1, 70, "lectern[facing=west]")
for x, z in ((8, 69), (18, 70), (13, 77), (10, 78)):
    d.set(x, 5, z, LAMP)
# Upstairs: the lecture on safety, with a front row that is a little too close
d.flight(5, 1, 75, "east", 6, width=2, material="wood", under="wood")
for z in (74, 77):
    d.box(5, 7, z, 9, 7, z, BARS)
d.box(5, 7, 75, 5, 7, 76, BARS)
d.box(8, 7, 66, 18, 7, 67, "wood")
d.box(9, 8, 66, 16, 10, 66, lambda x, y, z: "black_concrete" if y > 8 else "polished_blackstone")
d.set(12, 10, 66, "white_concrete")
d.set(13, 10, 66, "white_concrete")
d.set(17, 8, 67, "lectern[facing=south]")
for z in (69, 71, 73):
    for x in (7, 8, 9, 10, 11, 14, 15, 16, 17, 18):
        d.set(x, 7, z, stairs("red_nether_brick" if z == 69 else "wood", "south"))
# The room of the union: six chairs, one broom, and the bolt on the outside
d.box(17, 7, 77, 17, 11, 81, "polished_blackstone_bricks")
d.box(17, 7, 77, 20, 11, 77, "polished_blackstone_bricks")
d.door(17, 7, 79, "east")
d.set(16, 8, 78, "tripwire_hook[facing=west]")
d.set(19, 7, 79, "wood_slab[type=top]")
for x, z, side in ((18, 78, "north"), (19, 78, "north"), (20, 78, "north"), (18, 81, "south"), (19, 81, "south"), (20, 81, "south")):
    d.set(x, 7, z, stairs("wood", side))
d.set(19, 8, 79, "candle[candles=1,lit=true]")
d.loot(20, 7, 80, "books", "west")

# Its clock: a tower on the corner with thirteen hours and one hand
KW, KT = 3, 78
d.box(KW, 0, KT, KW + 6, 0, KT + 6, "polished_blackstone")
d.walls(KW, 1, KT, KW + 6, 31, KT + 6, lambda x, y, z: "foundation" if y < 3 else "accent" if y in (13, 20, 30) else "wall")
for x in (KW, KW + 6):
    for z in (KT, KT + 6):
        d.box(x, 1, z, x, 32, z, "trim")
        spike(x, 33, z, 4)
for side, plane, middle in (("west", KW, KT + 3), ("south", KT + 6, KW + 3), ("east", KW + 6, KT + 3), ("north", KT, KW + 3)):
    put = face(side, plane)
    for a in range(-3, 4):
        for y in range(22, 30):
            r = math.hypot(a, y - 25.5)
            if r <= 2.7:
                put(middle + a, y, 0, "calcite")
            elif r <= 3.8:
                put(middle + a, y, 1, "trim")
    put(middle, 25, 0, "black_concrete")
    put(middle, 26, 0, "black_concrete")
    put(middle + (1 if side in ("south", "west") else -1), 27, 0, "black_concrete")
    for y in (15, 16, 17):
        put(middle, y, 0, BARS)
    put(middle, 18, 1, stairs("trim", opposite(side), top=True))
    for a in range(-3, 4):
        put(middle + a, 31, 1, stairs("trim", opposite(side), top=True))
for i in range(4):
    d.walls(KW + i, 32 + 2 * i, KT + i, KW + 6 - i, 33 + 2 * i, KT + 6 - i, lambda x, y, z: "roof" if d.get(x, y, z) is None else None)
spike(KW + 3, 40, KT + 3, 4)
d.box(KW + 6, 1, KT + 1, KW + 6, 2, KT + 1, "air")                # Up inside by ladder, to the works
d.box(KW + 1, 20, KT + 1, KW + 5, 20, KT + 5, "floor")
d.box(KW + 1, 12, KT + 1, KW + 5, 12, KT + 5, "floor")
for y in range(1, 21):
    d.set(KW + 1, y, KT + 1, "ladder[facing=south]")
d.box(KW + 1, 6, KT + 1, KW + 5, 6, KT + 5, None)
d.box(KW + 3, 21, KT + 3, KW + 3, 24, KT + 3, "polished_basalt[axis=y]")
d.box(KW + 2, 25, KT + 3, KW + 4, 25, KT + 3, "polished_basalt[axis=x]")
d.box(KW + 3, 25, KT + 2, KW + 3, 25, KT + 4, "polished_basalt[axis=z]")
d.set(KW + 3, 25, KT + 3, "accent")
d.loot(KW + 5, 21, KT + 5, "treasure", "west")
d.set(KW + 5, 13, KT + 5, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ The forecourt

for x in list(range(12, 34)) + list(range(55, 64)):               # Railings of thorns along the street
    if d.get(x, 1, 86) is None:
        d.box(x, 1, 86, x, 1, 86, "foundation")
        d.set(x, 2, 86, "trim_wall" if x % 4 else "trim")
        if x % 4 == 0:
            d.set(x, 3, 86, "trim_wall")
for x in (33, 54):                                                # Two tongs hold the gate
    d.box(x, 1, 85, x, 5, 86, lambda x, y, z: "foundation" if y < 3 else "trim")
    way = 1 if x == 33 else -1
    blob(bend([(x, 6, 86, 1.0), (x - way * 1.5, 9, 86, .9), (x, 12, 86, .8), (x + way * 4.4, 14.4, 86, .5)]), "trim")
    d.set(x + way, 4, 85, None)
    d.set(x, 6, 84, "soul_lantern")
    d.set(x, 5, 84, stairs("trim", "south", top=True))
# West: the queue for the morning shift, six turns long
for i, x in enumerate((25, 28, 31)):
    z1, z2 = (74, 81) if i % 2 == 0 else (77, 84)
    for z in range(z1, z2 + 1):
        d.set(x, 1, z, "trim_wall" if (z - z1) % 3 == 0 or z == z2 else "iron_chain[axis=z]")
d.set(33, 1, 84, "skeleton_skull[rotation=6]")                    # He was next
# East: the scales that weigh what comes in against what goes out
d.box(56, 1, 77, 58, 1, 79, "foundation")
d.box(57, 2, 78, 57, 9, 78, "trim")
for side, (dx, dz) in SIDES.items():
    d.set(57 + dx, 2, 78 + dz, stairs("trim", opposite(side)))
d.box(53, 10, 78, 61, 10, 78, "trim")
d.set(57, 11, 78, "trim")
spike(57, 12, 78, 3)
for x, y, block in ((53, 3, COLD), (61, 6, "soul_sand")):
    d.box(x, y + 1, 78, x, 9, 78, CHAIN)
    d.box(x - 1, y, 77, x + 1, y, 79, slab("trim", top=True))
    d.set(x, y, 78, "trim")
    d.box(x, y + 1, 77, x, y + 1, 77, block)
    d.box(x - 1, y + 1, 78, x - 1, y + 1, 79, block)
    d.set(x + 1, y + 1, 78, block)
for x, z in ((35, 81), (51, 81), (62, 84)):                       # Lamp posts: a rib, and a soul on a hook
    d.box(x, 1, z, x, 6, z, "trim_wall")
    d.set(x, 1, z, "trim")
    d.set(x, 7, z, "trim")
    d.set(x + 1, 7, z, stairs("trim", "west", top=True))
    d.set(x + 1, 6, z, "soul_lantern[hanging=true]")

# ------------------------------------------------------------------------------------------------ Odds and ends

# North yard: a new lower jaw for the furnace has arrived. It is the wrong size
for x, z in [(22, z) for z in range(6, 14)] + [(30, z) for z in range(6, 14)] + [(23, 14), (29, 14)] + [(x, 15) for x in range(24, 29)]:
    d.set(x, 2, z, "trim")
    d.set(x, 1, z, "wood_beam[axis=y]" if (x + z) % 4 == 0 else None)
    if (x + z) % 2 == 0:
        d.set(x, 3, z, TOOTH)
        d.set(x, 4, z, TIP)
for x in (22, 30):
    d.set(x, 3, 6, "trim")
    d.set(x, 4, 6, stairs("trim", "north"))
for x, z, h in ((25, 8, 2), (27, 8, 1), (26, 10, 1)):             # Crates of spare fangs
    d.box(x, 1, z, x, h, z, "barrel[facing=up]")
d.set(27, 2, 8, TIP)
d.loot(25, 1, 10, "warehouse", "south")
# Along the west side of the hall: anvils, chain, and the rack where the tools hang
d.box(33, 1, 44, 33, 1, 47, IRON)
d.set(33, 2, 44, "anvil[facing=north]")
d.set(33, 2, 46, "grindstone[face=floor,facing=north]")
d.set(36, 1, 45, IRON)
d.set(36, 1, 46, "anvil[facing=east]")
for z in (43, 44):
    d.box(30, 1, z, 31, 1, z, "iron_chain[axis=z]")
d.loot(30, 1, 46, "tools", "east")
d.box(48, 1, 57, 50, 1, 58, "wood_slab[type=top]")                # A barrow of ingots on its way out
d.box(48, 2, 57, 49, 2, 58, COLD)
d.set(48, 3, 57, "waxed_oxidized_cut_copper_slab[type=bottom]")
d.box(51, 1, 57, 51, 1, 58, "wood_fence")
# Skips waiting between the stack and the cages
for x in (77, 79):
    d.box(x, 1, 24, x + 1, 1, 26, "polished_blackstone_slab[type=top]")
    d.box(x, 2, 24, x + 1, 2, 26, "soul_sand" if x == 77 else "waxed_oxidized_cut_copper_slab[type=bottom]")
d.save()
