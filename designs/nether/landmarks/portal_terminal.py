"""The Portal terminal: half airport, half railway terminus, for journeys that took one step.

  Middle   the great gate, a horned face of obsidian that stands on clawed feet in an open court; the controllers sat behind its eyes
  South    the forecourt with lava basins and hearse cabs; a nave of ribs between the two wings; information; the departure boards
  West     departures: check-in and the weighing of souls; duty-free and a cafe; the first-class lounge; a tower with four clocks that never agreed
  East     arrivals: customs and the baggage carousel; the immigration office; the crew's coffins; a tower that listened
  Wings    under pointed vaults, gates 1 to 8. The last train was halfway through gate 2 when the gates went out. Its other half stands
           in gate 7
  North    lost luggage and sorting, the endless waiting room above them, a freight yard behind
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, opposite, slab, stairs

d = Design("portal_terminal", "Portal terminal", world="nether")
R = d.random

LAMP = "redstone_lamp"
BLACK, BONE, GLOW, GOLD = "black_concrete", "bone_block[axis=y]", "shroomlight", "gold_block"
CHAIN = "iron_chain[axis=y]"
STONE = "polished_blackstone"
RED = "orange_stained_glass_pane"
SOUL = "soul_lantern[hanging=true]"
F1, F2, TOP = 6, 12, 18                                             # The floors of the two wings beside the nave, and their roof
MID = 27                                                            # The middle line of the vaults and of the great gate
GATES = (15, 27, 39)                                                # Where the gates in the end walls have their middle


# ------------------------------------------------------------------------------------------------ Tools

def right(side):
    """The way that is right for someone who looks at a wall on this side."""
    return ORDER[(ORDER.index(side) + 3) % 4]


def wall_pen(side, x, z):
    """Draws on a wall: put(a, y, out, block), a blocks to the viewer's right of x, z and `out` blocks before it."""
    rx, rz = SIDES[right(side)]
    ox, oz = SIDES[side]
    return lambda a, y, out, block: d.set(x + rx * a + ox * out, y, z + rz * a + oz * out, block)


def obsidian(x=0, y=0, z=0):
    return "crying_obsidian" if R.random() < 0.2 else "obsidian"


FONT = {"1": "010110010010111", "2": "111001111100111", "3": "111001011001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111",
        "7": "111001010010010", "8": "111101111101111", "9": "111101111001111", "0": "111101101101111"}


def digit(put, n, y, out=0, middle=0, ink=GLOW, paper=None):
    """A figure three wide and five high, its lower edge on layer y."""
    for i, dot in enumerate(FONT[str(n)]):
        block = ink if dot == "1" else paper
        if block:
            put(middle + i % 3 - 1, y + 4 - i // 3, out, block)


def spiral(x, z, low, high, start="SE", cage=True):
    """Stairs that wind up the walls of a shaft five blocks square whose north-west corner is x, z. Every side climbs three
    layers from corner to corner, so floors at multiples of 6 meet a landing in the first corner or in the opposite one."""
    d.clear(x, low + 1, z, x + 4, high + 2, z + 4)
    names = ["SE", "SW", "NW", "NE"]
    corners = {"SE": (4, 4), "SW": (0, 4), "NW": (0, 0), "NE": (4, 0)}
    ways = {"SE": "west", "SW": "north", "NW": "east", "NE": "south"}
    level, at = low, names.index(start)
    d.set(x + corners[start][0], level, z + corners[start][1], "trim")
    while level < high:
        cx, cz = corners[names[at % 4]]
        way = ways[names[at % 4]]
        dx, dz = SIDES[way]
        for i in (1, 2, 3):
            d.set(x + cx + dx * i, level + i, z + cz + dz * i, stairs("trim", way))
            if level + i - 1 > low:
                d.set(x + cx + dx * i, level + i - 1, z + cz + dz * i, stairs("trim", opposite(way), top=True))
        level += 3
        at += 1
        cx, cz = corners[names[at % 4]]
        d.set(x + cx, level, z + cz, "trim")
    if cage:                                                        # A rail along the inner edge, and lanterns down the well
        level, at = low, names.index(start)
        while level < high:
            cx, cz = corners[names[at % 4]]
            dx, dz = SIDES[ways[names[at % 4]]]
            ix, iz = SIDES[ORDER[(ORDER.index(ways[names[at % 4]]) + 1) % 4]]
            for i in (1, 2, 3):
                for up in range(0 if level + i > low + 1 else 1, 2):
                    if d.get(x + cx + dx * i + ix, level + i + up, z + cz + dz * i + iz) is None:
                        d.set(x + cx + dx * i + ix, level + i + up, z + cz + dz * i + iz, "wood_fence")
            level += 3
            at += 1
        for y in range(low + 3, high + 3):
            d.set(x + 2, y, z + 2, SOUL if y % 6 == 3 else CHAIN)
        for a in range(1, 4):
            d.box(x + a, high + 1, z + 1, x + a, high + 1, z + 3, "wood_fence")
        d.set(x + 2, high + 1, z + 2, CHAIN)
        d.set(x + 2, high + 2, z + 2, "wood_fence")


def blob(points, block):
    """A tapering body along a line of (x, y, z, radius)."""
    for (x1, y1, z1, r1), (x2, y2, z2, r2) in zip(points, points[1:]):
        steps = int(3 * max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1))) + 1
        for i in range(steps + 1):
            t = i / steps
            x, y, z, r = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, z1 + (z2 - z1) * t, r1 + (r2 - r1) * t
            reach = math.ceil(r)
            for a in range(round(x) - reach, round(x) + reach + 1):
                for b in range(round(y) - reach, round(y) + reach + 1):
                    for c in range(round(z) - reach, round(z) + reach + 1):
                        if (a - x) ** 2 + (b - y) ** 2 + (c - z) ** 2 <= r * r + 0.2:
                            d.set(a, b, c, block)


# ================================================================================================ The shell, west half; mirrored later

# ---- Ground
d.box(0, 0, 0, 43, 0, 87, "paving")
d.box(0, 0, 0, 43, 0, 6, "cobbles")                                 # The freight yard

# ---- The vaults over the wings: two pointed barrels, broken open where the gate stands between them
WX1, WX2, WZ1, WZ2 = 4, 25, 8, 46


def vault(z):
    off = abs(z - MID)
    return 12 + 18 * math.sqrt(max(0.0, 33 ** 2 - (off + 14) ** 2)) / 29.9


RIBS = (4, 11, 18, 25)
d.box(WX1, 0, WZ1, WX2, 0, WZ2, "paving")
d.walls(WX1, 1, WZ1, WX2, 12, WZ2, "wall")
for x in range(WX1, WX2 + 1):
    rib = x in RIBS
    for z in range(WZ1, WZ2 + 1):
        top = round(vault(z))
        out = z - 1 if z < MID else z + 1 if z > MID else z
        low = round(vault(out)) if abs(out - MID) <= 19 else 11
        off = abs(z - MID)
        way = "south" if z < MID else "north"
        for y in range(min(low + 1, top), top + 1):
            if rib:
                d.set(x, y, z, "trim")
            elif off in (5, 6, 7) and x not in (RIBS[0] + 1, RIBS[-1] - 1):
                d.set(x, y, z, "red_stained_glass" if x % 7 not in (0, 3) else "trim")
            else:
                d.set(x, y, z, stairs("roof", way) if y == top and top > low else "roof")
        if rib:                                                     # Ribs stand out above and below
            d.set(x, top + 1, z, stairs("trim", way) if off else "trim")
            for y in range(min(low, top - 1), top):
                d.set(x, y, z, "trim")
            if off % 5 == 2 and off < 18:
                d.set(x, top + 2, z, "trim_wall")
for x in range(WX1, WX2 + 1):                                       # A crest of plates along the ridge, like the back of an animal
    k = (x - WX1) % 7
    high = {0: 5, 1: 4, 2: 2, 3: 1, 4: 1, 5: 1, 6: 3}[k]
    d.box(x, 30, MID, x, 30 + high, MID, "trim" if k in (0, 1) else "accent")
    d.set(x, 31 + high, MID, "trim_wall" if k == 0 else slab("trim"))
# The end wall with its gates, and tracery above them
for z in range(WZ1, WZ2 + 1):
    top = round(vault(z))
    d.box(WX1, 1, z, WX1, top, z, "wall")
    d.box(WX1, 1, z, WX1, 2, z, "foundation")
    off = abs(z - MID)
    for y in range(20, top - 2):
        ring = math.hypot(off, (y - 18) * 1.0)
        if off < 9 and ring > 2:
            d.set(WX1, y, z, "trim" if off in (0, 4, 8) or y == 20 else RED)
    if top > 13:
        d.set(WX1 - 1, top, z, "trim")
        d.set(WX1 - 1, top + 1, z, slab("trim"))
for z in (9, 21, 33, 45):                                           # Buttresses with spikes
    d.box(WX1 - 1, 1, z, WX1 - 1, 15, z, "accent")
    d.box(WX1 - 2, 1, z, WX1 - 2, 9, z, "accent")
    d.box(WX1 - 3, 1, z, WX1 - 2, 2, z, "foundation")
    d.set(WX1 - 3, 3, z, stairs("trim", "east"))
    d.set(WX1 - 2, 10, z, stairs("trim", "east"))
    d.set(WX1 - 1, 16, z, "trim")
    d.box(WX1 - 1, 17, z, WX1 - 1, 18, z, "trim_wall")
# The north wall of the wing
for x in (5, 9, 21, 25):
    d.box(x, 1, WZ1 - 1, x, 11, WZ1 - 1, "accent")
    d.box(x, 1, WZ1 - 2, x, 2, WZ1 - 2, "foundation")
    d.set(x, 3, WZ1 - 2, stairs("trim", "south"))
    d.set(x, 12, WZ1 - 1, "trim")
    d.box(x, 13, WZ1 - 1, x, 15, WZ1 - 1, "trim_wall")
