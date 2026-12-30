"""A pleasure pier at low tide: a boardwalk on piles over sand and pools, with a funfair on it.

  Gate      two towers and the word PIER; penny arcade to the west of it, kitchen and hall of mirrors to the east
  Middle    carousel; theatre and helter-skelter in the west, ghost train and shooting gallery in the east
  North     the big wheel, a fortune teller's tent, stalls and the sea view
  Round it  a wooden roller coaster. Its rails join up, and the lift still has power: bring a minecart
  Below     piles, boats, the menders' workshop, and something under the stage
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("pleasure_pier", "Pleasure pier")

LAMP = "redstone_lamp"
D = 4                                                               # The deck; people stand on layer 5
WHITE, RED, BLUE, YELLOW = "white_concrete", "red_concrete", "blue_concrete", "yellow_concrete"
WHEEL, CAROUSEL, HELTER = (31.5, 21), (31.5, 34), (14.5, 38.5)


# ------------------------------------------------------------------------------------------------ Tools

def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def candles(colour, n=1):
    return f"{colour}_candle[candles={n},lit=false]"


def disc(centre, radius, inner=-1):
    reach = int(radius) + 2
    return [(x, z) for x in range(int(centre[0]) - reach, int(centre[0]) + reach + 2) for z in range(int(centre[1]) - reach, int(centre[1]) + reach + 2)
            if inner < math.hypot(x - centre[0], z - centre[1]) <= radius]


def striped(x, z, one, two, wide=2):
    return one if (x // wide + z // wide) % 2 else two


def lamp_post(x, z, y=D + 1):
    d.set(x, y, z, "trim")
    d.box(x, y + 1, z, x, y + 3, z, "trim_wall")
    d.set(x, y + 4, z, LAMP)
    d.set(x, y + 5, z, slab("trim"))


def person_high(x, y, z, head, body, turn=0):
    """A figure two blocks high."""
    d.set(x, y, z, body)
    d.set(x, y + 1, z, f"{head}[rotation={turn}]")


# ------------------------------------------------------------------------------------------------ Beach and boardwalk

d.box(0, 0, 0, 63, 0, 63, "sand")
for x in range(64):
    for z in range(64):
        n = math.sin(x * 0.31 + 1.3) + math.sin(z * 0.27 + x * 0.09) + math.sin((x - z) * 0.17)
        if n > 1.55 and 1 < x < 62 and 1 < z < 54:
            d.set(x, 0, z, "water")                                 # Pools the tide has left
            d.set(x, -1, z, "sand")
        elif n > 1.25:
            d.set(x, 0, z, "gravel" if (x * 7 + z * 3) % 3 else "clay")
        elif n < -1.7 and (x < 3 or x > 60 or z > 56 or z < 3):
            d.set(x, 1, z, "tall_dry_grass" if (x + z) % 2 else "short_dry_grass")


def on_deck(x, z):
    if 4 <= x <= 59 and 4 <= z <= 55:
        corner = min(x - 4, 59 - x) + min(z - 4, 55 - z)
        return corner >= 3
    return False


DECK = {(x, z) for x in range(64) for z in range(64) if on_deck(x, z)}
EDGE = {(x, z) for x, z in DECK if any((x + a, z + b) not in DECK for a in (-1, 0, 1) for b in (-1, 0, 1))}
for x, z in DECK:
    d.set(x, D, z, "trim" if (x, z) in EDGE else "wood" if (x // 4) % 5 else "wood_beam[axis=z]")
    d.set(x, D - 1, z, "wood_beam[axis=x]" if z % 6 == 4 else None)
    if x % 6 == 4 and z % 6 == 4 or (x, z) in EDGE and (x % 6 == 4 or z % 6 == 4):
        d.box(x, 1, z, x, D - 1, z, "wood_log[axis=y]")
        d.set(x, 0, z, "mossy_cobblestone")
    if (x, z) in EDGE:
        d.set(x, D + 1, z, "trim_wall" if (x + z) % 4 else "trim")
for x in range(64):                                                  # A valance under the edge
    for z in range(64):
        for side, (dx, dz) in SIDES.items():
            if (x, z) not in DECK and (x + dx, z + dz) in DECK:
                d.set(x, D, z, stairs("trim", side, top=True))

# Steps up from the street
for i in range(4):
    d.box(24, 1 + i, 59 - i, 39, 1 + i, 59 - i, stairs("trim", "north"))
    d.box(24, 0, 59 - i, 39, i, 59 - i, "foundation")
    for x in (22, 23, 40, 41):
        d.box(x, 0, 59 - i, x, i + 1, 59 - i, "foundation")
        d.set(x, i + 2, 59 - i, "trim_slab")
d.box(24, D + 1, 55, 39, D + 1, 55, None)
for x in range(24, 40):
    d.blocks.pop((x, D + 1, 55), None)
    d.set(x, D, 56, stairs("trim", "north"))
d.box(0, 0, 61, 63, 0, 63, "paving")
d.box(20, 0, 60, 43, 0, 60, "paving")
for x in range(20, 44):
    for z in range(60, 64):
        if (x + z) % 4 == 0:
            d.set(x, 0, z, "paving_2")

# ------------------------------------------------------------------------------------------------ The roller coaster

def track():
    """Every cell of the line: x, z and the layer of its rail."""
    path = []

    def go(x1, z1, x2, z2, y, profile):
        """From one corner to just before the next. The profile lists steps up or down, and stretches of level track."""
        n = max(abs(x2 - x1), abs(z2 - z1))
        steps = []
        for kind, count in profile:
            steps += [kind] * count
        steps += [0] * (n - len(steps))
        for i in range(n):
            path.append((x1 + (x2 > x1) * i - (x2 < x1) * i, z1 + (z2 > z1) * i - (z2 < z1) * i, y))
            y += steps[i]
        return y

    y = go(56, 46, 56, 8, 6, ((0, 12), (1, 21)))                    # Station, then the lift hill north
    y = go(56, 8, 6, 8, y, ((0, 2), (-1, 15), (0, 2), (1, 7), (0, 2), (-1, 7), (0, 2), (1, 5)))
    y = go(6, 8, 6, 46, y, ((0, 2), (-1, 9), (0, 3), (1, 6), (0, 2), (-1, 6), (0, 3), (1, 4)))
    y = go(6, 46, 56, 46, y, ((0, 12), (1, 3), (0, 2), (-1, 3), (0, 8), (1, 2), (0, 1), (-1, 2), (0, 9), (-1, y - 6)))
    return path


TRACK = track()
NAMES = {(0, -1): "north", (0, 1): "south", (1, 0): "east", (-1, 0): "west"}
for i, (x, z, y) in enumerate(TRACK):
    before, after = TRACK[i - 1], TRACK[(i + 1) % len(TRACK)]
    sides = [(each[0] - x, each[1] - z) for each in (before, after)]
    up = [side for side, each in zip(sides, (before, after)) if each[2] > y]
    straight = sides[0][0] == -sides[1][0] and sides[0][1] == -sides[1][1]
    names = {NAMES[side] for side in sides}
    shape = "ascending_" + NAMES[up[0]] if up else "north_south" if names == {"north", "south"} else "east_west" if names == {"east", "west"} else \
        ("north_" if "north" in names else "south_") + ("east" if "east" in names else "west")
    d.set(x, y - 1, z, "wood")
    climbing = 11 <= i <= 33 or i in (2, 3, 6, 7)
    if climbing and straight and i % 2 == 0:                         # The lift still pulls
        d.set(x, y - 1, z, "redstone_block")
        d.set(x, y, z, f"powered_rail[powered=true,shape={shape}]")
    else:
        d.set(x, y, z, f"rail[shape={shape}]")
    ax, az = (1, 0) if sides[1][1] else (0, 1)                       # Across the line
    for s in (-1, 1):
        d.set(x + ax * s, y - 1, z + az * s, ("red" if i % 8 < 4 else "white") + "_concrete_slab[type=top]")
    if straight and i % 2 == 0 and y > D + 3 and not (z == 46 and 26 <= x <= 37):   # Trestles; the avenue stays open
        for s in (-1, 1):
            d.box(x + ax * s, D + 1, z + az * s, x + ax * s, y - 2, z + az * s, "wood_beam[axis=y]" if i % 8 == 0 else "wood_fence" if y > 11 or i % 4 == 0 else None)
            if y > 10 and i % 4 == 0:
                d.set(x + ax * s, y, z + az * s, "wood_fence")
        for h in range(D + 7, y - 2, 5):
            d.set(x, h, z, "wood_fence")
TALL = {(x, z): y for x, z, y in TRACK}
for i, (x, z, y) in enumerate(TRACK):                                # Long beams, and braces between the trestles
    after = TRACK[(i + 1) % len(TRACK)]
    ax, az = (1, 0) if after[1] != z else (0, 1)
    for h in range(D + 7, y - 2, 5):
        for s in (-1, 1):
            if d.get(x + ax * s, h, z + az * s) is None:
                d.set(x + ax * s, h, z + az * s, "wood_fence")
    for h in range(D + 7, y - 6, 5):
        step = i % 8
        lift = step if step < 5 else 8 - step
        for s in (-1, 1):
            if 0 < lift < 5 and d.get(x + ax * s, h + lift, z + az * s) is None and h + lift < y - 1:
                d.set(x + ax * s, h + lift, z + az * s, "wood_fence")

# ------------------------------------------------------------------------------------------------ The big wheel

def ring_cells(radius, wide=1.0):
    return [(x, y) for x in range(12, 52) for y in range(3, 40) if radius - wide / 2 <= math.hypot(x - WHEEL[0], y - WHEEL[1]) < radius + wide / 2]


CABINS = 12
CABIN_COLOURS = ("red", "yellow", "light_blue", "lime", "orange", "blue")
for z in (12, 16):
    for x, y in ring_cells(15, 1.25):
        d.set(x, y, z, "trim")
    for i in range(CABINS):
        a = math.radians(i * 30)
        for r in range(2, 58):
            x, y = WHEEL[0] + r / 4 * math.cos(a), WHEEL[1] + r / 4 * math.sin(a)
            d.set(math.floor(x + 0.5), math.floor(y + 0.5), z, "accent" if i % 2 == 0 else "wood")
    for x, y in ring_cells(8.6, 1):
        d.set(x, y, z, "trim_wall") if d.get(x, y, z) is None else None
    for x, y in ring_cells(1.2, 2.6):
        d.set(x, y, z, "red_concrete")
    for i in range(24):                                              # Bulbs along the rim
        a = math.radians(i * 15 + 7.5)
        x, y = round(WHEEL[0] + 15 * math.cos(a)), round(WHEEL[1] + 15 * math.sin(a))
        d.set(x, y, z + (-1 if z == 12 else 1), LAMP if i % 2 else "yellow_concrete")
for x, y in ring_cells(0.8, 1.5):                                    # The axle, long enough to rest on its supports
    d.box(x, y, 10, x, y, 18, "iron_block")
for z, lean in ((10, -1), (18, 1)):                                  # A leg to each side, before and behind
    for s in (-1, 1):
        for h in range(D + 1, 23):
            x = 31.5 + s * (0.5 + (22 - h) * 0.55)
            d.set(math.floor(x), h, z, "trim")
            d.set(math.floor(x) + s, h, z, "trim") if h < 21 else None
    for h in (9, 15):
        half = int(0.5 + (22 - h) * 0.55)
        d.box(31 - half, h, z, 32 + half, h, z, "trim")
    d.box(30, 20, z, 33, 22, z, "trim")
    d.box(29, 23, z, 34, 23, z, slab("trim"))


def cabin(cx, cy, colour, open_top=False):
    """A gondola three wide between the two rims; cy is the layer of its floor."""
    for x in (cx - 1, cx, cx + 1):
        for z in (13, 14, 15):
            middle = x == cx and z == 14
            d.set(x, cy, z, f"{colour}_concrete" if not middle else "wood")
            if not middle:
                d.set(x, cy + 1, z, f"{colour}_concrete" if x != cx and z != 14 else "white_concrete_slab[type=bottom]" if x == cx else f"{colour}_concrete_slab[type=bottom]")
                d.set(x, cy + 2, z, "iron_bars" if x != cx and z != 14 else None) if x != cx and z != 14 else d.blocks.pop((x, cy + 2, z), None)
            else:
                d.blocks.pop((x, cy + 1, z), None)
                d.blocks.pop((x, cy + 2, z), None)
            d.set(x, cy + 3, z, f"{colour if (x + z) % 2 else 'white'}_concrete_slab[type=bottom]" if not (open_top and middle) else None)


for i in range(CABINS):
    a = math.radians(i * 30 + 90)
    x, y = round(31 + 15 * math.cos(a)), round(WHEEL[1] + 15 * math.sin(a))
    if i == 6:
        continue                                                    # The lowest one stands at the platform, drawn below
    cabin(x, y - 3, CABIN_COLOURS[i % 6])
# The lowest cabin is the way up: rungs lead from its roof to the axle, and from there to the top
d.box(28, D + 1, 12, 35, D + 1, 16, "wood")
for z in (11, 17):
    d.box(28, D + 1, z, 35, D + 1, z, "wood_slab[type=bottom]")
cabin(31, 6, "blue")
d.clear(31, 7, 16, 31, 8, 16)
d.clear(31, 7, 12, 31, 8, 12)
d.clear(31, 7, 13, 31, 8, 15)
d.box(31, 7, 14, 31, 33, 14, "trim")
d.box(31, 7, 15, 31, 33, 15, "ladder[facing=south]")
d.box(30, 20, 13, 33, 20, 15, "wood")                                # A place to rest at the axle
d.set(31, 20, 15, "ladder[facing=south]")
d.box(30, 21, 13, 30, 21, 15, "wood_fence")
d.box(33, 21, 13, 33, 21, 15, "wood_fence")
cabin(31, 33, "red")
d.set(31, 33, 14, "wood")
d.set(31, 33, 15, "ladder[facing=south]")
d.blocks.pop((31, 34, 15), None)
d.blocks.pop((31, 34, 14), None)
d.loot(31, 34, 13, "treasure", "south")
d.set(32, 34, 14, "gray_wool")
d.set(30, 34, 14, candles("white", 2))

# ------------------------------------------------------------------------------------------------ The carousel

def spin(x, z):
    """The way a rider faces here, going round clockwise."""
    dx, dz = x - CAROUSEL[0], z - CAROUSEL[1]
    return ("north" if dx < 0 else "south") if abs(dx) > abs(dz) else ("east" if dz < 0 else "west")


for x, z in disc(CAROUSEL, 7.2):
    far = math.hypot(x - 31.5, z - 34)
    d.set(x, 5, z, "wood_slab[type=bottom]" if far > 6.3 else "wood")
for x, z in disc(CAROUSEL, 6.3):
    d.set(x, 5, z, "wood_slab[type=top]" if math.hypot(x - 31.5, z - 34) < 6 else "wood_slab[type=bottom]")
for x, z in disc(CAROUSEL, 1.7):                                     # Mirrors and an organ at the heart of it
    d.box(x, 6, z, x, 10, z, "white_concrete")
    d.set(x, 7, z, "light_blue_stained_glass" if (x + z) % 2 else "glass")
    d.set(x, 8, z, "light_blue_stained_glass" if (x + z) % 2 else "glass")
    d.set(x, 9, z, "yellow_concrete")
for x, z in disc(CAROUSEL, 8.1):                                     # The canopy: striped, with a scalloped edge
    far = math.hypot(x - 31.5, z - 34)
    turn = int((math.degrees(math.atan2(z - 34, x - 31.5)) % 360) // 22.5)
    colour = "red" if turn % 2 else "white"
    high = 11 + max(0, round((8.1 - far) * 0.62))
    d.set(x, high, z, colour + "_wool")
    if far > 7.1:
        d.set(x, 10, z, "yellow_concrete" if turn % 2 else "red_concrete")
    elif far > 1.7 and d.get(x, high - 1, z) is None and high > 11:
        d.set(x, high - 1, z, "white_wool" if far < 6 else colour + "_wool")
d.box(31, 16, 34, 32, 17, 34, "yellow_concrete")
d.box(31, 18, 34, 31, 18, 34, "waxed_lightning_rod[facing=up]")
HORSES = ("white", "brown", "black", "light_gray", "white", "yellow", "brown", "white", "gray", "pink")
SADDLES = ("red", "blue", "yellow", "purple")
for ring, count, turn in ((5.2, 8, 22), (3.0, 4, 45)):
    for i in range(count):
        a = math.radians(turn + 360 * i / count)
        x, z = round(CAROUSEL[0] + ring * math.cos(a)), round(CAROUSEL[1] + ring * math.sin(a))
        side = spin(x, z)
        dx, dz = SIDES[side]
        y = 7 + i % 2
        c = HORSES[(i + int(ring)) % 10]
        d.box(x, 6, z, x, 10, z, "wood_fence")
        d.set(x, y, z, c + "_concrete")
        ahead, behind = (x + dx, y, z + dz), (x - dx, y, z - dz)
        if d.get(*ahead) is None:
            d.set(*ahead, f"{c}_concrete_stairs[facing={opposite(side)},half=top]")
            d.set(ahead[0], y + 1, ahead[2], f"{c}_concrete_slab[type=bottom]")
        if d.get(*behind) is None:
            d.set(*behind, f"{c}_concrete_stairs[facing={side},half=top]")
            d.set(behind[0], y + 1, behind[2], SADDLES[i % 4] + "_carpet")
d.set(31, 10, 40, LAMP)
d.set(31, 10, 28, LAMP)

# ------------------------------------------------------------------------------------------------ The helter-skelter

HX, HZ = HELTER


def tower_radius(y):
    return 3.6 if y < 11 else 3.1 if y < 18 else 2.6


for y in range(5, 25):
    r = tower_radius(y)
    for x, z in disc(HELTER, r):
        far = math.hypot(x - HX, z - HZ)
        if far > r - 1.05:
            turn = (math.degrees(math.atan2(z - HZ, x - HX)) + y * 14) % 90
            d.set(x, y, z, "red_wool" if turn < 45 else "white_wool")
for y in range(5, 25):                                               # Inside, a stair winds round a post
    d.box(14, y, 38, 15, y, 39, "wood_beam[axis=y]")
STEPS = [(13, 37), (14, 37), (15, 37), (16, 37), (16, 38), (16, 39), (16, 40), (15, 40), (14, 40), (13, 40), (13, 39), (13, 38)]
for i in range(18):
    y = 5 + i
    x, z = STEPS[(i + 9) % 12]
    x2, z2 = STEPS[(i + 10) % 12]
    side = NAMES[(x2 - x, z2 - z)]
    d.set(x, y, z, stairs("wood", side))
    for h in range(1, 4):
        d.blocks.pop((x, y + h, z), None)
for x, z in disc(HELTER, 4.6):                                       # The lookout at the top, and the cone above it
    far = math.hypot(x - HX, z - HZ)
    if d.get(x, 23, z) in (None, "red_wool", "white_wool"):
        d.set(x, 22, z, "wood") if (x, z) not in STEPS or d.get(x, 22, z) is None and (x, z) in (STEPS[3], STEPS[4], STEPS[5]) else None
for x, z in disc(HELTER, 4.6, 3.6):
    d.set(x, 22, z, "wood")
    d.set(x, 23, z, "wood_fence")
for x, z in disc(HELTER, 2.6, 1.5):
    for y in (23, 24, 25):
        if d.get(x, y, z) in ("red_wool", "white_wool"):
            d.blocks.pop((x, y, z), None)
for x, z in ((12, 36), (17, 36), (12, 41), (17, 41)):
    d.box(x, 23, z, x, 25, z, "wood_fence")
for i in range(6):
    for x, z in disc(HELTER, 5.2 - i * 0.85):
        d.set(x, 26 + i, z, "yellow_wool" if i == 0 and math.hypot(x - HX, z - HZ) > 4.3 else ("red_wool", "white_wool")[i % 2])
d.box(14, 32, 38, 14, 33, 38, "waxed_lightning_rod[facing=up]")
# The slide: two and a half turns round the outside
SLIDE = {}
top, turns = 22.5, 2.25
for step in range(0, int(360 * turns), 3):
    a = math.radians(45 + step)
    y = top - (top - 5.4) * step / (360 * turns)
    for r in (4.6, 5.3):
        x, z = math.floor(HX + r * math.cos(a) + 0.5), math.floor(HZ + r * math.sin(a) + 0.5)
        SLIDE.setdefault((x, z, round(step / 360 * 1.0 + 0.0)), y)
    x, z = math.floor(HX + 6.3 * math.cos(a) + 0.5), math.floor(HZ + 6.3 * math.sin(a) + 0.5)
    if d.get(x, round(y), z) is None:
        d.set(x, round(y), z, "red_concrete" if int(step // 24) % 2 else "yellow_concrete")
for (x, z, _), y in SLIDE.items():
    base = math.floor(y)
    if d.get(x, base, z) in (None, "red_concrete", "yellow_concrete") and 8 <= x <= 21:
        d.set(x, base, z, "smooth_quartz_slab[type=top]" if y - base >= 0.5 else "smooth_quartz_slab[type=bottom]")
d.clear(18, 23, 38, 19, 24, 40)
d.clear(13, 5, 34, 16, 7, 35)
for x in (14, 15):
    for z in (35, 36):
        d.box(x, 5, z, x, 6, z, None)
        d.clear(x, 5, z, x, 6, z)

# ------------------------------------------------------------------------------------------------ The gate

def picture(rows, put, colours):
    """Pixels, from the top row down. put(column, row, block); a space leaves things alone."""
    for r, line in enumerate(rows):
        for c, key in enumerate(line):
            if key in colours:
                put(c, len(rows) - 1 - r, colours[key])


for x1 in (21, 39):
    x2 = x1 + 3
    d.walls(x1, 5, 50, x2, 19, 53, "wall")
    for x in (x1, x2):
        for z in (50, 53):
            d.box(x, 5, z, x, 20, z, "accent")
    d.walls(x1, 5, 50, x2, 5, 53, "foundation")
    d.walls(x1, 11, 50, x2, 11, 53, "trim")
    d.walls(x1, 16, 50, x2, 16, 53, "trim")
    d.box(x1 + 1, 16, 51, x2 - 1, 16, 52, "wood")
    d.walls(x1 - 1, 20, 49, x2 + 1, 20, 54, slab("trim", top=True))
    d.box(x1, 20, 50, x2, 20, 53, "trim")
    for y in (17, 18, 19):                                           # An open room at the top
        for a in (x1 + 1, x2 - 1):
            for z in (50, 53):
                d.blocks.pop((a, y, z), None)
        for z in (51, 52):
            for x in (x1, x2):
                d.blocks.pop((x, y, z), None)
    for a in (x1 + 1, x2 - 1):
        for z in (50, 53):
            d.set(a, 17, z, "trim_wall")
        for y in (7, 8, 13, 14):
            d.set(a, y, 53, "yellow_stained_glass_pane")
            d.set(a, y, 50, "glass_pane")
    outer = x1 if x1 < 30 else x2
    for z in (51, 52):
        d.set(outer, 17, z, "trim_wall")
    for i, r in enumerate((4, 3.7, 3.3, 2.7, 1.9, 1.0)):              # Onion caps
        for x, z in disc((x1 + 1.5, 51.5), (2.3, 2.9, 2.9, 2.3, 1.6, 0.8)[i]):
            d.set(x, 21 + i, z, "roof")
    for x, z in disc((x1 + 1.5, 51.5), 1.6):
        for y in (20, 21, 22, 23):
            d.blocks.pop((x, y, z), None)
    d.box(x1 + 1, 27, 51, x1 + 1, 29, 51, "waxed_lightning_rod[facing=up]")
    back = x1 + 1 if x1 < 30 else x2 - 1
    d.box(back, 5, 51, back, 16, 51, "ladder[facing=south]")
    d.set(back, 5, 50, "wall")
d.box(25, 10, 52, 38, 10, 53, "trim")                                # The sign
d.box(25, 16, 52, 38, 16, 53, "trim")
d.box(25, 11, 52, 38, 15, 52, "wood")
d.box(25, 11, 53, 38, 15, 53, WHITE)
picture(("### # ### ###", "# # # #   # #", "### # ##  ## ", "#   # #   # #", "#   # ### # #"), lambda c, r, b: d.set(25 + c, 11 + r, 53, b), {"#": RED})
for x in range(25, 39):
    if x % 3 == 0:
        d.set(x, 16, 54, LAMP)
        d.set(x, 10, 54, LAMP)
    d.set(x, 17, 53, "trim_wall")
    d.set(x, 17, 51, "trim_wall")
    d.set(x, 16, 51, "trim")
for x in (24, 39):
    for y in (17, 18):
        for z in (51, 52):
            d.blocks.pop((x, y, z), None)
for x, side in ((25, "west"), (38, "east")):
    d.set(x, 9, 52, stairs("trim", side, top=True))
    d.set(x, 9, 53, stairs("trim", side, top=True))
d.clear(24, 5, 51, 24, 7, 52)                                       # Tickets are sold in the west tower
d.set(24, 5, 52, "wood")
d.set(24, 6, 52, slab("wood"))
d.set(24, 8, 51, "trim")
d.set(24, 8, 52, "trim")
d.set(22, 5, 52, "wood_stairs[facing=west,half=bottom]")
d.loot(23, 5, 52, "shop", "north")
d.clear(39, 5, 51, 39, 6, 52)
d.set(39, 7, 51, "trim")
d.set(39, 7, 52, "trim")
d.set(41, 5, 52, "barrel[facing=up]")
for x in (27, 36):                                                   # Turnstiles
    d.set(x, 5, 52, "trim_wall")
    d.set(x, 6, 52, "waxed_lightning_rod[facing=east]")
d.set(30, 5, 52, "trim_wall")
d.set(33, 5, 52, "trim_wall")


def shed(x1, z1, x2, z2, high, lining, floor):
    """A pavilion of one storey: walls of the city's own stone, lined inside, and a flat roof with a rail."""
    d.walls(x1, 5, z1, x2, high, z2, "wall")
    d.walls(x1, 5, z1, x2, 5, z2, "foundation")
    d.walls(x1 + 1, 5, z1 + 1, x2 - 1, high - 1, z2 - 1, lining)
    d.box(x1 + 1, D, z1 + 1, x2 - 1, D, z2 - 1, floor)
    d.box(x1 + 1, high, z1 + 1, x2 - 1, high, z2 - 1, "flat_roof")
    d.walls(x1, high, z1, x2, high, z2, "trim")


