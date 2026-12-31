"""The memory of the city. A slim stem that opens storey by storey, and a small tower beside it that has no door to the street.

  Stem     a stair around a column of books
  15       the register: desks as high as ours
  21       the maps, on the floor
  28       what they brought from the sea
  34       a terrace, and a room without a window
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from works_kit import *

S, M = 25, 9
d = Design("archive_tower", "Archive tower", type="great", size=S, entrance=M, world="end")
SHELF = lambda facing, full=.7: (lambda x, y, z: books(d, facing, full))
FACES = frames(d, M, M)
SOUTH, WEST, NORTH, EAST = FACES
GLASS, PINK = "purple_stained_glass", "magenta_stained_glass"
F1, F2, F3, TOP = 15, 21, 28, 34

# ---------------------------------------------------------------------------- The ground
for x in range(S):
    for z in range(S):
        d.set(x, 0, z, "grass")
d.box(7, 0, 15, 11, 0, 24, "paving")
for z in range(15, 25):
    for x in (7, 11):
        d.set(x, 0, z, "paving_2")
d.box(2, 0, 2, 16, 0, 16, "paving")
d.box(3, 0, 3, 15, 0, 15, "paving_2")
d.box(4, 0, 4, 14, 0, 14, "floor")

# ---------------------------------------------------------------------------- The foot: battered walls, four fins, and a skirt of roof up to the stem
for f in FACES:
    f.box(-5, 1, 5, 5, 4, 5, "wall")
    f.box(-5, 1, 5, 5, 1, 5, "foundation")
    f.box(-5, 5, 5, 5, 5, 5, "trim")
    for a in range(-6, 7):
        f.set(a, 5, 6, stairs("roof", f.back))
    for a in range(-5, 6):
        f.set(a, 6, 5, stairs("roof", f.back))
    for a in range(-4, 5):
        f.set(a, 7, 4, stairs("roof", f.back))
        f.set(a, 6, 4, "roof")
    if f.side != "south":
        for a in (-2, 2):
            f.box(a, 2, 5, a, 4, 5, GLASS)
            f.set(a, 1, 6, slab("trim", top=True))
            f.set(a, 4, 6, stairs("trim", f.back, top=True))
        f.box(0, 1, 6, 0, 4, 6, "accent")
    # The stem
    f.box(-3, 5, 3, 3, F1 - 1, 3, "wall")
    f.box(-1, 7, 3, 1, F1 - 2, 3, "accent")
    for y in range(8, F1 - 2):
        f.set(0, y, 3, GLASS if y % 2 else PINK)
    # It opens
    for a in range(-4, 5):
        f.set(a, F1 - 2, 4, stairs("trim", f.back, top=True))
        f.set(a, F1 - 1, 4, "trim")
    for a in range(-5, 6):
        f.set(a, F1 - 1, 5, stairs("trim", f.back, top=True))
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = M + sx * 3, M + sz * 3
        d.box(x, 1, z, x, F1 - 1, z, "trim")
        # Fins that lean against the stem
        for out, high in ((4, 8), (5, 5), (6, 3)):
            px, pz = M + sx * out, M + sz * out
            d.box(px, 1, pz, px, high, pz, "trim")
            d.set(px, high + 1, pz, slab("trim") if out < 6 else "end_rod[facing=up]")
        for px, pz in ((M + sx * 6, M + sz * 5), (M + sx * 5, M + sz * 6)):
            d.box(px, 1, pz, px, 2, pz, "trim")
            d.set(px, 3, pz, slab("trim"))
# Between the four columns below the stem people walk through
for f in FACES:
    f.clear(-2, 1, 3, 2, 4, 3)
    for a, side in ((-2, f.left), (2, f.right)):
        f.set(a, 4, 3, stairs("trim", side, top=True))
d.box(4, 5, 4, 14, 5, 14, lambda x, y, z: "wood" if d.get(x, y, z) is None and max(abs(x - M), abs(z - M)) > 3 else None)

# The door, three high, with a hood
SOUTH.clear(-1, 1, 5, 1, 4, 6)
SOUTH.box(-2, 1, 6, -2, 4, 6, "trim")
SOUTH.box(2, 1, 6, 2, 4, 6, "trim")
SOUTH.box(-2, 5, 6, 2, 5, 6, "trim")
SOUTH.box(-2, 5, 7, 2, 5, 7, stairs("roof", "north"))
SOUTH.set(-2, 6, 7, "roof")
SOUTH.set(2, 6, 7, "roof")
SOUTH.set(-1, 4, 5, stairs("trim", "west", top=True))
SOUTH.set(1, 4, 5, stairs("trim", "east", top=True))
SOUTH.set(0, 5, 5, "lamp")

# ---------------------------------------------------------------------------- A stair around a column of books
RING = [(2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1)]
STEPS = F1 * 2
for y in range(1, F1):
    for f in FACES:
        for a in (-1, 0, 1):
            f.set(a, y, 1, books(d, f.side) if a or y % 4 != 2 else "lamp")
    d.set(M, y, M, "lamp" if y % 4 == 2 else "wood")


# ---------------------------------------------------------------------------- Three storeys, each wider than the last
def storey(half, floor, roof):
    """A room with its floor on layer `floor`. The walls carry columns outside, which carry the edge of the next storey."""
    d.box(M - half, floor, M - half, M + half, floor, M + half, "floor")
    eave(d, M, M, half + 1, floor)
    for f in FACES:
        f.box(-half, floor, half, half, floor, half, "trim")
        f.box(-half, floor + 1, half, half, roof - 1, half, "wall")
        f.box(-half, floor + 1, half, half, floor + 1, half, "accent")
        f.box(-half, roof - 1, half, half, roof - 1, half, "trim")
        for a in (-half, half):
            f.box(a, floor + 1, half, a, roof - 1, half, "accent")


def rose(f, a, y, half, radius=2):
    """A round window in a deep frame."""
    for da in range(-radius - 1, radius + 2):
        for dy in range(-radius - 1, radius + 2):
            r = math.hypot(da, dy)
            if r <= radius + .4:
                f.set(a + da, y + dy, half, "trim" if radius > 1 and da and dy and abs(da) == abs(dy) and r > 2 else PINK if (.5 < r < 1.5) == (radius > 1) else GLASS)
    f.box(a - 1, y - radius - 1, half + 1, a + 1, y - radius - 1, half + 1, stairs("trim", f.back, top=True)) if f.get(a, y - radius - 1, half + 1) is None else None
    f.box(a - 1, y + radius + 1, half + 1, a + 1, y + radius + 1, half + 1, stairs("trim", f.back, top=True))


def lancet(f, a, y1, y2, half):
    f.box(a, y1, half, a, y2, half, GLASS)
    f.set(a, y2, half, PINK)


def column(f, a, y1, y2, out):
    f.box(a, y1, out, a, y2, out, "trim_wall")
    f.set(a, y1, out, "trim")
    f.set(a, y2, out, stairs("trim", f.back, top=True))


# The wider storeys grow out over brackets
for half, y in ((6, F2 - 1), (8, F3 - 1)):
    for f in FACES:
        for a in range(-half, half + 1):
            f.set(a, y, half, stairs("trim", f.back, top=True))
for f in FACES:
    for a in range(-7, 8):
        f.set(a, F3 - 1, 7, "trim")
        f.set(a, F3 - 2, 7, stairs("trim", f.back, top=True))
storey(5, F1, F2)
storey(6, F2, F3)
storey(8, F3, TOP)
for f in FACES:
    for a in (-4, 4):
        lancet(f, a, F1 + 2, F1 + 5, 5) if abs(a) < 5 else None
    rose(f, 0, F1 + 4, 5, 1)
    for a in (-2, 2):
        column(f, a, F1 + 1, F2 - 2, 6)
    rose(f, 0, F2 + 3, 6)
    for a in (-4, 4):
        column(f, a, F2 + 1, F3 - 3, 7)
    rose(f, 0, F3 + 3, 8)
    for a in (-5, 5):
        lancet(f, a, F3 + 2, F3 + 5, 8)
        f.set(a, F3 + 1, 9, stairs("trim", f.back, top=True))
    for a in (-7, -3, 3, 7):
        column(f, a, F3 + 1, TOP - 1, 9) if abs(a) < 7 else None

# ---------------------------------------------------------------------------- The terrace, and the room without a window
d.box(M - 8, TOP, M - 8, M + 8, TOP, M + 8, "paving")
eave(d, M, M, 9, TOP, lift=3)
for f in FACES:
    f.box(-8, TOP, 8, 8, TOP, 8, "trim")
    for a in range(-6, 7):
        f.set(a, TOP + 1, 9, "trim_wall" if a % 3 else "trim")
        if a % 3 == 0:
            f.set(a, TOP + 2, 9, slab("trim"))
    f.box(-5, TOP + 1, 5, 5, TOP + 6, 5, "accent")
    f.box(-5, TOP + 1, 5, 5, TOP + 1, 5, "foundation")
    for a in (-5, 5):
        f.box(a, TOP + 1, 5, a, TOP + 6, 5, "trim")
    # Windows that were walled up when it was built
    for a in (-2, 2):
        for da in (-1, 0, 1):
            for y in range(TOP + 2, TOP + 6):
                f.set(a + da, y, 5, "wall" if da or y in (TOP + 2, TOP + 5) else "obsidian")
        f.box(a - 1, TOP + 6, 5, a + 1, TOP + 6, 5, "trim")
    f.box(0, TOP + 1, 6, 0, TOP + 5, 6, "trim_wall")
    f.set(0, TOP + 6, 6, stairs("trim", f.back, top=True))
eave(d, M, M, 6, TOP + 7)
d.box(M - 5, TOP + 7, M - 5, M + 5, TOP + 7, M + 5, "black_concrete")
for half, y in ((5, TOP + 8), (3, TOP + 9)):
    for h in (half, half - 1):
        for f in FACES:
            f.box(-h, y, h, h, y, h, stairs("roof", f.back) if h == half else "roof")
for f in FACES:
    f.box(-1, TOP + 10, 1, 1, TOP + 10, 1, stairs("roof", f.back))
d.box(M - 2, TOP + 9, M - 2, M + 2, TOP + 9, M + 2, "roof")
d.set(M, TOP + 10, M, "roof")

# ---------------------------------------------------------------------------- The small tower. Its foot has no door
T = 20
def disc(y1, y2, r2, block, r1=-1., cx=T, cz=T):
    for x in range(S):
        for z in range(S):
            if r1 < math.hypot(x - cx, z - cz) <= r2:
                d.box(x, y1, z, x, y2, z, block)


HEAD, CELLAR = 12, -5
SPIN = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)]
turn_of = lambda x, z: math.degrees(math.atan2(z - T, x - T)) % 360
disc(0, 0, 4.5, "paving_2")
disc(1, HEAD - 1, 2.3, lambda x, y, z: "accent" if min(abs(x - T), abs(z - T)) == 0 else "wall", 1.5)
disc(1, 1, 3.7, "foundation", 2.3)
disc(2, 3, 3.3, "trim", 2.3)
disc(4, 4, 3.2, slab("trim"), 2.3)
for y in (6, 7):
    for x, z in ((T, T + 2), (T + 2, T)):
        d.set(x, y, z, GLASS)
disc(HEAD - 2, HEAD - 2, 3.3, slab("trim", top=True), 2.3)
disc(HEAD - 1, HEAD - 1, 3.7, "trim", 2.3)
disc(HEAD - 1, HEAD - 1, 4.3, slab("trim", top=True), 3.7)
disc(HEAD, HEAD, 4.3, "roof", 3.7)
disc(HEAD, HEAD, 3.7, "floor")
disc(HEAD + 1, HEAD + 5, 3.7, "wall", 2.9)
disc(HEAD + 6, HEAD + 6, 4.3, "trim")
disc(HEAD + 7, HEAD + 7, 4.3, "roof")
for x, z in ((T - 4, T), (T + 4, T), (T, T - 4), (T, T + 4)):
    for sx, sz in ((x, z),):
        d.set(sx, HEAD + 8, sz, slab("roof"))
for y in range(HEAD + 8, HEAD + 17):
    r = 3.4 * (1 - (y - HEAD - 8) / 9) ** 1.35 + .3
    disc(y, y, r, "roof")
d.set(T, HEAD + 17, T, "trim_wall")
d.box(T, HEAD + 18, T, T, HEAD + 19, T, "end_rod[facing=up]")
# Its windows
for x, z, side in ((T + 3, T, "east"), (T, T + 3, "south"), (T - 3, T, "west")):
    f = Frame(d, T, T, side)
    for a in (-1, 0, 1):
        f.box(a, HEAD + 2, 3, a, HEAD + 4, 3, GLASS if a else PINK)
    f.set(0, HEAD + 5, 3, GLASS)
    f.box(-1, HEAD + 1, 4, 1, HEAD + 1, 4, stairs("trim", f.back, top=True))
# The stair inside
for y in range(CELLAR + 1, HEAD + 1):
    d.set(T, y, T, "trim" if y % 4 != 3 else "lamp")

# ---------------------------------------------------------------------------- The flying stair between them
EAST.clear(-1, F1 + 1, 5, 1, F1 + 6, 6)
EAST.box(-1, F1 + 1, 5, 1, F2 - 1, 5, "trim")
EAST.clear(0, F1 + 1, 5, 0, F1 + 3, 5)
for a in (-1, 1):
    EAST.set(a, F1 + 4, 6, stairs("trim", "west", top=True))
EAST.set(0, F1 + 4, 6, "lamp")
EAST.set(0, F1 + 5, 6, stairs("roof", "west"))
d.box(15, F1, 8, 21, F1, 10, "paving")
d.box(19, F1, 8, 21, F1, 11, "paving")


def edge(x, y, z, side):
    """The parapet, on brackets."""
    d.set(x, y, z, stairs("trim", opposite(side), top=True))
    d.set(x, y + 1, z, "trim_wall")


for x in range(16, 23):
    edge(x, F1, 7, "north")
    if x < 19:
        edge(x, F1, 11, "south")
for z in range(8, 12):
    edge(22, F1, z, "east")
edge(18, F1, 11, "west")
for i, z in enumerate(range(12, 15)):
    y = F1 - i
    d.box(19, y, z, 21, y, z, stairs("trim", "north"))
    d.box(19, y - 1, z, 21, y - 1, z, "trim")
    for x, side in ((18, "west"), (22, "east")):
        edge(x, y, z, side)
        d.set(x, y + 1, z, "trim")
        d.set(x, y + 2, z, slab("trim"))
d.box(19, HEAD, 15, 21, HEAD, 16, "paving")
edge(18, HEAD, 15, "west")
edge(22, HEAD, 15, "east")
# It rests on one thin leg, and springs from both towers
for x, y in ((16, F1 - 1), (17, F1 - 1), (16, F1 - 2)):
    d.box(x, y, 8, x, y, 10, stairs("trim", "west", top=True) if (x, y) != (16, F1 - 1) else "trim")
d.box(20, 1, 9, 20, F1 - 4, 9, "trim_wall")
d.set(20, 1, 9, "trim")
for y, r in ((F1 - 3, 0), (F1 - 2, 1), (F1 - 1, 2)):
    f4 = frames(d, 20, 9)
    d.box(20 - r, y, 9 - r, 20 + r, y, 9 + r, "trim")
    if r:
        for f in f4:
            f.box(-r, y, r, r, y, r, stairs("trim", f.back, top=True))
d.box(19, HEAD - 1, 15, 21, HEAD - 1, 15, stairs("trim", "south", top=True))
for x, z in ((18, 7), (22, 7)):
    d.set(x, F1 + 1, z, "trim")
    d.set(x, F1 + 2, z, "lamp")
    d.set(x, F1 + 3, z, slab("roof"))
# The door of the small tower
d.box(19, HEAD + 1, 17, 21, HEAD + 5, 17, "trim")
d.clear(20, HEAD + 1, 17, 20, HEAD + 3, 17)
d.clear(19, HEAD + 1, 16, 21, HEAD + 4, 16)
d.set(20, HEAD + 4, 16, "lamp")
d.set(20, HEAD + 5, 16, stairs("roof", "south"))

# ---------------------------------------------------------------------------- Stairs, now that all floors are there
for j in range(STEPS + 1):
    dx, dz = RING[(j - STEPS) % 16]
    y = (j + 1) // 2
    for up in range(1, 4):
        if y + up <= F1 + 3:
            d.clear(M + dx, y + up, M + dz, M + dx, y + up, M + dz)
    d.set(M + dx, y, M + dz, "trim" if j % 2 == 0 else slab("trim"))
DEPTH = HEAD - CELLAR
disc(CELLAR, CELLAR, 4.5, "foundation")
disc(CELLAR, 0, 4.5, "foundation", 3.7)
disc(CELLAR + 1, -1, 3.7, "air")
d.box(T, CELLAR + 1, T, T, 0, T, lambda x, y, z: "trim" if y % 4 != 3 else "lamp")
for j in range(DEPTH * 2 + 1):
    dx, dz = SPIN[(j - DEPTH * 2 + 4) % 8]
    y = CELLAR + (j + 1) // 2
    for up in range(1, 4):
        if y + up <= HEAD:
            d.set(T + dx, y + up, T + dz, "air") if y + up <= 0 else d.clear(T + dx, y + up, T + dz, T + dx, y + up, T + dz)
    d.set(T + dx, y, T + dz, "trim" if j % 2 == 0 else slab("trim"))

# ---------------------------------------------------------------------------- Inside
def rail(x, y, z):
    d.set(x, y, z, "trim_wall")


def tall_shelf(f, a1, a2, out, y1, y2, full=.7, bracket=True):
    """Books against a wall, from y1 up to y2, on a row of brackets."""
    f.box(a1, y1, out, a2, y2, out, SHELF(f.back, full))
    if bracket:
        f.box(a1, y1 - 1, out, a2, y1 - 1, out, stairs("wood", f.side, top=True))


def chorus(x, y, z, high):
    d.set(x, y, z, "end_stone")
    for up in range(1, high):
        d.set(x, y + up, z, "chorus_plant[down=true,up=true]")
    d.set(x, y + high, z, "chorus_flower[age=5]")


# ---- The foot: where coats, boots and trunks stayed
for f in FACES:
    f.box(-2, 5, 2, 2, 5, 2, None)
SOUTH.set(3, 1, 4, "trim_wall")
SOUTH.set(3, 2, 4, "carved_pumpkin[facing=west]")
SOUTH.set(-3, 1, 4, "water_cauldron[level=3]")
SOUTH.set(-3, 2, 4, "wood_trapdoor[facing=south,half=bottom,open=false]")
for f, colours in ((WEST, ("purple", "magenta", "black")), (EAST, ("gray", "purple", "pink"))):
    f.box(-1, 1, 4, 1, 4, 4, "wood")
    for i, colour in enumerate(colours):
        f.set(i - 1, 2, 4, f"{colour}_shulker_box[facing={f.back}]")
        f.set(i - 1, 3, 4, "wood_trapdoor[facing=%s,half=top,open=true]" % f.back if i != 1 else "air")
    f.set(0, 1, 4, "air")
NORTH.box(-1, 1, 4, 1, 1, 4, "wood")
NORTH.box(-1, 2, 4, 1, 2, 4, slab("trim"))
NORTH.set(1, 3, 4, None)
d.set(M - 4, 1, M - 4, "gray_shulker_box[facing=up]")
d.set(M + 4, 1, M - 4, "barrel[facing=up]")
for sx in (-1, 1):
    d.set(M + sx * 4, 4, M - 4, "lamp")

# ---- 15, the register. The column of books goes on up to the next floor
for f in FACES:
    f.box(-1, F1, 1, 1, F2 - 1, 1, SHELF(f.side, .85))
d.box(M - 1, F1, M - 1, M + 1, F1, M + 1, "trim")
d.box(M - 1, F1 + 4, M - 1, M + 1, F1 + 4, M + 1, "lamp")
for x in range(7, 12):
    rail(x, F1 + 1, 6)
for z in (6, 7, 8):
    rail(12, F1 + 1, z)
tall_shelf(NORTH, -4, 3, 4, F1 + 1, F1 + 5, bracket=False)
for x in range(8, 13):
    d.set(x, F1 + 1, 13, slab("wood", top=True))
for x in (8, 12):
    d.set(x, F1 + 1, 13, "wood_fence")
    d.set(x, F1 + 2, 13, "light_gray_carpet")
d.set(9, F1 + 2, 13, "white_carpet")
d.set(11, F1 + 2, 13, "white_carpet")
for x in (9, 11):
    d.set(x, F1 + 1, 12, stairs("wood", "north"))
d.loot(13, F1 + 1, 13, "records", "west")
d.set(13, F1 + 1, 6, "purple_shulker_box[facing=up]")
d.flight(5, F1 + 1, 12, "north", F2 - F1, 1, "trim", "trim")

# ---- 21, the maps. Four of them, one beside the other: the sea and the white city; the sea without it; the dark, and one island; many
d.flight(6, F2 + 1, 4, "east", F3 - F2, 2, "trim", "trim")
MAP = ["CCCbBBbb",
       "CWwCBKKb",
       "CwWCbKKB",
       "bCCbbBbb",
       "kkekkkkk",
       "eekkekkk",
       "ktttekEk",
       "kekkkkkk"]
INK = {"C": "cyan_concrete", "W": "white_concrete", "w": "smooth_quartz", "b": "blue_concrete", "B": "blue_terracotta", "K": "gray_concrete", "k": "black_concrete", "e": "end_stone",
       "E": "end_stone", "t": "magenta_terracotta"}
for row, line in enumerate(MAP):
    for col, ink in enumerate(line):
        d.set(7 + col, F2, 7 + row, INK[ink])
d.box(7, F2 - 1, 7, 13, F2 - 1, 13, lambda x, y, z: "wood" if d.get(x, y, z) is None else None)
for z in range(7, 12):
    rail(6, F2 + 1, z)
rail(6, F2 + 1, 12)
rail(5, F2 + 1, 12)
for f in (EAST, SOUTH):
    for a1, a2 in ((-5, -3), (3, 5)):
        tall_shelf(f, a1, a2, 5, F2 + 4, F2 + 6)
tall_shelf(WEST, -3, 3, 5, F2 + 1, F2 + 5, .5, bracket=False)
# A seat on a pole, to see them all at once, and a desk at the height of our chests
d.box(14, F2 + 1, 14, 14, F2 + 2, 14, "wood_beam[axis=y]")
d.set(14, F2 + 3, 14, stairs("wood", "south"))
d.box(13, F2 + 1, 14, 13, F2 + 2, 14, "ladder[facing=west]")
for z in (13, 14):
    d.set(4, F2 + 1, z, "wood")
    d.set(4, F2 + 2, z, slab("trim"))
d.set(5, F2 + 1, 14, "barrel[facing=east]")
d.loot(14, F2 + 1, 6, "records", "west")
for x, z in ((4, 5), (14, 4)):
    d.set(x, F2 + 6, z, "lamp")
d.set(10, F3, 10, "lamp")
d.set(13, F3, 13, "lamp")

# ---- 28, the sea. A shell as big as a room, and smaller things
d.flight(16, F3 + 1, 5, "south", TOP - F3, 2, "trim", "trim")
for x in range(7, 13):
    rail(x, F3 + 1, 6)
    rail(x, F3 + 1, 3)
for z in (3, 4, 5, 6):
    rail(6, F3 + 1, z) if z in (4, 5) else None
d.box(5, F3, 9, 13, F3, 12, "sandstone")
d.walls(5, F3 + 1, 9, 13, F3 + 5, 12, "glass")
for x in (5, 13):
    for z in (9, 12):
        d.box(x, F3 + 1, z, x, F3 + 5, z, "trim")
d.box(6, F3 + 1, 10, 12, F3 + 5, 11, "air")
SHELL = [".OWOW..", "OWOWOW.", "WOWEWWW", "OWOWWWP", ".OWWWPP"]
SHADE = {"W": "white_terracotta", "O": "orange_terracotta", "E": "brown_terracotta", "B": "black_terracotta", "P": "pink_terracotta"}
for row, line in enumerate(SHELL):
    for col, shade in enumerate(line):
        if shade != ".":
            edge_cell = row in (0,) or col in (0, 6)
            d.box(6 + col, F3 + 5 - row, 10, 6 + col, F3 + 5 - row, 10 if edge_cell else 11, SHADE[shade])
d.set(6, TOP, 10, "lamp")
d.set(12, TOP, 11, "lamp")
DRY = "[waterlogged=false]"
THINGS = [("dead_brain_coral_block", "dead_tube_coral_fan" + DRY), ("dead_tube_coral_block", "dead_horn_coral" + DRY), ("bone_block[axis=y]", "turtle_egg[eggs=2,hatch=0]"), ("dead_fire_coral_block", "dead_fire_coral_fan" + DRY),
          ("sponge", None), ("dead_bubble_coral_block", "dead_brain_coral" + DRY), ("smooth_sandstone", "sea_pickle[pickles=3,waterlogged=false]"), ("dead_horn_coral_block", "dead_bubble_coral_fan" + DRY),
          ("sandstone", "turtle_egg[eggs=1,hatch=0]"), ("dead_tube_coral_block", None), ("dried_kelp_block", "dead_bubble_coral" + DRY), ("sand", None)]
things = iter(THINGS)
for f, spans in ((WEST, ((-6, -4), (4, 6))), (SOUTH, ((-6, -4), (4, 6)))):
    for a1, a2 in spans:
        f.box(a1 - 1, F3 + 1, 7, a2 + 1, F3 + 5, 7, "trim")
        f.box(a1, F3 + 2, 7, a2, F3 + 4, 7, "air")
        f.box(a1, F3 + 5, 7, a2, F3 + 5, 7, "lamp")
        for a in range(a1, a2 + 1):
            low, high = next(things)
            f.set(a, F3 + 2, 7, low)
            f.set(a, F3 + 3, 7, high)
        f.box(a1, F3 + 1, 6, a2, F3 + 1, 6, stairs("trim", f.side))
        f.box(a1, F3 + 2, 6, a2, F3 + 4, 6, "glass_pane")
# A desk as high as a man, and its chair
d.box(3, F3 + 1, 3, 3, F3 + 2, 3, "wood_fence")
d.box(5, F3 + 1, 3, 5, F3 + 2, 3, "wood_fence")
d.box(3, F3 + 3, 3, 5, F3 + 3, 3, slab("wood", top=True))
d.set(4, F3 + 4, 3, "white_carpet")
d.set(4, F3 + 1, 5, "wood")
d.set(4, F3 + 2, 5, stairs("wood", "south"))
d.set(14, F3 + 1, 3, "purple_shulker_box[facing=up]")
d.life(13, F3 + 1, 15, "shulker")

# ---- 34, the room without a window. The way in turns twice
NORTH.clear(0, TOP + 1, 6, 0, TOP + 6, 6)
NORTH.clear(0, TOP + 1, 5, 0, TOP + 3, 5)
NORTH.set(-1, TOP + 1, 6, "trim_wall")
NORTH.set(1, TOP + 1, 6, "trim_wall")
NORTH.box(-1, TOP + 4, 6, 1, TOP + 4, 6, stairs("trim", "south", top=True))
DARK = "black_concrete"
FLOOR = TOP + 1
d.box(5, TOP, 5, 13, TOP, 13, "paving")
d.walls(5, FLOOR, 5, 13, TOP + 6, 13, DARK)
d.box(6, FLOOR, 6, 12, FLOOR, 12, DARK)
d.box(6, FLOOR, 6, 12, TOP + 6, 6, DARK)
d.clear(5, FLOOR + 1, 5, 9, FLOOR + 3, 5)
d.clear(5, FLOOR + 1, 6, 6, FLOOR + 3, 6)
d.clear(5, FLOOR + 1, 7, 5, FLOOR + 3, 7)
NORTH.clear(0, TOP + 1, 5, 0, TOP + 4, 5)
NORTH.set(0, TOP + 1, 5, stairs("trim", "south"))
NORTH.set(0, TOP + 4, 6, None)
FACE = {"K": "black_terracotta", "B": "brown_terracotta", "W": "white_terracotta", "E": "light_blue_terracotta", "R": "red_terracotta", "O": "pink_terracotta", "G": "gray_terracotta", "L": "light_gray_terracotta",
        "V": "purple_terracotta", "P": "purple_concrete", "M": "magenta_concrete"}
FACES_DRAWN = [["KBBK", "EWWE", "WOOW", "KRRK"],
               ["KBBK", "EWWE", "WWOW", "KRWK"],
               ["KKBK", "VLWV", "VLLL", "KLRK"],
               ["KBKK", "PLGP", "VGLV", "KGLK"],
               ["KKKK", "PGGP", "MGKM", "PKGP"],
               ["PKKP", "MKKM", "MKKM", "PKKP"]]


def drawn(n, put):
    for row, line in enumerate(FACES_DRAWN[n]):
        for col, colour in enumerate(line):
            put(col, row, FACE[colour])


drawn(0, lambda c, r, b: d.set(5, TOP + 6 - r, 11 - c, b))
drawn(1, lambda c, r, b: d.set(11 - c, TOP + 6 - r, 13, b))
drawn(2, lambda c, r, b: d.set(13, TOP + 6 - r, 8 + c, b))
drawn(3, lambda c, r, b: d.set(8 + c, TOP + 6 - r, 6, b))
drawn(5, lambda c, r, b: d.set(8 + c, TOP + 7, 8 + r, b))
# This one was never finished: two of its stones still stand beside it
drawn(4, lambda c, r, b: d.set(8 + c, FLOOR, 8 + r, b) if (c, r) not in ((3, 3), (2, 3)) else None)
d.set(12, FLOOR, 12, "lamp")
d.set(6, FLOOR, 12, "lamp")
d.set(12, FLOOR + 1, 11, "purple_terracotta")
d.set(12, FLOOR + 1, 10, slab("wood"))
d.loot(12, FLOOR + 1, 7, "hall", "west")

# ---- The small tower: one person's room, and what lies under it
for x, z in ((18, 21), (18, 22), (19, 22)):
    d.box(x, HEAD + 1, z, x, HEAD + 5, z, SHELF("east" if x == 18 else "north"))
d.set(22, HEAD + 1, 22, "wood")
d.set(22, HEAD + 2, 22, slab("trim"))
d.set(22, HEAD + 1, 18, "magenta_shulker_box[facing=up]")
d.set(18, HEAD + 5, 18, "lamp")
d.set(22, HEAD + 5, 22, "lamp")
d.loot(18, HEAD + 1, 18, "home", "east")
for x, z, side in ((T, T + 4, "north"), (T + 4, T, "west"), (T - 4, T, "east")):
    for y in (CELLAR + 1, CELLAR + 2, CELLAR + 3):
        d.set(x, y, z, books(d, side, .15))
for a in (-1, 1):
    for y in (CELLAR + 1, CELLAR + 2, CELLAR + 3):
        d.set(T + a, y, T + 4, books(d, "north", .15))
d.loot(T + 2, CELLAR + 1, T + 2, "vault", "north")
# One block of earth, and what still stands on it
d.set(T, CELLAR + 1, T - 4, "trim")
d.set(T, CELLAR + 2, T - 4, "grass_block")
d.set(T, CELLAR + 3, T - 4, "poppy")
d.set(T, CELLAR + 4, T - 4, "lamp")
d.box(T, CELLAR + 2, T - 3, T, CELLAR + 3, T - 3, "glass")
d.set(T, CELLAR + 1, T - 3, "trim")
d.life(T - 2, CELLAR + 1, T - 2, "shulker")

# ---------------------------------------------------------------------------- Outside
# A hoist for books, below the widest storey
d.box(1, 7, M + 3, 1, F3 - 2, M + 3, "iron_chain[axis=y]")
d.set(1, F3 - 1, M + 3, "trim")
d.set(1, 6, M + 3, "barrel[facing=up]")
d.set(1, 5, M + 3, "purple_shulker_box[facing=down]")
# Rings around a needle. One of the three was never put back
for x in range(17, 24):
    for z in range(1, 8):
        r = math.hypot(x - 20, z - 4)
        if r <= 3.4:
            d.set(x, 0, z, "paving_2" if r > 2.4 else "trim")
        if 2.4 < r <= 3.4:
            d.set(x, 4, z, "roof")
d.box(20, 1, 4, 20, 9, 4, "trim_wall")
d.set(20, 1, 4, "trim")
d.set(20, 10, 4, "end_rod[facing=up]")
for f in frames(d, 20, 4):
    axis = "z" if f.side in ("north", "south") else "x"
    f.box(0, 4, 1, 0, 4, 2, f"iron_chain[axis={axis}]")
    f.set(0, 7, 1, f"iron_chain[axis={axis}]")
    if f.side != "north":
        f.set(0, 9, 1, slab("roof"))
        f.set(1, 9, 1, slab("roof"))
for x, z, high in ((2, 20, 4), (4, 21, 3), (3, 23, 5)):
    chorus(x, 1, z, high)
d.walls(1, 1, 19, 5, 1, 24, slab("trim"))
d.box(6, 1, 18, 6, 1, 18, "trim")
for z in (18, 23):
    for x in (7, 11):
        d.set(x, 1, z, "trim")
        d.set(x, 2, z, "trim_wall")
        d.set(x, 3, z, "lamp")
        d.set(x, 4, z, slab("roof"))

d.save()
