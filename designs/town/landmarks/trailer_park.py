"""A trailer park on a gravel loop: eight homes that nobody would confuse, round a green they all shared.

Clockwise from the north-west: the flower lady, the burnt one, the radio amateur, the silver caravan, the fisherman,
the warden, the bus, the family with the children. On the green the wash house, the washing and the fire pit, where
eight different chairs, one from each home, still stand in a ring. A pink bird taller than the homes marks the way in.

`Home` draws a home as if it looked south, then turns it and sets it askew by shifting it one block every few.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, turned

d = Design("trailer_park", "Trailer park", world="town", entrance=22)
S = d.size
rnd = d.random
LEAVES = "wood_leaves[persistent=true]"


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def button(facing, kind="stone"):
    return f"{kind}_button[face=wall,facing={facing}]"


def candles(n, colour="white"):
    return f"{colour}_candle[candles={n},lit=false]"


# ---------------------------------------------------------------- the ground: grass worn down to dirt, and the loop

def loop(x, z):
    """How far this place is from the middle of the loop, 1 being the middle of the track."""
    return (abs((x - 21.5) / 10.3) ** 3 + abs((z - 21.8) / 10.3) ** 3) ** (1 / 3)


for x in range(S):
    for z in range(S):
        r = loop(x, z)
        track = 0.86 < r < 1.15 or 20 <= x <= 24 and z > 30
        n = rnd.random()
        if track:
            rut = abs(r - 0.94) < 0.04 or abs(r - 1.07) < 0.04 or z > 33 and x in (21, 23)
            block = "dirt_path" if rut and n < 0.88 else "coarse_dirt" if n < 0.07 else "gravel"
        else:
            block = "coarse_dirt" if n < 0.07 else "dirt_path" if n < 0.1 and 0.7 < r < 1.4 else "grass"
        d.set(x, 0, z, block)
        if not track and block == "grass" and 0.17 < n < 0.29:
            d.set(x, 1, z, "short_grass" if n < 0.26 else "fern")


# ---------------------------------------------------------------- homes

class Home:
    """u runs from 0 along the front, v from 0 at the front wall to the back; v below 0 is the yard. Floor on layer 1,
    so people stand on layer 2. `x, z` is the front corner with u = 0; `skew` is the shift per block of length."""

    def __init__(self, x, z, turns, length, depth, skew=0.0):
        self.x, self.z, self.turns, self.length, self.depth, self.skew = x, z, turns, length, depth, skew

    def place(self, u, v):
        px, pz = u, -v - math.floor(min(max(u, 0), self.length - 1) * self.skew + 0.5)
        for _ in range(self.turns):
            px, pz = -pz, px
        return self.x + px, self.z + pz

    def set(self, u, y, v, block):
        if block is None:
            return
        x, z = self.place(u, v)
        if block == "":
            d.blocks.pop((x, y, z), None)
        elif 0 <= x < S and 0 <= z < S:
            d.set(x, y, z, block if block == "air" else turned(block, self.turns))

    def box(self, u1, y1, v1, u2, y2, v2, block):
        for u in range(u1, u2 + 1):
            for y in range(y1, y2 + 1):
                for v in range(v1, v2 + 1):
                    self.set(u, y, v, block(u, y, v) if callable(block) else block)

    def shell(self, wall, stripe, door, windows, floor="floor", roof="roof", back=None, lining=None):
        """Skirting, walls with a band under the windows, a bowed roof, a door with a step."""
        L, D = self.length - 1, self.depth - 1
        self.box(-1, 1, -1, L + 1, 5, D + 1, lambda u, y, v: "" if y > 1 else None)
        self.box(0, 1, 0, L, 1, D, floor)
        for u in range(L + 1):
            for v in range(D + 1):
                if u in (0, L) or v in (0, D):
                    self.set(u, 1, v, "foundation" if (u + v) % 4 == 0 else "wood")
                    self.set(u, 2, v, stripe), self.set(u, 3, v, wall), self.set(u, 4, v, wall)
                if v == 0:
                    self.set(u, 5, v, stairs(roof, "north"))
                elif v == D:
                    self.set(u, 5, v, stairs(roof, "south"))
                else:
                    self.set(u, 5, v, roof)
        for u, v in ((0, 0), (L, 0), (0, D), (L, D)):
            self.box(u, 2, v, u, 4, v, "wood")
        for u in windows:
            self.set(u, 3, 0, "glass_pane")
        for u in back if back is not None else windows:
            self.set(u, 3, D, "glass_pane")
        for u in range(1, L):                                      # shutters at the back
            seen = back if back is not None else windows
            if u not in seen and (u - 1 in seen or u + 1 in seen):
                self.set(u, 3, D + 1, trap("wood", "north", open=True))
            elif u in seen:
                self.set(u, 2, D + 1, trap("wood", "north", "top"))
        self.door(door)

    def door(self, u, open=False):
        for y, half in ((2, "lower"), (3, "upper")):
            self.set(u, y, 0, f"wood_door[facing=north,half={half},hinge=left,open={str(open).lower()}]")
        self.set(u, 1, -1, stairs("wood", "north"))
        for y in (2, 3, 4):
            self.set(u, y, -1, "")

    def bed(self, u, v, facing, colour):
        du, dv = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}[facing]
        self.set(u, 2, v, f"{colour}_bed[facing={facing},part=foot]"), self.set(u + du, 2, v + dv, f"{colour}_bed[facing={facing},part=head]")

    def loot(self, u, v, table, facing="south", y=2):
        self.set(u, y, v, f"loot:{table}[facing={facing}]")

    def kitchen(self, u, v, n=3, facing="south"):
        """A stove, a sink and a worktop side by side."""
        parts = [f"furnace[facing={facing},lit=false]", "cauldron", slab("wood", True), "barrel[facing=up]"]
        for i in range(n):
            self.set(u + i, 2, v, parts[i])
        self.set(u, 4, v, slab("smooth_stone", True))


def flower_lady():
    """Twelve kinds of flowers, wool in every colour, a cake on the table and a cushion for the cat."""
    h = Home(3, 8, 0, 13, 7, 0.17)
    h.shell("wall", "accent", 5, (2, 3, 7, 8, 11), back=(2, 6, 7, 10))
    L, D = 12, 6
    for u in range(-1, 14):                                         # she alone had a real roof
        for v, y, side in ((-1, 5, "north"), (0, 6, "north"), (1, 7, "north"), (2, 8, "north"), (7, 5, "south"), (6, 6, "south"), (5, 7, "south"), (4, 8, "south")):
            h.set(u, y, v, stairs("roof", side))
        h.set(u, 9, 3, slab("roof"))
        for v in range(0, 7):
            h.set(u, 5, v, "wood" if 0 <= u <= 12 else None)
        if u in (0, 12):
            h.box(u, 6, 1, u, 6, 5, "wall"), h.box(u, 7, 2, u, 7, 4, "wall"), h.set(u, 8, 3, "wall"), h.set(u, 7, 3, "glass_pane")
    h.box(9, 2, 1, 9, 4, 5, "calcite"), h.box(9, 2, 2, 9, 3, 2, "")
    h.box(1, 2, 1, 8, 2, 5, "pink_carpet")
    h.kitchen(1, 5, 4), h.set(4, 3, 5, "potted_lily_of_the_valley")
    h.set(2, 2, 2, "wood_fence"), h.set(2, 3, 2, "white_carpet"), h.set(1, 2, 2, stairs("wood", "west")), h.set(3, 2, 2, stairs("wood", "east"))
    h.set(2, 2, 3, "wood"), h.set(2, 3, 3, "cake[bites=1]"), h.set(2, 2, 2, "wood"), h.set(2, 3, 2, "flower_pot")
    for i, c in enumerate(("red", "orange", "yellow", "lime", "light_blue", "purple")):   # her knitting
        h.set(6 + i % 3, 2 + i // 3, 5, f"{c}_wool")
    h.set(8, 2, 1, stairs("wood", "east")), h.set(8, 2, 4, "loom[facing=west]"), h.set(7, 2, 1, "red_carpet"), h.set(6, 2, 1, "decorated_pot[facing=south]")
    h.box(10, 2, 1, 11, 2, 5, "white_carpet"), h.bed(10, 4, "north", "pink"), h.bed(11, 4, "north", "magenta"), h.set(11, 2, 1, "barrel[facing=up]"), h.set(11, 3, 1, "potted_pink_tulip"), h.loot(11, 2, "home", "west")
    # porch and beds
    h.box(3, 0, -2, 9, 0, -1, "floor"), h.set(5, 1, -1, stairs("wood", "north"))
    for u in (3, 9):
        h.box(u, 1, -2, u, 4, -2, "wood_fence")
    h.box(2, 5, -2, 10, 5, -2, slab("roof", True)), h.box(2, 5, -1, 10, 5, -1, slab("roof", True))
    h.set(8, 1, -1, stairs("wood", "east")), h.set(7, 1, -1, slab("wood", True)), h.set(7, 2, -1, "potted_azalea_bush")
    flowers = ["poppy", "dandelion", "allium", "azure_bluet", "red_tulip", "oxeye_daisy", "cornflower", "orange_tulip", "blue_orchid", "white_tulip", "lily_of_the_valley", "pink_tulip"]
    for i, u in enumerate((0, 1, 2, 10, 11, 12)):
        for v in (-1, -2):
            h.set(u, 0, v, "grass"), h.set(u, 1, v, flowers[(i * 2 - v) % 12])


def burnt():
    """The night it burned they carried water from the wash house. Somebody still puts flowers on the step."""
    h = Home(20, 5, 0, 12, 6, -0.17)
    L, D = 11, 5
    h.box(-1, 1, -1, L + 1, 6, D + 1, "")

    def char(u, y, v):
        hurt = 0.1 + 0.16 * (y - 2) + 0.05 * u
        if y > 2 and rnd.random() < hurt:
            return None
        return ("coal_block", "black_concrete", "polished_blackstone", "black_terracotta")[int(rnd.random() * 4)] if u > 2 or y > 3 else "wall"
    for u in range(L + 1):
        for v in range(D + 1):
            h.set(u, 0, v, "coarse_dirt")
            h.set(u, 1, v, "foundation" if u in (0, L) or v in (0, D) else "coal_block" if rnd.random() < 0.3 else "gray_concrete" if rnd.random() < 0.4 else "blackstone")
            if u in (0, L) or v in (0, D):
                for y in (2, 3, 4):
                    h.set(u, y, v, char(u, y, v))
    for u in (0, 3, 6, 9):                                             # ribs of the roof
        h.box(u, 2, 0, u, 4, 0, "polished_basalt[axis=y]"), h.box(u, 2, D, u, 4, D, "polished_basalt[axis=y]")
        h.box(u, 5, 0, u, 5, D if u != 6 else 2, "polished_basalt[axis=z]")
    h.box(0, 5, 0, 2, 5, D, "roof")
    h.box(3, 5, D, 9, 5, D, "polished_basalt[axis=x]")
    h.set(4, 2, 0, ""), h.set(4, 3, 0, ""), h.set(4, 4, 0, ""), h.set(4, 1, -1, stairs("wood", "north")), h.set(4, 1, 0, "blackstone")
    h.box(1, 2, 4, 1, 2, 4, "furnace[facing=south,lit=false]"), h.set(2, 2, 4, "cauldron"), h.set(1, 4, 4, slab("smooth_stone", True))
    h.box(9, 2, 3, 10, 2, 4, "iron_bars"), h.set(7, 2, 4, "polished_blackstone_slab[type=bottom]"), h.set(7, 2, 1, "polished_basalt[axis=x]"), h.set(8, 2, 1, "polished_basalt[axis=x]")
    h.loot(1, 1, "home", "east")
    h.set(3, 1, -1, "potted_poppy"), h.set(5, 1, -1, candles(4)), h.set(5, 1, -2, "pink_petals[facing=north,flower_amount=2]"), h.set(3, 1, -2, "cornflower")
    h.set(6, 1, -2, "cauldron"), h.set(8, 1, -2, "cauldron")
    for u, v in ((10, -1), (12, 2), (12, 4), (7, -1)):
        h.set(u, 0, v, "coal_block" if v == 2 else "coarse_dirt")


def radio_amateur():
    """He talked to the whole world, and at the end to whoever was left: three beds, a map, a list of ticks."""
    h = Home(35, 3, 1, 12, 6, 0.17)
    h.shell("accent", "wall", 5, (2, 3, 8), back=(3, 9), roof="weathered_cut_copper")
    h.box(1, 2, 1, 1, 2, 3, slab("wood", True)), h.box(1, 3, 1, 1, 3, 3, "observer[facing=east]"), h.set(1, 4, 1, "note_block"), h.set(1, 4, 2, "redstone_lamp")
    h.set(1, 3, 2, "lodestone"), h.set(2, 2, 2, stairs("wood", "east"))
    h.box(3, 2, 3, 6, 2, 3, "cyan_carpet"), h.box(4, 2, 2, 6, 2, 2, "cyan_carpet")
    h.kitchen(2, 4, 3), h.set(5, 2, 4, "crafting_table")
    h.box(7, 2, 1, 7, 4, 4, "white_concrete"), h.box(7, 2, 2, 7, 3, 2, "")
    for i, c in enumerate(("green", "yellow", "blue", "lime")):              # the map
        h.set(6 if i < 0 else 7, 4 - i % 2, 3 + i // 2, f"{c}_terracotta")
    h.set(6, 3, 3, button("west", "polished_blackstone")), h.set(6, 4, 4, button("west", "polished_blackstone"))
    h.bed(8, 3, "north", "cyan"), h.bed(9, 3, "north", "gray"), h.bed(10, 3, "north", "gray"), h.loot(10, 1, "tools", "west")
    h.box(8, 2, 1, 9, 2, 2, "gray_carpet")
    # the big dish on the roof, looking up to the south, and the mast that can be seen from the road
    for a in range(-2, 3):
        for b in range(-2, 3):
            r = math.hypot(a, b)
            if r < 2.6:
                d.set(39 + (r <= 1.5), 9 + b, 7 + a, "white_concrete")
    d.box(40, 6, 7, 40, 8, 7, "wood_fence"), d.set(40, 8, 7, "white_concrete"), d.set(39, 9, 7, "lightning_rod[facing=west]"), d.set(38, 9, 7, "redstone_lamp")
    h.box(9, 6, 3, 9, 19, 3, log("wood_beam")), h.set(9, 20, 3, "wood_fence"), h.set(9, 21, 3, "lightning_rod[facing=up]")
    for y, r in ((18, 3), (15, 2), (12, 1)):
        for a in range(-r, r + 1):
            if a:
                h.set(9 + a, y, 3, "iron_bars")
    for y in (18, 15):
        h.set(9, y, 2, "iron_bars"), h.set(9, y, 4, "iron_bars")
    for i in range(1, 5):                                                     # guy ropes
        h.set(9, 6 + 2 * (4 - i), 3, log("wood_beam"))
    h.box(9, 6, 2, 9, 11, 2, "ladder[facing=south]")
    h.box(8, 11, 1, 10, 11, 2, slab("wood", True)), h.set(9, 11, 2, "ladder[facing=south]"), h.box(8, 12, 1, 10, 12, 1, "wood_fence")
    for y in range(2, 6):
        h.set(12, y, 3, "ladder[facing=east]")
    h.set(12, 1, 3, "ladder[facing=east]")
    # solar panels, batteries by the door, his chair
    h.box(5, 6, 1, 6, 6, 3, "daylight_detector[inverted=false]")
    h.set(7, 1, -1, "waxed_copper_bulb[lit=false]"), h.set(8, 1, -1, "waxed_copper_bulb[lit=false]"), h.set(3, 1, -1, "barrel[facing=up]")


def silver_caravan():
    """Small, round and polished, on its way to somewhere else for eleven years."""
    h = Home(35, 18, 1, 9, 5)
    L, D = 8, 4
    h.box(-1, 1, -1, L + 1, 5, D + 1, "")
    for u in range(L + 1):
        for v in range(D + 1):
            corner = u in (0, L) and v in (0, D)
            if corner:
                continue
            edge = u in (0, L) or v in (0, D)
            h.set(u, 1, v, "smooth_stone" if edge else "spruce_planks")
            if edge:
                h.set(u, 2, v, "iron_block" if v in (0, D) else "light_gray_concrete"), h.set(u, 3, v, "iron_block"), h.set(u, 4, v, "light_gray_concrete")
            else:
                h.set(u, 5, v, slab("smooth_stone"))
                if u in (1, L - 1):
                    h.set(u, 5, v, slab("smooth_stone"))
    for v in (0, D):
        h.set(0, 2, v, "light_gray_concrete"), h.set(L, 2, v, "light_gray_concrete"), h.set(0, 3, v, slab("smooth_stone")), h.set(L, 3, v, slab("smooth_stone"))
        h.box(1, 4, v, L - 1, 4, v, slab("smooth_stone", False)), h.box(2, 4, v, L - 2, 4, v, "light_gray_concrete")
    h.box(3, 1, 0, 3, 1, 0, "black_concrete"), h.set(6, 1, 0, "black_concrete"), h.set(3, 1, D, "black_concrete"), h.set(6, 1, D, "black_concrete")
    for u, v in ((1, 0), (3, 0), (6, 0), (2, D), (3, D), (6, D), (0, 2), (L, 2)):
        h.set(u, 3, v, "light_blue_stained_glass_pane")
    h.door(5)
    h.set(5, 1, -1, slab("wood"))
    h.bed(2, 1, "west", "orange"), h.bed(2, 3, "west", "orange"), h.set(1, 2, 2, "barrel[facing=up]"), h.set(1, 3, 2, candles(2)), h.set(2, 2, 2, "orange_carpet")
    h.set(4, 2, 3, "furnace[facing=south,lit=false]"), h.set(5, 2, 3, "cauldron"), h.set(7, 2, 3, "chiseled_bookshelf[facing=west]"), h.set(7, 2, 2, stairs("wood", "east")), h.loot(7, 1, "books", "west")
    h.box(3, 2, 1, 5, 2, 2, "brown_carpet"), h.set(6, 2, 3, slab("wood", True)), h.set(6, 3, 3, "potted_cactus")
    h.set(9, 1, 2, "polished_basalt[axis=x]"), h.set(10, 1, 2, "stone_brick_wall")                # the tow bar
    # striped awning, with a mat, a folding table and a bird bath
    for u in range(1, 8):
        h.set(u, 4, -1, "orange_wool" if u % 2 else "white_wool")
    for u in (1, 7):
        h.box(u, 1, -1, u, 3, -1, "wood_fence")
    h.set(2, 1, -1, stairs("wood", "west")), h.set(3, 1, -1, slab("wood", True)), h.set(3, 2, -1, "flower_pot")


def fisherman():
    """The boat was always going to be finished next spring."""
    h = Home(42, 36, 2, 13, 6, -0.09)
    h.shell("wood", "wall", 6, (2, 4, 9, 11), back=(2, 3, 8, 9, 10), floor="floor")
    h.box(8, 2, 1, 8, 4, 4, "light_blue_concrete"), h.box(8, 2, 3, 8, 3, 3, "")
    h.box(1, 2, 1, 7, 2, 4, "blue_carpet"), h.kitchen(1, 4, 3)
    h.set(6, 2, 4, "barrel[facing=up]"), h.set(6, 3, 4, "tripwire_hook[facing=south]"), h.set(5, 2, 4, "smoker[facing=south,lit=false]")
    h.set(2, 2, 2, "wood"), h.set(1, 2, 2, stairs("wood", "west")), h.set(3, 2, 2, stairs("wood", "east")), h.set(2, 3, 2, "sea_pickle[pickles=2,waterlogged=false]")
    h.set(7, 2, 1, "glass"), h.set(7, 2, 1, "water_cauldron[level=3]"), h.loot(7, 4, "warehouse", "south")
    h.box(9, 2, 1, 11, 2, 4, "light_gray_carpet"), h.bed(11, 3, "north", "blue"), h.set(10, 2, 4, "barrel[facing=up]"), h.set(10, 3, 4, "brain_coral_fan[waterlogged=false]"), h.set(9, 2, 4, "lectern[facing=south]")
    # a big fish cut out of boards, standing on the roof
    fish = ["..###...", ".#####.#", "#o#####.", ".ooooo.#"]
    for row, line in enumerate(fish):
        for i, c in enumerate(line):
            if c != ".":
                h.set(6 - i, 10 - row, 3, "orange_terracotta" if c == "#" else "black_concrete" if row == 2 else "white_terracotta")
    h.set(1, 6, 3, "wood_fence"), h.set(4, 6, 3, "wood_fence")
    # net, crates and rods on the landing
    h.box(3, 0, -1, 9, 0, -1, "floor"), h.set(8, 1, -1, "barrel[facing=up]"), h.set(9, 1, -1, "barrel[facing=south]"), h.set(9, 2, -1, "barrel[facing=up]"), h.set(3, 1, -1, "composter")


def boat(x, z):
    """Upright on its trailer, bow to the north, a tarpaulin half over it."""
    for b, half in enumerate((0, 1, 1, 1, 1, 1, 1)):
        for a in range(-half, half + 1):
            d.set(x + a, 2, z + b, "wood")
            if abs(a) == half or b == 6:
                d.set(x + a, 3, z + b, "cyan_terracotta" if b else "wood")
    d.box(x, 1, z - 1, x, 1, z + 5, "polished_basalt[axis=z]")
    for a in (-1, 1):
        d.set(x + a, 1, z + 4, "black_concrete")
        d.set(x + a, 2, z + 1, stairs("wood", "east" if a < 0 else "west", True))
    d.set(x, 3, z + 3, slab("wood")), d.set(x, 3, z + 1, "wood_fence"), d.box(x, 4, z + 1, x, 7, z + 1, "wood_fence")
    for a in (-1, 0, 1):
        d.set(x + a, 4, z + 5, "blue_carpet"), d.set(x + a, 4, z + 6, "blue_carpet")
    d.set(x, 3, z + 5, "wood")
    d.box(x + 2, 1, z + 5, x + 2, 1, z + 5, "wood"), d.set(x - 2, 1, z + 6, "crafting_table"), d.set(x - 2, 1, z + 5, "cauldron")


def warden():
    """Rents on Fridays. Behind the counter the keys, in the back room everything anybody ever left with him."""
    h = Home(14, 36, 2, 12, 6, 0.09)
    h.shell("wall", "accent", 3, (1, 5, 9), back=(2, 3, 6, 9))
    h.box(5, 2, 2, 5, 2, 4, "wood"), h.set(5, 3, 2, "bell[attachment=floor,facing=north]"), h.set(5, 3, 3, "flower_pot")
    h.box(7, 2, 1, 7, 4, 4, "white_concrete"), h.box(7, 2, 1, 7, 3, 1, "")
    for v, y in ((2, 3), (4, 3), (3, 4)):
        h.set(6, y, v, "tripwire_hook[facing=west]")
    h.set(6, 2, 4, stairs("wood", "east")), h.box(1, 2, 1, 4, 2, 3, "green_carpet"), h.set(1, 2, 4, stairs("wood", "north")), h.set(2, 2, 4, stairs("wood", "north")), h.set(3, 2, 4, "chiseled_bookshelf[facing=south]")
    h.bed(10, 3, "north", "green"), h.box(8, 2, 2, 9, 2, 3, "green_carpet"), h.set(8, 2, 4, "furnace[facing=south,lit=false]"), h.set(9, 2, 4, "cauldron"), h.loot(10, 1, "office", "west"), h.set(9, 2, 1, None)
    h.set(10, 2, 2, "barrel[facing=up]"), h.set(10, 3, 2, candles(1))
    # a deck with a sunshade towards the drive, and the dog's house
    h.box(-1, 5, 0, -1, 5, 5, slab("roof", True)), h.box(-2, 5, 0, -2, 5, 5, slab("roof", True))
    h.box(-2, 1, 0, -2, 4, 0, "wood_fence"), h.box(-2, 1, 5, -2, 4, 5, "wood_fence"), h.box(-2, 0, 0, -1, 0, 5, "floor")
    h.set(-1, 1, 3, stairs("wood", "east")), h.set(-1, 1, 1, slab("wood", True))
    h.box(9, 1, -2, 10, 1, -2, "wood"), h.box(9, 1, -1, 10, 1, -1, "wood"), h.box(9, 2, -2, 9, 2, -1, stairs("roof", "east")), h.box(10, 2, -2, 10, 2, -1, stairs("roof", "west"))
    h.set(10, 1, -2, "") , h.set(8, 1, -2, "cauldron")


def bus():
    """It came for a weekend. Painted by everyone who ever slept in it, with a garden on its roof."""
    h = Home(8, 33, 3, 10, 5)
    L, D = 9, 4
    h.box(-1, 1, -1, L + 1, 6, D + 1, "")
    paint = ["yellow_terracotta", "orange_terracotta", "magenta_terracotta", "cyan_terracotta", "lime_terracotta"]
    h.box(0, 1, 0, L, 1, D, "wood")
    for u in range(L + 1):
        for v in (0, D):
            h.set(u, 2, v, paint[(u + (v > 0)) // 2 % 5] if u % 4 != 3 else "yellow_terracotta"), h.set(u, 3, v, "glass_pane" if u % 3 else "yellow_terracotta"), h.set(u, 4, v, "yellow_terracotta")
        h.box(u, 5, 0, u, 5, D, "wood")
    for v in range(1, D):
        h.set(0, 2, v, "yellow_terracotta"), h.set(0, 3, v, "glass_pane"), h.set(0, 4, v, "yellow_terracotta")
        h.set(L, 2, v, "yellow_terracotta"), h.set(L, 3, v, "glass"), h.set(L, 4, v, "glass")
    for u in (2, 7):
        for v in (0, D):
            h.set(u, 1, v, "black_concrete")
    h.box(L + 1, 1, 1, L + 1, 2, 3, "yellow_terracotta"), h.set(L + 1, 1, 0, "black_concrete"), h.set(L + 1, 1, D, "black_concrete"), h.set(L + 1, 1, 2, "iron_bars")
    h.set(8, 2, 0, ""), h.set(8, 3, 0, ""), h.set(8, 1, -1, slab("wood"))
    h.set(8, 2, 3, stairs("wood", "west")), h.set(8, 3, 1, None)
    h.box(1, 2, 1, 7, 2, 3, "purple_carpet"), h.bed(2, 1, "west", "magenta"), h.bed(2, 3, "west", "lime"), h.set(1, 2, 2, "jukebox")
    h.set(4, 2, 3, "furnace[facing=south,lit=false]"), h.set(5, 2, 3, "cauldron"), h.set(4, 2, 1, "bookshelf"), h.set(6, 2, 3, "barrel[facing=up]"), h.set(6, 3, 3, "potted_flowering_azalea_bush")
    h.set(3, 4, 2, "purple_wool"), h.set(5, 4, 2, "redstone_lamp"), h.loot(6, 1, "kitchen", "north")
    # the garden on the roof, up a ladder at the back
    for y in range(1, 6):
        h.set(-1, y, 2, "ladder[facing=west]")
    for u in range(1, L + 1):
        for v in (0, D):
            h.set(u, 6, v, "wood_fence")
    h.box(L, 6, 0, L, 6, D, "wood_fence"), h.set(0, 6, 0, "wood_fence"), h.set(0, 6, D, "wood_fence"), h.set(0, 6, 1, "wood_fence"), h.set(0, 6, 3, "wood_fence")
    h.box(5, 6, 1, 8, 6, 1, "composter[level=7]"), h.box(5, 7, 1, 8, 7, 1, "sweet_berry_bush[age=3]"), h.box(7, 6, 3, 8, 6, 3, "composter[level=7]"), h.set(7, 7, 3, "fern"), h.set(8, 7, 3, "sweet_berry_bush[age=1]")
    h.set(2, 6, 3, stairs("wood", "north")), h.set(3, 6, 3, slab("wood", True)), h.set(3, 7, 3, "flower_pot")


def children():
    """Three children in one room. Under the rug there is a hatch, and under the hatch a den."""
    h = Home(7, 21, 3, 11, 6, 0.2)
    h.shell("wall", "wood", 3, (1, 5, 8), back=(2, 5, 9), roof="wood")
    h.box(6, 2, 1, 6, 4, 4, "yellow_concrete"), h.box(6, 2, 2, 6, 3, 2, "")
    h.box(1, 2, 1, 5, 2, 4, "red_carpet"), h.kitchen(1, 4, 3), h.set(4, 2, 4, "crafting_table")
    h.set(5, 2, 4, "black_concrete"), h.set(5, 3, 4, "lightning_rod[facing=up]")
    h.set(1, 2, 2, "red_wool"), h.set(1, 2, 1, "red_wool")
    h.box(7, 2, 1, 9, 2, 4, "light_blue_carpet"), h.bed(7, 3, "north", "red"), h.bed(9, 3, "north", "yellow")
    h.set(9, 2, 1, "slime_block"), h.set(9, 2, 2, "lime_shulker_box[facing=up]"), h.set(7, 2, 1, "chiseled_bookshelf[facing=north]")
    # the den
    h.box(7, -2, 2, 9, 0, 4, "air"), h.box(7, -3, 2, 9, -3, 4, "coarse_dirt")
    h.box(8, -2, 4, 8, 1, 4, "ladder[facing=south]"), h.set(8, 2, 4, "light_blue_carpet")
    h.set(8, 1, 4, "ladder[facing=south]"), h.set(8, 2, 4, trap("wood", "south"))
    h.set(7, -2, 3, "red_carpet"), h.set(8, -2, 3, "white_carpet"), h.loot(9, 2, "treasure", "west", y=-2), h.set(7, -2, 4, "carved_pumpkin[facing=south]"), h.set(9, -2, 4, "barrel[facing=up]"), h.set(9, -1, 4, candles(3, "yellow"))
    # paddling pool, ball, swing under an awning
    h.box(5, 4, -1, 9, 4, -1, slab("wood")), h.box(5, 4, -2, 9, 4, -2, slab("wood")), h.box(5, 1, -2, 5, 3, -2, "wood_fence"), h.box(9, 1, -2, 9, 3, -2, "wood_fence")
    h.set(7, 1, -1, "water_cauldron[level=1]"), h.set(6, 1, -1, "red_concrete"), h.set(1, 1, -1, "yellow_wool")


for draw in (flower_lady, burnt, radio_amateur, silver_caravan, fisherman, warden, bus, children):
    draw()
boat(38, 28)

# ---------------------------------------------------------------- the wash house: showers, toilets, two machines

X1, Z1, X2, Z2 = 14, 14, 21, 20
d.clear(X1 - 1, 1, Z1 - 1, X2 + 1, 6, Z2 + 1)
d.box(X1, 0, Z1, X2, 0, Z2, lambda x, y, z: "white_concrete" if (x + z) % 2 else "light_blue_terracotta")
d.walls(X1, 1, Z1, X2, 4, Z2, "wall"), d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
top = d.gable_roof(X1 - 1, Z1 - 1, X2 + 1, Z2 + 1, 4, ridge="x")
d.walls(X1, 4, Z1, X2, 4, Z2, "wood")
d.box(X1 + 1, 4, Z1 + 1, X2 - 1, 4, Z2 - 1, None)
d.clear(17, 1, Z2, 18, 2, Z2), d.box(15, 3, Z2, 15, 3, Z2, "glass_pane"), d.box(20, 3, Z2, 20, 3, Z2, "glass_pane")
d.box(16, 0, Z2 + 1, 19, 0, Z2 + 1, "cobbles")
for x in (15, 17, 19):
    d.set(x, 3, Z1, "glass_pane")
for x in (16, 18):
    d.box(x, 1, 15, x, 2, 16, "white_concrete")
d.set(15, 1, 15, stairs("smooth_quartz", "north")), d.set(17, 1, 15, slab("smooth_quartz")), d.set(19, 1, 15, slab("smooth_quartz")), d.set(17, 3, 15, "tripwire_hook[facing=south]"), d.set(19, 3, 15, "tripwire_hook[facing=south]")
d.set(15, 1, 18, "cauldron"), d.set(15, 1, 19, "water_cauldron[level=1]"), d.set(15, 2, 18, None), d.set(X1, 3, 18, "light_blue_stained_glass"), d.set(X1, 3, 17, "light_blue_stained_glass")
d.set(20, 1, 18, "blast_furnace[facing=west,lit=false]"), d.set(20, 1, 19, "blast_furnace[facing=west,lit=false]"), d.set(20, 2, 19, "white_wool"), d.set(20, 1, 17, "barrel[facing=up]")
# rain tank on legs behind it
d.cylinder(23.5, 1, 15.5, 1.0, 4, "wood_fence"), d.cylinder(23.5, 5, 15.5, 1.6, 7, log("wood_beam")), d.cylinder(23.5, 8, 15.5, 1.6, 8, slab("roof"))
d.set(22, 5, 16, "iron_bars")

# ---------------------------------------------------------------- the green: washing, fire, a tree with a swing

d.clear(13, 1, 22, 30, 4, 30)
for z, wash in ((24, ["white", None, "white", "light_blue", None, "red"]), (27, [None, "yellow", "green", None, "white", "pink"])):
    for x in (13, 20):
        d.box(x, 1, z, x, 3, z, "wood_fence")
    d.box(14, 3, z, 19, 3, z, "iron_chain[axis=x]")
    for i, colour in enumerate(wash):
        if colour:
            d.set(14 + i, 2, z, f"{colour}_wool")
d.set(16, 1, 25, "composter"), d.set(17, 1, 26, "white_carpet")

FX, FZ = 26, 24
d.cylinder(FX, 0, FZ, 3.3, 0, "coarse_dirt"), d.cylinder(FX, 0, FZ, 1.5, 0, "gravel")
for a in (-1, 0, 1):
    for b in (-1, 0, 1):
        if a or b:
            d.set(FX + a, 1, FZ + b, "cobbles_slab" + "[type=bottom]")
d.set(FX, 1, FZ, "campfire[lit=false]")
d.set(FX, 1, FZ - 3, "magenta_wool"), d.set(FX, 2, FZ - 3, "pink_carpet")            # the lady's hassock
d.set(FX + 2, 1, FZ - 3, "polished_blackstone_stairs[facing=north,half=bottom]")          # the only thing saved from the fire
d.set(FX + 3, 1, FZ - 1, "quartz_stairs[facing=east,half=bottom]")                        # from the caravan
d.set(FX + 3, 1, FZ + 1, "barrel[facing=up]")                                             # the fisherman
d.set(FX + 1, 1, FZ + 3, "crimson_stairs[facing=south,half=bottom]")                       # the bus
d.set(FX - 1, 1, FZ + 3, stairs("wood", "south"))                                          # the warden
d.set(FX - 3, 1, FZ + 1, slab("wood")), d.set(FX - 3, 1, FZ, slab("wood"))                    # the children, on a plank
d.set(FX - 2, 1, FZ - 2, stairs("wood", "west", True))                                     # the radio man left in a hurry
d.set(FX + 2, 1, FZ + 2, "note_block"), d.set(FX - 3, 1, FZ + 2, "wood_log[axis=y]"), d.set(FX - 3, 2, FZ + 2, "brewing_stand")
d.loot(FX + 4, 1, FZ + 2, "kitchen", "west")

d.tree(28, 1, 17, 7, 2.8)
d.box(28, 6, 18, 28, 6, 19, log("wood_log", "z")), d.box(28, 3, 19, 28, 5, 19, "iron_chain[axis=y]"), d.set(28, 2, 19, "black_wool")
for a in range(3):                                                       # trampoline
    for b in range(3):
        d.set(23 + a, 1, 28 + b, "black_wool" if a == b == 1 else "blue_wool")

# ---------------------------------------------------------------- packed and never driven away: a pickup with a loaded trailer

def pickup(x, z):
    """Heading east, five long."""
    for a in range(5):
        for b in range(3):
            d.set(x + a, 1, z + b, "black_concrete" if a in (1, 3) and b != 1 else "red_concrete" if a >= 2 or b != 1 else slab("smooth_stone"))
    for b in range(3):
        for a in (2, 3):
            d.set(x + a, 2, z + b, "gray_stained_glass"), d.set(x + a, 3, z + b, "red_carpet")


d.clear(9, 1, 30, 20, 4, 33)
pickup(15, 31)
d.set(14, 1, 32, "polished_basalt[axis=x]")
d.box(11, 1, 31, 13, 1, 33, "wood"), d.set(12, 1, 31, "black_concrete"), d.set(12, 1, 33, "black_concrete")
d.set(11, 2, 31, "white_wool"), d.set(11, 3, 31, "white_wool"), d.set(11, 2, 32, "bookshelf"), d.set(12, 2, 32, stairs("wood", "west")), d.set(13, 2, 31, "barrel[facing=up]"), d.loot(13, 2, 32, "home", "north"), d.set(12, 2, 33, "decorated_pot[facing=south]"), d.set(11, 2, 33, "red_carpet")

# ---------------------------------------------------------------- the way in: the bird, the letter boxes, the board

d.clear(19, 1, 34, 30, 12, 43)
BX, BZ = 28, 42                                                         # the bird, seen from its side, looking at the drive
BIRD = ["..####.....", ".##o##.....", "kk..##.....", "k...##.....", "...##......", "..##...##..", "..########.", "..#########", "...######..", "....#.#....", "....#.##...", "....###....", "....#......", "....#......"]
for row, line in enumerate(BIRD):
    for i, c in enumerate(line):
        block = {"#": "pink_concrete", "o": "black_concrete", "k": "black_terracotta"}.get(c)
        if not block:
            continue
        y = len(BIRD) + 1 - row
        x = 23 + i + 1
        if row >= 9:
            block = "pink_terracotta"
        d.set(x, y, 41, block)
        if row in (6, 7, 8) and 4 <= i <= 8:                               # the body is thick, with wings
            d.set(x, y, 40, "pink_wool"), d.set(x, y, 42, "pink_wool")
d.box(27, 1, 40, 29, 1, 42, "foundation")
d.box(28, 1, 41, 28, 1, 41, "foundation")
for x in (18, 19):
    d.set(x, 0, 42, "gravel")
d.box(15, 1, 42, 15, 1, 42, "wood_fence"), d.box(18, 1, 42, 18, 1, 42, "wood_fence")
MAIL = ["pink", "black", "cyan", "light_gray", "blue", "green", "yellow", "red"]
for i, colour in enumerate(MAIL):                                         # eight letter boxes, one bursting
    d.set(15 + i % 4, 2 + i // 4, 42, "barrel[facing=south]"), d.set(15 + i % 4, 2 + i // 4, 43, button("south", "wood" if i != 1 else "polished_blackstone"))
for i, colour in enumerate(MAIL[4:]):
    d.set(15 + i, 4, 42, f"{colour}_carpet")
d.set(16, 1, 42, "white_carpet"), d.set(17, 1, 43, "white_carpet")
d.box(16, 1, 42, 17, 1, 42, "white_carpet")
for x, z in ((30, 42), (31, 43), (33, 42), (36, 43), (40, 43), (2, 43), (6, 43), (10, 43), (0, 30), (0, 14), (43, 33), (1, 9), (17, 9), (18, 2), (33, 1)):
    d.set(x, 0, z, "grass"), d.set(x, 1, z, LEAVES if (x + z) % 2 else "bush")

# Gas bottles, bins and a heap of tyres where people put such things
for x, z in ((34, 12), (17, 7), (9, 12)):
    d.set(x, 1, z, "white_concrete"), d.set(x, 2, z, button("south").replace("face=wall", "face=floor"))
d.box(31, 1, 34, 32, 1, 34, "green_concrete"), d.set(31, 2, 34, slab("smooth_stone")), d.set(32, 2, 34, slab("smooth_stone"))
d.box(33, 1, 7, 33, 2, 7, "black_wool"), d.set(33, 1, 8, "black_wool")

d.save()
