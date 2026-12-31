"""The weaver's house.

  Court   four dye pits you can walk around, and long cloths let down from the eaves to dry
  Tower   a stair up to the open loft, where the longest pieces hang free
  Below   three standing looms, one just begun, one half done, one that is not what it seems
  Above   bolts of cloth sorted by colour, a cutting table, the softest bed in the city
"""
from workly import *

d = Design("weaver", "Weaver", type="work", size=17, world="hidden")
tower, house = rounded(0, 2, 6, 8, 2), rounded(4, 2, 16, 8, 2)
house = {(x, z) for x, z in house if x > 6} | {(6, z) for z in range(3, 8)}
pits = rounded(0, 10, 6, 16, 2)
O, Y, B, W = "orange_wool", "yellow_wool", "brown_wool", "white_wool"

ground(d, lambda x, z: "floor" if (x, z) in house | tower else "foundation" if (x, z) in pits else "grass" if z < 3 or (x > 14 and z > 8 and z < 15) else
       "cobbles" if (x * 3 + z * 5) % 8 == 0 else "paving_2" if (x + z) % 5 == 0 else "paving")

# ---------------------------------------------------------------------------- Walls and floors

both = house | tower
fill(d, rim(both), 1, 8, "wall")
fill(d, {at for at in rim(both) if (at[0] * 2 + at[1]) % 5 == 0}, 1, 8, "accent")
fill(d, both, 5, 5, "floor")
fill(d, rim(both), 5, 5, "trim")
fill(d, tower, 9, 9, None)
fill(d, rim(tower), 1, 9, "wall")
fill(d, {at for at in rim(tower) if (at[0] + at[1]) % 4 == 0}, 1, 9, "accent")
fill(d, tower, 10, 10, "trim")
d.box(6, 1, 4, 6, 3, 6, "air")
d.clear(6, 1, 4, 6, 3, 6)
d.clear(6, 6, 4, 6, 7, 5)
d.box(6, 4, 4, 6, 4, 6, "wood_beam[axis=z]")
skirt(d, both, 1, only=lambda x, z: not (7 <= x <= 13 and z == 9) and (x, z) not in pits)

# The vault of the house: a loaf of copper
for z in range(1, 10):
    for x in range(6, 17):
        off = abs(z - 5)
        top = 8 + 3.4 * math.sqrt(max(0, 1 - (off / 4.4) ** 2))
        end = x >= 16
        y = math.floor(top)
        if (x, z) in tower:
            continue
        low = math.floor(8 + 3.4 * math.sqrt(max(0, 1 - ((off + 1) / 4.4) ** 2)))
        for up in range(min(y, low + 1), y + 1):
            d.set(x, up, z, "trim" if x in (7, 11, 15) else "roof")
        if top % 1 >= .5:
            d.set(x, y + 1, z, slab("trim" if x in (7, 11, 15) else "roof"))
        if x == 15:
            for up in range(9, y):
                d.set(x, up, z, "wall") if (x, z) in house else None
d.box(15, 9, 4, 15, 10, 6, "yellow_stained_glass")
for x in range(7, 15):
    for z in range(3, 8):
        d.clear(x, 6, z, x, 8, z)

# Windows and doors
round_hole(d, 9, 1, 8, "x", foot=True)
round_hole(d, 13, 1, 8, "x", fill="orange_stained_glass")
for x in (8, 11, 14):
    d.box(x, 6, 8, x, 7, 8, "yellow_stained_glass" if x != 11 else "air")
d.clear(11, 6, 8, 11, 7, 8)
round_hole(d, 16, 1, 5, "z", fill="orange_stained_glass")
d.box(16, 6, 5, 16, 7, 5, "yellow_stained_glass")
for x in (12, 14):
    d.box(x, 6, 2, x, 7, 2, "yellow_stained_glass")
    d.box(x, 2, 2, x, 3, 2, "orange_stained_glass")
for y in (3, 7):
    d.box(0, y, 5, 0, y + 1, 5, "orange_stained_glass")
    d.box(3, y, 2, 3, y + 1, 2, "orange_stained_glass")

# ---------------------------------------------------------------------------- The tower

d.flight(1, 1, 7, "north", 5, material="wood", under="wood")
d.set(1, 5, 7, "floor")
d.flight(5, 6, 7, "north", 5, material="wood", under=None)
for x, z in rim(tower):
    if (x + z) % 2 == 0 and (x in (0, 6) or z in (2, 8)):
        d.box(x, 11, z, x, 13, z, "wood_beam[axis=y]")
    else:
        d.set(x, 11, z, "wood_fence")
    d.set(x, 13, z, d.get(x, 13, z) or "wood_slab[type=top]")
skirt(d, tower, 10, top=True)
lathe(d, 3, 5, [(14, 4.0), (14.5, 3.8), (15.3, 2.6), (16, 1.2), (16.9, .7)], 14, 16, "roof")
skirt(d, tower, 14, "roof", only=lambda x, z: d.get(x, 14, z) is None and 0 < z)
for x, z in tower:
    put(d, x, 14, z, "roof")
