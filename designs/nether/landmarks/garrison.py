"""Legion barracks: the fortress of an infernal legion, with a horned skull for a gatehouse.

  South   a moat of lava and a bridge into the jaws of the gatehouse; the winch room looks out through its eyes
  Middle  the parade ground, every soldier's place marked on the paving; banners; the reviewing stand with the war drum
  North   dormitory | officers' tower: orderly room, trophy hall, map room, the general upstairs, a claw that holds a fire | mess hall
  West    stables, three stalls for beasts of three sizes; the training pit
  East    armoury and forge; the siege yard with a trebuchet and a ram
  All round, a wall with a walk on top
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, stairs

d = Design("garrison", "Legion barracks", world="nether")
rnd = d.random

LAST = 63
WALK = 10                                                           # The layer of the wall walk
BARS, LAMP, BONE = "iron_bars", "redstone_lamp", "bone_block"
RED, GOLD, BLACK = "red_concrete", "gold_block", "black_concrete"
CHAIN = "iron_chain[axis=y]"


# ------------------------------------------------------------------------------------------------ Tools

def face(side, plane):
    """A way to draw on a wall: along, up, out."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def disc(cx, cz, r, inner=-1):
    reach = math.ceil(r) + 1
    for x in range(math.floor(cx - reach), math.ceil(cx + reach) + 1):
        for z in range(math.floor(cz - reach), math.ceil(cz + reach) + 1):
            far = math.hypot(x - cx, z - cz)
            if inner < far <= r and 0 <= x <= LAST and 0 <= z <= LAST:
                yield x, z, far


def toward(cx, cz, x, z):
    """The direction of the middle."""
    return ("south" if z < cz else "north") if abs(z - cz) >= abs(x - cx) else ("east" if x < cx else "west")


def tube(points, r1, r2, block, tip=None, tip_from=0.75):
    """A horn: a thick line along a curve through these points, thinning from r1 to r2."""
    n = len(points) - 1
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        p = [sum(math.comb(n, k) * (1 - t) ** (n - k) * t ** k * points[k][axis] for k in range(n + 1)) for axis in range(3)]
        r = r1 + (r2 - r1) * t
        for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1):
            for y in range(math.floor(p[1] - r), math.ceil(p[1] + r) + 1):
                for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1):
                    if math.dist((x, y, z), p) <= max(r, 0.55) and 0 <= x <= LAST and 0 <= z <= LAST:
                        d.set(x, y, z, tip if tip and t >= tip_from else block)


def spiral(cx, cz, y, rise, material="trim", post="trim"):
    """A stair winding up a shaft of 3 x 3 from layer y: four up for each turn. It starts in the south-east corner.
    Two layers up it passes the west side, and again every four layers after that."""
    ring = [((1, 1), None), ((0, 1), "west"), ((-1, 1), None), ((-1, 0), "north"), ((-1, -1), None), ((0, -1), "east"), ((1, -1), None), ((1, 0), "south")]
    d.clear(cx - 1, y + 1, cz - 1, cx + 1, y + rise + 3, cz + 1)
    d.box(cx, y + 1, cz, cx, y + rise, cz, post)
    h, k = 0, 0
    while h < rise or ring[k % 8][1] is None:
        (dx, dz), way = ring[k % 8]
        if way:
            h += 1
            d.set(cx + dx, y + h, cz + dz, stairs(material, way))
            if h > 1:
                d.set(cx + dx, y + h - 1, cz + dz, stairs(material, opposite(way), top=True))
        elif h:
            d.set(cx + dx, y + h, cz + dz, material)
        k += 1
        if h >= rise and ring[(k - 1) % 8][1] is None:
            break


def crown(side, plane, first, last, y, block="trim"):
    """A cornice that leans out."""
    put = face(side, plane)
    for a in range(first, last + 1):
        put(a, y, 1, stairs(block, opposite(side), top=True))


def fangs(side, plane, first, last, y, every=3, tall=True):
    """A parapet of teeth: a low wall with spikes."""
    put = face(side, plane)
    for i, a in enumerate(range(first, last + 1)):
        put(a, y, 0, "wall")
        if i % every == every // 2:
            put(a, y + 1, 0, "accent")
            put(a, y + 2, 0, "trim_wall" if tall else slab("trim"))
        else:
            put(a, y + 1, 0, slab("trim"))


def slit(side, plane, a, y1, y2, glow=False, width=1):
    """A narrow window, bars set in a stone frame that stands out, pointed at the top."""
    put = face(side, plane)
    low, high = ends(side)
    for b in range(a, a + width):
        for y in range(y1, y2 + 1):
            put(b, y, 0, "red_stained_glass" if glow else BARS)
        put(b, y1 - 1, 1, stairs("trim", opposite(side), top=True))
    for y in range(y1, y2 + 1):
        put(a - 1, y, 1, "trim_wall")
        put(a + width, y, 1, "trim_wall")
    put(a - 1, y2 + 1, 1, stairs("trim", high, top=False))
    put(a + width, y2 + 1, 1, stairs("trim", low, top=False))
    for b in range(a, a + width):
        put(b, y2 + 1, 1, "trim")
        put(b, y2 + 2, 1, slab("trim"))


def pier(side, plane, a, y1, y2, block="accent", spike=True):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, "foundation" if y <= 2 else block)
    if spike:
        put(a, y2 + 1, 1, stairs("trim", opposite(side)))


