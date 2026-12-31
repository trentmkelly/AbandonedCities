import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

# A seed pod as tall as a church: eight curved fins hold a stack of round floors between them, and close over a dome of glass. A shaft runs up
# the middle; people rode a disc in it. Under the dome the air has stayed, and somebody's garden with it.
S = 15
C = 7
d = Design("tower_fins", "Seed pod", type="home", size=S, world="deep")
GLOW, RIM, PANE = "sea_lantern", "pearlescent_froglight[axis=y]", "cyan_stained_glass"
OUTLINE = [(1, 4.6), (3, 4.9), (6, 5.9), (9, 6.8), (12, 7.3), (17, 7.3), (20, 6.8), (24, 6.0), (27, 5.4), (30, 4.4), (32, 3.4), (34, 2.0), (35, 1.2), (36, .4)]
BODY = [(5, 2.9), (7, 4.3), (10, 4.5), (20, 5.1), (25, 4.5), (29, 4.3), (30, 3.7), (31, 3.2), (32, 2.3)]
FLOORS = [6, 11, 16, 21, 26]


def outline(y):
    for (a, ra), (b, rb) in zip(OUTLINE, OUTLINE[1:]):
        if a <= y <= b:
            return ra + (rb - ra) * (y - a) / (b - a)
    return 0


def body(y):
    return next((r for top, r in BODY if y <= top), 0)


def cells(r, inner=-1.0):
    return [(x, z) for x in range(S) for z in range(S) if inner < math.hypot(x - C, z - C) <= r]


def sector(x, z):
    """0 to 7, clockwise from the north: the gaps between the fins."""
    return int((math.degrees(math.atan2(x - C, C - z)) % 360) // 45)


# The ground: light runs out from the foot to the ends of the fins
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "floor" if r < 2.95 else "paving_2" if r < 4.6 else GLOW if abs(abs(x - C) - abs(z - C)) < 1 and r < 7 else "paving" if r < 7.6 else "grass")

# The skin of the rooms. Solid or glass, a different side on every floor
SOLID = {0: (0, 1, 2, 5, 6, 7), 6: (0, 5, 6), 11: (3, 7, 0), 16: (1, 2, 6), 21: (4, 5, 0), 26: ()}
for y in range(1, 33):
    r, floor = body(y), max(f for f in [0] + FLOORS if f <= y)
    above = body(y + 1)
    for x, z in cells(r, min(r, above) - 1 if y >= 26 else r - 1):
        d.set(x, y, z, "wall" if sector(x, z) in SOLID[floor] else PANE)
# The floors stand out between the fins, and their rims are light
for y in FLOORS:
    edge = max(body(y), body(y + 1))
    for x, z in cells(edge + 1.25):
        far = math.hypot(x - C, z - C)
        d.set(x, y, z, "floor" if far <= edge - 1 else "wall" if far <= edge else RIM)

# The fins
for y in range(1, 37):
    far_out = outline(y)
    for x, z in cells(far_out, body(y) - .01):
        a, b = abs(x - C), abs(z - C)
        straight, slanted = min(a, b) == 0, a - b in (0, 1) and (x - C) * (z - C) > 0 or b - a in (0, 1) and (x - C) * (z - C) < 0
        if straight and y >= 5 or slanted:
            d.set(x, y, z, "roof" if y > 30 or y < 3 else "wall")
d.set(C, 36, C, GLOW)

# The shaft
for y in FLOORS:
    d.clear(C - 1, y, C - 1, C + 1, y, C + 1)
d.clear(C - 1, 1, 9, C + 1, 3, 10)
d.box(C - 1, 0, 9, C + 1, 0, 14, "paving_2")
# The disc that carried people, back at the bottom, where it belongs
d.box(C - 1, 1, C - 1, C + 1, 1, C + 1, slab("roof"))
d.set(C, 1, C, slab("trim"))
d.set(C, 0, C, GLOW)
for y in (5, 10, 15, 20, 25):
    for x, z in ((C - 2, C - 2), (C + 2, C - 2), (C - 2, C + 2), (C + 2, C + 2)):
        d.set(x, y, z, "waxed_copper_bulb[lit=true]" if (x + z + y) % 4 else None)

# Ways out onto the rims, between two fins, on another side of every floor
d.clear(8, 7, 10, 9, 9, 12)
d.clear(5, 12, 11, 6, 14, 12)
d.clear(8, 17, 2, 9, 19, 3)
d.clear(2, 22, 5, 3, 24, 6)

