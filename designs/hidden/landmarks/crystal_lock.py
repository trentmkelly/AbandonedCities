"""The place where they kept what was left of it. From outside a lump under bushes, with benches that look the other way.

  Rings   a wall, a passage, a wall, a passage, a wall of glass. The door of each lies on the far side of the last. Wool on everything
  Middle  the shard
  South   a chair, a book, and as many marks on the wall as would fit
  Below   the home of whoever sat there: a bed, a kettle, a window with a lamp behind it, and another way out
"""
from workly import *

S = 19
d = Design("crystal_lock", "Crystal lock", type="work", size=S, world="hidden")
C = 9
DULL, WARM, PALE = "brown_wool", "orange_wool", "white_wool"


def far(x, z):
    return math.hypot(x - C, z - C)


# ---------------------------------------------------------------------------- The lump

for x in range(S):
    for z in range(S):
        r = far(x, z)
        turn = math.degrees(math.atan2(z - C, x - C)) % 45
        rib = min(turn, 45 - turn) * math.pi / 180 * r < .75 and r > 5          # Eight clumsy buttresses
        d.set(x, 0, z, "foundation" if r <= 9.3 else "grass" if (x * 3 + z * 5) % 7 else "cobbles")
        if r > 9.3:
            continue
        top = 4.2 + 5.6 * math.sqrt(max(0, 1 - (r / 9.2) ** 2)) + .5 * math.sin(x * 1.3) * math.cos(z * 1.1)
        if r > 8.6:
            top = 5 if rib else 3 if r > 9 else 4
        top = round(top)
        for y in range(1, top + 1):
            d.set(x, y, z, "foundation" if rib and r > 7.4 else "wall" if r > 7.4 else "cobbles")
        if r <= 8.6:
            d.set(x, top, z, "grass" if not rib or r < 7 else "foundation")
        if r <= 7 and not rib and (x * 5 + z * 3) % 7 == 0:
            d.set(x, top, z, "cobbles")

# ---------------------------------------------------------------------------- The rings

for x in range(S):
    for z in range(S):
        r = far(x, z)
        if r <= 7.5:
            d.set(x, 5, z, "cobbles")
        if 5.9 < r <= 7.45:                                          # First passage
            d.clear(x, 1, z, x, 3, z)
            d.set(x, 4, z, DULL)
            d.set(x, 0, z, DULL)
        elif 7.45 < r <= 8.3:
            d.box(x, 1, z, x, 3, z, DULL)
        elif 4.7 < r <= 5.9:
            d.box(x, 1, z, x, 4, z, WARM if any(far(*b) <= 4.7 for b in beside(x, z)) and not any(5.9 < far(*b) <= 7.45 for b in beside(x, z)) else DULL)
        elif 2.9 < r <= 4.7:                                         # Second passage
            d.clear(x, 1, z, x, 4, z)
            d.set(x, 5, z, PALE)
            d.set(x, 0, z, DULL)
        elif 1.2 < r <= 2.9:                                         # Glass, two blocks of it
            d.box(x, 1, z, x, 4, z, "tinted_glass" if r > 2.3 and (abs(x - C) == abs(z - C)) else "light_gray_stained_glass")
            d.set(x, 5, z, PALE)
            d.set(x, 0, z, "polished_deepslate")
        elif r <= 1.2:
            d.clear(x, 1, z, x, 4, z)
            d.set(x, 0, z, "black_wool")
            d.set(x, 5, z, "black_wool")
d.set(C, 1, C, "gray_wool")
d.set(C, 2, C, "amethyst_cluster[facing=up]")

# The outer door: narrow, deep, a stone rolled aside
d.clear(C, 1, 16, C, 2, 18)
for x in (C - 1, C + 1):
    d.box(x, 1, 18, x, 3, 18, "foundation")
    d.box(x, 1, 17, x, 3, 17, DULL)
