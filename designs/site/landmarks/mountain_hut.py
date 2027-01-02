"""The shelter above everything. Two rooms and a loft for those who paid, and at the end of the house a room that was never locked: wood cut and
stacked, tins in rows, blankets folded, a cup turned upside down on a cloth. Whoever slept there last left it as they wished to find it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *

d = plot("mountain_hut", "Mountain hut", size=21)
STONES = ["cobblestone", "andesite", "stone", "cobblestone", "tuff", "mossy_cobblestone"]


def rubble(x, y, z):
    """Walls of whatever lay about, in the stone of the country."""
    return "foundation" if (x * 5 + y * 3 + z * 7) % 9 < 5 else "cobbles" if (x * 3 + y * 5 + z) % 4 else "andesite"


# ---------------------------------------------------------------- The house: walls two blocks thick
X1, X2, Z1, Z2 = 3, 17, 4, 14
d.box(X1, -3, Z1, X2, 0, Z2, rubble)
d.box(X1, 1, Z1, X2, 6, Z2, rubble)
d.box(5, 0, 6, 15, 0, 12, "floor")
d.box(5, 1, 6, 15, 3, 12, "air")
d.box(11, 1, 6, 11, 3, 12, rubble)
d.box(5, 4, 6, 15, 4, 12, "wood")
for x in range(5, 16, 2):
    d.box(x, 4, 6, x, 4, 12, log(axis="z"))
d.box(5, 5, 6, 15, 6, 12, "air")
for x in (X1, X2):                                                 # Corners that lean outwards at the foot
    for z in (Z1, Z2):
        d.box(x, 1, z, x, 6, z, "trim")
for z in (6, 12):
    for x in (X1 - 1, X2 + 1):
        d.box(x, 0, z, x, 2, z, "foundation")
        d.set(x, 3, z, stairs("trim", "east" if x < X1 else "west"))
roof = Roof(d, 2, 3, 18, 15, 7, ridge="x")
for x in (X1, X1 + 1, X2 - 1, X2):
    roof.gable(x, Z1, Z2, 7, lambda c, h: rubble(x, h, c))
for c in (6, 9, 12):
    roof.beams([c], 5, 15)
    roof.beams([c], 3, 3)
    roof.beams([c], 17, 17)


def slit(side, plane, a, y1, y2, shutters=True):
    """A small deep window, the glass on the inner side."""
    put = face(d, side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 0, "air")
        put(a, y, -1, "glass_pane")
    put(a, y1 - 1, 0, "trim")
    put(a, y2 + 1, 0, log(axis="x" if SIDES[side][1] else "z"))
    if shutters:
        for b in (a - 1, a + 1):
            for y in range(y1, y2 + 1):
                put(b, y, 1, panel(side, "mangrove"))


for a in (6, 10):
    slit("south", Z2, a, 2, 3)
slit("north", Z1, 8, 2, 3)
slit("west", X1, 9, 2, 3)
slit("east", X2, 10, 2, 3)
slit("west", X1, 9, 6, 7)
slit("east", X2, 9, 6, 7)
for x in (8, 14):                                                  # Two doors. The one in the east stands open
    d.box(x, 1, Z2, x, 2, Z2, "air")
    d.box(x - 1, 3, Z2, x + 1, 3, Z2, log(axis="x"))
    d.set(x, 0, Z2, "trim")
    d.set(x, 0, 15, "trim")
    d.door(x, 1, Z2 - 1, "north", "wood", open=x == 14, hinge="left")
d.set(7, 4, 15, None)
d.set(8, 4, Z2, LAMP)
d.set(14, 4, Z2, LAMP)
d.box(12, 1, 15, 12, 1, 15, stairs("trim", "north"))
d.set(10, 1, 15, slab("wood", top=True))                           # A bench in the sun
d.set(11, 1, 15, slab("wood", top=True))

# ---------------------------------------------------------------- The room of the guests: hearth, one long table
for x in (5, 6):                                                    # Hearth in the north-west corner, its chimney in the wall
    d.set(x, 1, 6, "smoker[facing=south,lit=false]" if x == 5 else "cobblestone_stairs[facing=north,half=top]")
d.set(5, 2, 6, "iron_trapdoor[facing=south,half=bottom,open=false]")
d.set(6, 2, 6, "flower_pot")
d.box(3, 4, 5, 4, 11, 6, "foundation")
chimney(d, 3, 5, 4, 6, 8, 12)
d.set(7, 1, 6, "barrel[facing=south]")
d.set(7, 3, 6, slab("wood", top=True))
d.set(6, 3, 6, slab("wood", top=True))
d.set(9, 1, 6, "barrel[facing=up]")
d.set(10, 1, 6, "water_cauldron[level=3]")
for x in range(7, 10):
    d.set(x, 1, 9, "wood_fence")
    d.set(x, 2, 9, "red_carpet" if x == 8 else "white_carpet")
    d.set(x, 1, 8, stairs("wood", "north"))
    d.set(x, 1, 10, stairs("wood", "south"))
flight(d, 5, 1, 11, "north", 4, clear=4)
for z in (11, 10, 9, 8):
    d.box(6, 1, z, 6, min(3, 12 - z), z, "wood") if z < 11 else None
d.box(6, 1, 10, 6, 1, 10, "wood")
boots(d, [(7, 12), (9, 12), (10, 12)])
d.set(10, 1, 11, "lectern[facing=west]")                           # The book of the peaks
d.set(8, 3, 9, LAMP)
d.loot(10, 1, 7, "kitchen", "west")

# ---------------------------------------------------------------- The loft: one long bed for everybody
for z in range(7, 11):
    d.set(6, 5, z, "wood_fence")
for i, x in enumerate(range(8, 15)):
    if i == 3:
        d.set(x, 5, 11, slab("wood"))
        d.set(x, 6, 11, None)
        continue
    d.bed(x, 5, 11, "south", "red" if i % 2 == 0 else "light_gray")
    d.set(x, 5, 6, "barrel[facing=south]") if i % 3 == 0 else None
d.loot(15, 5, 6, "home", "west")
d.set(15, 5, 7, "red_wool")
d.set(15, 6, 7, "red_carpet")
d.set(11, 5, 12, "barrel[facing=up]")
d.set(11, 6, 12, "white_candle[candles=2,lit=false]")
d.set(11, 8, 9, LAMP)

# ---------------------------------------------------------------- The winter room
d.box(12, 0, 6, 15, 0, 12, "spruce_planks")
for y in range(1, 4):                                              # Wood: the big pieces left, kindling above, nothing missing
    d.box(12, y, 6, 12, y, 8, log("spruce_log" if y < 3 else "birch_log", "x"))
d.set(13, 1, 6, "blast_furnace[facing=south,lit=false]")
d.set(14, 1, 6, "bricks")
d.box(13, 2, 6, 14, 2, 6, "brick_slab[type=bottom]")
d.box(13, 3, 6, 13, 3, 6, "stone_brick_wall")
d.box(13, 4, 6, 13, 11, 6, "stone_brick_wall")
d.set(14, 2, 6, "flower_pot")
d.bed(15, 1, 7, "north", "red")
d.box(15, 2, 6, 15, 2, 7, slab("wood", top=True))
d.bed(15, 3, 7, "north", "red")
d.set(15, 1, 9, "wood")                                            # Blankets, folded
d.set(15, 2, 9, "red_wool")
d.set(15, 1, 10, "wood_fence")                                     # Under the window the table: a cloth, a candle, the cup turned over
d.set(15, 2, 10, "white_carpet")
d.set(15, 1, 11, "wood")
d.set(15, 2, 11, "birch_button[face=floor,facing=north,powered=false]")
d.set(14, 1, 10, stairs("wood", "west"))
for y in (1, 2, 3):                                                # Tins in rows, candles, matches
    d.set(12, y, 10, slab("wood", top=True))
    d.set(12, y, 11, slab("wood", top=True))
d.set(12, 2, 10, slab("wood", top=True))
d.box(12, 1, 10, 12, 1, 11, "spruce_slab[type=top]")
d.box(12, 2, 10, 12, 2, 11, "light_gray_candle[candles=4,lit=false]")
d.box(12, 3, 10, 12, 3, 11, "spruce_slab[type=bottom]")
d.loot(12, 1, 12, "kitchen", "east")
d.set(12, 2, 12, "white_candle[candles=4,lit=false]")
d.set(13, 1, 12, None)
d.set(15, 1, 12, "barrel[facing=up]")
d.set(15, 2, 12, "white_wool")
d.set(15, 3, 12, "red_carpet")
d.set(14, 3, 9, LAMP)

# ---------------------------------------------------------------- A cold store under the floor
d.box(8, -3, 6, 10, -3, 8, "cobbles")
d.dig(8, -2, 6, 10, -1, 8)
d.box(8, 0, 6, 10, 0, 8, "floor")
for y in (-2, -1, 0):
    d.set(8, y, 6, "ladder[facing=south]")
d.set(8, 1, 6, "wood_trapdoor[facing=south,half=bottom,open=false]")
d.set(10, -2, 6, "barrel[facing=up]")
d.set(10, -2, 7, "barrel[facing=west]")
d.set(10, -2, 8, "barrel[facing=west]")
d.loot(9, -2, 8, "home", "north")

# ---------------------------------------------------------------- The bell, for fog, on a rock of its own
d.box(1, 0, 16, 5, 0, 20, "stone")
for x in range(1, 6):
    for z in range(16, 21):
        r = abs(x - 3) + abs(z - 18)
        if r < 4:
            d.set(x, 1, z, STONES[(x * 3 + z) % 6])
d.box(3, 1, 19, 3, 1, 20, None)
d.set(3, 1, 20, stairs("cobblestone", "north"))
d.clear(3, 2, 20, 3, 3, 20)
for x in (2, 4):
    d.box(x, 2, 18, x, 6, 18, log())
    d.set(x, 2, 18, "foundation")
    d.set(x, 2, 17, "cobblestone_wall")
d.box(1, 7, 18, 5, 7, 18, log(axis="x"))
d.set(3, 6, 18, "iron_chain[axis=y]")
d.set(3, 5, 18, "iron_chain[axis=y]")
d.set(3, 4, 18, log(axis="x"))
d.set(3, 3, 18, "bell[attachment=ceiling,facing=north]")
for x in range(1, 6):
    d.set(x, 8, 18, slab("roof"))
    for z, side in ((17, "south"), (19, "north")):
        d.set(x, 7, z, stairs("roof", side))

# ---------------------------------------------------------------- The cairn: a stone from everybody, and what they carried up
cx, cz = 17, 18
for y in range(1, 7):
    r = 3.1 - y * 0.5
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 3):
            if math.hypot(x - cx, z - cz) <= r and 0 <= x < 21 and z < 21:
                d.set(x, y, z, STONES[(x * 5 + y * 7 + z * 3) % 6])
top = 6
d.set(cx, 6, cz, "cobblestone_wall")
d.set(cx, 7, cz, "cobblestone_wall")
d.set(cx, 8, cz, "lightning_rod[facing=up]")
THINGS = ["red_candle[candles=1,lit=false]", "flower_pot", "decorated_pot[facing=south]", "brown_candle[candles=2,lit=false]", "potted_cornflower", "skeleton_skull[rotation=6]", "red_carpet", "yellow_candle[candles=2,lit=false]",
          "stone_button[face=floor,facing=north,powered=false]", "light_weighted_pressure_plate", "candle[candles=3,lit=false]", "potted_poppy"]
spots = [(x, max(y for y in range(0, 8) if d.get(x, y, z)) + 1, z) for x in range(cx - 2, cx + 3) for z in range(cz - 2, cz + 3) if (x, z) != (cx, cz) and d.get(x, 1, z) in STONES]
for i, (x, y, z) in enumerate(spots):
    if i % 2 == 0 and z < 21:
        d.set(x, y, z, THINGS[(i // 2) % len(THINGS)])

# ---------------------------------------------------------------- Rocks with the marks of the path, a little house with a door, the trough
def rock(x1, z1, x2, z2, high):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            u, v = (x - (x1 + x2) / 2) / ((x2 - x1 + 1) / 2), (z - (z1 + z2) / 2) / ((z2 - z1 + 1) / 2)
            h = round(high * (1.15 - u * u * 0.8 - v * v * 0.8) + ((x * 7 + z * 3) % 5) / 5 - 0.4)
            for y in range(0, h + 1):
                if d.get(x, y, z) in (None, "snow_block"):
                    d.set(x, y, z, "snow_block" if y == h and y > 1 else ("stone", "andesite", "stone")[(x + y + z) % 3])


rock(0, 7, 2, 12, 4)
rock(18, 0, 20, 2, 5)
rock(5, 0, 11, 3, 3)
for y, block in ((1, CREAM), (2, RED), (3, CREAM)):
    if d.get(19, y, 2):
        d.set(19, y, 2, block)
    if d.get(2, y, 10):
        d.set(2, y, 10, block)
d.box(14, 0, 0, 16, 0, 2, "spruce_planks")                          # The little house, over the drop
d.walls(14, 1, 0, 16, 3, 2, "wood")
d.set(15, 1, 1, "composter")
d.door(15, 1, 2, "north", "wood")
d.set(15, 3, 2, "wood")
d.box(13, 4, 0, 17, 4, 2, slab("roof"))
d.box(14, 4, 1, 16, 4, 1, "roof")
d.box(17, 0, 0, 17, 0, 2, "cobbles")
d.set(15, 0, 3, "cobbles")
d.set(7, 1, 17, "water_cauldron[level=3]")
d.set(7, 2, 18, None)
d.set(7, 1, 18, log(axis="y"))
d.set(7, 2, 18, log(axis="z"))
d.box(8, 0, 15, 8, 0, 20, "cobbles")
d.box(14, 0, 15, 14, 0, 20, "cobbles")
d.box(8, 0, 19, 14, 0, 20, "cobbles")
firewood(d, 15, 15, 16, 15, 1, 2, "z")
firewood(d, 4, 15, 6, 15, 1, 2, "z")
d.set(13, 1, 16, "spruce_log[axis=y]")
# The wind has carried the snow up to the eaves behind the house
for x in range(3, 18):
    for z, high in ((3, 4), (2, 2), (1, 1)):
        h = high + (x * 5 // 7) % 2
        for y in range(1, h + 1):
            if d.get(x, y, z) is None and not 12 < x:
                d.set(x, y, z, "snow_block")
        if d.get(x, h + 1, z) is None and d.get(x, h, z) == "snow_block":
            d.set(x, h + 1, z, f"snow[layers={2 + x % 4}]")
roof.cover(6, reach=3.6)
drifts(d, lambda x, z: x > 18 and 2 < z < 16 or z == 3 and x > 12 or x in (8, 14) and z > 14 or 8 <= x <= 14 and z > 18, deepest=5)
d.save()
