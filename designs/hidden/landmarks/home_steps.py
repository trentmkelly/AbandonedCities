from cosy import *

# Three cubes that step back up the hill. The roof of each is the terrace of the next, and the only stairs are outside
S = 15
d = Design("home_steps", "Stepped house", type="home", size=S, world="hidden")
LOW = rect(1, 1, 13, 8) | rect(1, 7, 8, 12)
MID, TOP = rect(5, 1, 13, 8), rect(5, 1, 10, 5)

d.box(0, 0, 0, 14, 0, 14, lambda x, y, z: "floor" if (x, z) in LOW - rim(LOW) else "wall" if (x, z) in LOW else "paving" if z == 14 or 9 < z and x > 9 else "cobbles")
for cells, y in ((LOW, 0), (MID, 4), (TOP, 8)):
    fill(d, rim(cells), y + 1, y + 3, "wall")
    fill(d, cells, y + 4, y + 4, "flat_roof")
    fill(d, rim(cells), y + 4, y + 4, "accent")
fill(d, MID - rim(MID), 4, 4, "floor")
fill(d, TOP - rim(TOP), 8, 8, "floor")
for x, z in rect(0, 0, 14, 13) - LOW:                       # a foot that leans against the wall
    for side in ORDER:
        if step(x, z, side) in LOW and (x < 9 or z < 9) and z != 14:
            d.set(x, 1, z, stairs("trim", side))
            break

# ---- Parapets with copper edges, open where the stairs arrive
parapet(d, LOW, 5)
fill(d, rim(LOW) & MID, 5, 7, "wall")
fill(d, MID, 4, 4, lambda x, y, z: d.get(x, 4, z))
parapet(d, MID, 9)
fill(d, rim(TOP), 9, 11, "wall")

# ---- The stairs: from the garden to the first terrace, and along the second cube to the next
d.box(9, 1, 9, 9, 4, 9, "wall")
for i in range(4):
    d.box(9, 1, 13 - i, 9, 1 + i, 13 - i, "wall")
    d.set(9, 1 + i, 13 - i, stairs("trim", "north"))
d.set(9, 4, 9, "accent")
d.clear(8, 5, 9, 8, 6, 9)
d.set(9, 5, 8, "wall")
for i in range(4):
    if i:
        d.box(4, 5, 3 + i, 4, 4 + i, 3 + i, "wall")
    d.set(4, 5 + i, 3 + i, stairs("trim", "south"))
d.box(4, 5, 7, 4, 7, 7, "wall")
d.set(4, 8, 7, "accent")
d.clear(5, 9, 7, 5, 10, 7)

# ---- Doors and windows
def door(x, y, z, side, open=False):
    ox, oz = step(x, z, side)
    d.clear(x, y, z, x, y + 1, z)
    d.door(x, y, z, opposite(side), open=open)
    d.set(x, y + 2, z, "yellow_stained_glass")
    for way in (left(side), right(side)):
        a, b = step(ox, oz, way)
        if d.get(a, y + 2, b) is None:
            d.set(a, y + 2, b, stairs("roof", opposite(side), top=True))
    if d.get(ox, y + 2, oz) is None:
        d.set(ox, y + 2, oz, slab("roof", top=True))


door(11, 1, 8, "south", open=True)
door(8, 5, 8, "south", open=True)
door(8, 9, 5, "south")
round_window(d, 4, 2, 12, "south")
window(d, 7, 2, 12, "south", box="flowering_azalea")
round_window(d, 1, 2, 9, "west")
round_window(d, 13, 2, 4, "east")
round_window(d, 11, 6, 8, "south", "yellow_stained_glass_pane")
round_window(d, 13, 6, 5, "east")
window(d, 5, 10, 3, "west", box="torchflower")
window(d, 10, 10, 3, "east", glass="orange_stained_glass_pane", sill=None)
window(d, 6, 10, 5, "south", glass="orange_stained_glass_pane", sill=None)
for x, y in ((3, 2), (8, 2), (11, 2), (7, 6), (11, 6), (7, 10)):
    window(d, x, y, 1, "north", box="fern" if x % 2 else None)

