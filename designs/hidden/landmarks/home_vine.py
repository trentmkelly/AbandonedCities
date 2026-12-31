from cosy import *

# Two round rooms that nobody has seen from outside for a long time. What the neighbours see is a hill of leaves, beams and berries
S = 13
d = Design("home_vine", "House under the vines", type="home", size=S, world="hidden")
A, B = disc(4, 4, 3.7), disc(9, 4, 2.3)
HOUSE = A | B
WALL, ROOM = rim(HOUSE), HOUSE - rim(HOUSE)
YARD, HIGH = 5, 8                                           # the layers of the two pergolas

d.box(0, 0, 0, 12, 0, 12, "grass")
for x, z in HOUSE:
    d.set(x, 0, z, "floor")
for x, z in rect(2, 8, 9, 11, cut=1) | {(6, 12), (5, 12), (7, 12), (10, 10), (10, 11), (4, 7)}:
    d.set(x, 0, z, "paving" if (x * 3 + z) % 7 else "cobbles")
fill(d, WALL, 1, 3, "wall")
fill(d, HOUSE, 4, 4, "flat_roof")

# ---- Door and windows: round, and deep in the green
d.clear(4, 1, 7, 4, 2, 7)
d.door(4, 1, 7, "north", open=True)
d.set(4, 3, 7, "yellow_stained_glass")
for x in (3, 5):
    d.set(x, 2, 7, "orange_stained_glass_pane")
    d.set(x, 3, 7, stairs("trim", "west" if x == 3 else "east", top=True))
round_window(d, 1, 2, 4, "west")
round_window(d, 11, 2, 4, "east", "yellow_stained_glass_pane")
round_window(d, 9, 2, 6, "south")
d.set(3, 2, 1, "yellow_stained_glass_pane")
d.set(5, 2, 1, "yellow_stained_glass_pane")

# ---- The way up: a stair at the edge of the yard, a deck, and a clearing on the roof
for x, z in rect(8, 7, 12, 7):
    d.set(x, 4, z, "floor")
d.box(8, 1, 7, 8, 3, 7, "trim")
d.box(12, 1, 7, 12, 3, 7, "trim")
d.flight(11, 1, 11, "north", 4, material="trim", under="wall")
d.box(11, 4, 7, 11, 4, 7, "floor")
WALK = {(11, 7), (10, 7), (9, 7), (9, 6), (9, 5), (9, 4), (8, 4), (7, 4), (8, 5), (10, 5), (10, 4), (7, 5), (6, 5), (6, 4)} | disc(4, 4, 1.5)

# ---- The green over the edge of the roof
around = {(x + a, z + b) for x, z in HOUSE | rect(8, 7, 12, 7) for a in (-1, 0, 1) for b in (-1, 0, 1)} - HOUSE - rect(8, 7, 12, 7)
FREE = {(4, 8), (3, 8), (5, 8), (11, 8), (11, 9)}
for x, z in sorted(around):
    if 0 <= x < S and 0 <= z < S and (x, z) not in FREE:
        d.set(x, 4, z, "grass")
        low = (x, z) in ((0, 4), (0, 3), (12, 4), (9, 8), (8, 8), (10, 8))
        vines(d, x, 3, z, 1 if low else d.random.choice((2, 3, 3)))
        d.set(x, 5, z, BLOSSOM if d.random.random() < .3 else LEAVES)
for x, z in sorted(HOUSE | rect(8, 7, 12, 7)):
    if (x, z) not in WALK:
        d.set(x, 4, z, "grass")
        if (x, z) not in ((2, 4), (4, 2), (2, 3)):
            d.set(x, 5, z, BLOSSOM if d.random.random() < .3 else LEAVES)
            if math.hypot(x - 4, z - 4) > 2.6 and d.random.random() < .45 and x < 8:
                d.set(x, 6, z, LEAVES)
        else:
            d.set(x, 5, z, "torchflower")
for x, z in WALK:
    if d.random.random() < .5 and x < 9:
        d.set(x, 5, z, "moss_carpet")
seat(d, 3, 5, 5, "east")
seat(d, 3, 5, 4, "east")
table(d, 5, 5, 3, candles(3))
d.set(3, 5, 3, "yellow_wool")

# ---- The high pergola, over the roof
for x, z in ((0, 1), (0, 7), (7, 1), (7, 7), (12, 1), (12, 7)):
    d.box(x, 5, z, x, HIGH - 1, z, "wood_fence")
    d.set(x, 4, z, "wood")
    if x == 12:
        d.box(x, 1, z, x, 4, z, "wood_log[axis=y]")
for z in (1, 4, 7):
    d.box(0, HIGH, z, 12, HIGH, z, log("wood_beam", "x"))
for x in range(0, 13, 2):
    d.box(x, HIGH + 1, 0, x, HIGH + 1, 8, slab("wood"))
for x in range(S):
    for z in range(9):
        n = math.sin(x * 1.3 + z * .7) + math.cos(z * 1.1 - x * .4)
        if d.get(x, HIGH + 1, z) is None and n > -1.1:
            d.set(x, HIGH + 1, z, BLOSSOM if (x + z) % 4 == 0 else LEAVES)
        elif d.get(x, HIGH + 1, z) and n > .1:
            d.set(x, HIGH + 1, z, "grass")
