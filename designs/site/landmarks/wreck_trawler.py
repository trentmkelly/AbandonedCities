"""The trawler. She lies broadside to the beach, heeled over towards whoever comes, with her nets spilt on the sand.

She is drawn upright along z, with her bow south, then leaned over and turned so that her bow points east.

  Deck 5      wheelhouse aft of the mast, winch and hatch before it, the gallows with the nets at the stern
  Deck 1      fish hold with crates | bunks, the stove and the table under the wheelhouse
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrecks_kit import *

SIZE = 27
s = Ship("wreck_trawler", "Trawler on the beach", size=SIZE, world="site")   # Upright
CX = 13
DECK, TOP = 6, 10                                                   # The working deck, and the roof of the wheelhouse
rust = Rust("trawler", 4.5, 3.5, 5)
worn = Noise("trawler-deck", 2, 5, 6)


def half(y, z):
    tip = 20.6 + 0.42 * y
    tail = {1: 5, 2: 4, 3: 3}.get(y, 2)
    if z > tip or z < tail:
        return -1
    middle = {1: 2.4, 2: 3.6, 3: 4.3}.get(y, 4.6)
    fore = 1 - (1 - min(1, (tip - z + 0.5) / 10)) ** 2.2
    aft = min(1, (0.45 if y < 4 else 0.78) + (z - tail) / 7)
    return middle * fore * aft


def sheer(z):
    """Her sides rise towards the bow."""
    return DECK + 1 + (1 if z > 16 else 0) + (1 if z > 20 else 0)


def paint(x, y, z):
    if y > sheer(z):
        return None
    if y == 1 and abs(x - CX) < half(1, z) - 1:
        return "polished_andesite"
    if y <= 2:
        return rust.on("mangrove_planks", x, y, z, 0.4)
    if y == sheer(z):
        return rust.on(WHITE, x, y, z, 0.2)
    return rust.on("blue_concrete" if y != 3 else WHITE, x, y, z, 0.34)


hull = Hull(s, CX, half, 1, 9, 2, 25)
hull.draw(paint)
hull.soften(lambda x, y, z: "mangrove" if y <= 2 else "none")
for at in [at for at, block in s.blocks.items() if block.startswith("none")]:
    del s.blocks[at]
hull.deck(DECK, lambda x, y, z: "spruce_planks" if worn.share(x, y, z) < 0.7 else "stripped_spruce_log[axis=z]")
s.closed = True

# ------------------------------------------------------------------------------------------------ Below: hold forward, bunks aft

hull.wall(12, 2, DECK - 1, PALE)
hull.wall(5, 2, DECK - 1, PALE)
for x in range(CX - 2, CX + 3):                                     # The hatch, half covered
    for z in range(13, 18):
        if x in (CX - 2, CX + 2) or z in (13, 17):
            s.set(x, DECK + 1, z, "spruce_slab[type=bottom]")
s.clear(CX - 1, DECK, 14, CX + 1, DECK, 16)
s.set(CX + 1, DECK, 14, "spruce_trapdoor[facing=west,half=top,open=false]")
s.set(CX + 1, DECK, 15, "spruce_trapdoor[facing=west,half=top,open=false]")
s.set(CX + 1, DECK, 16, "spruce_trapdoor[facing=west,half=top,open=false]")
for z in range(13, 20):                                             # Crates of fish, ice, one with something else in it
    for side in (-1, 1):
        w = math.floor(half(3, z)) - 1
        for y in (2, 3, 4):
            a = w if y > 2 else min(w, math.floor(half(2, z)) - 1)
            if y == 4 and z % 3 or a < 2 or side > 0 and z in (15, 16) and y > 2:
                continue
            s.set(CX + side * a, y, z, ("barrel[facing=up]", "light_blue_concrete", "packed_ice", "orange_concrete", "barrel[facing=up]")[(z + y + side) % 5])
s.loot(CX, 2, 18, "warehouse", "north")
s.set(CX, DECK - 1, 18, LAMP)
s.set(CX - 1, 2, 19, "cauldron")
s.clear(CX + 1, 2, 12, CX + 2, 3, 12)
# The bunks
for side in (-1, 1):
    s.set(CX + side * 3, 2, 9, None)
    s.bed(CX + side * 2, 3, 8, "north", "green" if side < 0 else "orange")
    s.set(CX + side * 2, 3, 6, "barrel[facing=up]")
s.set(CX - 2, 3, 10, "smoker[facing=east,lit=false]")
s.box(CX - 2, 4, 10, CX - 2, DECK - 1, 10, "polished_basalt[axis=y]")
s.set(CX + 1, DECK - 1, 8, LAMP)
s.loot(CX + 2, 3, 10, "home", "west")
for z, x, block in ((9, 2, "flower_pot"), (11, 2, "flower_pot"), (11, 3, "cauldron")):   # Whatever was loose has rolled to the low side
    if s.get(CX - x, 3, z) is None:
        s.set(CX - x, 3, z, block)
s.set(CX + 1, DECK - 1, 8, LAMP)
s.loot(CX + 2, 3, 10, "home", "west")
for z, block in ((9, "flower_pot"), (11, "flower_pot"), (10, "brown_carpet")):   # Whatever was loose has rolled to the low side
    if s.get(CX - 3, 2, z) is None and (CX - 3, 2, z) not in hull.skin:
        s.set(CX - 3, 2, z, block)
    else:
        s.set(CX - 2, 2, z, block) if s.get(CX - 2, 2, z) is None else None

# ------------------------------------------------------------------------------------------------ On deck: the wheelhouse

def house(x, y, z):
    return rust.on(WHITE, x, y, z, 0.16)


for z in range(5, 11):
    for y in range(DECK + 1, TOP):
        for x in range(CX - 2, CX + 3):
            if x in (CX - 2, CX + 2) or z in (5, 10):
                if not (x in (CX - 2, CX + 2) and z == 10):
                    s.set(x, y, z, house)
                else:
                    s.set(x, y, z, house)
for x in range(CX - 1, CX + 2):                                     # Windows that look over the bow
    s.set(x, TOP - 1, 10, PANE)
    s.set(x, TOP - 2, 10, PANE)
for z in (7, 9):
    for side in (-1, 1):
        s.set(CX + side * 2, TOP - 1, z, PANE)
        s.set(CX + side * 2, TOP - 2, z, PANE)
s.set(CX - 1, TOP - 1, 5, PANE)
for x in range(CX - 3, CX + 4):
    for z in range(4, 12):
        s.set(x, TOP, z, rust.on("blue_concrete", x, TOP, z, 0.35) if x in (CX - 3, CX + 3) or z in (4, 11) else rust.on(WHITE, x, TOP, z, 0.3))
for z in range(5, 10):
    for x in range(CX - 1, CX + 2):
        if z > 5:
            s.set(x, DECK, z, "green_terracotta")
s.set(CX, DECK + 1, 9, "spruce_fence")                              # Wheel, throttle, chart, stool
s.set(CX, DECK + 2, 9, "spruce_trapdoor[facing=north,half=bottom,open=true]")
s.set(CX + 1, DECK + 1, 9, "polished_blackstone")
s.set(CX + 1, DECK + 2, 9, "lever[face=floor,facing=north]")
s.set(CX - 1, DECK + 1, 9, "cartography_table")
s.set(CX - 1, DECK + 2, 9, "potted_cactus")
s.set(CX, DECK + 1, 7, "spruce_stairs[facing=north,half=bottom]")
s.set(CX, TOP - 1, 8, LAMP)
# Mast, derrick, aerials, funnel
s.box(CX, TOP + 1, 7, CX, TOP + 7, 7, "yellow_concrete")
s.set(CX, TOP + 8, 7, LAMP)
s.box(CX - 2, TOP + 5, 7, CX + 2, TOP + 5, 7, "iron_bars")
s.set(CX, TOP + 5, 7, "yellow_concrete")
s.box(CX - 1, TOP + 3, 8, CX + 1, TOP + 3, 8, "smooth_quartz_slab[type=bottom]")
s.box(CX, TOP + 1, 9, CX, TOP + 1, 9, LAMP)
s.box(CX - 2, TOP + 1, 5, CX - 2, TOP + 3, 5, "black_concrete")
s.set(CX + 2, TOP + 1, 5, "orange_wool")
s.set(CX + 2, TOP + 1, 6, "orange_wool")
for i in range(10):                                                 # The boom, over the hatch
    s.set(CX, TOP + 2 + round(i * 0.5), 8 + i, "yellow_concrete" if i % 4 else BLACK) 
s.box(CX, DECK + 4, 17, CX, TOP + 5, 17, chain())
s.set(CX, DECK + 3, 17, "barrel[facing=up]")
s.set(CX, DECK + 2, 17, "iron_bars")
# The winch before the wheelhouse
s.box(CX - 1, DECK + 1, 12, CX + 1, DECK + 1, 12, "stripped_oak_log[axis=x]")
s.set(CX - 2, DECK + 1, 12, "green_concrete")
s.set(CX + 2, DECK + 1, 12, "green_concrete")
s.set(CX + 2, DECK + 2, 12, "lever[face=floor,facing=north]")
# Bow: anchor winch, rails, a bell
s.set(CX, DECK + 1, 21, "polished_blackstone")
s.set(CX, DECK + 1, 22, chain("z"))
s.set(CX - 1, DECK + 1, 20, "hay_block[axis=y]")
s.set(CX + 1, DECK + 1, 20, "barrel[facing=up]")
for side in (-1, 1):                                                # Floats and boxes along her sides
    for z, block in ((18, "orange_wool"), (19, "barrel[facing=up]" if side > 0 else "orange_wool"), (4, "light_blue_concrete")):
        w = math.floor(half(DECK, z)) - 1
        if s.get(CX + side * w, DECK + 1, z) is None:
            s.set(CX + side * w, DECK + 1, z, block)
# The gallows over the stern, and a net on its drum
for side in (-1, 1):
    s.box(CX + side * 3, DECK + 1, 3, CX + side * 3, TOP + 2, 3, "yellow_concrete")
s.box(CX - 3, TOP + 3, 3, CX + 3, TOP + 3, 3, "yellow_concrete")
s.box(CX - 2, DECK + 2, 3, CX + 2, DECK + 2, 3, "green_wool")
s.set(CX, TOP + 2, 3, LAMP)
for x in (CX - 1, CX + 1):
    s.box(x, TOP, 3, x, TOP + 2, 3, chain())

# ------------------------------------------------------------------------------------------------ Lean her over, turn her

s.connect()                                                         # Panes and bars join up before they slide apart
LEAN = 0.24
d = Design("wreck_trawler", "Trawler on the beach", size=SIZE, world="site")
CZ = 11                                                             # Her keel lies north of the middle, for the nets to fit before her


def leaned(x, y, z):
    """From upright to where it ends up: down on the low side, and over to it with height."""
    a = CX - x                                                      # West of her becomes south of the plot: that is the low side
    y -= round(a * LEAN)
    return z, y, CZ + a + round((y - 1) * LEAN * 1.1)


for (x, y, z), block in s.blocks.items():
    if block == "air":
        continue
    to = leaned(x, y, z)
    d.set(*to, turned(block, 3))                                    # South, where her bow was, is east now
whole = {leaned(*at) for at in hull.cells}                          # Where that tore her plates apart, they get closed again
for x, y, z in hull.cells:
    X, Y, Z = leaned(x, y, z)
    if y < DECK and any(each not in whole for each in ((X + 1, Y, Z), (X - 1, Y, Z), (X, Y, Z + 1), (X, Y, Z - 1), (X, Y - 1, Z))):
        d.set(X, Y, Z, paint(x, y, z))
inside = [(x, y, z) for x, y, z in hull.cells if (x, y, z) not in hull.skin]
for at in inside:                                                   # Her low side lies in the sand, and is hollow there too
    to = leaned(*at)
    if to[1] <= 0 and d.get(*to) is None:
        d.set(*to, "air")


# The ladders stand straight, and so do the holes for them
for z, Z in ((13, 12), (6, 12)):
    for y in range(7, 1, -1):
        d.blocks.pop((z, y, Z), None) if y > 1 else None
    ladder(d, z, 2, 6, Z, "east")
d.blocks.pop((13, 7, 12), None)
door = leaned(CX - 2, DECK + 1, 6)
for up in (0, 1):
    d.blocks.pop((door[0], door[1] + up, door[2]), None)
d.door(*door, "north", "spruce", open=True)

# ------------------------------------------------------------------------------------------------ On the sand before her

low = lambda z: max((c for (x, y, c) in d.blocks if x == z and y == 5), default=16)
# Fish boxes, stacked up to her rail by those who go on board
side = low(10) + 1
for x, high in ((6, 1), (7, 2), (8, 3), (9, 4), (10, 5)):
    for h in range(1, high + 1):
        for c in (side, side + 1):
            if d.get(x, h, c) is None:
                d.set(x, h, c, "barrel[facing=up]" if h == high and x % 2 == 0 else "orange_concrete" if (x + h) % 3 == 0 else "light_blue_concrete" if (x + h) % 3 == 1 else "spruce_planks")
rail_at = [(x, y, c) for (x, y, c) in d.blocks if x in (10, 11) and c >= side - 2 and y >= 6]
for each in rail_at:
    d.blocks.pop(each, None)
# The net, spilt from the stern and the side, with its floats
pile = Noise("trawler-net", 3, 3, 3)
for x in range(11, 26):
    for z in range(low(12), 26):
        away = math.hypot((x - 18) / 6.6, (z - 20) / 4.2) + 0.35 * (pile.share(x, 0, z) - 0.5)
        if away > 1:
            continue
        high = 2 if away < 0.35 else 1 if away < 0.72 else 0
        for h in range(1, high + 1):
            if d.get(x, h, z) is None:
                d.set(x, h, z, "green_wool" if pile.share(x * 2, h, z * 2) < 0.6 else "cyan_wool")
        if d.get(x, high + 1, z) is None and (high == 0 or d.get(x, high, z) in ("green_wool", "cyan_wool")):
            n = pile.share(x * 4, 5, z * 4)
            d.set(x, high + 1, z, "orange_wool" if n > 0.9 else "green_carpet" if n < 0.5 else "cyan_carpet")
for h, z in ((1, 17), (2, 17), (3, 17), (4, 17), (5, 17)):           # It still hangs from her side
    for x in range(14, 20):
        c = max((q for (a, b, q) in d.blocks if a == x and b == h and d.blocks[a, b, q] not in ("green_wool", "cyan_wool", "green_carpet", "cyan_carpet", "orange_wool")), default=15) + 1
        if pile.share(x * 2, h * 2, 3) < 0.35 + 0.1 * (6 - h) and d.get(x, h, c) is None:
            d.set(x, h, c, "green_wool" if (x + h) % 3 else "cyan_wool")
d.set(3, 1, 20, "spruce_stairs[facing=south,half=bottom]")          # Where somebody sat and mended it
d.set(4, 1, 20, "barrel[facing=up]")
d.set(4, 2, 20, chip("spruce"))
d.set(2, 1, 21, "loom[facing=south]")

d.save()
