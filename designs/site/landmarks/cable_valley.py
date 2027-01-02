"""The valley station of the ropeway, at the end of the road: a chalet whose roof sweeps up towards the mountain like a ski jump.

  South    ticket hall with a model of the mountain | waiting room in the west wing | cafe with its stove in the east wing
  Middle   the counterweight pit, 20 deep, under the two wheels that the ropes turn down over
  North    boarding hall on layer 4, open to the mountain, one cabin in the western dock, the eastern one empty
  Below    workshop under the platforms, with doors to the docks | garage for sledges | first-aid room
  Bottom   buffers, and the den of the man who greased the weights
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable_kit import *
from kit import Design, log

d = Design("cable_valley", "Valley station", size=37, world="site")
M, ROPES, ROPE, FLOOR = 18, (15, 21), 14, 4
DEEP = -20


def crest(z):
    return 23.5 - 0.27 * z if z < 26 else 16.5


def roof(x, z):
    return crest(z) - 0.4 * abs(x - M)


def raise_wall(x, y, z, block, height=roof):
    for up in range(y, under(height, x, z) + 1):
        d.set(x, up, z, block)


def skin(x, y, z):
    """The central walls: stone below, boards above."""
    return "foundation" if y <= 1 else "wall" if y <= 8 else "trim" if y == 9 else "wood"


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 36, 0, 36, "paving_2")
d.box(8, 0, 34, 28, 0, 36, "paving")
d.box(0, 0, 0, 5, 0, 8, "grass")
d.box(6, 0, 0, 30, 0, 3, "cobbles")
d.box(30, 0, 0, 36, 0, 3, "cobbles")
d.box(7, 0, 1, 29, 0, 34, "smooth_stone")

# ------------------------------------------------------------------------------------------------ The central hall

for z in range(1, 35):
    for x in (7, 29):
        raise_wall(x, 1, z, skin)
for x in range(8, 29):
    raise_wall(x, 1, 34, skin)
    raise_wall(x, 9, 27, lambda x, y, z: "trim" if y == 9 else "wood")        # Between ticket hall and pit
for z in (1, 5, 9, 13, 17, 21, 25, 33):                                # Posts that carry the eaves
    for x, way in ((6, "east"), (30, "west")):
        top = under(roof, x, z)
        for y in range(1, top + 1):
            d.set(x, y, z, "foundation" if y < 3 else "trim" if y in (3, 9) else "accent" if y < 9 else log("wood_beam"))
        out = x - 1 if x == 6 else x + 1
        d.set(out, under(roof, out, z), z, stairs("wood", way, top=True))

# The platform, its docks, and what is below it
d.box(8, FLOOR, 1, 28, FLOOR, 18, lambda x, y, z: RED if x in (12, 24) and z < 12 or z == 12 and 12 <= x <= 24 and x != 18 else "smooth_stone" if (x + z) % 2 else PALE)
d.box(8, 1, 1, 12, 3, 1, "foundation")
d.box(24, 1, 1, 28, 3, 1, "foundation")
d.box(12, 1, 1, 12, 3, 12, "foundation")
d.box(24, 1, 1, 24, 3, 12, "foundation")
d.box(18, 1, 1, 18, 3, 12, "foundation")
d.box(12, 1, 12, 24, 3, 12, "foundation")
d.box(18, FLOOR, 1, 18, FLOOR, 11, STEEL)
for x in ROPES:                                                     # Docks are open down to the ground
    d.clear(x - 2, 1, 1, x + 2, FLOOR, 11)
    d.box(x - 2, 0, 1, x + 2, 0, 11, lambda x, y, z: "gray_concrete" if z % 3 else "stone_bricks")
    for dx in (-2, 2):                                              # Buffers
        d.set(x + dx, 3, 11, "hay_block[axis=z]")
        d.set(x + dx, 2, 11, stairs("polished_deepslate", "south", top=True))
    d.door(x, 1, 12, "south", open=True)
    d.set(x, 3, 11, LAMP)
d.box(8, 1, 18, 28, 3, 18, "foundation")
for x in (8, 9, 27, 28):
    d.clear(x, 1, 18, x, 3, 18)
for z in (1, 11):                                                   # Gates at the ends of the platforms
    for x in (8, 9, 10, 11, 12, 24, 25, 26, 27, 28):
        if z == 1:
            d.set(x, FLOOR + 1, z, BARS)
d.set(18, FLOOR + 1, 1, LAMP)
for z in (1, 2, 3, 7, 8, 9, 10, 11):                                # The empty dock is railed off, but for its gate
    d.set(24, FLOOR + 1, z, BARS)
d.box(19, FLOOR + 1, 12, 23, FLOOR + 1, 12, BARS)

# The mouth: a gable of red boards, with the company's mountain over the ropes
for x in range(5, 32):
    low = max(under(roof, x, 1) - 1, 1)
    for y in range(17, under(roof, x, 1) + 1):
        d.set(x, y, 1, RED) if 8 <= x <= 28 else None
for x in (7, 8, 28, 29):
    for y in range(1, under(roof, x, 1) + 1):
        d.set(x, y, 1, "foundation" if y < 4 else CREAM if (y // 2) % 2 else RED)
d.box(9, 16, 1, 27, 16, 1, CREAM)
d.set(9, 15, 1, stairs("smooth_sandstone", "west", top=True))
d.set(27, 15, 1, stairs("smooth_sandstone", "east", top=True))


def below(put, plane):
    """The same pen, but it stops at the roof."""
    return lambda a, y, out, block: put(a, y, out, block) if y <= under(roof, a, plane) else None


peaks(below(pen(d, "north", 1), 1), 13, 17, flip=True)
for x in (11, 18, 25):
    d.set(x, 15, 1, LAMP)

# Roof
sheet(d, 4, 32, 0, 36, roof)
sheet(d, 4, 32, 0, 0, roof, "mangrove", 4, "mangrove_planks")
sheet(d, 4, 32, 36, 36, roof, "wood", 3)
for z in range(4, 34, 4):                                           # Trusses
    for x in range(8, 29):
        y = under(roof, x, z)
        if d.get(x, y, z) is None or "roof" in d.get(x, y, z):
            d.set(x, y, z, "wood")
    if z != 20 and z != 16:
        y = under(roof, 8, z) - 1
        d.box(8, y, z, 28, y, z, log("wood_beam", "x"))
        for x in (M - 4, M, M + 4):
            d.box(x, y + 1, z, x, under(roof, x, z), z, log("wood_beam"))
        for x in (11, 25):
            d.set(x, y - 1, z, LAMP)
for z in (10, 30):                                                  # Vents on the ridge
    top = math.ceil(crest(z))
    d.box(M - 1, top - 1, z - 1, M + 1, top + 1, z + 1, lambda x, y, z: "wood" if y <= top else slab("roof"))

# Windows high in the side walls
for z1, z2 in ((2, 4), (6, 8), (10, 12), (14, 16), (18, 20), (22, 24), (26, 28), (30, 32)):
    for side, plane in (("west", 7), ("east", 29)):
        top = min(14, under(roof, plane, z2) - 1)
        window(d, side, plane, z1, z2, 11, top, sill="trim" if z1 > 8 else "trim")
        if z2 < 9:
            if side == "west":
                window(d, side, plane, z1, z2, 6, 8)

# ------------------------------------------------------------------------------------------------ Ropes, wheels, weights

d.box(8, 11, 18, 28, 11, 18, rod("x"))
for x in (9, 12, 18, 24, 27):
    d.box(x, FLOOR + 1, 18, x, 12, 18, STEEL if x == 18 else RED)
    for s, way in ((-1, "south"), (1, "north")):
        d.set(x, FLOOR + 1, 18 + s, stairs("polished_deepslate", way) if s < 0 else None)
d.box(9, 12, 18, 27, 12, 18, lambda x, y, z: None if x in ROPES else RED)
for n, x in enumerate(ROPES):
    sheave(d, x, 11, 18, 3)
    d.box(x, ROPE, 0, x, ROPE, 17, chain("z"))
    d.mark(x, ROPE, 0, "cable", "north", n)
d.box(11, DEEP, 19, 25, DEEP, 25, lambda x, y, z: "gravel" if (x * 7 + z * 3) % 5 == 0 else "smooth_stone")
d.box(11, DEEP - 1, 19, 25, DEEP - 1, 25, "stone")
d.walls(10, DEEP, 18, 26, 0, 26, lambda x, y, z: "trim" if y in (0, -7, -14) else "foundation" if (x - 10) % 4 == 0 and z in (18, 26) or (z - 18) % 4 == 0 and x in (10, 26) else "cobbles")
d.dig(11, DEEP + 1, 19, 25, 0, 25)
d.box(11, 0, 25, 11, 0, 25, "smooth_stone")
for x in range(11, 26):
    d.set(x, 1, 19, BARS if x not in range(13, 18) else None)
for x in range(12, 26):
    d.set(x, 1, 26, BARS)
for z in range(19, 25):
    d.set(10, 1, z, BARS)
    d.set(26, 1, z, BARS)
d.set(26, 1, 25, BARS)
d.set(10, 1, 19, LAMP)
d.set(26, 1, 19, LAMP)
d.set(26, 1, 26, LAMP)
for x, y in ((15, -3), (21, -17)):                                   # One is up because its cabin is down here
    weight(d, x - 2, y, 20, x + 2, y + 6, 22)
    d.box(x, y + 7, 21, x, 10, 21, chain())
    d.set(x, y + 7, 21, STEEL)
    for dx in (-3, 3) if x == 15 else (3,):                          # Guide rails
        d.box(x + dx if x + dx != 24 else 24, DEEP + 1, 19, x + dx, 0, 19, rod("y"))
    d.box(x - 1, DEEP + 1, 21, x + 1, DEEP + 1, 21, log("spruce_log", "x"))
steps(d, 22, -10, 25, "west", 11)
d.box(23, -11, 24, 25, -11, 25, "smooth_stone")
steps(d, 14, DEEP + 1, 24, "east", 9)
for i in range(11):
    d.set(22 - i, -9 + i, 24, BARS)
for i in range(9):
    if d.get(14 + i, DEEP + 2 + i, 23) is None or d.get(14 + i, DEEP + 2 + i, 23) == "air":
        d.set(14 + i, DEEP + 2 + i, 23, BARS)
d.box(23, -10, 23, 25, -10, 23, BARS)
d.box(23, -11, 23, 25, -11, 23, slab("polished_andesite", top=True))
for y in (-6, -13):                                                 # Lamps down the wall
    for x in (11, 17, 25):
        d.set(x, y, 18, LAMP)
d.set(24, -8, 26, LAMP)
d.set(18, DEEP + 4, 26, LAMP)

# The den behind the weight: nobody else ever came down here
d.box(12, DEEP, 13, 18, DEEP, 18, "spruce_planks")
d.walls(11, DEEP + 1, 12, 19, DEEP + 4, 18, "cobbles")
d.box(11, DEEP + 4, 12, 19, DEEP + 4, 18, "foundation")
d.box(12, DEEP + 1, 13, 18, DEEP + 3, 17, "air")
d.box(15, DEEP + 1, 18, 15, DEEP + 2, 18, "air")
d.bed(12, DEEP + 1, 14, "north", "red")
d.set(12, DEEP + 1, 15, "barrel[facing=up]")
d.set(12, DEEP + 2, 15, "flower_pot")
d.box(13, DEEP + 1, 15, 16, DEEP + 1, 16, "red_carpet")
d.set(18, DEEP + 1, 13, "jukebox")
d.set(17, DEEP + 1, 13, "bookshelf")
d.set(17, DEEP + 2, 13, "potted_cactus")
d.set(18, DEEP + 1, 15, "furnace[facing=west]")
d.set(18, DEEP + 1, 16, "crafting_table")
seat(d, 16, DEEP + 1, 14, "east", "spruce")
d.loot(14, DEEP + 1, 13, "treasure", "south")
d.set(15, DEEP + 4, 15, LAMP)
d.box(13, DEEP + 2, 12, 15, DEEP + 3, 12, lambda x, y, z: "light_blue_terracotta" if y > DEEP + 2 else "white_terracotta" if x == 14 else "green_terracotta")   # A painted window

# ------------------------------------------------------------------------------------------------ Up to the platform

d.flight(27, 1, 22, "north", 4, width=2, material="trim", under="foundation")
d.flight(8, 1, 22, "north", 4, width=1, material="trim", under="foundation")   # Narrower: one also goes past it, into the workshop
for z in range(20, 23):
    d.set(26, 24 - z, z, BARS)
for x in range(9, 27):
    if d.get(x, FLOOR + 1, 18) is None and x not in ROPES:
        d.set(x, FLOOR + 1, 18, BARS)
for x in ROPES:
    d.set(x, FLOOR + 1, 18, BARS)
cabin(d, ROPES[0], FLOOR, 6, gate="west", door=True)
for z in (3, 4, 8, 9):                                              # Benches and the skis somebody left
    d.set(16, FLOOR + 1, z, stairs("mangrove", "east"))
for z in (9,):
    for x in (14, 15):
        d.set(x, FLOOR + 1, z, stairs("mangrove", "south"))

# The dispatcher's booth, between platform and empty dock
d.walls(25, FLOOR + 1, 12, 28, FLOOR + 4, 16, lambda x, y, z: RED if y == FLOOR + 1 else "glass" if (x + z) % 4 or x == 25 and y == FLOOR + 3 else CREAM)
for x, z in ((25, 12), (25, 16)):
    d.box(x, FLOOR + 1, z, x, FLOOR + 4, z, CREAM)
d.box(24, FLOOR + 5, 11, 28, FLOOR + 5, 17, slab("mangrove"))
d.door(25, FLOOR + 1, 15, "east", "mangrove", open=True)
d.box(26, FLOOR + 1, 13, 28, FLOOR + 1, 13, slab("mangrove", top=True))
d.set(26, FLOOR + 2, 13, "lever[face=floor,facing=north]")
d.set(27, FLOOR + 2, 13, "note_block")
d.set(28, FLOOR + 2, 13, "flower_pot")
seat(d, 27, FLOOR + 1, 14, "south", "mangrove")
d.set(28, FLOOR + 1, 16, "bell[attachment=floor,facing=north]")
d.set(28, FLOOR + 4, 14, LAMP)
d.loot(28, FLOOR + 1, 15, "office", "west")
for x in (8,):
    for z in (13, 15):
        d.set(x, FLOOR + 1, z, stairs("wood", "west"))
    d.set(x, FLOOR + 1, 14, "barrel[facing=up]")
for z in range(6, 11):                                              # Ski racks on the western platform
    d.set(8, FLOOR + 1, z, flap("cherry" if z % 2 else "warped", "east"))
    d.set(8, FLOOR + 2, z, flap("cherry" if z % 2 else "warped", "east"))
    d.set(28, FLOOR + 1, z, "iron_bars")

# The workshop under the platform
for x in range(9, 28, 6):
    d.box(x, 1, 15, x, 3, 15, "foundation")
    d.set(x, 3, 14, LAMP)
d.set(13, 1, 17, "anvil[facing=east]")
d.set(14, 1, 17, "smithing_table")
d.set(16, 1, 17, "crafting_table")
d.set(17, 1, 17, "grindstone[face=floor,facing=east]")
d.loot(18, 1, 17, "tools", "north")
d.box(20, 1, 17, 23, 1, 17, "barrel[facing=up]")
d.box(21, 2, 17, 22, 2, 17, "barrel[facing=north]")
d.set(26, 1, 15, "grindstone[face=floor,facing=north]")
for x in (22, 23):                                                  # Spare rope on a drum
    d.set(x, 1, 14, rod("x"))
d.set(8, 1, 14, "blast_furnace[facing=east]")
d.set(8, 1, 15, "cauldron")
for z in range(3, 12, 4):                                           # Stores below the western platform
    d.set(8, 1, z, "barrel[facing=east]")
    d.set(8, 1, z + 1, "spruce_planks")
    d.set(8, 2, z, slab("spruce"))
    d.set(11, 1, z + 2, "barrel[facing=up]")
    d.set(28, 1, z, "hay_block[axis=x]")
    d.set(28, 2, z, "hay_block[axis=x]")
for x in (9, 26):
    d.set(x, 3, 7, LAMP)
    d.set(x, 4, 7, LAMP)

# ------------------------------------------------------------------------------------------------ Ticket hall

d.box(8, 0, 27, 28, 0, 33, lambda x, y, z: RED if z in (28, 33) or x in (8, 28) else CREAM if (x + z) % 2 else "polished_granite")
d.box(8, 0, 26, 28, 0, 27, "smooth_stone")
for x in (8, 12, 16, 20, 24, 28):                                   # Arches to the pit and the stairs
    d.box(x, 1, 27, x, 8, 27, "trim" if x not in (8, 28) else "accent")
for a, b in ((8, 12), (12, 16), (16, 20), (20, 24), (24, 28)):
    for x in range(a + 1, b):
        d.box(x, 7, 27, x, 8, 27, "wall")
        if x != a + 2:
            d.set(x, 6, 27, stairs("trim", "west" if x == a + 1 else "east", top=True))
for x in (13, 15, 17, 19, 21, 23):                                  # Turnstiles and a rail before the pit
    d.set(x, 1, 27, BARS)
for x in (14, 18, 22):
    d.set(x, 1, 27, BARS)
for x in (9, 11, 25, 27):
    d.set(x, 1, 27, STEEL)
for x in (10, 26):
    d.set(x, 1, 27, "mangrove_fence_gate[facing=north,open=true]")

for x in (8, 28):                                                   # Plaster on the side walls
    for z in range(28, 34):
        d.box(x, 1 if z not in (29, 30) else 4, z, x, 8, z, lambda x, y, z: RED if y in (1, 8) else CREAM)

# Front: a portal, tall windows either side, the sign in the gable
for a1, a2 in ((9, 11), (13, 14), (22, 23), (25, 27)):
    window(d, "south", 34, a1, a2, 2, 7, head="trim")
d.box(15, 1, 34, 21, 5, 35, "trim")
d.box(15, 6, 34, 21, 6, 35, "trim")
d.box(16, 1, 34, 20, 4, 35, "air")
d.clear(16, 1, 34, 20, 4, 35)
for x, way in ((16, "west"), (20, "east")):
    d.set(x, 5 - 1, 35, stairs("trim", way, top=True))
d.box(14, 7, 34, 22, 7, 36, slab("wood"))
for x in (16, 20):
    d.door(x, 1, 34, "north", hinge="left" if x == 16 else "right", open=True)
for x in (17, 18, 19):
    d.set(x, 4, 34, "glass_pane")
d.set(18, 6, 36, LAMP)
d.box(11, 9, 34, 25, 14, 34, lambda x, y, z: RED if y < under(roof, x, z) else None)
d.box(11, 9, 34, 25, 9, 34, CREAM)
peaks(below(pen(d, "south", 34), 34), 13, 10)
for x in range(8, 29):
    d.set(x, 9, 35, slab("trim"))
for x in (9, 14, 22, 27):
    d.set(x, 8, 35, LAMP)
for x in (8, 12, 24, 28):
    d.box(x, 1, 35, x, 8, 35, lambda x, y, z: "foundation" if y < 3 else "accent")

# Counters, and the mountain they sold
for x1, x2, x in ((9, 12, 9), (24, 27, 27)):
    d.box(x1, 1, 31, x2, 1, 31, "mangrove_planks")
    d.box(x1, 2, 31, x2, 2, 31, slab("smooth_sandstone"))
    d.set(x1 if x1 > 20 else x2, 1, 31, "mangrove_fence_gate[facing=north,open=true]")
    at = x1 if x1 > 20 else x2
    d.clear(at, 2, 31, at, 2, 31)                                   # Over the gate
    seat(d, x1 + 1, 1, 33, "south", "mangrove")
d.loot(9, 1, 33, "office", "north")
d.set(27, 1, 33, "chiseled_bookshelf[facing=north]")
d.set(27, 2, 33, "chiseled_bookshelf[facing=north]")
d.box(15, 1, 29, 21, 1, 31, "spruce_planks")
MODEL = ["1122432", "1123543", "1112221"]
for j, row in enumerate(MODEL):
    for i, h in enumerate(row):
        h = int(h)
        for y in range(2, 2 + h // 2):
            d.set(15 + i, y, 29 + j, "white_concrete" if h > 3 else "green_terracotta" if h < 3 else "stone")
        if h % 2:
            d.set(15 + i, 2 + h // 2, 29 + j, "smooth_quartz_slab" if h > 2 else "moss_carpet" if h == 1 else None)
d.set(15, 2, 31, "mangrove_button[face=floor,facing=north]")
bin(d, 13, 1, 33)
planter(d, 23, 1, 33)

# ------------------------------------------------------------------------------------------------ Wings


def lean(x, z):
    """The roof over a wing rises towards the hall."""
    return 5.6 + 0.5 * (x if x < M else 36 - x)


for x, inner, side, way in ((1, 6, "west", 1), (35, 30, "east", -1)):
    for z in range(3 if x > M else 9, 34):
        raise_wall(x, 1, z, lambda x, y, z: "foundation" if y == 1 else "wall", lean)
    for z in ((9, 19, 33) if x == 1 else (3, 19, 33)):
        for a in range(1, 7):
            raise_wall(x + way * (a - 1), 1, z, lambda x, y, z: "foundation" if y == 1 else "wall" if y < 6 else "wood", lean)
    for z in range(3 if x > M else 9, 34):
        for a in range(0, 5):
            d.set(x + way * (a + 1), 0, z, "floor" if z > 19 else "white_concrete" if x == 1 and (a + z) % 2 else "light_gray_concrete" if x == 1 else "cobbles")
sheet(d, 0, 6, 8, 34, lean)
sheet(d, 30, 36, 2, 34, lean)
for side, plane in (("west", 1), ("east", 35)):
    for z in (19, 24, 29, 33, 9, 14):
        put = pen(d, side, plane)
        for y in range(1, 4):
            put(z, y, 1, "foundation" if y < 2 else "accent" if y < 3 else stairs("trim", "east" if side == "west" else "west", top=True))
for z1, z2 in ((20, 23), (25, 28), (30, 32)):
    window(d, "west", 1, z1 + (z1 == 20), z2 - (z1 == 25), 2, 4)
    window(d, "east", 35, z1 + (z1 == 20), z2 - (z1 == 25), 2, 4)
for z1, z2 in ((11, 12), (16, 17)):
    window(d, "west", 1, z1, z2, 2, 4)
    window(d, "east", 35, z1, z2, 3, 4)
window(d, "east", 35, 6, 7, 3, 4)
window(d, "south", 33, 3, 5, 2, 4)
window(d, "south", 33, 31, 33, 2, 4)
for x in (7, 29):                                                   # From the ticket hall into both wings
    d.box(x, 1, 29, x, 3, 30, "air")
    d.clear(x, 1, 29, x, 3, 30)
    d.box(x, 4, 28, x, 4, 31, "trim")
d.clear(7, 1, 22, 7, 2, 22)
d.door(7, 1, 24, "west", open=True)                                 # From beside the pit
d.door(29, 1, 24, "east", open=True)
d.set(7, 3, 22, "wall")

for x in (6, 30):                                                   # The posts are timber where they stand in a room
    for z in (21, 25, 33):
        d.box(x, 1, z, x, under(lean, x, z), z, log("wood_beam"))
for z in (20, 22, 23, 26, 27, 28, 31, 32):                          # And between them a dado of boards
    for x in (6, 30):
        d.set(x, 1, z, flap("wood", "west" if x == 6 else "east"))

# Waiting room: benches back to back, a rack, a timetable nobody reads, toys
for z in range(21, 27):
    if z != 24:
        d.set(2, 1, z, stairs("wood", "west"))
for z in (26, 27, 28):
    d.set(4, 1, z, stairs("wood", "east"))
    d.set(5, 1, z, stairs("wood", "west"))
d.box(3, 1, 31, 5, 1, 32, "red_carpet")
d.box(2, 1, 32, 2, 2, 32, "bookshelf")
d.set(2, 3, 32, "potted_spruce_sapling")
d.set(6, 1, 32, "furnace[facing=west]")
d.box(6, 2, 32, 6, 7, 32, "deepslate_brick_wall")
d.box(2, 1, 28, 2, 1, 30, "barrel[facing=up]")
d.set(2, 2, 29, "white_wool")
d.set(3, 1, 20, "potted_poppy")
d.set(6, 1, 20, "chiseled_bookshelf[facing=west]")
d.set(6, 2, 20, "chiseled_bookshelf[facing=west]")
d.loot(6, 1, 26, "home", "west")
d.box(4, 1, 30, 4, 1, 30, "white_carpet")
for z in (22, 27, 31):
    d.set(4, 5, z, LAMP)
    d.set(32, 5, z, LAMP)

# Cafe: a tiled stove with a bench round it, a counter, tables at the windows
d.box(31, 1, 25, 33, 1, 27, "green_terracotta")
d.box(31, 2, 25, 33, 4, 27, lambda x, y, z: None if x == 33 and z == 26 and y == 4 else "green_glazed_terracotta" if (x + y + z) % 2 else "green_terracotta")
d.box(32, 5, 26, 32, 10, 26, "bricks")
d.set(32, 11, 26, "brick_wall")
d.set(33, 2, 26, "smoker[facing=east]")
for x, z, way in ((31, 28, "north"), (32, 28, "north"), (33, 28, "north"), (34, 25, "west"), (34, 27, "west")):
    d.set(x, 1, z, stairs("spruce", way))
d.box(31, 1, 22, 34, 1, 22, "spruce_planks")
d.box(31, 2, 22, 34, 2, 22, slab("smooth_sandstone"))
d.set(34, 1, 22, "spruce_fence_gate[facing=north,open=true]")
d.clear(34, 2, 22, 34, 2, 22)
d.set(31, 1, 20, "barrel[facing=up]")
d.set(32, 1, 20, "smoker[facing=south]")
d.set(33, 1, 20, "water_cauldron[level=2]")
d.loot(34, 1, 20, "kitchen", "south")
d.box(31, 3, 20, 34, 3, 20, slab("spruce", top=True))
for x in (31, 33):
    d.set(x, 4, 20, "flower_pot" if x == 31 else "potted_dandelion")
d.set(31, 3, 22, "cake[bites=2]")
for z in (31,):
    for x in (31, 34):
        d.set(x, 1, z, "spruce_fence")
        d.set(x, 2, z, "spruce_pressure_plate")
        seat(d, x, 1, z - 1, "north", "spruce")
        seat(d, x, 1, z + 1, "south", "spruce")

# First aid: two beds, a stretcher on the floor, a white cross on green
d.door(7, 1, 16, "west", open=True)
d.clear(6, 1, 16, 6, 2, 16)
for z, way in ((11, "west"), (13, "west")):
    d.bed(3, 1, z, "west", "white")
    d.set(2, 1, z + 1, "barrel[facing=up]")
d.box(2, 1, 18, 4, 1, 18, slab("smooth_quartz", top=True))
d.set(2, 2, 18, "brewing_stand")
d.set(5, 1, 18, "water_cauldron[level=3]")
d.loot(6, 1, 18, "medical", "west")
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        d.set(4 + dx, 4 + dy, 9, "green_concrete" if dx and dy else "white_concrete")
d.door(4, 1, 9, "south", open=True)
d.bed(5, 1, 14, "north", "orange")
d.set(4, 5, 14, LAMP)

# Garage: sledges in a row, one rescue sledge, a gate to the north
d.box(31, 1, 3, 34, 4, 3, "air")
d.clear(31, 1, 3, 34, 4, 3)
d.box(30, 5, 3, 35, 5, 3, "trim")
d.box(31, 4, 3, 34, 4, 3, flap("mangrove", "north", "top"))
d.set(32, 5, 2, LAMP)
d.door(29, 1, 17, "east", open=True)
for z, colour in ((6, "mangrove"), (10, "mangrove"), (14, "spruce")):
    for x in (32, 34):
        d.set(x, 1, z, stairs(colour, "north", top=True))
        d.set(x, 1, z + 1, slab(colour, top=True))
        d.set(x, 1, z + 2, slab(colour, top=True))
d.set(34, 2, 11, "red_carpet")
d.set(34, 2, 12, "white_carpet")
d.box(30, 1, 12, 30, 2, 13, "barrel[facing=east]")
d.loot(30, 1, 15, "warehouse", "east")
d.set(30, 1, 5, "cauldron")
for z in (7, 13):
    d.set(32, 5, z, LAMP)
for z in (8, 9, 10):
    d.set(30, 1, z, flap("spruce", "east"))
    d.set(30, 2, z, flap("spruce", "east"))

# Outside
for x in (3, 33):
    d.set(x, 1, 35, "trim_slab[type=bottom]")
for x in (10, 11, 25, 26):
    d.set(x, 1, 36, stairs("wood", "north"))
d.tree(3, 1, 3, 6, 1.9)
d.save()
