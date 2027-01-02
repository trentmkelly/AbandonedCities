"""The pier where it all started: crates out, crews out, letters out; and sometimes somebody waiting for a light on the horizon.

  North    the head with its telescope, gate and bell | rope-bound piles all round | a launch at the pontoon in the west, the berth in the east
  Middle   the pier: crane on its rails, a container on the hook, crates and pipe, the dockers' hut
  South    warehouse with two gables | the gate and the ramp | waiting room, post office, and the watch room above them
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from supply_kit import *
from kit import Design

d = Design("supply_pier", "Supply pier", size=57, world="site", sea=37)

DECK = 3
X1, X2, Z1, Z2 = 17, 39, 4, 37                                      # The pier; a narrower tongue goes on to the edge of the plot


def growth(x, y, z):
    n = (x * 7 + y * 11 + z * 5) % 11
    if y >= 1:
        return "wood_log[axis=y]"
    if y > -5:
        return ("mossy_cobblestone", "dark_prismarine", "prismarine", "green_terracotta")[n % 4]
    return "dark_prismarine" if n < 3 else "stripped_dark_oak_log[axis=y]"


# ------------------------------------------------------------------------------------------------ Land

d.box(0, 0, 37, 56, 0, 56, "cobbles")
d.box(0, 0, 54, 56, 0, 56, "paving")
d.box(0, 0, 37, 56, 0, 38, "trim")
for z in (37, 38):
    d.box(0, 0, z, 56, 0, z, "foundation" if z == 37 else "trim")
for y in range(-12, 0):                                             # The quay wall goes down to the bed
    d.box(0, y, 37, 56, y, 37, "foundation")
d.box(24, 0, 38, 32, 0, 56, "road")
for z in range(44, 57, 3):
    d.set(28, 0, z, "white_concrete")
for x in (23, 33):
    d.box(x, 0, 38, x, 0, 56, "trim")

# ------------------------------------------------------------------------------------------------ The pier

PILES_X, PILES_Z = (18, 23, 28, 33, 38), (5, 11, 17, 23, 29, 35)
for z in PILES_Z:
    for x in PILES_X:
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if x in (18, 38) else ((0, 0), (1, 0)):
            d.box(x + a, -12, z + b, x + a, 1, z + b, growth)
    d.box(X1, 2, z, X2, 2, z, "foundation")
for a, b in zip(PILES_Z, PILES_Z[1:]):                              # Braces along both sides
    for x in (17, 39):
        d.line(x, -3, a, x, 2, b, log("wood_beam", "z"))
for x in PILES_X:
    d.box(x, 2, Z1, x, 2, Z2 - 1, log("wood_log", "z"))
RAILS = (21, 35)
for x in range(X1, X2 + 1):
    for z in range(Z1, Z2 + 1):
        edge_ = x in (X1, X2) or z == Z1
        d.set(x, DECK, z, "trim" if edge_ else "polished_deepslate" if x in RAILS and z > 6 else "paving_2" if x in (22, 34, 20, 36) else "road" if 26 <= x <= 30 else "wood" if x < 20 or x > 36 else "paving")
tongue = rect(25, 0, 31, 3)
for x, z in tongue:
    d.set(x, DECK, z, "trim" if (x, z) in edge(tongue) else "wood")
for x in (26, 30):
    d.box(x, -12, 1, x, 2, 1, growth)
d.box(25, 2, 1, 31, 2, 1, "foundation")
# The ramp up from the street
for i, z in enumerate(range(42, 36, -1)):
    top = i // 2 + 1
    d.box(24, 1, z, 32, top, z, "foundation")
    d.box(24, top, z, 32, top, z, slab("paving") if i % 2 == 0 else "paving")
    for x in (23, 33):
        d.box(x, 1, z, x, top, z, "foundation")
        d.set(x, top + 1, z, "trim_wall")
d.box(X1, 1, 37, X2, 2, 37, lambda x, y, z: "foundation" if not 24 <= x <= 32 else None)
# Side steps, for those who do not want to walk among the lorries
for x1 in (36,):
    for i in range(3):
        for w in (0, 1):
            d.set(x1 + w, 3 - i, 38 + i, stairs("trim", "north"))
            if i < 2:
                d.box(x1 + w, 1, 38 + i, x1 + w, 2 - i, 38 + i, "foundation")
# Edges: bollards, fenders, ladders out of the water
for z in range(8, 35, 6):
    for x in (X1, X2):
        d.set(x, DECK + 1, z, "polished_blackstone_wall")
        out = -1 if x == X1 else 1
        d.box(x + out, -1, z - 1, x + out, 2, z - 1, "stripped_dark_oak_log[axis=y]")
        d.set(x + out, 3, z - 1, slab("dark_oak"))
for x, z, side in ((X1, 32, "west"), (X2, 32, "east"), (X2, 10, "east")):
    out = -1 if side == "west" else 1
    d.box(x, -2, z, x, 2, z, "foundation")
    d.box(x + out, -2, z, x + out, DECK, z, f"ladder[facing={side}]")
head = [(x, z) for x, z in edge(rect(X1, Z1, X2, Z2) | tongue) if z <= 8]
for x, z in head:
    if d.get(x, DECK + 1, z) is None and (x, z) != (28, 0):
        d.set(x, DECK + 1, z, "trim_wall")
d.set(28, DECK + 1, 0, "wood_fence_gate[facing=north,open=false]")
d.mark(28, DECK + 1, 0, "path", "north")
for x, z in ((17, 4), (39, 4), (25, 0), (31, 3)):
    d.set(x, DECK + 2, z, LAMP)
    d.set(x, DECK + 1, z, "trim")
for z in (14, 26):
    for x in (24, 32):
        lamp_post(d, x, DECK + 1, z, 5)
for x in (22, 34):
    lamp_post(d, x, DECK + 1, 36, 4)

# ------------------------------------------------------------------------------------------------ The head: telescope and bell

d.set(30, DECK + 1, 1, "polished_blackstone_wall")                  # The coin telescope
d.set(30, DECK + 2, 1, "grindstone[face=floor,facing=east]")
d.set(30, DECK + 2, 0, "lightning_rod[facing=north]")
d.set(30, DECK + 1, 0, "trim_wall")
d.set(30, DECK + 1, 2, slab("trim"))
d.box(26, DECK + 1, 3, 26, DECK + 1, 2, stairs("wood", "west"))
MX, MZ = 21, 7                                                      # Those who did not come back
d.box(MX - 2, DECK, MZ - 2, MX + 2, DECK, MZ + 2, "trim")
d.box(MX - 1, DECK + 1, MZ - 1, MX + 1, DECK + 1, MZ + 1, "grass_block")
for a, b, block in ((-1, -1, "poppy"), (1, -1, "oxeye_daisy"), (-1, 1, "oxeye_daisy"), (1, 1, "poppy"), (-1, 0, "cornflower"), (1, 0, "poppy"), (0, -1, "poppy"), (0, 1, "allium")):
    d.set(MX + a, DECK + 2, MZ + b, block)
for a in (-1, 0, 1):
    d.set(MX + a, DECK + 1, MZ - 2, stairs("trim", "south"))
    d.set(MX + a, DECK + 1, MZ + 2, stairs("trim", "north"))
    d.set(MX - 2, DECK + 1, MZ + a, stairs("trim", "east"))
    d.set(MX + 2, DECK + 1, MZ + a, stairs("trim", "west"))
d.box(MX, DECK + 1, MZ, MX, DECK + 1, MZ, "trim")
d.box(MX, DECK + 2, MZ, MX, DECK + 4, MZ, "trim_wall")
d.set(MX, DECK + 5, MZ, "trim")
d.set(MX, DECK + 6, MZ, "bell[attachment=floor,facing=north]")
for x, z, block in ((MX + 3, MZ + 1, "potted_poppy"), (MX + 3, MZ, "candle[candles=3,lit=false]"), (MX + 3, MZ + 2, "potted_red_tulip")):
    d.set(x, DECK + 1, z, block)
d.box(33, DECK + 1, 6, 35, DECK + 1, 6, stairs("wood", "south"))
d.set(36, DECK + 1, 6, "barrel[facing=up]")
d.set(37, DECK + 1, 7, "hay_block[axis=x]")

# ------------------------------------------------------------------------------------------------ The crane

CZ1, CZ2, CX, CZ = 14, 21, 28, 17
for z in range(11, 34):
    for x in RAILS:
        if d.get(x, DECK + 1, z) is None:
            d.set(x, DECK + 1, z, "rail[shape=north_south]")
for x in RAILS:                                                     # Buffers at the end of the rails
    d.set(x, DECK + 1, 34, RED)
    d.set(x, DECK + 1, 10, RED)
    d.box(x, DECK + 1, CZ1 - 1, x, DECK + 1, CZ2 + 1, STEEL)        # Bogies
    for z in (CZ1 - 1, CZ2 + 1):
        d.set(x, DECK + 2, z, slab("polished_deepslate"))
    for z in (CZ1, CZ2):
        d.box(x, DECK + 2, z, x, 13, z, RED)
        inner = 1 if x < CX else -1
        d.box(x + inner, 11, z, x + inner, 13, z, RED)
        d.set(x + inner * 2, 12, z, stairs("red_nether_brick", "west" if x < CX else "east", top=True))
    d.line(x, 6, CZ1, x, 13, CZ2, RED)
    d.box(x, 8, CZ1, x, 8, CZ2, RED)
portal = rect(20, 13, 36, 22)
for x, z in portal:
    d.set(x, 13, z, RED if (x, z) in edge(portal) or z in (17, 18) else GRATE)
ladder(d, 21, DECK + 2, 13, CZ2 + 1, "south")
d.set(21, DECK + 2, CZ2 + 1, "ladder[facing=south]")
d.box(21, 8, CZ2, 21, 8, CZ2, RED)
rail(d, portal, 13, gaps=[(21, 22)])
for x in (24, 28, 32):
    d.set(x, 12, 17, LAMP)
d.cylinder(CX, 14, 17.5, 2.6, 15, GREY)                             # The ring it turns on
d.cylinder(CX, 16, 17.5, 3.6, 16, STEEL)
house_ = rect(20, 14, 33, 21)
for x, z in house_:
    d.set(x, 17, z, RED if (x, z) in edge(house_) else GREY)
d.walls(21, 18, 15, 31, 22, 20, WHITE)
d.clear(22, 18, 16, 30, 22, 19)
d.box(21, 23, 15, 31, 23, 20, RED)
for z in (14, 21):
    d.box(21, 23, z, 31, 23, z, "red_nether_brick_slab[type=top]")
d.box(20, 18, 15, 20, 21, 20, GREY)                                 # Counterweight
d.box(20, 22, 15, 20, 22, 20, slab("polished_blackstone"))
for z, side in ((15, "north"), (20, "south")):
    ring(lambda a, y, b: d.set(a, y, z, b), 23, 18, RED)
for z in (15, 20):
    d.box(29, 20, z, 30, 21, z, BARS)
# ... a stair from the portal up to the house
ladder(d, 33, 14, 17, 22, "south")
d.box(33, 14, 21, 33, 16, 21, STEEL)
rail(d, house_, 17, gaps=[(33, 21), (33, 17), (33, 18)])
d.door(31, 18, 19, "west", "spruce", open=True)
for x in (23, 26):
    d.box(x, 18, 17, x, 19, 18, "polished_basalt[axis=z]")
    d.set(x, 18, 16, STEEL)
    d.set(x, 18, 19, STEEL)
d.set(28, 18, 16, "barrel[facing=up]")
d.loot(29, 18, 16, "tools", "south")
d.set(22, 18, 19, "orange_wool")
d.set(26, 22, 18, LAMP)
# ... the cab, hung out to the north-east
d.box(32, 17, 11, 35, 17, 14, GREY)
d.walls(32, 18, 11, 35, 21, 14, lambda x, y, z: WHITE if y in (18, 21) or (x in (32, 35)) == (z in (11, 14)) else PANE)
d.clear(33, 18, 12, 34, 20, 13)
d.box(32, 21, 11, 35, 21, 14, WHITE)
d.clear(33, 18, 14, 33, 19, 14)
chair(d, 33, 18, 12, "east", "mangrove")
d.set(34, 18, 12, "lectern[facing=west]")
d.set(34, 18, 13, "lever[face=floor,facing=east,powered=false]")
d.set(32, 22, 12, LAMP)
d.set(34, 22, 12, None)


# ... the jib
def jib(x):
    return 18 + round((x - 34) * 10 / 19)


for x in range(33, 54):
    h = max(17, jib(x) - 1)
    for z in (16, 19):
        d.set(x, h, z, WHITE)
        d.set(x, h + 2, z, WHITE if (x // 4) % 2 else RED)
        d.set(x, h + 1, z, WHITE if x % 4 == 1 else BARS)
    for z in (17, 18):
        d.set(x, h, z, GRATE)
TIP = jib(53) - 1
for z in range(16, 20):
    d.set(54, TIP, z, RED)
    d.set(54, TIP + 1, z, RED if z in (16, 19) else STEEL)
d.set(54, TIP + 2, 16, LAMP)
d.set(54, TIP + 2, 19, LAMP)
d.loot(53, TIP + 1, 17, "warehouse", "west")
for z in (16, 19):
    d.line(28, 24, z, 24, 30, z, WHITE)
    d.line(21, 24, z, 24, 30, z, WHITE)
d.box(24, 30, 16, 24, 30, 19, RED)
for x in range(25, 54):
    for z in (16, 19):
        d.set(x, 30 - (1 if x > 44 else 0), z, chain("x"))
# ... and what hangs on it since the last shift
for z in (17, 18):
    d.box(53, 12, z, 53, TIP - 1, z, chain())
d.box(52, 11, 15, 54, 11, 20, lambda x, y, z: "yellow_concrete" if x == 53 or z in (15, 20) else None)
container(d, 52, 8, 15, "z", RED, doors="high")

# ------------------------------------------------------------------------------------------------ Cargo on the pier

Y = DECK + 1
container(d, 18, Y, 24, "z", WHITE, trim=RED, doors="low")
container(d, 18, Y + 3, 24, "z", RED, doors="low")
d.box(17, Y, 24, 17, Y, 29, None)
for x, z, high in ((22, 24, 2), (24, 24, 1), (22, 26, 1), (31, 24, 1), (32, 26, 2)):
    crate(d, x, Y, z, high) if d.get(x, Y, z) is None else None
box_crate(d, 22, Y, 29)
box_crate(d, 22, Y + 3, 29)
box_crate(d, 22, Y, 32)
pipes(d, 18, Y, 11, 10, 3, "z", "quartz_pillar", 3)
big_pipe(d, 23, Y, 11, 10)
d.set(25, Y, 32, "barrel[facing=up]")
d.set(25, Y, 31, "barrel[facing=up]")
d.set(25, Y + 1, 31, "barrel[facing=up]")
# A hand truck left half way with one crate on it
d.set(29, Y, 29, flap("iron", "north", open=False))
d.set(29, Y, 30, flap("iron", "north", open=False))
d.set(29, Y + 1, 29, None)
d.set(29, Y, 28, RED)
d.set(29, Y + 1, 28, LID)

# The dockers' hut: a stove, a bench, a draughts board
d.walls(31, Y, 29, 34, Y + 3, 33, "wood")
d.clear(32, Y, 30, 33, Y + 3, 32)
d.box(31, DECK, 29, 34, DECK, 33, "floor")
for x, z in ((31, 29), (34, 29), (31, 33), (34, 33)):
    d.box(x, Y, z, x, Y + 3, z, "wood_log[axis=y]")
d.gable_roof(30, 28, 35, 34, Y + 4, ridge="z", material="roof", gable="wood")
d.door(31, Y, 31, "east")
d.set(34, Y + 1, 31, PANE)
d.set(34, Y + 1, 30, PANE)
d.set(32, Y + 1, 33, PANE)
d.set(33, Y, 30, "furnace[facing=west,lit=false]")
d.box(33, Y + 1, 30, 33, Y + 6, 30, "cobblestone_wall")
d.set(33, Y, 32, "barrel[facing=up]")
d.set(33, Y + 1, 32, "light_weighted_pressure_plate")
d.set(32, Y, 32, stairs("wood", "west"))
d.set(33, Y, 31, slab("wood", top=True))
d.set(32, Y + 3, 31, LAMP)

# ------------------------------------------------------------------------------------------------ The pontoon and the launch

d.box(12, 0, 16, 14, 0, 30, lambda x, y, z: "wood" if z % 4 else "wood_beam[axis=x]")
for z in (17, 29):
    d.box(15, -12, z, 15, 3, z, growth)
    d.set(15, 4, z, LID)
d.box(15, 0, 18, 16, 0, 22, "wood")
for i in range(3):                                                  # Down from the pier
    d.set(16, 3 - i, 20 + i, stairs("wood", "north"))
    d.set(15, 3 - i, 20 + i, stairs("wood", "north"))
for i in range(1, 3):
    for x in (15, 16):
        d.set(x, 2 if i == 1 else 1, 20 + i - 1, "wood")
        d.set(x, 1, 20, "wood")
d.box(15, 0, 23, 16, 0, 24, "wood")
d.box(15, 3, 19, 16, 3, 19, "wood")
d.set(14, 1, 28, "barrel[facing=up]")
d.set(14, 1, 16, "polished_blackstone_wall")
d.set(12, 1, 30, SIGN)
for z in range(15, 30):                                             # The launch: small, white, one cabin
    t = max(0, (z - 15 + 0.5) / 6)
    half = 2.4 * (1 - (1 - min(1, t)) ** 2) if z < 29 else 2
    for x in range(5, 12):
        if abs(x - 8) <= half:
            skin = abs(x - 8) + 1 > half or z == 15 or z == 29 or abs(x - 8) <= 2.4 * (1 - (1 - min(1, max(0, t - 1 / 6))) ** 2) is False
            d.set(x, -1, z, GREY)
            d.set(x, 0, z, RED if skin else "spruce_planks")
            if skin and not (z in (25, 26) and x > 8):
                d.set(x, 1, z, WHITE)
d.box(6, 1, 18, 10, 1, 22, WHITE)
d.box(6, 2, 18, 10, 2, 22, lambda x, y, z: PANE if (x in (6, 10)) != (z in (18, 22)) else WHITE)
d.box(6, 3, 18, 10, 3, 22, lambda x, y, z: RED if x in (6, 10) or z in (18, 22) else WHITE)
d.clear(7, 1, 19, 9, 2, 21)
d.clear(8, 1, 22, 8, 2, 22)
d.set(8, 1, 19, "lectern[facing=south]")
d.set(7, 1, 19, "barrel[facing=up]")
d.set(8, 4, 20, LAMP)
d.set(8, 4, 19, "lightning_rod[facing=up]")
d.box(7, 1, 27, 9, 1, 27, stairs("spruce", "south"))
d.box(11, 0, 25, 11, 0, 26, "spruce_slab[type=top]")

# A navigation buoy in the berth's mouth
for y, r in ((-2, 1.5), (-1, 1.5), (0, 1.5), (1, 1.0), (2, 0), (3, 0)):
    d.cylinder(49, y, 4, r, y, RED if y % 2 == 0 else WHITE)
d.set(49, 4, 4, LAMP)
d.box(49, -12, 4, 49, -3, 4, chain())


# ------------------------------------------------------------------------------------------------ The warehouse

def pen(side, plane):
    """put(along, layer, out, block) on a wall; out 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def window(side, plane, a1, a2, y1, y2, pane=PANE, sill=True):
    put = pen(side, plane)
    low, high = ("north", "south") if SIDES[side][0] else ("west", "east")
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, pane)
        put(a, y2 + 1, 0, "trim")
        if sill:
            put(a, y1 - 1, 1, slab("trim", top=True))
    for a, out in ((a1 - 1, low), (a2 + 1, high)):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "trim")


