"""A prison: a round cell house, where every door can be seen from the watchtower in its middle.

  North-west  the cell house: three rings of cells under one great roof; showers, library, barber
  North-east  workshops; over them the chapel; and over the chapel something nobody was meant to find
  East        the yard and the kitchen garden
  South       the gatehouse between two wings: visits, reception, infirmary | guards, armoury, records
  South-west  the boiler house; the burial ground
  Outside     the governor's house, the visitors' car park
  All round   a wall one can walk on, with a tower at each corner

  Two ways out were nearly ready. One goes down, the other up.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("prison", "Prison")
rnd = d.random

WHITE, TILE, GREY, DARK, BLACK = "white_concrete", "smooth_quartz", "light_gray_concrete", "gray_concrete", "black_concrete"
LAMP, BARS, GLASS, PANE = "redstone_lamp", "iron_bars", "glass", "glass_pane"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
CX, CZ = 26, 26                                                     # The middle of the cell house
W1, W2, N1, S1 = 2, 69, 2, 60                                       # Outer faces of the great wall
TOP = 8                                                             # The layer of its walk


# ------------------------------------------------------------------------------------------------ Tools

def face(side, plane):
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def check(one, two):
    return lambda x, y, z: one if (x + z) % 2 else two


def window(side, plane, a1, a2, y1, y2, barred=True, arch=True, glass=None):
    """A barred window: bars in the wall, a sill below and a stone head."""
    put = face(side, plane)
    low, high = ends(side)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, glass or (BARS if barred else GLASS))
        put(a, y1 - 1, 1, slab("trim", top=True))
        put(a, y2 + 1, 0, "trim")
    if arch and a2 > a1:
        put(a1, y2, 0, stairs("trim", low, top=True))
        put(a2, y2, 0, stairs("trim", high, top=True))


def pier(side, plane, at, y1, y2, block="accent"):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(at, y, 1, block)
    if y1 == 1:
        put(at, 1, 1, "foundation")
        put(at, 2, 1, "foundation")


def course(side, plane, first, last, y, block):
    dx, dz = SIDES[side]
    for a in range(first, last + 1):
        at = (plane + dx, y, a) if dx else (a, y, plane + dz)
        if d.get(*at) is None and all(0 <= c <= 71 for c in at):
            d.set(*at, block)


def crown(side, plane, first, last, y):
    course(side, plane, first, last, y, stairs("trim", opposite(side), top=True))
    put = face(side, plane)
    for a in range(first, last + 1):
        put(a, y + 1, 0, "wall")
        put(a, y + 2, 0, slab("trim"))


def partition(x1, z1, x2, z2, floor, band="green_terracotta", height=4):
    """Painted dark to the elbow, white above."""
    d.box(x1, floor + 1, z1, x2, floor + height, z2, lambda x, y, z: band if y <= floor + 1 else WHITE)


def doorway(x, z, floor, facing, wide=1, open=False, material="wood"):
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    for i in range(wide):
        left = (i == 0) == (facing in ("north", "east"))
        d.door(x + dx * i, floor + 1, z + dz * i, facing, material, "left" if left or wide == 1 else "right", open)


def gate(x, z, floor, facing):
    """An iron door, unlocked for ever."""
    d.door(x, floor + 1, z, facing, "iron", open=True)


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def bench(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def table(x, y, z, top=None):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top or "wood_pressure_plate")


def desk(x1, z1, x2, z2, y, facing="south", material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def basin(x, y, z, facing):
    d.set(x, y, z, "water_cauldron[level=2]")
    d.set(x, y + 1, z, f"tripwire_hook[attached=false,facing={facing}]")


def toilet(x, y, z, facing):
    d.set(x, y, z, stairs("quartz", opposite(facing)))


def shelves(x1, z1, x2, z2, y, height, blocks):
    d.box(x1, y, z1, x2, y + height - 1, z2, lambda x, h, z: blocks[(x * 7 + h * 5 + z * 3 + x * z) % len(blocks)])


def cone(cx, cz, r, y, steep=1.0, material="roof", inner=None):
    """A round roof of whole and half steps; returns the layer above its top. `inner` leaves the middle open."""
    top = y
    reach = math.ceil(r) + 1
    for x in range(math.floor(cx - reach), math.ceil(cx + reach) + 1):
        for z in range(math.floor(cz - reach), math.ceil(cz + reach) + 1):
            far = math.hypot(x - cx, z - cz)
            if far > r + 0.1 or inner is not None and far <= inner:
                continue
            high = round((r - far) * steep * 2) / 2
            low = max(0, round((r - far - 1.0) * steep * 2) / 2 - 0.5) if far < r - 1 else 0
            for h in range(int(low), int(high) + 1):
                if h + 0.5 <= high:
                    d.set(x, y + h, z, material)
                elif h <= high:
                    d.set(x, y + h, z, slab(material))
            top = max(top, y + int(high) + 1)
    return top


def spiral(cx, cz, y, turns4, material="trim", post="trim"):
    """A stair winding up a shaft of 3 x 3 from layer y (its floor): four up for each turn, flat at the corners. It starts in the
    south-east corner and climbs clockwise. `turns4` is how many layers it climbs. Returns the corner where it ends."""
    ring = [((1, 1), None), ((0, 1), "west"), ((-1, 1), None), ((-1, 0), "north"), ((-1, -1), None), ((0, -1), "east"), ((1, -1), None), ((1, 0), "south")]
    d.clear(cx - 1, y + 1, cz - 1, cx + 1, y + turns4 + 3, cz + 1)
    d.box(cx, y + 1, cz, cx, y + turns4, cz, post)
    h, k = 0, 0
    corner = None
    while h < turns4 or ring[k % 8][1] is None:
        (dx, dz), way = ring[k % 8]
        if way:
            h += 1
            d.set(cx + dx, y + h, cz + dz, stairs(material, way))
            if h > 1:
                d.set(cx + dx, y + h - 1, cz + dz, stairs(material, opposite(way), top=True))
        else:
            if h:
                d.set(cx + dx, y + h, cz + dz, material)
            corner = (cx + dx, y + h, cz + dz)
            if h >= turns4:
                break
        k += 1
    return corner


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 71, 0, 71, "grass")
d.box(0, 0, 0, 71, 0, 1, "paving")
d.box(0, 0, 0, 1, 0, 71, "paving")
d.box(70, 0, 0, 71, 0, 71, "paving")
d.box(5, 0, 5, 66, 0, 57, "cobbles")
d.box(5, 0, 5, 66, 0, 57, lambda x, y, z: "gravel" if x < 8 or z < 8 or x > 64 and z < 25 else None)

# ------------------------------------------------------------------------------------------------ The great wall

def wall_run(x1, z1, x2, z2, outer):
    """Three thick: a skin of masonry on either side, a walk on top behind its parapets."""
    along_x = x2 - x1 > z2 - z1
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.box(x1, 1, z1, x2, TOP - 1, z2, "wall")
    d.box(x1, 1, z1, x2, 1, z2, "foundation")
    d.box(x1, TOP, z1, x2, TOP, z2, "paving")
    side = {"north": z1, "south": z2, "west": x1, "east": x2}[outer]
    inner = {"north": z2, "south": z1, "west": x2, "east": x1}[outer]
    if along_x:
        d.box(x1, TOP + 1, side, x2, TOP + 1, side, "wall")
        d.box(x1, TOP + 2, side, x2, TOP + 2, side, BARS)
        rail = inner + (1 if outer == "north" else -1)
        d.box(x1, TOP + 1, rail, x2, TOP + 1, rail, BARS)
        first, last, inward = x1, x2, "south" if outer == "north" else "north"
    else:
        d.box(side, TOP + 1, z1, side, TOP + 1, z2, "wall")
        d.box(side, TOP + 2, z1, side, TOP + 2, z2, BARS)
        rail = inner + (1 if outer == "west" else -1)
        d.box(rail, TOP + 1, z1, rail, TOP + 1, z2, BARS)
        first, last, inward = z1, z2, "east" if outer == "west" else "west"
    n = max(1, round((last - first) / 7))
    for i in range(1, n):
        at = first + round(i * (last - first) / n)
        pier(outer, side, at, 1, TOP - 1)
        put = face(outer, side)
        put(at, TOP, 1, stairs("trim", opposite(outer), top=True))
        put(at, TOP + 1, 0, "accent")
        put(at, TOP + 2, 0, "trim")
        pier(inward, inner, at, 1, TOP - 2)
        face(inward, inner)(at, TOP - 1, 1, stairs("trim", opposite(inward)))
    course(outer, side, first, last, TOP, stairs("trim", opposite(outer), top=True))
    course(outer, side, first, last, 4, slab("trim", top=True))
    course(inward, inner, first, last, TOP, slab("trim", top=True))
    for i in range(n):                                              # Blind panels between the piers
        a = first + round((i + 0.5) * (last - first) / n)
        put = face(outer, side)
        for b in (a - 1, a, a + 1):
            put(b, 6, 0, "accent")


wall_run(8, 2, 63, 4, "north")
wall_run(2, 8, 4, 54, "west")
wall_run(67, 8, 69, 54, "east")
wall_run(8, 58, 13, 60, "south")
wall_run(57, 58, 63, 60, "south")

# ---- The corner towers

def around(cx, cz, x, z):
    """The direction of the middle, for stairs that ring something round."""
    return ("south" if z < cz else "north") if abs(z - cz) >= abs(x - cx) else ("east" if x < cx else "west")


def disc(cx, cz, r):
    reach = math.ceil(r)
    return [(x, z, math.hypot(x - cx, z - cz)) for x in range(cx - reach, cx + reach + 1) for z in range(cz - reach, cz + reach + 1)
            if math.hypot(x - cx, z - cz) <= r and 0 <= x < 72 and 0 <= z < 72]


def watchtower(cx, cz, ix, iz):
    """Round, with a winding stair, a glazed cabin that leans out over the wall, and a searchlight on top. The yard lies towards ix, iz."""
    for x, z, r in disc(cx, cz, 4.2):
        d.clear(x, 1, z, x, 24, z)
        d.set(x, 0, z, "foundation")
        if r > 3.2:
            d.box(x, 1, z, x, 12, z, "wall")
            d.box(x, 1, z, x, 2, z, "foundation")
            for y in (TOP, 12):
                d.set(x, y, z, "trim")
            if abs(x - cx) == 0 or abs(z - cz) == 0:
                d.box(x, 3, z, x, 7, z, "accent")
                d.box(x, 9, z, x, 11, z, "accent")
            elif abs(x - cx) == 3 and abs(z - cz) == 2 and (x - cx) * ix < 0:
                d.box(x, 4, z, x, 5, z, BARS)
        else:
            d.set(x, TOP, z, "wood")
            d.set(x, 13, z, "wood")
            d.set(x, 0, z, "paving_2")
    spiral(cx, cz, 0, 13)
    for x, z, r in disc(cx, cz, 5.2):                               # The cabin
        if r > 4.2:
            d.set(x, 12, z, stairs("trim", around(cx, cz, x, z), top=True))
            corner = abs(abs(x - cx) - abs(z - cz)) <= 1
            d.set(x, 13, z, "trim")
            d.set(x, 14, z, "wall")
            d.box(x, 15, z, x, 16, z, "accent" if corner else GLASS)
            d.set(x, 17, z, "trim")
        else:
            d.clear(x, 14, z, x, 17, z)
            if r > 1.5:
                d.set(x, 13, z, "wood")
    d.set(cx, 14, cz, "trim_wall")
    top = cone(cx, cz, 5.2, 18, 0.75)
    d.box(cx, 17, cz, cx, 18, cz, LAMP)
    d.set(cx, top, cz, LAMP)
    d.set(cx, top + 1, cz, slab("trim"))
    for a in (3, 4):                                                # From the yard; and on to the walk both ways
        d.clear(cx + ix * a, 1, cz + iz, cx + ix * a, 3, cz + iz)
        d.clear(cx + ix * a, TOP + 1, cz - iz, cx + ix * a, TOP + 2, cz - iz)
        d.clear(cx - ix, TOP + 1, cz + iz * a, cx - ix, TOP + 2, cz + iz * a)
    d.set(cx + ix * 3, 13, cz, "wood")


TOWERS = ((5, 5, 1, 1), (66, 5, -1, 1), (5, 57, 1, -1), (66, 57, -1, -1))
for tower in TOWERS:
    watchtower(*tower)

# ------------------------------------------------------------------------------------------------ The cell house

R = 18.5
FLOORS = (0, 5, 10)
EAVES = 16


def polar(x, z):
    return math.hypot(x - CX, z - CZ), math.degrees(math.atan2(z - CZ, x - CX)) % 360


def sector(angle):
    return round(angle / 18) % 20


def beside(x, z, angle):
    """How far a place lies off the ray at this angle."""
    a = math.radians(angle)
    return abs((x - CX) * math.sin(a) - (z - CZ) * math.cos(a))


def divides(x, z):
    """Whether a cell's side wall stands here."""
    r, angle = polar(x, z)
    edge = round((angle - 9) / 18) * 18 + 9
    a = math.radians(edge)
    return beside(x, z, edge) <= 0.5 * max(abs(math.cos(a)), abs(math.sin(a))) + 0.06


