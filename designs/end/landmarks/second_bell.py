from tall_homes_kit import *

# A house that is a bell. Its clapper hangs through all three rooms, from the crown down to the table by the door
S, C = 15, 7
d = Design("second_bell", "Bell house", type="home_second", size=S, world="end")
DRUM, ROOM = disc(C, C, 4.6), disc(C, C, 3.7)
PROFILE = {6: 6.4, 7: 6.4, 8: 5.6, 9: 5.1, 10: 4.6, 11: 4.6, 12: 4.6, 13: 4.6, 14: 4.6, 15: 4.3, 16: 3.7, 17: 2.9, 18: 1.5}
BODY = {y: disc(C, C, r) for y, r in PROFILE.items()}
BODY[8] |= {(x, z) for x, z in BODY[7] if z <= 2}              # thicker at the back, where something is hidden in it

# ---- The ground
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "floor" if (x, z) in ROOM else "foundation" if (x, z) in DRUM else "paving_2" if 5.6 <= r <= 6.5 else "grass")
d.box(6, 0, 11, 8, 0, 14, "paving")

# ---- The drum
fill(d, DRUM - ROOM, 1, 5, "wall")
fill(d, DRUM - ROOM, 1, 1, "foundation")
for x, z in ((-4, -2), (-4, 2), (4, -2), (4, 2), (-2, -4), (2, -4), (-2, 4), (2, 4)):
    d.box(C + x, 1, C + z, C + x, 5, C + z, "accent")

# ---- The bell: lip, waist, shoulder and crown
shell(d, BODY, "roof")
for y in (6, 7, 8, 9, 10):                                      # its rim is thick and solid
    fill(d, BODY[y] - ROOM, y, y, "roof")
fill(d, disc(C, C, 5.6) - DRUM, 6, 6, "trim")
fill(d, ROOM, 6, 6, "floor")
fill(d, disc(C, C, 3.7), 12, 12, "floor")
soften(d, BODY, above="roof", below=None)
for x, z in rim(DRUM):                                      # brackets below the lip
    for side in ORDER:
        a, b = step(x, z, side)
        if (a, b) not in DRUM and d.get(a, 5, b) is None:
            d.set(a, 5, b, stairs("trim", opposite(side), top=True))
for x, z in rim(BODY[14]):                                  # a band above the windows
    d.set(x, 13, z, "accent")
LIP = rim(BODY[6])
for x, z in LIP:
    d.set(x, 6, z, "accent")

# The loop it would hang by
for x in (6, 8):
    d.box(x, 19, C, x, 20, C, "trim")
    d.set(x, 21, C, stairs("trim", "east" if x == 6 else "west"))
d.set(C, 21, C, "trim")
d.set(C, 22, C, rod())
d.set(C, 19, C, "lamp")
d.set(C, 20, C, CHAIN)

# ---- A ring of round windows
for side in ORDER:
    x, z = step(C, C, side, 4)
    d.clear(min(x, x), 9, z, x, 11, z)
    if side != "north":
        for a in (-1, 0, 1):                                # cut the thick of the bell away in front of them
            for y in (9, 10):
                ox, oz = step(*step(x, z, side), right(side), a)
                d.clear(ox, y, oz, ox, y, oz)
    else:
        d.clear(6, 9, 2, 8, 10, 2)
    round_window(d, x, 10, z, side, "magenta_stained_glass")
for x in (4, 10):
    for z in (4, 10):
        d.box(x, 10, z, x, 11, z, "purple_stained_glass")
        d.box(x, 14, z, x, 14, z, "magenta_stained_glass")
for side in ORDER:
    x, z = step(C, C, side, 4)
    d.set(x, 14, z, "purple_stained_glass")
for x, z, side in ((3, 7, "west"), (11, 7, "east"), (7, 3, "north")):
    d.box(x, 2, z, x, 3, z, "purple_stained_glass")
    d.set(x, 4, z, stairs("trim", side, top=True))

# ---- The door, three high
d.clear(C, 1, 11, C, 3, 11)
for x in (6, 8):
    d.box(x, 1, 12, x, 3, 12, "trim_wall")
    d.set(x, 4, 12, stairs("trim", "east" if x == 6 else "west", top=True))
d.set(C, 4, 12, "trim")
d.set(C, 4, 11, "lamp")
d.set(9, 1, 12, "trim_wall")
d.set(9, 2, 12, "carved_pumpkin[facing=south]")
vessel(d, 5, 1, 12)