d.box(WX1, 1, WZ1, WX2, 1, WZ1, "foundation")
# Where the vault breaks off towards the court it has teeth
for z in range(WZ1 + 1, WZ2):
    off = abs(z - MID)
    if off % 3 == 1:
        out = z - 1 if z < MID else z + 1
        low = min(round(vault(out)), round(vault(z)) - 1) - 1
        long = 4 if off % 2 else 2
        d.box(WX2, low - long + 1, z, WX2, low, z, BONE)
        d.set(WX2, low - long, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")
for z in (WZ1, WZ2):                                                # The piers it stands on
    d.box(WX2, 1, z, WX2 + 1, 17, z, "trim")

# ---- The great gate
def crust(x, y, z):
    return obsidian()


d.box(26, 1, 24, 32, 36, 30, "accent")
for x, z in ((26, 24), (32, 24), (26, 30), (32, 30)):
    d.box(x, 1, z, x, 36, z, "trim")
for z, out in ((24, -1), (30, 1)):                                  # A spine down each leg, with thorns
    d.box(29, 4, z + out, 29, 34, z + out, "trim")
    for y in range(8, 35, 5):
        d.set(29, y, z + 2 * out, stairs("trim", "south" if out < 0 else "north", top=True))
        d.set(29, y + 1, z + 2 * out, "trim_wall")
    for x in (27, 31):
        d.box(x, 5, z, x, 33, z, "wall")
        for y in (9, 15, 21, 27):
            d.box(x, y, z, x, y + 2, z, "red_stained_glass")
for y in (7, 13, 19, 25, 31):                                       # Bands
    d.box(25, y, 23, 33, y, 31, lambda x, y, z: slab("trim", True) if (x in (25, 33) or z in (23, 31)) and d.get(x, y, z) is None else None)
d.box(33, 1, 25, 34, 36, 29, crust)
d.box(33, 33, 25, 43, 35, 29, crust)
d.box(35, 1, 22, 43, 3, 32, "foundation")
d.box(35, 3, 22, 43, 3, 32, "paving_2")
d.box(33, 3, 25, 43, 3, 29, crust)
for i, z in enumerate((35, 34, 33)):
    d.box(35, 1, z, 43, i + 1, z, "foundation")
    d.box(35, i + 1, z, 43, i + 1, z, stairs("trim", "north"))
for i, z in enumerate((19, 20, 21)):
    d.box(35, 1, z, 43, i + 1, z, "foundation")
    d.box(35, i + 1, z, 43, i + 1, z, stairs("trim", "south"))
# The head: lintel, brows, eyes, fangs
d.box(26, 35, 23, 43, 42, 31, "wall")
d.box(33, 33, 25, 43, 35, 29, crust)
for z, out in ((23, -1), (31, 1)):
    d.box(26, 35, z, 43, 35, z, "trim")
    d.box(26, 34, z, 34, 34, z, stairs("trim", "south" if out < 0 else "north", top=True))
    d.box(26, 43, z + out, 43, 43, z + out, stairs("trim", "south" if out < 0 else "north", top=True))
    d.box(26, 44, z + out, 43, 44, z + out, "trim_wall")
    for x in range(27, 44, 4):
        d.set(x, 44, z + out, "trim")
        d.box(x, 45, z + out, x, 46, z + out, "trim_wall")
    for x in range(30, 43):
        u = (x - 30) / 12
        high = round(42 - 3.2 * u)
        low = round(37.4 - 0.9 * math.sin(math.pi * u) + (1 - u) * 1.6)
        for y in range(low, high + 1):
            edge = y in (low, high) or x in (30, 42)
            slit = x in (36, 37)
            d.set(x, y, z, "obsidian" if slit else GLOW if edge or (x + y) % 4 == 0 else "orange_stained_glass")
        d.box(x, high + 1, z + out, x, high + 1, z + out, "trim")
        d.set(x, high + 1, z + 2 * out, stairs("trim", "south" if out < 0 else "north", top=True))
        d.set(x, low - 1, z + out, slab("trim", True))
    for x, long in ((35, 5), (37, 2), (39, 4), (41, 2), (43, 6)):     # Fangs hang before the opening
        d.box(x, 35 - long, z, x, 34, z, BONE)
        d.set(x, 34 - long, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")
        if long > 3:
            d.box(x, 33, z - out, x, 34, z - out, BONE)
    d.box(42, 36, z + out, 43, 37, z + out, "trim")                   # Nostrils
    d.set(42, 36, z + out, BLACK)
d.box(26, 42, 23, 43, 42, 31, "paving")
d.box(26, 43, 24, 26, 43, 30, "trim_wall")
for x, high in ((43, 9), (42, 7), (41, 4), (40, 3), (39, 5), (38, 2), (37, 1), (36, 3), (35, 1)):  # A crown
    d.box(x, 43, MID, x, 42 + high, MID, "trim" if high > 3 else "accent")
    d.set(x, 43 + high, MID, "trim_wall" if high > 2 else slab("trim"))
blob([(27, 39, MID, 2.6), (22, 39.5, MID, 2.5), (18.5, 42, MID, 2.3), (17, 46, MID, 2), (17.5, 51, MID, 1.6), (20, 55, MID, 1.1), (23, 58, MID, 0.6), (24, 59, MID, 0.3)],
     lambda x, y, z: BONE if y < 55 else "polished_blackstone")
for y in (41, 44, 47, 50):                                          # Rings round the horn
    for x in range(12, 26):
        for z in (24, 25, 26, 27, 28, 29, 30):
            if d.get(x, y, z) == BONE and y in (44, 48):
                d.set(x, y, z, GOLD)
# Feet: three toes each
for x1, x2, long in ((25, 26, 4), (28, 30, 6), (32, 33, 4)):
    for i in range(long):
        z = 31 + i
        high = max(1, 4 - i * 3 // long)
        d.box(x1, 1, z, x2, high, z, "accent" if i % 2 else "trim")
        d.box(x1, high, z, x2, high, z, stairs("trim", "north"))
    d.box(x1, 1, 31 + long, x2, 1, 31 + long, BONE)
    d.box(x1, 2, 31 + long, x2, 2, 31 + long, "smooth_quartz_slab[type=bottom]")
    d.box((x1 + x2) // 2, 1, 32 + long, (x1 + x2 + 1) // 2, 1, 32 + long, "quartz_stairs[facing=north,half=bottom]")

# ---- The wing beside the nave, three storeys and a tower
BX1, BX2, BZ1, BZ2 = 5, 29, 46, 69
d.box(BX1, 0, BZ1, BX2, 0, BZ2, "paving")
for y, block in ((F1, "floor"), (F2, "floor"), (TOP, "flat_roof")):
    d.box(BX1, y, BZ1 + 1, BX2, y, BZ2, block)
d.box(BX1, 1, BZ2, BX2, TOP, BZ2, "wall")
d.box(BX1, 1, BZ1 + 1, BX1, TOP, BZ2, "wall")
d.box(BX2, 1, BZ1, BX2, TOP, BZ2, "wall")
d.box(BX1, 1, BZ1, BX2, TOP, BZ1, lambda x, y, z: "wall" if x > WX2 or y > 12 else None)
d.box(BX1, 13, BZ1, BX2, TOP, BZ1, lambda x, y, z: None if d.get(x, y, z) else "wall")


def bay(put, a, width, low, door=False, spike=True):
    """A pier at a and the bay to its right, `width` blocks between piers."""
    pier(put, a, spike)
    middle = a + 1 + width // 2
    for b in range(a + 1, a + width + 1):
        put(b, F1, 1, slab("trim", True))
        put(b, 1, 0, "foundation")
    for b in (middle - 1, middle + 1):                               # Two lancets as high as two storeys
        for y in range(8, 16):
            put(b, y, 0, RED if y != F2 else "accent")
        put(b, 16, 0, "trim")
        put(b, 7, 1, slab("trim", True))
    for y in range(8, 17):
        put(middle, y, 1, "trim_wall" if y < 16 else "trim")
        put(middle, y, 0, "trim")
        for b in (middle - 2, middle + 2):
            put(b, y, 1, "trim")
    for b, side in ((middle - 1, 1), (middle + 1, -1)):
        put(b, 16, 1, stairs("trim", LEFT if side > 0 else RIGHT, top=True))
    put(middle, 17, 1, "trim")
    if not door:
        for b in range(middle - 1, middle + 2):
            for y in (2, 3, 4):
                put(b, y, 0, RED)
        for b in (middle - 1, middle, middle + 1):
            put(b, 1, 1, stairs("trim", INWARD, top=True))
    for b, side in ((middle - 1, LEFT), (middle + 1, RIGHT)):
        put(b, 4, 0, stairs("trim", side, top=True))


def pier(put, a, spike=True):
    for y in range(1, TOP):
        put(a, y, 1, "foundation" if y < 3 else "accent")
    for y in (1, 2, 3):
        put(a, y, 2, "foundation" if y < 3 else stairs("trim", INWARD))
    put(a, F1, 2, stairs("trim", INWARD, top=True))
    put(a, F1 + 1, 2, "trim_wall")
    if spike:
        put(a, TOP + 1, 1, "trim")
        put(a, TOP + 2, 1, "trim")
        put(a, TOP + 3, 1, "trim_wall")
        put(a, TOP + 4, 1, "trim_wall")


def cornice(put, a1, a2):
    for a in range(a1, a2 + 1):
        put(a, TOP, 1, stairs("trim", INWARD, top=True))
        put(a, TOP + 1, 0, "trim")
        put(a, TOP + 2, 0, "trim_wall" if a % 2 else slab("trim"))


def facing(side):
    global LEFT, RIGHT, INWARD
    INWARD, RIGHT = opposite(side), right(side)
    LEFT = opposite(RIGHT)


# South front, between the tower and the nave
facing("south")
put = wall_pen("south", 12, BZ2)
cornice(put, 0, 17)
for i, a in enumerate((0, 6, 12)):
    bay(put, a, 5, 1, door=i == 1)
pier(put, 17)
# West front
facing("west")
put = wall_pen("west", BX1, 47)
cornice(put, 0, 15)
for a in (0, 5, 10):
    bay(put, a, 5 if a else 4, 1)
# Towards the nave
facing("east")
put = wall_pen("east", BX2, BZ2)
cornice(put, 0, 23)
for i, a in enumerate((2, 7, 12, 17)):
    bay(put, a, 5 if i == 3 else 4, 1, door=i in (1, 3))
pier(put, 23)
for a in (8, 9, 10, 11, 18, 19, 20, 21, 22):                         # Wide openings to the nave
    for y in range(1, 5):
        put(a, y, 0, "air")
        put(a, y, 1, "air")
    put(a, 5, 0, "trim")
    if a in (8, 18):
        put(a, 4, 0, stairs("trim", LEFT, top=True))
    if a in (11, 22):
        put(a, 4, 0, stairs("trim", RIGHT, top=True))
facing("south")
put = wall_pen("south", 12, BZ2)
for a in (8, 9, 10):                                                 # The door to the forecourt
    for y in (1, 2, 3):
        put(a, y, 0, "air")
    put(a, 4, 0, "trim")
    put(a, 5, 1, slab("trim", True))
    put(a, 5, 2, slab("trim", True))
for a in (7, 11):
    put(a, 1, 1, "trim")
    put(a, 2, 1, "trim")
    put(a, 3, 1, "trim")
    put(a, 4, 1, GLOW)
    put(a, 5, 1, "trim")
# The tower at the corner
TX, TZ = 5, 63
d.box(TX, 1, TZ, TX + 6, 24, TZ + 6, lambda x, y, z: "accent" if x in (5, 11) and z in (63, 69) else "wall" if x in (5, 11) or z in (63, 69) else None)
d.box(TX, 1, TZ, TX + 6, 2, TZ + 6, lambda x, y, z: "foundation" if x == 5 or z == 69 else None)
for x, z in ((5, 69), (11, 69), (5, 63)):                            # Its corners
    for dx, dz in SIDES.values():
        a, b = x + dx, z + dz
        if (a < 5 or b > 69) and d.get(a, 5, b) is None:
            d.box(a, 1, b, a, 20, b, "foundation")
            d.box(a, 3, b, a, 20, b, "trim")
            d.set(a, 21, b, stairs("trim", [s for s in SIDES if SIDES[s] == (-dx, -dz)][0]))
for side, x, z in (("south", 8, 69), ("west", 5, 66)):
    facing(side)
    put = wall_pen(side, x, z)
    for y in (3, 9, 15):
        for up in range(3):
            put(0, y + up, 0, RED)
        put(-1, y + 3, 1, stairs("trim", RIGHT, top=True))
        put(1, y + 3, 1, stairs("trim", LEFT, top=True))
        put(0, y + 3, 1, "trim")
        put(0, y - 1, 1, slab("trim", True))

# ---- The nave of ribs
def rib(z, high, thick, block, half=13.5, deep=8):
    outer = half + deep
    scale = math.sqrt(outer ** 2 - deep ** 2) / high
    for x in range(29, 44):
        for y in range(1, high + 2):
            r = math.hypot(43.5 - x + deep, y * scale)
            if outer - thick < r <= outer + 0.3 and x > 29:
                d.set(x, y, z, block)


def surface(x, z, low=1, high=40):
    """The lowest and the highest layer drawn in this column, above `low`."""
    found = [y for y in range(low, high) if d.get(x, y, z) is not None]
    return found[0], found[-1]


for z in (49, 54, 59, 64):
    rib(z, 17, 1.7, BONE)
    for x in (31, 34, 38):                                          # Thorns on the outside
        y = surface(x, z)[1]
        d.set(x, y + 1, z, BONE if x < 38 else "polished_blackstone_wall")
        if x < 38:
            d.set(x, y + 2, z, "polished_blackstone_wall")
    d.set(30, 1, z, "trim")
    d.set(31, 1, z, "trim")
for z in range(47, 70):                                             # The spine
    joint = z % 5 == 4
    d.set(43, 17, z, BONE if joint else "trim")
    d.set(43, 18, z, BONE if joint else stairs("trim", "east") if z % 5 in (0, 3) else slab("trim"))
    if joint:
        d.set(42, 18, z, "smooth_quartz_slab[type=bottom]")
        d.set(43, 19, z, BONE)
        d.set(43, 20, z, "polished_blackstone_wall")
for z, high, thick, block in ((69, 19, 2.6, "trim"), (70, 20, 3.6, "accent"), (71, 19, 2.6, "trim")):  # The mouth
    rib(z, high, thick, block)
for x, long in ((33, 2), (35, 4), (37, 2), (39, 5), (41, 2), (43, 3)):
    y = surface(x, 71, 4)[0]
    d.box(x, y - long, 71, x, y, 71, BONE)
    d.set(x, y - long - 1, 71, "pointed_dripstone[thickness=tip,vertical_direction=down]")
for x, high in ((31, 4), (34, 3), (37, 5), (40, 3), (43, 6)):
    y = surface(x, 70)[1]
    d.box(x, y + 1, 70, x, y + high - 2, 70, "trim")
    d.box(x, y + high - 1, 70, x, y + high, 70, "trim_wall")
d.box(30, 1, 68, 32, 3, 72, "foundation")
d.box(30, 4, 72, 32, 4, 72, stairs("trim", "north"))

# ---- The lodge along the north
LX, LZ1, LZ2 = 27, 8, 16
d.box(26, 0, LZ1, 43, 0, LZ2, "paving")
d.box(26, 1, LZ1, 43, 12, LZ1, "wall")
d.box(26, 1, LZ2, 43, 12, LZ2, "wall")
d.box(26, 1, LZ1, 26, 12, LZ2, "wall")
d.box(26, 6, LZ1, 43, 6, LZ2, "floor")
d.box(26, 12, LZ1, 43, 12, LZ2, "flat_roof")
for side, z in (("south", LZ2), ("north", LZ1)):
    facing(side)
    out = 1 if side == "south" else -1
    d.box(26, 1, z, 43, 1, z, "foundation")
    d.box(26, 6, z, 43, 6, z, "accent")
    d.box(26, 6, z + out, 43, 6, z + out, slab("trim", True))
    d.box(26, 12, z + out, 43, 12, z + out, stairs("trim", INWARD, top=True))
    d.box(26, 13, z, 43, 13, z, "trim")
    for x in range(26, 44):
        d.set(x, 14, z, "trim_wall" if x % 2 else slab("trim"))
    for x in (27, 32, 37, 42):
        d.box(x, 1, z + out, x, 11, z + out, "accent")
        d.set(x, 13, z + out, "trim")
        d.box(x, 14, z + out, x, 16, z + out, "trim_wall")
        d.box(x, 1, z + out, x, 2, z + out, "foundation")
    for x in (29, 34, 39):
        d.box(x, 8, z, x + 1, 10, z, RED)
        d.set(x - 1, 11, z + out, stairs("trim", "west", top=True))
        d.set(x + 2, 11, z + out, stairs("trim", "east", top=True))
        d.box(x, 11, z, x + 1, 11, z, "trim")
        d.box(x, 7, z + out, x + 1, 7, z + out, slab("trim", True))
        if side == "north":
            d.box(x, 3, z, x + 1, 4, z, "iron_bars")
    if side == "south":
        for x in (34,):
            d.box(x - 1, 1, z, x + 2, 4, z, "air")
            d.box(x - 1, 5, z, x + 2, 5, z, "trim")
            d.set(x - 1, 4, z, stairs("trim", "west", top=True))
            d.set(x + 2, 4, z, stairs("trim", "east", top=True))
        for x in (29, 39):
            d.box(x, 2, z, x + 1, 4, z, RED)
    else:
        d.box(38, 1, z, 41, 4, z, "air")
        d.box(37, 5, z + out, 43, 5, z + out, slab("trim", True))

# ---- Gates
def gate(side, x, z, plain=False):
    """A numbered gate through a wall: a frame of obsidian between pilasters, horns on its corners, and a plate for the number."""
    put = wall_pen(side, x, z)
    facing(side)
    for a in range(-3, 4):
        for y in range(1, 9):
            for out in (-2, -1, 0, 1, 2):
                put(a, y, out, "air")
    for out in (-1, 0, 1):
        for a in range(-4, 5):
            put(a, 0, out, obsidian())
            put(a, 9, out, obsidian())
        for y in range(1, 10):
            put(-4, y, out, obsidian())
            put(4, y, out, obsidian())
        for a in (-5, 5):
            for y in range(1, 12):
                put(a, y, out, "trim")
        for a in range(-5, 6):
            put(a, 10, out, "trim")
    for out, way in ((-2, side), (2, opposite(side))):
        for a in range(-5, 6):
            put(a, 10, out, stairs("trim", way, top=True))
        for a in (-5, 5):
            put(a, 1, out, "foundation")
            put(a, 2, out, "trim_wall")
            put(a, 9, out, "soul_lantern[hanging=true]")
    for out in (-1, 1):
        for a, y, block in ((-5, 12, BONE), (5, 12, BONE), (-6, 13, BONE), (6, 13, BONE), (-6, 12, BONE), (6, 12, BONE), (-6, 14, "polished_blackstone_wall"), (6, 14, "polished_blackstone_wall")):
            if out == 1:
                put(a, y, out, block)
        for a in range(-2, 3):
            for y in range(11, 18):
                put(a, y, out, BLACK)
        for y in range(11, 18):
            put(-3, y, out, "trim")
            put(3, y, out, "trim")
        for a in (-1, 0, 1):
            put(a, 18, out, slab("trim"))


for z in GATES:
    gate("west", WX1, z)
d.box(9, 12, WZ1, 21, 17, WZ1, "wall")
d.box(9, 18, WZ1, 21, 18, WZ1, slab("trim"))
gate("north", 15, WZ1)
d.box(12, 11, 10, 18, 17, 10, lambda x, y, z: BLACK if 12 < x < 18 else "trim")

# ---- What both halves share inside
gx1, gx2 = 13, 28                                                   # A pitched roof over the top floor of the wing
d.gable_roof(gx1, 46, gx2, 70, TOP + 1, ridge="z", gable="wall")
d.clear(gx1 + 2, TOP, 49, gx2 - 2, TOP, 67)
for z in range(48, 70):
    if z % 5 == 4:                                                  # Its trusses
        d.box(gx1 + 2, TOP, z, gx2 - 2, TOP, z, "wood_beam[axis=x]")
        d.box(20, TOP + 1, z, 21, TOP + 6, z, "wood_beam[axis=y]")
for x in range(17, 25):
    for y in range(19, 25):
        if math.hypot(x - 20.5, y - 21.5) < 2.7:
            d.set(x, y, 69, "orange_stained_glass" if x not in (20, 21) or y in (21, 22) else "trim")
        elif math.hypot(x - 20.5, y - 21.5) < 3.7:
            d.set(x, y, 70, "trim")
for z in range(46, 71, 4):
    d.set(20, TOP + 9, z, "trim_wall")
    d.set(21, TOP + 9, z, "trim_wall")
d.box(gx1 + 1, 13, 47, gx2, 17, 47, "wall")
d.flight(6, 1, 61, "north", 6, 2, material="trim", under="foundation")
d.flight(7, F1 + 1, 48, "south", 6, 2, material="trim", under="foundation")
d.box(8, F1 + 1, 56, 8, F1 + 1, 61, "wood_fence")
d.box(6, F1 + 1, 62, 8, F1 + 1, 62, "wood_fence")
d.box(8, F2 + 1, 48, 8, F2 + 1, 53, "wood_fence")
d.box(6, F2 + 1, 47, 8, F2 + 1, 47, "wood_fence")
d.box(14, F1 + 2, BZ1, 24, F1 + 4, BZ1, "orange_stained_glass_pane")    # From the first floor one looks into the gate hall
d.box(18, 1, BZ1, 23, 4, BZ1, "air")
d.box(18, 5, BZ1, 23, 5, BZ1, "trim")
d.set(18, 4, BZ1, stairs("trim", "west", top=True))
d.set(23, 4, BZ1, stairs("trim", "east", top=True))
for y, x, z, side in ((1, 11, 68, "x"), (F1 + 1, 6, 63, "z"), (F2 + 1, 11, 68, "x"), (TOP + 1, 6, 63, "z")):
    d.box(x, y, z, x, y + 1, z, "air")                                # Doors of the tower
d.box(31, 1, 24, 31, 2, 24, "air")                                  # Doors of the great gate
d.set(31, 3, 23, slab("trim", True))
d.box(32, F1 * 6 + 1, 25, 32, F1 * 6 + 2, 25, "air")
d.box(33, 37, 24, 43, 41, 30, lambda x, y, z: "air")
d.box(33, 36, 24, 43, 36, 30, "floor")
d.flight(33, 1, 10, "west", 6, 2, material="trim", under="foundation")  # Stairs of the lodge
d.flight(39, 7, 14, "west", 6, 2, material="trim", under="foundation")
d.box(28, 7, 11, 33, 7, 11, "wood_fence")
d.box(34, 13, 12, 39, 13, 12, "wood_fence")
d.box(34, 13, 15, 39, 13, 15, "wood_fence")
d.box(40, 13, 12, 40, 13, 15, "wood_fence")

# The track in the middle of the gate hall, one block deep
for x in range(5, 24):
    for z in range(25, 30):
        d.set(x, 0, z, "air")
        d.set(x, -1, z, "polished_basalt[axis=z]" if x % 2 else "blackstone")
        if z in (26, 28):
            d.set(x, 0, z, "rail[shape=east_west]")
    for z in (24, 30):
        d.set(x, 0, z, "gilded_blackstone" if x % 2 else "trim")
for z in (15,):                                                     # And one for baggage
    d.box(6, 0, z, 23, 0, z, "polished_basalt[axis=x]")
    d.box(6, 1, z, 23, 1, z, "rail[shape=east_west]")

# The court: canals of lava on both sides of the way to the gate
for x in range(26, 44):
    for z in list(range(17, 24)) + list(range(31, 48)):
        r = math.hypot(x - 43.5, z - MID)
        d.set(x, 0, z, "paving_2" if round(r) % 5 == 0 or x in (37, 38) else "paving")
d.box(34, -1, 37, 36, -1, 45, "foundation")
d.box(33, 0, 36, 37, 0, 46, "foundation")
d.box(34, 0, 37, 36, 0, 45, "lava")
d.walls(33, 1, 36, 37, 1, 46, "trim_wall")
for x, z in ((33, 36), (37, 36), (33, 46), (37, 46), (33, 41), (37, 41)):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, "skeleton_skull[rotation=8]" if z == 46 else "soul_lantern")

# The forecourt
d.box(0, 0, 77, 43, 0, 81, "road")
for x in range(1, 38):
    if x % 6 < 3:
        d.set(x, 0, 79, BONE)
for x in range(38, 44):
    d.box(x, 0, 77, x, 0, 81, "paving_2" if x % 2 else BONE)
d.box(38, 0, 72, 43, 0, 87, lambda x, y, z: None if 77 <= z <= 81 else "paving_2" if x == 38 or z % 4 == 0 else "paving")
d.box(32, 0, 73, 37, 0, 76, "foundation")
d.box(33, -1, 74, 36, -1, 75, "foundation")
d.box(33, 0, 74, 36, 0, 75, "lava")
d.walls(32, 1, 73, 37, 1, 76, "trim_wall")
for x, z in ((32, 73), (37, 73), (32, 76), (37, 76)):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, "soul_lantern")
for x, z in ((34, 85), (12, 84), (24, 84), (1, 84), (14, 74), (1, 74), (1, 58), (1, 48)):  # Lamps like claws
    d.box(x, 1, z, x, 1, z, "foundation")
    d.box(x, 2, z, x, 5, z, "trim_wall")
    d.set(x, 6, z, "trim")
    for dx in (-1, 1):
        d.set(x + dx, 6, z, stairs("trim", "west" if dx > 0 else "east", top=True))
        d.set(x + dx, 7, z, "polished_blackstone_wall")
    d.set(x, 7, z, "soul_lantern")
for x1, x2, z1, z2 in ((3, 10, 83, 86), (15, 22, 83, 86), (26, 32, 83, 86)):          # Beds of fungus
    d.walls(x1, 1, z1, x2, 1, z2, slab("trim"))
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            d.set(x, 0, z, "crimson_nylium")
            d.set(x, 1, z, R.choice(["crimson_roots", "crimson_fungus", "crimson_roots", "nether_sprouts", None]))
    d.set((x1 + x2) // 2, 0, 85, "netherrack")
    if x1 == 15:
        continue
    tx = (x1 + x2) // 2
    d.box(tx, 1, 85, tx, 6, 85, "crimson_stem[axis=y]")               # A giant fungus with a drooping cap
    for a in range(-2, 3):
        for b in range(-2, 3):
            if abs(a) + abs(b) < 4:
                d.set(tx + a, 6, 85 + b, "nether_wart_block" if (a, b) != (1, 0) else GLOW)
                if max(abs(a), abs(b)) == 2:
                    d.set(tx + a, 5, 85 + b, "nether_wart_block")
                    if (a * 3 + b) % 4 == 0:
                        d.set(tx + a, 4, 85 + b, "nether_wart_block")
            if abs(a) < 2 and abs(b) < 2:
                d.set(tx + a, 7, 85 + b, "nether_wart_block")
for z in range(49, 63, 3):                                          # Bollards along the side streets
    d.set(0, 1, z, "trim_wall")

# ================================================================================================ Now the east half
d.mirror("x")


def twice(draw):
    """Draws something in the west and again, mirrored, in the east: draw(x) gets a function that turns west into east."""
    draw(lambda x: x)
    draw(lambda x: 87 - x)


NUMBERS = [("west", 4, 39, 1), ("west", 4, 27, 2), ("west", 4, 15, 3), ("north", 15, 8, 4), ("north", 72, 8, 5), ("east", 83, 15, 6), ("east", 83, 27, 7), ("east", 83, 39, 8)]
for side, x, z, n in NUMBERS:
    digit(wall_pen(side, x, z), n, 12, out=1)
    digit(wall_pen(opposite(side), x, z), n, 12, out=1 if side != "north" else 2)

# ---- Patterns in the floors: a path to every gate, and a spine down the nave
for x in range(5, 83):
    for z in range(9, 46):
        if d.get(x, 0, z) == "paving" and (x < 25 or x > 62):
            u = min(x, 87 - x)
            if z in (12, 18, 23, 31, 36, 42) or u in (6, 24):
                d.set(x, 0, z, "paving_2")
            elif 37 < z < 41 or 12 < u < 18 and z < 12:
                d.set(x, 0, z, "red_nether_bricks" if (x + z) % 2 else "gilded_blackstone" if (x + z) % 4 == 0 and z == 39 else "red_nether_bricks")
for z in range(47, 73):
    for x in range(30, 58):
        a = abs(x - 43.5)
        if d.get(x, 0, z) == "paving":
            if a < 1 or (z % 5 == 4 and a < 10) or a == 6.5:
                d.set(x, 0, z, "paving_2" if a > 1 else "red_nether_bricks")
            elif a < 6 and round(a + z) % 5 == 0:
                d.set(x, 0, z, "paving_2")

# ---- Stairs
spiral(27, 25, 0, 42, "NE")
spiral(56, 25, 0, 42, "NE")
spiral(6, 64, 0, 24, "SE")
spiral(77, 64, 0, 24, "SW")

# ================================================================================================ Furniture

CASES = ["brown_shulker_box", "red_shulker_box", "black_shulker_box", "gray_shulker_box", "purple_shulker_box", "decorated_pot", "red_shulker_box", "polished_blackstone", "cyan_shulker_box", "orange_shulker_box",
         "waxed_weathered_copper", "chiseled_polished_blackstone"]


def case(x, y, z, n=0):
    """A suitcase, a trunk or an urn."""
    d.set(x, y, z, CASES[(x * 5 + z * 7 + y * 3 + n) % len(CASES)])


def heap(x, z, y=1, wide=2, n=0):
    """Luggage that somebody dropped, highest in the middle."""
    for a in range(-wide, wide + 1):
        for b in range(-wide, wide + 1):
            high = round((wide + 1 - math.hypot(a, b)) * 0.9 + (R.random() - 0.5))
            for up in range(max(0, high)):
                case(x + a, y + up, z + b, n + up)


def trolley(x, z, along="x", load=3, y=1):
    dx, dz = (1, 0) if along == "x" else (0, 1)
    for i in range(3):
        d.set(x + dx * i, y, z + dz * i, "polished_blackstone_slab[type=top]")
        if i < load:
            case(x + dx * i, y + 1, z + dz * i, i)
    d.set(x + dx * 3, y, z + dz * 3, "nether_brick_fence")
    if load > 2:
        case(x + dx, y + 2, z + dz, 4)


def seats(x1, z1, x2, z2, y, looks, material="crimson"):
    """A row of seats for people who look this way."""
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(looks)))


def counter(x1, z1, x2, z2, y, looks, material="polished_blackstone_brick"):
    """A desk with its front towards the customers on that side."""
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(looks), top=True))


