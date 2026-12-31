import math

from homely import *
from kit import Design

# A house like a nautilus, its mouth towards the street. The way leads through the hall, up the back and over the top, through
# ever smaller rooms into the heart of the shell.
S = 15
d = Design("home_shell", "Shell house", type="home", size=S, world="deep")
M, YC, ZC = 7.5, 9.0, 7.3                                  # the heart
TURNS = [0, .25, .5, .75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3]
RADII = [8.6, 6.9, 6.0, 4.7, 3.1, 2.3, 1.7, 1.25, .9, .5, .3]
HALVES = [4.6, 4.4, 4.0, 3.5, 2.9, 2.3, 1.7, 1.2, 1, 1, 1]  # half the width of the shell after so many turns
FRONT = 6.6


def look(x, y, z):
    """For points in space: how deep they lie in the shell (0 at its skin, 1 a block further in; negative outside), the turn, and how
    far out in the passage, from 0 to 1."""
    dy, dz, side = y - YC, z - ZC, np.abs(x - M)
    r = np.hypot(dy, dz)
    start = (np.degrees(np.arctan2(-dz, -dy)) % 360) / 360
    depth, turn, out = np.full(x.shape, -9.0), np.zeros(x.shape), np.zeros(x.shape)
    for n in range(3):
        t = start + n
        outer, inner = np.interp(t, TURNS, RADII), np.interp(t + 1, TURNS, RADII)
        u = np.clip((r - inner) / (outer - inner), 0, 1)
        half = np.interp(t, TURNS, HALVES) * (1 - u ** 3.2) ** (1 / 3.2)
        # Where the crown curves in, a step sideways and one downwards count alike
        here = (r <= outer) & (side <= half)
        deep = np.minimum(outer - r, (half - side) * np.where(u > .75, .8, 1))
        depth, turn, out = np.where(here, deep, depth), np.where(here, t, turn), np.where(here, u, out)
    # The mouth goes straight on from the lowest point
    top = YC - 3.1 + dz * .28
    fore = (dz > 0) & (depth < -1) & (y < top) & (dz < FRONT - (y - .4) * .22)
    wide = 4.4 + np.maximum(dz - 3, 0) * .2
    k = ((side / wide) ** 2.8 + (np.maximum(y - 1.5, 0) / (top - 1.5)) ** 2.8) ** (1 / 2.8)
    deep = (1 - k) * np.minimum(wide, top - 1.5)
    here = fore & (deep >= 0)
    return np.where(here, deep, depth), np.where(here, -dz / 40, turn), np.where(here, .5, out)


at = np.arange(S) + .5
depth, turn, out = look(*np.meshgrid(at, np.arange(17) + .5, at, indexing="ij"))


def skin(x, y, z):
    t, u = turn[x, y, z], out[x, y, z]
    if t < 0:
        return "roof" if z - ZC + .5 > FRONT - (y + .1) * .22 - 1.05 else "wall"
    if y < 3.1 and t < .15:
        return "wall"
    return "roof" if .08 < t < .97 and flame(t, u) else "wall"


def flame(t, u):
    """Bent stripes that run out from the heart and grow wider on their way."""
    return u > .4 and (t * 9.5 + .55 * u + .1) % 1 < .5 * u ** .7


ground(d, lambda x, z, r: "grass" if r > 8.2 else "cobbles" if r > 7 else "paving")
smooth(d, lambda x, y, z: -look(np.floor(x) + .5, y, z)[0], 1, 15, skin)
inside = set()
for x, y, z in np.ndindex(depth.shape):
    if y > 0 and depth[x, y, z] >= 1:
        inside.add((x, y, z))
for at in inside:
    d.clear(*at, *at)
d.clear(4, 1, 12, 10, 4, 14)

# On both sides a line of light follows the spiral into the heart
SPIRAL = {11: (6, 7), 10: (5, 8), 9: (4, 9, 7), 8: (4, 8, 7), 7: (5,), 6: (6, 10), 5: (7, 8, 9)}
for y in range(1, 15):
    for z in range(S):
        if y in (5, 6, 7) and 7 <= z <= 10:
            for x in (4, 10):
                if d.get(x, y, z) is None and (x, y, z) not in inside:
                    d.set(x, y, z, "wall")
        dy, dz = y + .5 - YC, z + .5 - ZC
        r, t0 = math.hypot(dy, dz), (math.degrees(math.atan2(-dz, -dy)) % 360) / 360
        for x in (min((x for x in range(7) if d.get(x, y, z)), default=None), max((x for x in range(8, S) if d.get(x, y, z)), default=None)):
            if x is None or d.get(x, y, z) not in ("wall", "roof"):
                continue
            if z in SPIRAL.get(y, ()):
                d.set(x, y, z, GLOW if z == 7 and y in (8, 9) else "sea_lantern")
            elif turn[x, y, z] >= 0 and t0 > .08:
                outer, inner = np.interp(t0, TURNS, RADII), np.interp(t0 + 1, TURNS, RADII)
                d.set(x, y, z, "roof" if flame(t0, (r - inner) / (outer - inner)) else "wall")

