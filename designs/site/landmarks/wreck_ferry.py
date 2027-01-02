"""The ferry. She ran up the beach with her mouth open: the visor of her bow is raised and the ramp lies on the sand.

  Roof 18     bridge roof with mast and radar, funnel up to 25, the skylight of the ballroom
  Deck 14     bridge, captain, two cabins, crew mess | the upper half of the ballroom | lifeboats, one of them gone
  Deck 9      saloon with rows of seats, hall with a kiosk, ballroom, galley and washrooms, promenades all around
  Deck 4      cars, the casing with the stairs, the doors to the engine
  Deck 1      engine room, two blocks high, and two decks higher above the engine itself
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrecks_kit import *

d = Ship("wreck_ferry", "Ferry on the beach", size=57, world="site")

CX = 28
CARS, SALOON, BOATS, ROOF = 4, 9, 14, 18
MOUTH = 44                                                          # North of it the hull, south of it the visor
HULL, CREAM = "cyan_concrete", WHITE
rust = Rust("ferry", 7, 4, 8)
grime = Noise("ferry-grime", 5, 4, 6)


def half(y, z):
    tip = 43.5 + 0.75 * y
    tail = {1: 7, 2: 4, 3: 2}.get(y, 1)
    if z > tip or z < tail:
        return -1
    t = min(1, (tip - z + 0.5) / (17 - 0.3 * y))
    fore = 1 - (1 - t) ** 2.3
    aft = min(1, 0.86 + 0.07 * (z - tail)) if y > 3 else min(1, 0.6 + 0.08 * (z - tail))
    return 9.4 * {1: 0.8, 2: 0.92, 3: 0.98}.get(y, 1) * fore * aft


def paint(x, y, z):
    if y == 1 and abs(x - 28) < half(1, z) - 1:                     # What the engineers walk on
        return "polished_andesite" if grime.share(x, y, z) < 0.6 else "andesite"
    if y <= 2:
        return rust.on("mangrove_planks", x, y, z, 0.35)
    if y == 9:
        return rust.on(CREAM, x, y, z, 0.3)
    if y > 9:
        return rust.on(CREAM, x, y, z, 0.22)
    # More of it low down, where the sea stood
    return rust.on("white_terracotta" if y == 7 else HULL, x, y, z, {3: 0.6, 4: 0.5, 5: 0.42, 6: 0.36}.get(y, 0.3))


def house(x, y, z):
    return rust.on(CREAM, x, y, z, 0.14)


hull = Hull(d, CX, half, 1, 9, 1, 52)
hull.draw(paint)
hull.soften(lambda x, y, z: "mangrove" if y <= 2 or rust.noise.share(x, y, z) > 0.6 else "warped")
hull.deck(CARS, lambda x, y, z: "gray_concrete" if grime.share(x, y, z) < 0.75 else "cyan_terracotta")
hull.deck(SALOON, "spruce_planks")

# ------------------------------------------------------------------------------------------------ The open mouth

visor = {}
for (x, y, z), block in list(d.blocks.items()):
    if z > MOUTH and y > CARS:
        if y < SALOON and (x, y, z) in hull.skin or y == SALOON:
            visor[x, y, z] = block
        del d.blocks[x, y, z]
        d.plates.discard((x, y, z))
for (x, y, z), block in visor.items():                              # Swung up around its hinge
    up, back = SALOON + (z - MOUTH), MOUTH + 1 + (SALOON - y)
    if "stairs" not in block:
        d.set(x, up, back, block if y < SALOON else rust.on(HULL, x, y, z, 0.4))
for side in (-1, 1):                                                # Its arms
    d.line(CX + side * 4, SALOON + 1, MOUTH - 2, CX + side * 4, SALOON + 4, MOUTH + 1, STEEL)
    d.set(CX + side * 4, SALOON + 1, MOUTH - 2, "polished_blackstone")
for y in range(CARS + 1, SALOON + 1):                               # The frame of the mouth
    for x in range(CX - 9, CX + 10):
        if (x, y, MOUTH) in hull.cells:
            edge = y == SALOON or (x - 1, y, MOUTH) not in hull.cells or (x + 1, y, MOUTH) not in hull.cells
            d.plates.discard((x, y, MOUTH))
            d.clear(x, y, MOUTH, x, y, MOUTH)
            if edge:
                d.set(x, y, MOUTH, "yellow_concrete" if (x + y) % 2 else BLACK)
                d.plates.add((x, y, MOUTH))
for i, z in enumerate(range(MOUTH + 1, 54)):                        # The ramp
    stand = 10 - max(0, i)                                          # In halves
    for x in range(CX - 3, CX + 4):
        if stand < 2:
            continue
        y = (stand - 1) // 2
        border = abs(x - CX) == 3
        d.plates.discard((x, y, z))
        d.set(x, y, z, ("polished_blackstone" if border else "polished_andesite") if stand % 2 == 0 else slab("polished_blackstone" if border else "polished_andesite"))
        for up in range(y + 1, CARS + 2):
            d.plates.discard((x, up, z))
            d.clear(x, up, z, x, up, z)
for side in (-1, 1):
    for i in range(5):                                              # Chains that let it down
        d.box(CX + side * 4, SALOON - 2 - i, MOUTH + 1 + i, CX + side * 4, SALOON - 1 - i, MOUTH + 1 + i, chain("y"))
    d.set(CX + side * 4, SALOON - 1, MOUTH + 1, STEEL)
d.closed = True

# ------------------------------------------------------------------------------------------------ Engine room

def casing(x, y, z):
    return rust.on(PALE, x, y, z, 0.12)


hull.wall(26, 2, 3, casing)
hull.wall(7, 2, 3, casing)
d.clear(CX - 2, CARS, 8, CX + 2, CARS, 16)                          # Open above the engine
d.walls(CX - 3, CARS + 1, 7, CX + 3, SALOON - 1, 17, casing)
for z in range(8, 16):                                              # The engine, its eight heads and the walks beside it
    d.box(CX - 1, 2, z, CX + 1, 3, z, "green_terracotta")
    d.box(CX - 1, 4, z, CX + 1, 4, z, "green_terracotta" if z % 2 else STEEL)
    for x in (CX - 1, CX + 1):
        d.set(x, 5, z, "waxed_oxidized_cut_copper_slab[type=bottom]" if z % 2 else "polished_blackstone")
    d.set(CX, 5, z, "polished_basalt[axis=z]")
    if z % 2:
        d.set(CX - 2, 2, z, button("west"))
        d.set(CX + 2, 2, z, button("east"))
d.box(CX, 2, 16, CX, 3, 16, "polished_basalt[axis=z]")
d.box(CX, 2, 17, CX, 2, 17, "polished_basalt[axis=z]")
d.box(CX, 6, 9, CX, 8, 9, "polished_basalt[axis=y]")                # Exhausts
for z in (10, 14):
    for x in (CX - 2, CX + 2):
        d.set(x, 8, z, LAMP)
for side in (-1, 1):                                                # Tanks, generators, the bench
    d.box(CX + side * 5, 2, 9, CX + side * 6, 3, 11, "waxed_weathered_cut_copper")
    d.box(CX + side * 5, 2, 13, CX + side * 5, 2, 16, "iron_block" if side > 0 else "blast_furnace[facing=east,lit=false]")
    for z in (12, 18, 23):
        d.set(CX + side * 4, CARS, z, LAMP)
d.box(CX - 7, 2, 20, CX - 7, 3, 24, lambda x, y, z: "loom[facing=east]" if y == 3 and z % 2 else "smithing_table")
d.set(CX - 6, 2, 25, "anvil[facing=east]")
d.loot(CX - 5, 2, 25, "tools", "north")
d.set(CX - 4, 2, 25, "crafting_table")
for z in range(20, 25):                                             # The switchboard, and a stool before it
    d.set(CX + 7, 2, z, "iron_block")
    d.set(CX + 7, 3, z, "observer[facing=east]" if z % 2 else "lever[face=wall,facing=west]")
d.set(CX + 5, 2, 22, "spruce_stairs[facing=west,half=bottom]")
d.set(CX + 6, 2, 25, "water_cauldron[level=1]")
d.set(CX + 4, 2, 25, "barrel[facing=up]")
d.set(CX + 4, 3, 25, "flower_pot")

# Down to it: a stair inside the casing
d.walls(CX - 3, CARS + 1, 17, CX + 3, SALOON - 1, 23, casing)
d.clear(CX - 2, CARS + 1, 18, CX + 2, SALOON - 1, 22)
d.flight(CX + 1, 2, 19, "south", 3, 1, "polished_andesite", "polished_andesite")
for z in range(18, 22):
    if z != 22:
        d.set(CX, CARS + 1, z, BARS)
d.set(CX + 1, CARS + 1, 18, BARS)
d.set(CX + 2, CARS + 1, 18, BARS)
d.clear(CX + 2, CARS, 18, CX + 2, CARS, 18)
d.set(CX + 2, CARS, 18, "gray_concrete")
d.door(CX + 3, CARS + 1, 22, "west", "spruce")
d.door(CX - 3, CARS + 1, 19, "east", "spruce", open=True)
for z in (18, 20, 21):                                              # Oilskins and helmets on the way down
    d.set(CX - 2, CARS + 2, z, "tripwire_hook[facing=east]")
d.set(CX - 2, CARS + 1, 20, "spruce_stairs[facing=west,half=bottom]")
d.set(CX - 2, CARS + 1, 21, "spruce_stairs[facing=west,half=bottom]")
d.set(CX - 1, SALOON - 1, 20, LAMP)
# A door to a landing beside the engine, and the ladder up inside the funnel
d.clear(CX - 1, CARS + 1, 17, CX - 1, CARS + 2, 17)
d.box(CX - 2, CARS, 16, CX + 2, CARS, 16, "polished_andesite")
d.box(CX - 2, CARS, 11, CX - 2, CARS, 16, "waxed_oxidized_copper_trapdoor[facing=west,half=top,open=false]")
d.box(CX + 2, CARS, 9, CX + 2, CARS, 15, "waxed_oxidized_copper_trapdoor[facing=east,half=top,open=false]")

# ------------------------------------------------------------------------------------------------ Car deck

STAIR = 27                                                          # The stairs to the hall
d.walls(CX - 2, CARS + 1, STAIR, CX + 2, SALOON - 1, 34, casing)
d.clear(CX - 1, CARS + 1, STAIR + 1, CX + 1, SALOON - 1, 33)
d.clear(CX - 1, CARS + 1, 34, CX + 1, CARS + 2, 34)
d.flight(CX - 1, CARS + 1, 32, "north", 5, 3, "polished_andesite", "polished_andesite")
d.box(CX - 1, CARS + 1, 28, CX + 1, CARS + 3, 29, "polished_andesite")
d.set(CX - 2, CARS + 4, 34, LAMP)
d.set(CX + 2, CARS + 4, 34, LAMP)
for z in range(6, 43):                                              # Lanes, painted long ago
    for x in (CX - 6, CX + 6):
        if z % 4 < 2 and d.get(x, CARS, z) in ("gray_concrete", "cyan_terracotta"):
            d.set(x, CARS, z, "white_terracotta")
for z in range(4, 44, 4):
    for side in (-1, 1):
        x = hull.side(6, z, side)
        for y in range(CARS + 1, SALOON):                           # Ribs
            if z < 40:
                d.set(x - side, y, z, slab("polished_andesite") if y == CARS + 1 else None)
        d.set(x - side, SALOON - 1, z, "polished_andesite")
        d.set(CX + side * 5, SALOON - 1, z, LAMP if z % 8 == 0 else None)
for (x, z, colour, south, load, kind) in (
        (CX - 5, 37, "red_concrete", True, None, "car"), (CX + 4, 36, "white_concrete", True, "barrel[facing=up]", "car"),
        (CX - 5, 31, "light_blue_terracotta", True, None, "car"), (CX + 4, 30, "yellow_terracotta", True, None, "van"), (CX + 7, 31, "green_concrete", True, None, "car"),
        (CX - 8, 30, "white_terracotta", True, "hay_block", "car"), (CX - 5, 22, "black_concrete", True, None, "car"),
        (CX + 7, 24, "orange_terracotta", True, "barrel[facing=west]", "car"), (CX + 4, 16, "light_gray_concrete", False, None, "car"), (CX - 8, 15, "brown_terracotta", True, None, "van")):
    car(d, x, CARS + 1, z, colour, south, load, kind)
d.box(CX - 8, CARS + 1, 22, CX - 7, CARS + 1, 25, "red_wool")       # One under a sheet, one that left its oil and a small shoe behind
d.box(CX - 8, CARS + 2, 23, CX - 7, CARS + 2, 24, "red_wool")
d.set(CX + 7, CARS + 1, 19, "black_carpet")
d.set(CX + 8, CARS + 1, 20, "black_carpet")
# A lorry right at the back
d.box(CX - 1, CARS + 2, 2, CX + 1, CARS + 3, 5, lambda x, y, z: "hay_block" if y == CARS + 3 and z != 5 else "spruce_planks")
d.box(CX - 1, CARS + 1, 2, CX + 1, CARS + 1, 6, "polished_blackstone")
d.box(CX - 1, CARS + 2, 6, CX + 1, CARS + 2, 6, "blue_concrete")
d.box(CX - 1, CARS + 3, 6, CX + 1, CARS + 3, 6, "black_stained_glass")
d.loot(CX + 5, CARS + 1, 4, "warehouse", "south")
d.box(CX + 6, CARS + 1, 3, CX + 7, CARS + 1, 4, "barrel[facing=up]")
for x in (CX - 6, CX - 5):
    d.set(x, CARS + 1, 3, "orange_wool")                            # Chocks and belts
d.set(CX - 4, CARS + 1, 3, "cauldron")
for z in range(10, 40, 6):                                          # Portholes, one row
    for side in (-1, 1):
        x = hull.side(6, z + 1, side)
        d.breach(x, 6, z + 1, x, 6, z + 1)
        d.set(x, 6, z + 1, "gray_stained_glass")
        d.plates.add((x, 6, z + 1))

# The first piece has been cut out of her, on the east side, and a stair of scrap leads in
for z in range(8, 15):
    for y in range(3, 9):
        ragged = (z in (8, 14)) and y in (3, 8) or y == 3 and z in (9, 13) or y < CARS
        for x in range(CX + 7, CX + 11):
            if ragged or (x, y, z) not in hull.skin and not (y > CARS and d.get(x, y, z) is not None and "stairs" in d.get(x, y, z)):
                continue
            d.breach(x, y, z, x, y, z)
for i, (x, y) in enumerate(((CX + 10, 3), (CX + 11, 3), (CX + 12, 2), (CX + 13, 2), (CX + 14, 1), (CX + 15, 1))):
    for z in range(10, 13):
        d.set(x, y, z, "spruce_planks" if i % 2 == 0 else "spruce_slab[type=bottom]")
        if y > 1 and z != 11:
            d.set(x, 1, z, "spruce_fence")
            if y > 2:
                d.set(x, 2, z, "spruce_fence")
d.set(CX + 10, CARS, 10, "waxed_exposed_cut_copper")
d.set(CX + 10, CARS, 11, "waxed_exposed_cut_copper")
d.set(CX + 10, CARS, 12, "waxed_exposed_cut_copper")
d.box(CX + 12, 1, 4, CX + 15, 1, 8, lambda x, y, z: paint(x, 5, z))  # What they cut out lies beside her
d.box(CX + 13, 2, 5, CX + 15, 2, 8, lambda x, y, z: paint(x, 4, z) if z > 5 else slab("polished_blackstone"))
d.set(CX + 12, 1, 14, "waxed_weathered_copper")               # Gas bottles and a stool
d.set(CX + 12, 2, 14, "lightning_rod[facing=up]")
d.set(CX + 13, 1, 14, "red_concrete")
d.set(CX + 13, 2, 14, "lightning_rod[facing=up]")
d.set(CX + 14, 1, 15, "spruce_stairs[facing=south,half=bottom]")

# A hatch in the bow, down to what nobody ever came back for
d.clear(CX, 2, 26, CX, 3, 26)
d.set(CX + 2, CARS, 40, "iron_trapdoor[facing=east,half=top,open=true]")
ladder(d, CX + 2, 2, CARS, 40, "north")
d.box(CX + 2, 2, 41, CX + 2, 3, 41, "polished_andesite")
for z in range(28, 38, 2):
    for side in (-1, 1):
        w = 7 if z < 34 else 6 if z < 37 else 4
        for a in range(w - 1, w + 1):
            d.set(CX + side * a, 2, z, ("bookshelf", "brown_wool", "barrel[facing=up]", "chest[facing=north]", "red_wool")[(z + a + side) % 5] if (z + a) % 3 else "chiseled_bookshelf[facing=north]")
            if (z + a) % 2:
                d.set(CX + side * a, 3, z, ("spruce_trapdoor[facing=north,half=bottom,open=false]", "brown_carpet", "blue_carpet", "potted_dead_bush")[(z * 3 + a + side) % 4])
d.set(CX - 2, 2, 38, "white_wool")                                  # A teddy bear, sitting
d.set(CX - 2, 3, 38, "brown_carpet")
d.loot(CX - 4, 2, 37, "home", "north")
d.set(CX, CARS, 32, LAMP)

# ------------------------------------------------------------------------------------------------ Deck 9: the house and its promenades

promenade = [(x, z) for x, y, z in hull.cells if y == SALOON and z <= MOUTH]
WEST, EAST = -1, 1
FRONT = 42


def inner(z):
    """Half the width of the house, rounded in front."""
    return {FRONT: 4, FRONT - 1: 5}.get(z, 6)


def both(x, y, z, block, mirrored=None):
    d.set(CX - x, y, z, block)
    d.set(CX + x, y, z, mirrored or block)


for z in range(8, FRONT + 1):
    for y in range(SALOON + 1, BOATS):
        both(inner(z), y, z, house)
        if z > FRONT - 2:
            both(inner(z) + 1, y, z, house) if z == FRONT - 1 else both(inner(z), y, z, house)
        if z in (8, FRONT):
            d.box(CX - inner(z), y, z, CX + inner(z), y, z, house)
for z in range(9, FRONT):                                           # Tiles, a dance floor, carpets
    for x in range(CX - 5, CX + 6):
        if abs(x - CX) < inner(z):
            d.set(x, SALOON, z, "white_terracotta" if z < 17 and (x + z) % 2 else "light_blue_terracotta" if z < 17 else ("birch_planks" if ((x - CX + 9) // 3 + z // 2) % 2 else "dark_oak_planks") if z < 26 else
                  PALE)
for z in (19, 20, 21, 23, 24, 25, 28, 29, 32, 34, 35, 36, 38, 39, 40):  # Big windows, in frames
    both(6, SALOON + 2, z, PANE)
    both(6, SALOON + 3, z, PANE)
for x in (-3, -2, 2, 3):
    d.box(CX + x, SALOON + 2, FRONT, CX + x, SALOON + 3, FRONT, PANE)
for z in (10, 14):
    both(6, SALOON + 3, z, PANE)
d.box(CX - 5, SALOON + 1, 17, CX + 5, BOATS - 1, 17, house)         # Walls between the rooms
d.box(CX - 5, SALOON + 1, 26, CX + 5, BOATS - 1, 26, "stripped_dark_oak_wood[axis=y]")
d.box(CX - 5, SALOON + 1, 33, CX + 5, BOATS - 1, 33, "birch_planks")

# Deck 14 above them
upper = {(x, z) for x, z in promenade if z <= FRONT}
for x, z in upper:
    border = any((x + a, z + b) not in upper for a, b in SIDES.values())
    d.set(x, BOATS, z, rust.on(CREAM, x, BOATS, z, 0.3) if border else "spruce_planks")
for z in range(3, 43, 5):                                           # Pillars under it
    for side in (WEST, EAST):
        x = hull.side(SALOON, z, side)
        d.box(x, SALOON + 1, z, x, BOATS - 1, z, "quartz_pillar[axis=y]")
        d.set(x - side, BOATS - 1, z, stairs("smooth_quartz", "west" if side < 0 else "east", top=True))
for z in range(10, 42, 5):
    both(7, BOATS - 1, z, LAMP)
rail(d, promenade, SALOON)
for z in (20, 24, 29, 35):                                          # Benches, looking out
    for c in (z, z + 1):
        both(7, SALOON + 1, c, stairs("birch", "east"), stairs("birch", "west"))
for z in (18, 33):                                                  # Lifebelts
    both(7, SALOON + 2, z, "target")
for z, a in ((16, 7), (15, 7)):
    both(a, SALOON + 1, z, "barrel[facing=up]")

# The saloon: rows of seats, tables by the front windows, lifejackets under the ceiling
for z in (35, 37, 39):
    for a in (2, 3, 4, 5):
        both(a, SALOON + 1, z, stairs("mangrove" if z != 37 else "crimson", "north"))
for a in (2, 3):
    both(a, SALOON + 1, 41, "birch_trapdoor[facing=north,half=top,open=false]")
d.set(CX - 2, SALOON + 2, 41, "flower_pot")
d.set(CX + 3, SALOON + 2, 41, chip("birch"))
d.set(CX + 2, SALOON + 2, 41, "white_carpet")                       # A book, a cup and somebody's hat
for z in (35, 38):
    for a in (4, 5):
        both(a, BOATS - 1, z, "orange_wool" if a == 5 else "birch_slab[type=top]")
for z in (36, 40):
    d.set(CX, BOATS - 1, z, LAMP)
d.clear(CX - 1, SALOON + 1, 33, CX + 1, SALOON + 3, 33)
d.door(CX, SALOON + 1, FRONT, "north", "birch", open=True)
d.set(CX, SALOON + 3, FRONT, LAMP)
d.set(CX - 5, SALOON + 1, 34, "barrel[facing=south]")
d.set(CX + 5, SALOON + 1, 34, "decorated_pot[facing=north]")
d.box(CX - 2, SALOON + 1, 43, CX + 2, SALOON + 1, 43, "air")

# The hall: two stairs, and the kiosk
d.clear(CX - 1, SALOON, 28, CX + 1, SALOON, 32)
for z in range(28, 33):
    both(2, SALOON + 1, z, "birch_fence")
d.box(CX - 1, SALOON + 1, 32, CX + 1, SALOON + 1, 32, "birch_fence")
d.flight(CX + 4, SALOON + 1, 28, "south", 5, 1, "birch", "birch_planks")
d.box(CX + 5, SALOON + 1, 28, CX + 5, SALOON + 1, 30, "birch_planks")
d.set(CX + 3, SALOON + 1, 31, "birch_fence")
for z in range(29, 32):                                             # Postcards, sweets, a till
    d.set(CX - 4, SALOON + 1, z, "birch_planks" if z != 30 else "birch_trapdoor[facing=east,half=top,open=false]")
d.set(CX - 4, SALOON + 2, 29, "flower_pot")
d.set(CX - 4, SALOON + 2, 31, "note_block")
d.set(CX - 5, SALOON + 1, 32, "chiseled_bookshelf[facing=north]")
d.set(CX - 5, SALOON + 2, 32, "bookshelf")
d.set(CX - 5, SALOON + 3, 32, "red_wool")
d.loot(CX - 5, SALOON + 1, 28, "shop", "east")
d.set(CX - 5, SALOON + 2, 28, "birch_trapdoor[facing=east,half=bottom,open=false]")
d.set(CX - 3, SALOON + 3, 27, LAMP)
d.set(CX + 3, SALOON + 3, 27, LAMP)
d.door(CX - 6, SALOON + 1, 27, "east", "birch")
d.door(CX + 6, SALOON + 1, 27, "west", "birch", open=True)
both(2, BOATS - 1, 30, LAMP)
# A plan of the ship on the wall
d.box(CX - 1, SALOON + 2, 26, CX + 1, SALOON + 3, 26, "stripped_dark_oak_wood[axis=y]")

for x in range(CX - 5, CX + 6):                                     # Carpets, red in the hall and blue in the saloon
    for z in range(27, FRONT):
        if d.get(x, SALOON, z) == PALE and d.get(x, SALOON + 1, z) is None:
            d.set(x, SALOON + 1, z, "red_carpet" if z < 33 else "light_blue_carpet" if abs(x - CX) < 2 else "blue_carpet")

# ------------------------------------------------------------------------------------------------ The ballroom, two decks high

for z in (26,):
    for a in (3, 4):
        both(a, SALOON + 1, z, "air")
        both(a, SALOON + 2, z, "air")
        d.clear(CX - a, SALOON + 1, z, CX - a, SALOON + 2, z)
        d.clear(CX + a, SALOON + 1, z, CX + a, SALOON + 2, z)
d.clear(CX - 4, BOATS, 18, CX + 4, BOATS, 25)
for z in range(17, 27):                                             # The upper half, with windows all around
    for a in (5,):
        both(a, BOATS, z, "stripped_dark_oak_wood[axis=z]")
        for y in range(BOATS + 1, ROOF):
            both(a, y, z, PANE if y > BOATS + 1 and z not in (17, 20, 23, 26) else house)
for z in (17, 26):
    for x in range(CX - 4, CX + 5):
        for y in range(BOATS + 1, ROOF):
            d.set(x, y, z, PANE if z == 26 and y > BOATS + 1 and (x - CX) % 3 else house)
for z in range(17, 27):                                             # A roof of glass, rounded
    both(5, ROOF, z, stairs("smooth_quartz", "east"), stairs("smooth_quartz", "west"))
    both(4, ROOF, z, "smooth_quartz")
    for x in range(CX - 3, CX + 4):
        end = z in (17, 26)
        d.set(x, ROOF, z, "smooth_quartz" if end or z in (20, 23) else None)
    for x in range(CX - 3, CX + 4):
        d.set(x, ROOF + 1, z, "smooth_quartz" if z in (17, 20, 23, 26) else "glass")
    both(4, ROOF + 1, z, "smooth_quartz_slab[type=bottom]")
    both(3, ROOF, z, "smooth_quartz")
for x in range(CX - 3, CX + 4):
    for z in (20, 23):
        d.set(x, ROOF, z, "stripped_dark_oak_log[axis=x]")
d.box(CX, ROOF - 3, 22, CX, ROOF, 22, chain())                      # The chandelier
d.set(CX, ROOF + 1, 22, "smooth_quartz")
d.set(CX, ROOF - 4, 22, LAMP)
for a in range(-2, 3):
    for b in range(-2, 3):
        if abs(a) + abs(b) == 2:
            d.set(CX + a, ROOF - 4, 22 + b, LAMP if a == 0 or b == 0 else "waxed_cut_copper_slab[type=bottom]")
        elif abs(a) + abs(b) == 1:
            d.set(CX + a, ROOF - 4, 22 + b, "waxed_cut_copper_slab[type=bottom]")
for z in range(18, 26):                                             # Red curtains between the windows
    if z in (18, 22):
        both(5, SALOON + 3, z, "red_wool")
        both(5, SALOON + 2, z, "red_wool")
for x in range(CX - 5, CX + 6):                                     # Panels all around, and a curtain behind the stage
    if abs(x - CX) != 4:
        d.box(x, SALOON + 1, 17, x, BOATS - 1, 17, "red_wool" if abs(x - CX) < 4 and x % 2 else "red_terracotta" if abs(x - CX) < 4 else "stripped_dark_oak_wood[axis=y]")
for z in range(18, 26):
    both(6, SALOON + 1, z, house)
    for y in range(BOATS - 1, BOATS + 1):
        both(5, y, z, "stripped_dark_oak_wood[axis=z]")
for x in range(CX - 2, CX + 3):                                     # The stage
    d.set(x, SALOON + 1, 18, "dark_oak_slab[type=bottom]")
    d.set(x, SALOON + 1, 19, "dark_oak_slab[type=bottom]")
d.set(CX - 2, SALOON + 1, 18, "polished_blackstone")                # A piano, a drum, a stand for the music
d.set(CX - 1, SALOON + 1, 18, "polished_blackstone")
d.set(CX - 2, SALOON + 2, 18, "blackstone_slab[type=bottom]")
d.set(CX - 1, SALOON + 2, 18, "blackstone_slab[type=bottom]")
d.set(CX - 1, SALOON + 1, 19, "dark_oak_stairs[facing=south,half=bottom]")
d.set(CX + 1, SALOON + 1, 18, "note_block")
d.set(CX + 2, SALOON + 1, 18, "jukebox")
for x, z in ((-5, 18), (-5, 20), (5, 18), (5, 20), (-5, 22), (5, 22)):   # Chairs, all put away...
    d.set(CX + x, SALOON + 1, z, "dark_oak_stairs[facing=%s,half=bottom]" % ("west" if x < 0 else "east"))
    d.set(CX + x, SALOON + 2, z, "dark_oak_trapdoor[facing=%s,half=bottom,open=true]" % ("east" if x < 0 else "west")) if z != 18 and z != 22 else None
d.set(CX + 1, SALOON + 1, 22, "dark_oak_stairs[facing=east,half=bottom]")     # ... but two
d.set(CX - 1, SALOON + 1, 22, "dark_oak_stairs[facing=west,half=bottom]")
d.set(CX + 5, SALOON + 1, 24, "dark_oak_planks")                    # The bar
d.set(CX + 5, SALOON + 1, 25, "barrel[facing=west]")
d.set(CX + 5, SALOON + 2, 24, "brewing_stand")
d.set(CX - 5, SALOON + 1, 25, "decorated_pot[facing=east]")

# ------------------------------------------------------------------------------------------------ Galley and washrooms, either side of the shaft

for z in range(8, 17):
    for y in range(SALOON + 1, BOATS):
        both(2, y, z, casing)
d.clear(CX - 1, SALOON, 10, CX + 1, SALOON, 16)
d.box(CX - 1, SALOON, 9, CX + 1, BOATS - 1, 9, casing)
d.box(CX - 1, SALOON + 1, 8, CX + 1, BOATS - 1, 8, casing)
d.clear(CX - 4, SALOON + 1, 17, CX - 4, SALOON + 2, 17)
d.door(CX + 4, SALOON + 1, 17, "north", "birch")
d.door(CX - 4, SALOON + 1, 8, "south", "birch", open=True)
d.door(CX + 4, SALOON + 1, 8, "south", "birch")
d.door(CX - 4, SALOON + 1, 17, "north", "birch", open=True)
for z, block in ((9, "barrel[facing=east]"), (10, "smooth_quartz"), (11, "water_cauldron[level=2]"), (12, "smooth_quartz"), (13, "furnace[facing=east,lit=false]"), (14, "smoker[facing=east,lit=false]"), (15, "smooth_quartz"), (16, "barrel[facing=east]")):
    d.set(CX - 5, SALOON + 1, z, block)
d.set(CX - 5, SALOON + 2, 10, "heavy_weighted_pressure_plate")
d.set(CX - 5, SALOON + 2, 12, "flower_pot")
d.set(CX - 5, SALOON + 3, 13, "smooth_quartz_slab[type=top]")
d.set(CX - 5, SALOON + 3, 14, "smooth_quartz_slab[type=top]")
d.set(CX - 5, SALOON + 2, 15, "cake[bites=3]")
d.set(CX - 3, SALOON + 1, 12, "smooth_quartz_stairs[facing=west,half=top]")
d.set(CX - 3, SALOON + 1, 13, "smooth_quartz_stairs[facing=west,half=top]")
d.loot(CX - 3, SALOON + 1, 15, "kitchen", "west")
d.set(CX - 4, BOATS - 1, 12, LAMP)
for z in (10, 12, 14):                                              # Three cubicles
    d.set(CX + 5, SALOON + 1, z, "smooth_quartz_stairs[facing=east,half=bottom]")
    d.set(CX + 5, SALOON + 2, z, button("west"))
    d.box(CX + 5, SALOON + 1, z + 1, CX + 5, SALOON + 2, z + 1, "birch_planks")
    d.set(CX + 4, SALOON + 1, z + 1, None)
for z in (10, 12, 14):
    d.set(CX + 3, SALOON + 1, z, "cauldron")
    d.set(CX + 3, SALOON + 2, z, "tripwire_hook[facing=east]")
d.set(CX + 4, BOATS - 1, 12, LAMP)

# ------------------------------------------------------------------------------------------------ The open deck at the stern

d.flight(CX - 5, SALOON + 1, 3, "south", 5, 2, "spruce", "spruce_planks")
for z in range(3, 8):
    d.set(CX - 4, BOATS + 1, z, BARS)
    d.set(CX - 7, BOATS + 1, z, BARS)
d.clear(CX - 6, BOATS, 3, CX - 5, BOATS, 7)
for x in (CX - 7, CX - 6, CX - 5, CX - 4):
    d.set(x, BOATS + 1, 2, BARS)
for x in range(CX - 1, CX + 4, 1):
    d.set(x, SALOON + 1, 3, stairs("birch", "south"))
d.set(CX + 6, SALOON + 1, 3, "polished_blackstone")                 # Bollards, a coil of rope
d.set(CX + 7, SALOON + 1, 3, "polished_blackstone")
d.set(CX + 5, SALOON + 1, 6, "hay_block[axis=y]")
d.set(CX + 1, SALOON + 1, 6, "birch_trapdoor[facing=north,half=top,open=false]")
d.set(CX, SALOON + 1, 7, LAMP)
d.box(CX, SALOON + 1, 1, CX, SALOON + 4, 1, "birch_fence")           # Her flagpole

# ------------------------------------------------------------------------------------------------ Deck 14: the funnel

FUNNEL = 13


def ring(y, rx, rz):
    return {(x, z) for x in range(CX - 4, CX + 5) for z in range(FUNNEL - 6, FUNNEL + 7) if ((x - CX) / rx) ** 2 + ((z - FUNNEL) / rz) ** 2 <= 1}


full = ring(0, 3.1, 4.7)
for y in range(BOATS, 26):
    for x, z in full:
        if any((x + a, z + b) not in full for a, b in SIDES.values()):
            base = "yellow_concrete" if y < 23 else BLACK
            if y in (18, 20):
                base = "cyan_concrete"
            d.set(x, y, z, rust.on(base, x, y, z, 0.26 if y < 23 else 0))
        elif y == BOATS or y == 24:
            d.set(x, y, z, "polished_andesite")
        elif d.get(x, y, z) is not None:
            d.clear(x, y, z, x, y, z)
for z in (11, 13):                                                  # Pipes inside, and whistles on the outside
    for y in range(SALOON, 27):
        d.set(CX - 1, y, z, "polished_basalt[axis=y]")
d.set(CX, CARS + 4, 10, None)
d.clear(CX + 1, CARS + 1, 16, CX + 1, 25, 16)
ladder(d, CX + 1, CARS + 1, 24, 16, "north")
d.box(CX - 4, BOATS, 17, CX + 4, ROOF - 1, 17, "stripped_dark_oak_wood[axis=y]")
d.door(CX, BOATS + 1, 9, "south", "spruce", open=True) if (CX, 9) in full else None
d.clear(CX, BOATS + 1, 8, CX, BOATS + 2, 8)
d.door(CX + 2, BOATS + 1, 13, "west", "spruce")
d.clear(CX + 3, BOATS + 1, 13, CX + 3, BOATS + 2, 13)
d.set(CX, 21, 8, "waxed_cut_copper")
d.set(CX, 22, 8, "lightning_rod[facing=up]")
d.set(CX + 1, 22, 10, LAMP)
d.set(CX + 1, 16, 10, LAMP)

# ------------------------------------------------------------------------------------------------ Deck 14: bridge, captain, mate

def wide(z):
    return {41: 3, 40: 5}.get(z, 5)


for z in range(28, 42):
    for y in range(BOATS + 1, ROOF):
        both(wide(z), y, z, house)
        if z in (28, 41):
            d.box(CX - wide(z), y, z, CX + wide(z), y, z, house)
    for x in range(CX - wide(z), CX + wide(z) + 1):
        d.set(x, ROOF, z, rust.on(CREAM, x, ROOF, z, 0.3))
        if 28 < z < 41 and abs(x - CX) < 5 and not (x == CX + 4 and z < 33):
            d.set(x, BOATS, z, "dark_oak_planks" if z > 35 else "green_terracotta" if x < CX else "terracotta")
for x in range(CX - 5, CX + 6):
    for z in range(40, 42):
        if abs(x - CX) in (4, 5) and z == 40:
            d.box(x, BOATS + 1, z, x, ROOF - 1, z, house)
for x in range(CX - 2, CX + 3):                                     # Windows of the bridge
    d.box(x, BOATS + 2, 41, x, BOATS + 3, 41, PANE)
both(4, BOATS + 2, 40, PANE)
both(4, BOATS + 3, 40, PANE)
for z in (37, 38):
    both(5, BOATS + 2, z, PANE)
    both(5, BOATS + 3, z, PANE)
for x in range(CX - 4, CX + 5):                                     # A peak over them
    d.set(x, ROOF, 42, rust.on(CREAM, x, ROOF, 42, 0.3)) if abs(x - CX) < 4 else None
both(4, ROOF, 41, WHITE)
d.box(CX - 4, BOATS + 1, 35, CX + 4, ROOF - 1, 35, "stripped_dark_oak_wood[axis=y]")
d.door(CX + 2, BOATS + 1, 35, "south", "dark_oak", open=True)
for side in (WEST, EAST):                                           # Wings, out over the sides
    d.door(CX + side * 5, BOATS + 1, 39, "west" if side < 0 else "east", "dark_oak")
    for x in range(6, 11):
        for z in range(37, 41):
            d.set(CX + side * x, BOATS, z, rust.on(CREAM, x, BOATS, z, 0.3))
            if x == 10 or z in (37, 40) and x > 7:
                d.set(CX + side * x, BOATS + 1, z, rust.on(CREAM, CX + side * x, BOATS + 1, z, 0.3))
    d.set(CX + side * 9, BOATS + 1, 39, "lectern[facing=north]")
    d.set(CX + side * 10, BOATS + 2, 40, LAMP)
    for a in (8, 9):
        d.set(CX + side * a, BOATS - 1, 38, stairs("smooth_quartz", "east" if side < 0 else "west", top=True)) if a == 9 else None
# Consoles, wheel, charts, the captain's chair
for x in (-2, -1, 1, 2):
    d.set(CX + x, BOATS + 1, 40, "polished_deepslate" if abs(x) == 1 else "iron_block")
    d.set(CX + x, BOATS + 2, 40, "lever[face=floor,facing=north]" if x in (-2, 1) else chip("stone"))
d.set(CX, BOATS + 1, 40, "dark_oak_fence")
d.set(CX, BOATS + 2, 40, "dark_oak_trapdoor[facing=north,half=bottom,open=true]")
d.set(CX, BOATS + 1, 38, "dark_oak_stairs[facing=north,half=bottom]")
d.set(CX - 3, BOATS + 1, 36, "cartography_table")
d.set(CX - 2, BOATS + 1, 36, "dark_oak_planks")
d.set(CX - 2, BOATS + 2, 36, "white_carpet")
d.set(CX - 4, BOATS + 1, 36, "chiseled_bookshelf[facing=south]")
d.set(CX - 4, BOATS + 2, 36, "potted_cactus")
d.set(CX + 4, BOATS + 1, 36, "barrel[facing=west]")
d.set(CX, ROOF - 1, 37, LAMP)
# Cabins: the captain's in the west, the stairs in the east
d.box(CX, BOATS + 1, 29, CX, ROOF - 1, 34, "dark_oak_planks")
d.door(CX, BOATS + 1, 34, "west", "dark_oak")
d.bed(CX - 4, BOATS + 1, 30, "north", "blue")
d.set(CX - 1, BOATS + 1, 29, "dark_oak_stairs[facing=south,half=top]")
d.set(CX - 1, BOATS + 2, 29, "flower_pot")
d.set(CX - 2, BOATS + 1, 29, "dark_oak_planks")
d.set(CX - 2, BOATS + 2, 29, "red_carpet")
d.set(CX - 2, BOATS + 1, 30, "dark_oak_stairs[facing=south,half=bottom]")
d.loot(CX - 4, BOATS + 1, 34, "office", "east")
d.set(CX - 4, BOATS + 1, 33, "bookshelf")
d.set(CX - 4, BOATS + 1, 32, "chiseled_bookshelf[facing=east]")
d.set(CX - 2, ROOF - 1, 32, LAMP)
d.set(CX - 5, BOATS + 3, 31, PANE)
d.set(CX - 5, BOATS + 3, 33, PANE)
d.set(CX + 5, BOATS + 3, 31, PANE)
d.door(CX + 5, BOATS + 1, 34, "west", "dark_oak", open=True)
d.door(CX + 2, BOATS + 1, 28, "south", "dark_oak")
for z in range(29, 33):
    d.set(CX + 3, BOATS + 1, z, "birch_fence")
d.set(CX + 1, BOATS + 1, 30, "dark_oak_stairs[facing=west,half=bottom]")
d.set(CX + 1, BOATS + 2, 31, "tripwire_hook[facing=east]")
d.set(CX + 1, BOATS + 2, 32, "tripwire_hook[facing=east]")
d.set(CX + 2, ROOF - 1, 32, LAMP)

# The roof of the bridge, with a ladder up to it, a mast and the radar
ladder(d, CX - 2, BOATS + 1, ROOF, 27, "north")
d.box(CX - 2, BOATS + 1, 28, CX - 2, ROOF, 28, house)
roof = {(x, z) for z in range(28, 42) for x in range(CX - wide(z), CX + wide(z) + 1)}
rail(d, roof, ROOF, BARS, gaps={(CX - 2, 28)})
d.box(CX, ROOF + 1, 34, CX, 24, 34, WHITE)
d.box(CX - 3, 22, 34, CX + 3, 22, 34, "iron_bars")
d.set(CX, 22, 34, WHITE)
d.box(CX - 1, 24, 35, CX + 1, 24, 35, "smooth_quartz_slab[type=bottom]")
d.set(CX, 25, 34, LAMP)
both(3, 23, 34, LAMP)
d.set(CX, 20, 35, LAMP)
both(3, ROOF + 1, 40, LAMP)
d.set(CX - 3, ROOF + 1, 31, "polished_deepslate")
d.set(CX - 3, ROOF + 2, 31, "lightning_rod[facing=up]")

# ------------------------------------------------------------------------------------------------ The boats, and the davits of the one that went

for side in (WEST, EAST):
    for z in (10, 19, 28):
        gone = side == WEST and z == 28
        if not gone:
            small_boat(d, CX + side * 9 - 1, BOATS + 2, z, 7, 3, WHITE, "spruce", "orange_concrete", "orange_wool")
            d.set(CX + side * 8, BOATS + 1, z + 2, "spruce_planks")
            d.set(CX + side * 8, BOATS + 1, z + 4, "spruce_planks")
        for c in (z + 1, z + 5):
            inwards = "east" if side < 0 else "west"
            d.box(CX + side * 7, BOATS + 1, c, CX + side * 7, BOATS + 4, c, "diorite_wall")
            d.set(CX + side * 7, BOATS + 5, c, "smooth_quartz_slab[type=bottom]")
            d.set(CX + side * 8, BOATS + 5, c, "smooth_quartz_slab[type=bottom]")
            d.set(CX + side * 9, BOATS + 5, c, "smooth_quartz_slab[type=bottom]")
            d.box(CX + side * 9, BOATS + (4 if not gone else -6), c, CX + side * 9, BOATS + 4, c, chain())
rail(d, upper, BOATS, BARS, gaps={(CX - 9, z) for z in range(29, 34)} | {(x, z) for x in (CX - 9, CX + 9) for z in (38, 39)})

d.save()