for x, z, n in ((2, 0, 3), (6, 0, 2), (10, 0, 3), (0, 3, 2), (12, 3, 3), (12, 5, 2), (0, 5, 3), (2, 8, 2), (6, 8, 3), (10, 8, 2), (4, 8, 1), (8, 8, 2), (3, 1, 1), (9, 1, 2), (5, 7, 2), (4, 4, 1), (8, 4, 1)):
    y = HIGH - 1 if d.get(x, HIGH, z) else HIGH
    vines(d, x, y, z, n)

# ---- The low one, over the yard, where they eat
for x, z in ((1, 12), (4, 12), (8, 12), (9, 9), (1, 9)):
    d.box(x, 1, z, x, YARD - 1, z, "wood_log[axis=y]" if z == 12 else "wood_fence")
d.box(0, YARD, 12, 9, YARD, 12, log("wood_beam", "x"))
for x in (0, 1, 3, 4, 7, 8, 9):
    d.set(x, YARD + 1, 12, BLOSSOM if x % 3 == 1 else LEAVES)
for x in (1, 3, 5, 7, 9):
    d.box(x, YARD, 9, x, YARD, 11, slab("wood"))
for x in range(0, 10):
    for z in range(9, 12):
        if d.get(x, YARD, z) is None and (x * 5 + z * 3) % 4:
            d.set(x, YARD, z, BLOSSOM if (x + z) % 3 == 0 else LEAVES)
for x, z, n in ((0, 12, 3), (2, 12, 2), (3, 12, 1), (9, 12, 3), (7, 12, 2), (5, 12, 1), (3, 10, 1), (7, 11, 1), (5, 9, 1), (9, 10, 2), (1, 10, 3)):
    vines(d, x, YARD - 1, z, n)
d.set(5, 4, 11, "lantern[hanging=true]")
d.set(5, 5, 11, slab("wood"))
for x in (3, 4, 5):
    table(d, x, 1, 10, {3: "cake[bites=2]", 4: candles(3), 5: "decorated_pot[facing=south]"}[x])
for x, z, side in ((3, 9, "south"), (5, 9, "south"), (3, 11, "north"), (4, 11, "north"), (6, 10, "west")):
    seat(d, x, 1, z, side)
d.set(1, 1, 10, "beehive[facing=east,honey_level=5]")
d.set(2, 1, 12, "azalea")
d.set(9, 1, 11, "composter[level=6]")
d.set(8, 1, 9, LAMP)

# ---- Inside, the round kitchen
stove(d, 4, 1, 2, "south")
d.set(3, 1, 2, slab("wood", top=True))
d.set(3, 2, 2, "potted_fern")
d.set(5, 1, 2, "barrel[facing=up]")
d.set(5, 2, 2, "decorated_pot[facing=south]")
d.loot(2, 1, 3, "pantry", "east")
d.set(2, 1, 5, "barrel[facing=east]")
d.set(2, 2, 5, candles(2))
shelf(d, 2, 3, 3, "east")
shelf(d, 2, 3, 5, "east")
d.set(4, 1, 4, slab("wood", top=True))
d.set(4, 2, 4, "decorated_pot[facing=south]")
seat(d, 3, 1, 4, "east")
seat(d, 5, 1, 4, "west")
rug(d, 3, 3, 6, 6, 1, ("orange", "yellow"))
d.set(6, 3, 4, "lantern[hanging=true]")
d.set(3, 3, 5, "spore_blossom")

# ---- and the round bedroom
d.bed(9, 1, 4, "north", "yellow")
d.bed(10, 1, 4, "north", "yellow")
d.loot(10, 1, 5, "home", "west")
d.set(8, 1, 3, "barrel[facing=up]")
d.set(8, 2, 3, candles(2, "orange"))
rug(d, 8, 4, 9, 5, 1, ("brown", "orange"), "checks")
d.set(9, 3, 5, "lantern[hanging=true]")
# Over the bed hangs a cloth. Something is behind it that they did not dare to throw away: it is wrapped in wool
d.clear(9, 2, 2, 9, 2, 2)
d.set(9, 2, 1, "amethyst_block")
d.set(9, 1, 1, "brown_wool")
d.box(8, 1, 1, 8, 3, 1, "wall")
d.box(10, 1, 1, 10, 3, 1, "wall")
d.box(8, 1, 0, 10, 3, 0, lambda x, y, z: "grass" if (x + y) % 3 else LEAVES)
d.set(9, 3, 1, "brown_wool")
d.set(9, 2, 2, "brown_wall_banner[facing=south]")

for x, z in rect(0, 0, 12, 12):
    if d.get(x, 0, z) == "grass" and (x, z) not in FREE:
        bed_of(d, x, 0, z, ["fern", "azalea", "short_grass", "flowering_azalea", "fern"], .6)
finish(d, roof=(4, 5, 4), yard=(6, 1, 9), bedroom=(8, 1, 5))
