"""The house of somebody who was important once, and has spent a long life not talking about it.

  From the street  a plain wall with a small round gate, and a stone that can be rolled across it from the inside
  Garden           everything that a person can plant in fifty years
  Kitchen          round, two storeys high under a copper dome, with a table for more people than ever lived here
  East             the pantry, and on its roof a bath and a pergola
  West             a sitting room below, a bedroom with a narrow bed above
  Behind           a panel in the sitting room is loose. Another one, behind the jars in the pantry, is the other way out
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

S = 21
d = Design("robe_house", "Quiet house", type="great", size=S, world="hidden")
R = d.random
LAMP = "waxed_copper_bulb[lit=true]"
X, Z = 10, 8                                                       # The middle of the kitchen


def disc(r, inner=-1, x=X, z=Z):
    return [(a, b) for b in range(S) for a in range(S) if inner < math.hypot(a - x, b - z) <= r]


def edge(where):
    where = set(where)
    return [p for p in where if any((p[0] + a, p[1] + b) not in where for a, b in SIDES.values())]


def out(x, z, cx=X, cz=Z):
    dx, dz = x - cx, z - cz
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")


def put(*things):
    for x, y, z, block in things:
        if d.get(x, y, z) is not None:
            print(f"  taken: {x},{y},{z} has {d.get(x, y, z)}, no room for {block}")
        else:
            d.set(x, y, z, block)


def panel(x, y, z, facing):
    """Wood panelling that stands against the side it does not face."""
    d.set(x, y, z, f"wood_trapdoor[facing={facing},half=bottom,open=true]")


# ---------------------------------------------------------------- the ground

d.box(0, 0, 0, 20, 0, 20, "grass")
d.box(0, 0, 0, 20, 0, 12, "foundation")

# ---------------------------------------------------------------- the two wings and what lies behind


def wing(x1, x2, z1, z2, y1, y2):
    """Thick walls with rounded corners towards the garden."""
    corner = x1 if x1 == 0 else x2
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x in (x1, x2) or z in (z1, z2):
                    if not (x == corner and z == z2):
                        d.set(x, y, z, "wall")
    d.box(corner + (1 if corner == 0 else -1), y1, z2 - 1, corner + (1 if corner == 0 else -1), y2, z2 - 1, "wall")


wing(0, 5, 0, 12, 1, 9), wing(15, 20, 0, 12, 1, 5)
d.box(5, 1, 0, 15, 4, 0, "wall")
for x, z in ((x, z) for x in range(21) for z in range(13)):
    if (x, z) not in ((0, 12), (20, 12)) and d.get(x, 1, z) is None and math.hypot(x - X, z - Z) > 5.2 and not (4 < x < 16 and z > 8):
        d.set(x, 0, z, "floor")
        d.set(x, 5, z, "floor" if x < 5 else "wall")
        if x < 5:
            d.set(x, 10, z, "wall")
d.box(5, 5, 0, 15, 5, 2, "wall")

# ---------------------------------------------------------------- the kitchen: a drum with a dome

for x, z in disc(5.1):
    ring = (x, z) in set(edge(disc(5.1)))
    d.set(x, 0, z, "paving_2" if ring else "packed_mud")
    for y in range(1, 11):
        d.blocks.pop((x, y, z), None)
        if ring:
            d.set(x, y, z, "wall")
for x, z in edge(disc(6.1)):                                       # A cornice under the dome
    if z > 2 or True:
        d.set(x, 10, z, stairs("trim", opposite(out(x, z)), top=True))
for y, r in ((11, 5.3), (12, 4.6), (13, 3.5), (14, 1.6)):
    inner = {11: 4.6, 12: 3.5, 13: 1.6, 14: -1}[y]
    for x, z in disc(r, inner):
        d.set(x, y, z, "roof")
    for x, z in edge(disc(r)):
        if y < 14:
            d.set(x, y, z, stairs("roof", opposite(out(x, z))) if math.hypot(x - X, z - Z) > r - .9 and y != 11 else "roof")
hole = set(disc(2.1))
for x, z in disc(4.6):                                             # The gallery
    if d.get(x, 5, z) is None and (x, z) not in hole:
        d.set(x, 5, z, "floor")
        if any((x + a, z + b) in hole for a, b in SIDES.values()):
            d.set(x, 6, z, "wood_fence")
for k in range(8):                                                 # Heavy columns with capitals like leaves, on the garden side
    turn = (k + .5) / 8 * 2 * math.pi
    x, z = round(X + 5.6 * math.sin(turn)), round(Z + 5.6 * math.cos(turn))
    if z > 12 or z > 9 and False:
        d.box(x, 1, z, x, 9, z, "accent"), d.set(x, 1, z, "foundation")

d.flight(7, 1, 11, "north", 5)

# ---------------------------------------------------------------- doors and windows


def clear(x1, y1, z1, x2, y2, z2):
    d.clear(x1, y1, z1, x2, y2, z2)


clear(9, 1, 13, 11, 3, 13)
for x, side in ((9, "west"), (11, "east")):
    d.set(x, 3, 13, stairs("trim", side, top=True))
d.box(9, 4, 13, 11, 4, 13, "trim"), d.box(8, 1, 13, 8, 4, 13, "accent"), d.box(12, 1, 13, 12, 4, 13, "accent")
for x in (9, 10, 11):
    for z in (13, 12):
        d.set(x, 0, z, "paving")
clear(5, 1, 6, 6, 3, 6), clear(15, 1, 8, 15, 3, 8), clear(5, 6, 6, 6, 8, 6), clear(15, 6, 8, 15, 8, 8)
for x, y, z, face in ((5, 3, 6, "z"), (6, 3, 6, "z"), (15, 3, 8, "z"), (5, 8, 6, "z"), (6, 8, 6, "z"), (15, 8, 8, "z")):
    d.set(x, y, z, "trim_slab[type=top]")
d.door(5, 1, 6, "west", open=True), d.door(15, 6, 8, "east", open=True)


def porthole(x, y, z, along, glass):
    """A round window, three wide, with a rim that stands out."""
    a, b = (1, 0) if along == "x" else (0, 1)
    for i in (-1, 0, 1):
        for h in (-1, 0, 1):
            d.set(x + a * i, y + h, z + b * i, glass)
    for i, side in ((-1, ("west", "north")), (1, ("east", "south"))):
        for h in (-1, 1):
            d.set(x + a * i, y + h, z + b * i, stairs("trim", side[along == "z"], top=h > 0))


porthole(10, 8, 13, "x", "yellow_stained_glass")
porthole(3, 3, 12, "x", "orange_stained_glass"), porthole(3, 7, 12, "x", "yellow_stained_glass"), porthole(17, 3, 12, "x", "orange_stained_glass")
porthole(0, 7, 9, "z", "yellow_stained_glass"), porthole(0, 2, 9, "z", "orange_stained_glass"), porthole(20, 3, 9, "z", "orange_stained_glass")
for x in (7, 13):
    d.box(x, 2, 12, x, 3, 12, "yellow_stained_glass"), d.box(x, 7, 12, x, 8, 12, "orange_stained_glass")
for x, z in ((8, 13), (12, 13)):
    d.box(x, 5, z, x, 9, z, "accent")

# Copings, and what grows on the roofs
for x in range(0, 5):
    for z in range(0, 13):
        if (x, z) != (0, 12):
            d.set(x, 10, z, "trim" if x in (0,) or z in (0, 12) or (x, z) == (1, 11) else "grass")
for z in range(0, 13):
    d.set(5, 10, z, "trim") if d.get(5, 10, z) is None else None
for x in range(0, 6):
    d.set(x, 10, 13, stairs("trim", "north", top=True)) if 0 < x < 6 and d.get(x, 10, 13) is None else None
for x in range(16, 20):
    for z in range(0, 12):
        d.set(x, 5, z, "paving" if (x + z) % 3 else "paving_2")
for x, z in [(20, z) for z in range(0, 12)] + [(x, 12) for x in range(15, 20)] + [(19, 11)]:
    d.set(x, 6, z, "trim_wall")
for x in range(6, 15):
    for z in range(0, 3):
        d.set(x, 5, z, "grass")
for x in range(15, 20):
    d.set(x, 5, 13, stairs("trim", "north", top=True)) if d.get(x, 5, 13) is None else None

# The flue goes up through the dome, a little out of the middle
d.box(X, 5, 6, X, 17, 6, "waxed_copper_block")
for side, (a, b) in SIDES.items():
    d.set(X + a, 5, 6 + b, stairs("waxed_cut_copper", opposite(side))) if side != "south" or True else None
    d.set(X + a, 16, 6 + b, stairs("roof", opposite(side), top=True)), d.set(X + a, 17, 6 + b, stairs("roof", opposite(side)))
d.set(X, 18, 6, "waxed_lightning_rod[facing=up]")
for a in (-1, 0, 1):
    for b in (-1, 0, 1):
        d.set(X + a, 4, 6 + b, "waxed_cut_copper" if a == b == 0 else stairs("waxed_cut_copper", "north" if b > 0 else "south" if b < 0 else "west" if a > 0 else "east"))
for a, b, y in ((-1, -1, 13), (1, -1, 13), (0, -2, 12), (0, 0, 14)):
    pass

# ---------------------------------------------------------------- the kitchen

d.set(X, 1, 6, "campfire[facing=south,lit=true,signal_fire=false]"), d.set(X, 2, 6, "water_cauldron[level=3]"), d.set(X, 3, 6, "iron_chain[axis=y]")
d.set(9, 1, 6, "smoker[facing=south,lit=true]"), d.set(11, 1, 6, "furnace[facing=south,lit=false]")
d.box(9, 1, 5, 11, 1, 5, "resin_bricks"), d.set(9, 2, 5, "decorated_pot"), d.set(11, 2, 5, "candle[candles=2,lit=true]"), d.set(9, 2, 6, slab("trim")), d.set(11, 2, 6, "cake[bites=0]")
TOP = "bamboo_mosaic_slab[type=top]"
put((9, 1, 9, TOP), (10, 1, 9, TOP), (11, 1, 9, TOP), (9, 1, 10, TOP), (10, 1, 10, TOP), (11, 1, 10, TOP),
    (8, 1, 9, stairs("wood", "west")), (8, 1, 10, stairs("wood", "west")), (12, 1, 9, stairs("wood", "east")), (13, 1, 10, stairs("wood", "south")),
    (9, 1, 11, stairs("wood", "south")), (11, 1, 11, stairs("wood", "south")), (10, 1, 8, stairs("wood", "north")),
    (9, 2, 9, "cake[bites=4]"), (10, 2, 9, "candle[candles=4,lit=true]"), (11, 2, 9, "potted_torchflower"), (9, 2, 10, "light_weighted_pressure_plate"), (11, 2, 10, "wood_pressure_plate"), (10, 2, 10, "decorated_pot"))
for x, z in disc(3.2, 1.2, 10, 9):                                 # A mat under the table
    if d.get(x, 1, z) is None and 7 < z < 12 and x > 7:
        d.set(x, 1, z, "orange_carpet" if (x + z) % 2 else "yellow_carpet")
d.set(13, 0, 9, "packed_mud")
# Along the wall: a stone sink under the window, a dresser, jars
put((9, 1, 4, "barrel[facing=south]"), (9, 2, 4, "bookshelf") if False else (9, 2, 4, "decorated_pot"), (11, 1, 4, slab("trim", top=True)), (11, 2, 4, "potted_red_mushroom"), (10, 1, 4, slab("trim", top=True)),
    (13, 1, 5, slab("trim", top=True)), (13, 2, 5, "potted_azalea_bush"), (13, 1, 6, "water_cauldron[level=3]"), (13, 1, 11, "composter[level=4]"), (6, 1, 8, "barrel[facing=up]"), (6, 1, 9, "hay_block"),)
for x, z, thing in ((13, 9, "hanging_roots"), (12, 11, "hanging_roots"), (9, 12, "spore_blossom"), (11, 12, "hanging_roots"), (13, 7, "hanging_roots"), (8, 11, "lantern[hanging=true]"), (13, 8, "lantern[hanging=true]"), (8, 6, "hanging_roots")):
    put((x, 4, z, thing))
d.life(13, 1, 7, "copper_golem"), d.life(9, 1, 12, "cat")
d.loot(14, 1, 9, "home", "west")
# On the gallery: books that anyone could take, and a chair in the window
put((9, 6, 12, stairs("wood", "west")), (11, 6, 12, slab("wood", top=True)), (11, 7, 12, "candle[candles=2,lit=true]"), (13, 6, 11, "bookshelf"), (13, 7, 11, "bookshelf"), (11, 6, 4, "bookshelf"), (9, 6, 4, "bookshelf"), (10, 6, 4, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]"), (14, 6, 9, "decorated_pot"))
for x, z in ((8, 5), (12, 5), (13, 10), (7, 11)):
    d.set(x, 11, z, LAMP) if d.get(x, 11, z) else None

# ---------------------------------------------------------------- the pantry, and what is behind the jars

for x in range(16, 20):
    for y in range(1, 5):
        d.set(x, y, 4, "wood" if x != 18 or y > 2 else None)
clear(18, 1, 4, 18, 2, 4)
for x, block in ((16, "barrel[facing=south]"), (17, "barrel[facing=south]"), (19, "barrel[facing=south]")):
    put((x, 1, 5, block), (x, 2, 5, "decorated_pot"), (x, 3, 5, "wood_slab[type=top]"))
panel(18, 1, 5, "south"), panel(18, 2, 5, "south"), panel(18, 3, 5, "south")
put((19, 1, 7, "hay_block[axis=x]"), (19, 1, 8, "barrel[facing=west]"), (19, 2, 8, "barrel[facing=west]"), (19, 1, 9, "barrel[facing=west]"), (19, 2, 9, "melon") if False else (16, 1, 11, "decorated_pot"), (19, 1, 6, "pumpkin"),
    (17, 1, 11, slab("trim", top=True)), (18, 1, 11, slab("trim", top=True)), (18, 2, 11, "honeycomb_block") if False else (17, 2, 11, "candle[candles=1,lit=true]"), (16, 1, 6, "hay_block"), (17, 4, 8, "lantern[hanging=true]"),
    (18, 4, 6, "hanging_roots"), (17, 4, 10, "hanging_roots"), (18, 4, 10, "hanging_roots"))
d.loot(19, 1, 10, "pantry", "west")

# ---------------------------------------------------------------- the sitting room, whose north wall is panelled. The second panel is loose

for x in range(1, 5):
    for y in range(1, 5):
        d.set(x, y, 4, "wood")
        panel(x, y, 5, "south") if y < 4 else None
clear(2, 1, 4, 2, 2, 4)
put((1, 1, 7, stairs("wood", "west")), (1, 1, 8, stairs("wood", "west")), (1, 1, 9, slab("wood", top=True)), (1, 2, 9, "candle[candles=3,lit=true]"), (4, 1, 9, "note_block"), (4, 1, 10, "jukebox"), (4, 2, 9, "wood_pressure_plate"),
    (2, 1, 11, slab("wood", top=True)), (3, 1, 11, slab("wood", top=True)), (3, 2, 11, "potted_flowering_azalea_bush"), (4, 1, 11, "bookshelf"), (4, 2, 11, "decorated_pot"), (1, 1, 10, "bookshelf"), (1, 2, 10, "bookshelf"),
    (4, 1, 8, stairs("wood", "south")), (2, 4, 8, "lantern[hanging=true]"))
for x in (2, 3):
    for z in range(6, 11):
        put((x, 1, z, "orange_carpet" if (x + z) % 2 else "brown_carpet"))

# ---------------------------------------------------------------- what this person never spoke about

clear(5, 1, 1, 5, 2, 1), clear(15, 1, 2, 15, 2, 2)
d.set(5, 3, 1, "trim"), d.set(15, 3, 2, "trim")
d.set(0, 3, 2, "wall"), d.set(1, 3, 2, "blue_wall_banner[facing=east]")
put((1, 1, 1, slab("wood", top=True)), (1, 1, 3, slab("wood", top=True)), (1, 2, 1, "candle[candles=1,lit=true]"), (1, 1, 2, slab("wood", top=True)), (1, 2, 2, "blue_carpet"), (1, 2, 3, "potted_white_tulip"),
    (4, 1, 2, "smooth_quartz_stairs[facing=east,half=bottom]"), (2, 1, 2, "brown_carpet"), (3, 1, 2, "brown_carpet"), (3, 1, 1, "brown_carpet"), (2, 1, 1, "brown_carpet"), (3, 1, 3, "brown_carpet"), (2, 1, 3, "brown_carpet"))
# The way behind the kitchen
put((9, 1, 1, "barrel[facing=up]"), (9, 2, 1, "lantern"), (17, 1, 1, "barrel[facing=up]"), (17, 2, 1, "candle[candles=2,lit=false]"), (18, 1, 1, "brown_wool"))
d.loot(19, 1, 2, "vault", "west")

# ---------------------------------------------------------------- the bedroom

d.bed(2, 6, 1, "west", "brown")
put((1, 6, 2, "barrel[facing=up]"), (1, 7, 2, "candle[candles=1,lit=true]"), (4, 6, 1, "bookshelf"), (4, 7, 1, "bookshelf"), (4, 6, 3, "loom[facing=west]"), (1, 6, 8, stairs("wood", "west")), (1, 6, 10, "decorated_pot"),
    (3, 6, 11, slab("wood", top=True)), (2, 6, 11, slab("wood", top=True)), (3, 7, 11, "potted_torchflower"), (3, 6, 10, stairs("wood", "north")), (4, 6, 11, "barrel[facing=up]"), (4, 7, 11, "candle[candles=2,lit=true]"),
    (4, 6, 9, "bookshelf"), (4, 6, 8, "yellow_wool"), (2, 8, 5, "lantern[hanging=true]"), (2, 8, 9, "lantern[hanging=true]"))
for x in range(1, 5):                                              # A ceiling of boards under the earth of the roof
    for z in range(1, 12):
        if d.get(x, 9, z) is None:
            d.set(x, 9, z, "wood" if x == 2 and z in (5, 9) else slab("wood", top=True))   # Lanterns need a whole block to hang on
for x in (2, 3):
    for z in range(3, 9):
        put((x, 6, z, "yellow_carpet" if z % 3 else "brown_carpet"))
d.loot(1, 6, 4, "home", "east")


# ---------------------------------------------------------------- the roof of the pantry: a bath, a table under a pergola, washing

d.box(16, 6, 8, 19, 6, 11, "trim"), d.box(17, 6, 9, 18, 6, 10, "water")
d.set(19, 6, 11, "trim"), d.set(16, 6, 8, "trim_slab[type=bottom]"), d.set(17, 6, 8, stairs("trim", "south"))
put((16, 7, 11, "candle[candles=3,lit=true]"), (19, 7, 8, "potted_fern"), (19, 7, 11, "decorated_pot"), (16, 7, 9, "yellow_carpet"))
for x, z in ((16, 1), (19, 1), (16, 5), (19, 5)):
    d.box(x, 6, z, x, 8, z, "wood_fence")
for x in range(15, 21):
    for z in range(0, 7):
        if z in (1, 5):
            d.set(x, 9, z, log("wood_beam", "x"))
        elif x % 2 == 0 and z != 0:
            d.set(x, 9, z, slab("wood"))
        elif z > 0 and R.random() < .55:
            d.set(x, 9, z, R.choice(("azalea_leaves", "flowering_azalea_leaves")) + "[persistent=true]")


def trail(x, y, z, length):
    n = 0
    while n < length and y - n > 0 and d.get(x, y - n, z) is None:
        n += 1
    for i in range(n):
        d.set(x, y - i, z, "cave_vines" + ("[" if i == n - 1 else "_plant[") + f"berries={str(R.random() < .4).lower()}]")


for x, z, n in ((16, 5, 0), (18, 5, 2), (17, 1, 2), (20, 5, 3), (20, 1, 3), (15, 5, 2)):
    trail(x, 8, z, n)
put((17, 6, 3, slab("wood", top=True)), (18, 6, 3, slab("wood", top=True)), (16, 6, 3, stairs("wood", "west")), (19, 6, 3, stairs("wood", "east")), (17, 7, 3, "cake[bites=5]"), (18, 7, 3, "candle[candles=2,lit=true]"),
    (6, 6, 0, "azalea"), (8, 6, 1, "flowering_azalea"), (12, 6, 0, "azalea"), (14, 6, 1, "fern"))

# A tree and long grass on the higher roof
d.tree(3, 11, 4, height=4, leaves="flowering_azalea_leaves")
for x in range(1, 5):
    for z in range(1, 12):
        if d.get(x, 10, z) == "grass" and d.get(x, 11, z) is None and R.random() < .6:
            d.set(x, 11, z, R.choice(("short_grass", "fern", "azalea", "dandelion", "torchflower", "moss_carpet")))


def spill(cells, y, chance, length):
    """Plants that hang over a coping towards the garden."""
    for x, z in cells:
        if R.random() < chance and 0 <= x < S and 0 <= z < S and d.get(x, y, z) is None:
            d.set(x, y, z, "moss_block")
            trail(x, y - 1, z, R.randint(1, length))


for x in range(1, 6):
    if R.random() < .7:
        d.set(x, 11, 12, R.choice(("azalea_leaves", "flowering_azalea_leaves")) + "[persistent=true]")
for x in (1, 5):
    d.set(x, 10, 13, "moss_block"), trail(x, 9, 13, 4)
for x in (15, 19):
    d.set(x, 5, 13, "moss_block"), trail(x, 4, 13, 3)

# ---------------------------------------------------------------- the garden

for x in range(21):
    for z in range(13, 21):
        bend = 10 + round(1.2 * math.sin((z - 13) * 1.1))
        if abs(x - bend) < 2 and 13 < z < 19:
            d.set(x, 0, z, "paving" if (x * 5 + z * 3) % 4 else "cobbles")
d.box(8, 0, 13, 12, 0, 13, "paving"), d.box(9, 0, 18, 11, 0, 20, "paving")
pond = [(2, 15), (3, 15), (4, 15), (1, 16), (2, 16), (3, 16), (4, 16), (5, 16), (2, 17), (3, 17), (4, 17)]
for x, z in pond:
    d.set(x, 0, z, "water")
for x, z in ((1, 15), (5, 15), (1, 17), (5, 17), (3, 14), (3, 18), (6, 16)):
    d.set(x, 0, z, "cobbles")
put((2, 1, 16, "lily_pad"), (4, 1, 17, "lily_pad"), (4, 1, 15, "lily_pad"))
# Stepping stones, and a seat beside the water
put((7, 1, 15, stairs("trim", "east")), (7, 1, 16, stairs("trim", "east")))
# The old tree with a swing
d.box(17, 1, 15, 17, 5, 15, "wood_log"), d.box(14, 5, 15, 16, 5, 15, "wood_log[axis=x]"), d.box(17, 5, 16, 17, 5, 17, "wood_log[axis=z]")
for cx, cy, cz, r in ((17, 7, 15, 2.6), (15, 6, 15, 1.9), (17, 6, 17, 2.1)):
    for x in range(12, 21):
        for y in range(5, 10):
            for z in range(12, 20):
                if math.sqrt((x - cx) ** 2 + ((y - cy) * 1.4) ** 2 + (z - cz) ** 2) < r + R.random() * .4 and d.get(x, y, z) is None and not (z < 14 and y < 6):
                    d.set(x, y, z, "shroomlight" if R.random() < .05 else R.choice(("wood_leaves", "wood_leaves", "flowering_azalea_leaves")) + "[persistent=true]")
d.box(14, 2, 15, 14, 4, 15, "iron_chain[axis=y]"), d.set(14, 1, 15, slab("wood", top=True))
# Beds, hives, herbs
for x, z in ((18, 17), (19, 17), (18, 18), (19, 18), (17, 18)):
    d.set(x, 0, z, "farmland[moisture=7]"), put((x, 1, z, "carrots[age=7]" if z == 17 else "beetroots[age=3]"))
d.set(19, 0, 16, "water"), put((19, 1, 16, "lily_pad"))
put((19, 1, 14, "beehive[facing=south,honey_level=5]"), (18, 1, 14, "wood_fence") if False else (18, 1, 14, "flowering_azalea"), (6, 1, 13, "flowering_azalea"), (7, 1, 14, "azalea"), (13, 1, 14, "azalea"), (1, 1, 13, "azalea"),
    (15, 1, 14, "composter[level=6]"), (0, 1, 15, "wall") if False else (6, 1, 18, "flowering_azalea"), (5, 1, 18, "azalea"), (14, 1, 13, "barrel[facing=up]"), (14, 2, 13, "potted_torchflower"))
d.life(6, 1, 17, "copper_golem")
for x in range(1, 20):
    for z in range(13, 19):
        if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and R.random() < .55 and z != 18 or (x, z) in ((1, 18), (2, 18), (4, 18), (7, 18)):
            put((x, 1, z, R.choice(("torchflower", "short_grass", "fern", "dandelion", "orange_tulip", "poppy", "short_grass", "moss_carpet", "allium", "azure_bluet"))))

# ---------------------------------------------------------------- the wall towards the street, as plain as it could be made

for x in range(1, 20):
    high = 3 if not 7 < x < 13 else 4 if x != 10 else 5
    d.box(x, 1, 19, x, high, 19, "wall")
    d.set(x, high + 1, 19, slab("trim"))
    d.set(x, 0, 19, "foundation")
for z in range(13, 19):
    for x in (0, 20):
        d.clear(x, 1, z, x, 9, z) if False else None
        if d.get(x, 1, z) is None or not d.get(x, 1, z).startswith("wall"):
            d.box(x, 1, z, x, 3 if z > 16 else 2, z, "wall"), d.set(x, 4 if z > 16 else 3, z, slab("trim"))
d.box(9, 1, 19, 11, 3, 19, "wall"), d.clear(9, 1, 19, 11, 3, 19)
for x, side in ((9, "west"), (11, "east")):
    d.set(x, 3, 19, stairs("trim", side, top=True))
d.box(8, 1, 19, 8, 3, 19, "accent"), d.box(12, 1, 19, 12, 3, 19, "accent"), d.box(9, 4, 19, 11, 4, 19, "trim")
d.set(5, 2, 19, "yellow_stained_glass")                            # To see who is there
# The stone, in its slot behind the wall
for x in range(12, 17):
    d.set(x, 0, 18, "foundation")
    for y in range(1, 6):
        if math.hypot(x - 14, y - 3) < 2.4:
            d.set(x, y, 18, "foundation" if math.hypot(x - 14, y - 3) > .5 else "waxed_chiseled_copper")
d.set(17, 1, 18, "trim_wall") if d.get(17, 1, 18) is None else None
for x, plant in ((1, "fern"), (2, "azalea"), (4, "short_grass"), (7, "azalea"), (13, "azalea"), (15, "short_grass"), (16, "fern"), (18, "flowering_azalea"), (19, "short_grass")):
    put((x, 1, 20, plant))
put((8, 1, 20, "decorated_pot"), (12, 1, 20, "decorated_pot"))
for x in (2, 3, 6, 14, 17, 18):                                    # The garden does not quite stay inside
    d.set(x, 4, 19, "moss_block"), d.set(x, 5, 19, R.choice(("azalea_leaves", "flowering_azalea_leaves")) + "[persistent=true]")
    if R.random() < .7:
        d.set(x, 4, 20, "moss_block"), trail(x, 3, 20, R.randint(1, 2))
for x, z in ((8, 14), (12, 14)):
    d.box(x, 1, z, x, 1, z, "trim") if d.get(x, 1, z) is None else None
    d.set(x, 2, z, "lantern")


def show(*layers):
    from kit import family
    for y in layers:
        print(f"-- {y}   " + "".join(f"{x % 10}" for x in range(S)))
        for z in range(S):
            print(f"   {z:3}   " + "".join("." if d.get(x, y, z) in (None, "air") else split(d.get(x, y, z))[0][0].upper() if family(split(d.get(x, y, z))[0]) == "full" else "/" if "stairs" in d.get(x, y, z) else split(d.get(x, y, z))[0][0] for x in range(S)))


if "-v" in sys.argv:
    show(1, 2, 6)
d.save()
