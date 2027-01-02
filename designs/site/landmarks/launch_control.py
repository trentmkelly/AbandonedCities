"""The bunker from which rockets were started: half under the ground, grass up to its roof, one long slit towards the pad in the north.

  North   slit window; below it, in the pit, the map and the clocks; a stair under the slit up to the path to the pad
  Middle  three rows of consoles in steps, side aisles, a balcony above the last row
  South   kitchen | entrance | mess room; above: journalists with their telephones | bunks
  Below   a cellar for the cables, one ladder from the entrance, one from the pit
  Roof    the lookout, masts, a bit of garden

  Layers  -9 cellar | -5 pit | -4, -3, -2 the rows | 0 entrance | 5 balcony, journalists | 8 to 12 grass
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, slab, stairs
from launch_kit import BARS, BLACK, GREY, LAMP, ORANGE, PALE, QUARTZ, STEEL, WHITE, Pen, button, chain, lever

d = Design("launch_control", "Launch control", size=41, world="site")
pen = Pen(d)
W, E, N, S = 9, 31, 9, 27                                         # The inside of the control room
HALL = range(W, E + 1)

# ------------------------------------------------------------------------------------------------ The mound


def hill(x, z):
    """The layer of the grass."""
    side = min(x, 40 - x) * 1.5
    front = 8 + (z - 4) * 0.34 if z >= 4 else 0
    bank = 12 - max(0, z - 30) * (1.5 if x < 7 or x > 33 else 0)
    wave = 0.5 * math.sin(x * 0.7) + 0.4 * math.sin(z * 0.9 + x * 0.3)
    return max(0, min(12, round(min(side + wave, front, bank))))


for x in range(41):
    for z in range(41):
        high = hill(x, z)
        if z < 5:                                                 # The banks run out on both sides of the slit
            high = max(0, round(min(min(x, 40 - x) * 1.3, 8) - (5 - z) * 1.8)) if x < 8 or x > 32 else 0
        if z > 35 and 7 <= x <= 33:
            high = 0
        if high:
            d.box(x, 0, z, x, high - 1, z, "dirt")
        d.set(x, high, z, "grass")

# The concrete inside it
d.box(W - 2, -10, N - 1, E + 2, 9, 35, "foundation")
d.box(W - 1, 10, 19, E + 1, 11, 35, "foundation")
d.box(W - 2, -6, 5, E + 2, 7, 8, "foundation")
for x in range(W - 2, E + 3):                                     # Turf on top again
    for z in range(5, 35):
        for y in range(8, 13):
            if y > max(hill(x, z), 7) and not (y <= 11 and z >= 19):
                d.blocks.pop((x, y, z), None)
        top = max(hill(x, z), 8)
        if W - 2 < x < E + 2 and z >= 19:
            top = 12 + (math.hypot((x - 20) / 1.6, z - 26) < 5.5)
        d.set(x, top, z, "grass")
        for y in range(top - 1, 7, -1):
            if d.get(x, y, z) is not None:
                break
            d.set(x, y, z, "dirt")
d.dig(W, -4, N, E, 7, S)
d.box(W, 8, 19, E, 9, S, "air")

# ------------------------------------------------------------------------------------------------ The slit

for z in range(5, 9):
    grow = 8 - z                                                  # It opens outwards
    d.box(12 - grow, 3, z, 28 + grow, 5, z, "air")
    d.box(12 - grow, 2, z, 28 + grow, 2, z, slab("trim") if z < 8 else "trim")
    d.box(12 - grow, 6, z, 28 + grow, 6, z, "trim")
d.box(12, 3, 8, 28, 5, 8, lambda x, y, z: GREY if x in (16, 20, 24) else "light_gray_stained_glass")
d.box(8, 7, 3, 32, 7, 8, "trim")                                  # An eyebrow of concrete
d.box(7, 6, 3, 33, 6, 4, "trim")
d.box(7, 8, 3, 33, 8, 4, slab("trim"))
for x in (7, 33):
    d.box(x, 1, 3, x, 6, 5, "foundation")
    d.box(x, 1, 2, x, 3, 2, "foundation")
    d.set(x, 4, 2, stairs("trim", "south"))
for x in (10, 15, 20, 25, 30):
    d.set(x, 6, 4, LAMP)
for x in range(8, 33):                                            # Ribs under the slit
    if x % 4 == 0 and x < 29:
        d.box(x, 1, 4, x, 1, 4, "foundation")
        d.set(x, 2, 4, stairs("trim", "south"))

# ------------------------------------------------------------------------------------------------ The room

d.walls(W - 1, -4, N - 1, E + 1, 7, S + 1, lambda x, y, z: None if z == 8 and y > 1 else WHITE if y < 7 else PALE)
d.box(W - 1, 8, 19, W - 1, 9, S, WHITE)
d.box(E + 1, 8, 19, E + 1, 9, S, WHITE)
d.box(W, 8, N, E, 8, 18, PALE)
d.box(W, 10, 19, E, 10, S, PALE)
d.box(W, 9, 18, E, 9, 18, PALE)
for x in (W - 1, E + 1):
    d.box(x, -4, N, x, -1, S, "dark_oak_planks")
    d.box(x, 0, N, x, 0, S, ORANGE)
TIERS = ((9, 13, -5), (14, 17, -4), (18, 21, -3), (22, 25, -2), (26, 26, -1), (27, 27, 0))
for z1, z2, y in TIERS:
    d.box(W, -5, z1, E, y, z2, lambda x, yy, z: "gray_wool" if yy == y and 11 < x < 29 and y < -1 else STEEL if yy == y else "foundation")
    if y > -5:
        d.box(W, y, z1 - 1, W + 1, y, z1 - 1, stairs("polished_andesite", "south"))
        d.box(E - 1, y, z1 - 1, E, y, z1 - 1, stairs("polished_andesite", "south"))
        d.box(W + 2, y, z1, E - 2, y, z1, STEEL)
d.box(W + 3, -5, 10, E - 3, -5, 12, "light_gray_wool")
for row, (z1, z2, y) in enumerate(TIERS[1:4]):
    for x in range(12, 29):
        if x == 16 and row != 1 or x == 24 and row != 1:
            continue
        pen.console(x, y + 1, z1 + 2, "north", x + row * 4, chair=(None if x % 2 else "orange" if row == 1 and x == 20 else "grey"))
    for x in (11, 29):
        d.box(x, y + 1, z1, x, y + 1, z1 + 1, WHITE)
# The place in the middle, from which it was done
for x in (19, 20, 21):
    d.set(x, -2, 19, ORANGE)
d.set(20, -1, 19, lever("south"))
d.set(19, -1, 19, button("south", material="polished_blackstone"))
d.set(21, -1, 19, button("south", material="polished_blackstone"))
d.set(20, -1, 18, LAMP)
d.mark(20, -1, 19, "switch", "north", 0)
# What was left on the desks
for x, y, z, thing in ((14, -2, 15, "flower_pot"), (22, -2, 15, "white_carpet"), (26, -1, 19, "flower_pot"), (13, -1, 19, "white_carpet"), (18, 0, 23, "potted_cactus"),
                       (27, 0, 23, "flower_pot"), (20, 0, 23, "orange_carpet")):
    d.set(x, y, z, thing)
d.set(23, -1, 24, "orange_carpet")                                # A jacket on the floor


def map_block(i, y):
    """Coast, sea, and the line that they flew."""
    coast = 4 + round(1.6 * math.sin(y * 1.1 + 1))
    path = round(-3 + (i - 2) * 0.62 - (i - 2) ** 2 * 0.015)
    if i == 3 and y == -3:
        return LAMP
    if i > 3 and y == path and i % 2 == 0:
        return ORANGE
    return "green_terracotta" if i < coast - 1 else "yellow_terracotta" if i < coast else "light_blue_terracotta" if i == coast else "blue_terracotta"


d.box(13, -4, 8, 27, 2, 8, lambda x, y, z: GREY if x in (13, 27) or y == 2 else map_block(x - 14, y))
back = lambda a, y, out, block: d.set(a, y, 8 + out, block)


def small_clock(put, a, y, hour, minute):
    """Five wide."""
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                put(a + i, y + j, 0, GREY if max(abs(i), abs(j)) == 2 else WHITE)
    put(a, y, 0, BLACK)
    for n, block in ((hour, ORANGE), (minute, BLACK)):
        i, j = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)][n % 8]
        put(a + i, y + j, 0, block)


small_clock(back, 10, -1, 1, 6)
left = lambda a, y, out, block: d.set(W - 1 + out, y, -a, block)      # Seen from inside, along runs from left to right
right = lambda a, y, out, block: d.set(E + 1 - out, y, a, block)
pen.clock(left, -24, 1, 7, 3)
pen.clock(left, -16, 1, 2, 5)
pen.clock(right, 10, 1, 3, 0)
pen.clock(right, 18, 1, 6, 1)
for z in (12, 16):
    for x in (13, 20, 27):
        d.set(x, 8, z, LAMP)
for z in (21, 24):
    for x in (11, 16, 24, 29):
        d.set(x, 10, z, LAMP)
d.box(10, -4, 9, 11, -4, 9, "air")
d.set(E, -4, 13, "cauldron")
d.set(W, -4, 9, "potted_fern")
d.loot(W, -4, 10, "office", "east")

# The balcony
d.box(W, 5, 24, E, 5, S, "floor")
d.box(W, 5, 24, E, 5, 24, ORANGE)
pen.rail(W, 6, 24, E, 24)
for x in (14, 20, 26):
    d.box(x, 1, 27, x, 4, 27, PALE)
    d.set(x, 4, 25, LAMP)
for x in (11, 13, 16, 18, 22, 24, 27, 29):
    pen.chair(x, 6, 26, "north", "dark_oak")
d.set(20, 6, 25, "andesite_wall")
d.set(20, 7, 25, "lightning_rod[facing=north]")

# ------------------------------------------------------------------------------------------------ The rooms in the south

for y0, high in ((0, 4), (5, 10)):
    d.dig(W, y0 + 1, 29, E, high, 34)
    d.box(W, y0, 29, E, y0, 34, "floor")
d.box(W, 11, 29, E, 11, 34, PALE)
d.box(W, 10, 29, E, 10, 34, PALE)
d.box(W - 1, 1, 29, W - 1, 9, 34, WHITE)
d.box(E + 1, 1, 29, E + 1, 9, 34, WHITE)
d.box(W, 1, 28, E, 9, 28, WHITE)
for x in (16, 24):
    d.box(x, 1, 29, x, 9, 34, WHITE)
d.box(17, 0, 28, 23, 0, 35, STEEL)
d.box(W, 0, 29, 15, 0, 34, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "orange_terracotta")
# The front
d.box(7, 1, 35, 33, 11, 35, "wall")
d.box(7, 1, 35, 33, 1, 35, "foundation")
d.box(7, 12, 34, 33, 12, 35, "trim")
d.box(8, 13, 35, 32, 13, 35, "trim_wall")
for x in (7, 15, 16, 24, 25, 33):
    d.box(x, 1, 36, x, 11, 36, "accent")
    d.set(x, 1, 36, "foundation")
    d.set(x, 12, 36, stairs("trim", "north"))
d.box(8, 12, 36, 32, 12, 36, lambda x, y, z: None if d.get(x, y, z) else stairs("trim", "north", top=True))
for x1, x2 in ((9, 14), (26, 31)):
    for y in (2, 7):
        d.box(x1, y, 35, x2, y + 1, 35, "glass_pane")
        d.box(x1, y - 1, 36, x2, y - 1, 36, slab("trim", top=True))
        d.box(x1, y + 2, 35, x2, y + 2, 35, "trim")
d.box(18, 7, 35, 22, 8, 35, "glass_pane")
d.box(18, 6, 36, 22, 6, 36, slab("trim", top=True))
d.clear(19, 1, 35, 21, 3, 35)
d.door(19, 1, 35, "north", hinge="left", open=True)
d.door(21, 1, 35, "north", hinge="right")
d.box(19, 3, 35, 21, 3, 35, "glass_pane")
d.box(17, 4, 36, 23, 4, 38, "trim")
d.box(17, 5, 36, 23, 5, 38, slab("trim"))
for x in (17, 23):
    d.box(x, 1, 38, x, 3, 38, "trim_wall")
d.set(20, 3, 37, LAMP)
d.box(0, 1, 38, 6, 1, 38, "foundation")                            # The company's sign on a board beside the bank
pen.sign(pen.face("south", 38), 0, 2, 7, 9, panel=WHITE, margin=0)
d.box(0, 11, 38, 6, 11, 38, slab("trim"))
for x in (7, 15, 16, 24, 25, 33):                                 # Thick at the foot, as such walls are
    d.box(x, 1, 37, x, 6, 37, lambda x, y, z: "foundation" if y < 3 else "accent")
    d.set(x, 7, 37, stairs("trim", "north"))

# Entrance
for x in (19, 20, 21):
    d.clear(x, 1, 28, x, 3, 28)
d.door(19, 1, 28, "north", "iron", hinge="left", open=True)
d.door(21, 1, 28, "north", "iron", hinge="right", open=True)
d.box(18, 1, 28, 18, 4, 28, ORANGE)
d.box(22, 1, 28, 22, 4, 28, ORANGE)
d.box(18, 4, 28, 22, 4, 28, ORANGE)
d.set(20, 4, 31, LAMP)
pen.flight(17, 1, 34, "north", 5)
d.box(18, 1, 30, 18, 2, 32, BARS)
pen.rail(18, 6, 30, 18, 34)
d.box(23, -8, 34, 23, 0, 34, "ladder[facing=north]")
d.set(23, 1, 33, BARS)
d.set(23, 1, 32, "spruce_slab[type=bottom]")
d.set(23, 1, 31, "spruce_slab[type=bottom]")
for z in (30, 31, 32):
    d.set(23, 3, z, "tripwire_hook[facing=west,attached=false,powered=false]")

# Kitchen: one pan for everybody
d.clear(16, 1, 29, 16, 2, 29)
d.door(16, 1, 29, "west", "birch", open=True)
d.box(10, 1, 31, 14, 1, 33, lambda x, y, z: "blast_furnace[facing=north,lit=false]" if z == 31 and x in (11, 13) else "bricks")
pen.disc(12, 2, 32, 1.5, 2, "polished_blackstone")
for a, b, side in ((10, 31, "west"), (10, 32, "west"), (10, 33, "west"), (14, 31, "east"), (14, 32, "east"), (14, 33, "east")):
    d.set(a, 2, b, f"iron_trapdoor[facing={'east' if side == 'west' else 'west'},half=bottom,open=true]")
d.box(11, 2, 30, 13, 2, 30, "air")
for x in (11, 12, 13):
    for z in (31, 32, 33):
        d.set(x, 3, z, "yellow_carpet" if (x, z) in ((12, 32),) else "white_carpet")
d.set(13, 3, 33, "air")
d.box(15, 2, 32, 15, 2, 32, "stripped_spruce_log[axis=x]")
d.box(15, 1, 32, 15, 1, 32, "barrel[facing=up]")
d.set(15, 1, 34, "water_cauldron[level=1]")
d.box(9, 1, 34, 9, 2, 34, "barrel[facing=east]")
d.loot(9, 1, 30, "kitchen", "east")
d.set(12, 4, 30, LAMP)
d.box(9, 3, 31, 9, 3, 33, "spruce_slab[type=top]")
d.set(9, 4, 31, "flower_pot")
d.set(9, 4, 33, "flower_pot")

# Mess room, with the board on which they bet
d.clear(24, 1, 30, 24, 2, 30)
d.door(24, 1, 30, "east", "birch")
for i in range(6):                                                # Names down, days across; the counters are still in their places
    for j in range(3):
        d.set(26 + i, 2 + j, 28, [BLACK, GREY][(i + j) % 2])
for i, j, colour in ((0, 2, "birch"), (1, 0, "stone"), (2, 1, "cherry"), (3, 2, "birch"), (3, 0, "warped"), (4, 1, "crimson"), (4, 2, "stone")):
    d.set(26 + i, 2 + j, 29, button("south", "wall", colour))
d.box(25, 1, 28, 25, 4, 28, ORANGE)
pen.table(27, 1, 32, 29, 32, top="birch_slab", thing="flower_pot")
d.set(29, 2, 32, "white_carpet")
d.set(28, 2, 32, "orange_carpet")
for x in (27, 28, 29):
    pen.chair(x, 1, 33, "north", "birch")
    if x != 28:
        pen.chair(x, 1, 31, "south", "birch")
d.box(31, 1, 29, 31, 1, 33, stairs("waxed_cut_copper", "east"))
d.set(31, 1, 34, "jukebox")
d.set(25, 1, 34, "barrel[facing=up]")
d.set(25, 2, 34, "potted_red_tulip")
d.set(28, 4, 31, LAMP)

# Journalists
d.box(W, 5, 29, 15, 5, 34, "orange_terracotta")
d.clear(16, 6, 30, 16, 7, 30)
d.door(16, 6, 30, "west", "birch", open=True)
d.clear(W + 1, 6, 28, 14, 8, 28)
d.box(W + 1, 6, 28, 14, 8, 28, "glass_pane")
d.clear(13, 6, 28, 13, 7, 28)
d.door(13, 6, 28, "north", "birch")
for z in range(29, 35):                                           # A row of telephones, one of them off the hook
    d.set(W, 6, z, "dark_oak_planks")
    if z % 2:
        d.set(W - 1, 7, z, GREY)
        d.set(W, 7, z, "tripwire_hook[facing=east,attached=false,powered=false]" if z != 31 else "black_carpet")
    else:
        d.set(W, 7, z, "dark_oak_trapdoor[facing=north,half=bottom,open=true]")
    if z % 2:
        d.set(W + 1, 6, z, stairs("dark_oak", "east"))
d.set(W + 1, 7, 31, "air")
pen.table(12, 6, 33, 14, 33, top="dark_oak_slab", thing="white_carpet")
d.set(13, 7, 33, "white_carpet")
d.set(14, 7, 33, "flower_pot")
pen.chair(12, 6, 32, "south", "dark_oak")
pen.chair(14, 6, 32, "south", "dark_oak")
d.set(12, 9, 31, LAMP)
d.loot(15, 6, 34, "books", "west")
# Landing above the entrance, the ladder to the lookout
d.clear(20, 6, 28, 20, 7, 28)
d.door(20, 6, 28, "north", "birch", open=True)
d.box(22, 6, 34, 22, 6, 34, "barrel[facing=up]")
d.box(19, 6, 34, 21, 6, 34, stairs("waxed_cut_copper", "south"))
d.set(20, 9, 32, LAMP)
# Bunks for those who waited through the night
d.clear(24, 6, 32, 24, 7, 32)
d.door(24, 6, 32, "east", "birch")
for z in (30, 33):
    d.bed(30, 6, z, "east", "orange")
d.bed(27, 6, 29, "east", "white")
d.set(26, 6, 29, "barrel[facing=up]")
d.set(26, 7, 29, "flower_pot")
d.set(26, 6, 34, "cauldron")
d.loot(28, 6, 34, "home", "north")
d.set(31, 6, 31, "barrel[facing=up]")
d.set(31, 7, 31, "white_candle[candles=2,lit=false]")
d.set(28, 9, 31, LAMP)

# ------------------------------------------------------------------------------------------------ The cellar

d.dig(W, -8, N, E, -6, 34)
d.box(W, -9, N, E, -9, 34, STEEL)
d.walls(W - 1, -8, N - 1, E + 1, -6, 35, PALE)
d.box(W, -5, 27, E, -5, 34, "foundation")
for x in (13, 20, 27):
    for z in (14, 20, 26):
        d.box(x, -8, z, x, -6, z, "foundation")
for z in (11, 17, 23, 30):
    d.set(16, -6, z, LAMP)
    d.set(25, -6, z, LAMP)
for z in range(12, 30):                                           # Cables, from the racks to the pit
    d.set(15, -6, z, GREY)
    d.set(26, -6, z, "orange_wool" if z % 5 else GREY)
for z in range(13, 29, 2):
    for x in (W, E):
        d.box(x, -8, z, x, -6, z, PALE if z % 4 else GREY)
        d.set(x, -7, z, "observer[facing=east]" if x == W and z % 4 else "observer[facing=west]" if z % 4 else LAMP)
for x in (18, 22):
    for z in range(15, 25, 3):
        d.box(x, -8, z, x, -7, z, "waxed_copper_block" if z != 21 else ORANGE)
d.box(18, -8, 30, 21, -8, 32, GREY)                               # The generator
d.box(18, -7, 30, 21, -7, 32, lambda x, y, z: ORANGE if x < 20 else STEEL)
d.box(19, -6, 31, 19, -6, 31, GREY)
d.set(22, -8, 31, lever("east", "wall"))
d.box(W, -8, 31, W + 1, -8, 33, "orange_wool")                    # Somebody stayed down here after the last day
d.bed(W, -8, 34, "east", "brown")
d.box(W, -8, 33, W + 2, -8, 33, "air")
d.box(W, -8, 30, W, -7, 31, "barrel[facing=east]")
d.box(W + 1, -8, 31, W + 1, -8, 31, "air")
d.set(W + 3, -8, 34, "white_candle[candles=1,lit=false]")
d.loot(W + 4, -8, 34, "treasure", "north")
d.box(W, -8, 29, W + 4, -6, 29, "spruce_planks")
d.box(W + 5, -8, 29, W + 5, -6, 31, "spruce_planks")
d.box(W + 5, -6, 32, W + 5, -6, 34, "spruce_planks")
d.box(28, -8, N, 28, -5, N, "ladder[facing=south]")
d.box(28, -8, N - 1, 28, -5, N - 1, PALE)
d.set(27, -4, N, BARS)
d.set(29, -4, N, "air")

# ------------------------------------------------------------------------------------------------ The way to the pad

d.dig(30, -4, 3, 31, 0, 8)
d.clear(30, -4, 8, 31, -2, 8)
d.box(29, -5, 2, 32, 1, 7, lambda x, y, z: None if x in (30, 31) else "foundation")
d.box(30, -4, 8, 31, -2, 8, "air")
pen.flight(30, -4, 7, "north", 5, width=2)
d.box(30, -4, 7, 31, -4, 7, stairs("polished_andesite", "north"))
for x in (29, 32):
    d.box(x, 1, 2, x, 2, 4, "foundation")
d.box(30, 2, 5, 31, 2, 5, "trim")
d.box(30, 3, 3, 31, 3, 4, "air")
d.set(29, 3, 2, LAMP)
d.box(30, 0, 1, 31, 0, 2, "paving")
d.box(18, 0, 0, 31, 0, 1, "paving")
d.box(18, 0, 0, 22, 0, 2, "paving")
d.mark(20, 1, 0, "path", "north")
for x in (17, 23):
    d.set(x, 1, 1, "trim_wall")
    d.set(x, 2, 1, LAMP)
for x in (10, 14):                                                # Measuring posts
    d.box(x, 1, 1, x, 2, 1, "orange_concrete" if x == 10 else WHITE)
    d.set(x, 3, 1, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ On the roof

d.box(22, 6, 29, 22, 12, 29, "ladder[facing=south]")
d.walls(20, 12, 28, 24, 14, 32, "wall")                           # The lookout, with the end of a periscope
d.box(21, 13, 29, 23, 14, 31, "air")
d.box(21, 12, 30, 23, 12, 31, "floor")
d.box(21, 12, 29, 21, 12, 29, "floor")
d.box(23, 12, 29, 23, 12, 29, "floor")
d.box(20, 14, 28, 24, 14, 32, lambda x, y, z: "air" if 20 < x < 24 and 28 < z < 32 else "trim" if (x in (20, 24)) and z in (28, 32) else "glass_pane")
d.box(20, 15, 28, 24, 15, 32, "trim")
d.box(19, 16, 27, 25, 16, 33, slab("trim"))
d.box(21, 13, 32, 21, 14, 32, "air")
d.door(21, 13, 32, "north")
d.set(23, 13, 29, lever("north"))
d.set(23, 13, 31, stairs("waxed_cut_copper", "south"))
d.box(22, 16, 30, 22, 19, 30, "andesite_wall")
d.set(22, 20, 30, LAMP)
d.box(12, 13, 30, 12, 18, 30, "iron_bars")                        # Mast and dish
d.set(12, 19, 30, LAMP)
d.box(11, 16, 30, 13, 16, 30, "iron_bars")
d.set(12, 13, 30, GREY)
d.set(28, 13, 31, GREY)
d.set(28, 14, 31, "andesite_wall")
for x in range(24, 33):
    for y in range(13, 21):
        r = math.hypot(x - 28, y - 16.5)
        if r < 3.6:
            d.set(x, y, 30 if r < 1.6 else 29 if r < 2.9 else 28, WHITE)
d.set(28, 15, 31, "andesite_wall")
d.set(28, 16, 31, GREY)
d.box(28, 16, 28, 28, 16, 29, "iron_bars")
d.set(28, 16, 27, ORANGE)
for x, z in ((18, 17), (26, 17), (13, 13)):                       # Air for the room below
    y = max(at for at in range(15) if d.get(x, at, z)) + 1
    d.box(x, y, z, x, y + 1, z, WHITE)
    d.box(x - 1, y + 2, z, x + 1, y + 2, z, slab(QUARTZ))
# Behind the lookout, where the wind does not reach: a blanket, vegetables in rows, washing on a line
ground = lambda x, z: max(at for at in range(15) if (d.get(x, at, z) or "").startswith(("grass", "farm")))
for x, z, thing in ((16, 26, "orange_carpet"), (17, 26, "orange_carpet"), (16, 27, "orange_carpet"), (17, 27, "orange_carpet"), (18, 26, "flower_pot")):
    d.set(x, ground(x, z) + 1, z, thing)
for x in range(26, 32):
    for z in (21, 23):
        y = ground(x, z)
        d.set(x, y, z, "farmland[moisture=7]")
        d.set(x, y + 1, z, "carrots[age=5]" if z == 21 else "beetroots[age=2]" if x % 2 else "potatoes[age=7]")
for x in (9, 15):
    d.box(x, ground(x, 21) + 1, 21, x, 15, 21, "spruce_fence")
for x in range(10, 15):
    d.set(x, 15, 21, "iron_chain[axis=x]")
for x, colour in ((10, "white"), (12, "orange"), (13, "white")):
    d.set(x, 14, 21, colour + "_wool")

# ------------------------------------------------------------------------------------------------ The yard in the south

d.box(7, 0, 36, 33, 0, 37, "paving")
d.box(17, 0, 36, 23, 0, 40, "paving_2")
d.box(18, 0, 36, 22, 0, 40, "paving")
for x in (9, 11, 13):
    d.set(x, 1, 37, "iron_trapdoor[facing=east,half=bottom,open=true]")
    d.set(x + 1, 1, 37, "andesite_wall")
d.box(25, 1, 37, 26, 1, 37, stairs("wood", "north"))
pen.lamp_post(15, 1, 39, 4, ("east",))
pen.lamp_post(25, 1, 39, 4, ("west",))
d.save()
