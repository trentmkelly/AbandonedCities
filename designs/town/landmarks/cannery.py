"""A fishing village's cannery and boatyard, with its water tank painted as a tin whose lid has been peeled back.

The long shed: fish come in at the east end under the foreman's office, go down the belt, through the seamer and into the
retorts beside the boiler house, and leave by the dock in front. Behind it a smokehouse and an ice house under turf. East of
it the net loft over the boat shop. In the yard a boat on blocks, nearly ready to go. Somebody moved into the tin.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, join, SIDES

d = Design("cannery", "Cannery", world="town")
S, rnd = d.size, d.random
SX1, SX2, SZ1, SZ2 = 4, 29, 12, 22       # the shed; its ridge lies over z 17
LX1, LX2, LZ1, LZ2 = 33, 42, 9, 19       # the net loft
TIN = (8, 32)                            # the middle of the tin
PAINT = "warped_planks"                  # sea-green paint on doors, boat and trimmings
NET = "waxed_oxidized_copper_bars"
POT = "waxed_weathered_copper_grate"


def trap(facing, half="bottom", open=True, kind="wood"):
    return join(kind + "_trapdoor", {"facing": facing, "half": half, "open": str(open).lower()})


def cans(n=None, colour="light_gray"):
    return f"{colour}_candle[candles={n or rnd.choice([3, 4, 4])},lit=false]"


# ---------------------------------------------------------------- the yard

def yard(x, y, z):
    edge = min(x, z, S - 1 - x, S - 1 - z)
    r = rnd.random()
    if edge < 1 + 3 * rnd.random() and not 17 < x < 27:
        return "grass" if r < 0.8 else "coarse_dirt"
    return "gravel" if r < 0.62 else "coarse_dirt" if r < 0.85 else "dirt_path" if r < 0.93 else "cobbles"


d.box(0, 0, 0, S - 1, 0, S - 1, yard)
d.box(19, 0, 26, 24, 0, S - 1, lambda x, y, z: "paving" if rnd.random() < 0.72 else "gravel")
d.box(20, 0, 26, 20, 0, S - 1, "dirt_path"), d.box(23, 0, 26, 23, 0, S - 1, "dirt_path")      # wheel tracks
d.box(12, 0, 9, 32, 0, 11, "cobbles"), d.box(30, 0, 9, 32, 0, 25, "cobbles")

# ---------------------------------------------------------------- the shed

d.box(SX1, 0, SZ1, SX2, 0, SZ2, "light_gray_concrete")
d.box(5, 0, 16, 28, 0, 16, "polished_andesite"), d.box(5, 0, 18, 28, 0, 18, "polished_andesite")     # drains
d.walls(SX1, 1, SZ1, SX2, 5, SZ2, lambda x, y, z: "foundation" if y == 1 else "wood")
d.gable_roof(SX1 - 1, SZ1 - 1, SX2 + 1, SZ2 + 1, 5, ridge="x", gable="wood")
for x in (4, 9, 14, 18, 23, 29):                         # posts, standing forward
    for z in (SZ1, SZ2):
        d.box(x, 1, z, x, 5, z, "wood_beam")
for x in (9, 14, 18, 23):
    for z in (SZ1, SZ2):
        if z == SZ2:
            d.box(x, 1, z + 1, x, 4, z + 1, "wood_beam")
for x1, x2 in ((5, 8), (10, 13), (24, 28)):              # bands of windows with a sill and a painted head
    d.box(x1, 3, SZ2, x2, 4, SZ2, "glass_pane")
    d.box(x1, 2, SZ2 + 1, x2, 2, SZ2 + 1, slab("wood", top=True))
for x1, x2 in ((12, 13), (15, 17), (19, 22), (24, 27)):
    d.box(x1, 3, SZ1, x2, 4, SZ1, "glass_pane")
    d.box(x1, 2, SZ1 - 1, x2, 2, SZ1 - 1, slab("wood", top=True))
# West gable: painted boards and a loading hatch; east gable: the fish door
for x in (SX1, SX2):
    for z in (15, 17, 19):
        d.box(x, 7, z, x, 8, z, "glass_pane")
    d.box(x, 6, 13, x, 6, 21, PAINT)
d.box(SX1 - 1, 1, 17, SX1 - 1, 5, 17, "wood_beam")
for z in (14, 19):
    d.box(SX1, 3, z, SX1, 4, z + 1, "glass_pane")
    d.box(SX1 - 1, 2, z, SX1 - 1, 2, z + 1, slab("wood", top=True))
d.clear(SX2, 1, 16, SX2, 3, 18)
d.box(SX2 + 1, 1, 19, SX2 + 1, 3, 20, PAINT)              # sliding door, pushed aside on its rail
d.box(SX2 + 1, 4, 15, SX2 + 1, 4, 20, slab("wood"))
# Back door
d.clear(18, 1, SZ1, 18, 2, SZ1), d.set(18, 3, SZ1, "wood_beam")
d.door(18, 1, SZ1, "south", open=True)

# Trusses
for x in (9, 14, 19, 23):
    d.box(x, 6, SZ1 + 1, x, 6, SZ2 - 1, log("wood_beam", "z"))
    d.box(x, 7, 17, x, 10, 17, "wood_beam")
    for i in (1, 2):
        d.set(x, 9 - i + 1, 17 - i, stairs("wood", "south", top=True)), d.set(x, 9 - i + 1, 17 + i, stairs("wood", "north", top=True))
# The monitor along the ridge that lets the steam out
d.clear(11, 10, 16, 21, 12, 18)
for x in range(10, 23):
    for z in (16, 18):
        d.set(x, 10, z, "roof")
        d.set(x, 11, z, "wood" if x in (10, 16, 22) else trap("north" if z == 16 else "south", kind="wood"))
        d.set(x, 12, z, stairs("roof", "south" if z == 16 else "north"))
    d.set(x, 13, 17, slab("roof")), d.set(x, 12, 17, "roof" if x in (10, 22) else None)
for x in (10, 22):
    d.box(x, 10, 17, x, 11, 17, "wood")

# Dock and its canopy
d.clear(19, 1, SZ2, 22, 3, SZ2)
d.box(18, 4, SZ2, 23, 4, SZ2, "wood_beam[axis=x]")
d.box(17, 1, SZ2, 18, 3, SZ2, PAINT), d.box(22, 1, SZ2 + 1, 23, 3, SZ2 + 1, PAINT)       # one leaf open, one half shut
d.box(17, 1, SZ2, 17, 2, SZ2, PAINT)
d.box(14, 0, 23, 27, 0, 25, "wood")
for x in range(15, 27):
    for i, z in enumerate((24, 25, 26)):
        d.set(x, 5 if i == 0 else 4, z, slab("roof", top=i == 1) if i else slab("roof"))
for x in (15, 18, 23, 26):
    d.box(x, 1, 26, x, 3, 26, "wood_fence")
d.box(24, 1, 24, 25, 1, 24, "barrel[facing=up]"), d.set(25, 2, 24, "barrel[facing=south]"), d.set(26, 1, 24, "barrel[facing=east]")

# ---------------------------------------------------------------- inside the shed

# The belt, with tins on it
for x in range(7, 23):
    d.set(x, 1, 17, "light_gray_concrete" if x % 3 == 1 else "polished_blackstone_slab[type=top]")
    if x not in (8, 9, 10, 14, 15, 16) and rnd.random() < 0.8:
        d.set(x, 2, 17, cans())
for x in (14, 15, 16):                                   # steam box
    d.set(x, 2, 17, "iron_block" if x == 15 else "smooth_stone")
    d.set(x, 3, 17, "smooth_stone_slab[type=bottom]")
d.set(15, 3, 17, "waxed_copper_block"), d.box(15, 4, 17, 15, 5, 17, "iron_chain[axis=y]")
d.set(8, 2, 17, "blast_furnace[facing=south,lit=false]"), d.set(9, 3, 17, "piston[facing=down]"), d.set(10, 2, 17, "iron_block")   # the seamer
d.set(8, 3, 17, "iron_block"), d.set(10, 3, 17, "iron_block"), d.set(9, 4, 17, "waxed_copper_block")
d.set(10, 2, 18, "lever[face=wall,facing=south]"), d.set(9, 2, 17, cans(4))
for x in (12, 18, 20, 22):                               # stools of the packing women, one knocked back
    d.set(x, 1, 18 if x != 20 else 19, slab("wood"))
for x in (12, 19, 21):
    d.set(x, 1, 16, slab("wood"))
# Gutting benches along the north wall
for i, x in enumerate(range(10, 17)):
    d.set(x, 1, 13, ["water_cauldron[level=2]", "smooth_stone_slab[type=top]", "stonecutter[facing=south]"][i % 3])
    if i % 3 == 1:
        d.set(x, 2, 13, "wood_pressure_plate")
d.set(17, 1, 13, "composter")
# Retorts: two pressure cookers lying on their sides, doors to the east
for z in (13, 19):
    d.box(5, 1, z, 7, 1, z + 1, "waxed_exposed_cut_copper"), d.box(5, 2, z, 7, 2, z + 1, "waxed_exposed_cut_copper")
    d.box(6, 1, z, 6, 2, z + 1, "iron_block")
    d.box(5, 3, z, 7, 3, z + 1, "waxed_exposed_cut_copper_slab[type=bottom]")
    for y in (1, 2):
        for w in (0, 1):
            d.set(8, y, z + w, trap("east", kind="iron"))
    d.set(5, 3, z, "waxed_copper_block"), d.box(5, 4, z, 5, 5, z, "iron_bars")
d.box(5, 1, 16, 5, 1, 17, "iron_bars"), d.set(5, 1, 17, "cauldron")
# Labels and crates, near the dock
d.box(11, 1, 21, 13, 1, 21, "wood_slab[type=top]")
d.set(11, 2, 21, cans(4, "red")), d.set(12, 2, 21, "red_carpet"), d.set(13, 2, 21, cans(3))
d.loot(10, 1, 21, "shop", "north")
d.box(15, 1, 20, 16, 1, 21, "barrel[facing=up]"), d.set(15, 2, 21, "barrel[facing=up]"), d.set(16, 2, 21, cans(4, "red")), d.set(15, 3, 21, cans(4, "red")), d.set(15, 2, 20, cans(4))
# The east end: bins and scales below, the foreman's office on top
d.box(24, 4, 13, 28, 4, 21, "floor"), d.box(24, 4, 13, 24, 4, 21, log("wood_beam", "z"))
d.box(24, 1, 15, 24, 3, 15, "wood_beam"), d.box(24, 1, 20, 24, 3, 20, "wood_beam")
for x in (26, 27, 28):
    d.set(x, 1, 21, POT if x == 27 else "barrel[facing=up]")
d.box(25, 1, 13, 26, 1, 14, "packed_ice"), d.box(25, 1, 14, 26, 1, 14, "wood_slab[type=top]"), d.set(27, 1, 13, "barrel[facing=up]"), d.set(28, 1, 13, "barrel[facing=up]"), d.set(28, 2, 13, POT)
d.set(28, 1, 19, "smooth_stone"), d.set(28, 2, 19, "heavy_weighted_pressure_plate")
d.flight(20, 1, 13, "east", 4)
d.box(20, 7, 13, 23, 7, 13, stairs("roof", "south"))        # the stairs had opened the roof
d.box(24, 5, 14, 24, 5, 21, PAINT), d.box(24, 6, 14, 24, 7, 21, "glass_pane")
for z in (14, 17, 21):
    d.box(24, 5, z, 24, 6 if z != 17 else 8, z, "wood_beam")
for z, y in ((14, 7), (15, 8), (16, 8), (18, 8), (19, 8), (20, 7)):
    d.set(24, y, z, "glass_pane")
d.set(24, 7, 21, stairs("roof", "north"))
d.set(26, 5, 17, "wood_slab[type=top]"), d.set(26, 5, 18, "wood_slab[type=top]"), d.set(27, 5, 18, stairs("wood", "east"))
d.set(26, 6, 17, "candle[candles=1,lit=false]"), d.set(26, 6, 18, "white_carpet")
d.box(25, 4, 15, 28, 4, 20, "green_terracotta")
d.box(28, 5, 15, 28, 6, 15, "bookshelf"), d.set(28, 5, 16, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_4_occupied=true]")
d.loot(28, 5, 20, "office", "west"), d.set(25, 5, 21, "potted_fern")
for x in (12, 17, 21):                                   # lamps on the ties
    d.set(x - 3 if x == 12 else x - 3 if x == 17 else 19, 5, 15 if x != 17 else 19, "redstone_lamp")

# ---------------------------------------------------------------- boiler house and chimney

d.box(4, 0, 6, 11, 0, 11, "polished_andesite")
d.walls(4, 1, 6, 11, 4, 12, lambda x, y, z: None if z == 12 else "foundation" if y == 1 else "wall")
d.box(4, 5, 6, 11, 5, 11, "flat_roof")
d.box(3, 5, 5, 12, 5, 5, slab("trim")), d.box(3, 5, 5, 3, 5, 10, slab("trim")), d.box(12, 5, 5, 12, 5, 10, slab("trim"))
d.box(4, 5, 6, 11, 5, 6, "wall"), d.box(4, 5, 6, 4, 5, 10, "wall"), d.box(11, 5, 6, 11, 5, 10, "wall")
d.box(5, 1, SZ1, 8, 4, SZ1, "white_concrete"), d.box(10, 1, SZ1, 11, 4, SZ1, "white_concrete")
d.clear(9, 1, SZ1, 9, 2, SZ1)
d.set(9, 3, SZ1, "wood_beam")
d.clear(11, 1, 9, 11, 2, 9), d.door(11, 1, 9, "west")
d.box(4, 3, 8, 4, 4, 9, "glass_pane"), d.box(3, 2, 8, 3, 2, 9, slab("trim", top=True))
d.box(10, 3, 6, 10, 4, 6, "glass_pane")
d.box(5, 1, 7, 8, 2, 8, "bricks"), d.box(5, 3, 7, 8, 3, 8, "waxed_weathered_cut_copper")     # the boiler
d.set(6, 1, 8, "blast_furnace[facing=south,lit=false]"), d.set(7, 1, 8, "blast_furnace[facing=south,lit=false]")
d.set(8, 4, 8, "waxed_copper_block"), d.box(8, 4, 9, 8, 4, 11, "waxed_lightning_rod[facing=south]")
d.box(5, 1, 11, 6, 1, 11, "coal_block"), d.set(5, 2, 11, "coal_block"), d.set(5, 1, 10, "coal_block")
d.loot(10, 1, 11, "tools", "west")
for y in range(1, 28):                                   # the chimney: a square foot, then a taper and a crown
    r = 2 if y <= 5 else 1
    block = "foundation" if y <= 5 or y in (24, 25) else "bricks"     # bricks everywhere: no chimney is made of boards
    d.walls(6 - r, y, 3 - r, 6 + r, y, 3 + r, block)
    if 6 < y < 14:
        for x, z in ((4, 3), (8, 3), (6, 1), (6, 5)):
            d.set(x, y, z, "bricks" if y < 13 else stairs("trim", {(4, 3): "east", (8, 3): "west", (6, 1): "south", (6, 5): "north"}[x, z]))
d.box(4, 25, 1, 8, 25, 5, lambda x, y, z: slab("trim") if max(abs(x - 6), abs(z - 3)) == 2 else None)
for x, z in ((5, 2), (7, 2), (5, 4), (7, 4)):
    d.set(x, 28, z, slab("trim"))
for x in range(4, 9):
    for z in range(1, 6):
        if max(abs(x - 6), abs(z - 3)) == 2 and (x, z) not in ((6, 5),) and d.get(x, 6, z) is None or max(abs(x - 6), abs(z - 3)) == 2 and d.get(x, 6, z) == "foundation":
            d.set(x, 6, z, slab("trim"))
for y in (10, 17, 22):                                   # iron hoops
    d.walls(5, y, 2, 7, y, 4, "foundation")

# ---------------------------------------------------------------- smokehouse

d.box(14, 0, 3, 18, 0, 8, "cobbles")
d.walls(14, 1, 3, 18, 6, 8, lambda x, y, z: "foundation" if y == 1 else "wood_log" if x in (14, 18) and z in (3, 8) else "wood")
d.gable_roof(13, 2, 19, 9, 6, ridge="z", gable="wood")
d.clear(16, 1, 8, 16, 2, 8), d.door(16, 1, 8, "north", open=True)
for z in (4, 6):                                         # louvres high up
    for x, side in ((13, "west"), (19, "east")):
        d.set(x, 5, z, trap(side))
        d.set(x, 5, z + 1, trap(side))
d.clear(16, 9, 5, 16, 9, 6)
for z in (4, 7):                                         # the cowl
    d.box(15, 9, z, 17, 10, z, "wood")
for x, side in ((15, "west"), (17, "east")):
    d.box(x, 10, 5, x, 10, 6, trap(side, kind="wood")), d.box(x, 9, 5, x, 9, 6, "roof")
for z in range(4, 8):
    d.set(15, 11, z, stairs("roof", "east")), d.set(17, 11, z, stairs("roof", "west")), d.set(16, 11, z, "roof"), d.set(16, 12, z, slab("roof"))
for z in (4, 6):                                         # rods full of fish, already smoked
    for y in (4, 6):
        d.box(15, y, z, 17, y, z, "wood_log[axis=x]")
        for x in (15, 16, 17):
            if rnd.random() < 0.85:
                d.set(x, y - 1, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")
d.set(15, 1, 5, "campfire[lit=false]"), d.set(17, 1, 5, "campfire[lit=false]"), d.set(15, 1, 4, "composter"), d.loot(17, 1, 4, "kitchen", "south")
d.box(12, 1, 3, 12, 2, 6, "wood_log[axis=x]")
d.set(12, 3, 4, "wood_log[axis=x]"), d.set(12, 3, 5, "wood_log[axis=x]")

# ---------------------------------------------------------------- ice house, thick walls under turf

d.box(21, 0, 1, 29, 0, 8, "foundation")
d.box(21, 1, 1, 29, 4, 8, "wall")
d.walls(21, 1, 1, 29, 1, 8, "foundation")
d.box(21, 5, 1, 29, 5, 8, lambda x, y, z: slab("trim") if x in (21, 29) or z in (1, 8) else "grass")
d.box(23, 6, 3, 27, 6, 6, "grass")
d.box(24, 1, 8, 26, 4, 9, "foundation"), d.box(24, 4, 9, 26, 4, 9, slab("trim"))              # its low porch
d.clear(23, 1, 3, 27, 3, 6), d.clear(25, 1, 7, 25, 2, 9)
d.door(25, 1, 8, "north", open=True)
d.box(23, 0, 3, 27, 0, 6, "coarse_dirt")
ICE = lambda x, y, z: rnd.choice(["packed_ice", "packed_ice", "packed_ice", "blue_ice", "snow_block"])
d.box(23, 1, 3, 23, 3, 6, ICE), d.box(24, 1, 3, 26, 2, 3, ICE), d.set(24, 3, 3, "packed_ice"), d.box(24, 1, 4, 24, 1, 4, ICE)
d.set(27, 1, 6, "packed_ice"), d.set(27, 1, 5, "barrel[facing=up]"), d.set(27, 2, 5, "barrel[facing=up]")
# behind the ice, a niche that was never on the plans
d.clear(28, 1, 3, 28, 2, 3), d.loot(28, 1, 3, "treasure", "west")
d.set(27, 1, 4, "packed_ice")
d.set(25, 7, 4, "wood_fence"), d.set(25, 8, 4, trap("north", open=False))                      # vent

# ---------------------------------------------------------------- net loft over the boat shop

d.box(LX1, 0, LZ1, LX2, 0, LZ2, "coarse_dirt"), d.box(LX1 + 1, 0, LZ1 + 1, LX2 - 1, 0, LZ2 - 1, lambda x, y, z: "floor" if rnd.random() < 0.85 else "coarse_dirt")
d.walls(LX1, 1, LZ1, LX2, 4, LZ2, lambda x, y, z: "foundation" if y == 1 else "wall")
d.walls(LX1, 5, LZ1, LX2, 8, LZ2, "wood")
d.gable_roof(LX1 - 1, LZ1 - 1, LX2 + 1, LZ2 + 1, 8, ridge="z", gable="wood")
d.box(LX1 + 1, 5, LZ1 + 1, LX2 - 1, 5, LZ2 - 1, "floor")
d.walls(LX1, 5, LZ1, LX2, 5, LZ2, "wood_beam[axis=x]")
for z in range(LZ1, LZ2 + 1):
    d.set(LX1, 5, z, log("wood_beam", "z")), d.set(LX2, 5, z, log("wood_beam", "z"))
for x in (LX1, LX2):
    for z in (LZ1, LZ2, 14):
        d.box(x, 6, z, x, 8, z, "wood_beam")
for z in range(LZ1, LZ2 + 1, 5):                         # brackets under the jetty of the loft
    d.set(LX1 - 1, 5, z, stairs("wood", "east", top=True)), d.set(LX2 + 1, 5, z, stairs("wood", "west", top=True))
# big doors to the yard, both open
d.clear(36, 1, LZ2, 39, 4, LZ2), d.box(36, 4, LZ2, 39, 4, LZ2, log("wood_beam", "x"))
d.box(34, 1, LZ2 + 1, 35, 3, LZ2 + 1, PAINT), d.box(40, 1, LZ2 + 1, 41, 3, LZ2 + 1, PAINT)
# loft door with its hoist
d.clear(37, 6, LZ2, 38, 8, LZ2)
d.box(36, 6, LZ2 + 1, 36, 8, LZ2 + 1, trap("south", kind="warped")), d.box(39, 6, LZ2 + 1, 39, 8, LZ2 + 1, trap("south", kind="warped"))
d.box(37, 5, LZ2 + 1, 38, 5, LZ2 + 1, slab("wood", top=True))
d.box(37, 11, LZ2 - 2, 37, 11, LZ2 + 3, log("wood_beam", "z"))
d.box(37, 7, LZ2 + 3, 37, 10, LZ2 + 3, "iron_chain[axis=y]"), d.set(37, 6, LZ2 + 3, POT)
d.set(35, 9, LZ2, "glass_pane"), d.set(40, 9, LZ2, "glass_pane")
for x, side in ((LX1, "west"), (LX2, "east")):
    out = x + (1 if side == "east" else -1)
    for z in (11, 16):
        d.box(x, 7, z, x, 7, z + 1, "glass_pane"), d.box(x, 3, z, x, 3, z + 1, "glass_pane")
        d.box(out, 2, z, out, 2, z + 1, slab("trim", top=True))
d.box(36, 7, LZ1, 39, 8, LZ1, "glass_pane"), d.box(36, 3, LZ1, 39, 3, LZ1, "glass_pane")
d.clear(LX1, 1, 14, LX1, 2, 14), d.door(LX1, 1, 14, "east", open=True)
# floats hung along the front, and coils of rope
for x, c in ((34, "orange"), (41, "white")):
    d.set(x, 4, LZ2 + 1, "iron_chain[axis=y]"), d.set(x, 3, LZ2 + 1, c + "_wool")
# boat shop
d.flight(34, 1, 15, "north", 5)
d.box(35, 6, 11, 35, 6, 15, "wood_fence"), d.set(34, 6, 16, "wood_fence")
d.box(41, 1, 11, 41, 1, 16, "wood_slab[type=top]")
d.set(41, 1, 11, "smithing_table"), d.set(41, 1, 14, "crafting_table"), d.set(41, 1, 16, "grindstone[face=floor,facing=west]"), d.set(41, 2, 13, "candle[candles=2,lit=false]")
d.loot(41, 1, 10, "tools", "west"), d.set(40, 1, 10, "anvil[facing=east]")
for z in range(11, 17):                                  # a dinghy, open to the sky, two strakes not yet painted
    if z in (11, 16):
        d.set(38, 1, z, stairs("warped", "south" if z == 11 else "north", top=True)), d.set(38, 2, z, slab("wood")) if z == 11 else None
    else:
        d.set(37, 1, z, stairs("birch" if z in (13, 14) else "warped", "east", top=True)), d.set(39, 1, z, stairs("warped", "west", top=True))
        d.set(38, 1, z, slab("wood", top=z == 13))
d.box(35, 1, 10, 35, 1, 12, "birch_planks"), d.set(35, 2, 11, "birch_slab[type=bottom]")
d.set(36, 1, 10, "cauldron")
# loft: nets hung to dry, one being mended, a hammock
for z in (10, 13, 16):
    d.box(LX1 + 1, 9, z, LX2 - 1, 9, z, log("wood_beam", "x"))
for z, xs in ((10, (37, 38, 39, 40)), (13, (39, 40, 41)), (16, (37, 38, 39))):
    for x in xs:
        d.box(x, 6 if (x + z) % 3 else 7, z, x, 8, z, NET)
d.set(36, 6, 17, stairs("wood", "west")), d.set(41, 6, 18, "barrel[facing=up]")
d.set(40, 6, 18, "loom[facing=north]"), d.set(41, 7, 18, "white_carpet")
d.set(35, 6, 18, "brown_wool"), d.set(34, 6, 18, "brown_wool"), d.set(34, 7, 18, "white_carpet")
d.loot(41, 6, 11, "warehouse", "west")
for x, z in ((38, 11), (39, 11), (40, 11), (38, 12), (39, 12), (40, 12), (40, 14), (41, 14)):
    d.set(x, 6, z, "white_carpet" if x + z != 51 else "light_gray_carpet")                      # a sail spread out to be patched
for x, y, z, block in ((41, 6, 15, "hay_block"), (41, 6, 16, "orange_wool"), (41, 7, 16, "white_wool"), (41, 6, 17, "orange_wool"), (41, 6, 10, POT), (41, 7, 10, POT)):
    d.set(x, y, z, block)
d.set(37, 14, LZ2, "wood_fence"), d.set(37, 15, LZ2, "lightning_rod[facing=up]")

# Racks for the nets behind the loft
for z in (2, 5):
    for x in (32, 36, 40):
        d.box(x, 1, z, x, 3, z, "wood_fence")
    d.box(32, 4, z, 40, 4, z, log("wood_beam", "x"))
    for x in (33, 34, 35, 37, 38, 39):
        if (x, z) not in ((35, 2), (37, 5)):
            d.box(x, 2 if (x * z) % 4 else 1, z, x, 3, z, NET)
for x in (33, 35, 38):                                   # and a rack of split fish
    d.set(x, 3, 7, "pointed_dripstone[thickness=tip,vertical_direction=down]")
d.box(32, 4, 7, 40, 4, 7, log("wood_beam", "x")), [d.box(x, 1, 7, x, 3, 7, "wood_fence") for x in (32, 40)]
for x in (34, 36, 37, 39):
    d.set(x, 3, 7, "pointed_dripstone[thickness=tip,vertical_direction=down]")

# ---------------------------------------------------------------- the tin

TX, TZ = TIN
for dx in (-3, 3):
    for dz in (-3, 3):
        d.set(TX + dx, 1, TZ + dz, "foundation"), d.box(TX + dx, 2, TZ + dz, TX + dx, 7, TZ + dz, "wood_beam")
for a in (-3, 3):                                        # braces and ties
    d.box(TX - 2, 5, TZ + a, TX + 2, 5, TZ + a, "wood_fence"), d.box(TX + a, 5, TZ - 2, TX + a, 5, TZ + 2, "wood_fence")
    for s, side in ((-2, "west"), (2, "east")):
        d.set(TX + s, 7, TZ + a, stairs("wood", side, top=True))
        d.set(TX + a, 7, TZ + s, stairs("wood", "north" if s < 0 else "south", top=True))
d.cylinder(TX, 8, TZ, 4.4, 8, "wood")
d.cylinder(TX, 9, TZ, 4.2, 9, "iron_block")
d.cylinder(TX, 9, TZ, 3.2, 9, "light_gray_concrete")
FISH = {14: "...##..", 13: "#.####.", 12: "#####E#", 11: "#.####.", 10: "...##.."}


def label(x, y, z):
    if z > TZ and TX - 3 <= x <= TX + 3:
        mark = FISH[y][x - TX + 3]
        return "white_concrete" if mark == "#" else "tinted_glass" if mark == "E" else "red_concrete"
    return "red_concrete"


d.cylinder(TX, 10, TZ, 4.2, 14, label, inner=3.2)
d.cylinder(TX, 15, TZ, 4.2, 15, "iron_block", inner=3.2)
for k in range(9):                                       # the lid, peeled back and leaning
    y, z = 16 + k, TZ - 4 - k // 3
    for x in range(TX - 4, TX + 5):
        r = math.hypot(x - TX, k - 4)
        if r <= 4.3:
            d.set(x, y, z, "iron_block" if r > 3.2 or r < 0.5 else "light_gray_concrete")
            if k % 3 == 2 and k < 8:
                d.set(x, y, z - 1, "light_gray_concrete")
d.box(TX - 2, 16, TZ - 4, TX + 2, 16, TZ - 4, "iron_block")
d.box(TX, 1, TZ, TX, 7, TZ, "wood_beam")
d.box(TX, 1, TZ + 1, TX, 9, TZ + 1, "ladder[facing=south]")
d.box(TX, 8, TZ, TX, 9, TZ, "wood_beam")
# who lives in a tin
d.bed(TX - 3, 10, TZ, "north", "cyan")
d.set(TX - 2, 10, TZ - 2, "barrel[facing=up]"), d.set(TX - 2, 11, TZ - 2, "candle[candles=2,lit=false]")
d.loot(TX - 1, 10, TZ - 3, "home", "south"), d.set(TX, 10, TZ - 3, "barrel[facing=up]"), d.set(TX, 11, TZ - 3, cans(4)), d.set(TX + 1, 10, TZ - 3, cans(4, "red"))
d.set(TX + 2, 10, TZ + 2, "wood")                        # a box to stand on, behind the eye of the fish
d.box(TX + 3, 10, TZ, TX + 3, 15, TZ, "ladder[facing=west]")
for x in range(TX - 3, TX + 3):                          # a tarpaulin over the bed end
    for z in range(TZ - 3, TZ):
        if math.hypot(x - TX, z - TZ) <= 3.2:
            d.set(x, 14, z, "cyan_wool")
d.set(TX - 2, 14, TZ, "iron_chain[axis=z]")
# under it: the washing trough and a line
d.box(TX - 2, 1, TZ - 3, TX + 1, 1, TZ - 3, "water_cauldron[level=1]")
d.set(TX - 3, 1, TZ + 1, "wood_log[axis=z]"), d.set(TX - 3, 1, TZ, "wood_log[axis=z]")

# ---------------------------------------------------------------- the boat

BZ, BOW, STERN = 33, 25, 41


def beam(x, y):
    """Half the width of the hull here, or -1 where there is none."""
    t = x - BOW - {2: 3, 3: 2, 4: 1}.get(y, 0)
    if t < 0 or x > STERN - (1 if y < 4 else 0):
        return -1
    wide = min({2: 1, 3: 2}.get(y, 3), (t + 1) // 2)
    return min(wide, 2) if x == STERN else wide


for y in range(2, 7):
    for x in range(BOW, STERN + 1):
        w = beam(x, y)
        for z in range(BZ - w, BZ + w + 1) if w >= 0 else ():
            shell = abs(z - BZ) == w or beam(x - 1, y) < abs(z - BZ) or beam(x + 1, y) < abs(z - BZ)
            if y == 2:
                d.set(x, y, z, "red_terracotta")
            elif shell:
                d.set(x, y, z, "red_terracotta" if y == 3 else "pale_oak_planks" if y == 4 else PAINT if y == 5 else "wood_slab[type=bottom]")
            elif y == 5:
                d.set(x, y, z, "floor")
d.set(BOW, 6, BZ, "wood"), d.set(BOW, 7, BZ, slab("wood"))
d.box(26, 3, BZ, 26, 4, BZ, "wood_beam"), d.box(27, 2, BZ, 27, 3, BZ, "wood_beam")             # stem
for x in (29, 33, 37, 40):                               # blocks and props
    d.box(x, 1, BZ - 1, x, 1, BZ + 1, "wood_log[axis=z]")
for x in (31, 38):
    d.box(x, 1, BZ - 3, x, 2, BZ - 3, "wood_fence"), d.box(x, 1, BZ + 3, x, 2, BZ + 3, "wood_fence")
d.set(STERN, 3, BZ, "iron_block"), d.set(STERN, 2, BZ, trap("east", kind="iron"))              # rudder and screw
# south side: old planks off, ribs showing, new planks going on
for x in range(30, 38):
    for y in (3, 4, 5):
        z = BZ + beam(x, y)
        if x in (30, 33, 36):
            d.set(x, y, z, "wood_beam")
        elif y == 3 and x > 33 or y == 5 and x > 33:
            d.set(x, y, z, "birch_planks")
        elif y == 5:
            pass
        else:
            d.clear(x, y, z, x, y, z)
d.set(35, 4, BZ + 3, "birch_planks")
d.set(32, 1, BZ + 3, "barrel[facing=up]"), d.set(32, 2, BZ + 2, "wood")
# hold: stores for a long trip
d.box(38, 3, BZ - 1, 38, 4, BZ + 1, "barrel[facing=west]"), d.set(37, 3, BZ - 1, "barrel[facing=up]"), d.loot(37, 3, BZ + 1, "warehouse", "west")
d.set(29, 3, BZ, "barrel[facing=up]")
# hatch where the engine will go
d.clear(30, 5, BZ - 1, 31, 5, BZ)
d.box(30, 6, BZ - 2, 31, 6, BZ - 2, trap("north", kind="wood"))
# wheelhouse
d.walls(36, 6, BZ - 2, 39, 8, BZ + 2, lambda x, y, z: "pale_oak_planks" if y != 7 or x in (36, 39) and abs(z - BZ) == 2 else "glass_pane")
d.box(35, 9, BZ - 2, 39, 9, BZ + 2, slab("wood")), d.box(35, 9, BZ - 2, 35, 9, BZ + 2, slab(PAINT.replace("_planks", "")))
d.clear(36, 6, BZ + 1, 36, 7, BZ + 1), d.door(36, 6, BZ + 1, "east", material="warped", open=True)
d.set(37, 6, BZ - 1, "wood_slab[type=top]"), d.set(37, 7, BZ - 1, "white_carpet"), d.set(37, 6, BZ, "wood_fence"), d.set(37, 7, BZ, trap("west"))
d.loot(38, 6, BZ - 1, "medical", "south")
d.box(39, 9, BZ, 39, 12, BZ, "wood_fence"), d.box(38, 10, BZ, 38, 10, BZ, "iron_block")
# mast and stays
d.box(33, 6, BZ, 33, 15, BZ, "wood_beam"), d.set(33, 16, BZ, slab("wood"))
d.box(34, 10, BZ, 37, 10, BZ, "wood_fence")
d.set(32, 13, BZ, trap("west", kind="wood"))
# the way aboard, from the north
d.flight(38, 1, 28, "west", 5)
d.box(32, 5, 28, 33, 5, 29, "wood"), d.box(32, 1, 28, 32, 4, 28, "wood_fence"), d.box(32, 6, 28, 32, 6, 29, "wood_fence")
d.clear(33, 6, BZ - 3, 33, 6, BZ - 3)
# trestles, new planks, paint
d.box(35, 1, 37, 39, 1, 37, "wood_slab[type=top]")
d.set(36, 2, 37, "cauldron"), d.set(38, 2, 37, "white_candle[candles=2,lit=false]")
d.box(28, 1, 38, 33, 1, 39, "birch_planks"), d.box(28, 2, 39, 32, 2, 39, "birch_slab[type=bottom]")

d.set(35, 1, 40, "wood_fence"), d.set(38, 1, 40, "wood_fence"), d.box(35, 2, 40, 38, 2, 40, slab("wood"))

# ---------------------------------------------------------------- the crane, holding the engine over the hatch

CX, CZ = 30, 26
d.box(CX - 1, 1, CZ - 1, CX + 1, 1, CZ + 1, "foundation")
d.box(CX, 2, CZ, CX, 14, CZ, "wood_beam")
d.line(CX, 9, CZ + 1, CX, 15, BZ + 1, log("wood_beam", "z"))
d.set(CX, 15, CZ, slab("wood"))
d.line(CX, 16, CZ, CX, 16, BZ, "iron_chain[axis=z]"), d.set(CX, 15, CZ, "wood_beam"), d.set(CX, 16, CZ, "wood_beam"), d.set(CX, 16, BZ, "wood_beam")
d.box(CX, 10, BZ, CX, 13, BZ, "iron_chain[axis=y]"), d.set(CX, 14, BZ, "iron_block")
d.set(CX, 9, BZ, "iron_block"), d.set(CX, 8, BZ, "blast_furnace[facing=south,lit=false]"), d.set(CX + 1, 8, BZ, "piston[facing=east]")
d.set(CX - 1, 2, CZ, "grindstone[face=floor,facing=west]"), d.set(CX, 3, CZ - 1, "lever[face=wall,facing=north]")

# ---------------------------------------------------------------- the truck at the dock, crab pots, odds and ends

for z in (28, 32):                                       # wheels
    for x in (14, 17):
        d.set(x, 1, z, "black_concrete")
d.box(15, 1, 27, 16, 1, 33, "gray_concrete")
d.box(14, 2, 27, 17, 2, 30, "wood_slab[type=bottom]")
d.box(14, 2, 31, 17, 2, 33, "orange_terracotta"), d.box(14, 3, 31, 17, 3, 31, "orange_terracotta")
d.box(14, 3, 32, 17, 3, 32, "glass_pane"), d.box(14, 4, 31, 17, 4, 32, "brown_terracotta")
d.set(14, 1, 33, "light_gray_concrete"), d.set(17, 1, 33, "light_gray_concrete"), d.box(15, 1, 34, 16, 1, 34, trap("south", kind="iron"))
d.set(16, 2, 27, "barrel[facing=up]"), d.set(16, 3, 27, cans(4, "red")), d.set(14, 2, 29, "barrel[facing=up]")


def pots(x, z, h):
    d.box(x, 1, z, x, h, z, POT)
    d.set(x, h + 1, z, rnd.choice([slab("wood"), "brown_carpet", slab("wood")]))


for x, z, h in ((26, 41, 1), (27, 41, 2), (28, 41, 2), (29, 42, 1), (31, 42, 1), (40, 23, 2), (41, 23, 2), (41, 24, 1), (42, 22, 1), (13, 38, 1), (2, 24, 2), (2, 25, 1), (1, 24, 1)):
    pots(x, z, h)
for x, z, c in ((30, 42, "orange_wool"), (25, 41, "white_wool"), (42, 23, "orange_wool")):
    d.set(x, 1, z, c), d.set(x, 2, z, "wood_fence")
# by the back door
d.set(20, 1, 11, "barrel[facing=up]"), d.set(19, 1, 11, "flower_pot")
# the grass coming back
for x in range(S):
    for z in range(S):
        if d.get(x, 1, z) is None:
            under, r = d.get(x, 0, z), rnd.random()
            if under == "grass" and r < 0.4:
                d.set(x, 1, z, rnd.choice(["short_grass"] * 6 + ["fern", "oxeye_daisy", "wood_leaves[persistent=true]"]))
            elif under == "coarse_dirt" and r < 0.08 and all(d.get(x, y, z) is None for y in range(1, 8)):
                d.set(x, 1, z, "short_grass" if r < 0.06 else "dead_bush")

d.save()
