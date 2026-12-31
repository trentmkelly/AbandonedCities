"""A bowl of black stone held up by two hands. Under its glass lies what they could carry.

  Ground floor   a dark hall with a stair; west the bench where pieces are cleaned, east the store, north the room of the one who keeps it
  Above          the stair comes up in the middle of the grass. A causeway, a walk around, a bridge over it, one seat
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, family, opposite, slab, stairs

S, C = 31, 15
d = Design("the_meadow", "Meadow hall", type="great", size=S, world="end")
CELLS = [(x, z) for x in range(S) for z in range(S)]
WALK = 10                                   # the layer of the walk above; the grass lies one lower
SPRING, TALL, WIDE = 14, 13, 13             # where the dome begins, how high and how wide it is


def far(x, z):
    return math.hypot(x - C, z - C)


def facing_out(x, z):
    dx, dz = x - C, z - C
    if abs(dx) > abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


def disc(r):
    return {(x, z) for x, z in CELLS if far(x, z) <= r + .01}


def fill(cells, y1, y2, block):
    for x, z in cells:
        d.box(x, y1, z, x, y2, z, block)


# ---------------------------------------------------------------------------- The ground
BASE = disc(10.5)
for x, z in CELLS:
    r = far(x, z)
    d.set(x, 0, z, "floor" if r <= 9.6 else "paving_2" if abs(r - 13) < .6 else "paving" if r < 13 or abs(x - C) <= 3 and z > C else "grass")

# ---------------------------------------------------------------------------- The bowl: a foot, a waist, and a rim that reaches out
PROFILE = {1: 10.5, 2: 10.5, 3: 10.5, 4: 10.5, 5: 10.5, 6: 11.2, 7: 12.05, 8: 12.65, 9: 13.35}
for y, r in PROFILE.items():
    inner = disc(9.6)
    fill(disc(r) - inner, y, y, "wall")
    if y > 5:
        for x, z in disc(r) - disc(PROFILE[y - 1]):
            d.set(x, y, z, stairs("trim", opposite(facing_out(x, z)), top=True))
fill(disc(11.6) - disc(10.5), 1, 1, lambda x, y, z: stairs("trim", opposite(facing_out(x, z))))
fill(disc(9.6), 8, 8, "wall")
# Piers around the foot, and narrow dark windows that begin above our eyes
for x, z in disc(10.5) - disc(9.6):
    turn = math.degrees(math.atan2(z - C, x - C)) % 30
    if 9 < turn < 21:
        d.box(x, 3, z, x, 6, z, "tinted_glass")
    elif turn < 5 or turn > 25:
        d.box(x, 1, z, x, 5, z, "trim")

# ---------------------------------------------------------------------------- Rim, walk and glass
fill(disc(13.35), 9, 9, "wall")
OUTER = disc(13.35) - disc(12.4)
fill(OUTER, 10, 10, "trim")
fill(OUTER, 11, 11, "wall")
fill(OUTER, 12, 13, "tinted_glass")
fill(OUTER, 14, 14, "trim")
for x, z in OUTER:                          # posts in the dark glass
    if round(math.degrees(math.atan2(z - C, x - C))) % 30 in (0, 1, 29, 2, 28):
        d.box(x, 11, z, x, 13, z, "wall")
fill(disc(12.4) - disc(10.6), WALK, WALK, "paving")


def dome_top(r, grow=0.):
    """Height of the glass above SPRING, this far from the middle."""
    return TALL * math.sqrt(max(0, 1 - (r / (WIDE + .4)) ** 2))


inside = {(x, y, z) for x, z in CELLS for y in range(SPRING + 1, SPRING + TALL + 1) if y - SPRING <= dome_top(far(x, z)) + .3}
for x, y, z in inside:
    if any(at not in inside for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z))):
        d.set(x, y, z, "trim" if y == 21 else "glass")


# ---------------------------------------------------------------------------- Two hands
def finger(angle, points, thick):
    """A rounded limb in one upright plane. `points` are (reach from the middle, layer), smoothed; `thick` its radius at both ends."""
    way = []
    pts = [points[0], *points, points[-1]]
    for i in range(1, len(pts) - 2):
        a, b, c, e = pts[i - 1:i + 3]
        for s in range(14):
            t = s / 14
            way.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    way.append(points[-1])
    n = len(way)
    a = math.radians(angle)
    for i, (r, y) in enumerate(way):
        t = i / (n - 1)
        size = thick[0] + (thick[1] - thick[0]) * t
        # Knuckles
        size += .38 * max(math.exp(-((t - k) / .03) ** 2) for k in (.34, .6, .82))
        px, pz = C + math.cos(a) * r, C + math.sin(a) * r
        for x in range(math.floor(px - 3), math.ceil(px + 3) + 1):
            for z in range(math.floor(pz - 3), math.ceil(pz + 3) + 1):
                for v in range(math.floor(y - 3), math.ceil(y + 3) + 1):
                    if v >= 1 and 0 <= x < S and 0 <= z < S and math.dist((x, v, z), (px, y, pz)) <= size:
                        keep = far(x, z) <= 9.6 and v < 9 or far(x, z) <= 12.4 and 8 < v < 15 or (x, v, z) in inside and v > SPRING and d.get(x, v, z) is None
                        if not keep and not (abs(x - C) <= 2 and z > 24 and v < 9):
                            d.set(x, v, z, "roof")


for side in (0, 1):
    turn = lambda a: a if side == 0 else 180 - a
    # From the middle of the palm: towards the back are negative angles. South is 90
    for a, tip in ((-54, (9.6, 24.6)), (-27, (5.6, 28.2)), (0, (4.2, 29.4)), (27, (6.2, 28))):
        start = a * .72 + 2
        d_points = [(10.6, 1), (11.6, 5), (13.6, 10), (14, 15), (13.2, 20), ((13.2 + tip[0]) / 2 + 1.1, (20 + tip[1]) / 2 + 1.4), tip]
        finger(turn(a), d_points, (1.3, .8))
    finger(turn(58), [(10.8, 1), (12, 5), (13.9, 9), (14.1, 13), (13.4, 17), (12.2, 20)], (1.45, 1.0))

# The last needle, where the hands do not quite meet
fill(disc(1.5), 27, 28, "trim")
d.box(C, 29, C, C, 33, C, "trim_wall")
d.box(C, 34, C, C, 36, C, "end_rod[facing=up]")

# ---------------------------------------------------------------------------- The gate
d.box(11, 1, 24, 19, 8, 27, "wall")
d.box(10, 1, 27, 20, 1, 28, "trim")
for x in (10, 11, 19, 20):
    d.box(x, 1, 27, x, 9 if x in (11, 19) else 7, 28, "trim")
    d.set(x, 10 if x in (11, 19) else 8, 28, "trim_wall")
    d.set(x, 10 if x in (11, 19) else 8, 27, "trim_wall")
for i in range(5):                          # a steep gable, hollowed out in steps
    for x in (11 + i, 19 - i):
        d.box(x, 8, 27, x, 8 + i, 28, "wall")
        d.box(x, 9 + i, 27, x, 9 + i, 28, stairs("roof", "east" if x < C else "west") if x != C else "roof")
d.box(C, 14, 28, C, 15, 28, "trim_wall")
d.clear(12, 1, 28, 18, 7, 28)
for x in (12, 18):
    d.box(x, 1, 28, x, 6, 28, "purpur_pillar[axis=y]")
    d.set(x, 7, 28, stairs("trim", "west" if x == 12 else "east", top=True))
for x in (13, 17):
    d.set(x, 7, 28, stairs("trim", "west" if x == 13 else "east", top=True))
d.box(C, 9, 28, C, 11, 28, "purple_stained_glass")
d.box(13, 0, 25, 17, 0, 30, "paving_2")

# ---------------------------------------------------------------------------- Rooms below
d.clear(12, 1, 23, 18, 7, 26)               # the hall
d.clear(14, 1, 27, 16, 5, 27)               # its doorway, four high and a dark light above
d.box(14, 5, 27, 16, 6, 27, "tinted_glass")
d.set(14, 4, 27, stairs("trim", "west", top=True))
d.set(16, 4, 27, stairs("trim", "east", top=True))
d.box(12, 0, 23, 18, 0, 27, "polished_blackstone")
d.box(15, 0, 23, 15, 0, 28, "purpur_block")

ROOM = disc(9.6)
for x, z in ROOM:                           # walls between the rooms
    if x in (12, 18) and 13 <= z <= 22 or z == 12 or z == 22 and (x < 12 or x > 18):
        d.box(x, 1, z, x, 7, z, "wall")
# The stair, right through the middle and up into the light
d.box(13, 1, 13, 17, 7, 22, lambda x, y, z: "purpur_block" if x in (13, 17) and y < 8 else None)
d.box(12, 1, 12, 18, 8, 12, "wall")
d.clear(13, 1, 21, 17, 7, 22)
for i in range(10):
    z = 22 - i
    for x in (14, 15, 16):
        d.clear(x, 1, z, x, 14, z)
        d.set(x, 1 + i, z, stairs("trim", "north"))
        if i:
            d.set(x, i, z, "wall")
        if i > 8:
            d.set(x, i - 1, z, "wall")
for z in range(13, 21):
    for x in (13, 17):
        d.box(x, 1, z, x, 8, z, "purpur_block" if z % 3 else "purpur_pillar[axis=y]")
for z in (21, 22):
    for x in (13, 17):
        d.box(x, 1, z, x, 7, z, "purpur_pillar[axis=y]" if z == 22 else "purpur_block")
        d.set(x, 8, z, "wall")
    d.box(12, 1, z, 12, 7, z, "wall")
    d.box(18, 1, z, 18, 7, z, "wall")
for z, y in ((20, 6), (16, 8)):
    d.set(13, y, z, "lamp")
    d.set(17, y, z, "lamp")
# Behind the steps, for whoever looks behind the cloth
for z, top in ((13, 7), (14, 7), (15, 6), (16, 5), (17, 4), (18, 3)):
    d.clear(14, 1, z, 16, top, z)
    d.box(14, 0, z, 16, 0, z, "obsidian")


# ---------------------------------------------------------------------------- Furniture for long legs
def seat(x, y, z, facing, cloth="purple_carpet", back=2):
    """Two blocks up, with a slender back."""
    dx, dz = SIDES[facing]
    d.set(x, y, z, "trim_wall")
    d.set(x, y + 1, z, stairs("trim", opposite(facing)))
    return x - dx, z - dz


def table(cells, y=1):
    cells = list(cells)
    for i, (x, z) in enumerate(cells):
        if i in (0, len(cells) - 1):
            d.box(x, y, z, x, y + 1, z, "trim_wall")
        d.set(x, y + 2, z, "trim" if i in (0, len(cells) - 1) else slab("trim", top=True))


def doorway(cells, low=1, tall=4):
    for x, z in cells:
        d.clear(x, low, z, x, low + tall - 1, z)
        d.set(x, 0, z, "purpur_block")


d.clear(10, 1, 23, 11, 7, 23)
d.clear(19, 1, 23, 20, 7, 23)
doorway([(10, 22), (11, 22)])
doorway([(19, 22), (20, 22)])
doorway([(8, 12), (9, 12)])
doorway([(21, 12), (22, 12)])
for x, z in ROOM:
    if d.get(x, 7, z) is None and z != 12:
        if x < 12 and 12 < z < 22:
            d.set(x, 0, z, "end_stone_bricks" if (x + z) % 2 else "smooth_quartz")
        elif x > 18 and 12 < z < 22:
            d.set(x, 0, z, "polished_blackstone_bricks" if z % 3 else "purpur_block")
        elif z < 12:
            d.set(x, 0, z, "polished_blackstone" if far(x, z) > 7.7 else "purple_terracotta")
for x, z in ((8, 15), (8, 19), (21, 15), (21, 19), (11, 8), (19, 8), (15, 24)):
    d.set(x, 8, z, "lamp")
for x, z in ((13, 25), (17, 25)):
    d.set(x, 8, z, "lamp")

# The hall: a hook for guests, two shelves out of reach
for x, side in ((12, "east"), (18, "west")):
    d.set(x, 3, 25, "trim")
    d.set(x, 4, 25, f"carved_pumpkin[facing={side}]" if x == 12 else "potted_red_mushroom")
    d.set(x, 1, 26, "purple_shulker_box[facing=up]" if x == 18 else "black_shulker_box[facing=up]")

# West: a clean bright room. What came in is brushed, sorted and given a colour
d.box(12, 1, 13, 12, 7, 21, "smooth_quartz")
for x in range(6, 13):
    for z in (12, 22):
        d.box(x, 1, z, x, 7, z, lambda x, y, z: "smooth_quartz" if d.get(x, y, z) and far(x, z) < 9.6 else None)
table([(8, z) for z in range(15, 20)])
for z, piece, tag in ((15, "grass_block", "lime"), (17, "podzol", "brown"), (19, "red_sand", "orange")):
    d.set(8, 4, z, piece)
    if z < 19:
        d.set(8, 4, z + 1, tag + "_carpet")
seat(9, 1, 16, "west")
seat(9, 1, 18, "west")
d.set(6, 1, 14, "composter")       # sieves, one finer than the other
d.set(6, 2, 14, "iron_bars")
d.set(6, 1, 15, "composter[level=3]")
d.set(6, 1, 16, "hopper[facing=down]")
d.set(6, 1, 18, "grindstone[face=floor,facing=east]")
d.set(6, 1, 19, "barrel[facing=up]")
d.set(6, 2, 19, "potted_dandelion")
d.set(7, 1, 20, "gravel")
d.set(8, 1, 21, "white_shulker_box[facing=up]")
d.set(8, 2, 21, "lime_shulker_box[facing=up]")
d.loot(9, 1, 21, "workshop", "north")
d.set(11, 1, 13, "brown_shulker_box[facing=up]")
d.set(11, 2, 13, "orange_shulker_box[facing=up]")
d.set(11, 3, 13, "yellow_shulker_box[facing=up]")

# East: the store. More boards than blocks
PIECES = ["dirt", "grass_block", "sand", "gravel", "clay", "moss_block", "coarse_dirt", "melon", "podzol", "red_sand", "pumpkin", "mycelium", "dirt"]
n = 0
for x, z in [(19, z) for z in range(13, 21)] + sorted((a, b) for a, b in ROOM if a > 21 and 12 < b < 22 and (a + 1, b) not in ROOM):
    if z == 13 and x == 19:
        d.box(x, 1, z, x, 6, z, "ladder[facing=east]")
        continue
    for y in (2, 4, 6):
        d.set(x, y, z, slab("wood", top=True))
        n += 1
        if (n * 7) % 11 < 5:
            d.set(x, y + 1, z, PIECES[n % len(PIECES)])
    if z % 3 == 0:
        d.set(x, 1, z, "purpur_pillar[axis=y]")
    elif n % 2:
        d.set(x, 1, z, ("black", "purple", "magenta", "gray", "white")[n % 5] + "_shulker_box[facing=up]")
d.clear(19, 7, 14, 19, 7, 14)
d.loot(19, 5, 14, "cargo", "east")
d.clear(19, 6, 14, 19, 6, 14)
d.life(23, 1, 14, "shulker")

# North: the one who keeps it sleeps under the roots
for x, z in ((9, 8), (9, 9), (10, 9), (10, 10), (8, 9), (11, 10), (9, 10), (10, 8), (8, 10)):
    d.set(x, 8, z, "rooted_dirt" if (x + z) % 3 else "dirt")
    if (x * 5 + z * 3) % 4:
        d.set(x, 7, z, "hanging_roots")
for x in range(8, 12):                      # a narrow bed, four long
    d.set(x, 1, 10, slab("trim", top=True) if x > 8 else "purpur_block")
    d.set(x, 2, 10, "magenta_carpet" if x > 9 else "white_carpet")
d.set(8, 2, 10, "white_wool")
d.box(12, 1, 10, 12, 3, 10, "trim_wall")
for x in range(14, 17):                     # three cloths. One of them hangs before nothing
    d.set(x, 3, 11, "black_wall_banner[facing=north]" if x == 15 else "purple_wall_banner[facing=north]")
d.clear(15, 1, 12, 15, 2, 12)
d.set(15, 0, 12, "obsidian")
table([(x, 7) for x in (17, 18, 19)])
d.set(17, 4, 7, "potted_poppy")
d.set(19, 4, 7, "white_candle[candles=2,lit=false]")
seat(18, 1, 8, "north")
d.box(20, 1, 11, 20, 4, 11, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
d.set(18, 1, 11, "purpur_block")
d.set(18, 2, 11, "purpur_block")
d.set(18, 3, 11, "carved_pumpkin[facing=north]")
# A mirror, and the cloth in front of it
d.box(14, 2, 5, 16, 4, 5, lambda x, y, z: "light_blue_stained_glass" if x == 15 else "trim")
d.set(15, 5, 5, "trim")
d.loot(12, 1, 6, "home", "south")
d.set(11, 1, 6, "black_shulker_box[facing=up]")
# Behind the cloth
d.box(14, 1, 13, 14, 1, 13, "air")
d.box(15, 1, 17, 15, 1, 17, "polished_blackstone")
d.set(15, 2, 17, "dirt")
d.set(15, 3, 17, "poppy")
d.set(14, 1, 17, "trim_wall")
d.set(16, 1, 17, "trim_wall")
d.loot(14, 1, 15, "vault", "east")
d.set(13, 4, 15, "lamp")

# ---------------------------------------------------------------------------- What they remember
CORE = {(x, z) for x, z in disc(10.6) if not (13 <= x <= 17 and z <= 19)}
GRASS = "grass_block"
ground, plant, hill = {}, {}, {}
for x, z in CORE:
    ground[x, z] = GRASS


def patch(cx, cz, r, block, chance=1., only=None):
    for x, z in CORE:
        wobble = .45 * math.sin(x * 2.1 + z * 1.3)
        if math.hypot(x - cx, z - cz) <= r + wobble and d.random.random() < chance and (only is None or ground[x, z] in only):
            ground[x, z] = block(x, z) if callable(block) else block
            plant.pop((x, z), None)


# A hill in the west and a lower one in the east
for x, z in CORE:
    h = max(2.6 - math.hypot(x - 9.5, z - 20.5) * .62, 0)
    if far(x, z) < 9.4 and not (12 <= x <= 18 and z < 21):
        hill[x, z] = int(h)
# A loose sowing, thicker where nobody passes
for (x, z) in sorted(CORE):
    p = d.random.random()
    if p < .5:
        plant[x, z] = "short_grass" if p < .33 else "fern" if p < .37 else ("dandelion", "poppy", "oxeye_daisy", "azure_bluet", "cornflower")[int(p * 1000) % 5]

# Melons and pumpkins, in the shade of the bridge where nothing would ripen
patch(7.5, 9.5, 2.6, "coarse_dirt", .55)
# And mushrooms, under no tree at all
patch(22.5, 9.8, 2.7, "podzol")
patch(20.3, 10.8, 1.6, "mycelium")
LITTER = "leaf_litter[facing=north,segment_amount=3]"
for x, z, b in ((22, 9, "red_mushroom"), (24, 10, "brown_mushroom"), (20, 11, "red_mushroom"), (21, 10, "brown_mushroom"), (23, 11, LITTER), (19, 11, "red_mushroom"), (23, 9, LITTER), (22, 11, "brown_mushroom")):
    if (x, z) in CORE:
        plant[x, z] = b
# The pond
patch(8.6, 14.5, 3.6, "sand")
for x, z in ((11, 16), (11, 17), (10, 17), (6, 17), (7, 18)):
    ground[x, z] = "clay"
for x, z in ((11, 12), (12, 13), (12, 14), (10, 12)):
    ground[x, z] = "gravel"
POND = [(x, z) for x, z in CORE if math.hypot((x - 8.6), (z - 14.5)) <= 2.6]
for x, z in POND:
    ground[x, z] = "blue_ice" if math.hypot(x - 8.6, z - 14.5) < 1.3 else "blue_stained_glass"
# Sand and red sand, right beside it all
patch(22, 13.6, 2.9, lambda x, z: "red_sand" if x - z > 9 else "sand")
# The ring of flowers, by colour
RING = [("poppy", 0), ("orange_tulip", 1), ("dandelion", 2), ("lily_of_the_valley", 3), ("azure_bluet", 4), ("oxeye_daisy", 5), ("cornflower", 6), ("allium", 7), ("pink_tulip", 8), ("red_tulip", 9)]
RX, RZ = 9.5, 20.5
ring = sorted(((x, z) for x, z in CORE if 1.9 < math.hypot(x - RX, z - RZ) <= 2.95), key=lambda at: math.atan2(at[1] - RZ, at[0] - RX))
for x, z in CORE:
    if math.hypot(x - RX, z - RZ) <= 3.4:
        ground[x, z] = GRASS if math.hypot(x - RX, z - RZ) > 1.9 else "moss_block"
        plant.pop((x, z), None)
for i, at in enumerate(ring):
    plant[at] = RING[i * len(RING) // len(ring)][0]
# The perfect square
for i in range(5):
    for j in range(5):
        at = (19 + i, 16 + j)
        ground[at] = GRASS if i % 2 == j % 2 else "dirt"
        plant.pop(at, None)
        hill[at] = 0
        if i % 2 == 0 and j % 2 == 0:
            plant[at] = "dandelion"
# The path from nowhere to the tree
for x, z in ((21, 22), (20, 22), (19, 22), (19, 23), (18, 23), (17, 23), (17, 22), (16, 22)):
    if (x, z) in CORE:
        ground[x, z] = "dirt_path"
        plant.pop((x, z), None)
        hill[x, z] = 0
# What is not done yet: a lattice with one more block in every place, some day
STRIP = [(x, z) for x, z in CORE if x in (18, 19) and 7 <= z <= 14 or (x, z) == (20, 7)]

for (x, z), block in ground.items():
    h = hill.get((x, z), 0)
    if (x, z) in STRIP:
        continue
    if block in ("sand", "red_sand", "gravel", "blue_ice", "blue_stained_glass", "clay"):
        h = 0
    d.box(x, 9, z, x, 9 + h, z, "dirt")
    d.set(x, 9 + h, z, block)
    if (x, z) in plant and block in (GRASS, "podzol", "mycelium", "moss_block", "coarse_dirt", "dirt"):
        d.set(x, 10 + h, z, plant[x, z])
for x, z in POND:                           # it shines a little from below
    d.set(x, 8, z, "lamp" if (x + z) % 3 == 0 else "blue_concrete")
for x, z in ((8, 16), (10, 14)):
    d.set(x, 10, z, "green_carpet")
for x, z, t in ((21, 13, 3), (23, 14, 2), (20, 15, 1), (22, 12, 1)):
    d.box(x, 10, z, x, 9 + t, z, "cactus")
for x, z in ((23, 12), (22, 15), (19, 13)):
    if d.get(x, 9, z) in ("sand", "red_sand"):
        d.set(x, 10, z, "dead_bush")
for i, (x, z) in enumerate(((7, 8), (7, 10), (8, 9), (9, 8), (9, 10), (6, 11))):
    top = 9 + hill.get((x, z), 0)
    d.set(x, top + 1, z, "melon" if i % 2 else "pumpkin")

# The strip: a bed of stone, one block deep. The first places are taken, and a cloth lies in the one that is next
FILLED = {(18, 14): "dirt", (19, 14): GRASS, (18, 13): GRASS, (19, 13): "coarse_dirt", (18, 12): "dirt", (19, 12): GRASS}
for x, z in STRIP:
    d.set(x, 8, z, "purpur_block" if (x + z) % 2 else "polished_blackstone")
    d.clear(x, 9, z, x, 9, z)
    if (x, z) in FILLED:
        d.set(x, 9, z, FILLED[x, z])
d.set(18, 10, 13, "short_grass")
d.set(19, 10, 12, "dandelion")
d.set(18, 9, 11, "magenta_carpet")
for x in (18, 20):
    d.box(x, 9, 7, x, 10, 7, "trim_wall")
for x, thing in ((18, "dirt"), (19, "lime_carpet"), (20, "white_candle[candles=1,lit=false]")):
    d.set(x, 11, 7, slab("trim"))
    d.set(x, 12, 7, thing)

# A tree, from what was at hand
tx, tz = 15, 23
d.box(tx, 9, tz, tx, 9, tz, "podzol")
for up, block in enumerate(("brown_terracotta", "brown_wool", "barrel[facing=up]", "brown_concrete", "brown_terracotta")):
    d.set(tx, 10 + up, tz, block)
LEAF = ["green_wool", "lime_wool", "green_stained_glass", "green_concrete", "green_wool", "lime_terracotta", "green_glazed_terracotta", "lime_stained_glass"]
for x in range(tx - 3, tx + 4):
    for y in range(13, 19):
        for z in range(tz - 3, tz + 3):
            if math.sqrt((x - tx) ** 2 + ((y - 15.4) * 1.15) ** 2 + (z - tz) ** 2) <= 2.55 and far(x, z) < 10.4 and d.get(x, y, z) is None:
                d.set(x, y, z, LEAF[(x * 3 + y * 5 + z * 7) % len(LEAF)])
d.set(tx - 2, 13, tz, "melon")
d.set(tx + 1, 13, tz - 1, "pumpkin")
d.set(tx - 1, 10, tz, "birch_stairs[facing=east]")      # small enough for somebody from long ago
# An animal. The legs are too long
for x in (9, 11):
    d.box(x, 9, 7, x, 9, 7, GRASS)
    d.box(x, 10, 7, x, 11, 7, "birch_fence")
d.box(9, 12, 7, 11, 12, 7, "white_wool")
d.box(9, 13, 7, 10, 13, 7, "white_carpet")
d.set(12, 13, 7, "black_terracotta")
d.set(11, 13, 7, "white_wool")

# ---------------------------------------------------------------------------- The walks
def rail(x, z):
    """Posts, and a chain between them along the straight stretches."""
    if abs(x - C) <= 4 or abs(z - C) <= 4:
        along, axis = (x, "x") if abs(z - C) > abs(x - C) else (z, "z")
        if (along - C) % 4:
            return f"iron_chain[axis={axis}]"
    return "trim_wall"


EDGE = [(x, z) for x, z in disc(10.6) if any((x + a, z + b) not in disc(10.6) for a, b in SIDES.values())]
for x, z in EDGE:
    if not 14 <= x <= 16 or z > 20:
        d.box(x, 9, z, x, 10, z, "trim")
        d.set(x, 11, z, rail(x, z))
for z in range(3, 13):                      # the causeway from the head of the stair to the north
    for x in range(13, 18):
        if (x, z) in disc(10.6) or z > 6:
            d.box(x, 9, z, x, 10, z, "paving" if 14 <= x <= 16 else "trim")
            if x in (13, 17):
                d.set(x, 11, z, "iron_chain[axis=z]" if z in (4, 5, 9, 10, 11) else "trim_wall")
for z in range(13, 20):                     # the grass comes right up to the stair, so that the eye rises between its blades
    for x in (13, 17):
        d.set(x, 9, z, GRASS)
        if z in (16, 19):
            d.box(x, 10, z, x, 11, z, "trim_wall")
        else:
            d.set(x, 10, z, ("short_grass", "poppy", "short_grass", "fern", "dandelion", "short_grass")[(z + x) % 6])
            d.set(x, 11, z, "iron_chain[axis=z]")
d.box(13, 8, 20, 17, 9, 20, "trim")
d.box(13, 10, 20, 17, 10, 20, slab("trim"))
# Where the work goes on, the rail is open
d.clear(17, 11, 10, 17, 11, 11)

# The bridge over it, from rim to rim
for x in range(5, 26):
    i = min(x - 5, 25 - x)
    h = min(i, 4) * 2 + max(0, min(i - 4, 4))
    for z in (8, 9, 10, 11):
        y, half = WALK + h // 2, h % 2
        if i == 0:
            if z in (9, 10):
                d.set(x, WALK, z, "paving")
                d.clear(x, 11, z, x, 14, z)
            continue
        if z in (9, 10):
            d.clear(x, y + 1, z, x, min(y + 4, 19), z)
            if i <= 4:
                d.set(x, y, z, stairs("trim", "east" if x < C else "west"))
            else:
                d.set(x, y + half, z, slab("trim") if half else "paving")
            if y - 1 > WALK - 1 and (d.get(x, y - 1, z) is None or i > 3):
                d.set(x, y - 1, z, "trim" if i <= 5 and i > 1 else stairs("trim", "west" if x < C else "east", top=True) if i == 6 else "trim") if i < 7 else None
            if half:
                d.set(x, y, z, "trim")
        elif i > 1:
            d.set(x, y + half, z, "trim")
            d.set(x, y + half + 1, z, slab("trim") if i % 3 else "trim_wall")
            if i <= 6:
                d.set(x, y - 1, z, "trim") if y - 1 > 10 else None

# ---------------------------------------------------------------------------- The sun, square, as it was
for x in range(12, 19):
    for z in range(12, 19):
        rim = max(abs(x - 15), abs(z - 15))
        if rim <= 2:
            d.set(x, 23, z, "lamp")
            d.set(x, 22, z, "yellow_stained_glass" if rim else "white_stained_glass")
for x, z in ((13, 13), (17, 13), (13, 17), (17, 17)):
    d.box(x, 24, z, x, 26, z, "iron_chain[axis=y]")
    for y in range(24, 28):
        if d.get(x, y, z) == "glass":
            d.set(x, y, z, "trim")
# Clouds, flat ones
for x1, z1, x2, z2, y in ((8, 17, 11, 19, 20), (10, 16, 11, 16, 20), (20, 11, 22, 13, 20), (19, 12, 19, 12, 20)):
    d.box(x1, y, z1, x2, y, z2, lambda x, y, z: "white_wool" if (x + z) % 3 else "white_stained_glass")
for x, z in ((10, 17), (21, 12)):
    for y in range(21, 28):
        if d.get(x, y, z) is not None:
            break
        d.set(x, y, z, "iron_chain[axis=y]")

# ---------------------------------------------------------------------------- One seat
def alcove():
    for y, half, z1 in ((6, 0, 2), (7, 1, 1), (8, 2, 1), (9, 3, 0), (10, 3, 0)):
        for x in range(C - half, C + half + 1):
            for z in range(z1, 4):
                if d.get(x, y, z) is None or y > 8:
                    d.set(x, y, z, "trim" if y in (9,) else "wall")
    d.box(12, 11, 0, 18, 17, 3, "wall")
    d.clear(13, 11, 1, 17, 17, 3)
    d.clear(14, 11, 2, 16, 15, 3)
    for i in range(4):
        for x in (12 + i, 18 - i):
            d.box(x, 18 + i, 0, x, 18 + i, 3, stairs("roof", "east" if x < C else "west") if x != C else "roof")
            if i:
                d.box(x, 18 + i - 1, 0, x, 18 + i - 1, 3, "wall")
    d.box(C, 22, 0, C, 23, 0, "trim_wall")
    for x in (12, 18):
        d.box(x, 9, 0, x, 18, 0, "trim")
        d.set(x, 19, 0, "trim_wall")
    d.box(13, 10, 1, 17, 10, 3, "purpur_block")
    d.box(13, 11, 1, 17, 11, 1, "purpur_block")
    for x in (13, 17):                      # curtains
        d.box(x, 11, 3, x, 16, 3, "purple_wool")
        d.box(x, 11, 2, x, 17, 2, "black_wool")
    d.box(13, 17, 3, 17, 17, 3, "purple_wool")
    d.set(15, 18, 2, "lamp")
    d.set(15, 11, 1, "trim")
    d.set(15, 12, 1, stairs("trim", "north"))
    d.box(15, 13, 0, 15, 15, 0, "purpur_pillar[axis=y]")
    d.set(15, 12, 1, stairs("trim", "north"))
    d.set(14, 11, 1, slab("purpur"))
    d.set(16, 11, 1, "purpur_block")
    d.set(16, 12, 1, "potted_dandelion")


alcove()
d.loot(14, 11, 1, "hall", "south")

# ---------------------------------------------------------------------------- On the wall of the clean room: all of it from above, with a hole in it
COLOURS = [("sand", "yellow_terracotta"), ("red_sand", "orange_terracotta"), ("blue", "blue_concrete"), ("grass_block", "green_concrete"), ("moss", "green_wool"), ("dirt_path", "brown_wool"),
           ("dirt", "brown_terracotta"), ("podzol", "brown_concrete"), ("mycelium", "purple_terracotta"), ("gravel", "gray_wool"), ("clay", "light_gray_concrete"), ("pumpkin", "orange_concrete"), ("melon", "lime_concrete")]
for i in range(7):
    for j in range(7):
        x, z = 6 + 3 * i, 6 + 3 * j
        top = next((d.get(x, y, z) for y in range(12, 8, -1) if d.get(x, y, z) and (d.get(x, y, z).startswith(("melon", "pumpkin")) or y == 9)), None) or ""
        tile = next((to for name, to in COLOURS if top.startswith(name)), "black_concrete")
        d.set(12, 7 - j, 14 + i, "tinted_glass" if (i, j) == (4, 0) else tile)

for (x, y, z), block in list(d.blocks.items()):         # cactus needs room
    if block == "cactus":
        assert not any(family((d.get(x + a, y, z + b) or "air").split("[")[0]) in ("full", "wall", "stairs") or d.get(x + a, y, z + b) == "cactus" for a, b in SIDES.values()), (x, y, z)
        assert d.get(x, y - 1, z) in ("sand", "red_sand", "cactus"), (x, y, z)

# ---------------------------------------------------------------------------- The forecourt
for x, z in ((3, 27), (27, 27), (3, 3), (27, 3)):
    if d.get(x, 1, z) is None:
        d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "trim")
        d.set(x, 1, z, "end_stone")
        d.set(x, 2, z, "chorus_plant[down=true,up=true]")
        d.set(x, 3, z, "chorus_plant[down=true,up=true]")
        d.set(x, 4, z, "chorus_flower[age=5]")
d.save()