BANDS = {0: ("cyan_terracotta", "light_gray_concrete"), 5: ("green_terracotta", "white_concrete"), 10: ("yellow_terracotta", "white_concrete")}
RING = [(x, z) for x in range(6, 47) for z in range(6, 47) if polar(x, z)[0] <= R]
for x, z in RING:
    r, angle = polar(x, z)
    d.clear(x, 1, z, x, 40, z)
    d.set(x, 0, z, "foundation" if r > 17.2 else check("paving", "paving_2")(x, 0, z) if r > 12 else "trim" if 8.4 < r <= 9.4 else "paving")
    for level in FLOORS[1:]:
        if 8.8 < r <= 17.2:
            d.set(x, level, z, "trim" if r <= 9.8 else "paving" if r <= 12 else "smooth_stone")
    if r > 17.2:
        d.box(x, 1, z, x, EAVES, z, "wall")
        d.box(x, 1, z, x, 2, z, "foundation")
    elif r > 13:
        d.set(x, 15, z, "wood")
        if divides(x, z):
            for level in FLOORS:
                low, high = BANDS[level]
                d.box(x, level + 1, z, x, level + 4, z, lambda x, y, z: low if y <= level + 1 else high)
    elif r > 12:
        for level in FLOORS:
            off = beside(x, z, sector(angle) * 18)
            for y in range(1, 5):
                d.set(x, level + y, z, "trim" if y == 4 else "accent" if divides(x, z) or off > 1.9 else None if off < 0.8 and y < 4 else BARS)
        d.set(x, 15, z, "trim")
    elif r > 8.8:
        if r <= 9.8:
            for level in FLOORS[1:]:
                d.set(x, level + 1, z, BARS)
    # Pillars that carry the galleries and then the roof
    if 8.8 < r <= 9.9 and beside(x, z, round((angle - 9) / 36) * 36 + 9) < 0.55:
        d.box(x, 1, z, x, 22, z, "accent")
        for level in (4, 9):
            d.set(x, level, z, "trim")

# Outer face: a pier between every two cells, courses, a corbelled top
for x in range(5, 48):
    for z in range(5, 48):
        r, angle = polar(x, z)
        if R < r <= R + 1.05:
            edge = round((angle - 9) / 18) * 18 + 9
            if beside(x, z, edge) < 0.75:
                d.box(x, 1, z, x, EAVES - 1, z, "accent")
                d.box(x, 1, z, x, 2, z, "foundation")
                d.set(x, EAVES - 1, z, stairs("trim", around(CX, CZ, x, z)))
            else:
                for y in (5, 10):
                    d.set(x, y, z, slab("trim", top=True))
            d.set(x, EAVES, z, stairs("trim", around(CX, CZ, x, z), top=True))
for i in range(20):                                                 # Windows, one to a cell and level
    a = math.radians(18 * i)
    for x, z in RING:
        r, angle = polar(x, z)
        if r > 17.2 and beside(x, z, 18 * i) < 0.9 and abs((angle - 18 * i + 180) % 360 - 180) < 9:
            for level in FLOORS:
                if r > 17.2:
                    d.set(x, level + 3, z, BARS if level or True else None)
                    d.set(x, level + 4, z, "trim")

# The roof: a cone with ribs of glass, and a lantern to crown it
for x in range(5, 48):
    for z in range(5, 48):
        r, angle = polar(x, z)
        if r <= 19.6 and r > 6.4:
            high = round((19.6 - r) * 0.75 * 2) / 2
            low = max(0, round((19.6 - r - 1) * 0.75 * 2) / 2 - 0.5)
            glazed = 8.5 < r < 16 and beside(x, z, round(angle / 36) * 36) < 1.7
            for h in range(int(low), int(high) + 1):
                if h + 0.5 <= high:
                    d.set(x, EAVES + 1 + h, z, GLASS if glazed else "roof")
                elif h <= high and not glazed:
                    d.set(x, EAVES + 1 + h, z, slab("roof"))
        if 5.6 < r <= 6.9:
            for y in range(26, 32):
                d.set(x, y, z, "trim" if y in (26, 31) else "accent" if beside(x, z, round((angle - 22.5) / 45) * 45 + 22.5) < 0.7 else GLASS)
        if 6.9 < r <= 7.9:
            d.set(x, 31, z, stairs("trim", around(CX, CZ, x, z), top=True))
peak = cone(CX, CZ, 7.9, 32, 0.75)
d.box(CX, peak, CZ, CX, peak + 1, CZ, "trim_wall")
d.box(CX, peak + 2, CZ, CX, peak + 4, CZ, "lightning_rod[facing=up]")

# ---- The watchtower in the middle
for x, z, r in disc(CX, CZ, 3.6):
    if r > 1.5:
        d.box(x, 1, z, x, 13, z, lambda x, y, z: "green_terracotta" if y < 3 else WHITE)
    d.set(x, 1, z, "foundation" if r > 1.5 else None)
    if r > 2.3:
        for y in (5, 10):
            d.set(x, y, z, "trim")
    d.set(x, 13, z, "wood")
spiral(CX, CZ, 0, 13)
for x, z, r in disc(CX, CZ, 4.6):
    if r > 3.6:
        d.set(x, 12, z, stairs("trim", around(CX, CZ, x, z), top=True))
        d.set(x, 13, z, "trim")
        d.set(x, 14, z, "accent")
        d.box(x, 15, z, x, 16, z, "tinted_glass")
        d.set(x, 17, z, "trim")
    elif r > 1.5:
        d.set(x, 13, z, "wood")
top = cone(CX, CZ, 4.6, 18, 0.7)
d.box(CX, top, CZ, CX, 25, CZ, "iron_chain[axis=y]")
d.box(CX, 17, CZ, CX, 18, CZ, LAMP)
d.clear(CX + 2, 1, CZ + 1, CX + 3, 2, CZ + 1)                        # Its door
gate(CX + 3, CZ + 1, 0, "west")
# Two bridges to it
d.box(CX - 1, 5, CZ + 2, CX - 1, 5, CZ + 9, "wood")
d.clear(CX - 1, 6, CZ + 2, CX - 1, 7, CZ + 9)
d.box(CX - 9, 10, CZ - 1, CX - 2, 10, CZ - 1, "wood")
d.clear(CX - 9, 11, CZ - 1, CX - 2, 12, CZ - 1)
for a in range(4, 9):
    d.box(CX - 2, 5, CZ + a, CX - 2, 6, CZ + a, BARS)
    d.box(CX, 5, CZ + a, CX, 6, CZ + a, BARS)
    d.box(CX - a, 10, CZ - 2, CX - a, 11, CZ - 2, BARS)
    d.box(CX - a, 10, CZ, CX - a, 11, CZ, BARS)

# ---- Iron stairs: from the floor to the first gallery, and along it to the second
d.flight(CX - 4, 1, CZ + 1, "west", 5, 2, "polished_deepslate", None)
for z in (CZ, CZ + 1):
    d.clear(CX - 9, 6, z, CX - 8, 8, z)
d.box(CX - 9, 5, CZ, CX - 9, 5, CZ + 1, "trim")
d.box(CX + 3, 5, CZ - 8, CX + 6, 5, CZ - 7, "trim")
d.box(CX - 5, 10, CZ - 8, CX - 3, 10, CZ - 7, "trim")
d.clear(CX + 3, 6, CZ - 8, CX + 5, 7, CZ - 8)
d.clear(CX + 3, 6, CZ - 9, CX + 5, 6, CZ - 9)
d.clear(CX - 5, 11, CZ - 9, CX - 3, 11, CZ - 8)
d.flight(CX + 2, 6, CZ - 7, "west", 5, 2, "polished_deepslate", None)
for i in range(5):
    d.set(CX + 2 - i, 7 + i, CZ - 6, BARS)
for x in range(CX + 3, CX + 7):
    d.set(x, 6, CZ - 6, BARS) if d.get(x, 5, CZ - 6) is None else None
d.box(CX + 3, 5, CZ - 6, CX + 6, 5, CZ - 6, "trim")
d.box(CX + 3, 6, CZ - 6, CX + 6, 6, CZ - 6, BARS)
d.box(CX - 5, 10, CZ - 6, CX - 3, 10, CZ - 6, "trim")
d.box(CX - 5, 11, CZ - 6, CX - 3, 11, CZ - 6, BARS)

# ================================================================================================ The cells

COLOURS = ["gray", "light_gray", "brown", "blue", "light_blue", "green", "cyan"]
BOOKS = "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true]"
# What each man filled his cell with: (on the floor, on top of it), the first ones nearest the window
LIVES = [
    [("barrel[facing=up]", "potted_fern"), ("moss_block", "azalea"), ("water_cauldron[level=2]", None)],                       # Gardener
    [("bookshelf", "bookshelf"), ("bookshelf", "white_candle[candles=2,lit=false]"), ("lectern[facing=south]", None)],        # Reader
    [("crafting_table", "white_wool_slab[type=bottom]"), ("wood", "red_candle[candles=3,lit=false]"), ("blue_wool", "yellow_wool")],     # Painter
    [("note_block", None), ("jukebox", None)],                                                                                  # Musician
    [("hay_block[axis=y]", "iron_bars"), ("barrel[facing=up]", "potted_dandelion")],                                            # He kept a bird
    [("loom[facing=south]", "red_wool_slab[type=bottom]"), ("white_wool", "blue_wool_slab[type=bottom]"), ("yellow_wool", None)],         # Weaver
    [("wood", "white_candle[candles=4,lit=false]"), ("wood_slab[type=bottom]", "purple_candle[candles=2,lit=false]")],          # He prayed
    [("chiseled_stone_bricks", "stone_brick_wall"), ("stonecutter[facing=south]", None)],                                       # Sculptor
    [("cartography_table", None), ("barrel[facing=up]", "flower_pot")],                                                         # Maps of places he never saw
    [("wood_fence", "white_carpet"), ("wood_fence", "wood_pressure_plate")],                                                    # He built bridges of matches
    [("polished_blackstone_slab[type=bottom]", None), ("gray_wool", "iron_trapdoor[facing=south,half=bottom,open=false]")],     # Weights
    [("composter[level=5]", None), ("brewing_stand", None), ("barrel[facing=up]", "potted_red_mushroom")],                      # He brewed something
    [("smooth_quartz", "white_candle[candles=1,lit=false]"), ("smooth_quartz", None)],                                          # The tidiest man in the house
    [("barrel[facing=up]", "barrel[facing=up]"), ("barrel[facing=up]", None), ("brown_wool", "red_wool_slab[type=bottom]")],    # The one who could get you things
    [("fletching_table", None)],
    [("wood_slab[type=bottom]", "cake[bites=5]")],
    [],
    [("barrel[facing=up]", "potted_cactus")],
    [("wood", BOOKS)],
]


