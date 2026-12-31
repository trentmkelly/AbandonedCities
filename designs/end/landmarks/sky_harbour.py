"""The harbour from which they flew between the far islands.

  Shore    two pavilions, an office with a lookout on a thin stem and a waiting room that looks into the void, and a bridge between
  Piers    two horns of stone that close around the ship, each carried by one great tusk that grows out of the cliff
  Ship     24 long: a keel of obsidian, folded wings, and a head that does not look where it is going
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dock_kit import *
from kit import Design, SIDES, log, opposite, slab, stairs

S, C = 33, 16
SHORE = 28
d = Design("sky_harbour", "Sky harbour", type="dock", size=S, world="end")
CELLS = [(x, z) for x in range(S) for z in range(S)]
M = C + .5          # the middle, in fractions of a block


def west_line(z):
    """The middle of the western pier; the eastern one is its mirror image."""
    return 3 + 5.7 * ((z - 10) / 13) ** 2 if z > 10 else 3 + 2.6 * ((10 - z) / 9) ** 2


def pier(x, z):
    """How far this column lies from the middle line of its pier, or None beyond the end."""
    x = min(x, S - 1 - x)
    if z < 4:
        return math.hypot(x - west_line(4), (z - 4)) - 1.1
    return abs(x - west_line(z)) - (1.1 if z < 5 else .8 if z < 6 else .4 if z < 7 else 0)


# ---------------------------------------------------------------------------- Decks
STAGE = 23
deck = {}
for x, z in CELLS:
    p = pier(x, z)
    if z >= STAGE:
        deck[x, z] = "stage"
    elif p <= 2.5:
        deck[x, z] = "pier"
for (x, z), kind in deck.items():
    p = pier(x, z)
    rim = any((x + a, z + b) not in deck and 0 <= x + a < S and z + b < S for a, b in SIDES.values())
    d.set(x, 0, z, "trim" if rim else "paving_2" if kind == "pier" and (abs(p) < .6) or kind == "stage" and (abs(x - C) in (0, 3) or z in (25, 31)) else "paving")
    if rim:
        d.set(x, -1, z, "wall")
    elif z < SHORE:
        d.set(x, -1, z, "accent")

# ---------------------------------------------------------------------------- What carries them
# The cliff is dressed with stone, and ribs stand out from it below the stage
for x in range(S):
    low = -20 + round(3.2 * abs(math.sin((x - 16) * math.pi / 8)) + abs(x - 16) * .12)
    d.box(x, low, SHORE, x, -1, SHORE, lambda x, y, z: "trim" if y % 6 == 0 else "foundation" if y < -9 else "wall")
for x in (0, 5, 11, 16, 21, 27, 32):
    for z in range(STAGE, SHORE):
        t = (SHORE - z) / (SHORE - STAGE + .6)
        low = round(-1 - 11 * math.sqrt(max(0, 1 - t ** 2)) ** 1.0 * (1.25 if x in (5, 27, 16) else .8))
        d.box(x, low, z, x, -2, z, "trim")
        if z > STAGE:
            for y in range(low + 2, -2):
                if z < SHORE - 1 and y > low + 1:
                    d.set(x, y, z, "accent")
# Arches from rib to rib
for a, b in zip((0, 5, 11, 16, 21, 27), (5, 11, 16, 21, 27, 32)):
    for x in range(a + 1, b):
        n = min(x - a, b - x)
        for z in range(STAGE, SHORE):
            if n == 1:
                d.set(x, -2, z, "wall")
                d.set(x, -3, z, stairs("trim", "west" if x - a == 1 else "east", top=True))
            elif n == 2:
                d.set(x, -2, z, stairs("trim", "west" if x - a == 2 else "east", top=True))
# One tusk under each pier, and thin fingers from it to the edges of the deck
line = [(west_line(27) - 1.2, -18.5, 28.5), (west_line(23) - .8, -13.5, 24), (west_line(18) + .3, -8.5, 18.5), (west_line(12) + .5, -5.0, 12.5), (west_line(6) + .5, -3.2, 6.5), (west_line(3) + .8, -2.6, 2.6)]
parts = []
for side in (0, 1):
    at = [(S - x if side else x, y, z) for x, y, z in line]
    parts.append((tusk(at, [2.3, 2.1, 1.8, 1.5, 1.2, .9]), "trim"))
    for z in (21, 17, 13, 9):
        x = np.interp(z, [p[2] for p in line][::-1], [p[0] for p in line][::-1])
        y = np.interp(z, [p[2] for p in line][::-1], [p[1] for p in line][::-1])
        for out in (-2.0, 2.0):
            a, b = x, west_line(z - 2) + .5 + out
            if side:
                a, b = S - a, S - b
            parts.append((sculpt.curve([(a, y, z + .5), ((a * .35 + b * .65), y + (-1 - y) * .55, z - .6), (b, -.6, z - 1.5)], [.8, .6, .6]), "trim"))
carve(d, parts, -20, -2, keep=True)
# Below each pier head hangs a drop of stone with a light in it
for cx in (5, 27):
    for y, r in ((-2, 3.0), (-3, 2.6), (-4, 2.2), (-5, 1.5)):
        d.cylinder(cx, y, 4, r, y, "wall" if y % 2 else "accent")
    d.cylinder(cx, -8, 4, 1, -6, lambda x, y, z: "lamp" if y == -7 else "trim")
    d.box(cx, -10, 4, cx, -9, 4, "trim_wall")
    d.set(cx, -7, 4, "accent")
    d.set(cx, -11, 4, "end_rod[facing=down]")

# ---------------------------------------------------------------------------- Edges of the decks
for (x, z), kind in deck.items():
    if kind != "pier" or z >= 22:
        continue
    outer = (x - 1, z) not in deck if x < C else (x + 1, z) not in deck
    inner = (x + 1, z) not in deck if x < C else (x - 1, z) not in deck
    end = (x, z - 1) not in deck
    if outer or end and not inner or z < 3 and (inner or end):
        d.set(x, 1, z, "trim_wall")
    elif inner:
        if z in (4, 9, 14, 19):
            bollard(d, x, 1, z)
        else:
            d.set(x, 1, z, slab("trim"))
for x in range(12, 21):
    d.set(x, 1, STAGE, "trim_wall" if x not in (14, 18) else "trim")


def out_of(z, side, inner=False):
    """The outermost (or innermost) column of a pier in this row."""
    row = [x for x in range(C) if deck.get((x, z)) == "pier"]
    x = max(row) if inner else min(row)
    return S - 1 - x if side else x


# ============================================================================ The ship
Z = [2.0, 3.5, 5, 7, 10, 13, 16, 19, 22, 24.2]
HALF = [.2, .7, 1.7, 3.0, 4.4, 5.1, 5.2, 4.9, 4.3, 3.8]
KEEL = [6, 2.5, -1.0, -4.4, -7.3, -8.6, -8.4, -6.6, -3.8, -1.2]
SHEER = [9, 8, 7, 5.9, 5, 5, 5, 5, 5, 5]
PURPUR, STRAKE, BONE = "purpur_block", "purpur_pillar", "smooth_quartz"


def half(y, z):
    keel = np.interp(z, Z, KEEL)
    return np.interp(z, Z, HALF) * np.clip((y - keel) / (4 - keel), 0, 1.1) ** .58


def hull(x, y, z):
    keel = np.interp(z, Z, KEEL)
    inside = (np.abs(x - M) <= half(y, z)) & (y >= keel) & (y <= np.interp(z, Z, SHEER)) & (z <= 24.2 + .8 * np.clip((y + 1) / 3, 0, 1)) & (z >= 2)
    return np.where(inside, -1, 1)


def keel(x, y, z):
    k = np.interp(z, Z, KEEL)
    return np.where((np.abs(x - M) <= .5) & (y >= k - .9) & (y <= k + 1.2) & (z >= 3) & (z <= 24.4), -1, 1)


def wale(at):
    """A strake that stands out a little, along the whole hull."""
    return lambda x, y, z: np.where((np.abs(x - M) <= half(y, z) + .1) & (np.abs(y - at) < .5) & (z <= 25) & (z >= 6) & (np.interp(z, Z, KEEL) < at - 1), -1, 1)


def castle(x, y, z):
    """The cabin over the stern leans out a little over the hull and over the water that is not there."""
    lean = np.clip((y - 5) / 5, 0, 1)
    return np.where((np.abs(x - M) <= np.interp(z, Z, HALF) - .1 + .5 * lean) & (y >= 5) & (y <= 11) & (z >= 17) & (z <= 25), -1, 1)


carve(d, [(hull, PURPUR), (castle, PURPUR), (wale(3.5), "obsidian"), (wale(-2.5), STRAKE), (keel, "obsidian")], -11, 11, only_full=("obsidian", STRAKE))


def room(low, high, z1, z2, inset, limit=castle):
    for y in range(low, high + 1):
        for z in range(z1, z2 + 1):
            for x in range(S):
                if abs(x - C) + .5 <= float(half(min(y, 4), z + .5)) - inset:
                    d.blocks.pop((x, y, z), None)
                    if y <= 0:
                        d.blocks[x, y, z] = "air"


def floor(y, z1, z2, block="floor"):
    for z in range(z1, z2 + 1):
        for x in range(S):
            if abs(x - C) + .5 <= float(half(min(y, 4), z + .5)) - .6:
                d.set(x, y, z, block)


room(-2, 2, 7, 22, .75)
room(4, 6, 6, 16, .6)
room(4, 9, 18, 23, .6)
floor(-3, 7, 22)
d.box(12, 3, 24, 20, 3, 24, None)
floor(3, 6, 23, lambda x, y, z: "floor" if (x - C) % 4 else "wood")
# The deck of the stern, with its rail
for z in range(17, 25):
    for x in range(S):
        if abs(x - C) + .5 <= float(np.interp(z + .5, Z, HALF)) + .1:
            d.set(x, 10, z, "floor")
            d.blocks.pop((x, 11, z), None)
for x, z in CELLS:
    if d.get(x, 10, z) is not None and 16 <= z <= 25 and abs(x - C) < 7:
        if any(d.get(x + a, 10, z + b) is None for a, b in SIDES.values()):
            d.set(x, 11, z, "wood_fence" if (x + z) % 3 else "purpur_pillar")

# Lights in the belly: round windows between keel and wale, and stones that weep along the keel
for z in (10, 13, 16, 19):
    for side in (-1, 1):
        for y in (-5, -4):
            row = [x for x in range(S) if d.get(x, y, z) not in (None, "air") and (x - C) * side > 0]
            if row:
                x = max(row, key=lambda x: (x - C) * side)
                d.set(x, y, z, "magenta_stained_glass" if y == -4 else "lamp" if z in (13, 16) else "purple_stained_glass")
for z in (8, 14, 20):
    low = min(y for y in range(-12, 4) if (d.get(C, y, z) or "").startswith("obsidian"))
    d.set(C, low, z, "crying_obsidian")

# The neck and the head
AHEAD = (0, -.62, -.78)
HEAD = (M, 12.4, 4.0)
axes = sculpt.frame(AHEAD)
a, u, s = axes


def on_face(ahead, up, side):
    return tuple(HEAD[i] + a[i] * ahead + u[i] * up + s[i] * side for i in range(3))


neck = sculpt.curve([(M, 0, 6.8), (M, 4.5, 5.2), (M, 8, 6.6), (M, 11.5, 8.6), (M, 14.2, 7.4), (M, 13.6, 5.2)], [1.1, 1.7, 1.6, 1.6, 1.7, 1.8])
crest = sculpt.both(sculpt.curve([(M, 5, 8.2), (M, 9, 9.2), (M, 13, 10.6), (M, 17, 8.8), (M, 17.6, 5.4)], [.8, 1.3, 1.6, 1.6, .7]), lambda x, y, z: np.abs(x - M) - .5)
face = [
    (neck, PURPUR), (crest, "obsidian"),
    (sculpt.egg(HEAD, (3.0, 3.9, 3.1), axes), BONE),
    (sculpt.limb(on_face(1.8, -2.6, 0), on_face(2.0, -3.1, 0), 1.2), BONE),
    (sculpt.block(on_face(2.75, -.3, 0), (.7, 1.5, .5), axes), BONE),
]
for side in (-1, 1):
    face += [
        (sculpt.egg(on_face(2.2, .5, side * 1.6), (.9, .95, 1.1), axes), BONE),
        (sculpt.block(on_face(2.5, -.6, side * 1.7), (.8, .38, 1.0), axes), "obsidian"),
        (sculpt.curve([on_face(1, 2.6, side * 2.6), on_face(-1.2, 1.5, side * 3.3), on_face(-3.6, .8, side * 3.4), on_face(-6, 1.5, side * 2.6)], [.9, 1.0, .8, .4]), PURPUR),
    ]
carve(d, face, -1, 20, only_full=("obsidian",))

# The eyes are lowered: a heavy lid of half a block, and shadow under it
for side in (-1, 1):
    for x in (C + side, C + side * 2, C + side * 3):
        for y in range(7, 17):
            row = [z for z in range(0, 8) if d.get(x, y, z) is not None]
            if row and (d.get(x, y, row[0]) == "obsidian" or len(row) > 1 and d.get(x, y, row[1]) == "obsidian"):
                z = row[0]
                d.set(x, y, z, "smooth_quartz_slab[type=top]" if x == C + side * 2 else BONE)
                d.set(x, y, z + 1, "obsidian" if x == C + side * 2 else BONE)

# Folded wings. Five spines from the shoulder, and between them cloth in pleats that turns to glass at its hem
SHOULDER = (6.0, 10)
SPINES = [(84, 17.5), (65, 17.5), (47, 14.3), (31, 11.8), (16, 10)]
CLOTH = [(.3, "purple_wool"), (.55, "magenta_wool"), (.74, "pink_wool"), (.88, "magenta_stained_glass"), (2, "white_wool")]
for z in range(SHOULDER[1], S):
    for y in range(5, 34):
        dy, dz = y - SHOULDER[0], z - SHOULDER[1]
        r, angle = math.hypot(dy, dz), math.degrees(math.atan2(dy, dz)) if (dy or dz) else 45
        spine = min(range(5), key=lambda i: abs(angle - SPINES[i][0]))
        off = abs(math.radians(angle - SPINES[spine][0])) * r
        lean = 6.1 + .17 * r
        block, pleat = None, 0
        if off <= .55 and 3 < r <= SPINES[spine][1]:
            block = "end_stone_bricks"
        elif r <= 3.2:
            block = PURPUR if r > 1.6 else "obsidian"
        elif SPINES[4][0] < angle < SPINES[0][0]:
            i = next(i for i in range(4) if SPINES[i + 1][0] <= angle <= SPINES[i][0])
            t = (SPINES[i][0] - angle) / (SPINES[i][0] - SPINES[i + 1][0])
            reach = SPINES[i][1] * (1 - t) + SPINES[i + 1][1] * t - 1 - 2.4 * math.sin(math.pi * t)
            if r <= reach:
                block = next(c for limit, c in CLOTH if r / reach <= limit)
                pleat = i % 2
        if block:
            for side in (-1, 1):
                x = C + side * (math.floor(lean) + pleat)
                if d.get(x, y, z) is None:
                    d.set(x, y, z, block)
                if block == "end_stone_bricks" and r < 14 and d.get(x + side, y, z) is None:
                    d.set(x + side, y, z, "end_stone_bricks" if r > 6 else PURPUR)
for i, (angle, length) in enumerate(SPINES):
    y, z = SHOULDER[0] + (length + .8) * math.sin(math.radians(angle)), SHOULDER[1] + (length + .8) * math.cos(math.radians(angle))
    for side in (-1, 1):
        x, z = C + side * math.floor(6.1 + .17 * length), round(z)
        high = max((y for y in range(34) if d.get(x, y, z) and i < 3), default=None)
        if high:
            d.set(x, high + 1, z, "end_rod[facing=up]")
for side in (-1, 1):
    d.box(C + side * 5, 5, 9, C + side * 5, 5, 11, PURPUR)
    d.box(C + side * 6, 5, 10, C + side * 6, 6, 10, PURPUR)

# Below: a rudder like the tail of a fish, and two small fins
for z in range(19, 28):
    for y in range(-14, 2):
        dz, dy = z - 18, 1 - y
        r, angle = math.hypot(dz, dy), math.degrees(math.atan2(dy, dz))
        if 38 < angle < 82 and 5 < r < 12.5 + 1.8 * abs(math.cos(math.radians((angle - 38) * 180 / 14.7))) and d.get(C, y, z) in (None, "air") and z < 23:
            d.set(C, y, z, "obsidian" if min(abs(angle - k) for k in (40, 52, 66, 80)) * r < 38 else "purple_stained_glass")
fins = []
for side in (-1, 1):
    fins.append((sculpt.curve([(M + side * 2.6, -5.5, 11.5), (M + side * 5, -8, 14), (M + side * 6.2, -10.2, 18), (M + side * 6, -11, 21.5)], [1.0, .9, .7, .4]), "purpur_block"))
carve(d, fins, -14, -4, keep=True)

# ---- The deck, the hold and the cabin
d.flight(14, -2, 16, "north", 6, under=None)
for i in range(1, 6):
    d.set(14, -3 + i, 16 - i, stairs("wood", "south", top=True))
d.box(15, 4, 12, 15, 4, 16, "wood_fence")
for x in range(17, 20):
    for z in range(10, 13):
        d.blocks.pop((x, 3, z), None)
for x, z in ((16, 9), (20, 9), (16, 13), (20, 13)):
    d.set(x, 4, z, slab("trim"))
d.box(17, 4, 13, 19, 4, 13, "purpur_slab[type=bottom]")
d.box(17, 4, 9, 19, 4, 9, "purpur_slab[type=bottom]")
# What was still to be stowed, and what is
for x, y, z, block in ((18, -2, 11, "purple_shulker_box[facing=up]"), (18, -2, 9, "barrel[facing=up]"), (17, -2, 8, "barrel[facing=up]"), (17, -1, 8, "white_shulker_box[facing=up]"),
                       (18, -2, 8, "barrel[facing=south]"), (18, -2, 14, "wood_log[axis=x]"), (18, -1, 14, "wood_log[axis=x]"), (18, -2, 15, "wood_log[axis=x]"), (17, -2, 15, "wood_log[axis=x]"),
                       (15, -2, 8, "decorated_pot"), (15, -2, 9, "decorated_pot"), (18, -1, 9, "black_shulker_box[facing=up]"), (18, -1, 8, "barrel[facing=up]"), (18, 0, 8, "magenta_shulker_box[facing=up]"), (18, -2, 13, "barrel[facing=west]"), (18, -2, 12, "pink_shulker_box[facing=up]"), (16, -2, 17, "magenta_shulker_box[facing=up]"), (17, -2, 17, "pink_shulker_box[facing=up]"),
                       (17, -1, 17, "black_shulker_box[facing=up]"), (18, 1, 12, "iron_chain[axis=y]"), (18, 2, 12, "iron_chain[axis=y]")):
    d.set(x, y, z, block)
d.loot(18, -2, 16, "cargo", "west")
for z in (9, 15):
    d.set(C, 3, z, "lamp")
# A wall between the hold and what lies under the cabin
for y in range(-2, 3):
    for z in (18,):
        for x in range(S):
            if d.get(x, y, z) in (None, "air") and abs(x - C) < 5:
                d.set(x, y, z, "wood")
for z in range(19, 23):
    for x in range(S):
        if d.get(x, -1, z) in (None, "air") and abs(x - C) < 5:
            d.set(x, -1, z, "obsidian")
            d.set(x, -2, z, "obsidian")
d.box(14, 0, 19, 14, 2, 19, "ladder[facing=south]")
d.loot(16, 0, 22, "vault", "north")
d.set(15, 0, 21, "ender_chest[facing=north]")
d.set(17, 0, 21, "purple_shulker_box[facing=up]")
d.set(17, 2, 20, "lamp")
# The cabin
d.clear(15, 4, 17, 17, 7, 17)
d.box(15, 4, 17, 15, 7, 17, "purpur_pillar")
d.box(17, 4, 17, 17, 7, 17, "purpur_pillar")
d.set(16, 7, 17, "magenta_stained_glass")
disc(d, "z", 24, 16, 7, 2.3, lambda a, b: "trim" if a == 0 and b == 0 else "pink_stained_glass" if abs(a) == abs(b) else "magenta_stained_glass" if abs(a) + abs(b) < 3 else "purple_stained_glass", frame="obsidian")
for x in (12, 20):
    d.box(x, 6, 24, x, 7, 24, "lamp")
for z in (19, 22):
    for y in (6, 7):
        for side in (-1, 1):
            row = [x for x in range(S) if d.get(x, y, z) and 0 < (x - C) * side < 7]
            d.set(max(row, key=lambda x: abs(x - C)), y, z, "purple_stained_glass")
d.box(13, 4, 18, 14, 7, 20, "wood")
d.clear(14, 4, 19, 14, 6, 19)
d.set(14, 3, 19, "wood_trapdoor[facing=south,half=top,open=true]")
d.box(15, 4, 18, 15, 7, 18, "wood")
d.set(15, 6, 19, "purple_wool")
d.set(15, 7, 19, "purple_wool")
d.door(15, 4, 19, "west")
for z in (21, 22, 23):
    if d.get(13, 4, z) is None:
        d.set(13, 4, z, slab("wood"))
        d.set(13, 5, z, "purple_carpet" if z < 23 else "white_carpet")
d.set(16, 4, 21, stairs("wood", "north"))
d.box(18, 4, 21, 19, 4, 22, "wood_fence")
d.box(18, 5, 21, 19, 5, 22, "wood_pressure_plate")
d.box(18, 5, 21, 19, 5, 22, "wood_slab[type=bottom]")
d.set(18, 6, 21, "purple_candle[candles=2]")
d.set(19, 4, 18, "purpur_pillar")
d.set(19, 5, 18, "grass_block")
d.set(19, 6, 18, "poppy")
d.set(18, 5, 18, "white_stained_glass_pane")
d.set(18, 4, 18, "purpur_pillar")
d.set(18, 6, 18, "white_stained_glass_pane")
for z in (20, 21, 22):
    if d.get(19, 7, z) is None:
        d.set(19, 7, z, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true]")
d.set(16, 9, 20, "lamp")
# Up to the deck of the stern
d.box(19, 4, 16, 19, 10, 16, "ladder[facing=north]")
for y in range(4, 11):
    d.set(19, y, 17, d.get(19, y, 17) or "purpur_pillar")
d.blocks.pop((19, 11, 16), None); d.blocks.pop((19, 11, 17), None)
d.blocks.pop((19, 10, 16), None)
d.set(19, 10, 16, "ladder[facing=north]")
# A wheel without spokes for hands, only a ring, and the lamp of the stern
d.set(16, 11, 21, "purpur_pillar")
for a, b in ((-1, 0), (1, 0), (0, 1), (0, -1)):
    d.set(16 + a, 13 + b, 21, "wood_trapdoor[facing=north,half=bottom,open=true]")
d.set(16, 12, 21, "purpur_pillar")
d.box(16, 11, 24, 16, 14, 24, "purpur_pillar")
d.set(16, 15, 24, "lamp")
d.set(16, 16, 24, "purpur_slab[type=bottom]")

d.clear(21, 2, 14, 25, 6, 15)
d.box(21, 2, 14, 21, 2, 15, PURPUR)
# The gangway, from the eastern pier
for i, x in enumerate((24, 23, 22)):
    for z in (14, 15):
        d.set(x, 1 + i, z, stairs("wood", "west"))
        d.set(x, i, z, stairs("wood", "east", top=True) if (x, z) not in deck else d.get(x, i, z))
d.clear(21, 4, 14, 25, 6, 15)
for x in (21, 20):
    for z in (14, 15):
        d.clear(x, 4, z, x, 6, z)
        d.set(x, 3, z, "wood")
for x in range(24, 26):
    d.clear(x, 1, 14, x, 1, 15)
    d.set(x, 1, 14, stairs("wood", "west") if x == 24 else None)
    d.set(x, 1, 15, stairs("wood", "west") if x == 24 else None)
for z in (14, 15):
    d.clear(25, 1, z, 26, 3, z)
    d.set(25, 0, z, "wood")
    d.set(25, -1, z, stairs("wood", "east", top=True))
# Mooring lines
for z in (9, 19):
    for side in (0, 1):
        x = out_of(z, side, inner=True)
        hullside = [k for k in range(S) if d.get(k, 3, z) and abs(k - C) < 7]
        to = max(hullside) + 1 if side else min(hullside) - 1
        chain(d, x + (-1 if side else 1), 2, z, to, 3, z, sag=1)

# ============================================================================ The crane at the head of the eastern pier
X, Zc = 27, 4
d.box(X - 1, 1, Zc - 1, X + 1, 9, Zc + 1, lambda x, y, z: "accent" if x != X and z != Zc else "wall")
d.box(X - 1, 5, Zc - 1, X + 1, 5, Zc + 1, "trim")
d.clear(X, 1, Zc + 1, X, 3, Zc + 1)
d.clear(X, 1, Zc, X, 9, Zc)
d.box(X - 2, 9, Zc - 2, X + 2, 9, Zc + 2, "floor")
for i in range(-2, 3):
    for x, z, face in ((X + i, Zc - 2, "south"), (X + i, Zc + 2, "north"), (X - 2, Zc + i, "east"), (X + 2, Zc + i, "west")):
        d.set(x, 8, z, stairs("trim", face, top=True))
d.box(X, 1, Zc, X, 9, Zc, "ladder[facing=south]")
for x in (X - 2, X + 2):
    for z in (Zc - 2, Zc + 2):
        d.box(x, 10, z, x, 13, z, "accent")
for i in (-1, 0, 1):
    for x, z in ((X + i, Zc - 2), (X + i, Zc + 2), (X - 2, Zc + i), (X + 2, Zc + i)):
        d.set(x, 10, z, "trim_wall")
upturned(d, X - 3, Zc - 3, X + 3, Zc + 3, 14)
d.box(X, 18, Zc, X, 21, Zc, "accent")
d.set(X, 22, Zc, "end_rod[facing=up]")
d.set(X, 13, Zc, "lamp")
# The arm, and what hangs from it
d.line(X - 1, 13, Zc + 1, 18, 21, 11, "wood_beam[axis=x]")
d.line(X - 1, 12, Zc + 1, 18, 20, 11, "wood_beam[axis=x]")
chain(d, X, 21, Zc, 19, 21, 10)
d.box(18, 9, 11, 18, 19, 11, "iron_chain[axis=y]")
d.box(17, 6, 10, 19, 6, 12, "wood_trapdoor[facing=north,half=top]")
d.box(17, 7, 10, 19, 7, 12, lambda x, y, z: ("barrel[facing=up]", "purple_shulker_box[facing=up]", "wood_log[axis=x]")[(x + z) % 3])
d.set(18, 8, 11, "obsidian")
# The wheel in which somebody walked to lift it
for a in range(-4, 5):
    for b in range(-4, 5):
        r = math.hypot(a, b)
        if 2.6 < r < 3.6:
            d.set(X + 3, 11 + b, Zc + a, "wood")
        elif r <= 2.6 and (a == 0 or b == 0):
            d.set(X + 3, 11 + b, Zc + a, "wood_fence")

# ---- At the head of the western pier: a seat that looks down, and a ring in the floor to look through
d.cylinder(5, 0, 4, 1, 0, "purple_stained_glass")
d.clear(4, -11, 3, 6, -1, 5)
for x, z in ((3, 4), (7, 4), (5, 2), (5, 6)):
    d.set(x, 1, z, stairs("wood", {(3, 4): "west", (7, 4): "east", (5, 2): "north", (5, 6): "south"}[x, z]))
for z, side in ((9, 0), (14, 0), (19, 0), (10, 1), (19, 1)):
    x = out_of(z, side)
    d.set(x, 1, z, "trim")
    post(d, x, 1, z, 4)

# ============================================================================ The shore: two pavilions and a bridge between them
def pavilion():
    """The western one, up to the floor of its upper storey on layer 7."""
    d.box(0, 0, 24, 8, 0, 31, "floor")
    d.walls(0, 1, 24, 8, 6, 31, "wall")
    d.walls(0, 1, 24, 8, 1, 31, "foundation")
    d.box(0, 7, 24, 8, 7, 31, "floor")
    d.walls(0, 7, 24, 8, 7, 31, "trim")
    for x in (0, 8):
        for z in (24, 31):
            d.box(x, 1, z, x, 6, z, "accent")
    # Piers that stand forward and carry a cornice
    for x in (0, 4, 8):
        d.box(x, 1, 32, x, 5, 32, "accent")
        d.set(x, 1, 32, "foundation")
        d.set(x, 6, 32, "trim")
    for x in (1, 2, 3, 5, 6, 7):
        d.set(x, 6, 32, stairs("trim", "north", top=True))
    for x in range(0, 9):
        d.set(x, 7, 32, slab("trim"))
        if x < 6:
            d.set(x, 6, 23, stairs("trim", "south", top=True))
            d.set(x, 7, 23, slab("trim"))
    for z in (24, 27, 31):
        d.box(9, 1, z, 9, 5, z, "accent")
        d.set(9, 6, z, "trim")
    for z in (25, 26):
        d.set(9, 6, z, stairs("trim", "west", top=True))
        d.set(9, 7, z, slab("trim"))
    d.set(9, 7, 24, slab("trim"))
    # Tall windows, narrow at the front, and a door that is too high for us
    for x in (2, 6):
        for z in (24, 31):
            d.box(x, 3, z, x, 5, z, "purple_stained_glass")
            d.set(x, 2, z, "trim")
    for z in (26, 29):
        d.box(0, 3, z, 0, 5, z, "magenta_stained_glass")
        d.set(0, 2, z, "trim")
    d.clear(8, 1, 25, 8, 4, 26)
    d.set(8, 5, 25, "lamp")
    d.set(8, 5, 26, "lamp")
    # Up in two flights along the walls
    d.flight(6, 1, 30, "west", 4)
    d.box(1, 1, 29, 2, 4, 30, "wood")
    d.flight(1, 5, 28, "north", 3)
    d.box(1, 1, 26, 1, 4, 28, "wood")
    d.set(1, 5, 27, "wood")
    d.set(1, 5, 26, "wood")
    d.box(3, 7, 30, 4, 7, 30, "floor")
    d.clear(1, 7, 27, 1, 7, 29)


pavilion()
shell = d.copy(0, 0, 24, 9, 7, 31)
front = d.copy(0, 1, 32, 8, 7, 32)
d.clear(23, 1, 24, 32, 7, 31)
d.paste({at: b for at, b in shell.items() if at[0] < 9 or at[1] > 0}, 23, 0, 24, mirror="x")
d.paste(front, 24, 1, 32, mirror="x")
for x in range(27, 33):
    d.set(x, 6, 23, stairs("trim", "south", top=True))

# The bridge, on an arch wide enough for a mast
for x in range(9, 24):
    n = min(x - 9, 23 - x)
    up = "west" if x < C else "east"
    for z in range(28, 31):
        d.set(x, 7, z, "paving_2" if z == 29 else "trim")
        if z != 29 or n < 4:
            for y in range({0: 1, 1: 4, 2: 5, 3: 6}.get(n, 7), 7):
                d.set(x, y, z, "wall" if z == 29 or y == 6 else "trim")
            if n in (1, 2, 3, 5):
                d.set(x, {1: 3, 2: 4, 3: 5, 5: 6}[n], z, stairs("trim", up, top=True))
            if n == 4:
                d.set(x, 6, z, "trim")
        if z != 29 and abs(x - C) != 5:
            d.set(x, 8, z, "trim_wall")
for z in (28, 30):
    for x in (11, 21):
        post(d, x, 8, z, 3)
# Rings around a needle. One of them is gone, and only its bearings are left
for a in range(-6, 7):
    for b in range(-6, 7):
        r = math.hypot(a, b)
        if 4.6 <= r < 5.5:
            d.set(C + a, 14 + b, 29, "wall" if abs(a) != 5 and abs(b) != 5 else "accent")
        elif 1.7 <= r < 2.5:
            d.set(C + a, 14 + b, 29, "accent")
for b in (-3, -4, 3, 4):
    d.set(C, 14 + b, 29, "trim_wall" if abs(b) == 3 else "obsidian")
d.box(C, 11, 29, C, 17, 29, "end_rod[facing=up]")
d.set(C, 14, 29, "lamp")
d.box(C, 18, 29, C, 18, 29, "obsidian")
d.box(C, 20, 29, C, 21, 29, "trim_wall")
d.set(C, 22, 29, "end_rod[facing=up]")
d.box(C - 1, 8, 29, C + 1, 8, 29, "trim")
d.box(C - 2, 8, 28, C + 2, 8, 28, "trim_wall")

# ---------------------------------------------------------------------------- West: the office
for z in (25, 26):
    d.set(7, 0, z, "purple_glazed_terracotta")
d.box(3, 1, 27, 3, 2, 28, "wood")           # a counter that comes up to our chins
d.box(4, 1, 27, 6, 2, 27, "wood")
for x in range(3, 7):
    d.set(x, 3, 27, "purple_carpet")
d.set(5, 3, 27, "bell[attachment=floor]")
d.set(4, 1, 29, stairs("wood", "south"))
for x in (1, 2, 3):
    d.set(x, 4, 25, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]")
    d.set(x, 5, 25, "chiseled_bookshelf[facing=south,slot_2_occupied=true,slot_3_occupied=true]")
d.loot(5, 1, 25, "records", "south")
d.set(6, 1, 25, "purple_shulker_box[facing=up]")
d.set(4, 1, 25, "cartography_table")
d.box(1, 1, 25, 2, 2, 25, "wood_fence")
d.set(1, 3, 25, "wood_slab[type=bottom]")
d.set(2, 3, 25, "wood_slab[type=bottom]")
d.set(4, 6, 27, "lamp")
d.set(9, 2, 27, "carved_pumpkin[facing=north]")   # for guests
d.set(9, 1, 27, "trim_wall")

# The terrace, and the stem that rises from it
def rail(x1, z1, x2, z2, y, gaps=()):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x in (x1, x2) or z in (z1, z2)) and (x, z) not in gaps:
                d.set(x, y, z, "trim" if x in (x1, x2) and z in (z1, z2) else "trim_wall")
rail(0, 24, 8, 31, 8, gaps=((8, 29), (8, 30)))
for x in (0, 8):
    d.set(x, 9, 31, "trim_wall")
    d.set(x, 10, 31, "lamp")
    d.set(x, 11, 31, slab("roof"))
TX, TZ = 5, 27


def tower(half, y1, y2, block, corner="accent"):
    for x in range(TX - half, TX + half + 1):
        for z in range(TZ - half, TZ + half + 1):
            a, b = abs(x - TX), abs(z - TZ)
            if max(a, b) == half:
                d.box(x, y1, z, x, y2, z, corner if a == b else block)


def corbel(half, y):
    """A ring of stairs turned upside down, one wider than what is below."""
    for x in range(TX - half, TX + half + 1):
        for z in range(TZ - half, TZ + half + 1):
            a, b = x - TX, z - TZ
            if max(abs(a), abs(b)) == half and x >= 0:
                face = "east" if a == -half else "west" if a == half else "south" if b == -half else "north"
                d.set(x, y, z, "trim" if abs(a) == abs(b) else stairs("trim", face, top=True))


tower(2, 8, 23, "wall")
for y in (12, 21):
    tower(2, y, y, "trim", "trim")
for side, x, z in (("west", 3, 27), ("east", 7, 27), ("north", 5, 25)):
    d.box(x, 9, z, x, 10, z, "magenta_stained_glass")
    d.box(x, 19, z, x, 21, z, "purple_stained_glass")
corbel(3, 14)
d.box(TX - 3, 15, TZ - 3, TX + 3, 15, TZ + 3, "floor")
tower(3, 15, 15, "trim", "trim")
tower(3, 16, 19, "wall")
d.clear(TX - 2, 16, TZ - 2, TX + 2, 19, TZ + 2)
for a, b in ((-3, 0), (3, 0), (0, -3), (0, 3)):
    for k in (-1, 0, 1):
        for y in (17, 18):
            x, z = TX + (a or k), TZ + (b or k)
            d.set(x, y, z, "magenta_stained_glass" if k else "pink_stained_glass")
d.hip_roof(TX - 3, TZ - 3, TX + 3, TZ + 3, 20, "roof", 1)
tower(2, 20, 23, "wall")
tower(2, 21, 21, "trim", "trim")
corbel(3, 21)
corbel(4, 22)
d.box(TX - 4, 23, TZ - 4, TX + 4, 23, TZ + 4, "floor")
tower(4, 23, 23, "trim", "trim")
tower(4, 24, 27, "wall")
for a, b in ((-4, 0), (4, 0), (0, -4), (0, 4)):
    for k in range(-2, 3):
        x, z = TX + (a or k), TZ + (b or k)
        d.set(x, 24, z, "trim")
        for y in range(25, 28):
            if abs(k) == 2 and y == 27:
                d.set(x, y, z, stairs("trim", ("south" if k > 0 else "north") if a else ("east" if k > 0 else "west"), top=True))
            else:
                d.set(x, y, z, "purple_stained_glass" if abs(k) == 2 else "magenta_stained_glass" if y == 27 else None)
                if y < 27 and abs(k) < 2:
                    d.blocks.pop((x, y, z), None)
winding(d, TX, TZ, 7, 23)
d.clear(TX, 8, TZ + 2, TX, 10, TZ + 2)
d.box(TX - 4, 28, TZ - 4, TX + 4, 28, TZ + 4, "wall")
top = upturned(d, TX - 5, TZ - 5, TX + 5, TZ + 5, 28)
d.clear(TX - 3, 28, TZ - 3, TX + 3, 28, TZ + 3)
d.box(TX, 32, TZ, TX, 34, TZ, "accent")
d.set(TX, 35, TZ, "end_rod[facing=up]")
d.set(TX, 36, TZ, "end_rod[facing=up]")
d.set(TX, 31, TZ, "lamp")
d.set(TX, 30, TZ, "lamp")
# Where the watch sleeps
d.box(3, 16, 25, 5, 16, 25, slab("wood"))
d.box(4, 17, 25, 5, 17, 25, "magenta_carpet")
d.set(3, 17, 25, "white_carpet")
d.loot(7, 16, 25, "home", "south")
d.set(7, 18, 29, "chiseled_bookshelf[facing=north]")
d.set(3, 16, 29, "water_cauldron[level=1]")
d.set(3, 17, 29, "wood_pressure_plate")
d.set(3, 19, 27, "lamp")
# The lookout. The glass that counts is in the floor
for x, z in ((5, 24), (4, 24), (6, 24), (2, 27), (2, 26), (2, 28), (8, 27), (8, 26), (8, 28)):
    d.set(x, 23, z, "tinted_glass" if (x + z) % 2 else "purple_stained_glass")
    d.blocks.pop((x, 22, z), None)
    d.blocks.pop((x, 21, z), None)
d.box(6, 24, 25, 6, 25, 25, "wood_fence")
d.set(6, 26, 25, "lightning_rod[facing=down]")
d.set(3, 24, 24, "wood"); d.set(3, 25, 24, stairs("wood", "west"))
d.set(8, 24, 30, "wood"); d.set(7, 24, 30, "wood"); d.set(8, 25, 30, "wood_slab[type=bottom]"); d.set(7, 25, 30, "wood_slab[type=bottom]")
d.loot(2, 24, 30, "hall", "east")
d.set(2, 24, 24, "black_shulker_box[facing=up]")

# ---------------------------------------------------------------------------- East: baggage below, and above it the waiting room
for x, y, z, block in ((25, 1, 25, "white_shulker_box[facing=up]"), (26, 1, 25, "purple_shulker_box[facing=up]"), (26, 2, 25, "magenta_shulker_box[facing=up]"), (28, 1, 25, "barrel[facing=up]"),
                       (29, 1, 25, "barrel[facing=up]"), (29, 2, 25, "barrel[facing=south]"), (30, 1, 25, "pink_shulker_box[facing=up]"), (30, 2, 25, "black_shulker_box[facing=up]"), (30, 3, 25, "purple_shulker_box[facing=up]"),
                       (27, 1, 28, "wood"), (28, 1, 28, "wood"), (29, 1, 28, "wood"), (27, 2, 28, "wood_slab[type=bottom]"), (28, 2, 28, "wood_slab[type=bottom]"), (29, 2, 28, "wood_slab[type=bottom]"),
                       (28, 3, 28, "lime_shulker_box[facing=up]")):
    d.set(x, y, z, block)
d.loot(30, 1, 28, "cargo", "north")
d.set(28, 6, 27, "lamp")
for x in range(25, 28):
    d.set(x, 5, 30, d.get(x, 5, 30))
HALL = (24, 21, 32, 31)
for x in range(24, 33):
    for z in range(21, 24):
        d.set(x, 7, z, "floor")
        d.set(x, 6, z, "wall" if z > 21 and x in (24, 28, 32) else stairs("trim", "south", top=True) if z == 21 else d.get(x, 6, z) if z > 22 else None)
for x in (24, 28, 32):
    d.set(x, 5, 23, stairs("trim", "south", top=True))
    d.set(x, 6, 22, stairs("trim", "south", top=True))
d.walls(24, 7, 21, 32, 7, 31, "trim")
d.walls(24, 8, 21, 32, 14, 31, "wall")
d.walls(24, 8, 21, 32, 8, 31, "foundation")
for x, z in ((24, 21), (32, 21), (24, 31), (32, 31), (32, 26), (24, 26)):
    d.box(x, 8, z, x, 14, z, "accent")
d.walls(24, 14, 21, 32, 14, 31, "trim")
# The great window, a smaller one to the street, and narrow ones to the side
disc(d, "z", 21, 28, 11, 2.3, lambda a, b: "accent" if a == 0 or b == 0 else "magenta_stained_glass" if abs(a) + abs(b) < 3 else "purple_stained_glass")
disc(d, "z", 31, 28, 11, 2.3, lambda a, b: "trim" if a == b == 0 else "pink_stained_glass" if abs(a) + abs(b) < 2 else "magenta_stained_glass", frame=None)
for z in (23, 24, 28, 29):
    d.box(32, 9, z, 32, 12, z, "purple_stained_glass" if z % 2 else "magenta_stained_glass")
d.box(24, 9, 23, 24, 12, 24, "magenta_stained_glass")
d.clear(24, 8, 28, 24, 11, 30)
d.box(24, 12, 28, 24, 12, 30, "trim")
upturned(d, 23, 20, 32, 32, 15, 4)
d.box(26, 19, 23, 29, 19, 29, "wall")
d.box(26, 19, 24, 29, 19, 28, "wall")
upturned(d, 25, 22, 30, 30, 20, 3)
d.box(27, 23, 25, 28, 23, 27, "roof")
for x in range(12, 21):
    if d.get(x, 3, 24):
        d.set(x, 3, 24, "obsidian")
# Rows of benches, all turned the same way, and a floor of glass before the first
for z in (24, 26, 28):
    for x in range(26, 31):
        if d.get(x, 7, z) is not None and x != 28 and not (z == 28 and x > 28):
            d.set(x, 8, z, stairs("wood", "south"))
for x in range(27, 31):
    for z in (22, 23):
        if d.get(x, 7, z):
            d.set(x, 7, z, "tinted_glass" if x == 27 else "purple_stained_glass")
            d.blocks.pop((x, 6, z), None)
d.box(30, 8, 26, 30, 8, 29, "wood_fence")
d.box(27, 8, 29, 29, 8, 29, "wood_fence")
d.clear(31, 8, 25, 31, 10, 25)
d.set(25, 8, 22, "chorus_flower[age=5]"); d.set(25, 7, 22, "end_stone")
d.set(31, 8, 22, "chorus_flower[age=5]"); d.set(31, 7, 22, "end_stone")
d.set(25, 8, 27, "water_cauldron[level=2]"); d.set(25, 9, 27, "wood_pressure_plate")
d.set(29, 8, 26, "magenta_shulker_box[facing=up]")
for z in (23, 29):
    d.set(28, 13, z, "lamp")
    d.box(28, 14, z, 28, 18, z, "iron_chain[axis=y]")

# ============================================================================ Under the landing stage: where the nets were mended
d.box(11, -7, 24, 21, -7, 27, "floor")
d.box(11, -8, 24, 21, -8, 27, "wall")
d.box(12, -6, 24, 20, -3, 27, None)
for x in range(11, 22):
    for z in range(23, 28):
        for y in range(-6, -1):
            if x not in (11, 16, 21) or z in (25, 26) and y < -2:
                d.blocks.pop((x, y, z), None)
    d.set(x, -7, 23, "trim")
    d.set(x, -8, 23, stairs("trim", "south", top=True))
    d.set(x, -6, 23, "trim_wall" if x not in (11, 16, 21) else "trim")
    if x in (12, 17, 15, 20):
        d.set(x, -2, 23, stairs("trim", "west" if x in (12, 17) else "east", top=True))
for x in (11, 21):
    d.box(x, -6, 24, x, -2, 27, "trim")
d.flight(13, -6, 25, "east", 7, under=None)
for i in range(1, 7):
    d.set(13 + i, -7 + i, 25, stairs("wood", "west", top=True))
d.box(13, 1, 26, 19, 1, 26, "trim_wall")
d.set(13, 1, 25, "trim_wall")
for x in (14, 18):
    d.set(x, -2, 26, "lamp")
d.set(20, -6, 27, "loom[facing=north]")
d.set(19, -6, 27, "white_wool"); d.set(18, -6, 27, "magenta_wool"); d.set(18, -5, 27, "purple_wool")
d.box(12, -6, 27, 12, -5, 27, "wood_log[axis=x]")
d.box(13, -6, 27, 14, -6, 27, "wood_log[axis=x]")
d.loot(17, -6, 27, "workshop", "north")
for x in (12, 13, 14):
    d.set(x, -3, 27, "iron_chain[axis=x]")
for x in (18, 19):
    d.set(x, -4, 23, "cobweb")
d.set(19, -5, 23, "cobweb")

# ---- A hatch in each pier, and rungs down to the back of the tusk, for whoever looks after the stone
for side in (0, 1):
    best = None
    for z in range(15, 20):
        for x in range(C):
            if deck.get((x, z)) == "pier" and pier(x, z) < 1.4 and d.get(x, 1, z) is None:
                ys = [y for y in range(-14, -2) if d.get(S - 1 - x if side else x, y, z)]
                if ys and max(ys) < -4 and (best is None or max(ys) < best[1]):
                    best = (x, max(ys), z)
    x, low, z = best
    x = S - 1 - x if side else x
    for y in range(low + 1, 1):
        d.set(x, y, z, "ladder[facing=south]")
        if y < 0 and not d.get(x, y, z - 1):
            d.set(x, y, z - 1, "accent")
    d.set(x, 1, z, "wood_trapdoor[facing=south,half=bottom,open=true]")

# Three who stayed behind
d.life(15, -2, 10, "shulker")
d.life(29, 8, 30, "shulker")
d.life(7, 24, 25, "shulker")
d.save()
