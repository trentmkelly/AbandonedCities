"""A hangar for ships of the air: two ribbed shells that lean together and leave a slot in the shape of a hull open to
the sky. Doors like wings stand open to the south, and the ships wait on their cradles or hang from the ribs."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
import sculpt
from kit import Design, SIDES, stairs, slab, log

d = Design("airship_hangar", "Airship hangar", world="deep", type="outer", size=35)
MID = 17.5
NORTH, FRONT = 1, 26          # where the building starts, and the plane of its mouth
RIBS = (5, 10, 15, 20)
COPPER, CUT, GRATE = "waxed_copper_block", "waxed_cut_copper", "waxed_copper_grate"
DARK = "dark_prismarine"
HULL, GLOW, PANE = "smooth_quartz", "sea_lantern", "light_blue_stained_glass"


def solid(x, y, z):
    return d.get(x, y, z) not in (None, "water", "air")


# ---- The shells. All shapes are numpy fields in blocks, where block x fills x to x + 1

def bulge(z):
    """How far the building has swollen to its full size: nothing at the north tip, everything from the middle on."""
    return np.where(z >= 15.5, 1 - 0.05 * ((z - 15.5) / 10) ** 2, np.sqrt(np.maximum(1e-4, 1 - ((15.5 - z) / 15.4) ** 2)))


def body(off=0.0):
    def field(x, y, z):
        w = np.maximum(16.4 * bulge(z) + off, 0.3)
        h = np.maximum(25.5 * bulge(z) ** 0.8 + off, 0.3)
        k = (np.abs((x - MID) / w) ** 2.3 + np.maximum((y - 1) / h, 0) ** 2.3) ** (1 / 2.3) - 1
        return np.maximum(np.maximum(k * np.minimum(w, h), z - FRONT), NORTH - off - z)
    return field


def slot(off=0.0):
    """The launching slot: a hull seen from below."""
    def field(x, y, z):
        t = np.clip(np.abs((z - 14.5) / (10.0 + off)), 0, 1)
        return np.maximum(np.abs(x - MID) - (4.6 + off) * (1 - t ** 2.2) ** 0.8, 13 - y)
    return field


def at_block(field, x, y, z):
    return float(field(np.float64(x + 0.5), np.float64(y + 0.5), np.float64(z + 0.5)))


OUTER, INNER = body(), body(-2.0)
for x in range(35):
    for z in range(35):
        for y in range(1, 30):
            if at_block(OUTER, x, y, z) <= 0 < at_block(INNER, x, y, z) and at_block(slot(), x, y, z) > 0:
                rim = at_block(slot(1.1), x, y, z) <= 0
                d.set(x, y, z, COPPER if rim else DARK if at_block(body(-0.95), x, y, z) <= 0 else "wall")

# Ribs outside, which run on past the slot and end as horns
for z in RIBS + (FRONT - 1,):
    part = sculpt.both(sculpt.minus(body(1.1), body(-1.0), slot(1.0)), lambda x, y, z, a=z: np.abs(z - a - 0.5) - 0.5)
    sculpt.carve(d, [(part, "trim")], 1, 30, only_full=() if z < 24 else ("trim",))
for z, tall in zip(RIBS, (5, 7, 8, 7)):
    for side in (-1, 1):
        foot = float(4.6 * (1 - abs((z + 0.5 - 14.5) / 10) ** 2.2) ** 0.8) + 1.6
        top = max(y for y in range(35) if solid(math.floor(MID + side * (foot + 0.6)), y, z)) + 1
        x = MID + side * (foot + 0.4)
        horn = sculpt.curve([(x + side * 3.5, top - 2.5, z + 0.5), (x + side * 0.6, top + 0.3, z + 0.5), (x - side * 0.6, top + tall * 0.5, z + 0.5), (x + side * 1.2, top + tall, z + 0.5)],
                            [1.0, 1.1, 0.9, 0.4])
        sculpt.carve(d, [(sculpt.both(horn, lambda x, y, z, a=z: np.abs(z - a - 0.5) - 0.5), "trim")], top - 4, 36, keep=True)

# Tall windows between the ribs, like gills
for a, b in zip(RIBS, RIBS[1:] + (FRONT - 1,)):
    mid = (a + b + 1) / 2
    for y in range(5, 15):
        for z in range(a + 1, b):
            if ((y - 9.5) / 5) ** 2 + ((z + 0.5 - mid) / 1.7) ** 2 <= 1:
                for x in range(35):
                    if at_block(OUTER, x, y, z) <= 0 < at_block(INNER, x, y, z):
                        inner = at_block(body(-1.0), x, y, z) <= 0
                        d.clear(x, y, z, x, y, z)
                        if inner:
                            d.set(x, y, z, PANE)

# The doors: each is half of the mouth, swung out, so that it is tallest at the street
for side in (-1, 1):
    for z in range(FRONT, 35):
        t = (z - FRONT) / 8
        x = round(MID + side * (12.4 + 2.4 * math.sin(t * 1.9)) - 0.5)
        tall = 5.5 + 13 * math.sin(t * math.pi / 2)
        for y in range(1, math.floor(tall) + 1):
            eye = math.hypot(z - 31, y - 10)
            if eye > 1.5:
                d.set(x, y, z, COPPER if eye <= 2.4 else DARK)
                d.set(x + side, y, z, COPPER if eye <= 2.4 else "wall")
        d.set(x + side, math.floor(tall) + 1, z, stairs("trim", "south") if z < 32 else "trim_slab")
        d.set(x, math.floor(tall) + 1, z, stairs("trim", "south") if z < 32 else "trim_slab")
    x = round(MID + side * (12.4 + 2.4 * math.sin(1.9)) - 0.5)
    for y in range(1, 19):
        d.set(x, y, 34, GLOW if 2 < y < 17 else COPPER)


# No lining shows outside and no skin inside; copper ribs carry the roof within
for x in range(1, 34):
    for z in range(1, FRONT - 1):
        for y in range(1, 30):
            beside = [(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)]
            if d.get(x, y, z) == DARK and any(not solid(*at) and at_block(OUTER, *at) > 0 for at in beside):
                d.set(x, y, z, "wall")
for x in range(1, 34):
    for z in range(2, FRONT - 1):
        for y in range(1, 30):
            beside = [(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)]
            if not solid(x, y, z) and at_block(INNER, x, y, z) <= 0 and at_block(slot(1.1), x, y, z) > 0:
                near = [str(d.get(*at)) for at in beside]
                if any(b.startswith(("wall", "trim")) for b in near):
                    d.set(x, y, z, "lining")
for at, block in list(d.blocks.items()):
    if block == "lining":
        d.set(*at, DARK)
for z in RIBS:
    for x in range(1, 34):
        for y in range(1, 30):
            if d.get(x, y, z) == DARK and any(not solid(*at) and at_block(INNER, *at) <= 0 for at in ((x + 1, y, z), (x - 1, y, z), (x, y - 1, z))):
                d.set(x, y, z, CUT)
# An eye in the north wall
for x in range(13, 22):
    for y in range(9, 18):
        r = math.hypot(x - 17, y - 13)
        for z in range(0, 5):
            if solid(x, y, z) and r <= 3.2 and not d.get(x, y, z) == CUT:
                d.set(x, y, z, COPPER if r > 2.3 else "purple_stained_glass" if r > 1.2 else "magenta_stained_glass")


# ---- Floor

for x in range(35):
    for z in range(35):
        inside = at_block(OUTER, x, 1, z) <= 0 and z < FRONT
        d.set(x, 0, z, "paving_2" if inside else "paving")
        if inside:
            t = ((x - 17) / 6.5) ** 2 + ((z - 15) / 11.5) ** 2
            d.set(x, 0, z, DARK if t <= 0.72 else COPPER if t <= 1 else "paving_2")
for z in range(3, 35):
    if z % 3 != 2:
        d.set(17, 0, z, GLOW)
for z in range(FRONT, 35, 2):
    for x in (9, 25):
        d.set(x, 0, z, GLOW)


# ---- Ships

def ship(x0, y0, z0, half, wide, deep, high, rise, off=0.0):
    """A boat, but decked over. It lies along z; `half` is half its length and both ends curl up by `rise`."""
    def field(x, y, z):
        t = np.clip(np.abs((z - z0) / (half + off)), 0, 1)
        full = np.maximum((1 - t ** 2.3) ** 0.75, 1e-3)
        w = np.maximum(wide * full + off, 0.05)
        v = y - y0 - rise * t ** 2.6
        h = np.where(v < 0, np.maximum(deep * full ** 0.8 + off, 0.05), np.maximum(high * full ** 0.7 + off, 0.05))
        k = (np.abs((x - x0) / w) ** 2.2 + np.abs(v / h) ** 2.2) ** (1 / 2.2) - 1
        return np.maximum(k * np.minimum(w, h), np.abs(z - z0) - half - off)
    return field


def build(x0, y0, z0, half, wide, deep, high, rise, wall=1.0):
    """Carves a hull, hollows it out and draws what they all have in common. Returns its blocks and the space inside."""
    size = (x0, y0, z0, half, wide, deep, high, rise)
    before = dict(d.blocks)
    sculpt.carve(d, [(ship(*size), HULL)], 1, 24, bias=0.45)
    hull = {at for at, block in d.blocks.items() if before.get(at) != block}
    room = {(x, y, z) for x, y, z in hull if at_block(ship(*size, -wall), x, y, z) <= 0
            and all(at in hull for at in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)))}
    for at in room:
        d.clear(*at, *at)
    hull -= room
    # Seams that shine
    for z in range(35):
        for side in (-1, 1):
            t = min(1, abs(z + 0.5 - z0) / half)
            row = math.floor(y0 - 0.6 * deep * (1 - t ** 2) + rise * t ** 2.6)
            line = [x for x, y, zz in hull if zz == z and y == row and (x + 0.5 - x0) * side >= 0]
            if line and t < 0.82:
                d.set(max(line, key=lambda x: x * side), row, z, GLOW)
    # The tubes at both ends
    for way, side in (("north", -1), ("south", 1)):
        end = max((z * side for x, y, z in hull if x == math.floor(x0)))* side
        y = max(y for x, y, z in hull if z == end and x == math.floor(x0))
        d.set(math.floor(x0), y, end, GRATE)
        d.set(math.floor(x0), y, end + side, f"waxed_lightning_rod[facing={way}]")
    return hull, room


def tubes(x0, hull, y, places, ways):
    """Tubes along both flanks, which could swivel; each was left the way it last blew."""
    for z, way in zip(places, ways):
        for side, along in ((-1, "west"), (1, "east")):
            row = [x for x, yy, zz in hull if zz == z and yy == y]
            x = max(row, key=lambda x: (x + 0.5 - x0) * side) + side
            if solid(x, y, z):
                continue
            d.set(x, y, z, COPPER)
            up = {"up": 1, "down": -1}.get(way, 0)
            d.set(x + (0 if up else side), y + up, z, f"waxed_lightning_rod[facing={way if up else along}]")


# The great one, held up under the slot by two pairs of arms
X, Y, Z = 17, 12, 14
hull, room = build(17.5, 12.0, 14.5, 10.4, 3.9, 3.4, 2.6, 3.0)
if "map" in sys.argv:
    for y in range(16, 8, -1):
        print(y, "".join("#" if (17, y, z) in room else "h" if (17, y, z) in hull else "." for z in range(2, 28)), min([x for x, yy, zz in room if yy == y] or [0]), max([x for x, yy, zz in room if yy == y] or [0]))
tubes(17.5, hull, 12, (8, 11, 17, 20), ("up", "down", "side", "up"))
for x, y, z in hull:                         # a floor of lights
    if y == 9 and (x, 10, z) in room:
        d.set(x, y, z, GLOW if x == 17 and z in (11, 17) else COPPER if x == 17 else HULL)
for z in range(7, 23, 3):
    for side in (-1, 1):
        row = [x for x, y, zz in hull if zz == z and y == 13]
        if row:
            d.set(max(row, key=lambda x: x * side), 13, z, PANE)
for x, y, z in hull:                         # what the pilot saw
    if z >= 20 and y in (13, 14) and (x, y, z - 1) in room or z in (21, 22) and y == 15 and abs(x - 17) <= 1:
        d.set(x, y, z, PANE)
# Its heart: a heavy box, open only from below, through the keel
d.box(16, 10, 12, 18, 12, 15, COPPER)
d.box(16, 13, 12, 18, 13, 15, "waxed_chiseled_copper")
d.clear(17, 10, 13, 17, 11, 13)
d.set(17, 11, 14, GRATE)
d.loot(17, 10, 14, "vault", "north")
for x in (16, 18):
    d.set(x, 11, 14, GRATE)
    d.set(x, 13, 12, "gold_block")
    d.set(x, 13, 15, "gold_block")
d.clear(17, 5, 13, 17, 9, 13)
d.set(17, 9, 13, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
# In front the bridge, behind the heart the bunks
for x in (16, 17, 18):
    d.set(x, 11, 19, "waxed_cut_copper_stairs[facing=north]")
d.set(17, 11, 20, "amethyst_block")
d.set(17, 12, 20, "amethyst_cluster[facing=up]")
for x in (15, 19):
    for y in (10, 12):
        d.set(x, y, 10, "quartz_slab[type=bottom]")
        d.set(x, y, 11, "quartz_slab[type=bottom]")
d.loot(17, 11, 8, "armory", "south")
# Ways in: over the deck, and by the bridge on the east flank
for x, y, z in list(d.blocks):
    if 16 <= x <= 18 and z in (17, 18) and 13 <= y <= 16 and (x, y, z) in hull:
        d.clear(x, y, z, x, y, z)
    if x >= 19 and z in (17, 18) and y in (10, 11, 12) and x < 23 and not d.get(x, y, z).startswith("trim"):
        d.clear(x, y, z, x, y, z)
for z in (10, 19):
    for side in (-1, 1):
        arm = sculpt.curve([(17.5 + side * 1.2, 1, z + 0.5), (17.5 + side * 4.6, 3.0, z + 0.5), (17.5 + side * 5.6, 7, z + 0.5), (17.5 + side * 4.6, 10.4, z + 0.5)], [1.3, 1.1, 0.9, 0.5])
        sculpt.carve(d, [(arm, CUT)], 1, 12, keep=True)
    d.box(15, 1, z - 1, 19, 1, z + 1, CUT)
    d.box(17, 2, z, 17, 8, z, COPPER)

# A small one, ready to leave
hull, room = build(8.5, 4.6, 18.5, 6.4, 2.6, 2.3, 1.9, 1.6)
tubes(8.5, hull, 4, (16, 21), ("down", "down"))
d.clear(8, 5, 18, 8, 8, 19)
for z in (16, 21):
    d.box(7, 1, z, 9, 1, z, CUT)

# One that hangs from the roof
hull, room = build(8.5, 11.5, 12.5, 5.6, 2.5, 2.2, 1.8, 1.4)
tubes(8.5, hull, 11, (11, 14), ("up", "up"))
d.clear(8, 12, 12, 8, 15, 13)
for z in (9, 16):
    y = max(y for x, y, zz in hull if zz == z and x == 8) + 1
    while not solid(8, y, z) and y < 30:
        d.set(8, y, z, "waxed_copper_chain[axis=y]")
        y += 1

# And one that was never finished: keel and ribs, with the first plates on
hull, room = build(26.5, 4.6, 18.5, 6.4, 2.6, 2.3, 1.9, 1.6)
for x, y, z in hull:
    if z < 21:
        keel = min(yy for xx, yy, zz in hull if zz == z)
        edge = y == 5 and x in (24, 28)
        if y == keel and x == 26 or edge:
            d.set(x, y, z, CUT)
        elif z % 3 == 1:
            if (x, y) != (26, 6):
                d.set(x, y, z, HULL)
        else:
            d.clear(x, y, z, x, y, z)
for z in (16, 21):
    d.box(25, 1, z, 27, 1, z, DARK)
for z in (14, 19):                                    # staging beside it, and plates still to be fitted
    d.box(30, 1, z, 30, 3, z, "waxed_copper_bars")
d.box(30, 4, 13, 30, 4, 20, slab(CUT))
d.box(22, 1, 22, 23, 1, 23, HULL)
d.set(22, 2, 22, "smooth_quartz_slab[type=bottom]")
d.set(23, 2, 22, "smooth_quartz_slab[type=bottom]")
d.set(23, 1, 21, GRATE)


# ---- The end of the hall: the workshop with its charging stone, and over it the drawing office

def indoors(x, y, z):
    return at_block(INNER, x, y, z) <= 0


for x in range(35):
    for z in range(1, 23):
        if solid(x, 9, z) or not indoors(x, 9, z):
            continue
        if z <= 6 or z == 7 and abs(x - 17) >= 5 or x >= 28 or x >= 27 and z < 9:
            d.set(x, 9, z, "floor")
            edge = z == 6 and abs(x - 17) < 5 or z == 7 and 5 <= abs(x - 17) and x < 27 or x == 28 and 9 <= z <= 22 and z not in (17, 18)
            if edge:
                d.set(x, 9, z, GLOW if (x + z) % 4 == 0 else CUT)
                if abs(x - 17) != 0:
                    d.set(x, 10, z, "waxed_copper_bars")
for x in range(21, 28):                               # the bridge to the great one's hatch
    for z in (17, 18):
        if not solid(x, 9, z):
            d.set(x, 9, z, GRATE if x % 3 else GLOW)
    for z in (16, 19):
        if x > 21 and not solid(x, 10, z):
            d.set(x, 9, z, "waxed_cut_copper_slab[type=top]")
            d.set(x, 10, z, "waxed_copper_bars")
for x in range(35):                                   # brackets under the gallery
    for z in (10, 15, 20):
        for y in (7, 8):
            if x >= 28 + (8 - y) * 2 and indoors(x, y, z) and not solid(x, y, z):
                d.set(x, y, z, stairs(CUT, "east", top=True) if x == 28 + (8 - y) * 2 else CUT)

# A lift: a tube of glass, now simply a way up
for x in range(23, 28):
    for z in range(5, 10):
        r = math.hypot(x - 25, z - 7)
        if r <= 1.5:
            d.clear(x, 1, z, x, 12, z)
            d.set(x, 0, z, GLOW if r < 0.5 else COPPER)
        elif r <= 2.3:
            for y in range(1, 13):
                d.set(x, y, z, COPPER if y in (1, 8, 9, 12) else PANE)
d.clear(24, 1, 9, 25, 3, 9)
d.clear(25, 10, 5, 25, 11, 5)
d.clear(24, 10, 5, 24, 11, 5)

# The charging stone
for y, r in ((1, 1.5), (2, 1.5), (3, 1.0), (4, 1.0), (5, 1.0), (6, 0.5)):
    d.cylinder(17, y, 4, r, y, "amethyst_block" if y > 1 else COPPER)
d.box(17, 2, 4, 17, 5, 4, GLOW)
d.set(17, 7, 4, "amethyst_cluster[facing=up]")
for x, z, way in ((15, 4, "west"), (19, 4, "east"), (17, 6, "south")):
    d.set(x, 2, z, f"amethyst_cluster[facing={way}]")
for x, z in ((12, 5), (13, 5), (21, 5), (22, 5), (10, 7), (10, 8)):
    if not solid(x, 1, z):
        d.set(x, 1, z, "smooth_quartz")
d.set(12, 2, 5, "amethyst_cluster[facing=up]")
d.set(22, 2, 5, "waxed_copper_grate")
d.set(10, 2, 8, "waxed_lightning_rod[facing=south]")
d.loot(21, 1, 4, "workshop", "south")

# The drawing office
for x in (12, 13, 14, 20, 21, 22):
    d.set(x, 10, 5, "smooth_quartz_slab[type=top]")
d.set(13, 11, 5, "waxed_lightning_rod[facing=west]")
d.set(21, 11, 5, "amethyst_cluster[facing=up]")
d.set(13, 10, 6, stairs("trim", "south"))
d.set(21, 10, 6, stairs("trim", "south"))
for x in (15, 19):
    d.box(x, 10, 3, x, 12, 3, "purple_stained_glass")          # what they wrote on: crystal, shelf over shelf
    d.set(x, 11, 3, "amethyst_block")
    d.set(x, 11, 4, "amethyst_cluster[facing=south]")
d.loot(17, 10, 3, "records", "south")
d.set(16, 10, 3, "waxed_copper_bulb[lit=true]")
d.set(18, 10, 3, "waxed_copper_bulb[lit=true]")

d.life(17, 4, 15, "guardian")
d.life(17, 19, 14, "guardian")
d.save()
