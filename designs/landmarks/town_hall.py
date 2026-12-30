"""A town hall with a clock tower, an arcade under the council chamber, and a balcony above the square.

You come in low, under the chamber, and the staircase hall opens up behind it: one flight to a landing under a coloured
window, two flights back to the gallery and the doors of the council. The tower can be climbed past the clockwork to
the bells. The mayor has a way out that is not on any plan.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, SIDES, ORDER, opposite, stairs, slab, log

d = Design("town_hall", "Town hall")
rnd = d.random

G, P, U, A, RIDGE = 1, 9, 15, 21, 31        # ground, council floor, gallery floor, attic, the walk along the ridge
W, E, N, S = 3, 37, 3, 26                   # outer walls; the middle of everything is x = 20
MID = 14                                    # the wall between the front block and the staircase hall
FRONT = 27                                  # the middle bay stands one forward
TX, TZ = 6, 24                              # the middle of the tower, nine blocks wide
beam = log("wood_beam", "y")


def face(side):
    """Coordinates on a façade: along it, up, and out from the wall."""
    return {"south": lambda a, y, o, b: d.set(a, y, S + o, b), "north": lambda a, y, o, b: d.set(a, y, N - o, b),
            "west": lambda a, y, o, b: d.set(W - o, y, a, b), "east": lambda a, y, o, b: d.set(E + o, y, a, b),
            "bay": lambda a, y, o, b: d.set(a, y, FRONT + o, b)}[side]


def window(side, a, y, width, height, arch=False, hood=True, sill=True):
    """A window with its lowest left pane at a, y: panes set back, a sill, and a hood or an arch."""
    put = face(side)
    out = "south" if side == "bay" else side
    left, right = ("west", "east") if out in ("south", "north") else ("north", "south")
    for i in range(width):
        for h in range(height):
            put(a + i, y + h, 0, "glass_pane")
        if sill:
            put(a + i, y - 1, 1, slab("trim", True))
        if hood:
            put(a + i, y + height, 1, slab("trim"))
            put(a + i, y + height, 0, "trim")
    if arch and width > 1:
        put(a, y + height - 1, 0, stairs("trim", left, True))
        put(a + width - 1, y + height - 1, 0, stairs("trim", right, True))


# ---------------------------------------------------------------- The square in front, and the ground

d.box(0, 0, 0, 39, 0, 39, "paving")
for x in range(40):
    for z in range(27, 40):
        q = math.hypot(x - 20, z - 34)
        if 3.4 < q <= 4.4 or q <= 1.1:
            d.set(x, 0, z, "accent")
        elif q <= 3.4 and (abs(x - 20) == abs(z - 34) or x == 20 or z == 34):
            d.set(x, 0, z, "trim")
        elif q > 4.4 and (x % 6 == 2 or z % 6 == 4):
            d.set(x, 0, z, "paving_2")
d.box(0, 0, 0, 39, 0, 2, "cobbles")
d.box(0, 0, 0, 1, 0, 26, "cobbles")
d.box(39, 0, 0, 39, 0, 26, "cobbles")

# ---------------------------------------------------------------- Walls and floors

d.box(W, 0, N, E, 1, S, "foundation")
d.box(13, 0, S, 27, 1, FRONT, "foundation")
d.box(W + 1, G, N + 1, E - 1, G, S - 1, "paving")
# the front block
d.walls(W, 2, MID, E, A, S, "wall")
d.walls(W, 2, MID, E, P - 1, S, "accent")
d.box(W + 1, P, MID + 1, E - 1, P, S - 1, "floor")
d.box(W + 1, U, MID + 1, E - 1, U, S - 1, "floor")
d.box(W + 1, A, MID + 1, E - 1, A, S - 1, "floor")
# side wings and staircase hall
d.walls(W, 2, N, E, P - 1, MID, "accent")
d.walls(W, P, N, E, U, MID, "wall")
d.box(W + 1, P, N + 1, 9, P, MID - 1, "floor")
d.box(31, P, N + 1, E - 1, P, MID - 1, "floor")
d.box(W + 1, U, N + 1, 9, U, MID - 1, "flat_roof")
d.box(31, U, N + 1, E - 1, U, MID - 1, "flat_roof")
d.walls(10, 2, N, 30, A, MID, "wall")
d.walls(10, 2, N, 30, P - 1, MID, "accent")
# the middle bay of the front, one block forward
d.box(13, 2, S, 27, A, S, "air")
d.box(13, 2, S, 13, A, FRONT, "wall")
d.box(27, 2, S, 27, A, FRONT, "wall")
d.box(13, 2, FRONT, 27, A, FRONT, "wall")
d.box(14, P, S, 26, P, S, "floor")
d.box(14, A, S, 26, A, S, "floor")


def band(y, block, front=True):
    """A belt course that runs around the front block, standing out one."""
    for x in range(W - 1, E + 2):
        if not 12 <= x <= 28:
            d.set(x, y, S + 1, block("north"))
        elif front:
            d.set(x, y, FRONT + 1, block("north"))
    for z in range(MID, S + 1):
        d.set(W - 1, y, z, block("east"))
        d.set(E + 1, y, z, block("west"))


band(P, lambda s: stairs("trim", s, True))
band(U, lambda s: slab("trim", True))
band(A, lambda s: stairs("trim", s, True))
for y, low in ((P, True), (U, False)):
    for z in range(N - 1, MID):
        d.set(W - 1, y, z, stairs("trim", "east", True))
        d.set(E + 1, y, z, stairs("trim", "west", True))
    for x in range(W - 1, E + 2):
        if not 10 <= x <= 30:
            d.set(x, y, N - 1, stairs("trim", "south", True))
# Plinth
for x in range(W - 1, E + 2):
    d.set(x, 1, N - 1, stairs("trim", "south"))
    if not 13 <= x <= 27:
        d.set(x, 1, S + 1, stairs("trim", "north"))
for z in range(N, S + 1):
    d.set(W - 1, 1, z, stairs("trim", "east"))
    d.set(E + 1, 1, z, stairs("trim", "west"))


def pier(side, a, y1, y2, block="trim"):
    for y in range(y1, y2 + 1):
        face(side)(a, y, 1, block)


# ---------------------------------------------------------------- Façades

# East side, front block and wing
for a in (17, 21):
    window("east", a, 3, 2, 4, arch=True)
    window("east", a, P + 2, 2, 3)
    window("east", a, U + 2, 2, 2, hood=False)
for a in (5, 10):
    for side in ("west", "east"):
        window(side, a, 3, 2, 4, arch=True)
        window(side, a, P + 2, 2, 3)
for side in ("west", "east"):
    for a in (N, 8, 13):
        pier(side, a, 2, P - 1)
        pier(side, a, P + 1, U - 1)
    window(side, 16, 3, 2, 4, arch=True)
    window(side, 16, P + 2, 2, 3)
    window(side, 16, U + 2, 2, 2, hood=False)
    pier(side, 14, 2, P - 1), pier(side, 14, P + 1, U - 1), pier(side, 14, U + 1, A - 1)
pier("east", 19, 2, P - 1), pier("east", 19, P + 1, U - 1), pier("east", 19, U + 1, A - 1)
# Front, right of the middle bay
for a in (29, 32):
    window("south", a, 3, 2, 4, arch=True, hood=False)
    window("south", a, P + 2, 2, 3)
    window("south", a, U + 2, 2, 2, hood=False, sill=False)
# Back of the wings
for a in (5, 34):
    window("north", a, 3, 2, 4, arch=True)
    window("north", a, P + 2, 2, 3)
for a in (W, 8, 32, E):
    pier("north", a, 2, P - 1), pier("north", a, P + 1, U - 1)

# Balustrades on the wings, whose roofs are terraces
for x1, x2 in ((W, 9), (31, E)):
    d.walls(x1, U + 1, N, x2, U + 1, MID - 1, lambda x, y, z: "trim_wall" if z == N or x in (W, E) else None)
    for x in (x1, x2):
        for z in (N, 8):
            if x in (W, E) or z == N:
                d.box(x, U + 1, z, x, U + 2, z, "accent"), d.set(x, U + 3, z, slab("trim"))

# ---------------------------------------------------------------- The middle bay: arcade, balcony, council windows, gable

d.box(14, 2, S - 2, 26, P - 1, S, "air")                    # the arcade is hollow
d.box(13, 2, S - 3, 27, P - 1, S - 3, "accent")
for x in (13, 17, 23, 27):
    d.box(x, 2, FRONT, x, P - 1, FRONT, "trim")
    d.box(x, 2, FRONT + 1, x, 2, FRONT + 1, "trim")
    d.box(x, 3, FRONT + 1, x, P - 2, FRONT + 1, "accent")
    d.set(x, P - 1, FRONT + 1, "trim")
for x1, x2 in ((14, 16), (18, 22), (24, 26)):
    d.box(x1, 2, FRONT, x2, P - 2, FRONT, "air")
    d.box(x1, P - 1, FRONT, x2, P - 1, FRONT, "trim")
    d.set(x1, P - 2, FRONT, stairs("trim", "west", True))
    d.set(x2, P - 2, FRONT, stairs("trim", "east", True))
d.set(20, P - 2, FRONT, slab("trim", True))
d.box(14, G, S - 2, 26, G, FRONT, "paving_2")
for x in range(14, 27):
    d.set(x, G, FRONT + 1, stairs("trim", "north"))
d.box(14, P - 1, S - 2, 26, P - 1, S, "wood")
for x in (15, 20, 25):
    d.set(x, P - 2, S - 1, "iron_chain[axis=y]"), d.set(x, P - 3, S - 1, "redstone_lamp")
# Doors
d.clear(18, 2, S - 3, 22, 5, S - 3)
for x in (18, 22):
    d.box(x, 2, S - 3, x, 5, S - 3, "trim")
d.box(18, 6, S - 3, 22, 6, S - 3, "trim")
for x in (19, 20, 21):
    d.set(x, 4, S - 3, "glass_pane"), d.set(x, 5, S - 3, "glass_pane")
d.door(19, 2, S - 3, "north", hinge="left", open=True), d.door(20, 2, S - 3, "north"), d.door(21, 2, S - 3, "north", hinge="right")
for x in (15, 24):
    d.box(x, 3, S - 3, x + 1, 5, S - 3, "glass_pane")

# The balcony: big enough for a mayor, a brass band and a mistake
d.box(13, P, FRONT + 1, 27, P, FRONT + 2, "trim")
for x in range(13, 28):
    d.set(x, P, FRONT + 3, stairs("trim", "north", True))
    d.set(x, P + 1, FRONT + 2, "trim_wall")
for z in (FRONT + 1,):
    d.set(13, P + 1, z, "trim_wall"), d.set(27, P + 1, z, "trim_wall")
for x in (13, 17, 23, 27):
    d.set(x, P + 1, FRONT + 2, "accent"), d.set(x, P + 2, FRONT + 2, slab("trim"))
    d.set(x, P - 1, FRONT + 2, stairs("trim", "north", True))
# Council windows, two storeys high
for x1, x2 in ((14, 16), (18, 22), (24, 26)):
    d.box(x1, P + 1, FRONT, x2, A - 3, FRONT, "glass_pane")
    for x in range(x1, x2 + 1):
        d.set(x, P + 5, FRONT, "trim")
        d.set(x, A - 2, FRONT + 1, slab("trim"))
    d.set(x1, A - 3, FRONT, stairs("trim", "west", True)), d.set(x2, A - 3, FRONT, stairs("trim", "east", True))
for x in (13, 17, 23, 27):
    d.box(x, P + 1, FRONT + 1, x, A - 1, FRONT + 1, "trim")
for x in (19, 21):
    d.box(x, P + 6, FRONT, x, A - 3, FRONT, "trim_wall"), d.box(x, P + 1, FRONT, x, P + 4, FRONT, "trim")
for x in (15, 20, 25):
    d.clear(x, P + 1, FRONT, x, P + 2, FRONT)
    d.door(x, P + 1, FRONT, "north", open=x == 20)
    d.set(x, P, FRONT, "trim")
d.box(12, A, FRONT + 1, 28, A, FRONT + 1, "trim")
d.box(12, A - 1, FRONT + 1, 28, A - 1, FRONT + 1, lambda x, y, z: d.get(x, y, z) or stairs("trim", "north", True))

# ================================================================ The great roof

for i in range(5):
    x1, z1, x2, z2, y = W + i, MID + i, E - i, S - i, A + 1 + 2 * i
    d.walls(x1, y, z1, x2, y, z2, "roof")
    for x in range(x1, x2 + 1):
        d.set(x, y + 1, z1, stairs("roof", "south")), d.set(x, y + 1, z2, stairs("roof", "north"))
    for z in range(z1 + 1, z2):
        d.set(x1, y + 1, z, stairs("roof", "east")), d.set(x2, y + 1, z, stairs("roof", "west"))
d.box(8, RIDGE, 19, 32, RIDGE, 21, "flat_roof")
d.box(8, RIDGE - 1, 19, 32, RIDGE - 1, 21, "wood")
d.walls(7, RIDGE + 1, 18, 33, RIDGE + 1, 22, "iron_bars")
for x in (7, 33):
    for z in (18, 22):
        d.set(x, RIDGE + 1, z, "trim_wall"), d.set(x, RIDGE + 2, z, "trim_wall")

# The gable over the middle bay, and the roof behind it
for i in range(7):
    y = A + 3 + i
    for x, side in ((14 + i, "east"), (26 - i, "west")):
        for z in range(S, 17, -1):
            if A + 2 + 2 * (S - z) <= y:
                d.clear(x, A + 1, z, x, y - 1, z)
                d.set(x, y, z, stairs("roof", side) if i < 6 else slab("roof"))
                if i == 6:
                    d.set(x, y - 1, z, "roof")
for x in range(13, 28):
    out = abs(x - 20)
    top = {0: 33, 1: 33, 2: 31, 3: 31, 4: 28, 5: 28, 6: 25, 7: 25}[out]
    d.box(x, A + 1, FRONT, x, top, FRONT, "wall")
    d.set(x, top, FRONT, "trim")
    d.set(x, top + 1, FRONT, slab("trim"))
    if out in (1, 3, 5, 7):
        d.set(x, top + 1, FRONT, "trim_wall")
d.box(20, 34, FRONT, 20, 35, FRONT, "trim"), d.set(20, 36, FRONT, "lightning_rod[facing=up]")
d.box(19, 34, FRONT, 21, 34, FRONT, "trim")
# In the gable: a round window over the town's arms
for x in range(17, 24):
    for y in range(22, 32):
        q = math.hypot(x - 20, y - 28)
        if q <= 1.5:
            d.set(x, y, FRONT, "yellow_stained_glass" if q < 0.5 else "glass")
        elif q <= 2.4:
            d.set(x, y, FRONT + 1, "trim")
for x, y, b in ((19, 24, "accent"), (20, 24, "trim"), (21, 24, "accent"), (19, 23, "trim"), (20, 23, "accent"), (21, 23, "trim"), (20, 22, "trim")):
    d.set(x, y, FRONT + 1, b)
for x, side in ((19, "east"), (21, "west")):
    d.set(x, 22, FRONT + 1, stairs("trim", side, True))


def dormer(c, side):
    """A small gabled window in the steep roof, three blocks wide, centred on c along that side."""
    put = {"south": lambda a, y, i, b: d.set(a, y, S - i, b), "north": lambda a, y, i, b: d.set(a, y, MID + i, b),
           "east": lambda a, y, i, b: d.set(E - i, y, a, b), "west": lambda a, y, i, b: d.set(W + i, y, a, b)}[side]
    left, right = ("east", "west") if side in ("south", "north") else ("south", "north")
    for i in range(0, 3):
        for a in (c - 1, c, c + 1):
            for y in range(A + 1, A + 5):
                put(a, y, i, "air")
        for a in (c - 1, c + 1):
            for y in range(A + 1, A + 4):
                put(a, y, i, "wall")
        put(c - 1, A + 4, i, stairs("roof", left)), put(c + 1, A + 4, i, stairs("roof", right))
        put(c, A + 4, i, "roof"), put(c, A + 5, i, slab("roof"))
    put(c, A + 1, 0, "wall"), put(c, A + 2, 0, "glass_pane"), put(c, A + 3, 0, "glass_pane")
    put(c - 1, A + 4, -1, stairs("roof", left)), put(c + 1, A + 4, -1, stairs("roof", right)), put(c, A + 4, -1, slab("trim", True)), put(c, A + 5, -1, slab("roof"))


dormer(31, "south"), dormer(6, "north"), dormer(34, "north"), dormer(20, "east")

# ================================================================ The staircase hall: walls, glass roof, coloured window

d.box(11, 2, N + 1, 29, A, MID - 1, "air")
d.box(11, G, N + 1, 29, G, MID - 1, "paving")
for i in range(10):
    y = A + 1 + i
    for z in range(N, 20):
        solid = z in (N, 6, 10, MID - 1) or z >= MID or i in (0, 9)
        if z >= MID and A + 2 + 2 * (z - MID) > y:
            continue
        for x, side in ((10 + i, "east"), (30 - i, "west")):
            d.set(x, y, z, stairs("roof", side) if solid else "glass")
    d.set(20, A + 11, N, "roof")
for z in range(N, 19):
    d.set(20, A + 10, z, "roof"), d.set(20, A + 11, z, slab("roof"))
for i in range(10):
    d.box(11 + i, A + 1 + i, N, 29 - i, A + 1 + i, N, "wall")
    d.box(11 + i, A + 1 + i, MID, 29 - i, A + 1 + i, MID, "wall")
    # the raised edge of the back gable
    for x in (10 + i, 30 - i):
        d.set(x, A + 1 + i, N, "trim"), d.set(x, A + 2 + i, N, slab("trim"))
d.set(20, A + 11, N, "trim"), d.set(20, A + 12, N, "trim_wall"), d.set(20, A + 13, N, "trim_wall")
for x in (10, 30):
    d.box(x, A + 1, N, x, A + 2, N, "accent"), d.set(x, A + 3, N, slab("trim"))

# The window: a sun coming up behind the town, over its river
for x in range(15, 26):
    for y in range(7, 25):
        out = abs(x - 20)
        if y > 18 and math.hypot(out, y - 18) > 5.4:
            continue
        if out == 5 and y <= 18 or out <= 5 and y > 18 and math.hypot(out, y - 18) > 4.4 or y == 7:
            d.set(x, y, N, "trim"), d.set(x, y, N - 1, "trim")
            continue
        q, angle = math.hypot(out, y - 13), math.degrees(math.atan2(y - 13, x - 20))
        if y <= 9:
            colour = "blue" if (x + y) % 3 else "light_blue"
        elif y <= {0: 13, 1: 11, 2: 12, 3: 11, 4: 12}[out] - (0 if x > 20 else 1):
            colour = "brown" if (x + y) % 2 else "red"
        elif q <= 2.5:
            colour = "yellow"
        else:
            colour = "orange" if int(angle // 22.5) % 2 else "light_blue" if q > 5 else "white"
        d.set(x, y, N, colour + "_stained_glass")
for x in range(17, 24):
    for y in range(24, 31):
        q = math.hypot(x - 20, y - 27)
        if q <= 1.2:
            d.set(x, y, N, "yellow_stained_glass" if q < 0.5 else "glass")
        elif q <= 2.3 and y > 25:
            d.set(x, y, N - 1, "trim")
# Buttresses and side windows on the back wall
for x in (10, 13, 27, 30):
    d.box(x, 1, N - 1, x, 17, N - 1, "trim"), d.set(x, 18, N - 1, stairs("trim", "south"))
    d.box(x, 1, N - 2, x, 8, N - 2, "trim"), d.set(x, 9, N - 2, stairs("trim", "south"))
for a in (11, 28):
    window("north", a, 7, 2, 9, arch=True)
    window("north", a, 3, 2, 2, hood=False)
d.box(14, 6, N - 1, 26, 6, N - 1, "trim")
# Back door, under the landing
d.clear(19, 2, N, 21, 4, N)
d.box(18, 2, N - 1, 18, 5, N - 1, "trim"), d.box(22, 2, N - 1, 22, 5, N - 1, "trim"), d.box(18, 5, N - 1, 22, 5, N - 1, "trim")
d.set(19, 2, N, "trim"), d.set(19, 3, N, "trim"), d.set(19, 4, N, "trim"), d.set(21, 2, N, "trim"), d.set(21, 3, N, "trim"), d.set(20, 4, N, "trim"), d.set(21, 4, N, "trim")
d.door(20, 2, N, "south")
# High windows over the wing roofs
for x in (10, 30):
    for z in (5, 8, 11):
        d.box(x, U + 2, z, x, U + 4, z + 1, "glass_pane")
        d.set(x, U + 5, z, "trim"), d.set(x, U + 5, z + 1, "trim")

# ---- The stair itself

d.box(11, 5, 4, 29, 5, 6, "trim")
d.box(12, 5, 5, 28, 5, 5, "paving_2")
d.flight(18, 2, 10, "north", 4, width=5, material="trim", under="trim")
d.box(17, 2, 7, 17, 4, 10, "accent"), d.box(23, 2, 7, 23, 4, 10, "accent")
d.box(18, 2, 7, 22, 4, 7, "trim")
for i, z in enumerate((10, 9, 8, 7)):
    for x in (17, 23):
        d.set(x, 2 + i, z, "accent"), d.set(x, 3 + i, z, "trim_wall")
        for y in range(4 + i, 6):
            d.set(x, y, z, "air")
for x in (17, 23):
    d.box(x, 2, 11, x, 3, 11, "trim"), d.set(x, 4, 11, "redstone_lamp"), d.set(x, 5, 11, slab("trim"))
d.box(11, P, 11, 29, P, 13, "floor")
d.box(14, P, 11, 26, P, 11, "trim")
d.flight(13, 6, 7, "south", 4, width=3, material="trim", under="trim")
d.flight(29, 6, 7, "south", 4, width=3, material="trim", under="trim")
for i, z in enumerate((7, 8, 9, 10)):
    for x in (14, 26):
        d.box(x, 5 + i, z, x, 6 + i, z, "accent"), d.set(x, 7 + i, z, "trim_wall")
for x in list(range(15, 17)) + [24, 25]:
    d.set(x, 6, 6, "trim_wall")
d.box(14, P + 1, 11, 26, P + 1, 11, "trim_wall")
for x in (14, 17, 23, 26):
    d.box(x, 2, 11, x, P - 1, 11, "trim") if x in (14, 26) else d.box(x, 6, 11, x, P - 1, 11, "trim_wall")
    d.set(x, P + 1, 11, "accent"), d.set(x, P + 2, 11, "redstone_lamp"), d.set(x, P + 3, 11, slab("trim"))
for x in (14, 26):
    d.set(x, 6, 6, "accent"), d.set(x, 7, 6, "redstone_lamp"), d.set(x, 8, 6, slab("trim"))

# Opening between the entrance hall and the stairs
d.box(14, 2, MID, 26, P - 1, MID, "air")
for x in (14, 17, 23, 26):
    d.box(x, 2, MID, x, P - 1, MID, "trim")
d.box(14, P - 1, MID, 26, P - 1, MID, "trim")

# ================================================================ The clock tower

d.clear(TX - 4, 2, TZ - 4, TX + 4, 60, TZ + 4)
CLOCK, BELLS, TOP = 37, 47, 54
d.box(TX - 4, 0, TZ - 4, TX + 4, 1, TZ + 4, "foundation")
d.box(TX - 3, 1, TZ - 3, TX + 3, 1, TZ + 3, "paving_2")
d.walls(TX - 4, 2, TZ - 4, TX + 4, TOP - 1, TZ + 4, "wall")
d.walls(TX - 4, 2, TZ - 4, TX + 4, P - 1, TZ + 4, "accent")
for x in (TX - 4, TX + 4):
    for z in (TZ - 4, TZ + 4):
        d.box(x, 2, z, x, TOP - 1, z, "trim")


def around(y, reach, block):
    """A ring around the tower: `block` gets the side it faces."""
    for a in range(-reach, reach + 1):
        for x, z, side in ((TX + a, TZ - reach, "south"), (TX + a, TZ + reach, "north"), (TX - reach, TZ + a, "east"), (TX + reach, TZ + a, "west")):
            if 0 <= x < 40 and d.get(x, y, z) is None:
                d.set(x, y, z, block(side))


def tower_faces(put):
    """Calls put(a, y, out, block-setter) for the four faces; a runs from -4 to 4 across the face."""
    for dx, dz, side in ((0, 1, "south"), (0, -1, "north"), (1, 0, "east"), (-1, 0, "west")):
        def place(a, y, out, block, dx=dx, dz=dz):
            x, z = TX + dx * (4 + out) + (a * dz if dz else 0), TZ + dz * (4 + out) + (-a * dx if dx else 0)
            if 0 <= x < 40:
                d.set(x, y, z, block)
        put(place, side)


# Inside: a stair around an open shaft, always coming out in the north-east corner on the storeys of the house
corners = {"NE": (8, 21), "SE": (8, 26), "SW": (3, 26), "NW": (3, 21)}
order = ["NE", "SE", "SW", "NW"]
steps = {"NE": [(8, 23), (8, 24), (8, 25)], "SE": [(7, 26), (6, 26), (5, 26)], "SW": [(3, 25), (3, 24), (3, 23)], "NW": [(5, 21), (6, 21), (7, 21)]}
going = {"NE": "south", "SE": "west", "SW": "north", "NW": "east"}
rises = [2, 2, 2, 2, 2, 2, 2, 0, 2, 2, 2, 0, 3, 3, 2, 2, 3, 3]
level, corner = G, 0
for x in (5, 7):
    for z in (23, 25):
        d.box(x, 2, z, x, CLOCK - 1, z, beam)
for rise in rises:
    name = order[corner % 4]
    cx, cz = corners[name]
    if level > G:
        d.box(cx, level, cz, cx + 1, level, cz + 1, "wood")
    for i, (x, z) in enumerate(steps[name]):
        wide = [(x, z), (x + 1, z)] if name in ("NE", "SW") else [(x, z), (x, z + 1)]
        for sx, sz in wide:
            if i < rise:
                d.set(sx, level + 1 + i, sz, stairs("wood", going[name]))
            elif level + rise > G:
                d.set(sx, level + rise, sz, "wood")
    mx, mz = {"NE": (7, 24), "SE": (6, 25), "SW": (5, 24), "NW": (6, 23)}[name]
    middle = level + min(rise, 2)
    d.set(mx, middle + 1, mz, "wood_fence"), d.set(mx, middle, mz, "wood")
    level += rise
    corner += 1
assert level == CLOCK, level

d.box(TX - 3, CLOCK, TZ - 3, TX + 3, CLOCK, TZ + 3, lambda x, y, z: "wood" if not (x in (5, 6, 7, 8) and z in (26, 27)) else None)
for z in (26, 27):
    d.set(5, CLOCK, z, stairs("wood", "west"))
d.box(6, CLOCK + 1, 25, 8, CLOCK + 1, 25, "wood_fence")
d.set(6, CLOCK, 24, "air")
# The pendulum hangs from the clockwork to the foot of the stairs
d.box(6, 5, 24, 6, CLOCK + 1, 24, "iron_chain[axis=y]")
d.set(6, 4, 24, "waxed_copper_block"), d.set(6, 3, 24, "waxed_lightning_rod[facing=down]")
for x, z in ((6, 23), (6, 25), (5, 24), (7, 24)):
    d.set(x, 1, z, "polished_blackstone")
d.set(6, 1, 24, "waxed_cut_copper")
# The clockwork
for x in (5, 7):
    for z in (23, 25):
        d.box(x, CLOCK + 1, z, x, CLOCK + 6, z, "dark_oak_fence") if (x, z) != (7, 25) else d.box(x, CLOCK + 2, z, x, CLOCK + 6, z, "dark_oak_fence")
AXLE = 42
for a in (-3, -2, -1, 1, 2, 3):
    d.set(TX + a, AXLE, TZ, "waxed_lightning_rod[facing=east]")
    d.set(TX, AXLE, TZ + a, "waxed_lightning_rod[facing=south]")
d.set(TX, AXLE, TZ, "waxed_copper_block")
for a in (-1, 1):
    d.set(TX + a, AXLE, TZ, "waxed_cut_copper"), d.set(TX, AXLE, TZ + a, "waxed_cut_copper")
for dx in (-1, 0, 1):
    for dz in (-1, 0, 1):
        if dx or dz:
            d.set(TX + dx, AXLE - 2, TZ + dz, "waxed_cut_copper_slab[type=top]") if abs(dx) + abs(dz) == 1 else None
d.box(TX, CLOCK + 2, TZ, TX, AXLE - 1, TZ, "iron_chain[axis=y]")
d.box(TX, AXLE + 1, TZ, TX, BELLS - 1, TZ, "iron_chain[axis=y]")
d.loot(9, CLOCK + 1, 24, "tools", "west"), d.set(9, CLOCK + 1, 23, slab("wood", True)), d.set(9, CLOCK + 2, 23, "candle[candles=2]")
d.set(3, CLOCK + 1, 24, stairs("wood", "west"))


def clock(place, side):
    for a in range(-4, 5):
        for y in range(AXLE - 5, AXLE + 6):
            q = math.hypot(a, y - AXLE)
            if q <= 3.4:
                hour = (a, y - AXLE) in ((0, 3), (0, -3), (3, 0), (-3, 0))
                hand = (a, y - AXLE) in ((0, 0), (0, 1), (0, 2), (-1, 0), (-1, -1), (-2, -1))
                place(a, y, 0, "black_concrete" if hand else "black_concrete" if hour else "white_stained_glass" if abs(a) == 2 == abs(y - AXLE) else "white_concrete")
            elif 3.4 < q <= 4.5 and abs(a) <= 4:
                place(a, y, 1, "trim")


tower_faces(clock)


def shaft(place, side):
    """What the tower wears between its foot and the clock."""
    for y in (4, 12, 18, 25, 32):
        if side in ("north", "east") and y < 31:
            continue
        for up in range(3):
            place(0, y + up, 0, "glass_pane")
        place(0, y - 1, 1, slab("trim", True)), place(0, y + 3, 1, slab("trim"))
    if side in ("south", "west"):
        for a in (-2, 2):
            for y in range(P + 1, CLOCK - 2):
                place(a, y, 1, "accent" if y not in (P + 1, U, A, CLOCK - 3) else "trim")
    else:
        for a in (-2, 2):
            for y in range(RIDGE + 2 if side == "north" else A + 12, CLOCK - 2):
                place(a, y, 1, "accent")


tower_faces(shaft)
for y in (P, A):
    around(y, 5, lambda s: stairs("trim", s, True))
around(1, 5, lambda s: stairs("trim", s))
around(CLOCK - 2, 5, lambda s: stairs("trim", s, True))
around(CLOCK - 1, 5, lambda s: slab("trim"))
# A balcony all around the bells
around(BELLS - 1, 5, lambda s: stairs("trim", s, True))
around(BELLS, 5, lambda s: "trim")
around(BELLS, 6, lambda s: stairs("trim", s, True))
around(BELLS + 1, 6, lambda s: "trim_wall")

# The belfry
d.box(TX - 3, BELLS, TZ - 3, TX + 3, BELLS, TZ + 3, "wood")
for y in range(CLOCK + 1, BELLS + 1):
    d.set(9, y, 21, "ladder[facing=west]")
    d.set(10, y, 21, "wall")
d.set(TX, BELLS, TZ, "trim")


def arches(place, side):
    for a in (-2, -1, 0, 1, 2):
        for y in range(BELLS + 1, TOP - 1):
            place(a, y, 0, "air")
        place(a, BELLS, 0, "trim")
        place(a, TOP - 1, 0, "trim")
    place(-2, TOP - 2, 0, stairs("trim", {"south": "west", "north": "east", "east": "south", "west": "north"}[side], True))
    place(2, TOP - 2, 0, stairs("trim", {"south": "east", "north": "west", "east": "north", "west": "south"}[side], True))
    for y in range(BELLS + 1, TOP - 1):
        place(-3, y, 0, "accent"), place(3, y, 0, "accent")


tower_faces(arches)
d.box(TX - 3, TOP, TZ - 3, TX + 3, TOP, TZ + 3, "wood")
d.box(TX, TOP - 1, TZ, TX, TOP - 1, TZ, "iron_chain[axis=y]")
d.box(TX, TOP - 2, TZ, TX, TOP - 2, TZ, "waxed_exposed_copper")
d.box(TX - 1, TOP - 3, TZ - 1, TX + 1, TOP - 3, TZ + 1, "waxed_exposed_cut_copper")
for x, z, s in ((TX - 1, TZ, "west"), (TX + 1, TZ, "east"), (TX, TZ - 1, "north"), (TX, TZ + 1, "south")):
    d.set(x, TOP - 2, z, f"waxed_exposed_cut_copper_stairs[facing={opposite(s)},half=bottom]")
    d.set(x, TOP - 4, z, "waxed_exposed_cut_copper_slab[type=top]")
d.set(TX, TOP - 4, TZ, "iron_chain[axis=y]")
for x, z in ((TX - 2, TZ - 2), (TX + 2, TZ + 2), (TX - 2, TZ + 2)):
    d.set(x, TOP - 1, z, "bell[attachment=ceiling,facing=north]")
# Cornice, corner turrets and spire
around(TOP, 5, lambda s: stairs("trim", s, True))
d.walls(TX - 4, TOP, TZ - 4, TX + 4, TOP, TZ + 4, "trim")
for x in (TX - 4, TX + 4):
    for z in (TZ - 4, TZ + 4):
        d.box(x, TOP + 1, z, x, TOP + 3, z, "accent"), d.set(x, TOP + 4, z, "roof"), d.set(x, TOP + 5, z, "trim_wall")
for a in range(-3, 4):
    for x, z in ((TX + a, TZ - 4), (TX + a, TZ + 4), (TX - 4, TZ + a), (TX + 4, TZ + a)):
        d.set(x, TOP + 1, z, "trim_wall")
HEIGHT = 18
for h in range(HEIGHT):
    q = 3.7 * (1 - h / HEIGHT) ** 0.9 + 0.35
    for x in range(TX - 4, TX + 5):
        for z in range(TZ - 4, TZ + 5):
            a, b = abs(x - TX), abs(z - TZ)
            if max(a, b, (a + b) * 0.72) <= q:
                d.set(x, TOP + 1 + h, z, "roof")
for x, z, s in ((TX, TZ + 4, "north"), (TX, TZ - 4, "south"), (TX - 4, TZ, "east"), (TX + 4, TZ, "west")):
    dx, dz = SIDES[s]
    d.set(x + dx, TOP + 2, z + dz, "accent"), d.set(x + dx, TOP + 3, z + dz, "accent"), d.set(x + dx, TOP + 4, z + dz, stairs("roof", s))
d.set(TX, TOP + HEIGHT + 1, TZ, "roof"), d.set(TX, TOP + HEIGHT + 2, TZ, "trim_wall"), d.set(TX, TOP + HEIGHT + 3, TZ, "waxed_copper_block"), d.set(TX, TOP + HEIGHT + 4, TZ, "waxed_lightning_rod[facing=up]")

# Ways from the tower into the house, all in its north-east corner
for y in (G, P, U, A):
    d.clear(8, y + 1, TZ - 4, 9, y + 2, TZ - 4)
    d.box(8, y, TZ - 4, 9, y, TZ - 4, "trim")
d.clear(TX + 4, RIDGE + 1, 21, TX + 4, RIDGE + 2, 21)
d.set(TX + 4, RIDGE, 21, "trim")
d.clear(TX + 5, RIDGE + 1, 19, TX + 5, RIDGE + 3, 21)

# ================================================================ The corner turret of the mayor's room

QX, QZ = 36, 25
for y, reach in ((5, 0.6), (6, 1.5), (7, 2.1), (8, 2.6)):
    for x in range(QX - 3, 40):
        for z in range(QZ - 3, 29):
            if math.hypot(x - QX, z - QZ) <= reach and (x >= E or z >= S):
                d.set(x, y, z, "trim")
for y in range(P, A + 2):
    for x in range(QX - 3, 40):
        for z in range(QZ - 3, 29):
            q = math.hypot(x - QX, z - QZ)
            if q > 2.9:
                continue
            inside = q <= 1.9
            if y in (P, U, A):
                if x >= E or z >= S:
                    d.set(x, y, z, "floor" if inside else "trim")
            elif inside:
                d.set(x, y, z, "air")
            elif x >= E or z >= S:
                a, b = x - QX, z - QZ
                glazed = y - (P if y < U else U) in (2, 3, 4) and (abs(a) <= 1 or abs(b) <= 1) and y < A
                d.set(x, y, z, "glass_pane" if glazed else "accent")
for i, q in enumerate((3.3, 2.9, 2.5, 2.3, 1.9, 1.5, 1.1, 1.0, 0.5, 0.5)):
    for x in range(QX - 3, 40):
        for z in range(QZ - 3, 29):
            w = math.hypot(x - QX, z - QZ)
            if w <= q + 0.01 and (w > q - 1.4 or q < 2):
                d.set(x, A + 2 + i, z, "roof")
d.box(QX, A + 12, QZ, QX, A + 13, QZ, "trim_wall")

# ================================================================ Rooms


def chair(x, y, z, back):
    d.set(x, y, z, stairs("wood", back))


def desk(x, y, z, facing, clutter="white_carpet"):
    """A desk two wide along the wall-less axis, with a chair behind it. `facing` is where the clerk looks."""
    dx, dz = SIDES[facing]
    wx, wz = -dz, dx
    for n in (0, 1):
        d.set(x + wx * n, y, z + wz * n, slab("wood", True))
    d.set(x, y + 1, z, clutter)
    d.set(x + wx, y + 1, z + wz, "waxed_oxidized_lightning_rod[facing=up]")
    chair(x - dx, y, z - dz, opposite(facing))


def shelves(x1, z1, x2, z2, y, height, what=("bookshelf", "bookshelf", "barrel[facing=up]", "bookshelf")):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for up in range(height):
                d.set(x, y + up, z, rnd.choice(what))


def lamps(y, *places):
    for x, z in places:
        d.set(x, y, z, "redstone_lamp")


# ---- Entrance hall: today is polling day
d.box(13, 2, MID + 1, 13, P - 1, S - 4, "accent"), d.box(27, 2, MID + 1, 27, P - 1, S - 4, "accent")
d.box(13, 2, S - 3, 13, P - 1, S, "accent"), d.box(27, 2, S - 3, 27, P - 1, S, "accent")
for x in range(14, 27):
    for z in range(15, 23):
        d.set(x, G, z, "trim" if x in (18, 22) or z in (15, 22) else "paving_2" if (x + z) % 2 else "paving")
d.box(19, 2, 11, 21, 2, 22, "red_carpet")
for x in (17, 23):
    d.box(x, 2, 18, x, P - 1, 18, "trim")
    for side, (dx, dz) in SIDES.items():
        d.set(x + dx, P - 1, 18 + dz, stairs("trim", opposite(side), True))
for z in (16, 18, 20):                                         # voting booths along the west wall
    d.set(14, 2, z, slab("wood", True)), d.set(14, 3, z, "white_carpet" if z != 18 else "candle")
    for dz in (-1, 1):
        if d.get(14, 2, z + dz) is None:
            d.set(14, 2, z + dz, "wood"), d.set(14, 3, z + dz, "wood"), d.set(14, 4, z + dz, slab("wood"))
d.clear(13, 2, 22, 13, 4, 22), d.clear(13, 2, 21, 13, 4, 21)   # porter's lodge and tower
d.set(16, 2, 21, slab("wood", True)), d.set(16, 2, 20, "barrel[facing=up]"), d.set(16, 3, 20, "wood_trapdoor[facing=north,half=bottom,open=false]")
chair(15, 2, 22, "west")
d.set(16, 3, 21, "white_carpet")
d.set(26, 2, 22, "wood_leaves[persistent=true]")
# The town in little, on a table for the visitors: a river, a park, streets, and this very tower
d.box(24, 2, 16, 26, 2, 20, "wood")
MODEL = {(24, 16): "blue_carpet", (24, 17): "light_blue_carpet", (25, 18): "light_blue_carpet", (25, 19): "blue_carpet", (26, 20): "light_blue_carpet",
         (25, 16): "stone_button[face=floor,facing=north]", (26, 16): "moss_carpet", (26, 17): "flower_pot", (25, 17): "trim_wall",
         (24, 18): "wood_button[face=floor,facing=east]", (26, 18): "lightning_rod[facing=up]", (24, 19): "candle[candles=4]", (24, 20): "potted_spruce_sapling",
         (26, 19): "polished_blackstone_button[face=floor,facing=north]", (25, 20): "red_candle[candles=3]"}
for (x, z), what in MODEL.items():
    d.set(x, 3, z, what)
lamps(P - 1, (20, 16), (20, 20), (15, 18), (25, 18))

# ---- Porter's lodge, cloakroom, lavatories, foot of the tower
d.box(7, 2, 15, 7, P - 1, 19, "wood")
d.door(7, 2, 18, "west")
for z in (15, 17, 19):
    d.set(4, 2, z, "quartz_stairs[facing=west,half=bottom]")
for z in (16,):
    d.box(4, 2, z, 5, 3, z, "wood")
d.set(6, 2, 15, "cauldron"), d.set(6, 2, 19, "cauldron")
for x in range(8, 13):
    d.set(x, 4, 15, "tripwire_hook[facing=south]")
    d.set(x, 2, 15, slab("wood")) if x % 2 else None
d.box(11, 2, 24, 12, 2, 24, slab("wood", True)), chair(12, 2, 25, "south"), d.set(11, 3, 24, "bell[attachment=floor,facing=north]")
d.set(11, 2, 25, "bookshelf"), d.set(11, 3, 25, "bookshelf")
d.loot(11, 4, 25, "office", "north")
lamps(P - 1, (10, 17), (12, 22))
d.box(12, 2, 19, 12, 2, 19, "potted_azalea_bush")

# ---- Citizens' office: tickets, a counter, clerks, and a clock that nobody liked
d.clear(27, 2, 21, 27, 4, 22)
for z in range(21, 26):
    if z != 22:
        d.set(31, 2, z, "wood"), d.set(31, 3, z, "glass_pane" if z % 2 == 0 else slab("wood"))
d.set(31, 2, 22, "wood_fence_gate[facing=east]")
for z in (24, 25):
    chair(28, 2, z, "west")
chair(29, 2, 25, "south"), chair(30, 2, 25, "south")
for z in (21, 23, 25):
    chair(33, 2, z, "east"), d.set(32, 2, z, slab("wood", True)), d.set(32, 3, z, "white_carpet")
d.box(36, 2, 21, 36, 4, 23, lambda x, y, z: rnd.choice(["bookshelf", "barrel[facing=west]"]))
d.set(35, 2, 25, "barrel[facing=up]"), d.set(36, 2, 25, "wood_leaves[persistent=true]")
d.loot(35, 2, 21, "office", "south")
lamps(P - 1, (29, 23), (34, 23))
d.box(28, 2, 20, 36, P - 1, 20, "wall")

# ---- The strongroom, which only the mayor's stair reaches
d.box(28, 2, 15, 36, P - 1, 19, "air")
d.box(27, 2, 15, 27, P - 1, 20, "accent")
for z in (16, 17):
    for y in range(3, 7):
        d.set(E, y, z, "iron_bars")
        d.set(E + 1, y, z, d.get(E + 1, y, z) if y == 3 else None)
d.box(28, 5, 15, 36, 5, 15, slab("wood"))
for x in range(28, 37):
    d.set(x, 2, 15, "barrel[facing=south]" if x % 3 else "bookshelf"), d.set(x, 3, 15, "bookshelf" if x % 3 else "barrel[facing=south]")
    d.set(x, 4, 15, rnd.choice(["bookshelf", "bookshelf", "barrel[facing=south]"]))
for x in (31, 32, 33):
    d.set(x, 2, 17, "iron_block" if x == 32 else "polished_blackstone_slab[type=top]")
d.set(32, 3, 17, "gold_block"), d.set(31, 3, 17, "candle[candles=3]"), d.set(33, 3, 17, "white_carpet")
d.loot(36, 2, 17, "treasure", "west"), d.loot(36, 2, 18, "armory", "west")
lamps(P - 1, (30, 17))

# ---- Wedding room, west wing
d.box(4, G, 4, 9, G, 13, "floor")
d.clear(10, 2, 12, 10, 4, 13), d.box(10, G, 12, 10, G, 13, "trim")
d.box(6, 2, 6, 7, 2, 13, "red_carpet")
for z in (7, 9, 11):
    for x in (4, 5, 8, 9):
        chair(x, 2, z, "south")
d.set(6, 2, 5, slab("wood", True)), d.set(7, 2, 5, slab("wood", True)), d.set(6, 3, 5, "white_candle[candles=3]"), d.set(7, 3, 5, "white_carpet")
for x in (4, 9):
    d.box(x, 2, 4, x, 4, 4, "wood_fence"), d.set(x, 5, 4, "flowering_azalea_leaves[persistent=true]")
d.box(5, 5, 4, 8, 5, 4, "flowering_azalea_leaves[persistent=true]"), d.set(4, 4, 4, "flowering_azalea_leaves[persistent=true]"), d.set(9, 4, 4, "flowering_azalea_leaves[persistent=true]")
for x, z in ((8, 6), (5, 6), (9, 13), (8, 12), (4, 13)):
    d.set(x, 2, z, "potted_white_tulip" if z == 6 else "wildflowers[flower_amount=3,facing=north]")
lamps(P - 1, (6, 6), (7, 11))

# ---- Registry, east wing: everybody who ever lived here, in drawers
d.box(31, G, 4, 36, G, 13, "floor")
d.clear(30, 2, 12, 30, 4, 13), d.box(30, G, 12, 30, G, 13, "trim")
for z in (4, 8):
    shelves(32, z, 35, z, 2, 4)
shelves(36, 13, 33, 13, 2, 4)
d.box(31, 2, 10, 34, 2, 10, "wood"), d.set(33, 3, 10, "white_carpet")
d.set(31, 3, 10, "waxed_oxidized_lightning_rod[facing=up]")
chair(33, 2, 9, "north"), d.set(36, 2, 6, "cartography_table"), d.loot(31, 2, 4, "books", "south"), d.set(34, 2, 6, slab("wood")), d.set(33, 2, 6, "barrel[facing=up]")
lamps(P - 1, (33, 6), (33, 11))

# ---- Under the landing: bicycles, brooms, the back door
for x in (12, 13, 27, 28):
    d.set(x, 2, 4, "barrel[facing=up]" if x % 2 else "cauldron")
shelves(14, 4, 16, 4, 2, 1, ("wood", "barrel[facing=south]"))
d.set(24, 2, 4, "composter"), d.loot(25, 2, 4, "tools", "south")
for x in (15, 20, 25):
    d.set(x, 5, 5, "redstone_lamp")

# ---- The stair hall: a chandelier, tubs, benches, banners on the landing
CHAIN = A + 9
d.box(20, 19, 9, 20, CHAIN, 9, "iron_chain[axis=y]")
for x in range(17, 24):
    for z in range(6, 13):
        q = math.hypot(x - 20, z - 9)
        if 2.3 < q <= 3.2:
            d.set(x, 18, z, "waxed_cut_copper" if (x + z) % 2 else "redstone_lamp")
            d.set(x, 19, z, "waxed_cut_copper_slab[type=bottom]" if (x + z) % 2 else "candle[candles=2]")
        elif q <= 2.3 and (x == 20 or z == 9):
            d.set(x, 18, z, "waxed_cut_copper_slab[type=top]" if q else "waxed_copper_block")
for x in (16, 24):
    d.set(x, 6, 4, "wood_leaves[persistent=true]")
for x, colour in ((15, "red"), (25, "red"), (18, "yellow"), (22, "yellow")):
    d.set(x, 6, 4, colour + "_banner[rotation=0]")
d.set(20, 6, 4, "trim"), d.set(20, 7, 4, "trim_wall"), d.set(20, 8, 4, "trim")
for x in (15, 25):
    d.set(x, 2, 9, stairs("wood", "east" if x > 20 else "west")), d.set(x, 2, 8, stairs("wood", "east" if x > 20 else "west"))
d.box(11, P + 1, 13, 29, P + 1, 13, lambda x, y, z: "red_carpet")
for x in (16, 24):
    chair(x, P + 1, 13, "south")

# ---- The council chamber
d.box(14, U, 18, 26, U, S, "air")
d.box(13, P + 1, MID + 1, 13, A - 1, S, lambda x, y, z: beam if z % 3 == 0 else "wood")
d.box(27, P + 1, MID + 1, 27, A - 1, S, lambda x, y, z: beam if z % 3 == 0 else "wood")
d.box(14, P + 1, MID, 26, A - 1, MID, "wall")
d.clear(19, P + 1, MID, 21, P + 3, MID), d.box(19, P, MID, 21, P, MID, "trim")
d.door(19, P + 1, MID, "south", hinge="right", open=True), d.door(21, P + 1, MID, "south", hinge="left", open=True)
for x in (18, 22):
    d.box(x, P + 1, MID - 1, x, P + 4, MID - 1, "trim")
d.box(18, P + 4, MID - 1, 22, P + 4, MID - 1, "trim"), d.set(20, P + 5, MID - 1, "trim")
CZ = 23
for x in range(14, 27):
    for z in range(16, 24):
        q = math.hypot(x - 20, z - CZ)
        if z > CZ or x == 20:
            continue
        side = ("east" if x > 20 else "west") if abs(x - 20) > CZ - z else "north"
        if 2.5 < q <= 3.5 or 4.6 < q <= 5.6:
            d.set(x, P + 1, z, slab("wood", True))
            if rnd.random() < 0.45:
                d.set(x, P + 2, z, "white_carpet")
        elif 3.5 < q <= 4.6 or 5.6 < q <= 6.6:
            if rnd.random() < 0.93:
                chair(x, P + 1, z, side)
d.box(20, P, 15, 20, P, 23, "accent")
d.box(17, P + 1, 25, 23, P + 1, 26, slab("wood")), d.set(20, P + 1, 26, "air"), d.set(20, P + 1, 25, slab("wood"))
d.box(18, P + 1, 25, 22, P + 1, 25, slab("wood"))
d.box(18, P + 1, 24, 22, P + 1, 24, "wood"), d.set(18, P + 2, 24, slab("wood")), d.set(22, P + 2, 24, slab("wood")), d.set(20, P + 2, 24, "bell[attachment=floor,facing=north]")
d.set(19, P + 1, 25, stairs("wood", "south")), d.set(21, P + 1, 25, stairs("wood", "south"))
for x in (18, 22):
    d.set(x, P + 1, 26, "red_banner[rotation=8]")
for x, y in ((17, 19), (20, 19), (23, 19)):
    for z in (20, 24):
        d.set(x, 20, z, "iron_chain[axis=y]"), d.set(x, 19, z, "redstone_lamp")
for z in range(MID + 1, S + 1, 4):
    d.box(14, A - 1, z, 26, A - 1, z, log("wood_beam", "x"))
# The public gallery above the doors, in two steps
d.box(14, U + 1, 17, 26, U + 1, 17, "wood_fence")
for x in range(15, 26):
    if x not in (20,):
        chair(x, U + 1, 15, "north")
for x in (15, 18, 22, 25):
    d.box(x, P + 1, 17, x, U - 1, 17, beam)
d.clear(13, U + 1, 16, 13, U + 2, 16), d.clear(27, U + 1, 16, 27, U + 2, 16)
d.clear(13, P + 1, 17, 13, P + 2, 17), d.clear(27, P + 1, 17, 27, P + 2, 17)
d.door(13, P + 1, 17, "west"), d.door(27, P + 1, 17, "east")

# ---- Committee room between the tower and the chamber
d.clear(11, P + 1, MID, 12, P + 3, MID), d.box(11, P, MID, 12, P, MID, "trim")
d.box(5, P + 1, 17, 9, P + 1, 17, slab("wood", True)), d.set(5, P + 1, 17, "wood"), d.set(9, P + 1, 17, "wood")
for x in range(5, 10):
    chair(x, P + 1, 16, "north") if x != 7 else None
    chair(x, P + 1, 18, "south") if x != 6 else None
d.set(6, P + 2, 17, "white_carpet"), d.set(8, P + 2, 17, "flower_pot")
shelves(4, 15, 6, 15, P + 1, 2)
d.set(12, P + 1, 21, "barrel[facing=up]"), shelves(11, 25, 12, 25, P + 1, 3)
d.set(11, P + 1, 23, "loom[facing=north]"), d.set(12, P + 1, 23, "red_wool")
lamps(U, (7, 17), (11, 22))

# ---- Treasurer, west wing, and the plan room, east wing
d.clear(10, P + 1, 12, 10, P + 3, 12), d.clear(30, P + 1, 12, 30, P + 3, 12)
desk(6, P + 1, 11, "south"), desk(6, P + 1, 7, "south", "brown_carpet")
desk(9, P + 1, 6, "south", "candle"), shelves(4, 13, 7, 13, P + 1, 3), shelves(4, 4, 8, 4, P + 1, 2)
d.loot(9, P + 1, 4, "office", "south"), d.set(9, P + 1, 9, "potted_fern")
lamps(U - 1, (7, 6), (7, 11))
d.box(33, P + 1, 6, 34, P + 1, 10, "wood")                     # the city they meant to build, all in white
for x, z, tall in ((33, 6, 2), (34, 6, 1), (34, 7, 3), (33, 8, 1), (34, 9, 2), (33, 10, 1), (34, 10, 1)):
    d.box(x, P + 2, z, x, P + 1 + tall, z, "diorite_wall")
d.set(33, P + 2, 7, "moss_carpet"), d.set(33, P + 2, 9, "light_blue_carpet"), d.set(34, P + 2, 8, "lime_carpet")
for z in (5, 7, 9):
    d.set(36, P + 1, z, slab("wood", True)), d.set(36, P + 2, z, "blue_carpet")
d.set(36, P + 1, 8, "cartography_table"), d.set(36, P + 1, 12, "barrel[facing=up]"), shelves(33, 13, 36, 13, P + 1, 2), d.set(31, P + 1, 4, "wood_leaves[persistent=true]")
lamps(U - 1, (33, 6), (33, 11))

# ---- The mayor: a secretary to get past, the office with its turret, and the bookcase
d.clear(28, P + 1, MID, 29, P + 3, MID), d.box(28, P, MID, 29, P, MID, "trim")
d.box(28, P + 1, 18, 36, U - 1, 18, "wall"), d.box(28, P + 1, 19, 36, U - 1, 19, "wall")
d.clear(28, P + 1, 18, 28, P + 2, 19), d.door(28, P + 1, 18, "south")
d.box(29, 2, 19, 36, P, 19, "air")
d.box(29, P, 19, 31, P, 19, "floor")
d.box(32, P + 1, 19, 36, P + 3, 19, "air")
d.flight(29, 2, 19, "east", 8)
for x in range(29, 37):
    for y in range(P + 1, P + 5):
        d.set(x, y, 20, "bookshelf" if rnd.random() < 0.85 else "chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true]")
d.clear(36, P + 1, 20, 36, P + 2, 20)
d.box(35, P + 1, 21, 35, P + 2, 21, "bookshelf"), d.set(35, P + 3, 21, slab("wood"))
d.box(30, P, 22, 34, P, 24, "accent")
d.box(31, P + 1, 23, 33, P + 1, 23, "wood"), d.set(31, P + 2, 23, "waxed_oxidized_lightning_rod[facing=up]"), d.set(33, P + 2, 23, "white_carpet")
chair(32, P + 1, 24, "south"), chair(31, P + 1, 21, "north"), chair(33, P + 1, 21, "north")
d.set(28, P + 1, 25, "wood_leaves[persistent=true]"), d.set(28, P + 1, 23, "barrel[facing=up]"), d.set(28, P + 2, 23, "brewing_stand")
chair(37, P + 1, 26, "south"), d.set(36, P + 1, 26, slab("wood")), d.loot(30, P + 1, 25, "office", "north")
desk(33, P + 1, 17, "west", "white_carpet")
chair(30, P + 1, 17, "south")
lamps(U, (32, 23), (30, 16))
# Main stair of the east side: council floor to gallery to attic
d.flight(30, P + 1, 15, "east", 6, under=None)
d.flight(29, U + 1, 17, "east", 6, under=None)

# ---- Gallery floor, east: the councillors' bar
d.box(28, U + 1, 18, 36, A - 1, 18, "wall"), d.clear(28, U + 1, 18, 28, U + 2, 18), d.door(28, U + 1, 18, "south")
d.box(30, U + 1, 21, 34, U + 1, 21, "wood"), d.set(30, U + 1, 20, "wood_fence_gate[facing=west]"), d.set(32, U + 2, 21, "brewing_stand"), d.set(34, U + 2, 21, "candle[candles=2]")
for x in range(31, 36):
    d.set(x, U + 1, 19, "barrel[facing=south]"), d.set(x, U + 3, 19, slab("wood")), d.set(x, U + 4, 19, rnd.choice(["flower_pot", "candle", "barrel[facing=south]"]))
d.loot(36, U + 1, 19, "kitchen", "west")
for x in (30, 32, 34):
    d.set(x, U + 1, 23, slab("wood"))
for x, z in ((29, 25), (32, 25)):
    d.set(x, U + 1, z, "wood_fence"), d.set(x, U + 2, z, "wood_pressure_plate"), chair(x - 1, U + 1, z, "west"), chair(x + 1, U + 1, z, "east")
chair(37, U + 1, 26, "south"), chair(37, U + 1, 24, "east")
lamps(A, (32, 23))
# ---- Gallery floor, west: the room where the loudspeakers on the square were fed
d.box(11, U + 1, 23, 12, U + 1, 23, "wood"), d.set(11, U + 2, 23, "note_block"), d.set(12, U + 2, 23, "lightning_rod[facing=up]")
chair(12, U + 1, 22, "north"), shelves(11, 25, 12, 25, U + 1, 3), d.set(4, U + 1, 15, "jukebox"), d.set(5, U + 1, 15, "note_block"), d.set(6, U + 1, 15, "note_block")
d.box(4, U + 1, 17, 4, U + 1, 18, slab("wood", True)), d.set(4, U + 2, 17, "iron_bars"), chair(5, U + 1, 17, "east")
d.box(9, U + 1, 15, 10, U + 1, 15, "red_wool")
lamps(A, (7, 17))

# ---- The attic: archives, and somebody's bed below the round window
d.box(W + 1, A + 1, MID + 1, W + 2, A + 2, MID + 1, "air")
for x in (12, 14, 16, 24, 26, 28):
    shelves(x, 17, x, 20, A + 1, 3, ("bookshelf", "barrel[facing=east]", "bookshelf", "barrel[facing=west]", "brown_wool"))
    if x not in (14, 26):
        shelves(x, 23, x, 24, A + 1, 2)
for x in (18, 22):
    shelves(x, 17, x, 19, A + 1, 4)
d.box(29, A + 1, 18, 34, A + 1, 18, "wood_fence"), d.set(29, A + 1, 18, "wood_fence"), d.box(29, A + 1, 16, 34, A + 1, 16, "wood_fence")
d.set(28, A + 1, 17, "wood_fence")
d.bed(18, A + 1, 25, "west", "red"), d.set(18, A + 1, 24, "barrel[facing=up]"), d.set(18, A + 2, 24, "candle[candles=2]")
d.set(22, A + 1, 25, "furnace[facing=west]"), d.set(22, A + 1, 24, "crafting_table"), d.loot(21, A + 1, 26, "home", "north"), d.set(20, A + 1, 24, "brown_carpet"), d.set(19, A + 1, 24, "brown_carpet")
d.set(31, A + 1, 24, slab("wood", True)), chair(31, A + 1, 23, "north"), d.set(31, A + 2, 24, "white_carpet")
d.loot(20, A + 1, 17, "books", "south")
for x in (15, 20, 25):
    d.set(x, RIDGE - 2, 20, "redstone_lamp")

# Doors to the terraces on the wings, with a bench each
for x in (8, 36):
    d.door(x, U + 1, MID, "north"), d.set(x, U, MID, "trim")
for x in (5, 33):
    d.set(x, U + 1, 12, stairs("wood", "south")), d.set(x + 1, U + 1, 12, stairs("wood", "south"))
    d.set(x + 2 if x == 33 else x - 1, U + 1, 12, "accent"), d.set(x + 2 if x == 33 else x - 1, U + 2, 12, "wood_leaves[persistent=true]")

# ================================================================ The square

def flagpole(x, z, colour):
    d.set(x, 1, z, "trim"), d.box(x, 2, z, x, 11, z, "iron_bars"), d.set(x, 12, z, "waxed_lightning_rod[facing=up]")
    for i in range(1, 5):
        d.set(x + i, 11, z + i // 3, colour), d.set(x + i, 10, z + i // 3, "yellow_wool")


flagpole(12, 31, "purple_wool"), flagpole(28, 31, "purple_wool")
# Fountain
for x in range(29, 38):
    for z in range(31, 39):
        q = math.hypot(x - 33, z - 35)
        if q <= 1.9:
            d.set(x, 0, z, "trim"), d.set(x, 1, z, "water")
        elif q <= 2.9:
            d.set(x, 1, z, "trim")
d.box(33, 1, 35, 33, 2, 35, "trim"), d.set(33, 3, 35, "trim_wall"), d.set(33, 4, 35, "trim")
for side, (dx, dz) in SIDES.items():
    d.set(33 + dx, 4, 35 + dz, slab("trim", True))
d.set(33, 5, 35, "trim_wall"), d.set(33, 6, 35, "waxed_cut_copper")
# The old lime tree, with a seat around it
for x in range(3, 10):
    for z in range(32, 39):
        q = max(abs(x - 6), abs(z - 35))
        if q == 1 or q == 0:
            d.set(x, 0, z, "grass"), d.set(x, 1, z, "grass" if q == 0 else "wood_leaves[persistent=true]") if q else None
        elif q == 2 and abs(x - 6) + abs(z - 35) < 4:
            d.set(x, 1, z, stairs("wood", ("east" if x < 6 else "west") if abs(x - 6) == 2 else ("south" if z < 35 else "north")))
d.tree(6, 1, 35, 7, 3.0)
for x, z in ((12, 38), (28, 38), (1, 31), (38, 31)):
    d.box(x, 1, z, x, 3, z, "trim_wall"), d.set(x, 4, z, "redstone_lamp"), d.set(x, 5, z, slab("trim"))
# Election posters
for x1 in (15, 23):
    d.set(x1, 1, 37, "wood_fence"), d.set(x1 + 2, 1, 37, "wood_fence")
    for i, colour in enumerate(("light_blue_terracotta", "white_terracotta", "yellow_terracotta") if x1 == 15 else ("yellow_terracotta", "light_blue_terracotta", "pink_terracotta")):
        d.set(x1 + i, 2, 37, colour)
        d.set(x1 + i, 3, 37, slab("wood"))
# Yard behind
for x in (12, 14, 15):
    d.set(x, 1, 1, "composter" if x == 12 else "barrel[facing=up]")
d.box(24, 1, 1, 26, 1, 1, "iron_bars")

d.save()
