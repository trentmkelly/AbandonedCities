"""A launch pad on a flat coast, with its last rocket still standing on it.

  Layer -14..-9   the deluge pump hall, north of the trench, and its sump
  Layer -9        corridors under the pad: blast shelter, cable rooms, the way under the trench, the tunnel that leaves in the south
  Layer -4..7     the flame trench from west to east, under the rocket, with a deflector
  Layer 0         rooms inside the mound: canteen, changing room, relay room; outside the water tower, the oxygen sphere, the bus, the slide-wire shelter
  Layer 7         the top of the mound; the crawler way comes up from the north
  Layer 13        the deck of the mobile launcher, on pedestals across the trench
  Layer 17..113   the rocket, hollow: one can climb through it from the engine bay to the capsule, or come in over the arms
  Layer 13..120   the service tower: floors every ten layers, arms on 33, 53, 73 (drawn back), 83 and 93, and a gantry to jump from
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("launch_pad", "Launch pad", size=79, world="site")
rnd = d.random

HULL, SEAM, ORANGE = "smooth_quartz", "light_gray_concrete", "orange_concrete"
WHITE, PALE, GREY, BLACK = "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
STEEL, DARK = "polished_andesite", "polished_deepslate"
LAMP = "redstone_lamp"
BARS, GLASS = "iron_bars", "glass_pane"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
CHAIN = "iron_chain[axis=y]"
PLASTER = "white_terracotta"
COPPER = "waxed_cut_copper"

C = 39                                          # The middle of the plot
RX, RZ = 30, 39                                 # The axis of the rocket
PAD, DECK, DEEP = 7, 13, -9                     # Tops of the mound and of the launcher, floor of the corridors
Z1, Z2 = 32, 46                                 # The trench
TX1, TX2, TZ1, TZ2 = 47, 59, 33, 45             # The tower
LEVELS = range(DECK, 104, 10)


# ------------------------------------------------------------------------------------------------ Tools

def right(side, turns=1):
    return ORDER[(ORDER.index(side) + turns) % 4]


def empty(x, y, z):
    return d.get(x, y, z) in (None, "air")


def soft(x, y, z, block):
    if empty(x, y, z):
        d.set(x, y, z, block)


def hollow(x1, y1, z1, x2, y2, z2):
    """Takes away everything, above and below the ground."""
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if y <= 0:
                    d.set(x, y, z, "air")
                else:
                    d.blocks.pop((x, y, z), None)


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def chain(axis):
    return f"iron_chain[axis={axis}]"


def ladder(x, y1, z, y2, facing, back=None):
    """Rungs that look towards `facing`; `back` is drawn behind them."""
    dx, dz = SIDES[facing]
    for y in range(y1, y2 + 1):
        d.set(x, y, z, f"ladder[facing={facing}]")
        if back:
            d.set(x - dx, y, z - dz, back)


def chair(x, y, z, looks, material="spruce"):
    d.set(x, y, z, stairs(material, opposite(looks)))


def within(r, cx=RX, cz=RZ):
    """Every column within this distance, with the distance."""
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
            away = math.hypot(x - cx, z - cz)
            if away <= r + 0.01:
                yield x, z, away


def inward(x, z, cx=RX, cz=RZ):
    """The side on which the axis lies."""
    dx, dz = cx - x, cz - z
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")


def tube(p, q, radius, block, over=True):
    """A round bar or pipe from p to q, in any direction. The block may be a function of the distance along it."""
    v = [b - a for a, b in zip(p, q)]
    length = sum(each * each for each in v) or 1
    low = [math.floor(min(a, b) - radius) for a, b in zip(p, q)]
    high = [math.ceil(max(a, b) + radius) for a, b in zip(p, q)]
    for x in range(low[0], high[0] + 1):
        for y in range(low[1], high[1] + 1):
            for z in range(low[2], high[2] + 1):
                t = max(0, min(1, sum((c - a) * b for c, a, b in zip((x, y, z), p, v)) / length))
                if math.dist((x, y, z), [a + b * t for a, b in zip(p, v)]) <= radius and (over or empty(x, y, z)):
                    d.set(x, y, z, block(t * math.sqrt(length)) if callable(block) else block)


SIGN = ["...#...",
        "..###..",
        ".#####.",
        "##.#.##",
        "...#...",
        "...#...",
        "##.#.##",
        "...#...",
        "...#..."]


def sign(put, block=ORANGE, back=None):
    """The mark of the site, an arrow through a line. `put` takes (across from -3 to 3, up from 0 to 8, block)."""
    for j, row in enumerate(SIGN):
        for i, each in enumerate(row):
            if each == "#":
                put(i - 3, 8 - j, block)
            elif back:
                put(i - 3, 8 - j, back)


# ------------------------------------------------------------------------------------------------ The mound and the trench

def rise(x, z):
    """How many layers the mound is high here."""
    a, b = abs(x - C), abs(z - C)
    inset = min(33 - a, 31 - b, (47 - a - b) / 1.4)
    return 0 if inset < 0 else min(PAD, math.floor(inset) + 1)


def burnt(x, y, z):
    """Blacker and blacker towards the fire."""
    away = abs(x - RX) * 0.9 + max(0, y) * 0.5 + rnd.random() * 9 - 4
    if away < 9:
        return rnd.choice([BLACK, "blackstone", "blackstone", "polished_blackstone"])
    if away < 17:
        return rnd.choice(["polished_blackstone_bricks", "polished_blackstone", "blackstone", "cracked_polished_blackstone_bricks"])
    if away < 25:
        return rnd.choice(["deepslate_bricks", "deepslate_bricks", "polished_blackstone_bricks"])
    return "foundation"


def top_of_pad(x, y, z):
    away = math.hypot(x - RX, z - RZ) + rnd.random() * 5
    if away < 15:
        return rnd.choice([GREY, "blackstone", "deepslate_tiles"])
    edge = min(rise(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) < PAD
    if edge:
        return ORANGE if (x + z) // 3 % 2 else WHITE
    return "paving_2" if (x - C) % 9 == 0 or (z - C) % 9 == 0 else "paving"


def mound():
    for x in range(d.size):
        for z in range(d.size):
            high = rise(x, z)
            if not high:
                continue
            d.box(x, 0, z, x, high - 1, z, "foundation")
            a, b = x - C, z - C
            if high == PAD and min(rise(x + 1, z), rise(x - 1, z), rise(x, z + 1), rise(x, z - 1)) >= PAD - 1:
                d.set(x, PAD, z, top_of_pad)
            elif abs(a) + abs(b) > 42.5 and min(33 - abs(a), 31 - abs(b)) > (47 - abs(a) - abs(b)) / 1.4:
                d.set(x, high, z, "paving_2")
            elif 33 - abs(a) < 31 - abs(b):
                d.set(x, high, z, stairs("trim", "west" if a > 0 else "east"))
            else:
                d.set(x, high, z, stairs("trim", "north" if b > 0 else "south"))


def trench():
    for x in range(d.size):
        # The walls, which step down where the mound ends
        out = min(x, 78 - x)
        wall = 0 if out < 5 else 2 if out < 6 else 4 if out < 7 else 6 if out < 8 else PAD
        for z in (Z1 - 2, Z1 - 1, Z2 + 1, Z2 + 2):
            inner = z in (Z1 - 1, Z2 + 1)
            for y in range(-5, wall + 1):
                d.set(x, y, z, burnt(x, y, z) if inner else "foundation")
            if inner and wall == PAD:
                d.set(x, PAD, z, ORANGE if x // 2 % 2 else BLACK)
                d.set(x, PAD + 1, z, BARS)
        # The floor: flat in the middle, and a ramp to either end
        halves = max(-8, min(0, 6 - out))
        for z in range(Z1, Z2 + 1):
            full = halves // 2
            hollow(x, full + 1, z, x, PAD + 3, z)
            d.box(x, -5, z, x, full, z, "foundation")
            d.set(x, full, z, burnt)
            if halves % 2:
                near = abs(x - RX) < 34 and x > 8
                d.set(x, full + 1, z, slab("polished_blackstone_brick" if x < 20 else "trim"))
            elif z == C and abs(x - RX) > 9 and out > 1:
                d.set(x, full, z, "chiseled_polished_blackstone")
    # Piers along the walls, with lamps between them
    for x in range(9, 72, 7):
        for z, side in ((Z1, "south"), (Z2, "north")):
            if abs(x - RX) < 10 or (x, z) == (51, Z2):
                continue
            base = -3 if 14 <= x <= 64 else max(-3, (6 - min(x, 78 - x)) // 2 + 1)
            d.box(x, base, z, x, PAD - 1, z, burnt)
            d.set(x, PAD, z, stairs("polished_blackstone_brick", opposite(side), top=True))
            d.set(x + 3, 3, z - 1 if z == Z1 else z + 1, LAMP)
    # The deflector: a wedge that sends the fire both ways
    for z in range(Z1, Z2 + 1):
        for k in range(0, 10):
            high = [5, 4, 3, 2, 1, 0, -1, -2, -3, -3][k]
            for x, side in ((RX - k, "east"), (RX + k, "west")):
                d.box(x, -4, z, x, high - 1, z, "blackstone")
                if k == 9:
                    d.set(x, high, z, slab("polished_blackstone"))
                elif k == 0:
                    d.set(x, high, z, slab("polished_blackstone_brick"))
                else:
                    d.set(x, high, z, stairs("polished_blackstone_brick", side))
    # Nozzles of the deluge, along the top of both walls
    for x in range(RX - 9, RX + 10, 3):
        d.set(x, PAD - 1, Z1, "hopper[facing=down]")
        d.set(x, PAD - 1, Z2, "hopper[facing=down]")
        d.set(x, PAD, Z1, PALE)
        d.set(x, PAD, Z2, PALE)


def crawler_way():
    """Fifteen wide, two lanes of broken stone for the tracks, up from the north."""
    for z in range(0, 27):
        halves = max(0, min(14, z - 1))
        full = halves // 2
        for x in range(C - 7, C + 8):
            lane = abs(x - C)
            block = "cobbles" if 2 <= lane <= 6 else "paving_2" if lane < 2 else "foundation"
            d.box(x, 0, z, x, full, z, "foundation")
            hollow(x, full + 1, z, x, PAD + 2, z)
            d.set(x, full, z, block)
            if halves % 2:
                d.set(x, full + 1, z, slab("cobbles" if block == "cobbles" else "trim"))
        for x in (C - 8, C + 8):
            if z > 1:
                d.box(x, 0, z, x, full + 1, z, "foundation")
            if z < 22:
                if z % 5 == 1:
                    d.set(x, full + 2 if z > 1 else 1, z, ORANGE)
                    d.set(x, full + 3 if z > 1 else 2, z, LAMP)
                elif z > 1 and z < 22:
                    d.set(x, full + 2, z, "trim_slab")
            else:
                d.set(x, PAD, z, top_of_pad)
                hollow(x, PAD + 1, z, x, PAD + 2, z)
    d.mark(C, 1, 0, "road", "north")


def front():
    """The way in from the south, and the steps up the mound."""
    for z in range(64, 79):
        for x in range(C - 3, C + 4):
            if z > 70:
                d.set(x, 0, z, "road" if abs(x - C) < 3 else "paving")
            else:
                d.set(x, 71 - z, z, stairs("trim", "north"))
        for x in (C - 4, C + 4):
            if z <= 70:
                d.box(x, 0, z, x, min(PAD, 72 - z), z, "foundation")
                d.set(x, min(PAD, 72 - z) + 1, z, ORANGE if z in (64, 70) else "trim_slab" if z < 71 else None)
                if z in (64, 70):
                    d.set(x, min(PAD, 72 - z) + 2, z, LAMP)
            elif z % 3 == 0:
                d.set(x, 1, z, "trim_wall")
                d.set(x, 2, z, LAMP)
    d.box(12, 0, 72, 66, 0, 74, "paving")
    d.box(C - 2, 0, 71, C + 2, 0, 78, "road")


# ------------------------------------------------------------------------------------------------ The launcher

def hole(x, z):
    return math.hypot(x - RX, z - RZ) <= 5.6 or any(math.hypot(x - RX - a, z - RZ - b) <= 2.3 for a in (-6, 6) for b in (-6, 6))


def launcher():
    x1, x2, z1, z2 = 18, 61, 27, 51
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if hole(x, z):
                continue
            rim = x in (x1, x2) or z in (z1, z2)
            away = math.hypot(x - RX, z - RZ) + rnd.random() * 3
            d.set(x, DECK, z, ORANGE if rim else rnd.choice([BLACK, "blackstone", GREY]) if away < 11 else STEEL if (x % 6 == 0 or z % 6 == 3) else PALE)
            if rim or x % 6 == 0 or z in (31, 47):
                d.set(x, DECK - 1, z, GREY)
            elif not hole(x + 1, z) or not hole(x - 1, z):
                d.set(x, DECK - 1, z, DARK)
    # The pedestals
    for x in (21, 38, 57):
        for z in (29, 49):
            for y in range(PAD + 1, DECK - 1):
                w = 1
                d.box(x - w, y, z - w, x + w, y, z + w, GREY if y > PAD + 1 else DARK)
            d.box(x - 1, PAD + 3, z - 1, x + 1, PAD + 3, z + 1, ORANGE)
    # Lamps under the deck and around its edge
    for x in range(24, 60, 6):
        for z in (30, 48):
            d.set(x, DECK - 1, z, LAMP)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                soft(x, DECK + 1, z, BARS)
    for x, z in ((18, 27), (18, 51), (61, 27), (61, 51), (18, 39), (39, 51)):
        d.set(x, DECK + 1, z, ORANGE)
        d.set(x, DECK + 2, z, LAMP)
    # Stairs up from the pad
    for x, z, side in ((34, 57, "north"), (52, 21, "south")):
        d.flight(x, PAD + 1, z, side, 6, 3, material=STEEL, under=None)
        dz = SIDES[side][1]
        across = (x, x + 2) if side == "north" else (x - 2, x)
        for i in range(6):
            for px in (across[0] - 1, across[1] + 1):
                d.set(px, PAD + 1 + i, z + dz * i, GREY)
                d.set(px, PAD + 2 + i, z + dz * i, BARS)
        hollow(across[0], DECK + 1, z + dz * 6, across[1], DECK + 2, z + dz * 6)
    # Clamps that hold the rocket down
    for side in ("west", "north", "east"):
        dx, dz = SIDES[side]
        wx, wz = abs(dz), abs(dx)
        for w in (-1, 0, 1):
            at = lambda r, y, block: d.set(RX + dx * r + wx * w, y, RZ + dz * r + wz * w, block)
            for r in (8, 9, 10):
                at(r, DECK + 1, DARK)
            for r in (8, 9):
                at(r, DECK + 2, ORANGE if w else DARK)
                at(r, DECK + 3, ORANGE if w else DARK)
            at(10, DECK + 2, stairs("polished_deepslate", opposite(side)))
            at(8, DECK + 4, DARK)
            at(9, DECK + 4, stairs("polished_deepslate", opposite(side)))
            at(7, DECK + 4, stairs("polished_deepslate", side, top=True))
            at(7, DECK + 5, stairs("polished_deepslate", opposite(side)))
            if not w:
                at(8, DECK + 5, "lightning_rod[facing=up]")
    for a in (-1, 1):
        for b in (-1, 1):
            x, z = RX + 9 * a, RZ + 9 * b
            d.box(x, DECK + 1, z, x, DECK + 3, z, DARK)
            d.set(x, DECK + 4, z, ORANGE)
            d.line(x - a, DECK + 4, z - b, x - a, DECK + 4, z - b, DARK)
            d.set(x - a, DECK + 3, z, DARK)
            d.set(x, DECK + 3, z - b, DARK)
    for x, y, z, block in ((59, 1, 29, log("stripped_spruce_log", "x")), (60, 1, 29, log("stripped_spruce_log", "x")), (59, 2, 29, "white_wool"), (57, 1, 28, "barrel[facing=up]"), (56, 1, 28, "barrel[facing=up]"),
                           (59, 1, 49, "orange_shulker_box[facing=up]"), (60, 1, 49, "orange_shulker_box[facing=up]"), (60, 2, 49, "white_shulker_box[facing=up]"), (58, 1, 50, "barrel[facing=west]"),
                           (44, 1, 29, GREY), (45, 1, 29, GREY), (44, 2, 29, "dispenser[facing=south]"), (45, 2, 29, LAMP), (43, 1, 49, "crafting_table"), (44, 1, 49, "anvil[facing=east]")):
        d.set(x, DECK + y, z, block)
    # Rain birds: standpipes of the deluge
    for x, z in ((20, 32), (20, 46), (41, 30), (41, 48)):
        d.box(x, DECK + 1, z, x, DECK + 4, z, WHITE)
        d.set(x, DECK + 3, z, ORANGE)
        d.set(x, DECK + 5, z, "hopper[facing=down]")
        d.set(x, DECK + 6, z, slab("smooth_stone"))


# ------------------------------------------------------------------------------------------------ The rocket

def disc(y, r, block, inner=-1.0, cx=RX, cz=RZ, over=True):
    for x, z, away in within(r, cx, cz):
        if away > inner and (over or empty(x, y, z)):
            d.set(x, y, z, block(x, y, z) if callable(block) else block)


def taper(y, big, small, material, inner=None, cx=RX, cz=RZ):
    """One layer where the hull gets narrower."""
    for x, z, away in within(big, cx, cz):
        if away > small:
            d.set(x, y, z, stairs(material, inward(x, z, cx, cz)))
        elif inner is None or away > inner:
            d.set(x, y, z, material)


def quarter(x, z, turn=0.0):
    return int((math.atan2(z - RZ, x - RX) / math.tau * 8 + turn) % 8) % 2


def skin(x, y, z):
    """What the hull is made of."""
    if y == 17:
        return GREY
    if y in (18, 31, 38):
        return ORANGE
    if y in (23, 45, 52, 59, 71):
        return SEAM
    if 32 <= y <= 37:
        return SEAM if (x + z) % 2 else HULL
    if 53 <= y <= 56:
        return ORANGE
    if y in (73, 74):
        return ORANGE if quarter(x, z) else HULL
    if y in (79, 87):
        return SEAM
    if y in (89, 90):
        return ORANGE
    return HULL


def nozzle(cx, cz, top, bottom):
    """A bell three wide, open below."""
    for y in range(bottom, top + 1):
        if y <= bottom + 2:
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if a or b:
                        d.set(cx + a, y, cz + b, "waxed_copper_block" if y == bottom else COPPER)
        elif y <= bottom + 3:
            for a, b, side in ((-1, 0, "east"), (1, 0, "west"), (0, -1, "south"), (0, 1, "north")):
                d.set(cx + a, y, cz + b, stairs("waxed_cut_copper", side))
            d.set(cx, y, cz, COPPER)
        else:
            d.set(cx, y, cz, DARK)


def hull():
    """The outside, a shell one block thick, and the walls of the tanks within it."""
    for y in range(17, 57):
        disc(y, 6.5, skin, 5.5)
    taper(57, 6.5, 5.5, "smooth_quartz", 4.5)
    for y in range(58, 76):
        disc(y, 5.5, skin, 4.5)
    taper(76, 5.5, 4.5, "smooth_quartz", 3.5)
    for y in range(77, 92):
        disc(y, 4.5, skin, 3.5)
    # Floors and bulkheads
    disc(17, 5.5, GREY)
    disc(18, 5.5, STEEL)
    disc(33, 5.5, STEEL)
    disc(53, 5.5, STEEL)
    disc(73, 4.5, STEEL)
    disc(78, 3.5, STEEL)
    disc(83, 3.5, STEEL)
    disc(88, 3.5, STEEL)
    # The tanks: a second wall, and rounded ends
    for bottom, top, r, lining in ((25, 31, 5.5, COPPER), (39, 51, 5.5, "calcite"), (59, 71, 4.5, "polished_diorite")):
        disc(bottom - 1, r, lining)
        disc(top + 1, r, lining)
        if bottom != 59:
            disc(bottom - 2, r - 2, lining)
        for y in range(bottom, top + 1):
            disc(y, r, lining, r - 1)
        for y in (bottom, top):
            disc(y, r - 1, slab(split(lining)[0].replace("_block", ""), y == top) if lining != "calcite" else slab("smooth_quartz", y == top), r - 2)
        for y in range(bottom + 3, top - 1, 4):
            disc(y, r - 1, slab("polished_andesite", True), r - 2)
    # Five engines
    for a, b in ((0, 0), (4, 0), (-4, 0), (0, 4), (0, -4)):
        nozzle(RX + a, RZ + b, 16, 11)
    # A cable duct on the far side from the tower
    for y in range(19, 76):
        r = 7 if y < 57 else 6
        d.set(RX - r, y, RZ, PALE if y % 6 else GREY)
    d.set(RX - 7, 57, RZ, stairs("polished_andesite", "east"))
    d.set(RX - 7, 18, RZ, stairs("polished_andesite", "east", True))
    # The mark, on both faces that can be seen from afar
    for side in (1, -1):
        def put(i, j, block):
            x = RX + i * side
            z = max(z for xx, z, _ in within(5.5) if xx == x)
            d.set(x, 61 + j, RZ + (z - RZ) * side, block)
        sign(put)


def booster(a, b):
    """One of four, each with two fins."""
    cx, cz = RX + 6 * a, RZ + 6 * b
    core = {(x, z) for x, z, _ in within(6.5)}
    for y in range(17, 45):
        for x, z, away in within(2.5, cx, cz):
            if (x, z) not in core:
                d.set(x, y, z, GREY if y == 17 else ORANGE if y in (18, 19, 41, 42) else SEAM if y in (30,) else HULL)
    for y, r in ((45, 2.3), (46, 2.3), (47, 1.5), (48, 1.5), (49, 1.0), (50, 0.2)):
        for x, z, away in within(r, cx, cz):
            if (x, z) not in core:
                d.set(x, y, z, ORANGE)
    d.set(cx, 51, cz, "lightning_rod[facing=up]")
    nozzle(cx, cz, 16, 13)
    for dx, dz in ((a, 0), (0, b)):
        for y in range(16, 28):
            reach = 3 if y < 21 else 2 if y < 24 else 1
            for r in range(3, 3 + reach):
                edge = r == 2 + reach
                d.set(cx + dx * r, y, cz + dz * r, ORANGE if edge or y < 18 else HULL)


def capsule():
    """Rounded, with a cabin on two floors, and the little rocket on top that was meant to pull it clear."""
    disc(92, 4.5, GREY)
    disc(93, 4.5, ORANGE, 3.5)
    disc(93, 3.5, STEEL)
    for y in (94, 95, 96, 97):
        disc(y, 4.5, HULL if y != 97 else SEAM, 3.5)
    disc(97, 3.5, STEEL)
    taper(98, 4.5, 4.13, "smooth_quartz", 3.3)
    disc(99, 4.0, HULL, 3.1)
    taper(100, 4.0, 3.2, "smooth_quartz", 2.3)
    disc(101, 3.2, HULL, 1.9)
    disc(101, 1.9, WHITE)
    taper(102, 3.2, 2.3, "smooth_quartz")
    disc(103, 2.3, ORANGE)
    disc(104, 1.5, DARK)
    for y in range(105, 109):
        for a in (-1, 1):
            for b in (-1, 1):
                d.set(RX + a, y, RZ + b, "andesite_wall" if y != 107 else PALE)
        if y == 107:
            disc(y, 1.0, PALE)
    for y in range(109, 112):
        disc(y, 1.45, ORANGE if y == 109 else HULL)
    disc(112, 1.0, ORANGE)
    d.set(RX, 113, RZ, HULL)
    d.set(RX, 114, RZ, "lightning_rod[facing=up]")


def doorway(x, y, z, side, half, high, frame=ORANGE):
    """An opening through the hull, with a frame that stands out from it."""
    dx, dz = SIDES[side]
    wx, wz = abs(dz), abs(dx)
    for w in range(-half - 1, half + 2):
        for up in range(-1, high + 1):
            edge = abs(w) > half or up in (-1, high)
            px, py, pz = x + wx * w, y + up, z + wz * w
            if edge:
                if up == high or abs(w) > half:
                    d.set(px, py, pz, frame)
            else:
                d.blocks.pop((px, py, pz), None)


def rocket():
    hull()
    for a in (-1, 1):
        for b in (-1, 1):
            booster(a, b)
    capsule()

    # ---- Engine bay, layer 18
    doorway(RX, 19, RZ + 6, "south", 0, 2)
    for i in range(5):
        for w in (-1, 0, 1):
            d.set(RX + w, DECK + 1 + i, RZ + 11 - i, stairs(STEEL, "north"))
        for w in (-2, 2):
            soft(RX + w, DECK + 1 + i, RZ + 11 - i, GREY)
            soft(RX + w, DECK + 2 + i, RZ + 11 - i, BARS)
    for a, b in ((0, 0), (4, 0), (-4, 0), (0, -4)):
        # Each engine's pump, with its pipe into the tank
        d.set(RX + a, 19, RZ + b, COPPER)
        d.set(RX + a, 20, RZ + b, "waxed_copper_block" if (a, b) == (0, 0) else "blast_furnace[facing=south]")
        d.set(RX + a, 21, RZ + b, log("waxed_copper_block").split("[")[0])
        d.box(RX + a, 22, RZ + b, RX + a, 23, RZ + b, COPPER)
    for a, b in ((1, 0), (-1, 0), (0, -1)):
        for r in (1, 2, 3):
            soft(RX + a * r, 21, RZ + b * r, f"lightning_rod[facing={'east' if a else 'south'}]")
    d.set(RX + 3, 19, RZ + 3, "crafting_table")
    d.set(RX + 3, 20, RZ + 3, LAMP)
    d.set(RX - 3, 19, RZ + 3, "barrel[facing=up]")
    d.set(RX + 3, 19, RZ - 3, "anvil[facing=east]")
    d.set(RX + 2, 22, RZ + 2, LAMP)
    d.set(RX - 2, 22, RZ + 2, LAMP)
    d.set(RX + 1, 23, RZ + 1, d.get(RX + 1, 23, RZ + 1))

    # ---- Up through the tanks. Each ladder stands on another side
    ladder(RX - 3, 19, RZ - 3, 33, "south")
    for y in range(19, 34):
        d.set(RX - 3, y, RZ - 4, COPPER)
    ladder(RX - 3, 34, RZ + 3, 53, "north")
    for y in range(34, 54):
        d.set(RX - 3, y, RZ + 4, PALE if y < 38 else "calcite")
    ladder(RX + 2, 54, RZ + 2, 73, "west")
    for y in range(54, 74):
        d.set(RX + 3, y, RZ + 2, PALE if y < 58 else "polished_diorite")
    ladder(RX - 3, 74, RZ, 93, "east")
    for y in range(74, 94):
        d.set(RX - 4, y, RZ, PALE)
    for x, y, z, side in ((RX - 3, 34, RZ - 3, "south"), (RX - 3, 54, RZ + 3, "north"), (RX + 2, 74, RZ + 2, "west")):
        d.set(x, y, z, trap("iron", side, open=True))
    for y in (32, 52, 72):
        d.set(RX + 1, y, RZ + (0 if y == 72 else 1), LAMP)
    # What the cleaners left in the big tank
    d.set(RX + 1, 39, RZ - 1, "cauldron")
    d.set(RX + 2, 39, RZ, "brown_carpet")
    d.set(RX + 2, 39, RZ - 1, "scaffolding[bottom=false,distance=0]")
    d.set(RX + 2, 40, RZ - 1, "scaffolding[bottom=false,distance=0]")
    d.set(RX + 2, 41, RZ - 1, LAMP)

    # ---- Between the tanks, layer 33
    doorway(RX + 6, 34, RZ, "east", 1, 3)
    d.box(RX - 1, 34, RZ - 1, RX + 1, 37, RZ + 1, "waxed_copper_block")
    d.box(RX, 34, RZ, RX, 37, RZ, COPPER)
    for a, b in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        d.blocks.pop((RX + a, 35, RZ + b), None)
        d.set(RX + a, 34, RZ + b, stairs("waxed_cut_copper", "north" if b > 0 else "south"))
        d.set(RX + a, 36, RZ + b, stairs("waxed_cut_copper", "north" if b > 0 else "south", True))
        d.set(RX + a, 35, RZ + b, BARS)
    for z, block in ((RZ - 5, LAMP), (RZ + 5, LAMP)):
        d.set(RX + 2, 36, z, block)
        d.set(RX - 1, 36, z, block)
    d.set(RX + 1, 34, RZ + 5, "lectern[facing=north]")
    d.set(RX, 34, RZ + 5, "barrel[facing=north]")
    d.set(RX - 5, 34, RZ, "observer[facing=east]")
    d.set(RX - 5, 35, RZ, "iron_trapdoor[facing=east,half=bottom,open=true]")
    d.set(RX - 5, 34, RZ + 1, "dispenser[facing=east]")
    d.set(RX, 34, RZ - 5, "spruce_slab[type=bottom]")
    d.set(RX + 1, 34, RZ - 5, "spruce_slab[type=bottom]")

    # ---- Between the stages, layer 53: the bell of the next engine hangs in here
    doorway(RX + 6, 54, RZ, "east", 1, 3)
    for y, r in ((55, 2.3), (56, 1.5), (57, 1.0)):
        disc(y, r, COPPER if y != 55 else "waxed_copper_block", r - 1 if y == 55 else -1)
    d.set(RX, 58, RZ, DARK)
    for a, b in ((-5, -1), (-5, 1), (-1, -5), (1, -5), (1, 5), (-1, 5)):
        d.set(RX + a, 56, RZ + b, LAMP)
    d.set(RX, 54, RZ - 5, "piston[facing=up]")
    d.set(RX - 5, 54, RZ, "piston[facing=up]")
    d.set(RX, 54, RZ + 5, "piston[facing=up]")

    # ---- The ring that steered it, layer 73. Its arm is gone, so the hatch has a bar across
    doorway(RX + 5, 74, RZ, "east", 0, 2)
    d.set(RX + 5, 74, RZ, BARS)
    for x, z, away in within(4.5):
        if away > 3.5 and (x, z) not in ((RX + 4, RZ), (RX + 4, RZ - 1), (RX + 4, RZ + 1), (RX - 4, RZ)) and empty(x, 74, z):
            side = inward(x, z)
            d.set(x, 74, z, rnd.choice([f"dispenser[facing={side}]", "polished_deepslate", f"observer[facing={side}]", "chiseled_polished_blackstone", LAMP]))
            d.set(x, 75, z, rnd.choice([f"iron_trapdoor[facing={side},half=bottom,open=true]", f"lever[face=floor,facing={side}]", f"iron_trapdoor[facing={side},half=bottom,open=true]"]))
    d.set(RX, 74, RZ, "lodestone")
    d.set(RX, 75, RZ, "lightning_rod[facing=up]")
    d.set(RX, 76, RZ, LAMP)
    d.set(RX, 77, RZ, GREY)

    # ---- The hold, three floors around a ladder
    hold()
    cabin()


def hold():
    # Layer 78: what grows
    for x, y, z, block in ((1, 79, 3, "composter"), (0, 79, 3, "barrel[facing=up]"), (-1, 79, 3, "barrel[facing=up]"), (0, 80, 3, "barrel[facing=north]"),
                           (3, 79, 1, "moss_block"), (3, 79, 0, "moss_block"), (3, 79, -1, "moss_block"), (3, 80, 1, "azalea"), (3, 80, 0, "potted_oak_sapling"), (3, 80, -1, "potted_birch_sapling"),
                           (1, 79, -3, "hay_block[axis=y]"), (0, 79, -3, "hay_block[axis=x]"), (-1, 79, -3, "bee_nest[facing=south]"), (0, 80, -3, "potted_red_tulip"), (1, 80, -3, "melon"),
                           (2, 79, -2, "spruce_planks"), (2, 80, -2, "potted_cherry_sapling"), (2, 79, 2, "pumpkin"), (-2, 79, 2, "barrel[facing=up]"), (-2, 79, -2, "spruce_planks"), (-2, 80, -2, "potted_dark_oak_sapling")):
        d.set(RX + x, y, RZ + z, block)
    # Layer 83: the wide door, and crates that are still on their way in
    for z in range(RZ - 2, RZ + 3):
        for y in range(84, 88):
            d.blocks.pop((RX + 4, y, z), None)
        d.set(RX + 4, 88, z, ORANGE)
    for z in (RZ - 3, RZ + 3):
        d.box(RX + 4, 83, z, RX + 4, 88, z, ORANGE)
    for x, y, z, block in ((0, 84, 3, "barrel[facing=north]"), (1, 84, 3, "barrel[facing=up]"), (0, 85, 3, "barrel[facing=north]"), (-1, 84, 3, "orange_shulker_box[facing=up]"),
                           (0, 84, -3, "white_shulker_box[facing=up]"), (-1, 84, -3, "white_shulker_box[facing=up]"), (0, 85, -3, "orange_shulker_box[facing=up]"), (2, 84, -2, "bookshelf"), (1, 84, -3, "bookshelf"),
                           (1, 85, -3, "bookshelf"), (2, 84, 2, "jukebox"), (-2, 84, 2, "oak_planks"), (-2, 85, 2, "flower_pot"), (-2, 84, -2, "loom[facing=east]")):
        d.set(RX + x, y, RZ + z, block)
    d.loot(RX - 1, 85, RZ + 3, "warehouse", "north")
    # Layer 88: bunks, two high, for more than three
    for z, side in ((RZ - 3, "east"), (RZ + 3, "east")):
        for y in (89, 91):
            d.bed(RX - 1, y, z, side, "orange" if y == 89 else "white")
            if y == 91:
                d.set(RX - 1, 90, z, trap("spruce", "south" if z < RZ else "north", "top"))
                d.set(RX, 90, z, trap("spruce", "south" if z < RZ else "north", "top"))
    d.bed(RX + 3, 89, RZ - 1, "south", "light_blue")
    d.bed(RX + 2, 89, RZ + 2, "west", "yellow")
    d.set(RX + 3, 89, RZ + 1, "spruce_planks")
    d.set(RX + 3, 90, RZ + 1, "candle[candles=2,lit=false]")
    d.set(RX + 2, 89, RZ - 2, "barrel[facing=up]")
    d.set(RX + 2, 90, RZ - 2, "potted_dandelion")
    for y, r in ((82, 3), (87, 3)):
        d.set(RX, y, RZ, LAMP)
    d.set(RX + 1, 91, RZ, LAMP)


def cabin():
    """Three good seats upstairs. Below, every chair that could be found."""
    hatch = RX + 4
    for y in (94, 95):
        d.blocks.pop((hatch, y, RZ), None)
    d.set(hatch, 96, RZ, ORANGE)
    for z in (RZ - 1, RZ + 1):
        d.box(hatch, 94, z, hatch, 96, z, ORANGE)
    woods = ["oak", "spruce", "birch", "acacia", "dark_oak", "jungle", "mangrove", "cherry"]
    tied = {(-2, -2): "decorated_pot[facing=east]", (-1, -3): "potted_oxeye_daisy", (0, -3): "player_head[rotation=0]", (1, -3): "potted_red_tulip", (2, -2): "potted_poppy",
            (-2, 2): "potted_bamboo", (-1, 3): "decorated_pot[facing=north]", (0, 3): "note_block", (1, 3): "potted_cornflower", (2, 2): "brown_candle[candles=3,lit=false]",
            (-3, -1): "white_candle[candles=1,lit=false]", (-3, 1): "potted_fern"}
    i = 0
    for x, z, away in within(3.5):
        if away <= 2.6 or x > RX + 2 or (x, z) == (RX - 3, RZ):
            continue
        side = inward(x, z)
        d.set(x, 94, z, stairs(woods[i % len(woods)], opposite(side)))
        i += 1
        thing = tied.get((x - RX, z - RZ))
        if thing:
            d.set(x, 95, z, thing)
    for z in (RZ - 1, RZ + 1):
        d.set(RX + 3, 94, z, stairs("bamboo", "north" if z < RZ else "south"))
    for x in (RX, RX + 1):
        for z in (RZ - 1, RZ + 1):
            d.set(x, 94, z, stairs(woods[(i + x + z) % 8], "west"))
    # Round windows
    for a, b in ((0, 4), (0, -4)):
        d.set(RX + a, 96, RZ + b, "gray_stained_glass")
        d.set(RX + a, 95, RZ + b, "gray_stained_glass")
    d.set(RX + 1, 97, RZ, LAMP)
    # Upstairs: the three good ones, before the panel and the windows
    for x, z, away in within(3.1):
        for y in (98, 99, 100):
            if y < 100 or away <= 2.3:
                d.blocks.pop((x, y, z), None)
    ladder(RX - 3, 94, RZ, 97, "east")
    for z in (RZ - 1, RZ, RZ + 1):
        d.set(RX + 1, 98, z, stairs("acacia", "west"))
        d.set(RX + 3, 98, z, DARK)
        d.set(RX + 3, 99, z, ["lever[face=floor,facing=west]", "gray_stained_glass", "lever[face=floor,facing=west]"][z - RZ + 1])
    d.set(RX + 4, 99, RZ, "gray_stained_glass")
    for b in (-4, 4):
        d.set(RX, 99, RZ + b, "gray_stained_glass")
    d.set(RX + 1, 101, RZ, LAMP)
    d.loot(RX, 98, RZ + 3, "treasure", "north")
    d.set(RX, 98, RZ - 3, "brown_shulker_box[facing=up]")


# ------------------------------------------------------------------------------------------------ The service tower

def climb(x, y, z, facing, count, width=1, material=STEEL, under=None, high=4):
    """Like Design.flight, but it digs its way where it runs below the ground."""
    dx, dz = SIDES[facing]
    wx, wz = SIDES[right(facing)]
    for i in range(count):
        for w in range(width):
            px, pz = x + dx * i + wx * w, z + dz * i + wz * w
            hollow(px, y + i + 1, pz, px, y + i + high, pz)
            d.set(px, y + i, pz, stairs(material, facing))
            if under:
                d.set(px, y + i - 1, pz, under)


def tower():
    top = LEVELS[-1]
    corners = [(x, z) for x in (TX1, TX2) for z in (TZ1, TZ2)]
    for y in range(DECK + 1, top + 2):
        for x, z in corners:
            d.set(x, y, z, ORANGE if (y - DECK) % 10 else WHITE)
            if y < 33:                                                      # Stronger feet
                for a, b in ((1, 0), (0, 1)):
                    d.set(x + (a if x == TX1 else -a), y, z + (b if z == TZ1 else -b), ORANGE)
    for f in LEVELS:
        # Floors: a frame of beams, and a grating one can look through
        if f > DECK:
            for x in range(TX1, TX2 + 1):
                for z in range(TZ1, TZ2 + 1):
                    rim = x in (TX1, TX2) or z in (TZ1, TZ2)
                    if rim:
                        d.set(x, f, z, ORANGE)
                    elif x in (TX1 + 1, 50) or z in (TZ1 + 1, 39):
                        d.set(x, f, z, STEEL)
                    else:
                        d.set(x, f, z, GRATE)
        if f == top:
            break
        # One brace on every face, to and fro
        turn = (f - DECK) // 10 % 2
        for z in (TZ1, TZ2):
            if not (f == 93 and z == TZ2):
                a, b = (TX1 + 1, TX2 - 1) if turn == (z == TZ1) else (TX2 - 1, TX1 + 1)
                d.line(a, f + 1, z, b, f + 9, z, GREY)
        for x in (TX1, TX2):
            a, b = (TZ1 + 1, TZ2 - 1) if turn == (x == TX1) else (TZ2 - 1, TZ1 + 1)
            d.line(x, f + 1, a, x, f + 9, b, GREY)
    # The stairs: east along the north side, back along the middle
    for f in LEVELS[:-1]:
        climb(51, f + 1, 34, "east", 5, 2)
        d.box(56, f + 5, 34, 58, f + 5, 37, STEEL)
        climb(55, f + 6, 37, "west", 5, 2)
        for x in range(51, 56):
            # Railings: beside the lower flight, and around the well on the floor above
            soft(x, f + 1 + x - 50, 38, BARS)
            if x > 51:
                soft(x, f + 11, 38, BARS)
                soft(x, f + 11, 35, BARS) if f == 93 else None
            soft(x, f + 6 + 55 - x, 38, BARS)
            soft(x, f + 7 + 55 - x, 38, BARS)
        for z in (36, 37):
            soft(56, f + 11, z, BARS)
        for x in range(56, 59):
            soft(x, f + 6, 38, BARS)
        d.set(58, f + 4, 34, LAMP)
        d.set(57, f + 6, 33, LAMP)
    # Railings all around, and lamps in the corners of every floor
    for f in LEVELS[1:]:
        for x in range(TX1, TX2 + 1):
            for z in range(TZ1, TZ2 + 1):
                if (x in (TX1, TX2) or z in (TZ1, TZ2)) and not (x == TX1 and 38 <= z <= 40 and f in (33, 53, 73, 83, 93)) and not (f == 93 and z == TZ2 and 48 <= x <= 50):
                    soft(x, f + 1, z, BARS)
        d.set(48, f - 1, 34, LAMP)
        d.set(48, f - 1, 44, LAMP)
        d.set(58, f - 1, 44, LAMP)
    lift()
    life_on_the_tower()
    roof()
    # Risers for what the rocket drank, up the north face
    for x, last in ((50, 93), (54, 83), (56, 53)):
        for y in range(DECK + 1, last + 1):
            d.set(x, y, TZ1 - 1, (ORANGE if x == 54 else WHITE) if y % 10 != 3 else GREY)


def lift():
    """A cage in the south of the tower. The cab hangs at layer 57, and has been left through its roof."""
    top = LEVELS[-1]
    for y in range(DECK + 1, top):
        for x in range(52, 57):
            for z in range(40, 45):
                edge = x in (52, 56) or z in (40, 44)
                corner = x in (52, 56) and z in (40, 44)
                if corner or (x, z) == (56, 42):
                    d.set(x, y, z, PALE)
                elif edge:
                    d.set(x, y, z, BARS if (y - DECK) % 10 else STEEL)
                else:
                    d.blocks.pop((x, y, z), None)
    for f in LEVELS[:-1]:
        # A frame around each door, with a call button; the doors are bars, except below and where somebody got out
        for z in (41, 43):
            d.box(52, f + 1, z, 52, f + 3, z, WHITE)
        d.set(52, f + 3, 42, WHITE)
        d.set(52, f + 4, 42, LAMP)
        d.set(51, f + 2, 43, "stone_button[face=wall,facing=west]")
        if f in (DECK, 63):
            d.clear(52, f + 1, 42, 52, f + 2, 42)
    d.box(53, DECK, 41, 55, DECK, 43, DARK)
    # The cab
    for x in range(52, 57):
        for z in range(40, 45):
            for y in range(57, 62):
                edge = x in (52, 56) or z in (40, 44)
                if y in (57, 61):
                    d.set(x, y, z, ORANGE if edge else STEEL)
                elif edge:
                    d.set(x, y, z, WHITE if x in (52, 56) and z in (40, 44) or y == 58 or (x, z) == (56, 42) else GLASS)
    d.set(53, 58, 41, "spruce_slab[type=bottom]")
    d.set(54, 58, 41, "orange_carpet")
    d.loot(53, 58, 43, "tools", "east")
    d.set(54, 61, 42, LAMP)
    ladder(55, DECK + 1, 42, 64, "west")
    for y in range(DECK + 1, 66):
        d.set(56, y, 42, PALE)
    # Planks somebody laid from the cage to the door
    for x in (53, 54):
        d.set(x, 63, 42, slab("spruce", True))
    d.set(53, 63, 41, slab("spruce", True))
    for y in range(62, top):
        d.set(54, y, 43, CHAIN)
        d.set(54, y, 41, CHAIN)


def life_on_the_tower():
    """What stands about on the floors, by what was done there."""
    put = d.set
    for f, things in {
        13: [(48, 1, 34, "blast_furnace[facing=west]"), (48, 2, 34, LAMP), (48, 1, 44, "barrel[facing=up]"), (49, 1, 44, "barrel[facing=up]"), (48, 2, 44, "barrel[facing=west]"), (58, 1, 43, "orange_shulker_box[facing=up]"), (58, 1, 42, "white_shulker_box[facing=up]")],
        23: [(48, 1, 44, "orange_wool"), (48, 2, 44, trap("iron", "north", open=False)), (58, 1, 41, "cauldron"), (58, 1, 40, "barrel[facing=up]")],
        33: [(48, 1, 35, "observer[facing=south]"), (48, 2, 35, "lever[face=floor,facing=south]"), (48, 1, 34, "dispenser[facing=south]"), (48, 1, 43, "waxed_copper_block"), (48, 1, 44, "waxed_copper_block"), (48, 2, 44, "waxed_cut_copper"), (49, 1, 44, "waxed_cut_copper_stairs[facing=west,half=bottom]")],
        43: [(48, 1, 41, chairs("north")), (48, 1, 42, "spruce_fence"), (48, 2, 42, "white_carpet"), (48, 1, 43, chairs("north")), (58, 1, 43, "barrel[facing=west]"), (58, 1, 41, "flower_pot")],
        53: [(48, 1, 44, "crafting_table"), (49, 1, 44, "smithing_table"), (49, 2, 44, LAMP), (48, 1, 43, "barrel[facing=up]"), (48, 1, 35, "stonecutter[facing=east]"), (48, 1, 34, "barrel[facing=east]")],
        63: [(51, 1, 41, "orange_carpet"), (48, 1, 44, "barrel[facing=up]"), (48, 1, 43, "anvil[facing=north]"), (50, 1, 44, "orange_wool")],
        73: [(48, 1, 43, "white_shulker_box[facing=up]"), (48, 1, 44, "orange_shulker_box[facing=up]"), (48, 2, 44, "white_shulker_box[facing=up]")],
        83: [(48, 1, 34, "barrel[facing=up]"), (49, 1, 34, "barrel[facing=up]"), (48, 2, 34, "barrel[facing=south]"), (48, 1, 35, "hay_block[axis=x]"), (48, 1, 43, "orange_shulker_box[facing=up]"), (48, 1, 44, "bookshelf"), (49, 1, 44, "hay_block[axis=y]"), (48, 2, 44, "potted_spruce_sapling"), (58, 1, 42, "barrel[facing=up]")],
        93: [(48, 1, 34, "barrel[facing=up]"), (48, 1, 35, "brown_shulker_box[facing=up]"), (58, 1, 43, "composter")],
    }.items():
        for x, up, z, block in things:
            put(x, f + up, z, block)


def chairs(looks):
    return stairs("spruce", opposite(looks))


def roof():
    f = LEVELS[-1]
    # The winch house
    d.walls(51, f + 1, 40, 57, f + 3, 45, WHITE)
    d.box(51, f + 1, 40, 57, f + 1, 45, GREY)
    hollow(52, f + 1, 41, 56, f + 3, 44)
    d.box(51, f + 4, 39, 57, f + 4, 45, ORANGE)
    d.box(52, f + 4, 40, 56, f + 4, 44, STEEL)
    hollow(51, f + 1, 41, 51, f + 2, 41)
    for x in (53, 55):
        d.set(x, f + 2, 45, GLASS)
        d.set(x, f + 2, 40, GLASS)
    for z in (42, 43, 44):
        d.set(54, f + 2, z, log("stripped_dark_oak_log", "z"))
    d.set(54, f + 1, 42, GREY)
    d.set(54, f + 1, 44, GREY)
    d.set(56, f + 1, 43, "blast_furnace[facing=west]")
    d.set(56, f + 1, 42, "observer[facing=west]")
    d.set(53, f + 3, 42, LAMP)
    ladder(58, f + 1, 40, f + 4, "east")
    # The crane, whose king post carries the lightning rod
    y = f + 5
    d.cylinder(54, y, 42, 2.3, y, DARK)
    for x in range(44, 76):
        for z in (41, 43):
            d.set(x, y + 1, z, ORANGE if x % 4 else PALE)
            if x > 55 or x < 52:
                d.set(x, y + 2, z, BARS)
        d.set(x, y + 1, 42, GRATE)
    for z in (41, 42, 43):
        d.box(43, y, z, 45, y + 2, z, GREY)
        d.set(76, y + 1, z, ORANGE)
        d.set(76, y + 2, z, BARS)
    d.set(76, y + 2, 42, LAMP)
    for p in range(y + 1, y + 10):
        d.set(54, p, 42, ORANGE if (p - y) % 4 < 2 else WHITE)
        if p < y + 7:
            d.set(54, p, 41, "andesite_wall")
            d.set(54, p, 43, "andesite_wall")
    for p in range(y + 10, y + 13):
        d.set(54, p, 42, "lightning_rod[facing=up]")
    for a, b in ((74, 1), (64, 1), (45, 1)):
        x1, x2 = (55, a) if a > 54 else (53, a)
        d.line(x1, y + 8 - (a == 64), 42, x2, y + 2 if a != 45 else y + 3, 42, lambda x, yy, z: chain("x") if empty(x, yy, z) else None)
    d.set(72, y, 42, GREY)
    for p in range(y - 13, y):
        d.set(72, p, 42, CHAIN)
    d.set(72, y - 14, 42, ORANGE)
    d.set(72, y - 15, 42, "iron_chain[axis=y]")
    # The crane driver's cabin
    d.box(56, y + 1, 44, 58, y + 1, 46, WHITE)
    d.walls(56, y + 2, 44, 58, y + 3, 46, GLASS)
    d.box(56, y + 4, 44, 58, y + 4, 46, WHITE)
    hollow(57, y + 2, 44, 57, y + 3, 45)
    d.blocks.pop((57, y + 2, 43), None)
    chair(57, y + 2, 45, "south")


# ------------------------------------------------------------------------------------------------ The arms

def arm(f, x1, x2, covered=False):
    """A bridge from the tower to the hull, three wide between two trusses."""
    for x in range(x1, x2 + 1):
        for z in range(RZ - 2, RZ + 3):
            side = z in (RZ - 2, RZ + 2)
            d.set(x, f, z, ORANGE if side else GRATE if x % 3 else STEEL)
            if side:
                post = (x - x1) % 4 == 0 or x == x2
                d.set(x, f + 4, z, PALE)
                for y in (f + 1, f + 2, f + 3):
                    d.set(x, y, z, PALE if post else WHITE if covered and y != f + 2 else GLASS if covered else BARS if y == f + 1 else None)
            elif covered:
                d.set(x, f + 4, z, WHITE)
            elif (x - x1) % 4 == 0:
                d.set(x, f + 4, z, PALE if z != RZ else LAMP)
        # Hoses underneath
        d.set(x, f - 1, RZ - 1, BLACK)
        d.set(x, f - 1, RZ + 1, COPPER if x % 4 else GREY)
    if covered:
        for x in range(x1 + 2, x2, 4):
            d.set(x, f + 4, RZ, LAMP)
    # The hinge, at the tower
    for z in (RZ - 3, RZ + 3):
        d.box(x2, f - 2, z, x2, f + 5, z, DARK)
        d.set(x2, f - 3, z, ORANGE)
        d.set(x2, f + 6, z, ORANGE)
    d.line(x2, f - 3, RZ, x2 - 4, f - 1, RZ, GREY)


def umbilical(x, f, hull_x):
    """Hoses that sag from the end of an arm into the hull."""
    for z in (RZ - 1, RZ + 1):
        d.set(x, f - 2, z, BLACK)
        d.set(x, f - 3, z, BLACK)
        for xx in range(hull_x + 1, x):
            d.set(xx, f - 3, z, BLACK)


def arms():
    arm(33, 37, 46)
    umbilical(39, 33, 36)
    arm(53, 37, 46)
    umbilical(39, 53, 36)
    arm(83, 35, 46)
    umbilical(37, 83, 34)
    arm(93, 41, 46, True)
    white_room()
    # The fourth is drawn back along the tower
    f = 73
    for z in range(21, 41):
        for x in range(42, 47):
            side = x in (42, 46)
            if side:
                d.set(x, f, z, ORANGE)
                d.set(x, f + 4, z, PALE)
                post = (z - 21) % 4 == 0
                if not (x == 46 and z >= 38):
                    for y in (f + 1, f + 2, f + 3):
                        d.set(x, y, z, PALE if post else BARS if y == f + 1 else None)
            else:
                d.set(x, f, z, GRATE if z % 3 else STEEL)
                if (z - 21) % 4 == 0:
                    d.set(x, f + 4, z, PALE if x != 44 else LAMP)
        d.set(43, f - 1, z, BLACK)
        d.set(45, f - 1, z, COPPER if z % 4 else GREY)
    for x in range(42, 47):
        d.set(x, f, 41, ORANGE)
        d.set(x, f + 4, 41, PALE)
        d.set(x, f + 1, 41, BARS)
        if x not in (42, 46):
            d.set(x, f + 1, 21, BARS)
    for z in (37, 41):
        d.box(46, f - 2, z, 46, f + 5, z, DARK)
        d.set(46, f + 6, z, ORANGE)
        d.set(46, f - 3, z, ORANGE)
    d.box(43, f - 4, 21, 43, f - 2, 21, BLACK)
    d.set(45, f - 2, 21, COPPER)
    # A seat with a view
    chair(44, f + 1, 24, "west")
    d.set(44, f + 1, 23, "spruce_planks")
    d.set(44, f + 2, 23, "flower_pot")
    d.loot(44, f + 1, 22, "books", "south")
    gantry()


def white_room():
    """Where they put on their helmets."""
    f = 93
    x1, x2, z1, z2 = 35, 41, 35, 43
    d.box(x1, f - 1, z1 + 1, x2, f - 1, z2 - 1, GREY)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = x in (x1, x2) or z in (z1, z2)
            d.set(x, f, z, ORANGE if edge else "smooth_quartz")
            for y in range(f + 1, f + 5):
                if edge:
                    d.set(x, y, z, WHITE if y != f + 2 or (x + z) % 4 == 0 else GLASS)
                else:
                    d.blocks.pop((x, y, z), None)
            d.set(x, f + 5, z, slab("smooth_quartz") if edge else WHITE)
    for x, z in ((37, 37), (37, 41), (39, 39)):
        d.set(x, f + 5, z, LAMP)
    # Open to the hatch and to the arm
    for y in (f + 1, f + 2):
        for x in (x1, x2):
            for z in ((RZ,) if x == x1 else (RZ - 1, RZ, RZ + 1)):
                d.blocks.pop((x, y, z), None)
    d.box(x1, f + 1, RZ - 1, x1, f + 3, RZ - 1, ORANGE)
    d.box(x1, f + 1, RZ + 1, x1, f + 3, RZ + 1, ORANGE)
    d.set(x1, f + 3, RZ, ORANGE)
    # The hatch itself, swung aside
    for y in (f + 1, f + 2):
        d.set(x1 + 1, y, RZ + 1, "iron_trapdoor[facing=east,half=bottom,open=true]")
    for x in range(37, 41):
        d.set(x, f + 1, z1 + 1, ["birch_stairs[facing=north]", "birch_stairs[facing=north]", "orange_shulker_box[facing=up]", "birch_stairs[facing=north]"][x - 37])
    for x in (37, 38, 39):
        d.set(x, f + 1, z2 - 1, "barrel[facing=north]")
        d.set(x, f + 2, z2 - 1, ["white_shulker_box[facing=up]", "orange_shulker_box[facing=up]", "white_shulker_box[facing=up]"][x - 37])
    d.set(40, f + 1, z2 - 1, "white_carpet")
    # Shoes, in a row, and far too many of them small
    for x in (38, 39, 40):
        d.set(x, f + 1, z1 + 2, ["brown_carpet", "red_carpet", "blue_carpet"][x - 38])
    d.set(36, f + 1, z2 - 1, "potted_allium")


def gantry():
    """Out over the pool, for those who cannot wait for the basket."""
    f = 93
    for z in range(46, 55):
        for x in (48, 49, 50):
            d.set(x, f, z, GRATE if z < 53 else ORANGE)
        for x in (47, 51):
            d.set(x, f, z, ORANGE if z % 2 else WHITE)
            d.set(x, f + 1, z, BARS)
    for z in (46, 54):
        for x in (47, 51):
            d.box(x, f + 1, z, x, f + 4, z, PALE)
    d.box(47, f + 5, 54, 57, f + 5, 54, ORANGE)
    d.box(47, f + 5, 46, 47, f + 5, 54, PALE)
    d.box(51, f + 5, 46, 51, f + 5, 54, PALE)
    d.set(49, f + 5, 54, LAMP)
    for k in range(1, 7):                            # Struts back to the tower
        for x in (47, 51):
            d.set(x, f - k, 52 - k, GREY)
    # One basket waits, the other one went down
    basket(53, f, 52)
    d.box(53, f + 2, 52, 53, f + 4, 52, CHAIN)
    d.set(53, f + 5, 52, ORANGE)
    d.set(52, f + 5, 52, PALE)
    d.set(53, f + 5, 53, PALE)
    d.blocks.pop((51, f + 1, 52), None)
    d.blocks.pop((52, f + 1, 52), None)
    # Both keep clear of whoever falls
    wire((53, f + 4, 54), (68, 4, 72))
    wire((57, f + 4, 54), (72, 4, 71))


def basket(x, y, z):
    d.box(x - 1, y, z - 1, x + 1, y, z + 1, ORANGE)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if a or b:
                d.set(x + a, y + 1, z + b, trap("iron", {(0, -1): "north", (0, 1): "south", (-1, 0): "west", (1, 0): "east"}.get((a, b), "north"), open=True) if not (a and b) else BARS)


def wire(a, b):
    """It falls steeply at first and comes in flat."""
    last, steps = None, 400
    for i in range(steps + 1):
        t = i / steps
        at = (round(a[0] + (b[0] - a[0]) * t), round(b[1] + (a[1] - b[1]) * (1 - t) ** 1.7), round(a[2] + (b[2] - a[2]) * t))
        if at == last:
            continue
        if last:
            x, y, z = last
            # Never only corner to corner: the links have to meet
            while y > at[1]:
                soft(x, y, z, CHAIN)
                y -= 1
            if x != at[0]:
                soft(x, y, z, chain("x"))
            if z != at[2]:
                soft(at[0], y, z, chain("z"))
        last = at
    soft(*last, CHAIN)


# ------------------------------------------------------------------------------------------------ Around the mound

def water_tower(cx, cz):
    """Holds what the deluge throws into the fire."""
    bottom, top = 29, 40
    for a in (-4, 4):
        for b in (-4, 4):
            d.box(cx + a, 0, cz + b, cx + a, bottom, cz + b, PALE)
            d.set(cx + a, 1, cz + b, GREY)
    for y in (9, 19):
        for s in (-4, 4):
            d.box(cx - 4, y, cz + s, cx + 4, y, cz + s, ORANGE)
            d.box(cx + s, y, cz - 4, cx + s, y, cz + 4, ORANGE)
    for y in (0, 10, 20):
        for s in (-4, 4):
            for i in range(9):
                soft(cx - 4 + i, y + 1 + i, cz + s, BARS)
                soft(cx + s, y + 1 + i, cz + 4 - i, BARS)
    d.cylinder(cx, 0, cz, 1.45, bottom, lambda x, y, z: WHITE if y % 8 else ORANGE)
    d.cylinder(cx, bottom - 2, cz, 3.3, bottom - 2, HULL)
    d.cylinder(cx, bottom - 1, cz, 4.5, bottom - 1, HULL)
    d.cylinder(cx, bottom, cz, 7, bottom, STEEL)
    for y in range(bottom + 1, top):
        d.cylinder(cx, y, cz, 5.5, y, ORANGE if y in (bottom + 4, bottom + 5) else SEAM if y == top - 2 else HULL, hollow=True)
    d.cylinder(cx, bottom + 1, cz, 4.5, bottom + 4, "water")
    for x, z, away in within(5.5, cx, cz):
        r = [5.5, 3.8, 2.2]
        for k, big in enumerate(r):
            if away <= big and away > (r + [-1])[k + 1] - (k == 2):
                d.set(x, top + k, z, stairs("smooth_quartz", inward(x, z, cx, cz)) if away > big - 1.1 and k < 2 else HULL)
    d.set(cx, top + 3, cz, LAMP)
    for x, z, away in within(7, cx, cz):
        if away > 6.05:
            soft(x, bottom + 1, z, BARS)
    # A ladder up the riser, through the balcony, and over the edge of the tank
    ladder(cx, 1, cz + 2, bottom - 3, "south")
    for y in range(1, top + 1):
        d.set(cx + 6, y, cz, "ladder[facing=east]")
        if y < bottom + 1:
            d.set(cx + 5, y, cz, PALE)
    hollow(cx, 1, cz + 2, cx, bottom - 3, cz + 2)
    d.set(cx + 6, bottom, cz, "ladder[facing=east]")
    hollow(cx + 4, top, cz, cx + 5, top + 1, cz)
    d.set(cx + 4, top, cz, trap("iron", "east", open=True))
    d.set(cx + 5, top, cz, slab("smooth_quartz"))
    for y in range(bottom + 1, top):
        d.set(cx + 4, y, cz, "ladder[facing=west]")
    # The main, on trestles, over the slope and under the launcher
    tone = lambda t: ORANGE if int(t) % 7 == 3 else WHITE
    tube((cx, 10, cz), (24, 10, cz), 1.45, tone)
    tube((24, 10, cz), (24, 10, 30), 1.45, tone)
    for x, z in ((19, cz), (24, 17), (24, 22)):
        d.box(x, rise(x, z) + 1, z, x, 8, z, GREY)


def sphere(cx, cy, cz):
    """Liquid oxygen, in a ball like a pearl."""
    for x in range(cx - 7, cx + 8):
        for y in range(cy - 7, cy + 8):
            for z in range(cz - 7, cz + 8):
                away = math.dist((x, y, z), (cx, cy, cz))
                if away <= 6.45:
                    d.set(x, y, z, "packed_ice" if away <= 5.35 else ORANGE if y == cy else HULL)
    for k in range(8):
        x, z = round(cx + 5.8 * math.cos(k * math.pi / 4)), round(cz + 5.8 * math.sin(k * math.pi / 4))
        d.box(x, 1, z, x, cy - 1, z, PALE)
    d.cylinder(cx, 0, cz, 7.5, 0, "paving_2")
    d.box(cx, 1, cz, cx, cy - 6, cz, WHITE)
    # A stair of rungs to the valve on top
    for y in range(1, cy + 7):
        d.set(cx + 7, y, cz, "ladder[facing=east]")
        d.set(cx + 6, y, cz, PALE)
    d.box(cx + 1, cy + 6, cz - 1, cx + 6, cy + 6, cz + 1, STEEL)
    d.set(cx + 7, cy + 7, cz, None)
    for x in range(cx + 1, cx + 7):
        for z in (cz - 2, cz + 2):
            d.set(x, cy + 6, z, GREY)
            d.set(x, cy + 7, z, BARS)
    d.box(cx, cy + 6, cz, cx, cy + 8, cz, WHITE)
    d.set(cx, cy + 9, cz, ORANGE)
    d.set(cx, cy + 10, cz, LAMP)
    # Its pipe to the foot of the tower
    tone = lambda t: ORANGE if int(t) % 6 == 2 else WHITE
    tube((cx - 6, 10, cz), (57, 10, cz), 0.9, tone)
    tube((57, 10, cz), (57, 10, 25), 0.9, tone)
    tube((57, 10, 25), (57, 15, 25), 0.9, tone)
    tube((57, 15, 25), (57, 15, 31), 0.9, tone)
    tube((49, 15, 31), (58, 15, 31), 0.9, tone)
    for x, z in ((57, 14), (57, 19)):
        d.box(x, rise(x, z) + 1, z, x, 8, z, GREY)


def mast(cx, cz):
    """Floodlights, as high as the boosters."""
    top = 47
    a, b = 1 if cx < C else -1, 1 if cz < C else -1
    d.box(cx - 2, 0, cz - 2, cx + 2, 0, cz + 2, "foundation")
    for y in range(1, top):
        for x in (-1, 1):
            for z in (-1, 1):
                d.set(cx + x, y, cz + z, "andesite_wall" if y > 2 else GREY)
        if y % 6 == 0:
            d.walls(cx - 1, y, cz - 1, cx + 1, y, cz + 1, ORANGE)
            d.blocks.pop((cx, y, cz), None)
        elif y % 6 in (2, 4):
            for x, z in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                soft(cx + x, y, cz + z, BARS)
    for y in range(1, top + 1):
        d.set(cx - a, y, cz, PALE)
        d.set(cx, y, cz, f"ladder[facing={'east' if a > 0 else 'west'}]")
    d.blocks.pop((cx + a, 1, cz), None)
    d.blocks.pop((cx + a, 2, cz), None)
    for x in range(-2, 3):
        for z in range(-2, 3):
            if (x, z) != (0, 0):
                d.set(cx + x, top, cz + z, ORANGE if 2 in (abs(x), abs(z)) else STEEL)
                if 2 in (abs(x), abs(z)):
                    d.set(cx + x, top + 1, cz + z, BARS)
    # Two racks of lamps that look at the rocket
    for i in range(-2, 3):
        for y in range(top + 2, top + 5):
            d.set(cx + 2 * a, y, cz + i, LAMP if y != top + 3 or i % 2 else GREY)
            d.set(cx + i, y, cz + 2 * b, LAMP if y != top + 3 or i % 2 else GREY)
    d.set(cx - 2 * a, top + 2, cz - 2 * b, "andesite_wall")
    d.box(cx + 2 * a, top + 5, cz + 2 * b, cx + 2 * a, top + 6, cz + 2 * b, "andesite_wall")


def bus(x, z):
    """It brought the crew, and then it went back for some more."""
    for px in range(x, x + 11):
        for pz in range(z, z + 4):
            edge = px in (x, x + 10) or pz in (z, z + 3)
            d.set(px, 1, pz, GREY)
            for y in (2, 3, 4):
                if edge:
                    d.set(px, y, pz, ORANGE if y == 2 else WHITE if (px - x) % 3 == 0 else "gray_stained_glass_pane")
            d.set(px, 5, pz, WHITE)
            if 0 < pz - z < 3 and px - x in (3, 4, 7):
                d.set(px, 6, pz, slab("smooth_stone"))
    for px in (x + 2, x + 8):
        for pz in (z, z + 3):
            d.set(px, 1, pz, BLACK)
    for px in range(x + 2, x + 9):
        if px != x + 5:
            d.set(px, 2, z + 2, stairs("dark_oak", "west"))
            if px < x + 5:
                d.set(px, 2, z + 1, stairs("dark_oak", "west"))
    d.set(x + 9, 2, z + 2, stairs("dark_oak", "west"))
    hollow(x + 5, 2, z, x + 6, 3, z)
    d.set(x + 5, 1, z - 1, slab("smooth_stone"))
    d.set(x + 6, 1, z - 1, slab("smooth_stone"))
    d.set(x + 4, 3, z + 2, "brown_shulker_box[facing=up]")
    d.set(x + 10, 2, z + 1, LAMP)
    d.set(x + 10, 2, z + 2, LAMP)


def clock(cx, cz):
    """Everybody could see how long it would be. The hand stands just before the top."""
    cy = 8
    for x in range(-5, 6):
        for y in range(-5, 6):
            away = math.hypot(x, y)
            if away <= 5.3:
                d.set(cx + x, cy + y, cz, BLACK if away <= 4.3 else WHITE)
    for k in range(12):
        x, y = round(3.9 * math.sin(k * math.pi / 6)), round(3.9 * math.cos(k * math.pi / 6))
        d.set(cx + x, cy + y, cz, LAMP)
    d.set(cx, cy + 4, cz, ORANGE)
    d.set(cx, cy + 5, cz, ORANGE)
    for x, y in ((0, 0), (0, 1), (-1, 2), (-1, 3)):
        d.set(cx + x, cy + y, cz + 1, ORANGE)
        d.set(cx + x, cy + y, cz, BLACK)
    for x in (-3, 3):
        d.box(cx + x, 0, cz - 1, cx + x, cy + 2, cz - 1, GREY)
        d.box(cx + x, 0, cz, cx + x, cy - 5, cz, GREY)


def pool():
    """Four deep, flush with the pad, under the end of the gantry."""
    for x in range(43, 56):
        for z in range(52, 64):
            edge = x in (43, 55) or z in (52, 63)
            d.set(x, 3, z, ORANGE if 47 <= x <= 51 and 55 <= z <= 60 else WHITE)
            for y in range(4, PAD + 1):
                d.set(x, y, z, "water" if not edge else "smooth_quartz" if y < PAD else ORANGE if (x + z) % 4 < 2 else WHITE)
    for x in range(47, 52):
        for z in (55, 60):
            d.set(x, 3, z, ORANGE)
    for y in range(4, PAD + 1):
        d.set(44, y, 58, "ladder[facing=east,waterlogged=true]")


def landing():
    """Where the wire ends: a bed of straw, and a small shelter with a way down."""
    for x in range(66, 75):
        for z in range(68, 74):
            d.set(x, 0, z, "coarse_dirt")
    for x in (68, 72):
        z = 72 if x == 68 else 71
        d.box(x, 1, z, x, 3, z, GREY)
        d.set(x, 4, z, ORANGE)
    d.box(66, 1, 74, 73, 1, 74, "hay_block[axis=x]")
    d.box(67, 2, 74, 72, 2, 74, "hay_block[axis=x]")
    basket(70, 1, 69)
    # The shelter: thick walls, a round back, earth against it
    x1, x2, z1, z2 = 55, 64, 68, 77
    d.box(x1, 0, z1, x2, 5, z2, "foundation")
    d.box(x1 + 1, 6, z1 + 1, x2 - 1, 6, z2 - 1, "foundation")
    d.box(x1 + 1, 5, z1, x2, 5, z1, ORANGE)
    d.box(x2, 5, z1, x2, 5, z2, ORANGE)
    d.box(x1, -9, 60, 60, 2, z1, "foundation")
    d.box(x1, 0, 64, 60, 3, z1, "foundation")
    hollow(57, 1, 70, 62, 4, 75)
    d.walls(56, 1, 69, 63, 4, 76, WHITE)
    d.walls(56, 2, 69, 63, 2, 76, ORANGE)
    d.box(57, 5, 70, 62, 5, 75, PALE)
    d.box(57, 0, 70, 62, 0, 75, STEEL)
    hollow(63, 1, 72, 64, 3, 73)
    d.box(63, 0, 72, 64, 0, 73, STEEL)
    for z in (71, 74):
        d.box(x2 + 1, 1, z, x2 + 1, 3, z, ORANGE)
    d.box(x2 + 1, 4, 71, x2 + 1, 4, 74, ORANGE)
    d.set(x2 + 1, 4, 72, LAMP)
    d.box(65, 0, 71, 65, 0, 74, "paving_2")
    d.set(62, 3, 76, GLASS)
    d.set(62, 3, 77, GLASS)
    d.set(60, 3, 76, GLASS)
    d.set(60, 3, 77, GLASS)
    d.set(60, 5, 72, LAMP)
    for x in (59, 60, 61):
        chair(x, 1, 75, "north", "birch")
    d.set(62, 1, 75, "barrel[facing=north]")
    d.set(57, 1, 75, "white_shulker_box[facing=up]")
    d.set(58, 1, 75, "orange_wool")
    for z in (71, 72, 73):
        d.set(59, 1, z, BARS)
    d.set(62, 1, 70, "green_concrete")
    d.set(62, 2, 70, LAMP)
    # The stair down to the corridor
    climb(58, -8, 62, "south", 9, 2, under="foundation")
    hollow(57, -8, 52, 58, -6, 61)
    d.box(57, 0, 71, 58, 0, 71, STEEL)


# ------------------------------------------------------------------------------------------------ Below and inside the mound

LINED = []


def room(x1, y, z1, x2, z2, high, floor=STEEL, wall="white_terracotta", ceiling=PALE, band=None):
    """Lines a room. The floor lies on layer y; everything is emptied later, once all walls stand."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, min(d.size, z2 + 2)):
            for yy in range(y, y + high + 2):
                edge = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1)
                block = floor if yy == y else ceiling if yy == y + high + 1 else band if band and yy == y + 1 else wall
                if edge or yy in (y, y + high + 1):
                    d.set(x, yy, z, block(x, yy, z) if callable(block) else block)
    LINED.append((x1, y + 1, z1, x2, y + high, z2))


