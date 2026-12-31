from cosy import *

# The street goes straight through this house. Below are two legs with a room in each, above the arch hangs the big room, and
# on top of everything stands a long table under striped cloth
S = 13
d = Design("home_arch", "House over a passage", type="home", size=S, world="hidden")
WEST, EAST = rect(0, 2, 4, 10), rect(8, 2, 12, 10)
UP = rect(3, 1, 9, 11)
F, R = 5, 9                                                 # the floor over the passage, and the roof

d.box(0, 0, 0, 12, 0, 12, "grass")
d.box(5, 0, 0, 7, 0, 12, lambda x, y, z: "cobbles" if x == 6 else "paving")
d.box(4, 0, 11, 8, 0, 12, "paving")
d.box(4, 0, 0, 8, 0, 1, "paving")
for leg in (WEST, EAST):
    fill(d, leg, 0, 0, "floor")
    fill(d, rim(leg), 1, F - 1, "wall")
    fill(d, leg, F, F, "flat_roof")
    fill(d, rim(leg), F, F, "accent")
    for x, z in leg:
        if x in (0, 12) and z in (2, 10):
            for y in range(1, F + 1):
                d.blocks.pop((x, y, z), None)
            d.set(x, 0, z, "grass")
            d.set(x, 1, z, BLOSSOM)
            a = 1 if x == 0 else 11
            b = 3 if z == 2 else 9
            d.box(a, 1, z, a, F, z, "wall")
            d.box(x, 1, b, x, F, b, "wall")

# ---- The room above the passage, resting on brackets that make the arch
fill(d, UP, F, F, "floor")
fill(d, rim(UP), F, F, "accent")
fill(d, rim(UP), F + 1, R - 1, "wall")
fill(d, UP, R, R, "flat_roof")
fill(d, rim(UP), R, R, "accent")
for x in (3, 9):
    for z in (1, 11):
        d.box(x, F + 1, z, x, R - 1, z, "trim")
for z in range(1, 12):
    for x, side in ((5, "west"), (7, "east")):
        d.set(x, F - 1, z, stairs("trim", side, top=True))
for z in (1, 11):
    for x in (4, 8):
        d.box(x, 1, z, x, F - 1, z, "trim")
    for x, side in ((3, "east"), (9, "west")):
        d.set(x, F, z, "accent")
        d.set(x, F - 1, z, stairs("trim", side, top=True))
        d.set(x, 1, z, stairs("trim", side))
for z in (4, 8):
    d.set(6, F - 1, z, "lantern[hanging=true]")
# The faces over the arch: a wide window like half a wheel
for z, side in ((11, "south"), (1, "north")):
    for x in range(4, 9):
        for y in (6, 7, 8):
            if (x - 6) ** 2 + (y - 6) ** 2 <= 5:
                d.set(x, y, z, "orange_stained_glass_pane" if (x - 6) ** 2 + (y - 6) ** 2 <= 2 or y == 6 else "yellow_stained_glass_pane")
    d.set(4, 7, z, stairs("trim", "west", top=True))
    d.set(8, 7, z, stairs("trim", "east", top=True))
    d.set(5, 8, z, stairs("trim", "west", top=True))
    d.set(7, 8, z, stairs("trim", "east", top=True))
    out = z + SIDES[side][1]
    for x in range(4, 9):
        d.set(x, F, out, "grass")
        d.set(x, F + 1, out, d.random.choice([LEAVES, BLOSSOM, "fern", "torchflower", "azalea"]))
    for x, n in ((4, 3), (8, 2)):
        vines(d, x, F - 1, out, n)
d.set(6, F + 1, 12, "torchflower")

# ---- The doors stand opposite each other in the passage
for x, way, hinge in ((4, "west", "left"), (8, "east", "right")):
    d.clear(x, 1, 6, x, 2, 6)
    d.door(x, 1, 6, way, hinge=hinge, open=x == 4)
    d.set(x, 3, 6, "yellow_stained_glass")
    d.set(x, 2, 4, LAMP)
    d.set(x, 2, 8, LAMP)
round_window(d, 0, 2, 6, "west")
round_window(d, 12, 2, 6, "east")
for x in (2, 10):
    window(d, x, 2, 10, "south", height=2, box=BLOSSOM)
    window(d, x, 2, 2, "north", height=2, box="fern")

# ---- The west leg: cooking and eating
stove(d, 1, 1, 4, "east")
d.set(1, 1, 5, slab("wood", top=True))
d.set(1, 2, 5, "potted_fern")
d.set(1, 1, 3, "barrel[facing=up]")
d.set(1, 2, 3, "decorated_pot[facing=east]")
shelf(d, 1, 3, 3, "east")
d.loot(3, 1, 3, "pantry", "west")
d.set(2, 1, 3, slab("wood", top=True))
d.set(2, 2, 3, "cake[bites=5]")
for z in (8, 9):
    table(d, 2, 1, z)
d.set(2, 2, 8, candles(3))
d.set(2, 2, 9, "orange_carpet")
for x, z, side in ((1, 8, "east"), (1, 9, "east"), (3, 9, "west"), (2, 7, "south")):
    seat(d, x, 1, z, side)
d.set(2, 4, 6, "lantern[hanging=true]")
rug(d, 2, 5, 3, 6, 1, ("orange", "brown"), "checks")
tapestry(d, 3, 3, 8, "west", "orange")