# ---- The lowest cube: a kitchen that opens to the hall, the bath behind it
d.box(8, 1, 2, 8, 3, 4, "wall")
d.box(9, 1, 5, 12, 3, 5, "wall")
d.box(8, 1, 5, 8, 3, 5, "wall")
d.clear(10, 1, 5, 10, 2, 5)
d.door(10, 1, 5, "north", open=True)
stove(d, 2, 1, 7, "east")
d.box(2, 1, 8, 2, 1, 10, slab("wood", top=True))
d.set(2, 2, 8, "potted_fern")
d.set(2, 2, 10, "cake[bites=3]")
d.set(2, 1, 11, "barrel[facing=up]")
d.set(2, 1, 6, "composter[level=4]")
shelf(d, 2, 3, 7, "east")
shelf(d, 2, 3, 11, "east")
d.loot(3, 1, 11, "pantry", "north")
d.box(5, 1, 9, 6, 1, 10, slab("wood", top=True))
d.set(5, 2, 9, candles(3))
d.set(6, 2, 10, "potted_torchflower")
d.set(6, 2, 9, "orange_carpet")
d.set(5, 2, 10, "yellow_carpet")
for x, z, side in ((4, 9, "east"), (4, 10, "east"), (5, 8, "south"), (7, 10, "west"), (6, 11, "north")):
    seat(d, x, 1, z, side)
# At the back somebody weaves
d.set(3, 1, 2, "loom[facing=south]")
d.set(4, 1, 2, "loom[facing=south]")
for x, y, colour in ((6, 1, "orange"), (7, 1, "yellow"), (6, 2, "brown"), (2, 1, "white"), (2, 2, "orange"), (7, 1, "yellow")):
    d.set(x, y, 2, colour + "_wool")
d.loot(7, 1, 4, "workshop", "west")
seat(d, 4, 1, 4, "north")
rug(d, 3, 3, 6, 5, 1, ("yellow", "orange"), "stripes")
d.set(2, 1, 4, "orange_wool")
books(d, 7, 1, 3, "west")
# The hall, with a disc of stone that nobody has rolled for years
rolling_door(d, 9, 1, 7, "north")
d.set(12, 1, 7, "wood_log[axis=y]")
d.set(12, 2, 7, candles(2))
rug(d, 10, 6, 12, 7, 1, ("brown", "orange"), "checks")
# The bath is still warm
d.box(11, 0, 2, 12, 0, 3, "water")
d.box(11, -1, 2, 12, -1, 3, "waxed_copper_block")
d.box(9, 0, 2, 10, 0, 4, "accent")
d.box(11, 0, 4, 12, 0, 4, "accent")
d.set(9, 1, 2, "water_cauldron[level=3]")
d.set(9, 1, 4, "orange_wool")
d.set(12, 1, 4, "decorated_pot[facing=west]")
for x, z in ((4, 9), (10, 7), (3, 3), (10, 3)):
    d.set(x, 3, z, "lantern[hanging=true]")

# ---- The second cube: where they sit, read and make music
rug(d, 7, 3, 10, 6, 5, ("brown", "orange", "yellow"))
for x in (10, 11, 12):
    seat(d, x, 5, 2, "south")
seat(d, 12, 5, 3, "west")
seat(d, 12, 5, 4, "west")
table(d, 11, 5, 4, "potted_flowering_azalea_bush")
for x, some in ((6, (0, 1, 2, 4)), (7, (1, 3, 4, 5)), (8, (0, 2, 3))):
    books(d, x, 5, 2, "south", some)
books(d, 6, 6, 2, "south", (0, 1, 5))
d.set(8, 6, 2, candles(2))
d.bed(6, 5, 5, "north", "yellow")
d.set(6, 5, 6, "note_block")
d.set(12, 5, 7, "jukebox")
d.loot(6, 5, 7, "home", "east")
for x, z in ((8, 4), (11, 6)):
    d.set(x, 7, z, "lantern[hanging=true]")