def table(x, y, z, top="crimson_pressure_plate", leg="nether_brick_fence"):
    d.set(x, y, z, leg)
    d.set(x, y + 1, z, top)


def ropes(posts, y=1):
    """Posts with chains between them, to queue along."""
    for (x1, z1), (x2, z2) in zip(posts, posts[1:]):
        axis = "x" if z1 == z2 else "z"
        d.line(x1, y, z1, x2, y, z2, lambda x, y, z: "nether_brick_fence" if (x, z) in ((x1, z1), (x2, z2)) else f"iron_chain[axis={axis}]")


def lamp(x, z, ceiling, long=1, glow=False):
    d.box(x, ceiling - long, z, x, ceiling - 1, z, CHAIN)
    d.set(x, ceiling - long, z, SOUL if glow else LAMP)


def chandelier(x, z, y, top, reach=2):
    """A ring of lanterns on a chain."""
    d.box(x, y, z, x, top, z, CHAIN)
    d.set(x, y, z, "trim")
    for side, (dx, dz) in SIDES.items():
        for i in range(1, reach + 1):
            d.set(x + dx * i, y, z + dz * i, "nether_brick_fence")
        d.set(x + dx * reach, y - 1, z + dz * reach, SOUL)
        d.set(x + dx * reach, y + 1, z + dz * reach, "polished_blackstone_wall")


