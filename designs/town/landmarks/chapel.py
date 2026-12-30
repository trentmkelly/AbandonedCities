"""A country chapel in white boards on a stone foot, with a bell in its steeple and a sun on top of that.

Tower porch, nave with a gallery at the back (harmonium, ladder to the bell), a chancel under a painted night sky, and a
vestry. East of it a graveyard that leans every way under one old tree. The last people here slept between the pews.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, join

d = Design("chapel", "Chapel", world="town", entrance=12)
S, rnd = d.size, d.random
C = 12                                   # the middle line of the chapel
WHITE = "pale_oak_planks"
NX1, NX2, NZ1, NZ2 = 7, 17, 8, 21        # nave
TX1, TX2, TZ1, TZ2 = 10, 14, 21, 25      # tower
CX1, CX2, CZ1 = 9, 15, 4                 # chancel
VX2, VZ1, VZ2 = 21, 3, 8                 # vestry, against the chancel
FLOOR, GALLERY, BELFRY = 1, 5, 16


def trap(facing, half="bottom", open=True, kind="wood"):
    return join(kind + "_trapdoor", {"facing": facing, "half": half, "open": str(open).lower()})


def boards(x, y, z):
    """The city's own walling at the foot, white boards above."""
    return "foundation" if y <= 1 else "wall" if y == 2 else WHITE


# ---------------------------------------------------------------- the ground

def ground(x, y, z):
    r = rnd.random()
    if x > 18 and r < 0.10:
        return "podzol"
    return "coarse_dirt" if r < 0.05 else "moss_block" if r < 0.09 else "grass"


d.box(0, 0, 0, S - 1, 0, S - 1, ground)
d.box(11, 0, 26, 13, 0, 31, "paving")
d.box(12, 0, 27, 12, 0, 31, "paving_2")
for x, z in ((10, 31), (14, 31), (10, 27), (14, 28), (14, 27)):
    d.set(x, 0, z, "paving")
for x in range(0, 11):                                  # where cars and carts turned off the street
    for z in range(23, S):
        if (x - 2) ** 2 / 40 + (z - 32) ** 2 / 50 < 1 + rnd.random() * 0.3:
            d.set(x, 0, z, "gravel" if rnd.random() < 0.8 else "coarse_dirt")
track = [(14, 27), (15, 27), (16, 27), (17, 26), (18, 26), (19, 25), (20, 24), (20, 23), (20, 22), (20, 21), (20, 20), (20, 19), (20, 18),
         (21, 17), (22, 16), (22, 15), (22, 14), (22, 13), (22, 12), (22, 11), (22, 10), (22, 9), (22, 8), (22, 7), (22, 6)]
for x, z in track:
    d.set(x, 0, z, "dirt_path")
    if rnd.random() < 0.5:
        d.set(x + 1, 0, z, "dirt_path")

# ---------------------------------------------------------------- nave

d.box(NX1, 0, NZ1, NX2, 0, NZ2, "foundation")
d.box(NX1, 1, NZ1, NX2, 1, NZ2, "floor")
d.walls(NX1, 1, NZ1, NX2, 7, NZ2, boards)
top = d.gable_roof(NX1 - 1, NZ1 - 1, NX2 + 1, NZ2 + 1, 7, ridge="z", gable=WHITE)
for z in (8, 11, 14, 17, 21):                            # posts between the windows, standing forward under the eaves
    for x, side in ((NX1 - 1, "east"), (NX2 + 1, "west")):
        d.box(x, 1, z, x, 1, z, "foundation")
        d.box(x, 2, z, x, 2, z, "wall")
        d.box(x, 3, z, x, 5, z, WHITE)
        d.set(x, 6, z, stairs("pale_oak", side, top=True))


