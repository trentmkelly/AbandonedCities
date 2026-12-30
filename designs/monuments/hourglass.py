import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, stairs, slab, log, opposite
import math

# An hourglass that has run out. In the lower bulb the sand has buried a tiny city
S = 11
C = 5
d = Design("hourglass", "The Last Hour", type="park", size=S, monument=True)


def distance(x, z):
    return math.hypot(x - C, z - C)


def disc(y, radius, block):
    d.cylinder(C, y, C, radius, y, block)


def rim(y, radius, top):
    """The outer ring of a disc as stairs that climb inwards, or hang outwards if `top`."""
    for x in range(S):
        for z in range(S):
            if radius - 1 < distance(x, z) <= radius:
                dx, dz = x - C, z - C
                side = ("west" if dx > 0 else "east") if abs(dx) > abs(dz) else ("north" if dz > 0 else "south")
                d.set(x, y, z, stairs("trim", side, top=top))


# Ground: a dial with twelve marks
for x in range(S):
    for z in range(S):
        d.set(x, 0, z, "paving_2" if distance(x, z) <= 5.2 else "paving")
for hour in range(12):
    a = math.radians(hour * 30)
    d.set(round(C + 5 * math.sin(a)), 0, round(C - 5 * math.cos(a)), "accent")

FRAME = "waxed_oxidized_copper_grate"
GLASS = "white_stained_glass"
GLASS_FROM, HALF = 3, 6
# Outer radius of the bulb, layer by layer from the wide end to the neck
BULB = [3.2, 3.2, 3.2, 2.9, 2.3, 1.5]
NECK = GLASS_FROM + HALF
TOP = NECK + 1 + HALF

# The foot and the head
rim(1, 4.5, False)
disc(1, 3.6, "trim")
disc(2, 3.6, "trim")
disc(TOP, 3.6, "trim")
rim(TOP + 1, 4.5, True)
disc(TOP + 1, 3.6, "trim")
disc(TOP + 2, 3.2, slab("trim"))
disc(TOP + 2, 1.5, "trim")

# Bulbs: every block of the solid shape that touches the outside is glass
solid = set()
for i, r in enumerate(BULB):
    for x in range(S):
        for z in range(S):
            if distance(x, z) <= r:
                solid |= {(x, GLASS_FROM + i, z), (x, TOP - 1 - i, z)}
solid |= {(C + a, NECK, C + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if abs(a) + abs(b) < 2}
for x, y, z in solid:
    if any((x + a, y, z + b) not in solid for a, b in SIDES.values()) or \
            any((x, y + u, z) not in solid and GLASS_FROM <= y + u < TOP for u in (-1, 1)):
        # Copper ribs hold the glass, and keep the shape if it breaks
        layer = min(y - GLASS_FROM, TOP - 1 - y)
        out = tuple(sorted((abs(x - C), abs(z - C))))
        rib = out == {0: (2, 2), 1: (2, 2), 2: (2, 2), 3: (2, 2), 4: (1, 2), 5: (1, 1)}.get(layer)
        d.set(x, y, z, FRAME if rib or y == NECK else GLASS)

# Sand, heaped below the neck, and the towers of a small city that has all but gone under
inside = lambda x, y, z: (x, y, z) in solid and d.get(x, y, z) is None
CITY = {(4, 4): ("deepslate_bricks", 3), (6, 4): ("deepslate_tiles", 2), (3, 5): ("deepslate_tiles", 1), (6, 6): ("deepslate_bricks", 1), (4, 7): ("deepslate_tiles", 0), (7, 5): ("deepslate_bricks", 0)}
for x in range(S):
    for z in range(S):
        high = 1 if distance(x, z) < 2.1 else 0
        for up in range(high + 1):
            if inside(x, GLASS_FROM + up, z):
                d.set(x, GLASS_FROM + up, z, "sand")
        if (x, z) in CITY:
            block, more = CITY[x, z]
            for up in range(high, high + more + 1):
                if inside(x, GLASS_FROM + up, z) or d.get(x, GLASS_FROM + up, z) == "sand":
                    d.set(x, GLASS_FROM + up, z, block)
            if inside(x, GLASS_FROM + high + more + 1, z) and more:
                d.set(x, GLASS_FROM + high + more + 1, z, "deepslate_brick_wall" if more > 2 else slab("deepslate_tile"))

# Four turned posts
for a in (-1, 1):
    for b in (-1, 1):
        x, z = C + 3 * a, C + 3 * b
        for y in range(3, TOP):
            d.set(x, y, z, "trim" if y in (3, NECK, TOP - 1) else "trim_wall")
d.save()