def lining(x1, z1, x2, z2, y1, y2, block, low=None):
    """Panels the inside of the outer walls: only where the wall itself is, not over windows and doors."""
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if (x in (x1, x2) or z in (z1, z2)) and d.get(x, y, z) in ("wall", "accent", "foundation"):
                    d.set(x, y, z, low if low and y == y1 else block)


def board(x1, x2, y, z, rows, title):
    """A departure board that faces south. A letter for each spot: which colour."""
    inks = {"o": "orange_terracotta", "y": "yellow_terracotta", "w": "white_concrete", "r": "red_concrete", "g": "lime_concrete", "p": "crying_obsidian", "G": GOLD}
    d.box(x1 - 1, y - 1, z, x2 + 1, y + len(rows), z, "trim")
    for i, row in enumerate(rows):
        for j, dot in enumerate(row):
            d.set(x1 + j, y + len(rows) - 1 - i, z, inks.get(dot, BLACK))
    for x in range(x1 - 1, x2 + 2):
        d.set(x, y + len(rows) + 1, z, slab("trim"))
    for x in (x1, x2):
        d.set(x, y - 2, z, SOUL)


# ================================================================================================ The towers

# West: four clocks that never agreed
d.box(5, 25, 63, 11, 35, 69, lambda x, y, z: "accent" if x in (5, 11) and z in (63, 69) else "wall" if x in (5, 11) or z in (63, 69) else None)
for y in (24, 35):
    for x in range(4, 13):
        for z in range(62, 71):
            side = "east" if x == 4 else "west" if x == 12 else "south" if z == 62 else "north" if z == 70 else None
            if side:
                d.set(x, y, z, stairs("trim", side, top=True))
HANDS = {"south": ((0, 3), (2, -1)), "west": ((-2, 2), (0, -2)), "north": ((3, 0), (1, 2)), "east": ((-1, -3), (-2, 0))}
for side, x, z in (("south", 8, 69), ("west", 5, 66), ("north", 8, 63), ("east", 11, 66)):
    put = wall_pen(side, x, z)
    for a in range(-4, 5):
        for b in range(-4, 5):
            far = math.hypot(a, b)
            if far < 3.5:
                put(a, 30 + b, 1, "smooth_quartz" if far < 2.7 else BLACK if (a, b) in ((0, 3), (3, 0), (0, -3), (-3, 0)) else "smooth_quartz")
                put(a, 30 + b, 0, "smooth_quartz")
            elif far < 4.4:
                put(a, 30 + b, 1, GOLD if a == 0 or b == 0 else BLACK)
    for a, b in HANDS[side]:
        steps = max(abs(a), abs(b))
        for i in range(steps + 1):
            put(round(a * i / steps), 30 + round(b * i / steps), 1, BLACK)
    put(0, 30, 1, GLOW)
for i in range(5):                                                  # The spire
    r = 3.5 - i * 0.8
    y = 36 + i * 3
    lo, hi = math.ceil(8 - r), math.floor(8 + r)
    for up in range(3):
        d.box(lo, y + up, lo + 58, hi, y + up, hi + 58, "roof")
    if hi > lo:
        for x in range(lo, hi + 1):
            for z in range(lo + 58, hi + 59):
                side = "east" if x == lo else "west" if x == hi else "south" if z == lo + 58 else "north" if z == hi + 58 else None
                if side:
                    d.set(x, y + 2, z, stairs("roof", side))
d.box(6, 36, 64, 10, 36, 68, "roof")
d.clear(7, 36, 65, 9, 38, 67)
d.box(8, 50, 66, 8, 53, 66, "trim_wall")
d.set(8, 52, 66, GLOW)
for x in (4, 12):
    for z in (62, 70):
        d.box(x, 25, z, x, 25, z, "trim")
        d.box(x, 36, z, x, 38, z, "trim")
        d.box(x, 39, z, x, 41, z, "trim_wall")
        d.box(x, 22, z, x, 24, z, "trim")
        d.set(x, 35, z, "trim")
        d.box(x, 26, z, x, 34, z, "trim_wall")
for y in (38,):                                                     # Dormers that look like eyes
    d.box(8, y, 69, 8, y + 1, 69, GLOW)
    d.box(5, y, 66, 5, y + 1, 66, GLOW)
# The works, and the keeper who lived among them
d.box(6, 24, 64, 10, 24, 68, lambda x, y, z: "floor" if d.get(x, y, z) is None and x < 10 else None)
d.clear(7, 24, 65, 9, 24, 67)
d.box(7, 24, 65, 9, 24, 67, "floor")
d.clear(6, 25, 64, 10, 34, 68)
d.clear(7, 24, 68, 9, 24, 68)
d.box(8, 30, 65, 8, 30, 67, "waxed_copper_block")
d.box(7, 30, 66, 9, 30, 66, "waxed_copper_block")
d.box(8, 31, 66, 8, 38, 66, CHAIN)
d.set(8, 30, 66, GOLD)
d.box(6, 25, 64, 6, 25, 65, "polished_blackstone_slab[type=bottom]")   # He slept on stone
d.set(6, 25, 66, "chiseled_bookshelf[facing=east]")
d.loot(7, 25, 64, "treasure", "south")
d.set(8, 25, 64, "crafting_table")
d.set(8, 26, 64, "lever[face=floor,facing=north]")
d.set(9, 25, 64, "loom[facing=south]")
for x in (7, 8, 9):
    d.set(x, 25, 67, "iron_bars")

