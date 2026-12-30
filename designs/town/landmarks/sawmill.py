"""A country sawmill, laid out the way the wood travels.

A log comes in on the truck, the A-frame lifts it into the pond, the chute drags it up into the open saw hall, the
carriage pushes it past the great blade, and the planks go east to dry. Sawdust falls into the pit below the saw, is blown
out behind, and a conveyor feeds it to the burner, the iron cone that can be seen from the highway. Nobody has lit it for
a long time, which is why somebody moved in. The foreman's hut stands by the gate.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("sawmill", "Sawmill", world="town")
S = d.size
rnd = d.random
DECK = 2                       # floor of the saw hall
HX1, HX2, HZ1, HZ2 = 12, 36, 17, 29
BX, BY, BZ = 21, 5, 23         # middle of the blade
CX, CZ = 40, 7                 # middle of the burner


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def half(x, h, z, material):
    """A slab whose top is `h` halves above the bottom of layer 0."""
    d.set(x, (h - 1) // 2, z, slab(material, top=h % 2 == 0))


def patch(cx, cz, rx, rz, block, chance=1.0):
    """A ragged oval of ground."""
    for x in range(S):
        for z in range(S):
            r = math.hypot((x - cx) / rx, (z - cz) / rz)
            if r < 0.8 + rnd.random() * 0.3 and rnd.random() < chance:
                d.set(x, 0, z, block)


# ---------------------------------------------------------------- the ground

d.box(0, 0, 0, S - 1, 0, S - 1, "grass")
patch(26, 25, 19, 17, "coarse_dirt")
patch(23, 7, 15, 6, "coarse_dirt")
patch(41, 25, 7, 11, "coarse_dirt")
patch(10, 35, 10, 7, "coarse_dirt")
patch(24, 35, 10, 5, "gravel")
patch(38, 7, 8, 8, "gravel")
for z in range(31, S):                                    # the drive, with two worn ruts
    for x in range(20, 29):
        edge = x in (20, 28)
        if not edge or rnd.random() < 0.6:
            d.set(x, 0, z, "dirt_path" if x in (22, 26) else "gravel" if rnd.random() < 0.8 else "coarse_dirt")
d.box(21, 0, 46, 27, 0, 47, "paving")
for x in range(3, 23):                                    # where the truck turns in
    for z in (32, 34):
        d.set(x, 0, z, "dirt_path")

# ---------------------------------------------------------------- the pond

pond = set()
for x in range(1, 11):
    for z in range(9, 27):
        r = math.hypot((x - 5.5) / 5.0, (z - 17.5) / 9.2)
        if r < 0.98:
            pond.add((x, z))
for x, z in pond:
    d.set(x, 0, z, "water"), d.set(x, -1, z, "water"), d.set(x, -2, z, "clay" if rnd.random() < 0.3 else "gravel")
    d.set(x, -3, z, "coarse_dirt")


def lying(x1, x2, y, z):
    d.box(x1, y, z, x2, y, z, log("wood_log", "x"))


for x1, x2, z in ((3, 8, 12), (2, 7, 13), (4, 9, 15), (2, 6, 18), (3, 8, 21), (4, 8, 22), (3, 6, 25)):
    for x in range(x1, x2 + 1):
        if (x, z) in pond:
            d.set(x, 0, z, log("wood_log", "x"))
for x, z in ((1, 27), (11, 12), (2, 9), (0, 18), (10, 9)):
    d.set(x, 1, z, "bush" if (x + z) % 2 else "fern")

# the chute: a trough on trestles, from the water up into the hall
for i, x in enumerate(range(7, 13)):
    h = 2 + i                                             # halves
    half(x, h, 19, "wood"), half(x, h, 20, "wood")
    for z in (18, 21):
        d.set(x, h // 2, z, "wood_fence")
        if h // 2 > 1:
            d.set(x, h // 2 - 1, z, "wood_fence")
        if (x, z) in pond:
            d.set(x, 0, z, "wood_log")
for x in range(8, 12):                                    # one log on its way up
    d.set(x, (x - 4) // 2 + 0, 19, log("wood_log", "x"))

# ---------------------------------------------------------------- the saw hall: the deck

for x in range(HX1, HX2 + 1):
    for z in range(HZ1, HZ2 + 1):
        d.set(x, DECK, z, "floor")
d.box(HX1, DECK, HZ2, HX2, DECK, HZ2, log("wood_beam", "x"))
d.box(HX1, DECK, HZ1, HX1, DECK, HZ2, log("wood_beam", "z"))
d.box(HX2, DECK, HZ1, HX2, DECK, HZ2, log("wood_beam", "z"))
for x in range(HX1, HX2 + 1):                              # open boards below, on stone feet
    d.set(x, 1, HZ2, "foundation" if (x - HX1) % 3 == 0 else trap("south", "bottom", True))
for z in range(HZ1, HZ2):
    for x, side in ((HX1, "west"), (HX2, "east")):
        d.set(x, 1, z, "foundation" if (z - HZ1) % 3 == 0 else trap(side, "bottom", True))

# the pit below the saw
PX1, PX2, PZ1, PZ2 = 17, 28, 20, 26
d.box(PX1 - 1, -3, PZ1 - 1, PX2 + 1, 1, PZ2 + 1, "cobbles")
d.dig(PX1, -1, PZ1, PX2, 0, PZ2)
d.clear(PX1, 1, PZ1, PX2, 1, PZ2)
d.box(PX1, -2, PZ1, PX2, -2, PZ2, lambda x, y, z: "sand" if math.hypot(x - 21, (z - 23) * 1.3) < 5 else "cobbles")

# posts, plates and trusses
POSTS = (12, 18, 24, 30, 36)
for x in POSTS:
    for z in (HZ1, HZ2):
        d.box(x, DECK + 1, z, x, 9, z, "wood_log")
        inward = "north" if z == HZ2 else "south"
        d.set(x, 8, z + (-1 if z == HZ2 else 1), stairs("wood", "south" if z == HZ2 else "north", top=True))
    d.box(x, 9, HZ1 + 1, x, 9, HZ2 - 1, log("wood_beam", "z"))
    d.box(x, 10, BZ, x, 12, BZ, "wood_beam")
    for i in (1, 2):
        d.set(x, 9 + i, BZ - 5 + i, stairs("wood", "south")), d.set(x, 9 + i, BZ + 5 - i, stairs("wood", "north"))
for z in (HZ1, HZ2):
    d.box(HX1 + 1, 9, z, HX2 - 1, 9, z, lambda x, y, z: None if x in POSTS else log("wood_beam", "x"))
    for a in POSTS[:-1]:
        d.set(a + 1, 8, z, stairs("wood", "west", top=True))
        d.set(a + 5, 8, z, stairs("wood", "east", top=True))

# the roof: long and shallow, with a raised strip along the ridge that lets the steam out
for x in range(HX1 - 1, HX2 + 2):
    for z in range(HZ1 - 1, HZ2 + 2):
        i = min(z - (HZ1 - 1), HZ2 + 1 - z)
        if 14 <= x <= 34 and abs(z - BZ) < 2:
            continue
        half(x, 21 + i, z, "roof")
for x in range(13, 36):
    for z in range(20, 27):
        half(x, 29 + 3 - abs(z - BZ), z, "roof")
for x in range(14, 35):
    for z in (21, 25):
        d.set(x, 13, z, "wood" if (x - 14) % 4 == 0 else trap("north" if z == 21 else "south", "bottom", True))
for x in (14, 34):
    d.box(x, 13, 22, x, 14, 24, "wood")
# boarded gable ends with a round opening
for x in (HX1, HX2):
    for z in range(HZ1, HZ2 + 1):
        i = min(z - (HZ1 - 1), HZ2 + 1 - z)
        for y in range(10, (20 + i) // 2):
            if not (abs(z - BZ) <= 1 and y == 11):
                d.set(x, y, z, "accent" if y == 10 else "wood")
    d.box(x, 9, HZ1 + 1, x, 9, HZ2 - 1, log("wood_beam", "z"))

# north side boarded up, with openings high up
for x in range(HX1 + 1, HX2):
    if x not in POSTS:
        for y in range(DECK + 1, 9):
            if d.get(x, y, HZ1) is None:
                d.set(x, y, HZ1, "wall")
        d.set(x, 1, HZ1, "foundation")
for x in POSTS:
    d.set(x, 1, HZ1, "foundation")
# railings on the open side, except at the steps
for x in range(HX1 + 1, HX2):
    if x not in POSTS and not 25 <= x <= 29:
        d.set(x, DECK + 1, HZ2, "wood_fence")
for z in list(range(HZ1 + 5, HZ2)):
    if z not in (23, 24, 25, 26, 27):
        d.set(HX1, DECK + 1, z, "wood_fence")
for z in range(HZ1 + 1, 22):
    d.set(HX2, DECK + 1, z, "wood_fence")
d.flight(25, 1, 31, "north", 2, width=5)
d.flight(38, 1, 28, "west", 2, width=2)                     # east end, towards the drying yard
d.flight(38, 1, 23, "west", 2, width=2)

# ---------------------------------------------------------------- the blade, its drive and the carriage

d.clear(BX - 3, DECK, BZ, BX + 3, DECK, BZ)                   # slot in the deck
R = 4.3
for dx in range(-4, 5):
    for dy in range(-4, 5):
        r = math.hypot(dx, dy)
        if r <= R:
            block = "iron_block" if r > 3.0 else "light_gray_concrete"
            if r < 1.2:
                block = "polished_blackstone"
            d.set(BX + dx, BY + dy, BZ, block)
# teeth: every notch of the circle gets a hooked one
for dx, dy, face, top in ((-2, 4, "east", False), (2, 4, "west", False), (-4, 2, "east", False), (4, 2, "west", False),
                          (-2, -4, "east", True), (2, -4, "west", True), (-4, -2, "east", True), (4, -2, "west", True)):
    d.set(BX + dx, BY + dy, BZ, stairs("polished_andesite", face, top))
for z in (20, 21, 22):
    d.set(BX, BY, z, "polished_blackstone" if z == 22 else "polished_basalt[axis=z]")


def wheel(cx, cy, z, r, rim, hub="polished_blackstone"):
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            q = math.hypot(dx, dy)
            if q <= r + 0.3:
                d.set(cx + dx, cy + dy, z, hub if q < 0.5 else rim if q > r - 0.8 else "iron_bars" if dx * dy else rim)


wheel(BX, BY, 19, 1.2, "polished_andesite")
wheel(30, BY, 19, 2.2, "polished_andesite")
for x in range(BX + 1, 29):                                # the belt
    d.set(x, BY + 1, 19, slab("blackstone")), d.set(x, BY - 1, 19, slab("blackstone", top=True))
d.box(30, BY, 14, 30, BY, 18, "polished_basalt[axis=z]")

# rails and carriage with a great log, sawn flat on the side of the blade
for x in range(HX1 + 1, 25):
    for z in (24, 26):
        d.set(x, DECK, z, "polished_blackstone")
d.box(12, DECK + 1, 24, 18, DECK + 1, 26, slab("spruce", top=True))
for x in (12, 15, 18):
    d.set(x, DECK + 1, 24, "stripped_spruce_log[axis=x]"), d.set(x, DECK + 1, 26, "stripped_spruce_log[axis=x]")
for x in range(10, 19):
    for y in (4, 5, 6):
        for z in (24, 25, 26):
            if not (y == 6 and z == 26):
                d.set(x, y, z, log("wood_beam" if z == 24 else "wood_log", "x"))
for x in (13, 17):                                        # the dogs that hold it
    d.set(x, 6, 26, "iron_bars"), d.set(x, 7, 26, "iron_bars"), d.set(x, 7, 25, "iron_bars")
# the sawyer's lever stand
d.set(20, DECK + 1, 28, "spruce_planks"), d.set(20, DECK + 2, 28, "lever[face=floor,facing=south]")
d.set(19, DECK + 1, 28, "spruce_planks"), d.set(19, DECK + 2, 28, "lever[face=floor,facing=south]")

# run-out table with fresh boards, and the small edging saw
for x in range(26, 34):
    d.set(x, DECK + 1, 25, "spruce_fence" if x % 3 == 2 else None)
    d.set(x, DECK + 1, 26, "spruce_fence" if x % 3 == 2 else None)
    d.set(x, DECK + 2, 25, slab("birch")), d.set(x, DECK + 2, 26, slab("birch"))
d.set(29, DECK + 3, 25, "stonecutter[facing=north]")
d.box(31, DECK + 3, 26, 33, DECK + 3, 26, slab("birch"))
# finished boards by the north wall, offcuts, sawdust
for y in (3, 4):
    d.box(33, y, 20, 35, y, 20, slab("birch"))
    d.box(33, y, 21, 35, y, 21, slab("birch", top=(y == 3)))
d.set(14, 3, 18, "barrel[facing=up]"), d.set(13, 3, 18, "barrel[facing=up]"), d.set(13, 4, 18, "barrel[facing=east]")
d.set(19, 3, 18, "composter[level=6]")
d.set(23, 3, 22, slab("smooth_sandstone")), d.set(24, 3, 23, slab("smooth_sandstone"))
for x in (18, 30):                                         # lamps under the trusses
    d.set(x, 8, 21, "iron_chain[axis=y]"), d.set(x, 7, 21, "redstone_lamp")

# down to the pit
d.clear(25, DECK, 21, 28, DECK, 21)
d.flight(25, -1, 21, "east", 4, under="cobbles")
d.dig(25, 0, 21, 25, 0, 21)                                  # the flight opened this, but undrawn means earth down here
for x in range(24, 28):
    d.set(x, DECK + 1, 22, "spruce_fence")
for x in range(25, 29):
    d.set(x, DECK + 1, 20, "spruce_fence")
d.set(24, DECK + 1, 21, "spruce_fence")
for x, z, y in ((20, 23, -1), (21, 24, -1), (20, 24, -1), (22, 24, -1), (21, 25, -1), (19, 24, -1), (20, 25, -1), (20, 24, 0), (21, 24, 0), (21, 22, -1), (22, 25, -1)):
    if d.get(x, y, z) in (None, "air"):
        d.set(x, y, z, "sand")
d.loot(28, -1, 26, "tools", "west")                         # someone's stash beneath the floor
d.set(27, -1, 26, "gray_wool"), d.set(28, -1, 25, "barrel[facing=up]")
d.set(17, -1, 20, "cobweb"), d.set(17, 1, 26, "cobweb")
d.box(17, -1, 21, 17, 0, 21, "polished_andesite")            # mouth of the blower
d.set(17, 0, 21, "iron_bars")

# ---------------------------------------------------------------- the lean-to behind: filing room and engine room

LX1, LX2, LZ1, LZ2 = 14, 34, 11, 16
d.box(LX1, 1, LZ1, LX2, 1, LZ2, "foundation")
d.box(LX1, 2, LZ1, LX2, 2, LZ2, "polished_andesite")
d.box(LX1 + 1, 2, LZ1 + 1, 19, 2, LZ2, "floor")
d.box(LX1, 2, LZ1, LX2, 6, LZ1, "wall")
for x in (LX1, 20, LX2):
    for z in range(LZ1 + 1, LZ2 + 1):
        i = z - 10
        d.box(x, 2 if x != 20 else 3, z, x, (13 + i - 1) // 2 - 1, z, "wall")
for x in range(LX1 - 1, LX2 + 2):
    for z in range(10, 17):
        half(x, 13 + z - 10, z, "roof")
for x in range(LX1, LX2 + 1):
    d.set(x, 6, LZ1, "roof")
for x in (LX1, 20, 27, LX2):                                # buttresses on the back
    d.box(x, 1, 10, x, 4, 10, "accent"), d.set(x, 5, 10, stairs("trim", "south"))
for x in (17, 24):                                          # doors to the hall
    d.door(x, 3, 17, "north", open=(x == 24))


def pane_window(x1, x2, y1, y2, z):
    d.box(x1, y1, z, x2, y2, z, "glass_pane")
    for x in range(x1, x2 + 1):
        d.set(x, y1 - 1, z - 1, slab("trim", top=True))
        d.set(x, y2 + 1, z - 1, slab("trim"))


pane_window(16, 18, 4, 5, LZ1)
pane_window(29, 31, 4, 5, LZ1)
# filing room: blades on the wall, stones and vices along the window
for x in range(15, 20):
    d.set(x, 3, 12, "smithing_table" if x == 16 else "spruce_planks")
d.set(17, 4, 12, "grindstone[face=floor,facing=south]"), d.set(19, 4, 12, "stonecutter[facing=west]"), d.set(15, 4, 12, "white_candle[candles=2]")
d.set(15, 3, 14, "grindstone[face=floor,facing=east]")
d.set(15, 5, 15, "iron_trapdoor[facing=east,open=true,half=bottom]"), d.set(15, 5, 14, "iron_trapdoor[facing=east,open=true,half=bottom]")
d.set(15, 6, 14, "iron_trapdoor[facing=east,open=true,half=bottom]")
d.set(19, 3, 15, "anvil[facing=north]"), d.loot(19, 3, 14, "tools", "west")
d.set(19, 3, 16, "cauldron"), d.set(17, 3, 14, "gray_carpet"), d.set(17, 3, 15, "gray_carpet")
# engine room: boiler, engine and flywheel shaft
for x in range(21, 26):
    for y in range(3, 6):
        for z in range(12, 15):
            corner = y != 4 and z != 13
            d.set(x, y, z, "waxed_weathered_cut_copper" if not corner else stairs("waxed_weathered_cut_copper", "south" if z == 12 else "north", top=(y == 3)))
d.box(25, 3, 12, 25, 5, 14, "polished_blackstone_bricks")
d.set(25, 4, 13, "blast_furnace[facing=east]"), d.set(25, 3, 13, "furnace[facing=east]")
d.set(23, 6, 13, "lightning_rod[facing=up]"), d.set(22, 6, 13, "polished_basalt[axis=y]")
d.set(27, 3, 12, "coal_block"), d.set(28, 3, 12, "coal_block"), d.set(27, 4, 12, slab("blackstone")), d.set(28, 3, 13, slab("blackstone"))
wheel(30, BY, 15, 2.2, "polished_andesite")
d.box(31, 3, 13, 33, 3, 14, "polished_blackstone"), d.box(31, 4, 13, 33, 4, 13, "waxed_weathered_cut_copper"), d.set(31, 4, 14, "polished_andesite")
d.set(33, 5, 13, "lever[face=floor,facing=west]"), d.set(30, 5, 14, "polished_basalt[axis=z]")
d.door(LX2, 3, 15 + 1, "west", open=True)
d.flight(LX2 + 2, 1, 16, "west", 2, width=1)
# the stack
for y in range(1, 24):
    r = 1
    for x in range(22, 25):
        for z in range(8, 11):
            if y > 4 and (x, z) == (23, 9):
                continue
            d.set(x, y, z, "foundation" if y <= 2 else "accent" if y in (9, 15, 21) else "wall")
for x in range(22, 25):
    for z in range(8, 11):
        if (x, z) != (23, 9):
            d.set(x, 24, z, slab("trim"))
for x, z, f in ((21, 9, "east"), (25, 9, "west"), (23, 7, "south")):
    d.set(x, 1, z, stairs("trim", f))

# ---------------------------------------------------------------- sawdust: blower pipe, cone, conveyor

d.box(17, 3, 10, 17, 3, 10, "polished_andesite")
d.set(17, 3, 9, "polished_andesite"), d.set(17, 3, 8, "polished_andesite")
for x in range(9, 24):
    for z in range(1, 11):
        r = math.hypot(x - 16.3, (z - 5.5) * 1.05)
        for y in range(1, 5):
            if r < 5.2 - y * 1.15 and d.get(x, y, z) is None:
                d.set(x, y, z, "sand")
for i in range(17):
    x = 20 + i
    h = 3 + i                                              # its top, in halves
    y = (h - 1) // 2
    half(x, h, 6, "smooth_sandstone" if i % 5 else "wood")
    half(x, h, 7, "wood")
    d.set(x, y, 5, "wood_fence"), d.set(x, y + 1, 5, "wood_fence")
    if i % 4 == 3 and x < 34:
        for z in (5, 7):
            for yy in range(1, y):
                d.set(x, yy, z, "wood_log" if z == 7 else "wood_fence")
        d.set(x, y - 1, 6, log("wood_beam", "z")) if y > 2 else None

# ---------------------------------------------------------------- the burner


TOP = 19


def cone(y):
    return 6.7 - 3.6 * (y - 1) / (TOP - 1)


def rust(x, y, z):
    """Sheets in tall strips, the older ones greener."""
    strip = round(math.degrees(math.atan2(z - CZ, x - CX)) / 22.5)
    if y % 6 == 1:
        return "accent"
    return "waxed_weathered_cut_copper" if (strip * 5 + y // 6 * 3) % 7 == 0 else "waxed_exposed_copper" if (strip + y // 6) % 3 else "waxed_exposed_cut_copper"


for y in range(1, TOP + 1):
    r = cone(y)
    for x in range(CX - 7, CX + 8):
        for z in range(CZ - 7, CZ + 8):
            q = math.hypot(x - CX, z - CZ)
            if r - 1.15 < q <= r + 0.05:
                d.set(x, y, z, "foundation" if y == 1 else rust)
for y, r in ((TOP + 1, 3.7), (TOP + 2, 3.7), (TOP + 3, 3.0), (TOP + 4, 1.8)):    # spark screen
    for x in range(CX - 4, CX + 5):
        for z in range(CZ - 4, CZ + 5):
            q = math.hypot(x - CX, z - CZ)
            if q <= r and (q > r - 1.15 or y == TOP + 4):
                d.set(x, y, z, "iron_bars")
d.clear(CX - 1, 1, CZ + 5, CX + 1, 3, CZ + 7)                 # the fire door, facing the yard
for x in (CX - 2, CX + 2):
    d.box(x, 1, CZ + 6, x, 3, CZ + 6, "foundation")
d.box(CX - 2, 4, CZ + 6, CX + 2, 4, CZ + 6, "foundation")
d.box(CX - 4, 9, 6, CX - 3, 11, 7, "air")                     # where the conveyor drops its load
d.box(37, 9, 6, 37, 9, 7, slab("wood"))
d.cylinder(CX, 0, CZ, 5.6, 0, lambda x, y, z: "gray_concrete" if rnd.random() < 0.6 else "light_gray_concrete" if rnd.random() < 0.5 else "coarse_dirt")

# somebody's home inside
d.cylinder(CX - 1, 0, CZ, 2.2, 0, "spruce_planks")
d.bed(37, 1, 4, "north", "red"), d.set(36, 1, 4, "barrel[facing=up]"), d.set(36, 2, 4, "candle[candles=2]")
d.set(39, 1, 7, "campfire[lit=false]"), d.set(41, 1, 7, stairs("spruce", "east")), d.set(37, 1, 7, "red_carpet"), d.set(38, 1, 6, "red_carpet"), d.set(38, 1, 7, "red_carpet")
d.set(38, 1, 8, "red_carpet"), d.set(37, 1, 6, "red_carpet")
d.box(42, 1, 3, 43, 2, 3, "bookshelf"), d.set(41, 1, 2, "crafting_table"), d.set(40, 1, 2, "smoker[facing=south]")
d.loot(44, 1, 5, "home", "west"), d.set(44, 1, 6, "barrel[facing=west]"), d.set(44, 2, 6, "potted_red_tulip"), d.set(44, 1, 9, "cauldron")
for x in range(36, 45):                                      # washing line between two pegs
    if d.get(x, 4, 10) is None and math.hypot(x - CX, 10 - CZ) < cone(4) - 1:
        d.set(x, 4, 10, "iron_chain[axis=x]")
d.set(37, 3, 10, "red_wool"), d.set(38, 3, 10, "red_wool"), d.set(43, 3, 10, "light_blue_wool")

# ---------------------------------------------------------------- drying stacks


def stack(x, z, w, l, h, roof=True, wood="wood"):
    """Boards in the wind: every course is a slab, so that there is air in between."""
    for i in range(0, l, 2):
        d.box(x, 1, z + i, x + w - 1, 1, z + i, log("wood_beam", "x"))
    for y in range(2, h + 1):
        for a in range(w):
            for b in range(l):
                if y == h and b >= l - 1 and rnd.random() < 0.6:
                    continue
                d.set(x + a, y, z + b, slab(wood))
    if roof:
        for a in range(-1, w + 1):
            for b in range(-1, l + 1):
                if 0 <= x + a < S:
                    half(x + a, 2 * h + 4 + (a + 1) // 2, z + b, "roof")
        for a in (0, w - 1):
            for b in (0, l - 1):
                d.set(x + a, h + 1, z + b, "wood_fence")


stack(39, 17, 3, 5, 4)
stack(44, 16, 3, 6, 5, wood="birch")
stack(39, 24, 3, 4, 2, roof=False, wood="birch")
stack(39, 30, 3, 4, 4, roof=False)
stack(44, 31, 3, 4, 3, roof=False)
# one that is not what it seems: a room walled with boards
for y in range(1, 6):
    for x in range(43, 48):
        for z in range(24, 30):
            if x in (43, 47) or z in (24, 29) or y == 5:
                d.set(x, y, z, slab("wood", top=False) if y < 5 else "wood")
for y in range(1, 5):
    for z in (24, 29):
        for x in (43, 47):
            d.set(x, y, z, "wood_log")
d.clear(43, 1, 26, 43, 2, 26)
d.box(43, 3, 26, 43, 3, 26, slab("wood", top=True))
d.box(44, 0, 25, 46, 0, 28, "floor")
d.set(44, 1, 28, "yellow_wool"), d.set(45, 1, 28, "light_blue_wool"), d.set(46, 1, 28, "barrel[facing=up]"), d.set(46, 2, 28, "cake[bites=5]")
d.set(46, 1, 25, "chiseled_bookshelf[facing=west]"), d.set(46, 2, 25, "carved_pumpkin[facing=west]")
d.set(45, 1, 26, "orange_carpet"), d.set(45, 1, 27, "orange_carpet"), d.set(44, 1, 27, "orange_carpet"), d.set(46, 1, 27, "orange_carpet")
d.loot(46, 1, 26, "treasure", "west")
for x, z in ((42, 24), (42, 28)):
    d.set(x, 1, z, "short_grass") if d.get(x, 0, z) == "grass" else None

# ---------------------------------------------------------------- the hoist and the truck

for x in (2, 13):                                          # two A-frames
    for i in range(13):
        dz = round(6 * (1 - i / 12))
        for z in (34 - dz, 34 + dz):
            d.set(x, 1 + i, z, "wood_log")
    d.box(x, 6, 31, x, 6, 37, lambda x, y, z: d.get(x, y, z) or log("wood_beam", "z"))
d.box(1, 14, 34, 14, 14, 34, log("wood_beam", "x"))
d.box(6, 15, 34, 9, 15, 34, "polished_blackstone")
for x in (6, 9):
    d.box(x, 9, 34, x, 13, 34, "iron_chain[axis=y]")
lying(4, 11, 8, 34)
d.set(13, 14, 34, "wood_log"), d.set(2, 14, 34, "wood_log")

TZ = 33                                                    # north side of the truck
RED = "red_concrete"
for x in (4, 5, 9, 10, 15, 18):
    for z in (TZ, TZ + 2):
        d.set(x, 1, z, "coal_block")
for x in range(3, 15):
    d.set(x, 1, TZ + 1, "polished_blackstone")
    for z in (TZ, TZ + 1, TZ + 2):
        d.set(x, 2, z, slab("polished_andesite"))
for x in range(3, 14):
    for z in range(3):
        d.set(x, 3, TZ + z, log("wood_log", "x"))
        if x > 3 and z < 3:
            d.set(x, 4, TZ + z, log("wood_log", "x")) if z != 0 else None
    if 5 <= x <= 12:
        d.set(x, 5, TZ + 1, log("wood_log", "x"))
for x in (5, 11):
    d.set(x, 4, TZ, "iron_bars"), d.set(x, 5, TZ, "iron_bars"), d.set(x, 5, TZ + 2, "iron_bars")
d.box(15, 1, TZ + 1, 19, 1, TZ + 1, "polished_blackstone")
d.box(15, 2, TZ, 19, 2, TZ + 2, RED)
d.box(15, 3, TZ, 16, 3, TZ + 2, RED), d.box(15, 4, TZ, 16, 4, TZ + 2, "black_stained_glass")
d.box(15, 4, TZ, 15, 4, TZ + 2, RED), d.box(15, 5, TZ, 16, 5, TZ + 2, "red_terracotta")
d.set(17, 1, TZ, "red_terracotta"), d.set(17, 1, TZ + 2, "red_terracotta"), d.set(16, 1, TZ, "red_terracotta"), d.set(16, 1, TZ + 2, "red_terracotta")
d.box(17, 3, TZ, 18, 3, TZ + 2, RED)
d.box(19, 2, TZ, 19, 2, TZ + 2, "iron_bars"), d.set(19, 1, TZ, "polished_andesite"), d.set(19, 1, TZ + 2, "polished_andesite")
d.set(14, 3, TZ, "polished_basalt[axis=y]"), d.set(14, 4, TZ, "polished_basalt[axis=y]"), d.set(14, 5, TZ, "polished_basalt[axis=y]"), d.set(14, 6, TZ, "iron_chain[axis=y]")
d.set(14, 3, TZ + 1, RED)

# ---------------------------------------------------------------- piles of logs


def pile(x1, x2, z, n):
    """A pyramid of logs, n wide at the bottom."""
    for y in range(n):
        for k in range(n - y):
            zz = z + k + (y // 2 if y % 2 == 0 else y // 2 + (k % 1))
            shift = rnd.randint(-1, 1)
            lying(max(0, x1 + shift), min(S - 1, x2 + shift), 1 + y, zz)


def end_pile(x, z1, z2, n, rows):
    """The same, but with the sawn ends towards the street."""
    for y in range(rows):
        for k in range(n - y):
            a = x + k + y // 2
            if y == rows - 1 and k % 3 == 1:
                continue
            d.box(a, 1 + y, z1 + rnd.randint(0, 1), a, 1 + y, z2 - rnd.randint(0, 1), log("wood_log", "z"))


pile(1, 8, 1, 6)
end_pile(2, 40, 45, 8, 4)
end_pile(12, 41, 45, 5, 2)
end_pile(31, 45, 46, 3, 1)
for x in (1, 10, 11, 17):
    d.box(x, 1, 44, x, 2 if x > 10 else 3, 44, "wood_fence")

# ---------------------------------------------------------------- the foreman's hut

FX1, FX2, FZ1, FZ2 = 35, 45, 36, 43
d.box(FX1, 0, FZ1, FX2, 0, FZ2, "foundation")
d.box(FX1, 1, FZ1, FX2, 1, FZ2, "foundation")
d.box(FX1 + 1, 1, FZ1 + 1, FX2 - 1, 1, FZ2 - 1, "floor")
d.walls(FX1, 2, FZ1, FX2, 5, FZ2, "wall")
for x in (FX1, FX2):
    for z in (FZ1, FZ2):
        d.box(x, 1, z, x, 5, z, "wood_log")
d.box(41, 2, FZ1 + 1, 41, 2, FZ2 - 1, "wood"), d.box(41, 3, FZ1 + 1, 41, 5, FZ2 - 1, "white_terracotta"), d.box(41, 6, FZ1 + 1, 41, 6, FZ2 - 1, log("wood_beam", "z"))
top = d.gable_roof(FX1 - 1, FZ1 - 1, FX2 + 1, FZ2 + 1, 6, ridge="x", gable="wood")
d.box(32, 1, 37, 34, 1, 42, "floor")                         # porch
d.flight(31, 1, 39, "east", 1, width=2)
for z in (37, 42):
    d.box(32, 2, z, 32, 4, z, "wood_fence")
d.set(32, 2, 38, "wood_fence"), d.set(32, 2, 41, "wood_fence"), d.set(33, 2, 42, "wood_fence"), d.set(33, 2, 37, "wood_fence")
for x, h in ((31, 10), (32, 11), (33, 11), (34, 12)):
    for z in range(36, 44):
        half(x, h, z, "roof")
d.door(FX1, 2, 39, "east", open=True)
d.set(34, 2, 41, stairs("spruce", "south")), d.set(33, 2, 41, "barrel[facing=up]"), d.set(33, 3, 41, "potted_dead_bush")
d.set(34, 2, 38, "decorated_pot")
for x1, x2, z, out in ((37, 39, FZ2, 1), (43, 43, FZ2, 1), (37, 39, FZ1, -1), (43, 43, FZ1, -1)):
    d.box(x1, 3, z, x2, 4, z, "glass_pane")
    for x in range(x1, x2 + 1):
        d.set(x, 2, z + out, trap("south" if out > 0 else "north", "top") if out > 0 else slab("wood", top=True))
    d.set(x1 - 1, 3, z + out, trap("south" if out > 0 else "north", "bottom", True)), d.set(x1 - 1, 4, z + out, trap("south" if out > 0 else "north", "bottom", True))
    d.set(x2 + 1, 3, z + out, trap("south" if out > 0 else "north", "bottom", True)), d.set(x2 + 1, 4, z + out, trap("south" if out > 0 else "north", "bottom", True))
for x in (37, 38, 39):
    d.set(x, 2, 44, trap("south", "top"))
d.box(FX2, 3, 39, FX2, 4, 40, "glass_pane")
# office
d.set(38, 2, 41, "spruce_planks"), d.set(39, 2, 41, "spruce_planks"), d.set(40, 2, 41, "spruce_planks")
d.set(39, 3, 41, "white_carpet"), d.set(40, 3, 41, "candle"), d.set(39, 2, 42, stairs("dark_oak", "south"))
d.box(37, 2, 39, 38, 2, 40, "cyan_carpet"), d.box(39, 2, 39, 39, 2, 40, "cyan_carpet")
d.box(36, 2, 37, 37, 2, 37, "bookshelf"), d.set(38, 2, 37, "barrel[facing=south]"), d.set(38, 3, 37, "potted_cactus")
d.set(40, 2, 37, "furnace[facing=south]"), d.box(40, 3, 37, 40, 11, 37, "wall")
d.set(40, 11, 37, "trim_wall")
d.loot(36, 2, 42, "office", "north"), d.set(40, 4, 40, "tripwire_hook[facing=west]"), d.set(40, 4, 39, "tripwire_hook[facing=west]")
# back room
d.door(41, 2, 38, "east")
d.bed(43, 2, 41, "east", "green"), d.set(44, 2, 42, "barrel[facing=up]"), d.set(44, 3, 42, "candle")
d.loot(44, 2, 37, "home", "west"), d.set(42, 2, 37, "crafting_table"), d.set(42, 2, 42, "cauldron"), d.set(43, 2, 39, "brown_carpet"), d.set(43, 2, 40, "brown_carpet")
# the dog's place, by the porch
d.box(33, 1, 33, 35, 1, 34, "wood"), d.clear(34, 1, 34, 34, 1, 34)
for z in (33, 34):
    d.set(33, 2, z, stairs("roof", "east")), d.set(34, 2, z, slab("roof")), d.set(35, 2, z, stairs("roof", "west"))
d.set(32, 1, 35, "flower_pot")

# ---------------------------------------------------------------- the gate with the sign, and a green edge

for x in (19, 29):
    d.box(x, 1, 45, x, 8, 45, "wood_log")
d.box(18, 9, 45, 30, 9, 45, log("wood_beam", "x"))
for x, s in ((20, "west"), (28, "east")):
    d.set(x, 8, 45, stairs("wood", s, top=True))
for dx in range(-3, 4):
    for dy in range(-3, 4):
        r = math.hypot(dx, dy)
        if r <= 3.2:
            d.set(24 + dx, 12 + dy, 45, "polished_blackstone" if r < 0.5 else "light_gray_concrete" if r < 2.3 else "iron_block")
for dx, dy, face, topp in ((-2, 3, "east", False), (2, 3, "west", False), (-3, 2, "east", False), (3, 2, "west", False), (-3, -2, "east", True), (3, -2, "west", True)):
    d.set(24 + dx, 12 + dy, 45, stairs("polished_andesite", face, topp))

d.tree(45, 1, 45, height=5)
for _ in range(260):
    x, z = rnd.randrange(S), rnd.randrange(S)
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and not (18 <= x <= 30 and z > 40):
        d.set(x, 1, z, rnd.choice(["short_grass", "short_grass", "short_grass", "fern", "bush", "oxeye_daisy"]))
d.save()
