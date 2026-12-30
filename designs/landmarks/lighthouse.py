"""A great lighthouse in the ancient manner: a square tower that leans inwards, an eight-sided one on top of that, a round
one on top of that, and the lamp.

  Square  a ramp for donkeys climbs round a shaft in the middle, two storeys in every turn. Round the ramp lie the rooms:
          stable, fuel and lifeboat stores at the bottom, the keepers' home, workshops, bunks, charts
  Eight   the shaft stands open in a cage of iron, with the stair winding round it and the fuel basket hanging in it
  Round   a narrow stair, and then the lamp: a lens as large as a room, which can still be lit
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, log, opposite, slab, stairs

d = Design("lighthouse", "Great lighthouse")

CX, CZ = 13.5, 12.5
WHITE, PALE, GOLD, BRASS = "polished_calcite", "calcite", "bamboo_mosaic", "waxed_cut_copper"
LAMP, BARS = "redstone_lamp", "iron_bars"
TOP_1, TOP_2, TOP_3 = 36, 62, 78                                   # The three terraces


# ------------------------------------------------------------------------------------------------ Tools

def at(x, z):
    """Distance from the middle, and the angle clockwise from south as seen from above: west is 90."""
    return math.hypot(x - CX, z - CZ), math.degrees(math.atan2(CX - x, z - CZ)) % 360


def octagon(x, z):
    dx, dz = abs(x - CX), abs(z - CZ)
    return max(dx, dz, (dx + dz) * 0.7071)


def disc(measure, r1, r2, y1, y2, block):
    """Every block whose distance from the middle, by this measure, lies between r1 and r2."""
    for x in range(0, 28):
        for z in range(0, 28):
            if r1 < measure(x, z) <= r2:
                for y in range(y1, y2 + 1):
                    if block is None:
                        d.blocks.pop((x, y, z), None)
                    else:
                        d.set(x, y, z, block(x, y, z) if callable(block) else block)


def radius(x, z):
    return at(x, z)[0]


def square(x, z):
    return max(abs(x - CX), abs(z - CZ))


def outwards(x, z):
    dx, dz = x - CX, z - CZ
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


def corbel(x, y, z):
    return stairs("trim", opposite(outwards(x, z)), top=True) if d.get(x, y, z) is None else None


def candles(x, y, z, colour="", n=None):
    d.set(x, y, z, f"{colour + '_' if colour else ''}candle[candles={n or 1 + (x * 7 + z * 11 + y) % 4},lit=false]")


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def lectern(x, y, z, facing):
    d.set(x, y, z, f"lectern[facing={facing},has_book=true]")


def winding(measure, r1, r2, a1, y1, y2, turn, material="trim"):
    """A stair of half steps round the middle: from layer y1 at angle a1 up to layer y2, so many degrees per layer."""
    steps = (y2 - y1) * 2
    placed = {}
    for x in range(0, 28):
        for z in range(0, 28):
            r, angle = at(x, z)
            if not r1 < r or measure(x, z) > r2:
                continue
            for lap in range(0, 5):
                n = int((angle + 360 * lap - a1) / turn * 2) + 1
                if angle + 360 * lap >= a1 and 1 <= n <= steps:
                    placed[x, y1 + (n + 1) // 2, z] = n
    for (x, y, z), n in placed.items():
        for up in range(1, 4):
            if (x, y + up, z) not in placed:
                d.blocks.pop((x, y + up, z), None)
    for (x, y, z), n in placed.items():
        d.set(x, y, z, slab(material, top=n % 2 == 0))
    return (a1 + turn * (y2 - y1)) % 360


# ------------------------------------------------------------------------------------------------ The rock and the yard

d.box(0, 0, 0, 27, 0, 27, lambda x, y, z: "cobbles" if (x * 7 + z * 5 + x * z) % 9 else "paving_2")
d.box(11, 0, 24, 16, 0, 27, "paving")
d.box(10, 0, 26, 17, 0, 27, "paving")

# ------------------------------------------------------------------------------------------------ The square tower

def half(y):
    """Half the width of the square tower: it steps in twice as it goes up."""
    return 10.5 if y < 18 else 9.5 if y < 30 else 8.5


d.box(3, 0, 2, 24, 0, 23, "foundation")
for y in range(1, TOP_1 + 1):
    h = half(y)
    a, b, c, e = int(CX - h), int(CZ - h), int(CX + h), int(CZ + h)
    d.walls(a, y, b, c, y, e, "foundation" if y < 3 else "wall")
    for x in (a, c):                                               # Quoins, long and short
        for z in (b, e):
            for n in range(1 + (y % 4 < 2)):
                d.set(x + (n if x == a else -n), y, z, "accent" if y > 2 else "foundation")
                d.set(x, y, z + (n if z == b else -n), "accent" if y > 2 else "foundation")
for level in range(0, TOP_1 + 1, 6):
    h = half(level) - 1
    d.box(int(CX - h), level, int(CZ - h), int(CX + h), level, int(CZ + h), "floor" if level else "paving")
for y, h in ((18, 10.5), (30, 9.5)):                               # A sloping course where the wall steps in
    disc(square, h - 1, h, y, y, lambda x, y, z: stairs("trim", opposite(outwards(x, z))))

# The shaft, the ramp round it, and the wall between the ramp and the rooms
d.box(8, 1, 7, 19, TOP_1 - 1, 18, None)
for y in range(1, TOP_1):
    d.walls(8, y, 7, 19, y, 18, WHITE if y % 6 == 0 or y % 6 == 5 else PALE)
    d.box(9, y, 8, 18, y, 17, None)
    d.clear(9, y, 8, 18, y, 17)
    d.walls(11, y, 10, 16, y, 15, "trim")
d.clear(9, TOP_1, 8, 18, TOP_1, 17)
d.box(9, TOP_1, 8, 18, TOP_1, 17, "floor")
d.clear(12, TOP_1, 11, 15, TOP_1, 14)
d.box(12, 0, 11, 15, 0, 14, "polished_andesite")
# Clockwise from the south-west corner: three layers up on every side, a level landing in every corner
SIDE = [[(x, z) for z in range(15, 9, -1) for x in (9, 10)], [(x, z) for x in range(11, 17) for z in (8, 9)],
        [(x, z) for z in range(10, 16) for x in (17, 18)], [(x, z) for x in range(16, 10, -1) for z in (16, 17)]]
CORNER = [(9, 8), (17, 8), (17, 16), (9, 16)]                      # Where each side ends
for n in range(TOP_1 // 3):
    base = n * 3
    for i, (x, z) in enumerate(SIDE[n % 4]):
        step = i // 2
        y = base + 1 + step // 2
        d.set(x, y, z, slab("trim", top=step % 2 == 1))
        for up in range(1, 4):
            if y + up >= TOP_1:
                d.clear(x, y + up, z, x, y + up, z)
    x, z = CORNER[n % 4]
    if base + 3 < TOP_1:
        d.box(x, base + 3, z, x + 1, base + 3, z + 1, "trim")
for level in range(0, TOP_1, 6):
    if level % 12 == 0:
        d.clear(8, level + 1, 16, 8, level + 3, 17), d.clear(9, level + 1, 18, 10, level + 3, 18)
        d.box(8, level, 16, 8, level, 17, "trim"), d.box(9, level, 18, 10, level, 18, "trim")
    else:
        d.clear(19, level + 1, 8, 19, level + 3, 9), d.clear(17, level + 1, 7, 18, level + 3, 7)
        d.box(19, level, 8, 19, level, 9, "trim"), d.box(17, level, 7, 18, level, 7, "trim")
# Hatches from the ramp into the shaft; the lowest is a doorway
d.clear(13, 1, 15, 14, 3, 15)
for n in range(1, 12):
    y = n * 3 + 2
    for x, z in (((11, 12), (11, 13)), ((13, 10), (14, 10)), ((16, 12), (16, 13)), ((13, 15), (14, 15)))[n % 4]:
        d.box(x, y + 1, z, x, y + 2, z, BARS)

# Windows, small below and larger above, the same on all four sides
def on_side(side, along, y, out):
    """A place on the outer wall at this height: `along` from the middle, `out` 0 is the wall itself."""
    dx, dz = SIDES[side]
    h = half(y) + out
    return (int(CX + dx * h) if dx else int(CX + along), y, int(CZ + dz * h) if dz else int(CZ + along))


for side, (dx, dz) in SIDES.items():
    low, high = ("north", "south") if dx else ("west", "east")
    for level in range(0, 30, 6):
        for along in (-6.5, -2.5, 2.5, 6.5) if level < 18 else (-5.5, 0, 5.5):
            if side == "south" and level < 12 and abs(along) < 3:
                continue
            wide = (along - 0.5, along + 0.5) if along else (-0.5, 0.5)
            for i, a in enumerate(wide):
                bottom = level + (3 if level == 0 else 2)
                for y in range(bottom, level + 5):
                    d.set(*on_side(side, a, y, 0), "glass_pane")
                d.set(*on_side(side, a, level + 4, 0), stairs("trim", low if i == 0 else high, top=True))
                d.set(*on_side(side, a, level + 5, 0), "trim")
                d.set(*on_side(side, a, bottom - 1, 1), slab("trim", top=True))
    for a in (-5.5, -4.5, -1.5, -0.5, 0.5, 1.5, 4.5, 5.5):         # The loggia under the terrace: open arches
        for y in range(31, 35):
            x, _, z = on_side(side, a, y, 0)
            d.blocks.pop((x, y, z), None)
        d.set(*on_side(side, a, 31, 0), "trim_wall")
        d.set(*on_side(side, a, 34, 0), stairs("trim", low if a in (-5.5, -1.5, 0.5, 4.5) else high, top=True))
    for along in (-10.5, -9.5, -8.5, -4.5, 0, 4.5, 8.5, 9.5, 10.5): # Tall flat piers up to the first step, joined by a course
        for a in ((along,) if along else (-0.5, 0.5)):
            for y in range(1, 17):
                d.set(*on_side(side, a, y, 1), "accent" if y > 2 else "foundation")
    for a in range(-10, 11):
        for along in (a - 0.5, a + 0.5):
            d.set(*on_side(side, along, 17, 1), "trim")
            x, y, z = on_side(side, along, 16, 1)
            if d.get(x, y, z) is None:
                d.set(x, y, z, stairs("trim", opposite(side), top=True))
            d.set(*on_side(side, along, 18, 2), stairs("trim", opposite(side)))
# The first terrace
disc(square, 8.5, 9.5, TOP_1 - 1, TOP_1 - 1, corbel)
disc(square, 9.5, 10.5, TOP_1, TOP_1, corbel)
disc(square, 7.5, 9.5, TOP_1, TOP_1, "trim")
disc(square, 5.5, 9.5, TOP_1, TOP_1, lambda x, y, z: "paving" if square(x, z) < 9 else "trim")
disc(square, 9.5, 10.5, TOP_1 + 1, TOP_1 + 1, lambda x, y, z: "trim" if (x + z) % 5 == 0 else "trim_wall")
for sx in (-1, 1):                                                 # Four sea-beasts, blowing their shells to the four winds
    for sz in (-1, 1):
        x, z = int(CX + 9.5 * sx), int(CZ + 9.5 * sz)
        d.box(x - (sx > 0), TOP_1 + 1, z - (sz > 0), x + (sx < 0), TOP_1 + 2, z + (sz < 0), "accent")
        d.box(x, TOP_1 + 3, z, x, TOP_1 + 4, z, "trim")
        d.set(x - sx, TOP_1 + 3, z, stairs("trim", "east" if sx > 0 else "west")), d.set(x, TOP_1 + 3, z - sz, stairs("trim", "south" if sz > 0 else "north"))
        d.set(x, TOP_1 + 5, z, "trim_wall"), d.set(x, TOP_1 + 6, z, BRASS)
        d.set(x + sx, TOP_1 + 6, z, stairs("waxed_cut_copper", "west" if sx > 0 else "east", top=True)), d.set(x, TOP_1 + 6, z + sz, stairs("waxed_cut_copper", "north" if sz > 0 else "south", top=True))

# ------------------------------------------------------------------------------------------------ The eight-sided tower

disc(octagon, -1, 5, TOP_1 + 1, TOP_2 - 1, None)
def skin(x, y, z):
    dx, dz = sorted((abs(x - CX), abs(z - CZ)))
    up = y - TOP_1
    if (dx, dz) == (2.5, 5.5):
        return "accent"
    if up in (1, 2):
        return "foundation"
    if up in (13, 25):
        return "trim"
    middle = dx < 1 or dx > 3
    return "glass_pane" if middle and up % 13 in (5, 6, 7, 8) else "trim" if middle and up % 13 in (4, 9) else "wall"


disc(octagon, 5, 6, TOP_1 + 1, TOP_2, skin)
disc(lambda x, z: octagon(x, z) if max(abs(x - CX), abs(z - CZ)) > 5 else 9, 0, 6, TOP_1 + 1, TOP_2, skin)
disc(octagon, 6, 7, TOP_1 + 13, TOP_1 + 13, lambda x, y, z: slab("trim"))
disc(octagon, -1, 6, TOP_2, TOP_2, "floor")
disc(octagon, 6, 7, TOP_2 - 1, TOP_2 - 1, corbel)
disc(octagon, 6, 8, TOP_2, TOP_2, "trim")
disc(octagon, 5, 7, TOP_2, TOP_2, lambda x, y, z: "paving")
disc(octagon, 7, 8, TOP_2 + 1, TOP_2 + 1, "trim_wall")
disc(radius, 1.9, 2.95, TOP_1 + 1, TOP_2 - 1, BARS)
disc(radius, -1, 1.9, TOP_2, TOP_2, "waxed_copper_grate")
disc(radius, -1, 2.95, TOP_1, TOP_1, None), disc(square, 1.6, 2.6, TOP_1, TOP_1, "trim")
end_2 = winding(octagon, 2.95, 5, 90, TOP_1, TOP_2, 360 / 12.5)
d.clear(9, TOP_1 + 1, 16, 10, TOP_1 + 3, 17), d.clear(8, TOP_1 + 1, 16, 8, TOP_1 + 3, 17), d.clear(9, TOP_1 + 1, 18, 10, TOP_1 + 3, 18)
d.clear(17, TOP_1, 16, 18, TOP_1, 17)
for x, z in ((19, 16), (19, 17), (19, 18), (18, 18), (17, 18), (16, 18)):
    d.set(x, TOP_1 + 1, z, "trim_wall") if d.get(x, TOP_1 + 1, z) is None else None
for x in range(11, 17):                                            # A rail along the last of the ramp
    if d.get(x, TOP_1, 15) and d.get(x, TOP_1, 16) is None:
        d.set(x, TOP_1 + 1, 15, "wood_fence")

# ------------------------------------------------------------------------------------------------ The round tower

def round_skin(x, y, z):
    up, angle = y - TOP_2, at(x, z)[1]
    if up == 1:
        return "foundation"
    if up in (8, 16):
        return "trim"
    return "glass_pane" if min(angle % 90, 90 - angle % 90) < 12 and up % 8 in (4, 5, 6) else "wall"


disc(radius, -1, 3.4, TOP_2 + 1, TOP_3 - 1, None)
disc(radius, 3.4, 4.4, TOP_2 + 1, TOP_3, round_skin)
disc(radius, 4.4, 5.3, TOP_2 + 8, TOP_2 + 8, slab("trim"))
disc(radius, 4.4, 5.5, TOP_3 - 2, TOP_3 - 2, corbel), disc(radius, 5.5, 6.6, TOP_3 - 1, TOP_3 - 1, corbel), disc(radius, 3.4, 5.5, TOP_3 - 1, TOP_3 - 1, "trim")
disc(radius, -1, 6.7, TOP_3, TOP_3, "trim")
disc(radius, 6.7, 7.6, TOP_3, TOP_3, corbel)
disc(radius, 6.7, 7.6, TOP_3 + 1, TOP_3 + 1, "trim_wall")
disc(radius, -1, 1, TOP_2 + 1, TOP_3 - 1, "trim")
end_3 = winding(radius, 1, 3.4, 200, TOP_2, TOP_3, 360 / 7.5)
d.clear(13, TOP_2 + 1, 16, 14, TOP_2 + 2, 16), d.clear(9, TOP_2 + 1, 10, 10, TOP_2 + 3, 10)

# ------------------------------------------------------------------------------------------------ The lamp

HIGH = TOP_3
disc(radius, 4.4, 5.4, HIGH + 1, HIGH + 10, lambda x, y, z: BRASS if min(at(x, z)[1] % 45, 45 - at(x, z)[1] % 45) > 18 or y in (HIGH + 1, HIGH + 10) else "glass")
disc(radius, 5.4, 6.5, HIGH + 10, HIGH + 10, lambda x, y, z: stairs("trim", opposite(outwards(x, z)), top=True))
for y in range(11, 18):                                            # The cap
    r = 6.1 * math.sqrt(max(0.02, 1 - ((y - 11) / 7.2) ** 2))
    disc(radius, max(-1, r - 1.9), r, HIGH + y, HIGH + y, lambda x, y, z: "trim" if min(at(x, z)[1] % 45, 45 - at(x, z)[1] % 45) > 18 and radius(x, z) > 2 else "roof")
d.clear(13, HIGH + 1, 17, 14, HIGH + 3, 17)
d.box(13, HIGH + 1, 12, 14, HIGH + 3, 13, "trim")                  # The lamp on its post, four levers on its sides
d.box(13, HIGH + 4, 12, 14, HIGH + 6, 13, LAMP), d.box(13, HIGH + 7, 12, 14, HIGH + 7, 13, BRASS)
for x, z, side in ((12, 12, "west"), (15, 13, "east"), (13, 14, "south"), (14, 11, "north")):
    d.set(x, HIGH + 5, z, f"lever[face=wall,facing={side},powered=false]")


def lens(x, y, z):                                                 # Rings of glass, and brass on the side of the town, which needs no light
    up, angle = y - HIGH, at(x, z)[1]
    if up in (3, 9):
        return BRASS
    if min(angle, 360 - angle) < 60:
        return "waxed_copper_block"
    return "light_blue_stained_glass" if up in (5, 7) else "glass"


for up, r in ((3, 2.95), (4, 2.95), (5, 3.6), (6, 3.6), (7, 3.6), (8, 2.95), (9, 2.3)):
    disc(radius, r - 1.0 if up < 9 else 0.8, r, HIGH + up, HIGH + up, lens)
d.box(13, HIGH + 8, 12, 14, HIGH + 11, 13, lambda x, y, z: "iron_chain[axis=y]" if d.get(x, y, z) is None and x + z == 26 else None)
for x in range(9, 19):                                             # A rail round the head of the stair
    for z in range(8, 18):
        if d.get(x, HIGH, z) and 3.3 < radius(x, z) < 4.4 and any(d.get(x + dx, HIGH, z + dz) is None for dx, dz in SIDES.values()) and not 225 < at(x, z)[1] < 285:
            d.set(x, HIGH + 1, z, "wood_fence")
lectern(10, HIGH + 1, 11, "west") if d.get(10, HIGH + 1, 11) is None else None
# The vane: a fish as long as a man is tall, four times over
d.box(13, HIGH + 18, 12, 14, HIGH + 18, 13, "trim"), d.box(13, HIGH + 19, 12, 13, HIGH + 21, 12, "lightning_rod[facing=up]")
FISH = ["......#...",
        "#...####..",
        "##.######.",
        ".#######o#",
        "##.#####=.",
        "#...###...",
        "....#....."]
for row, line in enumerate(FISH):
    for i, mark in enumerate(line):
        if mark != ".":
            d.set(9 + i, HIGH + 28 - row, 12, "black_concrete" if mark == "o" else GOLD if mark == "=" or i < 2 or row in (0, 6) else BRASS if (i + row) % 3 else "waxed_copper_block")

# ------------------------------------------------------------------------------------------------ The gatehouse

d.box(10, 1, 24, 17, 9, 25, "wall"), d.box(10, 1, 24, 17, 2, 25, "foundation")
for x in (10, 17):
    d.box(x, 1, 26, x, 9, 26, "accent"), d.set(x, 1, 26, "foundation"), d.set(x, 2, 26, "foundation"), d.box(x, 3, 24, x, 9, 25, "accent")
    d.set(x, 10, 26, "trim"), d.set(x, 11, 26, "trim_wall"), d.set(x, 12, 26, LAMP), d.set(x, 13, 26, slab("trim"))
d.box(12, 1, 21, 15, 4, 26, None), d.clear(12, 1, 23, 15, 4, 26)
d.box(11, 1, 26, 11, 6, 26, "trim"), d.box(16, 1, 26, 16, 6, 26, "trim"), d.box(12, 6, 26, 15, 6, 26, "trim")
for x, side in ((12, "west"), (15, "east")):
    for z in range(23, 27):
        d.set(x, 5, z, stairs("trim", side, top=True))
    d.set(x, 5, 23, stairs("trim", side, top=True))
d.clear(13, 5, 23, 14, 5, 26)
d.box(11, 7, 25, 16, 9, 25, "light_blue_terracotta")               # Over the gate, a light above the waves
for x in range(11, 17):
    d.set(x, 7, 26, "prismarine_brick_stairs[facing=" + ("east" if x % 2 else "west") + ",half=bottom]")
d.box(13, 8, 26, 14, 9, 26, GOLD), d.set(12, 9, 26, "waxed_copper_grate"), d.set(15, 9, 26, "waxed_copper_grate")
d.box(10, 10, 24, 17, 10, 25, "trim"), d.box(11, 10, 26, 16, 10, 26, "trim")
for i in range(3):
    for z in (25, 26):
        d.set(11 + i, 11 + i, z, stairs("trim", "east")), d.set(16 - i, 11 + i, z, stairs("trim", "west"))
        d.box(12 + i, 11 + i, z, 15 - i, 11 + i, z, "accent") if i < 2 else None
for x, hinge in ((12, "left"), (13, "right"), (14, "left"), (15, "right")):
    d.door(x, 1, 23, "north", hinge=hinge, open=x in (13, 14))
    d.set(x, 3, 23, "wood"), d.set(x, 4, 23, "wood")
for x in (13, 14):
    d.set(x, 5, 23, "wood")

# ------------------------------------------------------------------------------------------------ The rooms

def rooms(level, colour):
    """Walls between the four rooms of a storey, with doorways, and a painted band round them."""
    h = half(level + 1) - 1
    low, high = int(CX - h), int(CX + h)
    for x1, x2, gap in ((low, 7, low + 1), (20, high, high - 1)):
        for z in (7, 18):
            d.box(x1, level + 1, z, x2, level + 5, z, lambda x, y, zz: colour if y == level + 1 else PALE)
            d.clear(gap, level + 1, z, gap, level + 2, z)
    d.walls(8, level + 1, 7, 19, level + 1, 18, lambda x, y, z: colour if d.get(x, y, z) in (PALE, WHITE) else None)


for level, colour in ((0, "stone_bricks"), (6, "cyan_terracotta"), (12, "green_terracotta"), (18, "light_blue_terracotta"), (24, "red_terracotta")):
    rooms(level, colour)


d.clear(12, 1, 18, 15, 4, 18), d.clear(13, 4, 15, 14, 4, 15)      # From the gate one looks straight into the shaft, and up it
d.set(12, 4, 18, stairs("trim", "west", top=True)), d.set(15, 4, 18, stairs("trim", "east", top=True))
d.box(11, 1, 18, 11, 5, 18, "trim"), d.box(16, 1, 18, 16, 5, 18, "trim"), d.box(12, 5, 18, 15, 5, 18, "trim")
d.box(12, 0, 15, 15, 0, 18, "polished_andesite")


def tiled(x1, z1, x2, z2, y, one, two=None):
    d.box(x1, y, z1, x2, y, z2, lambda x, _, z: one if two is None or (x + z) % 2 else two)


def lamp(x, level, z):
    d.set(x, level + 5, z, LAMP)


for level in (0, 6, 12):
    for x, z in ((6, 12), (21, 12), (13, 4), (13, 21)):
        lamp(x, level, z)
for level in (18, 24):
    for x, z in ((6, 12), (21, 12), (13, 5), (13, 20)):
        lamp(x, level, z)

# Ground: gate hall; donkeys west; fuel north; the boats east
tiled(4, 19, 23, 22, 0, "paving", "paving_2")
d.set(8, 1, 22, "barrel[facing=up]"), d.set(7, 1, 22, "wood_fence"), d.set(7, 2, 22, "tripwire_hook[facing=north]") if d.get(7, 2, 23) else None
d.box(18, 1, 22, 20, 1, 22, stairs("dark_oak", "south")), d.set(17, 1, 19, "dark_oak_planks"), lectern(18, 1, 19, "south"), d.set(23, 1, 21, "decorated_pot"), d.loot(23, 1, 20, "warehouse", "west")
tiled(4, 8, 7, 17, 0, "coarse_dirt")
for z in (8, 11, 14):                                              # Stalls
    d.set(4, 1, z, "hay_block[axis=x]"), d.box(5, 1, z + 2, 5, 1, z + 2, "wood_fence"), d.set(4, 1, z + 2, "wood_fence"), d.set(4, 1, z + 1, "water_cauldron[level=1]" if z == 11 else "composter")
d.set(4, 2, 8, "hay_block[axis=z]")
tiled(4, 3, 23, 6, 0, "cobbles")
d.box(4, 1, 3, 8, 3, 3, log("wood_log", "z")), d.box(4, 1, 4, 7, 2, 4, log("wood_log", "z")), d.box(4, 1, 5, 4, 1, 5, log("wood_log", "z"))
d.box(10, 1, 3, 13, 2, 3, "dried_kelp_block"), d.box(11, 3, 3, 12, 3, 3, "dried_kelp_block"), d.box(10, 1, 4, 11, 1, 4, "dried_kelp_block")
for x in (15, 16, 18, 19, 20):
    d.set(x, 1, 3, "barrel[facing=up]"), d.set(x, 2, 3, "barrel[facing=south]") if x % 2 == 0 else None
d.loot(22, 1, 3, "warehouse", "south"), d.set(23, 1, 4, "cauldron")
tiled(20, 8, 23, 17, 0, "cobbles", "paving_2")
def boat(x, y, z):
    """A lifeboat, 3 wide and 6 long, on its cradle."""
    for i in range(6):
        d.set(x + 1, y, z + i, "dark_oak_slab[type=top]" if 0 < i < 5 else stairs("dark_oak", "north" if i else "south", top=True))
        for side, a in (("west", x), ("east", x + 2)):
            if 0 < i < 5:
                d.set(a, y + 1, z + i, stairs("birch", side, top=True))
    d.set(x + 1, y + 1, z, "birch_planks"), d.set(x + 1, y + 1, z + 5, "birch_planks")
    d.set(x + 1, y + 1, z + 2, "birch_slab[type=bottom]"), d.set(x + 1, y + 1, z + 4, "birch_slab[type=bottom]")
boat(21, 1, 11)

# Six: the keepers' home
tiled(4, 3, 23, 6, 6, "dark_oak_planks", "spruce_planks")
d.box(11, 7, 3, 14, 8, 3, "stone_bricks"), d.box(12, 7, 3, 13, 7, 3, "campfire[lit=false,facing=south]"), d.box(12, 8, 3, 13, 8, 3, "stone_brick_stairs[facing=north,half=top]"), d.box(11, 9, 3, 14, 9, 3, "stone_brick_slab[type=bottom]")
d.box(11, 6, 4, 14, 6, 5, "red_terracotta"), seat(10, 7, 4, "east", "dark_oak"), seat(10, 7, 5, "east", "dark_oak"), seat(15, 7, 5, "west", "dark_oak")
d.set(9, 7, 3, "bookshelf"), d.set(9, 8, 3, "decorated_pot"), d.set(16, 7, 3, "jukebox"), d.set(21, 7, 3, "loom[facing=south]"), d.set(22, 7, 3, "red_wool"), d.set(23, 7, 3, "blue_wool"), d.loot(4, 7, 3, "home", "south")
d.set(4, 7, 5, "white_wool"), d.set(6, 7, 3, "dark_oak_slab[type=top]"), d.set(6, 8, 3, "potted_dandelion")
tiled(20, 8, 23, 17, 6, "white_terracotta", "cyan_terracotta")
d.box(23, 7, 10, 23, 7, 14, "smooth_quartz"), d.set(23, 7, 11, "smoker[facing=west,lit=false]"), d.set(23, 7, 13, "water_cauldron[level=1]"), d.loot(23, 7, 15, "kitchen", "west"), d.set(23, 7, 16, "barrel[facing=up]"), d.set(23, 8, 16, "decorated_pot")
d.set(20, 7, 13, "wood_fence"), d.set(20, 8, 13, "wood_pressure_plate"), d.set(20, 7, 14, "wood_fence"), d.set(20, 8, 14, "cake[bites=4]"), seat(20, 7, 12, "south"), seat(20, 7, 15, "north")
tiled(4, 8, 7, 17, 6, "spruce_planks")
d.box(4, 7, 12, 7, 10, 12, lambda x, y, z: None if x == 6 and y < 9 else PALE)
d.bed(5, 7, 9, "west", "blue"), d.bed(5, 7, 10, "west", "blue"), d.set(4, 7, 8, "barrel[facing=up]"), candles(4, 8, 8)
d.bed(5, 7, 14, "west", "yellow"), d.bed(5, 7, 16, "west", "lime"), d.set(4, 7, 15, "dark_oak_planks"), d.set(4, 8, 15, "decorated_pot"), d.set(7, 7, 14, "white_carpet"), d.set(7, 7, 17, "yellow_wool")
tiled(4, 19, 10, 22, 6, "light_blue_concrete", "white_concrete"), tiled(11, 19, 23, 22, 6, "spruce_planks")
d.box(10, 7, 19, 10, 10, 22, lambda x, y, z: None if z == 20 and y < 9 else PALE)
d.box(4, 7, 22, 5, 7, 22, "water_cauldron[level=3]"), d.set(8, 7, 22, stairs("quartz", "south")), d.set(4, 7, 20, "water_cauldron[level=1]")
d.box(13, 7, 20, 14, 7, 21, "dark_oak_planks"), candles(13, 8, 20), d.set(14, 8, 21, "white_carpet")
for x, z, side in ((13, 19, "south"), (14, 22, "north"), (12, 20, "east"), (15, 21, "west")):
    seat(x, 7, z, side)
d.box(20, 7, 22, 23, 7, 22, "bookshelf"), d.set(22, 8, 22, "decorated_pot"), d.set(18, 7, 22, "note_block")

# Twelve: glass, papers, and what the sea gave back
tiled(4, 8, 7, 17, 12, "polished_andesite")
d.set(4, 13, 9, "grindstone[face=floor,facing=east]"), d.set(4, 13, 10, "stonecutter[facing=east]"), d.set(4, 13, 11, "crafting_table")
for z, block in ((13, "glass"), (14, "light_blue_stained_glass"), (15, "glass")):
    d.set(4, 13, z, block), d.set(4, 14, z, "glass_pane") if z != 14 else None
d.set(6, 13, 12, BRASS), d.set(6, 14, 12, "light_blue_stained_glass"), d.loot(7, 13, 8, "tools", "south")
d.box(11, 13, 21, 14, 13, 21, stairs("dark_oak", "north", top=True)), seat(12, 13, 20, "south"), d.set(13, 14, 21, "white_carpet"), candles(11, 14, 21), d.loot(16, 13, 22, "office", "north")
for x in (17, 19, 21, 23):
    d.box(x, 13, 22, x, 14, 22, "chiseled_bookshelf[facing=north]")
d.set(4, 13, 21, "cartography_table"), lectern(6, 13, 21, "north"), d.box(7, 12, 19, 16, 12, 21, "green_terracotta")
for x in range(5, 23, 2):                                          # Ships' figures, bells, bottles
    d.set(x, 13, 3, ("decorated_pot", "barrel[facing=south]", "dark_oak_planks", "bell[attachment=floor,facing=south]", "decorated_pot", "stripped_dark_oak_log[axis=x]", "barrel[facing=up]", "decorated_pot", "dark_oak_fence")[(x - 5) // 2])
d.set(9, 14, 3, "blue_candle[candles=2,lit=false]"), d.loot(23, 13, 3, "books", "west"), tiled(4, 3, 23, 6, 12, "dark_oak_planks")
for i, colour in enumerate(("red", "yellow", "blue", "white", "black", "red", "blue", "yellow")):   # Signal flags on their racks
    d.set(23, 13 + i % 2, 9 + i, colour + "_wool"), d.set(23, 14 - i % 2, 9 + i, "wood_slab[type=bottom]" if i % 2 == 0 else "wood_fence")
d.set(20, 13, 16, "white_wool"), d.set(21, 13, 17, "red_wool")

# Eighteen: the watch below: bunks, mess, cistern
for x, colour in ((7, "gray"), (9, "gray"), (11, "light_blue"), (13, "gray")):
    d.bed(x, 19, 5, "north", colour)
for x in (8, 10, 12, 14):
    d.set(x, 19, 4, "barrel[facing=up]" if x % 4 else "dark_oak_planks")
candles(10, 20, 4), d.loot(15, 19, 4, "home", "south"), d.set(5, 19, 4, "white_wool")
d.box(22, 19, 11, 22, 19, 14, stairs("wood", "west", top=True)), seat(21, 19, 12, "east"), seat(21, 19, 14, "east"), d.set(22, 20, 12, "decorated_pot"), d.set(22, 19, 16, "furnace[facing=west,lit=false]")
for z in (9, 11, 13, 15):
    d.set(5, 19, z, "water_cauldron[level=3]" if z % 4 == 1 else "water_cauldron[level=2]")
d.set(5, 19, 16, "barrel[facing=up]")
for x in (7, 8, 9, 12, 16):
    d.set(x, 19, 21, ("white_wool", "barrel[facing=up]", "decorated_pot", "hay_block[axis=x]", "scaffolding")[(x * 3) % 5])
d.set(18, 19, 21, "brown_carpet"), d.set(19, 19, 21, "brown_carpet"), candles(20, 19, 21)

# Twenty-four: charts; and the lights for those who did not come home
d.box(11, 25, 20, 15, 25, 20, stairs("dark_oak", "north", top=True)), d.box(12, 26, 20, 14, 26, 20, "white_carpet"), d.set(16, 25, 21, "cartography_table"), candles(11, 26, 20), d.loot(18, 25, 21, "office", "north")
d.box(6, 25, 21, 8, 26, 21, "chiseled_bookshelf[facing=north]"), d.set(20, 25, 21, "blue_glazed_terracotta")
d.set(5, 25, 10, "daylight_detector"), d.set(5, 25, 12, "note_block"), d.set(5, 25, 14, "bookshelf"), d.set(5, 26, 14, "decorated_pot"), seat(6, 25, 12, "west")
for x in range(6, 22):
    if x % 3:
        candles(x, 25, 4, ("", "blue", "light_blue", "white")[x % 4])
d.set(13, 25, 5, "potted_blue_orchid")
d.loot(22, 25, 12, "treasure", "west"), d.set(22, 25, 13, "barrel[facing=up]"), d.set(22, 25, 14, "barrel[facing=up]"), d.set(22, 26, 13, "barrel[facing=west]"), d.set(22, 25, 16, "wood_log")

# Thirty: the loggia, for looking out
for x, z, side in ((7, 5, "south"), (20, 5, "south"), (6, 10, "west"), (21, 15, "east")):
    seat(x, 31, z, opposite(side) if z != 5 else "north")
d.set(21, 31, 9, "polished_calcite_wall"), d.set(21, 32, 9, BRASS + "_slab[type=bottom]"), d.set(6, 31, 16, "decorated_pot")

# ------------------------------------------------------------------------------------------------ The shaft, the winch and the basket

d.box(13, 46, 12, 13, TOP_2 - 1, 12, "iron_chain[axis=y]"), d.box(14, 46, 13, 14, TOP_2 - 1, 13, "iron_chain[axis=y]")
d.box(13, 44, 12, 14, 44, 13, "wood_slab[type=top]"), d.set(14, 45, 12, "barrel[facing=up]"), d.set(13, 45, 13, "hay_block[axis=y]"), d.set(13, 45, 12, "wood_fence"), d.set(14, 45, 13, "wood_fence")
d.box(13, 3, 12, 13, 43, 12, "iron_chain[axis=y]"), d.set(13, 2, 12, "polished_deepslate_wall")
for x in range(6, 22):                                             # A rail round the stairwell on the second terrace
    for z in range(5, 21):
        r, angle = at(x, z)
        if 4.4 < r < 6.3 and not 100 < angle < 150 and 24 < angle < 330 and not (d.get(x, TOP_2, z) or "slab").startswith("trim_slab") and d.get(x, TOP_2, z) and d.get(x, TOP_2 + 1, z) is None and any(d.get(x + dx, TOP_2, z + dz) is None and radius(x + dx, z + dz) < 5.5 for dx, dz in SIDES.values()):
            d.set(x, TOP_2 + 1, z, "trim_wall")
# ---- Terrace of the square tower: the fog horn, turned to the sea
for i, r in enumerate((0.8, 0.8, 1.2, 1.6, 2.3)):
    z = 5 - i
    for x in range(10, 18):
        for y in range(37, 44):
            q = math.hypot(x - 13.5, y - 39.5)
            if q <= r and (q > r - 1.05 or i < 3):
                d.set(x, y, z, BRASS if i % 2 else "waxed_copper_block")
d.box(13, 39, 2, 14, 40, 2, "black_concrete"), d.box(13, 37, 5, 14, 38, 5, "polished_deepslate"), d.box(13, 37, 3, 14, 37, 3, "polished_deepslate")

# ------------------------------------------------------------------------------------------------ The yard

for x, z in ((1, 4), (1, 9), (1, 14), (1, 19), (26, 4), (26, 9), (26, 14), (26, 19)):
    d.set(x, 1, z, "polished_deepslate"), d.set(x, 2, z, "trim_slab[type=bottom]")
for z in range(0, 27):
    if z % 5 != 4 and not 9 < z < 14:
        d.set(0, 1, z, "foundation"), d.set(27, 1, z, "foundation")
    elif z % 5 == 4:
        d.box(0, 1, z, 0, 2, z, "trim"), d.box(27, 1, z, 27, 2, z, "trim")
for x in range(0, 28):
    d.set(x, 1, 0, "foundation") if x % 9 else d.box(x, 1, 0, x, 2, 0, "trim")
for x in (1, 7, 20, 26):                                           # Chains between posts along the street
    d.set(x, 1, 27, "trim"), d.set(x, 2, 27, "trim_wall")
for a, c in ((2, 6), (21, 25)):
    d.box(a, 1, 27, c, 1, 27, "iron_chain[axis=x]")
d.box(4, 1, 26, 6, 1, 26, "polished_deepslate"), d.box(5, 2, 26, 5, 4, 26, "polished_deepslate_wall"), d.box(4, 4, 26, 6, 4, 26, "polished_deepslate"), d.set(3, 1, 26, "polished_deepslate_stairs[facing=east,half=bottom]"), d.set(7, 1, 26, "polished_deepslate_stairs[facing=west,half=bottom]")
d.set(22, 1, 26, "barrel[facing=up]"), d.set(23, 1, 26, "barrel[facing=up]"), d.set(22, 2, 26, "decorated_pot"), d.set(24, 1, 26, "white_wool")
d.set(1, 1, 25, "wood_log"), d.set(1, 1, 24, "wood_log")
d.save()
