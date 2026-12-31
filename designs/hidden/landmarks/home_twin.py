from cosy import *

# Two families lived wall to wall under two vaults, until they took the wall away. One table runs through the hole now
S = 15
d = Design("home_twin", "House of two families", type="home", size=S, world="hidden")
WEST, EAST = rect(1, 5, 7, 12), rect(7, 1, 13, 10)
BACK = rect(1, 1, 7, 5)                                     # one storey, with a terrace on it
BOTH = WEST | EAST | BACK

d.box(0, 0, 0, 14, 0, 14, lambda x, y, z: "floor" if (x, z) in BOTH else "paving" if z > 11 and x < 11 or z > 12 and x < 13 else "grass")

# ---- Walls. The west house is higher and stands forward, the east house is lower and longer
fill(d, rim(EAST), 1, 5, "accent")
fill(d, rim(WEST), 1, 6, "wall")
fill(d, rim(BACK) | {(7, z) for z in range(1, 11)}, 1, 3, "wall")
fill(d, WEST | EAST, 4, 4, "floor")
fill(d, BACK - WEST, 4, 4, "flat_roof")
fill(d, rim(WEST) | rim(BACK), 4, 4, "trim")
d.clear(2, 4, 5, 6, 4, 5)
d.box(2, 4, 5, 6, 4, 5, "trim")
d.clear(2, 1, 5, 6, 3, 5)

# Two vaults of copper, with a valley between them
vaulted(d, {(x, z): [.5, 1.5, 2.5, 3, 3][min(x, 8 - x)] for x in range(8) for z in range(4, 14)}, 7)
vaulted(d, {(x, z): [.5, 1.5, 2, 2.5, 3][min(x - 6, 14 - x)] for x in range(8, 15) for z in range(0, 12)}, 6)
gable(d, [(x, z) for x in range(1, 8) for z in (5, 12)], 7)
gable(d, [(x, z) for x in range(8, 14) for z in (1, 10)], 6, "accent")
gable(d, [(7, z) for z in range(1, 13)], 5)
for x, y, z in ((4, 10, 13), (4, 10, 4), (10, 9, 11), (10, 9, 0)):
    d.set(x, y, z, "lightning_rod[facing=up]")

d.box(4, 9, 7, 4, 9, 10, "orange_stained_glass")            # light from above
d.box(10, 8, 4, 10, 8, 7, "yellow_stained_glass")
smoke(d, 1, 6, 1, 9)
for z in range(1, 11):                                      # the valley has grown over
    if z not in (4, 5, 9):
        d.set(8, 8, z, "moss_carpet" if z % 3 == 1 else BLOSSOM if z % 3 else LEAVES)

# ---- The west front: a round door, a balcony of flowers, a round window
d.clear(4, 1, 12, 4, 2, 12)
d.door(4, 1, 12, "north", open=True)
d.set(4, 3, 12, "yellow_stained_glass")
for x, side in ((3, "west"), (5, "east")):
    d.set(x, 1, 13, "trim")
    d.set(x, 2, 13, "trim")
    d.set(x, 3, 13, "trim")
d.set(4, 3, 13, slab("trim", top=True))
d.box(2, 4, 13, 6, 4, 13, "trim")
for x in range(2, 7):
    d.set(x, 5, 13, "grass" if x != 4 else "waxed_copper_bars")
for x, plant in ((2, LEAVES), (3, "torchflower"), (5, "flowering_azalea"), (6, BLOSSOM)):
    d.set(x, 6, 13, plant)
round_window(d, 4, 7, 12, "south")
vines(d, 2, 3, 13, 2)
vines(d, 6, 3, 13, 3)
d.set(2, 2, 12, LAMP)
d.set(6, 2, 12, LAMP)

# ---- The east front: arched, with a bench
d.clear(10, 1, 10, 10, 2, 10)
d.door(10, 1, 10, "north", hinge="right")
d.set(10, 3, 10, "orange_stained_glass")
for x in (9, 11):
    d.set(x, 3, 11, stairs("roof", "west" if x == 9 else "east", top=True))
d.set(10, 3, 11, slab("roof", top=True))
d.box(9, 4, 11, 11, 4, 11, slab("roof"))
round_window(d, 10, 6, 10, "south", "yellow_stained_glass_pane")
d.set(8, 2, 10, "yellow_stained_glass_pane")
d.set(12, 2, 10, "yellow_stained_glass_pane")
seat(d, 12, 1, 11, "south")
seat(d, 13, 1, 11, "south")
d.set(8, 1, 11, LAMP)
for z in (3, 8):
    round_window(d, 13, 2, z, "east")
    window(d, 13, 5, z, "east", glass="orange_stained_glass_pane", sill=None)
round_window(d, 10, 6, 1, "north")
round_window(d, 10, 2, 1, "north", "yellow_stained_glass_pane")
for z in (8, 10):
    window(d, 1, 2, z, "west", box="flowering_azalea")
for z in (8, 10):
    window(d, 1, 6, z, "west", glass="orange_stained_glass_pane")
window(d, 1, 2, 3, "west")
window(d, 4, 2, 1, "north", box="azalea")

# ---- Where the wall was: a rough edge, a beam and two posts
for z in range(4, 10):
    for y in range(1, 4):
        if not (z == 4 and y != 2 or z == 9 and y > 1 or z == 8 and y == 3):
            d.clear(7, y, z, 7, y, z)
d.box(7, 4, 3, 7, 4, 10, log("wood_beam", "z"))
d.box(7, 1, 5, 7, 3, 5, "wood_log[axis=y]")
d.clear(7, 1, 5, 7, 3, 5)
d.set(7, 3, 5, log("wood_beam", "z"))
d.box(7, 0, 4, 7, 0, 9, "wall")

