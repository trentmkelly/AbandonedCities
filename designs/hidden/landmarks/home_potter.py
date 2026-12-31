from cosy import *

# A potter's house around a yard. The kiln is the tallest thing in it, and everything flat is covered with pots that dry
S = 13
d = Design("home_potter", "Potter's house", type="home", size=S, world="hidden")
HOUSE, SHOP = rect(1, 1, 11, 5), rect(7, 5, 11, 11)
KX, KZ = 3, 8

d.box(0, 0, 0, 12, 0, 12, lambda x, y, z: "floor" if (x, z) in HOUSE | SHOP else "cobbles" if z > 5 and x < 8 else "paving" if z > 11 else "grass")
for x, z in ((6, 12), (6, 11), (5, 11), (6, 10), (5, 12), (6, 9), (5, 9), (6, 7), (6, 6)):
    d.set(x, 0, z, "paving")

# ---- The house at the back, two storeys; the workshop in front of it, one
fill(d, rim(SHOP), 1, 3, "wall")
fill(d, SHOP, 4, 4, "flat_roof")
fill(d, rim(SHOP), 4, 4, "trim")
fill(d, rim(HOUSE), 1, 7, "wall")
fill(d, HOUSE, 4, 4, "floor")
fill(d, rim(HOUSE), 4, 4, "accent")
fill(d, HOUSE, 8, 8, "flat_roof")
fill(d, rim(HOUSE), 8, 8, "accent")
fill(d, rim(HOUSE), 9, 9, slab("roof"))
for x, z in rect(0, 0, 12, 12) - HOUSE - SHOP:
    for side in ORDER:
        if step(x, z, side) in HOUSE | SHOP and z not in (12,) and not (z >= 6 and x < 7):
            d.set(x, 1, z, stairs("trim", side))
            break

# ---- The kiln: a bottle of brick with hoops of copper
for y, r, block in ((1, 2.3, "accent"), (2, 2.3, "wall"), (3, 2.3, "wall"), (4, 2.3, "roof"), (5, 1.5, "wall"), (6, 1.5, "wall"), (7, 1.5, "roof"), (8, 1.1, "wall"), (9, 1.1, "wall"), (10, 1.1, "wall")):
    fill(d, disc(KX, KZ, r), y, y, block)
for x, z in disc(KX, KZ, 2.3) - disc(KX, KZ, 1.5):
    side = "east" if x < KX - 1 else "west" if x > KX + 1 else "south" if z < KZ else "north"
    d.set(x, 5, z, stairs("trim", side))
for x, z in disc(KX, KZ, 1.5) - disc(KX, KZ, 1.1):
    d.set(x, 8, z, slab("trim"))
for x, z in disc(KX, KZ, 1.1):
    d.set(x, 11, z, slab("roof") if (x, z) != (KX, KZ) else "campfire[facing=south,lit=true,signal_fire=false]")
d.set(KX, 10, KZ, "hay_block")
# Its mouth, and the pots in the fire
d.clear(KX - 1, 1, KZ - 1, KX + 1, 3, KZ + 1)
d.box(KX - 1, 0, KZ - 1, KX + 1, 0, KZ + 1, "foundation")
d.clear(KX, 1, KZ + 2, KX, 2, KZ + 2)
for x, side in ((KX - 1, "west"), (KX + 1, "east")):
    d.set(x, 2, KZ + 2, stairs("trim", side, top=True))
d.set(KX, 3, KZ + 2, "waxed_chiseled_copper")
d.set(KX, 0, KZ, "magma_block")
d.set(KX - 1, 1, KZ - 1, "decorated_pot[facing=south]")
d.set(KX + 1, 1, KZ - 1, "decorated_pot[facing=south]")
d.set(KX, 1, KZ - 1, "blast_furnace[facing=south,lit=true]")
d.set(KX, 2, KZ - 1, "decorated_pot[facing=south]")
d.set(KX - 1, 1, KZ, "decorated_pot[facing=east]")

# ---- The workshop opens to the yard with two arches
for z in (7, 9):
    d.clear(7, 1, z, 7, 2, z + (z == 9))
    d.box(7, 3, z, 7, 3, z + (z == 9), slab("trim", top=True))
d.clear(7, 1, 7, 7, 3, 7)
d.set(7, 3, 7, slab("trim", top=True))
d.box(7, 1, 6, 7, 3, 6, "trim")
d.box(7, 1, 8, 7, 3, 8, "trim")
round_window(d, 9, 2, 11, "south")
round_window(d, 11, 2, 8, "east")
d.box(8, 1, 5, 10, 3, 5, "wall")
d.clear(9, 1, 5, 9, 2, 5)
d.set(10, 1, 9, "clay")
d.set(10, 1, 10, "clay")
d.set(10, 2, 10, "clay")
d.set(8, 1, 10, "water_cauldron[level=3]")
d.set(9, 1, 7, "grindstone[face=floor,facing=east]")
d.set(10, 1, 7, stairs("wood", "east"))
d.set(9, 1, 10, slab("wood", top=True))
d.set(9, 2, 10, "decorated_pot[facing=north]")
d.set(8, 1, 6, slab("wood", top=True))
d.set(8, 2, 6, "flower_pot")
d.set(10, 1, 6, "barrel[facing=up]")
d.set(10, 2, 6, "decorated_pot[facing=west]")
shelf(d, 10, 3, 6, "west")
shelf(d, 10, 3, 10, "west")
d.loot(10, 1, 8, "workshop", "west")
d.set(9, 3, 8, "lantern[hanging=true]")

