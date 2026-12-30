"""The Watcher: one tower, one eye, no lid.

  Ground  a moat of lava, a clawed foot that grips the hill, and little eyes on stalks that follow whoever comes up the path
  2       the hall behind the keyhole: where a citizen may report another, take a number and wait
  9       the listening room, where the ear trumpets of the outer wall end over the desks of the listeners
  15, 21  the files on every citizen, the living below, the closed cases above; one of them is yours
  27      the watchers' own room: hammocks, eye baths, bad coffee, the duty board
  33      the socket: the winches that turn the eye, and a gallery outside between the claws
  42      behind the eye. The nerve that climbs through all the floors ends here, at a chair
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("watcher", "The Watcher", world="nether")

C = 17.5                                                           # The tower stands in the middle, between two blocks
HALL, LISTEN, FILES, CLOSED, REST, SOCKET, CHAMBER = 2, 9, 15, 21, 27, 33, 42
EY, ER = 47, 9.2                                                   # The middle of the eye, and its radius
FLOORS = (HALL, LISTEN, FILES, CLOSED, REST, SOCKET, CHAMBER)
LAMP, CHAIN, BARS, SPIKE = "redstone_lamp", "iron_chain[axis=y]", "iron_bars", "nether_brick_fence"
BONE, WHITE, VEIN, FLESH = "bone_block", "smooth_quartz", "nether_wart_block", "red_terracotta"
TWIST, RIBS = 3.2, 6
TILT = math.radians(15)                                           # It looks down on the street


# ------------------------------------------------------------------------------------------------ Tools

def at(x, z):
    """Distance from the middle, and the angle clockwise from south as seen from above: west is 90."""
    return math.hypot(x - C, z - C), math.degrees(math.atan2(C - x, z - C)) % 360


def spot(r, a):
    """The block at this distance and angle."""
    return math.floor(C - r * math.sin(math.radians(a)) + 0.5), math.floor(C + r * math.cos(math.radians(a)) + 0.5)


def between(a, one, two):
    return (a - one) % 360 <= (two - one) % 360


def apart(a, b):
    return (a - b + 180) % 360 - 180


def disc(r1, r2, y1, y2, block):
    for x in range(36):
        for z in range(36):
            r, a = at(x, z)
            if r1 < r <= r2:
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block(x, y, z, r, a) if callable(block) else block)


def outwards(x, z):
    dx, dz = x - C, z - C
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


def radius(y):
    """The shaft, thick at the foot, slender in the middle, and flaring into the socket."""
    if y < 16:
        return 8 + 2.7 * ((16 - y) / 16) ** 2
    return 8 + max(0, y - 28) ** 2 * 0.03


def curve(points, t):
    """A Bezier curve through space."""
    while len(points) > 1:
        points = [tuple(p + (q - p) * t for p, q in zip(a, b)) for a, b in zip(points, points[1:])]
    return points[0]


def limb(points, thick, thin, block, power=1.0):
    """A horn, claw or finger along a curve, tapering. `block` gets how far along it is."""
    done = {}
    for i in range(161):
        t = i / 160
        cx, cy, cz = curve(points, t)
        r = thick + (thin - thick) * t ** power
        for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
            for y in range(math.floor(cy - r), math.ceil(cy + r) + 1):
                for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= max(r * r, 0.3) and (x, y, z) not in done:
                        done[x, y, z] = t
    for (x, y, z), t in done.items():
        if 0 <= x < 36 and 0 <= z < 36 and y >= 0:
            made = block(t, x, y, z) if callable(block) else block
            d.set(x, y, z, made)


def ray(a, r, y):
    return C - r * math.sin(math.radians(a)), y, C + r * math.cos(math.radians(a))


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def candles(x, y, z, n=2, colour="black"):
    d.set(x, y, z, f"{colour}_candle[candles={n},lit=true]")


OPEN = {}                                                          # Where stairs cut through a floor


def round_stair(a1, a2, y1, y2, r1=4.9, r2=6.95, material="trim"):
    """Half steps that wind up along the wall, from angle a1 on floor y1 to a2 on floor y2."""
    steps = (y2 - y1) * 2
    for x in range(36):
        for z in range(36):
            r, a = at(x, z)
            part = (a - a1) % 360 / ((a2 - a1) % 360)
            if not r1 < r <= r2 or part >= 1:
                continue
            n = int(part * steps) + 1
            y = y1 + (n + 1) // 2
            for up in range(1, 5):
                if d.get(x, y + up, z) is not None and y + up <= y2:
                    d.blocks.pop((x, y + up, z), None)
                    OPEN.setdefault(y2, set()).add((x, z))
            d.set(x, y, z, slab(material, top=n % 2 == 0))
            if y - 1 > y1 and n % 2:
                d.set(x, y - 1, z, slab(material, top=True))


# ------------------------------------------------------------------------------------------------ The hill, the moat, the path

d.box(0, 0, 0, 35, 0, 35, lambda x, y, z: "grass" if (x * 7 + z * 13 + x * z) % 9 else "cobbles")
disc(-1, 16.2, 0, 0, "cobbles")
disc(12.7, 14.9, -2, -2, "foundation")
disc(12.7, 14.9, -1, 0, "lava")
disc(-1, 12.7, -2, 0, "foundation")
disc(14.9, 16.1, -2, 0, "foundation")
disc(-1, 12.7, 1, HALL, "foundation")
disc(11.7, 12.7, HALL, HALL, lambda x, y, z, r, a: "trim")
disc(14.9, 16.1, 1, 1, lambda x, y, z, r, a: "trim" if a % 30 < 7 else "trim_wall")
disc(14.9, 16.1, 2, 2, lambda x, y, z, r, a: SPIKE if a % 30 < 5 else None)

# ------------------------------------------------------------------------------------------------ The shaft

for y in range(HALL + 1, 40):
    R = radius(y) if y <= 34 else 8

    def skin(x, yy, z, r, a, R=R, y=y):
        rib = abs(apart((a - TWIST * y) % (360 / RIBS) * RIBS, 0)) / RIBS * math.pi / 180 * r
        if r <= R:
            return "wall" if rib > 1.3 else "accent"
        if y <= 33:
            return "accent" if rib <= 1.1 and r <= R + 1 or rib <= 0.7 and r <= R + 1.7 else None
        return None
    disc(R - 1.15 if y > 8 else max(6.95, R - 1.15), R + 1.7, y, y, skin)
for f, block in ((HALL, "paving"), (LISTEN, "gray_wool"), (FILES, lambda x, y, z, r, a: "smooth_quartz" if (x // 2 + z // 2) % 2 else "polished_blackstone"), (CLOSED, "floor"),
                 (REST, "warped_planks"), (SOCKET, "paving_2")):
    disc(-1, radius(f) - 1.1 if f > HALL else 9.6, f, f, block)

# ------------------------------------------------------------------------------------------------ The eye

def eyeball(x, y, z):
    dx, dy, dz = x - C, y - EY, z - C
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def gaze(x, y, z):
    """Seen from the eye itself: to the side, upwards, and forwards."""
    dy, dz = y - EY, z - C
    return x - C, dy * math.cos(TILT) + dz * math.sin(TILT), dz * math.cos(TILT) - dy * math.sin(TILT)


def surface(x, y, z):
    """What the eye is made of at this place of its shell."""
    dx, dy, dz = gaze(x, y, z)
    rho, turn = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 360
    if dz > 0 and rho < 6.8:
        wide = 1.8 if abs(dy) < 2.6 else 1 if abs(dy) < 5.2 else 0
        if abs(dx) < wide:
            return "tinted_glass" if abs(dy) < 4 else "black_concrete"
        if abs(dx) < wide + 1 and abs(dy) < 6 and wide or rho > 5.7:
            return "black_concrete" if rho > 5.7 else "ochre_froglight"
        streak = int(turn // 15) % 3
        if rho > 4.7:
            return "magma_block" if streak else "red_concrete"
        return "shroomlight" if streak != 1 or rho < 3 else "orange_concrete"
    # Veins run in from behind, forking as they come, and stop short of the iris
    behind = math.degrees(math.acos(max(-1, min(1, -dz / max(0.1, eyeball(x, y, z))))))
    for k, reach in enumerate((118, 84, 104, 90, 122, 80, 100, 92)):
        way = k * 45 + 20 + 13 * math.sin(behind / 13 + k * 2)
        near = abs(apart(turn, way)) * math.pi / 180 * max(0.4, rho)
        fork = abs(apart(turn, way + (behind - 55) * 0.7)) * math.pi / 180 * max(0.4, rho)
        if behind < reach and near < 0.75 or 55 < behind < reach - 8 and fork < 0.6:
            return VEIN
    return VEIN if behind < 16 else "calcite" if (x * 5 + y * 3 + z * 7) % 6 == 0 else WHITE


for x in range(7, 29):
    for y in range(36, 58):
        for z in range(7, 29):
            r = eyeball(x, y, z)
            if r <= ER:
                if r > ER - 1.15:
                    d.set(x, y, z, surface(x, y, z))
                elif r > ER - 2.2 and y > CHAMBER and not (gaze(x, y, z)[2] > 0 and math.hypot(*gaze(x, y, z)[:2]) < 6.4):
                    d.set(x, y, z, FLESH if (x * 3 + y * 5 + z * 11) % 5 else VEIN)    # The retina
                else:
                    d.blocks.pop((x, y, z), None)
                    if y == CHAMBER:
                        d.set(x, y, z, "polished_blackstone" if (x + z) % 2 else "polished_blackstone_bricks")
# The rim of the socket, gripping the ball
for x in range(5, 31):
    for z in range(5, 31):
        r, a = at(x, z)
        for y in range(37, 40 if between(a, 325, 35) else 43):
            if eyeball(x, y, z) > ER and r <= 8.0 + (y - 37) * 0.42 and r > 6.9:
                d.set(x, y, z, "accent" if a % 45 < 12 else "wall")

# ------------------------------------------------------------------------------------------------ Gallery, claws and horns

for i, y in enumerate((30, 31, 32)):
    disc(8 + i * 1.0, 9.4 + i * 1.0, y, y, lambda x, yy, z, r, a: stairs("trim", opposite(outwards(x, z)), top=True) if d.get(x, yy, z) is None else None)
disc(7.95, 11.6, SOCKET, SOCKET, "trim")
disc(10.6, 11.6, SOCKET + 1, SOCKET + 1, "trim_wall")
disc(11.6, 12.5, SOCKET, SOCKET, lambda x, y, z, r, a: slab("trim", top=True) if a % 20 < 11 else None)


def claw(t, x, y, z):
    return BONE if t > 0.66 else "accent" if t > 0.6 else "trim" if int(t * 14) % 3 == 0 else "accent"


for a in (47, 133, 227, 313):                                      # Four fingers hold the ball
    limb([ray(a, 8.2, 28), ray(a, 15.5, 31), ray(a, 14.2, 47), ray(a, 7.0, 57)], 1.7, 0.75, claw)
for a in (90, 270):                                                # And two horns say whose it is
    limb([ray(a, 9.0, 35), ray(a, 18.5, 34), ray(a, 17.8, 50), ray(a + (8 if a == 270 else -8), 9.5, 57.4)], 2.3, 0.8,
         lambda t, x, y, z: BONE if t > 0.72 else "trim" if int(t * 18) % 3 == 0 else "roof")

# The foot: five talons over the moat
for a in (36, 108, 180, 252, 324):
    limb([ray(a, 8.3, 19), ray(a, 12.5, 21), ray(a, 14.5, 10), ray(a, 16.3, 0)], 1.8, 1.1, lambda t, x, y, z: "accent" if int(t * 12) % 4 else "trim")
    limb([ray(a, 15.0, 6), ray(a, 15.8, 4), ray(a, 16.6, 0)], 1.35, 0.6, BONE)

for x in range(36):                                                # Thorns on the back of every talon, lashes under the eye
    for z in range(36):
        r, a = at(x, z)
        for y in range(5, 38):
            if (9.2 < r if y < 24 else 12.8 < r and y > 34) and (x + z) % 2 == 0 and d.get(x, y, z) in ("accent", "trim", "wall", "roof") and d.get(x, y + 1, z) is None:
                d.set(x, y + 1, z, SPIKE)
        if r < 10 and between(a, 320, 40) and d.get(x, 39, z) in ("accent", "wall") and d.get(x, 40, z) is None:
            d.set(x, 40, z, SPIKE)

# ------------------------------------------------------------------------------------------------ The way in: a keyhole

d.box(13, 0, 31, 22, 0, 35, "paving")
d.box(14, 0, 35, 21, 0, 35, "paving_2")
d.box(12, 1, 26, 23, 13, 30, lambda x, y, z: "foundation" if y <= 2 else None)
d.clear(13, 3, 28, 22, 3, 31)
for x in range(12, 24):
    for y in range(3, 16):
        dx = abs(x - C)
        if y <= 11 or dx < 5.6 - (y - 11) * 1.4:                   # A hooded front, steep as a cowl
            for z in range(26, 31):
                if at(x, z)[0] > radius(y) - 1.2:
                    edge = dx > 4.6 and y <= 11 or y > 11 and dx >= 4.2 - (y - 11) * 1.4
                    d.set(x, y, z, "accent" if edge or z == 30 and y in (3,) else "wall" if z == 30 or dx > 4 or y > 11 else None)
for x in range(12, 24):
    for y in range(3, 14):
        dx, hole = abs(x - C), math.hypot(x - C, y - 9.5)
        if dx < 4 and y < 13:
            for z in range(26, 30):
                if at(x, z)[0] > radius(y) + 0.1:
                    d.blocks.pop((x, y, z), None)
        if hole <= 2.6 or dx < (2 if y < 6 else 1) and y < 9:
            d.clear(x, y, 25, x, y, 30)
        elif hole <= 3.6 or dx < (3 if y < 6 else 2) and y < 9:
            d.set(x, y, 31, "gold_block")                          # Polished by hopeful hands
d.box(13, 13, 26, 22, 14, 29, lambda x, y, z: "wall" if at(x, z)[0] > radius(y) and d.get(x, y, z) is None and abs(x - C) < 5.6 - (y - 11) * 1.4 else None)
for x in range(14, 22):
    for z in range(26, 30):
        for y in (13, 14, 15):
            if (x + z) % 2 and d.get(x, y, z) and not d.get(x, y + 1, z):
                d.set(x, y + 1, z, SPIKE)
d.clear(15, 3, 25, 20, 8, 28)
d.box(13, HALL, 24, 22, HALL, 31, "paving")
d.box(15, HALL, 24, 20, HALL, 31, "paving_2")
for x in range(13, 23):                                            # Steps and bridge over the moat
    d.box(x, 0, 31, x, 0, 33, "foundation")
    d.set(x, 1, 32, "foundation"), d.set(x, 2, 32, stairs("trim", "north")), d.set(x, 1, 33, stairs("trim", "north"))
for x in (12, 23):
    d.box(x, 0, 31, x, 2, 33, "foundation"), d.set(x, 3, 31, "trim"), d.set(x, 3, 32, "trim"), d.set(x, 4, 31, "trim_wall"), d.set(x, 5, 31, "soul_lantern")
    d.set(x, 3, 33, "trim_wall")
d.box(17, 15, 29, 18, 16, 30, "accent"), d.box(17, 17, 30, 18, 17, 30, SPIKE)
d.blocks.pop((18, 16, 30), None), d.set(18, 16, 30, "accent")

# ------------------------------------------------------------------------------------------------ Little eyes: windows, trumpets, stalks

def on_wall(a, y0, wide, high, make):
    """Draws on the round wall around this angle: make(u, v, off) with u along the wall, v up, off how far it stands out."""
    for y in range(y0 - high, y0 + high + 1):
        R = radius(y)
        for x in range(36):
            for z in range(36):
                r, b = at(x, z)
                u = apart(b, a) * math.pi / 180 * R
                if abs(u) <= wide and R - 1.15 < r <= R + 1:
                    block = make(u, y - y0, 1 if r > R else 0)
                    if block:
                        d.set(x, y, z, block) if block != "air" else d.blocks.pop((x, y, z), None)


def eye_window(a, y):
    def part(u, v, off):
        lid = 1.75 * (1 - (u / 3.4) ** 2)
        if off:                                                    # A heavy brow, and nothing below
            return "trim" if lid < v <= lid + 1.05 and v > 0 else slab("trim", top=True) if -lid - 1.05 <= v < -lid and v < 0 and abs(u) < 2 else "air" if abs(v) <= lid else None
        if abs(v) > lid:
            return None
        return "black_stained_glass" if abs(u) < 0.62 else "shroomlight" if abs(u) < 1.65 else "red_stained_glass"
    on_wall(a, y, 3.3, 3, part)


def gaps(y):
    """The angles between the ribs on this layer."""
    return [(TWIST * y + 30 + 60 * k) % 360 for k in range(RIBS)]


for f, picks in ((FILES, (0, 2, 4)), (CLOSED, (1, 3, 5)), (REST, (0, 1, 2, 3, 4, 5))):
    for k in picks:
        eye_window(gaps(f + 3)[k], f + 3)

EARS = (72, 144, 216, 288)
for a in EARS:                                                     # Ear trumpets, wide as a cart
    for x in range(36):
        for z in range(36):
            for y in range(8, 19):
                dx, dz = x - C, z - C
                ux, uz = -math.sin(math.radians(a)), math.cos(math.radians(a))
                along, off = dx * ux + dz * uz, math.hypot(dx * uz - dz * ux, y - 13)
                if not 7.4 < along < 12.4:
                    continue
                bell = 0.9 + max(0, along - 8.4) ** 1.6 * 0.24
                if off <= bell and (off > bell - 1.0 or along < 9):
                    d.set(x, y, z, "gold_block" if along > 11.5 else "waxed_cut_copper" if int(along) % 2 else "waxed_exposed_cut_copper")
                elif off <= bell:
                    d.blocks.pop((x, y, z), None)


def stalk(x, z, high, facing, big=True):
    """An eye on a stalk that looks at whoever stands on that side."""
    dx, dz = SIDES[facing]
    d.set(x, 1, z, "foundation"), d.box(x, 2, z, x, high, z, "trim_wall")
    if big:
        for ex in (-1, 0, 1):
            for ey in (-1, 0, 1):
                for ez in (-1, 0, 1):
                    if abs(ex) + abs(ey) + abs(ez) < 3:
                        front = (ex, ez) == (dx, dz) and ey == 0
                        d.set(x + ex, high + 2 + ey, z + ez, "shroomlight" if front else VEIN if (ex * dx + ez * dz) < 0 and ey <= 0 else WHITE)
        d.set(x + 2 * dx, high + 2, z + 2 * dz, f"polished_blackstone_button[face=wall,facing={facing},powered=false]") if 0 <= x + 2 * dx < 36 and 0 <= z + 2 * dz < 36 else None
    else:
        d.set(x, high + 1, z, "pearlescent_froglight[axis=y]")
        d.set(x + dx, high + 1, z + dz, f"polished_blackstone_button[face=wall,facing={facing},powered=false]")


stalk(3, 32, 4, "east"), stalk(6, 34, 2, "east", False), stalk(1, 28, 3, "south", False)
stalk(32, 32, 3, "west"), stalk(29, 34, 3, "west", False), stalk(34, 28, 2, "south", False)
stalk(3, 3, 3, "north"), stalk(6, 1, 2, "north", False), stalk(1, 7, 2, "west", False)

# Where the closed cases go in the end: an oven at the back, with a slot for the public
d.box(30, 0, 1, 34, 0, 5, "foundation")
d.box(31, 1, 1, 34, 4, 4, "foundation"), d.box(32, 1, 2, 33, 3, 3, "netherrack"), d.clear(32, 2, 2, 33, 3, 3), d.box(32, 2, 2, 33, 2, 3, "fire")
d.box(32, 2, 4, 33, 2, 4, BARS), d.box(31, 5, 1, 34, 5, 4, "trim"), d.box(32, 6, 2, 33, 9, 3, "accent"), d.box(32, 10, 2, 33, 10, 3, "trim_wall")
d.set(30, 1, 3, "barrel[facing=up]"), d.set(30, 1, 2, "barrel[facing=up]"), d.set(30, 2, 2, "barrel[facing=west]")

# ------------------------------------------------------------------------------------------------ Stairs, rails and the nerve

round_stair(60, 200, HALL, LISTEN)
round_stair(215, 340, LISTEN, FILES)
round_stair(355, 120, FILES, CLOSED)
round_stair(135, 260, CLOSED, REST)
round_stair(275, 40, REST, SOCKET)
round_stair(75, 275, SOCKET, CHAMBER, 4.1, 6.2)
for f, holes in OPEN.items():                                      # A rail wherever the floor falls away
    end = {LISTEN: 200, FILES: 340, CLOSED: 120, REST: 260, SOCKET: 40, CHAMBER: 275}[f]
    for x, z in holes:
        for dx, dz in SIDES.values():
            spot_ = (x + dx, z + dz)
            r, a = at(*spot_)
            if spot_ in holes or d.get(spot_[0], f, spot_[1]) is None or d.get(spot_[0], f + 1, spot_[1]) is not None or "slab" in d.get(spot_[0], f, spot_[1]):
                continue
            if r < 7 and not between(a, end - 4, end + 25):
                d.set(spot_[0], f + 1, spot_[1], SPIKE)

for y in range(HALL + 1, CHAMBER + 1):                             # The nerve
    for x in (17, 18):
        for z in (17, 18):
            d.set(x, y, z, "shroomlight" if (y + (x - 17) + 2 * (z - 17)) % 7 == 0 else VEIN if (x + y + z) % 3 else "crimson_hyphae[axis=y]")
for f in FLOORS[1:-1]:
    for x in range(16, 20):
        for z in range(16, 20):
            if d.get(x, f + 1, z) is None and (x in (17, 18) or z in (17, 18)):
                d.set(x, f, z, "crimson_hyphae[axis=y]")

# ------------------------------------------------------------------------------------------------ Furniture

def put(r, a, y, block, only_free=True):
    """Puts something at this distance and angle; `block` may be a function of the side that faces the middle."""
    x, z = spot(r, a)
    if only_free and (d.get(x, y, z) is not None or (x, z) in OPEN.get(y - 1, ())):
        return None
    d.set(x, y, z, block(opposite(outwards(x, z))) if callable(block) else block)
    return x, z


def chest(r, a, y, table):
    x, z = spot(r, a)
    d.loot(x, y, z, table, opposite(outwards(x, z)))


def cut(a, y1, y2, r1, r2, wide=1.1):
    """A doorway through the round wall."""
    for x in range(36):
        for z in range(36):
            r, b = at(x, z)
            if r1 < r <= r2 and abs(apart(b, a)) * math.pi / 180 * r <= wide:
                d.clear(x, y1, z, x, y2, z)


def files(f, one, two, high, seed, skip=()):
    """Card drawers along the wall, with gaps at the windows."""
    def drawer(x, y, z, r, a):
        side = opposite(outwards(x, z))
        if not between(a, one, two) or (x, z) in OPEN.get(f, ()) or d.get(x, y, z) is not None or any(abs(apart(a, each)) < 17 for each in skip):
            return None
        n = (x * 5 + y * 3 + z * 11 + seed) % 7
        return f"chiseled_bookshelf[facing={side}]" if n < 2 else f"barrel[facing={side}]" if n < 5 else "bookshelf" if n < 6 else f"barrel[facing={side},open=true]"
    disc(5.9, 6.95, f + 1, f + high, drawer)


def stack(f, a, high, seed):
    """A free-standing case of drawers, end on to the nerve."""
    for r in (3.6, 4.5):
        x, z = spot(r, a)
        if (x, z) not in OPEN.get(f, ()) and d.get(x, f, z) is not None:
            for y in range(f + 1, f + high + 1):
                side = ORDER[(ORDER.index(outwards(x, z)) + 1 + 2 * ((y + seed) % 2)) % 4]
                d.set(x, y, z, f"chiseled_bookshelf[facing={side}]" if (x + y * 2 + z + seed) % 3 == 0 else f"barrel[facing={side}]")


def lamps(f, places):
    for r, a in places:
        x, z = spot(r, a)
        if d.get(x, f, z) is not None and (x, z) not in OPEN.get(f, ()):
            d.set(x, f, z, LAMP)


# The hall: counters, a rope for the queue, booths for the shy
for x in range(36):                                                # A hedge of thorns round the foot
    for z in range(36):
        r, a = at(x, z)
        if 9.6 < r <= 12.7 and not between(a, 328, 32):
            for y in range(3, 4 + (x * 7 + z * 5 + x * z) % 3 * (r < 11.8)):
                if d.get(x, y, z) is None:
                    d.set(x, y, z, "trim_wall" if y == 3 else SPIKE)
disc(3.6, 4.7, HALL + 1, HALL + 1, lambda x, y, z, r, a: "chiseled_nether_bricks" if between(a, 295, 65) else None)
disc(3.6, 4.7, HALL + 2, HALL + 3, lambda x, y, z, r, a: BARS if between(a, 295, 65) and x not in (16, 19) else "wood" if between(a, 295, 65) and y == HALL + 3 else None)
disc(3.6, 4.7, HALL + 4, HALL + 4, lambda x, y, z, r, a: slab("wood") if between(a, 295, 65) else None)
seat(16, 3, 20, "south"), seat(19, 3, 20, "south")
d.set(20, 3, 20, "barrel[facing=up]"), d.set(15, 3, 20, f"chiseled_bookshelf[facing=south]")
for x in (14, 16, 19, 21):
    for z in (24,):
        d.set(x, 3, z, SPIKE)
for x in (15, 20):
    d.set(x, 3, 24, "iron_chain[axis=x]")
for a in (222, 250, 278, 306):                                     # Booths, so that nobody sees who reports whom
    for r in (7.4, 8.2, 9.0):
        x, z = spot(r, a)
        for y in range(3, 6):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "wood")
for i, a in enumerate((236, 264, 292)):
    put(8.6, a, 3, lambda side: stairs("wood", opposite(side)))
    put(8.6, a, 6, "soul_lantern[hanging=false]" if i == 1 else None)
    put(8.5, a + 9, 3, "lectern[facing=west,has_book=true]")
chest(8.6, 318, 3, "office")
for a in (62, 71, 80, 89, 98, 107, 116):                           # The bench where one waits to be called
    put(8.7, a, 3, lambda side: stairs("polished_blackstone", opposite(side)))
x, z = spot(8.7, 107)
d.set(x, 4, z, "skeleton_skull[rotation=4]")                       # He was number 666; they are now at 41
x, z = spot(8.7, 71)
d.set(x, 4, z, "wither_skeleton_skull[rotation=5]")
put(8.4, 50, 3, "dispenser[facing=up]"), put(8.4, 42, 3, "decorated_pot")
put(8.2, 200, 3, "soul_campfire[lit=true]"), put(8.2, 200, 4, "hopper[facing=down]")    # The box for complaints
put(8.4, 189, 3, "barrel[facing=up]")
put(8.4, 330, 3, "potted_open_eyeblossom")
for a in (20, 90, 160, 250, 320):
    lamps(LISTEN, ((5.6, a),))

# The listeners: a desk under every tube
for a in (72, 144):
    for r in (6.6, 5.7, 4.7, 3.8, 2.9):
        x, z = spot(r, a)
        d.set(x, 14, z, "waxed_copper_block" if r > 6 else "waxed_cut_copper")
for a in (352, 14, 36, 58, 96, 114):
    x, z = spot(6.2, a)
    if (x, z) in OPEN.get(LISTEN, ()):
        continue
    side = outwards(x, z)
    d.set(x, 10, z, "note_block[note=0]" if a % 4 else "wood"), d.box(x, 13, z, x, 14, z, "waxed_lightning_rod[facing=up]"), d.set(x, 12, z, "waxed_lightning_rod[facing=down]")
    if d.get(x, 11, z) is None:
        candles(x, 11, z, 1 + a % 3, "red" if a % 4 else "black")
    px, pz = x - SIDES[side][0], z - SIDES[side][1]
    if d.get(px, 10, pz) is None:
        seat(px, 10, pz, side)
for x, z in ((15, 15), (20, 15), (15, 20), (20, 20)):
    d.set(x, 9, z, "sculk"), d.set(x, 10, z, "sculk_sensor") if d.get(x, 10, z) is None else None
put(4.4, 215, 10, "decorated_pot"), chest(4.4, 235, 10, "books")
stack(LISTEN, 270, 2, 1)
lamps(FILES, ((3.4, 60), (3.4, 150), (3.4, 240), (3.4, 330)))

# The living, in order of guilt
files(FILES, 122, 236, 4, 0, [gaps(FILES + 3)[k] for k in (0, 2, 4)])
for a, n in ((100, 1), (140, 2), (195, 3), (228, 4)):
    stack(FILES, a, 3, n)
put(3.9, 25, 16, "wood"), put(3.9, 40, 16, "lectern[facing=north,has_book=true]"), put(3.9, 25, 17, "white_candle[candles=3,lit=true]")
chest(4.3, 335, 16, "office")
lamps(CLOSED, ((3.4, 60), (3.4, 150), (3.4, 240), (3.4, 330)))

# The closed cases. One drawer stands open, with candles round the book. The name in it is yours
files(CLOSED, 262, 352, 4, 3, [gaps(CLOSED + 3)[k] for k in (1, 3, 5)] + [307])
for a, n in ((20, 1), (75, 2), (110, 4)):
    stack(CLOSED, a, 4, n)
put(6.1, 307, 22, "lectern[facing=north,has_book=true]")
for r, a in ((6.4, 296), (6.4, 318), (5.0, 314), (5.0, 299)):
    put(r, a, 22, "red_candle[candles=3,lit=true]")
for r, a, y in ((6.2, 268, 26), (6.2, 340, 26), (4.6, 20, 26), (5.6, 285, 26)):
    put(r, a, y, "cobweb")
x, z = spot(4.4, 200)
d.loot(x, 22, z, "books", "north"), put(4.4, 185, 22, "decorated_pot"), put(4.5, 215, 22, "decorated_pot")
lamps(REST, ((3.4, 60), (3.4, 330)))

# The watchers' own room. Everyone here has slept with open eyes for years
for a in (52, 84, 112):
    for y in (28, 30):
        cells = [spot(6.1, a - 9), spot(6.1, a), spot(6.1, a + 9)]
        for x, z in cells:
            if (x, z) not in OPEN.get(REST, ()) and d.get(x, y, z) is None:
                d.set(x, y, z, slab("wood", top=y == 28))
        for x, z in (cells[0], cells[-1]):
            if (x, z) not in OPEN.get(REST, ()):
                d.box(x, y + 1, z, x, 32, z, lambda px, py, pz: CHAIN if d.get(px, py, pz) is None else None) if y == 30 else None
for r, a, block in ((4.3, 205, "smoker[facing=south,lit=false]"), (4.3, 220, "polished_blackstone"), (4.3, 238, "cauldron"), (4.3, 255, "wood")):
    put(r, a, 28, block)
put(4.3, 220, 29, "brewing_stand"), put(4.3, 255, 29, "potted_closed_eyeblossom"), put(4.3, 205, 29, "decorated_pot")
put(3.8, 345, 28, "wood_fence"), put(3.8, 345, 29, "wood_pressure_plate"), put(3.2, 320, 28, lambda side: stairs("wood", "west")), put(3.2, 8, 28, lambda side: stairs("wood", "east"))
put(3.6, 290, 28, "potted_open_eyeblossom")
chest(4.4, 178, 28, "kitchen"), chest(4.4, 160, 28, "home")
lamps(SOCKET, ((3.4, 60), (3.4, 240)))

# The socket: winches with chains into the ball, and doors to the gallery
for a in (180, 57, 292):
    cut(a, 34, 36, 6.4, 9, 1.1)
for a, axis in ((20, "x"), (335, "x"), (235, "z"), (265, "z")):
    x, z = spot(3.7, a)
    d.set(x, 34, z, log("wood_beam", axis)), d.set(x, 35, z, f"grindstone[face=floor,facing={'north' if axis == 'x' else 'east'}]")
    for y in range(36, 41):
        if d.get(x, y, z) is None:
            d.set(x, y, z, CHAIN)
        elif y > 36:
            break
chest(3.9, 0, 34, "tools")
for a in (15, 345, 165, 195):                                      # Spyglasses for those who like the fresh air
    x, z = spot(10.2, a)
    side = outwards(x, z)
    d.set(x, 34, z, "trim_wall"), d.set(x, 35, z, f"waxed_lightning_rod[facing={side}]")
for a in (0, 210, 150):
    x, z = spot(8.9, a)
    if d.get(x, 34, z) is None:
        seat(x, 34, z, outwards(x, z))

# Behind the eye
Y = CHAMBER + 1
for x in (17, 18):                                                 # The black of the pupil is thinner where one looks out
    d.box(x, Y + 1, 24, x, Y + 3, 28, lambda x, y, z: "black_stained_glass" if d.get(x, y, z) == "tinted_glass" else None)
for a in (20, 75, 130, 180, 235, 290, 340):
    limb([(C, Y + 1, C - 1), (C, Y + 8, C - 1), ray(a, 4.5, Y + 9), ray(a, 6.6, Y + 6)], 0.75, 0.4,          # The nerve spreads over the retina
         lambda t, x, y, z: None if y < Y + 4 and z > 17 or eyeball(x, y, z) > ER - 1.2 else "shroomlight" if int(t * 30) % 9 == 0 else VEIN)
for x in range(12, 24):                                            # and gathers in a knot over the chair
    for y in range(Y + 4, Y + 13):
        for z in range(11, 23):
            r = math.sqrt((x - C) ** 2 + (y - Y - 8.6) ** 2 * 1.2 + (z - 16.5) ** 2)
            if r < 3.7 and eyeball(x, y, z) < ER - 1.1:
                d.set(x, y, z, "shroomlight" if (x * 5 + y * 3 + z * 7) % 13 == 0 else VEIN if (x + y * 2 + z) % 4 else "crimson_hyphae[axis=y]")
d.box(16, Y, 16, 19, Y + 4, 17, lambda x, y, z: VEIN if (x + y) % 3 else "crimson_hyphae[axis=y]")
d.box(17, Y, 18, 18, Y, 19, "polished_blackstone"), d.clear(17, Y + 1, 18, 18, Y + 3, 19)
d.box(16, Y, 18, 16, Y + 1, 19, "gold_block"), d.box(19, Y, 18, 19, Y + 1, 19, "gold_block")
d.set(17, Y + 1, 18, stairs("polished_blackstone", "north")), d.set(18, Y + 1, 18, stairs("polished_blackstone", "north"))
d.set(17, Y, 19, stairs("polished_blackstone", "north")), d.set(18, Y, 19, stairs("polished_blackstone", "north"))
for x in (16, 19):
    d.set(x, Y + 2, 18, BONE), d.set(x, Y + 3, 18, BONE), d.set(x, Y + 5, 17, "wither_skeleton_skull[rotation=0]")
for a in (305, 322, 338, 22, 38, 55):                              # What the eye saw, and the levers that turn it
    x, z = spot(4.3, a)
    d.set(x, Y, z, "chiseled_polished_blackstone")
    d.set(x, Y + 1, z, {305: "calibrated_sculk_sensor[facing=south]", 322: "lever[face=floor,facing=north,powered=false]", 338: "comparator[facing=south,mode=compare,powered=false]",
                        22: "repeater[facing=south,delay=2,locked=false,powered=false]", 38: "lever[face=floor,facing=north,powered=true]", 55: "red_candle[candles=4,lit=true]"}[a])
for x, z, high in ((12, 17, 1), (12, 18, 3), (13, 17, 2), (13, 18, 0), (12, 19, 0), (13, 19, 1), (12, 16, 0), (13, 16, 1)):    # The city, on a table
    d.set(x, Y, z, "smooth_quartz")
    d.set(x, Y + 1, z, {0: "red_carpet", 1: "nether_brick_wall", 2: "polished_blackstone_wall", 3: "nether_brick_fence"}[high]) if (x, z) != (13, 18) else d.set(x, Y + 1, z, "red_candle[candles=1,lit=true]")
x, z = spot(5.0, 150)
d.loot(x, Y, z, "treasure", "south")
d.save()
