from settlers import *

# Three storeys, each smaller than the one below and all pushed into one corner, so that every one has a garden in front of it. There
# is a kitchen, a room for the children with a door post they were measured at, and a place under the stairs that was theirs alone.
S = 15
d = Design("second_terraces", "Terrace house", type="home_second", size=S, world="end")
GLASS, PINK = "purple_stained_glass", "magenta_stained_glass"

d.box(0, 0, 0, 14, 0, 14, lambda x, y, z: "paving" if 5 <= x <= 9 and z > 11 else "grass")


def storey(y, x2, z2, x3, z3):
    """Walls from 1, 1 to x2, z2 around a room five high, and on it a terrace that stands out as far as x3, z3."""
    d.box(1, y, 1, x2, y, z2, "floor")
    d.walls(1, y, 1, x2, y, z2, "accent")
    d.walls(1, y + 1, 1, x2, y + 5, z2, "wall")
    for x, z in ((1, 1), (x2, 1), (1, z2), (x2, z2)):
        d.box(x, y + 1, z, x, y + 5, z, "accent")
    d.box(1, y + 6, 1, x3, y + 6, z3, "floor")
    for x, z in rim(rect(1, 1, x3, z3)):
        d.set(x, y + 6, z, "roof")
    if x3 > x2:
        d.box(x3, y + 5, 1, x3, y + 5, z3, stairs("trim", "west", top=True))
    if z3 > z2:
        d.box(1, y + 5, z3, x3, y + 5, z3, stairs("trim", "north", top=True))
    for x, z in rim(rect(1, 1, x3, z3)):
        d.set(x, y + 7, z, "trim_wall")


storey(0, 13, 12, 13, 13)
storey(6, 10, 9, 11, 10)
storey(12, 7, 7, 8, 8)
horns(d, 1, 7, 1, 13, 13, skip=[(1, 1)])
horns(d, 1, 13, 1, 11, 10, skip=[(1, 1)])
horns(d, 1, 19, 1, 8, 8)
d.walls(1, 1, 1, 13, 1, 12, "foundation")


def door(x, y, z, side, width=3):
    """An opening three high with a frame that stands forward."""
    across = right(side)
    half = width // 2
    for i in range(-half, half + 1):
        a, b = step(x, z, across, i)
        d.clear(a, y, b, a, y + 2, b)
        if width > 1 and abs(i) == half:
            d.set(a, y + 2, b, stairs("trim", across if i > 0 else opposite(across), top=True))


# ---- The door, with a step, water under a lid and something for guests to wear
door(7, 1, 12, "south", 5)
for x in (5, 9):
    d.set(x, 1, 13, "trim_wall")
    d.box(x, 1, 12, x, 4, 12, "accent")
    d.box(x, 1, 13, x, 4, 13, "trim_wall")
vessel(d, 10, 1, 13)
d.box(4, 1, 13, 4, 2, 13, "trim_wall")
d.set(4, 3, 13, "carved_pumpkin[facing=south]")
d.set(7, 4, 12, "lamp")

# ---- Windows
eye(d, 3, 3, 12, "south", GLASS)
eye(d, 11, 3, 12, "south", GLASS)
for x, z, side in ((3, 13, "south"), (11, 13, "south")):
    for i in (-1, 0, 1):
        if d.get(x + i, 1, z) is None:
            d.set(x + i, 1, z, slab("trim", top=True))
for y in (3, 4):
    d.box(13, y, 5, 13, y, 8, GLASS)
for z in (4, 9):
    d.box(13, 3, z, 13, 4, z, "accent")
eye(d, 1, 3, 7, "west", GLASS)
eye(d, 10, 9, 6, "east", PINK)
eye(d, 7, 9, 9, "south", PINK)
eye(d, 1, 9, 6, "west", GLASS)
eye(d, 1, 15, 4, "west", GLASS)
for x, y in ((3, 9), (9, 3), (11, 3), (6, 9), (9, 9), (3, 15), (5, 15)):
    d.box(x, y, 1, x, y + 1, 1, GLASS)
    d.set(x, y - 1, 0, slab("trim", top=True))
    d.set(x, y + 2, 0, slab("roof"))
for x in (3, 5):
    d.box(x, 15, 7, x, 16, 7, GLASS)