d.box(C - 2, 4, 18, C + 2, 4, 18, "foundation")
d.box(C - 1, 5, 18, C + 1, 5, 18, slab("trim"))
d.box(C - 1, 3, 17, C + 1, 3, 17, DULL)
d.set(C, 3, 18, "foundation")
d.set(C, 0, 17, "polished_deepslate")
rolling_stone(d, 11, 1, 16, "x", "polished_deepslate", "chiseled_deepslate")
# Curtains across the first passage, on both sides
for x in (2, 3):
    d.box(x, 3, 9, x, 3, 9, DULL)
    d.set(x, 1, 9, f"{'brown' if x == 2 else 'gray'}_banner[rotation=0]")
for z in (3, 4):                                                     # Two doors, one behind the other
    d.box(C, 1, z, C, 2, z, "air")
    d.clear(C, 1, z, C, 2, z)
d.door(C, 1, 3, "south", "waxed_copper", open=True)
d.door(C, 1, 4, "south", "wood")
d.set(C, 3, 4, DULL)

# ---------------------------------------------------------------------------- Whoever sat here

for x in range(S):
    for z in range(S):
        r = far(x, z)
        if 2.9 < r <= 4.7 and d.get(x, 1, z) is None:
            d.set(x, 1, z, "light_gray_carpet" if 3.5 < r < 4.3 else "brown_carpet")      # Where he walked, round and round
        elif 5.9 < r <= 7.45 and d.get(x, 1, z) is None and r < 6.8:
            d.set(x, 1, z, "brown_carpet" if (x + z) % 4 else "gray_carpet")
seat(d, C, 1, 13, "north")
d.set(8, 1, 13, "lectern[facing=north,has_book=true]")
d.set(10, 1, 13, "barrel[facing=up]")
d.set(10, 2, 13, "candle[candles=4,lit=true]")
for x, z, n in ((6, 12, 1), (12, 12, 2), (5, 9, 1), (13, 9, 3), (6, 6, 1), (12, 6, 1)):
    if 2.9 < far(x, z) <= 4.8:
        d.set(x, 1, z, f"candle[candles={n},lit={'true' if n == 2 else 'false'}]")
marks = 0
for x in range(S):                                                   # One for each year, or each month
    for z in range(9, S):
        if 2.9 < far(x, z) <= 4.7:
            for side, (dx, dz) in SIDES.items():
                if 4.7 < far(x + dx, z + dz) <= 5.9 and dz >= 0:
                    for y in (2, 3, 4):
                        if d.get(x, y, z) is None and (marks := marks + 1) and not (y == 4 and x > 9):
                            d.set(x, y, z, f"wood_button[face=wall,facing={opposite(side)}]")
                            break
for x, z in ((9, 5),):
    d.set(x, 5, z, BULB)
for x, z in ((2, 11), (16, 7), (6, 3), (12, 15)):
    if 5.9 < far(x, z) <= 7.45:
        d.set(x, 4, z, BULB)

# ---------------------------------------------------------------------------- Below

home = rounded(10, 5, 17, 13, 1)
cellar(d, home, -4, -2, "foundation", "floor")
for x, z in home:
    d.set(x, -1, z, "wood_beam[axis=x]" if z in (6, 9, 12) else "floor")
shaft(d, 15, 9, -4, "west")
d.box(16, 1, 9, 16, 3, 9, DULL)
d.set(16, -4, 9, "wood")
d.box(16, -3, 9, 16, -1, 9, "wood")
for y in range(-1, 0):
    d.set(15, y, 9, "ladder[facing=west]")
# Kitchen in the north, bed in the south
d.set(11, -4, 5, "smoker[facing=south,lit=true]")
d.set(11, -3, 5, "cauldron")
d.set(12, -4, 5, "wood_slab[type=top]")
d.set(12, -3, 5, "flower_pot")
d.set(13, -4, 5, "water_cauldron[level=3]")
d.loot(14, -4, 5, "pantry", "south")
d.set(16, -4, 5, "decorated_pot[facing=west]")
table(d, 13, -4, 8)
table(d, 12, -4, 8)
d.set(12, -3, 8, "cake[bites=3]")
d.set(13, -3, 8, "candle[candles=2,lit=true]")
seat(d, 12, -4, 7, "south")
seat(d, 12, -4, 9, "north")
d.bed(15, -4, 12, "south", "yellow")
d.set(16, -4, 13, "barrel[facing=up]")
d.set(16, -3, 13, "candle[candles=1,lit=true]")
for z in (6, 7):
    d.box(10, -4, z, 10, -3, z, "bookshelf")
