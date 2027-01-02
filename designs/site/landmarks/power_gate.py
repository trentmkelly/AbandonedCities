"""The main gate: a broad roof across the road, three rising bars on top of it, and a watch room on a stalk beside it.

  Front    a bus stop with its shelter, a shed full of bicycles
  Line     guardhouse and tower | the road with barrier and sliding gate | the turnstiles. Two fences with a patrol path between them go on both ways
  Behind   a patrol car, flagpoles. The gate is shut. People on foot go through the turnstiles, or through the hole behind the bicycle shed
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, log, slab, stairs
from power_small_kit import BARS, BLACK, BLUE, GLASS, GRATING, GREY, LAMP, PALE, STEEL, WHITE, chain, checker, face, lamp_post, locker, sign, trap, window

d = Design("power_gate", "Power station gate", size=29, world="site", entrance=14)
OUTER, INNER, GATE, BOOM = 17, 11, 17, 21                   # rows: the two fences, the sliding gate, the barrier
LEAVES = "wood_leaves[persistent=true]"

# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 28, 0, 28, "grass")
d.box(9, 0, 0, 19, 0, 28, "trim")
d.box(10, 0, 0, 18, 0, 28, "road")
for z in range(0, 29):
    if z % 4 < 2 and not 11 <= z <= 24:
        d.set(14, 0, z, WHITE)
d.box(10, 0, 23, 13, 0, 23, WHITE), d.box(15, 0, 9, 18, 0, 9, WHITE)
d.box(10, 0, GATE, 18, 0, GATE, STEEL)                      # the rail the gate runs on
for z in (12, 16):
    d.box(0, 0, z, 28, 0, z, lambda x, y, z: "cobbles" if not 10 <= x <= 18 else None)
d.box(0, 0, 13, 8, 0, 15, "gravel"), d.box(20, 0, 13, 28, 0, 15, "gravel")
d.box(0, 0, 21, 8, 0, 28, "paving"), d.box(20, 0, 21, 28, 0, 28, "paving")
d.box(1, 0, 23, 7, 0, 27, "cobbles")
d.box(2, 0, 5, 8, 0, 7, "paving"), d.box(20, 0, 5, 26, 0, 8, "paving"), d.box(1, 0, 1, 7, 0, 4, "road"), d.box(8, 0, 1, 9, 0, 4, "road")

# ------------------------------------------------------------------------------------------------ Fences

def fence(x1, x2, z, lean):
    for x in range(x1, x2 + 1):
        post = x % 3 == 0
        d.box(x, 1, z, x, 4, z, "andesite_wall" if post else BARS)
        d.set(x, 1, z, STEEL if post else BARS)
        d.set(x, 5, z, chain("x"))
        if post:
            d.set(x, 5, z, "andesite_wall")


for z, lean in ((OUTER, 1), (INNER, -1)):
    fence(0, 2, z, lean), fence(27, 28, z, lean)
# someone has been here with a cutter: behind the shed, low down
d.clear(1, 1, OUTER, 1, 2, OUTER), d.set(1, 1, 18, trap("north", open=False))
d.box(0, 1, 18, 0, 1, 20, LEAVES), d.set(2, 1, 19, LEAVES), d.set(2, 1, 18, LEAVES), d.set(0, 2, 18, LEAVES), d.set(0, 1, 21, LEAVES)
d.mark(0, 1, 14, "path", "west"), d.mark(28, 1, 14, "path", "east"), d.mark(14, 1, 0, "road", "north")

# ------------------------------------------------------------------------------------------------ Guardhouse and watch tower

d.box(3, 0, 8, 8, 0, 20, "foundation")
d.box(4, 0, 9, 7, 0, 19, checker("gray_concrete", "light_gray_concrete"))
shell = lambda x1, z1, x2, z2, block: (lambda x, y, z: block(x, y, z) if x in (x1, x2) or z in (z1, z2) else None)
d.box(3, 1, 8, 8, 4, 20, shell(3, 8, 8, 20, lambda x, y, z: "foundation" if y == 1 else "accent" if x in (3, 8) and z in (8, 13, 20) else "wall"))
d.box(2, 5, 7, 9, 5, 21, "trim"), d.box(4, 5, 9, 7, 5, 14, "smooth_stone")
d.box(4, 6, 17, 7, 6, 19, slab("flat_roof") if False else None)
d.box(3, 6, 8, 8, 9, 15, shell(3, 8, 8, 15, lambda x, y, z: "accent" if x in (3, 8) and z in (8, 15) else "wall"))
# the watch room leans out on all sides
d.box(2, 9, 7, 9, 9, 16, lambda x, y, z: None if 3 <= x <= 8 and 8 <= z <= 15 else stairs("trim", "east" if x == 2 else "west" if x == 9 else "south" if z == 7 else "north", True))
d.box(2, 10, 7, 9, 10, 16, "trim"), d.box(4, 10, 9, 7, 10, 14, "smooth_stone"), d.box(3, 10, 8, 8, 10, 15, lambda x, y, z: "smooth_stone")
d.box(2, 11, 7, 9, 13, 16, shell(2, 7, 9, 16, lambda x, y, z: BLUE if y == 11 else STEEL if x in (2, 9) and z in (7, 16) else GLASS if y == 12 or (x + z) % 4 else BARS))
d.box(1, 14, 6, 10, 14, 17, "trim"), d.box(2, 14, 7, 9, 14, 16, "flat_roof"), d.box(3, 14, 8, 8, 14, 15, WHITE)
d.box(1, 15, 6, 10, 15, 17, shell(1, 6, 10, 17, lambda x, y, z: slab("trim")))
for x, z in ((1, 6), (10, 6), (1, 17), (10, 17)):
    d.set(x, 15, z, LAMP)
d.set(5, 15, 9, STEEL), d.set(5, 16, 9, "lightning_rod[facing=up]"), d.set(7, 15, 14, "andesite_wall"), d.set(7, 16, 14, LAMP)

# front windows: the guard sits in a bay that looks up and down the road
d.box(9, 0, 16, 9, 0, 19, "foundation"), d.box(9, 1, 16, 9, 1, 19, "accent"), d.box(9, 2, 16, 9, 3, 19, GLASS), d.box(9, 4, 16, 9, 4, 19, "trim")
d.clear(8, 1, 16, 8, 4, 19), d.box(8, 0, 16, 8, 0, 19, GREY)
d.box(8, 1, 16, 8, 1, 19, stairs("dark_oak", "west", True)), d.set(8, 4, 17, LAMP), d.set(8, 4, 16, "trim"), d.box(8, 4, 18, 8, 4, 19, "trim")
window(d, "south", 20, 4, 4, 2, 3, every=9), window(d, "south", 20, 7, 7, 2, 3, every=9)
window(d, "west", 3, 18, 18, 2, 3, every=9), window(d, "west", 3, 11, 11, 7, 8, every=9), window(d, "north", 8, 4, 4, 2, 3, every=9), window(d, "north", 8, 5, 6, 7, 8, every=9)
d.door(5, 1, 20, "north", "dark_oak"), d.door(6, 1, 8, "south", "dark_oak"), d.door(3, 1, 15, "east", "dark_oak")
d.set(5, 3, 20, LAMP), d.set(6, 3, 8, LAMP)

# lockers | guard room
d.box(4, 1, 14, 7, 4, 14, WHITE), d.clear(6, 1, 14, 6, 2, 14), d.dig(4, 1, 15, 4, 1, 15)
d.flight(4, 1, 9, "south", 5, 1, "polished_andesite", "smooth_stone")
d.set(4, 5, 14, "smooth_stone")
for z in (10, 11, 12, 13):
    locker(d, 7, 1, z, "west", BLUE if z % 2 else WHITE)
d.box(7, 3, 10, 7, 3, 13, slab("smooth_stone")), d.set(7, 1, 9, "water_cauldron[level=2]")
d.box(5, 4, 11, 5, 4, 11, LAMP)
# monitors: a wall of dark panes with a desk in front, where the night was spent
d.box(4, 2, 16, 4, 3, 17, "black_stained_glass"), d.set(4, 1, 16, "black_concrete"), d.set(4, 1, 17, "black_concrete"), d.set(4, 4, 16, "black_concrete"), d.set(4, 4, 17, "black_concrete")
d.set(5, 1, 17, None), d.set(5, 1, 16, stairs("quartz", "east", True)) if False else None
d.box(4, 1, 19, 4, 1, 19, "barrel[facing=up]"), d.set(4, 2, 19, "flower_pot"), d.set(7, 1, 17, stairs("dark_oak", "west")), d.set(6, 1, 18, None)
d.set(8, 2, 16, BLACK), d.set(8, 2, 19, "lever[face=floor,facing=west]"), d.set(8, 2, 18, "flower_pot")
for i, colour in enumerate(("lime", "red", "red", "red", "red", "red", "red", "red")):        # who is in and who has left: one has not
    d.set(4 + i % 4, 3 + i // 4, 14, colour + "_concrete") if not (i % 4 == 2 and i < 4) else None
d.set(6, 3, 14, "red_concrete"), d.set(5, 4, 17, LAMP), d.loot(7, 1, 19, "office", "west")
# upstairs: the break room, with what is kept under lock
d.box(4, 6, 9, 7, 9, 14, None)
d.loot(7, 6, 9, "armory", "south"), d.set(3, 7, 12, "target") if False else None
d.set(5, 6, 9, "furnace[facing=south]"), d.set(6, 6, 9, "barrel[facing=up]"), d.set(6, 7, 9, "flower_pot")
d.set(3, 8, 13, "target"), d.set(5, 9, 12, LAMP)
d.flight(7, 6, 14, "north", 5, 1, "polished_andesite", None)
# the watch room
d.box(3, 11, 15, 6, 11, 15, stairs("dark_oak", "south", True)), d.set(5, 11, 14, stairs("dark_oak", "north")), d.set(3, 12, 15, BLACK), d.set(6, 12, 15, "flower_pot")
d.set(3, 11, 8, "barrel[facing=up]"), d.loot(3, 11, 9, "home", "east"), d.set(8, 11, 15, "jukebox"), d.set(5, 13, 12, None), d.set(4, 14, 12, LAMP), d.set(7, 14, 12, LAMP)
for z in (10, 11, 12, 13, 14):
    d.set(6, 11, z, BARS) if z < 14 else None
d.set(3, 11, 12, "wood_fence"), d.set(3, 12, 12, "lightning_rod[facing=west]")    # a telescope that looks along the fence
# and up through a hatch to the roof
d.box(8, 11, 8, 8, 14, 8, "ladder[facing=west]"), d.box(9, 11, 8, 9, 13, 8, STEEL)
d.set(8, 15, 8, trap("east", open=True, kind="dark_oak"))

# ------------------------------------------------------------------------------------------------ The turnstiles

d.box(20, 0, 9, 26, 0, 20, "foundation"), d.box(21, 0, 10, 25, 0, 19, checker("smooth_stone", "light_blue_terracotta", 1))
d.box(20, 1, 9, 26, 5, 20, shell(20, 9, 26, 20, lambda x, y, z: "foundation" if y == 1 else "accent" if x in (20, 26) and z in (9, 15, 20) else "wall"))
d.box(19, 6, 8, 27, 6, 21, "trim"), d.box(21, 6, 10, 25, 6, 19, "flat_roof")
d.box(22, 6, 11, 24, 6, 18, GLASS), d.box(21, 7, 10, 25, 7, 19, shell(21, 10, 25, 19, lambda x, y, z: WHITE)), d.box(21, 8, 10, 25, 8, 19, lambda x, y, z: slab("smooth_stone"))
d.box(22, 6, 11, 24, 7, 18, "air"), d.clear(22, 6, 11, 24, 7, 18), d.box(22, 8, 11, 24, 8, 18, "glass")
for z in (12, 15, 18):
    d.box(22, 6, z, 24, 6, z, lambda x, y, z: LAMP if x == 23 else STEEL)
for z in (9, 20):
    d.box(21, 1, z, 25, 4, z, lambda x, y, z: BLUE if x in (21, 25) else None), d.clear(22, 1, z, 24, 3, z), d.box(22, 4, z, 24, 4, z, BLUE)
    d.set(22, 1, z, GLASS), d.set(22, 2, z, GLASS), d.set(22, 3, z, GLASS), d.set(24, 3, z, GLASS), d.set(23, 3, z, GLASS)
    d.door(23, 1, z, "north", "dark_oak"), d.door(24, 1, z, "north", "dark_oak", "right")
window(d, "west", 20, 17, 18, 2, 4, every=9), window(d, "west", 20, 11, 13, 2, 4, every=9)
d.clear(26, 1, 14, 26, 3, 14), d.door(26, 1, 14, "west", "dark_oak")
# the row of turnstiles, as high as the room. The right one turns
for z in (14, 15, 16):
    for x in (21, 23, 25):
        d.box(x, 1, z, x, 4, z, BARS) if (x, z) != (25, 14) else None
for x in (21, 23, 25):
    d.box(x, 1, 15, x, 5, 15, BLUE)
d.box(21, 5, 14, 25, 5, 16, lambda x, y, z: WHITE if (x, y, z) != (23, 5, 15) else LAMP)
d.box(22, 1, 15, 22, 4, 15, BARS), d.set(22, 4, 16, BARS)
d.set(24, 4, 15, BARS), d.set(24, 3, 15, BARS), d.set(23, 2, 16, "stone_button[face=wall,facing=south]") if False else None
d.set(25, 2, 17, None)
# the board with the shifts: four crews, one column for each day. The last columns are empty
crews = ["yellow_concrete", BLUE, "lime_concrete", "orange_concrete"]
for i, z in enumerate((18, 17, 16)):
    pass
for i in range(4):
    for row in range(3):
        d.set(26, 4 - row, 13 - i, crews[(i // 2 + row) % 4] if i < 3 else WHITE)
d.box(26, 5, 10, 26, 5, 13, STEEL), d.box(26, 1, 10, 26, 1, 13, STEEL)
d.box(20, 2, 11, 20, 4, 13, "wall"), window(d, "west", 20, 11, 11, 2, 4, every=9)
for z in (12, 13):                                          # a rack for the badges
    for y in (2, 3):
        d.set(21, y, z, "stone_button[face=wall,facing=east]")
d.set(21, 1, 10, "barrel[facing=up]"), d.set(25, 1, 19, "potted_fern"), d.box(21, 1, 17, 21, 1, 19, stairs("wood", "west"))

# ------------------------------------------------------------------------------------------------ The roof over the road

for z in range(12, 22):
    for x in range(8, 21):
        if d.get(x, 7, z) is None:
            d.set(x, 7, z, "trim" if z in (12, 21) else PALE)
d.box(9, 6, 12, 19, 6, 21, lambda x, y, z: LAMP if x in (11, 17) and z in (14, 19) else None)
d.box(8, 8, 12, 20, 8, 21, lambda x, y, z: (WHITE if z == 21 else BLUE if z in (12, 21) or x in (20,) or x == 8 and z > 16 else None))
d.box(9, 8, 13, 19, 8, 20, slab("smooth_stone"))
d.box(14, 0, 13, 14, 0, 22, "trim"), d.box(14, 1, 13, 14, 1, 22, lambda x, y, z: slab("trim") if z != GATE else None)
for z in (14, 20):
    d.box(14, 1, z, 14, 6, z, STEEL)
    for x, s in ((13, "east"), (15, "west")):
        d.set(x, 6, z, stairs("polished_deepslate", s, True))
d.box(20, 7, 13, 20, 7, 20, PALE), d.box(8, 6, 17, 8, 6, 20, "accent"), d.box(20, 7, 12, 20, 7, 21, "trim")
# three rising bars, as large as a house, standing on the roof
d.box(10, 9, 19, 18, 16, 19, WHITE)
for i, h in enumerate((2, 4, 6)):
    d.box(11 + 3 * i - (i > 1) * 0, 10, 20, 12 + 3 * i, 9 + h, 20, BLUE)
for x in (11, 14, 17):                                      # braces behind it
    d.box(x, 9, 18, x, 14, 18, STEEL), d.box(x, 9, 17, x, 11, 17, STEEL), d.set(x, 9, 16, STEEL)
d.box(10, 9, 20, 18, 9, 20, lambda x, y, z: LAMP if x % 2 == 0 else slab("smooth_stone"))

# the barrier: one arm is down, the other is up
d.box(9, 1, BOOM + 1, 9, 2, BOOM + 1, BLUE), d.box(19, 1, BOOM + 1, 19, 2, BOOM + 1, BLUE)
d.set(9, 3, BOOM + 1, LAMP), d.set(19, 3, BOOM + 1, LAMP)
for i in range(4):
    d.set(10 + i, 2, BOOM + 1, slab("quartz" if i % 2 else "dark_prismarine"))
    d.set(18, 2 + i, BOOM + 1, WHITE if i % 2 else BLUE)
d.set(14, 2, BOOM + 1, "andesite_wall"), d.set(14, 1, BOOM + 1, "trim")
# the sliding gate, shut, with a chain round it
for x in range(10, 19):
    for y in range(1, 5):
        d.set(x, y, GATE, BLUE if y in (1, 4) or x in (10, 14, 18) else BARS)
d.set(14, 2, GATE + 1, None)
d.set(9, 1, GATE + 1, None), d.box(19, 1, GATE, 19, 5, GATE, STEEL), d.set(13, 3, GATE, WHITE), d.set(15, 3, GATE, WHITE)
d.box(9, 1, GATE, 9, 1, GATE, "accent")
d.box(19, 1, INNER, 19, 5, INNER, "andesite_wall"), d.box(9, 1, INNER, 9, 4, INNER, "andesite_wall"), d.set(19, 1, INNER, STEEL), d.set(9, 1, INNER, STEEL)
d.box(19, 1, 18, 19, 1, 20, None)

# ------------------------------------------------------------------------------------------------ The bus stop

d.box(21, 1, 24, 27, 3, 24, GLASS), d.box(21, 1, 24, 21, 3, 26, GLASS), d.box(27, 1, 24, 27, 3, 26, GLASS)
for x, z in ((21, 24), (27, 24), (24, 24), (21, 26), (27, 26)):
    d.box(x, 1, z, x, 3, z, BLUE)
d.box(20, 4, 23, 28, 4, 27, slab("roof") if False else lambda x, y, z: "trim" if x in (20, 28) or z in (23, 27) else WHITE)
d.set(24, 4, 25, LAMP)
d.box(22, 1, 25, 25, 1, 25, stairs("wood", "north")), d.set(26, 1, 25, "composter")
d.set(23, 2, 25, "light_blue_carpet") if False else None
d.box(20, 1, 28, 20, 3, 28, "andesite_wall"), d.set(20, 4, 28, BLUE), d.set(20, 5, 28, WHITE), d.set(20, 1, 28, STEEL)
d.box(21, 0, 28, 27, 0, 28, "yellow_terracotta")

# ------------------------------------------------------------------------------------------------ The bicycle shed, still full

def bicycle(x, z, colour):
    """It leans on the rack with its front wheel to the north."""
    d.set(x, 1, z, "grindstone[face=floor,facing=east]")
    d.set(x, 1, z + 1, colour + "_candle[candles=1]" if False else "iron_chain[axis=z]")
    d.set(x, 1, z + 2, "grindstone[face=floor,facing=east]")


for i, x in enumerate(range(1, 8)):
    if x % 2:
        bicycle(x, 24, "red")
        d.set(x, 2, 24, "lever[face=floor,facing=north]")
        d.set(x, 2, 26, ["red", "", "light_blue", "", "yellow", "", "black"][i] + "_carpet")
d.box(0, 1, 23, 8, 2, 23, lambda x, y, z: BARS), d.box(0, 3, 23, 8, 3, 23, BARS)
for x in (2, 4, 6):                                         # racks between them, and bags somebody left
    d.set(x, 1, 24, trap("east", kind="iron"))
for x in (0, 4, 8):
    d.box(x, 1, 23, x, 3, 23, STEEL)
d.box(0, 4, 22, 8, 4, 27, lambda x, y, z: stairs("roof", "north") if z == 27 else "roof" if z > 22 else stairs("roof", "south"))
d.set(2, 4, 25, LAMP), d.set(6, 4, 25, LAMP)
d.box(0, 1, 27, 0, 3, 27, "wood_fence"), d.box(8, 1, 27, 8, 3, 27, "wood_fence")

# ------------------------------------------------------------------------------------------------ Behind the gate

for x, c in ((22, BLUE), (24, WHITE), (26, BLUE)):          # flagpoles
    d.set(x, 1, 3, "trim"), d.box(x, 2, 3, x, 10, 3, "andesite_wall")
    for y in (8, 9):
        d.set(x, y, 2, (c if y == 9 else c).replace("concrete", "wool")), d.set(x, y, 1, c.replace("concrete", "wool"))
d.box(21, 1, 2, 27, 1, 2, LEAVES), d.box(21, 1, 4, 27, 1, 4, LEAVES), d.box(21, 1, 3, 21, 1, 3, LEAVES), d.set(27, 1, 3, LEAVES), d.set(23, 1, 3, LEAVES), d.set(25, 1, 3, LEAVES)
# the patrol car
d.box(2, 1, 2, 6, 1, 3, WHITE), d.box(2, 1, 2, 2, 1, 3, BLUE), d.box(6, 1, 2, 6, 1, 3, stairs("quartz", "west"))
for x in (3, 5):
    d.set(x, 1, 4, trap("south", kind="dark_oak")), d.set(x, 1, 1, trap("north", kind="dark_oak"))
d.box(3, 2, 2, 5, 2, 3, "black_stained_glass"), d.set(5, 2, 2, stairs("quartz", "west")), d.set(5, 2, 3, stairs("quartz", "west"))
d.box(3, 3, 2, 4, 3, 3, slab("quartz")), d.set(4, 3, 2, slab("dark_prismarine"))
d.box(0, 1, 0, 0, 1, 9, LEAVES), d.box(28, 1, 0, 28, 1, 9, LEAVES)
lamp_post(d, 8, 2, 5, "east"), lamp_post(d, 20, 7, 5, "west"), lamp_post(d, 9, 27, 5, "east"), lamp_post(d, 19, 27, 5, "west")
d.save()
