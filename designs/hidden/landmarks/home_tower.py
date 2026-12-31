from cosy import *

# A tower for one careful person: walls two blocks thick at the foot, one room on each floor, and pigeons under the hat
S = 13
CX, CZ = 6, 5
d = Design("home_tower", "Tower house", type="home", size=S, world="hidden")
TOWER, FOOT = rect(3, 2, 9, 8, cut=1), rect(2, 1, 10, 9, cut=1)
ROOM = rect(4, 3, 8, 7)

d.box(0, 0, 0, 12, 0, 12, lambda x, y, z: "floor" if (x, z) in ROOM else "wall" if (x, z) in FOOT else "grass")
for x, z in ((6, 12), (6, 11), (5, 11), (5, 10), (6, 10), (4, 11), (7, 11), (5, 12), (7, 12)):
    d.set(x, 0, z, "paving")

# ---- The walls lean in as they rise
fill(d, FOOT - ROOM, 1, 1, "foundation")
fill(d, TOWER - ROOM, 2, 10, "wall")
for x, z in FOOT - TOWER:
    d.set(x, 2, z, "wall")
    for side in ORDER:
        if step(x, z, side) in TOWER:
            d.set(x, 3, z, stairs("trim", side))
            break
for y in (4, 8):
    fill(d, TOWER - ROOM, y, y, "accent")
    fill(d, ROOM, y, y, "floor")
for x, z in ((3, 3), (3, 7), (9, 3), (9, 7), (4, 2), (8, 2), (4, 8), (8, 8)):      # corner stones, every other one
    for y in range(5, 11, 2):
        d.set(x, y, z, "trim")

# ---- The hat, pointed and without a brim
for i in range(3):
    d.box(3 + i, 11 + i, 2 + i, 9 - i, 11 + i, 2 + i, stairs("roof", "south"))
    d.box(3 + i, 11 + i, 8 - i, 9 - i, 11 + i, 8 - i, stairs("roof", "north"))
    d.box(3 + i, 11 + i, 3 + i, 3 + i, 11 + i, 7 - i, stairs("roof", "east"))
    d.box(9 - i, 11 + i, 3 + i, 9 - i, 11 + i, 7 - i, stairs("roof", "west"))
d.set(CX, 13, CZ, LAMP)
for x, z in FOOT - TOWER:                                   # a ring of slabs below it, for the birds to sit on
    if (x, z) not in ((3, 2), (9, 2), (3, 8), (9, 8)) and (x + z) % 2 == 1:
        d.set(x, 8, z, slab("trim", top=True))

# ---- The door, two blocks deep, and the disc of stone that would shut it
d.clear(5, 1, 8, 5, 3, 9)
d.set(5, 3, 8, "yellow_stained_glass")
d.door(5, 1, 8, "north", open=True)
for x in (4, 6):
    d.box(x, 1, 9, x, 3, 9, "trim")
    d.set(x, 1, 10, stairs("trim", "north"))
d.set(5, 3, 9, slab("trim", top=True))
d.box(4, 4, 9, 6, 4, 9, slab("roof"))
d.set(7, 2, 9, LAMP)
rolling_door(d, 7, 1, 7, "north")

# ---- Windows like slits below, round above, and holes for the pigeons
for x, z, side in ((2, 5, "west"), (10, 5, "east"), (6, 1, "north")):
    a, b = step(x, z, opposite(side))
    d.clear(x, 2, z, x, 3, z)
    d.box(a, 2, b, a, 3, b, "orange_stained_glass_pane")
    d.set(x, 1, z, "foundation")
round_window(d, 6, 6, 8, "south")
for x, z, side in ((3, 5, "west"), (9, 5, "east"), (6, 2, "north")):
    window(d, x, 6, z, side, height=1, glass="orange_stained_glass_pane", box="torchflower" if side != "north" else "fern")
for x, z, side in [(x, 8, "south") for x in (5, 6, 7)] + [(x, 2, "north") for x in (5, 6, 7)] + [(3, z, "west") for z in (4, 5, 6)] + [(9, z, "east") for z in (4, 5, 6)]:
    y = 10 if (x if side in ("south", "north") else z) == (6 if side in ("south", "north") else 5) else 9
    d.clear(x, y, z, x, y, z)
    a, b = step(x, z, side)
    d.set(a, y - 1, b, slab("trim", top=True))