def lancet(x, z, side):
    """A tall window two wide, set back behind a sill and a hood."""
    out = -1 if side == "west" else 1
    inward = "east" if side == "west" else "west"
    for i in (0, 1):
        for y in (3, 4, 5):
            d.set(x, y, z + i, "glass_pane" if y < 5 else rnd.choice(["yellow_stained_glass_pane", "orange_stained_glass_pane", "light_blue_stained_glass_pane"]))
        d.set(x, 6, z + i, stairs("pale_oak", "north" if i == 0 else "south", top=True))
        d.set(x + out, 2, z + i, slab("trim", top=True))


for z in (9, 12, 15):
    lancet(NX1, z, "west")
    lancet(NX2, z, "east")
for x in (NX1, NX2):                                     # by the gallery: a low one under it and a small one above
    d.box(x, 6, 19, x, 7, 19, "glass_pane")
    d.set(x - 1 if x == NX1 else x + 1, 5, 19, slab("trim", top=True))
d.box(NX2, 3, 19, NX2, 4, 19, "glass_pane")
for x in (8, 16):                                        # front gable, both sides of the tower
    d.box(x, 3, NZ2, x, 5, NZ2, "glass_pane")
    d.set(x, 2, NZ2 + 1, slab("trim", top=True))
    d.set(x, 6, NZ2 + 1, slab("trim"))

# Roof trusses
for z in (11, 14, 17):
    d.box(NX1 + 1, 8, z, NX2 - 1, 8, z, log("wood_beam", "x"))
    d.box(C, 9, z, C, 12, z, "wood_beam")
    for i in (1, 2):
        d.set(C - 1 - i, 8 + 3 - i, z, stairs("wood", "east", top=True))
        d.set(C + 1 + i, 8 + 3 - i, z, stairs("wood", "west", top=True))

# ---------------------------------------------------------------- vestry, then the chancel over it

d.box(CX2, 0, VZ1, VX2, 0, VZ2, "foundation")
d.box(CX2 + 1, 1, VZ1, VX2, 1, VZ2, "floor")
d.box(CX2, 1, VZ1, VX2, 4, VZ1, boards)
d.box(VX2, 1, VZ1, VX2, 4, VZ2, boards)
d.box(NX2 + 1, 1, VZ2, VX2, 4, VZ2, boards)
for z in range(VZ1 - 1, VZ2 + 2):
    h = 4 + min(z - VZ1 + 1, VZ2 + 1 - z)
    for x in range(CX2 + 1, VX2 + 2):
        if z >= NZ1 and x <= NX2 + 1:
            continue
        d.set(x, h, z, stairs("roof", "south" if z <= 5 else "north"))
    if VZ1 < z < VZ2:
        d.box(VX2, 5, z, VX2, h - 1, z, WHITE)
d.box(VX2, 4, 5, VX2, 5, 5, "glass_pane")

d.box(CX1, 0, CZ1, CX2, 0, NZ1 - 1, "foundation")
d.box(CX1, 1, CZ1, CX2, 1, NZ1 - 1, "foundation")
d.box(CX1 + 1, 2, CZ1 + 1, CX2 - 1, 2, NZ1 - 1, "floor")
d.walls(CX1, 2, CZ1, CX2, 6, NZ1, boards)
for x in range(CX1 - 1, CX2 + 2):                        # its own lower roof
    h = 6 + min(x - CX1 + 1, CX2 + 1 - x)
    for z in range(CZ1 - 1, NZ1):
        d.set(x, h, z, slab("roof") if x == C else stairs("roof", "east" if x < C else "west"))
    if CX1 < x < CX2:
        d.box(x, 7, CZ1, x, h - 1, CZ1, WHITE)
d.walls(NX1, 2, NZ1, NX2, 7, NZ1, boards)                # and the wall between the two, with a wide arch
d.clear(10, 2, NZ1, 14, 6, NZ1)
d.box(10, 2, NZ1, 14, 2, NZ1, stairs("wood", "north"))
d.set(10, 6, NZ1, stairs("pale_oak", "west", top=True))
d.set(14, 6, NZ1, stairs("pale_oak", "east", top=True))
d.box(CX1 + 1, 7, CZ1 + 1, CX2 - 1, 7, NZ1 - 1, "blue_concrete")      # the night sky
for x, z in ((10, 6), (12, 7), (13, 5), (14, 7), (11, 5)):
    d.set(x, 7, z, "gold_block" if (x, z) != (13, 5) else "yellow_concrete")
