from cosy import *

# A round house under a dome of copper. Low under the loft at the door, then the whole height of the dome; a garden runs all the way around
S, C = 13, 6
d = Design("home_round", "Round house", type="home", size=S, world="hidden")
WALL, ROOM = rim(disc(C, C, 4.6)), disc(C, C, 4.6) - rim(disc(C, C, 4.6))

# ---- The ground: a path around the house, a garden around the path
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "floor" if r <= 4.6 else "grass" if (x + z * 2) % 9 else "cobbles")
for x, z in rect(5, 11, 7, 12) | {(4, 11), (8, 11), (9, 10), (3, 10)}:
    d.set(x, 0, z, "paving")

# ---- Walls, swelling at the foot
fill(d, WALL, 1, 5, "wall")
fill(d, WALL, 5, 5, "accent")
for x, z in disc(C, C, 5.6) - disc(C, C, 4.6):
    if z < 10 or abs(x - C) > 2:
        for side in ORDER:
            if step(x, z, side) in WALL:
                d.set(x, 1, z, stairs("trim", side))
                break

# ---- The dome, with an eye of amber at the top
rings(d, C, C, 6, [(5.6, .5), (4.6, 1.5), (3.7, 2), (2.9, 2.5), (2.3, 3)])
for x, z in disc(C, C, 1.5):
    d.set(x, 8, z, "orange_stained_glass" if (x == C or z == C) else "roof")
d.set(C, 9, C, LAMP)
d.set(C, 10, C, "lightning_rod[facing=up]")

# ---- The porch, and on it a balcony that looks at the sun
for x in (5, 7):
    d.box(x, 1, 11, x, 3, 11, "trim")
d.box(5, 4, 11, 7, 4, 11, "trim")
arch(d, 6, 3, 11, "south")
for x in (4, 8):
    d.set(x, 4, 11, stairs("trim", "east" if x == 4 else "west", top=True))
d.box(4, 5, 11, 8, 5, 11, "trim_wall")
d.box(4, 4, 11, 8, 4, 11, lambda x, y, z: slab("trim", top=True) if x in (4, 8) else "trim")
for x in (4, 8):
    d.set(x, 5, 11, "grass")
    d.set(x, 6, 11, BLOSSOM)
d.box(5, 5, 11, 7, 5, 11, "waxed_copper_bars")
d.box(5, 4, 12, 7, 4, 12, slab("roof", top=True))
# ... which needs a dormer
d.box(5, 5, 10, 7, 6, 10, "trim")
d.clear(6, 5, 10, 6, 6, 10)
d.clear(6, 5, 9, 6, 6, 9)
for x, side in ((5, "east"), (7, "west")):
    d.box(x, 7, 9, x, 7, 11, stairs("roof", side))
d.box(6, 7, 9, 6, 7, 11, "roof")

# ---- The door and the windows
d.clear(6, 1, 10, 6, 3, 10)
d.set(6, 3, 10, "yellow_stained_glass_pane")
d.door(6, 1, 10, "north", open=True)
for x in (4, 8):
    d.set(x, 2, 10, LAMP)
round_window(d, 2, 2, 6, "west")
round_window(d, 10, 2, 6, "east")
for x, z in ((3, 3), (9, 3), (3, 9), (9, 9)):
    d.set(x, 3, z, "yellow_stained_glass")
round_window(d, 6, 3, 2, "north", "yellow_stained_glass_pane")

# ---- The loft over the front half, up a stair that follows the wall
loft = {(x, z) for x, z in ROOM if z >= 6}
fill(d, loft, 4, 4, "floor")
d.flight(3, 1, 4, "south", 4, material="wood")
for x in range(4, 10):
    if (x, 6) in ROOM:
        d.set(x, 5, 6, "wood_fence")
d.bed(7, 5, 8, "east", "orange")
d.bed(7, 5, 7, "east", "orange")
d.set(8, 5, 9, "barrel[facing=up]")
d.set(8, 6, 9, candles(2))
d.loot(4, 5, 9, "home", "north")
books(d, 5, 5, 9, "north")
d.set(5, 6, 9, "potted_torchflower")
d.set(4, 5, 8, "yellow_carpet")
d.set(5, 5, 8, "orange_carpet")
d.set(6, 5, 8, "orange_carpet")
d.set(6, 5, 7, "yellow_carpet")

# ---- Under the dome: the kitchen along the back, and a round table with the soup still on it
for x, z, block in ((4, 3, "barrel[facing=up]"), (5, 3, "composter[level=3]"), (8, 3, "crafting_table")):
    d.set(x, 1, z, block)
stove(d, 6, 1, 3, "south")
d.set(7, 1, 3, slab("wood", top=True))
d.set(7, 2, 3, "cake[bites=3]")
d.set(5, 2, 3, "potted_fern")
d.loot(9, 1, 4, "pantry", "west")
shelf(d, 9, 3, 5, "west")
shelf(d, 9, 3, 7, "west")
for x, z in ((6, 5), (7, 5), (6, 6), (7, 6)):
    d.set(x, 1, z, slab("wood", top=True))
d.set(6, 2, 5, candles(3))
d.set(7, 2, 6, "decorated_pot[facing=south]")
seat(d, 5, 1, 5, "east")
seat(d, 8, 1, 6, "west")
seat(d, 6, 1, 7, "north")
seat(d, 9, 1, 5, "west")
rug(d, 4, 4, 9, 8, 1, ("brown", "orange"))
d.set(9, 1, 8, "loom[facing=west]")
d.set(8, 1, 9, "jukebox")
d.set(4, 1, 9, "brown_wool")
hanging_lamp(d, 6, 7, 5, 2)
d.set(4, 3, 7, "lantern[hanging=true]")
d.set(8, 3, 8, "lantern[hanging=true]")

# ---- The chimney
d.box(6, 1, 1, 6, 6, 1, "accent")
d.set(6, 7, 1, "trim_wall")
d.set(6, 8, 1, "campfire[lit=true,facing=south,signal_fire=false]")
for x in (5, 7):
    d.set(x, 1, 1, stairs("trim", "east" if x == 5 else "west"))

# ---- The garden: bees in the west, a round pond in the east, herbs in the corners
for x, z in {(11, 5), (11, 6), (11, 7)}:
    d.set(x, 0, z, "water")
for x, z in {(11, 4), (11, 8), (12, 5), (12, 6), (12, 7), (12, 4), (12, 8)}:
    d.set(x, 0, z, "trim")
d.set(12, 1, 6, slab("trim"))
d.set(11, 1, 6, "lily_pad")
d.set(1, 1, 5, "beehive[facing=east,honey_level=5]")
d.set(1, 1, 7, "beehive[facing=east,honey_level=3]")
seat(d, 11, 1, 10, "west")
seat(d, 11, 1, 9, "west")
for x, z, leaves in ((1, 1, LEAVES), (2, 1, BLOSSOM), (1, 2, LEAVES), (11, 1, BLOSSOM), (11, 2, LEAVES), (10, 1, LEAVES), (0, 12, LEAVES), (1, 12, BLOSSOM), (0, 11, LEAVES), (12, 12, LEAVES), (12, 11, BLOSSOM)):
    d.set(x, 1, z, leaves)
d.set(1, 2, 1, LEAVES)
d.set(11, 2, 1, LEAVES)
for x in range(S):
    for z in range(S):
        if math.hypot(x - C, z - C) > 5.3 and d.get(x, 0, z) == "grass":
            bed_of(d, x, 0, z, chance=.55)
finish(d, balcony=(6, 5, 10), loft=(5, 5, 7))