# ---- One table
for x in range(4, 11):
    table(d, x, 1, 7)
for x, top in ((4, "cake[bites=3]"), (5, "orange_carpet"), (6, candles(3)), (7, "decorated_pot[facing=south]"), (8, "yellow_carpet"), (9, candles(2, "orange")), (10, "cake[bites=5]")):
    d.set(x, 2, 7, top)
for x, z in ((4, 6), (5, 6), (8, 6), (9, 6), (10, 6)):
    seat(d, x, 1, z, "south")
for x, z in ((5, 8), (6, 8), (9, 8), (10, 8)):
    seat(d, x, 1, z, "north")
seat(d, 11, 1, 7, "west")
hanging_lamp(d, 5, 3, 7, 0)
hanging_lamp(d, 9, 3, 7, 0)

# ---- West: the big kitchen, for all of them
stove(d, 2, 1, 5, "east")
stove(d, 2, 1, 6, "east", kettle=False)
d.set(2, 2, 6, None)
d.set(2, 1, 4, slab("wood", top=True))
d.set(2, 2, 4, "potted_fern")
d.set(2, 1, 7, "barrel[facing=up]")
d.set(2, 3, 5, slab("trim", top=True))
shelf(d, 2, 3, 6, "east")
d.loot(2, 1, 2, "pantry", "east")
d.set(3, 1, 2, "barrel[facing=up]")
d.set(5, 1, 2, "hay_block")
d.set(6, 1, 2, "composter[level=5]")
d.set(5, 2, 2, "decorated_pot[facing=south]")
shelf(d, 3, 3, 2, "south")
d.life(4, 1, 3, "copper_golem")
rug(d, 3, 9, 5, 11, 1, ("orange", "yellow"), "checks")
# ... and the stair to their rooms

# ---- East: what used to be the other kitchen is for games and music now
d.set(8, 1, 2, "jukebox")
d.set(9, 1, 2, "note_block")
d.set(12, 1, 2, "yellow_wool")
d.set(11, 1, 2, "orange_wool")
d.set(12, 1, 3, "orange_wool")
books(d, 12, 1, 5, "west")
books(d, 12, 2, 5, "west", (1, 2, 4))
d.loot(12, 1, 4, "records", "west")
rug(d, 8, 3, 11, 5, 1, ("brown", "orange", "yellow"))
d.set(9, 2, 2, "waxed_copper_golem_statue[copper_golem_pose=star,facing=south]")

# ---- Two stairs, as before, but upstairs there is a door between the houses now
climb(d, 2, 1, 11, "north", roof=7)
climb(d, 12, 1, 9, "north", roof=6)
d.clear(7, 5, 8, 7, 6, 8)
d.box(3, 5, 9, 3, 5, 11, "wood_fence")
d.box(11, 5, 7, 11, 5, 9, "wood_fence")
d.bed(5, 5, 7, "north", "orange")
d.bed(6, 5, 7, "north", "orange")
d.set(4, 5, 6, "barrel[facing=up]")
d.set(4, 6, 6, candles(2))
d.loot(6, 5, 10, "home", "west")
d.set(6, 5, 11, "loom[facing=west]")
d.set(4, 5, 11, "potted_flowering_azalea_bush") if d.get(4, 4, 11) else None
rug(d, 4, 8, 6, 10, 5, ("yellow", "orange"), "stripes")
d.clear(3, 5, 5, 3, 6, 5)
d.door(3, 5, 5, "south", open=True)
for x, colour in ((8, "yellow"), (10, "orange"), (12, "brown")):
    d.bed(x, 5, 3, "north", colour)
d.set(9, 5, 2, "barrel[facing=up]")
d.set(9, 6, 2, candles(1, "yellow"))
d.set(11, 5, 2, "orange_wool")
d.set(8, 5, 5, "yellow_wool")
d.set(8, 5, 9, "barrel[facing=up]")
rug(d, 8, 5, 11, 6, 5, ("orange", "brown"), "checks")
tapestry(d, 3, 3, 11, "north", "orange")
tapestry(d, 5, 3, 11, "north", "yellow")
tapestry(d, 9, 3, 9, "north", "brown")
tapestry(d, 11, 3, 9, "north", "orange")
hanging_lamp(d, 3, 8, 8, 1)
d.set(10, 7, 6, "lantern[hanging=true]")

# ---- The terrace behind the west house: a swing for two, and herbs
for x, z in [(x, 1) for x in range(1, 7)] + [(1, z) for z in range(2, 5)]:
    d.set(x, 5, z, "wall")
    d.set(x, 6, z, slab("roof"))
for x in (2, 3, 5, 6):
    d.set(x, 4, 2, "grass")
    bed_of(d, x, 4, 2, ["torchflower", "azalea", "fern", "orange_tulip", "flowering_azalea"], 1)
seat(d, 6, 5, 4, "west")
seat(d, 6, 5, 3, "west")
table(d, 5, 5, 3, "decorated_pot[facing=south]")
planter(d, 0, 5, 3, 4)
planter(d, 0, 5, 1, 2)
planter(d, 3, 5, 0, 3)

# ---- Two front gardens, one of them mown
for x, z in rect(0, 0, 14, 14):
    if d.get(x, 0, z) == "grass":
        bed_of(d, x, 0, z, chance=.55 if x > 7 else .3)
finish(d, west=(4, 5, 9), east=(9, 5, 6), terrace=(4, 5, 4))
