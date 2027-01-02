"""The old platform: six wells, six bunks, and a garden on the roof. Whoever stayed longest, stayed here.

  Roof 29    vegetable box, deckchairs, water tank, the mast to layer 48 with a lookout
  Deck 24    the hut: bunks, wash room, radio, mess and galley | crates, pipe, a grating over the wells
  Deck 18    workshop, generators | the wells | lifeboat | landing place under the crane's hook; the bridge comes in from the west
  Layer 8    a catwalk among the wells, inside the jacket | somebody's own corner
  Layer 0    the boat landing, a ladder up
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from supply_kit import *
from kit import Design

d = Design("sea_platform_small", "Old sea platform", size=39, world="site", sea=True)

C = 19
LOW, DECK, UPPER, ROOF = -28, 18, 24, 29


def spread(y):
    """How far the jacket's legs stand from the middle at this layer."""
    return 16 - (y - LOW) * 6.5 / 45


def steel(x, y, z):
    """Red paint above the waves, mussels and weed below them."""
    if y > 2:
        return RED
    n = (x * 7 + y * 13 + z * 5) % 17
    if y > -5:
        return ("mossy_cobblestone", "green_terracotta", "prismarine", "dark_prismarine")[n % 4]
    if y > -12 and n < 7:
        return ("prismarine", "green_terracotta", "dead_brain_coral_block")[n % 3]
    return "brown_terracotta" if n < 3 else "gray_concrete"


# ------------------------------------------------------------------------------------------------ The jacket

LEVELS = [-27, -14, -3, 8, 16]
CORNERS = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
for (ax, az), (bx, bz) in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
    for n, y in enumerate(LEVELS):
        a = spread(y)
        d.line(round(C + ax * a), y, round(C + az * a), round(C + bx * a), y, round(C + bz * a), steel)
        if n + 1 < len(LEVELS):
            up = LEVELS[n + 1]
            b = spread(up)
            d.line(round(C + ax * a), y, round(C + az * a), round(C + bx * b), up, round(C + bz * b), steel)
            d.line(round(C + bx * a), y, round(C + bz * a), round(C + ax * b), up, round(C + az * b), steel)
for sx, sz in CORNERS:
    tube(d, C + sx * 16, LOW, C + sz * 16, C + sx * spread(17), 17, C + sz * spread(17), steel)
    d.cylinder(C + sx * 16, LOW, C + sz * 16, 2.3, LOW + 3, steel)
    for y in (8, 16):                                               # White collars where the tubes meet
        x, z = round(C + sx * spread(y)), round(C + sz * spread(y))
        d.cylinder(x, y, z, 1.5, y, WHITE)

WELLS = [(x, z) for z in (20, 23) for x in (16, 19, 22)]
for x, z in WELLS:                                                  # The pipes from the sea bed up to the wells
    d.box(x, LOW, z, x, DECK, z, lambda x, y, z: f"{PIPE}[axis=y]" if y > 2 else steel(x, y, z))
for y in (-14, -3):
    for x, z in edge(rect(15, 19, 23, 24)):
        d.set(x, y, z, steel)
    a = round(spread(y))
    d.line(C, y, C - a, C, y, 19, steel)
    d.line(C, y, 24, C, y, C + a, steel)

# ------------------------------------------------------------------------------------------------ Boat landing and the ladder

landing = rect(13, 32, 25, 35)
for x, z in landing:
    d.set(x, 0, z, "waxed_weathered_cut_copper" if (x + z) % 5 else "dark_prismarine")
for x in (13, 19, 25):                                              # Fenders
    d.box(x, -4, 36, x, 2, 36, lambda x, y, z: BLACK if y > -1 else steel(x, y, z))
    d.set(x, 3, 36, "polished_blackstone_slab[type=bottom]")
    d.box(x, -3, 32, x, -1, 35, lambda x, y, z: steel(x, y, z) if z - 32 == y + 4 or y == -1 else None)
d.box(16, -3, 35, 17, -1, 35, steel)
d.box(16, -3, 36, 17, 0, 36, "ladder[facing=south]")
d.box(C, -14, 31, C, DECK, 31, steel)
ladder(d, C, 1, DECK, 32, "south")
for x in (14, 24):                                                  # Hoses and a bollard for the boat
    d.set(x, 1, 34, "polished_blackstone_wall")
d.set(14, 1, 32, "barrel[facing=up]")
d.set(15, 1, 32, "red_wool")
rail(d, landing, 0, gaps=[(x, 35) for x in range(13, 26)] + [(C, 32)])
d.arrival(21, 1, 34)

