import math

from homely import *
from kit import Design

# Slabs like leaves in a stream, each smaller than the one below, with glass between them and gardens on their rims. A brook springs
# from the crystal on the roof, falls from leaf to leaf, comes in through the ceiling and leaves by the front door.
S = 15
d = Design("home_terraces", "Terrace house", type="home", size=S, world="deep")
# Layer of each slab, its middle, how far it reaches
LEAVES = [(5, 7.3, 6.7, 7.2, 6.6), (10, 5.5, 5.3, 5.5, 5.2), (15, 4.3, 4.2, 4.0, 3.9)]
# The rooms under them
ROOMS = [(1, 6.9, 6.0, 5.8, 5.0), (6, 5.0, 4.9, 4.3, 4.2), (11, 4.1, 4.0, 3.2, 3.2)]


def oval(cx, cz, rx, rz, x, z, wave=0.0):
    a = math.atan2(z - cz, x - cx)
    return math.hypot((x - cx) / rx, (z - cz) / rz) / (1 + wave * math.cos(3 * a + .9))


ground(d, lambda x, z, r: "grass" if r > 8.6 else "paving")
leaf, room = [], []
for y, cx, cz, rx, rz in LEAVES:
    cells = {(x, z) for x in range(S) for z in range(S) if oval(cx, cz, rx, rz, x, z, .05) <= 1}
    inner = {(x, z) for x, z in cells if all((x + a, z + b) in cells for a, b in SIDES.values())}
    leaf.append(cells)
    for x, z in cells:
        d.set(x, y, z, "floor" if (x, z) in inner else "wall")
for i, (y, cx, cz, rx, rz) in enumerate(ROOMS):
    cells = {(x, z) for x in range(S) for z in range(S) if oval(cx, cz, rx, rz, x, z) <= 1}
    hollow = {(x, z) for x, z in cells if all((x + a, z + b) in cells for a, b in SIDES.values())}
    room.append(hollow)
    # A band of metal under the rim of the leaf above
    for x, z in leaf[i] - cells:
        if all((x + a, z + b) in leaf[i] for a, b in SIDES.values()):
            d.set(x, y + 3, z, slab("roof", top=True))
    for x, z in cells - hollow:
        a = math.degrees(math.atan2(z - cz, x - cx)) % 360
        # Glass towards the gardens, stone towards the north-west
        d.box(x, y, z, x, y + 3, z, "wall" if 150 < a < 300 else "light_blue_stained_glass")
    if y == 1:
        for x, z in hollow:
            d.set(x, 0, z, "floor")

# ---- The brook
BROOK = [(15, [(4, 4), (5, 4), (5, 5), (6, 5), (6, 6), (7, 6)]), (10, [(8, 6), (8, 7), (7, 7), (7, 8), (6, 8), (6, 9), (6, 10)]),
         (5, [(6, 11), (7, 11), (7, 10), (8, 10), (9, 10), (9, 9), (10, 9), (10, 8), (10, 7), (9, 7)]), (0, [(9, 7), (9, 8), (8, 8), (8, 9), (7, 9), (7, 10), (7, 11), (7, 12)])]
for y, way in BROOK:
    for i, (x, z) in enumerate(way):
        d.set(x, y, z, "sea_lantern" if i % 4 == 2 else "blue_ice")
for x, z, low, high in ((8, 6, 11, 15), (6, 11, 6, 10), (9, 7, 1, 4)):
    d.box(x, low, z, x, high, z, "light_blue_stained_glass")
for x in range(5, 10):
    for z in (12, 13, 14):
        r = math.hypot(x - 7, (z - 12.6) * 1.3)
        d.set(x, 0, z, "sea_lantern" if r < .6 else "blue_ice" if r < 1.7 else "trim" if r < 2.6 else d.get(x, 0, z))
# The spring: a crystal in a ring of moss
for x, z in ((3, 3), (3, 4), (3, 5), (4, 5), (4, 3), (5, 3), (2, 4), (2, 5), (3, 2), (4, 2)):
    d.set(x, 15, z, "moss_block")
d.set(4, 15, 4, GLOW)
d.set(4, 16, 4, "light_blue_stained_glass")
d.set(4, 17, 4, "amethyst_block")
d.set(4, 18, 4, "amethyst_cluster[facing=up]")
for side, (a, b) in SIDES.items():
    if side != "east":
        d.set(4 + a, 16, 4 + b, "amethyst_cluster[facing=up]")
    d.set(4 + a, 17, 4 + b, f"amethyst_cluster[facing={side}]")
for x, z in ((3, 2), (2, 5)):
    d.set(x, 16, z, leaves("azalea"))
d.set(2, 16, 4, leaves("flowering_azalea"))

# ---- Gardens on the rims
free = lambda i, x, z: (x, z) in leaf[i] and d.get(x, LEAVES[i][0], z) == "floor"
for i, spots in ((0, [(x, z) for x in range(10, 14) for z in range(2, 7) if (x, z) != (10, 4) and (x, z) != (10, 5)] + [(x, z) for x in range(1, 5) for z in range(9, 13)] + [(12, 9), (11, 10), (11, 11), (12, 10)]),
                 (1, [(x, z) for x in range(9, 11) for z in range(2, 6)] + [(8, 2), (8, 3), (2, 7), (2, 8), (3, 8), (3, 9), (4, 9)])):
    for x, z in spots:
        if free(i, x, z):
            d.set(x, LEAVES[i][0], z, "moss_block")