# ------------------------------------------------------------------------------------------------ Penny arcade, west of the gate

NEON = ("black_concrete", "purple_concrete", "black_concrete", "blue_concrete", "black_concrete", "magenta_concrete", "black_concrete")
shed(7, 48, 20, 54, 10, lambda x, y, z: "purple_concrete" if y < 7 else "black_concrete" if y == 7 else "blue_concrete", lambda x, y, z: NEON[(x * 2 + z * 3 + x * z) % 7])
for a in (8, 12, 16):                                                # Arches to the street, with a bay between the piers
    for x in range(a, a + 3):
        for y in range(6, 9):
            d.blocks.pop((x, y, 54), None)
            d.set(x, y, 53, "magenta_stained_glass_pane" if y == 8 else "glass_pane")
        d.set(x, 9, 54, "trim")
        d.set(x, 5, 55, "trim_slab") if d.get(x, 5, 55) is None else None
    d.set(a, 8, 54, stairs("trim", "west", top=True))
    d.set(a + 2, 8, 54, stairs("trim", "east", top=True))
for x in (7, 11, 15, 19, 20):
    d.box(x, 5, 54, x, 12, 54, "accent")
    d.set(x, 13, 54, slab("trim"))
for x in range(7, 21):
    if d.get(x, 11, 54) is None:
        d.set(x, 11, 54, YELLOW if x % 2 else RED)
        d.set(x, 12, 54, slab("trim"))
