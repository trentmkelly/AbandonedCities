"""The old port: a steamer in dry dock with her bow over the street, under a crane that spans everything.

  North    harbour master's tower | lifeboat house and slipway | the basin, a tug, a coal barge, the sea gate
  Middle   three warehouses | the dry dock and the ship | quay crane, containers | fishing harbour
  South    customs house | the dock head, with the main gate | the tavern under an upturned hull
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("docks", "Docks and cranes", entrance=45)

WHITE, PALE, GREY, BLACK = "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
RED, OXIDE = "red_concrete", "red_terracotta"
STEEL = "polished_deepslate"
LAMP = "redstone_lamp"
BARS = "iron_bars"
GLASS = "glass_pane"
CHAIN = "iron_chain[axis=y]"
CRANE = "red_concrete"
HULL = "blue_concrete"
PLASTER = "white_terracotta"


# ------------------------------------------------------------------------------------------------ Tools

def face(side, plane):
    """A pen for one façade: put(along, layer, out, block); out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def right(side, turns=1):
    return ORDER[(ORDER.index(side) + turns) % 4]


def checker(one, two, size=1):
    return lambda x, y, z: one if (x // size + z // size) % 2 else two


def window(side, plane, a1, a2, y1, y2, arch=False, sill=True, glass=GLASS):
    """A window in a stone frame that stands out from the wall."""
    put = face(side, plane)
    low, high = ends(side)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, glass)
        put(a, y2 + 1, 0, "trim")
        if sill:
            put(a, y1 - 1, 1, slab("trim", top=True))
    if arch and a2 > a1:
        put(a1, y2, 0, stairs("trim", low, top=True))
        put(a2, y2, 0, stairs("trim", high, top=True))


def pier(side, plane, a, y1, y2, block="accent", cap=True):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, block)
    if y1 <= 1:
        put(a, 1, 1, "foundation")
    if cap:
        put(a, y2 + 1, 1, slab("trim"))


def course(side, plane, a1, a2, y, block=None):
    dx, dz = SIDES[side]
    for a in range(a1, a2 + 1):
        at = (plane + dx, y, a) if dx else (a, y, plane + dz)
        if d.get(*at) is None:
            d.set(*at, block or slab("trim", top=True))


def cornice(side, plane, a1, a2, y):
    course(side, plane, a1, a2, y, stairs("trim", opposite(side), top=True))


