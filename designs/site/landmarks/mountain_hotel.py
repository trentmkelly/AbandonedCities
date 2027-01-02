"""A grand hotel on a shelf of the mountain, above the snow line. Everything in the house is drawn on a straight plan, x and v, and the two wings
are then pushed south, one block for every two: z = v + push(x). That is what gives them their angle.

  -14  boiler room with the door to the lower land | the old hut in its cave
  -10  swimming hall, laundry, cellars
   -5  kitchens, servants' hall, under the stage; the gallery of the swimming hall
    0  hall, dining room, winter garden | ball room, skis, barber, smoking room in the tower
    7  billiards, music, library, rooms in the west; galleries of the hall and the ball room
   12  rooms, and one more    17  rooms, nursery    22  attics, and the tower above them
  Grounds: maze, rink, sledges, the clock
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("mountain_hotel", "Mountain hotel", size=89, world="site", cliff=(30, 14))
dice = random.Random(7)

LAMP, BARS, GLASS = "redstone_lamp", "iron_bars", "glass_pane"
CREAM, TIMBER, DARK = "smooth_sandstone", "stripped_dark_oak_log", "dark_oak_planks"
SHUTTER = "mangrove_trapdoor"
TILE, MARBLE = "smooth_quartz", "polished_diorite"
ROCKS = ["stone", "stone", "andesite", "stone", "cobblestone", "tuff"]
LEVELS = (0, 7, 12, 17, 22)
LOW = -14                                # The land below the cliff
M1, M2, W1, E2 = 24, 64, 4, 84           # Main block, and the far ends of the wings
TX, TZ = 24, 38                          # The tower


# ------------------------------------------------------------------------------------------------ The bent plan

def push(x):
    return (M1 - x) // 2 if x < M1 else (x - M2) // 2 if x > M2 else 0


def main_block(x):
    return M1 <= x <= M2


def north(x):
    return 20 if main_block(x) else 22


def south(x):
    return 40 if main_block(x) else 38


def p(x, y, v, block):
    d.set(x, y, v + push(x), block(x, y, v) if callable(block) else block)


def pb(x1, y1, v1, x2, y2, v2, block):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for v in range(min(v1, v2), max(v1, v2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                p(x, y, v, block)


def gone(x1, y1, v1, x2, y2, v2):
    """Empties part of the house. Below ground that has to be air."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for v in range(min(v1, v2), max(v1, v2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                if y <= 0:
                    p(x, y, v, "air")
                elif not str(d.get(x, y, v + push(x))).startswith("roof"):
                    d.blocks.pop((x, y, v + push(x)), None)


def along(x1, x2, v):
    """The cells of a line along the house that touch each other side by side, for railings."""
    cells, last = [], None
    for x in range(x1, x2 + 1):
        z = v + push(x)
        if last is not None and z != last:
            cells.append((x, last) if z > last else (x - 1, z))
        cells.append((x, z))
        last = z
    return cells


def tower(x, z, r=5):
    """Inside the eight sides of the tower?"""
    a, b = abs(x - TX), abs(z - TZ)
    return a <= r and b <= r and a + b <= r + (r + 1) // 2 - (r == 5)


def rock(x, y, z):
    return dice.choice(ROCKS)


def mix(*blocks):
    return lambda *_: dice.choice(blocks)


def seat(x, y, z, facing, material="dark_oak"):
    """A chair for somebody who looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


# ------------------------------------------------------------------------------------------------ Shell

CELLS = [(x, v) for x in range(W1, E2 + 1) for v in range(north(x), south(x) + 1)]


def skin(x, v):
    """0 for the outer wall, 1 for the lining behind it, 2 for the rooms."""
    return min(2, v - north(x), south(x) - v, x - W1, E2 - x)


def base():
    d.box(0, 0, 30, 88, 0, 88, "grass")
    d.box(0, LOW, 0, 88, LOW, 29, "grass")
    for x, v in CELLS:
        z = v + push(x)
        k = skin(x, v)
        if z < 30:
            for y in range(LOW, 0):
                d.set(x, y, z, ("foundation" if y < -10 or y % 5 == 0 else "wall") if k == 0 else "stone")
        d.set(x, 0, z, "foundation" if k < 2 else "floor")
        for y in range(1, 23):
            if k == 0:
                d.set(x, y, z, "foundation" if y <= 2 else "trim" if y in (7, 12) else "wall")
            elif k == 1:
                d.set(x, y, z, CREAM)
            elif y in LEVELS:
                d.set(x, y, z, "floor")


def timbered(x1, x2, side, posts):
    """The storey under the eaves: cream plaster between dark timber."""
    for x in range(x1, x2 + 1):
        v = south(x) if side == "south" else north(x)
        for y in range(17, 23):
            p(x, y, v, log(TIMBER, "x") if y in (17, 22) else TIMBER if x in posts else CREAM)
    out = 1 if side == "south" else -1
    for x in posts:                      # Brackets under the eaves
        v = (south(x) if side == "south" else north(x)) + out
        p(x, 16, v, stairs("trim", opposite(side), top=True))
        p(x, 17, v, TIMBER)


def window(x1, x2, y1, y2, side, shutters=True, glass=GLASS, sill=True, box=None, arch=False):
    """A window set back behind its frame, in a north or south front."""
    out = 1 if side == "south" else -1
    for x in range(x1, x2 + 1):
        v = south(x) if side == "south" else north(x)
        for y in range(y1, y2 + 1):
            p(x, y, v, "air")
            if y > 0:
                d.blocks.pop((x, y, v + push(x)), None)
            p(x, y, v - out, glass)
        timber = y1 > 17
        if not timber:
            p(x, y2 + 1, v, "trim")
            p(x, y1 - 1, v, "trim")
        if sill:
            p(x, y1 - 1, v + out, slab("trim", top=True) if not timber else slab("dark_oak", top=True))
        if box:
            p(x, y1 - 1, v + out, "grass_block")
            p(x, y1, v + out, box)
            if d.get(x, y1 - 1, v + out * 2 + push(x)) is None:
                p(x, y1 - 1, v + out * 2, f"{SHUTTER}[facing={side},half=bottom,open=true]")
    if arch and x2 - x1 >= 2:
        for x, way in ((x1, "west"), (x2, "east")):
            p(x, y2, south(x) if side == "south" else north(x), stairs("trim", way, top=True))
    if shutters:
        for x in (x1 - 1, x2 + 1):
            v = (south(x) if side == "south" else north(x)) + out
            for y in range(y1, y2 + 1):
                if d.get(x, y, v + push(x)) is None:
                    p(x, y, v, f"{SHUTTER}[facing={side},half=bottom,open=true]")


MAIN_S = [(31, 33), (37, 39), (43, 45), (49, 51), (55, 57), (61, 62)]
MAIN_N = [(31, 33), (37, 39), (43, 45), (49, 51)]
WEST = [(7, 8), (13, 14), (19, 20)]
EAST = [(68, 69), (74, 75), (80, 81)]


def fronts():
    for side, bays in (("south", MAIN_S), ("north", MAIN_N + [(55, 57)])):
        timbered(M1, M2, side, [M1, M2] + [x for a, b in bays for x in (a - 1, b + 1)] + [35, 53])
    for side in ("south", "north"):
        timbered(W1, M1 - 1, side, [4, 5] + [x for a, b in WEST for x in (a - 1, b + 1)])
        timbered(M2 + 1, E2, side, [84, 83] + [x for a, b in EAST for x in (a - 1, b + 1)])
    for y in range(17, 23):
        for x in (W1, E2):
            for v in range(22, 39):
                p(x, y, v, log(TIMBER, "z") if y in (17, 22) else TIMBER if v in (22, 26, 30, 34, 38) else CREAM)
    # Piers of stone between the bays, as if the house had to be held up
    for side in ("south", "north"):
        for x in (29, 35, 41, 47, 53, 59, 64, 5, 11, 17, 71, 77, 83):
            if side == "north" and x in (41, 47) or side == "south" and x in (17, 41, 47):
                continue
            v = south(x) + 1 if side == "south" else north(x) - 1
            for y in range(1, 7):
                p(x, y, v, "foundation" if y < 4 else "accent")
            p(x, 7, v, stairs("trim", opposite(side)))
    # Corners in dressed stone
    for x in (M1, M2):
        for y in range(3, 17):
            for v in (north(x), south(x)):
                p(x, y, v, "accent" if y % 4 < 2 else "trim")
    for x in (W1, E2):
        for y in range(3, 17):
            for v in (22, 38):
                p(x, y, v, "accent" if y % 4 < 2 else "trim")


# ------------------------------------------------------------------------------------------------ Roofs

def height(x, z):
    """The top layer of the big roofs here, or None, and the side on which they rise."""
    v = z - push(x)
    if M1 - 1 <= x <= M2 + 1 and 19 <= v <= 41 and not (x in (M1 - 1, M2 + 1) and (v < 21 or v > 39) and False):
        i = min(v - 19, 41 - v)
        return 21 + i * 3 // 2, "south" if v < 30 else "north"
    if W1 - 1 <= x <= E2 + 1 and 21 <= v <= 39:
        i = min(v - 21, 39 - v)
        end = x - W1 + 1 if x < M1 else E2 + 1 - x
        if end * 2 < i * 3 // 2:
            return 21 + end * 2, "east" if x < M1 else "west"
        return 21 + i * 3 // 2, "south" if v < 30 else "north"
    return None


def big_roofs():
    for x in range(W1 - 1, E2 + 2):
        for z in range(15, 55):
            here = height(x, z)
            if not here:
                continue
            h, way = here
            beside = [height(x + a, z + b) for a, b in SIDES.values()]
            low = min([each[0] for each in beside if each] + [h])
            low = max(low, h - 4)
            if x in (M1 - 1, M2 + 1):
                low = h
            if None in beside:
                low = h
            for y in range(low, h):
                d.set(x, y, z, "roof")
            v = z - push(x)
            d.set(x, h, z, "roof" if v == 30 else stairs("roof", way))
            if v == 30:
                d.set(x, h + 1, z, slab("roof"))
            if x in (M1 - 1, M2 + 1) and 21 <= v <= 39:
                wing = 21 + min(v - 21, 39 - v) * 3 // 2
                d.box(x, max(21, wing - 2), z, x, wing, z, "roof")
    # The main block is higher than its wings: the triangle between them
    for x in (M1, M2):
        for v in range(21, 40):
            h = height(x, v)[0]
            for y in range(23, h):
                wing = 21 + min(v - 21, 39 - v) * 3 // 2 if 21 <= v <= 39 else 0
                d.set(x, y, v, "roof" if y >= wing - 1 else log(TIMBER, "z") if y in (28, 33) else TIMBER if v in (26, 30, 34) else CREAM)


def gable(xc, half, z, side, foot, glass=(), timber=True, slope=1.5, reach=12):
    """A cross gable or a dormer. Its front wall stands at z, its roof hangs over by one, and the slope behind is opened up."""
    out = 1 if side == "south" else -1
    tops = {a: foot + int(slope * (half - abs(a))) for a in range(-half, half + 1)}
    for n in range(-1, reach):
        zz = z - out * n
        for a in range(-half, half + 1):
            x, h = xc + a, tops[a]
            under = height(x, zz)
            if n > 0 and under and under[0] >= h:
                continue
            low = tops[a + 1 if a < 0 else a - 1] if a and False else tops.get(a - 1 if a <= 0 else a + 1, h)
            if n >= 0 and abs(a) < half:
                start = 23 if n else min(23, foot)
                for y in range(start, low + (1 if a == 0 else 0)):
                    d.blocks.pop((x, y, zz), None)
                if n == 0:
                    for y in range(start, h):
                        if timber:
                            k = y - start
                            beam = abs(a) == half - 1 or a == 0 or k % 5 == 4 or (k % 5 == abs(a) % 5 and half > 4)
                            d.set(x, y, zz, log(TIMBER, "x") if k % 5 == 4 else TIMBER if beam else CREAM)
                        else:
                            d.set(x, y, zz, CREAM)
            for y in range(low if a else low + 1, h):
                d.set(x, y, zz, "roof" if n >= 0 else "roof")
            if n >= 0 and under and abs(a) >= half - 1 and abs(a) > 1 and (n or abs(a) == half):
                for y in range(under[0], h):     # Cheeks, down to the big roof
                    if abs(a) == half or d.get(x, y, zz) is None and y >= low:
                        d.set(x, y, zz, "roof")
            d.set(x, h, zz, "roof" if a == 0 else stairs("roof", "east" if a < 0 else "west"))
            if a == 0 and half > 3:
                d.set(x, h + 1, zz, slab("roof"))
    for x1, y1, x2, y2 in glass:
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                d.set(x, y, z, GLASS)
            d.set(x, y1 - 1, z + out, slab("dark_oak", top=True)) if d.get(x, y1 - 1, z + out) is None else None
    if half > 3:                         # A post and a finial under the point
        d.set(xc, tops[0] - 1, z + out, TIMBER)
        d.set(xc, tops[0] - 2, z + out, "dark_oak_fence")
        d.set(xc, tops[0] + 2, z + out, "trim_wall")


def dormer(xc, side, main=True):
    v = (38 if side == "south" else 22) if main else (36 if side == "south" else 24)
    z = v + push(xc)
    gable(xc, 3, z, side, 27, [(xc - 1, 26, xc + 1, 27)], timber=False, reach=9)
    for a in (-2, 2):
        for y in range(24, 29):
            if d.get(xc + a, y, z) == CREAM:
                d.set(xc + a, y, z, TIMBER)
    d.set(xc, 29, z, TIMBER)


def chimney(x1, z1, x2, z2, foot, top):
    d.box(x1, foot, z1, x2, top, z2, "wall")
    d.box(x1, top - 2, z1, x2, top - 2, z2, "accent")
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            edge = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1)
            d.set(x, top + 1, z, slab("trim") if edge else "trim")
            if not edge and (x + z) % 2 == (x1 + z1) % 2:
                d.set(x, top + 2, z, "flower_pot" if False else "trim_wall")


def roofs():
    big_roofs()
    gable(44, 9, 42, "south", 21, [(41, 25, 42, 27), (44, 24, 44, 27), (46, 25, 47, 27), (44, 30, 44, 31)])
    gable(59, 6, 40, "south", 21, [(58, 25, 60, 27)])
    gable(33, 5, 20, "north", 21, [(32, 24, 34, 26)])
    gable(56, 6, 20, "north", 21, [(55, 24, 57, 26)])
    gable(8, 5, 38 + push(8), "south", 21, [(7, 24, 9, 26)])
    gable(80, 5, 38 + push(80), "south", 21, [(79, 24, 81, 26)])
    for xs, side, main in (((32,), "south", True), ((41, 47), "north", True), ((16,), "south", False), ((10, 15, 20), "north", False), ((70,), "south", False), ((68, 78), "north", False)):
        for x in xs:
            dormer(x, side, main)
    chimney(34, 33, 36, 34, 26, 42)
    chimney(52, 33, 54, 34, 26, 42)
    chimney(38, 26, 39, 28, 31, 41)
    chimney(62, 27, 63, 28, 31, 42)
    chimney(11, 29 + push(11), 12, 31 + push(11), 30, 39)
    chimney(77, 29 + push(77), 78, 31 + push(77), 30, 39)


def spire():
    """The tower: eight sides, off-centre, higher than anything for miles."""
    top = 46
    for x in range(TX - 7, TX + 8):
        for z in range(TZ - 7, TZ + 8):
            if tower(x, z):
                shell = not tower(x, z, 4)
                for y in range(0, top + 1):
                    if shell:
                        corner = abs(x - TX) + abs(z - TZ) == 7
                        d.set(x, y, z, "foundation" if y < 3 else "trim" if y in (7, 12, 17, 22, 40) else "accent" if corner and y % 5 < 2 else "trim" if corner and y % 5 == 2 else "wall")
                    elif y in LEVELS or y == 40:
                        d.set(x, y, z, "floor")
                    elif y > 0:
                        d.blocks.pop((x, y, z), None)
            elif M1 - 6 <= x <= 29 and 33 <= z and z - push(x) <= south(x) and (x > 17):
                # What is left between the tower and the rooms is solid
                for y in range(1, 22):
                    if z - push(x) > 32 and z - push(x) < south(x):
                        d.set(x, y, z, "wall")
    # Where it rises out of the roof it has a belt of timber, then the lookout on brackets
    for x in range(TX - 7, TX + 8):
        for z in range(TZ - 7, TZ + 8):
            a, b = abs(x - TX), abs(z - TZ)
            wide = a <= 6 and b <= 6 and a + b <= 8
            inner = tower(x, z)
            if wide and not inner:
                way = ("east" if x < TX else "west") if a > b else ("south" if z < TZ else "north")
                d.set(x, 39, z, stairs("trim", way, top=True))
                d.set(x, 40, z, "trim")
                d.set(x, 41, z, "trim_wall")
                d.set(x, 46, z, stairs("roof", way))
            if inner and not tower(x, z, 4):
                corner = a + b == 7
                for y in range(41, 47):
                    d.set(x, y, z, TIMBER if corner or (a in (2,) or b in (2,)) and max(a, b) == 5 else log(TIMBER, "x" if b == 5 else "z") if y in (41, 46) else GLASS if y < 45 else CREAM)
            # The roof
            for y in range(47, 63):
                r = 5.9 * (1 - ((y - 47) / 15.0) ** 0.9) + 0.25
                if math.hypot(a, b) <= r and max(a, b) <= r and a + b <= r * 1.4:
                    d.set(x, y, z, "roof")
    for y in range(48, 54):              # Hollow underneath
        for x in range(TX - 3, TX + 4):
            for z in range(TZ - 3, TZ + 4):
                r = 5.9 * (1 - ((y + 2 - 47) / 15.0) ** 0.9) - 0.9
                if math.hypot(x - TX, z - TZ) <= r:
                    d.blocks.pop((x, y, z), None)
    for x in range(TX - 4, TX + 5):
        for z in range(TZ - 4, TZ + 5):
            if tower(x, z, 4):
                d.blocks.pop((x, 46, z), None)
                d.blocks.pop((x, 47, z), None)
    d.box(TX, 60, TZ, TX, 61, TZ, "trim_wall")
    d.set(TX, 62, TZ, "lightning_rod[facing=up]")



# ------------------------------------------------------------------------------------------------ Rooms

PAPERS = ["birch_planks", "pink_terracotta", "yellow_terracotta", "light_blue_terracotta", "white_terracotta", "smooth_red_sandstone", "bone_block", "cyan_terracotta"]


class Room:
    """A room beside a corridor. i runs along the corridor, j from the door to the window, h is the height above the floor.
    In blocks, <out> is the side of the window, <in> that of the door, <l> and <r> left and right. `flip` swaps those two."""

    def __init__(self, x1, x2, side, f, flip=False, paper=None):
        self.x1, self.x2, self.side, self.f, self.flip = x1, x2, side, f, flip
        self.first = 27 if side == "north" else 33
        self.step = -1 if side == "north" else 1
        self.I = x2 - x1 + 1
        self.J = 6 if main_block(x1) and main_block(x2) else 4
        left, right = ("east", "west") if flip else ("west", "east")
        self.sides = {"<out>": side, "<in>": opposite(side), "<l>": left, "<r>": right}
        if paper:
            for x in range(x1 - 1, x2 + 2):
                for j in range(0, self.J + 1):
                    for y in range(f + 1, f + 5):
                        v = self.first + self.step * j
                        if d.get(x, y, v + push(x)) == CREAM and y < 18 + 4:
                            p(x, y, v, paper)

    def at(self, i, j):
        return (self.x2 - i if self.flip else self.x1 + i), self.first + self.step * j

    def say(self, block):
        for word, side in self.sides.items():
            block = block.replace(word, side)
        return block

    def put(self, i, h, j, block, over=False):
        x, v = self.at(i, j)
        if over or d.get(x, self.f + h, v + push(x)) is None:
            p(x, self.f + h, v, self.say(block))

    def fill(self, i1, h1, j1, i2, h2, j2, block):
        for i in range(i1, i2 + 1):
            for j in range(j1, j2 + 1):
                for h in range(h1, h2 + 1):
                    self.put(i, h, j, block(i, h, j) if callable(block) else block)

    def bed(self, i, j, way, colour):
        a, b = {"<l>": (-1, 0), "<r>": (1, 0), "<out>": (0, 1), "<in>": (0, -1)}[way]
        self.put(i, 1, j, f"{colour}_bed[facing={way},part=foot]")
        self.put(i + a, 1, j + b, f"{colour}_bed[facing={way},part=head]")

    def chair(self, i, j, towards, material="dark_oak"):
        back = {"<l>": "<r>", "<r>": "<l>", "<in>": "<out>", "<out>": "<in>"}[towards]
        self.put(i, 1, j, f"{material}_stairs[facing={back},half=bottom]")

    def table(self, i, j, top="white_carpet", leg="dark_oak_fence"):
        self.put(i, 1, j, leg)
        self.put(i, 2, j, top)

    def rug(self, colour, edge=None, i1=1, j1=1, i2=None, j2=None):
        i2, j2 = self.I - 2 if i2 is None else i2, self.J - 2 if j2 is None else j2
        for i in range(i1, i2 + 1):
            for j in range(j1, j2 + 1):
                rim = i in (i1, i2) or j in (j1, j2)
                self.put(i, 1, j, f"{edge if edge and rim else colour}_carpet")


def case(colour, lying="up"):
    return f"{colour}_shulker_box[facing={lying}]"


def wardrobe(r, i, j, way="<in>", wood="dark_oak", open=False):
    for h in (1, 2):
        r.put(i, h, j, f"{wood}_planks" if not open else "air")
    r.put(i, 3, j, f"{wood}_slab[type=bottom]")
    a, b = {"<l>": (-1, 0), "<r>": (1, 0), "<out>": (0, 1), "<in>": (0, -1)}[way]
    for h in (1, 2):
        r.put(i + a, h, j + b, f"{wood}_trapdoor[facing={way},half=bottom,open=true]")


def washstand(r, i, j, full=True):
    r.put(i, 1, j, "water_cauldron[level=2]" if full else "cauldron")


def light(r, i=None, j=None):
    r.put(r.I // 2 if i is None else i, 4, r.J // 2 if j is None else j, LAMP)


def bedroom(r, state, colour, double=False):
    """One of many. What differs is who slept here, and how they left."""
    I, J = r.I, r.J
    jb = J - 3 if J == 6 else 1
    rows = (jb, jb + 1) if double else (jb,)
    door = 2
    bare = state in ("bare", "painter")
    light(r)
    if state == "sheets":                # Furniture under white cloths
        for j in rows:
            r.put(0, 1, j, "white_wool")
            r.put(1, 1, j, "white_wool")
        r.put(0, 1, J - 1, "white_wool")
        r.put(I - 1, 1, 1 if J == 6 else 0, "white_wool")
        r.put(I - 1, 2, 1 if J == 6 else 0, "white_carpet")
        r.put(I - 1, 1, J - 1, "white_wool")
        r.put(I - 1, 2, J - 1, "white_carpet")
        return
    if state == "store":                 # Chairs, stacked to the ceiling
        for i in range(I):
            for j in range(1, J):
                if i == door and j < J - 1 or (i, j) == (door + 1, J - 2):
                    continue
                for h in range(1, dice.choice((2, 3, 4)) if j < J - 1 else 2):
                    r.put(i, h, j, "mangrove_stairs[facing=" + dice.choice(("<l>", "<r>", "<in>")) + (",half=top]" if h % 2 == 0 else ",half=bottom]"))
        return
    for j in rows:
        if bare:
            r.put(0, 1, j, "dark_oak_slab[type=bottom]")
            r.put(1, 1, j, "dark_oak_slab[type=bottom]")
        else:
            r.bed(1, j, "<l>", colour)
    for j in (rows[0] - 1, rows[-1] + 1):
        if 0 <= j < J:
            r.put(0, 1, j, "dark_oak_planks" if not bare else "dark_oak_slab[type=top]")
            if not bare:
                r.put(0, 2, j, dice.choice(("white_candle[candles=1,lit=false]", "flower_pot", "potted_dead_bush", "potted_azure_bluet", "white_candle[candles=2,lit=false]")))
    r.put(0, 3, rows[0], "dark_oak_trapdoor[facing=<r>,half=bottom,open=true]")
    if J == 6:
        wardrobe(r, I - 1, 1, "<l>", open=state in ("packed", "left"))
        washstand(r, I - 1, 3, state != "bare")
        r.put(I - 1, 2, 3, "tripwire_hook[attached=false,facing=<l>]")
        r.put(I - 1, 1, J - 1, "dark_oak_stairs[facing=<r>,half=top]")
        r.chair(I - 2, J - 1, "<r>", "mangrove")
    else:
        wardrobe(r, I - 1, 0, "<out>", open=state in ("packed", "left"))
        r.put(I - 1, 1, J - 1, "dark_oak_stairs[facing=<r>,half=top]")
        r.chair(I - 2, J - 1, "<r>", "mangrove")
    if state == "packed":
        r.put(2, 1, J - 2, case("brown"))
        r.put(3, 1, J - 3, case("red", "north"))
        r.put(3, 2, J - 3, case("brown", "north"))
    elif state == "left":                # In a hurry
        r.put(2, 1, J - 2, case("light_gray", "east"))
        r.put(I - 1, 2, J - 1, "white_candle[candles=3,lit=false]")
        r.put(3, 1, 1, f"{colour}_carpet")
    elif state == "writer":
        r.put(I - 1, 2, J - 1, "white_candle[candles=4,lit=false]")
        for i, j in ((2, J - 2), (3, J - 2), (3, 1), (2, 2), (1, 0)):
            r.put(i, 1, j, "white_carpet")
        r.put(1, 1, J - 1, "bookshelf")
        r.put(0, 1, J - 1, "bookshelf")
    elif state == "skis":
        for h in (1, 2):
            r.put(1, h, J - 1, "crimson_fence[east=false,north=false,south=false,west=false]")
        r.put(2, 1, J - 1, "red_carpet")
    elif state == "honeymoon":
        r.put(2, 1, J - 1, "dark_oak_fence")
        r.put(2, 2, J - 1, "potted_red_tulip")
        for i, j in ((2, 1), (3, 2), (2, 3), (1, 1)):
            r.put(i, 1, j, "pink_petals[flower_amount=3]" if False else "pink_carpet")
    elif state == "painter":
        r.put(I - 1, 2, J - 1, "flower_pot")
        r.put(3, 1, 2, "scaffolding[distance=0]")
        r.put(3, 2, 2, "scaffolding[distance=0]")
        for i in range(I):
            for j in range(J):
                r.put(i, 1, j, "white_carpet")
        return
    elif state == "sick":
        r.chair(2, rows[0], "<l>", "birch")
        r.put(1, 1, J - 1, "brewing_stand")
        r.put(1, 1, rows[0] - 1, "white_carpet")
    elif state == "child":
        r.bed(2, 1, "<r>", "yellow") if J == 6 and False else r.put(2, 1, 1, "orange_carpet")
        r.put(2, 1, J - 1, "hay_block")
    if state != "bare":
        r.rug(colour, "white" if colour != "white" else "red")


def bathroom(r, tubs=2):
    I, J = r.I, r.J
    for i in range(I):
        for j in range(J):
            x, v = r.at(i, j)
            p(x, r.f, v, TILE if (i + j) % 2 else "red_terracotta" if (i + j) % 4 == 0 else MARBLE)
    light(r)
    for n in range(tubs):
        i = 0 if n == 0 else I - 1
        r.put(i, 1, J - 1, "water_cauldron[level=3]")
        r.put(i, 1, J - 2, "water_cauldron[level=3]" if n == 0 else "cauldron")
        r.put(i, 2, J - 1, "tripwire_hook[attached=false,facing=<in>]") if False else None
    r.put(0, 1, 0, "smooth_quartz_stairs[facing=<l>,half=bottom]")
    r.put(0, 2, 0, "birch_trapdoor[facing=<r>,half=bottom,open=true]")
    r.put(I - 1, 1, 0, "smooth_quartz_stairs[facing=<r>,half=top]")
    r.put(I - 1, 2, 0, "light_gray_stained_glass_pane") if False else None
    r.put(1, 1, J - 2, "white_carpet")


def suite(r, colour, state):
    """Two rooms wide, with a fireplace."""
    I, J = r.I, r.J
    light(r, 2, 3)
    light(r, I - 3, 3)
    r.bed(1, 2, "<l>", colour)
    r.bed(1, 3, "<l>", colour)
    for j in (1, 4):
        r.put(0, 1, j, DARK)
        r.put(0, 2, j, "white_candle[candles=2,lit=false]")
    r.fill(0, 4, 1, 1, 4, 4, lambda i, h, j: "red_wool" if i == 0 or j in (1, 4) else None or "dark_oak_slab[type=top]")
    r.fill(0, 1, 5, 0, 2, 5, DARK)
    # The fireplace in the far wall, cold
    for j in (1, 2, 3):
        for h in (1, 2, 3, 4):
            r.put(I - 1, h, j, "campfire[lit=false,facing=<l>]" if (h, j) == (1, 2) else "air" if (h, j) == (2, 2) else "trim")
    r.put(I - 2, 3, 2, "trim_slab[type=top]")
    r.put(I - 3, 1, 3, "mangrove_stairs[facing=<l>,half=bottom]")
    r.put(I - 3, 1, 1, "mangrove_stairs[facing=<l>,half=bottom]")
    r.table(I - 3, 2, "white_candle[candles=1,lit=false]")
    r.put(I - 1, 1, 5, "water_cauldron[level=2]")
    r.put(I - 1, 1, 4, "jukebox" if state != "bare" else DARK)
    r.put(I // 2, 1, 5, "dark_oak_stairs[facing=<out>,half=top]")
    r.chair(I // 2, 4, "<out>", "mangrove")
    r.put(3, 1, 5, case("red", "north"))
    r.rug(colour, "white", 2, 1, I - 3, 4)


STRANGE = {29: "RBWBRKOK", 30: "BRKOKRBW", 31: "RBWBRKOK"}
DYES = {"R": "red", "B": "black", "W": "white", "O": "orange", "K": "red"}


def runner(x1, x2, f, rows=(29, 30, 31)):
    """The carpet of the corridors. It seems to lead somewhere."""
    for x in range(x1, x2 + 1):
        for v in rows:
            if d.get(x, f + 1, v + push(x)) is None and d.get(x, f, v + push(x)) not in (None, "air"):
                p(x, f + 1, v, DYES[STRANGE[v][(x + 1000) % 8]] + "_carpet")


def corridor(x1, x2, f, top):
    """The two walls of a corridor: panelling below, plaster above."""
    for v in (28, 32):
        for x in range(x1, x2 + 1):
            for y in range(f + 1, top):
                if f and tower(x, v + push(x)):
                    continue
                p(x, y, v, DARK if y == f + 1 else "mangrove_planks" if y == top - 1 and top - f == 5 else CREAM)


def party(x, v1, v2, f, top, block=CREAM):
    """A wall across the house, between two rooms."""
    for v in range(v1, v2 + 1):
        for y in range(f + 1, top):
            if not (tower(x, v + push(x)) or d.get(x, y, v + push(x)) == "wall"):
                p(x, y, v, block)


def way(x, side, f, material="dark_oak", sign=True, double=False, tall=False):
    """A door from the corridor into a room, with the plate for its number."""
    v = 28 if side == "north" else 32
    for a in ((x, x + 1) if double else (x,)):
        for h in (1, 2):
            p(a, f + h, v, f"{material}_door[facing={side},half={'lower' if h == 1 else 'upper'},hinge={'right' if double and a > x else 'left'},open=false]")
    if sign:
        p(x + (2 if double else 1), f + 2, v + (1 if side == "north" else -1), f"dark_oak_wall_sign[facing={opposite(side)}]")
        p(x, f + 4 if f else 5, v, LAMP)


def spiral(cx, cv, levels):
    """A servants' stair in a shaft of three by three. Every storey is once round, and on every storey it is left to the south."""
    ring = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)]
    ways = ["west", "west", "north", "north", "east", "east", "south", "south"]
    rises = {4: (2, 3, 5, 6), 5: (2, 3, 4, 5, 6), 7: (1, 2, 3, 4, 5, 6, 7)}
    gone(cx - 1, levels[0] + 1, cv - 1, cx + 1, levels[-1] + 4, cv + 1)
    for x in (cx - 1, cx, cx + 1):
        for v in (cv - 1, cv, cv + 1):
            p(x, levels[0], v, "foundation")
    for f, up in zip(levels, levels[1:]):
        p(cx, f, cv + 1, "floor" if f >= 0 else "stone")
        y = f
        for k in range(1, 8):
            a, b = ring[k]
            if k in rises[up - f]:
                y += 1
                p(cx + a, y, cv + b, stairs("dark_oak", ways[k]))
            else:
                p(cx + a, y, cv + b, DARK)
    p(cx, levels[-1], cv + 1, "floor")
    for y in range(levels[0], levels[-1] + 2):
        p(cx, y, cv, log("dark_oak_log"))