# Half way up: a landing round the ladder, and the catwalk to the wells
MID = 8
cat = rect(17, 29, 21, 34) | rect(18, 25, 20, 28) | rect(14, 18, 24, 25) | rect(24, 13, 27, 18) | rect(9, 20, 13, 22) | rect(9, 15, 12, 22)
cat -= set(WELLS) | {(C, 32), (C, 31)}
for x, z in cat:
    if d.get(x, MID, z) in (None, RED):
        d.set(x, MID, z, GRATE)
rail(d, cat | set(WELLS) | {(C, 32), (C, 31)}, MID, gaps=[(25, 13), (26, 13)])
for x, z in ((14, 18), (24, 25), (14, 25), (24, 18), (9, 15), (9, 22), (12, 15), (17, 34), (21, 34)):
    d.box(x, MID + 1, z, x, 17 if z < 30 else MID + 1, z, f"{PIPE}[axis=y]")
for x, z in ((15, 19), (23, 24), (11, 16)):
    d.set(x, 17, z, LAMP)
# Somebody's own corner, under all the others: a hammock, books, a fishing line
d.box(9, MID + 1, 17, 9, MID + 1, 19, "white_wool")
d.set(9, MID + 2, 16, "white_wool")
d.set(9, MID + 2, 20, "white_wool")
d.set(9, MID + 1, 16, "spruce_fence")
d.set(9, MID + 1, 20, "spruce_fence")
d.set(10, MID + 1, 15, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=false]")
d.set(11, MID + 1, 15, "barrel[facing=up]")
d.set(11, MID + 2, 15, "potted_poppy")
d.set(10, MID + 2, 15, "candle[candles=2,lit=false]")
d.loot(12, MID + 1, 16, "books", "west")
chair(d, 10, MID + 1, 21, "west")
d.set(9, MID + 1, 21, "spruce_fence")                               # The rod, its line down to the water
d.set(8, MID + 2, 21, "spruce_fence")
d.set(9, MID + 2, 21, "spruce_fence")
d.box(7, -2, 21, 7, MID + 2, 21, chain())
d.set(7, -3, 21, "lightning_rod[facing=down]")

# ------------------------------------------------------------------------------------------------ Decks

lower = rect(6, 6, 32, 32) | rect(17, 33, 21, 34)
upper = rect(6, 6, 32, 26)
bridge = rect(0, 18, 5, 20)
for x, z in lower:
    rim = (x, z) in edge(lower)
    d.set(x, DECK, z, RED if rim else "smooth_stone" if (x % 7 and z % 7) else "polished_andesite")
for x, z in edge(rect(7, 7, 31, 31)):
    d.set(x, 17, z, STEEL)
for a in (14, 24):
    d.box(a, 17, 8, a, 17, 30, STEEL)
    d.box(8, 17, a, 30, 17, a, STEEL)
for a in (10, 19, 28):
    for b in (7, 31):
        if (a, b) != (19, 31):
            d.set(a, 17, b, LAMP)
        d.set(b, 17, a, LAMP)
d.set(C, 17, 31, steel)
d.set(C, DECK, 32, "ladder[facing=south]")
d.set(C, DECK, 31, "polished_andesite")
d.clear(C, DECK + 1, 31, C, DECK + 2, 32)

# The bridge from the big platform
for x, z in bridge:
    d.set(x, DECK, z, GRATE if z == 19 else RED)
    if z != 19:
        d.set(x, DECK + 1, z, WHITE if x % 3 == 1 else BARS)
        d.set(x, DECK + 3, z, RED)
        if x % 3 == 1:
            d.box(x, DECK + 2, z, x, DECK + 2, z, WHITE)
for x in (1, 4):
    d.set(x, DECK + 3, 19, RED)
d.mark(0, DECK + 1, 19, "path", "west")
d.line(8, 13, 18, 3, 17, 18, RED)
d.line(8, 13, 20, 3, 17, 20, RED)

# Upper deck
for x, z in upper:
    rim = (x, z) in edge(upper)
    d.set(x, UPPER, z, WHITE if rim else "smooth_stone" if (x % 6 and z % 6) else "polished_andesite")
for x, z in edge(rect(7, 7, 31, 25)):
    d.set(x, UPPER - 1, z, STEEL)
POSTS = [(7, 7), (31, 7), (7, 25), (31, 25), (19, 25), (7, 16), (31, 15), (14, 25), (25, 25)]
for x, z in POSTS:
    d.box(x, DECK + 1, z, x, UPPER - 1, z, RED)
for x, z in rect(15, 19, 23, 24):                                   # The grating over the wells: every one has its own hatch
    d.set(x, UPPER, z, GRATE)
for x in (11, 19, 27):
    for z in (17, 24):
        d.set(x, UPPER - 1, z, LAMP)

# ------------------------------------------------------------------------------------------------ Deck 18

