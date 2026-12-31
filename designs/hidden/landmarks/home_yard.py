from cosy import *

# Four small wings around a court with a pool and a tree. The world outside gets one gate and small windows; everything looks inwards
S = 15
d = Design("home_yard", "House around a court", type="home", size=S, world="hidden")
ALL, COURT = rect(1, 1, 13, 13), rect(5, 6, 9, 9)
RING = ALL - COURT
WALLS = rim(ALL) | {(x, z) for x, z in RING if 4 <= x <= 10 and 5 <= z <= 10}
BACK = rect(1, 1, 13, 5)

d.box(0, 0, 0, 14, 0, 14, lambda x, y, z: "paving" if (x, z) not in ALL else "floor")
for x, z in rect(0, 0, 14, 14) - ALL:
    if (x + z) % 14 not in (0,) and not 5 <= x <= 9:
        d.set(x, 0, z, "grass" if x % 5 or z in (0, 14) else "paving")
fill(d, WALLS, 1, 3, "wall")
fill(d, RING, 4, 4, "flat_roof")
fill(d, BACK, 4, 4, "floor")
fill(d, rim(ALL), 4, 4, "accent")
fill(d, {(x, z) for x, z in WALLS if 4 <= x <= 10 and 5 <= z <= 10}, 4, 4, "accent")

# ---- The arcade: every wing opens to the court through arches
for x, z, side in ((4, 7, "east"), (10, 7, "west")):
    d.clear(x, 1, z, x, 2, z + 1)
    d.box(x, 3, z, x, 3, z + 1, slab("trim", top=True))
    for n, way in ((z, "north"), (z + 1, "south")):
        d.set(x, 3, n, stairs("trim", way, top=True))
for z in (5, 10):
    d.clear(6, 1, z, 8, 3, z)
    arch(d, 7, 3, z, "south")
for x, z in ((4, 5), (10, 5), (4, 10), (10, 10)):
    d.box(x, 1, z, x, 4, z, "trim")

# ---- The gate
d.clear(7, 1, 13, 7, 2, 13)
d.door(7, 1, 13, "north", open=True)
d.set(7, 3, 13, "yellow_stained_glass")
for x in (6, 8):
    d.set(x, 2, 13, "orange_stained_glass_pane")
for x in (5, 9):
    d.box(x, 1, 14, x, 4, 14, "trim")
    d.set(x, 5, 14, LAMP)
d.box(6, 4, 14, 8, 4, 14, "trim")
arch(d, 7, 3, 14, "south")
d.box(6, 5, 14, 8, 5, 14, slab("roof"))

for x, z, side in ((3, 13, "south"), (11, 13, "south"), (13, 12, "east"), (1, 12, "west"), (4, 1, "north"), (10, 1, "north")):
    window(d, x, 2, z, side, box="flowering_azalea" if side == "south" else None)
round_window(d, 1, 2, 7, "west")
round_window(d, 13, 2, 7, "east")
round_window(d, 7, 2, 1, "north", "yellow_stained_glass_pane")
window(d, 1, 2, 3, "west", glass="orange_stained_glass_pane")
window(d, 13, 2, 3, "east", glass="orange_stained_glass_pane")

# ---- The back wing has a second storey under a roof of copper
UP = rect(3, 1, 11, 5)
fill(d, rim(UP), 5, 7, "wall")
for x, z in ((3, 1), (11, 1), (3, 5), (11, 5)):
    d.box(x, 5, z, x, 7, z, "trim")
d.hip_roof(2, 0, 12, 6, 8, height=2)
d.box(4, 9, 2, 10, 9, 4, "roof")
d.box(4, 10, 2, 10, 10, 4, slab("roof"))
d.box(5, 10, 3, 9, 10, 3, "roof")
d.box(3, 9, 1, 11, 9, 1, stairs("roof", "south"))
fill(d, UP - rim(UP), 8, 8, "wood")
round_window(d, 7, 6, 5, "south", "yellow_stained_glass_pane")
d.box(6, 5, 5, 8, 7, 5, "wall")
d.clear(6, 5, 5, 8, 6, 5)
d.box(6, 5, 5, 6, 6, 5, "orange_stained_glass_pane")
d.box(8, 5, 5, 8, 6, 5, "orange_stained_glass_pane")
d.door(7, 5, 5, "north", open=True)
for x in (4, 10):
    window(d, x, 6, 5, "south", glass="yellow_stained_glass_pane", sill=None)
for x in (5, 9):
    window(d, x, 6, 1, "north")
for x, side in ((3, "west"), (11, "east")):
    d.clear(x, 5, 3, x, 6, 3)
    d.door(x, 5, 3, opposite(side))

