"""The Hall of Judgement. A blindfolded horned colossus stands astride the door and holds the scales; it is peeking, and
the scales are rigged.

  Forecourt   two mazes of queue barriers under the hanging pans; a lane for important persons straight up the middle
  Layer 0     pens under the court, round the lava pit; west intake and guards; east appeals and the three exits
  Layer 6     entrance hall with more queue; the court: bench, dock over the pit, eight thrones for the jury
  Layer 12    public gallery; west the jury's room; east the judges' chambers; the bench itself
  Layer 18    terraces, and the winch room behind the colossus, from where a ladder leads to its open eye
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, SIDES, ORDER, log, mirrored, opposite, slab, stairs
from sculpt import blend, block, both, carve, curve, egg, half_space, limb, minus, moved, np, path, union

d = Design("tribunal", "Hall of Judgement", world="nether")
S = d.size
CHAIN = "iron_chain[axis=y]"
GRATE = "waxed_exposed_copper_trapdoor[facing=north,half=top,open=false]"
BONE = "smooth_quartz"
RED, BLACK = "red_nether_bricks", "polished_blackstone"


# ------------------------------------------------------------------------------------------------ Tools

def ring(x1, z1, x2, z2, y, material="trim", top=False, out=False):
    """Stairs all round a rectangle, climbing inwards, or outwards if `out`: a skirting, or a cornice if `top`."""
    for facing, (a, b, c, e) in {"south": (x1, z1, x2, z1), "north": (x1, z2, x2, z2), "east": (x1, z1 + 1, x1, z2 - 1), "west": (x2, z1 + 1, x2, z2 - 1)}.items():
        d.box(a, y, b, c, y, e, stairs(material, opposite(facing) if out else facing, top=top))


def spike(x, y, z, height=4, tip=True):
    """A pinnacle: a pier that thins out to a point."""
    d.box(x, y, z, x, y + height - 3, z, "trim")
    d.set(x, y + height - 2, z, "trim_wall")
    d.set(x, y + height - 1, z, "trim_wall")
    if tip:
        d.set(x, y + height, z, "end_rod[facing=up]" if tip == "lit" else "lightning_rod[facing=up]")


def lancet(x, y, z, height, side, glass="red_stained_glass_pane", sill=True):
    """A narrow pointed window in a wall that faces `side`, set back behind a hood."""
    dx, dz = SIDES[side]
    d.box(x, y, z, x, y + height - 1, z, glass)
    if sill:
        d.set(x + dx, y - 1, z + dz, stairs("trim", opposite(side), top=True))
    d.set(x + dx, y + height, z + dz, stairs("trim", opposite(side), top=True))


# ------------------------------------------------------------------------------------------------ Masses, west half

d.box(0, 0, 0, 55, 0, 55, "paving")
d.box(4, 0, 3, 51, 0, 43, "foundation")

ROOMS = {"wing": (4, 4, 13, 34), "front": (7, 34, 48, 43), "hall": (13, 3, 42, 34)}
d.walls(4, 1, 4, 13, 18, 34, "wall")
d.box(7, 1, 43, 27, 18, 43, "wall")
d.box(7, 1, 34, 7, 18, 43, "wall")
d.box(13, 1, 34, 27, 26, 34, "wall")
d.box(13, 1, 3, 27, 26, 3, "wall")
d.box(13, 1, 3, 13, 26, 34, "wall")
for y in (6, 12):
    d.box(5, y, 5, 12, y, 33, "floor")
    d.box(8, y, 35, 27, y, 42, "floor")
d.box(14, 6, 4, 27, 6, 33, "foundation")
d.box(4, 18, 4, 12, 18, 34, "flat_roof")
d.box(7, 18, 35, 27, 18, 43, "flat_roof")

# The base: heavy, slanted, dark
d.box(4, 1, 4, 4, 5, 34, "foundation")
d.box(4, 1, 4, 13, 5, 4, "foundation")
d.box(13, 1, 3, 27, 5, 3, "foundation")
d.box(7, 1, 43, 18, 5, 43, "foundation")
d.box(7, 1, 35, 7, 5, 43, "foundation")
d.box(3, 1, 4, 3, 1, 34, stairs("trim", "east"))
d.box(6, 1, 35, 6, 1, 43, stairs("trim", "east"))
d.box(3, 6, 4, 3, 6, 34, stairs("trim", "east", top=True))
d.box(6, 6, 35, 6, 6, 44, stairs("trim", "east", top=True))
d.box(4, 6, 3, 12, 6, 3, stairs("trim", "south", top=True))
d.box(13, 6, 2, 27, 6, 2, stairs("trim", "south", top=True))
d.box(7, 6, 44, 18, 6, 44, stairs("trim", "north", top=True))

# Piers along the wing, each with a rib that bends over the terrace to the hall
PIERS = (4, 10, 16, 22, 28, 34)
for z in PIERS:
    d.box(2, 1, z, 3, 4, z, "foundation")
    d.set(2, 5, z, stairs("trim", "east"))
    d.box(3, 5, z, 3, 16, z, "trim")
    d.set(2, 17, z, stairs("trim", "east", top=True))
    d.box(3, 17, z, 4, 20, z, "trim")
    d.box(4, 20, z, 4, 22, z, "trim")
    spike(3, 20, z, 6)
    for x, y in ((5, 23), (6, 24), (7, 25), (8, 25), (9, 26), (10, 26), (11, 26), (12, 26)):
        d.set(x, y, z, "trim")
        d.set(x, y - 1, z, "trim" if x in (6, 8) else stairs("trim", "west", top=True))
    d.set(4, 23, z, stairs("trim", "east"))
    d.set(5, 24, z, stairs("trim", "east"))
    d.set(7, 26, z, slab("trim"))
    d.set(9, 27, z, stairs("trim", "east"))
    d.box(12, 13, z, 12, 26, z, "trim") if z < 30 else None
# Between them: a low window into the cells of the ground floor, tall ones above
for z in range(4, 34, 6):
    for w in (2, 4):
        d.set(4, 4, z + w, "iron_bars")
        lancet(4, 8, z + w, 3, "west")
        lancet(4, 14, z + w, 3, "west")
    d.box(4, 7, z + 3, 4, 17, z + 3, "accent")
    d.set(3, 12, z + 3, "trim_slab[type=top]")
for z in range(4, 35):
    if z not in PIERS:
        d.set(3, 18, z, stairs("trim", "east", top=True))
        d.set(4, 19, z, "trim_wall")

# Clerestory of the hall
for z in range(6, 34, 6):
    for w in (0, 1, 2, 3):
        d.box(13, 20, z + w - 1, 13, 23 + (w in (1, 2)), z + w - 1, "red_stained_glass_pane" if w % 3 else "accent")
d.box(12, 26, 3, 12, 26, 34, stairs("trim", "east", top=True))

# The front block, with tall niches
for x in (9, 12, 15, 18):
    d.box(x, 1, 44, x, 16, 44, "trim")
    d.set(x, 17, 44, stairs("trim", "north"))
    d.set(x, 1, 45, stairs("trim", "north"))
for x in (10, 11, 13, 14, 16, 17):
    lancet(x, 8, 43, 3, "south", sill=False)
    lancet(x, 14, 43, 2, "south", sill=False)
    d.set(x, 7, 44, stairs("trim", "north", top=True))
    d.set(x, 4, 43, "iron_bars")
    d.set(x, 12, 44, "trim_slab[type=top]")
for z in (36, 38, 40, 42):
    lancet(7, 8, z, 3, "west")
    lancet(7, 14, z, 3, "west")
d.box(7, 18, 44, 18, 18, 44, stairs("trim", "north", top=True))
d.box(6, 18, 35, 6, 18, 44, stairs("trim", "east", top=True))
d.box(7, 19, 43, 16, 19, 43, "trim_wall")
d.box(7, 19, 35, 7, 19, 43, "trim_wall")
for x, z in ((7, 43), (7, 36), (12, 43), (17, 43)):
    spike(x, 19, z, 6)

# The winch room behind the colossus
d.box(17, 18, 35, 17, 27, 43, "wall")
d.box(17, 18, 43, 27, 27, 43, "wall")
d.box(18, 27, 35, 27, 27, 42, "flat_roof")
d.box(17, 27, 35, 17, 27, 43, "trim")
d.box(17, 27, 43, 27, 27, 43, "trim")
for z in (37, 40):
    lancet(17, 22, z, 3, "west")
d.box(16, 27, 35, 16, 27, 43, stairs("trim", "east", top=True))
for z in (35, 39, 43):
    spike(17, 28, z, 5)
for x in (20, 23):
    d.set(x, 28, 43, "trim_wall")
d.box(17, 19, 38, 17, 21, 38, "air")
d.clear(17, 19, 38, 17, 21, 38)

# North face of the hall: buttresses, and room for the eye
for x in (13, 18, 23):
    top = 12 if x == 23 else 20
    d.box(x, 1, 2, x, top, 2, "trim")
    d.box(x, 1, 1, x, top - 6, 1, "trim")
    d.set(x, top - 5, 1, stairs("trim", "south"))
    d.set(x, top + 1, 2, stairs("trim", "south"))
# Blind arches between them, and in the middle the gate for deliveries that do not fit through the front
for x1, x2, y1, y2 in ((14, 17, 8, 12), (19, 22, 8, 11), (24, 27, 8, 12)):
    d.box(x1, y1, 3, x2, y2, 3, "accent")
    d.box(x1, y1 - 1, 2, x2, y1 - 1, 2, stairs("trim", "south", top=True))
    d.box(x1, y2 + 1, 2, x2, y2 + 1, 2, "trim_slab[type=top]")
    d.set(x1, y2, 2, stairs("trim", "west", top=True))
    if x2 < 27:
        d.set(x2, y2, 2, stairs("trim", "east", top=True))
for y in (15, 19, 23):
    d.set(15, y, 3, "accent")
    d.set(16, y, 3, "accent")
d.box(25, 1, 2, 25, 5, 2, "trim")
d.box(25, 6, 2, 27, 6, 2, "trim")
d.set(26, 5, 2, stairs("trim", "west", top=True))
d.clear(26, 1, 3, 27, 5, 3)
d.box(26, 5, 3, 27, 5, 3, "iron_bars")
for x in (15, 16, 20, 21, 25, 26):
    d.set(x, 4, 3, "iron_bars")
for x in (6, 8, 10):
    lancet(x, 8, 4, 3, "north")
    lancet(x, 14, 4, 3, "north")
d.box(4, 18, 3, 12, 18, 3, stairs("trim", "south", top=True))
d.box(5, 19, 4, 12, 19, 4, "trim_wall")

d.mirror("x")

# ------------------------------------------------------------------------------------------------ The roof of the hall

d.box(14, 27, 4, 41, 27, 33, None)
d.hip_roof(12, 2, 43, 35, 27, height=9)
d.box(21, 36, 11, 34, 36, 26, "roof")
for z in range(11, 27):
    for x in (21, 34):
        d.set(x, 37, z, "trim_wall")
for z in (11, 15, 19, 23, 26):
    for x in (21, 34):
        spike(x, 37, z, 5)
# Its spine: vertebrae with thorns
for z in range(12, 26, 3):
    d.box(27, 36, z, 28, 37, z + 1, "trim")
    d.box(27, 38, z, 28, 38, z, stairs("trim", "north"))
    d.box(27, 38, z + 1, 28, 38, z + 1, "trim")
    d.box(27, 39, z + 1, 28, 39, z + 1, stairs("trim", "north"))

# ------------------------------------------------------------------------------------------------ The eye in the north wall

for x in range(17, 39):
    for y in range(15, 27):
        u, v = (x - 27.5) / 9.5, (y - 20.5) / 5
        lid = abs(u) ** 1.7 + abs(v) ** 1.35
        r = math.hypot(x - 27.5, y - 20.5)
        if lid <= 1:
            if r <= 4:
                iris = "obsidian" if abs(x - 27.5) < 1 and abs(y - 20.5) <= 3 else "shroomlight" if r <= 3 else "crying_obsidian"
                d.box(x, y, 3, x, y, 3, iris)
                d.set(x, y, 2, None)
            else:
                d.set(x, y, 3, "red_stained_glass")
        elif lid <= 1.45:
            d.set(x, y, 3, "trim")
            d.set(x, y, 2, "trim" if y > 20 else "trim_slab[type=top]")
for x in (19, 22, 25, 30, 33, 36):
    y = 24 + (x in (22, 33)) + 2 * (x in (25, 30))
    d.set(x, y, 1, stairs("trim", "south"))
    d.set(x, y + 1, 1, "trim_wall")

# ------------------------------------------------------------------------------------------------ The colossus

C, Z = 28.0, 45.5
TILT = 2.6                                                     # The west hand is the lower one


def twice(shape):
    return lambda x, y, z: np.minimum(shape(x, y, z), shape(56 - x, y, z))


def robe(x, y, z):
    """Widens downwards, with folds that run to the hem."""
    t = np.clip(y / 29, 0, 1)
    half = 5.6 + 4.6 * (1 - t) ** 1.3
    deep = 3.2 + 2.9 * (1 - t) ** 1.2
    around = np.arctan2(z - Z, x - C)
    k = np.sqrt(((x - C) / half) ** 2 + ((z - Z + .3) / deep) ** 2)
    return np.maximum((k - 1 - .085 * np.cos(around * 13)) * deep, y - 29.5)


arch = both(block((C, 6, 50), (3.0, 9.0, 12)), lambda x, y, z: np.abs(x - C) + (y - 15) * .8 - 1.2)
shoulders = blend(1.5, egg((C, 28.6, Z - .3), (6.4, 3.0, 3.2)), limb((C, 28, Z), (C, 34, Z + .3), 2.4, 1.9))
hands = [(8.6, 30.6 - TILT, 48.6), (47.4, 30.6 + TILT, 48.6)]
limbs, sleeves, fingers = [], [], []
for s, hand in ((-1, hands[0]), (1, hands[1])):
    shoulder, elbow = (C + s * 5.2, 29.4, Z), (C + s * 12.6, 27.8 + s * TILT * .6, 47.2)
    sleeves.append(blend(1.2, limb(shoulder, elbow, 2.5, 2.1), limb(elbow, (hand[0] - s * 4.0, hand[1] - .5, 48.2), 2.1, 2.3),
                         limb((elbow[0] + s * 2.4, elbow[1] - 1.8, 47.6), (elbow[0] + s * 1.6, elbow[1] - 5.0, 47.2), 1.5, .4)))
    limbs.append(union(limb((hand[0] - s * 4.4, hand[1] - .4, 48.2), hand, 1.0, .9), egg(hand, (1.5, 1.3, 1.5))))
    fingers.append(union(*(curve([(hand[0] + s * a, hand[1] + .7, hand[2] + b), (hand[0] + s * a * 1.7, hand[1] + .1, hand[2] + b * 1.7), (hand[0] + s * a * 1.2, hand[1] - 1.5, hand[2] + b * 1.2)], [.55, .5, .3])
                           for a, b in ((1.0, .9), (1.2, -.4), (.1, 1.3), (-.9, 1.0)))))
head = blend(1.0, egg((C, 36.8, Z + .4), (3.7, 4.0, 3.7)), egg((C, 34.4, Z + 2.4), (2.4, 1.9, 2.1)))
cheeks = twice(limb((25.0, 35.6, Z + 2), (26.6, 34.2, Z + 3.8), .8, .6))
nose = limb((C, 37.0, Z + 3.9), (C, 35.2, Z + 4.6), .55, .85)
band = both(egg((C, 37.4, Z + .4), (4.4, 6.5, 4.5)), block((C, 37.7, Z), (6, 1.0, 6)))
knot = union(limb((C + 2.0, 37.6, Z - 3.6), (C + 4.2, 34.4, Z - 4.6), .8, .5), limb((C + 1.6, 37.6, Z - 3.6), (C + 1.8, 33.4, Z - 4.8), .8, .5))
horns = twice(curve([(25.4, 39.6, Z), (22.4, 41.0, Z + .4), (20.4, 43.6, Z + .2), (20.6, 46.6, Z - .8), (22.4, 49.2, Z - 1.2)], [1.6, 1.5, 1.2, .8, .3]))
fangs = twice(limb((26.6, 33.0, Z + 4.2), (26.4, 35.0, Z + 4.5), .55, .25))
stole = twice(curve([(24.6, 31.2, Z + 2.2), (25.4, 27, Z + 3.7), (24.4, 20, Z + 4.4), (23.4, 13, Z + 5.4), (22.6, 9.6, Z + 6.0)], [.9, .95, .95, 1.0, 1.0]))
feet = twice(union(*(limb((21.6 + a, 1.0, 50.5), (21.4 + a * 1.35, .8, 53.0), 1.0, .7) for a in (-1.8, 0, 1.8))))
claws = twice(union(*(limb((21.4 + a * 1.35, .9, 53.2), (21.4 + a * 1.4, .2, 54.4), .55, .3) for a in (-1.8, 0, 1.8))))
front = half_space((0, 0, 43.4), (0, 0, -1))


class Tile:
    """A corner of the plot, 16 blocks wide, because carving everything at once takes too long."""
    size = 16

    def __init__(self, x, z):
        self.x, self.z = x, z

    def get(self, x, y, z):
        return d.get(x + self.x, y, z + self.z)

    def set(self, x, y, z, block):
        d.set(x + self.x, y, z + self.z, block)


def colossus(tile, parts):
    parts = [(moved(shape, (-tile.x, 0, -tile.z)), material) for shape, material in parts]
    for low in range(1, 51, 10):
        carve(tile, parts, low, min(low + 9, 50))


for tile in (Tile(4, 40), Tile(20, 40), Tile(36, 40)):
    colossus(tile, [(both(minus(union(robe, shoulders, *sleeves), arch), front), "roof"), (both(union(minus(stole, arch)), half_space((0, 0, 40), (0, 0, -1))), "trim"), (knot, BONE),
              (union(head, cheeks, nose, *limbs, feet), "roof"), (band, BONE), (union(horns, fangs, claws, *fingers), BONE)])

# The blindfold has slipped: one eye looks out, and its pupil is a hole
for x, y in ((29, 36), (30, 36), (31, 36), (30, 37), (31, 37)):
    d.clear(x, y, 48, x, y, 51)
    d.set(x, y, 49 if x < 31 else 48, "shroomlight")
d.clear(29, 36, 46, 29, 36, 51)

# ---- The scales
for s, (hx, hy, hz), rim in ((-1, hands[0], 9), (1, hands[1], 17)):
    cx, cz = (8, 48) if s < 0 else (47, 48)
    top = int(hy) - 2
    d.box(cx, top, cz, cx, top + 1, cz, CHAIN)
    d.box(cx - 3, top - 1, cz, cx + 3, top - 1, cz, log("polished_basalt", "x"))
    d.box(cx, top - 1, cz - 3, cx, top - 1, cz + 3, log("polished_basalt", "z"))
    for a, b in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        d.box(cx + a, rim, cz + b, cx + a, top - 2, cz + b, CHAIN)
    d.cylinder(cx, rim - 1, cz, 4.4, rim - 1, "gold_block", inner=3.3)
    d.cylinder(cx, rim - 1, cz, 3.3, rim - 1, None)
    d.cylinder(cx, rim - 2, cz, 3.3, rim - 2, "gilded_blackstone")
    d.cylinder(cx, rim - 3, cz, 1.5, rim - 3, "gilded_blackstone")

# ---- Up between its feet
for i in range(6):
    d.box(25, 0, 53 - i, 30, i, 53 - i, "foundation")
    d.box(25, i + 1, 53 - i, 30, i + 1, 53 - i, stairs("trim", "north"))
d.box(25, 1, 43, 30, 6, 47, "foundation")
d.box(25, 6, 43, 30, 6, 47, BLACK)
d.clear(25, 7, 43, 30, 12, 43)

# ================================================================================================ Inside
# ---- Furniture

def chair(x, y, z, facing, material="wood"):
    """`facing` is where the sitter looks."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(x1, z1, x2, z2, y, material="wood"):
    d.box(x1, y, z1, x2, y, z2, slab(material, top=True))


