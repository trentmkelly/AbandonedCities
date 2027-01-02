"""The workshop of the mine, where the giant trucks were repaired.

  North    the haul road comes up out of the pit | apron | fuel stand | light masts
  Hall     three bays under three vaults: tyres and welding | inspection pit, with a wheel on the crane above it | the truck on its jacks
  South    tool store with the mess room over it | open court | oil store and boiler house with the chimney
  Around   spare wheels and the tank in the west, scrap in bins in the east, small vehicles and the bucket of a shovel in the south

The round trip: up through the mess room to the gallery, the foreman's glass box, the crane rails, across the crane, out onto the
roof, down a ladder. And below: from the inspection pit under the floor, up through the truck where its engine was, into its cab.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, log, opposite, slab, stairs
from mine_kit import (BARS, BLACK, CHAIN, DARK, GLASS, GREY, LAMP, ORANGE, PALE, POST, STEEL, WHITE, diamond, drum, face, hazard, locker, mast, pier,
                      vehicle, wheel, window)

d = Design("mine_workshop", "Mine workshop", size=57, world="site")

WEST, EAST, NORTH, SOUTH = 8, 48, 13, 36
BAYS = (15, 28, 41)
EAVES = 20


# ------------------------------------------------------------------------------------------------ Ground

def ground(x, y, z):
    n = (x * 7 + z * 13 + (x * z) % 11) % 17
    return "coarse_dirt" if n < 3 else "cobbles" if n < 9 else "gravel"


d.box(0, 0, 0, 56, 0, 56, ground)
d.box(23, 0, 0, 33, 0, 56, "road")
d.box(9, 0, 4, 47, 0, 12, "road")
for c in BAYS:
    for x in (c - 5, c + 5):
        for z in range(4, 12):
            if z % 3:
                d.set(x, 0, z, ORANGE)
d.box(1, 0, 48, 20, 0, 55, "cobbles")
d.box(21, 0, 37, 22, 0, 56, "paving")
d.box(34, 0, 37, 35, 0, 56, "paving")
d.box(9, 0, 13, 47, 0, 35, lambda x, y, z: "polished_andesite" if x % 6 and z % 6 else "andesite")
# What years of trucks left on the floor
for x, z, r in ((14, 20, 2), (41, 17, 3), (26, 32, 2), (44, 31, 2), (17, 31, 1)):
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            if abs(a) + abs(b) <= r + (a * b) % 2:
                d.set(x + a, 0, z + b, GREY)
for x in (22, 34):
    for z in range(14, 36):
        d.set(x, 0, z, ORANGE)


# ------------------------------------------------------------------------------------------------ The hall

# The vaults: for each distance from the middle, the layer of the lowest and of the topmost block
VAULT = {0: (25, 25), 1: (25, 25), 2: (25, 25), 3: (23, 24), 4: (22, 23), 5: (21, 22), 6: (EAVES, EAVES), 7: (EAVES, EAVES)}


def height(x):
    return VAULT[min(abs(x - c) for c in BAYS)][0]


for x in range(WEST, EAST + 1):
    for z in (NORTH, SOUTH):
        for y in range(1, max(height(x), EAVES)):
            d.set(x, y, z, "foundation" if y <= 2 else "wall")
for z in range(NORTH, SOUTH + 1):
    for x in (WEST, EAST):
        for y in range(1, EAVES):
            d.set(x, y, z, "foundation" if y <= 2 else "wall")

# Roofs: three vaults side by side, with a gutter to walk in between them
for c in BAYS:
    for z in range(NORTH - 1, SOUTH + 2):
        for k in range(0, 6):
            low, high = VAULT[k]
            for x, side in ((c - k, "east"), (c + k, "west")):
                d.box(x, low, z, x, high, z, "roof")
                if k == 2:
                    d.set(x, high, z, slab("roof"))
                elif k > 2:
                    d.set(x, high, z, stairs("roof", side))
                if k == 5 and z in (20, 29):                  # a ladder out of the gutter onto the vault
                    d.set(x + (1 if x > c else -1), 21, z, f"ladder[facing={opposite(side)}]")
                    d.set(x + (1 if x > c else -1), 22, z, f"ladder[facing={opposite(side)}]")
                    d.set(x, 22, z, "roof")
                if z in (NORTH - 1, SOUTH + 1) and k > 2:
                    d.set(x, low - 1, z, stairs("roof", opposite(side), top=True))
for z in range(NORTH - 1, SOUTH + 2):
    for x in (9, 21, 22, 34, 35, 47):
        d.set(x, EAVES, z, "roof")
        d.clear(x, EAVES - 1, z, x, EAVES - 1, z) if z in (NORTH - 1, SOUTH + 1) else None
    for x in (21, 22, 34, 35):
        if z in (NORTH, SOUTH):
            d.set(x, EAVES - 1, z, "accent")
    for x, side in ((WEST, "east"), (EAST, "west")):
        d.set(x, EAVES - 1, z, "roof")
        d.set(x, EAVES, z, stairs("roof", side))
        d.set(x + (1 if x == EAST else -1), EAVES - 1, z, stairs("roof", side))
# Long skylights
for c in BAYS:
    for z in range(15, 35):
        for x in (c - 3, c + 3):
            if z % 5 and z not in (20, 29):
                d.set(x, 24, z, "glass"), d.set(x, 23, z, "glass")
# Ventilators along the ridges
for c in BAYS:
    for z1, z2 in ((15, 22), (26, 33)):
        d.box(c - 1, 26, z1, c + 1, 26, z2, "accent")
        d.clear(c, 25, z1 + 1, c, 26, z2 - 1)
        d.walls(c - 1, 27, z1, c + 1, 27, z2, lambda x, y, z: "accent" if z in (z1, z2) else f"iron_trapdoor[facing={'west' if x < c else 'east'},half=bottom,open=true]")
        d.box(c - 1, 28, z1, c + 1, 28, z2, slab("roof"))

# Steel under the roof
for x in (21, 22, 34, 35):
    d.box(x, EAVES - 1, NORTH + 1, x, EAVES - 1, SOUTH - 1, STEEL)
for c in BAYS:
    for z in (18, 25, 31):
        d.box(c - 5, EAVES, z, c + 5, EAVES, z, BARS)
        for k in (0, 3):
            for x in {c - k, c + k}:
                d.box(x, EAVES, z, x, VAULT[k][0] - 1, z, BARS)
        d.set(c, EAVES, z, LAMP)
        d.set(c, EAVES + 1, z, CHAIN)


def lunette(side, plane, c, y1):
    """A great window under the vault, divided by piers and bars."""
    put = face(d, side, plane)
    for x in range(c - 5, c + 6):
        top = {0: 23, 1: 23, 2: 23, 3: 21, 4: 20, 5: 19}[abs(x - c)]
        for y in range(y1, top + 1):
            put(x, y, 0, "trim" if y == 18 else "accent" if abs(x - c) == 2 else GLASS)
        put(x, top + 1, 0, "trim")
        put(x, y1 - 1, 0, "trim"), put(x, y1 - 1, 1, slab("trim", top=True))


# North: three doors, each ten high and eleven wide
for c in BAYS:
    d.clear(c - 5, 1, NORTH, c + 5, 10, NORTH)
    d.box(c - 5, 0, NORTH, c + 5, 0, NORTH, STEEL)
    d.box(c - 5, 11, NORTH, c + 5, 11, NORTH, hazard)
    d.box(c - 6, 12, NORTH - 1, c + 6, 12, NORTH - 1, stairs("trim", "south", top=True))
    d.box(c - 6, 12, NORTH, c + 6, 12, NORTH, "trim")
    for x in (c - 3, c, c + 3):
        d.set(x, 11, NORTH - 1, LAMP)
for x in (8, 9, 21, 22, 34, 35, 47, 48):
    d.box(x, 1, NORTH - 1, x, 19, NORTH - 1, lambda x, y, z: hazard(x, y, z) if y <= 3 else "accent")
    d.box(x, 1, NORTH, x, 19, NORTH, lambda x, y, z: "foundation" if y <= 2 else "accent")
for x in (21, 34):
    d.box(x, 20, NORTH - 1, x + 1, 20, NORTH - 1, "roof")
for c in (15, 41):
    lunette("north", NORTH, c, 14)
d.box(22, 13, NORTH, 34, 19, NORTH, "accent")
diamond(d, "north", NORTH, 28, 18, 5, out=0, thick=2, ground="glass_pane")
diamond(d, "south", SOUTH, 28, 18, 5, out=0, thick=2, ground="glass_pane")

# The first door is shut, with a small one in it. The second stands open. The third hangs half way
for x in range(10, 21):
    for y in range(1, 11):
        d.set(x, y, NORTH, GLASS if y in (7, 8) and x not in (10, 15, 20) else hazard(x, y, 0) if y == 1 else PALE if x in (10, 15, 20) or y in (4, 9) else GREY)
d.door(13, 1, NORTH, "south", material="wood", open=True)
d.set(13, 3, NORTH, LAMP)
for x in range(36, 47):
    d.set(x, 9, NORTH, hazard(x, 9, 0)), d.set(x, 10, NORTH, PALE)
    d.set(x, 8, NORTH, slab("polished_blackstone", top=True))

# South wall: the middle bay goes right through; its doors are folded back into the court
d.clear(23, 1, SOUTH, 33, 10, SOUTH)
d.box(23, 0, SOUTH, 33, 0, SOUTH, STEEL)
d.box(23, 11, SOUTH, 33, 11, SOUTH, hazard)
d.box(22, 12, SOUTH + 1, 34, 12, SOUTH + 1, stairs("trim", "north", top=True))
d.box(22, 12, SOUTH, 34, 12, SOUTH, "trim")
for x in (25, 28, 31):
    d.set(x, 11, SOUTH + 1, LAMP)
for x in (22, 34):
    for z in range(37, 42):
        for y in range(1, 11):
            d.set(x, y, z, GLASS if y in (7, 8) and z != 39 else hazard(z, y, 0) if y == 1 else PALE if y in (4, 9) or z in (37, 41) else GREY)
for x in (21, 22, 34, 35):
    d.box(x, 11, SOUTH, x, 19, SOUTH, "accent")
for c in (15, 41):
    lunette("south", SOUTH, c, 14)

# West and east walls
for side, plane in (("west", WEST), ("east", EAST)):
    for z in (13, 18, 24, 30, 36):
        pier(d, side, plane, z, 1, 17)
    for z1, z2 in ((20, 22), (26, 28), (32, 34), (15, 16)):
        window(d, side, plane, z1, z2, 11, 16)
        window(d, side, plane, z1, z2, 4, 7)
    put = face(d, side, plane)
    for z in range(13, 37):
        put(z, 9, 0, "trim")


# ------------------------------------------------------------------------------------------------ Crane rails, gallery, glass box

for z, step in ((14, "north"), (34, "south")):
    d.box(9, 16, z, 47, 16, z + 1, lambda x, y, z: "smooth_stone" if x % 4 else STEEL)
for x in range(10, 48, 6):
    for z, other, side in ((14, 15, "north"), (35, 34, "south")):
        d.set(x, 15, z, STEEL)
        d.set(x, 14, z, stairs("polished_deepslate", side, top=True))
        d.set(x, 15, other, stairs("polished_deepslate", side, top=True))
for z in (16, 33):
    d.box(9, 15, z, 47, 16, z, lambda x, y, z: STEEL if y == 16 or x % 2 else BLACK)
    d.box(9, 17, z, 47, 17, z, "rail[shape=east_west]")
    for x in (9, 47):
        d.set(x, 17, z, ORANGE)
for x in range(12, 46, 8):
    d.set(x, 14, 16, LAMP)
    d.set(x, 14, 33, LAMP)

# The crane stands over the middle bay
d.box(28, 17, 16, 32, 17, 33, lambda x, y, z: ORANGE if x in (28, 30) else None)
d.box(31, 17, 16, 32, 17, 33, "smooth_stone")
d.box(28, 18, 16, 28, 18, 33, ORANGE)
d.box(30, 18, 16, 30, 18, 33, ORANGE)
d.clear(29, 17, 16, 29, 17, 33)
for z in (16, 33):
    d.box(27, 17, z, 33, 17, z, ORANGE)
    d.box(27, 18, z, 30, 18, z, BLACK)
    d.set(27, 17, z, BLACK)
    d.set(33, 17, z, BLACK)
d.box(32, 18, 17, 32, 18, 32, BARS)
d.box(28, 19, 22, 30, 19, 25, STEEL)
d.box(29, 19, 23, 29, 19, 24, "grindstone[face=floor,facing=east]")
d.set(28, 19, 22, LAMP), d.set(30, 19, 22, LAMP)
d.set(29, 18, 24, CHAIN), d.set(29, 18, 23, CHAIN)
d.box(29, 17, 31, 29, 18, 32, GREY)
# The wheel it was about to bring to the truck
for y in range(10, 19):
    for z in (23, 24):
        d.set(29, y, z, CHAIN)
d.box(28, 10, 23, 30, 10, 24, BLACK)
d.set(29, 10, 23, ORANGE), d.set(29, 10, 24, ORANGE)
for x in (28, 30):
    d.set(x, 9, 24, CHAIN)
wheel(d, 28, 4, 22, "x", width=3, out="west")
d.set(29, 9, 24, CHAIN)
# The crane driver's cab hangs below; the ladder goes down from the walkway
d.box(30, 13, 17, 33, 16, 21, lambda x, y, z: GLASS if y in (14, 15) and x != 30 else ORANGE if y == 13 else GREY)
d.clear(31, 14, 18, 32, 16, 20)
d.box(33, 16, 17, 33, 16, 21, ORANGE)
d.box(31, 17, 18, 32, 17, 20, "smooth_stone")
for y in range(14, 18):
    d.set(30, y, 18, ORANGE if y > 16 else GREY)
    d.set(31, y, 18, "ladder[facing=east]")
d.set(32, 14, 19, stairs("dark_oak", "north"))
d.set(32, 14, 20, "polished_blackstone")
d.set(32, 15, 20, "lever[face=floor,facing=south]")
d.set(31, 14, 20, "polished_blackstone")
d.set(31, 15, 20, "flower_pot")

# The gallery from the mess room, up to the foreman's box, up to the rails
d.box(9, 6, 34, 16, 6, 35, "smooth_stone")
d.box(22, 11, 34, 23, 11, 35, "smooth_stone")
d.box(33, 11, 34, 34, 11, 35, "smooth_stone")
d.box(9, 7, 33, 16, 7, 33, BARS)
d.box(9, 6, 33, 16, 6, 33, STEEL)
d.set(9, 7, 33, BARS)
for x in (11, 15):
    d.set(x, 5, 35, stairs("polished_deepslate", "south", top=True))
d.flight(17, 7, 34, "east", 5, width=2, material="polished_andesite", under=STEEL)
for i in range(5):
    d.set(17 + i, 7 + i, 33, STEEL)
    d.set(17 + i, 8 + i, 33, BARS)
d.box(22, 11, 33, 23, 11, 33, STEEL), d.box(22, 12, 33, 23, 12, 33, BARS)
# Glass box
d.box(24, 11, 31, 32, 11, 35, "wood")
d.box(24, 10, 31, 32, 10, 31, ORANGE)
d.walls(24, 12, 31, 32, 14, 35, GLASS)
d.box(24, 12, 35, 32, 14, 35, WHITE)
for x in (24, 28, 32):
    d.box(x, 12, 31, x, 14, 31, STEEL)
d.box(24, 15, 31, 32, 15, 35, STEEL)
d.box(24, 16, 31, 32, 16, 32, slab("smooth_stone"))
for x in (24, 32):
    d.clear(x, 12, 34, x, 13, 34)
    d.set(x, 14, 34, STEEL)
d.box(26, 12, 32, 30, 12, 32, slab("wood", top=True))
d.set(25, 12, 32, "barrel[facing=up]")
d.set(25, 13, 32, "potted_cactus")
d.set(28, 12, 33, stairs("dark_oak", "south"))
d.set(27, 13, 32, "flower_pot")
d.set(29, 13, 32, "white_carpet")
d.set(30, 13, 32, "lever[face=floor,facing=north]")
d.set(26, 12, 35, "chiseled_bookshelf[facing=north]")
d.loot(31, 12, 32, "office", "south")
d.set(28, 14, 34, LAMP)
d.set(30, 13, 35, "target")
d.box(33, 11, 33, 34, 11, 33, STEEL), d.box(33, 12, 33, 34, 12, 33, BARS)
d.flight(34, 12, 35, "east", 5, material="polished_andesite", under=STEEL)
d.set(34, 12, 34, BARS)
for i in range(1, 4):
    d.set(34 + i, 12 + i, 34, BARS)
    d.set(34 + i, 11 + i, 34, STEEL)
# A door from the landing to the roof of the mess room
d.door(22, 12, SOUTH, "north", open=True)
d.box(20, 11, 37, 23, 11, 38, "smooth_stone")
d.clear(21, 12, 37, 23, 12, 38)
d.box(21, 12, 39, 23, 12, 39, BARS), d.box(24, 11, 37, 24, 11, 39, STEEL), d.box(24, 12, 37, 24, 12, 39, BARS)
d.box(21, 11, 39, 24, 11, 39, STEEL)
# From there a ladder up to the gutter between the roofs
d.clear(21, 19, 37, 21, 20, 37)
for y in range(12, 21):
    d.set(21, y, 37, "ladder[facing=south]")

# Ladders: from the floor to the rails in the north-east, and out onto the roof in the north
for y in range(1, 17):
    d.set(47, y, 14, "ladder[facing=west]")
d.clear(21, 19, 14, 22, 20, 14)
d.set(22, 20, 14, "roof"), d.set(22, 19, 14, STEEL)
for y in range(17, 21):
    d.set(21, y, 14, "ladder[facing=south]")


# ------------------------------------------------------------------------------------------------ Inspection pit, and the way under the floor

d.box(26, 0, 17, 30, 0, 31, ORANGE)
d.box(26, -4, 17, 30, -1, 31, GREY)
d.dig(27, -2, 18, 29, 0, 30)
d.box(27, -3, 18, 29, -3, 30, lambda x, y, z: "smooth_stone" if x != 28 else "polished_blackstone")
for i in range(3):
    for x in (27, 28, 29):
        for z, side in ((18 + i, "north"), (30 - i, "south")):
            d.set(x, -i, z, stairs("polished_andesite", side))
            d.box(x, -3, z, x, -i - 1, z, "polished_andesite") if i < 3 else None
for z in (22, 24, 26):
    d.set(26, -1, z, LAMP)
d.set(30, -1, 26, LAMP)
d.set(27, -2, 24, "cauldron")
d.set(27, -2, 25, "barrel[facing=east]")
d.set(27, -2, 23, stairs("dark_oak", "west"))
# The tunnel to the truck
d.box(30, -4, 22, 42, 0, 25, lambda x, y, z: None if y == 0 else GREY)
d.dig(30, -2, 23, 41, -1, 24)
d.box(30, -3, 23, 41, -3, 24, "polished_blackstone")
for x in range(31, 41, 3):
    d.set(x, -1, 24, "iron_trapdoor[facing=north,half=top,open=false]")
d.box(31, -1, 22, 40, -1, 22, "waxed_copper_block")
d.set(36, -2, 24, "barrel[facing=up]")
d.loot(41, -2, 24, "tools", "west")


# ------------------------------------------------------------------------------------------------ The truck

def truck(x0, y0, z0):
    """Nine wide, fourteen long and eight high, its nose to the north."""
    put = lambda u, h, v, block: d.set(x0 + u, y0 + h, z0 + v, block)
    fill = lambda u1, h1, v1, u2, h2, v2, block: d.box(x0 + u1, y0 + h1, z0 + v1, x0 + u2, y0 + h2, z0 + v2, block)
    # Frame, axles
    fill(3, 1, 5, 5, 2, 13, GREY)
    fill(3, 1, 0, 3, 1, 5, GREY), fill(5, 1, 0, 5, 1, 5, GREY)
    fill(2, 2, 4, 6, 2, 4, STEEL)
    fill(2, 2, 10, 6, 2, 10, STEEL)
    fill(3, 1, 9, 5, 3, 11, DARK)
    # Wheels; the one at the back on the near side is off
    for u, v, w, side in ((0, 2, 2, "west"), (7, 2, 2, "east"), (6, 8, 3, "east")):
        wheel(d, x0 + u, y0, z0 + v, "x", width=w, out=side)
    fill(1, 2, 9, 2, 2, 11, STEEL), fill(1, 1, 10, 2, 3, 10, STEEL)
    put(0, 2, 10, "grindstone[face=wall,facing=west]")
    # Jacks
    for u, v in ((3, 0), (5, 0), (2, 8), (2, 12), (6, 13), (3, 13)):
        d.set(x0 + u, 1, z0 + v, "orange_terracotta")
        if u == 2:
            d.set(x0 + u, 2, z0 + v, "polished_deepslate_wall"), d.set(x0 + u, 3, z0 + v, "polished_deepslate_wall"), d.set(x0 + u, 4, z0 + v, STEEL)
        elif v == 13:
            d.set(x0 + u, 2, z0 + v, "polished_deepslate_wall")
    # Nose: bumper, the empty place of the engine, wings
    fill(0, 1, 0, 2, 1, 1, ORANGE), fill(6, 1, 0, 8, 1, 1, ORANGE)
    for u in (0, 1, 7, 8):
        put(u, 1, 0, hazard(u, 0, 0))
    fill(2, 2, 0, 2, 4, 1, ORANGE), fill(6, 2, 0, 6, 4, 1, ORANGE)
    fill(2, 3, 2, 2, 4, 5, ORANGE), fill(6, 3, 2, 6, 4, 5, ORANGE)
    fill(0, 2, 0, 1, 3, 0, ORANGE), fill(7, 2, 0, 8, 3, 0, ORANGE)
    put(0, 3, 0, LAMP), put(1, 3, 0, LAMP), put(7, 3, 0, LAMP), put(8, 3, 0, LAMP)
    fill(3, 2, 5, 5, 4, 5, STEEL)
    for u, h in ((3, 3), (5, 3), (3, 4), (5, 4)):
        put(u, h, 4, "waxed_copper_block" if h == 3 else "lever[face=wall,facing=north]")
    # Deck and mudguards
    fill(0, 5, 0, 8, 5, 6, lambda x, y, z: STEEL if (x + z) % 2 else GREY)
    fill(0, 5, 0, 8, 5, 0, ORANGE), fill(0, 5, 1, 0, 5, 6, ORANGE), fill(8, 5, 1, 8, 5, 6, ORANGE)
    for u in range(1, 9):
        if u != 7:
            put(u, 6, 0, BARS)
    fill(8, 6, 0, 8, 6, 4, BARS)
    # Cab, on the near side
    fill(0, 6, 1, 3, 7, 4, GLASS)
    for u, v in ((0, 1), (3, 1), (0, 4), (3, 4)):
        fill(u, 6, v, u, 7, v, WHITE)
    fill(0, 6, 2, 0, 6, 3, WHITE)
    fill(1, 6, 2, 2, 7, 3, None)
    d.clear(x0 + 1, y0 + 6, z0 + 2, x0 + 2, y0 + 7, z0 + 3)
    d.clear(x0 + 3, y0 + 6, z0 + 3, x0 + 3, y0 + 7, z0 + 3)
    d.door(x0 + 3, y0 + 6, z0 + 3, "west", open=True)
    put(1, 6, 3, stairs("dark_oak", "south"))
    put(1, 6, 1, STEEL), put(2, 6, 1, STEEL)
    put(2, 7, 1, GLASS)
    # Body: a deep tray with black ribs and a roof over the cab
    fill(0, 8, 0, 8, 8, 5, ORANGE)
    fill(0, 8, 0, 8, 8, 0, hazard)
    fill(0, 5, 7, 8, 8, 7, ORANGE), fill(0, 6, 6, 8, 8, 6, ORANGE)
    fill(1, 4, 7, 7, 4, 13, STEEL)
    fill(0, 5, 7, 0, 8, 12, lambda x, y, z: BLACK if z % 2 and y < 8 else ORANGE)
    fill(8, 5, 7, 8, 8, 12, lambda x, y, z: BLACK if z % 2 and y < 8 else ORANGE)
    for u in (0, 8):
        fill(u, 5, 13, u, 6, 13, ORANGE)
        fill(u, 4, 7, u, 4, 13, stairs("polished_blackstone", "east" if u == 0 else "west", top=True))
    fill(1, 5, 7, 7, 7, 7, None)
    fill(1, 7, 7, 7, 7, 7, STEEL), fill(1, 6, 7, 7, 6, 7, STEEL), fill(1, 5, 7, 7, 5, 7, STEEL)
    for u, v in ((2, 8), (3, 8), (4, 8), (6, 8), (5, 9), (2, 9)):
        put(u, 5, v, "cobblestone" if u % 2 else "raw_iron_block" if u == 6 else slab("cobblestone"))
    # The way up through it: from the tunnel, past where the engine was, to the deck
    for y in range(-2, y0 + 6):
        if 1 <= y < y0 + 1:
            d.set(x0 + 4, y, z0 + 4, STEEL)
        d.set(x0 + 4, y, z0 + 3, "ladder[facing=north]") if y > -3 else None
    d.box(x0 + 4, y0 + 1, z0 + 4, x0 + 4, y0 + 5, z0 + 4, STEEL)
    d.set(x0 + 4, -1, z0 + 4, GREY), d.set(x0 + 4, -2, z0 + 4, GREY), d.set(x0 + 4, 0, z0 + 4, STEEL)
    # Ladder on the far side of the nose
    for y in range(1, y0 + 6):
        d.set(x0 + 7, y, z0 - 1, "ladder[facing=north]")
        if d.get(x0 + 7, y, z0) is None:
            d.set(x0 + 7, y, z0, STEEL)
    # From the deck onto the roof over the cab, and from there down into the tray
    for h in (6, 7, 8):
        put(5, h, 5, "ladder[facing=north]")
    d.clear(x0 + 5, y0 + 8, z0 + 4, x0 + 5, y0 + 8, z0 + 4)


truck(37, 2, 20)
# Work stairs behind the truck, up into the tray
d.box(37, 6, 34, 41, 6, 34, "smooth_stone")
d.flight(46, 1, 34, "west", 6, material="polished_andesite", under=STEEL)
for x in range(37, 42):
    d.set(x, 7, 35, BARS)
    d.set(x, 6, 35, STEEL)
d.set(37, 7, 34, BARS)
for x in (37, 40):
    d.box(x, 1, 35, x, 5, 35, "polished_deepslate_wall")

# Its engine, on a stand before it
for x in (38, 44):
    for z in (15, 17):
        d.box(x, 1, z, x, 2, z, hazard)
d.box(38, 2, 16, 44, 2, 16, ORANGE)
d.box(39, 3, 15, 43, 3, 17, "smooth_stone")
d.box(39, 2, 15, 43, 2, 17, GREY)
for x in range(39, 44):
    d.set(x, 4, 15, "piston[facing=up]"), d.set(x, 4, 17, "piston[facing=up]")
    d.set(x, 4, 16, "waxed_cut_copper")
    d.set(x, 5, 16, BARS)
d.set(38, 3, 16, "blast_furnace[facing=west]"), d.set(44, 3, 16, "grindstone[face=wall,facing=east]")
d.set(44, 4, 16, "hopper")
# Trolley with the covers that came off
d.box(46, 1, 20, 46, 1, 23, slab("polished_blackstone", top=True))
d.set(46, 2, 21, "orange_carpet"), d.set(46, 2, 22, "orange_carpet"), d.set(46, 2, 20, "flower_pot")
d.set(36, 1, 17, "crafting_table"), d.set(36, 2, 17, "lever[face=floor,facing=north]")


# ------------------------------------------------------------------------------------------------ West bay: tyres in front, welding behind

# The tyre press: a wheel lies in it, half off its rim
wheel(d, 13, 2, 17, "y", width=2)
d.box(13, 1, 17, 17, 1, 21, lambda x, y, z: STEEL if 14 <= x <= 16 and 18 <= z <= 20 else None)
d.box(15, 3, 19, 15, 3, 19, ORANGE)
for x, z in ((12, 19), (18, 19)):
    d.box(x, 1, z, x, 7, z, hazard)
d.box(12, 8, 19, 18, 8, 19, ORANGE)
d.box(15, 5, 19, 15, 7, 19, STEEL), d.set(15, 4, 19, "polished_deepslate_wall")
d.set(15, 2, 19, STEEL)
d.set(19, 1, 20, "polished_blackstone"), d.set(19, 2, 20, "lever[face=floor,facing=west]")
# Small tyres on a rack, and the cage for pumping them up
for y in (1, 3, 5):
    for z in range(15, 19):
        d.set(9, y, z, BLACK)
        d.set(9, y + 1, z, slab("smooth_stone"))
wheel(d, 9, 1, 20, "x", width=2, out="east")
d.box(11, 1, 20, 11, 4, 20, BARS), d.box(11, 1, 24, 11, 4, 24, BARS), d.box(9, 6, 20, 11, 6, 24, BARS), d.box(11, 5, 20, 11, 5, 24, BARS)
# Welding: a cracked side panel of a tray on trestles, screens, bottles
for z in range(26, 32):
    d.box(20, 1, z, 20, 2, z, "black_stained_glass_pane") if z != 28 else None
d.box(15, 1, 25, 19, 2, 25, "black_stained_glass_pane")
d.box(12, 2, 27, 17, 2, 30, lambda x, y, z: ORANGE if (x - 12) != (z - 26) else "waxed_exposed_cut_copper")
for x, z in ((12, 27), (17, 27), (12, 30), (17, 30)):
    d.set(x, 1, z, STEEL)
d.box(12, 2, 29, 17, 2, 29, BLACK)
d.set(19, 1, 30, "smithing_table"), d.set(19, 1, 29, "anvil[facing=north]"), d.set(19, 1, 31, "cauldron")
for z, colour in ((27, "light_blue_terracotta"), (28, "red_terracotta"), (29, "light_blue_terracotta")):
    d.box(9, 1, z, 9, 2, z, colour)
    d.set(9, 3, z, "lever[face=floor,facing=north]")
d.set(9, 1, 30, "barrel[facing=east]"), d.set(9, 1, 31, "crafting_table"), d.set(9, 2, 31, "grindstone[face=floor,facing=east]")
d.loot(9, 1, 25, "tools", "east")
# Middle: benches by the pillars
d.box(24, 1, 20, 24, 1, 22, slab("wood", top=True)), d.set(24, 2, 20, "lever[face=floor,facing=north]")
d.set(33, 1, 28, "barrel[facing=up]"), d.set(33, 1, 29, "barrel[facing=west]"), d.set(33, 2, 28, "iron_trapdoor[facing=west,half=bottom,open=false]")


# ------------------------------------------------------------------------------------------------ Tool store, mess room over it

d.box(9, 0, 37, 19, 0, 45, lambda x, y, z: "polished_andesite" if x <= 12 else "smooth_stone")
d.walls(8, 1, 36, 20, 11, 46, lambda x, y, z: ("foundation" if y <= 1 else "wall") if z > 36 else None)
d.box(8, 6, 37, 20, 6, 46, lambda x, y, z: "trim" if x in (8, 20) or z == 46 else "floor")
d.box(8, 11, 37, 20, 11, 46, "flat_roof")
d.walls(8, 12, 37, 20, 12, 46, lambda x, y, z: None if z == 37 else "trim_wall" if (x + z) % 4 else "trim")
d.box(7, 11, 37, 7, 11, 47, slab("trim", top=True)), d.box(21, 11, 40, 21, 11, 47, slab("trim", top=True)), d.box(8, 11, 47, 20, 11, 47, slab("trim", top=True))
d.clear(20, 12, 37, 20, 12, 38)
for x in (8, 14, 20):
    pier(d, "south", 46, x, 1, 9)
for z in (41, 46):
    pier(d, "west", 8, z, 1, 9)
pier(d, "east", 20, 46, 1, 9)
for a1, a2 in ((9, 12), (16, 18)):
    window(d, "south", 46, a1, a2, 8, 9)
window(d, "south", 46, 16, 18, 2, 4)
for z1, z2 in ((38, 39), (43, 44)):
    window(d, "west", 8, z1, z2, 8, 9), window(d, "west", 8, z1, z2, 3, 4)
window(d, "east", 20, 43, 44, 8, 9), window(d, "east", 20, 43, 44, 2, 4)
# Ways in: from the hall, from the south, from the court
d.clear(11, 1, 36, 12, 3, 36), d.clear(11, 1, 46, 11, 2, 46)
d.box(10, 4, 47, 12, 4, 47, slab("trim")), d.set(11, 3, 47, LAMP), d.set(11, 4, 47, "trim"), d.box(10, 3, 47, 10, 3, 47, slab("trim", top=True)), d.set(12, 3, 47, slab("trim", top=True))
d.door(11, 1, 46, "north", open=True)
d.door(20, 1, 40, "west", open=True)
d.set(21, 3, 40, LAMP)
d.box(13, 1, 37, 13, 5, 45, PALE)
d.clear(13, 1, 42, 13, 2, 42), d.door(13, 1, 42, "east", open=True)
# Counter to the hall
d.clear(15, 1, 36, 18, 3, 36)
d.box(15, 1, 36, 18, 1, 36, "wood"), d.set(18, 2, 36, BARS), d.set(15, 2, 36, BARS), d.box(15, 3, 36, 18, 3, 36, BARS)
d.set(16, 2, 36, "stone_button[face=floor,facing=north]")
# Shelves of tools
for z in (39, 40):
    for y in (1, 3):
        d.set(14, y, z, "barrel[facing=east]" if z == 39 else "chiseled_bookshelf[facing=east]")
        d.set(14, y + 1, z, slab("wood", top=True) if y == 1 else None)
d.box(14, 1, 45, 19, 1, 45, "wood"), d.box(14, 2, 45, 15, 3, 45, "barrel[facing=north]")
d.set(17, 2, 45, "anvil[facing=east]"), d.set(19, 2, 45, "grindstone[face=floor,facing=north]"), d.set(16, 1, 45, "smithing_table")
d.box(19, 1, 37, 19, 1, 38, "barrel[facing=west]"), d.box(19, 2, 37, 19, 2, 38, "barrel[facing=west]")
for z in range(37, 41):
    d.set(19 if z > 38 else 18, 3, z, "tripwire_hook[facing=west]") if z > 38 and z != 40 else None
d.box(16, 1, 41, 17, 1, 42, "wood"), d.set(16, 2, 41, "lever[face=floor,facing=east]"), d.set(17, 2, 42, "white_carpet")
d.loot(14, 1, 37, "tools", "south")
d.set(16, 5, 40, LAMP), d.set(11, 5, 41, LAMP)
d.flight(9, 1, 44, "north", 6, width=2, under="wood")
locker(d, 12, 1, 38, "west"), locker(d, 12, 1, 39, "west")

d.box(14, 5, 37, 19, 5, 45, lambda x, y, z: d.get(x, y, z) or slab("smooth_quartz", top=True))

# Mess room
d.box(9, 7, 37, 19, 10, 45, None)
d.box(9, 7, 45, 9, 7, 45, "wood_fence")
d.box(11, 7, 40, 11, 7, 45, "wood_fence")
d.box(9, 7, 45, 10, 7, 45, "wood_fence")
d.door(12, 7, 36, "north", open=True)
d.clear(15, 8, 36, 18, 9, 36), d.box(15, 8, 36, 18, 9, 36, GLASS)
for z in range(38, 45):                                    # the long table, still laid
    d.set(16, 7, z, "stripped_spruce_log[axis=z]")
    d.set(15, 7, z, stairs("spruce", "west")), d.set(17, 7, z, stairs("spruce", "east"))
for z, thing in ((38, "flower_pot"), (39, "white_carpet"), (40, "flower_pot"), (41, "cake[bites=5]"), (43, "flower_pot"), (44, "potted_dandelion")):
    d.set(16, 8, z, thing)
d.set(15, 7, 43, None), d.clear(15, 7, 43, 15, 7, 43)      # somebody took a chair away: it stands by the window, with a cup
d.set(18, 7, 45, stairs("spruce", "north")), d.set(19, 7, 45, slab("spruce", top=True)), d.set(19, 8, 45, "flower_pot")
d.set(13, 9, 45, "target")
for z, block in ((38, "smoker[facing=west]"), (39, "smooth_stone"), (40, "water_cauldron[level=2]"), (41, "barrel[facing=west]")):
    d.set(19, 7, z, block)
d.set(19, 8, 41, "flower_pot")
d.set(19, 7, 37, "quartz_block"), d.set(19, 8, 37, "quartz_block")
d.loot(14, 7, 37, "kitchen", "south")
for z in (39, 43):
    d.set(16, 10, z, LAMP)
d.set(13, 7, 45, None)
d.box(9, 10, 37, 19, 10, 45, lambda x, y, z: d.get(x, y, z) or slab("smooth_quartz", top=True))
d.box(13, 7, 38, 13, 7, 44, "orange_carpet"), d.box(14, 7, 38, 14, 7, 44, lambda x, y, z: "black_carpet" if z > 37 else None)
for x, colour in ((9, "orange"), (10, "gray"), (11, "orange")):      # jackets on their hooks
    d.set(x, 9, 37, f"{colour}_wall_banner[facing=south]")
locker(d, 19, 7, 43, "west") if d.get(19, 7, 43) is None and d.get(18, 7, 43) is None else None
# The roof: two chairs towards the evening
for x in (11, 13):
    d.set(x, 12, 44, stairs("spruce", "north"))
d.set(12, 12, 44, "barrel[facing=up]"), d.set(12, 13, 44, "flower_pot")
d.box(16, 12, 42, 18, 12, 44, "accent"), d.box(16, 13, 42, 18, 13, 44, slab("trim"))


# ------------------------------------------------------------------------------------------------ Oil store, boiler house, chimney

d.box(37, 0, 37, 47, 0, 45, lambda x, y, z: "smooth_stone" if x < 42 else "polished_blackstone" if z % 2 else GREY)
d.walls(36, 1, 36, 48, 8, 46, lambda x, y, z: ("foundation" if y <= 1 else "wall") if z > 36 else None)
d.box(36, 8, 37, 48, 8, 46, "flat_roof")
d.walls(36, 9, 37, 48, 9, 46, lambda x, y, z: None if z == 37 else slab("trim"))
d.walls(36, 8, 37, 48, 8, 46, lambda x, y, z: None if z == 37 else "trim")
for x in (36, 42, 48):
    pier(d, "south", 46, x, 1, 6)
pier(d, "east", 48, 46, 1, 6), pier(d, "west", 36, 46, 1, 6)
window(d, "south", 46, 44, 46, 3, 5, glass=BARS)
window(d, "west", 36, 43, 45, 3, 5)
d.box(42, 1, 37, 42, 7, 45, "wall")
d.clear(42, 1, 39, 42, 3, 39)
d.clear(38, 1, 36, 39, 3, 36), d.clear(44, 1, 36, 46, 4, 36)
d.door(36, 1, 40, "east", open=True), d.set(35, 3, 40, LAMP)
d.clear(48, 1, 41, 48, 3, 42), d.set(49, 4, 41, LAMP), d.set(49, 4, 42, slab("trim"))
# Boiler, burning what came out of the sumps, and its chimney
for y in range(1, 28):
    wide = 2 if y <= 10 else 1
    for x in range(39 - wide, 39 + wide + 1):
        for z in range(44 - wide, 44 + wide + 1):
            if z <= 46 and (y > 7 or x > 36 and z <= 45):
                if y <= 7 and z < 43:
                    continue
                edge = max(abs(x - 39), abs(z - 44)) == wide
                if y > 10 and not edge:
                    continue
                d.set(x, y, z, "trim" if y == 10 else ORANGE if y in (21, 22) else BLACK if y in (23, 24) else "foundation" if y < 10 else "accent")
for x, z, side in ((38, 43, "south"), (39, 43, "south"), (40, 43, "south"), (38, 45, "north"), (39, 45, "north"), (40, 45, "north"), (38, 44, "east"), (40, 44, "west")):
    d.set(x, 28, z, stairs("trim", opposite(side), top=False))
d.set(39, 1, 42, "blast_furnace[facing=north]"), d.set(38, 1, 42, "furnace[facing=north]"), d.set(40, 1, 42, "furnace[facing=north]")
d.box(38, 2, 42, 40, 2, 42, "waxed_cut_copper"), d.set(39, 3, 42, "waxed_copper_block")
d.box(41, 3, 42, 41, 3, 44, "waxed_copper_block"), d.set(41, 3, 41, "waxed_copper_block"), d.set(41, 2, 41, "waxed_copper_block"), d.set(41, 1, 41, "cauldron")
d.set(37, 1, 37, "barrel[facing=up]"), d.loot(41, 1, 37, "warehouse", "south")
d.set(37, 1, 38, stairs("spruce", "west"))
d.set(39, 7, 39, LAMP), d.set(45, 7, 41, LAMP)
# Drums on racks, pumps, a tray under the taps
for x in range(43, 48):
    for y in (1, 3):
        d.set(x, y, 45, ("orange_terracotta", "blue_terracotta", "orange_terracotta", "green_terracotta", BLACK)[x - 43])
        d.set(x, y + 1, 45, slab("polished_blackstone", top=False))
        d.set(x, y, 44, "tripwire_hook[facing=north]") if x % 2 else None
for x, z, colour in ((43, 41, "orange"), (43, 42, "orange"), (47, 37, "blue"), (47, 38, "black"), (47, 39, "green")):
    drum(d, x, 1, z, colour)
d.set(43, 1, 37, "hopper"), d.set(43, 2, 37, "waxed_copper_block"), d.set(43, 1, 38, "cauldron")
# Roof
d.box(44, 9, 40, 46, 10, 42, "accent"), d.box(44, 11, 40, 46, 11, 42, slab("trim"))
for z in (40, 41, 42):
    d.set(43, 10, z, f"iron_trapdoor[facing=west,half=bottom,open=true]")
for y in range(1, 9):
    d.set(49, y, 44, "ladder[facing=east]")
d.clear(48, 9, 44, 48, 9, 44)


# ------------------------------------------------------------------------------------------------ West strip: fuel, tank, spare wheels

# The tank lies in its basin
d.box(0, 0, 15, 6, 0, 28, GREY)
d.walls(0, 1, 15, 6, 1, 28, "foundation")
for z in range(17, 27):
    for x in range(1, 6):
        for y in range(2, 7):
            k = (x in (1, 5)) + (y in (2, 6))
            if k == 2:
                d.set(x, y, z, stairs("smooth_quartz", "east" if x == 1 else "west", top=y == 2))
            else:
                d.set(x, y, z, ORANGE if z in (19, 24) else WHITE)
for z in (18, 25):
    d.box(2, 1, z, 4, 1, z, "foundation")
diamond(d, "north", 17, 3, 4, 1, out=0)
d.set(3, 4, 17, WHITE)
for y in range(2, 7):
    d.set(3, y, 27, "ladder[facing=south]")
d.set(3, 1, 27, "foundation"), d.set(3, 1, 28, "foundation"), d.set(3, 1, 29, slab("trim"))
d.box(2, 7, 18, 2, 7, 25, BARS), d.box(4, 7, 18, 4, 7, 25, BARS), d.set(3, 7, 18, "waxed_copper_block"), d.set(3, 8, 18, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
d.box(3, 1, 12, 3, 1, 16, "waxed_copper_block"), d.set(3, 2, 16, "waxed_copper_block"), d.set(3, 3, 16, "waxed_copper_block")
# Fuel stand
d.box(0, 0, 2, 7, 0, 13, "paving")
d.box(2, 1, 5, 4, 1, 11, "trim_slab[type=bottom]")
for z in (6, 10):
    d.box(3, 1, z, 3, 2, z, ORANGE), d.set(3, 3, z, LAMP)
    d.set(3, 2, z + 1, "tripwire_hook[facing=south]")
    d.set(4, 2, z, "stone_button[face=wall,facing=east]")
    d.set(2, 2, z, "lever[face=wall,facing=west]")
d.set(3, 1, 8, "barrel[facing=up]")
for z in (4, 12):
    d.box(3, 1, z, 3, 6, z, STEEL)
d.box(0, 7, 2, 7, 7, 13, lambda x, y, z: (ORANGE if (x + z) % 4 < 3 else BLACK) if x in (0, 7) or z in (2, 13) else "smooth_stone")
d.box(1, 8, 3, 6, 8, 12, slab("roof"))
for x in (1, 6):
    for z in (5, 8, 11):
        d.set(x, 7, z, LAMP)
# The long arm for the big ones
d.box(6, 1, 1, 6, 8, 1, STEEL), d.box(6, 8, 1, 11, 8, 1, ORANGE), d.box(11, 5, 1, 11, 7, 1, CHAIN), d.set(11, 4, 1, "hopper")
d.set(6, 9, 1, LAMP)

# Spare wheels: three piles, one of them with a way down inside
for x, z, n in ((1, 31, 3), (1, 37, 2), (1, 43, 1)):
    for i in range(n):
        wheel(d, x, 1 + 2 * i, z, "y", width=2, hub=BLACK)
for y in range(1, 7):
    d.set(3, y, 33, "ladder[facing=east]")
d.loot(3, 1, 39, "warehouse", "south"), d.clear(3, 1, 39, 3, 4, 39)
for y in range(2, 5):
    d.set(3, y, 39, "ladder[facing=north]")
# A short ladder onto the lowest pile, for whoever wants to climb about on them
for y in range(1, 4):
    d.set(3, y, 48, "ladder[facing=south]")
# Two stand upright against the wall of the mess room, one leans on the pile
wheel(d, 1, 1, 50, "z", width=2, out="south")
wheel(d, 1, 3, 43, "y", width=1, hub=GREY)
d.box(3, 1, 45, 3, 2, 45, BLACK)
d.set(3, 4, 42, slab("spruce")), d.set(3, 5, 36, "spruce_planks")      # planks from pile to pile
d.set(6, 1, 36, slab("trim")), d.set(6, 1, 35, "trim_stairs[facing=north,half=bottom]")


# ------------------------------------------------------------------------------------------------ East strip: scrap in bins

def bin_(z1, number):
    for z in (z1, z1 + 8):
        d.box(51, 1, z, 56, 3, z, "foundation"), d.box(51, 4, z, 56, 4, z, slab("trim"))
        d.set(51, 3, z, ORANGE), d.set(51, 2, z, BLACK)
    d.box(56, 1, z1, 56, 3, z1 + 8, lambda x, y, z: "foundation" if (z - z1) % 4 == 0 or y == 1 else "accent" if y == 2 else "wall")
    d.box(56, 4, z1, 56, 4, z1 + 8, lambda x, y, z: hazard(0, 0, z) if (z - z1) % 4 == 0 else slab("trim"))


def heap(z1, pick, top=4):
    for x in range(51, 56):
        for z in range(z1 + 1, z1 + 8):
            h = min(top, (x - 50) * 0.9) - abs(z - z1 - 4) * 0.45 + ((x * 5 + z * 3) % 4) * 0.35
            for y in range(1, int(h) + 1):
                d.set(x, y, z, pick(x, y, z))


for i, z in enumerate((14, 22, 30, 38)):
    bin_(z, i)
heap(14, lambda x, y, z: ("waxed_weathered_cut_copper", "waxed_exposed_copper", "waxed_cut_copper", "waxed_oxidized_cut_copper")[(x * 3 + y + z * 2) % 4])
heap(22, lambda x, y, z: (STEEL, "iron_trapdoor[facing=east,half=top,open=false]", "smooth_stone", GREY, "andesite")[(x + y * 2 + z * 3) % 5] if y < 3 else "smooth_stone")
heap(30, lambda x, y, z: BLACK if (x + z + y) % 3 else "polished_blackstone", top=3)
heap(38, lambda x, y, z: (ORANGE, "orange_terracotta", "brown_terracotta", BLACK)[(x * 2 + y + z) % 4])
for x, z in ((53, 25), (54, 28), (52, 27)):
    d.box(x, 3, z, x, 5, z, CHAIN) if d.get(x, 3, z) is None and d.get(x, 2, z) else None
d.line(52, 2, 41, 55, 6, 43, STEEL)                          # an arm sticks out of the heap
d.loot(55, 1, 31, "warehouse", "west")
d.clear(54, 1, 31, 54, 3, 31), d.clear(53, 1, 31, 53, 3, 31), d.clear(52, 1, 31, 52, 3, 31), d.clear(51, 1, 31, 51, 3, 31), d.clear(55, 2, 31, 55, 4, 31)
# North-east: a length of crawler track laid out on the ground, and wheels that wait to be fitted
for z in range(2, 12):
    d.box(51, 1, z, 55, 1, z, slab("polished_blackstone") if z % 2 else STEEL)
    d.set(53, 1, z, "deepslate_tiles")
wheel(d, 46, 1, 1, "z", width=2, out="south")
wheel(d, 40, 1, 1, "z", width=2, out="south")
d.box(39, 1, 2, 39, 1, 2, "stripped_spruce_log[axis=x]"), d.set(45, 1, 2, "stripped_spruce_log[axis=x]"), d.set(51, 1, 1, "stripped_spruce_log[axis=x]")


# ------------------------------------------------------------------------------------------------ South yard: small vehicles, the bucket

for x, kind, colour in ((8, "pickup", ORANGE), (12, "van", WHITE), (16, "tanker", ORANGE)):
    d.paste(vehicle(kind, colour), x, 1, 47 if kind == "tanker" else 48, turns=2)
for x in (7, 11, 15, 19):
    d.box(x, 0, 48, x, 0, 55, WHITE)
d.paste(vehicle("forklift"), 24, 1, 39, turns=1)


def bucket(x0, z0):
    """The bucket of a face shovel, set down with its mouth to the south. Nine wide, seven deep, seven high."""
    d.box(x0, 1, z0, x0 + 8, 1, z0 + 6, STEEL)
    for z in range(z0, z0 + 7):
        h = 7 - max(0, z - z0 - 2)
        for x in (x0, x0 + 8):
            d.box(x, 1, z, x, h, z, lambda x, y, zz: ORANGE if y < h else BLACK)
    for x in range(x0, x0 + 9):
        d.box(x, 1, z0, x, 6, z0, ORANGE), d.set(x, 7, z0, BLACK)
        d.set(x, 6, z0 + 1, stairs("polished_blackstone", "north", top=True)) if 0 < x - x0 < 8 else None
        d.set(x, 2, z0 + 1, stairs("polished_blackstone", "north")) if 0 < x - x0 < 8 else None
    for x in range(x0, x0 + 9, 2):                           # teeth
        d.set(x, 1, z0 + 7, stairs("polished_andesite", "north"))
    for x in (x0 + 2, x0 + 6):                               # lugs for the arm
        d.box(x, 3, z0 - 1, x, 6, z0 - 1, STEEL)
    d.box(x0 + 3, 5, z0 - 1, x0 + 5, 5, z0 - 1, DARK)
    d.clear(x0 + 4, 2, z0 + 1, x0 + 4, 2, z0 + 1)


bucket(39, 48)
# Where they went to smoke
d.box(41, 2, 50, 43, 2, 50, slab("spruce")), d.set(45, 2, 50, "barrel[facing=up]"), d.set(45, 3, 50, "flower_pot"), d.set(46, 2, 51, "cauldron")
d.set(40, 2, 53, slab("polished_blackstone"))

# Edges: a fence with posts, open to both roads
for x in range(0, 57):
    if x < 7 or 36 <= x < 39 or x > 48:
        if x != 20:
            d.set(x, 1, 56, "foundation" if x in (0, 6, 36, 38, 49, 56) else BARS)
            d.set(x, 2, 56, slab("trim") if x in (0, 6, 36, 38, 49, 56) else BARS)
for z in list(range(29, 56)):
    d.set(0, 1, z, "foundation" if z % 6 == 0 else BARS), d.set(0, 2, z, slab("trim") if z % 6 == 0 else BARS)
for z in range(47, 56):
    d.set(56, 1, z, "foundation" if z % 6 == 0 else BARS), d.set(56, 2, z, slab("trim") if z % 6 == 0 else BARS)
mast(d, 21, 54, 9, ("east", "west")), mast(d, 35, 54, 9, ("east", "west"))
mast(d, 36, 1, 12, ("south", "west")), mast(d, 20, 1, 12, ("south", "east"))
for x in (21, 35):
    for z in (47, 50):
        d.set(x, 1, z, hazard(x, z, 0))
for x, z in ((52, 50), (54, 49), (53, 53), (51, 52)):
    drum(d, x, 1, z, "orange" if x % 2 else "blue")

# Rails where the gutters end over nothing
for x in (21, 22, 34, 35):
    d.set(x, EAVES + 1, NORTH - 1, BARS)
    if x != 21:
        d.set(x, EAVES + 1, SOUTH + 1, BARS)

d.mark(28, 1, 0, "road", "north")
d.save()
