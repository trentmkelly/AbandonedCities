"""The Herons' stadium: a bowl under a great arch that can be walked from end to end.

  South    the main stand: portico, hall, dressing rooms and the tunnel; lounge, boxes and press above
  North    one steep terrace whose seats draw a heron in flight; the flag workshop is underneath
  East     the end stand, with the scoreboard hanging from the arch and the scorers' room behind it
  West     no stand at all: the arch splits in two legs, and the marathon gate runs down between them to the pitch
  Pitch    dug four layers deep; in the last days it became a village with a farm, and in the middle, sewn from
           flags and hung from the arch, a balloon that was very nearly finished
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs

d = Design("stadium", "Stadium")

CX, CZ, HX, HZ = 60, 50, 30, 20             # The middle of the pitch, and half its length and width
TEAL, PALE, WHITE, ORANGE = "cyan_concrete", "light_blue_concrete", "white_concrete", "orange_concrete"
LAMP = "redstone_lamp"
STEP = 90 / 7                                # Degrees between the ribs in a corner
FIELD = -4                                   # The layer of the pitch


# ------------------------------------------------------------------------------------------------ The shape

class Spot:
    """Where a column stands in the bowl: how far out from the pitch, on which side, and in which bay between two ribs."""

    def __init__(self, x, z):
        self.x, self.z = x, z
        dx, dz = x - CX, z - CZ
        ux, uz = max(0, abs(dx) - HX), max(0, abs(dz) - HZ)
        self.far = math.hypot(ux, uz)
        self.ring = int(self.far + 0.5)
        ns, ew = "N" if dz < 0 else "S", "W" if dx < 0 else "E"
        if ux and uz:
            self.side = ns + ew
            angle = math.degrees(math.atan2(uz, ux))
            self.bay = min(6, int(angle / STEP))
            self.off = math.radians(angle - (self.bay + 0.5) * STEP) * self.far
            near = round(angle / STEP)
            self.edge = abs(math.radians(angle - near * STEP)) * self.far
        elif uz:
            self.side = ns
            self.bay = min(9, (x - 30) // 6)
            self.off = x - (33 + 6 * self.bay)
            self.edge = min((x - 30) % 6, 6 - (x - 30) % 6)
        else:
            self.side = ew
            n = abs(dz) - 8
            self.bay = (n // 6 if n < 12 else 1) if n >= 0 else -1
            self.off = n - 3 - 6 * self.bay if n >= 0 else dz
            self.edge = min(n % 6, 6 - n % 6) if n >= 0 else 9
        self.out = ("west" if dx < 0 else "east") if ux >= uz else ("north" if dz < 0 else "south")
        self.away = opposite(self.out)
        self.gate = dx < 0 and abs(dz) <= 7 and ux > 0
        turn = math.atan2(dz / 50, dx / 60)
        self.round = turn * 57               # Metres along the bowl, for patterns

    def rim(self):
        """The layer of the roof's outer edge: low at the ends, high along the sides."""
        return 23 + 6 * min(1, abs(self.z - CZ) / 47)


BOWL = [Spot(x, z) for z in range(120) for x in range(120)]
BOWL = [s for s in BOWL if 0 < s.ring <= 30]


def terrace(s):
    """The layer you stand on in the stands, or None where there is no stand."""
    r = s.ring
    if s.side == "N":
        return -2 if r == 5 else r - 7 if r <= 25 else None
    if 5 <= r <= 15:
        return -2 + (r - 4) // 2
    if 14 <= r <= 25:
        return min(r - 4, int(s.rim()) - 5)
    return None


def upper(s):
    """The upper tier, away from the north side, which has only one."""
    return min(max(10, s.ring - 4), int(s.rim()) - 5) if s.side != "N" and 14 <= s.ring <= 25 else None


# ---- The heron in the seats of the north stand