def dogleg(x, levels):
    """The guests' stairs: five wide and six deep in the north of the main block, with a bar of light at every half landing."""
    gone(x, levels[0] + 1, 22, x + 4, levels[-1] + 3, 27)
    for a in range(x, x + 5):
        for v in range(22, 28):
            p(a, levels[0], v, "floor")
    for f, up in zip(levels, levels[1:]):
        rise = up - f
        n1 = (rise + 1) // 2
        n2 = rise - n1
        for a in (x, x + 1):
            for k in range(n1):
                p(a, f + 1 + k, 27 - k, stairs("dark_oak", "north"))
                if k:
                    p(a, f + k, 27 - k, stairs("dark_oak", "south", top=True))
        for a in range(x, x + 5):
            for v in range(22, 28 - n1 if a < x + 3 else 28 - n2):
                p(a, f + n1, v, DARK)
        for a in (x + 3, x + 4):
            for k in range(n2):
                p(a, f + n1 + 1 + k, 28 - n2 + k, stairs("dark_oak", "south") if k < n2 - 1 else DARK)
                if k:
                    p(a, f + n1 + k, 28 - n2 + k, stairs("dark_oak", "north", top=True))
        for a in (x, x + 1, x + 3, x + 4):
            pass
    for y in range(levels[0] + 1, levels[-1] + 2):
        for v in (25, 26, 27):
            p(x + 2, y, v, BARS)


def cell(x1, v1, x2, v2, f, top, floor="stone_bricks", wall="stone_bricks", ceiling=None):
    """A room cut into the rock below the house, lined on all sides. Floor on f, and top is the layer of its ceiling."""
    for x in range(x1 - 1, x2 + 2):
        for v in range(v1 - 1, v2 + 2):
            inside = x1 <= x <= x2 and v1 <= v <= v2
            for y in range(f, top + 1):
                block = "air" if inside and f < y < top else None
                if block is None:
                    if inside:
                        block = floor if y == f else ceiling if ceiling else None
                    elif f < y < top:
                        block = wall
                    else:
                        block = None if d.get(x, y, v + push(x)) else "stone"
                if block is not None:
                    p(x, y, v, block(x, y, v) if callable(block) else block)


def hole(x1, y1, v1, x2, y2, v2):
    gone(x1, y1, v1, x2, y2, v2)


def lamps(y, *spots):
    for x, v in spots:
        p(x, y, v, LAMP)


# ------------------------------------------------------------------------------------------------ The walls of every storey

PIECES_N, PIECES_S = (35, 41, 47, 53), (29, 35, 41, 47, 53, 59)


def openings():
    for a, b in ((31, 33), (56, 57), (61, 62)):
        window(a, b, 2, 5, "south")
    for a, b in ((37, 39), (49, 51)):
        window(a, b, 2, 5, "south", arch=True)
        window(a, b, 9, 11, "south", shutters=False, arch=True)
    window(43, 45, 9, 11, "south", shutters=False, arch=True)
    window(31, 33, 2, 5, "north")
    window(41, 47, 6, 11, "north", shutters=False, arch=True, sill=False)
    for a, b in WEST:
        window(a, b, 2, 5, "north")
        window(a, b, 9, 11, "north")
    for a, b in WEST[:2]:
        window(a, b, 2, 5, "south", shutters=False)
        window(a, b, 9, 11, "south")
    for a, b in EAST:
        for side in ("north", "south"):
            if (a, side) != (68, "south"):
                window(a, b, 2, 5, side, shutters=side == "north")
            window(a, b, 9, 11, side)
    window(31, 33, 9, 11, "north")
    window(31, 33, 9, 11, "south")
    window(55, 57, 9, 11, "south")
    window(62, 62, 9, 10, "south", shutters=False)
    for y in (14, 19):
        for a, b in MAIN_S + WEST[:2] + EAST:
            window(a, b, y, y + 2, "south", shutters=not 36 <= a <= 50)
        for a, b in MAIN_N + WEST + EAST:
            window(a, b, y, y + 2, "north", box="potted_dead_bush" if False else None)
    for y in (6, 12, 17):                # Half landings
        window(55, 57, y, y + 2, "north", shutters=False, sill=False)
    for x, inner, side in ((W1, W1 + 1, "west"), (E2, E2 - 1, "east")):
        out = x + (1 if side == "east" else -1)
        for y1, y2, spans in ((2, 5, ((25, 26), (29, 31), (34, 35))), (9, 11, ((25, 26), (29, 31), (34, 35))), (14, 16, ((29, 31), (34, 35))), (19, 21, ((25, 26), (29, 31)))):
            for v1, v2 in spans:
                for v in range(v1 - 1, v2 + 2):
                    for y in range(y1, y2 + 1):
                        if v1 <= v <= v2:
                            d.blocks.pop((x, y, v + push(x)), None)
                            p(inner, y, v, GLASS)
                        elif y1 < 18:
                            p(out, y, v, f"{SHUTTER}[facing={side},half=bottom,open=true]")
                    p(out, y1 - 1, v, slab("trim", top=True))
                    p(x, y2 + 1, v, "trim" if y1 < 18 else log(TIMBER, "z"))
    for y in (2, 9, 14, 19):             # The tower, to the south
        for x in (23, 24, 25):
            for h in range(4 if y == 2 else 3):
                d.set(x, y + h, TZ + 5, GLASS)
            d.set(x, y - 1, TZ + 6, slab("trim", top=True))
            d.set(x, y + (4 if y == 2 else 3), TZ + 5, "trim")
        for x in (22, 26):
            for h in range(4 if y == 2 else 3):
                d.set(x, y + h, TZ + 6, f"{SHUTTER}[facing=south,half=bottom,open=true]")
    for y in (26, 32):                   # And slits above the roofs
        for x, z in ((24, 43), (19, 38), (29, 38), (24, 33)):
            if y == 26 and z != 43:
                continue
            for h in range(3):
                d.set(x, y + h, z, BARS)


def tower_door(f, material="dark_oak"):
    """Through two walls, from the corridor of the main block."""
    for h in (1, 2, 3):
        for z in (32, 33):
            d.blocks.pop((25, f + h, z), None)
            d.set(25, f + h, z, f"{material}_door[facing=south,half={'lower' if h == 1 else 'upper'},hinge=left,open=true]" if h < 3 and z == 33 else CREAM if h == 3 else "air")
            if h < 3 and z == 32:
                d.blocks.pop((25, f + h, z), None)


