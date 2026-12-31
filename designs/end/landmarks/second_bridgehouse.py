from tall_homes_kit import *

# Two slim towers, and the house that hangs between them. Whoever passes below is watched through the floor
S, C = 15, 7
d = Design("second_bridgehouse", "Bridge house", type="home_second", size=S, world="end")
WEST, EAST = rect(1, 5, 5, 9, cut=1), rect(9, 5, 13, 9, cut=1)
IN_WEST, IN_EAST = rect(2, 6, 4, 8), rect(10, 6, 12, 8)
HALL, IN_HALL = rect(4, 3, 10, 11), rect(5, 4, 9, 10)
FLOOR = 7

# ---- The ground, with the way through below
d.box(0, 0, 0, 14, 0, 14, "grass")
d.box(6, 0, 0, 8, 0, 14, lambda x, y, z: "paving_2" if x == 7 and z % 3 == 1 else "paving")
d.box(2, 0, 10, 6, 0, 11, "paving")
fill(d, WEST | EAST, 0, 0, "foundation")
fill(d, IN_WEST | IN_EAST, 0, 0, "floor")

# ---- The towers
for tower, room in ((WEST, IN_WEST), (EAST, IN_EAST)):
    fill(d, tower - room, 1, 12, "wall")
    fill(d, tower - room, 1, 1, "foundation")
for x, z in ((1, 7), (13, 7), (3, 5), (3, 9), (11, 5), (11, 9)):
    d.box(x, 2, z, x, 12, z, "accent")

# ---- The house between them
fill(d, HALL, FLOOR, FLOOR, "trim")
for x, z in rim(HALL) - WEST - EAST:
    d.box(x, 8, z, x, 12, z, "accent" if x in (4, 10) else "wall")
for x, z in IN_HALL:
    d.clear(x, 8, z, x, 12, z)
fill(d, IN_HALL | IN_EAST | IN_WEST, FLOOR, FLOOR, "floor")
# The great windows, front and back
for z, side in ((11, "south"), (3, "north")):
    for x, y in rect(5, 8, 9, 12, cut=1):
        d.set(x, y, z, "magenta_stained_glass" if abs(x - 7) + abs(y - 10) <= 1 else "purple_stained_glass")
    for x in (5, 9):
        for y in (8, 12):
            d.set(x, y, z, stairs("trim", "west" if x == 5 else "east", top=y == 12))
    d.box(5, 7, z + SIDES[side][1], 9, 7, z + SIDES[side][1], slab("trim", top=True))
# Its keel, and the brackets that carry what reaches out of the towers
for z in range(4, 11):
    for x in (6, 7, 8):
        d.set(x, 6, z, stairs("trim", "south" if z == 4 else "north", top=True) if z in (4, 10) else "trim")
    if z in (6, 7, 8):
        d.set(6, 5, z, stairs("trim", "west", top=True))
        d.set(8, 5, z, stairs("trim", "east", top=True))
for x in (4, 10):
    for z, way, out in ((10, "north", 11), (4, "south", 3)):
        d.set(x, 6, z, "trim")
        d.set(x, 5, z, stairs("trim", way, top=True))
        d.set(x, 6, out, stairs("trim", way, top=True))

# ---- Its roof, bent up at the eaves
for x in range(4, 11):
    for z, way, out in ((C - 1, "south", -1), (C + 1, "north", 1)):
        d.set(x, 13, z + 4 * out, "roof" if x in (4, 10) else slab("roof", top=x in (5, 9)))
        for i in range(3):
            d.set(x, 13 + i, z + out * (3 - i), stairs("roof", way))
        d.set(x, 16, z, "roof")
        d.set(x, 17, z, stairs("roof", way))
    d.set(x, 17, C, "roof")
    d.set(x, 18, C, slab("roof"))
fill(d, IN_HALL, 13, 13, "wood")
for x in (4, 10):
    for z in (2, 12):
        d.set(x, 14, z, "trim_wall")
        d.set(x, 15, z, rod())

# ---- The heads of the towers, wider than their stems
def head(x1, x2, high, open_deck):
    outer, inner = rect(x1, 4, x2, 10), rect(x1 + 1, 5, x2 - 1, 9)
    for x in range(x1, x2 + 1):
        for z, way in ((4, "south"), (10, "north")):
            if d.get(x, 12, z) is None:
                d.set(x, 12, z, stairs("trim", way, top=True))
    for x, z in outer:
        d.clear(x, 14, z, x, 20, z)
    fill(d, outer, 13, 13, "accent")
    fill(d, inner, 13, 13, "floor")
    for x, z in rim(outer):
        corner = x in (x1, x2) and z in (4, 10)
        if open_deck:
            d.set(x, 14, z, "trim" if corner else "trim_wall")
            if corner:
                d.box(x, 15, z, x, high, z, "trim_wall")
        else:
            d.box(x, 14, z, x, high, z, "accent" if corner else "wall")


head(1, 5, 16, True)
top = upturned(d, 1, 3, 5, 11, 17, rise=2, core=lambda x, z: "lamp" if (x, z) == (3, 7) else "roof")
head(9, 13, 17, False)
for x, z, side in ((11, 10, "south"), (11, 4, "north"), (13, 7, "east"), (9, 7, "west")):
    round_window(d, x, 16, z, side)
