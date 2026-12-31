import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from orchard_kit import *

# Three homes, one below the other, each built by the children of the one above. Under the last one hangs the lamp they all kept burning
S, C, TOP = 17, 8, 24
d = Design("lantern_house", "Lantern house", type="hanging", size=S, world="end")
PLOT = [(x, z) for x in range(S) for z in range(S)]
eight = lambda dx, dz: oct(dx, dz, .72)
ring8 = lambda r, inner=-1: disc(S, r, inner, eight)
far = lambda x, z: eight(x - C, z - C)


def vertex(x, z, wide=.7):
    """On one of the eight edges where two faces meet."""
    dx, dz = abs(x - C), abs(z - C)
    a, b = max(dx, dz), min(dx, dz)
    return abs(b - a * .41) < wide


def eave(y, r, material="roof"):
    """A thin roof with corners that turn up, and small lights below them."""
    cells = ring8(r)
    fill(d, cells, y, y, material)
    fill(d, ring8(r - 1.2), y + 1, y + 1, material)
    for x, z in edge(cells):
        side = facing_out(x - C, z - C)
        d.set(x, y, z, stairs(material, opposite(side), top=True))
    for x, z in edge(ring8(r - 1.2)):
        d.set(x, y + 1, z, stairs(material, opposite(facing_out(x - C, z - C))))
    for x, z in cells:                                                # Hips, that end in the raised corners
        if far(x, z) > 6.95 and vertex(x, z, .85):
            d.set(x, y + 1, z, "trim")
            d.set(x, y + 2, z, "trim_wall" if far(x, z) > 7.5 else slab("trim"))
    if y > 8:
        for x, z in cells:                                            # And a small finial in the middle of every side
            if far(x, z) > 6.95 and (x == C or z == C or abs(x - C) == abs(z - C) or abs(abs(x - C) - abs(z - C)) == 1 and abs(x - C) > 4 and (x < C) == (z < C)):
                d.set(x, y + 1, z, "trim_wall")
    for a, b in ((8, 3), (3, 8)):
        for s in (-1, 1):
            for t in (-1, 1):
                x, z = C + a * s, C + b * t
                d.set(x, y, z, "trim")
                d.set(x, y + 1, z, "trim")
                d.set(x, y + 2, z, "trim_wall")
                d.set(x, y - 1, z, "end_rod[facing=down]")


def storey(f, r, high, pier="trim", wall="wall", plan=ring8):
    """Floor, walls up to `high` layers above it, and a ceiling."""
    fill(d, plan(r), f, f, "wall")
    for x, z in edge(plan(r)):
        d.set(x, f, z, "trim")
    for x, z in edge(plan(r)):
        d.box(x, f + 1, z, x, f + high, z, pier if vertex(x, z) else wall)
    fill(d, plan(r), f + high + 1, f + high + 1, "wall")


# ---------------------------------------------------------------------------- The lamp, cut like a stone
CUT = {-1: 5.6, -2: 5.0, -3: 5.0, -4: 5.7, -5: 6.3, -6: 6.9, -7: 6.2, -8: 5.4, -9: 4.6, -10: 3.7, -11: 2.8, -12: 1.9}
stone = {(x, y, z) for y, r in CUT.items() for x, z in PLOT if far(x, z) <= r}
for x, y, z in stone:
    if y in (-1, -2) or all(at in stone for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z))):
        if y < -7:
            d.set(x, y, z, "magenta_stained_glass" if y > -10 else "purple_stained_glass")
        continue
    d.set(x, y, z, "trim" if vertex(x, z, .5) and y > -11 or y in (-6, -13) else "white_stained_glass" if y > -4 else "magenta_stained_glass" if y > -10 else "purple_stained_glass")
for x, z in edge(ring8(CUT[-6])):                                      # The girdle, with a crown of thin lights
    side = facing_out(x - C, z - C)
    d.set(x, -6, z, stairs("roof", opposite(side), top=True) if not vertex(x, z, .55) else "roof")
for x, z in edge(ring8(CUT[-6])):                                      # Claws that hold it
    if (x + z) % 2 or min(abs(x - C), abs(z - C)) > 2:
        d.set(x, -5, z, "trim_wall")