for x, y1, y2 in ((7, 1, 5), (4, 1, 5), (7, 7, 11)):        # ribs on the long back
    d.box(x, y1, 1, x, y2, 1, "accent")
for z, y1, y2 in ((4, 1, 5), (10, 1, 5), (3, 7, 11)):
    d.box(1, y1, z, 1, y2, z, "accent")

# ---- Stairs: two inside, and the last one in the open
climb(d, 9, 1, 2, "west", 6, roof=7)
climb(d, 2, 7, 8, "north", 6, roof=13)
d.set(2, 12, 7, "accent")
d.set(2, 12, 8, "floor")
climb(d, 7, 13, 9, "west", 6, material="trim", under="trim")
d.clear(2, 19, 8, 3, 19, 8)
d.set(1, 18, 9, "roof")
d.set(1, 17, 9, stairs("trim", "north", top=True))
d.set(1, 19, 9, "trim_wall")

# ---- Below, on the left: the long table. The cupboards are boxes, and the books begin where our heads end
d.box(2, 1, 3, 8, 5, 3, lambda x, y, z: "wall" if d.get(x, y, z) is None else None)
d.box(9, 1, 5, 9, 5, 11, "wall")
d.clear(9, 1, 7, 9, 3, 7)
d.box(9, 1, 6, 9, 4, 6, "accent")
d.box(9, 1, 8, 9, 4, 8, "accent")
d.set(9, 4, 7, "accent")
for x in (4, 5):
    for z in (7, 8):
        high_table(d, x, 1, z)
d.set(4, 3, 7, candles(3, "purple"))
d.set(5, 3, 8, "decorated_pot[facing=south]")
d.set(5, 3, 7, "cake[bites=5]")
for z in (7, 8):
    high_seat(d, 3, 1, z, "east")
    high_seat(d, 6, 1, z, "west")
high_seat(d, 4, 1, 6, "south", "magenta_wool", "wood")
d.set(4, 2, 6, "pink_carpet")                               # somebody small needed another cushion
for z, colours in ((10, ("purple", "magenta", "white")), (11, ("black", "purple"))):
    for i, colour in enumerate(colours):
        box_of(d, 2, 1 + i, z, colour)
for z, some in ((5, (0, 1, 2)), (6, (3, 4)), (8, (0, 2, 5)), (9, (1, 4))):
    books(d, 2, 4, z, "east", some)
rug(d, 6, 10, 8, 11, 1, ("purple", "magenta"), "checks")
chorus(d, 8, 2, 5, 2, pot=True)
for x, z in ((5, 9), (11, 6), (11, 10), (3, 5)):
    d.set(x, 6, z, "lamp")

# ---- On the right: the kitchen, with everything two blocks up
for z in range(4, 10):
    d.set(12, 1, z, "trim")
for z, block in ((4, "cherry_planks"), (5, "smoker[facing=west,lit=false]"), (6, "smoker[facing=west,lit=false]"), (7, "cherry_planks"), (8, "stonecutter[facing=west]"), (9, "cherry_planks")):
    d.set(12, 2, z, block)
d.set(12, 3, 7, "decorated_pot[facing=west]")
d.set(12, 3, 4, "flower_pot")
shelf(d, 12, 4, 4, "west", "cherry")
shelf(d, 12, 4, 9, "west", "cherry")
for z in (10, 11):
    shelf(d, 10, 4, z, "east", "cherry")
for x, y, z in ((12, 1, 11), (12, 2, 11), (11, 1, 11)):
    d.set(x, y, z, "barrel[facing=up]")
box_of(d, 10, 1, 11, "magenta")
d.set(12, 1, 2, "composter[level=3]")

