"""An offshore drilling platform, alone in the ocean: everything here is about going up and down.

  Layer -32..18   four legs. The north-west one is flooded and leads divers up inside it; the north-east one is dry, with a lift and a stair to the bottom
  Layer 1         the boat landing under the south-east leg; from it a stair hangs up the south side to every deck
  Layer 7         catwalks on the braces, from leg to leg
  Layer 18        cellar deck: wellheads over the open sea, divers, the bridge to the east
  Layer 25        machine deck: generators, pumps, separators, workshop, emergency generator
  Layer 32        pipe deck: racks, mud tanks, stores
  Layer 39        main deck: cranes, containers, lifeboats; the living block in the west, layers 39 to 64, under the helicopter deck
  Layer 46..91    drill floor and derrick; the flare boom in the north-east
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("sea_platform", "Sea platform", size=79, world="site", sea=True)

WHITE, PALE, GREY, BLACK = "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
RED, ORANGE, YELLOW = "red_concrete", "orange_concrete", "yellow_concrete"
DARK = "polished_deepslate"
LAMP = "redstone_lamp"
BARS = "iron_bars"
GLASS = "glass_pane"
CHAIN = "iron_chain[axis=y]"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"           # One looks through it down to the sea
STEEL = "polished_andesite"
COPPER = "waxed_cut_copper"
POST = "andesite_wall"
PLASTER = "white_terracotta"

LEGS = {"nw": (17, 26), "ne": (48, 26), "sw": (17, 52), "se": (48, 52)}
SKIN, BORE = 5.45, 4.35                                             # Radius of a leg, outside and inside
BOTTOM, CELLAR, MACHINE, PIPES, MAIN, DRILL = -32, 18, 25, 32, 39, 46
WX, WZ = 38, 39                                                     # The middle well, under the derrick
rnd = d.random


# ------------------------------------------------------------------------------------------------ Tools

def right(side, turns=1):
    return ORDER[(ORDER.index(side) + turns) % 4]


def empty(x, y, z):
    return d.get(x, y, z) in (None, "air")


def soft(x, y, z, block):
    """Places a block only where nothing is yet."""
    if empty(x, y, z):
        d.set(x, y, z, block)


def tube(p, q, radius, block, over=True):
    """A round bar or pipe from p to q, in any direction."""
    v = [b - a for a, b in zip(p, q)]
    length = sum(each * each for each in v) or 1
    low = [math.floor(min(a, b) - radius) for a, b in zip(p, q)]
    high = [math.ceil(max(a, b) + radius) for a, b in zip(p, q)]
    for x in range(low[0], high[0] + 1):
        for y in range(low[1], high[1] + 1):
            for z in range(low[2], high[2] + 1):
                t = max(0, min(1, sum((c - a) * b for c, a, b in zip((x, y, z), p, v)) / length))
                if math.dist((x, y, z), [a + b * t for a, b in zip(p, v)]) <= radius and (over or empty(x, y, z)):
                    d.set(x, y, z, block)


def run(points, block):
    """A thin pipe along these points; the block may have an axis, which then follows it."""
    name, state = split(block)
    for (x1, y1, z1), (x2, y2, z2) in zip(points, points[1:]):
        axis = "x" if x1 != x2 else "y" if y1 != y2 else "z"
        d.line(x1, y1, z1, x2, y2, z2, f"{name}[axis={axis}]" if "axis" in state else block)


def rail(x1, z1, x2, z2, y, block=BARS, gaps=()):
    """A railing around a deck on layer y. Gaps are boxes x1, z1, x2, z2 that stay open."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x in (x1, x2) or z in (z1, z2)) and not any(a <= x <= c and b <= z <= e for a, b, c, e in gaps):
                soft(x, y + 1, z, block)


def steps(x, y, z, facing, rise, width=2, material=STEEL, sides="", under=None):
    """Steel stairs, with a railing on their left or right side ('l', 'r') where there is room for one."""
    d.flight(x, y, z, facing, rise, width, material=material, under=under)
    dx, dz = SIDES[facing]
    wx, wz = SIDES[right(facing)]
    for i in range(rise):
        for side in sides:
            w = -1 if side == "l" else width
            px, pz = x + dx * i + wx * w, z + dz * i + wz * w
            for up in (0, 1):
                soft(px, y + i + up, pz, BARS)


def ladder(x, y1, z, y2, facing, back=None):
    """Rungs that look towards `facing`; `back` is drawn behind them."""
    dx, dz = SIDES[facing]
    for y in range(y1, y2 + 1):
        d.set(x, y, z, f"ladder[facing={facing}]")
        if back:
            d.set(x - dx, y, z - dz, back)


def chair(x, y, z, looks, material="wood"):
    d.set(x, y, z, stairs(material, opposite(looks)))


def ring_buoy(x, y, z, facing):
    """A life ring on its hook."""
    d.set(x, y, z, f"orange_wall_banner[facing={facing}]")


def valve(x, y, z, facing=None):
    """A hand wheel: on a wall, or lying on its stem."""
    d.set(x, y, z, f"crimson_trapdoor[facing={facing},half=bottom,open=true]" if facing else "crimson_trapdoor[facing=north,half=bottom,open=false]")


def disc(cx, y, cz, radius, block, inner=-1.0):
    d.cylinder(cx, y, cz, radius, y, block, inner=inner)


def put_air(x, y, z):
    if y <= 0:
        d.set(x, y, z, "air")
    else:
        d.blocks.pop((x, y, z), None)


