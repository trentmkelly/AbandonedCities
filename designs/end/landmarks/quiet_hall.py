import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..", "..", "monuments")]
import numpy as np
from kit import Design, stairs, slab, SIDES, ORDER, opposite
import sculpt
from sculpt import carve, curve, limb, ball, egg, both, minus, union, blend, path, turned_on_lathe, half_space, block as brick

plain = sculpt.shaped
sculpt.shaped = lambda material, ending: plain(material.removesuffix("_block"), ending)      # purpur_block, but purpur_stairs

# Where they met, when they still did. The stone ribs of the roof close over it from both sides like fingers, and so it goes on inside.
S = 29
d = Design("quiet_hall", "Quiet hall", type="great", size=S, world="end")
C, M = 14, 14.5
CELLS = [(x, z) for x in range(S) for z in range(S)]
HALF, EAVE, TOP = 11.2, 8.0, 34.0              # Half the width, where the walls begin to lean in, and the ridge
FRONT, APSE = 26, 10.5                         # The front wall fills this row; the round end begins here
UP = 8                                         # The gallery
TX, TZ, CELL = 3, 23, 27                       # The stair tower, and the room at its top
STONES, INK = "polished_blackstone_bricks", "polished_blackstone"
BIG = (HALF ** 2 + (TOP - EAVE) ** 2) / (2 * HALF)


def hull(by, front):
    """The hall itself, shrunk by so much on every side."""
    half, top = HALF - by, TOP - by * 1.6
    big = (half ** 2 + (top - EAVE) ** 2) / (2 * half)

    def field(x, y, z):
        t = np.clip((APSE - z) / (APSE - .4 - by), 0, 1.2)
        wide = np.sqrt(np.maximum(1 - t ** 2.1, 0))
        up = np.maximum(y / (1 - .33 * t ** 2.4) - EAVE, 0)
        w = np.sqrt(np.maximum(big ** 2 - up ** 2, 0)) - (big - half)
        w = np.where(up > top - EAVE, -1, w)
        return np.maximum(np.where(t >= 1, 1, np.abs(x - M) - w * wide), z - front)
    return field


def w_at(y):
    return math.sqrt(max(BIG ** 2 - max(y - EAVE, 0) ** 2, 0)) - (BIG - HALF)


def free(x, y, z, block):
    if d.get(x, y, z) is None:
        d.set(x, y, z, block)


def low(y):
    return half_space((0, y, 0), (0, 1, 0))


def high(y):
    return half_space((0, y, 0), (0, -1, 0))


# ---------------------------------------------------------------------------- The ground
at = lambda f, x, y, z: float(f(np.array(x + .5), np.array(y + .5), np.array(z + .5)))
outer, inner, lined = hull(0, 27), hull(1.3, 26), hull(2.2, 26)
for x, z in CELLS:
    edge = at(outer, x, 1, z)
    d.set(x, 0, z, "foundation" if edge < 0 else "paving_2" if edge < 1 else "paving" if edge < 3.2 or z > 25 else "grass")
d.box(12, 0, 27, 16, 0, 28, "paving_2")

# ---------------------------------------------------------------------------- Shell, and a dark skin inside
carve(d, [(both(minus(outer, inner), low(9.0)), "wall"), (both(minus(outer, inner), high(9.0)), "roof"),
          (both(minus(inner, lined), high(1)), STONES)], 1, 34, only_full=("wall", STONES))
for x, z in CELLS:                              # The front wall
    for y in range(1, 34):
        if z == FRONT and at(outer, x, y, z) <= 0:
            d.set(x, y, z, "wall")
    if at(inner, x, 1, z) <= 0:
        d.set(x, 0, z, INK)
carve(d, [(both(minus(hull(-.6, 28), hull(.9, 28)), half_space((0, 0, 26.0), (0, 0, -1)), half_space((0, 0, 27.4), (0, 0, 1)), high(3)), "trim")], 1, 36)
for x, z in CELLS:                              # A plinth, and a band where wall and roof meet
    if at(outer, x, 1, z) <= 0 and any(at(outer, x + dx, 1, z + dz) > 0 for dx, dz in SIDES.values()):
        d.box(x, 1, z, x, 2, z, "foundation")
        if z < FRONT:
            d.set(x, 8, z, "accent")