# The sun window
for x in range(10, 15):
    for y in range(3, 8):
        r = max(abs(x - C), abs(y - 5)) + 0.5 * min(abs(x - C), abs(y - 5))
        if y < 7 and r <= 2:
            d.set(x, y, CZ1, "yellow_stained_glass_pane" if r == 0 else "orange_stained_glass_pane" if r < 2 else "red_stained_glass_pane")
d.box(10, 2, CZ1 - 1, 14, 2, CZ1 - 1, slab("trim", top=True))
for x in (CX1, CX2):
    d.set(x, 1, CZ1 - 1, "foundation"), d.set(x, 2, CZ1 - 1, "wall")
    d.box(x, 3, CZ1 - 1, x, 4, CZ1 - 1, WHITE)
    d.set(x, 5, CZ1 - 1, stairs("pale_oak", "south"))
d.box(CX1, 4, 6, CX1, 5, 6, "light_blue_stained_glass_pane")

# ---------------------------------------------------------------- tower

d.clear(TX1, 1, TZ1, TX2, 40, TZ2)
d.box(TX1, 0, TZ1, TX2, 0, TZ2, "foundation")
d.box(TX1, 1, TZ1, TX2, 1, TZ2, "polished_andesite")


def shaft(x, y, z):
    corner = x in (TX1, TX2) and z in (TZ1, TZ2)
    return "foundation" if y == 1 else "wall" if y <= 7 else "stripped_pale_oak_log[axis=y]" if corner else WHITE


d.walls(TX1, 1, TZ1, TX2, 15, TZ2, shaft)
for y in (8, BELFRY):                                    # string courses
    d.box(TX1 - 1, y, TZ2 + 1, TX2 + 1, y, TZ2 + 1, stairs("trim", "north", top=True))
    for x, side in ((TX1 - 1, "east"), (TX2 + 1, "west")):
        d.box(x, y, TZ1 + 2 if y == 8 else TZ1 - 1, x, y, TZ2, stairs("trim", side, top=True))
d.box(TX1 - 1, BELFRY, TZ1 - 1, TX2 + 1, BELFRY, TZ1 - 1, stairs("trim", "south", top=True))
for x in (TX1 - 1, TX2 + 1):                             # corner buttresses beside the door
    d.box(x, 1, TZ2, x, 1, TZ2, "foundation")
    d.box(x, 2, TZ2, x, 4, TZ2, "wall")
    d.set(x, 5, TZ2, stairs("trim", "east" if x < C else "west"))
# Door
d.clear(11, 2, TZ2, 13, 4, TZ2)
d.set(11, 4, TZ2, stairs("trim", "west", top=True)), d.set(13, 4, TZ2, stairs("trim", "east", top=True))
d.box(10, 1, TZ2 + 1, 14, 1, TZ2 + 1, stairs("trim", "north"))
for x in (10, 14):                                       # a little hood on two posts
    d.set(x, 1, TZ2 + 1, "foundation")
    d.box(x, 2, TZ2 + 1, x, 4, TZ2 + 1, "wood_fence")
for x, block in ((9, stairs("roof", "east")), (10, stairs("roof", "east")), (11, stairs("roof", "east")), (12, "roof"), (13, stairs("roof", "west")), (14, stairs("roof", "west")), (15, stairs("roof", "west"))):
    d.set(x, 5 + (0 if x in (9, 15) else 1 if x in (10, 14) else 2), TZ2 + 1, None if x in (9, 15) else block)