def cell(i, level=0):
    """Everything between the two walls of one sector: (how far in, how far aside, x, z), the back first."""
    a = math.radians(18 * i)
    found = []
    for x, z in RING:
        r, angle = polar(x, z)
        if 13 < r <= 17.2 and sector(angle) == i and not divides(x, z):
            found.append((r - 13, -(x - CX) * math.sin(a) + (z - CZ) * math.cos(a), x, z))
    return sorted(found, key=lambda p: -p[0])


def furnish(i, level, life, colour, bunk=False, stripped=False):
    y = level + 1
    side = 1 if (i + level) % 2 else -1
    places = cell(i)
    at = {(x, z): (u, v) for u, v, x, z in places}
    best = None
    for (x, z), (u, v) in at.items():
        for name, (dx, dz) in SIDES.items():
            other = at.get((x + dx, z + dz))
            if other and other[0] > u > 0.6 and v * side > 0.75 and other[1] * side > 0.75:
                worth = u + other[0] + 0.7 * (v + other[1]) * side
                if best is None or worth > best[0]:
                    best = (worth, x, z, name)
    used = set()
    if best:
        _, x, z, name = best
        dx, dz = SIDES[name]
        used = {(x, z), (x + dx, z + dz)}
        if stripped:                                                # Only the frame is left
            for a, b in used:
                d.set(a, y, b, f"wood_trapdoor[facing={name},half=top,open=false]")
        else:
            d.bed(x, y, z, name, colour)
        if bunk:
            for a, b in used:
                d.set(a, y + 2, b, "wood_slab[type=bottom]")
    rest = [p for p in places if p[2:] not in used and p[0] > 1.0 and (p[1] * side < -0.8 or p[0] > 3.2 and abs(p[1]) < 0.8)]
    rest.sort(key=lambda p: -p[0] + 0.3 * abs(p[1]))
    if rest:                                                        # The bucket, or a proper pan
        u, v, x, z = rest.pop(0)
        if (i + level // 5) % 3:
            toilet(x, y, z, around(CX, CZ, x, z))
        else:
            d.set(x, y, z, "cauldron")
    for (u, v, x, z), (low, high) in zip(rest, life):
        way = "facing=" + around(CX, CZ, x, z)
        d.set(x, y, z, low.replace("facing=south", way))
        if high:
            d.set(x, y + 1, z, high.replace("facing=south", way))


SPECIAL = {(0, 0), (0, 5), (0, 15), (0, 2), (0, 3), (0, 6), (0, 7), (0, 12), (0, 13), (0, 14), (5, 15), (10, 13)}
n = 0
for level in FLOORS:
    for i in range(20):
        if (level, i) not in SPECIAL:
            furnish(i, level, LIVES[(n * 7 + 3) % len(LIVES)], COLOURS[(n * 3) % 7], bunk=n % 6 == 4, stripped=n % 11 == 5)
            n += 1


def merged(first, last):
    """The places of two or more cells as one room, the walls between them taken out: (how far in, sector, x, z)."""
    found = []
    for x, z in RING:
        r, angle = polar(x, z)
        t = angle / 18
        if 13 < r <= 17.2 and first - 0.5 < t < last + 0.5 and not (divides(x, z) and (abs(t - first) > 0.36 and t < first or t > last + 0.36)):
            found.append((r - 13, t, x, z))
            d.clear(x, 1, z, x, 4, z)
    return found


# ---- Three ways through the ground floor: east to the yard, south to the front, north to the wall
for x1, z1, x2, z2 in ((38, 25, 45, 27), (25, 38, 27, 45), (25, 7, 27, 14)):
    d.box(x1, 0, z1, x2, 0, z2, "paving_2")
    d.clear(x1, 1, z1, x2, 3, z2)
d.box(44, 4, 25, 45, 4, 27, "trim")
d.box(25, 4, 7, 27, 4, 8, "trim")

# ---- The library: two cells without a wall between them
for u, t, x, z in merged(2, 3):
    d.set(x, 0, z, "wood")
    if u > 3.1:
        if 2.35 < t < 2.65:
            d.set(x, 1, z, "lectern[facing=north]")
        else:
            d.box(x, 1, z, x, 2, z, "bookshelf")
    elif 1.6 < u < 2.5 and 2.35 < t < 2.65:
        d.set(x, 1, z, "wood_slab[type=top]")

# ---- Barber, search room, showers, linen
for u, v, x, z in cell(6):
    d.set(x, 0, z, BLACK if (x + z) % 2 else WHITE)
    if u > 3:
        d.set(x, 1, z, TILE)
        d.set(x, 2, z, "light_blue_stained_glass" if abs(v) < 1 else "white_candle[candles=2,lit=false]")
    elif 1.2 < u < 2.3 and v > 0.8:
        d.set(x, 1, z, "red_wool_stairs[facing=north,half=bottom]")
for k, (u, v, x, z) in enumerate(p for p in cell(7) if abs(p[1]) > 0.9 and p[0] > 1):
    if k == 0:
        d.loot(x, 1, z, "tools", around(CX, CZ, x, z))
    else:
        d.set(x, 1, z, "iron_block" if v < 0 else "barrel[facing=up]")
for u, t, x, z in merged(12, 13):
    d.set(x, 0, z, "light_blue_concrete" if (x + z) % 2 else WHITE)
    if u > 3.2:
        d.set(x, 4, z, "copper_block")
        if (x + z) % 2:
            d.set(x, 3, z, "hopper[facing=down]")
for k, (u, v, x, z) in enumerate(p for p in cell(14) if p[0] > 2.4 or abs(p[1]) > 0.9 and p[0] > 1):
    d.box(x, 1, z, x, 1 + k % 3, z, ("white_wool", "light_gray_wool", "white_wool", "barrel[facing=up]")[k % 4])

# ---- One cell on the first ring is padded; one on the second holds the way up to the loft
for u, v, x, z in cell(15):
    d.set(x, 5, z, "white_wool")
for x, z in RING:
    r, angle = polar(x, z)
    if 13 < r <= 17.2 and divides(x, z) and abs(angle - 270) < 11:
        d.box(x, 6, z, x, 9, z, "white_wool")
HX, HZ = min(cell(13), key=lambda p: abs(p[0] - 2.6) + abs(p[1]))[2:]
for u, v, x, z in cell(13):
    if abs(v) > 1.4 and u > 1 and abs(x - HX) + abs(z - HZ) > 1:
        d.box(x, 11, z, x, 11 + (x + z) % 2, z, "barrel[facing=up]" if (x * z) % 3 else "white_wool")
back = around(CX, CZ, HX, HZ)                                       # The ladder leans on a post further out
bx, bz = HX - SIDES[back][0], HZ - SIDES[back][1]
d.box(bx, 11, bz, bx, 15, bz, "wood")
d.box(HX, 11, HZ, HX, 15, HZ, f"ladder[facing={back}]")
d.clear(HX, 16, HZ, HX, 18, HZ)

# ---- The loft over the cells: what they had with them when they came
for x, z in RING:
    r, angle = polar(x, z)
    if 12 < r <= 13:
        d.set(x, 16, z, BARS)
    elif 15.0 < r <= 16.2 and math.hypot(x - HX, z - HZ) > 2.5:
        thing = {0: "brown_wool", 1: "barrel[facing=up]", 2: "red_wool_slab[type=bottom]", 3: "black_wool_slab[type=bottom]", 4: "barrel[facing=up]", 5: "blue_wool_slab[type=bottom]"}.get((x * 7 + z * 13) % 11)
        if thing:
            d.set(x, 16, z, thing)
    if 13.6 < r <= 14.6 and beside(x, z, round((angle - 18) / 36) * 36 + 18) < 0.6:
        d.box(x, 16, z, x, 19, z, log("wood_beam"))
for x, z, side in ((26, 40, "north"), (40, 28, "west"), (12, 28, "east")):
    d.loot(x, 16, z, "home", side)
d.set(38, 16, 19, "jukebox")
d.box(36, 16, 36, 36, 16, 37, "hay_block[axis=z]")                  # Pigeons
d.set(36, 17, 36, "white_carpet")

# ---- The great floor: long tables for meals, billiards, the landing officer's desk
for x, z in RING:
    r, angle = polar(x, z)
    if any(abs(angle - a) < 24 for a in (45, 135, 315)):
        if 6.4 < r <= 7.4:
            d.set(x, 1, z, "wood_slab[type=top]")
            if (x * 3 + z) % 5 == 0:
                d.set(x, 2, z, "white_carpet")
        elif 4.8 < r <= 5.6:
            d.set(x, 1, z, "wood_slab[type=bottom]")
d.box(19, 1, 20, 20, 1, 22, "green_wool")
d.set(19, 2, 21, "white_candle[candles=1,lit=false]")
d.set(20, 2, 22, "red_candle[candles=2,lit=false]")
d.set(34, 1, 24, "wood")
d.set(34, 2, 24, "lectern[facing=west]")
# In the lookout: a desk under the dark glass, a bell, and the rifles
d.box(29, 14, 25, 29, 14, 27, stairs("wood", "west", top=True))
d.set(29, 15, 25, "lever[face=floor,facing=north,powered=false]")
d.set(29, 15, 27, "bell[attachment=floor,facing=west]")
d.loot(24, 14, 28, "armory", "north")

# ================================================================================================ The front: a gatehouse between two wings

FA, FB = 46, 60                                                     # North and south walls


def stair(x, z, floors, main="north", floor=GREY):
    """A staircase in 5 x 7 blocks, turning on each half storey; the landings are on the `main` side, five layers apart."""
    def at(row):
        return z + row if main == "north" else z + 6 - row
    away = opposite(main)
    d.clear(x, 1, z, x + 4, floors[-1] + 3, z + 6)
    for level in floors:
        for row in range(3):
            d.box(x, level, at(row), x + 4, level, at(row), floor)
    for level in floors[:-1]:
        for i in range(3):
            d.box(x, level + 1 + i, at(2 + i), x + 1, level + 1 + i, at(2 + i), stairs("trim", away))
            if i:
                d.box(x, level + i, at(2 + i), x + 1, level + i, at(2 + i), stairs("trim", main, top=True))
        d.box(x, level + 3, at(5), x + 4, level + 3, at(6), "trim")
        for i in range(2):
            d.box(x + 3, level + 4 + i, at(4 - i), x + 4, level + 4 + i, at(4 - i), stairs("trim", main))
            d.box(x + 3, level + 3 + i, at(4 - i), x + 4, level + 3 + i, at(4 - i), stairs("trim", away, top=True))
        d.box(x + 2, level + 1, at(3), x + 2, level + 5, at(4), BARS)


def wing(x1, x2):
    d.box(x1, 0, FA, x2, 0, FB, "foundation")
    d.clear(x1, 1, FA, x2, 12, FB)
    d.walls(x1, 1, FA, x2, 10, FB, "wall")
    d.walls(x1, 1, FA, x2, 2, FB, "foundation")
    for level in (0, 5):
        d.box(x1 + 1, level, FA + 1, x2 - 1, level, FB - 1, GREY)
    d.box(x1 + 1, 10, FA + 1, x2 - 1, 10, FB - 1, "flat_roof")


wing(14, 33)
wing(39, 57)
for side, plane, a1, a2 in (("south", FB, 14, 26), ("south", FB, 46, 57), ("north", FA, 14, 33), ("north", FA, 39, 57), ("west", 14, FA, FB), ("east", 57, FA, FB)):
    course(side, plane, a1, a2, 5, slab("trim", top=True))
    crown(side, plane, a1, a2, 10)
for x in (14, 20, 26):
    pier("south", FB, x, 1, 11)
for x in (46, 57):
    pier("south", FB, x, 1, 11)
for x in (14, 20, 33, 39, 45, 51, 57):
    pier("north", FA, x, 1, 11)
for z in (47, 53, 59):
    pier("east", 57, z, 1, 11)
for a, b in ((16, 18), (22, 24)):
    window("south", FB, a, b, 3, 3, arch=False)
    window("south", FB, a, b, 7, 8)
for a, b in ((16, 18), (29, 31), (41, 43), (47, 49), (53, 55)):
    window("north", FA, a, b, 2, 3)
    window("north", FA, a, b, 7, 8)
window("north", FA, 22, 24, 7, 8)
for a, b in ((49, 51), (55, 57)):
    window("east", 57, a, b, 2, 3)
    window("east", 57, a, b, 7, 8)
for a, b in ((49, 51), (55, 57)):
    window("west", 14, a, b, 7, 8)

# ---- The gatehouse itself
GT = 17
d.box(33, 0, FA, 39, 0, 63, "paving_2")
d.clear(33, 1, FA, 39, 30, 62)
for x in (33, 39):
    d.box(x, 1, FA, x, GT, 62, "wall")
    d.box(x, 1, FA, x, 2, 62, "foundation")
for z in (FA, 62):
    d.box(33, 1, z, 39, GT, z, "wall")
    d.box(34, 1, z, 38, 8, z, "air")
    d.box(34, 8, z, 38, 8, z, "trim")
    d.set(34, 7, z, stairs("trim", "west", top=True))
    d.set(38, 7, z, stairs("trim", "east", top=True))
    d.box(35, 7, z, 37, 7, z, slab("trim", top=True)) if z == FA else None
d.box(34, 9, 47, 38, 9, 61, "wood")
d.box(34, 8, 52, 38, 8, 52, log("wood_beam", "x"))
d.box(34, 8, 57, 38, 8, 57, log("wood_beam", "x"))
for x in (30, 42):                                                  # Two stout round towers
    for a, z, r in disc(x, 62, 3.7):
        d.clear(a, 1, z, a, 30, z)
        d.set(a, 0, z, "foundation")
        if r > 2.7:
            d.box(a, 1, z, a, 18, z, "wall")
            d.box(a, 1, z, a, 2, z, "foundation")
            for y in (5, 10, 16):
                d.set(a, y, z, "trim")
            if a == x or z == 62:
                for y in (3, 4, 7, 8, 12, 13, 14):
                    if z >= 62:
                        d.set(a, y, z, BARS if y != 14 else "trim")
        else:
            for y in (5, 10):
                d.set(a, y, z, "wood")
            d.set(a, 17, z, "wood")
    for a, z, r in disc(x, 62, 4.7):
        if r > 3.7 and (z > 61 or a not in range(34, 39)) and z > 60:
            d.set(a, 16, z, stairs("trim", around(x, 62, a, z), top=True))
        if r > 3.7 and z > 60:
            d.set(a, 17, z, "trim")
            d.set(a, 18, z, "wall" if (a + z) % 2 else slab("trim"))
    top = cone(x, 62, 3.7, 19, 1.5)
    d.box(x, top, 62, x, top + 1, 62, "wood_fence")
for z in range(FA, 63):
    for x in (33, 39):
        d.set(x, GT, z, "wall")
top = d.gable_roof(32, FA - 1, 40, 63, GT + 1, ridge="z", gable="wall")
d.box(34, 15, 47, 38, 15, 61, None)
# The clock over the arch
for a in range(34, 39):
    for y in range(11, 16):
        far = math.hypot(a - 36, y - 13)
        if far <= 2.3:
            d.set(a, y, 62, WHITE if far < 1.9 else "trim")
        if 2.3 < far <= 2.9:
            d.set(a, y, 62, "trim")
for a in range(34, 39):
    for y in range(11, 16):
        if math.hypot(a - 36, y - 13) <= 2.3:
            d.set(a, y, 63, WHITE)
            d.set(a, y, 62, "wall")
        elif True:
            d.set(a, y, 63, "trim")
for a, y in ((36, 13), (36, 14), (36, 15), (35, 12)):                   # Twenty to twelve, or so
    d.set(a, y, 63, "black_concrete")
for a, y in ((34, 13), (38, 13), (36, 11)):
    d.set(a, y, 64, "polished_blackstone_button[face=wall,facing=south,powered=false]")
d.box(34, 10, 63, 38, 10, 63, stairs("trim", "north", top=True))
d.box(34, 16, 63, 38, 16, 63, slab("trim"))
window("north", FA, 35, 37, 12, 14)
d.set(36, 10, 64, "trim_wall")
# Outer gates folded back, a portcullis half raised, and the inner grille
for x in (34, 38):
    d.box(x, 1, 58, x, 6, 60, "wood")
    for y in (2, 5):
        d.box(35 if x == 34 else 37, y, 59, 35 if x == 34 else 37, y, 59, f"iron_trapdoor[facing={'east' if x == 34 else 'west'},half=bottom,open=true]")
d.box(34, 5, 62, 38, 7, 62, BARS)
d.set(34, 7, 62, stairs("trim", "west", top=True))
d.set(38, 7, 62, stairs("trim", "east", top=True))
d.box(34, 1, 50, 38, 7, 50, BARS)
d.clear(35, 1, 50, 37, 3, 50)
for z in (54,):
    d.set(36, 7, z, "iron_chain[axis=y]")
    d.set(36, 8, z, "iron_chain[axis=y]")
    d.set(36, 6, z, LAMP)
# Doors out of the passage
for x, side in ((33, "west"), (39, "east")):
    for z in (48, 56):
        d.clear(x, 1, z, x, 2, z)
        gate(x, z, 0, side)
        d.set(x, 3, z, "trim")
# The bridge between the wings, over the passage
d.box(34, 5, 47, 38, 5, 49, "trim")
d.box(34, 6, 47, 38, 6, 47, "wood_fence")
d.box(34, 6, 49, 38, 6, 49, BARS)
d.box(34, 7, 49, 38, 8, 49, BARS)
for x in (33, 39):
    d.clear(x, 6, 48, x, 7, 48)
    d.set(x, 8, 48, "trim")

# ---- West wing, below: reception, property, visits
partition(15, 50, 32, 50, 0)
d.box(15, 1, 50, 20, 4, 50, None)
partition(20, 51, 20, 54, 0)
stair(15, 47, (0, 5, 10), "north")
partition(21, 54, 32, 54, 0)
d.box(15, 1, 54, 20, 4, 54, WHITE)
partition(26, 51, 26, 59, 0)
d.box(25, 1, FA, 27, 3, FA, "air")
d.box(24, 1, 47, 32, 1, 49, None)
d.clear(20, 1, 47, 20, 4, 50)
partition(20, 50, 20, 54, 0)
d.clear(22, 1, 50, 25, 4, 50)                                       # The property counter: everything you own, please
d.box(22, 1, 50, 25, 1, 50, "wood")
d.box(22, 4, 50, 25, 4, 50, "wood")
d.box(22, 2, 50, 22, 3, 50, BARS)
d.set(24, 2, 50, "lectern[facing=north]")
d.set(25, 2, 50, "bell[attachment=floor,facing=north]")
shelves(21, 53, 25, 53, 1, 3, ["barrel[facing=north]", "brown_wool", "wood_slab[type=top]", "barrel[facing=north]", "gray_wool", "wood_slab[type=top]"])
d.loot(21, 1, 52, "home", "east")
doorway(26, 52, 0, "west", open=True)
gate(29, 50, 0, "south")                                            # Reception: scales, a line to stand on, clothes for the next size up
d.box(27, 0, 51, 32, 0, 53, "white_concrete")
d.box(27, 0, 52, 32, 0, 52, "yellow_concrete")
d.box(31, 1, 53, 32, 2, 53, "light_gray_wool")
d.set(30, 1, 53, "gray_wool")
d.set(32, 1, 51, "heavy_weighted_pressure_plate")
d.box(32, 2, 52, 32, 3, 52, None)
d.set(27, 1, 53, "loom[facing=north]")
gate(28, 54, 0, "south")
# Waiting room for visitors
d.box(27, 0, 55, 32, 0, 59, "floor")
bench(30, 55, 32, 55, 1, "south")
d.set(32, 1, 58, "wood")
d.set(32, 2, 58, "potted_fern")
d.set(27, 1, 55, "yellow_wool_slab[type=bottom]")                   # Toys for the children
doorway(26, 58, 0, "west")
# The visiting room: two sides, glass between them
d.box(15, 0, 55, 25, 0, 59, "light_gray_concrete")
d.box(15, 0, 58, 25, 0, 59, "floor")
d.box(15, 1, 57, 25, 1, 57, "wood")
d.box(15, 2, 57, 25, 4, 57, GLASS)
for x in range(15, 26, 2):
    d.box(x, 1, 56, x, 2, 56, "green_terracotta") if x not in (15, 25) else None
    d.box(x, 1, 58, x, 2, 58, "green_terracotta") if x not in (15, 25) else None
for x in (16, 18, 20, 22, 24):
    d.set(x, 2, 57, "white_stained_glass")
    seat(x, 1, 56, "south", "polished_andesite")
    if x != 20:
        seat(x, 1, 58, "north")
d.set(18, 1, 58, "pink_wool_slab[type=bottom]")                     # A child's drawing kit left on a stool
gate(21, 54, 0, "south")
d.clear(21, 1, 53, 21, 3, 53)
d.set(21, 1, 52, None)
d.loot(25, 1, 52, "home", "west")
d.set(17, 4, 59, LAMP)
for x, z in ((18, 55), (23, 55), (29, 52), (29, 57), (23, 48), (30, 48)):
    d.set(x, 4, z, LAMP)

# ---- West wing, above: the infirmary and its doctor
d.box(15, 5, 54, 32, 5, 59, WHITE)
d.box(20, 5, 50, 32, 5, 59, lambda x, y, z: WHITE if (x + z) % 2 else "light_blue_terracotta")
partition(20, 50, 32, 50, 5, "light_blue_terracotta")
partition(20, 51, 20, 59, 5, "light_blue_terracotta")
d.box(15, 6, 54, 19, 9, 54, WHITE)
gate(24, 50, 5, "south")
for x in (22, 25, 28, 31):                                          # Beds under the windows and opposite
    if x != 25:
        d.bed(x, 6, 58, "south", "white")
        d.set(x - 1, 6, 59, "barrel[facing=up]")
for x in (28, 31):
    d.bed(x, 6, 52, "north", "white" if x == 28 else "red")
    d.set(x - 1, 6, 51, "barrel[facing=up]")
d.box(26, 6, 56, 26, 8, 59, "white_stained_glass_pane")
d.box(26, 6, 51, 26, 8, 52, "white_stained_glass_pane")
d.box(21, 6, 51, 22, 6, 51, TILE)
d.set(21, 7, 51, "brewing_stand")
d.set(22, 7, 51, "green_candle[candles=3,lit=false]")
d.loot(21, 6, 53, "medical", "east")
d.clear(20, 6, 56, 20, 7, 56)
doorway(20, 56, 5, "west")                                          # The dentist, who came on Tuesdays
d.set(17, 6, 57, "white_wool_stairs[facing=west,half=bottom]")
d.set(18, 6, 57, "white_wool_slab[type=bottom]")
d.set(17, 8, 58, LAMP)
d.set(17, 9, 58, "iron_chain[axis=y]")
d.box(15, 6, 55, 15, 6, 56, TILE)
d.set(15, 7, 55, "skeleton_skull[rotation=12]")
basin(15, 6, 59, "east")
d.loot(19, 6, 59, "medical", "north")
for x, z in ((23, 54), (29, 54), (24, 48), (30, 48)):
    d.set(x, 9, z, LAMP)

# ---- East wing, below: the guards' mess, lockers, the armoury
partition(40, 50, 51, 50, 0, "cyan_terracotta")
stair(52, 47, (0, 5, 10), "north")
d.box(51, 1, 50, 51, 4, 54, WHITE)
d.box(52, 1, 54, 56, 4, 54, WHITE)
d.box(47, 1, 51, 47, 4, 59, WHITE)
d.box(40, 0, 51, 46, 0, 59, "floor")
doorway(43, 50, 0, "south")
for x, thing in zip(range(40, 44), ("smoker[facing=south,lit=false]", "furnace[facing=south,lit=false]", "water_cauldron[level=1]", None)):
    d.set(x, 1, 51, thing) if thing else None
d.set(40, 2, 51, "cauldron")
d.box(43, 1, 54, 45, 1, 55, "wood")
d.set(44, 2, 54, "cake[bites=3]")
d.set(43, 2, 55, "white_candle[candles=2,lit=false]")
d.set(45, 2, 55, "decorated_pot[cracked=false,facing=north]")
for x in (43, 45):
    seat(x, 1, 53, "south")
    seat(x, 1, 56, "north")
d.set(46, 1, 58, "jukebox")
d.box(46, 1, 52, 46, 2, 52, "barrel[facing=west]")
d.loot(46, 1, 51, "kitchen", "west")
gate(49, 50, 0, "south")                                            # Lockers
for z in range(51, 54):
    d.box(48, 1, z, 48, 2, z, "iron_block")
d.set(48, 3, 52, "black_wool_slab[type=bottom]")
d.box(48, 1, 55, 56, 4, 55, BARS)                                   # The armoury's cage
d.box(48, 1, 55, 48, 4, 55, WHITE)
d.box(48, 0, 56, 56, 0, 59, "smooth_stone")
d.clear(50, 1, 55, 50, 2, 55)
gate(50, 55, 0, "south")
d.box(52, 1, 54, 56, 4, 54, WHITE)
d.box(51, 1, 54, 51, 4, 54, None)
for x in range(52, 57):
    d.set(x, 1, 59, "wood")
    d.set(x, 2, 59, ("tripwire_hook[facing=north,attached=false]", "lightning_rod[facing=up]", "lightning_rod[facing=up]", None, "lightning_rod[facing=up]")[x - 52])
d.loot(56, 1, 57, "armory", "west")
d.set(48, 1, 59, "target")
d.set(49, 1, 59, "barrel[facing=up]")
d.set(53, 1, 56, "polished_blackstone")
for x, z in ((43, 57), (49, 52), (51, 57), (43, 48), (49, 48)):
    d.set(x, 4, z, LAMP)

# ---- East wing, above: records, and bunks for the night shift
d.box(40, 5, 50, 56, 5, 59, "floor")
partition(40, 50, 51, 50, 5, "brown_terracotta")
d.box(51, 6, 51, 51, 9, 54, WHITE)
d.box(52, 6, 54, 56, 9, 54, WHITE)
d.box(50, 6, 55, 50, 9, 59, WHITE)
doorway(44, 50, 5, "south")
for z in (52, 54):                                                  # Every man a file
    d.box(42, 6, z, 48, 7, z, lambda x, y, z: "bookshelf" if (x * 5 + y * 3 + z) % 4 else "barrel[facing=south]")
    d.box(42, 8, z, 48, 8, z, "wood_slab[type=bottom]")
d.box(41, 6, 57, 43, 6, 57, "wood")
d.set(42, 7, 57, "lectern[facing=north]")
d.set(43, 7, 57, "potted_dead_bush")
d.loot(40, 6, 51, "office", "south")
d.loot(48, 6, 51, "books", "west")
d.clear(50, 6, 57, 50, 7, 57)
doorway(50, 57, 5, "east")
for z in (55, 58):
    d.bed(55, 6, z, "east", "blue" if z == 55 else "gray")
    d.set(55, 8, z, "wood_slab[type=bottom]")
    d.set(56, 8, z, "wood_slab[type=bottom]")
d.set(56, 6, 56, "barrel[facing=up]")
d.loot(51, 6, 59, "home", "north")
for x, z in ((44, 53), (45, 57), (53, 57), (44, 48)):
    d.set(x, 9, z, LAMP)

# ---- The gate room behind the clock
d.box(34, 9, 47, 38, 9, 61, "wood")
for x, side, step in ((33, "west", 1), (39, "east", -1)):           # Doors from the roofs of the wings
    d.clear(x, 11, 54, x, 12, 54)
    doorway(x, 54, 10, side)
    d.set(x + step, 10, 54, stairs("trim", side))
d.box(36, 10, 60, 36, 11, 60, "copper_block")                       # The clock's works
d.set(36, 12, 60, "waxed_copper_grate")
d.set(36, 13, 61, "iron_chain[axis=z]")
d.set(36, 13, 60, "waxed_copper_block")
d.box(35, 12, 60, 35, 12, 60, "iron_trapdoor[facing=west,half=bottom,open=true]")
d.box(37, 13, 60, 37, 13, 60, "iron_trapdoor[facing=east,half=bottom,open=true]")
d.box(34, 10, 57, 34, 11, 58, "iron_block")                         # The winch of the portcullis
d.set(38, 10, 58, "wood")
d.set(38, 11, 58, "lever[face=floor,facing=north,powered=false]")
d.bed(38, 10, 50, "north", "gray")
d.loot(34, 10, 48, "armory", "east")
d.set(36, 16, 54, LAMP)
d.box(36, 17, 54, 36, 20, 54, "iron_chain[axis=y]")
for x in (34, 38):
    for z in (51, 57):
        d.set(x, 16, z, stairs("wood", "west" if x == 34 else "east", top=True))

# ---- Stairheads, and steps down from the roofs to the wall
for x in (15, 52):
    d.walls(x - 1, 11, 46, x + 5, 13, 54, "wall")
    d.clear(x, 11, 47, x + 4, 13, 53)
    d.hip_roof(x - 2, 45, x + 6, 55, 14)
    d.box(x, 14, 47, x + 4, 14, 53, "wood")
    side = x + 5 if x == 15 else x - 1
    d.clear(side, 11, 48, side, 12, 48)
    doorway(side, 48, 10, "west" if x == 15 else "east")
for x, y, way in ((13, 10, "east"), (12, 9, "east"), (58, 10, "west"), (59, 9, "west")):
    d.clear(x, 9, 58, x, 13, 59)
    d.box(x, y, 58, x, y, 59, stairs("trim", way))
    if y == 10:
        d.box(x, 9, 58, x, 9, 59, "wall")
for x in (14, 57):
    d.clear(x, 11, 58, x, 13, 59)
    d.box(x, 10, 58, x, 10, 59, "trim")
for x, z in ((23, 53), (28, 57), (45, 53), (47, 57)):
    d.box(x, 11, z, x + 1, 11, z + 1, "trim")
    d.box(x, 12, z, x + 1, 12, z + 1, "copper_grate" if x % 2 else GLASS)

# ---- Rooms in the two gate towers: the porter below, a store above
for x in (30, 42):
    for y in (1, 6, 11):
        d.clear(x, y, 59, x, y + 1, 60)
        d.set(x, y + 2, 59, "trim")
        for z in (59, 60):
            if d.get(x, y - 1, z) is None or y == 11:
                d.set(x, y - 1, z, "wood")
    for y in (3, 8, 14):
        d.set(x, y + 1 if y < 14 else 16, 62, LAMP)
d.box(29, 1, 64, 31, 1, 64, "wood")
d.set(30, 2, 64, "lectern[facing=north]")
d.set(29, 2, 64, "bell[attachment=floor,facing=south]")
d.set(32, 1, 61, "barrel[facing=up]")
d.set(32, 2, 61, "tripwire_hook[facing=west,attached=false]")
d.loot(28, 6, 62, "medical", "east")
d.box(31, 6, 64, 31, 7, 64, "white_wool")
d.set(28, 11, 62, "hay_block[axis=x]")
d.loot(44, 1, 62, "office", "west")
d.set(42, 1, 64, "wood")
d.set(42, 2, 64, "potted_cactus")
d.box(41, 6, 64, 43, 7, 64, "bookshelf")
d.set(44, 11, 62, "barrel[facing=up]")
d.set(40, 11, 62, "target")

# ================================================================================================ North-east: workshops, chapel, and what is over it

KX1, KX2, KZ1, KZ2 = 47, 61, 8, 23
d.box(KX1, 0, KZ1, KX2, 0, KZ2, "foundation")
d.walls(KX1, 1, KZ1, KX2, 12, KZ2, "wall")
d.walls(KX1, 1, KZ1, KX2, 2, KZ2, "foundation")
d.box(KX1 + 1, 0, KZ1 + 1, KX2 - 1, 0, KZ2 - 1, "smooth_stone")
d.box(KX1 + 1, 6, KZ1 + 1, KX2 - 1, 6, KZ2 - 1, "floor")
d.box(KX1 + 1, 12, KZ1 + 1, KX2 - 1, 12, KZ2 - 1, "wood")
ridge = d.gable_roof(KX1 - 1, KZ1 - 1, KX2 + 1, KZ2 + 1, 13, ridge="z")
for side, plane in (("west", KX1), ("east", KX2)):
    for z in (8, 13, 18, 23):
        pier(side, plane, z, 1, 11)
        face(side, plane)(z, 12, 1, stairs("trim", opposite(side)))
    for z in (9, 14, 19):
        window(side, plane, z + 1, z + 2, 2, 4, glass=PANE)
        window(side, plane, z + 1, z + 2, 8, 10, glass=PANE)
    course(side, plane, KZ1, KZ2, 6, slab("trim", top=True))
    course(side, plane, KZ1, KZ2, 12, stairs("trim", opposite(side), top=True))
for x in (47, 51, 57, 61):
    pier("south", KZ2, x, 1, 12)
    pier("north", KZ1, x, 1, 12)
course("south", KZ2, KX1, KX2, 6, slab("trim", top=True))
course("north", KZ1, KX1, KX2, 6, slab("trim", top=True))
for a, b in ((48, 50), (58, 60)):
    window("north", KZ1, a, b, 2, 4, glass=PANE)
    window("south", KZ2, a, b, 8, 10, glass=PANE)
# The wheel window over the yard
for x in range(50, 59):
    for y in range(7, 16):
        far = math.hypot(x - 54, y - 10)
        if far <= 2.3:
            spoke = x == 54 or y == 10
            d.set(x, y, KZ2, "trim" if far < 0.5 else ["yellow_stained_glass", "orange_stained_glass", "red_stained_glass", "light_blue_stained_glass"][(abs(x - 54) + abs(y - 10) * 2) % 4])
        elif far <= 3.2:
            d.set(x, y, KZ2, "trim")
for x in range(52, 57):                                             # Three lights behind the altar
    if x != 53 and x != 55:
        for y in (8, 9, 10):
            d.set(x, y, KZ1, "blue_stained_glass" if x == 54 else "light_blue_stained_glass")
        d.set(x, 11, KZ1, "trim")
        d.set(x, 7, KZ1 - 1, slab("trim", top=True))
# Its little bell
d.box(53, ridge - 1, KZ2, 55, ridge + 1, KZ2, "wall")
d.box(53, ridge + 2, KZ2, 53, ridge + 3, KZ2, "accent")
d.box(55, ridge + 2, KZ2, 55, ridge + 3, KZ2, "accent")
d.set(54, ridge + 3, KZ2, "bell[attachment=ceiling,facing=south]")
d.box(53, ridge + 4, KZ2, 55, ridge + 4, KZ2, "trim")
d.set(53, ridge + 5, KZ2, stairs("roof", "east"))
d.set(55, ridge + 5, KZ2, stairs("roof", "west"))
d.set(54, ridge + 5, KZ2, "roof")
d.set(54, ridge + 6, KZ2, slab("roof"))
# Doors: a wide one to the yard, a small one to the lane
d.box(53, 1, KZ2, 55, 3, KZ2, "air")
d.box(52, 4, KZ2 + 1, 56, 4, KZ2 + 1, slab("trim"))
for x in (52, 56):
    d.box(x, 1, KZ2, x, 4, KZ2, "accent")
d.box(53, 4, KZ2, 55, 4, KZ2, "trim")
d.clear(KX1, 1, 12, KX1, 2, 12)
gate(KX1, 12, 0, "east")

# ---- Workshops
d.box(48, 1, 16, 53, 4, 16, None)
for z in (10, 13):                                                  # Mailbags on six looms
    for x in (56, 58):
        d.set(x, 1, z, f"loom[facing=south]")
        seat(x, 1, z + 1, "north")
d.box(60, 1, 9, 60, 2, 11, "white_wool")
d.box(60, 1, 12, 60, 1, 13, "light_gray_wool")
for z in (17, 20):                                                  # Joiners' benches
    d.box(56, 1, z, 58, 1, z, "wood")
    d.set(56, 2, z, "wood_slab[type=bottom]")
d.set(58, 2, 17, "stonecutter[facing=south]")
d.set(57, 1, 17, "crafting_table")
d.set(57, 1, 20, "smithing_table")
d.set(58, 2, 20, "white_candle[candles=1,lit=false]")
d.box(60, 1, 17, 60, 3, 19, log("wood_log", "z"))
d.set(60, 1, 21, "grindstone[face=floor,facing=west]")
d.box(51, 1, 9, 51, 4, 11, BARS)                                    # The tool cage: every tool its place on the board, and one place empty
d.box(48, 1, 12, 51, 4, 12, None)
d.box(49, 1, 11, 51, 4, 11, BARS)
d.clear(49, 1, 11, 49, 2, 11)
for x, tool in ((48, "tripwire_hook[facing=south,attached=false]"), (49, None), (50, "tripwire_hook[facing=south,attached=false]")):
    if tool:
        d.set(x, 3, 9, tool)
d.loot(50, 1, 9, "tools", "south")
d.set(48, 1, 9, "anvil[facing=north]")
d.set(48, 1, 10, "barrel[facing=up]")
d.box(49, 1, 18, 49, 1, 19, None)
for x, z in ((51, 14), (57, 12), (57, 19), (51, 20)):
    d.set(x, 5, z, LAMP)
# The stair to the chapel, along the west wall
d.flight(48, 1, 20, "north", 6, 2, "trim", "trim")
for i in range(6):
    d.set(50, 1 + i, 20 - i, "wood_fence")
    d.box(50, 1, 20 - i, 50, i, 20 - i, "wall") if i else None
for z in range(15, 21):
    d.set(50, 7, z, "wood_fence")
d.box(48, 7, 21, 50, 7, 21, "wood_fence")

# ---- The chapel
d.box(53, 6, 9, 55, 6, 22, "red_wool")
d.box(51, 6, 9, 57, 6, 11, "trim")
d.box(53, 7, 10, 55, 7, 10, "trim")
d.box(53, 8, 10, 55, 8, 10, "white_carpet")
d.set(53, 8, 10, "white_candle[candles=3,lit=false]")
d.set(55, 8, 10, "white_candle[candles=2,lit=false]")
for z in (13, 15, 17, 19):
    bench(56, z, 60, z, 7, "north")
    bench(51, z, 52, z, 7, "north")
d.set(51, 7, 11, "lectern[facing=south]")
for x in (48, 60):                                                  # Timbers of the ceiling
    for z in (13, 18):
        d.set(x, 11, z, stairs("wood", "west" if x == 48 else "east", top=True))
for z in (13, 18):
    d.box(49, 11, z, 59, 11, z, log("wood_beam", "x"))
    for x in (52, 56):
        d.set(x, 10, z, LAMP)
d.box(58, 7, 9, 58, 11, 11, "wood")                                 # The organ, a hand's breadth away from the wall
d.box(59, 7, 11, 60, 11, 11, "wood")
for z, h in ((9, 3), (10, 4), (11, 3)):
    d.box(57, 8, z, 57, 7 + h, z, "lightning_rod[facing=up]")
    d.set(57, 7, z, "note_block")
d.set(60, 7, 12, "barrel[facing=up]")
d.clear(59, 7, 11, 59, 8, 11)
doorway(59, 11, 6, "north")
d.set(59, 9, 11, "wood")
d.box(60, 7, 9, 60, 11, 9, "ladder[facing=west]")                   # Behind it, a ladder
d.set(60, 12, 9, "ladder[facing=west]")
d.clear(59, 7, 9, 59, 11, 10)
d.set(59, 7, 9, "white_wool_slab[type=bottom]")
d.box(60, 13, 9, 60, 14, 9, None)
d.loot(48, 7, 9, "books", "south")

# ---- And the loft: a glider, sewn from bed sheets, with a rail to run on and a gable that was to be knocked out
d.clear(KX1 + 1, 13, KZ1 + 1, KX2 - 1, 13, KZ2 - 1)
for x in (KX1 + 1, KX2 - 1):
    d.box(x, 13, 9, x, 13, 22, None)
GZ = 14                                                             # The spar of its wing
d.box(54, 13, 9, 54, 13, 21, "spruce_slab[type=bottom]")            # Rail
d.box(54, 14, 11, 54, 14, 19, "spruce_planks")                      # Body, long and thin
d.box(54, 14, 10, 54, 14, 10, "white_wool_stairs[facing=south,half=bottom]")
d.box(53, 14, 12, 55, 14, 14, "white_wool")
d.set(54, 14, 12, None)
d.set(54, 14, 13, "brown_wool_stairs[facing=south,half=bottom]")    # The seat
d.set(53, 14, 12, "white_wool_slab[type=top]")
d.set(55, 14, 12, "white_wool_slab[type=top]")
for x in range(50, 59):                                             # Wings; the last two ribs of one are still bare
    far = abs(x - 54)
    if far >= 1:
        for z in (GZ, GZ + 1, GZ + 2):
            if far <= 1:
                d.set(x, 15, z, "white_wool_slab[type=bottom]")
            elif x < 57:
                d.set(x, 15, z, "white_wool_slab[type=bottom]" if (x + z) % 5 else "light_blue_wool_slab[type=bottom]")
            else:
                d.set(x, 15, z, "spruce_fence" if z != GZ + 1 or x == 58 else None)
d.box(54, 15, GZ, 54, 15, GZ + 2, "white_wool")
d.box(54, 15, 19, 54, 16, 20, "white_wool")                         # Tail
d.set(54, 14, 20, "spruce_planks")
d.box(52, 15, 20, 53, 15, 20, "white_wool_slab[type=bottom]")
d.box(55, 15, 20, 56, 15, 20, "white_wool_slab[type=bottom]")
d.box(53, 14, KZ1, 55, 16, KZ1, "wood")                             # Boards painted like the wall, where the masonry has already gone
d.set(50, 13, 11, "crafting_table")
d.set(51, 13, 10, "loom[facing=south]")
d.box(49, 13, 18, 50, 13, 19, "white_wool")
d.set(49, 13, 20, "light_blue_wool_slab[type=bottom]")
d.box(58, 13, 20, 59, 13, 20, log("wood_beam", "x"))
d.set(58, 13, 12, "white_candle[candles=4,lit=false]")
d.loot(57, 13, 21, "treasure", "north")
d.loot(51, 13, 21, "tools", "north")
d.box(54, 18, 13, 54, 20, 13, "iron_chain[axis=y]")
d.set(54, 17, 13, LAMP)

# ================================================================================================ South-west: the boiler house

BX1, BX2, BZ1, BZ2 = 5, 13, 43, 52
d.box(BX1, 0, BZ1, BX2, 0, BZ2, "cobbles")
d.walls(BX1, 1, BZ1, BX2, 6, BZ2, "wall")
d.walls(BX1, 1, BZ1, BX2, 1, BZ2, "foundation")
d.box(BX2 + 1, 1, FA, BX2 + 1, 10, BZ2, "wall")
d.gable_roof(BX1, BZ1 - 1, BX2 + 1, BZ2 + 1, 7, ridge="z")
d.clear(10, 1, BZ1, 11, 3, BZ1)
doorway(10, BZ1, 0, "south", 2, open=True)
d.box(10, 3, BZ1, 11, 3, BZ1, GLASS)
window("north", BZ1, 7, 8, 2, 4)
d.box(6, 1, 47, 9, 28, 50, lambda x, y, z: "accent" if x in (6, 9) and z in (47, 50) or y % 8 == 0 else "wall")
d.box(7, 1, 48, 8, 29, 49, "air")
for x in range(5, 11):
    for z in range(46, 52):
        if x in (5, 10) or z in (46, 51):
            d.set(x, 25, z, stairs("trim", around(7.5, 48.5, x, z), top=True))
            d.set(x, 26, z, "trim")
d.box(6, 27, 47, 9, 28, 50, lambda x, y, z: "trim" if x in (6, 9) or z in (47, 50) else None)
d.box(6, 29, 47, 9, 29, 50, lambda x, y, z: slab("trim") if x in (6, 9) or z in (47, 50) else None)
d.box(7, 1, 47, 8, 1, 47, "blast_furnace[facing=north,lit=false]")
d.box(10, 1, 48, 10, 3, 49, "iron_block")                           # The boiler and its pipes
d.set(10, 1, 47, "furnace[facing=north,lit=false]")
d.box(10, 4, 48, 10, 5, 48, "copper_block")
d.box(11, 5, 48, 13, 5, 48, "copper_block")
d.box(12, 1, 51, 12, 2, 51, "coal_block")
d.box(11, 1, 51, 11, 1, 51, "coal_block")
d.set(12, 1, 50, "coal_block")
d.loot(12, 1, 44, "tools", "west")
d.set(6, 1, 44, "crafting_table")

# ================================================================================================ Between the walls

# ---- The yard: a court with two baskets inside a worn circle, and people's corners round it
d.box(48, 0, 26, 64, 0, 44, "cobbles")
YX, YZ = 56, 34
for x in range(46, 67):
    for z in range(24, 46):
        r = math.hypot(x - YX, (z - YZ) * 0.95)
        if 8.4 < r <= 10 and x < 67:
            d.set(x, 0, z, "coarse_dirt" if (x * 3 + z * 5) % 4 else "paving_2")
d.box(50, 0, 30, 62, 0, 38, "road")
d.walls(50, 0, 30, 62, 0, 38, "white_concrete")
d.box(56, 0, 30, 56, 0, 38, "white_concrete")
for x, z, r in disc(56, 34, 2.4):
    if r > 1.6:
        d.set(x, 0, z, "white_concrete")
for x, inward in ((49, 1), (63, -1)):
    d.box(x, 1, 34, x, 4, 34, "wood_log")
    d.box(x + inward, 4, 33, x + inward, 5, 35, "white_concrete")
    d.set(x + inward, 4, 34, "red_concrete")
    d.set(x + 2 * inward, 4, 34, "hopper[facing=down]")
d.set(53, 1, 36, "orange_wool_slab[type=bottom]")
for k in range(3):                                                  # Steps to sit on, against the wall
    d.box(66 - k, 1, 29, 66 - k, 2 - k if k < 2 else 0, 39, "foundation") if k < 2 else None
    d.box(66 - k, 3 - k, 29, 66 - k, 3 - k, 39, slab("trim")) if k < 2 else None
d.box(64, 1, 29, 64, 1, 39, slab("trim"))
for z in (26, 28):                                                  # Weights
    d.set(49, 1, z, "polished_blackstone")
    d.set(51, 1, z, "polished_blackstone")
    d.set(50, 1, z, "iron_chain[axis=x]")
bench(53, 26, 54, 26, 1, "south")
table(60, 1, 26, "white_carpet")
seat(59, 1, 26, "east")
seat(61, 1, 26, "west")
d.box(58, 1, 42, 58, 4, 42, "wood_fence")                           # A punch bag
d.box(59, 4, 42, 60, 4, 42, "wood_fence")
d.set(60, 3, 42, "iron_chain[axis=y]")
d.box(60, 1, 42, 60, 2, 42, "red_wool")
# A fence between the yard and the way to the workshops, its gates chained back
for z in range(25, 45):
    if z not in (26, 40, 41) and z > 27:
        d.box(47, 1, z, 47, 3, z, BARS)
d.box(47, 1, 28, 47, 4, 28, "accent")
d.box(47, 1, 39, 47, 4, 39, "accent")
d.box(47, 1, 42, 47, 4, 42, "accent")
d.box(47, 1, 44, 47, 4, 44, "accent")
d.box(45, 0, 25, 48, 0, 27, "paving_2")
d.box(52, 0, 24, 56, 0, 25, "paving_2")
d.box(33, 0, 45, 47, 0, 45, "paving_2")
d.box(44, 0, 40, 47, 0, 41, "paving_2")

# ---- The kitchen garden: rows that did rather well on the earth that came from nowhere
d.box(59, 0, 45, 65, 0, 47, "coarse_dirt")
for z, crop in ((45, "carrots[age=7]"), (47, "potatoes[age=7]")):
    for x in range(59, 66):
        d.set(x, 0, z, "farmland[moisture=7]")
        d.set(x, 1, z, crop if (x * 3 + z) % 5 else None)
d.box(59, 0, 46, 65, 0, 46, "dirt_path")
for x in range(58, 67):
    if x not in (61, 62):
        d.set(x, 1, 44, "wood_fence")
d.set(58, 1, 45, "composter[level=6]")
d.set(66, 1, 45, "water_cauldron[level=3]")
d.set(66, 0, 46, "coarse_dirt")

# ---- The burial ground: numbers for names
d.box(59, 0, 48, 65, 0, 53, "grass")
for x in (60, 62, 64):
    for z in (49, 51):
        d.set(x, 1, z, "stone_brick_wall" if (x + z) % 3 else "cobblestone_wall")
        d.set(x, 0, z + 1, "coarse_dirt" if (x, z) != (64, 51) else "coarse_dirt")
d.set(62, 1, 50, "poppy")
d.set(60, 1, 52, "oxeye_daisy")
d.set(59, 0, 53, "grass")
d.set(65, 1, 48, "wood_fence")

# ---- Kennels in the north-west corner, and washing on the north side
d.box(9, 0, 5, 14, 0, 8, "cobbles")
for x in (10, 12, 14):
    d.box(x, 1, 6, x, 2, 8, "wood") if x != 14 else d.box(x, 1, 6, x, 2, 7, "wood")
d.box(11, 1, 6, 11, 1, 6, "hay_block[axis=x]")
d.set(13, 1, 6, "hay_block[axis=x]")
d.box(10, 3, 6, 14, 3, 7, slab("roof"))
d.set(11, 1, 9, "wood_fence_gate[facing=south,in_wall=false,open=true]")
for x in (31, 36, 41):
    d.box(x, 1, 6, x, 3, 6, "wood_fence")
d.box(32, 3, 6, 35, 3, 6, "iron_chain[axis=x]")
d.box(37, 3, 6, 40, 3, 6, "iron_chain[axis=x]")
for x, colour in ((33, "white"), (34, "white"), (37, "light_gray"), (39, "white"), (40, "light_blue")):
    d.box(x, 1 if x % 2 else 2, 6, x, 2, 6, colour + "_wool")
d.set(35, 1, 7, "cauldron")

# ---- Sheets knotted into a rope, from a window on the top ring. It ends four metres short.
for y in range(13, 4, -1):
    x = 26
    d.set(26, y, 6, ("white", "light_gray", "white", "light_blue")[y % 4] + "_wall_banner[facing=north]")

# ================================================================================================ The other way out

# Under a cell on the ground floor, down a shaft, south along the wall of the house, then west under the great wall
T = 10                                                              # Its cell
hole = min(cell(T), key=lambda p: abs(p[0] - 3.2) + abs(p[1]))[2:]
SX, SZ = hole
for x, z in ((SX, SZ),):
    d.dig(x, -3, z, x, 0, z)
    d.box(x, -3, z, x, 0, z, "ladder[facing=east]")
    d.set(x, 1, z, "wood_trapdoor[facing=west,half=bottom,open=true]")
    d.set(x, 2, z, None)


def tunnel(x1, z1, x2, z2):
    """Two high, its roof held up with bed boards."""
    d.dig(x1, -3, z1, x2, -2, z2)
    d.box(x1, -4, z1, x2, -4, z2, "coarse_dirt")
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if (x + z) % 3 == 0:
                d.set(x, -1, z, "wood")


tunnel(6, SZ, SX - 1, SZ)
tunnel(6, SZ, 6, 38)
tunnel(1, 38, 6, 38)
tunnel(5, 31, 8, 34)                                                # Room to turn round, and to sit when the lamp went out
tunnel(6, SZ - 3, 6, SZ)                                            # The first attempt, which met the foundations
d.set(6, -3, SZ - 4, "foundation")
d.set(6, -2, SZ - 4, "foundation")
d.loot(8, -3, 34, "treasure", "west")
d.loot(8, -3, 31, "tools", "west")
d.set(5, -3, 31, "white_wool_slab[type=bottom]")
d.set(8, -3, 32, "white_candle[candles=2,lit=false]")
d.set(5, -3, 34, "barrel[facing=up]")
d.set(5, -2, 34, "white_candle[candles=1,lit=false]")
for z in (36, 29):                                                  # Sleepers of a little railway for the spoil
    d.set(6, -3, z, "rail[shape=north_south]")
for z in range(27, 38):
    if z != 0:
        d.set(6, -3, z, "rail[shape=north_south]")
d.set(3, -3, 38, "white_wool_slab[type=bottom]")
d.dig(1, -3, 38, 1, -1, 38)                                         # The last shaft. Above it there is only turf.
d.box(1, -3, 38, 1, -1, 38, "ladder[facing=east]")
d.set(1, 0, 38, "grass")
d.box(0, 0, 36, 1, 0, 40, "grass")
d.set(1, 1, 39, "wood_leaves[persistent=true]")
d.set(1, 1, 37, "wood_leaves[persistent=true]")
d.set(0, 1, 38, "wood_leaves[persistent=true]")

# ================================================================================================ Outside the walls

def vehicle(kind, colour):
    """A car whose nose points south, as a part to paste: three wide, five to seven long."""
    part = {}
    c, st, sl = colour + "_concrete", lambda f, top=False: stairs(colour + "_concrete", f, top), lambda top=False: slab(colour + "_concrete", top)
    dark, tyre = "black_stained_glass", "black_concrete"

    def put(x, y, z, block):
        part[x, y, z] = block
    long = {"saloon": 6, "small": 5, "pickup": 6, "van": 6, "camper": 7}[kind]
    last = long - 1
    for z in range(long):
        for x in range(3):
            put(x, 0, z, tyre if z in (1, last - 1) and x != 1 else c)
    for x in range(3):
        put(x, 0, last, st("north") if kind != "van" and kind != "camper" else c)
    put(0, 0, last, "smooth_quartz_stairs[facing=north,half=bottom]" if kind not in ("van", "camper") else TILE)
    put(2, 0, last, "smooth_quartz_stairs[facing=north,half=bottom]" if kind not in ("van", "camper") else TILE)
    put(0, 0, 0, "red_concrete" if colour != "red" else "black_concrete")
    put(2, 0, 0, "red_concrete" if colour != "red" else "black_concrete")
    if kind == "saloon":
        for x in range(3):
            put(x, 1, 0, sl())
            put(x, 1, 1, st("south"))
            put(x, 1, 4, "polished_blackstone_slab[type=bottom]" if x == 1 else sl())
            put(x, 1, 3, dark)
            put(x, 2, 2, sl())
            put(x, 2, 3, sl())
        put(0, 1, 2, dark)
        put(2, 1, 2, dark)
        put(1, 1, 2, "red_wool_stairs[facing=north,half=bottom]")
    elif kind == "small":
        for x in range(3):
            put(x, 1, 0, st("south"))
            put(x, 1, 2, dark)
            put(x, 1, 3, sl())
            put(x, 2, 1, sl())
            put(x, 2, 2, sl())
        put(0, 1, 1, dark)
        put(2, 1, 1, dark)
        put(1, 1, 1, "gray_wool_stairs[facing=north,half=bottom]")
    elif kind == "pickup":
        for x in range(3):
            put(x, 1, 3, dark)
            put(x, 2, 3, sl())
            put(x, 1, 4, sl())
            put(x, 1, 2, c)
        for z in (0, 1):
            put(0, 1, z, f"iron_trapdoor[facing=east,half=bottom,open=true]")
            put(2, 1, z, f"iron_trapdoor[facing=west,half=bottom,open=true]")
        put(1, 1, 0, "barrel[facing=up]")
        put(1, 1, 1, "hay_block[axis=x]")
    else:
        for z in range(long):
            for x in range(3):
                if x == 1 and 0 < z < last - 1:
                    continue
                put(x, 1, z, dark if z == last - 1 and x != 1 or z == last else c)
                put(x, 2, z, c if z < last else st("north"))
        for z in range(long - 1):
            for x in range(3):
                put(x, 3, z, sl() if z else st("south"))
        for x in range(3):
            put(x, 2, last - 1, dark if x != 1 else "air")
            put(x, 1, last, dark)
        if kind == "camper":
            for z in range(1, last - 1):
                for x in (0, 2):
                    put(x, 1, z, WHITE)
                    put(x, 2, z, dark if z in (2, 4) else WHITE)
                for x in range(3):
                    put(x, 3, z, "white_concrete_slab[type=bottom]")
            put(0, 1, 3, "air")
            put(0, 2, 3, "air")
            put(1, 1, 1, "light_blue_wool")
            put(1, 1, 2, "light_blue_wool")
    return {at: block for at, block in part.items() if block != "air"}


def car(x, z, facing="south", colour="white", kind="saloon", y=1):
    """Its lowest corner at x, z."""
    d.paste(vehicle(kind, colour), x, y, z, (ORDER.index(facing) + 2) % 4)


# ---- The road to the gate
d.box(31, 0, 63, 41, 0, 71, "paving")
d.box(33, 0, 61, 39, 0, 71, "road")
for z in range(64, 71, 3):
    d.box(36, 0, z, 36, 0, z + 1, "white_concrete")
d.box(0, 0, 71, 31, 0, 71, "paving")
d.box(41, 0, 71, 71, 0, 71, "paving")
for x in (32, 40):
    d.box(x, 1, 70, x, 5, 70, "wood_fence")
    d.set(x, 6, 70, LAMP)
    d.set(x, 7, 70, slab("trim"))
d.box(41, 1, 67, 43, 3, 69, lambda x, y, z: None if (x, z) == (42, 68) else (WHITE if (y + x + z) % 2 else "red_concrete") if x != 41 or z != 68 else None)     # The sentry's box
d.hip_roof(41, 67, 43, 69, 4)
d.set(41, 3, 68, "red_concrete")
d.set(42, 0, 68, "wood")
d.box(40, 1, 67, 40, 1, 67, "trim")                                 # A barrier, left standing up
for k in range(1, 6):
    d.set(40, 1 + k, 67, "red_concrete" if k % 2 else WHITE)

# ---- The governor's house, leaning against the wall as if it did not mind
HX1, HX2, HZ1, HZ2 = 47, 56, 61, 69
d.box(HX1, 0, HZ1, HX2, 0, HZ2, "foundation")
d.clear(HX1 - 1, 1, HZ1, HX2 + 1, 13, HZ2)
d.box(HX1, 1, HZ2, HX2, 9, HZ2, "wall")
d.box(HX1, 1, HZ1, HX1, 9, HZ2, "wall")
d.box(HX2, 1, HZ1, HX2, 9, HZ2, "wall")
d.box(HX1, 1, HZ1, HX1, 1, HZ2, "foundation")
d.box(HX2, 1, HZ1, HX2, 1, HZ2, "foundation")
d.box(HX1, 1, HZ2, HX2, 1, HZ2, "foundation")
for x in (HX1, HX2):                                                # Quoins
    for y in range(1, 10):
        d.set(x, y, HZ2, "trim" if y % 2 else "accent")
d.box(48, 0, 61, 55, 0, 68, "floor")
d.box(48, 5, 61, 55, 5, 68, "floor")
d.gable_roof(HX1 - 1, HZ1, HX2 + 1, HZ2 + 1, 10, ridge="z")
d.box(48, 10, 61, 55, 10, 68, "wood")
for z in range(61, 71):
    if d.get(46, 9, z) is None:
        d.set(46, 9, z, slab("trim", top=True))
        d.set(57, 9, z, slab("trim", top=True))
window("south", HZ2, 53, 54, 7, 8, barred=False)
window("south", HZ2, 49, 50, 7, 8, barred=False)
window("south", HZ2, 51, 52, 12, 13, barred=False)
for side, plane in (("west", HX1), ("east", HX2)):
    window(side, plane, 66, 67, 7, 8, barred=False)
window("east", HX2, 66, 67, 2, 3, barred=False)
window("west", HX1, 67, 67, 2, 3, barred=False, arch=False)
course("south", HZ2, HX1, HX2, 5, slab("trim", top=True))
d.box(52, 0, 70, 55, 0, 70, "foundation")                           # A bay window on the garden
d.box(52, 1, 70, 55, 4, 70, lambda x, y, z: "wall" if y == 1 or x in (52, 55) else "trim" if y == 4 else GLASS)
d.box(53, 1, 69, 54, 3, 69, None)
d.clear(53, 1, 69, 54, 3, 69)
d.box(53, 0, 69, 54, 0, 70, "floor")
d.box(53, 1, 70, 54, 1, 70, "wall")
for x in range(52, 56):
    d.set(x, 5, 70, stairs("roof", "north"))
d.clear(50, 1, HZ2, 50, 2, HZ2)                                     # Door under a porch
doorway(50, HZ2, 0, "north")
d.set(50, 3, HZ2, "trim")
d.box(49, 4, 70, 51, 4, 70, stairs("roof", "north"))
for x in (49, 51):
    d.box(x, 1, 70, x, 3, 70, "trim_wall") if x == 49 else None
d.box(57, 1, 64, 57, 17, 65, "accent")                              # Chimney
d.box(57, 18, 64, 57, 18, 65, "trim")
d.set(57, 19, 64, "flower_pot")
d.set(57, 19, 65, "flower_pot")
# Hall and stairs
d.box(51, 1, 61, 51, 4, 68, "light_blue_terracotta")
d.clear(51, 1, 67, 51, 2, 67)
doorway(51, 67, 0, "east", open=True)
d.flight(48, 1, 66, "north", 5, 1)
for z in range(62, 66):
    d.box(48, 1, z, 48, 66 - z, z, "wood") if z < 66 else None
for i in range(5):
    d.set(48, 1 + i, 66 - i, stairs("wood", "north"))
    d.set(49, 6, 62 + i, "wood_fence")
d.box(50, 0, 62, 50, 0, 68, "red_wool")
d.set(49, 1, 61, "barrel[facing=up]")
d.set(49, 2, 61, "potted_fern")
# Parlour: a fire, two chairs, a chess game nobody will finish
d.box(52, 1, 61, 55, 3, 61, lambda x, y, z: "bookshelf" if y < 3 else "wood_slab[type=bottom]")
d.box(52, 0, 63, 54, 0, 66, "blue_wool")
d.box(56, 1, 63, 56, 4, 66, "accent")
d.set(56, 1, 64, "campfire[facing=west,lit=false]")
d.set(56, 1, 65, "campfire[facing=west,lit=false]")
d.box(55, 3, 63, 55, 3, 66, "wood_slab[type=bottom]")
d.set(55, 4, 64, "white_candle[candles=2,lit=false]")
seat(54, 1, 63, "south", "red_wool")
seat(54, 1, 66, "north", "red_wool")
table(53, 1, 65)
d.set(53, 2, 65, "white_carpet")
d.set(52, 1, 68, "jukebox")
d.loot(55, 1, 68, "home", "west")
d.set(54, 4, 67, LAMP)
# Study above; the third bookcase from the left is not one
d.box(49, 5, 61, 55, 5, 64, "green_wool")
d.box(50, 6, 65, 55, 9, 65, "light_blue_terracotta")
d.box(49, 6, 65, 49, 9, 65, None)
for x in range(50, 56):
    if x != 54:
        d.box(x, 6, 61, x, 8, 61, "bookshelf")
d.box(54, 8, 61, 54, 8, 61, "bookshelf")
d.box(54, 6, 60, 54, 7, 60, "air")
d.clear(54, 6, 59, 54, 7, 59)
d.box(52, 6, 63, 54, 6, 63, "dark_oak_planks")
d.set(52, 7, 63, "lectern[facing=north]")
d.set(54, 7, 63, "green_candle[candles=1,lit=false]")
seat(53, 6, 64, "north", "green_wool")
d.loot(55, 6, 64, "office", "west")
# Bedroom
d.clear(51, 6, 65, 51, 7, 65)
doorway(51, 65, 5, "south", open=True)
d.bed(53, 6, 67, "east", "red")
d.bed(53, 6, 66, "east", "red")
d.set(55, 6, 68, "barrel[facing=up]")
d.set(55, 7, 68, "white_candle[candles=1,lit=false]")
d.box(50, 6, 68, 51, 7, 68, "wood")
d.loot(52, 6, 68, "treasure", "north")
d.set(52, 9, 63, LAMP)
d.set(52, 9, 67, LAMP)
for z in range(66, 69):
    d.set(50, 6, z, None)
d.box(49, 6, 66, 49, 9, 68, None)

# The garden: roses, a glasshouse, a swing
d.box(58, 0, 62, 71, 0, 70, "grass")
d.box(48, 0, 70, 51, 0, 71, "paving")
d.box(58, 0, 67, 60, 0, 67, "paving_2")
for x in range(58, 70):
    if x not in (59, 60):
        d.set(x, 1, 70, "wood_leaves[persistent=true]")
for z in range(63, 71):
    d.set(69, 1, z, "wood_leaves[persistent=true]")
d.box(59, 0, 63, 60, 0, 71, "paving_2")
for z in range(63, 70):
    if z % 2:
        d.set(58, 1, z, "rose_bush[half=lower]" if z != 65 else "peony[half=lower]")
        d.set(58, 2, z, "rose_bush[half=upper]" if z != 65 else "peony[half=upper]")
d.walls(62, 1, 64, 65, 3, 67, lambda x, y, z: log("wood_beam") if x in (62, 65) and z in (64, 67) else GLASS)
d.clear(62, 1, 65, 62, 2, 65)
d.gable_roof(62, 64, 65, 67, 4, ridge="x", material="wood", gable=None)
d.box(62, 4, 65, 65, 5, 66, None)
d.box(62, 4, 64, 65, 4, 67, GLASS)
d.box(62, 5, 65, 65, 5, 66, GLASS)
d.box(63, 0, 65, 64, 0, 66, "farmland[moisture=7]")
d.set(64, 1, 65, "torchflower")
d.set(64, 1, 66, "pitcher_plant[half=lower]")
d.set(64, 2, 66, "pitcher_plant[half=upper]")
d.set(63, 1, 66, "potted_blue_orchid")
d.set(64, 0, 65, "grass")
d.set(64, 0, 66, "grass")
d.set(63, 0, 66, "paving")
d.set(63, 0, 65, "paving")
d.tree(67, 1, 68, 5, 2.4)
d.box(66, 2, 65, 66, 3, 65, None)

# ---- Where visitors leave their cars; a bench, and a suitcase on it
d.box(0, 0, 61, 26, 0, 63, "grass")
d.box(0, 0, 64, 28, 0, 70, "road")
d.box(0, 0, 63, 32, 0, 63, "paving")
for x in range(3, 24, 4):
    d.box(x, 0, 64, x, 0, 67, "white_concrete")
for x, colour, kind, way in ((4, "light_blue", "small", "north"), (12, "brown", "saloon", "south"), (20, "white", "small", "north")):
    d.paste(vehicle(kind, colour), x, 1, 64, (ORDER.index(way) + 2) % 4)
for x in range(2, 27):
    if x not in (14, 15):
        d.set(x, 1, 62, "wood_leaves[persistent=true]") if x not in (23, 24, 25, 26) else None
d.box(23, 1, 69, 27, 3, 69, None)
d.box(22, 1, 71, 27, 1, 71, None)
d.box(22, 0, 69, 28, 0, 71, "paving")                               # The bus stop
d.box(23, 1, 69, 27, 3, 69, GLASS)
d.box(22, 1, 69, 22, 3, 69, "accent")
d.box(28, 1, 69, 28, 3, 69, "accent")
d.box(22, 4, 69, 28, 4, 71, slab("roof"))
bench(24, 70, 26, 70, 1, "south")
d.set(27, 1, 70, "brown_wool")
d.set(29, 1, 71, "wood_fence")
d.set(29, 2, 71, "wood_fence")
d.set(29, 3, 71, "yellow_concrete")

# ---- The van that brought them in, in the inner court, its back doors open
VAN = vehicle("van", "blue")
VAN = {at: BARS if "black_stained" in block and at[2] < 4 else block for at, block in VAN.items() if not (at[0] == 1 and at[2] == 0 and at[1] in (1, 2))}
d.paste(VAN, 40, 1, 42, 1)

# ---- Lamps round the inside of the wall, ivy and bushes outside it
for x, z in ((15, 6), (29, 6), (44, 6), (64, 16), (6, 14), (6, 40), (46, 46)):
    if d.get(x, 1, z) is None:
        d.box(x, 1, z, x, 4, z, "wood_fence")
        d.set(x, 5, z, LAMP)
for i in range(11, 62, 5):
    for x, z in ((i, 1), (1, i + 2), (70, i + 2)):
        if (i * 7 + x + z) % 3 and d.get(x, 1, z) is None and not 34 <= z <= 42:
            d.set(x, 0, z, "grass")
            d.set(x, 1, z, "wood_leaves[persistent=true]" if (i + x) % 2 else "bush")

# ---- The governor's attic: a child's room, with a view of the lamps and a prison of its own
d.box(50, 6, 64, 50, 10, 64, "ladder[facing=north]")
d.set(50, 6, 63, None)
d.box(49, 10, 63, 49, 10, 64, "wood")
d.bed(53, 11, 67, "south", "light_blue")
d.set(54, 11, 68, "barrel[facing=up]")
d.set(54, 12, 68, "candle[candles=1,lit=false]")
d.box(51, 11, 66, 52, 11, 67, "light_blue_carpet")
d.box(52, 11, 62, 54, 11, 64, lambda x, y, z: "brick_wall" if x in (52, 54) and z in (62, 64) else "red_nether_brick_slab[type=bottom]" if (x, z) != (53, 63) else "red_nether_bricks")
d.set(53, 12, 63, "lightning_rod[facing=up]")
d.set(53, 11, 65, "white_carpet")
d.set(50, 11, 66, "bookshelf")
d.set(50, 11, 67, "player_head[rotation=6]")
d.loot(49, 11, 68, "home", "east") if d.get(49, 13, 68) is None else d.loot(50, 11, 68, "home", "east")
d.set(52, 13, 62, LAMP)

d.save()
