"""A family petrol station: a canopy like a lifted wing over one island of pumps, a shop with the owner's room behind it,
and a workshop under a barrel roof. The price sign carries a car, which can be climbed into.

Somebody held out here: a camp on the shop's roof, SOS painted on the canopy, and a hole behind the inspection pit.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, opposite

d = Design("gas_station", "Petrol station", world="town")
S = d.size
R = d.random
BLACK, RED, WHITE = "black_concrete", "red_concrete", "white_concrete"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def button(kind, facing):
    return f"{kind}_button[face=wall,facing={facing}]"


def tyres(x, z, n, y=1):
    """n tyres on top of each other; every one is half a block thick."""
    for i in range(n // 2):
        d.set(x, y + i, z, BLACK if (x + z + i) % 2 else "black_wool")
    if n % 2:
        d.set(x, y + n // 2, z, slab(BLACK if (x + z) % 2 else "black_wool"))


def car(colour, wheels=(1, 1, 1, 1), bonnet=True, hollow=False):
    """A saloon, 3 wide and 5 long, nose to the south. Copied from a scratch pad so that it can be pasted anywhere."""
    c = Design("car", "Car", size=9, monument=True)
    c.box(0, 0, 0, 2, 0, 4, colour)
    for i, (x, z) in enumerate(((0, 1), (2, 1), (0, 3), (2, 3))):
        c.set(x, 0, z, BLACK if wheels[i] else "light_gray_concrete_slab[type=top]")
    for x in range(3):
        c.set(x, 1, 0, slab(colour))
        c.set(x, 1, 3, stairs("gray_concrete", "north"))
        c.set(x, 1, 1, "gray_stained_glass" if x != 1 else stairs("brown_wool", "north"))
        c.set(x, 1, 2, "gray_stained_glass" if x != 1 else "black_carpet")
        c.set(x, 2, 1, slab(colour))
        c.set(x, 2, 2, slab(colour))
        c.set(x, 0, 4, "light_gray_concrete" if x == 1 else colour)
    if not bonnet:
        c.set(1, 0, 4, "blast_furnace[facing=south]")
        c.set(1, 1, 4, trap("iron", "north", open=True))
    return c.blocks


# ---------------------------------------------------------------- the ground: asphalt in front, gravel and weeds behind

d.box(0, 0, 0, S - 1, 0, S - 1, lambda x, y, z: "grass" if R.random() < .75 else "coarse_dirt")
d.box(2, 0, 16, 28, 0, S - 1, "road")
d.box(29, 0, 16, 29, 0, 28, lambda x, y, z: R.choice(["road", "gravel", "coarse_dirt"]))
d.box(1, 0, 16, 1, 0, 28, lambda x, y, z: R.choice(["road", "gravel", "grass"]))
d.box(15, 0, 0, 31, 0, 2, lambda x, y, z: R.choice(["gravel", "gravel", "coarse_dirt", "grass"]))
d.box(3, 0, 1, 15, 0, 2, lambda x, y, z: R.choice(["gravel", "cobbles", "coarse_dirt"]))
d.box(29, 0, 2, 31, 0, 15, lambda x, y, z: R.choice(["gravel", "coarse_dirt", "dirt_path"]))
d.box(3, 0, 16, 16, 0, 17, "paving")
for x in range(17, 28):
    for z in (17, 18):
        if (x + z) % 3 == 0:
            d.set(x, 0, z, "gray_concrete_powder")               # Oil on the asphalt
d.box(12, 0, 29, 20, 0, 31, "grass")                            # A verge between the way in and the way out
d.box(15, 0, 29, 17, 0, 31, "dirt_path")                        # Where everybody cut across it
for x, tip, back in ((6, 27, 1), (24, 31, -1)):                  # Way in, way out
    d.line(x, 0, tip, x, 0, tip + 4 * back, "yellow_concrete")
    for a in (-2, -1, 1, 2):
        d.set(x + a, 0, tip + abs(a) * back, "yellow_concrete")
for x, flower in ((13, "poppy"), (19, "oxeye_daisy")):          # Two painted tyres for the flowers
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if a or b:
                d.set(x + a, 1, 30 + b, slab(WHITE if (a + b) % 2 else "red_concrete"))
    d.set(x, 1, 30, flower)

# ---------------------------------------------------------------- shop, x 2-14, and workshop, x 14-28

X1, XM, X2, Z1, Z2 = 2, 14, 28, 3, 15
d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
d.box(3, 0, 9, 13, 0, 14, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "light_blue_terracotta")
d.box(3, 0, 4, 7, 0, 7, "floor")
d.box(9, 0, 4, 10, 0, 7, "light_gray_concrete")
d.box(12, 0, 4, 13, 0, 7, "light_gray_concrete")
d.box(15, 0, 4, 27, 0, 15, "polished_andesite")
d.walls(X1, 1, Z1, XM, 5, Z2, "wall")
d.walls(XM, 1, Z1, X2, 6, Z2, "wall")
d.walls(X1, 1, Z1, X2, 1, Z2, "accent")
d.box(X1, 5, Z1, XM - 1, 5, Z2, "flat_roof")
d.walls(X1, 5, Z1, XM, 5, Z2, "wall")
for x in range(X1, XM):                                         # Parapet, open towards the canopy and the back stair
    d.set(x, 6, Z1, None if x in (3, 4) else "accent")
    d.set(x, 6, Z2, "accent" if x < 3 else None)
for z in range(Z1, Z2 + 1):
    d.set(X1, 6, z, "accent")
    if z % 4 == 3:
        d.set(X1, 7, z, slab("trim"))

# The barrel roof, in half blocks above layer 6
CURVE = [1, 3, 4, 5, 6, 6, 7, 7, 7]
for x in range(13, 30):
    h = CURVE[min(x - 13, 29 - x)]
    for z in range(2, 17):
        y = 6 + (h - 1) // 2
        d.set(x, y, z, slab("roof") if h % 2 else "roof")
        if h % 2 and h > 1:
            d.set(x, y - 1, z, "roof")
        if z in (Z1, Z2) and 14 <= x <= 28:
            for up in range(6, y - (1 if h % 2 else 0)):
                d.set(x, up, z, "wall")
for z in (5, 6, 11, 12):                                        # Skylights
    for x in (17, 25):
        d.clear(x, 7, z, x, 9, z)
        d.set(x, 8, z, "glass")
for z in (4, 9, 14):                                            # Two ventilators on the ridge
    if z != 9:
        d.set(21, 9, z, "roof")
        d.set(21, 10, z, "trim_wall")
        d.set(21, 11, z, slab("roof"))

# Piers against the walls
for z in (Z1, 7, 11, Z2):
    d.box(29, 1, z, 29, 5, z, "accent")
    d.set(29, 1, z, "foundation")
for x in (14, 21, 28):
    d.box(x, 1, 2, x, 5, 2, "accent")
for x in (14, 21, 28):
    d.box(x, 1, 16, x, 5, 16, "accent")
    d.set(x, 1, 16, "foundation")

# Workshop doors: one rolled up, one stuck halfway
for a, down in ((16, 0), (22, 1)):
    d.clear(a, 1, Z2, a + 4, 4, Z2)
    d.box(a, 5, 16, a + 4, 5, 16, "light_gray_concrete")
    d.box(a, 6, 16, a + 4, 6, 16, slab("light_gray_concrete"))
    d.box(a, 0, Z2, a + 4, 0, Z2, "paving_2")
    if down:
        d.box(a, 3, Z2, a + 4, 4, Z2, lambda x, y, z: "light_gray_concrete" if y == 4 else trap("iron", "south", open=True))
for x in range(20, 23):                                         # A wheel over the doors says what they do
    for y in range(5, 8):
        d.set(x, y, 17, BLACK if (x, y) != (21, 6) else "iron_block")
for x, y, side, top in ((20, 5, "east", True), (22, 5, "west", True), (20, 7, "east", False), (22, 7, "west", False)):
    d.set(x, y, 17, stairs(BLACK, side, top=top))
d.set(21, 5, 16, "accent")

# Workshop windows
for z in (5, 9, 13):
    d.box(28, 3, z - (z != 5), 28, 4, z + (z != 13), "glass_pane")
for x in (17, 24):
    d.box(x, 3, Z1, x + 2, 4, Z1, "glass_pane")
    d.box(x, 2, 2, x + 2, 2, 2, slab("trim", top=True))
d.door(22, 1, Z1, "south")

# ---------------------------------------------------------------- shop front

for a, b in ((3, 6), (10, 13)):
    d.box(a, 1, Z2, b, 1, Z2, "accent")
    d.box(a, 2, Z2, b, 4, Z2, "glass_pane")
    d.box(a, 1, 16, b, 1, 16, stairs("wood", "north", top=True) if a == 10 else None)
d.box(8, 1, Z2, 8, 2, Z2, None)
d.door(8, 1, Z2, "north", open=True)
d.set(7, 1, Z2, "wall")
d.box(8, 3, Z2, 8, 4, Z2, "glass_pane")
d.box(9, 1, Z2, 9, 4, Z2, "wall")
d.set(10, 2, 16, "potted_dead_bush")
d.set(12, 2, 16, "melon")
d.set(13, 2, 16, "pumpkin")
d.box(4, 1, 16, 5, 2, 16, "packed_ice")                         # The ice box
d.set(4, 3, 16, slab("light_blue_concrete"))
d.set(5, 3, 16, slab("light_blue_concrete"))
d.set(4, 1, 16, "light_blue_concrete")
d.set(5, 1, 16, "light_blue_concrete")
d.box(4, 2, 16, 5, 2, 16, "light_blue_stained_glass")
d.set(3, 1, 16, "wood_fence")                                   # Broom and bucket
d.set(6, 1, 16, "cauldron")

# Inside the shop
d.walls(3, 1, 8, 13, 4, 8, "white_terracotta")
d.box(8, 1, 4, 8, 4, 7, "white_terracotta")
d.box(11, 1, 4, 11, 4, 7, "white_terracotta")
d.door(4, 1, 8, "north")
d.door(12, 1, 8, "north")
for z in (10, 11, 12, 13):                                      # The counter
    d.set(6, 1, z, "red_terracotta")
    d.set(6, 2, z, None)
d.set(6, 2, 11, "smooth_quartz_slab[type=bottom]")
d.set(6, 2, 13, "potted_cactus")
d.set(6, 2, 10, "cake")
d.set(6, 2, 12, trap("iron", "west"))
d.set(4, 1, 11, stairs("mangrove", "west"))
d.box(3, 1, 13, 3, 1, 14, "bookshelf")
for z in (12, 13, 14):                                          # Cigarettes, sweets and spare bulbs behind the till
    d.set(3, 3, z, "wood_shelf[facing=east]")
d.loot(3, 1, 12, "shop", "east")
for x in (9, 10, 11):                                           # Fridges
    d.set(x, 1, 9, "light_blue_stained_glass")
    d.set(x, 2, 9, "light_blue_stained_glass")
    d.set(x, 3, 9, WHITE)
d.set(8, 1, 9, WHITE), d.set(8, 2, 9, WHITE), d.set(8, 3, 9, WHITE)
for z in (11, 12, 13):                                          # Shelves
    d.set(10, 1, z, ["yellow_wool", "barrel[facing=up]", "lime_wool"][z - 11])
    d.set(10, 2, z, [slab("wood"), "barrel[facing=east]", slab("wood")][z - 11])
d.set(13, 1, 10, "smooth_quartz"), d.set(13, 2, 10, "brewing_stand")
d.set(13, 1, 11, "smooth_quartz"), d.set(13, 2, 11, "flower_pot")
d.set(13, 1, 13, "barrel[facing=west]"), d.set(13, 2, 13, "barrel[facing=west]"), d.set(13, 3, 13, slab("wood"))
d.door(14, 1, 12, "east")
for x, z in ((5, 12), (11, 12)):
    d.set(x, 4, z, "redstone_lamp")

# The owner's room: one bed, one chair, a stove, and a wall of keys nobody came back for
d.bed(3, 1, 5, "north", "green")
d.set(4, 1, 4, "wood_shelf[facing=south]"), d.set(4, 2, 4, "wood_shelf[facing=south]")
d.box(4, 1, 5, 5, 1, 6, "orange_carpet")
d.set(7, 1, 4, "smoker[facing=south,lit=false]")
d.box(7, 2, 4, 7, 4, 4, "trim_wall")
d.box(7, 5, 4, 7, 7, 4, "accent")
d.set(7, 8, 4, slab("trim"))
d.set(6, 1, 4, "crafting_table"), d.set(6, 2, 4, "potted_poppy")
d.set(7, 1, 6, stairs("spruce", "east"))
d.set(7, 1, 7, "jukebox")
d.set(5, 1, 7, None)
for z in (5, 6, 7):
    d.set(7, 3, z, "tripwire_hook[facing=west]")
d.box(2, 2, 5, 2, 3, 6, "glass_pane")
d.box(1, 1, 5, 1, 1, 6, stairs("wood", "east", top=True))
d.set(1, 2, 5, "potted_red_tulip")
d.loot(3, 1, 7, "home", "east")
# The lavatory, round the back, as ever
d.door(9, 1, Z1, "south")
d.set(10, 1, 7, "quartz_stairs[facing=south,half=bottom]")
d.set(10, 2, 7, None)
d.set(9, 1, 6, "cauldron")
d.set(9, 2, 7, "cobweb")
d.set(9, 3, 7, "white_terracotta")
d.set(10, 1, 4, "white_carpet")
# Stock
d.box(13, 1, 4, 13, 2, 5, "barrel[facing=west]")
d.set(13, 3, 4, "barrel[facing=up]")
d.loot(12, 1, 4, "shop", "south")
d.set(13, 1, 7, "stripped_birch_log[axis=y]")

# ---------------------------------------------------------------- workshop: a car in the air, one over the pit

lifted = car("light_blue_concrete", wheels=(1, 1, 0, 1), bonnet=False)
d.paste(lifted, 17, 3, 7)
for x in (16, 20):
    d.box(x, 1, 9, x, 5, 9, "yellow_concrete")
    d.set(x, 6, 9, slab("yellow_concrete"))
d.box(16, 0, 7, 20, 0, 11, "smooth_stone")
d.set(20, 1, 11, slab(BLACK))                                    # The missing wheel
d.set(19, 1, 6, "blue_carpet")                                   # Overalls

d.dig(24, -2, 5, 24, 0, 13)                                      # The pit, three deep
d.box(23, -2, 5, 23, -1, 13, "foundation"), d.box(25, -2, 5, 25, -1, 13, "foundation")
d.set(24, -2, 14, "foundation"), d.set(24, -1, 14, "foundation")
d.box(24, -3, 4, 24, -3, 14, "polished_andesite")
d.flight(24, -2, 11, "south", 3, material="cobbled_deepslate", under="foundation")
d.set(24, 0, 13, "cobbled_deepslate_stairs[facing=south,half=bottom]")
d.dig(24, 0, 11, 24, 0, 12), d.dig(24, -1, 11, 24, -1, 11)
for z in range(4, 14):
    for x in (23, 25):
        d.set(x, 0, z, "yellow_concrete" if z % 2 else BLACK)
d.paste(car("green_concrete"), 23, 1, 5)

# The hole behind the pit: planks, a mattress, and everything he had put by
d.dig(18, -2, 4, 23, -1, 7)
d.box(17, -3, 3, 24, -3, 8, "spruce_planks")
d.walls(17, -2, 3, 24, -1, 8, "spruce_planks")
d.clear(24, -2, 4, 24, -1, 8)
d.dig(24, -2, 5, 24, 0, 10)
d.set(24, -2, 4, "spruce_planks"), d.set(24, -1, 4, "spruce_planks")
d.box(23, -2, 5, 23, -1, 7, "spruce_planks")
d.dig(23, -2, 6, 23, -1, 6)
d.box(18, 0, 4, 23, 0, 7, lambda x, y, z: d.get(x, 0, z) if x < 23 or z != 4 else "polished_andesite")
d.bed(19, -2, 4, "west", "brown")
d.loot(18, -2, 7, "treasure", "north")
d.box(20, -2, 7, 21, -2, 7, "barrel[facing=up]")
d.set(20, -1, 7, "candle[candles=2,lit=false]")
d.set(22, -2, 7, "water_cauldron[level=2]")
d.box(21, -2, 4, 22, -2, 4, "wood_shelf[facing=south]")
d.box(21, -1, 4, 22, -1, 4, "wood_shelf[facing=south]")
d.box(20, -2, 5, 21, -2, 6, "red_carpet")

# Along the walls
d.box(15, 1, 4, 19, 1, 4, "spruce_planks")
d.set(15, 1, 4, "barrel[facing=south]"), d.set(18, 1, 4, "barrel[facing=south]")
d.set(16, 2, 4, "anvil[facing=west]")
d.set(18, 2, 4, "grindstone[face=floor,facing=south]")
d.set(15, 2, 4, trap("iron", "north"))
for x in (15, 16):
    d.set(x, 3, 4, "tripwire_hook[facing=south]")
d.set(20, 1, 4, "smithing_table")
d.set(20, 2, 4, "lever[face=wall,facing=south]")
d.loot(19, 1, 4, "tools", "south")
d.set(19, 2, 4, None)
d.set(15, 1, 6, "red_concrete"), d.set(15, 2, 6, "iron_trapdoor[facing=west,half=bottom,open=true]")     # Tool trolley
d.set(15, 1, 14, "red_concrete"), d.set(15, 2, 14, "red_concrete_slab[type=bottom]")
d.box(27, 1, 9, 27, 1, 12, "wood_fence")                         # Tyre rack
d.box(27, 2, 9, 27, 2, 12, BLACK)
for z in (9, 10, 12):
    d.set(27, 3, z, slab("black_wool"))
d.set(27, 1, 4, "cauldron"), d.set(26, 1, 4, "blue_concrete"), d.set(26, 2, 4, slab("blue_concrete"))
d.set(27, 1, 6, "blue_concrete"), d.set(27, 2, 6, slab("blue_concrete"))
d.box(15, 6, 8, 27, 6, 8, log("wood_beam", "x"))                 # A beam with an engine on a chain
d.box(15, 6, 12, 27, 6, 12, log("wood_beam", "x"))
d.box(21, 4, 12, 21, 5, 12, "iron_chain[axis=y]")
d.set(21, 3, 12, "blast_furnace[facing=south,lit=false]")
for x in (18, 24):
    d.set(x, 5, 12, "redstone_lamp")

# ---------------------------------------------------------------- the canopy: a wing that lifts towards the road

CX1, CX2, CZ1, CZ2 = 3, 16, 16, 28


def lift(z):
    return 12 + round((z - CZ1) * 6 / (CZ2 - CZ1))


SOS = ["### ### ###", "#.. #.# #..", "### #.# ###", "..# #.# ..#", "### ### ###"]
for z in range(CZ1, CZ2 + 1):
    k = lift(z)
    for x in range(CX1, CX2 + 1):
        edge = x in (CX1, CX2)
        painted = 0 <= z - 19 < 5 and 0 <= x - 4 < 11 and SOS[z - 19][x - 4] == "#"
        d.set(x, k // 2, z, slab(RED if edge else WHITE if painted else "roof", top=k % 2 == 1))
        if edge:
            under = k - 1
            if k % 2:
                d.set(x, k // 2, z, RED)
            else:
                d.set(x, k // 2 - 1, z, slab(RED, top=True))
d.box(CX1, 8, 29, CX2, 9, 29, lambda x, y, z: RED if y == 8 else "accent")
d.box(CX1, 10, 29, CX2, 10, 29, slab("trim"))
d.box(CX1 + 1, 8, 28, CX2 - 1, 8, 28, "roof")
for x in (7, 12):
    for z in (19, 25):
        k = lift(z)
        d.set(x, k // 2 - 1, z, "redstone_lamp")

# The island and its pumps
d.box(5, 1, 22, 14, 1, 23, slab("paving"))
for x in (6, 13):
    d.box(x, 1, 22, x, 7, 23, "accent")
    d.box(x, 1, 22, x, 1, 23, "foundation")
    k = lift(22) // 2
    d.clear(x, k, 22, x, 8, 23)
    for z in (22, 23):
        k = lift(z)
        d.set(x, k // 2, z, slab("roof", top=k % 2 == 1))
        d.set(x, k // 2 - 1, z, "accent")
for x, colour in ((8, RED), (9, None), (10, RED), (11, "green_concrete")):
    if colour is None:
        continue
    d.box(x, 1, 22, x, 2, 23, colour)
    d.box(x, 3, 22, x, 3, 23, WHITE)
    d.box(x, 4, 22, x, 4, 23, slab(colour))
    for z, side in ((21, "north"), (24, "south")):
        d.set(x, 3, z, button("polished_blackstone", side))
        d.set(x, 2, z, f"tripwire_hook[facing={side}]")
d.set(9, 1, 22, "cauldron"), d.set(9, 1, 23, "barrel[facing=up]")
d.set(5, 1, 22, slab("paving"))
d.set(12, 1, 22, "red_concrete"), d.set(12, 1, 23, slab("paving"))

d.paste(car("yellow_concrete"), 8, 1, 25, turns=1)               # Still waiting its turn

# ---------------------------------------------------------------- on the shop roof: a camp

d.box(4, 6, 9, 4, 6, 11, "orange_wool_stairs[facing=east,half=bottom]")
d.box(6, 6, 9, 6, 6, 11, "orange_wool_stairs[facing=west,half=bottom]")
d.box(5, 7, 9, 5, 7, 11, slab("orange_wool"))
d.set(5, 6, 9, "orange_wool")
d.set(5, 6, 10, "white_carpet"), d.set(5, 6, 11, "white_carpet")
d.set(9, 6, 11, "campfire[lit=false,facing=north,signal_fire=false]")
d.set(11, 6, 11, stairs("spruce", "east")), d.set(9, 6, 9, stairs("spruce", "north"))
for x, z in ((12, 5), (12, 6), (11, 5)):                         # Catching the rain
    d.set(x, 6, z, "water_cauldron[level=1]" if x == 12 else "cauldron")
d.loot(9, 6, 5, "home", "south")
d.box(10, 6, 7, 11, 6, 8, "light_gray_concrete")                 # Air conditioning
d.set(10, 7, 7, trap("iron", "north")), d.set(11, 7, 8, trap("iron", "north"))
d.box(11, 9, 27, 12, 9, 27, "roof")
d.set(11, 10, 27, stairs("spruce", "north")), d.set(12, 10, 27, "barrel[facing=up]")   # His lookout, at the edge of the wing
d.set(12, 11, 27, "candle[candles=1,lit=false]")

# ---------------------------------------------------------------- the back stair and the yard

d.flight(9 - 1, 1, 2, "west", 5)
d.set(3, 5, 2, "wood")
d.set(3, 4, 2, stairs("wood", "south", top=True))
d.box(3, 6, 1, 4, 6, 1, None)
d.set(2, 6, 2, None)
for x, y in ((3, 1), (3, 2), (3, 3)):
    d.set(x, y, 2, "wood_fence")
d.set(4, 3, 2, "wood_fence"), d.set(4, 2, 2, "wood_fence"), d.set(4, 1, 2, "wood_fence")

d.box(18, 1, 1, 20, 1, 2, None)
for x, z, n in ((30, 4, 5), (31, 4, 3), (30, 5, 7), (31, 5, 5), (30, 6, 6), (31, 6, 4), (30, 7, 4), (31, 7, 6), (31, 8, 3), (30, 8, 2), (30, 9, 1), (31, 3, 1), (29, 5, 2), (29, 9, 1), (31, 10, 2)):
    tyres(x, z, n)
for x, z in ((16, 1), (17, 1), (16, 0)):
    d.set(x, 1, z, "blue_concrete" if x == 16 else "barrel[facing=up]")
d.set(16, 2, 1, slab("blue_concrete")), d.set(16, 2, 0, slab("blue_concrete"))
wreck = car("orange_terracotta", wheels=(0, 0, 0, 0), bonnet=False)
d.paste({at: ("brick_slab[type=bottom]" if "orange_terracotta_slab" in b else b) for at, b in wreck.items() if at[1] < 2 and "glass" not in b}, 24, 1, 0, turns=1)
for x, z in ((23, 0), (29, 1), (12, 1), (0, 4), (0, 9), (1, 12), (0, 15), (30, 13), (31, 20), (30, 27), (31, 24), (0, 20), (31, 29), (21, 1)):
    if d.get(x, 1, z) is None:
        d.set(x, 0, z, "grass")
        d.set(x, 1, z, R.choice(["short_grass", "short_grass", "fern", "dandelion", "dead_bush"]) if d.get(x, 0, z) == "grass" else None)

# The dog's house, with his bowl
d.box(30, 1, 13, 31, 1, 14, "wood")
d.set(30, 1, 14, None), d.set(30, 1, 13, stairs("wood", "north", top=True))
d.clear(30, 1, 13, 30, 1, 14)
d.box(30, 2, 13, 31, 2, 13, stairs("roof", "south")), d.box(30, 2, 14, 31, 2, 14, stairs("roof", "north"))
d.set(30, 1, 13, "wood"), d.set(30, 1, 15, None)
d.set(29, 1, 14, "flower_pot")
d.set(29, 1, 13, None)

# ---------------------------------------------------------------- the tow truck

TX, TZ = 27, 19
d.box(TX, 1, TZ, TX + 2, 1, TZ + 7, "orange_concrete")
for z in (TZ + 1, TZ + 5):
    for x in (TX, TX + 2):
        d.set(x, 1, z, BLACK)
d.box(TX, 1, TZ + 2, TX + 2, 1, TZ + 3, "gray_concrete")
d.box(TX, 2, TZ + 4, TX + 2, 2, TZ + 6, "orange_concrete")
d.box(TX, 3, TZ + 4, TX + 2, 3, TZ + 5, "gray_stained_glass")
d.set(TX + 1, 2, TZ + 5, stairs("brown_wool", "north")), d.clear(TX + 1, 3, TZ + 5, TX + 1, 3, TZ + 5)
d.box(TX, 3, TZ + 6, TX + 2, 3, TZ + 6, stairs("gray_concrete", "north"))
d.box(TX, 4, TZ + 4, TX + 2, 4, TZ + 5, slab("orange_concrete"))
d.set(TX + 1, 5, TZ + 5, None), d.set(TX, 5, TZ + 4, None)
d.box(TX, 1, TZ + 7, TX + 2, 1, TZ + 7, "light_gray_concrete")
d.box(TX, 2, TZ + 7, TX + 2, 2, TZ + 7, slab("orange_concrete"))
for x in (TX, TX + 2):
    d.box(x, 2, TZ, x, 2, TZ + 3, trap("iron", "east" if x == TX else "west", open=True))
d.set(TX + 1, 2, TZ + 3, "yellow_concrete")                      # The jib
d.set(TX + 1, 3, TZ + 2, stairs("yellow_concrete", "north")), d.set(TX + 1, 3, TZ + 3, slab("yellow_concrete"))
d.set(TX + 1, 2, TZ + 2, stairs("yellow_concrete", "south", top=True))
d.set(TX + 1, 3, TZ + 1, stairs("yellow_concrete", "south", top=True)), d.set(TX + 1, 4, TZ + 1, stairs("yellow_concrete", "north"))
d.set(TX + 1, 4, TZ, "yellow_concrete")
d.set(TX + 1, 4, TZ - 1, slab("yellow_concrete", top=True))
d.box(TX + 1, 2, TZ - 1, TX + 1, 3, TZ - 1, "iron_chain[axis=y]")

# ---------------------------------------------------------------- the sign, and what stands on it

for z in (23, 31):
    d.box(1, 1, z, 1, 17, z, log("wood_log"))
d.set(1, 0, 23, "foundation"), d.set(1, 0, 31, "foundation")
d.box(1, 9, 23, 1, 9, 31, log("wood_beam", "z"))
d.box(1, 17, 23, 1, 17, 31, log("wood_beam", "z"))
EIGHT = ["###", "#.#", "###", "#.#", "###"]
for z in range(24, 31):
    for y in range(10, 17):
        row = 15 - y
        lit = False
        if 0 <= row < 5:
            col = z - 24
            lit = col in (0, 1, 2) and EIGHT[row][col] == "#" or col in (4, 5, 6) and EIGHT[row][col - 4] == "#"
        d.set(1, y, z, "yellow_concrete" if lit else RED if y == 16 else BLACK)
for z in range(23, 32):                                           # A little roof to keep the rain off the figures
    d.set(0, 17, z, stairs("roof", "east", top=True)), d.set(2, 17, z, stairs("roof", "west", top=True))
for z in range(25, 30, 1):
    if z != 27:
        d.set(1, 8, z, "iron_bars")
d.box(1, 8, 24, 1, 8, 30, "iron_bars")
d.box(1, 1, 22, 1, 17, 22, "ladder[facing=north]")
top = car("cyan_concrete")
top = {at: b for at, b in top.items() if at not in ((1, 1, 0), (1, 0, 0))}
d.paste(top, 0, 18, 25)
d.loot(1, 18, 25, "treasure", "north")

d.save()
