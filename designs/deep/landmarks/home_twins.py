import math

from homely import *
from kit import Design

# Two towers that wind around each other and never touch, but for their bridges. One ends in a point of glass, the other in fingers
# that hold a crystal.
S = 15
d = Design("home_twins", "Twin towers", type="home", size=S, world="deep")
# Where the middle of the second tower has moved, seen from the middle of the plot, from this layer up. The first one stands opposite
PATH = [(1, 4, 0), (4, 4, 1), (7, 4, 2), (9, 3, 3), (12, 2, 4), (14, 1, 4), (17, 0, 4), (20, -1, 4), (22, -2, 4), (24, -2, 3)]
RING = [(0, -3), (1, -3), (2, -2), (3, -1), (3, 0), (3, 1), (2, 2), (1, 3), (0, 3), (-1, 3), (-2, 2), (-3, 1), (-3, 0), (-3, -1), (-2, -2), (-1, -3)]


def centre(tower, y):
    x, z = [(x, z) for low, x, z in PATH if low <= y][-1]
    return (7 + x, 7 - z) if tower else (7 - x, 7 + z)


def disc(tower, y):
    """How far the tower reaches from its middle on this layer."""
    if tower:
        return 3.3 if y <= 19 else 0
    return 3.3 if y <= 22 else 2.5 if y <= 24 else 1.5 if y <= 26 else .5 if y <= 27 else 0