# ---- Under the stairs: a doorway for small people behind a cloth, and the best thing they had
d.clear(3, 1, 3, 3, 2, 3)
banner(d, 3, 3, 4, "south", "magenta")
for x, y in ((2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (4, 2), (5, 2), (6, 2), (2, 2), (3, 2), (2, 3), (3, 3), (4, 3)):
    d.clear(x, y, 2, x, y, 2)
d.set(6, 1, 2, "melon")
d.set(6, 2, 2, "purple_candle[candles=1,lit=false]")
d.set(5, 0, 2, "lamp")
d.set(5, 1, 2, "pink_carpet")
d.set(4, 1, 2, "magenta_carpet")
d.loot(2, 1, 2, "home", "east")

# ---- In the middle: the children. On the post of their door are three marks for one of them and two for the other
d.box(4, 7, 3, 9, 11, 3, "wall")
d.box(4, 7, 4, 4, 11, 8, "wall")
d.clear(4, 7, 6, 4, 9, 6)
for z in (5, 7):
    d.box(4, 7, z, 4, 9, z, "wood_beam[axis=y]")
d.set(4, 10, 6, "wood_beam[axis=z]")
for y in (7, 8, 9):
    d.set(5, y, 7, "polished_blackstone_button[face=wall,facing=east]")
for y in (7, 8):
    d.set(5, y, 5, "wood_button[face=wall,facing=east]")
bed(d, 7, 7, 4, "east", "pink", length=3)
bed(d, 7, 7, 8, "east", "purple", length=3)
for y, colour in ((7, "white"), (8, "pink")):
    box_of(d, 5, y, 4, colour)
box_of(d, 6, 7, 4, "magenta")
d.set(6, 8, 4, "waxed_oxidized_copper_golem_statue[copper_golem_pose=sitting,facing=south]")
box_of(d, 5, 7, 8, "purple")
d.set(5, 8, 8, "potted_dead_bush")
table(d, 9, 7, 6, "yellow_wool")
d.set(9, 7, 7, "magenta_wool")
seat(d, 8, 7, 6, "east", "cherry")
rug(d, 6, 5, 7, 7, 7, ("magenta", "pink"), "checks")
d.set(7, 11, 6, "iron_chain[axis=y]")
d.set(7, 10, 6, "end_rod[facing=down]")
for x, z in ((3, 6), (6, 8), (8, 4)):
    d.set(x, 12, z, "lamp")
d.clear(3, 7, 9, 3, 9, 9)

# ---- At the top: the two of them, their work and a door to the garden in the middle
for z, colour in ((5, "purple"), (6, "magenta")):
    bed(d, 3, 13, z, "east", colour, length=4)
d.box(3, 13, 3, 3, 13, 4, "wood_fence")
for x in (5, 6):
    high_table(d, x, 13, 2)
d.set(6, 15, 2, "cartography_table")
d.set(5, 15, 2, candles(2, "magenta"))
high_seat(d, 5, 13, 3, "north")
books(d, 4, 17, 2, "south", (0, 1, 3, 4, 5))
books(d, 5, 17, 2, "south", (2, 3))
d.loot(6, 13, 3, "home", "west")
d.clear(7, 13, 4, 7, 15, 4)
d.box(7, 13, 3, 7, 16, 3, "accent")
d.box(7, 13, 5, 7, 16, 5, "accent")
d.set(4, 18, 4, "lamp")
d.set(6, 18, 5, "lamp")

# ---- The gardens
for x, z, height in ((12, 3, 1), (12, 5, 2), (12, 7, 1), (6, 12, 1), (8, 12, 2)):
    chorus(d, x, 8, z, height, pot=True)
chorus(d, 12, 8, 11, 3, ("west", "north"), pot=True)
high_table(d, 9, 7, 12)
d.set(9, 9, 12, "decorated_pot[facing=south]")
high_seat(d, 10, 7, 12, "west")
seat(d, 9, 7, 11, "south", "cherry")
chorus(d, 10, 14, 2, 2, pot=True)
chorus(d, 10, 14, 4, 1, pot=True)
chorus(d, 10, 14, 6, 2, ("south", "west"), pot=True)
high_seat(d, 9, 13, 3, "south")
chorus(d, 5, 20, 5, 2, ("west", "south", "east"), pot=True)
high_seat(d, 6, 19, 2, "north")                             # from here they looked over the edge
high_seat(d, 4, 19, 2, "north", "purple_wool")
d.set(5, 19, 2, "lodestone")
d.set(5, 20, 2, "waxed_lightning_rod[facing=north]")
finish(d, den=(4, 1, 2), nursery=(6, 7, 6), top=(3, 13, 2), roof=(3, 19, 4), garden=(8, 13, 3), terrace=(11, 7, 6))