# ---- The east leg: a workshop, and the stairs
d.flight(11, 1, 8, "north", F)
d.set(9, 1, 3, "crafting_table")
d.set(9, 1, 4, "stonecutter[facing=east]")
d.set(10, 1, 3, "loom[facing=south]")
d.loot(9, 1, 9, "workshop", "north")
d.set(10, 1, 9, "wood_log[axis=x]")
d.set(11, 1, 9, "wood_log[axis=x]")
d.set(11, 2, 9, "yellow_wool")
shelf(d, 9, 3, 8, "east")
shelf(d, 9, 3, 3, "east")
d.set(10, 4, 6, "lantern[hanging=true]")
rug(d, 9, 5, 10, 7, 1, ("brown", "orange"), "stripes")

# ---- The gardens on the legs
for leg, x0, x1 in ((WEST, 0, 2), (EAST, 10, 12)):
    for x, z in rim(leg):
        if x0 <= x <= x1 and d.get(x, F, z):
            d.set(x, F + 1, z, slab("roof") if z not in (6,) else slab("roof"))
for z in range(3, 10):
    if z not in (5, 6):
        planter(d, 0, F, z, 0)
    if z % 2:
        d.set(12, F, z, "grass")
        d.set(12, F + 1, z, d.random.choice([LEAVES, BLOSSOM, "torchflower", "fern"]))
for x, y, z in ((1, F, 2), (2, F, 2), (10, F, 10), (11, F, 10)):
    d.set(x, y, z, "grass")
    d.set(x, y + 1, z, BLOSSOM if x % 2 else LEAVES)
for x, z, side in ((3, 4, "west"), (9, 3, "east")):
    d.clear(x, F + 1, z, x, F + 2, z)
    d.door(x, F + 1, z, opposite(side), open=side == "east")
for x, side in ((3, "west"), (9, "east")):
    window(d, x, F + 2, 7 if x == 9 else 3, side, glass="orange_stained_glass_pane", sill=None)
# ... and the stair to the table, over the western one
for i, z in enumerate((9, 8, 7, 6)):
    if i:
        d.box(2, F + 1, z, 2, F + i, z, "wall")
    d.set(2, F + 1 + i, z, stairs("trim", "north"))
d.box(2, F + 1, 5, 2, R - 1, 5, "wall")
d.set(2, R, 5, "accent")
d.clear(2, F + 1, 5, 2, R - 2, 5)
d.set(2, R - 1, 5, stairs("trim", "west", top=True))

# ---- The big room: beds at the back, a sofa at the front, and a grate in the floor to see who comes
d.set(6, F, 6, "waxed_copper_grate")
rug(d, 5, 5, 7, 7, F + 1, ("orange", "brown"))
d.blocks.pop((6, F + 1, 6), None)
for x, colour in ((5, "orange"), (6, "orange")):
    d.bed(x, F + 1, 3, "north", colour)
d.set(4, F + 1, 2, "barrel[facing=up]")
d.set(4, F + 2, 2, candles(2))
d.loot(7, F + 1, 2, "home", "south")
d.set(8, F + 1, 2, slab("wood", top=True))
d.set(8, F + 2, 2, "decorated_pot[facing=south]")
for x in (5, 6, 7):
    d.set(x, F + 1, 10, stairs("orange_wool", "south"))
d.set(8, F + 1, 10, "jukebox")
table(d, 6, F + 1, 8, "potted_torchflower")
for z, some in ((5, (0, 1, 4)), (6, (1, 2, 3, 5)), (8, (0, 2, 4))):
    books(d, 8, F + 1, z, "west", some)
d.set(8, F + 2, 6, candles(1))
d.set(5, R - 1, 5, "lantern[hanging=true]")
d.set(7, R - 1, 8, "lantern[hanging=true]")
tapestry(d, 4, R - 1, 8, "east", "yellow")

# ---- The roof: the long table for the whole street
edge = rim(UP)
for x, z in edge:
    if (x, z) != (3, 5):
        d.set(x, R + 1, z, slab("roof"))
for z in range(4, 10):
    table(d, 6, R + 1, z)
for z, top in ((4, "cake[bites=2]"), (5, "yellow_carpet"), (6, candles(3)), (7, "decorated_pot[facing=east]"), (8, "orange_carpet"), (9, candles(2, "orange"))):
    d.set(6, R + 2, z, top)
for z in (4, 5, 7, 8):
    seat(d, 5, R + 1, z, "east")
for z in (5, 6, 8, 9):
    seat(d, 7, R + 1, z, "west")
for x in (3, 9):
    for z in (2, 6, 10):
        d.box(x, R + 1, z, x, R + 3, z, "wood_fence")
for z in range(1, 12):
    colour = ("orange", "white", "brown", "white")[z % 4]
    for x in range(3, 10):
        d.set(x, R + 4 if x in (3, 4, 8, 9) else R + 3, z, f"{colour}_wool_slab[type={'bottom' if x in (3, 4, 8, 9) else 'top'}]")

for x, z in rect(0, 0, 12, 12):
    if d.get(x, 0, z) == "grass":
        bed_of(d, x, 0, z, chance=.55)
finish(d, west=(1, 6, 7), east=(10, 6, 6), above=(5, 6, 7), top=(8, 10, 6))