# ---------------------------------------------------------------------------- Fingers of stone over the roof, from the left and from the right
def finger(side, z, reach=1.0, thick=1.05):
    X = lambda off: M + side * off
    pts = [(X(13.1), 0, z), (X(12.9), 4, z), (X(12.2), 8.5, z), (X(w_at(14) + 1.0), 14, z), (X(w_at(20) + 1.1), 20, z), (X(w_at(26) + 1.2), 26, z), (X(2.2), 32.2, z),
           (X(-.6), 35.0, z), (X(-3.4), 32.4, z), (X(-3.4 - 1.9 * reach), 32.4 - 4.2 * reach, z)]
    bones = curve(pts, [thick + .25, thick, thick, thick, thick, thick, .95, .95, .9, .7], 6)
    knuckles = [ball(pts[i], thick + r) for i, r in ((3, .35), (5, .32), (7, .25))]
    return union(bones, limb(pts[0], (X(13.0), 1.4, z), 1.45, 1.35), *knuckles)


west, east = [(7.5, .85), (13.5, 1.05), (18.5, .8)], [(10.5, .9), (16.5, 1.05), (22.5, .8)]
fingers = [finger(-1, z, reach) for z, reach in west] + [finger(1, z, reach) for z, reach in east]
carve(d, [(union(*fingers), "trim")], 1, 37, keep=False)
inside_only = [(x, y, z) for (x, y, z) in list(d.blocks) if y > 0 and at(lined, x, y, z) <= 0 and z < FRONT]
for each in inside_only:
    del d.blocks[each]