for x, z in edge(ring8(CUT[-5])):
    if vertex(x, z, .5):
        d.set(x, -4, z, "trim")
    elif min(abs(x - C), abs(z - C)) > 2:
        d.set(x, -4, z, "trim_wall")
for a, b in ((7, 0), (0, 7), (5, 5)):
    for s in (-1, 1):
        for t in (-1, 1):
            if d.get(C + a * s, -7, C + b * t) is None:
                d.set(C + a * s, -7, C + b * t, "end_rod[facing=down]")
fill(d, ring8(5.6), -1, -1, "roof")
fill(d, ring8(5.0), -2, -2, "trim")
for x, z in edge(ring8(5.0)):
    d.set(x, -2, z, stairs("trim", opposite(facing_out(x - C, z - C))))
for y in range(-12, -2):
    d.set(C, y, C, "lamp" if y > -12 else "trim")
    if y > -11:
        for a, b in SIDES.values():
            d.set(C + a, y, C + b, "lamp" if y % 3 else "waxed_copper_grate")
for y in range(-10, -3):
    for a in (-1, 1):
        for b in (-1, 1):
            d.set(C + a, y, C + b, "end_rod[facing=up]")
d.set(C, -13, C, "trim_wall")
d.set(C, -14, C, "end_rod[facing=down]")
# Somebody had to go in and clean it: a ladder from the lowest home, and a walk of copper around the flame
for x, z in ring8(5.3):
    if d.get(x, -7, z) is None:
        d.set(x, -7, z, "magenta_stained_glass")
for x, z in ring8(4.0, 1.5):
    if (x, z) not in ((C - 1, C - 1), (C + 1, C - 1), (C - 1, C + 1), (C + 1, C + 1)):
        d.set(x, -7, z, "waxed_copper_grate")

# ---------------------------------------------------------------------------- The lowest and last: black inside, very high, windows like slits above the eyes
storey(0, 6.7, 6)
fill(d, ring8(5.9), 0, 0, "polished_blackstone")
for x, z in ring8(5.9):
    if (x + z) % 4 == 0:
        d.set(x, 0, z, "purpur_block")
eave(7, 8.0)
for side, (a, b) in SIDES.items():                                    # In each face two tall slits, and a rib between
    for n in (-2, 0, 2):
        x, z = C + 6 * a + n * b, C + 6 * b + n * a
        if n:
            d.box(x, 3, z, x, 6, z, "tinted_glass")
            d.set(x, 2, z, "trim")
        else:
            for y in range(1, 7):
                d.set(x, y, z, "trim")
            d.set(x + a, 6, z + b, stairs("trim", opposite(side), top=True))
            d.set(x + a, 5, z + b, "end_rod[facing=down]")

# ---------------------------------------------------------------------------- The second: a bay on every side, with a round window
storey(8, 6.7, 5)
fill(d, ring8(5.9), 8, 8, "floor")
eave(14, 8.0)
for side, (a, b) in SIDES.items():
    for n in range(-2, 3):
        x, z = C + 7 * a + n * b, C + 7 * b + n * a
        d.box(x, 8, z, x, 13, z, "trim" if abs(n) == 2 else "accent")
        d.set(x, 7, z, stairs("trim", opposite(side), top=True))
        if abs(n) < 2:
            d.box(x, 10, z, x, 12, z, "purple_stained_glass" if n else "magenta_stained_glass")
            d.clear(x - a, 9, z - b, x - a, 13, z - b)
            d.set(x - a, 8, z - b, "floor")
            d.set(x + a, 9, z + b, slab("trim"))
    d.set(C + 7 * a, 13, C + 7 * b, stairs("trim", opposite(side), top=True))

# ---------------------------------------------------------------------------- The first and highest: round, light, wide windows
storey(16, 6.9, 4, plan=lambda r: disc(S, r))
fill(d, disc(S, 5.95), 16, 16, "polished_diorite")
for x, z in edge(disc(S, 6.9)):
    angle = math.degrees(math.atan2(x - C, z - C))
    off = angle - 90 * round(angle / 90)
    d.box(x, 17, z, x, 20, z, "wall")
    if abs(off) < 24:
        d.box(x, 18, z, x, 19, z, "light_blue_stained_glass" if abs(off) < 12 else "white_stained_glass")
        if abs(off) < 12:
            d.set(x, 20, z, "white_stained_glass")
    elif 24 <= abs(off) < 34:
        d.box(x, 17, z, x, 20, z, "trim")
