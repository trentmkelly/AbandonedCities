"""A mine on a hill: two great wheels over a timber headframe, and everything a shift passed on its way down.

  West    the shaft with its cages under the headframe; a gantry for the tubs to the ore house on stilts; the spoil tip
  East    winding house with drum and flywheel, boilers and their chimney
  South   changing house, where the miners' clothes still hang on their chains, lamp room, the manager's minerals
  Below   the first few metres of a drift, from the shaft to a way out by foot, and what lies behind the rockfall
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("mine_headframe", "Mine headframe", entrance=25)

WHITE, PALE, GREY, STEEL = "white_concrete", "light_gray_concrete", "gray_concrete", "polished_deepslate"
LAMP, BARS, IRON = "redstone_lamp", "iron_bars", "iron_block"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"
TIMBER, BEAM = "wood_log[axis=y]", "wood_beam[axis=y]"


def wire(axis):
    return f"iron_chain[axis={axis}]"


def face(side, plane):
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def shell(cx, cz, y, inner, outer, block):
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(x - cx, z - cz) <= outer and 0 <= x < 48 and 0 <= z < 48:
                d.set(x, y, z, block)


def disc(cx, cy, z, inner, outer, block):
    """An upright ring that faces north and south."""
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for y in range(math.floor(cy - outer), math.ceil(cy + outer) + 1):
            if inner < math.hypot(x - cx, y - cy) <= outer:
                d.set(x, y, z, block)


def strut(x1, y1, z1, x2, y2, z2, block=TIMBER, thick=(0, 0)):
    """A beam that may lean, without gaps where it steps sideways; `thick` adds a second row along x or z."""
    steps = max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)) * 2
    for i in range(int(steps) + 1):
        t = i / steps
        for a in {0, thick[0]}:
            for b in {0, thick[1]}:
                d.set(round(x1 + (x2 - x1) * t) + a, round(y1 + (y2 - y1) * t), round(z1 + (z2 - z1) * t) + b, block)


def arched(side, plane, a1, a2, y1, y2):
    """A window with a round head, glass set one block back behind a stone frame."""
    put = face(side, plane)
    low, high = ("north", "south") if SIDES[side][0] else ("west", "east")
    middle, half = (a1 + a2) / 2, (a2 - a1 + 1) / 2
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "glass_pane")
        put(a, y1 - 1, 1, slab("trim", top=True))
    put(a1, y2, 0, stairs("trim", low, top=True))
    put(a2, y2, 0, stairs("trim", high, top=True))
    for a in range(a1, a2 + 1):
        put(a, y2 + 1, 0, "trim")
        put(a, y2 + 1, 1, slab("trim"))


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 47, 0, 47, "cobbles")
d.box(22, 0, 26, 28, 0, 47, "paving")
d.box(21, 0, 9, 31, 0, 25, "coarse_dirt")
for x in range(21, 32):
    for z in range(9, 26):
        if (x * 7 + z * 11) % 5 < 2:
            d.set(x, 0, z, "gravel" if (x + z) % 2 else "cobbles")

# ------------------------------------------------------------------------------------------------ The headframe

BANK, DECK = 6, 30                                                # Where the tubs come out; where the wheels stand
LEGS = ((9, 14, 12, 15), (21, 14, 20, 15), (9, 26, 12, 25), (21, 26, 20, 25))   # x, z on the ground and at the deck


def leg_at(leg, y):
    x1, z1, x2, z2 = leg
    t = y / DECK
    return x1 + (x2 - x1) * t, z1 + (z2 - z1) * t


for leg in LEGS:
    x1, z1, x2, z2 = leg
    strut(x1, 1, z1, x2, DECK, z2, TIMBER, (1 if x1 < 15 else -1, 0))
    d.box(min(x1, x1 + (1 if x1 < 15 else -1)), 0, z1 - 1, max(x1, x1 + (1 if x1 < 15 else -1)), 1, z1 + 1, "foundation")
for y in (12, 18, 24, 30):                                        # Rings of beams that tie it together
    (xa, za), (xb, _), (_, zc), _ = (leg_at(leg, y) for leg in LEGS)
    xa, xb, za, zc = round(xa), round(xb), round(za), round(zc)
    d.box(xa, y, za, xb, y, za, log("wood_log", "x"))
    d.box(xa, y, zc, xb, y, zc, log("wood_log", "x"))
    d.box(xa, y, za, xa, y, zc, log("wood_log", "z"))
    d.box(xb, y, za, xb, y, zc, log("wood_log", "z"))
for i, y in enumerate((12, 18, 24)):                              # One brace to a bay, turning back each time
    for n, m in ((0, 1), (2, 3), (0, 2)):
        if i % 2 == (n == 2):
            n, m = m, n
        (xa, za), (xb, zb) = leg_at(LEGS[n], y), leg_at(LEGS[m], y + 6)
        strut(xa, y, za, xb, y + 6, zb, BEAM)
for z in (16, 24):                                                # The long back stays that take the pull of the rope
    strut(21, DECK, z, 28, 1, z, TIMBER, (1, 0))
    d.box(27, 0, z - 1, 30, 1, z + 1, "foundation")
for y in (8, 16, 24):
    x = round(21 + (DECK - y) * 7 / 29)
    d.box(x, y, 16, x, y, 24, log("wood_log", "z"))

# The deck and the two wheels
d.box(10, DECK, 14, 22, DECK, 26, lambda x, y, z: d.get(x, y, z) if d.get(x, y, z) and "log" in d.get(x, y, z) else "wood")
for x in range(10, 23):
    for z in (13, 27):
        d.set(x, DECK, z, stairs("wood", "south" if z < 20 else "north", top=True))
WX, WY, WR = 18, 39, 5.6
for z in (18, 22):
    disc(WX, WY, z, 4.5, WR, STEEL)
    for a in range(-4, 5):
        d.set(WX + a, WY, z, "polished_deepslate")
        d.set(WX, WY + a, z, "polished_deepslate")
        if abs(a) < 4 and a:
            d.set(WX + a, WY + a, z, BARS)
            d.set(WX + a, WY - a, z, BARS)
for z in (16, 24):                                                # Trestles for the axle
    strut(WX - 6, DECK + 1, z, WX, WY - 1, z, TIMBER)
    strut(WX + 5, DECK + 1, z, WX, WY - 1, z, TIMBER)
    d.box(WX - 3, DECK + 5, z, WX + 2, DECK + 5, z, log("wood_log", "x"))
for z in range(16, 25):
    d.set(WX, WY, z, IRON if z in (16, 18, 22, 24) else "polished_basalt[axis=z]")
d.box(WX, WY + 1, 16, WX, WY + 1, 16, "trim_slab")
d.box(WX, WY + 1, 24, WX, WY + 1, 24, "trim_slab")

# ---- Stairs inside the frame: x 17 to 19, seven deep
SX, SZ = 17, 16


for i, level in enumerate((6, 12, 18, 24, 30)):
    if i % 2 == 0:
        d.box(SX, level, SZ + 7, SX + 2, level, SZ + 8, "wood")
        d.flight(SX, level - 5, SZ + 1, "south", 6, material="wood", under=None)
    else:
        d.box(SX, level, SZ - 1, SX + 2, level, SZ, "wood")
        d.flight(SX + 2, level - 5, SZ + 6, "north", 6, material="wood", under=None)
for y in range(2, DECK):                                          # A chain between the flights
    if (y % 6) != 0:
        d.set(SX + 1, y, 19, wire("y"))
        d.set(SX + 1, y, 21, wire("y"))
cells = [(x, z) for x in range(10, 23) for z in range(14, 27) if x in (10, 22) or z in (14, 26)]
for x, z in cells:                                                # Railing round the deck
    if d.get(x, DECK + 1, z) is None:
        d.set(x, DECK + 1, z, "wood_fence")

# ---- The bank: a floor round the shaft where the tubs are run off, with a roof of its own
d.box(9, BANK, 14, 21, BANK, 26, lambda x, y, z: d.get(x, y, z) or ("wood" if not (12 <= x <= 14 and 17 <= z <= 23) and not (17 <= x <= 19 and 17 <= z <= 22) else None))
for x in range(9, 22):
    for z in range(14, 27):
        if (x in (9, 21) or z in (14, 26)) and d.get(x, BANK + 1, z) is None and not (z == 26 and 11 <= x <= 15) and not (z == 14 and 11 <= x <= 15):
            d.set(x, BANK + 1, z, "wood_fence")
for x, z in ((9, 20), (15, 14), (15, 26), (21, 20), (16, 20)):
    d.box(x, 1, z, x, BANK - 1, z, BEAM)
for z in (12, 13, 27, 28):                                        # Pent roofs on the north and south sides
    low = z in (12, 28)
    d.box(8, 11 if low else 11, z, 22, 11, z, slab("roof", top=not low))
# The shaft: ground level collar, two cages, a ladder between them
d.box(11, 0, 16, 15, 0, 24, "foundation")
d.dig(12, -3, 17, 14, 0, 23)
d.box(12, -4, 17, 14, -4, 23, "cobbles")
for y in range(-3, 0):
    for x in (11, 15):
        d.box(x, y, 17, x, y, 23, "stone")
    d.box(12, y, 16, 14, y, 16, "stone")
for x in range(11, 16):
    for z in range(16, 25):
        if x in (11, 15) or z in (16, 24):
            if z != 20:
                d.set(x, 1, z, BARS)
d.set(15, 1, 18, "wood_fence_gate[facing=west,open=true]")
d.set(15, 1, 22, "wood_fence_gate[facing=west,open=false]")
for level, y1 in ((BANK, 7),):
    for x in (11, 15):
        for z in (17, 18, 19, 21, 22, 23):
            if d.get(x, y1, z) is None:
                d.set(x, y1, z, BARS)
d.box(11, -3, 20, 11, 7, 20, "wood")
d.box(12, -3, 20, 12, 7, 20, "ladder[facing=east]")
d.box(11, 7, 20, 11, 7, 20, "wood")
d.box(13, 0, 20, 14, 0, 20, GRATING)
d.box(13, BANK, 20, 14, BANK, 20, GRATING)


def cage(z, y):
    """Three by three, gates open at both ends, hung on its rope. Its floor is layer y."""
    d.box(12, y, z - 1, 14, y, z + 1, GRATING)
    for x in (12, 14):
        for zz in (z - 1, z + 1):
            d.box(x, y + 1, zz, x, y + 3, zz, "waxed_exposed_copper_bars")
    d.box(12, y + 4, z - 1, 14, y + 4, z + 1, "waxed_exposed_cut_copper_slab[type=bottom]")
    d.set(13, y + 4, z, IRON)
    d.box(13, y + 5, z, 13, WY, z, lambda x, y, z: wire("y") if d.get(x, y, z) in (None, "wood") else None)


cage(18, BANK)
cage(22, 0)
d.set(13, BANK + 1, 18, "rail[shape=north_south]")
for z in (18, 22):                                                # Ropes: off the top of the wheels, down to the drum
    d.set(13, DECK, z, wire("y"))
    x1, y1, x2, y2 = 21, WY + 5, 37, 7
    for y in range(y2, y1 + 1):
        x = round(x1 + (y1 - y) / (y1 - y2) * (x2 - x1))
        if d.get(x, y, z) is None:
            d.set(x, y, z, wire("y"))

# ------------------------------------------------------------------------------------------------ Winding house


def hall(x1, z1, x2, z2, eaves):
    """Stone plinth, brick walls with piers, a cornice."""
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.walls(x1, 1, z1, x2, eaves, z2, "wall")
    d.walls(x1, 1, z1, x2, 1, z2, "foundation")


def piers(side, plane, places, top):
    put = face(side, plane)
    for a in places:
        for y in range(1, top + 1):
            put(a, y, 1, "foundation" if y < 3 else "accent")
        put(a, top + 1, 1, slab("trim"))


def pitched(x1, z1, x2, z2, y, ridge):
    """A gable roof with a trim edge at both ends."""
    return d.gable_roof(x1, z1, x2, z2, y, ridge=ridge, gable="wall")


# The ropes were drawn first; keep them where they pass through the roof
ropes = {at: block for at, block in d.blocks.items() if at[0] > 21 and at[2] in (18, 22) and block == wire("y")}
W = (32, 12, 46, 28)
hall(*W, 9)
RIDGE = pitched(31, 11, 47, 29, 9, "z")
d.box(33, 0, 13, 45, 0, 27, lambda x, y, z: "polished_andesite" if (x + z) % 2 else "smooth_quartz")
for x in range(33, 46):                                           # Open under the rafters
    for z in range(13, 28):
        for y in range(9, 18):
            if d.get(x, y, z) == "wall":
                d.clear(x, y, z, x, y, z)
piers("south", 28, (32, 36, 42, 46), 8)
piers("north", 12, (32, 36, 42, 46), 8)
piers("west", 32, (12, 17, 23, 28), 7)
piers("east", 46, (12, 17, 23, 28), 7)
for side, plane in (("south", 28), ("north", 12)):
    arched(side, plane, 37, 41, 3, 11)
    for y in (4, 7, 9):
        for x in (38, 40):
            d.set(x, y, plane, BARS)
    for x in (34, 44):
        for y in (3, 4, 5, 6):
            d.set(x, y, plane, "glass_pane")
        d.set(x, 7, plane, "trim")
    d.set(39, 14, plane, "glass_pane")                            # A small round light in the gable
    d.set(39, 15, plane, "glass_pane")
for side, plane in (("west", 32), ("east", 46)):
    for a in (14, 25):
        arched(side, plane, a, a + 1, 3, 6)
    if side == "east":
        arched(side, plane, 19, 21, 3, 6)
for z in range(16, 25):                                           # The dormer through which the ropes run out
    for y in range(12, 18):
        d.set(33, y, z, "wall" if z in (16, 24) or y == 12 else "air")
    d.box(33, 18, z, 37, 18, z, slab("roof"))
for z in (16, 24):
    d.box(33, 11, z, 38, 17, z, lambda x, y, z: d.get(x, y, z) if d.get(x, y, z) and "roof" in d.get(x, y, z) and y < 12 else "wood")
for x in range(34, 39):
    for z in range(17, 24):
        for y in range(11, 18):
            if (d.get(x, y, z) or "").startswith("roof"):
                d.clear(x, y, z, x, y, z)
d.clear(33, 13, 17, 33, 17, 23)
d.box(33, 13, 20, 33, 17, 20, "wood")
d.blocks.update(ropes)

# Drum and engine
DX, DY = 38, 3
d.dig(35, -1, 17, 41, 0, 23)
d.box(35, -2, 17, 41, -2, 23, "foundation")
for y in (-1, 0):
    d.walls(34, y, 16, 42, y, 24, "foundation")
for z in range(17, 24):
    disc(DX, DY, z, -1, 2.6, "wood" if z not in (20,) else "accent")
for z in (17, 20, 23):
    disc(DX, DY, z, 2.6, 3.7, "red_concrete")
for z in (18, 19, 21, 22):                                        # Rope wound on it
    disc(DX, DY, z, 2.3, 3.0, "gray_concrete" if z % 2 else "polished_basalt[axis=z]")
d.box(35, 0, 17, 41, 0, 23, lambda x, y, z: GRATING if d.get(x, y, z) == "air" else None)
for z in (16, 24):
    d.box(DX - 1, 0, z, DX + 1, 1, z, "foundation")
    d.box(DX, 2, z, DX, 3, z, IRON)
d.box(DX, 3, 15, DX, 3, 25, IRON)
disc(DX, DY, 25, -1, 0.5, IRON)
disc(DX, DY, 14, 2.6, 3.6, "green_concrete")                      # The flywheel, half in the floor
for a in range(-2, 3):
    d.set(DX + a, DY, 14, BARS)
    d.set(DX, DY + a, 14, BARS)
d.set(DX, DY, 14, IRON)
d.dig(DX - 2, 0, 14, DX + 2, 0, 14)
d.box(DX - 2, -1, 14, DX + 2, -1, 14, "foundation")
d.box(43, 1, 17, 45, 2, 18, "green_concrete")                     # The steam cylinder and its rods
d.box(43, 3, 17, 45, 3, 18, slab("green_concrete"))
d.box(42, 2, 17, 42, 2, 17, IRON)
d.box(40, 2, 14, 45, 2, 14, "iron_chain[axis=x]")
d.set(45, 2, 14, IRON)
d.box(45, 1, 14, 45, 1, 16, "foundation")
d.box(45, 4, 16, 45, 8, 16, "red_terracotta")
d.walls(34, 1, 16, 42, 1, 24, lambda x, y, z: BARS if d.get(x, y, z) is None else None)
# Where the winder sat, watching two pointers creep up and down
d.box(36, 1, 25, 40, 1, 26, "wood")
d.box(35, 1, 25, 35, 1, 26, slab("wood"))
d.set(38, 2, 26, stairs("red_concrete", "south"))
for x in (37, 39):
    d.set(x, 2, 25, "lever[face=floor,facing=south]")
d.set(36, 2, 25, "stone_button[face=floor,facing=south]")
d.box(40, 2, 25, 40, 5, 25, lambda x, y, z: "white_concrete" if y % 2 else GREY)
d.set(40, 6, 25, slab("polished_deepslate"))
d.set(39, 4, 25, "lever[face=wall,facing=west]")
d.box(39, 2, 25, 39, 2, 25, "lever[face=floor,facing=south]")
d.set(36, 2, 26, "bell[attachment=floor,facing=north]")
d.loot(33, 1, 27, "tools", "north")
d.set(34, 1, 27, "barrel[facing=up]")
d.set(33, 1, 13, "smithing_table")
d.set(34, 1, 13, "water_cauldron[level=1]")
for z in (15, 20, 25):                                            # Ties and lamps under the roof
    d.box(33, 9, z, 45, 9, z, "wood_fence")
    d.set(43, 8, z, LAMP)
    d.set(34, 8, z, LAMP)
d.box(32, 1, 20, 32, 3, 20, "air")                                # The door, towards the shaft
d.door(32, 1, 20, "east")
d.set(32, 3, 20, "glass_pane")
d.box(32, 1, 19, 32, 3, 19, "trim")
d.box(32, 1, 21, 32, 3, 21, "trim")
d.box(31, 4, 19, 31, 4, 21, slab("trim", top=True))
d.set(31, 0, 20, "paving")

# ------------------------------------------------------------------------------------------------ Boilers and chimney

hall(33, 3, 46, 11, 5)
d.box(34, 0, 4, 45, 0, 10, "paving_2")
for i in range(5):                                                # A lean-to against the winding house
    d.box(32, 5 + i, 2 + i * 2, 47, 5 + i, 2 + i * 2, slab("roof"))
    d.box(32, 5 + i, 3 + i * 2, 47, 5 + i, 3 + i * 2, slab("roof", top=True))
for x in (33, 46):
    for z in range(4, 12):
        d.box(x, 6, z, x, 5 + (z - 2) // 2 - 1, z, "wall") if z > 5 else None
piers("north", 3, (33, 37, 42, 46), 4)
for x in (35, 39, 44):
    d.box(x, 3, 3, x, 4, 3, "glass_pane")
    d.set(x, 2, 2, slab("trim", top=True)) if x != 39 else None
for z in (5, 9):
    for x in range(38, 46):
        for dy in range(0, 3):
            for dz in (-1, 0, 1):
                if not (dy == 2 and dz):
                    d.set(x, 1 + dy, z + dz, "red_terracotta" if x > 38 else STEEL)
        d.set(x, 3, z, "red_terracotta")
        for dz in (-1, 1):
            d.set(x, 3, z + dz, stairs("polished_deepslate", "south" if dz < 0 else "north"))
    d.set(38, 1, z, "blast_furnace[facing=west,lit=false]")
    d.set(38, 2, z, "observer[facing=west]")
    d.box(41, 4, z, 41, 4, z, "lightning_rod[facing=up]")
d.box(34, 1, 4, 35, 2, 5, "coal_block")
d.set(36, 1, 4, "coal_block")
d.set(34, 1, 6, "coal_block")
d.box(33, 1, 7, 33, 3, 8, "air")
d.set(36, 1, 10, "barrel[facing=up]")
d.box(37, 1, 10, 37, 2, 10, "barrel[facing=up]")
d.box(37, 1, 4, 37, 2, 4, "coal_block")
CX, CZ = 43, 5                                                    # The chimney grows out of the roof
for y in range(1, 37):
    r = 2.4 - 0.9 * y / 36
    if y > 3:
        shell(CX, CZ, y, r - 1.1, r + (0.9 if y in (34, 35) else 0.2), "trim" if y in (12, 24, 33, 34, 35, 36) else "accent" if y < 8 else "wall")

# ------------------------------------------------------------------------------------------------ Changing house and lamp room

B = (29, 33, 46, 46)
hall(*B, 8)
pitched(28, 32, 47, 47, 8, "x")
for x in range(30, 46):
    for z in range(34, 46):
        for y in range(8, 17):
            if d.get(x, y, z) == "wall":
                d.clear(x, y, z, x, y, z)
d.box(30, 0, 34, 45, 0, 45, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "light_blue_terracotta")
d.walls(30, 1, 34, 45, 7, 45, lambda x, y, z: None)
piers("south", 46, (29, 35, 40, 46), 7)
piers("north", 33, (29, 35, 40, 46), 7)
piers("west", 29, (33, 37, 42, 46), 7)
piers("east", 46, (33, 37, 42, 46), 7)
for side, plane in (("south", 46), ("north", 33)):
    arched(side, plane, 37, 38, 3, 6)
    arched(side, plane, 42, 44, 3, 6)
    for y1, y2 in ((2, 3), (7, 7)):
        d.box(31, y1, plane, 33, y2, plane, "glass_pane")
    face(side, plane)(32, 1, 1, slab("trim", top=True))
arched("east", 46, 39, 40, 3, 9)
d.box(46, 3, 35, 46, 5, 35, "glass_pane")
d.box(46, 3, 44, 46, 5, 44, "glass_pane")
for x in (34, 41):                                                # Louvred cupolas that let the steam out
    d.box(x, 13, 38, x + 2, 16, 41, "wood")
    for z in (38, 41):
        d.box(x, 16, z, x + 2, 16, z, slab("wood", top=True))
    d.box(x, 16, 39, x, 16, 40, slab("wood", top=True))
    d.box(x + 2, 16, 39, x + 2, 16, 40, slab("wood", top=True))
    d.gable_roof(x - 1, 37, x + 3, 42, 17, ridge="z", gable="wood")
    d.box(x, 17, 38, x + 2, 17, 41, "wood")
# Lamp room and way in, x 30 to 34; the wall between it and the hall has a hatch and a door
d.box(35, 1, 34, 35, 11, 45, lambda x, y, z: WHITE if y < 8 or y < 7 + min(z - 32, 47 - z) else None)
d.box(35, 1, 39, 35, 3, 40, "air")
d.box(29, 1, 39, 29, 3, 40, "air")
d.door(29, 1, 39, "east", hinge="right", open=True)
d.door(29, 1, 40, "east", hinge="left")
d.box(29, 3, 39, 29, 3, 40, "glass_pane")
d.box(28, 4, 38, 28, 4, 41, slab("trim", top=True))
d.box(30, 5, 34, 34, 5, 45, "floor")
# Racks of lamps, all home but a few
for z in (34, 45):
    side = "south" if z == 34 else "north"
    for x in range(30, 35):
        for y in (1, 2, 3):
            d.set(x, y, z, "waxed_exposed_copper_bulb[lit=false]" if (x * 5 + y * 3 + z) % 7 else "barrel[facing=up]")
d.box(31, 1, 42, 34, 1, 42, stairs("wood", "south", top=True))   # The counter where one gave a tag and got a lamp
d.box(31, 4, 42, 34, 4, 42, slab("wood", top=True))
d.set(33, 2, 42, "light_gray_candle[candles=4,lit=false]")
d.set(31, 2, 42, "wood_button[face=floor,facing=north]")
# The tag board: a hook for every miner on shift. Most tags came back.
for z in range(35, 38):
    for y in (2, 3, 4):
        d.set(35, y, z, "dark_oak_planks")
        if (y * 3 + z) % 4:
            d.set(34, y, z, "polished_blackstone_button[face=wall,facing=west]" if (y + z) % 2 else "stone_button[face=wall,facing=west]")
for y in (2, 3, 4):
    for z in (43, 44):
        d.set(35, y, z, "dark_oak_planks")
        d.set(34, y, z, "stone_button[face=wall,facing=west]") if (y, z) not in ((3, 43), (2, 44)) and y > 2 else None
d.box(30, 1, 36, 30, 1, 37, stairs("wood", "west"))
d.set(32, 4, 39, LAMP)
def rafters(z):
    return 8 + min(z - 32, 47 - z)


# Up to the manager: a stair along the hall's side of the wall
d.flight(36, 1, 41, "south", 5, material="wood", under="wood")
d.box(35, 6, 45, 35, 8, 45, "air")
d.set(35, 5, 45, "floor")

# The manager's room: his desk over the yard, and the finest stones the mine ever gave
for z, ore in zip(range(35, 44), ("amethyst_block", "raw_gold_block", "emerald_ore", "raw_copper_block", "lapis_block", "deepslate_redstone_ore", "raw_iron_block", "calcite", "cinnabar")):
    d.set(34, 6, z, "wood")
    d.set(34, 7, z, ore if z % 2 else "glass")
    if z % 2 == 0:
        d.set(34, 7, z, ore)
    d.set(34, 8, z, slab("wood"))
d.box(31, 6, 39, 31, 6, 41, stairs("wood", "west", top=True))
d.set(31, 7, 41, "green_candle[candles=1,lit=false]")
d.set(31, 7, 39, "wood_pressure_plate")
d.set(32, 6, 40, stairs("wood", "east"))
d.box(32, 6, 34, 33, 6, 34, "bookshelf")
d.loot(31, 6, 34, "office", "south")
d.box(32, 6, 37, 33, 6, 43, "red_carpet")
d.set(33, 6, 45, "potted_fern")
d.box(29, 7, 39, 29, 8, 40, "glass_pane")
d.box(29, 6, 39, 29, 6, 40, "trim")
d.box(32, 10, 40, 32, rafters(40) - 1, 40, wire("y"))
d.set(32, 9, 40, LAMP)

# The hall: benches in rows, and over them the clothes of a whole shift, hoisted up out of the wet
SHIRTS = ["blue_wool", "gray_wool", "brown_wool", "light_gray_wool", "green_wool", "cyan_wool", "black_wool", "red_wool"]


n = 0
for x in range(38, 46):
    for z in (36, 38, 40, 42, 44):
        n += 1
        if (x + z // 2) % 2:
            continue
        low = n % 13 == 5                                         # One or two were let down again
        y = 2 if low else 6 + (x * 3 + z) % 3
        d.box(x, y + 1, z, x, rafters(z) - 1, z, wire("y"))
        d.set(x, y, z, SHIRTS[(x * 5 + z * 3) % 8])
        d.set(x, y - 1, z, "polished_blackstone_button[face=ceiling,facing=north]")
for z in (37, 43):
    d.box(39, 1, z, 44, 1, z, stairs("wood", "south" if z < 40 else "north"))
d.box(39, 1, 40, 44, 1, 40, "wood_slab[type=bottom]")
for z in range(38, 43):                                           # The rail where each chain was locked
    d.set(45, 1, z, "wood_fence") if z not in (39, 40, 41) else None
for x in range(38, 46, 2):                                        # Showers along the north wall
    d.box(x, 1, 34, x, 3, 34, "white_stained_glass_pane")
    if x < 45:
        d.set(x + 1, 4, 34, "iron_trapdoor[facing=south,half=top,open=false]")
        d.set(x + 1, 2, 34, "tripwire_hook[facing=south]") if d.get(x + 1, 2, 33) not in (None, "glass_pane") else None
d.set(45, 1, 45, "water_cauldron[level=2]")
d.set(44, 1, 45, "water_cauldron[level=1]")
d.loot(38, 1, 45, "home", "north")
d.set(39, 1, 45, "barrel[facing=up]")
for x in (39, 44):
    d.box(x, rafters(39) - 2, 39, x, rafters(39) - 1, 39, wire("y"))
    d.set(x, rafters(39) - 3, 39, LAMP)

# ------------------------------------------------------------------------------------------------ The gantry and the ore house

d.box(11, BANK, 26, 15, BANK, 33, "wood")
d.box(11, BANK, 7, 15, BANK, 14, "wood")
for z1, z2 in ((27, 32), (7, 13)):
    for x in (10, 16):
        d.box(x, BANK, z1, x, BANK, z2, stairs("wood", "east" if x == 10 else "west", top=True))
        d.box(x, BANK + 1, z1, x, BANK + 1, z2, "wood_fence")
for z in (30, 9):
    for x in (11, 15):
        d.box(x, 1, z, x, 5, z, BEAM)
        d.set(x, 0, z, "foundation")
    d.box(12, 5, z, 14, 5, z, log("wood_beam", "x"))
O = (7, 33, 21, 44)
for x in (7, 14, 21):                                             # Stilts
    for z in (33, 36, 41, 44):
        d.box(x, 0, z, x, 1, z, "foundation")
        d.box(x, 2, z, x, 5 if x == 14 and z in (36, 41) else 11, z, TIMBER)
d.box(7, 5, 33, 21, 5, 33, log("wood_log", "x"))
for z in (36, 41, 44):
    d.box(7, 5, z, 21, 5, z, log("wood_log", "x"))
for x in (7, 14, 21):                                             # Knees
    for z, side in ((37, "north"), (40, "south")):
        d.set(x, 4, z, stairs("wood", side, top=True))
d.box(7, 6, 33, 21, 6, 44, "wood")


def boards(x, y, z):
    return d.get(x, y, z) if "log" in (d.get(x, y, z) or "") else "wall" if y < 8 else "wood"


d.walls(7, 7, 33, 21, 11, 44, boards)
OR = pitched(6, 32, 22, 45, 11, "z")
for x in range(8, 21):
    for z in range(34, 44):
        for y in range(11, 20):
            if d.get(x, y, z) == "wall":
                d.clear(x, y, z, x, y, z)
for x in range(7, 22):
    for y in range(12, 20):
        for z in (33, 44):
            if d.get(x, y, z) == "wall":
                d.set(x, y, z, "wood")
d.box(7, 11, 33, 21, 11, 33, log("wood_log", "x"))
d.box(7, 11, 44, 21, 11, 44, log("wood_log", "x"))
south = face("south", 44)
for a1, a2 in ((9, 11), (17, 19)):
    for x in range(a1, a2 + 1):
        d.box(x, 8, 44, x, 9, 44, "glass_pane")
        south(x, 7, 1, slab("wood", top=True))
        south(x, 10, 1, slab("wood"))
d.box(13, 13, 44, 15, 14, 44, "glass_pane")
d.box(13, 7, 44, 15, 9, 44, "air")                                # A loading door with a hoist over it
d.box(12, 6, 45, 16, 6, 45, stairs("wood", "north", top=True))
d.box(13, 7, 45, 15, 7, 45, "wood_fence")
d.box(14, 16, 44, 14, 16, 46, "wood_beam[axis=z]")
d.box(14, 11, 46, 14, 15, 46, wire("y"))
d.set(14, 10, 46, "barrel[facing=up]")
for side, plane in (("west", 7), ("east", 21)):
    for z in (38, 39):
        d.box(plane, 8, z, plane, 9, z, "glass_pane")
        face(side, plane)(z, 7, 1, slab("wood", top=True))
        face(side, plane)(z, 10, 1, slab("wood"))
d.box(12, 7, 33, 14, 9, 33, "air")                                # Where the gantry comes in
d.box(14, 10, 33, 14, 11, 33, TIMBER)
# Rails, a turntable, two chutes
d.box(13, BANK + 1, 7, 13, BANK + 1, 16, "rail[shape=north_south]")
d.box(13, BANK + 1, 24, 13, BANK + 1, 35, "rail[shape=north_south]")
d.box(9, 7, 36, 19, 7, 36, "rail[shape=east_west]")
d.set(13, 6, 36, IRON)
d.clear(13, 7, 36, 13, 7, 36)


def tub(x, y, z, load=None, along="z"):
    """A mine tub: wheels, an iron box, sometimes something in it."""
    for i in (0, 1):
        px, pz = (x, z + i) if along == "z" else (x + i, z)
        d.set(px, y, pz, "waxed_exposed_cut_copper_slab[type=top]")
        d.set(px, y + 1, pz, load or "waxed_exposed_copper_trapdoor[facing=north,half=bottom,open=false]")


tub(13, 7, 29, "coal_block")
tub(13, 7, 9)
tub(16, 7, 36, "raw_iron_block", "x")
for x1, ore in ((9, "coal_block"), (16, "raw_iron_block")):       # Hoppers: open above, narrow below, over the wagons
    d.clear(x1, 6, 37, x1 + 3, 6, 40)
    d.walls(x1 - 1, 7, 37, x1 + 4, 7, 41, lambda x, y, z: "wood_fence" if d.get(x, y, z) is None else None)
    d.clear(x1, 7, 37, x1 + 3, 7, 37)
    d.walls(x1 - 0, 5, 37, x1 + 3, 6, 40, "wood")
    d.box(x1 + 1, 5, 38, x1 + 2, 5, 39, ore)
    d.walls(x1, 4, 37, x1 + 3, 4, 40, lambda x, y, z: stairs("wood", "south" if z == 37 else "north" if z == 40 else "east" if x == x1 else "west", top=True))
    d.box(x1 + 1, 4, 38, x1 + 2, 4, 39, ore)
    d.box(x1 + 1, 3, 38, x1 + 2, 3, 39, "iron_trapdoor[facing=north,half=top,open=false]")
d.box(0, 0, 38, 27, 0, 39, "paving_2")
d.box(0, 1, 39, 24, 1, 39, "rail[shape=east_west]")
for x1, ore in ((8, "coal_block"), (15, None)):                   # Railway wagons waiting below
    d.box(x1, 1, 38, x1 + 5, 1, 39, "polished_deepslate_slab[type=top]")
    d.walls(x1, 2, 38, x1 + 5, 2, 39, "roof")
    if ore:
        d.box(x1 + 1, 2, 38, x1 + 4, 2, 39, ore)
# The picking table, where stone was sorted from ore by hand
d.box(9, 7, 42, 13, 7, 42, stairs("wood", "south", top=True))
for x in range(9, 14):
    d.set(x, 8, 42, ["coal_block", None, "stone_button[face=floor,facing=north]", "black_carpet", "raw_iron_block"][x % 5])
d.loot(20, 7, 43, "warehouse", "north")
d.set(19, 7, 43, "barrel[facing=up]")
d.set(8, 7, 34, "barrel[facing=up]")
d.set(8, 7, 35, "barrel[facing=up]")
for x in (11, 17):
    d.box(x, 12, 38, x, 14, 38, wire("y"))
    d.set(x, 11, 38, LAMP)

# ------------------------------------------------------------------------------------------------ The spoil tip

for x in range(0, 21):
    for z in range(0, 13):
        r = math.hypot((x - 9) * 0.92, z - 5)
        h = round(6.6 * (1 - min(1, r / 9.6) ** 1.2) + 0.6 * math.sin(x * 1.1 + z) * math.cos(z * 1.4))
        for y in range(1, h + 1):
            if d.get(x, y, z) is None and not (y >= 6 and 11 <= x <= 15 and z >= 7):
                q = math.sin(x * 0.7 + y) + math.cos(z * 0.8)
                d.set(x, y, z, "gravel" if q > 1.0 else "tuff" if q < -1.0 else "cobbles")

# ------------------------------------------------------------------------------------------------ Underground


def tunnel(x1, z1, x2, z2, props=None):
    """A drift three high in living rock, its floor on layer -4."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            inside = x1 <= x <= x2 and z1 <= z <= z2
            for y in range(-4, 0):
                at = d.get(x, y, z)
                if inside:
                    d.set(x, y, z, "gravel" if y == -4 and (x * 3 + z) % 4 == 0 else "cobbles" if y == -4 else "air")
                elif at is None and y > -4:
                    k = (x * 7 + z * 13 + y * 5) % 19
                    d.set(x, y, z, "coal_ore" if k in (3, 9) else "iron_ore" if k == 6 else "andesite" if k in (1, 12, 15) else "stone")


