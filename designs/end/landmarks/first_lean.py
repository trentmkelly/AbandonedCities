from settlers import *

# One room between a boulder and a curved wall. The bed stands in the rock. Upstairs there is a floor, a piece of wall, the ribs of a
# roof, and everything one needs to go on tomorrow.
S = 13
d = Design("first_lean", "Boulder house", type="home_first", size=S, world="end")
CX, CZ = 5, 6

boulder = sculpt.blend(1.0, sculpt.egg((9.0, 1.5, 5.6), (3.3, 5.6, 4.6)), sculpt.egg((8.6, 6.8, 4.9), (2.7, 3.6, 3.0)), sculpt.egg((7.7, 9.8, 4.6), (1.9, 1.9, 1.7)),
                       sculpt.egg((9.8, .6, 10.0), (1.9, 2.0, 1.7)))
rock = {(x, y, z) for x, y, z in cells(S, boulder, 1, 13) if x < 12}
OUT, IN = disc(CX, CZ, 4.5), disc(CX, CZ, 3.7)

d.box(0, 0, 0, 12, 0, 12, "grass")
for x, z in OUT:
    d.set(x, 0, z, "floor" if (x, z) in IN else "foundation")
    if (x, z) not in IN:
        d.box(x, 1, z, x, 4, z, "wall")
    d.set(x, 5, z, "floor" if (x, z) in IN else "trim")
for at in rock:
    d.set(*at, "grass")
for x, z in IN:                                             # the rock is cut away where it was in the way of the room
    for y in range(1, 5):
        if x < 8:
            d.clear(x, y, z, x, y, z)

# ---- The ribs. The first two are done and half covered, the third is under way, and of the fourth there is only the foot
def arc(upto=1.0):
    """The places of a rib in x and y, each touching the next."""
    got = []
    for a in np.arange(0, 84, .5):
        x, y = math.floor(9.1 - 7.5 * math.cos(math.radians(a))), math.floor(6 + 6.9 * math.sin(math.radians(a)))
        if (x, y) not in got:
            if got and x != got[-1][0] and y != got[-1][1]:
                got.append((got[-1][0], y))
            got.append((x, y))
    return got[:round(len(got) * upto)]


for z, upto in ((3, 1), (6, 1), (8, .62)):
    for x, y in arc(upto):
        if (x, y, z) not in rock:
            d.set(x, y, z, "wall")
for z in (2, 3, 4, 5):                                      # the skin, laid from the foot up
    for x, y in arc((.62, .8, .8, .5)[z - 2]):
        if z != 3 and (x - 1, y, z) not in rock:
            d.set(x, y, z, "roof")
for x, y, z in ((3, 6, 2), (4, 6, 2), (5, 6, 2), (6, 6, 2), (3, 7, 2), (4, 7, 2), (5, 7, 2), (4, 8, 2), (2, 6, 9), (2, 6, 8), (1, 6, 7), (1, 7, 7)):
    d.set(x, y, z, "wall")
d.set(3, 8, 2, "wall")
d.set(5, 8, 2, slab("smooth_quartz"))
for x in (3, 4, 6, 7):
    d.set(x, 6, 10, "wood_fence")

# ---- The door and a window on every side but one
d.box(4, 1, 10, 6, 4, 10, "wall")
d.door(5, 1, 10, "north")
d.set(5, 3, 10, SEA)
for x in (4, 6):
    d.box(x, 1, 11, x, 3, 11, "trim_wall")
d.box(4, 4, 11, 6, 4, 11, slab("roof"))
eye(d, 1, 3, 5, "west")
eye(d, 5, 3, 2, "north")
d.set(2, 3, 9, SEA)
d.box(3, 2, 10, 3, 3, 10, SEA)
climb(d, 2, 1, 8, "north", 5)
d.box(3, 6, 5, 3, 6, 8, "wood_fence")

# ---- The room: kitchen, table, and the bed in the rock
d.set(3, 1, 3, "barrel[facing=up]")
d.set(4, 1, 3, "smoker[facing=south,lit=false]")
d.set(5, 1, 3, "birch_planks")
d.set(5, 2, 3, "decorated_pot[facing=south]")
d.set(6, 1, 3, "water_cauldron[level=2]")
shelf(d, 7, 3, 3, "south", "birch")
d.set(7, 1, 3, "birch_planks")
d.set(7, 2, 3, "cake[bites=1]")
d.clear(8, 1, 5, 10, 3, 6)
for z in (5, 6):
    bed(d, 8, 1, z, "east", "cyan")
    d.set(10, 1, z, "birch_planks")
d.set(10, 2, 5, candles(2, "white"))
d.set(10, 2, 6, "potted_azalea_bush")
d.set(9, 4, 6, "lamp")
d.box(7, 1, 4, 7, 3, 4, "trim_wall")
d.loot(7, 1, 8, "home", "west")
table(d, 5, 1, 6, candles(1))
table(d, 5, 1, 7, "decorated_pot[facing=south]")
seat(d, 4, 1, 6, "east")
seat(d, 6, 1, 7, "west", "smooth_quartz")
rug(d, 5, 8, 6, 9, 1, ("light_blue", "white"), "checks")
d.set(4, 5, 5, "lamp")
d.set(6, 5, 8, "lamp")
for y, block in ((1, "barrel[facing=east]"), (2, "light_blue_wool")):
    d.set(2, y, 5, block)
d.set(2, 1, 6, "white_wool")

# ---- Upstairs, where work stopped for the evening
for x, y, z in ((3, 6, 3), (4, 6, 3), (3, 7, 3)):
    d.set(x, y, z, "roof")
d.set(4, 7, 3, slab("roof"))
d.set(5, 6, 3, "smooth_quartz")
d.set(6, 6, 9, "stonecutter[facing=north]")
d.set(5, 6, 9, "crafting_table")
d.set(7, 6, 8, "smooth_quartz")
d.set(7, 7, 8, "smooth_quartz_slab[type=bottom]")
d.loot(4, 6, 9, "home", "north")
for y in (6, 7, 8):                                         # to reach the crest
    d.set(5, y, 5, "scaffolding[bottom=false,distance=0]")
d.box(3, 6, 9, 3, 8, 9, "wood_log[axis=y]")                 # the winch, with a load that is still on its way up
for z in (8, 9, 10, 11):
    d.set(3, 9, z, "wood_beam[axis=z]")
d.set(3, 10, 9, "wood_fence")
chain(d, 3, 4, 8, 11)
d.set(3, 3, 11, "roof")
seat(d, 6, 6, 7, "east")
d.clear(6, 7, 5, 8, 8, 5)                                   # a hollow in the rock, and in it what they brought along
d.set(8, 7, 5, "mycelium")
d.set(8, 8, 5, "red_mushroom")
d.set(8, 9, 5, "lamp")

# ---- Outside
top = max(y for x, y, z in rock if (x, z) == (9, 4))
chorus(d, 9, top + 1, 4, 2, ("east", "north"))
for z in (11, 12):
    d.set(5, 0, z, "paving")
d.set(6, 0, 12, "paving_2")
d.set(4, 0, 11, "paving_2")
for x, y, z, block in ((1, 1, 10, "roof"), (1, 1, 11, "wall"), (2, 1, 11, "roof"), (1, 2, 11, slab("roof")), (8, 1, 11, "decorated_pot[facing=south]")):
    d.set(x, y, z, block)
finish(d, floor=(5, 6, 7), bed=(7, 1, 6))