# 6: the kitchen
for z, block in ((6, "waxed_copper_grate"), (7, "trim"), (8, "barrel[facing=up]")):
    d.set(4, 7, z, block)
d.set(4, 8, 7, "decorated_pot")
d.set(5, 9, 5, "wood_shelf[facing=east]") if d.get(4, 9, 5) else None
for x, block in ((6, "barrel[facing=south]"), (7, "trim"), (8, "trim")):
    d.set(x, 7, 4, block)
d.set(7, 8, 4, "sea_pickle[pickles=3]")
for z in (6, 7, 8):
    d.set(10, 7, z, stairs("wood", "east"))
d.set(9, 7, 7, slab("trim", top=True))
d.set(9, 8, 7, "decorated_pot")

# 11: the bedroom
d.bed(5, 12, 5, "north", "light_blue")
d.bed(6, 12, 5, "north", "light_blue")
d.set(7, 12, 4, "amethyst_block")
d.set(7, 13, 4, "amethyst_cluster[facing=up]")
d.set(8, 12, 4, "wood_shelf[facing=south]")
d.set(9, 12, 4, "trim")
d.set(9, 13, 4, "decorated_pot")
d.loot(9, 12, 10, "home", "north")
d.set(10, 12, 9, "barrel[facing=west]")
d.set(3, 12, 7, stairs("wood", "west"))
d.set(4, 12, 8, slab("trim"))
d.set(11, 12, 7, stairs("wood", "east"))

# 16: here someone made balls of coloured glass, the way others make bread
for z in (5, 6, 7, 8, 9):
    d.set(10, 17, z, "roof")
for z, glass in ((5, "white"), (6, "light_blue"), (7, "purple"), (9, "magenta")):
    d.set(10, 18, z, glass + "_stained_glass")
d.set(11, 17, 7, "roof")
d.set(10, 18, 8, "heavy_core")
d.set(4, 17, 5, "blast_furnace[facing=east]")
d.set(4, 18, 5, "waxed_copper_grate")
d.set(4, 19, 5, "waxed_lightning_rod[facing=up]")
d.set(4, 17, 6, "roof")
d.loot(4, 17, 9, "workshop", "east")
d.set(5, 17, 10, "barrel[facing=up]")
d.set(5, 18, 10, "amethyst_cluster[facing=up]")
d.set(6, 17, 10, "barrel[facing=north]")
d.set(8, 17, 10, "stonecutter[facing=north]")

# 21: two children, one bed each, and everything they left on the floor
d.bed(9, 22, 5, "north", "yellow") if d.get(9, 22, 4) is None else d.bed(9, 22, 6, "north", "yellow")
d.bed(9, 22, 9, "west", "lime")
d.set(5, 22, 9, "slime_block")
d.set(4, 22, 8, "purple_stained_glass")
d.set(6, 22, 10, "note_block")
d.set(7, 22, 10, "roof")
d.set(7, 23, 10, slab("roof"))
d.set(5, 22, 5, "target")
d.set(7, 22, 4, "wood_shelf[facing=south]")

# 26: the air under the dome, reached by coming up through the floor
garden = [(x, y, z) for y in range(27, 32) for x, z in cells(body(y) - .5) if d.get(x, y, z) is None]
for at in garden:
    d.set(*at, "air")
for x in range(4, 11):
    for z in range(4, 11):
        if d.get(x, 26, z) == "floor" and (x < 6 or z < 6):
            d.set(x, 26, z, "moss_block")
d.set(C, 31, C, "waxed_copper_bulb[lit=true]")
for x, z, plant in ((4, 6, "allium"), (4, 7, "flowering_azalea"), (4, 8, "fern"), (5, 5, "azalea"), (5, 6, "short_grass"), (5, 8, "moss_carpet"), (6, 4, "oxeye_daisy"), (7, 4, "flowering_azalea"),
                    (8, 4, "cornflower"), (8, 5, "moss_carpet"), (9, 5, "allium"), (7, 5, "short_grass")):
    if d.get(x, 27, z) == "air":
        d.set(x, 27, z, plant if d.get(x, 26, z) == "moss_block" else "potted_cornflower")
d.bed(10, 27, 8, "north", "white")
d.set(9, 27, 9, "waxed_copper_grate")
d.set(9, 28, 9, "potted_azure_bluet")
d.set(6, 27, 10, stairs("wood", "west"))
d.set(8, 27, 10, stairs("wood", "east"))
d.set(7, 27, 10, slab("trim", top=True))
d.set(7, 28, 10, "potted_allium")
d.set(5, 27, 9, "barrel[facing=up]")
d.save()
