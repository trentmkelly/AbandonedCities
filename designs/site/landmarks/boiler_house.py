"""Heat and water for the glasshouses: one slim chimney, seen from everywhere, and a water tower beside it.

  North   the rain basin, pipes on stilts that leave to the north and to the east
  Middle  the boiler house: three boilers, a catwalk over them, three pumps of which one has been mended over and over | flue and chimney | coal
  South   yard and road | the water tower, with the stoker's hut between its legs

  Ways up: inside over the catwalk, across the flue and up the rungs of the chimney; or the other way, down through it.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs

d = Design("boiler_house", "Boiler house", size=31, world="site")
LIME, WHITE, PALE, GREY, BLACK = "lime_concrete", "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
LAMP, BARS, STEEL, GLASS = "redstone_lamp", "iron_bars", "polished_andesite", "glass_pane"
DECK = "iron_trapdoor[facing=north,half=top,open=false]"
PIPE = "smooth_quartz"
CX, CZ = 22, 11                                                       # The chimney
TX, TZ = 25, 23                                                       # The water tower
X1, X2, Z1, Z2 = 3, 17, 9, 25                                        # The boiler house


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def chance(x, y, z, salt=0):
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + salt * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65536


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 30, 0, 30, lambda x, y, z: "cobbles" if chance(x // 2, 0, z // 2, 1) < 0.55 else "paving" if chance(x, 0, z, 2) < 0.5 else "gravel")
d.box(8, 0, 26, 17, 0, 30, "paving")
d.box(12, 0, 26, 18, 0, 30, "road")
d.box(0, 0, 0, 1, 0, 30, "grass")
d.box(0, 0, 28, 7, 0, 30, "grass")
d.box(19, 0, 29, 30, 0, 30, "grass")

# ------------------------------------------------------------------------------------------------ The rain basin

d.dig(3, -3, 1, 14, 0, 6)
d.box(2, -4, 0, 15, -4, 7, "foundation")
d.walls(2, -3, 0, 15, 0, 7, "foundation")
d.box(3, -3, 1, 14, 0, 6, "water")
d.walls(2, 1, 0, 15, 1, 7, slab("trim"))
for x in range(3, 15):
    for z in range(1, 7):
        c = chance(x, 0, z, 3)
        if c < 0.12:
            d.set(x, 1, z, "lily_pad")
        elif c > 0.8:
            d.set(x, -3, z, "seagrass")
d.box(8, 1, 0, 9, 1, 7, slab("wood"))                                 # A plank across, with the gauge
d.set(8, 1, 3, slab("wood"))
d.box(7, -3, 3, 7, 1, 3, WHITE)
for y in (-3, -1, 1):
    d.set(7, y, 3, LIME)
d.set(7, 2, 3, slab("smooth_stone"))
for x in (5, 12):                                                     # Two pipes lift the water into the house
    d.box(x, -2, 6, x, 2, 6, STEEL)
    d.box(x, 2, 7, x, 2, 9, log("quartz_pillar", "z"))
    d.set(x, 2, 6, LIME)

# ------------------------------------------------------------------------------------------------ The boiler house

d.box(X1, 0, Z1, X2, 0, Z2, lambda x, y, z: "smooth_stone" if (x + z) % 5 else STEEL)
d.walls(X1, 1, Z1, X2, 9, Z2, "wall")
d.walls(X1, 1, Z1, X2, 2, Z2, "foundation")
d.walls(X1, 6, Z1, X2, 6, Z2, "trim")
ridge = d.gable_roof(X1 - 1, Z1 - 1, X2 + 1, Z2 + 1, 9, ridge="z")
for z in range(Z1, Z2 + 1, 4):                                        # Piers between tall windows
    for x, out in ((X1, -1), (X2, 1)):
        d.box(x + out, 1, z, x + out, 7, z, "accent")
        d.box(x + out, 1, z, x + out, 2, z, "foundation")
        d.set(x + out, 8, z, stairs("trim", "east" if out < 0 else "west"))
        if z < Z2:
            for zz in range(z + 1, z + 4):
                if x == X2 and zz in (10, 11, 12, 18):
                    continue
                for y in (3, 4, 5, 7, 8):
                    d.set(x, y, zz, GLASS)
                d.set(x + out, 2, zz, slab("trim", top=True))
for x in (X1, 7, 13, X2):                                             # The front: piers, a gate, an arch of glass in the gable
    d.box(x, 1, Z2 + 1, x, 8, Z2 + 1, "accent")
    d.box(x, 1, Z2 + 1, x, 2, Z2 + 1, "foundation")
    d.set(x, 9, Z2 + 1, stairs("trim", "north"))
    d.box(x, 1, Z1 - 1, x, 8, Z1 - 1, "accent") if x not in (5, 12) else None
    d.set(x, 9, Z1 - 1, stairs("trim", "south"))
for x in range(6, 15):
    for y in range(7, 15):
        if math.hypot(x - 10, max(0, y - 10)) <= 4.3:
            edge = math.hypot(x - 10, max(0, y - 10)) > 3.4 or y == 7
            for z in (Z1, Z2):
                d.set(x, y, z, "trim" if edge else WHITE if x in (8, 12) or y == 10 else "glass")
for x in range(8, 13):
    for y in range(1, 6):
        d.set(x, y, Z2, "trim" if x in (8, 12) or y == 5 else "air")
d.box(13, 1, Z2 - 1, 15, 4, Z2 - 1, lambda x, y, z: LIME if y == 3 else "wood")  # The gate, rolled aside
d.box(9, 5, Z2 - 1, 15, 5, Z2 - 1, log("polished_basalt", "x"))
d.set(10, 6, Z2 + 1, LAMP)
d.box(9, 7, Z2 + 1, 11, 7, Z2 + 1, slab("trim"))
d.box(9, 17, 13, 11, 18, 21, lambda x, y, z: BARS if x != 10 and z % 4 != 1 else "trim" if x != 10 else None)  # Louvres on the ridge
d.box(10, 17, 13, 10, 18, 13, "trim")
d.box(10, 17, 21, 10, 18, 21, "trim")
d.clear(10, 17, 14, 10, 17, 20)
d.box(8, 19, 12, 12, 19, 22, slab("roof"))
d.box(10, 19, 12, 10, 19, 22, "roof")
d.box(10, 20, 12, 10, 20, 22, slab("roof"))
for z in (13, 17, 21):                                                # Trusses
    d.box(X1 + 1, 9, z, X2 - 1, 9, z, log("polished_basalt", "x"))
    d.box(10, 10, z, 10, 15, z, chain())
    for x in (6, 14):
        d.set(x, 8, z, chain())
        d.set(x, 7, z, LAMP)


def boiler(x, z1, z2, cold=True):
    """A horizontal boiler, three thick, in white with lime rings, its doors towards the south."""
    d.box(x, 1, z1, x + 2, 1, z2, "bricks")
    for z in range(z1, z2 + 1):
        ring = LIME if (z - z1) % 3 == 0 else WHITE
        d.box(x, 2, z, x + 2, 3, z, ring)
        d.set(x, 4, z, stairs("smooth_quartz", "east"))
        d.set(x + 2, 4, z, stairs("smooth_quartz", "west"))
        d.set(x + 1, 4, z, ring)
    d.set(x, 1, z2 + 1, "iron_trapdoor[facing=south,half=bottom,open=true]")
    d.set(x + 2, 1, z2 + 1, "iron_trapdoor[facing=south,half=bottom,open=true]")
    d.set(x + 1, 1, z2, "blast_furnace[facing=south,lit=false]")
    d.set(x + 1, 2, z2, "blast_furnace[facing=south,lit=false]")
    d.set(x, 2, z2, BLACK)
    d.set(x + 2, 2, z2, BLACK)
    d.set(x + 1, 3, z2, "target")
    d.set(x + 1, 3, z2 + 1, None)
    d.set(x, 3, z2 + 1, "stone_button[face=wall,facing=south]")
    d.set(x + 2, 3, z2 + 1, "lever[face=wall,facing=south]")


BOILERS = (4, 9, 14)
for x in BOILERS:
    boiler(x, 11, 16)
    d.set(x + 1, 4, 10, STEEL)                                        # Smoke leaves at the back
    d.box(x + 1, 1, 10, x + 1, 3, 10, "andesite_wall")
d.box(4, 5, 10, 16, 5, 10, STEEL)
d.box(4, 4, 10, 16, 4, 10, lambda x, y, z: d.get(x, y, z) or slab(STEEL, top=True))
# The catwalk goes over the boilers
for x in range(4, 17):
    for z in (12, 13):
        d.set(x, 5, z, DECK if x not in (4, 8, 12, 16) else STEEL)
for x in range(4, 17):
    if d.get(x, 6, 14) is None:
        d.set(x, 5, 14, slab(STEEL, top=True))
        d.set(x, 6, 14, BARS)
d.flight(7, 1, 18, "north", 5, material="polished_andesite", under="polished_andesite")
d.clear(7, 6, 14, 7, 9, 14)
d.set(7, 5, 14, STEEL)
for z in range(15, 18):
    for x in (8,):
        y = 19 - z
        if d.get(x, y + 1, z) is None:
            d.set(x, y + 1, z, BARS)
d.set(5, 5, 15, "andesite_wall"), d.set(10, 5, 15, "andesite_wall"), d.set(15, 5, 15, "andesite_wall")
# Steam main: white with lime flanges, along the east wall and out
d.box(4, 7, 15, 17, 7, 15, lambda x, y, z: LIME if x in (5, 10, 15) else log("quartz_pillar", "x"))
for x in (5, 10, 15):
    d.box(x, 5, 15, x, 6, 15, "andesite_wall")
d.clear(7, 7, 15, 7, 9, 15)
d.box(6, 8, 15, 8, 8, 15, log("quartz_pillar", "x"))
d.set(6, 7, 15, PIPE), d.set(8, 7, 15, PIPE)

# ---- The pumps
d.box(4, 0, 19, 16, 0, 23, lambda x, y, z: LIME if z in (19, 23) and x % 2 else "smooth_stone")


def pump(x, z):
    """A motor, a round housing, a pipe up to the header and a wheel on its valve."""
    d.box(x, 1, z, x, 1, z + 2, STEEL)
    d.set(x, 2, z, WHITE)
    d.set(x, 2, z + 1, LIME)
    d.set(x, 2, z + 2, GREY)
    d.set(x, 3, z + 1, "andesite_wall")
    d.set(x, 4, z + 1, "andesite_wall")
    d.set(x + 1, 2, z + 1, "iron_trapdoor[facing=east,half=bottom,open=true]")
    d.set(x, 3, z, "hopper[facing=down]")


pump(4, 20)
pump(16, 20)
d.clear(17, 2, 21, 17, 2, 21)
d.set(17, 2, 21, "foundation")
d.set(15, 2, 21, "iron_trapdoor[facing=west,half=bottom,open=true]")
d.box(4, 5, 21, 16, 5, 21, lambda x, y, z: LIME if x in (7, 13) else log("quartz_pillar", "x"))
for x in (7, 13):                                                     # The header hangs from the truss
    d.box(x, 6, 21, x, 8, 21, chain())
# The one in the middle. Hardly any of it is the pump that once stood here
x, z = 11, 20
d.box(x, 1, z, x, 1, z + 2, lambda a, y, c: ("bricks", "spruce_planks", "polished_andesite")[c - z])
d.box(x - 1, 1, z, x - 1, 1, z + 2, lambda a, y, c: ("cobblestone", "waxed_cut_copper", slab("spruce"))[c - z])
d.set(x, 2, z, "waxed_copper_block")
d.set(x, 2, z + 1, LIME)
d.set(x - 1, 2, z + 1, "waxed_oxidized_cut_copper")
d.set(x - 1, 2, z, "waxed_weathered_copper")
d.set(x, 2, z + 2, "white_wool")
d.set(x - 1, 2, z + 2, "spruce_trapdoor[facing=north,half=bottom,open=true]")
d.set(x, 3, z, "stripped_birch_log[axis=z]")
d.set(x, 3, z + 1, "waxed_exposed_copper")
d.set(x - 1, 3, z + 1, "iron_trapdoor[facing=west,half=bottom,open=true]")
d.set(x, 4, z + 1, "brick_wall")
d.set(x + 1, 2, z + 1, "spruce_trapdoor[facing=east,half=bottom,open=true]")
d.set(x + 1, 1, z + 1, chain("x"))
d.set(x, 3, z + 2, "orange_carpet")
d.set(x + 1, 1, z, "water_cauldron[level=1]")                         # Under the drip
d.set(x + 1, 1, z + 2, "barrel[facing=up]")                           # Spare parts, and a place to sit and listen
d.set(x + 1, 2, z + 2, "flower_pot")
d.set(x - 2, 1, z + 1, stairs("spruce", "west"))
d.loot(8, 1, 23, "tools", "north")
d.set(7, 1, 23, "crafting_table")
d.set(7, 2, 23, "iron_trapdoor[facing=north,half=bottom,open=false]")
# The bench of the stokers, gloves and a game of darts
d.box(4, 1, 24, 6, 1, 24, stairs("wood", "south"))
d.set(4, 3, 24, "target")
d.set(16, 1, 23, "grindstone[face=floor,facing=west]")
d.set(16, 1, 18, None)
d.set(8, 1, 17, "lever[face=floor,facing=north]")
d.set(13, 1, 17, "cauldron")
d.set(12, 1, 11, "barrel[facing=up]")
d.set(12, 2, 11, "barrel[facing=up]")
d.set(12, 1, 12, "barrel[facing=up]")
d.loot(7, 1, 11, "warehouse", "south")

# ------------------------------------------------------------------------------------------------ Coal

for z in (17, 18, 19):
    for y in (1, 2, 3):
        d.set(X2, y, z, "trim" if z != 18 or y == 3 else "air")
d.set(X2, 0, 18, "smooth_stone")
d.walls(18, 1, 15, 23, 4, 19, "foundation")
d.box(18, 1, 16, 18, 4, 18, lambda x, y, z: "air" if z == 18 and y < 3 else "foundation")
d.box(18, 5, 15, 23, 5, 19, slab("trim"))
d.box(19, 0, 16, 22, 0, 18, "cobbles")
d.clear(19, 1, 16, 22, 5, 18)
for x in range(19, 23):
    for z in range(16, 19):
        high = min(3, round((x - 19) * 0.9 + (18 - z) * 0.7 + chance(x, 0, z, 5) * 0.6))
        d.box(x, 1, z, x, high, z, "black_concrete_powder" if chance(x, 1, z, 5) < 0.6 else "coal_block") if high else None
d.box(20, 1, 20, 21, 4, 20, None)
for z in (16, 17, 18):                                                # A ramp for the barrows, up the outside
    d.set(24, 1, z, "foundation")
d.box(24, 1, 15, 24, 1, 15, "foundation")

# ------------------------------------------------------------------------------------------------ The chimney and its flue

ROUND = {(a, b) for a in range(-2, 3) for b in range(-2, 3) if math.hypot(a, b) < 2.4}
CORE = {(a, b) for a, b in ROUND if math.hypot(a, b) < 1.5 and not (abs(a) == 1 and abs(b) == 1)}
for y in range(0, 41):
    for a in range(-2, 3):
        for b in range(-2, 3):
            if (a, b) in CORE and y > 0:
                d.clear(CX + a, y, CZ + b, CX + a, y, CZ + b)
            elif (a, b) in ROUND or y <= 9:
                band = "foundation" if y < 3 else "trim" if y in (9,) else LIME if y in (34, 35) else WHITE if y in (32, 33, 36) else "stone_bricks" if y in (18, 26) else "bricks"
                if y <= 39 or max(abs(a), abs(b)) < 2:
                    d.set(CX + a, y, CZ + b, band)
for a, b in [(a, b) for a in (-2, 2) for b in (-2, 2)]:
    d.set(CX + a, 10, CZ + b, slab("trim"))
OUT = {(a, b) for a in range(-3, 4) for b in range(-3, 4) if 2.4 <= math.hypot(a, b) < 3.7}
for y, top in ((15, False), (28, False), (37, True)):                 # Two galleries on the way, and the crown
    for a, b in OUT:
        d.set(CX + a, y, CZ + b, "stone_bricks" if top else DECK)
        if top:
            d.set(CX + a, y - 1, CZ + b, stairs("stone_brick", "north" if b > 2 else "south" if b < -2 else "west" if a > 0 else "east", top=True))
        if abs(a) == 3 or abs(b) == 3:
            d.set(CX + a, y + 1, CZ + b, BARS)
for y in range(1, 38):                                                # The rungs on the south side
    d.set(CX, y, CZ + 3, "ladder[facing=south]")
d.clear(CX, 38, CZ + 3, CX, 38, CZ + 3)
for y in (16, 29):
    d.clear(CX, y, CZ + 3, CX, y, CZ + 3)
    d.set(CX, y, CZ + 3, "ladder[facing=south]")
d.set(CX, 36, CZ + 3, "ladder[facing=south]")
# The lip can be stepped over where two bricks are missing; rungs lead down inside
d.box(CX, 38, CZ + 2, CX, 39, CZ + 2, "air")
d.clear(CX, 38, CZ + 2, CX, 39, CZ + 2)
d.set(CX, 37, CZ + 2, "bricks")
for y in range(1, 41):
    if d.get(CX, y, CZ - 2) is not None:
        d.set(CX, y, CZ - 1, "ladder[facing=south]")
d.set(CX, 0, CZ, "coal_block")
d.set(CX + 1, 1, CZ, "black_concrete_powder")
d.loot(CX, 1, CZ + 1, "treasure", "north")
for x, z in ((CX - 3, CZ), (CX + 3, CZ)):                             # Lamps, as warning lights
    for y in (29, 38):
        d.set(x, y, z, LAMP)
# The flue: one can walk in it, and on top of it
d.box(18, 0, 10, 19, 0, 12, "foundation")
d.box(18, 1, 10, 19, 4, 12, "bricks")
d.box(18, 5, 10, 19, 5, 12, "stone_bricks")
d.box(17, 1, 11, 20, 3, 11, "air")
d.box(17, 4, 11, 20, 4, 11, "bricks")
d.box(20, 1, 11, 20, 3, 11, "air")
d.set(18, 1, 11, None)
for x in (18, 20):
    d.set(x, 0, 11, "black_concrete")
d.set(16, 1, 11, None)
for x in (16,):                                                       # The third boiler is set back to leave the way free
    for y in range(1, 5):
        d.clear(x, y, 10, x, y, 11)
d.box(17, 1, 10, 17, 3, 12, "wall")
d.box(17, 1, 11, 17, 2, 11, "air")
d.set(17, 1, 11, None), d.set(17, 2, 11, None)
d.set(17, 3, 11, "trim")
d.box(17, 6, 12, 17, 8, 12, None)
d.box(17, 5, 11, 17, 5, 13, "trim")
d.door(17, 6, 12, "east")
d.set(17, 8, 12, "trim")
for z in (10, 12):
    d.set(18, 6, z, BARS) if z == 10 else None
    d.set(19, 6, z, BARS)
d.set(18, 6, 10, BARS)
d.set(19, 6, 12, BARS)
# From the flue round the chimney to the rungs
d.box(20, 5, 13, 22, 5, 13, d.get(20, 5, 13))
d.box(18, 5, 13, 19, 5, 14, DECK)
d.box(20, 5, 14, 23, 5, 14, DECK)
d.set(CX, 5, 14, "ladder[facing=south]")
d.box(18, 6, 15, 23, 6, 15, BARS)
d.set(24, 5, 14, DECK), d.set(24, 6, 14, BARS)
d.set(CX, 6, 14, "ladder[facing=south]")
for x in (19, 24):
    d.set(x, 4, 14, stairs(STEEL, "north", top=True)) if d.get(x, 4, 14) is None else None

# ------------------------------------------------------------------------------------------------ The water tower

for a in (-3, 3):
    for b in (-3, 3):
        d.box(TX + a, 0, TZ + b, TX + a, 11, TZ + b, "wood_beam[axis=y]")
        d.set(TX + a, 1, TZ + b, "foundation")
for y in (6, 11):
    for a in (-3, 3):
        d.box(TX + a, y, TZ - 2, TX + a, y, TZ + 2, log("wood_beam", "z"))
        d.box(TX - 2, y, TZ + a, TX + 2, y, TZ + a, log("wood_beam", "x"))
for s in (-1, 1):                                                     # Braces
    for n in range(4):
        for a, b in ((s * 3, -2 + n), (-2 + n, s * 3)):
            at = (TX + a, 7 + n, TZ + b)
            if d.get(*at) is None:
                d.set(*at, "wood_fence")
d.cylinder(TX, 12, TZ, 5.9, 12, lambda x, y, z: "wood" if (x + z) % 2 else slab("wood", top=True))
d.cylinder(TX, 13, TZ, 3.7, 13, "wood")
d.cylinder(TX, 14, TZ, 3.7, 20, "wood_beam[axis=y]", inner=2.7)
d.cylinder(TX, 14, TZ, 2.7, 17, "water")
d.cylinder(TX, 21, TZ, 4.3, 21, slab("roof"))
d.cylinder(TX, 21, TZ, 3.7, 21, "roof")
d.cylinder(TX, 22, TZ, 2.7, 22, "roof")
d.cylinder(TX, 23, TZ, 1.5, 23, "roof")
d.set(TX, 24, TZ, "roof")
d.box(TX, 25, TZ, TX, 27, TZ, "iron_bars")
d.set(TX, 28, TZ, LAMP)
for a in range(-5, 6):                                                # Railing
    for b in range(-5, 6):
        if 4.99 <= math.hypot(a, b) <= 5.9 and {abs(a), abs(b)} != {3, 4}:
            d.set(TX + a, 13, TZ + b, "wood_fence")
for y in range(1, 13):                                                # Rungs to the walk, rungs to the hatch under the roof
    d.set(TX - 2, y, TZ - 4, "ladder[facing=north]")
    if y < 12:
        d.set(TX - 2, y, TZ - 3, "wood_beam[axis=y]")
d.clear(TX - 2, 13, TZ - 4, TX - 2, 14, TZ - 4)
d.clear(TX - 4, 13, TZ, TX - 4, 19, TZ)
d.box(TX - 4, 13, TZ, TX - 4, 18, TZ, "ladder[facing=west]")
d.clear(TX - 3, 18, TZ, TX - 3, 19, TZ)
d.loot(TX + 1, 14, TZ + 1, "warehouse", "north")
# The sign on it, towards the south
for a in range(-3, 4):
    z = max(b for b in range(0, 6) if math.hypot(a, b) <= 3.71) + TZ
    for y in range(14, 21):
        leaf = (abs(a), y) in ((0, 14), (0, 15), (1, 15), (1, 16), (1, 17), (2, 17), (2, 18), (2, 19), (3, 19))
        d.set(TX + a, y, z, LIME if leaf else WHITE)
# The standpipe, lagged against the frost, and the stoker's hut around it
d.box(TX, 1, TZ, TX, 12, TZ, WHITE)
d.set(TX, 8, TZ, LIME)
d.box(TX - 2, 0, TZ - 2, TX + 2, 0, TZ + 2, "floor")
d.walls(TX - 2, 1, TZ - 2, TX + 2, 4, TZ + 2, "wood")
d.box(TX - 3, 5, TZ - 2, TX + 3, 5, TZ + 2, slab("roof"))
d.box(TX - 2, 5, TZ - 2, TX + 2, 5, TZ + 2, "wood")
d.box(TX - 3, 5, TZ - 3, TX + 3, 5, TZ + 3, lambda x, y, z: d.get(x, y, z) or slab("roof"))
d.clear(TX - 2, 5, TZ - 4, TX - 2, 5, TZ - 4)
d.set(TX - 2, 5, TZ - 4, "ladder[facing=north]")
d.door(TX - 2, 1, TZ + 1, "east")
d.set(TX, 3, TZ + 2, GLASS), d.set(TX - 1, 3, TZ + 2, GLASS), d.set(TX + 1, 3, TZ + 2, GLASS)
d.set(TX + 2, 3, TZ, GLASS)
d.bed(TX + 1, 1, TZ, "north", "green")
d.set(TX, 1, TZ - 1, "furnace[facing=west,lit=false]")
d.set(TX, 2, TZ - 1, "cauldron")
d.loot(TX - 1, 1, TZ - 1, "home", "south")
d.set(TX + 1, 1, TZ + 1, "barrel[facing=up]")
d.set(TX + 1, 2, TZ + 1, "flower_pot")
d.set(TX, 4, TZ + 1, LAMP)
d.set(TX - 1, 3, TZ - 1, "birch_button[face=wall,facing=south]")

# ------------------------------------------------------------------------------------------------ Pipes on stilts

P = 7
for x in range(18, 31):
    d.set(x, P, 15, LIME if x in (20, 26, 30) else log("quartz_pillar", "x"))
for z in range(0, 15):
    d.set(27, P, z, LIME if z in (0, 6, 12) else log("quartz_pillar", "z"))
d.set(27, P, 15, STEEL)
d.set(27, P + 1, 15, "andesite_wall")
d.set(27, P + 2, 15, "iron_trapdoor[facing=north,half=bottom,open=false]")
for x, z in ((26, 15), (29, 15), (27, 1), (27, 6), (27, 11)):
    d.box(x, 1, z, x, P - 1, z, "polished_deepslate_wall")
    d.set(x, 1, z, "foundation")
    d.set(x, P - 1, z, stairs(STEEL, "north" if x != 27 else "east", top=True))
d.mark(30, P, 15, "pipe", "east")
d.mark(27, P, 0, "pipe", "north")

# ------------------------------------------------------------------------------------------------ The yard

for z in range(0, 31):
    if z % 5 == 0:
        d.box(0, 1, z, 0, 2, z, "trim_wall")
    elif d.get(0, 1, z) is None:
        d.set(0, 1, z, "oak_leaves[persistent=true]" if chance(0, 1, z, 6) < 0.85 else None)
for x in list(range(0, 10)) + list(range(21, 31)):
    if x % 5 == 0:
        d.box(x, 1, 30, x, 2, 30, "trim_wall")
    elif d.get(x, 1, 30) is None:
        d.set(x, 1, 30, "oak_leaves[persistent=true]")
for x, z in ((6, 28), (20, 28)):
    d.set(x, 1, z, "trim")
    d.box(x, 2, z, x, 5, z, "trim_wall")
    d.set(x, 6, z, LAMP)
    d.set(x, 7, z, slab("trim"))
d.box(18, 1, 21, 18, 1, 23, "barrel[facing=up]")
d.set(18, 2, 22, "barrel[facing=up]")
d.set(18, 1, 24, LIME)
d.set(4, 1, 27, LIME), d.set(5, 1, 27, WHITE), d.set(4, 2, 27, WHITE)
d.box(23, 1, 4, 25, 1, 5, log("quartz_pillar", "x"))                  # Lengths of pipe, never laid
d.box(23, 2, 4, 25, 2, 4, log("quartz_pillar", "x"))
d.box(18, 1, 3, 20, 2, 4, "bricks")
d.set(20, 2, 4, None)
d.save()
