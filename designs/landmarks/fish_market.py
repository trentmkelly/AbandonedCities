"""A fish market under an upturned ship: her bow hangs over the door, her keel is the ridge, and you walk in through a whale's jaws.

  Middle   the auction floor below the ribs, with its clock and benches; the net loft above it, all the way into the bow
  West     the basin, the slip, and a trawler that was nearly finished
  East     the ice house, the smokehouse with its louvred stack, and the frying kiosk
  Above    a hatch to the keel, which can be walked from end to end

Things to find: what they caught last and put on ice, the captain's cabin in the bow, the hold of the trawler, the keel.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, ORDER, opposite, stairs, slab, log

d = Design("fish_market", "Fish market")

M = 17.5
EAVES, KEEL, STERN, BOW = 6, 18, 5, 34
PANE, LAMP, WHITE = "glass_pane", "redstone_lamp", "white_concrete"
NET = "waxed_oxidized_copper_grate"
LOFT = 10


# ---------------------------------------------------------------- helpers

def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def chair(x, y, z, looks, material="wood"):
    d.set(x, y, z, stairs(material, opposite(looks)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def barrel(x, y, z, facing="up"):
    d.set(x, y, z, f"barrel[facing={facing}]")


def candle(x, y, z, colour="", n=1):
    d.set(x, y, z, f"{colour + '_' if colour else ''}candle[candles={n},lit=false]")


def empty(x, y, z):
    return d.get(x, y, z) in (None, "air")


def hang(x, y, z, limit=30):
    top = y
    while top < limit and empty(x, top, z):
        top += 1
    for each in range(y, top):
        d.set(x, each, z, "iron_chain[axis=y]")


# ---------------------------------------------------------------- the hull

def half_width(y, z):
    """How far the ship reaches to either side here; 0 where there is none of her."""
    t = (y - EAVES) / (KEEL - EAVES)
    if not 0 <= t <= 1 or z < STERN:
        return 0
    bow = BOW + 0.4 - 7.5 * t ** 2.4
    u = (z - STERN) / (bow - STERN)
    if u > 1:
        return 0
    plan = 0.84 + 0.16 * math.sin(min(1, u / 0.38) * math.pi / 2) if u < 0.45 else math.sqrt(max(0, 1 - ((u - 0.45) / 0.55) ** 2.3))
    return 9.4 * plan * (1 - t ** 1.75) ** 0.72


def aboard(x, y, z):
    return abs(x - M) < half_width(y, z)


# ---------------------------------------------------------------- the ground

d.box(0, 0, 0, 35, 0, 35, "cobbles")
d.box(8, 0, 26, 27, 0, 35, "paving")
d.box(0, 0, 33, 35, 0, 35, "paving")
for x in range(8, 28):
    for z in range(5, 28):
        if abs(x - M) < half_width(EAVES, z) - 0.6:
            wet = (x - 9) % 8 in (3,) and 8 < z < 26
            d.set(x, 0, z, "paving_2" if wet or x in (17, 18) else "paving")

# ---------------------------------------------------------------- walls below the gunwale

HALL_SOUTH = 27


def skirt(x, z):
    return abs(x - M) < half_width(EAVES, z) - 1.0 and STERN + 1 <= z <= HALL_SOUTH


for x in range(6, 30):
    for z in range(STERN, HALL_SOUTH + 1):
        if skirt(x, z) and not all(skirt(x + a, z + b) for a, b in SIDES.values()):
            post = z % 4 == 1 or z in (STERN + 1, HALL_SOUTH)
            d.box(x, 1, z, x, 5, z, "accent" if post else "wall")
            d.set(x, 1, z, "foundation")
            if post and x not in range(11, 25):                      # Knees, like the timbers of the ship going on to the ground
                s = -1 if x < M else 1
                d.box(x + s, 1, z, x + s, 5, z, "trim_wall"); d.set(x + s, 1, z, "foundation")
                d.set(x + s, 5, z, stairs("trim", "east" if s < 0 else "west", top=True))
for z in range(STERN + 1, HALL_SOUTH):                               # West: open to the slip. East: windows
    for x in range(6, 30):
        if d.get(x, 3, z) == "wall":
            if x < 12:
                if 13 < z < 25:
                    d.box(x, 1, z, x, 4, z, "air")
                    d.set(x, 5, z, "trim")
                else:
                    d.box(x, 3, z, x, 4, z, PANE)
            elif x > 23:
                d.box(x, 3, z, x, 4, z, PANE)

# ---------------------------------------------------------------- the ship herself

for y in range(EAVES, KEEL + 1):
    for x in range(5, 31):
        for z in range(STERN, 36):
            if not aboard(x, y, z):
                continue
            skin = not all(aboard(x + a, y, z + b) for a, b in SIDES.values()) or not aboard(x, y + 1, z)
            if not skin:
                continue
            d.set(x, y, z, "trim" if y == EAVES else "wood" if y < EAVES + 4 else "accent" if y == EAVES + 4 else "roof")
for y in range(EAVES, KEEL + 1):                                     # Stem and keel, proud of the planking
    ends = [z for z in range(STERN, 37) if half_width(y, z) >= 0.5]
    if ends:
        z = max(ends) + 1
        if z < 36:
            d.box(17, y, z, 18, y, z, "trim")
for z in range(STERN - 1, 36):
    tops = [y for y in range(EAVES, KEEL + 1) if d.get(17, y, z) is not None]
    if tops:
        d.box(17, max(tops) + 1, z, 18, max(tops) + 1, z, "trim_slab[type=bottom]" if z > STERN + 1 else "trim")
for x in range(5, 31):                                               # The gunwale: a rail that stands out all round
    for z in range(STERN - 1, 36):
        if not aboard(x, EAVES, z) and any(aboard(x + a, EAVES, z + b) for a, b in SIDES.values()) and empty(x, EAVES, z):
            s = [k for k, (a, b) in SIDES.items() if aboard(x + a, EAVES, z + b)][0]
            d.set(x, EAVES, z, stairs("trim", s, top=True))
for z in range(STERN + 1, HALL_SOUTH + 1):                           # Under the turn of the deck: a soffit over the walls
    for x in range(6, 30):
        if aboard(x, EAVES, z) and not skirt(x, z):
            d.set(x, EAVES, z, "trim")
for z in range(HALL_SOUTH + 1, 36):                                  # The deck of the porch, seen from below
    for x in range(6, 30):
        if aboard(x, EAVES, z):
            d.set(x, EAVES, z, "wood" if abs(x - M) < half_width(EAVES, z) - 1 else "trim")

# Ribs inside, every fourth frame; lights between them
def planking(x, y, z):
    return aboard(x, y, z) and not (aboard(x - 1, y, z) and aboard(x + 1, y, z) and aboard(x, y + 1, z))


for z in (8, 12, 16, 20, 24):
    for y in range(EAVES + 1, KEEL):
        for x in range(6, 30):
            if aboard(x, y, z) and empty(x, y, z) and (planking(x - 1, y, z) or planking(x + 1, y, z) or planking(x, y + 1, z)):
                d.set(x, y, z, log("wood_beam"))
for z in (10, 14, 18, 22):                                           # Skylights let into her sides
    for x in range(5, 31):
        for y in (12, 13):
            for a in (0, 1):
                if d.get(x, y, z - a) == "roof" and aboard(x, y, z - a):
                    d.set(x, y, z - a, "glass")
for z in (10, 14, 18, 22, 26):                                       # Round ports low down
    for x in range(5, 31):
        if d.get(x, 8, z) == "wood":
            d.set(x, 8, z, "glass")

# The transom: a stern full of windows, looking at the water
for y in range(EAVES + 1, KEEL + 1):
    for x in range(8, 28):
        if aboard(x, y, STERN) and all(aboard(x + a, y + b, STERN) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and y < KEEL - 1:
            d.set(x, y, STERN, "trim" if y == 10 or x in (14, 21) or y > 14 and x in (17, 18) else PANE)
d.clear(16, 1, STERN + 1, 19, 4, STERN + 1)
d.box(15, 4, STERN + 1, 20, 5, STERN + 1, "trim")
for x in (11, 12, 23, 24):
    d.box(x, 3, STERN + 1, x, 4, STERN + 1, PANE)

# ---------------------------------------------------------------- the front, under the bow

for x in range(9, 27):
    if skirt(x, HALL_SOUTH):
        d.box(x, 1, HALL_SOUTH, x, 5, HALL_SOUTH, "wall")
        d.set(x, 1, HALL_SOUTH, "foundation")
for a, b in ((12, 13), (22, 23)):
    d.box(a, 2, HALL_SOUTH, b, 4, HALL_SOUTH, PANE)
    d.box(a, 1, HALL_SOUTH + 1, b, 1, HALL_SOUTH + 1, slab("trim", top=True))
for x in (11, 14, 21, 24):
    d.box(x, 1, HALL_SOUTH + 1, x, 5, HALL_SOUTH + 1, "accent")
    d.set(x, 1, HALL_SOUTH + 1, "foundation")
d.box(15, 1, HALL_SOUTH, 20, 4, HALL_SOUTH, "trim")
d.box(16, 1, HALL_SOUTH, 19, 3, HALL_SOUTH, "air")
for x, hinge in ((16, "left"), (17, "right"), (18, "left"), (19, "right")):
    d.door(x, 1, HALL_SOUTH, "north", hinge=hinge, open=x in (17, 18))
    d.set(x, 3, HALL_SOUTH, PANE)
for at in [at for at, block in d.blocks.items() if block == "air" and at[1] > 0]:
    del d.blocks[at]
# The jaws of a whale make the gate
JAW = ((11, 1), (11, 2), (11, 3), (12, 4), (12, 5), (13, 6), (13, 7), (14, 8), (15, 9), (16, 10), (17, 10))
for x, y in JAW:
    for each, side in ((x, "west"), (35 - x, "east")):
        d.set(each, y, 35, "bone_block[axis=y]" if y < 9 else "bone_block[axis=x]")
        if y < 9 and empty(each, y + 1, 35) and (x, y + 1) not in JAW:
            d.set(each, y + 1, 35, f"quartz_stairs[facing={'east' if each < M else 'west'},half=bottom]")
for x in (11, 24):
    d.set(x, 1, 34, "bone_block[axis=z]")

# ---------------------------------------------------------------- rudder, screw and anchor: nobody shall take her for a roof

COPPER = "waxed_exposed_cut_copper"
d.box(17, EAVES + 1, STERN - 1, 18, KEEL + 1, STERN - 1, "trim")
d.box(17, KEEL + 2, 1, 18, KEEL + 2, STERN + 2, "trim")
d.box(17, 10, 1, 18, KEEL + 1, 2, "wood")
d.box(17, 9, 1, 18, 9, 2, "trim"); d.box(17, 14, 0, 18, KEEL + 1, 0, "wood"); d.box(17, KEEL + 2, 0, 18, KEEL + 2, 0, "trim")
d.box(17, 13, 3, 18, 14, 3, "waxed_copper_block")
for i in (1, 2, 3):                                                  # The screw: four blades at a slant
    for x, y in ((17 - i, 14 + i), (18 + i, 13 - i), (18 + i, 14 + i), (17 - i, 13 - i)):
        d.set(x, y, 3, COPPER)
        if i > 1:
            d.set(x + (1 if x < 17 else -1), y, 3, COPPER)
d.clear(28, 9, 28, 28, 10, 28)
for x, z in ((26, 29),):                                             # Her anchor hangs from the hawse
    d.box(x, 4, z, x, 7, z, "iron_chain[axis=y]")
    d.set(x, 3, z, "iron_block"); d.box(x - 1, 3, z, x + 1, 3, z, "iron_bars"); d.set(x, 3, z, "iron_block")
    d.box(x, 1, z, x, 2, z, "iron_block"); d.box(x, 1, z - 2, x, 1, z + 2, "iron_block")
    d.set(x, 2, z - 2, "iron_block"); d.set(x, 2, z + 2, "iron_block")
    d.set(x, 8, z, "wood") if empty(x, 8, z) else None
for x in range(5, 31):                                               # A patch of copper where she once hit something
    for y, z in ((13, 25), (13, 26), (14, 25), (14, 26), (15, 26)):
        if d.get(x, y, z) == "roof" and x > M:
            d.set(x, y, z, "waxed_weathered_cut_copper")

# ---------------------------------------------------------------- the net loft

for z in range(STERN + 1, 34):
    for x in range(8, 28):
        if aboard(x, LOFT, z) and empty(x, LOFT, z) or d.get(x, LOFT, z) == "wood_beam[axis=y]":
            if not (15 <= x <= 20 and 11 <= z <= 21):
                d.set(x, LOFT, z, "floor")
for z in range(11, 22):
    for x in (14, 21):
        d.set(x, LOFT + 1, z, "wood_fence")
for x in range(14, 22):
    d.set(x, LOFT + 1, 10, "wood_fence"); d.set(x, LOFT + 1, 22, "wood_fence")
for z in (12, 16, 20):                                               # Beams across the well, and posts under the loft
    d.box(15, LOFT, z, 20, LOFT, z, log("wood_beam", "x"))
for x in (13, 22):
    for z in (10, 16, 22) if x == 13 else (16, 22):
        d.box(x, 1, z, x, LOFT - 1, z, log("wood_beam"))
        d.set(x, 1, z, "foundation")
# The stairs up, along the east side
d.flight(23, 1, 25, "north", 10, 2)
for i in range(10):
    z = 25 - i
    if i < 9:
        d.set(22, 2 + i, z, "wood_fence")
        d.set(22, 1 + i, z, "wood_fence") if empty(22, 1 + i, z) else None
    for x in (23, 24):
        d.clear(x, LOFT + 1, z, x, LOFT + 1, z)
        if i > 1:
            d.box(x, 1, z, x, max(1, i - 1), z, "wood" if i % 4 < 3 else "barrel[facing=west]")
for z in range(16, 25):
    d.set(22, LOFT + 1, z, "wood_fence")
    d.set(25, LOFT + 1, z, "wood_fence") if aboard(25, LOFT + 1, z) and empty(25, LOFT + 1, z) else None
d.box(23, LOFT + 1, 24, 24, LOFT + 1, 24, "wood_fence")
d.box(23, LOFT, 25, 24, LOFT, 25, "floor"); d.clear(23, 9, 25, 24, 9, 25)

# Nets hung up to dry between the frames, others under the needle
for x, z1, z2, y1, y2 in ((10, 12, 15, 11, 12), (11, 17, 20, 12, 13)):
    for z in range(z1, z2 + 1):
        for y in range(y1, y2 + 1):
            if empty(x, y, z) and aboard(x, y, z):
                d.set(x, y, z, NET)
d.box(11, 11, 8, 13, 11, 9, "green_carpet"); d.set(12, 11, 7, "cyan_carpet"); chair(14, 11, 8, "west"); d.set(14, 11, 9, "barrel[facing=up]"); candle(14, 12, 9, "", 2)
for x, z, colour in ((10, 11, "orange"), (11, 11, "red"), (10, 21, "yellow")):          # Floats
    d.set(x, 11, z, colour + "_concrete")
d.bed(23, 11, 8, "north", "light_blue"); d.set(24, 11, 7, "barrel[facing=up]"); candle(24, 12, 7, "", 1)
d.box(20, 11, 7, 21, 11, 7, "hay_block[axis=y]"); d.set(20, 12, 7, "hay_block[axis=x]")                 # Coils of rope
d.loot(15, 11, 7, "tools", "south")
d.clear(10, 11, 13, 10, 11, 14)
# A sail, spread over two ribs
for i in range(6):
    for x in range(14, 21 - i):
        if empty(x, 12 + i, 22) and aboard(x, 12 + i, 22):
            d.set(x, 12 + i, 22, ("white_wool", "red_wool")[(x // 2) % 2])
# A skiff hangs over the auction floor
for z in range(12, 20):
    wide = 1 if 13 <= z <= 18 else 0
    d.box(17 - wide, 13, z, 18 + wide, 13, z, "birch_planks")
    for x in (17 - wide, 18 + wide):
        d.set(x, 14, z, "red_concrete" if wide else "birch_planks")
for z, s in ((11, "south"), (20, "north")):
    d.box(17, 14, z, 18, 14, z, f"birch_stairs[facing={s},half=top]")
for x in (16, 19):
    for z in (13, 18):
        hang(x, 15, z)
d.box(17, 14, 15, 18, 14, 15, "birch_slab[type=bottom]")

# ---- The cabin in the bow

for x in range(8, 28):
    for y in range(LOFT + 1, KEEL):
        if aboard(x, y, 26) and empty(x, y, 26) or d.get(x, y, 26) == "wood_beam[axis=y]":
            d.set(x, y, 26, "dark_oak_planks" if y < 13 else "wood")
d.door(17, 11, 26, "south", open=False)
for x in range(10, 26):
    for z in range(27, 32):
        if d.get(x, LOFT, z) == "floor":
            d.set(x, LOFT, z, "dark_oak_planks")
d.box(15, 11, 27, 20, 11, 29, lambda x, y, z: "red_carpet" if aboard(x + 1, y, z) and aboard(x - 1, y, z) else None)
d.bed(13, 11, 27, "south", "blue"); d.box(12, 11, 27, 12, 11, 27, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]") if aboard(12, 12, 27) else None
d.box(21, 11, 27, 21, 11, 28, stairs("dark_oak", "west", top=True)); d.set(21, 12, 27, "white_carpet"); candle(21, 12, 28, "", 3)
chair(20, 11, 28, "east", "dark_oak"); d.loot(22, 11, 29, "treasure", "west")
d.set(17, 11, 30, "dark_oak_slab[type=top]"); d.set(18, 11, 30, "dark_oak_slab[type=top]")
d.set(17, 12, 30, "lightning_rod[facing=south]")
for y in (12, 13):
    for x in (17, 18):
        for z in range(29, 36):
            if aboard(x, y, z) and not aboard(x, y, z + 1) or not aboard(x, y, z) and aboard(x, y, z - 1) or not aboard(x, y, z) and not aboard(x, y, z - 1) and aboard(x, y, z - 2):
                d.set(x, y, z, "glass" if d.get(x, y, z) == "roof" or d.get(x, y, z) == "trim" else d.get(x, y, z)) if not empty(x, y, z) else None
d.set(17, 15, 27, LAMP); hang(17, 16, 27)

# ---- Up through the bottom of the ship

d.box(17, 11, STERN, 17, 17, STERN, "trim"); d.box(18, 11, STERN, 18, 17, STERN, "trim")
d.box(17, 11, STERN + 1, 17, KEEL + 1, STERN + 1, "ladder[facing=south]")
d.clear(17, KEEL + 2, STERN + 1, 17, KEEL + 2, STERN + 2)
d.clear(17, KEEL + 2, STERN + 1, 18, KEEL + 3, STERN + 2)
d.box(18, KEEL + 1, STERN + 1, 18, KEEL + 1, STERN + 1, "trim")
for z in (9, 15, 21):                                                # Something to hold on to
    for x in (16, 19):
        y = max(y for y in range(KEEL - 3, KEEL + 2) if not empty(x, y, z))
        d.box(x, y + 1, z, x, KEEL + 2, z, "wood_fence")

for z in range(28, 36):                                              # Solid below the cabin floor
    for x in range(8, 28):
        for y in (7, 8):
            if aboard(x, y, z) and empty(x, y, z):
                d.set(x, y, z, "wood")
for x in range(8, 28):
    for y in range(EAVES, LOFT):
        if aboard(x, y, HALL_SOUTH) and empty(x, y, HALL_SOUTH):
            d.set(x, y, HALL_SOUTH, "wood" if y != 8 else log("wood_beam", "x"))

# ================================================================ the auction floor
# ---------------------------------------------------------------- the clock, the auctioneer, the buyers

d.clear(18, 1, 8, 24, 9, 8)
d.box(19, 3, 8, 24, 9, 8, "dark_oak_planks"); d.box(19, 1, 8, 19, 9, 8, log("wood_beam")); d.box(24, 1, 8, 24, 9, 8, log("wood_beam"))
for x in range(19, 25):
    for y in range(4, 10):
        far = math.hypot(x - 21.5, y - 6.5)
        if far < 3.0:
            ring = far > 2.2
            d.set(x, y, 8, ("red_concrete", "yellow_concrete", "lime_concrete")[int((math.degrees(math.atan2(y - 6.5, x - 21.5)) % 360) // 120)] if ring else WHITE)
for x, y in ((21, 6), (22, 7), (23, 8)):
    d.set(x, y, 8, "black_concrete")
d.box(20, 1, 10, 23, 1, 11, "wood"); d.box(20, 2, 11, 23, 2, 11, slab("wood", top=True)); d.set(19, 1, 10, stairs("wood", "east"))     # The auctioneer's box
d.set(21, 3, 11, "bell[attachment=floor,facing=south]"); d.set(22, 3, 11, "white_carpet"); candle(23, 3, 11, "", 1)
for i, z in enumerate((14, 16, 18)):                                 # Benches in tiers
    if i:
        d.box(19, 1, z, 21, i, z + 1, "wood")
    d.box(19, 1 + i, z, 21, 1 + i, z, stairs("wood", "south"))
    if i:
        d.box(19, i, z - 1, 21, i, z - 1, "wood")
d.box(19, 1, 20, 21, 1, 20, stairs("wood", "north")); d.box(19, 2, 19, 21, 2, 19, "wood")
d.clear(19, 3, 19, 19, 3, 19)
for x, y, z, b in ((19, 2, 15, "white_carpet"), (21, 3, 17, "brown_carpet")):
    d.set(x, y, z, b)

# ---------------------------------------------------------------- the last lot


def tuna(x, z, facing="west"):
    """A great fish on the floor, three blocks long, its head to the west or east."""
    s = 1 if facing == "west" else -1
    d.set(x, 1, z, f"polished_deepslate_stairs[facing={'east' if s > 0 else 'west'},half=bottom]")
    d.set(x + s, 1, z, "dark_prismarine_slab[type=bottom]"); d.set(x + 2 * s, 1, z, "dark_prismarine_slab[type=bottom]")
    d.set(x + 3 * s, 1, z, f"warped_trapdoor[facing={facing},half=bottom,open=true]")


def crate(x, z, ice, fish, y=1):
    d.set(x, y, z, "composter[level=8]" if ice else "barrel[facing=up]")
    d.set(x, y + 1, z, fish)


for z in (15, 17, 19, 21):
    if z != 19:
        tuna(12, z)
    d.box(12, 0, z, 15, 0, z, WHITE)
d.set(12, 1, 19, "red_carpet"); d.set(13, 1, 19, "red_carpet")
FISH = ("light_gray_carpet", "pink_carpet", "cyan_carpet", "light_blue_carpet", "white_carpet", "orange_carpet")
for i, (x, z) in enumerate(((11, 24), (12, 24), (13, 24), (11, 25), (14, 12), (15, 12), (16, 12), (14, 13), (12, 13), (11, 13))):
    crate(x, z, i % 2 == 0, FISH[i % 6])
d.set(12, 2, 24, "barrel[facing=up]"); d.set(12, 3, 24, "light_gray_carpet")
# Lobster tanks, against the north wall
d.box(11, 1, 7, 14, 1, 8, "smooth_quartz")
for x in range(11, 15):
    for y in (2, 3):
        d.set(x, y, 8, "glass"); d.set(x, y, 7, "water")
d.set(15, 2, 7, "glass"); d.set(15, 3, 7, "glass"); d.set(15, 1, 7, "smooth_quartz")
d.set(11, 2, 7, "fire_coral_block"); d.set(13, 2, 7, "horn_coral_block")
for x in range(11, 15):
    if d.get(x, 3, 6) == PANE or d.get(x, 4, 6) == PANE:
        d.set(x, 3, 6, "wall")
# Scales, a tap, boots and oilskins by the street door
d.set(12, 1, 11, "iron_block"); d.set(12, 2, 11, "heavy_weighted_pressure_plate"); d.set(11, 1, 11, "iron_block"); d.set(11, 2, 11, "iron_bars"); d.set(11, 3, 11, "observer[facing=east]")
d.set(12, 1, 26, "water_cauldron[level=2]"); d.set(13, 1, 26, "cauldron"); d.clear(12, 2, 26, 12, 2, 26); d.clear(13, 2, 26, 13, 2, 26)
for x in (21, 22):
    d.set(x, 3, 26, "yellow_wall_banner[facing=north]"); d.set(x, 1, 26, "black_carpet")
d.set(20, 1, 25, "barrel[facing=up]"); d.set(20, 2, 25, "white_carpet"); d.clear(21, 1, 25, 21, 1, 25)
d.loot(24, 1, 26, "shop", "north") if empty(24, 1, 26) else d.loot(20, 1, 24, "shop", "west")
d.loot(20, 1, 7, "office", "north"); d.box(21, 1, 7, 21, 2, 7, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
chair(23, 1, 7, "west")
for x, z in ((15, 11), (15, 21), (18, 24)):
    y = 9
    d.set(x, 7, z, LAMP); hang(x, 8, z)

for x, z, y, s, colour in ((14, 10, 6, "east", "blue"), (14, 16, 6, "east", "yellow"), (14, 22, 6, "east", "red"), (21, 16, 7, "west", "white"), (21, 22, 7, "west", "light_blue"),
                           (15, 26, 6, "north", "yellow"), (17, 26, 7, "north", "blue"), (19, 26, 6, "north", "red")):   # Signal flags
    if empty(x, y, z):
        d.set(x, y, z, f"{colour}_wall_banner[facing={s}]")

# ================================================================ outside, west
# ---------------------------------------------------------------- the basin and the slip

d.box(0, -4, 0, 8, 0, 13, "foundation")
d.dig(1, 0, 1, 7, 0, 9); d.box(1, -3, 1, 7, -1, 9, "water")
for i, z in enumerate((12, 11, 10)):                                 # The slip runs down into it
    d.box(2, -i, z, 6, -i, z, "air")
    d.box(2, -i, z, 6, -i, z, stairs("trim", "south"))
    if i:
        d.box(2, -i + 1, z, 6, 0, z, "water"); d.box(2, 0, z, 6, 0, z, "air")
d.box(1, 0, 10, 1, 0, 12, "foundation"); d.box(7, 0, 10, 7, 0, 12, "foundation")
for x in (3, 5):
    d.box(x, 0, 13, x, 0, 25, log("wood_beam", "z"))
for x in (0, 8):
    for z in (2, 7):
        d.set(x, 1, z, "polished_blackstone_wall")
d.box(8, -1, 4, 8, -1, 4, "foundation")
d.box(7, -3, 3, 7, 0, 3, "ladder[facing=west]")
# A dinghy at its rope, and pots on the quay
d.box(3, 0, 3, 4, 0, 6, "spruce_slab[type=bottom]")
d.set(3, 1, 4, "orange_carpet")
for at in ((9, 1), (10, 1), (9, 2), (11, 1), (10, 2)):
    d.set(at[0], 1, at[1], "copper_grate")
d.set(9, 2, 1, "copper_grate"); d.set(10, 2, 1, "copper_grate"); d.set(11, 2, 1, "red_concrete")
# A derrick to swing the catch ashore
d.box(10, 1, 4, 10, 9, 4, log("wood_beam")); d.set(10, 1, 4, "foundation")
for i in range(5):
    d.set(9 - i, 7 + i // 2, 4 - (i // 3), log("wood_beam", "x"))
d.line(9, 9, 4, 6, 9, 4, log("wood_beam", "x")); d.clear(5, 7, 3, 9, 8, 4)
d.set(9, 8, 4, stairs("wood", "east", top=True))
d.box(6, 5, 4, 6, 8, 4, "iron_chain[axis=y]"); d.set(6, 4, 4, NET); d.set(6, 3, 4, NET)

# ---------------------------------------------------------------- the trawler on the slip


def trawler():
    """Bow to the street. Painted as far as the wheelhouse; aft of it the planking is still open."""
    cx = 4
    def wide(y, z):
        u = (z - 13) / 12.6
        plan = math.sqrt(max(0, 1 - max(0, (u - 0.5) / 0.5) ** 2.2)) * (0.85 + 0.15 * min(1, u * 3))
        return {2: 0.6, 3: 1.9, 4: 2.7, 5: 3.1, 6: 3.2}[y] * plan if u <= 1 else 0
    for y in range(2, 7):
        for z in range(13, 26):
            w = wide(y, z)
            for x in range(1, 8):
                if abs(x - cx) >= w or y == 6 and z < 21:
                    continue
                edge = abs(x - cx) + 1 >= w or z == 13 or abs(x - cx) >= wide(y, z + 1)
                if y == 6 and not edge:
                    continue
                if edge or y == 2:
                    bare = z < 18
                    paint = "red_terracotta" if y < 4 else "blue_concrete" if y < 5 else "white_concrete" if y == 5 else "blue_concrete"
                    if bare and x > cx and y in (3, 4) and z % 2 == 0 and z > 13:
                        continue                                     # Planks missing on the hall's side
                    d.set(x, y, z, "wood" if bare and z % 2 == 0 else log("wood_beam") if bare else paint)
                elif y == 4:
                    d.set(x, y, z, "spruce_planks")
    d.box(cx, 2, 13, cx, 2, 24, log("wood_beam", "z"))
    for z in (14, 17, 20, 23):                                       # Cradle and props
        d.box(cx, 1, z, cx, 1, z, "wood")
        for x in (cx - 2, cx + 2):
            d.box(x, 1, z, x, 2 if z < 22 else 1, z, "wood_fence") if empty(x, 2, z) else d.set(x, 1, z, "wood_fence")
    d.clear(3, 5, 15, 5, 5, 20)
    d.box(3, 5, 19, 5, 7, 21, lambda x, y, z: WHITE if x != 4 or z != 20 or y > 7 else None)   # Wheelhouse
    d.clear(4, 5, 19, 4, 6, 20)
    for x, y, z in ((3, 6, 20), (5, 6, 20), (4, 6, 21), (3, 6, 21), (5, 6, 21)):
        d.set(x, y, z, "light_blue_stained_glass")
    d.set(4, 5, 21, "spruce_stairs[facing=south,half=top]")
    d.box(2, 8, 18, 6, 8, 22, "red_concrete")
    d.box(4, 9, 20, 4, 15, 20, log("wood_beam")); d.box(4, 12, 16, 4, 12, 19, log("wood_beam", "z"))
    d.box(4, 10, 16, 4, 11, 16, "iron_chain[axis=y]"); d.set(4, 9, 16, "hopper[facing=down]")
    d.set(4, 16, 20, "lightning_rod[facing=up]"); d.set(4, 14, 21, "red_wool"); d.set(4, 14, 22, "yellow_wool")
    d.set(4, 5, 23, "barrel[facing=up]")
    # What was put aboard for a voyage: the hold is under the hatch
    d.clear(3, 3, 14, 5, 3, 18)
    d.clear(4, 5, 16, 4, 5, 16); d.set(4, 4, 16, "spruce_trapdoor[facing=north,half=top,open=true]")
    d.set(5, 5, 14, "barrel[facing=up]"); d.set(3, 5, 14, "barrel[facing=up]"); d.set(5, 5, 17, "brown_wool"); d.set(3, 5, 17, "red_carpet")
    d.loot(3, 5, 15, "warehouse", "east"); d.loot(4, 5, 14, "home", "south")


trawler()
# Up to her deck by a gangway from the hall's side
d.flight(7, 1, 20, "north", 4, 1, under=None)
for i in range(1, 4):
    d.box(7, 1, 20 - i, 7, i, 20 - i, "wood_fence")
d.set(7, 4, 16, slab("wood", top=True)); d.box(7, 1, 16, 7, 3, 16, "wood_fence")
d.clear(6, 5, 16, 7, 6, 17)
for x, z, b in ((8, 13, "barrel[facing=up]"), (1, 25, "wood"), (0, 24, "wood"), (0, 23, "wood"), (0, 22, "wood_beam[axis=z]"), (0, 21, "wood_beam[axis=z]"), (1, 15, "anvil[facing=west]"), (0, 18, "cauldron"), (0, 17, "blue_concrete")):
    d.set(x, 1, z, b)
d.set(0, 2, 23, "wood"); d.set(0, 2, 22, "wood_beam[axis=z]")

# ---------------------------------------------------------------- nets on their racks, by the street

for z in (28, 31):
    for x in (1, 4, 7):
        d.box(x, 1, z, x, 4, z, "wood_fence")
    d.box(1, 5, z, 7, 5, z, log("wood_beam", "x"))
    for x in range(1, 8):
        drop = (2, 3, 1, 2, 3, 2, 1)[(x + z) % 7]
        for y in range(4, 4 - drop - 1, -1):
            if empty(x, y, z):
                d.set(x, y, z, NET if (x + y) % 5 else "waxed_oxidized_cut_copper")
for x, y, z, colour in ((2, 1, 30, "orange"), (3, 1, 30, "red"), (2, 2, 30, "yellow"), (6, 1, 29, "white"), (7, 1, 30, "orange")):
    d.set(x, y, z, colour + "_concrete")
d.set(4, 1, 33, stairs("wood", "north")); d.set(5, 1, 33, stairs("wood", "north")); d.set(3, 1, 33, stairs("wood", "north"))

# ================================================================ outside, east
# ---------------------------------------------------------------- the ice house, and what is in the ice

IX, IZ = 31, 8
d.cylinder(IX, 0, IZ, 4.4, 0, "foundation"); d.cylinder(IX, 1, IZ, 4.4, 5, "wall", inner=3.3); d.cylinder(IX, 1, IZ, 4.4, 1, "foundation", inner=3.3)
d.cylinder(IX, 5, IZ, 4.4, 5, "trim", inner=3.3)
d.dome(IX, 6, IZ, 4, "roof", height=4)
d.box(IX, 10, IZ, IX, 11, IZ, "trim_wall"); d.set(IX, 10, IZ, "trim")
d.cylinder(IX, 0, IZ, 3.3, 0, "packed_ice")
BEAST = ("..rrr..", ".rrrrr.", ".rrrrr.", "rryyyrr", "rrykyrr", "rryyyrr", "prprprp", "r.p.r.p")
INK = {"r": "red_concrete", "p": "pink_terracotta", "y": "yellow_concrete", "k": "black_concrete", ".": "ice"}
for x in range(IX - 3, IX + 4):
    for z in range(IZ - 3, IZ + 1):
        if math.hypot(x - IX, z - IZ) <= 3.3:
            for y in range(1, 9):
                if empty(x, y, z):
                    c = INK[BEAST[8 - y][x - IX + 3]]
                    d.set(x, y, z, (None if abs(x - IX) < 2 and 3 <= y <= 5 else "ice") if z == IZ else c if z >= IZ - 2 else "packed_ice")
# They had begun to cut it free. An arm has come through
d.set(IX + 2, 1, IZ + 1, "pink_terracotta"); d.set(IX + 2, 1, IZ, "red_concrete")
d.set(IX - 2, 1, IZ + 1, "ice"); d.set(IX - 1, 1, IZ + 1, "snow[layers=2]"); d.set(IX, 1, IZ + 1, "snow[layers=1]"); d.set(IX + 1, 1, IZ + 1, "pink_terracotta"); d.set(IX + 2, 1, IZ + 2, "red_concrete")
d.clear(IX, 1, IZ + 4, IX, 3, IZ + 4)
d.door(IX, 1, IZ + 4, "north")
d.set(IX, 3, IZ + 4, "trim")
for x in (IX - 1, IX + 1):
    d.box(x, 1, IZ + 5, x, 3, IZ + 5, "accent"); d.set(x, 1, IZ + 5, "foundation")
d.box(IX - 1, 4, IZ + 5, IX + 1, 4, IZ + 5, "trim"); d.set(IX - 1, 5, IZ + 5, stairs("roof", "east")); d.set(IX + 1, 5, IZ + 5, stairs("roof", "west")); d.set(IX, 5, IZ + 5, "roof"); d.set(IX, 6, IZ + 5, slab("roof"))
d.loot(IX - 2, 1, IZ + 2, "kitchen", "east")

# ---------------------------------------------------------------- the smokehouse

SX, SZ = 28, 16                                                      # 7 x 7
d.box(SX, 0, SZ, SX + 6, 0, SZ + 6, "foundation")
d.walls(SX, 1, SZ, SX + 6, 8, SZ + 6, "wall"); d.walls(SX, 1, SZ, SX + 6, 1, SZ + 6, "foundation")
for x in (SX, SX + 6):
    for z in (SZ, SZ + 6):
        d.box(x, 2, z, x, 8, z, "accent")
for i in range(2):                                                   # Its roof stops at the stack
    a, b, c, e = SX - 1 + i, SZ - 1 + i, SX + 7 - i, SZ + 7 - i
    for x in range(a, c + 1):
        for z in range(b, e + 1):
            if x in (a, c) or z in (b, e):
                s = "south" if z == b else "north" if z == e else "east" if x == a else "west"
                if x < 36:
                    d.set(x, 9 + i, z, stairs("roof", s))
a, b = SX + 1, SZ + 1
for y in range(9, 18):                                               # Louvres all the way up
    for x in range(a, a + 5):
        for z in range(b, b + 5):
            if x in (a, a + 4) or z in (b, b + 4):
                corner = x in (a, a + 4) and z in (b, b + 4)
                s = "south" if z == b else "north" if z == b + 4 else "east" if x == a else "west"
                d.set(x, y, z, "accent" if corner else "wall" if y in (9, 10) else "trim" if y in (14, 17) else stairs("wood", s, top=y % 2 == 0))
for y, r in ((18, 3), (19, 2), (20, 1)):
    for x in range(a + 2 - r, a + 3 + r):
        for z in range(b + 2 - r, b + 3 + r):
            if x in (a + 2 - r, a + 2 + r) or z in (b + 2 - r, b + 2 + r):
                s = "south" if z == b + 2 - r else "north" if z == b + 2 + r else "east" if x == a + 2 - r else "west"
                d.set(x, y, z, stairs("roof", s))
d.set(a + 2, 21, b + 2, "roof"); d.set(a + 2, 22, b + 2, "trim_wall")
# A copper herring for a weathercock
for x, y in ((a + 1, 24), (a + 2, 24), (a + 3, 24), (a + 2, 25), (a + 1, 25), (a + 3, 25)):
    d.set(x, y, b + 2, COPPER)
d.set(a + 4, 24, b + 2, f"{COPPER}_stairs[facing=west,half=top]"); d.set(a + 4, 25, b + 2, f"{COPPER}_stairs[facing=west,half=bottom]")
d.set(a, 25, b + 2, COPPER); d.set(a - 1, 26, b + 2, COPPER); d.set(a - 1, 24, b + 2, COPPER); d.clear(a, 24, b + 2, a, 24, b + 2); d.set(a + 2, 23, b + 2, "trim_wall")
d.set(a + 3, 25, b + 1, "polished_blackstone_button[face=wall,facing=north]"); d.set(a + 3, 25, b + 3, "polished_blackstone_button[face=wall,facing=south]")
# Inside: the fire pit, and herrings above it on three storeys of rods
for x in range(a, a + 5):
    for z in range(b, b + 5):
        d.set(x, 0, z, "blackstone" if (x + z) % 3 else "coal_block")
d.box(a + 1, 1, b + 1, a + 3, 1, b + 3, "stone_brick_slab[type=bottom]"); d.set(a + 2, 1, b + 2, "campfire[facing=north,lit=false]"); d.set(a + 1, 1, b + 2, "campfire[facing=north,lit=false]")
for level in (5, 9, 13):
    for z in range(b + (0 if level < 9 else 1), b + (5 if level < 9 else 4), 2):
        for x in range(a if level < 9 else a + 1, a + (5 if level < 9 else 4)):
            if (x, z) == (a + 4, b + 4) or (x, z) == (a + 4, b + 3):
                continue
            d.set(x, level, z, log("wood_beam", "x"))
            if (x + z + level) % 4:
                d.set(x, level - 1, z, "waxed_copper_trapdoor[facing=north,half=top,open=true]" if (x + level) % 3 else "waxed_exposed_copper_trapdoor[facing=south,half=top,open=true]")
d.door(SX, 1, SZ + 3, "east", open=True)
d.set(SX, 3, SZ + 3, "trim")
d.loot(a + 4, 1, b + 4, "kitchen", "west"); d.set(a + 4, 1, b, "wood_log[axis=x]"); d.set(a + 3, 1, b, "wood_log[axis=x]"); d.set(a + 4, 2, b, "wood_log[axis=x]")
for z in (SZ + 1, SZ + 3, SZ + 5):                                   # Vents, and logs stacked outside
    d.set(SX + 6, 3, z, "iron_bars"); d.set(SX + 6, 7, z, "iron_bars"); d.set(SX, 7, z, "iron_bars")
d.box(35, 1, SZ + 1, 35, 2, SZ + 5, "wood_log[axis=x]"); d.clear(35, 2, SZ + 5, 35, 2, SZ + 5)

# ---------------------------------------------------------------- the frying kiosk, and tables in the sun

KX, KZ = 29, 25
d.box(KX, 0, KZ, KX + 5, 0, KZ + 3, "floor")
d.walls(KX, 1, KZ, KX + 5, 3, KZ + 3, "wall")
d.clear(KX + 1, 2, KZ + 3, KX + 4, 3, KZ + 3); d.box(KX + 1, 1, KZ + 3, KX + 4, 1, KZ + 3, "wood"); d.set(KX + 1, 2, KZ + 3, "decorated_pot[cracked=false,facing=south]")
d.door(KX, 1, KZ + 2, "east", open=True)
d.gable_roof(KX - 1, KZ - 1, KX + 6, KZ + 4, 4, ridge="x", gable="wall")
for i, x in enumerate(range(KX, KX + 6)):
    d.set(x, 4, KZ + 4, ("light_blue" if i % 2 else "white") + "_wool"); d.set(x, 3, KZ + 5, ("light_blue" if i % 2 else "white") + "_wool")
for x, b in ((KX + 1, "smoker[facing=south,lit=false]"), (KX + 2, "cauldron"), (KX + 3, "furnace[facing=south,lit=false]"), (KX + 4, "barrel[facing=up]")):
    d.set(x, 1, KZ + 1, b)
d.box(KX + 2, 4, KZ + 1, KX + 2, 8, KZ + 1, "wall"); d.set(KX + 2, 8, KZ + 1, "trim_wall")
for x, colour in ((30, "red"), (34, "yellow")):                       # Parasols
    z = 33
    d.box(x, 1, z, x, 3, z, "wood_fence")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(x + dx, 4, z + dz, (colour if dx or dz else "white") + "_wool")
    d.set(x, 5, z, colour + "_carpet")
    d.set(x + (1 if x < 32 else -1), 1, z, trap("wood", "north", "top"))
    chair(x + (1 if x < 32 else -1), 1, z - 1, "south"); chair(x + (1 if x < 32 else -1), 1, z + 1, "north")
d.set(31, 2, 33, "white_carpet"); d.set(28, 1, 31, "composter[level=6]")

# ---------------------------------------------------------------- quay behind, street in front

for x, z, b in ((21, 2, "barrel[facing=up]"), (22, 2, "barrel[facing=up]"), (21, 1, "barrel[facing=south]"), (23, 1, "composter[level=8]"), (14, 2, "composter[level=8]"), (14, 1, "barrel[facing=up]"), (13, 1, "barrel[facing=up]")):
    d.set(x, 1, z, b)
d.set(21, 2, 2, "cyan_carpet"); d.set(22, 2, 2, "composter[level=8]"); d.set(13, 2, 1, "light_gray_carpet"); d.set(23, 2, 1, "light_gray_carpet")
for x in (12, 16, 20, 24, 28):
    d.set(x, 1, 0, "polished_blackstone_wall")
for x, z in ((9, 34), (26, 34)):
    d.set(x, 1, z, "trim_wall"); d.set(x, 2, z, "trim_wall"); d.set(x, 3, z, LAMP); d.set(x, 4, z, slab("trim"))
d.box(20, 1, 29, 21, 1, 29, "barrel[facing=up]"); d.set(20, 2, 29, "light_blue_carpet"); d.set(21, 2, 29, "barrel[facing=south]")
d.box(12, 1, 29, 12, 1, 31, stairs("wood", "west"))
for x in (15, 20):
    d.set(x, 5, 30, LAMP)

d.save()