picture(("  ####  ", " #oooo# ", "#oo##oo#", "#oo#ooo#", "#oo##oo#", " #oooo# ", "  ####  "), lambda c, r, b: d.set(10 + c, 11 + r, 53, b), {"#": "orange_concrete", "o": YELLOW})   # A giant penny
d.box(12, 11, 52, 15, 14, 52, "wood_fence")
d.box(13, 5, 48, 14, 7, 49, None)
d.clear(12, 5, 48, 14, 7, 49)
d.set(12, 7, 48, stairs("trim", "west", top=True))
d.set(14, 7, 48, stairs("trim", "east", top=True))
for x in (9, 17):
    d.box(x, 6, 48, x + 1, 7, 48, "glass_pane")
    d.box(x, 6, 49, x + 1, 7, 49, None)
    d.clear(x, 6, 49, x + 1, 7, 49)


def slot_machine(x, z, facing, colour):
    dx, dz = SIDES[facing]
    d.set(x, 5, z, f"{colour}_concrete")
    d.set(x, 6, z, "black_stained_glass")
    d.set(x, 7, z, f"{colour}_concrete_slab[type=bottom]")


for i, x in enumerate((9, 10, 11, 16, 17, 18)):                      # Rows of machines along the street wall
    slot_machine(x, 52, "north", ("red", "yellow", "lime", "cyan", "orange", "red")[i])
