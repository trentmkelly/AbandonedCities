"""Docks hollowed out of the rock in the shape of a trident, for craft that moved under water. Something like a ray made of
stone spans the far end and looks down on them through its glass brow: the control room."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
import sculpt
from kit import Design, SIDES, stairs, slab, log

d = Design("undersea_dock", "Undersea dock", world="deep", type="outer", size=35)
MID = 17.5
COPPER, CUT, GRATE, BARS = "waxed_copper_block", "waxed_cut_copper", "waxed_copper_grate", "waxed_copper_bars"
GLOW, DARK, HULL, BACK = "sea_lantern", "dark_prismarine", "smooth_quartz", "waxed_oxidized_cut_copper"
PANE = "light_blue_stained_glass"


def solid(x, y, z):
    return d.get(x, y, z) not in (None, "water", "air")


def at_block(field, x, y, z):
    return float(field(np.float64(x + 0.5), np.float64(y + 0.5), np.float64(z + 0.5)))


def beside(x, y, z):
    return (x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)


# ---- The basin: three berths with pointed ends, joined by a channel along the north

def depth(x, z):
    """How deep the water is here, or None on land."""
    c = x - 17
    if abs(c) <= 3 and 12 <= z <= 32 and abs(c) <= (32.6 - z) * 0.9 + 0.4:
        return 4 if z >= 25 else 8 if z >= 17 else 12
    for side in (-1, 1):
        m = abs(x + 0.5 - (MID + side * 10.5))
        if m < 4.1 and 10 <= z <= 31 and m <= (31.8 - z) * 1.0 + 0.6:
            return 11
    # The channel, bent like the head of a trident
    bend = 7 + (abs(x + 0.5 - MID) / 14.5) ** 2 * 3
    if abs(x + 0.5 - MID) <= 14.5 and bend <= z + 0.5 <= 13.5:
        return 12
    return None


for x in range(35):
    for z in range(35):
        deep = depth(x, z)
        if deep:
            d.dig(x, -deep, z, x, 0, z)
            d.set(x, -deep, z, DARK)
        else:
            d.set(x, 0, z, "paving")

# The hall of the sea gate, in the rock under the north quay
d.dig(9, -11, 1, 25, -3, 6)
for x in range(9, 26):
    for z in range(1, 7):
        d.set(x, -12, z, DARK if (x + z) % 5 else GLOW)
        if (x - 17) ** 2 / 72 + (-3 + 11) ** 2 / 90 > 1:
            d.set(x, -3, z, "accent")
for z in (6, 7):                                       # its mouth towards the channel
    for x in range(8, 27):
        for y in range(-11, -1):
            if z == 6:
                inside = abs(x - 17) <= 5 and ((x - 17) / 5.5) ** 2 + ((y + 11) / 7.5) ** 2 <= 1
                d.set(x, y, z, "water" if inside else "trim" if ((x - 17) / 6.7) ** 2 + ((y + 11) / 8.7) ** 2 <= 1 else "wall")

# Lining: whatever the water touches down there is dressed stone, with two seams of light
for (x, y, z), block in list(d.blocks.items()):
    if block == "water" and y <= 0:
        for bx, by, bz in beside(x, y, z):
            if by <= 0 and d.get(bx, by, bz) is None and 0 <= bx < 35 and 0 <= bz < 35:
                d.set(bx, by, bz, "trim" if by >= -1 else GLOW if by == -5 and (bx + bz) % 3 == 0 else "accent" if by == -9 else "wall")
for x in range(35):
    for z in range(35):
        if depth(x, z) is None and any(0 <= bx < 35 and 0 <= bz < 35 and depth(bx, bz) for bx, _, bz in beside(x, 0, z)):
            d.set(x, 0, z, "trim" if (x + z) % 4 else GLOW)
for x in range(35):                                    # the quays are paved in white along the water
    for z in range(35):
        if d.get(x, 0, z) == "paving" and any(depth(x + a, z + b) for a in (-2, 0, 2) for b in (-2, 0, 2) if 0 <= x + a < 35 and 0 <= z + b < 35):
            d.set(x, 0, z, "paving_2")

# Lock gates of copper in the middle berth, left ajar, each between two pylons that carry a walkway
for z, low, up in ((24, 8, 4), (16, 12, 8)):
    d.box(14, -low + 1, z, 20, -up, z, "trim")         # the sill
    d.box(14, -up, z, 20, -up, z, stairs("trim", "south"))
    for side in (-1, 1):
        for c, back in ((3, 0), (3, 1), (2, 1), (2, 2)):
            for y in range(-low + 1 if back else -up + 1, 1):
                d.set(17 + side * c, y, z - back, COPPER if y % 4 == 0 else CUT)
        d.box(17 + side * 4, 1, z, 17 + side * 4, 4, z, "trim")
        d.set(17 + side * 4, 5, z, GLOW)
        d.set(17 + side * 4, 6, z, "trim_slab")
    d.box(14, 1, z, 20, 1, z, GRATE)
    d.box(14, 2, z, 20, 2, z, BARS)


# ---- Vessels

def fish(x0, y0, nose, tail, wide, tall, off=0.0):
    """A hull like a fish: blunt in front, to the south, and thin before the tail."""
    def field(x, y, z):
        t = np.clip((nose - z) / (nose - tail), 0, 1).astype(float)
        full = np.where(t < 0.34, np.sqrt(np.maximum(1 - ((0.34 - t) / 0.34) ** 2, 0)), 1 - 0.8 * (np.maximum(t - 0.34, 0) / 0.66) ** 1.7)
        w, h = np.maximum(wide * full + off, 0.05), np.maximum(tall * full + off, 0.05)
        k = (np.abs((x - x0) / w) ** 2.3 + np.abs((y - y0) / h) ** 2.3) ** (1 / 2.3) - 1
        return np.maximum(k * np.minimum(w, h), np.maximum(z - nose, tail - z) - off)
    return field


def vessel(x0, y0, nose, tail, wide=3.05, tall=3.4):
    """Returns the blocks of its hull and the space inside, which nothing but the hull touches."""
    before = dict(d.blocks)
    size = (x0, y0, nose, tail, wide, tall)
    top = lambda x, y, z: np.maximum(fish(*size)(x, y, z), y0 + 0.9 - y)
    sculpt.carve(d, [(fish(*size), HULL), (top, BACK)], math.floor(y0 - tall) - 1, math.ceil(y0 + tall) + 1, bias=0.45)
    # Fins
    flat = lambda c, t: (lambda x, y, z: np.abs(x - c) - t)
    dorsal = sculpt.curve([(x0, y0 + tall - 1.0, nose - 7.5), (x0, y0 + tall + 0.6, nose - 9.5), (x0, y0 + tall + 1.8, nose - 11.5)], [1.4, 1.1, 0.4])
    fan = sculpt.union(sculpt.curve([(x0, y0, tail + 1.5), (x0, y0 + 2.0, tail - 0.5), (x0, y0 + 4.4, tail - 2.0)], [0.9, 1.1, 0.5]),
                       sculpt.curve([(x0, y0, tail + 1.5), (x0, y0 - 1.8, tail - 0.5), (x0, y0 - 3.6, tail - 1.6)], [0.9, 1.0, 0.5]))
    sculpt.carve(d, [(sculpt.both(sculpt.union(dorsal, fan), flat(x0, 0.55)), CUT)], math.floor(y0 - 5), math.ceil(y0 + tall + 4), keep=True)
    hull = {at for at, block in d.blocks.items() if before.get(at) != block}
    room = {at for at in hull if at_block(fish(*size, -1.0), *at) <= 0 and all(b in hull for b in beside(*at))}
    full = {b for at in room for b in beside(*at)} - room
    for at in full:                                    # stairs and slabs would leak
        if any(shape in d.get(*at) for shape in ("_slab", "_stairs")):
            d.set(*at, HULL if at[1] < y0 + 0.5 else BACK)
    for at in room:
        d.clear(*at, *at)
        if at[1] <= 0:
            d.set(*at, "water")
    return hull - room, room


def eyes(x0, y0, nose, hull, places):
    """Round windows in the flanks: (distance from the nose, radius)."""
    for at in hull:
        x, y, z = at
        for back, r in places:
            if math.hypot(z + 0.5 - (nose - back), y + 0.5 - y0) <= r and abs(x + 0.5 - x0) > 1.2:
                d.set(*at, PANE)
            elif r > 1 and math.hypot(z + 0.5 - (nose - back), y + 0.5 - y0) <= r + 0.8 and abs(x + 0.5 - x0) > 1.2:
                d.set(*at, COPPER)


# The one at the quay. Its skin has held to this day: inside is air, and the way in is the well in its floor
hull, room = vessel(7.0, 0.5, 30.0, 13.0)
eyes(7.0, 1.0, 30.0, hull, ((4.0, 1.2), (8.5, 0.8), (11.5, 0.8)))
for x, y, z in room:
    if y == -2:
        d.set(x, y, z, "warped_planks" if (x, z) not in ((6, 23), (7, 23), (6, 24), (7, 24)) else "water")
    else:
        d.set(x, y, z, "air")
d.dig(6, -4, 23, 7, -2, 24)
inside = {(x, y, z) for x, y, z in room if y >= -1}


def put(x, y, z, block):
    """Furniture, only where there is room for it."""
    if (x, y, z) not in inside:
        raise ValueError(f"no room for {block} at {x, y, z}")
    else:
        d.set(x, y, z, block)


d.bed(6, -1, 18, "north", "cyan")
d.loot(7, -1, 17, "home", "south")
put(8, -1, 20, "warped_slab[type=top]")                 # a table, still laid
put(8, 0, 20, "candle[candles=3,lit=true]")
put(8, -1, 21, "warped_slab[type=top]")
put(8, 0, 21, "potted_warped_fungus")
put(8, -1, 22, stairs("warped", "north"))
put(5, -1, 20, "bookshelf")
put(5, 0, 20, "lantern[hanging=false]")
put(5, -1, 21, "water_cauldron[level=3]")
for x, z in ((7, 18), (6, 19), (7, 19), (6, 20), (7, 20), (6, 21), (7, 21)):
    put(x, -1, z, "light_blue_carpet")
put(6, -1, 26, stairs("smooth_quartz", "north"))
put(7, -1, 26, stairs("smooth_quartz", "north"))
for x, z, block in ((5, 26, "waxed_copper_bulb[lit=true]"), (6, 28, "smooth_quartz"), (7, 28, "smooth_quartz"), (8, 26, "waxed_copper_bulb[lit=true]")):
    put(x, -1, z, block)
put(6, 0, 28, "amethyst_cluster[facing=up]")
put(7, 0, 28, "lever[face=floor,facing=north,powered=false]")
if "map" in sys.argv:
    for y in range(5, -4, -1):
        print(y, "".join("#" if (7, y, z) in room else "h" if (7, y, z) in hull else "." for z in range(8, 33)), sorted({x for x, yy, z in room if yy == y}))

if "map" in sys.argv:
    for y in (-1, 0, 1, 2):
        print("layer", y)
        for x in range(4, 10):
            print(x, "".join("#" if (x, y, z) in inside else "." for z in range(8, 33)), "z=8..")
    print([(at, d.get(*at)) for at in beside(7, -1, 17)])

# Its sister on the cradle in the drained berth, cut open amidships: a ring of her hull hangs from the crane
hull, room = vessel(28.0, -5.5, 30.0, 13.0)
eyes(28.0, -5.0, 30.0, hull, ((4.0, 1.2), (8.5, 0.8)))
ring = {}
for at in sorted(hull):
    x, y, z = at
    if 17 <= z <= 19:
        if z <= 18:
            ring[x, y + 13, z] = d.get(*at)
        d.set(*at, "water")
for z in (16, 20):                                     # the frames show at the cut
    for x, y, zz in hull:
        if zz == z:
            d.set(x, y, z, COPPER)
for x, y, z in room:
    if y == -8:
        d.set(x, y, z, DARK)
for y in (-7, -6, -5):
    d.set(27, y, 22, "amethyst_block" if y != -6 else GLOW)
d.set(27, -4, 22, "amethyst_cluster[facing=up]")
d.set(28, -7, 22, "waxed_chiseled_copper")
d.set(27, -7, 25, stairs("smooth_quartz", "north"))
d.set(28, -7, 25, stairs("smooth_quartz", "north"))
d.loot(26, -7, 24, "armory", "east")
for z in (15, 21, 26):                                 # the cradle
    for x in range(24, 32):
        for y in range(-10, -5):
            if not solid(x, y, z) and at_block(fish(28.0, -5.5, 30.0, 13.0, 3.05, 3.4, 1.4), x, y, z) > 0 and abs(x - 27.5) < 4 and (y == -10 or abs(x - 27.5) > 2):
                d.set(x, y, z, CUT)


# ---- Cranes, one on each arm

def crane(x0, z0, to, hang, height):
    """A mast on the arm whose jib bends over the berth like a heron's neck. `to` is where it lets down its chain."""
    side = 1 if to > x0 else -1
    mast = sculpt.curve([(x0 + 0.5, 1, z0 + 0.5), (x0 + 0.5, height * 0.55, z0 + 0.5), (x0 + 0.5 - side * 0.8, height * 0.85, z0 + 0.5), (x0 + 0.5 + side * 1.0, height + 1.5, z0 + 0.5),
                         ((x0 + to) / 2 + 0.5, height + 2.4, z0 + 0.5), (to + 0.5, height + 0.6, z0 + 0.5)], [1.4, 0.85, 0.9, 0.8, 0.7, 0.5])
    sculpt.carve(d, [(mast, CUT)], 1, height + 5, keep=True)
    d.box(x0 - 1, 1, z0 - 1, x0 + 1, 1, z0 + 1, COPPER)
    d.box(x0 - side * 2, round(height * 0.75), z0, x0 - side * 2, round(height * 0.75) + 1, z0, "waxed_chiseled_copper")
    y = min(h for h in range(hang, height + 5) if solid(to, h, z0))
    for h in range(hang, y):
        d.set(to, h, z0, "waxed_copper_chain[axis=y]")
    for h in range(4, 7):                              # where the driver sat
        for a in (-1, 0, 1):
            if d.get(x0 + a, h, z0 + 1) is None:
                d.set(x0 + a, h, z0 + 1, PANE if h == 5 else COPPER)


