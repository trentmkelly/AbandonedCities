from cosy import *

# One old person, one chair, one very good view. The house bends around the chair like an arm
S = 13
CX, CZ = 6, 8
d = Design("home_quiet", "Quiet house", type="home", size=S, world="hidden")


def r(x, z):
    return math.hypot(x - CX, z - CZ)


ALL = {(x, z) for x in range(S) for z in range(S)}
SHELL = {(x, z) for x, z in ALL if 2.4 < r(x, z) <= 6.1 and z <= 8} | {(x, 9) for x in (0, 1, 2, 3, 9, 10, 11, 12)}
ROOM = {(x, z) for x, z in ALL if 3.3 < r(x, z) <= 5.1 and z <= 8}
BULGE = rect(1, 3, 3, 5) | rect(9, 3, 11, 5)                # a cupboard on one side, the stove on the other
HOUSE = SHELL | BULGE
TERRACE = disc(CX, CZ, 2.4)

for x, z in ALL:
    d.set(x, 0, z, "floor" if (x, z) in ROOM else "foundation" if (x, z) in HOUSE else "paving" if (x, z) in TERRACE or x in (5, 6, 7) and z > 9 else "grass")

# ---- Walls: closed and thick towards the hill, open towards the chair
for x, z in HOUSE - ROOM:
    fill(d, {(x, z)}, 1, 3, "wall")
for x, z in ALL - HOUSE:
    if z < 9 and (x, z) not in TERRACE:
        for side in ORDER:
            if step(x, z, side) in HOUSE:
                d.set(x, 1, z, stairs("trim", side))
                break
INNER = {(x, z) for x, z in SHELL if r(x, z) <= 3.3 and z <= 8}
for x, z in INNER:
    d.box(x, 1, z, x, 3, z, "trim")
for x, z, side in ((6, 5, "south"), (3, 8, "east"), (9, 8, "west")):
    d.clear(x, 1, z, x, 2, z)
    d.set(x, 3, z, slab("trim", top=True))
for x, z in ((5, 5), (7, 5), (3, 7), (9, 7)):
    d.set(x, 2, z, "orange_stained_glass_pane")
    d.set(x, 3, z, "yellow_stained_glass_pane")

# ---- A roof of turf with a copper lip
for x, z in HOUSE:
    d.set(x, 4, z, "grass" if 3.3 < r(x, z) <= 5.4 and z <= 8 else "accent")
for x, z in HOUSE:
    if not (3.3 < r(x, z) <= 5.4) or z == 9:
        d.set(x, 5, z, slab("roof"))
    elif 3.8 < r(x, z) < 5.05 and z < 8:
        d.set(x, 5, z, "grass")
for x, z in TERRACE:
    if r(x, z) > 1.9 and z < 9:
        d.set(x, 4, z, slab("roof", top=True))              # eaves over the edge of the terrace
for x, z in sorted(HOUSE):
    if d.get(x, 5, z) == "grass":
        bed_of(d, x, 5, z, ["short_grass", "short_grass", "fern", "torchflower", "orange_tulip", "azalea"], .75)
    elif d.get(x, 4, z) == "grass" and x < 10:
        bed_of(d, x, 4, z, ["short_grass", "moss_carpet", "fern"], .6)
for x, z, n in ((0, 6, 2), (2, 2, 3), (10, 2, 2), (6, 1, 1), (12, 6, 2)):
    if d.get(x, 4, z) is None:
        planter(d, x, 4, z, n, plant="fern")

# ---- The chair
fill(d, disc(CX, CZ, 1.5), 1, 1, slab("trim"))
d.set(CX, 1, CZ, "trim")
d.set(CX, 2, CZ, stairs("orange_wool", "north"))
d.set(CX - 1, 1, CZ, "trim")
d.set(CX - 1, 2, CZ, "potted_torchflower")
d.set(CX + 1, 1, CZ, "trim")
d.set(CX + 1, 2, CZ, candles(1))

# ---- Nothing in front of it that is higher than a flower
for x, z in ALL:
    if d.get(x, 0, z) == "grass" and z > 8:
        bed_of(d, x, 0, z, ["short_grass", "torchflower", "wildflowers[flower_amount=3,facing=north]", "orange_tulip", "fern", "moss_carpet"], .85)
for x in (4, 8):
    d.set(x, 1, 12, "trim")
    d.set(x, 2, 12, LAMP)

window(d, 2, 2, 9, "south", glass="yellow_stained_glass_pane", box="fern")
window(d, 9, 2, 9, "south", glass="yellow_stained_glass_pane", sill=None)
planter(d, 0, 4, 10, 2, plant="fern")
planter(d, 1, 4, 10, 3, plant=BLOSSOM)
planter(d, 3, 4, 10, 2, plant="torchflower")
d.box(0, 1, 10, 2, 1, 10, stairs("trim", "north"))
d.set(2, 1, 10, "grass")

