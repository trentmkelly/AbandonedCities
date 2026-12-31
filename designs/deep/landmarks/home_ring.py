import math

from homely import *
from kit import Design

# A house that is a ring standing upright on one stem, like an eye. Its crystal floats in the pupil.
S = 13
d = Design("home_ring", "Ring house", type="home", size=S, world="deep")
M, C = 6.5, 12.0            # the middle, and the height of the ring's centre
OUT, IN = (6.5, 8.0), (2.4, 2.45)


def polar(x, y):
    dx, dy = x - M, y - C
    r = np.hypot(dx, dy) + 1e-6
    c, s = dx / r, dy / r
    return r, 1 / np.sqrt((c / IN[0]) ** 2 + (s / IN[1]) ** 2), 1 / np.sqrt((c / OUT[0]) ** 2 + (s / OUT[1]) ** 2)


def ring(by=0.0, deep=3.5, chamfer=0.0):
    """The ring, thinner by this much on every side, its edges cut back on the outermost blocks."""
    def field(x, y, z):
        r, inner, outer = polar(x, y)
        cut = by + np.where(np.abs(z - M) > 2.5, chamfer, 0)
        return np.maximum(np.maximum(r - outer + cut, inner + cut - r), np.abs(z - M) - deep)
    return field


def across(x, y):
    """How far out in the ring a block lies, from -1 to 1, and the angle, 0 at the top."""
    r, inner, outer = polar(x + .5, y + .5)
    return (r - (outer + inner) / 2) / ((outer - inner) / 2), math.degrees(math.atan2(x + .5 - M, y + .5 - C))


ground(d, lambda x, z, r: "grass" if r > 6.6 else "paving" if r > 5.6 else "sea_lantern" if r > 4.6 and (x + z) % 4 == 0 and (x == 6 or z == 6 or abs(x - 6) == abs(z - 6)) else "paving_2" if r > 4.6 else "cobbles" if r > 3.6 else "floor")

stem = sculpt.turned_on_lathe((M, 0, M), [(1, 3.9), (1.5, 3.4), (2, 2.8), (4, 2.6)])
rounded(d, stem, 1, 3, "trim")
smooth(d, ring(chamfer=.7), 4, 19, "wall")
hollow = filled(S, ring(1.0, 2.5), 5, 18)
for at in hollow:
    d.clear(*at, *at)
d.clear(5, 1, 5, 7, 4, 7)
for z in (3, 4, 8, 9, 10):
    d.clear(5, 1, z, 7, 3, z)

# Windows between spokes, in front and behind
for x in range(S):
    for y in range(4, 21):
        u, a = across(x, y)
        spoke = abs((a + 15) % 30 - 15) < 5
        for z, behind in ((3, 4), (9, 8)):
            if (x, y, behind) in hollow and d.get(x, y, z):
                if abs(u) < .56:
                    d.set(x, y, z, "trim" if spoke else "light_blue_stained_glass")

# A seam of red-gold over the crown, and one of light inside the pupil
for (x, y, z), block in list(d.blocks.items()):
    if z == 6 and y > 3:
        u, a = across(x, y)
        if u > .5 and y > 5:
            d.set(x, y, z, block.replace("trim", "roof").replace("wall", "roof"))
        elif u < -.5 and block == "wall":
            d.set(x, y, z, "sea_lantern")

# The crystal
for y in (11, 12):
    d.set(6, y, 6, "amethyst_block")
    d.set(6, y, 5, "amethyst_cluster[facing=north]")
    d.set(6, y, 7, "amethyst_cluster[facing=south]")
d.set(6, 10, 6, "amethyst_cluster[facing=down]")
d.set(6, 13, 6, "amethyst_cluster[facing=up]")
for x, side in ((5, "west"), (7, "east")):
    d.set(x, 11, 6, f"end_rod[facing={side}]")
    d.set(x, 12, 6, f"end_rod[facing={side}]")