def storeys():
    for f, top in ((0, 7), (7, 12), (12, 17), (17, 22)):
        corridor(25, 63, f, top)
        for v1, v2 in ((21, 28), (32, 39)):
            party(M1, v1, v2, f, top)
            party(M2, v1, v2, f, top)
        for y in range(f + 4, top):      # Arches where the wings begin
            for x in (M1, M2):
                for v in (29, 30, 31):
                    p(x, y, v, DARK if y == f + 4 else CREAM)
        for v in (29, 31):
            for h in range(1, 4):
                p(M1, f + h, v, TIMBER) if f else None
                p(M2, f + h, v, TIMBER) if f else None
        party(28, 22, 27, f, top)        # Shafts and stairs
        party(53, 22, 27, f, top)
        party(59, 22, 27, f, top)
        for x1, x2 in ((25, 28), (59, 63)):
            for x in range(x1, x2 + 1):
                for y in range(f + 1, top):
                    p(x, y, 25, CREAM)
        for y in range(f + 1, top):
            for v in (22, 23, 24):
                p(63, y, v, CREAM)
        if f:
            corridor(6, 23, f, top)
        if f > 7:
            corridor(65, 82, f, top)
    for f in (12, 17):
        for x in PIECES_N:
            party(x, 22, 27, f, f + 5)
        for x in PIECES_S:
            party(x, 33, 38, f, f + 5)
    for f in (7, 12, 17):
        party(17, 24, 27, f, f + 5)
        party(11, 24, 27, f, f + 5)
        party(11, 33, 36, f, f + 5)
    for f in (12, 17):
        for x in (71, 77):
            party(x, 24, 27, f, f + 5)
            party(x, 33, 36, f, f + 5)


def plaster():
    """The back of the tower, where it shows in the corridors."""
    for x in range(TX - 5, TX + 6):
        for z in range(TZ - 5, TZ + 1):
            if tower(x, z) and not tower(x, z, 4) and z - push(x) <= 33:
                for y in range(1, 22):
                    if d.get(x, y, z) in ("wall", "accent", "trim", "foundation") and y not in LEVELS:
                        d.set(x, y, z, DARK if y - 1 in LEVELS else CREAM)


def stairs_and_shafts():
    spiral(26, 23, (-14, -10, -5, 0, 7, 12, 17, 22))
    spiral(61, 23, (-14, -10, -5, 0, 7, 12, 17, 22))
    dogleg(54, (-10, -5, 0, 7, 12, 17, 22))
    # The chute for the laundry, from the top storey to a tub of water
    gone(63, -9, 25, 63, 20, 25)
    for y in range(-10, 21):
        for x, v in ((62, 25), (64, 25), (63, 24)):
            p(x, y, v, "waxed_cut_copper" if x == 62 or v == 24 else CREAM if y > 0 else "stone_bricks")
    p(63, -11, 25, "stone_bricks")
    p(63, -10, 25, "water")
    for f in (-10, -5, 0, 7, 12, 17):
        for y in range(f + 1, f + 3):    # Ways into the shafts, and the hatch of the chute
            gone(26, y, 25, 26, y, 25)
            gone(61, y, 25, 61, y, 25)
            p(63, y, 26, "birch_trapdoor[facing=south,half=bottom,open=true]" if y == f + 1 else "air") if f > -10 else None
        for x in (26, 61):
            way(x, "north", f, "spruce" if f else "spruce", sign=False) if f >= 0 else None
        # The guests' stairs open into the corridor in all their width
        if f >= 0:
            gone(54, f + 1, 28, 58, f + 4, 28)
            for x in (54, 58):
                pass
            for h in range(1, 5):
                p(56, f + h, 28, TIMBER)
            for x in range(54, 59):
                p(x, f + 4, 28, DARK) if x != 56 else None
    for f in (0, 7, 12, 17):             # What the maids left in the lobbies
        p(25, f + 1, 27, "barrel[facing=up]")
        p(28 - 1, f + 1, 27, "water_cauldron[level=1]" if f % 2 else "cauldron")
        p(60, f + 1, 27, "white_wool" if f else "barrel[facing=up]")
        p(60, f + 2, 27, "white_carpet" if f else "flower_pot")
        lamps(f + 4, (26, 26), (61, 26), (56, 24)) if f else lamps(5, (26, 26), (61, 26))


# ------------------------------------------------------------------------------------------------ Ground floor

def hall():
    x1, x2 = 36, 52
    gone(x1, 1, 22, x2, 11, 38)
    for x in (35, 53):
        for v in range(22, 39):
            for y in range(1, 12):
                p(x, y, v, DARK if y < 4 else "mangrove_planks" if y in (4, 7) else CREAM if (v - 22) % 4 else TIMBER)
    for x in range(x1, x2 + 1):
        for v in (21, 39):
            for y in range(1, 12):
                if d.get(x, y, v) == CREAM:
                    d.set(x, y, v, DARK if y < 4 else "mangrove_planks" if y in (4, 7) else CREAM)
    pb(x1, 0, 22, x2, 0, 38, lambda x, y, v: DARK if (x + v) % 2 else "spruce_planks")
    for f in (0, 7):                     # Ways into the corridors
        gone(35, f + 1, 29, 35, f + 3, 31)
        gone(53, f + 1, 29, 53, f + 3, 31)
    # Landing, flights on both sides, and the broad one back up to the gallery
    pb(x1, 4, 22, x2, 4, 24, DARK)
    for k, v in enumerate((28, 27, 26, 25)):
        for x in (36, 37, 38, 50, 51, 52):
            p(x, 1 + k, v, stairs("dark_oak", "north"))
            pb(x, 0, v, x, k, v, DARK) if x in (38, 50) else None
        for x in (38, 50):
            p(x, 2 + k, v, "dark_oak_fence")
        for x in (37, 51):
            p(x, 1 + k, v, stairs("mangrove", "north"))
    for x in (38, 50):
        for y in (1, 2, 3):
            p(x, y, 29, TIMBER if y < 3 else LAMP) if y != 1 else p(x, 1, 29, TIMBER)
    for k, v in enumerate((25, 26, 27)):
        for x in range(42, 47):
            p(x, 5 + k, v, stairs("dark_oak" if x in (42, 46) else "mangrove", "south"))
            p(x, 4 + k, v, stairs("dark_oak", "north", top=True))
        for x in (42, 46):
            p(x, 6 + k, v, "dark_oak_fence")
    for x in list(range(39, 42)) + list(range(47, 50)):
        p(x, 5, 24, "dark_oak_fence")
    for x in (41, 47):
        p(x, 5, 24, TIMBER)
        p(x, 6, 24, LAMP)
    pb(x1, 7, 28, x2, 7, 31, "floor")
    for x in range(x1, x2 + 1):
        p(x, 7, 32, log(TIMBER, "x"))
        p(x, 8, 32, "dark_oak_fence")
        if not 43 <= x <= 45:
            p(x, 8, 28, "dark_oak_fence") if not 42 <= x <= 46 else None
    for x in (40, 48):                   # Posts under the gallery, and on up to the beams
        for y in range(1, 12):
            p(x, y, 32, TIMBER)
        for y, out in ((6, 33), (11, 33)):
            p(x, y, 33, stairs("dark_oak", "north", top=True))
    for v in (25, 28, 32, 35, 38):
        for x in range(x1, x2 + 1):
            p(x, 11, v, log(TIMBER, "x"))
    for v in range(22, 39):
        p(44, 11, v, log(TIMBER, "z"))
    pb(x1, 12, 22, x2, 12, 38, "birch_planks")
    # The two fireplaces, one facing the other. One could stand in them, and in one somebody has
    for near, out, way_in in ((35, 1, "west"), (53, -1, "east")):
        back = near - out * 2
        for v in range(33, 38):
            for y in range(1, 12):
                for x in (near - out, near, near + out):
                    block = "foundation" if y < 6 else "trim" if y == 6 else "accent" if y < 9 else "wall"
                    if x == near + out and y > 6 and v in (33, 37):
                        block = None
                    if x == near + out and y == 7:
                        block = stairs("trim", way_in) if v not in (33, 37) else None
                    if block:
                        p(x, y, v, block)
            for y in range(1, 7):
                p(back, y, v, "foundation")
        for v in (34, 35, 36):
            for y in (1, 2, 3):
                for x in (near - out, near, near + out):
                    gone(x, y, v, x, y, v)
            p(near + out, 4, v, slab("trim", top=True) if v == 35 else stairs("trim", "north" if v == 34 else "south", top=True))
            for x in (near - out, near):
                p(x, 0, v, "blackstone")
                p(x, 4, v, "blackstone")
        for v in (34, 36):
            p(near - out, 1, v, "light_gray_carpet")
        p(near - out, 1, 35, "campfire[lit=false,facing=south]")
        p(near, 1, 35, "gray_carpet")
        for v in (33, 37):
            p(near + out * 2, 1, v, BARS)
        p(near + out, 7, 35, "trim") if False else None
        # Chairs around it, all turned to the ash
        for x, v, look in ((near + out * 4, 34, way_in), (near + out * 4, 36, way_in)):
            seat(x, 1, v, look, "mangrove")
        p(near + out * 4, 1, 35, "dark_oak_fence")
        p(near + out * 4, 2, 35, "white_candle[candles=3,lit=false]" if out > 0 else "red_carpet")
        p(near + out, 1, 38, "dark_oak_log[axis=x]")
        p(near + out, 1, 32, "barrel[facing=up]")
    gone(40, 1, 35, 40, 2, 35)
    # The desk under the stairs, and the board with a hook for every key but one
    for x in range(41, 48):
        p(x, 1, 27, "dark_oak_planks" if x % 2 else "mangrove_planks")
        p(x, 2, 27, "dark_oak_slab[type=bottom]") if x not in (43, 45) else None
        for y in (1, 2, 3):
            p(x, y, 23, DARK)
            if (x, y) != (45, 2):
                p(x, y, 24, "tripwire_hook[attached=false,facing=south]")
    for x in (41, 47):
        for v in (25, 26):
            if (x, v) != (47, 25):
                p(x, 1, v, "dark_oak_planks")
    p(43, 2, 27, "bell[attachment=floor,facing=south]")
    p(45, 2, 27, "potted_fern")
    seat(44, 1, 25, "south", "mangrove")
    # The carpet
    for x in range(40, 49):
        for v in range(33, 39):
            k = max(abs(x - 44), 0) + v
            p(x, 1, v, ("red", "black", "white", "orange")[(abs(x - 44) + (v % 6 if v % 6 < 3 else 6 - v % 6)) % 4] + "_carpet") if d.get(x, 1, v) is None else None
    for x in (36, 52):                   # Under the flights: luggage that was never sent on
        p(x, 1, 26, case("brown", "east"))
        p(x, 1, 25, case("red"))
        p(x, 2, 25, case("brown"))
        p(x, 1, 24, "hay_block")
        gone(x, 1, 27, x, 1, 27)
    p(37, 1, 25, case("light_gray"))
    # Lights: two great wheels of them
    for cx in (40, 48):
        for y in (9, 10):
            p(cx, y, 35, "iron_chain[axis=y]")
        for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            p(cx + a, 8, 35 + b, LAMP)
        p(cx, 8, 35, TIMBER)
    lamps(3, (40, 22), (48, 22))
    # Doors: south under the porch, north on both sides of the desk to the terrace
    for v in (39, 40):
        gone(43, 1, v, 45, 4, v)
    for h in (1, 2):
        half = "lower" if h == 1 else "upper"
        p(43, h, 39, f"dark_oak_door[facing=north,half={half},hinge=left,open=true]")
        p(45, h, 39, f"dark_oak_door[facing=north,half={half},hinge=right,open=true]")
    for x in (43, 44, 45):
        p(x, 3, 39, "red_stained_glass")
        p(x, 4, 39, "white_stained_glass" if x == 44 else "red_stained_glass")
        p(x, 5, 40, "trim")
    for a in (39, 48):
        for x in (a, a + 1):
            for v in (20, 21):
                gone(x, 1, v, x, 2, v)
            for h in (1, 2):
                p(x, h, 21, f"dark_oak_door[facing=south,half={'lower' if h == 1 else 'upper'},hinge={'right' if x == a else 'left'},open=false]")
            p(x, 3, 20, "trim")
    for x in (37, 51):
        p(x, 1, 22, "jungle_leaves[persistent=true]" if False else "barrel[facing=up]")


def ground_west():
    # Barber: three chairs before three mirrors
    r = Room(29, 34, "north", 0)
    pb(29, 0, 22, 34, 0, 27, lambda x, y, v: TILE if (x + v) % 2 else "black_concrete")
    pb(29, 1, 21, 34, 6, 21, lambda x, y, v: TILE if d.get(x, y, v) == CREAM else None)
    for i, x in enumerate((29, 31, 33)):
        p(x, 1, 22, "water_cauldron[level=2]" if i != 1 else "cauldron")
        p(x, 1, 24, "mangrove_stairs[facing=south,half=bottom]")
        p(x + 1, 1, 22, "smooth_quartz_slab[type=top]")
        p(x + 1, 2, 22, ("potted_cactus", "white_candle[candles=3,lit=false]", "flower_pot")[i])
    p(34, 1, 27, "dark_oak_stairs[facing=east,half=bottom]")
    p(34, 1, 26, "dark_oak_stairs[facing=east,half=bottom]")
    p(29, 1, 27, "white_wool")
    p(29, 2, 27, "white_carpet")
    p(30, 1, 24, "brown_carpet")
    p(32, 1, 25, "yellow_carpet")
    lamps(6, (30, 24), (33, 24))
    way(32, "north", 0)
    for y in range(1, 4):                # The pole by the door
        p(30, y, 29, ("red_terracotta", "white_terracotta", "red_terracotta")[y - 1]) if y > 1 else None
    p(30, 1, 29, "white_terracotta")
    # The porter's room
    pb(33, 1, 33, 33, 6, 37, "foundation")
    for y, f in ((1, "brown"), (2, "red"), (3, "brown")):
        for v in (33, 34, 36):
            p(29, y, v, None)
    pb(33, 1, 38, 34, 6, 38, "foundation")
    for x in (30, 31, 32):
        p(x, 1, 38, "barrel[facing=north]") if x != 31 else p(x, 1, 38, "dark_oak_stairs[facing=south,half=top]")
    for v in (34, 35, 36, 37):
        for y in (1, 2, 3):
            p(30, y, v, "barrel[facing=east]" if (v + y) % 3 else case(("brown", "red", "light_gray")[(v + y) % 2], "east"))
    seat(31, 1, 37, "south")
    p(31, 2, 38, "white_candle[candles=2,lit=false]")
    d.loot(32, 2, 38, "office", "north")
    way(31, "south", 0)
    lamps(6, (31, 35))
    tower_door(0)
    # Smoking room, round and dark, in the foot of the tower
    for x in range(TX - 4, TX + 5):
        for z in range(TZ - 4, TZ + 5):
            if tower(x, z, 4):
                d.set(x, 0, z, DARK)
                if tower(x, z, 3):
                    d.set(x, 1, z, "green_carpet" if not tower(x, z, 2) else "brown_carpet")
    for x, z, look in ((21, 36, "east"), (21, 40, "east"), (27, 36, "west"), (27, 40, "west"), (23, 42, "north"), (25, 42, "north")):
        seat(x, 1, z, look, "crimson" if x < 24 else "dark_oak")
    d.set(24, 1, 38, "dark_oak_fence")
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(24 + a, 1, 38 + b, "dark_oak_slab[type=top]")
    d.set(24, 2, 38, "decorated_pot[facing=south]")
    d.set(23, 2, 38, "white_candle[candles=1,lit=false]")
    d.set(20, 1, 38, "barrel[facing=east]")
    d.set(20, 2, 38, "flower_pot")
    d.set(28, 1, 38, "bookshelf")
    d.set(28, 2, 38, "potted_dead_bush")
    d.set(24, 6, 38, LAMP)
    d.set(24, 5, 38, "iron_chain[axis=y]")
    d.set(24, 4, 38, LAMP)


PLATE = "heavy_weighted_pressure_plate"


def long_table(x, v1, v2):
    for v in range(v1, v2 + 1):
        ends = v in (v1, v2) or (v - v1) % 5 == 0
        p(x, 1, v, "quartz_block" if ends else "smooth_quartz_slab[type=top]")
        for side, look in ((-1, "east"), (1, "west")):
            xx = x + side
            p(xx, 1, v, stairs("mangrove", opposite(look)))
        p(x, 2, v, PLATE)


