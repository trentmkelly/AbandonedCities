import math

from homely import *
from kit import Design

# A long smooth house that lies in the ground like a whale asleep. Its one round eye looks into a sunken court, and is the door as well.
S = 13
d = Design("home_low", "Sunken house", type="home", size=S, world="deep")
M = 6.5
CZ, WIDE, LONG, HIGH = 4.0, 3.95, 6.45, 7.4


def hull(by=0.0):
    """The back of the whale: rounder at one end, thinner at the other. Its sides go straight down into the ground."""
    def field(x, y, z):
        u = (x - M) / (LONG - by)
        lean = 1 - .16 * u                                  # it grows lower and thinner to the east
        v = (z - CZ) / ((WIDE - by) * lean)
        w = np.maximum(y - .5, 0) / ((HIGH - .5 - by) * lean)
        return np.abs(u) ** 2.6 + np.abs(v) ** 2.3 + w ** 2.1 - 1
    return field


court = {(x, z) for x in range(S) for z in range(6, S) if math.hypot(x - 6, z - 8.2) <= 3.5}
body = filled(S, hull(), 0, 9)
rooms = filled(S, hull(1.0), 1, 8)
base = {(x, z) for x, y, z in body if y == 0}
deep = {(x, z) for x, z in base if all((x + a, z + b) in base for a, b in SIDES.values())}

ground(d, lambda x, z, r: "grass" if (x, z) not in base and min(abs(x - a) + abs(z - b) for a, b in base | court) < 3 and z < 9 else "paving")
rounded(d, hull(), 1, 9, "roof")
for x, y, z in rooms:
    d.clear(x, y, z, x, y, z)
seal(d, rooms, "roof")
for x, z in base:
    d.box(x, -4, z, x, 0, z, "wall")
for x, z in court - base:
    d.set(x, -4, z, "floor")
    d.dig(x, -3, z, x, 0, z)
for x in range(S):
    for z in range(6, S):
        if (x, z) not in court | base and any((x + a, z + b) in court for a in (-1, 0, 1) for b in (-1, 0, 1)):
            d.box(x, -4, z, x, 0, z, "trim")
for x, z in deep:
    d.dig(x, -3, z, x, 0, z)
    d.set(x, -4, z, "floor")

# The eye: a thick ring with a lens in it
for x in range(2, 11):
    for y in range(-3, 5):
        r = math.hypot(x - 6, y - .0)
        if r <= 3.6:
            for z in (6, 7, 8) if (x, 6) in deep and x < 8 else (7, 8):
                d.set(x, y, z, "water" if y <= 0 else None)
                if y > 0:
                    d.clear(x, y, z, x, y, z)
            if r > 2.6:
                d.set(x, y, 7, "wall")
                d.set(x, y, 8, "wall")
            else:
                d.set(x, y, 7, "light_blue_stained_glass")
d.clear(5, -3, 7, 7, -1, 7)
d.dig(5, -3, 7, 7, -1, 8)

# A seam of light along the spine, and gills of glass
for x in range(1, 12):
    top = max((y for y in range(1, 9) if d.get(x, y, 4)), default=0)
    if "_slab" in d.get(x, top, 4):
        d.clear(x, top, 4, x, top, 4)
        top -= 1
    d.set(x, top, 4, GLOW if x % 3 else "wall")
for x in (3, 5, 9, 11):
    for y in (1, 2, 3):
        for z in range(9):
            if d.get(x, y, z) in ("roof",) and (z < 3 or z > 4 and x > 8) and (x, y, z) not in rooms:
                d.set(x, y, z, "light_blue_stained_glass")

# ---- The court: steps down, a tree, a bench
winding_way = [(5, -3, 11, "west"), (4, -2, 11, "west"), (3, -1, 11, "west"), (2, 0, 11, "west")]
for x, y, z, side in winding_way:
    d.box(x, -4, z, x, y, z, "trim")
    d.set(x, y, z, stairs("trim", side))
    d.dig(x, y + 1, z, x, max(0, y + 1), z) if y < 0 else None
for x, z in court - base:
    r = math.hypot(x - 6, z - 9)
    if d.get(x, -4, z) == "floor":
        d.set(x, -4, z, "sea_lantern" if r == 0 else "light_blue_terracotta" if 1.3 < r < 2.3 else "floor")
for x, z in ((9, 9), (8, 10), (9, 10)):
    if (x, z) in court:
        d.set(x, -4, z, "moss_block")
        d.set(x, -3, z, "azalea" if x == 8 else leaves("flowering_azalea"))