for i, x in enumerate((13, 14, 15)):
    d.set(x, 5, 52, ("lime", "red", "yellow")[i] + "_concrete")
    d.set(x, 6, 52, "glass")
    d.set(x, 7, 52, "light_gray_concrete_slab[type=bottom]")
d.box(16, 5, 50, 17, 5, 50, "light_gray_concrete")                   # The penny falls
d.box(16, 6, 50, 17, 6, 50, "light_weighted_pressure_plate[power=0]")
d.box(18, 5, 50, 18, 6, 50, "yellow_concrete")
d.set(9, 5, 50, "pink_wool")                                         # The crane, full of toys nobody ever won
d.set(10, 5, 50, "light_blue_wool")
d.box(9, 6, 50, 10, 6, 50, "glass")
d.box(9, 7, 50, 10, 7, 50, "red_concrete")
d.box(13, D, 48, 13, D, 48, "trim")
lamps = [(9, 51), (12, 51), (15, 51), (18, 51)]
for x, z in lamps:
    d.set(x, 9, z, LAMP)
d.loot(12, 5, 52, "shop", "north")

# ------------------------------------------------------------------------------------------------ East of the gate: fried fish, and mirrors

shed(43, 48, 56, 54, 10, lambda x, y, z: WHITE if x < 48 else "light_blue_concrete", lambda x, y, z: striped(x, z, WHITE, "light_blue_concrete", 1) if x < 48 else "light_gray_concrete")
d.box(48, 5, 49, 48, 9, 53, "white_concrete")
for a in (45, 49, 53):
    for x in range(a, a + 3):
        for y in range(6, 9):
            d.blocks.pop((x, y, 54), None)
            d.set(x, y, 53, ("glass_pane" if a == 45 else "light_blue_stained_glass_pane"))
        d.set(x, 9, 54, "trim")
    d.set(a, 8, 54, stairs("trim", "west", top=True))
    d.set(a + 2, 8, 54, stairs("trim", "east", top=True))
for x in (43, 44, 48, 52, 56):
    d.box(x, 5, 54, x, 12, 54, "accent")
    d.set(x, 13, 54, slab("trim"))
for x in range(43, 57):
    if d.get(x, 11, 54) is None:
        d.set(x, 11, 54, WHITE if x % 2 else BLUE)
        d.set(x, 12, 54, slab("trim"))
FISH = ("     oo      ", "   ######   o", " ########o oo", "##@#######oo ", "############ ", " wwwwwwww# oo", "   wwww     o")
picture(FISH, lambda c, r, b: d.set(44 + c, 12 + r, 53, b), {"#": "cyan_concrete", "w": WHITE, "@": "black_concrete", "o": "orange_concrete"})
d.box(46, 11, 53, 51, 11, 53, "wood_fence")
for x in (44, 45, 46):                                               # The hatch, under an awning
    d.set(x, 5, 48, "wood")
    for y in (6, 7):
        d.blocks.pop((x, y, 48), None)
        d.blocks.pop((x, y, 49), None)
    d.set(x, 5, 49, "smooth_quartz")
for x in range(43, 49):
    c = "light_blue" if x % 2 else "white"
    d.set(x, 9, 47, f"{c}_wool_stairs[facing=south,half=bottom]")
    d.set(x, 8, 46, f"{c}_wool_slab[type=top]") if d.get(x, 8, 46) is None else None