for z in (4, 6):
    for x in range(1, 6):
        d.set(x, 13, z, "wood_beam[axis=x]")
for x, z, stuff, n in ((2, 4, O, 2), (3, 4, O, 2), (4, 6, Y, 1), (2, 6, B, 1)):
    d.box(x, 13 - n, z, x, 12, z, stuff)
d.set(3, 13, 5, BULB)
d.box(2, 11, 3, 2, 11, 3, "composter[level=2]")
for x, z in ((4, 3),):
    seat(d, x, 11, z, "south")
# Cloths that hang free outside
for x, stuff, low in ((1, O, 6), (2, O, 6), (4, Y, 7), (5, Y, 7)):
    d.box(x, low, 9, x, 10, 9, stuff)
    d.set(x, 11, 9, stuff.replace("_wool", "_wool_slab"))
    d.set(x, 11, 8, "trim_slab")

# ---------------------------------------------------------------------------- Dye pits

fill(d, pits, 1, 1, "trim")
for x1, z1, dye in ((1, 11, "orange_concrete"), (4, 11, "honey_block"), (1, 14, "brown_concrete"), (4, 14, "orange_terracotta")):
    d.clear(x1, 1, z1, x1 + 1, 1, z1 + 1)
    d.box(x1, 0, z1, x1 + 1, 0, z1 + 1, dye)
skirt(d, pits, 1)
d.set(3, 2, 13, "wood_fence")
d.set(3, 3, 13, "wood_fence")
d.set(3, 4, 13, "wood_beam[axis=x]")
d.set(2, 4, 13, "wood_beam[axis=x]")
d.set(4, 4, 13, "wood_beam[axis=x]")
d.box(2, 2, 13, 2, 3, 13, B)
d.box(4, 2, 13, 4, 3, 13, O)
d.set(5, 0, 12, "orange_wool")
d.life(3, 2, 11, "copper_golem")

# ---------------------------------------------------------------------------- Long cloths over the court

for x in (8, 12, 16):
    d.box(x, 1, 15, x, 7, 15, "wood_beam[axis=y]")
    for side in ("north", "south"):
        d.set(x, 1, 15 + SIDES[side][1], stairs("trim", opposite(side)))
for x in range(7, 17):
    d.set(x, 8, 15, "wood_beam[axis=x]")
for x1, x2, stuff, sag, tail in ((9, 10, O, 3.4, 6), (12, 13, Y, 2.6, 5), (15, 16, B, 3.8, 5)):
    half = stuff.replace("_wool", "_wool_slab")
    for z in range(9, 15):
        t = (z - 8.5) / 6.5
        height = 9 - .2 * t - sag * 4 * t * (1 - t) * .72
        y = math.floor(height * 2) / 2
        for x in range(x1, x2 + 1):
            d.set(x, int(y), z, half + ("[type=top]" if y % 1 else "[type=bottom]"))
    for x in range(x1, x2 + 1):
        d.set(x, 9, 15, half + "[type=bottom]")
        d.box(x, tail, 16, x, 8, 16, stuff)
        d.set(x, 9, 9, half + "[type=bottom]") if d.get(x, 9, 9) is None else None

# ---------------------------------------------------------------------------- Looms


def loom(x, z, rows, side):
    """Three wide, four high, standing across x; `rows` is the cloth from below, None for bare warp."""
    d.box(x - 2, 1, z, x - 2, 4, z, "wood_beam[axis=y]")
    d.box(x + 2, 1, z, x + 2, 4, z, "wood_beam[axis=y]")
    d.box(x - 1, 4, z, x + 1, 4, z, "wood_beam[axis=x]")
    for y, row in enumerate(rows, 1):
        for i in range(3):
            d.set(x - 1 + i, y, z, row[i] if row else "white_stained_glass_pane")


def standing(x, z, rows):
    """The same, along z, two wide."""
    d.box(x, 1, z - 1, x, 4, z - 1, "wood_beam[axis=y]")
    d.box(x, 1, z + 2, x, 4, z + 2, "wood_beam[axis=y]")
    d.box(x, 4, z, x, 4, z + 1, "wood_beam[axis=z]")
    for y, row in enumerate(rows, 1):
        for i in range(2):
            d.set(x, y, z + i, row[i] if row else "white_stained_glass_pane")


standing(11, 4, [(O, Y), None, None])
standing(14, 4, [(B, O), (O, B), None])
seat(d, 12, 1, 4, "west")
d.set(12, 1, 5, "yellow_carpet")
seat(d, 13, 1, 5, "east")
d.set(13, 1, 4, "loom[facing=west]")
# The one against the wall
for x in (7, 9):
    d.box(x, 1, 3, x, 4, 3, "wood_beam[axis=y]")