d.set(10, 5, TZ2 + 1, stairs("roof", "east")), d.set(14, 5, TZ2 + 1, stairs("roof", "west"))
d.set(11, 6, TZ2 + 1, stairs("roof", "east")), d.set(13, 6, TZ2 + 1, stairs("roof", "west"))
d.box(11, 5, TZ2 + 1, 13, 5, TZ2 + 1, "wood"), d.set(12, 6, TZ2 + 1, "wood"), d.set(12, 7, TZ2 + 1, slab("roof"))
d.clear(11, 7, TZ2 + 1, 11, 7, TZ2 + 1), d.clear(13, 7, TZ2 + 1, 13, 7, TZ2 + 1), d.clear(10, 6, TZ2 + 1, 10, 6, TZ2 + 1), d.clear(14, 6, TZ2 + 1, 14, 6, TZ2 + 1)
d.clear(C, 2, TZ1, C, 3, TZ1)
d.door(C, 2, TZ1, "north", hinge="right", open=True)
# The sun over the door: painted boards round a gilded boss, set into the tower and framed
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        d.set(C + dx, 12 + dy, TZ2, "orange_terracotta" if dx and dy else "yellow_terracotta")
d.set(C, 12, TZ2 + 1, "gold_block")
d.box(11, 14, TZ2 + 1, 13, 14, TZ2 + 1, slab("trim"))
for x, side in ((10, "west"), (14, "east")):
    d.box(x, 11, TZ2 + 1, x, 13, TZ2 + 1, trap("south", kind="pale_oak"))
d.box(11, 10, TZ2 + 1, 13, 10, TZ2 + 1, slab("trim", top=True))
for x in (TX1, TX2):                                     # slits up the sides
    d.box(x, 10, 23, x, 12, 23, "glass_pane")
    d.set(x - 1 if x < C else x + 1, 9, 23, slab("trim"))
# Ringing room, belfry floor, belfry
d.box(11, GALLERY, TZ1 + 1, 13, GALLERY, TZ2 - 1, "floor")
d.box(TX1, BELFRY, TZ1, TX2, BELFRY, TZ2, "wood")
for x in range(TX1, TX2 + 1):
    for z in range(TZ1, TZ2 + 1):
        edge = (x in (TX1, TX2)) + (z in (TZ1, TZ2))
        if edge == 2:
            d.box(x, 17, z, x, 20, z, WHITE)
        elif edge:
            d.set(x, 17, z, "pale_oak_fence")
            d.set(x, 21, z, WHITE)
            mid = x == C or z == 23
            if not mid:
                facing = ("west" if x < C else "east") if z in (TZ1, TZ2) else ("north" if z < 23 else "south")
                d.set(x, 20, z, stairs("pale_oak", facing, top=True))
d.box(TX1, 21, TZ1, TX2, 21, TZ2, WHITE)
d.clear(11, 21, 22, 13, 21, 24)
d.box(11, 21, 23, 13, 21, 23, log("wood_beam", "x"))
d.set(C, 20, 23, "bell[attachment=ceiling,facing=south]")
# The spire, very slender
E = 22
for i, r in ((0, 3), (1, 2)):
    y = E + i
    d.box(C - r, y, 23 - r, C + r, y, 23 - r, stairs("roof", "south"))
    d.box(C - r, y, 23 + r, C + r, y, 23 + r, stairs("roof", "north"))
    d.box(C - r, y, 23 - r + 1, C - r, y, 23 + r - 1, stairs("roof", "east"))
    d.box(C + r, y, 23 - r + 1, C + r, y, 23 + r - 1, stairs("roof", "west"))
d.walls(C - 2, E, 21, C + 2, E, 25, "roof")
d.box(C - 1, E + 2, 22, C + 1, E + 5, 24, "roof")
for up in (2, 3):
    for dx, dz, facing in ((2, 0, "west"), (-2, 0, "east"), (0, 2, "north"), (0, -2, "south")):
        d.set(C + dx, E + up, 23 + dz, "roof" if up < 3 else stairs("roof", facing))
for dx in (-1, 1):
    for dz in (-1, 1):
        d.set(C + dx, E + 5, 23 + dz, stairs("roof", "south" if dz < 0 else "north"))
