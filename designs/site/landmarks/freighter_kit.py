"""The freighter on the beach, 133 long, 25 wide, 20 from keel to deck: one hull, cut into three plots of 45 in a line from north to south.

Everything is drawn in the coordinates of the whole ship: Z runs from 0 behind the stern to 134 before the bow, x from 0 to 44 with
the keel on 22. `Piece` cuts its own 45 rows out of that when it is saved, so what two neighbours draw at a joint always fits.

  Z 0-44    freighter_stern     joint at 44 | 45
  Z 45-89   freighter_hold      joint at 89 | 90
  Z 90-134  freighter_bow

Decks lie on layers 0, 5, 10, 15 and 20. Along both sides of deck 15 runs a passage, two wide, from end to end.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import ORDER, SIDES, Design, log, opposite, slab, stairs

CX = 22
DECKS = (0, 5, 10, 15, 20)
MAIN, FORE = 20, 25                                                 # The open deck, and the raised one at the bow
BREAK = 107                                                         # Where the forecastle begins
WEST, EAST = (11, 12), (32, 33)                                     # The two passages on deck 15
WATERLINE = 10
LAMP = "redstone_lamp"
BARS = "iron_bars"
PIPE = "polished_basalt"
STEEL = "polished_deepslate"
WHITE = "white_concrete"
CREAM = "smooth_sandstone"


# ------------------------------------------------------------------------------------------------ Lines of the hull

def between(table, y):
    """Values from a table of rows that start with a layer, mixed for the layers between."""
    if y <= table[0][0]:
        return table[0][1:]
    for low, high in zip(table, table[1:]):
        if y <= high[0]:
            t = (y - low[0]) / (high[0] - low[0])
            return tuple(a + (b - a) * t for a, b in zip(low[1:], high[1:]))
    return table[-1][1:]


#        layer, last row, half width there, length of the run, how full it is
AFT = [(0, 11, 0.4, 27, 1.5), (3, 10.5, 0.6, 26, 1.6), (6, 10, 1.0, 24, 1.7), (9, 10, 0.8, 21, 1.7), (11, 8, 1.6, 18, 1.8), (13, 5, 3.6, 17, 2.0),
       (15, 3, 5.4, 15, 2.2), (17, 2, 6.4, 14, 2.3), (20, 1.5, 7.4, 13, 2.4)]
#         layer, stem, length of the entrance, how full it is
STEM = [(0, 121, 25, 1.5), (5, 122, 25, 1.6), (10, 123.5, 25, 1.8), (15, 126, 24, 2.1), (20, 129.5, 23, 2.5), (25, 132.6, 22, 3.0), (27, 133.4, 22, 3.2)]
BILGE = [(0, 9.2), (1, 10.4), (2, 11.3), (3, 11.8), (4, 12)]


def half_beam(y, Z):
    """Half the width of the hull at this height, or -1 before the stem and behind the stern."""
    beam = between(BILGE, y)[0]
    end, width, run, full = between(AFT, y)
    stem, entrance, fuller = between(STEM, y)
    if Z < end - 0.5 or Z > stem + 0.3:
        return -1
    aft = min(1, max(0, (Z - end) / run))
    fore = min(1, max(0, (stem - Z) / entrance))
    back = width + (beam - width) * (1 - (1 - aft) ** full)
    front = beam * (1 - (1 - fore) ** fuller)
    return max(0.3, min(back, front))


def hull(x, y, Z):
    """Is this inside the ship, plates included?"""
    if y < 0:
        return False
    if abs(x - CX) <= half_beam(y, Z) + 0.01:
        return True
    # The bulb under the bow, and the tube the shaft comes out of
    if Z > 112 and ((x - CX) / 3.3) ** 2 + ((y - 3.9) / 3.9) ** 2 + ((Z - 122) / 8.6) ** 2 <= 1:
        return True
    return 9 <= Z <= 14 and math.hypot(x - CX, y - 5) <= 1.5


def top(Z):
    """The highest layer of her side."""
    if Z >= BREAK:
        return 27 if Z > 122 else 26
    return {BREAK - 1: 24, BREAK - 2: 23, BREAK - 3: 22}.get(Z, 21 if Z > BREAK - 7 or Z < 14 else MAIN)


def deck(Z):
    return FORE if Z >= BREAK else MAIN


def shell(x, y, Z):
    """Is this one of her plates?"""
    if not hull(x, y, Z) or y > top(Z):
        return False
    return y == 0 or not hull(x, y - 1, Z) or y > deck(Z) and any(not hull(x + a, y, Z + b) for a, b in SIDES.values()) \
        or any(not hull(x + a, y, Z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) and y <= deck(Z)


# ------------------------------------------------------------------------------------------------ Paint and rust

def grain(*at):
    """A number between 0 and 1 that depends on nothing but the place."""
    h = 2166136261
    for each in at:
        h = ((h ^ (int(each) & 0xffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    h = (h * 1274126177) & 0xffffffff
    return ((h ^ h >> 16) & 0xffff) / 65535


def noise(x, y, z, seed=0):
    """Smooth, between 0 and 1."""
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
    u, v, w = (t * t * (3 - 2 * t) for t in (x - xi, y - yi, z - zi))
    total = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                total += grain(xi + a, yi + b, zi + c, seed) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
    return total


def rust(x, y, Z, seed=0):
    """How far gone the steel is here: large patches, and streaks that run down."""
    along = Z + x * 0.7
    patch = noise(x / 13, y / 8, Z / 13, seed + 1)
    streak = noise(along / 1.9, y / 13, 0, seed + 2)
    small = noise(x / 4, y / 3.5, Z / 4, seed + 3)
    return 0.5 * patch + 0.32 * streak + 0.18 * small


def pick(value, *steps):
    """pick(0.4, "a", 0.3, "b", 0.6, "c") is "b"."""
    for block, limit in zip(steps[::2], steps[1::2]):
        if value < limit:
            return block
    return steps[-1]


def paint(x, y, Z):
    """The plates outside: red lead below the old waterline, a green that has faded above it, and rust through both."""
    r = rust(x, y, Z)
    if y <= WATERLINE - 1:
        r += 0.02 * (4 - y) + max(0, 0.02 * (20 - Z))                                         # Weed and mud have kept the lowest plates brown
        return pick(r, "orange_terracotta", 0.27, "waxed_cut_copper", 0.37, "red_terracotta", 0.55, "brown_terracotta", 0.68, "brown_concrete")
    if y == WATERLINE or y == WATERLINE + 1 and r < 0.47:
        return pick(r, "white_terracotta", 0.46, "light_gray_terracotta", 0.53, "waxed_cut_copper", 0.6, "orange_terracotta", 0.7, "brown_terracotta")
    edge = deck(Z) - y
    r += 0.10 if edge in (0, 1) else 0.05 if y < WATERLINE + 3 else 0
    return pick(r, "waxed_oxidized_copper", 0.46, "waxed_weathered_copper", 0.535, "waxed_exposed_copper", 0.59, "waxed_cut_copper", 0.65, "red_terracotta", 0.72, "brown_terracotta")


def rusty(x, y, Z):
    """Bare steel inside: ribs, bulkheads and hold floors."""
    return pick(rust(x, y, Z, 7), "orange_terracotta", 0.28, "waxed_cut_copper", 0.4, "brown_terracotta", 0.56, "red_terracotta", 0.68, "brown_concrete")


def bulkhead(x, y, Z):
    """A wall between a hold and the rooms where people slept and washed: painted once, as high as they lived."""
    if 11 <= y <= 14 or 16 <= y <= 19:
        return pick(rust(x, y, Z, 43), "white_concrete" if y > 15 else "light_gray_concrete", 0.55, "white_terracotta", 0.66, "brown_terracotta")
    return rusty(x, y, Z)


def planks(x, y, Z):
    """The open decks: red once, now brown."""
    return pick(rust(x, y, Z, 11), "waxed_exposed_copper", 0.27, "waxed_cut_copper", 0.35, "red_terracotta", 0.53, "brown_terracotta", 0.66, "brown_concrete")


def house_paint(x, y, Z):
    """The white of the superstructure, with rust running down from every sill."""
    along = Z + x
    r = 0.34 * noise(x / 9, y / 9, Z / 9, 24) + 0.5 * noise(along / 1.3, y / 9, 0, 25) + 0.16 * noise(x / 3, y / 3, Z / 3, 26)
    return pick(r, "white_concrete", 0.56, "calcite", 0.63, "white_terracotta", 0.7, "waxed_exposed_copper", 0.77, "orange_terracotta")


# ------------------------------------------------------------------------------------------------ The piece

class Piece(Design):
    """45 rows of the ship, drawn in the coordinates of the whole. Once `closed`, whatever is put inside leaves her plates alone."""

    def __init__(self, id, name, first):
        super().__init__(id, name, size=45, world="site")
        self.first, self.last = first, first + 44
        self.size = 135
        self.plates, self.closed = set(), False

    def set(self, x, y, Z, block):
        at = int(x), int(y), int(Z)
        # Her bottom may be painted from inside, as it is the floor there
        if self.first <= Z <= self.last and not (self.closed and at in self.plates and (at[1] > 0 or (at[0], 1, at[2]) in self.plates or not hull(at[0], 1, at[2]))):
            super().set(x, y, Z, block)

    def clear(self, x1, y1, z1, x2, y2, z2):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for Z in range(min(z1, z2), max(z1, z2) + 1):
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    if not (self.closed and (x, y, Z) in self.plates):
                        self.blocks.pop((x, y, Z), None)

    def cut(self, x1, y1, z1, x2, y2, z2, when=None):
        """Burns a hole into anything, plates included. Ground that is laid open becomes ground again."""
        for y in range(y1, y2 + 1):
            for Z in range(z1, z2 + 1):
                for x in range(x1, x2 + 1):
                    if when is None or when(x, y, Z):
                        self.plates.discard((x, y, Z))
                        self.blocks.pop((x, y, Z), None)

    def side(self, side, y, Z):
        """The x of her outermost plate at this height; side is -1 for west and 1 for east."""
        x = CX
        while hull(x + side, y, Z):
            x += side
        return x

    def plate(self, side, y, Z, block):
        """Paints one outer plate."""
        x = self.side(side, y, Z)
        if (x, y, Z) in self.plates and (x, y, Z) in self.blocks:
            self.blocks[x, y, Z] = block

    def lay(self):
        """Her plates, her decks and the passages. Everything else belongs to the three pieces."""
        for Z in range(self.first, self.last + 1):
            for y in range(0, top(Z) + 1):
                for x in range(CX - 13, CX + 14):
                    if not hull(x, y, Z):
                        continue
                    if shell(x, y, Z):
                        self.set(x, y, Z, paint(x, y, Z) if y > 0 else "brown_terracotta")
                        self.plates.add((x, y, Z))
                    elif y == deck(Z):
                        self.set(x, y, Z, planks)
        # Shell plates that lie on a deck's own layer are walked on, so they look like the deck
        for (x, y, Z) in self.plates:
            if y == deck(Z) and hull(x, y + 1, Z) and y == top(Z):
                self.blocks[x, y, Z] = paint(x, y, Z)
        self.closed = True

    def room(self, x1, y, z1, x2, z2, floor, high=4):
        """A floor inside the hull, and empty space above it."""
        for x in range(x1, x2 + 1):
            for Z in range(z1, z2 + 1):
                if hull(x, y, Z):
                    self.set(x, y, Z, floor)
                    self.clear(x, y + 1, Z, x, y + high, Z)

    def wall(self, x1, y1, z1, x2, y2, z2, block):
        """A bulkhead: fills only what lies inside her."""
        self.box(x1, y1, z1, x2, y2, z2, lambda x, y, Z: (block(x, y, Z) if callable(block) else block) if hull(x, y, Z) else None)

    def passages(self, z1, z2, floor="cyan_terracotta"):
        """Both passages on deck 15, with the pipes and the lamps under their ceilings."""
        for side, lanes, wall in ((-1, WEST, 13), (1, EAST, 31)):
            outer = lanes[0] if side < 0 else lanes[1]
            inner = lanes[1] if side < 0 else lanes[0]
            for Z in range(z1, z2 + 1):
                for x in lanes:
                    self.set(x, 15, Z, floor)
                    self.clear(x, 16, Z, x, 19, Z)
                self.set(wall, 15, Z, floor)
                self.box(wall, 16, Z, wall, 19, Z, lambda x, y, Z: "light_gray_concrete" if y > 17 else pick(rust(x, y, Z, 31), "green_terracotta", 0.62, "brown_terracotta"))
                self.set(outer, 19, Z, log(PIPE, "z"))
                self.set(inner, 19, Z, LAMP if Z % 7 == 3 else None)

    def rail(self, cells, y, gaps=(), block=BARS):
        """A railing along the edge of a deck whose floor is layer y."""
        cells = set(cells)
        for x, Z in cells:
            if (x, Z) in gaps or self.get(x, y + 1, Z) is not None:
                continue
            if any((x + a, Z + b) not in cells for a, b in SIDES.values()):
                self.set(x, y + 1, Z, block)

    def deck_rails(self, z1, z2, gaps=()):
        """Railings along the open deck, except where there are plates instead."""
        for Z in range(z1, z2 + 1):
            for side in (-1, 1):
                x = self.side(side, MAIN, Z)
                if top(Z) == MAIN and (x, Z) not in gaps:
                    self.set(x, MAIN + 1, Z, BARS)

    def ladder(self, x, y1, y2, Z, facing, back=None):
        self.box(x, y1, Z, x, y2, Z, f"ladder[facing={facing}]")
        if back:
            dx, dz = SIDES[facing]
            self.box(x - dx, y1, Z - dz, x - dx, y2, Z - dz, back)

    def save(self):
        """Cuts her own rows out and hands them to the kit."""
        self.blocks = {(x, y, Z - self.first): block for (x, y, Z), block in self.blocks.items() if self.first <= Z <= self.last}
        self.marks = [{**each, "z": each["z"] - self.first} for each in self.marks]
        self.size = 45
        super().save()


# ------------------------------------------------------------------------------------------------ Things

def flap(material, facing, open=True, half="bottom"):
    """A trapdoor: open it stands upright against the block behind it and looks towards `facing`."""
    return f"{material}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


GRATE = "iron_trapdoor[facing=north,half=top,open=false]"


def button(facing, material="stone"):
    return f"{material}_button[face=wall,facing={facing}]"


def chip(material="stone"):
    return f"{material}_button[face=floor,facing=north]"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def drum(facing="up"):
    return f"barrel[facing={facing}]"


def bunk(d, x, y, Z, facing, low="brown", high="white", wood="spruce"):
    """Two beds, one over the other, feet at x, Z."""
    d.bed(x, y, Z, facing, low)
    dx, dz = SIDES[facing]
    for i in (0, 1):
        d.set(x + dx * i, y + 1, Z + dz * i, slab(wood, top=True))
    d.bed(x, y + 2, Z, facing, high)


def chair(d, x, y, Z, facing, wood="spruce"):
    """`facing` is the way you look when you sit in it."""
    d.set(x, y, Z, stairs(wood, opposite(facing)))


def bottles(d, x, y, Z, high=2):
    """Two gas bottles of a burner: one blue, one red."""
    for i, colour in enumerate(("light_blue_terracotta", "red_concrete")):
        d.set(x + i, y, Z, colour)
        d.set(x + i, y + 1, Z, "stone_brick_wall" if high > 1 else None)


def container(d, x, y, Z, length, colour, second=None, open=None, trim=None):
    """Three wide, three high, along the ship. `open` is a set of ends, "n" and "s", through which one walks in."""
    for i in range(length):
        for w in range(3):
            for h in range(3):
                end, edge = i in (0, length - 1), w in (0, 2)
                if open and w == 1 and h < 2 and (0 < i < length - 1 or i == 0 and "n" in open or i == length - 1 and "s" in open):
                    continue
                worn = rust(x + w, y + h, Z + i, 81) > 0.6 and w != 1
                d.set(x + w, y + h, Z + i, "brown_terracotta" if worn else trim if trim and end and edge else second if second and i % 2 else colour)


ANCHOR = (".###.", "..#..", "..#..", "#.#.#", "#.#.#", ".###.")


def anchor(put, a, y, block):
    """The sign: an anchor that has lost its ring, five wide and six high, its lowest left corner at a, y. put(along, layer, block)."""
    for row, line in enumerate(ANCHOR):
        for i, char in enumerate(line):
            if char == "#":
                put(a + i, y + 5 - row, block)


def plates_on_sand(d, x1, Z1, x2, Z2, high=1, seed=0):
    """Plates of hull that lie in a heap, each a little smaller than the one below."""
    for h in range(high):
        for x in range(x1 + h // 2, x2 + 1 - (h + 1) // 2):
            for Z in range(Z1 + (h + 1) // 2, Z2 + 1 - h // 2):
                d.set(x, 1 + h, Z, paint(x * 3, (3, 14, 6, 17, 12)[(h + seed) % 5], Z * 2 + 40 * h))


def tarpaulin(d, x1, Z1, x2, Z2, high, colours=("light_blue_wool", "light_blue_wool", "white_wool"), step=1):
    """A sheet tied to her side at the east edge (step 1) or the west edge (-1), falling away to two poles."""
    across = list(range(x1, x2 + 1))[::-step]
    for i, x in enumerate(across):
        y = high - i // 3
        for Z in range(Z1, Z2 + 1):
            d.set(x, y, Z, colours[(Z - Z1) // 2 % len(colours)])
    for Z in (Z1, Z2):
        d.box(across[-1], 1, Z, across[-1], high - (len(across) - 1) // 3 - 1, Z, "spruce_fence")


# ------------------------------------------------------------------------------------------------ The rooms that are cut in two

def ladder_rooms(d, z1, z2, up=()):
    """The narrow stack of rooms between two bulkheads, four decks high, through which a joint runs. Each half has its own stairs along
    its bulkhead. `up` are the rows of stairs that go on to the open deck. Returns nothing; the rooms still have to be furnished."""
    for y, colour in ((0, "brown_terracotta"), (5, "gray_terracotta"), (10, "green_terracotta"), (15, "cyan_terracotta")):
        d.room(10, y, z1, 34, z2, colour)
        if y < 15:
            for x in (18, 26):
                d.wall(x, y + 1, z1, x, y + 4, z2, lambda x, y, Z: pick(rust(x, y, Z, 41), "light_gray_concrete", 0.6, "white_terracotta"))
                for Z in (z1 + 1, z2 - 1):
                    d.clear(x, y + 1, Z, x, y + 2, Z)
    d.passages(z1, z2)
    for x in (13, 31):
        for Z in (z1 + 1, z2 - 1):
            d.clear(x, 16, Z, x, 17, Z)
    for lane in (z1, z2):
        for y in (0, 5, 10) + ((15,) if lane in up else ()):
            d.flight(20, y + 1, lane, "east", 5, 1, STEEL, STEEL)
        for y in (4, 9, 14, 19):
            d.set(25, y, lane, LAMP)


def bow_joint(d):
    """Z 87-92. Ballast pumps, rope and paint, the deck hands' bunks, their washing."""
    ladder_rooms(d, 87, 92, up=(87,))
    for lane, s in ((87, 1), (92, -1)):
        door, cut = lane + s, lane + 2 * s
        # Deck 0: two pumps and their pipes
        for x in (15, 29):
            d.set(x, 1, cut, "gray_concrete")
            d.set(x, 2, cut, "light_gray_concrete")
            d.box(x, 3, cut, x, 4, cut, log(PIPE))
            d.set(x + (1 if x < CX else -1), 2, cut, button("east" if x < CX else "west"))
        d.box(13, 4, lane, 17, 4, lane, log(PIPE, "x"))
        d.box(27, 4, lane, 31, 4, lane, log(PIPE, "x"))
        d.box(13, 1, lane, 13, 3, lane, log(PIPE))
        d.box(31, 1, lane, 31, 3, lane, log(PIPE))
        d.set(17, 1, cut, drum())
        d.set(27, 1, cut, "cauldron")
        # Deck 5: rope in the west, paint in the east
        for x, high, block in ((12, 2, "packed_mud"), (13, 1, "packed_mud"), (15, 3, "stripped_spruce_log[axis=x]"), (16, 2, "stripped_spruce_log[axis=x]")):
            d.box(x, 6, cut, x, 5 + high, cut, block)
        d.box(12, 6, lane, 16, 6, lane, slab("spruce", top=True))
        d.box(12, 8, lane, 16, 8, lane, slab("spruce", top=True))
        for x, block in ((12, "white_candle[candles=3,lit=false]"), (13, "brown_carpet"), (15, "flower_pot"), (16, "brown_carpet")):
            d.set(x, 7, lane, block)
        for i, x in enumerate((28, 29, 30, 31, 32)):
            d.set(x, 6, lane, drum())
            d.set(x, 7, lane, ("red_concrete", "brown_concrete", "white_concrete", drum(), "green_concrete")[i] if (i + lane) % 3 else None)
        d.box(30, 6, cut, 32, 6, cut, slab("spruce", top=True))
        d.set(31, 7, cut, "flower_pot")
        d.set(28, 6, cut, "brown_concrete")
        # Deck 10: bunks on both sides
        bunk(d, 14, 11, cut, "west", "green" if s > 0 else "brown", "white")
        bunk(d, 30, 11, cut, "east", "light_gray", "brown" if s > 0 else "green")
        d.set(16, 11, cut, "barrel[facing=east]")
        d.set(16, 12, cut, "white_carpet" if s > 0 else "flower_pot")
        d.set(28, 11, cut, "barrel[facing=west]")
        d.set(28, 12, cut, "potted_dead_bush" if s > 0 else "brown_candle[candles=1,lit=false]")
        for x in (12, 14, 15, 29, 30, 32):
            d.box(x, 11, lane, x, 12, lane, "light_gray_terracotta" if x % 2 else "cyan_terracotta")
        d.set(13, 11, lane, stairs("spruce", "north" if s < 0 else "south"))
        d.set(16, 14, door, LAMP)
        d.set(28, 14, door, LAMP)
        # Deck 15: tubs, a line of washing that nobody took down
        d.set(15, 16, lane, "water_cauldron[level=1]")
        d.set(16, 16, lane, "cauldron")
        d.box(28, 16, lane, 29, 17, lane, "smooth_quartz")
        d.set(28, 17, lane, "blast_furnace[facing=%s,lit=false]" % ("south" if s > 0 else "north"))
        for x, colour in ((15, "white_wool"), (16, "light_blue_wool"), (18, "brown_wool"), (26, "white_wool"), (28, "orange_wool")):
            d.set(x, 19, cut, colour)
            d.set(x, 18, cut, colour.replace("wool", "wool") if x in (16, 26) else None)
        d.set(22, 19, cut, LAMP)