def props(cells, axis):
    """Pairs of pit props with a cap across, under the roof."""
    for x, z in cells:
        for a in (-1, 1):
            px, pz = (x + a, z) if axis == "x" else (x, z + a)
            d.box(px, -3, pz, px, -2, pz, "wood_fence")
            d.set(px, -1, pz, log("wood_beam", axis))
        d.set(x, -1, z, log("wood_beam", axis))


tunnel(12, 24, 14, 34)
tunnel(4, 28, 11, 31)
tunnel(15, 28, 18, 29)
tunnel(11, 37, 16, 42)
d.box(12, -3, 16, 14, -1, 16, "stone")
d.box(12, -3, 24, 14, -1, 24, "air")
props(((13, 25), (13, 33)), "x")
d.box(13, -3, 22, 13, -3, 34, "rail[shape=north_south]")
tub(13, -3, 28, "coal_block")
# The stable: two stalls for the ponies that never saw the sun
d.box(4, -3, 30, 4, -3, 31, "hay_block[axis=x]")
d.box(7, -3, 28, 7, -3, 29, "wood_fence")
d.box(9, -3, 28, 9, -3, 29, "wood_fence")
d.set(8, -3, 28, "water_cauldron[level=1]")
d.set(6, -3, 28, "hay_block[axis=z]")
d.set(5, -3, 28, "barrel[facing=up]")
d.loot(10, -3, 31, "tools", "north")
d.set(8, -4, 29, "packed_mud")
# The way out on foot: a stair to the yard, under a small gabled hut
for i in range(4):
    x = 19 + i
    d.box(x, -3 + i, 28, x, 3, 29, "air")
    d.box(x, -4 + i, 28, x, -4 + i, 29, "cobbles") if i else None
    d.box(x, -3 + i, 28, x, -3 + i, 29, stairs("trim", "east"))
    for z in (27, 30):
        d.box(x, -4, z, x, 0, z, "foundation")