d.clear(C, E + 2, 23, C, E + 4, 23)
for dx, dz, facing in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
    d.set(C + dx, E + 6, 23 + dz, "roof")
    d.set(C + dx, E + 7, 23 + dz, stairs("roof", facing))
d.box(C, E + 5, 23, C, E + 9, 23, "roof")
d.set(C, E + 10, 23, "trim_wall")
d.set(C, E + 11, 23, "gold_block")
d.set(C, E + 12, 23, "lightning_rod[facing=up]")
# Ways up: a door from the gallery, a ladder, the bell rope
d.clear(C, GALLERY + 1, TZ1, C, GALLERY + 2, TZ1)
d.box(13, GALLERY + 1, 22, 13, BELFRY, 22, "ladder[facing=south]")
d.box(C, 8, 23, C, 15, 23, "iron_chain[axis=y]")
d.set(C, BELFRY, 23, trap("north", "top", False))
d.set(11, GALLERY + 1, 24, "barrel[facing=up]")
d.set(11, GALLERY + 2, 24, "candle[candles=2,lit=false]")
# Somebody kept watch up there
d.set(11, 17, 24, stairs("wood", "west"))
d.set(11, 17, 22, "barrel[facing=up]")
d.set(11, 18, 22, "candle[candles=3,lit=false]")
d.loot(13, 17, 24, "treasure", "west")

# ---------------------------------------------------------------- gallery

d.box(NX1 + 1, GALLERY, 18, NX2 - 1, GALLERY, NZ2 - 1, "floor")
d.box(NX1 + 1, GALLERY, 17, NX2 - 1, GALLERY, 17, log("wood_beam", "x"))
for x in (10, 14):
    d.box(x, 2, 17, x, 4, 17, "wood_beam")
d.box(NX1 + 1, GALLERY + 1, 17, NX2 - 1, GALLERY + 1, 17, "wood_fence")
d.flight(8, 2, 14, "south", 4)
d.set(8, 2, 15, "wood")
d.clear(8, GALLERY + 1, 17, 8, GALLERY + 1, 17)
d.box(9, GALLERY + 1, 17, 9, GALLERY + 1, 17, "wood_fence")
for x, y in ((8, 9), (9, 10)):                           # the stairs opened the roof: close it again
    d.box(x, y, 14, x, y, 17, stairs("roof", "east"))
# White boards on the inside of the tower too
d.box(10, 2, TZ1, 14, 7, TZ1, lambda x, y, z: WHITE if d.get(x, y, z) in ("wall", "stripped_pale_oak_log[axis=y]") else None)
# The harmonium, with its stool, pipes and hymn sheets
d.set(14, 6, 18, "dark_oak_planks"), d.set(15, 6, 18, "dark_oak_planks"), d.set(16, 6, 18, "bookshelf")
for x in (14, 15):
    d.set(x, 6, 19, stairs("dark_oak", "north", top=True))
    d.set(x, 7, 18, "dark_oak_slab[type=bottom]")
d.box(14, 7, 19, 15, 7, 19, "quartz_slab[type=bottom]")
d.set(14, 6, 20, stairs("wood", "south"))
d.set(16, 7, 18, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true]")
d.set(16, 6, 20, "note_block")
for x in (9, 10):                                        # benches for the singers
    d.set(x, 6, 19, stairs("wood", "south"))

# ---------------------------------------------------------------- inside the nave


def pew(x1, x2, z, facing="south"):
    d.box(x1, 2, z, x2, 2, z, stairs("wood", facing))


d.box(C, 2, 9, C, 2, 20, "red_carpet")
for z in (10, 12, 14, 16):
    if z not in (14, 16):
        pew(8, 10, z)
    pew(14, 16, z) if z != 14 else None
pew(10, 10, 14)


def bedroll(x, z, facing, colour, pillow="white"):
    """A blanket on the boards."""
    dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[facing]
    d.set(x, 2, z, colour + "_carpet")
    d.set(x + dx, 2, z + dz, pillow + "_carpet")