crane(12, 24, 6, 9, 13)
d.set(6, 8, 24, GRATE)
crane(22, 18, 27, max(y for x, y, z in ring if (x, z) == (27, 18)) + 1, 17)
for (x, y, z), block in ring.items():
    d.set(x, y, z, block)


# ---- The ray

def ray(off=0.0):
    def field(x, y, z):
        u = np.clip(np.abs(x - MID) / 16.6, 0, 1)
        droop = 16.5 - 15.5 * u ** 3
        slope = 15.5 * 3 * u ** 2 / 16.6
        thick = np.maximum((3.7 * (1 - u ** 1.1) ** 1.0 + 0.55 + off) * np.sqrt(1 + slope ** 2), 0.05)
        chord = np.maximum(6.4 * (1 - u) ** 0.65 + 1.0 + off, 0.05)
        middle = 7.6 - 2.6 * u
        k = np.sqrt(((y - droop) / thick) ** 2 + ((z - middle) / chord) ** 2) - 1
        return np.maximum(k * np.minimum(thick, chord), np.abs(x - MID) - 16.6)
    return field


before = set(d.blocks)
body = {(x, y, z) for x in range(35) for y in range(1, 26) for z in range(18) if at_block(ray(), x, y, z) <= 0}
hall = {(x, y, z) for x, y, z in body if abs(x + 0.5 - MID) < 9.5 and all(b in body and at_block(ray(-0.6), *b) <= 0 for b in beside(x, y, z))}
for x, y, z in body:
    d.set(x, y, z, "wall")