d.set(10, -2, 6, "bookshelf")
for x, z, c in ((13, 11, "orange"), (14, 11, "yellow"), (13, 12, "brown"), (14, 12, "orange"), (12, 11, "brown"), (12, 12, "yellow")):
    d.set(x, -4, z, c + "_carpet")
for x, y, c in ((10, -4, "orange"), (10, -3, "yellow"), (11, -4, "brown")):   # Knitting, years of it
    d.set(x, y, 13 if x == 11 else 12, c + "_wool")
d.set(11, -3, 13, "yellow_wool_slab")
d.set(10, -4, 10, "loom[facing=east]")
# The window: glass, and a lamp behind it
for z in (10, 11):
    for y in (-3, -2):
        d.set(18, y, z, "ochre_froglight")
        d.set(17, y, z, "yellow_stained_glass_pane")
    d.set(17, -4, z, "wood_slab[type=top]")
d.set(17, -4, 9, None)
d.set(17, -4, 12, "potted_torchflower")
for x, z in ((12, 7), (14, 11), (12, 11)):
    d.set(x, -1, z, BULB)
d.life(13, -4, 6, "copper_golem")
# The other way out, behind the knitting
cellar(d, {(13, 15), (12, 15), (14, 15), (15, 15), (16, 15), (17, 15), (17, 16)}, -4, -3, "foundation", "cobbles")
d.box(13, -4, 14, 13, -3, 14, "air")
d.set(13, -5, 14, "cobbles")
d.set(13, -4, 14, "brown_banner[rotation=8]")
d.loot(12, -4, 15, "vault", "east")
d.set(15, -3, 15, None)
d.box(17, -2, 16, 17, 0, 16, None)
shaft(d, 17, 16, -4, "west")
d.loot(4, 1, 13, "records", "north") if 5.9 < far(4, 13) <= 7.45 else None

# ---------------------------------------------------------------------------- Green, and benches that look away

surface = {}
for (x, y, z), block in d.blocks.items():
    if far(x, z) <= 9.3 and y > 0:
        surface[x, z] = max(surface.get((x, z), 0), y)
for (x, z), y in sorted(surface.items()):
    pick = d.random.random()
    if d.get(x, y, z) == "grass":
        if pick < .13:
            d.set(x, y + 1, z, BLOOM)
        elif pick < .25:
            d.set(x, y + 1, z, LEAVES)
        elif pick < .33:
            d.set(x, y + 1, z, "azalea")
        elif pick < .6:
            d.set(x, y + 1, z, ("fern", "short_grass", "moss_carpet")[int(pick * 100) % 3])
for x, z in ((5, 6), (13, 7), (8, 12)):
    y = surface[x, z]
    d.tree(x, y + 1, z, height=3, radius=1.9, leaves="azalea_leaves")
y = surface[14, 5]                                                  # The kettle has a chimney
d.box(14, y, 5, 14, y + 4, 5, "foundation")
d.set(14, y + 5, 5, "campfire[lit=true]")
for side in ORDER:
    dx, dz = SIDES[side]
    d.set(14 + dx, y + 5, 5 + dz, stairs("trim", opposite(side), top=True))
for x in range(S):
    for z in range(S):
        if 9.3 < far(x, z) <= 10.4:
            touching = [b for b in beside(x, z) if b in surface]
            if touching and d.random.random() < .5 and abs(x - C) > 2:
                hang(d, x, 4, z, 2 + int(d.random.random() * 3))
for x, z in ((0, 0), (1, 1), (0, 2), (2, 0), (3, 1), (1, 3), (18, 0), (17, 1), (16, 0), (18, 2), (0, 16), (1, 15), (18, 14), (3, 17), (16, 17)):
    put(d, x, 1, z, BLOOM if (x + z) % 3 == 0 else LEAVES)
for x in (1, 2):
    seat(d, x, 1, 17, "south")
for x in (14, 15):
    seat(d, x, 1, 18, "south") if far(x, 18) > 9.3 else None
lamp(d, 4, 18) if far(4, 18) > 9.3 else None
d.save()