bedroll(9, 11, "west", "green")
bedroll(15, 11, "east", "light_blue", "light_gray")
bedroll(15, 13, "east", "brown")
bedroll(15, 14, "east", "orange", "yellow")
d.set(14, 2, 14, "barrel[facing=up]"), d.set(14, 3, 14, "candle[candles=1,lit=false]")
bedroll(15, 15, "east", "gray", "pink")
d.bed(16, 2, 19, "south", "blue")                         # one real bed, for whoever was ill
d.set(15, 2, 20, "wood_fence"), d.set(15, 3, 20, "wood_pressure_plate")
d.loot(14, 2, 20, "medical", "north")
d.loot(8, 2, 13, "home", "east")
# Wall of notices, west side under the gallery and round the corner, with what people left below it
KINDS = ["birch", "pale_oak", "birch", "wood", "birch", "cherry"]
for i, (x, z, side) in enumerate([(8, z, "east") for z in (17, 18, 19, 20)] + [(x, 20, "north") for x in (9, 10, 11)]):
    for y in (3, 4):
        if (i, y) == (2, 4) or (i, y) == (5, 3):
            continue
        d.set(x, y, z, f"{KINDS[(i * 5 + y * 3) % 6]}_wall_sign[facing={side}]")
d.set(8, 4, 19, "white_wall_banner[facing=east]")
for z, block in ((18, "potted_poppy"), (19, "candle[candles=4,lit=false]"), (20, "white_candle[candles=3,lit=false]")):
    d.set(8, 2, z, block)
d.set(10, 2, 20, "red_candle[candles=2,lit=false]")
# Font, pulpit, hymn board
d.set(15, 2, 9, "water_cauldron[level=2]")
d.set(9, 2, 9, "wood"), d.set(8, 2, 9, stairs("wood", "east")), d.set(9, 3, 9, "lectern[facing=south,has_book=true]")
d.set(16, 4, 9, "wood_wall_sign[facing=south]")
# Chancel: altar under the sun
d.box(11, 3, 5, 13, 3, 5, "trim")
d.box(11, 4, 5, 13, 4, 5, "white_carpet")
d.set(C, 4, 5, "yellow_carpet")
d.set(10, 3, 5, "candle[candles=4,lit=false]"), d.set(14, 3, 5, "candle[candles=4,lit=false]")
d.box(C, 3, 6, C, 3, 7, "red_carpet")
d.set(10, 3, 7, stairs("dark_oak", "west"))
for z in (11, 14):                                       # two lamps on the beams
    d.set(10, 7, z, "redstone_lamp"), d.set(14, 7, z, "redstone_lamp")

# ---------------------------------------------------------------- vestry

d.clear(CX2, 3, 6, CX2, 4, 6)
d.door(CX2, 3, 6, "east", open=True)
d.set(16, 2, 6, stairs("wood", "west"))
d.clear(VX2, 2, 6, VX2, 3, 6)
d.door(VX2, 2, 6, "west")
d.set(VX2 + 1, 1, 6, stairs("trim", "west"))
d.box(18, 3, VZ1, 19, 4, VZ1, "glass_pane")
d.box(17, 2, 4, 19, 2, 4, "wood_slab[type=top]")
d.set(18, 3, 4, "candle[candles=2,lit=false]"), d.set(18, 2, 5, stairs("wood", "south"))
d.box(16, 2, 4, 16, 4, 4, "bookshelf")
d.set(20, 2, 4, "smoker[facing=south,lit=false]")
d.box(20, 3, 4, 20, 9, 4, "bricks"), d.set(20, 10, 4, "brick_wall")
d.box(17, 2, 7, 18, 2, 7, "barrel[facing=north]"), d.box(17, 3, 7, 18, 3, 7, "barrel[facing=north]")
d.loot(19, 2, 7, "books", "north")
d.set(20, 3, 7, "white_wall_banner[facing=north]")
d.set(16, 2, 7, "decorated_pot")