# ---- The third: a bed as wide as the room
d.bed(7, 9, 3, "north", "orange")
d.bed(8, 9, 3, "north", "orange")
d.set(6, 9, 2, slab("wood", top=True))
d.set(6, 10, 2, candles(1))
d.set(9, 9, 2, "barrel[facing=up]")
rug(d, 6, 3, 9, 4, 9, ("orange", "brown"), "stripes")
d.set(9, 11, 4, "lantern[hanging=true]")

for x, y, z, side, colour in ((9, 7, 7, "north", "yellow"), (12, 7, 3, "west", "orange"), (6, 7, 4, "east", "brown"), (9, 7, 2, "south", "orange"), (7, 11, 2, "south", "yellow"), (8, 11, 2, "south", "brown"),
                             (4, 3, 2, "south", "orange"), (5, 3, 2, "south", "yellow"), (7, 3, 9, "west", "orange"), (7, 3, 10, "west", "brown")):
    if d.get(x, y, z) is None:
        tapestry(d, x, y, z, side, colour)

# ---- The first terrace: a kitchen garden, and breakfast
for x, z in rect(2, 11, 6, 11) | rect(2, 2, 2, 6):
    d.set(x, 4, z, "grass")
    bed_of(d, x, 4, z, ["azalea", "fern", "torchflower", "flowering_azalea", "short_grass", "orange_tulip"], .9)
d.set(2, 5, 8, BLOSSOM)
d.set(2, 4, 8, "grass")
table(d, 4, 5, 9, "cake[bites=2]")
seat(d, 3, 5, 9, "east")
seat(d, 5, 5, 9, "west")
d.set(2, 5, 2, LEAVES)
d.set(2, 6, 2, BLOSSOM)
for x, z, side in ((1, 11, "west"), (3, 12, "south"), (5, 12, "south"), (1, 4, "west"), (1, 3, "west")):
    ox, oz = step(x, z, side)
    planter(d, ox, 5, oz, 3)

# ---- The second: washing, and a bench in the shade of a pergola
washing(d, 7, 7, 12, 7, 9, ("orange", "white", "yellow", "brown"))
seat(d, 12, 9, 3, "west")
seat(d, 12, 9, 4, "west")
for z in (2, 5):
    d.box(12, 9, z, 12, 11, z, "wood_fence")
    d.box(11, 12, z, 13, 12, z, log("wood_beam", "x"))
d.set(12, 9, 2, "wood_fence")
for x in (11, 12, 13):
    d.box(x, 12, 1, x, 12, 6, lambda x, y, z: d.get(x, y, z) or (BLOSSOM if (x + z) % 3 == 0 else LEAVES if (x + z) % 3 == 1 else slab("wood")))
for x, z in ((13, 2), (13, 5), (11, 5)):
    vines(d, x, 11, z, 2)
planter(d, 14, 9, 6, 4)
planter(d, 14, 9, 7, 2)
planter(d, 14, 9, 3, 5)

# ---- The top: a cushion of copper
fill(d, TOP, 13, 13, slab("roof"))
fill(d, TOP - rim(TOP), 13, 13, "roof")

# ---- The garden at the foot of the stairs
for x, z in rect(10, 9, 14, 13) - rect(11, 9, 11, 13):
    d.set(x, 0, z, "grass")
for x, z in ((8, 13), (9, 14), (10, 14), (11, 13), (10, 13)):
    d.set(x, 0, z, "paving")
d.box(13, 1, 12, 13, 2, 12, "wood_log[axis=y]")
for x, y, z in ((13, 3, 12), (12, 3, 12), (14, 3, 12), (13, 3, 11), (13, 3, 13), (13, 4, 12), (14, 3, 13), (14, 2, 12)):
    d.set(x, y, z, BLOSSOM if x != 14 else LEAVES)
for x, z in rect(10, 9, 14, 13):
    if d.get(x, 0, z) == "grass":
        bed_of(d, x, 0, z, chance=.6)
d.set(12, 1, 9, LAMP)
d.set(10, 1, 9, LAMP)
finish(d, first=(7, 5, 9), second=(7, 9, 6), top=(8, 9, 4))