WX1, WX2, WZ1, WZ2, EAVES = 1, 21, 41, 53, 8
d.box(WX1, 0, WZ1, WX2, 0, WZ2, lambda x, y, z: "smooth_stone" if x != 11 else "polished_andesite")
d.walls(WX1, 1, WZ1, WX2, EAVES - 1, WZ2, "wall")
d.walls(WX1, 1, WZ1, WX2, 1, WZ2, "foundation")
for x1, x2 in ((0, 11), (11, 22)):
    d.gable_roof(x1, WZ1 - 1, x2, WZ2 + 1, EAVES, ridge="z", material="roof", gable="wall")
for z in range(WZ1 - 1, WZ2 + 2):                                   # The gutter between the two roofs
    d.set(11, EAVES, z, "trim")
for z in (WZ1, WZ2):
    for x in (WX1, 11, WX2):
        side = "north" if z == WZ1 else "south"
        out = -1 if side == "north" else 1
        d.box(x, 1, z + out, x, EAVES - 1, z + out, "accent")
        d.set(x, 1, z + out, "foundation")
    for cx in (6, 16):                                              # A round window in every gable
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            d.set(cx - 1 + a, 9 + b, z, PANE)
        for a in (-1, 2):
            d.box(cx - 1 + a, 9, z, cx - 1 + a, 10, z, "trim")
        d.box(cx - 1, 11, z, cx, 11, z, "trim")
        d.box(cx - 1, 8, z, cx, 8, z, "trim")