for x, y, z in hall:
    d.clear(x, y, z, x, y, z)
    if y <= 14:
        d.set(x, y, z, "floor")
for x, y, z in body - hall:
    edge = [b for b in beside(x, y, z) if b not in body]
    front = (x, y, z + 1) not in body
    if front and abs(x + 0.5 - MID) < 8 and 15 <= y <= 18 and z > 8:
        d.set(x, y, z, PANE)                           # the brow of glass
    elif y > 14 and (x, y, z - 1) in hall and z > 8 and abs(x + 0.5 - MID) < 8 and y <= 18:
        d.set(x, y, z, PANE)

# A seam of light along the front edge of the wings
for x in range(1, 34):
    if 8 < abs(x + 0.5 - MID) < 15.5 and x % 3 != 1:
        front = max(z for xx, y, z in body if xx == x)
        rows = [y for xx, y, z in body if xx == x and z == front]
        d.set(x, sorted(rows)[len(rows) // 2], front, GLOW)

# Its horns, its spine, and the tail that stands up as a mast
for side in (-1, 1):
    horn = sculpt.curve([(MID + side * 7.5, 15.5, 11.0), (MID + side * 7.0, 14.8, 14.5), (MID + side * 4.8, 13.6, 17.0), (MID + side * 3.2, 13.8, 18.2)], [1.3, 1.2, 0.9, 0.4])
    sculpt.carve(d, [(horn, "trim")], 10, 20, keep=True)
tail = sculpt.curve([(MID, 20.0, 6.5), (MID, 21.0, 3.5), (MID, 24.0, 1.6), (MID, 29.0, 1.4), (MID, 35.0, 3.2)], [1.6, 1.4, 1.1, 0.8, 0.4])
tail = sculpt.both(tail, lambda x, y, z: np.abs(x - MID) - 0.5)
sculpt.carve(d, [(tail, "trim")], 19, 37, keep=True)

# The blowhole in its back, and the lift: a tube of glass from the quay
for x in range(13, 22):
    for z in range(1, 12):
        r = math.hypot(x - 17, z - 8)
        for y in range(17, 24):
            if solid(x, y, z) and r <= 2.3:
                d.clear(x, y, z, x, y, z) if r <= 1.5 else d.set(x, y, z, COPPER)
for x in range(14, 21):
    for z in range(1, 7):
        r = math.hypot(x - 17, z - 4)
        for y in range(1, 15):
            if r <= 1.5:
                d.clear(x, y, z, x, y, z)
            elif r <= 2.3 and (y == 14 or not solid(x, y, z)):
                d.set(x, y, z, COPPER if y in (1, 14) else PANE if y % 4 else "waxed_chiseled_copper")
        if r <= 2.3:
            d.set(x, 0, z, GLOW if r < 0.5 else COPPER)
d.clear(16, 1, 6, 18, 3, 6)

# The control room: a bent desk under the glass, a map of the basin in the floor, records behind
for x in range(10, 25):
    z = 11 - round(((x - 17) / 7) ** 2 * 3)
    if (x, 15, z) in hall and (x, 15, z - 1) in hall:
        d.set(x, 15, z, "smooth_quartz" if x % 4 != 1 else "waxed_copper_bulb[lit=true]")
        if x % 4 == 3:
            d.set(x, 16, z, "amethyst_cluster[facing=up]")
        elif x % 4 == 1:
            d.set(x, 16, z, "waxed_lightning_rod[facing=up]")
        if x in (13, 17, 21):
            d.set(x, 15, z - 2, stairs("trim", "north"))
for x, z in ((12, 6), (12, 7), (13, 6), (14, 6), (14, 7), (13, 5), (13, 7), (13, 8), (12, 8), (14, 8)):
    if (x, 15, z) in hall:
        d.set(x, 14, z, GLOW if (x, z) == (13, 8) else "purple_stained_glass" if (x, z) in ((12, 6), (12, 7), (12, 8), (13, 6), (13, 7), (14, 6), (14, 7), (14, 8)) else "floor")
for x in (21, 22, 23):                                 # their records are crystals on a rack
    for y in (15, 16, 17):
        if (x, y, 4) in hall:
            d.set(x, y, 4, "purple_stained_glass" if y == 16 else "amethyst_block")
d.loot(22, 15, 5, "records", "south")
d.set(11, 15, 5, "waxed_copper_bulb[lit=true]")

# ---- Down in the rock

# The gate to the open sea: a round lid of copper that no one will turn again
for x in range(12, 23):
    for y in range(-12, -1):
        r = math.hypot(x - 17, y + 7)
        if r <= 4.6:
            leaf = int((math.atan2(y + 7, x - 17) + r * 0.35) / (math.pi / 3) + 12) % 2
            d.set(x, y, 0, "waxed_chiseled_copper" if r > 3.6 else "amethyst_block" if r < 0.8 else COPPER if leaf else "waxed_exposed_cut_copper")
for x in (11, 23):
    d.box(x, -11, 1, x, -4, 1, "trim")
    d.set(x, -8, 1, GLOW)
# Stores along its west wall; the last one hides a crawlway to a cell that is not in anybody's plan
for z in (3, 4, 5):
    d.box(10, -11, z, 10, -9, z, "smooth_quartz" if z != 4 else GRATE)
d.set(10, -8, 4, "smooth_quartz_slab[type=bottom]")
d.box(9, -11, 5, 9, -9, 5, "smooth_quartz")
d.dig(5, -11, 3, 8, -10, 3)
d.dig(3, -9, 2, 6, -5, 4)
d.dig(5, -10, 3, 5, -10, 3)
for x in range(2, 9):
    for y in range(-12, -3):
        for z in range(1, 6):
            if d.get(x, y, z) is None or (x == 8 and not solid(x, y, z) and y > -10):
                near = any(d.get(*b) == "water" for b in beside(x, y, z))
                if near:
                    d.set(x, y, z, DARK)
d.set(4, -10, 3, GLOW)
d.set(3, -9, 3, "waxed_chiseled_copper")
d.loot(3, -8, 3, "vault", "east")
for z in (2, 4):
    d.set(3, -9, z, "amethyst_block")
    d.set(3, -8, z, "amethyst_cluster[facing=up]")
    d.set(6, -9, z, "waxed_copper_bulb[lit=true]")

# The mechanics' room behind the east wall
d.dig(27, -8, 1, 32, -4, 5)
d.dig(26, -8, 3, 26, -6, 4)
for x in range(26, 34):
    for y in range(-9, -2):
        for z in range(0, 7):
            if d.get(x, y, z) is None and any(d.get(*b) == "water" for b in beside(x, y, z)):
                d.set(x, y, z, "accent" if y == -9 else "wall")
d.box(32, -8, 2, 32, -8, 4, "smooth_quartz")
d.set(32, -7, 2, "amethyst_cluster[facing=up]")
d.set(32, -7, 4, "waxed_lightning_rod[facing=north]")
d.set(30, -3, 3, GLOW)
d.box(28, -8, 1, 29, -7, 1, GRATE)
d.set(28, -6, 1, BACK + "_slab[type=bottom]")
d.box(28, -8, 5, 30, -8, 5, BACK)
d.set(29, -7, 5, BACK + "_slab[type=bottom]")
d.loot(31, -8, 1, "workshop", "south")

d.life(17, -7, 4, "guardian")

# Ways up for those who fell in, and posts to tie up to
for x, z, way in ((3, 14, "east"), (31, 14, "west")):
    for y in range(-10, 1):
        d.set(x, y, z, f"ladder[facing={way}]")
for x, z in ((2, 16), (2, 21), (2, 26), (32, 16), (32, 21), (32, 26)):
    d.set(x, 1, z, "trim_wall")
    d.set(x, 2, z, "waxed_copper_bulb[lit=true]")
d.save()