for z in (9, 10):
    if (3, z) in court:
        seat(d, 3, -3, z, "east", "waxed_cut_copper")
# Shrubs along the edge above
for x, z in ((1, 8), (1, 9), (11, 8), (11, 9), (10, 11), (9, 12)):
    if d.get(x, 1, z) is None and d.get(x, 0, z) not in (None, "water"):
        d.set(x, 0, z, "moss_block")
        d.set(x, 1, z, leaves("flowering_azalea" if (x + z) % 2 else "azalea"))

# ---- The pool in the floor, and what lies at the other end of it
d.box(5, -8, 1, 11, -5, 4, "foundation")
d.dig(6, -7, 2, 10, -5, 3)
d.dig(6, -4, 2, 7, -4, 3)
d.set(8, -8, 2, "sea_lantern")
d.set(8, -8, 3, "sea_lantern")
for x, z in deep:
    if x == 8:
        for y in range(-3, 9):
            if y <= 0 or (x, y, z) in rooms:
                d.set(x, y, z, "wall")
air = {(x, y, z) for x, z in deep if x > 8 for y in range(-3, 1)} | {at for at in rooms if at[0] > 8}
for at in air:
    d.set(*at, "air")
seal(d, air, "roof")
d.dig(9, -4, 2, 10, -4, 2)
# A loft with the big bed, a table still laid, and something green
for x, z in deep:
    if x > 8 and z > 3:
        d.set(x, 0, z, "warped_planks")
for y in range(-3, 1):
    d.set(11, y, 3, "ladder[facing=west]")
for z in (4, 5):
    d.bed(10, 1, z, "west", "cyan")
d.set(11, 1, 4, None)
d.set(9, 4, 3, None)
d.set(9, 3, 3, "waxed_copper_chain[axis=y]")
d.set(9, 2, 3, GLOW)
d.set(9, 1, 3, "amethyst_cluster[facing=down]")
d.set(9, -3, 4, "warped_fence")
d.set(9, -2, 4, "light_blue_carpet")
seat(d, 9, -3, 5, "north", "warped")
d.loot(10, -3, 5, "home", "north")
d.set(11, -4, 4, "moss_block")
d.set(11, -3, 4, "flowering_azalea")
d.set(10, -2, 5, "potted_blue_orchid")
d.set(10, -1, 4, "waxed_copper_lantern[hanging=true]")

# ---- The big room: kitchen under the gallery, a table before the eye, stairs along the back
for x, z in deep:
    if x < 4:
        d.set(x, 0, z, "floor")
d.flight(7, -3, 1, "west", 4, material="trim", under="trim")
d.set(4, 4, 1, "roof")
for x, z in deep:
    for y in (-2, -1, 0):
        if d.get(x, y, z) is None:
            d.dig(x, y, z, x, y, z)
for z, block in ((2, "barrel[facing=up]"), (3, "smoker[facing=east]"), (4, "waxed_cut_copper"), (5, "water_cauldron[level=3]")):
    d.set(1, -3, z, block)
d.set(1, -2, 4, "decorated_pot[facing=east]")
shelf(d, 1, -1, 3, "east")
shelf(d, 1, -1, 4, "east")
d.set(2, -1, 6, "sea_lantern")
for z in (4, 5):
    d.set(4, -3, z, slab("waxed_cut_copper", top=True))
    seat(d, 3, -3, z, "east", "warped")
d.set(4, -2, 4, "sea_pickle[pickles=3]")
for x in (4, 5, 8):
    for z in (2, 3):
        if d.get(x, -4, z) == "floor":
            d.set(x, -4, z, "light_blue_concrete")
d.set(5, -3, 2, "waxed_copper_block")
d.set(5, -2, 2, "waxed_lightning_rod[facing=east]")
top = max(y for x, y, z in rooms if (x, z) == (5, 4))
pendant(d, 5, top, 4, chain=2)

# ---- The gallery: a child's bed, and a boat being built for it
d.bed(2, 1, 4, "west", "magenta")
golem(d, 1, 1, 3, "east")
d.set(1, 1, 5, "yellow_wool")
d.set(1, 2, 5, slab("cyan_wool"))
d.set(3, 1, 2, "smithing_table")
flap(d, 3, 2, 2, "north", open=False)
d.set(2, 1, 2, "loom[facing=south]")
d.loot(3, 1, 6, "workshop", "north")
for z in (3, 4, 5):
    d.set(4, 0, z, "waxed_copper_grate")
d.save()