# Up through the stem: a stair around the wall
for i, (x, z) in enumerate([(5, 6), (5, 5), (6, 5), (7, 5), (7, 6), (7, 7)]):
    d.set(x, 1 + i // 2 + i // 6, z, slab("trim", top=i % 2 == 1))
for x in (5, 6, 7):
    d.set(x, 4, 8, "floor")
    d.set(x, 4, 4, "floor")

# ---- Below: a bath to the west, a table to the east
for x, z in [(3, 4), (4, 4), (3, 5), (4, 5)]:
    d.set(x, 5, z, "sea_lantern" if (x, z) == (3, 4) else "light_blue_concrete")
for x in (3, 4):
    flap(d, x, 6, 6, "south")
flap(d, 5, 6, 4, "east")
flap(d, 5, 6, 5, "east")
d.set(4, 7, 4, "waxed_lightning_rod[facing=south]")
d.set(3, 6, 7, "waxed_copper_block")
for z in (4, 5, 6, 7, 8):
    d.set(3 if z > 5 else 9, 5, z, "accent")
for z in (5, 6, 7):
    d.set(8, 6, z, slab("waxed_cut_copper", top=True))
    seat(d, 9, 6, z, "west", "warped")
d.set(8, 7, 5, "decorated_pot[facing=west]")
d.set(8, 7, 7, "sea_pickle[pickles=2]")
d.set(9, 6, 4, "smoker[facing=south]")
d.set(9, 7, 4, "waxed_copper_grate")
d.set(8, 6, 4, "waxed_cut_copper")
golem(d, 8, 7, 4, "south", "standing")
d.set(3, 6, 7, None)

# The stair in the west arm follows the curve, then winds twice around
def tread(x, z, height):
    d.set(x, math.ceil(height) - 1, z, slab("trim", top=height == int(height)))


d.set(3, 6, 8, stairs("trim", "west"))
way = [(1, z) for z in (7, 6, 5, 4)] + [(2, z) for z in (4, 5, 6, 7, 8)] + [(1, 8), (1, 7), (1, 6)]
for i, (x, z) in enumerate(way):
    tread(x, z, 9.5 + i / 2)

# The east arm: a child's corner
for z in (6, 7, 8):
    d.set(10, 8, z, "accent")
d.bed(11, 9, 7, "south", "magenta")
d.set(11, 9, 6, "white_wool")
d.set(11, 10, 6, "yellow_wool")
golem(d, 10, 9, 8, "north")
d.set(10, 13, 7, GLOW)
d.set(10, 12, 7, "amethyst_cluster[facing=down]")
d.set(11, 13, 7, "waxed_copper_grate")

# ---- Above, where the air is: a garden on the ridge between bed and table
d.box(3, 14, 4, 9, 14, 8, lambda x, y, z: None if d.get(x, y, z) and x in (4, 5, 6, 7, 8) else "floor")
d.box(1, 14, 4, 2, 14, 5, "floor")
d.box(10, 14, 6, 11, 14, 8, "floor")
air = {at for at in hollow if at[1] >= 15}
air = thicken(d, {at for at in air if at[1] > 15}) | {at for at in air if at[1] == 15}
for at in air:
    d.set(*at, "air")
seal(d, air)
for z, plant in ((4, "azalea"), (5, "blue_orchid"), (6, None), (7, "allium"), (8, "flowering_azalea")):
    d.set(6, 15, z, "moss_block")
    if plant:
        d.set(6, 16, z, plant)
d.bed(4, 15, 5, "north", "cyan")
d.bed(5, 15, 5, "north", "cyan")
d.loot(3, 15, 4, "home", "south")
for x in (3, 4):
    d.set(x, 15, 6, "light_blue_carpet")
d.set(5, 15, 8, "waxed_chiseled_copper")
d.set(5, 16, 8, GLOW)
d.set(5, 17, 8, "amethyst_cluster[facing=up]")
books(d, 4, 15, 8, "north")
d.set(4, 16, 8, "white_candle[candles=3,lit=true]")
d.set(8, 15, 6, "warped_fence")
d.set(8, 16, 6, "white_carpet")
seat(d, 8, 15, 5, "south", "warped")
seat(d, 8, 15, 7, "north", "warped")
d.set(9, 15, 6, "warped_fence")
d.set(9, 16, 6, "cake")
d.loot(10, 15, 8, "workshop", "north")
d.set(9, 15, 8, "loom[facing=north]")
d.set(8, 15, 8, "cyan_wool")
d.set(8, 15, 4, "lodestone")
d.set(8, 16, 4, "waxed_lightning_rod[facing=north]")
d.save()