# East: the ear that listened to the other side
for x in range(75, 84):
    for z in range(62, 71):
        side = "east" if x == 75 else "west" if x == 83 else "south" if z == 62 else "north" if z == 70 else None
        if side:
            d.set(x, 24, z, stairs("trim", side, top=True))
            d.set(x, 25, z, "trim_wall")
d.box(76, 24, 63, 82, 24, 69, lambda x, y, z: "paving" if x in (76, 82) or z in (63, 69) else None)
for x in (75, 83):
    for z in (62, 70):
        d.box(x, 22, z, x, 26, z, "trim")
        d.box(x, 27, z, x, 29, z, "trim_wall")
d.box(79, 24, 66, 79, 29, 66, "waxed_oxidized_copper")
for a in range(-5, 6):
    for b in range(-5, 6):
        r = math.hypot(a, b)
        if r <= 5.4:
            deep = round(r * r / 9)
            z = 65 + deep - round(b * 0.4)
            d.set(79 + a, 32 + b, z, GOLD if r > 4.6 and (a == 0 or b == 0) else BONE if r > 4.4 else "waxed_oxidized_cut_copper")
            if deep and r > 2:
                d.set(79 + a, 32 + b, z - 1, "waxed_oxidized_cut_copper")
d.box(79, 32, 66, 79, 32, 69, "lightning_rod[facing=south]")
d.set(79, 32, 70, "crying_obsidian")
d.box(79, 30, 65, 79, 31, 65, "waxed_oxidized_copper")

# ================================================================================================ The gate hall

for f in (lambda x: x, lambda x: 87 - x):
    for x in (11, 18):
        for z in (19, 35):
            chandelier(f(x), z, 15, round(vault(z)) - 1)
    chandelier(f(14), 27, 18, 29, 3)

# Gate 2, and the half of the train that was still here. The cut is as clean as glass and has not cooled
CUT = "crying_obsidian"
for x in range(6, 22):
    end = x in (6, 21)
    d.box(x, 1, 25, x, 1, 29, STONE)
    for z in (25, 29):
        post = x % 4 == 1 or end
        d.set(x, 2, z, "red_nether_bricks")
        d.set(x, 3, z, BONE if post else "orange_stained_glass_pane")
        d.set(x, 4, z, BONE if post else GOLD if x % 4 == 3 else "chiseled_nether_bricks")
        d.set(x, 5, z, stairs("polished_blackstone", "south" if z == 25 else "north"))
        if x in (8, 9, 18, 19):
            d.set(x, 0, z, "polished_basalt[axis=z]")
        if x in (17, 11):
            d.box(x, 2, z, x, 3, z, "air")
    d.box(x, 5, 26, x, 5, 28, STONE)
    d.box(x, 6, 26, x, 6, 28, "polished_blackstone_slab[type=bottom]")
    if x % 4 == 1:
        d.set(x, 6, 27, BONE)
        d.set(x, 7, 27, "polished_blackstone_wall")
for z in range(25, 30):
    d.set(6, 1, z, CUT)
    d.set(6, 5, z, CUT)
    if z in (25, 29):
        d.box(6, 1, z, 6, 4, z, CUT)
    else:
        d.set(21, 4, z, "red_nether_bricks")
        d.box(21, 2, z, 21, 3, z, "red_nether_bricks" if z != 27 else "air")
d.set(21, 5, 27, GLOW)
for x in (8, 10, 13, 15):
    d.set(x, 2, 26, stairs("crimson", "east"))
    d.set(x, 2, 28, stairs("crimson", "east"))
d.set(7, 2, 26, "black_shulker_box")
d.set(12, 2, 28, "red_shulker_box")
d.set(16, 2, 26, "decorated_pot[facing=west]")
d.set(19, 2, 26, stairs("red_nether_brick", "north"))                # The guard's end
d.loot(20, 2, 26, "home", "west")
d.set(20, 2, 28, "lectern[facing=west]")
d.set(19, 2, 28, "bell[attachment=floor,facing=west]")
d.box(23, 1, 25, 23, 1, 29, "trim")            # The buffers
for z in (26, 28):
    d.set(23, 2, z, "red_nether_bricks")
    d.set(22, 1, z, "polished_basalt[axis=x]")
d.set(23, 2, 27, "skeleton_skull[rotation=4]")

# Gate 7: the front half arrived. Nobody has claimed it
for x in range(66, 82):
    u = x - 66
    d.box(x, 1, 25, x, 1, 29, STONE)
    if u <= 9:                                                      # The boiler
        for z in range(25, 30):
            for y in range(2, 7):
                if math.hypot(z - 27, y - 4) < 2.3:
                    d.set(x, y, z, GOLD if u in (4, 8) else "polished_blackstone" if u else BONE)
                elif math.hypot(z - 27, y - 4) < 3 and y == 6 or False:
                    d.set(x, y, z, stairs("polished_blackstone", "south" if z < 27 else "north"))
    else:                                                           # The cab
        for z in (25, 29):
            d.box(x, 2, z, x, 5, z, "red_nether_bricks")
            if x in (77, 78):
                d.box(x, 4, z, x, 5, z, "orange_stained_glass_pane")
            if x == 80:
                d.box(x, 2, z, x, 3, z, "air")
            d.set(x, 6, z, stairs("polished_blackstone", "south" if z == 25 else "north"))
        d.box(x, 6, 26, x, 6, 28, STONE)
        d.box(x, 7, 26, x, 7, 28, "polished_blackstone_slab[type=bottom]")
for z in range(25, 30):
    d.set(81, 1, z, CUT)
    d.set(81, 6, z, CUT)
    if z in (25, 29):
        d.box(81, 1, z, 81, 5, z, CUT)
    d.box(76, 2, z, 76, 5, z, STONE)
d.set(76, 2, 27, "blast_furnace[facing=east]")
d.set(76, 3, 27, "blast_furnace[facing=east]")
for z, what in ((26, "lever[face=wall,facing=east]"), (28, "lever[face=wall,facing=east]"), (27, "tripwire_hook[facing=east]")):
    d.set(77, 4, z, what)
d.set(78, 2, 26, stairs("red_nether_brick", "north"))
d.loot(78, 2, 28, "tools", "west")
for z in (25, 29):                                                  # Wheels
    for u in (4, 8, 12):
        for du in (-1, 0, 1):
            for y in (0, 1, 2):
                d.set(66 + u + du, y, z, stairs("red_nether_brick", "east" if du < 0 else "west", top=y == 0) if du and y != 1 else GOLD if not du and y == 1 else "red_nether_bricks")
    d.box(68, 3, z, 75, 3, z, "polished_blackstone_slab[type=bottom]")
for z in (26, 28):                                                  # Its face
    d.set(66, 5, z, GLOW)
    d.set(66, 3, z, BONE)
    d.set(66, 2, z, BLACK)
d.set(66, 4, 27, BLACK)
d.box(66, 2, 27, 66, 3, 27, BONE)
d.set(66, 6, 27, GOLD)
for z in range(24, 31):
    d.set(65, 1, z, "quartz_stairs[facing=east,half=bottom]" if z % 2 else BONE)
    d.set(65, 0, z, STONE) if 25 <= z <= 29 else None
for z, s in ((24, -1), (30, 1)):                                    # Horns
    d.set(67, 5, z, BONE)
    d.set(67, 5, z + s, BONE)
    d.box(67, 6, z + s, 67, 7, z + s, BONE)
    d.set(66, 8, z + s, "polished_blackstone_wall")
    d.set(66, 7, z + s, BONE)
d.box(68, 7, 27, 68, 9, 27, "polished_basalt[axis=y]")
for dx, dz in SIDES.values():
    d.set(68 + dx, 9, 27 + dz, "polished_blackstone_wall")
d.set(68, 10, 27, "magma_block")
d.set(72, 7, 27, GOLD)
d.set(74, 7, 27, "bell[attachment=floor,facing=west]")

# Gate 3: the baggage went first. Gate 6: and came back first
for x, n in ((8, 0), (13, 3), (18, 5)):
    for f in (lambda x: x, lambda x: 87 - x):
        if n == 5 and f(x) > 44:
            continue
        for i in range(3):
            d.set(f(x + i), 1, 15, "polished_blackstone_slab[type=top]")
            case(f(x + i), 2, 15, n)
            if i != 1 or n:
                case(f(x + i), 3, 15, n + 2)
        d.set(f(x + 3), 1, 15, "iron_chain[axis=x]")

# Desks, queues and seats before the gates
for z, looks in ((36, "east"), (42, "east")):                         # Gate 1
    d.set(8, 1, z, "lectern[facing=east]")
    d.set(8, 1, z - 1 if z == 36 else z + 1, "trim")
ropes([(9, 37), (18, 37)])
ropes([(9, 41), (15, 41), (15, 44)])
d.set(9, 1, 39, None)
for z, looks in ((32, "north"), (33, "south"), (21, "north"), (22, "south")):
    seats(11, z, 14, z, 1, looks)
    seats(16, z, 19, z, 1, looks, "red_nether_brick")
    for x in (10, 15, 20):
        d.set(x, 1, z, "trim")
for x, z, what in ((15, 32, "skeleton_skull[rotation=3]"), (10, 21, "decorated_pot[facing=north]"), (20, 33, "potted_crimson_fungus"), (20, 22, "potted_warped_fungus"), (10, 33, "potted_crimson_roots")):
    d.set(x, 2, z, what)
case(13, 1, 34)
case(12, 1, 20)
heap(22, 35, wide=1)
trolley(20, 42, "x", 3)
trolley(7, 19, "x", 2)
# Coffee, such as it was
d.box(7, 1, 32, 7, 1, 34, "trim")
# Gate 4 is shut. Somebody chained it, and did not come back
for a in range(12, 19):
    for y in range(1, 9):
        if a in (12, 15, 18) or y in (4, 8):
            d.set(a, y, 8, "iron_bars")
for i in range(7):
    d.set(12 + i, 1 + i, 9, "iron_chain[axis=x]")
    d.set(18 - i, 1 + i, 9, "iron_chain[axis=x]") if i != 3 else None
d.set(15, 4, 9, "lodestone")
d.box(12, 1, 10, 18, 1, 10, lambda x, y, z: "red_nether_brick_wall" if x % 3 == 0 else None)
d.loot(6, 1, 10, "warehouse", "east")
heap(23, 11, wide=1, n=3)
# Gate 5 was being mended
for at in list(d.blocks):
    x, y, z = at
    if 66 <= x <= 71 and 7 <= z <= 9 and y >= 4 and d.blocks[at] in ("obsidian", "crying_obsidian") and (x < 69 or y < 9):
        del d.blocks[at]
for y in range(1, 9):
    d.set(68, y, 10, "scaffolding")
    d.set(70, y, 10, "scaffolding")
for x in range(68, 71):
    d.set(x, 5, 10, "scaffolding")
    d.set(x, 8, 10, "scaffolding")
for x, z, high in ((66, 12, 2), (67, 12, 1), (66, 13, 1)):
    d.box(x, 1, z, x, high, z, "obsidian")
