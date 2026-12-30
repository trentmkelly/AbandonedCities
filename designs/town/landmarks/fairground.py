"""A travelling fair that never travelled on.

One walks in through the mouth of a sun, past the ticket booth, on to a trodden square. West: shooting gallery, carousel,
bumper cars. East: helter-skelter and the tent of wonders. At the back the big wheel, and behind it the showmen's wagons.
The wheel can be climbed: a ladder to the hub, a second along the upright spoke, and a catwalk into the top gondola, where
somebody made a home. One horse is missing from the carousel; it stands in the grass behind the wagons.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, SIDES, ORDER, opposite

d = Design("fairground", "Fairground", world="town")
S = d.size
rnd = d.random
POLE = "lightning_rod[facing=up]"


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def polar(cx, cz, radius):
    """Every column within `radius`, with its distance and its angle: 0 is east, 90 south, 180 west, 270 north."""
    for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
        for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
            r = math.hypot(x - cx, z - cz)
            if r <= radius:
                yield x, z, r, math.degrees(math.atan2(z - cz, x - cx)) % 360


def cone(cx, cz, radius, y, height, colours, sectors, bend=1.0, turn=0.0):
    """A striped tent roof, one block thick, with its edge on layer y. `bend` above 1 makes it sag."""
    top = {}
    for x, z, r, angle in polar(cx, cz, radius):
        top[x, z] = y + int(height * (1 - r / (radius + 0.5)) ** bend)
        block = colours[int((angle + turn) / 360 * sectors) % len(colours)]
        for h in range(top[x, z], top[x, z] + 1):
            d.set(x, h, z, block)
    for (x, z), h in list(top.items()):                 # close the steps where it is steep
        lower = min((top.get((x + a, z + b), h) for a, b in SIDES.values()), default=h)
        for fill in range(lower + 1, h):
            d.set(x, fill, z, d.get(x, h, z))
    return max(top.values())


# ---------------------------------------------------------------- the ground

for x in range(S):
    for z in range(S):
        n = rnd.random()
        square = 21 <= x <= 38 and 19 <= z <= 46
        lane = 24 <= x <= 32 and z > 44 or 18 <= x <= 40 and 16 <= z < 21 or 19 <= x <= 40 and 25 <= z <= 27
        yard = 42 <= x <= 52 and 7 <= z <= 14
        if square or lane:
            d.set(x, 0, z, "dirt_path" if n < 0.55 else "coarse_dirt" if n < 0.85 else "gravel")
        elif yard:
            d.set(x, 0, z, "coarse_dirt" if n < 0.6 else "grass")
        else:
            d.set(x, 0, z, "grass" if n < 0.9 else "coarse_dirt")
for z in range(50, S):
    d.box(26, 0, z, 30, 0, z, "paving")

# ---------------------------------------------------------------- the gate: a sun with its mouth open

GX, GY = 28, 6
for x in range(18, 39):
    for y in range(1, 16):
        r = math.hypot(x - GX, y - GY)
        angle = math.degrees(math.atan2(y - GY, x - GX)) % 360
        if r <= 6.4:
            d.set(x, y, 52, "yellow_concrete" if r <= 5.5 else "orange_concrete")
            d.set(x, y, 51, "wood")
        elif r <= 8.4 - abs((angle % 30) - 15) * 0.15:
            d.set(x, y, 52, "orange_terracotta" if int(angle // 30) % 2 else "yellow_terracotta")
for z in (51, 52, 53):
    d.clear(26, 1, z, 30, 4, z)
d.box(25, 1, 53, 25, 4, 53, "red_concrete"), d.box(31, 1, 53, 31, 4, 53, "red_concrete")
d.box(25, 5, 53, 31, 5, 53, "red_concrete")
for x in (26, 27, 28, 29, 30):
    d.set(x, 4, 53, "white_concrete" if x != 29 else None)      # one tooth is gone
d.box(26, 5, 52, 30, 5, 52, "white_concrete")
for sign in (-1, 1):
    a = GX + 3 * sign
    d.box(a, 8, 52, a + sign, 9, 52, "white_concrete")
    d.set(a, 8, 52, "black_concrete"), d.set(a, 9, 52, "white_concrete")
    d.box(a - sign, 10, 53, a + sign, 10, 53, "orange_concrete") if sign < 0 else d.box(a, 10, 53, a + 2, 10, 53, "orange_concrete")
    d.set(GX + 4 * sign, 6, 53, "red_terracotta")
    d.box(GX + 6 * sign, 1, 50, GX + 6 * sign, 7, 50, "wood_beam[axis=y]"), d.box(GX + 5 * sign, 1, 51, GX + 5 * sign, 1, 49, "wood")
d.set(28, 7, 53, "orange_concrete"), d.set(28, 6, 53, "orange_concrete")
for x, y in ((22, 6), (34, 6), (24, 11), (32, 11), (28, 12)):
    d.set(x, y, 53, "redstone_lamp")
for x in [*range(1, 19), *range(38, 55)]:               # a fence that gives up after a while
    if rnd.random() < 0.85 and x not in (9, 10, 45, 46):
        d.set(x, 1, 54, "wood_fence")

# ---------------------------------------------------------------- the big wheel

WX, WY, WR, ZA, ZB = 29, 19, 13, 10, 14                 # its middle, radius, and the planes of its two rims
FAR, NEAR = 8, 16                                       # the trestles behind and in front
for z in (ZA, ZB):
    for k in range(6):
        a = math.radians(60 * k + 30)
        d.line(WX, WY, z, WX + round(math.cos(a) * WR), WY + round(math.sin(a) * WR), z, "accent")
    for x in range(WX - 14, WX + 15):
        for y in range(WY - 14, WY + 15):
            r, angle = math.hypot(x - WX, y - WY), math.degrees(math.atan2(y - WY, x - WX)) % 360
            if abs(r - WR) < 0.56:
                d.set(x, y, z, "red_concrete" if int((angle + 5) // 10) % 3 == 0 else "accent")
            elif r < 1.6:
                d.set(x, y, z, "red_concrete")
            elif r < 2.5:
                d.set(x, y, z, "yellow_concrete")
d.box(WX, WY, FAR, WX, WY, NEAR, "iron_block")
for z in (FAR, NEAR):
    for sign in (-1, 1):
        d.line(WX, WY, z, WX + 9 * sign, 1, z, "wood_beam[axis=y]")
        d.box(WX + 9 * sign - 1, 1, z - 1 if z > 10 else z, WX + 9 * sign + 1, 1, z if z > 10 else z + 1, "foundation")
    for y in (9,):
        half = round((WY - y) / 2)
        d.box(WX - half, y, z, WX + half, y, z, "wood_beam[axis=x]")
CANOPIES = ["red", "yellow", "light_blue", "lime", "orange", "purple"]


def gondola(k, floor_only=False):
    a = math.radians(30 * k - 90)
    cx, cy = WX + round(math.cos(a) * WR), WY + round(math.sin(a) * WR)
    colour = CANOPIES[k % 6]
    askew = k == 2
    d.box(cx, cy, ZA, cx, cy, ZB, "wood_beam[axis=z]")
    for dx in range(-2, 3):
        drop = round(dx * -0.7) - 1 if askew else 0      # it has lost a bolt on the outer side
        put = lambda y, z, block: d.set(cx + dx, cy + y + drop, z, block)
        for z in (11, 12, 13):
            corner = abs(dx) == 2 and z != 12
            put(-5, z, colour + "_concrete" if abs(dx) == 2 or z != 12 else "wood")
            if abs(dx) == 2:
                put(-4, z, colour + "_concrete")
            elif z != 12 and dx:
                put(-4, z, "wood_fence")
            elif z == 12 and dx:
                put(-4, z, stairs("wood", "east" if dx > 0 else "west"))
            if corner:
                put(-3, z, "iron_bars"), put(-2, z, "iron_bars")
            put(-1, z, colour + "_wool" if dx % 2 == 0 else "accent")
    if askew:
        d.set(cx, cy - 1, 12, "iron_chain[axis=y]"), d.set(cx - 1, cy, 12, "iron_chain[axis=y]")
    return cx, cy


for k in range(12):
    gondola(k)
# getting on, at the bottom
d.box(WX - 5, 1, 14, WX + 5, 1, 17, "wood")
d.clear(WX, 2, 13, WX, 2, 13)
for x in range(WX - 5, WX + 6):
    if abs(x - WX) > 2:
        d.set(x, 2, 17, "wood_fence")
d.box(WX - 2, 1, 18, WX + 2, 1, 18, stairs("wood", "north"))
d.box(WX + 3, 2, 14, WX + 5, 2, 14, "wood"), d.set(WX + 4, 3, 14, "lever[face=floor,facing=north]"), d.set(WX + 5, 3, 14, "red_wool")
# the ladder to the hub, up the king post
d.box(WX, 2, NEAR, WX, WY, NEAR, "wood_beam[axis=y]")
d.box(WX - 2, WY, 15, WX + 2, WY, 18, slab("wood", True))
d.set(WX, WY, 15, "iron_block"), d.set(WX, WY, NEAR, "wood")
d.box(WX, 2, 17, WX, WY, 17, "ladder[facing=south]")
for x in range(WX - 2, WX + 3):
    d.set(x, WY + 1, 18, "wood_fence")
for z in (16, 17):
    d.set(WX - 2, WY + 1, z, "wood_fence"), d.set(WX + 2, WY + 1, z, "wood_fence")
# and on along the upright spoke
d.box(WX, WY + 1, ZB, WX, WY + WR, ZB, "wood")
d.box(WX, WY + 1, 15, WX, WY + WR - 4, 15, "ladder[facing=south]")
HOME = WY + WR - 5                                      # floor of the top gondola
d.box(WX + 1, HOME, 15, WX + 3, HOME, 15, slab("wood", True)), d.box(WX - 1, HOME, 15, WX - 1, HOME, 15, slab("wood", True))
d.box(WX + 1, HOME, ZB, WX + 2, HOME, ZB, slab("wood", True))
d.set(WX + 3, HOME + 1, 15, "wood_fence"), d.box(WX + 1, HOME + 1, 16, WX + 3, HOME + 1, 16, None)
d.box(WX - 1, HOME + 1, 11, WX + 1, HOME + 1, 13, lambda x, y, z: "gray_carpet")
d.clear(WX + 1, HOME + 2, ZB, WX + 1, HOME + 2, ZB)
d.bed(WX, HOME + 1, 11, "west", "red")
d.set(WX + 1, HOME + 1, 11, "barrel[facing=up]"), d.set(WX + 1, HOME + 2, 11, "candle[candles=3]")
d.loot(WX - 1, HOME + 1, 13, "treasure", "east")
d.set(WX, HOME + 1, 13, "flower_pot")
d.set(WX, WY + WR + 1, 12, "wood"), d.box(WX, WY + WR + 2, 12, WX, WY + WR + 3, 12, "wood_fence")

# ---------------------------------------------------------------- the carousel

CX, CZ = 12, 36
for x, z, r, angle in polar(CX, CZ, 9.4):
    if r <= 8.5:
        d.set(x, 1, z, "wood" if r <= 7.6 else "red_concrete" if int(angle / 22.5) % 2 else "accent")
        d.set(x, 0, z, "wood")
    else:
        d.set(x, 1, z, slab("wood"))
        d.set(x, 0, z, "coarse_dirt")
for x, z, r, angle in polar(CX, CZ, 8.9):
    if r > 7.9:
        d.set(x, 7, z, "accent" if int(angle / 22.5) % 2 else "red_concrete")
        if int(angle / 11.25) % 2:
            d.set(x, 6, z, trap("north" if abs(math.sin(math.radians(angle))) > 0.7 else "west", "top"))
peak = cone(CX, CZ, 8.9, 8, 6, ("red_wool", "accent"), 16)
d.set(CX, peak + 1, CZ, "yellow_concrete"), d.set(CX, peak + 2, CZ, "wood_fence"), d.set(CX, peak + 3, CZ, "red_wool")
for x, z, r, angle in polar(CX, CZ, 2.4):                # the drum, with mirrors and an organ
    if r > 1.5:
        for y in range(2, 9):
            d.set(x, y, z, "yellow_concrete" if y in (2, 6) else "light_blue_stained_glass" if y > 6 else "white_concrete" if (x + z) % 2 else "light_blue_glazed_terracotta")
d.clear(CX, 2, CZ - 2, CX, 3, CZ - 2), d.set(CX, 0, CZ, "wood")
d.set(CX, 2, CZ, "piston[facing=up]"), d.set(CX, 3, CZ, "iron_block")
d.box(CX, 4, CZ, CX, peak, CZ, "iron_bars"), d.set(CX + 1, 2, CZ, "barrel[facing=up]"), d.loot(CX - 1, 2, CZ, "tools", "north")
for x, tall in ((CX - 1, 3), (CX, 4), (CX + 1, 3)):      # organ pipes on the street side
    d.set(x, 2, CZ + 3, "note_block"), d.box(x, 3, CZ + 3, x, 2 + tall, CZ + 3, POLE)


def animal(x, y, z, facing, coat, leg, saddle=None, neck=1, head=None, snout=None, tail=None, mane=None, pole=True):
    """A wooden animal three blocks long, looking towards `facing`."""
    fx, fz = SIDES[facing]
    at = lambda f, up, block: d.set(x + fx * f, y + up, z + fz * f, block)
    at(-1, 0, leg), at(1, 0, leg)
    for f in (-1, 0, 1):
        at(f, 1, coat)
    for up in range(neck):
        at(1, 2 + up, mane if mane and up == 0 and neck > 1 else coat)
    at(1, 2 + neck, head or coat)
    if snout:
        at(2, 2 + neck, snout)
    if tail:
        at(-2, 1, tail)
    if saddle:
        at(0, 2, saddle + "_carpet")
    if pole:
        for up in range(2, 7 - y):
            at(0, up, POLE)


HORSES = [   # angle, facing, and what stands there
    (45, "west", dict(coat="white_concrete", leg="quartz_pillar[axis=y]", saddle="red", snout="white_wool")),
    (0, "south", dict(coat="black_concrete", leg="polished_blackstone_wall", saddle="yellow", snout="black_wool", tail="black_wool")),
    (315, "east", dict(coat="yellow_concrete", leg="wood_fence", saddle="light_blue", neck=2, mane="orange_terracotta", snout="orange_terracotta")),
    (270, "east", dict(coat="light_gray_concrete", leg="light_gray_concrete", saddle="purple", neck=0, head="light_gray_concrete", snout="light_gray_wool")),
    (225, "north", dict(coat="brown_concrete", leg="wood_fence", saddle="lime", snout="brown_wool", tail="brown_wool")),
    (180, "north", dict(coat="pink_concrete", leg="pink_concrete", saddle="blue", neck=0, head="pink_concrete", snout="pink_terracotta")),
    (135, "west", dict(coat="white_concrete", leg="wood_fence", saddle="light_blue", neck=2, head="white_wool", snout="orange_concrete")),
]
for angle, facing, looks in HORSES:
    r = 5.7 if angle % 90 else 5.4
    animal(CX + round(math.cos(math.radians(angle)) * r), 2, CZ + round(math.sin(math.radians(angle)) * r), facing, **looks)
d.box(CX, 2, CZ + 6, CX, 6, CZ + 6, POLE)               # nobody rides here any more
# ... because she got away, and grazes behind the wagons
animal(53, 1, 20, "north", coat="orange_terracotta", leg="wood_fence", saddle="red", snout="orange_terracotta", tail="white_wool", pole=False)
d.box(53, 3, 20, 53, 4, 20, POLE)
d.set(53, 1, 17, "hay_block"), d.set(51, 1, 18, "water_cauldron[level=3]")
for x, z in ((12, 46), (20, 45), (23, 38), (38, 24), (39, 18), (44, 18), (49, 19), (51, 20), (16, 45), (22, 41), (30, 23), (34, 22)):
    d.set(x, 0, z, "podzol")                            # hoof marks

# ---------------------------------------------------------------- bumper cars

BX1, BX2, BZ1, BZ2 = 2, 18, 9, 24
d.box(BX1, 0, BZ1, BX2, 0, BZ2, "wood")
d.box(BX1 + 2, 0, BZ1 + 2, BX2 - 2, 0, BZ2 - 2, lambda x, y, z: "polished_deepslate" if (x // 3 + z // 3) % 2 else "polished_blackstone")
for x in range(BX1 + 1, BX2):
    for z in range(BZ1 + 1, BZ2):
        if (x in (BX1 + 1, BX2 - 1) or z in (BZ1 + 1, BZ2 - 1)) and not (z == BZ2 - 1 and 8 <= x <= 12) and not (x == BX2 - 1 and 15 <= z <= 17):
            d.set(x, 1, z, slab("red_nether_brick" if (x + z) % 4 < 2 else "smooth_quartz"))
for x in (BX1, 7, 13, BX2):
    for z in (BZ1, BZ2):
        d.box(x, 1, z, x, 5, z, "wood_beam[axis=y]")
for z in (14, 19):
    for x in (BX1, BX2):
        d.box(x, 1, z, x, 5, z, "wood_beam[axis=y]")
d.box(BX1, 6, BZ1, BX2, 6, BZ2, "wood")
for x in range(BX1 + 2, BX2 - 1, 3):                     # the wire net the cars drew their current from
    d.box(x, 5, BZ1 + 1, x, 5, BZ2 - 1, "iron_bars")
for z in range(BZ1 + 3, BZ2 - 1, 4):
    d.box(BX1 + 1, 5, z, BX2 - 1, 5, z, "iron_bars")
d.walls(BX1 - 1, 6, BZ1 - 1, BX2 + 1, 6, BZ2 + 1, lambda x, y, z: "redstone_lamp" if (x + z) % 4 == 0 else "blue_concrete")
d.walls(BX1 - 1, 7, BZ1 - 1, BX2 + 1, 7, BZ2 + 1, lambda x, y, z: "yellow_concrete" if (x + z) % 4 < 2 else "blue_concrete")
d.box(BX1, 7, BZ1, BX2, 7, BZ2, "flat_roof")
d.box(BX1 + 4, 8, BZ1 + 4, BX2 - 4, 8, BZ2 - 4, "wood")
d.hip_roof(BX1 + 3, BZ1 + 3, BX2 - 3, BZ2 - 3, 8, "roof", height=2)
for x in range(BX1 + 2, BX2 - 1):                        # the crest: a flash of lightning on a blue board
    top = 11 - abs(x - 10) // 2
    d.box(x, 8, BZ2 + 1, x, top, BZ2 + 1, "blue_concrete"), d.set(x, top + 1, BZ2 + 1, slab("wood"))
for x, y in ((12, 11), (11, 11), (11, 10), (10, 10), (9, 10), (10, 9), (11, 9), (9, 8), (10, 8), (8, 8)):
    d.set(x, y, BZ2 + 1, "yellow_concrete")


def car(x, z, facing, make, rod=True):
    """Two wide and three long; x, z is the left rear corner as the driver sees it."""
    fx, fz = SIDES[facing]
    rx, rz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    for side in (0, 1):
        for f, block in ((0, slab(make)), (1, stairs(make, opposite(facing))), (2, slab(make))):
            d.set(x + rx * side + fx * f, 1, z + rz * side + fz * f, block)
    d.set(x, 1, z, make + "_slab[type=double]")
    if rod:
        d.box(x, 2, z, x, 5, z, POLE)


# They have all been parked round one chair, facing it
car(5, 12, "south", "cut_copper"), car(9, 12, "south", "red_nether_brick"), car(13, 12, "south", "prismarine_brick")
car(4, 17, "east", "purpur"), car(16, 19, "west", "smooth_red_sandstone")
car(6, 22, "north", "oxidized_cut_copper"), car(12, 22, "north", "smooth_quartz")
d.set(10, 1, 18, stairs("wood", "south")), d.set(10, 1, 17, "red_carpet")
car(9, 27, "south", "resin_brick", rod=False)            # and one broke out
d.set(9, 2, 27, POLE)
# the cash box, by the steps on the square
d.box(19, 1, 21, 20, 1, 22, "blue_concrete"), d.box(19, 0, 20, 21, 0, 23, "wood")

# ---------------------------------------------------------------- the shooting gallery

AX1, AX2, AZ1, AZ2 = 3, 17, 46, 52
d.box(AX1, 0, AZ1, AX2, 0, AZ2, "wood")
d.walls(AX1, 1, AZ1, AX2, 4, AZ2, lambda x, y, z: "wood")
d.clear(AX2, 1, AZ1 + 1, AX2, 4, AZ2 - 1)
d.box(AX2, 1, AZ1 + 1, AX2, 1, AZ2 - 2, "red_concrete"), d.box(AX2, 2, AZ1 + 1, AX2, 2, AZ2 - 2, slab("wood"))
for x in range(AX1 - 1, AX2 + 4):                        # a striped roof that dips over the counter
    for z in range(AZ1 - 1, AZ2 + 2):
        y = 5 + (min(z - AZ1 + 1, AZ2 + 1 - z) + 1) // 2 - (1 if x > AX2 + 1 else 0) - (1 if x > AX2 + 2 else 0)
        d.set(x, y, z, "roof_slab[type=double]" if x < 14 else "red_wool" if z % 2 else "accent")
for x in (AX1, AX2):
    d.box(x, 5, AZ1 + 1, x, 6, AZ2 - 1, "wood")
    d.box(x, 7, AZ1 + 2, x, 7, AZ2 - 2, "wood")
d.clear(AX2, 5, AZ1 + 1, AX2, 5, AZ2 - 1)
for z in (AZ1, AZ2):
    d.box(AX2 + 2, 1, z, AX2 + 2, 3, z, "wood_fence")
for x, y in ((x, y) for x in range(7, 14) for y in range(1, 6)):   # a target painted on the street side
    r = math.hypot(x - 10, y - 2.6)
    if r < 3.3 and y < 5:
        d.set(x, y, AZ2, "white_concrete" if 0.8 < r < 1.7 or r > 2.6 else "red_concrete")
for x in (4, 5, 15, 16):
    d.box(x, 1, AZ2, x, 4, AZ2, "white_terracotta" if x % 2 else "red_terracotta")
d.box(8, 1, AZ1 + 1, 8, 6, AZ2 - 1, "light_blue_terracotta")   # painted sky behind the ducks
d.box(8, 1, AZ1 + 1, 8, 2, AZ2 - 1, "lime_terracotta")
d.box(9, 1, AZ1 + 1, 9, 1, AZ2 - 1, "blue_concrete")
for z in range(AZ1 + 1, AZ2):
    if z % 2:
        d.set(9, 2, z, "yellow_wool")
        d.set(9, 3, z, "yellow_carpet")
    else:
        d.set(9, 2, z, "target")
for z in (47, 49, 51):
    d.set(8, 4, z, "target")
d.box(10, 1, AZ2 - 1, 11, 1, AZ2 - 1, "wood")
for x in (10, 11, 12):                                   # tins, and the prizes nobody won
    d.set(x, 1, AZ2 - 1, "wood"), d.set(x, 2, AZ2 - 1, "flower_pot")
for x, colour in ((11, "pink"), (12, "brown"), (13, "white"), (14, "light_blue"), (15, "pink")):
    d.set(x, 3, AZ1 + 1, slab("wood")), d.set(x, 4, AZ1 + 1, colour + "_wool")
d.set(16, 1, AZ1 + 1, "barrel[facing=up]")
d.set(AX2, 2, 49, "wood"), d.set(AX2, 3, 49, "bell[attachment=floor,facing=east]")
d.clear(8, 1, AZ1 + 1, 9, 3, AZ1 + 1), d.door(8, 1, AZ1 + 1, "west")   # behind the ducks
d.set(8, 3, AZ1 + 1, "light_blue_terracotta")
d.bed(5, 1, 50, "south", "brown"), d.loot(4, 1, 47, "armory", "east"), d.set(4, 1, 49, "barrel[facing=up]"), d.set(4, 2, 49, "candle")
d.box(5, 1, 47, 6, 1, 49, "red_carpet"), d.set(7, 1, 51, "hay_block")

# ---------------------------------------------------------------- the helter-skelter

HX, HZ, DECK = 45, 42, 16
TURNS, END = 1.75, 110                                   # how often the slide goes round, and where it lets go
START = END - TURNS * 360
for x, z, r, angle in polar(HX, HZ, 3.3):
    d.set(x, 0, z, "wood")
    if r > 2.15:
        for y in range(1, DECK):
            stripe = int((angle / 360 * 18 + y * 0.9)) % 6 < 3
            d.set(x, y, z, "wall" if stripe else "white_concrete")
for x, z, r, angle in polar(HX, HZ, 3.3):
    d.set(x, DECK, z, "wood")
for x, z, r, angle in polar(HX, HZ, 4.7):
    since = (angle - START) % 360
    if r > 3.3 and since > 135:
        d.set(x, DECK, z, "wood")
        if r > 3.9:
            d.set(x, DECK + 1, z, "wood_fence")
    elif 3.3 < r <= 4.4 and since > 345:
        d.set(x, DECK, z, "wood")
for x, z, r, angle in polar(HX, HZ, 6.0):
    if r <= 3.3:
        continue
    for turn in range(3):
        along = ((angle - START) % 360 + 360 * turn) / 360
        if along > TURNS:
            continue
        h = max(1.0, DECK + 1 - along / TURNS * (DECK - 0.4))
        h = math.floor(h * 2 + 0.5) / 2
        whole = h == int(h)
        if r <= 5.1:
            if d.get(x, int(h) - (1 if whole else 0), z) is None or h < 2:
                d.set(x, int(h) - (1 if whole else 0), z, slab("wood", whole))
        elif d.get(x, int(h), z) is None:
            d.set(x, int(h), z, "yellow_concrete")
for k in range(8):                                       # posts that carry it
    a = math.radians(45 * k + 22.5)
    x, z = HX + round(math.cos(a) * 6), HZ + round(math.sin(a) * 6)
    top = max([y for y in range(1, DECK) for b in [d.get(HX + round(math.cos(a) * 5.4), y, HZ + round(math.sin(a) * 5.4))] if b] or [1])
    if k != 2:
        for y in range(1, top + 1):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "wood_fence")
ring = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
up = ["south", "west", "west", "north", "north", "east", "east", "south"]
first = 5                                                # the door is on the west; start climbing from the north-west
for x, z in ring + [(0, 0)]:
    d.clear(HX + x, 1, HZ + z, HX + x, DECK - 1, HZ + z)
for i in range(DECK):
    x, z = ring[(first + i) % 8]
    y = i + 1
    for clear in range(1, 4):
        if d.get(HX + x, y + clear, HZ + z) and y + clear >= DECK:
            d.clear(HX + x, y + clear, HZ + z, HX + x, y + clear, HZ + z)
    d.set(HX + x, y, HZ + z, stairs("wood", up[(first + i) % 8]))
d.box(HX, 1, HZ, HX, 24, HZ, "wood_beam[axis=y]")
d.clear(HX - 3, 1, HZ, HX - 2, 3, HZ)
for y in (6, 12):
    d.set(HX, y, HZ + 3, "glass_pane"), d.set(HX, y + 1, HZ + 3, "glass_pane"), d.set(HX + 3, y + 1, HZ, "glass_pane")
for x, z in ((-3, -1), (3, -1), (-1, 3), (1, -3), (3, 2), (-3, 2)):
    d.box(HX + x, DECK + 1, HZ + z, HX + x, DECK + 4, HZ + z, "wood_fence")
peak = cone(HX, HZ, 4.8, DECK + 5, 6, ("red_wool", "yellow_wool"), 8)
d.set(HX, peak + 1, HZ, "wood_fence"), d.set(HX, peak + 2, HZ, "yellow_concrete")
d.clear(HX - 3, 1, HZ + 5, HX + 1, 3, HZ + 7), d.box(HX - 2, 1, HZ + 6, HX, 1, HZ + 7, "hay_block"), d.box(HX - 2, 1, HZ + 5, HX, 1, HZ + 5, slab("wood")), d.box(HX + 2, 1, HZ + 3, HX + 3, 1, HZ + 4, None)   # something soft to land on

# ---------------------------------------------------------------- the tent of wonders

TX, TZ = 46, 26


def square(dx, dz):
    return max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * 0.74)


for dx in range(-7, 8):
    for dz in range(-7, 8):
        m, x, z = square(dx, dz), TX + dx, TZ + dz
        along = dx if abs(dz) > abs(dx) else dz
        colour = "purple_wool" if (along // 2) % 2 == 0 else "accent"
        if m <= 6:
            d.set(x, 0, z, "wood" if m < 5.4 else "coarse_dirt")
        if 5.2 < m <= 6:
            d.box(x, 1, z, x, 5, z, colour)
        if m <= 7:
            h = 5 + int(7 * (1 - m / 7.4) ** 1.35)
            d.set(x, h, z, colour if m > 1 else "yellow_wool")
            if h > 6:
                d.set(x, h - 1, z, colour)
        if 6 < m <= 7 and (dx + dz) % 2:
            d.set(x, 4, z, trap("north" if abs(dz) > abs(dx) else "west", "top"))
d.clear(TX - 6, 1, TZ - 1, TX - 6, 3, TZ + 1)
for z in (TZ - 2, TZ + 2):
    d.box(TX - 7, 1, z, TX - 7, 3, z, "purple_wool")
d.box(TX, 1, TZ, TX, 13, TZ, "wood_beam[axis=y]"), d.set(TX, 14, TZ, "wood_fence"), d.set(TX, 15, TZ, "yellow_wool")
# the stage with an empty cage, its door ajar
d.box(TX + 3, 1, TZ - 3, TX + 5, 1, TZ + 3, "wood")
for z in range(TZ - 3, TZ + 4):
    d.box(TX + 5, 2, z, TX + 5, 4, z, "red_wool" if z % 2 else "red_concrete")
for x, z in ((TX + 2, TZ - 1), (TX + 2, TZ + 1)):
    d.set(x, 1, z, slab("wood"))
for z in range(TZ - 1, TZ + 2):
    d.box(TX + 3, 2, z, TX + 3, 4, z, "iron_bars")
d.box(TX + 4, 2, TZ - 2, TX + 4, 4, TZ - 2, "iron_bars"), d.box(TX + 4, 2, TZ + 2, TX + 4, 4, TZ + 2, "iron_bars")
d.box(TX + 3, 2, TZ - 2, TX + 3, 4, TZ - 2, "iron_bars"), d.box(TX + 3, 2, TZ + 2, TX + 3, 4, TZ + 2, "iron_bars")
d.clear(TX + 3, 2, TZ, TX + 3, 3, TZ), d.set(TX + 2, 1, TZ, slab("wood"))
d.set(TX + 4, 2, TZ + 1, "hay_block"), d.set(TX + 4, 2, TZ - 1, "bone_block")
for z in (TZ - 3, TZ - 2, TZ + 2, TZ + 3):               # benches
    d.set(TX, 1, z, stairs("wood", "west")), d.set(TX - 2, 1, z, stairs("wood", "west"))
d.box(TX - 5, 1, TZ, TX - 1, 1, TZ, "red_carpet")
for x, z, wonder in ((TX - 3, TZ - 5, "dragon_egg"), (TX - 1, TZ - 5, "sniffer_egg"), (TX + 1, TZ - 5, "amethyst_block")):
    d.set(x, 1, z, "wood"), d.set(x, 2, z, wonder)
# the fortune teller's corner
d.set(TX - 1, 1, TZ + 4, "purple_carpet"), d.set(TX - 3, 1, TZ + 4, "wood_fence"), d.set(TX - 3, 2, TZ + 4, "purple_carpet")
d.set(TX - 2, 1, TZ + 4, "purple_wool"), d.set(TX - 2, 2, TZ + 4, "white_stained_glass")
d.set(TX - 2, 1, TZ + 5, stairs("purpur", "south")), d.loot(TX + 1, 1, TZ + 5, "books", "north")

# ---------------------------------------------------------------- small stalls on the square

# hook a duck
PX, PZ = 29, 27
for x, z, r, angle in polar(PX, PZ, 3.7):
    if r > 2.6:
        d.set(x, 1, z, "light_blue_concrete" if int(angle / 30) % 2 else "white_concrete")
    else:
        d.set(x, 0, z, "light_blue_concrete"), d.set(x, 1, z, "water")
d.box(PX, 1, PZ, PX + 1, 2, PZ, "yellow_concrete"), d.set(PX - 1, 1, PZ, "yellow_concrete")
d.set(PX + 1, 3, PZ, "yellow_concrete"), d.set(PX + 2, 3, PZ, "orange_concrete")
for x, z in ((-2, -3), (2, -3), (-2, 3), (2, 3)):
    d.box(PX + x, 2, PZ + z, PX + x, 5, PZ + z, "wood_fence")
cone(PX, PZ, 4.6, 6, 4, ("light_blue_wool", "accent"), 12)
# test your strength
d.box(35, 1, 41, 37, 1, 43, "wood"), d.set(36, 1, 44, "red_concrete"), d.set(36, 2, 44, "heavy_weighted_pressure_plate")
for y in range(2, 13):
    d.set(36, y, 42, "red_concrete" if y > 10 else "white_concrete" if y % 2 else "orange_concrete" if y > 6 else "yellow_concrete")
    d.set(35, y, 42, "wood"), d.set(37, y, 42, "wood")
d.box(34, 13, 42, 38, 13, 42, "red_concrete"), d.box(35, 14, 42, 37, 14, 42, "yellow_concrete"), d.set(36, 15, 42, "bell[attachment=floor,facing=south]")
# candyfloss
d.box(35, 1, 34, 37, 1, 35, "pink_concrete"), d.box(35, 2, 34, 37, 2, 35, slab("wood"))
d.set(36, 2, 34, "cauldron"), d.set(35, 1, 36, "wood"), d.set(37, 1, 36, "black_concrete")
d.box(35, 2, 36, 35, 4, 36, "wood_fence")
for x, z, r, angle in polar(36, 35, 2.3):
    d.set(x, 5, z, "pink_wool" if int(angle / 45) % 2 else "accent")
d.set(36, 6, 35, "pink_wool"), d.box(36, 3, 34, 36, 4, 34, "wood_fence")
# ticket booth
d.box(33, 0, 46, 36, 0, 49, "wood")
d.walls(33, 1, 46, 36, 4, 49, "wood")
for x, z in ((33, 46), (36, 46), (33, 49), (36, 49)):
    d.box(x, 1, z, x, 4, z, "red_concrete")
d.box(33, 2, 47, 33, 3, 48, "glass_pane"), d.box(32, 2, 47, 32, 2, 48, slab("wood", True))
d.box(34, 2, 49, 35, 3, 49, "glass_pane")
d.door(36, 1, 47, "west"), d.loot(34, 1, 48, "shop", "north"), d.set(35, 1, 48, stairs("wood", "south")), d.set(34, 1, 47, None)
d.hip_roof(32, 45, 37, 50, 5, "roof"), d.set(34, 8, 47, "yellow_concrete")
# strings of lamps between masts, over the way in
for x in (24, 32):
    for z in (47, 40, 33):
        d.box(x, 1, z, x, 6, z, "wood_fence")
    for z in range(33, 48):
        if (x, 6, z) not in d.blocks:
            d.set(x, 6, z, "iron_chain[axis=z]")
        if z % 7 in (1, 3) and (x, 5, z) not in d.blocks:
            d.set(x, 5, z, "redstone_lamp")
for x, z, facing in ((22, 32, "west"), (22, 34, "west"), (34, 31, "east")):
    d.set(x, 1, z, stairs("wood", facing)), d.set(x, 1, z + 1, stairs("wood", facing))
d.set(34, 1, 37, "barrel[facing=up]"), d.set(23, 1, 36, "barrel[facing=up]")

# ---------------------------------------------------------------- the showmen's wagons


def wagon(x, z, paint, second):
    """Eight long and four wide, with a barrel roof and steps at its west end."""
    d.box(x + 1, 2, z, x + 8, 2, z + 3, "wood")
    for a in (x + 2, x + 7):
        for b in (z, z + 3):
            d.set(a, 1, b, "polished_blackstone")
    d.box(x + 4, 1, z + 1, x + 5, 1, z + 2, "wood_beam[axis=x]")
    d.walls(x + 1, 3, z, x + 8, 5, z + 3, lambda a, b, c: paint if b == 3 else second if b == 5 else paint)
    for a in (x + 1, x + 8):
        for b in (z, z + 3):
            d.box(a, 3, b, a, 5, b, "wood_beam[axis=y]")
    for a in (x + 3, x + 6):
        for b in (z, z + 3):
            d.set(a, 4, b, "glass_pane")
    d.box(x + 1, 6, z, x + 9, 6, z, stairs("roof", "south")), d.box(x + 1, 6, z + 3, x + 9, 6, z + 3, stairs("roof", "north"))
    d.box(x + 1, 6, z + 1, x + 9, 6, z + 2, "roof_slab[type=top]")
    d.box(x, 6, z, x, 6, z + 3, slab("roof"))
    d.clear(x + 1, 3, z + 1, x + 1, 4, z + 1), d.door(x + 1, 3, z + 1, "east")
    d.set(x, 2, z + 1, slab("wood", True)), d.set(x, 2, z + 2, slab("wood", True)), d.set(x, 1, z + 2, None)
    d.set(x - 1, 1, z + 1, "wood"), d.set(x - 2, 1, z + 1, slab("wood"))


def furnish(x, z, blanket, table):
    d.bed(x + 6, 3, z + 1, "east", blanket)
    d.loot(x + 7, 3, z + 2, table, "west")
    d.set(x + 2, 3, z + 2, "smoker[facing=north]"), d.set(x + 3, 3, z + 2, "wood"), d.set(x + 3, 4, z + 2, "flower_pot")
    d.set(x + 4, 3, z + 2, stairs("wood", "south")), d.set(x + 3, 3, z + 1, "red_carpet"), d.set(x + 4, 3, z + 1, "red_carpet")
    d.box(x + 2, 7, z + 2, x + 2, 8, z + 2, "cobblestone_wall")


wagon(45, 2, "green_terracotta", "yellow_terracotta"), furnish(45, 2, "green", "home")
part = d.copy(43, 1, 2, 54, 8, 5)
swap = {"green_terracotta": "red_terracotta", "yellow_terracotta": "wood", "green_bed": "white_bed", "loot:home": "loot:kitchen"}
part = {at: next((block.replace(a, b) for a, b in swap.items() if block.startswith(a)), block) for at, block in part.items()}
d.paste(part, 1, 1, 2)
# round the fire between them
d.set(47, 1, 11, "campfire[lit=false]"), d.set(45, 1, 11, log("wood_log", "z")), d.set(47, 1, 13, log("wood_log", "x")), d.set(48, 1, 13, log("wood_log", "x"))
d.set(49, 1, 10, stairs("wood", "east")), d.set(46, 1, 9, "note_block")
# clothes laid over a rail
for x in range(43, 50):
    d.set(x, 1, 15, "wood_fence")
for x, colour in ((44, "red"), (45, "white"), (47, "light_blue"), (48, "yellow")):
    d.set(x, 2, 15, colour + "_carpet")
# the generator that lit it all, with its cables
d.box(52, 1, 9, 54, 1, 13, "polished_deepslate"), d.box(52, 2, 9, 54, 3, 12, "accent"), d.box(52, 2, 10, 52, 3, 11, "copper_grate")
d.box(53, 4, 10, 53, 5, 10, "iron_bars"), d.set(53, 4, 12, trap("north", kind="iron")), d.set(52, 2, 13, "lever[face=floor,facing=north]")
d.set(14, 1, 3, "wood_log[axis=x]"), d.set(15, 1, 3, "wood_log[axis=x]"), d.set(14, 1, 5, "hay_block"), d.set(15, 1, 5, "hay_block"), d.set(14, 2, 5, "hay_block")

# long grass, coming back
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) == "grass" and (x, 1, z) not in d.blocks and (x, 2, z) not in d.blocks and rnd.random() < 0.22:
            d.set(x, 1, z, rnd.choice(["short_grass"] * 5 + ["fern", "dandelion", "poppy", "oxeye_daisy"]))
d.save()
