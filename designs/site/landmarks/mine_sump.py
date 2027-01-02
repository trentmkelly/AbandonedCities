"""The bottom of the pit: pumps that kept it dry, and under them a mine much older than the pit.

  North   the pump hall: three pumps, and one huge pipe along the ceiling, out through the wall and away to the west
  Middle  the yard with the spare exit | the shaft under its headframe | the winding house
  South   settling pond | road | spare pipe

  The stair winds around the shaft, five layers on each side, with a landing on every corner:
    -10   east: a dry gallery, the stable with its painted window, a store
    -20   west: knee-deep in water, a niche to pray in, dry again at the end, and a ladder back up to the yard
    -30   east and north: flooded; above its eastern end a room that still holds air
    -40   south: the first heading of all
  Water stands up to layer -19.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depths_kit import *
from kit import HOLDS_WATER, Design

d = Design("mine_sump", "Mine sump", size=41, world="site")
CX, CZ = 21, 23
WATER = -19
BOTTOM = -42
POST = "iron_bars[east=false,north=false,south=false,west=false]"
HATCH = "iron_trapdoor[facing=north,half=top,open=false]"


def empty(y):
    return "water" if y <= WATER else "air"


def dig(x1, y1, z1, x2, y2, z2):
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: empty(y))


def turned4(dx, dz, k):
    for _ in range(k % 4):
        dx, dz = -dz, dx
    return dx, dz


def rock(x, y, z):
    n = lumps(x, y, z, 2.8, 3)
    if y > -16:
        return pick(((.5, "stone"), (.25, "andesite"), (.25, "tuff")), n * 1.6 - .3)
    if y > -26:
        return pick(((.3, "andesite"), (.3, "tuff"), (.4, "deepslate")), n * 1.6 - .3)
    return pick(((.3, "tuff"), (.5, "deepslate"), (.2, "cobbled_deepslate")), n * 1.6 - .3)


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 40, 0, 40, lambda x, y, z: pick(((.45, "gravel"), (.3, "cobbles"), (.25, "packed_mud")), lumps(x, 0, z, 3.5, 4) * 1.6 - .3))
d.box(18, 0, 31, 24, 0, 40, "road")
d.box(9, 0, 17, 33, 0, 32, "paving_2")
d.box(13, 0, 15, 29, 0, 31, "paving")

# ------------------------------------------------------------------------------------------------ The shaft


def lining(x, y, z):
    """Made with care near the top, by other people further down, and hardly at all at the bottom."""
    n = lumps(x, y, z, 2.0, 6)
    if y > -3:
        return "foundation"
    if y > -12:
        return "polished_andesite" if y % 5 == 0 else "smooth_stone" if y % 5 in (2, 3) else "stone_bricks"
    if y > -27:
        return pick(((.35, "stone_bricks"), (.3, "mossy_stone_bricks"), (.35, "cobblestone")), n * 1.7 - .35)
    return pick(((.35, "cobbled_deepslate"), (.3, "deepslate_bricks"), (.2, "mossy_cobblestone"), (.15, "deepslate")), n * 1.7 - .35)


d.box(14, BOTTOM - 1, 16, 28, 0, 30, lining)
dig(15, BOTTOM + 1, 17, 27, 0, 29)
d.box(15, BOTTOM, 17, 27, BOTTOM, 29, lambda x, y, z: "gravel" if lumps(x, 0, z, 2, 9) < .55 else "mud")
# The chase behind the north wall, for the two rising mains
d.box(14, BOTTOM - 1, 11, 28, -1, 15, lining)
dig(15, BOTTOM + 1, 12, 27, -1, 15)
d.box(15, BOTTOM, 12, 27, BOTTOM, 15, "gravel")
for top in range(-2, BOTTOM, -5):
    for x1, x2 in ((15, 19), (23, 27)):                           # Openings towards the stair, between beams
        dig(x1, max(BOTTOM + 1, top - 3), 16, x2, top, 16)
d.box(20, BOTTOM, 11, 22, -1, 16, lining)
for y in range(-5, BOTTOM, -5):
    beam = STEEL if y > -12 else "wood_log[axis=x]"
    d.box(15, y, 16, 27, y, 16, beam)


def copper(y):
    """Green with age towards the water, and under it."""
    return COPPER if y > -6 else RUST if y > -13 else OLD if y > -22 else "waxed_oxidized_copper"


for x in (17, 25):
    for y in range(BOTTOM + 4, 1):
        collar = y % 5 == 2
        for a in range(-2, 3):
            for b in range(-2, 2):
                r = math.hypot(a, b)
                if r <= (2.3 if collar else 1.5):
                    d.set(x + a, y, 14 + b, STEEL if collar else copper(y))
    for y in range(BOTTOM + 2, BOTTOM + 4):                       # Strainers
        d.box(x - 1, y, 13, x + 1, y, 15, "waxed_oxidized_copper_grate")


def side(k):
    return ("north", "east", "south", "west")[k % 4]


STAGES = 8
for stage in range(STAGES + 1):
    level = -5 * stage
    old = level < -12
    landing = "trim" if not old else "wood"
    k = stage % 4                                                 # 0: the landing in the south-west, and the flight along the west side
    for a, b in [(-6, t) for t in range(3, 7)] + [(-5, t) for t in range(3, 7)] + [(-4, 5), (-4, 6), (-3, 5), (-3, 6)]:
        dx, dz = turned4(a, b, k)
        d.set(CX + dx, level, CZ + dz, landing)
    # A beam under the edge of the landing, and a lamp over it
    for a, b in ((-4, 4), (-4, 3), (-3, 4)):
        dx, dz = turned4(a, b, k)
        d.set(CX + dx, level, CZ + dz, STEEL if not old else "wood_log[axis=y]" if (a, b) == (-4, 4) else None)
    for t in (3, 4):
        for a, b in ((-4, t), (-t, 4)):
            dx, dz = turned4(a, b, k)
            d.set(CX + dx, level + 1, CZ + dz, BARS if not old else "wood_fence")
    dx, dz = turned4(-7, 5, k) if k != 1 else turned4(-5, 7, k)
    if level:
        d.set(CX + dx, level + 4, CZ + dz, LAMP)
    if stage == STAGES:
        break
    for i in range(5):                                            # The flight down: it goes north along the west side, and so on around
        y = level - i
        for a in (-6, -5):
            dx, dz = turned4(a, 2 - i, k)
            d.set(CX + dx, y, CZ + dz, stairs("trim" if not old else "wood", side(k + 2)))
        dx, dz = turned4(-4, 2 - i, k)
        rail = BARS if not old else "wood_fence"
        d.set(CX + dx, y + 1, CZ + dz, rail)
        d.set(CX + dx, y, CZ + dz, "wood_log[axis=%s]" % ("z" if k % 2 == 0 else "x") if old else STEEL)
# Guides for the cage, held by beams on every fifth layer
for y in range(BOTTOM + 1, 18):
    for x in (19, 23):
        d.set(x, y, CZ, "wood_beam[axis=y]" if y < 1 else STEEL)
for y in range(-5, BOTTOM, -5):
    for x in (18, 24):
        d.set(x, y, CZ, "wood_log[axis=x]" if y < -12 else STEEL)
        if d.get(x + (1 if x > 21 else -1), y, CZ) in ("air", "water"):
            d.set(x + (1 if x > 21 else -1), y, CZ, "wood_log[axis=x]" if y < -12 else STEEL)
# The counterweight, where it came to rest
d.box(20, BOTTOM + 1, 25, 22, BOTTOM + 2, 26, "deepslate_tiles")
d.set(21, BOTTOM + 3, 25, "iron_chain[axis=y]"), d.set(21, BOTTOM + 4, 25, "iron_chain[axis=y]")
d.set(18, BOTTOM + 1, 24, "barrel[facing=up]"), d.set(23, BOTTOM + 1, 21, "cauldron")

# ------------------------------------------------------------------------------------------------ Galleries


def frame(x, y, z, wide, axis, tall=3, block="wood_log"):
    """A timber frame across a gallery that runs along `axis`; x, y, z is the middle of its floor space."""
    a = wide // 2
    for s in (-a, a):
        for up in range(tall):
            px, pz = (x, z + s) if axis == "x" else (x + s, z)
            d.set(px, y + up, pz, block + "[axis=y]")
    across = "z" if axis == "x" else "x"
    for s in range(-a, a + 1):
        px, pz = (x, z + s) if axis == "x" else (x + s, z)
        d.set(px, y + tall, pz, f"{block}[axis={across}]")


def track(x1, z1, x2, z2, y):
    along = "east_west" if z1 == z2 else "north_south"
    d.box(x1, y, z1, x2, y, z2, f"rail[shape={along}]")


def floor(x1, z1, x2, z2, y, seed=1):
    d.box(x1, y, z1, x2, y, z2, lambda x, yy, z: pick(((.4, "gravel"), (.3, "cobblestone"), (.3, "packed_mud")), lumps(x, y, z, 2, seed) * 1.6 - .3))
    d.box(x1, y - 1, z1, x2, y - 1, z2, lambda x, yy, z: rock(x, yy, z) if d.get(x, yy, z) is None else None)


# Layer -10, to the east. Five wide, so that frames leave three
dig(28, -9, 16, 40, -7, 20)
floor(28, 16, 40, 20, -10)
d.box(28, -10, 16, 28, -6, 20, lining), dig(28, -9, 17, 28, -7, 19)
for x in (30, 33, 36, 39):
    frame(x, -9, 18, 5, "x")
track(29, 18, 40, 18, -9)
d.set(31, -9, 18, "composter[level=7]"), d.set(32, -9, 18, "composter[level=8]"), d.set(38, -9, 18, "cauldron")
d.set(28, -6, 18, LAMP), d.set(34, -6, 18, LAMP), d.set(37, -6, 18, LAMP)
d.mark(40, -9, 18, "tunnel", "east")
# The stable
dig(30, -9, 8, 39, -6, 14)
floor(30, 8, 39, 14, -10, 5)
d.box(30, -10, 11, 39, -10, 14, "cobblestone")
d.box(30, -9, 15, 39, -6, 15, rock), dig(34, -9, 15, 35, -7, 15)
d.box(33, -9, 15, 33, -7, 15, "wood_log[axis=y]"), d.box(36, -9, 15, 36, -7, 15, "wood_log[axis=y]"), d.box(33, -6, 15, 36, -6, 15, "wood_log[axis=x]")
for x in (30, 33, 36, 39):                                        # Three stalls
    d.box(x, -9, 8, x, -6, 8, "wood_log[axis=y]")
    d.box(x, -9, 11, x, -6, 11, "wood_log[axis=y]")
    d.box(x, -9, 9, x, -8, 10, "wood")
d.box(30, -5, 11, 39, -5, 11, "wood_log[axis=x]")
for n, x in enumerate((31, 34, 37)):
    d.box(x, -10, 8, x + 1, -10, 10, "hay_block[axis=x]" if n == 2 else "coarse_dirt")
    d.set(x, -9, 8, "water_cauldron[level=%d]" % (1 + n)), d.set(x + 1, -9, 8, "hay_block[axis=y]")
    d.set(x + n % 2, -9, 11, "wood_fence_gate[facing=south,open=%s]" % ("true" if n else "false"))
    d.set(x + 1 - n % 2, -9, 11, "wood_fence")
# Somebody painted a window for the last of them: a meadow under the sun
d.box(36, -9, 7, 39, -6, 7, "wood")
d.box(37, -8, 7, 38, -8, 7, "lime_concrete"), d.set(37, -7, 7, "light_blue_concrete"), d.set(38, -7, 7, "yellow_concrete"), d.box(37, -6, 7, 38, -6, 7, "light_blue_concrete")
d.set(36, -9, 12, "potted_dandelion"), d.set(39, -9, 12, "barrel[facing=up]"), d.set(39, -8, 12, "potted_oxeye_daisy")
d.box(30, -9, 13, 31, -8, 13, "hay_block[axis=x]"), d.set(30, -9, 14, "hay_block[axis=y]"), d.set(30, -7, 13, "hay_block[axis=z]")
d.loot(39, -9, 14, "home", "west"), d.set(38, -9, 14, "wood_stairs[facing=south]")
d.set(33, -5, 13, LAMP), d.set(37, -5, 13, LAMP)
# A store on the other side
dig(31, -9, 22, 35, -7, 25)
floor(31, 21, 35, 25, -10, 7)
dig(32, -9, 21, 33, -7, 21)
d.box(34, -9, 21, 35, -7, 21, rock), d.box(31, -9, 21, 31, -7, 21, rock)
d.box(31, -9, 21, 31, -7, 21, "wood_log[axis=y]"), d.box(34, -9, 21, 34, -7, 21, "wood_log[axis=y]")
d.box(31, -9, 25, 33, -9, 25, "wood_log[axis=x]"), d.box(31, -8, 25, 33, -8, 25, "wood_log[axis=x]")
d.loot(35, -9, 24, "tools", "west"), d.set(35, -9, 25, "barrel[facing=up]"), d.set(35, -8, 25, "barrel[facing=west]"), d.set(35, -9, 23, "smithing_table")
d.set(31, -9, 23, "grindstone[face=floor,facing=east]"), d.set(35, -8, 23, "flower_pot")

# Layer -20, to the west: water to the knee, then up a step into the dry
dig(1, -19, 26, 14, -17, 30)
d.box(0, -18, 27, 0, -16, 29, "air")
floor(0, 26, 14, 30, -20, 9)
d.box(0, -19, 26, 6, -19, 30, lambda x, y, z: pick(((.5, "gravel"), (.5, "packed_mud")), lumps(x, 0, z, 2, 2) * 1.6 - .3))
d.box(0, -18, 26, 6, -16, 30, "air"), d.box(0, -18, 26, 0, -15, 26, rock), d.box(0, -18, 30, 0, -15, 30, rock)
d.box(14, -20, 26, 14, -16, 30, lining), dig(14, -19, 27, 14, -17, 29)
d.box(0, -21, 26, 14, -21, 30, rock)
for x in (12, 9):
    frame(x, -19, 28, 5, "x")
for x in (5, 2):
    frame(x, -18, 28, 5, "x")
d.set(7, -19, 28, "rail[shape=east_west]"), track(8, 28, 13, 28, -19), track(1, 28, 6, 28, -18)
d.box(7, -19, 27, 7, -19, 29, "wood_slab[type=bottom]"), d.set(10, -19, 28, "composter[level=3]"), d.set(3, -18, 28, "cauldron")
d.set(7, -16, 28, LAMP), d.set(11, -16, 28, LAMP), d.set(4, -15, 28, LAMP)
d.mark(0, -18, 28, "tunnel", "west")
# The niche: benches, candles, and the lamps of those who did not come back up
d.box(7, -19, 19, 13, -19, 25, "stone_bricks")
d.box(7, -18, 19, 13, -14, 25, "air")
d.box(6, -19, 18, 14, -13, 25, lambda x, y, z: pick(((.5, "stone_bricks"), (.5, "mossy_stone_bricks")), lumps(x, y, z, 2)) if d.get(x, y, z) is None else None)
for x in (7, 13):
    d.box(x, -14, 19, x, -14, 25, stairs("stone_brick", "west" if x == 7 else "east", top=True))
d.box(9, -18, 25, 11, -16, 25, "air"), d.box(7, -18, 25, 8, -14, 25, "stone_bricks"), d.box(12, -18, 25, 13, -14, 25, "stone_bricks"), d.box(9, -15, 25, 11, -14, 25, "chiseled_stone_bricks")
d.box(9, -19, 25, 11, -19, 25, "stone_bricks"), d.box(9, -19, 26, 11, -19, 26, "stone_brick_slab[type=bottom]")
for z in (22, 24):
    for x in (8, 9, 11, 12):
        d.set(x, -18, z, stairs("wood", "south"))
d.box(9, -18, 19, 11, -18, 19, "chiseled_stone_bricks"), d.box(9, -17, 18, 11, -15, 18, "air"), d.box(9, -18, 18, 11, -18, 18, "stone_bricks")
d.box(8, -18, 17, 12, -14, 17, "stone_bricks"), d.box(8, -17, 18, 8, -14, 18, "stone_bricks"), d.box(12, -17, 18, 12, -14, 18, "stone_bricks"), d.box(9, -14, 18, 11, -14, 18, "stone_bricks")
d.set(10, -17, 18, "chiseled_deepslate"), d.set(10, -16, 18, "decorated_pot[facing=south]")
for x, n in ((9, 3), (11, 4)):
    d.set(x, -17, 18, f"white_candle[candles={n},lit=false]"), d.set(x, -17, 19, f"candle[candles={n - 1},lit=false]")
for x in (8, 12):
    d.set(x, -18, 19, "potted_lily_of_the_valley" if x == 8 else "potted_fern")
for z in (20, 22, 24):                                            # Their vests on hooks. One hook is bare
    for x, f in ((7, "east"), (13, "west")):
        d.set(x, -16, z, f"orange_wall_banner[facing={f}]" if (x, z) != (13, 22) else f"tripwire_hook[facing={f}]")
d.set(10, -13, 22, LAMP)
# The ladder back to the yard
d.box(3, -18, 31, 3, 0, 31, "air"), d.box(2, -19, 30, 4, 0, 33, lambda x, y, z: lining(x, y, z) if d.get(x, y, z) is None else None)
d.box(3, -18, 30, 3, -16, 30, "air"), d.box(3, -19, 31, 3, -19, 31, "stone_bricks")
d.box(3, -18, 31, 3, 0, 31, "ladder[facing=north]")

# Layer -30: flooded
dig(28, -29, 16, 34, -27, 20)
dig(31, -29, 0, 35, -27, 20)
floor(28, 16, 38, 20, -30, 11), floor(31, 0, 35, 16, -30, 12)
d.box(28, -30, 16, 28, -26, 20, lining), dig(28, -29, 17, 28, -27, 19)
frame(30, -29, 18, 5, "x")
for z in (1, 5, 9, 13):
    frame(33, -29, z, 5, "z")
d.box(31, -29, 0, 31, -27, 0, rock), d.box(35, -29, 0, 35, -27, 0, rock)
track(33, 0, 33, 17, -29), track(29, 18, 32, 18, -29), d.set(33, -29, 18, "rail[shape=north_west]")
for z in (6, 7, 8):
    d.set(33, -29, z, "composter[level=8]" if z != 7 else "cauldron")
d.set(32, -29, 11, "composter[level=2]")
d.box(34, -29, 3, 34, -29, 4, "cobblestone"), d.set(34, -28, 3, "cobblestone_slab[type=bottom]"), d.set(32, -29, 4, "barrel[facing=up]")
d.mark(33, -29, 0, "tunnel", "north")
# East of the bend, where the roof has come down a little, a gap leads on and up
dig(35, -29, 17, 38, -27, 19)
d.box(36, -29, 19, 36, -28, 19, "cobblestone"), d.set(36, -29, 18, "cobblestone_slab[type=bottom]"), d.set(35, -29, 17, "gravel"), d.set(35, -29, 19, "wood_log[axis=x]")
d.box(34, -26, 17, 39, -26, 28, "wood")
d.box(33, -26, 16, 40, -26, 29, lambda x, y, z: rock(x, y, z) if d.get(x, y, z) is None else None)
d.box(37, -26, 18, 38, -26, 19, "water")
d.box(33, -25, 18, 39, -22, 27, "air")
d.box(32, -26, 17, 40, -21, 29, lambda x, y, z: rock(x, y, z) if d.get(x, y, z) is None else None)
d.box(33, -26, 18, 33, -26, 27, "wood")
d.box(36, -25, 17, 39, -22, 17, rock), d.box(33, -25, 17, 35, -22, 17, rock)
for z in (20, 24):
    frame(36, -25, z, 7, "z")
d.set(36, -22, 22, LAMP)
d.bed(33, -25, 21, "north", "gray"), d.bed(33, -25, 23, "south", "brown")
d.set(35, -25, 22, "wood_fence"), d.set(35, -24, 22, "wood_pressure_plate"), d.set(36, -25, 22, "wood_stairs[facing=east]"), d.set(35, -25, 21, "wood_stairs[facing=north]")
d.set(39, -25, 21, "barrel[facing=up]"), d.set(39, -25, 22, "barrel[facing=west]"), d.set(39, -24, 21, "candle[candles=2,lit=false]"), d.set(39, -25, 23, "water_cauldron[level=3]")
d.loot(33, -25, 18, "warehouse", "east")
# What they had found, and stopped working for: smooth stone in the southern wall, as high as a child
for y, row in ((-22, "rpppdpppr"[1:8]), (-23, "rpdddpr"), (-24, "rpd.dpr"), (-25, "rpd.dpr")):
    for n, letter in enumerate(row):
        d.set(33 + n, y, 28, {"r": rock(33 + n, y, 28), "p": "smooth_quartz", "d": "smooth_basalt", ".": "air"}[letter])
d.set(34, -22, 28, rock(34, -22, 28)), d.set(38, -22, 28, rock(38, -22, 28)), d.set(33, -22, 28, rock(33, -22, 28)), d.set(39, -22, 28, rock(39, -22, 28))
d.box(35, -26, 28, 37, -26, 28, "smooth_quartz")
d.box(33, -26, 29, 39, -22, 29, rock)
d.box(36, -25, 29, 36, -24, 29, "calcite")
d.loot(36, -25, 28, "treasure", "north")
for x in (34, 35, 37, 38):                                        # Their tools, laid down in a row, and two lights
    d.set(x, -25, 26, "candle[candles=1,lit=false]" if x in (34, 38) else "lever[face=floor,facing=north,powered=false]")

# Layer -40, to the south: the first heading, hardly wider than a man
dig(15, -39, 30, 18, -37, 30)
d.box(15, -39, 30, 15, -37, 30, "wood_log[axis=y]"), d.box(18, -39, 30, 18, -37, 30, "wood_log[axis=y]"), d.box(15, -36, 30, 18, -36, 30, "wood_log[axis=x]")
dig(16, -39, 31, 17, -38, 38)
dig(13, -39, 35, 19, -38, 38)
floor(13, 31, 19, 38, -40, 15)
d.box(13, -39, 31, 15, -37, 34, rock), d.box(18, -39, 31, 19, -37, 34, rock)
for x, z in ((15, 36), (18, 36)):
    d.box(x, -39, z, x, -38, z, "wood_log[axis=y]")
for x, y, z, b in ((13, -39, 39, "deepslate_iron_ore"), (16, -38, 39, "deepslate_diamond_ore"), (17, -39, 39, "deepslate_gold_ore"), (20, -38, 36, "deepslate_iron_ore"), (12, -38, 37, "deepslate_diamond_ore"), (19, -37, 36, "deepslate_lapis_ore")):
    d.set(x, y, z, b)
d.loot(13, -39, 38, "tools", "east"), d.set(14, -39, 38, "barrel[facing=up]"), d.set(19, -39, 37, "composter[level=6]"), d.set(19, -39, 35, "cobbled_deepslate_slab[type=bottom]")

# ------------------------------------------------------------------------------------------------ The bank: bridges, cage, railings

for z in list(range(17, 22)) + list(range(25, 31)):
    for x in (20, 21, 22):
        d.set(x, 0, z, HATCH if z != 30 else "paving")
    if z < 30:
        for x in (19, 23):
            d.set(x, 0, z, STEEL)
            d.set(x, 1, z, BARS)
for x in range(15, 28):                                           # The north side of the ring is under the wall of the hall
    d.set(x, 0, 16, "foundation")
for x in range(14, 29):
    for z in range(17, 31):
        if (x in (14, 28) or z == 30) and not (z == 30 and (15 <= x <= 18 or 20 <= x <= 22)):
            d.set(x, 0, z, "foundation")
            d.set(x, 1, z, "trim_wall" if (x + z) % 4 == 0 or (x, z) in ((14, 30), (19, 30), (23, 30), (28, 30)) else BARS)
d.box(15, 0, 30, 18, 0, 30, "foundation")
d.box(20, 0, 22, 22, 0, 24, ORANGE)                               # The cage
for x in (20, 22):
    d.box(x, 1, 22, x, 3, 24, BARS)
d.box(20, 4, 22, 22, 4, 24, STEEL), d.set(21, 4, 23, LAMP)
d.box(21, 5, 23, 21, 21, 23, CHAIN)

# ------------------------------------------------------------------------------------------------ The headframe

LEGS = {(13, 18): (18, 21), (29, 18): (28, 21), (13, 29): (18, 25), (29, 29): (28, 25)}
DECK = 17


def leg(a, b, y):
    t = y / DECK
    return round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t)


for a, b in LEGS.items():
    for y in range(1, DECK + 1):
        x, z = leg(a, b, y)
        d.set(x, y, z, BLACK if y in (1, 2) else ORANGE)
        nx, nz = leg(a, b, y + 1)
        if nx != x and nz != z:
            d.set(nx, y, z, ORANGE)
    d.box(a[0] - (a[0] < 20), 0, a[1], a[0] + (a[0] > 20), 1, a[1], "foundation")
corners = list(LEGS.items())
for i, j in ((0, 1), (2, 3), (0, 2), (1, 3)):
    for y in (6, 12):
        p, q = leg(*corners[i], y), leg(*corners[j], y)
        d.line(p[0], y, p[1], q[0], y, q[1], GREY)
for i, j in ((0, 2), (1, 3)):                                     # Crossed on the east and west only, so that one sees through it
    for y1, y2 in ((6, 12), (12, 17)):
        for a, b in ((i, j), (j, i)):
            p, q = leg(*corners[a], y1), leg(*corners[b], y2)
            d.line(p[0], y1, p[1], q[0], y2, q[1], GREY)
for i, j in ((0, 1), (2, 3)):                                     # Knees in the corners of the others
    for a, b in ((i, j), (j, i)):
        for y1 in (4, 10):
            p, q = leg(*corners[a], y1), leg(*corners[b], y1 + 2)
            step = 1 if q[0] > p[0] else -1
            d.line(p[0] + step, y1, p[1], p[0] + 3 * step, y1 + 2, p[1], GREY)
d.box(18, DECK, 21, 28, DECK, 25, HATCH)
d.walls(18, DECK, 21, 28, DECK, 25, STEEL)
d.walls(18, DECK + 1, 21, 28, DECK + 1, 25, BARS)
d.set(21, DECK, 23, CHAIN)
for a in range(-3, 4):                                            # The sheave. Its western edge stands over the cage
    for b in range(-3, 4):
        r = math.hypot(a, b)
        if 2.3 < r < 3.5 or a == 0 or b == 0:
            d.set(24 + a, 21 + b, 23, BLACK if r > 2.3 else ORANGE if r < .5 else GREY)
d.box(21, DECK + 1, 23, 21, 20, 23, CHAIN)
for z in (22, 24):
    d.box(24, DECK + 1, z, 24, 21, z, STEEL)
    d.set(23, DECK + 1, z, STEEL), d.set(25, DECK + 1, z, STEEL)
d.set(18, DECK + 2, 21, LAMP), d.set(28, DECK + 2, 25, LAMP)
for z in (18, 30):                                                # Backstays to the east
    d.line(28, DECK, 21 if z == 18 else 25, 39, 1, 17 if z == 18 else 31, ORANGE)
# A ladder up, in two halves
d.box(30, 1, 23, 30, DECK, 23, STEEL)
d.box(30, 1, 24, 30, DECK, 24, "ladder[facing=south]")
d.box(29, DECK, 22, 31, DECK, 25, STEEL), d.set(30, DECK, 24, "ladder[facing=south]")
d.clear(28, DECK + 1, 23, 28, DECK + 1, 24)
d.box(29, DECK + 1, 25, 31, DECK + 1, 25, BARS), d.box(31, DECK + 1, 22, 31, DECK + 1, 25, BARS), d.box(29, DECK + 1, 22, 31, DECK + 1, 22, BARS)
for n in (8,):
    d.box(29, n, 25, 31, n, 25, STEEL), d.set(29, n, 24, STEEL), d.set(31, n, 24, STEEL), d.set(30, n, 23, STEEL)

# ------------------------------------------------------------------------------------------------ The pump hall

HX1, HX2, HZ1, HZ2, EAVES = 2, 38, 3, 16, 15
PUMPS = (9, 17, 25)
d.box(HX1, 0, HZ1, HX2, 0, HZ2, "foundation")
d.box(3, 0, 4, 37, 0, 15, lambda x, y, z: "polished_andesite" if (x // 2 + z // 2) % 2 else "smooth_stone")
d.walls(HX1, 1, HZ1, HX2, EAVES, HZ2, "wall")
d.walls(HX1, 1, HZ1, HX2, 2, HZ2, "foundation")
RISE = [0, 1, 2, 3, 3.5, 4, 4]                                    # A flat barrel over the hall


def roof_at(z):
    return RISE[min(z - 3, 16 - z, 6)]


for z in range(HZ1, HZ2 + 1):
    h = roof_at(z)
    y = EAVES + 1 + int(h)
    for x in range(HX1 - 1, HX2 + 2):
        d.set(x, y, z, slab("roof") if h % 1 or h == 4 else "roof" if h == 3 else stairs("roof", "south" if z < 10 else "north"))
        if h:
            d.set(x, y - 1, z, "roof")
    for x in (HX1, HX2):
        d.box(x, EAVES + 1, z, x, y - 2, z, "wall") if y - 2 > EAVES else None
d.box(HX1 - 1, EAVES, HZ1 - 1, HX2 + 1, EAVES, HZ1 - 1, stairs("trim", "south", top=True))
d.box(HX1 - 1, EAVES, HZ2 + 1, HX2 + 1, EAVES, HZ2 + 1, stairs("trim", "north", top=True))
for x in range(6, 36, 7):                                         # Skylights with a kerb around them
    d.clear(x, EAVES + 4, 9, x + 2, EAVES + 4, 10)
    d.box(x - 1, EAVES + 5, 8, x + 3, EAVES + 5, 11, "roof")
    d.box(x, EAVES + 5, 9, x + 2, EAVES + 5, 10, "glass")


def arch(side, plane, a1, a2, y1, y2):
    """A tall window with a round head, a sill and a hood."""
    dx, dz = SIDES[side]
    put = (lambda a, y, o, b: d.set(plane + dx * o, y, a, b)) if dx else (lambda a, y, o, b: d.set(a, y, plane + dz * o, b))
    low, high = ("north", "south") if dx else ("west", "east")
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            corner = y == y2 and a in (a1, a2)
            put(a, y, 0, stairs("trim", low if a == a1 else high, top=True) if corner else BARS if (y - y1) % 4 == 3 else "glass_pane")
        put(a, y1 - 1, 0, "trim"), put(a, y1 - 1, 1, slab("trim", top=True))
    for a in range(a1 + 1, a2):
        put(a, y2 + 1, 1, slab("trim"))


for plane, out, windows, piers in ((HZ1, -1, ((5, 8), (11, 15), (18, 22), (25, 29), (32, 35)), (2, 3, 9, 10, 16, 17, 23, 24, 30, 31, 37, 38)),
                                   (HZ2, 1, ((11, 15), (27, 30), (33, 36)), (2, 3, 9, 17, 25, 31, 32, 37, 38))):
    for x in piers:
        d.box(x, 1, plane + out, x, EAVES - 1, plane + out, lambda x, y, z: "foundation" if y < 3 else "accent")
        d.set(x, EAVES, plane + out, "trim")
    for a1, a2 in windows:
        arch("north" if out < 0 else "south", plane, a1, a2, 5 if out < 0 else 4, 12)
for plane in (HX1, HX2):
    out = -1 if plane == HX1 else 1
    face = "west" if out < 0 else "east"
    for z in (3, 7, 12, 16):
        d.box(plane + out, 1, z, plane + out, EAVES - 1, z, lambda x, y, z: "foundation" if y < 3 else "accent")
        d.set(plane + out, EAVES, z, slab("trim"))
    for a1, a2 in ((8, 11),):
        arch(face, plane, a1, a2, 6, 15)
d.box(HX1, EAVES + 1, 8, HX1, EAVES + 2, 11, "accent"), d.box(HX2, EAVES + 1, 8, HX2, EAVES + 2, 11, "accent")
sign(d, "south", HZ2 + 1, 21, 10, 3)
# Doors: to the yard in the west, over the bridge in the middle, to the winding house in the east
d.box(5, 1, HZ2, 7, 3, HZ2, "air"), d.box(4, 1, HZ2, 4, 4, HZ2, "trim"), d.box(8, 1, HZ2, 8, 4, HZ2, "trim"), d.box(5, 4, HZ2, 7, 4, HZ2, "trim")
d.box(20, 1, HZ2, 22, 3, HZ2, "air"), d.box(19, 1, HZ2, 19, 4, HZ2, "trim"), d.box(23, 1, HZ2, 23, 4, HZ2, "trim"), d.box(20, 4, HZ2, 22, 4, HZ2, "trim")
d.set(21, 5, HZ2 + 1, LAMP), d.set(21, 4, HZ2 + 1, slab("trim", top=True)), d.set(20, 4, HZ2 + 1, slab("trim", top=True)), d.set(22, 4, HZ2 + 1, slab("trim", top=True))
d.box(34, 1, HZ2, 35, 2, HZ2, "air"), d.box(33, 3, HZ2, 36, 3, HZ2, "trim"), d.box(33, 1, HZ2, 33, 2, HZ2, "trim"), d.box(36, 1, HZ2, 36, 2, HZ2, "trim")
d.set(5, 1, HZ2, "wood_door[facing=north,half=lower,hinge=left,open=true]"), d.set(5, 2, HZ2, "wood_door[facing=north,half=upper,hinge=left,open=true]")
d.set(7, 1, HZ2, "wood_door[facing=north,half=lower,hinge=right,open=true]"), d.set(7, 2, HZ2, "wood_door[facing=north,half=upper,hinge=right,open=true]")
# A grating over the chase, to look down along the mains
d.box(15, 0, 12, 27, 0, 15, GRATE)
d.walls(14, 0, 11, 28, 0, 15, STEEL)

# The pumps
for c in PUMPS:
    spare = c == PUMPS[0]
    d.box(c - 3, 1, 4, c + 3, 1, 9, "foundation")
    for a in range(-4, 5):                                        # The casing, like the shell of a snail
        for b in range(-4, 5):
            r, t = math.hypot(a, b), math.atan2(b, a) % math.tau
            if r <= 3.2 + .5 * (t / math.tau) and b > -4:
                for z in (7, 8, 9):
                    hollow = z == 8 and r < 2.6
                    if spare and b > 0 and z == 9:
                        continue                                  # The front of the last one lies on the floor
                    if spare and b > 0 and z == 8:
                        if r < 2.6:
                            d.set(c + a, 5 + b, z, CUT if (abs(a) == abs(b) or a * b == 0) else None)
                            continue
                    block = (ORANGE if z == 8 else STEEL if (a + b) % 2 else CUT) if r > 2.6 else PALE if r > 1.6 else COPPER
                    d.set(c + a, 5 + b, z, block)
    for z in (4, 5, 6):                                           # Its motor
        for a in range(-2, 3):
            for b in range(-2, 3):
                if math.hypot(a, b) < 2.4:
                    d.set(c + a, 5 + b, z, GREY if z != 5 else "waxed_cut_copper" if abs(a) == 2 or abs(b) == 2 else GREY)
        d.box(c - 1, 2, z, c + 1, 2, z, STEEL)
    d.box(c - 4, 6, 7, c - 2, 9, 9, lambda x, y, z: RUST if y != 8 else STEEL)
    d.set(c + 3, 7, 10, LAMP) if not spare else None
# The two that ran stand on their mains
for c in PUMPS[1:]:
    for y in range(1, 7):
        d.box(c - 1, y, 13, c + 1, y, 15, STEEL if y == 1 else RUST)
    d.box(c - 1, 4, 10, c + 1, 6, 12, lambda x, y, z: STEEL if z == 11 else RUST)
    d.set(c + 2, 5, 14, "waxed_cut_copper"), d.set(c + 2, 4, 14, None)
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):       # A hand wheel on top
        d.set(c + a, 8, 14 + b, "red_concrete" if (a, b) != (0, 0) else STEEL)
    d.set(c, 7, 14, STEEL)
# The third had been opened: its lid, its bolts and a box of tools are laid out in order
for a in range(-2, 3):
    for b in range(-1, 2):
        d.set(9 + a, 1, 12 + b, slab("polished_andesite") if abs(a) + abs(b) < 3 else None)
d.loot(13, 1, 14, "tools", "west"), d.set(13, 1, 13, "anvil[facing=north]"), d.set(13, 1, 12, "smithing_table"), d.set(13, 2, 12, "flower_pot")
d.set(4, 1, 12, "wood_stairs[facing=west]"), d.set(4, 1, 13, "barrel[facing=up]"), d.set(4, 2, 13, "white_candle[candles=1,lit=false]")
# The crane over them all
d.box(3, 13, 4, 37, 13, 4, STEEL), d.box(3, 13, 15, 37, 13, 15, STEEL)
d.box(12, 14, 4, 13, 14, 15, ORANGE), d.box(12, 15, 12, 13, 15, 13, GREY)
d.box(12, 8, 12, 12, 13, 12, CHAIN), d.set(12, 7, 12, STEEL)

# One pipe for everything: along the hall, out through the front, and away to the west. It is hollow, and a man can walk in it
tube(d, [(31, 11, 8), (6, 11, 8), (6, 11, 24), (0, 11, 24)], 2.3, RUST, inner=1.5, flange=STEEL, every=6)
def hollow(points):
    """Clears the inside again where two pieces of the pipe meet."""
    for (x1, y1, z1), (x2, y2, z2) in zip(points, points[1:]):
        d.box(min(x1, x2) - 1, y1 - 1, min(z1, z2) - 1, max(x1, x2) + 1, y1 + 1, max(z1, z2) + 1, "air")


hollow([(30, 11, 8), (6, 11, 8), (6, 11, 24), (1, 11, 24)])
d.box(31, 10, 7, 31, 12, 9, STEEL), d.box(32, 11, 8, 32, 11, 8, "red_concrete")
d.box(0, 9, 22, 0, 13, 26, lambda x, y, z: STEEL if math.hypot(y - 11, z - 24) < 2.9 else None), d.set(0, 11, 24, ORANGE)      # Shut off where it leaves the plot
for y in (10, 11, 12):
    d.box(4, y, 6, 8, y, 6, RUST), d.box(4, y, 6, 4, y, 10, RUST), d.box(4, y, 26, 8, y, 26, RUST), d.box(8, y, 22, 8, y, 26, RUST)
for y in (9, 13):
    d.box(5, y, 7, 7, y, 9, RUST), d.box(5, y, 23, 7, y, 25, RUST)
d.mark(0, 11, 24, "pipe", "west")
# Steel under it
for z in (19, 26):
    for x in (4, 8):
        d.box(x, 1, z, x, 8, z, GREY)
        d.set(x, 1, z, "foundation")
    d.box(4, 8, z, 8, 8, z, GREY), d.box(5, 4, z, 7, 4, z, GREY) if z == 26 else None
for x in (17, 25, 31):
    d.box(x, 14, 8, x, EAVES + 3, 8, GREY)
# Two open hatches: one inside over the walkway, one outside over the yard
d.box(28, 10, 10, 29, 11, 10, "air"), d.box(28, 9, 10, 29, 9, 10, STEEL), d.box(27, 12, 10, 30, 12, 10, ORANGE)
d.box(8, 10, 20, 8, 11, 21, "air"), d.box(8, 9, 20, 8, 9, 21, STEEL), d.box(8, 12, 20, 8, 12, 21, ORANGE)
d.box(9, 9, 19, 11, 9, 22, HATCH), d.box(9, 10, 19, 11, 10, 19, BARS), d.box(11, 10, 19, 11, 10, 22, BARS), d.box(9, 10, 22, 10, 10, 22, BARS)
d.box(9, 8, 19, 9, 8, 22, GREY), d.box(8, 8, 20, 8, 8, 21, GREY)
d.box(11, 1, 20, 11, 9, 20, STEEL), d.box(10, 1, 20, 10, 9, 20, "ladder[facing=west]")
d.set(11, 10, 20, BARS)

# The walkway along the south side, and its stair in the east
d.box(14, 8, 11, 31, 8, 12, HATCH)
d.box(30, 8, 9, 37, 8, 15, "smooth_stone"), d.box(36, 8, 7, 37, 8, 8, "smooth_stone")
d.flight(30, 1, 5, "east", 8, width=2, material="trim", under=None)
tube(d, [(31, 11, 8), (30, 11, 8)], 2.3, RUST, inner=1.5), d.box(31, 9, 7, 31, 13, 9, STEEL)
for i in range(6):
    d.set(30 + i, 2 + i, 7, BARS)
for x in range(14, 30):                                           # Railings: only where a main comes up is there none
    d.set(x, 9, 13, None), d.set(x, 9, 12, None)
d.box(14, 9, 13, 29, 9, 13, BARS), d.set(14, 9, 12, BARS), d.set(14, 9, 11, BARS)
d.box(14, 8, 13, 29, 8, 13, STEEL)
for x in range(14, 28):
    if d.get(x, 9, 10) is None:
        d.set(x, 9, 10, BARS)
d.box(36, 9, 8, 36, 9, 8, None), d.box(32, 9, 9, 35, 9, 9, BARS), d.set(35, 9, 8, BARS), d.set(35, 8, 8, "smooth_stone"), d.set(35, 8, 7, "smooth_stone"), d.set(35, 9, 7, BARS)
d.set(37, 9, 4, None)
for x in (14, 21):
    d.box(x, 1, 13, x, 7, 13, GREY)
for x in (30, 33):
    d.box(x, 1, 9, x, 7, 9, GREY)
# A ladder onto the pipe, and from there to the crane
d.set(20, 9, 10, STEEL), d.set(20, 13, 10, STEEL), d.box(20, 9, 11, 20, 13, 11, "ladder[facing=south]")
# The booth of the man who listened to the pumps
d.box(33, 9, 11, 33, 12, 15, lambda x, y, z: "glass_pane" if y in (10, 11) else WHITE), d.box(33, 9, 11, 37, 12, 11, lambda x, y, z: "glass_pane" if y in (10, 11) and x < 37 else WHITE)
d.box(33, 13, 11, 37, 13, 15, slab("smooth_stone")), d.box(34, 12, 12, 37, 12, 15, WHITE), d.set(35, 12, 13, LAMP)
d.box(36, 9, 11, 36, 10, 11, "air"), d.set(36, 9, 11, "wood_door[facing=south,half=lower,hinge=left,open=true]"), d.set(36, 10, 11, "wood_door[facing=south,half=upper,hinge=left,open=true]")
for z in (12, 13, 14):
    d.set(34, 9, z, STEEL)
d.set(34, 10, 12, "lever[face=floor,facing=east,powered=false]"), d.set(34, 10, 13, "daylight_detector"), d.set(34, 10, 14, "potted_cactus")
d.set(35, 9, 13, "wood_stairs[facing=east]"), d.loot(35, 9, 15, "office", "north"), d.set(34, 9, 15, "barrel[facing=up]"), d.set(34, 10, 15, "flower_pot")
d.set(37, 9, 15, "chiseled_bookshelf[facing=north]"), d.set(37, 9, 14, "orange_carpet"), d.set(37, 9, 13, "orange_carpet")
# Below it: lockers, a table, a stove
for z in (11, 12, 13, 14):
    d.box(37, 1, z, 37, 2, z, ORANGE if z % 2 else GREY)
    d.set(36, 1, z, "iron_trapdoor[facing=west,half=bottom,open=true]"), d.set(36, 2, z, "iron_trapdoor[facing=west,half=bottom,open=true]") if z != 13 else None
d.set(37, 1, 9, "furnace[facing=west]"), d.set(37, 2, 9, "iron_trapdoor[facing=west,half=bottom,open=false]")
d.box(32, 1, 12, 32, 1, 13, "wood_fence"), d.box(32, 2, 12, 32, 2, 13, "wood_pressure_plate"), d.set(31, 1, 12, "wood_stairs[facing=west]"), d.set(31, 1, 13, "wood_stairs[facing=west]"), d.set(33, 1, 13, "wood_stairs[facing=east]")
d.loot(37, 1, 10, "kitchen", "west"), d.set(33, 8, 13, LAMP), d.set(36, 8, 10, LAMP)
for x in range(7, 35, 9):                                         # Lamps under the roof
    for z in (6, 13):
        y = EAVES + int(roof_at(z))
        d.set(x, y, z, LAMP)

# ------------------------------------------------------------------------------------------------ The winding house

d.box(32, 0, 18, 39, 0, 30, "foundation"), d.box(33, 0, 19, 38, 0, 29, "floor")
d.walls(32, 1, 18, 39, 6, 30, "wall"), d.walls(32, 1, 18, 39, 1, 30, "foundation")
for x in (32, 39):
    for z in (18, 30):
        d.box(x, 1, z, x, 6, z, "accent")
top = d.gable_roof(31, 17, 40, 31, 7, ridge="z", gable="wall")
d.box(34, 2, 30, 37, 4, 30, "glass_pane"), d.box(34, 5, 30, 37, 5, 30, "trim"), d.box(34, 1, 31, 37, 1, 31, slab("trim", top=True))
for z in (20, 24, 27):
    d.box(39, 3, z, 39, 4, z + 1, "glass_pane")
d.box(32, 2, 20, 32, 4, 22, "glass_pane"), d.box(32, 5, 19, 32, 5, 23, "trim")
d.door(32, 1, 27, "east"), d.box(31, 4, 26, 31, 4, 28, slab("trim", top=True)), d.set(31, 3, 29, None)
# The drum, and the rope that goes out to the sheave
for z in range(21, 26):
    for a in range(-2, 3):
        for b in range(-2, 3):
            r = math.hypot(a, b)
            if r < (2.6 if z in (21, 25) else 1.8):
                d.set(36 + a, 3 + b, z, ORANGE if z in (21, 25) and r > 1.8 else STEEL if z in (21, 25) else "coal_block" if z % 2 else "polished_basalt[axis=z]")
d.box(35, 1, 20, 37, 2, 20, GREY), d.box(35, 1, 26, 37, 1, 26, GREY), d.set(36, 3, 20, STEEL), d.box(36, 2, 26, 36, 3, 26, STEEL)
for i in range(1, 12):
    t = i / 12
    x, y = 26 + 10 * t, 23 - 18 * t
    for yy in range(round(23 - 18 * t), round(23 - 18 * (t - 1 / 12)) + (i == 1)):
        x = round(24 + 3 + (36 - 27) * (23 - yy) / 18)
        d.set(x, yy, 23, CHAIN)
# His chair, his brake, a kettle, a target on the wall
d.set(35, 1, 28, "wood_stairs[facing=south]"), d.set(34, 1, 27, STEEL), d.set(36, 1, 27, STEEL), d.set(34, 2, 27, "lever[face=floor,facing=north,powered=false]"), d.set(36, 2, 27, "lever[face=floor,facing=north,powered=false]")
d.set(38, 1, 29, "furnace[facing=west]"), d.set(38, 2, 29, "flower_pot"), d.set(38, 1, 28, "barrel[facing=up]"), d.loot(33, 1, 29, "tools", "north")
d.set(38, 3, 26, "target")
# A board with a hook for every lamp. All of them hang there but one
d.box(33, 2, 18, 38, 4, 18, BLACK), d.box(33, 2, 17, 38, 4, 17, None)
for x in range(33, 39):
    for y in (2, 3, 4):
        d.set(x, y, 19, "tripwire_hook[facing=south]")
        if (x, y) != (36, 3):
            d.set(x, y, 18, LAMP if y != 3 else ORANGE)
d.set(35, 6, 28, LAMP), d.set(36, 7, 23, None)

# ------------------------------------------------------------------------------------------------ The yard

# A small house over the spare ladder
d.box(1, 0, 28, 5, 0, 33, "foundation"), d.walls(1, 1, 28, 5, 3, 33, "wood"), d.box(2, 1, 29, 4, 3, 32, "air")
for x in (1, 5):
    for z in (28, 33):
        d.box(x, 1, z, x, 3, z, "wood_log[axis=y]")
d.gable_roof(0, 27, 6, 34, 4, ridge="z", gable="wood")
d.door(5, 1, 30, "west")
d.set(3, 0, 31, "ladder[facing=north]"), d.set(3, 1, 31, "ladder[facing=north]"), d.box(3, 1, 32, 3, 2, 32, "wood")
d.set(3, 0, 30, "stone_bricks"), d.set(2, 1, 32, "barrel[facing=up]"), d.set(4, 1, 32, "barrel[facing=up]"), d.set(2, 2, 32, "flower_pot"), d.set(3, 5, 30, LAMP)
d.set(1, 2, 30, "glass_pane")
# The settling pond
d.dig(2, -2, 36, 12, -1, 39)
d.box(1, -3, 35, 13, 0, 40, lambda x, y, z: "foundation" if y == 0 or d.get(x, y, z) is None else None)
d.box(2, -2, 36, 12, -1, 39, "water"), d.box(2, -3, 36, 12, -3, 39, "mud"), d.box(2, 0, 36, 12, 0, 39, None)
d.clear(2, 0, 36, 12, 0, 39), d.box(2, 0, 36, 12, 0, 39, "air")
for x in range(1, 14):
    for z in (35, 40):
        d.set(x, 1, z, BARS if x % 4 else ORANGE)
for z in range(36, 40):
    d.set(1, 1, z, BARS)
d.set(12, -1, 36, "stone_brick_slab[type=bottom]"), d.set(12, -1, 37, "stone_brick_slab[type=bottom]")
d.box(6, 0, 35, 7, 1, 35, None)
d.line(9, 1, 33, 9, 1, 36, f"{TUBE}[axis=z]"), d.box(9, 1, 27, 9, 1, 33, f"{TUBE}[axis=z]"), d.set(9, 1, 30, COPPER), d.box(9, 1, 27, 9, 8, 27, None)
# Spare pipe, as thick as a man is tall, and smaller stuff
for z0 in (35, 38):
    for x in range(28, 38):
        for a in range(-1, 2):
            for b in range(-1, 2):
                if (a, b) != (0, 0):
                    d.set(x, 2 + b, z0 + a, STEEL if x in (28, 37) else COPPER if z0 == 35 else RUST)
                else:
                    d.set(x, 2, z0, None)
for x in range(29, 36):
    for a in range(-1, 2):
        for b in range(-1, 2):
            if (a, b) != (0, 0) and b > -1:
                d.set(x, 4 + b, 36 + a + 0, None)
d.set(26, 1, 34, "barrel[facing=up]"), d.set(26, 1, 35, "barrel[facing=south]"), d.set(26, 2, 34, "barrel[facing=up]")
d.box(38, 1, 34, 39, 1, 39, "wood_slab[type=bottom]"), d.box(38, 1, 35, 39, 2, 36, "packed_mud"), d.set(38, 1, 38, "barrel[facing=up]")
for x in (16, 26):                                                # Lamps along the road
    for z in (33, 39):
        d.box(x, 1, z, x, 4, z, POST), d.set(x, 5, z, LAMP), d.set(x, 0, z, "foundation")
line_rock(d, rock)
for (x, y, z), block in list(d.blocks.items()):                   # Under water everything that can hold water does, except in the room with air
    name, state = split(block)
    if y <= WATER and not (x >= 32 and y > -26 and z >= 17) and HOLDS_WATER.search(name):
        d.blocks[x, y, z] = name + "[" + ",".join(f"{k}={v}" for k, v in {**state, "waterlogged": "true"}.items()) + "]"
leaks(d)
d.save()