for x, z in WELLS:
    d.set(x, DECK, z, STEEL)
    d.set(x, DECK + 1, z, STEEL)
    d.set(x, DECK + 2, z, RED if (x, z) != (19, 20) else WHITE)
    d.set(x, DECK + 3, z, "polished_blackstone_wall")
    side = -1 if z == 20 else 1
    d.set(x, DECK + 2, z + side, flap("iron", "north" if side < 0 else "south"))
    d.set(x - 1, DECK + 1, z, "lightning_rod[facing=west]")
    d.set(x + 1, DECK + 1, z, "lever[face=wall,facing=east,powered=false]")
for x in (16, 19, 22):                                              # From every well a pipe to the collector between them
    d.set(x, DECK + 1, 21, f"{PIPE}[axis=z]")
    d.set(x, DECK + 1, 22, f"{PIPE}[axis=z]")

# Workshop, north-west, and the generators beside it
def house(x1, z1, x2, z2, y, high, wall=WHITE, stripe=RED, pane=PANE, windows=()):
    """A cabin of steel panels with a stripe, and posts at its corners."""
    d.walls(x1, y + 1, z1, x2, y + high, z2, lambda x, h, z: GREY if h == y + 1 else stripe if h == y + high else wall)
    d.clear(x1 + 1, y + 1, z1 + 1, x2 - 1, y + high, z2 - 1)
    for x, z in windows:
        d.set(x, y + 2, z, pane)
        d.set(x, y + 3, z, pane)


house(8, 8, 19, 15, DECK, 5, PALE, PALE, windows=[(10, 8), (11, 8), (14, 8), (15, 8), (8, 11), (8, 12), (17, 15), (16, 15)])
house(20, 8, 30, 15, DECK, 5, PALE, PALE, pane=BARS, windows=[(23, 8), (24, 8), (27, 8), (28, 8), (30, 11), (30, 12)])
d.box(9, DECK, 9, 18, DECK, 14, lambda x, y, z: "light_gray_terracotta" if (x + z) % 2 else "gray_terracotta")
d.box(21, DECK, 9, 29, DECK, 14, lambda x, y, z: "gray_terracotta" if z in (9, 14) else "polished_deepslate")
d.door(12, DECK + 1, 15, "north", "spruce")
d.door(13, DECK + 1, 15, "north", "spruce", hinge="right")
d.door(26, DECK + 1, 15, "north", "spruce", open=True)
d.clear(20, DECK + 1, 12, 20, DECK + 2, 12)                         # A way through between them
d.set(20, DECK + 3, 12, WHITE)
for x in (11, 16):
    d.set(x, UPPER - 1, 12, LAMP)
for x in (23, 27):
    d.set(x, UPPER - 1, 12, LAMP)
d.set(13, DECK + 3, 16, LAMP)
d.set(26, DECK + 3, 16, LAMP)
# ... benches along the north wall, tools, a model of a ship half done
d.box(9, DECK + 1, 9, 17, DECK + 1, 9, lambda x, y, z: {9: "smithing_table", 12: "crafting_table", 15: "cartography_table"}.get(x, stairs("spruce", "north", top=True)))
d.set(10, DECK + 2, 9, "grindstone[face=floor,facing=south]")
d.set(13, DECK + 2, 9, "chipped_anvil[facing=east]")
d.set(17, DECK + 2, 9, "spruce_slab[type=bottom]")
d.set(16, DECK + 2, 9, "birch_fence")
d.set(18, DECK + 1, 9, "barrel[facing=up]")
d.set(18, DECK + 2, 9, "barrel[facing=south]")
d.box(18, DECK + 1, 13, 18, DECK + 2, 14, lambda x, y, z: "barrel[facing=west]")
d.set(18, DECK + 3, 13, "red_carpet")
d.set(18, DECK + 3, 14, SIGN)
d.loot(18, DECK + 1, 10, "tools", "west")
d.box(9, DECK + 1, 14, 9, DECK + 3, 14, "iron_bars")
d.set(10, DECK + 1, 14, "cauldron")
d.set(9, DECK + 1, 12, "stonecutter[facing=east]")
chair(d, 12, DECK + 1, 10, "north")
for z in (9, 10):                                                   # Helmets on their hooks would hang here: jackets do
    d.set(9, DECK + 3, z, flap("spruce", "east"))
# ... two generators and a switchboard
for x in (22, 26):
    d.box(x, DECK + 1, 10, x + 2, DECK + 2, 12, lambda X, y, z: RED if z != 11 or y == DECK + 1 else GREY)
    d.set(x + 1, DECK + 3, 11, f"{PIPE}[axis=y]")
    d.set(x + 1, DECK + 4, 11, f"{PIPE}[axis=y]")
    d.set(x, DECK + 3, 10, LID)
    d.set(x + 2, DECK + 3, 10, LID)
    d.set(x + 1, DECK + 2, 13, "lever[face=wall,facing=south,powered=false]")
    d.set(x, DECK + 2, 13, button("south"))