def checks(a, b):
    return lambda x, y, z: a if (x + z) % 2 else b


def ways_in():
    """A cut through the slope, with a roof, to the rooms on the ground."""
    for x1, x2, edge, inner, step in ((24, 26, 70, 62, 1), (54, 55, 8, 15, -1)):
        for z in range(min(edge, inner), max(edge, inner) + 1):
            for x in range(x1 - 1, x2 + 2):
                deep = (edge - z) * step                          # How far under the slope
                for y in range(0, 5):
                    side = x in (x1 - 1, x2 + 1)
                    if y == 0:
                        d.set(x, y, z, "paving_2")
                    elif side and (y < 4 or deep >= 1):
                        d.set(x, y, z, "foundation")
                    elif y < 4:
                        d.blocks.pop((x, y, z), None)
                    elif deep >= 1:
                        d.set(x, y, z, ORANGE if deep == 1 else "foundation")
                for y in range(5, 8):
                    if deep < y - 1:
                        d.blocks.pop((x, y, z), None)
        d.set(x1 - 1, 3, edge, LAMP)
        d.set(x2 + 1, 3, edge, LAMP)
        d.set((x1 + x2) // 2, 4, (edge + inner) // 2, LAMP)


def below():
    wall = lambda x, y, z: ORANGE if y == -7 else PALE
    dark = lambda x, y, z: GREY if (x + z) % 5 else STEEL
    # Corridors
    room(14, DEEP, 49, 58, 51, 3, dark, wall)
    room(38, DEEP, 52, 40, 78, 3, dark, wall)
    room(45, DEEP, 31, 47, 48, 3, dark, wall)
    room(14, DEEP, 27, 56, 29, 3, dark, wall)
    room(54, DEEP, 16, 55, 26, 3, dark, wall)
    # Cables, batteries
    room(43, DEEP, 54, 54, 63, 3, "gray_concrete", "light_gray_terracotta")
    room(50, DEEP, 49, 57, 49, 7, STEEL, PALE)
    # Valves
    room(41, DEEP, 13, 51, 25, 3, "smooth_stone", "white_terracotta")
    # The pump hall
    room(13, -14, 9, 38, 25, 8, STEEL, lambda x, y, z: "foundation" if x % 6 == 2 or z % 6 == 3 else "light_gray_terracotta")
    # On the ground
    room(24, 0, 50, 30, 62, 4, checks("white_concrete", "light_gray_concrete"), PLASTER, band=ORANGE)
    room(17, 0, 50, 22, 55, 4, checks("orange_terracotta", "white_terracotta"), PLASTER)
    room(32, 0, 50, 37, 62, 4, "light_gray_concrete", "white_concrete")
    room(39, 0, 50, 41, 62, 4, GREY, "light_gray_terracotta")
    blast_shelter_walls()
    for box in LINED:
        hollow(*box)
    shelter_air()
    # Doorways
    for x1, y, z1, x2, z2 in ((23, 1, 53, 23, 54), (31, 1, 53, 31, 54), (38, 1, 56, 38, 57), (39, -8, 52, 39, 52), (48, -8, 52, 50, 53), (46, -8, 26, 47, 26), (45, -8, 30, 47, 30), (45, -8, 48, 47, 48), (54, -8, 26, 55, 26),
                              (25, -8, 26, 28, 26), (38, -8, 52, 40, 52), (57, -8, 52, 58, 53)):
        hollow(x1, y, z1, x2, y + 2 if y < 0 else y + 1, z2)
    # Stairs from the hall on the ground to the corridor
    d.box(27, -9, 51, 31, -1, 60, "foundation")
    climb(30, -8, 52, "south", 9, 3, under="foundation")
    hollow(28, -8, 51, 30, -6, 51)
    d.box(27, -8, 51, 27, -6, 51, PALE)
    hollow(27, -8, 51, 27, -6, 51)
    hollow(31, -8, 51, 31, -6, 51)
    for z in range(52, 60):
        d.set(27, 1, z, BARS)
    for x in (28, 29, 30):
        d.set(x, 1, 51, BARS)
    d.set(27, 1, 51, BARS)
    # Stairs to the north door
    d.box(53, -9, 15, 56, 0, 24, "foundation")
    climb(54, -8, 24, "north", 9, 2, under="foundation")
    hollow(54, 1, 12, 55, 3, 15)
    # And from the trench
    for z in (47, 48):
        for y in range(-4, 1):
            for x in (49, 50, 51):
                if x == 50 and y in (-3, -2):
                    d.set(x, y, z, "air")
                else:
                    d.set(x, y, z, ORANGE if z == 47 and y > -4 else "foundation")
    d.door(50, -3, 48, "south", "iron", open=True)
    d.set(50, 0, 47, LAMP)
    d.box(49, DEEP, 49, 51, -4, 49, STEEL)
    climb(56, -8, 49, "west", 5, 1, under=STEEL)
    for x in range(52, 57):
        for y in range(-8, -3):
            if y < -4 - (x - 52):
                d.set(x, y, 49, STEEL)
    hollow(49, -3, 49, 51, -1, 49)
    d.set(50, 0, 49, LAMP)
    # Lamps in all corridors, and cables along their walls
    for x in range(17, 58, 6):
        for z in (50, 28):
            if d.get(x, -5, z) is not None:
                d.set(x, -5, z, LAMP)
    for z in range(55, 78, 6):
        d.set(39, -5, z, LAMP)
    for z in range(33, 47, 5):
        d.set(46, -5, z, LAMP)
    for z in range(53, 79):
        d.set(37, -6, z, ORANGE if z % 6 else GREY)
        d.set(41, -6, z, BLACK if z % 6 else GREY)
    for x in range(14, 57):
        if empty(x, -6, 26) or d.get(x, -6, 26) is None or x in (25, 26, 27, 28, 46, 47, 54, 55):
            continue
        d.set(x, -6, 26, BLACK if x % 6 else GREY)
    d.mark(39, -8, 78, "tunnel", "south")
    rooms_on_the_ground()
    cables()
    valves()
    pumps()
    blast_shelter()


def rooms_on_the_ground():
    # The hall: helmets, a plan of the pad, the way down
    for z in (57, 58, 60, 61):
        d.set(24, 1, z, "barrel[facing=east]")
        d.set(24, 2, z, trap("iron", "east", open=True))
    d.set(24, 1, 50, "orange_shulker_box[facing=up]")
    d.set(25, 1, 50, "orange_shulker_box[facing=up]")
    d.set(24, 2, 50, "white_shulker_box[facing=up]")
    for x, z in ((25, 52), (25, 57), (28, 61)):
        d.set(x, 5, z, LAMP)
    # The canteen: tables, a counter, a board to throw at
    for x in range(17, 21):
        d.set(x, 1, 50, ["smoker[facing=south]", "white_concrete", "cauldron", "white_concrete"][x - 17])
    d.set(18, 2, 50, "flower_pot")
    d.set(20, 2, 50, "cake[bites=3]")
    d.loot(21, 1, 50, "kitchen", "south")
    d.set(22, 1, 50, "barrel[facing=up]")
    for z in (52, 55):
        for x in (18, 19, 20):
            d.set(x, 1, z, "spruce_fence")
            d.set(x, 2, z, "spruce_pressure_plate" if z == 52 else "white_carpet")
    for x in (18, 20):
        chair(x, 1, 53, "north")
    chair(19, 1, 54, "south")
    chair(17, 1, 55, "east")
    d.set(16, 3, 53, "target")
    d.set(22, 1, 55, "potted_azalea_bush")
    d.set(17, 1, 51, "jukebox")
    d.set(19, 5, 53, LAMP)
    # Where they changed: a bench down the middle, lockers, suits on hooks
    for z in range(50, 62):
        if z not in (56, 57, 53, 54):
            d.set(37, 1, z, "birch_planks" if z % 2 else "orange_concrete")
            d.set(37, 2, z, trap("birch", "west", open=True))
            d.set(37, 3, z, "birch_planks")
    for z in range(55, 62):
        d.set(32, 1, z, "white_wool" if z % 2 else "orange_wool")
        d.set(32, 2, z, "white_wool" if z % 2 else "orange_wool")
        d.set(32, 3, z, LAMP if z == 58 else trap("iron", "east", "top"))
    for z in range(56, 60):
        d.set(34, 1, z, slab("birch"))
    d.set(34, 2, 58, "white_carpet")
    for x in (33, 35):
        d.set(x, 1, 50, "cauldron")
        d.set(x, 3, 49, "glass")
    d.set(34, 1, 62, "orange_shulker_box[facing=up]")
    d.set(34, 5, 52, LAMP)
    d.set(34, 5, 59, LAMP)
    # Relays, in two rows
    for z in range(50, 62, 2):
        for x in (39, 41):
            if z == 56:
                continue
            side = "east" if x == 39 else "west"
            d.set(x, 1, z, GREY)
            d.set(x, 2, z, f"observer[facing={side}]" if z % 4 else LAMP)
            d.set(x, 3, z, "chiseled_bookshelf[facing=%s]" % side if z % 4 == 0 else GREY)
    d.set(40, 5, 53, LAMP)
    d.set(40, 5, 60, LAMP)
    chair(40, 1, 62, "north")


def cables():
    """Everything the tower was told went through here."""
    for z in (55, 58, 61):
        for x in range(44, 54):
            if x in (48, 49, 50):
                continue
            d.set(x, -8, z, GREY)
            d.set(x, -7, z, ["observer[facing=south]", "note_block", "chiseled_bookshelf[facing=south]", LAMP][(x * 7 + z) % 4])
            d.set(x, -6, z, [ORANGE, BLACK, "waxed_copper_block"][(x + z) % 3])
    for x in range(43, 55):
        if x % 3 == 0:
            d.box(x, -6, 63, x, -6, 63, BLACK)
    d.set(49, -5, 57, LAMP)
    d.set(49, -5, 61, LAMP)
    d.set(49, -8, 63, "crafting_table")
    chair(49, -8, 62, "south")
    d.set(50, -8, 63, "flower_pot")


def valves():
    """Fuel and oxygen came through here; every pipe has its wheel."""
    for i, x in enumerate((42, 45, 48)):
        tone = [WHITE, ORANGE, COPPER][i]
        d.box(x, -6, 13, x, -6, 25, tone)
        for z in (15, 19, 23):
            if x == 48 and z == 23:
                continue
            d.box(x, -8, z, x, -7, z, tone)
            d.set(x + 1, -7, z, "crimson_trapdoor[facing=east,half=bottom,open=true]")
    for x in (43, 50):
        d.set(x, -5, 21, LAMP)
        d.set(x, -5, 16, LAMP)
    d.set(51, -8, 13, "lectern[facing=west]")
    d.set(51, -8, 14, "barrel[facing=west]")
    d.set(51, -8, 20, "orange_wool")
    d.set(51, -7, 20, trap("iron", "west"))
    chair(51, -8, 17, "west")


def pumps():
    """The hall that could empty a lake in a minute: three pumps as large as a cottage, and the sump."""
    f = -14
    # A balcony at the height of the corridor, with a stair at its end
    d.box(13, DEEP, 23, 38, DEEP, 25, GRATE)
    d.box(13, DEEP, 23, 38, DEEP, 23, ORANGE)
    for x in range(13, 39):
        d.set(x, DEEP + 1, 23, BARS)
    for x in (16, 22, 31, 37):
        d.box(x, f + 1, 23, x, DEEP - 1, 23, GREY)
    hollow(13, f + 1, 24, 19, DEEP + 3, 25)
    d.box(18, DEEP, 24, 19, DEEP, 25, GREY)
    climb(14, f + 1, 24, "east", 4, 2, under=None)
    d.box(18, DEEP, 24, 18, DEEP, 25, stairs(STEEL, "east"))
    for x in range(14, 18):
        for y in (1, 2):
            soft(x, f + x - 13 + y, 23, BARS)
    # The pumps
    for k, cx in enumerate((16, 24, 32)):
        cz = 15
        d.box(cx - 2, f + 1, cz - 3, cx + 2, f + 1, cz + 3, GREY)
        tube((cx, f + 4, cz - 3), (cx, f + 4, cz + 2), 2.3, lambda t: ORANGE if t < 1 or 3 < t < 4 else WHITE)
        d.set(cx, f + 4, cz + 3, DARK)
        tube((cx, f + 4, cz - 3), (cx, f + 4, 9), 1.45, WHITE)
        tube((cx, f + 6, cz), (cx, -6, cz), 1.0, WHITE)
        d.set(cx + 1, f + 2, cz + 4, "polished_deepslate")
        d.set(cx + 1, f + 1, cz + 4, "polished_deepslate")
        d.set(cx + 1, f + 3, cz + 4, "lever[face=floor,facing=south]")
        d.set(cx, f + 9, cz + 5, LAMP)
        d.set(cx, f + 9, cz - 4, LAMP)
    # The header that joins them, under the ceiling, and on towards the trench
    tube((13, -7, 15), (38, -7, 15), 1.0, lambda t: ORANGE if int(t) % 8 == 7 else WHITE)
    # Water has come up in the sump
    d.box(36, f - 0, 10, 38, f, 20, "water")
    d.box(35, f - 1, 9, 39, f - 1, 21, "foundation")
    for z in range(10, 21):
        d.set(35, f + 1, z, BARS if z % 5 else ORANGE)
    d.set(35, f + 1, 15, None)
    d.blocks.pop((35, f + 1, 15), None)
    hollow(35, f + 1, 15, 35, f + 1, 15)
    # The corner of whoever watched them
    d.set(22, f + 1, 22, "spruce_planks")
    d.set(23, f + 1, 22, "crafting_table")
    d.set(22, f + 2, 22, "flower_pot")
    chair(23, f + 1, 21, "south")
    d.set(20, f + 1, 22, "barrel[facing=up]")
    d.loot(26, f + 1, 22, "tools", "north")
    d.bed(28, f + 1, 22, "east", "orange")


SX, SZ = 21, 60


def blast_shelter_walls():
    for x, z, away in within(8.3, SX, SZ):
        for y in range(DEEP, 0):
            r = 7.3 - max(0, y + 5) * 1.1
            if away <= r + 1:
                d.set(x, y, z, "foundation" if away > r + .2 else WHITE)
    d.box(18, DEEP, 52, 24, -4, 54, "foundation")


def shelter_air():
    for x, z, away in within(7.3, SX, SZ):
        for y in range(DEEP + 1, -1):
            r = 6.6 - max(0, y + 5) * 1.2
            if away <= r:
                d.set(x, y, z, "air")


def blast_shelter():
    # A floor on springs
    for x, z, away in within(6.6, SX, SZ):
        d.set(x, DEEP, z, ORANGE if 3.5 < away <= 4.5 else STEEL if away <= 3.5 else GREY)
    # The round door: the frame, and the leaf swung into the room
    for w in range(-3, 4):
        for y in range(DEEP, -3):
            r = math.hypot(w, y + 7)
            if r <= 3.3:
                for z in (52, 53, 54):
                    d.set(SX + w, y, z, "air" if abs(w) <= 1 and -8 <= y <= -6 else DARK if z == 53 else ORANGE if r > 2.3 else DARK)
    for z in (52, 53, 54):
        for w in (-1, 0, 1):
            d.set(SX + w, DEEP, z, STEEL)
    for w in range(-2, 3):
        for y in range(-9, -4):
            if math.hypot(w, y + 7) <= 2.3:
                d.set(SX + 3, y, 57 + w, ORANGE if math.hypot(w, y + 7) > 1.9 else PALE)
    d.set(SX + 2, -7, 57, "iron_trapdoor[facing=west,half=bottom,open=true]")
    d.set(SX + 3, -8, 55, DARK)
    # Benches around the wall
    for x, z, away in within(6.6, SX, SZ):
        if away > 5.6 and z > 57 and abs(x - SX) > 1 and empty(x, -8, z):
            side = inward(x, z, SX, SZ)
            d.set(x, -8, z, stairs("birch", opposite(side)))
    # The periscope
    for y in range(-6, 10):
        d.set(SX, y, SZ, COPPER if y > -5 else DARK)
    d.set(SX, -7, SZ, BLACK)
    d.set(SX, -7, SZ - 1, "polished_blackstone_button[face=wall,facing=north]")
    d.set(SX, -7, SZ + 1, "polished_blackstone_button[face=wall,facing=south]")
    for x, side in ((SX - 1, "west"), (SX + 1, "east")):
        d.set(x, -7, SZ, f"lever[face=wall,facing={side}]")
    d.set(SX, 10, SZ, DARK)
    d.set(SX, 10, SZ - 1, "black_stained_glass")
    d.set(SX + 1, -5, SZ, LAMP)
    d.set(SX - 1, -5, SZ, LAMP)
    # The console
    for x in (SX - 1, SX, SX + 1):
        d.set(x, -8, SZ + 6, DARK)
        d.set(x, -7, SZ + 6, [ORANGE, LAMP, ORANGE][x - SX + 1])
    d.set(SX, -8, SZ + 5, DARK)
    d.set(SX - 1, -8, SZ + 5, stairs("polished_deepslate", "south"))
    d.set(SX + 1, -8, SZ + 5, stairs("polished_deepslate", "south"))
    d.set(SX, -7, SZ + 5, "lever[face=floor,facing=north]")
    d.mark(SX, -7, SZ + 5, "switch", None, 0)
    d.loot(SX - 5, -8, SZ - 3, "medical", "east")
    d.set(SX - 4, -8, SZ - 4, "barrel[facing=up]")
    d.set(SX - 4, -7, SZ - 4, "barrel[facing=up]")
    d.set(SX - 3, -8, SZ + 1, "spruce_fence")
    d.set(SX - 3, -7, SZ + 1, "red_carpet")
    d.set(SX - 3, -8, SZ, "barrel[facing=up]")
    d.set(SX + 4, -8, SZ + 1, "orange_carpet")


mound()
crawler_way()
front()
pool()
water_tower(13, 13)
sphere(66, 11, 12)
for each in ((3, 3), (75, 3), (3, 75), (75, 75)):
    mast(*each)
bus(9, 74)
clock(50, 76)
ways_in()
landing()
trench()
below()
launcher()
rocket()
tower()
arms()
d.save()
