"""A titan of bone breaks out of the ground and is held there by chains thicker than a man.

One hand claws at the roof of the cavern, the other pushes against the paving. The core in its ribs still burns. At its
feet: a padlock as big as a door, the key on a hook beside it, and the chair of the clerk who had to check it every hour.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "monuments"))
from kit import Design, stairs, slab, log
from sculpt import *
from sculpt import _v

S = 15
d = Design("chained_titan", "The Chained Titan", type="park", size=S, monument=True, world="nether")
BONE, STONE, IRON = "smooth_sandstone", "trim", "polished_blackstone"
M = 7.5

# ------------------------------------------------------------------------------------------------ The body

WAIST, CHEST = _v((7.7, 1.0, 6.6)), _v((7.3, 9.2, 6.9))
NECK = (6.7, 13.4, 7.2)
LEFT, RIGHT = (3.5, 11.7, 7.3), (11.0, 13.0, 7.0)                 # Shoulders: the right one goes up with its arm

spine = curve([(7.8, -1, 6.4), (7.9, 3, 5.4), (7.6, 8, 4.8), (7.2, 12, 5.6), NECK], [1.2, 1.1, 1.0, 1.0, 1.1])


def rib(y, side, wide, deep):
    """From the spine round to the breastbone, one clear layer below the next."""
    out = 7.5 + side * wide
    return curve([(7.6 + .4 * side, y, 4.9), (out - 1.0 * side, y, 4.7), (out, y, 6.6), (out - .7 * side, y, 5.0 + deep * .8), (7.5 + .9 * side, y - .3, 5.2 + deep)], [.55] * 5, steps=6)


ribs = union(*(rib(y, side, wide, deep) for y, wide, deep in ((9.5, 3.9, 4.6), (7.5, 4.0, 4.4), (5.5, 3.4, 3.6)) for side in (-1, 1)),
             *(curve([(7.7, 3.5, 5.2), (7.6 + 1.9 * side, 3.5, 4.9), (7.6 + 2.6 * side, 3.4, 6.6)], [.55, .5, .5]) for side in (-1, 1)))
breast = path([(7.4, 11.0, 8.9), (7.5, 8.6, 9.8), (7.5, 5.6, 9.1)], [.7, .75, .5])
collarbones = union(limb((7.2, 12.3, 8.6), LEFT, .75, .8), limb((7.2, 12.5, 8.6), RIGHT, .75, .8))
blades = union(egg((4.6, 10.9, 4.9), (1.5, 1.9, .65)), egg((10.0, 11.8, 4.8), (1.5, 1.9, .65)))
hips = both(egg((7.6, 1.4, 6.9), (4.2, 2.3, 2.6)), half_space((0, 3.0, 0), (0, 1, 0)))

# The arm that reaches up
ELBOW, WRIST = (13.2, 16.4, 6.4), (12.2, 20.0, 7.0)
raised = union(ball(RIGHT, 1.5), limb(RIGHT, ELBOW, 1.05, .85), ball(ELBOW, 1.05), limb(ELBOW, WRIST, .95, .8), egg((11.9, 21.1, 7.2), (1.7, 1.2, 1.05)))
claws = union(*(curve(points, [.7, .6, .55, .5], steps=4) for points in (
    [(10.7, 21.2, 7.4), (9.4, 22.0, 7.8), (8.7, 23.2, 8.4), (8.9, 24.3, 9.4)],
    [(11.3, 22.0, 7.0), (11.2, 23.2, 6.5), (11.3, 24.3, 6.7), (11.4, 24.6, 7.8)],
    [(12.7, 21.9, 7.2), (13.5, 22.8, 7.0), (14.0, 24.0, 7.4), (13.8, 24.5, 8.6)],
    [(12.4, 21.0, 8.0), (12.9, 21.4, 9.4), (12.7, 22.4, 10.2), (12.2, 23.3, 10.4)])))
# The arm that pushes
ELBOW2, WRIST2 = (1.7, 7.4, 8.2), (2.4, 2.6, 11.2)
pushing = union(ball(LEFT, 1.5), limb(LEFT, ELBOW2, 1.05, .85), ball(ELBOW2, 1.05), limb(ELBOW2, WRIST2, .95, .85), egg((2.5, 1.9, 11.7), (1.5, .9, 1.3)))
fingers = union(*(path(points, [.6, .55, .45]) for points in (
    [(1.4, 2.0, 12.4), (.8, 2.2, 13.4), (.6, 1.1, 14.4)], [(2.4, 2.0, 12.8), (2.4, 2.3, 13.8), (2.4, 1.1, 14.6)],
    [(3.5, 2.0, 12.4), (4.1, 2.2, 13.4), (4.4, 1.1, 14.2)], [(3.7, 1.9, 11.2), (4.8, 2.0, 11.2), (5.4, 1.1, 11.6)])))

HORN = curve([(3.2, 18.4, 8.0), (1.9, 18.8, 7.4), (1.0, 20.2, 7.4), (1.2, 22.2, 8.4), (2.6, 23.4, 9.8)], [1.0, .95, .8, .6, .45])
STUMP = path([(9.8, 18.6, 8.6), (11.0, 19.3, 9.0)], [1.0, .75])  # The other horn broke off long ago


# ------------------------------------------------------------------------------------------------ Chains

def chain(points, size=1.0, thick=.42):
    """Links of iron between these points, every second one turned on its side."""
    links, turn = [], 0
    for a, b in zip(points, points[1:]):
        a, b = _v(a), _v(b)
        length = float(np.linalg.norm(b - a))
        count = max(1, round(length / (1.5 * size)))
        ahead = (b - a) / length
        up = (0, 1, 0) if abs(ahead[1]) < .95 else (1, 0, 0)
        _, u, s = frame(ahead, up)
        for i in range(count):
            c = a + (b - a) * (i + .5) / count
            side = u if turn % 2 else s
            turn += 1
            p, q = c - ahead * .65 * size, c + ahead * .65 * size
            o = side * .62 * size
            links.append(path([p + o * .6, p + o, q + o, q + o * .6, q - o * .6, q - o, p - o, p - o * .6, p + o * .6], [thick] * 9))
    return union(*links)


a, u, s = frame(_v(WRIST) - _v(ELBOW), (0, 0, 1))
cuff = ring(_v(WRIST) - a * .3, 1.25, .4, (u, a, s), wide=.55)
a, u, s = frame(_v(WRIST2) - _v(ELBOW2), (0, 0, 1))
cuff2 = ring(_v(WRIST2) - a * .6, 1.25, .4, (u, a, s), wide=.55)
a, u, s = frame(_v(ELBOW) - _v(RIGHT), (0, 0, 1))
cuff3 = ring(_v(RIGHT) + a * 1.3, 1.45, .4, (u, a, s), wide=.5)
collar = ring((6.7, 13.6, 7.3), 1.8, .5, wide=.6)
chains = union(chain([(12.0, 12.6, 8.4), (13.5, 4.0, 13.4)]), chain([(13.0, 19.0, 6.0), (13.4, 1.6, 1.6)]),
               chain([(6.4, 13.4, 5.2), (1.9, 1.6, 1.4)]))

# ------------------------------------------------------------------------------------------------ The ground

for x in range(S):
    for z in range(S):
        r = math.hypot(x - 7.2, (z - 6.6) * 1.05)
        d.set(x, 0, z, "paving_2" if x in (0, S - 1) or z in (0, S - 1) else "paving" if r > 5.6 else "blackstone" if r > 4.4 else "magma_block")
        if 3.6 < r <= 5.2 and not (z > 10 and x < 5):             # Slabs of paving that it has pushed up
            roll = d.random.random()
            dx, dz = x - 7.2, z - 6.6
            away = ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")
            d.set(x, 1, z, "blackstone" if r < 4.4 else stairs("trim", {"east": "west", "west": "east", "north": "south", "south": "north"}[away]) if roll < .6 else slab("trim") if roll < .85 else None)
            if r < 4.4 and roll < .5:
                d.set(x, 2, z, stairs("trim", away) if roll < .25 else slab("paving"))

carve(d, [(union(spine, ribs, breast, collarbones, blades, hips, raised, claws, pushing, fingers), BONE),
          (union(HORN, STUMP), STONE), (union(chains, cuff, cuff2, cuff3, collar), IRON)], 1, 25)

# The skull, drawn by hand: a carved one is only a lump at this size. Four slices, the face last
SKULL = {                                                         # Rows from the crown at layer 20 down to the chin
    6: ["  ###  ", " ##### ", " ##### ", " ##### ", " ##### "],
    7: [" ##### ", "#######", "#######", "#######", "#######", " ##### "],
    8: [" ##### ", "#######", "#######", "#######", "#######", " ##### ", " #   # ", " #   # ", " #   # "],
    9: [" ##### ", "#######", "#######", "#######", "#######", " ##### ", " #   # ", " #   # ", " #   # ", "  ###  "],
    10: ["  ###  ", " ##### ", "#o###o#", "#oo#oo#", "#oo#oo#", " ##### ", " t   t ", "       ", " #   # ", " ##### "],
    11: ["       ", "#######", "# ### #", "#  #  #", " # # # ", "  # #  ", " F t F ", " f   f ", " F t F ", " ##### "],
}
for z, rows in SKULL.items():
    for i, row in enumerate(rows):
        for n, c in enumerate(row):
            x, y = 3 + n, 20 - i
            if c == " ":
                if z >= 9 and i >= 2:
                    d.clear(x, y, z, x, y, z)
            else:
                d.set(x, y, z, {"#": BONE, "o": "shroomlight", "F": "quartz_block", "f": "quartz_slab[type=top]", "t": "quartz_slab[type=top]" if i == 6 else "quartz_slab[type=bottom]"}[c])
for x in range(4, 9):                                             # Rounded edges and a scowl
    d.set(x, 20, 10, stairs(BONE, "north"))
for x, side in ((3, "east"), (9, "west")):
    d.set(x, 18, 11, stairs(BONE, side))
    d.set(x, 16, 11, stairs(BONE, side, top=True))
    d.set(x, 19, 10, stairs(BONE, side))
    for z in (7, 8, 9):
        d.set(x, 19, z, stairs(BONE, side))
for x, side in ((4, "east"), (8, "west")):
    d.set(x, 16, 11, stairs(BONE, side))
    d.set(x, 11, 11, stairs(BONE, side, top=True))
    d.set(x, 19, 11, stairs(BONE, "north"))
for x in (5, 6, 7):
    d.set(x, 18, 12, stairs(BONE, "north", top=True) if x == 6 else slab(BONE, top=True))
for x in (4, 8):
    d.set(x, 19, 12, stairs(BONE, "north", top=True))
    d.set(x, 20, 9, stairs(BONE, "east" if x == 4 else "west"))
for y in range(15, 20):                                           # The back of the head, less like a box
    d.set(3, y, 7, stairs(BONE, "east") if y == 19 else None)
    for x in range(4, 9):
        d.set(x, y, 5, BONE if 16 <= y <= 18 and 5 <= x <= 7 else stairs(BONE, "south", top=y == 15) if y in (15, 19) and 5 <= x <= 7 else None)
for x, side in ((3, "south"), (9, "south")):
    for y in (16, 17, 18):
        d.set(x, y, 7, stairs(BONE, side))

# The core, still burning behind the ribs
for x in range(5, 10):
    for y in range(5, 11):
        for z in range(6, 9):
            r = math.dist((x, y / 1.25, z), (7, 7.6 / 1.25, 7))
            if d.get(x, y, z) is None and r < 1.8:
                d.set(x, y, z, "shroomlight" if r < 1.3 else "magma_block")
for x, z in ((1, 1), (13, 1), (13, 12)):                          # What the chains are bolted to
    d.box(x - 1, 1, z - 1, x + 1, 1, z + 1, "foundation")
# The padlock on the last one, its key within reach of anybody but the titan
d.box(12, 1, 13, 14, 3, 13, "gilded_blackstone")
d.box(13, 1, 13, 13, 2, 13, "black_concrete")
d.set(12, 4, 13, stairs("polished_blackstone", "east"))
d.set(14, 4, 13, stairs("polished_blackstone", "west"))
d.set(9, 1, 13, "trim_wall")
d.set(9, 2, 13, "trim")
d.set(9, 2, 14, "tripwire_hook[facing=south]")
d.set(9, 3, 13, "lantern")
d.set(8, 1, 13, stairs("wood", "north"))
d.save()
