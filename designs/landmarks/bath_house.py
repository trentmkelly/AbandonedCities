"""A bath house: a cluster of domes on a stone terrace, lit by coloured stars.

  Main floor (layer 4)  changing hall | warm hall with its round pool | hot room, steam room | cold plunge, float room
                        massage rooms, barber and private bath | tea room | open-air pool above the north street
  Below (0 to -4)       furnace room | the space under the hot floor | and what the baths were built upon
  Above (layer 10)      a terrace among the small domes
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("bath_house", "Bath house")

LAMP = "redstone_lamp"
BARS = "iron_bars"
WHITE, MARBLE, SAND = "white_concrete", "smooth_quartz", "polished_calcite"
F = 4                                                               # The main floor; people stand on layer 5
HALL = (27.5, 39)
WARM, HOT, COLD = (27.5, 21.5), (9.5, 21.5), (45.5, 21.5)
STEAM, FLOAT = (10.5, 9.5), (44.5, 9.5)


# ------------------------------------------------------------------------------------------------ Tools

def far(x, z, centre):
    return math.hypot(x - centre[0], z - centre[1])


def angle(x, z, centre):
    return math.degrees(math.atan2(z - centre[1], x - centre[0])) % 360


def disc(centre, radius, inner=-1):
    """All columns between two circles."""
    reach = int(radius) + 2
    return [(x, z) for x in range(int(centre[0]) - reach, int(centre[0]) + reach + 2) for z in range(int(centre[1]) - reach, int(centre[1]) + reach + 2)
            if inner < far(x, z, centre) <= radius]


def fill(cells, y1, y2, block):
    for x, z in cells:
        for y in range(y1, y2 + 1):
            if block is None:
                d.blocks.pop((x, y, z), None)
            else:
                d.set(x, y, z, block)


def star8(x, z, centre, size):
    """True inside a star with eight points: two squares, one of them turned."""
    dx, dz = abs(x - centre[0]), abs(z - centre[1])
    return max(dx, dz) <= size or dx + dz <= size * 1.414


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def candles(colour, n=1):
    return f"{colour}_candle[candles={n},lit=false]"


def basin(x, y, z, facing):
    """A marble basin with a tap on the wall behind it."""
    d.set(x, y, z, "water_cauldron[level=2]")
    if d.get(x, y + 1, z) is None:
        d.set(x, y + 1, z, f"tripwire_hook[attached=false,facing={facing}]")


def lamps(y, *spots):
    for x, z in spots:
        d.set(x, y, z, LAMP)


def arch(x1, z1, x2, z2, floor, high, block="trim", side=None):
    """An opening through a wall of any thickness, with rounded shoulders. It is as wide as its box. `side` lines the walls."""
    across = (x1, x2) in ((26, 29), (10, 11), (44, 45), (9, 10), (45, 46))
    if side:
        for y in range(floor + 1, floor + high + 1):
            for x, z in [(a, b) for a in ((x1 - 1, x2 + 1) if across else range(x1, x2 + 1)) for b in (range(z1, z2 + 1) if across else (z1 - 1, z2 + 1))]:
                if d.get(x, y, z) in ("wall", "accent", "foundation"):
                    d.set(x, y, z, side)
        d.box(x1, floor + high + 1, z1, x2, floor + high + 1, z2, lambda x, y, z: side if d.get(x, y, z) in ("wall", "accent") else None)
    d.clear(x1, floor + 1, z1, x2, floor + high, z2)
    if not across:
        for x in range(x1, x2 + 1):
            d.set(x, floor + high, z1, stairs(block, "north", top=True))
            d.set(x, floor + high, z2, stairs(block, "south", top=True))
    else:
        for z in range(z1, z2 + 1):
            d.set(x1, floor + high, z, stairs(block, "west", top=True))
            d.set(x2, floor + high, z, stairs(block, "east", top=True))


def starry(centre, y, radius, height, outer, inner, rows, glass, open_top=0):
    """A dome of two shells pierced by stars. Rows hold a height in degrees, a number of stars, a turn and a size:
    1 is a single light, 2 a cross of five."""
    points = [(math.cos(math.radians(up)) * math.cos(math.radians(turn + 360 * i / n)), math.sin(math.radians(up)),
               math.cos(math.radians(up)) * math.sin(math.radians(turn + 360 * i / n)), size) for up, n, turn, size in rows for i in range(n)]
    cells = []
    for x in range(int(centre[0] - radius) - 1, int(centre[0] + radius) + 3):
        for z in range(int(centre[1] - radius) - 1, int(centre[1] + radius) + 3):
            for up in range(0, int(height) + 2):
                a, b, c = (x - centre[0]) / radius, up / height, (z - centre[1]) / radius
                rho = math.sqrt(a * a + b * b + c * c)
                depth = (1 - rho) * radius
                if -0.35 < depth <= 1.7:
                    cells.append((x, up, z, a / rho, b / rho, c / rho, depth))
    lights = {}
    for i, (px, py, pz, size) in enumerate(points):                 # The outer cell nearest to each star's middle
        best = min((each for each in cells if each[6] <= 0.75), key=lambda each: (each[3] - px) ** 2 + (each[4] - py) ** 2 + (each[5] - pz) ** 2)
        for x, up, z, a, b, c, depth in cells:
            away = math.acos(max(-1, min(1, a * best[3] + b * best[4] + c * best[5]))) * radius
            if away < (0.55 if size == 1 else 1.12):
                lights[x, up, z] = i
    for x, up, z, a, b, c, depth in cells:
        if open_top and math.hypot(x - centre[0], z - centre[1]) < open_top and up > height / 2:
            continue
        if (x, up, z) in lights:
            block = glass[lights[x, up, z] % len(glass)] if depth <= 0.75 else None
        else:
            block = outer if depth <= 0.75 else inner(x, up, z) if callable(inner) else inner
        if block:
            d.set(x, y + up, z, block)
        else:
            d.blocks.pop((x, y + up, z), None)


# ------------------------------------------------------------------------------------------------ Masses

def in_body(x, z):
    return (3 <= x <= 52 and 29 <= z <= 46 or 8 <= x <= 47 and 10 <= z <= 30 or far(x, z, HOT) <= 6.9 or far(x, z, COLD) <= 6.9
            or far(x, z, WARM) <= 12 or far(x, z, STEAM) <= 5.6 or far(x, z, FLOAT) <= 5.6)


BODY = {(x, z) for x in range(56) for z in range(56) if in_body(x, z)}
BASE = {(x, z) for x in range(56) for z in range(56) if any((x + a, z + b) in BODY for a in (-1, 0, 1) for b in (-1, 0, 1)) and 1 <= x <= 54}
BASE |= {(x, z) for x in range(16, 40) for z in range(1, 12)} | {(x, z) for x in range(18, 38) for z in range(46, 50)}
RIM = {(x, z) for x, z in BASE if any((x + a, z + b) not in BASE for a in (-1, 0, 1) for b in (-1, 0, 1))}


def height_of(x, z):
    if 19 <= x <= 36 and z >= 32:
        return 14
    if far(x, z, WARM) <= 12:
        return 12
    if far(x, z, HOT) <= 6.9 or far(x, z, COLD) <= 6.9:
        return 11
    return 10


def masonry(x, y, z):
    """Two bands of the main stone, one of the second, all round the building."""
    return "accent" if y % 3 == 0 else "wall"


d.box(0, 0, 0, 55, 0, 55, "grass")
for x, z in BASE:
    d.box(x, 0, z, x, 3, z, "foundation")
    d.set(x, F, z, "paving")
for x, z in RIM:
    d.set(x, F, z, "trim")
    d.set(x, F + 1, z, "trim_wall")
for x, z in BODY:
    top = height_of(x, z)
    d.set(x, F, z, "foundation")
    d.box(x, F + 1, z, x, top, z, masonry)
    d.set(x, F + 1, z, "foundation")
    d.set(x, top, z, "flat_roof")
EDGE = {(x, z) for x, z in BODY if any((x + a, z + b) not in BODY for a in (-1, 0, 1) for b in (-1, 0, 1))}
for x in range(56):                                                  # Cornices, wherever one roof looks down on something
    for z in range(56):
        for side, (dx, dz) in SIDES.items():
            here, there = (x, z) in BODY and height_of(x, z), (x + dx, z + dz) in BODY and height_of(x + dx, z + dz)
            if there and (not here or here < there):
                if d.get(x, there, z) is None:
                    d.set(x, there, z, stairs("trim", side, top=True))
            if here and (not there or there < here):
                d.set(x, here, z, "trim")
                d.set(x, here + 1, z, "trim_wall" if here == 10 else slab("trim"))

# Steps from the street, as wide as the hall
for i in range(4):
    d.box(20, 1 + i, 53 - i, 35, 1 + i, 53 - i, stairs("trim", "north"))
    d.box(20, 0, 53 - i, 35, i, 53 - i, "foundation")
    for x in (18, 19, 36, 37):
        d.box(x, 0, 53 - i, x, max(2, i + 1), 53 - i, "foundation")
        d.set(x, max(3, i + 2), 53 - i, "trim")
for x, z in list(RIM):
    if 20 <= x <= 35 and z == 49:
        d.blocks.pop((x, F + 1, z), None)
        d.set(x, F, z, "trim")

# ------------------------------------------------------------------------------------------------ Rooms cut out of the mass

def rotunda(centre, inner, high, tile, floor):
    """A round room: a floor, a skin of tiles, and air up to and including layer `high`."""
    for x, z in disc(centre, inner):
        d.set(x, F, z, floor(x, z))
        for y in range(F + 1, high + 1):
            d.blocks.pop((x, y, z), None)
    for x, z in disc(centre, inner + 1.05, inner):
        for y in range(F + 1, high + 1):
            d.set(x, y, z, tile(x, y, z))


def hall_room(x1, z1, x2, z2, high, tile, floor):
    """The same with corners. The box is the space inside the tiles."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            edge = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1)
            for y in range(F + 1, high + 1):
                if edge:
                    d.set(x, y, z, tile(x, y, z))
                else:
                    d.blocks.pop((x, y, z), None)
            if not edge:
                d.set(x, F, z, floor(x, z))


