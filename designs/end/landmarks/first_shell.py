from settlers import *

# A snail that has settled down beside the street, its point towards those who pass. In at the mouth, up along the back, and out into
# the very tip, where there is a seat for one and a pane to look down the street.
S = 15
d = Design("first_shell", "Snail house", type="home_first", size=S, world="end", entrance=10)
CX, CY = 7.5, 7.3


def disc_(z1, z2, less=0.0):
    def shape(x, y, z):
        side, up = np.abs(x - CX), y - CY
        above = np.hypot(side, up * 6.5 / 7.4) <= 6.5 - less
        below = side <= 6.5 - less - 1.7 * np.clip(-up / 7.2, 0, 1) ** 2.4
        return np.where(np.where(up > 0, above, below) & (z >= z1) & (z < z2), -1, 1)
    return shape


def face(x, y, z):
    """White, with a rim of prismarine; here and there they were out of white."""
    side, up = x + .5 - CX, y + .5 - CY
    if abs(math.hypot(side, up * 6.5 / 7.4) if up > 0 else side) > 5.4 and y > 2:
        return "roof"
    return "trim" if (x, y, z) in PATCHES else "wall"


PATCHES = {(2, 1, 8), (3, 1, 8), (2, 2, 8), (3, 9, 2), (4, 9, 2), (4, 10, 2), (3, 10, 2), (5, 10, 2), (11, 3, 2), (10, 3, 2), (11, 4, 2), (10, 1, 2), (11, 1, 2), (11, 2, 2), (12, 1, 2),
           (13, 1, 4), (13, 2, 4), (12, 1, 5), (12, 1, 6), (2, 1, 5), (2, 1, 4), (2, 1, 6)}


def paint(rows, left, top, z, front=True):
    """A layer from a picture. s is a corner rounded off with stairs."""
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            x, y = left + i, top - j
            if c in "Rwto":
                d.set(x, y, z, {"R": "roof", "w": "wall", "t": "trim", "o": SEA}[c])
            elif c in "sq":
                d.set(x, y, z, stairs("roof" if c == "s" else "smooth_quartz", "east" if x < 7 else "west", top=y < 7))
            elif c == " ":
                d.clear(x, y, z, x, y, z)


def ground(x, y, z):
    if 9 <= x <= 11 and z > 10:
        return "paving"
    return "paving_2" if (x, z) in ((8, 13), (12, 14), (8, 11), (12, 12)) else "grass"


d.box(0, 0, 0, 14, 0, 14, ground)
smooth(d, disc_(2, 9), 1, 14, face)
smooth(d, disc_(1, 2, 1.6), 1, 14, lambda x, y, z: "trim" if (x, y, 2) in PATCHES else "wall")
body = cells(S, disc_(2, 9), 1, 14)
inside = {(x, y, z) for x, y, z in hollow(body)}
for at in inside:
    d.clear(*at, *at)

# ---- The windings, each a step nearer to the street
paint(["..sRRRs..",
       ".sRwowRs.",
       ".Rw   wR.",
       "Rw     Rs",
       "Ro     oR",
       "Rw     wRR",
       "Rwww wwwwRR",
       ".RwwwwwwwwR",
       ".sRRRRwwwww"], 3, 11, 9)
d.clear(4, 6, 8, 10, 10, 8)
for x, y in ((4, 10), (10, 10)):
    d.set(x, y, 8, "wall")
paint([".sRs.",
       "sR Rs",
       "R   R",
       "R   RRR",
       "sRRRs"], 5, 9, 10)
d.box(5, 9, 9, 9, 9, 9, "wall")
for x in (6, 8):
    d.set(x, 7, 11, "wall")
    for y in (6, 8):
        d.set(x, y, 10, "wall")
d.set(7, 7, 11, SEA)
d.set(7, 8, 11, stairs("smooth_quartz", "north"))
d.set(7, 6, 11, stairs("smooth_quartz", "north", top=True))
d.box(4, 5, 8, 10, 5, 9, "wall")
d.box(6, 5, 10, 8, 5, 10, "roof")
d.set(7, 5, 11, stairs("roof", "north", top=True))

# ---- The mouth
for z in (9, 10, 11):
    lip = z == 11
    d.box(8, 1, z, 12, 5, z, "trim" if lip else "wall")
    d.clear(9, 1, z, 11, 4, z)
    for x, side in ((9, "west"), (11, "east")):
        d.set(x, 4, z, stairs("trim" if lip else "smooth_quartz", side, top=True))
    d.set(8, 5, z, stairs("trim" if lip else "roof", "east"))
    d.set(12, 5, z, stairs("trim" if lip else "roof", "west"))
    d.box(9, 5, z, 11, 5, z, "trim" if lip else "roof")