d.box(18, -4, 28, 18, -4, 29, "cobbles")
for y in (1, 2, 3):
    for x in range(18, 24):
        d.set(x, y, 27, "wall")
        d.set(x, y, 30, "wall")
    d.box(18, y, 28, 18, y, 29, "wall")
d.box(18, 0, 27, 18, 0, 30, "foundation")
for x in (23,):
    for z in (27, 30):
        d.box(x, 1, z, x, 3, z, "trim")
d.gable_roof(17, 26, 24, 31, 4, ridge="x", gable="wall")
d.box(24, 0, 28, 24, 0, 29, "paving")
d.box(23, 0, 28, 23, 0, 29, "paving")
# Beyond the last props the roof came down; there is room to squeeze past, and someone did
d.box(12, -4, 35, 14, -4, 36, "cobbles")
d.box(12, -3, 35, 14, -1, 36, "cobbles")
d.box(12, -3, 35, 12, -2, 36, "air")
d.set(14, -3, 34, "cobbles")
d.set(14, -2, 34, "gravel")
for x in (10, 17):                                                # A pocket lined with crystal
    for z in range(37, 43):
        for y in (-3, -2, -1):
            if (x + z * 3 + y) % 4 < 3:
                d.set(x, y, z, "amethyst_block" if (z + y) % 3 else "calcite")
