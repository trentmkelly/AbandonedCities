"""A chandelier the size of a house. Three hoops hang under one another, the widest lowest, so that from the street below
they show as rings around the thing in the middle: an eye in a claw, which looks straight down.

  0-9     the eye and the four talons that hold it
  7-15    the great hoop with eight candles as thick as tree trunks
  16-22   the middle hoop, turned by half a step, with cages
  23-27   the small hoop and the hub
  24-40   one chain of giant links up the middle, four slanting chains to the corners
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, SIDES, slab, stairs
from sculpt import ball, carve, curve, limb, union

S = 21
C = 10                                                             # The middle block; its middle is at 10.5
TOP = 40
d = Design("soul_chandelier", "Soul chandelier", type="ceiling", size=S, monument=True, world="nether")

LANTERN = "soul_lantern[hanging=true]"
CHAIN = "iron_chain[axis=y]"
CANDLES = "candle[candles=4,lit=true]"


def at(angle, radius):
    a = math.radians(angle)
    return round(C + math.sin(a) * radius), round(C - math.cos(a) * radius)


def hoop(y, r1, r2, block):
    for x in range(S):
        for z in range(S):
            r = math.hypot(x - C, z - C)
            if r1 <= r < r2:
                d.set(x, y, z, block(x - C, z - C, r) if callable(block) else block)


def pendant(x, y, z, length):
    """A lantern on a chain, hanging from the block above layer y."""
    for up in range(length):
        d.set(x, y - up, z, CHAIN)
    d.set(x, y - length, z, LANTERN)


# ------------------------------------------------------------------------------------------------ The arms, cut smooth

M = C + 0.5
arms, beads = [], []
for k in range(4):
    a = math.radians(45 + 90 * k)
    ux, uz = math.sin(a), -math.cos(a)

    def out(r, y):
        return M + ux * r, y, M + uz * r

    # From the hub out, down and up again to the great hoop, and the same once more for the middle one
    arms.append(curve([out(0, 18), out(3.0, 14.8), out(5.6, 9.4), out(8.9, 10.6)], [.9, .75, .85, .6]))
    arms.append(curve([out(0, 25), out(3, 21.6), out(6.2, 19)], [.8, .65, .6]))
    # The talons: out of the stem, round the eye, and in under it
    arms.append(curve([out(0, 11.8), out(3.6, 9.6), out(4.5, 5.5), out(3.1, 1.6), out(1.9, .1)], [.9, .85, .8, .6, .3]))
    # The slanting chains, from the middle hoop to the rock
    low, high = out(6.6, 20), out(12.0, TOP + 1)
    arms.append(limb(low, high, .55))
    for i in range(1, 6):
        t = i / 5.5
        beads.append(ball([p + (q - p) * t for p, q in zip(low, high)], 1.2))
stem = curve([(M, 9, M), (M, 13, M), (M, 17, M), (M, 21, M), (M, 25, M)], [1.0, 1.7, .9, 1.5, .8])
carve(d, [(union(*arms), "trim"), (union(*beads), "trim"), (stem, "trim")], 0, TOP)

# ------------------------------------------------------------------------------------------------ The eye

for x in range(-4, 5):
    for y in range(-4, 5):
        for z in range(-4, 5):
            r = math.sqrt(x * x + y * y + z * z)
            if r < 3.5:
                flat = math.hypot(x, z)
                block = "bone_block"
                if y < 0:
                    slit = abs(x) < 1 and abs(z) < 3
                    block = "black_concrete" if slit else "sea_lantern" if flat < 2.6 else "warped_wart_block" if flat < 3.3 else "bone_block"
                elif y > 1:
                    block = "accent"
                d.set(C + x, 6 + y, C + z, block)

# ------------------------------------------------------------------------------------------------ The hoops

def iron(dx, dz, r):
    """Seen from below: a dark band with gold in the middle and an ember at every arm."""
    angle = math.degrees(math.atan2(dx, -dz)) % 45
    return "accent" if 6 < angle < 39 else "gilded_blackstone"


def thorns(y, r1, r2, step):
    """A rim of ironwork: a low rail with spikes of three lengths."""
    hoop(y, r1, r2, "trim_wall")
    for i in range(int(360 / step)):
        x, z = at(i * step, (r1 + r2) / 2)
        for up in range((3, 1, 2, 1)[i % 4]):
            d.set(x, y + up, z, "trim_wall")


hoop(10, 8.4, 10.45, iron)
thorns(11, 9.4, 10.45, 11.25)
for k in range(8):                                                 # The great candles
    x, z = at(45 * k, 9.0 if k % 2 == 0 else 9.2)
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= x + dx < S and 0 <= z + dz < S:
            d.set(x + dx, 11, z + dz, "gold_block" if dx == dz == 0 else slab("trim"))
    tall = 3 if k % 2 else 4
    for y in range(12, 12 + tall):
        d.set(x, y, z, "calcite")
    d.set(x, 12 + tall, z, "soul_soil"), d.set(x, 13 + tall, z, "soul_fire")
    ix, iz = (C - x) // max(1, abs(C - x)), (C - z) // max(1, abs(C - z))
    d.set(x, 9, z, "trim"), d.set(x, 8, z, "trim_wall"), d.set(x, 7, z, "trim_wall"), d.set(x, 6, z, LANTERN)
for k in range(4):                                                 # Spokes on the four sides, with a lantern on each
    for r in range(2, 8):
        x, z = at(90 * k, r)
        d.set(x, 10, z, "trim" if r != 5 else "gilded_blackstone")
        d.set(x, 11, z, "trim_wall" if r in (5,) else None)
    x, z = at(90 * k, 5)
    pendant(x, 9, z, 2)
for k in range(8):                                                 # Between them small ones, and lanterns at two heights
    for off, long in ((15, 1), (30, 1), (22.5, 3)):
        x, z = at(45 * k + off, 9)
        d.set(x, 11, z, CANDLES)
        if off == 22.5:
            sx, sz = (1 if x > C else -1), (1 if z > C else -1)    # Gems set in gold, to be seen from below
            tall = abs(z - C) > abs(x - C)
            for along, across, block in ((8, 4, "sea_lantern"), (9, 4, "sea_lantern"), (8, 5, "gold_block"), (9, 3, "gold_block")):
                d.set(C + sx * (across if tall else along), 10, C + sz * (along if tall else across), block)
        pendant(x, 9, z, long)

hoop(19, 5.2, 7.2, lambda dx, dz, r: "accent" if r > 5.9 else "trim")
thorns(20, 6.4, 7.2, 22.5)
for k in range(8):
    x, z = at(45 * k + 22.5, 6.3)
    d.set(x, 20, z, "calcite"), d.set(x, 21, z, "calcite"), d.set(x, 22, z, CANDLES)
    d.set(x, 19, z, "sea_lantern")
    pendant(x, 18, z, 2 + k % 2)
for k in range(4):                                                 # Four cages: nobody has been let out
    x, z = at(90 * k, 6)
    d.set(x, 18, z, CHAIN), d.set(x, 17, z, "trim")
    for y in (14, 15, 16):
        for dx, dz in SIDES.values():
            d.set(x + dx, y, z + dz, "iron_bars")
    d.set(x, 13, z, "trim"), d.set(x, 14, z, "soul_lantern[hanging=false]")
    d.set(x, 12, z, "trim_wall")

hoop(25, 2.6, 4.4, "trim")
for k in range(8):
    x, z = at(45 * k, 3.6)
    d.set(x, 26, z, CANDLES)
    pendant(x, 24, z, 1 + k % 2)

# ------------------------------------------------------------------------------------------------ The chains

def link(y, flat, tall=7):
    """One giant link, five wide. The next one, turned a quarter, passes through it."""
    for a in range(-2, 3):
        for h in range(tall):
            x, z = (C + a, C) if flat else (C, C + a)
            inner = ("west" if a > 0 else "east") if flat else ("north" if a > 0 else "south")
            if abs(a) == 2 and 0 < h < tall - 1 or abs(a) < 2 and h in (0, tall - 1):
                d.set(x, y + h, z, "accent")
            elif abs(a) == 2:
                d.set(x, y + h, z, stairs("trim", inner, top=h == 0))


for i, y in enumerate((24, 29, 34)):
    link(y, i % 2 == 0)
d.box(C - 2, TOP, C - 2, C + 2, TOP, C + 2, "trim")
d.save()