d.box(29, DECK + 1, 9, 29, DECK + 3, 10, lambda x, y, z: "observer[facing=west]" if y == DECK + 2 else PALE)
d.set(21, DECK + 1, 14, "barrel[facing=up]")
d.set(22, DECK + 1, 14, "barrel[facing=up]")
d.set(29, DECK + 1, 14, "water_cauldron[level=3]")

# The way down to the catwalk, and its railing
d.flight(25, MID + 1, 14, "south", 10, 2, "polished_deepslate", "polished_deepslate")
hole = rect(24, 19, 25, 23)
for x, z in rect(23, 18, 26, 23) - hole:
    if d.get(x, DECK + 1, z) is None:
        d.set(x, DECK + 1, z, BARS)
d.flight(29, DECK + 1, 28, "north", 6, 2, "polished_deepslate", "polished_deepslate")
rail(d, lower, DECK, gaps=[(6, 18), (6, 19), (6, 20), (C, 32), (32, 18), (32, 19), (18, 33), (20, 33)])

# What lies about on the lower deck: loads from the ship, drums, a rack of tools for the wells
crate(d, 13, DECK + 1, 29)
crate(d, 13, DECK + 1, 27, 2)
crate(d, 23, DECK + 1, 30)
box_crate(d, 24, DECK + 1, 26)
for x, z in ((27, 31), (28, 31), (27, 30), (31, 18), (31, 17)):
    d.set(x, DECK + 1, z, "barrel[facing=up]")
d.set(27, DECK + 2, 31, "barrel[facing=up]")
d.set(31, DECK + 1, 25, "cauldron")
d.loot(7, DECK + 1, 23, "warehouse", "east")
d.set(7, DECK + 1, 24, "barrel[facing=east]")
d.set(7, DECK + 2, 23, "barrel[facing=east]")
for x, z in ((15, 31), (21, 31)):                                   # Rope and life rings beside the ladder
    d.set(x, DECK + 1, z, "hay_block[axis=x]" if x == 15 else "red_wool")
for z in (21, 28):
    d.set(32, DECK + 1, z, SIGN)
d.set(6, DECK + 1, 22, SIGN)

# ------------------------------------------------------------------------------------------------ The lifeboat, hung over the sea: one can get in

ORANGE = "orange_concrete"
BX, BZ1, BZ2 = 35, 13, 24
for z in range(BZ1, BZ2 + 1):
    end = min(z - BZ1, BZ2 - z)
    half = (0, 1, 2)[min(end, 2)]
    for x in range(BX - half, BX + half + 1):
        skin = abs(x - BX) == half or end < 2
        for y in range(18, 23):
            if y == 18:
                if abs(x - BX) < half:
                    d.set(x, y, z, ORANGE)
            elif y in (19, 22):
                d.set(x, y, z, ORANGE)
            elif skin:
                d.set(x, y, z, WHITE if y == 20 else ORANGE)
            else:
                d.clear(x, y, z, x, y, z)
for z in (16, 21):
    d.set(37, 21, z, PANE)
    d.set(33, 21, z, PANE)
d.box(34, 23, 20, 36, 23, 22, ORANGE)
d.box(34, 23, 20, 36, 23, 20, PANE)
d.clear(33, 20, 18, 33, 21, 19)
d.set(33, 22, 18, ORANGE)
for z in (15, 16, 17, 20, 21, 22):
    d.set(36, 20, z, stairs("birch", "east"))
for z in (15, 16, 21, 22):
    d.set(34, 20, z, stairs("birch", "west"))
d.loot(35, 20, 15, "medical", "south")
d.set(35, 20, 22, "lectern[facing=north]")
d.set(35, 21, 14, LAMP)
for z in (15, 22):                                                  # Davits on the upper deck
    d.box(31, UPPER + 1, z, 31, UPPER + 3, z, RED)
    d.box(31, UPPER + 4, z, 35, UPPER + 4, z, RED)
    d.set(32, UPPER + 3, z, stairs("polished_blackstone", "west", top=True))
    d.box(35, 24 if z == 22 else 23, z, 35, UPPER + 3, z, chain())

# ------------------------------------------------------------------------------------------------ The crane, on the south-west leg

PX, PZ, SLEW = 9, 29, 33
d.cylinder(PX, DECK + 1, PZ, 2.3, SLEW - 1, WHITE)
for y in (DECK + 1, 25, 31, 32):
    d.cylinder(PX, y, PZ, 2.3, y, RED if y != 32 else GREY)
