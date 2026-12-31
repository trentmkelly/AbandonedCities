import math

from homely import *
from kit import Design

# Four wings around a court with a fountain, climbing from one storey to two, and at the corner a tower with a pointed dome, for
# looking at the stars. Its stair winds up outside. The walls are painted, as all of them were.
S = 15
d = Design("home_court", "Court house", type="home", size=S, world="deep")
M = 7


def outer(x, z):
    """The house without its tower, its corners rounded."""
    if not (1 <= x <= 13 and 1 <= z <= 13):
        return False
    for cx, cz, r, sx, sz in ((10, 4, 3.4, 1, -1), (3, 3, 2.4, -1, -1), (10, 10, 3.4, 1, 1)):
        if (x - cx) * sx > 0 and (z - cz) * sz > 0 and math.hypot(x - cx, z - cz) > r:
            return False
    return True


TX, TZ = 3, 11
tower = {(x, z) for x in range(S) for z in range(S) if math.hypot(x - TX, z - TZ) <= 2.3}
in_tower = {(x, z) for x, z in tower if max(abs(x - TX), abs(z - TZ)) <= 1}
plan = {(x, z) for x in range(S) for z in range(S) if outer(x, z)}
low = plan - {(x, z) for x in range(5, 10) for z in range(5, 10)} - tower
high = {(x, z) for x, z in plan if x >= 9 or z <= 5 and x >= 4}
near = lambda x, z: [(x + a, z + b) for a, b in SIDES.values()]
edge = lambda cells: {at for at in cells if any(b not in cells for b in near(*at))}

ground(d, lambda x, z, r: "grass" if r > 9 else "cobbles" if (x, z) not in plan and (x + z) % 5 == 0 else "paving")

# ---- Walls: solid towards the street, open towards the court
street = {at for at in low if any(b not in plan | tower for b in near(*at))}
for x, z in low:
    d.set(x, 0, z, "floor")
    d.set(x, 5, z, "floor")
    if (x, z) in street:
        d.box(x, 1, z, x, 5, z, "wall")
for x, z in ((4, 4), (10, 4), (10, 10)):
    d.box(x, 1, z, x, 4, z, "wall")
for x, z in high:
    d.set(x, 5, z, "floor")
    d.set(x, 10, z, "roof")
walls = edge(high)
for x, z in walls:
    court_side = (x, z) not in street and not (x == 4)
    for y in range(5, 10):
        d.set(x, y, z, "white_stained_glass" if court_side and 6 <= y <= 8 and (x, z) != (9, 5) else "wall")
# A roof like the back of a wave
for x, z in high:
    far = min(math.dist((x, z), at) for at in walls)
    if (x, z) in walls:
        out = [side for side, (a, b) in SIDES.items() if (x + a, z + b) not in high]
        d.set(x, 10, z, stairs("roof", opposite(out[0])))
    elif far > 1.9:
        d.set(x, 11, z, slab("roof"))

# ---- The tower
for x, z in tower:
    inside = (x, z) in in_tower
    for y in range(0, 17):
        if not inside:
            d.set(x, y, z, "white_stained_glass" if y in (14, 15) else "wall")
        elif y in (0, 5, 12):
            d.set(x, y, z, "floor")
for x, z in in_tower:
    d.set(x, 16, z, None)
# The dome, drawn up into a point: clouded glass on a wide ring of metal, held by four ribs
RADII = {16: 3.2, 17: 3.2, 18: 2.9, 19: 2.3, 20: 1.5, 21: .5}
for y, r in RADII.items():
    disc = {(x, z) for x in range(S) for z in range(S) if math.dist((x, z), (TX, TZ)) <= r and not (y == 18 and abs(x - TX) == abs(z - TZ) == 2)}
    above = {(x, z) for x, z in disc if math.dist((x, z), (TX, TZ)) <= RADII.get(y + 1, 0)}
    for x, z in disc:
        if (x, z) in in_tower if y == 16 else y < 20 and (x, z) in above and all(b in disc for b in near(x, z)):
            continue
        d.set(x, y, z, "roof" if y in (16, 21) or x == TX or z == TZ else "white_stained_glass")
d.set(TX, 22, TZ, "waxed_lightning_rod[facing=up]")

QUARTER = [(2, 3), (1, 3), (0, 3), (-1, 3), (-2, 3), (-2, 2), (-3, 2), (-3, 1), (-3, 0), (-3, -1), (-3, -2), (-2, -2),
           (-2, -3), (-1, -3), (0, -3), (1, -3), (2, -3), (2, -2), (3, -2), (3, -1), (3, 0), (3, 1), (3, 2), (2, 2)]