def counter(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def lamp(x, y, z, block="soul_lantern", drop=0):
    """Hangs under the ceiling whose lowest free layer is y."""
    if drop:
        d.box(x, y - drop + 1, z, x, y, z, CHAIN)
    d.set(x, y - drop, z, block + ("[hanging=true]" if "lantern" in block else ""))


def door(x, y, z, facing, wide=1, tall=3):
    """An open doorway through a wall that is one block thick, with a flat arch."""
    dx, dz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    for w in range(wide):
        d.clear(x + dx * w, y, z + dz * w, x + dx * w, y + tall - 1, z + dz * w)


def candles(x, y, z, colour="red", n=3, lit=True):
    d.set(x, y, z, f"{colour}_candle[candles={n},lit={str(lit).lower()}]")


def panel(x1, z1, x2, z2, y, low, high, tall=5):
    """Tiles and panelling on inner walls, which otherwise show the bare stone of the city."""
    for up in range(tall):
        d.box(x1, y + up, z1, x2, y + up, z2, lambda a, b, c: (low if up == 0 else high) if d.get(a, b, c) in ("wall", "accent") else None)


# ---- Walls that divide the wings, and their stairs, one over the other
for mx in (lambda x: x, lambda x: 55 - x):
    west = mx(0) == 0
    up = "east" if west else "west"
    for level in (0, 6, 12):
        d.box(mx(5), level + 1, 29, mx(12), level + 5, 29, "accent")
        d.box(mx(8), level + 1, 29, mx(9), level + 3, 29, None)
        d.clear(mx(8), level + 1, 29, mx(9), level + 3, 29)
        # wood and floor of the stair hall
        d.box(mx(5), level, 30, mx(12), level, 33, BLACK)
    for level in (0, 6, 12):
        d.flight(mx(6), level + 1, 32 if west else 33, up, 6, width=2, material="trim", under="trim")
    for level in (6, 12):
        d.box(mx(7), level + 1, 31, mx(11), level + 1, 31, "nether_brick_fence")
        d.box(mx(6), level, 31, mx(6), level, 31, BLACK)
        d.set(mx(5), level + 4, 30, "soul_lantern[hanging=true]") if level == 6 else d.set(mx(5), level + 5, 30, "soul_lantern[hanging=true]")
    d.set(mx(12), 5, 30, "soul_lantern[hanging=true]")
    # The turret over the head of the stairs
    d.box(mx(5), 18, 30, mx(12), 18, 31, "flat_roof")
    d.walls(mx(4), 19, 29, mx(13), 23, 34, "wall")
    d.box(mx(8), 19, 29, mx(9), 21, 29, "air")
    d.clear(mx(8), 19, 29, mx(9), 21, 29)
    d.box(mx(12), 19, 34, mx(12), 21, 34, "air")
    d.clear(mx(12), 19, 34, mx(12), 21, 34)
    d.box(mx(4), 23, 29, mx(13), 23, 34, "trim")
    d.box(mx(5), 24, 30, mx(12), 24, 33, "roof")
    d.box(mx(6), 25, 31, mx(11), 25, 32, "roof")
    d.box(mx(8), 26, 31, mx(9), 27, 32, "trim")
    d.box(mx(7), 19, 31, mx(11), 19, 31, "nether_brick_fence")
    for z in (30, 33):
        d.set(mx(4), 21, z, "iron_bars")
    # Doors: from the stairs to the front block, to the pens, the court, and the public gallery
    for level in (0, 6, 12):
        door(mx(12), level + 1, 34, "south" if west else "north")
        d.clear(mx(13), level + 1, 30, mx(13), level + 3, 31)
    d.clear(mx(13), 7, 6, mx(13), 9, 6)
    d.clear(mx(13), 13, 6, mx(13), 15, 6)

# ---- Layer 0: the pens
d.box(14, 0, 4, 41, 0, 33, lambda x, y, z: "blackstone" if (x * 3 + z * 5) % 7 else "nether_bricks")
d.box(22, -2, 12, 33, -2, 23, "foundation")
d.box(22, -2, 12, 33, 6, 23, "foundation")
d.box(23, -1, 13, 32, 2, 22, "lava")
d.clear(23, 3, 13, 32, 5, 22)
for a in (24, 26, 29, 31):
    for x, z in ((a, 12), (a, 23)):
        if not (z == 23 and 26 <= x <= 29):
            d.box(x, 4, z, x, 5, z, "iron_bars")
for z in (14, 16, 19, 21):
    d.box(22, 4, z, 22, 5, z, "iron_bars")
    d.box(33, 4, z, 33, 5, z, "iron_bars")

CELLS = ((5, 8), (10, 13), (15, 18), (20, 23), (25, 28))
for mx in (lambda x: x, lambda x: 55 - x):
    west = mx(0) == 0
    inward, out = ("east", "west") if west else ("west", "east")
    d.box(mx(18), 1, 4, mx(18), 5, 29, "iron_bars")
    d.box(mx(18), 5, 4, mx(18), 5, 29, "foundation")
    for z in (4, 9, 14, 19, 24, 29):
        d.box(mx(14), 1, z, mx(18), 5, z, "foundation")
    for i, (a, b) in enumerate(CELLS):
        d.box(mx(14), 0, a, mx(17), 0, b, "soul_soil")
        d.clear(mx(18), 1, a + 1, mx(18), 2, a + 1)
        kind = i if west else i + 5
        if kind == 0:                                             # A bench of stone and a bowl
            d.box(mx(14), 1, a, mx(14), 1, b, slab("trim"))
            d.set(mx(16), 1, b, "cauldron")
        elif kind == 1:                                           # Someone counted the days, and there were many
            d.box(mx(14), 1, a, mx(14), 4, b, "cracked_nether_bricks")
            d.set(mx(14), 1, b, "chiseled_nether_bricks")
            d.set(mx(15), 1, b, "skeleton_skull[rotation=6]")
            d.set(mx(16), 5, a + 1, CHAIN)
        elif kind == 2:                                           # A cage inside the cage
            for x, z in ((14, a), (14, a + 1), (14, a + 2), (15, a + 2), (16, a + 2), (16, a + 1), (16, a)):
                d.box(mx(x), 1, z, mx(x), 3, z, "iron_bars")
            d.set(mx(15), 1, a, "wither_skeleton_skull[rotation=2]")
        elif kind == 3:                                           # The tunnel that came out in the next cell
            d.set(mx(15), 1, a, "coarse_dirt")
            d.set(mx(14), 1, a, "soul_soil")
            d.set(mx(16), 1, a, slab("trim"))
            d.clear(mx(14), 1, b + 1, mx(14), 2, b + 1)
        elif kind == 4:
            d.box(mx(14), 1, b, mx(16), 1, b, slab("trim"))
            d.set(mx(14), 1, a, "soul_soil")
            d.loot(mx(16), 1, b, "tools", "north")
        elif kind == 5:                                           # First class: carpets, a lamp, a real chair
            d.box(mx(14), 0, a, mx(17), 0, b, RED)
            d.box(mx(14), 1, a, mx(14), 1, a + 1, "nether_wart_block")
            chair(mx(14), 1, b, "north")
            d.set(mx(15), 1, b, "wood_fence")
            candles(mx(15), 2, b, "white", 2)
            d.loot(mx(14), 1, a + 2, "home", out)
        elif kind == 6:                                           # Four chains, one of them short
            for z in (a, a + 1, b):
                d.box(mx(14), 3, z, mx(14), 5, z, CHAIN)
            d.box(mx(14), 1, a + 2, mx(14), 5, a + 2, CHAIN)
        elif kind == 7:                                           # Too low for whoever lives here
            d.box(mx(14), 3, a, mx(16), 3, b, "foundation")
        elif kind == 8:
            d.set(mx(14), 1, a, "cauldron")
            d.box(mx(14), 1, b, mx(15), 1, b, slab("trim"))
            d.set(mx(14), 2, b, "skeleton_skull[rotation=4]")
        else:                                                     # A store: more chains
            d.box(mx(14), 1, a, mx(14), 2, b, "barrel[facing=up]")
            d.set(mx(14), 3, a, "iron_block")
    for z in (7, 17, 27):
        d.set(mx(20), 5, z, "soul_lantern[hanging=true]")

# The pen of the large defendant, who left through the bars
d.box(22, 0, 4, 33, 0, 9, "soul_soil")
d.box(21, 1, 10, 34, 5, 10, "iron_bars")
d.box(21, 1, 4, 21, 5, 10, "foundation")
d.box(34, 1, 4, 34, 5, 10, "foundation")
d.box(21, 5, 10, 34, 5, 10, "foundation")
d.clear(26, 1, 10, 29, 4, 10)
for x, z, a in ((25, 11, "x"), (30, 9, "z"), (28, 9, "x")):
    d.set(x, 1, z, f"iron_chain[axis={a}]")
d.box(22, 1, 5, 24, 1, 8, "bone_block[axis=z]")
d.box(22, 2, 5, 24, 2, 5, "bone_block[axis=x]")
for x in (30, 32):
    d.box(x, 2, 4, x, 5, 4, CHAIN)
    d.set(x, 1, 5, "iron_chain[axis=z]")
d.set(32, 1, 8, "cauldron")

# The south corridor, where one waits to be called: along the wall, no eye contact
d.box(14, 1, 33, 24, 1, 33, slab("trim"))
d.box(31, 1, 33, 41, 1, 33, slab("trim"))
for x in (16, 21, 34, 39):
    d.set(x, 5, 32, "redstone_lamp")
d.set(18, 2, 33, "skeleton_skull[rotation=0]")

# ---- The last stair, up to the bridge and the dock
d.flight(27, 1, 29, "north", 6, width=2, material="trim", under="foundation")
d.box(26, 1, 24, 26, 5, 28, "foundation")
d.box(29, 1, 24, 29, 5, 28, "foundation")

# ---- Layer 6: the court
d.box(14, 6, 4, 41, 6, 33, lambda x, y, z: d.get(x, y, z) and (BLACK if (x // 2 + z // 2) % 2 else "chiseled_polished_blackstone" if (x + z) % 7 == 0 else RED))
d.clear(27, 6, 24, 28, 6, 28)
d.flight(27, 1, 29, "north", 6, width=2, material="trim", under="foundation")
d.box(22, 6, 12, 33, 6, 23, "gilded_blackstone")
d.box(23, 6, 13, 32, 6, 22, GRATE)
d.box(27, 6, 19, 28, 6, 23, BLACK)
d.box(26, 6, 15, 29, 6, 18, "trim")
d.box(26, 0, 15, 29, 5, 18, "foundation")
d.box(27, 0, 16, 28, 5, 17, None)
for x in (27, 28):
    for z in (16, 17):
        for y in range(0, 6):
            d.blocks.pop((x, y, z), None)
            if y <= 2:
                d.set(x, y, z, "lava")
        d.set(x, 6, z, "iron_trapdoor[facing=north,half=top,open=false]")  # The floor of the dock is a trapdoor
d.box(26, 7, 15, 29, 7, 18, lambda x, y, z: "nether_brick_fence" if x in (26, 29) or z in (15, 18) else None)
d.clear(27, 7, 18, 28, 7, 18)
for x in (26, 29):
    d.set(x, 8, 18, "soul_lantern")
    d.set(x, 8, 15, "nether_brick_fence")
    for z in range(19, 23):
        d.set(x, 7, z, f"iron_chain[axis=z]") if z != 22 else d.set(x, 7, z, "nether_brick_fence")
for z in range(24, 30):
    for x in (26, 29):
        d.set(x, 7, z, "nether_brick_fence")
d.set(27, 7, 29, "nether_brick_fence")
d.set(28, 7, 29, "nether_brick_fence")
d.clear(27, 6, 24, 28, 6, 28)
d.flight(27, 1, 29, "north", 6, width=2, material="trim", under="foundation")
d.box(27, 7, 30, 28, 7, 30, "nether_brick_fence")
d.box(26, 7, 30, 29, 7, 30, "nether_brick_fence")
# A rail round the grating, broken where the bridge begins
for x in range(22, 34):
    for z in (12, 23):
        if not (z == 23 and 27 <= x <= 28):
            d.set(x, 7, z, "nether_brick_fence" if x % 3 == 0 or x in (22, 33, 26, 29) else "iron_chain[axis=x]")
for z in range(13, 23):
    for x in (22, 33):
        d.set(x, 7, z, "nether_brick_fence" if z % 3 == 0 else "iron_chain[axis=z]")

# Columns and the ribs of the roof
for z in (9, 14, 19, 24, 29):
    for mx, inward in ((lambda x: x, "east"), (lambda x: 55 - x, "west")):
        out = opposite(inward)
        d.box(mx(14), 7, z, mx(14), 27, z, "trim")
        d.box(mx(15), 7, z, mx(15), 8, z, "trim")
        d.set(mx(15), 9, z, stairs("trim", out))
        d.set(mx(15), 25, z, stairs("trim", out, top=True))
        for i in range(8):
            x, y = 15 + i, 26 + i
            if d.get(mx(x), y, z) is None or d.get(mx(x), y, z).startswith("trim"):
                d.set(mx(x), y, z, "trim")
                d.set(mx(x), y - 1, z, stairs("trim", out, top=True))
        d.set(mx(16), 20, z, "soul_lantern[hanging=true]")
        d.set(mx(16), 21, z, CHAIN)
        d.set(mx(16), 22, z, "trim")
        d.set(mx(15), 22, z, "trim")
    if 9 < z < 29:
        d.box(21, 35, z, 34, 35, z, "trim")
        for x in (22, 33):
            d.set(x, 34, z, "trim")

# Two crowns of light on chains
for z in (14, 24):
    d.box(27, 25, z, 27, 35, z, CHAIN)
    for x in range(23, 32):
        for c in range(z - 4, z + 5):
            r = math.hypot(x - 27, c - z)
            if 3.4 <= r <= 4.4:
                d.set(x, 24, c, "polished_basalt[axis=y]" if (x + c) % 2 else "chiseled_nether_bricks")
                if (x + c) % 2:
                    d.set(x, 25, c, "nether_brick_fence")
                    d.set(x, 23, c, "soul_lantern[hanging=true]")
            elif x == 27 or c == z:
                d.set(x, 24, c, "polished_basalt[axis=%s]" % ("z" if x == 27 else "x"))

# ---- The jury: eight thrones, made to measure for others
SEATS = (10, 15, 20, 25)
for side, mx in enumerate((lambda x: x, lambda x: 55 - x)):
    inward, out = ("east", "west") if side == 0 else ("west", "east")
    for i, z in enumerate(SEATS):
        stone = ("accent", BLACK, "accent", "chiseled_polished_blackstone")[(i + side) % 4]
        tall = (16, 18, 17, 15)[(i + side) % 4]
        d.box(mx(14), 7, z, mx(17), 7, z + 3, "foundation")
        d.box(mx(14), 8, z, mx(16), 8, z + 3, stone)
        d.box(mx(15), 9, z + 1, mx(16), 9, z + 2, "nether_wart_block")
        d.box(mx(14), 9, z, mx(14), tall, z + 3, stone)
        d.box(mx(14), 11, z + 1, mx(14), tall - 1, z + 2, RED if stone != RED else BLACK)
        for a in (z, z + 3):
            d.box(mx(15), 9, a, mx(16), 9, a, stone)
            d.set(mx(16), 10, a, "trim_slab[type=bottom]")
            d.set(mx(15), 10, a, stairs("trim", out))
            d.set(mx(14), tall + 1, a, "trim_wall")
            d.set(mx(14), tall + 2, a, "lightning_rod[facing=up]")
        d.box(mx(14), tall + 1, z + 1, mx(14), tall + 1, z + 2, stairs("trim", out))
        d.box(mx(17), 8, z + 1, mx(17), 8, z + 2, stairs("trim", out))
        what = i + 4 * side
        if what == 1:                                             # For a very small juror
            d.set(mx(16), 10, z + 1, "nether_wart_block")
            d.set(mx(16), 11, z + 1, "nether_wart_block")
            d.set(mx(16), 12, z + 1, "skeleton_skull[rotation=%d]" % (12 if side == 0 else 4))
            d.box(mx(17), 9, z, mx(17), 9, z, "ladder[facing=%s]" % inward)
            d.set(mx(17), 8, z, "ladder[facing=%s]" % inward)
        elif what == 2:
            d.set(mx(15), 10, z + 1, "decorated_pot[facing=%s]" % inward)
        elif what == 4:                                           # Brought a lunch
            d.set(mx(16), 10, z + 2, "barrel[facing=up]")
            d.set(mx(16), 11, z + 2, "flower_pot")
        elif what == 7:                                           # Asleep since the opening speech
            d.box(mx(15), 10, z + 1, mx(15), 10, z + 1, "wither_skeleton_skull[rotation=%d]" % (12 if side == 0 else 4))

# ---- The bench. It leans out over the accused
d.box(14, 12, 4, 41, 12, 7, BLACK)
d.box(14, 7, 8, 41, 13, 8, "accent")
for x in (14, 17, 20, 35, 38, 41):
    d.box(x, 7, 8, x, 13, 8, "trim")
    d.set(x, 7, 9, stairs("trim", "north")) if x not in (14, 41) else None
    d.set(x, 13, 9, stairs("trim", "north", top=True)) if x not in (14, 41) else None
    d.set(x, 14, 8, "soul_lantern")
for x in (15, 16, 18, 19, 36, 37, 39, 40):
    d.set(x, 14, 8, slab("trim"))
    d.set(x, 10, 9, "wither_skeleton_wall_skull[facing=south]" if x in (16, 18, 37, 39) else None)
for y in range(7, 16):
    grow = (y - 7) / 8
    for x in range(21, 35):
        for z in range(8, 14):
            if ((x - 27.5) / (5.2 + 1.6 * grow)) ** 2 + ((z - 7.5) / (1.3 + 2.4 * grow)) ** 2 <= 1:
                face = "gilded_blackstone" if y in (11,) else "trim" if y in (7, 15) else BLACK
                d.set(x, y, z, face)
# Teeth along its lower lip, and two eyes
for x in range(23, 33):
    z = max(c for c in range(8, 14) if d.get(x, 12, c))
    if x % 2:
        d.set(x, 10, z + 1, None)
for x in (25, 26, 29, 30):
    z = max(c for c in range(8, 14) if d.get(x, 13, c))
    d.set(x, 13, z, "shroomlight")
for x in range(24, 32):
    z = max(c for c in range(8, 14) if d.get(x, 11, c))
    d.set(x, 10, z, BONE if x % 2 else "polished_calcite_wall")
    d.set(x, 9, z, "polished_calcite_wall" if x % 2 else None)
d.box(23, 13, 4, 32, 14, 7, BLACK)
d.clear(24, 15, 4, 31, 15, 9)
for x in range(23, 33):
    for z in range(8, 11):
        if d.get(x, 15, z):
            d.set(x, 15, z, slab("wood", top=True))
for i in range(2):
    for x, facing in ((21 + i, "east"), (34 - i, "west")):
        d.box(x, 13 + i, 5, x, 13 + i, 6, stairs("trim", facing))
        if i:
            d.box(x, 13, 5, x, 13, 6, BLACK)
# The highest chair, under the eye
d.box(26, 15, 4, 29, 15, 5, "accent")
d.box(27, 16, 5, 28, 16, 5, "nether_wart_block")
d.box(26, 16, 4, 29, 18, 4, "accent")
for x in (26, 29):
    d.set(x, 16, 5, "gold_block")
    d.set(x, 19, 4, "trim_wall")
    d.set(x, 20, 4, "lightning_rod[facing=up]")
# A gavel for two hands, and the lever that opens the dock
d.box(29, 16, 9, 31, 16, 9, "polished_basalt[axis=x]")
d.set(30, 16, 8, "wood_beam[axis=z]")
d.set(30, 15, 8, slab("wood", top=True))
d.set(25, 16, 9, "lever[face=floor,facing=north]")
candles(24, 16, 8, "red", 4)
# The lesser judges
for x in (17, 38):
    chair(x, 13, 6, "south")
    d.set(x - 1, 13, 6, "accent")
    d.set(x + 1, 13, 6, "accent")
    d.box(x - 1, 14, 5, x + 1, 15, 5, "accent")
    d.box(x - 1, 13, 5, x + 1, 13, 5, "accent")

# Under the bench: exhibits, all of them still to be labelled
d.box(14, 6, 4, 41, 6, 7, "floor")
for x in range(17, 40, 5):
    d.box(x, 7, 4, x, 8, 4, "barrel[facing=south]")
    d.set(x, 9, 4, "wood_shelf[facing=south]")
    d.set(x + 1, 7, 4, "wood_shelf[facing=south]")
for x, block in ((19, "bell[attachment=floor,facing=south]"), (22, "chipped_anvil[facing=east]"), (24, "dragon_head[rotation=0]"), (29, "lodestone"),
                 (31, "respawn_anchor[charges=0]"), (34, "decorated_pot"), (36, "creeper_head[rotation=1]")):
    d.set(x, 7, 4, "chiseled_polished_blackstone")
    d.set(x, 8, 4, block)
d.loot(26, 7, 4, "armory", "south")
for x in (18, 27, 36):
    lamp(x, 11, 6)

# ---- For the public: benches, and the desks of both parties
for x1, x2 in ((19, 24), (31, 36)):
    for z in (25, 27):
        for x in range(x1, x2 + 1):
            chair(x, 7, z, "north")
# The prosecution
d.box(18, 6, 10, 20, 6, 11, "gilded_blackstone")
d.box(19, 7, 11, 21, 7, 11, slab("wood", top=True))
d.set(19, 7, 11, "wood")
d.set(21, 7, 11, "wood")
d.set(19, 8, 11, "barrel[facing=up]")
d.set(20, 8, 11, "barrel[facing=up]")
d.set(20, 9, 11, "barrel[facing=up]")
candles(21, 8, 11, "red", 3)
chair(20, 7, 10, "south")
# The defence: a stool, facing a pillar
d.set(37, 7, 11, slab("wood"))
d.set(36, 7, 11, "wood_fence")
d.set(36, 8, 11, "flower_pot")

# ---- The public gallery
d.box(14, 12, 29, 41, 12, 33, "floor")
d.box(14, 12, 29, 41, 12, 29, "trim")
d.box(14, 11, 28, 41, 11, 28, None)
for x in range(15, 41):
    d.set(x, 13, 29, "trim_wall" if x % 4 == 0 else "iron_chain[axis=x]")
    if d.get(x, 11, 29) is None:
        d.set(x, 11, 29, stairs("trim", "south", top=True) if x % 5 else "trim")
for x in (19, 24, 31, 36):
    d.box(x, 7, 29, x, 12, 29, "trim")
for x1, x2 in ((15, 19), (22, 33), (36, 40)):
    for x in range(x1, x2 + 1):
        chair(x, 13, 31, "north") if x not in (15, 16, 39, 40) else None
d.box(17, 13, 33, 18, 13, 33, slab("trim"))
for x in (17, 27, 38):
    lamp(x, 11, 31, "redstone_lamp")

# High on the wall behind them, the arms of the court: a pair of scales in gold, which have never been level
for x in (18, 23, 32, 37):
    d.box(x, 13, 33, x, 26, 33, "trim")
for x in range(24, 32):
    d.box(x, 17, 34, x, 26, 34, "accent")
d.box(24, 16, 33, 31, 16, 33, stairs("trim", "south", top=True))
d.box(27, 17, 33, 28, 25, 33, "gold_block")
d.set(27, 26, 33, BONE)
d.set(28, 26, 33, BONE)
for x, y in ((24, 23), (25, 23), (26, 24), (29, 24), (30, 25), (31, 25)):
    d.set(x, y, 33, "gold_block")
for x, y, low in ((24, 22, 19), (31, 24, 22)):
    d.box(x, low, 33, x, y, 33, CHAIN)
    d.box(x - (x > 27), low - 1, 33, x + (x < 27), low - 1, 33, "gilded_blackstone")

# ---- The entrance hall
d.clear(25, 7, 34, 30, 11, 34)
d.box(24, 7, 35, 24, 11, 35, "trim")
d.box(31, 7, 35, 31, 11, 35, "trim")
d.box(24, 11, 35, 31, 11, 35, "trim")
d.set(25, 11, 34, stairs("trim", "west", top=True))
d.set(30, 11, 34, stairs("trim", "east", top=True))
d.box(8, 6, 35, 47, 6, 42, lambda x, y, z: BLACK if (x + z) % 2 else "nether_bricks")
d.box(26, 6, 35, 29, 6, 46, RED)
for x in (16, 39):
    d.box(x, 7, 35, x, 11, 42, "accent")
# More queue, on the west side: in at the front, out at the ticket machine
for i, x in enumerate((18, 20, 22)):
    a, b = (35, 41) if i % 2 else (36, 42)
    for z in range(a, b + 1):
        d.set(x, 7, z, "nether_brick_fence" if z in (a, b) or z == (a + b) // 2 else "iron_chain[axis=z]")
d.set(17, 7, 35, "chiseled_polished_blackstone")
d.set(17, 8, 35, "observer[facing=south]")
# The east side: benches for those who hold a ticket, and the only machine for coffee
for z in (36, 38, 40):
    for x in range(33, 38):
        chair(x, 7, z, "south")
d.set(38, 7, 42, "chiseled_polished_blackstone")
d.set(38, 8, 42, "brewing_stand")
d.set(37, 7, 42, "cauldron")
for x, z in ((20, 38), (35, 38), (27, 36), (27, 40)):
    lamp(x, 11, z, "lantern" if x == 27 else "redstone_lamp", 1 if x == 27 else 0)
# Tickets: three windows, two of them never open
d.clear(16, 7, 41, 16, 9, 41)
for z, shut in ((36, True), (38, False)):
    d.set(16, 8, z, "iron_bars" if shut else None)
    d.set(16, 9, z, "iron_bars" if shut else None)
    if not shut:
        d.clear(16, 8, z, 16, 9, z)
        d.set(16, 8, z, "wood_trapdoor[facing=east,half=bottom,open=false]")
counter(15, 35, 15, 39, 7, "east")
chair(14, 7, 38, "east")
d.box(8, 7, 35, 10, 9, 35, "barrel[facing=south]")
d.loot(8, 7, 37, "office", "east")
d.set(8, 7, 39, "crafter[orientation=east_up]")
table(10, 40, 12, 41, 7)
chair(11, 7, 39, "south")
candles(10, 8, 41, "white", 2)
lamp(12, 11, 38, "redstone_lamp")
# East: the usher's room, with a rack for tails
d.clear(39, 7, 41, 39, 9, 41)
for x in range(42, 47):
    d.set(x, 9, 42, "tripwire_hook[facing=north]")
    if x % 2:
        d.set(x, 7, 42, slab("wood"))
d.box(47, 7, 37, 47, 7, 40, "nether_wart_block")
d.set(47, 8, 37, "lantern")
table(43, 38, 44, 38, 7)
chair(43, 7, 37, "south")
chair(44, 7, 39, "north")
d.set(41, 7, 35, "loom[facing=south]")
d.set(42, 7, 35, "decorated_pot")
lamp(43, 11, 38, "redstone_lamp")

# ---- Layer 12 of the front: the foyer of the gallery
for x in (20, 34):
    d.clear(x, 13, 34, x + 1, 15, 34)
d.box(8, 12, 35, 47, 12, 42, lambda x, y, z: "floor" if x < 16 or x > 39 else BLACK if (x // 2 + z // 2) % 2 else RED)
for x in (16, 39):
    d.box(x, 13, 35, x, 17, 42, "accent")
    d.clear(x, 13, 39, x, 15, 40)
# Former presidents of the court, in stone
for i, x in enumerate((19, 22, 25, 30, 33, 36)):
    d.set(x, 13, 42, "accent")
    d.set(x, 14, 42, ("wither_skeleton_skull", "skeleton_skull", "piglin_head", "wither_skeleton_skull", "creeper_head", "skeleton_skull")[i] + "[rotation=8]")
counter(25, 36, 30, 36, 13, "north")
d.set(26, 14, 36, "brewing_stand")
d.set(28, 14, 36, "flower_pot")
d.set(29, 14, 36, "flower_pot")
d.set(27, 13, 35, "smoker[facing=south]")
d.set(29, 13, 35, "barrel[facing=south]")
for x in (20, 27, 35):
    lamp(x, 17, 39, "lantern", 1)
# West, the scribes; east, what people left behind
for z in (36, 38, 41):
    table(10, z, 11, z, 13)
    chair(12, 13, z, "west")
    candles(10, 14, z, "white", 1 + z % 3)
d.box(8, 13, 35, 8, 15, 37, "barrel[facing=east]")
d.loot(8, 13, 42, "books", "east")
lamp(12, 17, 39, "redstone_lamp")
for z in (35, 37, 39, 41):
    d.set(47, 13, z, "barrel[facing=west]")
    d.set(47, 14, z, "wood_shelf[facing=west]")
    d.set(47, 15, z, "barrel[facing=west]")
    d.set(44, 13, z, "barrel[facing=up]" if z % 4 == 1 else "decorated_pot")
d.set(42, 13, 35, "lectern[facing=south]")
d.set(43, 13, 35, "bell[attachment=floor,facing=south]")
d.loot(46, 13, 42, "home", "north")
lamp(43, 17, 38, "redstone_lamp")

# ---- Layer 18: the winch room, where the scales are helped along
d.box(18, 18, 35, 37, 18, 42, "floor")
d.box(18, 22, 40, 37, 22, 40, "polished_basalt[axis=x]")
for x in (20, 27, 35):
    d.box(x, 19, 40, x, 21, 40, "trim")
for x in (22, 23, 24, 31, 32):
    d.set(x, 22, 40, "chiseled_copper")
    d.set(x, 23, 40, slab("cut_copper"))
    d.set(x, 21, 40, slab("cut_copper", top=True))
# Two wheels with teeth, and the weights: seven on one side, none on the other
for cx in (22, 32):
    for a in range(-3, 4):
        for b in range(-3, 4):
            r = math.hypot(a, b)
            if 1.6 <= r <= 2.6 or (r > 2.6 and (a == 0 or b == 0)):
                d.set(cx + a, 22 + b, 37, "cut_copper") if 22 + b > 18 else None
    d.set(cx, 22, 37, "copper_block")
    d.box(cx, 22, 38, cx, 22, 39, "polished_basalt[axis=z]")
for i, x in enumerate((29, 29, 30)):
    d.set(29 + i % 2, 19 + i // 2, 42, "iron_block")
d.box(18, 19, 42, 21, 20, 42, "iron_block")
d.box(18, 21, 42, 19, 21, 42, "iron_block")
for x in (19, 36):
    d.box(x, 23, 40, x, 26, 40, CHAIN)
d.set(25, 19, 39, "lever[face=floor,facing=north]")
chair(25, 19, 37, "south")
d.set(26, 19, 37, "wood_fence")
d.set(26, 20, 37, "flower_pot")
d.loot(37, 19, 42, "tools", "west")
lamp(27, 26, 37, "lantern", 1)
d.box(38, 19, 38, 38, 21, 38, None)
d.clear(38, 19, 38, 38, 21, 38)

# ---- Up inside the colossus
d.clear(27, 19, 43, 28, 21, 43)
d.box(26, 18, 44, 29, 18, 46, BLACK)
d.clear(27, 19, 44, 28, 34, 46)
d.box(27, 19, 47, 28, 34, 47, "roof")
d.box(26, 19, 44, 26, 34, 46, "roof")
d.box(29, 19, 44, 29, 34, 46, "roof")
d.box(27, 22, 43, 28, 34, 43, "roof")
d.box(27, 34, 44, 28, 34, 46, "roof")
d.box(27, 19, 46, 27, 34, 46, "ladder[facing=north]")
d.box(26, 34, 44, 30, 34, 47, lambda x, y, z: None if (x, z) == (27, 46) else BLACK)
d.clear(26, 35, 44, 30, 37, 47)
d.box(25, 35, 43, 31, 38, 43, "roof")
d.clear(29, 36, 46, 29, 36, 51)
d.set(26, 35, 44, "soul_lantern")
d.loot(30, 35, 44, "treasure", "south")
d.set(29, 35, 48, "roof")

# ================================================================================================ The wings
# ---- West, layer 0: intake. A gate for carts, a desk, and lockers for what they carried
d.box(5, 0, 5, 12, 0, 28, "cobbles")
d.box(5, 1, 16, 12, 5, 16, "accent")
d.clear(10, 1, 16, 11, 3, 16)
d.clear(4, 1, 20, 4, 4, 21)
d.clear(3, 1, 19, 3, 1, 22)
d.box(3, 1, 19, 3, 1, 19, "trim")
d.box(3, 1, 22, 3, 1, 22, "foundation")
d.box(3, 0, 20, 0, 0, 21, "cobbles")
counter(8, 23, 8, 26, 1, "west", "trim")
d.set(8, 2, 24, "bell[attachment=floor,facing=west]")
candles(8, 2, 26, "white", 2)
chair(9, 1, 25, "west")
for z in range(23, 28):
    for y in (1, 2, 3):
        d.set(12, y, z, "barrel[facing=west]" if (z + y) % 3 else "wood_shelf[facing=west]")
d.loot(12, 1, 22, "home", "west")
d.set(5, 1, 18, "cauldron")
d.set(6, 1, 18, "cauldron")
d.set(5, 1, 17, "cauldron")
for z in (24, 26):
    d.box(5, 4, z, 5, 5, z, CHAIN)
lamp(8, 5, 20)
lamp(10, 5, 25, "redstone_lamp")
# The guards: a table, a stove, stone bunks, and a kennel
for z in (6, 9, 12):
    d.box(5, 1, z, 5, 1, z + 1, slab("trim"))
    d.box(5, 3, z, 5, 3, z + 1, slab("trim"))
    d.set(5, 2, z + 2, "nether_brick_fence")
table(8, 10, 9, 12, 1)
for z in (10, 12):
    chair(7, 1, z, "east")
    chair(10, 1, z, "west")
d.set(8, 2, 11, "flower_pot")
candles(9, 2, 10, "white", 3)
d.set(12, 1, 11, "blast_furnace[facing=west]")
d.set(12, 1, 12, "barrel[facing=up]")
d.loot(12, 1, 14, "armory", "west")
for x in (9, 10, 11, 12):
    d.box(x, 1, 7, x, 2, 7, "iron_bars")
d.clear(9, 1, 7, 9, 2, 7)
d.box(9, 0, 5, 12, 0, 6, "soul_sand")
d.set(12, 1, 5, "bone_block[axis=x]")
d.set(11, 1, 5, "bone_block[axis=x]")
lamp(8, 5, 11, "lantern")

# ---- West, layer 6: the prosecution has a hall, the defence a cupboard
d.box(5, 7, 16, 12, 11, 16, "accent")
d.clear(11, 7, 16, 11, 9, 16)
d.box(5, 6, 17, 12, 6, 28, lambda x, y, z: RED if 6 <= x <= 10 and 18 <= z <= 27 else BLACK)
d.box(6, 7, 20, 9, 7, 21, slab("wood", top=True))
for x, z in ((6, 20), (9, 20), (6, 21), (9, 21)):
    d.set(x, 7, z, "wood")
d.box(7, 7, 18, 8, 7, 18, stairs("trim", "north"))
d.box(6, 7, 17, 9, 11, 17, "chiseled_polished_blackstone")
d.box(7, 8, 17, 8, 10, 17, "gold_block")
d.box(6, 7, 18, 6, 8, 18, "trim")
d.box(9, 7, 18, 9, 8, 18, "trim")
candles(6, 8, 20, "red", 4)
candles(9, 8, 20, "red", 4)
d.set(7, 8, 21, "raw_gold_block")
d.set(8, 8, 21, slab("wood"))
d.set(7, 7, 24, slab("trim"))                                    # The visitor's seat is rather low
d.box(12, 7, 21, 12, 10, 27, lambda x, y, z: "barrel[facing=west]" if (y + z) % 4 else "chiseled_nether_bricks")
for z in (22, 25):
    d.set(5, 7, z, "decorated_pot")
d.loot(5, 7, 27, "office", "east")
lamp(8, 11, 23, "lantern", 1)
d.box(5, 7, 12, 10, 11, 12, "accent")
d.box(8, 7, 13, 8, 11, 15, "accent")
d.clear(8, 7, 14, 8, 8, 14)
d.box(5, 9, 12, 8, 9, 16, None)
d.set(5, 7, 13, "barrel[facing=up]")
d.set(5, 8, 13, "flower_pot")
d.set(6, 7, 13, "wood_fence")
d.set(6, 8, 13, "wood_pressure_plate")
d.set(7, 7, 13, slab("wood"))
d.set(5, 7, 15, "cauldron")
# The clerk of the exhibits, by the door to the store under the bench
counter(5, 9, 9, 9, 7, "south")
d.set(6, 8, 9, "grindstone[face=floor,facing=south]")
d.set(8, 8, 9, "wood_pressure_plate")
chair(7, 7, 8, "south")
for z in (5, 6):
    d.box(5, 7, z, 5, 9, z, "barrel[facing=east]")
d.box(8, 7, 5, 11, 7, 5, "barrel[facing=south]")
d.set(9, 8, 5, "decorated_pot")
lamp(9, 11, 7, "redstone_lamp")
lamp(11, 11, 13, "redstone_lamp")

# ---- West, layer 12: the jury decides, or eats
d.box(5, 13, 13, 12, 17, 13, "accent")
d.clear(9, 13, 13, 10, 15, 13)
d.box(5, 12, 14, 12, 12, 28, lambda x, y, z: BLACK if x in (5, 12) or z in (14, 28) else RED)
d.box(8, 14, 17, 9, 14, 25, "wood")
for z in (17, 21, 25):
    d.box(8, 13, z, 9, 13, z, "wood_beam[axis=y]")
for i, z in enumerate((17, 20, 23, 25)):                          # Chairs for giants; the table reaches the chin of a man
    for x, facing in ((6, "east"), (11, "west")):
        if (i, x) == (2, 11):
            chair(x, 13, z, facing)                               # except this one
        else:
            d.set(x, 13, z, "accent")
            d.set(x, 14, z, stairs("trim", opposite(facing)))
            d.set(x + (-1 if x == 6 else 1), 14, z, "accent")
            d.set(x + (-1 if x == 6 else 1), 13, z, "accent")
            d.set(x + (-1 if x == 6 else 1), 15, z, "trim_wall")
for i, z in enumerate(range(17, 26, 2)):
    d.set(8 + i % 2, 15, z, "flower_pot" if i % 2 else "skeleton_skull[rotation=5]" if i == 2 else "red_candle[candles=3,lit=true]")
d.set(5, 13, 15, "polished_blackstone")                           # Two urns for the vote. One has no slot
d.set(5, 14, 15, "decorated_pot")
d.set(7, 13, 15, "polished_blackstone")
d.set(7, 14, 15, "gold_block")
d.set(12, 13, 27, "smoker[facing=west]")
d.set(12, 13, 26, "barrel[facing=west]")
d.loot(12, 13, 15, "kitchen", "west")
lamp(8, 17, 19, "soul_lantern", 1)
lamp(8, 17, 24, "soul_lantern", 1)
# The robing room: hooks, mirrors, a wall of wardrobes
for z in range(7, 12):
    d.box(5, 13, z, 5, 15, z, "wood" if z % 2 else "wood_shelf[facing=east]")
for x in (6, 8, 11):
    d.set(x, 15, 12, "tripwire_hook[facing=north]")
d.box(8, 13, 9, 9, 13, 9, slab("trim"))
d.set(12, 13, 9, "tinted_glass")
d.set(12, 14, 9, "tinted_glass")
d.set(12, 13, 11, "decorated_pot")
lamp(8, 17, 8, "lantern")

# ---- East, layer 0: appeals, and the exits
d.box(43, 0, 5, 50, 0, 28, lambda x, y, z: BLACK if (x + z) % 2 else "nether_bricks")
d.box(43, 1, 17, 50, 5, 17, "accent")
d.clear(44, 1, 17, 45, 3, 17)
# The window for appeals is shut. Behind it they are kept, unopened, up to the ceiling
d.box(46, 1, 23, 50, 5, 23, "accent")
d.box(46, 1, 18, 46, 5, 23, "accent")
d.box(46, 2, 20, 46, 3, 21, "iron_bars")
d.set(46, 1, 20, stairs("trim", "east", top=True))
d.set(45, 1, 20, stairs("trim", "east", top=True))
d.set(45, 1, 21, stairs("trim", "east", top=True))
d.box(48, 1, 18, 50, 4, 22, lambda x, y, z: "barrel[facing=west]" if (x * 3 + y + z * 5) % 4 else "chiseled_nether_bricks")
d.box(48, 1, 20, 48, 3, 22, None)
d.clear(47, 1, 18, 47, 4, 22)
d.clear(48, 1, 21, 48, 3, 22)
d.clear(46, 1, 22, 46, 2, 22)
d.set(48, 1, 18, "blast_furnace[facing=west]")                   # And what became of the rest
d.loot(48, 1, 22, "office", "west")
for z in (25, 27):
    for x in range(47, 50):
        chair(x, 1, z, "north")
d.set(48, 2, 27, "skeleton_skull[rotation=8]")
d.set(48, 1, 27, slab("trim"))
d.set(43, 1, 25, "decorated_pot")
lamp(45, 5, 20, "redstone_lamp")
lamp(47, 5, 25, "redstone_lamp")
# Three doors: the innocent, the guilty, and those who appealed. They lead to the same room
d.box(43, 1, 11, 50, 5, 11, "accent")
for x, colour, wood in ((44, "white_terracotta", "birch"), (47, "red_terracotta", "crimson"), (49, "gray_terracotta", "warped")):
    d.box(x - 1, 1, 11, x + 1, 4, 11, colour) if x != 49 else d.box(x, 1, 11, x + 1, 4, 11, colour)
    d.clear(x, 1, 11, x, 2, 11)
    d.door(x, 1, 11, "north", "crimson" if wood == "birch" else wood, open=x == 47)
d.box(43, 1, 5, 50, 1, 5, None)
d.box(45, 0, 6, 48, 0, 8, "gilded_blackstone")
d.box(46, -1, 6, 47, -1, 8, "foundation")
d.box(46, 0, 6, 47, 0, 7, "magma_block")
d.box(46, 1, 6, 47, 1, 7, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(45, 1, 6, "nether_brick_fence")
d.set(48, 1, 6, "nether_brick_fence")
d.clear(51, 1, 8, 51, 3, 9)
d.clear(52, 1, 8, 52, 1, 9)
d.set(43, 1, 13, slab("trim"))
d.set(43, 1, 14, slab("trim"))
d.set(43, 1, 15, slab("trim"))
d.set(50, 1, 15, "lectern[facing=west]")
lamp(47, 5, 14, "redstone_lamp")
lamp(47, 5, 9)

# ---- East, layer 6: precedents, all of them guilty
d.box(43, 7, 14, 50, 11, 14, "accent")
d.clear(46, 7, 14, 47, 9, 14)
for z in (17, 20, 23, 26):
    d.box(48, 7, z, 50, 10, z, lambda x, y, z: "chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true]" % ("south" if z % 2 else "north") if (x + y + z) % 3 else "barrel[facing=south]")
for z in (18, 21, 25):
    table(43, z, 44, z, 7)
    chair(45, 7, z, "west")
    candles(43, 8, z, "white", 1 + z % 4)
d.set(46, 7, 27, "lectern[facing=north]")
d.loot(50, 7, 28, "books", "west")
for z in (18, 24):
    lamp(46, 11, z, "lantern", 1)
# The clerks' room with a telegraph to nowhere
for x in (44, 48):
    table(x, 9, x + 1, 9, 7)
    chair(x, 7, 10, "north")
    d.set(x + 1, 8, 9, "wood_pressure_plate")
d.box(50, 7, 5, 50, 9, 8, "barrel[facing=west]")
d.set(47, 7, 5, "chiseled_polished_blackstone")
d.set(47, 8, 5, "brewing_stand")
d.set(46, 7, 5, "cauldron")
d.set(50, 7, 12, "decorated_pot")
lamp(47, 11, 9, "redstone_lamp")

# ---- East, layer 12: the president of the court at home
d.box(43, 13, 14, 50, 17, 14, "accent")
d.clear(46, 13, 14, 47, 15, 14)
d.box(43, 12, 15, 50, 12, 28, lambda x, y, z: "gilded_blackstone" if x in (43, 50) or z in (15, 28) else RED)
d.box(43, 13, 19, 43, 17, 23, BLACK)                              # The hearth
d.box(43, 13, 20, 43, 14, 22, "netherrack")
d.box(44, 12, 20, 44, 12, 22, "netherrack")
d.box(44, 13, 20, 44, 13, 22, "fire")
for z in (19, 23):
    d.box(44, 13, z, 44, 15, z, "trim")
d.box(44, 16, 19, 44, 16, 23, "trim")
d.box(44, 13, 20, 44, 13, 22, "fire")
d.set(45, 17, 21, None)
d.set(44, 17, 21, "wither_skeleton_skull[rotation=12]")
table(47, 25, 49, 25, 13)
d.set(47, 13, 25, "wood")
d.set(49, 13, 25, "wood")
candles(47, 14, 25, "red", 4)
d.set(49, 14, 25, "gold_block")
d.box(48, 13, 27, 48, 13, 27, stairs("trim", "south"))
d.box(47, 13, 28, 49, 16, 28, "chiseled_polished_blackstone")
d.box(48, 13, 20, 49, 13, 22, "nether_wart_block")                # Where a tail can hang over the edge
d.box(50, 13, 20, 50, 14, 22, stairs("trim", "east"))
d.box(50, 13, 16, 50, 15, 18, "barrel[facing=west]")
d.loot(48, 13, 15, "treasure", "south")
lamp(47, 17, 18, "soul_lantern", 1)
lamp(47, 17, 24, "soul_lantern", 1)
# The other judges sleep in cages hung with chain
for z in (7, 10):
    d.box(49, 13, z, 50, 13, z + 1, "soul_soil")
    for a, b in ((49, z), (49, z + 1)):
        d.box(a, 14, b, a, 17, b, "iron_chain[axis=y]") if b == z else None
    d.set(48, 13, z, slab("trim"))
d.set(43, 13, 10, "wood")
d.set(43, 14, 10, "flower_pot")
d.set(43, 13, 11, "cauldron")
chair(44, 13, 12, "north")
d.set(43, 13, 12, "wood_fence")
candles(43, 14, 12, "white", 2)
lamp(46, 17, 9, "lantern")

# ================================================================================================ Under the entrance hall
d.box(8, 0, 35, 47, 0, 42, "cobbles")
d.box(24, 1, 35, 24, 5, 42, "foundation")
d.box(31, 1, 35, 31, 5, 42, "foundation")
d.box(25, 1, 39, 30, 5, 43, "foundation")
for x in (24, 31):
    d.clear(x, 1, 36, x, 3, 37)
# West: the kennels of the guard, and their stores
for x in (10, 14, 18):
    d.box(x, 1, 39, x + 3, 2, 39, "iron_bars")
    d.box(x, 1, 40, x, 3, 42, "foundation")
    d.clear(x + 2, 1, 39, x + 2, 2, 39)
    d.box(x + 1, 0, 40, x + 3, 0, 42, "soul_sand")
    d.set(x + 1, 1, 42, "bone_block[axis=x]" if x != 14 else "skeleton_skull[rotation=7]")
d.box(22, 1, 39, 22, 3, 42, "foundation")
d.box(10, 3, 39, 22, 3, 39, "foundation")
d.box(17, 1, 35, 20, 1, 35, "barrel[facing=up]")
d.box(18, 2, 35, 19, 2, 35, "barrel[facing=up]")
for x in (15, 21):
    lamp(x, 5, 37)
# East: a room for the plaintiffs with a very long memory, and the way in from the second queue
d.clear(40, 1, 43, 41, 3, 43)
d.clear(40, 1, 44, 41, 3, 44)
d.box(36, 1, 35, 36, 5, 42, "accent")
d.clear(36, 1, 36, 36, 3, 37)
for i, z in enumerate((36, 38, 40)):
    a, b = (38, 45) if i % 2 else (40, 47)
    if i:
        for x in range(a, b + 1):
            d.set(x, 1, z, "nether_brick_fence" if x in (a, b) or x % 3 == 0 else "iron_chain[axis=x]")
d.box(47, 1, 35, 47, 1, 37, slab("trim"))
lamp(42, 5, 37, "redstone_lamp")
lamp(42, 5, 41, "redstone_lamp")
# Lavatories
for z in (39, 41):
    d.set(32, 1, z, "cauldron")
    d.box(32, 1, z + 1 if z < 41 else 42, 33, 3, z + 1 if z < 41 else 42, "wood") if z < 41 else None
d.set(35, 1, 42, "cauldron")
d.set(34, 5, 38, "redstone_lamp")
for x in (26, 29):
    d.set(x, 5, 36, "redstone_lamp")
d.set(25, 1, 38, "barrel[facing=up]")
d.set(30, 1, 38, "decorated_pot")

# ================================================================================================ Colours for the rooms
for x1, z1, x2, z2 in ((17, 34, 38, 34), (16, 35, 16, 42), (39, 35, 39, 42)):
    panel(x1, z1, x2, z2, 7, "gilded_blackstone", "quartz_bricks")            # The entrance hall
    panel(x1, z1, x2, z2, 13, BLACK, "waxed_weathered_cut_copper")            # The foyer, and the back of the gallery
panel(14, 34, 41, 34, 7, "gilded_blackstone", "quartz_bricks")
panel(14, 34, 41, 34, 13, BLACK, "waxed_weathered_cut_copper")
panel(13, 17, 13, 28, 7, "gilded_blackstone", "purpur_block")                 # The prosecution
panel(5, 16, 12, 16, 7, "gilded_blackstone", "purpur_block")
panel(5, 29, 12, 29, 7, "gilded_blackstone", "purpur_block")
panel(42, 5, 42, 28, 7, BLACK, "dark_prismarine")                             # Precedents
panel(43, 14, 50, 14, 7, BLACK, "dark_prismarine")
panel(43, 29, 50, 29, 7, BLACK, "dark_prismarine")
panel(13, 5, 13, 28, 13, "stripped_warped_stem", "warped_planks", 3)          # The jury
panel(5, 13, 12, 13, 13, "stripped_warped_stem", "warped_planks")
panel(5, 29, 12, 29, 13, "stripped_warped_stem", "warped_planks")
panel(42, 5, 42, 28, 13, BLACK, "waxed_cut_copper", 3)                        # The president
panel(43, 14, 50, 14, 13, BLACK, "waxed_cut_copper")
panel(43, 29, 50, 29, 13, BLACK, "waxed_cut_copper")
panel(5, 16, 12, 16, 1, "polished_basalt", "calcite")                         # Intake, scrubbed twice a century
panel(5, 29, 12, 29, 1, "polished_basalt", "calcite")
panel(43, 11, 50, 29, 1, "polished_basalt", "calcite")                        # Appeals
panel(36, 35, 36, 42, 1, "polished_basalt", "calcite")

# ================================================================================================ The forecourt
for x in range(56):
    for z in range(44, 56):
        if d.get(x, 0, z) == "paving" and (x % 6 == 3 or z == 54):
            d.set(x, 0, z, "paving_2")
d.box(24, 0, 54, 31, 0, 55, RED)
# The queues: 'please have your sins ready'
for mx in (lambda x: x, lambda x: 55 - x):
    for i, z in enumerate((53, 51, 49, 47)):
        a, b = (1, 15) if i % 2 == 0 else (3, 17)
        for x in range(a, b + 1):
            if d.get(mx(x), 1, z) is None:
                d.set(mx(x), 1, z, "trim_wall" if x in (a, b) or x % 4 == 1 else "iron_chain[axis=x]")
        d.set(mx(a if i % 2 else b), 2, z, "soul_lantern" if i in (0, 3) else None)
    for z in range(46, 54):
        d.set(mx(0), 1, z, "trim_wall" if z in (46, 50, 53) else "iron_chain[axis=z]")
        if d.get(mx(18), 1, z) is None:
            d.set(mx(18), 1, z, "iron_chain[axis=z]")
    d.set(mx(0), 1, 47, "trim_wall")
# One who nearly made it, one who sat down
d.set(7, 1, 50, slab("trim"))
d.set(7, 2, 50, None)
d.set(15, 1, 45, "skeleton_skull[rotation=1]")
# The window at the end of the first queue: shut
d.box(13, 2, 43, 14, 3, 43, "iron_bars")
d.box(13, 1, 44, 14, 1, 44, stairs("trim", "north", top=True))
# Braziers by the stair
for x in (18, 37):
    d.box(x, 1, 54, x, 1, 54, "trim")
    d.set(x, 2, 54, "soul_soil")
    d.set(x, 3, 54, "soul_fire")
# Side and back yards
for mx in (lambda x: x, lambda x: 55 - x):
    for z in range(5, 34):
        if (z % 6) in (0, 1, 2) and d.get(mx(1), 1, z) is None and mx(z) not in ():
            d.set(mx(1), 0, z, "grass")
            if z % 6 == 1 and not 19 <= z <= 22 and not (z in (7, 8, 9) and mx(0)):
                d.set(mx(1), 1, z, "crimson_roots" if z % 4 else "crimson_fungus")
for x in (10, 21, 34, 45):
    d.set(x, 1, 0, "trim")
    d.set(x, 2, 0, "trim_wall")
    d.set(x, 3, 0, "soul_lantern")
# What lies in the pans: bribes on one side, a single candle on the other
for x, z in ((8, 48), (7, 48), (8, 47), (9, 49), (6, 47), (9, 47), (7, 50)):
    d.set(x, 8, z, "raw_gold_block" if (x + z) % 2 else "gold_block")
d.set(8, 9, 48, "gold_block")
d.set(7, 9, 48, "decorated_pot")
d.loot(9, 8, 48, "treasure", "south")
candles(47, 16, 48, "white", 1)
d.save()