top = upturned(d, 9, 3, 13, 11, 18, rise=2, core=lambda x, z: "lamp" if (x, z) == (11, 8) else "roof")
d.set(11, top + 1, 7, rod())
d.set(3, 21, 7, "trim_wall")

# ---- Doors
d.clear(3, 1, 9, 3, 3, 9)
d.set(3, 4, 9, "lamp")
for x in (2, 4):
    d.box(x, 1, 10, x, 3, 10, "trim_wall")
d.box(2, 4, 10, 4, 4, 10, slab("roof"))
d.clear(9, 1, 7, 9, 3, 7)
for x, z in ((1, 7), (13, 7), (3, 5), (11, 5), (11, 9)):
    d.box(x, 3, z, x, 4, z, "purple_stained_glass")
for x in (1, 13):
    d.box(x, 9, 7, x, 11, 7, "magenta_stained_glass")

# ---- Winding stairs in the western tower, all the way up
RING = [(2, 8), (2, 7), (2, 6), (3, 6), (4, 6), (4, 7), (4, 8), (3, 8)]
d.box(3, 1, 7, 3, 13, 7, "trim")
wind(d, (RING * 2)[:12], 1)
wind(d, [(4, 7), (4, 8), (3, 8), (2, 8), (2, 7), (2, 6), (3, 6), (4, 6), (4, 7), (4, 8), (3, 8)], 8)

# ---- In the eastern tower: at its foot what the house needs, above it the bed, and on top the smallest
d.clear(10, 1, 6, 12, 5, 8)
fill(d, IN_EAST, 6, 6, "wood")
d.set(11, 6, 7, "lamp")
d.loot(12, 1, 6, "home", "west")
d.set(12, 1, 7, "barrel[facing=up]")
d.set(12, 2, 7, "barrel[facing=west]")
d.set(12, 1, 8, "purple_shulker_box[facing=up]")
d.set(11, 1, 8, "white_shulker_box[facing=up]")
d.set(12, 4, 8, CHAIN)
d.set(12, 5, 8, CHAIN)
d.set(10, 1, 6, "loom[facing=south]")
for y in range(8, 14):
    d.set(11, y, 6, "ladder[facing=south]")
long_bed(d, 10, 8, 8, "east", "magenta")
d.set(12, 12, 8, "lamp")
d.set(10, 12, 6, "wood_shelf[facing=south]")
d.set(12, 8, 6, "wood")
d.set(12, 9, 6, "potted_dead_bush")
long_bed(d, 10, 14, 9, "east", "purple", length=2)
d.set(12, 14, 9, "white_shulker_box[facing=up]")
for x in (10, 12):                                          # the house itself, made by a child
    d.set(x, 14, 5, "trim_wall")
    d.set(x, 15, 5, slab("roof"))
d.set(11, 14, 5, slab("trim", top=True))
d.set(11, 15, 5, slab("roof"))
d.loot(12, 14, 7, "home", "west")
marks(d, 10, 7, "east", heights=(14, 15))

# ---- The house: cooking at the back, a long seat at the front, and between them a window in the floor
for z in (6, 7, 8):
    d.set(7, 7, z, "magenta_stained_glass")
    d.set(7, 6, z, None)
for z in (5, 9):
    d.set(7, 6, z, "lamp")
for x, z in rect(5, 5, 9, 9):
    if x != 7 or z not in (6, 7, 8):
        d.set(x, 8, z, "purple_carpet" if (x + z) % 2 else "black_carpet") if (x, z) != (5, 6) else None
for x in range(5, 10):
    d.set(x, 8, 10, "magenta_wool" if x % 2 else "purple_wool")
table(d, 9, 8, 9)
d.set(9, 10, 9, "potted_dead_bush")
chair(d, 5, 8, 9, "east", "white_wool")
vessel(d, 5, 8, 4)
d.set(6, 8, 4, "smoker[facing=south]")
d.set(7, 8, 4, "wood")
d.set(8, 8, 4, "barrel[facing=up]")
d.set(8, 9, 4, "cake[bites=2]")
books(d, 9, 8, 4, "south")
d.set(9, 9, 4, "magenta_shulker_box[facing=up]")
for x in (6, 8):
    d.set(x, 12, 7, CHAIN)
    d.set(x, 11, 7, "lamp" if x == 6 else CHAIN)
d.set(8, 10, 7, "lamp")

# ---- On the open deck, two places to sit
chair(d, 4, 14, 9, "west", "purple_wool")
chair(d, 4, 14, 5, "west", "magenta_wool")

# ---- Below, by the doors
d.set(5, 1, 10, "trim_wall")
d.set(5, 2, 10, "carved_pumpkin[facing=south]")
for z in (6, 8):                                            # somebody waits here for somebody
    d.set(8, 1, z, "wood_stairs[facing=east]") if z == 8 else None
chorus(d, 12, 1, 11, trunk=1)
chorus(d, 10, 1, 11)
chorus(d, 2, 1, 3)
finish(d, hall=(7, 8, 7), deck=(3, 14, 9), child=(10, 14, 7), store=(10, 1, 7), under=(7, 1, 3))