d.box(9, 6, 11, 11, 6, 11, slab("trim"))
d.box(9, 6, 10, 11, 6, 10, slab("roof"))
d.box(9, 1, 8, 11, 3, 8, None)
d.clear(9, 1, 8, 11, 3, 8)

# ---- Floors and the two stairs
for x, y, z in inside:
    if y == 1:
        d.set(x, 0, z, "floor")
    if y in (5, 9):
        d.set(x, y, z, "floor")
d.box(9, 0, 8, 11, 0, 11, "floor")
climb(d, 10, 1, 3, "west", 5, roof=6)
d.box(6, 6, 4, 9, 6, 4, "wood_fence")
d.clear(10, 9, 5, 11, 9, 6)
winding(d, 10, 6, 5, 4, start=0, way=-1)

# ---- Below: they cook, eat and wash up in one room
d.set(3, 1, 4, "smoker[facing=east,lit=false]")
d.set(3, 1, 5, "birch_planks")
d.set(3, 2, 5, "decorated_pot[facing=east]")
d.set(3, 1, 6, "water_cauldron[level=2]")
shelf(d, 3, 3, 5, "east", "birch")
shelf(d, 3, 3, 6, "east", "birch")
pierce(d, 3, 3, 4, "west")
d.loot(3, 1, 3, "home", "east")
d.set(4, 1, 3, "barrel[facing=up]")
for x in (5, 6):
    table(d, x, 1, 5)
d.set(5, 2, 5, candles(2, "light_blue"))
d.set(6, 2, 5, "cake[bites=3]")
seat(d, 5, 1, 6, "north")
seat(d, 6, 1, 6, "north")
seat(d, 7, 1, 5, "west", "smooth_quartz")               # the third chair is not like the others
rug(d, 9, 5, 11, 7, 1, ("light_blue", "white"))
d.set(8, 1, 3, "white_wool")
d.set(8, 2, 3, "light_blue_wool")
banner(d, 12, 3, 4, "west", "cyan")
d.set(10, 5, 9, "sea_lantern")
d.set(7, 5, 5, "lamp")
d.set(4, 5, 5, "lamp")

# ---- In the middle: the two of them, a glass to look into, and the way into the tip
for z in (5, 6):
    bed(d, 4, 6, z, "west", "cyan")
d.set(3, 6, 4, "birch_planks")
d.set(3, 7, 4, candles(1))
for y in (7, 8):
    d.set(4, y, 2, SEA)
    d.set(4, y, 1, "white_concrete")
d.set(4, 6, 3, slab("smooth_quartz", top=True))
books(d, 12, 6, 4, "west", (0, 1, 4))
d.set(12, 6, 3, "birch_planks")
d.set(12, 7, 3, "potted_allium")
rug(d, 6, 7, 8, 8, 6, ("cyan", "light_blue"))
seat(d, 7, 6, 10, "south", "birch")
d.set(9, 6, 9, "birch_planks")
d.set(9, 7, 9, "potted_poppy")
d.set(5, 6, 9, "light_blue_wool")
d.set(7, 9, 6, "lamp")
pierce(d, 7, 7, 3, "north")

# ---- Under the crown: two children and what they were given to look after
for z in (4, 6):
    bed(d, 5, 10, z, "west", "yellow" if z == 4 else "pink")
d.set(4, 10, 5, "birch_planks")
d.set(4, 11, 5, candles(1, "yellow"))
d.set(6, 10, 7, "waxed_copper_golem_statue[copper_golem_pose=sitting,facing=east]")
d.set(8, 10, 7, "yellow_wool")
d.set(7, 10, 7, "light_blue_wool")
d.set(8, 11, 7, "pink_carpet")
d.set(8, 10, 3, "chiseled_quartz_block")
d.set(8, 11, 3, "sand")
d.set(8, 12, 3, "glass")
d.loot(9, 10, 3, "home", "south")
rug(d, 6, 4, 8, 5, 10, ("white", "light_blue"), "checks")
d.set(7, 13, 4, "lamp")
pierce(d, 6, 11, 3, "north")
pierce(d, 7, 12, 7, "south")

# ---- Outside: a bench under the tip, and pots with nothing in them yet but one
seat(d, 5, 1, 9, "south", "smooth_quartz")
seat(d, 6, 1, 9, "south", "smooth_quartz")
for x, z, block in ((13, 12, "flower_pot"), (7, 11, "potted_allium"), (6, 11, "flower_pot"), (3, 10, "decorated_pot[facing=south]")):
    d.set(x, 1, z, block)
finish(d, tip=(7, 6, 9), loft=(8, 10, 5))
