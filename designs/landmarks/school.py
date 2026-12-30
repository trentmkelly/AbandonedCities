"""A school: pencils for a fence, a dinosaur to climb on, a bell tower, and a ball court in a cage on the roof of the gym.

  Ground   infants, washrooms, canteen and kitchen; the stairs with the paper dragon; the hall with its stage
  First    the world room, music, the laboratory; staff room, and the head's office over the front door
  Attic    the art studio under a glass slope, the reading loft, the ringers' room; the ball court on the hall
  Outside  dinosaur, bus, hopscotch in front; tree house with a bridge, kitchen garden, swings and bicycles behind

Things to find: the den in the dinosaur, the bridge, the trapdoor in the stage, the capsule in the garden, the bell.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, ORDER, opposite, stairs, slab, log

d = Design("school", "School", entrance=22)
rnd = d.random

WHITE, CREAM, GREY = "white_concrete", "calcite", "light_gray_concrete"
LAMP, GLASS = "redstone_lamp", "glass_pane"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
RAINBOW = ["red", "orange", "yellow", "lime", "light_blue", "blue", "purple", "magenta"]


# ---------------------------------------------------------------- helpers

def face(side, plane):
    """A pen for one front: put(along, layer, out, block), where out 0 is the wall and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def window(side, plane, a1, a2, y1, y2, mullions=(), bar=None, arch=True, sill=True, hood=True):
    """A big school window: panes between mullions, a transom on layer `bar`, a sill and a head that stand out."""
    put = face(side, plane)
    low, high = ends(side)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "trim" if a in mullions or y == bar else GLASS)
        if sill:
            put(a, y1 - 1, 1, slab("trim", top=True))
        if hood:
            put(a, y2 + 1, 1, slab("trim"))
    if arch and a2 > a1:
        put(a1, y2, 0, stairs("trim", low, top=True))
        put(a2, y2, 0, stairs("trim", high, top=True))


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def chair(x, y, z, looks, material="wood"):
    d.set(x, y, z, stairs(material, opposite(looks)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def desk(x, y, z, looks, kind="birch", seat="wood"):
    """A pupil's desk: a thin top, and a chair behind it. The pupil looks towards `looks`."""
    dx, dz = SIDES[looks]
    d.set(x, y, z, trap(kind, looks, "top"))
    if seat:
        d.set(x - dx, y, z - dz, stairs(seat, opposite(looks)))


def partition(x1, z1, x2, z2, floor, dado="light_blue_terracotta", height=4, above=CREAM):
    d.box(x1, floor + 1, z1, x2, floor + height, z2, lambda x, y, z: dado if y <= floor + 1 else "trim" if y == floor + 4 else above)


def opening(x1, z1, x2, z2, floor, height=3):
    d.clear(x1, floor + 1, z1, x2, floor + height, z2)


def board(side, plane, a1, a2, y, colour="green_terracotta"):
    """A blackboard let into a wall, with a ledge for the chalk."""
    put = face(side, plane)
    for a in range(a1, a2 + 1):
        put(a, y, 0, colour)
        put(a, y + 1, 0, colour)
        put(a, y - 1, 1, trap("birch", side, "top"))


def lamp(x, y, z, drop=0):
    """A lamp under the ceiling on layer y + drop + 1, on a chain."""
    for i in range(drop):
        d.set(x, y + 1 + i, z, "iron_chain[axis=y]")
    d.set(x, y, z, LAMP)


def pick(options, x, y, z):
    return options[(x * 7 + y * 5 + z * 3 + x * z) % len(options)]


# ---------------------------------------------------------------- the ground

d.box(0, 0, 0, 43, 0, 43, "grass")
d.box(0, 0, 34, 27, 0, 43, "paving")
d.box(28, 0, 33, 43, 0, 36, "paving")
d.box(28, 0, 37, 43, 0, 43, "road")
d.box(0, 0, 13, 2, 0, 33, "paving")
d.box(43, 0, 0, 43, 0, 36, "paving")
d.box(0, 0, 10, 25, 0, 12, "paving")
d.box(26, 0, 0, 43, 0, 7, "cobbles")
d.box(24, 0, 0, 25, 0, 10, "paving")

# ---------------------------------------------------------------- masses: school house, stair hall, tower, gym

F = "birch_planks"
d.box(3, 0, 13, 26, 0, 31, "foundation")
d.walls(3, 1, 13, 26, 10, 31, "wall")
d.walls(3, 1, 13, 26, 1, 31, "foundation")
for y in (0, 5, 10):
    d.box(4, y, 14, 25, y, 30, F)

# The pavilion at the west end steps forward
d.box(3, 0, 31, 11, 0, 33, "foundation")
d.walls(3, 1, 31, 11, 13, 33, "wall")
d.walls(3, 1, 31, 11, 1, 33, "foundation")
d.clear(4, 1, 31, 10, 13, 32)
for y in (0, 5, 10):
    d.box(4, y, 31, 10, y, 32, F)

# The gym, with a deck on top
d.box(26, 0, 8, 42, 0, 32, "foundation")
d.walls(26, 1, 8, 42, 10, 32, "wall")
d.walls(26, 1, 8, 42, 1, 32, "foundation")
d.box(27, 0, 9, 41, 0, 31, "floor")
d.box(27, 10, 9, 41, 10, 31, "flat_roof")

# The stair hall behind
d.box(16, 0, 11, 26, 0, 13, "foundation")
d.walls(16, 1, 11, 26, 13, 20, "wall")
d.walls(16, 1, 11, 26, 1, 13, "foundation")
d.clear(17, 0, 12, 25, 13, 20)
d.box(17, 0, 12, 25, 0, 20, F)

# ---------------------------------------------------------------- roofs

RIDGE = 22


def main_roof(z):
    return 10 + (z - 12 if z <= RIDGE else 32 - z)


def west_gable(x):
    return 12 + (x - 2 if x <= 7 else 12 - x)


def hall_gable(x):
    return 13 + (x - 16 if x <= 21 else 26 - x)


for x in range(2, 27):
    for z in range(11, 35):
        choices = []
        if 12 <= z <= 32:
            choices.append((main_roof(z), "roof" if z == RIDGE else stairs("roof", "south" if z < RIDGE else "north")))
        if 2 <= x <= 12 and z >= 24:
            choices.append((west_gable(x), slab("roof") if x == 7 else stairs("roof", "east" if x < 7 else "west")))
        if 16 <= x <= 26 and 11 <= z <= 20:
            choices.append((hall_gable(x), slab("roof") if x == 21 else stairs("roof", "east" if x < 21 else "west")))
        if not choices:
            continue
        y, block = max(choices, key=lambda each: each[0])
        if 16 <= x <= 26 and 11 <= z <= 20 and hall_gable(x) >= main_roof(z):
            # Glass between ribs over the stairs
            if 17 < x < 25 and z in (12, 13, 15, 16, 18, 19) and z < 20:
                block = "glass"
        d.set(x, y, z, block)
d.box(3, 21, RIDGE, 26, 21, RIDGE, slab("roof"))

# Gable walls
for x in (3, 26):
    for z in range(13, 32):
        for y in range(11, main_roof(z)):
            d.set(x, y, z, "wall")
for x in range(4, 11):
    d.box(x, 13, 33, x, west_gable(x) - 1, 33, "wall")
for x in range(17, 26):
    d.box(x, 13, 11, x, hall_gable(x) - 1, 11, "wall")
for z in (24, 25, 26, 27, 28, 29, 30, 31, 32, 33):                    # Side walls of the pavilion where it rises above the slope
    for x in (3, 11):
        for y in range(11, west_gable(x)):
            if y >= main_roof(z) or z > 32:
                d.set(x, y, z, "wall")

# ---------------------------------------------------------------- façades of the school house

def pier(side, plane, a, y1, y2, block="accent"):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, block)
    put(a, y1, 1, "foundation")
    put(a, y2 + 1, 1, stairs("trim", opposite(side)))


def course(side, plane, a1, a2, y, block):
    dx, dz = SIDES[side]
    for a in range(a1, a2 + 1):
        at = (plane + dx, y, a) if dx else (a, y, plane + dz)
        if d.get(*at) is None:
            d.set(*at, block)


# South, between pavilion and tower
for a in (12, 18):
    pier("south", 31, a, 1, 8)
window("south", 31, 13, 17, 2, 4, (15,), arch=False, hood=False)
window("south", 31, 13, 17, 6, 9, (15,), 8, hood=False)
course("south", 31, 12, 18, 5, "trim")

# The pavilion: a bay window for the smallest, tall windows above it, a round one in the gable
for a in (3, 11):
    pier("south", 33, a, 1, 11)
    put = face("west" if a == 3 else "east", a)
for a in (4, 5, 6, 7, 8, 9, 10):
    d.set(a, 5, 34, "trim")
d.clear(5, 1, 33, 9, 4, 33)
d.box(5, 0, 33, 9, 0, 34, F)
for a in range(4, 11):
    d.set(a, 1, 34, "foundation")
    d.box(a, 2, 34, a, 4, 34, "accent" if a in (4, 10) else GLASS)
for a in range(5, 10):
    d.set(a, 1, 35, "foundation")
    d.set(a, 1, 34, "wood")
    d.box(a, 2, 35, a, 4, 35, GLASS if a != 7 else "trim")
    d.box(a, 2, 34, a, 4, 34, "air")
    d.set(a, 5, 35, "trim")
    d.set(a, 5, 34, "accent")
    d.set(a, 6, 35, slab("trim"))
for a in (4, 10):
    d.set(a, 5, 34, "trim")
    d.set(a, 6, 34, slab("trim"))
for a in (5, 9):
    d.set(a, 2, 35, "accent")
    d.set(a, 3, 35, "accent")
    d.set(a, 4, 35, "accent")
    d.box(a, 2, 34, a, 4, 34, "air")
window("south", 33, 5, 9, 7, 9, (7,), hood=True, sill=False)
course("south", 33, 4, 10, 11, stairs("trim", "north", top=True))
for x in range(5, 10):                                               # Round window
    for y in range(11, 16):
        far = math.hypot(x - 7, y - 13)
        if far < 1.5:
            d.set(x, y, 33, GLASS)
        elif far < 2.4:
            d.set(x, y, 33, "trim")
d.box(7, 18, 34, 7, 19, 34, "trim_wall")
for x in range(2, 13):                                               # Bargeboards
    d.set(x, west_gable(x), 34, stairs("trim", "east" if x < 7 else "west") if x != 7 else "trim")

# West side
for a in (13, 20, 24, 31):
    pier("west", 3, a, 1, 9)
window("west", 3, 15, 18, 2, 4, (), arch=False, hood=False)
window("west", 3, 15, 18, 7, 9)
window("west", 3, 26, 29, 2, 4, (), arch=False, hood=False)
window("west", 3, 26, 29, 7, 9)
course("west", 3, 14, 30, 10, stairs("trim", "east", top=True))
window("west", 3, 17, 19, 12, 14, hood=False)
window("west", 3, 25, 27, 12, 14, hood=False)
window("west", 3, 21, 23, 15, 17, (), hood=True)

# North side
for a in (3, 9, 15):
    pier("north", 13, a, 1, 9)
window("north", 13, 5, 7, 2, 4, arch=False, hood=False)
window("north", 13, 11, 13, 2, 4, arch=False, hood=False)
window("north", 13, 5, 7, 7, 9, hood=False)
window("north", 13, 11, 13, 7, 9, hood=False)
course("north", 13, 4, 14, 5, "trim")
for x in range(5, 15):                                               # The north light of the studio
    for z in range(14, 19):
        d.set(x, main_roof(z), z, log("wood_beam", "z") if x in (5, 8, 11, 14) else "glass")
# Kitchen chimney
d.box(8, 1, 11, 10, 9, 12, "wall")
d.box(8, 1, 11, 10, 1, 12, "foundation")
d.set(8, 10, 11, stairs("trim", "south")); d.set(9, 10, 11, stairs("trim", "south")); d.set(10, 10, 11, stairs("trim", "south"))
d.box(8, 10, 12, 10, 22, 13, "wall")
for y in (19, 22):
    d.box(8, y, 12, 10, y, 13, "accent")
d.box(8, 23, 12, 10, 23, 13, slab("trim"))
d.box(8, 23, 12, 8, 24, 12, "flower_pot"); d.set(8, 23, 12, "trim"); d.set(10, 23, 12, "trim"); d.set(10, 24, 12, "flower_pot")

# Stair hall: one window three storeys high
d.box(18, 2, 11, 24, 12, 11, lambda x, y, z: "trim" if x in (20, 22) or y in (5, 9) else GLASS)
d.box(18, 13, 11, 24, 13, 11, "trim")
d.box(20, 14, 11, 22, 15, 11, GLASS)
d.set(20, 15, 11, stairs("trim", "west", top=True)); d.set(22, 15, 11, stairs("trim", "east", top=True))
for a in (16, 26):
    pier("north", 11, a, 1, 12)
for a in range(17, 26):
    d.set(a, 1, 10, slab("trim", top=True))
for x in range(16, 27):
    d.set(x, hall_gable(x), 10, stairs("trim", "east" if x < 21 else "west") if x != 21 else "trim")
d.set(21, 19, 10, "trim_wall")
d.box(16, 5, 12, 16, 12, 12, "wall")

# ---------------------------------------------------------------- the tower

TX1, TZ1, TX2, TZ2 = 19, 30, 25, 36
d.box(TX1, 0, TZ1, TX2, 0, TZ2, "paving_2")
d.walls(TX1, 1, TZ1, TX2, 27, TZ2, "wall")
d.clear(20, 1, 31, 24, 30, 35)
d.walls(TX1, 1, TZ1, TX2, 1, TZ2, "foundation")
for y in (5, 10):
    d.box(20, y, 31, 24, y, 35, F)
for x in (TX1, TX2):                                                # Corners in the second material
    for z in (TZ1, TZ2):
        d.box(x, 2, z, x, 27, z, "accent")
for y in (10, 21):
    for x in range(TX1 - 1, TX2 + 2):
        for z in range(TZ1 - 1, TZ2 + 2):
            if x in (TX1 - 1, TX2 + 1) or z in (TZ1 - 1, TZ2 + 1):
                if y == 10 and (z <= 32 or x == TX2 + 1 and z <= 32):
                    continue
                side = "south" if z == TZ1 - 1 else "north" if z == TZ2 + 1 else "east" if x == TX1 - 1 else "west"
                d.set(x, y, z, stairs("trim", side, top=True))
                if y == 21:
                    d.set(x, y + 1, z, slab("trim"))
# Long slots of light up the shaft
for x in (21, 23):
    d.box(x, 12, TZ2, x, 19, TZ2, GLASS)
    d.set(x, 20, TZ2, "trim")
    d.set(x, 11, TZ2 + 1, slab("trim", top=True))
for side, x in (("west", TX1), ("east", TX2)):
    d.box(x, 13, 33, x, 19, 33, GLASS)
    d.set(x, 20, 33, "trim")
# Belfry: a wide arch on every side
d.box(TX1, 28, TZ1, TX2, 28, TZ2, "accent")
d.clear(20, 28, 31, 24, 28, 35)
d.box(20, 22, 31, 24, 22, 35, "floor")
for x, z, along in [(TX1, None, "z"), (TX2, None, "z"), (None, TZ1, "x"), (None, TZ2, "x")]:
    for i in range(5):
        a = (31 if along == "z" else 20) + i
        at = (x, a) if along == "z" else (a, z)
        d.set(at[0], 22, at[1], "wall")
        d.set(at[0], 23, at[1], "trim_wall")
        d.clear(at[0], 24, at[1], at[0], 27, at[1])
        low, high = ("north", "south") if along == "z" else ("west", "east")
        if i in (0, 4):
            d.set(at[0], 27, at[1], stairs("trim", low if i == 0 else high, top=True))
for x in (TX1, TX2):
    for z in (TZ1, TZ2):
        d.box(x, 23, z, x, 28, z, "accent")
# Its hat: a flared foot, then a steep cap
for y, reach, block in [(29, 4, "stairs"), (30, 3, "stairs"), (31, 2, "full"), (32, 2, "stairs"), (33, 1, "full"), (34, 1, "full"), (35, 1, "stairs"), (36, 0, "full"), (37, 0, "full")]:
    for x in range(22 - reach, 23 + reach):
        for z in range(33 - reach, 34 + reach):
            if max(abs(x - 22), abs(z - 33)) < reach:
                continue
            side = "south" if z == 33 - reach else "north" if z == 33 + reach else "east" if x == 22 - reach else "west"
            d.set(x, y, z, stairs("roof", side) if block == "stairs" else "roof")
d.box(22, 38, 33, 22, 39, 33, "trim_wall")
d.set(22, 40, 33, "lightning_rod[facing=up]")
d.box(20, 28, 33, 24, 28, 33, log("wood_beam", "x"))
# The bell, with a small one for a clapper: that one rings
d.set(22, 27, 33, "waxed_cut_copper")
for y, reach in ((26, 1), (25, 1)):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx or dz:
                side = "east" if dx < 0 else "west" if dx > 0 else "south" if dz < 0 else "north"
                d.set(22 + dx, y, 33 + dz, f"waxed_cut_copper_stairs[facing={side},half=bottom]" if y == 26 else "waxed_copper_block")
d.set(22, 26, 33, "waxed_copper_block")
d.set(22, 25, 33, "bell[attachment=ceiling,facing=north]")

# The way in: a deep arch
d.box(20, 1, TZ2, 24, 4, TZ2, "trim")
d.box(21, 1, TZ2, 23, 3, TZ2, "air")
d.set(21, 4, TZ2, stairs("trim", "west", top=True)); d.set(23, 4, TZ2, stairs("trim", "east", top=True)); d.set(22, 4, TZ2, "air")
d.box(20, 1, TZ1, 24, 4, TZ1, "wall")
d.box(20, 1, 34, 24, 4, 34, "wood")
d.set(20, 3, 34, GLASS); d.set(24, 3, 34, GLASS); d.set(20, 2, 34, GLASS); d.set(24, 2, 34, GLASS)
d.box(21, 3, 34, 23, 4, 34, "yellow_stained_glass_pane")
d.box(21, 1, 34, 23, 2, 34, "air")
d.door(21, 1, 34, "north", hinge="left"); d.door(23, 1, 34, "north", hinge="right"); d.door(22, 1, 34, "north", open=True)
d.box(21, 1, TZ1, 23, 3, TZ1, "air")
for x, s in ((19, "east"), (25, "west")):
    d.box(x, 1, 37, x, 3, 37, "trim_wall")
    d.set(x, 1, 37, "trim")
# The head's oriel over the door, from which nothing goes unseen
for x in range(20, 25):
    d.set(x, 5, 37, stairs("trim", "north", top=True) if x in (20, 24) else "trim")
    d.set(x, 6, 37, "accent")
    d.box(x, 7, 37, x, 8, 37, GLASS)
    d.set(x, 9, 37, "accent")
    d.set(x, 10, 37, stairs("roof", "north"))
for x in (20, 24):
    d.box(x, 7, 37, x, 8, 37, "accent")
for x in range(21, 24):
    d.box(x, 7, 36, x, 8, 36, "air")
    d.set(x, 6, 36, slab("wood", top=True))
    d.set(x, 9, 36, "trim")

# ---------------------------------------------------------------- the gym

for a in (26, 31, 37, 42):
    pier("south", 32, a, 1, 10)
for a in (8, 14, 20, 26, 32):
    pier("east", 42, a, 1, 10)
for a1, a2 in ((27, 30), (38, 41)):
    window("south", 32, a1, a2, 3, 8, (), 6, hood=False)
window("south", 32, 32, 36, 3, 8, (34,), 6, hood=False)
for a1 in (9, 15, 21, 27):
    window("east", 42, a1, a1 + 4, 4 if a1 > 9 else 5, 8, (a1 + 2,), hood=False)
for a in (31, 37):
    pier("north", 8, a, 1, 10)
course("south", 32, 27, 41, 10, stairs("trim", "north", top=True))
course("east", 42, 9, 31, 10, stairs("trim", "west", top=True))
course("north", 8, 27, 41, 10, stairs("trim", "south", top=True))

# The ball court on top: green, with its lines, in a cage
d.box(28, 10, 10, 40, 10, 30, "green_terracotta")
COURT = (28, 10, 40, 30)
d.walls(COURT[0], 10, COURT[1], COURT[2], 10, COURT[3], WHITE)
d.box(28, 10, 20, 40, 10, 20, WHITE)
for x in range(28, 41):
    for z in range(10, 31):
        if 2.4 < math.hypot(x - 34, z - 20) < 3.4 or z in (14, 26) and 32 <= x <= 36 or x in (32, 36) and (z < 14 or z > 26):
            d.set(x, 10, z, WHITE)
        elif x in (33, 34, 35) and (z < 14 or z > 26):
            d.set(x, 10, z, "red_terracotta")


def cage(x, z):
    post = (z in (8, 14, 20, 26, 32)) if x in (26, 42) else x in (26, 31, 37, 42)
    d.set(x, 11, z, "accent" if post else "wall")
    d.box(x, 12, z, x, 15, z, "trim_wall" if post else "iron_bars")
    d.set(x, 16, z, "trim" if post else slab("trim"))


for x in range(26, 43):
    for z in (8, 32):
        cage(x, z)
for z in range(9, 32):
    cage(42, z)
    if main_roof(z) <= 16 or not 13 <= z <= 31:
        for y in range(max(11, main_roof(z) + 1 if 13 <= z <= 31 else 11), 17):
            if d.get(26, y, z) is None:
                d.set(26, y, z, "iron_bars" if y < 16 else slab("trim"))
for z in (9, 31):                                                   # Hoops
    s = 1 if z == 9 else -1
    d.box(34, 11, z, 34, 14, z, POST)
    d.box(33, 14, z, 35, 15, z, WHITE)
    d.set(34, 14, z, "red_concrete")
    d.set(34, 13, z + s, "hopper[facing=down]")
d.box(27, 11, 28, 27, 11, 30, stairs("wood", "west"))
d.set(41, 11, 12, "barrel[facing=up]")

# ---------------------------------------------------------------- the fire escape on the west side

IRON = "waxed_weathered_cut_copper"
d.box(1, 5, 21, 2, 5, 23, "waxed_weathered_copper_grate")
d.box(1, 10, 21, 2, 10, 23, "waxed_weathered_copper_grate")
d.box(2, 5, 14, 2, 5, 20, "waxed_weathered_copper_grate")
d.box(1, 5, 14, 1, 5, 15, "waxed_weathered_copper_grate")
for i in range(5):
    d.set(1, 6 + i, 16 + i, f"{IRON}_stairs[facing=south,half=bottom]")
    d.set(1, 5 - i, 24 + i, f"{IRON}_stairs[facing=north,half=bottom]")
    d.set(0, 7 + i, 16 + i, "iron_bars")
    d.set(0, 6 - i, 24 + i, "iron_bars")
    d.set(0, 6 + i, 16 + i, "iron_bars")
    d.set(0, 5 - i, 24 + i, "iron_bars")
for y in (6, 11):
    d.box(0, y, 21, 0, y, 23, "iron_bars")
    d.box(0, y - 1, 21, 0, y - 1, 23, "iron_bars")
d.box(0, 6, 14, 0, 6, 15, "iron_bars"); d.box(0, 5, 14, 0, 5, 15, "iron_bars")
d.box(1, 11, 24, 2, 11, 24, "iron_bars")
for z in (14, 21):
    d.box(0, 1, z, 0, 4, z, POST)

# ================================================================ inside
# ---------------------------------------------------------------- the stairs, and the paper dragon the pupils hung in them

for level in (5, 10):
    d.box(17, level, 18, 18, level, 20, F)
    d.box(24, level, 18, 25, level, 20, F)
    d.box(19, level, 20, 23, level, 20, F)
    d.box(19, level + 1, 20, 23, level + 1, 20, "wood_fence")
    for z in (18, 19):
        d.clear(19, level + 1, z, 19, level + 1, z)
for level in (0, 5):
    for i in range(3):
        for x in (17, 18):
            d.set(x, level + 1 + i, 18 - i, stairs("trim", "north"))
            d.set(x, level + i, 18 - i, stairs("trim", "south", top=True) if i else None)
    d.box(17, level + 3, 12, 25, level + 3, 15, "trim")
    d.clear(19, level + 3, 14, 23, level + 3, 15)
    for i in range(2):
        for x in (24, 25):
            d.set(x, level + 4 + i, 16 + i, stairs("trim", "south"))
            d.set(x, level + 3 + i, 16 + i, stairs("trim", "north", top=True))
    for x in range(19, 24):
        d.set(x, level + 4, 14, "wood_fence")
    for z, y in ((15, 4), (16, 4), (17, 3), (18, 2)):
        d.set(19, level + y, z, "wood_fence")
    for z, y in ((15, 4), (16, 5), (17, 6)):
        d.set(23, level + y, z, "wood_fence")
for level in (5, 10):
    for z in (18, 19):
        if level == 10 or z == 19:
            d.set(19, level + 1, z, "wood_fence")
        d.set(23, level + 1, z, "wood_fence")
d.clear(19, 11, 17, 19, 11, 17)
d.box(17, 11, 17, 18, 11, 17, "wood_fence")
for x in (16, 26):                                                   # Where hall and passage meet
    d.box(x, 1, 20, x, 9, 20, "accent")
for x in range(17, 26):                                              # Checkers on the ground
    for z in range(12, 21):
        d.set(x, 0, z, WHITE if (x + z) % 2 else "cyan_terracotta")

for i in range(0, 560):
    t = i / 560
    turn = t * 2.45 * 2 * math.pi + math.pi / 2
    x, z, y = 21 + 1.75 * math.cos(turn), 16.6 + 2.0 * math.sin(turn), 3 + t * 12.2
    scale = int(t * 44)
    here = (round(x), round(y), round(z))
    if d.get(*here) is None:
        d.set(*here, "yellow_wool" if scale % 5 == 4 else "red_wool" if scale % 5 < 3 else "orange_wool")
        if scale % 5 == 1 and d.get(here[0], here[1] + 1, here[2]) is None:
            d.set(here[0], here[1] + 1, here[2], "yellow_carpet")
d.clear(20, 1, 18, 22, 4, 21)
d.box(20, 3, 18, 22, 4, 20, "red_wool")                              # Its head looks down the passage, mouth open
d.box(20, 3, 21, 22, 3, 21, "red_wool")
d.box(20, 2, 18, 22, 2, 19, "black_wool")
for x in (20, 22):
    d.set(x, 4, 20, WHITE)
    d.set(x, 4, 21, "polished_blackstone_button[face=wall,facing=south]")
    d.set(x, 3, 22, "stone_button[face=wall,facing=south]")
    d.set(x, 2, 21, "quartz_slab[type=top]")
    d.set(x, 2, 20, "quartz_slab[type=top]")
    d.set(x, 1, 21, "quartz_slab[type=bottom]")
d.set(21, 2, 21, "quartz_slab[type=top]")
d.box(20, 1, 18, 22, 1, 20, "orange_wool")
d.set(21, 1, 21, "pink_wool"); d.set(21, 2, 20, "pink_carpet")
for x, side in ((19, "east"), (23, "west")):                          # Horns and whiskers
    d.set(x, 4, 19, "yellow_wool"); d.set(x, 3, 20, "yellow_carpet") if d.get(x, 2, 20) else None
lamp(18, 9, 20); lamp(24, 9, 20)

# ---------------------------------------------------------------- passages

LOCKERS = ["light_blue_terracotta", "cyan_terracotta", "light_blue_terracotta", "blue_terracotta"]
for floor in (0, 5):
    dado = ("yellow_terracotta", "light_blue_terracotta")[floor // 5]
    partition(4, 20, 15, 20, floor, dado)
    partition(4, 24, 19 if not floor else 25, 24, floor, dado)
    for x in (6, 11, 15, 18):
        lamp(x, floor + 4, 22)
for x in range(4, 26):
    for z in (21, 22, 23):
        d.set(x, 0, z, "smooth_stone" if (x + z) % 2 else GREY)
        d.set(x, 5, z, "floor" if z == 22 or x > 16 else "wood")
d.box(20, 0, 24, 25, 0, 29, lambda x, y, z: "smooth_stone" if (x + z) % 2 else GREY)
for x in (9, 10, 11, 12, 13):                                        # Lockers in the wall, one of them open
    d.box(x, 1, 20, x, 2, 20, LOCKERS[x % 4])
    d.set(x, 2, 21, f"stone_button[face=wall,facing=south]")
d.box(20, 1, 24, 20, 1, 27, stairs("wood", "west"))                  # Waiting for the bus, with everything they could carry
d.set(20, 1, 28, "barrel[facing=up]"); d.set(20, 2, 28, "brown_carpet")
d.set(21, 1, 27, "barrel[facing=south]")
d.set(25, 1, 28, "barrel[facing=up]"); d.set(25, 2, 28, "potted_red_tulip")
d.box(25, 1, 25, 25, 2, 26, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
d.set(25, 3, 25, "gold_block"); d.set(25, 3, 26, "potted_fern")      # The cup
d.set(25, 3, 25, "waxed_copper_bulb[lit=false,powered=false]")

# ---------------------------------------------------------------- ground: the infants, in the bay

for x in range(4, 12):
    for z in range(25, 35):
        if d.get(x, 0, z) == F:
            d.set(x, 0, z, "white_terracotta")
partition(12, 25, 12, 30, 0, "orange_terracotta")
d.door(9, 1, 24, "south")
d.box(5, 1, 26, 8, 1, 30, lambda x, y, z: RAINBOW[min(7, max(abs(x - 6.5), abs(z - 28)).__int__() * 2)] + "_carpet")
for x, z, n in ((6, 28, 3), (10, 27, 1), (10, 30, 5)):                # Little tables with little seats
    d.set(x, 1, z, "bamboo_slab[type=top]" if x == 6 else f"cherry_slab[type=top]")
    for i, (dx, dz) in enumerate(SIDES.values()):
        if (x + dx, z + dz) not in ((11, 27),) and d.get(x + dx, 1, z + dz) in (None, *[c + "_carpet" for c in RAINBOW]):
            d.set(x + dx, 1, z + dz, RAINBOW[(n + i * 2) % 8] + "_carpet")
# Letters stacked into a tower, and more of them on the floor
for (x, y, z), colour in {(4, 1, 32): "red", (4, 1, 31): "yellow", (4, 2, 32): "light_blue", (4, 3, 32): "lime", (5, 1, 32): "magenta"}.items():
    d.set(x, y, z, colour + "_glazed_terracotta[facing=south]")
for z, colour in ((25, "red"), (26, "blue"), (27, "lime"), (28, "yellow")):  # A peg and a box for everybody
    d.set(11, 1, z, "barrel[facing=west]")
    d.set(11, 2, z, colour + "_carpet")
board("south", 24, 5, 7, 2)
d.set(4, 1, 26, "wood_fence"); d.set(4, 2, 26, "wood_pressure_plate")
d.box(5, 1, 34, 9, 1, 34, slab("wood", top=True))                    # Window seat with animals on it
d.set(6, 2, 34, "orange_wool"); d.set(6, 3, 34, "orange_carpet"); d.set(8, 2, 34, "potted_oxeye_daisy")
d.set(10, 1, 32, "white_wool"); d.set(10, 2, 32, "creeper_head[rotation=6]")
lamp(6, 4, 29); lamp(9, 4, 29)

# ---------------------------------------------------------------- ground: washrooms

partition(19, 25, 19, 30, 0, "light_blue_terracotta")
for x in range(13, 19):
    for z in range(25, 31):
        d.set(x, 0, z, WHITE if (x + z) % 2 else "light_blue_terracotta")
opening(15, 24, 16, 24, 0, 2)
for z in (26, 28, 30):                                               # Small lavatories
    d.set(18, 1, z, "quartz_stairs[facing=east,half=bottom]")
    d.set(17, 1, z, trap("birch", "west", open=True)) ; d.set(17, 2, z, trap("birch", "west", open=True))
for z in (27, 29):
    d.box(17, 1, z, 18, 2, z, "light_blue_terracotta")
for z in (26, 27, 28, 29):
    d.set(13, 1, z, "water_cauldron[level=2]" if z != 28 else "cauldron")
    d.set(13, 2, z, "tripwire_hook[attached=false,facing=east]")
d.set(13, 3, 27, "light_blue_stained_glass_pane"); d.set(13, 3, 28, "light_blue_stained_glass_pane")
lamp(15, 4, 28)

# ---------------------------------------------------------------- ground: canteen and kitchen

partition(8, 14, 8, 19, 0, "yellow_terracotta")
for x in range(4, 16):
    for z in range(14, 20):
        d.set(x, 0, z, (WHITE if (x + z) % 2 else "gray_concrete") if x < 9 else (WHITE if (x + z) % 2 else "yellow_terracotta"))
d.box(8, 2, 15, 8, 3, 17, "air"); d.box(8, 1, 15, 8, 1, 17, "smooth_quartz")
d.set(8, 2, 15, "cake[bites=3]"); d.set(8, 2, 17, "decorated_pot[cracked=false,facing=east]")
d.door(8, 1, 19, "west", open=True)
opening(14, 20, 15, 20, 0, 2)
for z in (15, 17):                                                   # Long tables
    d.box(10, 1, z, 13, 1, z, trap("wood", "north", "top"))
d.box(10, 1, 14, 13, 1, 14, stairs("wood", "north"))
d.box(10, 1, 16, 13, 1, 16, slab("wood"))
d.box(10, 1, 18, 13, 1, 18, stairs("wood", "south"))
for x, z, what in ((10, 15, "white_carpet"), (12, 15, "flower_pot"), (11, 17, "white_carpet"), (13, 17, "candle[candles=1,lit=false]")):
    d.set(x, 2, z, what)
d.set(15, 1, 14, "composter[level=5]"); d.set(15, 1, 15, "barrel[facing=up]")
d.set(4, 1, 14, "smoker[facing=south,lit=false]"); d.set(5, 1, 14, "furnace[facing=south,lit=false]"); d.set(6, 1, 14, "smoker[facing=south,lit=false]")
d.set(5, 2, 14, "cauldron")
d.box(4, 1, 16, 4, 1, 17, "smooth_quartz"); d.set(4, 2, 16, "stonecutter[facing=east]")
d.loot(4, 1, 19, "kitchen", "east")
d.set(7, 1, 14, "barrel[facing=up]")
d.box(6, 1, 17, 6, 1, 17, "smooth_quartz"); d.set(6, 2, 17, "decorated_pot[cracked=false,facing=east]")
lamp(6, 4, 16); lamp(12, 4, 16)

# ---------------------------------------------------------------- first floor: the world room

partition(12, 25, 12, 30, 5, "blue_terracotta")
d.door(10, 6, 24, "south")
for i, row in enumerate(("bbbbbbbb", "bggbbgyb", "bgggbyyg", "bbgbbggb", "bbgbbbgb", "bbbbwbbb")):   # An atlas for a floor
    for x, c in enumerate(row):
        d.set(4 + x, 5, 25 + i, {"b": "light_blue_concrete", "g": "lime_terracotta", "y": "yellow_terracotta", "w": WHITE}[c]) if x < 8 else None
for x in range(5, 10):                                               # The globe in the pavilion window
    for y in range(6, 11):
        for z in range(29, 34):
            far = math.dist((x, y, z), (7, 8.2, 31))
            if far < 1.75 and z < 33:
                land = (x * 3 + y * 5 + z * 7) % 5 < 2
                d.set(x, y, z, WHITE if y == 10 else "lime_concrete" if land else "blue_concrete")
d.box(7, 6, 31, 7, 6, 31, "wood_fence")
d.set(5, 8, 31, "lightning_rod[facing=west]") ; d.set(9, 8, 31, "lightning_rod[facing=east]")
board("west", 12, 26, 29, 7)
for x, z in ((9, 26), (9, 28), (6, 26), (6, 28)):
    desk(x, 6, z, "east", "birch" if x == 9 else "bamboo")
d.set(9, 7, 26, "white_carpet"); d.set(6, 7, 28, "candle[candles=1,lit=false]")
d.set(4, 6, 25, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
d.set(4, 6, 24 + 6, "bookshelf"); d.set(4, 7, 30, "potted_cactus")
d.set(11, 6, 30, "lectern[facing=west]")
lamp(6, 9, 27); lamp(9, 9, 27)

# ---------------------------------------------------------------- first floor: music

partition(19, 25, 19, 29, 5, "magenta_terracotta")
d.door(16, 6, 24, "south")
d.box(13, 5, 25, 18, 5, 30, "dark_oak_planks")
d.box(13, 6, 26, 13, 6, 28, "polished_blackstone")                    # The piano, against the west wall
d.box(13, 7, 26, 13, 7, 28, "polished_blackstone_slab[type=bottom]")
d.box(14, 6, 26, 14, 6, 28, "quartz_slab[type=top]")
d.set(15, 6, 27, "dark_oak_slab[type=bottom]")
d.set(18, 6, 30, "cauldron"); d.set(17, 6, 30, "note_block"); d.set(18, 6, 29, "jukebox")   # Drums
for i, high in enumerate((3, 2, 2, 1)):                              # Tubular bells
    d.box(18, 9 - high, 25 + i, 18, 8, 25 + i, "lightning_rod[facing=up]") if i < 4 else None
    d.set(18, 9, 25 + i, "wood")
for x, z in ((15, 29), (16, 28)):
    chair(x, 6, z, "north", "birch")
d.set(13, 6, 30, "decorated_pot[cracked=false,facing=north]")
for i, colour in enumerate(("red", "yellow", "lime", "light_blue")):
    d.set(14 + i, 6, 25, colour + "_carpet") if i != 2 else None
lamp(15, 9, 28)

# ---------------------------------------------------------------- first floor: staff room, and the head

for x in range(20, 26):
    for z in range(25, 30):
        d.set(x, 5, z, "floor")
partition(20, 30, 24, 30, 5, "green_terracotta")
d.box(20, 6, 30, 24, 9, 30, lambda x, y, z: "dark_oak_planks" if y < 8 else CREAM)
d.door(24, 6, 24, "south", open=True)
d.door(22, 6, 30, "south")
d.box(20, 6, 25, 20, 6, 27, stairs("wood", "west"))
d.box(21, 6, 26, 21, 6, 26, trap("wood", "north", "top")); d.set(21, 7, 26, "flower_pot")
d.box(25, 6, 26, 25, 6, 28, "wood"); d.set(25, 7, 26, "brewing_stand"); d.set(25, 7, 27, "white_carpet"); d.set(25, 7, 28, "cake[bites=5]")
d.box(20, 6, 29, 21, 7, 29, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=true]")
d.set(25, 6, 29, "barrel[facing=up]"); d.set(25, 6, 25, "potted_bamboo")
d.set(23, 6, 27, "wood_fence"); d.set(23, 7, 27, "wood_pressure_plate"); chair(23, 6, 28, "north"); chair(23, 6, 26, "south")
lamp(22, 9, 27)
d.box(20, 5, 31, 24, 5, 35, "dark_oak_planks")
d.box(21, 6, 32, 23, 6, 34, "red_carpet")
d.box(21, 6, 34, 23, 6, 34, stairs("dark_oak", "north", top=True))   # Desk before the oriel, chair behind
d.set(22, 6, 35, "dark_oak_stairs[facing=south,half=bottom]")
d.set(21, 7, 34, "candle[candles=2,lit=false]")
d.set(23, 7, 34, "white_carpet")
d.set(22, 6, 31, "red_carpet")
d.box(20, 6, 31, 20, 8, 32, "bookshelf")
d.set(24, 6, 31, "bookshelf"); d.set(24, 7, 31, "potted_wither_rose")
d.loot(24, 6, 33, "treasure", "west")                                # Everything ever taken from a pupil
d.box(20, 6, 23, 21, 6, 23, stairs("wood", "south"))                 # The bench outside, which everybody knew
lamp(22, 9, 32)

# ---------------------------------------------------------------- first floor: the laboratory on the day of the science fair

partition(7, 14, 7, 19, 5, "lime_terracotta")
for x in range(4, 16):
    for z in range(14, 20):
        d.set(x, 5, z, WHITE if (x + z) % 2 or x < 7 else "lime_terracotta")
d.door(14, 6, 20, "north")
d.door(7, 6, 19, "west", open=True)
board("east", 7, 15, 17, 7)
d.clear(8, 6, 15, 8, 6, 17)
d.box(9, 6, 16, 9, 6, 17, "smooth_quartz")
d.set(9, 7, 17, "brewing_stand"); d.set(9, 7, 16, "lime_candle[candles=3,lit=false]")
for x in (11, 12, 13):                                               # The volcano that won
    for z in (15, 16, 17):
        side = "east" if x == 11 else "west" if x == 13 else "south" if z == 15 else "north"
        d.set(x, 6, z, f"polished_blackstone_stairs[facing={side},half=bottom]")
        d.set(x, 5, z, "blackstone")
d.set(12, 6, 16, "blackstone"); d.set(12, 7, 16, "blackstone_wall")
d.set(12, 7, 16, "polished_blackstone_stairs[facing=north,half=bottom]")
d.set(12, 7, 16, "red_concrete"); d.set(12, 6, 17, "orange_concrete"); d.set(12, 6, 18, "red_carpet"); d.set(13, 6, 18, "orange_carpet")
d.set(12, 8, 16, "red_candle[candles=4,lit=false]")
d.box(10, 6, 14, 14, 6, 14, "smooth_quartz")
for x, what in ((10, "brewing_stand"), (11, "potted_blue_orchid"), (12, "purple_candle[candles=2,lit=false]"), (13, "cauldron"), (14, "end_rod[facing=up]")):
    d.set(x, 7, 14, what if what[:3] != "end" else "comparator[facing=north,mode=compare,powered=false]")
d.box(15, 6, 14, 15, 7, 16, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]")
d.box(15, 6, 18, 15, 7, 18, "quartz_pillar[axis=y]"); d.set(15, 7, 18, "bone_block[axis=y]"); d.set(15, 6, 18, "bone_block[axis=y]"); d.set(15, 8, 18, "skeleton_skull[rotation=4]")
lamp(10, 9, 17); lamp(13, 9, 17)
for x, y, z, what in ((4, 7, 14, "tnt"), (5, 7, 14, "sculk_sensor"), (6, 7, 14, "green_candle[candles=4,lit=false]"), (4, 6, 16, "water_cauldron[level=3]"), (4, 6, 18, "barrel[facing=east]"), (4, 7, 18, "barrel[facing=east]")):
    d.set(x, y, z, what if what not in ("tnt", "sculk_sensor") else ("melon", "wither_skeleton_skull[rotation=0]")[what != "tnt"])
d.loot(4, 6, 19, "medical", "east")
lamp(5, 9, 17)

# ---------------------------------------------------------------- the attic: the studio

d.box(16, 11, 14, 16, 19, 30, lambda x, y, z: CREAM if y < main_roof(z) else None)
opening(16, 21, 16, 22, 10, 2)
d.box(4, 10, 14, 25, 10, 30, "floor")
d.box(4, 10, 31, 10, 10, 32, "floor")
for x in range(19, 24):
    d.clear(x, 10, 14, x, 10, 19)
d.clear(17, 10, 14, 25, 10, 17)
for x in range(4, 16):                                               # Boarded and whitewashed under the slates
    for z in range(16, 29):
        y = min(main_roof(z), 18) - 1 if z not in (21, 22, 23) else 18
        if z > 18 and d.get(x, main_roof(z), z) and d.get(x, y, z) is None and not (z >= 24 and x < 12):
            d.set(x, y, z, "wood" if x in (8, 12) else CREAM)
# The mural on the inner wall: the last thing they all painted together. Their school, a sun, and a yellow bus driving off
MURAL = ("....wwbbb....",
         "yy.bbbbbwwb..",
         "yybbbrbbbbbb.",
         "bbbbrrrbbbbbb",
         "bwwbrwrbbyyyb",
         "bbbbrwrggyyyg",
         "ggggggggkgkgg")
INK = {"b": "light_blue_concrete", "w": WHITE, "y": "yellow_concrete", "r": "red_concrete", "g": "lime_concrete", "k": "black_concrete"}
for row, line in enumerate(MURAL):
    for i, c in enumerate(line):
        z, y = 16 + i, 17 - row
        if c != "." and y < main_roof(z) and not (z in (21, 22) and y < 13):
            d.set(16, y, z, INK[c])
d.set(15, 11, 25, "scaffolding[distance=0,bottom=false]"); d.set(15, 12, 25, "scaffolding[distance=0,bottom=false]")
d.set(15, 11, 27, "cauldron"); d.set(14, 11, 27, "red_candle[candles=2,lit=false]")
for x, z, looks, colour in ((6, 18, "west", "red"), (9, 17, "north", "light_blue"), (12, 18, "east", "yellow"), (7, 27, "south", "lime")):
    d.set(x, 11, z, "wood_fence")                                    # Easels
    d.set(x, 12, z, colour + "_banner[rotation=" + {"west": "12", "north": "0", "east": "4", "south": "8"}[looks] + "]")
    dx, dz = SIDES[looks]
    if d.get(x + dx, 11, z + dz) is None:
        d.set(x - dx, 11, z - dz, "birch_slab[type=bottom]") if d.get(x - dx, 11, z - dz) is None else None
d.clear(8, 11, 21, 11, 11, 23)
d.box(8, 11, 21, 11, 11, 22, trap("birch", "north", "top"))           # The big table with clay on it
d.set(4, 11, 16, "blast_furnace[facing=east,lit=false]"); d.set(4, 11, 17, "terracotta")
d.set(4, 12, 17, "decorated_pot[cracked=false,facing=east]")
d.set(4, 11, 20, "loom[facing=east]"); d.set(4, 11, 24, "loom[facing=east]")
for x, z, colour in ((8, 18, "red"), (10, 19, "light_blue"), (11, 18, "yellow"), (6, 20, "magenta"), (13, 24, "lime"), (12, 26, "blue"), (14, 26, "yellow")):
    if d.get(x, 11, z) is None:
        d.set(x, 11, z, colour + "_carpet")
d.box(5, 11, 32, 9, 11, 32, slab("wood", top=True))                  # Seat in the round window
d.set(6, 12, 32, "red_carpet"); d.set(8, 12, 32, "potted_azure_bluet")
d.loot(4, 11, 31, "home", "east")
lamp(10, 16, 22, 1)

# ---------------------------------------------------------------- the attic: reading loft and ways out

opening(26, 21, 26, 23, 10)
d.set(26, 13, 21, stairs("trim", "north", top=True)); d.set(26, 13, 23, stairs("trim", "south", top=True))
d.box(26, 14, 21, 26, 17, 23, lambda x, y, z: GLASS if y > 14 else "trim")
d.box(17, 11, 24, 25, 11, 24, lambda x, y, z: "bookshelf" if x not in (20, 21, 22) else None)
d.box(17, 12, 24, 19, 12, 24, "bookshelf"); d.box(23, 12, 24, 24, 12, 24, slab("wood"))
d.box(17, 11, 25, 17, 13, 28, lambda x, y, z: "bookshelf" if y < main_roof(z) else None)
d.box(25, 11, 25, 25, 12, 28, "bookshelf")
d.box(19, 11, 26, 23, 11, 28, "blue_carpet"); d.box(20, 11, 27, 22, 11, 27, "light_blue_carpet")
d.set(24, 11, 27, "yellow_wool"); d.set(18, 11, 26, "lime_wool")
d.loot(18, 11, 28, "books", "north")
d.door(22, 11, 30, "south", open=True)
d.clear(22, 11, 29, 22, 12, 29); d.clear(21, 13, 29, 21, 13, 29)
lamp(21, 17, 22, 2)

# ---------------------------------------------------------------- up the tower: once around the bell rope

RING = [(20, 35), (20, 34), (20, 33), (20, 32), (20, 31), (21, 31), (22, 31), (23, 31), (24, 31), (24, 32), (24, 33), (24, 34), (24, 35), (23, 35), (22, 35), (21, 35)]
y = 10
order = [(23, 35), (22, 35), (21, 35), (20, 35), (20, 34), (20, 33), (20, 32), (20, 31), (21, 31), (22, 31), (23, 31), (24, 31), (24, 32), (24, 33), (24, 34)]
for x, z in order:
    if (x, z) in ((20, 35), (20, 31), (24, 31)):
        d.set(x, y, z, "wood")
        continue
    y += 1
    way = "west" if z == 35 else "north" if x == 20 else "east" if z == 31 else "south"
    d.clear(x, y + 1, z, x, y + 4, z)
    d.set(x, y, z, stairs("wood", way))
    d.set(x, y - 1, z, stairs("wood", opposite(way), top=True)) if y > 11 else None
d.set(24, 22, 35, "floor")
for x, z in ((23, 31), (24, 31), (24, 32), (24, 33)):
    d.clear(x, 22, z, x, 22, z)
d.clear(23, 23, 32, 23, 23, 34)
for z in (32, 33):
    d.set(23, 23, z, "wood_fence")
d.set(22, 23, 31, "wood_fence")
d.box(22, 15, 33, 22, 24, 33, "iron_chain[axis=y]")                   # Pull, and be late no longer
d.set(22, 14, 33, "red_wool")

# The ringers' corner
chair(24, 11, 35, "north"); d.set(24, 11, 34, "barrel[facing=up]"); d.set(24, 12, 34, "candle[candles=2,lit=false]")
d.set(24, 11, 31, "bookshelf"); d.set(24, 12, 31, "potted_dead_bush")
d.box(21, 11, 32, 22, 11, 33, "red_carpet")

# ---------------------------------------------------------------- the hall: gym, theatre, and in the end a shelter

for x in range(27, 42):
    for z in range(15, 32):
        line = z == 30 or x in (29, 40) and z <= 30 or z == 23 or 2.5 < math.hypot(x - 34.5, z - 23) < 3.3
        d.set(x, 0, z, "blue_terracotta" if line and x >= 29 and x <= 40 else "floor")
        if x in (31, 38) and 16 < z < 30:
            d.set(x, 0, z, "red_terracotta")
for z in (15, 20, 25, 30):
    d.box(27, 9, z, 41, 9, z, log("wood_beam", "x"))
for x in (31, 37):
    for z in (18, 28):
        lamp(x, 8, z)
        d.set(x, 9, z, "wood")
opening(26, 21, 26, 23, 0)
d.set(26, 3, 21, stairs("trim", "north", top=True)); d.set(26, 3, 23, stairs("trim", "south", top=True))
# Gallery, from the first floor
d.box(27, 5, 16, 28, 5, 31, "wood")
d.box(28, 6, 16, 28, 6, 31, "wood_fence"); d.box(27, 6, 16, 28, 6, 16, "wood_fence")
for z in (18, 26):
    d.box(28, 1, z, 28, 4, z, log("wood_beam"))
d.door(26, 6, 22, "east", open=True)
d.box(27, 6, 25, 27, 6, 30, stairs("wood", "west"))
for z in range(15, 26):                                              # Wall bars
    d.box(41, 1, z, 41, 3, z, "ladder[facing=west]")
d.box(41, 5, 19, 41, 6, 21, WHITE); d.set(41, 5, 20, "red_concrete")   # Hoop and ropes
d.set(40, 4, 20, "hopper[facing=east]"); d.set(41, 4, 20, WHITE)
for z in (17, 19):
    d.box(38, 3, z, 38, 8, z, "iron_chain[axis=y]")
d.box(38, 1, 17, 39, 1, 19, "blue_carpet")
# The stage: a ship on a paper sea, for a play that never had its night
d.box(28, -1, 9, 40, -1, 13, "smooth_stone"); d.dig(28, 0, 9, 40, 0, 13)
d.box(27, 1, 9, 41, 2, 14, "wood")
d.clear(28, 1, 9, 40, 1, 13)
d.box(27, 1, 14, 41, 2, 14, "dark_oak_planks")
for x in (30, 31, 37, 38):
    d.set(x, 1, 16, stairs("dark_oak", "north")); d.set(x, 2, 15, stairs("dark_oak", "north")); d.set(x, 1, 15, "dark_oak_planks")
d.box(27, 3, 14, 27, 9, 14, "wood"); d.box(41, 3, 14, 41, 9, 14, "wood"); d.box(27, 9, 14, 41, 9, 14, "wood")
for x in range(28, 41):
    fold = "red_wool" if x % 2 else "red_concrete"
    far = min(x - 28, 40 - x)
    d.box(x, 3 if far < 2 else 7 if far < 3 else 8, 14 - x % 2 if far < 2 else 14, x, 8, 14 - x % 2 if far < 2 else 14, fold)
for x in range(27, 42):                                              # The painted sky
    for y in range(3, 10):
        moon = math.hypot(x - 37.5, y - 7)
        d.set(x, y, 9, "yellow_wool" if moon < 1.6 else "orange_wool" if y == 3 else "pink_wool" if y == 4 else "purple_wool" if y == 5 else "blue_wool" if (x * 5 + y * 3) % 13 else WHITE)
for x in range(28, 41):                                              # Two rows of waves
    d.set(x, 3, 10, "blue_wool"); d.set(x, 4, 10, "cyan_carpet") if x % 3 else d.set(x, 4, 10, "blue_wool")
    if x < 38 and x > 30:
        d.set(x, 3, 12, "light_blue_wool") if x % 3 else d.set(x, 3, 12, "light_blue_carpet")
d.box(30, 3, 11, 34, 3, 11, "birch_planks"); d.box(29, 4, 11, 35, 4, 11, "birch_planks")   # And the ship
d.set(29, 3, 11, "birch_stairs[facing=east,half=top]"); d.set(35, 3, 11, "birch_stairs[facing=west,half=top]")
d.set(35, 5, 11, "birch_stairs[facing=east,half=bottom]")
d.box(32, 5, 11, 32, 8, 11, "birch_fence")
d.set(31, 5, 11, "white_wool"); d.box(31, 6, 11, 31, 7, 11, "white_wool"); d.set(33, 6, 11, "white_wool"); d.set(33, 5, 11, "red_wool")
d.set(38, 2, 12, trap("wood", "west", "top", open=True))             # The trapdoor
d.box(38, 0, 12, 38, 1, 12, "ladder[facing=west]"); d.box(39, 0, 12, 39, 1, 12, "wood")
d.set(38, 0, 12, "ladder[facing=west]")
# Below it the wardrobe, and a club that had members, rules and biscuits
d.box(29, 0, 9, 32, 0, 9, "barrel[facing=south]"); d.set(30, 1, 9, "purple_wool"); d.set(29, 1, 9, "white_wool")
d.box(29, 0, 11, 31, 0, 12, "orange_carpet"); d.set(30, 0, 12, "wood"); d.set(30, 1, 12, "yellow_candle[candles=3,lit=false]")
d.set(28, 0, 12, "red_wool"); d.set(28, 0, 11, "lime_wool"); d.set(31, 0, 13, "blue_wool")
d.loot(28, 0, 9, "home", "south")
d.set(34, 0, 13, "carved_pumpkin[facing=north]"); d.set(35, 0, 13, "dragon_head[rotation=8]"); d.set(36, 0, 9, "decorated_pot[cracked=false,facing=south]")
# Cots in rows, a table where names were taken
for i, x in enumerate((30, 32, 34, 36, 38)):
    for z in (25, 28):
        if (x, z) in ((36, 28), (30, 28)):
            continue
        d.bed(x, 1, z + 1, "north", ("gray", "light_gray", "green", "brown", "white")[(i + z) % 5])
        if (i + z) % 2:
            d.set(x + 1, 1, z, "barrel[facing=up]")
            d.set(x + 1, 2, z, ("candle[candles=1,lit=false]", "potted_oxeye_daisy", "white_carpet")[i % 3])
d.box(29, 1, 19, 31, 1, 19, trap("wood", "north", "top")); d.set(30, 2, 19, "white_carpet"); d.set(29, 2, 19, "candle[candles=1,lit=false]")
chair(30, 1, 18, "south"); d.set(33, 1, 18, "barrel[facing=up]"); d.set(33, 2, 18, "barrel[facing=up]"); d.set(34, 1, 18, "barrel[facing=up]")
d.loot(41, 1, 29, "medical", "west"); d.set(41, 1, 28, "barrel[facing=up]")
d.set(39, 1, 22, "white_wool"); d.set(38, 1, 22, "white_wool"); d.set(38, 2, 22, "brown_carpet"); d.set(39, 2, 22, "brown_carpet")   # The horse

# ================================================================ outside
# ---------------------------------------------------------------- the dinosaur

HIDE, SPOT = "prismarine_bricks", "dark_prismarine"


def dinosaur():
    """Nose to the east. Up the inside through its belly, out on its back, and down the tail."""
    step = lambda facing, top=False: f"prismarine_brick_stairs[facing={facing},half={'top' if top else 'bottom'}]"
    body = {}
    for x in range(4, 15):
        for y in range(2, 8):
            for z in range(36, 43):
                if abs((x - 9) / 4.7) ** 2.4 + abs((y - 4.6) / 2.6) ** 2.4 + abs((z - 39) / 2.7) ** 2.4 <= 1:
                    body[x, y, z] = HIDE
    for (x, y, z), block in body.items():
        d.set(x, y, z, block)
    for x in (6, 11):                                                # Legs like pillars, on broad feet
        for z in (37, 41):
            d.box(x, 1, z, x + 1, 3, z, HIDE)
            d.set(x + 2, 1, z, step("west"))
    neck = {5: (12, 14), 6: (12, 14), 7: (13, 15), 8: (13, 15), 9: (14, 15), 10: (14, 16)}
    for y, (x1, x2) in neck.items():
        for x in range(x1, x2 + 1):
            for z in (38, 39, 40):
                if y < 7 or z == 39 or x == x1 + 1 or y in (9, 10):
                    d.set(x, y, z, HIDE)
        if d.get(x2 + 1, y, 39) is None:
            d.set(x2 + 1, y, 39, step("west", True) if y < 9 else None)
        if y > 6 and d.get(x1 - 1, y, 39) is None:
            d.set(x1 - 1, y, 39, step("east"))
    d.box(14, 11, 38, 18, 11, 40, HIDE)                              # Head
    d.box(14, 12, 38, 16, 12, 40, HIDE)
    d.box(17, 10, 38, 18, 10, 40, "prismarine_brick_slab[type=top]")
    for z in (38, 39, 40):
        d.set(17, 12, z, step("west"))
        d.set(13, 12, z, step("east"))
        d.set(13, 11, z, step("east", True))
    d.set(18, 12, 38, "polished_blackstone_button[face=floor,facing=east]"); d.set(18, 12, 40, "polished_blackstone_button[face=floor,facing=east]")
    for z, side in ((37, "north"), (41, "south")):                   # Eyes on stalks of nothing, and pupils
        d.set(16, 12, 38 if z == 37 else 40, "white_concrete")
        d.set(16, 12, z, f"polished_blackstone_button[face=wall,facing={side}]")
    for i in range(6):                                               # The tail is the slide
        x, y = 6 - i, 6 - i
        wide = 1 if i < 4 else 0
        for z in range(39 - wide, 40 + wide):
            d.clear(x, y + 1, z, x, y + 3, z)
            if y > 0:
                d.set(x, y, z, "smooth_quartz_stairs[facing=east,half=bottom]" if z == 39 else step("east"))
                for under in range(max(1, y - (2 if i < 4 else 1)), y):
                    d.set(x, under, z, HIDE)
        if y > 0:
            for z in (39 - wide - 1, 39 + wide + 1):
                if i > 0 and d.get(x, y, z) is None:
                    d.set(x, y, z, SPOT + "_slab[type=top]") if y > 1 else None
    d.clear(7, 7, 37, 12, 9, 41)
    d.clear(7, 7, 38, 11, 9, 40)
    d.box(7, 4, 38, 11, 5, 40, "air")                                # The den in the belly
    d.box(7, 3, 38, 11, 3, 40, HIDE)
    d.box(7, 6, 38, 11, 6, 40, HIDE)
    d.box(7, 4, 38, 11, 4, 40, "red_carpet")
    d.box(9, 1, 39, 9, 6, 39, "scaffolding[distance=0,bottom=false]")
    for x in (8,):                                                   # A porthole on either side
        for z in (36, 37, 41, 42):
            if d.get(x, 5, z) is not None:
                d.set(x, 5, z, "yellow_stained_glass")
    d.set(11, 4, 38, "lime_wool"); d.set(7, 4, 38, "barrel[facing=up]")
    d.loot(11, 4, 40, "home", "west")
    for x, y, z in ((7, 3, 37), (11, 4, 42), (12, 5, 41), (6, 4, 41), (13, 7, 38), (14, 9, 40), (12, 4, 37), (6, 5, 37), (9, 6, 41), (9, 3, 42), (9, 6, 37), (13, 6, 40), (6, 4, 42), (7, 4, 42),
                    (9, 4, 42), (12, 4, 42), (14, 8, 40), (15, 11, 40), (11, 5, 41), (7, 6, 41), (9, 4, 41), (6, 3, 41)):   # Spots
        if d.get(x, y, z) == HIDE and (x * 7 + y * 3 + z) % 4:
            d.set(x, y, z, SPOT)


for at in [at for at, block in d.blocks.items() if block == "air" and at[1] > 0]:
    del d.blocks[at]
dinosaur()
d.box(0, 0, 36, 19, 0, 42, "grass")
for x in range(0, 20):                                               # Bark below, where children fall
    for z in range(36, 43):
        if ((x - 9) / 9.7) ** 2 + ((z - 39.2) / 3.6) ** 2 < 1:
            d.set(x, 0, z, "coarse_dirt" if (x * 3 + z * 7) % 4 else "podzol")

# ---------------------------------------------------------------- the fence of pencils, the gate, hopscotch

for i, x in enumerate(list(range(0, 20)) + [25, 26, 27]):
    if x % 2 == 0 or x > 24:
        d.box(x, 1, 43, x, 1 + (x // 2) % 2, 43, RAINBOW[i // 2 % 8] + "_concrete")
        d.set(x, 2 + (x // 2) % 2, 43, "pointed_dripstone[thickness=tip,vertical_direction=up]")
    else:
        d.set(x, 1, 43, "wood_fence")
for x, colour in ((20, "yellow"), (24, "red")):
    d.box(x, 1, 43, x, 5, 43, colour + "_concrete")
    d.set(x, 1, 43, "pink_concrete"); d.set(x, 2, 43, "iron_block")
    d.set(x, 6, 43, "stripped_birch_log[axis=y]")
    d.set(x, 7, 43, "pointed_dripstone[thickness=tip,vertical_direction=up]")
for z, xs in ((42, (22,)), (41, (22,)), (40, (21.5, 22.5)), (39, (22,)), (38, (21.5, 22.5))):
    for i, x in enumerate(xs):
        d.set(math.floor(x) + (1 if x == 22.5 else 0), 0, z, RAINBOW[(z * 3 + i * 5) % 8] + "_concrete")

# ---------------------------------------------------------------- the bus

def bus():
    """Nose to the east, x 29 to 41, z 38 to 41; the door is on the school's side."""
    yellow, dark = "yellow_concrete", "black_concrete"
    d.box(29, 1, 38, 39, 1, 41, yellow)
    d.box(30, 1, 39, 38, 1, 40, "gray_concrete")
    d.box(29, 2, 38, 39, 2, 41, yellow)
    d.box(29, 3, 38, 39, 3, 41, "gray_stained_glass")
    d.box(29, 4, 38, 39, 4, 41, yellow)
    d.box(30, 5, 39, 38, 5, 40, "smooth_sandstone_slab[type=bottom]")
    d.box(30, 2, 39, 38, 3, 40, "air")
    for x in (29, 32, 35):
        for z in (38, 41):
            d.set(x, 3, z, yellow)
    d.box(39, 3, 39, 39, 3, 40, "light_blue_stained_glass")
    d.box(40, 1, 38, 41, 1, 41, yellow)
    d.box(41, 1, 39, 41, 1, 40, "iron_block")
    d.box(40, 2, 38, 41, 2, 41, yellow)
    d.box(41, 2, 39, 41, 2, 40, "polished_blackstone")
    d.set(41, 2, 38, WHITE); d.set(41, 2, 41, WHITE)
    for x in (31, 40):                                               # Wheels
        for z, side in ((38, "north"), (41, "south")):
            dz = SIDES[side][1]
            d.set(x, 1, z, dark)
            d.set(x, 1, z + dz, f"stone_button[face=wall,facing={side}]")
    d.box(37, 2, 38, 37, 3, 38, "air")
    d.set(37, 1, 38, dark)
    d.set(37, 1, 37, slab("paving"))
    d.set(38, 3, 38, "red_concrete")                                 # The stop arm
    d.set(38, 2, 40, "polished_blackstone_stairs[facing=west,half=bottom]")
    for x in (30, 32, 34, 36):
        d.set(x, 2, 40, "dark_oak_stairs[facing=west,half=bottom]")
    d.set(33, 2, 40, "barrel[facing=up]"); d.set(35, 2, 40, "brown_wool")
    d.loot(30, 2, 39, "home", "east")


bus()
for z in (39, 40, 41):
    d.set(28, 0, z, "road")
for x in range(29, 42, 3):
    d.box(x, 0, 42, x + 1, 0, 42, "yellow_concrete")
d.set(35, 1, 36, "barrel[facing=up]"); d.set(36, 1, 35, "barrel[facing=south]"); d.set(35, 2, 36, "red_carpet"); d.set(39, 1, 36, "barrel[facing=up]")   # Left on the kerb
for x in (32, 33, 34):
    d.set(x, 1, 34, stairs("wood", "north"))

for x in (28,):
    for z in range(37, 43):
        d.set(x, 1, z, "wood_fence")

# ---------------------------------------------------------------- behind: the tree house

def tree_house():
    trunk = "wood_log"
    for cx, cy, cz, r in ((6, 12, 5, 4.4), (3.6, 10.5, 3.6, 3.0), (9.5, 11, 3.5, 3.1), (9, 10.6, 8, 2.8), (4, 11, 8, 2.8)):
        for x in range(0, 15):
            for y in range(7, 18):
                for z in range(0, 13):
                    far = math.dist((x, y * 1.15, z), (cx, cy * 1.15, cz)) + rnd.random() * 0.7
                    if far < r and d.get(x, y, z) is None and not (4 <= x <= 9 and 2 <= z <= 8 and y < 9):
                        d.set(x, y, z, "wood_leaves[persistent=true]")
    d.box(6, 1, 4, 7, 12, 5, trunk)
    for x, z, axis in ((5, 4, "x"), (8, 5, "x")):
        d.set(x, 4, z, f"wood_log[axis={axis}]")
    for x, z in ((5, 5), (8, 4), (6, 3), (7, 6)):
        d.set(x, 1, z, "wood_log[axis=y]")
    d.box(3, 5, 2, 9, 5, 8, "wood")
    d.box(6, 5, 4, 7, 5, 5, trunk)
    for x in range(4, 10):                                           # A hut of odd boards
        for z in range(2, 9):
            if x in (4, 9) or z in (2, 8):
                d.set(x, 6, z, ("wood", "birch_planks", "wood", "dark_oak_planks")[(x + z) % 4])
                d.set(x, 7, z, ("birch_planks", "wood", "wood")[(x + z) % 3])
    d.set(4, 7, 5, "air"); d.set(9, 7, 5, "air"); d.set(6, 7, 2, "air"); d.set(7, 7, 2, "air")
    d.box(4, 6, 7, 4, 7, 7, "air")
    for i, y in enumerate((8, 9, 10)):
        for z in range(1, 10):
            d.set(3 + i, y, z, stairs("wood", "east")); d.set(10 - i, y, z, stairs("wood", "west"))
            if z in (2, 8) and i < 2:
                d.box(4 + i, y, z, 9 - i, y, z, "wood")
    d.box(6, 6, 4, 7, 12, 5, trunk)
    d.box(3, 6, 2, 3, 6, 6, "wood_fence")
    d.box(3, 6, 2, 3, 6, 2, "wood_fence")
    d.set(5, 5, 7, "air")
    d.box(5, 1, 7, 5, 5, 7, "ladder[facing=west]")
    d.box(6, 1, 7, 6, 4, 7, "wood_log[axis=y]")
    d.loot(8, 6, 3, "tools", "south"); d.set(8, 6, 7, "red_wool"); d.set(5, 6, 3, "barrel[facing=up]"); d.set(5, 7, 3, "yellow_candle[candles=2,lit=false]")
    # The bridge to the fire escape
    d.box(2, 5, 7, 3, 5, 8, "wood")
    for z in range(9, 14):
        d.set(2, 5, z, slab("wood", top=z in (9, 13)))
        for x in (1, 3):
            d.set(x, 5, z, "wood_fence"); d.set(x, 6, z, "wood_fence") if z in (9, 13) else None
    d.box(1, 5, 7, 1, 6, 8, "wood_fence"); d.clear(2, 6, 6, 2, 6, 6)
    d.set(3, 6, 8, "wood_fence"); d.clear(2, 5, 6, 2, 5, 6)
    d.set(2, 4, 8, "wood_fence"); d.set(2, 3, 8, "wood_fence"); d.box(2, 1, 8, 2, 2, 8, "wood_fence")


tree_house()
d.clear(1, 6, 14, 2, 8, 15)

# ---------------------------------------------------------------- behind: garden, swings, sand

d.box(12, 0, 1, 23, 0, 8, "grass")
for z, crop in ((2, "wheat[age=7]"), (4, "carrots[age=7]"), (6, "beetroots[age=3]")):
    for x in range(12, 17):
        d.set(x, 0, z, "farmland[moisture=7]")
        d.set(x, 1, z, crop if (x + z) % 5 else None)
for z in (1, 3, 5, 7):
    d.box(12, 0, z, 17, 0, z, "coarse_dirt")
d.set(14, 1, 5, "wood_fence"); d.set(14, 2, 5, "hay_block[axis=y]"); d.set(14, 3, 5, "carved_pumpkin[facing=south]")   # The scarecrow wears a tie
d.set(13, 2, 5, "wood_fence"); d.set(15, 2, 5, "wood_fence"); d.set(14, 2, 6, "red_wall_banner[facing=south]")
# A glasshouse as small as its gardeners
d.box(18, 0, 1, 22, 0, 6, "paving_2")
for x in range(18, 23):
    for z in range(1, 7):
        if x in (18, 22) or z in (1, 6):
            corner = x in (18, 22) and z in (1, 6)
            d.set(x, 1, z, "wall")
            d.set(x, 2, z, log("wood_beam") if corner else "glass"); d.set(x, 3, z, log("wood_beam") if corner else "glass")
for z in range(1, 7):
    rib = z in (1, 6)
    for i, y in ((0, 4), (1, 5)):
        for x in (18 + i, 22 - i):
            d.set(x, y, z, stairs("wood", "east" if x < 20 else "west") if rib else "glass")
    d.set(20, 5, z, "wood" if rib else "glass"); d.set(20, 4, z, "glass") if rib else None
    if rib:
        d.set(19, 4, z, "glass"); d.set(21, 4, z, "glass")
d.box(20, 1, 6, 20, 2, 6, "air"); d.set(20, 3, 6, "glass")
for z in (2, 3, 4, 5):
    d.set(19, 1, z, "wood_slab[type=top]" if z % 2 else "composter[level=7]"); d.set(21, 1, z, "wood_slab[type=top]")
    d.set(21, 2, z, ("potted_red_tulip", "potted_cactus", "potted_azalea_bush", "potted_blue_orchid")[z - 2])
    if z % 2:
        d.set(19, 2, z, "potted_fern")
# The capsule, not to be opened for a hundred years
d.loot(20, 0, 9, "treasure", "south")
d.set(20, 1, 9, trap("wood", "south"))
for x, z, flower in ((19, 9, "poppy"), (21, 9, "cornflower"), (20, 8, "oxeye_daisy")):
    d.set(x, 0, z, "grass"); d.set(x, 1, z, flower)
d.set(19, 0, 8, "grass"); d.set(21, 0, 8, "grass"); d.set(19, 1, 8, "allium"); d.set(21, 1, 8, "allium")

# Swings and a sandpit with a castle in it
d.box(28, 0, 1, 41, 0, 5, "grass")
for x in (29, 33):
    for z in (2, 4):
        d.box(x, 1, z, x, 2, z, "wood_fence")
    d.box(x, 3, 2, x, 3, 4, "wood_fence"); d.set(x, 4, 3, log("wood_beam", "x"))
d.box(29, 4, 3, 33, 4, 3, log("wood_beam", "x"))
for x, y in ((30, 1), (32, 2)):
    d.box(x, y + 1, 3, x, 3, 3, "iron_chain[axis=y]"); d.set(x, y, 3, slab("wood", top=True))
d.box(36, 0, 1, 41, 0, 5, "sand")
for x in range(36, 42):
    for z in (1, 5):
        d.set(x, 1, z, slab("wood"))
for z in range(2, 5):
    d.set(36, 1, z, slab("wood")); d.set(41, 1, z, slab("wood"))
d.box(38, 1, 2, 39, 1, 3, "sandstone_wall"); d.set(38, 1, 2, "sandstone"); d.set(38, 2, 2, "sandstone_wall"); d.set(39, 2, 3, "sandstone_wall"); d.set(38, 3, 2, "red_candle[candles=1,lit=false]")
# Bicycles were left here, and bins
for x in (28, 30):
    d.set(x, 1, 7, "iron_bars")
d.box(27, 1, 7, 33, 1, 7, "iron_bars"); d.box(28, 1, 6, 28, 1, 6, trap("iron", "east", open=True)); d.set(31, 1, 6, trap("iron", "east", open=True))
d.set(24, 1, 10, "composter[level=6]"); d.set(23, 1, 10, "composter[level=2]")

d.save()