RISE = [1.5, 2, 2.5, 3, 3.5, 3.5, 4, 4.5, 5, 5.5, 6, 6, 6, 6, 6, 6.5, 7, 7, 7.5, 8, 8.5, 9, 9.5, 9.5, 10, 10.5, 11, 11.5, 12, 12, 12.5, 13, 13, 13]
for i, h in enumerate(RISE):
    a, b = QUARTER[i % 24]
    x, z = TX + a, TZ + b
    if h == 6 and (x, z) in low:
        continue
    d.set(x, math.ceil(h) - 1, z, slab("trim", top=h == int(h)))

# ---- The painted walls
PAINT = {"b": "blue_concrete", "c": "cyan_concrete", "l": "light_blue_concrete", "o": "yellow_concrete", "g": "white_stained_glass", "w": "white_concrete"}


def paint(rows, top, put):
    for i, row in enumerate(rows):
        for j, sign in enumerate(row):
            if sign in PAINT:
                x, z = put(j)
                if d.get(x, top - i, z) in ("wall", "white_stained_glass"):
                    d.set(x, top - i, z, PAINT[sign])


# To the north a dolphin leaping over the sun
paint(["bbblbbbb",
       "bbllllbb",
       "bllllllb",
       "bllwwlbl",
       "lllbbbwllb",
       "lblbbbbblb",
       "bbbboobbbb",
       "ccboooobcc",
       "clcccccclc"], 9, lambda j: (11 - j, 1))
# To the east the rings of the city
for z in range(1, 14):
    for y in range(1, 10):
        far = math.hypot(z - 7, y - 5)
        block = "white_stained_glass" if far < 1.5 else "roof" if far < 2.5 else None if far < 3.5 else "blue_concrete" if far < 4.4 else None
        for x in (13, 12, 11):
            if d.get(x, y, z) == "wall" and (x, z) in street:
                if block:
                    d.set(x, y, z, block)
                break
# To the west waves, and between them windows that end in a point
paint(["..ogo..", "c.ogo.c", "ccogocc", "lcclccl"], 4, lambda j: (1, 3 + j))
paint([".o.", "ogo", "ogo", "ogo"], 9, lambda j: (4, 2 + j))
paint([".o.", "ogo", "ogo", "ogo", "...", "bob", "bgb", "bgb", "ccc"], 9, lambda j: (9 + j, 13))

# Around the tower a ribbon that climbs between the turns of the stair
for x, z in tower - in_tower:
    turn = (math.degrees(math.atan2(x - TX, z - TZ)) + 360) % 360 / 360
    for y in range(1, 14):
        up = (y + turn * 9) % 9
        if d.get(x, y, z) == "wall" and 4 <= up < 7:
            d.set(x, y, z, "yellow_concrete" if up >= 6 else "blue_concrete")

# ---- Ways in
d.clear(6, 1, 13, 8, 3, 13)
d.set(7, 4, 13, "white_stained_glass")
for x in (5, 9):
    d.box(x, 1, 13, x, 4, 13, "blue_concrete")
for x, facing in ((6, "west"), (8, "east")):
    d.set(x, 3, 13, stairs("trim", facing, top=True))
d.clear(2, 1, 9, 3, 3, 9)          # the bath
d.clear(2, 6, 9, 3, 8, 9)          # the study, from the terrace
d.clear(1, 13, 10, 1, 15, 11)      # the dome, from the stair
d.clear(4, 6, 3, 4, 8, 3)
d.clear(9, 6, 11, 9, 8, 12)
d.flight(5, 1, 2, "east", 5, material="trim", under=None)

# ---- Terraces, and light in the roofs
for x, z in sorted(low - high):
    if d.get(x, 6, z) is None and any(b not in low | high | tower for b in near(x, z)):
        d.set(x, 6, z, slab("trim"))
for x, z, plant in ((2, 3, "azalea"), (3, 3, None), (2, 4, "flowering_azalea"), (2, 5, None), (8, 10, None), (8, 12, None)):
    d.set(x, 5, z, "moss_block")
    if plant:
        d.set(x, 6, z, plant)
seat(d, 2, 6, 6, "east", "waxed_cut_copper")
for x, z in high:
    if d.get(x, 11, z) and (x + z) % 3 == 0:
        d.clear(x, 11, z, x, 11, z)
        d.set(x, 10, z, "sea_lantern")

