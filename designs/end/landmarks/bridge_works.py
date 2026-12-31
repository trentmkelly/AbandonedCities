"""Where the bridges between the islands were thought out. The house is built like one of them: two pylons, and between them a hall and a room that hang on chains.

  Yard     a crane on rails, cut stones, links, and an arch that is half done
  0        the drawing hall, and a pit where a model was loaded until it broke
  5, 13    galleries, and the only ways across are the models themselves
  21       the master's room, with all the islands on a table
  29       the heads of the pylons
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from works_kit import *

S, C, Z = 31, 15, 8
d = Design("bridge_works", "Bridge works", type="great", size=S, world="end")
SHELF = lambda facing, full=.7: (lambda x, y, z: books(d, facing, full))
GLASS, PINK = "purple_stained_glass", "magenta_stained_glass"
G1, G2, TOP, HEAD = 5, 13, 21, 29
PYLONS = (4, 26)
ROOT, BARE = "crimson_planks", "stripped_crimson_hyphae"

# ---------------------------------------------------------------------------- The ground
for x in range(S):
    for z in range(S):
        d.set(x, 0, z, "grass" if z < 17 else "cobbles" if (x * 7 + z * 3) % 11 else "grass")
d.box(13, 0, 17, 17, 0, 30, "paving")
for x in (13, 17):
    d.box(x, 0, 17, x, 0, 30, "paving_2")
d.box(0, 0, 1, 30, 0, 15, "paving")
d.box(8, 0, 2, 22, 0, 14, "floor")
d.box(11, 0, 9, 19, 0, 14, lambda x, y, z: "paving_2" if x in (14, 16) else "paving" if x == 15 else None)

# ---------------------------------------------------------------------------- The hall
d.box(8, 1, 1, 22, 16, 1, "wall")
d.box(8, 1, 15, 22, 16, 15, "wall")
for x in (7, 23):
    for z1, z2 in ((1, 4), (12, 15)):
        d.box(x, 1, z1, x, 17, z2, "wall")
        d.box(x, 1, z1, x, 1, z2, "foundation")
    for z in (0, 16):
        # Buttresses, wider below
        d.box(x, 1, z, x, 15, z, "trim")
    for out in (1, 2):
        for z in (1, 15):
            dx = -1 if x == 7 else 1
            d.box(x + dx * out, 1, z, x + dx * out, 13 - out * 4, z, "trim")
            d.set(x + dx * out, 14 - out * 4, z, stairs("roof", "east" if x == 7 else "west"))
    for z in (3, 13):
        d.box(x, 6, z, x, 10, z, GLASS)
        d.box(x, 14, z, x, 16, z, GLASS)
d.box(8, 1, 1, 22, 1, 1, "foundation")
d.box(8, 1, 15, 22, 1, 15, "foundation")


def big_arch(z, out, spring, wide, glass):
    """A window that is the arch of a bridge, with its ring of cut stones standing out from the wall."""
    for x in range(C - wide - 2, C + wide + 3):
        for y in range(1, spring + wide + 3):
            r = math.hypot(x - C, max(0, y - spring))
            if r <= wide + .3:
                bar = (x - C) % 3 == 0 and x != C
                d.set(x, y, z, "trim" if bar or y in (6, 11) else glass(x, y))
            elif r <= wide + 1.4:
                turn = math.degrees(math.atan2(max(0, y - spring), x - C))
                d.set(x, y, z + out, "trim" if y <= spring and y % 2 or y > spring and int(turn / 13) % 2 else "accent")
                d.set(x, y, z, "wall")


big_arch(15, 1, 9, 5, lambda x, y: PINK if y > 11 else GLASS)
big_arch(1, -1, 9, 5, lambda x, y: GLASS if y > 5 else "accent")
d.box(14, 14, 16, 16, 16, 16, "trim")
d.box(14, 14, 0, 16, 16, 0, "trim")
d.set(C, 15, 16, "lamp")
# The door
d.box(12, 1, 15, 18, 5, 15, "wall")
for x in (13, 17):
    d.box(x, 1, 16, x, 5, 16, "trim")
d.box(13, 1, 15, 17, 5, 15, "trim")
d.clear(14, 1, 15, 16, 4, 15)
d.set(14, 4, 15, stairs("trim", "west", top=True))
d.set(16, 4, 15, stairs("trim", "east", top=True))
d.box(13, 6, 16, 17, 6, 16, "roof")
d.box(12, 6, 17, 18, 6, 17, stairs("roof", "north"))
for x in (12, 18):
    d.set(x, 7, 17, slab("roof"))
    d.set(x, 6, 16, "roof")
d.box(14, 6, 15, 16, 6, 15, "lamp")
# Its roof leans against the room above, and the edges turn up a little
for i, (a, b) in enumerate(((0, 16), (1, 15), (2, 14))):
    d.box(7, 16 + i, a, 23, 16 + i, a, stairs("roof", "south"))
    d.box(7, 16 + i, b, 23, 16 + i, b, stairs("roof", "north"))
    if i:
        d.box(8, 15 + i, a, 22, 15 + i, a, "wood" if i > 1 else "trim")
        d.box(8, 15 + i, b, 22, 15 + i, b, "wood" if i > 1 else "trim")
for x in (6, 24):
    for z, back in ((0, "south"), (16, "north")):
        d.set(x, 16, z, "roof")
        d.set(x, 17, z, stairs("roof", "west" if x == 6 else "east"))
        d.set(7 if x == 6 else 23, 17, z, slab("roof"))
        d.set(x, 18, z, "end_rod[facing=up]")
        d.set(x, 15, z, stairs("trim", "east" if x == 6 else "west", top=True))

# ---------------------------------------------------------------------------- The pylons
for cx in PYLONS:
    inner = "east" if cx < C else "west"
    for f in frames(d, cx, Z):
        f.box(-3, 1, 3, 3, HEAD, 3, "wall")
        f.box(-3, 1, 3, 3, 2, 3, "foundation")
        for a in (-3, 3):
            f.box(a, 1, 3, a, HEAD, 3, "trim")
        if f.side == inner:
            continue
        # A tall hollow with windows in it
        f.box(-1, 3, 3, 1, HEAD - 3, 3, "accent")
        for y in (4, 9, 14, 19, 24):
            f.box(0, y, 3, 0, y + 2, 3, GLASS)
            if f.side in ("north", "south") or True:
                f.set(0, y - 1, 4, stairs("trim", f.back, top=True))
        for a in (-2, 2):
            f.box(a, 1, 4, a, 11, 4, "trim")
            f.set(a, 12, 4, stairs("trim", f.back))
        f.box(-1, 1, 4, 1, 1, 4, "foundation")
    # The head is wider, and open to all sides
    for f in frames(d, cx, Z):
        for a in range(-4, 5):
            f.set(a, HEAD - 1, 4, stairs("trim", f.back, top=True))
        f.box(-3, HEAD, 3, 3, HEAD, 3, "trim")
        f.clear(-2, HEAD + 1, 3, 2, HEAD + 4, 3)
    eave(d, cx, Z, 4, HEAD, tip=None, lift=1)
    d.box(cx - 2, HEAD, Z - 2, cx + 2, HEAD, Z + 2, "paving")
    for f in frames(d, cx, Z):
        for a in (-3, 3):
            f.box(a, HEAD + 1, 3, a, HEAD + 5, 3, "accent")
        for a in (-2, -1, 0, 1, 2):
            f.set(a, HEAD + 1, 3, "trim_wall")
        f.box(-3, HEAD + 5, 3, 3, HEAD + 5, 3, "trim")
        for a, side in ((-2, f.left), (2, f.right)):
            f.set(a, HEAD + 4, 3, stairs("trim", side, top=True))
        f.set(0, HEAD + 4, 2, "trim")
    eave(d, cx, Z, 4, HEAD + 6)
    d.box(cx - 3, HEAD + 6, Z - 3, cx + 3, HEAD + 6, Z + 3, "wood")
    for half, y in ((3, HEAD + 7), (2, HEAD + 8), (1, HEAD + 9)):
        for f in frames(d, cx, Z):
            f.box(-half, y, half, half, y, half, "roof" if y % 2 else "roof")
            f.box(-half, y, half, half, y, half, stairs("roof", f.back))
    d.set(cx, HEAD + 8, Z, "roof")
    d.box(cx, HEAD + 9, Z, cx, HEAD + 11, Z, "trim_wall")
    d.set(cx, HEAD + 12, Z, "end_rod[facing=up]")
    d.set(cx, HEAD + 5, Z, "lamp")

# ---------------------------------------------------------------------------- The master's room, between the pylons
d.box(8, TOP, 3, 22, TOP, 13, "floor")
d.box(8, TOP - 1, 3, 22, TOP - 1, 13, lambda x, y, z: "wood_beam[axis=z]" if x % 3 == 0 else None)
for z, out, back in ((3, -1, "south"), (13, 1, "north")):
    d.box(8, 18, z, 22, TOP, z, "trim")
    d.box(8, TOP + 1, z, 22, TOP + 6, z, "wall")
    d.box(8, TOP + 6, z, 22, TOP + 6, z, "trim")
    for x in (8, 11, 19, 22):
        d.box(x, TOP + 1, z, x, TOP + 6, z, "accent")
        d.box(x, TOP + 1, z + out, x, TOP + 5, z + out, "trim_wall")
        d.set(x, TOP + 6, z + out, stairs("trim", back, top=True))
        d.set(x, TOP, z + out, stairs("trim", back, top=True))
    # An eye that looks along the street, and lancets beside it
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            r = math.hypot(dx, dy)
            if r <= 2.4:
                d.set(C + dx, TOP + 3 + dy, z, PINK if .5 < r < 1.5 else GLASS)
            elif r <= 3.2:
                d.set(C + dx, TOP + 3 + dy, z, "trim")
    d.box(C - 1, TOP, z + out, C + 1, TOP, z + out, stairs("trim", back, top=True))
    for x in (9, 10, 20, 21):
        d.box(x, TOP + 2, z, x, TOP + 4, z, GLASS)
for i in range(6):
    a, b = 2 + i, 14 - i
    y = TOP + 7 + i // 2
    for z, back in ((a, "south"), (b, "north")):
        d.box(8, y, z, 22, y, z, slab("roof", top=i % 2 == 1) if i else stairs("roof", back))
        if i:
            d.box(8, y, z, 22, y, z, "roof") if i % 2 else None
d.box(8, TOP + 10, 8, 22, TOP + 10, 8, "roof")
d.box(8, TOP + 7, 3, 22, TOP + 7, 13, lambda x, y, z: "wood" if d.get(x, y, z) is None else None)
for x in (11, 19):
    for z in (6, 10):
        d.set(x, TOP + 7, z, "lamp")

for x in (7, 23):
    for z1, z2 in ((3, 4), (12, 13)):
        d.box(x, 18, z1, x, TOP + 6, z2, "wall")
        d.box(x, TOP, z1, x, TOP, z2, "trim")
        d.box(x, TOP + 6, z1, x, TOP + 6, z2, "trim")

# ---------------------------------------------------------------------------- Great chains: from the heads down to the yard, and across, holding the roof
for cx in PYLONS:
    great_chain(d, lambda t: (cx, 32 - 30 * t + 3.2 * t * (t - 1), 13.2 + 14.3 * t))
    d.box(cx - 1, 1, 26, cx + 1, 2, 30, "foundation")
    d.box(cx - 2, 1, 27, cx + 2, 1, 29, "foundation")
    d.box(cx - 1, 3, 29, cx + 1, 4, 30, "foundation")
    d.box(cx - 1, 5, 30, cx + 1, 5, 30, slab("roof"))
    d.box(cx - 1, 5, 29, cx + 1, 5, 29, slab("roof"))
for z in (4, 12):
    great_chain(d, lambda t: (8.5 + 13 * t, 31.2 + 16 * (t - .5) ** 2 - .4, z), side=(0, 0, 1), pitch=3.7, half=1.2)


# ---------------------------------------------------------------------------- Stairs inside the pylons
WIND = [(0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2)]


def winding(cx, low, high, offset, core="trim"):
    """Around a core three wide. Eight layers are one turn."""
    d.box(cx - 1, low, Z - 1, cx + 1, high - 1, Z + 1, core)
    for y in range(low + 2, high, 4):
        for f in frames(d, cx, Z):
            f.set(0, y, 1, "lamp")
    for j in range((high - low) * 2 + 1):
        dx, dz = WIND[(j + offset) % 16]
        y = low + (j + 1) // 2
        d.clear(cx + dx, y, Z + dz, cx + dx, min(y + 3, max(high, y)), Z + dz)
        d.set(cx + dx, y, Z + dz, "trim" if j % 2 == 0 else slab("trim"))


for cx in PYLONS:
    d.box(cx - 2, 0, Z - 2, cx + 2, 0, Z + 2, "paving")
winding(4, 0, HEAD, 2)
winding(26, TOP, HEAD, 4)
for y in (G1, G2, TOP):
    d.box(24, y, 6, 28, y, 10, "floor") if y < TOP else d.box(24, y, 6, 28, y, 10, lambda x, y, z: "floor" if d.get(x, y, z) is None else None)
# Doors on every floor, three high
for y in (0, G1, G2, TOP):
    for x in (7, 23):
        d.box(x, y + 1, 7, x, y + 4, 9, "trim")
        d.box(x, y, 7, x, y, 9, "trim")
        d.clear(x, y + 1, 8, x, y + 3, 8)

# ---------------------------------------------------------------------------- Galleries
for y, edge in ((G1, 10), (G2, 9)):
    for side in (0, 1):
        at = lambda x: x if side == 0 else 30 - x
        for z in range(2, 15):
            for x in range(8, edge + 1):
                d.set(at(x), y, z, "floor" if x < edge else "trim")
            d.set(at(edge), y + 1, z, "trim_wall")
        for z in (2, 5, 11, 14):
            d.set(at(edge), y - 1, z, stairs("trim", "west" if side == 0 else "east", top=True))
            if edge == 10:
                d.set(at(9), y - 1, z, "trim")
                d.set(at(8), y - 1, z, "trim")
                d.set(at(8), y - 2, z, stairs("trim", "west" if side == 0 else "east", top=True))
        for z in (4, 12):
            d.set(at(8), y, z, "lamp")


def gate(y, z1, z2, edge):
    """Opens the rail of a gallery towards a model."""
    for x in (edge, 30 - edge):
        d.clear(x, y + 1, z1, x, y + 1, z2)


# ---------------------------------------------------------------------------- The models
# One of cut stone
for x in range(11, 20):
    for z in (2, 3):
        for y in range(1, 7):
            under = math.hypot((x - C) / 3.6, y / 4.2) < 1
            deck = 5 if abs(x - C) > 2 else 6
            if not under and y <= deck:
                ring = math.hypot((x - C) / 4.8, y / 5.6) < 1
                d.set(x, y, z, ("accent" if (x + y) % 2 else "trim") if ring else "wall")
for z in (2, 3):
    d.set(12, 6, z, slab("trim"))
    d.set(18, 6, z, slab("trim"))
gate(G1, 2, 3, 10)
# One with a roof
for x in range(10, 21):
    d.box(x, G2, 2, x, G2, 4, "wood_beam[axis=x]" if x % 2 else "floor")
    d.set(x, G2 + 4, 4, "wood")
    d.set(x, G2 + 5, 4, stairs("roof", "north"))
    d.set(x, G2 + 5, 3, "roof")
    d.set(x, G2 + 6, 3, None)
    if x % 3 == 0 or x in (10, 20):
        d.box(x, G2 + 1, 4, x, G2 + 3, 4, "wood_fence")
        d.set(x, G2 - 1, 4, stairs("wood", "north", top=True))
    else:
        d.set(x, G2 + 1, 4, "wood_trapdoor[facing=south,half=bottom,open=true]")
        d.set(x, G2 + 3, 4, "wood_trapdoor[facing=south,half=top,open=true]")
d.set(C, G2 + 4, 3, "lamp")
gate(G2, 2, 3, 9)
# One that was grown
for i in range(0, 161):
    t = i / 160
    x = 9.6 + 10.8 * t
    for k in range(2):
        a = t * 8.4 + k * math.pi + .4
        d.set(round(x), round(G1 + 1.2 * math.sin(math.pi * t) + math.sin(a) * 1.05), round(8 + math.cos(a) * 1.05), BARE + "[axis=x]" if k == 0 else "crimson_fence")
for x, z in ((10, 7), (20, 7), (10, 9), (20, 9)):
    d.set(x, 5, z, ROOT)
for x, y, z in ((10, 4, 8), (20, 4, 8), (10, 3, 8), (20, 3, 8), (13, 4, 9), (17, 4, 7)):
    d.set(x, y, z, "crimson_fence")
# One whose piers end in points, in the air
for x in range(10, 21):
    d.box(x, G2, 6, x, G2, 7, "trim")
    pier = (x - 10) % 5
    for z in (6, 7):
        if pier == 0 and x not in (10, 20):
            d.box(x, G2 - 3, z, x, G2 - 1, z, "accent")
        elif x not in (10, 20):
            near = "west" if pier == 1 else "east" if pier == 4 else None
            d.set(x, G2 - 1, z, stairs("trim", near, top=True) if near else slab("trim", top=True))
    if x == 15:
        d.set(x, G2 - 4, 6, "trim_wall")
        d.set(x, G2 - 4, 7, "trim_wall")
        d.set(x, G2 - 5, 7, "end_rod[facing=down]")
        d.set(x, G2 - 5, 6, "end_rod[facing=down]")
    d.set(x, G2 + 1, 6, "trim_wall" if x % 5 == 0 else slab("trim")) if x not in (10, 20) else None
gate(G2, 6, 7, 9)
# One that hangs between two pylons
DECK = 9
for x in range(10, 21):
    d.box(x, DECK, 11, x, DECK, 12, slab("wood", top=True))
for x in (12, 18):
    for z in (10, 13):
        d.box(x, DECK - 2, z, x, DECK + 5, z, "deepslate_tile_wall")
        d.set(x, DECK, z, "deepslate_tiles")
        d.set(x, DECK + 6, z, "deepslate_tiles")
    d.box(x, DECK + 6, 11, x, DECK + 6, 12, slab("deepslate_tile", top=True))
    d.set(x, DECK + 7, 10, "end_rod[facing=up]")
    d.set(x, DECK + 7, 13, "end_rod[facing=up]")
for z in (10, 13):
    for away, half in ((0, 2.), (1, 2.5), (2, 4.)):
        for x in {C - away, C + away}:
            y = DECK + math.floor(half)
            d.set(x, y, z, slab("purpur", top=half % 1 > 0))
            if y > DECK + 1:
                d.box(x, DECK + 1, z, x, y - 1, z, "iron_chain[axis=y]")
            d.set(x, DECK, z, slab("wood", top=True))
    for x, y in ((11, DECK + 4), (19, DECK + 4), (10, DECK + 2), (20, DECK + 2), (10, DECK + 3), (20, DECK + 3)):
        d.set(x, y, z, "purpur_block" if x in (10, 20) else slab("purpur", top=True))
    for x in (11, 19):
        d.box(x, DECK + 1, z, x, DECK + 3, z, "iron_chain[axis=y]")
        d.set(x, DECK, z, slab("wood", top=True))
    for x in (10, 20):
        d.box(x, DECK, z, x, DECK + 1, z, "trim")
# One of pieces that do not touch
for x, y in ((11, G1), (13, G1 + 1), (15, G1 + 1), (17, G1 + 1), (19, G1)):
    d.set(x, y, 13, "end_stone_bricks")
    d.set(x, y, 14, "end_stone_bricks")
    d.set(x, y - 1, 13, "end_stone_brick_wall" if x == 15 else slab("end_stone_brick", top=True))
gate(G1, 13, 14, 10)
# And one of light. Its two horns are all there is to see
for side in (1, -1):
    at = lambda x: C + side * x
    ways = ("west", "east") if side > 0 else ("east", "west")
    for x, y in ((5, 13), (5, 14), (4, 14), (4, 15), (3, 15), (3, 16)):
        d.set(at(x), y, 14, "purpur_block")
    d.set(at(4), 13, 14, stairs("purpur", ways[1], top=True))
    d.set(at(3), 14, 14, stairs("purpur", ways[1], top=True))
    d.set(at(5), 15, 14, stairs("purpur", ways[0]))
    d.set(at(4), 16, 14, stairs("purpur", ways[0]))
    d.set(at(2), 16, 14, f"end_rod[facing={ways[0]}]")

# ---------------------------------------------------------------------------- The pit
d.dig(12, -3, 4, 18, 0, 7)
d.box(11, -4, 3, 19, -4, 8, "foundation")
d.walls(11, -4, 3, 19, 0, 8, "foundation")
d.box(12, -4, 4, 18, -4, 7, "deepslate_tiles")
for x in range(11, 20):
    d.set(x, 1, 8, "trim_wall") if x not in (12,) else None
for z in range(4, 8):
    for x in (11, 19):
        d.set(x, 1, z, "trim_wall")
for i in range(4):
    d.set(12 + i, 0 - i, 7, stairs("trim", "west"))
    if i < 3:
        d.box(12 + i, -3, 7, 12 + i, -1 - i, 7, "trim")
d.set(11, 0, 7, "trim")
d.clear(11, 1, 7, 11, 1, 7)
# The model that was loaded until it gave way
for z in (4, 5):
    for x, y in ((12, 0), (13, 0), (14, -1), (18, 0)):
        d.set(x, y, z, "wood_beam[axis=x]")
    d.set(12, -1, z, stairs("wood", "west", top=True))
    d.set(18, -1, z, stairs("wood", "east", top=True))
    d.set(17, 0, z, slab("wood", top=True))
d.set(15, -2, 4, "wood_beam[axis=y]")
d.set(15, -3, 5, "wood_beam[axis=z]")
d.set(17, -3, 4, "wood_beam[axis=x]")
d.box(16, -3, 5, 17, -2, 6, "obsidian")
d.set(16, -3, 4, "obsidian")
d.set(14, 0, 4, "obsidian")
d.set(16, -1, 5, "iron_chain[axis=y]")
for y in range(-3, 2):
    d.set(18, y, 7, "white_concrete" if y % 2 else "black_concrete")
d.set(18, -3, 6, "lamp")

# ---------------------------------------------------------------------------- The hall, furnished
def drawing_table(x, z, seat=True):
    """The boards are tilted, and higher than ours."""
    for a in (0, 1, 2):
        d.set(x + a, 1, z, "wood" if a == 1 else "wood_fence")
        d.set(x + a, 2, z, "quartz_stairs[facing=north,half=bottom]" if a < 2 else stairs("wood", "north"))
    if seat:
        d.set(x + 1, 1, z + 1, slab("wood", top=True))


drawing_table(11, 10)
drawing_table(17, 10)
drawing_table(11, 13, False)
drawing_table(17, 13, False)
# Rolled plans under the galleries, trunks and samples of every stone
for x, facing in ((8, "east"), (22, "west")):
    for z in (3, 4):
        d.box(x, 1, z, x, 2, z, SHELF(facing, .4))
    for z in (12, 13):
        d.set(x, 1, z, "barrel[facing=%s]" % facing)
d.set(8, 2, 13, "purple_shulker_box[facing=up]")
for i, stone in enumerate(("end_stone", "purpur_block", "obsidian")):
    d.set(22, 2 if i < 2 else 1, 12 + i, stone)
d.set(8, 1, 14, "barrel[facing=up]")
d.loot(14, -3, 6, "workshop", "south")
d.life(20, 1, 3, "shulker")
for x in (12, 18):
    d.set(x, 18, 8, "lamp")
    d.set(x, 19, 8, "iron_chain[axis=y]")
    d.set(x, 20, 8, "wood_beam[axis=z]")

# ---- The eastern pylon: samples, the model maker, the plans
d.box(28, 1, 6, 28, 3, 10, lambda x, y, z: ["end_stone_bricks", "purpur_pillar[axis=y]", "obsidian", "deepslate_tiles", "crying_obsidian"][z - 6] if y != 2 else slab("wood", top=True))
d.set(24, 1, 6, "stonecutter[facing=south]")
d.set(24, 1, 10, "barrel[facing=up]")
d.set(26, 4, Z, "lamp")
for y in (G1, G2):
    d.set(26, y + 7, Z, "lamp")
# The model maker: a bench with a bridge as long as a hand
for z in range(6, 11):
    d.set(28, G1 + 1, z, slab("wood", top=True))
for z, block in ((6, slab("end_stone_brick")), (7, "end_rod[facing=south]"), (8, "end_rod[facing=south]"), (9, slab("end_stone_brick")), (10, "black_shulker_box[facing=up]")):
    d.set(28, G1 + 2, z, block)
d.set(27, G1 + 1, 7, stairs("wood", "west"))
d.box(25, G1 + 4, 10, 27, G1 + 6, 10, SHELF("north", .4))
d.box(25, G1 + 3, 10, 27, G1 + 3, 10, stairs("wood", "south", top=True))
d.set(24, G1 + 1, 6, "barrel[facing=up]")
d.set(24, G1 + 1, 10, "smithing_table")
# The plans: books to the ceiling
for y in range(G2 + 1, G2 + 7):
    for z in range(6, 11):
        d.set(28, y, z, books(d, "west", .8))
    for x in (25, 26, 27):
        d.set(x, y, 6, books(d, "south", .7))
        d.set(x, y, 10, books(d, "north", .5))
d.set(26, G2 + 1, 8, "wood_fence")
d.set(26, G2 + 2, 8, slab("trim"))
d.loot(24, G2 + 1, 10, "records", "north")

# ---------------------------------------------------------------------------- The master's room
MAP = ["...e.....ee",
       ".eee-x--eee",
       "eePee....ee",
       ".eee......|",
       "..|...eee.|",
       "..|..eePe-e",
       ".eee--ee..e"]
for row, line in enumerate(MAP):
    for col, ink in enumerate(line):
        x, z = 10 + col, 5 + row
        d.set(x, TOP + 1, z, "black_concrete")
        if ink == "e":
            d.set(x, TOP + 2, z, slab("end_stone_brick"))
        elif ink == "P":
            d.set(x, TOP + 2, z, slab("purpur"))
        elif ink == "-":
            d.set(x, TOP + 2, z, "end_rod[facing=east]")
        elif ink == "|":
            d.set(x, TOP + 2, z, "end_rod[facing=south]")
for x in range(9, 22):
    for z in (4, 12):
        d.set(x, TOP + 1, z, slab("wood"))
for x in (9, 21):
    d.box(x, TOP + 1, 5, x, TOP + 1, 11, slab("wood"))
for z in (4, 12):
    d.set(8, TOP + 1, z, "wood")
    d.set(22, TOP + 1, z, "wood")
d.set(8, TOP + 2, 12, "magenta_shulker_box[facing=up]")
d.set(22, TOP + 2, 4, "purple_shulker_box[facing=up]")
d.box(8, TOP + 4, 4, 8, TOP + 6, 6, SHELF("east", .6))
d.box(8, TOP + 4, 10, 8, TOP + 6, 12, SHELF("east", .6))
d.box(22, TOP + 4, 4, 22, TOP + 6, 6, SHELF("west", .6))
d.box(22, TOP + 4, 10, 22, TOP + 6, 12, SHELF("west", .6))
d.loot(8, TOP + 2, 4, "records", "east")
# In the core of the eastern stair, behind the turn
d.clear(26, TOP + 1, Z, 27, TOP + 2, Z)
d.set(26, TOP, Z, "trim")
d.set(27, TOP, Z, "trim")
d.loot(26, TOP + 1, Z, "vault", "east")
d.life(24, G2 + 1, 7, "shulker")

# ---------------------------------------------------------------------------- The yard
# The crane, on its rails
for x in (19, 29):
    for z in range(17, 31):
        if z < 30:
            d.set(x, 0, z, "deepslate_tiles")
            d.set(x, 1, z, "rail[shape=north_south]")
    for z in (18, 22):
        d.set(x, 1, z, "obsidian")
        d.box(x, 2, z, x, 5, z, "wood_beam[axis=y]")
    d.box(x, 2, 19, x, 2, 21, "wood_beam[axis=z]")
    for z in (19, 21):
        d.box(x, 5, z, x, 10, z, "wood_beam[axis=y]")
    d.box(x, 8, 20, x, 8, 20, "wood")
    d.box(x, 11, 18, x, 11, 22, "wood_beam[axis=z]")
    d.box(x, 12, 19, x, 12, 21, "roof")
for z in (19, 21):
    d.box(18, 12, z, 30, 12, z, "wood_beam[axis=x]")
    d.box(18, 11, z, 30, 11, z, lambda x, y, z: stairs("trim", "west" if x in (20, 30) else "east", top=True) if x in (18, 20, 28, 30) else None)
d.box(18, 12, 20, 30, 12, 20, lambda x, y, z: None if x in (23, 24, 25) else slab("wood", top=True))
# The trolley with its drum, and a stone on the hook
for x in (23, 25):
    d.box(x, 13, 19, x, 13, 21, "roof")
    d.set(x, 14, 20, "roof")
d.box(24, 14, 19, 24, 14, 21, "wood_beam[axis=z]")
d.box(24, 6, 20, 24, 13, 20, "iron_chain[axis=y]")
d.box(23, 5, 20, 25, 5, 20, "wall")
d.set(24, 5, 20, "accent")
d.set(23, 4, 20, stairs("trim", "east", top=True))
d.set(25, 4, 20, stairs("trim", "west", top=True))
d.set(24, 4, 20, "wall")
for y in range(1, 13):
    d.set(19, y, 20, "ladder[facing=west]") if y in () else None
d.box(20, 2, 19, 20, 11, 19, "ladder[facing=east]")
d.set(20, 1, 19, "ladder[facing=east]")
for y in (2, 3, 4):
    d.set(19, y, 19, "wood_beam[axis=y]")
d.set(19, 1, 19, "obsidian")
d.clear(20, 12, 19, 20, 12, 19)
d.set(20, 12, 19, "ladder[facing=east]")


def voussoir(x, y, z, block="trim", other="accent"):
    """A wedge, cut for an arch: narrow below."""
    d.set(x, y, z, stairs(block, "east", top=True))
    d.set(x + 1, y, z, stairs(block, "west", top=True))
    d.set(x, y + 1, z, other)
    d.set(x + 1, y + 1, z, other)


for x, z, high in ((21, 17, 1), (21, 22, 1), (26, 17, 1), (26, 22, 2)):
    for k in range(high):
        voussoir(x, 1 + 2 * k, z)
        if k == 0:
            voussoir(x, 1, z + 1, "trim", "wall") if z != 17 else None
# Links that wait for their chain: one lies flat, one stands
for x in range(20, 26):
    for z in range(27, 31):
        r = math.hypot(max(0, abs(x - 21.9) - .9), z - 28.5)
        if .9 < r <= 1.9 and x <= 24:
            d.set(x, 1, z, "roof")
link(d, (22, 3.5, 25), (0, 1, 0), (1, 0, 0), 1.2, "roof")
# An arch, half done, on the timber that carries it
for z in (20, 21, 22):
    for x in range(0, 13):
        for y in range(1, 10):
            r = math.hypot(x - 6, (y - 1) / 1.12)
            turn = math.degrees(math.atan2((y - 1) / 1.12, 6 - x))
            if 4.8 < r <= 6.3 and (turn < 98 or turn > 158):
                d.set(x, y, z, "trim" if int(turn / 14) % 3 else "trim_wall" if 98 < turn < 100 else "trim")
            elif 3.8 < r <= 4.8 and y > 1:
                d.set(x, y, z, "wood_beam[axis=z]" if z != 21 or (x + y) % 2 else "wood")
    if z != 21:
        for x in (3, 6, 9):
            d.box(x, 1, z, x, 5, z, lambda x, y, z: "wood_fence" if d.get(x, y, z) is None else None)
        d.box(2, 3, z, 10, 3, z, lambda x, y, z: "wood_beam[axis=x]" if d.get(x, y, z) in (None, "wood_fence") else None)
d.box(3, 3, 21, 9, 3, 21, "wood_beam[axis=x]")
d.box(6, 1, 23, 6, 4, 23, "ladder[facing=south]")
d.box(6, 4, 22, 6, 4, 22, "wood_fence")
# The next stone, half way up on a sledge
for i in range(3):
    d.set(12 - i, 1 + i, 19, stairs("wood", "west"))
    d.box(12 - i, 1, 19, 12 - i, i, 19, "wood_fence") if i else None
# Timber, and the bench of the mason
for y, zs in ((1, (17, 18)), (2, (17,))):
    for z in zs:
        d.box(9, y, z, 12, y, z, "wood_beam[axis=x]")
d.set(1, 1, 25, "stonecutter[facing=east]")
d.set(1, 1, 24, "wood")
d.set(9, 1, 27, "end_stone_bricks")
d.set(10, 1, 27, stairs("end_stone_brick", "west"))
d.set(9, 1, 28, stairs("end_stone_brick", "north"))
d.loot(11, 1, 28, "cargo", "north")
# To the street
for x in list(range(7, 13)) + list(range(18, 20)):
    d.set(x, 1, 30, "trim_wall")
for x in (13, 17):
    d.box(x, 1, 30, x, 3, 30, "trim")
    d.set(x, 4, 30, "lamp")
    d.set(x, 5, 30, slab("roof"))

d.save()