d.set(44, 6, 49, "cake[bites=0]")
d.set(46, 6, 49, "light_weighted_pressure_plate[power=0]")
for x, thing in ((44, "smoker[facing=north,lit=false]"), (45, "water_cauldron[level=3]"), (46, "smoker[facing=north,lit=false]")):
    d.set(x, 5, 52, thing)
d.set(47, 5, 52, "barrel[facing=north]")
d.loot(44, 5, 51, "kitchen", "east")
d.clear(47, 5, 48, 47, 6, 49)
d.door(47, 5, 48, "south", open=True)
d.set(47, 7, 49, "white_concrete")
d.set(45, 9, 51, LAMP)
# The hall of mirrors: panes and ice, and one true way through
d.clear(54, 5, 48, 55, 7, 49)
d.set(54, 7, 48, stairs("trim", "west", top=True))
d.set(55, 7, 48, stairs("trim", "east", top=True))
MAZE = (".#.....", ".#.###.", "...#...", "##.#.##", "...#...")
for row, line in enumerate(MAZE):
    for c, key in enumerate(line):
        if key == "#" and 49 <= 49 + c <= 55 and 49 <= 49 + row <= 53:
            d.box(49 + c, 5, 49 + row, 49 + c, 8, 49 + row, "light_blue_stained_glass" if (c + row) % 2 else "packed_ice")
d.box(49, 5, 53, 55, 8, 53, lambda x, y, z: "packed_ice" if d.get(x, y, z) in (None, "light_blue_concrete") else None)
d.loot(49, 5, 49, "home", "south")
for x in (50, 54):
    d.set(x, 9, 51, LAMP)

# ------------------------------------------------------------------------------------------------ The little theatre

T = (8, 19, 20, 31)
d.walls(8, 5, 19, 20, 11, 31, "wall")
d.walls(8, 5, 19, 20, 5, 31, "foundation")
d.walls(9, 5, 20, 19, 10, 30, lambda x, y, z: "wood" if y < 7 else "yellow_terracotta" if y == 7 else "red_terracotta")
d.box(9, D, 20, 19, D, 30, lambda x, y, z: "red_wool" if z in (24, 25, 26) else "dark_oak_planks")
top = d.gable_roof(7, 18, 21, 32, 11, ridge="x")
for x in (8, 20):
    for z in (19, 31):
        d.box(x, 5, z, x, 11, z, "accent")
d.box(9, 11, 20, 19, 11, 30, lambda x, y, z: "wood_beam[axis=z]" if x % 3 == 0 else None)
# Its face: a false front with a laughing mask and a weeping one
for z in range(18, 33):
    high = 13 + (5 if abs(z - 25) < 3 else 4 if abs(z - 25) < 5 else 2 if abs(z - 25) < 7 else 0)
    d.box(21, 11, z, 21, high, z, "wood_beam[axis=y]" if abs(z - 25) in (0,) else "wood")
    d.set(21, high + 1, z, slab("trim"))
MASKS = (" ##### ", "#.###.#", "#######", "#.###.#", "##...##", " ##### ")
SAD = (" ##### ", "#.###.#", "#######", "##...##", "#.###.#", " ##### ")
picture(MASKS, lambda c, r, b: d.set(22, 11 + r, 32 - c, b), {"#": YELLOW, ".": "black_concrete"})
picture(SAD, lambda c, r, b: d.set(22, 11 + r, 24 - c, b), {"#": "light_blue_concrete", ".": "black_concrete"})
for z in (18, 32):
    d.box(21, 5, z, 21, 10, z, "trim_wall")
d.clear(19, 5, 24, 20, 7, 26)
for z in (23, 27):
    d.box(20, 5, z, 20, 8, z, "trim")
d.box(20, 8, 23, 20, 8, 27, "trim")
d.box(21, 9, 22, 22, 9, 28, lambda x, y, z: ("red" if z % 2 else "white") + "_wool_slab[type=bottom]")
for z in (20, 21, 29, 30):
    d.set(20, 7, z, "yellow_stained_glass_pane")
    d.set(20, 8, z, "yellow_stained_glass_pane")
    d.set(19, 7, z, None)
    for y in (7, 8):
        d.blocks.pop((19, y, z), None)
# The stage: curtains, a painted sea, a trapdoor
d.box(9, 5, 20, 12, 5, 30, "wood")
d.box(13, 5, 20, 13, 5, 30, "wood_stairs[facing=west,half=bottom]")
d.box(13, 5, 23, 13, 5, 27, "wood")
picture(("oooooooooyo", "ooooooooooo", "ooowooooooo", "bbwwwbbbbbb", "BbbrbbBbbBb"), lambda c, r, b: d.set(9, 6 + r, 20 + c, b),
        {"o": "orange_terracotta", "y": YELLOW, "w": WHITE, "b": "light_blue_concrete", "B": BLUE, "r": "brown_concrete"})
for z in (20, 21, 29, 30):
    d.box(12, 6, z, 12, 10, z, "red_wool")
d.box(12, 10, 20, 12, 10, 30, "red_wool")
d.box(12, 9, 22, 12, 9, 28, lambda x, y, z: "yellow_wool" if z % 2 == 0 else None)
d.box(12, 11, 20, 12, 13, 30, lambda x, y, z: "red_terracotta" if d.get(x, y, z) in (None, "wood_beam[axis=z]") else None)
d.set(10, 6, 28, "dark_oak_planks")                                  # Props: a throne, a moon, a wind machine
d.set(10, 6, 22, "red_wool_stairs[facing=west,half=bottom]")
d.set(10, 9, 23, "yellow_wool")
d.box(10, 10, 23, 10, 10, 23, "iron_chain[axis=y]")
d.set(11, 6, 27, "skeleton_skull[rotation=12]")
for x in (15, 17):                                                   # Seats
    for z in list(range(21, 24)) + list(range(27, 30)):
        seat(x, 5, z, "west", "red_wool")
d.set(18, 5, 22, "red_wool_stairs[facing=east,half=bottom]")
d.set(14, 5, 28, "note_block")                                       # The pit pianist
d.set(14, 5, 29, "wood")
d.set(14, 6, 28, "white_carpet")
d.set(17, 10, 25, LAMP)
d.set(14, 10, 22, LAMP)
d.set(14, 10, 28, LAMP)
d.loot(10, 6, 20, "home", "south") if d.get(10, 6, 20) is None else None

# Under the stage: a trapdoor, rungs, and a room of planks that no plan of the pier shows
d.box(11, 1, 25, 11, 5, 25, "ladder[facing=east]")
d.box(10, 1, 25, 10, 5, 25, "wood")
d.set(11, 6, 25, "wood_trapdoor[facing=east,half=bottom,open=true]")
d.walls(8, 1, 20, 17, 3, 30, "wood_log[axis=y]")
for x in range(9, 17):
    for z in range(21, 30):
        for y in (1, 2, 3):
            if d.get(x, y, z) and "log" in d.get(x, y, z) or y == 3 and d.get(x, y, z) and "beam" in d.get(x, y, z) and z % 6 != 4:
                d.blocks.pop((x, y, z), None)
        d.set(x, 0, z, "wood" if (x + z) % 5 else "sand")
d.box(17, 1, 27, 17, 2, 27, None)
for y in (1, 2):
    d.blocks.pop((17, y, 27), None)
d.door(17, 1, 27, "west")
for x, y, z, b in ((9, 1, 21, "barrel[facing=up]"), (10, 1, 21, "barrel[facing=up]"), (9, 2, 21, "barrel[facing=east]"), (9, 1, 22, "barrel[facing=east]"), (12, 1, 21, "white_wool"), (13, 1, 21, "white_wool"),
                   (13, 2, 21, "red_wool"), (16, 1, 21, "barrel[facing=west]"), (16, 2, 21, "barrel[facing=west]"), (15, 1, 21, "decorated_pot[cracked=false,facing=south]"), (9, 1, 28, "crafting_table"),
                   (9, 2, 28, candles("white", 2)), (13, 1, 26, "wood_fence"), (13, 2, 26, "light_weighted_pressure_plate[power=0]"), (14, 1, 26, "wood_stairs[facing=east,half=bottom]")):
    d.set(x, y, z, b)
d.loot(9, 1, 25, "treasure", "east")
d.loot(9, 1, 26, "armory", "east")
d.set(9, 1, 24, "gold_block")

