from tall_homes_kit import *

# Whoever made the lamps of the street lived here, below the greatest of them
S, C = 15, 7
d = Design("second_chandler", "Lamp maker's house", type="home_second", size=S, world="end")
SHOP, IN_SHOP = rect(3, 3, 11, 10), rect(4, 4, 10, 9)
HOME, IN_HOME = rect(1, 1, 13, 12, cut=2), rect(2, 2, 12, 11, cut=2)

# ---- The ground
for x, z in rect(0, 0, 14, 14):
    d.set(x, 0, z, "paving" if z >= 11 and 4 <= x <= 10 else "paving_2" if z >= 11 and x in (3, 11) else "grass")
fill(d, SHOP, 0, 0, "foundation")
fill(d, IN_SHOP, 0, 0, "floor")

# ---- The workshop, narrow, with piers in front of its walls
fill(d, SHOP - IN_SHOP, 1, 5, "wall")
fill(d, SHOP - IN_SHOP, 1, 1, "foundation")
for x, z in ((3, 3), (3, 6), (3, 10), (11, 3), (11, 6), (11, 10), (7, 3)):
    d.box(x, 1, z, x, 5, z, "accent")
    out = "west" if x == 3 else "east" if x == 11 else "north"
    a, b = step(x, z, out)
    d.box(a, 1, b, a, 4, b, "trim_wall")
    d.set(a, 5, b, stairs("trim", opposite(out), top=True))
for x in (3, 5, 9, 11):
    d.box(x, 1, 11, x, 4, 11, "trim_wall")
    d.set(x, 5, 11, stairs("trim", "north", top=True))
d.clear(6, 1, 10, 8, 3, 10)                                 # an open front, and two windows to show things in
d.box(6, 4, 10, 8, 4, 10, lambda x, y, z: "lamp" if x == 7 else stairs("trim", "west" if x == 6 else "east", top=True))
for x in (4, 5, 9, 10):
    d.box(x, 2, 10, x, 4, 10, "magenta_stained_glass" if x in (4, 10) else "purple_stained_glass")
for x, z in ((3, 5), (3, 8), (11, 5), (11, 8)):
    d.box(x, 2, z, x, 4, z, "purple_stained_glass")
for x in (5, 9):
    d.box(x, 3, 3, x, 4, 3, "purple_stained_glass")

# ---- The home on top of it, wider
fill(d, HOME, 6, 6, "trim")
fill(d, IN_HOME, 6, 6, "floor")
for x, z in rim(HOME) | (HOME - IN_HOME):
    d.box(x, 7, z, x, 11, z, "wall")
for x, z in ((3, 1), (11, 1), (1, 3), (13, 3), (1, 10), (13, 10), (3, 12), (11, 12), (2, 2), (12, 2), (2, 11), (12, 11)):
    d.box(x, 7, z, x, 11, z, "accent")
for x in (4, 10):
    round_window(d, x + (1 if x == 4 else -1), 9, 12, "south", "magenta_stained_glass")
round_window(d, 1, 9, 5, "west")
round_window(d, 1, 9, 8, "west")
round_window(d, 13, 9, 5, "east")
round_window(d, 13, 9, 8, "east")
round_window(d, 5, 9, 1, "north")
round_window(d, 9, 9, 1, "north")

# ---- A brim that bends up at its corners, and the roof to walk on
for x, z in HOME:
    d.set(x, 12, z, "flat_roof" if (x, z) in IN_HOME else "roof")
for x, z in rim(HOME):
    for side in ORDER:
        a, b = step(x, z, side)
        if (a, b) not in HOME and 1 <= a <= 13 and 0 <= b <= 13:
            d.set(a, 12, b, slab("roof", top=True))
            d.set(a, 11, b, stairs("roof", opposite(side), top=True)) if side in ("north", "south") else None
    d.set(x, 13, z, "trim_wall")
for x, z in ((3, 1), (11, 1), (1, 3), (13, 3), (1, 10), (13, 10), (3, 12), (11, 12)):
    d.set(x, 13, z, "roof")
    d.set(x, 14, z, rod())

# ---- The sign: a crook, and a lamp as large as a room
d.box(7, 7, 1, 7, 20, 1, "accent")
for y in range(13, 21):
    d.set(7, y, 1, "accent")
for x in (6, 8):
    d.box(x, 13, 1, x, 15, 1, "trim")
    d.set(x, 16, 1, stairs("trim", "east" if x == 6 else "west"))
d.set(7, 13, 2, "trim")
d.set(7, 14, 2, stairs("trim", "north"))
d.set(7, 20, 2, stairs("trim", "north", top=True))
d.set(7, 21, 1, stairs("trim", "south"))
d.box(7, 21, 2, 7, 21, 9, "accent")
d.set(7, 21, 10, stairs("trim", "north"))
d.set(7, 22, 4, slab("trim"))
d.set(7, 22, 7, slab("trim"))
LX, LZ = 7, 9
LAMP, IN_LAMP = rect(5, 7, 9, 11, cut=1), rect(6, 8, 8, 10)
fill(d, LAMP, 15, 15, "roof")
for x, z in rim(LAMP):
    middle = x == LX or z == LZ
    d.box(x, 16, z, x, 18, z, "lamp" if middle else "magenta_stained_glass")
    d.set(x, 16 if middle else 18, z, "purple_stained_glass")
fill(d, LAMP, 19, 19, "roof")
for x, z in IN_LAMP:
    centre, inward = (x, z) == (LX, LZ), opposite(side_of(x, z, LX, LZ))
    d.set(x, 14, z, "trim" if centre else stairs("trim", inward, top=True))
    d.set(x, 19, z, "lamp" if (x + z) % 2 else "roof")
    d.set(x, 20, z, "roof" if centre else stairs("roof", inward))