# ---- The house: door, kitchen, stairs
d.clear(5, 1, 5, 5, 2, 5)
d.door(5, 1, 5, "north", open=True)
d.set(5, 3, 5, "yellow_stained_glass")
d.set(4, 3, 6, slab("roof", top=True)) if d.get(4, 3, 6) is None else None
d.set(5, 3, 6, slab("roof", top=True))
d.set(6, 3, 6, slab("roof", top=True))
d.set(6, 2, 5, LAMP)
stove(d, 2, 1, 3, "east")
d.set(2, 1, 2, slab("wood", top=True))
d.set(2, 2, 2, "potted_fern")
d.set(2, 1, 4, "barrel[facing=up]")
shelf(d, 2, 3, 4, "east")
d.loot(3, 1, 2, "pantry", "south")
table(d, 5, 1, 3, candles(3))
table(d, 6, 1, 3, "cake[bites=3]")
seat(d, 4, 1, 3, "east")
seat(d, 5, 1, 2, "south")
seat(d, 6, 1, 2, "south")
climb(d, 7, 1, 2, "east", roof=8)
rug(d, 3, 3, 8, 4, 1, ("orange", "brown"), "checks")
d.set(10, 1, 4, "decorated_pot[facing=west]")
d.set(4, 3, 3, "lantern[hanging=true]")

# ---- Upstairs
d.box(7, 5, 3, 9, 5, 3, "wood_fence")
d.bed(3, 5, 3, "north", "orange")
d.bed(2, 5, 3, "north", "brown")
d.set(4, 5, 2, "barrel[facing=up]")
d.set(4, 6, 2, candles(2))
d.loot(2, 5, 4, "home", "east")
rug(d, 3, 4, 6, 4, 5, ("yellow", "orange"), "checks")
rug(d, 4, 3, 5, 3, 5, ("orange", "yellow"), "checks")
books(d, 6, 5, 2, "south")
d.set(6, 6, 2, "decorated_pot[facing=south]")
d.set(6, 7, 4, "lantern[hanging=true]")
tapestry(d, 5, 7, 2, "south", "orange")
d.clear(9, 5, 5, 9, 6, 5)
d.door(9, 5, 5, "south", open=True)
round_window(d, 5, 6, 5, "south", "yellow_stained_glass_pane")
for x in (3, 9):
    window(d, x, 6, 1, "north", box="fern")
round_window(d, 6, 2, 1, "north", "yellow_stained_glass_pane")
round_window(d, 1, 6, 3, "west")
window(d, 1, 2, 3, "west", box="flowering_azalea")
round_window(d, 11, 6, 3, "east")

# ---- On the workshop: boards full of pots, and a copper servant who turns them
for x, z in [(x, z) for x, z in rim(SHOP) if z > 5]:
    d.set(x, 5, z, slab("roof"))
for i, z in enumerate((6, 7, 8, 9, 10)):
    for x in (8, 10):
        if (x, z) not in ((10, 6), (8, 6)):
            d.set(x, 5, z, slab("wood", top=True))
            d.set(x, 6, z, "flower_pot" if (x + z) % 4 == 1 else f"decorated_pot[facing={'east' if x == 8 else 'west'}]")
d.life(9, 5, 8, "copper_golem")
d.set(9, 5, 11, "terracotta")
d.set(9, 6, 11, "decorated_pot[facing=south]")
for x, n in ((8, 3), (11, 2)):
    planter(d, x, 5, 12, n)
planter(d, 12, 5, 6, 3)

# ---- On the house: mats with the next lot, herbs along the back, and a shade to sit under
for y in range(5, 9):
    d.set(10, y, 6, "ladder[facing=south]")
d.clear(10, 9, 5, 10, 9, 5)
for x in range(2, 11):
    d.set(x, 8, 2, "grass")
    bed_of(d, x, 8, 2, ["short_grass", "fern", "torchflower", "azalea", "flowering_azalea"], .85)
rug(d, 6, 3, 9, 4, 9, ("orange", "brown"), "stripes")
for x, z, what in ((6, 3, "decorated_pot[facing=south]"), (8, 3, "decorated_pot[facing=south]"), (7, 4, "flower_pot"), (6, 4, "terracotta"), (9, 3, "flower_pot")):
    d.set(x, 9, z, what)
for x, z in ((1, 1), (1, 5), (4, 1), (4, 5)):
    d.box(x, 9, z, x, 11, z, "wood_fence")
for x in range(1, 5):
    for z in range(1, 6):
        d.set(x, 12, z, slab("wood") if z % 2 else LEAVES if (x + z) % 3 else BLOSSOM)
for x, z in ((1, 3), (4, 3), (2, 5), (1, 5), (3, 1)):
    vines(d, x, 11, z, 2)
seat(d, 2, 9, 4, "south")
seat(d, 3, 9, 4, "south")
planter(d, 5, 8, 0, 4)
planter(d, 0, 8, 3, 3)
planter(d, 12, 8, 3, 4)

# ---- Around the house
d.set(1, 1, 11, "clay")
d.set(1, 1, 12, "terracotta")
d.set(2, 1, 12, "decorated_pot[facing=south]")
d.set(0, 1, 11, "terracotta")
d.set(0, 1, 12, "terracotta")
d.set(0, 2, 12, "decorated_pot[facing=south]")
for x, z, leaves in ((0, 6, LEAVES), (0, 7, BLOSSOM), (12, 12, BLOSSOM), (12, 11, LEAVES), (12, 10, "fern")):
    d.set(x, 0, z, "grass")
    d.set(x, 1, z, leaves)

finish(d, roof=(9, 5, 7), upstairs=(4, 5, 4), top=(5, 9, 4))