for z in (44, 47, 50):
    window("west", WX1, z, z + 1, 3, 5)
    window("east", WX2, z, z + 1, 4, 6) if z != 47 else None
for z in (43, 46, 49, 52):
    d.box(WX1 - 1, 1, z, WX1 - 1, EAVES - 1, z, "accent")
    d.set(WX1 - 1, 1, z, "foundation")


def gate(x1, x2, z, side, y2=5):
    """A tall sliding door, pushed half open."""
    put = pen(side, z)
    for x in range(x1, x2 + 1):
        for y in range(1, y2 + 1):
            d.clear(x, y, z, x, y, z)
    for x in range(x1 - 1, x2 + 2):
        put(x, y2 + 1, 0, "trim")
        put(x, y2 + 1, 1, "polished_basalt[axis=x]")
    for y in range(1, y2 + 1):
        put(x1 - 1, y, 0, "trim")
        put(x2 + 1, y, 0, "trim")
    half = (x2 - x1 + 1) // 2
    for x in range(x1 - 1, x1 - 1 + half):
        for y in range(1, y2 + 1):
            put(x, y, 1, WHITE if y == 3 else RED)


gate(14, 18, WZ2, "south")
gate(14, 18, WZ1, "north")
window("south", WZ2, 4, 7, 3, 5)
window("north", WZ1, 4, 7, 3, 5)
d.clear(WX2, 1, 47, WX2, 3, 48)                                     # A way out to the ramp
d.box(WX2, 4, 46, WX2, 4, 49, "trim")
for z in (46, 49):
    d.box(WX2, 1, z, WX2, 3, z, "trim")
