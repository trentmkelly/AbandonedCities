"""The second cooling tower, as it stood on the day the work stopped: two thirds of a curve, with the crane still in the middle."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from cooling_tower_kit import *
from kit import Design, log

d = Design("cooling_tower_2", "Unfinished cooling tower", type="cooling_tower", size=49, world="site")
WORK = 50                                # The platform on which they were pouring
PLY, PLANK = "birch_planks", "spruce"
ROD = "iron_chain[axis=y]"

d.box(0, 0, 0, 48, 0, 48, "grass")
mud = lambda x, y, z: (lambda n: "coarse_dirt" if n > -0.1 else "gravel" if n > -0.7 else None)(math.sin(x * 0.5 + z * 0.17) + math.sin(z * 0.43 - x * 0.21))
d.box(0, 0, 0, 48, 0, 48, mud)
d.box(20, 0, 41, 28, 0, 48, "cobbles")
d.box(44, 0, 26, 47, 0, 41, "cobbles")

# ---------------------------------------------------------------- The tower as far as it goes


def until(angle):
    """They poured it in sections, so the edge goes up and down in steps."""
    return WORK if 70 < angle < 110 else {0: 51, 1: 53, 2: 52, 3: 54, 4: 52, 5: 51}[int(angle // 30) % 6]


legs(d)
shell(d, FOOT, 54, until=until)
basin(d, water=False)
west = lambda x, z: x <= 26 or abs(z - C) <= 1
deck(d, water=False, built=west, grates=lambda x, z: x < 19 and z < 30)
for x in range(33, 44):                                              # Planks to the door instead of concrete
    for z in (23, 24, 25):
        d.set(x, DECK, z, "spruce_planks")
        d.set(x, DECK - 1, z, None if z == 24 else "spruce_slab[type=top]")
        if d.get(x, DECK - 1, z) is None:
            d.blocks.pop((x, DECK - 1, z), None)
riser(d, finished=False)

# Work platforms on both sides of the wall, hung from it
r = radius(WORK)
disc(d, WORK, r, r + 3.8, lambda x, y, z: "spruce_planks" if (x + z) % 5 else "spruce_slab[type=top]")
disc(d, WORK, r - 4.4, r - 1, "spruce_planks")
disc(d, WORK + 1, r + 3.0, r + 3.8, "spruce_fence")
disc(d, WORK + 1, r - 4.4, r - 3.6, "spruce_fence")
disc(d, WORK - 3, r + 0.3, r + 1.4, "spruce_slab[type=top]")
disc(d, WORK - 3, r + 1.4, r + 2.2, "spruce_planks")
disc(d, WORK - 2, r + 1.4, r + 2.2, "spruce_fence")
for k in range(24):
    a = 7.5 + 15 * k
    for out in (r + 2.0,):
        x, z = spot(a, out)
        for y in range(WORK - 2, WORK):
            d.set(x, y, z, ROD)
    for i in (0, 1, 2):
        x, z = spot(a, r + 2.6 - i * 0.9)
        d.set(x, WORK - 4 - i, z, STEEL)
    x, z = spot(a, r - 1.5)
    d.set(x, WORK - 1, z, STEEL)
    d.set(x, WORK - 2, z, STEEL) if k % 2 else None
# Formwork: plywood with ribs, and the iron that sticks out above it
for x in range(d.size):
    for z in range(d.size):
        angle = math.degrees(math.atan2(z - C, x - C)) % 360
        q = far(x, z)
        if 68 < angle < 112 or 176 < angle < 190:
            continue
        open_ = 225 < angle < 262                                     # Here they had already taken the boards away
        end = until(angle)
        if r < q <= r + 1 and not open_:
            for y in range(WORK + 1, end + 2):
                d.set(x, y, z, "stripped_birch_log[axis=y]" if int(angle) % 15 < 4 else PLY)
        if r - 1.9 < q <= r - 1.0 and not open_ and int(angle // 30) % 3:
            for y in range(WORK + 1, end + 2):
                d.set(x, y, z, PLY)
        if r - 1.02 < q <= r and (x + z) % 2:
            for y in range(end + 1, end + 4):
                if d.get(x, y, z) is None or "slab" in d.get(x, y, z):
                    d.set(x, y, z, ROD)
long_ladder(d, (8, 20, 32, 44), WORK)
deck_stair(d)
deck_ladder(d)
lamps(d, (12, 40))

# ---------------------------------------------------------------- The crane

SWING, TIP, APEX = 66, 47, 78


def mast(low, high):
    for y in range(low, high + 1):
        for x in (C - 1, C + 1):
            for z in (C - 1, C + 1):
                d.set(x, y, z, WHITE if y % 8 == 0 else BLUE)
        d.set(C, y, C - 1, WHITE if y % 8 == 0 else BLUE)
        d.set(C, y, C, "ladder[facing=south]")
        for x, z in ((C - 1, C), (C + 1, C), (C, C + 1)):
            d.set(x, y, z, BARS if y % 2 else None)
            if y % 2 == 0:
                d.blocks.pop((x, y, z), None)


disc(d, -2, -1, 4.6, "light_gray_concrete")
disc(d, -1, -1, 3.6, "light_gray_concrete")
disc(d, 0, -1, 3.2, "smooth_stone")
mast(1, SWING)
d.clear(C, 1, C + 1, C, 3, C + 1)
d.clear(C, DECK + 1, C + 1, C, DECK + 2, C + 1)
for z in range(C + 2, C + 8):                                        # A plank from the deck to the mast
    d.set(C, DECK, z, "spruce_planks")
d.clear(C, DECK + 1, C + 6, C, DECK + 1, C + 7)
d.set(C, DECK, C + 1, "spruce_planks")
# The gangway from the mast to the working platform
d.clear(C, WORK + 1, C + 1, C, WORK + 2, C + 1)
d.set(C, WORK, C + 1, "spruce_planks")
for z in range(C + 2, C + 13):
    for x in (C - 1, C, C + 1):
        d.set(x, WORK, z, "spruce_planks" if x == C else "spruce_slab[type=top]")
    for x in (C - 2, C + 2):
        d.set(x, WORK, z, log("stripped_spruce_log", "z"))
        d.set(x, WORK + 1, z, "spruce_fence")
for z in range(C + 8, C + 12):
    for x in (C - 2, C + 2):
        d.clear(x, WORK + 1, z, x, WORK + 1, z)
for i in range(0, 9):
    for x in (C - 2, C + 2):
        if i:
            d.set(x, WORK + 1 + i, C + 10 - i, ROD)
            d.set(x, WORK + 2 + i, C + 10 - i, ROD) if i < 8 else None
d.box(C - 2, WORK + 9, C + 1, C + 2, WORK + 9, C + 1, STEEL)
d.clear(C - 1, WORK + 1, C + 8, C + 1, WORK + 1, C + 12)
# Where they had their lunch, legs over the edge
d.set(C - 1, WORK + 1, C + 4, "spruce_stairs[facing=west,half=bottom]")
d.set(C - 1, WORK + 1, C + 6, "spruce_stairs[facing=west,half=bottom]")
d.set(C - 1, WORK + 1, C + 5, "barrel[facing=up]")
d.set(C - 1, WORK + 2, C + 5, "flower_pot")

# Platform under the slewing ring, with the cab
for x in range(C - 3, C + 4):
    for z in range(C - 3, C + 4):
        if d.get(x, SWING - 3, z) is None:
            d.set(x, SWING - 3, z, STEEL if max(abs(x - C), abs(z - C)) == 3 else GRATE)
            if max(abs(x - C), abs(z - C)) == 3:
                d.set(x, SWING - 2, z, BARS)
d.clear(C, SWING - 2, C + 1, C, SWING - 1, C + 1)
d.box(C - 1, SWING, C - 1, C + 1, SWING, C + 1, STEEL)
d.box(C - 2, SWING + 1, C - 2, C + 2, SWING + 1, C + 2, lambda x, y, z: STEEL if max(abs(x - C), abs(z - C)) == 2 else GRATE)
for y in (SWING, SWING + 1, SWING + 2):
    d.set(C, y, C, "ladder[facing=south]")
    d.set(C, y, C - 1, BLUE)
# Cab, hanging on the east side and looking along the jib
cx, cz = C + 3, C + 2
d.box(cx, SWING - 3, cz, cx + 3, SWING - 3, cz + 2, WHITE)
d.box(cx, SWING + 1, cz, cx + 3, SWING + 1, cz + 2, WHITE)
d.walls(cx, SWING - 2, cz, cx + 3, SWING, cz + 2, "glass_pane")
for y in range(SWING - 2, SWING + 1):
    for x in (cx, cx + 3):
        d.set(x, y, cz + 2, WHITE)
d.box(cx, SWING - 2, cz, cx, SWING - 1, cz + 1, "air")
d.box(cx, SWING - 2, cz, cx + 3, SWING - 2, cz, WHITE)
d.set(cx, SWING - 2, cz, None)
d.blocks.pop((cx, SWING - 2, cz), None)
d.set(cx + 1, SWING - 2, cz + 1, "light_blue_wool")
d.set(cx + 2, SWING - 2, cz + 1, "lever[face=floor,facing=east]")
d.set(C + 2, SWING - 2, C + 2, None)

# Jib and counter-jib: two chords below, one above, and a path between them
for x in range(C - 13, TIP + 1):
    if abs(x - C) <= 2:
        continue
    top = SWING + 5
    for z in (C - 1, C + 1):
        d.set(x, SWING + 1, z, WHITE if (x // 4) % 2 else BLUE)
        d.set(x, SWING + 2, z, BARS)
    d.set(x, SWING + 1, C, GRATE)
    if x > C:
        d.set(x, top, C, WHITE)
        if x % 3 == 0:
            for z in (C - 1, C + 1):
                d.set(x, SWING + 3, z, BARS)
                d.set(x, SWING + 4, z, BARS)
                d.set(x, top, z, BARS)
for z in (C - 1, C, C + 1):
    d.set(TIP + 0, SWING + 2, z, BARS)
d.loot(TIP - 1, SWING + 2, C, "treasure", "west")
d.set(TIP, SWING + 3, C - 1, LAMP)
d.set(TIP, SWING + 3, C + 1, LAMP)
# Counterweights
for x in (C - 12, C - 10):
    d.box(x, SWING - 2, C - 1, x + 1, SWING, C + 1, "light_gray_concrete" if x % 4 else "stone")
d.set(C - 13, SWING + 2, C, BARS)
d.box(C - 9, SWING + 2, C - 1, C - 8, SWING + 3, C - 1, STEEL)       # The winch
d.loot(C - 7, SWING + 2, C + 1, "tools", "north")
# The head of the mast and its stays
for y in range(SWING + 2, APEX + 1):
    spread = 1 if y < SWING + 8 else 0
    for x in (C - spread, C + spread):
        for z in (C - spread, C + spread):
            d.set(x, y, z, LAMP if y == APEX else BLUE)
d.set(C, SWING + 3, C - 1, BLUE)
for end, y2 in ((TIP - 6, SWING + 5), (C - 12, SWING + 2)):
    d.line(C + (1 if end > C else -1), APEX - 1, C, end, y2, C, BARS)
# Trolley, hook, and the last load of boards
tx = C + 15
d.box(tx, SWING, C - 1, tx + 1, SWING, C + 1, STEEL)
for y in range(WORK + 9, SWING):
    d.set(tx, y, C, ROD)
d.set(tx, WORK + 8, C, STEEL)
for z in (C - 1, C + 1):
    d.set(tx, WORK + 7, z, ROD)
d.set(tx, WORK + 7, C, STEEL)
d.box(tx - 1, WORK + 6, C - 2, tx + 1, WORK + 6, C + 2, PLY)
d.box(tx - 1, WORK + 5, C - 2, tx + 1, WORK + 5, C + 2, log("stripped_birch_log", "z"))

# ---------------------------------------------------------------- The building site

# On the dry floor of the basin
for x, z in ((33, 17), (36, 20), (13, 32)):
    for i in range(4):
        d.set(x + i % 2, -2, z + i // 2, "white_concrete" if i % 3 else "light_gray_wool")
    d.set(x, -1, z, "light_gray_wool")
d.box(28, -2, 12, 28, -2, 17, log("waxed_exposed_cut_copper", "z").split("[")[0])
for i in range(3):
    d.box(36 + i, -2, 27, 36 + i, -2, 33, log("stripped_birch_log", "z"))
d.box(37, -1, 28, 37, -1, 32, log("stripped_birch_log", "z"))
# Steps down into it from the walkways
for x, z, side in ((27, 21, "west"), (20, 27, "east")):
    for i in range(3):
        dx = i if side == "west" else -i
        for y in range(-2, -i):
            d.set(x + dx, y, z, "spruce_planks")
        d.set(x + dx, -i, z, stairs("spruce", side)) if i < 3 else None
d.set(26, 0, 21, "spruce_planks")
d.set(26, 0, 22, "spruce_planks")
d.set(21, 0, 27, "spruce_planks")
d.set(21, 0, 26, "spruce_planks")


def cabin(x, y, z, colour):
    """A site hut, a steel box seven by three."""
    d.box(x, y, z, x + 7, y, z + 3, "light_gray_concrete")
    d.walls(x, y + 1, z, x + 7, y + 3, z + 3, colour)
    d.box(x, y + 4, z, x + 7, y + 4, z + 3, "light_gray_concrete")
    for px in (x + 4, x + 5):
        d.set(px, y + 2, z + 3, "glass_pane")
    d.door(x + 2, y + 1, z + 3, "north")


cabin(39, 0, 41, BLUE)
cabin(39, 4, 41, WHITE)
d.box(42, 1, 42, 42, 1, 42, "spruce_fence")
d.set(42, 2, 42, "spruce_pressure_plate")
d.set(44, 1, 42, "spruce_stairs[facing=east,half=bottom]")
d.set(40, 1, 42, "crafting_table")
d.loot(45, 1, 43, "tools", "west")
d.bed(44, 5, 42, "east", "light_blue")
d.set(40, 5, 42, "bookshelf")
d.loot(43, 5, 42, "office", "south")
d.box(39, 4, 45, 46, 4, 45, GRATE)
d.box(40, 5, 46, 46, 5, 46, BARS)
d.box(39, 4, 46, 46, 4, 46, STEEL)
d.box(46, 1, 46, 46, 3, 46, "stone_brick_wall")
d.clear(39, 5, 46, 39, 5, 46)
for i in range(4):
    d.set(35 + i, 1 + i, 46, stairs("polished_andesite", "east"))
    if i:
        d.box(35 + i, i, 46, 35 + i, i, 46, slab("polished_andesite", top=True))
d.set(39, 4, 46, GRATE)
# A small mixer, sand, bags of cement and a cabin everybody knew
d.box(5, 1, 42, 6, 1, 43, "gray_concrete")
d.box(5, 2, 42, 6, 3, 43, BLUE)
d.set(4, 3, 42, "hopper[facing=down]")
d.set(7, 1, 43, "cauldron")
for x, z, high in ((9, 44, 1), (10, 44, 2), (11, 44, 2), (10, 45, 2), (11, 45, 1), (10, 43, 1), (11, 43, 1), (12, 44, 1), (9, 45, 1), (10, 46, 1)):
    d.box(x, 1, z, x, high, z, "sand")
for x in range(3, 6):
    for z in (4, 5):
        d.box(x, 1, z, x, 2 if x < 5 else 1, z, "white_wool")
d.box(8, 1, 3, 8, 1, 8, "waxed_exposed_cut_copper")
d.box(9, 1, 3, 9, 1, 8, "waxed_exposed_cut_copper")
d.walls(41, 1, 5, 43, 3, 7, BLUE)
d.box(41, 4, 5, 43, 4, 7, slab("smooth_stone"))
d.door(42, 1, 7, "north", "spruce")
d.set(42, 1, 6, "cauldron")
d.box(36, 1, 3, 38, 1, 4, log("stripped_birch_log", "x"))
d.box(36, 2, 3, 38, 2, 3, PLY)
for x in (20, 28):
    d.box(x, 1, 47, x, 4, 47, "stone_brick_wall")
    d.set(x, 5, 47, LAMP)
d.save()