for x, z in rect(4, 6, 10, 12, cut=1) - rect(5, 7, 9, 11):
    d.set(x, 19, z, slab("roof", top=True))
for x in (5, 9):
    for z in (7, 11):
        d.set(x, 15, z, "roof")
        d.box(x, 16, z, x, 18, z, "trim_wall")
        d.set(x, 19, z, "roof")
        d.set(x, 20, z, rod())
d.box(LX, 13, LZ, LX, 14, LZ, "trim")
d.clear(LX, 14, 10, LX, 15, 10)
for y in (13, 14, 15):
    d.set(LX, y, 10, "ladder[facing=south]")

# ---- The stairs
d.flight(4, 1, 9, "north", 6)
d.flight(11, 7, 9, "north", 6)
d.box(5, 7, 5, 5, 7, 7, "wood_fence")
d.box(10, 13, 5, 10, 13, 8, "trim_wall")
d.box(12, 13, 5, 12, 13, 8, None)

# ---- The workshop: furnaces at the back, the bench by the window, and lamps of every size
for x in (6, 7, 8):
    d.set(x, 1, 4, "blast_furnace[facing=south]" if x != 7 else "smoker[facing=south]")
    d.set(x, 2, 4, "trim" if x != 7 else "blast_furnace[facing=south]")
    d.set(x, 3, 4, "trim" if x == 7 else slab("trim"))
d.box(7, 4, 4, 7, 5, 4, "trim_wall")
for z in (5, 6, 7):
    table(d, 10, 1, z, {5: "glass", 6: "end_rod[facing=up]", 7: "magenta_stained_glass"}[z])
    d.set(10, 5, z, "wood_shelf[facing=west]")
d.set(10, 1, 4, "smithing_table")
d.set(10, 2, 4, "barrel[facing=west]")
d.set(9, 1, 4, "barrel[facing=up]")
chair(d, 9, 1, 6, "east", "purple_wool")
d.set(10, 1, 9, "trim_wall")                                # what they sold, where the street can see it
d.set(10, 2, 9, "lamp")
d.set(9, 1, 9, "trim")
d.set(9, 2, 9, rod())
for x, z, long, what in ((8, 6, 1, rod("down")), (7, 6, 1, "lamp"), (6, 7, 2, rod("down")), (8, 8, 1, "waxed_copper_bulb[lit=false]")):
    for i in range(long):
        d.set(x, 5 - i, z, CHAIN)
    d.set(x, 5 - long, z, what)
d.set(5, 1, 4, "white_shulker_box[facing=up]")
d.set(5, 1, 5, "magenta_shulker_box[facing=up]")

# ---- Above: everybody at one table, and a room behind to sleep in
d.box(5, 7, 6, 9, 11, 6, "wood")
d.set(10, 11, 6, "wood")
d.set(10, 10, 6, slab("wood", top=True))
for x in (6, 7):
    table(d, x, 7, 9)
d.set(7, 9, 9, "cake[bites=1]")
chair(d, 5, 7, 9, "east", "magenta_wool")
chair(d, 8, 7, 9, "west", "purple_wool")
d.set(6, 11, 9, CHAIN)
d.set(6, 10, 9, "lamp")
for x in range(4, 11):
    d.set(x, 7, 11, ("purple_wool", "magenta_wool")[x % 2])
vessel(d, 2, 7, 9)
d.set(2, 7, 8, "smoker[facing=east]")
d.set(2, 7, 7, "wood")
d.set(2, 8, 7, "potted_dead_bush")
d.set(2, 7, 6, "barrel[facing=up]")
d.set(2, 7, 5, "barrel[facing=east]")
for x in (6, 7, 8):
    books(d, x, 9, 6, "south", ((0, 1, 2, 5), (1, 3), (0, 2, 4, 5))[x - 6])
    d.set(x, 9, 7, None)
marks(d, 9, 7, "south", heights=(7, 8, 9))
for x, z in rect(5, 2, 9, 5):
    d.set(x, 7, z, "magenta_carpet" if (x + z) % 2 else "purple_carpet") if d.get(x, 7, z) is None else None
long_bed(d, 7, 7, 2, "east", "purple")
long_bed(d, 7, 7, 3, "east", "magenta")
d.loot(5, 7, 2, "home", "south")
d.set(6, 7, 2, "purple_shulker_box[facing=up]")
d.set(8, 11, 4, "lamp")
for z, colour in ((5, "purple"), (6, "white"), (7, "magenta"), (8, "black")):
    d.set(12, 7, z, f"{colour}_shulker_box[facing=up]")

# ---- Inside the great lamp, a place to read
d.loot(6, 16, 8, "home", "south")
d.set(8, 16, 8, "magenta_wool")
d.set(8, 16, 9, "purple_carpet")
d.set(6, 16, 10, "purple_wool")
books(d, 7, 16, 8, "south", (0, 1, 2, 3, 5))

# ---- By the door
d.set(10, 1, 12, "trim_wall")
d.set(10, 2, 12, "carved_pumpkin[facing=south]")
chorus(d, 2, 1, 12)
chorus(d, 12, 1, 12, trunk=1)
chair(d, 9, 13, 3, "south", "purple_wool")
chorus(d, 3, 13, 4)
finish(d, shop=(7, 1, 7), home=(7, 7, 8), bed=(9, 7, 4), roof=(4, 13, 6), lamp=(7, 16, 9))
