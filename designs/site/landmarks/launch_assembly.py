"""The assembly building of a launch site: one hall, 43 wide and 95 high, in which rockets are put together standing up.

  North   engine shop with three engines on stands (a gallery above), its roof on level 16
  Middle  the hall. North gallery with stairs, lift and ladders; towers west and east of the rocket, whose platforms fold around it
  West    machine shop | airlock, clean room | above: the room with the window into the clean room
  East    lockers | stairs | kitchen, canteen | above: office, first aid, the suits | terrace
  South   the door, 17 wide and 85 high, its two leaves standing open, and the road to the pad

  Layers  8, 16 ... 80 the ten platforms | 88 crane walk | 96 roof
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, SIDES, log, opposite, slab, stairs
from launch_kit import BARS, BLACK, GREY, LAMP, ORANGE, PALE, QUARTZ, STEEL, WHITE, Pen, button, chain, flap, lever

d = Design("launch_assembly", "Assembly building", size=75, world="site")
pen = Pen(d)
CX, CZ = 37, 32                                                   # Where the rocket stands
TOP, CRANE = 96, 88
LEVELS = range(8, 81, 8)
DECK = "smooth_stone"
north, south, west, east = pen.face("north", 12), pen.face("south", 58), pen.face("west", 14), pen.face("east", 60)


def far(x, z):
    return math.hypot(x - CX, z - CZ)


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 74, 0, 74, "grass")
d.box(0, 0, 0, 1, 0, 74, "paving")
d.box(73, 0, 0, 74, 0, 74, "paving")
d.box(0, 0, 0, 74, 0, 1, "paving")
d.box(2, 0, 2, 72, 0, 13, "cobbles")
d.box(2, 0, 57, 72, 0, 66, "paving")
d.box(30, 0, 59, 44, 0, 74, "road")
for x in (30, 44):
    d.box(x, 0, 59, x, 0, 74, "paving_2")
for x1, x2 in ((32, 35), (39, 42)):                               # Worn by the tracks of the carrier
    d.box(x1, 0, 58, x2, 0, 74, "cobbles")

# ------------------------------------------------------------------------------------------------ The shell of the hall

d.box(14, 0, 12, 60, 0, 58, "foundation")
d.box(16, 0, 14, 58, 0, 56, DECK)
d.walls(14, 1, 12, 60, TOP + 1, 58, "wall")
d.walls(15, 1, 13, 59, TOP - 2, 57, WHITE)
d.walls(14, 1, 12, 60, 2, 58, "foundation")
d.walls(15, 1, 13, 59, 2, 57, PALE)
d.box(15, TOP - 1, 13, 59, TOP - 1, 57, PALE)
d.box(15, TOP, 13, 59, TOP, 57, "flat_roof")
d.walls(14, TOP - 1, 12, 60, TOP, 58, "trim")
d.walls(14, TOP + 2, 12, 60, TOP + 2, 58, slab("trim"))

for put, low, high, ribs in ((west, 12, 58, (23, 47)), (east, 12, 58, (23, 47)), (north, 14, 60, (25, 49)), (south, 14, 60, ())):
    for a in (low, low + 1, high - 1, high, *ribs):
        for y in range(1, TOP + 3):
            put(a, y, 1, "foundation" if y < 3 else "trim" if y in (TOP - 1, TOP) or y == TOP + 2 else "accent")
    for a in range(low - 1, high + 2):
        for y in (TOP - 1, TOP):
            put(a, y, 1, "trim" if y == TOP else stairs("trim", {west: "east", east: "west", north: "south", south: "north"}[put], top=True))
    if put is south:
        continue
    for a in ribs:                                                # The same ribs inside, of steel
        for y in range(1, TOP - 1):
            put(a, y, -2, STEEL)
    for a in (low + 6, high - 6):                                 # Two slits of glass on each side, as high as the hall
        for y in range(20, 86):
            beam = y % 8 in (0, 7)
            put(a, y, 0, "trim" if beam else "air")
            put(a, y, -1, PALE if beam else "glass_pane")
middle = {west: 28, east: 28, north: 30}
for put, a in middle.items():
    pen.sign(put, a, 62, 15, 20, panel=WHITE, margin=2)
pen.sign(south, 48, 60, 11, 20, panel=WHITE, margin=0)
for x in range(16, 27, 2):                                        # Opposite the sign, the louvres of the ventilation
    for y in range(74, 82):
        d.set(x, y, 58, "trim_slab[type=top]")
        d.set(x + 1, y, 58, "trim_slab[type=top]")

# The door, its frame, and the two leaves
d.clear(29, 1, 57, 45, 85, 58)
for x in (28, 46):
    d.box(x, 1, 57, x, 87, 59, lambda x, y, z: ORANGE if y % 16 < 2 else WHITE)
d.box(28, 86, 57, 46, 88, 59, lambda x, y, z: WHITE if y < 88 else "trim")
d.box(29, 86, 59, 45, 86, 59, lambda x, y, z: LAMP if x % 4 == 1 else ORANGE)
d.box(29, 0, 57, 45, 0, 58, lambda x, y, z: ORANGE if (x + z) % 4 < 2 else BLACK)
for x, side in ((27, "west"), (47, "east")):
    for z in range(60, 69):
        for y in range(2, 86):
            edge = z in (60, 68) or y in (2, 85)
            d.set(x, y, z, ORANGE if edge or y % 16 in (0, 1) else WHITE)
            if z in (60, 64, 68) or y % 8 == 0:                   # The frame of each leaf, on the side away from the road
                d.set(x + SIDES[side][0], y, z, PALE)
    for z in (61, 67):
        d.set(x, 1, z, "polished_blackstone")
    for y in (20, 44, 68):
        d.box(x, y, 59, x, y + 1, 59, GREY)

# ------------------------------------------------------------------------------------------------ Roof

for z in (18, 26, 34, 42, 50):                                    # Trusses, with lamps
    d.box(16, 94, z, 58, 94, z, PALE)
    d.box(16, 92, z, 58, 92, z, PALE)
    for x in range(16, 59):
        if x % 4 == 1:
            d.set(x, 93, z, PALE)
        if x % 8 == 5:
            d.set(x, 91, z, LAMP)
for z1 in (21, 29, 37, 45):
    for x1 in (27, 39):
        d.box(x1, TOP, z1, x1 + 8, TOP, z1 + 2, "glass")
        d.box(x1, TOP - 1, z1, x1 + 8, TOP - 1, z1 + 2, "air")
        d.walls(x1 - 1, TOP + 1, z1 - 1, x1 + 9, TOP + 1, z1 + 3, slab("trim"))
for x, z in ((54, 24), (54, 36), (19, 30), (19, 42)):             # Ventilators
    d.box(x - 1, TOP + 1, z - 1, x + 1, TOP + 2, z + 1, WHITE)
    d.box(x - 1, TOP + 3, z - 1, x + 1, TOP + 3, z + 1, slab(QUARTZ))
    d.box(x - 1, TOP + 1, z, x + 1, TOP + 1, z, BARS)
for x, z in ((15, 57), (59, 57), (59, 13)):                       # Red lights for whatever flies at night
    d.box(x, TOP + 1, z, x, TOP + 4, z, "iron_bars")
    d.set(x, TOP + 5, z, LAMP)

# ------------------------------------------------------------------------------------------------ Galleries and towers

for y in LEVELS:
    d.box(16, y, 14, 58, y, 21, lambda x, y, z: ORANGE if z == 21 else DECK)
    for x1, x2, rim in ((20, 26, 20), (48, 54, 54)):
        d.box(x1, y, 22, x2, y, 42, lambda x, y, z: ORANGE if x == rim or z == 42 else DECK)
        d.box(x1, y - 1, 22, x1, y - 1, 42, PALE)
        d.box(x2, y - 1, 22, x2, y - 1, 42, PALE)
        for z in (24, 29, 35, 40):
            d.set((x1 + x2) // 2, y - 1, z, LAMP)
        pen.rail(rim, y + 1, 22, rim, 42)
        pen.rail(x1, y + 1, 42, x2, 42)
    d.box(16, y - 1, 21, 58, y - 1, 21, PALE)
    for x in (32, 37, 42):
        d.set(x, y - 1, 19, LAMP)
    pen.rail(16, y + 1, 21, 19, 21)
    pen.rail(55, y + 1, 21, 58, 21)
for x in (20, 26, 48, 54):
    for z in (21, 32, 42):
        d.box(x, 1, z, x, 80, z, PALE)
        d.box(x, 1, z, x, 2, z, ORANGE)
for x in (33, 41):
    d.box(x, 1, 21, x, 80, 21, PALE)


def leaf(side, y, out, seam=False):
    """Half a platform with a round bite taken out of it. Folded up, it stands on its hinge at the edge of the tower."""
    sign, hinge = (1, 26) if side == "west" else (-1, 48)
    there = lambda n, z: far(hinge + sign * n, z) > 6.6
    for n in range(1, 11 + seam if out else 8):
        for z in range(22, 43):
            if not there(n, z):
                continue
            edge = z == 42 or n >= 10 or n == 7 and not out or any(not there(n + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if out:
                d.set(hinge + sign * n, y, z, ORANGE if edge else PALE)
            else:
                d.set(hinge + sign, y + n, z, ORANGE if edge else PALE)
    if out:
        pen.rail(hinge + sign, y + 1, 42, hinge + sign * (10 + seam), 42)
        d.box(hinge + sign, y - 1, 26, hinge + sign * 3, y - 1, 26, GREY)
        d.box(hinge + sign, y - 1, 38, hinge + sign * 3, y - 1, 38, GREY)
    else:
        pen.rail(hinge + sign, y + 1, 21, hinge + sign * 10, 21)


WEST_OUT = {8, 16, 24, 32, 40, 48, 56, 80}
EAST_OUT = {8, 16, 32, 40, 48, 64, 80}
for y in LEVELS:
    both = y in WEST_OUT and y in EAST_OUT
    leaf("west", y, y in WEST_OUT, seam=both)
    leaf("east", y, y in EAST_OUT)
    if not both:
        pen.rail(37, y + 1, 21, 37, 21)
        for x in ((36,) if y in WEST_OUT else (38,) if y in EAST_OUT else ()):
            for z in range(22, 43):
                if d.get(x, y, z) and far(x, z) > 6.6:
                    d.set(x, y + 1, z, BARS)
for x in range(29, 46):                                           # Nobody steps into the empty ring at the top
    for z in range(24, 41):
        if 6.6 < far(x, z) < 7.7:
            d.set(x, 81, z, BARS)

# The crane walk
d.box(16, CRANE, 14, 58, CRANE, 19, DECK)
d.box(16, CRANE, 20, 18, CRANE, 56, DECK)
d.box(56, CRANE, 20, 58, CRANE, 56, DECK)
d.box(19, 85, 20, 19, 85, 56, GREY)
d.box(55, 85, 20, 55, 85, 56, GREY)
for z in (21, 27, 33, 39, 45, 51, 56):
    for x1, x2, side in ((16, 18, "west"), (56, 58, "east")):
        d.box(x1, 85, z, x2, 86, z, PALE)
        d.set(x2 if side == "west" else x1, 87, z, LAMP)
        d.set(x1 if side == "west" else x2, 87, z, PALE)
d.box(19, CRANE, 19, 55, CRANE, 19, ORANGE)
pen.rail(19, CRANE + 1, 19, 55, 19)

# ---- Two cranes


def crane(z1, z2, trolley):
    """A bridge of two girders, z1 to z1 + 2 and z2 to z2 + 2, each with a walk on top."""
    for z in (z1, z2):
        for x in range(19, 56):
            d.box(x, 86, z, x, 87, z + 2, ORANGE if x % 12 not in (6, 7) else BLACK)
            d.box(x, CRANE, z, x, CRANE, z + 2, STEEL)
        d.clear(19, 86, z + 1, 55, 86, z + 1)
        d.box(19, 86, z, 19, 86, z + 2, GREY)
        d.box(55, 86, z, 55, 86, z + 2, GREY)
        for edge in (z, z + 2):
            pen.rail(19, CRANE + 1, edge, 55, edge)
        for x in range(24, 55, 10):
            d.set(x, 86, z + 1, LAMP)
    for z in range(z1, z2 + 3):                                   # Onto it from the walks
        for x in (18, 56):
            if z not in (z1 + 1, z2 + 1):
                d.set(x, CRANE + 1, z, BARS)
    a, b = trolley
    inner = (z1 + 3, z2 - 1)
    d.box(a, CRANE, inner[0], b, CRANE, inner[1], GREY)
    d.clear(a + 1, CRANE + 1, z1 + 2, b - 1, CRANE + 1, z1 + 2)
    d.clear(a + 1, CRANE + 1, z2, b - 1, CRANE + 1, z2)


crane(27, 35, (32, 42))
for x in (18, 56):                                                # Railings along the rest of the walks
    for z in range(20, 57):
        if d.get(x, CRANE + 1, z) is None and z not in (28, 36, 46, 52):
            d.set(x, CRANE + 1, z, BARS)
d.box(35, CRANE + 2, 31, 39, CRANE + 3, 33, "polished_deepslate")     # The drum
d.box(35, CRANE + 1, 31, 39, CRANE + 1, 33, "air")
for x in (34, 40):
    d.box(x, CRANE + 1, 31, x, CRANE + 3, 33, ORANGE)
d.set(33, CRANE + 1, 32, stairs("waxed_cut_copper", "west"))
d.set(41, CRANE + 1, 31, "barrel[facing=up]")
d.set(41, CRANE + 1, 33, "orange_concrete")
d.set(41, CRANE + 2, 33, lever("east"))

crane(45, 51, (24, 30))
d.box(25, CRANE + 2, 49, 29, CRANE + 2, 49, "polished_deepslate")
for x in (25, 29):
    d.box(x, CRANE + 1, 49, x, CRANE + 2, 49, ORANGE)
d.box(27, 82, 49, 27, CRANE - 1, 49, chain())
d.box(26, 79, 48, 28, 81, 50, lambda x, y, z: ORANGE if y == 80 else GREY)
d.set(27, 78, 49, GREY)
d.set(27, 77, 49, "polished_blackstone_wall")
# The driver's cab hangs below it, over eighty metres of nothing
d.box(48, 81, 44, 53, 81, 49, lambda x, y, z: ORANGE if x in (48, 53) or z in (44, 49) else "light_gray_stained_glass")
d.walls(48, 82, 44, 53, 84, 49, lambda x, y, z: WHITE if y == 82 and z != 49 and x != 48 or x in (48, 53) and z in (44, 49) else "glass")
d.box(48, 85, 44, 53, 85, 49, WHITE)
d.box(48, 86, 44, 53, 86, 44, WHITE)
d.box(52, 82, 46, 52, CRANE, 46, "ladder[facing=west]")
d.box(53, 82, 46, 53, CRANE - 1, 46, WHITE)
d.set(50, 82, 48, stairs("waxed_cut_copper", "north"))
d.set(49, 82, 48, ORANGE)
d.set(49, 83, 48, lever("south"))
d.set(51, 82, 48, ORANGE)
d.set(51, 83, 48, lever("south"))
d.set(49, 82, 45, "barrel[facing=up]")
d.set(49, 83, 45, "flower_pot")
d.set(50, 82, 45, "orange_carpet")
d.set(51, 82, 45, "orange_carpet")
d.loot(52, 82, 45, "treasure", "west")
d.set(50, 84, 46, LAMP)

# ------------------------------------------------------------------------------------------------ Stairs, lift and ladders

for y in range(0, TOP, 8):
    d.flight(18, y + 1, 14, "east", 4, width=2, material="polished_andesite", under="polished_andesite")
    d.box(22, y + 4, 14, 23, y + 4, 17, STEEL)
    d.flight(21, y + 5, 17, "west", 4, width=2, material="polished_andesite", under="polished_andesite")
    d.clear(22, y + 8, 14, 23, y + 8, 17)
    d.box(18, y + 1, 18, 24, y + 7, 18, BARS)
    d.box(24, y + 1, 14, 24, y + 7, 17, BARS)
    d.box(24, y + 1, 18, 24, y + 8, 18, PALE)
    d.set(23, y + 3, 14, LAMP)
    if y:
        pen.rail(18, y + 1, 18, 23, 18)
d.box(16, TOP, 14, 24, TOP, 18, DECK)
d.clear(18, TOP, 14, 23, TOP, 17)
d.box(18, TOP - 1, 14, 23, TOP - 1, 17, "air")
d.flight(21, TOP - 3, 17, "west", 4, width=2, material="polished_andesite", under="polished_andesite")
d.clear(18, TOP - 3, 14, 21, TOP, 15)
d.flight(18, TOP - 7, 14, "east", 4, width=2, material="polished_andesite", under="polished_andesite")
# The house over the stairs and the winch of the lift
d.walls(15, TOP + 1, 13, 30, TOP + 4, 19, "wall")
d.box(14, TOP + 5, 12, 31, TOP + 5, 20, slab("trim"))
d.box(15, TOP + 5, 13, 30, TOP + 5, 19, "flat_roof")
d.box(15, TOP + 4, 13, 30, TOP + 4, 19, lambda x, y, z: "trim" if x in (15, 30) or z in (13, 19) else PALE)
d.box(24, TOP + 1, 14, 24, TOP + 3, 18, WHITE)
pen.rail(18, TOP + 1, 18, 23, 18)
d.clear(16, TOP + 1, 19, 17, TOP + 2, 19)
d.door(16, TOP + 1, 19, "north", "wood", "left", open=True)
d.door(17, TOP + 1, 19, "north", "wood", "right", open=True)
d.set(20, TOP + 3, 14, LAMP)
d.clear(25, TOP + 1, 19, 25, TOP + 2, 19)
d.door(25, TOP + 1, 19, "north")
d.box(26, TOP + 1, 14, 28, TOP + 1, 14, GREY)
d.box(26, TOP + 2, 14, 28, TOP + 2, 14, "polished_deepslate")
d.set(29, TOP + 1, 15, "barrel[facing=up]")
d.set(25, TOP + 1, 17, PALE)
d.set(25, TOP + 2, 17, lever("east"))

# The lift stopped on level 48. A ladder in the shaft leads to a hatch in its floor
d.clear(26, 1, 14, 28, CRANE, 16)
d.box(25, 1, 14, 25, CRANE - 1, 16, BARS)
d.box(29, 1, 14, 29, CRANE - 1, 16, BARS)
d.box(25, 1, 17, 29, CRANE - 1, 17, lambda x, y, z: PALE if x in (25, 29) else BARS if x != 27 or y % 8 not in (1, 2) else "air" if y < 9 or y in (49, 50) else BARS)
d.box(26, 48, 14, 28, 48, 16, ORANGE)
d.walls(26, 49, 14, 28, 51, 16, WHITE)
d.box(26, 52, 14, 28, 52, 16, GREY)
d.clear(27, 49, 15, 27, 51, 16)
d.box(27, 1, 14, 27, 48, 14, "ladder[facing=south]")
d.box(27, 49, 14, 27, 51, 14, "air")
d.set(26, 49, 15, "barrel[facing=up]")
d.set(28, 51, 15, LAMP)
d.set(28, 49, 15, "spruce_stairs[facing=east,half=bottom]")
d.box(27, 53, 15, 27, TOP - 1, 15, chain())
d.box(26, 88, 14, 28, 88, 16, GREY)
d.set(27, 88, 15, chain())

for k in range(1, 13):                                            # The quick way, for those who do not look down
    x = 57 if k % 2 else 55
    if k == 12:
        x = 57
    y = 8 * k
    d.box(x, y - 7, 14, x, y, 14, "ladder[facing=south]")
    d.set(x + 1, y - 7, 14, BARS)
    d.set(x - 1, y - 7, 14, BARS)
d.set(58, TOP + 1, 14, "trim")
d.set(56, TOP + 1, 14, "trim")
d.set(57, TOP + 1, 14, "spruce_trapdoor[facing=south,half=bottom,open=true]")

# ------------------------------------------------------------------------------------------------ The rocket

for x1 in (31, 42):                                               # The stand
    for z1 in (26, 37):
        d.box(x1, 1, z1, x1 + 1, 7, z1 + 1, lambda x, y, z: GREY if y == 1 else ORANGE)
pen.disc(CX, 7, CZ, 7.4, 7, GREY, inner=5.6)


def bell(cx, y1, y2, cz, top, bottom):
    for y in range(y1, y2 + 1):
        radius = bottom + (top - bottom) * ((y - y1) / max(1, y2 - y1)) ** 0.7
        pen.disc(cx, y, cz, radius, y, GREY if y > y1 else "polished_deepslate", inner=radius - 1.1)
        if y == y2:
            pen.disc(cx, y, cz, radius, y, GREY)


bell(CX, 4, 7, CZ, 1.2, 2.3)
for x in (-1, 1):
    for z in (-1, 1):
        bell(CX + 3.5 * x, 4, 7, CZ + 3.5 * z, 1, 1.6)
for y in range(8, 43):
    band = y in (10, 11, 22, 23, 38, 39)
    pen.disc(CX, y, CZ, 6.51, y, ORANGE if band else QUARTZ, inner=5.55)
for y, block in ((8, GREY), (16, PALE), (32, PALE), (40, GREY)):
    pen.disc(CX, y, CZ, 5.55, y, block)
for y in (20, 24, 28, 36):                                        # Rings against the sloshing
    pen.disc(CX, y, CZ, 5.55, y, STEEL, inner=4.5)
d.box(32, 9, 32, 32, 40, 32, "ladder[facing=east]")
d.clear(37, 17, 26, 37, 18, 26)                                   # Hatches: from level 16, from level 32, and through the open top
d.clear(43, 33, 32, 43, 34, 32)
d.clear(36, 41, 26, 38, 42, 26)
pen.sign(pen.face("south", 38), 34, 26, 7, 10)
# Among the pipes of the engines
for x, z in ((34, 29), (40, 29), (34, 35), (40, 35)):
    d.box(x, 9, z, x, 15, z, "waxed_copper_block")
d.box(37, 9, 32, 37, 15, 32, ORANGE)
d.box(36, 12, 32, 38, 12, 32, GREY)
d.box(37, 12, 31, 37, 12, 33, GREY)
for x, z in ((36, 28), (38, 36)):
    d.set(x, 9, z, LAMP)
d.set(35, 9, 35, "barrel[facing=up]")
d.loot(38, 9, 29, "tools", "south")
# What the fitters left in the tank
d.box(39, 17, 31, 40, 17, 33, "scaffolding[bottom=false,distance=0]")
d.box(40, 18, 31, 40, 19, 32, "scaffolding[bottom=false,distance=0]")
d.set(36, 17, 36, "orange_carpet")
d.set(37, 17, 36, "spruce_stairs[facing=south,half=bottom]")
d.set(38, 17, 36, "barrel[facing=up]")
d.set(41, 17, 34, LAMP)
d.set(35, 33, 29, LAMP)
d.set(39, 33, 35, "cauldron")
d.set(38, 33, 35, "white_wool")

# The second stage, a hand's breadth above the first
bell(CX, 43, 48, CZ, 1.3, 3.2)
for y in range(49, 69):
    pen.disc(CX, y, CZ, 5.51, y, ORANGE if y in (51, 52, 62) else QUARTZ, inner=4.55)
for y, block in ((49, GREY), (56, PALE), (64, PALE), (68, PALE)):
    pen.disc(CX, y, CZ, 4.55, y, block)
pen.disc(CX, 69, CZ, 4.2, 69, ORANGE, inner=3.1)
d.box(37, 50, 28, 37, 64, 28, "ladder[facing=south]")
d.clear(32, 57, 32, 32, 58, 32)
d.clear(42, 65, 32, 42, 66, 32)
d.set(31, 56, 32, slab("spruce", top=True))
d.set(43, 64, 32, slab("spruce", top=True))
for x, z in ((34, 30), (34, 34), (40, 34), (40, 30)):             # Instruments under the nose
    d.box(x, 65, z, x, 66, z, BLACK if x == 34 else ORANGE)
d.set(37, 65, 35, "lectern[facing=north]")
d.set(36, 65, 35, LAMP)
d.set(38, 65, 35, LAMP)
d.loot(39, 57, 35, "books", "north")
d.set(35, 57, 34, LAMP)
pen.disc(CX, 53, CZ, 3, 54, "air")
d.box(36, 50, 31, 38, 52, 33, "waxed_copper_block")
# Hung from the crane: four slings, a yoke, the hook block
for x, z in ((4, 0), (-4, 0), (0, 4), (0, -4)):
    d.box(CX + x, 70, CZ + z, CX + x, 71, CZ + z, chain())
d.box(32, 72, 32, 42, 72, 32, ORANGE)
d.box(37, 72, 27, 37, 72, 37, ORANGE)
d.box(37, 73, 32, 37, 74, 32, "polished_blackstone_wall")
d.box(35, 75, 31, 39, 78, 33, lambda x, y, z: BLACK if (x + y) % 4 == 0 else ORANGE)
for x in (35, 39):
    for z in (31, 33):
        d.box(x, 79, z, x, CRANE - 1, z, chain())

# ------------------------------------------------------------------------------------------------ The floor of the hall

for x in range(16, 59):
    for z in range(14, 57):
        r = far(x, z)
        if 9.3 < r < 10.4:
            d.set(x, 0, z, ORANGE)
        elif r <= 9.3:
            d.set(x, 0, z, PALE)
for x in (30, 44):
    d.box(x, 0, 42, x, 0, 56, ORANGE)
d.box(31, 0, 42, 43, 0, 56, "road")


def capsule(x, y, z):
    """Seven wide, blunt below, with a hatch to the south and three seats. Its middle is at x, z."""
    for up, radius in enumerate((3.4, 3.4, 3.1, 2.6, 2.1, 1.5, 1.2)):
        solid = up in (0, 6)
        pen.disc(x, y + up, z, radius, y + up, "polished_deepslate" if up == 0 else ORANGE if up in (1, 6) else WHITE, inner=-1 if solid else radius - 1.05)
    d.clear(x, y + 1, z + 2, x, y + 2, z + 4)
    d.set(x - 1, y + 1, z - 1, stairs("waxed_cut_copper", "north"))
    d.set(x, y + 1, z - 1, stairs("waxed_cut_copper", "north"))
    d.set(x + 1, y + 1, z - 1, stairs("waxed_cut_copper", "north"))
    d.set(x, y + 3, z - 2, BLACK)
    for dx in (-1, 1):
        d.set(x + dx, y + 3, z + 2, "glass")


for x in range(47, 56):                                           # The trolley
    for z in range(46, 54):
        d.set(x, 2, z, ORANGE if x in (47, 55) or z in (46, 53) else GREY)
for x in (47, 48, 54, 55):
    for z in (47, 48, 51, 52):
        d.set(x, 1, z, "polished_blackstone")
capsule(51, 3, 49)
d.set(51, 1, 54, stairs("polished_andesite", "north"))
d.set(51, 2, 53, stairs("polished_andesite", "north"))
d.box(50, 1, 53, 52, 1, 53, STEEL)
d.box(48, 2, 54, 48, 2, 54, "air")
d.set(51, 1, 56, "orange_carpet")

# Half of the nose, standing open like a shell, and a hauling tractor
for up in range(0, 17):
    radius = 4.5 if up < 8 else 4.5 * math.sqrt(max(0, 1 - ((up - 7) / 10) ** 2))
    for x in range(18, 29):
        for z in range(45, 50):
            r = math.hypot(x - 23, z - 49.5)
            if radius - 1.2 < r <= radius:
                d.set(x, 2 + up, z, ORANGE if up in (2, 3) else QUARTZ)
d.box(18, 1, 45, 28, 1, 49, lambda x, y, z: GREY if (x + z) % 3 else ORANGE)
d.box(21, 2, 47, 25, 2, 48, "white_wool")
d.set(23, 3, 47, "waxed_copper_block")
d.set(23, 4, 47, "honeycomb_block")
d.set(23, 5, 47, LAMP)
d.set(23, 2, 49, "spruce_slab[type=bottom]")
d.set(23, 1, 50, "spruce_slab[type=bottom]")
pen.tug(21, 1, 52, 3)

for x, z, n in ((17, 24, 0), (17, 28, 1), (17, 33, 2), (56, 30, 1), (56, 36, 3), (57, 41, 2), (17, 39, 4)):
    pen.crates(x, 1, z, n)
for x, z, n in ((23, 24, 1), (23, 27, 2), (51, 25, 3), (51, 29, 0), (28, 24, 5), (46, 39, 1), (28, 38, 4)):
    pen.cart(x, 1, z, n)
for z in (26, 37):                                                # Yellow bottles of gas beside the stand
    d.box(52, 1, z, 53, 2, z, "yellow_terracotta")
# The foreman's desk under the first platform, with the plan of the rocket
pen.table(34, 1, 18, 38, 18)
for x, thing in ((34, "white_carpet"), (35, "white_carpet"), (36, "orange_carpet"), (38, "flower_pot")):
    d.set(x, 2, 18, thing)
pen.chair(36, 1, 17, "south")
d.set(40, 1, 17, "cartography_table")
# By the door: a wall with a mark for every rocket that left, one place still empty, and brooms
for n in range(12):
    x, y = 49 + n % 6, 5 + 3 * (n // 6)
    d.set(x, y, 57, WHITE if n == 11 else ORANGE)
    d.set(x, y + 1, 57, "light_gray_concrete" if n == 11 else BLACK)
d.box(48, 3, 57, 55, 3, 57, STEEL)
d.box(48, 10, 57, 55, 10, 57, STEEL)
for x in (21, 53):                                                # Small doors for people
    d.clear(x, 1, 57, x + 1, 2, 58)
    d.door(x, 1, 58, "north", hinge="left", open=x == 53)
    d.door(x + 1, 1, 58, "north", hinge="right", open=x == 53)
    d.box(x - 1, 3, 59, x + 2, 3, 59, slab("trim"))
    d.set(x - 1, 3, 58, LAMP)

# ------------------------------------------------------------------------------------------------ What they did on each level


def shelf(x, y, z, n=0):
    d.set(x, y, z, ["barrel[facing=south]", "bookshelf", "smithing_table", "barrel[facing=up]"][n % 4])


def rolls(x, y, z):
    for i in range(3):
        d.set(x + i, y, z, "white_wool" if i != 1 else "light_gray_wool")
    d.set(x, y + 1, z, "white_wool")


Y = 9                                                             # Engines: hoses, pumps
for x in (31, 34, 46):
    d.box(x, Y, 14, x + 1, Y + 1, 14, GREY)
    d.set(x, Y + 1, 15, lever("south", "wall"))
    d.set(x + 1, Y, 15, "cauldron")
for z in (26, 30, 36):
    pen.cart(21, Y, z, z % 5)
    d.set(53, Y, z + 1, "waxed_copper_block")
d.set(53, Y, 40, "anvil[facing=east]")
Y = 17                                                            # Painters: the orange band is half done
for i, x in enumerate((38, 39, 40, 41)):
    d.set(x, Y, 15, ["orange_wool", "cauldron", "orange_carpet", "barrel[facing=up]"][i])
for z in range(28, 31):
    d.box(44, Y, z, 44, Y + 2, z, "scaffolding[bottom=false,distance=0]")
for z in (24, 25, 38):
    d.set(21, Y, z, "orange_concrete_powder")
d.set(22, Y, 24, "white_concrete_powder")
d.box(31, Y, 14, 34, Y + 1, 14, "spruce_planks")
Y = 25                                                            # Cables
for z in (25, 29, 33, 37):
    d.set(21, Y, z, log("stripped_spruce_log", "x"))
    d.set(22, Y, z, "dried_kelp_block")
for x in range(32, 48, 3):
    d.box(x, Y, 14, x, Y + 2, 14, PALE)
    d.set(x + 1, Y, 14, GREY)
    d.set(x + 1, Y + 1, 14, LAMP if x % 2 else BLACK)
    d.set(x, Y + 1, 15, lever("south", "wall"))
pen.chair(36, Y, 16, "north")
pen.chair(42, Y, 16, "north")
Y = 33                                                            # A kettle, a sofa, a dartboard, and somebody's birthday
d.box(31, Y, 14, 34, Y, 14, stairs("waxed_cut_copper", "north"))
pen.table(32, Y, 16, 33, 16)
d.set(32, Y + 1, 16, "cake[bites=3]")
d.set(33, Y + 1, 16, "orange_candle[candles=3,lit=false]")
d.set(40, Y + 1, 13, "target")
d.set(38, Y, 14, "smoker[facing=south,lit=false]")
d.set(37, Y, 14, "barrel[facing=up]")
d.set(37, Y + 1, 14, "flower_pot")
d.set(45, Y, 14, "jukebox")
pen.chair(44, Y, 17, "west")
for z in (26, 28, 35):
    d.set(53, Y, z, "barrel[facing=up]")
d.set(53, Y + 1, 26, "potted_cactus")
d.loot(53, Y, 40, "home", "west")
Y = 41                                                            # Bolts as thick as an arm, laid out in rows
for z in range(24, 41, 2):
    d.set(21, Y, z, "lightning_rod[facing=up]" if z % 4 else STEEL)
    d.set(53, Y, z, "lightning_rod[facing=up]" if z % 4 == 0 else STEEL)
for x in (31, 35, 43, 47):
    pen.cart(x, Y, 14, x)
d.loot(39, Y, 14, "tools", "south")
Y = 49                                                            # Blankets against the cold of the fuel
for x in (31, 36, 41, 46):
    rolls(x, Y, 14)
d.box(21, Y, 25, 22, Y, 34, "spruce_planks")
d.box(21, Y + 1, 27, 22, Y + 1, 30, "white_carpet")
d.set(21, Y + 1, 32, "loom[facing=east]")
pen.chair(23, Y, 32, "west")
for z in (26, 33, 38):
    d.set(53, Y, z, "white_wool")
Y = 57                                                            # Instruments
for x in range(32, 50, 4):
    pen.console(x, Y, 16, "north", x // 4)
for z in (25, 29, 36):
    d.box(21, Y, z, 21, Y + 1, z + 1, PALE)
    d.set(22, Y + 1, z, button("east", "wall"))
d.box(52, Y, 30, 53, Y, 33, "orange_carpet")
Y = 65                                                            # Where the pilots will wait: a clean white room
d.box(30, Y, 14, 30, Y + 2, 17, "white_stained_glass")
d.box(50, Y, 14, 50, Y + 2, 17, "white_stained_glass")
d.box(31, Y, 14, 49, Y, 17, "white_carpet")
for x in (33, 37, 41):
    d.set(x, Y, 14, stairs("waxed_cut_copper", "north"))
    d.set(x + 1, Y, 14, "barrel[facing=up]")
    pen.suit(x + 2, Y, 14, "south")
d.set(47, Y, 14, "potted_oxeye_daisy")
Y = 73                                                            # Nothing but wind: a hammock and a pair of boots
d.set(21, Y, 36, "spruce_fence")
d.set(21, Y, 40, "spruce_fence")
d.box(21, Y, 37, 21, Y, 39, "orange_carpet")
d.set(22, Y, 38, "flower_pot")
for x in (33, 41, 45):
    d.box(x, Y, 14, x + 1, Y, 14, "barrel[facing=up]")
Y = 81                                                            # The one who signals to the crane
d.box(36, Y, 39, 38, Y, 39, "air")
d.box(28, Y, 24, 29, Y, 24, ORANGE)
d.set(28, Y + 1, 24, lever("south"))
d.set(29, Y + 1, 24, "bell[attachment=floor,facing=north]")
pen.chair(28, Y, 25, "south")
d.loot(53, Y, 24, "warehouse", "west")
for x in (33, 38, 43):
    pen.crates(x, Y, 14, x)

# Pipes and cables that run up the whole height, and how many platforms there are below this one, in dots
for x, block in ((51, "waxed_copper_block"), (52, WHITE), (30, GREY)):
    for y in range(1, CRANE):
        if d.get(x, y, 14) in (None, DECK):
            d.set(x, y, 14, PALE if y % 8 == 4 else block)
for k, y in enumerate(LEVELS, 1):
    d.box(24, y + 1, 13, 58, y + 3, 13, lambda x, yy, z: None if d.get(x, yy, z) != WHITE else ORANGE if yy == y + 3 else "light_gray_terracotta" if k % 2 else "white_terracotta")
    for n in range(k):
        d.set(32 + n % 5 * 2, y + 6 - n // 5 * 2, 13, ORANGE)
    for z in range(23, 42, 6):                                    # Hoses on the outer side of the towers
        d.set(20, y + 2, z, GREY)
        d.set(54, y + 2, z, GREY)
        d.set(20, y + 1, z, PALE)
        d.set(54, y + 1, z, PALE)
d.box(35, TOP + 1, 58, 39, TOP + 1, 58, BARS)                     # The parapet is lower here
d.clear(35, TOP + 2, 58, 39, TOP + 2, 58)

# On the roof: two deckchairs facing the pad, a telescope, a crate of bottles
d.set(36, TOP + 1, 55, stairs("spruce", "north"))
d.set(38, TOP + 1, 55, stairs("spruce", "north"))
d.set(36, TOP + 1, 56, slab("spruce"))
d.set(38, TOP + 1, 56, slab("spruce"))
d.set(37, TOP + 1, 55, "barrel[facing=up]")
d.set(37, TOP + 2, 55, "flower_pot")
d.set(41, TOP + 1, 56, "andesite_wall")
d.set(41, TOP + 2, 56, "lightning_rod[facing=south]")
d.loot(34, TOP + 1, 55, "treasure", "south")
d.set(34, TOP + 1, 54, "orange_wool")

# ------------------------------------------------------------------------------------------------ The wings


def wing(x1, x2, z1, z2, top):
    """A low building against the hall: piers, two bands of windows, a cornice."""
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.walls(x1, 1, z1, x2, top + 1, z2, "wall")
    d.walls(x1, 1, z1, x2, 1, z2, "foundation")
    d.box(x1 + 1, top, z1 + 1, x2 - 1, top, z2 - 1, "flat_roof")
    d.box(x1 + 1, top - 1, z1 + 1, x2 - 1, top - 1, z2 - 1, PALE)
    d.walls(x1, top, z1, x2, top, z2, "trim")
    d.walls(x1, top + 2, z1, x2, top + 2, z2, slab("trim"))


for x1, x2, side, plane in ((2, 13, "west", 2), (61, 72, "east", 72)):
    wing(x1, x2, 14, 56, 10)
    put = pen.face(side, plane)
    for z in range(14, 57, 7):
        for y in range(1, 11):
            put(z, y, 1, "foundation" if y < 2 else "trim" if y == 10 else "accent")
        if z < 56:
            for a in range(z + 2, z + 6):
                for y in (2, 3, 7, 8):
                    put(a, y, 0, "glass_pane")
                put(a, 1, 1, slab("trim", top=True))
                put(a, 6, 1, slab("trim", top=True))
                put(a, 9, 0, "trim")
                put(a, 4, 0, "accent")
                put(a, 5, 0, "accent")
    face = pen.face("south", 56)
    for a in (x1 + 2, x1 + 3, x2 - 3, x2 - 2):
        for y in (2, 3, 7, 8):
            face(a, y, 0, "glass_pane")
        face(a, 9, 0, "trim")

# ---- West, below: the machine shop, as high as the wing, and the clean room
d.box(3, 0, 15, 12, 0, 33, PALE)
d.box(3, 1, 34, 12, 9, 34, WHITE)
d.clear(13, 1, 24, 15, 5, 29)                                     # The gate to the hall
d.box(13, 6, 23, 13, 6, 30, ORANGE)
d.box(13, 1, 15, 13, 9, 23, WHITE)
d.box(13, 1, 30, 13, 9, 55, WHITE)
d.box(13, 0, 24, 15, 0, 29, lambda x, y, z: ORANGE if (x + z) % 4 < 2 else BLACK)
d.door(2, 1, 21, "east")
d.box(2, 1, 20, 2, 3, 20, "accent")
d.box(2, 3, 21, 2, 3, 21, LAMP)
for z in range(15, 34):
    if z in (18, 25, 31):
        d.box(3, 9, z, 12, 9, z, GREY)
        d.set(5, 8, z, LAMP)
        d.set(10, 8, z, LAMP)
d.box(8, 8, 16, 8, 8, 32, ORANGE)                                 # A small crane with a nozzle on its hook
d.box(8, 5, 22, 8, 7, 22, chain())
d.box(7, 4, 21, 9, 4, 23, "waxed_cut_copper_slab[type=top]")
d.set(8, 4, 22, GREY)
d.box(7, 3, 21, 9, 3, 23, GREY)
d.set(8, 3, 22, "air")
d.box(6, 1, 20, 10, 1, 24, "air")
for i, (x, z) in enumerate(((3, 16), (3, 18), (3, 24), (3, 26))):
    d.set(x, 1, z, ["blast_furnace[facing=east,lit=false]", "stonecutter[facing=east]", "anvil[facing=north]", "grindstone[face=floor,facing=east]"][i])
d.box(5, 1, 15, 11, 1, 15, "smithing_table")
d.box(5, 3, 15, 11, 3, 15, slab("spruce", top=True))
for x in (5, 7, 8, 10):
    d.set(x, 4, 15, ["lightning_rod[facing=up]", "flower_pot", "barrel[facing=up]"][x % 3])
d.set(6, 2, 15, "orange_carpet")
d.set(9, 2, 15, "white_carpet")
d.box(6, 1, 28, 6, 1, 31, log("stripped_spruce_log", "z"))        # A lathe
d.set(6, 2, 28, GREY)
d.set(6, 2, 31, GREY)
d.box(6, 2, 29, 6, 2, 30, log("quartz_pillar", "z"))
d.set(7, 2, 28, lever("east", "wall"))
for z in (17, 20):                                                # Two more machines, and bars of metal
    d.box(6, 1, z, 7, 1, z, STEEL)
    d.set(6, 2, z, "grindstone[face=floor,facing=west]")
    d.set(7, 2, z, GREY)
    d.set(8, 1, z, lever("east", "wall"))
d.box(10, 1, 31, 10, 1, 33, log("quartz_pillar", "z"))
d.box(11, 1, 31, 11, 2, 33, log("quartz_pillar", "z"))
d.box(11, 1, 31, 11, 1, 33, "waxed_copper_block")
d.set(9, 1, 32, "crafting_table")
d.set(9, 2, 32, "orange_carpet")
d.loot(12, 1, 17, "tools", "west")
d.box(12, 1, 18, 12, 2, 20, "barrel[facing=west]")
d.box(3, 5, 33, 12, 5, 33, STEEL)
pen.rail(5, 6, 33, 12, 33)
d.flight(4, 1, 28, "south", 5, width=2, material="polished_andesite", under="polished_andesite")
pen.rail(5, 2, 29, 5, 29)
d.door(3, 6, 34, "south")

d.box(3, 0, 35, 12, 0, 40, QUARTZ)
d.box(3, 1, 41, 12, 4, 41, WHITE)
d.box(5, 2, 41, 10, 3, 41, "glass")
d.clear(13, 1, 37, 15, 2, 38)                                     # Airlock: change shoes, hang up the coat
d.door(14, 1, 37, "west", hinge="left")
d.door(14, 1, 38, "west", hinge="right")
d.box(3, 1, 35, 3, 1, 40, stairs("smooth_quartz", "west"))
for x in (5, 7, 9):
    d.box(x, 1, 35, x, 2, 35, "quartz_block" if x != 7 else "orange_concrete")
d.box(6, 1, 35, 6, 1, 35, "white_wool")
d.box(8, 1, 37, 8, 1, 38, "light_blue_carpet")
d.box(3, 5, 35, 12, 5, 45, WHITE)
d.box(3, 0, 41, 12, 0, 55, lambda x, y, z: QUARTZ if (x + z) % 2 else "white_concrete")
for y in range(1, 10):                                            # White to the last corner
    for a in range(42, 56):
        if (y, a) not in {(y, a) for y in (2, 3, 7, 8) for a in (44, 45, 46, 47, 51, 52, 53, 54)} and (y > 5 or y < 5) and (a > 45 or y < 5):
            d.set(3, y, a, WHITE)
    for a in range(4, 13):
        if not (y in (2, 3, 7, 8) and a in (4, 5, 10, 11)):
            d.set(a, y, 55, WHITE)
d.clear(12, 1, 41, 12, 2, 41)
d.door(12, 1, 41, "south", "birch")
d.box(3, 6, 45, 12, 9, 45, lambda x, y, z: WHITE if x in (3, 12) or y == 9 else "glass")
for x in (5, 10):
    for z in (37, 43, 48, 53):
        d.set(x, 4 if z < 45 else 9, z, LAMP)
d.box(6, 1, 48, 10, 1, 52, lambda x, y, z: "air" if x in (6, 10) and z in (48, 52) else PALE)       # A moon that never went up
d.box(7, 2, 49, 9, 4, 51, "honeycomb_block")
d.set(8, 5, 50, WHITE)
d.box(7, 6, 49, 9, 6, 51, slab("smooth_quartz"))
d.set(8, 6, 50, "lightning_rod[facing=up]")
d.box(4, 3, 50, 6, 3, 50, "daylight_detector[inverted=false,power=0]")
d.box(4, 2, 50, 6, 2, 50, "blue_glazed_terracotta")
d.box(10, 2, 50, 11, 2, 50, "blue_glazed_terracotta")
d.box(10, 3, 50, 11, 3, 50, "daylight_detector[inverted=false,power=0]")
d.set(8, 3, 52, ORANGE)
pen.table(4, 1, 44, 4, 47, thing="comparator[facing=east,mode=compare,powered=false]")
d.set(4, 2, 46, "white_carpet")
pen.chair(5, 1, 45, "west", "smooth_quartz")
pen.table(6, 1, 54, 9, 54, thing="white_carpet")
d.set(8, 2, 54, "potted_white_tulip")
d.set(11, 1, 53, "spruce_stairs[facing=south,half=bottom]")
d.loot(12, 1, 44, "medical", "west")
# Above: whoever came to see it sat here
d.box(3, 5, 35, 12, 5, 44, "orange_terracotta")
for x in range(4, 12, 2):
    pen.chair(x, 6, 42, "south", "dark_oak")
    d.set(x, 6, 39, stairs("dark_oak", "north"))
d.box(11, 6, 35, 12, 6, 35, "bookshelf")
d.set(10, 6, 35, "lectern[facing=south]")
pen.table(5, 6, 36, 8, 36, top="dark_oak_slab", thing="white_carpet")
d.set(6, 7, 36, "potted_fern")
pen.chair(6, 6, 37, "north", "dark_oak")
d.set(8, 9, 40, LAMP)
d.loot(12, 6, 36, "office", "west")

# ---- East, below: lockers and showers, stairs, kitchen, canteen
for z in (23, 29, 37):
    d.box(62, 1, z, 71, 9, z, WHITE)
d.box(61, 1, 15, 61, 9, 55, WHITE)
d.box(62, 5, 15, 71, 5, 55, "floor")
d.box(62, 4, 15, 71, 4, 55, lambda x, y, z: LAMP if (x in (64, 69) and z % 6 == 1) else None)
d.box(62, 0, 15, 71, 0, 22, "light_blue_terracotta")
d.box(62, 0, 24, 71, 0, 28, PALE)
d.box(62, 0, 30, 71, 0, 36, lambda x, y, z: WHITE if (x + z) % 2 else PALE)
d.box(62, 0, 38, 71, 0, 55, lambda x, y, z: "orange_terracotta" if (x // 2 + z // 2) % 2 else "white_terracotta")
d.clear(59, 1, 26, 61, 2, 27)
d.door(60, 1, 26, "east", hinge="left")
d.door(60, 1, 27, "east", hinge="right")
d.door(72, 1, 26, "west")
d.set(72, 2 + 1, 26, LAMP)
d.door(63, 1, 23, "north")
for i, z in enumerate(range(15, 22)):
    if z != 18:
        d.box(71, 1, z, 71, 2, z, ["orange_terracotta", "light_gray_terracotta"][i % 2])
        d.set(70, 2, z, button("west", "wall"))
d.box(68, 1, 15, 68, 1, 21, slab("birch"))
for x in (62, 64, 66):
    d.box(x + 1, 1, 15, x + 1, 2, 16, "white_concrete")
    d.set(x, 3, 15, "lightning_rod[facing=south]")
    d.set(x, 1, 15, "light_blue_carpet")
for x in (62, 64, 66):
    d.set(x, 1, 20, "air")
pen.toilet(62, 1, 19, "east")
pen.toilet(62, 1, 21, "east")
d.box(62, 1, 20, 63, 2, 20, WHITE)
d.set(66, 1, 22, "cauldron")
d.flight(69, 1, 24, "west", 5, material="polished_andesite", under="polished_andesite")
d.flight(65, 6, 28, "east", 5, material="polished_andesite", under="polished_andesite")
d.walls(62, 11, 23, 72, 13, 29, "wall")
d.box(61, 14, 22, 73, 14, 30, slab("trim"))
d.box(62, 14, 23, 72, 14, 29, "flat_roof")
d.box(63, 13, 24, 71, 13, 28, WHITE)
d.box(62, 13, 23, 72, 13, 23, "trim")
d.box(62, 13, 29, 72, 13, 29, "trim")
d.box(70, 10, 24, 71, 10, 28, "floor")
pen.rail(65, 11, 27, 69, 27)
d.door(71, 11, 29, "south", open=True)
pen.rail(65, 6, 25, 69, 25)
d.door(63, 1, 29, "south")                                        # Kitchen
d.box(66, 1, 30, 71, 1, 30, "smoker[facing=south,lit=false]")
d.set(68, 1, 30, "barrel[facing=up]")
d.set(70, 1, 30, "barrel[facing=up]")
d.box(66, 3, 30, 71, 3, 30, slab("birch", top=True))
d.set(67, 2, 30, "cauldron")
d.box(66, 1, 33, 69, 1, 33, "smooth_quartz")
d.set(66, 2, 33, "cake[bites=0]")
d.set(67, 2, 33, "cake[bites=0]")
d.set(69, 2, 33, "flower_pot")
d.set(71, 1, 33, "water_cauldron[level=2]")
d.box(71, 1, 35, 71, 2, 36, "barrel[facing=west]")
d.loot(62, 1, 35, "kitchen", "east")
d.box(65, 1, 37, 70, 1, 37, QUARTZ)
d.box(65, 2, 37, 70, 3, 37, "air")
for x in (65, 67, 68):
    d.set(x, 2, 37, ["flower_pot", "white_carpet"][x % 2])
d.door(63, 1, 37, "south")
d.clear(59, 1, 46, 61, 2, 47)                                     # Canteen
d.door(60, 1, 46, "east", hinge="left", open=True)
d.door(60, 1, 47, "east", hinge="right", open=True)
for n, z in enumerate((40, 43, 50, 53)):
    for x1 in (64, 68):
        pen.table(x1, 1, z, x1 + 2, z, top="birch_slab")
        for i in range(3):
            if (i + n + x1) % 5:
                pen.chair(x1 + i, 1, z - 1, "south", "birch")
            if (i * 2 + n) % 3:
                pen.chair(x1 + i, 1, z + 1, "north", "birch")
            if (i + n) % 3 == 0:
                d.set(x1 + i, 2, z, ["flower_pot", "white_carpet", "potted_dandelion"][(n + x1 // 4) % 3])
d.set(62, 1, 55, "jukebox")
d.set(62, 2, 54, "air")
d.box(62, 3, 41, 62, 3, 43, BLACK)                                # Today there is soup
d.door(66, 1, 56, "north")
d.set(66, 3, 56, LAMP)

# ---- East, above: office, first aid, and the room where the suits were sewn
d.door(63, 6, 23, "north")
d.box(62, 5, 15, 71, 5, 22, "dark_oak_planks")
for x in (65, 69):
    pen.table(x, 6, 19, x + 1, 19, top="dark_oak_slab", thing="white_carpet")
    pen.chair(x, 6, 18, "south", "dark_oak")
d.set(66, 7, 19, "flower_pot")
d.box(65, 6, 15, 70, 7, 15, "bookshelf")
d.loot(62, 6, 16, "office", "east")
d.set(71, 6, 22, "potted_bamboo")
d.box(64, 6, 29, 64, 9, 37, WHITE)
d.clear(62, 6, 29, 63, 8, 29)
d.clear(62, 6, 37, 63, 8, 37)
d.box(65, 5, 30, 71, 5, 36, "white_concrete")
d.door(64, 6, 33, "east", "birch")
d.bed(70, 6, 31, "east", "white")
d.bed(70, 6, 35, "east", "white")
d.box(69, 6, 33, 71, 8, 33, "white_wool")
d.set(66, 7, 29, "green_concrete")
d.box(66, 6, 36, 67, 6, 36, "smooth_quartz")
d.set(66, 7, 36, "brewing_stand")
d.loot(68, 6, 36, "medical", "north")
d.box(62, 5, 38, 71, 5, 55, "birch_planks")
d.box(61, 7, 42, 61, 8, 52, "air")                                # Her window into the hall
d.box(59, 7, 42, 60, 8, 52, "glass_pane")
for z, colour in ((39, "white"), (41, "white"), (43, "orange")):
    pen.suit(70, 6, z, "west", colour)
pen.suit(68, 6, 54, "north", "white", hat=False)
d.box(65, 6, 45, 67, 6, 51, "birch_planks")                       # The cutting table, a suit laid out on it
d.box(66, 7, 47, 66, 7, 49, "white_carpet")
d.set(65, 7, 48, "white_carpet")
d.set(67, 7, 48, "white_carpet")
d.set(66, 7, 46, "white_stained_glass")
d.set(65, 7, 51, "orange_carpet")
for z in (46, 49, 52):
    d.set(71, 6, z, "loom[facing=west]")
    pen.chair(70, 6, z, "east", "birch")
for i, colour in enumerate(("white", "orange", "light_gray", "white", "red", "orange", "blue", "white")):
    d.set(63 + i, 6 + (i % 3 == 0), 55, colour + "_wool")
    d.set(63 + i, 6, 55, colour + "_wool")
d.box(62, 6, 54, 62, 7, 55, "barrel[facing=east]")
d.set(68, 6, 42, "orange_carpet")
d.set(65, 6, 40, "crafting_table")
d.set(65, 7, 40, "flower_pot")
d.loot(62, 6, 52, "home", "east")
for x, z in ((64, 42), (68, 48), (64, 53), (67, 33), (66, 18), (66, 26)):
    d.set(x, 9, z, LAMP)

# The terrace above
for x, z, colour in ((65, 35, "orange"), (69, 41, "white"), (65, 47, "orange"), (69, 52, "white")):
    d.box(x, 11, z, x, 13, z, "spruce_fence")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(x + dx, 14, z + dz, colour + "_carpet" if dx or dz else colour + "_wool")
            if dx or dz:
                d.set(x + dx, 14, z + dz, colour + "_wool")
    d.set(x + 1, 11, z, slab("birch", top=True))
    pen.chair(x + 1, 11, z + 1, "north", "birch")
    pen.chair(x - 1, 11, z, "east", "birch")

# ---- North: the engine shop, 16 high
d.box(18, 0, 2, 56, 0, 11, "foundation")
d.box(19, 0, 3, 55, 0, 11, PALE)
d.walls(18, 1, 2, 56, 17, 11, "wall")
d.walls(18, 1, 2, 56, 2, 11, "foundation")
d.clear(19, 1, 11, 55, 17, 11)
d.box(19, 1, 12, 55, 15, 12, WHITE)
d.box(19, 16, 3, 55, 16, 11, "flat_roof")
d.box(19, 15, 3, 55, 15, 11, PALE)
d.box(18, 16, 2, 56, 16, 2, "trim")
d.box(18, 16, 2, 18, 16, 11, "trim")
d.box(56, 16, 2, 56, 16, 11, "trim")
d.box(18, 18, 2, 56, 18, 2, slab("trim"))
d.box(18, 18, 2, 18, 18, 11, slab("trim"))
d.box(56, 18, 2, 56, 18, 11, slab("trim"))
back = pen.face("north", 2)
for x1 in (21, 28, 35, 42, 49):                                   # Five windows, and piers between them
    for x in range(x1, x1 + 5):
        for y in range(4, 15):
            if y == 14 and x in (x1, x1 + 4):
                back(x, y, 0, stairs("trim", "west" if x == x1 else "east", top=True))
            else:
                back(x, y, 0, "glass_pane" if y % 4 != 3 else STEEL)
        back(x, 3, 1, slab("trim", top=True))
for x in (18, 19, 26, 27, 33, 34, 40, 41, 47, 48, 55, 56):
    for y in range(1, 17):
        back(x, y, 1, "foundation" if y < 3 else "trim" if y == 16 else "accent")
d.clear(33, 1, 12, 41, 6, 13)
d.box(33, 0, 12, 41, 0, 13, lambda x, y, z: ORANGE if (x + z) % 4 < 2 else BLACK)
d.box(32, 1, 12, 32, 7, 13, ORANGE)
d.box(42, 1, 12, 42, 7, 13, ORANGE)
d.box(32, 7, 12, 42, 7, 13, ORANGE)
for cx, lifted in ((24, 0), (31, 0), (43, 3)):                    # Three engines, one still in the slings
    for up, radius in enumerate((3.2, 3.1, 2.9, 2.6, 2.1, 1.5)):
        pen.disc(cx, 2 + lifted + up, 6, radius, 2 + lifted + up, "waxed_copper_block" if up in (1, 4) else GREY, inner=radius - 1.1)
    d.box(cx - 1, 8 + lifted, 5, cx + 1, 9 + lifted, 7, PALE)
    d.set(cx, 10 + lifted, 6, ORANGE)
    d.box(cx - 2, 9 + lifted, 6, cx - 2, 9 + lifted, 6, "waxed_copper_block")
    d.set(cx + 2, 8 + lifted, 6, "waxed_copper_block")
    if not lifted:
        for x, z in ((cx - 3, 4), (cx + 3, 4), (cx - 3, 8), (cx + 3, 8)):
            d.box(x, 1, z, x, 2, z, ORANGE)
    else:
        for x, z in ((cx - 2, 4), (cx + 2, 4), (cx - 2, 8), (cx + 2, 8)):
            d.set(x, 1, z, ORANGE)
d.clear(23, 1, 6, 25, 2, 9)
d.box(19, 14, 6, 55, 14, 6, ORANGE)
for x in (22, 29, 37, 46, 52):
    d.set(x, 14, 9, LAMP)
d.box(20, 1, 11, 30, 1, 11, lambda x, y, z: ["smithing_table", "spruce_planks", "spruce_planks"][x % 3])
for x, thing in ((21, "orange_carpet"), (23, "lightning_rod[facing=up]"), (26, "flower_pot"), (29, "white_carpet")):
    d.set(x, 2, 11, thing)
d.loot(31, 1, 11, "tools", "north")
d.box(48, 8, 3, 55, 8, 11, DECK)                                  # A gallery in it, from the first platform
d.box(47, 8, 3, 47, 8, 11, ORANGE)
pen.rail(47, 9, 3, 47, 11)
d.clear(50, 9, 12, 50, 10, 13)
d.door(50, 9, 13, "north")
d.box(55, 1, 7, 55, 8, 7, "ladder[facing=west]")
d.box(54, 1, 3, 55, 2, 4, "barrel[facing=south]")
d.box(51, 1, 3, 51, 3, 3, "orange_wool")
pen.table(50, 9, 4, 53, 4, top="spruce_slab", thing="white_carpet")
d.set(52, 10, 4, "potted_blue_orchid")
pen.chair(51, 9, 5, "north", "spruce")
d.box(55, 9, 9, 55, 10, 11, "bookshelf")
d.loot(53, 9, 11, "books", "north")
d.clear(46, 17, 12, 46, 18, 13)                                   # Onto the roof of the shop, from the second platform
d.door(46, 17, 13, "north")
d.set(18, 1, 7, "wall")
d.door(18, 1, 9, "east")
d.set(18, 3, 9, LAMP)
d.set(40, 17, 6, "spruce_stairs[facing=south,half=bottom]")
d.set(41, 17, 6, "barrel[facing=up]")
for x in (24, 32, 50):
    d.box(x, 17, 5, x + 1, 18, 7, WHITE)
    d.box(x, 19, 5, x + 1, 19, 7, slab(QUARTZ))

# ------------------------------------------------------------------------------------------------ Yards

for x, z in ((5, 5), (5, 10), (11, 5)):                           # Bottles of gas as high as houses
    pen.disc(x, 1, z, 1.6, 9, WHITE)
    pen.disc(x, 7, z, 1.6, 7, ORANGE)
    d.set(x, 10, z, ORANGE)
    d.set(x, 11, z, "lightning_rod[facing=up]")
d.box(5, 2, 7, 5, 2, 8, "waxed_copper_block")
d.box(7, 2, 5, 9, 2, 5, "waxed_copper_block")
d.box(11, 2, 7, 11, 2, 11, "waxed_copper_block")
d.box(10, 1, 9, 12, 1, 9, GREY)
d.set(13, 1, 11, "cauldron")
for x in range(60, 71, 2):                                        # Bicycles
    d.set(x, 1, 3, "iron_trapdoor[facing=east,half=bottom,open=true]")
    d.set(x + 1, 1, 3, "andesite_wall")
d.box(59, 4, 2, 72, 4, 5, slab("trim"))
for x in (59, 72):
    for z in (2, 5):
        d.box(x, 1, z, x, 3, z, "trim_wall")
d.box(60, 1, 11, 62, 2, 12, "green_concrete")
d.box(64, 1, 11, 66, 2, 12, "blue_concrete")
pen.crates(69, 1, 11, 1)

# The bell in front of the door, rung whenever one of them left
for x in (21, 25):
    d.box(x, 1, 63, x, 4, 63, "trim")
d.box(20, 5, 63, 26, 5, 63, slab("trim"))
d.box(21, 5, 63, 25, 5, 63, "trim")
d.set(23, 4, 63, "bell[attachment=ceiling,facing=north]")
d.set(23, 0, 63, "paving_2")
d.box(21, 1, 61, 25, 1, 61, "air")
for x in (50, 54, 58):
    d.box(x, 1, 61, x + 1, 1, 61, stairs("wood", "north"))
for x in (17, 57):
    pen.mast(x, 1, 68, 14)
for x in (29, 45):
    for z in (70, 74):
        d.set(x, 1, z, ORANGE)
        d.set(x, 2, z, LAMP)
for x, z in ((6, 70), (12, 71), (66, 70)):
    d.tree(x, 1, z, 5)
# The bus that fetched the night shift
d.box(62, 1, 60, 69, 3, 62, lambda x, y, z: ORANGE if y == 1 else "glass" if y == 2 and x not in (62, 65, 69) else WHITE)
d.box(62, 4, 60, 69, 4, 62, slab(QUARTZ))
d.box(63, 2, 61, 68, 3, 61, "air")
for x in (63, 68):
    for z in (60, 62):
        d.set(x, 1, z, "polished_blackstone")
d.box(63, 1, 61, 68, 1, 61, GREY)
d.box(66, 2, 62, 66, 3, 62, "air")
d.set(66, 1, 62, slab("polished_andesite"))
d.set(64, 2, 61, stairs("waxed_cut_copper", "east"))
d.set(68, 2, 61, stairs("waxed_cut_copper", "west"))

d.mark(37, 1, 74, "road", "south")
d.save()
