"""Where the station explained itself: a round hall with a small cooling tower for a crown, and an atom hanging in it.

  Middle   the hall with the great model; a ramp winds up its west side to the gallery; stairs at the back go on to the viewing deck on the roof
  West     a cinema that slopes down into the ground, its projection room, and a corner for school classes, full of things to turn
  East     the café with its terrace to the north, where the towers stand, and the shop
  Outside  playground with a slide shaped like a cooling tower, three rising bars as high as a house
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, log, slab, stairs
from power_small_kit import BARS, BLACK, BLUE, GLASS, GREY, LAMP, PALE, STEEL, WHITE, chain, checker, disc, face, lamp_post, sign, trap, window

d = Design("visitor_centre", "Visitor centre", size=41, world="site", entrance=20)
CX, CZ, R = 20, 17, 12.5
GALLERY, ROOF = 6, 12
LEAVES = "wood_leaves[persistent=true]"
TEAL = "dark_prismarine"


def polar(r1, r2):
    """Columns between two distances from the middle of the hall: x, z, distance, angle. 0 is east, 90 south, 180 west, 270 north."""
    for x in range(41):
        for z in range(41):
            r = math.hypot(x - CX, z - CZ)
            if r1 < r <= r2:
                yield x, z, r, math.degrees(math.atan2(z - CZ, x - CX)) % 360


def spot(angle, r):
    return round(CX + r * math.cos(math.radians(angle))), round(CZ + r * math.sin(math.radians(angle)))


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 40, 0, 40, "grass")
for x, z, r, a in polar(0, 15.5):
    d.set(x, 0, z, "paving")
d.box(14, 0, 29, 26, 0, 40, checker("paving", "paving_2", 2))
d.box(0, 0, 30, 40, 0, 30, "paving")
d.box(25, 0, 0, 40, 0, 6, checker("paving_2", "paving", 1)), d.box(0, 0, 0, 0, 0, 30, "paving"), d.box(0, 0, 0, 25, 0, 0, "paving")

# ------------------------------------------------------------------------------------------------ West wing: cinema, foyer, class room

def hull(x1, z1, x2, z2, top, block="wall"):
    """A plain volume with a plinth, corner piers, a cornice and a flat roof. Hollow."""
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.box(x1, 1, z1, x2, top, z2, lambda x, y, z: None if x1 < x < x2 and z1 < z < z2 else "foundation" if y == 1 else "accent" if x in (x1, x2) and z in (z1, z2) else block)
    d.box(x1, top + 1, z1, x2, top + 1, z2, lambda x, y, z: "flat_roof" if x1 < x < x2 and z1 < z < z2 else "trim")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                d.set(x, top + 2, z, slab("trim"))


hull(0, 1, 9, 16, 7)                                        # cinema
hull(0, 16, 9, 21, 8)                                       # foyer, projection room above
hull(0, 21, 9, 29, 5)                                       # class room
hull(29, 6, 40, 15, 5)                                      # café
hull(29, 15, 40, 19, 5)                                     # passage
hull(29, 19, 40, 28, 5)                                     # shop

# the cinema's outer walls: tall dark ribs, like a curtain
for z in range(2, 16, 2):
    d.box(0, 2, z, 0, 7, z, TEAL if z % 4 else WHITE)
for x in range(1, 9, 2):
    d.box(x, 2, 1, x, 7, 1, TEAL if x % 4 == 1 else WHITE)

# inside it slopes down to the screen
def slope(z):
    """Height of the floor in halves of a block, 0 where one comes in."""
    return -((15 - z) // 2)


for z in range(2, 16):
    h = slope(z)
    y = math.floor(h / 2)
    for x in range(1, 9):
        aisle = x in (1, 8)
        d.box(x, y - 1, z, x, y, z, GREY)
        d.box(x, y + 1, z, x, 6, z, "air")
        if h % 2:
            d.set(x, y + 1, z, slab("polished_blackstone" if aisle else "smooth_stone"))
        elif aisle:
            d.set(x, y, z, BLACK)
        if not aisle and z in (6, 8, 10, 12) and not (x, z) == (5, 10):
            d.set(x, y + 1, z, stairs(TEAL, "south"))
            if h % 2:
                d.set(x, y, z, GREY)
for z in range(1, 17):                                      # dark walls and a low dark ceiling
    d.box(1, 7, z, 8, 7, z, BLACK) if 1 < z < 16 else None
for z in range(2, 16):
    for x in (0, 9):
        d.box(x, math.floor(slope(z) / 2), z, x, 0, z, GREY)
        d.box(x, 1, z, x, 6, z, "gray_wool") if x == 9 else None
d.box(1, -5, 1, 8, 0, 1, GREY)
d.box(1, -2, 2, 8, 6, 2, BLACK), d.box(2, -1, 2, 7, 5, 2, "white_wool")
d.box(1, -3, 3, 1, 5, 3, "red_wool"), d.box(8, -3, 3, 8, 5, 3, "red_wool")          # its curtain, drawn back
for z in (6, 10, 14):
    d.set(4, 7, z, LAMP), d.set(0, 2, z, LAMP)
d.box(1, 1, 16, 8, 6, 16, BLACK), d.door(4, 1, 16, "north", "dark_oak"), d.door(5, 1, 16, "north", "dark_oak", "right"), d.set(4, 5, 16, GLASS), d.set(5, 5, 16, GLASS)
d.set(8, 1, 15, "composter")

for z in range(3, 16):                                      # the long wall is lined too, with small lamps along it
    d.box(1, math.floor(slope(z) / 2) + 1, z, 1, 6, z, "gray_wool") if z > 3 else None
    d.set(1, math.floor(slope(z) / 2) + 2, z, LAMP) if z in (6, 10, 14) else None
# foyer: tickets, sweets, and a ladder to the projector
d.box(1, 0, 17, 8, 0, 20, checker("red_wool", "red_terracotta"))
d.box(1, 4, 17, 8, 4, 20, WHITE)
d.box(1, 1, 18, 1, 1, 20, stairs("dark_oak", "west", True)), d.set(1, 2, 18, "cake"), d.set(1, 2, 20, "flower_pot"), d.set(2, 1, 20, None)
d.box(1, 1, 17, 1, 2, 17, "red_concrete"), d.set(4, 4, 18, LAMP), d.set(7, 4, 18, LAMP)
window(d, "west", 0, 18, 19, 2, 3, every=9)
d.box(7, 1, 20, 7, 4, 20, "ladder[facing=north]"), d.set(6, 1, 20, None)
d.dig(1, 0, 17, 1, 0, 17) if False else None
d.box(1, 5, 17, 8, 8, 20, "air"), d.clear(1, 5, 17, 8, 8, 20)
d.set(4, 5, 17, STEEL), d.set(4, 5, 18, BLACK), d.set(5, 5, 17, STEEL), d.set(5, 5, 18, BLACK), d.set(4, 6, 18, "grindstone[face=floor,facing=east]"), d.set(5, 6, 18, "grindstone[face=floor,facing=east]")
d.box(1, 5, 17, 2, 6, 17, "bookshelf"), d.loot(1, 5, 19, "books", "east"), d.set(1, 5, 20, "barrel[facing=up]"), d.set(3, 5, 20, stairs("dark_oak", "south")), d.set(4, 8, 19, LAMP)
window(d, "west", 0, 18, 19, 6, 7, every=9)

for x, c in ((2, "orange"), (4, "cyan")):                    # two posters
    d.box(x, 1, 20, x + 1, 3, 20, BLACK), d.box(x, 2, 20, x, 3, 20, c + "_glazed_terracotta"), d.box(x + 1, 2, 20, x + 1, 3, 20, c + "_concrete")
# class room: small tables, and along the walls what can be turned and pulled. The levers sit on lamps and light them
d.box(1, 0, 22, 8, 0, 28, lambda x, y, z: ("yellow_terracotta", "light_blue_terracotta", "lime_terracotta", "white_terracotta")[(x // 2 + z // 2 * 2 + z // 2 // 2) % 4])
window(d, "south", 29, 2, 7, 2, 4, every=9), window(d, "west", 0, 23, 27, 2, 4, every=9)
d.box(1, 1, 21, 8, 4, 21, WHITE), d.box(2, 2, 21, 4, 3, 21, "green_terracotta"), d.clear(6, 1, 21, 6, 2, 21), d.set(6, 1, 21, "air"), d.clear(6, 1, 21, 6, 2, 21)
for x, z, c in ((2, 24, "yellow"), (5, 24, "light_blue"), (2, 27, "lime"), (5, 27, "orange")):
    d.set(x, 1, z, "wood_fence"), d.set(x, 2, z, c + "_carpet"), d.set(x + 1, 1, z, stairs("wood", "east")), d.set(x, 1, z - 1, stairs("wood", "north"))
for z, h in ((23, 1), (24, 2), (25, 1)):
    d.set(8, 1, z, STEEL), d.set(8, 2, z, LAMP)
    d.set(8, 3, z, "lever[face=floor,facing=west]")
d.set(8, 1, 27, BLUE), d.set(8, 2, 27, "grindstone[face=floor,facing=south]"), d.set(8, 1, 28, BLUE), d.set(8, 2, 28, "grindstone[face=floor,facing=south]")
d.set(1, 1, 22, "note_block"), d.set(1, 2, 22, "lever[face=floor,facing=south]"), d.set(1, 1, 28, "bookshelf"), d.set(1, 2, 28, "potted_cactus")
d.set(3, 5, 25, None), d.set(3, 6, 25, LAMP), d.set(6, 6, 25, LAMP)
d.box(3, 7, 23, 6, 8, 23, GLASS), d.box(2, 7, 23, 2, 8, 23, "accent"), d.box(7, 7, 23, 7, 8, 23, "accent")

# ------------------------------------------------------------------------------------------------ East wing: café, passage, shop

d.box(30, 0, 7, 39, 0, 14, checker(WHITE, "light_blue_terracotta")), d.box(30, 0, 16, 39, 0, 18, "smooth_stone"), d.box(30, 0, 20, 39, 0, 27, "wood")
window(d, "north", 6, 30, 33, 1, 4, sill=False), window(d, "north", 6, 36, 39, 1, 4, sill=False), window(d, "east", 40, 8, 10, 2, 4, every=9)
d.box(34, 1, 6, 35, 4, 6, "accent"), d.clear(34, 1, 6, 35, 3, 6), d.door(34, 1, 6, "south", "dark_oak"), d.door(35, 1, 6, "south", "dark_oak", "right"), d.box(34, 3, 6, 35, 3, 6, GLASS)
d.box(36, 1, 15, 39, 4, 15, WHITE), d.box(30, 1, 15, 35, 4, 15, WHITE), d.clear(34, 1, 15, 35, 2, 15)
d.box(36, 1, 12, 39, 1, 12, stairs("dark_oak", "south", True)), d.set(36, 1, 12, None), d.clear(36, 1, 12, 36, 1, 12)          # counter, and the kitchen behind it
d.set(37, 2, 12, "cake"), d.set(38, 2, 12, "flower_pot"), d.set(39, 2, 12, "brewing_stand")
d.set(37, 1, 14, "furnace[facing=north]"), d.set(38, 1, 14, "smoker[facing=north]"), d.loot(39, 1, 14, "kitchen", "north"), d.set(39, 1, 13, "water_cauldron[level=3]")
d.box(37, 3, 14, 39, 3, 14, slab("dark_oak", True))
for x, z in ((31, 9), (34, 9), (37, 9), (32, 13)):
    d.set(x, 1, z, "wood_fence"), d.set(x, 2, z, "white_carpet"), d.set(x - 1, 1, z, stairs("wood", "west")), d.set(x + 1, 1, z, stairs("wood", "east"))
for x in (32, 37):
    for z in (9, 23):
        d.set(x, 6, z, LAMP)
# terrace
for x, z in ((27, 3), (31, 3), (38, 3)):
    d.set(x, 1, z, "wood_fence"), d.box(x, 2, z, x, 3, z, "wood_fence"), d.box(x - 1, 4, z - 1, x + 1, 4, z + 1, lambda X, y, Z, x=x, z=z: "light_blue_wool" if (X - x + Z - z) % 2 else "white_wool")
    d.set(x - 1, 1, z, stairs("wood", "west")), d.set(x + 1, 1, z, stairs("wood", "east"))
for x in range(25, 41):
    d.set(x, 1, 0, "trim" if x % 5 == 0 else BARS)
d.box(40, 1, 1, 40, 1, 5, BARS), d.set(25, 1, 1, LEAVES), d.set(34, 1, 1, LEAVES), d.set(35, 1, 1, LEAVES), d.set(40, 1, 5, "trim")
# passage
d.clear(40, 1, 16, 40, 3, 18), d.box(40, 1, 16, 40, 4, 16, "accent"), d.box(40, 1, 18, 40, 4, 18, "accent"), d.door(40, 1, 17, "west", "dark_oak"), d.set(40, 3, 17, LAMP)
d.box(30, 1, 19, 39, 4, 19, WHITE), d.clear(34, 1, 19, 35, 2, 19), d.set(37, 6, 17, LAMP), d.set(34, 6, 17, LAMP), d.set(39, 1, 18, "potted_fern")
d.box(37, 1, 16, 38, 1, 16, stairs("wood", "north"))
# shop: shelves of toy towers, hats, books, and a till
window(d, "south", 28, 33, 38, 2, 4, every=9), window(d, "east", 40, 21, 26, 2, 4, every=9)
d.box(39, 1, 20, 39, 1, 26, "barrel[facing=west]"), d.box(36, 1, 20, 38, 1, 20, "bookshelf"), d.box(36, 2, 20, 38, 2, 20, "bookshelf")
for i, z in enumerate(range(21, 27)):
    d.set(39, 2, z, ("white_candle[candles=3]", "flower_pot", "light_blue_candle[candles=2]", "decorated_pot", "white_candle[candles=4]", "flower_pot")[i])
d.box(33, 1, 23, 36, 1, 23, WHITE), d.set(33, 2, 23, "quartz_block"), d.set(34, 2, 23, "light_blue_carpet"), d.set(35, 2, 23, "diorite_wall"), d.set(36, 2, 23, "diorite_wall")
d.box(35, 1, 26, 36, 1, 26, stairs("dark_oak", "north", True)), d.set(36, 2, 26, BLACK), d.loot(37, 1, 27, "shop", "north")

d.box(30, 1, 27, 32, 1, 27, "barrel[facing=north]"), d.box(30, 2, 27, 32, 2, 27, slab("wood", True))
for x, block in ((30, "diorite_wall"), (31, "light_blue_candle[candles=4]"), (32, "diorite_wall")):
    d.set(x, 3, 27, block)

# ------------------------------------------------------------------------------------------------ The round hall

for x, z, r, a in polar(-1, 11.5):
    d.clear(x, 1, z, x, 12, z)
    ring = int(r)
    d.set(x, 0, z, BLUE if ring == 7 else WHITE if ring in (5, 6) else "smooth_stone" if (int(a / 15) + ring) % 2 else PALE)
DOORS = {90: 1.6, 180: 1.1, 0: 1.1, 270: .6}                 # where one goes in and out, and half the width
for x, z, r, a in polar(11.5, R):
    d.clear(x, 1, z, x, 14, z)
    fin = min(a % 15, 15 - a % 15) < 2.4
    wing = x < 10 and z < 30 or x > 29 and z > 5
    d.set(x, 0, z, "foundation")
    for y in range(1, ROOF):
        glass = 2 <= y <= 4 or 7 <= y <= 10
        # Against the wings the wall is closed below and has windows above
        d.set(x, y, z, "foundation" if y == 1 else "accent" if fin else WHITE if wing and y < 8 and x < 20 or wing and y < 7 else GLASS if glass else BLUE if y == 5 else "trim" if y in (6, 11) else "wall")
for x, z, r, a in polar(R, 13.6):
    fin = min(a % 15, 15 - a % 15) < 2.9
    if fin and not (x < 10 and z < 30 or x > 28 and z > 5) and not 84 < a < 96:
        d.box(x, 1, z, x, ROOF - 1, z, lambda x, y, z: "foundation" if y < 2 else "trim")
# roof, with a brim
for x, z, r, a in polar(5.4, 14.6):
    d.set(x, ROOF, z, "trim" if r > 12.5 or r < 6.6 else "flat_roof")
    if r > 13.6:
        d.set(x, ROOF, z, slab("trim", True))
    elif r > 12.6:
        d.set(x, ROOF + 1, z, BARS if (int(a) % 15) > 3 else "trim")
    if 6.6 < r <= 12.5 and (x + z) % 2 == 0 and False:
        d.set(x, ROOF, z, "paving")
for x, z, r, a in polar(10, 12.6):
    d.set(x, ROOF, z, "wood")                                # a boardwalk round the edge

# the ramp: it starts left of the entrance, passes over the door to the cinema, and ends on the gallery
FROM, TO = 108, 218


def ramp(a):
    return min(12, max(1, math.ceil(12 * (a - FROM) / (TO - FROM))))


for x, z, r, a in polar(6.9, 11.5):
    if not FROM < a < TO:
        d.set(x, GALLERY, z, "smooth_stone" if r > 8 else WHITE)
        if r < 7.9:
            d.set(x, GALLERY + 1, z, GLASS)
for x, z, r, a in polar(8.9, 11.5):
    if FROM < a < TO:
        h = ramp(a)
        y = (h + 1) // 2
        if r <= 9.8:
            d.box(x, y, z, x, y + 1, z, WHITE)
            if y > 1:
                d.set(x, y - 1, z, BLUE)
        else:
            d.set(x, y, z, slab("quartz", h % 2 == 0))
            if h % 2 and y > 1 and y != 4 and y != 5:
                d.set(x, y - 1, z, slab("quartz", True))
# ends of the gallery by the ramp: a railing where the floor stops
for x, z, r, a in polar(6.9, 11.5):
    if FROM - 7 < a <= FROM:
        d.set(x, GALLERY + 1, z, GLASS)
    if TO <= a < TO + 7 and r < 9.6:
        d.set(x, GALLERY + 1, z, GLASS)
for a in (20, 50, 75, 240, 285, 310, 335):                   # pillars under the gallery
    x, z = spot(a, 7.3)
    d.box(x, 1, z, x, GALLERY - 1, z, "quartz_pillar[axis=y]")
for a in range(0, 360, 30):
    x, z = spot(a, 9.6)
    if d.get(x, GALLERY, z) == "smooth_stone":
        d.set(x, GALLERY, z, LAMP)
    d.set(x, ROOF, z, LAMP)

# doors of the hall
d.clear(18, 1, 29, 22, 4, 30), d.box(18, 1, 29, 18, 4, 29, BLUE), d.box(22, 1, 29, 22, 4, 29, BLUE), d.box(19, 4, 29, 21, 4, 29, GLASS), d.box(19, 3, 29, 21, 3, 29, GLASS)
for x, hinge in ((19, "left"), (21, "right")):
    d.door(x, 1, 29, "north", "dark_oak", hinge)
d.door(20, 1, 29, "north", "dark_oak")
for x in (8, 9):
    d.clear(x, 1, 17, x, 3, 18)
d.clear(31, 1, 16, 32, 3, 18), d.clear(29, 1, 15, 31, 3, 15) if False else None
for x in (31, 32):
    d.box(x, 4, 16, x, 4, 18, BLUE), d.box(x, 0, 16, x, 0, 18, "smooth_stone")
d.box(8, 4, 17, 8, 4, 18, BLUE), d.box(8, 0, 17, 9, 0, 18, "smooth_stone")

# ---- the crown: a cooling tower of its own, with a glass lid
def girth(y):
    return math.sqrt(4.7 ** 2 + ((y - 19) * .62) ** 2)


for y in range(ROOF, 25):
    for x, z, r, a in polar(girth(y) - .95, girth(y) + .15):
        foot = y in (13, 14)
        strut = abs((a % 30) - 15) > (11 if y == 13 else 7) if foot else False
        d.set(x, y, z, "paving" if not foot or strut else "glass")
for x, z, r, a in polar(girth(24) - 1, girth(24) + 1):
    d.set(x, 24, z, "trim" if r <= girth(24) + .15 else slab("trim", True))
for x, z, r, a in polar(-1, girth(21) - .9):
    d.set(x, 21, z, LAMP if r < 1 else STEEL if x == CX or z == CZ else "glass")
for x, z, r, a in polar(girth(17) + .1, girth(17) + 1):
    d.set(x, 17, z, BLUE) if r <= girth(17) + .5 else None

# ---- the atom
ATOM, SWING = 12, 4.6
d.box(CX, ATOM + 2, CZ, CX, 20, CZ, chain())
for k, colour in enumerate((BLUE, WHITE, "cyan_concrete")):
    spin = math.radians(60 * k + 15)
    for step in range(360):
        t = math.radians(step)
        u, v = SWING * math.cos(t), SWING * math.sin(t)
        x, y, z = u * math.cos(spin) - v * .45 * math.sin(spin), v * .89, u * math.sin(spin) + v * .45 * math.cos(spin)
        d.set(round(CX + x), round(ATOM + y), round(CZ + z), colour)
    for step in (40 + 100 * k, 220 + 100 * k):
        t = math.radians(step)
        u, v = SWING * math.cos(t), SWING * math.sin(t)
        d.set(round(CX + u * math.cos(spin) - v * .45 * math.sin(spin)), round(ATOM + v * .89), round(CZ + u * math.sin(spin) + v * .45 * math.cos(spin)), LAMP)
for x in range(-2, 3):
    for y in range(-2, 3):
        for z in range(-2, 3):
            if x * x + y * y + z * z <= 3:
                d.set(CX + x, ATOM + y, CZ + z, "red_concrete" if (x + y + z) % 2 else "light_gray_concrete")

# ---- the model of the station, on a round table
for x, z, r, a in polar(-1, 5.3):
    d.set(x, 1, z, STEEL if r > 4.3 else GREY)
    d.set(x, 2, z, slab("smooth_stone") if r > 4.4 else "light_blue_stained_glass" if z < CZ - 2 else "moss_block" if (x * 3 + z * 5) % 7 else "green_concrete")
for tx, tz in ((CX - 2, CZ + 1), (CX + 2, CZ + 1)):
    for y, wide in ((3, True), (4, False), (5, False)):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx or dz) and (wide or not (dx and dz)):
                    d.set(tx + dx, y, tz + dz, "quartz_block")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(tx + dx, 2, tz + dz, LAMP if not dx and not dz else "smooth_stone")
d.box(CX - 2, 3, CZ - 2, CX - 1, 3, CZ - 2, "calcite"), d.set(CX - 1, 4, CZ - 2, slab("quartz")), d.set(CX - 2, 4, CZ - 2, slab("quartz"))
d.box(CX, 3, CZ - 2, CX + 2, 3, CZ - 2, BLUE), d.box(CX + 3, 3, CZ - 2, CX + 3, 5, CZ - 2, "diorite_wall")
d.set(CX, 3, CZ + 4, slab("quartz")), d.set(CX + 1, 3, CZ + 4, "stone_button[face=floor,facing=north]")
d.set(CX - 3, 3, CZ - 1, "iron_bars"), d.set(CX + 3, 3, CZ + 3, "iron_bars"), d.set(CX - 3, 3, CZ + 3, "oak_sapling")
for a in (45, 135, 225, 315):                                # desks with a button and a lamp
    x, z = spot(a, 6.2)
    d.set(x, 1, z, LAMP), d.set(x, 2, z, "stone_button[face=floor,facing=north]")

# ---- what stands round the hall. Ground: reception, a cut-open reactor, a turbine wheel
d.box(24, 1, 24, 26, 1, 24, stairs("quartz", "south", True)), d.set(24, 1, 25, stairs("quartz", "east", True)), d.set(25, 2, 24, BLACK), d.set(24, 2, 24, "flower_pot"), d.set(26, 1, 25, stairs("dark_oak", "south"))
d.loot(27, 1, 24, "office", "west") if d.get(27, 1, 24) is None else None
x0, z0 = spot(318, 9.4)
for x, z in disc(x0, z0, 1.5):
    near = z > z0 and x < x0 + 1
    d.set(x, 1, z, STEEL)
    for y in (2, 3, 4):
        d.set(x, y, z, "lime_stained_glass" if (x, z) == (x0, z0) else None if near else PALE)
x0, z0 = spot(222, 9.2)
d.set(x0, 1, z0, STEEL), d.set(x0, 2, z0, "chiseled_quartz_block"), d.set(x0, 3, z0, STEEL)
for dx, dy, s in ((-1, 0, None), (1, 0, None), (0, 1, None), (0, -1, None)):
    d.set(x0 + dx, 2 + dy, z0, "waxed_cut_copper") if dy >= 0 else None
d.box(x0 - 1, 1, z0, x0 + 1, 1, z0, STEEL)
# Gallery: the mock control desk, cases with a helmet, a lamp, a fuel rod; benches
for a in (20, 32, 44):
    x, z = spot(a, 10.6)
    d.set(x, 7, z, stairs("quartz", "east", True)), d.set(x, 8, z, "lever[face=floor,facing=east]")
for a, block in ((250, "yellow_concrete"), (300, LAMP), (325, "lime_stained_glass"), (345, "waxed_copper_block")):
    x, z = spot(a, 10.4)
    d.set(x, 7, z, WHITE), d.set(x, 8, z, block), d.set(x, 9, z, slab("quartz"))
for a in (68, 84):
    x, z = spot(a, 10.6)
    d.set(x, 7, z, stairs("wood", "south"))
d.loot(*[spot(232, 10.5)[0], 7, spot(232, 10.5)[1]], "treasure", "east")

# ------------------------------------------------------------------------------------------------ The stairs at the back, up to the deck

d.clear(16, 1, 0, 24, 18, 4)
for y1, y2 in ((1, 16),):
    d.box(16, 1, 0, 24, 16, 5, lambda x, y, z: None if z == 5 and y < 13 or 16 < x < 24 and 0 < z < 5 else "foundation" if y == 1 else "accent" if x in (16, 24) and z in (0, 5) else "wall")
d.box(16, 0, 0, 24, 0, 4, "foundation"), d.box(17, 0, 1, 23, 0, 4, checker("smooth_stone", PALE))
d.clear(17, 1, 1, 23, 16, 4)
for level in (GALLERY, ROOF):
    d.box(17, level, 1, 23, level, 4, "smooth_stone")
d.box(15, 17, 0, 25, 17, 6, "trim"), d.box(17, 17, 1, 23, 17, 4, "flat_roof"), d.box(19, 18, 2, 21, 18, 3, PALE)
d.flight(17, 1, 1, "east", 6, 2, "quartz", "quartz_block"), d.flight(17, 7, 1, "east", 6, 2, "quartz", "quartz_block")
for level in (GALLERY, ROOF):
    d.box(18, level + 1, 3, 22, level + 1, 3, BARS)
d.set(17, ROOF + 1, 2, BARS), d.set(17, ROOF + 1, 3, BARS)
for x in (18, 20, 22):
    d.box(x, 3, 0, x, 15, 0, lambda x, y, z: "trim" if y % 6 == 0 else GLASS)
for y in (1, 7, 13):                                         # from the stairs to hall, gallery and deck
    d.clear(20, y, 5, 20, y + 1, 5), d.clear(20, y, 4, 20, y + 1, 6), d.box(19, y, 5, 19, y + 2, 5, BLUE), d.box(21, y, 5, 21, y + 2, 5, BLUE), d.set(20, y + 2, 5, LAMP)
d.set(20, GALLERY, 5, "smooth_stone"), d.set(20, ROOF, 5, "smooth_stone"), d.set(20, ROOF, 6, "wood")
d.clear(19, 13, 6, 21, 16, 6)
d.box(21, 1, 4, 23, 1, 4, "barrel[facing=north]"), d.loot(23, 1, 3, "tools", "west")
d.set(23, 5, 4, LAMP), d.set(17, 11, 4, LAMP), d.set(23, 16, 4, LAMP)

d.door(16, 1, 3, "east", "dark_oak"), d.set(16, 3, 3, LAMP)     # and out to the garden at the back

# telescopes that stand fast, and benches on the deck
for a in (200, 222, 240, 300, 318, 340):
    x, z = spot(a, 11.4)
    d.set(x, 13, z, "andesite_wall"), d.set(x, 14, z, "lightning_rod[facing=north]")
for a in (30, 60, 120, 150):
    x, z = spot(a, 9)
    d.box(x, 13, z, x + 1, 13, z, stairs("wood", "north"))
for a in (15, 75, 105, 165, 195, 345):
    x, z = spot(a, 13)
    d.box(x, 13, z, x, 14, z, "trim"), d.set(x, 15, z, LAMP)

# ------------------------------------------------------------------------------------------------ In front

d.box(15, 5, 30, 25, 5, 35, lambda x, y, z: WHITE if 15 < x < 25 and z < 35 else "trim"), d.box(15, 6, 30, 25, 6, 35, lambda x, y, z: slab("trim"))
for x in (16, 24):
    d.box(x, 1, 34, x, 4, 34, "trim"), d.set(x, 1, 34, "foundation")
for x in (18, 22):
    for z in (31, 33):
        d.set(x, 5, z, LAMP)
d.box(15, 6, 35, 25, 6, 35, BLUE)
for x in (15, 25):                                          # flowers at the door
    d.box(x, 1, 31, x, 1, 33, "moss_block")
    for z, f in ((31, "oxeye_daisy"), (32, "cornflower"), (33, "oxeye_daisy")):
        d.set(x, 2, z, f)
# three rising bars
d.box(28, 1, 34, 38, 1, 37, "foundation"), d.box(29, 1, 35, 37, 1, 36, LEAVES)
for i, h in enumerate((5, 8, 11)):
    d.box(29 + 3 * i + i // 3, 1, 35, 30 + 3 * i, h, 36, BLUE), d.box(29 + 3 * i, h + 1, 35, 30 + 3 * i, h + 1, 36, WHITE)
d.set(28, 2, 37, LAMP), d.set(38, 2, 37, LAMP)
# bicycle stands, benches, trees, hedges
for x in (27, 29, 31):
    d.set(x, 1, 31, BARS), d.set(x, 1, 32, BARS)
for z in (37, 39):
    d.box(13, 1, z, 13, 1, z, stairs("wood", "west")), d.box(27, 1, z, 27, 1, z, stairs("wood", "east"))
for x in range(28, 41):
    d.set(x, 1, 40, LEAVES)
d.box(40, 1, 31, 40, 1, 40, LEAVES)
d.tree(38, 1, 32, 5), d.tree(12, 1, 2, 5), d.tree(36, 1, 38, 4) if False else None
lamp_post(d, 14, 40, 5), lamp_post(d, 26, 40, 5), lamp_post(d, 26, 1, 4)

# ------------------------------------------------------------------------------------------------ The playground

d.box(1, 0, 32, 12, 0, 39, lambda x, y, z: "sand" if 6 < x < 12 and z > 34 else "lime_terracotta" if (x // 3 + z // 3) % 2 else "light_blue_terracotta")
for x in range(0, 14):
    if x not in (11, 12):
        d.set(x, 1, 31, "wood_fence")
    d.set(x, 1, 40, "wood_fence")
d.box(0, 1, 31, 0, 1, 40, "wood_fence")
SX, SZ = 4, 36
for y in range(1, 10):                                       # the cooling tower one slides out of
    r = math.sqrt(1.9 ** 2 + ((y - 6) * .42) ** 2)
    for x in range(0, 9):
        for z in range(32, 41):
            q = math.hypot(x - SX, z - SZ)
            if r - .9 < q <= r + .4 and q > 1:
                d.set(x, y, z, BLUE if y in (4, 9) else WHITE)
d.clear(SX - 1, 1, SZ - 1, SX + 1, 9, SZ + 1)
d.box(SX, 1, SZ - 1, SX, 6, SZ - 1, "wood"), d.box(SX, 1, SZ, SX, 6, SZ, "ladder[facing=south]")
for x, z in ((SX - 1, SZ - 1), (SX - 1, SZ), (SX - 1, SZ + 1), (SX, SZ + 1), (SX + 1, SZ + 1), (SX + 1, SZ), (SX + 1, SZ - 1)):
    d.set(x, 6, z, "wood")
d.clear(SX, 1, SZ + 1, SX, 2, 39)                            # one crawls in at the bottom
d.clear(SX + 2, 7, SZ, SX + 3, 8, SZ)
for i in range(6):                                           # and comes out down here
    x = SX + 2 + i
    d.set(x, 6 - i, SZ, stairs("quartz", "west")), d.clear(x, 7 - i, SZ, x, 9 - i, SZ) if i else None
    if i < 5:
        d.set(x, 5 - i, SZ, "quartz_block")
    for side in (-1, 1):
        d.box(x, max(1, 5 - i), SZ + side, x, 7 - i if i else 6, SZ + side, BLUE)
    d.box(x, 1, SZ, x, max(1, 4 - i), SZ, WHITE) if i in (2,) else None
# swings, a sandbox with a castle in it, a seesaw
d.box(8, 1, 33, 8, 4, 33, "wood_fence"), d.box(13, 1, 33, 13, 4, 33, "wood_fence"), d.box(8, 5, 33, 13, 5, 33, log("wood_beam", "x"))
for x in (10, 12):
    d.box(x, 2, 33, x, 4, 33, chain()), d.set(x, 1, 33, slab("wood", True))
d.set(9, 1, 38, "sandstone_wall"), d.set(10, 1, 38, "sandstone"), d.set(10, 2, 38, "sandstone_wall"), d.set(11, 1, 38, "sandstone_wall"), d.set(8, 1, 38, slab("sandstone"))
# ladders from the low roofs, for whoever jumped down there from the deck
d.box(10, 1, 3, 10, 8, 3, "ladder[facing=east]"), d.box(31, 1, 29, 31, 6, 29, "ladder[facing=south]"), d.box(8, 1, 30, 8, 6, 30, "ladder[facing=south]")
d.save()
