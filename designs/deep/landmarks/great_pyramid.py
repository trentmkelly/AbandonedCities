"""A smooth pyramid that hovers over a pit of its own shape. Its only opening is high up, under the blue capstone. Passages
wind down inside its skin to a maze, and from there up into a bright room where bronze hands hold a crystal ball."""
import os
import random
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
import sculpt
from kit import Design, stairs, slab

d = Design("great_pyramid", "Pyramid", world="deep", type="outer", size=35)
C = 17
BASE, CAP, TIP = 3, 26, 32               # layers: the underside, the first of the capstone, the tip
COPPER, CUT, GRATE = "waxed_copper_block", "waxed_cut_copper", "waxed_copper_grate"
GLOW, DARK = "sea_lantern", "dark_prismarine"


def far(x, z):
    """Distance from the axis, measured in squares instead of circles."""
    return max(abs(x - C), abs(z - C))


def outer(y):
    return 14 - (y - BASE) // 2


def room(y):
    """Half the width of the bright room on this layer; it ends in a point."""
    return 6 if 7 <= y <= 10 else 6 - (y - 9) // 2 if 10 < y <= 22 else -1


def way_in(x, z):
    """The side that a stair at this place climbs towards."""
    dx, dz = C - x, C - z
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")


# ---- The pit, a pyramid upside down, and the pier in it

for x in range(35):
    for z in range(35):
        m = far(x, z)
        d.set(x, 0, z, "paving" if m == 17 else "water")
        for y in range(-12, 0):
            edge = 16 - (-y) // 2
            if m > edge:
                if m <= edge + 1:
                    d.set(x, y, z, DARK)
            else:
                d.set(x, y, z, "water")
        if m <= 10:
            d.set(x, -12, z, GLOW if m in (5, 9) and (x + z) % 2 == 0 else DARK)
        if m == 16:
            d.set(x, 0, z, stairs("trim", {"east": "west", "west": "east", "north": "south", "south": "north"}[way_in(x, z)]))

# ---- The body: one mass, without a joint

for y in range(BASE, TIP + 1):
    r = outer(y)
    for x in range(C - r, C + r + 1):
        for z in range(C - r, C + r + 1):
            m = far(x, z)
            skin = "blue_stained_glass" if y >= CAP else "trim"
            if m < r:
                d.set(x, y, z, GLOW if y >= CAP and m == 0 else skin if y >= CAP or m >= r - 2 else "wall")   # smooth stone behind the mirror
            elif y < CAP and abs(x - C) != abs(z - C) and y > BASE:
                d.set(x, y, z, "light_blue_stained_glass")          # a mirror
            else:
                d.set(x, y, z, skin)
d.set(C, TIP + 1, C, "end_rod[facing=up]")
for x in range(35):                        # the light it seems to stand on
    for z in range(35):
        if far(x, z) in (12, 10) and (x + z) % 2 == 0:
            d.set(x, BASE, z, GLOW)

# ---- The passages: one wide, two high. Each ring is cut once, so that one way round it ends at a wall

PASSAGES, PLUGS = set(), set()


def bore(x1, y1, z1, x2, y2, z2):
    PASSAGES.update((x, y, z) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1) for z in range(z1, z2 + 1))
    d.clear(x1, y1, z1, x2, y2, z2)
    d.box(x1, y1, z1, x2, y2, z2, "water") if y1 <= 0 else None


def ring_way(m, y, skip):
    """A square passage around the axis at distance m, but for the places in `skip`."""
    for x in range(C - m, C + m + 1):
        for z in range(C - m, C + m + 1):
            if far(x, z) == m and (x, z) not in skip:
                bore(x, y, z, x, y + 1, z)
            elif far(x, z) == m:
                PLUGS.update({(x, y, z), (x, y + 1, z)})


def shaft(x, z, dx, dz, y):
    """Down from the ring on layer y to the one two further out, four layers lower."""
    bore(x + dx, y - 4, z + dz, x + dx, y, z + dz)


# There is always a block of wall behind the mirror, so that nothing of this can be seen from outside
bore(C, 24, C - 2, C, 25, C + 4)                       # the one opening, south, under the capstone
bore(C, 21, C - 2, C, 25, C - 2)
ring_way(3, 20, {(C - 1, C - 3), (C - 2, C - 3)})
shaft(C - 3, C + 1, -1, 0, 20)
ring_way(5, 16, {(C - 5, C + 2), (C - 5, C + 3)})
shaft(C + 2, C + 5, 0, 1, 16)
ring_way(7, 12, {(C + 3, C + 7), (C + 4, C + 7)})
shaft(C + 7, C - 4, 1, 0, 12)
ring_way(9, 8, {(C + 9, C - 3), (C + 9, C - 2)})
bore(C + 3, 4, C - 9, C + 3, 9, C - 9)                 # and down into the maze


