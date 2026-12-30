"""An L-shaped motel of two storeys round its car park, with an A-frame reception and a tall sign by the road.

North wing: four rooms on each floor. West wing: two on each floor. In the corner between them the ice and vending
machines and the laundry, and upstairs the suite of the one who stayed. The keys missing from the rack behind the
counter belong to the rooms that are taken. Rooms are drawn by `Room`, which looks at each as if its door faced south.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, turned, mirrored

d = Design("motel", "Motel", world="town", entrance=23)
S = d.size
UP = 5           # floor of the upper storey
ROOF = 10
rnd = d.random


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def button(facing, kind="stone"):
    return f"{kind}_button[face=wall,facing={facing}]"


def candles(n, colour="white"):
    return f"{colour}_candle[candles={n},lit=false]"


# ---------------------------------------------------------------- the ground

def earth(x, y, z):
    return "gravel" if rnd.random() < 0.12 else "coarse_dirt" if rnd.random() < 0.08 else "grass"


d.box(0, 0, 0, S - 1, 0, S - 1, earth)
d.box(15, 0, 14, 31, 0, 41, "road")                      # the lot
d.box(19, 0, 42, 28, 0, S - 1, "road")                   # the drive
for z in range(42, S, 2):
    d.set(23, 0, z, "yellow_terracotta")
for x in (15, 19, 23, 27, 31):                           # bays in front of the north wing
    d.box(x, 0, 15, x, 0, 20, "white_concrete")
d.box(11, 0, 11, 40, 0, 13, "paving")                    # walkways
d.box(11, 0, 11, 13, 0, 24, "paving")
d.box(14, 0, 14, 14, 0, 29, "paving")
d.box(0, 0, 23, 10, 0, 24, "gravel")
d.box(4, 0, 42, 10, 0, S - 1, "paving")                   # up to the reception
d.box(11, 0, 42, 18, 0, 43, "paving")
for x, z in ((20, 24), (21, 25), (26, 30), (27, 30), (24, 37), (17, 27)):   # oil and patches
    d.set(x, 0, z, "gray_concrete")

# ---------------------------------------------------------------- the two wings

# Storeys: rooms are lined with plaster, their ceilings are white
d.box(1, 0, 1, 10, 0, 22, "floor")
d.box(11, 0, 1, 39, 0, 10, "floor")
d.box(11, 0, 1, 14, 0, 10, "paving")
for y1, y2 in ((1, 4), (6, 9)):
    d.walls(1, y1, 1, 10, y2, 22, "wall")
    d.walls(15, y1, 1, 39, y2, 10, "wall")
    d.box(1, y1, 10, 10, y2, 10, "wall")
    d.box(2, y1, 16, 9, y2, 16, "calcite")
    for x in (21, 27, 33):
        d.box(x, y1, 2, x, y2, 9, "calcite")
d.walls(1, 1, 1, 10, 1, 22, "foundation")
d.walls(15, 1, 1, 39, 1, 10, "foundation")
d.box(1, UP, 1, 39, UP, 10, "calcite")
d.box(1, UP, 1, 10, UP, 22, "calcite")
d.walls(1, UP, 1, 10, UP, 22, "accent")
d.walls(15, UP, 1, 39, UP, 10, "accent")
d.box(11, UP, 1, 14, UP, 10, "wood")
d.box(11, UP, 11, 40, UP, 13, "wood")                      # upper walkway
d.box(11, UP, 11, 13, UP, 22, "wood")
d.box(11, UP, 13, 40, UP, 13, "accent")
d.box(13, UP, 13, 13, UP, 22, "accent")
d.box(11, UP, 22, 13, UP, 22, "accent")

# Roof: a thin flat sheet that reaches out over the walkway, its edge drawn in slabs
d.box(1, ROOF, 1, 39, ROOF, 13, "flat_roof")
d.box(1, ROOF, 1, 13, ROOF, 22, "flat_roof")
for x in range(0, 42):
    d.set(x, ROOF, 0, slab("roof", True))
    if x >= 14:
        d.set(x, ROOF, 14, slab("roof", True))
for z in range(0, 24):
    d.set(0, ROOF, z, slab("roof", True))
    if z >= 15:
        d.set(14, ROOF, z, slab("roof", True))
    if z < 15:
        d.set(40, ROOF, z, "flat_roof" if 0 < z < 14 else slab("roof", True))
        d.set(41, ROOF, z, slab("roof", True))
for x in range(0, 15):
    d.set(x, ROOF, 23, slab("roof", True))

# Posts and railing. Panels in the colours of the sign take turns with the balusters
PANELS = ["orange_terracotta", "yellow_terracotta", "cyan_terracotta"]


def post(x, z):
    d.box(x, 1, z, x, ROOF - 1, z, log("wood_beam"))
    d.set(x, 1, z, "foundation")


railing = [(x, 13) for x in range(14, 41)] + [(13, z) for z in range(14, 23)] + [(12, 22), (11, 22), (40, 11)]
for i, (x, z) in enumerate(railing):
    d.set(x, UP + 1, z, "wood_fence")
for i, x in enumerate(range(17, 39, 6)):
    d.box(x, UP + 1, 13, x + 1, UP + 1, 13, PANELS[i % 3])
for i, z in enumerate((15, 20)):
    d.box(13, UP + 1, z, 13, UP + 1, z + 1, PANELS[(i + 1) % 3])
for x in (15, 21, 27, 33, 40):
    post(x, 13)
for z in (13, 18, 22):
    post(13, z)
d.clear(40, UP + 1, 12, 40, UP + 1, 12)


# ---------------------------------------------------------------- a room

class Room:
    """Local places: u runs 0 to 4 along the front, v from 0 at the window to 7 at the back wall, y 1 is the carpet.
    v = -1 is the front wall, -2 the walkway. Blocks are named as if the door faced south, with east where u grows."""

    def __init__(self, wing, n, upper, flip=False):
        self.wing, self.n, self.flip, self.base = wing, n, flip, UP if upper else 0

    def set(self, u, y, v, block):
        if block is None:
            return
        if self.flip:
            u = 4 - u
        if self.flip and block != "air":
            block = mirrored(block, "x")
        x, z = (16 + 6 * self.n + u, 9 - v) if self.wing == "north" else (9 - v, 21 - 6 * self.n - u)
        if block == "air":
            d.blocks.pop((x, y + self.base, z), None)
        else:
            d.set(x, y + self.base, z, turned(block, 3) if self.wing == "west" else block)

    def box(self, u1, y1, v1, u2, y2, v2, block):
        for u in range(u1, u2 + 1):
            for y in range(y1, y2 + 1):
                for v in range(v1, v2 + 1):
                    self.set(u, y, v, block(u, y, v) if callable(block) else block)

    def door(self, u, y, v, facing="north", open=False, kind="wood"):
        for up, half in ((0, "lower"), (1, "upper")):
            self.set(u, y + up, v, f"{kind}_door[facing={facing},half={half},hinge=left,open={str(open).lower()}]")

    def bed(self, u, v, facing, colour):
        du, dv = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}[facing]
        self.set(u, 1, v, f"{colour}_bed[facing={facing},part=foot]")
        self.set(u + du, 1, v + dv, f"{colour}_bed[facing={facing},part=head]")

    def loot(self, u, v, table, facing="south", y=1):
        self.set(u, y, v, f"loot:{table}[facing={facing}]")

    def shell(self, carpet, paint, tiles="light_gray_concrete", open=False, lamp=True):
        """Front with door, window and cooler; a bathroom at the back."""
        self.door(0, 1, -1, open=open)
        self.set(0, 3, -1, "accent")
        self.box(2, 2, -1, 4, 3, -1, "glass_pane")
        self.set(3, 1, -2, trap("iron", "south", open=True))        # the cooler under the window
        self.set(1, 3, -2, button("south"))      # where the number hung
        self.box(0, 1, 0, 4, 1, 4, f"{carpet}_carpet")
        self.box(0, 1, 5, 4, 4, 5, paint)
        self.box(1, 1, 5, 1, 2, 5, "air")
        self.box(0, 0, 5, 4, 0, 7, tiles)
        self.box(3, 3, 8, 3, 3, 8, "glass_pane")
        self.set(0, 1, 7, "cauldron")                                  # basin and mirror
        self.set(0, 2, 7, "light_blue_stained_glass_pane")
        self.set(2, 1, 7, stairs("smooth_quartz", "north"))              # toilet
        self.set(4, 1, 7, slab("smooth_quartz")), self.set(4, 1, 6, slab("smooth_quartz"))    # shower
        self.box(3, 1, 7, 3, 2, 7, "white_stained_glass_pane")
        self.set(4, 3, 7, "tripwire_hook[facing=south]")
        if lamp:
            self.set(2, 4, 2, "redstone_lamp")

    def twin(self, colour, head="wood"):
        """The usual double bed, its head against the side wall."""
        self.bed(3, 2, "east", colour), self.bed(3, 3, "east", colour)
        self.set(4, 1, 1, "barrel[facing=up]"), self.set(4, 1, 4, "barrel[facing=up]")
        self.set(4, 2, 1, candles(1)), self.set(4, 2, 4, "potted_dead_bush")

    def dresser(self, tv=True):
        self.set(0, 1, 2, slab("wood", True)), self.set(0, 1, 3, "chiseled_bookshelf[facing=east]")
        if tv:
            self.set(0, 2, 3, "black_concrete"), self.set(0, 3, 3, "lightning_rod[facing=up]")


def salesman(r):
    """He sold tiles. Every pattern he carried is on show, and his cases stand ready by the door."""
    r.shell("gray", "white_concrete")
    r.twin("light_gray")
    tiles = ["orange", "cyan", "yellow", "white", "blue", "magenta", "lime", "red", "light_blue", "purple"]
    for i, colour in enumerate(tiles):
        r.set((2, 3, 4, 2, 3, 4)[i] if i < 6 else 0, (2 if i < 3 else 3) if i < 6 else 1 + (i - 6) // 2, 5 if i < 6 else 2 + i % 2,
              f"{colour}_glazed_terracotta[facing={'south' if i % 2 else 'west'}]")
    r.loot(0, 4, "warehouse", "east")
    r.set(1, 1, 0, "barrel[facing=up]"), r.set(1, 2, 0, "magenta_glazed_terracotta[facing=north]")


def honeymoon(r):
    r.shell("pink", "pink_terracotta", "pink_concrete")
    r.twin("red")
    r.set(4, 2, 1, candles(4, "red")), r.set(4, 2, 4, candles(4, "red"))
    r.set(0, 1, 2, "barrel[facing=up]"), r.set(0, 2, 2, "cake[bites=2]")
    r.set(0, 1, 3, "barrel[facing=up]"), r.set(0, 2, 3, "potted_red_tulip")
    for u, v in ((1, 1), (1, 3), (2, 2), (2, 4), (1, 4), (2, 0)):
        r.set(u, 1, v, "pink_petals[facing=north,flower_amount=3]")
    r.set(4, 3, 2, "red_wool"), r.set(4, 3, 3, "red_wool"), r.set(4, 4, 2, "pink_wool"), r.set(4, 4, 3, "pink_wool")
    r.box(4, 1, 6, 4, 1, 7, "water_cauldron[level=3]")                  # a tub for two


def band(r):
    """The band that never got to its next show: drums, organ, amplifiers, everybody on the floor."""
    r.shell("purple", "black_terracotta")
    r.set(2, 1, 3, "note_block"), r.set(2, 1, 4, "barrel[facing=up]"), r.set(4, 1, 3, "barrel[facing=up]")
    r.set(2, 2, 4, "white_carpet"), r.set(4, 2, 3, "white_carpet"), r.set(3, 1, 4, stairs("wood", "north"))
    r.set(4, 1, 4, "note_block"), r.set(4, 2, 4, "note_block")
    r.set(0, 1, 4, "jukebox"), r.set(0, 2, 4, "note_block")
    r.set(3, 2, 3, "light_weighted_pressure_plate"), r.set(3, 1, 3, "wood_fence")      # the cymbal
    r.bed(3, 1, "east", "black"), r.bed(3, 0, "east", "purple")
    r.set(0, 1, 2, "brewing_stand")
    r.loot(4, 2, "tools", "west")


def spotless(r):
    """Nobody ever checked in. Its key hangs on the rack."""
    r.shell("light_blue", "white_concrete", "white_concrete")
    r.twin("white")
    r.dresser()
    r.set(4, 2, 4, "potted_oxeye_daisy")
    r.set(1, 2, 4, None)


def greenhouse(r):
    """Someone here could not throw away a cutting. The shower is a bog."""
    r.shell("lime", "green_terracotta", "moss_block")
    r.bed(4, 2, "north", "green")
    r.set(4, 1, 7, "mud"), r.set(4, 1, 6, "mud"), r.set(4, 2, 7, "sugar_cane"), r.set(4, 3, 7, "sugar_cane"), r.set(4, 2, 6, "blue_orchid")
    pots = ["fern", "red_tulip", "cactus", "allium", "bamboo", "azalea_bush", "cornflower", "lily_of_the_valley", "oak_sapling"]
    for i, (u, v) in enumerate(((2, 0), (3, 0), (4, 0), (0, 2), (0, 3), (0, 4), (4, 4))):
        r.set(u, 1, v, "composter[level=7]" if i % 3 == 1 else "barrel[facing=up]")
        r.set(u, 2, v, f"potted_{pots[i]}")
    r.box(3, 3, 5, 4, 3, 5, "chiseled_bookshelf[facing=south]")
    r.set(3, 4, 4, "hanging_roots"), r.set(1, 4, 0, "spore_blossom")


def family(r):
    """Two children, a rainy week, and a fort of blankets with treasure in it."""
    r.shell("yellow", "light_blue_terracotta")
    r.bed(4, 3, "north", "blue"), r.bed(3, 3, "north", "blue")
    for i, (u, v) in enumerate((u, v) for v in range(3) for u in (2, 3, 4)):      # blankets over a frame of boards
        r.set(u, 3, v, slab("wood")), r.set(u, 4, v, ("orange", "white", "red")[i % 3 if i != 4 else 1] + "_carpet")
    r.set(2, 1, 0, "orange_wool"), r.set(2, 2, 0, "wood_fence"), r.box(2, 1, 2, 2, 2, 2, "white_wool"), r.box(4, 1, 2, 4, 2, 2, "orange_wool"), r.box(3, 1, 2, 3, 2, 2, "red_wool")
    r.box(3, 1, 0, 4, 1, 1, "red_carpet"), r.set(3, 1, 0, "white_carpet")
    r.loot(4, 0, "treasure", "west")
    r.set(0, 1, 2, "barrel[facing=up]"), r.set(0, 2, 2, "turtle_egg[eggs=3]")
    r.set(0, 1, 4, "red_shulker_box[facing=up]"), r.set(0, 2, 4, candles(1, "yellow"))


def cards(r):
    """A card game that ended in the middle of a hand. Behind the wardrobe there is a way through."""
    r.shell("red", "brown_terracotta")
    r.set(2, 1, 2, "wood"), r.set(2, 2, 2, "green_carpet"), r.set(3, 1, 2, "wood"), r.set(3, 2, 2, "green_carpet")
    r.set(1, 1, 2, stairs("wood", "west")), r.set(4, 1, 2, stairs("wood", "east"))
    r.set(3, 1, 3, stairs("wood", "north")), r.set(2, 1, 1, stairs("wood", "east", True))     # one chair fell over
    r.set(0, 1, 2, "brewing_stand"), r.set(0, 1, 3, "barrel[facing=east]"), r.set(0, 2, 3, "gold_block")
    r.set(4, 1, 4, "red_shulker_box[facing=up]")


def barricade(r):
    """Whoever was in here pushed everything against the door, and left through the wall."""
    r.shell("brown", "gray_terracotta")
    r.set(0, 1, 0, "bookshelf"), r.set(0, 2, 0, "barrel[facing=south]"), r.set(1, 1, 0, "barrel[facing=up]"), r.set(0, 1, 1, stairs("wood", "south"))
    r.box(2, 2, 0, 4, 3, 0, lambda u, y, v: trap("wood", "north", open=True))
    r.box(2, 1, 0, 4, 1, 0, "bookshelf")
    r.bed(4, 3, "north", "gray")
    r.set(3, 1, 4, "campfire[lit=false]"), r.set(4, 1, 1, "crafting_table")
    r.loot(4, 2, "armory", "west")


def decorators(r):
    """Being done up: half the wall is a new colour, the bed is under a sheet."""
    r.shell("white", "white_concrete", lamp=False)
    r.box(0, 1, 0, 4, 1, 4, "air")
    r.box(3, 1, 5, 4, 4, 5, "lime_terracotta"), r.box(2, 1, 5, 2, 2, 5, "lime_terracotta")
    r.box(3, 1, 3, 4, 1, 4, "white_wool")
    r.box(2, 1, 4, 2, 3, 4, "scaffolding[bottom=false,distance=0]")
    r.set(0, 1, 4, "cauldron"), r.set(0, 1, 3, "lime_concrete"), r.set(0, 2, 3, "white_concrete")
    r.set(1, 1, 2, "white_carpet"), r.set(2, 1, 1, "white_carpet"), r.set(3, 1, 2, "lime_carpet")
    r.set(4, 1, 0, "crafting_table"), r.set(4, 2, 0, "flower_pot")
    r.loot(0, 2, "tools", "east")


def clinic(r):
    """A nurse took in people here when the hospital was full."""
    r.shell("green", "white_concrete", "white_concrete")
    r.bed(0, 3, "north", "white"), r.bed(4, 3, "north", "white"), r.bed(4, 0, "north", "white")
    r.set(3, 2, 5, "green_concrete"), r.set(2, 3, 5, "green_concrete"), r.set(4, 3, 5, "green_concrete"), r.set(3, 4, 5, "green_concrete"), r.set(3, 3, 5, "white_concrete")
    r.box(3, 1, 4, 3, 2, 4, "light_blue_stained_glass_pane"), r.set(4, 1, 2, "white_wool"), r.set(4, 2, 2, "brewing_stand")
    r.set(2, 1, 4, "cauldron")
    r.loot(0, 2, "medical", "east")


def painter(r):
    """Mountains, painted straight on the wall over the bed."""
    r.shell("light_gray", "light_blue_concrete")
    peak = {0: 1, 2: 2, 3: 3, 4: 2}
    for u in (0, 2, 3, 4):
        for y in range(1, 5):
            r.set(u, y, 5, "white_concrete" if y == peak[u] and u != 0 else "blue_terracotta" if y < peak[u] else "light_blue_concrete" if y < 4 else "orange_terracotta")
    r.set(1, 3, 5, "yellow_concrete")
    r.bed(3, 4, "east", "cyan")
    r.set(3, 1, 1, "wood_fence"), r.set(3, 2, 1, "white_wool"), r.set(2, 1, 1, "barrel[facing=up]"), r.set(2, 2, 1, "flower_pot")
    for u, v, c in ((1, 1, "orange"), (2, 2, "blue"), (1, 3, "yellow"), (3, 3, "red")):
        r.set(u, 1, v, f"{c}_carpet")
    r.set(0, 1, 3, "white_wool"), r.set(0, 1, 4, "orange_wool"), r.set(0, 2, 4, "magenta_wool")
    r.set(4, 1, 0, "wood"), r.set(4, 2, 0, candles(3, "yellow"))


def writer(r):
    """The novel grew until it reached the window."""
    r.shell("brown", "spruce_planks")
    r.bed(4, 3, "north", "brown")
    r.box(2, 1, 0, 3, 1, 0, slab("wood", True)), r.set(3, 2, 0, candles(3)), r.set(3, 1, 1, stairs("wood", "north"))
    r.set(4, 1, 0, "bookshelf"), r.set(4, 2, 0, "bookshelf")
    r.box(0, 1, 2, 0, 3, 4, lambda u, y, v: "bookshelf" if y + v < 6 else None)
    r.set(3, 1, 4, "bookshelf"), r.set(2, 1, 4, "bookshelf"), r.set(2, 2, 4, "bookshelf")
    r.set(4, 1, 2, "crafting_table"), r.set(4, 2, 2, "flower_pot")
    r.loot(0, 1, "books", "east")


ROOMS = [("north", 0, False, salesman), ("north", 1, False, honeymoon), ("north", 2, False, band), ("north", 3, False, spotless),
         ("west", 1, False, decorators), ("west", 0, False, clinic),
         ("north", 0, True, greenhouse), ("north", 1, True, family), ("north", 2, True, cards), ("north", 3, True, barricade),
         ("west", 1, True, painter), ("west", 0, True, writer)]
for wing, n, upper, draw in ROOMS:
    draw(Room(wing, n, upper, flip=n % 2 == 1))
# The hole between the last two rooms upstairs
d.clear(33, UP + 1, 6, 33, UP + 2, 6)
d.clear(32, UP + 1, 6, 32, UP + 2, 6), d.clear(34, UP + 1, 6, 34, UP + 2, 6)
d.set(32, UP + 1, 6, trap("wood", "east", open=True))

# ---------------------------------------------------------------- the corner: machines and laundry below, a suite above

d.box(2, 0, 2, 9, 0, 9, "light_gray_concrete")
for x in range(2, 10):
    for z in range(2, 10):
        if (x + z) % 2:
            d.set(x, 0, z, "white_concrete")
d.clear(10, 1, 6, 10, 3, 8)                                # open to the breezeway
d.box(2, 1, 5, 9, 4, 5, "cyan_terracotta")
d.clear(7, 1, 5, 7, 2, 5)
for x, colour in ((3, "red"), (4, "yellow"), (5, "blue")):    # drinks, sweets, more drinks
    d.set(x, 1, 9, f"{colour}_concrete"), d.set(x, 2, 9, f"{colour}_stained_glass"), d.set(x, 3, 9, f"{colour}_concrete")
    d.set(x, 1, 8, button("north"))
d.box(8, 1, 9, 9, 1, 9, "iron_block"), d.box(8, 2, 9, 9, 2, 9, "packed_ice")          # the ice machine
d.set(8, 3, 9, slab("smooth_stone")), d.set(9, 3, 9, slab("smooth_stone")), d.set(8, 1, 8, trap("iron", "north", open=True))
d.set(2, 1, 6, stairs("wood", "west")), d.set(2, 1, 7, stairs("wood", "west"))
d.set(5, 4, 7, "redstone_lamp"), d.set(5, 4, 3, "redstone_lamp")
for x in (2, 3, 4):                                            # washers, and a dryer still full
    d.set(x, 1, 2, "smoker[facing=south,lit=false]" )
    d.set(x, 2, 2, "smoker[facing=south,lit=false]")
d.set(4, 1, 2, "blast_furnace[facing=south,lit=false]"), d.set(4, 2, 2, "blast_furnace[facing=south,lit=false]")
d.set(6, 1, 2, "white_wool"), d.set(6, 2, 2, "light_blue_wool"), d.set(7, 1, 2, "white_wool"), d.set(8, 1, 2, "cauldron")
d.box(2, 1, 4, 4, 1, 4, slab("wood", True)), d.set(2, 2, 4, "white_carpet"), d.set(3, 2, 4, "pink_carpet")
d.box(9, 1, 2, 9, 4, 3, lambda x, y, z: "chiseled_bookshelf[facing=west]" if y in (1, 3) else "white_wool")
d.loot(9, 1, 4, "home", "west")
d.box(1, 3, 3, 1, 3, 3, "glass_pane"), d.box(1, 2, 7, 1, 3, 8, "glass_pane"), d.box(4, 3, 1, 6, 3, 1, "glass_pane")

# Breezeway with the stairs, open at both ends
for y1 in (1, UP + 1):
    d.clear(11, y1, 1, 14, y1 + 3, 10)
d.flight(13, 1, 8, "north", 5, width=2)
for z in range(4, 9):
    d.set(12, UP + 1, z, "wood_fence")
d.box(13, UP + 1, 9, 14, UP + 1, 9, "wood_fence"), d.set(12, UP + 1, 9, "wood_fence")
d.box(11, UP + 1, 1, 14, UP + 1, 1, "wood_fence")
d.box(11, UP, 1, 14, UP, 1, "accent")
d.set(14, 1, 3, "barrel[facing=up]"), d.set(14, 1, 2, "composter")

# The suite. One person, a long time: tally on the wall, a map in wool, a rifle rack, tomatoes, a radio
y = UP + 1
d.box(2, UP, 2, 9, UP, 9, "floor")
d.door(10, y, 3, "west")
d.box(1, y + 1, 4, 1, y + 2, 7, "glass_pane"), d.box(4, y + 1, 1, 7, y + 2, 1, "glass_pane")
d.box(2, y, 9, 9, y + 3, 9, "wood")
MAP = ["gggybbbb", "ggyyybbb", "gowwywbb", "gggwwyyb"]
for row, line in enumerate(MAP):
    for i, c in enumerate(line):
        d.set(2 + i, y + 3 - row, 9, {"g": "green_terracotta", "y": "yellow_terracotta", "b": "blue_terracotta", "w": "white_terracotta", "o": "red_concrete"}[c])
for i, x in enumerate((3, 5, 6)):                                  # pins
    d.set(x, y + 1 + i % 2, 8, button("north", "polished_blackstone"))
d.box(3, y, 4, 6, y, 6, "orange_carpet")
d.bed(2, y, 7, "north", "orange"), d.set(2, y, 8, "barrel[facing=up]"), d.set(2, y + 1, 8, "candle[candles=2,lit=false]")
d.set(7, y, 7, "wood"), d.set(8, y, 7, "wood"), d.set(7, y + 1, 7, "lodestone"), d.set(8, y + 1, 7, "lightning_rod[facing=up]"), d.set(7, y, 6, stairs("wood", "north"))
d.set(2, y, 2, "furnace[facing=south,lit=false]"), d.set(3, y, 2, "cauldron"), d.set(2, y + 1, 2, "iron_chain[axis=y]"), d.set(2, y + 2, 2, "iron_chain[axis=y]"), d.set(2, y + 3, 2, "iron_chain[axis=y]")
for x in (4, 5, 6):                                                  # tomatoes on the sill
    d.set(x, y, 2, "composter[level=7]"), d.set(x, y + 1, 2, "sweet_berry_bush[age=3]")
d.loot(8, y, 2, "armory"), d.loot(2, y, 4, "kitchen", "east")
d.box(9, y, 5, 9, y + 3, 5, "wood")
d.set(8, y, 5, stairs("wood", "east", True))
# Up the ladder to the roof
d.box(9, y, 8, 9, ROOF, 8, "ladder[facing=west]")
d.clear(9, y, 8, 9, y, 8), d.set(9, y, 8, "ladder[facing=north]")
for up in range(y, ROOF + 1):
    d.set(9, up, 8, "ladder[facing=north]")
d.set(8, ROOF, 8, "flat_roof")

# On the roof: his chair, his rain barrels, his beds of beans and his fire
R = ROOF + 1
d.set(5, R, 16, "campfire[lit=false]"), d.set(5, R, 18, stairs("wood", "south")), d.set(7, R, 16, slab("wood"))
for x, z in ((3, 12), (4, 12), (3, 13), (4, 13), (8, 12), (8, 13)):
    d.set(x, R, z, "composter[level=7]")
    d.set(x, R + 1, z, "sweet_berry_bush[age=2]" if x < 8 else "potted_dead_bush")
d.box(2, R, 4, 4, R, 4, "water_cauldron[level=2]"), d.box(2, R, 3, 4, R + 1, 3, "wood_fence")
for x in range(2, 5):
    d.set(x, R + 2, 3, "blue_carpet"), d.set(x, R + 1, 4, "wood_fence" if x != 3 else None)
d.box(2, R + 2, 2, 4, R + 2, 3, "blue_wool"), d.box(2, R, 2, 4, R + 1, 2, "wood_fence")
d.loot(12, R, 20, "treasure", "west")

# A raised roof over the stairs, with a skylight, and the stone fin that carries it
d.box(10, ROOF, 1, 15, ROOF, 14, "flat_roof")
d.box(12, ROOF, 4, 13, ROOF, 8, "glass")
d.box(15, 1, 0, 15, 15, 9, "foundation")
d.box(15, R, 3, 15, 15, 9, "foundation"), d.clear(15, R, 0, 15, 15, 2), d.clear(15, 1, 0, 15, 9, 0), d.set(15, ROOF, 0, slab("roof", True))
d.box(15, 16, 3, 15, 16, 9, slab("trim"))
for i, colour in enumerate(("orange_terracotta", "yellow_terracotta", "cyan_terracotta")):
    d.set(15, 14 - i, 6, colour)

# Tank, vents and coolers
d.cylinder(35.5, R, 4.5, 2.2, R + 2, log("wood_beam"))
d.cylinder(35.5, R + 3, 4.5, 2.2, R + 3, slab("roof"))
for x in (20, 26, 32):
    d.set(x, R, 6, "wood_fence"), d.set(x, R + 1, 6, slab("smooth_stone"))
for x, z in ((22, 3), (29, 3)):
    d.box(x, R, z, x + 1, R, z + 1, "light_gray_concrete"), d.box(x, R + 1, z, x + 1, R + 1, z + 1, trap("iron", "north"))

# MOTEL on the roof, on struts, with lamps in the letters
LETTERS = {"M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"], "O": ["###", "#.#", "#.#", "#.#", "###"], "T": ["###", ".#.", ".#.", ".#.", ".#."],
           "E": ["###", "#..", "##.", "#..", "###"], "L": ["#..", "#..", "#..", "#..", "###"]}
x = 17
for n, letter in enumerate("MOTEL"):
    rows = LETTERS[letter]
    for row, line in enumerate(rows):
        for i, c in enumerate(line):
            if c == "#":
                d.set(x + i, 17 - row, 12, "orange_concrete" if n % 2 == 0 else "yellow_concrete")
    x += len(rows[0]) + 1
d.box(17, 12, 12, 37, 12, 12, log("wood_beam", "x"))
for x in (17, 21, 24, 28, 32, 35):
    d.set(x, 11, 12, "wood_fence"), d.set(x, 11, 11, "wood_fence"), d.set(x, 12, 11, "wood_fence")

# Outside stair at the east end
d.box(40, UP, 11, 40, UP, 13, "accent")
d.flight(45, 1, 11, "west", 5, width=2)
for i in range(5):
    for z in (13,):
        d.set(45 - i, 1 + i, z, "wood"), d.set(45 - i, 2 + i, z, "wood_fence")
        d.box(45 - i, 1, z, 45 - i, 1 + i, z, "accent")
d.box(41, 0, 9, 46, 0, 13, "paving")
d.set(40, UP + 1, 10, "wood_fence"), d.set(40, UP, 10, "accent")
d.clear(40, UP + 1, 11, 40, UP + 2, 12)
post(40, 13), post(40, 10)

# ---------------------------------------------------------------- backs of the wings

for x in (18, 24, 30, 36):
    d.set(x, 7, 0, "iron_bars"), d.set(x, 3, 1, "glass_pane")
for x in (21, 27, 33):
    d.box(x, 1, 0, x, 9, 0, "accent")
for z in (10, 16):
    d.box(0, 1, z, 0, 9, z, "accent")
for x, z in ((39, 1), (39, 10), (1, 1), (1, 22), (10, 22)):
    d.box(x, 1, z, x, 9, z, "accent")
for x in (18, 25, 31, 37):
    d.clear(x, 7, 0, x, 7, 0)
    d.set(x, 2, 0, "light_gray_concrete"), d.set(x, 1, 0, "accent")
d.box(39, 7, 4, 39, 8, 6, "glass_pane"), d.box(39, 2, 4, 39, 3, 6, "glass_pane")
d.box(40, 6, 3, 40, 6, 7, slab("wood", True)), d.box(40, 1, 3, 40, 1, 7, "wood_leaves[persistent=true]")
d.box(4, 7, 22, 6, 8, 22, "glass_pane"), d.box(4, 2, 22, 6, 3, 22, "glass_pane")
for x in (19, 20, 34, 35, 28):
    d.set(x, 1, 0, "bush" if x % 2 else "wood_leaves[persistent=true]")
for z in (4, 5, 13, 19, 20):
    d.set(0, 1, z, "wood_leaves[persistent=true]")
# bins between wing and reception
d.set(3, 1, 23, "composter[level=4]"), d.set(4, 1, 23, "composter"), d.box(6, 1, 23, 7, 1, 23, "green_concrete"), d.set(6, 2, 23, slab("smooth_stone")), d.set(7, 2, 23, slab("smooth_stone"))

# ---------------------------------------------------------------- the reception: an A-frame

AX1, AX2, AZ1, AZ2 = 1, 13, 25, 42
d.box(AX1, 0, AZ1, AX2, 0, AZ2, "floor")
d.box(AX1, 0, 41, AX2, 0, 42, "paving")
top = d.gable_roof(AX1, AZ1, AX2, AZ2, 1, ridge="z", gable=None, steep=True)


def half(y):
    """How far the inside of the A reaches from its middle, x 7."""
    return 5 - (y - 1) // 2


for y in range(1, 13):
    w = half(y)
    for x in range(7 - w, 7 + w + 1):
        d.set(x, y, 26, "wall")
        front = "glass" if (x - 7) % 3 and y not in (5, 9) else log("wood_beam", "y") if (x - 7) % 3 == 0 else log("wood_beam", "x")
        d.set(x, y, 40, front if w > 0 else "wood")
d.box(7, 13, AZ1, 7, 13, AZ2, slab("roof"))
for z in (AZ1, AZ2):                                         # bargeboards, crossed at the top like horns
    for y in range(1, 13):
        w = half(y) + 1
        d.set(7 - w, y, z, "accent"), d.set(7 + w, y, z, "accent")
    d.set(7, 13, z, "accent"), d.set(6, 14, z, "accent"), d.set(8, 14, z, "accent"), d.set(5, 15, z, slab("trim")), d.set(9, 15, z, slab("trim"))
d.clear(6, 1, 40, 8, 3, 40)
d.box(5, 1, 40, 5, 4, 40, log("wood_beam")), d.box(9, 1, 40, 9, 4, 40, log("wood_beam")), d.box(5, 4, 40, 9, 4, 40, log("wood_beam", "x"))
d.door(6, 1, 40, "north", open=True), d.door(8, 1, 40, "north", hinge="right", open=True), d.box(7, 1, 40, 7, 1, 40, "red_carpet")
d.set(6, 3, 40, "glass"), d.set(7, 3, 40, "glass"), d.set(8, 3, 40, "glass")

# Lobby floor and loft
d.box(2, 0, 33, 12, 0, 39, lambda x, y, z: "cyan_terracotta" if (x + z) % 2 else "white_concrete")
d.box(3, UP, 27, 11, UP, 33, "wood")
d.box(2, 1, 32, 12, 4, 32, "wood")                             # wall behind the counter
for y in range(1, 5):
    d.set(1 if y < 3 else 2, y, 32, d.get(1 if y < 3 else 2, y, 33)), d.set(13 if y < 3 else 12, y, 32, d.get(13 if y < 3 else 12, y, 33))
d.clear(3, 1, 32, 3, 2, 32)
d.box(5, 1, 34, 11, 1, 34, "accent"), d.box(5, 1, 35, 11, 1, 35, None)
for x in range(5, 12):
    d.set(x, 2, 34, slab("trim"))
d.set(6, 2, 34, "bell[attachment=floor,facing=north]"), d.set(9, 2, 34, "lectern[facing=north]"), d.set(9, 1, 34, "accent"), d.set(12, 1, 34, "accent")
d.clear(4, 1, 34, 4, 2, 34)
# The key rack: hooks for the rooms, upper storey above. Two keys are left, for the spotless room and the one being painted; the other pegs are empty
d.box(4, 1, 32, 11, 2, 32, "cyan_terracotta"), d.box(4, 3, 32, 11, 4, 32, "white_concrete")
for y in (3, 4):
    for x in range(5, 11):
        free = (x, y) in ((8, 3), (9, 3))
        d.set(x, y, 33, "tripwire_hook[facing=south]" if free else button("south", "polished_blackstone"))
d.set(11, 1, 33, "chiseled_bookshelf[facing=west]"), d.set(7, 1, 33, stairs("wood", "south"))
# Waiting corner: a sofa, a rack of leaflets, a stuffed fish, a rubber plant
d.box(2, 1, 36, 2, 1, 38, stairs("wood", "west")), d.set(2, 1, 35, "potted_bamboo"), d.set(4, 1, 37, slab("wood", True)), d.set(4, 2, 37, "white_carpet")
d.box(3, 1, 36, 4, 1, 38, None)
d.set(11, 1, 39, "decorated_pot[facing=south]"), d.set(3, 1, 39, "chiseled_bookshelf[facing=north]"), d.set(3, 2, 39, "chiseled_bookshelf[facing=north]")
d.set(7, 9, 36, "iron_chain[axis=y]"), d.box(7, 10, 36, 7, 12, 36, "iron_chain[axis=y]"), d.box(6, 8, 35, 8, 8, 37, "redstone_lamp"), d.set(7, 8, 36, "yellow_concrete")
for x, z in ((6, 35), (8, 35), (6, 37), (8, 37)):
    d.clear(x, 8, z, x, 8, z)

# The owner's back room, with the stairs to the loft
d.box(2, 0, 27, 12, 0, 31, "floor")
d.box(4, 1, 28, 7, 1, 30, "brown_carpet")
d.set(6, 1, 27, "black_concrete"), d.set(6, 2, 27, "lightning_rod[facing=up]"), d.set(5, 1, 27, slab("wood", True)), d.set(7, 1, 27, slab("wood", True))
d.set(6, 1, 30, stairs("wood", "south")), d.set(5, 1, 30, slab("wood", True)), d.set(5, 2, 30, "brewing_stand")
d.set(4, 1, 31, "red_wool"), d.set(5, 1, 31, "red_wool")                    # the dog's basket, its bowl beside it
d.set(4, 1, 31, "red_carpet"), d.set(5, 1, 31, "decorated_pot[facing=north]"), d.set(3, 1, 27, "furnace[facing=south,lit=false]"), d.set(2, 1, 27, "cauldron"), d.set(2, 1, 28, slab("wood", True)), d.set(2, 1, 29, slab("wood", True)), d.set(2, 2, 28, "cake[bites=4]")
d.loot(7, 1, 31, "office", "north")
d.flight(9, 1, 27, "south", 5, width=1)
d.box(10, 1, 28, 11, 1, 31, "bookshelf"), d.clear(10, 1, 27, 11, 2, 27)
d.box(8, UP + 1, 28, 8, UP + 1, 31, "wood_fence"), d.set(9, UP + 1, 27, "wood_fence"), d.set(8, UP + 1, 27, "wood_fence")
d.set(10, UP + 1, 27, None)
# Loft: his bed, his books, and a telescope at the back window that looks along the road
d.bed(5, UP + 1, 28, "north", "cyan"), d.set(6, UP + 1, 27, "barrel[facing=up]"), d.set(6, UP + 2, 27, candles(2)), d.set(4, UP + 1, 28, "bookshelf"), d.set(4, UP + 1, 29, "bookshelf"), d.set(4, UP + 1, 30, "bookshelf")
d.box(6, UP + 2, 26, 8, UP + 3, 26, "glass_pane")
for x in range(4, 11):
    d.set(x, UP + 1, 33, "wood_fence")
d.box(5, UP + 1, 31, 7, UP + 1, 32, "cyan_carpet")
d.loot(4, UP + 1, 31, "treasure", "east")
d.set(7, UP + 1, 27, "wood_fence"), d.set(7, UP + 2, 27, "lightning_rod[facing=north]")
d.set(10, UP + 1, 31, "barrel[facing=up]")

# ---------------------------------------------------------------- canopy over the drive, on slanting posts

d.box(11, 1, 32, 14, 3, 36, None)
d.box(12, 1, 35, 13, 3, 37, "wood"), d.clear(11, 1, 36, 14, 2, 36)             # side door through the slope
d.box(11, 3, 35, 13, 3, 37, "wood"), d.box(13, 1, 35, 13, 2, 35, "wood"), d.clear(11, 1, 35, 11, 2, 37)
d.box(14, 0, 30, 14, 0, 41, "paving"), d.set(12, 0, 36, "floor"), d.set(13, 0, 36, "floor")
d.box(12, UP, 31, 22, UP, 38, "flat_roof")
for x in range(12, 24):
    d.set(x, UP, 30, slab("roof", True)), d.set(x, UP, 39, slab("roof", True))
for z in range(30, 40):
    d.set(23, UP, z, slab("roof", True))
d.box(22, UP + 1, 31, 22, UP + 1, 38, "orange_terracotta")
d.box(14, UP + 1, 38, 21, UP + 1, 38, "wood"), d.box(14, UP + 1, 31, 21, UP + 1, 31, "wood")
for z in (32, 37):
    d.box(20, 0, z - 1, 22, 0, z + 1, "paving"), d.set(21, 1, z, "foundation")
    d.set(21, 2, z, "wood_fence"), d.set(20, 3, z, "wood_fence"), d.set(22, 3, z, "wood_fence"), d.set(21, 3, z, log("wood_beam", "x")), d.set(20, 4, z, "wood_fence"), d.set(22, 4, z, "wood_fence")
d.set(17, UP, 35, "redstone_lamp"), d.set(17, UP, 33, "redstone_lamp")

# ---------------------------------------------------------------- cars

def car(x, z, facing, colour, kind="saloon", luggage=False):
    """Three wide, five long, x and z its lowest corner. Its roof is a carpet on dark glass."""
    paint = f"{colour}_concrete"
    part = {}
    for a in range(3):
        for b in range(5):
            wheel = a != 1 and b in (1, 3)
            part[a, 0, b] = "black_concrete" if wheel else paint
            if kind == "pickup" and b >= 3 and a == 1:
                part.pop((a, 0, b))
                part[a, 0, b] = slab("smooth_stone")
            elif b in ((1, 2, 3) if kind == "saloon" else (1, 2) if kind == "pickup" else (1, 2, 3, 4)):
                part[a, 1, b] = "gray_stained_glass" if a != 1 or b != 2 else paint
                part[a, 2, b] = f"{colour}_carpet"
    part[1, 0, 0] = "iron_block" if kind != "saloon" else paint
    if luggage:
        part[1, 2, 2], part[1, 2, 3] = "barrel[facing=up]", "brown_wool"
    d.paste(part, x, 1, z, {"north": 0, "east": 1, "south": 2, "west": 3}[facing])


car(16, 15, "north", "light_blue", "estate", luggage=True)
car(24, 15, "north", "red")
car(28, 16, "south", "white", "pickup")
d.set(28, 2, 17, "barrel[facing=up]")
car(16, 32, "north", "green")                                   # still at the desk
car(22, 24, "east", "yellow", "estate")                         # and one that turned round in a hurry
for x in (17, 25, 29):
    d.box(x - 1, 0, 14, x + 1, 0, 14, "paving")

# ---------------------------------------------------------------- the pool

d.box(33, 0, 17, 45, 0, 36, "paving_2")
pool = set()
for x in range(33, 46):
    for z in range(17, 37):
        if math.hypot((x - 40.4) / 4.6, (z - 22.6) / 4.3) < 1 or math.hypot((x - 37.9) / 4.1, (z - 30.6) / 4.5) < 1 or 36 <= x + (z < 26) and x + (z > 26) <= 42 and 25 <= z <= 27:
            pool.add((x, z))
for x, z in pool:
    depth = -4 if z < 25 else -3 if z < 27 else -2 if z < 30 else -1
    d.dig(x, depth + 1, z, x, 0, z)
    d.set(x, depth, z, "light_blue_terracotta" if (x + z) % 3 else "light_blue_concrete")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if (x + dx, z + dz) not in pool:
            d.box(x + dx, depth, z + dz, x + dx, -1, z + dz, "light_blue_concrete")
            d.set(x + dx, 0, z + dz, "smooth_quartz")
    if depth <= -3:                                               # green rainwater in the deep end
        d.box(x, depth + 1, z, x, -2, z, "water")
        if rnd.random() < 0.28:
            d.set(x, -1, z, "lily_pad")
for x, z in pool:                                                  # steps between the depths
    if z == 30:
        d.set(x, -1, z, "light_blue_concrete")
for x in (37, 38, 39):
    if (x, 34) in pool:
        d.set(x, 0, 34, stairs("trim", "south"))
for x in (38, 39):
    d.set(x, -1, 29, stairs("trim", "south")), d.set(x, -2, 26, stairs("trim", "south"))
d.box(40, 0, 17, 40, 1, 17, "trim"), d.box(40, 2, 17, 40, 2, 20, slab("quartz"))      # diving board
d.set(40, 1, 16, stairs("trim", "south")), d.clear(40, 1, 18, 40, 1, 20)
d.set(41, -2, 27, None)
# a shopping trolley that somebody rode in
d.set(37, -1, 31, "iron_bars"), d.set(37, 0, 31, "hopper[facing=down]")
# loungers, umbrellas, a towel, a fence with a gate
for z in (20, 24):
    d.set(45, 1, z, slab("quartz")), d.set(44, 1, z, slab("quartz"))
    d.set(45, 1, z, stairs("quartz", "east"))
d.set(44, 1, 24, "red_carpet"), d.set(44, 1, 23, slab("wood"))
for px, pz, c in ((44, 22, "orange"), (43, 32, "cyan")):
    d.box(px, 1, pz, px, 2, pz, "wood_fence")
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            d.set(px + a, 3, pz + b, f"{c}_wool" if (a + b) % 2 == 0 else "white_wool")
d.set(43, 1, 33, stairs("wood", "south")), d.set(43, 1, 31, stairs("wood", "north")), d.set(44, 1, 32, slab("wood", True)), d.set(44, 2, 32, "flower_pot")
for x in range(32, 47):
    for z in (16, 37):
        d.set(x, 1, z, "wood_fence")
for z in range(16, 38):
    for x in (32, 46):
        d.set(x, 1, z, "wood_fence")
d.clear(32, 1, 28, 32, 1, 29), d.set(32, 1, 28, "wood_fence_gate[facing=west,open=true]"), d.set(32, 1, 29, "wood_fence_gate[facing=west,open=true]")
d.set(33, 1, 18, "red_wool"), d.set(33, 2, 18, "white_wool"), d.set(33, 1, 19, "cyan_wool")       # float rings
d.box(33, 0, 28, 34, 0, 29, "paving")

# ---------------------------------------------------------------- the sign

Z = 43
for x in (41, 45):
    d.box(x, 1, Z, x, 24, Z, log("wood_beam")), d.box(x - 1, 0, Z - 1, x + 1, 1, Z + 1, "foundation")
    d.set(x, 2, Z, "foundation")
d.box(42, 1, Z, 44, 2, Z, "foundation"), d.box(40, 2, Z + 1, 46, 2, Z + 1, None)
d.box(39, 13, Z, 47, 21, Z, "blue_concrete")                       # night
d.box(38, 12, Z, 47, 12, Z, "wood"), d.box(38, 22, Z, 47, 22, Z, "wood"), d.box(38, 12, Z, 38, 22, Z, "wood")
for row, line in enumerate((".###.", "##...", "#....", "##..#", ".###.")):                      # moon
    for i, c in enumerate(line):
        if c == "#":
            d.set(42 + i, 21 - row, Z, "yellow_concrete")
for x, y in ((40, 20), (45, 19), (40, 17)):                                                 # stars
    d.set(x, y, Z, "white_concrete")
d.box(40, 14, Z, 46, 14, Z, "white_concrete"), d.set(40, 13, Z, "white_concrete"), d.set(46, 13, Z, "white_concrete"), d.set(40, 15, Z, "white_concrete"), d.set(40, 16, Z, "white_concrete")
d.box(41, 15, Z, 42, 15, Z, "yellow_concrete"), d.box(43, 15, Z, 46, 15, Z, "orange_concrete")   # bed
d.box(40, 8, Z, 46, 10, Z, "wood"), d.box(41, 9, Z, 45, 9, Z, "redstone_lamp")                  # rooms free, when lit
# The arrow leaps from the top, over the sign and down towards the drive
arrow = [(47, 25), (46, 25), (45, 25), (44, 25), (43, 25), (42, 25), (41, 25), (40, 25), (39, 24), (38, 24), (37, 23), (36, 22), (35, 21), (34, 20), (34, 19), (33, 18), (33, 17), (33, 16), (33, 15)]
for i, (x, y) in enumerate(arrow):
    d.box(x, y, Z, x, y + 1, Z, "yellow_concrete" if i % 3 else "redstone_lamp")
for row, (a, b) in enumerate(((30, 36), (31, 35), (32, 34), (33, 33))):
    d.box(a, 14 - row, Z, b, 14 - row, Z, "yellow_concrete")
d.box(34, 18, Z, 37, 18, Z, log("wood_beam", "x"))
# and a star on top
for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (0, 3)):
    d.set(43 + a, 29 + b, Z, "orange_concrete" if abs(a) + abs(b) < 2 else "iron_bars" if a else "lightning_rod[facing=up]")
d.box(43, 26, Z, 43, 27, Z, "wood_fence")

# ---------------------------------------------------------------- front garden

d.box(39, 1, 45, 46, 1, 45, "wood_leaves[persistent=true]"), d.set(42, 1, 45, "cornflower"), d.set(44, 1, 45, "poppy"), d.set(40, 1, 45, "allium")
for x, z in ((31, 45), (35, 46), (30, 43), (37, 40), (46, 40), (33, 39), (13, 45), (2, 45), (1, 44), (47, 8), (45, 4), (43, 7), (46, 1)):
    d.set(x, 1, z, "short_grass" if (x + z) % 3 else "bush"), d.set(x, 0, z, "grass")
d.tree(16, 1, 45, 5), d.set(16, 0, 45, "grass")
d.tree(44, 1, 4, 6, 2.6), d.set(44, 0, 4, "grass")
d.box(11, 1, 45, 13, 1, 45, "wood_leaves[persistent=true]"), d.box(1, 1, 46, 3, 1, 46, "wood_leaves[persistent=true]")
d.set(3, 1, 43, stairs("wood", "north")), d.set(2, 1, 43, stairs("wood", "north"))
d.set(12, 1, 44, None)
# ice chest and a bench on the walkway, a doormat, a child's shoes
d.set(14, 1, 24, "iron_block"), d.set(14, 2, 24, "white_carpet")
d.set(22, 1, 11, None), d.set(38, UP + 1, 11, None)
d.set(25, 1, 11, stairs("wood", "north")), d.set(20, UP + 1, 11, "potted_fern")
d.set(11, 1, 20, None)

d.save()