# ---- The warm hall: a ring of columns round the pool, and the great dome

def warm_tile(x, y, z):
    if y <= 6:
        return "cyan_terracotta" if (int(angle(x, z, WARM) // 6) + y) % 2 else "light_blue_terracotta"
    return "yellow_terracotta" if y == 7 else WHITE if y < 10 else "light_blue_terracotta" if y == 10 else WHITE


def warm_floor(x, z):
    r = far(x, z, WARM)
    if r <= 6.7:
        return MARBLE
    turn = (angle(x, z, WARM) + 11.25) % 45
    return "blue_terracotta" if 8.6 < r else "yellow_terracotta" if abs(turn - 22.5) < 5 else "light_blue_terracotta" if abs(turn - 22.5) < 12 else WHITE


rotunda(WARM, 10.05, 10, warm_tile, warm_floor)
fill(disc(WARM, 10.05, 7.5), 11, 11, lambda x, y, z: "cyan_terracotta" if int(angle(x, z, WARM) // 11.25) % 2 else WHITE)
fill(disc(WARM, 7.5), 11, 30, None)
fill(disc(WARM, 8.6, 7.4), 11, 11, MARBLE)
DRUM = 19                                                           # Its top layer
for x, z in disc(WARM, 9.4, 7.5):                                    # The drum, with a ring of tall windows
    turn = (angle(x, z, WARM) + 11.25) % 22.5
    for y in range(12, DRUM + 1):
        light = abs(turn - 11.25) < 3.6 and 14 <= y <= 17
        if far(x, z, WARM) > 8.45:
            d.set(x, y, z, ("yellow_stained_glass_pane" if y < 17 else "orange_stained_glass_pane") if light else "trim" if y in (13, DRUM) else "accent" if abs(turn - 11.25) < 7 else "wall")
        elif light:
            d.blocks.pop((x, y, z), None)
        else:
            d.set(x, y, z, MARBLE if y in (12, 13, DRUM) else "yellow_terracotta" if y == 18 else "cyan_terracotta" if y % 2 else "light_blue_terracotta")
for x, z in disc(WARM, 10.4, 9.4):
    d.set(x, DRUM, z, slab("trim", top=True))
    d.set(x, 13, z, slab("trim")) if d.get(x, 13, z) is None else None
starry(WARM, DRUM + 1, 9.4, 9.6, "roof", lambda x, up, z: "yellow_terracotta" if up == 0 else "cyan_terracotta" if up < 3 else "blue_terracotta" if up < 5 else "blue_concrete",
       ((17, 16, 0, 1), (37, 8, 11, 2), (56, 8, 33, 1), (72, 4, 0, 1)), ("yellow_stained_glass", "light_blue_stained_glass", "white_stained_glass", "orange_stained_glass"))
for x, z in disc(WARM, 2.2):                                         # A lantern on top
    d.set(x, DRUM + 10, z, "trim")
for x in (26, 29):
    for z in (20, 23):
        d.box(x, DRUM + 11, z, x, DRUM + 13, z, "trim_wall")
fill(disc(WARM, 2.2), DRUM + 14, DRUM + 14, slab("roof"))
fill(disc(WARM, 1.6), DRUM + 14, DRUM + 14, "roof")
fill(disc(WARM, 0.8), DRUM + 15, DRUM + 15, slab("roof"))

for i in range(8):                                                   # Columns
    a = math.radians(22.5 + 45 * i)
    x, z = round(WARM[0] + 8 * math.cos(a)), round(WARM[1] + 8 * math.sin(a))
    d.box(x, 5, z, x, 10, z, "quartz_pillar[axis=y]")
    d.set(x, 5, z, "chiseled_quartz_block")
    d.set(x, 10, z, "chiseled_quartz_block")

# The pool. A star of glass lies in its floor
for x, z in disc(WARM, 5.7):
    r = far(x, z, WARM)
    d.set(x, F, z, "water")
    d.set(x, F - 1, z, "water")
    star = star8(x, z, WARM, 2.6)
    d.set(x, 2, z, "light_blue_stained_glass" if star8(x, z, WARM, 1.6) else "yellow_terracotta" if star else "cyan_terracotta" if r < 4.6 else "blue_terracotta")
    if r > 4.6:
        a = angle(x, z, WARM)
        side = "east" if a < 45 or a >= 315 else "south" if a < 135 else "west" if a < 225 else "north"
        d.set(x, F - 1, z, f"smooth_quartz_stairs[facing={side},half=bottom,waterlogged=true]")

# ---- The hot room: a warm slab under a dome like the inside of a flame

def hot_tile(x, y, z):
    return ("red_terracotta", "orange_terracotta", "orange_terracotta", "yellow_terracotta")[min(3, (y - 5) // 2)] if y != 7 else "white_terracotta"


rotunda(HOT, 4.95, 10, hot_tile, lambda x, z: "orange_terracotta" if star8(x, z, HOT, 3) else "white_terracotta")
fill(disc(HOT, 5.2, 4.6), 11, 11, "red_terracotta")
fill(disc(HOT, 4.6), 11, 12, None)
starry(HOT, 11, 6.35, 6.6, "roof", lambda x, up, z: ("red_terracotta", "orange_terracotta", "yellow_terracotta", "yellow_terracotta", "white_terracotta", "white_terracotta", "white_terracotta")[min(6, up)],
       ((22, 10, 0, 1), (48, 6, 15, 1), (90, 1, 0, 2)), ("orange_stained_glass", "yellow_stained_glass", "red_stained_glass"))

# ---- The cold plunge, open to the sky

rotunda(COLD, 4.95, 10, lambda x, y, z: ("prismarine_bricks", "dark_prismarine", "prismarine_bricks", "light_blue_concrete", WHITE, WHITE)[min(5, y - 5)], lambda x, z: WHITE if (x + z) % 2 else "light_blue_concrete")
fill(disc(COLD, 5.2, 4.6), 11, 11, WHITE)
fill(disc(COLD, 4.6), 11, 12, None)
starry(COLD, 11, 6.35, 7.4, "roof", lambda x, up, z: WHITE if up > 3 or up == 0 else "light_blue_concrete",
       ((22, 8, 0, 1), (46, 8, 22, 1)), ("light_blue_stained_glass", "white_stained_glass", "blue_stained_glass"), open_top=2.3)

# ---- Steam, and the room where people float in the dark

rotunda(STEAM, 3.6, 9, lambda x, y, z: "white_terracotta" if y % 2 else "lime_terracotta" if y < 7 else WHITE, lambda x, z: WHITE)
fill(disc(STEAM, 3.2), 10, 11, None)
starry(STEAM, 10, 5, 5.2, "roof", lambda x, up, z: WHITE, ((25, 6, 0, 1), (60, 4, 20, 1)), ("lime_stained_glass", "white_stained_glass"))
rotunda(FLOAT, 3.6, 9, lambda x, y, z: "blue_concrete" if y > 6 else "purple_terracotta", lambda x, z: "blue_terracotta")
fill(disc(FLOAT, 3.2), 10, 11, None)
starry(FLOAT, 10, 5, 5.2, "roof", lambda x, up, z: "blue_concrete", ((14, 7, 0, 1), (38, 6, 25, 1), (62, 4, 0, 1), (88, 1, 0, 1)), ("white_stained_glass", "purple_stained_glass", "yellow_stained_glass"))

# ---- The changing hall

def hall_tile(x, y, z):
    return "wood" if y in (5, 6) else "green_terracotta" if y == 7 else SAND if y < 13 else "green_terracotta"


hall_room(21, 34, 34, 44, 12, hall_tile, lambda x, z: "green_terracotta" if star8(x, z, HALL, 3) and not star8(x, z, HALL, 2) else MARBLE if (x + z) % 2 else "light_gray_terracotta")
d.box(20, 13, 33, 35, 13, 45, lambda x, y, z: "wood_beam[axis=x]" if z in (33, 45) else "wood_beam[axis=z]" if x in (20, 35) else "wood")
fill(disc(HALL, 4.4), 13, 16, None)
for x, z in disc(HALL, 6.3, 4.4):
    turn = (angle(x, z, HALL) + 15) % 30
    for y in (14, 15, 16):
        if far(x, z, HALL) > 5.3 and y > 14:
            d.set(x, y, z, "white_stained_glass_pane" if abs(turn - 15) < 6 and y < 17 else "wall" if y < 16 else "trim")
        elif far(x, z, HALL) <= 5.3:
            d.set(x, y, z, SAND) if abs(turn - 15) >= 6 or y == 14 else d.blocks.pop((x, y, z), None)
for x, z in disc(HALL, 7.2, 6.3):
    d.set(x, 16, z, slab("trim", top=True))
starry(HALL, 17, 6.3, 5, "roof", lambda x, up, z: "green_terracotta" if up == 0 else SAND if up < 4 else "yellow_terracotta",
       ((24, 12, 0, 1), (50, 6, 15, 2), (90, 1, 0, 1)), ("lime_stained_glass", "yellow_stained_glass", "white_stained_glass"))
fill(disc(HALL, 0.8), 22, 22, "trim")
fill(disc(HALL, 0.8), 23, 23, "trim_wall")

# ---- Ways between them

arch(26, 31, 29, 33, F, 5, "smooth_quartz", "green_terracotta")
arch(14, 20, 17, 23, F, 4, "smooth_quartz", "white_terracotta")
arch(38, 20, 41, 23, F, 4, "smooth_quartz", "prismarine_bricks")
arch(26, 9, 29, 12, F, 4, "trim")
arch(10, 13, 11, 17, F, 3, "smooth_quartz", WHITE)
arch(44, 13, 45, 17, F, 3, "smooth_quartz", "blue_concrete")
for x1, x2, z1, z2, block in ((26, 29, 31, 33, "green_terracotta"), (14, 17, 20, 23, "orange_terracotta"), (38, 41, 20, 23, "light_blue_terracotta"), (26, 29, 9, 12, "blue_terracotta"),
                              (10, 11, 13, 17, WHITE), (44, 45, 13, 17, "blue_terracotta")):
    d.box(x1, F, z1, x2, F, z2, lambda x, y, z: block if d.get(x, y + 1, z) is None else None)
for x, z, side in ((20, 14, "south"), (35, 14, "south"), (20, 29, "north"), (35, 29, "north")):   # Niches with basins in the corners
    way = 1 if x > 27 else -1
    down = 1 if z > 21 else -1
    for a, b in ((0, 0), (1, 0), (0, 1)):
        for y in range(5, 8):
            d.blocks.pop((x + a * way, y, z + b * down), None)
        d.set(x + a * way, 8, z + b * down, stairs("smooth_quartz", side, top=True))
    d.set(x + (1 if way > 0 else -1), 5, z, "water_cauldron[level=3]")
    d.set(x, 5, z + down, "water_cauldron[level=2]")

# ------------------------------------------------------------------------------------------------ The front

def tall(x1, x2, y1, y2, z=46, glass="light_blue_stained_glass_pane"):
    """An arched window in a south wall, two blocks deep."""
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            d.blocks.pop((x, y, z), None)
            d.set(x, y, z - 1, glass)
        d.set(x, y1 - 1, z + 1, slab("trim", top=True))
        d.set(x, y2 + 1, z, "trim")
    d.set(x1, y2, z, stairs("trim", "west", top=True))
    d.set(x2, y2, z, stairs("trim", "east", top=True))
    for x in (x1 - 1, x2 + 1):
        d.box(x, y1, z, x, y2, z, "trim")


# A porch of three arches
for x in range(18, 38):
    for z in range(47, 50):
        d.set(x, 11, z, "wood" if 19 < x < 36 and z < 49 else "trim")
    d.set(x, 12, 49, "trim_wall" if x % 4 != 1 else "trim")
    d.set(x, 11, 50, stairs("trim", "north", top=True)) if x > 17 else None
for z in (47, 48):
    d.set(18, 12, z, "trim_wall")
    d.set(37, 12, z, "trim_wall")
for a, b in ((18, 19), (24, 24), (31, 31), (36, 37)):
    d.box(a, 5, 49, b, 10, 49, "accent")
    d.box(a, 5, 49, b, 5, 49, "foundation")
    d.box(a, 8, 49, b, 8, 49, "trim")
for a, b in ((20, 23), (25, 30), (32, 35)):
    d.box(a, 10, 49, b, 10, 49, "wall")
    d.set(a, 9, 49, stairs("trim", "west", top=True))
    d.set(b, 9, 49, stairs("trim", "east", top=True))
    if b - a > 4:
        d.set(a + 1, 10, 49, stairs("trim", "west", top=True))
        d.set(b - 1, 10, 49, stairs("trim", "east", top=True))
        d.box(a + 2, 10, 49, b - 2, 10, 49, None)
        d.clear(a + 2, 10, 49, b - 2, 10, 49)
for x in (22, 33):
    d.set(x, 10, 47, LAMP)
for x in range(19, 37):                                              # A frieze of waves
    for y in (12, 13):
        crest = (x - 19) % 6 in (1, 2)
        d.set(x, y, 49, WHITE if crest == (y == 13) else "blue_concrete")
    d.set(x, 14, 49, slab("trim"))
for x in (18, 37):
    d.box(x, 12, 49, x, 14, 49, "trim")
    d.set(x, 15, 49, "trim_wall")
for x in (23, 32):                                                   # Two bowls on the roof of the porch
    d.set(x, 12, 47, "trim")

# The way in
d.clear(26, 5, 45, 29, 8, 46)
for z in (45, 46):
    d.set(26, 8, z, stairs("trim", "west", top=True))
    d.set(29, 8, z, stairs("trim", "east", top=True))
    d.box(26, F, z, 29, F, z, "trim")
for x in (25, 30):
    d.box(x, 5, 46, x, 8, 46, "trim")
d.box(25, 9, 46, 30, 9, 46, "trim")
for x, hinge in ((26, "left"), (29, "right")):
    d.door(x, 5, 45, "north", hinge=hinge, open=True)
for x1, x2 in ((21, 23), (32, 34)):
    tall(x1, x2, 7, 9, glass="lime_stained_glass_pane")
for x1, x2 in ((6, 8), (12, 14), (41, 43), (47, 49)):
    tall(x1, x2, 6, 8)
for x in (3, 4, 10, 16, 17, 38, 39, 45, 51, 52):                     # Piers, down to the street
    d.box(x, 5, 47, x, 9, 47, "accent")
    d.set(x, 5, 47, "foundation")
    d.set(x, 9, 47, "trim")
for x1, x2 in ((3, 17), (38, 52)):
    for x in range(x1, x2 + 1):
        d.set(x, F, 48, "trim")
        d.set(x, F + 1, 48, "trim_wall" if (x - x1) % 7 else "trim")
        d.set(x, F, 47, "paving") if d.get(x, 5, 47) not in ("accent", "foundation") else None
        d.set(x, F + 1, 47, None if d.get(x, 5, 47) != "foundation" else "foundation")
        if d.get(x, 5, 47) == "trim_wall":
            d.blocks.pop((x, 5, 47), None)
        for y in (1, 2, 3):
            d.set(x, y, 48, "accent" if (x - x1) % 7 in (0,) else "foundation")
    for a in (x1 + 1, x1 + 8):                                       # Niches in the terrace wall, with stone benches
        d.clear(a, 1, 47, a + 5, 3, 48)
        d.box(a, 1, 47, a + 5, 1, 47, stairs("trim", "north"))
        for z in (47, 48):
            d.set(a, 3, z, stairs("trim", "west", top=True))
            d.set(a + 5, 3, z, stairs("trim", "east", top=True))
        d.box(a, 1, 46, a + 5, 3, 46, "accent")
        d.set(a + 2, 2, 46, "trim")
        d.set(a + 3, 2, 46, "trim")

# ------------------------------------------------------------------------------------------------ Changing hall: lockers, galleries, a fountain

GALLERY = 9
for x1, x2, z1, z2 in ((21, 23, 34, 42), (32, 34, 34, 42), (21, 34, 34, 36)):
    d.box(x1, GALLERY, z1, x2, GALLERY, z2, "wood")
for x, way, side in ((25, -1, "west"), (30, 1, "east")):             # Stairs up along the front wall, either side of the door
    for i in range(5):
        for z in (43, 44):
            d.set(x + way * i, 5 + i, z, stairs("wood", side))
            if i:
                d.set(x + way * i, 4 + i, z, stairs("wood", opposite(side), top=True))
    for i in range(4):
        d.set(x + way * i, 6 + i, 42, "wood_fence") if i < 3 else None
        d.set(x + way * i, 5 + i, 42, "wood")
for z in range(37, 43):
    d.set(23, GALLERY + 1, z, "wood_fence")
    d.set(32, GALLERY + 1, z, "wood_fence")
for x in range(23, 33):
    d.set(x, GALLERY + 1, 36, "wood_fence")
for x, z in ((23, 36), (32, 36), (23, 39), (32, 39), (23, 42), (32, 42), (26, 36), (29, 36)):
    d.box(x, 5, z, x, 8, z, "wood_beam[axis=y]")
    d.box(x, 10, z, x, 12, z, "wood_beam[axis=y]")
CLOTH = ("white", "lime", "yellow", "light_blue", "white", "orange")
for x, door, side in ((21, 22, "west"), (34, 33, "east")):           # Lockers below: someone's clothes are still in one of them
    for n, z in enumerate((34, 36, 41)):
        d.box(min(x, door), 5, z - 1, max(x, door), 7, z - 1, lambda a, y, b: "wood" if d.get(a, y, b) is None else None)
        d.box(min(x, door), 5, z + 1, max(x, door), 7, z + 1, lambda a, y, b: "wood" if d.get(a, y, b) is None else None)
        d.set(door, 7, z, "wood")
        seat(x, 5, z, opposite(side))
        d.door(door, 5, z, side, open=n == 1)
        d.set(x, 7, z, "wood_slab[type=top]")
    for n, z in enumerate((37, 39, 41)):                             # Couches above, to lie on wrapped in towels
        d.set(x, 10, z, stairs(CLOTH[n * 2] + "_wool", side))
        d.set(x, 10, z + 1, stairs(CLOTH[n * 2] + "_wool", side))
d.set(21, 6, 36, "blue_carpet")
d.loot(34, 5, 36, "home", "west")
d.set(34, 6, 41, "red_carpet")
for x in (22, 24, 31, 33):
    d.set(x, 10, 34, "barrel[facing=south]" if x % 3 else "white_wool")
    d.set(x, 11, 34, candles("green", 2) if x % 3 else "white_carpet")
d.box(26, 10, 34, 29, 12, 34, lambda x, y, z: "white_wool" if y < 12 else "wood_slab[type=bottom]")   # Towels
d.set(27, 11, 34, "lime_wool")
d.set(29, 10, 34, "light_blue_wool")
# The bath keeper's counter, where valuables were left
d.box(30, 5, 36, 31, 5, 36, "wood")
d.box(30, 6, 36, 31, 6, 36, slab("smooth_quartz"))
d.set(31, 7, 36, "bell[attachment=floor,facing=south]")
for x in (30, 31):
    for y in (6, 7):
        d.set(x, y, 34, "tripwire_hook[attached=false,facing=south]") if (x, y) != (31, 7) else None
d.set(31, 5, 34, "chiseled_bookshelf[facing=south]")
d.loot(30, 5, 34, "office", "south")
for x, y in ((24, 5), (25, 5), (24, 6), (25, 6), (24, 7), (25, 7)):  # Shoes on their shelves
    d.set(x, y, 34, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=%s,slot_5_occupied=false]" % ("true" if y % 2 else "false"))
for x, z in disc(HALL, 2.2):                                         # A fountain in three tiers
    r = far(x, z, HALL)
    d.set(x, F, z, "green_glazed_terracotta[facing=north]")
    d.set(x, 5, z, MARBLE if r > 1.5 else "water" if r > 0.8 else MARBLE)
for x in (27, 28):
    d.box(x, 5, 39, x, 7, 39, "quartz_pillar[axis=y]")
    d.set(x, 8, 39, slab("smooth_quartz"))
d.box(26, 7, 38, 29, 7, 40, lambda x, y, z: slab("smooth_quartz", top=True) if d.get(x, y, z) is None else None)
d.box(27, 12, 39, 28, 20, 39, "iron_chain[axis=y]")
d.box(27, 11, 39, 28, 11, 39, LAMP)
for x, side in ((26, "west"), (29, "east")):
    d.set(x, 11, 39, stairs("waxed_cut_copper", opposite(side), top=True))
# Out onto the roofs
for x1, x2, inner, outer in ((19, 20, 20, 19), (35, 36, 35, 36)):
    d.clear(x1, 10, 40, x2, 12, 41)
    way = "west" if inner == 20 else "east"
    for z in (40, 41):
        d.set(inner, 10, z, stairs("trim", way))
        d.set(outer, 10, z, "trim")
    d.box(x1, 9, 40, x2, 9, 41, "trim")
    for z in (40, 41):
        d.blocks.pop((21 if way == "west" else 34, 10, z), None)
        d.blocks.pop((18 if way == "west" else 37, 11, z), None)

# ------------------------------------------------------------------------------------------------ West: massage, barber, stores

def plaster(low, high=WHITE):
    return lambda x, y, z: low if y < 7 else "wood_beam[axis=x]" if y == 7 else high


tile = plaster("yellow_terracotta", SAND)
hall_room(5, 31, 17, 44, 9, tile, lambda x, z: "yellow_terracotta" if (x + z) % 4 == 0 else SAND)
d.box(4, 9, 30, 18, 9, 45, lambda x, y, z: "wood_beam[axis=x]" if z % 3 == 0 else "wood")
for x, z1, z2 in ((8, 31, 37), (11, 31, 37), (8, 40, 44), (11, 40, 44)):
    d.box(x, 5, z1, x, 8, z2, tile)
for z in (37, 40):
    d.box(5, 5, z, 7, 8, z, tile)
    d.box(12, 5, z, 17, 8, z, tile)
arch(18, 38, 20, 39, F, 3, "smooth_quartz", "yellow_terracotta")
arch(9, 26, 10, 30, F, 3, "smooth_quartz", "white_terracotta")
for x1, x2, z1, z2 in ((18, 20, 38, 39), (9, 10, 26, 30)):
    d.box(x1, F, z1, x2, F, z2, "yellow_terracotta")
for side, x, z in (("west", 8, 33), ("east", 11, 34), ("west", 8, 42), ("east", 11, 42)):
    d.clear(x, 5, z, x, 6, z)
    d.door(x, 5, z, side, open=z == 34)
# Massage: two tables, oils, warm stones, a screen
d.box(12, F, 31, 17, F, 36, lambda x, y, z: "wood" if (x + z) % 2 else "wood_beam[axis=x]")
for z, colour in ((32, "white"), (35, "lime")):
    d.box(14, 5, z, 15, 5, z, "wood_slab[type=top]")
    d.set(14, 6, z, colour + "_carpet")
    d.set(15, 6, z, "white_carpet")
    d.set(16, 5, z, "wood_stairs[facing=east,half=bottom]")
d.set(17, 5, 31, "barrel[facing=up]")
d.set(17, 6, 31, candles("lime", 4))
d.set(17, 5, 33, "wood")
d.set(17, 6, 33, candles("yellow", 3))
d.set(17, 5, 34, "smooth_basalt")
d.set(17, 6, 34, "polished_blackstone_button[face=floor,facing=north]")
d.set(17, 5, 36, "potted_bamboo")
d.set(12, 5, 31, "white_wool")
d.set(12, 6, 31, "light_blue_wool")
d.loot(12, 5, 36, "medical", "north")
# Barber
d.box(12, F, 41, 17, F, 44, lambda x, y, z: "red_terracotta" if (x + z) % 2 else WHITE)
for x in (13, 15):
    d.set(x, 5, 43, "red_wool_stairs[facing=north,half=bottom]")
    d.set(x, 5, 44, "wood")
    d.set(x, 6, 44, candles("white", 1 + x % 4)) if d.get(x, 6, 44) is None else None
d.set(17, 5, 41, "water_cauldron[level=2]")
d.set(17, 5, 43, "barrel[facing=west]")
d.set(17, 6, 43, "decorated_pot[cracked=false,facing=west]")
d.set(12, 5, 41, "red_wool_stairs[facing=west,half=bottom]")
d.set(16, 5, 44, "potted_red_tulip")
# Soap and oil
for z in range(41, 45):
    d.set(5, 5, z, "barrel[facing=east]")
    d.set(5, 6, z, (candles("green", 4), candles("white", 3), candles("yellow", 4), candles("pink", 2))[z - 41])
    d.set(5, 7, z, "wood_slab[type=top]")
    d.set(5, 8, z, ("white_wool", "lime_wool", "white_wool", "light_blue_wool")[z - 41])
d.set(7, 5, 44, "honeycomb_block")
d.set(6, 5, 44, "honeycomb_block")
d.set(7, 5, 41, "crafting_table")
d.loot(7, 5, 43, "shop", "west")
d.set(5, 5, 38, "yellow_wool_stairs[facing=west,half=bottom]")
d.set(5, 5, 39, "yellow_wool_stairs[facing=west,half=bottom]")
for z in (38, 39):
    for h in (6, 7, 8):
        d.blocks.pop((3, h, z), None)
        d.set(4, h, z, "yellow_stained_glass_pane")
lamps(9, (7, 38), (14, 38), (14, 34), (14, 42), (6, 42), (9, 34))
d.set(9, 5, 44, "potted_fern")

# ------------------------------------------------------------------------------------------------ East: the tea room

def tea_tile(x, y, z):
    return "wood" if y < 7 else "cyan_terracotta" if y == 7 else SAND


hall_room(38, 31, 50, 44, 9, tea_tile, lambda x, z: "wood" if (x // 2 + z // 2) % 2 else "wood_beam[axis=x]")
d.box(37, 9, 30, 51, 9, 45, lambda x, y, z: "wood_beam[axis=z]" if x % 4 == 0 else SAND)
arch(35, 38, 37, 39, F, 3, "smooth_quartz", "wood")
arch(45, 26, 46, 30, F, 3, "smooth_quartz", "prismarine_bricks")
d.box(35, F, 38, 37, F, 39, "wood")
d.box(45, F, 26, 46, F, 30, "light_blue_concrete")
for x, z in ((42, 35), (46, 35), (42, 40), (46, 40)):
    d.box(x, 5, z, x, 8, z, "wood_beam[axis=y]")
    for side, (dx, dz) in SIDES.items():
        d.set(x + dx, 8, z + dz, stairs("wood", opposite(side), top=True))
# A sunken floor of cushions round a brass tray
for x in range(43, 46):
    for z in range(36, 40):
        d.blocks.pop((x, F, z), None)
        d.set(x, F - 1, z, "red_wool" if (x + z) % 2 else "orange_wool")
d.box(43, F, 36, 43, F, 39, "orange_wool_stairs[facing=west,half=bottom]")
d.box(45, F, 36, 45, F, 39, "red_wool_stairs[facing=east,half=bottom]")
d.set(44, F, 37, "waxed_copper_grate")
d.set(44, F, 38, slab("waxed_cut_copper", top=True))
d.set(44, F + 1, 38, "decorated_pot[cracked=false,facing=south]")
d.set(44, F + 1, 37, candles("orange", 3))
for x, z, n in ((39, 33, 0), (39, 42, 1), (49, 34, 2), (49, 42, 3), (44, 42, 4)):   # Low tables with carpets and cushions
    c = ("red", "cyan", "purple", "yellow", "green")[n]
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if 38 <= x + a <= 50 and 31 <= z + b <= 44 and d.get(x + a, 5, z + b) is None:
                d.set(x + a, 5, z + b, c + "_carpet")
    d.set(x, 5, z, "wood_slab[type=bottom]")
    d.set(x, 6, z, "light_weighted_pressure_plate[power=0]") if n in (0, 3) else None
    if x < 50:
        d.set(x, 5, z + 1, c + "_wool_slab[type=bottom]")
        d.set(x, 5, z - 1, c + "_wool_slab[type=bottom]")
# The samovar and the cups
d.box(41, 5, 32, 44, 5, 32, "wood_stairs[facing=south,half=top]")
d.set(41, 6, 32, "brewing_stand")
d.set(42, 6, 32, "waxed_copper_bulb[lit=false,powered=false]")
d.set(43, 6, 32, candles("white", 3))
d.set(44, 6, 32, "cake[bites=5]")
for x in (41, 42, 43, 44):
    d.set(x, 7, 31, slab("wood", top=True))
    d.set(x, 8, 31, ("decorated_pot[cracked=false,facing=south]", candles("cyan", 4), "potted_azalea_bush", candles("yellow", 2))[x - 41])
d.set(41, 5, 31, "smoker[facing=south,lit=false]")
d.set(43, 5, 31, "barrel[facing=south]")
d.loot(44, 5, 31, "kitchen", "south")
d.box(50, 5, 37, 50, 7, 39, "bookshelf")
d.set(50, 6, 38, "jukebox")
for z1 in (32, 35, 41):                                              # Windows to the east
    for z in (z1, z1 + 1):
        for y in (6, 7, 8):
            d.blocks.pop((52, y, z), None)
            d.set(51, y, z, "light_blue_stained_glass_pane" if y < 8 else "orange_stained_glass_pane")
        d.set(53, 5, z, slab("trim", top=True))
        d.set(52, 9, z, "trim")
    for z in (z1 - 1, z1 + 2):
        d.box(52, 6, z, 52, 8, z, "trim")
for z in (31, 34, 37, 40, 43):
    d.box(53, 5, z, 53, 9, z, "accent")
    d.box(2, 5, z, 2, 9, z, "accent")
    d.set(53, 9, z, "trim")
    d.set(2, 9, z, "trim")
for z1 in (32, 41):
    for z in (z1, z1 + 1):
        for y in (6, 7, 8):
            d.blocks.pop((3, y, z), None)
            d.set(4, y, z, "yellow_stained_glass_pane")
        d.set(2, 5, z, slab("trim", top=True))
lamps(9, (44, 34), (40, 38), (49, 38), (44, 43))

# ------------------------------------------------------------------------------------------------ Inside the round rooms

for x, z in disc(HOT, 2.6):                                          # The hot stone
    r = far(x, z, HOT)
    d.set(x, 5, z, "polished_calcite" if r < 1.9 else stairs("smooth_quartz", "west" if abs(x - 9.5) >= abs(z - 21.5) and x > 9 else "east" if abs(x - 9.5) >= abs(z - 21.5) else "north" if z > 21 else "south"))
d.set(9, 6, 21, "white_carpet")
d.set(10, 6, 21, "orange_carpet")
d.set(10, 6, 22, "flower_pot")
for x, z, side in ((5, 21, "east"), (5, 23, "east"), (5, 19, "east"), (7, 17, "south"), (12, 17, "south"), (7, 26, "north"), (12, 26, "north")):
    basin(x, 5, z, side)
for x, z in ((6, 18), (13, 18), (6, 25), (13, 25)):                  # Grates: the heat came up from below
    d.set(x, F, z, "waxed_copper_grate")

for x, z in disc(STEAM, 3.6, 2.6):                                   # Benches in two steps round the hot stones
    if x not in (10, 11) or z < 10:
        d.set(x, 5, z, WHITE)
        if far(x, z, STEAM) > 3.4:
            d.set(x, 6, z, "smooth_quartz_slab[type=bottom]")
d.box(10, 5, 9, 11, 5, 10, "sulfur")
for x, z in ((10, 9), (11, 10)):
    d.set(x, 6, z, "smooth_basalt")
d.set(11, 6, 9, "sulfur_slab[type=bottom]")
d.set(10, 6, 10, "water_cauldron[level=3]")
d.set(8, 6, 8, "white_carpet")
d.set(13, 6, 11, "lime_carpet")
for x in (10, 11):
    d.set(x, 5, 14, "white_stained_glass_pane[east=true,north=false,south=false,west=true]") if x == 11 else None

for x, z in disc(COLD, 3.3):                                         # The plunge, as deep as the terrace is high
    d.box(x, 1, z, x, F, z, "water")
    d.set(x, 0, z, "blue_glazed_terracotta[facing=north]" if star8(x, z, COLD, 1.6) else "light_blue_concrete")
for x, z in disc(COLD, 4.35, 3.3):
    d.box(x, 1, z, x, 3, z, "prismarine_bricks" if (x + z) % 2 else "light_blue_concrete")
    d.set(x, F, z, MARBLE)
for i in range(4):                                                   # Steps go down into the dark water
    for z in (23, 24):
        if far(44 + i, z, COLD) <= 3.3:
            d.set(44 + i, F - i, z, "smooth_quartz_stairs[facing=west,half=bottom,waterlogged=true]")
            d.box(44 + i, 0, z, 44 + i, F - i - 1, z, "light_blue_concrete")
d.set(43, F, 23, MARBLE)
for z in (18, 25):
    d.set(49, 5, z, "packed_ice")
d.set(49, 6, 18, "packed_ice_brick_slab[type=bottom]")
d.set(48, 5, 17, "barrel[facing=south]")
d.box(50, 5, 20, 50, 5, 23, "light_blue_wool_stairs[facing=east,half=bottom]")
d.set(50, 5, 19, "white_wool")
d.set(50, 6, 19, "white_carpet")
d.set(41, 5, 25, "potted_blue_orchid")
d.set(41, 5, 18, "potted_blue_orchid")

for x, z in disc(FLOAT, 2.7):                                        # Salt water, kept as warm as a hand
    d.box(x, 3, z, x, F, z, "water")
    d.set(x, 2, z, "black_concrete" if (x * 3 + z * 5) % 7 else "purple_glazed_terracotta[facing=north]")
for x in (44, 45):
    d.set(x, F, 12, "smooth_quartz_stairs[facing=south,half=bottom,waterlogged=true]")
    d.set(x, 3, 11, "smooth_quartz_stairs[facing=south,half=bottom,waterlogged=true]")
    d.set(x, 3, 12, "blue_terracotta")
for x, z in disc(FLOAT, 3.6, 2.7):
    if z < 12 and (x + z) % 3 == 0:
        d.set(x, 5, z, candles("white" if x % 2 else "purple", 1 + x % 3))
d.set(41, 5, 9, "calcite")                                           # Blocks of salt
d.set(41, 6, 9, "white_carpet")

# Round the great pool
for x, z in ((19, 25), (36, 25), (19, 18), (36, 18)):
    side = "east" if x < 27 else "west"
    d.set(x, 5, z, stairs("smooth_quartz", opposite(side)))
for x, z, b in ((23, 15, "white_wool"), (32, 28, "white_wool"), (22, 28, "potted_fern"), (33, 15, "potted_fern")):
    d.set(x, 5, z, b)
d.set(23, 6, 15, "light_blue_carpet")
d.set(32, 6, 28, "yellow_carpet")
for i in range(8):                                                   # A hoop of lamps under the dome
    a = math.radians(45 * i)
    x, z = round(WARM[0] + 3.5 * math.cos(a)), round(WARM[1] + 3.5 * math.sin(a))
    d.set(x, 14, z, LAMP)
for x, z in disc(WARM, 4.3, 3.3):
    if d.get(x, 14, z) is None:
        d.set(x, 14, z, "waxed_cut_copper_slab[type=top]")
for x, z in ((24, 21), (31, 21), (27, 18), (27, 25)):
    y = 15
    while d.get(x, y, z) is None and y < 34:
        d.set(x, y, z, "iron_chain[axis=y]")
        y += 1

# ------------------------------------------------------------------------------------------------ The open-air pool on the north terrace

for x in range(17, 39):
    for z in range(2, 11):
        if d.get(x, F, z) == "paving" and (x + z) % 3 == 0:
            d.set(x, F, z, "paving_2")
for x in range(20, 36):
    for z in range(2, 7):
        r = (x in (20, 35)) + (z in (2, 6))
        if r < 2:
            d.set(x, F, z, "water")
            d.set(x, 3, z, "water")
            d.set(x, 2, z, "cyan_terracotta" if (x + z) % 4 else "yellow_terracotta")
        if z == 6 and r < 2:
            d.set(x, 3, z, "smooth_quartz_stairs[facing=south,half=bottom,waterlogged=true]")
    d.set(x, F, 1, "trim")
    d.blocks.pop((x, F + 1, 1), None)                                # Nothing between the water and the view
for x in range(19, 37):
    d.set(x, F, 7, MARBLE)
for x, colour in ((18, "yellow"), (37, "light_blue")):
    for z in (3, 5):
        d.set(x, 5, z, f"{colour}_wool_stairs[facing=south,half=bottom]")
        d.set(x, 5, z - 1, f"{colour}_wool_slab[type=bottom]")
for x, z in ((17, 8), (38, 8)):
    d.set(x, 5, z, "decorated_pot[cracked=false,facing=north]")
for x in (24, 31):
    d.box(x, 5, 9, x, 7, 9, "trim_wall")
    d.set(x, 8, 9, LAMP)
# The spring in the street below it: whoever could not pay drank here
d.clear(23, 1, 1, 32, 3, 2)
for x in range(23, 33):
    d.set(x, 0, 2, "foundation")
    d.set(x, 1, 2, "water" if 23 < x < 32 else "trim")
    d.set(x, 1, 1, "trim" if 23 < x < 32 else "accent")
    d.box(x, 2, 3, x, 3, 3, "blue_terracotta" if x % 3 else "yellow_terracotta")
    d.set(x, 1, 3, "foundation")
    d.set(x, 2, 6, "foundation") if d.get(x, 2, 6) is None else None
for z in (1, 2):
    d.set(23, 3, z, stairs("trim", "west", top=True))
    d.set(32, 3, z, stairs("trim", "east", top=True))
for x in (25, 28, 30):
    d.set(x, 2, 2, "tripwire_hook[attached=false,facing=north]")
for x in (17, 20, 35, 38):
    d.box(x, 1, 0, x, 3, 0, "accent")
    d.set(x, 4, 0, "trim")
d.box(21, 0, 0, 34, 0, 0, "paving_2")

# ------------------------------------------------------------------------------------------------ Below

BRICK = "bricks"
for x, z in disc(HOT, 5.9):                                          # The space under the hot floor, on little pillars
    d.set(x, 0, z, "light_gray_concrete" if (x * 5 + z * 3) % 7 else "gray_concrete")
    pillar = x % 3 == 0 and z % 3 == 0
    for y in (1, 2, 3):
        if pillar:
            d.set(x, y, z, BRICK)
        else:
            d.blocks.pop((x, y, z), None)
for x, z in disc(HOT, 7.1, 5.9):
    for y in (1, 2, 3):
        if (x, z) in BASE and (x, z) not in RIM:
            d.set(x, y, z, BRICK)
# The keeper's stair, from the end of the massage corridor
d.box(5, 0, 26, 6, 0, 33, "cobbles")
d.clear(5, 1, 26, 6, 3, 29)
d.flight(5, 1, 30, "south", 4, width=1, material="cobblestone", under="foundation")
d.flight(6, 1, 30, "south", 4, width=1, material="cobblestone", under="foundation")
d.set(7, 5, 31, "wood_fence")
d.set(7, 5, 32, "wood_fence")
d.set(5, 5, 36, "barrel[facing=north]")
d.set(5, 6, 36, "white_wool")
d.set(7, 5, 36, "cauldron")
# The furnace: a pit with a great copper boiler, and a ledge round it at the height of the street
for x, z in disc(STEAM, 5.25):
    r = far(x, z, STEAM)
    pit = r <= 3.75
    for y in range(-2 if pit else 1, 4):
        if y <= 0:
            d.set(x, y, z, "air")
        else:
            d.blocks.pop((x, y, z), None)
    if pit:
        d.set(x, -3, z, "polished_blackstone" if (x + z) % 3 else "blackstone")
    else:
        d.box(x, -3, z, x, 0, z, "foundation")
        if 4.3 > r:
            d.set(x, 0, z, "trim")
for x, z in disc(STEAM, 6.2, 5.25):
    for y in (1, 2, 3):
        if (x, z) not in RIM and d.get(x, y, z):
            d.set(x, y, z, BRICK)
BOILER = (10.5, 8)
for x, z in disc(BOILER, 1.9):
    d.box(x, -2, z, x, 1, z, "waxed_weathered_cut_copper" if (x + z) % 2 else "waxed_exposed_cut_copper")
    if far(x, z, BOILER) < 1.2:
        d.set(x, 2, z, "waxed_exposed_cut_copper_slab[type=bottom]")
for x in (10, 11):
    d.set(x, -2, 9, "furnace[facing=south,lit=false]")
    d.set(x, -1, 9, "waxed_copper_trapdoor[facing=south,half=bottom,open=true]")
    d.box(x, 2, 8, x, 3, 8, "waxed_copper_block")
d.box(9, 1, 6, 9, 3, 6, "waxed_copper_block") if d.get(9, 1, 6) is None else None
d.box(12, -1, 8, 13, -1, 8, "waxed_copper_block")
d.box(13, -1, 8, 13, 3, 8, "waxed_copper_block")
for i in range(3):                                                   # Out of the pit
    d.set(12, -2 + i, 10 + i, stairs("cobblestone", "south"))
    d.box(12, -3, 10 + i, 12, -3 + i, 10 + i, "foundation")
    d.set(13, -2 + i, 10 + i, stairs("cobblestone", "south")) if far(13, 10 + i, STEAM) <= 3.75 else None
for x, z in ((7, 9), (7, 10), (7, 8), (8, 11), (8, 7)):              # The last of the coal
    d.set(x, -2, z, "coal_block" if z != 8 else "coal_block")
d.set(7, -1, 9, "coal_block")
d.set(8, -2, 10, "gravel")
d.bed(6, 1, 11, "north", "gray")                                     # The stoker slept beside his fire
d.set(7, 1, 12, "barrel[facing=up]")
d.set(7, 2, 12, candles("white", 1))
d.loot(14, 1, 11, "tools", "west")
d.set(15, 1, 10, "crafting_table")
d.set(14, 1, 12, "barrel[facing=up]")
d.clear(10, 1, 14, 11, 3, 16)                                        # To the space under the floor
d.box(10, 0, 14, 11, 0, 16, "cobbles")
for x in (10, 11):
    d.set(x, 3, 15, "trim")
d.clear(10, 1, 2, 11, 3, 5)                                          # The coalmen's door
d.box(9, 1, 3, 9, 3, 3, "accent")
d.box(12, 1, 3, 12, 3, 3, "accent")
d.box(10, 3, 3, 11, 3, 3, "trim")
d.box(9, 0, 0, 12, 0, 5, "cobbles")
d.box(10, 0, 3, 11, 0, 5, "cobbles")
d.door(10, 1, 4, "south", hinge="left", open=True)
d.door(11, 1, 4, "south", hinge="right")
d.box(10, 3, 4, 11, 3, 4, "wood")

# ---- What the baths were built upon

GROTTO = 6.15
ROCK = ("tuff", "calcite", "dripstone_block", "stone", "tuff", "calcite")
for x, z in disc(WARM, GROTTO + 1):
    r = far(x, z, WARM)
    rough = GROTTO - 0.7 * ((x * 7 + z * 13) % 5 == 0)
    d.set(x, -4, z, ROCK[(x * 5 + z * 3 + x * z) % 6])
    for y in range(-3, 2):
        d.set(x, y, z, "air" if r <= rough - (0.8 if y == 1 else 0) else ROCK[(x * 3 + y * 5 + z * 7 + x * z) % 6])
for x, z in disc(WARM, 3.4):                                         # An older pool, with an older star in it
    r = far(x, z, WARM)
    old = "yellow_glazed_terracotta[facing=north]" if star8(x, z, WARM, 0.8) else "red_terracotta" if star8(x, z, WARM, 1.8) else "white_terracotta"
    d.set(x, -4, z, old)
    if r > 2.5:
        d.set(x, -3, z, "polished_calcite" if (x * 3 + z) % 5 else "calcite_slab[type=bottom]")
    else:
        d.set(x, -3, z, "water")
for i in range(6):                                                   # Pillars that hold nothing any more
    a = math.radians(30 + 60 * i)
    x, z = round(WARM[0] + 4.7 * math.cos(a)), round(WARM[1] + 4.7 * math.sin(a))
    high = (4, 2, 4, 1, 4, 3)[i]
    d.box(x, -3, z, x, -4 + high, z, "calcite_pillar[axis=y]")
    if high == 4:
        d.set(x, 1, z, "chiseled_quartz_block")
for x, z, block in ((24, 17, "amethyst_block"), (31, 26, "amethyst_block"), (32, 18, "sulfur"), (23, 25, "sulfur"), (32, 19, "sulfur")):
    d.set(x, -3, z, block)
d.set(24, -2, 17, "amethyst_cluster[facing=up]")
d.set(31, -2, 26, "amethyst_cluster[facing=up]")
d.set(32, -2, 18, "large_amethyst_bud[facing=up]")
for x, z in ((25, 18), (30, 24), (24, 23), (31, 20), (26, 26), (29, 17)):
    if d.get(x, 1, z) == "air" and d.get(x, 2, z):
        d.set(x, 1, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")
d.set(27, -3, 16, "polished_calcite")                                # A figure in the niche at the back, and what was laid before it
d.set(28, -3, 16, "polished_calcite")
d.set(27, -2, 16, "decorated_pot[cracked=false,facing=south]")
d.set(28, -2, 16, "decorated_pot[cracked=false,facing=south]")
d.loot(27, -3, 17, "treasure", "south")
d.set(28, -3, 17, candles("white", 3))
d.set(26, -3, 17, candles("yellow", 2))
d.set(29, -3, 17, "gold_block")
for x, z in ((19, 21), (20, 21), (19, 22), (20, 22), (18, 21), (18, 22), (17, 21), (17, 22), (16, 21), (16, 22), (15, 21), (15, 22)):   # The way down, broken through a wall
    step = max(0, x - 16)
    d.box(x, -4, z, x, -step, z, "cobbles")
    d.box(x, 1 - step, z, x, 2, z, "air") if x < 17 else d.box(x, 1 - step, z, x, 1 if x > 18 else 2, z, "air")
    if step:
        d.set(x, 1 - step, z, stairs("cobblestone", "west"))
    if step < 1:
        for y in (1, 2):
            d.blocks.pop((x, y, z), None)
for x in (21, 22):
    for z in (21, 22):
        d.set(x, -4, z, "cobbles")
        for y in (-3, -2, -1, 0):
            d.set(x, y, z, "air")
d.set(15, 1, 21, "mossy_cobblestone")
d.set(15, 2, 21, BRICK)
d.set(14, 1, 21, "brick_slab[type=bottom]")
d.set(14, 1, 20, "brick_stairs[facing=west,half=bottom]")

# ------------------------------------------------------------------------------------------------ Roofs

for x, z, colours in ((6, 34, ("orange", "yellow")), (14.5, 33.5, ("lime", "yellow")), (6, 42.5, ("white", "yellow")), (14.5, 42.5, ("red", "white")),
                      (41, 33.5, ("cyan", "yellow")), (48, 33.5, ("light_blue", "white")), (41, 42.5, ("magenta", "orange")), (48, 42.5, ("lime", "light_blue"))):
    c = (x, z)
    fill(disc(c, 3.6, 2.6), 10, 10, "trim")
    starry(c, 10, 2.9, 3.4, "roof", None, ((38, 4, 45, 1), (90, 1, 0, 1)), [each + "_stained_glass" for each in colours])
    fill(disc(c, 1.7), 9, 10, None)
# Between them: couches in the sun, a line of towels
for x, z, colour in ((11, 38, "white"), (11, 39, "yellow"), (44, 38, "light_blue"), (44, 39, "white")):
    d.set(x, 11, z, f"{colour}_wool_stairs[facing=west,half=bottom]")
    d.set(x + 1, 11, z, f"{colour}_wool_slab[type=bottom]")
for x in (5, 9):
    d.box(x, 11, 38, x, 12, 38, "wood_fence")
d.box(5, 13, 38, 9, 13, 38, "iron_chain[axis=x]")
for x, colour in ((6, "white"), (7, "lime"), (8, "white")):
    d.set(x, 12, 38, colour + "_stained_glass_pane[east=true,north=false,south=false,west=true]")
d.set(49, 11, 38, "water_cauldron[level=3]")
d.set(50, 11, 38, "potted_azalea_bush")

# The chimney
for y in range(0, 36):
    wide = (2, 14, 5, 17) if y < 12 else (2, 14, 4, 16)
    for x in range(wide[0], wide[2] + 1):
        for z in range(wide[1], wide[3] + 1):
            if x == 3 and z == 15 and y > 20:
                continue
            d.set(x, y, z, "foundation" if y < 5 else "trim" if y in (12, 20, 28, 33) else "accent" if y % 8 in (5, 6) else "wall")
for x in range(1, 6):
    for z in range(13, 18):
        if (x in (1, 5) or z in (13, 17)):
            side = "east" if x == 1 else "west" if x == 5 else "south" if z == 13 else "north"
            d.set(x, 33, z, stairs("trim", side, top=True))
            d.set(x, 34, z, "trim_wall") if x in (1, 5) and z in (13, 17) else None
for x, z in ((5, 14), (5, 15), (5, 16), (5, 17), (2, 17), (3, 17), (4, 17)):
    d.set(x, 12, z, stairs("trim", "west" if x == 5 else "north"))
d.box(6, 2, 13, 7, 3, 14, "waxed_copper_block")                      # The flue comes from the boiler

# ------------------------------------------------------------------------------------------------ Round the house

for z in (31, 37, 43):                                               # Buttresses on the terrace walls
    for x, side in ((1, "east"), (54, "west")):
        d.box(x, 1, z, x, 3, z, "accent")
        d.set(x, 1, z, "foundation")
        d.set(x, F, z, stairs("trim", side))
PLANTS = ("allium", "short_grass", "white_tulip", "fern", "allium", "short_grass", "blue_orchid", "bush")


def cypress(x, z, high):
    d.box(x, 1, z, x, 2, z, "wood_log[axis=y]")
    for y in range(2, high + 1):
        for dx, dz in [(0, 0)] + (list(SIDES.values()) if 2 < y < high - 1 else []):
            if 0 <= x + dx < 56 and 0 <= z + dz < 56 and d.get(x + dx, y, z + dz) is None:
                d.set(x + dx, y, z + dz, "wood_leaves[persistent=true]")


# The forecourt: two still pools to cool one's feet in, benches, cypresses
d.box(0, 0, 54, 55, 0, 55, "paving")
d.box(18, 0, 49, 37, 0, 49, "foundation")
for x1 in (3, 40):
    x2 = x1 + 12
    d.box(x1 - 2, 0, 49, x2 + 2, 0, 54, lambda x, y, z: "paving_2" if (x + z) % 5 == 0 else "paving")
    for x in range(x1 + 1, x2):
        for z in range(51, 54):
            edge = x in (x1 + 1, x2 - 1) or z in (51, 53)
            d.set(x, 0, z, "trim" if edge else "water")
            if not edge:
                d.set(x, -1, z, "light_blue_terracotta" if x % 3 else "yellow_terracotta")
    d.set((x1 + x2) // 2, 0, 52, "trim")
    d.set((x1 + x2) // 2, 1, 52, "decorated_pot[cracked=false,facing=south]")
for x in (2, 16, 39, 53):
    d.box(x - 1, 0, 51, x + 1, 0, 53, "trim")
    d.set(x, 0, 52, "grass")
    cypress(x, 52, 9 if x in (16, 39) else 7)
for x in (22, 33):
    d.set(x, 1, 55, "trim")
    d.set(x, 2, 55, "trim_wall")
    d.set(x, 3, 55, LAMP)
# Hedges and beds along the sides, a path to the coalmen's door
for x in range(56):
    for z in range(0, 49):
        if (x, z) in BASE or d.get(x, 1, z) is not None or d.get(x, 0, z) != "grass":
            continue
        near = any((x + a, z + b) in BASE for a in (-1, 0, 1) for b in (-1, 0, 1))
        if x in (0, 55):
            d.set(x, 0, z, "paving")
        elif near and (x * 3 + z * 7) % 5:
            d.set(x, 1, z, PLANTS[(x * 5 + z * 3) % 8])
        elif not near and z < 9:
            d.set(x, 0, z, "cobbles" if x < 16 else "grass")
for x, z in ((3, 2), (4, 2), (3, 1), (4, 1), (5, 1), (3, 3)):        # Coal, for a winter that nobody stayed to see
    d.set(x, 1, z, "coal_block")
d.set(3, 2, 2, "coal_block")
d.set(4, 2, 1, "coal_block")
d.set(7, 1, 1, "barrel[facing=up]")
for x, z in ((51, 3), (52, 6), (3, 10)):
    if d.get(x, 1, z) is None or d.get(x, 1, z) in PLANTS:
        cypress(x, z, 8)
for x in range(48, 54):
    for z in range(1, 6):
        if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass" and (x + z) % 3:
            d.set(x, 1, z, PLANTS[(x + z * 3) % 8])

d.save()