# ---- The maze under the floor

def dig_maze(seed):
    """Cells two apart, joined at random. Returns the open joints as pairs of cells."""
    chance = random.Random(seed)
    cells = [(i, j) for i in range(9) for j in range(9)]
    seen, stack, joints = {(4, 4)}, [chance.choice([(3, 4), (5, 4), (4, 3)])], set()
    joints.add(((4, 4), stack[0]))                      # the middle hangs on one passage only
    seen.add(stack[0])
    while stack:
        i, j = stack[-1]
        near = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + b) in cells and (i + a, j + b) not in seen]
        if not near:
            stack.pop()
            continue
        to = chance.choice(near)
        joints.add(((i, j), to))
        seen.add(to)
        stack.append(to)
    return joints


def steps_between(joints, a, b):
    ways = {a: 0}
    queue = [a]
    for at in queue:
        for p, q in joints:
            for here, there in ((p, q), (q, p)):
                if here == at and there not in ways:
                    ways[there] = ways[at] + 1
                    queue.append(there)
    return ways[b]


START, END = (6, 0), (4, 7)                             # where the shaft arrives; the hole into the bright room
seed = next(s for s in range(9999) if 13 <= steps_between(dig_maze(s), START, END) <= 18 and steps_between(dig_maze(s), END, (4, 4)) >= 10)
joints = dig_maze(seed)
for (i, j), (k, l) in joints:
    x1, z1, x2, z2 = 9 + 2 * i, 9 + 2 * j, 9 + 2 * k, 9 + 2 * l
    bore(min(x1, x2), 4, min(z1, z2), max(x1, x2), 5, max(z1, z2))
bore(9 + 2 * START[0], 4, C - 9, 9 + 2 * START[0], 5, 9)
bore(min(C + 3, 9 + 2 * START[0]), 4, C - 9, max(C + 3, 9 + 2 * START[0]), 5, C - 9)

# A little light, as often at a false end as on the way
for x, y, z in ((C, 19, C + 3), (C - 5, 15, C + 1), (C + 1, 11, C - 7), (C - 7, 11, C - 3), (C + 9, 7, C - 4), (C - 3, 7, C + 9)):
    d.set(x, y, z, GLOW)
for i, j in ((0, 8), (8, 4), (2, 2), (7, 7), START):
    d.set(9 + 2 * i, 3, 9 + 2 * j, GLOW)


# ---- The bright room