d.set(68, 1, 12, "crying_obsidian")
d.set(73, 1, 11, "smithing_table")
d.loot(74, 1, 11, "tools", "south")
d.set(75, 1, 11, "grindstone[face=floor,facing=north]")
d.set(76, 1, 11, "cauldron")
# Gate 6 and 8, arrivals: a foot bath of soul sand, and people to tell you where to stand
d.box(76, 0, 38, 81, 0, 40, "soul_sand")
d.box(76, 0, 37, 81, 0, 37, "trim")
d.box(76, 0, 41, 81, 0, 41, "trim")
ropes([(70, 37), (75, 37)])
ropes([(70, 41), (75, 41)])
for z in (36, 42):
    d.set(72, 1, z, "lectern[facing=west]")
    d.set(74, 1, z, "trim")
    d.set(74, 2, z, "bell[attachment=floor,facing=west]" if z == 36 else "wither_skeleton_skull[rotation=4]")
for z, looks in ((33, "south"), (21, "north"), (22, "south")):        # Where people were met
    seats(69, z, 73, z, 1, looks)
    d.set(68, 1, z, "trim")
    d.set(74, 1, z, "trim")
heap(78, 20, wide=2, n=1)
heap(80, 34, wide=1, n=6)
trolley(66, 42, "x", 3)
trolley(65, 19, "x", 1)

# ================================================================================================ The court and the nave

board(32, 39, 6, 49, ["G.pp.www", "........", "o.oo.r.r", "........", "oo.o.r.r", "........", "o.o..r.r"], "departures")
board(48, 55, 6, 49, ["www.pp.G", "........", "y.yy.r.r", "........", "yy.y.g.g", "........", "y.y..r.r"], "arrivals")
for x in (32, 39, 48, 55):
    y = surface(x, 49, 14)[0] if any(d.get(x, y, 49) for y in range(14, 20)) else 14
    d.box(x, 13, 49, x, max(13, y - 1), 49, CHAIN)
# Information. The clerk's stool is higher than you
for x in range(40, 48):
    for z in range(53, 60):
        r = math.hypot(x - 43.5, z - 56)
        if 2.2 < r < 3.2:
            d.set(x, 1, z, "trim")
            d.set(x, 2, z, "crimson_slab[type=bottom]")
        elif r <= 2.2:
            d.set(x, 0, z, "red_nether_bricks")
d.box(43, 1, 53, 44, 2, 53, "air")
d.box(43, 1, 56, 44, 1, 56, stairs("red_nether_brick", "north"))
for x, z, what in ((41, 57, "bell[attachment=floor,facing=north]"), (46, 57, "brown_candle[candles=2,lit=true]"), (41, 55, "skeleton_skull[rotation=6]"), (43, 59, "chiseled_bookshelf[facing=south]")):
    d.set(x, 2, z, what)
d.box(42, 1, 54, 42, 6, 54, "nether_brick_fence")
d.box(45, 1, 54, 45, 6, 54, "nether_brick_fence")
d.box(42, 4, 54, 45, 7, 54, lambda x, y, z: GLOW if x in (43, 44) and y in (4, 5, 7) else BLACK)
d.box(42, 8, 54, 45, 8, 54, slab("trim"))
for x in (33, 54):
    for z in (52, 61):
        seats(x, z, x, z + 2, 1, "east" if x < 44 else "west", "red_nether_brick")
for i in range(4):                                                  # Baggage carts in a row, pushed into each other
    d.set(34 + i, 1, 67, "polished_blackstone_slab[type=top]")
    d.set(34 + i, 2, 67, "iron_bars")
trolley(50, 66, "x", 3)
heap(53, 58, wide=1, n=2)
heap(28, 43, wide=2, n=4)
for x, z in ((57, 44), (58, 41), (55, 39)):
    trolley(x, z, "x", (x + z) % 3 + 1)

# ================================================================================================ West, ground floor: check-in

