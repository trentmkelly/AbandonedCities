from settlers import *
from kit import WINDING

# Two rooms on a stalk, the upper one wider than the lower, the lower one wider than its foot. The stair winds once around the stalk and
# comes up through the floor.
S = 15
d = Design("second_stem", "Stem house", type="home_second", size=S, world="end")
M = 7
CORE = rect(6, 6, 8, 8)
LOW, LOW_IN = rect(2, 2, 12, 12, cut=2), rect(3, 3, 11, 11, cut=1)
UP, UP_IN = rect(1, 1, 13, 13, cut=1), rect(2, 2, 12, 12)
GLASS = "magenta_stained_glass"


def ground(x, y, z):
    r = math.hypot(x - M, z - M)
    if x == M and z > 9:
        return "paving"
    return "paving_2" if 4.6 < r < 5.5 else "paving" if r <= 4.6 else "grass"


d.box(0, 0, 0, 14, 0, 14, ground)

# ---- The cup under the rooms: three steps, open in the middle where the stair goes through
SHAFT = rect(5, 5, 9, 9)
for y, cells_ in ((6, rect(4, 4, 10, 10, cut=1)), (7, rect(3, 3, 11, 11, cut=1)), (8, LOW)):
    edge = rim(cells_)
    for x, z in cells_ - SHAFT:
        if (x, z) in edge and y < 8:
            side = max(ORDER, key=lambda s: SIDES[s][0] * (x - M) + SIDES[s][1] * (z - M))
            d.set(x, y, z, stairs("trim", opposite(side), top=True))
        else:
            d.set(x, y, z, "trim" if y < 8 or (x, z) in edge else "floor")
for x, z in SHAFT:
    d.set(x, 8, z, "floor")

# ---- The lower room
fill(d, LOW - LOW_IN, 9, 13, "wall")
for x, z in ((4, 2), (10, 2), (4, 12), (10, 12), (2, 4), (2, 10), (12, 4), (12, 10)):
    d.box(x, 9, z, x, 13, z, "accent")

# ---- The upper room, a step wider
edge = rim(UP)
for x, z in UP:
    d.set(x, 14, z, "trim" if (x, z) in edge else "floor")
    if (x, z) in edge and (x, z) not in LOW:
        side = max(ORDER, key=lambda s: SIDES[s][0] * (x - M) + SIDES[s][1] * (z - M))
        d.set(x, 13, z, stairs("trim", opposite(side), top=True))
fill(d, UP - UP_IN, 15, 18, "wall")
for x, z in edge:
    if (x - M) % 4 == 2 and z in (1, 13) or (z - M) % 4 == 2 and x in (1, 13):
        d.box(x, 15, z, x, 18, z, "accent")

# ---- The roof
for x, z in rect(1, 1, 13, 13):
    d.set(x, 19, z, "roof")
horns(d, 1, 20, 1, 13, 13)
d.hip_roof(3, 3, 11, 11, 20, height=2)

# ---- The stalk and its stair
for x, z in CORE:
    d.box(x, 1, z, x, 7, z, "accent" if (x + z) % 2 == 0 and (x, z) != (7, 7) else "wall")
for j in range(1, 17):
    dx, dz = WINDING[j % 16]
    y = (j + 1) // 2
    for up in range(1, 4):
        if d.get(M + dx, y + up, M + dz) is not None and y + up < 9:
            d.clear(M + dx, y + up, M + dz, M + dx, y + up, M + dz)
    d.set(M + dx, y, M + dz, "trim" if j % 2 == 0 else slab("trim"))
d.box(8, 9, 6, 8, 9, 8, "wood_fence")
d.box(10, 9, 5, 10, 9, 9, "wood_fence")
d.box(8, 9, 4, 10, 9, 4, "wood_fence")
d.set(9, 9, 10, "wood_fence")

# ---- Windows: round ones below, tall ones above, and a balcony with a pane in its floor
for x, z, side in ((7, 12, "south"), (7, 2, "north"), (12, 7, "east"), (2, 7, "west")):
    eye(d, x, 11, z, side, GLASS)
    for i in (-1, 0, 1):
        a, b = step(*step(x, z, side), right(side), i)
        d.set(a, 9, b, slab("trim", top=True))
for side, n in (("north", 1), ("east", 13), ("west", 1), ("south", 13)):
    for i in (4, 7, 10):
        x, z = (i, n) if side in ("north", "south") else (n, i)
        d.box(x, 16, z, x, 17, z, GLASS)
        d.set(x, 18, z, GLASS)
        a, b = step(x, z, side)
        if side in ("north", "south"):
            d.set(a, 15, b, stairs("trim", opposite(side), top=True))
            d.set(a, 19, b, slab("roof"))
d.clear(6, 15, 13, 8, 17, 13)
d.set(6, 18, 13, stairs("trim", "west", top=True))
d.set(8, 18, 13, stairs("trim", "east", top=True))
for x in range(4, 11):
    d.clear(x, 15, 14, x, 19, 14)
    d.set(x, 14, 14, "trim")
    d.set(x, 13, 14, stairs("trim", "north", top=True) if x not in (4, 10) else None)
    d.set(x, 15, 14, "trim_wall")
d.box(6, 14, 14, 8, 14, 14, GLASS)