# Around the end there are three more, that only reach its shoulder
def skin(a, y, by):
    """The point of the round end in this direction, `by` blocks outside the wall."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    far = 14.0
    while far > .3 and float(outer(np.array(M + ca * far), np.array(y * 1.0), np.array(APSE + sa * far))) > 0:
        far -= .1
    return M + ca * (far + by), y, max(.75, APSE + sa * (far + by))


for a, tall in ((228, 19), (270, 22), (312, 19)):
    pts = [skin(a, 0, 1.3), skin(a, 5, .9), skin(a, 9, .8), skin(a, 14, .9), skin(a, tall, .7)]
    carve(d, [(union(curve(pts, [1.3, 1.0, .95, .95, .6]), ball(pts[3], 1.25)), "trim")], 1, 24, keep=True)

# Slits between them, higher than anybody's eyes
for z in (8, 9, 13, 17, 18, 22):
    for x in range(S):
        for y in range(4, 8):
            if d.get(x, y, z) in ("wall", STONES) and (x < 6 or x > 22):
                d.set(x, y, z, "purple_stained_glass" if y < 7 else "accent")

# ---------------------------------------------------------------------------- The front: a tall window that covers itself
for x in range(S):
    for y in range(10, 31):
        off = abs(x - C)
        if off <= w_at(y + 2.2) - 2.2 and y < 29:
            d.set(x, y, FRONT, "magenta_stained_glass" if off + abs(y - 18) * .5 < 3 else "purple_stained_glass")
parts = []
for side in (-1, 1):
    X = lambda off: M + side * off
    tips = {1: 27.0, 3: 28.0, 5: 25.0, 7: 20.5}
    for off, tip in tips.items():
        lean = {1: .15, 3: .05, 5: -.35, 7: -.8}[off]
        parts += [limb((X(off), 11.5, 27.5), (X(off + lean), tip, 27.35), .62, .5), ball((X(off + lean * .5), (tip + 12) / 2 + .7, 27.5), .74)]
    parts += [egg((X(4.0), 10.6, 27.6), (4.0, 2.1, .95)), curve([(X(5.6), 1, 27.7), (X(5.7), 5, 27.7), (X(4.8), 9.6, 27.6)], [1.25, 1.0, 1.35]), limb((X(5.6), 0, 27.6), (X(5.6), 1.6, 27.6), 1.6, 1.5)]
carve(d, [(union(*parts), "trim")], 1, 30, keep=False)
# The way in, between the wrists
for y in range(1, 8):
    for x in range(11, 18):
        off = abs(x - C)
        arch = off <= 1 and y <= 5 or off == 0 and y == 6
        if arch:
            d.clear(x, y, FRONT, x, y, 28)
        elif off <= 2 and y <= 6 or off <= 1 and y <= 7:
            d.set(x, y, 27, "trim")
for x, side in ((13, "west"), (15, "east")):
    d.set(x, 6, 27, stairs("trim", side, top=True))
    d.set(x, 6, 26, stairs("trim", side, top=True))
d.set(C, 7, 27, "lamp")
d.set(C, 8, 27, slab("trim"))


# ---------------------------------------------------------------------------- The needle beside it, with the stairs
in_tower = lambda x, z, by=0: max(abs(x - TX), abs(z - TZ)) <= 3 + by and abs(x - TX) + abs(z - TZ) <= 5 + by
within = lambda x, z: max(abs(x - TX), abs(z - TZ)) <= 2
LID = CELL + 8
for x, z in CELLS:
    if in_tower(x, z):
        d.set(x, 0, z, "trim")
        for y in range(1, LID + 1):
            if within(x, z):
                d.clear(x, y, z, x, y, z)
            else:
                middle = x == TX or z == TZ
                corner = abs(x - TX) + abs(z - TZ) == 5
                d.set(x, y, z, "foundation" if y < 3 else "trim" if corner or y in (CELL, CELL - 1, LID) else "accent" if middle else "wall")
spire = turned_on_lathe((TX + .5, 0, TZ + .5), [(LID - .1, 3.5), (LID + .9, 3.4), (LID + 1.6, 2.7), (LID + 3.4, 1.5), (LID + 5.6, .95), (44, .5), (45, .45)])
carve(d, [(spire, "roof")], LID, 44)
for k, y in enumerate((12, 17, 22)):            # Slits
    for dx, dz in ((-3, 0), (0, 3), (0, -3)):
        x, z = TX + dx, TZ + dz
        d.box(x, y, z, x, y + 2, z, "purple_stained_glass")
for y in (CELL + 4, CELL + 5, CELL + 6):        # The room at the top can only see the sky
    for dx, dz in SIDES.values():
        d.set(TX + 3 * dx, y, TZ + 3 * dz, "tinted_glass" if y < CELL + 6 else "purple_stained_glass")
WIND = [(0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2)]
d.box(TX - 1, 0, TZ - 1, TX + 1, CELL, TZ + 1, "accent")
for y in range(3, CELL, 4):
    for dx, dz in ((1, 0), (-1, 0)) if y % 8 == 3 else ((0, 1), (0, -1)):
        d.set(TX + dx, y, TZ + dz, "lamp")
i, h = 12, 0
last = {}
while h <= CELL * 2:
    dx, dz = WIND[i % 16]
    y = (h + 1) // 2
    if y:
        d.set(TX + dx, y, TZ + dz, "trim" if h % 2 == 0 else slab("trim"))
    last[dx, dz] = h
    i += 1
    if h == CELL * 2:
        break
    if not (h == UP * 2 and i % 16 == 13):
        h += 1
for (dx, dz), h in last.items():                # The floor of the room, but for the way up
    if h < CELL * 2 - 7:
        d.set(TX + dx, CELL, TZ + dz, "trim")
for y in (0, UP):
    d.clear(TX + 3, y + 1, TZ, TX + 6, y + 4, TZ)
    d.box(TX + 3, y, TZ, TX + 5, y, TZ, "trim") if y else None

# ---------------------------------------------------------------------------- Floors, the gallery, and the wall that nobody sees past
inside = lambda x, y, z: at(lined, x, y, z) <= 0 and not in_tower(x, z)
for x, z in CELLS:
    if inside(x, 2, z):
        d.set(x, 0, z, "purpur_block" if x == C and z > 14 else INK if (x + z) % 2 else "deepslate_tiles")
        if z >= 14 and (abs(x - C) >= 5 or z >= 22):
            d.set(x, UP, z, "floor")
            if abs(x - C) == 5 and z < 22 or z == 22 and abs(x - C) < 5 or z == 14:
                d.set(x, UP, z, "purpur_block")
                d.set(x, UP + 1, z, "purpur_block" if (x + z) % 4 == 1 else "crimson_fence")
        if z == 22:
            for y in range(1, UP):
                d.set(x, y, z, "purpur_pillar[axis=y]" if x in (8, 11, 17, 20) else STONES)
        if z == 5:
            for y in range(1, UP + 1):
                d.set(x, y, z, "purpur_pillar[axis=y]" if x in (8, 11, 17, 20) else STONES if y < UP else "purpur_block")
for x in (9, 10, 18, 19):                       # Two ways round it
    d.clear(x, 1, 22, x, 4, 22)
for x in (9, 19):                               # And two behind the figure
    d.clear(x, 1, 5, x, 4, 5)

# ---------------------------------------------------------------------------- Trees that never saw a sky
def bough(points, thick=.55):
    return union(*(limb(a, b, thick) for a, b in zip(points, points[1:])))


BUDS = []


def tree(x, z, side, form):
    """A trunk at the edge of the gallery, that forks at right angles like the ones outside."""
    X, Z = x + .5, z + .5
    s = side                                    # Towards the middle
    parts = [limb((X, 0, Z), (X, 11, Z), .6, .6), limb((X, 0, Z), (X, 1.2, Z), 1.25, .9)]
    ways = {0: [[(X, 11, Z), (X + 1 * s, 12.5, Z), (X + 1 * s, 18.5, Z)], [(X + s, 16, Z), (X + s, 16.5, Z + 2), (X + s, 20.5, Z + 2)], [(X, 11, Z), (X, 11.5, Z - 2), (X, 15.5, Z - 2)],
                [(X + s, 18.5, Z), (X + 3 * s, 19, Z), (X + 3 * s, 23.5, Z)], [(X, 12.8, Z), (X - 2 * s, 13.2, Z), (X - 2 * s, 15.5, Z)]],
            1: [[(X, 11, Z), (X, 17, Z)], [(X, 13, Z), (X + 2 * s, 13.5, Z), (X + 2 * s, 20.5, Z)], [(X, 15, Z), (X, 15.5, Z + 2), (X, 18.5, Z + 2)],
                [(X + 2 * s, 17.5, Z), (X + 2 * s, 18, Z - 2), (X + 2 * s, 23.5, Z - 2)], [(X, 11.5, Z), (X, 12, Z - 2), (X, 14.5, Z - 2)]]}[form]
    for way in ways:
        parts.append(bough(way))
        BUDS.append(way[-1])
    carve(d, [(union(*parts), "purpur_block")], 1, 26, bias=.45, keep=False)


for x, side in ((10, 1), (18, -1)):
    for k, z in enumerate((20, 15)):
        tree(x, z, side, (k + (side < 0)) % 2)
for x, y, z in BUDS:
    x, y, z = int(x), int(y) + 1, int(z)
    if inside(x, y + 1, z):
        d.set(x, y, z, "lamp")
        d.set(x, y + 1, z, "purpur_slab[type=bottom]")
        for dx, dz in SIDES.values():
            if d.get(x + dx, y, z + dz) is None:
                d.set(x + dx, y - 1, z + dz, stairs("purpur", "east" if dx < 0 else "west" if dx > 0 else "south" if dz < 0 else "north", top=True)) if d.get(x + dx, y - 1, z + dz) is None else None

# ---------------------------------------------------------------------------- The one at the end
V = lambda dx, y, z: (M + dx, y, z)
seat = [brick(V(0, .7, 10.2), (4.6, .8, 5.0), round=.3), brick(V(0, 3.2, 8.0), (4.1, 3.2, 2.7), round=.4)]
robe = [limb(V(0, 7, 7.2), V(0, 11.5, 8.0), 2.6, 2.6), limb(V(-2.7, 11.9, 7.9), V(2.7, 11.9, 7.9), 1.6), egg(V(0, 7.0, 7.6), (3.8, 1.9, 2.8))]
hands = []
for side in (-1, 1):
    robe += [limb(V(1.9 * side, 6.9, 8), V(2.5 * side, 7.0, 12.0), 1.55, 1.35), limb(V(2.5 * side, 6.6, 12.1), V(2.4 * side, 1.9, 12.2), 1.25, 1.4),
             limb(V(3.6 * side, 11.6, 8.2), V(3.6 * side, 9.0, 11.6), 1.35, 1.15)]
    hands += [limb(V(2.4 * side, 1.9, 13.2), V(2.6 * side, 1.8, 14.6), .8, .65), limb(V(3.5 * side, 9.0, 12.3), V(2.4 * side, 12.0, 12.5), .95, .75), brick(V(2.0 * side, 13.0, 12.5), (1.5, 1.1, .55), round=.2)]
hood = [egg(V(0, 15.1, 9.0), (3.3, 3.7, 2.9)), limb(V(0, 11.5, 7.6), V(0, 15, 8.2), 2.6, 2.7)]
carve(d, [(union(*seat), INK), (blend(.6, *robe), "roof"), (union(*hood), "roof"), (union(*hands), "trim")], 1, 20)
for x in range(12, 17):                         # No face behind the hands, only the dark
    for y in range(13, 18):
        if abs(x - C) + max(0, y - 16) <= 2:
            d.clear(x, y, 11, x, y, 11)
            d.set(x, y, 10, "black_concrete")
POST = "trim_wall[east=none,north=none,south=none,up=true,west=none]"
for x, tip in ((11, 16), (12, 18), (13, 17), (15, 17), (16, 18), (17, 16)):
    for y in range(14, tip + 1):
        d.set(x, y, 12, POST)
# It is hollow. Whoever climbs up in there looks out between its fingers
for y in range(1, 17):
    for x in range(12, 17):
        for z in range(5, 11):
            if x == C and z == 6 and y < 16 or y in (14, 15) and 13 <= x <= 15 and 6 <= z <= 9:
                d.clear(x, y, z, x, y, z)
            elif y < 13 and abs(x - C) <= 1 and z <= 7 or y >= 13 and abs(x - C) <= 2 and z < 10:
                free(x, y, z, "roof")
for x in range(13, 16):
    for z in range(6, 10):
        if (x, z) != (C, 6):
            d.set(x, 13, z, "purple_wool")
for y in range(1, 14):
    d.set(C, y, 6, "ladder[facing=west]")
d.clear(C, 15, 10, C, 15, 11)
d.loot(13, 14, 7, "vault", "east")
d.set(15, 14, 7, "purple_carpet")
for x in (12, C, 16):                           # Three narrow doors in the wall of the vestry: two cupboards, and a ladder
    d.door(x, 1, 5, "south", "crimson")
    if x != C:
        d.set(x, 1, 6, ("magenta" if x < C else "white") + "_shulker_box[facing=up]")
        d.set(x, 2, 6, "purple_carpet" if x < C else "carved_pumpkin[facing=north]")
for x in range(7, 22):                          # Pale light from behind, so that one sees its outline
    for z in range(0, 6):
        for y in range(10, 24):
            off = abs(x - C)
            if off in (2, 4, 6) and y < 24 - off * 1.1 and d.get(x, y, z) in ("roof", STONES) and at(outer, x, y, z) < 0:
                d.set(x, y, z, "magenta_stained_glass" if off < 3 else "purple_stained_glass")
for x, y in ((10, 9), (18, 9), (12, 9), (16, 9), (C, 9)):
    d.set(x, UP, 5, "lamp")

# ---------------------------------------------------------------------------- Seats. Each has its back to all the others
def chair(x, z, facing, y=1, back="purpur"):
    """A seat two blocks high, for long legs. `facing` is where the one who sits there looks."""
    dx, dz = SIDES[opposite(facing)]
    d.set(x, y, z, INK)
    d.set(x, y + 1, z, stairs(back, opposite(facing)))
    d.box(x + dx, y, z + dz, x + dx, y + 2, z + dz, INK)
    d.set(x + dx, y + 3, z + dz, f"{back}_block")
    d.set(x + dx, y + 4, z + dz, slab(back))


def screen(x1, x2, z, y=1, tall=4):
    """Folded, taller than we are."""
    for i, x in enumerate(range(x1, x2 + 1)):
        for up in range(tall):
            d.set(x, y + up, z, "crimson_trapdoor[facing=" + ("north" if i % 2 else "south") + ",half=bottom,open=true]" if up < tall - 1 else "purple_stained_glass_pane")


for z in (20, 17):
    chair(12, z, "west")
    chair(16, z, "east")
chair(C, 17, "south")
for z in (18, 15):
    screen(11, 13, z)
    screen(15, 17, z)
d.clear(13, 1, 15, 15, 4, 15)


def mirror(x, z, side, y=1, slip=False):
    """Behind cloth. `side` is where it would look."""
    dx, dz = SIDES[side]
    d.box(x - dx, y, z - dz, x - dx, y + 3, z - dz, "white_concrete")
    d.box(x, y, z, x, y + 3, z, "purple_wool")
    d.set(x, y, z, "light_blue_stained_glass")
    if slip:
        d.set(x, y + 1, z, "light_blue_stained_glass")
    d.set(x, y + 4, z, stairs("purpur", opposite(side), top=True))


def edge_x(z, y, side):
    """The outermost place inside, on this side."""
    row = [x for x in range(S) if inside(x, y, z) and inside(x, y + 2, z)]
    return min(row) if side < 0 else max(row)


for z, side, slip in ((20, 1, False), (15, 1, False), (15, -1, True), (11, -1, False), (11, 1, False)):
    mirror(edge_x(z, 2, side), z, "west" if side > 0 else "east", slip=slip)
mirror(C, 23, "south")
for y in range(1, 5):
    d.set(C, y, 22, STONES)

# ---------------------------------------------------------------------------- By the door: something to wear, for guests
wall_x = edge_x(24, 3, 1)
for z in (23, 24, 25):
    d.set(wall_x, 2, z, "purpur_slab[type=top]")
d.set(wall_x, 1, 25, "purpur_pillar[axis=y]")
d.set(wall_x, 3, 23, "carved_pumpkin[facing=west]")
d.set(wall_x, 3, 25, "carved_pumpkin[facing=west]")
d.set(wall_x, 5, 24, "purpur_slab[type=top]")
d.set(wall_x, 6, 24, "carved_pumpkin[facing=west]")
for x, z in ((11, 24), (17, 24), (21, 24), (8, 18), (20, 18), (7, 15), (21, 15)):
    d.set(x, UP, z, "lamp")

# ---------------------------------------------------------------------------- The gallery: more seats, and a harp behind its own screen
for z in (19, 16):
    chair(6, z, "west", UP + 1)
    chair(22, z, "east", UP + 1)
for x in range(13, 17):
    d.set(x, UP + 1, 24, "purpur_block" if x in (13, 16) else "purpur_slab[type=top]")
    d.box(x, UP + 2 - (x in (14, 15)) * 0, 24, x, UP + 5 - (x - 13) // 2, 24, "purpur_pillar[axis=y]" if x == 13 else "iron_chain[axis=y]")
    d.set(x, UP + 6 - (x - 13) // 2, 24, "purpur_stairs[facing=west,half=bottom]" if x > 13 else "purpur_block")
d.set(15, UP + 1, 25, "purpur_stairs[facing=west,half=bottom]")
d.set(18, UP + 1, 25, "purple_shulker_box[facing=up]")
d.loot(19, UP + 1, 25, "hall", "north")
for z in (24, 25):
    for y in (1, 2, 3, 4):
        d.set(21, UP + y, z, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]" if y > 1 else INK)

# ---------------------------------------------------------------------------- The vestry behind the wall
for x, colour in ((10, "purple"), (12, "black"), (13, "purple"), (15, "magenta"), (16, "black"), (18, "purple")):
    z = min((z for z in range(5) if inside(x, 4, z)), default=None)
    if z is not None:
        d.set(x, 4, z, colour + "_wall_banner[facing=south]")
        d.set(x, 5, z, slab("purpur"))
row = min(z for z in range(5) if inside(C, 2, z))
d.set(C, 1, row, "purpur_block")
d.set(C, 2, row, "purpur_block")
d.set(C, 3, row, "potted_red_mushroom")
d.set(17, 1, row, "black_shulker_box[facing=up]")
d.set(11, 1, row, "gray_shulker_box[facing=up]")
d.loot(12, 1, row, "records", "south")
d.set(12, UP - 1, 3, "lamp") if inside(12, UP - 1, 3) else None

# ---------------------------------------------------------------------------- The room in the needle, for one
top = CELL + 1
d.set(TX, top, TZ, "purpur_block")
d.box(TX, top + 1, TZ, TX, top + 3, TZ, "purple_wool")
d.set(TX, top + 4, TZ, "purpur_slab[type=bottom]")
d.set(TX, LID - 1, TZ, "lamp")
chair(TX - 1, TZ - 2, "north", top)
d.set(TX - 2, top, TZ - 2, "black_shulker_box[facing=up]")
d.loot(TX + 1, top, TZ - 2, "home", "south")

# ---------------------------------------------------------------------------- Outside
for x in (11, 17):
    d.set(x, 1, 28, "trim")
    d.box(x, 2, 28, x, 3, 28, "trim_wall")
    d.set(x, 4, 28, "lamp")
    d.set(x, 5, 28, slab("trim"))
for x, z, tall in ((26, 26, 3), (27, 13, 2), (1, 16, 2), (2, 4, 4), (26, 3, 3), (1, 10, 3), (25, 1, 2), (28, 19, 3)):
    if d.get(x, 1, z) is None and d.get(x, 2, z) is None:
        d.set(x, 0, z, "end_stone")
        d.box(x, 1, z, x, tall, z, "chorus_plant[up=true,down=true]")
        d.set(x, tall + 1, z, "chorus_flower[age=5]")
d.life(20, UP + 1, 15, "shulker")
d.save()
