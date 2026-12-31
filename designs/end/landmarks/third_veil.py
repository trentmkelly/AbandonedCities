from tall_homes_kit import *

# A tall narrow house that stands behind a veil of piers and chains. Dark inside, up to the last room
S, C = 13, 6
d = Design("third_veil", "Veiled house", type="home_third", size=S, world="end")
HOUSE, ROOM = rect(3, 3, 9, 9), rect(4, 4, 8, 8)
FLOORS = (7, 14, 21)
BEAM = 18

for x, z in rect(0, 0, 12, 12):
    d.set(x, 0, z, "paving" if x == C and z > 9 else "paving_2" if rect(1, 1, 11, 11) - rect(2, 2, 10, 10) >= {(x, z)} else "paving" if (x, z) in rect(2, 2, 10, 10) else "grass")
fill(d, HOUSE, 0, 0, "foundation")
fill(d, ROOM, 0, 0, "floor")

# ---- The house: smooth, with its corners cut and one thin rib on every side
fill(d, HOUSE - ROOM, 1, 20, "roof")
fill(d, HOUSE - ROOM, 21, 28, "wall")
for x in (3, 9):
    for z in (3, 9):
        d.box(x, 1, z, x, 28, z, "trim_wall")
fill(d, HOUSE - ROOM, 1, 1, "foundation")
for y in FLOORS:
    fill(d, ROOM, y, y, "floor")
for y in (21,):
    fill(d, HOUSE - ROOM, y, y, "accent")
# The room on top: tall lancets of glass, one beside the other
for side in ORDER:
    x, z = step(C, C, side, 3)
    for a in (-2, -1, 0, 1, 2):
        bx, bz = step(x, z, right(side), a)
        high = 28 - abs(a)
        if a % 2 == 0:
            d.box(bx, 23, bz, bx, high - 1, bz, "purple_stained_glass" if a else "magenta_stained_glass")
        else:
            d.box(bx, 22, bz, bx, 28, bz, "trim")
top = upturned(d, 2, 2, 10, 10, 29, core=lambda x, z: "lamp" if abs(x - C) + abs(z - C) == 2 else "roof")

# ---- The veil
PIERS = (1, 4, 8, 11)
RING = rect(1, 1, 11, 11) - rect(2, 2, 10, 10)
for x, z in RING:
    along = z if x in (1, 11) else x
    corner = x in (1, 11) and z in (1, 11)
    if along in PIERS:
        d.box(x, 1, z, x, 9, z, "wall")
        d.set(x, 1, z, "foundation")
        d.box(x, 10, z, x, BEAM - 1, z, "trim_wall")
        d.box(x, BEAM, z, x, BEAM + 1, z, "roof")
        d.set(x, BEAM + 2, z, "trim_wall")
        d.set(x, BEAM + 3, z, "trim_wall" if corner else rod())
        if corner:
            d.set(x, BEAM + 4, z, rod())
        inward = opposite(side_of(x, z, C, C))
        if not corner:                                      # held to the house
            a, b = step(x, z, inward)
            d.set(a, BEAM, b, stairs("trim", inward, top=True))
    else:
        d.set(x, BEAM, z, "trim")
        front = z == 11
        away = min(abs(along - pier) for pier in PIERS)
        if 4 < along < 8:
            end = {5: 9, 6: 12, 7: 9}[along] if front else {5: 5, 6: 7, 7: 5}[along]
        else:
            end = 4 + (along * 5 + (x == 1) * 2 + (z == 1) * 3) % 3
        for y in range(end, BEAM):
            d.set(x, y, z, CHAIN)
        d.set(x, end - 1, z, rod("down") if along % 2 == 0 or front else None)
d.clear(C, 1, 9, C, 4, 9)
d.set(C, 34, C, rod())
d.set(C, 5, 9, "trim")

# ---- The stairs keep to the walls
UP = [(4, 7), (4, 6), (4, 5), (4, 4), (5, 4), (6, 4), (7, 4), (8, 4), (8, 5)]
for y in (0,) + FLOORS[:2]:
    wind(d, UP, y + 1)
for x in (5, 6, 7):
    d.set(x, 22, 5, "wood_fence")

# ---- By the door: a table, one seat, and hooks high up
high_table(d, [(8, 5), (8, 6), (8, 7)], 1, [(8, 5), (8, 7)])
high_seat(d, 8, 1, 8, "north", "purple_carpet")
d.set(8, 4, 6, "flower_pot")
d.loot(7, 1, 4, "home", "south")
d.set(6, 1, 4, "black_shulker_box[facing=up]")
d.set(5, 1, 4, "purple_shulker_box[facing=up]")
for x in (5, 7):
    d.set(x, 5, 8, "tripwire_hook[facing=north]")

# ---- Above it a room to sit in the dark: books under the ceiling, and a mirror behind cloth
d.box(10, 1, 7, 10, 17, 7, "trim")
d.box(9, 8, 7, 9, 10, 7, "white_concrete")
d.box(8, 8, 7, 8, 10, 7, MIRROR)
d.box(8, 8, 8, 8, 11, 8, "wood")
d.box(8, 8, 6, 8, 11, 6, "wood")
d.set(8, 11, 7, "wood")
d.set(7, 11, 7, "black_wool")
d.set(7, 10, 7, "black_wool")
d.set(7, 9, 7, "black_wool")
for x in (5, 6, 7):
    books(d, x, 13, 8, "north", ((0, 1, 2, 4), (3, 5), (0, 1, 3, 4, 5))[x - 5])
high_seat(d, 6, 8, 8, "north", "purple_carpet")

# ---- The bed, and the last flight
narrow_bed(d, 5, 15, 8, "east", "black", "purple")
d.set(8, 19, 7, "wood")
d.set(8, 20, 7, "white_shulker_box[facing=up]")
for x, y in ((5, 18), (7, 19)):
    d.set(x, y, 9, "tinted_glass")
for x, y, z in ((3, 11, 6), (9, 4, 6), (6, 12, 9), (3, 18, 6)):
    d.box(x, y, z, x, y + 1, z, "tinted_glass")

# ---- And there, in the light, it stands
d.set(C, 22, 6, "trim")
d.set(C, 23, 6, "grass_block")
for x, z in ((5, 6), (7, 6), (6, 7)):
    d.set(x, 22, z, stairs("trim", side_of(12 - x, 12 - z, C, C)))
high_seat(d, 6, 22, 8, "north", "purple_carpet")
d.loot(8, 22, 8, "home", "west")
chorus(d, 4, 22, 8, trunk=1)

# ---- By the way in
d.set(5, 1, 12, "trim_wall")
d.set(5, 2, 12, "carved_pumpkin[facing=south]")
marks(d, 7, 10, "south")
chorus(d, 3, 1, 12)
finish(d, below=(6, 1, 7), middle=(6, 8, 7), bed=(6, 15, 7), light=(8, 22, 7), veil=(2, 1, 6))