# ---- In the stalk: a hatch beside the table, a ladder, and what they kept at the bottom
d.box(7, 1, 7, 7, 7, 7, "ladder[facing=west]")
d.set(7, 8, 7, "wood_trapdoor[facing=west,half=top,open=false]")
d.box(7, 1, 5, 7, 2, 5, "trim")
d.box(5, 1, 7, 5, 1, 7, "trim")
d.clear(6, 2, 7, 6, 2, 7)
d.loot(6, 1, 7, "home", "east")
d.set(7, 1, 6, "grass_block")
d.set(7, 2, 6, "poppy")
d.set(7, 1, 8, "lamp")

# ---- Below: kitchen and table
climb(d, 3, 9, 10, "north", 6, roof=15)
d.set(3, 9, 4, None)
for x in range(4, 8):
    d.set(x, 9, 3, "trim")
d.set(4, 10, 3, "smoker[facing=south,lit=false]")
d.set(5, 10, 3, "cherry_planks")
d.set(6, 10, 3, "cherry_planks")
d.set(7, 10, 3, "blast_furnace[facing=south,lit=false]")
d.set(5, 11, 3, "decorated_pot[facing=south]")
for x in (5, 6):
    shelf(d, x, 13, 3, "south", "cherry")
for x, z in ((5, 6), (5, 7)):
    high_table(d, x, 9, z)
d.set(5, 11, 6, "cake[bites=2]")
d.set(5, 11, 7, candles(3, "magenta"))
high_seat(d, 6, 9, 6, "west")
high_seat(d, 5, 9, 8, "north")
high_seat(d, 5, 9, 5, "south", "magenta_wool")
for i, colour in enumerate(("purple", "magenta", "pink")):  # their cupboards
    box_of(d, 10, 9 + i, 3, colour)
for i, colour in enumerate(("white", "purple")):
    box_of(d, 9, 9 + i, 3, colour)
d.set(11, 9, 7, "purple_wool")                             # a bench by the window
d.set(11, 9, 6, "magenta_wool")
chorus(d, 11, 10, 5, 1, pot=True)
d.set(4, 9, 11, "loom[facing=north]")
d.set(5, 9, 11, "white_wool")
d.set(5, 10, 11, "magenta_wool")
d.loot(10, 9, 11, "home", "north")
rug(d, 7, 10, 9, 11, 9, ("purple", "magenta"), "checks")
for x, z in ((5, 7), (11, 7), (8, 10), (7, 4)):
    d.set(x, 14, z, "lamp")

# ---- Above: two long beds, and two stools before the balcony
d.box(4, 15, 5, 4, 15, 10, "wood_fence")
for x, colour in ((7, "purple"), (9, "magenta")):
    bed(d, x, 15, 5, "north", colour, "white", length=4)
d.set(8, 15, 2, "cherry_planks")
d.set(8, 16, 2, "cherry_planks")
d.set(8, 17, 2, candles(2, "purple"))
d.box(6, 15, 2, 6, 16, 2, "cherry_planks")
d.box(10, 15, 2, 10, 16, 2, "cherry_planks")
for i, colour in enumerate(("magenta", "white", "purple", "black")):
    box_of(d, 12, 15 + i, 2, colour)
for i, colour in enumerate(("pink", "purple")):
    box_of(d, 12, 15 + i, 3, colour)
for z in (5, 6, 8, 9):
    books(d, 12, 18, z, "west", ((0, 1, 4), (2, 3), (0, 5), (1, 2, 3, 4))[z % 4])
high_table(d, 12, 15, 8)
d.set(12, 17, 8, "end_rod[facing=up]")
high_seat(d, 11, 15, 8, "east")
high_seat(d, 5, 15, 11, "south")
high_seat(d, 9, 15, 11, "south", "wood", "wood")
d.set(10, 15, 11, "purple_wool")
d.set(10, 16, 11, "white_wool")
banner(d, 2, 17, 5, "east", "purple")
banner(d, 2, 17, 8, "east", "magenta")
rug(d, 6, 7, 10, 10, 15, ("purple", "magenta"))
for x, z in ((4, 7), (10, 7), (7, 4), (7, 10)):
    d.set(x, 19, z, "lamp")

# ---- The yard under the cup: chains that keep it steady, a gate, water with a lid, and something for guests
for x in (4, 10):
    for z in (4, 10):
        d.set(x, 6, z, "trim")
        chain(d, x, 2, 5, z)
        d.set(x, 1, z, "trim_wall")
for x in (5, 9):
    d.box(x, 1, 12, x, 3, 12, "trim_wall")
d.box(5, 4, 12, 9, 4, 12, slab("roof"))
for x, side in ((4, "west"), (10, "east")):
    d.set(x, 4, 12, stairs("roof", side))
vessel(d, 10, 1, 12)
d.set(4, 1, 12, "trim_wall")
d.set(4, 2, 12, "carved_pumpkin[facing=south]")
chorus(d, 2, 2, 2, 3, ("east", "south"), pot=True)
chorus(d, 12, 2, 3, 2, pot=True)
chorus(d, 12, 2, 11, 1, pot=True)
finish(d, upstairs=(7, 15, 9), kitchen=(6, 9, 4))