base = rect(3, 25, 14, 33)
for x, z in base:
    d.set(x, SLEW, z, STEEL if (x, z) in edge(base) else GRATE if z in (26, 32) else GREY)
d.cylinder(PX, SLEW, PZ, 3, SLEW, GREY)
ladder(d, PX, DECK + 1, SLEW, PZ - 3, "north")
d.set(PX, UPPER, 27, WHITE)
d.walls(4, SLEW + 1, 27, 12, SLEW + 5, 32, RED)
d.clear(5, SLEW + 1, 28, 11, SLEW + 5, 31)
d.box(4, SLEW + 6, 27, 12, SLEW + 6, 32, GREY)
for x in range(4, 13):
    d.set(x, SLEW + 6, 26, slab("polished_blackstone", top=True))
    d.set(x, SLEW + 6, 33, slab("polished_blackstone", top=True))
d.box(2, SLEW, 28, 3, SLEW + 3, 31, GREY)                           # Counterweight
d.box(2, SLEW + 3, 28, 3, SLEW + 3, 31, WHITE)
ring(lambda a, y, b: d.set(a, y, 32, b), 6, SLEW + 1, WHITE)
for z in (29, 30):
    d.set(4, SLEW + 4, z, BARS)
d.door(11, SLEW + 1, 27, "south", "spruce", open=True)
d.clear(12, SLEW + 1, 29, 12, SLEW + 2, 29)
d.set(13, SLEW + 4, 29, LAMP)
d.set(8, SLEW + 4, 26, LAMP)
for x in (6, 8):                                                    # Two winches
    d.box(x, SLEW + 1, 29, x, SLEW + 1, 30, "polished_basalt[axis=z]")
    d.set(x, SLEW + 1, 28, STEEL)
    d.set(x, SLEW + 1, 31, STEEL)
    d.set(x, SLEW + 2, 30, chain("z"))
    d.set(x, SLEW + 2, 29, chain("z"))
d.loot(5, SLEW + 1, 28, "tools", "south")
d.box(12, SLEW + 1, 31, 15, SLEW + 4, 34, lambda x, y, z: WHITE if y in (SLEW + 1, SLEW + 4) or (x, z) in ((12, 34), (12, 31)) else PANE if x in (12, 15) or z in (31, 34) else None)
d.box(12, SLEW, 31, 15, SLEW, 34, GREY)
d.clear(13, SLEW + 1, 32, 14, SLEW + 3, 33)
d.clear(12, SLEW + 1, 32, 12, SLEW + 2, 32)
chair(d, 13, SLEW + 1, 33, "east", "mangrove")
d.set(14, SLEW + 1, 33, "lectern[facing=west]")
d.set(14, SLEW + 1, 32, "lever[face=floor,facing=east,powered=false]")
d.set(13, SLEW + 4, 32, LAMP)
d.clear(11, SLEW + 1, 32, 11, SLEW + 2, 32)                         # From the winches over the gallery into the cab


def boom(x):
    return SLEW + round((x - 13) * 11 / 23)