# ---- Chimes below the lip, none like the other
for i, (x, z) in enumerate(sorted(LIP, key=lambda at: math.atan2(at[1] - C, at[0] - C))):
    if i % 2 or 6 <= x <= 8 and z > C:
        continue
    long = (1, 2, 1, 3, 2)[i // 2 % 5]
    for n in range(long):
        d.set(x, 5 - n, z, CHAIN)
    d.set(x, 5 - long, z, rod("down"))

# ---- Stairs along the wall
UP = [(C + x, C + z) for x, z in ((-3, 1), (-3, 0), (-3, -1), (-2, -1), (-2, -2), (-1, -2), (-1, -3), (0, -3), (1, -3), (1, -2))]
wind(d, UP, 1)
wind(d, UP, 7)

# ---- The clapper
d.box(C, 5, C, C, 17, C, CHAIN)
d.set(C, 4, C, "purpur_pillar[axis=y]")
d.set(C, 3, C, "gold_block")
for side in ORDER:
    x, z = step(C, C, side)
    d.set(x, 4, z, stairs("trim", opposite(side), top=True))

d.set(C, 0, C, "magenta_glazed_terracotta")
for x, z in disc(C, C, 1.5) - {(C, C)}:
    d.set(x, 0, z, "purpur_block")

# ---- By the door: they cook, and eat below the clapper
d.set(10, 1, 6, "smoker[facing=west]")
d.set(10, 2, 6, "waxed_copper_bars")
d.set(10, 3, 6, "waxed_copper_bars")
d.set(10, 1, 7, "wood")
d.set(10, 1, 8, "barrel[facing=up]")
d.set(10, 2, 8, "potted_dead_bush")
d.loot(9, 1, 5, "home", "south")
for z in (6, 7, 8):
    d.set(10, 5, z, "lamp" if z == 7 else "wood")
    d.set(10, 4, z, None if z == 7 else "wood_shelf[facing=west]")
table(d, 9, 1, 9, "cake[bites=3]")
chair(d, 8, 1, 9, "east")
chair(d, 9, 1, 8, "south", "magenta_wool")
d.box(5, 1, 9, 5, 2, 9, "wood_fence")                       # the newel, and somebody's height, year after year
marks(d, 5, 10, "north")

# ---- The room in the middle, where the windows are
d.box(6, 7, 10, 8, 7, 10, lambda x, y, z: "purple_wool" if x == 7 else "magenta_wool")
for z in (6, 7, 8):
    d.set(10, 7, z, "wood")
for at in ((10, 8, 6), (9, 7, 9)):
    d.set(*at, "lamp")
d.set(10, 8, 7, "purple_shulker_box[facing=up]")
d.set(10, 8, 8, "brewing_stand[has_bottle_0=true]")
books(d, 10, 7, 6, "west", (0, 1, 2, 4))
books(d, 10, 7, 8, "west", (1, 3, 4, 5))
for x, z in ((5, 7), (6, 6), (7, 5)):                       # beside the hole in the floor
    if d.get(x, 7, z) is None:
        d.set(x, 7, z, "wood_fence")
for x, z in ((8, 7), (8, 8), (7, 8), (9, 8), (9, 7), (8, 9), (7, 9), (6, 8), (6, 9), (9, 6)):
    if d.get(x, 7, z) is None and d.get(x, 6, z) is not None:
        d.set(x, 7, z, "purple_carpet" if (x + z) % 2 else "black_carpet")

# ---- In the thick of the lip behind it, a place for somebody small
d.clear(5, 7, 2, 9, 8, 2)
d.clear(9, 7, 3, 9, 8, 3)
d.door(9, 7, 3, "north", hinge="right")
d.set(5, 7, 2, "magenta_wool")
d.set(6, 7, 2, "white_carpet")
d.set(5, 6, 2, "lamp")
d.set(7, 7, 2, "magenta_carpet")
d.set(8, 7, 2, "purple_carpet")
d.set(6, 6, 1, "accent")
d.set(5, 8, 2, "wood_shelf[facing=east]")

# ---- Under the crown: a long bed, and a small one hung from the roof
long_bed(d, 10, 13, 6, "south", "purple")
for x in (6, 7, 8):
    d.set(x, 13, 10, slab("wood", top=True))
    d.set(x, 14, 10, "white_carpet" if x == 7 else CHAIN)
    if x != 7:
        d.set(x, 15, 10, CHAIN)
d.set(4, 13, 7, "trim")                                     # brought along, and kept by the window
d.set(4, 14, 7, "sand")
d.set(4, 13, 8, "magenta_shulker_box[facing=up]")
d.loot(9, 13, 4, "home", "south")
d.set(5, 13, 10, "lamp")
d.set(9, 13, 10, "lamp")
for x, z in disc(C, C, 1.5) - {(C, C)}:
    if d.get(x, 13, z) is None and d.get(x, 12, z) is not None:
        d.set(x, 13, z, "purple_carpet")

# ---- Outside, a bench below the chimes and something that grows
chorus(d, 2, 1, 12)
chorus(d, 12, 1, 12, trunk=1)
chair(d, 11, 1, 12, "south", "purple_wool")
finish(d, below=(7, 1, 9), middle=(8, 7, 5), den=(7, 7, 2), above=(6, 13, 8))