for side, (a, b) in SIDES.items():
    for n in (-1, 0, 1):
        x, z = C + 7 * a + n * b, C + 7 * b + n * a
        d.set(x, 17, z, stairs("trim", opposite(side), top=True))
fill(d, disc(S, 7.6), 22, 22, "roof")
for x, z in edge(disc(S, 8.2)):
    d.set(x, 22, z, stairs("roof", opposite(facing_out(x - C, z - C)), top=True))
fill(d, disc(S, 7.0), 23, 23, "wall")
fill(d, disc(S, 8.2), TOP, TOP, "foundation")
for x, z in edge(disc(S, 8.2)):
    d.set(x, TOP, z, stairs("trim", opposite(facing_out(x - C, z - C)), top=True))


# ============================================================================ Inside
def line_core(f, high, block, south=None):
    """What the wall around the stairs looks like from this home."""
    for x in range(C - 3, C + 4):
        for z in range(C - 3, C + 4):
            if max(abs(x - C), abs(z - C)) == 3:
                d.box(x, f + 1, z, x, f + high, z, block)


d.walls(C - 3, 0, C - 3, C + 3, TOP, C + 3, "wall")
line_core(0, 6, "polished_blackstone_bricks")
line_core(8, 5, "magenta_terracotta")
line_core(16, 4, "smooth_quartz")
for f, high in ((0, 4), (8, 3), (16, 2)):
    d.clear(C, f + 1, C + 3, C, f + high, C + 3)
    for x in (C - 1, C + 1):
        d.box(x, f + 1, C + 3, x, f + high + 1, C + 3, "trim")
    d.set(C, f + high + 1, C + 3, "trim")

# ---- First home. People of our size, with water, chairs, a mirror, a low table
F = 16
at = lambda dx, up, dz, block: d.set(C + dx, F + up, C + dz, block)
SHELF = "chiseled_bookshelf[facing={},slot_0_occupied=true,slot_1_occupied={},slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied={},slot_5_occupied=false]"
d.door(C, F + 1, C + 3, "south", "wood")
for dx in (-1, 0, 1):
    for dz in (4, 5):
        at(dx, 1, dz, "light_blue_carpet")
for dx in (2, 3):                                                     # The table under the window
    at(dx, 1, 5, "wood_fence")
    at(dx, 2, 5, "white_carpet")
at(1, 1, 5, stairs("wood", "west"))
at(4, 1, 4, "white_carpet")
at(5, 1, 0, "water_cauldron[level=3]")                                 # They still washed
at(5, 1, -1, "smooth_quartz")
at(5, 1, 1, "smooth_quartz")
at(5, 2, 1, "potted_dandelion")
at(5, 1, 3, stairs("wood", "east"))
for y in (2, 3):                                                      # The mirror, in the wall around the stairs
    at(-3, y, 0, "light_blue_stained_glass")
    for dz in (-1, 1):
        at(-3, y, dz, "white_concrete")
d.set(C - 2, F + 2, C, None)
at(-5, 1, 3, "white_shulker_box[facing=up]")
at(-3, 1, 5, "light_blue_shulker_box[facing=up]")
at(-2, 1, 5, "wood")
at(-2, 2, 5, "potted_azure_bluet")
for dx, wool in ((-1, "light_blue_wool"), (0, "light_blue_wool"), (1, "white_wool")):
    at(dx, 1, -5, wool)
for y in (1, 2):
    at(-3, y, -5, SHELF.format("south", "false", "true"))
d.loot(C + 3, F + 1, C - 5, "home", "south")
at(2, 1, -5, "wood")
for dz in (-1, 0, 1):
    at(-5, 1, dz, stairs("wood", "west"))

# ---- Second home. Everything is a hand higher; the water has a lid
F = 8
for n in (1, 2, 3):                                                   # Somebody measured the children
    at(-1, n, 4, "crimson_button[face=wall,facing=south]")
