from settlers import *

# A scallop set upright behind a small basin. Its ribs fan out from the door, the rooms lie in its hollow on two floors, and all of
# their windows look at the water.
S = 15
d = Design("first_court", "Basin house", type="home_first", size=S, world="end")
CX, HIGH, WIDE, DEEP, FRONT = 7.5, 12.3, 5.6, 6.6, 8.0

FAN = ["....sRRRs....",
       "....RwwwR....",
       ".sRsRoooRsRs.",
       "sRwRRoooRRwRs",
       "RwowRwowRwowR",
       "RwowRwwwRwowR",
       "sRwwwRwRwwwRs",
       ".sRwwRwRwwRs.",
       "sRRRwRwRwRRRs",
       "RwwRRRRRRRwwR",
       "RoowR...RwooR",
       "RoowR...RwooR",
       "RwwwR...RwwwR"]


def body(x, y, z):
    side, up, back = np.abs(x - CX), np.maximum(y - 4.5, 0) / (HIGH - 3.5), np.maximum(FRONT - z, 0)
    out = np.where(y < 5, 0, .5)
    return np.where(((side / (WIDE + out)) ** 3 + up ** 2.2 + (back / (DEEP + out)) ** 3 <= 1) & (z <= FRONT), -1, 1)


PATCHES = {(12, 1, 3), (12, 2, 3), (12, 1, 4), (11, 1, 2), (11, 2, 2), (10, 1, 2), (2, 3, 5), (2, 4, 5), (2, 4, 4), (2, 3, 6), (2, 4, 6), (3, 4, 3)}


def yard(x, y, z):
    if z < 9 or x in (0, 14):
        return "grass"
    return "grass" if (x * 7 + z * 5) % 11 == 0 else "paving_2" if (x + 2 * z) % 5 == 0 else "paving"


d.box(0, 0, 0, 14, 0, 14, yard)
whole = cells(S, body, 1, 14)
core = hollow(whole)
room = core | {(x, y, 7) for x, y, z in core if z == 6}
smooth(d, body, 1, 14, lambda x, y, z: "trim" if (x, y, z) in PATCHES else "wall" if y < 5 or y in (8, 9) else "roof")
for at, block in list(d.blocks.items()):                     # calm corners, and a calm white band
    if at[1] in (1, 2, 3, 4, 8, 9) and block.startswith("smooth_quartz_stairs"):
        d.set(*at, "wall")
for at in room:
    d.clear(*at, *at)
for j, row in enumerate(FAN):
    y = 13 - j
    for i, c in enumerate(row):
        x = 1 + i
        side = "east" if x < 7 else "west"
        if c in "Rs":
            block = "roof" if c == "R" else stairs("roof", side if y > 9 else opposite(side) if (x in (4, 10)) else side, top=y in (7, 5) and x in (1, 13) and y == 7 or y == 6)
            for z in (8, 9):
                d.set(x, y, z, block)
        elif c in "wo":
            d.set(x, y, 8, "wall" if c == "w" else SEA)
        elif c == "." and y < 4:
            d.clear(x, y, 8, x, y, 8)
d.clear(6, 1, 7, 8, 3, 9)

# ---- Floors, and the stair along the back
for x, y, z in room:
    if y == 1:
        d.set(x, 0, z, "floor")
    if y == 5:
        d.set(x, 5, z, "floor")
d.box(5, 0, 8, 9, 0, 9, "floor")
climb(d, 10, 1, 3, "west", 5)
d.box(6, 6, 4, 9, 6, 4, "wood_fence")

# ---- The basin, and at the bottom of it what they left: small, white and whole
for x, z in rect(5, 10, 9, 14):
    d.set(x, 1, z, slab("smooth_quartz"))
for x, z in rect(6, 11, 8, 13):
    d.clear(x, 1, z, x, 1, z)
    d.set(x, -2, z, "foundation")
    d.box(x, -1, z, x, 0, z, "water")
    if (x, z) != (7, 12):
        d.set(x, -1, z, "prismarine_brick_slab[type=bottom,waterlogged=true]" if x == 7 or z == 12 else "smooth_quartz_slab[type=bottom,waterlogged=true]")