# ---- The court and its fountain
for x in range(5, 10):
    for z in range(5, 10):
        r = math.hypot(x - 7, z - 7)
        d.set(x, 0, z, "blue_ice" if r < 1.1 else "paving_2" if r < 1.6 else "light_blue_terracotta" if (x + z) % 2 else "floor")
for side, (a, b) in SIDES.items():
    d.set(7 + a, 1, 7 + b, stairs("trim", opposite(side), top=True))
    d.set(7 + a, 2, 7 + b, slab("trim"))
    d.set(7 + a, 4, 7 + b, "light_blue_stained_glass")
d.set(7, 1, 7, "waxed_chiseled_copper")
d.set(7, 2, 7, GLOW)
d.set(7, 3, 7, "light_blue_stained_glass")
d.set(7, 4, 7, "light_blue_stained_glass")
d.set(7, 5, 7, "amethyst_cluster[facing=up]")

# ---- Downstairs, all of it open to the court. East: the kitchen and a long table under the round window
for z in (6, 7, 8):
    d.set(11, 1, z, "waxed_cut_copper_slab[type=top]")
    seat(d, 10, 1, z, "east", "warped")
    seat(d, 12, 1, z, "west", "warped")
pendant(d, 11, 4, 7)
d.set(11, 2, 6, "decorated_pot")
for x, block in ((9, "waxed_cut_copper"), (10, "water_cauldron[level=3]"), (11, "smoker[facing=north]")):
    d.set(x, 1, 12, block)
d.set(12, 1, 11, "barrel[facing=up]")
shelf(d, 10, 3, 12, "north")
shelf(d, 11, 3, 12, "north")
# North: a corner to sit in, by the crystal
crystal(d, 11, 1, 2)
seat(d, 12, 1, 3, "west")
seat(d, 12, 1, 4, "west")
# West: the loom, and what was woven
d.set(2, 1, 3, "loom[facing=east]")
d.set(2, 1, 4, "cyan_wool")
d.set(2, 2, 4, "orange_wool")
seat(d, 3, 1, 3, "west", "warped")
d.set(2, 1, 7, "warped_shelf[facing=east]")
d.set(2, 1, 8, "white_wool")
pendant(d, 3, 4, 5)
# The foot of the tower: the bath
for x in (2, 3, 4):
    d.set(x, 0, 12, "sea_lantern" if x == 3 else "light_blue_terracotta")
    d.set(x, 1, 11, slab("trim"))
d.set(2, 1, 12, "light_blue_stained_glass")
d.set(4, 1, 12, "waxed_chiseled_copper")
d.set(4, 2, 12, "waxed_lightning_rod[facing=up]")
d.set(3, 4, 11, GLOW)

# ---- Upstairs. South, by the terrace, the big bed; books along the way; in the north-east corner the child
for x in (10, 11):
    d.bed(x, 6, 11, "south", "cyan")
crystal(d, 12, 6, 10)
d.loot(10, 6, 9, "home", "east")
books(d, 10, 6, 6, "east")
books(d, 10, 7, 6, "east", (0, 2, 5))
books(d, 10, 6, 7, "east", (1, 2, 3))
d.set(10, 7, 7, "decorated_pot")
seat(d, 12, 6, 7, "west", "warped")
d.bed(12, 6, 4, "north", "magenta")
golem(d, 11, 6, 2, "south")
d.set(6, 6, 4, "warped_shelf[facing=north]")
seat(d, 5, 6, 2, "south")
pendant(d, 11, 9, 5)

# ---- The study in the tower: a ship for the air, half built
d.set(3, 6, 11, "smithing_table")
d.set(3, 7, 11, "waxed_cut_copper_slab")
d.set(3, 7, 12, "waxed_copper_trapdoor[facing=south,half=bottom,open=false]")
d.set(3, 6, 12, "crafter[orientation=north_up]")
d.set(4, 6, 12, "barrel[facing=up]")
d.set(2, 6, 12, "cartography_table")
d.set(3, 11, 11, GLOW)
# ---- Under the dome: the glass that looks at the stars, and what they wrote down
d.set(3, 13, 11, "waxed_chiseled_copper")
d.set(3, 14, 11, "waxed_lightning_rod[facing=up]")
d.set(3, 15, 11, "waxed_lightning_rod[facing=east]")
d.set(4, 15, 11, "waxed_lightning_rod[facing=east]")
d.loot(4, 13, 12, "records", "north")
d.set(4, 13, 10, "lectern[facing=west]")
d.set(3, 19, 11, "sea_lantern")
d.set(3, 18, 11, "amethyst_cluster[facing=down]")
d.save()
