"""The supply ship: everything that was ever eaten, burnt or bolted down out there came across this deck. Bow to the north.

  Deck 10   wheelhouse with its wings, funnels, the mast on its roof
  Deck 6    captain, crew of four, showers | foredeck with windlass and anchors | rescue boat
  Deck 2    galley, mess with a game of cards, oilskins | the long cargo deck, its winch and the open stern
  Deck -4   engine room, then the mud tanks, then the steering gear with a hatch up to the cargo deck: all dry, all below the sea
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from supply_kit import *
from kit import Design

class Ship(Design):
    """Once `closed`, whatever is put inside her leaves the plates of her hull alone."""
    plates, closed = set(), False

    def set(self, x, y, z, block):
        if not (self.closed and (int(x), int(y), int(z)) in self.plates):
            super().set(x, y, z, block)

    def clear(self, x1, y1, z1, x2, y2, z2):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                for x in range(x1, x2 + 1):
                    if not (self.closed and (x, y, z) in self.plates):
                        self.blocks.pop((x, y, z), None)


d = Ship("supply_ship", "Supply ship", size=47, world="site", sea=True)

CX = 23
KEEL, HOLD, MAIN, FORE, BRIDGE, TOP = -5, -4, 2, 6, 10, 14
BREAK = 21                                                          # Where the raised forecastle ends and the cargo deck begins
ENDS = {-5: 35, -4: 38, -3: 41, -2: 43}


def half_beam(y, z):
    """Half the width of the hull at this height, or -1 before the stem and behind the stern."""
    stem = 5.6 - 0.66 * y if y >= 0 else 5.6 - 0.25 * y
    if z < stem - 0.5 or z > ENDS.get(y, 44):
        return -1
    length = 16 - 0.35 * max(0, y)
    t = min(1, max(0, (z - stem + 0.6) / length))
    fore = 1 - (1 - t) ** (1.9 + 0.1 * max(0, y))
    aft = {42: 0.97, 43: 0.93, 44: 0.84}.get(z, 1)
    if y < -1:
        aft *= 1 - 0.35 * max(0, (z - ENDS.get(y, 44) + 7) / 7) ** 2
    bilge = {-5: 0.66, -4: 0.88, -3: 0.97}.get(y, 1)
    return 6.5 * bilge * fore * aft


def hull(x, y, z):
    w = half_beam(y, z) if y >= KEEL else -1
    return w >= 0 and abs(x - CX) <= max(w, 0.4)


def sheer(z):
    """The top of her side."""
    return 8 if z <= 5 else 7 if z <= 7 else 9 if z <= 20 else {21: 7, 22: 6, 23: 5}.get(z, 4)


def floors(z):
    """The decks inside her at this place."""
    return (MAIN, FORE) if z <= BREAK else (MAIN,)


def paint(x, y, z):
    if y <= -1:
        return GREY
    if y == 0:
        return BLACK
    return WHITE if z > 7 and (y > FORE or y == sheer(z)) else RED


for z in range(0, 46):
    for y in range(KEEL, 10):
        for x in range(CX - 8, CX + 9):
            if not hull(x, y, z) or y > sheer(z):
                continue
            skin = any(not hull(x + a, y, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) or y <= 1 and not hull(x, y - 1, z)
            if skin:
                d.set(x, y, z, paint(x, y, z))
                d.plates.add((x, y, z))
            elif y == HOLD:
                d.set(x, y, z, "smooth_stone")
            elif y in floors(z):
                d.set(x, y, z, "spruce_planks" if z > BREAK else WHITE)
            elif y <= 0:
                d.set(x, y, z, "air")
# A bulb below the water
for x, y, z in ((CX, -3, 5), (CX, -3, 4), (CX, -4, 5), (CX, -4, 4), (CX - 1, -4, 5), (CX + 1, -4, 5), (CX, -4, 6), (CX, -3, 6), (CX - 1, -3, 6), (CX + 1, -3, 6), (CX - 1, -4, 6), (CX + 1, -4, 6), (CX, -4, 3)):
    d.set(x, y, z, GREY)
# Bulkheads: the collision bulkhead, then one after every room
for z, y1, y2 in ((12, HOLD, 1), (BREAK, 3, 5), (27, HOLD, 1), (36, HOLD, 1), (20, 7, 9), (8, 7, 9)):
    for x in range(CX - 7, CX + 8):
        for y in range(y1, y2 + 1):
            if hull(x, y, z) and d.get(x, y, z) in (None, "air", "smooth_stone"):
                d.set(x, y, z, WHITE if z != 12 else GREY)
for y in range(-3, 2):                                              # What lies before the first one is full of ballast water
    for z in range(4, 12):
        for x in range(CX - 6, CX + 7):
            if d.get(x, y, z) in ("air", None) and hull(x, y, z):
                d.set(x, y, z, "stone")
# The sign on both bows
for side in (-1, 1):
    def side_plate(z, y, block, side=side):
        x = CX
        while hull(x + side, y, z):
            x += side
        d.set(x, y, z, block)
    ring(side_plate, 15, 1, WHITE)
    for z in (9, 11, 13):                                           # Portholes of the mess and the galley
        side_plate(z, 4, "glass")
    for z in (11, 12, 15, 17, 18):
        side_plate(z, 8, "glass")
    for z in range(24, 44, 3):                                      # Ribs and fenders along the cargo deck
        side_plate(z, 3, BLACK)

# ------------------------------------------------------------------------------------------------ Stairs inside

d.closed = True
# Down to the engines, up to the cabins, up to the wheelhouse
d.flight(24, -3, 13, "south", 6, 1, STEEL, STEEL)
for y in range(-2, 1):                                              # Below the sea, empty space has to be drawn
    for z in range(13, 19):
        if d.get(24, y, z) is None:
            d.set(24, y, z, "air")
d.box(24, FORE, 13, 24, FORE, 18, WHITE)
d.flight(26, MAIN + 1, 17, "north", 4, 1, "spruce", "spruce_planks")
d.box(25, MAIN + 1, 14, 25, MAIN + 3, 17, WHITE)

# ------------------------------------------------------------------------------------------------ Deck 2: galley, mess, lobby

for x in range(CX - 6, CX + 7):
    for z in range(5, 21):
        if d.get(x, MAIN, z) == WHITE and hull(x, MAIN, z):
            d.set(x, MAIN, z, "light_blue_terracotta" if z < 10 and (x + z) % 2 else "white_terracotta" if z < 10 else "spruce_planks" if x < 24 and z < 17 else "gray_terracotta")
d.box(18, 3, 10, 28, 5, 10, lambda x, y, z: "birch_planks" if d.get(x, y, z) is None and hull(x, y, z) else None)     # Galley, with a hatch to the mess
d.clear(23, 3, 10, 23, 4, 10)
d.clear(20, 4, 10, 21, 4, 10)
d.box(20, 3, 10, 21, 3, 10, "smooth_quartz")
for x, block in ((21, "furnace[facing=south,lit=false]"), (22, "smoker[facing=south,lit=false]"), (23, "water_cauldron[level=2]"), (24, "smooth_quartz"), (25, "barrel[facing=up]")):
    d.set(x, 3, 7, block)
d.set(24, 4, 7, "potted_red_mushroom")
d.set(21, 4, 7, "heavy_weighted_pressure_plate")
d.box(21, 5, 7, 22, 5, 7, f"{PIPE}[axis=x]")
d.set(26, 3, 9, "barrel[facing=north]")
d.set(26, 4, 9, "barrel[facing=north]")
d.loot(25, 3, 9, "kitchen", "north")
d.set(23, 5, 8, LAMP)
# ... the mess: four people at cards. One got up in a hurry and his chair fell over
d.box(20, 3, 13, 21, 3, 14, slab("dark_oak", top=True))
for x, z, block in ((20, 13, "light_weighted_pressure_plate"), (21, 13, chip("birch")), (20, 14, chip("crimson")), (21, 14, "heavy_weighted_pressure_plate")):
    d.set(x, 4, z, block)
chair(d, 20, 3, 12, "south", "mangrove")
chair(d, 19, 3, 14, "east", "mangrove")
chair(d, 21, 3, 15, "north", "mangrove")
d.set(22, 3, 12, "mangrove_stairs[facing=west,half=top]")
d.box(19, 3, 12, 19, 3, 13, stairs("mangrove", "west"))
d.set(19, 3, 11, "bookshelf")
d.set(19, 4, 11, "jukebox")
d.set(18, 3, 15, "barrel[facing=east]")
d.set(18, 4, 15, "potted_poppy")
d.set(21, 5, 13, LAMP)
d.set(19, 5, 16, None)
d.box(18, 3, 16, 22, 5, 16, lambda x, y, z: "birch_planks" if hull(x, y, z) and x > 17 else None)
d.set(20, 4, 15, None)
d.set(21, 4, 16, SIGN)
d.clear(23, 3, 11, 23, 5, 20)
# ... behind it, oilskins and boots
for z in (17, 18, 19, 20):
    d.set(18, 3, z, "barrel[facing=east]" if z % 2 else STEEL)
    d.set(18, 4, z, "orange_wool" if z % 2 == 0 else "red_wool")
    d.set(19, 5, z, None)
d.box(18, 5, 17, 18, 5, 20, slab("spruce", top=True))
d.box(20, 3, 20, 22, 3, 20, stairs("spruce", "south"))
d.door(23, 3, 17, "north", "birch", open=True)
d.box(22, 3, 17, 22, 5, 17, "birch_planks")
d.set(23, 5, 17, "birch_planks")
d.box(19, 3, 17, 21, 5, 17, None)
d.set(21, 5, 19, LAMP)
d.set(27, 5, 19, LAMP)
d.door(26, 3, BREAK, "north", "iron", open=True)
# ... stores and washing beside the stairs
d.box(27, 3, 17, 28, 5, 17, lambda x, y, z: "birch_planks" if d.get(x, y, z) is None else None)
d.door(27, 3, 17, "north", "birch")
for z, block in ((15, "cauldron"), (16, "smooth_quartz")):
    d.set(28, 3, z, block)
d.set(27, 4, 11, "barrel[facing=up]")
d.set(28, 4, 16, "white_carpet")
d.set(27, 3, 11, "barrel[facing=up]")
d.box(24, 3, 11, 26, 5, 12, None)
d.box(24, 3, 12, 24, 3, 12, "composter[level=2]")
d.set(25, 5, 12, LAMP)

# ------------------------------------------------------------------------------------------------ Deck 6: cabins

for x in range(CX - 6, CX + 7):
    for z in range(9, 20):
        if d.get(x, FORE, z) == WHITE:
            d.set(x, FORE, z, "spruce_planks" if x < 23 else "gray_terracotta")
d.flight(24, FORE + 1, 15, "south", 4, 1, "spruce", "spruce_planks")
STAIR_B = [(24, z) for z in (15, 16, 17, 18)]
d.box(22, 7, 9, 22, 9, 19, "birch_planks")
d.box(18, 7, 13, 21, 9, 13, "birch_planks")
d.box(24, 7, 12, 28, 9, 12, "birch_planks")
d.box(25, 7, 15, 25, 9, 19, "birch_planks")
d.box(25, 7, 14, 25, 9, 14, BARS)
d.box(27, 7, 14, 27, 9, 19, "birch_planks")
d.box(26, 7, 18, 26, 9, 19, "birch_planks")
d.door(22, 7, 11, "west", "birch")
d.door(22, 7, 15, "west", "birch", open=True)
d.clear(23, 7, 9, 23, 9, 19)
d.box(24, 7, 9, 24, 9, 11, "birch_planks")
d.door(24, 7, 11, "east", "birch")
d.door(CX, 7, 8, "south", "spruce", open=True)
d.door(CX, 7, 20, "north", "spruce", open=True)
# ... two beds to the north-west, four to the south-west
d.bed(18, 7, 11, "north", "white")
d.set(18, 7, 12, "spruce_planks")
d.set(18, 8, 12, "potted_cactus")
d.set(21, 7, 12, "barrel[facing=north]")
d.set(20, 7, 12, stairs("spruce", "south", top=True))
d.set(20, 8, 12, "lectern[facing=north]")
d.set(20, 7, 9, "bookshelf")
d.set(20, 8, 9, "candle[candles=1,lit=false]")
d.set(20, 9, 11, LAMP)
bunk(d, 18, 7, 15, "north", ("light_blue", "white"))
bunk(d, 18, 7, 19, "north", ("white", "red"))
d.box(18, 7, 16, 18, 9, 17, None)
d.set(18, 7, 16, "barrel[facing=east]")
d.set(18, 7, 17, "barrel[facing=east]")
d.set(18, 8, 17, "spruce_slab[type=bottom]")
d.set(21, 7, 19, RED)
d.set(21, 8, 19, RED)
d.set(20, 7, 19, PALE)
d.set(20, 8, 19, PALE)
d.set(20, 8, 18, flap("iron", "north"))
d.set(21, 8, 18, flap("iron", "north"))
d.loot(21, 7, 14, "home", "south")
d.set(20, 9, 16, LAMP)
# ... the captain, looking forward
d.bed(28, 7, 11, "north", "red")
d.set(25, 7, 9, stairs("dark_oak", "north", top=True))
d.set(26, 7, 9, stairs("dark_oak", "north", top=True))
d.set(25, 8, 9, "light_weighted_pressure_plate")
d.set(26, 8, 9, "potted_fern")
d.set(25, 7, 10, stairs("dark_oak", "south"))
d.loot(26, 7, 11, "office", "north")
d.set(26, 9, 10, LAMP)
d.set(CX + 2, 8, 8, "glass")
d.set(CX - 2, 8, 8, "glass")
# ... showers in the east
d.clear(27, 7, 13, 28, 9, 13)
d.set(27, 7, 14, None)
for z in range(14, 20):
    d.clear(27, 7, z, 28, 9, z)
    d.set(27, FORE, z, "prismarine_bricks")
    d.set(28, FORE, z, "prismarine_bricks")
d.box(26, 7, 14, 26, 9, 14, None)
d.box(27, 7, 14, 28, 9, 14, "birch_planks")
d.door(27, 7, 14, "south", "birch")
d.set(28, 7, 15, "smooth_quartz")
d.set(28, 7, 16, "cauldron")
d.set(28, 7, 17, stairs("smooth_quartz", "east"))
d.set(28, 7, 19, "water_cauldron[level=1]")
d.set(28, 9, 19, "tripwire_hook[facing=west]")
d.set(27, 9, 17, LAMP)
d.set(23, 9, 14, LAMP)
d.set(23, 9, 18, LAMP)

# ------------------------------------------------------------------------------------------------ Deck 10: the wheelhouse

deck = {(x, z) for x in range(CX - 8, CX + 9) for z in range(8, 22) if hull(x, 7, min(z, 20))} | rect(15, 11, 31, 14)
deck -= {(x, 21) for x in range(CX - 8, CX + 9)}
for x, z in deck:
    d.set(x, BRIDGE, z, RED if (x, z) in edge(deck) else "light_gray_concrete")
for z in (15, 16, 17, 18):
    d.clear(24, BRIDGE, z, 24, BRIDGE, z)
d.set(24, BRIDGE, 18, stairs("spruce", "south"))
WX1, WX2, WZ1, WZ2 = 19, 27, 10, 19
for y in range(BRIDGE + 1, TOP):
    for x in range(WX1, WX2 + 1):
        for z in range(WZ1, WZ2 + 1):
            if x in (WX1, WX2) or z in (WZ1, WZ2):
                corner = x in (WX1, WX2) and z in (WZ1, WZ2)
                post = corner or (z == WZ2 and x in (21, 25)) or x in (WX1, WX2) and z in (13, 16)
                d.set(x, y, z, WHITE if y == BRIDGE + 1 or post else "glass_pane")
roof = rect(WX1 - 1, WZ1 - 1, WX2 + 1, WZ2 + 1)
for x, z in roof:
    d.set(x, TOP, z, RED if (x, z) in edge(roof) else WHITE)
for x in range(WX1, WX2 + 1):                                       # The brow over the front windows
    d.set(x, TOP, WZ1 - 2, "smooth_quartz_slab[type=top]")
for x in range(WX1 + 1, WX2):
    for z in range(WZ1 + 1, WZ2):
        if d.get(x, BRIDGE, z) == "light_gray_concrete":
            d.set(x, BRIDGE, z, "dark_oak_planks")
d.door(WX1, BRIDGE + 1, 12, "east", "spruce", open=True)
d.door(WX2, BRIDGE + 1, 12, "west", "spruce", open=True)
# ... consoles under the front windows, and a second set to look aft
d.box(21, BRIDGE + 1, 11, 25, BRIDGE + 1, 11, stairs("polished_deepslate", "north", top=True))
for x, block in ((21, "lever[face=floor,facing=north,powered=false]"), (22, "repeater[facing=north,delay=1,locked=false,powered=false]"), (24, "heavy_weighted_pressure_plate"), (25, "lever[face=floor,facing=north,powered=true]")):
    d.set(x, BRIDGE + 2, 11, block if "repeater" not in block else chip())
d.set(CX, BRIDGE + 2, 11, "lightning_rod[facing=up]")
d.set(CX, BRIDGE + 1, 12, "spruce_fence")
d.set(CX, BRIDGE + 2, 12, flap("dark_oak", "south"))
for x in (21, 25):
    chair(d, x, BRIDGE + 1, 13, "north", "mangrove")
d.box(20, BRIDGE + 1, 14, 20, BRIDGE + 1, 15, "cartography_table")
d.set(20, BRIDGE + 1, 16, "barrel[facing=east]")
d.set(20, BRIDGE + 2, 15, "candle[candles=1,lit=false]")
d.box(20, BRIDGE + 1, 18, 22, BRIDGE + 1, 18, stairs("polished_deepslate", "south", top=True))
d.set(20, BRIDGE + 2, 18, "lever[face=floor,facing=south,powered=false]")
d.set(22, BRIDGE + 2, 18, "note_block")
chair(d, 21, BRIDGE + 1, 17, "south", "mangrove")
d.box(26, BRIDGE + 1, 15, 26, BRIDGE + 1, 17, stairs("red_nether_brick", "east"))
d.loot(26, BRIDGE + 1, 18, "office", "west")
for z in (15, 16, 17):
    d.set(25, BRIDGE + 1, z, BARS)
    d.set(23, BRIDGE + 1, z, BARS)
d.set(24, BRIDGE + 1, 14, BARS)
for x, z in ((21, 14), (25, 14), (22, 17)):
    d.set(x, TOP - 1, z, LAMP)
ladder(d, CX, BRIDGE + 1, TOP, WZ2 + 1, "south")
d.box(CX, BRIDGE + 1, WZ2, CX, TOP - 1, WZ2, WHITE)
rail(d, deck, BRIDGE, gaps=[(CX, 20)])
d.set(CX, BRIDGE + 1, 20, "ladder[facing=south]")
for x in (15, 31):                                                  # Wings: a light for each side and a place to steer from
    d.set(x, BRIDGE + 2, 11, "red_concrete" if x < CX else "green_concrete")
    d.set(x, BRIDGE + 1, 11, WHITE)
    d.set(x, BRIDGE + 1, 13, "lectern[facing=east]" if x < CX else "lectern[facing=west]")
    inner = 1 if x < CX else -1
    d.line(x + inner, BRIDGE - 1, 12, x + 2 * inner, BRIDGE - 2, 12, WHITE)
    d.line(x + inner, BRIDGE - 1, 13, x + 2 * inner, BRIDGE - 2, 13, WHITE)
# Two funnels behind the wings
for x1 in (17, 28):
    for y in range(BRIDGE + 1, 18):
        d.box(x1, y, 17, x1 + 1, y, 19, BLACK if y == 17 else WHITE if y in (13, 15) else RED)
    d.box(x1, 14, 17, x1 + 1, 14, 19, WHITE)
    d.set(x1 if x1 < CX else x1 + 1, 14, 18, SIGN)
    d.set(x1, 18, 18, f"{PIPE}[axis=y]")
    d.set(x1 + 1, 18, 18, f"{PIPE}[axis=y]")
# The mast, radar, searchlights
for y in range(TOP + 1, 22):
    d.set(CX, y, 15, WHITE if y % 2 else RED)
for a in (-1, 1):
    d.line(CX + a * 2, TOP + 1, 15, CX + a, TOP + 3, 15, WHITE)
    d.set(CX + a, 20, 15, BARS)
    d.set(CX + a * 2, 20, 15, BARS)
    d.set(CX + a * 2, 21, 15, "lightning_rod[facing=up]")
    d.set(CX + a * 3, TOP + 1, 10, LAMP)
    d.set(CX + a * 3, TOP + 1, 19, LAMP)
d.set(CX, 22, 15, LAMP)
d.box(CX - 2, 18, 14, CX + 2, 18, 14, WHITE)
d.set(CX, 17, 14, "smooth_quartz_slab[type=top]")
d.set(CX - 3, TOP + 1, 12, "smooth_quartz")
d.set(CX - 3, TOP + 2, 12, "smooth_quartz_slab[type=bottom]")
rail(d, roof, TOP, gaps=[(CX, 20), (22, 20), (24, 20)])
d.set(CX, TOP, 20, "ladder[facing=south]")
deckchair(d, 25, TOP + 1, 17, "north")

# ------------------------------------------------------------------------------------------------ Foredeck

d.closed = False
d.box(21, 7, 6, 25, 7, 6, f"{PIPE}[axis=x]")
d.set(20, 7, 6, STEEL)
d.set(26, 7, 6, STEEL)
d.set(CX, 7, 6, STEEL)
for x in (21, 25):
    d.set(x, 7, 5, chain("z"))
    d.set(x, 7, 4, "polished_blackstone_wall") if hull(x, 7, 3) else None
d.box(CX, 7, 3, CX, 10, 3, "iron_bars")
d.set(CX, 11, 3, LAMP)
for side in (-1, 1):                                                # Anchors in their pockets
    z = 7
    x = CX
    while hull(x, 5, z):
        x += side
    d.set(x - side, 5, z, BLACK)
    d.set(x, 5, z, chain())
    d.set(x, 4, z, STEEL)
    d.set(x, 3, z, STEEL)
    for b, face_ in ((-1, "south"), (1, "north")):
        if not hull(x, 3, z + b):
            d.set(x, 3, z + b, stairs("polished_deepslate", face_, top=False))

# ------------------------------------------------------------------------------------------------ The cargo deck

for z in range(22, 45):                                             # A worn steel lane down the middle for the tow line
    for x in (22, 23, 24):
        if d.get(x, MAIN, z) == "spruce_planks":
            d.set(x, MAIN, z, "polished_deepslate" if x == 23 else "dark_oak_planks")
for z in range(25, 42, 4):                                          # The cargo rail: a second wall with gaps to jump behind
    for x in (18, 28):
        d.set(x, 5, z, None)
for z in range(24, 43):
    for x in (17, 29):
        if d.get(x, 4, z) is not None:
            d.set(x, 5, z, BARS if z % 5 else WHITE)
# ... the open stern with its roller, a step above the sea, a ladder
d.clear(20, 3, 44, 26, 4, 44)
d.box(20, MAIN, 44, 26, MAIN, 44, f"{PIPE}[axis=x]")
d.box(19, 3, 44, 19, 5, 44, RED)
d.box(27, 3, 44, 27, 5, 44, RED)
d.set(19, 6, 44, LAMP)
d.set(27, 6, 44, LAMP)
d.box(20, 0, 45, 26, 0, 46, lambda x, y, z: BLACK if z == 46 or x in (20, 26) else GRATE)
ladder(d, CX, 1, 2, 45, "south")
d.set(CX, MAIN, 44, STEEL)
d.arrival(22, 1, 46)
d.box(17, 3, 33, 17, 5, 33, None)                                   # A rope ladder over her side
d.clear(17, 3, 34, 17, 5, 34)
d.box(16, -1, 34, 16, 2, 34, "ladder[facing=west]")
d.set(17, MAIN, 34, "polished_deepslate")
# ... the winch before the house, its line running aft
d.box(21, 3, 23, 25, 4, 24, None)
d.box(22, 3, 23, 24, 4, 24, f"{PIPE}[axis=x]")
for x in (21, 25):
    d.box(x, 3, 23, x, 4, 24, RED)
    d.set(x, 5, 23, slab("polished_blackstone"))
d.set(20, 3, 24, "lever[face=wall,facing=west,powered=false]")
for z in range(25, 44):
    d.set(CX, 3, z, chain("z"))
# ... the gallery behind the cabins, the stairs up to it and the rescue boat
gallery = rect(17, 21, 29, 22) | rect(26, 21, 29, 27)
for x, z in gallery:
    d.set(x, FORE, z, RED if (x, z) in edge(gallery) else GRATE)
d.box(26, 3, 27, 26, 5, 27, WHITE)
d.box(29, 5, 27, 29, 5, 27, WHITE)
d.flight(18, 3, 26, "north", 4, 1, "polished_deepslate", "polished_deepslate")
rail(d, gallery, FORE, gaps=[(18, 22)] + [(29, z) for z in range(22, 27)])
for z in (23, 26):
    d.box(26, 7, z, 26, 10, z, RED)
    d.box(26, 11, z, 28, 11, z, RED)
    d.set(28, 10, z, chain())
d.box(27, 8, 23, 29, 8, 26, "orange_concrete")
d.box(28, 7, 22, 28, 7, 26, "orange_concrete")
d.set(28, 8, 22, "orange_concrete")
d.set(28, 9, 22, slab("smooth_quartz"))
d.box(27, 9, 23, 29, 9, 26, lambda x, y, z: slab("smooth_quartz") if x != 28 else "orange_wool" if z in (23, 26) else None)
d.set(28, 9, 24, stairs("polished_deepslate", "south"))
d.set(28, 9, 25, "lever[face=floor,facing=north,powered=false]")
for x in (20, 26):
    d.set(x, 5, 22, LAMP)
# ... cargo
container(d, 18, 3, 27, "z", RED, doors="high")
container(d, 18, 6, 27, "z", WHITE, trim=RED, doors="high")
container(d, 26, 3, 29, "z", WHITE, trim=RED, doors="high", open=True)
d.loot(27, 3, 29, "warehouse", "south")
d.box(27, 3, 30, 27, 3, 30, None)
d.set(28, 3, 35, None)
pipes(d, 18, 3, 36, 7, 3, "z", "quartz_pillar", 2, posts=False)
d.box(21, 3, 37, 21, 3, 41, None)
for z in (37, 41):
    d.set(21, 3, z, "polished_blackstone_wall")
    d.set(21, 4, z, "polished_blackstone_wall")
crate(d, 26, 3, 36, 2)
crate(d, 27, 3, 38)
box_crate(d, 26, 3, 40)
d.set(25, 3, 37, "barrel[facing=up]")
d.set(25, 3, 36, "barrel[facing=up]")
d.set(18, 3, 35, "hay_block[axis=x]")
d.set(18, 5, 33, None)

# ------------------------------------------------------------------------------------------------ Below: engines, tanks, steering gear

d.closed = True
for x in range(CX - 6, CX + 7):
    for z in range(13, 36):
        if d.get(x, HOLD, z) == "smooth_stone":
            d.set(x, HOLD, z, GREY if z < 27 else "polished_andesite")
for x1 in (18, 26):                                                 # Two engines, twelve cylinders each
    d.box(x1, -3, 18, x1 + 2, -3, 25, GREY)
    d.box(x1, -2, 18, x1 + 2, -2, 25, lambda x, y, z: "green_concrete" if z not in (18, 25) else "green_terracotta")
    for z in range(19, 25):
        d.set(x1, -1, z, "green_concrete" if z % 2 else STEEL)
        d.set(x1 + 2, -1, z, "green_concrete" if z % 2 else STEEL)
        d.set(x1 + 1, -1, z, "polished_basalt[axis=z]")
    d.set(x1 + 1, 0, 19, "polished_basalt[axis=y]")
    d.set(x1 + 1, 1, 19, "polished_basalt[axis=y]")
    inner = x1 + 3 if x1 < CX else x1 - 1
    face_ = "east" if x1 < CX else "west"
    for z in (20, 22, 24):
        d.set(inner, -2, z, button(face_))
    d.set(inner, -2, 21, f"lever[face=wall,facing={face_},powered=false]")
    # Shafts through the bulkheads to the screws
    d.box(x1 + 1, -3, 26, x1 + 1, -3, 41, f"{PIPE}[axis=z]")
for z in (12, 27, 36):
    for x in range(CX - 6, CX + 7):
        if hull(x, -3, z) and d.get(x, HOLD, z) == WHITE:
            d.set(x, HOLD, z, GREY)
d.box(20, -3, 13, 22, -1, 13, lambda x, y, z: "observer[facing=south]" if y == -2 else PALE)
d.set(22, -2, 14, "lever[face=wall,facing=south,powered=false]")
d.set(20, -2, 14, button("south"))
d.set(26, -3, 14, "smithing_table")
d.set(27, -3, 15, "anvil[facing=north]")
d.loot(26, -3, 13, "tools", "south") if hull(27, -3, 12) else None
chair(d, 22, -3, 16, "north", "mangrove")
d.set(21, -3, 16, "barrel[facing=up]")
d.set(21, -2, 16, "candle[candles=1,lit=false]")
for z in (15, 20, 25):
    d.set(CX if z != 15 else 22, 1, z, LAMP)
d.door(CX, -3, 27, "south", "iron", open=True)
d.door(CX, -3, 36, "south", "iron", open=True)
for z in (29, 33):                                                  # Mud, cement, drill water: round tanks on both sides
    for cx in (19, 27):
        for x in range(cx - 1, cx + 2):
            for b in range(z, z + 3):
                if (x != cx or b != z + 1) and abs(x - cx) + abs(b - z - 1) < 3 and d.get(x, -3, b) in ("air", None, f"{PIPE}[axis=z]"):
                    for y in range(-3, 1):
                        if d.get(x, y, b) in ("air", None, f"{PIPE}[axis=z]"):
                            d.set(x, y, b, ("light_gray_concrete" if y != -1 else RED))
        for y in range(-3, 1):
            d.set(cx, y, z + 1, "light_gray_concrete")
        d.set(cx, 1, z + 1, f"{PIPE}[axis=y]")
d.box(21, 1, 28, 21, 1, 35, f"{PIPE}[axis=z]")
d.box(25, 1, 28, 25, 1, 35, f"{PIPE}[axis=z]")
for z in (29, 34):
    d.set(CX, 1, z, LAMP)
d.loot(21, -3, 35, "warehouse", "north")
# Steering gear
for x in range(CX - 6, CX + 7):
    for z in range(37, 44):
        if d.get(x, -3, z) == "air":
            d.set(x, -3, z, GREY if z > 38 else "air")
        elif d.get(x, -3, z) == f"{PIPE}[axis=z]":
            d.set(x, -3, z, GREY if z > 38 else f"{PIPE}[axis=z]")
d.box(22, -3, 38, 24, -3, 38, stairs(STEEL, "south"))
for x in (20, 26):
    d.box(x, -2, 41, x, -1, 41, RED)
    d.set(x, 0, 41, STEEL)
d.box(21, -1, 41, 25, -1, 41, f"{PIPE}[axis=x]")
d.set(CX, 1, 40, LAMP)
d.set(21, -2, 39, "barrel[facing=up]")
d.set(18, -2, 40, "barrel[facing=up]")
d.box(28, -2, 42, 28, 1, 42, None)
hatch = (25, 43)
ladder(d, 25, -1, MAIN, 42, "north")
d.box(25, -1, 43, 25, MAIN, 43, GREY)
# Screws and rudders outside
d.closed = False
for x in (19, 27):
    d.set(x, -3, 42, "waxed_cut_copper")
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if d.get(x + a, -3 + b, 42) is None:
            d.set(x + a, -3 + b, 42, "waxed_exposed_cut_copper")
    d.box(x, -5, 44, x, -2, 44, GREY)
    d.box(x, -4, 45, x, -2, 45, GREY)

d.save()
