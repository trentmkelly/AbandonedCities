"""The freighter's stern, in the shallows. Z 0-44 of the whole ship, see freighter_kit.

  Deck 45  the roof of the bridge: mast, radar, compass
  Deck 40  bridge, its wings out over both sides
  Deck 36  the captain, who has packed
  Deck 32  chief engineer, office, library
  Deck 28  officers, hospital | a balcony on every deck behind, with stairs all the way up
  Deck 24  the crew | lifeboats: one is a garden
  Deck 20  galley, mess, day room | winches, a pool, the gangway down to the sand
  Deck 15  stores, laundry, steering gear | the casing, with a ladder up through the funnel
  Deck 0-10  the engine, three decks high, its shaft, and out through a hole beside the screw
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from freighter_kit import *

d = Piece("freighter_stern", "Freighter, stern", 0)
d.lay()
stern_joint(d)

WOOD = "spruce"
FLOORS = {20: "light_gray_terracotta", 24: "cyan_terracotta", 28: "green_terracotta", 32: "brown_terracotta", 36: "spruce_planks", 40: "gray_terracotta"}


def lamp(x, y, Z):
    d.set(x, y, Z, LAMP)


def cabinet(x, y, Z, facing, high=2, block="stripped_oak_wood[axis=y]"):
    """A wardrobe."""
    d.box(x, y, Z, x, y + high - 1, Z, block)


# ------------------------------------------------------------------------------------------------ Bulkheads and decks below

d.wall(10, 1, 40, 34, 19, 40, bulkhead)
d.wall(10, 11, 13, 34, 19, 13, rusty)
d.passages(17, 40)
d.room(13, 15, 14, 31, 39, "gray_terracotta")
d.room(12, 15, 3, 32, 12, "gray_concrete")
for Z in range(17, 41):                                             # The room above went through the walls of the passages
    for x in (13, 31):
        d.set(x, 15, Z, "gray_terracotta")
        d.box(x, 16, Z, x, 19, Z, lambda x, y, Z: "light_gray_concrete" if y > 17 else pick(rust(x, y, Z, 31), "green_terracotta", 0.62, "brown_terracotta"))

# ------------------------------------------------------------------------------------------------ Engine room, Z 14-39

d.room(12, 0, 10, 32, 39, lambda x, y, Z: "gray_concrete" if (x + Z) % 2 else "light_gray_concrete", 14)
for Z in range(10, 40):
    for y in range(1, 15):
        for x in range(10, 35):
            if hull(x, y, Z) and (x, y, Z) not in d.plates:
                d.clear(x, y, Z, x, y, Z)
for Z in range(16, 40, 4):                                          # Ribs
    for side in (-1, 1):
        for y in range(1, 15):
            x = d.side(side, y, Z) - side
            while (x, y, Z) in d.plates:
                x -= side
            d.set(x, y, Z, lambda x, y, Z: "light_gray_concrete" if rust(x, y, Z, 7) < 0.55 else "brown_terracotta")


def gallery(y, hole, first):
    """A deck of gratings round the engine, with a railing towards it."""
    x1, z1, x2, z2 = hole
    cells = {(x, Z) for x in range(10, 35) for Z in range(first, 40) if hull(x, y, Z) and (x, y, Z) not in d.plates and not (x1 <= x <= x2 and z1 <= Z <= z2)}
    for x, Z in cells:
        d.set(x, y, Z, "iron_trapdoor[facing=north,half=top,open=false]" if (x in (x1 - 1, x2 + 1) and z1 - 1 <= Z <= z2 + 1) or Z == z1 - 1 and x1 <= x <= x2 else "smooth_stone")
    for x, Z in cells:
        if d.get(x, y + 1, Z) is None and any(x1 <= x + a <= x2 and z1 <= Z + b <= z2 for a, b in SIDES.values()):
            d.set(x, y + 1, Z, BARS)
    return cells


gallery(5, (18, 20, 26, 37), 18)
gallery(10, (18, 19, 26, 37), 14)

GREEN, DARK = "green_terracotta", "green_concrete"
d.box(19, 1, 22, 25, 1, 36, "gray_concrete")                        # The bed
d.box(20, 2, 22, 24, 4, 36, GREEN)
for Z in range(23, 36, 2):                                          # Doors of the crankcase, all along
    for x, facing in ((19, "west"), (25, "east")):
        d.set(x, 2, Z, flap("iron", facing))
        d.set(x, 3, Z, flap("iron", facing))
d.box(20, 5, 22, 24, 5, 36, "light_gray_concrete")
for i, Z in enumerate(range(23, 36, 2)):                            # Seven cylinders
    d.box(20, 6, Z, 24, 9, Z, GREEN)
    d.box(21, 6, Z - 1, 23, 9, Z - 1, DARK)
    d.box(21, 10, Z, 23, 10, Z, "light_gray_concrete")
    if i == 4:                                                      # One has been opened: its piston hangs above it
        d.set(22, 10, Z, None)
        d.clear(22, 10, Z, 22, 10, Z)
        d.box(22, 12, Z, 22, 13, Z, "smooth_stone")
        d.set(22, 14, Z, chain())
    else:
        d.set(22, 11, Z, "waxed_copper_block")
        d.set(21, 11, Z, button("west"))
        d.set(22, 12, Z, "lightning_rod[facing=up]")
d.box(21, 6, 36, 23, 9, 36, DARK)
d.box(25, 9, 22, 25, 9, 36, log(PIPE, "z"))                         # Exhaust pipe, and the blowers at its end
d.box(19, 8, 22, 19, 8, 36, log(PIPE, "z"))
d.box(20, 6, 20, 24, 9, 21, "light_gray_concrete")
d.set(20, 7, 19, "waxed_copper_block")
d.set(24, 7, 19, "waxed_copper_block")
d.box(20, 10, 20, 20, 14, 20, log(PIPE))
d.box(24, 10, 20, 24, 14, 20, log(PIPE))
for x in (17, 27):
    d.box(x, 13, 20, x, 13, 38, "yellow_terracotta")
d.box(18, 14, 31, 26, 14, 31, "yellow_terracotta")
d.box(17, 14, 31, 17, 14, 31, "yellow_terracotta")
d.box(27, 14, 31, 27, 14, 31, "yellow_terracotta")
# Bridge over the engine, deck 10
d.box(18, 10, 37, 26, 10, 37, GRATE)
for x in range(18, 27):
    d.set(x, 11, 36, None)
# Shaft, flywheel, bearings
for x in range(19, 26):
    for y in range(2, 9):
        r = math.hypot(x - 22, y - 5)
        if r <= 3.2 and hull(x, y, 18) and (x, y, 19) not in d.plates:
            d.set(x, y, 19, "waxed_copper_block" if r > 2.4 else STEEL)
d.box(22, 5, 9, 22, 5, 21, log("polished_basalt", "z"))
for Z in (13, 17):
    d.box(22, 3, Z, 22, 4, Z, "gray_concrete")
    d.set(22, 6, Z, slab("smooth_stone"))
d.clear(22, 3, 17, 22, 3, 17)
d.set(22, 3, 17, None)
# Ways between the decks: two flights at the front, one at the back
d.flight(15, 1, 33, "north", 5, 1, STEEL, STEEL)
d.flight(29, 6, 29, "south", 5, 1, STEEL, STEEL)
d.box(14, 6, 29, 14, 6, 32, None)
d.clear(15, 6, 28, 15, 6, 28)
for Z in range(29, 34):
    if d.get(16, 6, Z) is None and hull(16, 5, Z):
        d.set(16, 6, Z, BARS)
for Z in range(29, 33):
    d.set(28, 11, Z, BARS) if d.get(28, 11, Z) is None else None
# Deck 0: generators, tanks, the cleaner for the oil
for Z in (34, 37):
    for x in (28,):
        d.box(x, 1, Z, x + 3, 2, Z, "light_blue_terracotta")
        d.set(x, 3, Z, slab("smooth_stone"))
        d.set(x + 3, 3, Z, log(PIPE))
        d.set(x + 3, 4, Z, log(PIPE))
        d.set(x + 1, 3, Z, "lightning_rod[facing=up]")
d.box(13, 1, 36, 14, 4, 38, "white_terracotta")
d.box(13, 2, 36, 14, 2, 38, "orange_terracotta")
d.set(15, 2, 37, button("east"))
d.set(16, 1, 39, drum())
d.set(17, 1, 39, drum("north"))
d.clear(19, 1, 40, 19, 2, 40)
d.set(19, 3, 40, LAMP)
d.set(19, 1, 39, None)
# Deck 5: the workshop in the west, spare pistons in the east
d.box(12, 6, 35, 12, 6, 38, slab("smooth_stone", top=True))
d.set(12, 7, 36, "anvil[facing=north]")
d.set(12, 7, 38, "grindstone[face=floor,facing=west]")
for y in (8,):
    for Z in (35, 36, 37):
        d.set(12, y, Z, flap("iron", "east"))
d.loot(14, 6, 39, "tools", "north")
d.set(15, 6, 39, drum("north"))
d.set(15, 7, 39, "flower_pot")
for Z in (34, 36, 38):
    d.box(32, 6, Z, 32, 7, Z, "smooth_stone")
    d.set(32, 8, Z, "heavy_weighted_pressure_plate")
# Deck 10: the control room, glass towards the engine; a mug, a chair, a jukebox
d.box(29, 11, 35, 33, 14, 35, lambda x, y, Z: "light_gray_concrete" if y in (11, 14) or x == 31 else "glass")
d.box(29, 11, 35, 29, 14, 39, lambda x, y, Z: "light_gray_concrete" if y in (11, 14) else "glass")
d.clear(29, 11, 38, 29, 12, 38)
d.box(29, 10, 35, 33, 10, 39, "white_terracotta")
d.box(30, 11, 36, 32, 11, 36, stairs("smooth_quartz", "north"))
d.box(30, 12, 36, 32, 14, 36, None)
d.clear(30, 12, 36, 32, 14, 36)
d.box(33, 11, 36, 33, 13, 39, "light_gray_concrete")
d.set(33, 12, 37, "redstone_lamp")
for Z in (36, 38):
    d.set(32, 12, Z, button("west", "crimson" if Z == 36 else "birch"))
    d.set(32, 13, Z, button("west", "stone"))
chair(d, 31, 11, 37, "north", "dark_oak")
d.set(30, 11, 39, "barrel[facing=north]")
d.set(30, 12, 39, "flower_pot")
d.set(31, 11, 39, "jukebox")
d.set(31, 14, 38, LAMP)
d.clear(19, 11, 40, 19, 12, 40)
for x, Z in ((15, 20), (29, 22), (14, 27), (30, 28), (16, 35), (20, 38), (24, 38), (22, 16)):
    lamp(x, 14, Z)
for x, Z in ((15, 26), (29, 26), (16, 21), (28, 21)):
    lamp(x, 9, Z)
for x, Z in ((17, 26), (27, 26), (17, 34), (27, 34)):
    lamp(x, 4, Z)

# ------------------------------------------------------------------------------------------------ The hole beside the screw, the screw, the rudder

burnt = lambda x, y, Z: pick(grain(x, y, Z), "orange_terracotta", 0.5, "waxed_copper_block", 0.72, "black_terracotta")
HOLE = {14: (1, 2), 15: (1, 4), 16: (1, 5), 17: (1, 4), 18: (1, 3)}
for Z in range(12, 21):
    for y in range(1, 8):
        x = d.side(-1, y, Z)
        inside = lambda y, Z: Z in HOLE and HOLE[Z][0] <= y <= HOLE[Z][1]
        if inside(y, Z):
            d.cut(x, y, Z, x + 3, y, Z, lambda px, y, Z: ((px, y, Z) in d.plates or px < 21) and px < CX)
        elif any(inside(y + a, Z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) and (x, y, Z) in d.plates:
            d.blocks[x, y, Z] = burnt(x, y, Z)
BRONZE = lambda x, y, Z: pick(rust(x * 2, y * 2, Z * 2, 91), "waxed_copper_block", 0.66, "waxed_exposed_copper")
for turn in range(4):                                               # Four blades, each twisted: one edge lies further back than the other
    for a, b, rows in ((2, 2, (7, 8)), (2, 3, (8,)), (3, 3, (7, 8)), (2, 4, (8,)), (3, 4, (7, 8)), (3, 2, (7,))):
        for _ in range(turn):
            a, b = -b, a
        for Z in rows:
            d.set(22 + a, 5 + b, Z, BRONZE)
for x in (21, 22, 23):
    for y in (4, 5, 6):
        for Z in (7, 8):
            d.set(x, y, Z, BRONZE)
d.set(22, 5, 9, BRONZE)
d.set(22, 5, 6, BRONZE)
for y in range(1, 12):                                              # The rudder, hard over nothing
    for Z in range(1, 6):
        if y == 1 and Z == 1 or y > 8 and Z == 1:
            continue
        d.set(22, y, Z, lambda x, y, Z: paint(x, min(y, 9), Z))
d.box(21, 3, 4, 21, 10, 4, lambda x, y, Z: paint(x, min(y, 9), Z))
d.box(23, 3, 4, 23, 10, 4, lambda x, y, Z: paint(x, min(y, 9), Z))
for y in range(11, 15):
    if (22, y, 4) not in d.plates:
        d.set(22, y, 4, STEEL)

# ------------------------------------------------------------------------------------------------ Deck 15: steering gear, casing, stores

d.set(22, 16, 4, STEEL)                                             # The rudder's head with its tiller and two rams
d.box(21, 16, 5, 23, 16, 5, "waxed_copper_block")
d.box(22, 16, 6, 22, 16, 8, "gray_concrete")
for side in (-1, 1):
    d.box(22 + 2 * side, 16, 8, 22 + 5 * side, 16, 8, log(PIPE, "x"))
    d.set(22 + side, 16, 8, "waxed_copper_block")
    d.set(22 + 6 * side, 16, 8, "green_terracotta")
    d.set(22 + 6 * side, 17, 8, "green_terracotta")
d.set(22, 17, 5, slab("smooth_stone"))
d.set(18, 16, 11, drum("south"))
d.set(17, 16, 11, drum())
for x in (26, 27):
    d.set(x, 16, 11, drum())
d.set(27, 17, 11, "flower_pot")
lamp(22, 19, 10)
lamp(17, 19, 7)
lamp(27, 19, 7)
for x in (16, 28):                                                  # Doors through the last bulkhead
    d.clear(x, 16, 13, x, 17, 13)

# The casing: from the engine room up to the funnel, 7 by 7 outside
CAS = (19, 12, 25, 18)
for y in range(15, 38):
    for x in range(19, 26):
        for Z in range(12, 19):
            edge = x in (19, 25) or Z in (12, 18)
            if edge:
                if y == 15 or y == 20:
                    continue
                d.set(x, y, Z, house_paint if y > 20 else "light_gray_concrete")
            else:
                d.clear(x, y, Z, x, y, Z)
for x in range(20, 25):
    for Z in range(14, 18):
        d.clear(x, 15, Z, x, 15, Z)
d.clear(20, 15, 13, 24, 15, 13)
for x, Z in ((20, 15), (24, 15), (20, 17), (24, 17)):               # Four pipes go all the way up
    d.box(x, 15, Z, x, 50, Z, log(PIPE))
d.box(20, 11, 15, 20, 14, 15, log(PIPE))
d.box(24, 11, 15, 24, 14, 15, log(PIPE))
d.box(20, 14, 16, 20, 14, 19, log(PIPE, "z"))
d.box(24, 14, 16, 24, 14, 19, log(PIPE, "z"))
# ... with the ladder in the middle of it, and a grating on every deck
for y in (15, 20, 24, 28, 32, 36, 40, 44):
    for x in range(20, 25):
        for Z in range(13, 18):
            if d.get(x, y, Z) is None and not (x == 22 and Z == 17):
                d.set(x, y, Z, GRATE)
d.box(22, 11, 18, 22, 14, 18, "light_gray_concrete")
d.box(22, 11, 17, 22, 47, 17, "ladder[facing=north]")
d.box(22, 15, 18, 22, 48, 18, "light_gray_concrete")
d.clear(22, 15, 17, 22, 15, 17)
d.set(22, 15, 17, "ladder[facing=north]")
for y in (16, 21, 25):                                              # Doors out of it
    d.door(19, y, 14, "east", "iron", open=True)
d.door(25, 16, 14, "west", "iron", open=True)
d.door(25, 21, 14, "west", "iron", open=True)
for y in (18, 23, 27, 31, 35, 39, 43):
    lamp(22, y, 13) if y % 2 else None
for y in range(38, 49):                                             # The funnel itself: brown, a pale band with the sign, a black top
    for x in range(18, 27):
        for Z in range(11, 20):
            edge = x in (18, 26) or Z in (11, 19)
            corner = x in (18, 26) and Z in (11, 19)
            if corner:
                continue
            if edge or (x in (19, 25) and Z in (12, 18)):
                if (x, y, Z) == (22, y, 18):
                    continue
                d.set(x, y, Z, "black_terracotta" if y > 46 else pick(rust(x, y, Z, 95), "brown_concrete", 0.6, "brown_terracotta", 0.68, "waxed_cut_copper"))
            elif y == 38 and (x in (19, 25) or Z in (12, 18)):
                d.set(x, y, Z, "brown_concrete")
for side, x in ((-1, 18), (1, 26)):
    anchor(lambda a, y, b: d.set(x, y, a, b), 13, 39, CREAM)
for x in range(19, 26):
    for Z in range(12, 19):
        if d.get(x, 47, Z) is None:
            d.set(x, 47, Z, GRATE)
d.set(22, 47, 17, "ladder[facing=north]")
d.set(22, 47, 18, "light_gray_concrete")
d.set(22, 48, 18, None)
d.clear(22, 48, 18, 22, 48, 18)
for x, Z in ((20, 15), (24, 15), (20, 17), (24, 17)):
    d.box(x, 48, Z, x, 51, Z, "black_terracotta")

# Stores and the stairs on deck 15
SX, SZ = 20, 25                                                     # The main stairs: steps on x 20-21 going north, the way back on x 22-23
d.wall(14, 16, 19, 30, 19, 19, "light_gray_concrete")
d.wall(14, 16, 27, 30, 19, 27, "light_gray_concrete")
d.wall(14, 16, 33, 30, 19, 33, "light_gray_concrete")
for x in (19, 24):
    d.wall(x, 16, 20, x, 19, 26, "light_gray_concrete")
    d.clear(x, 16, 26, x, 17, 26)
for x in (13, 31):
    for Z in (18, 26, 30, 36):
        d.clear(x, 16, Z, x, 17, Z)
d.wall(22, 16, 28, 22, 19, 32, "white_concrete")
d.clear(22, 16, 30, 22, 17, 30)
d.box(23, 15, 28, 30, 15, 32, "white_terracotta")                   # The cold store
d.box(23, 16, 32, 29, 16, 32, "light_blue_terracotta")
for x in (24, 26, 28):
    d.set(x, 19, 29, chain())
    d.set(x, 18, 29, chain())
d.set(26, 17, 29, "pink_terracotta")
d.set(26, 16, 29, None)
d.set(29, 16, 31, drum("west"))
d.box(23, 16, 28, 23, 17, 28, "barrel[facing=south]")
for x, h in ((14, 3), (15, 2), (17, 3), (18, 1), (20, 2)):          # Dry stores
    d.box(x, 16, 32, x, 15 + h, 32, "barrel[facing=north]" if x % 2 else "spruce_planks")
d.box(15, 16, 28, 20, 16, 28, slab(WOOD, top=True))
d.box(15, 18, 28, 20, 18, 28, slab(WOOD, top=True))
for x, block in ((15, "brown_mushroom_block"), (16, "white_wool"), (18, "flower_pot"), (19, "pumpkin"), (20, "white_wool")):
    d.set(x, 17, 28, block)
d.box(14, 16, 20, 14, 18, 24, lambda x, y, Z: "brown_terracotta" if Z % 2 else "cyan_terracotta")          # Where the engineers changed
d.box(16, 16, 21, 16, 16, 24, slab(WOOD))
d.set(17, 16, 20, "cauldron")
d.set(18, 16, 20, "water_cauldron[level=1]")
d.set(18, 16, 22, "white_carpet")
for x, Z in ((29, 20), (30, 20), (30, 21)):                         # The electrician
    d.box(x, 16, Z, x, 18, Z, "gray_concrete")
d.box(30, 16, 22, 30, 16, 25, slab(WOOD, top=True))
d.set(30, 17, 23, chip())
d.set(30, 17, 24, "redstone_lamp")
d.set(28, 16, 24, stairs(WOOD, "west"))
for x in (16, 28):                                                  # Gymnasium and hobby room between the stores and the engine hands' cabins
    lamp(x, 19, 36)
d.box(15, 15, 34, 20, 15, 38, "light_blue_terracotta")
d.set(16, 16, 35, "anvil[facing=east]")
d.box(18, 16, 34, 18, 16, 36, "black_wool")
d.set(19, 16, 38, "smooth_stone")
d.box(24, 16, 34, 28, 16, 34, slab(WOOD, top=True))
d.set(25, 17, 34, slab("birch"))
d.set(26, 17, 34, stairs("birch", "west"))
d.set(27, 17, 34, "flower_pot")
d.set(24, 17, 34, stairs("birch", "east"))
chair(d, 26, 16, 35, "north")
d.clear(19, 16, 40, 19, 17, 40)
d.clear(25, 16, 40, 25, 17, 40)
lamp(22, 19, 36)
for x in (16, 27):
    lamp(x, 19, 23)
    lamp(x, 19, 30)
d.clear(15, 16, 19, 16, 17, 19)
d.clear(28, 16, 19, 28, 17, 19)

# ------------------------------------------------------------------------------------------------ The superstructure

TOPS = {20: 24, 24: 28, 28: 32, 32: 36, 36: 40, 40: 45}
PLAN = {20: (13, 19, 31, 33), 24: (15, 19, 29, 33), 28: (15, 19, 29, 33), 32: (15, 19, 29, 32), 36: (15, 19, 29, 32), 40: (14, 23, 30, 33)}


def storey(y):
    """Walls, floor and the plates over it, which are the deck of the next."""
    x1, z1, x2, z2 = PLAN[y]
    high = TOPS[y]
    for x in range(x1, x2 + 1):
        for Z in range(z1, z2 + 1):
            edge = x in (x1, x2) or Z in (z1, z2)
            d.set(x, y, Z, FLOORS[y] if not edge else house_paint if y > 20 else planks)
            for up in range(y + 1, high):
                d.set(x, up, Z, house_paint if edge else None)


# The boat deck reaches out over the side decks as far as the rails; above it the front steps back
for x in range(10, 35):
    for Z in range(12, 35):
        if abs(x - CX) <= half_beam(20, Z) + 0.3 and not (20 <= x <= 24 and 13 <= Z <= 17):
            d.set(x, 24, Z, "waxed_exposed_cut_copper" if rust(x, 24, Z, 11) < 0.33 else planks(x, 24, Z))
for y in FLOORS:
    storey(y)
# Roofs of the steps in front, and the bridge with its wings
for x in range(15, 30):
    d.set(x, 32, 33, house_paint)
    d.set(x, 36, 33, house_paint)
for x in range(8, 37):                                              # Deck 40
    for Z in range(28, 34):
        if d.get(x, 40, Z) is None:
            d.set(x, 40, Z, "waxed_cut_copper" if rust(x, 40, Z, 13) < 0.36 else "brown_terracotta" if x not in (8, 36) and Z not in (28, 33) else house_paint)
for x in range(14, 31):
    for Z in range(19, 34):
        if d.get(x, 40, Z) is None and not (19 <= x <= 25 and Z < 19):
            d.set(x, 40, Z, "brown_terracotta")
for x in range(13, 32):                                             # The roof reaches out over the windows
    for Z in range(22, 35):
        d.set(x, 45, Z, house_paint)
for s, xs in ((-1, (9, 10, 11, 12, 13)), (1, (35, 34, 33, 32, 31))):                                       # Struts under the wings
    for i, x in enumerate(xs):
        d.set(x, 39 - max(0, i - 1), 31, house_paint) if i > 0 else None
        d.set(x, 39, 31, house_paint)
    d.set(14 if s < 0 else 30, 36, 31, house_paint)
    d.set(14 if s < 0 else 30, 35, 31, house_paint)

# Windows: round ones for the crew, square ones above, a band all round on the bridge
for y, zs, xs in ((24, (21, 24, 29, 31), (17, 19, 22, 25, 27)), (28, (21, 23, 29, 31), (17, 19, 22, 25, 27)), (32, (21, 24, 28, 30), (17, 19, 22, 25, 27)),
                  (36, (21, 24, 28), (17, 18, 21, 22, 23, 26, 27)), (20, (21, 23, 29, 31), (15, 17, 19, 22, 25, 27, 29))):
    x1, z1, x2, z2 = PLAN[y]
    for Z in zs:
        for x in (x1, x2):
            d.set(x, y + 2, Z, "glass")
    for x in xs:
        d.set(x, y + 2, z2, "glass")
        if y == 36:
            d.set(x, y + 3, z2, "glass")
    for x in xs:                                                    # A hood over each
        d.set(x, y + 3 + (y == 36), z2 + 1, slab("smooth_quartz")) if y < 36 else None
    for x in xs:                                                    # Sills that have bled rust
        if grain(x, y) > 0.55:
            d.set(x, y + 1, z2, "waxed_exposed_copper" if grain(x, y, 2) > 0.5 else "orange_terracotta")
for x in range(14, 31):
    for Z in range(23, 34):
        if (x in (14, 30) or Z in (23, 33)) and not (x in (14, 30) and Z in (23, 33)):
            if Z == 33 or Z > 26 and x in (14, 30):
                post = Z == 33 and x % 4 == 2 or Z == 30
                d.set(x, 42, Z, "white_concrete" if post else "glass")
                d.set(x, 43, Z, "white_concrete" if post else "glass")
for x in (17, 22, 27):
    d.set(x, 42, 23, "glass")

# Outside doors: a passage runs across every deck on row 26
for y in (20, 24, 28, 32, 36):
    x1, _, x2, _ = PLAN[y]
    for x, facing in ((x1, "east"), (x2, "west")):
        if y in (20, 24):
            d.door(x, y + 1, 26, facing, "iron", open=True)
        else:
            d.set(x, y + 2, 26, "glass")
# The stairs
for y in (16,):
    d.flight(SX, y, SZ, "north", 5, 2, STEEL, STEEL)
for y in (20, 24, 28, 32, 36):
    for x in (19, 24):
        d.box(x, y + 1, 20, x, y + 3, 25, "light_gray_concrete")
    if y < 40:
        d.flight(SX, y + 1, SZ - 1, "north", 4, 2, STEEL, None)
    d.set(23, y + 3, 20, LAMP)
    d.set(22, y + 3, 26, LAMP)
    d.set(17, y + 3, 26, LAMP)
    d.set(27, y + 3, 26, LAMP)
    for Z in range(21, 24):
        d.set(22, y + 1, Z, BARS)
d.set(22, 41, 21, BARS)
# The last flight comes out on deck 40 behind the bridge, in a small lobby
d.box(19, 41, 19, 24, 43, 19, house_paint)
d.box(19, 41, 20, 19, 43, 22, house_paint)
d.box(24, 41, 20, 24, 43, 22, house_paint)
d.box(19, 44, 19, 24, 44, 23, house_paint)
d.clear(22, 41, 23, 23, 42, 23)

# ------------------------------------------------------------------------------------------------ Balconies behind, and stairs up to them

for y in (28, 32, 36, 40):
    cells = {(x, Z) for x in range(12, 18) for Z in range(16, 19)}
    for x, Z in cells:
        d.set(x, y, Z, GRATE)
    if y == 40:
        for x in range(13, 19):
            d.set(x, y, 19, house_paint)
for y in (24, 28, 32, 36):
    d.flight(13, y + 1, 16, "east", 4, 1, "waxed_cut_copper", None)
for y in (28, 32, 36, 40):
    for x in range(12, 18):
        if d.get(x, y + 1, 16) is None:
            d.set(x, y + 1, 16, BARS)
    for Z in (17, 18):
        d.set(12, y + 1, Z, BARS)
    d.set(12, y + 1, 16, BARS)
    if y < 40:
        d.clear(12, y + 1, 16, 12, y + 1, 16)
        d.door(17, y + 1, 19, "south", "iron", open=True)
    d.set(15, y + 3, 19, LAMP)
d.box(11, 25, 16, 11, 40, 16, "iron_bars")
for x in range(14, 19):                                             # Behind the bridge the roof of the captain's deck is a terrace
    for Z in range(19, 23):
        d.clear(x, 41, Z, x, 43, Z)
for x in range(25, 31):
    for Z in range(19, 23):
        d.clear(x, 41, Z, x, 43, Z)
d.rail({(x, Z) for x in range(14, 31) for Z in range(19, 29)}, 40, gaps={(x, 19) for x in range(14, 19)} | {(x, Z) for x in range(19, 26) for Z in range(0, 30)} | {(x, Z) for x in range(0, 45) for Z in (26, 27, 28)})
d.set(18, 41, 21, None)
d.door(17, 41, 23, "south", "iron", open=True)
# The wings
for side in (-1, 1):
    end = CX + 14 * side
    a, b = (8, 13) if side < 0 else (31, 36)
    for x in range(a, b + 1):
        for Z in (28, 33):
            d.set(x, 41, Z, house_paint)
    for Z in range(28, 34):
        d.set(end, 41, Z, house_paint)
    d.set(end, 42, 28, LAMP)
    d.set(end, 42, 33, LAMP)
    d.set(end - side, 41, 32, "gray_concrete")
    d.set(end - side, 42, 32, "lever[face=floor,facing=north,powered=false]")
    d.door(14 if side < 0 else 30, 41, 29, "east" if side < 0 else "west", "iron", open=True)
    for Z in (28,):
        d.set(14 if side < 0 else 30, 41, 28, house_paint)
d.set(9, 41, 30, stairs("dark_oak", "west"))                        # A chair out on the west wing, where the sun goes down
d.set(9, 41, 29, drum())
d.set(9, 42, 29, "flower_pot")

# ------------------------------------------------------------------------------------------------ Deck 20: galley, mess, day room

def partition(x1, y, z1, x2, z2, block="white_terracotta", high=3):
    d.box(x1, y + 1, z1, x2, y + high, z2, block)


partition(14, 20, 27, 30, 27)
partition(23, 20, 28, 23, 32)
d.box(14, 20, 20, 18, 20, 25, lambda x, y, Z: "white_concrete" if (x + Z) % 2 else "light_blue_terracotta")
d.clear(18, 21, 26, 19, 23, 26)
partition(14, 20, 25, 18, 25)
d.door(16, 21, 25, "north", "birch", open=True)
d.clear(15, 21, 27, 16, 22, 27)
d.box(18, 22, 27, 20, 22, 27, None)
d.clear(18, 22, 27, 20, 22, 27)
d.box(18, 21, 27, 20, 21, 27, "smooth_quartz")
d.clear(26, 21, 27, 27, 22, 27)
for Z, block in ((20, "smooth_quartz"), (21, "furnace[facing=east,lit=false]"), (22, "furnace[facing=east,lit=false]"), (23, "smoker[facing=east,lit=false]"), (24, "smooth_quartz")):
    d.set(14, 21, Z, block)
d.box(14, 23, 20, 14, 23, 24, slab("smooth_quartz", top=True))
d.set(14, 22, 22, "heavy_weighted_pressure_plate")
d.set(16, 21, 20, "water_cauldron[level=3]")
d.set(17, 21, 20, "smooth_quartz")
d.set(18, 21, 20, "barrel[facing=south]")
d.set(18, 21, 22, drum("west"))
d.set(18, 21, 23, "smooth_quartz")
d.set(18, 22, 23, "cake[bites=3]")
d.set(18, 21, 21, "smooth_quartz")
d.set(18, 22, 21, "flower_pot")
d.set(16, 23, 22, LAMP)
for Z in (29, 31):                                                  # The mess: two long tables
    d.box(16, 21, Z, 20, 21, Z, slab("birch", top=True))
    for x, b in ((16, "light_weighted_pressure_plate"), (18, "flower_pot"), (19, chip()), (20, "heavy_weighted_pressure_plate")):
        d.set(x, 22, Z, b if (x + Z) % 2 else None)
for x in (16, 18, 20):
    chair(d, x, 21, 30, "south" if x != 18 else "north", "mangrove")
    chair(d, x, 21, 32, "north", "mangrove")
    chair(d, x, 21, 28, "south", "mangrove") if x < 18 else None
d.set(22, 21, 32, "smooth_quartz")
d.set(22, 22, 32, "flower_pot")
d.set(18, 23, 30, LAMP)
d.box(24, 20, 28, 30, 20, 32, "red_terracotta")                     # Day room: sofas round a screen, a tank without fish
d.box(30, 21, 29, 30, 21, 32, stairs("oak", "east"))
d.box(27, 21, 32, 29, 21, 32, stairs("oak", "south"))
d.box(28, 21, 29, 28, 21, 30, slab("oak"))
d.set(24, 21, 30, "oak_planks")
d.box(24, 22, 30, 24, 23, 31, "black_concrete")
d.set(24, 21, 31, "jukebox")
d.set(24, 21, 29, "bookshelf")
d.set(24, 22, 29, "potted_fern")
d.set(27, 23, 30, LAMP)
d.box(25, 20, 20, 30, 20, 25, "gray_terracotta")                    # Wet gear beside the gangway
partition(25, 20, 25, 30, 25)
d.clear(27, 21, 25, 27, 22, 25)
for Z in range(20, 25):
    d.set(30, 21, Z, "spruce_planks" if Z % 2 else drum("west"))
    d.set(30, 22, Z, ("orange_wool", "yellow_wool")[Z % 2])
d.box(30, 23, 20, 30, 23, 24, slab(WOOD, top=True))
d.box(27, 21, 20, 28, 21, 20, slab(WOOD))
d.set(25, 21, 20, "cauldron")
d.set(27, 23, 22, LAMP)

# Deck 24: the crew. Three cabins in front, the wash place, a cabin for four
partition(16, 24, 27, 28, 27)
for x in (20, 24):
    partition(x, 24, 28, x, 32)
for x, hinge in ((18, "left"), (22, "left"), (26, "left")):
    d.door(x, 25, 27, "south", "birch", open=x == 22)
for i, (x1, x2) in enumerate(((16, 19), (21, 23), (25, 28))):
    colour = ("light_blue", "orange", "green")[i]
    d.bed(x1, 25, 31, "south", colour)
    cabinet(x1, 25, 29, "south")
    d.set(x2, 25, 32, "barrel[facing=north]")
    d.set(x2, 26, 32, ("flower_pot", "potted_cactus", "white_candle[candles=1,lit=false]")[i])
    d.set(x2, 25, 31, slab("oak", top=True))
    d.set(x2, 25, 30, stairs("oak", "north")) if i != 1 else None
    d.set((x1 + x2) // 2, 27, 30, LAMP)
    if x2 - x1 > 2:
        d.box(x1 + 1, 25, 30, x1 + 1, 25, 31, f"{colour}_carpet")
d.box(23, 26, 28, 23, 26, 28, "white_wool")
partition(16, 24, 25, 18, 25)
partition(25, 24, 25, 28, 25)
d.door(18, 25, 25, "north", "birch")
d.door(25, 25, 25, "north", "birch")
d.box(16, 24, 20, 18, 24, 24, "white_concrete")
for Z in (20, 22):
    d.set(16, 25, Z, "cauldron")
    d.set(16, 25, Z + 1, "smooth_quartz")
d.set(18, 25, 21, stairs("smooth_quartz", "east"))
d.box(18, 25, 22, 18, 27, 22, "white_terracotta")
d.set(17, 27, 23, LAMP)
bunk(d, 27, 25, 20, "east", "red", "yellow")
bunk(d, 27, 25, 23, "east", "gray", "white")
d.set(25, 25, 20, "barrel[facing=south]")
d.set(25, 26, 20, "jukebox")
d.box(28, 25, 21, 28, 26, 22, "stripped_oak_wood[axis=y]")
d.set(25, 27, 22, LAMP)

# Deck 28: two mates, the hospital, a wash place
partition(16, 28, 27, 28, 27)
partition(22, 28, 28, 22, 32)
for x in (19, 25):
    d.door(x, 29, 27, "south", "dark_oak", open=x == 25)
for x1, x2, colour, s in ((16, 21, "blue", 1), (23, 28, "purple", -1)):
    a = x1 if s > 0 else x2
    d.bed(a, 29, 31, "south", colour)
    d.set(a, 29, 29, "bookshelf")
    d.set(a, 30, 29, "bookshelf")
    d.box(a + 2 * s, 28, 29, a + 4 * s, 28, 31, colour + "_terracotta")
    b = x2 if s > 0 else x1
    d.box(b, 29, 31, b, 29, 32, slab("dark_oak", top=True))
    d.set(b, 30, 32, "redstone_lamp")
    d.set(b, 30, 31, chip("birch"))
    d.set(b - s, 29, 31, stairs("dark_oak", "west" if s > 0 else "east"))
    d.set(a + s, 29, 32, "barrel[facing=north]")
    d.set(a + s, 30, 32, "potted_blue_orchid" if s > 0 else "flower_pot")
    d.set((x1 + x2) // 2, 31, 30, LAMP)
partition(25, 28, 25, 28, 25, "white_concrete")
partition(16, 28, 25, 18, 25, "white_concrete")
d.clear(25, 29, 25, 25, 30, 25)
d.clear(18, 29, 25, 18, 30, 25)
d.box(25, 28, 20, 28, 28, 24, "white_concrete")                     # Hospital: one bed, a curtain, a cupboard
d.bed(28, 29, 21, "north", "white")
d.box(26, 31, 22, 28, 31, 22, log(PIPE, "x"))
d.box(27, 29, 22, 27, 30, 22, "light_blue_stained_glass_pane")
d.box(26, 29, 20, 26, 30, 20, "smooth_quartz")
d.set(26, 30, 20, "brewing_stand")
d.loot(28, 29, 24, "medical", "west")
d.set(28, 30, 23, None)
d.set(27, 31, 24, LAMP)
d.set(16, 29, 23, "smooth_quartz")
d.set(16, 29, 22, "cauldron")
d.set(16, 30, 23, "white_carpet")
d.set(16, 29, 20, "smooth_quartz")
d.set(16, 31, 22, LAMP)

# Deck 32: the chief engineer, the office, a small library with a good chair
partition(16, 32, 27, 28, 27)
partition(22, 32, 28, 22, 31)
d.door(19, 33, 27, "south", "dark_oak", open=True)
d.clear(25, 33, 27, 26, 34, 27)
d.bed(16, 33, 29, "south", "green")
d.set(16, 33, 31, "bookshelf")
d.box(18, 33, 31, 20, 33, 31, slab("dark_oak", top=True))
d.set(18, 34, 31, "waxed_copper_block")         # A piston head as a paperweight
d.set(20, 34, 31, "flower_pot")
d.set(19, 33, 30, stairs("dark_oak", "north"))
cabinet(21, 33, 28, "west")
d.set(19, 35, 29, LAMP)
for x in (23, 24, 27, 28):                                          # Office
    d.box(x, 33, 31, x, 34 if x in (23, 28) else 33, 31, "bookshelf" if x in (23, 28) else "barrel[facing=north]")
d.box(25, 33, 30, 26, 33, 30, slab("birch", top=True))
d.set(25, 34, 30, "redstone_lamp")
d.set(26, 34, 30, "white_carpet")
d.set(26, 33, 29, stairs("birch", "north"))
d.box(28, 33, 28, 28, 35, 29, "light_gray_concrete")
d.set(28, 33, 30, drum("west"))
d.set(25, 35, 29, LAMP)
partition(25, 32, 25, 28, 25)
d.clear(26, 33, 25, 26, 34, 25)
d.box(28, 33, 20, 28, 35, 24, "bookshelf")
d.box(25, 33, 20, 27, 35, 20, "bookshelf")
d.set(28, 34, 22, "glass")
d.set(28, 33, 22, slab("dark_oak"))
d.set(27, 33, 22, stairs("dark_oak", "west"))
d.set(27, 33, 23, "dark_oak_fence")
d.set(27, 34, 23, "redstone_lamp")
d.box(25, 33, 22, 26, 33, 23, "red_carpet")
d.set(25, 35, 24, LAMP)
partition(16, 32, 25, 18, 25)
d.clear(18, 33, 25, 18, 34, 25)
d.box(16, 33, 21, 16, 34, 23, "barrel[facing=east]")                # Linen
d.set(16, 34, 22, "white_wool")
d.set(16, 35, 24, LAMP)

# Deck 36: the captain. Everything he owns stands in boxes by the door; the shelves are bare; one thing is left
partition(16, 36, 27, 28, 27, "dark_oak_planks")
d.clear(21, 37, 27, 22, 38, 27)
d.box(16, 36, 28, 28, 36, 31, "dark_oak_planks")
for x in (16, 28):
    d.box(x, 37, 28, x, 39, 31, "dark_oak_planks")
    d.set(x, 38, 29, "glass")
d.bed(17, 37, 30, "south", "white")                                 # No blanket, no pillow
d.box(17, 39, 28, 19, 39, 28, slab("dark_oak", top=True))
for x, y, Z in ((19, 37, 28), (19, 38, 28), (20, 37, 28), (23, 37, 28), (23, 38, 28), (24, 37, 28)):
    d.set(x, y, Z, "barrel[facing=south]" if (x + y) % 2 else "spruce_planks")
d.set(20, 38, 28, slab("spruce"))
d.set(24, 38, 28, "brown_wool")
d.box(19, 37, 31, 21, 37, 31, slab("dark_oak", top=True))           # His desk, empty
d.set(20, 37, 30, stairs("dark_oak", "north"))
d.box(23, 37, 31, 27, 37, 31, "dark_oak_planks")                    # And his ship, as she was when she was new
d.set(23, 38, 31, stairs("waxed_oxidized_cut_copper", "east", top=True))
d.box(24, 38, 31, 26, 38, 31, "waxed_oxidized_cut_copper")
d.set(27, 38, 31, stairs("waxed_oxidized_cut_copper", "west", top=True))
d.set(24, 39, 31, stairs("smooth_quartz", "west"))
d.set(25, 39, 31, "brown_candle[candles=1,lit=false]")
d.set(27, 39, 31, "lightning_rod[facing=up]")
d.set(22, 39, 30, LAMP)
d.box(23, 37, 30, 27, 37, 30, "red_carpet")
d.loot(18, 37, 28, "treasure", "south")
partition(16, 36, 25, 18, 25, "dark_oak_planks")                    # His bath, and the pilot's cabin
partition(25, 36, 25, 28, 25, "dark_oak_planks")
d.clear(18, 37, 25, 18, 38, 25)
d.clear(25, 37, 25, 25, 38, 25)
d.box(16, 36, 20, 18, 36, 24, "white_concrete")
d.box(16, 37, 20, 16, 37, 22, "smooth_quartz")
d.set(16, 37, 21, "water_cauldron[level=1]")
d.set(16, 37, 23, stairs("smooth_quartz", "west"))
d.set(16, 39, 23, LAMP)
d.bed(28, 37, 22, "north", "light_gray")
d.set(28, 37, 20, "barrel[facing=west]")
d.set(26, 37, 20, slab("dark_oak", top=True))
d.set(26, 38, 20, "flower_pot")
d.set(26, 39, 22, LAMP)

# Deck 40: the bridge
d.box(15, 40, 25, 29, 40, 32, lambda x, y, Z: "green_terracotta" if 16 <= x <= 28 and 25 <= Z <= 31 else "gray_terracotta")
for x in range(17, 28):                                             # The console under the windows, and the wheel in the middle
    if x in (20, 24):
        continue
    d.set(x, 41, 31, stairs("polished_deepslate", "south") if x not in (22,) else "polished_deepslate")
    if x % 2 and x != 22:
        d.set(x, 42, 31, None)
d.set(22, 41, 31, "polished_deepslate")
d.set(22, 41, 30, "dark_oak_fence")
d.set(22, 42, 30, flap("dark_oak", "north"))
d.set(18, 42, 31, None)
for x in (17, 27):
    d.set(x, 41, 31, "gray_concrete")
    d.set(x, 42, 31, LAMP)
d.set(19, 41, 31, "gray_concrete")
d.set(19, 42, 31, "lever[face=floor,facing=north,powered=false]")
d.set(25, 41, 31, "gray_concrete")
d.set(25, 42, 31, "daylight_detector[inverted=false]")
for x in (18, 26):                                                  # Two chairs on posts
    d.set(x, 41, 29, stairs("dark_oak", "north"))
d.box(26, 41, 25, 28, 41, 25, slab("dark_oak", top=True))           # Chart table behind a curtain, a lamp bent over it
d.set(26, 42, 25, "white_carpet")
d.set(27, 42, 25, "light_gray_carpet")
d.set(28, 42, 25, LAMP)
d.box(25, 41, 24, 25, 43, 25, "brown_wool")
d.loot(29, 41, 27, "books", "west")
d.box(26, 41, 24, 29, 43, 24, lambda x, y, Z: "bookshelf" if y > 41 else "barrel[facing=south]")
d.box(15, 41, 25, 15, 41, 27, stairs("dark_oak", "west"))                            # The sofa for the long watches
d.set(15, 41, 24, drum())
d.set(15, 42, 24, "flower_pot")
d.set(16, 41, 24, "cauldron")
d.box(18, 43, 24, 19, 44, 24, None)
for x in (18, 22, 26):
    for Z in (26, 30):
        d.set(x, 44, Z, LAMP)
for x in range(15, 30):
    if x not in (20, 21):
        d.set(x, 40, 24, "gray_terracotta")
d.box(19, 41, 24, 22, 43, 25, house_paint)                          # The head of the stairs
d.clear(20, 41, 24, 21, 43, 24)
d.clear(22, 41, 24, 23, 43, 24)
d.set(22, 41, 24, house_paint)
d.set(22, 42, 24, house_paint)
d.set(22, 43, 24, house_paint)
d.clear(22, 41, 25, 22, 43, 25)

# On its roof: compass, mast, radar
d.rail({(x, Z) for x in range(13, 32) for Z in range(22, 35)}, 45, gaps={(13, 24)})
d.ladder(12, 41, 45, 24, "west", None)
for y in range(41, 46):
    d.set(13, y, 24, house_paint)
d.clear(12, 40, 24, 12, 40, 24)
d.box(12, 40, 23, 13, 40, 27, "waxed_cut_copper")
for Z in (23, 25, 26, 27):
    d.set(12, 41, Z, BARS) if Z != 27 else None
d.set(13, 41, 23, BARS)
d.set(12, 41, 24, "ladder[facing=west]")
for y in range(41, 47):                                             # The ladder leans on a board of its own
    d.set(12, y, 24, "ladder[facing=west]") if y < 46 else None
d.set(13, 45, 24, house_paint)
d.box(11, 40, 23, 11, 40, 27, "waxed_cut_copper")
for Z in (23, 24, 25, 26, 27):
    d.set(11, 41, Z, None)
    d.set(10, 41, Z, None)
d.box(21, 46, 27, 23, 50, 29, lambda x, y, Z: "white_concrete" if x != 22 or Z != 28 else "white_concrete" if y < 50 else "white_concrete")
d.clear(21, 46, 27, 21, 50, 27)
d.clear(23, 46, 27, 23, 50, 27)
d.clear(21, 46, 29, 21, 50, 29)
d.clear(23, 46, 29, 23, 50, 29)
d.box(22, 51, 28, 22, 57, 28, "brown_concrete")
d.box(18, 53, 28, 26, 53, 28, log(PIPE, "x"))
d.box(20, 50, 30, 24, 50, 30, "white_concrete")                     # The radar's beam
d.set(22, 49, 30, STEEL)
for x in (18, 26):
    d.set(x, 54, 28, LAMP)
    d.set(x, 52, 28, LAMP)
d.set(22, 58, 28, LAMP)
d.set(22, 59, 28, "lightning_rod[facing=up]")
d.set(22, 46, 32, "white_concrete")
d.set(22, 47, 32, "waxed_copper_block")
d.set(15, 46, 32, LAMP)
d.set(29, 46, 32, LAMP)
d.box(26, 46, 25, 27, 47, 26, "white_concrete")
d.set(26, 48, 25, slab("smooth_quartz"))

# ------------------------------------------------------------------------------------------------ The boat deck

deck24 = {(x, Z) for x in range(10, 35) for Z in range(12, 35) if abs(x - CX) <= half_beam(20, Z) + 0.3}
boats = {(x, Z) for x in (10, 34) for Z in range(21, 32)}
d.rail(deck24, 24, gaps=boats | {(x, Z) for x in range(18, 27) for Z in range(11, 20)})
for Z in (20, 26, 33):                                              # Posts down to the rail of the main deck
    for x in (10, 34):
        d.box(x, 21, Z, x, 23, Z, house_paint)
for Z in range(14, 34, 5):
    for x in (11, 33):
        lamp(x, 23, Z)


def boat(x1, side, hull_block, trim):
    """A lifeboat, five wide and eleven long, on its chocks at the edge of the deck. Returns what lies inside it, row by row."""
    inside = []
    for i, Z in enumerate(range(21, 32)):
        end = min(i, 10 - i)
        for y in (25, 26, 27):
            w = (1.2, 1.9, 2.4)[y - 25] - (1.6, 0.8, 0.3, 0, 0, 0)[end] * (1.15 if y == 25 else 1)
            if y == 25 and end == 0:
                continue
            for a in range(-2, 3):
                if abs(a) <= w + 0.1:
                    edge = abs(a) + 1 > w + 0.1 or end == 0 or abs(a) > (2.4 - (1.6, 0.8, 0.3, 0, 0, 0)[max(0, end - 1)] + 0.1)
                    if edge or y == 25:
                        d.set(x1 + 2 + a, y, Z, trim if y == 27 else hull_block)
                    else:
                        inside.append((x1 + 2 + a, y, Z))
    for Z in (22, 30):                                              # Davits
        post = x1 + 5 if side < 0 else x1 - 1
        d.box(post, 25, Z, post, 30, Z, "white_concrete")
        tip = x1 + 2
        d.box(min(post, tip), 31, Z, max(post, tip), 31, Z, "white_concrete")
        d.box(tip, 28, Z, tip, 30, Z, chain())
    return inside


garden = boat(8, -1, "white_concrete", "orange_terracotta")
GREENS = ["potatoes[age=7]", "carrots[age=7]", "beetroots[age=3]", "wheat[age=6]"]
for x, y, Z in garden:
    if y == 26:
        row = (Z - 21) // 2
        d.set(x, 26, Z, "moss_block" if x == 10 and Z == 26 else "farmland[moisture=7]" if Z not in (22, 30, 26) else "grass_block")
        if Z in (22, 30, 26):
            d.set(x, 27, Z, {(9, 26): "poppy", (11, 26): "oxeye_daisy", (10, 22): None, (9, 22): "cornflower", (11, 22): "allium", (9, 30): "azure_bluet", (11, 30): "dandelion"}.get((x, Z)))
        else:
            d.set(x, 27, Z, GREENS[row % 4])
d.set(10, 27, 26, "composter[level=4]")
d.tree(10, 27, 29, 3, 1.4, "azalea_leaves", "oak_log")
d.set(10, 26, 29, "dirt")
d.set(13, 25, 25, "water_cauldron[level=2]")
d.set(13, 25, 28, stairs(WOOD, "west"))                             # A step up to it, and a bucket
d.clear(12, 27, 28, 12, 27, 28)
d.set(13, 25, 24, drum())
d.set(13, 26, 24, "flower_pot")
d.set(14, 25, 31, stairs(WOOD, "east"))
d.set(14, 25, 20, drum())
cover = boat(32, 1, "orange_concrete", "orange_concrete")           # The other one is shut, except for its hatch
for i, Z in enumerate(range(21, 32)):
    w = (0.8, 1.6, 2, 2, 2, 2, 2, 2, 2, 1.6, 0.8)[i]
    for a in range(-2, 3):
        if abs(a) <= w and not (a == -2 and Z in (25, 26)):
            d.set(34 + a, 28, Z, "orange_terracotta" if abs(a) == 2 or i in (0, 10) else "orange_concrete" if Z != 26 else "white_concrete")
d.clear(32, 26, 25, 32, 28, 26)
d.set(32, 27, 25, None)
d.set(31, 25, 25, stairs(WOOD, "east"))
d.set(31, 25, 26, stairs(WOOD, "east"))
d.box(31, 26, 25, 31, 26, 26, None)
for x, y, Z in cover:
    if y == 26 and x in (33, 35) and Z % 2:
        d.set(x, 26, Z, stairs("birch", "west" if x == 33 else "east"))
d.set(34, 26, 29, drum("north"))
d.set(34, 29, 26, LAMP)
d.set(10, 28, 21, None)

# ------------------------------------------------------------------------------------------------ The main deck

d.deck_rails(14, 44, gaps={(34, 22), (34, 23), (10, 20), (10, 26), (10, 33), (34, 20), (34, 26), (34, 33)})
d.box(33, 21, 36, 33, 21, 44, log(PIPE, "z"))
d.set(33, 20, 40, STEEL)
d.box(33, 21, 35, 33, 21, 35, "gray_concrete")
for x, Z in ((12, 38), (31, 38)):
    d.box(x, 21, Z, x, 22, Z, "smooth_quartz")
    d.set(x, 23, Z, stairs("smooth_quartz", "south"))
d.box(19, 21, 37, 25, 21, 40, lambda x, y, Z: "waxed_exposed_cut_copper" if x in (19, 25) or Z in (37, 40) else "yellow_terracotta")
d.box(20, 22, 38, 24, 22, 39, slab("waxed_exposed_cut_copper"))
d.set(16, 21, 35, "spruce_planks")
d.set(17, 21, 35, drum())
d.set(18, 21, 35, drum("south"))
# Winches, bollards, and a grill made out of a barrel; the pool beside it
for x in (16, 28):
    d.box(x - 1, 21, 6, x + 1, 22, 6, log(PIPE, "x"))
    d.set(x - 2, 21, 6, "gray_concrete")
    d.set(x - 2, 22, 6, "green_terracotta")
    d.set(x + 2, 21, 6, "gray_concrete")
    d.set(x + 2, 22, 6, "green_terracotta")
for x, Z in ((18, 3), (26, 3), (13, 9), (31, 9)):
    if hull(x, 20, Z) and (x, 21, Z) not in d.plates:
        d.set(x, 21, Z, "polished_blackstone_wall")
        d.set(x, 22, Z, slab("polished_blackstone"))
for x in range(13, 18):
    for Z in range(12, 18):
        if x in (13, 17) or Z in (12, 17):
            d.set(x, 21, Z, "light_blue_terracotta" if (x + Z) % 2 else "white_concrete")
        else:
            d.set(x, 20, Z, "light_blue_concrete")
d.set(16, 21, 18, stairs(WOOD, "north"))
d.set(15, 21, 18, stairs(WOOD, "north"))
d.set(16, 21, 13, "red_wool")                                       # A ball at the bottom of the dry pool
d.set(28, 21, 14, "barrel[facing=up]")
d.set(28, 22, 14, GRATE.replace("top", "bottom"))
d.box(30, 21, 12, 30, 21, 15, slab(WOOD))
d.set(29, 21, 11, stairs(WOOD, "north"))
d.set(27, 21, 11, stairs(WOOD, "north"))
d.box(31, 21, 17, 31, 23, 17, "spruce_fence")
d.set(22, 21, 2, "spruce_fence") if (22, 21, 2) not in d.plates else None
lamp(22, 23, 11)
d.set(22, 21, 8, "gray_concrete")
d.set(22, 22, 8, flap("dark_oak", "south"))
d.box(20, 20, 9, 20, 20, 9, None)
d.ladder(25, 16, 20, 12, "north", None)                             # A hatch down to the steering gear
d.set(25, 21, 12, None)

# The gangway: down her east side to the sand
d.flight(35, 1, 43, "north", 20, 2, "waxed_weathered_cut_copper", None)
for x in (35, 36):
    for Z in (22, 23):
        d.set(x, 20, Z, "waxed_cut_copper")
for i in range(20):
    Z = 43 - i
    d.set(37, i + 1, Z, "waxed_cut_copper") if i else None
    d.set(37, i + 2, Z, BARS)
for Z in (22, 23):
    d.set(37, 20, Z, "waxed_cut_copper")
    d.set(37, 21, Z, BARS)
d.set(35, 21, 22, BARS)
d.set(36, 21, 22, BARS)
d.clear(34, 21, 23, 34, 23, 23)
d.box(34, 21, 22, 34, 21, 22, BARS)
d.box(36, 22, 22, 36, 30, 22, None)

# ------------------------------------------------------------------------------------------------ Her side and the shallows

for side in (-1, 1):
    anchor(lambda a, y, b: d.plate(side, y, a, b), 31, 12, "white_terracotta")
    for y in range(1, 20):                                          # The next cut
        if y % 3:
            d.plate(side, y, 38, "yellow_concrete")
    for Z in range(20, 38, 4):                                      # Portholes along the passages
        d.plate(side, 17, Z, "glass")
for y in range(1, 4):                                               # Timber under her
    for Z in (27, 41):
        for x in (8, 9, 10, 11, 12, 13, 14, 30, 31, 32, 33, 34):
            if not hull(x, y, Z) and (x > 8 or y < 3) and not (Z == 41 and x > 34):
                d.set(x, y, Z, log("stripped_spruce_log", "x" if y % 2 else "z"))
plates_on_sand(d, 1, 33, 6, 38, 3)
for i, (x, Z) in enumerate(((15, 15), (14, 16), (13, 17), (12, 18), (11, 19), (10, 20), (9, 21), (8, 22), (7, 24), (6, 26))):
    for a in (0, 1, 2):                                             # Planks laid through the wet to the hole
        if not hull(x - a, 0, Z + a // 2):
            d.set(x - a, 0, Z + a // 2, "spruce_planks")
bottles(d, 10, 1, 14)
d.set(12, 1, 13, drum())
d.set(13, 1, 20, drum()) if not hull(13, 1, 20) else None
d.set(6, 1, 28, "spruce_planks")
d.set(7, 1, 28, drum())
d.box(4, 1, 41, 6, 1, 43, "spruce_planks")                          # A raft of planks with the cable drum on it
d.box(5, 2, 42, 5, 2, 42, "gray_concrete")
# Blades they have already taken off the spare screw lie beside her
for i, (x, Z) in enumerate(((39, 30), (40, 30), (40, 31), (41, 31), (39, 31), (40, 32), (41, 32))):
    d.set(x, 1, Z, BRONZE)

d.save()
