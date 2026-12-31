"""A cage for songbirds, as big as a house, hung where a lamp would hang. Its doors stand open, and nobody ever closed them.

  13  the winch of the curtain, right under the ring
   8  a platform in the crown of the tree, where the birds were fed
   0  the ground of the cage: moss, a pond, benches
  -6  in the woven bowl below it the keeper's room, with a warm place for eggs
 -12  an egg of light, for whoever looks up

The curtain is drawn a third of the way: somebody had begun to tell the birds that it was night.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from hung import *
from kit import log, slab
from sculpt import ball, curve, egg, union

d = tower("aviary", "Aviary")
R = d.random
BARS, BARK = "waxed_copper_bars", log("wood_log")

# ---------------------------------------------------------------- the bowl

BOWL = [(-8.0, 1.6), (-7.2, 3.2), (-6.2, 4.8), (-5, 5.8), (-3, 6.7), (-1, 7.2), (0, 7.4), (1, 7.4)]
carve(d, [(lathe(BOWL), "trim")], -9, 0)
inner = lambda y: np.interp(y + .5, [h for h, _ in BOWL], [r for _, r in BOWL]) - 1.35
for y in range(-5, -1):
    for x, z in cells(inner(y)):
        void(d, x, y, z)
for x, z in rim(cells(7.2)):                                      # A band of another stone below the edge
    d.set(x, -1, z, "wall")
for x, z in cells(inner(-5)):
    d.set(x, -6, z, "floor")
for x, z in cells(7.35):
    d.set(x, 0, z, "grass" if math.hypot(x - C, z - C) < 5.9 else "trim")
for turn in (.125, .375, .625, .875):
    window(d, turn, -3, 5.6, 1.5, "yellow_stained_glass", "waxed_cut_copper", depth=1.6)

# ---------------------------------------------------------------- the cage

CAGE = {**{y: 6.9 for y in range(1, 13)}, 13: 6.7, 14: 6.2, 15: 5.3, 16: 4.0, 17: 2.5, 18: 1.5}
posts = set()
for k in range(8):
    turn = (k + .5) / 8 * 2 * math.pi
    posts.add(min(rim(cells(6.9)), key=lambda p: math.hypot(p[0] - C - 6.5 * math.sin(turn), p[1] - C - 6.5 * math.cos(turn))))
for y, r in CAGE.items():
    for x, z in rim(cells(r)) if y < 17 else cells(r):
        d.set(x, y, z, "trim" if y == 1 else "roof" if y >= 17 or y == 12 or y < 12 and (x, z) in posts else "waxed_copper_grate" if y == 15 else BARS if y < 12 else None)
for x, z in posts:                                                 # The ribs meet under the ring
    for i in range(60):
        r = 6.6 * (1 - i / 59)
        y = round(float(np.interp(r, [2, 3.6, 4.9, 5.8, 6.3, 6.6], [17, 16, 15, 14, 13, 12])))
        k = math.hypot(x - C, z - C)
        d.set(round(C + (x - C) / k * r), y, round(C + (z - C) / k * r), "roof") if y < 17 else None
for x, z in cells(7.35, 6.9):
    d.set(x, 12, z, stairs("roof", opposite(outward(x, z)), top=True))
for y, r in ((19, 1.1), (20, 1.1), (21, 1.6), (22, 2.3)):
    disc(d, y, r, "trim")

d.set(C, -9, C, CHAIN)
for y, r in ((-14, 1.1), (-13, 1.5), (-12, 1.5), (-11, 1.1)):      # The egg
    disc(d, y, r, "ochre_froglight")
for x, z in cells(1.1):
    d.set(x, -10, z, stairs("roof", opposite(outward(x, z))) if (x, z) != (C, C) else "roof")

# Two doors, wide open. The leaves stand out into the air
for y in range(1, 5):
    for i in (6, 7, 8):
        void(d, i, y, 13), void(d, 13, y, i)
    for i in (5, 9):
        if y < 4:
            d.set(i, y, 14, BARS), d.set(14, y, i, BARS)
for i in (6, 7, 8):
    d.set(i, 4, 13, stairs("roof", "north", top=True)) if i == 7 else d.set(i, 4, 13, "roof")
    d.set(13, 4, i, "roof")
for x, z in ((6, 14), (7, 14), (8, 14), (6, 13), (7, 13), (8, 13)):
    d.set(x, 0, z, "paving")

# ---------------------------------------------------------------- the curtain

FOLDS = ("orange_wool", "brown_wool", "yellow_wool", "orange_wool", "orange_terracotta")
for x, z in cells(7.35, 6.9):
    turn = math.atan2(x - C, z - C) / 2 / math.pi % 1
    if .53 < turn < .90:
        bottom = 1 + max(0, round((turn - .74) * 44))
        for y in range(bottom, 12):
            d.set(x, y, z, FOLDS[(x * 2 + z) % 5])
        if bottom > 1:
            d.set(x, bottom, z, "yellow_wool")
        trail(d, x, bottom - 1, z, 1, "chain") if bottom > 3 else None

# ---------------------------------------------------------------- the tree in the middle, and the stairs around it

boughs = [curve([(M, 5, M), (M + 1.8 * a, 6.2, M + 1.8 * b), (M + 4.6 * a, 7.6 + up, M + 4.6 * b)], (.7, .6, .45)) for a, b, up in
          ((-.8, .75, 2.4), (-1, -.55, 3), (.75, -.8, 2), (.95, .5, 3.2), (.05, -1.1, 3.6))]
carve(d, [(union(*boughs), "wood_log[axis=y]")], 4, 13, only_full=("wood_log[axis=y]",), keep=True)
for a, b, up in ((-.8, .75, 2.4), (-1, -.55, 3), (.75, -.8, 2), (.95, .5, 3.2), (.05, -1.1, 3.6)):
    cx, cy, cz = C + 4.2 * a, 8 + up, C + 4.2 * b
    for x, z in cells(5.0):
        for y in range(7, 14):
            far = math.sqrt((x - cx) ** 2 + ((y - cy) * 1.5) ** 2 + (z - cz) ** 2)
            if far < 1.7 + R.random() * .5 and empty(d, x, y, z):
                d.set(x, y, z, R.choice(("wood_leaves", "wood_leaves", "flowering_azalea_leaves")) + "[persistent=true]")
for x, z in cells(4.1):
    d.set(x, 8, z, "floor")
for x, z in rim(cells(4.1)):
    if empty(d, x, 9, z):
        d.set(x, 9, z, "wood_fence")
for x, z in cells(2.3):
    d.set(x, 13, z, "wood")
for y in range(-5, 18):
    d.set(C, y, C, BARK)
turnstile = square_ring(1)
climb(d, (turnstile * 4)[2:21], -5)

# ---------------------------------------------------------------- the ground of the cage


def perch(x, z, high, long, along):
    """A swing on two chains."""
    a, b = (1, 0) if along == "x" else (0, 1)
    for end in (0, long):
        y = high
        while empty(d, x + a * end, y, z + b * end) and y < 16:
            d.set(x + a * end, y, z + b * end, CHAIN)
            y += 1
    for i in range(long + 1):
        d.set(x + a * i, high - 1, z + b * i, f"wood_log[axis={along}]")


for x, z in ((9, 3), (10, 3), (10, 4), (11, 4), (9, 4)):
    d.set(x, 0, z, "water")
put(d, [(9, 1, 3, "lily_pad"), (8, 1, 2, "fern"), (11, 1, 3, "azalea"), (12, 1, 5, "fern"), (11, 1, 5, "short_grass"), (8, 1, 3, "torchflower"),
        (3, 1, 4, "flowering_azalea"), (4, 1, 3, "fern"), (2, 1, 5, "short_grass"), (3, 1, 10, "azalea"), (2, 1, 9, "torchflower"), (4, 1, 11, "short_grass"),
        (3, 1, 6, stairs("wood", "west")), (3, 1, 7, stairs("wood", "west")), (3, 1, 8, stairs("wood", "west")), (5, 1, 12, "barrel[facing=up]"), (5, 2, 12, "decorated_pot"),
        (10, 1, 11, "trim_wall"), (10, 2, 11, "water_cauldron[level=2]"), (11, 1, 10, "torchflower"), (9, 1, 12, "composter[level=6]"), (11, 1, 11, "fern"),
        (4, 1, 8, "orange_carpet"), (10, 1, 9, "moss_carpet"), (5, 1, 3, "moss_carpet")])
for x in (5, 9):
    d.set(x, 0, 11, LAMP), d.set(x, 0, 3 if x == 5 else 5, LAMP)
perch(4, 4, 5, 2, "x"), perch(10, 8, 6, 2, "z"), perch(3, 9, 4, 2, "x")
for x, y, z, side in ((2, 5, 5, "east"), (12, 6, 9, "west"), (9, 6, 2, "south"), (5, 7, 12, "north"), (2, 8, 8, "east")):   # Nesting boxes along the bars
    void(d, x, y, z)
    d.set(x, y, z, f"barrel[facing={side}]"), d.set(x, y + 1, z, slab("wood"))

# The platform in the crown: food, and one nest at the end of a bough that holds more than eggs
for x in (10, 11, 12):
    d.set(x, 8, 7, "wood_log[axis=x]")
    for y in (9, 10):
        void(d, x, y, 7)
d.set(10, 8, 7, 'floor')
void(d, 12, 9, 7)
d.loot(12, 9, 7, "vault", "west")
for x, y, z in ((12, 9, 6), (12, 9, 8), (12, 10, 7), (11, 9, 6), (11, 9, 8), (11, 10, 6), (11, 10, 8)):
    if empty(d, x, y, z):
        d.set(x, y, z, "wood_leaves[persistent=true]")
put(d, [(5, 9, 5, "hay_block"), (4, 9, 7, "composter[level=4]"), (5, 9, 9, "barrel[facing=up]"), (9, 9, 9, "water_cauldron[level=3]"), (7, 9, 10, stairs("wood", "south")), (7, 9, 4, "decorated_pot")])
d.life(8, 9, 5, "parrot"), d.life(10, 1, 7, "parrot")
# The winch
put(d, [(5, 14, 7, "grindstone[face=floor,facing=east]"), (5, 14, 6, "lever[face=floor,facing=east,powered=true]")])
for x in (4, 3, 2):
    d.set(x, 14, 7, "iron_chain[axis=x]") if empty(d, x, 14, 7) else None

# ---------------------------------------------------------------- the keeper's room

for x, z in cells(3.3, 1.5):
    if empty(d, x, -5, z) and (x, z) != (10, 7):
        d.set(x, -5, z, "yellow_carpet" if (x + z) % 2 else "orange_carpet")
put(d, [(5, -5, 3, LAMP), (6, -5, 3, "hay_block"), (7, -5, 3, "shroomlight"), (8, -5, 3, "hay_block"), (9, -5, 3, LAMP), (6, -4, 3, "turtle_egg[eggs=3,hatch=0]"), (8, -4, 3, "turtle_egg[eggs=1,hatch=0]"),
        (7, -4, 3, "brown_carpet"), (5, -4, 3, "decorated_pot"), (9, -4, 3, "potted_azalea_bush"),
        (3, -5, 6, "barrel[facing=up]"), (3, -4, 6, "candle[candles=2,lit=true]"), (3, -5, 9, "decorated_pot"),
        (11, -5, 6, slab("wood", top=True)), (11, -5, 7, slab("wood", top=True)), (11, -5, 8, slab("wood", top=True)), (10, -5, 7, stairs("wood", "west")),
        (11, -4, 6, "candle[candles=3,lit=true]"), (11, -4, 8, "potted_fern"), (11, -5, 9, "jukebox"), (11, -5, 5, "note_block"), (10, -5, 4, "bookshelf"), (10, -4, 4, "bookshelf"),
        (6, -5, 11, "smoker[facing=north,lit=true]"), (7, -5, 11, "water_cauldron[level=2]"), (8, -5, 11, slab("wood", top=True)), (8, -4, 11, "cake[bites=2]"), (5, -5, 11, "barrel[facing=up]"), (9, -5, 11, "loom[facing=north]"),
        (9, -2, 9, "lantern[hanging=true]"), (4, -2, 6, "lantern[hanging=true]")])
d.bed(3, -5, 8, "north", "orange")
d.loot(10, -5, 10, "home", "west"), d.loot(4, -5, 10, "pantry", "north")
void(d, 4, -5, 4)
d.box(4, -5, 4, 4, -4, 4, "bookshelf")
overgrow(d, 0, 7.35, 0, 1, lambda x, z: z > 12 or x > 12 and 5 < z < 9 or empty(d, x, 0, z), bushes=0)
for x, z in rim(cells(7.35)):                                      # Moss from the garden hangs over the basket
    for a, b in SIDES.values():
        px, pz = x + a, z + b
        if 0 <= px < S and 0 <= pz < S and empty(d, px, 0, pz) and R.random() < .55 and z < 13:
            fall(d, px, 0, pz, R.randint(2, 10))
glow(d, -8, -5, 4.4, 8, .06)

finish(d, 8, 9, 13)