# ---- The way around the court, on the roofs of the other wings
parapet(d, ALL, 5)
fill(d, UP, 5, 6, lambda x, y, z: d.get(x, y, z))
for x in range(3, 12):
    d.set(x, 5, 1, "wall")
    d.set(x, 6, 1, "wall" if x not in (5, 9) else "yellow_stained_glass_pane")
for x, z in {(x, z) for x in range(4, 11) for z in range(6, 11)} - rect(5, 6, 9, 9):
    if (x, z) not in ((4, 10), (10, 10)):
        d.set(x, 5, z, "waxed_copper_bars")
for x in (4, 10):
    d.set(x, 5, 10, "trim")
    d.set(x, 6, 10, LAMP)
    d.set(x, 5, 6, "waxed_copper_bars")
d.box(5, 4, 6, 9, 4, 6, slab("trim", top=True))            # a gallery along the upper rooms
d.clear(4, 5, 6, 4, 5, 6)
d.clear(10, 5, 6, 10, 5, 6)

# ---- The court: a pool, and a tree that has outgrown the roofs
d.box(5, 0, 6, 9, 0, 9, "cobbles")
d.box(6, 0, 7, 8, 0, 8, "water")
d.box(6, -1, 7, 8, -1, 8, "orange_terracotta")
d.set(6, 1, 8, "lily_pad")
d.set(8, -1, 7, LAMP)
d.set(5, 0, 9, "grass")
d.box(5, 1, 9, 5, 5, 9, "wood_log[axis=y]")
for x, y, z in ((5, 6, 9), (4, 6, 9), (6, 6, 9), (5, 6, 8), (6, 6, 8), (5, 7, 9), (4, 7, 9), (6, 7, 9), (5, 7, 8), (4, 6, 8), (6, 5, 9), (5, 7, 10), (5, 6, 10), (7, 6, 9), (5, 8, 9), (6, 7, 8), (5, 5, 8)):
    d.set(x, y, z, BLOSSOM if (x + y + z) % 3 else LEAVES)
d.set(9, 0, 9, "grass")
d.set(9, 1, 9, "flowering_azalea")
d.set(9, 0, 6, "grass")
d.set(9, 1, 6, "fern")
d.set(5, 0, 6, "grass")
d.set(5, 1, 6, "azalea")

# ---- The back wing: kitchen, table, and a stair at the east end
stove(d, 2, 1, 2, "east")
d.set(3, 1, 2, slab("wood", top=True))
d.set(3, 2, 2, "potted_fern")
d.set(2, 1, 3, slab("wood", top=True))
d.set(2, 2, 3, "cake[bites=4]")
d.set(2, 1, 4, "barrel[facing=up]")
shelf(d, 3, 3, 2, "south")
shelf(d, 2, 3, 4, "east")
d.loot(4, 1, 2, "pantry", "south")
d.flight(10, 1, 2, "west", 4)
d.set(12, 1, 2, slab("wood", top=True))
d.set(12, 1, 3, slab("wood", top=True))
d.set(12, 2, 2, candles(3))
d.set(12, 2, 3, "orange_carpet")
seat(d, 11, 1, 2, "east")
seat(d, 11, 1, 3, "east")
seat(d, 12, 1, 4, "north")
rug(d, 5, 3, 9, 4, 1, ("orange", "brown"), "checks")
d.set(6, 1, 2, "decorated_pot[facing=south]")
d.set(10, 1, 4, "jukebox")
d.set(4, 3, 4, "lantern[hanging=true]")
d.set(9, 3, 4, "lantern[hanging=true]")

for x, y, z, side, colour in ((5, 3, 4, "north", "orange"), (9, 3, 4, "north", "brown"), (3, 3, 9, "north", "yellow"), (11, 3, 9, "north", "orange"), (4, 7, 4, "east", "brown")):
    if d.get(x, y, z) is None:
        tapestry(d, x, y, z, side, colour)

# ---- The west wing: a bath, two blocks wide
d.box(2, 0, 7, 3, 0, 8, "water")
d.box(2, -1, 7, 3, -1, 8, "waxed_copper_block")
d.box(2, 0, 6, 3, 0, 6, "accent")
d.box(2, 0, 9, 3, 0, 9, "accent")
d.clear(2, 1, 5, 3, 3, 5)
d.box(2, 1, 5, 2, 3, 5, "wall")
d.box(2, 1, 10, 3, 3, 10, "wall")
d.set(2, 1, 9, "orange_wool")
d.set(2, 2, 9, candles(2, "orange"))
d.set(2, 1, 6, "water_cauldron[level=3]")
# A splinter of the old city, in a niche above the water
d.set(2, 2, 10, slab("trim"))
d.set(2, 2, 10, "prismarine_slab[type=bottom]")
d.set(2, 2, 11, LAMP)

