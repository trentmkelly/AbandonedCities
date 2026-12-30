"""The Registry of Souls: a filing cabinet as large as a castle, with a spike on top for the forms that were refused.

  South    a porch of three giant trays; the ticket hall with its benches and nine windows, of which one is open;
           above it the pool of clerks
  Middle   the archive, 36 layers of shelves round a void: catwalks, stairs that wind up its four sides, and the index
           hanging in the middle on four chains
  West     complaints, the sorting of names, and where the clerks sleep
  East     canteen, rejections, a meeting that has not ended; behind them the furnace that rejected forms fall into
  Top      the Registrar, who can see everybody through the hole in his floor
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, ORDER, opposite, slab, stairs

d = Design("soul_registry", "Registry of Souls", world="nether")
S = d.size
E = S - 1
CHAIN = "iron_chain[axis=y]"
PAPER = "smooth_quartz"
RED, BLACK, GILT = "red_nether_bricks", "polished_blackstone", "gilded_blackstone"
GRATE = "waxed_exposed_copper_trapdoor[facing=north,half=top,open=false]"
LEVELS = (0, 6, 12, 18, 24, 30)


# ------------------------------------------------------------------------------------------------ Tools

class Face:
    """One side of a building, drawn as if from the street: a runs along the wall, y up, and out towards the viewer."""

    def __init__(self, side, plane):
        self.side, self.plane = side, plane
        self.back = opposite(side)
        self.less, self.more = ("west", "east") if side in ("north", "south") else ("north", "south")
        self.axis = "x" if side in ("north", "south") else "z"

    def at(self, a, out):
        dx, dz = SIDES[self.side]
        return (a, self.plane + dz * out) if dz else (self.plane + dx * out, a)

    def box(self, a1, y1, o1, a2, y2, o2, block):
        x1, z1 = self.at(a1, o1)
        x2, z2 = self.at(a2, o2)
        d.box(x1, y1, z1, x2, y2, z2, block)

    def clear(self, a1, y1, o1, a2, y2, o2):
        x1, z1 = self.at(a1, o1)
        x2, z2 = self.at(a2, o2)
        d.clear(x1, y1, z1, x2, y2, z2)

    def set(self, a, y, o, block):
        x, z = self.at(a, o)
        d.set(x, y, z, block)


def spike(x, y, z, height=4):
    d.box(x, y, z, x, y + height - 3, z, "trim")
    d.box(x, y + height - 2, z, x, y + height - 1, z, "trim_wall")
    d.set(x, y + height, z, "lightning_rod[facing=up]")


def chair(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(x1, z1, x2, z2, y, material="wood"):
    d.box(x1, y, z1, x2, y, z2, slab(material, top=True))


def counter(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def lamp(x, y, z, block="redstone_lamp", drop=0):
    if drop:
        d.box(x, y - drop + 1, z, x, y, z, CHAIN)
    d.set(x, y - drop, z, block + ("[hanging=true]" if "lantern" in block else ""))


def candles(x, y, z, colour="white", n=3):
    d.set(x, y, z, f"{colour}_candle[candles={n},lit=true]")


def panel(x1, z1, x2, z2, y, low, high, tall=5):
    """Tiles on inner walls, which otherwise show the bare stone of the city."""
    for up in range(tall):
        d.box(x1, y + up, z1, x2, y + up, z2, lambda a, b, c: (low if up == 0 else high) if d.get(a, b, c) in ("wall", "accent") else None)


def papers(x, y, z, n=0):
    """A pile of forms, not quite straight."""
    d.set(x, y, z, (PAPER, "calcite", slab(PAPER), slab("quartz"))[n % 4])


# ------------------------------------------------------------------------------------------------ Masses

d.box(0, 0, 0, E, 0, E, "paving")
d.box(4, 0, 8, 43, 0, 40, "foundation")
d.box(14, 0, 6, 33, 0, 25, "foundation")
for x1, z1, x2, z2 in ((4, 25, 43, 40), (4, 8, 14, 25), (33, 12, 43, 25)):
    d.walls(x1, 1, z1, x2, 18, z2, "wall")
    d.box(x1, 18, z1, x2, 18, z2, "flat_roof")
    for y in (12,) if z1 == 25 else (6, 12):
        d.box(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "floor")
    d.walls(x1, 1, z1, x2, 1, z2, "foundation")
d.walls(14, 1, 6, 33, 41, 25, "wall")
d.box(14, 36, 6, 33, 36, 25, "floor")
d.box(14, 42, 6, 33, 42, 25, "flat_roof")

SOUTH, NORTH, WEST, EAST = Face("south", 40), Face("north", 8), Face("west", 4), Face("east", 43)

# ---- The outer walls of the lower building: pigeonholes, three rows of them, between piers with thorns
def pigeonholes(face, a1, a2, skip=()):
    face.box(a1, 1, 1, a2, 1, 1, stairs("trim", face.back))
    count = round((a2 - a1) / 5)
    edges = [round(a1 + (a2 - a1) * i / count) for i in range(count + 1)]
    for a in edges:
        face.box(a, 1, 1, a, 17, 1, "trim")
        face.box(a, 1, 2, a, 3, 2, "foundation")
        face.set(a, 4, 2, stairs("trim", face.back))
        x, z = face.at(a, 1)
        spike(x, 18, z, 6)
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        if i in skip:
            continue
        for row, (y1, y2) in enumerate(((2, 4), (8, 10), (14, 16))):
            face.box(a + 1, y1 - 1, 1, b - 1, y1 - 1, 1, stairs("trim", face.back, top=True))
            face.box(a + 1, y2 + 1, 1, b - 1, y2 + 1, 1, stairs("trim", face.back, top=True))
            face.box(a + 1, y1, 0, b - 1, y2, 0, "accent")
            kind = (i * 5 + row * 3) % 7
            if kind in (1, 5):                                    # Shut: a small drawer with its handle
                face.box(a + 2, y1 + 1, 1, b - 2, y1 + 1, 1, f"iron_chain[axis={face.axis}]")
                face.box(a + 2, y2, 0, b - 2, y2, 0, PAPER)
            else:                                                 # Open: a deep window, some with a parcel on the sill
                face.box(a + 2, y1, 0, b - 2, y2, 0, "iron_bars" if row == 0 else "red_stained_glass_pane")
                if kind == 3 and row:
                    face.set(a + 1, y1, 1, "barrel[facing=up]")
    for a in range(a1, a2 + 1):
        if a not in edges:
            face.set(a, 18, 1, stairs("trim", face.back, top=True))
            face.set(a, 19, 0, "trim_wall" if (a - a1) % 2 else slab("trim"))


pigeonholes(SOUTH, 4, 17)
pigeonholes(SOUTH, 30, 43)
pigeonholes(WEST, 8, 40)
pigeonholes(EAST, 12, 40)
pigeonholes(NORTH, 4, 13)


# ---- The tower: a cabinet with drawers on all four sides, not all of them shut
def drawer(face, a1, a2, y1, y2, pull):
    middle = (a1 + a2) // 2
    front = 0 if pull == 0 else pull
    face.box(a1, y1, 0, a2, y2, 0, "accent" if pull == 0 else BLACK)
    if pull:
        face.box(a1, y1, 1, a2, y1, pull - 1, "wood")
        face.box(a1, y1, 1, a1, y2 - 1, pull - 1, "wood")
        face.box(a2, y1, 1, a2, y2 - 1, pull - 1, "wood")
        face.box(a1, y1, pull, a2, y2, pull, "accent")
        for a in range(a1 + 1, a2):
            for o in range(1, pull):
                k = (a * 3 + o * 5 + y1) % 5
                face.box(a, y1 + 1, o, a, y2 - 2 + k % 2, o, PAPER if k % 2 else "calcite")
                if k > 2 and o < pull - 1 or o == 1:
                    face.box(a, y2 - 1, o, a, y2 + (k == 3), o, PAPER if k == 3 else slab(PAPER))
    # A label in its holder, and a handle
    face.box(middle - 1, y2 - 1, front, middle + 1 + (a2 - a1) % 2, y2 - 1, front, PAPER)
    face.box(middle - 1, y1 + 1, front + 1, middle + 1 + (a2 - a1) % 2, y1 + 1, front + 1, f"polished_basalt[axis={face.axis}]" if y1 % 2 else stairs("trim", face.back, top=True))


PULLS = {"south": {(0, 4): 3, (2, 4): 2, (1, 5): 5, (2, 5): 3},
         "north": {(0, 1): 2, (1, 2): 4, (2, 3): 3, (0, 4): 4, (1, 5): 2, (2, 5): 4, (0, 6): 2, (1, 7): 4},
         "west": {(2, 4): 3, (0, 5): 4, (1, 6): 4, (2, 7): 3, (0, 7): 2},
         "east": {(2, 4): 3, (1, 5): 3, (2, 6): 4, (1, 7): 4}}
TOWER = {"south": Face("south", 25), "north": Face("north", 6), "west": Face("west", 14), "east": Face("east", 33)}
for side, face in TOWER.items():
    start = 14 if side in ("north", "south") else 6
    posts = [start, start + 6, start + 13, start + 19]
    first = 0 if side == "north" else 4
    for column, (a, b) in enumerate(zip(posts, posts[1:])):
        for row in range(first, 8):
            drawer(face, a + 1, b - 1, row * 5 + 1, row * 5 + 4, PULLS[side].get((column, row), 0))
    for a in posts:
        face.box(a, 1 if side == "north" else 19, 1, a, 41, 1, "trim")
    for row in range(first, 9):
        y = row * 5
        if y >= (1 if side == "north" else 19):
            for a in range(start, start + 20):
                x, z = face.at(a, 1)
                if d.get(x, y, z) is None:
                    d.set(x, y, z, stairs("trim", face.back, top=True))
    # The cornice, with claws
    face.box(start - 1, 41, 1, start + 20, 41, 1, "trim")
    face.box(start - 1, 42, 1, start + 20, 42, 1, "trim")
    face.box(start - 2, 42, 2, start + 21, 42, 2, stairs("trim", face.back, top=True))
    for i, a in enumerate(posts):
        face.box(a, 38, 2, a, 41, 2, "trim")
        face.set(a, 37, 2, stairs("trim", face.back, top=True))
        face.set(a, 43, 1, "trim")
        face.set(a, 43, 2, stairs("trim", face.back))
        x, z = face.at(a, 1)
        spike(x, 44, z, 5 if 0 < i < 3 else 6)
    for a in range(start, start + 20):
        if a not in posts:
            face.set(a, 43, 1, "trim_wall")

# ---- On top: refused forms, on a spike as thick as a tree
d.box(16, 43, 9, 31, 43, 22, "calcite")
for i, (x1, z1, x2, z2) in enumerate(((17, 9, 30, 21), (16, 11, 29, 22), (18, 10, 31, 22), (17, 8, 29, 20), (19, 10, 31, 23), (17, 11, 28, 22),
                                      (18, 9, 30, 20), (19, 12, 31, 22), (17, 10, 28, 19), (20, 11, 30, 21))):
    y = 44 + i // 2                                                       # Two sheets to a layer, none of them straight
    d.box(x1, y, z1, x2, y, z2, lambda x, yy, z, i=i: slab(PAPER, top=i % 2 == 1) if d.get(x, yy, z) is None else (PAPER if (x + z) % 9 else "calcite"))
for x1, z1, x2, z2, y in ((18, 13, 27, 21, 51),):    # and one that stuck higher up, askew
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not ((x in (x1, x1 + 1) and z == z1) or (x == x2 and z >= z2 - 1)):
                d.set(x, y, z, slab(PAPER, top=x + z > (x1 + x2 + z1 + z2) // 2))
d.box(23, 43, 18, 24, 57, 19, "polished_basalt[axis=y]")
d.box(23, 58, 18, 23, 59, 18, "polished_basalt[axis=y]")
d.set(23, 60, 18, "trim_wall")
d.set(23, 61, 18, "lightning_rod[facing=up]")
d.box(20, 49, 11, 23, 49, 14, slab("red_nether_brick"))                  # The stamp: REFUSED

# ------------------------------------------------------------------------------------------------ The furnace and its chimney

d.box(35, 0, 3, 43, 0, 11, "foundation")
d.walls(35, 1, 3, 43, 23, 11, "foundation")
for x, z in ((35, 3), (43, 3), (43, 11)):
    d.box(x, 1, z, x, 24, z, "trim")
for z in (3, 11):
    for i, x in enumerate((35, 43)):
        d.box(x + (1 if i else -1), 1, z, x + (1 if i else -1), 8, z, "trim") if (x, z) != (35, 11) else None
        d.set(x + (1 if i else -1), 9, z, stairs("trim", "west" if i else "east")) if (x, z) != (35, 11) else None
for y in (12, 18):
    d.box(35, y, 3, 43, y, 3, "trim")
    d.box(43, y, 3, 43, y, 11, "trim")
    d.box(35, y, 2, 43, y, 2, stairs("trim", "south", top=True))
    d.box(44, y, 3, 44, y, 11, stairs("trim", "west", top=True))
for i in range(4):                                                        # Shoulders
    a = 35 + i
    y = 24 + i
    d.box(a, y, 3 + i, 78 - a, y, 11 - i, "roof")
    for x in range(a, 79 - a):
        d.set(x, y, 3 + i, stairs("roof", "south"))
        d.set(x, y, 11 - i, stairs("roof", "north"))
    for z in range(4 + i, 11 - i):
        d.set(a, y, z, stairs("roof", "east"))
        d.set(78 - a, y, z, stairs("roof", "west"))
d.walls(37, 26, 5, 41, 40, 9, "accent")
for x, z in ((37, 5), (41, 5), (37, 9), (41, 9)):
    d.box(x, 26, z, x, 41, z, "trim")
    spike(x, 41, z, 5)
for y in (30, 35, 40):
    d.walls(37, y, 5, 41, y, 9, "trim")
for side, plane, a in (("north", 5, 39), ("south", 9, 39), ("west", 37, 7), ("east", 41, 7)):
    f = Face(side, plane)
    f.box(a, 37, 0, a, 38, 0, "shroomlight")
    f.box(a - 1, 41, 0, a + 1, 41, 0, stairs("trim", f.back))
    f.box(a - 1, 40, 1, a + 1, 40, 1, stairs("trim", f.back, top=True))
d.box(38, 24, 6, 40, 40, 8, None)
d.clear(38, 24, 6, 40, 42, 8)
d.box(38, 39, 6, 40, 39, 8, "magma_block")
d.set(39, 40, 7, "campfire[lit=true]")

# Its two mouths, on the north and on the east
for side, plane, a in (("north", 3, 39), ("east", 43, 7)):
    f = Face(side, plane)
    f.box(a - 3, 1, 1, a + 3, 1, 1, "trim")
    f.box(a - 3, 2, 1, a - 3, 6, 1, "trim")
    f.box(a + 3, 2, 1, a + 3, 6, 1, "trim")
    f.box(a - 2, 7, 1, a + 2, 7, 1, "trim")
    f.set(a - 3, 7, 1, stairs("trim", f.more))
    f.set(a + 3, 7, 1, stairs("trim", f.less))
    f.box(a - 2, 2, 0, a + 2, 2, 0, "trim")                               # Holds the lava back
    f.box(a - 2, 3, 0, a + 2, 6, 0, "iron_bars")
    for i in range(-2, 3):
        if i % 2 == 0:
            f.set(a + i, 6, 1, "trim_wall")
            f.set(a + i, 2, 1, "trim_wall")
    for i in (-2, 2):                                                     # Eyes over them
        f.box(a + i, 9, 0, a + i, 10, 0, "shroomlight")
        f.set(a + i, 11, 1, stairs("trim", f.back, top=True))
        f.set(a + i, 8, 1, stairs("trim", f.back, top=True))
    f.set(a - 1, 11, 1, stairs("trim", f.less, top=True))
    f.set(a + 1, 11, 1, stairs("trim", f.more, top=True))
d.box(36, 1, 4, 42, 5, 8, None)
d.clear(36, 1, 4, 42, 5, 8)
d.box(36, 0, 4, 42, 0, 7, "foundation")
d.box(36, 1, 4, 42, 2, 7, "nether_bricks")
d.box(36, 1, 4, 42, 1, 6, "magma_block")
d.box(36, 2, 4, 42, 2, 6, "lava")
for x in range(36, 43):                                                   # A ridge of embers, burning higher in the middle
    for z in (4, 5, 6):
        tall = (x * 2 + z) % 3 + (z == 5) - (x in (36, 42))
        if tall > 0:
            d.box(x, 2, z, x, 1 + tall, z, "magma_block")
            d.set(x, 2 + tall, z, "fire")
d.box(36, 1, 8, 42, 1, 8, "nether_bricks")
d.box(36, 2, 8, 42, 4, 8, "iron_bars")
d.box(36, 5, 8, 42, 5, 8, "nether_bricks")
d.box(36, 6, 4, 42, 6, 10, "nether_bricks")
d.box(38, 6, 5, 40, 6, 7, None)
d.clear(38, 6, 5, 40, 6, 7)
d.box(37, 7, 4, 41, 23, 8, "nether_bricks")
d.clear(38, 6, 5, 40, 22, 7)
for f, a in ((Face("north", 3), 39), (Face("east", 43), 7)):              # Gills
    for y1, y2 in ((14, 16), (20, 21)):
        for i in (-2, 0, 2):
            f.box(a + i, y1, 0, a + i, y2, 0, "magma_block")
            f.set(a + i, y2 + 1, 1, stairs("trim", f.back, top=True))
        for i in (-3, -1, 1, 3):
            f.box(a + i, y1 - 1, 0, a + i, y2 + 1, 0, "accent")
            f.box(a + i, y1 - 1, 1, a + i, y2 + 1, 1, "trim") if abs(i) == 1 else None
# The duct, from the archive over the roof into the chimney
for i in range(6):
    x, y = 34 + i, 27 - i
    d.box(x, y - 2, 6, x, y + 1, 8, "trim")
    d.set(x, y + 1, 6, stairs("trim", "west"))
    d.set(x, y + 1, 7, stairs("trim", "west"))
    d.set(x, y + 1, 8, stairs("trim", "west"))
    d.set(x, y - 2, 6, stairs("trim", "east", top=True))
    d.set(x, y - 2, 7, stairs("trim", "east", top=True))
    d.set(x, y - 2, 8, stairs("trim", "east", top=True))

# ------------------------------------------------------------------------------------------------ The porch: three trays, all full

d.box(17, 0, 41, 30, 0, 46, "foundation")
for x in (17, 30):
    for z in (41, 45):
        d.box(x, 1, z, x, 18, z, "trim")
        d.box(x, 1, z, x, 2, z, "foundation")
        spike(x, 19, z, 5)
for k, y in enumerate((8, 12, 16)):
    d.box(17, y, 41, 30, y, 45, "wood")
    for x in (17, 30):
        d.box(x, y + 1, 42, x, y + 1, 44, "iron_bars")
    # What came in today, and the years before: piles that touch the tray above, right up to the edge
    piles = (((18, 43, 21, 45, 2), (23, 42, 25, 44, 1), (26, 43, 29, 45, 3)), ((18, 42, 20, 45, 3), (27, 43, 29, 45, 2), (25, 44, 26, 45, 1)),
             ((18, 42, 22, 45, 2), (23, 43, 25, 44, 3), (26, 42, 29, 45, 1)))[k]
    for n, (x1, z1, x2, z2, h) in enumerate(piles):
        for i in range(h):
            shift = (i + n + k) % 2
            d.box(x1 + (shift if i else 0), y + 1 + i, z1, x2, y + 1 + i, z2, "calcite" if (i + n) % 2 else PAPER)
        d.box(x1, y + 1 + h, z1 + 1, x2 - 1, y + 1 + h, z2, slab(PAPER)) if h < 3 else None
# Sheets that hang over the edge
for x1, x2, y in ((19, 21, 9), (27, 29, 13), (19, 21, 17)):
    d.box(x1, y, 46, x2, y, 46, slab(PAPER))
    d.box(x1, y - 1, 46, x2, y - 1, 46, PAPER)
    d.box(x1, y - 2, 46, x2 - 1, y - 2, 46, slab(PAPER, top=True))
# A ladder behind the piles, for whoever has to empty them
d.box(22, 9, 41, 22, 16, 41, "ladder[facing=south]")
for y in (9, 13, 17):
    d.clear(21, y, 42, 23, y + 2, 42)
    d.clear(23, y, 41, 24, y + 2, 42)
    d.clear(21, y, 41, 21, y + 2, 41)

# The doors in the wall behind: IN is six wide. OUT was one wide, and has been bricked up
d.box(17, 1, 40, 30, 18, 40, "accent")
d.clear(21, 1, 40, 26, 5, 40)
d.set(21, 5, 40, stairs("trim", "west", top=True))
d.set(26, 5, 40, stairs("trim", "east", top=True))
d.box(20, 1, 40, 20, 6, 40, "trim")
d.box(27, 1, 40, 27, 6, 40, "trim")
d.box(20, 6, 40, 27, 6, 40, "trim")
d.box(28, 1, 40, 28, 2, 40, "cracked_nether_bricks")
d.clear(23, 13, 40, 24, 15, 40)

# ---- The clock, on the front of the tower. It says three minutes to closing time, and always has
for x in range(17, 31):
    for y in range(29, 42):
        r = math.hypot(x - 23.5, y - 35.5)
        if r <= 5.6:
            for o in (26, 27, 28):
                d.set(x, y, o, None)
                if (x, y, o) in d.blocks:
                    del d.blocks[x, y, o]
            d.set(x, y, 25, PAPER)
            if r > 4.4:
                d.box(x, y, 26, x, y, 27, GILT)
for x, y in ((23, 39), (24, 39), (23, 32), (24, 32), (19, 35), (19, 36), (28, 35), (28, 36), (21, 38), (26, 38), (21, 33), (26, 33), (25, 32)):
    d.set(x, y, 25, BLACK)
for y in range(35, 39):
    d.set(23, y, 26, "polished_basalt[axis=y]")
for x, y in ((22, 36), (21, 37), (22, 37)):
    d.set(x, y, 26, "polished_basalt[axis=x]")
d.set(23, 35, 26, "gold_block")

# ================================================================================================ The archive

def turn(x, z, k):
    """Turns a place round the middle of the tower, clockwise, k quarters."""
    for _ in range(k % 4):
        x, z = 39 - z, x - 8
    return x, z


def around(k, x1, y1, z1, x2, y2, z2, block):
    a, b = turn(x1, z1, k), turn(x2, z2, k)
    if block is None:
        d.clear(a[0], y1, a[1], b[0], y2, b[1])
    else:
        d.box(a[0], y1, a[1], b[0], y2, b[1], block)


POSTS = ("polished_basalt[axis=y]", "waxed_copper_block", "stripped_warped_stem[axis=y]", "purpur_pillar[axis=y]", "bone_block[axis=y]", "gold_block")
d.box(15, 0, 7, 32, 0, 24, lambda x, y, z: "accent" if (x // 2 + z // 2) % 2 else GILT if (x + z) % 5 == 0 else "nether_bricks")
d.box(20, 0, 12, 27, 0, 19, lambda x, y, z: RED if (x - 23.5) ** 2 + (z - 15.5) ** 2 < 17 else "shroomlight" if (x - 23.5) ** 2 + (z - 15.5) ** 2 < 21 else None)
for n, level in enumerate(LEVELS):
    if level:
        d.box(15, level, 7, 32, level, 24, lambda x, y, z: None if 19 <= x <= 28 and 11 <= z <= 20 else "trim" if x in (18, 29) and 10 <= z <= 21 or z in (10, 21) and 18 <= x <= 29 else "wood")
    # Shelves on every wall, up to the next catwalk
    for k in range(4):
        side = ORDER[(1 + k) % 4]                                         # What the west wall faces, turned
        for z in range(7, 25):
            x0, z0 = turn(15, z, k)
            if (z - 7) % 4 == 0 or z == 24:
                d.box(x0, level + 1, z0, x0, level + 5, z0, POSTS[n])
                continue
            for y in range(level + 1, level + 6):
                m = (z * 7 + y * 11 + k * 5 + z * y) % 12
                if y == level + 5:
                    d.set(x0, y, z0, "wood")
                    continue
                d.set(x0, y, z0, f"chiseled_bookshelf[facing={side},slot_0_occupied=true,slot_1_occupied={str(m % 2 == 0).lower()},slot_2_occupied=true,slot_4_occupied=true,slot_5_occupied=true]" if m < 4
                      else "accent" if m == 4 else "wood" if m in (6, 9) else f"wood_shelf[facing={side}]" if m == 5 else f"barrel[facing={side}]")
    # Ladders along the shelves, for the top rows
    for k in range(4):
        z = (16, 10, 17, 14)[(k + n) % 4]
        around(k, 16, level + 1, z, 16, level + 4, z, f"ladder[facing={ORDER[(1 + k) % 4]}]")
    # The rail along the void
    if level:
        for k in range(4):
            for z in range(10, 22):
                x0, z0 = turn(18, z, k)
                d.set(x0, level + 1, z0, "nether_brick_fence")
                if z in (10, 14, 18) and (n + k) % 2:
                    d.set(x0, level + 2, z0, "soul_lantern")

# The stairs wind up the four sides
for n, level in enumerate(LEVELS):
    k = n % 4
    facing = ORDER[k]
    x, z = turn(19, 18, k)
    d.flight(x, level + 1, z, facing, 6, width=2, material="trim", under="trim")
    around(k, 19, level + 6, 12, 20, level + 6, 12, "trim")               # Landings at both ends
    if level:
        around(k, 19, level, 19, 20, level, 20, "trim")
        around(k, 19, level + 1, 20, 20, level + 1, 20, "nether_brick_fence")
        around(k, 21, level, 19, 21, level, 20, None)
        around(k, 18, level + 1, 19, 18, level + 2, 19, None)
    around(k, 19, level + 7, 11, 20, level + 7, 11, None)
    if level < 30:
        around(k, 18, level + 7, 12, 18, level + 8, 13, None)
        around(k, 19, level + 6, 11, 20, level + 6, 11, "trim")
        around(k, 19, level + 7, 11, 20, level + 7, 11, "nether_brick_fence")
for n, level in enumerate(LEVELS):                                        # Handrails on the side of the drop
    k = n % 4
    for i in range(1, 6):
        around(k, 21, level + 1 + i, 18 - i, 21, level + 1 + i, 18 - i, "nether_brick_fence")
        around(k, 21, level + i, 18 - i, 21, level + i, 18 - i, stairs("trim", opposite(ORDER[k]), top=True))

# The index: a desk on four chains over the drop, and the only bridge to it
d.box(21, 24, 13, 26, 24, 18, "wood")
d.box(22, 23, 14, 25, 23, 17, "trim")
d.box(23, 22, 15, 24, 22, 16, "trim")
d.box(23, 24, 11, 24, 24, 12, "wood")
d.clear(23, 25, 10, 24, 25, 10)
for x in (22, 25):
    d.set(x, 24, 11, "nether_brick_fence")
    d.set(x, 24, 12, "nether_brick_fence")
for x in range(21, 27):
    for z in range(13, 19):
        if (x in (21, 26) or z in (13, 18)) and not (z == 13 and x in (23, 24)):
            d.set(x, 25, z, "nether_brick_fence")
for x in (21, 26):
    for z in (13, 18):
        d.box(x, 26, z, x, 35, z, CHAIN)
d.box(22, 25, 17, 25, 25, 17, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]")
d.set(23, 26, 17, "lectern[facing=north]")
d.set(25, 26, 17, "lantern")
d.set(22, 26, 17, "flower_pot")
chair(24, 25, 16, "south")
d.loot(25, 25, 15, "treasure", "west")
# Lamps that hang down the void
for x, z, low in ((22, 11, 28), (25, 20, 20), (22, 19, 13), (26, 12, 9)):
    top = 35
    while d.get(x, top, z) is not None:
        top -= 1
    if all(d.get(x, y, z) is None for y in range(low, top + 1)):
        d.box(x, low, z, x, top, z, CHAIN)
        d.set(x, low, z, "soul_lantern[hanging=true]")

# ---- Ways in: from the hall, from both wings, from the clerks, out on the roofs, and into the drawers
def way(x1, z1, x2, z2, floor, tall=3):
    d.clear(x1, floor + 1, z1, x2, floor + tall, z2)
    d.box(x1, floor, z1, x2, floor, z2, "accent")


way(22, 24, 25, 25, 0, 4)
for level in (0, 6, 12):
    way(14, 11, 15, 12, level)
    way(32, 20, 33, 21, level)
    for z in (11, 12):
        around(0, 16, level + 1, z, 16, level + 3, z, None)
    for z in (20, 21):
        d.clear(31, level + 1, z, 31, level + 3, z)
way(23, 24, 24, 25, 12)
way(14, 20, 15, 21, 18)
way(32, 20, 33, 21, 18)
d.clear(13, 19, 20, 13, 21, 21)
d.clear(34, 19, 20, 34, 21, 21)
# The drawer that serves as a balcony: five deep, over the front, and nobody files anything in it
d.clear(23, 25, 24, 24, 28, 25)
d.box(23, 25, 24, 24, 25, 24, stairs("trim", "south"))
d.box(23, 25, 25, 24, 25, 25, "trim")
d.box(23, 26, 25, 24, 26, 25, stairs("trim", "south"))
d.clear(22, 27, 26, 25, 32, 29)
d.set(22, 27, 26, slab("wood"))
d.set(22, 27, 27, "flower_pot")
d.set(25, 27, 28, "cauldron")
d.set(25, 27, 26, PAPER)
# The slot for rejected forms, at the end of the shelf. It goes a long way down
d.clear(32, 25, 7, 33, 26, 7)
d.set(33, 25, 7, "trim")
for i in range(5):
    x = 34 + i
    d.clear(x, 26 - i, 7, x, 26 - i, 7)
    d.set(x, 25 - i, 7, "trim")
d.clear(38, 20, 7, 39, 22, 7)
d.set(32, 25, 7, "hopper[facing=down]")
d.set(32, 26, 7, "wood_trapdoor[facing=west,half=bottom,open=true]")
d.set(32, 24, 7, "wood")

# ================================================================================================ The Registrar

d.box(15, 37, 7, 15, 41, 24, "warped_planks")
d.box(32, 37, 7, 32, 41, 24, "warped_planks")
d.box(16, 37, 24, 31, 41, 24, "warped_planks")
for x in (15, 32):
    for z in (7, 11, 15, 20, 24):
        d.box(x, 37, z, x, 41, z, "stripped_crimson_stem[axis=y]")
d.box(15, 36, 7, 32, 36, 24, lambda x, y, z: d.get(x, y, z) and (d.get(x, y, z) if d.get(x, y, z).startswith("trim") else RED if (x + z) % 2 else "wood"))
d.box(21, 36, 14, 26, 36, 19, GILT)
d.box(22, 36, 15, 25, 36, 18, GRATE)                                      # He likes to look down on people
# The hole of the stairs, with a rail
for x in range(19, 29):
    for z in range(8, 15):
        if d.get(x, 36, z) is None:
            for dx, dz in SIDES.values():
                n = d.get(x + dx, 36, z + dz)
                if n and "stairs" not in n and d.get(x + dx, 37, z + dz) is None:
                    d.set(x + dx, 37, z + dz, "nether_brick_fence")
d.box(20, 37, 21, 27, 37, 21, "wood")
d.box(20, 38, 21, 27, 38, 21, slab("wood"))
d.set(20, 37, 22, "wood")
d.set(27, 37, 22, "wood")
d.box(23, 37, 23, 24, 37, 23, stairs("trim", "south"))
d.box(22, 37, 24, 25, 41, 24, GILT)
d.box(23, 38, 24, 24, 40, 24, "nether_wart_block")
for x in (22, 25):
    d.set(x, 37, 23, "gold_block")
    d.set(x, 38, 23, "red_candle[candles=4,lit=true]")
for i, x in enumerate((21, 22, 26)):
    d.set(x, 39, 21, ("smooth_quartz", "calcite", "gold_block")[i])
d.set(21, 40, 21, slab(PAPER))
d.set(24, 39, 21, "decorated_pot")
# His stamps, on their rack: one says yes, and has dust on it
for i, z in enumerate(range(12, 20)):
    if z not in (15,):
        d.set(16, 37, z, "accent")
        d.set(16, 38, z, "red_nether_bricks" if i != 5 else "warped_wart_block")
        d.set(16, 39, z, "wood_fence")
        d.set(16, 40, z, "polished_basalt[axis=y]" if i % 2 else "wood")
# One chair for visitors, of the wrong size
d.set(23, 37, 13, slab("trim")) if d.get(23, 36, 13) else None
d.box(29, 37, 7, 31, 39, 7, "barrel[facing=south]")
d.set(31, 37, 9, "chiseled_polished_blackstone")
d.set(31, 38, 9, "brewing_stand")
d.loot(31, 37, 22, "treasure", "west")
d.set(31, 37, 21, "gold_block")
d.set(31, 37, 23, "gold_block")
d.set(31, 38, 22, "wood_trapdoor[facing=west,half=bottom,open=false]")
d.box(16, 37, 23, 18, 37, 23, "soul_soil")                                # and a nest of chain, for long nights
for x in (16, 18):
    d.box(x, 38, 23, x, 41, 23, CHAIN)
for x, z in ((18, 20), (29, 20), (29, 12)):
    lamp(x, 41, z, "lantern", 1)
# A ladder to the roof and the papers
d.box(31, 37, 16, 31, 42, 16, "ladder[facing=west]")
d.box(32, 37, 16, 32, 41, 16, "stripped_crimson_stem[axis=y]")
d.clear(30, 43, 14, 32, 48, 17)
d.box(29, 43, 15, 29, 48, 15, PAPER)
d.box(30, 43, 15, 30, 48, 15, "ladder[facing=east]")                      # and up the pile itself

# ================================================================================================ The ticket hall

d.box(5, 0, 26, 42, 0, 39, lambda x, y, z: RED if 22 <= x <= 25 else "accent" if (x + z) % 2 else "paving")
panel(4, 25, 43, 25, 1, GILT, "quartz_bricks", 11)
d.box(21, 1, 41, 26, 1, 41, None)
# Now serving: 00000003
FONT = {"0": "111101101101111", "3": "111001111001111"}
d.box(6, 5, 26, 41, 11, 26, BLACK)
for n, digit in enumerate("00000003"):
    for i, bit in enumerate(FONT[digit]):
        x, y = 8 + n * 4 + i % 3 + (n >= 4), 10 - i // 3
        if bit == "1":
            d.set(x, y, 26, "shroomlight" if digit == "3" else "redstone_lamp")
d.box(6, 4, 26, 41, 4, 26, stairs("trim", "north", top=True))
for x in (22, 23, 24, 25):
    d.set(x, 4, 26, "trim")
# Nine windows. One is open
WINDOWS = (6, 9, 12, 15, 18, 29, 32, 35, 38)
for x1, x2 in ((5, 20), (27, 42)):
    d.box(x1, 1, 29, x2, 4, 29, "wood")
    d.box(x1, 5, 29, x2, 5, 29, "trim")
    d.box(x1, 5, 30, x2, 5, 30, stairs("trim", "north", top=True))
    d.box(x1, 1, 30, x2, 1, 30, stairs("trim", "north", top=True))
    inner = x2 if x1 == 5 else x1
    d.box(inner, 1, 26, inner, 4, 29, "wood")
    d.clear(inner, 1, 27, inner, 3, 27)
for x in WINDOWS:
    d.box(x - 1, 1, 29, x - 1, 4, 29, "wood_beam[axis=y]")
    if x == 32:
        d.clear(x, 2, 29, x + 1, 3, 29)
        d.box(x, 1, 28, x + 1, 1, 28, slab("wood", top=True))
        d.set(x, 2, 28, slab(PAPER))
        candles(x + 1, 2, 28, "white", 4)
        chair(x, 1, 27, "south")
        d.set(x, 6, 30, "lantern")
    else:
        d.box(x, 2, 29, x + 1, 3, 29, "iron_bars" if x % 2 else "wood_trapdoor[facing=south,half=bottom,open=true]")
        if x in (9, 35):
            chair(x, 1, 27, "south")
        elif x in (15,):
            d.set(x, 1, 27, "barrel[facing=up]")
        d.set(x, 6, 30, "redstone_lamp" if x % 2 == 0 else None)
d.loot(41, 1, 27, "office", "west")
# Benches, benches, benches
for z in (32, 34, 36, 38):
    for x in list(range(6, 20)) + list(range(28, 42)):
        if x not in (10, 37):
            chair(x, 1, z, "north")
for x, z, r in ((8, 34, 8), (16, 32, 7), (31, 38, 8), (40, 36, 9)):        # They hold low numbers, too
    d.set(x, 1, z, "wood")
    d.set(x, 2, z, ("skeleton_skull" if x % 3 else "wither_skeleton_skull") + f"[rotation={r}]")
for x in (10, 37):
    for z in (32, 37):
        d.box(x, 1, z, x, 11, z, "trim")
        d.set(x, 1, z - 1, "decorated_pot")
        for side, (dx, dz) in SIDES.items():
            d.set(x + dx, 11, z + dz, stairs("trim", opposite(side), top=True))
# The machine that gives you a number, and a barrel for numbers that were given up
d.set(20, 1, 36, "chiseled_polished_blackstone")
d.set(20, 2, 36, "observer[facing=west]")
d.set(27, 1, 36, "barrel[facing=up]")
for x in (15, 32, 23):
    for z in (31, 36):
        lamp(x, 11, z, "lantern", 3)
        for dx in (-1, 1):
            d.set(x + dx, 9, z, "iron_chain[axis=x]")
            d.set(x + dx, 8, z, "lantern[hanging=true]")
            d.set(x + dx, 9, z, "polished_basalt[axis=x]")
        d.set(x, 9, z, "polished_basalt[axis=x]")

# ================================================================================================ The pool of clerks

panel(5, 25, 42, 25, 13, "stripped_warped_stem", "warped_planks")
panel(17, 40, 30, 40, 13, "stripped_warped_stem", "warped_planks")
d.box(22, 12, 26, 25, 12, 39, RED)
for row, z in enumerate((27, 30, 33, 36)):
    for col, x in enumerate((10, 14, 18, 28, 32, 36, 40)):
        k = (row * 5 + col * 3) % 8
        table(x, z, x + 1, z, 13)
        d.set(x, 13, z, "wood")
        if k != 6:
            chair(x + 1, 13, z + 1, "north")
        if k in (0, 3, 5):
            papers(x, 14, z, row + col)
        if k in (1, 3):
            d.set(x, 14, z, PAPER)
            d.set(x, 15, z, PAPER if k == 3 else slab(PAPER))
        if k in (2, 7):
            candles(x + 1, 14, z, "white", 1 + col % 4)
        if k == 4:
            d.set(x + 1, 14, z, "flower_pot")
        if k == 5:
            d.box(x, 13, z + 1, x, 14, z + 1, "barrel[facing=up]")
        if k == 6:                                                        # Buried in work
            d.box(x, 14, z, x + 1, 15, z, PAPER)
            d.set(x + 1, 13, z + 1, "calcite")
            d.set(x + 1, 14, z + 1, "skeleton_skull[rotation=8]")
# The overseer sits higher, behind dark glass
d.box(5, 13, 30, 7, 13, 34, BLACK)
d.box(7, 14, 30, 7, 15, 34, "tinted_glass")
d.box(5, 14, 30, 7, 15, 30, "tinted_glass")
d.box(8, 13, 33, 8, 13, 33, stairs("trim", "west"))
d.clear(7, 14, 33, 7, 15, 33)
chair(5, 14, 32, "east")
d.set(6, 14, 31, slab("wood", top=True))
d.set(6, 15, 31, "bell[attachment=floor,facing=east]")
for x in (8, 16, 30, 38):
    for z in (29, 35):
        lamp(x, 17, z)
d.box(5, 13, 37, 5, 15, 39, "barrel[facing=east]")
d.loot(42, 13, 39, "books", "west")
d.set(21, 13, 38, "chiseled_polished_blackstone")                         # The only machine for coffee, and its queue
d.set(21, 14, 38, "brewing_stand")
d.set(21, 13, 39, "cauldron")
d.set(21, 13, 26, "decorated_pot")
d.set(26, 13, 26, "decorated_pot")

# Two long skylights over them, ribbed like the back of something asleep, and a tube that brings the post
for x1, x2 in ((8, 18), (29, 39)):
    d.box(x1, 18, 30, x2, 18, 35, None)
    d.clear(x1 + 1, 18, 31, x2 - 1, 18, 34)
    d.box(x1, 19, 30, x2, 19, 30, stairs("roof", "south"))
    d.box(x1, 19, 35, x2, 19, 35, stairs("roof", "north"))
    d.box(x1, 20, 31, x2, 20, 31, "red_stained_glass")
    d.box(x1, 20, 34, x2, 20, 34, "red_stained_glass")
    d.box(x1, 19, 31, x2, 19, 31, "red_stained_glass")
    d.box(x1, 19, 34, x2, 19, 34, "red_stained_glass")
    d.box(x1, 21, 32, x2, 21, 33, "roof")
    for x in range(x1, x2 + 1, 2):
        d.box(x, 19, 30, x, 20, 30, "trim")
        d.box(x, 19, 35, x, 20, 35, "trim")
        d.set(x, 21, 31, stairs("trim", "south"))
        d.set(x, 21, 34, stairs("trim", "north"))
        d.set(x, 20, 31, "trim")
        d.set(x, 20, 34, "trim")
        d.box(x, 22, 32, x, 22, 33, "trim")
        d.set(x, 23, 32, "trim_wall")
    for x in (x1, x2):
        d.box(x, 19, 31, x, 20, 34, "trim")
for z in range(29, 40):
    d.set(23, 20, z, "waxed_oxidized_cut_copper")
    if z % 4 == 0:
        d.set(23, 19, z, "trim_wall")
d.box(23, 19, 39, 23, 20, 39, "waxed_oxidized_cut_copper")
d.box(23, 20, 26, 23, 20, 28, "waxed_oxidized_cut_copper")

# ================================================================================================ West wing

d.box(5, 1, 13, 13, 5, 13, "accent")
for level in (0, 6, 12):
    d.box(5, level + 1, 13, 13, level + 5, 13, "accent")
    d.clear(8, level + 1, 13, 9, level + 3, 13)
    d.box(5, level, 9, 13, level, 12, "accent")
for level in (0, 6, 12):
    d.flight(6, level + 1, 9, "east", 6, width=2, material="trim", under="trim")
for level in (6, 12):
    d.box(6, level + 1, 11, 11, level + 1, 11, "nether_brick_fence")
    lamp(5, level + 5, 12, "lantern")
lamp(12, 5, 11, "lantern")
d.clear(9, 1, 25, 10, 3, 25)
d.clear(8, 13, 25, 9, 15, 25)
# The head of the stairs, on the roof
d.walls(5, 19, 8, 13, 23, 13, "wall")
d.box(4, 23, 7, 14, 23, 14, "trim")
d.box(5, 24, 8, 13, 24, 13, slab("roof"))
d.box(6, 24, 9, 12, 24, 12, "roof")
d.clear(6, 19, 9, 12, 22, 12)
d.box(6, 19, 11, 11, 19, 11, "nether_brick_fence")
d.clear(12, 19, 13, 12, 21, 13)
for x in (8, 10):
    d.set(x, 21, 13, "iron_bars")
# Layer 0: complaints. The box for them empties into the stove
panel(5, 13, 13, 13, 1, "polished_basalt", "calcite")
panel(5, 25, 13, 25, 1, "polished_basalt", "calcite")
d.box(14, 1, 14, 14, 5, 24, "calcite")
d.box(5, 0, 14, 13, 0, 24, lambda x, y, z: "polished_basalt" if (x + z) % 2 else "calcite")
d.box(8, 1, 18, 13, 1, 18, "wood")
d.box(8, 2, 18, 13, 4, 18, "iron_bars")
d.clear(10, 2, 18, 10, 3, 18)
d.clear(8, 1, 18, 8, 3, 18)
d.set(13, 1, 21, "blast_furnace[facing=west]")
d.set(13, 2, 21, "hopper[facing=down]")
chair(6, 1, 22, "west")                                                   # Faces the wall
chair(6, 1, 20, "west")
d.set(11, 1, 23, slab("wood"))
chair(11, 1, 16, "south")
d.set(12, 1, 16, "barrel[facing=up]")
d.box(13, 1, 14, 13, 3, 16, "barrel[facing=west]")
d.loot(5, 1, 15, "shop", "east")
d.set(5, 1, 17, "decorated_pot")
lamp(9, 5, 22)
lamp(9, 5, 16)
# Layer 6: names are sorted, corrected, and misspelled
d.box(5, 6, 14, 13, 6, 24, lambda x, y, z: RED if 7 <= x <= 11 and 15 <= z <= 23 else "crimson_planks")
d.box(14, 7, 14, 14, 11, 24, "dark_prismarine")
panel(5, 13, 13, 13, 7, BLACK, "dark_prismarine")
panel(5, 25, 13, 25, 7, BLACK, "dark_prismarine")
for y in range(7, 11):
    for z in range(15, 24):
        d.set(13, y, z, "wood_shelf[facing=west]" if (z + y) % 3 == 0 else "chiseled_bookshelf[facing=west,slot_%d_occupied=true,slot_%d_occupied=true]" % ((z + y) % 6, (z + y + 1 + (z * y) % 5) % 6) if (z * y) % 4 else "barrel[facing=west]")
d.box(8, 7, 17, 9, 7, 21, slab("wood", top=True))
d.box(8, 7, 19, 9, 7, 19, "wood")
for z, n in ((17, 0), (18, 1), (20, 2), (21, 1)):
    papers(8 + n % 2, 8, z, n)
for x, z, f in ((7, 18, "east"), (10, 20, "west"), (7, 21, "east")):
    chair(x, 7, z, f)
d.set(5, 7, 24, "cartography_table")
d.loot(5, 7, 14, "office", "south")
lamp(9, 11, 19, "lantern", 1)
# Layer 12: those who may not go home sleep in drawers
d.box(5, 12, 14, 13, 12, 24, "accent")
d.box(14, 13, 14, 14, 17, 24, "purpur_block")
panel(5, 13, 13, 13, 13, BLACK, "purpur_block")
for z in (15, 17, 19):
    d.box(12, 13, z, 13, 13, z, slab("trim"))
    d.box(12, 15, z, 13, 15, z, slab("trim"))
    d.box(12, 13, z + 1, 13, 16, z + 1, "wood")
    if z != 17:
        d.set(11, 13, z, "wood_trapdoor[facing=west,half=bottom,open=true]")
d.box(12, 13, 14, 13, 16, 14, "wood")
d.set(13, 14, 19, "skeleton_skull[rotation=4]")
d.set(11, 13, 21, "barrel[facing=up]")
candles(11, 14, 21, "black", 2)
d.box(5, 13, 19, 8, 17, 19, "accent")                                     # Lavatories
d.box(8, 13, 14, 8, 17, 19, "accent")
d.clear(8, 13, 15, 8, 15, 15)
for z in (16, 18):
    d.set(5, 13, z, "cauldron")
d.box(5, 13, 17, 6, 14, 17, "wood")
d.set(7, 13, 18, "smooth_quartz")
d.set(7, 14, 18, "lever[face=floor,facing=west]")
d.loot(5, 13, 23, "home", "east")
lamp(7, 17, 17)
lamp(10, 17, 22)

# ================================================================================================ East wing

for level in (0, 12):
    d.clear(37, level + 1, 25, 38, level + 3, 25)
# Layer 0: the canteen. Everything is kept warm next door, including the coffee
d.box(34, 0, 13, 42, 0, 24, lambda x, y, z: RED if (x + z) % 2 else "calcite")
d.box(33, 1, 13, 33, 5, 24, lambda x, y, z: None if z in (20, 21) and y < 4 else "calcite" if y > 1 else "polished_basalt")
panel(34, 12, 42, 12, 1, "polished_basalt", "calcite")
panel(34, 25, 42, 25, 1, "polished_basalt", "calcite")
d.box(34, 1, 15, 39, 1, 15, "smooth_quartz")
d.set(36, 1, 15, "smooth_quartz")
d.box(34, 1, 13, 35, 1, 13, "smoker[facing=south]")
d.set(36, 1, 13, "blast_furnace[facing=south]")
d.box(37, 1, 13, 37, 3, 13, "waxed_copper_block")                          # The urn: three blocks of copper, one tap
d.set(37, 4, 13, "waxed_cut_copper_slab[type=bottom]")
d.set(37, 2, 14, "tripwire_hook[facing=south]")
d.set(37, 1, 14, "cauldron")
d.set(34, 3, 13, "wood_shelf[facing=south]")
d.set(35, 3, 13, "wood_shelf[facing=south]")
for x, b in ((34, "flower_pot"), (35, "flower_pot"), (37, "flower_pot"), (38, "decorated_pot")):
    d.set(x, 2, 15, b)
d.set(39, 1, 13, "soul_sand")                                             # Grounds
d.set(39, 2, 13, slab("mud_brick"))
for z in (18, 20, 23):
    for x in (36, 40):
        if (x, z) != (36, 20):
            table(x, z, x + 1, z, 1)
            d.set(x + (z // 2) % 2, 2, z, "flower_pot" if (x + z) % 4 else "red_candle[candles=2,lit=true]")
            chair(x, 1, z - 1, "south")
            chair(x + 1, 1, z + 1, "north")
d.loot(35, 1, 13, "kitchen", "south")
lamp(37, 5, 17, "lantern")
lamp(39, 5, 22)
# The way to the furnace
d.clear(41, 1, 11, 41, 3, 12)
d.box(36, 0, 9, 42, 0, 10, "nether_bricks")
d.clear(36, 1, 9, 42, 5, 10)
d.set(36, 1, 10, "decorated_pot")
papers(37, 1, 10, 1)
papers(36, 1, 9, 3)
d.set(42, 1, 9, "cauldron")
d.loot(38, 1, 10, "tools", "north")
d.box(39, 2, 8, 40, 3, 8, "waxed_copper_bars")
# Layer 6: rejections. Refused on the left, refused on the right, and down the hole
d.box(34, 6, 13, 42, 6, 24, lambda x, y, z: "accent" if (x // 2 + z) % 2 else "wood")
d.box(33, 7, 13, 33, 11, 24, lambda x, y, z: None if z in (20, 21) and y < 10 else "red_terracotta" if y > 7 else GILT)
panel(34, 12, 42, 12, 7, GILT, "red_terracotta")
panel(34, 25, 42, 25, 7, GILT, "red_terracotta")
for z in range(13, 21):                                                   # A belt of rollers
    d.set(39, 7, z, "polished_basalt[axis=x]")
for z, n in ((14, 1), (16, 0), (17, 3), (19, 1)):
    papers(39, 8, z, n)
d.clear(39, 8, 8, 39, 9, 12)
d.box(39, 7, 8, 39, 7, 12, "polished_basalt[axis=x]")
d.box(38, 8, 13, 38, 10, 13, "trim")
d.box(40, 8, 13, 40, 10, 13, "trim")
d.box(38, 10, 13, 40, 10, 13, "trim")
d.box(39, 9, 18, 39, 11, 18, "polished_basalt[axis=y]")                   # The stamp, which is the size of a person
d.set(39, 9, 18, RED)
for x, z, f in ((37, 15, "east"), (37, 19, "east"), (41, 15, "west"), (41, 17, "west")):
    chair(x, 7, z, f)
d.box(35, 7, 14, 36, 8, 14, PAPER)
d.set(35, 9, 14, "calcite")
d.set(35, 7, 15, PAPER)
d.set(36, 7, 24, "barrel[facing=up]")
d.set(42, 7, 23, "barrel[facing=up]")
d.set(42, 8, 23, "flower_pot")
d.loot(41, 7, 24, "warehouse", "north")
lamp(36, 11, 18)
lamp(41, 11, 21)
# Layer 12: the meeting. Any other business?
d.box(34, 12, 13, 42, 12, 24, lambda x, y, z: RED if 36 <= x <= 40 and 14 <= z <= 23 else "floor")
d.box(33, 13, 13, 33, 17, 24, lambda x, y, z: None if z in (20, 21) and y < 16 else "waxed_cut_copper" if y > 13 else BLACK)
panel(34, 12, 42, 12, 13, BLACK, "waxed_cut_copper")
panel(34, 25, 42, 25, 13, BLACK, "waxed_cut_copper")
d.box(38, 13, 15, 38, 13, 22, slab("wood", top=True))
for z in (15, 22):
    d.set(38, 13, z, "wood")
for i, z in enumerate(range(15, 23)):
    for x, f in ((37, "east"), (39, "west")):
        if (i * 3 + x) % 8 == 5:
            d.set(x, 13, z, "wood")
            d.set(x, 14, z, f"{'wither_skeleton' if x == 37 else 'skeleton'}_skull[rotation={12 if x == 37 else 4}]")
        else:
            chair(x, 13, z, f)
    if i % 2:
        d.set(38, 14, z, "flower_pot" if i % 4 == 1 else slab(PAPER))
d.box(36, 14, 13, 40, 16, 13, PAPER)                                      # The chart. The line goes down
for x, y in ((36, 16), (37, 15), (38, 15), (39, 14), (40, 14)):
    d.set(x, y, 13, RED)
d.box(36, 13, 13, 40, 13, 13, "wood")
d.set(42, 13, 14, "lectern[facing=west]")
d.set(42, 13, 24, "cauldron")
d.set(41, 13, 24, "chiseled_polished_blackstone")
d.set(41, 14, 24, "brewing_stand")
lamp(38, 17, 16)
lamp(38, 17, 21)

# ================================================================================================ Outside
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) == "paving" and ((z > 41 and (x + z) % 6 == 0) or x in (0, E) or z in (0, E)):
            d.set(x, 0, z, "paving_2")
d.box(21, 0, 41, 26, 0, E, RED)
# The queue for the door marked IN begins at the kerb on one side, and ends on the other
for i, x in enumerate((3, 6, 9, 12, 15)):
    for m in (x, E - x):
        a, b = (42, 45) if i % 2 else (43, 46)
        for z in range(a, b + 1):
            if d.get(m, 1, z) is None:
                d.set(m, 1, z, "trim_wall" if z in (a, b) else "iron_chain[axis=z]")
        d.set(m, 2, b, "soul_lantern" if i in (0, 4) else None)
d.set(7, 1, 44, "wood")                                                   # One brought a stool
d.set(7, 2, 44, "skeleton_skull[rotation=14]")
d.set(40, 1, 45, "decorated_pot")
# Sacks and cases at the back, waiting to be let in since the building opened
for x, z, h in ((17, 2, 2), (18, 2, 1), (18, 3, 1), (22, 1, 1), (26, 2, 2), (27, 2, 1), (27, 3, 2), (31, 2, 1)):
    d.box(x, 1, z, x, h, z, "barrel[facing=up]")
papers(23, 1, 1, 1)
papers(28, 1, 2, 3)
for x, z in ((2, 4), (12, 3), (45, 1), (1, 20), (1, 32), (46, 20), (46, 32)):
    d.box(x, 1, z, x, 1, z, "trim")
    d.set(x, 2, z, "trim_wall")
    d.set(x, 3, z, "soul_lantern")
d.save()