def spiral(cx, cz, y0, y1, r1, r2, turn=8, phase=0.0, step="polished_andesite", flooded=False):
    """A winding stair in the ring between two radii, from the floor on layer y0 to the one on y1, `turn` layers each time round."""
    top = 2 * (y1 + 1)
    cells = []
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            r = math.hypot(x - cx, z - cz)
            if r1 < r <= r2:
                angle = (math.atan2(z - cz, x - cx) / math.tau - phase) % 1
                half = 2 * (y0 + 1) + int(angle * 2 * turn)
                while half <= top:
                    if half > 2 * (y0 + 1):
                        cells.append((x, half, z))
                    half += 2 * turn
    for x, half, z in cells:
        for y in range((half + 1) // 2, half // 2 + 3):
            if flooded and y <= 0:
                d.blocks.pop((x, y, z), None)
            elif half < top or y < y1:
                put_air(x, y, z)
    for x, half, z in cells:
        y = half // 2 - 1 if half % 2 == 0 else half // 2
        if y != y1 or half % 2 == 0:
            d.set(x, y, z, slab(step, top=half % 2 == 0))


def lattice(x, y, z, side, count, rise=1, half=1, tall=3, chord=(RED, WHITE), walk=True, band=4):
    """A boom of open steelwork that climbs towards `side`, `rise` layers for every block, with a stair in its middle."""
    dx, dz = SIDES[side]
    wx, wz = SIDES[right(side)]
    for i in range(count):
        colour = chord[(i // band) % 2]
        for r in range(rise):
            h = y + i * rise + r
            px, pz = x + dx * i, z + dz * i
            for w in (-half, half):
                d.set(px + wx * w, h, pz + wz * w, colour)
                d.set(px + wx * w, h + tall, pz + wz * w, colour)
        h = y + i * rise
        if i % 3 == 1:
            for w in (-half, half):
                for up in range(1, tall):
                    d.set(px + wx * w, h + rise - 1 + up, pz + wz * w, PALE)
        elif walk:
            for w in (-half, half):
                soft(px + wx * w, h + 1, pz + wz * w, BARS)
        if walk:
            d.set(px, h, pz, stairs(STEEL, side))
        elif i % 3 == 1:
            for w in range(-half + 1, half):
                d.set(px + wx * w, h, pz + wz * w, PALE)
        if i % 6 == 4:
            for w in range(-half + 1, half):
                d.set(px + wx * w, h + rise - 1 + tall, pz + wz * w, PALE)


# ------------------------------------------------------------------------------------------------ Legs and braces

def leg_paint(x, y, z):
    """Pale above, rust where the waves reach it, and slime and shells further down."""
    n = rnd.random()
    if y > 15:
        return WHITE
    if y > 13:
        return RED
    if y > 6:
        # Long streaks under the painted ring
        streak = (x * 7 + z * 13) % 9
        return "brown_terracotta" if streak == 0 and y > 9 or streak == 4 and y < 10 else PALE
    if y > 3:
        return "red_terracotta" if n < 0.25 + (6 - y) * 0.15 else "brown_terracotta" if n < 0.5 else PALE
    if y > 0:
        return "red_terracotta" if n < 0.45 else "granite" if n < 0.6 else "brown_terracotta" if n < 0.85 else "waxed_oxidized_cut_copper"
    if y > -4:
        return "dark_prismarine" if n < 0.3 else "green_terracotta" if n < 0.6 else "brown_terracotta" if n < 0.8 else "moss_block"
    return GREY if n < 0.55 else "cyan_terracotta" if n < 0.75 else "dark_prismarine" if n < 0.9 else "dead_brain_coral_block"


def brace_paint(x, y, z):
    if y > 3:
        return PALE if rnd.random() < 0.85 else "brown_terracotta"
    return leg_paint(x, y, z)


CORNERS = [("nw", "ne"), ("sw", "se"), ("nw", "sw"), ("ne", "se")]
for a, b in CORNERS:
    (ax, az), (bx, bz) = LEGS[a], LEGS[b]
    mx, mz = (ax + bx) / 2, (az + bz) / 2
    tube((ax, 5, az), (bx, 5, bz), 1.5, brace_paint)
    tube((ax, -14, az), (bx, -14, bz), 1.5, brace_paint)
    tube((ax, 16, az), (mx, 6, mz), 1.1, brace_paint)
    tube((bx, 16, bz), (mx, 6, mz), 1.1, brace_paint)
    for top, low in ((3, -13), (-15, -31)):
        tube((ax, top, az), (bx, low, bz), 1.1, brace_paint)
        tube((bx, top, bz), (ax, low, az), 1.1, brace_paint)
# The frames that keep the well pipes apart
for y in (5, -14):
    tube((17, y, WZ), (48, y, WZ), 1.1, brace_paint)
    tube((WX, y, 26), (WX, y, 52), 1.1, brace_paint)
    d.box(WX - 5, y, WZ - 5, WX + 5, y, WZ + 5, lambda x, y, z: GREY if max(abs(x - WX), abs(z - WZ)) >= 4 or x == WX or z == WZ else None)

for name, (cx, cz) in LEGS.items():
    for y in range(BOTTOM, MACHINE):
        disc(cx, y, cz, BORE, None)
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                if math.hypot(x - cx, z - cz) <= BORE:
                    d.blocks.pop((x, y, z), None)
        d.cylinder(cx, y, cz, SKIN, y, leg_paint, inner=BORE)
    for y in (-13, 12):                                             # Collars where the braces meet the leg
        d.cylinder(cx, y, cz, SKIN + 0.9, y, leg_paint, inner=SKIN)

# The wells themselves: nine pipes down to the sea bed, the middle one thick
WELLS = [(WX + a, WZ + b) for a in (-4, 0, 4) for b in (-4, 0, 4)]
for x, z in WELLS:
    if (x, z) != (WX, WZ):
        d.box(x, BOTTOM, z, x, CELLAR, z, lambda x, y, z: leg_paint(x, y, z) if y < 4 else "polished_basalt[axis=y]")
for y in range(BOTTOM, CELLAR + 1):
    disc(WX, y, WZ, 1.0, lambda x, y, z: leg_paint(x, y, z) if y < 4 else RED if y in (11, 12) else WHITE)
d.mark(WX, BOTTOM, WZ, "pipe")

# ------------------------------------------------------------------------------------------------ Decks

def deck(x1, z1, x2, z2, y, floor, edge, beams=6, open_at=None):
    """A steel deck with its girder, and beams below it with a lamp at every other crossing."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            rim = x in (x1, x2) or z in (z1, z2)
            d.set(x, y, z, edge if rim else floor(x, y, z))
            bx, bz = (x - x1) % beams == 0, (z - z1) % beams == 0
            if rim or bx or bz:
                lamp = bx and bz and not rim and ((x - x1) // beams + (z - z1) // beams) % 2
                soft(x, y - 1, z, LAMP if lamp else GREY if not rim else DARK)


def cellar_floor(x, y, z):
    solid = z in (32, 33, 45, 46) or x in (23, 24, 41 + 12, 42 + 12) or any(math.hypot(x - a, z - b) < 6.6 for a, b in LEGS.values())
    return STEEL if solid else GRATE


def machine_floor(x, y, z):
    if (x - 8) % 6 == 0 and (z - 17) % 11 == 0:
        return GREY
    return GRATE if 31 <= z <= 32 or x in (23, 24) else "smooth_stone" if (x // 3 + z // 3) % 2 else STEEL


def pipe_floor(x, y, z):
    return GRATE if x in (22, 23) or 46 <= z <= 47 else "smooth_stone" if x < 22 else GREY if z % 4 else STEEL


def main_floor(x, y, z):
    if 21 <= x <= 57 and z in (50, 51) or x in (23, 24):
        return "yellow_terracotta" if (x if z in (50, 51) else z) % 6 == 0 else "green_terracotta"
    return STEEL if (x + 2 * z) % 11 else "smooth_stone"


deck(11, 20, 54, 58, CELLAR, cellar_floor, GREY)
deck(8, 17, 57, 61, MACHINE, machine_floor, RED)
deck(6, 19, 58, 59, PIPES, pipe_floor, GREY)
deck(3, 17, 58, 61, MAIN, main_floor, RED)
d.clear(53, MAIN - 1, 56, 58, MAIN, 61)                            # A corner left out, for whatever is lowered onto the pipe deck
d.box(52, MAIN - 1, 56, 52, MAIN - 1, 61, DARK)
d.box(52, MAIN, 55, 52, MAIN, 61, RED)
d.box(52, MAIN, 55, 58, MAIN, 55, RED)
for z1, z2 in ((15, 16), (62, 63)):                                 # Gangways to the lifeboats
    d.box(3, MAIN, z1, 24, MAIN, z2, lambda x, y, z: RED if x in (3, 24) else STEEL)
    for x in range(5, 24, 6):
        d.line(x, MAIN - 1, z1 if z1 < 39 else z2, x, MAIN - 3, 18 if z1 < 39 else 60, WHITE)

# Posts from deck to deck, and the long diagonals that make the whole thing one truss
COLUMNS_X, COLUMNS_Z = (9, 21, 33, 45, 56), (18, 30, 48, 60)
for x in COLUMNS_X:
    for z in COLUMNS_Z:
        zz = max(20, min(58, z))
        d.box(x, MACHINE + 1, zz, x, MAIN - 1, zz, WHITE)
for z in (20, 58):
    for (x1, x2), flip in zip(zip(COLUMNS_X, COLUMNS_X[1:]), (0, 1, 0, 1)):
        for low in (MACHINE, PIPES):
            a, b = (x1, x2) if (low == MACHINE) != bool(flip) else (x2, x1)
            d.line(a, low + 1, z, b, low + 6, z, WHITE)
for x in (9, 56):
    for z1, z2 in ((20, 30), (48, 58)):
        d.line(x, MACHINE + 1, z1, x, PIPES - 1, z2, WHITE)
        d.line(x, PIPES + 1, z2, x, MAIN - 1, z1, WHITE)
for cx, cz in LEGS.values():                                        # Between the legs and the machine deck
    for a, b in ((-6, 0), (6, 0), (0, -6), (0, 6)):
        d.box(cx + a, MACHINE - 3, cz + b, cx + a, MACHINE - 1, cz + b, GREY)

# The well shaft, open from the sea to the drill floor
for y in (MACHINE, PIPES, MAIN):
    d.clear(WX - 3, y - 1, WZ - 3, WX + 3, y, WZ + 3)
    d.walls(WX - 4, y - 1, WZ - 4, WX + 4, y, WZ + 4, GREY)
    rail(WX - 4, WZ - 4, WX + 4, WZ + 4, y)
for y in range(CELLAR + 1, DRILL):
    disc(WX, y, WZ, 1.0, WHITE if y % 8 > 1 else RED)

# ------------------------------------------------------------------------------------------------ Living block, the shell

LX1, LZ1, LX2, LZ2 = 3, 22, 20, 56
STOREYS = [39, 44, 49, 54, 59]
ROOF = 64
TERRACE = 30                                                        # The highest storey starts here; north of it lies the cabin deck


def shell(x1, z1, x2, z2, f):
    d.box(x1, f, z1, x2, f, z2, PALE)
    d.clear(x1, f + 1, z1, x2, f + 4, z2)
    d.walls(x1, f + 1, z1, x2, f + 4, z2, WHITE)
    d.walls(x1, f, z1, x2, f, z2, PALE)
    d.walls(x1, f + 4, z1, x2, f + 4, z2, RED if f == 49 else WHITE)
    # Ribs, as if it were stacked from modules
    for z in range(z1, z2 + 1, 2):
        if (z - LZ1) % 6 == 0 or z == z2:
            d.box(x2 + 1, f + 1, z, x2 + 1, f + 4, z, PALE)
    d.box(x2 + 1, f, z1, x2 + 1, f, z2, slab("smooth_stone", top=True))


for f in STOREYS:
    shell(LX1, LZ1 if f < 59 else TERRACE, LX2, LZ2, f)
d.box(LX1, STOREYS[4], LZ1, LX2, STOREYS[4], TERRACE - 1, lambda x, y, z: "spruce_planks")
d.box(LX1 - 1, ROOF, TERRACE - 1, LX2 + 1, ROOF, LZ2 + 1, lambda x, y, z: RED if x in (LX1 - 1, LX2 + 1) or z in (TERRACE - 1, LZ2 + 1) else "smooth_stone")
for f in STOREYS[1:]:                                               # Balconies along the west, the north, and a short one in the south
    d.box(0, f, 20, 2, f, 54, lambda x, y, z: PALE if x == 0 or z == 54 else "spruce_planks")
    d.box(0, f, 20, 20, f, 21, lambda x, y, z: PALE if z == 20 or x == 0 else "spruce_planks")
    d.box(6, f, 57, 17, f, 58, lambda x, y, z: PALE if z == 58 else "spruce_planks")
    for z in range(24, 55, 6):
        d.set(2, f - 1, z, stairs("smooth_quartz", "east", top=True))
        d.set(1, f - 1, z, slab("smooth_quartz", top=True))
    for x in range(6, 18, 5):
        d.set(x, f - 1, 57, stairs("smooth_quartz", "north", top=True))


def pane2(side, plane, a, y, width=2, tall=2):
    """A window with a deep white frame around it."""
    dx, dz = SIDES[side]
    for i in range(-1, width + 1):
        for up in range(-1, tall + 1):
            at = (plane, y + up, a + i) if dx else (a + i, y + up, plane)
            out = (at[0] + dx, at[1], at[2] + dz)
            if 0 <= i < width and 0 <= up < tall:
                d.set(*at, GLASS)
            elif up == tall and 0 <= i < width:
                soft(*out, slab("smooth_quartz", top=True))
            elif up == -1 and 0 <= i < width and empty(out[0], out[1] - 1, out[2]):
                soft(*out, slab("smooth_quartz"))

# ------------------------------------------------------------------------------------------------ Helicopter deck

HX, HZ, HELI = 13, 50, 68


def octagon(x, z, r):
    a, b = abs(x - HX), abs(z - HZ)
    return max(a, b) <= r and a + b <= r * 1.42


for x in range(0, 27):
    for z in range(HZ - 14, HZ + 15):
        if octagon(x, z, 12):
            r = math.hypot(x - HX, z - HZ)
            rim = not all(octagon(x + a, z + b, 12) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            paint = WHITE if rim else RED if 6.2 < r <= 7.9 else RED if r <= 2.3 else "green_terracotta" if (x + z) % 9 else "green_concrete"
            d.set(x, HELI, z, paint)
            if rim and (x + z) % 4 == 0:
                d.set(x, HELI, z, LAMP)
        elif octagon(x, z, 13):
            d.set(x, HELI - 1, z, "iron_trapdoor[facing=north,half=top,open=false]")
for z in range(HZ - 9, HZ + 12, 5):                                 # Trusses under it, and struts down to the walls
    for x in range(HX - 11, HX + 12):
        if octagon(x, z, 11):
            d.set(x, HELI - 1, z, GREY)
            if abs(x - HX) % 4 == 0 and LX1 <= x <= LX2 and z <= LZ2:
                d.box(x, ROOF + 1, z, x, HELI - 2, z, WHITE)
for x in (5, 13, 21):
    d.box(x, HELI - 1, HZ - 8, x, HELI - 1, HZ + 11, GREY)
for x in (5, 9, 17):
    d.line(x, HELI - 2, HZ + 11, x, ROOF - 5, LZ2 + 1, WHITE)
for z in (44, 50, 56):
    d.line(25, HELI - 1, z, 21, ROOF - 3, z, WHITE)

# ------------------------------------------------------------------------------------------------ Drill floor and derrick

S = 8                                                               # Half the width of the substructure
CROWN = 90
for a in (-S, S):
    for b in (-S, S):
        d.box(WX + a, MAIN + 1, WZ + b, WX + a, DRILL - 1, WZ + b, RED)
        d.box(WX + a - (a > 0), MAIN + 1, WZ + b - (b > 0), WX + a + (a < 0), DRILL - 1, WZ + b + (b < 0), lambda x, y, z: RED)
for b in (-S, S):
    d.line(WX - S, MAIN + 1, WZ + b, WX, DRILL - 1, WZ + b, WHITE)
    d.line(WX + S, MAIN + 1, WZ + b, WX, DRILL - 1, WZ + b, WHITE)
    d.line(WX + b, MAIN + 1, WZ - S, WX + b, DRILL - 1, WZ, WHITE)
    d.line(WX + b, MAIN + 1, WZ + S, WX + b, DRILL - 1, WZ, WHITE)
d.box(WX - S - 1, DRILL - 1, WZ - S - 1, WX + S + 1, DRILL - 1, WZ + S + 1, lambda x, y, z: GREY if (x - WX) % 4 == 0 or (z - WZ) % 4 == 0 else None)
d.box(WX - S - 1, DRILL, WZ - S - 1, WX + S + 1, DRILL, WZ + S + 1, lambda x, y, z: RED if max(abs(x - WX), abs(z - WZ)) == S + 1 else GRATE if max(abs(x - WX), abs(z - WZ)) in (3,) else STEEL)


def spread(y):
    """Half the width of the derrick at this height."""
    return 7 - min(5, int((y - DRILL - 1) / 7.6))


def banding(y):
    return RED if (y - DRILL) // 7 % 2 == 0 else WHITE


for y in range(DRILL + 1, CROWN - 2):
    h = spread(y)
    for a in (-h, h):
        for b in (-h, h):
            d.set(WX + a, y, WZ + b, banding(y))
    if h != spread(y + 1) or y in (DRILL + 7,):                      # A girt at every step of the taper
        for a in range(-h, h + 1):
            for b in (-h, h):
                d.set(WX + a, y, WZ + b, banding(y))
                d.set(WX + b, y, WZ + a, banding(y))
levels = [DRILL + 1] + [y for y in range(DRILL + 1, CROWN - 2) if spread(y) != spread(y + 1)] + [CROWN - 3]
for low, high in zip(levels[1:], levels[2:]):                       # Crossed braces on every face, above the heads of the crew
    start = low + 1
    h = spread(start)
    a = -1 if levels.index(low) % 2 else 1
    for b in (-h, h):
        d.line(WX - a * (h - 1), start, WZ + b, WX + a * (h - 1), high - 1, WZ + b, lambda x, y, z: PALE if empty(x, y, z) else None)
        d.line(WX + b, start, WZ + a * (h - 1), WX + b, high - 1, WZ - a * (h - 1), lambda x, y, z: PALE if empty(x, y, z) else None)
# The crown: pulleys, a railing and a mast
d.box(WX - 4, CROWN - 2, WZ - 4, WX + 4, CROWN - 2, WZ + 4, lambda x, y, z: RED if max(abs(x - WX), abs(z - WZ)) == 4 else GRATE)
rail(WX - 4, WZ - 4, WX + 4, WZ + 4, CROWN - 2)

# ------------------------------------------------------------------------------------------------ Cranes

def crane(cx, cz, base, top, side):
    """Pedestal, turntable, engine house and cab. The boom is drawn apart."""
    d.cylinder(cx, base + 1, cz, 1.5, top - 1, lambda x, y, z: RED if y > top - 3 else WHITE)
    disc(cx, top, cz, 4.5, lambda x, y, z: RED if math.hypot(x - cx, z - cz) > 3.7 else GREY)
    dx, dz = SIDES[side]
    wx, wz = SIDES[right(side)]
    at = lambda along, across: (cx + dx * along + wx * across, cz + dz * along + wz * across)
    for along in range(-2, 2):                                      # Engine house at the back, cab on the right at the front
        for across in range(-1, 2):
            x, z = at(along, across)
            edge = along in (-2, 1) or across
            d.set(x, top, z, GREY)
            for y in range(top + 1, top + 4):
                if edge:
                    d.set(x, y, z, RED if y == top + 3 else WHITE)
            d.set(x, top + 4, z, slab("polished_deepslate"))
    return at


AX, AZ, ATOP = 30, 58, 50
BX, BZ, BTOP = 27, 20, 52
crane(AX, AZ, MAIN, ATOP, "south")
crane(BX, BZ, MAIN, BTOP, "north")
lattice(AX, ATOP + 1, AZ + 3, "south", 18, tall=4)
lattice(BX, BTOP + 1, BZ - 3, "north", 11, rise=2, walk=False, band=3)

# ------------------------------------------------------------------------------------------------ Flare boom

FZ = 24
lattice(52, MAIN + 1, FZ, "east", 25, tall=4)

d.line(70, MAIN + 18, FZ, 58, MAIN - 1, FZ, RED)
for w in (-1, 1):                                                   # Struts from the decks below
    d.line(66, MAIN + 14, FZ + w, 58, PIPES, FZ + w, WHITE)
for i in range(1, 25):                                              # The gas pipe goes up beside the steps, under the walkers' hands
    d.set(52 + i, MAIN + i, FZ, "waxed_cut_copper")
TIP = MAIN + 24
d.box(76, TIP, FZ - 2, 78, TIP, FZ + 2, lambda x, y, z: RED if x == 78 or abs(z - FZ) == 2 else GRATE)
d.clear(76, TIP + 1, FZ - 2, 78, TIP + 8, FZ + 2)
for z in (FZ - 2, FZ + 2):
    d.box(76, TIP + 1, z, 77, TIP + 1, z, BARS)
    d.box(78, TIP + 1, z, 78, TIP + 5, z, "polished_basalt[axis=y]")
    d.box(78, TIP + 6, z, 78, TIP + 7, z, BLACK)
    d.set(78, TIP + 8, z, BARS)
d.box(78, TIP + 1, FZ - 1, 78, TIP + 1, FZ + 1, BARS)
d.set(76, TIP + 2, FZ - 2, LAMP)

# ------------------------------------------------------------------------------------------------ Boat landing and the hanging stair

d.box(38, 1, 57, 54, 1, 67, lambda x, y, z: None if math.hypot(x - 48, z - 52) <= SKIN else DARK if x in (38, 54) or z == 67 else "spruce_planks" if (x + z) % 7 else "stripped_spruce_log[axis=z]")
for x in (38, 42, 48, 54):
    d.box(x, -5, 67, x, 2, 67, lambda x, y, z: BLACK if y >= -1 else leg_paint(x, y, z))
    tube((x, -3, 66), (48, -9, 57), 0.6, brace_paint, over=False)
d.box(44, 1, 67, 46, 1, 67, stairs(STEEL, "north"))                 # Down to the boats, and out of the water
d.box(44, 0, 68, 46, 0, 68, stairs(STEEL, "north"))
d.box(44, -1, 68, 46, -1, 68, DARK)
d.box(44, 0, 67, 46, 0, 67, DARK)
for x in (40, 50, 52):
    d.set(x, 2, 67, "polished_blackstone_wall")
for x, z in ((38, 62), (54, 62)):
    d.set(x, 2, z, BARS)
    d.set(x, 2, z - 1, BARS)
d.arrival(45, 2, 66)
TOWER = [(7, "E"), (13, "W"), (18, "E"), (25, "W"), (32, "E"), (39, "W")]
for y, end in TOWER:
    x1, x2 = (41, 42) if end == "W" else (49 if y == 7 else 48 if y == 18 else 50, 51)
    reach = {7: 58, 13: 62, 18: 59, 25: 62, 32: 60, 39: 62}[y]
    d.box(x1, y, reach, x2, y, 65, lambda x, y, z: None if y < 24 and math.hypot(x - 48, z - 52) <= SKIN else GREY if x in (41, 51) or z == 65 else GRATE)
    for z in range(62, 66):
        soft(40 if end == "W" else 52, y + 1, z, BARS)
        soft(40 if end == "W" else 52, y, z, GREY)
    for x in range(x1, x2 + 1):
        soft(x, y + 1, 66, BARS)
        soft(x, y, 66, GREY)
steps(43, 2, 62, "east", 6, sides="")
steps(48, 8, 65, "west", 6, sides="l")
steps(43, 14, 62, "east", 5)
steps(49, 19, 65, "west", 7, sides="l")
steps(43, 26, 62, "east", 7)
steps(49, 33, 65, "west", 7, sides="l")
for x in (40, 52):                                                  # The frame it hangs in
    for z in (61, 66):
        d.box(x, 2 if z == 66 else 3, z, x, MAIN + 1, z, WHITE)
    for y in (13, 25, 39) if x == 40 else (7, 18, 32):
        d.set(x, min(y + 3, MAIN + 1), 66, LAMP)
d.box(40, 1, 66, 40, 2, 66, WHITE)
d.box(52, 1, 66, 52, 2, 66, WHITE)
for y in (7, 13, 18, 25, 32):
    for x in (49, 50):
        soft(x, y + 1, 61, None)
for z in range(58, 62):                                             # Rails where the stair meets the lower catwalk and the cellar deck
    for y in (7, 18):
        soft(52, y + 1, z, BARS)
        soft(52, y, z, GREY)
        if y == 18:
            soft(47, y + 1, z, BARS)
            soft(47, y, z, GREY)
ring_buoy(53, 3, 60, "south")

# ------------------------------------------------------------------------------------------------ Catwalks on the braces

LOW = 7
walk = {(x, z) for x in range(49, 52) for z in range(57, 62)}
for cx, cz in LEGS.values():
    walk |= {(x, z) for x in range(cx - 8, cx + 9) for z in range(cz - 8, cz + 9) if SKIN < math.hypot(x - cx, z - cz) <= 7.3}
walk |= {(x, z) for x in range(23, 43) for z in (48, 49, 50, 28, 29, 30)}
walk |= {(x, z) for z in range(32, 47) for x in (19, 20, 21, 44, 45, 46)}
walk |= {(x, z) for x in range(13, 22) for z in (18, 19)}
on_leg = lambda x, z: any(math.hypot(x - a, z - b) <= SKIN for a, b in LEGS.values())
walk = {(x, z) for x, z in walk if not on_leg(x, z)}
for x, z in walk:
    d.set(x, LOW, z, GRATE)
    if any((x + a, z + b) not in walk and not on_leg(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and not (x in (49, 50, 51) and z > 60):
        d.set(x, LOW, z, GREY)
        soft(x, LOW + 1, z, BARS)
d.box(23, LOW + 1, 49, 24, LOW + 1, 49, None)
for x in (27, 33, 39):                                              # Brackets from the brace to the walk
    for z in (51, 27):
        soft(x, LOW - 1, 49 if z == 51 else 29, GREY)
        soft(x, LOW - 1, 50 if z == 51 else 28, GREY)
ladder(17, LOW + 1, 46, CELLAR, "north")                            # Up to the cellar deck
for x in (16, 18):
    d.set(x, CELLAR + 1, 46, BARS)
# Divers go down here, to the hole in the leg
ladder(17, -14, 20, LOW, "north")
for x in (16, 18):
    d.set(x, LOW + 1, 20, BARS)
    d.set(x, LOW + 2, 20, BARS)
d.set(14, LOW + 1, 19, "barrel[facing=up]")
d.set(20, LOW + 1, 19, LAMP)
d.set(13, LOW + 1, 20, None)

# ------------------------------------------------------------------------------------------------ The flooded leg: a dive, and a long climb inside

for y in range(BOTTOM, MACHINE):
    for cx, cz in LEGS.values():
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                if math.hypot(x - cx, z - cz) <= BORE:
                    d.blocks.pop((x, y, z), None)
NX, NZ = LEGS["nw"]
SEABED_DOOR = -18
d.clear(NX - 1, SEABED_DOOR, NZ - 5, NX + 1, SEABED_DOOR + 3, NZ - 5)
for x in (NX - 2, NX + 2):                                          # Its frame, painted once so that divers find it
    d.box(x, SEABED_DOOR - 1, NZ - 6, x, SEABED_DOOR + 4, NZ - 6, RED)
d.box(NX - 2, SEABED_DOOR - 1, NZ - 6, NX + 2, SEABED_DOOR - 1, NZ - 6, RED)
d.box(NX - 1, SEABED_DOOR + 4, NZ - 6, NX - 1, SEABED_DOOR + 4, NZ - 6, RED)
d.box(NX + 1, SEABED_DOOR + 4, NZ - 6, NX + 1, SEABED_DOOR + 4, NZ - 6, RED)
disc(NX, SEABED_DOOR - 1, NZ, BORE, GREY)
PUMPS = [1, 9, 17]
for y in PUMPS:
    disc(NX, y, NZ, BORE, lambda x, y, z: STEEL if (x + z) % 3 else GREY)
d.clear(NX - 1, 1, NZ - 1, NX + 1, 1, NZ + 1)                       # A round pool in the lowest floor, through which one comes up
d.clear(NX + 1, 1, NZ + 2, NX - 1, 1, NZ + 2)
spiral(NX, NZ, SEABED_DOOR - 1, 17, 2.3, BORE, flooded=True, phase=0.75)
for y in range(SEABED_DOOR, 0):                                     # Pipes down its middle
    d.set(NX - 1, y, NZ - 1, "waxed_cut_copper")
    d.set(NX + 1, y, NZ + 1, WHITE if y % 6 else RED)
for y in range(1, 17):
    d.set(NX - 1, y, NZ - 1, "waxed_cut_copper")
    d.set(NX + 1, y, NZ + 1, WHITE if y % 6 else RED)
for f in (9,):                                                      # Two pumps of different ages
    d.box(NX - 1, f + 1, NZ - 1, NX - 1, f + 2, NZ + 1, "cyan_terracotta")
    d.set(NX - 1, f + 3, NZ, slab("polished_deepslate"))
    d.set(NX, f + 1, NZ, "blast_furnace[facing=east,lit=false]")
    valve(NX, f + 2, NZ)
d.box(NX, 18, NZ - 1, NX + 1, 19, NZ, "green_terracotta")
d.set(NX + 1, 20, NZ - 1, "lightning_rod[facing=up]")
d.set(NX - 1, 18, NZ + 1, "barrel[facing=up]")
d.loot(NX, 10, NZ + 2, "tools", "north")
for y in (7, 15, 22):
    d.set(NX, y, NZ - 4, LAMP)
# From the highest pump room a ladder goes up to the hatch in the machine deck
HATCH = (NX + 4, MACHINE, NZ)

# ------------------------------------------------------------------------------------------------ The dry leg: a lift shaft to the bottom of the sea

EX, EZ = LEGS["ne"]
for y in range(BOTTOM + 2, 1):
    disc(EX, y, EZ, BORE, "air")
for y in (BOTTOM, BOTTOM + 1):
    disc(EX, y, EZ, BORE, GREY if y == BOTTOM else STEEL)
LEVELS = [BOTTOM + 1, -15, 1, CELLAR]
for y in LEVELS[1:]:
    disc(EX, y, EZ, BORE, lambda x, y, z: STEEL if (x + z) % 3 else GREY)
    d.box(EX - 1, y, EZ - 1, EX + 1, y, EZ + 1, "air" if y <= 0 else None)
    if y > 0:
        d.clear(EX - 1, y, EZ - 1, EX + 1, y, EZ + 1)
disc(EX, MACHINE - 1, EZ, BORE, GREY)
spiral(EX, EZ, BOTTOM + 1, CELLAR, 2.3, BORE, phase=0.25, step="smooth_stone")
for y in range(BOTTOM + 2, MACHINE - 1):                            # The cage of the lift, with a door at each landing
    for a in range(-2, 3):
        for b in range(-2, 3):
            if max(abs(a), abs(b)) == 2 and math.hypot(a, b) < 2.3:
                post = (abs(a) == 2 and b == 0) or (abs(b) == 2 and a == 0)
                d.set(EX + a, y, EZ + b, LAMP if post and a and y % 8 == 5 else BARS)
for y in LEVELS:
    for up in (1, 2):
        put_air(EX, y + up, EZ + 2)
        if y < CELLAR and y != LEVELS[0]:
            d.set(EX, y + up, EZ + 2, BARS)
d.box(EX - 1, CELLAR + 1, EZ + 2, EX + 1, CELLAR + 1, EZ + 2, BARS)
d.box(EX - 1, BOTTOM + 1, EZ - 1, EX + 1, BOTTOM + 1, EZ + 1, RED)  # The lift stands at the bottom, and its cable hangs all the way
d.box(EX - 1, BOTTOM + 5, EZ - 1, EX + 1, BOTTOM + 5, EZ + 1, RED)
for a, b in ((-1, -1), (1, -1)):
    d.box(EX + a, BOTTOM + 2, EZ + b, EX + a, BOTTOM + 4, EZ + b, WHITE)
d.box(EX, BOTTOM + 6, EZ, EX, MACHINE - 3, EZ, CHAIN)
d.box(EX - 1, MACHINE - 2, EZ, EX + 1, MACHINE - 2, EZ, DARK)
d.loot(EX, BOTTOM + 2, EZ - 1, "treasure", "south")
# What they kept down there: a desk under a round window onto the sea, valves of the ballast tanks
for a in (-1, 0, 1):
    for side, z in (("north", EZ - 5), ("south", EZ + 5)):
        for up in (3, 4):
            if d.get(EX + a, BOTTOM + up, z):
                d.set(EX + a, BOTTOM + up, z, "tinted_glass" if a else "glass")
d.box(EX + 4, BOTTOM + 2, EZ - 1, EX + 4, BOTTOM + 2, EZ, stairs("polished_deepslate", "east", top=True))
d.set(EX + 4, BOTTOM + 3, EZ - 1, "flower_pot")
d.set(EX + 4, BOTTOM + 3, EZ, "candle[candles=3,lit=false]")
chair(EX + 3, BOTTOM + 2, EZ - 1, "east", "spruce")
d.set(EX + 2, BOTTOM + 2, EZ + 3, "barrel[facing=up]")
for a, b, side in ((-4, -1, "east"), (-4, 1, "east"), (4, 1, "west")):
    valve(EX + a, BOTTOM + 3, EZ + b, side)
d.set(EX + 3, BOTTOM + 5, EZ + 2, LAMP)
d.set(EX - 2, BOTTOM + 5, EZ - 3, LAMP)
for f, a in ((-15, 1), (1, 1)):                                     # A bench with tools, a pump and its wheel at the landings between
    d.set(EX + 3, f + 1, EZ - 2, "smithing_table" if f < 0 else "barrel[facing=up]")
    d.set(EX + 2, f + 1, EZ - 3, "waxed_copper_block")
    d.set(EX + 2, f + 2, EZ - 3, "lightning_rod[facing=up]" if f < 0 else "crimson_trapdoor[facing=north,half=bottom,open=false]")
    d.set(EX + 4, f + 4, EZ, LAMP)
d.box(EX + 5, 3, EZ - 1, EX + 5, 3, EZ + 1, "glass")
d.door(EX, CELLAR + 1, EZ + 5, "north", material="iron", open=True)
d.set(EX, CELLAR + 3, EZ + 5, WHITE)
d.set(EX, CELLAR + 3, EZ + 6, LAMP)
d.set(EX - 1, CELLAR + 2, EZ + 6, "stone_button[facing=south]")

# ------------------------------------------------------------------------------------------------ Cellar deck

def tree(x, z, kind):
    """What stands on top of a well: a stack of valves with its wheels."""
    f = CELLAR
    d.set(x, f + 1, z, GREY)
    d.set(x, f + 2, z, "waxed_copper_block")
    d.set(x, f + 3, z, RED if kind != 1 else YELLOW)
    d.set(x, f + 4, z, "waxed_copper_block" if kind else RED)
    valve(x, f + 5, z)
    for side in ("east", "west") if kind % 2 else ("north", "south"):
        dx, dz = SIDES[side]
        d.set(x + dx, f + 2, z + dz, f"lightning_rod[facing={side}]")
        valve(x + dx, f + 3, z + dz, side)


for i, (x, z) in enumerate(WELLS):
    d.box(x - 1, CELLAR, z - 1, x + 1, CELLAR, z + 1, lambda a, y, b: GREY if (a, b) == (x, z) else None)
    if (x, z) != (WX, WZ):
        tree(x, z, i % 3)
for z in (WZ - 4, WZ, WZ + 4):                                      # Flow lines to the manifold
    x0 = WX + 4 if z != WZ else WX + 2
    run([(x0 + 2, CELLAR + 1, z), (48, CELLAR + 1, z), (48, CELLAR + 3, z)], "waxed_cut_copper" if z == WZ - 4 else "quartz_pillar[axis=x]" if z == WZ + 4 else "polished_basalt[axis=x]")
d.clear(44, CELLAR + 1, WZ, 54, CELLAR + 4, WZ)
d.box(48, CELLAR + 1, WZ - 6, 49, CELLAR + 1, WZ - 3, GREY)
d.box(48, CELLAR + 1, WZ + 3, 49, CELLAR + 1, WZ + 6, GREY)
for z1, z2 in ((33, 36), (42, 45)):
    d.box(48, CELLAR + 2, z1, 48, CELLAR + 3, z2, lambda x, y, z: RED if z % 2 else "quartz_block")
    for z in range(z1, z2 + 1):
        valve(47, CELLAR + 3, z, "west")
        d.box(49, CELLAR + 2, z, 49, MACHINE - 1, z, "polished_basalt[axis=y]" if z % 2 else BARS)

# The bridge to the other platform
d.box(54, CELLAR, 37, 78, CELLAR, 41, lambda x, y, z: WHITE if z in (37, 41) else GRATE if (x - 54) % 6 else GREY)
for z in (37, 41):
    for x in range(55, 79):
        d.set(x, CELLAR + 1, z, BARS)
        d.set(x, CELLAR + 4, z, RED if (x // 4) % 2 else WHITE)
    for x in range(55, 79, 6):
        d.box(x, CELLAR + 1, z, x, CELLAR + 3, z, WHITE)
        if x + 5 < 79:
            d.line(x + 1, CELLAR + 1, z, x + 3, CELLAR + 3, z, WHITE)
            d.line(x + 5, CELLAR + 1, z, x + 3, CELLAR + 3, z, WHITE)
for x in range(55, 79, 6):
    d.box(x, CELLAR + 4, 38, x, CELLAR + 4, 40, WHITE)
    d.set(x, CELLAR + 4, 39, LAMP)
run([(52, CELLAR - 1, 38), (78, CELLAR - 1, 38)], "waxed_cut_copper")
run([(52, CELLAR - 1, 40), (78, CELLAR - 1, 40)], "quartz_pillar[axis=x]")
d.line(54, 11, 39, 66, CELLAR - 2, 39, WHITE)
d.mark(78, CELLAR + 1, 39, "path", "east")

# Divers: a bell on its winch over a hole in the deck, a pressure chamber with bunks, suits on a rack
d.box(26, CELLAR, 22, 30, CELLAR, 26, lambda x, y, z: GREY if x in (26, 30) or z in (22, 26) else None)
d.clear(27, CELLAR - 1, 23, 29, CELLAR, 25)
rail(26, 22, 30, 26, CELLAR, gaps=[(28, 26, 28, 26)])
for y in range(CELLAR + 1, CELLAR + 5):
    for x in range(27, 30):
        for z in range(23, 26):
            if y == CELLAR + 4 or max(abs(x - 28), abs(z - 24)) == 1:
                d.set(x, y, z, YELLOW if y in (CELLAR + 1, CELLAR + 4) or abs(x - 28) + abs(z - 24) == 2 else GLASS)
d.box(27, CELLAR, 23, 29, CELLAR, 25, YELLOW)
d.clear(28, CELLAR + 1, 25, 28, CELLAR + 2, 25)
d.set(28, CELLAR + 5, 24, CHAIN)
d.set(28, CELLAR + 3, 24, LAMP)
d.set(28, CELLAR + 1, 24, slab("polished_deepslate"))
d.box(27, CELLAR + 6, 24, 29, CELLAR + 6, 24, RED)
tube((33, CELLAR + 3, 24), (41, CELLAR + 3, 24), 2.3, WHITE)
d.box(34, CELLAR + 2, 23, 40, CELLAR + 4, 25, None)
d.clear(34, CELLAR + 2, 23, 40, CELLAR + 4, 25)
d.clear(31, CELLAR + 2, 24, 33, CELLAR + 3, 24)
d.box(32, CELLAR + 1, 22, 42, CELLAR + 1, 26, GREY)
d.box(36, CELLAR + 1, 22, 36, CELLAR + 5, 26, lambda x, y, z: RED if d.get(x, y, z) == WHITE else None)
d.set(31, CELLAR + 1, 24, stairs(STEEL, "east"))
d.bed(36, CELLAR + 2, 23, "east", "light_blue")
d.bed(39, CELLAR + 2, 23, "east", "light_gray")
d.bed(36, CELLAR + 2, 25, "east", "light_blue")
d.set(40, CELLAR + 2, 25, "barrel[facing=up]")
d.set(40, CELLAR + 2, 24, "cauldron")
for x in range(32, 41, 2):                                          # Suits, hung up to dry
    d.set(x, CELLAR + 1, 28, "spruce_fence")
    d.set(x, CELLAR + 2, 28, "orange_wool" if x % 4 else "black_wool")
    d.set(x, CELLAR + 3, 28, "waxed_copper_block" if x % 4 else "glass")
# Stores, sump tanks and a welder's corner in the south
tube((24, CELLAR + 4, 47), (41, CELLAR + 4, 47), 1.1, lambda x, y, z: RED if x % 6 == 0 else WHITE)
run([(24, CELLAR + 5, 44), (46, CELLAR + 5, 44)], "waxed_cut_copper")
run([(24, CELLAR + 5, 32), (46, CELLAR + 5, 32)], "polished_basalt[axis=x]")
for x in (26, 32):
    d.cylinder(x + 1, CELLAR + 1, 54, 2.3, CELLAR + 4, "light_blue_terracotta" if x == 26 else "green_terracotta")
    d.cylinder(x + 1, CELLAR + 5, 54, 1.5, CELLAR + 5, slab("smooth_stone"))
    ladder(x + 1, CELLAR + 1, 51, CELLAR + 4, "north")
    run([(x + 1, CELLAR + 5, 54), (x + 1, MACHINE - 1, 54)], "polished_basalt[axis=y]")
d.box(37, CELLAR + 1, 52, 40, CELLAR + 1, 52, "smooth_stone_slab[type=top]")
d.set(37, CELLAR + 2, 52, "grindstone[face=floor,facing=north]")
d.set(39, CELLAR + 2, 52, "anvil[facing=east]")
d.set(40, CELLAR + 1, 54, "barrel[facing=up]")
d.set(40, CELLAR + 2, 54, "barrel[facing=up]")
d.set(39, CELLAR + 1, 54, "barrel[facing=east]")
for x in (36, 37):
    d.box(x, CELLAR + 1, 56, x, CELLAR + 3, 56, "waxed_oxidized_copper_grate" if x == 36 else "red_terracotta")
# In the west somebody fished through the railing
chair(13, CELLAR + 1, 40, "west", "spruce")
d.set(13, CELLAR + 1, 41, "barrel[facing=up]")
d.set(12, CELLAR + 2, 39, "lightning_rod[facing=west]")
d.set(12, CELLAR + 1, 39, "spruce_fence")
d.cylinder(16, CELLAR + 1, 36, 2.3, CELLAR + 4, "light_blue_terracotta")
d.cylinder(20, CELLAR + 1, 43, 1.5, CELLAR + 4, WHITE)
rail(11, 20, 54, 58, CELLAR, gaps=[(54, 38, 54, 40), (48, 58, 51, 58)])
d.clear(54, CELLAR + 1, 38, 54, CELLAR + 3, 40)
ring_buoy(23, CELLAR + 2, 31, "east") if d.get(22, CELLAR + 2, 31) else None
d.set(53, CELLAR + 1, 46, BARS)
steps(24, CELLAR + 1, 33, "east", 7, sides="r")

# ------------------------------------------------------------------------------------------------ Machine deck

def room(x1, z1, x2, z2, f, wall, floor=None, height=6, stripe=None):
    """A room between two decks."""
    d.clear(x1, f + 1, z1, x2, f + height, z2)
    d.walls(x1, f + 1, z1, x2, f + height, z2, wall)
    for x in (x1, x2):
        for z in (z1, z2):
            d.box(x, f + 1, z, x, f + height, z, WHITE)
    if stripe:
        for at in [(x, f + height - 1, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if x in (x1, x2) or z in (z1, z2)]:
            d.set(*at, stripe)
    if floor:
        d.box(x1 + 1, f, z1 + 1, x2 - 1, f, z2 - 1, floor)


def opening(x1, z1, x2, z2, f, height=2):
    d.clear(x1, f + 1, z1, x2, f + height, z2)


def dress(x1, y1, z1, x2, y2, z2, sides=("east", "west")):
    """Covers the sides of a machine with plates, louvres, levers and dials, like a real engine."""
    for side in sides:
        dx, dz = SIDES[side]
        plane = {"east": x2 + 1, "west": x1 - 1, "south": z2 + 1, "north": z1 - 1}[side]
        for y in range(y1, y2 + 1):
            for a in range(z1, z2 + 1) if dx else range(x1, x2 + 1):
                at = (plane, y, a) if dx else (a, y, plane)
                if not empty(*at) or empty(at[0] - dx, at[1], at[2] - dz):
                    continue
                pick = (a * 5 + y * 3) % 8
                d.set(*at, {0: f"iron_trapdoor[facing={side},half=bottom,open=true]", 1: f"waxed_oxidized_copper_trapdoor[facing={side},half=bottom,open=true]",
                            2: f"stone_button[face=wall,facing={side}]", 3: f"iron_trapdoor[facing={side},half=bottom,open=true]", 4: f"lever[face=wall,facing={side}]",
                            5: f"waxed_copper_trapdoor[facing={side},half=bottom,open=true]", 6: f"tripwire_hook[facing={side}]"}.get(pick))


def strip(x1, z1, x2, z2, y, height=1, glass=GLASS):
    d.box(x1, y, z1, x2, y + height - 1, z2, glass)


def lamps(f, places, height=6):
    for x, z in places:
        d.set(x, f + height, z, LAMP)


M = MACHINE
CYAN = "cyan_terracotta"
# The leg head, with the hatch over the flooded leg
room(10, 19, 23, 31, M, CYAN, lambda x, y, z: STEEL if (x + z) % 2 else "smooth_stone", stripe=WHITE)
ladder(NX + 4, 18, NZ, MACHINE - 1, "west")
d.set(*HATCH, "spruce_trapdoor[facing=west,half=bottom,open=false]")
for a, b in ((-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1), (1, 0)):
    d.set(HATCH[0] + a, M, HATCH[2] + b, "yellow_terracotta" if (a + b) % 2 else BLACK)
opening(23, 28, 23, 29, M, 3)
for z in (21, 24, 27):
    strip(10, z, 10, z + 1, M + 3, 2)
for x in (12, 16, 20):
    strip(x, 19, x + 1, 19, M + 3, 2)
for x in (13, 17):                                                  # Two big sea water pumps, standing on their pipes
    d.cylinder(x, M + 1, 22, 1.5, M + 2, RED if x == 13 else GREY)
    d.cylinder(x, M + 3, 22, 1.0, M + 4, WHITE)
    d.set(x, M + 5, 22, slab("polished_deepslate"))
    run([(x, M + 2, 24), (x, M + 2, 28), (x, M + 5, 28), (12, M + 5, 28)], "waxed_cut_copper" if x == 13 else "quartz_pillar[axis=z]")
    valve(x, M + 3, 25)
    d.set(x, M + 1, 26, POST)
d.set(12, M + 1, 30, "barrel[facing=up]")
d.set(11, M + 1, 30, "cauldron")
d.box(15, M + 1, 30, 18, M + 1, 30, stairs("spruce", "south"))
d.box(14, M + 3, 30, 19, M + 3, 30, "tripwire_hook[facing=north]")
lamps(M, [(14, 25), (19, 25)])

# The emergency generator
room(10, 33, 22, 44, M, PLASTER, lambda x, y, z: "red_terracotta" if x in (15, 21) else "smooth_stone", stripe=RED)
opening(22, 37, 22, 38, M, 3)
strip(10, 35, 10, 37, M + 3, 2)
strip(10, 40, 10, 42, M + 3, 2)
d.box(12, M + 1, 36, 14, M + 1, 42, GREY)
d.box(12, M + 2, 37, 14, M + 3, 41, lambda x, y, z: "green_terracotta" if x != 13 else "green_concrete")
d.box(12, M + 4, 38, 14, M + 4, 40, slab("polished_deepslate"))
for z in (37, 39, 41):
    d.set(15, M + 2, z, "blast_furnace[facing=east,lit=false]")
d.box(13, M + 2, 42, 13, M + 2, 42, "waxed_copper_block")
d.box(13, M + 2, 36, 13, M + 3, 36, BARS)
run([(13, M + 4, 41), (13, M + 6, 41)], "polished_basalt[axis=y]")
d.box(17, M + 1, 34, 21, M + 3, 34, lambda x, y, z: PALE if y == M + 3 else WHITE if x % 2 else PALE)
for x in (17, 19, 21):
    d.set(x, M + 2, 34, "observer[facing=north]")
d.box(18, M + 1, 42, 20, M + 1, 42, stairs("polished_deepslate", "north", top=True))      # The console that starts it
d.set(18, M + 2, 42, "lever[face=floor,facing=north]")
d.set(19, M + 2, 42, "daylight_detector")
d.set(20, M + 2, 42, "stone_button[face=floor,facing=north]")
d.box(17, M + 1, 43, 21, M + 3, 43, lambda x, y, z: PALE if y != M + 3 else LAMP if x % 2 else WHITE)
d.mark(19, M + 1, 42, "switch", "south", 0)
chair(19, M + 1, 40, "south", "spruce")
d.set(11, M + 1, 34, "red_concrete")
d.set(11, M + 2, 34, "barrel[facing=up]")
lamps(M, [(18, 38), (12, 34)])

# The workshop
room(10, 47, 22, 60, M, CYAN, lambda x, y, z: "spruce_planks" if 13 <= x <= 19 and 50 <= z <= 57 else "smooth_stone", stripe=WHITE)
opening(22, 52, 22, 53, M, 3)
opening(15, 47, 16, 47, M, 3)
for x in (12, 16):
    strip(x, 60, x + 2, 60, M + 3, 2)
for z in (50, 55):
    strip(10, z, 10, z + 2, M + 3, 2)
d.box(11, M + 1, 50, 11, M + 1, 57, lambda x, y, z: stairs("spruce", "west", top=True))
for z, block in ((50, "grindstone[face=floor,facing=east]"), (52, "anvil[facing=north]"), (54, "flower_pot"), (56, "stonecutter[facing=east]")):
    d.set(11, M + 2, z, block)
d.box(15, M + 1, 53, 17, M + 1, 54, "smithing_table")
d.set(15, M + 2, 53, "spruce_pressure_plate")
d.set(17, M + 2, 54, "candle[candles=2,lit=false]")
d.box(12, M + 1, 59, 14, M + 1, 59, "barrel[facing=north]")
d.set(12, M + 2, 59, "barrel[facing=north]")
d.set(18, M + 1, 59, "crafting_table")
d.set(19, M + 1, 59, "anvil[facing=west]")
d.loot(20, M + 1, 59, "tools", "north")
d.set(21, M + 3, 56, "target")                                      # Darts, and a mug on the barrel where one stands to throw
d.box(21, M + 1, 55, 21, M + 4, 57, lambda x, y, z: "spruce_planks" if d.get(x, y, z) is None else None)
d.set(18, M + 1, 57, "barrel[facing=up]")
d.set(18, M + 2, 57, "flower_pot")
for x in range(12, 21, 2):
    d.set(x, M + 3, 48, "tripwire_hook[facing=south]")
d.box(18, M + 1, 48, 20, M + 1, 48, stairs("spruce", "south", top=True))
d.set(13, M + 1, 48, "loom[facing=south]")
lamps(M, [(14, 52), (18, 56), (14, 57)])

# Four generators, whose chimneys go up the north side
for i, x in enumerate((29, 36, 43, 50)):
    d.clear(x - 2, M + 1, 19, x + 2, M + 5, 29)
    d.box(x - 1, M + 1, 20, x + 1, M + 1, 28, GREY)
    d.box(x - 1, M + 2, 21, x + 1, M + 3, 26, lambda a, y, z: "light_blue_terracotta" if a != x and z % 2 else DARK if a == x and y == M + 2 else "light_blue_terracotta" if z % 3 else WHITE)
    d.box(x, M + 4, 21, x, M + 4, 26, lambda a, y, z: "polished_deepslate" if z % 2 else "waxed_copper_block")
    for a, side in ((x - 1, "west"), (x + 1, "east")):
        d.box(a, M + 4, 21, a, M + 4, 26, stairs("polished_deepslate", opposite(side)))
    tube((x, M + 3, 27), (x, M + 3, 28), 1.1, RED if i != 2 else "waxed_copper_block")
    d.set(x, M + 3, 29, "observer[facing=south]")
    dress(x - 1, M + 2, 21, x + 1, M + 3, 26)
    d.set(x + 2, M + 1, 29, "lectern[facing=south]")
    # Exhaust
    run([(x, M + 5, 21), (x, M + 5, 15)], "polished_basalt[axis=z]")
    tube((x, M + 4, 15), (x, MAIN + 10, 15), 1.1, lambda a, y, b: BLACK if y > MAIN + 8 else WHITE if y > MAIN + 6 else PALE)
    d.set(x, MAIN + 10, 15, None)
    for y in (M + 7, MAIN):
        d.box(x, y, 16, x, y, 17, GREY)
d.box(25, M + 1, 18, 55, M + 1, 18, "iron_trapdoor[facing=south,half=bottom,open=true]")
d.box(25, M + 2, 17, 56, M + 5, 17, lambda x, y, z: WHITE if x % 7 == 4 else None if any(abs(x - a) <= 1 and y > M + 3 for a in (29, 36, 43, 50)) else "waxed_oxidized_copper_grate" if y < M + 5 else CYAN)
d.box(25, M + 1, 17, 56, M + 1, 17, CYAN)
lamps(M, [(x, 24) for x in (26, 33, 40, 46, 54)] + [(x, 31) for x in (29, 43, 52)])

# Three mud pumps in the south
for i, x in enumerate((27, 33, 38)):
    w = "red_terracotta" if i != 1 else "yellow_terracotta"
    d.box(x - 1, M + 1, 50, x + 1, M + 1, 58, GREY)
    d.box(x - 1, M + 2, 50, x + 1, M + 3, 54, w)
    d.box(x - 1, M + 4, 51, x + 1, M + 4, 53, slab("polished_deepslate"))
    for a in (-1, 1):
        d.box(x + a, M + 2, 55, x + a, M + 2, 57, "waxed_cut_copper")
        d.set(x + a, M + 3, 57, "lightning_rod[facing=up]")
    d.cylinder(x, M + 2, 57, 0.5, M + 4, WHITE)
    run([(x, M + 5, 57), (x, M + 5, 48)], "polished_basalt[axis=z]")
    d.box(x, M + 2, 50, x, M + 3, 54, "waxed_copper_grate")
    dress(x - 1, M + 2, 50, x + 1, M + 3, 54, ("east", "west", "north"))
run([(26, M + 5, 48), (40, M + 5, 48), (40, M + 5, 44)], "polished_basalt[axis=x]")
run([(40, M + 1, 46), (40, M + 5, 46)], BARS)

# Separators and compressors in the east
def vessel(x, y, z1, z2, r, colour, band=RED):
    """A lying tank with round ends, on saddles."""
    tube((x, y, z1), (x, y, z2), r, lambda a, b, c: band if c in (z1 + 2, z2 - 2) else colour)
    for z in (z1 + 2, z2 - 2):
        low = int(y - r)
        d.box(x - 1, M + 1, z, x + 1, max(M + 1, low), z, GREY)


vessel(49, M + 4, 35, 45, 2.3, WHITE)
vessel(54, M + 2, 34, 45, 1.5, "green_terracotta", WHITE)
vessel(54, M + 5, 35, 43, 1.1, PALE)
run([(49, M + 7, 38), (54, M + 7, 38)], "waxed_cut_copper")
for z in (36, 44):
    d.set(46, M + 4, z, LAMP) if d.get(47, M + 4, z) else None
for x in (46, 52):
    d.box(x, M + 1, 50, x + 2, M + 1, 57, GREY)
    d.box(x, M + 2, 50, x + 2, M + 3, 53, "light_gray_terracotta" if x == 46 else "orange_terracotta")
    tube((x + 1, M + 3, 54), (x + 1, M + 3, 57), 1.1, WHITE)
    d.set(x + 1, M + 4, 51, "waxed_copper_block")
    valve(x + 1, M + 5, 51)
    run([(x + 1, M + 5, 55), (x + 1, M + 6, 55)], "polished_basalt[axis=y]")
    dress(x, M + 2, 50, x + 2, M + 3, 53, ("east", "west", "north"))
d.set(49, M + 4, 52, LAMP)
d.box(49, M + 5, 52, 49, M + 6, 52, BARS)
# Pipes of every size under the ceiling, over the walks
run([(25, M + 5, 30), (53, M + 5, 30)], "quartz_pillar[axis=x]")
run([(25, M + 5, 32), (45, M + 5, 32), (45, M + 5, 47), (55, M + 5, 47)], "waxed_cut_copper")
run([(32, M + 5, 33), (32, M + 5, 46)], "polished_basalt[axis=z]")
run([(24, M + 5, 47), (24, M + 5, 60)], "waxed_cut_copper")
run([(43, M + 1, 58), (43, M + 6, 58)], "waxed_cut_copper")
valve(43, M + 3, 59, "south")
d.box(58, M, 47, 62, M, 56, lambda x, y, z: RED if x == 62 or z in (47, 56) else GRATE)      # A shelf for what the crane brings
for z in (47, 56):
    d.line(62, M - 1, z, 57, M - 6 + 2, z, WHITE)
rail(58, 47, 62, 56, M, gaps=[(58, 48, 58, 55)])
d.box(59, M + 1, 49, 61, M + 2, 51, lambda x, y, z: "spruce_planks" if (x + y + z) % 3 else "stripped_spruce_log[axis=x]")
d.set(60, M + 3, 50, "spruce_slab[type=bottom]")
d.set(59, M + 1, 54, "barrel[facing=up]")
rail(8, 17, 57, 61, M, gaps=[(41, 61, 42, 61), (57, 48, 57, 55)])
d.clear(57, M + 1, 48, 57, M + 2, 55)
for z in (35, 42, 56):
    ring_buoy(23, M + 2, z, "east")
steps(30, M + 1, 45, "west", 7, sides="l")
d.box(24, M + 1, 46, 25, M + 1, 46, None)

# ------------------------------------------------------------------------------------------------ Pipe deck

P = PIPES
room(7, 21, 20, 31, P, WHITE, "smooth_stone", stripe=CYAN)          # Drinking water and fresh air
room(7, 33, 20, 44, P, WHITE, lambda x, y, z: "quartz_block" if (x + z) % 2 else PALE, stripe=CYAN)   # Provisions
room(7, 46, 20, 57, P, WHITE, "spruce_planks", stripe=CYAN)        # Ropes, paint and rain clothes
for z in (26, 51):
    opening(20, z, 20, z + 1, P, 3)
d.door(20, P + 1, 38, "west", "spruce")
for z in range(23, 57, 4):
    if z % 11 != 0:
        strip(7, z, 7, z + 1, P + 3, 2)
for cz in (24, 28):
    d.cylinder(11, P + 1, cz, 1.5, P + 4, "light_blue_terracotta")
    d.cylinder(15, P + 1, cz, 1.5, P + 4, "light_blue_terracotta" if cz == 24 else WHITE)
    run([(11, P + 5, cz), (18, P + 5, cz), (18, P + 2, cz)], "waxed_cut_copper")
    valve(18, P + 1, cz)
d.box(8, P + 1, 30, 12, P + 2, 30, "waxed_oxidized_copper_grate")
lamps(P, [(13, 26), (19, 24)])
d.walls(8, P + 1, 34, 13, P + 4, 43, "snow_block")                  # The cold store inside the provisions
d.box(8, P + 5, 34, 13, P + 5, 43, "snow_block")
d.clear(9, P + 1, 35, 12, P + 4, 42)
d.box(9, P, 35, 12, P, 42, "packed_ice")
d.door(13, P + 1, 39, "west", "iron", open=True)
for z in range(35, 42, 2):
    d.set(9, P + 4, z, CHAIN)
    d.set(9, P + 3, z, "stripped_mangrove_log[axis=y]")
    d.set(12, P + 1, z if z != 39 else 41, "barrel[facing=up]")
d.set(11, P + 4, 38, LAMP)
d.box(15, P + 1, 34, 19, P + 1, 34, "barrel[facing=south]")
d.box(15, P + 2, 34, 17, P + 2, 34, "barrel[facing=south]")
d.box(15, P + 1, 43, 18, P + 1, 43, lambda x, y, z: "hay_block" if x % 2 else "pumpkin")
d.set(16, P + 2, 43, "melon")
d.set(19, P + 1, 41, "brown_wool")
d.set(19, P + 1, 42, "brown_wool")
d.set(19, P + 2, 42, "white_wool")
lamps(P, [(16, 38)])
for i, z in enumerate(range(47, 57, 2)):                            # Paint on shelves, and oilskins on hooks
    colour = ("red", "white", "orange", "light_gray", "yellow")[i]
    d.set(8, P + 1, z, f"{colour}_concrete")
    d.set(8, P + 2, z, "spruce_slab[type=bottom]")
    d.set(8, P + 2, z + 1, "spruce_slab[type=bottom]")
    d.set(8, P + 1, z + 1, "cauldron" if i % 2 else "barrel[facing=east]")
for x in range(11, 19, 2):
    d.box(x, P + 2, 56, x, P + 3, 56, "yellow_wool" if x % 4 == 1 else "orange_wool")
d.box(12, P + 1, 49, 13, P + 1, 50, "brown_wool")
d.set(12, P + 2, 49, "brown_carpet")
d.box(16, P + 1, 48, 17, P + 1, 48, "barrel[facing=south]")
lamps(P, [(14, 52)])

# Mud tanks: one walks over them on gratings
for i, x in enumerate((25, 31, 37)):
    d.box(x, P + 1, 21, x + 5, P + 2, 28, GREY)
    d.box(x + 1, P + 2, 22, x + 4, P + 2, 27, "mud" if i != 1 else "packed_mud")
    d.box(x + 1, P + 3, 24, x + 4, P + 3, 25, GRATE)
    d.box(x + 2, P + 4, 24, x + 3, P + 4, 24, "light_blue_terracotta")
    d.set(x + 2, P + 5, 24, slab("polished_deepslate"))
d.box(25, P + 3, 28, 42, P + 3, 29, GRATE)
d.box(25, P + 3, 21, 42, P + 3, 21, GRATE)
d.box(25, P + 1, 29, 42, P + 2, 29, lambda x, y, z: GREY if x % 6 == 1 else None)
steps(46, P + 1, 28, "west", 3, sides="")
for x in range(25, 43):
    soft(x, P + 4, 21, BARS) if x % 6 else None
for z in (21, 25):                                                  # Shakers that sift the stones out
    d.box(44, P + 1, z, 48, P + 1, z + 2, GREY)
    d.box(44, P + 2, z, 48, P + 2, z + 2, lambda x, y, z: "waxed_oxidized_copper_grate" if x < 47 else RED)
    d.set(47, P + 3, z + 1, "waxed_copper_block")
# Racks
def rack(x1, x2, z1, z2, heights, blocks, axis="x"):
    for i, z in enumerate(range(z1, z2 + 1)):
        for y in range(heights[i % len(heights)]):
            d.box(x1, P + 1 + y, z, x2, P + 1 + y, z, f"{blocks[(i // 3) % len(blocks)]}[axis={axis}]")
    for x in (x1 + 2, x2 - 2):
        for z in (z1 - 1, z2 + 1):
            d.box(x, P + 1, z, x, P + 3, z, RED)


rack(26, 46, 49, 51, (2, 3, 2), ("polished_basalt",))
rack(26, 46, 54, 57, (1, 3, 2, 2), ("quartz_pillar", "stripped_dark_oak_log"))
d.box(36, P + 1, 52, 38, P + 1, 53, RED)
d.box(54, P + 1, 48, 57, P + 1, 48, GREY)
for z in range(49, 58, 2):
    for x in (54, 56):
        d.box(x, P + 1, z, x, P + 2, z, "orange_terracotta" if (x + z) % 3 else "light_blue_terracotta")
# Pipes along the ceiling, over the walk in the middle
for i, block in enumerate(("waxed_cut_copper", "quartz_pillar[axis=x]", "polished_basalt[axis=x]")):
    run([(25, MAIN - 2, 30 + i), (51, MAIN - 2, 30 + i)], block)
tube((33, MAIN - 3, 46), (50, MAIN - 3, 46), 1.1, lambda x, y, z: RED if x % 7 == 0 else PALE)
run([(32, MAIN - 2, 48), (50, MAIN - 2, 48)], "waxed_cut_copper")
for x in (46, 48, 50):                                              # A wall of pipes going down to the separators
    d.box(x, P + 1, 33, x, P + 5, 33, "waxed_cut_copper" if x == 48 else "polished_basalt[axis=y]")
    valve(x, P + 3, 34, "south")
d.box(45, P + 1, 36, 48, P + 2, 42, lambda x, y, z: "light_gray_terracotta" if x in (45, 48) else WHITE)
d.box(45, P + 3, 36, 48, P + 3, 42, slab("smooth_stone"))
rail(6, 19, 58, 59, P, gaps=[(50, 59, 51, 59)])
steps(30, P + 1, 34, "west", 7, sides="")
lamps(P, [(25, 47), (33, 47), (41, 47), (49, 47), (28, 31), (52, 30), (52, 56)])

# ------------------------------------------------------------------------------------------------ Main deck

# Three silos that start on the pipe deck
for z in (33, 38, 43):
    d.cylinder(54, P + 1, z, 2.3, MAIN + 9, lambda x, y, z: RED if y == MAIN + 8 else WHITE)
    d.cylinder(54, MAIN + 10, z, 1.5, MAIN + 10, PALE)
    d.set(54, MAIN + 11, z, LAMP if z == 38 else "lightning_rod[facing=up]")
d.box(53, MAIN + 11, 34, 53, MAIN + 11, 42, None)
ladder(51, MAIN + 1, 38, MAIN + 9, "west")
d.box(51, MAIN + 10, 33, 51, MAIN + 10, 43, None)
# The drum that feeds the flare
d.cylinder(53, MAIN + 1, 20, 1.5, MAIN + 7, lambda x, y, z: RED if y == MAIN + 6 else WHITE)
d.cylinder(53, MAIN + 8, 20, 0.5, MAIN + 8, RED)
run([(53, MAIN + 4, 22), (53, MAIN + 4, 23)], "waxed_cut_copper")
# A box of an office for those who read the mud, with its samples
room(33, 18, 41, 23, MAIN, WHITE, "spruce_planks", height=4, stripe=CYAN)
d.box(33, MAIN + 5, 18, 41, MAIN + 5, 23, slab("polished_deepslate"))
d.door(38, MAIN + 1, 23, "north", "spruce")
strip(34, 23, 36, 23, MAIN + 2, 2)
strip(35, 18, 39, 18, MAIN + 2, 2)
d.box(34, MAIN + 1, 19, 38, MAIN + 1, 19, stairs("spruce", "north", top=True))
d.set(35, MAIN + 2, 19, "brewing_stand")
d.set(37, MAIN + 2, 19, "flower_pot")
chair(36, MAIN + 1, 20, "north", "spruce")
for y in (1, 2, 3):
    d.box(40, MAIN + y, 19, 40, MAIN + y, 22, lambda x, y, z: ("stone", "granite", "sandstone", "tuff", "calcite", "deepslate", "andesite")[(y * 3 + z) % 7] if y != MAIN + 2 else "chiseled_bookshelf[facing=west]")
d.set(36, MAIN + 4, 21, LAMP)
# Containers
def container(x, y, z, colour, along="x", open_end=False, long=6):
    w, l = (long - 1, 2) if along == "x" else (2, long - 1)
    for a in range(w + 1):
        for b in range(l + 1):
            for c in range(3):
                edge = a in (0, w) or b in (0, l)
                if edge or c in (0, 2):
                    rib = (a if along == "x" else b) % 2
                    d.set(x + a, y + c, z + b, f"{colour}_concrete" if rib or c != 1 else f"{colour}_terracotta")
    if open_end:
        put = (lambda c: (x + w, y + c, z + 1)) if along == "x" else (lambda c: (x + 1, y + c, z + l))
        for c in (0, 1):
            d.clear(*put(c), *put(c))


container(45, MAIN + 1, 58, "blue")
container(45, MAIN + 1, 54, "orange", long=7)
container(45, MAIN + 4, 58, "white")
container(33, MAIN + 1, 26, "green", long=7)
container(44, MAIN + 1, 18, "red", long=6)
container(44, MAIN + 4, 18, "light_gray", long=6)
container(45, MAIN + 1, 22, "cyan", long=5)
# The pipe ramp, from the racks up to the drill floor
for i in range(7):
    for x in range(WX - 1, WX + 2):
        d.set(x, DRILL - i, WZ + 10 + i, stairs("polished_deepslate", "north"))
        soft(x, DRILL - i - 1, WZ + 10 + i, GREY)
    for x in (WX - 2, WX + 2):
        d.set(x, DRILL - i, WZ + 10 + i, RED)
        soft(x, DRILL - i - 1, WZ + 10 + i, RED)
d.box(WX - 2, MAIN + 1, WZ + 17, WX - 2, MAIN + 1, WZ + 21, RED)
d.box(WX + 2, MAIN + 1, WZ + 17, WX + 2, MAIN + 1, WZ + 21, RED)
d.box(WX - 1, MAIN + 1, WZ + 18, WX - 1, MAIN + 1, WZ + 21, "polished_basalt[axis=z]")
# Half a court, its basket under the crane
d.box(22, MAIN, 24, 29, MAIN, 32, lambda x, y, z: WHITE if x in (22, 29) or z == 32 or (z == 28 and 24 <= x <= 27) or (x in (24, 27) and z < 28) else "green_terracotta")
d.box(25, MAIN + 1, 23, 25, MAIN + 3, 23, POST)
d.box(24, MAIN + 4, 23, 26, MAIN + 5, 23, WHITE)
d.set(25, MAIN + 4, 24, "hopper[facing=down,enabled=true]")
# Steps up to the drill floor, west and east
for x1, z, facing, x2 in ((27, 44, "north", 28), (49, 34, "south", 48)):
    steps(x1, MAIN + 1, z, facing, 7, sides="")
    top = z - 7 if facing == "north" else z + 7
    d.box(27 if x1 == 27 else 48, DRILL, min(top, top + (-1 if facing == "north" else 1)), 28 if x1 == 27 else 49, DRILL, max(top, top + (-1 if facing == "north" else 1)), GREY)
d.box(26, DRILL + 1, 36, 26, DRILL + 1, 43, None)
# Railings, with gates for boats, stairs and the flare boom
def main_rail():
    for x in range(3, 59):
        for z in range(15, 64):
            if d.get(x, MAIN, z) is None:
                continue
            out = any(d.get(x + a, MAIN, z + b) is None for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            shaft = abs(x - WX) < 6 and abs(z - WZ) < 6 or 22 <= x <= 31 and 32 <= z <= 36
            if out and not shaft and not (x in (41, 42) and z > 60) and not any(a <= x <= a + 1 and (z < 17 or z > 61) for a in (8, 19)):
                soft(x, MAIN + 1, z, BARS)


main_rail()
# ------------------------------------------------------------------------------------------------ Lifeboats

def lifeboat(x, z, north):
    """Nine blocks of bright orange hull, with a seat for everybody. Its door is on the side of the platform."""
    f = MAIN
    hull = {-1: (1, 7, 1, 3), 0: (0, 8, 0, 4), 1: (0, 8, 0, 4), 2: (0, 8, 0, 4), 3: (1, 7, 0, 4), 4: (2, 6, 1, 3)}
    for up, (a1, a2, b1, b2) in hull.items():
        for a in range(a1, a2 + 1):
            for b in range(b1, b2 + 1):
                if a in (0, 8) and b in (0, 4):
                    continue
                inside = 1 <= a <= 7 and 1 <= b <= 3 and up in (1, 2)
                d.set(x + a, f + up, z + b, None if inside else WHITE if up == 0 else ORANGE)
    d.box(x + 1, f + 1, z + 1, x + 7, f + 2, z + 3, None)
    d.clear(x + 1, f + 1, z + 1, x + 7, f + 2, z + 3)
    side = z + 4 if north else z
    d.clear(x + 4, f + 1, side, x + 5, f + 2, side)
    for a in (2, 6):
        d.set(x + a, f + 2, z if north else z + 4, "glass")
    back = z + 1 if north else z + 3
    d.box(x + 1, f + 1, back, x + 6, f + 1, back, stairs("acacia", "north" if north else "south"))
    d.set(x + 7, f + 1, z + 2, "lever[face=floor,facing=west]")
    d.set(x + 8, f + 2, z + 2, "glass")
    d.box(x + 5, f + 5, z + 1, x + 6, f + 5, z + 3, "orange_stained_glass")


def davit(x, z, north, drop=None):
    """Two bent arms that hold a boat, or what is left of them when it is gone."""
    edge, mid = (z + 5, z + 2) if north else (z - 1, z + 2)
    for a in (1, 7):
        d.box(x + a, MAIN + 1, edge, x + a, MAIN + 6, edge, WHITE)
        for b in range(min(edge, mid), max(edge, mid) + 1):
            d.set(x + a, MAIN + 7, b, WHITE)
        low = MAIN + 5 if drop is None else drop
        if drop is not None or d.get(x + a, MAIN + 4, mid) is None:
            low = low if drop is not None else MAIN + 4
        d.box(x + a, low, mid, x + a, MAIN + 6, mid, CHAIN)
    d.box(x + 2, MAIN + 7, edge, x + 6, MAIN + 7, edge, WHITE)
    d.set(x + 4, MAIN + 7, edge, LAMP)


lifeboat(4, 10, True)
lifeboat(4, 64, False)
lifeboat(15, 64, False)
davit(4, 10, True)
davit(4, 64, False)
davit(15, 64, False)
davit(15, 10, True, drop=24)                                        # This boat left
d.loot(10, MAIN + 1, 67, "warehouse", "north")
for x, z, s in ((13, 16, "north"), (13, 62, "south")):
    d.box(x, MAIN + 1, z, x, MAIN + 2, z, WHITE)
    d.set(x, MAIN + 2, z + (1 if z == 16 else -1), f"orange_wall_banner[facing={opposite(s)}]")

# ------------------------------------------------------------------------------------------------ Drill floor

F = DRILL
d.box(WX - 2, F, WZ - 2, WX + 2, F, WZ + 2, lambda x, y, z: RED if max(abs(x - WX), abs(z - WZ)) == 2 else DARK)
d.box(WX, F + 1, WZ, WX, F + 20, WZ, "polished_basalt[axis=y]")
d.box(WX - 1, F + 1, WZ, WX - 1, F + 1, WZ, slab("polished_deepslate"))
d.box(WX + 1, F + 1, WZ, WX + 1, F + 1, WZ, slab("polished_deepslate"))
d.box(WX - 1, F + 21, WZ - 1, WX + 1, F + 24, WZ + 1, lambda x, y, z: BLACK if y == F + 22 else YELLOW if x != WX or z != WZ else DARK)
for a in (-1, 1):                                                   # The ropes up to the crown
    for b in (-1, 1):
        d.box(WX + a, F + 25, WZ + b, WX + a, CROWN - 3, WZ + b, CHAIN)
for a in range(-5, -2):                                             # Pipes standing ready
    for b in range(-4, 3):
        if (a + b) % 2 == 0:
            d.box(WX + a, F + 1, WZ + b, WX + a, F + 15, WZ + b, POST)
d.box(WX + 4, F + 1, WZ - 5, WX + 5, F + 2, WZ - 5, RED)            # The winch
d.box(WX - 2, F + 1, WZ - 5, WX + 1, F + 2, WZ - 4, "polished_basalt[axis=x]")
for x in (WX - 3, WX + 2):
    d.box(x, F + 1, WZ - 6, x, F + 3, WZ - 3, RED)
d.clear(WX + 3, F + 1, WZ - 6, WX + 5, F + 4, WZ - 3)
d.box(WX + 5, F + 1, WZ + 2, WX + 5, F + 1, WZ + 4, stairs("spruce", "east"))   # A bench where they waited for the next pipe
d.set(WX + 5, F + 1, WZ + 5, "barrel[facing=up]")
d.set(WX + 5, F + 2, WZ + 5, "flower_pot")
# The cabin of the driller, beside the floor
d.box(23, F, 29, 28, F, 35, lambda x, y, z: RED if x == 23 or z in (29, 35) else STEEL)
for x, z in ((23, 29), (23, 35)):
    d.box(x, MAIN + 1, z, x, F - 1, z, WHITE)
room(23, 29, 28, 35, F, WHITE, "spruce_planks", height=4, stripe=RED)
d.box(22, F + 5, 28, 28, F + 5, 36, slab("polished_deepslate"))
strip(28, 30, 28, 32, F + 2, 2)
strip(23, 31, 23, 33, F + 2, 2)
strip(25, 29, 26, 29, F + 2, 2)
d.door(28, F + 1, 34, "west", "spruce")
d.box(27, F + 1, 30, 27, F + 1, 32, stairs("polished_deepslate", "east", top=True))
d.set(27, F + 2, 30, "lever[face=floor,facing=west]")
d.set(27, F + 2, 32, "lever[face=floor,facing=west]")
chair(26, F + 1, 31, "east", "spruce")
d.set(24, F + 1, 30, "barrel[facing=up]")
d.set(24, F + 2, 30, "flower_pot")
d.box(24, F + 1, 34, 24, F + 2, 34, "spruce_planks")
d.set(25, F + 1, 34, "cauldron")
d.set(25, F + 4, 32, LAMP)
for x in range(WX - 9, WX + 10):                                    # Its railing
    for z in range(WZ - 9, WZ + 10):
        if max(abs(x - WX), abs(z - WZ)) == 9 and not (abs(x - WX) <= 1 and z > WZ) and not (x == 29 and (36 <= z <= 37 or 31 <= z <= 34)) and not (x == 47 and 41 <= z <= 42):
            soft(x, F + 1, z, BARS)
d.box(29, F + 1, 35, 29, F + 1, 35, None)
d.box(26, F + 1, 36, 26, F + 1, 37, BARS)
d.box(26, F, 36, 26, F, 37, GREY)
d.box(50, F + 1, 41, 50, F + 1, 42, BARS)
d.box(50, F, 41, 50, F, 42, GREY)
d.box(48, F + 1, 43, 49, F + 1, 43, BARS)
d.box(48, F, 43, 49, F, 43, GREY)
# The way up: a ladder inside the derrick, with places to rest
TOPS = [F + 9, F + 17, F + 25, F + 33]
for y in TOPS:
    h = spread(y) - 1
    for x in range(WX - h, WX + h + 1):
        for z in range(WZ - h, WZ + h + 1):
            if (z <= WZ - 1 or y == F + 17) and not (abs(x - WX) <= 1 and abs(z - WZ) <= 1):
                soft(x, y, z, GRATE)
                if z == WZ - 1 and y != F + 17 and abs(x - WX) > 1:
                    soft(x, y + 1, z, BARS) if x != WX + 2 else None
    d.set(WX - h + 1, y + 1, WZ - h, LAMP)
ladder(WX + 2, F + 1, WZ - 1, CROWN - 2, "south", back=PALE)
for y in TOPS:
    d.clear(WX + 2, y + 1, WZ, WX + 2, y + 1, WZ) if d.get(WX + 2, y + 1, WZ) == BARS else None
# The racking board: a man stood here all shift and tied up the pipes
B = F + 17
d.set(WX - 1, B + 1, WZ + 3, "barrel[facing=up]") if spread(B) > 4 else None
chair(WX + 3, B + 1, WZ + 3, "west", "spruce") if spread(B) > 4 else None
# The crown
C = CROWN - 2
for a in (-1, 1):
    for y in range(C + 1, C + 6):
        for b in range(-2, 3):
            if math.hypot(y - C - 3, b) <= 2.3:
                d.set(WX + a, y, WZ + b, YELLOW if math.hypot(y - C - 3, b) > 1.5 else DARK)
d.box(WX - 2, C + 3, WZ, WX + 2, C + 3, WZ, "polished_basalt[axis=x]")
d.set(WX + 2, C + 1, WZ, None)
d.clear(WX + 2, C + 1, WZ - 1, WX + 3, C + 3, WZ + 2)
d.loot(WX - 3, C + 1, WZ + 3, "treasure", "north")
d.box(WX, C + 4, WZ, WX, C + 7, WZ, WHITE)
d.set(WX, C + 8, WZ, LAMP)
d.set(WX, C + 9, WZ, "lightning_rod[facing=up]")
for a in (-4, 4):
    for b in (-4, 4):
        d.set(WX + a, C + 1, WZ + b, LAMP)

# ------------------------------------------------------------------------------------------------ Cabs of the cranes

for cx, cz, top, side, hand in ((AX, AZ, ATOP, "south", 1), (BX, BZ, BTOP, "north", -1)):
    s = 1 if side == "south" else -1
    ladder(cx - 2 * hand, MAIN + 1, cz, top, "west" if hand > 0 else "east")
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            if 3.7 < math.hypot(x - cx, z - cz) <= 4.5 and not (abs(x - cx) <= 1 and (z - cz) * s > 0):
                soft(x, top + 1, z, BARS)
    # The cab, with glass all round and its door at the back
    x1, x2 = sorted((cx + 2 * hand, cx + 4 * hand))
    z1, z2 = sorted((cz, cz + 4 * s))
    d.box(x1, top, z1, x2, top, z2, RED)
    d.walls(x1, top + 1, z1, x2, top + 3, z2, lambda x, y, z: RED if y == top + 1 or x in (x1, x2) and z in (z1, z2) else GLASS)
    d.box(x1, top + 4, z1, x2, top + 4, z2, RED)
    m = cx + 3 * hand
    d.clear(m, top + 1, z1 + 1, m, top + 3, z2 - 1)
    d.clear(m, top + 1, cz - s, m, top + 2, cz)
    chair(m, top + 1, cz + 2 * s, side, "spruce")
    d.set(m, top + 1, cz + 3 * s, "polished_deepslate_stairs[facing=%s,half=top]" % side)
    for a in (-1, 1):                                               # The mast behind, and its ropes to the tip
        d.box(cx + a, top + 4, cz - s, cx + a, top + 11, cz - s, RED)
    d.box(cx - 1, top + 11, cz - s, cx + 1, top + 11, cz - s, RED)
    d.set(cx, top + 12, cz - s, LAMP)
d.loot(AX + 1, ATOP + 1, AZ - 3, "armory", "west")
# What hangs on the hook of the southern crane: a crate that never came down
HOOK = ATOP + 18
d.box(AX - 1, HOOK + 1, 78, AX + 1, HOOK + 1, 78, RED)
d.box(AX, 46, 77, AX, HOOK + 2, 77, CHAIN)
d.set(AX, 45, 77, YELLOW)
d.box(AX - 1, 44, 76, AX + 1, 44, 78, "iron_trapdoor[facing=north,half=bottom,open=false]")
container(AX - 2, 41, 76, "red", long=5)

# ------------------------------------------------------------------------------------------------ Living block, inside

LINING = {39: "white_terracotta", 44: "white_terracotta", 49: "smooth_quartz", 54: "birch_planks", 59: "stripped_birch_log[axis=y]"}
CORRIDOR = {39: "red_carpet", 44: "light_gray_carpet", 49: "cyan_carpet", 54: "orange_carpet", 59: "green_carpet"}


class Side:
    """One side of the corridor. Rooms count u from the corridor wall, 0, to the outer wall, 5; `out` and `back` are directions."""

    def __init__(self, west):
        self.west, self.out, self.back = west, "west" if west else "east", "east" if west else "west"
        self.wall, self.outer = (10, LX1) if west else (13, LX2)

    def x(self, u):
        return self.wall - 1 - u if self.west else self.wall + 1 + u

    def put(self, u, y, z, block):
        d.set(self.x(u), y, z, block)

    def box(self, u1, y1, z1, u2, y2, z2, block):
        d.box(self.x(u1), y1, z1, self.x(u2), y2, z2, block)

    def bed(self, u, y, z, colour):
        """Across the room, with the head at the outer end."""
        d.bed(self.x(u), y, z, self.out, colour)


WEST, EAST = Side(True), Side(False)


def winding(x, z, floors):
    """Stairs with a turn on every half storey, in 5 x 7 blocks; the landings lie in the north."""
    for level in floors[:-1]:
        d.clear(x, level + 5, z + 3, x + 4, level + 5, z + 6)
        for i in range(3):
            d.box(x, level + 1 + i, z + 2 + i, x + 1, level + 1 + i, z + 2 + i, stairs(STEEL, "south"))
            if i:
                d.box(x, level + i, z + 2 + i, x + 1, level + i, z + 2 + i, stairs(STEEL, "north", top=True))
        d.box(x, level + 3, z + 5, x + 4, level + 3, z + 6, STEEL)
        for i in range(2):
            d.box(x + 3, level + 4 + i, z + 4 - i, x + 4, level + 4 + i, z + 4 - i, stairs(STEEL, "north"))
            d.box(x + 3, level + 3 + i, z + 4 - i, x + 4, level + 3 + i, z + 4 - i, stairs(STEEL, "south", top=True))
        for row in (3, 4):
            d.box(x + 2, level + 1, z + row, x + 2, level + 5, z + row, BARS)


for f in STOREYS:
    z1 = LZ1 + 1 if f < 59 else TERRACE + 1
    if f != 44:
        for x in (10, 13):
            d.box(x, f + 1, z1, x, f + 4, LZ2 - 1, LINING[f])
        d.box(11, f + 1, z1, 12, f + 1, LZ2 - 1, lambda x, y, z: CORRIDOR[y - 1])
        for z in range(z1 + 3, LZ2 - 1, 8):
            d.set(11, f + 4, z, LAMP)
    for z in (35, 43):
        d.box(13, f + 1, z, 19, f + 4, z, LINING[f])
    d.box(13, f + 1, 36, 13, f + 4, 42, LINING[f])
    d.box(19, f + 1, 36, 19, f + 4, 42, "light_gray_terracotta")
winding(14, 36, STOREYS)
for f in STOREYS:
    d.clear(13, f + 1, 37, 13, f + 2, 38)
    d.set(16, f + 4, 36, LAMP)
    pane2("east", LX2, 38, f + 2, 1)
    d.set(19, f + 2, 38, None)
    d.clear(19, f + 2, 38, 19, f + 3, 38)
    if f > 39:
        d.door(12, f + 1, 22 if f < 59 else 30, "south", "spruce", "right")
    else:
        d.door(11, f + 1, 22, "south", "spruce")
        d.door(12, f + 1, 22, "south", "spruce", "right")
    if f in (39, 49, 54):
        d.door(11, f + 1, LZ2, "north", "spruce")
    d.set(11, f + 3, LZ1 + 1 if f < 59 else TERRACE + 1, None)


def partition(f, side, z, door=None):
    """A wall across one side of the storey."""
    side.box(0, f + 1, z, 5, f + 4, z, LINING[f])


def way_in(f, side, z, kind="spruce", wide=1):
    if kind:
        d.door(side.wall, f + 1, z, side.out, kind)
    else:
        d.clear(side.wall, f + 1, z, side.wall, f + 2, z + wide - 1)


def cabin(f, side, z1, z2, style, balcony=False):
    """Two bunks, a locker each, a wash basin and a table at the window. Who slept here shows in the rest."""
    one, two, rug, thing = style
    way_in(f, side, z2)
    side.box(1, f + 1, z1 + 1, 4, f + 1, z2, f"{rug}_carpet")
    side.bed(3, f + 1, z1, one)
    side.box(3, f + 2, z1, 4, f + 2, z1, "spruce_slab[type=top]")
    side.bed(3, f + 3, z1, two)
    d.set(side.x(2), f + 1, z1, "ladder[facing=south]")
    d.set(side.x(2), f + 2, z1, "ladder[facing=south]")
    side.box(0, f + 1, z1, 0, f + 2, z1, "spruce_planks" if one < two else "stripped_birch_log[axis=y]")
    side.put(5, f + 1, z1, "barrel[facing=up]")
    side.put(1, f + 1, z1, "cauldron")
    middle = z2 - 1
    if balcony:
        d.door(side.outer, f + 1, z2, side.back, "spruce")
        pane2(side.out, side.outer, z2 - 2, f + 2, 1)
    else:
        pane2(side.out, side.outer, middle - 1, f + 2)
    side.put(5, f + 1, middle - 1, stairs("spruce", side.out, top=True))
    d.set(side.x(4), f + 1, middle - 1, stairs("spruce", side.back))
    side.put(2, f + 4, middle, LAMP)
    at = {"books": (5, f + 2, middle - 1, "chiseled_bookshelf[facing=north]"), "plant": (5, f + 2, middle - 1, "potted_fern"), "music": (4, f + 1, z2, "jukebox"),
          "cactus": (5, f + 2, middle - 1, "potted_cactus"), "candle": (5, f + 2, middle - 1, "candle[candles=2,lit=false]"), "model": (5, f + 2, middle - 1, "brown_candle[candles=1,lit=false]"),
          "globe": (5, f + 2, middle - 1, "decorated_pot[facing=north]"), "drum": (4, f + 1, z2, "note_block"), "cake": (5, f + 2, middle - 1, "cake[bites=4]"), "bare": None}[thing]
    if at:
        side.put(*at)
    if thing == "bare":                                             # Somebody had already packed
        side.put(3, f + 1, z2, "brown_wool")
        side.put(3, f + 2, z2, "brown_carpet")


def basins(f, side, z1, z2, colour):
    """Toilets and showers."""
    side.box(0, f, z1, 5, f, z2, lambda x, y, z: "quartz_block" if (x + z) % 2 else f"{colour}_concrete")
    way_in(f, side, z2)
    for u in (1, 3):
        side.put(u, f + 1, z1, "cauldron")
        side.put(u, f + 2, z1, "tripwire_hook[facing=south]")
        side.put(u, f + 3, z1, "iron_trapdoor[facing=south,half=top,open=true]")
    side.put(5, f + 1, z1, stairs("quartz", side.out))
    side.put(4, f + 1, z1, "quartz_block")
    side.put(5, f + 1, z2, stairs("quartz", side.out))
    side.put(3, f + 4, z2, LAMP)
    pane2(side.out, side.outer, (z1 + z2) // 2, f + 3, 1, 1)


# ---- Layer 39: boots off, then up. Changing room, laundry, control room
f = 39
partition(f, WEST, 30)
WEST.box(0, f, 23, 5, f, 29, lambda x, y, z: "quartz_block" if (x + z) % 2 else "light_blue_concrete")                      # Laundry
way_in(f, WEST, 28)
for z in range(23, 28, 2):
    WEST.put(5, f + 1, z, "blast_furnace[facing=east,lit=false]")
    WEST.put(5, f + 2, z, "smoker[facing=east,lit=false]" if z == 25 else "blast_furnace[facing=east,lit=false]")
    WEST.put(5, f + 1, z + 1, "quartz_block")
    WEST.put(5, f + 2, z + 1, slab("quartz"))
pane2("west", LX1, 29, f + 2, 1)
for i, u in enumerate((1, 2, 3)):
    WEST.put(u, f + 1, 23, ("white_wool", "orange_wool", "light_blue_wool")[i])
WEST.box(1, f + 3, 25, 3, f + 3, 25, lambda x, y, z: CHAIN.replace("=y", "=x"))
WEST.put(2, f + 2, 25, "orange_wool")
WEST.box(2, f + 1, 27, 3, f + 1, 27, stairs("birch", "south", top=True))
WEST.put(2, f + 2, 27, "white_carpet")
WEST.put(1, f + 4, 26, LAMP)
WEST.box(0, f, 31, 5, f, 43, "smooth_stone")                        # Changing room: lockers, benches, boots in rows
way_in(f, WEST, 33, None, 2)
way_in(f, WEST, 41, None, 2)
for z in range(31, 44):
    WEST.box(5, f + 1, z, 5, f + 2, z, lambda x, y, zz: "orange_terracotta" if zz % 2 else "red_terracotta")
    WEST.put(4, f + 2, z, f"oak_button[face=wall,facing=east]") if z % 2 else None
for z in (32, 36, 40):
    WEST.box(2, f + 1, z, 2, f + 1, z + 2, stairs("spruce", "west"))
    WEST.box(1, f + 1, z, 1, f + 1, z + 2, stairs("spruce", "east"))
WEST.put(0, f + 1, 37, "orange_wool")
WEST.put(0, f + 2, 37, "yellow_wool")
for z in (33, 41):
    WEST.put(3, f + 4, z, LAMP)
partition(f, WEST, 44)
WEST.box(0, f, 45, 5, f, 55, lambda x, y, z: "red_terracotta" if (x + z) % 2 else "smooth_stone")                          # Fire team and life jackets
way_in(f, WEST, 50, None, 2)
for z in range(46, 55, 2):
    WEST.box(5, f + 2, z, 5, f + 3, z, "orange_wool" if z != 50 else None)
    WEST.put(5, f + 1, z, "iron_bars")
WEST.box(1, f + 1, 46, 3, f + 1, 46, RED)
WEST.box(1, f + 2, 46, 3, f + 2, 46, slab("polished_deepslate"))
WEST.box(1, f + 1, 54, 3, f + 2, 54, "barrel[facing=north]")
WEST.put(3, f + 4, 50, LAMP)
d.clear(13, f + 1, 24, 13, f + 4, 34)                               # Hall, open to the corridor, with the door to the deck
d.box(13, f, 23, 19, f, 34, lambda x, y, z: BLACK if (x + z) % 4 == 0 else "light_gray_terracotta")
d.door(20, f + 1, 33, "west", "spruce", "right")
d.door(20, f + 1, 32, "west", "spruce")
d.box(21, f + 4, 31, 22, f + 4, 34, slab("smooth_quartz"))
d.set(21, f + 3, 31, LAMP)
d.box(14, f + 1, 23, 18, f + 1, 23, stairs("spruce", "north"))
for z in range(24, 30):
    d.box(19, f + 1, z, 19, f + 1, z, "spruce_slab[type=bottom]" if z % 2 else "barrel[facing=up]")
    d.set(19, f + 3, z, ("orange_wool", "white_wool", "yellow_wool")[z % 3])
pane2("east", LX2, 25, f + 2)
d.box(15, f + 1, 27, 16, f + 1, 29, "smooth_stone")                 # A model of the platform on its table
d.set(15, f + 2, 27, "andesite_wall")
d.set(16, f + 2, 29, "andesite_wall")
d.set(15, f + 2, 29, "andesite_wall")
d.set(16, f + 2, 27, "andesite_wall")
d.box(15, f + 2, 28, 16, f + 2, 28, slab("smooth_stone", top=True))
d.box(15, f + 3, 27, 16, f + 3, 29, slab("red_nether_brick"))
d.set(15, f + 3, 28, "red_nether_brick_wall")
d.set(15, f + 4, 28, "lightning_rod[facing=up]")
d.set(17, f + 4, 30, LAMP)
d.box(13, f + 1, 44, 13, f + 4, 55, PLASTER)                        # The control room, with its window over the main deck
way_in(f, EAST, 53)
d.box(14, f, 44, 23, f, 55, "gray_concrete")
d.box(20, f + 1, 45, 24, f + 4, 54, None)
d.clear(20, f + 1, 45, 24, f + 4, 54)
d.walls(20, f + 1, 44, 24, f + 4, 55, WHITE)
d.clear(20, f + 1, 45, 20, f + 4, 54)
d.box(20, f + 5, 44, 24, f + 5, 55, RED)
d.box(21, f + 5, 45, 23, f + 5, 54, "smooth_stone")
d.box(20, f, 44, 24, f, 55, lambda x, y, z: PALE if x == 24 or z in (44, 55) else "gray_concrete")
strip(24, 46, 24, 53, f + 2, 2)
strip(21, 44, 22, 44, f + 2, 2)
strip(21, 55, 22, 55, f + 2, 2)
d.box(22, f + 1, 46, 22, f + 1, 53, stairs("polished_deepslate", "east", top=True))
for z in range(46, 54):
    d.set(22, f + 2, z, ("lever[face=floor,facing=west]", "stone_button[face=floor,facing=west]", "daylight_detector", "lever[face=floor,facing=east]")[z % 4])
d.box(15, f + 1, 44, 19, f + 3, 44, lambda x, y, z: LAMP if (x + y) % 3 == 0 else "light_blue_terracotta" if y == f + 2 else PALE)
for z in (47, 50):
    chair(21, f + 1, z, "east", "spruce")
chair(21, f + 1, 53, "west", "spruce")                             # The third chair looks the other way
d.box(16, f + 1, 48, 17, f + 1, 50, "smooth_stone")
d.set(16, f + 2, 49, "flower_pot")
d.set(17, f + 2, 48, "light_gray_carpet")
d.box(15, f + 1, 55, 18, f + 2, 55, lambda x, y, z: "chiseled_bookshelf[facing=north]")
for z in (47, 52):
    d.set(18, f + 4, z, LAMP)

# ---- Layer 44: the mess from wall to wall in the south, the galley beside it, a cinema corner and games in the north
f = 44
MESS = lambda x, y, z: "red_terracotta" if (x // 2 + z // 2) % 2 else "white_terracotta"
d.box(4, f, 44, 19, f, 55, MESS)
d.box(4, f + 1, 43, 12, f + 4, 43, PLASTER)
d.clear(11, f + 1, 43, 12, f + 3, 43)
d.box(5, f + 1, 43, 9, f + 1, 43, "smooth_stone")                   # Serving hatch
d.clear(5, f + 2, 43, 9, f + 3, 43)
d.set(5, f + 2, 43, "flower_pot")
d.set(8, f + 2, 43, "cake[bites=2]")
for x in (5, 9, 13, 17):
    for z in (46, 51):
        if x == 9 and z == 46:
            continue
        d.box(x, f + 1, z, x, f + 1, z + 2, "spruce_fence")
        d.box(x, f + 2, z, x, f + 2, z + 2, "spruce_pressure_plate" if x % 8 == 1 else "red_carpet")
        d.box(x - 1, f + 1, z, x - 1, f + 1, z + 2, stairs("spruce", "west"))
        d.box(x + 1, f + 1, z, x + 1, f + 1, z + 2, stairs("spruce", "east"))
strip(5, 56, 9, 56, f + 2, 2)
strip(12, 56, 17, 56, f + 2, 2)
d.door(10, f + 1, 56, "north", "spruce")
strip(3, 46, 3, 49, f + 2, 2)
strip(3, 51, 3, 54, f + 2, 2)
strip(20, 48, 20, 50, f + 2, 2)
d.box(19, f + 1, 53, 19, f + 2, 54, "smoker[facing=west,lit=false]")
d.set(19, f + 3, 53, "flower_pot")
d.box(14, f + 1, 44, 17, f + 1, 44, "barrel[facing=south]")
d.set(15, f + 2, 44, "potted_fern")
for x in (7, 15):
    for z in (47, 52):
        d.set(x, f + 4, z, LAMP)
d.box(10, f + 1, 31, 10, f + 4, 43, PLASTER)                       # The galley
d.box(4, f + 1, 31, 12, f + 4, 31, PLASTER)
d.box(4, f, 32, 9, f, 42, lambda x, y, z: "quartz_block" if (x + z) % 2 else "black_concrete")
way_in(f, WEST, 34, "spruce")
way_in(f, WEST, 41, None)
for z in range(33, 42):
    d.set(4, f + 1, z, ("furnace[facing=east,lit=false]", "smoker[facing=east,lit=false]", "quartz_block")[z % 3])
    d.set(4, f + 3, z, "iron_trapdoor[facing=east,half=top,open=false]" if z % 3 == 2 else None)
d.box(7, f + 1, 36, 7, f + 1, 39, "smooth_stone")
d.set(7, f + 2, 36, "flower_pot")
d.set(7, f + 2, 38, "stonecutter[facing=north]")
d.set(4, f + 1, 42, "water_cauldron[level=2]")
d.box(5, f + 1, 32, 8, f + 1, 32, "barrel[facing=south]")
d.box(5, f + 2, 32, 6, f + 2, 32, "barrel[facing=south]")
d.loot(9, f + 1, 32, "kitchen", "west")
pane2("west", LX1, 36, f + 3, 3, 1)
d.set(7, f + 4, 34, LAMP)
d.set(6, f + 4, 40, LAMP)
d.box(11, f + 1, 32, 12, f + 1, 42, CORRIDOR[44])
d.set(11, f + 4, 37, LAMP)
d.clear(11, f + 1, 31, 12, f + 3, 31)
d.box(13, f + 1, 31, 19, f + 4, 34, None)                           # Linen and games cupboard by the stairs
d.box(13, f + 1, 31, 19, f + 4, 31, PLASTER)
d.box(13, f + 1, 32, 13, f + 4, 34, PLASTER)
way_in(f, EAST, 33)
d.box(15, f + 1, 34, 19, f + 2, 34, "barrel[facing=north]")
d.box(17, f + 1, 32, 19, f + 1, 32, lambda x, y, z: ("white_wool", "light_blue_wool", "white_wool")[x - 17])
d.box(4, f, 23, 19, f, 30, "spruce_planks")                         # Cinema and games
d.box(18, f + 1, 24, 18, f + 1, 28, BLACK)
d.box(19, f + 1, 23, 19, f + 4, 29, BLACK)
d.box(18, f + 2, 24, 18, f + 4, 28, "white_wool")
d.box(14, f + 1, 24, 16, f + 1, 28, "red_carpet")
for x in (13, 15):
    for z in (24, 26, 28):
        chair(x, f + 1, z, "east" if (x, z) != (13, 26) else "west", "dark_oak")
d.set(12, f + 1, 24, "observer[facing=east]")
d.box(6, f + 1, 25, 8, f + 1, 26, "spruce_planks")                  # A table with green cloth
d.box(6, f + 2, 25, 8, f + 2, 26, "green_carpet")
d.set(5, f + 1, 29, "jukebox")
d.box(4, f + 1, 23, 9, f + 1, 23, "bookshelf")
d.box(4, f + 2, 23, 6, f + 2, 23, "bookshelf")
d.set(8, f + 2, 23, "potted_cactus")
chair(7, f + 1, 29, "south", "dark_oak")
d.set(8, f + 1, 29, "spruce_fence")
d.set(8, f + 2, 29, "birch_pressure_plate")
chair(9, f + 1, 29, "south", "dark_oak")
pane2("west", LX1, 25, f + 2, 3)
d.door(3, f + 1, 29, "east", "spruce")
for x in (7, 15):
    d.set(x, f + 4, 27, LAMP)

# ---- Layer 49: gym and sauna in the west, the hospital in the east, cabins in the south
f = 49
WEST.box(0, f, 23, 5, f, 33, lambda x, y, z: "light_gray_terracotta" if z % 4 else "red_terracotta")
way_in(f, WEST, 27, None, 2)
for z in (24, 27, 30):                                              # Machines with a view
    WEST.put(4, f + 1, z, slab("polished_deepslate"))
    WEST.put(3, f + 1, z, slab("polished_deepslate"))
    WEST.put(5, f + 1, z, "iron_bars")
    WEST.put(5, f + 2, z, "stone_pressure_plate")
strip(3, 24, 3, 25, f + 2, 2)
strip(3, 27, 3, 28, f + 2, 2)
strip(3, 30, 3, 31, f + 2, 2)
WEST.box(1, f + 1, 32, 2, f + 1, 32, slab("quartz"))
WEST.put(0, f + 1, 33, "iron_bars")
WEST.box(1, f + 1, 33, 3, f + 1, 33, "polished_deepslate_slab[type=bottom]")
WEST.put(1, f + 4, 24, CHAIN)                                       # A punch bag
WEST.box(1, f + 2, 24, 1, f + 3, 24, "red_wool")
WEST.put(2, f + 4, 28, LAMP)
partition(f, WEST, 34)
WEST.box(0, f + 1, 35, 5, f + 4, 38, None)
d.box(4, f, 35, 9, f, 38, "birch_planks")                           # The sauna
d.box(4, f + 1, 35, 9, f + 4, 38, lambda x, y, z: "stripped_birch_log[axis=x]" if z in (35,) else None)
d.box(4, f + 1, 38, 9, f + 4, 38, None)
way_in(f, WEST, 37)
WEST.box(2, f + 1, 36, 5, f + 1, 36, "birch_slab[type=top]")
WEST.box(5, f + 1, 37, 5, f + 1, 38, "birch_slab[type=top]")
WEST.put(0, f + 1, 36, "blast_furnace[facing=south,lit=false]")
WEST.put(0, f + 2, 36, "cobblestone_slab")
WEST.put(2, f + 1, 38, "water_cauldron[level=1]")
WEST.put(2, f + 4, 37, LAMP)
pane2("west", LX1, 37, f + 3, 1, 1)
partition(f, WEST, 39)
basins(f, WEST, 40, 43, "cyan")
partition(f, WEST, 44)
cabin(f, WEST, 45, 49, ("red", "light_gray", "brown", "plant"))
partition(f, WEST, 50)
cabin(f, WEST, 51, 55, ("blue", "white", "gray", "bare"))
EAST.box(0, f, 23, 5, f, 34, lambda x, y, z: "white_concrete" if (x + z) % 2 else "quartz_block")   # Hospital room
way_in(f, EAST, 28, None, 2)
for z, colour in ((24, "white"), (27, "white"), (30, "light_blue")):
    EAST.bed(4, f + 1, z, colour)
    EAST.box(4, f + 4, z + 1, 5, f + 4, z + 1, CHAIN.replace("=y", "=x"))
    EAST.box(5, f + 1, z + 1, 5, f + 3, z + 1, "white_wool")
    EAST.put(3, f + 3, z + 1, None)
for z in (23, 26, 29):
    EAST.put(5, f + 1, z, "barrel[facing=up]") if z == 23 else None
pane2("east", LX2, 24, f + 2, 1)
pane2("east", LX2, 30, f + 2, 1)
EAST.box(0, f + 1, 23, 2, f + 1, 23, "quartz_block")
EAST.put(0, f + 2, 23, "brewing_stand")
EAST.put(1, f + 2, 23, "flower_pot")
EAST.box(0, f + 1, 33, 2, f + 1, 34, "quartz_block")
d.loot(18, f + 1, 34, "medical", "north")
EAST.put(2, f + 2, 34, "candle[candles=3,lit=false]")
d.box(13, f + 1, 24, 13, f + 4, 26, "green_concrete")               # A white cross on green
d.set(12, f + 3, 25, None)
for a, b in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
    d.set(13, f + 3 + b, 25 + a, WHITE)
for z in (26, 32):
    EAST.put(2, f + 4, z, LAMP)
cabin(f, EAST, 44, 49, ("green", "green", "light_gray", "candle"))
partition(f, EAST, 50)
cabin(f, EAST, 51, 55, ("yellow", "gray", "light_blue", "music"))

# ---- Layer 54: cabins, and a quiet room
f = 54
STYLES = [("red", "blue", "gray", "books"), ("cyan", "white", "light_gray", "cactus"), ("brown", "brown", "green", "drum"), ("light_blue", "pink", "white", "globe"), ("gray", "orange", "red", "plant")]
for (z1, z2), style in zip(((23, 27), (29, 33), (35, 39), (41, 46), (48, 52)), STYLES):
    cabin(f, WEST, z1, z2, style, balcony=True)
    partition(f, WEST, z2 + 1)
WEST.box(0, f + 1, 54, 5, f + 2, 55, lambda x, y, z: "barrel[facing=north]" if z == 55 else None)
WEST.put(0, f + 1, 54, None)
way_in(f, WEST, 54)
WEST.put(5, f + 1, 54, "cauldron")
cabin(f, EAST, 23, 28, ("white", "red", "brown", "cake"))
partition(f, EAST, 29)
basins(f, EAST, 30, 34, "light_gray")
EAST.box(0, f, 44, 5, f, 48, "dark_oak_planks")                     # The quiet room: books, two deep chairs, a candle
way_in(f, EAST, 46)
EAST.box(0, f + 1, 44, 5, f + 3, 44, "bookshelf")
EAST.box(2, f + 1, 46, 4, f + 1, 48, "green_carpet")
chair(EAST.x(4), f + 1, 46, "west", "dark_oak")
chair(EAST.x(4), f + 1, 48, "west", "dark_oak")
EAST.put(4, f + 1, 47, "dark_oak_fence")
EAST.put(4, f + 2, 47, "candle[candles=3,lit=false]")
EAST.put(2, f + 4, 47, LAMP)
pane2("east", LX2, 47, f + 2, 2)
partition(f, EAST, 49)
cabin(f, EAST, 50, 55, ("light_gray", "blue", "orange", "books"))

# ---- Layer 59: the manager, the radio room, a lounge where one waits for the helicopter
f = 59
way_in(f, WEST, 33)
WEST.box(0, f, 31, 5, f, 39, "dark_oak_planks")
WEST.box(1, f + 1, 32, 4, f + 1, 37, "red_carpet")
WEST.box(3, f + 1, 34, 3, f + 1, 36, "dark_oak_planks")
WEST.put(3, f + 2, 34, "potted_fern")
WEST.put(3, f + 2, 36, "candle[candles=1,lit=false]")
chair(WEST.x(4), f + 1, 35, "west", "dark_oak")                    # He, too, sat with his back to the door
chair(WEST.x(1), f + 1, 35, "west", "dark_oak")
WEST.box(0, f + 1, 31, 4, f + 2, 31, "bookshelf")
strip(3, 33, 3, 36, f + 2, 2)
WEST.bed(3, f + 1, 39, "red")
d.loot(WEST.x(1), f + 1, 39, "home", "north")
WEST.put(2, f + 4, 35, LAMP)
partition(f, WEST, 40)
WEST.box(0, f, 41, 5, f, 46, "light_gray_terracotta")               # Radio room
way_in(f, WEST, 45)
WEST.box(5, f + 1, 41, 5, f + 1, 46, stairs("polished_deepslate", "west", top=True))
WEST.box(5, f + 2, 41, 5, f + 2, 46, lambda x, y, z: {41: "observer[facing=east]", 42: "note_block", 43: "lever[face=floor,facing=east]", 44: "daylight_detector", 45: None, 46: "jukebox"}[z])
strip(3, 43, 3, 45, f + 3, 1)
WEST.box(1, f + 1, 41, 3, f + 3, 41, lambda x, y, z: "gray_terracotta" if y != f + 2 else "observer[facing=south]")
chair(WEST.x(4), f + 1, 43, "west", "spruce")
chair(WEST.x(4), f + 1, 45, "west", "spruce")
WEST.put(1, f + 1, 46, "barrel[facing=up]")
WEST.put(2, f + 4, 44, LAMP)
partition(f, WEST, 47)
cabin(f, WEST, 48, 53, ("light_blue", "light_blue", "gray", "music"), balcony=True)
partition(f, WEST, 54)
way_in(f, WEST, 55)
WEST.box(2, f + 1, 55, 5, f + 2, 55, "white_wool")
EAST.box(0, f + 1, 31, 5, f + 2, 31, "barrel[facing=south]")        # Life suits for passengers
way_in(f, EAST, 33)
for u in (2, 4):
    EAST.box(u, f + 2, 34, u, f + 3, 34, "orange_wool")
EAST.put(3, f + 4, 33, LAMP)
d.clear(13, f + 1, 46, 13, f + 3, 53)
EAST.box(0, f, 44, 5, f, 55, lambda x, y, z: "light_blue_terracotta" if (x + z) % 2 else "white_terracotta")
d.box(18, f + 1, 46, 18, f + 1, 53, stairs("birch", "east"))
d.box(15, f + 1, 46, 15, f + 1, 53, lambda x, y, z: stairs("birch", "west") if z not in (49, 50) else None)
d.box(18, f + 1, 44, 19, f + 2, 44, "smoker[facing=south,lit=false]")
EAST.put(5, f + 1, 55, "potted_cactus")
strip(20, 47, 20, 50, f + 2, 2)
strip(20, 53, 20, 54, f + 2, 2)
strip(14, 56, 18, 56, f + 2, 2)
d.door(11, f + 1, 56, "north", "spruce")
for z in (47, 52):
    EAST.put(2, f + 4, z, LAMP)

# ---- Portholes, where no larger window is

def porthole(side, plane, a, y):
    dx, dz = SIDES[side]
    at = (lambda i, up: (plane, y + up, a + i)) if dx else (lambda i, up: (a + i, y + up, plane))
    ring = [at(i, up) for i, up in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if any(split(d.get(*each) or "")[0] not in (WHITE, RED, PALE) for each in ring + [at(0, 0)]):
        return
    d.set(*at(0, 0), "glass")
    for each in ring:
        d.set(*each, PALE if split(d.get(*each))[0] != PALE else "light_gray_terracotta")


for z in (25, 33, 37, 41, 47, 51):
    porthole("west", LX1, z, 42)
for f in STOREYS:
    for x in (8, 16):
        if f < 59:
            porthole("north", LZ1, x, f + 3)
        porthole("south", LZ2, x if x < 10 else 15, f + 3)
    for z in (26, 32, 45, 49, 54):
        porthole("east", LX2, z, f + 3)

# ---- Outside: balconies, the steps along the north side, and what people did with their free time
for f in STOREYS[1:]:
    for x in range(0, 21):
        for z in range(20, 59):
            if d.get(x, f, z) is None or d.get(x, f + 1, z) is not None or LX1 <= x <= LX2 and LZ1 <= z <= LZ2 and not (f == 59 and z < TERRACE):
                continue
            edge = x == 0 or z == 20 or z == 58 or z == 54 and x < 3 or z in (57, 58) and x in (6, 17) or x == 20 and (z < 22 or f == 59 and z < TERRACE)
            if edge and not (z == 20 and (6 <= x <= 8 or 14 <= x <= 16)):
                d.set(x, f + 1, z, BARS)
    for x1, x2 in ((6, 8), (14, 16)):                               # Landings of the steps
        d.box(x1, f, 18, x2, f, 19, GRATE)
        for x in range(x1, x2 + 1):
            d.set(x, f, 17, GREY)
            d.set(x, f + 1, 17, BARS)
    d.set(5, f + 1, 19, BARS)
    d.set(5, f, 19, GREY)
    d.set(5, f + 1, 18, BARS)
    d.set(5, f, 18, GREY)
    for z in (18, 19):
        d.set(17, f, z, GREY)
        d.set(17, f + 1, z, BARS)
for f in STOREYS[:-1]:
    for z in (17, 20):
        for i in range(5):
            if z == 17:
                soft(9 + i, f + 2 + i, z, BARS)
                soft(9 + i, f + 1 + i, z, BARS)
    d.flight(9, f + 1, 18, "east", 5, 2, material=STEEL, under=None)
for x in (5, 17):
    d.box(x, MAIN + 1, 17, x, 60, 17, WHITE)


def telescope(x, f, z):
    d.set(x, f + 1, z, POST)
    d.set(x, f + 2, z, "lightning_rod[facing=west]")


telescope(1, 44, 27)
chair(1, 45, 29, "west", "birch")
for z in (46, 48, 50):
    chair(1, 45, z, "west", "birch")
telescope(1, 49, 33)
chair(1, 50, 35, "west", "spruce")
d.set(1, 50, 36, "barrel[facing=up]")
d.set(1, 51, 36, "flower_pot")
for z, kind in ((26, "spruce"), (32, "birch"), (38, "spruce"), (45, "dark_oak"), (51, "birch")):
    chair(1, 55, z, "west", kind)
telescope(1, 54, 40)
telescope(1, 54, 49)
chair(7, 50, 57, "west", "birch")
chair(8, 55, 57, "west", "spruce")
# The cabin deck on layer 59: a greenhouse of old window panes, chairs in a row, telescopes
f = 59
d.box(12, f + 1, 23, 18, f + 1, 27, "spruce_planks")
d.box(13, f + 1, 24, 17, f + 1, 26, None)
d.clear(13, f + 1, 24, 17, f + 4, 26)
for y in (2, 3):
    d.walls(12, f + y, 23, 18, f + y, 27, lambda x, y, z: ("glass_pane", "white_stained_glass_pane", "glass_pane", "light_blue_stained_glass_pane", "glass_pane")[(x * 3 + y + z * 2) % 5])
for x in (12, 18):
    for z in (23, 27):
        d.box(x, f + 1, z, x, f + 3, z, "stripped_spruce_log[axis=y]")
for z in range(23, 28):
    d.set(12, f + 4, z, "spruce_slab[type=bottom]")
    d.set(18, f + 4, z, "spruce_slab[type=bottom]")
d.box(13, f + 4, 23, 17, f + 4, 27, lambda x, y, z: "glass" if (x + z) % 3 else "light_blue_stained_glass")
d.door(12, f + 1, 25, "east", "spruce")
d.set(12, f + 3, 25, "spruce_planks")
d.box(13, f, 24, 17, f, 26, lambda x, y, z: "rooted_dirt" if z != 25 else "spruce_planks")
for x in range(13, 18):
    d.set(x, f, 24, "podzol")
    d.set(x, f, 26, "podzol")
    d.set(x, f + 1, 24, ("fern", "sweet_berry_bush[age=3]", "potted_red_tulip", "fern", "oxeye_daisy")[x - 13])
    d.set(x, f + 1, 26, ("sweet_berry_bush[age=2]", "azure_bluet", "sweet_berry_bush[age=3]", "poppy", "composter")[x - 13])
d.set(17, f + 1, 25, "water_cauldron[level=1]")
for z in (24, 26, 28):
    chair(5, f + 1, z, "west", ("spruce", "birch", "dark_oak")[(z - 24) // 2])
d.set(5, f + 1, 27, "barrel[facing=up]")
telescope(2, f, 25)
telescope(2, f, 31)
d.set(7, f + 1, 23, "barrel[facing=up]")
d.set(7, f + 2, 23, "potted_dandelion")
# Up to the roof and the helicopters
d.box(13, ROOF, 28, 15, ROOF, 29, lambda x, y, z: RED if z == 28 else "smooth_stone")
d.flight(8, f + 1, 29, "east", 5, 1, material=STEEL, under=None)
for i in range(5):
    soft(8 + i, f + 2 + i, 28, BARS)
R = ROOF
for x in range(2, 22):
    for z in range(28, 58):
        if d.get(x, R, z) is not None and any(d.get(x + a, R, z + b) is None for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and not (8 <= x <= 13 and z == 29):
            soft(x, R + 1, z, BARS)
d.clear(13, R + 1, 29, 13, R + 2, 29)
d.flight(14, R + 1, 34, "south", 4, 3, material=STEEL, under=STEEL)
d.box(4, R + 1, 31, 7, R + 3, 34, WHITE)                            # Air plant, tanks, a dish and the radio mast
d.box(5, R + 2, 30, 6, R + 2, 30, "iron_trapdoor[facing=north,half=bottom,open=true]")
d.box(4, R + 4, 31, 7, R + 4, 34, slab("smooth_stone"))
d.box(18, R + 1, 31, 19, R + 1, 32, GREY)
d.box(18, R + 2, 31, 18, R + 16, 31, lambda x, y, z: RED if (y - R) // 3 % 2 else WHITE)
for y in (R + 9, R + 13):
    d.box(16, y, 31, 20, y, 31, BARS)
    d.box(18, y, 29, 18, y, 33, BARS)
    d.set(18, y, 31, RED)
d.set(18, R + 17, 31, LAMP)
d.set(18, R + 18, 31, "lightning_rod[facing=up]")
# Helicopter deck: lamps around it, a windsock, a hose, and a ladder at the back
d.box(23, HELI - 1, 58, 23, HELI + 5, 58, lambda x, y, z: POST if y > HELI else WHITE)
for i, block in enumerate(("orange_wool", "white_wool", "orange_wool")):
    d.set(24 + i, HELI + 5 - i // 2, 58, block)
ladder(14, 60, 57, HELI - 1, "south")
d.set(14, HELI, 57, "spruce_trapdoor[facing=south,half=bottom,open=false]")

d.save()