# ---- The east wing: where they write and paint
for z, block in ((6, None), (7, "cartography_table"), (8, slab("wood", top=True)), (9, "wood_log[axis=y]")):
    d.set(12, 1, z, block)
d.set(12, 2, 8, candles(2))
books(d, 12, 1, 6, "west")
books(d, 12, 2, 6, "west", (0, 3, 5))
d.box(11, 1, 10, 12, 3, 10, "wall")
d.clear(11, 1, 10, 11, 2, 10)
d.loot(12, 1, 9, "records", "west")
d.box(11, 1, 5, 12, 3, 5, "wall")
d.clear(11, 1, 5, 11, 2, 5)

# ---- The front wing: the gate, a store, and somebody of copper waiting in a niche
d.box(5, 1, 11, 5, 3, 12, "wall")
d.clear(5, 1, 11, 5, 2, 11)
d.box(9, 1, 11, 9, 3, 12, "wall")
d.clear(9, 1, 11, 9, 2, 11)
for x, block in ((2, "barrel[facing=up]"), (3, "hay_block"), (4, "composter[level=6]")):
    d.set(x, 1, 12, block)
d.set(2, 1, 11, "barrel[facing=east]")
d.set(2, 2, 12, "decorated_pot[facing=east]")
d.life(12, 1, 11, "copper_golem")
d.set(12, 1, 12, slab("waxed_cut_copper"))
d.set(11, 1, 12, "loom[facing=north]")
d.set(10, 1, 12, "yellow_wool")
d.set(3, 3, 11, "lantern[hanging=true]")
d.set(11, 3, 11, "lantern[hanging=true]")
d.set(7, 3, 11, "lantern[hanging=true]")
rug(d, 6, 11, 8, 12, 1, ("orange", "brown"), "checks")

# ---- Upstairs: one long bedroom
for x in (4, 5):
    d.bed(x, 5, 3, "north", "orange")
d.box(7, 5, 3, 9, 5, 3, "waxed_copper_bars")
d.set(10, 5, 4, "barrel[facing=up]")
d.set(10, 6, 4, "potted_torchflower")
d.set(9, 5, 4, "white_wool")
d.loot(4, 5, 4, "home", "east")
rug(d, 5, 4, 9, 4, 5, ("yellow", "orange"), "checks")
d.set(7, 7, 3, "lantern[hanging=true]")

# ---- On the roofs: vines over the gate, a bench under the tree, a kitchen garden
for x in (2, 12):
    for z in (7, 8, 9):
        d.set(x, 4, z, "grass")
        bed_of(d, x, 4, z, ["azalea", "torchflower", "fern", "orange_tulip"], 1)
for x in (8, 12):
    for z in (11, 13):
        d.box(x, 5 if z == 11 else 7, z, x, 7, z, "wood_fence")
    d.set(x, 6, 13, "accent")
for x in (8, 10, 12):
    d.box(x, 8, 10, x, 8, 14, slab("wood"))
for x in (9, 11):
    for z in (11, 12, 13):
        d.set(x, 8, z, BLOSSOM if (x + z) % 3 == 0 else LEAVES)
for x, z in ((8, 14), (10, 14), (12, 14), (12, 10), (10, 11)):
    vines(d, x, 7, z, 2)
seat(d, 5, 5, 12, "north")
seat(d, 6, 5, 12, "north")
table(d, 10, 5, 12, candles(3))
seat(d, 9, 5, 12, "east")
seat(d, 11, 5, 12, "west")
planter(d, 2, 5, 14, 3)
for x, z, n in ((0, 5, 3), (0, 10, 4), (14, 5, 4), (14, 10, 3), (0, 9, 2), (14, 9, 2)):
    planter(d, x, 5, z, n)
smoke(d, 2, 1, 4, 9)
for x in (5, 9):
    d.set(x, 11, 3, "lightning_rod[facing=up]")
for x, y, n in ((3, 5, 3), (7, 5, 1), (11, 5, 4), (12, 4, 2)):
    planter(d, x, y, 0, n)
for x, z in rect(0, 0, 14, 14) - ALL:
    if d.get(x, 0, z) == "grass":
        bed_of(d, x, 0, z, chance=.5)
finish(d, roof=(3, 5, 8), east=(11, 5, 8), front=(7, 5, 11), upstairs=(6, 5, 4))
