"""The old one. Two of her three masts still stand, the third lies over her side and is the way on board. Nobody has put a torch to her.

  Masts       main mast 46 with a top at 25 and a crow's nest at 37, fore mast 42, yards to walk on, what is left of the sails
  Deck 16/15  poop with the wheel | forecastle with the capstan, the bowsprit, and the woman under it
  Deck 11     great cabin with the stern windows | the waist, galley house, hatch | the windlass under the forecastle
  Deck 6      a locked store that can only be reached from the cabin above | cargo | hammocks, the long table
  Deck 1      hold: casks, jars, ballast, and the sand that came in through the hole in her west side
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrecks_kit import *

d = Ship("wreck_windjammer", "Windjammer on the beach", size=57, world="site")

CX = 28
HOLD, TWEEN, MAIN, POOP, FORE = 1, 6, 11, 16, 15
BREAK_AFT, BREAK_FORE = 14, 38                                      # Where the poop ends and the forecastle begins
FOREMAST, MAINMAST, MIZZEN = 36, 24, 10
OCHRE = "yellow_terracotta"
old = Noise("windjammer", 7, 2.2, 11)
moss = Noise("windjammer-moss", 5, 4, 6)
torn = Noise("windjammer-sail", 4, 5, 4)


def half(y, z):
    tip = 40.5 + 0.3 * y + 0.022 * y * y
    tail = {1: 9, 2: 8, 3: 7, 4: 6, 5: 6, 6: 5, 7: 5, 8: 4, 9: 4}.get(y, 3)
    if z > tip or z < tail or y > 14 and BREAK_AFT < z < BREAK_FORE or y > FORE and z > BREAK_AFT:
        return -1
    middle = {1: 3.3, 2: 4.7, 3: 5.7, 4: 6.2, 5: 6.5, 6: 6.6, 7: 6.6, 8: 6.5, 9: 6.4, 10: 6.3}.get(y, 6.1)
    t = min(1, (tip - z + 0.5) / 15)
    fore = 1 - (1 - t) ** (2 + 0.06 * y)
    low = max(0, 8 - y) / 8
    aft = min(1, 0.82 - 0.6 * low + (z - tail) / (6 + 9 * low))
    return middle * fore * aft


def timber(x, y, z):
    n = old.share(x, y, z)
    return "dark_oak_planks" if n < 0.5 else "spruce_planks" if n < 0.86 else "stripped_spruce_wood[axis=z]"


def paint(x, y, z):
    if y == 1 and abs(x - CX) < half(1, z) - 1:
        return "spruce_planks"
    if y <= 3:                                                      # Copper against the worms, green with age, gone in places
        n = old.share(x * 1.3, y * 3, z)
        return "waxed_oxidized_cut_copper" if n < 0.5 else VERDIGRIS if n < 0.78 else "dark_oak_planks"
    if y == 9:
        return OCHRE if old.share(x, y + 40, z) < 0.72 else timber(x, y, z)
    if moss.share(x, y, z) > 0.93:
        return "moss_block"
    return timber(x, y, z)


hull = Hull(d, CX, half, 1, 16, 3, 50)
hull.draw(lambda x, y, z: None if y in (13, 14) and BREAK_AFT < z < BREAK_FORE or y == POOP and z <= BREAK_AFT and (x, y - 1, z) in hull.cells else paint(x, y, z))
hull.soften(lambda x, y, z: ("waxed_oxidized_cut_copper" if old.share(x, y, z) < 0.6 else "waxed_weathered_cut_copper") if y <= 3 else "dark_oak" if old.share(x, y, z) < 0.5 else "spruce")
deck = lambda x, y, z: "spruce_planks" if old.share(x * 2.5, y, z * 0.7) < 0.7 else "stripped_spruce_log[axis=z]" if old.share(x * 2.5, y, z * 0.7) < 0.92 else "oak_planks"
hull.deck(TWEEN, deck)
hull.deck(MAIN, deck)
for x, y, z in hull.cells:                                          # Poop and forecastle, from edge to edge
    if y == POOP and z <= BREAK_AFT or y == FORE and z >= BREAK_FORE:
        d.plates.discard((x, y, z))
        rim = any((x + a, y, z + b) not in hull.cells for a, b in SIDES.values())
        d.set(x, y, z, "dark_oak_planks" if rim else deck(x, y, z))
d.closed = True

# Gun ports in the ochre band, painted ones, and the rails on top of her sides
for z in range(14, 40, 4):
    for side in (-1, 1):
        x = hull.side(9, z, side)
        d.closed = False
        d.set(x, 9, z, "black_terracotta")
        d.set(x + side, 10, z, f"dark_oak_trapdoor[facing={'west' if side < 0 else 'east'},half=bottom,open=false]" if z % 8 == 2 else None)
        d.closed = True
for z in range(BREAK_AFT + 1, BREAK_FORE):
    for side in (-1, 1):
        x = hull.side(12, z, side)
        d.set(x, 13, z, "dark_oak_slab[type=bottom]" if z % 4 else "dark_oak_planks")


def topside(y, z1, z2, gaps=()):
    """A rail with turned posts round a raised deck."""
    cells = {(x, z) for x, h, z in hull.cells if h == y and z1 <= z <= z2}
    for x, z in cells:
        if (x, z) not in gaps and any((x + a, z + b) not in cells for a, b in SIDES.values()):
            d.set(x, y + 1, z, "dark_oak_fence")


topside(POOP, 3, BREAK_AFT, gaps={(x, BREAK_AFT) for x in (CX - 5, CX - 4, CX + 4, CX + 5)} | {(x, z) for x in (CX + 5, CX + 6) for z in (9, 10, 11)})
topside(FORE, BREAK_FORE, 50, gaps={(x, BREAK_FORE) for x in (CX - 4, CX - 3, CX + 3, CX + 4)})

# ------------------------------------------------------------------------------------------------ Bulkheads and stairs

panel = "stripped_dark_oak_wood[axis=y]"
hull.wall(BREAK_AFT, MAIN + 1, POOP - 1, lambda x, y, z: OCHRE if (x - CX) % 3 == 0 else panel)
hull.wall(BREAK_FORE, MAIN + 1, FORE - 1, lambda x, y, z: "dark_oak_planks" if (x - CX) % 3 else "stripped_spruce_log[axis=y]")
hull.wall(12, TWEEN + 1, MAIN - 1, "dark_oak_planks")
hull.wall(13, HOLD + 1, TWEEN - 1, "dark_oak_planks")
d.clear(CX + 1, HOLD + 1, 13, CX + 1, HOLD + 2, 13)
d.box(CX - 1, HOLD + 1, 11, CX, HOLD + 2, 12, "white_wool")         # Spare sails that were never bent
d.box(CX + 2, HOLD + 1, 11, CX + 2, HOLD + 2, 11, "hay_block[axis=y]")
for side in (-1, 1):
    # From the waist up to the poop and the forecastle
    d.flight(CX + side * 4, MAIN + 1, 19, "north", 5, 1, "dark_oak", "dark_oak_planks")
    d.flight(CX + side * 4, MAIN + 1, 34, "south", 4, 1, "dark_oak", "dark_oak_planks")
    for i in range(5):
        d.set(CX + side * 3, MAIN + 2 + i, 19 - i, "dark_oak_fence") if i < 4 else None
        d.set(CX + side * 3, MAIN + 1 + i, 19 - i, "dark_oak_fence") if i < 4 else None
d.flight(CX - 3, TWEEN + 1, 22, "north", 5, 2, "spruce", "spruce_planks")
d.flight(CX + 2, HOLD + 1, 33, "north", 5, 2, "spruce", "spruce_planks")
for z in range(18, 23):
    for x in (CX - 4, CX - 1):
        d.set(x, MAIN + 1, z, "spruce_fence")
    d.set(CX - 4, MAIN + 1, z, "spruce_fence")
for x in range(CX - 4, CX):
    d.set(x, MAIN + 1, 22, "spruce_fence")
for z in range(29, 34):
    d.set(CX + 1, TWEEN + 1, z, "spruce_fence")
d.set(CX + 2, TWEEN + 1, 33, "spruce_fence")
d.set(CX + 3, TWEEN + 1, 33, "spruce_fence")
d.set(CX + 4, TWEEN + 1, 33, "spruce_fence")
for z in range(29, 33):
    d.set(CX + 4, TWEEN + 1, z, "spruce_fence")
d.door(CX + 2, MAIN + 1, BREAK_AFT, "north", "dark_oak")
d.clear(CX - 1, MAIN + 1, BREAK_FORE, CX + 1, MAIN + 2, BREAK_FORE)

# ------------------------------------------------------------------------------------------------ Masts, yards, rags

WOOD, BAND = "stripped_spruce_log", "dark_oak_log"


def mast(z, foot, top, hounds, nest=None):
    """A mast: thick up to the platform at the hounds, one block above. A ladder leads up behind it."""
    for y in range(foot, top + 1):
        d.set(CX, y, z, f"{BAND if y % 6 == 0 else WOOD}[axis=y]")
        if MAIN < y < hounds:
            for a, b in SIDES.values():
                d.set(CX + a, y, z + b, f"{BAND if y % 6 == 0 else WOOD}[axis=y]")
    ladder(d, CX, MAIN + 1, hounds, z - 2, "north")
    for a in range(-3, 4):
        for b in range(-3, 4):
            if abs(a) + abs(b) < 5 and (a, b) not in ((0, 0), (0, -2)):
                d.set(CX + a, hounds, z + b, "spruce_planks")
                if max(abs(a), abs(b)) == 3 or abs(a) + abs(b) == 4:
                    d.set(CX + a, hounds + 1, z + b, "spruce_fence")
    if nest:
        d.set(CX, hounds, z - 1, "spruce_planks")
        ladder(d, CX, hounds + 1, nest, z - 1, "north")
        for a in range(-2, 3):
            for b in range(-2, 3):
                if abs(a) + abs(b) < 4 and (a, b) not in ((0, 0), (0, -1)):
                    d.set(CX + a, nest, z + b, "spruce_planks")
                    if max(abs(a), abs(b)) == 2:
                        d.set(CX + a, nest + 1, z + b, "spruce_trapdoor[facing=%s,half=bottom,open=true]" % ("west" if a == 2 else "east" if a == -2 else "north" if b == 2 else "south"))


def yard(z, y, reach, drop, keep, shift=1, below=None):
    """A yard with its sail: cloth that fills towards the bow, as long as `drop`, of which a share `keep` is left."""
    for a in range(-reach, reach + 1):
        d.set(CX + a, y, z + shift, f"{'stripped_dark_oak_log' if abs(a) < reach - 2 else 'dark_oak_log'}[axis=x]")
        if abs(a) == reach:
            continue
        # Each strip is torn off at a height of its own
        strip = torn.share(a * 1.0 + 100, y, z)
        left = drop if strip < keep else round(drop * max(0, 1 - (strip - keep) * 2.4))
        for h in range(1, left + 1):
            belly = round(1.7 * math.sin(math.pi * min(1, h / drop)) * (1 - (a / (reach + 1)) ** 2))
            if torn.share(a + 50, (y - h) * 1.4, z) > 0.86 and h > 2:
                break
            cloth = "white_wool" if old.share(a * 2, h * 2.5 + y, z) < 0.68 else "light_gray_wool"
            at = (CX + a, y - h, z + shift + belly)
            if d.get(*at) is None:
                d.set(*at, cloth)
            before = round(1.7 * math.sin(math.pi * min(1, (h - 1) / drop)) * (1 - (a / (reach + 1)) ** 2))
            if before != belly and h > 1 and d.get(CX + a, y - h, z + shift + before) is None:
                d.set(CX + a, y - h, z + shift + before, cloth)


mast(MAINMAST, 2, 46, 25, 37)
mast(FOREMAST, 2, 42, 23)
yard(MAINMAST, 22, 13, 8, 0.25, 2)
yard(MAINMAST, 32, 11, 8, 0.55)
yard(MAINMAST, 41, 7, 6, 0.3)
yard(FOREMAST, 20, 12, 5, 0.1, 2)
yard(FOREMAST, 29, 10, 7, 0.45)
yard(FOREMAST, 37, 6, 5, 0.2)
d.set(CX, 47, MAINMAST, "waxed_cut_copper_slab[type=bottom]")
d.box(CX, 45, MAINMAST - 1, CX, 45, MAINMAST - 4, lambda x, y, z: "red_wool")   # A pennant
d.box(CX, 44, MAINMAST - 1, CX, 44, MAINMAST - 2, "red_wool")
for z, hounds in ((MAINMAST, 25), (FOREMAST, 23)):                  # Shrouds: ropes from the sides up to the tops
    for side in (-1, 1):
        for c in (-3, -1, 1):
            base = hull.side(12, z + c, side)
            reach, rise = abs(base - CX) - 2, hounds - 14
            for i in range(rise + 1):
                x = base - side * round(reach * i / rise)
                at = (x, 14 + i, z + round(c * (1 - i / rise)))
                if d.get(*at) is None:
                    d.set(*at, "dark_oak_fence" if c == -1 and i % 2 == 0 else chain())
# Stays between the masts
for i in range(0, 12):
    at = (CX, 38 - round(i * 1.25), MAINMAST + 2 + i)
    if d.get(*at) is None and i < 9:
        d.box(CX, at[1] - 1, at[2], CX, at[1], at[2], chain())

# The bowsprit, and its net
for i in range(13):
    z, y = 44 + i, FORE + 1 + round(i * 0.42)
    d.set(CX, y, z, f"{WOOD if i % 5 else BAND}[axis=z]")
    if i < 5:
        for a in (-1, 1):
            d.set(CX + a, y, z, "dark_oak_slab[type=bottom]")

# The mizzen went over the side. Its stump, and the long way up on its back
d.box(CX, 2, MIZZEN, CX, POOP + 2, MIZZEN, f"{WOOD}[axis=y]")
d.set(CX, POOP + 3, MIZZEN, "spruce_fence")
d.set(CX + 1, POOP + 1, MIZZEN, "spruce_slab[type=bottom]")
steps = []
for i in range(0, 24):
    x, y = 32 + i, round(POOP + 1 - i * 16 / 23)
    steps.append((x, y))
    for c in (MIZZEN, MIZZEN + 1):
        if x < 57:
            if i < 3:
                d.closed = False
            d.set(x, y, c, f"{WOOD if i % 7 else BAND}[axis=x]")
            d.closed = True
            if i > 3 and c == MIZZEN and d.get(x, y - 1, c) is None and y > 1:
                d.set(x, y - 1, c, "spruce_slab[type=top]")
for x in range(CX + 4, CX + 8):                                     # The rail it broke
    for z in (9, 10, 11, 12):
        if d.get(x, POOP + 1, z) == "dark_oak_fence" and z in (10, 11):
            d.clear(x, POOP + 1, z, x, POOP + 1, z)
for i, a in enumerate(range(-7, 9)):                                # Its yard, flat on the sand with the sail still on it
    d.set(50, 4 if abs(a) < 2 else 3 if abs(a) < 3 else 2 if abs(a) < 5 else 1, MIZZEN + a, "stripped_dark_oak_log[axis=z]") if a not in (0, 1) else None
for x in range(42, 50):
    for z in range(13, 21):
        if torn.share(x, 3, z) < 0.62 and d.get(x, 1, z) is None:
            d.set(x, 1, z, "white_wool" if torn.share(x * 3, 9, z * 3) < 0.2 else "white_carpet")
for a, b in ((-1, 2), (0, 2), (1, 2), (-1, -1), (1, -1), (0, -1)):  # Its top lies a little further on
    d.set(54 + a, 1, MIZZEN + b, "spruce_planks")
for i in range(7):                                                  # A rope that would not let go
    d.set(CX + 7 + i, 13 - i * 2, 13, chain())
    d.set(CX + 7 + i, 12 - i * 2, 13, chain()) if 12 - i * 2 > 0 else None

# ------------------------------------------------------------------------------------------------ The woman under the bowsprit

SKIN, HAIR, GOWN, GOLD = "white_terracotta", "brown_terracotta", "warped_planks", "yellow_terracotta"
d.closed = False


def wood(x1, y1, z1, x2, y2, z2, block):
    d.box(CX + x1, y1, z1, CX + x2, y2, z2, block)


wood(-1, 6, 44, 1, 7, 46, GOWN)                                     # Her gown, blown back along the stem
wood(-1, 8, 45, 1, 8, 48, GOWN)
wood(-1, 9, 46, 1, 9, 49, GOWN)
wood(0, 7, 47, 0, 7, 47, GOWN)
wood(-1, 10, 47, 1, 11, 50, GOWN)
wood(-1, 10, 50, 1, 10, 50, GOLD)                                   # A belt
for side in (-1, 1):
    wood(side * 2, 8, 44, side * 2, 9, 46, GOWN)
    d.set(CX + side * 2, 7, 44, GOWN)
    d.set(CX + side * 2, 10, 46, stairs("warped", "south", top=False))
    d.set(CX + side * 2, 7, 46, stairs("warped", "north", top=True))
d.set(CX, 6, 47, stairs("warped", "north", top=True))
wood(-2, 12, 48, 2, 13, 51, GOWN)                                   # Shoulders
wood(-1, 13, 51, 1, 13, 51, SKIN)
d.set(CX, 12, 51, GOLD)
wood(-1, 14, 50, 1, 16, 52, SKIN)                                   # Her head
wood(-1, 14, 50, 1, 16, 50, HAIR)
wood(-1, 16, 50, 1, 16, 52, HAIR)
wood(-1, 17, 50, 1, 17, 51, "brown_terracotta")
for side in (-1, 1):
    wood(side * 2, 13, 49, side * 2, 16, 50, HAIR)
    d.set(CX + side * 2, 16, 51, HAIR)
wood(-1, 12, 47, 1, 15, 49, HAIR)
d.set(CX, 14, 53, "crimson_button[face=wall,facing=south]")         # Her mouth
wood(2, 13, 52, 3, 13, 52, GOWN)                                    # One hand over her eyes
d.set(CX + 3, 14, 53, GOWN)
d.set(CX + 3, 13, 53, GOWN)
d.set(CX + 2, 15, 53, GOLD)
d.set(CX + 3, 15, 53, GOWN)
wood(-1, 15, 53, 1, 15, 53, SKIN)
wood(-3, 12, 51, -3, 13, 52, GOWN)                                  # The other holds out a light
wood(-3, 13, 53, -3, 13, 54, GOWN)
d.set(CX - 3, 13, 55, SKIN)
d.set(CX - 3, 12, 55, chain())
d.set(CX - 3, 11, 55, LAMP)
d.set(CX - 3, 10, 55, "dark_oak_trapdoor[facing=north,half=top,open=false]")
d.closed = True
# What the men from the yard put down in front of her, in a half circle, before they went around her
for x, z, block in ((-6, 52, "flower_pot"), (-5, 54, "potted_red_tulip"), (-3, 55, "decorated_pot[facing=south]"), (-1, 56, "potted_white_tulip"), (5, 54, "potted_poppy"), (3, 55, "barrel[facing=up]"),
                    (6, 52, "cauldron"), (7, 50, "potted_oxeye_daisy"), (-7, 50, "potted_cornflower")):
    d.set(CX + x, 1, z, block)
d.set(CX + 3, 2, 55, "cake[bites=0]")

# ------------------------------------------------------------------------------------------------ Her stern

d.closed = False
for x, y, z in list(hull.skin):
    if z == 3 and 12 <= y <= 14:
        a = abs(x - CX)
        d.set(x, y, z, OCHRE if a % 2 == 1 or a >= 5 else PANE)
for y, block in ((11, OCHRE), (15, OCHRE)):
    for x in range(CX - 5, CX + 6):
        if (x, y, 3) in hull.cells:
            d.set(x, y, 3, block)
            d.set(x, y, 2, stairs("dark_oak", "south", top=y == 11) if y == 11 else "dark_oak_slab[type=top]")
for x in range(CX - 5, CX + 6, 2):
    d.box(x, 12, 2, x, 14, 2, "dark_oak_fence")
for side in (-1, 1):                                                # Quarter galleries
    for z in range(5, 9):
        x = hull.side(12, z, side)
        d.box(x + side, 11, z, x + side, 11, z, "dark_oak_planks")
        d.box(x + side, 15, z, x + side, 15, z, "dark_oak_slab[type=bottom]")
        d.box(x + side, 12, z, x + side, 14, z, PANE if z in (6, 7) else OCHRE)
        d.set(x + side, 10, z, stairs("dark_oak", "west" if side > 0 else "east", top=True))
        if z in (6, 7):
            d.clear(x, 12, z, x, 14, z)
            d.plates.discard((x, 12, z))
for x in range(CX - 4, CX + 5):                                     # A carved board, and the great lantern on top
    d.set(x, POOP + 1, 3, "dark_oak_planks" if abs(x - CX) < 4 else "dark_oak_slab[type=bottom]")
    if abs(x - CX) < 3:
        d.set(x, POOP + 2, 3, OCHRE if abs(x - CX) < 2 else "dark_oak_slab[type=bottom]")
d.set(CX, POOP + 3, 3, LAMP)
d.set(CX, POOP + 4, 3, "waxed_cut_copper_slab[type=bottom]")
for y in range(1, 9):                                               # The rudder
    tail = {1: 9, 2: 8, 3: 7, 4: 6, 5: 6, 6: 5, 7: 5, 8: 4}[y]
    d.set(CX, y, tail - 1, "dark_oak_planks")
    if y < 6:
        d.set(CX, y, tail - 2, "dark_oak_planks")
    if y < 4:
        d.set(CX, y, tail - 3, "waxed_oxidized_cut_copper")
# The hole in her west side, and the sand inside
for y in range(1, 6):
    for z in range(18, 26):
        if (z - 21.5) ** 2 / 9 + (y - 2.6) ** 2 / 6 < 1 - 0.5 * (torn.share(z * 3, y * 3, 7) - 0.5):
            for x in range(CX - 8, CX - 3):
                if y > 1:
                    d.breach(x, y, z, x, y, z)
d.closed = True
for x in range(CX - 8, CX):
    for z in range(17, 27):
        reach = 7 - math.hypot((x - CX + 6) * 0.9, z - 21.5)
        if reach > 1.5 and (x, 2, z) not in d.plates:
            under = d.get(x, 1, z)
            if under is None:
                d.set(x, 1, z, "sand" if reach > 2.7 else "sandstone_slab[type=bottom]")
            if reach > 4.4 and x > CX - 6 and d.get(x, 2, z) is None:
                d.set(x, 2, z, "sandstone_slab[type=bottom]")
            elif under and x > CX - 4:
                d.set(x, 1, z, "sand")

# ------------------------------------------------------------------------------------------------ Hold and 'tween deck


def put(x, y, z, block):
    """Only where there is room inside her."""
    if (CX + x, y, z) in hull.cells and d.get(CX + x, y, z) is None:
        d.set(CX + x, y, z, block)


for z in range(14, 40):                                             # Casks in rows, jars between them, stones along the keel
    for side in (-1, 1):
        for y in (2, 3):
            w = math.floor(half(y, z)) - 1
            for a in range(w - (2 if y == 2 else 1), w + 1):
                if a < 2 or side < 0 and 16 < z < 27 or 28 < z < 35 and side > 0:
                    continue
                kind = (z // 3 + (side > 0)) % 4
                put(side * a, y, z, None if z % 3 == 2 else "barrel[facing=north]" if kind in (0, 2) else "decorated_pot[facing=north]" if kind == 1 and y == 2 else "hay_block[axis=x]" if kind == 3 else None)
d.loot(CX + 3, 2, 26, "warehouse", "west")
d.loot(CX - 2, 2, 37, "tools", "north")
for z in (16, 20, 28, 40):                                          # Knees under the beams
    for y, deckat in ((TWEEN - 1, 0), (MAIN - 1, 0)):
        for side in (-1, 1):
            w = math.floor(half(y, z)) - 1
            put(side * w, y, z, stairs("dark_oak", "east" if side > 0 else "west", top=True))
for z in (14, 21, 28, 38):
    d.set(CX + 1, TWEEN - 1, z, LAMP)
# Cargo that somebody has lashed down, then the crew
for z, x, h, block in ((14, 3, 2, "barrel[facing=up]"), (16, 4, 1, "spruce_planks"), (15, -4, 2, "hay_block[axis=y]"), (24, 4, 2, "spruce_planks"), (26, 4, 1, "barrel[facing=up]"), (26, -4, 2, "barrel[facing=north]")):
    for a in (0, 1):
        for b in (0, 1):
            for y in range(h):
                put(x + (a if x > 0 else -a), TWEEN + 1 + y, z + b, block)
for z in (30, 33, 36):                                              # Hammocks between posts
    for side in (-1, 1):
        w = math.floor(half(8, z)) - 1
        x = side * (w - 1)
        if side > 0 and z < 34:
            x = side * w
        put(x, TWEEN + 1, z, "dark_oak_fence")
        put(x, TWEEN + 2, z, "dark_oak_fence")
        put(x, TWEEN + 1, z + 3, "dark_oak_fence")
        put(x, TWEEN + 2, z + 3, "dark_oak_fence")
        for c in (1, 2):
            put(x, TWEEN + 2, z + c, "white_wool" if z != 33 else "light_gray_wool")
        put(x - side, TWEEN + 1, z + 1, "barrel[facing=up]" if z == 30 else None)
for z in range(34, 38):                                             # The long table, a game still on it
    put(0, TWEEN + 1, z, "spruce_trapdoor[facing=north,half=top,open=false]") if z != FOREMAST else None
    put(-1, TWEEN + 1, z, "spruce_stairs[facing=west,half=bottom]")
put(0, TWEEN + 2, 34, chip("spruce"))
put(0, TWEEN + 2, 35, "flower_pot")
put(0, TWEEN + 2, 37, chip("birch"))
d.loot(CX + 2, TWEEN + 1, 41, "home", "north")
for z in (20, 27, 34, 40):
    d.set(CX + 1, MAIN - 1, z, LAMP)

# ------------------------------------------------------------------------------------------------ The waist, the galley house, the forecastle

d.box(CX - 2, MAIN + 1, 28, CX + 2, MAIN + 3, 32, lambda x, y, z: "dark_oak_planks" if x in (CX - 2, CX + 2) or z in (28, 32) else None)
d.box(CX - 2, MAIN + 4, 28, CX + 2, MAIN + 4, 32, "spruce_slab[type=bottom]")
d.door(CX + 2, MAIN + 1, 30, "west", "dark_oak")
d.set(CX - 2, MAIN + 2, 30, PANE)
d.set(CX, MAIN + 1, 29, "campfire[facing=north,lit=false]")
d.set(CX - 1, MAIN + 1, 29, "bricks")
d.set(CX + 1, MAIN + 1, 29, "bricks")
d.box(CX, MAIN + 4, 29, CX, MAIN + 5, 29, "brick_wall")
d.set(CX - 1, MAIN + 1, 31, "barrel[facing=up]")
d.set(CX - 1, MAIN + 2, 31, "flower_pot")
d.loot(CX, MAIN + 1, 31, "kitchen", "north")
for x in range(CX - 1, CX + 2):                                     # Upturned boat on the roof
    d.box(x, MAIN + 5, 30, x, MAIN + 5, 31, "spruce_slab[type=bottom]") if x != CX else d.box(x, MAIN + 5, 30, x, MAIN + 5, 32, "spruce_planks")
for x in range(CX + 1, CX + 4):                                     # Main hatch with its grating
    for z in range(19, 22):
        d.set(x, MAIN, z, "dark_oak_trapdoor[facing=north,half=top,open=false]")
for x in range(CX, CX + 5):
    for z in range(18, 23):
        if x in (CX, CX + 4) or z in (18, 22):
            d.set(x, MAIN + 1, z, "dark_oak_slab[type=bottom]") if d.get(x, MAIN + 1, z) is None else None
for side in (-1, 1):                                                # Ropes and buckets along the sides
    for z in (21, 25, 30):
        w = math.floor(half(12, z)) - 1
        put(side * w, MAIN + 1, z, "hay_block[axis=y]" if z == 25 else "cauldron" if side > 0 else "barrel[facing=up]")
for a in (-1, 0, 1):                                                # Windlass under the forecastle, with its chains
    d.set(CX + a, MAIN + 1, 42, "stripped_dark_oak_log[axis=x]")
d.set(CX - 2, MAIN + 1, 42, "dark_oak_fence")
d.set(CX + 2, MAIN + 1, 42, "dark_oak_fence")
d.box(CX - 1, MAIN + 1, 43, CX - 1, MAIN + 1, 45, chain("z"))
d.box(CX + 1, MAIN + 1, 43, CX + 1, MAIN + 1, 45, chain("z"))
d.set(CX, FORE - 1, 40, LAMP)
put(-3, MAIN + 1, 40, "smithing_table")
put(3, MAIN + 1, 40, "barrel[facing=up]")
put(3, MAIN + 1, 41, "barrel[facing=up]")
d.set(CX, FORE + 1, 41, "stripped_dark_oak_log[axis=y]")            # Capstan
for side, (a, b) in SIDES.items():
    d.set(CX + a, FORE + 1, 41 + b, "dark_oak_fence")
d.set(CX, FORE + 2, 41, "dark_oak_slab[type=bottom]")
d.box(CX - 1, FORE + 1, 39, CX - 1, FORE + 2, 39, "dark_oak_fence") # The bell
d.box(CX + 1, FORE + 1, 39, CX + 1, FORE + 2, 39, "dark_oak_fence")
d.box(CX - 1, FORE + 3, 39, CX + 1, FORE + 3, 39, "dark_oak_slab[type=bottom]")
d.set(CX, FORE + 2, 39, "bell[attachment=ceiling,facing=north]")
d.set(CX, FORE + 3, 39, "dark_oak_planks")
for side in (-1, 1):                                                # Anchors on the bows
    x = CX + side * 6
    d.box(x, 9, 43, x, 13, 43, "polished_blackstone_wall")
    d.box(x, 9, 42, x, 9, 44, "polished_blackstone")
    d.set(x, 10, 41, "polished_blackstone_wall")
    d.set(x, 10, 45, "polished_blackstone_wall")
    d.set(x, 9, 41, "polished_blackstone")
    d.set(x, 9, 45, "polished_blackstone")
    d.box(CX + side * 5, 14, 43, x, 14, 43, "dark_oak_log[axis=x]")

# ------------------------------------------------------------------------------------------------ The great cabin

for x, y, z in hull.cells:
    if y == MAIN and z < BREAK_AFT and z > 3 and (x, y, z) not in hull.skin:
        d.set(x, y, z, "dark_oak_planks" if (x + z) % 2 else "birch_planks")
for x in range(CX - 4, CX + 5):                                     # A bench under the windows
    d.set(x, MAIN + 1, 4, "red_wool" if abs(x - CX) % 2 == 0 else stairs("dark_oak", "north"))
d.box(CX - 1, MAIN + 1, 7, CX + 1, MAIN + 1, 7, "dark_oak_trapdoor[facing=north,half=top,open=false]")
d.box(CX - 1, MAIN + 1, 8, CX + 1, MAIN + 1, 8, "dark_oak_trapdoor[facing=south,half=top,open=false]")
d.box(CX - 2, MAIN + 1, 6, CX + 2, MAIN + 1, 9, lambda x, y, z: None if d.get(x, y, z) else "red_carpet")
model(d, CX - 1, MAIN + 2, 7, "old")                                # The one that is missing from the office in the yard
d.set(CX + 1, MAIN + 2, 8, "flower_pot")
d.set(CX - 1, MAIN + 2, 8, "white_carpet")
d.set(CX, MAIN + 1, 9, "dark_oak_stairs[facing=south,half=bottom]")
d.set(CX + 2, MAIN + 1, 6, "cartography_table")
d.bed(CX + 4, MAIN + 1, 11, "north", "red")
d.set(CX + 4, MAIN + 1, 12, "dark_oak_planks")
d.box(CX + 4, MAIN + 1, 13, CX + 4, MAIN + 3, 13, "bookshelf")
d.box(CX - 4, MAIN + 1, 13, CX - 2, MAIN + 2, 13, lambda x, y, z: "chiseled_bookshelf[facing=north]" if (x + y) % 2 else "bookshelf")
d.set(CX - 4, MAIN + 1, 9, "jukebox")
d.set(CX - 4, MAIN + 1, 10, "decorated_pot[facing=east]")
d.loot(CX - 4, MAIN + 1, 11, "books", "east")
d.set(CX, POOP - 1, 7, LAMP)
d.set(CX + 3, POOP - 1, 12, LAMP)
# Behind the foot of her bed a flap in the floor leads down to a room without a door
d.set(CX + 3, MAIN, 9, "dark_oak_trapdoor[facing=south,half=top,open=true]")
ladder(d, CX + 3, TWEEN + 1, MAIN, 9, "north")
d.box(CX + 3, TWEEN + 1, 10, CX + 3, MAIN - 1, 10, "dark_oak_planks")
d.set(CX + 3, MAIN + 1, 9, "red_carpet")
d.loot(CX - 2, TWEEN + 1, 8, "treasure", "east")
for x, z, block in ((-3, 10, "decorated_pot[facing=east]"), (-3, 11, "barrel[facing=up]"), (-2, 11, "barrel[facing=up]"), (0, 11, "chiseled_bookshelf[facing=north]"), (1, 11, "bookshelf"), (-1, 7, "flower_pot")):
    put(x, TWEEN + 1, z, block)
d.set(CX + 1, MAIN - 1, 9, LAMP)
# On the poop: the wheel, the compass, a skylight
d.set(CX, POOP + 1, 12, "dark_oak_fence")
d.set(CX, POOP + 2, 12, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
d.set(CX - 1, POOP + 1, 12, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
d.set(CX + 1, POOP + 1, 12, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
d.set(CX, POOP + 1, 13, "lodestone")
d.box(CX - 1, POOP + 1, 6, CX + 1, POOP + 1, 7, "dark_oak_slab[type=bottom]")
d.box(CX - 1, POOP, 6, CX + 1, POOP, 7, "glass")
d.box(CX - 3, POOP + 1, 5, CX - 3, POOP + 1, 7, stairs("dark_oak", "west"))

d.save()