def bench(x1, z1, x2, z2, facing, y=1, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def desk(x1, z1, x2, z2, y, facing="south", material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def lamppost(x, z, height=5):
    d.set(x, 1, z, "trim")
    d.box(x, 2, z, x, height, z, "trim_wall")
    d.set(x, height + 1, z, LAMP)
    d.set(x, height + 2, z, slab("trim"))


def bollard(x, z, y=1):
    d.set(x, y, z, "polished_blackstone_wall")


def stair(x, z, floors, main="north", floor="floor", cage=BARS, material="trim"):
    """A staircase with a turn on every half storey, in 5 x 7 blocks from x, z; the main landings lie on the `main` side."""
    def at(row):
        return z + row if main == "north" else z + 6 - row
    away = opposite(main)
    for level in floors:
        for row in range(0, 3):
            d.box(x, level, at(row), x + 4, level, at(row), floor)
    for level in floors[:-1]:
        for row in range(3, 7):
            d.clear(x, level + 5, at(row), x + 4, level + 5, at(row))
    for level in floors[:-1]:
        for i in range(3):
            for w in (0, 1):
                d.set(x + w, level + 1 + i, at(2 + i), stairs(material, away))
                if i:
                    d.set(x + w, level + i, at(2 + i), stairs(material, main, top=True))
        d.box(x, level + 3, at(5), x + 4, level + 3, at(6), slab(material, top=True) if cage is None else material)
        for i in range(2):
            for w in (3, 4):
                d.set(x + w, level + 4 + i, at(4 - i), stairs(material, main))
                d.set(x + w, level + 3 + i, at(4 - i), stairs(material, away, top=True))
        if cage:
            for row in (3, 4):
                d.box(x + 2, level + 1, at(row), x + 2, level + 5, at(row), cage)


# ------------------------------------------------------------------------------------------------ Ground and water

d.box(0, 0, 0, 95, 0, 95, "cobbles")
d.box(0, 0, 90, 95, 0, 95, "paving")
d.box(0, 0, 0, 1, 0, 95, "paving")
d.box(93, 0, 0, 95, 0, 95, "paving")


def basin(x1, z1, x2, z2):
    """Open water with a stone quay round it; the surface lies one step below the edge."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if x1 <= x <= x2 and z1 <= z <= z2:
                d.set(x, 0, z, "air")
                d.box(x, -4, z, x, -1, z, "water")
            elif d.get(x, -1, z) != "water" and 0 <= x <= 95 and 0 <= z <= 95:
                d.set(x, 0, z, "trim")
                d.box(x, -4, z, x, -1, z, "foundation")


basin(34, 5, 91, 19)
basin(73, 19, 91, 37)
d.box(73, 0, 19, 91, 0, 20, "air")
basin(50, 0, 60, 5)
d.box(50, 0, 4, 60, 0, 5, "air")

# The dry dock: steps on every side, and a round head to the south
DX, DZ1, DZ2 = 45, 24, 68


def in_dock(x, z, half):
    if z < DZ1:
        return False
    return abs(x - DX) <= half if z <= DZ2 else math.hypot(x - DX, z - DZ2) <= half + 0.4


for x in range(32, 59):
    for z in range(23, 82):
        if in_dock(x, z, 12) and not in_dock(x, z, 11):
            d.set(x, 0, z, "trim")
        for y, half in ((0, 11), (-1, 10), (-2, 9), (-3, 8)):
            if in_dock(x, z, half):
                d.set(x, y, z, "air")
            elif in_dock(x, z, half + 1) and y < 0:
                d.set(x, y, z, "trim" if y > -3 else "foundation")
        if in_dock(x, z, 8):
            d.set(x, -4, z, "foundation" if abs(x - DX) > 1 else "paving_2")
# The caisson that keeps the basin out of it
d.box(33, -4, 20, 57, 0, 23, lambda x, y, z: "foundation" if x in (33, 57) else STEEL)
d.box(34, -4, 21, 56, -1, 22, "stone")
d.box(34, 0, 20, 56, 0, 23, lambda x, y, z: "wood" if z in (21, 22) else STEEL)
for z in (20, 23):
    d.box(35, 1, z, 55, 1, z, "wood_fence")
    for x in (35, 40, 45, 50, 55):
        d.set(x, 1, z, STEEL)
for x in (39, 51):                                                  # Valve wheels
    d.set(x, 1, 21, "polished_blackstone_wall")
    d.set(x, 2, 21, "dark_oak_trapdoor[facing=north,half=bottom,open=false]")

# ------------------------------------------------------------------------------------------------ The ship

KEEL, TWEEN, DECK, UPPER = -2, 3, 7, 11                             # Layers of keel, lower deck, main deck, raised decks


def half_beam(y, z):
    """Half the width of the hull at this height, or -1 before the stem and behind the stern."""
    bow = 71 + 0.6 * (y - KEEL)
    if z > bow:
        return -1
    t = max(0, (z - bow + 21) / 21)
    fore = 1 - t ** (2.0 + 0.09 * (y - KEEL))
    if y >= 3:
        s = max(0, (34 - z) / 7.4)
    else:
        s = max(0, (45 - z) / 14.5)
    if s > 1:
        return -1
    aft = math.sqrt(1 - s * s) if y >= 3 else 1 - s ** 1.7
    bilge = {-2: 0.62, -1: 0.86, 0: 0.97}.get(y, 1)
    return 6.45 * bilge * fore * aft


def hull(x, y, z):
    if y < KEEL:
        return False
    w = half_beam(y, z)
    return w >= 0 and abs(x - DX) <= max(w, 0.3)


def sheer(z):
    """The top of the ship's side."""
    return UPPER + 1 if z >= 64 or z <= 34 else DECK + 1


def paint(x, y, z):
    """Her sides: half of the bottom is freshly painted, and the painters are still at work."""
    if y <= 1:
        fresh = z < 50 + 2 * math.sin(y * 2.1) if x < DX else z < 38 + math.sin(y * 3)
        return RED if fresh else OXIDE
    return WHITE if y == 2 else HULL


HOLE = lambda x, y, z: x > 48 and 53 <= z <= 59 and 0 <= y <= 3 and not (z in (53, 59) and y in (0, 3))
for z in range(24, 82):
    for y in range(KEEL, UPPER + 2):
        for x in range(DX - 8, DX + 9):
            if not hull(x, y, z):
                continue
            skin = any(not hull(x + a, y, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) or not hull(x, y - 1, z)
            if y > sheer(z):
                continue
            if skin:
                if HOLE(x, y, z):
                    d.set(x, y, z, STEEL if z % 2 else "air" if y <= 0 else None)
                else:
                    d.set(x, y, z, paint(x, y, z))
            elif y in (-1,):
                d.set(x, y, z, "wood")
            elif y == TWEEN and z <= 50 or y == DECK or y == UPPER and (z >= 64 or z <= 34):
                d.set(x, y, z, "wood")
            else:
                d.clear(x, y, z, x, y, z) if y > 0 else d.set(x, y, z, "air")
for z in range(24, 82):                                            # A white rail along the top of her side
    for x in range(DX - 8, DX + 9):
        y = sheer(z)
        if hull(x, y, z) and any(not hull(x + a, y, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            d.set(x, y + 1, z, slab("wood"))
for z in range(33, 71, 3):                                          # Keel blocks and shores
    d.box(DX - 1, -3, z, DX + 1, -3, z, log("wood_beam", "x"))
for z in range(36, 68, 6):
    for side in (-1, 1):
        x = DX + side * 7
        while abs(x - DX) <= 10:
            if not hull(x, 0, z) and not (side > 0 and 52 <= z <= 60):
                d.set(x, 0, z, log("wood_beam", "x"))
            x += side

# ---- What stands on her decks

def house(x1, z1, x2, z2, floor, windows):
    """A white deckhouse, three layers high; `windows` says where the panes go."""
    d.walls(x1, floor + 1, z1, x2, floor + 3, z2, WHITE)
    d.clear(x1 + 1, floor + 1, z1 + 1, x2 - 1, floor + 3, z2 - 1)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x in (x1, x2)) != (z in (z1, z2)) and windows(x, z):
                d.set(x, floor + 2, z, GLASS)


house(41, 45, 49, 56, DECK, lambda x, z: z % 3 == 1 if x in (41, 49) else x in (43, 45, 47))
for z in range(43, 59):                                            # The boat deck, carried on posts over the side decks
    for x in range(DX - 8, DX + 9):
        if hull(x, DECK, z):
            d.set(x, UPPER, z, "wood")
            if not hull(x - 1, DECK, z) or not hull(x + 1, DECK, z):
                d.set(x, UPPER, z, WHITE)
                if z % 3 == 1:
                    d.box(x, DECK + 2, z, x, UPPER - 1, z, BARS)
                if z > 51 or z < 44:
                    d.set(x, UPPER + 1, z, "wood_fence")
    if z in (43, 58):
        for x in range(DX - 6, DX + 7):
            if hull(x, DECK, z) and x not in (42, 48):
                d.set(x, UPPER, z, WHITE)
                d.set(x, UPPER + 1, z, "wood_fence")
house(41, 50, 49, 57, UPPER, lambda x, z: z != 53 if x in (41, 49) else z == 57)
d.box(40, UPPER + 4, 49, 50, UPPER + 4, 58, slab(WHITE))
d.box(41, UPPER + 4, 50, 49, UPPER + 4, 57, WHITE)
d.box(38, UPPER, 56, 40, UPPER, 58, "wood")
d.box(50, UPPER, 56, 52, UPPER, 58, "wood")
for x in (37, 53):                                                  # Bridge wings, out over the side
    d.box(x, UPPER, 55, x, UPPER, 58, WHITE)
    d.box(x, UPPER + 1, 55, x, UPPER + 1, 58, WHITE)
for x in (38, 39, 40, 50, 51, 52):
    d.set(x, UPPER + 1, 58, WHITE)
    d.set(x, UPPER, 58, WHITE)
d.set(37, UPPER + 2, 58, "green_concrete")
d.set(53, UPPER + 2, 58, RED)
FUNNEL = 47
for y in range(UPPER + 1, 27):                                      # The funnel leans a little aft
    lean = FUNNEL - (y - 12) * 0.1
    d.cylinder(DX, y, lean, 2.3, y, BLACK if y > 23 else WHITE if y in (20, 21) else "yellow_terracotta", inner=1.3)
d.cylinder(DX, 26, FUNNEL - 1.4, 2.8, 26, slab(BLACK), inner=1.3)
for x in (43, 47):                                                  # Ventilators with their mouths open
    for z in (44, 50):
        if z == 44:
            d.box(x, UPPER + 1, z, x, UPPER + 2, z, "yellow_terracotta")
            d.set(x, UPPER + 3, z, "yellow_terracotta")
            d.set(x, UPPER + 3, z - 1, stairs(RED, "south", top=True))


def lifeboat(x, y, z):
    """A boat of seven blocks along z, under its cover."""
    d.box(x, y, z + 1, x, y, z + 5, WHITE)
    d.box(x - 1, y + 1, z + 1, x + 1, y + 1, z + 5, WHITE)
    d.box(x, y + 1, z, x, y + 1, z + 6, WHITE)
    d.set(x, y, z, stairs(WHITE, "south", top=True))
    d.set(x, y, z + 6, stairs(WHITE, "north", top=True))
    d.box(x, y + 1, z + 1, x, y + 1, z + 5, "orange_wool")
    d.box(x - 1, y + 2, z + 1, x + 1, y + 2, z + 5, slab("orange_wool"))


for x, out in ((40, -1), (50, 1)):
    lifeboat(x, UPPER + 2, 43)
    for z in (44, 48):
        d.set(x - out, UPPER + 1, z, "wood_fence")
        d.set(x, UPPER + 1, z, "wood_fence")

# Masts, a crow's nest, derricks
def mast(z, foot, top, nest=None):
    d.box(DX, foot, z, DX, top, z, "wood_log")
    d.box(DX, top + 1, z, DX, top + 3, z, "wood_fence")
    if nest:
        d.box(DX, foot, z + 1, DX, nest, z + 1, "ladder[facing=south]")
        for x in range(DX - 2, DX + 3):
            for b in range(z - 1, z + 4):
                ring = max(abs(x - DX), abs(b - z - 1))
                if (x, b) in ((DX, z), (DX, z + 1)) or abs(x - DX) == 2 and abs(b - z - 1) == 2:
                    continue
                d.set(x, nest, b, "wood" if ring < 2 else slab("wood", top=True))
                if ring == 2:
                    d.set(x, nest + 1, b, "wood_fence")
    for x in range(DX - 4, DX + 5):
        if x != DX:
            d.set(x, top - 3, z, log("wood_log", "x"))


mast(64, UPPER + 1, 36, 27)
mast(35, DECK + 1, 28)

# Hatches: the forward one is off, and covered with glass
for z1, z2, open_ in ((59, 62, True), (37, 41, False)):
    d.walls(DX - 3, DECK + 1, z1, DX + 3, DECK + 1, z2, WHITE)
    d.box(DX - 2, DECK, z1 + 1, DX + 2, DECK, z2 - 1, "glass" if open_ else "wood")
    d.box(DX - 2, DECK + 1, z1 + 1, DX + 2, DECK + 1, z2 - 1, None if open_ else "wood")
    if open_:
        d.clear(DX - 2, DECK + 1, z1 + 1, DX + 2, DECK + 1, z2 - 1)
    else:
        d.box(DX - 2, DECK + 2, z1 + 1, DX + 2, DECK + 2, z2 - 1, "green_carpet")

# The bow: windlass, anchors, the chain down to the bottom of the dock
d.box(DX - 2, UPPER + 1, 69, DX + 2, UPPER + 1, 69, TUBE := "polished_basalt[axis=x]")
d.set(DX - 3, UPPER + 1, 69, STEEL)
d.set(DX + 3, UPPER + 1, 69, STEEL)
d.set(DX, UPPER + 1, 69, STEEL)
for x in (DX - 2, DX + 2):
    bollard(x, 73, UPPER + 1)
d.box(DX, UPPER + 1, 78, DX, UPPER + 4, 78, "wood_fence")
for side in (-1, 1):                                                # Hawse holes and anchors
    x = DX + side * 4
    z = 71
    while hull(x, 7, z):
        z += 1
    d.set(x, 7, z - 1, STEEL)
    d.box(x, 2 if side > 0 else -3, z, x, 7, z, CHAIN)
    if side > 0:
        d.box(x, 1, z, x, 4, z, STEEL)
        d.box(x - 1, 1, z, x + 1, 1, z, STEEL)
        d.set(x - 1, 2, z, stairs("polished_deepslate", "east", top=False))
        d.set(x + 1, 2, z, stairs("polished_deepslate", "west", top=False))

# Rudder and an empty shaft; the old screw stands on the quay
d.box(DX, -2, 28, DX, 4, 28, STEEL)
d.box(DX, -2, 29, DX, 0, 29, STEEL)
d.set(DX, 0, 32, "waxed_copper_block")
d.set(DX, 0, 31, "waxed_copper_block")


def screw(cx, cy, z):
    """A ship's propeller, nine blocks across: four blades like the sails of a toy windmill."""
    for a, b in ((0, 1), (0, 2), (1, 2), (0, 3), (1, 3), (2, 3), (1, 4), (2, 4)):
        for _ in range(4):
            a, b = b, -a
            d.set(cx + a, cy + b, z, "waxed_cut_copper" if abs(a) + abs(b) < 5 else "waxed_exposed_cut_copper")
    d.box(cx, cy, z - 1, cx, cy, z + 1, "waxed_copper_block")


# ------------------------------------------------------------------------------------------------ The great crane

GZ1, GZ2, GY = 57, 61, 40                                           # The girder lies between these, its floor on layer GY
GX1, GX2 = 22, 86
CS = CRANE
for x in range(GX1, GX2 + 1):
    n = (x - GX1) % 8
    for z in (GZ1, GZ2):
        d.set(x, GY, z, CS)
        d.set(x, GY + 5, z, CS)
        up = 1 + min(n, 8 - n)                                      # Struts in a zigzag
        for y in range(1, 5):
            if y == up:
                d.set(x, GY + y, z, stairs(CS, "east" if n < 4 else "west"))
            elif y == 1:
                d.set(x, GY + 1, z, "wood_fence")
            elif n == 0:
                d.set(x, GY + y, z, BARS)
    d.box(x, GY, GZ1 + 1, x, GY, GZ2 - 1, "wood" if x % 8 else CS)
    if n == 0:
        d.box(x, GY + 5, GZ1 + 1, x, GY + 5, GZ2 - 1, CS)
d.box(GX1, GY + 1, GZ1, GX1, GY + 4, GZ2, lambda x, y, z: BARS if y < 3 and z not in (GZ1, GZ2) else CS if z in (GZ1, GZ2) or y == 4 else None)
d.box(GX2, GY + 1, GZ1, GX2, GY + 4, GZ2, lambda x, y, z: BARS if y < 3 and z not in (GZ1, GZ2) else CS if z in (GZ1, GZ2) or y == 4 else None)
# West leg: slim, a letter A with a ladder in it
for y in range(1, GY):
    spread = (GY - y) / (GY - 1) * 4.2
    for z, side in ((GZ1 - spread, -1), (GZ2 + spread, 1)):
        d.box(29, y, round(z), 31, y, round(z), lambda x, y, z: CS if x != 30 or y % 6 == 0 else BARS)
for y in (6, 12, 18, 24, 30, 36):
    spread = round((GY - y) / (GY - 1) * 4.2)
    d.box(30, y, GZ1 - spread, 30, y, GZ2 + spread, CS)
# East leg: a tower with the stairs in it
d.box(58, 0, 55, 62, 0, 63, STEEL)
stair(58, 56, tuple(range(0, 41, 5)), "north", floor="wood", cage=None, material="polished_deepslate")
for y in range(1, GY + 1):
    for x in (57, 63):
        for z in (55, 63):
            d.set(x, y, z, CS)
    if y % 5 == 0:
        d.box(57, y, 55, 63, y, 55, CS)
        d.box(57, y, 63, 63, y, 63, CS)
        d.box(57, y, 55, 57, y, 63, CS)
        d.box(63, y, 55, 63, y, 63, CS)
    else:
        n = y % 10
        k = n if n < 5 else 10 - n
        for x in (57, 63):                                          # Bracing on the long sides
            z = 55 + round(k * 8 / 5)
            d.set(x, y, z, BARS)
            d.set(x, y, 63 - round(k * 8 / 5), BARS)
            if y % 5 == 1:
                for z in range(56, 63):
                    if d.get(x, y, z) is None and y > 5:
                        d.set(x, y, z, "wood_fence")
        if y % 5 == 1 and y > 5:
            for x in range(58, 63):
                d.set(x, y, 55, "wood_fence")
                d.set(x, y, 63, "wood_fence")
d.clear(58, GY + 1, 61, 62, GY + 2, 61)                               # Head room over the last flight
d.clear(58, 1, 55, 62, 3, 55)
for x in (29, 31, 57, 63):                                          # Bogies on the rails
    for z in ((52, 53, 54, 64, 65, 66) if x < 40 else (54, 55, 56, 62, 63, 64)):
        d.set(x, 1, z, STEEL)
for x in (29, 31, 57, 63):
    for z in range(25, 84):
        if d.get(x, 0, z) in ("cobbles", "trim"):
            d.set(x, 0, z, "polished_blackstone")


# ------------------------------------------------------------------------------------------------ Three warehouses

WX1, WX2 = 3, 26


def warehouse(z1, z2, floors, eaves, crown):
    """A long store with its gables to the street and to the quay, and loading doors one above the other."""
    middle = (z1 + z2) // 2
    d.box(WX1, 0, z1, WX2, 0, z2, "foundation")
    d.walls(WX1, 1, z1, WX2, eaves, z2, "wall")
    d.walls(WX1, 1, z1, WX2, 1, z2, "foundation")
    for level in floors:
        d.box(WX1 + 1, level, z1 + 1, WX2 - 1, level, z2 - 1, "floor")
    for x in range(WX1, WX2 + 1):                                   # The roof, flush with its gables
        for z in range(z1, z2 + 1):
            up = min(z - z1, z2 - z)
            d.set(x, eaves + 1 + up, z, slab("roof") if z == middle else stairs("roof", "south" if z < middle else "north"))
    for side, plane in (("west", WX1), ("east", WX2)):
        put = face(side, plane)
        for z in range(z1, z2 + 1):                                 # Gables of three kinds
            up = min(z - z1, z2 - z)
            if crown == "steps":
                top = eaves + 3 + up // 2 * 2
            elif crown == "bell":
                top = eaves + (1 if up < 1 else 3 if up < 2 else 4 if up < 3 else 7 if up < 4 else 8 if up < 5 else 9)
            else:
                top = eaves + 2 + up
            for y in range(eaves + 1, top + 1):
                put(z, y, 0, "wall")
            put(z, top + 1, 0, stairs("trim", ends(side)[1] if z < middle else ends(side)[0]) if crown == "plain" and z != middle else slab("trim"))
            if crown == "plain" and z == middle:
                put(z, top + 1, 0, "trim")
            if crown == "steps" and up % 2 == 0 and z != middle:
                put(z, top + 1, 1, slab("trim"))
        if crown == "bell":
            put(middle, eaves + 10, 0, "trim")
            put(middle, eaves + 11, 0, slab("trim"))
        for z in (z1, z2):
            pier(side, plane, z, 1, eaves, cap=True)
        for z in (middle - 3, middle + 3) if crown == "bell" else ():
            pier(side, plane, z, 1, eaves + 1, cap=True)
        for level in floors:                                        # Loading doors in the middle, windows beside them
            leaf = (level // 5 + z1 + (side == "east")) % 3
            tall = 4 if level == 0 else 3
            for z in (middle - 1, middle, middle + 1):
                for y in range(1, tall + 1):
                    put(z, level + y, 0, "air" if level == 0 or leaf else "wood")
                put(z, level + tall + 1, 0, "trim")
                if level:
                    put(z, level, 1, "wood")
                    put(z, level - 1, 1, stairs("trim", opposite(side), top=True) if z != middle else None)
            for z, hinge in ((middle - 2, 1), (middle + 2, -1)):
                for y in range(1, tall + 1):
                    if level == 0 or leaf:                          # Leaves folded back against the wall
                        put(z, level + y, 1, "wood_trapdoor[facing=" + side + ",half=bottom,open=true]")
            for a in (z1 + 1, z2 - 2):
                window(side, plane, a, a + 1, level + 2, level + (4 if level == 0 else 3), arch=True)
        put(middle, eaves + 3, 0, GLASS)
        put(middle, eaves + 4, 0, GLASS)
        put(middle, eaves + 5, 0, "trim")
        out = {"west": -1, "east": 1}[side]                         # The hoist
        for i in range(1, 4):
            if 0 <= plane + out * i:
                d.set(plane + out * i, eaves + 5 if crown != "bell" else eaves + 6, middle, log("wood_beam", "x"))
        d.set(plane + out * 2, eaves + 4 if crown != "bell" else eaves + 5, middle, CHAIN)
        if side == "east":
            d.box(plane + out * 2, eaves - 2, middle, plane + out * 2, eaves + 5, middle, lambda x, y, z: d.get(x, y, z) or CHAIN)
            d.set(plane + out * 2, eaves - 3, middle, "barrel[facing=up]")


warehouse(48, 60, (0, 5, 10), 15, "steps")
warehouse(35, 47, (0, 5, 10, 15), 20, "bell")
warehouse(22, 34, (0, 5, 10), 15, "plain")
for x in (8, 13, 18, 23):                                           # The north wall of the row has windows; buttresses too
    pier("north", 22, x, 1, 13)
    for level in (0, 5, 10):
        if x < 23:
            window("north", 22, x + 2, x + 3, level + 2, level + 3)
    pier("south", 60, x, 1, 13)
    for level in (5, 10):
        if x < 23:
            window("south", 60, x + 2, x + 3, level + 2, level + 3)
cornice("north", 22, WX1, WX2, 15)
cornice("south", 60, WX1, WX2, 15)

# ------------------------------------------------------------------------------------------------ Customs house

KX1, KX2, KZ1, KZ2 = 4, 26, 66, 86
K1, K2 = 6, 14                                                      # The Long Room is the storey that matters
d.box(KX1, 0, KZ1, KX2, 0, KZ2, "foundation")
d.walls(KX1, 1, KZ1, KX2, K2, KZ2, "wall")
d.walls(KX1, 1, KZ1, KX2, 1, KZ2, "foundation")
d.box(KX1 + 1, K1, KZ1 + 1, KX2 - 1, K1, KZ2 - 1, "floor")
d.box(KX1 + 1, K2, KZ1 + 1, KX2 - 1, K2, KZ2 - 1, "floor")
for side, plane, a1, a2 in (("south", KZ2, KX1, KX2), ("north", KZ1, KX1, KX2), ("west", KX1, KZ1, KZ2), ("east", KX2, KZ1, KZ2)):
    put = face(side, plane)
    count = 5
    step = (a2 - a1 - 2) / count
    for i in range(count + 1):
        a = round(a1 + 1 + i * step)
        for y in range(1, K2 + 1):                                  # Rusticated below, smooth pilasters above
            put(a, y, 1, "foundation" if y <= 1 else "trim" if y in (K1 + 1, K2) else "accent")
        for b in (a - 1, a + 1):
            if i not in (0, count) or (b > a) == (i == 0):
                put(b, 2, 0, "accent")
                put(b, 4, 0, "accent")
        if i == count:
            break
        c = round(a1 + 1 + (i + 0.5) * step)
        for b in (c - 1, c, c + 1):
            if not (side in ("south", "east") and i == 2):
                for y in (2, 3, 4):
                    put(b, y, 0, GLASS if y < 4 else "glass" if b == c else stairs("trim", ends(side)[0] if b < c else ends(side)[1], top=True))
                put(b, 5, 0, "trim")
            for y in range(K1 + 2, K1 + 7):
                put(b, y, 0, GLASS if y < K1 + 6 else "glass" if b == c else stairs("trim", ends(side)[0] if b < c else ends(side)[1], top=True))
            put(b, K1 + 7, 0, "trim")
            put(b, K1 + 1, 1, slab("trim", top=True))
            put(b, K1 + 1, 0, "trim")
    course(side, plane, a1 - 1, a2 + 1, K1, "trim")
for x in range(KX1 - 1, KX2 + 2):
    for z in range(KZ1 - 1, KZ2 + 2):
        if x in (KX1 - 1, KX2 + 1) or z in (KZ1 - 1, KZ2 + 1):
            f = "east" if x < KX1 else "west" if x > KX2 else "south" if z < KZ1 else "north"
            d.set(x, K2, z, stairs("trim", f, top=True))
            d.set(x, K2 + 1, z, "trim_wall")
            corner = x in (KX1 - 1, KX2 + 1) and z in (KZ1 - 1, KZ2 + 1)
            if corner or x in (11, 19) or z in (72, 80):
                d.set(x, K2 + 1, z, "trim")
                d.set(x, K2 + 2, z, slab("trim"))
d.hip_roof(KX1, KZ1, KX2, KZ2, K2 + 1, height=6)
# Captains' walk round the lantern
TX, TZ = 15, 76
RT = K2 + 7
d.box(TX - 5, RT, TZ - 4, TX + 5, RT, TZ + 4, "flat_roof")
for x in range(TX - 5, TX + 6):
    for z in range(TZ - 4, TZ + 5):
        if abs(x - TX) == 5 or abs(z - TZ) == 4:
            d.set(x, RT + 1, z, "wood_fence")
for y in range(RT + 1, RT + 8):                                     # An eight-sided lantern with a cap
    for x in range(TX - 3, TX + 4):
        for z in range(TZ - 3, TZ + 4):
            a, b = abs(x - TX), abs(z - TZ)
            if a + b <= 4 and max(a, b) <= 3 and (max(a, b) == 3 or a + b == 4):
                post = a + b == 4
                d.set(x, y, z, "accent" if post or y in (RT + 1, RT + 7) else GLASS)
d.clear(TX, RT + 1, TZ + 3, TX, RT + 2, TZ + 3)
for x in range(TX - 4, TX + 5):
    for z in range(TZ - 4, TZ + 5):
        far = math.hypot(x - TX, z - TZ)
        if far <= 4.4:
            d.set(x, RT + 8, z, slab("trim") if far > 3.5 else "roof")
        if far <= 3.0:
            d.set(x, RT + 9, z, "roof")
        if far <= 2.0:
            d.set(x, RT + 10, z, "roof")
        if far <= 1.0:
            d.set(x, RT + 11, z, "roof")
d.box(TX, RT + 12, TZ, TX, RT + 14, TZ, "wood_fence")
for a, b in ((0, 0), (1, 0), (-1, 0), (2, 1), (-2, 1), (0, 1), (0, 2), (1, 1), (-1, 1)):   # A ship for a weathercock
    d.set(TX + a, RT + 15 + b, TZ, "waxed_cut_copper" if b == 0 or a in (2, -2) else "waxed_exposed_cut_copper")

# The porch, on the street
d.box(12, 0, 87, 18, 0, 89, "paving_2")
d.box(11, 1, 87, 19, 1, 88, "trim")
d.box(11, 1, 89, 19, 1, 89, stairs("trim", "north"))
for x in (11, 13, 17, 19):
    d.box(x, 2, 88, x, 5, 88, "trim_wall")
    d.set(x, 2, 88, "trim")
    d.set(x, 5, 88, "trim")
d.box(11, 6, 87, 19, 6, 88, "trim")
d.box(11, 7, 88, 19, 7, 88, "trim_wall")
for x in (11, 15, 19):
    d.set(x, 7, 88, "trim")
d.box(14, 1, 86, 16, 4, 86, "air")
d.box(14, 1, 86, 16, 1, 86, "trim")
d.box(14, 5, 86, 16, 5, 86, "trim")
d.box(27, 0, 74, 28, 0, 78, "paving_2")
d.box(26, 1, 75, 26, 4, 77, "air")
d.box(26, 5, 75, 26, 5, 77, "trim")

# ------------------------------------------------------------------------------------------------ Harbour master's tower

MX, MZ = 8, 11


def round_wall(cx, cz, r, y1, y2, block, inner=None):
    d.cylinder(cx, y1, cz, r, y2, block, inner=r - 1 if inner is None else inner)


d.cylinder(MX, 0, MZ, 5.4, 0, "foundation")
round_wall(MX, MZ, 5.3, 1, 2, "foundation", 4.2)
round_wall(MX, MZ, 5.0, 3, 24, "wall", 4.0)
for y in (8, 13, 18, 23):
    round_wall(MX, MZ, 5.4, y, y, "trim", 4.0)
for y in (24, 25):
    round_wall(MX, MZ, 5.4 + (y - 24) * 0.9, y, y, "accent" if y == 24 else "trim", 4.0)
d.cylinder(MX, 25, MZ, 6.4, 25, "wood", inner=4.0)
round_wall(MX, MZ, 6.45, 26, 26, "wood_fence", 5.6)
for angle in range(0, 360, 90):                                     # Slit windows that climb round the tower
    for y in (4, 9, 14, 19):
        a = math.radians(angle)
        x, z = round(MX + 5 * math.cos(a)), round(MZ + 5 * math.sin(a))
        for up in (0, 1, 2):
            d.set(x, y + up, z, GLASS)
round_wall(MX, MZ, 4.3, 26, 26, "wall", 3.3)
round_wall(MX, MZ, 4.3, 27, 29, "glass", 3.3)
for angle in range(22, 382, 45):
    x, z = round(MX + 3.9 * math.cos(math.radians(angle))), round(MZ + 3.9 * math.sin(math.radians(angle)))
    d.box(x, 26, z, x, 29, z, "accent")
for y, r in ((30, 5.6), (31, 4.6), (32, 3.6), (33, 2.6), (34, 1.5)):
    d.cylinder(MX, y, MZ, r, y, "roof")
    d.cylinder(MX, y, MZ, r + 0.55, y, slab("roof"), inner=r)
# The ball that dropped at noon, on its mast
d.box(MX, 35, MZ, MX, 42, MZ, "wood_fence")
d.dome(MX, 38, MZ, 1.2, RED, hollow=False)
d.dome(MX, 37, MZ, 1.2, RED, height=1, hollow=False)
d.box(MX - 2, 41, MZ, MX + 2, 41, MZ, log("wood_log", "x"))
d.box(MX, 41, MZ, MX, 41, MZ, "wood_log")

# ------------------------------------------------------------------------------------------------ Lifeboat house

LX1, LX2, LZ1, LZ2 = 17, 31, 5, 16
d.box(LX1, 0, LZ1, LX2, 0, LZ2, "foundation")
d.walls(LX1, 1, LZ1, LX2, 6, LZ2, "wall")
d.walls(LX1, 1, LZ1, LX2, 1, LZ2, "foundation")
d.gable_roof(LX1 - 1, LZ1 - 1, LX2 + 1, LZ2 + 1, 7, "x", gable="wall")
for z in (LZ1, LZ2):
    for x in (LX1, 21, 24, 27, LX2):
        pier("north" if z == LZ1 else "south", z, x, 1, 5)
    for x in (22, 25):
        window("north" if z == LZ1 else "south", z, x, x + 1, 3, 5)
for z in range(7, 15):                                              # The great doors stand open to the sea
    crown = 7 if 8 < z < 13 else 6
    d.box(LX2, 1, z, LX2, crown, z, "air")
    d.set(LX2, crown + 1, z, "trim")
for z in (6, 15):
    d.box(LX2 + 1, 1, z, LX2 + 1, 6, z, "accent")
d.box(LX2 + 1, 1, 4, LX2 + 1, 5, 5, "wood")
d.box(LX2 + 1, 1, 16, LX2 + 1, 5, 17, "wood")
window("west", LX1, 9, 12, 3, 5, arch=True)
for x in range(32, 41):                                             # The slip
    fall = x - 32
    y = 0 - fall // 2
    for z in range(8, 14):
        d.box(x, -4, z, x, min(0, y), z, "foundation")
        for up in range(y + 1, 1):
            d.set(x, up, z, "air" if up == 0 else "water") if x >= 34 else None
        if x >= 33:
            d.set(x, y, z, ("wood" if z in (9, 12) else "cobbles") if fall % 2 == 0 else slab("wood" if z in (9, 12) else "cobbles"))


# ------------------------------------------------------------------------------------------------ The tavern: a ship upside down

VX1, VX2, VZ, VY = 64, 91, 78, 4                                    # Her stern to the square, her stem to the east


def upturned(x, y, z, grow=0.0):
    """Inside the hull that serves as a roof?"""
    u = (x - VX1) / (VX2 - VX1)
    if u < 0 or u > 1 or y < VY:
        return False
    beam = 8.6 * (1 - max(0, (u - 0.5) / 0.5) ** 2.3) * (0.93 + 0.07 * min(1, u * 5)) + grow
    high = 9.4 * (1 - max(0, (u - 0.8) / 0.2) ** 3 * 0.35) + grow
    if beam <= 0.4:
        return abs(z - VZ) < 0.5 and y < VY + high * 0.6
    return (abs(z - VZ) / beam) ** 2.3 + ((y - VY) / high) ** 2.1 <= 1


for x in range(VX1 - 1, VX2 + 2):
    for z in range(VZ - 10, VZ + 11):
        plan = upturned(x, VY, z)
        if plan:
            edge = any(not upturned(x + a, VY, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
            inner = upturned(x, VY, z, -1.0)
            d.set(x, 0, z, "foundation" if edge else "floor")
            if not inner:
                d.set(x, VY, z, "wood_beam[axis=x]")
        inside_wall = upturned(x, VY, z, -1.6) and not upturned(x, VY, z, -2.6)
        for y in range(VY, VY + 11):
            if upturned(x, y, z):
                skin = any(not upturned(x + a, y + c, z + b) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)))
                if skin:
                    rib = y in (VY, VY + 4)
                    d.set(x, y, z, log("wood_log", "x") if rib else "wood")
                elif y > VY:
                    d.clear(x, y, z, x, y, z)


def walled(x, z, grow=-1.5):
    return VX1 < x and upturned(x, VY, z, grow)


for x in range(VX1, VX2 + 1):                                       # Stone walls, set back beneath the bulwarks
    for z in range(VZ - 10, VZ + 11):
        if walled(x, z):
            if any(not walled(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                d.box(x, 1, z, x, VY, z, lambda x, y, z: "foundation" if y == 1 else "wall")
            else:
                d.clear(x, 1, z, x, VY, z)
top = {x: max(y for y in range(VY, VY + 11) if d.get(x, y, VZ)) for x in range(VX1, VX2 + 1) if d.get(x, VY, VZ)}
for x, y in top.items():                                            # Keel, stem, rudder and screw, all in the air
    d.box(x, y + 1, VZ, x, y + 1, VZ, log("wood_log", "x"))
for y in range(VY + 1, VY + 9):
    d.set(VX2 + 1, y, VZ, "wood_log")
d.box(VX1 - 1, VY + 5, VZ, VX1 - 1, VY + 12, VZ, "wood_log")
d.box(VX1 - 2, VY + 7, VZ, VX1 - 2, VY + 12, VZ, "wood")
d.set(VX1 - 1, VY + 12, VZ, slab("wood"))
d.set(VX1 - 2, VY + 12, VZ, slab("wood"))
d.set(VX1 - 1, VY + 4, VZ, "waxed_exposed_cut_copper")
# The transom: door below, the captain's windows above
for z in range(VZ - 6, VZ + 7):
    for y in range(VY + 1, VY + 7):
        if upturned(VX1, y, z, -1.6):
            if y in (VY + 2, VY + 3, VY + 4) and (z - VZ) % 4 != 2 and abs(z - VZ) < 6:
                d.set(VX1, y, z, "yellow_stained_glass_pane" if y == VY + 4 else GLASS)
            else:
                d.set(VX1, y, z, "wood_beam[axis=y]" if (z - VZ) % 4 == 2 and y < VY + 5 else "wood")
    if abs(z - VZ) < 7:
        d.set(VX1 - 1, VY + 1, z, slab("wood", top=True))
d.box(VX1, VY + 1, VZ - 5, VX1, VY + 1, VZ + 5, log("wood_beam", "z"))
for x in range(VX1 + 1, VX1 + 2):
    d.box(x, 1, VZ - 1, x, 3, VZ + 1, "air")
d.box(VX1, 1, VZ - 1, VX1, 3, VZ + 1, "air")
d.door(VX1 + 1, 1, VZ, "east", hinge="right", open=True)
for z in (VZ - 3, VZ + 3):
    d.box(VX1 + 1, 2, z - (z > VZ), VX1 + 1, 3, z + (z < VZ), GLASS)
for x in (69, 74, 79, 84):
    for z in range(VZ - 9, VZ + 10):
        if d.get(x, 2, z) == "wall" and d.get(x + 1, 2, z) == "wall":
            d.box(x, 2, z, x + 1, 3, z, GLASS)
            s_ = 1 if z > VZ else -1
            d.box(x, 1, z + s_, x + 1, 1, z + s_, slab("trim", top=True))
# Portholes that became dormers
for x in (70, 76, 82):
    for sz in (-1, 1):
        z = VZ + sz * 9
        while not (d.get(x, VY + 6, z) and d.get(x, VY + 6, z) != "air") and abs(z - VZ) > 2:
            z -= sz
        for a in (-1, 0, 1):
            for up in (5, 6, 7):
                d.set(x + a, VY + up, z, GLASS if a == 0 and up == 6 else "wood_beam[axis=y]" if up < 7 else "wood")
            d.set(x + a, VY + 8, z, slab("roof"))
            d.set(x + a, VY + 8, z - sz, slab("roof")) if d.get(x + a, VY + 8, z - sz) is None else None
# Chimney
d.box(87, 1, 73, 89, 14, 74, "wall")
d.box(87, 15, 73, 89, 15, 74, "trim")
d.set(87, 16, 73, "flower_pot")
d.set(89, 16, 74, "flower_pot")

# ------------------------------------------------------------------------------------------------ Containers

def container(x, y, z, axis, colour, cargo="barrel[facing=up]", open_=None):
    """A steel box of 8 x 4 x 4. Closed ones are full; open ones have their doors swung out at the `open_` end."""
    long, wide = (8, 4) if axis == "x" else (4, 8)
    for a in range(long):
        for b in range(wide):
            n, across = (a, b) if axis == "x" else (b, a)
            for h in range(4):
                at = (x + a, y + h, z + b)
                side = across in (0, 3)
                end = n in (0, 7)
                frame = side and end or h in (0, 3) and (side or end)
                if h in (0, 3) or side or end:
                    block = colour + "_concrete" if frame or side and n % 2 or end and (n > 0) == (across % 2 == 0) else colour + "_wool"
                    d.set(*at, block)
                elif open_:
                    d.set(*at, "air") if y == 0 else d.clear(*at, *at)
                else:
                    d.set(*at, cargo)
            if open_ and side is False and end and (n == 0) == (open_ in ("west", "north")):
                for h in (1, 2):
                    d.clear(x + a, y + h, z + b, x + a, y + h, z + b)
    for a in range(long):
        for b in range(wide):
            n, across = (a, b) if axis == "x" else (b, a)
            if open_ and across in (1, 2) and 0 < n < 7:
                d.set(x + a, y, z + b, "wood")


# Two alleys and a stair of boxes that leads up and across
CONTAINERS = [
    # x, y, z, axis, colour, open end
    (65, 1, 40, "x", "orange", None), (65, 5, 40, "x", "cyan", None), (65, 9, 40, "x", "white", "east"),
    (74, 1, 40, "x", "red", "west"), (74, 5, 40, "x", "light_blue", None),
    (83, 1, 40, "x", "blue", None), (83, 5, 40, "x", "yellow", "west"), (83, 9, 40, "x", "orange", None),
    (65, 1, 47, "x", "green", None), (65, 5, 47, "x", "red", None),
    (74, 1, 47, "x", "yellow", None),
    (88, 1, 46, "z", "brown", None), (88, 5, 46, "z", "cyan", None), (88, 9, 46, "z", "white", None),
    (83, 1, 46, "z", "orange", "south"),
    (88, 1, 55, "z", "light_gray", None), (88, 5, 55, "z", "red", "north"),
    (65, 1, 55, "z", "white", None), (65, 5, 55, "z", "blue", None), (65, 9, 55, "z", "orange", None),
    (71, 1, 60, "x", "cyan", "west"), (71, 5, 60, "x", "green", None),
]
for x, y, z, axis, colour, open_ in CONTAINERS:
    container(x, y, z, axis, colour, ("barrel[facing=up]", "wood", "hay_block", "white_wool")[(x + y + z) % 4], open_)

# ------------------------------------------------------------------------------------------------ The quay crane

QX, QZ = 65, 28
YEL = "yellow_concrete"
for x in (QX - 3, QX + 3):
    for z in (QZ - 3, QZ + 3):
        d.box(x, 1, z, x, 7, z, YEL)
        d.set(x, 1, z, STEEL)
for i in (-2, 2):
    for j in (-3, 3):
        d.set(QX + i, 7, QZ + j, stairs(YEL, "west" if i < 0 else "east", top=True))
        d.set(QX + j, 7, QZ + i, stairs(YEL, "north" if i < 0 else "south", top=True))
d.box(QX - 3, 8, QZ - 3, QX + 3, 8, QZ + 3, YEL)
for x in range(QX - 3, QX + 4):
    for z in range(QZ - 3, QZ + 4):
        if abs(x - QX) == 3 or abs(z - QZ) == 3:
            d.set(x, 9, z, "wood_fence")
d.set(QX + 3, 8, QZ + 3, YEL)
d.cylinder(QX, 9, QZ, 1.6, 9, STEEL)
d.box(QX - 2, 10, QZ - 2, QX + 2, 10, QZ + 5, YEL)                  # The slewing house, its weight behind it
d.walls(QX - 2, 11, QZ - 1, QX + 2, 14, QZ + 4, lambda x, y, z: GLASS if y in (12, 13) and (z == QZ - 1 or x != QX and z < QZ + 2) else YEL)
d.box(QX - 2, 15, QZ - 1, QX + 2, 15, QZ + 4, slab(YEL))
d.box(QX - 2, 11, QZ + 5, QX + 2, 13, QZ + 6, STEEL)
d.box(QX - 2, 10, QZ + 6, QX + 2, 10, QZ + 6, STEEL)
d.box(QX - 1, 11, QZ - 1, QX - 1, 12, QZ - 1, "air")
d.box(QX + 3, 9, QZ - 3, QX + 3, 10, QZ - 3, YEL)                    # Up the leg on the water side, and in past the foot of the jib
d.set(QX + 3, 10, QZ - 2, YEL)
d.box(QX + 3, 1, QZ - 4, QX + 3, 10, QZ - 4, "ladder[facing=north]")
for i in range(0, 17):                                              # The jib, which can be walked by anyone who dares
    z, y = QZ - 3 - i, 11 + i
    for x in (QX - 1, QX, QX + 1):
        d.set(x, y, z, stairs(YEL, "north") if x == QX else YEL)
        if x != QX:
            d.set(x, y + 1, z, "wood_fence")
        else:
            d.set(x, y - 1, z, stairs(YEL, "south", top=True))
    if i % 4 == 0:
        d.box(QX - 1, y - 2, z, QX + 1, y - 2, z, YEL) if i else None
        d.box(QX - 1, y - 1, z, QX - 1, y - 1, z, YEL)
        d.box(QX + 1, y - 1, z, QX + 1, y - 1, z, YEL)
d.box(QX - 1, 10, QZ - 3, QX + 1, 10, QZ - 3, YEL)
d.box(QX - 1, 27, QZ - 20, QX + 1, 27, QZ - 20, YEL)
d.box(QX, 8, QZ - 20, QX, 26, QZ - 20, CHAIN)                       # The grab
d.box(QX - 1, 6, QZ - 21, QX + 1, 7, QZ - 19, STEEL)
d.box(QX - 1, 5, QZ - 21, QX - 1, 5, QZ - 19, stairs(STEEL, "west", top=True))
d.box(QX + 1, 5, QZ - 21, QX + 1, 5, QZ - 19, stairs(STEEL, "east", top=True))
for x in (QX - 2, QX + 2):                                          # The gallows that hold the jib up
    d.box(x, 15, QZ + 3, x, 20, QZ + 3, YEL)
    for i in range(1, 5):
        d.set(x, 20 - i, QZ + 3 - i, stairs(YEL, "south"))
d.box(QX - 2, 20, QZ + 3, QX + 2, 20, QZ + 3, YEL)

d.set(QX + 1, 11, QZ, stairs("green_wool", "south"))
d.set(QX, 11, QZ, "lever[face=floor,facing=north,powered=false]")
d.loot(QX + 1, 11, QZ + 3, "tools", "north")
d.box(QX - 1, 11, QZ + 3, QX - 1, 12, QZ + 3, "polished_basalt[axis=x]")

# ------------------------------------------------------------------------------------------------ Aboard

def within(x, y, z):
    """Inside the shell of the ship, not in it."""
    return hull(x, y, z) and all(hull(x + a, y, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) and hull(x, y - 1, z)


def fill(x1, y1, z1, x2, y2, z2, block):
    """Like box, but only between the ship's sides."""
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: (block(x, y, z) if callable(block) else block) if within(x, y, z) else None)


for z, doors in ((35, ((TWEEN, 45),)), (43, ((-1, 49), (TWEEN, 45))), (51, ((-1, 45), (TWEEN, 0))), (66, ((-1, 45),))):
    fill(38, 0, z, 52, DECK - 1, z, "wood")
    for floor, x in doors:
        if x:
            d.box(x, floor + 1, z, x, floor + 2, z, "air")
            for side in (-1, 1):
                d.set(x + side, floor + 1, z, STEEL)
fill(38, TWEEN, 44, 52, TWEEN, 50, "wood")
# The engine: three cylinders over a crankshaft, and a gallery to oil it from
d.box(43, 0, 37, 47, 0, 41, STEEL)
for z in (37, 39, 41):
    for x in (43, 47):
        d.box(x, 1, z, x, 2, z, "polished_basalt[axis=y]")
    d.box(44, 3, z, 46, 5, z, "waxed_exposed_cut_copper" if z != 39 else "green_terracotta")
    d.box(43, 3, z, 43, 3, z, STEEL)
    d.box(47, 3, z, 47, 3, z, STEEL)
    d.set(45, 6, z, "waxed_cut_copper")
    d.set(45, 2, z, "quartz_pillar[axis=y]")
for z in (38, 40):
    d.box(44, 4, z, 46, 4, z, "green_terracotta")
    d.set(45, 1, z, "red_concrete")
d.box(45, 1, 33, 45, 1, 41, "polished_basalt[axis=z]")
d.box(45, 0, 32, 45, 0, 36, STEEL)
fill(38, 0, 32, 52, 2, 34, lambda x, y, z: "barrel[facing=up]" if y == 0 and abs(x - DX) > 1 and (x + z) % 3 == 0 else None)
d.set(43, 6, 42, "target")
d.set(47, 6, 42, "target")
d.box(49, 0, 36, 49, TWEEN, 36, "ladder[facing=south]")
d.box(49, 0, 35, 49, TWEEN + 1, 35, PALE)
d.set(49, TWEEN, 36, "ladder[facing=south]")
# Boiler, uptake and bunkers
d.box(44, 0, 46, 47, 2, 49, lambda x, y, z: "waxed_exposed_cut_copper" if z in (46, 49) else STEEL)
for x in (45, 46):
    d.set(x, 1, 50, "blast_furnace[facing=south,lit=false]")
    d.set(x, 2, 50, "iron_trapdoor[facing=south,half=bottom,open=true]")
d.box(44, TWEEN, 46, 46, UPPER, 48, "yellow_terracotta")
d.box(45, TWEEN, 47, 45, UPPER, 47, "black_concrete")
fill(39, 0, 44, 41, 1, 50, lambda x, y, z: "coal_block" if y == 0 or z % 3 else None)
d.set(48, 0, 46, "cauldron")
d.flight(42, 0, 45, "south", 4, 1, material="polished_deepslate", under=None)
d.box(42, TWEEN + 1, 44, 42, TWEEN + 1, 44, BARS)
# Lower deck: bunks aft, mess and galley amidships
for x, z in ((41, 31), (41, 33), (49, 31), (49, 33)):
    side = "south"
    d.bed(x, TWEEN + 1, z, side, "red" if x < 45 else "blue")
    d.box(x, TWEEN + 3, z, x, TWEEN + 3, z + 1, slab("wood"))
d.loot(45, TWEEN + 1, 29, "home", "south")
d.set(43, TWEEN + 1, 30, "barrel[facing=up]")
d.set(47, TWEEN + 1, 30, "barrel[facing=up]")
fill(49, TWEEN + 1, 47, 50, TWEEN + 1, 50, lambda x, y, z: ("smoker[facing=west,lit=false]", "smooth_quartz", "smoker[facing=west,lit=false]", "barrel[facing=west]")[z - 47] if x == 50 else None)
d.set(50, TWEEN + 2, 48, "cauldron")
d.loot(48, TWEEN + 1, 50, "kitchen", "north")
for z in (47, 48, 49):
    d.set(40, TWEEN + 1, z, "wood_fence")
    d.set(40, TWEEN + 2, z, "white_carpet")
# Stairs between the decks, and out to each of the raised ones
d.flight(47, TWEEN + 1, 46, "south", 4, 1, material="wood", under=None)
d.flight(49, DECK + 1, 38, "north", 4, 1, material="wood")
d.flight(41, DECK + 1, 60, "south", 4, 1, material="wood")
d.flight(41, DECK + 1, 39, "south", 4, 1, material="wood")
d.clear(41, UPPER + 1, 43, 41, UPPER + 1, 43)
d.clear(41, UPPER + 1, 64, 41, UPPER + 1, 64)
d.clear(49, UPPER + 1, 34, 49, UPPER + 1, 34)
for z, zs in ((64, 1), (34, -1)):                                   # The fronts of forecastle and poop
    fill(38, DECK + 1, z, 52, DECK + 3, z, WHITE)
    for x in range(38, 53):
        if hull(x, UPPER, z) and not d.get(x, UPPER + 1, z) and x not in (41 if z == 64 else 49, 45):
            d.set(x, UPPER + 1, z, "wood_fence")
    d.box(47 if z == 64 else 43, DECK + 1, z, 47 if z == 64 else 43, DECK + 2, z, "air")
# Forecastle: rope, paint, and the hammock of a man who had not meant to sail
fill(42, DECK + 1, 72, 48, DECK + 1, 73, "barrel[facing=up]")
fill(38, DECK + 1, 65, 40, DECK + 1, 68, lambda x, y, z: "brown_wool" if z % 2 else "barrel[facing=up]")
d.box(48, DECK + 2, 68, 48, DECK + 2, 70, slab("white_wool"))
d.set(48, DECK + 2, 67, "wood_fence")
d.set(48, DECK + 2, 71, "wood_fence")
d.loot(45, DECK + 1, 71, "home", "north")
# Poop: the steering engine
d.box(45, DECK + 1, 30, 45, DECK + 3, 30, "polished_basalt[axis=y]")
d.box(43, DECK + 1, 30, 47, DECK + 1, 30, STEEL)
fill(41, DECK + 1, 31, 42, DECK + 1, 31, "brown_wool")
d.loot(47, DECK + 1, 32, "tools", "west")
# The saloon under the bridge
d.box(42, DECK, 46, 48, DECK, 55, lambda x, y, z: d.get(x, y, z) if (d.get(x, y, z) or "").startswith(("yellow_t", "black_c", "wood_st")) or d.get(x, y, z) is None else "red_wool" if z > 51 else "wood")
d.box(42, DECK + 1, 51, 48, DECK + 3, 51, "dark_oak_planks")
d.box(43, DECK + 1, 51, 43, DECK + 2, 51, "air")
for z in (47, 54):
    for x in (41, 49):
        d.box(x, DECK + 1, z, x, DECK + 2, z, "air")
        d.door(x, DECK + 1, z, "east" if x == 41 else "west", open=z == 54 and x == 41)
for x in (44, 45, 46):
    d.set(x, DECK + 1, 53, "dark_oak_fence")
    d.set(x, DECK + 2, 53, "white_carpet")
    d.set(x, DECK + 1, 55, stairs("orange_wool", "south"))
d.box(47, DECK + 1, 52, 48, DECK + 1, 52, "note_block")
d.box(47, DECK + 2, 52, 48, DECK + 2, 52, slab("dark_oak"))
d.set(45, DECK + 3, 53, LAMP)
d.bed(42, DECK + 1, 48, "south", "blue")
# Bridge and chart room, and the way up to the compass platform
d.box(42, UPPER + 1, 53, 48, UPPER + 3, 53, "dark_oak_planks")
d.box(47, UPPER + 1, 53, 47, UPPER + 2, 53, "air")
d.box(43, UPPER + 1, 50, 43, UPPER + 2, 50, "air")
d.door(43, UPPER + 1, 50, "south", open=True)
for x in (41, 49):
    d.box(x, UPPER + 1, 55, x, UPPER + 2, 55, "air")
    d.door(x, UPPER + 1, 55, "east" if x == 41 else "west", hinge="right")
d.box(43, UPPER + 1, 56, 47, UPPER + 1, 56, lambda x, y, z: "dark_oak_planks" if x != 45 else "dark_oak_fence")
d.set(45, UPPER + 2, 56, "dark_oak_trapdoor[facing=north,half=bottom,open=true]")
d.set(43, UPPER + 2, 56, "bell[attachment=floor,facing=north]")
d.set(47, UPPER + 2, 56, "waxed_lightning_rod[facing=up]")
d.bed(46, UPPER + 1, 51, "east", "white")
d.box(44, UPPER + 1, 52, 45, UPPER + 1, 52, "cartography_table")
d.loot(42, UPPER + 1, 52, "treasure", "north")
d.box(48, UPPER + 1, 49, 48, UPPER + 4, 49, "ladder[facing=north]")
d.set(45, UPPER + 5, 53, "lectern[facing=north]")
d.box(41, UPPER + 5, 58, 49, UPPER + 5, 58, "wood_fence")

# The forward hold. She had been round the world for plants, and they went on growing under the glass
fill(38, -1, 52, 52, -1, 65, lambda x, y, z: "moss_block" if (x * 5 + z * 3) % 7 < 3 else "wood")
for x, z, kind, high in ((41, 54, "jungle", 5), (48, 63, "jungle", 4), (42, 62, "mangrove", 4), (47, 54, "cherry", 4)):
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, lambda a, y, b: "wood" if (a, b) != (x, z) else "dirt")
    d.box(x, 1, z, x, high, z, kind + "_log")
    for a in range(-2, 3):
        for b in range(-2, 3):
            for c in (-1, 0, 1):
                if a * a + b * b + c * c * 2 <= 5 and within(x + a, high + c, z + b) and d.get(x + a, high + c, z + b) is None and high + c < DECK and 51 < z + b < 66:
                    d.set(x + a, high + c, z + b, kind + "_leaves[persistent=true]")
for i, (x, z) in enumerate(((44, 53), (45, 57), (43, 58), (46, 59), (40, 57), (45, 63), (44, 65), (46, 61), (50, 61), (39, 60), (43, 55), (46, 65))):
    if d.get(x, 0, z) is None or d.get(x, 0, z) == "air":
        d.set(x, -1, z, "moss_block")
        d.set(x, 0, z, ("fern", "blue_orchid", "red_tulip", "fern", "allium", "azalea", "potted_cactus", "large_fern[half=lower]")[i % 8])
        if i % 8 == 7:
            d.set(x, 1, z, "large_fern[half=upper]")
for z in (56, 60):                                                  # Cases of glass, to keep the salt air off
    d.box(43, 0, z, 43, 0, z, "wood")
    d.set(43, 1, z, "flowering_azalea" if z == 56 else "potted_flowering_azalea_bush")
d.bed(48, 0, 58, "north", "green")
d.set(47, 0, 58, "barrel[facing=up]")
d.set(47, 1, 58, "white_candle[candles=2,lit=false]")
d.loot(49, 0, 62, "treasure", "west") if within(49, 0, 62) and d.get(49, 0, 62) in (None, "air") else d.loot(45, 0, 64, "treasure", "north")

# ---- Work on her side: stages, ladders, plates waiting

d.box(51, -1, 54, 54, -1, 58, lambda x, y, z: "wood" if not hull(x, y, z) else None)
for z in (54, 58):
    d.box(53, -3, z, 53, -2, z, "wood_fence")
for z in range(53, 60):
    for y in (4,):
        d.set(53, y, z, slab("wood", top=True))
for z in (53, 59):
    d.box(53, -3 if d.get(53, -3, z) == "air" else 0, z, 53, 3, z, "scaffolding[bottom=false,distance=0]")
    d.box(53, -3, z, 53, 3, z, "scaffolding[bottom=false,distance=0]")
d.box(50, -3, 61, 52, -3, 62, OXIDE)
d.set(52, -3, 64, "orange_concrete")
d.set(51, -3, 64, "smithing_table")
for z in range(40, 49):                                             # The painters' cradle on the other side
    d.set(37, 1, z, slab("wood", top=True))
for z in (40, 48):
    d.box(37, 2, z, 37, DECK + 1, z, CHAIN)
    d.set(38, DECK + 2, z, log("wood_beam", "x"))
    d.set(37, DECK + 2, z, log("wood_beam", "x"))
d.set(37, 2, 43, "red_concrete_powder")
d.set(37, 2, 46, "cauldron")

# The gangway, from the west quay to the promenade
d.flight(33, 1, 59, "north", DECK, 1, material="wood", under=None)
d.box(33, DECK, 51, 33, DECK, 52, "wood")
d.box(34, DECK, 51, 39, DECK, 52, "wood")
d.clear(38, DECK + 1, 51, 39, DECK + 3, 52)
for x in range(33, 39):
    d.set(x, DECK + 1, 50, "wood_fence")
    d.set(x, DECK, 50, slab("wood", top=True))
    if x > 33:
        d.set(x, DECK + 1, 53, "wood_fence")
        d.set(x, DECK, 53, slab("wood", top=True))
for i in range(7):
    for x in (32, 34):
        d.set(x, 2 + i, 59 - i, "wood_fence")
        d.set(x, 1 + i, 59 - i, "wood_fence")
for z in (50, 53):
    d.box(33, 1, z, 33, DECK - 1, z, "wood_log") if z == 50 else d.box(32, 1, 51, 32, DECK, 51, "wood_log")
d.set(32, DECK + 1, 51, "wood_fence")
d.set(32, DECK + 1, 52, "wood_fence")
d.set(32, DECK, 52, "wood_log")

# What the great crane was carrying: a palm in its crate, meant for the hold
for x in range(43, 48):
    for z in range(58, 63):
        edge = x in (43, 47) or z in (58, 62)
        corner = x in (43, 47) and z in (58, 62)
        d.set(x, 18, z, "wood")
        if edge:
            d.set(x, 19, z, "wood_beam[axis=y]" if corner else "wood")
            d.set(x, 20, z, "wood_beam[axis=y]" if corner else "wood_fence")
        else:
            d.set(x, 19, z, "moss_block")
d.box(45, 20, 60, 45, 24, 60, "jungle_log")
for a, b, c in [(i, 0, 25) for i in (-1, 1, -2, 2)] + [(0, i, 25) for i in (-1, 1, -2, 2)] + [(3, 0, 24), (-3, 0, 24), (0, 3, 24), (0, -3, 24), (0, 0, 25), (1, 1, 25), (-1, -1, 25), (1, -1, 25), (-1, 1, 25)]:
    d.set(45 + a, c, 60 + b, "jungle_leaves[persistent=true]")
for x in (43, 47):
    for z in (58, 62):
        d.box(x, 21, z, x, 30, z, CHAIN)
d.box(43, 31, 58, 47, 31, 62, lambda x, y, z: CS if x in (43, 47) or z == 60 else None)
d.box(45, 32, 60, 45, 36, 60, CHAIN)
d.box(44, 37, 59, 46, 39, 61, CS)
d.box(45, 38, 59, 45, 38, 61, STEEL)
d.box(43, 40, 58, 47, 40, 60, STEEL)
# The driver's cab, under the girder
d.box(50, GY - 5, 57, 54, GY - 5, 61, STEEL)
d.walls(50, GY - 4, 57, 54, GY - 1, 61, lambda x, y, z: WHITE if y in (GY - 4, GY - 1) or x in (50, 54) and z in (57, 61) else GLASS)
d.box(53, GY - 4, 59, 53, GY, 59, "ladder[facing=west]")
d.box(54, GY - 4, 59, 54, GY - 1, 59, WHITE)
d.set(51, GY - 4, 59, stairs("orange_wool", "east"))
d.set(51, GY - 4, 58, "lever[face=floor,facing=west,powered=false]")
d.set(51, GY - 4, 60, "lever[face=floor,facing=west,powered=false]")
d.loot(53, GY - 4, 60, "tools", "west")
# The winch house on top, over the east leg
d.box(66, GY + 1, 58, 72, GY + 3, 60, lambda x, y, z: "polished_basalt[axis=z]" if 67 < x < 71 and y == GY + 1 else None)
d.box(56, GY + 6, 56, 66, GY + 9, 62, lambda x, y, z: CS if x in (56, 66) or z in (56, 62) else None)
d.box(57, GY + 7, 56, 65, GY + 8, 56, GLASS)
d.box(57, GY + 7, 62, 65, GY + 8, 62, GLASS)
d.box(55, GY + 10, 55, 67, GY + 10, 63, slab(CRANE))
d.box(56, GY + 5, 56, 66, GY + 5, 62, STEEL)
d.box(64, GY + 1, 60, 64, GY + 5, 60, "ladder[facing=north]")
d.box(64, GY + 1, 61, 64, GY + 5, 61, CRANE)
d.box(58, GY + 6, 58, 61, GY + 7, 60, "waxed_exposed_cut_copper")
d.box(62, GY + 6, 58, 62, GY + 7, 60, "gray_wool")
d.loot(57, GY + 6, 57, "treasure", "south")
d.bed(63, GY + 6, 57, "east", "gray")
d.box(66, GY + 6, 59, 66, GY + 7, 59, "air")
for x in range(67, GX2 + 1):                                        # A walk along the top, out to the end
    d.set(x, GY + 5, 59, CRANE)
    for z in (57, 61):
        d.set(x, GY + 6, z, "wood_fence")
    for z in (58, 60):
        d.set(x, GY + 5, z, "iron_trapdoor[facing=north,half=top,open=false]")
d.box(GX2, GY + 6, 57, GX2, GY + 6, 61, "wood_fence")
for x in (GX1, GX2):
    d.set(x, GY + 6, GZ1, LAMP)
    d.set(x, GY + 6, GZ2, LAMP)


# ------------------------------------------------------------------------------------------------ The warehouses, inside

def posts(z1, z2, x_list, levels, top):
    for x in x_list:
        for z in (z1, z2):
            for level in levels:
                last = level == levels[-1]
                d.box(x, level + 1, z, x, level + 4 if not last else top, z, "wood_beam[axis=y]")


def lining(z1, z2, level, dado, plain, height=4):
    """Whitewash or paint on the long walls of one storey, over what the masons left."""
    for x in range(WX1, WX2 + 1):
        for z in (z1, z2):
            for y in range(level + 1, level + height + 1):
                if d.get(x, y, z) == "wall" and WX1 < x < WX2:
                    d.set(x, y, z, dado if y == level + 1 else plain) if z in (35, 47, 34, 48) else None


stair(9, 23, (0, 5, 10), "south")
stair(9, 49, (0, 5, 10), "south")
for level in (0, 5, 10):                                            # Doors through the fire walls
    for z in (34, 47):
        d.box(17, level + 1, z, 18, level + 3, z + 1, "air")
        d.box(17, level, z, 18, level, z + 1, "smooth_stone")
        d.box(16, level + 1, z, 16, level + 4, z + 1, "accent")
        d.box(19, level + 1, z, 19, level + 4, z + 1, "accent")
        d.box(17, level + 4, z, 18, level + 4, z + 1, "accent")
for z in (26, 31, 52, 57):
    for x in (16, 21):
        for level in (0, 5):
            d.box(x, level + 1, z, x, level + 4, z, "wood_beam[axis=y]")
    if z not in (26, 52):
        for level in (0, 5):
            d.box(4, level + 4, z, 25, level + 4, z, log("wood_beam", "x"))
for z in (28, 54):                                                  # Tie beams under both open roofs
    for x in (7, 15, 22):
        d.box(x, 16, z - 5, x, 16, z + 5, log("wood_beam", "z"))
        d.box(x, 17, z, x, 21, z, "wood_beam[axis=y]")
        d.set(x, 15, z, LAMP)


def sacks(x1, z1, x2, z2, y, colours, height=2):
    """A heap of sacks or bales, lower at the edges."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            rim = min(x - x1, x2 - x, z - z1, z2 - z)
            for up in range(min(height, rim + 1 + (x * 3 + z * 5) % 2)):
                d.set(x, y + up, z, colours[(x * 5 + z * 3 + up * 7) % len(colours)])


# North store. Ground floor: rum and oil in barrels; over it spices, which still colour the boards; on top, tea and cotton
def barrels(x, z, length, y=1):
    """A pyramid of barrels lying on their sides."""
    for a in range(length):
        for i, up in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (1, 2)):
            d.set(x + a, y + up, z + i, "barrel[facing=" + ("west" if a % 2 == 0 else "east") + "]")


barrels(19, 23, 5)
barrels(4, 30, 4)
d.box(22, 1, 31, 24, 2, 33, "barrel[facing=up]")
d.set(22, 2, 31, "wood_pressure_plate")
d.box(4, 1, 23, 6, 1, 25, "wood")
d.box(4, 2, 23, 5, 2, 25, "hay_block")
d.loot(24, 1, 27, "warehouse", "west")
d.set(20, 1, 27, "cauldron")
SPICES = (("orange", 19, 23), ("yellow", 22, 23), ("red", 19, 31), ("brown", 22, 31), ("lime", 4, 31))
for colour, x, z in SPICES:                                         # Bins of spice
    d.box(x, 6, z, x + 2, 6, z + 2, lambda a, y, b: "wood" if a in (x, x + 2) and b in (z, z + 2) else colour + "_concrete_powder" if a == x + 1 or b == z + 1 else "wood")
    d.set(x + 1, 7, z + 1, colour + "_concrete_powder")
    d.set(x + 1, 6, z + 1, colour + "_concrete_powder")
for x, z, c in ((18, 28, "orange"), (20, 28, "red"), (21, 29, "yellow"), (23, 28, "orange"), (6, 28, "lime"), (5, 29, "yellow")):
    d.set(x, 6, z, c + "_carpet")
d.set(15, 6, 32, "smooth_quartz")                                   # Scales
d.set(15, 7, 32, "heavy_weighted_pressure_plate")
d.set(14, 6, 32, "barrel[facing=up]")
d.set(14, 7, 32, "white_carpet")
sacks(18, 23, 24, 26, 11, ("white_wool", "white_wool", "light_gray_wool"), 3)
sacks(19, 30, 25, 33, 11, ("brown_wool", "hay_block", "brown_terracotta"), 2)
sacks(4, 31, 7, 33, 11, ("brown_wool", "hay_block"), 2)
d.loot(4, 11, 24, "warehouse", "east")
d.box(5, 12, 23, 7, 12, 23, slab("white_wool"))                     # Somebody slept on the cotton
d.set(5, 11, 23, "white_wool")
d.set(6, 11, 23, "white_wool")
d.set(7, 11, 23, "white_wool")

# Middle store: a whale, on her way to a museum that never got her
d.clear(9, 5, 38, 23, 5, 44)
for x in range(8, 25):
    for z in range(37, 46):
        if (x in (8, 24) or z in (37, 45)) and d.get(x, 6, z) is None:
            d.set(x, 6, z, "wood_fence")
d.set(8, 6, 41, "wood_fence")
BONE = "bone_block[axis=x]"
SPINE = 41
for x in range(10, 21):
    y = 7 if 12 < x < 18 else 6
    d.set(x, y, SPINE, BONE)
    if x % 2 == 0 and 11 < x < 20:                                  # Ribs, closing towards the tail
        reach = 3 if x > 14 else 2
        d.box(x, y, SPINE - reach + 1, x, y, SPINE + reach - 1, "bone_block[axis=z]")
        for side in (-1, 1):
            d.box(x, y - (2 if x < 14 else 3), SPINE + side * reach, x, y - 1, SPINE + side * reach, "bone_block[axis=y]")
            if x > 13:
                d.set(x, y - 3, SPINE + side * (reach - 1), "bone_block[axis=z]")
for z in (39, 40, 42, 43):
    d.set(10 if abs(z - 41) == 1 else 9, 6, z, "bone_block[axis=z]")
d.box(20, 5, 39, 21, 8, 43, lambda x, y, z: "bone_block[axis=y]" if y in (6, 7) or abs(z - 41) < 2 else None)
d.box(22, 6, 40, 24, 6, 42, BONE)
d.box(22, 5, 39, 24, 5, 39, BONE)
d.box(22, 5, 43, 24, 5, 43, BONE)
d.box(22, 4, 39, 24, 4, 43, lambda x, y, z: BONE if z in (39, 43) else None)
d.set(24, 4, 40, "bone_block[axis=z]")
d.set(24, 4, 42, "bone_block[axis=z]")
d.set(24, 4, 41, "bone_block[axis=z]")
d.set(21, 7, 39, BLACK)
d.set(21, 7, 43, BLACK)
for x in (12, 16, 20):
    d.box(x, 9 if x == 20 else 8 if x == 16 else 7, SPINE, x, 9, SPINE, CHAIN)
for x, z, h in ((5, 37, 2), (6, 45, 1), (12, 37, 1), (22, 46, 2)):
    d.box(x, 1, z, x + 1, h, z, "wood")
d.box(4, 1, 45, 5, 2, 46, "hay_block")
d.box(10, 1, 41, 13, 1, 41, "wood")
d.set(10, 2, 41, "bone_block[axis=x]")
d.set(12, 2, 41, "white_candle[candles=3,lit=false]")
d.loot(14, 1, 45, "books", "north")
# Over it: antiquities, half unpacked
def head(x, y, z):
    """A great stone face looking east out of its crate."""
    d.box(x, y, z, x + 2, y + 3, z + 2, "smooth_sandstone")
    d.set(x + 3, y + 1, z + 1, "smooth_sandstone_slab[type=bottom]")
    d.set(x + 3, y + 2, z + 1, stairs("smooth_sandstone", "west"))
    d.set(x + 2, y + 2, z, "chiseled_sandstone")
    d.set(x + 2, y + 2, z + 2, "chiseled_sandstone")
    d.box(x - 1, y + 4, z - 1, x + 2, y + 4, z + 3, slab("smooth_sandstone"))
    for a, b in ((x - 1, z - 1), (x - 1, z + 3), (x + 3, z - 1), (x + 3, z + 3)):
        d.box(a, y, b, a, y + 4, b, "wood_fence")


head(20, 11, 40)
for i, (x, z) in enumerate(((6, 37), (7, 38), (5, 39), (9, 36), (12, 45), (14, 46), (23, 45))):
    d.set(x, 11, z, "decorated_pot[facing=north]" if i % 2 else "decorated_pot[facing=east]")
d.box(9, 11, 41, 13, 11, 42, lambda x, y, z: "cut_sandstone")       # A mummy case with its lid pushed aside
d.box(10, 11, 41, 12, 11, 42, "chiseled_sandstone")
d.box(9, 12, 42, 13, 12, 43, slab("cut_sandstone"))
d.box(9, 11, 43, 13, 11, 43, "hay_block")
d.box(5, 11, 44, 6, 13, 45, lambda x, y, z: "hay_block" if y == 11 else None)
d.set(15, 11, 38, "polished_diorite")
d.set(15, 12, 38, "quartz_pillar[axis=y]")
d.set(15, 13, 38, "quartz_pillar[axis=y]")
d.loot(7, 11, 45, "treasure", "east")
d.box(4, 11, 36, 4, 12, 37, "wood")
d.flight(24, 11, 37, "west", 5, 1, material="wood")
d.clear(20, 15, 37, 23, 15, 37)
for x in (19, 20, 21, 22, 23):
    d.set(x, 16, 38, "wood_fence")
# Under the roof: the loft of the flag maker, with every signal a ship could need
for i, x in enumerate(range(6, 18, 2)):
    c = ("red", "blue", "yellow", "white", "black", "green")[i]
    e = ("white", "yellow", "blue", "red", "orange", "white")[i]
    for z in (38, 44):
        d.box(x, 18, z, x + 1, 19, z, lambda a, y, b: (c if (a + y + (z == 44)) % 2 else e) + "_wool")
        d.set(x, 20, z, "wood_fence")
d.box(4, 20, 38, 25, 20, 38, "wood_fence")
d.box(4, 20, 44, 25, 20, 44, "wood_fence")
d.box(9, 16, 41, 14, 16, 41, "wood")
d.box(9, 17, 41, 14, 17, 41, lambda x, y, z: ("red", "white", "blue", "yellow", "white", "red")[x - 9] + "_carpet")
d.set(15, 16, 41, "loom[facing=west]")
d.set(8, 16, 41, "loom[facing=east]")
d.set(11, 16, 42, stairs("wood", "south"))
d.loot(5, 16, 45, "shop", "east")
for x, z in ((23, 44), (24, 44), (24, 45)):
    d.set(x, 16, z, ("red", "blue", "yellow")[(x + z) % 3] + "_wool")

# South store: the chandler on the quay, the sail loft over him, and the carver of figureheads under the roof
d.box(16, 0, 49, 25, 0, 59, checker("smooth_stone", "polished_andesite"))
d.box(19, 1, 50, 19, 1, 52, "wood")
d.box(20, 1, 52, 22, 1, 52, "wood")
d.set(20, 2, 52, "bell[attachment=floor,facing=south]")
d.set(19, 2, 51, "white_candle[candles=2,lit=false]")
d.box(19, 1, 49, 24, 4, 49, lambda x, y, z: ("wood", "brown_wool", "chiseled_bookshelf[facing=south,slot_1_occupied=true]", "iron_chain[axis=y]", "red_wool", "white_wool", "barrel[facing=south]")[(x * 3 + y * 5) % 7])
for x, z in ((18, 58), (20, 58), (22, 58), (24, 58)):               # Coils of rope, an anchor, lamps
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
        d.set(x + a, 1, z + b, "brown_wool" if (x // 2) % 2 else "hay_block")
    if x != 22:
        d.set(x, 2, z, slab("brown_wool"))
for x in (18, 20, 23):
    d.set(x, 4, 54, "iron_chain[axis=y]")
    d.set(x, 3, 54, LAMP)
d.loot(23, 1, 50, "shop", "south")
d.box(4, 1, 49, 7, 1, 51, "wood")
d.box(4, 2, 49, 6, 3, 50, "barrel[facing=up]")
d.box(4, 1, 57, 8, 1, 59, lambda x, y, z: "barrel[facing=up]" if (x + z) % 2 else "wood")
d.set(5, 2, 58, "barrel[facing=south]")
# Sails, spread over the boards for stitching
for x in range(14, 25):
    for z in range(50, 59):
        if (x - 14) * 0.8 + 50 >= z - 0.5 and d.get(x, 6, z) is None:
            d.set(x, 6, z, "white_carpet" if (x + z) % 5 else "light_gray_carpet")
d.box(4, 6, 57, 7, 6, 59, "white_wool")
d.box(4, 7, 58, 6, 7, 59, "white_wool")
d.set(15, 6, 57, "loom[facing=north]")
d.set(17, 6, 58, stairs("wood", "south"))
d.set(22, 6, 50, "barrel[facing=up]")
d.loot(5, 6, 50, "tools", "south")


def figure(x, y, z, dress, hair, skin="stripped_birch_wood"):
    """A figurehead, leaning out to the east as if there were a bow behind her."""
    d.box(x, y, z, x, y + 1, z, dress + "_concrete")
    d.set(x + 1, y + 1, z, stairs(dress + "_concrete", "west", top=True))
    d.set(x + 1, y + 2, z, dress + "_concrete")
    d.set(x, y + 2, z, stairs(hair + "_wool", "east"))
    d.set(x + 1, y + 3, z, skin)
    d.set(x, y + 3, z, hair + "_wool")
    d.set(x + 1, y + 4, z, slab(hair + "_wool"))


figure(20, 11, 50, "red", "yellow")
figure(20, 11, 58, "blue", "black")
figure(16, 11, 58, "white", "white", "stripped_birch_wood")         # Not painted yet
d.box(15, 11, 53, 18, 11, 53, "wood")
d.set(16, 12, 53, "stripped_birch_log[axis=x]")
d.set(17, 12, 53, "stripped_birch_log[axis=x]")
d.set(18, 12, 53, "stonecutter[facing=south]")
for x, z in ((15, 55), (16, 56), (18, 55), (14, 54)):
    d.set(x, 11, z, "leaf_litter[facing=north,segment_amount=3]")
d.box(23, 11, 49, 25, 11, 50, "stripped_birch_log[axis=x]")
d.box(24, 12, 49, 25, 12, 49, "stripped_birch_log[axis=x]")
for i, x in enumerate((4, 5, 6)):
    d.set(x, 11, 59, ("red", "blue", "yellow")[i] + "_concrete_powder")
d.loot(4, 11, 50, "tools", "east")
d.box(4, 11, 52, 4, 11, 56, stairs("wood", "west", top=True))
for z, c in ((52, "white"), (54, "red"), (55, "blue")):
    d.set(4, 12, z, c + "_candle[candles=2,lit=false]")

# ------------------------------------------------------------------------------------------------ Customs house, inside

INSIDE = lambda y1, y2, dado, plain: [d.set(x, y, z, dado if y == y1 else plain) for x in range(KX1 + 1, KX2) for z in range(KZ1 + 1, KZ2) for y in range(y1, y2 + 1)
                                      if (x in (KX1 + 1, KX2 - 1) or z in (KZ1 + 1, KZ2 - 1)) and all(d.get(a, y, b) in ("wall", "accent", "foundation", "trim") for a, b in
                                      [(x + (x == KX2 - 1) - (x == KX1 + 1), z), (x, z + (z == KZ2 - 1) - (z == KZ1 + 1))])]
INSIDE(1, K1 - 1, "green_terracotta", PLASTER)
INSIDE(K1 + 1, K2 - 1, "wood", WHITE)
d.box(6, 0, 68, 24, 0, 84, checker("smooth_quartz", "polished_deepslate", 2))
d.box(14, 1, 85, 16, 4, 86, "air")
d.box(14, 0, 85, 16, 0, 86, "smooth_quartz")
d.box(14, 1, 86, 16, 1, 86, stairs("trim", "south"))
d.box(25, 1, 75, 26, 4, 77, "air")
d.box(25, 0, 75, 26, 0, 77, "smooth_quartz")
# The stairs to the Long Room, wide enough for a captain with a complaint
d.flight(14, 1, 78, "north", K1, 3, material="trim", under="smooth_quartz")
for x in (13, 17):
    for i in range(K1):
        d.set(x, i + 1, 78 - i, "smooth_quartz")
        d.box(x, 1, 78 - i, x, i + 1, 78 - i, "smooth_quartz")
        d.set(x, i + 2, 78 - i, "trim_wall") if i + 2 <= K1 + 1 else None
d.box(13, K1, 72, 13, K1, 78, "smooth_quartz")
d.box(17, K1, 72, 17, K1, 78, "smooth_quartz")
for z in range(73, 80):
    for x in (13, 17):
        d.set(x, K1 + 1, z, "trim_wall")
d.box(13, K1 + 1, 79, 17, K1 + 1, 79, "trim_wall")
d.box(13, K1, 79, 17, K1, 79, "smooth_quartz")
# West: the weigh house. A balance as tall as the room
d.box(11, 1, 68, 11, 5, 84, lambda x, y, z: PLASTER if y > 1 else "green_terracotta")
d.box(11, 1, 80, 11, 4, 82, "air")
d.box(8, 1, 74, 8, 5, 74, "polished_basalt[axis=y]")
d.box(8, 5, 70, 8, 5, 78, "waxed_cut_copper")
for z in (70, 78):
    d.box(8, 3, z, 8, 4, z, CHAIN)
    d.box(7, 2, z - 1, 9, 2, z + 1, slab("waxed_exposed_cut_copper"))
d.box(7, 3, 69, 9, 3, 70, "barrel[facing=up]")
d.set(8, 3, 70, CHAIN)
d.box(7, 3, 77, 9, 3, 77, STEEL)
d.box(6, 1, 82, 8, 2, 84, "barrel[facing=up]")
d.loot(9, 1, 68, "office", "south")
# North: the cage, where they kept what they had taken
d.box(12, 1, 70, 24, 5, 70, lambda x, y, z: BARS if 1 < y < 5 else STEEL)
d.box(20, 1, 70, 20, 2, 70, "air")
d.set(20, 3, 70, STEEL)
d.box(12, 0, 68, 24, 0, 69, "polished_deepslate")
d.set(13, 1, 68, "decorated_pot[facing=south]")
d.box(15, 1, 68, 15, 2, 68, "purple_wool")
d.set(16, 1, 68, "red_wool")
d.set(17, 1, 68, "jukebox")
d.set(18, 1, 68, "carved_pumpkin[facing=south]")
d.set(19, 1, 68, "bell[attachment=floor,facing=south]")
d.box(22, 1, 68, 22, 1, 68, "potted_wither_rose")
d.loot(23, 1, 68, "treasure", "south")
d.loot(24, 1, 69, "armory", "west")
d.set(21, 1, 68, "white_banner[rotation=8]")
# East: the queue, and the hatch where one waited to be called
d.box(20, 1, 80, 24, 1, 80, stairs("dark_oak", "south", top=True))
d.box(20, 2, 80, 24, 2, 80, lambda x, y, z: BARS if x != 22 else None)
d.box(20, 3, 80, 24, 5, 80, "dark_oak_planks")
d.box(19, 1, 80, 19, 5, 84, "dark_oak_planks")
d.box(19, 1, 82, 19, 2, 82, "air")
d.box(23, 1, 84, 24, 2, 84, "bookshelf")
d.set(22, 1, 82, stairs("green_wool", "south"))
d.loot(24, 1, 82, "office", "west")
bench(24, 72, 24, 73, "west", material="dark_oak")
bench(18, 72, 20, 72, "south", material="dark_oak")
for x, z in ((15, 82), (8, 81), (21, 76), (16, 71)):
    d.set(x, 5, z, LAMP)
# The Long Room: a counter all the way round, clerks inside it, a compass in the floor
d.box(6, K1, 68, 24, K1, 84, lambda x, y, z: d.get(x, y, z) if d.get(x, y, z) != "floor" else "dark_oak_planks" if (x + z) % 2 else "floor")
for a in range(-3, 4):                                              # The compass rose
    for b in range(-3, 4):
        if d.get(21 + a, K1, 76 + b):
            star = a == 0 or b == 0 or abs(a) == abs(b) and abs(a) < 3
            if abs(a) + abs(b) < 5:
                d.set(21 + a, K1, 76 + b, ("red_terracotta" if b < 0 and a == 0 else "blue_terracotta" if a == 0 or b == 0 else "yellow_terracotta") if star else "smooth_quartz")
for x1, z1, x2, z2 in ((8, 70, 22, 70), (8, 70, 8, 82), (8, 82, 22, 82)):
    d.box(x1, K1 + 1, z1, x2, K1 + 1, z2, "dark_oak_planks")
    d.box(x1, K1 + 2, z1, x2, K1 + 2, z2, lambda x, y, z: slab("dark_oak") if (x + z) % 4 else "green_carpet")
for x, z in ((8, 76), (15, 82), (15, 70), (20, 70)):
    d.box(x, K1 + 1, z, x, K1 + 2, z, "air")
for x, z, f in ((11, 69, "south"), (18, 69, "south"), (7, 73, "east"), (7, 79, "east"), (11, 83, "north"), (19, 83, "north")):
    d.set(x, K1 + 1, z, stairs("green_wool", opposite(f)))
for x, z in ((6, 68), (24, 68), (6, 84), (24, 84)):
    d.box(x, K1 + 1, z, x, K1 + 4, z, "bookshelf")
d.box(12, K1 + 1, 68, 18, K1 + 3, 68, lambda x, y, z: "bookshelf" if x % 3 else "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_4_occupied=true]")
for x in (10, 20):
    for z in (73, 80):
        d.box(x, K1 + 1, z, x, K2 - 1, z, "quartz_pillar[axis=y]")
        d.set(x, K1 + 1, z, "smooth_quartz")
        d.set(x, K2 - 1, z, "chiseled_quartz_block")
for x, z in ((15, 75), (15, 81), (22, 76)):                         # Chandeliers
    d.box(x, K2 - 3, z, x, K2 - 1, z, CHAIN)
    d.set(x, K2 - 4, z, LAMP)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(x + a, K2 - 4, z + b, "waxed_exposed_copper_grate")
d.loot(7, K1 + 1, 82, "office", "east")
d.set(24, K1 + 1, 72, "lectern[facing=west]")
d.set(24, K1 + 1, 80, "potted_fern")
bench(24, 74, 24, 78, "west", y=K1 + 1, material="dark_oak")
# Up under the roof, then up into the lantern
d.flight(6, K1 + 1, 74, "south", 8, 1, material="wood", under="wood")
d.flight(9, K2 + 1, 76, "east", 7, 1, material="wood")
d.clear(9, K2 + 2, 76, 15, K2 + 6, 76)
for i in range(7):
    d.set(9 + i, K2 + 1 + i, 76, stairs("wood", "east"))
    d.clear(9 + i, K2 + 2 + i, 76, 9 + i, K2 + 5 + i, 76)
for z in (71, 81):                                                  # Models of all the ships that ever paid
    for x in range(10, 22, 4):
        d.box(x, K2 + 1, z, x + 2, K2 + 1, z, "wood")
        d.set(x, K2 + 2, z, stairs("dark_oak", "east", top=True))
        d.set(x + 1, K2 + 2, z, "dark_oak_planks" if x != 14 else "red_concrete")
        d.set(x + 2, K2 + 2, z, stairs("dark_oak", "west", top=True))
        d.set(x + 1, K2 + 3, z, "wood_fence")
d.box(20, K2 + 1, 75, 21, K2 + 2, 78, "bookshelf")
d.loot(22, K2 + 1, 74, "books", "west")
d.set(17, RT + 1, 76, "wood_fence")                                 # The telescope
d.set(17, RT + 2, 76, "waxed_lightning_rod[facing=east]")

# ------------------------------------------------------------------------------------------------ Harbour master's tower, inside

RING = [(2, 1), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0),
        (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1), (2, 0)]
for level, block in ((0, "paving_2"), (8, "floor"), (16, "floor"), (25, "wood")):
    d.cylinder(MX, level, MZ, 4.1, level, block)
for y in range(1, 26):                                              # The weight of the time ball hangs in the well of the stairs
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            d.set(MX + a, y, MZ + b, CHAIN if (a, b) == (0, 0) else "wood_beam[axis=y]" if a and b else "wood_fence")
d.box(MX, 9, MZ, MX, 10, MZ, "waxed_exposed_copper")
d.box(MX - 1, 25, MZ - 1, MX + 1, 25, MZ + 1, "wood")
for i in range(25):
    a, b = RING[i % 16]
    na, nb = RING[(i + 1) % 16]
    going = "east" if na > a else "west" if na < a else "south" if nb > b else "north"
    pa, pb = RING[(i - 1) % 16]
    going = going if (a - pa, b - pb) == (na - a, nb - b) else "east" if a > pa else "west" if a < pa else "south" if b > pb else "north"
    d.clear(MX + a, i + 2, MZ + b, MX + a, i + 4, MZ + b)
    d.set(MX + a, i + 1, MZ + b, stairs("wood", going))
d.box(13, 1, 11, 13, 2, 11, "air")                                  # The door, under a little hood
d.door(13, 1, 11, "west", open=True)
for z in (10, 12):
    d.box(14, 1, z, 14, 3, z, "trim_wall")
d.box(14, 4, 10, 14, 4, 12, slab("roof"))
d.box(14, 0, 10, 16, 0, 12, "paving_2")
d.set(8, 1, 7, "barrel[facing=up]")                                 # Below: brooms, boots and the tide book
d.set(8, 2, 7, "white_candle[candles=2,lit=false]")
d.loot(7, 1, 7, "office", "south")
d.set(9, 1, 7, stairs("green_wool", "north"))
d.set(8, 1, 15, "cauldron")
d.set(7, 1, 15, "decorated_pot[facing=north]")
for x, z, c in ((8, 15, "red"), (7, 15, "yellow"), (9, 15, "blue"), (8, 7, "white"), (9, 7, "orange")):   # Flags in their lockers
    d.set(x, 9, z, "wood")
    d.set(x, 10, z, c + "_wool")
d.bed(11, 17, 9, "north", "blue")                                   # The room of the man who drops the ball
d.set(8, 17, 7, "smoker[facing=south,lit=false]")
d.set(7, 17, 7, "barrel[facing=south]")
d.loot(8, 17, 15, "home", "north")
d.set(7, 17, 15, "bookshelf")
d.set(9, 17, 15, "bookshelf")
d.box(8, 26, 15, 8, 27, 15, "air")                                  # On top: charts, a chair that turns, and the way out to the gallery
d.box(11, 26, 10, 11, 26, 12, stairs("dark_oak", "east", top=True))
d.set(11, 27, 10, "white_carpet")
d.set(11, 27, 12, "bell[attachment=floor,facing=west]")
d.set(10, 26, 11, stairs("red_wool", "west"))
d.loot(8, 26, 8, "treasure", "south")
d.set(9, 26, 8, "cartography_table")
d.set(8, 29, 12, LAMP)
for a, b in ((-5, 3), (5, 3)):
    d.set(MX + a, 26, MZ + b, "wood_fence")
    d.set(MX + a, 27, MZ + b, "waxed_lightning_rod[facing=south]")

# ------------------------------------------------------------------------------------------------ Lifeboat house, inside

d.box(LX1 + 1, 0, LZ1 + 1, LX2, 0, LZ2 - 1, "floor")
for z in (9, 12):
    d.box(20, 0, z, LX2 + 1, 0, z, "polished_blackstone")
for x in (22, 25, 28):                                              # The cradle, and the boat that was always ready
    d.box(x, 1, 9, x, 1, 12, log("wood_beam", "z"))
d.box(20, 1, 10, 30, 1, 11, log("wood_beam", "x"))
for x in range(20, 32):
    for z in range(8, 14):
        wide = 2.6 * (1 - max(0, (abs(x - 25.5) - 1.5) / 5.2) ** 2.4)
        off = abs(z - 10.5)
        for y in (2, 3, 4):
            if off <= wide - (y == 2) * 0.9:
                rim = off + 1 > wide or x in (20, 31)
                d.set(x, y, z, "blue_concrete" if y == 2 else ("orange_concrete" if y == 3 else WHITE) if rim else None)
for x in (23, 25, 27):
    d.box(x, 3, 9, x, 3, 12, slab("wood", top=True))
d.box(22, 3, 10, 22, 4, 11, "orange_wool")
d.box(29, 3, 10, 29, 4, 11, "orange_wool")
d.box(24, 5, 8, 27, 5, 8, "wood_log[axis=x]")                       # Oars, laid along her side
d.loot(24, 3, 10, "medical", "east")
d.box(24, 1, 14, 24, 4, 14, "scaffolding[bottom=false,distance=0]")
for x in range(22, 31, 2):                                          # Oilskins on their pegs, boots under them
    d.set(x, 2, 15, "yellow_wall_banner[facing=north]")
    d.set(x + 1, 1, 15, stairs("wood", "south"))
d.box(18, 4, 6, 20, 4, 15, "floor")                                 # A gallery for the watch: bunks and a kettle
d.box(20, 5, 6, 20, 5, 14, "wood_fence")
d.box(20, 1, 15, 20, 4, 15, "ladder[facing=north]")
d.set(20, 5, 15, "ladder[facing=north]")
d.bed(18, 5, 8, "north", "yellow")
d.bed(18, 5, 11, "north", "orange")
d.loot(18, 5, 13, "kitchen", "east")
d.set(18, 5, 14, "smoker[facing=east,lit=false]")
d.set(18, 1, 7, "smithing_table")
d.set(18, 1, 8, "barrel[facing=up]")
d.box(18, 1, 10, 18, 2, 12, "orange_wool")
d.set(18, 1, 14, "bell[attachment=floor,facing=east]")
d.box(19, 1, 16, 19, 2, 16, "air")
d.door(19, 1, 16, "north", open=True)
d.box(18, 3, 16, 20, 3, 16, "trim")
d.box(18, 4, 17, 20, 4, 17, slab("trim"))
d.box(19, 0, 17, 19, 0, 21, "paving_2")

# ------------------------------------------------------------------------------------------------ The tavern, inside

def hollow(x, y, z):
    return upturned(x, y, z, -1.1) and x > VX1 + 1 and d.get(x, y, z) is None


LOFT = 77
for x in range(LOFT, VX2):                                          # A loft over the forward half
    for z in range(VZ - 9, VZ + 10):
        if hollow(x, 5, z):
            d.set(x, 5, z, "floor")
for x in range(LOFT, VX2, 4):
    for z in range(VZ - 9, VZ + 10):
        if d.get(x, 4, z) is None and d.get(x, 5, z) == "floor":
            d.set(x, 4, z, log("wood_beam", "z"))
for z in range(VZ - 9, VZ + 10):
    if d.get(LOFT, 5, z) == "floor":
        d.set(LOFT, 6, z, "wood_fence")
d.flight(72, 1, 83, "east", 5, 2, material="wood")
d.clear(77, 6, 83, 77, 7, 84)
d.box(66, 0, 77, 76, 0, 79, "red_terracotta")
# The bar is a rowing boat that was sawn in half
d.box(68, 1, 75, 76, 1, 75, WHITE)
d.set(67, 1, 75, stairs(WHITE, "east", top=True))
d.set(77, 1, 75, stairs(WHITE, "west", top=True))
d.box(67, 2, 75, 77, 2, 75, slab("dark_oak"))
d.set(66, 2, 75, slab(RED))
d.set(78, 2, 75, slab(RED))
d.box(70, 1, 72, 78, 1, 72, "barrel[facing=south]")
d.box(70, 2, 72, 78, 2, 72, lambda x, y, z: ("green_stained_glass", "barrel[facing=south]", "brown_stained_glass", "chiseled_bookshelf[facing=south]")[x % 4])
d.box(70, 3, 72, 78, 3, 72, slab("dark_oak"))
d.box(66, 1, 73, 66, 2, 73, "barrel[facing=east]")
d.set(77, 1, 73, "smoker[facing=west,lit=false]")
d.set(77, 1, 74, "cauldron")
d.loot(75, 1, 73, "kitchen", "south")
for x in (69, 71, 73, 75):
    d.set(x, 1, 76, "wood_fence")
    d.set(x, 2, 76, "wood_pressure_plate")
for x, z in ((68, 81), (72, 80), (76, 80), (80, 78), (82, 81)):     # Tables out of barrels
    d.set(x, 1, z, "barrel[facing=up]")
    d.set(x, 2, z, slab("dark_oak"))
    for a, f in ((-1, "west"), (1, "east")):
        d.set(x + a, 1, z, stairs("wood", f))
d.box(84, 1, 74, 86, 11, 74, "wall")                                # The hearth, with the best chairs of the house
d.box(84, 1, 75, 86, 4, 75, "wall")
d.box(85, 1, 75, 85, 2, 75, "campfire[facing=south,lit=false]")
d.set(85, 2, 75, "air")
d.set(85, 3, 75, "trim")
d.set(83, 1, 77, stairs("red_wool", "west"))
d.set(86, 1, 78, stairs("red_wool", "east"))
d.set(84, 1, 79, "brown_carpet")
d.set(85, 1, 77, "brown_carpet")
d.set(84, 1, 77, "brown_carpet")
d.box(80, 1, 83, 82, 1, 83, "note_block")                           # A piano, for want of a better word
d.box(80, 2, 83, 82, 2, 83, slab("dark_oak"))
d.set(81, 1, 82, stairs("dark_oak", "north"))
d.set(66, 3, 82, "target")
d.set(66, 2, 82, "wood")
d.set(66, 1, 82, "wood")
# The old steering wheel, with lamps on its spokes, hangs from the keel
for a in range(-3, 4):
    for b in range(-3, 4):
        far = math.hypot(a, b)
        if 1.7 < far < 2.9 or a == 0 or b == 0:
            d.set(71 + a, 8, 78 + b, LAMP if far == 3 else "dark_oak_planks" if a == b == 0 else "dark_oak_fence")
d.box(71, 9, 78, 71, 12, 78, CHAIN)
d.box(74, 1, 85, 75, 3, 85, "air")                                  # The door to the street
d.clear(73, 1, 86, 76, 3, 86)
d.box(73, 1, 85, 73, 3, 85, "trim")
d.box(76, 1, 85, 76, 3, 85, "trim")
d.box(74, 3, 85, 75, 3, 85, "trim")
d.door(74, 1, 85, "north", open=True)
d.door(75, 1, 85, "north", hinge="right", open=True)
d.box(73, 0, 86, 76, 0, 89, "paving_2")
for x in (72, 77):
    d.box(x, 1, 87, x, 3, 87, "wood_log")
d.box(72, 4, 87, 77, 4, 88, slab("roof"))
# Upstairs: hammocks for sailors between ships, the landlord's bed behind a sail
for i, z in enumerate((74, 76, 80, 82)):
    x = 80 if i % 3 else 79
    d.set(x, 6, z, "wood_fence")
    d.set(x, 7, z, "wood_fence")
    d.set(x + 3, 6, z, "wood_fence")
    d.set(x + 3, 7, z, "wood_fence")
    d.box(x + 1, 6, z, x + 2, 6, z, slab(("white", "light_gray", "brown", "light_blue")[i] + "_wool", top=True))
d.box(85, 6, 76, 85, 8, 77, "white_wool")
d.box(85, 6, 79, 85, 8, 80, "white_wool")
d.bed(87, 6, 78, "north", "green")
d.loot(88, 6, 78, "home", "west")
d.loot(80, 6, 78, "shop", "west")
d.box(82, 6, 78, 82, 14, 78, "wood_log")                            # The mast goes up through her bottom, and so can you
d.box(81, 6, 78, 81, 14, 78, "ladder[facing=west]")
d.clear(81, 15, 78, 81, 16, 78)
d.clear(80, 15, 78, 80, 16, 78)
d.box(82, 15, 78, 82, 18, 78, "wood_fence")
d.set(82, 19, 78, LAMP)
for x in range(66, 81, 3):                                          # A rail of rope along the keel
    for z in (76, 80):
        y = max(y for y in range(4, 16) if d.get(x, y, z)) + 1
        d.set(x, y, z, "wood_fence")
# The sign on the square: a tankard, brimming
d.box(62, 1, 83, 62, 7, 83, "wood_log")
d.box(60, 8, 83, 62, 8, 83, log("wood_log", "x"))
d.set(60, 7, 83, CHAIN)
d.box(59, 4, 83, 60, 5, 84, "yellow_terracotta")
d.box(59, 6, 83, 60, 6, 84, "white_wool")

# The way the brandy came in: a hole in the steps of the dock, a room under the lane, a ladder behind the bar
d.box(54, -4, 66, 67, -4, 67, "foundation")
d.dig(54, -3, 66, 54, -1, 67)
d.dig(55, -3, 66, 57, -2, 67)
d.dig(58, -3, 66, 67, -1, 67)
for x in range(58, 68, 3):
    for z in (65, 68):
        d.box(x, -3, z, x, -1, z, "wood_beam[axis=y]")
d.box(54, -2, 66, 54, -2, 66, "wood_trapdoor[facing=east,half=bottom,open=true]")
d.box(63, -4, 64, 72, -4, 69, "foundation")
d.dig(64, -3, 65, 71, -1, 68)
d.box(63, 0, 64, 72, 0, 69, "cobbles")
for x, z, h in ((71, 65, 2), (71, 66, 2), (71, 67, 1), (70, 65, 1), (69, 65, 2), (64, 65, 1)):
    d.box(x, -3, z, x, -4 + h, z, "barrel[facing=up]")
d.set(66, -3, 65, "barrel[facing=south]")
d.set(66, -2, 65, "white_candle[candles=3,lit=false]")
d.loot(71, -2, 67, "treasure", "west")
d.loot(64, -3, 68, "armory", "east")
d.box(69, -4, 69, 70, -4, 73, "foundation")
d.dig(69, -3, 69, 69, -1, 73)
d.box(69, -3, 74, 69, 0, 74, "foundation")
d.box(69, -3, 73, 69, 0, 73, "ladder[facing=north]")
d.set(69, 1, 73, "wood_trapdoor[facing=south,half=bottom,open=true]")

# ------------------------------------------------------------------------------------------------ Over and into the containers

def rungs(x, y1, y2, z, facing):
    d.box(x, y1, z, x, y2, z, f"ladder[facing={facing}]")


rungs(67, 1, 8, 51, "south")
d.box(73, 8, 41, 73, 8, 49, "wood")                                 # Planks from box to box
for z in (44, 46):
    d.set(74, 9, z, "wood_fence") if d.get(74, 8, z) else None
d.box(82, 5, 41, 82, 5, 42, "wood")
rungs(82, 6, 8, 41, "east")
rungs(82, 9, 12, 42, "west")
d.box(88, 12, 44, 89, 12, 45, "wood")
d.box(88, 5, 54, 91, 5, 54, "wood")
rungs(89, 6, 12, 54, "south")
rungs(79, 1, 8, 61, "east")
d.box(69, 8, 61, 70, 8, 61, "wood")
rungs(69, 9, 12, 61, "east")
# A home, high up, with a view of the water
d.bed(67, 10, 41, "west", "purple")
d.loot(66, 10, 42, "home", "east")
d.set(68, 10, 42, "crafting_table")
d.set(69, 10, 41, "red_carpet")
d.set(70, 10, 41, "red_carpet")
for x, z, plant in ((66, 41, "potted_cactus"), (66, 43, "potted_fern"), (71, 40, "potted_red_tulip")):
    d.set(x, 13, z, plant)
d.box(68, 13, 41, 69, 13, 42, "white_wool")
d.set(68, 14, 41, slab("white_wool"))
d.set(70, 13, 42, stairs("light_blue_wool", "west"))
d.set(71, 13, 42, "barrel[facing=up]")
# Hammers and oil
d.box(76, 2, 42, 80, 2, 42, lambda x, y, z: ("smithing_table", "barrel[facing=up]", "crafting_table", "anvil[facing=east]", "barrel[facing=up]")[x - 76])
d.loot(80, 2, 41, "tools", "west")
# What nobody had dared to declare: an idol of gold, in straw
d.set(89, 6, 41, "chiseled_sandstone")
d.set(89, 7, 41, "gold_block")
d.set(89, 6, 42, "hay_block")
d.set(88, 6, 42, "hay_block")
d.loot(88, 6, 41, "treasure", "west")
# Seedlings under lamps
d.box(84, 2, 47, 84, 2, 52, lambda x, y, z: "moss_block" if z % 2 else "farmland[moisture=7]")
for z, plant in ((47, "azalea"), (48, "wheat[age=7]"), (49, "fern"), (50, "wheat[age=5]"), (51, "azalea"), (52, "beetroots[age=3]")):
    d.set(84, 3, z, plant)
d.loot(85, 2, 47, "kitchen", "south")
# The band practised in here
d.set(89, 6, 61, "jukebox")
d.set(90, 6, 61, "note_block")
d.set(90, 6, 59, stairs("orange_wool", "east"))
d.set(90, 6, 58, stairs("orange_wool", "east"))
d.set(89, 6, 60, "magenta_carpet")
d.loot(90, 6, 57, "home", "west")
# And forty-eight dozen ducks from across the town
for x in range(73, 78):
    for z in (61, 62):
        if (x, z) not in ((73, 61), (74, 61)):
            d.set(x, 2, z, "yellow_concrete")
            d.set(x, 3, z, stairs("yellow_concrete", "west") if (x + z) % 2 else slab("orange_concrete"))
d.set(70, 1, 62, "yellow_concrete")
d.set(70, 2, 62, slab("yellow_concrete"))
d.set(86, 13, 41, stairs("wood", "west"))                           # The lookout on the tallest stack
d.set(86, 13, 42, "barrel[facing=up]")
d.loot(90, 13, 47, "warehouse", "south")

# ------------------------------------------------------------------------------------------------ Afloat

def afloat(at, x1, x2, z, beam, low, high, bottom, side, deck="wood", bluff=0.35, bow=0.55):
    """A small vessel with her bow to the east: hull from layer `low` up to `high`, a deck on `high` and dry inside.
    `at` turns her: it takes (x, z) along and across, and returns the real place. Returns the test for being inboard."""
    long = x2 - x1

    def aboard(x, y, w):
        u = (x - x1) / long
        if u < 0 or u > 1:
            return False
        fore = 1 - max(0, (u - bow) / (1 - bow)) ** 2.2
        aft = 1 - bluff * max(0, (0.25 - u) / 0.25) ** 2
        return abs(w) <= beam * fore * aft * (1 if y > low else 0.72) + 0.2
    for x in range(x1, x2 + 1):
        for w in range(-math.ceil(beam) - 1, math.ceil(beam) + 2):
            px, pz = at(x, z + w)
            for y in range(low, high + 1):
                if aboard(x, y, w):
                    rim = y == low or not all(aboard(x + a, y, w + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    d.set(px, y, pz, (bottom if y < 0 else side) if rim else deck if y == high else "air" if y <= 0 else None)
            if aboard(x, high, w) and not all(aboard(x + a, high, w + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                d.set(px, high + 1, pz, slab("wood"))
    return aboard


straight = lambda x, z: (x, z)
north = lambda x, z: (z, 200 - x)                                   # For boats that point to the north, given x = 200 - z

# The tug, always first out and last in
afloat(straight, 38, 54, 14, 2.9, -3, 0, OXIDE, BLACK, bow=0.72)
d.box(42, 1, 12, 49, 3, 16, lambda x, y, z: ("wood" if y < 2 or (x + z) % 2 else GLASS) if x in (42, 49) or z in (12, 16) else None)
d.box(42, 4, 12, 49, 4, 16, "wood")
d.box(46, 5, 12, 49, 7, 16, lambda x, y, z: (WHITE if y == 5 or x in (46, 49) and z in (12, 16) else GLASS if y == 6 else WHITE) if x in (46, 49) or z in (12, 16) else None)
d.box(45, 8, 11, 50, 8, 17, slab("wood"))
d.box(46, 5, 14, 46, 6, 14, "air")
d.box(42, 1, 14, 42, 2, 14, "air")
d.box(43, 5, 13, 44, 9, 15, lambda x, y, z: BLACK if y == 9 else RED if y == 7 else "yellow_terracotta")
d.box(41, 1, 13, 41, 5, 13, "ladder[facing=west]")
d.box(42, 5, 13, 42, 5, 13, "air")
d.set(48, 5, 14, "dark_oak_fence")
d.set(48, 6, 14, "dark_oak_trapdoor[facing=west,half=bottom,open=true]")
d.loot(48, 5, 13, "tools", "west")
d.bed(48, 1, 13, "west", "red")
d.set(48, 1, 15, "smoker[facing=west,lit=false]")
d.set(47, 1, 15, "barrel[facing=up]")
d.loot(44, 1, 15, "home", "north")
d.set(39, 1, 14, "polished_blackstone_wall")                        # Towing bitts, coils, tyres along her side
d.set(40, 1, 15, "brown_wool")
d.set(52, 1, 14, "polished_blackstone_wall")
d.box(49, 9, 14, 49, 13, 14, "wood_fence")
d.set(49, 12, 14, LAMP)
for x in (40, 43, 46, 49):
    d.set(x, 0, 18 if d.get(x, 0, 17) in (BLACK, "air") else 17, "black_wool")
    d.set(x, 0, 11 if d.get(x, 0, 11) == "air" else 10, "black_wool")
d.box(46, 0, 17, 46, 0, 19, "wood")                                 # A plank from the caisson
d.box(45, 1, 20, 47, 1, 20, "air")
d.box(51, -2, 13, 52, -1, 15, "wood")                               # Her hold, by a hatch in the foredeck
d.box(50, -2, 14, 50, 0, 14, "ladder[facing=west]")
d.box(43, -2, 13, 45, -2, 15, "waxed_exposed_cut_copper")
d.loot(48, -2, 13, "warehouse", "south")
d.set(41, -2, 14, "coal_block")
# The coal barge, under the grab
afloat(straight, 58, 74, 8, 3.1, -3, 0, "wood", "wood", bluff=0.1)
d.box(60, -1, 6, 70, 0, 10, lambda x, y, z: "coal_block" if y < 0 or (x * 7 + z * 5) % 4 else "air")
for x in range(60, 71):
    for z in range(6, 11):
        if abs(x - 67) * 0.7 + abs(z - 8) < 2.6 - (x < 64):
            d.set(x, 1, z, "coal_block")
d.box(65, 1, 8, 65, 3, 8, "air")
d.box(72, 1, 7, 72, 1, 9, "wood")
d.box(59, 0, 5, 59, 0, 5, "wood")
d.box(60, 0, 4, 60, 0, 5, "wood")
# Three fishing boats round a jetty in the arm of the basin
d.box(82, 0, 22, 83, 0, 37, slab("wood", top=True))
for z in range(22, 38, 5):
    for x in (81, 84):
        d.box(x, -4, z, x, 1, z, "wood_log")
for k, (x, z1, colour, house_) in enumerate(((78, 25, "green", "white"), (87, 23, "light_blue", "yellow"), (87, 32, "red", "white"))):
    long = 9 if k < 2 else 6
    afloat(north, 200 - z1 - long, 200 - z1, x, 1.9, -2, 0, "wood", colour + "_concrete")
    if k < 2:
        d.box(x - 1, 1, z1 + 5, x + 1, 2, z1 + 6, lambda x, y, z: house_ + "_concrete" if y == 1 else GLASS)
        d.box(x - 1, 3, z1 + 5, x + 1, 3, z1 + 6, slab("wood"))
        d.box(x, 1, z1 + 3, x, 6, z1 + 3, "wood_fence")
        d.set(x, 6, z1 + 4, "wood_fence")
        d.box(x, 4, z1 + 4, x, 5, z1 + 4, CHAIN)
    d.set(x, 1, z1 + (8 if k < 2 else 4), "barrel[facing=up]")
    d.set(x, 1, z1 + 2, "brown_wool" if k else "light_blue_wool")
    step = 1 if x < 82 else -1
    d.box(x + 2 * step, 0, z1 + 4, x + 3 * step, 0, z1 + 4, slab("wood", top=True))
d.loot(78, 1, 32, "kitchen", "north")
for x, z in ((62, 15), (75, 17), (79, 8)):                          # Buoys
    d.set(x, -1, z, "orange_concrete")
    d.set(x, 0, z, "orange_concrete")
    d.set(x, 1, z, "wood_fence")
    d.set(x, 2, z, LAMP)
for x, z, f in ((62, 5, "south"), (80, 5, "south"), (36, 5, "south"), (91, 14, "west"), (73, 29, "east"), (70, 19, "north"), (91, 30, "west")):
    d.box(x, -3, z, x, 0, z, f"ladder[facing={f},waterlogged=true]")
    d.set(x, 0, z, f"ladder[facing={f}]")

# ------------------------------------------------------------------------------------------------ The north quay

# A lifting bridge over the way to the sea
d.box(50, 0, 2, 60, 0, 3, lambda x, y, z: "wood" if x != 55 else slab("wood", top=True))
for x in (49, 61):
    out = 1 if x < 55 else -1
    for z in (1, 4):
        d.box(x, 1, z, x, 7, z, "wood_beam[axis=y]")
        d.box(x - 5 * out, 8, z, x + 5 * out, 8, z, log("wood_beam", "x"))
        d.box(x + 5 * out, 1, z, x + 5 * out, 7, z, CHAIN)
        d.set(x + 5 * out, 0, z, "wood")
        for i in (2, 3, 4):
            d.set(x + i * out, 1, z, "wood_fence")
            d.set(x + i * out, 0, z, slab("wood", top=True))
        d.set(x + out, 1, z, "wood_fence")
        d.set(x + out, 0, z, slab("wood", top=True))
    d.box(x, 7, 1, x, 7, 4, log("wood_beam", "z"))
    d.box(x - 5 * out, 6, 1, x - 4 * out, 8, 4, "trim")             # Counterweights
    d.set(x, 8, 2, "wood")
    d.set(x, 8, 3, "wood")
# The old crane, older than everything round it: a tall wooden house with a wheel for two men to walk in
CX1, CX2 = 37, 43
d.box(CX1, 0, 0, CX2, 0, 4, "floor")
for y in range(1, 13):
    for x in range(CX1, CX2 + 1):
        for z in range(0, 5):
            if x in (CX1, CX2) or z in (0, 4):
                post = x in (CX1, CX2) and z in (0, 4) or y in (5, 6, 12) or x == 40 and z == 0
                d.set(x, y, z, "foundation" if y < 3 else "wood_beam[axis=y]" if post else "wood")
d.box(CX1 - 1, 5, 0, CX2 + 1, 5, 4, lambda x, y, z: "wood" if x in (CX1 - 1, CX2 + 1) else None)
for z in range(0, 5):
    d.box(CX1 + 1, 6, z, CX2 - 1, 6, z, "floor") if 0 < z < 4 else None
d.box(39, 1, 4, 41, 3, 4, "air")
d.box(39, 7, 4, 41, 10, 4, "air")
d.box(CX1, 1, 2, CX1, 2, 2, "air")
d.door(CX1, 1, 2, "east", open=True)
d.box(CX2, 1, 2, CX2, 2, 2, "air")
for x in (CX1, CX2):
    d.box(x, 8, 2, x, 9, 2, GLASS)
for z, x in ((0, 38), (0, 42)):
    d.box(x, 8, z, x, 9, z, GLASS)
d.gable_roof(CX1 - 1, 0, CX2 + 1, 5, 13, "x", gable="wood")
for x in (39, 41):                                                  # Its jib leans out over the water
    for i in range(0, 8):
        d.set(x, 11 + i // 2 if i > 2 else 11, 4 + i, log("wood_beam", "z"))
d.box(40, 14, 11, 40, 14, 11, "wood_log[axis=x]")
d.box(40, 5, 11, 40, 13, 11, CHAIN)
d.box(39, 3, 10, 41, 4, 12, "barrel[facing=up]")
for a in range(-2, 3):                                              # The treadwheel, upstairs
    for b in range(-2, 3):
        if 1.7 < math.hypot(a, b) < 2.6:
            d.set(41, 9 + b, 2 + a, "wood") if 0 < 2 + a < 4 else None
d.box(38, 1, 1, 38, 6, 1, "ladder[facing=south]")
d.box(38, 7, 1, 38, 7, 1, "air")
d.loot(42, 7, 3, "warehouse", "west")
d.set(39, 1, 1, "barrel[facing=south]")
d.box(41, 1, 1, 42, 1, 1, "hay_block")
# The little light at the end of the quay
BX, BZ = 88, 2
d.cylinder(BX, 0, BZ, 2.4, 0, "foundation")
d.cylinder(BX, 1, BZ, 2.4, 12, lambda x, y, z: "foundation" if y < 3 else "trim" if y == 12 else "wall" if y // 3 % 2 else "accent", inner=1.5)
d.cylinder(BX, 12, BZ, 1.5, 12, "wood")
d.box(BX, 1, BZ - 1, BX, 12, BZ - 1, "ladder[facing=south]")
d.cylinder(BX, 13, BZ, 2.4, 13, "wood_fence", inner=1.5)
for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
    d.box(BX + a, 13, BZ + b, BX + a, 15, BZ + b, "trim_wall")
d.set(BX, 13, BZ, "trim_wall")
d.set(BX, 14, BZ, LAMP)
d.cylinder(BX, 16, BZ, 2.4, 16, "roof")
d.cylinder(BX, 17, BZ, 1.0, 17, "roof")
d.set(BX, 18, BZ, "wood_fence")
d.box(BX - 2, 1, BZ, BX - 2, 2, BZ, "air")
d.door(BX - 2, 1, BZ, "east", open=True)
d.set(BX, 7, BZ + 2, GLASS)
for x in (65, 71, 77, 83):                                          # Boats laid up for the winter, benches between them
    if x in (65, 77):
        d.box(x, 1, 1, x + 3, 1, 2, WHITE if x == 65 else "light_blue_concrete")
        d.box(x, 2, 1, x + 3, 2, 2, slab(WHITE if x == 65 else "light_blue_concrete"))
        d.set(x + 4, 1, 1, stairs(WHITE if x == 65 else "light_blue_concrete", "west"))
        d.set(x + 4, 1, 2, stairs(WHITE if x == 65 else "light_blue_concrete", "west"))
        d.set(x - 1, 1, 1, stairs(WHITE if x == 65 else "light_blue_concrete", "east"))
        d.set(x - 1, 1, 2, stairs(WHITE if x == 65 else "light_blue_concrete", "east"))
    else:
        bench(x, 1, x + 2, 1, "south")
for x in (34, 47, 63, 70, 76, 83):
    bollard(x, 4)
for z in range(6, 38, 6):
    bollard(92, z)

# ------------------------------------------------------------------------------------------------ The fish market

d.box(59, 0, 32, 71, 0, 38, checker("paving_2", "polished_andesite"))
for x in (59, 63, 67, 71):
    for z in (32, 38):
        d.box(x, 1, z, x, 4, z, "trim_wall")
        d.set(x, 1, z, "trim")
        d.set(x, 5, z, "trim")
d.box(59, 5, 32, 71, 5, 32, lambda x, y, z: d.get(x, y, z) or log("wood_beam", "x"))
d.box(59, 5, 38, 71, 5, 38, lambda x, y, z: d.get(x, y, z) or log("wood_beam", "x"))
d.gable_roof(58, 31, 72, 39, 6, "x", gable="wood")
d.box(62, 10, 35, 68, 10, 35, "wood_beam[axis=x]")
d.box(61, 11, 34, 69, 11, 36, slab("roof"))
FISH = ("light_gray_wool", "tube_coral_block", "white_wool", "brain_coral_block", "light_blue_wool")
for x1, z in ((60, 34), (66, 34), (60, 36), (66, 36)):
    for x in range(x1, x1 + 5):
        d.set(x, 1, z, "wood" if x in (x1, x1 + 4) else "barrel[facing=up]")
        d.set(x, 2, z, ("white_carpet", "light_blue_carpet", "white_carpet", "pink_carpet", "light_gray_carpet")[(x + z) % 5])
d.set(65, 1, 35, "cauldron")
d.loot(71, 1, 35, "kitchen", "west")
d.box(65, 4, 35, 65, 5, 35, CHAIN)
d.set(65, 3, 35, LAMP)
d.box(65, 6, 35, 65, 9, 35, CHAIN)

# ------------------------------------------------------------------------------------------------ The dock head and the street

# The gate: the two jaws of a whale, set up in a time when there were many
for side in (-1, 1):
    for y in range(1, 15):
        off = round(6.2 * math.sqrt(max(0, 1 - (y / 14.6) ** 2)) - (0.8 if y < 3 else 0))
        next_ = round(6.2 * math.sqrt(max(0, 1 - ((y + 1) / 14.6) ** 2)))
        for a in range(min(next_, off), off + 1):
            d.set(45 + side * a, y, 89, "bone_block[axis=y]")
        if y < 7:
            d.set(45 + side * off, y, 88, "bone_block[axis=y]")
    d.box(45 + side * 4, 0, 87, 45 + side * 7, 0, 90, "foundation")
    d.box(45 + side * 6, 1, 88, 45 + side * 7, 1, 90, "trim")
    d.box(45 + side * 7, 2, 88, 45 + side * 7, 2, 90, slab("trim"))
    # Railings on a low wall, with piers and lamps, as far as the buildings
    for i in range(8, 18 if side > 0 else 18):
        x = 45 + side * i
        if x in (29, 31, 57, 63) or not 27 < x < 64:
            continue
        d.set(x, 1, 89, "foundation")
        d.set(x, 2, 89, "trim_wall" if i % 4 else "trim")
        if i % 4 == 0:
            d.set(x, 3, 89, "trim")
            d.set(x, 4, 89, LAMP)
            d.set(x, 5, 89, slab("trim"))
# Her old screw on one side, an anchor on the other
d.box(35, 1, 83, 39, 1, 85, "trim")
d.box(36, 2, 84, 38, 2, 84, "trim")
screw(37, 7, 84)
d.box(51, 1, 83, 55, 1, 85, "trim")
d.box(53, 2, 84, 53, 8, 84, STEEL)
d.box(52, 7, 84, 54, 7, 84, log("wood_beam", "x"))
d.box(51, 7, 84, 51, 7, 84, log("wood_beam", "x"))
d.set(55, 7, 84, log("wood_beam", "x"))
d.set(53, 9, 84, STEEL)
for side in (-1, 1):
    for a, y in ((1, 2), (2, 2), (2, 3), (3, 3), (3, 4)):
        d.set(53 + side * a, y, 84, STEEL)
    d.set(53 + side * 2, 4, 84, stairs(STEEL, "east" if side > 0 else "west"))
    d.set(53 + side * 3, 5, 84, slab(STEEL))
for x, z in ((34, 74), (56, 74), (37, 79), (53, 79)):     # Chains along the edge of the dock
    lamppost(x, z, 4)
for deg in range(0, 181, 12):
    x, z = round(DX + 13 * math.cos(math.radians(deg))), round(DZ2 + 13 * math.sin(math.radians(deg)))
    if d.get(x, 1, z) is None:
        d.set(x, 1, z, "wood_fence")
for z in range(26, 68, 7):
    for x in (32, 58):
        if d.get(x, 1, z) is None:
            bollard(x, z)
for x in (29, 31, 57, 63):                                          # The rails end in buffers
    d.set(x, 1, 84, STEEL)
    d.set(x, 2, 84, "red_concrete")
for x in (4, 22, 33, 57, 66, 78, 88):                               # Trees along the street
    d.box(x - 1, 0, 91, x + 1, 0, 93, "trim")
    d.set(x, 0, 92, "dirt")
    d.tree(x, 1, 92, 4, 2.3)
for x in (25, 38, 52, 71, 83):
    bench(x, 91, x + 2, 91, "south")
for x in (9, 20, 29, 61, 74, 92):
    lamppost(x, 94, 5)
# A kiosk that sold tea to the early shift
d.box(59, 0, 85, 62, 0, 88, "paving_2")
d.box(59, 1, 86, 61, 3, 88, lambda x, y, z: ("wood" if y == 1 or x != 60 else None) if x in (59, 61) or z in (86, 88) else None)
d.box(59, 2, 87, 59, 2, 87, "air")
d.box(60, 2, 88, 60, 2, 88, "air")
d.box(60, 1, 86, 60, 2, 86, "air")
d.box(58, 4, 85, 62, 4, 89, lambda x, y, z: slab("red_wool" if (x + z) % 2 else "white_wool"))
d.box(59, 4, 86, 61, 4, 88, "wood")
d.set(60, 5, 87, slab("wood"))
d.set(61, 1, 87, "smoker[facing=west,lit=false]")

# ------------------------------------------------------------------------------------------------ Along the quays

def chest(x, y, z, w, h, l):
    """A great packing case with a frame of beams."""
    for a in range(w):
        for b in range(h):
            for c in range(l):
                edges = (a in (0, w - 1)) + (b in (0, h - 1)) + (c in (0, l - 1))
                if edges:
                    d.set(x + a, y + b, z + c, "wood" if edges == 1 else "wood_beam[axis=" + ("x" if 0 < a < w - 1 else "z" if 0 < c < l - 1 else "y") + "]")


chest(80, 1, 60, 4, 4, 4)
chest(84, 1, 61, 3, 3, 3)
chest(81, 5, 61, 3, 3, 3)
# The fork-lift, caught with a case in the air
d.box(74, 1, 55, 77, 2, 57, "yellow_concrete")
d.box(74, 1, 55, 74, 2, 57, STEEL)
d.box(76, 2, 56, 76, 2, 56, stairs("black_wool", "west"))
for x in (74, 77):
    for z in (54, 58):
        d.set(x, 1, z, BLACK)
for x, z in ((75, 55), (75, 57), (77, 55), (77, 57)):
    d.box(x, 3, z, x, 4, z, BARS)
d.box(75, 5, 55, 77, 5, 57, slab("yellow_concrete"))
for z in (55, 57):
    d.box(78, 1, z, 78, 7, z, STEEL)
    d.box(79, 3, z, 81, 3, z, slab(STEEL, top=True))
d.set(78, 7, 56, STEEL)
chest(79, 4, 55, 3, 3, 3)


def crates(x, z, plan):
    """Crates in rows, their heights given as text; 0 is nothing."""
    for b, row in enumerate(plan.split("/")):
        for a, c in enumerate(row):
            for y in range(int(c)):
                d.set(x + a, 1 + y, z + b, ("wood", "barrel[facing=up]", log("wood_beam", "x"), "wood")[(a * 3 + b * 5 + y * 2) % 4])


crates(27, 36, "21/10")
crates(27, 46, "12/11")
crates(27, 25, "11/21/10")
crates(59, 41, "221/110/100")
crates(59, 47, "12/22/01")
for y, (z1, z2) in enumerate(((65, 69), (65, 69), (66, 68), (66, 68), (67, 67))):    # Timber for the docks, stacked to dry
    d.box(65 + y // 2, 1 + y, z1, 74 - y // 2, 1 + y, z2, lambda x, y, z: "wood_beam[axis=x]" if (y + z) % 3 else "wood")
for z in (65, 69):
    for x in (66, 73):
        d.box(x, 1, z - 1 if z == 65 else z + 1, x, 3, z - 1 if z == 65 else z + 1, "wood_log")
crates(0, 40, "1/2/1")
crates(0, 56, "2/1")
for z in (62, 64):                                                  # The lane between the stores and the customs house
    for x in (6, 14, 22):
        d.set(x, 1, z, "barrel[facing=up]") if z == 62 else None
for x in (3, 25):
    lamppost(x, 63, 4)
for x, z in ((2, 20), (15, 19), (27, 19), (15, 3)):                 # Green, where nobody needed the ground
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "grass")
    d.tree(x, 1, z, 4, 2.2)
bench(20, 1, 24, 1, "south")
bench(4, 2, 6, 2, "south")
for x in (12, 28):
    lamppost(x, 2, 4)
d.box(1, 0, 24, 1, 0, 84, "paving")
for z in (30, 44, 68, 82):
    lamppost(0, z, 5)
for z in range(42, 86, 8):                                          # The promenade on the east side
    lamppost(93, z, 5)
    if z < 82:
        d.box(94, 0, z + 3, 94, 0, z + 5, "grass")
        d.tree(94, 1, z + 4, 4, 1.9)
for z in range(6, 38, 1):
    d.set(95, 1, z, "wood_fence") if z % 6 else d.set(95, 1, z, "trim_wall")
# Nets drying, and pots
for x in (74, 78, 87):
    d.box(x, 1, 38, x, 3, 38, "wood_fence")
    d.box(x + 2, 1, 38, x + 2, 3, 38, "wood_fence")
    d.box(x, 4, 38, x + 2, 4, 38, "wood_fence")
    d.box(x + 1, 1, 38, x + 1, 3, 38, "wood_fence")

d.save()