def stern_joint(d):
    """Z 41-47. Fuel pumps, spare parts, the engine hands' bunks, a room for games."""
    ladder_rooms(d, 41, 47, up=(47,))
    for lane, door, cut, s in ((47, 46, 45, -1), (41, 42, 44, 1)):
        facing = "north" if s < 0 else "south"
        # Deck 0: fuel pumps, the pipes run on through the cut
        for x in (14, 16, 28, 30):
            d.box(x, 3, min(cut, door), x, 3, max(cut, door), log(PIPE, "z"))
        for x in (15, 29):
            d.set(x, 1, cut, "green_terracotta")
            d.set(x, 2, cut, "waxed_copper_block")
            d.set(x, 3, cut, log(PIPE))
            d.set(x, 4, cut, log(PIPE))
        for x in (13, 31):
            d.box(x, 1, lane, x, 4, lane, log(PIPE))
        d.set(17, 1, lane, "cauldron")
        d.set(27, 1, lane, drum())
        d.set(28, 1, lane, drum("north"))
        # Deck 5: spare parts, a bench
        for x in (12, 14, 16):
            d.box(x, 6, lane, x, 8, lane, log("stripped_spruce_log"))
        for x in (13, 15):
            d.set(x, 6, lane, drum(facing))
            d.set(x, 7, lane, slab("spruce"))
            d.set(x, 8, lane, drum(facing) if x == 13 else "waxed_copper_block")
        d.box(12, 6, cut, 15, 6, cut, slab("smooth_stone", top=True))
        d.set(12, 7, cut, "anvil[facing=east]")
        d.set(14, 7, cut, chip())
        for i, x in enumerate((28, 30, 32)):
            d.box(x, 6, lane, x, 6 + i % 2, lane, "gray_concrete")                                         # Pistons
            d.set(x, 7 + i % 2, lane, "heavy_weighted_pressure_plate")
        d.box(30, 6, cut, 32, 6, cut, slab("spruce", top=True))
        d.set(31, 7, cut, "stonecutter[facing=north]")
        # Deck 10: bunks
        bunk(d, 14, 11, cut, "west", "light_blue" if s < 0 else "gray", "white")
        bunk(d, 30, 11, cut, "east", "brown", "light_blue" if s > 0 else "white")
        d.set(16, 11, cut, "barrel[facing=east]")
        d.set(16, 12, cut, "flower_pot")
        d.set(28, 11, cut, "barrel[facing=west]")
        d.set(28, 12, cut, "white_carpet")
        for x in (12, 13, 15, 16, 29, 31, 32):
            d.box(x, 11, lane, x, 12, lane, "light_gray_terracotta" if x % 2 else "brown_terracotta")
        d.set(16, 14, door, LAMP)
        d.set(28, 14, door, LAMP)
        d.set(22, 19, cut, LAMP)
    # Deck 15: a table for table tennis that the cut will go through, darts, a bench
    d.box(27, 16, 43, 28, 16, 46, slab("waxed_oxidized_cut_copper", top=True))
    d.box(27, 17, 45, 28, 17, 45, "white_carpet")
    d.set(15, 18, 41, "target")
    d.box(14, 16, 44, 14, 16, 46, stairs("spruce", "west"))
    d.set(16, 16, 45, slab("spruce", top=True))
    d.set(16, 17, 45, "light_weighted_pressure_plate")
    d.set(17, 16, 41, "bookshelf")
    d.set(18, 16, 41, "jukebox")
    d.set(29, 16, 41, "barrel[facing=south]")