def tree(x, y, z, height, reach, low):
    d.box(x, y, z, x, y + height - 1, z, "cherry_log[axis=y]")
    for a in range(-3, 4):
        for b in range(-3, 4):
            for up in range(-1, 3):
                at = (x + a, y + height - 1 + up, z + b)
                if math.sqrt(a * a + b * b + (up * 1.5) ** 2) <= reach and 0 <= at[0] < S and 0 <= at[2] < S and d.get(*at) is None:
                    d.set(*at, leaves("cherry"))


tree(12, 6, 4, 3, 2.3, 0)
tree(3, 6, 10, 2, 1.6, 0)
tree(9, 11, 3, 2, 1.6, 0)
for at, plant in {(11, 6, 2): "azalea", (13, 6, 6): "flowering_azalea", (12, 6, 9): "flowering_azalea", (11, 6, 11): "azalea", (2, 6, 9): "azalea", (4, 6, 11): "flowering_azalea",
                  (4, 11, 9): "azalea", (2, 11, 7): "flowering_azalea", (9, 11, 5): "azalea"}.items():
    d.set(*at, plant)
# A low curb of stone with lights in it
for i, (y, *_ ) in enumerate(LEAVES[:2]):
    for x, z in leaf[i]:
        if d.get(x, y, z) == "wall" and d.get(x, y + 1, z) is None and (x - 6) + (z - 6) > 1:
            d.set(x, y + 1, z, slab("trim"))
            if (x + 2 * z) % 5 == 0:
                d.set(x, y, z, "sea_lantern")
seat(d, 11, 6, 7, "south", "waxed_cut_copper")
seat(d, 12, 6, 7, "south", "waxed_cut_copper")
seat(d, 7, 11, 8, "east", "waxed_cut_copper") if d.get(7, 11, 8) is None else None

# ---- Doors and windows
d.clear(6, 1, 10, 8, 3, 10)
for x, facing in ((6, "west"), (8, "east")):
    d.set(x, 3, 10, stairs("trim", facing, top=True))
d.clear(9, 6, 4, 9, 8, 5)
d.clear(7, 11, 4, 7, 13, 5)
for x, y, z in ((2, 1, 5), (2, 1, 6), (6, 1, 2), (7, 1, 2), (1, 6, 5), (5, 6, 1), (4, 6, 1), (1, 11, 4), (4, 11, 1)):
    for up in (1, 2):
        if d.get(x, y + up, z) == "wall":
            d.set(x, y + up, z, "light_blue_stained_glass")
        else:
            print("no wall at", x, y + up, z)

# ---- Stairs
for x, y, z, start in ((3, 1, 4, 2), (4, 6, 2, 0)):
    d.clear(x, y + 4, z, x + 1, y + 4, z + 1)
    winding(d, x, y, z, 5, start=start)

# ---- The living room: kitchen at the back, a table by the fall, a bath by the garden
for x, block in ((6, "barrel[facing=up]"), (7, "smoker[facing=south]"), (8, "waxed_cut_copper"), (9, "water_cauldron[level=3]"), (10, "waxed_cut_copper")):
    d.set(x, 1, 3, block)
d.set(8, 2, 3, "decorated_pot[facing=south]")
shelf(d, 9, 3, 3, "south")
shelf(d, 10, 3, 3, "south")
for z in (5, 6):
    d.set(10, 1, z, slab("waxed_cut_copper", top=True))
    seat(d, 11, 1, z, "west", "warped")
    seat(d, 9, 1, z, "east", "warped")
d.set(10, 2, 5, "sea_pickle[pickles=3]")
d.set(10, 4, 5, GLOW)
d.set(10, 3, 5, "amethyst_cluster[facing=down]")
for x, z in ((3, 7), (4, 7), (3, 8), (4, 8), (4, 9)):
    d.set(x, 0, z, "sea_lantern" if (x, z) == (4, 8) else "light_blue_concrete")
flap(d, 3, 1, 6, "south", open=True)
d.set(5, 1, 7, slab("trim"))
d.set(5, 1, 8, slab("trim"))
d.set(5, 1, 9, "waxed_copper_block")
d.set(5, 2, 9, "waxed_lightning_rod[facing=west]")

# ---- Where they slept
for z in (6, 7):
    d.bed(4, 6, z, "west", "cyan")
crystal(d, 2, 6, 6)
d.set(2, 6, 6, "waxed_chiseled_copper")
d.bed(6, 6, 7, "east", "magenta")
golem(d, 6, 6, 8, "north")
d.set(5, 6, 8, "yellow_wool")
d.loot(8, 6, 6, "home", "west")
books(d, 7, 6, 3, "south")
d.set(6, 6, 2, "waxed_cut_copper")
d.set(6, 7, 2, "white_candle[candles=3,lit=false]")
d.set(7, 9, 5, "sea_lantern")

# ---- The studio: a ship of the air, as long as an arm, waits for its second wing
d.set(4, 11, 6, "smithing_table")
d.set(4, 12, 6, "waxed_lightning_rod[facing=west]")
d.set(3, 12, 6, None)
flap(d, 4, 12, 5, "north", open=False)
d.set(3, 11, 6, "loom[facing=north]")
d.set(5, 11, 6, "grindstone[face=floor,facing=north]")
d.loot(6, 11, 3, "workshop", "west")
d.set(3, 11, 3, "waxed_copper_grate")
d.set(3, 12, 3, GLOW)
seat(d, 2, 11, 4, "east", "warped")
d.save()