at(2, 1, 5, "cauldron")
at(2, 2, 5, "crimson_trapdoor[facing=north,half=bottom,open=false]")
at(3, 1, 5, "wood_fence")
at(3, 2, 5, "wood_fence")
at(3, 3, 5, "carved_pumpkin[facing=west]")
for dz in (-1, 0, 1):                                                 # A table as high as our chest, in the bay
    at(6, 1, dz, "wood_fence")
    at(6, 2, dz, slab("wood"))
at(6, 3, -1, "purple_candle[candles=2,lit=false]")
at(6, 3, 1, "decorated_pot")
at(5, 1, -2, "wood")
at(5, 2, -2, "magenta_carpet")
at(5, 1, 2, "wood")
at(5, 2, 2, "magenta_carpet")
for dx in (-2, -1, 0, 1):                                             # The bed
    at(dx, 1, -5, "white_wool" if dx == 1 else "purple_wool")
    if dx < 1:
        at(dx, 2, -5, "magenta_carpet")
at(0, 1, -6, "wood")
at(0, 2, -6, "potted_crimson_fungus")
for dx in (-2, -1, 1, 2):                                             # Shelves too high for us
    at(dx, 4, -4, slab("wood", top=True))
    at(dx, 5, -4, SHELF.format("north", "false", "true") if dx % 2 else "decorated_pot")
at(-5, 1, -2, "magenta_shulker_box[facing=up]")
at(-5, 2, -2, "purple_shulker_box[facing=up]")
d.loot(C - 5, F + 1, C + 2, "home", "east")
at(-6, 1, 0, "end_stone")
chorus(d, C - 6, F + 2, C, 1)
at(-3, 1, 5, stairs("wood", "south"))                                 # Chairs, a big one and a small one
at(-5, 1, 3, slab("wood"))
at(5, 1, -3, "purple_shulker_box[facing=up]")
at(0, 1, 6, stairs("wood", "south"))
at(-1, 1, 6, stairs("wood", "south"))
at(1, 1, 6, stairs("wood", "south"))

# ---- Third home. High seats that look away from each other, a long narrow bed, a mirror behind cloth
F = 0
at(2, 1, 5, "trim_wall")
at(2, 2, 5, "trim_wall")
at(2, 3, 5, "carved_pumpkin[facing=west]")
for dz in (-1, 0):                                                    # The table
    at(5, 1, dz, "crimson_fence")
    at(5, 2, dz, "crimson_fence")
    at(5, 3, dz, slab("polished_blackstone", top=True))
at(5, 4, 0, "black_candle[candles=3,lit=false]")
for dx, dz, side in ((5, 2, "north"), (-3, 5, "east"), (5, -3, "north")):
    at(dx, 1, dz, "polished_blackstone")
    at(dx, 2, dz, stairs("polished_blackstone", side))
for dx in (-3, -2, -1, 0):                                            # The bed
    at(dx, 1, -5, "gray_wool" if dx == -3 else "black_wool")
    if dx > -3:
        at(dx, 2, -5, "purple_carpet")
at(3, 1, -5, "decorated_pot")
for y in (2, 3, 4):
    at(-3, y, 1, "light_blue_stained_glass")
    at(-4, y, 1, None)
at(-4, 4, 1, "black_wall_banner[facing=west]")
at(-5, 1, 2, "black_shulker_box[facing=up]")
at(-5, 2, 2, "purple_shulker_box[facing=up]")
d.loot(C - 5, F + 1, C - 2, "home", "east")
for dx in (-2, 2):                                                    # Hooks, out of our reach
    at(dx, 4, 4, "tripwire_hook[facing=south]")
d.box(C - 5, 0, C - 1, C - 5, 0, C, "purple_stained_glass")           # A pane in the floor, to see the flame
d.box(C - 5, -2, C - 1, C - 5, -1, C, "purple_stained_glass")
# The way down
for y in range(-6, 1):
    at(1, y, -4, "ladder[facing=north]")
    at(1, y, -3, "trim" if y < 0 else "wall")
d.loot(C - 2, -6, C + 2, "vault", "north")
at(3, -6, 1, "decorated_pot")
at(2, -6, 2, "purple_shulker_box[facing=up]")

# ---- Light
for f, y in ((0, 6), (8, 13), (16, 20)):
    for a, b in ((4, 4), (-4, 4), (4, -4), (-4, -4)):
        d.set(C + a, y, C + b, "lamp")

d.stairwell(TOP)
join_chorus(d)
d.save()