# ------------------------------------------------------------------------------------------------ The ghost train

G = (43, 18, 54, 34)
d.walls(43, 5, 18, 54, 12, 34, "wall")
d.walls(43, 5, 18, 54, 5, 34, "foundation")
d.walls(44, 5, 19, 53, 11, 33, "black_concrete")
d.box(44, D, 19, 53, D, 33, "gray_concrete")
d.box(44, 11, 19, 53, 11, 33, "black_concrete")
d.box(43, 12, 18, 54, 12, 34, "flat_roof")
for x1, z1, high in ((45, 20, 5), (50, 29, 7), (50, 19, 3)):          # Crooked turrets on the roof
    d.box(x1, 13, z1, x1 + 2, 12 + high, z1 + 2, "wall")
    d.set(x1 + 1, 12 + high - 1, z1 + 2, "black_stained_glass")
    d.set(x1, 12 + high - 1, z1 + 1, "black_stained_glass")
    d.hip_roof(x1 - 1, z1 - 1, x1 + 3, z1 + 3, 13 + high)
    d.set(x1 + 1, 15 + high, z1 + 1, "roof")
    d.set(x1 + 1, 16 + high, z1 + 1, "trim_wall")
for z in (18, 34):
    d.box(43, 13, z, 54, 13, z, lambda x, y, z: "trim_wall" if x % 2 else "trim")
for x in (45, 48, 51, 54):
    for z, side in ((17, "south"), (35, "north")):
        d.box(x, 5, z, x, 11, z, "accent")
        d.set(x, 12, z, stairs("trim", side))
SKULL = ("   #########   ", "  ###########  ", " ############# ", " ##...###...## ", " #..o..#..o..# ", " ##...###...## ", " ######.###### ", "  #####.#####  ", "  ###########  ", "  #.#.#.#.#.#  ")
d.box(42, 5, 18, 42, 18, 34, "purple_concrete")
picture(SKULL, lambda c, r, b: d.set(42, 8 + r, 33 - c, b), {"#": "bone_block[axis=y]", ".": "black_concrete", "o": "red_concrete"})
for z in range(18, 35):
    d.set(42, 19, z, slab("trim"))
    if z % 4 == 2:
        d.set(41, 18, z, LAMP)
for z in (18, 34):
    d.box(42, 5, z, 42, 18, z, "accent")
d.clear(42, 5, 24, 44, 7, 28)                                        # Through its teeth
for x in (43, 44):
    d.box(x, 5, 24, x, 7, 24, "black_concrete")
    d.box(x, 5, 28, x, 7, 28, "black_concrete")
for z in (24, 26, 28):
    d.set(42, 7, z, "calcite_slab[type=top]")
    d.set(42, 5, z, "calcite_slab[type=bottom]") if z != 26 else None
d.box(44, 5, 23, 53, 10, 23, "black_concrete")
d.box(44, 5, 28, 49, 10, 28, "black_concrete")
LINE = [(x, 26) for x in range(41, 52)] + [(52, z) for z in range(26, 31)] + [(x, 31) for x in range(52, 40, -1)]
for i, (x, z) in enumerate(LINE):
    a, b = LINE[max(0, i - 1)], LINE[min(len(LINE) - 1, i + 1)]
    names = {NAMES[(n[0] - x, n[1] - z)] for n in (a, b) if n != (x, z)}
    shape = "east_west" if names <= {"east", "west"} else "north_south" if names <= {"north", "south"} else ("north_" if "north" in names else "south_") + ("east" if "east" in names else "west")
    if d.get(x, 5, z) not in (None,):
        d.clear(x, 5, z, x, 7, z)
    d.set(x, 5, z, f"rail[shape={shape}]")
for x in (42, 43, 44):                                               # The way out
    d.clear(x, 5, 30, x, 7, 32)
d.box(42, 8, 29, 42, 8, 33, "accent")
GLOW = {"g": "lime_concrete", "p": "purple_concrete", "m": "magenta_concrete", "o": "orange_concrete", "w": "bone_block[axis=y]", "r": RED}
picture(("p  p   p  ", " m   p   m", " gg  p  gg", "gggg   ggg", "g gg m g g", "gggg  gggg"), lambda c, r, b: d.set(44 + c, 5 + r, 23, b), GLOW)   # Slime, and a sky full of witchfire
picture(("p m p m p ", "  p   p   ", " oo    oo ", " or    ro ", "    w     ", "w ww ww w "), lambda c, r, b: d.set(44 + c, 5 + r, 33, b), GLOW)    # Something with a grin
picture(("   p    p", " rr  rr  ", "  rrrr  p", "p        ", " wwwwwwww", " w w w w "), lambda c, r, b: d.set(53, 5 + r, 24 + c, b), GLOW)
# What waits in the dark: a graveyard, a spider, a feast, the hanging room
for x, z, b in ((46, 24, "mossy_stone_brick_wall"), (48, 24, "mossy_cobblestone_wall"), (50, 24, "stone_brick_wall")):
    d.set(x, 5, z, b)
    d.set(x, D, z, "podzol")
    d.set(x + 1, D, z, "podzol")
d.set(47, 5, 24, "skeleton_skull[rotation=8]")
d.set(49, 5, 24, "dead_bush")
d.set(49, D, 24, "podzol")
d.set(51, 5, 24, "zombie_head[rotation=9]")
d.set(47, 9, 26, "brown_wool")                                       # The spider hangs over the line
d.set(48, 9, 26, "brown_wool")
d.box(48, 10, 26, 48, 10, 26, "iron_chain[axis=y]")
d.set(46, 9, 26, "red_concrete_slab[type=top]")
for x, z in ((47, 25), (48, 25), (47, 27), (48, 27)):
    d.set(x, 9, z, "brown_wool_slab[type=bottom]" if x == 47 else "brown_wool_slab[type=top]")
for x, y, z in ((45, 10, 25), (49, 10, 27), (46, 10, 27), (53, 9, 24), (52, 10, 25), (45, 8, 27), (50, 9, 32), (46, 10, 32)):
    d.set(x, y, z, "cobweb") if d.get(x, y, z) is None else None
d.box(50, 5, 28, 50, 6, 28, "wood")                                  # A coffin that stands open
d.set(50, 7, 28, "wood_slab[type=bottom]")
d.set(51, 5, 28, "bone_block[axis=y]")
d.set(51, 6, 28, "skeleton_skull[rotation=12]")
for x in (46, 47, 48):                                               # The feast
    d.set(x, 5, 29, "wood_slab[type=top]")
d.set(46, 6, 29, "skeleton_skull[rotation=0]")
d.set(47, 6, 29, candles("red", 3))
d.set(48, 6, 29, "cake[bites=6]")
for x, h in ((45, 8), (48, 7), (50, 8)):                             # Those who asked for their money back
    d.box(x, h + 1, 32, x, 10, 32, "iron_chain[axis=y]")
    d.set(x, h, 32, "gray_wool" if x != 48 else "brown_wool")
d.box(44, 9, 30, 44, 10, 32, "black_concrete")
d.set(53, 5, 32, "wither_skeleton_skull[rotation=6]")
d.set(53, 5, 24, "carved_pumpkin[facing=west]")
# The menders' room at the back, and the stair to their workshop under the boards
d.box(44, D, 19, 53, D, 22, "wood")
d.clear(54, 5, 21, 54, 6, 21)
d.clear(53, 5, 21, 53, 6, 21)
d.door(54, 5, 21, "west")
d.box(44, 5, 19, 44, 6, 19, "bookshelf")
d.set(45, 5, 19, "crafting_table")
d.set(46, 5, 19, "loom[facing=south]")
d.set(47, 5, 19, "wood_fence")
d.set(47, 6, 19, "zombie_head[rotation=0]")
d.set(48, 5, 19, "wood_fence")
d.set(48, 6, 19, "creeper_head[rotation=15]")
d.set(49, 5, 19, "wood_fence")
d.set(49, 6, 19, "skeleton_skull[rotation=1]")
d.set(47, 10, 21, LAMP)
d.loot(53, 5, 19, "tools", "west")
d.flight(50, 1, 22, "west", 4, width=1, material="wood", under=None)
for x in range(47, 51):
    d.set(x, 5, 21, "wood_fence")
d.set(51, 5, 22, "wood_fence")

