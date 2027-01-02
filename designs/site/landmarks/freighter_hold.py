"""The freighter amidships: her two great holds. Z 45-89 of the whole ship, see freighter_kit.

  Hold one (Z 68-85)  empty but for some timber: a great opening burnt through her side, and a football pitch on the floor
  Hold two (Z 49-66)  still full of containers; a way leads through them, up over them and out into the open
  Deck 20             hatches, their covers folded up, and a crane that stopped with a container on its hook. One can walk up its jib
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from freighter_kit import *

d = Piece("freighter_hold", "Freighter, holds", 45)
d.lay()
stern_joint(d)
bow_joint(d)

HOLDS = ((49, 66), (68, 85))
for Z in (48, 67, 86):
    d.wall(10, 1, Z, 34, 19, Z, rusty if Z == 67 else bulkhead)
d.passages(48, 86)
for z1, z2 in HOLDS:
    d.room(12, 0, z1, 32, z2, rusty, 14)
    for Z in range(z1, z2 + 1):
        for y in range(1, 15):
            for x in range(11, 34):
                if (x, y, Z) not in d.plates:
                    d.clear(x, y, Z, x, y, Z)
        d.clear(14, 15, Z, 30, 19, Z)
        for x in (14, 30):                                          # A girder under the edge of the hatch
            d.set(x, 19, Z, "brown_concrete")
    for Z in range(z1 + 1, z2, 4):                                  # Ribs, with a knee under the passage
        for side in (-1, 1):
            for y in range(1, 15):
                x = d.side(side, y, Z) - side
                while (x, y, Z) in d.plates:
                    x -= side
                d.set(x, y, Z, rusty)
            edge = 11 if side < 0 else 33
            d.set(edge - side, 14, Z, rusty)
            d.set(edge - 2 * side, 14, Z, rusty)
            d.set(edge - side, 13, Z, rusty)
    for x in range(11, 34, 3):                                      # The bulkheads are corrugated
        for Z in (z1, z2):
            if x != 20:
                d.box(x, 1, Z, x, 14 if x in (11, 32) else 18, Z, lambda x, y, Z: rusty(x, y, Z) if hull(x, y, Z) else None)
# Doors at the bottom, one behind the other
for Z in (48, 67, 86):
    d.clear(19, 1, Z, 19, 2, Z)
    d.set(19, 3, Z, LAMP)
    for a in (-1, 1):
        d.box(19, 1, Z + a, 19, 3, Z + a, None)
d.door(19, 1, 67, "south", "iron", open=True)
d.set(18, 1, 67, STEEL)
d.set(18, 2, 67, STEEL)
d.set(20, 1, 67, STEEL)
d.set(20, 2, 67, STEEL)
# A balcony outside the hands' bunks, over each hold: one leans on the railing and looks at the cargo
for Z, a in ((48, 1), (86, -1)):
    d.clear(28, 11, Z, 28, 12, Z)
    d.box(26, 10, Z + a, 30, 10, Z + a, "waxed_cut_copper")
    d.box(26, 11, Z + a, 30, 14, Z + a, None)
    d.clear(26, 11, Z + a, 30, 14, Z + a)
    for x in range(26, 31):
        d.set(x, 11, Z + 2 * a, None)
    d.box(26, 10, Z + 2 * a, 30, 10, Z + 2 * a, "waxed_cut_copper")
    d.rail({(x, Z + b * a) for x in range(26, 31) for b in (0, 1, 2)} | {(x, Z) for x in (25, 31)}, 10, gaps={(x, Z) for x in range(25, 32)})
# Lockers there would stand in the way
for Z in (47, 87):
    d.clear(28, 11, Z, 28, 12, Z)

# ------------------------------------------------------------------------------------------------ Hatches

for (z1, z2), name in zip(HOLDS, "ab"):
    a, b = z1 + 1, z2 - 1                                           # The frame stands on these rows
    d.clear(15, 20, a + 1, 29, 20, b - 1)
    for x in range(14, 31):
        for Z in range(a, b + 1):
            if x in (14, 30) or Z in (a, b):
                d.box(x, 21, Z, x, 22, Z, lambda x, y, Z: pick(rust(x, y, Z, 71), "waxed_exposed_cut_copper", 0.5, "waxed_cut_copper", 0.64, "brown_terracotta"))
    # Covers, folded up like a hand of cards at the far end of each hatch
    for i, Z in enumerate((b - 1, b - 3) if name == "b" else (a + 1, a + 3)):
        for x in range(15, 30):
            for y in range(22, 28):
                d.set(x, y, Z, "waxed_exposed_copper" if y in (22, 27) or x in (15, 29) else pick(rust(x, y, Z, 51), "yellow_terracotta", 0.56, "waxed_exposed_copper", 0.64, "brown_terracotta"))
        if i == 0:
            for x in (17, 22, 27):
                d.set(x, 28, Z, "waxed_cut_copper")
                d.set(x, 28, Z + (-1 if name == "b" else 1), "waxed_cut_copper")
    # Ladders from the deck to the bottom, behind a lid
    x, Z, facing = (25, z2, "north") if name == "b" else (25, z1, "south")
d.ladder(17, 1, 20, 85, "north")
d.set(17, 21, 85, flap("iron", "north"))
d.ladder(17, 1, 20, 49, "south")
d.set(17, 21, 49, flap("iron", "south"))
for x, Z in ((17, 86), (17, 48)):
    d.box(x, 1, Z, x, 19, Z, bulkhead)
for (z1, z2) in HOLDS:                                              # Steps over the frame, to look down
    for x in (13, 31):
        for Z in (z1 + 7, z1 + 8):
            d.set(x, 21, Z, stairs("waxed_cut_copper", "east" if x == 13 else "west"))
for Z in range(49, 86, 6):
    for x in (13, 31):
        d.set(x, 14, Z, LAMP)

# ------------------------------------------------------------------------------------------------ Hold one: the opening in her side

def opening(y, Z):
    """Burnt by several people who did not quite agree."""
    left = 71 + (0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 3, 3, 4)[min(y, 13)]
    right = 81 - (0, 0, 0, 0, 0, 2, 2, 1, 1, 1, 3, 3, 3, 3)[min(y, 13)]
    return 1 <= y <= (13 if Z < 77 else 11) and left <= Z <= right


burnt = lambda x, y, Z: pick(grain(x, y, Z), "orange_terracotta", 0.5, "waxed_copper_block", 0.72, "black_terracotta")
for Z in range(69, 84):
    for y in range(1, 15):
        x = d.side(-1, y, Z)
        if opening(y, Z):
            d.cut(x, y, Z, x + 1, y, Z, lambda px, y, Z: (px, y, Z) in d.plates)
        elif any(opening(y + a, Z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) and (x, y, Z) in d.plates:
            d.blocks[x, y, Z] = burnt(x, y, Z)
for y in range(1, 15):                                              # Of the ribs in the opening one is left and one is cut off half way
    x = d.side(-1, y, 73) + 1
    if y < 9:
        for px in (x - 1, x, x + 1, x + 2):
            if px < 14:
                d.cut(px, y, 73, px, y, 73)
    elif opening(y, 73):
        d.set(11, y, 73, rusty)
    if opening(y, 77):
        for px in (x - 1, x, x + 1, x + 2):
            d.cut(px, y, 77, px, y, 77)
        d.set(x, y, 77, rusty)
d.set(11, 8, 73, burnt)
d.box(11, 9, 73, 11, 12, 73, rusty)
for y in range(1, 20):                                              # The next cuts: one goes round her, one frames the next plate
    for side in (-1, 1):
        if y % 3:
            d.plate(side, y, 59, "yellow_concrete")
for i in range(0, 13):
    if i % 3 != 2:
        d.plate(1, 2 + i, 71, "yellow_concrete")
        d.plate(1, 2 + i, 82, "yellow_concrete")
for Z in range(71, 83):
    if Z % 3:
        d.plate(1, 14, Z, "yellow_concrete")
for a in range(4):                                                  # ... and a small cross where the chain will hold it
    for b in (a, 3 - a):
        d.plate(1, 8 + a, 75 + b, "yellow_concrete")
# The pitch: a line round it, a circle, and a goal painted on each bulkhead
for x in range(14, 31):
    for Z in range(70, 84):
        if Z in (70, 83) or x in (14, 30) or Z == 76 and x != 22:
            d.set(x, 0, Z, "white_concrete")
for x, Z in ((20, 76), (24, 76), (20, 77), (24, 77), (21, 78), (22, 78), (23, 78), (21, 74), (22, 74), (23, 74), (20, 75), (24, 75)):
    d.set(x, 0, Z, "white_concrete")
d.set(22, 0, 76, "white_concrete")
for Z in (67, 86):
    face = Z
    for x in range(21, 28):
        for y in range(1, 5):
            if x in (21, 27) or y == 4:
                d.set(x, y, face, "white_concrete")
            for a in (1, -1):
                if 68 <= Z + a <= 85:
                    d.clear(x, y, Z + a, x, y, Z + a)
d.set(25, 1, 82, "white_wool")                                       # The ball
d.box(28, 1, 73, 28, 1, 79, None)
d.box(31, 1, 72, 31, 1, 80, slab("spruce"))                         # Seats of planks along the side
d.box(31, 1, 72, 31, 1, 72, "spruce_planks")
d.box(31, 1, 80, 31, 1, 80, "spruce_planks")
for Z, block in ((73, "orange_carpet"), (77, "red_carpet")):
    d.set(31, 1, Z, "spruce_planks")
    d.set(31, 2, Z, block)
d.set(31, 2, 75, None)
for i, y in enumerate((6, 7)):                                      # The score, in bolts
    for x in range(21, 21 + (5, 3)[i]):
        d.set(x, y, 68, button("south", "stone" if i else "polished_blackstone"))
# Timber that was never unloaded, in the corner
for h, (x1, x2) in enumerate(((27, 30), (27, 30), (28, 30), (29, 30))):
    d.box(x1, 1 + h, 68, x2, 1 + h, 71, log("stripped_spruce_log", "z")) if x1 > 27 else None
d.loot(13, 1, 84, "tools", "north")
d.set(14, 1, 84, drum())
d.set(14, 1, 85, drum("north"))
bottles(d, 15, 1, 69)
d.set(15, 1, 68, None)
for x, y, Z in ((13, 1, 79), (13, 1, 80)):                          # A plate that fell inwards
    d.set(x, y, Z, "waxed_weathered_copper")

# ------------------------------------------------------------------------------------------------ Hold two: containers

C = {"g": ("green_terracotta",), "b": ("cyan_terracotta",), "r": ("red_terracotta",), "w": ("white_concrete", "calcite"), "y": ("yellow_terracotta",),
     "o": ("orange_terracotta",), "t": ("waxed_oxidized_cut_copper", "waxed_oxidized_copper"), "l": ("light_blue_concrete",), "k": ("brown_concrete",)}
NEAR, FAR = 50, 59                                                  # The two bays, seven long, with a way across between them
# column, bay: colours from the bottom up; capitals can be walked into
STACKS = {(13, NEAR): "rbgk", (16, NEAR): "wOtyb", (21, NEAR): "GrWbo", (24, NEAR): "kgyrtw", (27, NEAR): "ybwg",
          (13, FAR): "kY", (16, FAR): "grB", (21, FAR): "twoRy", (24, FAR): "bkrgw", (27, FAR): "rLty"}
for (x, Z), stack in STACKS.items():
    for i, c in enumerate(stack):
        y = 1 + 3 * i
        if x == 13 and y > 11 or x == 27 and y > 17:
            continue
        # The lowest ones at the sides stand where her floor turns up
        container(d, x, y, Z, 7, *C[c.lower()], open={"n", "s"} if c.isupper() else None, trim=None)
        if not c.isupper():                                         # Doors, with their bars
            end, facing = (Z + 7, "south") if Z == NEAR else (Z - 1, "north")
            for h in (0, 1):
                if d.get(x + 1, y + h, end) is None:
                    d.set(x + 1, y + h, end, flap("iron", facing))
# The way up. 1: a ladder to the top of the two containers on the west side of the aisle, far bay
d.ladder(19, 1, 6, 63, "east")
#    ... into the open blue one on top of them, and through it
d.clear(18, 7, 63, 18, 8, 63)
# 2: from its north end over a plank to the ledge of the next stack, into the open copper one and up its far end
d.box(16, 6, 57, 18, 6, 58, "spruce_planks")
# 3: from there a ladder up the face of the near stack
d.ladder(17, 7, 15, 57, "south")
d.set(17, 6, 57, "spruce_planks")
d.set(17, 6, 58, "spruce_planks")
# 4: on top of it, a plank across the aisle, then up to the deck
d.box(19, 15, 53, 20, 15, 53, "spruce_planks")
d.ladder(25, 16, 18, 57, "south")
d.box(24, 15, 57, 26, 15, 57, "spruce_planks")
d.box(21, 15, 57, 23, 15, 57, "spruce_planks")
d.box(24, 15, 58, 26, 15, 58, "spruce_planks")
d.ladder(29, 16, 22, 57, "west", None)
d.box(27, 15, 57, 29, 15, 57, "spruce_planks")
d.box(27, 13, 57, 29, 13, 57, None)
d.set(30, 21, 57, "waxed_cut_copper")
# Inside them: somebody lived in the first one; shoes, all left; a hundred lamp shades
d.bed(22, 1, 54, "north", "brown")
d.set(22, 3, 52, None)
d.set(22, 1, 52, None)
d.clear(20, 1, 51, 21, 2, 51)
d.set(22, 1, 50, "orange_wool")
d.set(22, 2, 50, "brown_wool")
d.set(22, 1, 51, None)
d.set(22, 1, 56, "barrel[facing=up]")
d.set(22, 2, 56, "white_candle[candles=3,lit=false]")
d.set(22, 1, 52, "flower_pot")
for Z in range(FAR, FAR + 7):                                       # Yellow: nothing but small yellow things, up to the neck
    d.set(14, 4, Z, "yellow_wool" if Z < FAR + 5 else "yellow_carpet")
    d.set(14, 5, Z, (None, "yellow_carpet", "yellow_wool", "yellow_carpet", "yellow_carpet", None, None)[Z - FAR])
d.set(14, 4, FAR, "yellow_carpet")
d.ladder(14, 1, 3, FAR - 1, "north")
d.loot(17, 7, 65, "warehouse", "north")
d.set(17, 7, 61, None)
for Z in (60, 61):
    d.set(17, 9, Z, C["b"][0])
d.loot(17, 4, 50, "shop", "south")
d.set(17, 4, 52, "bookshelf")
d.set(17, 5, 52, "bookshelf")
d.set(17, 4, 51, "crafting_table")
d.clear(18, 4, 55, 18, 5, 55)
d.clear(17, 4, 52, 17, 5, 51)
d.box(17, 4, 51, 17, 4, 52, "white_carpet")
d.set(16, 4, 53, C["o"][0])
# Lamps in the aisle
for Z in (52, 58, 63):
    d.set(30, 18, Z, LAMP)
    d.set(14, 18, Z, LAMP)

# ------------------------------------------------------------------------------------------------ The crane between the hatches

YELLOW = lambda x, y, Z: pick(rust(x, y, Z, 61), "yellow_terracotta", 0.52, "orange_terracotta", 0.62, "waxed_cut_copper", 0.7, "brown_terracotta")
d.box(21, 21, 66, 23, 32, 68, YELLOW)
d.clear(22, 21, 67, 22, 32, 67)
d.ladder(22, 21, 33, 67, "north")
d.clear(21, 21, 67, 21, 22, 67)
d.box(20, 33, 65, 24, 33, 69, YELLOW)
d.box(20, 34, 65, 24, 36, 69, YELLOW)
d.clear(21, 34, 66, 23, 36, 68)
d.set(22, 33, 67, "ladder[facing=north]")
d.box(21, 35, 65, 23, 35, 65, "glass")
d.box(20, 35, 66, 20, 35, 67, "glass")
d.box(24, 35, 66, 24, 35, 67, "glass")
d.box(20, 37, 65, 24, 37, 69, YELLOW)
d.set(22, 37, 67, LAMP)
d.set(21, 34, 66, "lever[face=floor,facing=north,powered=false]")
d.set(23, 34, 66, "flower_pot")
d.set(21, 34, 67, stairs("dark_oak", "south"))
d.loot(21, 34, 68, "tools", "north")
# A walk outside the cab, through a door in the east, and up on the jib
d.door(24, 34, 68, "west", "iron", open=True)
d.box(25, 33, 64, 25, 33, 69, "waxed_cut_copper")
d.box(20, 33, 64, 24, 33, 64, "waxed_cut_copper")
for Z in range(64, 70):
    d.set(25, 34, Z, None)
    d.clear(25, 34, Z, 25, 34, Z)
d.box(26, 33, 64, 26, 33, 69, "waxed_cut_copper")
for Z in range(64, 70):
    d.set(26, 34, Z, BARS)
d.set(25, 34, 69, BARS)
JIB = 14
for i in range(JIB + 1):                                            # It climbs one for one: two beams, a tread between them
    Z, y = 64 - i, 33 + i
    for x in (20, 24):
        d.set(x, y, Z, YELLOW)
        d.set(x, y + 1, Z, YELLOW if i % 2 == 0 and 0 < i < JIB else BARS) if i else None
    if i:
        for x in (21, 22, 23):
            d.set(x, y, Z, stairs("waxed_exposed_cut_copper", "north"))
d.box(20, 33 + JIB, 64 - JIB - 1, 24, 33 + JIB, 64 - JIB - 1, YELLOW)
for x in (21, 22, 23):
    d.set(x, 34 + JIB, 64 - JIB - 1, BARS)
d.set(20, 34 + JIB, 64 - JIB - 1, LAMP)
d.set(24, 34 + JIB, 64 - JIB - 1, LAMP)
d.set(20, 42, 56, LAMP)
d.set(24, 42, 56, LAMP)
for x in (20, 24):
    d.box(x, 38, 67, x, 42, 67, YELLOW)
    d.set(x, 43, 67, LAMP)
d.box(21, 41, 67, 23, 41, 67, "waxed_cut_copper")
HY = 27                                                             # What hangs on the hook, turned a little too far over the edge
d.box(22, HY + 4, 52, 22, 44, 52, chain())
d.set(22, 45, 52, None)
for y in range(HY + 4, 47):
    if d.get(22, y, 52) is None:
        d.set(22, y, 52, chain())
container(d, 21, HY, 49, 7, *C["l"])
d.set(22, HY + 3, 52, STEEL)
for Z in (50, 51, 53, 54):
    d.set(22, HY + 3, Z, chain("z"))
d.set(22, HY, 48, flap("iron", "north"))
d.set(22, HY + 1, 48, flap("iron", "north"))

# ------------------------------------------------------------------------------------------------ Deck

d.deck_rails(45, 89, gaps={(34, 78)})
d.box(33, 21, 45, 33, 21, 89, log(PIPE, "z"))
d.set(33, 21, 78, slab("waxed_cut_copper"))
for Z in (47, 55, 63, 71, 79, 87):
    d.set(33, 20, Z, STEEL)
# The stairs come up inside a small house of their own, one at each end
for lane, out in ((47, 1), (87, -1)):
    d.box(20, 21, lane, 24, 21, lane, None)
    for Z in (lane - 1, lane + 1):
        for x in range(20, 25):
            if d.get(x, 21, Z) is None:
                d.set(x, 21, Z, BARS)
    d.set(19, 21, lane, BARS)
for x, Z in ((12, 52), (12, 65), (12, 84), (31, 66), (31, 47)):     # Ventilators
    d.box(x, 21, Z, x, 22, Z, "smooth_quartz")
    d.set(x, 23, Z, stairs("smooth_quartz", "north"))
d.box(11, 21, 67, 12, 21, 68, "spruce_planks")
d.set(11, 22, 67, "packed_mud")
d.set(29, 21, 67, "spruce_planks")
d.set(29, 21, 66, drum())
d.set(29, 21, 68, drum("west"))

# ------------------------------------------------------------------------------------------------ Her side and the beach

for y in range(1, 4):                                               # Timber under the turn of her bilge, and a ladder up from it
    for Z in (50, 64, 78):
        for x in (9, 10, 11, 12, 32, 33, 34, 35):
            if not hull(x, y, Z) and not (Z == 78 and (x < 15 or x > 34)) and (x > 9 or y < 3):
                d.set(x, y, Z, log("stripped_spruce_log", "x" if y % 2 else "z"))
for y in range(1, 4):
    d.set(34, y, 78, log("stripped_spruce_log"))
d.ladder(35, 1, 20, 78, "east")
d.box(34, 22, 77, 34, 22, 77, None)
# Two ropes with tyres over her side
for Z in (54, 69):
    d.box(35, 9, Z, 35, 20, Z, chain())
    d.box(35, 7, Z, 35, 8, Z, "black_wool")
# West: the scrap road to the opening, plates sorted in heaps
for x in range(0, 15):
    for Z in range(73, 80):
        if not hull(x, 0, Z) and (x + Z * 3) % 7 and grain(x, Z, 9) > 0.1:
            d.set(x, 0, Z, pick(noise(x / 3, Z / 2.5, 0, 9), "gray_concrete", 0.4, "brown_concrete", 0.52, "waxed_cut_copper", 0.66, "brown_terracotta"))
d.mark(0, 1, 76, "road", "west")
plates_on_sand(d, 1, 82, 7, 88, 5)
plates_on_sand(d, 1, 64, 6, 70, 3, 1)
d.box(3, 4, 66, 4, 4, 67, None)
for i in range(7):                                                  # Ribs they have cut out, in a row
    d.box(2 + i, 1, 52, 2 + i, 1, 58, rusty) if i % 2 == 0 else None
bottles(d, 7, 1, 71)
bottles(d, 7, 1, 69)
d.set(6, 1, 72, drum())
# A winch on a sledge holds the plate that was cut last
d.box(3, 1, 60, 5, 1, 62, "spruce_planks")
d.set(4, 2, 61, "gray_concrete")
d.set(3, 2, 61, "black_terracotta")
d.set(5, 2, 61, "black_terracotta")
d.set(4, 2, 62, "lever[face=floor,facing=north,powered=false]")
# East: a boat's bell as a gong, benches, the water butt
d.box(38, 1, 74, 38, 1, 77, slab("spruce"))
d.set(38, 1, 79, "water_cauldron[level=3]")
d.set(39, 1, 79, drum())
plates_on_sand(d, 37, 56, 43, 62, 4, 2)
plates_on_sand(d, 38, 83, 42, 88, 2, 3)

d.save()