d.set(7, -2, 12, "sea_lantern")
d.set(7, -1, 12, "waxed_lightning_rod[facing=up,waterlogged=true]")
for x, z, plant in ((5, 10, "potted_azalea_bush"), (9, 10, "flower_pot"), (5, 14, "flower_pot"), (9, 14, "potted_white_tulip")):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, plant)

# ---- A table for guests on one side, with chairs from four houses; the washing on the other
for z in (11, 12):
    table(d, 3, 1, z)
d.set(3, 2, 11, "decorated_pot[facing=south]")
d.set(3, 2, 12, candles(3, "white"))
seat(d, 2, 1, 11, "east")
seat(d, 2, 1, 12, "east", "smooth_quartz")
seat(d, 4, 1, 12, "west", "prismarine_brick")
seat(d, 3, 1, 13, "north", "end_stone_brick")
for z in (10, 13):
    d.box(12, 1, z, 12, 3, z, "wood_fence")
for z, colour in ((11, "white"), (12, "light_blue")):
    d.set(12, 3, z, "iron_chain[axis=z]")
    d.set(12, 1, z, f"{colour}_banner[rotation=4]")
d.set(11, 1, 12, "composter")                              # the basket
for x in (1, 13):
    d.box(x, 1, 10, x, 1, 13, slab("trim"))
    d.set(x, 1, 13, "trim")
    d.set(x, 2, 13, slab("trim"))

# ---- Below: a kitchen on the left, and work on the right
d.set(3, 1, 4, "smoker[facing=east,lit=false]")
d.set(3, 1, 5, "birch_planks")
d.set(3, 1, 6, "birch_planks")
d.set(3, 2, 6, "decorated_pot[facing=east]")
d.set(3, 2, 5, "cake[bites=2]")
shelf(d, 3, 3, 5, "east", "birch")
shelf(d, 3, 3, 4, "east", "birch")
d.set(4, 1, 3, "barrel[facing=up]")
d.set(5, 1, 3, "water_cauldron[level=3]")                  # and above it a glass to look into
for y in (2, 3):
    d.set(5, y, 2, SEA)
    d.set(5, y, 1, "white_concrete")
d.set(11, 1, 6, "loom[facing=west]")
d.set(11, 1, 5, "light_blue_wool")
d.set(11, 2, 5, "white_wool")
d.set(11, 1, 4, "white_wool")
seat(d, 10, 1, 6, "east")
d.loot(6, 1, 3, "home", "south")
d.set(7, 1, 3, "birch_planks")
d.set(8, 1, 3, "barrel[facing=south]")
rug(d, 6, 5, 8, 7, 1, ("light_blue", "white"))
d.set(7, 5, 6, "lamp")
d.set(4, 5, 5, "lamp")
d.set(10, 5, 5, "lamp")

# ---- Above: the two of them on the left, a child on the right, and between them a long seat before the large window
for z in (5, 6):
    bed(d, 4, 6, z, "west", "light_blue")
d.set(3, 6, 4, "birch_planks")
d.set(3, 7, 4, candles(2))
bed(d, 11, 6, 6, "north", "yellow")
d.set(12, 6, 6, "birch_planks")
d.set(11, 6, 4, "birch_planks")
d.set(11, 7, 4, "waxed_copper_golem_statue[copper_golem_pose=sitting,facing=south]")
d.set(10, 6, 7, "yellow_wool")
d.set(9, 6, 7, "orange_wool")
d.set(10, 7, 7, "light_blue_carpet")
d.loot(4, 6, 3, "home", "south")
seat(d, 7, 6, 7, "south")
for x, side in ((6, "west"), (8, "east")):
    d.set(x, 6, 7, stairs("birch", side))
rug(d, 6, 5, 8, 6, 6, ("white", "light_blue"), "checks")
for x, y, z, block in ((7, 11, 5, "iron_chain[axis=y]"), (7, 10, 5, "iron_chain[axis=y]"), (7, 9, 5, "lamp")):
    d.set(x, y, z, block)
pierce(d, 7, 8, 3, "north")
for x, side in ((3, "west"), (11, "east")):
    pierce(d, x, 3, 6, side)
finish(d, seat=(7, 6, 6))
