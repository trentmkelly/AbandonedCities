"""The giant dump truck of the pit, in two states. Shared by haul_truck and haul_truck_2; saves nothing itself.

It faces south. Across its front runs the stair to the deck on layer 7; the cab stands on the driver's left. A ladder goes up
through the canopy, and another one down into the dump body.
"""
import math

from kit import stairs, slab

ORANGE, WORN, BLACK = "orange_concrete", "orange_terracotta", "black_concrete"
PALE, GREY, DARK = "light_gray_concrete", "gray_concrete", "polished_deepslate"
LAMP, RAIL, BARS = "redstone_lamp", "acacia_fence", "iron_bars"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
STEP = "polished_andesite"
AXLE = "polished_basalt[axis=x]"
GLASS = "light_gray_stained_glass"
DECK = 7


def paint(x, y, z):
    return WORN if (x // 3 * 7 + y // 2 * 5 + z // 3 * 11) % 13 == 0 else ORANGE


def pit_floor(d):
    """Gravel and dirt in patches, as around the excavator."""
    bump = [(d.random.random() * d.size, d.random.random() * d.size, 2 + d.random.random() * 3) for _ in range(9)]
    for x in range(d.size):
        for z in range(d.size):
            n = min(math.hypot(x - a, z - b) / r for a, b, r in bump) + d.random.random() * 0.25
            d.set(x, 0, z, "coarse_dirt" if n < 0.95 else "tuff" if n < 1.05 else "gravel")


def tyre(d, x, y, z, width, outer, flat=False):
    """Five across, its lowest corner at x, y, z. It stands with its axle along x, or lies flat. `outer` is the slice that shows its hub."""
    for w in range(width):
        for a in range(5):
            for b in range(5):
                edge, r = a in (0, 4) and b in (0, 4), math.hypot(a - 2, b - 2)
                if flat:
                    block = BLACK if r > 1.5 else None if r < 1 and w == width - 1 else ORANGE if r >= 1 and w == width - 1 else GREY
                    if edge:
                        block = stairs("polished_blackstone", "south" if b == 0 else "north")
                    at = (x + a, y + w, z + b)
                else:
                    block = BLACK if r > 1.5 else (PALE if r == 0 else ORANGE) if w == outer else GREY
                    if r > 1.5 and (a + b) % 2 and not edge:
                        block = "polished_blackstone"
                    if edge:
                        block = stairs("polished_blackstone", "south" if b == 0 else "north", top=a == 0)
                    at = (x + w, y + a, z + b)
                if block:
                    d.set(*at, block)


def chassis(d, cx):
    """Frame, axles, engine, bumper, deck, cab and the stair across the front."""
    for x in (cx - 2, cx + 2):
        d.box(x, 3, 1, x, 4, 13, DARK)
    for z in (1, 6, 9):
        d.box(cx - 2, 3, z, cx + 2, 4, z, DARK)
    d.box(cx - 1, 3, 3, cx + 1, 5, 5, GREY)                                     # rear axle and its gears
    d.box(cx - 5, 3, 4, cx + 5, 3, 4, AXLE), d.box(cx - 5, 3, 12, cx + 5, 3, 12, AXLE)
    for x in (cx - 3, cx + 3):                                                  # tanks behind the front wheels
        d.box(x, 3, 7, x, 5, 8, PALE), d.set(x, 6, 7, "iron_trapdoor[facing=north,half=bottom,open=false]")
    # the engine, seen through its grille
    d.box(cx - 1, 3, 10, cx + 1, 4, 12, GREY)
    for z in (10, 11, 12):
        d.set(cx - 1, 5, z, stairs("polished_deepslate", "west")), d.set(cx + 1, 5, z, stairs("polished_deepslate", "east"))
        d.set(cx, 5, z, "waxed_copper_block" if z != 11 else "waxed_cut_copper")
    d.set(cx, 6, 11, "waxed_copper_block")
    d.box(cx - 2, 5, 10, cx - 2, 6, 13, paint), d.box(cx + 2, 5, 10, cx + 2, 6, 13, paint), d.box(cx - 2, 5, 9, cx + 2, 6, 9, GREY)
    d.box(cx - 3, 2, 14, cx + 3, 6, 14, paint)
    d.box(cx - 2, 3, 14, cx + 2, 6, 14, BARS)
    d.box(cx - 5, 2, 14, cx + 5, 2, 14, BLACK)
    for side in (-1, 1):
        d.box(cx + 4 * side, 3, 14, cx + 5 * side, 3, 14, GREY)
        d.set(cx + 4 * side, 6, 14, LAMP), d.set(cx + 5 * side, 6, 14, LAMP)
        for z in range(10, 15):                                                 # mudguards
            d.set(cx + 6 * side, DECK, z, slab("polished_blackstone", top=True))
    # the deck
    for x in range(cx - 5, cx + 6):
        for z in range(10, 15):
            d.set(x, DECK, z, paint if abs(x - cx) == 5 or z == 14 else GRATE)
    d.box(cx - 2, DECK, 10, cx + 2, DECK, 13, GREY)
    for x in range(cx - 5, cx + 6):
        if x != cx + 1:
            d.set(x, DECK + 1, 14, RAIL)
    for z in range(10, 14):
        d.set(cx - 5, DECK + 1, z, RAIL)
    for i in range(7):                                                          # the stair
        x = cx - 5 + i
        d.set(x, 1 + i, 15, stairs(STEP, "east"))
        if i:
            d.set(x, i, 15, paint)
        for up in (1, 2):
            d.set(x, 1 + i + up, 16, "iron_trapdoor[facing=south,half=bottom,open=true]") if i > 0 and up == 1 else None
    d.set(cx + 2, DECK, 15, paint), d.set(cx + 2, DECK + 1, 15, RAIL)
    # resistors and filters on the right of the driver
    d.box(cx - 4, DECK + 1, 10, cx - 3, DECK + 2, 11, PALE)
    for z in (10, 11):
        d.set(cx - 2, DECK + 2, z, "iron_trapdoor[facing=east,half=bottom,open=true]")
    d.set(cx - 4, DECK + 1, 13, "barrel[facing=up]")
    # the cab
    x1, x2, z1, z2 = cx + 2, cx + 5, 10, 13
    d.walls(x1, DECK + 1, z1, x2, DECK + 1, z2, paint)
    d.walls(x1, DECK + 2, z1, x2, DECK + 3, z2, GLASS)
    for x in (x1, x2):
        for z in (z1, z2):
            d.box(x, DECK + 1, z, x, DECK + 3, z, paint)
    d.door(x1, DECK + 1, 11, "east", "acacia")
    d.set(x1, DECK + 3, 11, paint)
    d.set(cx + 4, DECK + 1, 12, GREY), d.set(cx + 4, DECK + 2, 12, "lever[face=floor,facing=south]")
    d.set(cx + 4, DECK + 1, 11, stairs("dark_oak", "north"))
    d.set(cx + 3, DECK + 1, 12, "loot:home[facing=north]")


def sign(d, x, y, z):
    """The diamond of the mine, hollow, five across, on a side of the body."""
    for a in range(-2, 3):
        for b in range(-2, 3):
            far = abs(a) + abs(b)
            if far <= 2:
                d.set(x, y + b, z + a, BLACK if far else ORANGE)
