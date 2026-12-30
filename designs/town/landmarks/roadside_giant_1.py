"""The giant lobster. It stands on its tail and waves at the traffic with one claw; the other lies open on the grass, for
people to have their picture taken in. A door in its belly, a ladder, and visitors look out through its mouth.

Around it a ticket booth, a board with a hole for your face, picnic tables and a very small shop. Somebody has slept
in the lobster.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "monuments"))
from kit import Design, stairs, slab, log
from sculpt import carve, egg, limb, path, curve, union, blend, both, minus, ball, half_space, frame

d = Design("roadside_giant_1", "Giant lobster", type="roadside_giant", world="town")
S = d.size
R = d.random
SHELL, PALE, DARK = "red_concrete", "orange_concrete", "red_nether_bricks"
X = 12.0


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- ground and plinth

d.box(0, 0, 0, S - 1, 0, S - 1, lambda x, y, z: "grass" if R.random() < .88 else "coarse_dirt")
d.box(0, 0, 21, S - 1, 0, 23, lambda x, y, z: "gravel" if R.random() < .8 else "grass")
d.box(10, 0, 15, 13, 0, 23, "paving")
d.box(2, 0, 11, 3, 0, 15, "dirt_path"), d.box(3, 0, 14, 10, 0, 16, lambda x, y, z: "dirt_path" if R.random() < .85 else "grass")
d.box(14, 0, 16, 18, 0, 21, lambda x, y, z: "dirt_path" if R.random() < .8 else "grass")
d.box(18, 0, 5, 21, 0, 12, lambda x, y, z: "dirt_path" if R.random() < .6 else "grass")
for x in range(6, 18):                                           # A little beach for it to stand on
    for z in range(0, 14):
        corner = min(x - 6, 17 - x) + min(z, 13 - z)
        if corner >= 2:
            rim = corner == 2 or x in (6, 17) or z in (0, 13)
            d.set(x, 1, z, "foundation" if rim else "cobbles")
            d.set(x, 2, z, "trim" if rim else "sand" if R.random() < .75 else "sandstone")
d.box(8, 1, 14, 15, 1, 14, "foundation")
d.box(8, 2, 14, 15, 2, 14, stairs("trim", "north")), d.box(8, 1, 15, 15, 1, 15, stairs("trim", "north"))
d.box(10, 2, 13, 13, 2, 13, "trim")

# ---------------------------------------------------------------- the animal. Block x fills x to x + 1

torso = blend(1.0, limb((X, 5.0, 10.7), (X, 11.5, 11.5), 3.3, 3.6), limb((X, 11.5, 11.5), (X, 15.8, 12.9), 3.6, 2.4))
groove = both(torso, lambda x, y, z: abs(y - 12.4 + (z - 11) * .35) - .5, half_space((X, 0, 11.0), (0, 0, 1)))
snout = limb((X, 16.6, 13.4), (X, 18.4, 17.0), 1.2, .35)
SEGMENTS = [((X, 6.6, 8.6), 3.35), ((X, 5.9, 7.0), 3.1), ((X, 5.4, 5.6), 2.8), ((X, 5.0, 4.3), 2.4)]
tail = [(egg(c, (r, r, 1.15), frame((1, 0, 0), (0, 1, .35))), SHELL) for c, r in SEGMENTS]
joints = [(egg(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), (min(r, s) - .15, min(r, s) - .15, 1.0)), DARK)
          for (a, r), (b, s) in zip(SEGMENTS, SEGMENTS[1:])]
fan = []
for degrees, long in ((-78, 3.0), (78, 3.0), (-40, 3.7), (40, 3.7), (0, 4.2)):
    t = math.radians(degrees)
    way = (math.sin(t), math.cos(t), -.12)
    middle = (X + way[0] * long * .62, 4.6 + way[1] * long * .62, 2.6 + way[2] * long * .5)
    fan.append((egg(middle, (long * .62, 1.25, .75), frame(way, (0, 0, 1))[0:1] + (frame(way, (0, 0, 1))[2], frame(way, (0, 0, 1))[1])), PALE if degrees in (-40, 40) else SHELL))

legs = []
for i in range(4):
    for s in (-1, 1):
        hip = (X + s * 2.6, 8.8 - i * .8, 12.0 - i * 1.2)
        knee = (X + s * (6.0 - .2 * i), 10.0 - i * 1.1, 12.3 - i * 2.7)
        foot = (X + s * (5.0 - .1 * i), 3.2, 12.0 - i * 3.0)
        legs.append((path([hip, knee], [.8, .6]), SHELL))
        legs.append((path([knee, foot], [.6, .5]), PALE))

# The claw that waves
raised = [
    (path([(9.4, 12.6, 12.6), (6.2, 11.6, 14.4)], [1.3, 1.2]), SHELL),
    (path([(6.2, 11.6, 14.4), (4.6, 14.6, 15.2)], [1.25, 1.2]), DARK),
    (path([(4.6, 14.6, 15.2), (4.8, 16.8, 15.4)], [1.1, 1.5]), SHELL),
    (egg((4.7, 19.6, 15.4), (3.3, 3.2, 1.75)), SHELL),
    (curve([(3.2, 21.0, 15.4), (1.7, 23.8, 15.4), (3.9, 27.6, 15.4)], [2.1, 1.75, .6]), SHELL),
    (curve([(6.7, 20.6, 15.4), (8.1, 22.8, 15.4), (6.6, 25.6, 15.4)], [1.3, 1.15, .5]), SHELL),
    (limb((3.0, 26.4, 15.4), (3.9, 27.6, 15.4), 1.1, .6), PALE), (limb((7.4, 24.6, 15.4), (6.6, 25.6, 15.4), .85, .5), PALE),
]
# The claw that lies open on the grass
resting = [
    (path([(14.6, 12.4, 12.6), (18.4, 11.0, 13.2)], [1.3, 1.2]), SHELL),
    (path([(18.4, 11.0, 13.2), (20.4, 6.0, 13.6)], [1.25, 1.15]), DARK),
    (path([(20.4, 6.0, 13.6), (20.4, 3.0, 14.6)], [1.15, 1.6]), SHELL),
    (egg((20.4, 2.2, 15.6), (2.9, 1.9, 1.9)), SHELL),
    (curve([(22.4, 2.2, 16.0), (22.9, 2.2, 19.0), (22.0, 2.2, 22.6)], [1.7, 1.5, .7]), SHELL),
    (curve([(18.2, 2.0, 16.2), (17.5, 2.0, 19.0), (18.6, 2.0, 21.8)], [1.4, 1.35, .6]), SHELL),
    (limb((22.4, 2.2, 21.4), (22.0, 2.2, 22.6), 1.0, .7), PALE), (limb((18.2, 2.0, 20.8), (18.6, 2.0, 21.8), .9, .6), PALE),
]
belly = [(both(torso, half_space((X, 0, 13.4 + .2 * k), (0, 0, -1)), lambda x, y, z, k=k: abs(y - 6.5 - 2 * k) - .5), PALE) for k in range(3)] + [(groove, DARK)]
stalks = [(limb((X + s * 1.5, 16.2, 13.6), (X + s * 2.6, 17.6, 14.4), .6, .6), SHELL) for s in (-1, 1)]
eyes = [(ball((X + s * 2.9, 18.2, 14.8), 1.15), "black_concrete") for s in (-1, 1)]

parts = legs + joints + tail + fan + raised + resting + [(torso, SHELL)] + belly + [(snout, SHELL)] + stalks + eyes
carve(d, parts, 1, 28, keep=True)
whiskers = [(curve([(10.9, 16.0, 15.0), (10.2, 19.6, 17.6), (10.0, 24.6, 15.4), (10.4, 28.0, 9.6), (8.6, 28.6, 3.6)], [.55, .5, .5, .45, .45]), PALE),
            (curve([(13.1, 16.0, 15.0), (14.6, 19.4, 17.8), (17.6, 23.6, 16.6), (20.6, 25.4, 11.6), (22.8, 23.8, 5.6)], [.55, .5, .5, .45, .45]), PALE)]
carve(d, whiskers, 14, 31, bias=.4, keep=True)

d.set(8, 18, 15, "white_concrete"), d.set(14, 18, 15, "white_concrete")   # A glint in either eye

# ---------------------------------------------------------------- inside: belly, bunk, and the view from the mouth

BUNK, HEAD = 7, 12
d.clear(10, 3, 10, 13, 14, 12)
d.box(10, 2, 9, 13, 2, 13, "wood")
d.clear(11, 3, 12, 12, 4, 14)                                    # The way in
d.box(10, BUNK, 10, 13, BUNK, 12, "wood"), d.box(10, HEAD, 10, 13, HEAD, 13, "wood")
for x in range(9, 15):                                           # Nobody should see in from behind
    for y in range(3, 16):
        for z in (9, 10, 11, 12):
            if (z == 9 or x in (9, 14)) and d.get(x, y, z) is None or "slab" in (d.get(x, y, z) or "") and x in (9, 14):
                d.set(x, y, z, SHELL) if y > 5 or z == 9 else None
d.box(12, 3, 9, 12, 14, 9, lambda x, y, z: log("wood_log") if y < 11 else SHELL)
d.box(12, 3, 10, 12, HEAD, 10, "ladder[facing=south]")
d.set(12, 13, 10, None)
d.clear(10, 13, 11, 13, 14, 13)
d.clear(11, 13, 14, 12, 14, 16)                                  # The mouth
d.box(11, HEAD, 14, 12, HEAD, 15, slab(PALE, top=True))
for x, way in ((10, "east"), (13, "west")):
    d.set(x, HEAD, 14, stairs(PALE, way, top=True)), d.set(x, HEAD, 15, stairs(PALE, "north", top=True))
d.box(11, 13, 15, 12, 13, 15, "iron_bars")
d.set(10, 13, 15, SHELL), d.set(13, 13, 15, SHELL)
d.set(10, 13, 14, SHELL), d.set(13, 13, 14, SHELL)
d.bed(10, BUNK + 1, 11, "south", "blue"), d.set(13, BUNK + 1, 12, "barrel[facing=up]"), d.set(13, BUNK + 2, 12, "candle[candles=2,lit=false]")
d.loot(13, BUNK + 1, 11, "home", "west")
d.loot(10, HEAD + 1, 10, "treasure", "south")
d.set(13, HEAD + 1, 10, stairs("spruce", "north"))
d.set(10, 3, 10, "barrel[facing=up]"), d.set(10, 3, 11, "wood_shelf[facing=east]"), d.set(13, 3, 10, "red_wool"), d.set(13, 4, 10, "potted_red_tulip")
d.set(13, 6, 11, "redstone_lamp"), d.set(13, 11, 11, "redstone_lamp")

# ---------------------------------------------------------------- the shop, no bigger than a caravan

X1, Z1, X2, Z2 = 0, 3, 5, 10
d.box(X1, 0, Z1, X2, 0, Z2, "floor")
d.walls(X1, 1, Z1, X2, 3, Z2, "wall")
for x, z in ((X1, Z1), (X2, Z1), (X1, Z2), (X2, Z2)):
    d.box(x, 1, z, x, 3, z, "wood_log[axis=y]")
top = d.gable_roof(X1, 2, X2, 11, 4, ridge="z", gable="wall")
for z in range(2, 12):
    for x in (X1, X2):
        d.set(x, 4, z, stairs("roof", "east" if x == X1 else "west"))
d.door(2, 1, Z2, "north")
d.box(3, 2, Z2, 4, 2, Z2, "glass_pane"), d.box(3, 1, 11, 4, 1, 11, "barrel[facing=up]"), d.set(3, 2, 11, "red_candle[candles=4,lit=false]"), d.set(4, 2, 11, "potted_red_tulip")
d.box(2, 2, Z1, 3, 2, Z1, "glass_pane"), d.box(X1, 2, 6, X1, 2, 7, "glass_pane")
d.box(X2, 2, 5, X2, 2, 8, "glass_pane")
d.box(4, 1, 5, 4, 1, 7, "light_blue_terracotta")                  # The counter, with the tank they all came to see
d.set(4, 2, 5, "light_blue_stained_glass"), d.set(4, 3, 5, slab("light_gray_concrete")), d.set(4, 2, 7, trap("iron", "west"))
for z in range(4, 10):
    d.set(1, 3, z, "wood_shelf[facing=east]") if z not in (6, 7) else None
d.set(1, 1, 4, "red_wool"), d.set(1, 2, 4, slab("red_wool")), d.set(1, 1, 5, "orange_wool"), d.set(1, 1, 8, "red_wool"), d.set(1, 1, 9, "chiseled_bookshelf[facing=east]")
d.loot(1, 1, 6, "shop", "east")
d.set(4, 1, 4, stairs("spruce", "north"))
d.set(2, 4, 7, "redstone_lamp")
# A small red lobster on the ridge, so that nobody could miss the shop either
for at, block in (((2, 7, 11), SHELL), ((3, 7, 11), SHELL), ((1, 7, 11), slab(SHELL, top=True)), ((4, 7, 11), slab(SHELL, top=True)), ((1, 8, 11), stairs(SHELL, "west")),
                  ((4, 8, 11), stairs(SHELL, "east"))):
    d.set(*at, block)

# ---------------------------------------------------------------- the ticket booth

d.box(3, 0, 18, 6, 0, 21, "paving_2")
d.walls(3, 1, 18, 6, 1, 21, "wood")
for x in (3, 6):
    for z in (18, 21):
        d.box(x, 1, z, x, 3, z, "wood_log[axis=y]")
d.box(4, 1, 18, 5, 3, 18, "wood"), d.box(3, 2, 19, 3, 3, 20, "glass_pane"), d.box(4, 3, 21, 5, 3, 21, slab("wood", top=True))
d.clear(6, 1, 19, 6, 3, 20)
d.box(6, 2, 20, 6, 3, 20, None), d.set(6, 1, 20, "wood"), d.set(6, 2, 20, trap("iron", "east"))
d.door(6, 1, 19, "west")
d.set(6, 3, 19, "wood"), d.set(6, 3, 20, slab("wood", top=True))
for x in range(2, 8):                                            # A striped tent of a roof
    for z in range(17, 23):
        n = min(x - 2, 7 - x, z - 17, 22 - z)
        side = "east" if x - 2 == n else "west" if 7 - x == n else "south" if z - 17 == n else "north"
        d.set(x, 4 + n, z, stairs("red_concrete" if (x + z) % 2 else "white_concrete", side) if n < 2 else "white_concrete")
d.box(4, 6, 19, 5, 6, 20, slab("red_concrete"))
d.set(4, 1, 19, stairs("spruce", "north")), d.set(4, 1, 20, "barrel[facing=up]")
d.set(4, 2, 21, "potted_dead_bush"), d.set(8, 1, 20, "wood_fence"), d.set(8, 1, 22, "wood_fence"), d.set(8, 1, 21, "iron_chain[axis=z]")

# ---------------------------------------------------------------- the board with the hole for your face

for x in range(7, 10):
    for y in range(1, 4):
        d.set(x, y, 17, SHELL if x == 8 else "light_blue_concrete")
d.clear(8, 2, 17, 8, 2, 17)
d.set(7, 3, 17, stairs(SHELL, "west")), d.set(9, 3, 17, stairs(SHELL, "east")), d.set(7, 2, 17, "light_blue_concrete"), d.set(9, 2, 17, "light_blue_concrete")
d.set(8, 1, 16, slab("wood"))

# ---------------------------------------------------------------- picnic tables


def picnic(x, z, things):
    """A table with two benches, two long, along z."""
    for i in (0, 1):
        d.set(x, 1, z + i, slab("wood"))
        d.set(x + 1, 1, z + i, "wood_fence"), d.set(x + 1, 2, z + i, things[i])
        d.set(x + 2, 1, z + i, slab("wood"))


picnic(19, 2, ("wood_pressure_plate", "wood_pressure_plate"))
picnic(20, 8, ("wood_pressure_plate", "wood_pressure_plate"))
d.box(20, 1, 4, 20, 3, 4, "wood_fence")                          # A parasol
for x in range(19, 22):
    for z in range(3, 6):
        d.set(x, 4, z, slab("white_concrete" if (x + z) % 2 else "red_concrete"))
d.set(20, 4, 4, "red_concrete")
d.set(23, 1, 6, "composter"), d.set(18, 1, 6, None)
d.set(23, 1, 9, "red_carpet")
for x, z in ((23, 1), (22, 0), (18, 0), (4, 0), (1, 1), (6, 15), (0, 13), (0, 17), (1, 20), (23, 12), (15, 15), (16, 21), (9, 19), (0, 22), (14, 22), (23, 11), (7, 14), (1, 14)):
    if d.get(x, 1, z) is None:
        d.set(x, 0, z, "grass")
        d.set(x, 1, z, R.choice(["short_grass", "short_grass", "fern", "dandelion", "oxeye_daisy", "poppy"]))

d.save()
