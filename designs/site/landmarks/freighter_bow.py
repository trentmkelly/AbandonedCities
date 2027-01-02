"""The freighter's bow, pushed up the beach. Z 90-134 of the whole ship, see freighter_kit.

  Deck 25  forecastle: windlass, mast with a look-out, two chairs at the very tip | the crane's jib lies across
  Deck 20  where the cutters sleep and cook | hatch three, shut
  Deck 15  the passages come forward; rope, and a window into the hold
  Deck 10  carpenter and lamps
  Deck 5   the cutters' gear, the chain lockers
  Deck 0   the hole they burnt to get in | hold three, and somebody's house, lashed down with chains
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from freighter_kit import *

d = Piece("freighter_bow", "Freighter, bow", 90)
d.lay()

# ------------------------------------------------------------------------------------------------ Bulkheads and floors

bow_joint(d)
for Z in (93, BREAK):
    d.wall(10, 1, Z, 34, 19, Z, bulkhead)
d.wall(10, 21, BREAK, 34, 24, BREAK, house_paint)
d.passages(93, 108)
for y, floor in ((0, "gray_concrete"), (5, "gray_terracotta"), (10, "green_terracotta"), (15, "gray_terracotta"), (20, "spruce_planks")):
    d.room(10, y, 108, 34, 130, floor)
d.room(13, 0, 94, 31, 106, lambda x, y, Z: "spruce_planks" if 14 <= x <= 30 and x % 4 else rusty(x, y, Z), 14)
d.clear(14, 15, 94, 30, 19, 106)
for Z in range(94, 107):
    for side, wall in ((-1, 13), (1, 31)):
        d.set(wall, 15, Z, "gray_terracotta")
# Forward of the chain lockers there is nothing but steel
d.wall(14, 1, 120, 30, 19, 120, rusty)
for y in range(1, 20):
    for Z in range(121, 131):
        for x in range(14, 31):
            if hull(x, y, Z) and (x, y, Z) not in d.plates:
                d.clear(x, y, Z, x, y, Z)
d.wall(16, 0, 121, 28, 7, 131, "brown_concrete")

# ------------------------------------------------------------------------------------------------ The hole in the bow and the stairs

burnt = lambda x, y, Z: pick(grain(x, y, Z), "orange_terracotta", 0.45, "waxed_copper_block", 0.7, "black_terracotta")
RAGGED = {109: (1, 3), 110: (1, 5), 111: (1, 6), 112: (1, 6), 113: (1, 5), 114: (1, 4), 115: (1, 2)}
for Z, (low, high) in RAGGED.items():
    for y in range(low, high + 1):
        x = d.side(1, y, Z)
        d.cut(x - 2, y, Z, x, y, Z, lambda x, y, Z: (x, y, Z) in d.plates and y != 5)
for Z in range(108, 117):
    for y in range(1, 8):
        x = d.side(1, y, Z)
        if (x, y, Z) in d.blocks and (x, y, Z) in d.plates and not all(RAGGED.get(Z + a, (9, 9))[0] > y + b or RAGGED.get(Z + a, (0, 0))[1] < y + b for a in (-1, 0, 1) for b in (-1, 0, 1)):
            d.blocks[x, y, Z] = burnt(x, y, Z)
for y in (0, 5, 10, 15, 20):
    d.flight(20, y + 1, 114, "north", 5, 2, STEEL, STEEL)
for y in (5, 10, 15, 20, 25):                                       # Railings beside the stairwell
    d.box(22, y + 1, 110, 22, y + 1, 113, BARS)
d.box(22, 1, 111, 22, 2, 114, BARS)
d.clear(22, 2, 111, 22, 2, 112)
for y in (4, 9, 14, 19):
    d.set(24, y, 112, LAMP)
    d.set(23, y, 109, LAMP)

# Deck 0: the cutters' things, where they step in
d.set(18, 1, 109, drum())
d.set(18, 2, 109, chip())
bottles(d, 23, 1, 117, 2)
d.set(25, 1, 109, "cauldron")
d.door(18, 1, BREAK, "north", "iron", open=True)
d.wall(17, 1, BREAK, 17, 3, BREAK, STEEL)
d.set(19, 1, BREAK, STEEL)
d.set(19, 2, BREAK, STEEL)
d.set(18, 3, BREAK, LAMP)

# Deck 5: helmets, masks and gloves on their hooks; behind them the chains lie in their lockers
for x in (16, 17, 18, 27, 28):
    if hull(x - 1, 6, 108) and hull(x + 1, 6, 108):
        d.set(x, 6, 108, "brown_terracotta")
        d.set(x, 7, 108, "brown_terracotta" if x % 2 else "waxed_cut_copper")
        d.set(x, 8, 108, slab("spruce"))
for x, block in ((16, "orange_carpet"), (17, "brown_carpet"), (18, "orange_carpet"), (27, "orange_carpet")):
    d.set(x, 9, 108, block)
d.box(26, 6, 110, 26, 6, 112, stairs("spruce", "east"))
bottles(d, 24, 6, 108, 2)
d.set(17, 6, 110, drum())
d.set(17, 6, 111, drum("east"))
d.set(17, 7, 110, "flower_pot")
d.loot(17, 6, 112, "tools", "east")
d.wall(14, 6, 116, 30, 9, 116, rusty)
d.wall(22, 6, 117, 22, 9, 119, rusty)
d.clear(20, 6, 116, 20, 7, 116)
d.clear(24, 6, 116, 24, 7, 116)
for x in (20, 24):
    for a, Z, high in ((-1, 117, 1), (0, 118, 2), (1, 118, 1), (0, 119, 3), (-1, 119, 2), (1, 119, 3), (-1, 118, 1)):
        if (x + a, 6, Z) not in d.plates and hull(x + a, 6, Z):
            d.box(x + a, 6, Z, x + a, 5 + high, Z, lambda px, y, pz: chain("xz"[(px + y) % 2]) if (px + pz + y) % 3 else "gray_concrete")
    for y in range(9, 27):                                          # ... and hang down from the windlass
        d.set(x, y, 119, chain())

# Deck 10: the carpenter
d.box(16, 11, 108, 16, 11, 113, slab("spruce", top=True))
d.set(16, 12, 109, "stonecutter[facing=east]")
d.set(16, 12, 111, chip("birch"))
d.set(16, 12, 112, "flower_pot")
d.set(17, 11, 108, "crafting_table")
d.set(15, 11, 109, drum("east"))
d.set(15, 11, 111, drum("east"))
for Z, high in ((108, 4), (109, 3), (110, 3), (111, 2)):
    d.box(28, 11, Z, 28, 10 + high, Z, log("stripped_spruce_log"))
    d.set(29, 11, Z, log("stripped_oak_log", "z"))
d.set(27, 11, 108, "barrel[facing=south]")
d.set(26, 11, 108, drum("south"))
d.box(23, 11, 115, 25, 11, 115, slab("spruce", top=True))
d.set(24, 12, 115, "redstone_lamp")
d.set(25, 12, 115, "redstone_lamp")
d.set(23, 12, 115, chip())
d.set(19, 11, 116, "grindstone[face=floor,facing=north]")

# Deck 15: rope, and the passages
d.clear(11, 16, BREAK, 12, 18, 108)
d.clear(32, 16, BREAK, 33, 18, 108)
d.box(13, 16, 108, 13, 19, 108, None)
for x in (13, 31):
    d.clear(x, 16, 108, x, 19, 108)
for x, Z, high in ((26, 108, 2), (27, 108, 2), (26, 109, 1), (28, 108, 1), (16, 108, 2), (17, 108, 1)):
    d.box(x, 16, Z, x, 15 + high, Z, "packed_mud")
d.set(15, 16, 110, "stripped_spruce_log[axis=z]")
d.set(15, 16, 111, "stripped_spruce_log[axis=z]")
d.box(27, 16, 112, 27, 16, 114, slab("spruce", top=True))
d.set(27, 17, 113, "flower_pot")
d.set(17, 16, 113, drum())
d.set(24, 16, 116, stairs("spruce", "south"))
# Windows from the passages into the hold below
for Z in (96, 97, 98, 101, 102, 103):
    for x in (13, 31):
        d.set(x, 17, Z, BARS)

# ------------------------------------------------------------------------------------------------ Hold three: somebody is moving house

for Z in (95, 99, 103):                                             # Ribs
    for y in range(1, 15):
        for side in (-1, 1):
            x = d.side(side, y, Z) - side
            while (x, y, Z) in d.plates:
                x -= side
            d.set(x, y, Z, rusty)
HX, HZ = 17, 96                                                     # The house: nine wide, seven deep, its door to the south
WALL, TRIM, ROOF = "light_blue_terracotta", "white_concrete", "dark_oak"
WALL = "yellow_terracotta"
for x in range(HX - 1, HX + 10):                                    # On sleepers
    for Z in (HZ, HZ + 3, HZ + 6):
        d.set(x, 1, Z, "stripped_spruce_log[axis=x]")
d.box(HX, 2, HZ, HX + 8, 2, HZ + 7, "birch_planks")
for x in range(HX, HX + 9):
    for Z in range(HZ, HZ + 7):
        edge = x in (HX, HX + 8) or Z in (HZ, HZ + 6)
        if edge:
            corner = x in (HX, HX + 8) and Z in (HZ, HZ + 6)
            d.box(x, 3, Z, x, 5, Z, log("stripped_birch_log") if corner else "white_terracotta")
        d.set(x, 6, Z, "birch_planks")
for i in range(5):                                                  # Gables east and west, a roof of dark boards
    for x in range(HX - 1, HX + 10):
        for Z, facing in ((HZ - 1 + i, "south"), (HZ + 7 - i, "north")):
            if i < 4:
                d.set(x, 6 + i, Z, stairs(ROOF, facing))
        if i == 4:
            d.set(x, 10, HZ + 3, slab(ROOF))
    if i < 4:
        for x in (HX, HX + 8):
            d.box(x, 6 + i, HZ + i, x, 6 + i, HZ + 6 - i, "white_terracotta" if i else "birch_planks")
d.set(HX, 8, HZ + 3, "glass")
d.set(HX + 8, 8, HZ + 3, "glass")
d.box(HX + 6, 7, HZ + 1, HX + 6, 12, HZ + 1, "bricks")
d.set(HX + 6, 13, HZ + 1, "flower_pot")
for x in (HX + 2, HX + 6):                                          # Windows with shutters and flower boxes
    d.set(x, 4, HZ + 6, "glass_pane")
    d.set(x - 1, 4, HZ + 7, flap("dark_oak", "south"))
    d.set(x + 1, 4, HZ + 7, flap("dark_oak", "south"))
    d.set(x, 3, HZ + 7, flap("dark_oak", "south", open=False, half="top"))
    d.set(x, 4, HZ + 7, "potted_red_tulip" if x < 20 else "potted_cornflower")
for Z in (HZ + 2, HZ + 4):
    d.set(HX, 4, Z, "glass_pane")
    d.set(HX + 8, 4, Z, "glass_pane")
d.box(HX + 2, 4, HZ, HX + 3, 4, HZ, "glass_pane")
d.door(HX + 4, 3, HZ + 6, "north", "dark_oak")
d.set(HX + 4, 2, HZ + 8, stairs("birch", "north"))
d.set(HX + 4, 1, HZ + 8, "birch_planks")
d.set(HX + 4, 1, HZ + 9, stairs("birch", "north"))
d.set(HX + 3, 3, HZ + 7, None)
d.set(HX + 5, 5, HZ + 7, LAMP)
d.set(HX + 4, 2, HZ + 7, "birch_planks")
# ... inside it everything stands where it always stood
d.box(HX + 1, 3, HZ + 1, HX + 1, 3, HZ + 2, "smooth_quartz")
d.set(HX + 1, 3, HZ + 1, "furnace[facing=east,lit=false]")
d.set(HX + 1, 3, HZ + 5, "water_cauldron[level=2]")
d.set(HX + 1, 4, HZ + 1, "flower_pot")
d.set(HX + 3, 3, HZ + 3, "dark_oak_fence")
d.set(HX + 3, 4, HZ + 3, "white_carpet")
chair(d, HX + 2, 3, HZ + 4, "north", "dark_oak")
chair(d, HX + 4, 3, HZ + 3, "west", "dark_oak")
d.box(HX + 6, 3, HZ + 1, HX + 6, 5, HZ + 1, "bricks")
d.set(HX + 6, 3, HZ + 1, "campfire[facing=south,lit=false,signal_fire=false,waterlogged=false]")
d.bed(HX + 7, 3, HZ + 4, "north", "red")
d.set(HX + 7, 3, HZ + 5, "bookshelf")
d.set(HX + 7, 4, HZ + 5, "potted_poppy")
d.box(HX + 4, 3, HZ + 1, HX + 5, 3, HZ + 1, "red_carpet")
d.box(HX + 4, 3, HZ + 2, HX + 5, 3, HZ + 2, "red_carpet")
d.loot(HX + 7, 3, HZ + 2, "home", "west")
d.ladder(HX + 1, 3, 6, HZ + 3, "east")
d.box(HX + 5, 7, HZ + 2, HX + 6, 7, HZ + 4, "light_blue_carpet")    # The child's room under the roof
d.set(HX + 6, 7, HZ + 2, "bricks")
d.bed(HX + 6, 7, HZ + 3, "east", "light_blue")
d.set(HX + 4, 7, HZ + 2, "barrel[facing=south]")
d.set(HX + 4, 8, HZ + 2, None)
# ... and the garden has come along as well: trees in crates, a gate, a letter box, a dog's house, turf on a pallet
for x, Z, high in ((14, 105, 5), (29, 105, 6), (29, 95, 5)):
    d.box(x - 1, 1, Z - 1, x + 1, 1, Z + 1, lambda px, y, pz, x=x, Z=Z: "dirt" if px == x and pz == Z else "spruce_planks" if (px, pz) != (x, Z) else None)
    d.tree(x, 2, Z, high, 1.9, "cherry_leaves" if x == 14 else "birch_leaves", "cherry_log" if x == 14 else "birch_log")
d.box(28, 1, 99, 29, 2, 101, "moss_block")
d.box(28, 3, 99, 29, 3, 100, "moss_carpet")
d.set(14, 1, 101, "birch_planks")
d.set(14, 2, 101, slab("dark_oak"))
d.set(14, 1, 100, stairs("birch", "north"))
d.set(23, 1, 105, "birch_fence")
d.set(23, 2, 105, "red_terracotta")
d.box(25, 1, 105, 27, 1, 105, "birch_fence")
d.box(16, 1, 105, 18, 1, 105, "birch_fence")
for x, s in ((HX - 1, -1), (HX + 9, 1)):                            # Chains over the eaves down to the deck
    for Z in (HZ + 1, HZ + 5):
        d.set(x, 5, Z, chain())
        d.box(x, 2, Z, x, 4, Z, chain())
for x in (HX, HX + 8):                                              # ... and two over the ridge
    d.set(x, 10, HZ + 3, ROOF + "_planks")
    d.box(x, 11, HZ + 3, x, 19, HZ + 3, chain())
# The door from the rooms in the north, a ladder to the deck
d.door(19, 1, 93, "south", "iron", open=True)
d.ladder(25, 1, 20, 106, "north", rusty)
d.set(25, 21, 106, flap("iron", "north"))
for x in (17, 27):
    for Z in (96, 104):
        d.set(x, 19, Z, LAMP)

# ------------------------------------------------------------------------------------------------ The main deck: hatch three, the crane

for x in range(14, 31):
    for Z in range(95, 106):
        edge = x in (14, 30) or Z in (95, 105)
        if edge:
            d.box(x, 21, Z, x, 22, Z, "waxed_exposed_cut_copper" if (x + Z) % 5 else "waxed_cut_copper")
        else:
            d.set(x, 20, Z, None)
            d.clear(x, 20, Z, x, 20, Z)
        ridge = (Z - 95) % 4 == 2
        d.set(x, 23, Z, pick(rust(x, 30, Z, 51), "yellow_terracotta", 0.56, "waxed_exposed_copper", 0.64, "brown_terracotta"))
        if ridge and 15 <= x <= 29:
            d.set(x, 24, Z, slab("waxed_exposed_cut_copper"))
for x in (17, 27):
    d.set(x, 20, 96, LAMP)
for x in (17, 27):
    d.set(x, 19, 96, None)
    d.clear(x, 19, 96, x, 19, 96)
    d.box(x, 19, 96, x, 19, 96, LAMP)
    d.set(x, 20, 96, "brown_concrete")
    d.set(x, 21, 96, "brown_concrete")
    d.set(x, 22, 96, "brown_concrete")
    d.set(x, 20, 104, "brown_concrete")
    d.set(x, 21, 104, "brown_concrete")
    d.set(x, 22, 104, "brown_concrete")
for x in (HX, HX + 8):
    d.box(x, 20, HZ + 3, x, 22, HZ + 3, chain())
# Crates on the hatch, something to climb up by
d.set(13, 21, 99, drum())
d.set(13, 22, 99, None)
d.box(13, 21, 100, 13, 22, 100, "spruce_planks")
d.set(13, 21, 101, None)

YELLOW = lambda x, y, Z: pick(rust(x, y, Z, 61), "yellow_terracotta", 0.52, "orange_terracotta", 0.62, "waxed_cut_copper", 0.7, "brown_terracotta")
d.box(21, 21, 90, 23, 29, 92, YELLOW)
d.clear(22, 21, 91, 22, 29, 91)
d.ladder(22, 21, 30, 91, "north")
d.clear(22, 21, 90, 22, 22, 90)
d.box(20, 30, 90, 24, 30, 93, YELLOW)
d.set(22, 30, 91, "ladder[facing=north]")
for x, Z in ((20, 90), (24, 90), (20, 93), (24, 93)):
    d.box(x, 31, Z, x, 33, Z, YELLOW)
d.box(21, 31, 93, 23, 31, 93, YELLOW)
d.box(21, 32, 93, 23, 33, 93, "glass")
d.box(20, 31, 91, 20, 31, 92, YELLOW)
d.box(20, 32, 91, 20, 33, 92, "glass")
d.box(24, 32, 91, 24, 33, 92, "glass")
d.box(24, 31, 91, 24, 31, 92, YELLOW)
d.box(20, 34, 90, 24, 34, 93, YELLOW)
d.set(22, 34, 91, LAMP)
d.box(21, 31, 90, 21, 33, 90, YELLOW)
d.set(23, 31, 92, "lever[face=floor,facing=north,powered=false]")
d.set(21, 31, 92, stairs("dark_oak", "north"))
d.set(23, 31, 91, "flower_pot")
for x in (20, 24):                                                  # The jib at rest, on a trestle on the forecastle
    for Z in range(94, 112):
        d.set(x, 30, Z, YELLOW)
        if Z % 3 == 0 and x == 20:
            d.box(21, 30, Z, 23, 30, Z, "waxed_cut_copper")
d.box(20, 30, 112, 24, 30, 112, YELLOW)
d.box(20, 26, 111, 20, 29, 111, "brown_concrete")
d.box(24, 26, 111, 24, 29, 111, "brown_concrete")
d.box(22, 27, 112, 22, 29, 112, chain())
d.set(22, 31, 112, LAMP)
d.set(20, 31, 98, LAMP)
d.set(24, 31, 98, LAMP)

d.deck_rails(90, 106)
d.box(33, 21, 90, 33, 21, 105, log(PIPE, "z"))
for Z in (92, 99, 104):
    d.set(33, 20, Z, STEEL)
for x in (11, 12):
    d.set(x, 21, 105, "gray_concrete")
# Doors into the forecastle
for x in (16, 27):
    d.door(x, 21, BREAK, "south", "spruce", open=True)
    d.set(x, 23, BREAK, LAMP)
for x in (19, 24):
    d.set(x, 22, BREAK, "glass")

# ------------------------------------------------------------------------------------------------ Deck 20: where the cutters live now

d.wall(12, 21, 120, 32, 24, 120, "spruce_planks")
d.clear(21, 21, 120, 21, 22, 120)
for i, (x, Z) in enumerate(((12, 110), (12, 113), (13, 116), (31, 110), (31, 113), (30, 116))):           # Mats, a blanket each, their bags
    facing = "west" if x < CX else "east"
    colour = ("red", "orange", "light_blue", "green", "brown", "yellow")[i]
    if (x, 21, Z) in d.plates:
        x += 1 if x < CX else -1
    s = 1 if x < CX else -1
    d.bed(x + s, 21, Z, facing, colour)
    d.set(x + 2 * s, 21, Z, f"{colour}_carpet")
    d.set(x, 21, Z + 1, drum() if i % 3 else "brown_wool")
    d.set(x, 22, Z + 1, ("flower_pot", "white_candle[candles=2,lit=false]", "potted_dandelion")[i % 3])
d.box(25, 21, 117, 27, 21, 118, slab("spruce", top=True))           # Their kitchen
d.set(25, 22, 117, "light_weighted_pressure_plate")
d.set(27, 22, 118, "flower_pot")
d.set(26, 21, 119, "furnace[facing=north,lit=false]")
d.set(27, 21, 119, "cauldron")
d.set(26, 22, 119, log(PIPE))
d.box(26, 23, 119, 26, 24, 119, log(PIPE))
for x, Z in ((26, 116), (24, 118)):
    d.set(x, 21, Z, stairs("spruce", "west" if x == 24 else "north"))
d.loot(28, 21, 119, "kitchen", "north")
d.set(17, 21, 118, "jukebox")
d.set(16, 21, 118, "orange_wool")
d.set(17, 21, 119, "red_wool")
d.box(16, 21, 117, 18, 21, 117, "red_carpet")
for x in (16, 28):
    d.set(x, 24, 112, LAMP)
    d.set(x, 24, 118, LAMP)
d.set(22, 24, 118, LAMP)
for x, colour in ((15, "orange_wool"), (16, "white_wool"), (17, "brown_wool")):
    d.set(x, 24, 115, colour)
# Before the chains: nets, old signal lamps, and a chest behind them
for x, Z, high in ((18, 122, 2), (19, 122, 1), (25, 122, 2), (26, 123, 1), (19, 124, 1)):
    d.box(x, 21, Z, x, 20 + high, Z, "packed_mud" if x % 2 else "brown_wool")
d.loot(22, 21, 127, "warehouse", "north")
d.set(21, 21, 127, drum())
d.set(23, 21, 127, drum("north"))
d.set(22, 24, 124, LAMP)

# ------------------------------------------------------------------------------------------------ Deck 25: the forecastle

for x in (20, 24):                                                  # Windlass: two drums on one shaft, the chains go forward to their pipes
    for y, Z, block in ((26, 118, "gray_concrete"), (27, 118, "gray_concrete"), (26, 119, "gray_concrete"), (27, 119, "gray_concrete"), (26, 117, STEEL)):
        d.set(x, y, Z, block)
    d.set(x + (1 if x > CX else -1), 27, 118, "brown_terracotta")
    d.set(x + (2 if x > CX else -2), 27, 118, "black_terracotta")
    d.set(x + (2 if x > CX else -2), 26, 118, "black_terracotta")
    d.box(x, 26, 120, x, 26, 124, chain("z"))
    d.set(x, 26, 125, "black_terracotta")
d.box(21, 27, 118, 23, 27, 118, log(PIPE, "x"))
d.set(22, 26, 118, "waxed_cut_copper")
d.set(22, 28, 118, "lever[face=floor,facing=north,powered=false]")
for x, Z in ((16, 120), (28, 120), (18, 126), (26, 126), (14, 110), (30, 110)):                            # Bollards
    for a in (0, 1):
        d.set(x, 26, Z + a, "polished_blackstone_wall")
        d.set(x, 27, Z + a, slab("polished_blackstone"))
for x in (17, 27):                                                  # Ventilators
    d.box(x, 26, 115, x, 27, 115, "smooth_quartz")
    d.set(x, 28, 115, stairs("smooth_quartz", "north"))
for side in (-1, 1):                                                # A railing where the plates end
    x = d.side(side, 25, 107)
d.rail({(x, Z) for Z in range(107, 112) for x in range(10, 35) if hull(x, 25, Z)}, 25, gaps={(x, 111) for x in range(0, 45)} | {(20, 107), (24, 107)})
d.box(21, 21, 107, 23, 24, 107, house_paint)
# Ladders from the main deck beside the doors
d.ladder(14, 21, 25, 106, "north", None)
d.set(14, 26, 107, None)
d.clear(14, 26, 107, 14, 26, 107)
d.box(15, 21, 106, 15, 21, 106, None)
# The mast, with a look-out to climb up to
d.box(22, 26, 115, 22, 44, 115, lambda x, y, Z: "yellow_terracotta" if y < 41 else "brown_terracotta")
d.ladder(22, 26, 37, 116, "south", None)
for x in range(20, 25):
    for Z in range(113, 118):
        if (x, Z) not in ((22, 115), (22, 116)) and abs(x - 22) + abs(Z - 115) < 4:
            d.set(x, 37, Z, "waxed_cut_copper")
d.rail({(x, Z) for x in range(20, 25) for Z in range(113, 118) if abs(x - 22) + abs(Z - 115) < 4}, 37)
d.box(19, 41, 115, 25, 41, 115, log(PIPE, "x"))
for x in (19, 25):
    d.set(x, 42, 115, LAMP)
    d.set(x, 40, 115, LAMP)
d.set(22, 45, 115, LAMP)
d.set(22, 46, 115, "lightning_rod[facing=up]")
# Two chairs at the very tip, and a tea glass
d.box(21, 26, 130, 23, 26, 130, slab("spruce"))
chair(d, 21, 26, 129, "south", "spruce")
chair(d, 23, 26, 129, "south", "spruce")
d.set(22, 26, 129, drum())
d.set(22, 27, 129, "flower_pot")
d.box(21, 26, 130, 23, 26, 130, None)

# ------------------------------------------------------------------------------------------------ Her side: anchors, marks, the sign

for side in (-1, 1):
    x = d.side(side, 22, 123)
    for y in (21, 22, 23):
        for Z in (122, 123, 124):
            d.plate(side, y, Z, "black_terracotta" if (y, Z) == (22, 123) else "brown_concrete")
    out = x + side
    if side < 0:                                                    # The west one is still up
        d.box(out, 20, 123, out, 22, 123, chain())
        base = 14
    else:                                                           # The east one stands on the sand
        d.box(out, 7, 123, out, 22, 123, chain())
        base = 1
    anchor(lambda a, y, b: d.set(out, y, a, b), 121, base, STEEL)
    for a in (121, 125):
        d.set(out - side, base + 2, a, STEEL) if base == 1 else None
    # The sign at the bow, pale, high up
    anchor(lambda a, y, b: d.plate(side, y, a, b), 110, 15, "white_terracotta")
    for y in range(2, 10, 2):                                       # Draught marks at the stem
        d.plate(side, y, 117, "white_terracotta")
    for y in range(1, 20):                                          # Where the next cut goes
        if y % 3:
            d.plate(side, y, 97, "yellow_concrete")
# The plate that came out of the hole hangs from a davit on the forecastle
d.box(34, 28, 112, 37, 28, 112, "brown_concrete")
d.box(34, 26, 112, 34, 27, 112, "brown_concrete")
d.set(36, 27, 112, STEEL)
d.box(36, 11, 112, 36, 26, 112, chain())
for Z in range(110, 115):
    for y in range(6, 11):
        if (Z, y) not in ((110, 10), (114, 6), (114, 10)):
            d.set(36, y, Z, burnt(36, y, Z) if Z in (110, 114) or y in (6, 10) else paint(33, y - 5, Z))

# ------------------------------------------------------------------------------------------------ The beach

path = [(22 + min(11, max(0, (134 - Z))), Z) for Z in range(134, 111, -1)]
for x, Z in path:
    for a in (-1, 0, 1):
        for b in (0, 1):
            if Z + b <= 134 and not hull(x + a, 0, Z + b) and grain(x // 2, Z // 2, a) > 0.16:
                d.set(x + a, 0, Z + b, pick(grain((x + a) // 3, Z // 3, 5), "brown_concrete", 0.3, "waxed_cut_copper", 0.5, "gray_concrete", 0.75, "brown_terracotta"))
for x in range(28, 36):
    for Z in range(110, 114):
        if not hull(x, 0, Z):
            d.set(x, 0, Z, pick(grain(x // 3, Z // 2, 6), "brown_concrete", 0.3, "waxed_cut_copper", 0.5, "gray_concrete", 0.75, "brown_terracotta"))
plates_on_sand(d, 38, 116, 42, 120, 3)
plates_on_sand(d, 39, 105, 43, 110, 2, 2)
bottles(d, 33, 1, 107)
bottles(d, 35, 1, 107)
d.set(32, 1, 115, drum())
d.set(33, 1, 116, drum("up"))
# Cables from her bow to the winches up the beach
for x, Z0 in ((14, 116), (30, 119)):
    x0 = x
    d.box(x, 1, Z0, x, 1, 134, chain("z"))
    d.set(x, 1, Z0, STEEL)
    d.set(x, 2, Z0, STEEL)
    d.mark(x, 1, 134, "cable", "south")
for y in range(1, 3):
    for x, Z in ((15, 116), (16, 116), (17, 116), (18, 116)):
        if not hull(x, y, Z):
            d.set(x, y, Z, chain("x")) if y == 2 else None
for x, Z in ((27, 119), (28, 119), (29, 119), (26, 119), (25, 119)):
    if not hull(x, 2, Z):
        d.set(x, 2, Z, chain("x"))
# The tarpaulin in the shade of her side: cushions, tea, a game
tarpaulin(d, 4, 95, 9, 103, 5)
for x in range(5, 10):
    for Z in range(96, 103):
        d.set(x, 1, Z, "brown_carpet" if (x + Z) % 2 else "red_carpet")
for x, Z, block in ((9, 97, "orange_wool"), (9, 99, "red_wool"), (9, 101, "yellow_wool"), (7, 96, "light_blue_wool"), (6, 102, "orange_wool")):
    d.set(x, 1, Z, block)
d.set(7, 1, 99, slab("spruce"))
d.set(7, 1, 100, slab("spruce"))
d.set(6, 1, 98, "flower_pot")
d.set(3, 1, 98, "campfire[facing=south,lit=false,signal_fire=false,waterlogged=false]")
d.set(3, 1, 99, "cauldron")
d.set(3, 1, 101, drum())
d.set(3, 2, 101, "flower_pot")
d.set(8, 1, 96, drum("west"))
d.box(9, 1, 97, 9, 1, 97, "orange_wool")
plates_on_sand(d, 1, 106, 6, 111, 4, 1)
d.box(3, 5, 108, 4, 5, 109, None)
for y in range(1, 4):                                               # Timber that keeps her upright
    for Z in (92, 104):
        for x in (9, 10, 11, 33, 34, 35):
            if not hull(x, y, Z):
                d.set(x, y, Z, log("stripped_spruce_log", "x" if y % 2 else "z"))

d.save()