# ------------------------------------------------------------------------------------------------ The coaster's station, and a train taken off the line

d.box(53, 5, 36, 55, 5, 45, "wood")
d.box(52, 5, 36, 52, 5, 45, "wood_stairs[facing=east,half=bottom]")
d.box(58, 5, 36, 58, 5, 45, "wood")
d.box(55, 5, 36, 55, 5, 45, slab(YELLOW, top=True))
for z in (36, 40, 45):
    d.box(53, 6, z, 53, 9, z, "wood_beam[axis=y]")
    d.box(58, 6, z, 58, 9, z, "wood_beam[axis=y]")
    d.box(53, 10, z, 58, 10, z, "wood_beam[axis=x]")
for z in range(35, 47):                                              # Its roof: a shallow arch in stripes
    c = "red" if z % 4 < 2 else "white"
    for x, y, half in ((52, 10, "top"), (53, 11, "bottom"), (54, 11, "top"), (55, 12, "bottom"), (56, 12, "bottom"), (57, 11, "top"), (58, 11, "bottom"), (59, 10, "top")):
        d.set(x, y, z, f"{c}_concrete_slab[type={half}]")
d.clear(52, 10, 46, 52, 10, 46)
for y in range(D + 2, 10):                                           # Clear headroom for a rider in the station
    for z in range(36, 46):
        for x in (54, 55, 57):
            if y > 6 and d.get(x, y, z) and "fence" in d.get(x, y, z):
                d.blocks.pop((x, y, z), None)
for z in (38, 42, 44):
    d.set(53, 6, z, "wood_fence")
d.set(54, 6, 45, "wood")                                             # The brakeman's levers
d.set(54, 7, 45, "lever[face=floor,facing=south,powered=false]")
d.set(53, 6, 45, "wood_beam[axis=y]")
d.loot(54, 6, 36, "tools", "south")
for i, z in enumerate((37, 40, 43)):                                 # Three cars, waiting for new wheels
    c = ("yellow", "red", "red")[i]
    for x, side in ((49, "west"), (50, "east")):
        d.set(x, 5, z + 1, f"{c}_concrete")
        d.set(x, 5, z, f"{c}_concrete" if i else f"{c}_concrete_stairs[facing=south,half=bottom]")
        d.set(x, 6, z + 1, "black_wool_stairs[facing=south,half=bottom]")
        if i:
            d.set(x, 6, z, "light_gray_concrete_slab[type=bottom]")
d.box(49, D, 36, 50, D, 45, "trim")

# ------------------------------------------------------------------------------------------------ Shooting gallery

d.walls(43, 5, 36, 47, 9, 43, "wood")
for y in range(6, 9):
    for z in range(37, 43):
        d.blocks.pop((43, y, z), None)
d.box(43, 5, 37, 43, 5, 42, "red_concrete")
d.box(43, 6, 37, 43, 6, 42, "wood_slab[type=bottom]")
d.box(44, D, 37, 46, D, 42, "wood")
d.box(47, 5, 37, 47, 9, 42, lambda x, y, z: "light_blue_concrete" if y > 6 else "green_concrete")
for z, y in ((37, 7), (39, 8), (41, 7), (42, 8), (38, 6), (40, 6)):
    d.set(47 if y > 6 else 46, y if y > 6 else 5, z, "target")
for z in (38, 40):
    d.set(46, 6, z, "yellow_concrete_slab[type=bottom]")             # Tin ducks
    d.set(46, 7, z, "orange_carpet")
d.set(46, 5, 41, "moss_block")
d.set(46, 5, 39, "moss_block")
for z in range(36, 44):
    c = "red" if z % 2 else "white"
    d.set(42, 8, z, f"{c}_wool_slab[type=top]")
    d.set(43, 9, z, f"{c}_wool")
    for x, y in ((44, 10), (45, 10), (46, 10), (47, 10)):
        d.set(x, y, z, f"{c}_wool_slab[type=bottom]")
d.clear(44, 5, 43, 45, 6, 43)
d.set(44, 5, 37, "pink_wool")                                        # Prizes
d.set(44, 6, 37, "pink_wool_slab[type=bottom]")
d.loot(46, 5, 42, "armory", "west")

# ------------------------------------------------------------------------------------------------ A fortune teller's tent