for y in range(6, 25):
    r = room(y)
    for x in range(C - 9, C + 10):
        for z in range(C - 9, C + 10):
            m = far(x, z)
            if y == 6 and m <= 7:
                # Rings within rings
                d.set(x, y, z, "polished_deepslate" if m in (7, 6, 3) else CUT if m == 5 else "purple_stained_glass" if m == 4 and (x + z) % 2 else "polished_calcite")
            elif y > 6 and m <= r:
                d.clear(x, y, z, x, y, z)
            elif y > 6 and r >= 0 and m == r + 1 or y in (23,) and m == 0:
                near = any((x + a, y, z + b) in PASSAGES for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                window = x == C or z == C                  # a glimpse of the light from the dark
                d.set(x, y, z, "white_stained_glass" if y > 10 and abs(x - C) != abs(z - C) and (window or not near) else "smooth_quartz")
            elif y > 6 and m == r + 2 and 11 <= y <= 22 and d.get(x, y, z) == "wall" and (x, y + 1, z) not in PASSAGES | PLUGS and (x, y, z) not in PLUGS:
                d.set(x, y, z, GLOW)
d.clear(C, 6, C + 6, C, 6, C + 6)

# The pedestal, the hands, and what they hold
d.box(C - 2, 7, C - 1, C + 2, 7, C + 1, "polished_deepslate")
d.box(C - 1, 8, C - 1, C + 1, 8, C + 1, "chiseled_deepslate")
for x, z, way in ((C - 3, C, "east"), (C + 3, C, "west")):
    d.box(x, 7, z - 1, x, 7, z + 1, stairs("polished_deepslate", way))
d.box(C - 2, 7, C - 2, C + 2, 7, C - 2, stairs("polished_deepslate", "south"))
d.box(C - 2, 7, C + 2, C + 2, 7, C + 2, stairs("polished_deepslate", "north"))
ball = (C + 0.5, 13.0, C + 0.5)
fingers = []
for side in (-1, 1):
    def at(a, h, b, side=side):
        return (C + 0.5 + side * a, h, C + 0.5 + b)
    fingers.append(sculpt.curve([at(0.7, 8.6, 0), at(0.9, 9.8, 0), at(1.9, 11.0, 0)], [0.8, 0.8, 1.0]))
    fingers.append(sculpt.egg(at(2.2, 11.3, 0), (1.0, 1.3, 1.8)))
    for b in (-2, 0, 2):
        fingers.append(sculpt.curve([at(2.6, 11.4, b * 0.9), at(3.4, 13.0, b), at(3.0, 14.8, b), at(1.8, 15.9, b)], [0.6, 0.5, 0.5, 0.45]))
sculpt.carve(d, [(sculpt.union(*fingers), CUT)], 9, 17, keep=True)
for (x, y, z), block in list(d.blocks.items()):          # scorched where they were closest to the light
    if block.startswith(CUT) and far(x, z) <= 4 and y >= 9:
        near = ((x + 0.5 - ball[0]) ** 2 + (y + 0.5 - 17) ** 2 + (z + 0.5 - ball[2]) ** 2) ** 0.5
        if near < 4.0:
            d.set(x, y, z, block.replace("waxed_cut", "waxed_exposed_cut") if near > 3.2 else block.replace(CUT, "polished_blackstone"))
for x in range(C - 2, C + 3):
    for y in range(11, 16):
        for z in range(C - 2, C + 3):
            r = ((x - C) ** 2 + (y - 13) ** 2 + (z - C) ** 2) ** 0.5
            if r <= 1.75:
                d.set(x, y, z, "light_blue_stained_glass" if r > 0.5 else GLOW)
# The rod from the point of the ceiling, with the red stone at its end
d.box(C, 19, C, C, 22, C, COPPER)
d.set(C, 21, C, "waxed_chiseled_copper")
for x in range(C - 1, C + 2):
    for y in range(16, 19):
        for z in range(C - 1, C + 2):
            if abs(x - C) + abs(y - 17) + abs(z - C) <= 1:
                d.set(x, y, z, "red_stained_glass" if (x, y, z) != (C, 17, C) else "resin_block")

# Seven seats
for x, z, way in ((C - 6, C - 3, "west"), (C - 6, C + 2, "west"), (C + 6, C - 3, "east"), (C + 6, C + 2, "east"),
                  (C - 3, C - 6, "north"), (C, C - 6, "north"), (C + 3, C - 6, "north")):
    d.set(x, 7, z, stairs("polished_deepslate", way))
    d.set(x, 8, z, "polished_deepslate_wall")
d.loot(C, 7, C - 3, "temple", "north")


# ---- The pier, and the vault that hangs in it under the hands

for y in range(-11, BASE):
    r = 3 if y > -9 else 3 + (-8 - y) // 2
    for x in range(C - r, C + r + 1):
        for z in range(C - r, C + r + 1):
            d.set(x, y, z, "wall")
bore(C - 2, -6, C - 2, C + 2, -2, C + 2)
bore(C, -1, C, C, 3, C)
d.set(C, 3, C, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
for x, z in ((C - 3, C), (C + 3, C), (C, C - 3), (C, C + 3)):
    d.box(x, -5, z, x, -3, z, GRATE)
for x in (C - 2, C + 2):
    for z in (C - 2, C + 2):
        d.box(x, -6, z, x, -2, z, "amethyst_block")
        d.set(x, -4, z, GLOW)
d.box(C - 1, -7, C - 1, C + 1, -7, C + 1, "purple_stained_glass")
d.set(C, -8, C, GLOW)
d.set(C, -6, C, "waxed_chiseled_copper")
d.loot(C, -5, C, "vault", "south")
for x, z in ((C - 1, C - 1), (C + 1, C + 1)):
    d.set(x, -6, z, "amethyst_cluster[facing=up]")

# What the others who came here left: at two of the false ends
d.loot(C - 3, 20, C - 3, "records", "south")
d.loot(C + 5, 12, C + 7, "armory", "east")

d.life(C + 4, 11, C + 3, "guardian")
d.save()