# ---- Stairs wind up along the walls
climb(d, 4, 1, 7, "north", roof=8)
climb(d, 4, 5, 3, "east", roof=11)
d.box(5, 5, 5, 5, 5, 7, "wood_fence")

# ---- Below: he cooks, eats and reads at one table
stove(d, 8, 1, 3, "west")
d.set(7, 1, 3, slab("wood", top=True))
d.set(7, 2, 3, "potted_fern")
d.set(6, 1, 3, "barrel[facing=up]")
d.loot(8, 1, 4, "pantry", "west")
table(d, 7, 1, 5, "cake[bites=1]")
table(d, 8, 1, 5, candles(3))
seat(d, 6, 1, 5, "east")
shelf(d, 5, 3, 3, "south")
shelf(d, 6, 3, 3, "south")
rug(d, 5, 4, 7, 6, 1, ("orange", "brown"), "checks")
d.set(6, 3, 5, "lantern[hanging=true]")

# ---- In the middle: a bed, and books up to the ceiling
d.bed(7, 5, 7, "east", "orange")
d.set(8, 5, 6, "barrel[facing=up]")
d.set(8, 6, 6, candles(2))
for y, some in ((5, (0, 1, 2, 4)), (6, (1, 2, 5)), (7, (0, 3, 4))):
    books(d, 8, y, 4, "west", some)
books(d, 8, 5, 3, "south")
rug(d, 5, 4, 7, 6, 5, ("yellow", "orange"))
d.set(6, 5, 7, "orange_wool")
d.set(6, 7, 5, "lantern[hanging=true]")
tapestry(d, 8, 7, 5, "west", "orange") if d.get(9, 7, 5) else None

# ---- Above: the pigeons have the better room
for x, z, block in ((8, 7, "hay_block"), (4, 7, "hay_block"), (7, 7, "brown_wool"), (8, 4, slab("wood")), (8, 6, slab("wood")), (4, 6, slab("wood")), (4, 4, slab("wood"))):
    d.set(x, 9, z, block)
d.set(8, 10, 7, "brown_carpet")
d.set(4, 10, 7, "white_carpet")
d.box(5, 9, 4, 7, 9, 4, "waxed_copper_bars")
d.set(5, 9, 7, "composter[level=4]")
d.loot(6, 9, 7, "home", "north")
d.set(6, 12, 5, "wood_fence")
d.set(6, 11, 5, "lantern[hanging=true]")
d.life(5, 9, 5, "parrot")
d.life(7, 9, 6, "parrot")

# ---- The garden: vegetables in rows, a wall to sit on, a tree
for z in (1, 3, 5, 7):
    d.set(0, 0, z, "farmland[moisture=7]")
    d.set(0, 1, z, "carrots[age=7]" if z % 4 == 1 else "beetroots[age=3]")
    d.set(12, 0, z, "farmland[moisture=7]")
    d.set(12, 1, z, "potatoes[age=7]" if z % 4 == 1 else "wheat[age=7]")
for x in (0, 1, 2, 10, 11, 12):
    d.set(x, 1, 12, "trim_wall" if x not in (2, 10) else "trim")
d.set(2, 2, 12, "potted_torchflower")
d.set(10, 2, 12, "potted_flowering_azalea_bush")
d.box(11, 1, 10, 11, 2, 10, "wood_log[axis=y]")
for x, y, z in ((11, 3, 10), (10, 3, 10), (12, 3, 10), (11, 3, 11), (11, 3, 9), (11, 4, 10), (12, 3, 11), (12, 3, 9), (11, 4, 9), (10, 3, 9)):
    d.set(x, y, z, BLOSSOM if (x + y + z) % 3 else LEAVES)
seat(d, 9, 1, 11, "west")
d.set(1, 1, 10, "beehive[facing=south,honey_level=4]")
d.set(2, 1, 10, "composter[level=7]")
for x, z in rect(0, 0, 12, 12):
    if d.get(x, 0, z) == "grass":
        bed_of(d, x, 0, z, chance=.5)
finish(d, bed=(6, 5, 5), loft=(6, 9, 5))