def dining():
    """Laid for a hundred: eighty here and twenty among the palms. One more sat by himself, and was the last."""
    gone(6, 1, 24, 23, 6, 31)
    gone(6, 1, 32, 17, 6, 36)
    for x in range(18, 24):
        for y in range(1, 7):
            p(x, y, 32, CREAM) if not tower(x, 32 + push(x)) else None
    for v in range(32, 37):
        for y in range(1, 7):
            p(18, y, v, CREAM)
    pb(6, 0, 24, 23, 0, 36, lambda x, y, v: ("spruce_planks" if (x // 2 + v // 2) % 2 else "floor") if d.get(x, 0, v + push(x)) == "floor" else None)
    for x, v in [(a, b) for a in range(W1, M1 + 1) for b in range(23, 38)]:
        for y in (1, 2):
            if d.get(x, y, v + push(x)) == CREAM:
                p(x, y, v, "mangrove_planks")
    long_table(7, 25, 35)
    long_table(11, 25, 35)
    long_table(15, 27, 35)
    long_table(19, 25, 31)
    for v in range(24, 37):
        for x in (9, 13):
            p(x, 1, v, "red_carpet")
    for v in range(24, 32):
        p(17, 1, v, "red_carpet")
    # A candle or a flower every few places, on the next block of the table, would hide the plates: they hang above instead
    for x in (9, 13):
        for v in (27, 33):
            p(x, 6, v, "iron_chain[axis=y]")
            p(x, 5, v, LAMP)
    for x, v in ((17, 28), (21, 28)):
        p(x, 6, v, "iron_chain[axis=y]")
        p(x, 5, v, LAMP)
    # The one table
    p(22, 1, 25, "dark_oak_fence")
    p(22, 2, 25, "cake[bites=4]")
    p(23, 1, 25, "dark_oak_stairs[facing=east,half=bottom]")
    p(22, 1, 24, "dark_oak_fence")
    p(22, 2, 24, "white_candle[candles=3,lit=false]")
    p(21, 1, 24, "white_carpet")
    # Side boards along the wall to the tower
    for x in (20, 21, 22):
        pass
    p(23, 1, 27, "barrel[facing=west]")
    p(23, 2, 27, "decorated_pot[facing=west]")
    p(17, 1, 36, "barrel[facing=north]")
    for h in (1, 2):                     # Double doors from the corridor, and a small one for the servants
        half = "lower" if h == 1 else "upper"
        p(24, h, 29, f"dark_oak_door[facing=west,half={half},hinge=right,open=true]")
        p(24, h, 31, f"dark_oak_door[facing=west,half={half},hinge=left,open=true]")
        p(24, h, 27, f"spruce_door[facing=west,half={half},hinge=left,open=false]")
    for v in (29, 30, 31):
        p(24, 3, v, "red_stained_glass")
    gone(25, 1, 27, 25, 2, 27)
    for h in (1, 2):
        for v in (22, 23):               # To the winter garden
            gone(19, h, v, 20, h + 1, v)
        for x in (19, 20):
            p(x, h, 23, f"birch_door[facing=north,half={'lower' if h == 1 else 'upper'},hinge={'left' if x == 19 else 'right'},open={'true' if x == 19 else 'false'}]")
    for x in (19, 20):
        p(x, 0, 21, "foundation")


def skis():
    """A hundred pairs, in three tiers. The gap is where the door is, and one pair stands on the other side of it."""
    r = Room(54, 63, "south", 0)
    pb(54, 0, 33, 63, 0, 38, lambda x, y, v: "smooth_stone" if (x + v) % 3 else "stone_bricks")
    kinds = ["crimson", "mangrove", "spruce", "birch", "dark_oak", "crimson", "acacia"]
    count = 0
    spots = []
    for y in (1, 3, 5):
        spots += [(x, y, 33) for x in range(57, 64) if x not in (59, 60)]
        spots += [(x, y, 35) for x in range(57, 63) if x != 59]
        spots += [(x, y, 36) for x in range(57, 63) if x != 59]
        spots += [(63, y, v) for v in (34, 35, 36, 37)]
    spots += [(x, y, 38) for y in (1,) for x in (56, 57, 61, 62)]
    spots += [(x, y, 38) for y in (1, 3, 5) for x in (54, 55, 58, 60, 63)]
    for v in (33, 34, 35, 36, 37):
        spots += [(56, y, v) for y in (1, 3, 5)]
    spots += [(62, y, 34) for y in (1, 3, 5)] + [(62, y, 37) for y in (1, 3, 5)] + [(57, y, 37) for y in (3, 5)]
    for x, y, v in spots:
        if count == 99:
            break
        if d.get(x, y, v) is not None or (v == 38 and y == 5 and False):
            continue
        kind = kinds[(x * 5 + y * 3 + v * 7) % len(kinds)]
        p(x, y, v, f"{kind}_fence[east=false,north=false,south=false,west=false]")
        if y == 1 or True:
            p(x, y + 1, v, f"dark_oak_trapdoor[facing={'north' if v > 34 else 'south'},half=bottom,open=false]") if False else None
            p(x, y + 1, v, f"{kind}_fence[east=false,north=false,south=false,west=false]")
        count += 1
    p(59, 1, 37, None)
    d.set(61, 1, 42, "crimson_fence[east=false,north=false,south=false,west=false]")
    d.set(61, 2, 42, "crimson_fence[east=false,north=false,south=false,west=false]")
    print("pairs of skis:", count + 1)
    way(59, "south", 0)
    for v in (39, 40):
        gone(59, 1, v, 59, 3, v)
    for h in (1, 2):
        p(59, h, 39, f"spruce_door[facing=north,half={'lower' if h == 1 else 'upper'},hinge=left,open=false]")
    p(59, 3, 39, "trim")
    lamps(6, (59, 35))
    p(61, 1, 34, "barrel[facing=up]")
    for x in (57, 58):
        p(x, 1, 34, "brown_carpet")


def ballroom():
    x1, x2 = 65, 82
    gone(x1, 1, 24, x2, 11, 36)
    for x in (M2, E2 - 1):
        for v in range(23, 38):
            for y in range(1, 12):
                if d.get(x, y, v + push(x)) == CREAM:
                    p(x, y, v, "mangrove_planks" if y < 3 else "gold_block" if False else CREAM)
    for x in range(M2 + 1, E2):
        for v in (23, 37):
            for y in range(1, 12):
                if d.get(x, y, v + push(x)) == CREAM:
                    p(x, y, v, "mangrove_planks" if y < 2 else "smooth_quartz" if y in (6, 7, 11) else CREAM)
    pb(x1, 0, 24, x2, 0, 36, lambda x, y, v: ("spruce_planks", "birch_planks", "dark_oak_planks", "birch_planks")[(abs(x - 71) + abs(v - 30)) % 4])
    # Stage, with its curtain half drawn
    pb(77, 1, 24, 82, 1, 36, DARK)
    for v in (29, 30, 31):
        p(76, 1, v, stairs("dark_oak", "east"))
    for v in range(24, 37):
        for y in range(2, 12):
            if y > 8 or v < 27 or v > 34 or y > 6 and v in (27, 28, 33, 34):
                p(77, y, v, "red_wool" if (v + y // 9) % 3 else "red_concrete")
        p(77, 11, v, DARK)
        for y in range(2, 11):
            p(82, y, v, "black_wool" if y < 11 else None) if v not in (29, 30, 31) or y > 4 else None
    for v in (29, 30, 31):
        gone(82, 2, v, 82, 4, v)
    for x in range(78, 82):
        p(x, 11, 30, LAMP)
    # A grand piano, its lid up, stands for the band, a chair on its side
    for x, v in ((79, 26), (80, 26), (79, 27), (80, 27), (80, 28)):
        p(x, 2, v, "polished_blackstone_slab[type=top]")
    p(81, 2, 26, "polished_blackstone")
    p(81, 3, 26, "dark_oak_trapdoor[facing=west,half=bottom,open=true]")
    p(79, 2, 28, "dark_oak_stairs[facing=south,half=bottom]")
    p(79, 3, 27, "white_carpet")
    for x, v in ((79, 33), (80, 34), (79, 35), (81, 32)):
        p(x, 2, v, stairs("dark_oak", "east"))
    for x, v in ((78, 32), (78, 35), (80, 33)):
        p(x, 2, v, "lectern[facing=west]")
    p(81, 2, 35, "note_block")
    p(81, 2, 34, "note_block")
    # The trap in the boards, for whoever had to vanish
    gone(80, 1, 30, 80, 1, 30)
    p(80, 1, 30, "dark_oak_trapdoor[facing=west,half=top,open=true]")
    for y in range(-4, 1):
        p(80, y, 30, "ladder[facing=west]")
        p(81, y, 30, DARK)
    # The bar, along the south wall
    for x in range(67, 75):
        p(x, 1, 33, "mangrove_planks" if x % 2 else DARK)
        p(x, 2, 33, "dark_oak_slab[type=bottom]")
        for y in (1, 2, 3, 4):
            if d.get(x, y, 37 + push(x)) != GLASS or y == 1:
                p(x, y, 36, "barrel[facing=north]" if y == 1 else "bookshelf" if False else "dark_oak_slab[type=top]" if y == 2 else "decorated_pot[facing=north]" if y == 3 and x % 2 else "red_candle[candles=3,lit=false]" if y == 3 else None) if x not in (68, 69) else None
    for x in (67, 69, 71, 73):
        p(x, 1, 32, "dark_oak_fence")
        p(x, 2, 32, "red_carpet")
    p(70, 3, 33, "white_candle[candles=1,lit=false]")
    p(72, 3, 33, "flower_pot")
    p(74, 1, 35, "barrel[facing=west]")
    gone(74, 1, 34, 74, 2, 34)
    # Small tables along the windows
    for x in (67, 70, 73):
        p(x, 1, 25, "dark_oak_fence")
        p(x, 2, 25, "white_carpet")
        seat(x - 1, 1, 25 + push(x - 1), "east", "mangrove")
        seat(x + 1, 1, 25 + push(x + 1), "west", "mangrove")
    for x, v, c in ((70, 29, "pink"), (72, 30, "yellow"), (69, 31, "light_blue"), (73, 28, "pink"), (74, 31, "yellow"), (71, 27, "light_blue"), (68, 28, "yellow")):
        p(x, 1, v, c + "_carpet")
    # Galleries: across the west end, and along the windows over the bar
    pb(65, 7, 24, 67, 7, 36, DARK)
    pb(68, 7, 34, 76, 7, 36, DARK)
    for v in range(24, 34):
        p(67, 8, v, "dark_oak_fence")
        p(67, 6, v, stairs("dark_oak", "west", top=True))
    for x, z in along(67, 76, 34):
        d.set(x, 8, z, "dark_oak_fence")
        d.set(x, 7, z, DARK)
    for v in (35, 36):
        p(76, 8, v, "dark_oak_fence")
    for x, v in ((67, 24), (67, 28), (67, 33), (71, 34), (76, 34)):
        for y in range(1, 7):
            p(x, y, v, TIMBER) if d.get(x, y, v + push(x)) in (None, stairs("dark_oak", "west", top=True)) or y > 3 else None
    for v in (26, 35):
        seat(66, 8, v + push(66), "east", "mangrove")
    for x in (70, 74):
        seat(x, 8, 35 + push(x), "north", "mangrove")
    # Three crowns of light
    for cx in (70, 74):
        v = 29
        for y in (10, 11):
            p(cx, y, v, "iron_chain[axis=y]")
        z = v + push(cx)
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            d.set(cx + a, 9, z + b, LAMP if a or b else "gold_block" if False else "smooth_quartz")
    for h in (1, 2):
        half = "lower" if h == 1 else "upper"
        p(64, h, 29, f"dark_oak_door[facing=east,half={half},hinge=left,open=true]")
        p(64, h, 31, f"dark_oak_door[facing=east,half={half},hinge=right,open=true]")
    for v in (29, 30, 31):
        p(64, 3, v, "red_stained_glass")


# ------------------------------------------------------------------------------------------------ The storeys above

def first_floor():
    f = 7
    # Billiards
    r = Room(29, 34, "north", f, paper="green_terracotta")
    for x in (31, 32):
        for v in (23, 24, 25):
            p(x, f + 1, v, "green_wool" if (x, v) != (31, 24) else "green_wool")
    p(31, f + 2, 24, "red_candle[candles=1,lit=false]")
    p(32, f + 2, 25, "white_candle[candles=1,lit=false]")
    p(31, f + 4, 24, LAMP)
    p(32, f + 4, 24, LAMP)
    for v in (23, 24, 25):
        p(34, f + 1, v, "dark_oak_fence[east=true,north=false,south=false,west=false]") if v != 24 else p(34, f + 1, v, "barrel[facing=west]")
        p(34, f + 2, v, "dark_oak_fence[east=true,north=false,south=false,west=false]") if v != 24 else p(34, f + 2, v, "white_candle[candles=2,lit=false]")
    r.chair(0, 0, "<r>", "crimson")
    r.chair(0, 1, "<r>", "crimson")
    way(32, "north", f)
    # Writing room
    r = Room(30, 34, "south", f, paper="light_blue_terracotta")
    for i, j in ((0, 1), (0, 3), (4, 1), (4, 3)):
        r.put(i, 1, j, f"dark_oak_stairs[facing={'<l>' if i == 0 else '<r>'},half=top]")
        r.put(i, 2, j, "white_candle[candles=2,lit=false]" if j == 1 else "white_carpet")
        r.chair(1 if i == 0 else 3, j, "<l>" if i == 0 else "<r>", "mangrove")
    r.put(2, 1, 5, "dark_oak_planks")
    r.put(2, 2, 5, "potted_dead_bush")
    light(r)
    r.rug("blue", "white", 2, 1, 2, 4)
    way(32, "south", f)
    # Music, in the tower, with windows on the whole of the mountain
    tower_door(f)
    for x in range(TX - 4, TX + 5):
        for z in range(TZ - 4, TZ + 5):
            if tower(x, z, 4):
                d.set(x, f, z, "birch_planks" if (x + z) % 2 else "spruce_planks")
    for x, z in ((26, 39), (27, 39), (26, 40), (27, 40), (26, 41)):
        d.set(x, f + 1, z, "polished_blackstone_slab[type=top]")
    d.set(26, f + 2, 40, "white_carpet")
    d.set(25, f + 1, 40, "dark_oak_stairs[facing=west,half=bottom]")
    for x, z, look in ((21, 36, "east"), (21, 38, "east"), (21, 40, "east"), (22, 37, "east"), (22, 39, "east"), (23, 36, "south")):
        seat(x, f + 1, z, look, "birch")
    d.set(24, f + 1, 41, "lectern[facing=west]")
    d.set(22, f + 1, 41, "note_block")
    d.set(28, f + 1, 37, "jukebox")
    d.set(28, f + 1, 36, "bookshelf")
    d.set(24, f + 4, 38, LAMP)
    # Library, shelves to the ceiling, and a reader's chair in the window
    party(61, 33, 38, f, 12, DARK)
    r = Room(54, 60, "south", f)
    for y in range(f + 1, f + 5):
        for v in range(33, 39):
            p(54, y, v, "bookshelf" if v not in (35,) or y > f + 2 else "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
            p(60, y, v, "bookshelf" if (v, y) not in ((36, f + 1), (36, f + 2)) else DARK)
        for x in (55, 59):
            p(x, y, 33, "bookshelf")
            p(x, y, 38, "bookshelf") if d.get(x, y, 39) == CREAM or x == 59 else None
    for v in (34, 35, 36):
        p(57, f + 1, v, "bookshelf" if v != 35 else DARK)
        p(57, f + 2, v, "dark_oak_slab[type=bottom]" if v != 35 else "lectern[facing=south]")
    seat(57, f + 1, 38, "north", "mangrove")
    d.loot(56, f + 1, 38, "books", "north")
    p(58, f + 1, 34, "ladder[facing=west]") if False else None
    for x, v in ((56, 34), (56, 35), (56, 36), (56, 37), (58, 34), (58, 35), (58, 36), (57, 37), (58, 37)):
        p(x, f + 1, v, "red_carpet") if d.get(x, f + 1, v) is None else None
    lamps(f + 4, (56, 35), (58, 35))
    way(57, "south", f)
    # Behind the plain door: a broom, a bucket, and stairs that are on no plan
    for h in (1, 2):
        p(62, f + h, 32, f"spruce_door[facing=south,half={'lower' if h == 1 else 'upper'},hinge=left,open=false]")
    for v in range(33, 39):
        for y in range(f + 1, 12):
            p(62 if False else 63, y, v, None)
    d.flight(63, f + 1, 33, "south", 5, material="spruce", under="spruce_planks")
    p(62, f + 1, 38, "cauldron")
    p(62, f + 1, 37, "barrel[facing=north]")
    p(62, f + 2, 37, "white_carpet")
    for x, side in ((20, "north"), (14, "north"), (8, "north"), (14, "south"), (8, "south")):
        way(x, side, f)
    guests(f, [(18, 23, "north", "left", "red", True), (12, 16, "north", "made", "light_blue", False), (6, 10, "north", "sheets", "white", False),
               (12, 16, "south", "skis", "green", True), (6, 10, "south", "writer", "brown", False)])


def guests(f, rooms):
    for n, (x1, x2, side, state, colour, flip) in enumerate(rooms):
        r = Room(x1, x2, side, f, flip, PAPERS[(n * 3 + f) % len(PAPERS)])
        if state == "bath":
            bathroom(r)
        elif state.startswith("suite"):
            suite(r, colour, state)
        else:
            bedroom(r, state, colour, double=n % 3 != 1)


def second_floor():
    f = 12
    for x in (32, 38, 44, 50):
        way(x, "north", f)
        way(x, "south", f)
    for x in (20, 14, 8):
        way(x, "north", f)
    for x in (14, 8):
        way(x, "south", f)
    for x in (68, 74, 80):
        way(x, "north", f)
        way(x, "south", f)
    guests(f, [(29, 34, "north", "made", "red", False), (36, 40, "north", "honeymoon", "pink", False), (42, 46, "north", "packed", "yellow", True), (48, 52, "north", "made", "light_blue", False),
               (30, 34, "south", "writer", "gray", True), (36, 40, "south", "made", "red", False), (42, 46, "south", "left", "orange", False), (48, 52, "south", "sick", "white", True),
               (18, 23, "north", "bath", "", False), (12, 16, "north", "skis", "green", False), (6, 10, "north", "packed", "purple", True),
               (12, 16, "south", "bare", "", False), (6, 10, "south", "made", "cyan", True),
               (65, 70, "north", "made", "red", False), (72, 76, "north", "sheets", "", True), (78, 82, "north", "store", "", False),
               (66, 70, "south", "child", "yellow", False), (72, 76, "south", "left", "lime", True), (78, 82, "south", "made", "blue", False)])
    tower_suite(f, "red", "made")
    # ---- The room that has no number. On the corridor its lamp is there, and its place on the wall
    p(56, f + 4, 32, LAMP)
    for y in range(f + 1, f + 5):
        for v in range(33, 39):
            p(59, y, v, "bookshelf" if v > 36 else CREAM)
    gone(59, f + 1, 34, 59, f + 2, 34)
    r = Room(54, 58, "south", f, paper="birch_planks")
    r.bed(1, 2, "<l>", "white")
    r.put(0, 1, 1, DARK)
    r.put(0, 2, 1, "potted_lily_of_the_valley")
    r.put(0, 1, 3, DARK)
    r.put(0, 2, 3, "white_candle[candles=1,lit=false]")
    r.put(0, 1, 5, "bookshelf")
    r.put(0, 2, 5, "potted_azure_bluet")
    r.put(4, 1, 4, "mangrove_stairs[facing=<r>,half=bottom]")
    r.put(3, 1, 4, "dark_oak_fence")
    r.put(3, 2, 4, "white_carpet")
    r.put(2, 1, 4, "mangrove_stairs[facing=<l>,half=bottom]")
    r.put(4, 1, 5, "jukebox")
    r.put(4, 2, 5, "potted_red_tulip")
    r.put(1, 1, 5, "cake[bites=0]")
    r.put(2, 4, 5, "iron_chain[axis=y]")
    r.put(2, 3, 5, "lantern[hanging=true]")
    d.loot(54, f + 1, 33, "treasure", "south")
    r.rug("red", "white", 1, 0, 3, 3)
    # And what lies between it and the stairs: linen, and somebody's stool
    for y in (f + 1, f + 2, f + 3):
        for v in (36, 37):
            p(60, y, v, "white_wool" if (y + v) % 2 else "spruce_slab[type=top]")
    p(60, f + 1, 38, "spruce_stairs[facing=west,half=bottom]")
    p(61, f + 1, 38, "spruce_slab[type=top]")
    p(61, f + 2, 38, "white_candle[candles=4,lit=false]")
    p(61, f + 1, 33, "barrel[facing=south]")


def tower_suite(f, colour, state):
    tower_door(f)
    for z in (38, 39):
        d.bed(21, f + 1, z, "west", colour)
    for z in (37, 40):
        d.set(20, f + 1, z, DARK)
        d.set(20, f + 2, z, "white_candle[candles=2,lit=false]")
    d.set(27, f + 1, 41, "dark_oak_stairs[facing=east,half=top]")
    d.set(26, f + 1, 41, "mangrove_stairs[facing=west,half=bottom]")
    d.set(28, f + 1, 37, "water_cauldron[level=2]")
    d.set(28, f + 1, 39, "jukebox")
    d.set(24, f + 1, 42, "dark_oak_slab[type=top]")
    d.set(23, f + 1, 42, "mangrove_stairs[facing=east,half=bottom]" if False else "mangrove_stairs[facing=west,half=bottom]")
    d.set(22, f + 1, 35, DARK)
    d.set(22, f + 2, 35, DARK)
    for x in range(22, 27):
        for z in range(36, 41):
            if d.get(x, f + 1, z) is None:
                d.set(x, f + 1, z, f"{colour if (x + z) % 2 else 'white'}_carpet")
    d.set(24, f + 4, 38, LAMP)


def third_floor():
    f = 17
    # Two suites to the north, with the servants' passage of this storey behind them
    for x in (38, 50):
        way(x, "north", f)
    way(32, "north", f)
    for x in (32, 38, 44, 50, 56):
        way(x, "south", f)
    way(61, "south", f)
    way(20, "north", f)
    way(14, "north", f)
    for x in (14, 8):
        way(x, "south", f)
    for x in (68, 74, 80):
        way(x, "north", f)
        way(x, "south", f)
    gone(41, f + 1, 22, 41, 21, 27)
    gone(47, f + 1, 22, 47, 21, 27)
    for y in range(f + 1, 22):
        for v in range(22, 28):
            p(44, y, v, CREAM)
    for h in range(4):                   # The wall between the suites meets a window: a post
        p(44, f + 1 + h, 21, CREAM)
        p(44, f + 1 + h, 20, TIMBER)
    suite(Room(36, 43, "north", f, paper="smooth_red_sandstone"), "red", "suite")
    suite(Room(45, 52, "north", f, True, paper="cyan_terracotta"), "light_blue", "suite")
    guests(f, [(29, 34, "north", "bath", "", False), (30, 34, "south", "made", "orange", False), (36, 40, "south", "sheets", "", False), (42, 46, "south", "honeymoon", "red", True),
               (48, 52, "south", "packed", "gray", False), (54, 58, "south", "made", "white", True), (60, 63, "south", "bath", "", True),
               (18, 23, "north", "child", "lime", True), (12, 16, "south", "left", "yellow", False), (6, 10, "south", "sick", "white", False),
               (65, 70, "north", "writer", "brown", True), (72, 76, "north", "made", "green", False), (78, 82, "north", "painter", "", False),
               (66, 70, "south", "bare", "", True), (72, 76, "south", "skis", "red", False), (78, 82, "south", "packed", "purple", True)])
    tower_suite(f, "light_blue", "left")
    # Nursery
    for v in range(24, 28):
        for y in range(f + 1, 22):
            d.blocks.pop((11, y, v + push(11)), None)
    for x in range(6, 17):
        for v in range(24, 28):
            c = ("yellow", "light_blue", "pink", "lime")[(x // 2 + v // 2) % 4]
            p(x, f, v, "birch_planks")
            p(x, f + 1, v, c + "_carpet") if 8 <= x <= 14 and v < 27 else None
    for x, c in ((6, "yellow"), (8, "pink"), (10, "light_blue")):
        d.blocks.pop((x, f + 1, 24 + push(x)), None)
        d.blocks.pop((x, f + 1, 25 + push(x)), None)
        p(x, f + 1, 25, f"{c}_bed[facing=north,part=foot]")
        p(x, f + 1, 24, f"{c}_bed[facing=north,part=head]")
    for x, y, b in ((6, 1, "red_wool"), (6, 2, "yellow_wool"), (7, 1, "blue_wool"), (12, 1, "hay_block"), (13, 1, "lime_wool"), (13, 2, "orange_wool"), (13, 3, "red_wool")):
        p(x, f + y, 27 if x < 8 else 24, b)
    p(12, f + 2, 24, "carved_pumpkin[facing=south]")
    p(16, f + 1, 26, "birch_stairs[facing=east,half=bottom]")
    p(15, f + 1, 27, "rail[shape=east_west]") if False else None
    for x in (9, 10, 11, 12):
        d.blocks.pop((x, f + 1, 26 + push(x)), None)
    d.loot(16, f + 1, 27 + push(16), "home", "north")
    lamps(f + 4, (9, 26), (13, 26))
    # The ladder behind the wall, which once sent the children's supper up from the kitchen
    for y in range(-4, f + 4):
        for x, v in ((16, 24), (17, 24), (18, 24), (18, 25), (16, 25), (16, 26), (17, 26), (18, 26)):
            if y > 0 or v > 23:
                p(x, y, v, DARK if 0 < y < 7 else CREAM if y > 0 else "stone_bricks")
        p(17, y, 25, "ladder[facing=west]") if False else p(17, y, 25, "ladder[facing=south]")
    for y in (f + 1, f + 2):
        gone(16, y, 25, 16, y, 25)
    p(16, f + 1, 25, "birch_trapdoor[facing=west,half=bottom,open=true]") if False else None
    for y in (-4, -3):
        gone(17, y, 26, 17, y, 26)


def corridors():
    for f in (7, 12, 17):
        runner(6, 82 if f > 7 else 64, f)
        xs = list(range(8, 83, 6))
        for x in xs:
            if f == 7 and (x > 64 or 36 <= x <= 52):
                continue
            p(x, f + 5, 30, LAMP)
        for x, v in ((6, 29), (82, 31)):
            if f > 7 or x < 20:
                d.blocks.pop((x, f + 1, v + push(x)), None)
                p(x, f + 1, v, "mangrove_stairs[facing=" + ("west" if x < 40 else "east") + ",half=bottom]")
    runner(25, 34, 0)
    runner(54, 63, 0)
    for x in (28, 34, 54, 60):
        p(x, 7, 30, LAMP)


# ------------------------------------------------------------------------------------------------ Attics and tower

def attics():
    f = 22
    # Floorboards, and low walls that cut off the eaves in the north. Behind them one can walk the whole length of the house
    for x in range(W1 + 1, E2):
        for v in range(north(x) + 1, south(x)):
            z = v + push(x)
            if d.get(x, f, z) in (CREAM, None) and not (25 <= x <= 27 and v < 25) and not (60 <= x <= 62 and v < 25) and not 54 <= x <= 58 and not tower(x, z):
                d.set(x, f, z, "spruce_planks")
            k = 24 if main_block(x) else 26
            if v == k and not (25 <= x <= 28 or 53 <= x <= 63):
                for y in range(f + 1, f + 9):
                    if d.get(x, y, z) is None:
                        d.set(x, y, z, "spruce_planks")
                    else:
                        break
    for x in (M1, M2):
        for v in (29, 30, 31):
            gone(x, f + 1, v, x, f + 3, v)
            p(x, f + 4, v, log(TIMBER, "z"))
    for x in (22, 8, 66, 81):            # Small doors into the eaves
        for h in (1, 2):
            p(x, f + h, 26, f"spruce_door[facing=north,half={'lower' if h == 1 else 'upper'},hinge=left,open={'true' if x in (22, 81) else 'false'}]")
    for h in (1, 2):
        p(51, f + h, 24, f"spruce_door[facing=north,half={'lower' if h == 1 else 'upper'},hinge=left,open=false]")
        gone(28, f + h, 23, 28, f + h, 23)
    for x, z in ((28, 22), (28, 24)):
        for y in (f + 1, f + 2, f + 3):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "spruce_planks")
    for x in (25, 26, 27):               # Rails around the heads of the stairs
        p(x, f + 1, 25, BARS) if x != 26 else None
    for x in (60, 62, 63):
        p(x, f + 1, 25, BARS)
    for v in range(22, 26):
        p(59, f + 1, v, BARS)
    for v in range(22, 28):
        p(53, f + 1, v, BARS)
    for x in (54, 55, 56):
        p(x, f + 1, 28, BARS)
    # Collar beams
    for x in range(28, 63, 5):
        for v in range(24, 37):
            if d.get(x, 29, v) is None:
                p(x, 29, v, log(TIMBER, "z"))
        p(x, 28, 30, LAMP)
    for x in (9, 15, 21, 68, 74, 80):
        for v in range(26, 35):
            if d.get(x, 28, v + push(x)) is None:
                p(x, 28, v, log(TIMBER, "z"))
        p(x, 27, 30, LAMP)
    # Trunks, hundreds of them
    for x in range(29, 53):
        for v in (25, 26, 27, 34, 35, 36):
            if tower(x, v) or d.get(x, f + 1, v) is not None or dice.random() < 0.25 or x in (51, 44):
                continue
            tall = dice.choice((1, 1, 2, 2, 3)) if v in (25, 26, 35, 36) else 1
            for h in range(tall):
                y = f + 1 + h
                if d.get(x, y, v) is None and d.get(x, y + 1, v) is None:
                    d.set(x, y, v, dice.choice((case("brown"), case("brown", "south"), case("red", "north"), case("gray"), "barrel[facing=up]", "barrel[facing=south]", "dark_oak_planks", case("light_gray", "east"))))
    for x in (34, 48):
        d.set(x, f + 1, 25, case("gray", "south"))
        d.set(x, f + 2, 25, case("brown"))
    d.loot(44, f + 1, 37, "home", "north")
    d.set(43, f + 1, 37, "dark_oak_stairs[facing=west,half=bottom]")
    # West: where the maids slept, eight beds under the slope
    for x in range(7, 23, 3):
        if tower(x, 35 + push(x)):
            continue
        for h in (1,):
            p(x, f + 1, 34, f"{'white' if x % 2 else 'light_gray'}_bed[facing=south,part=foot]")
            p(x, f + 1, 35, f"{'white' if x % 2 else 'light_gray'}_bed[facing=south,part=head]") if push(x) == push(x) else None
        p(x + 1, f + 1, 35, "barrel[facing=up]")
        p(x + 1, f + 2, 35, "white_candle[candles=1,lit=false]") if d.get(x + 1, f + 2, 35 + push(x + 1)) is None else None
    for x in (10, 13, 16, 19):
        p(x, f + 1, 27, "spruce_planks")
        p(x, f + 2, 27, "spruce_trapdoor[facing=south,half=bottom,open=false]")
    p(7, f + 1, 28, "cauldron")
    p(7, f + 1, 29, "water_cauldron[level=1]")
    # East: what the guests left behind, and the house itself, as large as a table, with every chimney
    for x in range(74, 82):
        for v in (28, 32, 33, 34):
            if dice.random() < 0.6 and d.get(x, f + 1, v + push(x)) is None:
                p(x, f + 1, v, dice.choice(("crimson_fence[east=false,north=false,south=false,west=false]", case("red", "north"), "barrel[facing=up]", "mangrove_stairs[facing=east,half=top]", "white_wool", "hay_block", case("brown"), "note_block")))
    z = 31 + push(68)
    for x in range(66, 73):
        d.set(x, f + 1, z, DARK)
        d.set(x, f + 1, z + 1, DARK)
    for x in range(66, 73):
        d.set(x, f + 2, z, "bricks" if x not in (67,) else "sandstone")
        d.set(x, f + 3, z, "deepslate_tile_slab[type=bottom]" if x % 3 else "deepslate_tile_stairs[facing=north,half=bottom]")
    d.set(67, f + 3, z, "sandstone_wall")
    d.set(67, f + 4, z, "deepslate_tile_wall")
    for x in range(66, 73):
        d.set(x, f + 2, z + 1, "white_carpet" if x not in (66, 71) else "moss_carpet")
    d.set(70, f + 2, z + 1, "light_blue_carpet")


def lookout():
    """Inside the tower: a pendulum above a ring of pegs, a stair along the wall, and the telescope."""
    tower_door(22, "spruce")
    d.box(TX - 4, 23, TZ - 4, TX + 4, 23, TZ - 4, None)
    start, pace, rise = 300, 12.5, 36
    for x in range(TX - 4, TX + 5):
        for z in range(TZ - 4, TZ + 5):
            if not tower(x, z, 4):
                continue
            a = (math.degrees(math.atan2(z - TZ, x - TX)) - start) % 360
            r = max(abs(x - TX), abs(z - TZ), (abs(x - TX) + abs(z - TZ)) / 1.5)
            if r > 2.4:
                for turn in (0, 1):
                    k = int((a + 360 * turn) / pace)
                    if k >= rise:
                        continue
                    h = k + 1            # In halves above the floor
                    y = 22 + (h + 1) // 2
                    edge = r < 3.3
                    d.set(x, y, z, slab("dark_oak") if h % 2 else DARK if edge else slab("dark_oak", top=True))
                    if edge and k > 1:
                        d.set(x, y, z, slab("dark_oak") if h % 2 else DARK)
                        if k < rise - 1:
                            d.set(x, y + 1, z, "dark_oak_fence")
                    if y >= 37 or k >= 26:
                        for up in range(y + 1, 41):
                            if up == 40 or up > y + 1 or not edge:
                                d.blocks.pop((x, up, z), None)
    # The opening in the floor of the lookout, with its rail
    for x in range(TX - 4, TX + 5):
        for z in range(TZ - 4, TZ + 5):
            if tower(x, z, 4):
                a = (math.degrees(math.atan2(z - TZ, x - TX)) - start) % 360
                r = max(abs(x - TX), abs(z - TZ), (abs(x - TX) + abs(z - TZ)) / 1.5)
                hollow = r > 2.4 and (a < 88 or a > 322)
                if d.get(x, 40, z) is None and not hollow:
                    d.set(x, 40, z, "floor")
                if r <= 2.4:
                    d.set(x, 40, z, "floor")
                    if r > 1.4 and (a < 92 or a > 316):
                        d.set(x, 41, z, "dark_oak_fence")
    # Pendulum
    for y in range(26, 40):
        d.set(TX, y, TZ, "iron_chain[axis=y]")
    d.set(TX, 39, TZ, TIMBER)
    d.set(TX, 25, TZ, "waxed_copper_block")
    d.set(TX, 24, TZ, "lightning_rod[facing=down]")
    for x in range(TX - 2, TX + 3):
        for z in range(TZ - 2, TZ + 3):
            r = math.hypot(x - TX, z - TZ)
            d.set(x, 22, z, "polished_blackstone" if r < 1 else "smooth_quartz" if r < 2.3 else DARK)
            if 1.9 < r < 2.3:
                d.set(x, 23, z, "white_candle[candles=1,lit=false]") if (x, z) != (26, 39) else None
    d.set(25, 23, 40, None)
    # The room with the telescope
    for x, z in ((21, 40), (21, 41)):
        pass
    d.set(24, 41, 41, "dark_oak_fence")
    d.set(24, 42, 41, "waxed_cut_copper")
    d.set(24, 42, 42, "lightning_rod[facing=south]")
    d.set(24, 42, 40, "lightning_rod[facing=south]")
    for x, z in ((20, 37), (20, 38)):
        d.set(x, 41, z, "dark_oak_stairs[facing=west,half=top]")
    d.set(20, 42, 37, "white_carpet")
    d.set(20, 42, 38, "white_candle[candles=2,lit=false]")
    d.set(21, 41, 37, "mangrove_stairs[facing=east,half=bottom]")
    d.loot(22, 41, 42, "books", "north")
    d.set(21, 41, 41, "bookshelf")
    d.set(22, 41, 36, "bookshelf")
    d.set(TX, 47, TZ, "iron_chain[axis=y]")
    d.set(TX, 48, TZ, TIMBER)
    for a, b in ((1, 0), (2, 0), (3, 0), (-1, 0), (-2, 0), (-3, 0)):
        d.set(TX + a, 48, TZ + b, log(TIMBER, "x"))
    d.set(TX, 46, TZ, LAMP)


# ------------------------------------------------------------------------------------------------ Below

def cellars():
    brick = mix("stone_bricks", "stone_bricks", "stone_bricks", "cracked_stone_bricks")
    white = lambda x, y, v: "white_concrete" if y > -3 or y in (-8, -7, -6) else "light_gray_concrete"
    # ---- First storey down
    f, top = -5, 0
    cell(6, 29, 82, 31, f, top, "smooth_stone", white)
    cell(25, 26, 27, 27, f, top, "smooth_stone", white)
    cell(60, 26, 63, 27, f, top, "smooth_stone", white)
    cell(6, 24, 15, 36, f, top, lambda x, y, v: TILE if (x + v) % 2 else "light_gray_concrete", lambda x, y, v: TILE)
    cell(16, 24, 17, 27, f, top, TILE, TILE)
    cell(19, 24, 23, 27, f, top, "smooth_stone", lambda x, y, v: TILE)
    cell(30, 33, 34, 37, f, top, "floor", lambda *_: DARK)
    cell(36, 33, 46, 38, f, top, "floor", lambda x, y, v: DARK if y < -3 else "white_terracotta")
    cell(48, 33, 52, 37, f, top, "smooth_stone", white)
    cell(54, 33, 63, 38, f, top, "cobblestone", brick)
    cell(66, 24, 71, 27, f, top, "smooth_stone", white)
    cell(66, 33, 71, 36, f, top, "floor", lambda *_: "pink_terracotta")
    cell(73, 24, 82, 36, f, top, "spruce_planks", lambda *_: "spruce_planks")
    gone(73, f + 1, 28, 82, top - 1, 32)
    gone(6, f + 1, 28, 15, top - 1, 32)
    for x, v1 in ((73, 29), (16, 29)):
        for v in (29, 30, 31):
            gone(x - 1 if x == 73 else x, f + 1, v, x - 1 if x == 73 else x, top - 1, v)
    for x in range(8, 82, 6):
        p(x, 0, 30, LAMP)
    for x in range(18, 73):              # Pipes under the ceiling
        p(x, -1, 29, "waxed_cut_copper" if x % 7 else "waxed_copper_block") if x not in (32, 41) else p(x, -1, 29, "waxed_cut_copper")
    # Windows of the cellar storeys, where they look out of the rock
    for x1, x2 in ((13, 14), (19, 20), (68, 69), (74, 75)):
        window(x1, x2, -3, -2, "north", shutters=False)
    window(55, 57, 0, 2, "north", shutters=False, sill=False)
    window(55, 57, -5, -3, "north", shutters=False, sill=False)
    for x in (55, 56, 57):
        p(x, -6, 20, "trim")
    # Kitchen: an island of ranges under a hood, sinks at the window, blocks for the butcher
    for v in range(27, 34):
        for x in (9, 10):
            p(x, f + 1, v, "blast_furnace[facing=west,lit=false]" if x == 9 and v % 2 else "smoker[facing=east,lit=false]" if x == 10 and v % 2 else "polished_blackstone")
            if v not in (27, 33):
                p(x, f + 2, v, "heavy_weighted_pressure_plate" if (x + v) % 3 == 0 else "cauldron" if (x + v) % 3 == 1 else None)
            p(x, -1, v, "waxed_cut_copper")
    for x in range(7, 15):
        p(x, f + 1, 36, "smooth_quartz_stairs[facing=south,half=top]" if x % 3 else "barrel[facing=north]")
        p(x, f + 3, 36, "dark_oak_slab[type=top]")
        if x % 2:
            p(x, f + 2, 36, ("decorated_pot[facing=north]", "brown_candle[candles=3,lit=false]", "cake[bites=3]", "flower_pot")[x // 2 % 4])
    for x in (11, 12, 13, 14):
        p(x, f + 1, 24, "water_cauldron[level=2]" if x % 2 else "smooth_quartz_slab[type=top]")
    for v in (28, 30, 32):
        p(13, f + 1, v, "quartz_block")
        p(14, f + 1, v, "smooth_quartz_slab[type=top]")
    p(13, f + 2, 28, "cake[bites=0]")
    p(14, f + 2, 30, "heavy_weighted_pressure_plate")
    p(13, f + 2, 32, "heavy_weighted_pressure_plate")
    for v in (25, 27, 34, 35):
        for h in (1, 2, 3):
            p(6, f + h, v, "barrel[facing=east]" if (v + h) % 3 else "hay_block")
    d.loot(6, f + 1, 30 + push(6), "kitchen", "east")
    lamps(0, (7, 30), (12, 27), (12, 33))
    for h in (1, 2):
        gone(18, f + h, 26, 18, f + h, 26)
        gone(21, f + h, 28, 21, f + h, 28)
    for x in (20, 22, 23):               # Scullery: the plates of the whole house
        for h in (1, 2, 3):
            p(x, f + h, 24, "decorated_pot[facing=south]" if h % 2 == 0 else "smooth_quartz_slab[type=top]")
    p(23, f + 1, 26, "water_cauldron[level=3]")
    p(23, f + 1, 27, "water_cauldron[level=3]")
    for x in (26, 61):
        for h in (1, 2):
            gone(x, f + h, 28, x, f + h, 28)
            gone(x, -10 + h, 28, x, -10 + h, 28)
    gone(54, f + 1, 28, 58, -1, 28)
    p(56, f + 1, 28, None)
    for h in (1, 2, 3, 4):
        p(56, f + h, 28, TIMBER)
    # Housekeeper, with the silver
    way(32, "south", f, "spruce", sign=False)
    for v in (34, 36, 37):
        for h in (1, 2, 3):
            p(30, f + h, v, "iron_trapdoor[facing=east,half=bottom,open=true]" if False else "barrel[facing=east]" if h != 2 else "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=false]")
    p(33, f + 1, 37, "dark_oak_stairs[facing=south,half=top]")
    p(34, f + 1, 37, "dark_oak_stairs[facing=south,half=top]")
    p(34, f + 2, 37, "flower_pot")
    seat(33, f + 1, 36, "south", "mangrove")
    p(34, f + 1, 34, "barrel[facing=west]")
    p(32, 0, 35, LAMP)
    # Servants' hall: one table, and a board of bells
    way(41, "south", f, "spruce", sign=False)
    for x in range(38, 45):
        p(x, f + 1, 35, "spruce_planks" if x in (38, 44, 41) else "spruce_slab[type=top]")
        p(x, f + 1, 36, "spruce_stairs[facing=south,half=bottom]")
        p(x, f + 1, 34, "spruce_stairs[facing=north,half=bottom]") if x != 41 else None
    for x, b in ((38, "flower_pot"), (40, "white_candle[candles=2,lit=false]"), (42, "heavy_weighted_pressure_plate"), (43, "brown_carpet")):
        p(x, f + 2, 35, b)
    for x in range(37, 46):
        p(x, f + 4, 38, DARK)
        p(x, f + 3, 38, "bell[attachment=ceiling,facing=south]") if x % 2 else None
    p(36, f + 1, 38, "smoker[facing=east,lit=false]")
    p(46, f + 1, 38, "barrel[facing=west]")
    p(46, f + 1, 37, "jukebox")
    lamps(0, (39, 35), (43, 35))
    # Boots to be cleaned
    way(50, "south", f, "spruce", sign=False)
    for v in (34, 35, 36, 37):
        for h in (1, 3):
            p(52, f + h, v, "dark_oak_slab[type=top]")
            p(52, f + h + 1, v, dice.choice(("brown_carpet", "black_carpet", "red_carpet"))) if h == 1 else None
    p(48, f + 1, 36, "barrel[facing=up]")
    p(48, f + 2, 36, "brown_candle[candles=2,lit=false]")
    p(49, f + 1, 37, "spruce_stairs[facing=south,half=bottom]")
    p(50, 0, 35, LAMP)
    # Wine
    way(57, "south", f, "spruce", sign=False)
    for v in (34, 36, 38):
        for x in range(54, 64):
            if x in (57, 58) and v != 38 or v == 34 and x == 56:
                continue
            for h in (1, 2, 3):
                p(x, f + h, v, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]" if h == 2 else "barrel[facing=north]")
    d.loot(63, f + 1, 37, "kitchen", "north")
    p(54, f + 1, 37, "barrel[facing=up]")
    p(54, f + 2, 37, "white_candle[candles=3,lit=false]")
    p(57, 0, 35, LAMP)
    # Under the ball room: candles, the band's own room, and the works of the stage
    for h in (1, 2):
        gone(68, f + h, 28, 68, f + h, 28)
    way(69, "south", f, "spruce", sign=False)
    for x in (66, 67, 70, 71):
        p(x, f + 1, 24, "barrel[facing=south]")
        p(x, f + 2, 24, "red_candle[candles=4,lit=false]")
    for x in (66, 67):
        p(x, f + 1, 36, "dark_oak_stairs[facing=south,half=top]")
        p(x, f + 2, 36, "light_blue_stained_glass_pane")
    seat(66, f + 1, 35 + push(66), "south", "mangrove")
    p(71, f + 1, 34, "note_block")
    p(71, f + 1, 36, "white_wool")
    p(70, 0, 30, LAMP)
    for v in (25, 27, 33, 35):
        p(76, f + 1, v, "dark_oak_log[axis=x]")
        for y in range(f + 2, 0):
            p(76, y, v, "iron_chain[axis=y]")
    for x in (74, 75, 76, 77, 78):
        p(x, f + 1, 24, "barrel[facing=up]" if x % 2 else "red_wool")
        p(x, f + 1, 36, "white_wool" if x % 2 else case("red"))
    for y in range(f + 1, 1):
        p(81, y, 30, DARK)
        p(80, y, 30, "ladder[facing=west]")
    p(82, f + 1, 33, "barrel[facing=west]")
    p(77, 0, 27, LAMP)
    p(77, 0, 33, LAMP)

    # ---- Second storey down
    f, top = -10, -5
    cell(25, 29, 64, 31, f, top, "smooth_stone", white)
    cell(25, 26, 27, 27, f, top, "smooth_stone", white)
    cell(60, 26, 63, 27, f, top, "smooth_stone", white)
    for x in (26, 61):
        for h in (1, 2):
            gone(x, f + h, 28, x, f + h, 28)
    gone(54, f + 1, 28, 58, top - 1, 28)
    for x in range(29, 64, 6):
        p(x, top, 30, LAMP)
    cell(54, 33, 63, 38, f, top, "smooth_stone", lambda *_: TILE)
    cell(36, 33, 46, 37, f, top, lambda x, y, v: "packed_ice" if v > 34 and x < 44 else "cobblestone", brick)
    cell(28, 33, 34, 37, f, top, "spruce_planks", lambda *_: "spruce_planks")
    for x, wood in ((31, "spruce"), (45, "spruce"), (58, "spruce")):
        way(x, "south", f, wood, sign=False)
    for x in range(36, 44):              # Ice, cut from the lake, under straw
        for v in (35, 36, 37):
            if (x + v) % 5:
                p(x, f + 1, v, "packed_ice" if (x * v) % 3 else "hay_block")
                if v == 37:
                    p(x, f + 2, v, "packed_ice" if x % 4 else "hay_block")
    for v in (34, 35, 36):               # The warm room: benches, stones, a bucket
        for x in (28, 29):
            p(x, f + 1, v, "spruce_slab[type=top]" if x == 29 else "spruce_planks")
        p(28, f + 2, v, "spruce_slab[type=bottom]")
    for x in (28, 29, 30, 32):
        p(x, f + 1, 37, "spruce_slab[type=top]")
    p(34, f + 1, 37, "blackstone")
    p(33, f + 1, 37, "blackstone")
    p(34, f + 1, 36, "blackstone")
    p(34, f + 2, 37, "cobblestone_slab[type=bottom]")
    p(33, f + 1, 34, "water_cauldron[level=3]")
    p(31, top, 35, LAMP)
    # Laundry
    for x in (54, 55, 56):
        p(x, f + 1, 38, "water_cauldron[level=3]")
        p(x, f + 2, 38, "tripwire_hook[attached=false,facing=north]")
    for x in range(60, 64):
        p(x, f + 1, 38, "white_wool" if x % 2 else "barrel[facing=north]")
        p(x, f + 2, 38, "white_wool" if x == 61 else "white_carpet")
    for v in (35, 36):
        for x in (57, 58, 59):
            p(x, f + 4, v, "dark_oak_fence") if v == 35 else None
            p(x, f + 3, v, "white_wall_banner[facing=south]") if False else None
    for x in (60, 61, 62):
        p(x, f + 1, 35, "spruce_slab[type=top]")
    p(61, f + 2, 35, "light_gray_carpet")
    p(54, f + 1, 35, "barrel[facing=east]")
    p(58, top, 36, LAMP)
    gone(63, f + 1, 25, 63, f + 2, 25)
    gone(63, f + 1, 26, 63, f + 2, 26)

    # ---- The lowest
    f = LOW
    cell(25, 26, 27, 27, f, -10, "stone", brick)
    cell(60, 26, 63, 27, f, -10, "stone", brick)
    cell(25, 29, 28, 31, f, -10, "stone", brick)
    cell(46, 29, 64, 31, f, -10, "stone", brick)
    for x in (26, 61):
        for h in (1, 2):
            gone(x, f + h, 28, x, f + h, 28)
            gone(x, f + h, 25, x, f + h, 25)
    lamps(-10, (26, 30), (50, 30), (60, 30))
    for x in range(46, 53):              # Coal, and where it ends
        for v in (29, 30, 31):
            tall = max(0, 3 - (x - 46) // 2 - abs(v - 30) % 2)
            for h in range(1, min(3, tall) + 1):
                p(x, f + h, v, "coal_block" if (x + v + h) % 5 == 0 else "black_concrete_powder" if False else "blackstone")
    p(54, f + 1, 29, "cauldron")
    boilers()
    hut()


def boilers():
    """Two storeys high: three boilers, of which one was still being fed."""
    f = LOW
    brick = mix("bricks", "bricks", "bricks", "granite")
    cell(66, 24, 81, 31, f, -5, lambda x, y, v: "polished_andesite" if (x + v) % 4 else "stone", lambda *_: brick())
    gone(65, f + 1, 29, 65, f + 3, 31)
    gone(65, -9, 29, 65, -7, 31)
    for x in range(65, 82):              # The walk above, which the corridor of the second storey leads to
        for v in (30, 31):
            p(x, -10, v, "iron_trapdoor[facing=north,half=top,open=false]")
    for x, z in along(66, 81, 29):
        d.set(x, -10, z, "polished_andesite")
        d.set(x, -9, z, BARS)
    gone(66, f + 1, 24, 66, f + 2, 24)
    for n, x in enumerate((68, 73, 78)):
        z = 27 + push(x)
        d.cylinder(x, f + 1, z, 1.5, -7, lambda X, y, Z: "waxed_copper_block" if y in (-12, -8) else "polished_deepslate" if y < -12 else "iron_block" if False else "light_gray_concrete")
        d.set(x, -6, z, "waxed_cut_copper")
        for a in range(-1, 2):
            d.set(x + a, f + 1, z + 1, "polished_deepslate")
            d.set(x + a, f + 2, z + 1, "polished_deepslate")
        d.set(x, f + 1, z + 2, "blast_furnace[facing=south,lit=false]")
        d.set(x - 1, f + 1, z + 2, "polished_deepslate") 
        d.set(x + 1, f + 1, z + 2, "polished_deepslate")
        d.set(x, f + 2, z + 2, "lever[face=floor,facing=south]" if n == 1 else "stone_button[face=floor,facing=south]")
    for x in range(67, 80):
        p(x, -6, 27, "waxed_cut_copper")
    lamps(-5, (70, 27), (76, 27), (70, 30), (77, 30))
    for x in (76, 77):
        p(x, f + 1, 31, "coal_block" if x == 76 else "blackstone")
    p(67, f + 1, 31, "dark_oak_stairs[facing=west,half=bottom]")
    p(66, f + 1, 31, "barrel[facing=up]")
    p(66, f + 2, 31, "flower_pot")
    d.loot(81, f + 1, 31 + push(81), "tools", "west")
    # Ladder up to the walk, and the door to the land below
    for y in range(f + 1, -9):
        p(81, y, 30, "ladder[facing=west]")
        p(82, y, 30, "bricks")
    p(81, -10, 30, "ladder[facing=west]")
    for x in (70, 71):
        for v in (21, 22, 23):
            gone(x, f + 1, v, x, f + 2, v)
        for h in (1, 2):
            p(x, f + h, 22, f"spruce_door[facing=south,half={'lower' if h == 1 else 'upper'},hinge={'right' if x == 70 else 'left'},open=true]")
        for v in (24, 25):
            gone(x, f + 1, v, x, f + 2, v)


def hut():
    """The first house on this shelf. The hotel was built over it, and nobody took it down."""
    f = LOW
    for x in range(8, 24):
        for v in range(25, 37):
            z = v + push(x)
            r = math.hypot((x - 15.5) / 7.5, (v - 30.5) / 5.5)
            high = -7 if r < 0.75 else -8 if r < 0.9 else -10
            for y in range(f, -5):
                solid = y > high or y <= f or r > 1.02 + 0.08 * math.sin(x * 2.1 + v)
                if v == 25 and z < 30:
                    solid = True
                if solid:
                    d.set(x, y, z, rock(x, y, z) if y > f or r > 1 else dice.choice(("gravel", "stone", "coarse_dirt", "stone")) if y == f else "stone") if d.get(x, y, z) in (None, "stone", "air", "foundation") or True else None
                else:
                    d.set(x, y, z, "air")
    for x in range(20, 25):              # The passage that breaks into the cave
        for h in (1, 2, 3):
            gone(x, f + h, 30, x, f + h, 30)
        p(x, f, 30, "stone")
    # The hut itself, straight, with a roof held down by stones
    X, Z = 12, 33
    d.box(X, f, Z, X + 5, f, Z + 4, "spruce_planks")
    for x in range(X, X + 6):
        for z in range(Z, Z + 5):
            edge = x in (X, X + 5) or z in (Z, Z + 4)
            for y in (f + 1, f + 2, f + 3):
                d.set(x, y, z, ("cobblestone" if y == f + 1 else log("spruce_log", "x" if z in (Z, Z + 4) else "z")) if edge else "air")
            d.set(x, f + 4, z, "spruce_slab[type=bottom]" if edge else "spruce_planks")
    for x, z in ((X, Z), (X + 3, Z + 4), (X + 5, Z + 2)):
        d.set(x, f + 5, z, "cobblestone_slab[type=bottom]")
    d.set(X + 2, f + 5, Z + 2, "cobblestone")
    d.set(X + 2, f + 6, Z + 2, "cobblestone_wall")
    for h in (1, 2):
        d.set(X + 5, f + h, Z + 2, f"spruce_door[facing=west,half={'lower' if h == 1 else 'upper'},hinge=left,open=true]")
    d.set(X + 2, f + 2, Z + 4, GLASS)
    d.bed(X + 2, f + 1, Z + 1, "west", "brown")
    d.set(X + 1, f + 1, Z + 3, "campfire[lit=false,facing=east]")
    d.loot(X + 3, f + 1, Z + 3, "home", "north")
    d.set(X + 4, f + 1, Z + 3, "spruce_stairs[facing=south,half=bottom]")
    d.set(X + 2, f + 1, Z + 3, "spruce_fence[east=false,north=false,south=false,west=false]")
    d.set(X + 2, f + 2, Z + 3, "flower_pot")
    for h in (1, 2):
        d.set(X + 6, f + h, Z + 3, "spruce_fence[east=false,north=false,south=false,west=false]")
    d.set(X + 6, f + 1, Z + 1, "spruce_log[axis=x]")


def baths():
    """The swimming hall, hung out over the slope: two storeys high, with arches as tall as a house."""
    x1, x2, z1, z2 = 28, 53, 9, 27
    f = -10
    skin_ = lambda x, y, z: "foundation" if y < -10 or y % 4 == 0 else "wall"
    d.box(x1, LOW, z1, x2, -11, 19, skin_)
    for y in range(-11, 0):
        d.walls(x1, y, z1, x2, y, 20, lambda x, y, z: None if z == 20 else skin_(x, y, z))
    d.box(x1, 0, z1, x2, 0, 19, "paving")
    d.box(x1 + 1, -1, z1 + 1, x2 - 1, -1, z2, "smooth_quartz")
    d.box(x1 + 1, f + 1, z1 + 1, x2 - 1, -2, z2, "air")
    d.box(x1 + 1, -5, 24, x2 - 1, -5, z2, "smooth_quartz")
    d.box(x1 + 1, f, z1 + 1, x2 - 1, f, z2, lambda x, y, z: TILE if (x + z) % 2 else "light_gray_concrete")
    for x in (x1, x2):                   # Inner sides of the long walls
        for z in range(20, 28):
            for y in range(f + 1, 0):
                d.set(x, y, z, TILE if y > -8 else "red_terracotta" if y == -8 else "light_blue_terracotta")
    for x in range(x1, x2 + 1):
        for y in range(f + 1, -1):
            d.set(x, y, 28, TILE if y > -8 else "red_terracotta" if y == -8 else "light_blue_terracotta")
    # The basin
    d.box(31, -13, 12, 50, -11, 19, "light_blue_concrete")
    d.box(32, -12, 13, 49, -11, 18, "water")
    d.box(32, -10, 13, 49, -10, 18, "water")
    for x in range(32, 50):
        for z in range(13, 19):
            d.set(x, -13, z, "light_blue_concrete" if z % 2 else "white_concrete" if x % 6 == 0 else "light_blue_terracotta")
    for x in range(31, 51):
        for z in (12, 19):
            d.set(x, f, z, "red_terracotta" if x % 2 else TILE)
    for z in range(12, 20):
        for x in (31, 50):
            d.set(x, f, z, "red_terracotta" if z % 2 else TILE)
    for z in (15, 16):                   # A board to jump from, and a ladder out
        d.set(51, f + 1, z, TILE)
        d.set(50, f + 2, z, "smooth_quartz_slab[type=bottom]") if z == 15 else None
        d.set(51, f + 2, 15, "smooth_quartz_slab[type=bottom]")
        d.set(49, f + 2, 15, "smooth_quartz_slab[type=bottom]")
    d.set(51, f + 1, 16, "smooth_quartz_stairs[facing=north,half=bottom]")
    # Arches to the north, west and east
    spans = [(29, 32), (34, 37), (39, 42), (44, 47), (49, 52)]
    for a, b in spans:
        for x in range(a, b + 1):
            for y in range(-8, -1):
                if y == -2 and x in (a, b):
                    d.set(x, y, z1, stairs("trim", "west" if x == a else "east", top=True))
                    continue
                d.set(x, y, z1, GLASS)
            d.set(x, -9, z1, "trim")
            d.set(x, -9, z1 - 1, slab("trim", top=True))
            d.set(x, -1, z1, "trim")
            d.set(x, -5, z1, "white_stained_glass_pane")
    for x in (28, 33, 38, 43, 48, 53):   # Buttresses, going down in steps to the land
        d.box(x, LOW, z1 - 1, x, -2, z1 - 1, "foundation")
        d.box(x, LOW, z1 - 2, x, -7, z1 - 2, "foundation")
        d.box(x, LOW, z1 - 3, x, -11, z1 - 3, "foundation")
        d.set(x, -1, z1 - 1, stairs("trim", "south"))
        d.set(x, -6, z1 - 2, stairs("trim", "south"))
        d.set(x, -10, z1 - 3, stairs("trim", "south"))
        d.box(x, f + 1, z1 + 1, x, -2, z1 + 1, TILE) if x not in (28, 53) else None
    for side, x in (("west", x1), ("east", x2)):
        for a in (11, 15):
            for z in range(a, a + 3):
                for y in range(-8, -2):
                    d.set(x, y, z, GLASS)
                d.set(x, -9, z, "trim")
                d.set(x, -2, z, "trim")
    for x in range(x1 + 1, x2):          # Beams of the ceiling, and the lamps between them
        if x in (33, 38, 43, 48):
            for z in range(11, 24):
                d.set(x, -2, z, TILE)
    for x in (31, 36, 40, 45, 50):
        for z in (12, 16, 20):
            d.set(x, -1, z, LAMP)
    # The gallery, on columns, with cabins for changing beneath it
    for x in range(x1 + 1, x2):
        if x != 51:
            d.set(x, -4, 24, BARS)
    for x in (33, 38, 43, 48):
        d.box(x, f + 1, 24, x, -6, 24, TILE)
        d.box(x, -4, 24, x, -2, 24, TILE)
    d.set(51, -4, 24, BARS)
    for x in range(29, 53):
        if 43 <= x <= 46:
            continue
        if (x - 29) % 3 == 0:
            d.box(x, f + 1, 26, x, f + 3, 27, "birch_planks")
        elif (x - 29) % 3 == 1:
            for h in (1, 2):
                d.set(x, f + h, 26, f"birch_door[facing=south,half={'lower' if h == 1 else 'upper'},hinge=left,open={'true' if x % 2 else 'false'}]")
            d.set(x, f + 3, 26, "birch_planks")
            d.set(x, f + 1, 27, "birch_slab[type=top]")
        else:
            d.box(x, f + 1, 26, x, f + 3, 26, "birch_planks")
            d.set(x, f + 1, 27, ("red_carpet", "white_carpet", "light_blue_carpet")[x % 3])
    for y in range(f + 1, f + 4):        # Ways in, above and below
        for x in (44, 45):
            d.set(x, y, 28, "air")
    for y in (-4, -3):
        d.set(50, y, 28, f"birch_door[facing=north,half={'lower' if y == -4 else 'upper'},hinge=left,open=false]")
    d.set(50, -4, 27, None)
    for x in (30, 34, 40, 46):           # Long chairs on the gallery and by the water
        d.set(x, -4, 26, "birch_stairs[facing=south,half=bottom]")
        d.set(x, -4, 25, "birch_slab[type=bottom]")
    for x in (34, 36, 40, 42):
        d.set(x, f + 1, 22, "birch_stairs[facing=south,half=bottom]")
        d.set(x, f + 1, 21, "birch_slab[type=bottom]")
    d.set(37, f + 1, 22, "white_wool")
    d.set(37, f + 2, 22, "red_carpet")
    d.set(41, f + 1, 21, "red_carpet")


# ------------------------------------------------------------------------------------------------ Outside: what hangs on the house

def porch():
    # Timber galleries three high in the middle of the front, under the great gable
    for f in (12, 17):
        for x in range(36, 53):
            for z in (41, 42):
                d.set(x, f, z, DARK)
            d.set(x, f - 1, 42, log(TIMBER, "x"))
            d.set(x, f + 1, 42, "dark_oak_fence" if x % 4 else "mangrove_planks")
        for z in (41, 42):
            for x in (36, 52):
                d.set(x, f + 1, z, "dark_oak_fence")
        for x in (36, 41, 47, 52):       # Arched braces
            for a in (-1, 1):
                if 36 <= x + a <= 52 and f + 5 < 22:
                    d.set(x + a, f + 4, 42, stairs("dark_oak", "west" if a > 0 else "east", top=True))
        for h in (1, 2):
            d.blocks.pop((44, f + h, 40), None)
            d.set(44, f + h, 39, f"dark_oak_door[facing=north,half={'lower' if h == 1 else 'upper'},hinge=left,open=false]")
        for x in range(37, 52):
            d.blocks.pop((x, f + 1, 41), None)
        for h in (1, 2):
            d.blocks.pop((44, f + h, 38), None)
        d.set(43, f + 1, 41, "mangrove_stairs[facing=north,half=bottom]" if f == 12 else "red_carpet")
        for x in (38, 50):
            d.set(x, f + 4, 41, LAMP)
    for x in (36, 41, 47, 52):
        d.box(x, 1, 42, x, 3, 42, "foundation")
        d.box(x, 4, 42, x, 21, 42, TIMBER)
        d.set(x, 1, 41, "foundation")
    for x in range(36, 53):
        d.set(x, 22, 41, log(TIMBER, "x"))
        d.set(x, 22, 42, log(TIMBER, "x"))
    # The porch itself: a broad low roof on four posts
    for z in range(41, 49):
        for a in range(-6, 7):
            h = 11 + (6 - abs(a))        # In halves
            x = 44 + a
            d.set(x, h // 2, z, slab("roof") if h % 2 == 0 else slab("roof", top=True)) if d.get(x, h // 2, z) is None or z == 42 else None
            if z == 47 and abs(a) < 6:
                for y in range(6, h // 2):
                    d.set(x, y, z, TIMBER if a in (0, -3, 3) else CREAM)
                d.set(x, 5, z, log(TIMBER, "x"))
        for a in (-5, 5):
            d.set(44 + a, 5, z, log(TIMBER, "z")) if z < 48 else None
    for x in (39, 49):
        for z in (44, 47):
            d.box(x, 1, z, x, 2, z, "foundation")
            d.box(x, 3, z, x, 5, z, TIMBER)
    for x in (42, 46):
        d.box(x, 1, 47, x, 2, 47, "foundation")
        d.box(x, 3, 47, x, 4, 47, TIMBER)
    d.box(38, 0, 41, 50, 0, 48, "paving_2")
    d.box(43, 1, 41, 45, 1, 47, "red_carpet")
    for x in (41, 47):
        d.set(x, 5, 45, LAMP)
    for x in (40, 48):
        d.set(x, 1, 41, "barrel[facing=up]")
        d.set(x, 2, 41, "spruce_leaves[persistent=true]")
    for z in (45, 46):
        d.set(48, 1, z, case("brown") if z == 45 else case("red", "east"))


def veranda(x1, x2):
    """Covered walks along the wings, under striped awnings."""
    for x in range(x1, x2 + 1):
        for v in (39, 40, 41):
            p(x, 0, v, "spruce_planks")
        stripe = "mangrove" if (x // 2) % 2 else "birch"
        for v, y, top in ((39, 6, True), (40, 6, False), (41, 5, True), (42, 5, False)):
            if v == 39 and d.get(x, y, v + push(x)) not in (None, slab("trim", top=True)) and not str(d.get(x, y, v + push(x))).startswith(SHUTTER):
                continue
            p(x, y, v, slab(stripe, top=top))
    for x, z in along(x1, x2, 41):
        d.set(x, 1, z, "dark_oak_fence")
    for x in range(x1, x2 + 1):
        if x % 6 == 5 or x in (x1, x2):
            for y in range(1, 5):
                p(x, y, 41, TIMBER)
            p(x, 5, 41, TIMBER)
    for x in range(x1 + 1, x2, 3):
        if d.get(x, 1, 39 + push(x)) is None:
            p(x, 1, 39, ("mangrove", "birch")[x % 2] + "_stairs[facing=north,half=bottom]")


def verandas():
    veranda(5, 16)
    veranda(66, 84)
    for x, v in ((14, 41), (76, 41)):    # Ways down to the garden
        for dx in (0, 1):
            d.blocks.pop((x + dx, 1, v + push(x + dx)), None)
            d.blocks.pop((x + dx, 1, v + push(x + dx) - 1), None)
            d.blocks.pop((x + dx, 1, v + push(x + dx) + 1), None)
    for x, inside_ in ((14, 37), (69, 37)):
        for v in (37, 38):
            gone(x, 1, v, x, 2, v)
        for h in (1, 2):
            p(x, h, 37, f"dark_oak_door[facing=north,half={'lower' if h == 1 else 'upper'},hinge=left,open=false]")
        gone(x, 1, 39, x, 1, 40)
        p(x, 3, 37, GLASS)
        p(x, 3, 38, "trim")
    for v in (34, 35, 36):
        gone(69, 1, v, 69, 2, v)
    # The bar leaves a way through to that door
    for y in (1, 2, 3):
        gone(69, y, 33, 69, y, 33)
        gone(69, y, 32, 69, y, 32)
    # Small balconies for the wings and the east of the main block
    for x1, x2, side, fs in ((55, 57, "south", (17,)), (61, 62, "south", (12,)), (68, 69, "south", (12, 17)), (80, 81, "south", (12, 17)), (74, 75, "south", (7,)), (7, 8, "south", (7, 12)), (13, 14, "south", (17,)),
                             (37, 39, "north", (12, 17)), (49, 51, "north", (12, 17)), (43, 45, "north", (17,)), (7, 8, "north", (12,)), (19, 20, "north", (12, 17)), (74, 75, "north", (12,)), (80, 81, "north", (7, 17))):
        for f in fs:
            out = 1 if side == "south" else -1
            for x in range(x1 - 1, x2 + 2):
                v = (south(x) if side == "south" else north(x)) + out
                for o in (0, 1):
                    at = (x, f, v + out * o + push(x))
                    d.set(*at, slab("dark_oak", top=True) if o else DARK)
                    d.set(x, f + 1, at[2], None)
                p(x, f - 1, v, stairs("dark_oak", opposite(side), top=True))
            base_v = (south(x1) if side == "south" else north(x1)) + out * 2
            for x, z in along(x1 - 1, x2 + 1, base_v):
                if d.get(x, f, z) is None:
                    d.set(x, f, z, slab("dark_oak", top=True))
                d.set(x, f + 1, z, "dark_oak_fence")
            for x in (x1 - 1, x2 + 1):
                z = (south(x) if side == "south" else north(x)) + out + push(x)
                d.set(x, f + 1, z, "dark_oak_fence")
            for x in range(x1, x2 + 1):  # Somebody's geraniums
                z = (south(x) if side == "south" else north(x)) + out + push(x)
                d.set(x, f + 1, z, "red_carpet") if x == x1 and f == 12 else None


DECK_E = [(x, z) for x in range(54, 85) for z in range(11, 42) if z < (20 if x <= M2 else 22 + push(x))]
DECK_W = [(x, z) for x in range(23, 28) for z in range(14, 22) if z < (20 if x >= M1 else 22)]


def arcade(x1, x2, z, step, top=-1):
    """A row of arches standing on the lower land, along x."""
    for x in range(x1, x2 + 1):
        k = (x - x1) % step
        pier = k in (0, 1) or x == x2
        rise = 0 if pier else min(k - 2, step - 1 - k)
        for y in range(LOW, top + 1):
            if pier or y >= top - max(0, 3 - rise * 2 if rise < 2 else 0):
                d.set(x, y, z, "foundation" if y < -8 or not pier else "wall" if y % 4 else "trim")


def terraces():
    for x, z in DECK_E + DECK_W:
        if z < 30:
            d.set(x, -1, z, "foundation")
        d.set(x, 0, z, ("paving", "paving_2")[(x // 3 + z // 3) % 2])
    for z in (11, 17):
        arcade(56, 84, z, 7)
    for x in (56, 57, 63, 64, 70, 71, 77, 78, 84):
        for z in range(12, 30):
            if (x, z) in DECK_E:
                d.set(x, -2, z, "foundation")
                if z in (12, 16, 18, 29):
                    d.set(x, -3, z, "foundation")
    arcade(23, 27, 14, 5)
    for x in (24, 28, 53):
        pass
    # Parapets
    for x in range(54, 85):
        d.set(x, 1, 11, "trim_wall" if x % 4 else "trim")
    for z in range(11, 31):
        d.set(84, 1, z, "trim_wall" if z % 4 else "trim")
    for x in range(28, 54):
        d.set(x, 1, 9, "trim_wall" if (x - 28) % 5 else "trim")
        if (x - 28) % 5 == 0:
            d.set(x, 2, 9, LAMP)
    for z in range(9, 15):
        d.set(28, 1, z, "trim_wall")
    for z in range(9, 12):
        d.set(53, 1, z, "trim_wall")
    for x in range(23, 29):
        d.set(x, 1, 14, "trim_wall")
    for x in range(56, 85, 8):
        d.set(x, 2, 11, LAMP)
    # Deck chairs, in rows, all facing the emptiness. Most still have their blanket
    n = 0
    for z in (14, 17, 20):
        for x in range(56, 83, 2):
            if x in (68, 70, 72) and z > 16 or (x, z + 1) not in DECK_E or x == 70:
                continue
            n += 1
            wood = "mangrove" if (x // 2) % 2 else "birch"
            gap = (x, z) in ((62, 17), (78, 20))
            if gap:
                continue
            d.set(x, 1, z, f"{wood}_stairs[facing=south,half=bottom]")
            d.set(x, 1, z - 1, f"{wood}_slab[type=bottom]")
    for x, z in ((59, 14), (65, 17), (75, 14)):
        d.set(x, 1, z, "dark_oak_slab[type=top]")
        d.set(x, 2, z, "flower_pot" if x % 2 else "white_candle[candles=1,lit=false]")
    d.set(79, 1, 12, "red_carpet")
    d.set(62, 1, 13, "mangrove_stairs[facing=west,half=bottom]")
    # Two telescopes at the edge of the terrace over the baths
    for x in (36, 46):
        d.set(x, 1, 10, "trim_wall")
        d.set(x, 2, 10, "lightning_rod[facing=north]")
    for x in range(31, 52, 5):
        d.set(x, 1, 12, stairs("dark_oak", "south"))
        d.set(x + 1, 1, 12, stairs("dark_oak", "south"))
    for x in (30, 51):
        for z in (17, 18):
            d.set(x, 1, z, "spruce_leaves[persistent=true]")
    # Skylights over the water
    for x in (34, 39, 44, 47):
        for z in (14, 15, 16):
            d.set(x, 0, z, "glass")
            d.set(x, -1, z, "glass") if d.get(x, -1, z) != LAMP else None
    # The chimney of the boilers, up through the terrace and past the roof
    for y in range(LOW, 45):
        d.box(71, y, 20, 73, y, 22, "accent" if y in (1, 2, 42, 43) or y % 9 == 0 and y > 0 else "wall")
    d.box(70, 44, 19, 74, 44, 23, slab("trim"))
    d.box(71, 44, 20, 73, 44, 22, "trim")
    d.box(72, 40, 21, 72, 46, 21, None)
    d.set(72, 45, 21, "trim_wall")
    for z in (23, 24):
        d.box(72, -7, z, 72, -6, z, "wall")
    # Stairs from the terrace down to the land below
    for k in range(13):
        x, y = 69 + k, -13 + k
        for z in (9, 10):
            d.set(x, y, z, stairs("trim", "east"))
            d.box(x, LOW, z, x, y - 1, z, "foundation")
        d.box(x, LOW, 8, x, y, 8, "foundation")
        d.set(x, y + 1, 8, "trim_wall")
    for a, b in ((72, 73), (75, 77), (79, 81)):   # Blind arches, so that it is not all one wall
        for x in range(a, b + 1):
            for y in range(LOW + 1, -13 + a - 69 - 1 - (x in (a, b))):
                d.set(x, y, 8, None)
                d.blocks.pop((x, y, 8), None)
                d.set(x, y, 9, "wall")
    for x in (82, 83, 84):
        for z in (8, 9, 10):
            d.box(x, LOW, z, x, 0, z, "foundation")
            d.set(x, 0, z, "paving_2")
        d.set(x, 1, 8, "trim_wall")
    for z in (9, 10):
        d.set(84, 1, z, "trim_wall")
        d.blocks.pop((82, 1, 11), None)
        d.blocks.pop((83, 1, 11), None)
    d.set(84, 1, 11, "trim")
    d.set(84, 2, 11, LAMP)


def palm(x, z, h):
    for y in range(1, h + 1):
        d.set(x, y, z, "jungle_log[axis=y]")
    for a, b in SIDES.values():
        for r, y in ((1, h), (1, h + 1), (2, h)):
            if d.get(x + a * r, y, z + b * r) is None:
                d.set(x + a * r, y, z + b * r, "jungle_leaves[persistent=true]")
    d.set(x, h + 1, z, "jungle_leaves[persistent=true]")


def winter_garden():
    """Glass and green copper over the cliff. The palms are dead, or the next thing to it."""
    frame, pane = "waxed_oxidized_cut_copper", "glass"
    cells = {(x, z) for x in range(8, 23) for z in range(8, 31) if z < 22 + push(x) and z - 8 + min(x - 8, 22 - x) >= 4}
    tile = lambda x, z: "red_terracotta" if (x + z) % 2 else CREAM
    for x, z in cells:
        edge = any((x + a, z + b) not in cells for a, b in SIDES.values()) and not ((x, z + 1) not in cells and z > 20)
        if z < 30:
            d.set(x, -1, z, "foundation")
        d.set(x, 0, z, "foundation" if edge else tile(x, z))
        t = ((x - 15) / 7.6) ** 2
        if z < 15:
            t = min(1, t + ((15 - z) / 7.6) ** 2)
        h = 4 + 5 * math.sqrt(max(0, 1 - t))
        h = round(h)
        beside = []
        for a, b in SIDES.values():
            if (x + a, z + b) in cells:
                t2 = ((x + a - 15) / 7.6) ** 2
                if z + b < 15:
                    t2 = min(1, t2 + ((15 - z - b) / 7.6) ** 2)
                beside.append(round(4 + 5 * math.sqrt(max(0, 1 - t2))))
        low = min(beside + [h])
        rib = z % 5 == 2
        for y in range(1 if edge else low + 1 if low < h else h, h + 1):
            post = edge and (z % 5 == 2 or (x, z) in ((12, 8), (18, 8), (8, 12), (22, 12)))
            d.set(x, y, z, "foundation" if edge and y == 1 else frame if y == 4 and edge or post or rib and y >= h and not edge else pane)
    for x in range(8, 23):               # Against the house
        for y in range(1, 10):
            pass
    # The lantern on top
    for x in range(11, 20):
        for z in range(11, 20):
            r = math.hypot(x - 15, z - 15)
            if r <= 3.3:
                for y in range(8, 11):
                    d.blocks.pop((x, y, z), None)
                if r > 2.3:
                    for y in range(9, 12):
                        d.set(x, y, z, frame if y == 11 or abs(x - 15) == abs(z - 15) else pane)
                else:
                    d.set(x, 12, z, pane if r > 1.2 else frame)
            if 3.3 < r <= 4.2:
                d.set(x, 11, z, "waxed_oxidized_cut_copper_slab[type=bottom]") if d.get(x, 11, z) is None else None
    d.set(15, 13, 15, frame)
    d.set(15, 14, 15, "lightning_rod[facing=up]")
    d.set(15, 11, 15, "iron_chain[axis=y]")
    d.set(15, 10, 15, LAMP)
    for x, z in ((15, 11), (15, 19)):
        pass
    # Legs, and arches between them
    for z in (12, 20):
        arcade(8, 22, z, 7)
    for x in (8, 9, 15, 16, 22):
        for z in range(13, 27):
            if (x, z) in cells:
                d.set(x, -2, z, "foundation")
                if z in (13, 19, 21, 26):
                    d.set(x, -3, z, "foundation")
    for x in (15, 16):                   # The middle leg follows the curve of the glass
        d.box(x, LOW, 9, x, -2, 11, lambda x, y, z: "foundation" if y > -14 + (11 - z) * -3 + 2 * (11 - z) * 0 and z - 9 >= (-2 - y) // 5 else None)
    # A round pool, beds, and palms
    for x in range(12, 19):
        for z in range(12, 19):
            r = math.hypot(x - 15, z - 15)
            if r <= 2.3:
                d.set(x, 0, z, "water" if r < 1.9 and r > 0.5 else "trim")
                d.set(x, -1, z, "foundation")
            if 1.9 <= r <= 2.5:
                d.set(x, 1, z, slab("trim"))
    d.set(15, 1, 15, "trim_wall")
    d.set(15, 2, 15, "trim_slab")
    for x, z, h in ((10, 15, 4), (20, 14, 4), (11, 22, 5), (15, 25, 5)):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (x + a, z + b) in cells and d.get(x + a, 1, z + b) is None:
                    d.set(x + a, 0, z + b, "coarse_dirt" if (a + b) % 2 else "podzol")
                    if (a or b) and (a * 2 + b + x) % 3:
                        d.set(x + a, 1, z + b, ("fern", "dead_bush", "jungle_leaves[persistent=true]")[(a + b * 2 + z) % 3])
        palm(x, z, h)
    # Six tables laid for four
    count = 0
    for x, z in ((12, 19), (18, 18), (15, 21), (19, 21), (11, 26), (18, 12)):
        for a, b, look in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
            d.set(x + a, 0, z + b, tile(x + a, z + b))
            d.set(x + a, 2, z + b, "air")
            d.blocks.pop((x + a, 2, z + b), None)
            seat(x + a, 1, z + b, look, "birch")
            count += 1
        d.set(x, 0, z, tile(x, z))
        d.set(x, 1, z, "smooth_quartz")
        d.set(x, 2, z, PLATE)
    print("seats in the winter garden:", count)
    # A way out to the terrace
    for z in (17, 18):
        for h in (1, 2):
            d.set(22, h, z, f"birch_door[facing=west,half={'lower' if h == 1 else 'upper'},hinge={'left' if z == 17 else 'right'},open=true]")
        d.set(22, 0, z, "foundation")
    for z in (17, 18):
        for h in (1, 2):
            d.blocks.pop((21, h, z), None)
    for x in (17, 18, 19, 20, 21):
        pass


# ------------------------------------------------------------------------------------------------ The grounds

def fir(x, z, h, y=1):
    for k in range(h):
        d.set(x, y + k, z, "spruce_log")
    for k in range(h + 1):
        r = (h - k) * 0.36 + (0.9 if (h - k) % 2 else 0.1)
        if k < 2:
            continue
        for a in range(-3, 4):
            for b in range(-3, 4):
                if math.hypot(a, b) <= min(r, 2.9) and 0 <= x + a < 89 and 0 <= z + b < 89 and d.get(x + a, y + k, z + b) is None:
                    d.set(x + a, y + k, z + b, "spruce_leaves[persistent=true]")


def post(x, z):
    d.set(x, 1, z, "foundation")
    d.set(x, 2, z, "trim_wall")
    d.set(x, 3, z, LAMP)
    d.set(x, 4, z, slab("trim"))


MX, MZ, COLS, ROWS = 3, 69, 12, 9        # The maze: cells of two blocks


def maze():
    """Hedges three high. The middle can be reached; it takes a while."""
    luck = random.Random(23)
    open_ = set()
    heart = {(c, r) for c in (5, 6) for r in (4,)}
    seen = {(0, 0)}
    stack = [(0, 0)]
    links = {}
    while stack:
        c, r = stack[-1]
        around = [(c + a, r + b) for a, b in SIDES.values() if 0 <= c + a < COLS and 0 <= r + b < ROWS and (c + a, r + b) not in seen and (c + a, r + b) not in heart]
        if not around:
            stack.pop()
            continue
        n = luck.choice(around)
        seen.add(n)
        links.setdefault((c, r), []).append(n)
        links.setdefault(n, []).append((c, r))
        open_.add((MX + 1 + c + n[0], MZ + 1 + r + n[1]))
        stack.append(n)
    # How far every cell is from the gate; the middle opens towards the farthest of its neighbours
    gate = (9, 0)
    far = {gate: 0}
    queue = [gate]
    for at in queue:
        for n in links.get(at, []):
            if n not in far:
                far[n] = far[at] + 1
                queue.append(n)
    doors = [(far[n], h, n) for h in heart for n in ((h[0] + a, h[1] + b) for a, b in SIDES.values()) if n in far]
    steps, h, n = max(doors)
    print("the middle of the maze is", steps + 1, "cells from its gate")
    open_.add((MX + 1 + h[0] + n[0], MZ + 1 + h[1] + n[1]))
    x2, z2 = MX + COLS * 2, MZ + ROWS * 2
    for x in range(MX, x2 + 1):
        for z in range(MZ, z2 + 1):
            d.set(x, 0, z, "cobbles" if (x * 3 + z * 5) % 7 else "grass")
            cell_ = (x - MX) % 2 == 1 and (z - MZ) % 2 == 1
            if not cell_ and (x, z) not in open_:
                for y in (1, 2, 3):
                    d.set(x, y, z, "spruce_leaves[persistent=true]")
    gx = MX + 1 + gate[0] * 2
    for y in (1, 2, 3):
        d.blocks.pop((gx, y, MZ), None)
    for y in range(1, 5):
        for x in (gx - 1, gx + 1):
            d.set(x, y, MZ, "trim" if y < 4 else LAMP)
    d.set(gx, 4, MZ, slab("trim"))
    # The middle: a bench, and a small fir somebody has hung with red and cream
    hx, hz = MX + 1 + 10, MZ + 1 + 8
    for y in (1, 2, 3):
        for x in (hx, hx + 1, hx + 2):
            d.blocks.pop((x, y, hz), None)
    d.set(hx, 0, hz, "red_terracotta")
    d.set(hx + 1, 0, hz, CREAM)
    d.set(hx + 2, 0, hz, "red_terracotta")
    far_end = hx if (h[0] == 6) else hx + 2
    d.set(far_end, 1, hz, "spruce_log")
    d.set(far_end, 2, hz, "red_wool")
    d.set(far_end, 3, hz, "white_wool")
    d.set(far_end, 4, hz, "spruce_leaves[persistent=true]")
    d.set(far_end, 5, hz, LAMP)
    d.loot(hx + 1, 1, hz, "treasure", "west" if far_end > hx else "east")


def rink():
    cx, cz = 72, 78
    for x in range(56, 89):
        for z in range(68, 89):
            r = math.hypot((x - cx) / 12.0, (z - cz) / 7.5)
            if r <= 1:
                ring_ = math.hypot((x - cx) / 7.0, (z - cz) / 3.6)
                d.set(x, 0, z, "blue_ice" if 0.9 < ring_ < 1.15 or (abs(x - cx) < 1 and abs(z - cz) < 1) else "packed_ice")
            elif r <= 1.12:
                d.set(x, 0, z, "foundation")
                if not (x in (71, 72, 73) and z < cz):
                    d.set(x, 1, z, "spruce_fence" if (x + z) % 5 else "mangrove_planks")
            elif r <= 1.3 and z < 88:
                d.set(x, 0, z, "spruce_planks")
    for x, z in ((60, 70), (84, 70), (60, 86), (84, 86)):
        for y in range(1, 6):
            d.set(x, y, z, "spruce_log")
        d.set(x, 6, z, LAMP)
        d.set(x, 7, z, slab("dark_oak"))
    # Lines of lamps across the ice
    for i in range(1, 24):
        x = 60 + i
        z = round(70 + 16 * i / 24)
        sag = 6 - round(1.6 * math.sin(math.pi * i / 24))
    for x in (64, 66, 68, 76, 78, 80):   # Benches, one pair of skates left under the last
        d.set(x, 1, 69, stairs("spruce", "north"))
    d.set(81, 1, 69, "iron_trapdoor[facing=west,half=bottom,open=false]")
    # Skating hut
    d.box(57, 0, 84, 61, 0, 87, "spruce_planks") if False else None
    d.set(74, 1, 78, "mangrove_stairs[facing=west,half=bottom]")   # A chair on the ice, for learning to skate
    # The snow was swept to one side; the broom stands in it
    for x, z in ((86, 76), (86, 77), (86, 78), (87, 77)):
        d.set(x, 1, z, "snow_block" if z != 76 else "snow[layers=4]")
    d.set(86, 2, 77, "snow[layers=5]")


def stable():
    x1, z1, x2, z2 = 3, 54, 18, 62
    d.box(x1, 0, z1, x2, 0, z2, "cobbles")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                d.box(x, 1, z, x, 2, z, "foundation")
                d.box(x, 3, z, x, 5, z, lambda x, y, z: TIMBER if (x - x1) % 5 == 0 and z in (z1, z2) or (z - z1) % 4 == 0 and x in (x1, x2) else CREAM if y > 3 else "wall")
    top = d.gable_roof(x1 - 1, z1 - 1, x2 + 1, z2 + 1, 5, "x", gable="spruce_planks")
    for a in (5, 10, 15):                # Three wide openings to the south
        for x in range(a, a + 3):
            for y in (1, 2, 3, 4):
                d.blocks.pop((x - 1, y, z2), None)
            d.set(x - 1, 5, z2, log(TIMBER, "x"))
        d.set(a - 1, 4, z2, stairs("dark_oak", "west", top=True))
        d.set(a + 1, 4, z2, stairs("dark_oak", "east", top=True))
    for x in (8, 13):
        for z in range(z1 + 1, z1 + 5):
            d.box(x, 1, z, x, 2, z, "spruce_planks" if z < z1 + 4 else "spruce_fence")
    # Sledges: a great red one with a hood, a plain one, and one on its side for mending
    for z in range(56, 61):
        for x in (4, 6):
            d.set(x, 1, z, "dark_oak_trapdoor[facing=" + ("east" if x == 4 else "west") + ",half=bottom,open=true]")
        d.set(5, 1, z, "red_concrete" if z < 60 else "mangrove_stairs[facing=north,half=bottom]")
    d.set(5, 2, 56, "mangrove_stairs[facing=north,half=bottom]")
    d.set(5, 2, 58, "mangrove_stairs[facing=north,half=bottom]")
    d.set(5, 2, 57, "white_carpet")
    d.set(5, 2, 59, "red_carpet")
    for z in (57, 58, 59):
        d.set(10, 1, z, "spruce_slab[type=bottom]")
        d.set(11, 1, z, "spruce_slab[type=bottom]")
    d.set(10, 1, 56, "hay_block")
    d.set(11, 1, 56, "barrel[facing=up]")
    for z in (57, 58):
        d.set(15, 1, z, "spruce_trapdoor[facing=west,half=bottom,open=true]")
        d.set(15, 2, z, "spruce_trapdoor[facing=west,half=bottom,open=true]")
    d.set(16, 1, 55, "crafting_table")
    d.set(15, 1, 55, "smithing_table")
    d.set(17, 1, 55, "barrel[facing=south]")
    d.set(14, 1, 55, "hay_block[axis=x]")
    for x in (5, 10, 15):
        d.set(x, 5, 58, LAMP)
        for z in range(z1, z2 + 1):
            d.set(x, 6, z, log(TIMBER, "z")) if d.get(x, 6, z) is None else None
    chimney(15, 56, 15, 56, 7, 12)


def clock():
    """As large as a chapel, and all it holds is the time. Its four faces do not agree."""
    cx, cz = 74, 57
    eight = lambda x, z, r: abs(x - cx) <= r and abs(z - cz) <= r and abs(x - cx) + abs(z - cz) <= r + r // 2
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            a, b = abs(x - cx), abs(z - cz)
            if eight(x, z, 6):
                d.set(x, 0, z, "paving_2")
            if eight(x, z, 5):
                edge = not eight(x, z, 4)
                d.set(x, 0, z, "foundation" if edge else CREAM if (x + z) % 2 else "red_terracotta")
                if edge:
                    corner = a + b == 7 or a == 5 and b == 2 or b == 5 and a == 2
                    for y in range(1, 16):
                        open_ = y < 6 and (a == 5 and b < 2 or b == 5 and a < 2)
                        if open_:
                            if y == 5 and min(a, b) == 1:
                                d.set(x, y, z, stairs("trim", ("east" if x > cx else "west") if b == 5 else ("south" if z > cz else "north"), top=True))
                            continue
                        d.set(x, y, z, "foundation" if y < 3 else "trim" if y in (7, 15) else TIMBER if y > 7 and a + b == 7 else CREAM if y > 7 else "wall")
                else:
                    d.set(x, 7, z, "floor")
            if eight(x, z, 6) and not eight(x, z, 5):
                side = ("east" if x < cx else "west") if a > b else ("south" if z < cz else "north")
                d.set(x, 7, z, slab("trim"))
                d.set(x, 15, z, stairs("roof", side))
            for y in range(16, 28):
                r = 5.6 * (1 - ((y - 16) / 12.0) ** 0.8) + 0.2
                if max(a, b) <= r and a + b <= r * 1.5 and not (y < 19 and max(a, b) < r - 2):
                    d.set(x, y, z, "roof")
    d.set(cx, 27, cz, "trim_wall")
    d.set(cx, 28, cz, "lightning_rod[facing=up]")
    # Faces, each five across
    hands = {"south": ((0, 1), (0, 2), (1, 0)), "north": ((0, 1), (0, 2), (1, 0)), "east": ((0, 1), (0, 2), (-1, 0)), "west": ((-1, -1), (1, 0), (-2, -2))}
    for side, (dx, dz) in SIDES.items():
        for a in range(-2, 3):
            for b in range(-2, 3):
                if abs(a) == 2 and abs(b) == 2:
                    block = TIMBER
                else:
                    block = "smooth_quartz"
                    if max(abs(a), abs(b)) == 2 and 0 in (a, b):
                        block = "light_gray_concrete"
                if (a, b) == (0, 0) or (a, b) in hands[side]:
                    block = "black_concrete"
                x, z = (cx + a * (1 if dz > 0 else -1), cz + dz * 5) if dz else (cx + dx * 5, cz + a * (-1 if dx > 0 else 1))
                d.set(x, 11 + b, z, block)
    # Inside: weights hanging down the middle, a ladder, and the works above
    for y in range(3, 11):
        d.set(cx - 1, y, cz, "iron_chain[axis=y]")
        if y > 5:
            d.set(cx + 1, y, cz, "iron_chain[axis=y]")
    d.box(cx - 1, 2, cz, cx - 1, 3, cz, "waxed_copper_block")
    d.box(cx + 1, 5, cz, cx + 1, 6, cz, "waxed_copper_block")
    d.set(cx, 7, cz, None)
    for y in range(1, 8):
        d.set(cx - 3, y, cz - 3, "ladder[facing=south]")
        d.set(cx - 3, y, cz - 4, "wall") if d.get(cx - 3, y, cz - 4) is None or True else None
    for a in range(-2, 3):               # Wheels
        for b in range(-2, 3):
            if 1.5 < math.hypot(a, b) < 2.5 or (a == 0 or b == 0):
                d.set(cx + a, 11 + b, cz, "waxed_cut_copper")
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(cx + 3 if a == 0 else cx + 3, 10 + b, cz + 1 + a, "waxed_copper_block" if a or b else DARK)
    for z in range(cz - 4, cz + 5):
        d.set(cx, 11, z, DARK)
    for x in range(cx - 4, cx + 5):
        d.set(x, 11, cz, DARK) if x != cx else None
        d.set(x, 12, cz, TIMBER) if False else None
    d.set(cx, 15, cz - 3, "bell[attachment=double_wall,facing=east]") if False else None
    d.set(cx + 2, 8, cz + 3, "dark_oak_stairs[facing=south,half=top]")
    d.set(cx + 1, 8, cz + 3, "dark_oak_stairs[facing=east,half=bottom]")
    d.set(cx + 2, 9, cz + 3, "brown_candle[candles=3,lit=false]")
    d.set(cx + 3, 8, cz - 2, "anvil[facing=north]")
    d.loot(cx - 2, 8, cz + 3, "tools", "north")
    for a, b in ((-3, 2), (3, 2), (3, -2)):
        d.set(cx + a, 1, cz + b, stairs("dark_oak", "west" if a < 0 else "east"))
    for side in (-1, 1):
        d.set(cx + side * 4, 6, cz, LAMP)
        d.set(cx, 6, cz + side * 4, LAMP)
        d.set(cx, 14, cz + side * 3, LAMP)
        d.box(cx, 15, cz - 4, cx, 15, cz + 4, lambda x, y, z: None if abs(z - cz) == 3 else log(TIMBER, "z"))


def gate():
    """Two piers and a board: the mountain with two peaks, cream on red."""
    for x in (38, 50):
        d.box(x, 1, 86, x + 1, 5, 87, "foundation") if x == 50 else d.box(x - 1, 1, 86, x, 5, 87, "foundation")
    for a, b in ((37, 38), (50, 51)):
        d.box(a, 6, 86, b, 6, 87, "trim")
        d.set(a, 7, 86, LAMP)
        d.set(b, 7, 87, LAMP)
        d.set(a, 7, 87, slab("trim"))
        d.set(b, 7, 86, slab("trim"))
    d.box(39, 6, 86, 49, 6, 86, log(TIMBER, "x"))
    rows = ["RRRRCRR", "RCRCCCR", "CCCCCCC"]
    for k, row in enumerate(rows):
        for i, c in enumerate(row):
            d.set(41 + i, 9 - k, 86, "red_concrete" if c == "R" else CREAM)
    d.box(40, 10, 86, 48, 10, 86, slab("dark_oak"))
    for x in (40, 48):
        d.box(x, 7, 86, x, 9, 86, TIMBER)


def grounds():
    d.box(0, 0, 65, 88, 0, 67, "paving")
    for x in range(0, 89):
        for z in (65, 67):
            if (x * 7 + z) % 11 == 0:
                d.set(x, 0, z, "cobbles")
    d.box(42, 0, 64, 46, 0, 88, "paving_2")
    d.box(41, 0, 66, 41, 0, 88, "cobbles")
    d.box(47, 0, 66, 47, 0, 88, "cobbles")
    # A circle before the door, with the great fir in it
    for x in range(30, 59):
        for z in range(44, 68):
            r = math.hypot(x - 44, z - 57)
            if 5.2 < r <= 9.2 and z > 47:
                d.set(x, 0, z, "cobbles" if r < 8.4 else "paving_2")
            elif r <= 5.2:
                d.set(x, 0, z, "grass")
                if r > 4.3:
                    d.set(x, 1, z, slab("trim"))
    d.box(40, 0, 44, 48, 0, 50, "paving_2")
    # The fir: as tall as the eaves, with the ladder still against it
    for y in range(1, 14):
        d.set(44, y, 57, "spruce_log")
    for y in range(3, 16):
        k = 15 - y
        r = k * 0.22 + (0.9 if k % 3 == 2 else 0.3 if k % 3 == 1 else -0.1)
        for a in range(-5, 6):
            for b in range(-5, 6):
                if math.hypot(a, b) <= r + 0.2 and d.get(44 + a, y, 57 + b) is None:
                    d.set(44 + a, y, 57 + b, LAMP if (a * 3 + b * 5 + y * 7) % 13 == 0 and math.hypot(a, b) > r - 0.9 else "spruce_leaves[persistent=true]")
    d.set(44, 16, 57, LAMP)
    # Walks
    def walk(x1, z1, x2, z2, block="cobbles"):
        d.box(x1, 0, z1, x2, 0, z2, lambda x, y, z: block if d.get(x, 0, z) == "grass" else None)
    walk(0, 48, 2, 66)
    walk(14, 47, 16, 66)
    walk(21, 63, 23, 68)
    walk(73, 45, 75, 51)
    walk(73, 63, 75, 69)
    walk(53, 50, 66, 52)
    walk(66, 48, 78, 51)
    walk(59, 41, 60, 51)
    walk(22, 50, 35, 52)
    walk(16, 50, 22, 52)
    for x in (4, 9, 14, 19, 27, 34, 54, 62, 68, 80, 85):
        post(x, 64)
    for z in (70, 75, 80, 84):
        post(40, z)
        post(48, z)
    for z in range(69, 88):              # Low hedges along the drive
        for x in (39, 49):
            if z % 5:
                d.set(x, 1, z, "spruce_leaves[persistent=true]")
    for x, z, h in ((31, 71, 10), (34, 77, 12), (30, 83, 9), (35, 85, 8), (53, 72, 11), (52, 81, 10), (55, 87, 8), (86, 60, 10), (83, 54, 9), (62, 61, 8), (28, 59, 8), (1, 84, 9), (1, 72, 8), (87, 85, 8), (22, 54, 8), (86, 45, 9), (1, 45, 8)):
        fir(x, z, h)
    for x in (24, 30, 58, 66):           # Benches along the walk
        d.set(x, 1, 68, stairs("spruce", "south"))
        d.set(x + 1, 1, 68, stairs("spruce", "south"))
    # A snowman, with somebody's top hat
    d.set(35, 1, 67 - 4, "snow_block")
    d.set(35, 2, 63, "snow_block")
    d.set(35, 3, 63, "carved_pumpkin[facing=south]")
    d.set(35, 4, 63, "black_carpet")
    # A rail where the shelf ends
    for x in list(range(0, 8)) + list(range(84, 89)):
        d.set(x, 1, 31, "spruce_fence" if x % 4 else "spruce_log")
    gate()
    maze()
    rink()
    stable()
    clock()
    d.mark(0, 1, 66, "path", "west")
    d.mark(88, 1, 66, "path", "east")


def below():
    """The land under the cliff: rocks, a few firs, and a path from the cellar door to the stairs."""
    for x in range(0, 89):
        for z in range(0, 30):
            if d.get(x, LOW, z) == "grass" and dice.random() < 0.3:
                d.set(x, LOW, z, rock(x, LOW, z))
    for x, z, r in ((4, 6, 2.6), (25, 4, 2), (41, 3, 1.6), (62, 4, 2.4), (86, 4, 2.2), (4, 22, 2.2), (26, 9, 1.5), (87, 20, 2)):
        for a in range(-3, 4):
            for b in range(-3, 4):
                for y in range(0, 3):
                    if math.sqrt(a * a + b * b + (y * 1.3) ** 2) <= r and 0 <= x + a < 89 and 0 <= z + b < 89 and d.get(x + a, LOW + 1 + y, z + b) is None:
                        d.set(x + a, LOW + 1 + y, z + b, rock(0, 0, 0))
    for x in range(64, 73):
        for z in range(6, 8):
            d.set(x, LOW, z, "cobbles")
    for z in range(6, 27):
        for x in (66, 67, 68):
            if d.get(x, LOW, z) != "foundation":
                d.set(x, LOW, z, "cobbles") if (x + z) % 4 else None
    for x in range(66, 73):
        for z in (19, 24, 25):
            d.set(x, LOW, z, "cobbles") if d.get(x, LOW + 1, z) is None else None
    for x, z, h in ((12, 4, 7), (34, 2, 6), (55, 4, 8), (77, 3, 7), (2, 14, 8)):
        fir(x, z, h, LOW + 1)
    d.set(48, LOW + 1, 2, stairs("spruce", "south"))
    d.set(49, LOW + 1, 2, stairs("spruce", "south"))
    # The face of the rock where no house stands before it
    for x in range(0, 89):
        for y in range(LOW + 1, 0):
            if d.get(x, y, 30) is None:
                d.set(x, y, 30, rock(x, y, 30))
                if y < -2 - (x * 7 % 5) and d.get(x, y, 29) is None and dice.random() < 0.55:
                    d.set(x, y, 29, rock(x, y, 29))


base()
fronts()
roofs()
spire()
openings()
storeys()
plaster()
cellars()
baths()
stairs_and_shafts()
hall()
ground_west()
dining()
skis()
ballroom()
first_floor()
second_floor()
third_floor()
corridors()
attics()
lookout()
grounds()
porch()
verandas()
terraces()
winter_garden()
below()
d.save()