def strand(tower, x, y, z):
    """Two ribbons of glass wind up each tower beside a rib of metal: 0 for the rib, 1 to 7 for what follows it around the tower."""
    cx, cz = centre(tower, y)
    i = min(range(16), key=lambda i: math.dist(RING[i], (x - cx, z - cz)))
    return (i + (y // 2 if tower else -(y // 2)) + 3) % 8


ground(d, lambda x, z, r: "grass" if r > 8.3 else "paving_2" if 6.2 < r < 7.2 else "paving")
GLASS = ("cyan_stained_glass", "purple_stained_glass")
bodies, rooms = [], []
for tower in (0, 1):
    body = {(x, y, z) for y in range(1, 29) for x in range(S) for z in range(S)
            if disc(tower, y) and math.dist((x, z), centre(tower, y)) <= disc(tower, y)}
    hollow = {(x, y, z) for x, y, z in body if all((x + a, y, z + b) in body for a, b in SIDES.values()) and (x, y + 1, z) in body and (y == 1 or (x, y - 1, z) in body)}
    for x, y, z in body - hollow:
        s = strand(tower, x, y, z)
        glass = s in (1, 2, 3) if tower else s in (5, 6, 7)
        if disc(tower, y) < 3:
            glass = s != 0
        d.set(x, y, z, "roof" if s == 0 else GLASS[tower] if glass and (tower == 0 or y < 19) else "wall")
    for x, y, z in hollow:
        if y in (5, 10, 15) or not tower and y == 20:
            d.set(x, y, z, "floor")
        if y == 1:
            d.set(x, 0, z, "floor")
    bodies.append(body)
    rooms.append(hollow)

# ---- The way in, and the bridges
for x in (2, 3, 4):
    d.clear(x, 1, 10, x, 3, 10)
    d.clear(x + 7, 1, 10, x + 8, 3, 10)
for x in range(S):
    for z in range(S):
        if abs(x + z - 14) <= 2 and 5 <= x <= 9:
            wide = abs(x + z - 14) <= 1
            if (x, 10, z) not in bodies[0] | bodies[1]:
                d.set(x, 10, z, "trim" if wide else "waxed_copper_grate")
                if not wide:
                    d.set(x, 11, z, "waxed_copper_bars")
            elif wide:
                d.clear(x, 11, z, x, 13, z)
for x in (6, 7, 8):
    d.set(x, 15, 7, "trim")
    for z in (6, 7, 8):
        d.clear(x, 16, z, x, 18, z)
    d.set(x, 20, 7, "trim")
    d.clear(x, 21, 8, x, 22, 8)
d.set(5, 15, 7, "waxed_copper_grate")
d.set(9, 15, 7, "waxed_copper_grate")

# ---- The fingers and their crystal
for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    d.box(7 + 2 * a, 20, 3 + 2 * b, 7 + 2 * a, 22, 3 + 2 * b, "roof")
    d.set(7 + 2 * a, 23, 3 + 2 * b, stairs("roof", "west" if a > 0 else "east"))
    d.set(7 + a, 23, 3 + b, slab("roof", top=True))
d.set(7, 20, 3, "waxed_chiseled_copper")
for y in (21, 22):
    d.set(7, y, 3, "amethyst_block")
    for side, (a, b) in SIDES.items():
        d.set(7 + a, y, 3 + b, f"amethyst_cluster[facing={side}]")
d.set(7, 23, 3, "amethyst_cluster[facing=up]")
x, z = centre(0, 27)
d.set(x, 28, z, "amethyst_cluster[facing=up]")

# ---- Stairs from floor to floor
for y, x, z in ((1, 1, 7), (6, 2, 9), (11, 4, 11), (16, 6, 11), (1, 12, 6), (6, 11, 4), (11, 9, 2)):
    d.clear(x, y + 4, z, x + 1, y + 4, z + 1)
    winding(d, x, y, z, 5, start=1)

before = dict(d.blocks)
# ---- The first tower. The hall, with the table
for x in (3, 4):
    d.set(x, 1, 6, slab("waxed_cut_copper", top=True))
    seat(d, x, 1, 5, "south", "warped")
d.set(4, 2, 6, "decorated_pot[facing=south]")
crystal(d, 5, 1, 7)
d.set(5, 1, 6, "barrel[facing=up]")
shelf(d, 5, 3, 8, "west")
# The kitchen
for x, z, block in ((2, 6, "water_cauldron[level=3]"), (3, 6, "waxed_cut_copper"), (4, 6, "smoker[facing=south]"), (5, 7, "waxed_cut_copper"), (5, 8, "crafter[orientation=west_up]"), (5, 9, "barrel[facing=up]")):
    d.set(x, 6, z, block)
d.set(5, 7, 8, "decorated_pot[facing=west]")
d.set(3, 9, 8, GLOW)
# The workshop, where a crystal is being cut
d.set(3, 11, 11, "waxed_copper_grate")
d.set(3, 12, 11, "amethyst_block")
d.set(3, 13, 11, "amethyst_cluster[facing=up]")
d.set(6, 11, 10, "stonecutter[facing=west]")
d.set(6, 11, 11, "grindstone[face=floor,facing=west]")
d.set(2, 11, 11, "budding_amethyst")
d.loot(3, 11, 12, "workshop", "north")
d.set(7, 14, 10, "sea_lantern")
# Where they slept
d.bed(8, 16, 11, "south", "cyan")
d.set(8, 16, 10, "waxed_chiseled_copper")
d.set(8, 17, 10, "white_candle[candles=3,lit=false]")
books(d, 5, 16, 13, "north")
books(d, 6, 16, 13, "north", (1, 2, 4))
d.set(7, 16, 13, "waxed_chiseled_copper")
d.set(7, 17, 13, GLOW)
# Under the point: a glass to look at the stars, and a seat for it
d.set(9, 21, 11, "lodestone")
d.set(9, 22, 11, "waxed_lightning_rod[facing=up]")
seat(d, 9, 21, 12, "north", "warped")
d.set(10, 21, 11, "cartography_table")
d.set(10, 21, 10, "lectern[facing=west]")
d.loot(9, 21, 13, "home", "north")
d.set(9, 24, 11, GLOW)

# ---- The second tower. The bath
for x in range(9, 12):
    for z in range(5, 8):
        if (x, 1, z) in rooms[1]:
            d.set(x, 0, z, "sea_lantern" if (x, z) == (10, 6) else "light_blue_concrete")
for x in (9, 10, 11):
    d.set(x, 1, 8, slab("trim"))
d.set(11, 1, 5, "waxed_copper_block")
d.set(11, 2, 5, "waxed_lightning_rod[facing=west]")
flap(d, 9, 1, 9 - 1, "south")
d.set(13, 1, 8, "white_wool")
# The child's room
d.bed(9, 6, 6, "south", "magenta")
golem(d, 10, 6, 8, "north")
d.set(11, 6, 8, "yellow_wool")
d.set(11, 6, 7, "cyan_wool")
d.set(12, 6, 8, "magenta_wool")
d.set(10, 6, 4, "sniffer_egg")
d.set(9, 6, 5, "waxed_chiseled_copper")
d.set(9, 7, 5, GLOW)
# Books and a harp
d.set(8, 11, 3, "waxed_copper_block")
for y in (12, 13):
    d.set(8, y, 3, "waxed_copper_chain[axis=y]")
d.set(8, 11, 4, "waxed_copper_block")
d.set(8, 12, 4, "waxed_copper_chain[axis=y]")
d.set(8, 13, 4, slab("waxed_cut_copper"))
seat(d, 9, 11, 4, "west", "warped")
books(d, 12, 11, 3, "west")
books(d, 10, 11, 6, "north", (0, 3, 4))
d.set(10, 14, 4, "sea_lantern")
# A room full of green
for x, y, z in rooms[1]:
    if y == 16 and d.get(x, 15, z) == "floor":
        d.set(x, 15, z, "moss_block")
for x, z, plant in ((6, 2, "azalea"), (6, 4, "flowering_azalea"), (8, 5, "azalea")):
    d.set(x, 16, z, plant)
d.set(6, 16, 3, "cherry_log[axis=y]")
d.set(6, 17, 3, "cherry_log[axis=y]")
for x, z in ((6, 2), (6, 3), (6, 4), (5, 3), (7, 2)):
    d.set(x, 18, z, leaves("cherry"))
seat(d, 8, 16, 1, "south", "waxed_cut_copper")
seat(d, 7, 16, 1, "south", "waxed_cut_copper")
d.set(7, 18, 3, GLOW)
# Whatever stuck out into the wall goes back
for at, block in list(d.blocks.items()):
    if block != before.get(at) and at in bodies[0] | bodies[1] and at not in rooms[0] | rooms[1] and at in before and at[1] > 0:
        print("in the wall", at, block)
        d.set(*at, before[at])
d.save()