# ---------------------------------------------------------------- the old tree

AX, AZ = 25, 15
for dx, dz, h in ((0, 0, 9), (1, 0, 7), (0, 1, 6), (1, 1, 5)):
    d.box(AX + dx, 0, AZ + dz, AX + dx, h, AZ + dz, "wood_log")
for x, z, facing in ((AX - 1, AZ, "x"), (AX + 2, AZ + 1, "x"), (AX + 1, AZ - 1, "z"), (AX, AZ + 2, "z")):
    d.set(x, 1, z, f"wood_log[axis={facing}]")
LIMBS = [((0, 6, 0), (-4, 9, -2)), ((1, 6, 0), (4, 9, -2)), ((0, 6, 1), (-3, 9, 4)), ((1, 5, 1), (3, 8, 5)), ((0, 8, 0), (1, 11, -4)), ((0, 9, 0), (0, 12, 0))]
for (a, b, c), (e, f, g) in LIMBS:
    d.line(AX + a, b, AZ + c, AX + e, f, AZ + g, f"wood_log[axis={'x' if abs(e) > abs(g) else 'z'}]")
for (_, (e, f, g)), r in zip(LIMBS, (2.6, 2.4, 2.6, 2.5, 2.7, 2.9)):
    for x in range(-4, 5):
        for y in range(-2, 4):
            for z in range(-4, 5):
                at = (AX + e + x, f + 1 + y, AZ + g + z)
                if math.sqrt(x * x + y * y * 2.2 + z * z) <= r + rnd.random() * 0.7 and 0 <= at[0] < S and d.get(*at) is None and at[0] > 18:
                    d.set(*at, "wood_leaves[persistent=true]")
d.box(27, 1, 17, 28, 1, 17, stairs("wood", "south"))     # a bench in its shade

# ---------------------------------------------------------------- graves


def grave(x, z, kind, fresh=False, long=2):
    """A stone with its mound to the west."""
    for i in range(1, long + 1):
        d.set(x - i, 0, z, "coarse_dirt" if fresh else "podzol" if rnd.random() < 0.6 else "moss_block")
    if kind == "upright":
        d.set(x, 1, z, "trim"), d.set(x, 2, z, slab("trim"))
    elif kind == "lean":                                 # tipping over: stairs read as a slanting slab
        d.set(x, 1, z, stairs("trim", "east"))
    elif kind == "back":
        d.set(x, 1, z, stairs("trim", "west", top=True)), d.set(x, 2, z, stairs("trim", "west"))
    elif kind == "side":
        d.set(x, 1, z, stairs("trim", "south")), d.set(x, 2, z, slab("trim"))
    elif kind == "post":
        d.set(x, 1, z, "trim_wall")
    elif kind == "tall":
        d.set(x, 1, z, "foundation"), d.set(x, 2, z, "trim_wall"), d.set(x, 3, z, "decorated_pot")
    elif kind == "flat":
        d.set(x - 1, 1, z, slab("trim")), d.set(x, 1, z, slab("trim"))
    elif kind == "board":
        d.set(x, 1, z, trap("east"))


for x, z, kind in ((27, 3, "lean"), (27, 6, "tall"), (27, 9, "back"), (30, 4, "upright"), (30, 7, "lean"), (30, 10, "side"),
                   (30, 14, "post"), (29, 20, "upright"), (25, 20, "lean"), (25, 23, "side"), (29, 23, "tall"), (29, 26, "lean"),
                   (25, 26, "back"), (24, 1, "flat"), (30, 1, "back"), (4, 3, "lean"), (4, 6, "upright")):
    grave(x, z, kind)
# The family plot, with a rail and a stone sun
d.box(22, 0, 28, 26, 0, 30, "moss_block")
# The last four, dug in a hurry, and one that nobody filled
for i, z in enumerate((19, 21, 23)):
    d.set(23, 0, z + 0, "coarse_dirt"), d.set(22, 0, z, "coarse_dirt"), d.set(23, 1, z, "wood_sign[rotation=4]" if i != 1 else trap("west"))