lining(5, 47, 29, 69, 1, 5, "red_terracotta", "trim")
for x in range(6, 29):
    for z in range(47, 69):
        if d.get(x, 0, z) == "paving" and (x + z) % 2:
            d.set(x, 0, z, "paving_2" if (x // 2 + z // 2) % 2 else "red_nether_bricks")
for i, x in enumerate((10, 15, 20)):                                 # Three desks, each with a scale for the soul as well
    counter(x, 54, x + 2, 54, 1, "south")
    d.set(x, 2, 54, "brown_candle[candles=1,lit=false]")
    d.set(x + 1, 2, 54, "heavy_weighted_pressure_plate")
    d.set(x + 3, 1, 54, "lodestone")                                 # The scale
    d.set(x + 3, 2, 54, "light_weighted_pressure_plate")
    d.set(x + 1, 1, 52, stairs("crimson", "north"))
    d.box(x, 4, 54, x + 3, 5, 54, BLACK)
    digit(lambda a, y, out, b: None, 1, 0)
    for a, dot in enumerate(("rr.r", "yyy.", "oo.r")[i]):
        if dot != ".":
            d.set(x + a, 4, 54, {"r": "red_concrete", "y": "yellow_terracotta", "o": "orange_terracotta"}[dot])
    lamp(x + 1, 56, F1)
    lamp(x + 1, 51, F1)
d.box(9, 1, 50, 23, 1, 50, "polished_blackstone_slab[type=top]")      # The belt behind them, into the mouth in the wall
for x in range(10, 24):
    if x % 3 != 1:
        case(x, 2, 50, 2)
d.box(8, 1, 49, 8, 3, 51, "trim")
d.set(8, 2, 50, BLACK)
d.set(9, 3, 49, BONE)
d.set(9, 3, 51, BONE)
d.set(9, 3, 50, stairs("red_nether_brick", "west", top=True))
d.box(24, 1, 48, 24, 1, 50, "nether_brick_fence")
ropes([(11, 57), (23, 57)])
ropes([(13, 59), (25, 59), (25, 57)])
ropes([(13, 61), (23, 61)])
d.box(18, 1, 48, 18, 3, 48, "gilded_blackstone")                      # The arch that sees what you are carrying
d.box(23, 1, 48, 23, 3, 48, "gilded_blackstone")
d.box(18, 4, 48, 23, 4, 48, "gilded_blackstone")
d.set(20, 4, 48, GLOW)
d.set(21, 4, 48, GLOW)
d.box(18, 1, 49, 23, 3, 50, "air")
d.set(17, 1, 49, "barrel[facing=up]")
d.loot(16, 1, 48, "office", "south")
for x, z in ((13, 64), (13, 66)):                                     # Ticket machines
    d.box(x, 1, z, x, 2, z, "waxed_exposed_copper")
    d.set(x + 1, 2, z, "stone_button[face=wall,facing=east]")
    d.set(x, 3, z, "waxed_cut_copper_slab[type=bottom]")
seats(25, 64, 27, 64, 1, "south")
seats(25, 66, 27, 66, 1, "north")
case(28, 1, 64)
case(26, 1, 65)
for x, z in ((17, 64), (24, 64), (26, 54), (26, 50)):
    lamp(x, z, F1)

# ---- First floor: duty-free, and a cafe over the queue
Y = F1 + 1
lining(5, 47, 29, 69, Y, F1 + 5, "white_terracotta", "polished_blackstone")
for x in range(9, 29):
    for z in range(47, 60):
        if d.get(x, F1, z) == "floor":
            d.set(x, F1, z, "smooth_quartz" if (x + z) % 2 else BLACK)
GOODS = ["potted_wither_rose", "purple_candle[candles=3,lit=false]", "brewing_stand", "skeleton_skull[rotation=0]", "gold_block", "decorated_pot[facing=south]", "red_candle[candles=4,lit=false]", "amethyst_cluster[facing=up]",
         "honey_block", "potted_crimson_fungus", "jukebox", "dragon_head[rotation=0]", "black_candle[candles=2,lit=false]", "golden_dandelion", "crying_obsidian", "magma_block"]
GOODS = [each for each in GOODS if each != "golden_dandelion"]
n = 0
for z in (50, 53):                                                   # Four islands of things nobody needed
    for x1 in (11, 19):
        for x in range(x1, x1 + 6):
            d.set(x, Y, z, "crimson_planks" if x not in (x1, x1 + 5) else "trim")
            d.set(x, Y + 1, z, GOODS[n % len(GOODS)])
            n += 1 + (x % 3 == 0)
for x in range(24, 29):                                              # Bottles to the ceiling
    d.set(x, Y, 47, "chiseled_bookshelf[facing=south]")
    d.set(x, Y + 1, 47, "brewing_stand" if x % 2 else "purple_stained_glass")
    d.set(x, Y + 2, 47, "crimson_slab[type=bottom]")
    d.set(x, Y + 3, 47, ("red", "orange", "magenta", "lime")[x % 4] + "_stained_glass")
counter(26, 56, 28, 56, Y, "north")
d.set(26, Y + 1, 56, "gold_block")
d.set(27, Y + 1, 56, "stone_button[face=floor,facing=north]")
d.loot(28, Y, 58, "shop", "west")
d.set(27, Y, 58, stairs("crimson", "south"))
d.box(10, Y, 59, 28, Y, 59, lambda x, y, z: None if x in (15, 16, 17, 18) else "crimson_trapdoor[facing=south,half=bottom,open=true]")
for x, z in ((14, 62), (18, 65), (23, 61), (26, 65), (22, 67), (14, 66)):
    table(x, Y, z, "crimson_pressure_plate" if x % 4 else "brown_candle[candles=1,lit=false]")
    d.set(x - 1, Y, z, stairs("crimson", "west"))
    d.set(x + 1, Y, z, stairs("crimson", "east"))
counter(18, 61, 18, 63, Y, "east")                                   # The coffee was brewed from the ground up
d.box(16, Y, 61, 16, Y, 63, lambda x, y, z: "smoker[facing=east]" if z == 62 else "trim")
d.set(16, Y + 1, 61, "cauldron")
d.set(16, Y + 1, 63, "brewing_stand")
d.loot(16, Y, 60, "kitchen", "east")
d.set(18, Y + 1, 61, "soul_sand")
d.set(18, Y + 1, 63, "decorated_pot[facing=east]")
for x in (12, 17, 22, 27):
    for z in (51, 57, 64):
        lamp(x, z, F2, glow=(x + z) % 2 == 0)

# ---- Second floor: the lounge under the roof
Y = F2 + 1
lining(5, 47, 29, 69, Y, F2 + 5, "trim", "gilded_blackstone")
d.box(12, F2, 49, 28, F2, 67, lambda x, y, z: "red_nether_bricks" if (x in (12, 28) or z in (49, 67)) else "crimson_planks" if (x + z) % 2 else "dark_prismarine")
d.box(18, Y, 47, 23, Y + 4, 48, "trim")         # A hearth that a guest could stand in
d.box(19, Y, 48, 22, Y + 1, 48, "air")
d.box(19, Y, 47, 22, Y + 2, 47, "blackstone")
d.box(19, F2, 47, 22, F2, 48, "blackstone")
d.box(19, F2, 48, 22, F2, 48, "soul_soil")
d.box(20, Y, 48, 21, Y, 48, "soul_fire")
for x in (18, 23):
    d.set(x, Y + 2, 49, "wither_skeleton_wall_skull[facing=south]")
d.box(18, Y + 5, 48, 23, Y + 5, 48, "polished_blackstone_slab[type=bottom]")
d.set(19, Y + 2, 48, stairs("polished_blackstone_brick", "west", top=True))
d.set(22, Y + 2, 48, stairs("polished_blackstone_brick", "east", top=True))
d.box(19, Y, 49, 22, Y, 49, "iron_bars")
seats(18, 53, 23, 53, Y, "north")
seats(17, 51, 17, 52, Y, "east")
seats(24, 51, 24, 52, Y, "west")
d.box(20, Y, 51, 21, Y, 51, "polished_blackstone_slab[type=top]")
d.set(20, Y + 1, 51, "decorated_pot[facing=south]")
for z in (57, 61, 65):                                              # Alcoves along the windows towards the great gate
    seats(28, z, 28, z, Y, "west", "red_nether_brick")
    seats(25, z, 25, z, Y, "east", "red_nether_brick")
    d.box(26, Y, z, 27, Y, z, "polished_blackstone_slab[type=top]")
    d.set(26, Y + 1, z, "red_candle[candles=3,lit=false]")
    d.box(25, Y, z + 1, 28, Y + 1, z + 1, "nether_brick_fence")
counter(14, 58, 14, 64, Y, "east", "crimson")                         # The bar
d.box(12, Y, 57, 12, Y, 64, "chiseled_bookshelf[facing=east]")
for z in range(57, 65):
    d.set(12, Y + 1, z, ("red_stained_glass", "brewing_stand", "orange_stained_glass", "decorated_pot[facing=east]")[z % 4])
    d.set(12, Y + 2, z, "crimson_slab[type=bottom]")
for z in (58, 60, 63):
    d.set(15, Y, z, "crimson_fence")
    d.set(15, Y + 1, z, "crimson_pressure_plate")
d.set(14, Y + 1, 60, "brewing_stand")
d.loot(13, Y, 57, "kitchen", "south")
d.box(17, Y, 58, 21, Y, 61, lambda x, y, z: "trim" if x in (17, 21) and z in (58, 61) else "crimson_planks" if x in (17, 21) or z in (58, 61) else "soul_sand")
d.box(18, Y, 59, 20, Y, 60, "lime_terracotta")                       # A game of soul billiards that nobody finished
for x, z, what in ((18, 59, "stone_button[face=floor,facing=north]"), (20, 60, "crimson_button[face=floor,facing=north]"), (19, 60, "skeleton_skull[rotation=2]")):
    d.set(x, Y + 1, z, what)
d.set(9, Y, 57, "loom[facing=north]")
d.loot(6, Y, 57, "treasure", "east")
d.box(6, Y, 58, 6, Y + 1, 60, "chiseled_bookshelf[facing=east]")
seats(9, 60, 9, 61, Y, "west")
for x, z in ((18, 54), (23, 54), (18, 64), (23, 64), (18, 59), (23, 59)):
    lamp(x, z, TOP, 2, glow=z != 59)
for z in (56, 62):
    chandelier(20, z, 20, 25, 2)

# ================================================================================================ East, ground floor: the baggage hall

lining(58, 47, 82, 69, 1, 5, "gray_terracotta", "trim")
for x in range(59, 82):
    for z in range(47, 69):
        if d.get(x, 0, z) == "paving":
            d.set(x, 0, z, "trim" if x % 4 == 0 or z % 4 == 0 else "smooth_basalt")
CX, CZ = 68.5, 60
for x in range(61, 77):                                              # The carousel still carries what nobody came for
    for z in range(55, 66):
        r = math.hypot((x - CX) / 1.5, z - CZ)
        if 2.6 < r < 4.3:
            d.set(x, 1, z, "polished_blackstone_slab[type=top]" if (x + z) % 4 else "polished_blackstone")
            if (x * 7 + z * 3) % 5 < 2:
                case(x, 2, z)
        elif 4.3 <= r < 4.9:
            d.set(x, 0, z, "gilded_blackstone")
        elif r <= 2.6:
            d.set(x, 1, z, "red_nether_bricks")
for y in range(2, 6):                                                # In its middle a skull spits out the bags
    for x in range(66, 72):
        for z in range(58, 63):
            if math.hypot((x - 68.5) / 1.35, z - CZ) < 2.3 - (y > 4) * 0.7:
                d.set(x, y, z, BONE)
for x, eyes in ((67, 1), (70, 1)):
    d.set(x, 4, 62, GLOW)
    d.set(x, 4, 58, GLOW)
for x in (68, 69):
    d.box(x, 2, 62, x, 3, 62, BLACK)
    d.set(x, 1, 63, stairs("polished_blackstone", "north"))
d.box(74, 4, 56, 76, 5, 56, BLACK)
d.box(74, 4, 56, 74, 4, 56, "orange_terracotta")
d.set(76, 4, 56, "red_concrete")
for x, z in ((61, 66), (73, 66)):
    trolley(x, z, "x", 2)
d.set(63, 1, 54, "loot:warehouse[facing=south]")
# Customs: green for nothing to declare, red for the honest
for x1, x2, colour in ((64, 66, "red_concrete"), (67, 69, "lime_concrete")):
    d.box(x1, 0, 46, x2, 0, 53, lambda x, y, z: colour if z % 2 else "polished_blackstone")
d.box(64, 5, 47, 66, 5, 47, "red_concrete")
d.box(67, 5, 47, 69, 5, 47, "lime_concrete")
d.box(63, 1, 47, 63, 1, 52, stairs("polished_blackstone_brick", "west", top=True))
for z, what in ((48, "red_shulker_box"), (50, "heavy_weighted_pressure_plate"), (51, "decorated_pot[facing=east]"), (52, "bell[attachment=floor,facing=east]")):
    d.set(63, 2, z, what)
d.box(70, 1, 47, 70, 1, 52, stairs("polished_blackstone_brick", "east", top=True))
for z, what in ((47, "black_shulker_box"), (49, "potted_crimson_fungus"), (51, "skeleton_skull[rotation=4]")):
    d.set(70, 2, z, what)
d.box(67, 1, 50, 67, 1, 52, "nether_brick_fence")
seats(61, 48, 61, 48, 1, "east")
seats(72, 50, 72, 50, 1, "west")
heap(74, 49, wide=2, n=5)                                             # Seized
d.box(71, 1, 53, 76, 3, 53, "iron_bars")
d.box(77, 1, 47, 77, 3, 53, "iron_bars")
d.box(71, 1, 52, 71, 3, 52, "air")
d.loot(76, 1, 47, "shop", "south")
for x, z in ((62, 50), (66, 50), (74, 50), (64, 57), (73, 57), (64, 63), (73, 64), (79, 65)):
    lamp(x, z, F1, glow=z == 57 or z == 63) if d.get(x, 5, z) is None else None
seats(60, 63, 60, 65, 1, "east")

# ---- First floor: immigration
Y = F1 + 1
lining(58, 47, 82, 69, Y, F1 + 5, "cyan_terracotta", "trim")
d.box(59, F1, 47, 78, F1, 68, lambda x, y, z: "trim" if x % 5 == 0 else "deepslate_tiles")
for i, x in enumerate((61, 65, 69, 73)):                              # Four windows. One was ever open
    d.box(x, Y, 54, x + 2, Y, 54, "trim")
    d.box(x, Y + 1, 54, x + 2, Y + 2, 54, "iron_bars")
    d.set(x + 1, Y + 1, 54, "air" if i == 2 else "iron_trapdoor[facing=south,half=bottom,open=true]")
    d.box(x + 3, Y, 54, x + 3, Y + 4, 54, "gilded_blackstone")
    d.box(x, Y + 3, 54, x + 2, Y + 4, 54, BLACK)
    d.set(x + 1, Y + 3, 54, "lime_concrete" if i == 2 else "red_concrete")
    d.set(x + 1, Y, 53, "crimson_slab[type=top]")
    d.set(x + 1, Y, 52, stairs("crimson", "north"))
    d.set(x, Y, 53, "chiseled_bookshelf[facing=north]")
d.set(60, Y, 54, "gilded_blackstone")
d.box(60, Y + 1, 54, 60, Y + 4, 54, "gilded_blackstone")
d.set(59, Y, 54, "nether_brick_fence_gate" if False else "air")
d.set(71, Y + 1, 53, "brown_candle[candles=2,lit=false]")
for z, x1, x2 in ((57, 61, 73), (59, 63, 75), (61, 61, 73), (63, 63, 75)):
    ropes([(x1, z), (x2, z)], Y)
for x in range(61, 76, 2):                                           # Forms, in nine copies
    d.set(x, Y, 48, "chiseled_bookshelf[facing=south]")
    d.set(x, Y + 1, 48, "chiseled_bookshelf[facing=south]")
    d.set(x + 1, Y, 48, "bookshelf")
    d.set(x + 1, Y + 1, 48, "chiseled_bookshelf[facing=south]" if x % 4 else "bookshelf")
    d.set(x, Y + 2, 48, "crimson_slab[type=bottom]")
d.loot(77, Y, 48, "office", "south")
for x in (62, 67, 72):
    counter(x, 67, x + 1, 67, Y, "north", "crimson")
    d.set(x, Y + 1, 67, "white_candle[candles=1,lit=false]")
    seats(x, 66, x, 66, Y, "south")
d.box(75, Y, 66, 75, Y + 2, 66, "waxed_copper_block")                 # Take a number
d.set(75, Y + 1, 65, "stone_button[face=wall,facing=north]")
d.box(65, Y + 3, 68, 72, Y + 4, 68, BLACK)
for x in (66, 67, 69, 70, 71):
    d.set(x, Y + 3, 68, "red_concrete")
for x, z in ((63, 51), (71, 51), (63, 60), (69, 60), (75, 60), (66, 65), (77, 53)):
    lamp(x, z, F2)
# Where the ones without papers waited, and what was taken from them
d.box(78, Y, 54, 78, Y + 3, 54, "iron_bars")

# ---- Second floor: the crew
Y = F2 + 1
lining(58, 47, 82, 69, Y, F2 + 5, "purple_terracotta", "polished_blackstone")
d.box(59, F2, 49, 75, F2, 67, lambda x, y, z: "warped_planks" if (x // 2 + z) % 3 else "stripped_warped_stem[axis=x]")


def coffin(x, z, head, lid=True):
    """Two long and narrow, with room for one."""
    dx, dz = SIDES[head]
    d.set(x, Y, z, stairs("polished_blackstone", opposite(head)))
    d.set(x + dx, Y, z + dz, "polished_blackstone_slab[type=bottom]" if not lid else "polished_blackstone")
    d.set(x + dx * 2, Y, z + dz * 2, "trim")
    d.set(x + dx * 2, Y + 1, z + dz * 2, "red_candle[candles=1,lit=false]" if (x + z) % 3 else "skeleton_skull[rotation=0]")
    if lid:
        d.set(x, Y + 1, z, "crimson_trapdoor[facing=" + head + ",half=bottom,open=false]")


for i, x in enumerate((61, 64, 67, 70, 73)):
    coffin(x, 50, "north", lid=i % 2 == 0)
    d.set(x + 1, Y, 48, "trim")
for i, z in enumerate((57, 60, 63, 66)):
    coffin(61, z, "west", lid=i != 1)
d.loot(66, Y, 48, "home", "south")
d.set(63, Y, 48, "decorated_pot[facing=south]")
for z in range(56, 63):                                              # Lockers
    d.box(75, Y, z, 75, Y + 1, z, "waxed_oxidized_cut_copper" if z % 2 else "waxed_oxidized_copper")
    d.set(74, Y + 1, z, "stone_button[face=wall,facing=west]")
d.loot(74, Y, 64, "armory", "west")
d.box(65, Y, 58, 71, Y, 62, lambda x, y, z: "polished_blackstone_slab[type=top]")   # The map of everywhere, gates in purple
for x in range(65, 72):
    for z in range(58, 63):
        spot = {(66, 59): "amethyst_cluster[facing=up]", (70, 61): "amethyst_cluster[facing=up]", (68, 60): "lodestone", (69, 58): "red_candle[candles=1,lit=false]", (65, 62): "purple_candle[candles=2,lit=false]", (71, 59): "stone_button[face=floor,facing=north]"}.get((x, z))
        d.set(x, Y, z, "red_nether_bricks" if (x * z) % 4 == 0 else "blackstone" if (x + z) % 3 else "warped_wart_block")
        if spot:
            d.set(x, Y + 1, z, spot)
for x in (66, 68, 70):
    seats(x, 57, x, 57, Y, "south", "warped")
    seats(x, 63, x, 63, Y, "north", "warped")
d.box(66, Y, 66, 70, Y, 66, "polished_blackstone_slab[type=top]")     # Breakfast
for x, what in ((66, "decorated_pot[facing=north]"), (68, "cake[bites=4]"), (69, "brewing_stand")):
    d.set(x, Y + 1, 66, what)
d.set(80, Y, 57, "smoker[facing=west]")
d.set(80, Y, 58, "cauldron")
d.box(81, Y, 56, 81, Y, 60, "trim")
d.loot(81, Y, 61, "kitchen", "west")
for x, z in ((64, 54), (69, 54), (64, 64), (69, 64)):
    lamp(x, z, TOP)
for z in (56, 61):
    chandelier(67, z, 20, 25, 2)

# ================================================================================================ The lodge: lost luggage, sorting, the waiting room

lining(26, 8, 61, 16, 1, 5, "brown_terracotta", "trim")
d.box(43, 1, 9, 44, 4, 15, lambda x, y, z: "trim" if z in (9, 10, 14, 15) or y == 4 else None)
# West: everything ever left behind, by year
for x in (29, 31):
    pass
for z in (12,):
    for x in range(28, 37):
        if x in (32, 33):
            continue
        case(x, 1, z, 1)
        d.set(x, 2, z, "crimson_slab[type=bottom]")
        case(x, 3, z, 5) if x % 3 else None
        d.set(x, 4, z, "crimson_slab[type=bottom]")
counter(32, 14, 32, 15, 1, "east")
d.set(32, 2, 14, "bell[attachment=floor,facing=east]")
d.loot(27, 1, 15, "warehouse", "east")
for i in range(3):
    case(27, 1, 11 + i, i)
    case(27, 2, 11 + i, i + 4)
d.set(28, 1, 15, "anvil[facing=north]")
# East: the belts, which had the last word on where a bag went
d.box(45, 1, 12, 57, 1, 12, "polished_blackstone_slab[type=top]")
for x in range(46, 57):
    if x % 3:
        case(x, 2, 12, 4)
for x in (49, 53, 57):
    d.box(x, 1, 13, x, 1, 14, "polished_blackstone_slab[type=top]")
    d.set(x, 1, 15, "hopper[facing=down]")
    d.set(x, 2, 14, "observer[facing=north]")
for x in (48, 52):
    d.box(x, 3, 12, x, 5, 12, CHAIN)
    d.set(x, 3, 12, "piston[extended=false,facing=down]")
d.box(58, 1, 11, 60, 2, 13, "waxed_oxidized_cut_copper")
d.box(58, 3, 11, 60, 3, 13, "waxed_oxidized_cut_copper_slab[type=bottom]")
d.set(59, 2, 13, "blast_furnace[facing=south]")
d.set(57, 2, 12, "polished_blackstone_wall")
d.loot(60, 1, 15, "tools", "west")
for x in (30, 38, 47, 56):
    lamp(x, 13, F1) if d.get(x, 5, 13) is None else None

# Upstairs: the waiting room. Some of them are waiting still
Y = F1 + 1
lining(26, 8, 61, 16, Y, F1 + 5, "red_terracotta", "trim")
d.box(35, F1, 9, 52, F1, 15, lambda x, y, z: "smooth_basalt" if (x + z) % 2 else "polished_blackstone")
for z in (9, 11):
    for x in range(41, 47):
        d.set(x, Y, z, stairs("crimson", "north"))
for z in (13, 15):
    for x in range(42, 46):
        d.set(x, Y, z, stairs("crimson", "north"))
for x, z in ((42, 11), (45, 9), (44, 15)):
    d.set(x, Y, z, "crimson_planks")
    d.set(x, Y + 1, z, "skeleton_skull[rotation=0]")
d.set(43, Y, 9, "crimson_planks")
d.set(43, Y + 1, 9, "wither_skeleton_skull[rotation=1]")
d.box(41, F1 + 4, 15, 46, F1 + 5, 15, BLACK)
for x in (42, 44, 45):
    d.set(x, F1 + 4, 14, "stone_button[face=wall,facing=north]")
    d.set(x, F1 + 4, 15, "red_concrete")
for x in (27, 29, 31):                                               # Two closets. What burns down there needs no water
    d.box(x, Y, 14, x, F1 + 5, 15, "warped_planks")
for x in (28, 30):
    d.door(x, Y, 14, "south", "warped", open=x == 30)
    d.box(x, Y + 2, 14, x, F1 + 5, 14, "warped_planks")
    d.set(x, Y, 15, "lava_cauldron")
d.loot(60, Y, 15, "books", "west")
d.set(60, Y, 14, "bookshelf")
table(48, Y, 9)
table(39, Y, 9, "decorated_pot[facing=south]")
for x in (30, 40, 47, 57):
    lamp(x, 11, F2)
# Its terrace
for x in range(28, 60, 4):
    if x not in (32, 36, 40, 48, 52):
        seats(x, 14, x + 1, 14, 13, "south", "red_nether_brick")
for x in (30, 43, 57):
    d.set(x, 13, 10, "soul_soil")
    d.set(x, 14, 10, "soul_fire")
    for dx, dz in SIDES.values():
        d.set(x + dx, 13, 10 + dz, stairs("trim", [s for s in SIDES if SIDES[s] == (-dx, -dz)][0]))

# ================================================================================================ Behind the eyes: the control room

Y = 37
d.box(33, 36, 24, 54, 36, 30, lambda x, y, z: "paving" if (x + z) % 2 else "accent")
for z, looks in ((30, "south"), (24, "north")):                       # Desks at the four eyes
    for x1, x2 in ((35, 40), (47, 52)):
        counter(x1, z, x2, z, Y, opposite(looks), "polished_blackstone_brick")
for x, z, what in ((35, 30, "lever[face=floor,facing=north]"), (36, 30, "lever[face=floor,facing=north]"), (38, 30, "stone_button[face=floor,facing=north]"), (40, 30, "brown_candle[candles=1,lit=false]"),
                   (47, 30, "daylight_detector"), (49, 30, "lever[face=floor,facing=north]"), (50, 30, "lever[face=floor,facing=north]"), (52, 30, "decorated_pot[facing=north]"),
                   (36, 24, "bell[attachment=floor,facing=south]"), (39, 24, "lever[face=floor,facing=south]"), (48, 24, "stone_button[face=floor,facing=south]"), (51, 24, "skeleton_skull[rotation=8]")):
    d.set(x, Y + 1, z, what)
for x in (36, 39, 48, 51):
    seats(x, 29, x, 29, Y, "south", "crimson")
    seats(x, 25, x, 25, Y, "north", "crimson")
d.box(42, Y, 27, 45, Y + 4, 27, BLACK)                                 # Eight lamps for eight gates. Seven went red
for i, (x, y) in enumerate(((42, 41), (43, 41), (44, 41), (45, 41), (42, 39), (43, 39), (44, 39), (45, 39))):
    d.set(x, y, 27, "lime_terracotta" if i == 6 else "red_concrete")
    for z, side in ((28, "south"), (26, "north")):
        d.set(x, y - 1, z, f"polished_blackstone_button[face=wall,facing={side}]")
d.box(43, Y, 29, 44, Y, 29, stairs("red_nether_brick", "north"))      # The controller's bench
d.box(42, Y, 28, 42, Y, 29, "gold_block")
d.box(45, Y, 28, 45, Y, 29, "gold_block")
d.loot(43, Y, 24, "treasure", "south")
d.set(44, Y, 24, "chiseled_bookshelf[facing=south]")
d.set(44, Y + 1, 24, "respawn_anchor[charges=0]")
d.loot(53, Y, 30, "office", "north")
for x in (37, 50):
    lamp(x, 27, 42, 1, glow=True)

# ================================================================================================ The forecourt and the yards

def cab(x, z):
    """A hearse for hire, six long, that looks west."""
    for wx in (x + 1, x + 5):
        for wz in (z, z + 2):
            d.set(wx, 1, wz, "polished_basalt[axis=z]")
    d.box(x, 1, z, x + 6, 1, z + 2, lambda a, y, c: None if d.get(a, y, c) else BLACK)
    for wz in (z, z + 2):
        d.set(x, 1, wz, GLOW)
        d.set(x + 6, 1, wz, "red_concrete")
    d.set(x, 1, z + 1, BONE)
    d.box(x, 2, z, x + 1, 2, z + 2, "polished_blackstone_slab[type=bottom]")
    d.box(x + 2, 2, z, x + 6, 2, z + 2, "orange_stained_glass")
    d.box(x + 3, 2, z + 1, x + 5, 2, z + 1, "trim")   # There is always room for one more
    d.box(x + 2, 3, z, x + 6, 3, z + 2, "polished_blackstone_slab[type=bottom]")
    d.set(x + 2, 3, z + 1, BLACK)
    d.set(x + 2, 4, z + 1, "yellow_candle[candles=3,lit=true]")
    for wx in (x + 3, x + 6):
        for wz in (z, z + 2):
            d.set(wx, 3, wz, "polished_blackstone_wall")


cab(5, 77)
cab(14, 77)
cab(66, 79)
d.box(16, 1, 73, 25, 1, 73, lambda x, y, z: stairs("trim", "north") if x not in (20, 21, 22) else None)
trolley(26, 74, "x", 2)
heap(62, 73, wide=1, n=3)
# A stand for papers and coffee
d.box(74, 1, 73, 79, 1, 75, lambda x, y, z: "crimson_planks" if x in (74, 79) or z == 75 else None)
d.box(74, 2, 73, 74, 3, 75, "crimson_fence")
d.box(79, 2, 73, 79, 3, 75, "crimson_fence")
d.box(73, 4, 72, 80, 4, 76, lambda x, y, z: "red_nether_brick_slab[type=bottom]" if x % 2 else "smooth_quartz_slab[type=bottom]")
d.set(75, 2, 75, "brewing_stand")
d.set(76, 2, 75, "decorated_pot[facing=south]")
d.box(78, 1, 73, 78, 1, 74, "chiseled_bookshelf[facing=west]")
d.set(75, 1, 73, "smoker[facing=east]")

# The gates look out on scorched ground
for side, x, z, n in NUMBERS:
    put = wall_pen(side, x, z)
    for a in range(-5, 6):
        for out in range(2, 6):
            if math.hypot(a, out - 1) < 4.6 + R.random():
                gx, gz = x + SIDES[right(side)][0] * a + SIDES[side][0] * out, z + SIDES[right(side)][1] * a + SIDES[side][1] * out
                if 0 <= gx <= 87 and 0 <= gz <= 87:
                    d.set(gx, 0, gz, R.choice(["soul_soil", "blackstone", "crying_obsidian", "soul_soil", "magma_block" if out > 4 else "soul_soil"]))

# The freight yard: a gallows of a crane, and the year's unclaimed trunks
d.box(33, 1, 3, 34, 2, 4, "foundation")
d.box(33, 3, 3, 33, 11, 3, "nether_brick_fence")
d.box(33, 1, 3, 33, 12, 3, "crimson_stem[axis=y]")
d.box(33, 12, 3, 41, 12, 3, "stripped_crimson_stem[axis=x]")
d.line(34, 9, 3, 36, 11, 3, "crimson_planks")
d.box(40, 6, 3, 40, 11, 3, CHAIN)
d.box(39, 4, 3, 41, 5, 4, "red_shulker_box")
d.set(40, 5, 3, "trim")
heap(53, 3, wide=3, n=2)
heap(58, 4, wide=2, n=7)
d.loot(53, 1, 6, "warehouse", "north")
trolley(43, 4, "x", 3)
trolley(24, 3, "x", 1)
heap(82, 3, wide=2, n=4)
heap(4, 3, wide=1, n=1)

# Things left where nobody looks first
for x, y, z, table_, way in ((82, 25, 67, "armory", "west"), (35, 7, 15, "home", "west"), (64, 1, 10, "home", "south"), (60, 1, 58, "warehouse", "east"), (45, 1, 57, "office", "north"), (25, 1, 51, "tools", "south")):
    if d.get(x, y, z) is None:
        d.loot(x, y, z, table_, way)
    else:
        print("taken", x, y, z, d.get(x, y, z))

d.save()