# ---- The stair to the bees at the east end
for i in range(4):
    if i:
        d.box(11, 1, 12 - i, 11, i, 12 - i, "wall")
    d.set(11, 1 + i, 12 - i, stairs("trim", "north"))
d.clear(11, 5, 9, 11, 7, 9)
d.set(11, 4, 9, stairs("trim", "north"))
d.set(10, 5, 5, "beehive[facing=south,honey_level=5]")
d.clear(10, 6, 5, 10, 6, 5)
d.set(9, 5, 4, "beehive[facing=south,honey_level=3]")
d.clear(9, 6, 4, 9, 6, 4)

# ---- The west end: one narrow bed. Then books, then the kettle
d.bed(2, 1, 7, "south", "brown")
d.set(1, 1, 8, "barrel[facing=up]")
d.set(1, 2, 8, candles(1))
d.set(1, 1, 7, slab("wood", top=True))
d.set(1, 2, 7, "potted_fern")
window(d, 0, 2, 7, "west", glass="yellow_stained_glass_pane", sill=None) if (0, 7) in HOUSE else None
for x, z, side, some in ((5, 3, "south", (0, 1, 2, 5)), (7, 3, "south", (1, 3, 4))):
    books(d, x, 1, z, side, some)
    books(d, x, 2, z, side, some[1:])
d.set(6, 1, 3, slab("wood", top=True))
d.set(6, 2, 3, "decorated_pot[facing=south]")
round_window(d, 6, 2, 2, "north", "yellow_stained_glass_pane")
d.loot(4, 1, 4, "home", "south")
stove(d, 9, 1, 4, "west")
d.set(8, 1, 4, slab("wood", top=True))
d.set(8, 2, 4, "cake[bites=6]")
d.set(11, 1, 7, slab("wood", top=True))
d.set(11, 2, 7, candles(2))
d.set(11, 1, 6, "barrel[facing=up]") if (11, 6) in ROOM else None
d.loot(11, 1, 8, "pantry", "west")
seat(d, 10, 1, 6, "south")
window(d, 12, 2, 7, "east", glass="orange_stained_glass_pane", sill=None)
smoke(d, 10, 3, 1, 7)
d.set(6, 3, 4, "lantern[hanging=true]")
d.set(2, 3, 6, "lantern[hanging=true]")
d.set(10, 3, 7, "lantern[hanging=true]")
for x, z in ROOM:
    if d.get(x, 1, z) is None and r(x, z) < 4.6:
        d.set(x, 1, z, ("orange_carpet", "brown_carpet")[(x + z) % 2])

# ---- The cupboard in the corner. There is no back to it, and no floor
d.door(3, 1, 4, "west")
d.set(3, 3, 4, "wall")
d.clear(2, 1, 4, 2, 3, 4)
d.box(1, -4, 3, 3, -1, 5, "foundation")
for y in range(-3, 1):
    d.set(2, y, 4, "ladder[facing=east]")
d.box(1, 0, 3, 1, 0, 5, "foundation")
shelf(d, 2, 3, 4, "east")

# Below it lies what they brought from home: rings within rings around a needle, polished, under a mat that is folded back today
CELLAR = disc(CX, CZ, 3.7)
fill(d, disc(CX, CZ, 4.7), -4, -1, "foundation")
fill(d, CELLAR, -3, -1, "air")
d.dig(3, -3, 4, 3, -2, 5)
d.dig(4, -3, 5, 4, -2, 5)
d.dig(3, -3, 5, 4, -2, 6)
for x, z in CELLAR:
    n = r(x, z)
    d.set(x, -4, z, "waxed_chiseled_copper" if n < .5 else "smooth_quartz" if n < 1.2 else "waxed_copper_block" if n < 2.1 else "smooth_quartz" if n < 2.9 else "waxed_copper_block")
    if n <= 3.2 and not (x >= 6 and z >= 8):
        d.set(x, -3, z, ("brown_carpet", "orange_carpet", "brown_carpet", "yellow_carpet")[int(n + .4)])
d.set(9, -3, 10, "brown_wool")
d.set(8, -3, 11, "orange_wool")
d.loot(3, -3, 9, "records", "east")
d.set(4, -3, 10, slab("wood", top=True))
d.set(4, -2, 10, candles(2))
d.set(6, -1, 5, "lantern[hanging=true]")
finish(d, chair=(6, 1, 10), roof=(11, 5, 8), cellar=(6, -3, 9), bed=(3, 1, 8))