for x in range(11, 17):
    for y in (-3, -2, -1):
        if (x * 3 + y) % 4 < 3:
            d.set(x, y, 43, "amethyst_block" if (x + y) % 3 else "calcite")
for x, z in ((11, 42), (16, 41), (15, 42), (16, 37)):
    d.set(x, -3, z, "amethyst_cluster[facing=up]")
d.set(13, 0, 40, "amethyst_block")
d.set(13, -1, 40, "amethyst_cluster[facing=down]")
d.set(15, 0, 38, "amethyst_block")
d.set(15, -1, 38, "large_amethyst_bud[facing=down]")
d.loot(14, -3, 42, "treasure", "north")
d.set(12, -3, 41, "light_gray_wool")                              # He made himself comfortable, and waited
d.set(12, -3, 40, "white_candle[candles=4,lit=false]")
d.set(12, -3, 42, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ Yard: props, saw bench, powder house, fence

for z in (10, 12):                                                # Pit props stacked by length
    d.box(23, 1, z, 29, 1, z, log("wood_log", "x"))
    d.box(23, 1, z + 1, 29, 1, z + 1, log("wood_beam", "x")) if z == 10 else None
    d.box(24, 2, z, 28, 2, z, log("wood_log", "x"))
d.box(24, 2, 11, 28, 2, 11, log("wood_log", "x"))
d.box(25, 3, 11, 27, 3, 11, log("wood_log", "x"))
d.set(24, 1, 21, "stonecutter[facing=west]")
d.box(24, 1, 20, 24, 1, 20, log("wood_beam", "z"))
d.box(24, 1, 22, 24, 1, 22, log("wood_beam", "z"))
d.set(26, 1, 21, "crafting_table")
d.box(23, 0, 2, 30, 0, 7, "foundation")                           # The powder house, dug into its own little hill
for x in range(20, 32):
    for z in range(1, 9):
        r = max(abs(x - 26.0) / 5.8, abs(z - 4.4) / 4.4)
        for y in range(1, 6):
            if r + y * 0.115 < 1.12 and d.get(x, y, z) is None:
                d.set(x, y, z, "grass" if r + (y + 1) * 0.115 >= 1.12 or y == 5 else "dirt")
d.box(23, 1, 3, 29, 4, 7, "foundation")
d.box(24, 1, 4, 28, 3, 6, "air")
d.box(26, 1, 7, 26, 3, 9, "air")
for x in (25, 27):
    d.box(x, 1, 8, x, 3, 8, "trim")
d.box(25, 4, 8, 27, 4, 8, "trim")
d.door(26, 1, 7, "north")
d.set(26, 3, 7, "trim")
d.box(24, 1, 4, 24, 2, 5, "barrel[facing=up]")
d.box(28, 1, 4, 28, 1, 6, "barrel[facing=up]")
d.set(28, 2, 4, "red_wool")
d.set(27, 1, 4, "red_wool")
d.loot(26, 1, 4, "armory", "south")
d.box(20, 0, 9, 32, 0, 9, "coarse_dirt")


def fence_run(x1, z1, x2, z2):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if any(d.get(x, y, z) for y in (1, 2)):
                continue
            if (x if z1 == z2 else z) % 4 == 0:
                d.box(x, 1, z, x, 2, z, "wood_log[axis=y]")
                d.set(x, 3, z, slab("wood"))
            else:
                d.set(x, 1, z, "cobbles")
                d.set(x, 2, z, "wood_fence")


fence_run(0, 47, 21, 47)
fence_run(29, 47, 47, 47)
fence_run(0, 0, 47, 0)
fence_run(0, 1, 0, 36)
fence_run(0, 41, 0, 46)
fence_run(47, 1, 47, 46)
for x in (22, 28):                                                # The gate: a headstock of its own
    d.box(x, 1, 47, x, 5, 47, TIMBER)
    d.set(x, 0, 47, "foundation")
d.box(21, 6, 47, 29, 6, 47, log("wood_log", "x"))
d.box(22, 7, 47, 28, 7, 47, slab("roof"))
d.box(24, 5, 47, 26, 5, 47, "wood")
d.tree(3, 1, 44, 5)
d.tree(3, 1, 33, 4)

# A stone for those who stayed below, with a lamp for each of them
d.box(3, 0, 18, 6, 0, 24, "paving")
d.box(2, 1, 19, 2, 4, 23, "trim")
d.set(2, 5, 21, "trim")
d.box(2, 5, 20, 2, 5, 20, slab("trim"))
d.box(2, 5, 22, 2, 5, 22, slab("trim"))
for z in (19, 20, 22, 23):
    for y in (2, 3):
        d.set(3, y, z, "stone_button[face=wall,facing=east]")
d.set(3, 1, 21, "waxed_copper_bulb[lit=false]")
d.set(3, 2, 21, "light_gray_candle[candles=3,lit=false]")
for z in (19, 23):
    d.set(3, 1, z, "potted_poppy" if z == 19 else "potted_dandelion")
d.box(6, 1, 20, 6, 1, 22, stairs("wood", "east"))

d.loot(11, DECK + 1, 25, "tools", "east")                         # Up under the wheels, with the grease and the spare bolts
d.set(12, DECK + 1, 25, "barrel[facing=up]")
d.loot(45, 1, 27, "office", "west")

d.save()