for z in (44, 50):                                                  # Posts down the middle
    d.box(11, 1, z, 11, EAVES - 1, z, "wood_log[axis=y]")
d.box(11, EAVES - 1, WZ1 + 1, 11, EAVES - 1, WZ2 - 1, log("wood_beam", "z"))
for z in (44, 47, 50):
    d.box(2 if z != 44 else 12, EAVES - 1, z, 20, EAVES - 1, z, lambda x, y, z: "wood_beam[axis=x]" if x != 11 else None)
    for x in (6, 16):
        if (x, z) != (6, 44):
            d.set(x, EAVES - 2, z, LAMP)
# ... pipe along the west wall, every size in its own bay; the thinnest to the south
for z in (42, 45, 48, 52):
    d.box(2, 1, z, 5, 1, z, "polished_deepslate_wall") if z in (42, 52) else d.set(6, 1, z, "polished_blackstone_wall")
big_pipe(d, 2, 1, 42, 5)
big_pipe(d, 5, 1, 42, 5)
pipes(d, 2, 1, 48, 4, 3, "z", PIPE, 3, posts=False)
for y in (1, 2, 3, 4):                                              # Thin pipe stands upright in a rack
    d.box(6, y, 48, 7, y, 51, lambda x, y, z: BARS if (x + z) % 2 else "lightning_rod[facing=up]") if y < 4 else None