TENT = (49.5, 12.5)
for x, z in disc(TENT, 3.7):
    far = math.hypot(x - TENT[0], z - TENT[1])
    turn = int(((math.degrees(math.atan2(z - TENT[1], x - TENT[0])) + 11.25) % 360) // 22.5)
    c = "purple" if turn % 2 else "yellow"
    d.set(x, D, z, "purple_wool" if far < 2.6 else "wood")
    if far > 2.7:
        d.box(x, 5, z, x, 8, z, c + "_wool")
    d.set(x, 9 + round((3.7 - far) * 1.5), z, c + "_wool")
    d.set(x, 8 + round((3.7 - far) * 1.5), z, c + "_wool") if far > 0.8 else None
for x, z in disc(TENT, 4.6, 3.7):
    turn = int(((math.degrees(math.atan2(z - TENT[1], x - TENT[0])) + 11.25) % 360) // 22.5)
    d.set(x, 8, z, ("yellow" if turn % 2 else "purple") + "_wool_slab[type=top]") if d.get(x, 8, z) is None else None
d.box(49, 14, 12, 49, 16, 12, "wood_fence")
d.set(49, 17, 12, "orange_wool")
d.clear(46, 5, 12, 47, 6, 13)
for z in (12, 13):
    d.set(46, 7, z, "purple_wool_slab[type=top]")
d.box(49, 5, 12, 50, 5, 13, "dark_oak_slab[type=top]")
d.box(49, 6, 12, 50, 6, 13, "magenta_carpet")
d.set(50, 6, 12, "light_blue_stained_glass")                         # What it showed, nobody liked
d.set(49, 6, 13, "skeleton_skull[rotation=4]")
d.set(50, 6, 13, candles("purple", 3))
seat(51, 5, 12, "west", "purple_wool")
seat(48, 5, 13, "east", "wood")
d.loot(50, 5, 10, "books", "south")

# ------------------------------------------------------------------------------------------------ The flying chairs

SWING = (13.5, 13.5)
for x, z in disc(SWING, 4.8):
    d.set(x, D, z, "paving_2" if math.hypot(x - 13.5, z - 13.5) > 3.9 else "wood")
d.box(13, 5, 13, 14, 12, 14, lambda x, y, z: (WHITE, RED, YELLOW)[(y + x + z) % 3])
for x, z in disc(SWING, 1.6):
    d.set(x, 5, z, RED) if d.get(x, 5, z) is None else None
for x, z in disc(SWING, 3.7):
    far = math.hypot(x - 13.5, z - 13.5)
    turn = int((math.degrees(math.atan2(z - 13.5, x - 13.5)) % 360) // 30)
    d.set(x, 12, z, "light_blue_wool" if turn % 2 else "white_wool")
    if far > 2.8:
        d.set(x, 11, z, YELLOW if turn % 2 else RED)
    if far < 2.2:
        d.set(x, 13, z, "light_blue_wool" if turn % 2 else "white_wool")
d.box(13, 14, 13, 14, 14, 14, YELLOW)
d.set(13, 15, 13, "yellow_concrete_slab[type=bottom]")
for i in range(12):
    a = math.radians(i * 30 + 15)
    x, z = round(13.5 + 3.4 * math.cos(a)), round(13.5 + 3.4 * math.sin(a))
    if i == 4:                                                       # One chain has let go
        d.box(x, 9, z, x, 10, z, "iron_chain[axis=y]")
        d.set(x, 5, z + 1, "spruce_stairs[facing=west,half=top]")
        continue
    d.box(x, 8, z, x, 10, z, "iron_chain[axis=y]")
    d.set(x, 7, z, ("red", "yellow", "light_blue")[i % 3] + "_concrete_slab[type=bottom]")
for i in range(0, 360, 15):                                          # Rope round the ride
    x, z = round(13.5 + 5 * math.cos(math.radians(i))), round(13.5 + 5 * math.sin(math.radians(i)))
    if d.get(x, 5, z) is None and i not in (30, 45, 60):
        d.set(x, 5, z, "wood_fence")

# ------------------------------------------------------------------------------------------------ Barrows, benches, balloons

def barrow(x, z, colour, goods):
    """A stall two by three under a striped awning, counter to the south."""
    d.box(x, 5, z, x + 2, 5, z, f"{colour}_concrete")
    d.box(x, 5, z - 1, x, 5, z - 1, f"{colour}_concrete")
    for a in (x, x + 2):
        d.box(a, 6, z, a, 7, z, "wood_fence")
        d.box(a, 6, z - 1, a, 7, z - 1, "wood_fence")
    d.set(x + 2, 5, z - 1, "barrel[facing=up]")
    for a in range(x - 1, x + 4):
        c = colour if (a - x) % 2 else "white"
        d.set(a, 8, z, f"{c}_wool")
        d.set(a, 8, z - 1, f"{c}_wool")
        d.set(a, 8, z + 1, f"{c}_wool_stairs[facing=north,half=bottom]")
        d.set(a, 8, z - 2, f"{c}_wool_stairs[facing=south,half=bottom]")
    d.set(x + 1, 6, z, goods)


barrow(23, 21, "pink", "cake[bites=2]")                              # Candyfloss
d.box(23, 9, 21, 25, 9, 21, "pink_wool")
d.box(24, 10, 21, 24, 10, 21, "pink_wool")
barrow(38, 21, "lime", "light_weighted_pressure_plate[power=0]")     # Ices
d.set(39, 9, 21, "orange_terracotta")
d.set(39, 10, 21, "pink_wool")
d.set(39, 11, 21, "white_wool_slab[type=bottom]")
d.loot(24, 5, 20, "shop", "north")
for x, z, tops in ((25, 47, ((0, 10, 0, "red"), (1, 9, 0, "yellow"), (0, 9, 1, "light_blue"), (-1, 8, 0, "lime"), (0, 8, -1, "orange"))), ):
    d.box(x, 5, z, x, 8, z, "wood_fence")                            # Balloons
    d.set(x, 9, z, "magenta_wool")
    for dx, y, dz, c in tops:
        d.set(x + dx, y, z + dz, f"{c}_wool")
for x, z in ((23, 7), (31, 7), (40, 7), (24, 45), (39, 45), (41, 36), (22, 34)):
    if d.get(x, 5, z) is None and d.get(x, 9, z) is None:
        lamp_post(x, z)
for x, side in ((26, "north"), (36, "north"), (44, "north")):        # Benches, looking out to sea
    seat(x, 5, 6, side)
    seat(x + 1, 5, 6, side)
for x in (29, 34):                                                   # Penny telescopes
    d.set(x, 5, 5, "trim_wall")
    d.set(x, 6, 5, "waxed_lightning_rod[facing=north]")
for x, z in ((22, 46), (41, 46), (21, 20), (53, 47)):
    if d.get(x, 5, z) is None:
        d.set(x, 5, z, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ Under the boards

for x in range(44, 56):                                              # The menders' workshop
    for z in range(20, 33):
        edge = x in (44, 55) or z in (20, 32)
        if not edge:
            for y in (1, 2, 3):
                here = d.get(x, y, z)
                if here and "log" in here:
                    d.blocks.pop((x, y, z), None)
            d.set(x, 0, z, "wood")
        else:
            d.box(x, 1, z, x, 3, z, lambda x, y, z: "wood" if (x * 3 + z * 5) % 7 else "wood_log[axis=y]")
d.clear(44, 1, 27, 44, 2, 28)
d.clear(47, 3, 21, 47, 3, 21)
for z, c in ((25, "white"), (28, "black")):                          # Horses waiting for paint
    d.set(47, 1, z, "wood_fence")
    d.set(47, 2, z, f"{c}_concrete")
    d.set(48, 2, z, f"{c}_concrete_stairs[facing=west,half=top]")
    d.set(48, 3, z, f"{c}_concrete_slab[type=bottom]")
    d.set(46, 2, z, f"{c}_concrete_stairs[facing=east,half=top]")
    d.set(46, 3, z, ("red" if c == "white" else "yellow") + "_carpet")
for x, y, z, b in ((54, 1, 24, "crafting_table"), (54, 1, 25, "wood_slab[type=top]"), (54, 1, 26, "smithing_table"), (54, 2, 25, candles("orange", 2)), (54, 1, 27, "red_shulker_box[facing=up]"),
                   (54, 1, 30, "yellow_concrete"), (54, 1, 31, "red_concrete"), (54, 2, 31, "light_blue_concrete"), (53, 1, 31, "white_concrete"), (50, 1, 31, "wood_fence"), (50, 2, 31, "carved_pumpkin[facing=north]"),
                   (51, 1, 31, "wood_fence"), (51, 2, 31, "wither_skeleton_skull[rotation=8]"), (52, 1, 31, "wood_fence"), (52, 2, 31, "creeper_head[rotation=8]"), (45, 1, 31, "barrel[facing=up]"),
                   (45, 2, 31, "potted_dead_bush"), (54, 1, 21, "chipped_anvil[facing=east]"), (53, 1, 21, "cauldron")):
    d.set(x, y, z, b)
d.loot(54, 1, 23, "tools", "west")


def boat(x, z, axis, wood, oar=True):
    """A rowing boat pulled up on the sand, five long and three wide."""
    def at(along, across, y, block):
        d.set(x + (along if axis == "x" else across), y, z + (across if axis == "x" else along), block)
    low, high = ("west", "east") if axis == "x" else ("north", "south")
    left, right = ("north", "south") if axis == "x" else ("west", "east")
    for a in range(5):
        if 0 < a < 4:
            at(a, 0, 1, f"{wood}_stairs[facing={left},half=top]")
            at(a, 2, 1, f"{wood}_stairs[facing={right},half=top]")
            at(a, 1, 1, f"{wood}_slab[type={'top' if a == 2 else 'bottom'}]")
    at(0, 1, 1, f"{wood}_stairs[facing={low},half=top]")
    at(4, 1, 1, f"{wood}_stairs[facing={high},half=top]")


boat(24, 44, "x", "spruce")
boat(31, 49, "x", "mangrove")
boat(36, 8, "z", "warped")
boat(1, 22, "z", "cherry")
# Somebody lived down here afterwards: a ring of driftwood logs, a pot, two beds and a wall of deck chairs
d.box(26, 0, 28, 34, 0, 34, "sand")
d.set(30, 1, 31, "campfire[facing=north,lit=false]")
for x, z, b in ((28, 31, "wood_log[axis=z]"), (28, 32, "wood_log[axis=z]"), (30, 33, "wood_log[axis=x]"), (31, 33, "wood_log[axis=x]"), (33, 28, "barrel[facing=west]"), (26, 34, "crafting_table")):
    d.set(x, 1, z, b)
d.bed(33, 1, 30, "east", "light_blue")
d.bed(33, 1, 32, "east", "yellow")
d.loot(33, 1, 31, "home", "west")
d.box(35, 1, 29, 35, 2, 33, lambda x, y, z: ("red" if z % 2 else "white") + "_wool")
for x, z, b in ((21, 13, "tube_coral_block"), (22, 14, "dead_brain_coral_block"), (40, 40, "dead_horn_coral_block"), (12, 47, "dead_bubble_coral_block")):
    d.set(x, 1, z, b)
# Things that fell between the boards
for x, z, b in ((29, 40, "light_weighted_pressure_plate[power=0]"), (34, 40, "light_weighted_pressure_plate[power=0]"), (20, 42, "skeleton_skull[rotation=3]")):
    d.set(x, 1, z, b) if d.get(x, 0, z) != "water" else None
d.set(31, 1, 21, "light_weighted_pressure_plate[power=0]") if d.get(31, 0, 21) != "water" else None

# ------------------------------------------------------------------------------------------------ The last days

d.bed(40, 17, 51, "south", "red")                                    # A lookout slept in the east tower
d.set(41, 17, 51, "wood_fence")
d.set(41, 18, 51, candles("white", 1))
d.loot(41, 17, 52, "medical", "north")
d.bed(16, 5, 25, "west", "white")                                    # and more on the floor of the theatre
d.set(15, 5, 26, "brown_carpet")
for z in (18, 20):                                                   # Someone moored the wheel
    d.set(36, 5, z, "wood_beam[axis=y]") if d.get(36, 5, z) is None else None

d.save()
