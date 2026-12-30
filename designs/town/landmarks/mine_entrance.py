"""An old mine that a small town grew up around, and a hill that is hollow.

The lower adit goes in under the timber portal, past the shaft with its flooded sump, to the place where the roof came
down. Stairs lead from the shaft to the upper level, whose tramway comes out of the hill's shoulder and runs over a
trestle: ore into the bin, waste onto the heap at the end. A wooden headframe stands on top.

In the lamp room every lamp hangs in its place except one. That one is behind the collapse, and it is still burning.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("mine_entrance", "Old mine", world="town")
S = d.size
rnd = d.random
TOP = 14                       # the flat top of the hill, where the headframe stands
UP = 7                         # floor of the upper level and of the trestle


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def half(x, h, z, material):
    """A slab whose top is `h` halves above the bottom of layer 0."""
    d.set(x, (h - 1) // 2, z, slab(material, top=h % 2 == 0))


def patch(cx, cz, rx, rz, block):
    for x in range(S):
        for z in range(S):
            if math.hypot((x - cx) / rx, (z - cz) / rz) < 0.8 + rnd.random() * 0.3:
                d.set(x, 0, z, block)


# ---------------------------------------------------------------- the ground

d.box(0, 0, 0, S - 1, 0, S - 1, "grass")
patch(18, 24, 17, 9, "coarse_dirt")
patch(12, 25, 6, 7, "gravel")
patch(20, 28, 4, 13, "gravel")
patch(5, 34, 7, 6, "gravel")
d.box(18, 0, 37, 22, 0, 39, "paving")

# ---------------------------------------------------------------- the hill

BLOBS = ((20, 5, 12.5, 12.5, 16), (8, 5, 8.5, 9.5, 13), (30.5, 7, 8, 9.5, 11))
LUMPS = [(rnd.uniform(0, 39), rnd.uniform(0, 19), rnd.uniform(1.5, 3.2), rnd.choice((-2, -1.5, 1.5, 2))) for _ in range(38)]


def hill(x, z):
    h = max(H * (1 - math.hypot((x - cx) / rx, (z - cz) / rz) ** 2.6) for cx, cz, rx, rz, H in BLOBS)
    if h > 0:
        h += sum(up * max(0, 1 - math.hypot(x - cx, z - cz) / r) for cx, cz, r, up in LUMPS)
    if 15 <= x <= 25 and z <= 9:
        h = TOP
    if 16 <= x <= 24 and z <= 15:
        h = max(h, 8 + (x * 7 + z * 3) % 3 - (x in (16, 24)))
    if 3 <= x <= 9 and z <= 11:
        h = max(h, 12 - (x in (3, 9)))
    # The far side drops to the fields in broken steps
    h = min(h, {0: 3.5 + 3.4 * math.sin(x / 2.7), 1: 9 + 3.4 * math.sin(x / 3.4 + 2)}.get(z, TOP), {2: 9, 1: 5, 0: 2}.get(x, TOP) + z % 3)
    return 0 if x > 38 or z > 17 else max(0, min(TOP, round(h)))


HEIGHT = {(x, z): hill(x, z) for x in range(S) for z in range(S)}


def rock(x, y, z):
    """Tilted beds of stone, so that the cliff has a grain."""
    bed = (y + (x + 2) // 7 - z // 6) % 5
    return "andesite" if bed == 0 and rnd.random() < 0.85 else "stone" if rnd.random() < 0.08 else "cobbles"


for (x, z), h in HEIGHT.items():
    for y in range(1, h + 1):
        near = min(HEIGHT.get((x + a, z + b), 0) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if y == h and (h - near < 2 or rnd.random() < 0.35 and h - near < 4):
            d.set(x, y, z, "grass" if rnd.random() < 0.93 else "coarse_dirt")
        elif y > near:
            d.set(x, y, z, rock)
        else:
            d.set(x, y, z, "stone")
    if h:
        d.set(x, 0, z, "stone")


def tunnel(x1, y1, z1, x2, y2, z2):
    """Hollows out a piece of the hill and roughens its walls with ore."""
    d.clear(x1, y1, z1, x2, y2, z2)
    for x in range(x1 - 1, x2 + 2):
        for y in range(y1 - 1, y2 + 2):
            for z in range(z1 - 1, z2 + 2):
                if d.get(x, y, z) in ("stone", "grass", "coarse_dirt") and y > 0 and HEIGHT.get((x, z), 0) > y:
                    r = rnd.random()
                    d.set(x, y, z, "copper_ore" if r < 0.05 else "coal_ore" if r < 0.08 else "cobbles" if r < 0.3 else "tuff" if r < 0.5 else "andesite")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if y1 == 1:
                d.set(x, 0, z, "coarse_dirt" if rnd.random() < 0.4 else "gravel")


def timber_x(x, y, z1, z2, high=3):
    """A timber set across a tunnel that runs along x; the posts stand in niches in the rock."""
    for z in (z1 - 1, z2 + 1):
        d.box(x, y, z, x, y + high - 1, z, "wood_log")
    d.box(x, y + high, z1 - 1, x, y + high, z2 + 1, log("wood_beam", "z"))


def timber_z(z, y, x1, x2, high=3):
    for x in (x1 - 1, x2 + 1):
        d.box(x, y, z, x, y + high - 1, z, "wood_log")
    d.box(x1 - 1, y + high, z, x2 + 1, y + high, z, log("wood_beam", "x"))


NS, EW = "rail[shape=north_south]", "rail[shape=east_west]"

# ---- the lower level
tunnel(19, 1, 9, 21, 3, 17)                                 # main adit
tunnel(17, 1, 3, 23, 4, 8)                                  # shaft chamber
tunnel(24, 1, 5, 29, 3, 7)                                  # east drift
for z in (10, 13):
    timber_z(z, 1, 19, 21)
for x in (24, 27):
    timber_x(x, 1, 5, 7)
d.box(16, 5, 8, 24, 5, 8, log("wood_beam", "x")), d.box(16, 5, 3, 24, 5, 3, log("wood_beam", "x"))
d.box(17, 1, 8, 17, 4, 8, "wood_log"), d.box(23, 1, 8, 23, 4, 8, "wood_log")

# ---- the stairs up, and the upper level
tunnel(5, UP + 1, 3, 9, UP + 3, 5)
tunnel(5, UP + 1, 6, 7, UP + 3, 12)
d.flight(16, 1, 3, "west", 7, under="cobbles")
for x in range(9, 17):
    d.set(x, 0, 3, "stone")
d.box(5, UP, 3, 9, UP, 5, "cobbles"), d.box(5, UP, 6, 7, UP, 12, "coarse_dirt")
for z in (7, 10):
    timber_z(z, UP + 1, 5, 7)

# ---- the shaft, open to the sky, with a flooded sump
d.clear(19, 1, 4, 21, TOP + 1, 6)
d.box(18, -4, 3, 22, 0, 7, "cobbles")
for x in range(19, 22):
    for z in range(4, 7):
        d.box(x, -3, z, x, 0, z, "water")
d.loot(19, -3, 4, "treasure", "south")
for y in range(5, TOP):                                     # cribbing
    for x in range(18, 23):
        for z in range(3, 8):
            if x in (18, 22) or z in (3, 7):
                corner = x in (18, 22) and z in (3, 7)
                d.set(x, y, z, "wood_log" if corner else "wood" if y % 3 else log("wood_beam", "x" if z in (3, 7) else "z"))
for y in range(1, TOP + 2):
    d.set(21, y, 4, "ladder[facing=south]")
    if y < 5:
        d.set(21, y, 3, "wood_log")
for x in (19, 20, 21):
    d.set(x, 1, 7, "wood_fence")
for z in (4, 5, 6):
    d.set(18, 1, z, "wood_fence")
for z in (5, 6):
    d.set(22, 1, z, "wood_fence")
# the cage, stuck half way
d.box(19, 7, 5, 20, 7, 6, "waxed_weathered_cut_copper"), d.box(19, 10, 5, 20, 10, 6, "waxed_weathered_cut_copper")
d.box(19, 8, 5, 20, 9, 6, "iron_bars"), d.clear(20, 8, 5, 20, 9, 5)

# ---- the collapse, the way that somebody dug around it, and what they found
for x in range(28, 32):
    for z in range(5, 8):
        for y in range(1, 4):
            if x >= 29 or y + (z == 6) <= 2:
                d.set(x, y, z, "gravel" if y == 1 and rnd.random() < 0.5 else "cobblestone" if rnd.random() < 0.4 else "stone" if rnd.random() < 0.5 else "coarse_dirt")
d.clear(28, 1, 7, 28, 3, 7)
d.line(28, 3, 5, 30, 1, 6, "stripped_spruce_log[axis=x]"), d.set(29, 2, 7, "wood_log")
tunnel(28, 1, 8, 28, 2, 9), tunnel(28, 1, 10, 32, 2, 10), tunnel(32, 1, 8, 32, 2, 9)
d.set(29, 3, 10, log("wood_beam", "z")), d.set(28, 3, 8, log("wood_beam", "x"))
GX, GY, GZ = 33, 2.0, 5.6
for x in range(28, 39):
    for y in range(1, 8):
        for z in range(1, 11):
            r = math.hypot((x - GX) / 1.05, y - GY, (z - GZ) / 1.05)
            if r < 2.7:
                d.clear(x, y, z, x, y, z)
            elif r < 3.6 and d.get(x, y, z) is not None:
                d.set(x, y, z, "amethyst_block" if rnd.random() < 0.8 else "calcite")
            if r < 2.7 and y == 1:
                d.set(x, 0, z, "smooth_basalt" if rnd.random() < 0.5 else "amethyst_block")
GROWS = {"west": (1, 0, 0), "east": (-1, 0, 0), "down": (0, 1, 0), "south": (0, 0, -1), "north": (0, 0, 1)}
for x in range(30, 37):                                      # crystals on the walls and the ceiling
    for y in range(2, 6):
        for z in range(2, 9):
            if d.get(x, y, z) is None and math.hypot((x - GX) / 1.05, y - GY, (z - GZ) / 1.05) < 2.7 and not (y == 2 and z > 6) and rnd.random() < 0.55:
                sides = [f for f, (dx, dy, dz) in GROWS.items() if d.get(x + dx, y + dy, z + dz) == "amethyst_block"]
                if sides:
                    d.set(x, y, z, f"{rnd.choice(('amethyst_cluster', 'amethyst_cluster', 'large_amethyst_bud'))}[facing={rnd.choice(sides)}]")
d.loot(33, 1, 4, "treasure", "south")
d.set(35, 1, 6, "lantern"), d.set(34, 1, 4, "barrel[facing=up]"), d.set(34, 1, 7, "gray_carpet")

# ---- rails, carts and tools below ground


def cart(x, z, y=1, level=7):
    d.set(x, y, z, f"composter[level={level}]")


for z in range(9, 28):
    d.set(20, 1, z, NS)
d.set(20, 1, 8, "rail[shape=south_east]")
for x in range(21, 28):
    d.set(x, 1, 8 if x < 24 else 6, EW) if x not in (23, 24) else None
d.set(23, 1, 8, "wood_log")
cart(26, 6), cart(20, 15 + 8), cart(20, 24)
d.set(17, 1, 6, "barrel[facing=up]"), d.set(17, 2, 6, "candle[candles=3]"), d.set(17, 1, 5, "crafting_table")
d.set(23, 1, 3, "barrel[facing=south]")
d.set(8, UP + 1, 5, "barrel[facing=up]"), d.loot(9, UP + 1, 5, "tools", "north")
for z in range(4, 33):
    d.set(6, UP + 1, z, NS)

# ---------------------------------------------------------------- the portal

for x in (17, 18, 22, 23):                                    # cheeks of heavy stone, stepped
    for z, h in ((16, 6), (17, 5), (18, 3), (19, 1)):
        if x in (17, 23) or z < 18:
            d.box(x, 1, z, x, h, z, "foundation")
d.box(17, 0, 16, 23, 0, 19, "coarse_dirt")
for z in (16, 17):
    d.clear(19, 1, z, 21, 3, z)
d.box(19, 4, 15, 21, 6, 16, "foundation")
for x in (18, 22):
    d.box(x, 1, 18, x, 4, 18, "wood_log")
d.box(17, 5, 18, 23, 5, 18, log("wood_beam", "x"))
d.box(18, 4, 17, 22, 4, 17, log("wood_beam", "x"))
d.set(19, 4, 18, stairs("wood", "west", top=True)), d.set(21, 4, 18, stairs("wood", "east", top=True))
for x in range(16, 25):                                       # a little gable over it
    h = 9 - abs(x - 20)
    for z in (17, 18, 19):
        d.set(x, h, z, slab("roof") if x == 20 else stairs("roof", "east" if x < 20 else "west"))
    for y in range(6, h):
        d.set(x, y, 18, "wood")
        d.set(x, y, 17, "foundation")
d.set(20, 7, 18, "redstone_lamp")
d.box(25, 1, 19, 25, 3, 19, "wood_log"), d.set(24, 3, 19, "wood_fence"), d.set(24, 2, 19, "bell[attachment=ceiling,facing=south]")
d.set(16, 1, 19, "barrel[facing=up]"), d.set(16, 1, 18, "barrel[facing=south]") if d.get(16, 1, 18) is None else None
d.set(20, 1, 28, "wood_log[axis=x]")

# ---------------------------------------------------------------- the headframe

d.box(16, TOP, 2, 24, TOP, 8, "floor")
d.clear(19, TOP, 4, 21, TOP, 6), d.set(21, TOP, 4, "ladder[facing=south]")
d.clear(21, TOP + 1, 4, 21, TOP + 1, 4)
for x in (19, 20, 21):
    d.set(x, TOP + 1, 7, "wood_fence")
for z in (4, 5, 6):
    d.set(18, TOP + 1, z, "wood_fence")
    if z > 4:
        d.set(22, TOP + 1, z, "wood_fence")
d.set(19, TOP + 1, 3, "wood_fence"), d.set(20, TOP + 1, 3, "wood_fence"), d.set(18, TOP + 1, 3, "wood_fence")
PLAT = 21
for a, b in ((16, 18), (24, 22)):
    for z1, z2 in ((2, 3), (8, 7)):
        d.line(a, TOP + 1, z1, b, PLAT - 1, z2, "wood_log")
for y, r in ((17, 3), (19, 2)):                                # girts
    d.box(20 - r, y, 3, 20 + r, y, 3, log("wood_beam", "x")), d.box(20 - r, y, 7, 20 + r, y, 7, log("wood_beam", "x"))
    d.box(20 - r, y, 4, 20 - r, y, 6, log("wood_beam", "z")), d.box(20 + r, y, 4, 20 + r, y, 6, log("wood_beam", "z"))
d.box(17, PLAT, 3, 23, PLAT, 7, "floor"), d.clear(18, PLAT, 5, 22, PLAT, 5)
for x in range(17, 24):
    for z in range(3, 8):
        if (x in (17, 23) or z in (3, 7)) and (x, z) != (22, 3):
            d.set(x, PLAT + 1, z, "wood_fence")
HUB = PLAT + 3
for z in (4, 6):                                               # the great wheel, bare against the sky
    d.box(20, PLAT, z, 20, HUB - 1, z, "wood_log"), d.set(20, HUB, z, "polished_blackstone")
    d.set(19, PLAT + 1, z, stairs("wood", "east")), d.set(21, PLAT + 1, z, stairs("wood", "west"))
for dx in range(-3, 4):
    for dy in range(-3, 4):
        r = math.hypot(dx, dy)
        if r <= 3.2:
            d.set(20 + dx, HUB + dy, 5, "polished_blackstone" if r < 0.5 else "polished_andesite" if r > 2.3 else "iron_bars")
d.box(19, 11, 5, 19, PLAT - 1, 5, "iron_chain[axis=y]")
for y in range(TOP + 1, PLAT + 1):                             # up to the wheel
    d.set(22, y, 2, "ladder[facing=north]")
    d.set(22, y, 3, d.get(22, y, 3) or "wood_log")
for x, e in ((18, 17), (22, 23)):                               # backstays lean on the brow of the hill
    d.line(x, PLAT - 1, 8, e, HEIGHT[e, 14] + 1, 14, "wood_log")
# winding drum at the edge
d.box(24, TOP + 1, 4, 24, TOP + 1, 6, "polished_basalt[axis=z]"), d.set(24, TOP + 1, 3, "polished_blackstone"), d.set(24, TOP + 1, 7, "polished_blackstone")
d.set(24, TOP + 2, 3, "lever[face=floor,facing=south]")

# the path up the back
d.flight(39, 1, 2, "west", 14, width=1, under="cobbles")
for i in range(14):
    x, y = 39 - i, 1 + i
    d.clear(x, y + 1, 2, x, TOP + 1, 2)
    if i % 2 and i > 1 and HEIGHT[x, 3] <= y:                    # handrail
        d.box(x, HEIGHT[x, 3] + 1, 3, x, y + 1, 3, "wood_fence")

# ---------------------------------------------------------------- the trestle, the ore bin and the heap

for x in (4, 8):                                               # mouth of the upper level
    d.box(x, UP + 1, 12, x, UP + 3, 12, "wood_log")
d.box(3, UP + 4, 12, 9, UP + 4, 12, log("wood_beam", "x"))
END = 32
for z in range(12, END + 1):
    d.box(4, UP, z, 8, UP, z, "wood")
    d.set(4, UP, z, log("wood_beam", "z")), d.set(8, UP, z, log("wood_beam", "z"))
    if z > 12:
        d.set(4, UP + 1, z, "wood_fence")
        d.set(8, UP + 1, z, "wood_fence")
for z in (15, 19, 31):
    for a, b in ((4, 3), (8, 9 if z < 31 else 8)):
        d.line(a, UP - 1, z, b, 1, z, "wood_log")
    d.box(4, UP - 1, z, 8, UP - 1, z, log("wood_beam", "x"))
    d.box(4, 3, z, 8, 3, z, log("wood_beam", "x")), d.set(5, 5, z, stairs("wood", "west", top=True)), d.set(7, 5, z, stairs("wood", "east", top=True))
cart(6, END - 2, UP + 1, 2), d.set(6, UP + 1, END, "wood_log[axis=x]")
d.clear(8, UP + 1, 21, 8, UP + 1, 21)
d.flight(15, 1, 21, "west", 7)
for x in range(9, 16):
    d.set(x, 16 - x + 1, 20, "wood_fence")
    if x % 3 == 0:
        d.box(x, 1, 20, x, 16 - x, 20, "wood_fence")

BZ1, BZ2 = 23, 29
for x in (3, 9):
    for z in (BZ1, 26, BZ2):
        d.box(x, 1, z, x, UP + 1, z, "wood_log")
d.walls(3, 3, BZ1, 9, UP - 1, BZ2, lambda x, y, z: d.get(x, y, z) or "wood")
d.box(4, 2, BZ1 + 1, 8, 2, BZ2 - 1, "wood"), d.box(4, 3, BZ1 + 1, 8, 4, BZ2 - 1, lambda x, y, z: "raw_copper_block" if rnd.random() < 0.15 else "cobblestone" if rnd.random() < 0.5 else "tuff")
for z in range(BZ1 + 1, BZ2):                                   # slots between the sleepers, for dumping
    for x in (5, 7):
        d.set(x, UP, z, trap("north", "top", kind="iron") if z % 2 else "wood")
for x in (3, 9):
    d.box(x, 5, BZ1 + 1, x, 5, BZ2 - 1, lambda x, y, z: d.get(x, y, z) if z == 26 else log("wood_beam", "z"))
for z in (BZ1 + 1, BZ2 - 1):                                     # mouths
    d.set(9, 3, z, "iron_bars"), d.set(10, 3, z, stairs("wood", "west")), d.set(10, 4, z, trap("east", "bottom", True, "iron"))
for z in (BZ1, BZ2):
    d.box(4, 1, z, 8, 1, z, "wood_fence"), d.clear(6, 1, z, 6, 1, z)

for x in range(0, 13):                                           # the heap
    for z in range(29, S):
        r = math.hypot(x - 4.7, (z - 35) * 1.05) + rnd.random() * 0.4
        for y in range(1, 7):
            if r < 6.3 - y * 0.85 and d.get(x, y, z) is None:
                d.set(x, y, z, "coarse_dirt" if math.sin(x * 1.1 + y) + math.sin(z * 0.9 - y) > 1.1 else "cobbles" if rnd.random() < 0.12 else "gravel")

# the ore truck, waiting under the bin
TX, PAINT = 11, "yellow_terracotta"
for z in (22, 23, 27):
    for x in (TX, TX + 2):
        d.set(x, 1, z, "coal_block")
d.box(TX + 1, 1, 21, TX + 1, 1, 28, "polished_blackstone")
d.box(TX, 2, 21, TX + 2, 2, 25, "polished_andesite")
d.walls(TX, 3, 21, TX + 2, 3, 25, PAINT), d.box(TX + 1, 3, 22, TX + 1, 3, 24, "tuff")
d.box(TX, 2, 26, TX + 2, 2, 28, PAINT), d.box(TX, 3, 26, TX + 2, 3, 27, PAINT)
d.box(TX, 4, 26, TX + 2, 4, 26, PAINT)
d.box(TX, 4, 27, TX + 2, 4, 27, "gray_stained_glass"), d.box(TX, 5, 26, TX + 2, 5, 27, "light_gray_concrete")
d.set(TX, 1, 28, "polished_andesite"), d.set(TX + 2, 1, 28, "polished_andesite"), d.set(TX, 1, 26, PAINT), d.set(TX + 2, 1, 26, PAINT)

# ---------------------------------------------------------------- the assay office

AX1, AX2, AZ1, AZ2 = 9, 17, 31, 36
d.box(AX1, 0, AZ1, AX2, 0, AZ2, "floor")
d.walls(AX1, 1, AZ1, AX2, 4, AZ2, "wall")
d.walls(AX1, 1, AZ1, AX2, 1, AZ2, "foundation")
for z in range(AZ1 - 1, AZ2 + 1):
    for x in range(AX1 - 1, AX2 + 2):
        half(x, 10 + (z - AZ1 + 1) // 2, z, "roof")
for x in range(AX1, AX2 + 1):                                     # false front, higher than the house
    for y in range(5, 8 if x in (AX1, AX2) else 9 if x in (AX1 + 1, AX2 - 1) else 10):
        d.set(x, y, AZ2, "wood")
    d.set(x, 8 if x in (AX1, AX2) else 9 if x in (AX1 + 1, AX2 - 1) else 10, AZ2, slab("trim"))
for z in range(AZ1, AZ2):
    for x in (AX1, AX2):
        if z > AZ1 + 1:
            d.set(x, 5, z, "wall")
d.box(11, 8, AZ2, 15, 8, AZ2, "dark_oak_planks"), d.box(13, 6, AZ2, 13, 9, AZ2, "dark_oak_planks")    # a pair of scales on the boards
for x in (11, 15):
    d.set(x, 7, AZ2, "dark_oak_planks"), d.set(x, 6, AZ2, "gold_block")
for x in range(AX1 - 1, AX2 + 2):                                  # porch
    half(x, 9, AZ2 + 1, "roof"), half(x, 8, AZ2 + 2, "roof")
d.box(AX1, 0, AZ2 + 1, AX2, 0, AZ2 + 2, "floor")
for x in (AX1, 13, AX2):
    d.box(x, 1, AZ2 + 2, x, 2, AZ2 + 2, "wood_fence"), d.set(x, 3, AZ2 + 2, "wood_log")
d.door(15, 1, AZ2, "north", open=True)
d.box(11, 2, AZ2, 13, 3, AZ2, "glass_pane"), d.box(AX2, 2, 33, AX2, 3, 34, "glass_pane"), d.box(12, 3, AZ1, 13, 3, AZ1, "glass_pane")
d.set(11, 1, AZ2 + 1, stairs("spruce", "west"))
# counter with the scales, behind it the furnaces and the drawers
d.box(10, 1, 34, 14, 1, 34, "dark_oak_planks"), d.set(12, 2, 34, "brewing_stand"), d.set(13, 2, 34, "white_carpet"), d.set(11, 2, 34, "potted_dead_bush")
d.set(11, 1, 32, "blast_furnace[facing=south]"), d.set(12, 1, 32, "furnace[facing=south]"), d.set(11, 2, 32, "bricks"), d.set(12, 2, 32, "bricks")
d.box(11, 3, 32, 11, 9, 32, "bricks"), d.set(11, 10, 32, "flower_pot")
d.set(13, 1, 32, "cauldron"), d.box(14, 1, 32, 14, 3, 32, "barrel[facing=south]"), d.box(15, 1, 32, 15, 2, 32, "barrel[facing=south]"), d.set(15, 3, 32, "raw_gold_block")
d.loot(16, 1, 32, "office", "south")
d.set(16, 1, 35, "red_carpet"), d.set(15, 1, 35, "red_carpet"), d.set(14, 1, 35, "red_carpet")

# ---------------------------------------------------------------- the changing house and the lamp room

X1, X2, Z1, Z2 = 25, 38, 22, 30
LAMPS = 34
d.box(X1, 0, Z1, X2, 0, Z2, "light_gray_concrete")
d.walls(X1, 1, Z1, X2, 4, Z2, "wall"), d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
top = d.gable_roof(X1 - 1, Z1 - 1, X2 + 1, Z2 + 1, 5, ridge="x", gable="wood")
d.box(LAMPS, 1, Z1 + 1, LAMPS, 5, Z2 - 1, "white_concrete"), d.box(LAMPS, 6, Z1 + 2, LAMPS, 6, Z2 - 2, "white_concrete"), d.box(LAMPS, 7, Z1 + 3, LAMPS, 7, Z2 - 3, "white_concrete")
for x in (X1, 29, 33, X2):                                          # corner boards and a frame
    for z in (Z1, Z2):
        d.box(x, 1, z, x, 4, z, "wood_log")
for x in (29, 33):
    d.box(x, 5, Z1 + 1, x, 5, Z2 - 1, log("wood_beam", "z"))
for z in (Z1, Z2):
    for a in (X1 + 2, 31, 36):
        d.box(a - (a == X1 + 2), 3, z, a, 3, z, "glass_pane")
for x in range(29, 32):                                              # ridge ventilator
    for z in (25, 27):
        d.set(x, top, z, "wood")
    half(x, top * 2 + 4, 25, "roof"), half(x, top * 2 + 4, 27, "roof"), half(x, top * 2 + 5, 26, "roof")
d.door(X1, 1, 26, "east", open=True)
d.door(LAMPS, 1, 24, "east", open=True)
d.door(35, 1, Z1, "south", open=True)
d.box(X1 + 1, 0, 23, X1 + 3, 0, 24, "white_concrete")                    # wash corner
d.box(X1 + 1, 1, 23, X1 + 1, 1, 24, "cauldron"), d.set(X1 + 4, 1, 23, "white_concrete"), d.set(X1 + 4, 2, 23, "white_concrete"), d.set(X1 + 2, 3, 23, "tripwire_hook[facing=south]"), d.set(X1 + 3, 3, 23, "tripwire_hook[facing=south]")
COLOURS = ["blue", "brown", "gray", "blue", "green", "light_gray", "orange"]
for i, x in enumerate(range(30, 34)):                                   # hooks, overalls and boots
    d.set(x, 2, 23, f"{COLOURS[i]}_wall_banner[facing=south]") if i != 1 else d.set(x, 3, 23, "tripwire_hook[facing=south]")
    d.set(x, 1, 23, "polished_blackstone_button[face=floor,facing=south]")
for i, x in enumerate(range(26, 34)):
    d.set(x, 1, 29, stairs("spruce", "south") if i % 4 < 3 else "barrel[facing=up]")
    if x in (28, 30, 32):
        d.set(x, 3, 29, f"{COLOURS[x // 2 - 12]}_wall_banner[facing=north]")
    elif x in (29, 33):
        d.set(x, 3, 29, "tripwire_hook[facing=north]")
for x in range(28, 33):                                                   # a bench down the middle, clothes hoisted to the ceiling
    d.set(x, 1, 26, slab("spruce", top=True))
    if x % 2 == 0:
        d.set(x, 2, 26, "polished_blackstone_button[face=floor,facing=east]")
for x, z, y, c in ((27, 27, 5, "blue"), (28, 25, 4, "gray"), (30, 27, 5, "brown"), (31, 25, 4, "light_gray"), (32, 27, 4, "blue")):
    for yy in range(y + 1, 5 + min(z - Z1 + 1, Z2 + 1 - z)):
        d.set(x, yy, z, "iron_chain[axis=y]")
    d.set(x, y, z, c + "_wool")
d.set(33, 1, 28, "furnace[facing=west]"), d.box(33, 2, 28, 33, 9, 28, "polished_basalt[axis=y]")
d.loot(33, 1, 27, "home", "west")
# lamp room: racks of lamps, the tag board and the canary
LAMP = "waxed_copper_bulb[lit=false,powered=false]"
for z in range(25, 30):
    d.set(37, 1, z, "spruce_planks")
    d.set(37, 2, z, LAMP)
    d.set(37, 3, z, slab("spruce"))
    d.set(37, 4, z, LAMP) if z % 2 else None
d.clear(37, 2, 27, 37, 2, 27)
d.set(36, 1, 29, "smithing_table"), d.set(35, 1, 29, "barrel[facing=up]"), d.set(36, 2, 29, "candle[candles=2]")
d.set(37, 1, 23, "chiseled_bookshelf[facing=west]"), d.set(37, 2, 23, "iron_bars"), d.set(37, 3, 23, "iron_trapdoor[facing=west,half=bottom,open=false]")
for z in range(25, 29):
    for y in (2, 3):
        d.set(35, y, z, "polished_blackstone_button[face=wall,facing=east]") if (y, z) != (3, 27) else None
d.loot(37, 1, 24, "tools", "west")
d.set(36, 0, 26, "yellow_concrete"), d.set(36, 0, 27, "yellow_concrete"), d.set(36, 0, 25, "yellow_concrete")

# ---------------------------------------------------------------- the front: a cart of flowers, a bench, the powder house

d.box(24, 1, 36, 27, 1, 36, "rail[shape=east_west]")
for x in (25, 26):
    d.set(x, 1, 36, "coal_block")
    d.set(x, 2, 36, "grass"), d.set(x, 3, 36, "poppy" if x == 25 else "cornflower")
for x, z, f in ((25, 37, "north"), (26, 37, "north"), (25, 35, "south"), (26, 35, "south"), (24, 36, "east"), (27, 36, "west")):
    d.set(x, 2, z, trap("south" if f == "north" else "north" if f == "south" else "west" if f == "east" else "east", "bottom", True))
d.set(23, 1, 33, stairs("wood", "east")), d.set(23, 1, 32, stairs("wood", "east"))
d.box(32, 0, 34, 36, 0, 37, "cobbles")
d.walls(32, 1, 34, 36, 3, 37, "cobbles")
for x in range(31, 38):                                                      # turf laid over it
    for z in range(33, 39):
        if 32 <= x <= 36 and 34 <= z <= 37:
            d.set(x, 4, z, "grass"), d.set(x, 5, z, rnd.choice(("short_grass", "fern", "bush", None)))
        elif d.get(x, 1, z) is None and not (x == 31 and z in (35, 36)) and rnd.random() < 0.85:
            d.set(x, 1, z, "grass")
            if rnd.random() < 0.85:
                d.set(x, 2, z, "grass")
                if rnd.random() < 0.4:
                    d.set(x, 3, z, "grass")
                    d.set(x, 4, z, "short_grass")
d.door(32, 1, 35, "east", open=True), d.clear(31, 1, 34, 31, 2, 36)
d.set(35, 1, 36, "barrel[facing=up]"), d.set(35, 1, 35, "barrel[facing=up]"), d.set(35, 2, 36, "barrel[facing=west]"), d.set(34, 1, 36, "red_wool"), d.loot(33, 1, 36, "warehouse", "north")
for z in range(20, 38, 2):
    d.set(39, 1, z, "wood_fence")

for _ in range(420):
    x, z = rnd.randrange(S), rnd.randrange(S)
    y = HEIGHT[x, z]
    if d.get(x, y, z) == "grass" and d.get(x, y + 1, z) is None and not (17 <= x <= 23 and z > 18) and not (z == 2 and x > 24):
        d.set(x, y + 1, z, rnd.choice(["short_grass", "short_grass", "short_grass", "fern", "bush", "dandelion"]))
d.save()