# ---- The way up: the curve of the shell itself, a gallery, and a flight under the crown
for x, y, z in inside:
    if 6 <= y <= 9 and z <= 4:
        d.clear(x, y, z, x, y, z)
d.box(4, 5, 2, 6, 5, 4, "floor")
d.box(4, 10, 1, 10, 10, 10, lambda x, y, z: "floor" if (x, y, z) in inside or d.get(x, y, z) == "wall" and 5 <= x <= 9 and 4 <= z <= 9 else None)
for x, y, z in inside:
    if y == 10 and x > 5 and z < 5:
        d.clear(x, y, z, x, y, z)
for i in range(5):
    for z in (2, 3):
        d.clear(9 - i, 10, z, 9 - i, 10, z)
        d.set(9 - i, 6 + i, z, stairs("trim", "west"))
d.box(7, 5, 1, 10, 5, 3, lambda x, y, z: "trim" if (x, y, z) in inside and z == 3 and x > 8 else None)

# The heart: a chamber for one person
d.box(5, 6, 4, 9, 10, 8, lambda x, y, z: d.get(x, y, z) if y == 10 else "wall")
d.clear(6, 7, 5, 8, 9, 7)
d.clear(6, 7, 8, 7, 8, 8)
d.box(5, 6, 8, 9, 6, 10, "floor")
d.clear(5, 7, 9, 9, 9, 10)

# ---- The hall
for x, y, z in list(inside):
    if y == 1 and z > 5:
        r = math.hypot(x - 7, z - 9)
        d.set(x, 0, z, "accent" if 1.6 < r < 2.6 else "light_blue_terracotta" if 3.4 < r < 4.3 else "floor")
for x, z in [(6, 9), (7, 9), (8, 9)]:
    d.set(x, 1, z, slab("waxed_cut_copper", top=True))
d.set(6, 2, 9, "decorated_pot[facing=south]")
d.set(8, 2, 9, "sea_pickle[pickles=3]")
for x in (6, 8):
    seat(d, x, 1, 8, "south", "warped")
    seat(d, x, 1, 10, "north", "warped")
pendant(d, 7, 4, 9)
for z, block in ((8, "smoker[facing=west]"), (9, "waxed_cut_copper"), (10, "water_cauldron[level=3]"), (11, "barrel[facing=up]")):
    d.set(10, 1, z, block)
shelf(d, 10, 3, 9, "west")
shelf(d, 10, 3, 10, "west")
# Something being made: a pot on the wheel, its fellows on the shelf
d.set(4, 1, 9, "grindstone[face=floor,facing=east]")
d.set(4, 1, 10, "clay")
d.set(4, 2, 10, "decorated_pot[facing=east]")
d.set(4, 1, 8, "loom[facing=east]")
shelf(d, 4, 3, 9, "east")
for x in (3, 11):
    for y, z in ((3, 11), (3, 10), (2, 11), (2, 10)):
        d.set(x, y, z, "light_blue_stained_glass")

# ---- The gallery: a bath with a view of the hall
for x, z in ((4, 2), (5, 2), (4, 3), (5, 3)):
    if (x, 5, z) in inside:
        d.set(x, 5, z, "light_blue_concrete" if x == 4 else "sea_lantern")
flap(d, 4, 6, 4, "south")
flap(d, 5, 6, 4, "south")
flap(d, 6, 6, 4, "south")

# ---- Under the crown: the big bed
for x in (6, 7):
    d.bed(x, 11, 8, "south", "cyan")
crystal(d, 5, 11, 8)
d.loot(9, 11, 9, "records", "west")
books(d, 8, 11, 6, "south")
d.set(8, 12, 6, "white_candle[candles=2,lit=false]")
books(d, 9, 11, 6, "south", (0, 2, 5))
flap(d, 4, 11, 6, "east")
# ---- Behind the brow: the child's room, reached by a hatch
d.clear(6, 10, 10, 8, 10, 10)
d.clear(8, 10, 9, 8, 10, 9)
for i in range(4):
    d.set(5 + i, 7 + i, 10, stairs("trim", "east"))
for x in (6, 7, 8):
    for y in (8, 9):
        for z in (11, 12):
            if d.get(x, y, z):
                d.set(x, y, z, "magenta_stained_glass" if z == 11 or d.get(x, y, 11) != "magenta_stained_glass" else None)
d.bed(8, 7, 9, "east", "magenta")
golem(d, 5, 7, 9, "east")
d.set(9, 9, 9, GLOW)
d.set(9, 7, 10, "yellow_wool")
d.set(9, 8, 10, slab("light_blue_wool"))
# ---- In the heart
d.set(7, 7, 5, "waxed_chiseled_copper")
d.set(7, 8, 5, "amethyst_block")
d.set(7, 9, 5, "amethyst_cluster[facing=up]")
d.set(6, 8, 5, "amethyst_cluster[facing=west]")
d.set(8, 8, 5, "amethyst_cluster[facing=east]")
d.loot(8, 7, 7, "home", "west")
seat(d, 6, 7, 6, "east", "warped")
d.save()
