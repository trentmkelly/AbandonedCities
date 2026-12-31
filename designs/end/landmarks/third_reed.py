from tall_homes_kit import *

# One round room above the other, and around them reeds of every height, grown together below and free above. The thickest is hollow
S, C = 13, 6
d = Design("third_reed", "Reed house", type="home_third", size=S, world="end")
BODY, ROOM = disc(C, C, 4.6), disc(C, C, 3.7)
WELL, SHAFT = disc(6, 3, 2.3), rect(5, 2, 7, 4)
# Middle, the layers where stem and head end, and that of the first joint
REEDS = [(2, 7, 25, 30, 6), (2, 3, 18, 22, 4), (4, 10, 20, 25, 7), (8, 10, 14, 18, 5), (10, 7, 18, 23, 3), (10, 3, 24, 28, 7)]

for x, z in rect(0, 0, 12, 12):
    d.set(x, 0, z, "paving" if 5 <= x <= 7 and z >= 10 else "grass")
fill(d, BODY, 0, 1, "foundation")
fill(d, BODY, 2, 15, "wall")
fill(d, BODY, 8, 8, "accent")
for x, z in ROOM:
    d.clear(x, 1, z, x, 15, z)
    d.box(x, 0, z, x, 8, z, lambda x, y, z: "floor" if y % 8 == 0 else None)
fill(d, BODY, 16, 16, "flat_roof")
fill(d, rim(BODY), 16, 16, "roof")
for x, z in rim(BODY):                                      # the terrace among the stems
    d.set(x, 17, z, "trim_wall")
    for side in ORDER:
        a, b = step(x, z, side)
        if (a, b) not in BODY and 1 <= a <= 11:
            d.set(a, 16, b, stairs("roof", opposite(side), top=True))

# ---- The hollow reed, with the stairs in it, and a small room at its end
fill(d, WELL - SHAFT, 1, 29, "wall")
fill(d, SHAFT, 1, 29, None)
for x, z in SHAFT:
    d.clear(x, 1, z, x, 30, z)
fill(d, SHAFT, 0, 0, "floor")
for y in (10, 19, 29):
    fill(d, WELL - SHAFT, y, y, "accent")
fill(d, WELL, 30, 30, "roof")
for x, z in WELL - disc(6, 3, 1.5):
    d.set(x, 30, z, stairs("roof", opposite(side_of(x, z, 6, 3))))
fill(d, disc(6, 3, 1.5), 31, 31, "roof")
fill(d, disc(6, 3, 1.1), 32, 32, "roof")
d.set(6, 33, 3, "trim_wall")
d.set(6, 34, 3, rod())
fill(d, SHAFT, 24, 24, "floor")

# ---- The other reeds
for x, z, stem, top, joint in REEDS:
    for y in range(1, stem + 1):
        for a, b in disc(x, z, 1.1) - ROOM:
            d.set(a, y, b, "foundation" if y == 1 else "accent" if y % 7 == joint else "trim" if (a, b) == (x, z) else "wall")
    for y in range(max(18, stem - 3), stem + 1):            # thin necks, lit from within
        for side in ORDER:
            a, b = step(x, z, side)
            d.clear(a, y, b, a, y, b)
    d.set(x, stem, z, "lamp")
    for a, b in disc(x, z, 1.5):
        d.box(a, stem + 1, b, a, top - 2, b, "roof")
        if (a, b) not in disc(x, z, 1.1):
            d.set(a, top - 2, b, None)
    for a, b in disc(x, z, 1.5) - disc(x, z, 1.1):
        d.set(a, top - 2, b, stairs("roof", "south" if b < z else "north"))
    fill(d, disc(x, z, 1.1), top - 1, top - 1, "roof")
    for side in ORDER:
        a, b = step(x, z, side)
        d.set(a, top - 1, b, stairs("roof", opposite(side)))
    d.set(x, top, z, rod())

