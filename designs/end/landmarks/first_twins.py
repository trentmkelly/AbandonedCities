from settlers import *

# Two round towers that lean on each other under one wide shell. A family lives in each, and under the shell they share what they have.
S = 15
d = Design("first_twins", "Twin house", type="home_first", size=S, world="end")
WEST, EAST = (4, 7), (10, 7)
OUT = {side: disc(*at, 3.3) for side, at in (("west", WEST), ("east", EAST))}
IN = {side: disc(*at, 2.3) for side, at in (("west", WEST), ("east", EAST))}


def yard(x, y, z):
    if z > 10 and (abs(x - 7) <= 1 or z in (11, 12) and 3 <= x <= 11):
        return "paving_2" if (x + z) % 4 == 0 else "paving"
    return "grass"


d.box(0, 0, 0, 14, 0, 14, yard)

# ---- The towers. The left one is as white as it should be, for the right one they ran out
LOW = {(x, z): 3 + (x * 5 + z * 3) % 4 // 2 for x, z in OUT["east"]}
for side in ("east", "west"):
    for x, z in OUT[side] - IN[side]:
        for y in range(1, 9):
            d.set(x, y, z, "trim" if side == "east" and y <= LOW[x, z] - 1 and x > 7 else "wall")
        d.set(x, 5, z, "accent" if side == "west" else "wall")
    fill(d, IN[side], 0, 0, "floor")
    fill(d, IN[side], 5, 5, "floor")

# ---- The shell over both

def crown(x, y, z):
    a = np.interp(y, [9, 10, 11, 12, 13, 14, 15], [6.5, 6.5, 6.4, 5.9, 4.9, 3.4, 1.4])
    b = np.interp(y, [9, 10, 11, 12, 13, 14, 15], [5.0, 5.0, 4.9, 4.4, 3.5, 2.3, .8])
    return np.where((np.abs(x - 7.5) / a) ** 2.2 + (np.abs(z - 7.5) / b) ** 2.2 <= 1, -1, 1)


whole = cells(S, crown, 9, 14)
smooth(d, crown, 10, 14, lambda x, y, z: "wall" if (x in (4, 7, 10)) and y > 9 else "roof")
attic = {(x, y, z) for x, y, z in hollow(whole, 9) if y > 9}
for at in attic:
    d.clear(*at, *at)
for x in range(S):
    for z in range(S):
        far = ((abs(x - 7) / 6.5) ** 2.2 + (abs(z - 7) / 5.9) ** 2.2)
        if (x, 9, z) in whole:
            d.set(x, 9, z, "floor" if (x, 10, z) in attic else "roof")
        elif far <= 1 and 1 <= x <= 13:
            d.set(x, 9, z, slab("roof", top=True))

# ---- One stair in each, up to the common room
for x, start, way in ((2, 2, 1), (11, 3, -1)):
    for y in (5, 9):
        d.clear(x, y, 6, x + 1, y, 7)
    winding(d, x, 1, 6, 9, start=start, way=way)

# ---- Two doors and two round windows, a bench between them and the post that holds up the brim
for x, wood in ((4, "birch"), (10, "warped")):
    d.door(x, 1, 10, "north", wood)
    d.set(x, 3, 10, SEA)
    for a in (x - 1, x + 1):
        d.box(a, 1, 11, a, 3, 11, "trim_wall" if x > 7 else "trim")
    d.box(x - 1, 4, 11, x + 1, 4, 11, slab("trim"))
    eye(d, x, 7, 10, "south")
eye(d, 1, 7, 7, "west")
eye(d, 13, 7, 7, "east")
for x, z, side in ((4, 5, "north"), (10, 5, "north")):
    pierce(d, x, 7, z, side)
    pierce(d, x, 3, z, side)
pierce(d, 2, 2, 8, "west")
pierce(d, 12, 2, 8, "east")
for z in (3, 11):
    d.box(7, 1, z, 7, 8, z, "trim_wall")
    d.set(7, 9, z, "roof")
d.set(7, 1, 10, stairs("birch", "north"))
d.set(7, 4, 9, "lamp")
d.set(6, 1, 10, "decorated_pot[facing=south]")
d.set(8, 1, 10, "flower_pot")
for x, plant in ((2, "potted_azalea_bush"), (12, "flower_pot")):
    d.set(x, 1, 10, plant)
d.set(1, 1, 12, "trim")
d.set(1, 2, 12, "flower_pot")
for x in (9, 13):                                           # washing of both, on one line
    d.box(x, 1, 3, x, 2, 3, "wood_fence")
for x, colour in ((10, "white"), (11, "yellow"), (12, "light_blue")):
    d.set(x, 1, 3, f"{colour}_banner[rotation=0]")

# ---- A hatch in the wall between the two kitchens
d.clear(7, 2, 7, 7, 2, 7)
d.set(7, 2, 7, slab("smooth_quartz"))

# ---- On the left: everything in its place
d.set(3, 1, 5, "smoker[facing=south,lit=false]")
d.set(4, 1, 5, "birch_planks")
d.set(5, 1, 5, "water_cauldron[level=3]")
d.set(4, 2, 5, "decorated_pot[facing=south]")
shelf(d, 3, 3, 5, "south", "birch")
shelf(d, 5, 3, 5, "south", "birch")
table(d, 6, 1, 7, candles(2, "white"))
table(d, 6, 1, 8)
seat(d, 6, 1, 6, "south")
seat(d, 5, 1, 9, "north")
d.set(2, 1, 8, "barrel[facing=up]")
d.set(4, 1, 8, "light_blue_carpet")
d.set(4, 1, 9, "light_blue_carpet")
d.set(4, 5, 7, "lamp")
for x in (4, 5):
    bed(d, x, 6, 6, "north", "light_blue")
d.set(3, 6, 5, "birch_planks")
d.set(3, 7, 5, candles(1, "light_blue"))
books(d, 6, 6, 6, "west", (0, 1, 2, 4, 5))
books(d, 6, 7, 6, "west", (0, 2, 3))
seat(d, 5, 6, 9, "south")
d.loot(6, 6, 8, "home", "west")
d.set(2, 6, 8, "loom[facing=east]")
rug(d, 4, 7, 5, 8, 6, ("cyan", "light_blue"), "checks")
d.set(4, 9, 6, "lamp")

# ---- On the right: younger, with less, and nothing in its place
d.set(9, 1, 5, "barrel[facing=up]")
d.set(10, 1, 5, "furnace[facing=south,lit=false]")
d.set(11, 1, 5, "cauldron")
d.set(9, 2, 5, "flower_pot")
shelf(d, 11, 3, 5, "south", "warped")
table(d, 8, 1, 7, "cake[bites=4]", "warped")
table(d, 8, 1, 8, None, "warped")
seat(d, 8, 1, 6, "south", "warped")
seat(d, 9, 1, 9, "north", "end_stone_brick")
d.set(12, 1, 8, "clay")
d.set(11, 1, 9, "grindstone[face=floor,facing=west]")
d.set(10, 5, 7, "lamp")
for x in (9, 10):
    bed(d, x, 6, 6, "north", "yellow" if x == 9 else "orange")
d.set(11, 6, 5, "warped_planks")
d.set(11, 7, 5, candles(1, "yellow"))
d.set(8, 6, 8, "white_wool")
d.set(8, 7, 8, "yellow_carpet")
d.set(9, 6, 9, "orange_wool")
d.set(12, 6, 8, "decorated_pot[facing=west]")
d.set(10, 9, 6, "lamp")
rug(d, 9, 7, 10, 8, 6, ("yellow", "orange"), "checks")
d.clear(7, 6, 7, 7, 7, 7)                                  # and a way through on this floor
d.set(7, 6, 7, "white_carpet")
d.set(7, 5, 7, "floor")

# ---- Under the shell: windows in its white ribs, one long table for both, and in the middle the cradle
for x in (4, 10):
    for side in ("south", "north"):
        pierce(d, x, 11, 8 if side == "south" else 6, side)
d.set(7, 10, 6, "white_wool")
d.set(7, 11, 6, "yellow_carpet")
for x, z, side in ((6, 6, "west"), (8, 6, "east"), (7, 5, "north"), (7, 7, "south")):
    flap(d, x, 10, z, side, "birch")
d.set(7, 13, 6, "iron_chain[axis=y]")
d.set(7, 12, 6, "end_rod[facing=down]")
seat(d, 5, 10, 6, "east", "birch")
seat(d, 9, 10, 6, "west", "warped")
for x in range(5, 10):
    table(d, x, 10, 9, None, "birch" if x < 7 else "warped" if x > 7 else "smooth_quartz")
    if x != 7:
        seat(d, x, 10, 10, "north", "birch" if x < 7 else "warped")
d.set(6, 11, 9, candles(3))
d.set(8, 11, 9, "decorated_pot[facing=south]")
d.set(7, 11, 9, "cake")
for x, some in ((5, (0, 3)), (9, (1, 2, 5))):
    books(d, x, 10, 4, "south", some)
d.loot(8, 10, 4, "home", "south")
d.set(6, 10, 4, "grass_block")
d.set(6, 11, 4, "dandelion")
d.set(10, 10, 5, "yellow_wool")
d.set(11, 10, 5, "light_blue_wool")
d.set(10, 11, 5, "orange_carpet")
d.set(3, 10, 5, "note_block")
d.set(4, 10, 5, "waxed_copper_golem_statue[copper_golem_pose=standing,facing=south]")
d.set(4, 9, 8, "lamp")
d.set(10, 9, 8, "lamp")
finish(d, cradle=(7, 10, 8))