d.set(8, 4, 3, "wood_beam[axis=x]")
d.set(8, 3, 3, W)
d.clear(8, 1, 2, 8, 2, 2)
d.set(8, 1, 3, "orange_banner[rotation=0]")
fill(d, {(x, z) for x in range(6, 11) for z in (0, 1)}, 1, 3, "wall")
d.box(6, 4, 0, 10, 4, 1, "roof")
d.box(6, 4, 0, 10, 4, 0, stairs("roof", "south"))
d.clear(7, 1, 1, 9, 2, 1)
d.box(7, 0, 1, 9, 0, 1, "floor")
d.loot(7, 1, 1, "vault", "east")
d.set(9, 1, 1, "candle[candles=2,lit=true]")
d.set(9, 1, 7, None)
d.set(7, 1, 7, "barrel[facing=up]")
d.set(7, 2, 7, "cake[bites=3]")
d.loot(15, 1, 7, "workshop", "west")
for x, stuff in ((12, Y), (13, O), (14, B)):
    d.set(x, 1, 7, stuff)
d.set(13, 2, 7, "yellow_wool_slab")
for x, z in ((9, 5), (12, 6), (15, 3)):
    d.set(x, 4, z, BULB)
d.life(10, 1, 6, "copper_golem")
for x, z, side, c in ((7, 3, "south", "yellow"), (10, 3, "south", "brown"), (15, 5, "west", "orange"), (5, 3, "south", "brown"), (1, 4, "east", "orange"), (2, 7, "north", "yellow")):
    put(d, x, 3, z, f"{c}_wall_banner[facing={side}]")
    put(d, x, 8, z, f"{c}_wall_banner[facing={side}]")
# At the foot of the tower: raw wool and a bath to rinse it
d.box(4, 1, 3, 5, 1, 3, W)
d.set(5, 2, 3, W)
d.set(5, 1, 7, "water_cauldron[level=3]")
d.set(4, 1, 7, "water_cauldron[level=2]")
d.set(3, 1, 3, "white_wool_slab")
d.set(3, 4, 5, BULB)

# ---------------------------------------------------------------------------- Upstairs

for x, colours in ((9, (Y, "yellow_terracotta")), (10, (O, Y)), (12, (O, "red_wool")), (13, (B, O)), (14, (B, "terracotta"))):
    d.set(x, 6, 3, colours[0])
    d.set(x, 7, 3, colours[1] if "wool" in colours[1] else colours[0].replace("_wool", "_wool_slab"))
for x in (10, 11, 12):
    table(d, x, 6, 5)
d.set(10, 7, 5, "orange_carpet")
d.set(11, 7, 5, "orange_carpet")
d.set(12, 7, 5, "yellow_candle[candles=2,lit=true]")
seat(d, 11, 6, 6, "north")
d.set(8, 6, 3, "loom[facing=south]")
d.bed(14, 6, 6, "north", "brown")
d.set(14, 6, 7, "orange_wool_slab")
d.set(13, 6, 7, "yellow_wool_slab")
d.set(15, 6, 7, Y)
d.set(15, 6, 6, "barrel[facing=up]")
d.set(15, 7, 6, "candle[candles=1,lit=true]")
for x, z, c in ((13, 5, "yellow"), (13, 6, "orange"), (12, 6, "yellow"), (9, 5, "brown"), (9, 6, "orange"), (8, 6, "brown"), (8, 5, "orange")):
    put(d, x, 6, z, c + "_carpet")
d.loot(7, 6, 7, "home", "north")
pendant(d, 9, 9, 5)
pendant(d, 13, 9, 5)
d.set(3, 9, 5, BULB)
d.set(3, 6, 7, "decorated_pot[facing=south]")
d.set(2, 6, 7, O)
d.set(2, 7, 7, "orange_wool_slab")
d.set(4, 6, 3, "wood_shelf[facing=south]")

# ---------------------------------------------------------------------------- Yard

for x, z, c in ((8, 12, "orange"), (11, 11, "brown")):
    d.set(x, 1, z, c + "_carpet")
d.set(15, 1, 10, "composter[level=8]")
d.set(16, 1, 10, "barrel[facing=up]")
d.set(16, 2, 10, "potted_torchflower")
for x, z in ((15, 12), (16, 12), (16, 13), (15, 13), (16, 9), (0, 9), (14, 1), (12, 0), (16, 1), (0, 1), (2, 0), (4, 1), (12, 1)):
    put(d, x, 1, z, BLOOM if (x + z) % 3 else LEAVES)
for x, z in ((1, 0), (3, 1), (5, 0), (13, 0), (15, 0), (11, 1), (16, 11), (15, 14)):
    put(d, x, 1, z, ("fern", "torchflower", "short_grass")[(x + z) % 3])
seat(d, 14, 1, 13, "west")
seat(d, 14, 1, 12, "west")
d.set(13, 1, 13, "orange_wool_slab")
for x, z, n in ((8, 9, 3), (11, 9, 2), (14, 1, 4), (11, 1, 5)):
    hang(d, x, 7, z, n)
d.save()