d.box(8, 1, 48, 8, 1, 51, "spruce_fence")
d.box(8, 3, 48, 8, 3, 51, "spruce_fence")
for z in (48, 51):
    d.box(8, 1, z, 8, 3, z, "spruce_fence")
# ... drill bits on a table, teeth up, from the smallest to the largest
d.box(9, 1, 42, 9, 1, 46, "spruce_slab[type=top]")
for z, body in ((42, "waxed_cut_copper"), (43, "waxed_copper_block"), (44, "waxed_exposed_copper"), (45, STEEL)):
    d.set(9, 2, z, body)
    d.set(9, 3, z, "pointed_dripstone[thickness=tip,vertical_direction=up]")
d.box(12, 1, 42, 13, 1, 43, STEEL)                                  # One too large for the table
d.box(12, 2, 42, 13, 2, 43, "waxed_cut_copper")
for x, z in ((12, 42), (13, 43), (13, 42), (12, 43)):
    d.set(x, 3, z, "pointed_dripstone[thickness=tip,vertical_direction=up]")
# ... chain in bins, an anchor against the wall, buoys waiting for spring
for z in (47, 48, 49):
    d.box(12, 1, z, 12, 1 + (z % 2), z, chain("x" if z % 2 else "z"))
    d.set(13, 1, z, "spruce_trapdoor[facing=east,half=bottom,open=true]")