# ---- The door, four high, and the slits of dark glass
d.clear(6, 1, 10, 6, 4, 10)
d.set(6, 5, 10, "lamp")
d.set(6, 5, 11, stairs("trim", "north", top=True))
for x, z in ((6, 10), (3, 9), (9, 9), (2, 5), (10, 5), (3, 2), (9, 2)):
    for low, high in ((4, 6), (12, 14)):
        for a, b in ((x, z), step(x, z, "west"), step(x, z, "east")):
            if (a, b) == (x, z) and d.get(a, low, b) in ("wall", "accent") and not (z == 10 and low == 4):
                d.box(a, low, b, a, high, b, "tinted_glass")

# ---- The stairs: twice around for every floor
RING = [(6, 4), (5, 4), (5, 3), (5, 2), (6, 2), (7, 2), (7, 3), (7, 4)]
d.box(6, 1, 3, 6, 24, 3, "trim")
wind(d, RING * 4, 1)
for y in (1, 9, 17):
    d.clear(6, y, 5, 6, y + 3, 5)
    d.set(6, y + 4, 5, "lamp") if y < 17 else None
d.set(6, 16, 4, slab("trim", top=True))
d.set(6, 0, 5, "floor")
d.set(6, 8, 5, "floor")
for y in range(17, 25):
    d.set(6, y, 4, "ladder[facing=south]")
d.set(6, 21, 5, "lamp")

# ---- Below: a table far too high, and hooks nobody of our size could reach
high_table(d, [(3, 6), (3, 7), (3, 8)], 1, [(3, 6), (3, 8)])
d.set(3, 4, 7, "flower_pot")
high_seat(d, 4, 1, 7, "west")
high_seat(d, 8, 1, 9, "north", "magenta_carpet")
d.loot(9, 1, 5, "home", "west")
d.set(9, 1, 7, "purple_shulker_box[facing=up]")
d.set(9, 2, 7, "black_shulker_box[facing=up]")
for z in (6, 7, 8):
    d.set(9, 6, z, "wood")
    d.set(9, 7, z, "black_shulker_box[facing=up]" if z != 7 else "magenta_shulker_box[facing=up]")
d.set(3, 6, 5, "tripwire_hook[facing=south]")
for at in ((5, 8, 7), (8, 8, 7)):
    d.set(*at, "lamp")
marks(d, 7, 6, "south", heights=(1, 2, 3, 4, 5, 6))         # how tall somebody became

# ---- Above: one bed, a mirror nobody looks into, and books
narrow_bed(d, 3, 9, 4, "south", "purple", "white")
d.set(3, 9, 8, "black_shulker_box[facing=up]")
mirror(d, 9, 9, 7, "west", height=3)
d.box(9, 9, 6, 9, 12, 6, "wood")
d.box(9, 9, 8, 9, 12, 8, "wood")
d.set(9, 12, 7, "wood")
d.box(8, 10, 7, 8, 11, 7, "black_wool")
high_seat(d, 7, 9, 8, "north", "purple_carpet")
for x in (5, 6, 7):
    books(d, x, 15, 9, "north", ((0, 1, 4), (0, 2, 3, 5), (1, 2))[x - 5])
for x, z in rect(5, 6, 7, 8):
    if d.get(x, 9, z) is None:
        d.set(x, 9, z, "black_carpet" if (x + z) % 2 else "purple_carpet")
for at in ((4, 16, 7), (8, 16, 6)):
    d.set(*at, "lamp")

# ---- On the terrace, and at the end of the ladder
high_seat(d, 6, 17, 9, "south", "magenta_carpet")
chorus(d, 3, 17, 5, trunk=1)
chorus(d, 9, 17, 5)
d.set(6, 25, 2, "wood_stairs[facing=north]")                # a chair of our size, kept
d.box(6, 26, 1, 6, 27, 1, "purple_stained_glass")
d.loot(5, 25, 2, "home", "south")
d.set(7, 25, 2, "podzol")
d.set(7, 26, 2, "red_mushroom")
d.set(6, 30, 3, "lamp")
for x in (4, 8):
    d.box(x, 27, 3, x, 28, 3, "tinted_glass")

# ---- By the door
d.set(8, 1, 12, "trim_wall")
d.set(8, 2, 12, "carved_pumpkin[facing=south]")
chorus(d, 4, 1, 12)
finish(d, below=(6, 1, 7), above=(6, 9, 6), terrace=(6, 17, 7), top=(6, 25, 3))