d.set(22, 1, 21, "potted_dandelion")
d.dig(27, -1, 28, 28, 0, 28)
d.box(27, -2, 28, 28, -2, 28, "coarse_dirt")
d.box(27, 1, 29, 28, 1, 29, "coarse_dirt"), d.set(29, 1, 29, "coarse_dirt"), d.set(29, 1, 28, "wood_fence")

# ---------------------------------------------------------------- gate, fence, and the ways to use a Sunday

for x in (10, 14):
    d.set(x, 1, 30, "foundation"), d.set(x, 2, 30, "trim_wall")
d.set(13, 1, 30, "wood_fence_gate[facing=south,open=true]"), d.set(11, 1, 30, "wood_fence_gate[facing=south,open=true]")
d.box(8, 1, 30, 9, 1, 30, "wood_fence")
for x in range(15, 31):                                  # a picket fence with gaps, stopping where it fell
    if x not in (20, 21, 26):
        d.set(x, 1, 30, "wood_fence" if x != 22 else "wood_fence_gate[facing=south,open=true]")
for z in range(12, 30):
    if z not in (13, 18, 19, 25):
        d.set(31, 1, z, "wood_fence")
# Supper tables on the west side
for z in range(11, 19):
    d.set(3, 1, z, "wood_fence" if z in (11, 14, 15, 18) else "wood_slab[type=top]")
    if z in (11, 14, 15, 18):
        d.set(3, 1, z, slab("wood", top=True))
    if z not in (13, 16):
        d.set(1, 1, z, stairs("wood", "west")) if z < 16 else None
        d.set(5, 1, z, stairs("wood", "east")) if z != 11 else None
d.set(3, 2, 12, "candle[candles=2,lit=false]"), d.set(3, 2, 15, "potted_oxeye_daisy"), d.set(3, 2, 17, "cake[bites=5]")
# where the last ones cooked
d.set(3, 1, 22, "campfire[lit=false]"), d.set(2, 1, 21, "wood_log[axis=x]"), d.set(4, 1, 23, "wood_log[axis=z]"), d.set(2, 1, 23, "cauldron")
d.loot(5, 1, 21, "kitchen", "west")
# Outhouse and wood pile at the back
d.walls(0, 1, 6, 2, 3, 8, "wood"), d.clear(1, 1, 8, 1, 2, 8), d.door(1, 1, 8, "north", open=True)
d.set(1, 1, 7, "composter")
for x in (0, 1, 2):
    d.set(x, 4, 7, slab("roof")), d.set(x, 4, 6, slab("roof")), d.set(x, 4, 8, slab("roof")), d.set(x, 4, 9, slab("roof"))
d.box(18, 1, 1, 20, 2, 1, "wood_log[axis=z]")
# notice board by the road
d.box(7, 1, 29, 7, 2, 29, "wood_fence"), d.box(5, 1, 29, 5, 2, 29, "wood_fence"), d.box(5, 3, 29, 7, 3, 29, "wood"), d.box(5, 2, 29, 7, 2, 29, "wood")
for x in (5, 6, 7):
    d.set(x, 4, 29, slab("roof"))
d.set(5, 3, 30, "birch_wall_sign[facing=south]"), d.set(6, 3, 30, "wood_wall_sign[facing=south]"), d.set(7, 2, 30, "birch_wall_sign[facing=south]")

# Long grass and flowers, thicker away from the paths
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) in ("grass", "podzol", "moss_block") and d.get(x, 1, z) is None:
            r = rnd.random()
            wild = 0.27 if x > 18 or z < 4 else 0.2
            if r < wild:
                d.set(x, 1, z, rnd.choice(["short_grass"] * 7 + ["fern", "oxeye_daisy", "azure_bluet", "poppy"]))
            elif r < wild + 0.02:
                d.set(x, 1, z, "wood_leaves[persistent=true]")

d.save()