def seat(x, y, z, facing, material="wood"):
    """A chair whose sitter looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def skull(x, y, z, turn=0, kind="skeleton_skull"):
    d.set(x, y, z, f"{kind}[rotation={turn}]")


def lamp(x, y, z, block="soul_lantern", chain=0):
    """Hangs from the block above it."""
    for i in range(chain):
        d.set(x, y + 1 + i, z, CHAIN)
    d.set(x, y, z, block + "[hanging=true]")


def brazier(x, y, z, soul=False):
    d.set(x, y, z, "trim_wall")
    d.set(x, y + 1, z, "soul_soil" if soul else "netherrack")
    d.set(x, y + 2, z, "soul_fire" if soul else "fire")


def spear(x, y, z):
    d.set(x, y, z, "lightning_rod[facing=up]")
    d.set(x, y + 1, z, "lightning_rod[facing=up]")


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, LAST, 0, LAST, "paving")
d.box(0, 0, 0, LAST, 0, 0, "grass")
d.box(0, 0, 0, 0, 0, 57, "grass")
d.box(LAST, 0, 0, LAST, 0, 57, "grass")
d.box(5, 0, 5, 58, 0, 52, "cobbles")
d.box(20, 0, 28, 43, 0, 50, "paving")                               # The parade ground

# ------------------------------------------------------------------------------------------------ The wall

def wall_run(side, outer, first, last):
    """Four thick, with a walk behind a parapet of teeth."""
    put = face(side, outer)
    for a in range(first, last + 1):
        for deep in range(4):
            for y in range(0, WALK):
                put(a, y, -deep, "foundation" if y <= 2 else "wall")
            put(a, WALK, -deep, "paving_2")
        put(a, 1, 1, stairs("trim", opposite(side)))                # A battered foot
        put(a, WALK, 1, stairs("trim", opposite(side), top=True))
        put(a, 3, 0, "trim")
        put(a, WALK + 1, 0, "wall")
        if (a - first) % 2 == 0:
            put(a, WALK + 2, 0, "trim_wall")
        put(a, WALK + 1, -3, "nether_brick_fence")
    n = max(1, round((last - first) / 7))
    for i in range(n + 1):
        a = first + round(i * (last - first) / n)
        for y in range(1, WALK + 1):
            put(a, y, 1, "foundation" if y <= 2 else "accent")
        put(a, WALK + 1, 0, "accent")                               # A claw on every pier
        put(a, WALK + 1, 1, "accent")
        put(a, WALK + 2, 0, "accent")
        put(a, WALK + 2, 1, "trim")
        put(a, WALK + 3, 0, stairs("trim", opposite(side)))
        put(a, WALK + 3, 1, "trim_wall")
        put(a, WALK + 4, 1, "trim_wall")
        if i < n:
            b = first + round((i + 0.5) * (last - first) / n)
            for y in range(5, 8):                                   # An arrow slit in a niche
                put(b, y, 0, None)
                d.clear(*spot(side, outer, b, y))
            put(b, 4, 1, stairs("trim", opposite(side), top=True))
            put(b, 8, 1, stairs("trim", opposite(side), top=True))
            for c in (b - 1, b + 1):
                for y in range(5, 8):
                    put(c, y, 0, "accent")


def spot(side, plane, a, y):
    dx, dz = SIDES[side]
    return (plane, y, a, plane, y, a) if dx else (a, y, plane, a, y, plane)


wall_run("north", 1, 1, 62)
wall_run("west", 1, 1, 56)
wall_run("east", 62, 1, 56)
wall_run("south", 56, 1, 62)


def round_tower(cx, cz, rooms, top, cone, doors):
    """Round, 9 wide, with a stair in the middle, an open lookout and a spike of a roof."""
    for x, z, r in disc(cx, cz, 4.35):
        d.clear(x, 1, z, x, top + 4, z)
        d.set(x, 0, z, "foundation")
        if r > 3.3:
            for y in range(1, top + 1):
                ridge = abs(x - cx) == 4 and z == cz or abs(z - cz) == 4 and x == cx
                d.set(x, y, z, "foundation" if y <= 2 else "accent" if ridge or y in (WALK, top) else "wall")
        else:
            for y in rooms:
                d.set(x, y, z, "floor" if y else "paving_2")
    for x, z, r in disc(cx, cz, 5.3, 4.35):                         # The lookout leans out
        d.set(x, top - 1, z, stairs("trim", toward(cx, cz, x, z), top=True))
        d.set(x, top, z, "trim")
        d.set(x, top + 1, z, "wall")
        d.set(x, top + 4, z, "trim")
        if abs(abs(x - cx) - abs(z - cz)) <= 1:
            d.box(x, top + 2, z, x, top + 3, z, "accent")
        else:
            d.set(x, top + 3, z, stairs("trim", opposite(toward(cx, cz, x, z)), top=True))
    for x, z, r in disc(cx, cz, 4.35, 3.3):
        d.set(x, top, z, "floor")
    y = top + 4                                                     # Concave, like a thorn
    for r in cone:
        for x, z, far in disc(cx, cz, r):
            d.set(x, y, z, "roof")
        y += 1
    d.set(cx, y, cz, "trim_wall")
    d.set(cx, y + 1, cz, "lightning_rod[facing=up]")
    spiral(cx, cz, 0, top)
    for side, level in doors:
        dx, dz = SIDES[side]
        for out in (3, 4, 5):
            d.clear(cx + dx * out, level + 1, cz + dz * out, cx + dx * out, level + 2, cz + dz * out)


THORN = (5.4, 4.6, 3.9, 3.3, 2.7, 2.3, 1.9, 1.5, 1.1, 1.1, 0.6, 0.6)
round_tower(4, 53, (0, WALK), 16, THORN, (("north", 0), ("north", WALK), ("east", WALK)))
round_tower(59, 53, (0, WALK), 16, THORN, (("north", 0), ("north", WALK), ("west", WALK)))
for x in (4, 59):                                                   # Doors at the foot; a watch-room at walk level
    d.door(x, 1, 49, "south", open=False)
    lamp(x, 19, 53)
    d.set(x + 2, WALK + 1, 55, "barrel[facing=up]")
    d.set(x - 2, 1, 55, "barrel[facing=up]")
    d.set(x + 2, 1, 51, "grindstone[face=floor,facing=south]")
    for z in (52, 54):
        for px in (x - 4, x + 4):
            d.set(px, 6, z, BARS)

for cx, cz in ((3, 3), (60, 3)):                                    # Thorny caps on the two far corners
    for x, z, r in disc(cx, cz, 3.2):
        d.clear(x, WALK + 1, z, x, WALK + 8, z)
        if r > 2.2:
            for y in range(WALK + 1, WALK + 5):
                d.set(x, y, z, "accent" if y == WALK + 4 or abs(x - cx) == abs(z - cz) else "wall")
            if (x == cx or z == cz):
                d.clear(x, WALK + 1, z, x, WALK + 3, z)
                inward = 0 < (x - cx) * (31 - cx) or 0 < z - cz
                if inward:
                    continue
                d.set(x, WALK + 1, z, "wall")
                d.set(x, WALK + 2, z, BARS)
                d.set(x, WALK + 3, z, BARS)
    y = WALK + 5
    for r in (3.6, 3.0, 2.3, 1.6, 1.1, 1.1, 0.5, 0.5):
        for x, z, far in disc(cx, cz, r):
            d.set(x, y, z, "roof")
        y += 1
    d.set(cx, y, cz, "trim_wall")
    lamp(cx, WALK + 4, cz)

# ------------------------------------------------------------------------------------------------ The moat

d.box(0, -3, 57, LAST, -1, 57, "foundation")
d.box(0, -3, 58, LAST, 0, 61, "foundation")
d.box(1, -1, 58, 62, 0, 60, "air")
d.box(1, -1, 58, 62, -1, 60, "lava")
for x in range(0, LAST + 1):
    if not 28 <= x <= 35:
        d.set(x, 1, 61, "trim_wall" if x % 4 else "accent")
        if x % 4 == 0:
            d.set(x, 2, 61, "trim_wall")
for x in (0, LAST):
    d.box(x, 1, 58, x, 1, 60, "trim_wall")
d.box(28, 0, 58, 35, 0, 61, "wood")                                 # The bridge
d.box(28, -1, 58, 28, -1, 60, "foundation")
d.box(35, -1, 58, 35, -1, 60, "foundation")
for z in range(58, 61):
    d.box(29, 0, z, 34, 0, z, log("wood_beam", "x") if z == 59 else "wood")
d.box(0, 0, 62, LAST, 0, LAST, lambda x, y, z: "paving_2" if (x + z) % 5 == 0 else "paving")

# ------------------------------------------------------------------------------------------------ The gatehouse

GX = 31.5
d.clear(19, 1, 50, 44, 40, 57)
for cx, side in ((23, -1), (40, 1)):                                # Two round towers
    for x, z, r in disc(cx, 54, 4.35):
        d.set(x, 0, z, "foundation")
        if z >= 58:
            d.box(x, -2, z, x, 0, z, "foundation")
        if r > 3.3:
            for y in range(1, 21):
                rib = (x - cx, z - 54) in ((-4, 0), (4, 0), (0, 4), (0, -4), (-3, 3), (3, 3), (-3, -3), (3, -3))
                d.set(x, y, z, "foundation" if y <= 2 else "accent" if rib or y in (10, 20) else "wall")
        else:
            for y in (5, 10, 15, 20):
                d.set(x, y, z, "floor" if y < 20 else "flat_roof")
            d.set(x, 0, z, "paving_2")
    for x, z, r in disc(cx, 54, 5.3, 4.35):
        if z <= 60:
            d.set(x, 19, z, stairs("trim", toward(cx, 54, x, z), top=True))
            d.set(x, 20, z, "trim")
            d.set(x, 21, z, "wall")
            if (x + z) % 2:
                d.set(x, 22, z, "accent")
                d.set(x, 23, z, "trim_wall")
            else:
                d.set(x, 22, z, slab("trim"))

d.box(27, 0, 51, 36, 0, 57, "paving_2")
d.box(27, 1, 51, 36, 17, 57, "wall")
d.clear(29, 1, 50, 34, 8, 57)
for z in range(51, 58):                                             # A ribbed throat
    d.set(29, 8, z, stairs("trim", "west", top=True))
    d.set(34, 8, z, stairs("trim", "east", top=True))
    if z % 2:
        d.box(28, 1, z, 28, 8, z, "accent")
        d.box(35, 1, z, 35, 8, z, "accent")
        d.set(29, 7, z, stairs("trim", "west", top=True))
        d.set(34, 7, z, stairs("trim", "east", top=True))
d.clear(28, 11, 52, 35, 16, 55)                                     # The winch room behind the eyes
d.box(27, 10, 51, 36, 10, 56, "floor")
d.clear(27, 11, 53, 27, 13, 54)
d.clear(36, 11, 53, 36, 13, 54)
for x in (26, 37):
    d.clear(x, 11, 53, x, 13, 54)

# ---- The face
def mirror_x(x):
    return 63 - x


EYE = {16: (27,), 15: (27, 28), 14: (27, 28, 29), 13: (27, 28, 29, 30), 12: (28, 29, 30)}
for y, row in EYE.items():
    for x in row:
        for px in (x, mirror_x(x)):
            d.set(px, y, 57, "red_stained_glass")
            d.set(px, y, 56, None if x == 29 else "shroomlight")      # The pupil is a slit to look out through
            if x == 29:
                d.clear(px, y, 56, px, y, 56)
for x, y in ((25, 18), (26, 18), (27, 17), (28, 16), (29, 15), (30, 14), (31, 13)):  # Brows that meet in a frown
    for px in (x, mirror_x(x)):
        inner = "west" if px > GX else "east"
        d.set(px, y, 58, "trim")
        d.set(px, y, 59, stairs("trim", "north", top=True) if y > 13 else None)
        d.set(px, y + 1, 58, stairs("trim", opposite(inner)))
        if x >= 27:
            d.set(px, y + 1, 57, "wall")
for x, y in ((27, 12), (28, 11), (29, 11), (30, 11), (31, 12)):  # The lower lids and cheekbones
    for px in (x, mirror_x(x)):
        d.set(px, y, 58, stairs("trim", "north", top=True))
for x in (30, 31):                                                  # Nostrils
    px = mirror_x(x)
d.box(31, 10, 57, 32, 11, 57, "accent")
for x in (31, 32):
    d.set(x, 11, 58, "accent")
    d.set(x, 10, 58, stairs("trim", "north", top=True))
for x in (30, 33):
    d.set(x, 10, 57, BLACK)
d.box(28, 9, 58, 35, 9, 58, "trim")                                 # The upper jaw, and its teeth
for x in range(28, 36):
    d.set(x, 9, 59, stairs("trim", "north", top=True))
    d.set(x, 10, 58, stairs("trim", "north") if x not in (31, 32) else d.get(x, 10, 58))
TIP = "pointed_dripstone[thickness=tip,vertical_direction=down]"
for x, low in ((29, 6), (31, 8)):
    for px in (x, mirror_x(x)):
        d.box(px, low, 58, px, 8, 58, BONE)
        d.set(px, low - 1, 58, TIP)
for x in (28, 35):                                                  # The lower jaw: tusks beside the bridge
    d.box(x, 1, 61, x, 3, 61, BONE)
    d.set(x, 1, 60, BONE)
    d.set(x, 2, 60, stairs("trim", "south"))
    d.set(x, 1, 59, stairs("trim", "south"))
    d.set(x, 4, 61, "pointed_dripstone[thickness=tip,vertical_direction=up]")
    d.set(x, 1, 58, "trim_wall")
d.box(27, 18, 51, 36, 18, 57, "flat_roof")                          # The brow of the skull and its crest
for x in range(27, 37):
    for z in (51, 57):
        if d.get(x, 19, z) is None:
            d.set(x, 19, z, "wall")
            if x % 2:
                d.set(x, 20, z, "trim_wall")
for i, z in enumerate(range(57, 51, -1)):
    high = (22, 24, 25, 24, 22, 20)[i]
    for x in (31, 32):
        d.box(x, 19, z, x, high, z, "accent" if i % 2 else "trim")
    d.set(31, high + 1, z, stairs("trim", "north" if i < 2 else "south"))
    d.set(32, high + 1, z, stairs("trim", "north" if i < 2 else "south"))
d.clear(31, 19, 54, 32, 20, 54)

for s in (0, 1):                                                    # The horns
    m = (lambda x: x) if s == 0 else mirror_x
    tube([(m(20.5), 18, 54), (m(12), 16, 56), (m(9), 26, 57), (m(17.5), 39, 56)], 2.5, 0.6, "accent", BONE, 0.62)

# ---- Inside the gatehouse
for x in (28, 35):                                                  # From the throat into both towers
    way = -1 if x == 28 else 1
    d.clear(x, 1, 54, x, 2, 54)
    d.clear(x + way, 1, 54, x + way, 2, 54)
    d.set(x + way, 3, 54, "trim")
d.clear(23, 1, 50, 23, 2, 50)
d.clear(40, 1, 50, 40, 2, 50)
d.door(23, 1, 50, "south")
d.door(40, 1, 50, "south")
spiral(23, 54, 0, 20)
for x in (19, 44):                                                  # On to the wall walk
    d.clear(x, WALK + 1, 54, x, WALK + 2, 54)
for x in range(9, 19):
    d.clear(x, WALK + 1, 54, x, WALK + 2, 55)
# The guards: a desk for signing in, the coffee, a rack of spears
d.set(38, 1, 55, "wood")
d.set(38, 1, 56, stairs("wood", "south", top=True))
d.set(38, 2, 56, "candle[candles=2,lit=true]")
seat(39, 1, 56, "west")
d.set(42, 1, 55, "brewing_stand")
d.set(42, 1, 56, "cauldron")
d.set(43, 1, 54, "barrel[facing=up]")
spear(42, 1, 52)
spear(41, 1, 51)
for y in range(1, 6):                                               # Up to the lost property
    d.set(40, y, 57, "ladder[facing=north]")
lamp(40, 4, 54, "lantern")
for x, y, z, block in ((38, 6, 55, "chest"), (38, 6, 53, "decorated_pot"), (39, 6, 52, "barrel[facing=up]"), (39, 7, 52, "skeleton_skull[rotation=2]"),
                       (40, 6, 51, "barrel[facing=up]"), (40, 7, 51, "wither_skeleton_skull[rotation=0]"), (41, 6, 52, "yellow_terracotta"), (42, 6, 53, "crimson_shelf[facing=west]"),
                       (43, 6, 54, "decorated_pot"), (42, 6, 55, "player_head[rotation=6]")):
    if block != "chest":
        d.set(x, y, z, block)
d.loot(38, 6, 55, "home", "east")
lamp(40, 9, 54, "lantern")
d.set(38, 6, 54, "smooth_quartz_stairs[facing=west]")               # One left boot, never collected
# The winch room
d.box(31, 11, 53, 32, 11, 53, log("wood_beam", "x"))
d.box(30, 12, 53, 33, 12, 53, log("wood_beam", "x"))
for x in (29, 34):
    d.box(x, 11, 53, x, 12, 53, "accent")
    d.set(x, 13, 53, "trim_wall")
for x in (30, 33):
    d.box(x, 13, 53, x, 16, 53, CHAIN)
seat(29, 11, 55, "south")                                           # Two seats, one behind each eye
seat(34, 11, 55, "south")
d.set(28, 11, 52, "barrel[facing=up]")
d.loot(35, 11, 52, "armory", "south")
lamp(32, 16, 55)
# The north face of the skull
crown("north", 51, 27, 36, 17)
for x in (28, 31, 32, 35):
    d.box(x, 13, 51, x, 15, 51, BARS)
for x in (30, 33):
    d.box(x, 9, 50, x, 17, 50, "accent")
    d.set(x, 18, 50, stairs("trim", "south"))
d.box(28, 9, 50, 35, 9, 50, "trim")
for x in range(29, 35):
    d.set(x, 9, 50, "trim")
lamp(31, 8, 54, "soul_lantern")
lamp(32, 8, 54, "soul_lantern")
d.clear(40, 11, 54, 40, 14, 54)
d.box(38, 16, 52, 38, 16, 52, "barrel[facing=up]")                  # East tower, top: pots for pouring, long cold
for x, z in ((38, 11), (42, 11)):
    d.set(x, 11, 56, "cauldron")
    d.set(x, 11, 52, "cauldron")
for y in range(11, 21):
    d.set(40, y, 57, "ladder[facing=north]")
d.set(40, 16, 52, "target")
d.set(41, 16, 52, "barrel[facing=up]")
for cx in (23, 40):                                                 # A fire on each tower
    for side, y in (("south", 12), ("south", 17)):
        d.box(cx, y, 58, cx, y + 1, 58, BARS)
brazier(40, 21, 53)
brazier(25, 21, 55)

# ------------------------------------------------------------------------------------------------ The officers' tower

K1, K2, KN, KS = 25, 38, 5, 18
FLOORS = (0, 6, 14, 22)
ROOF = 28
d.clear(K1 - 1, 1, KN, K2 + 1, WALK + 5, KS + 1)
d.walls(K1, 1, KN, K2, ROOF, KS, "wall")
d.walls(K1, 1, KN, K2, 2, KS, "foundation")
for y in FLOORS:
    d.box(K1 + 1, y, KN + 1, K2 - 1, y, KS - 1, "floor" if y else "paving_2")
d.box(K1 - 1, ROOF, KN - 1, K2 + 1, ROOF, KS + 1, "flat_roof")
SQUARE = (("north", KN, K1, K2), ("south", KS, K1, K2), ("west", K1, KN, KS), ("east", K2, KN, KS))
for side, plane, a, b in SQUARE:
    for y in (6, 13, 21):
        crown(side, plane, a, b, y)
        put = face(side, plane)
        for c in range(a, b + 1):
            put(c, y + 1, 0, "accent")
    crown(side, plane, a - 1, b + 1, ROOF - 1)
    put = face(side, plane)
    for c in range(a - 1, b + 2):
        put(c, ROOF, 1, "trim")
for x in (K1, K2):                                                  # Corner piers, thick below, that become claws
    for z in (KN, KS):
        ox, oz = (-1 if x == K1 else 1), (-1 if z == KN else 1)
        for a in range(-1, 2):
            for b in range(-1, 2):
                px, pz = x + ox * a, z + oz * b
                if a <= 0 and b <= 0 and (a or b) and not (px in (K1, K2) or pz in (KN, KS)):
                    continue
                if a == 1 or b == 1 or a == 0 and b == 0:
                    top = ROOF if a + b < 2 else 20
                    for y in range(1, top + 1):
                        d.set(px, y, pz, "foundation" if y <= 2 else "accent")
fangs("north", KN - 1, K1 - 1, K2 + 1, ROOF + 1)
fangs("south", KS + 1, K1 - 1, K2 + 1, ROOF + 1)
fangs("west", K1 - 1, KN - 1, KS + 1, ROOF + 1)
fangs("east", K2 + 1, KN - 1, KS + 1, ROOF + 1)
CZ = 11.5
for sx in (-1, 1):                                                  # The claw
    for sz in (-1, 1):
        tube([(GX + sx * 7, ROOF, CZ + sz * 7), (GX + sx * 12, ROOF + 7, CZ + sz * 9.5), (GX + sx * 9, ROOF + 17, CZ + sz * 8), (GX + sx * 1.6, ROOF + 18, CZ + sz * 1.6)],
             1.5, 0.45, "accent", BONE, 0.72)
for x, z, r in disc(GX, CZ, 2.3):                                   # The fire it holds
    d.set(x, ROOF + 1, z, "foundation")
    if r < 1.6:
        d.box(x, ROOF + 2, z, x, ROOF + 5, z, "accent")
for x in range(27, 37):
    for y in range(ROOF + 5, ROOF + 13):
        for z in range(7, 17):
            r = math.dist((x, y, z), (GX, ROOF + 8.5, CZ))
            if r <= 3.4:
                d.set(x, y, z, "magma_block" if (x * 3 + y * 5 + z * 7) % 4 else "shroomlight")
for x, z, r in disc(GX, CZ, 1.6):
    d.set(x, ROOF + 12, z, "netherrack")
    d.set(x, ROOF + 13, z, "fire")

# ---- The stair turret
d.walls(39, 1, 5, 43, ROOF + 2, 9, "wall")
d.walls(39, 1, 5, 43, 2, 9, "foundation")
d.box(39, 0, 5, 43, 0, 9, "paving_2")
for x, z in ((39, 9), (43, 9), (43, 5), (39, 5)):
    d.box(x, 1, z, x, ROOF + 2, z, "accent")
d.clear(39, ROOF - 1, 5, 43, ROOF + 6, 9)
d.box(39, 26, 5, 43, 26, 9, "trim")
for i, (a, b) in enumerate(((38, 44), (39, 43), (40, 42))):         # Its cap
    lo, hi = 4 + i, 10 - i
    if i == 0:
        for x in range(39, 45):
            d.set(x, 26, 10, stairs("trim", "north", top=True))
        for z in range(5, 10):
            d.set(44, 26, z, stairs("trim", "west", top=True))
        continue
    for up in range(3):
        d.box(a, 24 + i * 3 + up, lo, b, 24 + i * 3 + up, hi, "roof")
d.box(41, 33, 7, 41, 35, 7, "trim_wall")
spiral(41, 7, 0, 22)
for y in FLOORS[1:]:
    d.clear(38, y + 1, 7, 39, y + 2, 7)
    d.set(38, y, 7, "trim")
    d.set(39, y, 7, "trim")
    d.box(38, y + 3, 7, 39, y + 3, 7, "trim")
d.door(42, 1, 9, "north")
for y in (4, 9, 17, 21):
    d.set(43, y, 7, BARS)
    d.set(43, y + 1, 7, BARS)
for y in (9, 14, 19):
    d.set(41, y, 9, BARS)
    d.set(41, y + 1, 9, BARS)

# ---- Windows
for x in (27, 35):
    slit("south", KS, x, 16, 19, True, 2)
    slit("north", KN, x, 16, 19, True, 2)
    slit("south", KS, x, 24, 25, False, 2)
    slit("north", KN, x, 24, 25, False, 2)
slit("north", KN, 31, 16, 19, True, 2)
slit("north", KN, 31, 24, 25, False, 2)
for z in (8, 14):
    slit("west", K1, z, 16, 19, True, 2)
    slit("west", K1, z, 24, 25, False, 2)
slit("east", K2, 14, 16, 19, True, 2)
slit("east", K2, 14, 24, 25, False, 2)
for side, plane in (("west", K1), ("east", K2)):
    slit(side, plane, 14, 9, 11, False, 2)
slit("west", K1, 8, 9, 11, False, 2)
slit("west", K1, 11, 2, 3, False, 2)
slit("east", K2, 13, 2, 3, False, 2)

# ---- The colours of the legion: a horned skull on a long banner over the drum
BANNER = ["RRRRRR",
          "RGRRGR",
          "RGRRGR",
          "RGGGGR",
          "RGKKGR",
          "RGGGGR",
          "RRGGRR",
          "RRRRRR",
          "RRRRRR",
          "RR..RR",
          "R....R"]
for i, row in enumerate(BANNER):
    for j, c in enumerate(row):
        if c != ".":
            d.set(29 + j, 26 - i, KS + 1, {"R": RED, "G": GOLD, "K": BLACK}[c])
d.box(28, 27, KS + 1, 35, 27, KS + 1, log("wood_beam", "x"))

# ---- The reviewing stand
d.box(25, 1, 19, 38, 5, 24, "foundation")
d.box(23, 1, 19, 40, 5, 21, "foundation")
d.box(23, 6, 19, 40, 6, 21, "paving")
d.box(25, 6, 19, 38, 6, 24, "paving")
for x in (23, 39):
    d.flight(x, 1, 27, "north", 6, 2, "trim", "foundation")
d.clear(30, 1, 18, 33, 4, 24)                                       # A way through to the door
for z in range(19, 25):
    d.set(30, 4, z, stairs("trim", "west", top=True))
    d.set(33, 4, z, stairs("trim", "east", top=True))
d.box(30, 0, 19, 33, 0, 24, "paving_2")
d.box(29, 5, 25, 34, 5, 25, stairs("trim", "north", top=True))
for x in range(25, 39):
    d.set(x, 6, 25, stairs("trim", "north", top=True))
    if x not in (31, 32):
        d.set(x, 7, 24, "nether_brick_fence")
for x in (26, 28, 35, 37):
    d.box(x, 1, 25, x, 5, 25, "accent")
    d.set(x, 7, 24, "accent")
    d.set(x, 8, 24, "trim_wall")
    if x in (26, 37):
        d.set(x, 8, 24, "netherrack")
        d.set(x, 9, 24, "fire")
for x in (27, 36):                                                  # Skulls in the stand
    d.set(x, 3, 25, "wither_skeleton_wall_skull[facing=south]")
for x in (23, 40):
    for z in range(19, 22):
        d.set(x, 7, z, "nether_brick_fence")
for x in (23, 24, 39, 40):
    d.set(x, 7, 19, "nether_brick_fence")
for z in range(18, 19):
    for x, hinge in ((31, "right"), (32, "left")):
        d.door(x, 1, z, "north", hinge="left" if x == 31 else "right")
    d.box(30, 1, z, 30, 4, z, "accent")
    d.box(33, 1, z, 33, 4, z, "accent")
    d.box(31, 3, z, 32, 4, z, BARS)

# ---- The war drum
DY = 10.5
for x in range(27, 37):
    for y in range(7, 16):
        r = math.hypot(x - GX, y - DY)
        if r <= 4.15:
            rim = r > 3.4
            d.box(x, y, 20, x, y, 23, "crimson_planks" if rim else BLACK)
            skin = "smooth_quartz" if r > 2.4 else "white_terracotta" if r > 0.8 else "brown_terracotta"
            for z in (20, 23):
                d.set(x, y, z, GOLD if rim and (x + y) % 2 else "crimson_planks" if rim else skin)
for x in (26, 37):                                                  # The cradle
    d.box(x, 7, 21, x, 9, 22, "wood_beam[axis=y]")
    d.set(x, 10, 21, "wood_beam[axis=y]")
    d.set(x, 10, 22, "wood_beam[axis=y]")
    d.set(x, 11, 21, stairs("wood", "west" if x == 26 else "east"))
    d.set(x, 11, 22, stairs("wood", "west" if x == 26 else "east"))
d.box(35, 7, 23, 35, 7, 23, "wood")
d.line(39, 7, 21, 38, 11, 21, "wood_fence")                         # Its beater, leaning
d.box(38, 12, 21, 38, 13, 21, BONE)
d.set(24, 7, 20, "note_block")

# ---- Ground floor: the orderly room. Everyone queues here; the counter has one window and it is closed
for y, z in ((1, 12),):
    for x in range(26, 33):
        d.set(x, 1, 11, stairs("wood", "south", top=True))
        d.set(x, 2, 11, BARS if x != 30 else None)
        d.set(x, 3, 11, BARS)
d.clear(30, 2, 11, 30, 2, 11)
d.set(30, 2, 11, "wood_trapdoor[facing=south,half=bottom,open=true]")
for x in (27, 28, 29, 31):                                          # Ropes for a queue that turns back on itself
    d.set(x, 1, 14, "nether_brick_fence")
d.box(27, 1, 14, 31, 1, 14, "nether_brick_fence")
d.set(26, 1, 17, stairs("wood", "west"))
d.set(26, 1, 16, stairs("wood", "west"))
skull(26, 2, 17, 12)                                                # Who has been waiting longest
for x in range(26, 32):                                             # Files
    for y in (1, 2, 3):
        d.set(x, y, 6, "barrel[facing=south]" if (x + y) % 3 else "crimson_shelf[facing=south]")
d.box(27, 1, 8, 29, 1, 8, "wood_slab[type=top]")
seat(28, 1, 7, "south")
d.set(27, 2, 8, "candle[candles=3,lit=true]")
d.set(29, 2, 8, "decorated_pot")
lamp(29, 5, 9, "soul_lantern")
lamp(31, 5, 15, "soul_lantern")
d.flight(36, 1, 14, "north", 6, 2, "trim", "foundation")
d.box(35, 7, 9, 35, 7, 14, "nether_brick_fence")
for x in (36, 37):
    d.set(x, 7, 15, "nether_brick_fence")
# A post for measuring recruits, horns included
d.box(34, 1, 17, 34, 4, 17, lambda x, y, z: "white_terracotta" if y % 2 else "red_terracotta")
d.set(35, 4, 17, "wood_slab[type=bottom]")

# ---- First floor: the hall of trophies
d.box(26, 6, 7, 34, 6, 17, lambda x, y, z: "black_terracotta" if x in (26, 34) or z in (7, 17) else "red_terracotta" if 28 <= x <= 33 and 8 <= z <= 15 else None)
for x, z, way in ((26, 7, "east"), (26, 11, "east"), (26, 14, "east"), (28, 6, "south"), (33, 6, "south"), (35, 6, "south")):
    if d.get(x, 10, z) is None:
        d.set(x, 10, z, f"{'black' if z == 11 else 'red'}_wall_banner[facing={way}]")
for z in range(10, 15):                                             # A long table
    d.set(30, 7, z, "wood_slab[type=top]")
    d.set(31, 7, z, "wood_slab[type=top]")
    if z % 2 == 0:
        seat(29, 7, z, "east")
        seat(32, 7, z, "west")
d.set(30, 8, 10, "candle[candles=4,lit=true]")
d.set(31, 8, 13, "candle[candles=2,lit=true]")
d.set(30, 8, 12, "decorated_pot")
seat(30, 7, 9, "south", "polished_blackstone")
seat(31, 7, 9, "south", "polished_blackstone")
d.box(29, 7, 6, 32, 10, 6, "accent")                                # The hearth
d.clear(30, 7, 6, 31, 8, 6)
for x in (30, 31):
    d.set(x, 6, 6, "netherrack")
    d.set(x, 7, 6, "fire")
    d.set(x, 9, 6, "chiseled_nether_bricks")
d.set(28, 11, 6, stairs("trim", "east", top=False))
d.set(33, 11, 6, stairs("trim", "west"))
d.box(29, 11, 6, 32, 11, 6, "trim")
d.set(30, 12, 6, "piglin_wall_head[facing=south]")
d.set(31, 12, 6, "piglin_wall_head[facing=south]")
TROPHIES = ("creeper_head[rotation=12]", "zombie_head[rotation=12]", "skeleton_skull[rotation=12]", "player_head[rotation=12]", None)
for i, trophy in enumerate(TROPHIES):                               # Vanquished foes. The last plinth is labelled and empty
    z = 7 + i * 2 + (1 if i > 2 else 0)
    if z in (14, 15):
        z = 14 if i == 3 else 16
    d.set(26, 7, z, "quartz_pillar[axis=y]")
    if trophy:
        d.set(26, 8, z, trophy)
    else:
        d.set(26, 8, z, "candle[candles=1,lit=true]")
lamp(30, 12, 12, "lantern", 1)
lamp(31, 12, 12, "lantern", 1)
for x in (26, 27, 36, 37):                                          # Out to the stand
    d.clear(x, 7, 18, x, 9, 18)
for x, h in ((26, "left"), (27, "right"), (36, "left"), (37, "right")):
    d.door(x, 7, 18, "north", hinge=h)
    d.set(x, 9, 18, BARS)

# ---- Second floor: the map room. The war table shows the cavern; the ceiling shows what lies above it
TERRAIN = ["RRBBBL",
           "RRBBLL",
           "RBBLLB",
           "NBLLBB",
           "NNLBBC",
           "NLLBCC",
           "LLBBCC",
           "LBBBRR"]
GROUND = {"R": "red_terracotta", "B": "black_terracotta", "L": "orange_concrete", "N": "crimson_nylium", "C": "warped_nylium"}
for i, row in enumerate(TERRAIN):
    for j, c in enumerate(row):
        x, z = 29 + j, 8 + i
        d.set(x, 15, z, GROUND[c])
for x, z, thing in ((29, 8, "polished_blackstone_brick_wall"), (30, 8, "red_nether_brick_slab"), (30, 9, "candle[candles=1,lit=true]"), (32, 9, "red_candle[candles=4]"), (31, 10, "red_candle[candles=4]"),
                    (33, 11, "polished_blackstone_button[face=floor,facing=north]"), (34, 12, "warped_fungus"), (33, 13, "red_candle[candles=2]"), (34, 14, "nether_brick_wall"),
                    (30, 12, "crimson_fungus"), (33, 15, "red_nether_brick_wall"), (34, 15, "red_nether_brick_slab"), (31, 15, "red_candle[candles=3]"), (34, 10, "blackstone_wall")):
    d.set(x, 16, z, thing)
SKY = ["BBBGGBBBBB",                                                # The world overhead, seen from below
       "BBGGGGBBBB",
       "BGGGGGGBYB",
       "BGWGGGYYBB",
       "BBGGGGYBBB",
       "BBBGGBBBGG",
       "BYBBBBBGGG",
       "BBBBBBGGWG",
       "BBGBBBBGGG",
       "BGGGBBBBGB"]
OVER = {"B": "blue_concrete", "G": "lime_concrete", "W": "white_concrete", "Y": "yellow_concrete"}
for i, row in enumerate(SKY):
    for j, c in enumerate(row):
        d.set(27 + j, 21, 7 + i, OVER[c])
for x in range(26, 38):
    for z in (6, 17):
        d.set(x, 21, z, "trim")
for z in range(7, 17):
    d.set(26, 21, z, "trim")
    d.set(37, 21, z, "trim")
for x, z in ((30, 10), (32, 9), (35, 14), (29, 9)):                 # Red pins with threads, already placed
    d.set(x, 20, z, "red_nether_brick_wall")
d.box(32, 18, 11, 32, 20, 11, CHAIN)
d.set(32, 17, 11, "lantern[hanging=true]")
for x, z, way in ((28, 9, "east"), (28, 13, "east"), (35, 10, "west"), (35, 14, "west"), (31, 7, "south")):
    seat(x, 15, z, way)
d.box(36, 15, 16, 37, 15, 17, "wood")                               # Rolled maps in racks
d.box(37, 15, 10, 37, 17, 12, "crimson_shelf[facing=west]")
d.set(37, 16, 16, "candle[candles=3,lit=true]")
d.set(26, 15, 6, "decorated_pot")
d.set(27, 15, 6, "decorated_pot")
d.box(26, 15, 11, 26, 17, 12, "red_terracotta")
d.loot(26, 15, 17, "office", "north")
d.set(33, 15, 17, "lectern[facing=north]")
d.set(29, 16, 14, "lightning_rod[facing=east]")                     # The rake for pushing legions about

# ---- Third floor: the general. A coffin, a desk, and a bath with a yellow duck
for z in range(7, 10):
    d.set(27, 23, z, "polished_blackstone_slab[type=bottom]")
    d.set(28, 23, z, "polished_blackstone_slab[type=bottom]")
d.box(26, 23, 6, 29, 23, 6, "accent")
d.box(26, 24, 6, 29, 24, 6, "accent")
d.set(26, 25, 6, "trim_wall")
d.set(29, 25, 6, "trim_wall")
d.set(29, 23, 7, "crimson_planks")
d.set(29, 24, 7, "candle[candles=2,lit=true]")
for x, z in ((26, 14), (27, 14), (28, 14), (26, 17), (27, 17), (28, 17), (29, 15), (29, 16), (29, 14), (29, 17)):  # The bath
    d.set(x, 23, z, "smooth_quartz")
d.box(27, 22, 15, 28, 22, 16, "quartz_block")
d.set(28, 23, 15, "yellow_candle[candles=1]")
d.set(29, 24, 17, "potted_crimson_fungus")
d.set(30, 23, 15, "smooth_quartz_slab[type=bottom]")
d.clear(29, 23, 15, 29, 23, 15)
d.set(29, 23, 15, "smooth_quartz_slab[type=bottom]")
d.box(31, 23, 16, 33, 23, 16, "wood_slab[type=top]")
seat(32, 23, 15, "south", "polished_blackstone")
d.set(33, 24, 16, "decorated_pot")
d.set(31, 24, 16, "candle[candles=3,lit=true]")
d.box(33, 23, 6, 34, 25, 6, "barrel[facing=south]")
d.set(35, 23, 6, "bone_block")
skull(35, 24, 6, 0, "wither_skeleton_skull")
d.loot(32, 23, 6, "treasure", "south")
d.flight(37, 23, 16, "north", 6, 1, "trim", "trim")
d.set(37, ROOF, 10, "flat_roof")
for z in range(11, 17):
    d.set(36, ROOF + 1, z, "nether_brick_fence")
d.set(37, ROOF + 1, 17, "nether_brick_fence")
lamp(32, 27, 11, "soul_lantern")
HIDE = ["B...B",                                                    # A rug that used to have opinions
        "BB.BB",
        ".BBB.",
        ".BRB.",
        ".BBB.",
        "BB.BB"]
for i, row in enumerate(HIDE):
    for j, c in enumerate(row):
        if c != ".":
            d.set(31 + j, 22, 9 + i, {"B": "brown_terracotta", "R": "black_terracotta"}[c])
d.set(33, 23, 8, "piglin_head[rotation=0]")
d.box(30, 23, 6, 30, 25, 6, "polished_blackstone")                  # The lid stands by
d.set(30, 24, 7, "polished_blackstone_button[face=wall,facing=south]")

# ------------------------------------------------------------------------------------------------ The dormitory

DX1, DX2, DN, DS = 5, 20, 5, 19
EAVES = 15
d.clear(DX1, 1, DN, DX2, EAVES, DS)
d.walls(DX1, 1, DN, DX2, EAVES, DS, "wall")
d.walls(DX1, 1, DN, DX2, 2, DS, "foundation")
for y in (0, 5, 10):
    d.box(DX1 + 1, y, DN + 1, DX2 - 1, y, DS - 1, "floor" if y else "paving_2")
top = d.gable_roof(DX1 - 1, DN - 1, DX2 + 1, DS + 1, EAVES, "z", "roof", "wall")
for z in (5, 9, 12, 15, 19):                                        # Ribs over the roof, hooked at the eaves
    for i in range(9):
        for x in (4 + i, 21 - i):
            d.set(x, EAVES + i + 1, z, stairs("trim", "east" if x < 13 else "west"))
            d.set(x, EAVES + i, z, "accent")
    d.set(4, EAVES, z, "accent")
    d.set(21, EAVES, z, "accent")
    d.set(4, EAVES - 1, z, stairs("trim", "east", top=True))
    d.box(12, 24, z, 13, 24, z, "trim")
    d.set(12, 25, z, "trim_wall")
    d.set(13, 25, z, "trim_wall")
    for y in range(1 if z < 12 else 6, EAVES):
        d.set(21, y, z, "accent")
for y in (5, 10):
    for z in range(DN, DS + 1):
        if d.get(21, y, z) is None:
            d.set(21, y, z, stairs("trim", "west", top=True))
    for x in range(DX1, DX2 + 1):
        d.set(x, y, 20, stairs("trim", "north", top=True))
for y in (2, 7, 12):
    for z in (7, 10, 17):
        slit("east", DX2, z, y, y + 1)
    if y > 2:
        for x in (8, 12, 16):
            slit("south", DS, x, y, y + 1)
    if y == 12:
        for z in (7, 11, 16):
            slit("west", DX1, z, y, y + 1)
        for x in (8, 12, 16):
            slit("north", DN, x, y, y + 1)
for x in (12, 13):
    d.box(x, 17, DS, x, 19, DS, "red_stained_glass")
    d.box(x, 17, DN, x, 19, DN, "red_stained_glass")
for x in (11, 14):
    d.box(x, 17, DS, x, 19, DS, "accent")
for z in (13, 14):                                                  # The door
    d.door(DX2, 1, z, "west", hinge="left" if z == 14 else "right")
    d.set(DX2, 3, z, BARS)
for z in (12, 15):
    d.box(21, 1, z, 21, 4, z, "accent")
for z in range(12, 16):
    d.set(22, 4, z, slab("trim", True))
    d.set(21, 4, z, "trim")
lamp(22, 3, 13, "soul_lantern")
d.flight(18, 1, 11, "north", 5, 2, "trim", "foundation")
d.flight(18, 6, 11, "north", 5, 2, "trim", "trim")
for y in (6, 11):
    d.box(17, y, 7, 17, y, 11, "nether_brick_fence")
    if y == 11:
        d.box(18, y, 12, 19, y, 12, "nether_brick_fence")


def bunk(x, y, z, way, note=None):
    """Two slabs of stone, one above the other, two long, with chains at the corners. Its foot is at x, z."""
    dx, dz = SIDES[way]
    hx, hz = x + dx, z + dz
    for px, pz in ((x, z), (hx, hz)):
        d.set(px, y, pz, "polished_blackstone_slab[type=bottom]")
        d.set(px, y + 2, pz, "polished_blackstone_slab[type=bottom]")
    d.set(hx, y + 1, hz, "iron_bars")
    if note == "neat":
        d.set(x, y + 2, z, "smooth_quartz_slab[type=bottom]")
        d.set(hx, y + 2, hz, "smooth_quartz_slab[type=bottom]")


for floor in (1, 6, 11):
    for i, z in enumerate((6, 8, 10, 13, 15, 17)):
        if floor == 1 and z >= 13:
            continue
        bunk(7, floor, z, "west", "neat" if floor == 11 and z == 15 else None)
        d.set(8, floor, z, "barrel[facing=up]" if (i + floor) % 3 else "decorated_pot")
        if floor > 1 or z < 12:
            bunk(12, floor, z, "east")
            if (i + floor) % 2:
                d.set(11, floor, z, "barrel[facing=up]")
lamp(10, 4, 9, "soul_lantern")
lamp(10, 9, 9, "soul_lantern")
lamp(10, 9, 15, "soul_lantern")
# The third floor is open to the rafters. One bunk has a night light and a bear
d.set(9, 11, 15, "crimson_planks")
d.set(9, 12, 15, "candle[candles=1,lit=true]")
d.set(9, 11, 16, "pink_terracotta")
d.set(9, 12, 16, "pink_candle[candles=2]")
for z in (8, 16):
    d.box(6, 16, z, 19, 16, z, log("wood_beam", "x"))
    d.box(12, 17, z, 13, 21, z, "wood_beam[axis=y]")
    lamp(13, 14, z, "soul_lantern", 1)
d.loot(16, 11, 18, "armory", "north")
d.loot(14, 6, 18, "home", "north")
# The washroom downstairs: the showers run hot
for x in range(6, 17):
    d.box(x, 1, 12, x, 4, 12, "smooth_quartz" if x != 13 else None)
d.box(6, 0, 13, 16, 0, 18, lambda x, y, z: "smooth_quartz" if (x + z) % 2 else "polished_blackstone")
d.clear(13, 1, 12, 13, 2, 12)
d.box(16, 1, 13, 16, 4, 18, "smooth_quartz")
d.clear(16, 1, 14, 16, 2, 14)
for x in (6, 8, 10):                                                # Lava to wash in
    d.set(x, 1, 18, "lava_cauldron")
    d.set(x, 4, 18, "iron_chain[axis=y]")
    d.set(x, 3, 18, "tripwire_hook[attached=false,facing=north]")
    if x > 6:
        d.box(x - 1, 1, 18, x - 1, 3, 18, "quartz_pillar[axis=y]")
for z in (13, 15):                                                  # Latrines
    d.set(6, 1, z, stairs("quartz", "west"))
d.box(6, 1, 14, 7, 2, 14, "smooth_quartz")
d.box(6, 1, 16, 7, 2, 16, "smooth_quartz")
d.set(12, 1, 18, stairs("quartz", "south", top=True))
d.set(13, 1, 18, stairs("quartz", "south", top=True))
d.set(14, 1, 18, stairs("quartz", "south", top=True))
d.set(12, 2, 18, "decorated_pot")
d.set(10, 4, 15, LAMP)
d.set(14, 4, 15, LAMP)
d.box(17, 1, 18, 19, 1, 18, stairs("wood", "south"))

# ------------------------------------------------------------------------------------------------ The mess hall

MX1, MX2, MN, MS = 45, 58, 5, 23
ME = 10
d.clear(MX1, 1, MN, MX2, 20, MS)
d.walls(MX1, 1, MN, MX2, ME, MS, "wall")
d.walls(MX1, 1, MN, MX2, 2, MS, "foundation")
d.box(MX1 + 1, 0, MN + 1, MX2 - 1, 0, MS - 1, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "red_terracotta")
d.gable_roof(MX1 - 1, MN - 1, MX2 + 1, MS + 1, ME, "z", "roof", "wall")
d.box(44, ME, 4, 44, ME, 24, stairs("trim", "east", top=True))
for z in (5, 11, 17, 23):
    pier("west", MX1, z, 1, ME - 1, spike=False)
    d.set(44, ME, z, "accent")
    d.set(44, ME + 1, z, "trim_wall")
for z in (7, 13):
    slit("west", MX1, z, 4, 7, False, 2)
for x in (47, 55):
    slit("south", MS, x, 4, 7, False, 2)
for x in (51, 52):                                                  # A gable like a mouth
    d.box(x, 11, MS, x, 14, MS, "red_stained_glass")
for x in (50, 53):
    d.box(x, 11, MS, x, 13, MS, "red_stained_glass")
for x in range(49, 55):
    d.set(x, 10, MS + 1, stairs("trim", "north", top=True))
for x in (46, 49, 54, 57):
    pier("south", MS, x, 1, ME - 1, spike=False)
for z in (19, 20):                                                  # Doors
    d.door(MX1, 1, z, "east", hinge="left" if z == 19 else "right")
    d.set(MX1, 3, z, BARS)
d.box(44, 4, 18, 44, 4, 21, "trim")
for z in (18, 21):
    d.box(44, 1, z, 44, 3, z, "accent")
for x in (51, 52):
    d.door(x, 1, MS, "north", hinge="left" if x == 51 else "right")
    d.set(x, 3, MS, BARS)
# The cauldron
QX, QZ = 51.5, 11.5
IRON = "polished_deepslate"
for x, z, r in disc(QX, QZ, 4.3):
    if r <= 2.3:
        d.set(x, 3, z, IRON)
    if 1.7 < r <= 3.3:
        d.set(x, 4, z, IRON)
    elif r <= 3.3:
        d.set(x, 4, z, "shroomlight")
    if 3.2 < r <= 4.2:
        d.box(x, 5, z, x, 7, z, IRON)
        d.set(x, 8, z, "iron_block" if (x + z) % 5 == 0 else IRON)
    elif r <= 3.3:
        if r > 2.3:
            d.set(x, 4, z, IRON)
        d.set(x, 5, z, "shroomlight")
        d.set(x, 6, z, "shroomlight" if r < 2.6 else IRON)
        d.set(x, 7, z, "lime_stained_glass" if (x * 5 + z * 3) % 4 else "lime_concrete")
for x, z in ((49, 9), (54, 9), (49, 14), (54, 14)):
    d.box(x, 1, z, x, 3, z, IRON)
for x, z, r in disc(QX, QZ, 1.7):
    d.set(x, 0, z, "netherrack")
    d.set(x, 1, z, "fire")
for x, z, r in disc(QX, QZ, 2.9, 1.7):
    if d.get(x, 1, z) is None:
        d.set(x, 1, z, "blackstone_slab[type=bottom]")
d.set(50, 8, 11, "bone_block[axis=x]")                              # What floats in it
d.set(53, 8, 13, "bone_block[axis=z]")
skull(52, 8, 11, 3)
d.line(54, 7, 10, 57, 13, 10, "wood_beam[axis=y]")                  # The ladle
# Its gallery
d.box(46, 7, 6, 57, 7, 7, "floor")
d.box(46, 7, 8, 47, 7, 8, "floor")
d.box(56, 7, 6, 57, 7, 16, "floor")
d.flight(46, 1, 15, "north", 7, 1, "wood", "wood")
d.box(47, 8, 8, 47, 8, 8, "nether_brick_fence")
for x in (56, 57):
    d.set(x, 8, 16, "nether_brick_fence")
for z in range(13, 16):
    d.set(56, 8, z, "nether_brick_fence")
d.box(56, 1, 16, 56, 6, 16, "wood_beam[axis=y]")
# The kitchen under the gallery
d.box(46, 2, 5, 57, 6, 5, lambda x, y, z: "white_terracotta" if y % 2 else "red_terracotta")
for x in range(46, 58):
    d.set(x, 1, 6, ("furnace[facing=south]", "smoker[facing=south]", "blast_furnace[facing=south]", "crimson_planks", "cauldron", "barrel[facing=up]")[x % 6])
for x in (49, 55):
    d.set(x, 2, 6, "decorated_pot")
d.set(57, 1, 9, "crafting_table")
d.box(57, 1, 10, 57, 1, 13, "wood")
d.set(57, 2, 11, "lightning_rod[facing=up]")
d.set(57, 2, 13, "wither_skeleton_skull[rotation=4]")
d.loot(57, 1, 14, "kitchen", "west")
for x in (48, 54):
    lamp(x, 6, 7, "lantern")
# Tables, and a counter to queue at
for tz in (18, 21):
    for x in range(47, 51):
        d.set(x, 1, tz, "wood_slab[type=top]")
    for x in range(53, 57):
        d.set(x, 1, tz, "wood_slab[type=top]")
for x in (47, 48, 50, 53, 54, 55, 56):
    d.set(x, 1, 17, stairs("wood", "north"))
    if x != 50:
        d.set(x, 1, 19, stairs("wood", "south"))
    d.set(x, 1, 22, stairs("wood", "south")) if x != 54 else None
    d.set(x, 1, 20, stairs("wood", "north")) if x not in (50, 47, 48) else None
for x, z in ((47, 18), (50, 18), (54, 18), (56, 18), (48, 21), (53, 21), (55, 21)):
    d.set(x, 2, z, ("decorated_pot") if x % 2 else "candle[candles=2,lit=true]")
for z in (17, 20):
    d.box(46, ME, z, 57, ME, z, log("wood_beam", "x"))
    d.box(51, ME + 1, z, 52, ME + 6, z, "wood_beam[axis=y]")
    for x in (49, 54):
        lamp(x, 7, z, "soul_lantern", 2)
# The chimney
for y in range(13, 28):
    w = 3 if y < 26 else 4
    for x in range(52 - w, 52 + w):
        for z in range(12 - w, 12 + w):
            if x in (52 - w, 51 + w) or z in (12 - w, 11 + w):
                d.set(x, y, z, "accent" if y in (17, 26, 27) or x in (52 - w, 51 + w) and z in (12 - w, 11 + w) else "wall")
            else:
                d.clear(x, y, z, x, y, z)
for x in range(48, 56):
    for z in range(8, 16):
        if x in (48, 55) or z in (8, 15):
            if (x + z) % 2 == 0:
                d.set(x, 28, z, "trim_wall")
            d.set(x, 25, z, stairs("trim", toward(51.5, 11.5, x, z), top=True))
for x, z in ((48, 8), (55, 8), (48, 15), (55, 15)):
    d.box(x, 28, z, x, 29, z, "accent")
    d.set(x, 30, z, "trim_wall")

# ------------------------------------------------------------------------------------------------ The armoury

AX1, AX2, AN, AS = 45, 58, 25, 36
d.clear(AX1, 1, AN, AX2, 14, AS)
d.walls(AX1, 1, AN, AX2, 12, AS, "wall")
d.walls(AX1, 1, AN, AX2, 2, AS, "foundation")
d.box(46, 0, 26, 57, 0, 35, "polished_blackstone_bricks")
d.box(46, 6, 26, 57, 6, 35, "floor")
d.box(AX1, 12, AN, AX2, 12, AS, "flat_roof")
for side, plane, a, b in (("west", AX1, AN, AS), ("south", AS, AX1, AX2), ("north", AN, AX1, AX2), ("east", AX2, AN, AS)):
    crown(side, plane, a, b, 11)
    fangs(side, plane, a, b, 13, 4)
crown("west", AX1, AN, AS, 6)
for z in (25, 36):
    pier("west", AX1, z, 1, 10, spike=False)
for z in (28, 33):
    pier("west", AX1, z, 1, 10, spike=False)
for z in (30, 31):
    d.door(AX1, 1, z, "east", hinge="left" if z == 30 else "right")
    d.box(AX1, 3, z, AX1, 4, z, BARS)
for z in (26, 34):
    slit("west", AX1, z, 2, 3, False, 2)
    slit("west", AX1, z, 8, 9, False, 2)
slit("west", AX1, 30, 8, 9, False, 2)
for x in (47, 51, 55):
    slit("south", AS, x, 8, 9, False, 2)
    slit("south", AS, x, 2, 3, False, 2)
    slit("north", AN, x, 8, 9, False, 2)
# The counter: sign for your spear, sign for having signed
for z in range(26, 36):
    if z not in (34, 35):
        d.set(49, 1, z, "wood_slab[type=top]" if z != 26 else "wood")
        d.set(49, 3, z, BARS)
        d.set(49, 4, z, BARS)
        d.set(49, 5, z, BARS)
        if z % 3 == 0:
            d.set(49, 2, z, BARS)
d.set(49, 2, 31, "candle[candles=2,lit=true]")
d.set(47, 1, 27, "wood_fence")
d.set(47, 2, 27, "wood_pressure_plate")
d.box(46, 1, 26, 46, 1, 28, stairs("wood", "west"))
for z in (28, 30, 32):                                              # Racks
    if z == 30:
        continue
    for x in (52, 53, 54):
        d.set(x, 1, z, "wood_slab[type=top]")
        spear(x, 2, z)
for x in range(50, 57, 2):
    spear(x, 1, 26)
    d.set(x + 1, 1, 26, "smithing_table" if x == 54 else "wood_slab[type=top]")
    d.set(x + 1, 2, 26, "wither_skeleton_skull[rotation=0]" if x != 54 else "iron_trapdoor[facing=south,half=bottom,open=true]")
# The forge
d.box(57, 1, 28, 57, 4, 34, "polished_blackstone_bricks")
d.box(56, 1, 29, 56, 5, 33, "polished_blackstone_bricks")
d.box(56, 2, 30, 56, 3, 32, BARS)
d.box(57, 2, 30, 57, 2, 32, "lava")
d.box(57, 3, 30, 57, 3, 32, "air")
d.box(57, 5, 29, 57, 5, 33, "polished_blackstone_bricks")
d.box(56, 1, 30, 56, 1, 32, "magma_block")
d.set(54, 1, 30, "anvil[facing=west]")
d.set(53, 1, 34, "grindstone[face=floor,facing=south]")
d.set(56, 1, 35, "lava_cauldron")
d.set(54, 1, 35, "blast_furnace[facing=north]")
d.loot(51, 1, 35, "armory", "north")
lamp(47, 5, 31, "lantern")
lamp(52, 5, 30, "lantern")
d.box(56, 6, 30, 58, 18, 32, "wall")
d.box(56, 17, 30, 58, 17, 32, "accent")
for x in (56, 58):
    for z in (30, 32):
        d.box(x, 7, z, x, 18, z, "accent")
        d.set(x, 19, z, "trim_wall")
d.set(57, 19, 31, "netherrack")
d.set(57, 20, 31, "fire")
# Upstairs, the arms of someone much larger
d.flight(50, 1, 34, "north", 6, 1, "wood", "wood")
for z in range(29, 35):
    d.set(51, 7, z, "nether_brick_fence")
d.set(50, 7, 35, "nether_brick_fence")
d.box(48, 7, 27, 55, 7, 27, "iron_block")                           # The blade lies on trestles
d.box(48, 7, 28, 55, 7, 28, "iron_block")
d.set(47, 7, 27, "smooth_stone_slab[type=bottom]")
d.box(56, 7, 26, 56, 8, 29, GOLD)
d.box(57, 7, 27, 57, 7, 28, "crimson_planks")
for x in range(52, 56):                                             # And the helmet: horns, slits for eyes
    for z in range(32, 36):
        for y in range(7, 11):
            edge = x in (52, 55) or z in (32, 35) or y == 10
            if edge and not (y == 10 and x in (52, 55) and z in (32, 35)):
                d.set(x, y, z, "iron_block")
for z in (33, 34):
    d.set(52, 9, z, BLACK)
    d.set(52, 7, z, BARS)
d.set(53, 10, 31, BONE)
d.set(53, 11, 31, "pointed_dripstone[thickness=tip,vertical_direction=up]")
d.set(47, 7, 26, "barrel[facing=up]")
d.set(46, 7, 26, "barrel[facing=up]")
d.set(46, 7, 33, "crafting_table")
d.set(46, 7, 34, "target")
d.loot(46, 7, 35, "armory", "east")
lamp(49, 11, 31, "lantern")
lamp(54, 11, 30, "lantern")
for y in range(7, 13):
    d.set(46, y, 32, "ladder[facing=east]")

# ------------------------------------------------------------------------------------------------ The stables

SX1, SX2, SN, SS = 5, 18, 21, 36
SE = 9
d.clear(SX1, 1, SN, SX2, 17, SS)
d.walls(SX1, 1, SN, SX2, SE, SS, "wall")
d.walls(SX1, 1, SN, SX2, 2, SS, "foundation")
d.box(6, 0, SN + 1, 17, 0, SS - 1, "soul_soil")
for x in range(4, 20):                                              # A vault like a rib cage
    for z in range(SN, SS + 1):
        u = (x - 11.5) / 7.9
        high = SE + 1 + 5.2 * math.sqrt(max(0, 1 - u * u))
        inner = SE + 1 + 4.2 * math.sqrt(max(0, 1 - (u * 1.17) ** 2)) if abs(u) < 0.86 else SE
        rib = z in (21, 26, 31, 36)
        for y in range(SE, 17):
            if y <= high and (y > inner or z in (SN, SS)):
                d.set(x, y, z, "accent" if rib else "roof")
        if rib and abs(x - 11.5) > 1:
            d.set(x, int(high) + 1, z, stairs("trim", "east" if x < 12 else "west"))
for z in range(SN, SS + 1):
    for x in (11, 12):
        if z in (21, 26, 31, 36):
            d.box(x, 16, z, x, 17, z, "accent")
            d.set(x, 18, z, "trim_wall")
        else:
            d.set(x, 16, z, slab("trim"))
for z in (21, 26, 31, 36):
    d.box(19, 1, z, 19, SE, z, "accent")
    d.box(19, 1, z, 19, 2, z, "foundation")
    d.set(20, SE, z, stairs("trim", "west", top=True))
    d.set(19, SE + 1, z, "trim")
    d.set(20, SE + 1, z, "trim_wall")
BAYS = ((22, 25), (27, 30), (32, 35))
for i, (a, b) in enumerate(BAYS):                                   # Doors made for something else
    d.clear(SX2, 1, a, SX2, 8, b)
    d.clear(19, SE, a, 19, SE, b)
    d.set(SX2, 8, a, stairs("trim", "north", top=True))
    d.set(SX2, 8, b, stairs("trim", "south", top=True))
    d.box(SX2, 0, a, SX2, 0, b, "foundation")
    if i:
        d.box(6, 1, a - 1, 17, 4, a - 1, "wall")
        for x in range(6, 18):
            for y in range(5, 15):
                if d.get(x, y, a - 1) is None:
                    d.set(x, y, a - 1, BARS)
        d.box(7, 5, a - 1, 7, 8, a - 1, "accent")
        d.box(12, 5, a - 1, 12, 8, a - 1, "accent")
        d.clear(15, 1, a - 1, 16, 2, a - 1)
d.box(20, 9, 22, 23, 9, 25, "wood")                                 # It lifts like a visor
d.box(20, 9, 22, 20, 9, 25, "accent")
d.box(23, 9, 22, 23, 9, 25, "accent")
for z in (22, 25):
    d.set(23, 8, z, "trim_wall")
for z in (23, 24):
    d.set(23, 8, z, BONE)
for z in range(27, 31):                                             # The second is a grille, raised
    d.box(SX2, 6, z, SX2, 8, z, "copper_bars")
    d.set(SX2, 5, z, "copper_bars" if z % 2 else None)
for z in range(32, 36):                                             # The third is shut, with a little door for the keeper
    for y in range(1, 9):
        if d.get(SX2, y, z) is None:
            d.set(SX2, y, z, "accent" if y in (3, 7) else "wood")
d.clear(SX2, 1, 34, SX2, 2, 34)
d.door(SX2, 1, 34, "west")
# Stall one: the old one. A nest, a trough, a chain as thick as a person
for x, z in ((7, 22), (8, 22), (9, 22), (7, 25), (8, 25), (10, 23), (10, 24), (9, 25)):
    d.set(x, 1, z, "nether_wart_block" if (x + z) % 2 else "crimson_hyphae[axis=x]")
d.box(7, 0, 23, 9, 0, 24, "crimson_nylium")
d.set(6, 3, 23, "accent")
d.line(6, 4, 24, 6, 7, 24, CHAIN)
d.box(13, 1, 22, 15, 1, 22, "blackstone_slab[type=top]")
d.set(13, 2, 22, "bone_block[axis=x]")
d.set(14, 2, 22, "bone_block[axis=x]")
# Stall two: in training. A bone to chew on, a ball
d.box(8, 1, 28, 11, 1, 28, "bone_block[axis=x]")
for z in (27, 29):
    for x in (8, 11):
        d.set(x, 1, z, BONE)
d.set(14, 1, 30, "slime_block")
d.box(6, 1, 28, 6, 2, 29, "crimson_nylium")
# Stall three: something very small in a very large bed
d.set(7, 1, 33, "crimson_planks")
d.set(7, 1, 35, "crimson_planks")
d.set(7, 1, 34, "wood_slab[type=bottom]")
d.set(6, 1, 33, "crimson_planks")
d.set(6, 1, 35, "crimson_planks")
d.set(6, 1, 34, "crimson_planks")
d.set(7, 2, 34, "wood_trapdoor[facing=east,half=top,open=false]")
d.set(9, 1, 34, "flower_pot")
d.set(10, 1, 32, "turtle_egg[eggs=1,hatch=0]")
d.box(11, 1, 32, 13, 1, 32, "barrel[facing=up]")
d.set(12, 2, 32, "decorated_pot")
d.loot(14, 1, 32, "tools", "south")
# A saddle for three
d.box(12, 1, 35, 14, 1, 35, "wood_beam[axis=x]")
d.box(12, 2, 35, 14, 2, 35, "red_terracotta")
d.set(11, 2, 35, stairs("wood", "west"))
d.set(15, 2, 35, stairs("wood", "east"))
for a, b in BAYS:
    lamp(12, 11, a + 1, "soul_lantern", 3)

# ------------------------------------------------------------------------------------------------ The training pit

PX, PZ = 12.5, 43.5
for x, z, r in disc(PX, PZ, 7.2):
    if x < 6:
        continue
    if r <= 5.2:
        d.box(x, -4, z, x, 0, z, "air")
        d.set(x, -4, z, "soul_sand" if (x * 7 + z * 3) % 5 else "gravel")
        d.set(x, -5, z, "foundation")
    elif r <= 6.2:
        d.box(x, -4, z, x, 0, z, "foundation")
        d.set(x, -2, z, "accent")
        d.set(x, 1, z, "trim_wall")
    else:
        d.set(x, 0, z, "paving_2")
for i, x in enumerate(range(14, 19)):                               # Steps, from the east
    d.box(x, -4, 43, x, 0, 44, "air")
    y = -3 + i
    d.box(x, -4, 43, x, y - 1, 44, "foundation")
    d.box(x, y, 43, x, y, 44, stairs("trim", "east"))
d.clear(18, 1, 43, 19, 2, 44)
d.set(18, 1, 42, "accent")
d.set(18, 1, 45, "accent")
d.set(18, 2, 42, "soul_lantern")
d.set(18, 2, 45, "soul_lantern")
for x, z in ((9, 41), (10, 46), (13, 39)):                          # Dummies, dressed as the enemy
    d.set(x, -3, z, "blue_terracotta")
    d.set(x, -2, z, "cyan_terracotta")
    d.set(x, -1, z, "player_head[rotation=12]" if x < 13 else "player_head[rotation=0]")
d.set(12, -3, 47, "target")
d.set(8, -3, 44, "barrel[facing=up]")
spear(8, -3, 43)
d.set(14, -3, 40, "lightning_rod[facing=south]")
for x, way in ((5, "east"), (58, "west")):                          # Shields on the wall behind
    for z in (38, 42, 46):
        d.box(x, 1, z, x, 9, z, "accent")
        d.set(x, 10, z, stairs("trim", opposite(way)))
        d.set(x, 1, z, "foundation")
    for z in (39, 40, 41, 43, 44, 45):
        d.set(x, 9, z, stairs("trim", opposite(way), top=True))
    for z in (40, 44):
        d.set(x, 5, z, "iron_trapdoor[facing=" + way + ",half=bottom,open=true]")
        d.set(x, 6, z, f"{'red' if z == 40 else 'black'}_wall_banner[facing={way}]")
        d.set(x, 7, z, f"wither_skeleton_wall_skull[facing={way}]")
for z in (39, 48):                                                  # Benches round the rim
    for x in (11, 12, 13, 14):
        d.set(x, 1, 37 if z == 39 else 50, stairs("wood", "north" if z == 39 else "south"))

# ------------------------------------------------------------------------------------------------ The siege yard

TX, TZ = 51, 43                                                     # A trebuchet
d.box(45, 0, 38, 57, 0, 52, "road")
for x in (49, 53):
    d.box(x, 1, 38, x, 1, 48, log("wood_beam", "z"))
    for i in range(8):
        z1, z2 = 39 + i // 2, 47 - i // 2
        d.set(x, 2 + i, z1, "wood_beam[axis=y]")
        d.set(x, 2 + i, z2, "wood_beam[axis=y]")
    d.box(x, 10, 42, x, 10, 44, log("wood_beam", "z"))
    d.box(x, 5, 41, x, 5, 45, log("wood_beam", "z"))
    for z in (38, 48):
        d.set(x, 1, z, "accent")
d.box(49, 1, 38, 53, 1, 38, log("wood_beam", "x"))
d.box(49, 1, 48, 53, 1, 48, log("wood_beam", "x"))
d.box(48, 11, 43, 54, 11, 43, log("wood_beam", "x"))
for x in (49, 53):
    d.set(x, 11, 42, "accent")
    d.set(x, 11, 44, "accent")
d.line(51, 11, 43, 51, 24, 36, "wood_beam[axis=y]")
d.line(51, 12, 43, 51, 18, 39, "wood_beam[axis=y]")
d.line(51, 11, 43, 51, 8, 45, "wood_beam[axis=y]")
d.box(50, 4, 44, 52, 7, 46, "foundation")
d.box(50, 7, 44, 52, 7, 46, "accent")
d.set(51, 6, 47, "wither_skeleton_wall_skull[facing=south]")
d.box(51, 20, 36, 51, 23, 36, CHAIN)
d.box(51, 19, 36, 51, 19, 36, "magma_block")
for x, y, z in ((56, 1, 39), (57, 1, 39), (56, 1, 40), (57, 1, 40), (57, 1, 41), (56, 2, 39), (57, 2, 40), (46, 1, 38)):  # Shot
    d.set(x, y, z, "magma_block")
d.box(56, 1, 44, 57, 1, 46, "barrel[facing=up]")
d.set(57, 2, 45, "barrel[facing=up]")
d.set(56, 1, 42, "stonecutter[facing=north]")
# The ram, pointing at its own front door
for z in (49, 52):
    d.box(44, 1, z, 53, 1, z, log("wood_beam", "x"))
    for x in (45, 49, 52):
        d.set(x, 1, z, "accent")
    for x in (44, 48, 53):
        d.box(x, 2, z, x, 4, z, "wood_fence")
for x in range(44, 54):
    d.set(x, 5, 49, stairs("roof", "south"))
    d.set(x, 5, 52, stairs("roof", "north"))
    d.set(x, 6, 50, stairs("roof", "south"))
    d.set(x, 6, 51, stairs("roof", "north"))
    d.box(x, 5, 50, x, 5, 51, "wood") if x in (44, 48, 53) else None
d.box(44, 3, 50, 53, 3, 51, log("wood_beam", "x"))
for x in (46, 51):
    d.box(x, 4, 50, x, 5, 51, CHAIN)
d.box(42, 2, 50, 43, 4, 51, "blackstone")
d.set(42, 5, 50, BONE)
d.set(42, 5, 51, BONE)
d.set(41, 3, 50, "polished_blackstone_stairs[facing=east,half=top]")
d.set(41, 3, 51, "polished_blackstone_stairs[facing=east,half=top]")

# ------------------------------------------------------------------------------------------------ The parade ground

d.walls(20, 0, 28, 43, 0, 49, "paving_2")
for i, x in enumerate((24, 26, 28, 35, 37, 39)):                    # A mark for each soldier
    for z in range(31, 48, 2):
        d.set(x, 0, z, "chiseled_polished_blackstone")
d.box(30, 0, 25, 33, 0, 50, "road")
d.set(37, 0, 41, "soul_sand")                                       # One stands heavier than the rest
for z in (30, 36, 42, 47):                                          # Banners
    for x, s in ((22, 1), (41, -1)):
        d.set(x, 1, z, "foundation")
        d.box(x, 2, z, x, 11, z, "wood_beam[axis=y]")
        d.set(x, 12, z, GOLD)
        d.set(x, 13, z, "trim_wall")
        d.box(x - 1, 11, z, x + 1, 11, z, log("wood_beam", "x"))
        for a in (-1, 0, 1):
            for y in range(6 if a else 5, 11):
                d.set(x + a, y, z + 1, BLACK if y == 8 and a == 0 else GOLD if (y == 9 and a) or (y == 7 and not a) else RED)
            d.set(x + a, 11, z + 1, log("wood_beam", "x"))
for x in (27, 36):                                                  # At the gate, the notice boards
    d.set(x, 1, 49, "wood_fence")
    d.set(x, 2, 49, "wood")

d.save()