def inside(polygon, x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            odd = not odd
    return odd


HERON = {
    "white_concrete": [
        [(-13, 5), (-6, 3.4), (4, 4), (10, 6.4), (7, 9.2), (0, 9.4), (-8, 7.4)],                                           # Body
        [(6, 5.4), (12, 5), (15.6, 7), (15.8, 9.4), (14.4, 11), (16, 12.6), (20.6, 12.2), (20.6, 15), (15, 15.4), (11.6, 12.4), (12.2, 9.4), (9, 8.6)],  # Neck and head
        [(-9, 7), (4, 8), (1, 12.5), (-7, 16), (-16, 17.5), (-15, 12)],                                                     # The near wing
        [(3, 8), (9, 8), (12.4, 14), (12.8, 17.4), (8, 16.4), (4.4, 13)]],                                                  # The far wing
    "light_gray_concrete": [
        [(-16, 17.6), (-7, 16), (-4, 14.6), (-9, 18.4), (-20, 20.6), (-17.6, 18.8), (-23, 19), (-18, 17), (-23.4, 15.6), (-17, 15), (-21, 12.4), (-14, 13)],
        [(8, 16.2), (12.8, 17), (15.6, 20.6), (9, 19.4)]],
    "orange_concrete": [
        [(20, 12.4), (29.5, 11.9), (29.5, 12.9), (20, 14.6)],
        [(-11, 4.4), (-27, 1.4), (-28.5, 2.6), (-12, 6.4)]],
    "black_concrete": [[(17.4, 13.4), (18.8, 13.4), (18.8, 14.6), (17.4, 14.6)], [(13.6, 14.9), (16, 15.6), (10.4, 17.6), (7, 17.2)]],
}


def heron(x, y):
    """Colour of the seat x metres right of the middle, y rows up, or None for the background."""
    for colour in ("black_concrete", "orange_concrete", "white_concrete", "light_gray_concrete"):
        if any(inside(part, x + 0.01, y + 0.01) for part in HERON[colour]):
            return colour
    return None


def seat(s, y):
    """The colour of a seat, chosen so that all of them together make a picture."""
    if s.side == "N":
        found = heron(s.x - CX, s.ring - 6)
        if found:
            return found
        wave = 1.2 + 0.9 * math.sin(s.x / 3.2)
        return "light_blue_concrete" if s.ring - 6 < wave else "cyan_concrete"
    if s.side == "NW" or s.side == "W" and s.z < CZ:
        return "white_concrete" if s.ring in (6, 19, 20) else "orange_concrete"
    if y < 5:
        if s.side == "S" and abs(s.x - CX) < 15:
            return "gray_concrete"
        return "white_concrete" if s.ring == 14 else "cyan_concrete"
    crest = 18.2 + 2.6 * math.sin(s.round / 6.5)
    if abs(s.ring - crest) < 0.9:
        return "white_concrete"
    return "light_blue_concrete" if s.ring < crest and s.ring > crest - 3.2 else "cyan_concrete"


# ------------------------------------------------------------------------------------------------ Ground and pitch

d.box(0, 0, 0, 119, 0, 119, "paving")

for x in range(CX - HX - 4, CX + HX + 5):
    for z in range(CZ - HZ - 4, CZ + HZ + 5):
        s = Spot(x, z)
        if s.ring <= 3:
            d.dig(x, FIELD + 1, z, x, 0, z)
            d.set(x, FIELD, z, ("grass_block" if (x - 30) // 5 % 2 else "moss_block") if s.ring == 0 else "red_terracotta" if s.ring == 2 else "paving")

for x in range(CX - 28, CX + 29):                                  # White lines
    for z in range(CZ - 18, CZ + 19):
        ax, az = abs(x - CX), abs(z - CZ)
        if az == 18 or ax == 28 or x == CX or ax == 18 and az <= 11 or ax > 18 and az == 11 or ax == 24 and az <= 6 or ax > 24 and az == 6 \
                or abs(math.hypot(ax, az) - 8) < 0.5 or abs(math.hypot(ax - 21, az) - 6) < 0.5 and ax < 18:
            d.set(x, FIELD, z, WHITE)

# ------------------------------------------------------------------------------------------------ The stands

for s in BOWL:
    x, z, r = s.x, s.z, s.ring
    if s.gate and r <= 28 or r < 4:
        continue
    if r == 4:                                                     # The wall round the pitch
        d.box(x, FIELD, z, x, FIELD + 2, z, "foundation")
        d.set(x, FIELD + 3, z, slab("trim"))
        d.set(x, 0, z, "air")
        continue
    aisle = s.edge < 0.55 and r > 5 and not (s.side == "N" and 48 < x < 72)
    if s.side == "N":
        y = terrace(s)
        if y is None:
            continue
        d.box(x, max(1, y - 2) if r > 10 else 1, z, x, y - 1, z, "accent") if y > 1 else None
        if y < 0:
            d.dig(x, y + 1, z, x, 0, z)
        d.set(x, y, z, "paving" if r == 5 else stairs("trim", s.out) if aisle else stairs(seat(s, y), s.out))
        continue
    if 5 <= r <= 15:
        y = terrace(s)
        d.box(x, 1, z, x, y - 1, z, "foundation") if y > 1 else None
        if y < 0:
            d.dig(x, y + 1, z, x, 0, z)
        d.set(x, y, z, "paving" if r % 2 else stairs("trim", s.out) if aisle else stairs(seat(s, y), s.out))
    y = upper(s)
    if y is not None:
        if r == 14:
            d.set(x, 10, z, "paving")
        elif y == int(s.rim()) - 5 and y < r - 4:                  # Standing room at the very back
            d.set(x, y, z, "paving")
        else:
            d.set(x, y, z, stairs("trim", s.out) if aisle else stairs(seat(s, y), s.out))
        if r > 15:
            d.box(x, max(10, y - 2), z, x, y - 1, z, "accent")
        elif r == 15:
            d.set(x, 10, z, "accent")
    if r == 13:
        d.set(x, 9, z, stairs("trim", s.away, top=True))
        d.set(x, 10, z, TEAL if s.side not in ("NW", "W") else ORANGE)
        d.set(x, 11, z, "iron_bars")
    if r in (14, 15):
        d.set(x, 9, z, "trim")
    if r == 16:                                                    # The wall under the upper tier, with its band of colour
        d.box(x, 1, z, x, 9, z, "wall")
        d.set(x, 4, z, "trim")

# ------------------------------------------------------------------------------------------------ The outer wall

for s in BOWL:
    x, z, r = s.x, s.z, s.ring
    if s.gate or r < 17:
        continue
    top = int(s.rim())
    if r <= 26:
        d.set(x, 0, z, "paving_2" if r in (22, 25) or s.edge < 0.55 else "paving")
        if r >= (22 if s.side == "N" else 19):
            d.set(x, 10, z, "paving_2" if r == 22 or s.edge < 0.55 else "paving")
    off = abs(s.off)
    if r == 26:
        d.box(x, 1, z, x, top, z, "wall")
        d.set(x, 1, z, "foundation")
        if off < 2.6:                                              # The arcade on the ground
            crown = 6 + (0 if off > 2 else 1 if off > 1 else 2)
            d.clear(x, 1, z, x, crown, z)
        for y in (9, 10, 16, top):
            d.set(x, y, z, "trim")
        if off < 1.6:                                              # The open gallery over it
            d.clear(x, 11, z, x, 14 + (off < 0.6), z)
            d.set(x, 11, z, "trim_wall")
        high = (terrace(s) or upper(Spot(x - SIDES[s.out][0], z - SIDES[s.out][1])) or 18) + 3
        if off < 1.6 and top - 2 >= high:                          # A slot of daylight behind the last row
            d.box(x, high, z, x, top - 2, z, "iron_bars")
            d.set(x, high - 1, z, "trim")
    if r == 27 and s.edge >= 0.55:
        d.set(x, 9, z, "trim" if off < 0.6 else stairs("trim", s.away, top=True))
        d.set(x, 16, z, slab("trim"))
        d.set(x, top, z, stairs("trim", s.away, top=True))
        if off < 1.6 and s.side != "S":                            # Banners in the colours of the club
            cloth = (WHITE, TEAL)[s.bay % 2] if off < 0.6 else (TEAL, WHITE)[s.bay % 2]
            if s.side == "NW":
                cloth = ORANGE if off < 0.6 else WHITE
            d.box(x, 17 if off > 0.6 else 16, z, x, 20, z, cloth.replace("concrete", "wool"))
            d.set(x, 21, z, slab("wood"))
    if 27 <= r <= 29 and s.edge < 0.55:                            # Ribs, leaning out as they rise
        start = {27: 1, 28: 8, 29: 15}[r]
        d.box(x, start, z, x, top, z, "accent")
        if r == 27:
            d.set(x, 1, z, "foundation")
            d.set(x, 0, z, "foundation")
        else:
            d.set(x, start, z, stairs("trim", s.away, top=True))
        d.set(x, top + 1, z, slab("trim") if r > 27 else "trim")

# ------------------------------------------------------------------------------------------------ The roof

INNER = 12


def roof_height(s):
    """Where the top of the roof lies, in fractions of a block."""
    return s.rim() + 1 + (27.5 - s.far) * 0.34


for s in BOWL:
    x, z, r = s.x, s.z, s.ring
    if not INNER <= r <= 28 or x < 32 and abs(z - CZ) < 13:
        continue
    half = round(roof_height(s) * 2)
    if r == 28 and s.edge < 0.55:
        continue
    layer = half // 2 if half % 2 else half // 2 - 1
    if r in (INNER, 13):
        d.box(x, layer - 1, z, x, layer, z, "trim")
        if r == INNER:
            d.set(x, layer - 1, z, LAMP if s.edge > 1 else "trim")
            d.set(x, layer + 1, z, slab("trim"))
        continue
    d.set(x, layer, z, slab("roof", top=half % 2 == 0))
    if s.edge < 0.55 and r < 27:                                   # Beams that carry it
        d.box(x, layer - (3 if r > 22 else 2 if r > 17 else 1), z, x, layer - 1, z, "accent")
    elif abs(s.off) < 1.6 and 15 <= r <= 19:
        d.set(x, layer, z, "glass")

# ------------------------------------------------------------------------------------------------ Ways through the stands

LOW_WAYS = {"N": (1, 8), "E": (0,), "NE": (1, 3, 5), "SE": (1, 3, 5), "SW": (1, 3, 5), "NW": (1, 3, 5)}
HIGH_WAYS = {"N": (0, 9), "S": (1, 3, 6, 8), "E": (0,), "NE": (0, 2, 4, 6), "SE": (0, 2, 4, 6), "SW": (0, 2, 4, 6), "NW": (0, 2, 4, 6)}

for s in BOWL:
    x, z, r, off = s.x, s.z, s.ring, abs(s.off)
    y = terrace(s)
    if s.bay in LOW_WAYS.get(s.side, ()):
        start = 8 if s.side == "N" else 10
        if start <= r <= (21 if s.side == "N" else 16):
            if off < 1.6:
                d.set(x, 0, z, "paving")
                d.clear(x, 1, z, x, 3 if s.side == "N" and r > 10 or r == 16 else 4, z)
            elif off < 2.6 and r < 16:
                rise = (y or 0) + 1
                d.box(x, 1, z, x, y, z, "trim") if y > 0 else None
                d.set(x, rise, z, "iron_bars")
    if s.bay in HIGH_WAYS.get(s.side, ()):
        first = 18 if s.side == "N" else 15
        if first <= r <= first + 5:
            if off < 1.6:
                d.set(x, 10, z, "paving")
                d.clear(x, 11, z, x, 13, z)
            elif off < 2.6:
                y = r - 7 if s.side == "N" else upper(s)
                d.box(x, 11, z, x, min(y, 13) if r > first + 2 else y, z, "trim")
                if r <= first + 3:
                    d.set(x, y + 1, z, "iron_bars")

# ---- Rooms in the ring

CLUB = {"SW": TEAL, "SE": "yellow_concrete", "NE": "lime_concrete", "NW": ORANGE, "E": PALE, "W": ORANGE, "N": TEAL, "S": TEAL}
RING = [s for s in BOWL if not s.gate]
MAIN = lambda s: s.side == "S" and 36 <= s.x <= 84                 # The main stand has a plan of its own


def cell(side, bay, r, off):
    """The place r out from the pitch and `off` along bay `bay`: rounded, so walk these loops finely."""
    a = math.radians((bay + 0.5) * STEP) + off / r
    x = HX + r * math.cos(a)
    z = HZ + r * math.sin(a)
    return round(CX + (x if "E" in side else -x)), round(CZ + (z if "S" in side else -z))


for s in RING:
    x, z, r = s.x, s.z, s.ring
    if s.side == "N" or MAIN(s) or not 17 <= r <= 21:
        continue
    colour = CLUB[s.side]
    d.set(x, 5, z, "floor")
    if s.edge < 0.55:
        d.box(x, 1, z, x, 4, z, "wall")
    way = s.bay in LOW_WAYS.get(s.side, ())
    if r == 21:
        d.set(x, 6, z, "trim_wall")
        if way:
            d.set(x, 4, z, colour)
        else:
            d.box(x, 1, z, x, 4, z, "wall")
        d.set(x, 5, z, "trim")
    elif way:
        d.set(x, 0, z, "paving_2")
    if r == 17 and not way:
        d.box(x, 1, z, x, 4, z, "smooth_quartz")

for s in RING:                                                     # Windows from the middle floor to the pitch
    if s.ring == 16 and not MAIN(s) and s.side != "N" and abs(s.off) < 2.1:
        d.box(s.x, 6, s.z, s.x, 8, s.z, "glass_pane")


# ---- Stairs from the ground to the middle floor and the upper gallery

def stairway(side, start, step=1):
    """Two flights in one bay: in from the arcade to a landing over the front seats, and back out to the gallery.
    `start` is the first cell of the bay along the pitch; mirrored if step is -1."""
    def spot(l, r):
        a = start + l * step
        return {"N": (a, CZ - HZ - r), "S": (a, CZ + HZ + r), "E": (CX + HX + r, a)}[side]

    out = {"N": "north", "S": "south", "E": "east"}[side]
    for l in range(-1, 6):
        for r in range(15, 23):
            x, z = spot(l, r)
            if 0 <= l <= 4:
                for y in range(1, 14):
                    if r > 16 or y > 4:
                        if y <= (8 if r < 17 else 13) and not (r < 18 and y > 9):
                            d.clear(x, y, z, x, y, z)
                if r == 22:
                    d.set(x, 10, z, "paving")
                if r <= 17:
                    d.set(x, 5, z, "floor")
                    d.set(x, 9 if side != "N" else 8, z, "trim") if r < 17 else None
            elif r >= 17 and r < 22:
                d.box(x, 1, z, x, 9 if r > 17 or side == "S" else 8, z, "wall")
                if side != "N":
                    d.set(x, 11, z, "iron_bars")
            elif r < 17:
                d.box(x, 5, z, x, 9 if side != "N" else 8, z, "trim")
    for l in range(0, 5):
        x, z = spot(l, 15)
        if side != "N":
            d.box(x, 6, z, x, 8, z, "glass_pane")
            x, z = spot(l, 14)
            d.set(x, 5, z, stairs("trim", out, top=True))
        else:
            d.box(x, 6, z, x, 7, z, "wall")
    for i in range(5):
        for l in (0, 1):
            x, z = spot(l, 22 - i)
            d.set(x, 1 + i, z, stairs("trim", opposite(out)))
            if i:
                d.box(x, 1, z, x, i, z, "wall")
        for l in (3, 4):
            x, z = spot(l, 18 + i)
            d.clear(x, 7 + i, z, x, 9 + i, z)
            d.set(x, 6 + i, z, stairs("trim", out))
            d.set(x, 5 + i, z, stairs("trim", opposite(out), top=True))
        x, z = spot(2, 18 + i)
        if i < 4:
            d.box(x, 1, z, x, 6 + i, z, "accent")
            d.set(x, 7 + i, z, "iron_bars")
            d.set(x, 11, z, "iron_bars")
    for l in (0, 1, 2):                                            # The edge of the gallery over the first flight
        x, z = spot(l, 22)
        d.set(x, 11, z, "iron_bars")
    for l in (-1, 5):                                              # Doors to the middle floor
        x, z = spot(l, 17)
        d.clear(x, 6, z, x, 7, z)
        d.set(x, 5, z, "floor")


for start, step in ((31, 1), (89, -1)):
    stairway("N", start, step)
    stairway("S", start, step)
stairway("E", 31)
stairway("E", 69, -1)

# ------------------------------------------------------------------------------------------------ The arch and its towers

CROWN = 68.5


def arch(x):
    far = abs(x - CX)
    return round(CROWN - (far * far / 70 if far <= 35 else 17.5 + (far - 35)) - 0.01)


def spread(x):
    """How far each leg stands from the middle line: the west end is split in two."""
    return round(12 * min(1, max(0, (42 - x) / 32))) if x < CX else 0


def rib(x, middle):
    y, inward = arch(x), "east" if x < CX else "west"
    before = arch(x - (1 if x < CX else -1))
    deep = 3 + round(abs(x - CX) / 16)
    c = CZ + middle
    for z in range(c - 2, c + 3):
        edge = abs(z - c) == 2
        d.box(x, y - deep + (1 if edge else 0), z, x, y - 1, z, "accent")
        if edge:
            d.box(x, y - 1, z, x, y + 1, z, "trim")
        elif z == c and x % 3 == 0:
            d.set(x, y - deep, z, LAMP)


for x in range(10, 111):
    legs = sorted({spread(x), -spread(x)})
    for middle in legs:
        rib(x, middle)
    y = arch(x)
    before = arch(x - (1 if x < CX else -1))
    walk = {z for middle in legs for z in range(CZ + middle - 1, CZ + middle + 2)}
    if legs[-1] - legs[0] <= 6:
        walk = set(range(min(walk), max(walk) + 1))
    for z in walk:
        d.clear(x, y + 1, z, x, y + 3, z)
        d.set(x, y, z, stairs("trim", "east" if x < CX else "west") if y > before else "trim")
        if d.get(x, y - 1, z) is None:
            d.box(x, y - 3, z, x, y - 1, z, "accent")

TOP = 36                                                           # The layer on which the arch leaves its towers


def tower(x0, z0, inward):
    """A square tower, nine wide, with a stair that turns three times round an open well. Its low corner is x0, z0 and
    the arch leaves it towards `inward`."""
    x1, z1 = x0 + 8, z0 + 8
    flip = inward == "east"

    def put(a, y, b, block):
        """a counts from the side the arch is on, so that both ends of the stadium share one drawing."""
        d.set(x1 - a if flip else x0 + a, y, z0 + b, block)

    def way(side):
        return {"west": "east", "east": "west"}.get(side, side) if flip else side

    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            shell = x in (x0, x1) or z in (z0, z1)
            corner = (x in (x0, x0 + 1, x1 - 1, x1)) and (z in (z0, z0 + 1, z1 - 1, z1))
            d.clear(x, 1, z, x, TOP + 6, z)
            d.set(x, 0, z, "foundation" if shell else "polished_andesite" if (x + z) % 2 else "smooth_stone")
            if shell:
                d.box(x, 1, z, x, TOP + 5, z, "accent" if corner else "wall")
                d.set(x, 1, z, "foundation")
                for y in (9, 10, 24, TOP - 1, TOP + 5):
                    d.set(x, y, z, "trim")
    y = 0
    for turn in range(3):                                          # The stair, seen from above: corners are two by two
        for (ca, cb), run in (((6, 6), "north"), ((6, 1), "west"), ((1, 1), "south"), ((1, 6), "east")):
            for a in (ca, ca + 1):
                for b in (cb, cb + 1):
                    if y:
                        put(a, y, b, "trim")
            da, db = SIDES[run]
            for i in range(3):
                for w in (0, 1):
                    a = ca + w if db else ca - 1 - i if da < 0 else ca + 2 + i
                    b = cb + w if da else cb - 1 - i if db < 0 else cb + 2 + i
                    put(a, y + 1 + i, b, stairs("trim", way(run)))
                    if y + i > 0:
                        put(a, y + i, b, stairs("trim", way(opposite(run)), top=True))
                if y or i:                                         # A rail towards the well
                    a = 5 if db and ca == 6 else 3 if db else a
                    b = 5 if da and cb == 6 else 3 if da else b
                    put(a, y + 2 + i, b, "iron_bars") if y else None
            y += 3
    for a in range(1, 8):
        for b in range(1, 8):
            if not (3 <= a <= 5 and b >= 6):
                put(a, TOP, b, "floor")
    for a in (3, 4, 5):
        put(a, TOP + 1, 5, "wood_fence")
    for b in (6, 7):
        put(2, TOP + 1, b, "wood_fence")
    for b, sides in ((0, "north"), (8, "south")):                  # Ways in from the arcade, under the stair
        for a in (1, 2):
            for y in (1, 2, 3):
                put(a, y, b, "air")
    # The room at the top: open arches, a cornice, a steep cap
    for side in range(4):
        for k in range(2, 7):
            for y in range(TOP + 1, TOP + 5):
                a, b = {0: (k, 0), 1: (k, 8), 2: (0, k), 3: (8, k)}[side]
                if y == TOP + 4 and k in (2, 6):
                    continue
                if y == TOP + 1:
                    put(a, y, b, "trim_wall")
                else:
                    d.clear(x1 - a if flip else x0 + a, y, z0 + b, x1 - a if flip else x0 + a, y, z0 + b)
    for b in (3, 4, 5):                                            # The door to the arch
        x = x1 if flip else x0
        d.clear(x, TOP + 1, z0 + b, x, TOP + 3, z0 + b)
        d.set(x, TOP, z0 + b, "trim")
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if not (0 <= x < 120) or x in range(x0, x1 + 1) and z in range(z0, z1 + 1):
                continue
            side = "south" if z == z0 - 1 else "north" if z == z1 + 1 else "east" if x == x0 - 1 else "west"
            d.set(x, TOP + 5, z, stairs("trim", side, top=True))
            d.set(x, TOP + 6, z, slab("trim"))
    d.hip_roof(x0, z0, x1, z1, TOP + 6)
    d.box(x0 + 4, TOP + 10, z0 + 4, x0 + 4, TOP + 11, z0 + 4, "trim_wall")
    d.box(x0 + 4, TOP + 12, z0 + 4, x0 + 4, TOP + 15, z0 + 4, "lightning_rod[facing=up]")
    # Slits, and tall blind arches outside
    for y in range(13, 23):
        for side in (0, 1, 2, 3):
            for k in (3, 5):
                a, b = {0: (k, 0), 1: (k, 8), 2: (0, k), 3: (8, k)}[side]
                put(a, y, b, "glass_pane")
                put(a, y + 14 - (y > 17) * 5, b, "glass_pane") if y < 19 else None


tower(111, 46, "west")
tower(1, 34, "east")
tower(1, 58, "east")

# ---- Cables from the arch to the edge of the roof

for x in range(24, 97, 6):
    for side in (-1, 1):
        s = Spot(x, CZ + side * (HZ + INNER))
        if x < 30 or x > 90:
            z = next(z for z in range(CZ + side * 20, CZ + side * 60, side) if Spot(x, z).ring == INNER)
            s = Spot(x, z)
        y1, z1 = arch(x) - 1, CZ + side * (spread(x) + 3)
        y2, z2 = int(roof_height(s)) + 1, s.z
        y, z = y1, z1
        steps = abs(z2 - z1)
        d.set(x, y, z, "iron_bars")
        for i in range(1, steps + 1):
            target = round(y1 + (y2 - y1) * i / steps)
            z = z1 + side * i
            while y > target:
                d.set(x, y, z, "iron_bars")
                y -= 1
            if y <= y2 and z == z2:
                break
            d.set(x, y, z, "iron_bars")

# ------------------------------------------------------------------------------------------------ Tools for rooms

BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"


def seat_at(x, y, z, facing, material="wood"):
    """A chair. `facing` is where the sitter looks."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def bench(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def counter(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def mixed(x1, y1, z1, x2, y2, z2, blocks):
    """Filled from a list, in a fixed but irregular order."""
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: blocks[(x * 7 + y * 5 + z * 3 + x * z) % len(blocks)])


def open_door(x, y, z, facing, hinge="left"):
    d.door(x, y, z, facing, hinge=hinge, open=True)


def toilet(x, y, z, facing):
    d.set(x, y, z, stairs("quartz", opposite(facing)))
    dx, dz = SIDES[opposite(facing)]


def basin(x, y, z, facing):
    d.set(x, y, z, "water_cauldron[level=2]")
    d.set(x, y + 1, z, f"tripwire_hook[attached=false,facing={facing}]")


def candles(x, y, z, colour="white", n=3):
    d.set(x, y, z, f"{colour}_candle[candles={n},lit=false]")


def bedroll(x, y, z, facing, colour):
    """Bedding on the floor, for people who slept here."""
    dx, dz = SIDES[facing]
    d.set(x, y, z, colour + "_carpet")
    d.set(x + dx, y, z + dz, "white_carpet")


HAND = "[face=wall,facing={},powered=false]"

# ------------------------------------------------------------------------------------------------ The main stand

Z0, Z1 = 87, 95                                                    # Inside its walls: the pitch lies north, the street south

d.box(36, 1, 86, 84, 9, 96, "wall")
d.clear(37, 1, Z0, 83, 9, Z1)
d.box(36, 1, 86, 36, 9, 91, "wall")
d.box(37, 0, Z0, 83, 0, Z1, "smooth_quartz")
d.box(37, 5, Z0, 83, 5, Z1, "floor")
d.clear(52, 5, 89, 68, 5, Z1)
d.box(36, 4, 86, 84, 4, 86, "trim")

# ---- Outside: tall windows between the ribs, and the frontispiece

for bay in range(1, 9):
    c = 33 + 6 * bay
    if 47 <= c <= 73:
        continue
    for y1, y2 in ((2, 4), (6, 8)):
        d.box(c - 1, y1, 96, c + 1, y2, 96, "glass_pane")
        d.box(c - 1, y1 - 1, 97, c + 1, y1 - 1, 97, slab("trim", top=True))
    d.set(c, 5, 97, slab("trim", top=True))

FRONT = 101
d.box(46, 0, 97, 74, 0, FRONT + 1, "foundation")
d.box(46, 1, 96, 74, 33, FRONT, None)


def front(x):
    """Height of the frontispiece: stepped up towards the middle."""
    far = abs(x - CX)
    return 38 if far <= 6 else 35 if far <= 9 else 31 if far <= 14 else 0


for x in range(46, 75):
    far = abs(x - CX)
    top = front(x)
    for z in range(97, FRONT + 1):
        d.clear(x, 1, z, x, 31, z)
        for y in range(1, top + 1):
            pier = far in (6, 7, 13, 14) or far in (8, 12) and z < FRONT
            block = "accent" if pier else "wall"
            if y == 1:
                block = "foundation"
            if y in (9, 10, 24, top):
                block = "trim"
            if y > 24 and z < 99 and x not in (46, 74):
                block = None if z < 98 else block
            d.set(x, y, z, block)
    if top:
        d.set(x, top, FRONT + 1, stairs("trim", "north", top=True))
        d.set(x, top + 1, FRONT, slab("trim"))
        d.set(x, 24, FRONT + 1, stairs("trim", "north", top=True))
        d.set(x, 25, FRONT + 1, slab("trim"))
for z in range(97, FRONT + 1):                                     # The great arch, five deep
    for x in range(55, 66):
        far = abs(x - CX)
        crown = 14 + round(math.sqrt(max(0, 5.6 ** 2 - far ** 2)))
        inner = far <= 5 - (z < 99)
        if inner:
            d.clear(x, 1, z, x, crown - (z < 99), z)
for x in range(53, 68):                                            # Its moulding
    for y in range(14, 23):
        ring = math.hypot(x - CX, y - 14)
        if 5.6 < ring <= 6.9:
            d.set(x, y, FRONT, "trim")
for x in (54, 66):
    d.box(x, 13, FRONT, x, 14, FRONT, "trim")
    d.set(x, 13, FRONT + 1, stairs("trim", "north", top=True))
    d.set(x, 14, FRONT + 1, slab("trim"))
for x in range(56, 65):                                            # Glass at the back of it
    far = abs(x - CX)
    crown = 13 + round(math.sqrt(max(0, 5.6 ** 2 - far ** 2)))
    d.box(x, 1, 96, x, crown, 96, "glass_pane")
    d.box(x, 1, 97, x, crown, 97, None)
    for y in (4, 9, 10):
        d.set(x, y, 96, "trim")
    if far in (2, 4):
        d.box(x, 1, 96, x, crown, 96, log("wood_beam"))
d.box(55, 1, 96, 55, 20, 96, "wall")
d.box(65, 1, 96, 65, 20, 96, "wall")
d.clear(59, 1, 96, 61, 3, 96)
d.clear(57, 1, 96, 57, 2, 96)
d.clear(63, 1, 96, 63, 2, 96)
open_door(57, 1, 96, "north")
open_door(63, 1, 96, "north", "right")
d.set(57, 3, 96, "glass_pane")
d.set(63, 3, 96, "glass_pane")
d.set(59, 3, 96, stairs("trim", "west", top=True))
d.set(61, 3, 96, stairs("trim", "east", top=True))
for side in (-1, 1):                                               # Side arches, with a player in each niche above
    c = CX + 10 * side
    for x in range(c - 1, c + 2):
        d.clear(x, 1, 97, x, 6 + (x == c), FRONT)
        d.box(x, 1, 96, x, 8, 96, "wall")
        d.clear(x, 12, 100, x, 19 + (x == c), FRONT)
        d.box(x, 12, 99, x, 20, 99, "accent")
        d.set(x, 11, FRONT + 1, slab("trim", top=True))
        d.set(x, 11, FRONT, "trim")
        d.box(x, 1, 98, x, 1, 98, None)
    d.set(c - 1, 6, FRONT, stairs("trim", "west", top=True))
    d.set(c + 1, 6, FRONT, stairs("trim", "east", top=True))
    d.set(c - 1, 19, FRONT, stairs("trim", "west", top=True))
    d.set(c + 1, 19, FRONT, stairs("trim", "east", top=True))
    lean = "west" if side < 0 else "east"                          # The player: legs, shirt, arms, head, ball
    d.box(c, 12, 100, c, 13, 100, "trim_wall")
    d.box(c, 14, 100, c, 15, 100, "trim")
    d.set(c + side, 15, 100, stairs("trim", opposite(lean), top=True))
    d.set(c - side, 15, 100, "trim_wall")
    d.set(c - side, 16, 100, "trim_wall")
    d.set(c, 16, 100, "trim")
    d.set(c + side, 12, 101, "bone_block")


def badge(cx, cy, z, radius):
    """The club's badge: a white heron's head on a teal disc, seen from the south."""
    picture = {
        (-1, 3): 1, (0, 3): 1, (1, 3): 1, (-2, 2): 1, (-1, 2): 1, (0, 2): 2, (1, 2): 1, (2, 2): 3, (3, 2): 3, (4, 2): 3,
        (-3, 3): 2, (-4, 2): 2, (-1, 1): 1, (0, 1): 1, (1, 1): 1, (2, 1): 3, (3, 1): 3,
        (-1, 0): 1, (0, 0): 1, (-2, -1): 1, (-1, -1): 1, (-2, -2): 1, (-1, -2): 1, (-2, -3): 1, (-1, -3): 1, (0, -3): 1, (-1, -4): 1, (0, -4): 1, (1, -4): 1, (2, -4): 1,
        (-3, 2): 2}
    for x in range(-radius - 2, radius + 3):
        for y in range(-radius - 2, radius + 3):
            far = math.hypot(x, y)
            if far <= radius + 0.4:
                d.set(cx + x, cy + y, z, {1: WHITE, 2: "black_concrete", 3: ORANGE, None: TEAL}[picture.get((x, y))])
            elif far <= radius + 1.5:
                d.set(cx + x, cy + y, z, "trim")


badge(CX, 30, FRONT + 1, 5)
for x in (CX - 14, CX - 8, CX + 8, CX + 14):                       # Flags
    y = front(x) + 1
    d.box(x, y, 99, x, y + 7, 99, "wood_fence")
    d.set(x, y, 99, "trim")
    d.box(x + 1, y + 5, 99, x + 3, y + 7, 99, lambda a, b, c: "white_wool" if b == y + 6 else "cyan_wool")
for x in range(47, 74):                                            # The attic is a terrace that looks over the street
    for z in range(97, 100):
        if d.get(x, 24, z) is None:
            d.set(x, 24, z, "paving")

# ---- The hall: marble floor, two stairs, a chandelier of footballs, and the way to the pitch

for x in range(52, 69):
    for z in range(Z0, Z1 + 1):
        far = math.hypot(x - CX, z - 92)
        d.set(x, 0, z, "polished_diorite" if far > 3.6 else "cyan_terracotta" if far > 2.6 else "smooth_quartz")
d.box(51, 1, Z0, 51, 9, Z1, "smooth_quartz")
d.box(69, 1, Z0, 69, 9, Z1, "smooth_quartz")
d.box(52, 1, Z0 - 1, 68, 9, Z0 - 1, "smooth_quartz")
for x in (51, 69):
    for z in (88, 92):
        for y in range(1, 10):
            d.set(x, y, z, "quartz_pillar[axis=y]")
d.box(52, 5, 87, 68, 5, 88, "floor")
d.box(52, 6, 88, 68, 6, 88, "wood_fence")
for x in range(52, 69):
    d.set(x, 5, 89, stairs("quartz", "north", top=True))
for side in (-1, 1):                                               # Stairs up along both walls
    a, b = (52, 53) if side < 0 else (67, 68)
    for i in range(5):
        for x in (a, b):
            d.clear(x, 2 + i, 93 - i, x, 9, 93 - i)
            d.set(x, 1 + i, 93 - i, stairs("quartz", "north"))
            if i:
                d.box(x, 1, 93 - i, x, i, 93 - i, "smooth_quartz")
        d.set(b + 1 if side < 0 else a - 1, 2 + i, 93 - i, BARS)
        if i:
            d.box(b + 1 if side < 0 else a - 1, 1, 93 - i, b + 1 if side < 0 else a - 1, 1 + i, 93 - i, "smooth_quartz")
    d.set(a, 6, 88, "air")
    d.set(b, 6, 88, "air")
for x in range(57, 64):                                            # A ring of lamps on four chains
    for z in range(89, 96):
        far = math.hypot(x - 60, z - 92)
        if 2.4 < far < 3.5:
            d.set(x, 7, z, LAMP if (x + z) % 2 else "waxed_cut_copper")
            if x in (58, 62) and z in (90, 94):
                d.box(x, 8, z, x, 9, z, "iron_chain[axis=y]")
for x in (52, 53, 54, 66, 67, 68):                                 # Lining of the street wall, with last year's teams on it
    d.box(x, 1, 95, x, 9, 95, "smooth_quartz")
    d.set(x, 1, 95, TEAL)
for x0 in (54, 64):
    for x in range(x0 - 1, x0 + 4):
        for y in range(1, 5):
            frame = x in (x0 - 1, x0 + 3) or y in (1, 4)
            d.set(x, y, 87, "waxed_cut_copper" if frame else ("white_terracotta", "brown_terracotta", "light_gray_terracotta", "orange_terracotta")[(x * 3 + x0) % 4] if y == 3 else TEAL)
for x in (55, 65):                                                 # Reception, and the registration desks of the last days
    d.set(x, 1, 94, "potted_fern")
counter(55, 90, 57, 90, 1, "south", "quartz")
d.set(55, 2, 90, "bell[attachment=floor,facing=south]")
counter(63, 90, 65, 90, 1, "south", "quartz")
mixed(63, 2, 90, 65, 2, 90, ["white_carpet", "light_gray_carpet"])
seat_at(56, 1, 89, "south")
seat_at(64, 1, 89, "south")
for x, z, c in ((62, 93, "brown_shulker_box"), (63, 93, "barrel[facing=up]"), (66, 94, "red_shulker_box"), (57, 94, "blue_shulker_box")):
    d.set(x, 1, z, c if "barrel" in c else c + "[facing=up]")

# ---- The tunnel

for x in range(57, 64):
    for z in range(71, 87):
        r = z - 70
        floor = 0 if z >= 86 else max(FIELD, z - 85)
        shell = x in (57, 63)
        if r >= 5 and not shell:
            for y in range(floor + 1, 1 if r < 13 else 3):
                if y <= 0:
                    d.set(x, y, z, "air")
                else:
                    d.clear(x, y, z, x, y, z)
            if r >= 12:
                d.set(x, 3, z, "trim") if r < 15 else None
            elif r >= 8:
                d.set(x, 1 if r > 9 else 0, z, "trim")
            else:
                d.dig(x, FIELD + 1, z, x, 0, z)
                d.clear(x, 1, z, x, 3, z)
        elif r >= 5:
            for y in range(max(FIELD, floor - 1), 1 if r > 7 else terrace(Spot(x, z)) + 1):
                d.set(x, y, z, TEAL if y % 2 else WHITE)
            if r <= 9:
                d.set(x, (0 if r > 7 else terrace(Spot(x, z))) + 1, z, BARS)
        if not shell:
            if 82 <= z <= 85:
                d.set(x, z - 85, z, stairs("trim", "south"))
            elif r >= 4 and z < 82:
                d.set(x, FIELD, z, "cyan_terracotta" if x == 60 else "gray_concrete")
for x in range(58, 63):                                            # Through the wall round the pitch
    d.dig(x, FIELD + 1, 74, x, 0, 74)
    d.set(x, FIELD, 74, "paving")
    d.clear(x, 1, 86, x, 2, 86)
    d.set(x, 0, 86, "trim")
    d.set(x, 3, 86, "trim")
for z in range(72, 76):                                            # The glazed canopy that rolled out on match days
    for x in range(57, 64):
        edge = x in (57, 63)
        if edge and z < 74:
            d.box(x, FIELD + 1, z, x, FIELD + 3, z, "light_blue_stained_glass" if z == 72 else "white_concrete")
        elif not edge:
            d.set(x, FIELD + 4 + (z > 73), z, "light_blue_stained_glass")
for z in (77, 80):
    d.set(60, 0 if z < 78 else 1, z, LAMP)

# ---- Ground floor, west: the home side

def lining(x1, z1, x2, z2, y, colour, height=4, above="white_concrete", keep=()):
    """Paints the walls round a room, seen from inside."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if (x in (x1 - 1, x2 + 1)) != (z in (z1 - 1, z2 + 1)):
                for up in range(height):
                    if d.get(x, y + up, z) in ("wall", "accent", "white_concrete", "smooth_quartz") and z != 96:
                        d.set(x, y + up, z, colour if up == 0 else above)


d.box(44, 1, Z0, 44, 4, Z1, WHITE)
d.box(44, 1, 91, 44, 2, 92, "air")
d.box(37, 0, Z0, 43, 0, Z1, "light_gray_concrete")
d.box(45, 0, Z0, 50, 0, Z1, lambda x, y, z: "cyan_terracotta" if (x + z) % 2 else "white_terracotta")
lining(45, Z0, 50, Z1, 1, TEAL)
d.clear(51, 1, 91, 51, 2, 92)                                      # From the hall
for z in (87, 88, 89, 94, 95):                                     # Lockers with the shirts on their hooks
    d.set(45, 1, z, stairs("wood", "west"))
    d.set(45, 3, z, "wood_slab[type=top]")
for z in (87, 88, 89, 94):
    d.set(50, 1, z, stairs("wood", "east"))
    d.set(50, 3, z, "wood_slab[type=top]")
for x, z, side in ((45, 87, "east"), (45, 89, "east"), (45, 94, "east"), (50, 88, "west"), (50, 94, "west")):
    d.set(x, 2, z, f"cyan_wall_banner[facing={side}]")
bench(47, 87, 48, 87, 1, "south")
d.box(47, 2, 86, 48, 3, 86, "green_terracotta")                    # The plan of the last match, on its board
d.set(47, 3, 86, "lime_concrete")
table(47, 1, 91, "white_carpet")
table(48, 1, 91, "white_carpet")
d.set(46, 1, 95, "cauldron")
d.loot(48, 1, 95, "medical", "north")
d.box(37, 0, 87, 43, 0, 90, "white_terracotta")                    # The bath the whole team fits into
d.box(37, 1, 90, 41, 1, 90, "smooth_quartz")
d.box(41, 1, 87, 41, 1, 90, "smooth_quartz")
d.box(37, 1, 87, 40, 1, 89, "water")
d.box(37, 0, 87, 40, 0, 89, "prismarine_bricks")
d.box(37, 2, 86, 42, 4, 86, lambda x, y, z: "cyan_terracotta" if (x + y) % 2 else "white_concrete")
for x in (38, 40):
    d.set(x, 3, 87, f"tripwire_hook[attached=false,facing=south]")
d.box(39, 1, 92, 42, 1, 92, "air")
d.set(38, 1, 94, "white_bed[facing=west,part=foot]")               # The masseur's table and the laundry
d.set(37, 1, 94, "white_bed[facing=west,part=head]")
d.set(40, 1, 95, "white_concrete")
d.set(41, 1, 95, "white_concrete")
d.set(42, 1, 95, "cyan_wool")
d.set(42, 2, 95, "white_wool")
d.set(43, 1, 95, "cyan_wool")
for x in (40, 41):
    d.set(x, 1, 95, "observer[facing=north,powered=false]")
    d.set(x, 2, 95, "white_carpet")

# ---- Ground floor, east: the guests, the referee, and the press

d.box(75, 1, Z0, 75, 4, Z1, WHITE)
d.clear(75, 1, 91, 75, 2, 92)
d.clear(69, 1, 91, 69, 2, 92)
d.box(70, 0, Z0, 74, 0, Z1, "light_gray_terracotta")
lining(70, Z0, 74, Z1, 1, ORANGE, above="light_gray_concrete")
bench(70, 87, 70, 89, 1, "east", "stone_brick")                    # Bare benches and one cold shower for the guests
bench(74, 87, 74, 89, 1, "west", "stone_brick")
d.set(72, 1, 87, "cauldron")
d.set(72, 3, 87, "tripwire_hook[attached=false,facing=south]")
d.set(70, 1, 95, "orange_wool")
d.set(71, 1, 95, "orange_shulker_box[facing=up]")
d.loot(73, 1, 95, "home", "north")
d.box(76, 0, Z0, 83, 0, Z1, "blue_terracotta")                     # Where the manager explained himself
lining(76, Z0, 83, Z1, 1, "blue_concrete")
counter(78, 88, 81, 88, 1, "south")
for x in (79, 80):
    seat_at(x, 1, 87, "south")
    d.set(x, 2, 88, "lightning_rod[facing=up]")
d.box(78, 2, 86, 81, 4, 86, lambda x, y, z: (TEAL, WHITE)[(x + y) % 2])
for z in (90, 92, 94):
    for x in (77, 78, 80, 81, 82):
        if (x, z) not in ((78, 92), (82, 94), (80, 90)):
            seat_at(x, 1, z, "north", "spruce")
d.set(76, 1, 95, "wood_fence")
d.set(76, 2, 95, "dispenser[facing=north]")
d.clear(84, 1, 93, 84, 2, 94)                                      # Side doors to the arcade
d.clear(36, 1, 93, 36, 2, 94)
open_door(84, 1, 93, "west")
open_door(36, 1, 93, "east")
d.set(84, 1, 94, "wall")
d.set(84, 2, 94, "wall")
d.set(36, 1, 94, "wall")
d.set(36, 2, 94, "wall")

# ---- Middle floor: boxes for the rich in the west, the club museum in the east

for x in range(37, 84):
    if (x - 36) % 6:
        d.box(x, 6, 86, x, 8, 86, "glass_pane" if x % 6 else log("wood_beam"))
BOXES = [(37, 41, "red", "crimson"), (43, 46, "blue", "birch"), (48, 50, "green", "dark_oak")]
for x1, x2, colour, timber in BOXES:
    d.box(x1, 5, 87, x2, 5, 91, colour + "_wool")
    d.box(x2 + 1, 6, Z0, x2 + 1, 9, 91, "stripped_" + ("dark_oak" if timber == "crimson" else timber) + "_log[axis=y]")
    d.box(x1, 6, 92, x2, 9, 92, WHITE)
    d.clear(x1 + 1, 6, 92, x1 + 1, 7, 92)
    for x in range(x1, x2 + 1):
        seat_at(x, 6, 88, "north", timber)
        d.set(x, 9, 90, LAMP) if x == x1 + 1 else None
    table(x2, 6, 90)
    d.set(x1, 6, 91, "barrel[facing=up]")
    d.set(x1, 7, 91, "flower_pot")
d.box(51, 6, Z0, 51, 9, 91, "smooth_quartz")
d.loot(41, 6, 91, "treasure", "north")
d.clear(38, 6, 86, 38, 7, 86)                                      # The door of the first box to its own seats outside
d.set(38, 5, 86, stairs("trim", "south"))
d.set(38, 4, 85, stairs("trim", "south"))
d.clear(51, 6, 93, 51, 7, 94)
d.box(37, 5, 93, 50, 5, 95, "red_wool")
d.clear(36, 6, 93, 36, 7, 94)
mixed(47, 6, 95, 50, 6, 95, ["barrel[facing=up]", "smoker[facing=north]", "barrel[facing=up]"])
d.set(48, 7, 95, "cake[bites=5]")
candles(49, 7, 95, "red", 2)

d.clear(69, 6, 87, 69, 7, 88)                                      # The museum
d.clear(51, 6, 87, 51, 7, 87)
d.box(50, 6, 87, 50, 6, 88, "air")
d.clear(69, 6, 93, 69, 7, 94)
d.clear(84, 6, 90, 84, 7, 91)
d.box(70, 5, Z0, 83, 5, Z1, lambda x, y, z: "cyan_wool" if x in (70, 83) or z in (Z0, Z1) else "light_gray_wool")
lining(70, Z0, 83, Z1, 6, TEAL, 4)


def trophy(x, y, z, metal):
    """A cup under glass."""
    d.set(x, y, z, "smooth_quartz")
    d.set(x, y + 1, z, metal)


CUPS = ["bell[attachment=floor,facing=south]", "decorated_pot", "brewing_stand[has_bottle_0=false,has_bottle_1=false,has_bottle_2=false]", "conduit", "gold_block", "lightning_rod[facing=up]", "heavy_core"]
for i, x in enumerate(range(71, 84, 2)):
    trophy(x, 6, 95, CUPS[i])
    trophy(x, 6, 91, CUPS[(i * 3 + 1) % 7]) if x not in (77,) else None
d.box(76, 6, 91, 78, 6, 91, "smooth_quartz")                       # The great cup, twice as large as any other
d.set(77, 7, 91, "gold_block")
d.set(77, 8, 91, "raw_gold_block")
d.set(76, 8, 91, stairs("waxed_cut_copper", "east", top=True))
d.set(78, 8, 91, stairs("waxed_cut_copper", "west", top=True))
d.set(77, 9, 91, "yellow_stained_glass")
for x in (73, 81):                                                 # Famous shirts
    d.set(x, 7, 87, "cyan_banner[rotation=8]")
    d.set(x, 6, 87, "smooth_quartz")
d.loot(77, 6, 88, "treasure", "south")
d.box(83, 7, 87, 83, 8, 88, "chiseled_bookshelf[facing=west]")

# ------------------------------------------------------------------------------------------------ The marathon gate

for x in range(0, 30):
    r = CX - HX - x
    for z in range(42, 59):
        side = z in (42, 58)
        if side and x >= 10:                                       # The cut ends of the stands
            s = Spot(x, z)
            if 4 <= r <= 28:
                top = (terrace(s) if r <= 13 else 10 if r == 14 else upper(s) if r <= 25 else 18) or 0
                top = max(top + 1, 0)
                d.box(x, FIELD, z, x, top, z, "wall")
                d.set(x, top + 1, z, slab("trim"))
                if r <= 14:
                    d.set(x, top, z, "trim")
        elif not side:
            drop = max(0, min(8, 17 - r)) if r >= 0 else 8         # Halves of a block below the street
            y = -((drop + 1) // 2)
            if r >= 4:
                d.box(x, y, z, x, 0, z, "air") if y < 0 else None
                d.clear(x, 1, z, x, 40, z) if x < 28 else None
                d.set(x, y if not drop % 2 else y, z, "paving" if drop % 2 == 0 else "paving_slab[type=bottom]")
                if drop % 2:
                    d.set(x, y - 1, z, "foundation")
                if z in (44, 56) and drop % 2 == 0:
                    d.set(x, y, z, WHITE)
for x in range(26, 28):
    for z in range(43, 58):
        d.set(x, FIELD, z, "paving")

for z in range(43, 58):                                            # A net of pennants between the two towers
    sag = round(3 * (1 - ((z - 50) / 7) ** 2))
    d.set(8, 30 - sag, z, "wood_fence")
    if z % 2:
        d.set(8, 29 - sag, z, (TEAL, WHITE, ORANGE)[z // 2 % 3].replace("concrete", "wool"))


def bus(x, z):
    """The team's bus, standing across the gate: 11 long from north to south, 4 wide."""
    for b in range(11):
        for a in range(4):
            shell = a in (0, 3) or b in (0, 10)
            d.set(x + a, 1, z + b, "black_concrete" if a in (0, 3) and b in (2, 8) else "gray_concrete")
            d.set(x + a, 2, z + b, (TEAL if (b + 12) % 5 else WHITE) if shell else None)
            d.set(x + a, 3, z + b, ("black_stained_glass" if b % 4 else TEAL) if shell else None)
            d.set(x + a, 4, z + b, WHITE)
    for b in range(2, 9):                                          # Seats, and luggage on the roof
        d.set(x + 1, 2, z + b, stairs("cyan_wool", "south")) if b % 2 else None
    d.clear(x + 3, 1, z + 8, x + 3, 3, z + 8)
    d.set(x + 2, 1, z + 8, stairs("gray_concrete", "west"))
    d.clear(x + 2, 2, z + 8, x + 2, 3, z + 8)
    for a, b, block in ((1, 2, "brown_shulker_box[facing=up]"), (2, 3, "barrel[facing=up]"), (1, 5, "hay_block[axis=x]"), (2, 6, "red_wool"), (1, 6, "white_wool")):
        d.set(x + a, 5, z + b, block)
    for a in (0, 3):
        d.set(x + a, 2, z + 10, "yellow_stained_glass")
        d.set(x + a, 2, z, "red_stained_glass")
    d.loot(x + 1, 2, z + 1, "home", "south")


bus(4, 43)
for z in (55, 56):                                                 # Crowd barriers close the rest, but for one gap
    d.set(6, 1, z, "iron_bars")
for x, z in ((12, 45), (12, 46), (12, 47), (13, 52), (13, 53), (13, 54)):
    d.set(x, 1, z, "iron_bars")
for x, z in ((11, 49), (11, 50), (10, 53)):                        # Sandbags
    d.set(x, 1, z, "light_gray_wool")
d.set(11, 2, 50, slab("light_gray_wool"))

# ------------------------------------------------------------------------------------------------ The scoreboard

GLYPHS = {
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
}
BX = 101                                                           # Its face; the pitch lies to the west
d.box(BX, 28, 35, BX + 4, 38, 65, None)
for z in range(35, 66):
    for y in range(28, 39):
        rim = z in (35, 65) or y in (28, 38)
        d.set(BX, y, z, "trim" if rim else "black_concrete")
        for x in range(BX + 1, BX + 5):
            wall = z in (35, 65) or x == BX + 4
            d.set(x, y, z, "floor" if y == 28 else "flat_roof" if y == 38 else "wall" if wall else "air")
            if y == 38 and wall:
                d.set(x, y, z, "trim")
for middle, digit in ((45, "3"), (55, "2")):
    for row, line in enumerate(GLYPHS[digit]):
        for column, on in enumerate(line):
            if on == "1":
                d.set(BX, 36 - row, middle - 2 + column, "yellow_concrete")
for y in (32, 34):
    d.set(BX, y, 50, "yellow_concrete")
for (dz, dy), colour in {**{(a, b): WHITE for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (0, 3), (1, 3), (1, 4))}, (2, 4): ORANGE, (3, 4): ORANGE}.items():
    d.set(BX, 31 + dy, 38 + dz, colour)                            # The heron at home; the guests are a red fox's face
for (dz, dy), colour in {(0, 4): "red_concrete", (4, 4): "red_concrete", (0, 3): "red_concrete", (1, 3): "red_concrete", (2, 3): "red_concrete", (3, 3): "red_concrete", (4, 3): "red_concrete",
                         (0, 2): "red_concrete", (1, 2): WHITE, (2, 2): "red_concrete", (3, 2): WHITE, (4, 2): "red_concrete", (1, 1): "red_concrete", (2, 1): "red_concrete", (3, 1): "red_concrete", (2, 0): WHITE}.items():
    d.set(BX, 31 + dy, 60 + dz, colour)
for z in range(41, 60):                                            # Minutes played, one lamp each: the game never ended
    d.set(BX, 29, z, "yellow_concrete" if z < 57 else LAMP)
for z in range(36, 65):
    if z % 7 == 1:
        d.box(BX + 1, 29, z, BX + 1, 37, z, log("wood_beam"))
d.box(BX + 1, 33, 36, BX + 1, 33, 64, "wood_slab[type=top]")       # The plank from which the numbers were hung
for z in (50,):
    for y in range(29, 34):
        d.set(BX + 2, y, z, "ladder[facing=east]")
        d.set(BX + 1, y, z, "wood")
d.set(BX + 1, 33, 50, "wood_slab[type=top]")
mixed(BX + 3, 29, 52, BX + 3, 31, 57, ["yellow_concrete", "black_concrete", "bookshelf", "black_concrete", "yellow_concrete", "barrel[facing=west]"])
d.bed(BX + 3, 29, 62, "south", "yellow")                           # The scorer stayed on
d.set(BX + 2, 29, 64, "barrel[facing=up]")
candles(BX + 2, 30, 64, "yellow", 2)
d.set(BX + 3, 29, 60, "furnace[facing=west,lit=false]")
d.loot(BX + 3, 29, 45, "tools", "west")
d.set(BX + 3, 29, 46, "crafting_table")
mixed(BX + 3, 29, 38, BX + 3, 30, 43, ["yellow_wool", "black_wool", "barrel[facing=west]", "yellow_wool"])
for z in (39, 44, 56, 61):
    d.box(BX + 4, 31, z, BX + 4, 32, z + 1, "glass_pane")
s = Spot(BX + 5, 58)                                               # Out to the roof
d.clear(BX + 4, 29, 58, BX + 4, 30, 58)
open_door(BX + 4, 29, 58, "west")
for x in range(BX + 5, BX + 8):
    y = int(roof_height(Spot(x, 58)))
    if y < 29 and d.get(x, 28, 58) is None:
        d.set(x, 28, 58, stairs("trim", "west") if x == BX + 6 else "trim")
for z in (36, 64):                                                 # Struts down to the roof
    for x in range(BX + 5, BX + 8):
        d.set(x, 28 + 5 - (x - BX - 5) * 2, z, stairs("trim", "west"))
        d.box(x, 25, z, x, 32 - (x - BX - 5) * 2, z, "accent")

# ------------------------------------------------------------------------------------------------ The commentators, hung under the roof

for x in range(50, 71):
    for z in range(82, 87):
        edge = x in (50, 70) or z in (82, 86)
        d.set(x, 26, z, "trim")
        d.set(x, 31, z, "trim")
        for y in range(27, 31):
            d.set(x, y, z, ("accent" if x % 5 == 0 or y == 27 or z == 86 else "glass_pane") if edge else "air")
        if z == 82:
            d.set(x, 26, z, stairs("trim", "south", top=True))
for x in (55, 60, 65):
    d.box(x, 27, 83, x, 30, 83, "accent") if x != 60 else None
    d.box(x, 32, 84, x, 32, 84, "accent")
    d.box(x, 32, 86, x, 32, 86, "accent")
for x in (52, 57, 62, 67):
    counter(x - (x > 60), 83, x + 1, 83, 27, "south", "quartz")
    d.set(x, 28, 83, "lightning_rod[facing=up]")
    d.set(x + 1, 28, 83, "white_carpet" if x % 2 else "light_gray_carpet")
    seat_at(x, 27, 84, "north", "cyan_wool")
d.box(51, 26, 83, 69, 26, 85, "gray_wool")
d.set(69, 27, 85, "jukebox")
d.set(51, 27, 85, "barrel[facing=up]")
d.clear(57, 27, 86, 57, 28, 86)
for z in range(87, 96):                                            # The catwalk back to the last row
    d.set(57, 26, z, "wood")
    for x in (56, 58):
        d.set(x, 27, z, "wood_fence")
        d.set(x, 26, z, "wood")
d.clear(56, 27, 95, 57, 27, 95)
d.flight(53, 22, 95, "east", 4, material="trim", under="trim")

# ------------------------------------------------------------------------------------------------ Under the north stand: the flag workshop

for s in RING:
    if s.side == "N" and 36 < s.x < 84:
        x, z, r = s.x, s.z, s.ring
        if r == 13:
            d.box(x, 1, z, x, 3, z, "smooth_quartz")
        if 14 <= r <= 21:
            d.set(x, 0, z, "dark_oak_planks" if (x // 4 + z // 4) % 2 else "spruce_planks")
        if r == 22:
            d.set(x, 11, z, "wood_fence")
        if r == 21 and s.edge < 0.55:
            d.box(x, 1, z, x, 13, z, "accent")
            for dx, side in ((-1, "east"), (1, "west")):
                d.set(x + dx, 9, z, stairs("trim", side, top=True))
        elif r == 21:
            d.set(x, 9, z, "trim")
for s in RING:                                                     # Side walls of the hall, and bridges to the upper ways
    x, z, r = s.x, s.z, s.ring
    if s.side == "N" and x in (36, 84) and 13 <= r <= 21:
        d.box(x, 1, z, x, terrace(s) - 3, z, "wall")
        if r in (18, 19):
            d.clear(x, 1, z, x, 2, z)
    if s.side == "N" and s.bay in HIGH_WAYS["N"] and 1.6 <= abs(s.off) < 2.6 and 18 <= r <= 22 and 36 < x < 84:
        d.set(x, 11, z, "wood_fence")
        d.set(x, 10, z, "trim")
    if s.side == "N" and s.bay in HIGH_WAYS["N"] and abs(s.off) < 1.6 and r == 22:
        d.clear(x, 11, z, x, 13, z)

CLOTH = ["cyan_wool", "white_wool", "orange_wool", "light_blue_wool", "yellow_wool", "red_wool"]


def cutting_table(x1, z1, x2, z2, colours):
    """A long table with flags spread over it."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, 1, z, "spruce_slab[type=top]")
            d.set(x, 2, z, colours[(x - x1) // 3 % len(colours)] + "_carpet")


cutting_table(54, 13, 60, 14, ["cyan", "white", "orange"])
d.set(55, 2, 13, "white_carpet")
for x, z in ((55, 15), (58, 15), (56, 12)):
    seat_at(x, 1, z, "north" if z == 15 else "south", "spruce")
for x in (63, 65, 67):                                             # Sewing machines
    d.set(x, 1, 15, "loom[facing=north]")
    seat_at(x, 1, 14, "south", "spruce")
mixed(44, 1, 16, 48, 3, 16, CLOTH)                                 # Bolts of cloth
mixed(71, 1, 16, 74, 2, 16, CLOTH[1:])
d.loot(75, 1, 16, "tools", "north")
d.loot(43, 1, 16, "warehouse", "north")
for x in range(41, 80):                                            # A gore of the balloon, chalked on the floor at full size and half laid out
    wide = 1.9 * math.sin(math.pi * (x - 40) / 40) ** 0.7
    for z in range(9, 13):
        if abs(z - 10.5) <= wide + 0.1:
            edge = abs(z - 10.5) > wide - 0.9
            d.set(x, 0, z, WHITE if edge else d.get(x, 0, z))
            if x < 58:
                d.set(x, 1, z, ("orange" if x // 5 % 2 else "white") + "_carpet")
# The banner they were working on when they changed their minds: a heron's eye, hung from the slope
for x in range(50, 71):
    for y in range(4, 10):
        far = math.hypot((x - 60) / 1.7, y - 6.5)
        d.set(x, y + 1, 17, None)
for bay in (2, 4, 5, 7):                                           # Drums, paint and poles along the back
    c = 33 + 6 * bay
    d.set(c - 1, 1, 16 if bay not in (2, 7) else 15, "note_block[instrument=basedrum,note=0,powered=false]")
    d.set(c + 1, 1, 17, "barrel[facing=up]")

# ------------------------------------------------------------------------------------------------ The balloon

BY, BR = 35, 12.3                                                  # Its middle and its radius
MOUTH = 15
PATCH = ["cyan_wool", "white_wool", "orange_wool", "light_blue_wool", "yellow_wool", "white_wool", "red_wool", "cyan_wool"]


def girth(y):
    """The radius of the balloon at layer y."""
    if y >= BY:
        return math.sqrt(max(0, BR ** 2 - (y - BY) ** 2))
    t = min(1, (BY - y) / (BY - MOUTH))
    return 3.1 + (BR - 3.1) * math.cos(t * math.pi / 2) ** 0.85


def envelope(x, y, z):
    """Gores of cloth, each made of many flags; low on the west side it was never closed."""
    turn = (math.degrees(math.atan2(z - CZ, x - CX)) + 360) % 360
    gore = int(turn // 30)
    open_side = abs(turn - 180) < 52 and y < BY - 1 - abs(turn - 180) / 9
    if open_side:
        ropes = min(abs(turn - each) for each in (150, 180, 210)) * math.pi / 180 * girth(y) < 0.6
        return "iron_chain[axis=y]" if ropes else "wood_fence" if y in (BY - 6, BY - 13) else None
    if y in (BY - 7, BY + 5):
        return "white_wool"
    block = PATCH[gore % 6]
    n = (gore * 13 + (y + gore * 2) // 4 * 7) % 11
    if n == 3:
        return PATCH[(gore + 3) % 8]
    if n == 7:
        return PATCH[(gore + 5) % 8]
    return block


for y in range(MOUTH, int(BY + BR) + 1):
    here, above, under = girth(y), girth(y + 1) if y < BY + BR - 1 else 0, girth(y - 1)
    for x in range(CX - 13, CX + 14):
        for z in range(CZ - 13, CZ + 14):
            far = math.hypot(x - CX, z - CZ)
            if far <= here + 0.3 and (far > here - 0.8 or far > min(above, under) + 0.3 and (y > MOUTH)):
                d.set(x, y, z, envelope(x, y, z))
for x, z in ((57, 50), (63, 50), (60, 47), (60, 53)):              # What it hangs from
    top = int(BY + BR)
    d.box(x, top, z, x, arch(x) - 4 if z == 50 else arch(x) - 3, z, "iron_chain[axis=y]") if z == 50 else None
d.box(56, 48, 50, 64, 48, 50, log("wood_beam", "x"))
d.box(60, 48, 46, 60, 48, 54, log("wood_beam", "z"))
for x in (57, 63):
    d.box(x, 49, 50, x, arch(x) - 3, 50, "iron_chain[axis=y]")

B0, B1 = 57, 63                                                    # The basket, hanging ready at layer 7
D = 7
for x in range(B0, B1 + 1):
    for z in range(47, 54):
        edge = x in (B0, B1) or z in (47, 53)
        corner = x in (B0, B1) and z in (47, 53)
        d.set(x, D, z, "wood")
        if corner:
            d.box(x, D + 1, z, x, D + 3, z, log("wood_beam"))
            d.set(x, D - 1, z, "iron_chain[axis=y]")
        elif edge:
            d.set(x, D + 1, z, "bamboo_mosaic")
            if (x + z) % 3 == 0:
                d.set(x, D, z, "brown_wool")
for x in (B0, B1):                                                 # Ropes up to the mouth
    for z in (47, 53):
        for y in range(D + 4, MOUTH + 1):
            pull = 1 if y > MOUTH - 4 else 0
            d.set(x + (pull if x < CX else -pull), y, z, "iron_chain[axis=y]")
d.clear(60, D + 1, 53, 60, D + 1, 53)                              # Where you step in
for x, z in ((59, 51), (61, 51)):                                  # Burners, on a frame
    d.box(x, D + 1, 49, x, D + 3, 49, "iron_bars")
    d.set(x, D + 4, 49, "blast_furnace[facing=south,lit=false]")
    d.set(x, D + 5, 49, "campfire[lit=false]")
d.loot(58, D + 1, 48, "treasure", "south")
d.set(62, D + 1, 48, "barrel[facing=up]")
d.set(62, D + 2, 48, "cartography_table")
d.set(58, D + 1, 51, "brown_wool")
d.set(58, D + 1, 52, "hay_block[axis=y]")
d.set(62, D + 1, 52, "white_wool")
d.set(62, D + 1, 51, "water_cauldron[level=3]")
for y in range(D + 1, arch(CX) + 1):                               # A bamboo mast: up through the balloon and out on the arch
    d.set(60, y, 50, "scaffolding[bottom=false,distance=0]")
d.box(60, FIELD + 1, 50, 60, D - 1, 50, log("wood_beam"))

# The scaffold round it: posts of beams, planks from the benches, stairs along two sides
for a in (54, 66):
    for b in (44, 50, 56):
        for x, z in ((a, b), (b + 10, a - 10)):
            d.box(x, FIELD + 1, z, x, D + 1, z, log("wood_beam"))
            d.set(x, FIELD, z, "foundation")
for y in (1, D):
    for x in range(54, 67):
        for z in range(44, 57):
            far = max(abs(x - CX), abs(z - CZ))
            if 5 <= far <= 6 or y == D and far == 4 and x == 60 and z > 50:
                if d.get(x, y, z) is None:
                    d.set(x, y, z, "wood")
            if far == 6 and d.get(x, y + 1, z) is None:
                d.set(x, y + 1, z, "wood_fence")
            if far == 5 and y == D and z != 55 and d.get(x, y + 1, z) is None and (x + z) % 9 == 0:
                d.set(x, y + 1, z, "white_wool")
for i in range(5):                                                 # Up from the grass along the south, then along the east
    for w in (55, 56):
        for up in range(1, 4):
            y = FIELD + 1 + i + up
            d.set(56 + i, y, w, "air") if y <= 0 else d.clear(56 + i, y, w, 56 + i, y, w)
        d.set(56 + i, FIELD + 1 + i, w, stairs("wood", "east"))
        d.set(56 + i, FIELD + i, w, stairs("wood", "west", top=True)) if i else None
for i in range(6):
    for w in (65, 66):
        for up in range(1, 4):
            d.clear(w, 2 + i + up, 54 - i, w, 2 + i + up, 54 - i)
        d.set(w, 2 + i, 54 - i, stairs("wood", "north"))
        d.set(w, 1 + i, 54 - i, stairs("wood", "south", top=True)) if i else None
d.box(61, 1, 55, 66, 1, 56, "wood")
d.clear(61, 2, 55, 65, 4, 55)
d.clear(65, 2, 55, 66, 2, 55)
d.box(65, D, 47, 66, D, 48, "wood")
d.clear(65, D + 1, 47, 65, D + 3, 48)

# ------------------------------------------------------------------------------------------------ The village on the pitch

G = FIELD + 1                                                      # The first free layer on the grass


def goal(x, side):
    """`side` is where the net lies: -1 west, 1 east."""
    for z in (45, 55):
        d.box(x, G, z, x, G + 3, z, "white_concrete")
    d.box(x, G + 3, 45, x, G + 3, 55, "white_concrete")
    for z in range(45, 56):
        for y in range(G, G + 4):
            d.set(x + 2 * side, y, z, "white_stained_glass_pane" if side < 0 else "glass")
        if z in (45, 55):
            d.box(x + side, G, z, x + side, G + 3, z, "white_stained_glass_pane" if side < 0 else "glass")
        d.set(x + side, G + 3, z, "white_stained_glass_pane" if side < 0 else "glass")


goal(CX - 28, -1)
goal(CX + 28, 1)
for z in range(46, 55):                                            # The east goal has become a glasshouse
    d.set(89, FIELD, z, "farmland[moisture=7]")
    d.set(89, G, z, ("sweet_berry_bush[age=3]", "azalea", "flowering_azalea", "large_fern[half=lower]")[z % 4])
    if z % 4 == 3:
        d.set(89, G + 1, z, "large_fern[half=upper]")
    if z != 50:
        d.set(88, G, z, "glass_pane")
        d.set(88, G + 1, z, "glass_pane")


def bed_of(x1, z1, x2, z2, crop):
    """A vegetable bed with a border of seats or planks."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                d.set(x, G, z, "wood_slab[type=bottom]")
            else:
                d.set(x, FIELD, z, "farmland[moisture=7]")
                d.set(x, G, z, crop(x, z))


bed_of(69, 34, 75, 40, lambda x, z: "wheat[age=7]" if (x + z) % 7 else "wheat[age=5]")
bed_of(69, 42, 75, 46, lambda x, z: "carrots[age=7]" if z % 2 else "potatoes[age=7]")
bed_of(69, 54, 75, 58, lambda x, z: "beetroots[age=3]" if x % 2 else "carrots[age=5]")
bed_of(69, 60, 75, 66, lambda x, z: "pumpkin" if (x * 3 + z * 5) % 7 == 0 else "pumpkin_stem[age=7]")
bed_of(77, 34, 84, 41, lambda x, z: "melon" if (x * 5 + z * 3) % 8 == 0 else "melon_stem[age=7]")
bed_of(77, 59, 84, 66, lambda x, z: "wheat[age=7]" if (x * z) % 9 else "short_grass")
for x, z in ((72, 50), (80, 45)):                                  # Scarecrows in the colours of the club
    d.set(x, G, z, "wood_fence")
    d.set(x, G + 1, z, "cyan_wool" if x == 72 else "orange_wool")
    d.set(x, G + 2, z, "carved_pumpkin[facing=west]")
    d.set(x, G + 1, z - 1, "wood_fence")
    d.set(x, G + 1, z + 1, "wood_fence")
for x in range(78, 82):                                            # A tank for rain, and the pipe that fills it from the roof
    for z in range(52, 56):
        edge = x in (78, 81) or z in (52, 55)
        d.box(x, G, z, x, G + 1, z, "wood" if edge else "water")
        if (x in (78, 81)) and (z in (52, 55)):
            d.box(x, G, z, x, G + 2, z, log("wood_beam"))
d.set(77, G, 53, stairs("wood", "east"))


def tent(x, z, length, colour, second, along="x"):
    """A tent of two slopes of cloth, five wide, open at both ends, with bedding."""
    for i in range(length):
        for c, h, side in ((0, 0, "south"), (1, 1, "south"), (3, 1, "north"), (4, 0, "north")):
            block = stairs((colour if i % 3 else second) + "_wool", side if along == "x" else {"south": "east", "north": "west"}[side])
            at = (x + i, z + c) if along == "x" else (x + c, z + i)
            d.set(at[0], G + h, at[1], block)
            if h == 1:
                under = (at[0], at[1])
        at = (x + i, z + 2) if along == "x" else (x + 2, z + i)
        d.set(at[0], G + 2, at[1], slab((second if i % 3 else colour) + "_wool"))
        for c in (1, 2, 3):
            at = (x + i, z + c) if along == "x" else (x + c, z + i)
            d.set(at[0], FIELD, at[1], "coarse_dirt" if (i + c) % 4 else "podzol")
    if along == "x":
        d.set(x + 1, G, z + 2, colour + "_carpet")
        d.set(x + 2, G, z + 2, "white_carpet")
    else:
        d.set(x + 2, G, z + 1, colour + "_carpet")
        d.set(x + 2, G, z + 2, "white_carpet")


tent(36, 33, 6, "cyan", "white")
tent(44, 34, 5, "white", "light_blue")
tent(36, 40, 5, "orange", "white", "z")
tent(36, 61, 6, "yellow", "white")
tent(45, 62, 7, "cyan", "light_blue")
tent(43, 41, 6, "red", "white", "z")
tent(36, 54, 5, "light_blue", "white", "z")
# The village square, with its hearth, its table and its school
for x in range(43, 52):
    for z in range(50, 60):
        if math.hypot(x - 46.5, z - 55) < 4.4:
            d.set(x, FIELD, z, "coarse_dirt" if (x * 3 + z) % 5 else "gravel")
for x, z in ((46, 55), (47, 55), (46, 56), (47, 56)):
    d.set(x, G, z, "campfire[lit=false]")
    d.set(x, FIELD, z, "cobblestone")
for x, z, side in ((46, 52, "south"), (47, 52, "south"), (43, 55, "east"), (43, 56, "east"), (50, 55, "west"), (50, 56, "west"), (46, 59, "north"), (47, 59, "north")):
    seat_at(x, G, z, side, "cyan_concrete")
d.box(44, G, 52, 44, G + 2, 52, "wood_fence")
d.set(44, G + 3, 52, "bell[attachment=floor,facing=east]")
d.box(51, G, 33, 51, G + 2, 33, "wood_fence")                      # A washing line
d.box(57, G, 33, 57, G + 2, 33, "wood_fence")
for x in range(52, 57):
    d.set(x, G + 2, 33, "iron_chain[axis=x]")
    if x != 54:
        d.set(x, G + 1, 33, ("white", "yellow", "cyan", "light_gray", "red")[x - 52] + "_wall_banner[facing=south]")

# Two rows of dugouts, in which the oldest people lived
for x0 in (46, 66):
    for x in range(x0, x0 + 9):
        d.set(x, G, 72, stairs("cyan_wool" if x0 < 60 else "orange_wool", "south"))
        d.set(x, G + 2, 72, "light_blue_stained_glass")
        d.set(x, G + 2, 71, "light_blue_stained_glass")
    for x in (x0 - 1, x0 + 9):
        d.box(x, G, 71, x, G + 2, 72, "white_concrete")
        d.box(x, G, 71, x, G + 1, 71, "glass_pane")
d.set(48, G, 71, "red_carpet")
d.set(49, G, 71, "white_carpet")
d.set(52, G, 71, "barrel[facing=up]")
d.set(68, G, 71, "white_carpet")
for x in range(34, 87):                                            # Boards round the pitch, some taken for firewood
    colours = [TEAL, "yellow_concrete", WHITE, "red_concrete", "blue_concrete", ORANGE, "lime_concrete"]
    if (x // 6 * 5) % 9 not in (2,):
        d.set(x, G, 28, colours[x // 6 % 7])
for z in list(range(32, 41)) + list(range(60, 69)):
    d.set(92, G, z, colours[z // 5 % 7])
for x, z in ((33, 33), (87, 33), (33, 67), (87, 67)):
    d.box(x, G, z, x, G + 1, z, "wood_fence")
    d.set(x, G + 2, z, "orange_carpet")
# Steps from the grass to the stands
for s in BOWL:
    if s.ring == 4 and (s.side in ("N", "S") and s.x in (42, 43, 77, 78) or s.side == "E" and s.z in (39, 61)):
        d.box(s.x, FIELD, s.z, s.x, 0, s.z, "air")
        d.set(s.x, FIELD, s.z, "foundation")
        d.set(s.x, FIELD + 1, s.z, "foundation")
        d.set(s.x, FIELD + 2, s.z, stairs("trim", s.out))
        x, z = s.x + SIDES[s.away][0], s.z + SIDES[s.away][1]
        d.set(x, FIELD + 1, z, stairs("trim", s.out))
for x, z in ((40, 30), (41, 30)):
    d.set(x, G, z, "hay_block[axis=x]")

# ------------------------------------------------------------------------------------------------ Kiosks and rooms round the ring

ROOMS = {
    ("SW", 6): "grill", ("SW", 4): "toilet", ("SW", 2): "scarves", ("SW", 0): "drinks",
    ("SE", 6): "drinks", ("SE", 4): "toilet", ("SE", 2): "sweets", ("SE", 0): "lost",
    ("NE", 6): "grill", ("NE", 4): "toilet", ("NE", 2): "aid", ("NE", 0): "bets",
    ("W", 1): "lost", ("NW", 6): "mower", ("NW", 4): "ground", ("NW", 2): "toilet", ("NW", 0): "cell",
}
SIGN = {"grill": "red_concrete", "drinks": "yellow_concrete", "scarves": TEAL, "sweets": "pink_concrete", "lost": "gray_concrete", "aid": "green_concrete",
        "bets": "lime_concrete", "toilet": "blue_concrete", "mower": "green_concrete", "ground": "green_concrete", "cell": "black_concrete"}
BACK = {
    "grill": ["smoker[facing={f},lit=false]", "barrel[facing=up]", "furnace[facing={f},lit=false]"],
    "drinks": ["barrel[facing={f}]", "barrel[facing=up]", "yellow_shulker_box[facing=up]"],
    "scarves": ["cyan_wool", "white_wool", "light_blue_wool", "orange_wool"],
    "sweets": ["pink_wool", "yellow_wool", "white_wool", "barrel[facing={f}]"],
    "lost": ["barrel[facing={f}]", "brown_shulker_box[facing=up]", "chiseled_bookshelf[facing={f}]", "red_shulker_box[facing=up]"],
    "aid": ["white_concrete", "white_shulker_box[facing=up]", "barrel[facing={f}]"],
    "bets": ["chiseled_bookshelf[facing={f}]", "bookshelf", "barrel[facing={f}]"],
    "ground": ["barrel[facing={f}]", "crafting_table", "moss_block", "white_wool"],
}
FLOOR = {"toilet": "light_blue_terracotta", "aid": "white_concrete", "sweets": "pink_terracotta", "grill": "red_terracotta", "drinks": "yellow_terracotta", "scarves": "cyan_wool",
         "cell": "gray_concrete", "bets": "green_terracotta", "lost": "dark_oak_planks", "mower": "smooth_stone", "ground": "packed_mud"}
CHESTS = {("SW", 6): "kitchen", ("NE", 2): "medical", ("NW", 0): "armory", ("SE", 0): "home", ("NW", 4): "tools", ("SW", 2): "shop"}

for s in RING:
    x, z, r, off = s.x, s.z, s.ring, s.off
    kind = ROOMS.get((s.side, s.bay))
    if not kind or not 17 <= r <= 21 or s.edge < 0.55:
        continue
    f = s.out
    if r == 21:
        d.set(x, 4, z, SIGN[kind])
        if kind in ("toilet", "cell", "mower", "ground"):
            wide = 1.6 if kind == "mower" else 0.6
            if abs(off) < wide:
                d.clear(x, 1, z, x, 3 if kind == "mower" else 2, z)
            if kind == "aid" or kind == "ground" and 1.4 < abs(off) < 2.4:
                d.set(x, 2, z, "glass_pane")
        else:
            d.clear(x, 1, z, x, 3, z)
            if off < 1.3:
                d.set(x, 1, z, stairs("wood", f, top=True) if kind != "aid" else "smooth_quartz")
    else:
        d.set(x, 0, z, FLOOR[kind])
        if r == 18 and kind in BACK:
            if off < 1.5:
                d.set(x, 1, z, BACK[kind][(x * 3 + z * 5) % len(BACK[kind])].format(f=f))
                if (x + z) % 3 or kind in ("scarves", "bets"):
                    d.set(x, 2, z, BACK[kind][(x * 5 + z * 2 + 1) % len(BACK[kind])].format(f=f))
        if r == 17:
            d.box(x, 1, z, x, 4, z, "smooth_quartz" if kind not in ("cell", "mower", "ground", "lost") else "accent")
        if kind == "toilet":
            if r == 18 and abs(off) > 0.9:
                d.set(x, 1, z, stairs("quartz", s.away))
            if r in (18, 19) and abs(off) <= 0.6:
                d.box(x, 1, z, x, 2, z, "light_blue_concrete") if r == 18 else None
            if r == 20 and off > 1.5:
                basin(x, 1, z, s.away)
        if kind == "cell":
            if r == 19:
                d.box(x, 1, z, x, 4, z, "iron_bars") if abs(off) > 0.6 else None
            if r == 18 and off > 1:
                d.set(x, 1, z, "light_gray_carpet")
        if kind == "mower":                                        # A mower the size of a small car
            if r in (18, 19) and abs(off) < 1.6:
                d.set(x, 1, z, "green_concrete" if r == 19 else "black_concrete")
                if r == 18 and abs(off) < 0.6:
                    d.set(x, 2, z, stairs("gray_concrete", s.away))
                if r == 19 and abs(off) < 0.6:
                    d.set(x, 2, z, "lever[face=floor,facing=north,powered=false]")
    chest = CHESTS.get((s.side, s.bay))
    if chest and r == 19 and 1.5 < off < 2.4 and not any(str(d.get(x + a, 1, z + b)).startswith("loot") for a in (-1, 0, 1) for b in (-1, 0, 1)):
        d.loot(x, 1, z, chest, f)

# The green cross over the first-aid room
x, z = cell("NE", 2, 21, 0)

# East: behind the end stand, the men who kept order below, and the men who kept the lights above
for x in range(107, 111):
    for z in range(43, 58):
        if Spot(x, z).ring in (17, 18, 19, 20):
            d.set(x, 0, z, "gray_concrete")
d.clear(111, 1, 56, 111, 2, 56)
d.clear(111, 1, 44, 111, 2, 44)
counter(108, 47, 108, 53, 1, "west", "polished_blackstone")
for z in (48, 50, 52):
    d.set(108, 2, z, "black_stained_glass_pane[east=false,north=true,south=true,west=false]")
    seat_at(109, 1, z, "west", "gray_concrete")
d.loot(110, 1, 46, "armory", "west")
mixed(110, 1, 54, 110, 2, 54, ["barrel[facing=west]"])
d.box(107, 5, 43, 110, 5, 57, "light_blue_wool")                   # The control room, looking down on everything
counter(107, 46, 107, 54, 6, "west", "quartz")
for z in range(46, 55):
    if z % 3:
        d.set(107, 7, z, ("black_stained_glass_pane[east=false,north=true,south=true,west=false]", "daylight_detector[inverted=false,power=0]")[z % 3 - 1])
for z in (47, 50, 53):
    seat_at(108, 6, z, "west", "gray_wool")
for z in (45, 46, 54, 55):
    d.box(110, 6, z, 110, 7, z, "note_block[instrument=harp,note=0,powered=false]" if z % 2 else "observer[facing=west,powered=false]")
d.loot(110, 6, 47, "office", "west")

# ---- The middle floor in the corners

for s in RING:
    x, z, r, off = s.x, s.z, s.ring, s.off
    if not 17 <= r <= 20 or s.side not in ("SW", "SE", "NE", "NW"):
        continue
    if s.side == "SW":                                             # The supporters' pub
        d.set(x, 5, z, "red_wool" if r in (17, 18) else "dark_oak_planks")
        if s.bay in (2, 3, 4):
            if r == 19 and not (s.bay == 4 and off > 1.4):
                d.set(x, 6, z, stairs("dark_oak", s.away, top=True))
                if (x * 3 + z) % 4 == 0:
                    candles(x, 7, z, "red", 1)
            if r == 20:
                d.set(x, 5, z, "dark_oak_planks")
        elif r == 17 and abs(off) < 1.6 and s.bay in (1, 5):
            d.set(x, 6, z, stairs("crimson", s.away))
        elif r == 18 and abs(off) < 0.6 and s.bay in (1, 5):
            table(x, 6, z, "red_carpet")
    if s.side == "SE":                                             # The wall of fame: one pillar for each great player
        d.set(x, 5, z, "white_concrete" if (x + z) % 2 else "yellow_terracotta")
        if r == 19 and abs(off) < 0.6:
            d.set(x, 6, z, "smooth_quartz")
            d.set(x, 7, z, ("player_head[rotation={}]", "decorated_pot", "waxed_copper_block", "gold_block")[1 + s.bay % 3].format(0, f=s.away))
    if s.side == "NE":                                             # A school, for as long as there were children
        d.set(x, 5, z, ("lime_wool", "yellow_wool", "white_wool")[(x // 3 + z // 3) % 3])
        if r == 18 and s.bay in (2, 3, 4) and abs(off) in (0,) or r == 18 and s.bay in (2, 3, 4) and 0.9 < abs(off) < 1.7:
            seat_at(x, 6, z, s.away, "birch")
        if r == 20 and s.bay in (1, 5) and abs(off) < 1.5:
            d.set(x, 6, z, "bookshelf")
    if s.side == "NW":                                             # The guests' corner: long tables, plain floor
        d.set(x, 5, z, "gray_concrete")
        if r == 18 and s.bay in (1, 3, 5) and abs(off) < 2:
            d.set(x, 6, z, "spruce_slab[type=top]")
        if r == 19 and s.bay in (1, 3, 5) and abs(off) < 1.6:
            seat_at(x, 6, z, s.away, "spruce")

for side, bay, table_, y in (("NE", 1, "books", 6), ("SW", 0, "kitchen", 6), ("SE", 0, "treasure", 6)):
    x, z = cell(side, bay, 20, 1.4)
    s = Spot(x, z)
    d.loot(x, y, z, table_, s.away)
for r in (17, 18):                                                 # The blackboard between the windows
    x, z = cell("NE", 3, 16, 0)
for off in (-1, 0, 1):
    x, z = cell("NE", 3, 20, off)
    d.set(x, 6, z, "spruce_slab[type=top]")
    if off:
        d.set(x, 7, z, "white_candle[candles=2,lit=false]" if off > 0 else "flower_pot")

# ---- The arcade and the upper gallery: benches, bins, and beds of people who had nowhere else

for s in RING:
    x, z, r, off = s.x, s.z, s.ring, s.off
    if MAIN(s) or s.side == "S":
        continue
    if r == 25 and s.edge < 0.55 and d.get(x, 1, z) is None and s.side != "W":
        d.set(x, 1, z, ("composter", "wood_fence", "barrel[facing=up]")[(s.bay + len(s.side)) % 3])
        d.set(x, 9, z, LAMP)
    if s.side == "NE" and r == 23 and s.bay in (1, 3, 4, 6) and 0.9 < abs(off) < 1.6 and d.get(x, 1, z) is None:
        d.set(x, 1, z, ("red", "blue", "green", "brown", "purple", "gray")[(x + z) % 6] + "_carpet")
    if s.side == "NE" and r == 24 and s.bay in (1, 3, 4, 6) and 0.9 < abs(off) < 1.6 and d.get(x, 1, z) is None:
        d.set(x, 1, z, "white_carpet")
for s in RING:
    x, z, r, off = s.x, s.z, s.ring, s.off
    if s.side == "N":
        continue
    way = s.bay in HIGH_WAYS.get(s.side, ())
    if r == 19 and d.get(x, 10, z) in ("paving", "paving_2") and d.get(x, 11, z) is None and not way:
        d.box(x, 11, z, x, 12, z, CLUB[s.side])
    if r == 20 and d.get(x, 11, z) is None and not way and abs(off) < 1.6 and d.get(x, 10, z) in ("paving", "paving_2"):
        if s.bay % 3 == 0:
            d.set(x, 11, z, stairs("wood", s.away))
        elif s.bay % 3 == 1 and s.side in ("SW", "SE", "S"):
            d.set(x, 11, z, "barrel[facing=up]" if abs(off) > 0.6 else "smoker[facing=" + s.out + ",lit=false]")
    if r == 25 and s.edge < 0.55 and d.get(x, 11, z) is None:
        d.set(x, 14, z, LAMP)

# ------------------------------------------------------------------------------------------------ The grounds

for x in range(0, 120):                                            # Paving in rings, following the bowl
    for z in range(0, 120):
        s = Spot(x, z)
        if s.ring > 26 and d.get(x, 0, z) == "paving" and not s.gate:
            if s.ring in (30, 36, 42) or s.ring > 30 and s.edge < 0.3:
                d.set(x, 0, z, "paving_2")
            elif s.ring >= 34 and s.side != "S" and z < 98:
                d.set(x, 0, z, "grass")
for x in range(8, 112):                                            # The street front
    if abs(x - CX) > 14 and x % 14 < 12:
        for z in range(106, 110):
            d.set(x, 0, z, "grass")
d.box(48, 0, 103, 72, 0, 119, "paving")
for x in range(48, 73):
    for z in range(103, 120):
        if x in (52, 68) or z in (105,) and 52 < x < 68:
            d.set(x, 0, z, "paving_2")


for x in range(52, 69):                                            # A football laid in stone before the doors
    for z in range(104, 119):
        far = math.hypot(x - 60, z - 111)
        turn = math.degrees(math.atan2(z - 111, x - 60)) % 72
        if far <= 6.6:
            d.set(x, 0, z, "foundation" if far > 5.6 else "polished_blackstone" if far < 2.3 or far > 4 and abs(turn - 54) < 17 else "polished_andesite" if abs(turn - 54) < 9 else "smooth_quartz")


def tree(x, z, height=5, radius=2.4):
    d.set(x, 0, z, "grass")
    d.tree(x, 1, z, height, radius)


for x, z in ((12, 107), (36, 105), (89, 108), (103, 107), (5, 101), (4, 90), (115, 101), (115, 91), (4, 4), (9, 7), (4, 11), (12, 2), (116, 3), (110, 4), (116, 11)):
    tree(x, z, 5 + (x + z) % 3, 2.2 + (x * z) % 3 * 0.3)
for x in range(8, 112):
    if abs(x - CX) > 14 and x % 14 < 12 and d.get(x, 1, 109) is None and x % 14 not in (0, 11):
        d.set(x, 1, 109, "wood_leaves[persistent=true]")
    if abs(x - CX) > 14 and x % 14 in (4, 5, 6, 7):
        d.set(x, 1, 105, stairs("wood", "south"))
    if abs(x - CX) > 14 and x % 14 < 12 and d.get(x, 1, 107) is None and (x * 7) % 5 == 0:
        d.set(x, 1, 107, ("white_tulip", "cornflower", "azure_bluet")[x % 3])

# The heron that stands on a ball, on its island in the forecourt
HX0, HZ0 = 25, 111
for x in range(19, 32):
    for z in range(105, 118):
        far = math.hypot(x - HX0, z - HZ0)
        if far <= 5.4:
            if far > 4.3:
                d.set(x, 0, z, "foundation")
                d.set(x, 1, z, slab("trim"))
            elif far > 1.6:
                d.set(x, 0, z, "water")
                d.set(x, -1, z, "prismarine")
            else:
                d.box(x, 0, z, x, 1, z, "foundation")
                d.set(x, 2, z, "trim")
for x, z in ((22, 109), (27, 114), (28, 109)):
    d.set(x, 1, z, "lily_pad")


BRONZE, DARK = "waxed_oxidized_copper", "waxed_oxidized_cut_copper"


def heron_statue(cx, cy, cz):
    """One leg on a ball, the other drawn up, looking west along the street. cy is the middle of the ball."""
    for x in range(cx - 8, cx + 9):
        for y in range(cy - 2, cy + 20):
            for z in range(cz - 3, cz + 4):
                a, b, c = x - cx, y - cy, z - cz
                if math.sqrt(a * a + b * b + c * c) <= 2.3:
                    d.set(x, y, z, "waxed_weathered_copper" if (a + b * 2 + c) % 5 == 0 else "waxed_copper_block")
                along, up = (a - 0.6) * 0.86 - (b - 10) * 0.5, (b - 10) * 0.86 + (a - 0.6) * 0.5
                wide = 1.75 if along < 3 else 1.1
                if (along / 4.7) ** 2 + (up / 2.1) ** 2 + (c / wide) ** 2 <= 1:
                    d.set(x, y, z, DARK if abs(c) >= 1 and up < 0.9 else BRONZE)
    d.box(cx, cy + 3, cz, cx, cy + 8, cz, DARK)
    d.set(cx - 1, cy + 7, cz + 1, DARK)
    d.set(cx - 2, cy + 6, cz + 1, DARK)
    d.set(cx - 1, cy + 5, cz + 1, DARK)
    d.set(cx, cy + 5, cz + 1, DARK)
    for a, b in ((-4, 12), (-5, 13), (-5, 14), (-4, 14), (-4, 15), (-3, 15), (-3, 16), (-4, 17), (-4, 16), (-4, 18), (-5, 18), (-5, 17)):
        d.set(cx + a, cy + b, cz, BRONZE)
    d.set(cx - 5, cy + 18, cz, "black_concrete")
    d.set(cx - 5, cy + 19, cz, stairs(DARK, "west"))
    d.set(cx - 4, cy + 19, cz, BRONZE)
    d.set(cx - 3, cy + 19, cz, slab(DARK))
    d.set(cx - 2, cy + 18, cz, slab(DARK, top=True))
    d.set(cx - 3, cy + 18, cz, BRONZE)
    d.box(cx - 8, cy + 17, cz, cx - 6, cy + 17, cz, "waxed_cut_copper")
    d.set(cx - 9, cy + 17, cz, slab("waxed_cut_copper"))
    d.set(cx - 6, cy + 18, cz, stairs("waxed_cut_copper", "east"))


heron_statue(HX0, 5, HZ0)


def pavilion(x0, z0, inside_):
    """A ticket house with a steep cap and a window on three sides."""
    d.box(x0, 0, z0, x0 + 6, 0, z0 + 6, "foundation")
    for x in range(x0, x0 + 7):
        for z in range(z0, z0 + 7):
            edge = x in (x0, x0 + 6) or z in (z0, z0 + 6)
            corner = x in (x0, x0 + 6) and z in (z0, z0 + 6)
            if edge:
                d.box(x, 1, z, x, 5, z, "accent" if corner else "wall")
                d.set(x, 5, z, "trim")
            else:
                d.set(x, 0, z, "cyan_terracotta" if (x + z) % 2 else "white_terracotta")
    for k in (2, 3, 4):
        for x, z in ((x0 + k, z0), (x0 + k, z0 + 6), (x0, z0 + k), (x0 + 6, z0 + k)):
            d.box(x, 2, z, x, 3, z, "iron_bars" if k != 3 else "glass_pane")
    for k in range(1, 6):
        d.set(x0 + k, 4, z0 + 7, stairs(("white" if k % 2 else "cyan") + "_wool", "north"))
        d.set(x0 + k, 1, z0 + 5, stairs("wood", "south", top=True))
    d.clear(x0 + 3, 1, z0, x0 + 3, 2, z0)
    d.door(x0 + 3, 1, z0, "south")
    d.set(x0 + 3, 3, z0, "trim")
    top = d.hip_roof(x0 - 1, z0 - 1, x0 + 7, z0 + 7, 6)
    d.box(x0 + 3, top + 1, z0 + 3, x0 + 3, top + 2, z0 + 3, "trim_wall")
    seat_at(x0 + 2, 1, z0 + 4, "south")
    seat_at(x0 + 4, 1, z0 + 4, "south")
    d.set(x0 + 1, 1, z0 + 1, inside_)
    d.loot(x0 + 5, 1, z0 + 2, "office", "west")


pavilion(36, 110, "bookshelf")
pavilion(78, 110, "barrel[facing=up]")
for x0, step in ((44, 1), (76, -1)):                               # Queue barriers before the doors, with what people left in them
    for i in range(3):
        for z in range(112, 118):
            if (z == 112) != (i % 2 == 0) or 112 < z < 117:
                d.set(x0 + i * 2 * step, 1, z, "iron_bars")
for x, z, block in ((45, 114, "brown_shulker_box[facing=up]"), (47, 116, "red_shulker_box[facing=up]"), (75, 113, "barrel[facing=up]"), (73, 115, "blue_shulker_box[facing=up]"), (49, 118, "white_carpet"), (71, 118, "brown_shulker_box[facing=up]")):
    d.set(x, 1, z, block)


def flagpole(x, z, colour, second):
    d.set(x, 0, z, "foundation")
    d.set(x, 1, z, "trim")
    d.box(x, 2, z, x, 14, z, "wood_fence")
    for i in range(1, 5):
        d.box(x + i, 11 - (i > 2), z, x + i, 13 - (i > 2), z, lambda a, y, c, i=i: (colour if (y + (i > 2)) != 12 else second) + "_wool")


for i, x in enumerate((8, 48, 72, 92, 106)):
    flagpole(x, 118, *((("cyan", "white"), ("white", "cyan"))[i % 2]))
for x in list(range(88, 98, 2)):         # Bicycle racks
    d.box(x, 1, 114, x, 1, 116, "iron_bars")


def van(x, z, colour, dish=False):
    """A van along x, its nose to the east: 7 by 3."""
    for a in range(7):
        for b in range(3):
            side = b in (0, 2)
            d.set(x + a, 1, z + b, "black_concrete" if side and a in (1, 5) else "gray_concrete")
            if a < 6 or True:
                d.set(x + a, 2, z + b, colour if a < 6 else "light_gray_concrete")
            if a < 6:
                d.set(x + a, 3, z + b, "black_stained_glass" if a == 5 or (side and a == 4) else colour)
    d.set(x + 6, 3, z + 1, None)
    for b in (0, 2):
        d.set(x + 6, 2, z + b, "yellow_stained_glass")
    for a in range(1, 4):
        d.set(x + a, 2, z + 1, None)
        d.set(x + a, 3, z + 1, None)
        d.set(x + a, 4, z + 1, None)
    if dish:
        d.box(x + 1, 4, z + 1, x + 1, 5, z + 1, "wood_fence")
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                d.set(x + 1 + a, 6 + (1 if a or b else 0), z + 1 + b, "white_concrete" if not (a or b) else slab("white_concrete"))


van(99, 113, "white_concrete", dish=True)
van(100, 100, "orange_concrete")                                   # A food van
for x in (101, 102, 103):
    d.set(x, 3, 102, "air")
    d.set(x, 3, 103, stairs("orange_wool", "north"))
    d.set(x, 2, 102, "wood_slab[type=top]")
for x in (98, 104):
    table(x, 1, 105, "white_carpet")

# ---- The rooms at the tops of the towers

def lookout(x0, z0, inward, kind):
    """Furnishes the room 36 layers up. a counts from the side of the arch, as in tower()."""
    def put(a, y, b, block):
        d.set(x0 + 8 - a if inward == "east" else x0 + a, TOP + y, z0 + b, block)
    away = opposite(inward)
    def chest(a, b, table_):
        d.loot(x0 + 8 - a if inward == "east" else x0 + a, TOP + 1, z0 + b, table_, "south")
    if kind == "watch":                                            # Someone kept watch over the roads, and counted days on the wall
        d.bed(x0 + 8 - 6 if inward == "east" else x0 + 6, TOP + 1, z0 + 2, "north", "cyan")
        put(3, 1, 1, "barrel[facing=up]")
        put(3, 2, 1, "candle[candles=3,lit=false]")
        chest(4, 1, "treasure")
        put(7, 1, 4, "wood_fence")
        put(7, 2, 4, f"lightning_rod[facing={away}]")
        put(1, 1, 1, "smoker[facing=south,lit=false]")
    elif kind == "wind":                                           # The balloonists' weather station
        put(3, 1, 1, "cartography_table")
        put(4, 1, 1, "lectern[facing=south,has_book=false,powered=false]")
        put(5, 1, 1, "bookshelf")
        put(1, 1, 1, "barrel[facing=up]")
        put(1, 2, 1, "brown_candle[candles=2,lit=false]")
        chest(6, 1, "books")
        put(7, 1, 4, "wood_fence")
        put(7, 2, 4, "white_wool")
        put(7, 3, 4, "orange_wool")
    else:                                                          # The riggers' store of rope and lamps
        for a, block in ((2, "barrel[facing=south]"), (3, "redstone_lamp"), (4, "redstone_lamp"), (5, "brown_wool")):
            put(a, 1, 1, block)
        put(2, 2, 1, "barrel[facing=south]")
        chest(6, 1, "tools")
        put(1, 1, 1, "anvil[facing=east]")


lookout(1, 34, "east", "watch")
lookout(1, 58, "east", "wind")
lookout(111, 46, "west", "rigger")
d.loot(52, 27, 85, "office", "north")
for side, bay, table_ in (("NE", 5, "home"), ("SE", 3, "shop"), ("SW", 3, "kitchen"), ("NW", 3, "home"), ("SE", 5, "shop")):
    for x, z in {cell(side, bay, 20, 0.0)}:                        # Things kept in the upper gallery
        s = Spot(x, z)
        d.loot(x, 11, z, table_, s.out)
d.loot(62, 11, 5, "warehouse", "south")
d.save()