AX, AZ = 20, 44
d.box(AX, 1, AZ, AX, 5, AZ, STEEL)
for a in (-1, 1):
    d.set(AX, 5, AZ + a, STEEL)
    d.set(AX, 1, AZ + a, STEEL)
    d.set(AX, 2, AZ + 2 * a, STEEL)
    d.set(AX, 1, AZ + 2 * a, stairs("polished_deepslate", "south" if a < 0 else "north", top=True)) if a > 0 else None
    d.set(AX, 3, AZ + 2 * a, flap("iron", "west")) if a > 0 else None
d.set(AX, 6, AZ, chain())
for z in (50, 52):
    for y in range(1, 4):
        d.set(20, y, z, RED if y % 2 else WHITE)
    d.set(20, 4, z, "lightning_rod[facing=up]")
d.set(20, 1, 51, WHITE)
d.set(20, 2, 51, RED)
crate(d, 18, 1, 49)
# ... a loft over the western bays, with the storekeeper's table
loft = rect(2, 42, 10, 46)
for x, z in loft:
    d.set(x, 5, z, "floor")
for x in (2, 6):
    d.set(x, 4, 46, "wood_log[axis=y]")
d.flight(10, 1, 51, "north", 5, 1)
rail(d, loft, 5, gaps=[(10, 46), (10, 45)] + [(x, 42) for x in range(2, 10)] + [(2, z) for z in range(42, 47)], block="wood_fence")
d.box(4, 6, 42, 6, 6, 42, stairs("dark_oak", "north", top=True))
d.set(4, 7, 42, "lectern[facing=south]")
d.set(5, 7, 42, "heavy_weighted_pressure_plate")
d.set(6, 7, 42, "candle[candles=2,lit=false]")
chair(d, 5, 6, 43, "north")
d.box(2, 6, 42, 2, 8, 43, "bookshelf")
d.set(2, 6, 45, "white_wool")
d.set(2, 6, 44, "red_wool")
d.loot(8, 6, 42, "warehouse", "south")
d.set(9, 6, 42, "barrel[facing=up]")
d.set(5, 9, 44, LAMP)
d.box(5, 10, 44, 5, 12, 44, chain())
d.loot(19, 1, 42, "tools", "south")
d.set(18, 1, 42, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ Waiting room and post office, the watch room above

OX1, OX2, OZ1, OZ2, UP = 34, 55, 41, 53, 6
d.box(OX1, 0, OZ1, OX2, 0, OZ2, "foundation")
d.box(35, 0, 42, 54, 0, 47, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "light_blue_terracotta")
d.box(35, 0, 49, 54, 0, 52, "floor")
d.walls(OX1, 1, OZ1, OX2, UP, OZ2, "wall")
d.walls(OX1, 1, OZ1, OX2, 1, OZ2, "foundation")
d.box(35, UP, 42, 54, UP, 52, "paving")
d.box(35, UP - 1, 42, 54, UP - 1, 52, "white_terracotta")
for x in range(OX1 - 1, OX2 + 2):                                   # A cornice, and a parapet round the terrace
    d.set(x, UP, OZ1 - 1, stairs("trim", "south", top=True))
    d.set(x, UP, OZ2 + 1, stairs("trim", "north", top=True))
for z in range(OZ1, OZ2 + 1):
    d.set(OX1 - 1, UP, z, stairs("trim", "east", top=True))
    d.set(OX2 + 1, UP, z, stairs("trim", "west", top=True))
for x in range(OX1, OX2 + 1):
    for z in (OZ1, OZ2):
        d.set(x, UP + 1, z, "trim" if x % 4 == 2 else "trim_wall")
for z in range(OZ1, OZ2 + 1):
    for x in (OX1, OX2):
        d.set(x, UP + 1, z, "trim" if z % 4 == 1 else "trim_wall")
for x in (34, 39, 44, 49, 55):
    for z, out in ((OZ1, -1), (OZ2, 1)):
        d.box(x, 1, z + out, x, UP - 1, z + out, "accent")
        d.set(x, 1, z + out, "foundation")
d.box(35, 1, 48, 52, UP - 2, 48, lambda x, y, z: "birch_planks" if y > 1 else "spruce_planks")
d.box(52, 1, 48, 52, UP - 2, 52, "birch_planks")
# The window to the sea
window("north", OZ1, 35, 38, 2, 4)
window("north", OZ1, 40, 43, 2, 4)
window("north", OZ1, 45, 48, 2, 4)
window("south", OZ2, 36, 38, 2, 4)
window("south", OZ2, 46, 48, 2, 4)
window("east", OX2, 44, 45, 2, 4)
window("east", OX2, 50, 51, 2, 4)
window("west", OX1, 50, 51, 2, 4)
d.door(OX1, 1, 44, "east", hinge="left")                            # From the road, and from the street
d.door(OX1, 1, 45, "east", hinge="right")
d.box(OX1, 3, 44, OX1, 3, 45, "trim")
d.door(41, 1, OZ2, "north", hinge="left", open=True)
d.door(42, 1, OZ2, "north", hinge="right")
d.box(41, 3, OZ2, 42, 3, OZ2, "trim")
for x in range(40, 44):
    d.set(x, 4, OZ2 + 1, slab("trim", top=True))
    d.set(x, 4, OZ2 + 2, slab("trim", top=True))
for x in (40, 43):
    d.box(x, 1, OZ2 + 2, x, 3, OZ2 + 2, "trim_wall")
d.set(41, 3, OZ2 + 1, LAMP)
for z in (43, 46):
    d.set(OX1 - 1, 3, z, LAMP)
d.door(36, 1, 48, "south", "birch", open=True)

# ... benches that face the window; bags packed for three weeks; one place by the glass that was used more than the others
for z in (43, 45):
    for x1, x2 in ((36, 39), (42, 45)):
        d.box(x1, 1, z, x2, 1, z, stairs("spruce", "south"))
for x, z, block in ((40, 43, "red_wool"), (41, 45, "blue_wool"), (46, 43, "brown_wool"), (46, 45, "green_wool"), (35, 47, "red_wool")):
    d.set(x, 1, z, block)
d.set(40, 2, 43, "white_carpet")
d.set(46, 2, 43, "brown_carpet")
chair(d, 48, 1, 43, "north", "mangrove")
d.set(47, 1, 42, "spruce_fence")
d.set(47, 2, 42, "potted_poppy")
d.set(48, 1, 42, "red_carpet")
d.set(41, 1, 47, "jukebox")
d.box(38, 1, 47, 39, 2, 47, lambda x, y, z: RED if x == 38 else PALE)   # Machines for coffee and for chocolate
d.set(38, 2, 46, button("north"))
d.set(39, 2, 46, button("north"))
d.box(43, 1, 47, 45, 1, 47, "smooth_quartz")
d.set(43, 2, 47, "flower_pot")
d.set(44, 2, 47, "cake[bites=5]")
d.loot(46, 1, 47, "home", "north")
d.box(49, 1, 42, 49, UP - 2, 47, "birch_planks")                    # Wash room
d.door(49, 1, 46, "east", "birch")
d.box(50, 0, 42, 54, 0, 47, "cyan_terracotta")
d.set(54, 1, 42, stairs("smooth_quartz", "north"))
d.set(51, 1, 47, "cauldron")
d.set(51, 1, 42, "water_cauldron[level=1]")
d.box(53, 1, 42, 53, 3, 42, "birch_planks")
d.box(53, 1, 46, 54, UP - 2, 46, "birch_planks")
for x in (38, 44):
    d.set(x, 4, 44, LAMP)
d.set(51, 4, 44, LAMP)

# ... the wall of mail boxes, one for everybody out there. One has overflowed
for x in range(38, 51):
    for y in (1, 2, 3, 4):
        if y == 1:
            d.set(x, y, 49, "spruce_planks")
        elif x == 45 and y == 2:
            d.set(x, y, 49, "chiseled_bookshelf[facing=south," + ",".join(f"slot_{i}_occupied=true" for i in range(6)) + "]")
        elif (x + y) % 2:
            d.set(x, y, 49, "barrel[facing=south]")
        else:
            d.set(x, y, 49, "chiseled_bookshelf[facing=south," + ",".join(f"slot_{i}_occupied={str((x * 5 + y * 3 + i * 7) % 5 == 0).lower()}" for i in range(6)) + "]")
d.set(45, 1, 50, "white_carpet")
d.set(46, 1, 50, "white_carpet")
d.set(44, 1, 50, "potted_poppy")
d.box(46, 1, 51, 49, 1, 51, stairs("dark_oak", "south", top=True))    # The postmaster's table and scales
d.set(46, 2, 51, "heavy_weighted_pressure_plate")
d.set(47, 2, 51, "white_carpet")
d.set(49, 2, 51, "candle[candles=2,lit=false]")
chair(d, 47, 1, 52, "north", "dark_oak")
d.loot(51, 1, 49, "office", "south")
d.set(35, 1, 52, "barrel[facing=up]")
d.set(35, 1, 51, "barrel[facing=up]")
d.set(35, 2, 52, "barrel[facing=up]")
crate(d, 37, 1, 51)
d.set(43, 4, 51, LAMP)
d.set(49, 4, 51, LAMP)

# ... the stairs, and the watch room over the wash room
d.clear(52, 1, 51, 52, 3, 52)
d.flight(53, 1, 52, "north", 6, 2)
RX1, RX2, RZ1, RZ2, RTOP = 45, 55, 41, 48, 11
d.box(RX1 + 1, UP, RZ1 + 1, RX2 - 1, UP, RZ2 - 1, lambda x, y, z: "floor" if d.get(x, y, z) == "paving" else None)
d.walls(RX1, UP + 1, RZ1, RX2, RTOP - 1, RZ2, lambda x, y, z: "wall" if y == UP + 1 else "trim" if x in (RX1, RX2) and z in (RZ1, RZ2) or y == RTOP - 1 or (x - RX1) % 5 == 0 and z in (RZ1, RZ2) else PANE)
for x in range(52, 56):                                             # The stairs have a little roof of their own behind it
    for z in range(49, 54):
        for y in range(UP + 1, 10):
            if x in (52, 55) or z == 53:
                d.set(x, y, z, "wall" if z == 53 and x in (53, 54) and y == 7 or y == 7 or x in (52, 55) and z == 53 else PANE if (x + z) % 2 and y == 8 else "wall")
        d.set(x, 10, z, "trim" if z < 53 and 52 < x < 55 else slab("trim"))
d.clear(53, UP + 1, RZ2, 54, UP + 3, RZ2)
d.hip_roof(RX1 - 1, RZ1 - 1, RX2 + 1, RZ2 + 1, RTOP)
d.door(RX1, UP + 1, 45, "east", open=True)
for z in (44, 46):
    d.set(RX1, UP + 2, z, "trim")
d.set(RX1, UP + 3, 45, "trim")
d.box(47, UP + 1, 42, 52, UP + 1, 42, stairs("dark_oak", "north", top=True))
d.set(47, UP + 2, 42, "note_block")
d.set(48, UP + 2, 42, "lever[face=floor,facing=north,powered=false]")
d.set(50, UP + 2, 42, "light_weighted_pressure_plate")
d.set(52, UP + 2, 42, "lightning_rod[facing=north]")
chair(d, 50, UP + 1, 43, "north", "mangrove")
d.box(46, UP + 1, 47, 48, UP + 1, 47, "bookshelf")
d.set(47, UP + 2, 47, "potted_fern")
d.set(50, UP + 1, 47, "cartography_table")
d.loot(51, UP + 1, 47, "books", "north")
d.box(RX1 + 1, UP + 4, 44, RX2 - 1, UP + 4, 44, "wood_beam[axis=x]")
d.set(49, UP + 3, 44, LAMP)
# ... its mast, and a lamp that could be seen from far out
d.box(50, 15, 44, 50, 20, 44, lambda x, y, z: WHITE if y % 2 else RED)
d.box(48, 18, 44, 52, 18, 44, BARS)
d.set(50, 18, 44, WHITE)
d.set(50, 21, 44, LAMP)
d.set(50, 22, 44, LID)
# ... chairs on the terrace
deckchair(d, 37, UP + 1, 43, "north")
deckchair(d, 39, UP + 1, 43, "north", "birch", "mangrove")
table(d, 38, UP + 1, 45)
d.box(41, UP + 1, 51, 42, UP + 1, 51, "composter[level=8]")
for x in (41, 42):
    d.set(x, UP + 2, 51, "oak_leaves[persistent=true]")

# ------------------------------------------------------------------------------------------------ The gate to the pier, the street

for x in (23, 33):                                                  # Two pillars and a beam over the road, with the sign on top
    d.box(x, 1, 43, x, 8, 43, RED)
    d.set(x, 1, 43, "foundation")
    d.set(x, 9, 43, WHITE)
    d.set(x, 1, 44, "trim_wall")
    d.set(x, 2, 44, LAMP)
d.box(24, 8, 43, 32, 8, 43, RED)
d.box(24, 7, 43, 32, 7, 43, BARS)
ring(lambda a, y, b: d.set(a, y, 43, b), 26, 9, WHITE, RED)
for x in (27, 29):
    d.set(x, 11, 43, BARS)
for a in (25, 31):
    d.set(a, 9, 43, stairs("red_nether_brick", "east" if a == 25 else "west"))
d.set(23, 1, 47, WHITE)                                             # A barrier, standing open
d.box(23, 2, 47, 23, 6, 47, lambda x, y, z: RED if y % 2 else WHITE)
for x in (3, 19, 37, 53):
    d.set(x, 0, 55, "grass")
    d.tree(x, 1, 55, 5, 2.0)
for x in (9, 46):
    lamp_post(d, x, 1, 55, 4, "trim_wall")
d.box(5, 1, 55, 7, 1, 55, stairs("wood", "north"))
d.box(48, 1, 55, 50, 1, 55, stairs("wood", "north"))
for x in range(11, 14):
    d.set(x, 1, 55, BARS)
# The promenade along the quay
for x in list(range(0, 17)) + list(range(40, 57)):
    if x % 6 == 2:
        d.set(x, 1, 37, "polished_blackstone_wall")
for x in (4, 46):
    d.box(x, 1, 39, x + 2, 1, 39, stairs("wood", "south"))
lamp_post(d, 9, 1, 39, 4, "trim_wall")
lamp_post(d, 52, 1, 38, 4, "trim_wall")

d.save()