for x in range(13, 37):
    h = boom(x)
    for z in (28, 30):
        d.set(x, h, z, RED)
        d.set(x, h + 2, z, RED if (x // 4) % 2 else WHITE)
        d.set(x, h + 1, z, RED if x % 4 == 1 else BARS)
    d.set(x, h, 29, GRATE)
TIP = boom(36)
for z in (28, 29, 30):
    d.set(37, TIP, z, RED)
    d.set(37, TIP + 1, z, RED if z != 29 else STEEL)
d.set(37, TIP + 2, 29, LAMP)
d.loot(36, TIP + 1, 29, "treasure", "west")
d.box(37, 25, 29, 37, TIP - 1, 29, chain())
d.box(37, 23, 29, 37, 24, 29, STEEL)
d.set(37, 22, 29, "polished_blackstone_wall")
for z in (28, 30):                                                  # The A-frame and the stays
    d.line(11, SLEW + 7, z, 8, 45, z, RED)
    d.line(5, SLEW + 7, z, 8, 45, z, RED)
d.box(8, 45, 28, 8, 45, 30, RED)
d.set(8, 46, 29, LAMP)
d.box(8, 42, 29, 8, 42, 29, RED)
for x in range(9, 37):
    d.set(x, 45 + round((x - 9) / 27), 29, chain("x"))
d.box(37, TIP + 3, 29, 37, 46, 29, chain()) if TIP + 3 <= 46 else None

# ------------------------------------------------------------------------------------------------ The hut on the upper deck

HX1, HZ1, HX2, HZ2 = 7, 7, 26, 18
port = [(7, 9), (7, 12), (7, 15), (16, 7), (21, 7), (22, 7), (26, 10), (26, 9), (16, 18), (17, 18), (18, 18), (24, 18), (26, 15), (26, 14), (11, 7)]
house(HX1, HZ1, HX2, HZ2, UPPER, 4, windows=port)
d.box(7, UPPER + 3, 9, 7, UPPER + 3, 9, WHITE)
for z in (9, 12, 15):
    d.set(7, UPPER + 3, z, WHITE)
d.set(11, UPPER + 2, 7, WHITE)
FLOOR = UPPER
d.box(8, FLOOR, 8, 13, FLOOR, 17, "spruce_planks")
d.box(15, FLOOR, 13, 25, FLOOR, 17, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "light_gray_terracotta")
d.box(15, FLOOR, 8, 18, FLOOR, 11, lambda x, y, z: "cyan_terracotta" if (x + z) % 2 else "prismarine_bricks")
d.box(20, FLOOR, 8, 25, FLOOR, 11, "dark_oak_planks")
d.box(14, UPPER + 1, 8, 14, UPPER + 4, 17, "birch_planks")
d.box(15, UPPER + 1, 12, 25, UPPER + 4, 12, "birch_planks")
d.box(19, UPPER + 1, 8, 19, UPPER + 4, 11, "birch_planks")
for x, z in rect(6, 6, 27, 19):
    d.set(x, ROOF, z, RED if (x, z) in edge(rect(6, 6, 27, 19)) else "light_gray_concrete" if (x % 5 and z % 5) else "smooth_stone")
d.door(21, UPPER + 1, 18, "north", "spruce", open=True)
d.door(11, UPPER + 1, 18, "north", "spruce")
d.door(14, UPPER + 1, 14, "west", "birch")
d.door(17, UPPER + 1, 12, "north", "birch")
d.door(22, UPPER + 1, 12, "north", "birch", open=True)
for x, z in ((21, 19), (11, 19)):
    d.set(x, UPPER + 4, z, LAMP)
for x, z in ((11, 10), (11, 15), (17, 15), (21, 15), (17, 9), (22, 9), (24, 15)):
    d.set(x, UPPER + 4, z, LAMP)

# Six bunks. Five are made; the one under the window in the corner has become a home
for n, z in enumerate((16, 13, 10)):
    bunk(d, 8, UPPER + 1, z, "north", (("white", "light_blue"), ("white", "white"), ("red", "lime"))[n])
for z in (11, 14, 17):
    d.box(8, UPPER + 1, z, 8, UPPER + 4, z, "spruce_planks")
    d.box(9, UPPER + 1, z, 9, UPPER + 2, z, "ladder[facing=east]") if z != 17 else None
d.box(8, UPPER + 1, 17, 8, UPPER + 4, 17, "spruce_planks")
d.box(9, UPPER + 1, 17, 9, UPPER + 2, 17, "ladder[facing=east]")
d.set(8, UPPER + 1, 8, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]")
d.set(8, UPPER + 2, 8, "potted_poppy")
d.set(9, UPPER + 1, 8, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=false]")
d.set(9, UPPER + 2, 8, "candle[candles=3,lit=false]")
d.loot(10, UPPER + 1, 8, "home", "south")
d.box(9, UPPER + 1, 9, 10, UPPER + 1, 10, "red_carpet")
for y in (UPPER + 2, UPPER + 3):                                    # Marks on the wall beside it, one for every tour
    d.set(9, y + 1, 8, button("south", "birch")) if y == UPPER + 3 else None
    d.set(10, y + (0 if y > UPPER + 2 else 1) - 0, 8, button("south", "birch")) if y == UPPER + 2 else None
for z in (8, 9, 10, 12, 16, 17):                                    # Lockers along the other wall
    d.box(13, UPPER + 1, z, 13, UPPER + 2, z, lambda x, y, z: RED if z % 2 else PALE)
    d.set(12, UPPER + 2, z, flap("iron", "west")) if z in (8, 12, 17) else None
d.set(13, UPPER + 3, 9, "red_wool")
d.set(13, UPPER + 3, 16, "barrel[facing=west]")
d.set(13, UPPER + 1, 15, stairs("birch", "east"))

# Wash room
d.set(15, UPPER + 1, 8, "water_cauldron[level=2]")
d.set(15, UPPER + 3, 8, "tripwire_hook[facing=south]")
d.set(15, UPPER + 1, 9, "white_carpet")
d.set(16, UPPER + 1, 8, "smooth_quartz")
d.set(17, UPPER + 1, 8, "cauldron")
d.set(18, UPPER + 1, 8, stairs("smooth_quartz", "north"))
d.set(18, UPPER + 1, 10, "smooth_quartz")
d.set(18, UPPER + 2, 10, "red_carpet")

# Radio room, its windows to the north and east
d.box(21, UPPER + 1, 8, 25, UPPER + 1, 8, stairs("dark_oak", "north", top=True))
d.set(20, UPPER + 1, 8, "jukebox")
d.box(20, UPPER + 2, 8, 20, UPPER + 3, 8, "note_block")
d.set(24, UPPER + 2, 8, "observer[facing=south]")
d.set(25, UPPER + 2, 8, "lightning_rod[facing=up]")
d.set(21, UPPER + 2, 8, "lever[face=floor,facing=north,powered=false]")
d.set(22, UPPER + 2, 8, "light_weighted_pressure_plate")
chair(d, 22, UPPER + 1, 9, "north", "mangrove")
d.box(25, UPPER + 1, 11, 25, UPPER + 2, 11, "bookshelf")
d.loot(25, UPPER + 1, 10, "office", "west")
d.set(20, UPPER + 1, 11, "cartography_table")

# Galley in the east end, mess in the middle
d.set(25, UPPER + 1, 13, "barrel[facing=west]")
d.set(25, UPPER + 2, 13, "barrel[facing=west]")
d.set(25, UPPER + 1, 14, "smoker[facing=west,lit=false]")
d.set(25, UPPER + 1, 15, "water_cauldron[level=1]")
d.set(25, UPPER + 1, 16, "furnace[facing=west,lit=false]")
d.loot(25, UPPER + 1, 17, "kitchen", "west")
d.set(24, UPPER + 1, 17, "smooth_stone")
d.set(23, UPPER + 1, 17, "smooth_stone")
d.set(23, UPPER + 2, 17, "potted_red_mushroom")
d.set(24, UPPER + 2, 17, "cake[bites=3]")
d.box(16, UPPER + 1, 16, 18, UPPER + 1, 16, slab("spruce", top=True))
d.set(16, UPPER + 2, 16, "potted_poppy")
d.set(17, UPPER + 2, 16, "light_weighted_pressure_plate")
d.set(18, UPPER + 2, 16, chip("birch"))
for x in (16, 17, 18):
    chair(d, x, UPPER + 1, 17, "north")
    if x != 17:
        chair(d, x, UPPER + 1, 15, "south", "birch")
d.set(15, UPPER + 1, 13, "bookshelf")
d.set(15, UPPER + 2, 13, "jukebox")
d.set(15, UPPER + 3, 16, SIGN)
d.set(19, UPPER + 1, 13, stairs("mangrove", "north"))
d.set(20, UPPER + 1, 13, stairs("mangrove", "north"))

# ------------------------------------------------------------------------------------------------ Upper deck outside

d.flight(28, UPPER + 1, 16, "north", 5, 2, "polished_deepslate", "polished_deepslate")
porch = rect(28, 9, 29, 11)
for x, z in porch:
    d.set(x, ROOF, z, RED)
d.box(29, UPPER + 1, 9, 29, ROOF - 1, 9, RED)
for z in range(12, 17):
    d.set(30, ROOF - (z - 12) + 1, z, BARS)
    d.set(30, ROOF - (z - 12), z, WHITE)
d.set(28, UPPER + 1, 10, "composter[level=3]")
rail(d, upper, UPPER, gaps=[(9, 26), (8, 26), (10, 26), (29, 26), (30, 26)])
for z in range(23, 27):
    for x in (28, 31):
        if d.get(x, UPPER + 1, z) is None:
            d.set(x, UPPER + 1, z, BARS)
crate(d, 12, UPPER + 1, 23)
crate(d, 12, UPPER + 1, 21, 2)
pipes(d, 7, UPPER + 1, 21, 4, 2, "z", posts=False)
d.set(25, UPPER + 1, 25, "barrel[facing=up]")
d.set(26, UPPER + 1, 25, "barrel[facing=up]")
d.set(19, UPPER + 1, 26, SIGN)
for x in (9, 16, 23):
    d.set(x, UPPER + 1, 26, WHITE) if x != 9 else None
    d.set(x, UPPER + 2, 26, LAMP) if x != 9 else None
for z in (10, 20):
    d.set(32, UPPER + 1, z, WHITE)
    d.set(32, UPPER + 2, z, LAMP)

# ------------------------------------------------------------------------------------------------ The roof, where the evenings were

roof = rect(6, 6, 27, 19) | porch
rail(d, roof, ROOF, gaps=[(28, 11), (29, 11)])
bed = rect(13, 8, 21, 12)
for x, z in bed:                                                    # The vegetable box: somebody had the soil brought out, crate by crate
    if (x, z) in edge(bed):
        d.set(x, ROOF + 1, z, "spruce_planks" if (x in (13, 21)) or z == 8 else "spruce_slab[type=top]")
    else:
        d.set(x, ROOF + 1, z, "farmland[moisture=7]" if z != 9 else "grass_block")
        d.set(x, ROOF + 2, z, {9: "poppy" if x % 2 else "oxeye_daisy", 10: "carrots[age=7]" if x < 18 else "potatoes[age=7]", 11: "beetroots[age=3]" if x < 17 else "wheat[age=6]"}[z])
for x in (13, 21):
    d.box(x, ROOF + 2, 8, x, ROOF + 3, 8, "spruce_fence")
d.box(13, ROOF + 4, 8, 21, ROOF + 4, 8, "spruce_fence")
for x in (15, 17, 18, 20):
    d.set(x, ROOF + 3, 8, "oak_leaves[persistent=true]")
    d.set(x, ROOF + 2, 8, "oak_leaves[persistent=true]")
d.set(22, ROOF + 1, 12, "water_cauldron[level=3]")
d.set(22, ROOF + 1, 11, "composter[level=6]")
d.loot(22, ROOF + 1, 8, "tools", "south")
# Deckchairs, side by side, under a parasol, looking at the sunset
for z, seat in ((14, "mangrove"), (16, "birch"), (18, "mangrove")):
    deckchair(d, 8, ROOF + 1, z, "west", seat, "birch" if seat == "mangrove" else "mangrove")
d.box(11, ROOF + 1, 15, 11, ROOF + 3, 15, "birch_fence")
for x in range(9, 14):
    for z in range(13, 18):
        k = max(abs(x - 11), abs(z - 15))
        if k < 2:
            d.set(x, ROOF + 4, z, "red_wool" if (x + z) % 2 else "white_wool")
table(d, 11, ROOF + 1, 17, "heavy_weighted_pressure_plate")
d.set(18, ROOF + 1, 18, "smoker[facing=north,lit=false]")           # A grill
d.set(17, ROOF + 1, 18, "barrel[facing=up]")
for x, z in ((15, 15), (17, 16)):
    d.set(x, ROOF + 1, z, "barrel[facing=up]" if x == 15 else "spruce_stairs[facing=west,half=bottom]")
# The water tank, and a washing line from it
d.cylinder(24, ROOF + 2, 16, 2.3, ROOF + 5, lambda x, y, z: RED if y == ROOF + 4 else WHITE)
d.cylinder(24, ROOF + 6, 16, 1.5, ROOF + 6, LID)
for x, z in ((23, 15), (25, 15), (23, 17), (25, 17)):
    d.set(x, ROOF + 1, z, STEEL)
d.set(24, ROOF + 1, 16, f"{PIPE}[axis=y]")

# The mast
MX, MZ, NEST = 9, 9, 41
for y in range(ROOF + 1, NEST):
    paint = RED if (y - ROOF - 1) // 3 % 2 == 0 else WHITE
    for x in (MX - 1, MX + 1):
        for z in (MZ - 1, MZ + 1):
            d.set(x, y, z, paint)
    d.set(MX, y, MZ - 1, paint)
    if y % 3 == 0:
        for x in (MX - 1, MX + 1):
            d.set(x, y, MZ, paint)
        if y > ROOF + 3:
            d.set(MX, y, MZ + 1, paint)
ladder(d, MX, ROOF + 1, NEST, MZ, "south")
nest = rect(MX - 2, MZ - 2, MX + 2, MZ + 3)
for x, z in nest - {(MX, MZ)}:
    d.set(x, NEST, z, RED if (x, z) in edge(nest) else GRATE)
d.set(MX, NEST, MZ - 1, RED)
rail(d, nest, NEST)
d.box(MX, NEST + 1, MZ - 1, MX, 47, MZ - 1, lambda x, y, z: RED if y % 2 else WHITE)
d.set(MX, 48, MZ - 1, LAMP)
d.box(MX - 2, 45, MZ - 1, MX + 2, 45, MZ - 1, BARS)
d.set(MX, 45, MZ - 1, WHITE)
for x in (MX - 2, MX + 2):
    d.set(x, 46, MZ - 1, "lightning_rod[facing=up]")
d.set(MX + 2, NEST + 1, MZ + 2, "barrel[facing=up]")
d.set(MX - 1, NEST + 1, MZ + 2, "lectern[facing=north]")
# A dish, half way
for a, y, out in ((0, 36, 0), (-1, 36, 1), (1, 36, 1), (0, 35, 1), (0, 37, 1), (-1, 37, 1), (1, 37, 1), (-1, 35, 1), (1, 35, 1)):
    d.set(MX + 2 + out, y, MZ + a, WHITE)
d.set(MX + 3, 36, MZ, "lightning_rod[facing=east]")

d.save()
