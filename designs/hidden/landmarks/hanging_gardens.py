"""An orchard that hangs from the sky: a huge old tree whose roots hold on to the roof of the cavern, and which grows downwards.

  13  hives and wild flowers on the roof of the gardener's house, between the roots
   8  the gardener's round house: a bed, a stove, seeds, and a balcony over the city
   0  the orchard, where the footbridge arrives
  -6  vegetables and herbs, a bench, and a hollow in the trunk
 -11  the nursery: seedlings and mushrooms, where it is darkest and warmest
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from hung import *
from kit import log, slab
from sculpt import curve, union

d = tower("hanging_gardens", "Hanging gardens")
R = d.random
BARK = log("wood_log")

# ---------------------------------------------------------------- four bowls, one below the other


def bowl(y, r, foot, depth, lip=1):
    """Masonry filled with earth: its floor is layer y, and a low wall runs around it."""
    carve(d, [(lathe([(y - depth, foot), (y - depth + 1, foot + (r - foot) * .5), (y - .5, r - .4), (y + .2, r), (y + 1 + lip, r)]), "trim")], y - depth, y)
    for x, z in cells(r):
        d.set(x, y, z, "grass")
    for x, z in rim(cells(r)):
        d.set(x, y, z, "wall")
        if lip:
            d.set(x, y + 1, z, "trim")


bowl(0, 6.8, 2.6, 2)
bowl(-6, 5.0, 3.4, 1)
bowl(-11, 3.4, 1.1, 3)
bowl(8, 6.3, 2.4, 2, lip=0)

# ---------------------------------------------------------------- the gardener's house

carve(d, [(lathe([(12.4, 6.6), (13.1, 6.6), (14.0, 5.6), (15.0, 5.0)]), "roof")], 12, 14)
for x, z in cells(5.1):
    for y in range(9, 13):
        void(d, x, y, z)
    d.set(x, 8, z, "floor")
    d.set(x, 13, z, "roof")
    d.set(x, 12, z, "wood") if math.hypot(x - C, z - C) > 4.2 else None
for x, z in rim(cells(5.1)):
    d.box(x, 8, z, x, 12, z, "wall")
for turn in (0, .25, .5):
    window(d, turn, 11, 5, 1.2, "orange_stained_glass" if turn else "yellow_stained_glass", "trim", depth=1)
for x, z in cells(5.1):
    d.set(x, 13, z, "grass" if math.hypot(x - C, z - C) < 4.4 else "roof")
for x, z in cells(4.3):
    void(d, x, 14, z)
    d.set(x, 13, z, "grass")
for k in range(12):                                               # Ribs that carry the roof
    x, z = spot(5.6, k / 12 + 1 / 24)
    if empty(d, x, 9, z):
        d.box(x, 9, z, x, 11, z, "trim_wall")

# ---------------------------------------------------------------- the trunk, with its roots on the rock

for y in range(-13, 23):
    for x, z in cells(1.5 if -6 <= y < 7 else 1.01 if y > 13 else .5):
        if abs(x - C) + abs(z - C) < 2 or (y // 2 + 3 * x + z) % 5:
            d.set(x, y, z, BARK)
roots = []
for k in range(8):
    far, bend = (6.4, 4.6, 5.6)[k % 3], (k % 2 - .4) * .09
    points = [(M + r * math.sin((k / 8 + .03 + bend * t) * 2 * math.pi), y, M + r * math.cos((k / 8 + .03 + bend * t) * 2 * math.pi))
              for r, y, t in ((.8, 14.5, 0), (1.6, 17, .2), (far * .55, 19.4 - k % 2, .6), (far * .85, 21, .8), (far, 23.4, 1))]
    roots.append(curve(points, (1.0, 1.0, .85, .7, .75)))
carve(d, [(union(*roots), BARK)], 14, 22, only_full=(BARK,))
for k in range(5):
    x, z = spot(4.6, k / 5 + .08)
    for y in range(22, 16, -1):
        if d.get(x, y, z) == BARK and empty(d, x, y - 1, z):
            trail(d, x, y - 1, z, R.randint(2, 4))
disc(d, 20, 1.5, BARK, y2=22)

# ---------------------------------------------------------------- stairs

ring = square_ring(2)
for x, z in cells(3.3):                                           # Paths around the trunk
    if d.get(x, 0, z) == "grass":
        d.set(x, 0, z, "paving" if (x * 3 + z) % 4 else "cobbles")
    if d.get(x, -6, z) == "grass":
        d.set(x, -6, z, "cobbles" if (x * 3 + z) % 4 else "paving")
d.box(6, 0, 10, 8, 0, 14, "paving")
for x in (6, 7, 8):
    void(d, x, 1, 13)
climb(d, ring[3:9], -5)
climb(d, ring[11:16], -10)
way = round_path(6.4, .93, .6)[:8]                                # Up to the balcony, outside
climb(d, way, 1, "trim")
for x, z in cells(7.35, 5.1):                                     # The balcony
    if x < 5 and 4 <= z <= 9 and (x, z) not in way[:-1] and not (z > way[-1][1]):
        d.set(x, 8, z, "trim")
climb(d, square_ring(1)[3:8], 9, under=False)

# ---------------------------------------------------------------- the orchard


def fruit_tree(x, z, y, tall, leaves, wide=2):
    d.box(x, y, z, x, y + tall - 1, z, BARK)
    for lx in range(-2, 3):
        for ly in range(-1, 2):
            for lz in range(-2, 3):
                at = x + lx, y + tall - 1 + ly, z + lz
                far = math.sqrt(lx * lx + ly * ly * 2 + lz * lz) + (ly > 0) * .4
                if far <= wide + R.random() * .45 and 0 <= at[0] < S and 0 <= at[2] < S and empty(d, *at):
                    ripe = 1 < far and ly < 1 and R.random() < .13
                    d.set(*at, "shroomlight" if ripe else leaves + "[persistent=true]")


fruit_tree(3, 4, 1, 4, "wood_leaves")
fruit_tree(11, 4, 1, 4, "flowering_azalea_leaves")
fruit_tree(12, 9, 1, 4, "wood_leaves")
gate = lambda x, z: z > 11 and abs(x - C) < 3 or (x, z) in way
put(d, [(4, 1, 9, "composter[level=5]"), (3, 1, 9, "barrel[facing=up]"), (3, 2, 9, "decorated_pot"), (9, 1, 12, "barrel[facing=up]"), (10, 1, 11, "barrel[facing=south]"),
        (10, 1, 5, "wood_fence"), (10, 2, 5, "wood_fence"), (7, 1, 2, stairs("wood", "north")), (6, 1, 2, stairs("wood", "north")), (8, 1, 2, stairs("wood", "north")),
        (4, 1, 6, "trim_wall"), (4, 1, 5, "trim_wall"), (5, 1, 4, "trim_wall"), (6, 1, 4, "trim_wall"), (4, 1, 4, "trim_wall")])
d.set(9, 1, 5, "wood_trapdoor[facing=north,half=bottom,open=false]")
FLOWERS = ["short_grass", "fern", "torchflower", "dandelion", "azure_bluet", "azalea", "moss_carpet", None, None, None]


def flowers(y, r, inner, kinds, skip=()):
    for x, z in cells(r, inner):
        kind = R.choice(kinds)
        if kind and (x, z) not in skip and empty(d, x, y, z) and d.get(x, y - 1, z) == "grass":
            d.set(x, y, z, kind)


flowers(1, 6, 3.2, FLOWERS, {(5, 12), (4, 11), (5, 11), (3, 11)})

# ---------------------------------------------------------------- vegetables

for x, z in cells(4.3, 2.9):
    if x > 7 or z < 5:
        wet = (x, z) in ((11, 7), (7, 3))
        d.set(x, -6, z, "water" if wet else "farmland[moisture=7]")
        if not wet:
            d.set(x, -5, z, "carrots[age=7]" if x > 10 else "beetroots[age=3]" if z > 9 else "wheat[age=7]" if x > 6 else "potatoes[age=7]")
        else:
            d.set(x, -5, z, "lily_pad")
put(d, [(3, -5, 7, stairs("wood", "west")), (4, -5, 9, "barrel[facing=up]"), (4, -4, 9, "cake[bites=3]"),
        (7, -5, 11, "azalea"), (6, -5, 10, "water_cauldron[level=3]"), (4, -5, 10, "flowering_azalea")])
d.life(5, -5, 10, "copper_golem")
flowers(-5, 4.9, 3.0, FLOWERS, {(5, 10), (3, 5), (4, 7), (4, 6), (4, 8)})
# The gardener's savings, in the hollow trunk behind a piece of bark
d.loot(7, -5, 7, "vault", "north")
void(d, 7, -5, 6)
d.set(7, -5, 6, "wood_trapdoor[facing=north,half=bottom,open=true]")
void(d, 7, -4, 6), d.set(7, -4, 7, "moss_block")

# ---------------------------------------------------------------- the nursery

for x, z in cells(2.3, 1.6):
    if z < 6:
        d.set(x, -11, z, "mycelium"), put(d, [(x, -10, z, ("red_mushroom", "brown_mushroom")[x % 2])])
put(d, [(5, -10, 7, slab("wood", top=True)), (5, -9, 7, "potted_flowering_azalea_bush"), (5, -10, 8, slab("wood", top=True)), (5, -9, 8, "potted_torchflower"), (5, -10, 6, "composter[level=3]"),
        (6, -10, 9, "decorated_pot[facing=north]")])
d.loot(7, -10, 9, "workshop", "north")
for y, r in ((-14, 1.1), (-13, 1.5)):
    disc(d, y, r, "shroomlight")
# ---------------------------------------------------------------- the house

for y in (9, 10):
    void(d, 2, y, 7)
d.door(2, 9, 7, "east", open=True)
for x, z in cells(3.3, 1.5):
    if empty(d, x, 9, z):
        d.set(x, 9, z, ("orange_carpet", "brown_carpet", "yellow_carpet")[int(math.hypot(x - C, z - C) * 2) % 3])
for at in ((6, 9, 3), (7, 9, 3), (8, 9, 3), (7, 9, 11), (6, 9, 11), (8, 9, 11), (11, 9, 6), (11, 9, 7), (11, 9, 8), (4, 9, 4), (5, 9, 4), (9, 9, 4), (10, 9, 4), (4, 9, 10), (5, 9, 10), (9, 9, 10), (10, 9, 10)):
    void(d, *at)
d.bed(11, 9, 6, "south", "yellow")
put(d, [(11, 9, 8, "barrel[facing=up]"), (11, 10, 8, "candle[candles=2,lit=true]"), (5, 9, 4, "smoker[facing=south,lit=true]"), (4, 9, 4, "barrel[facing=up]"), (4, 10, 4, "decorated_pot"), (6, 9, 3, slab("wood", top=True)),
        (7, 9, 3, "water_cauldron[level=2]"), (8, 9, 3, slab("wood", top=True)), (8, 10, 3, "potted_allium"), (6, 10, 3, "candle[candles=1,lit=true]"), (9, 9, 4, "composter"),
        (7, 9, 11, slab("wood", top=True)), (7, 10, 11, "cake[bites=3]"), (6, 9, 11, stairs("wood", "west")), (8, 9, 11, stairs("wood", "east")),
        (10, 9, 10, "bookshelf"), (10, 10, 10, "potted_red_tulip"), (4, 9, 10, "loom[facing=north]"), (9, 12, 9, "lantern[hanging=true]"), (5, 12, 5, "lantern[hanging=true]")])
d.loot(10, 9, 4, "home", "south")
d.set(4, 9, 7, "wood_trapdoor[facing=east,half=bottom,open=false]") if False else None

# Hives and wild flowers on top
put(d, [(10, 14, 5, "beehive[facing=west,honey_level=5]"), (10, 14, 9, "beehive[facing=west,honey_level=3]"), (4, 14, 9, "beehive[facing=east,honey_level=5]"), (4, 14, 5, "bee_nest[facing=east,honey_level=2]"),
        (7, 14, 10, "campfire[lit=true,signal_fire=false]")]) if False else put(d, [(10, 14, 5, "beehive[facing=west,honey_level=5]"), (10, 14, 9, "beehive[facing=west,honey_level=3]"),
        (4, 14, 9, "beehive[facing=east,honey_level=5]"), (4, 14, 5, "bee_nest[facing=east,honey_level=2]")])
d.life(9, 15, 10, "bee"), d.life(5, 15, 4, "bee")
flowers(14, 4.3, 1.5, ["dandelion", "poppy", "azure_bluet", "oxeye_daisy", "cornflower" if False else "orange_tulip", "short_grass", "torchflower", None, None])

# ---------------------------------------------------------------- what hangs over the edges

overgrow(d, 1, 6.8, .30, 9, gate)
overgrow(d, -5, 5.0, .22, 6)
overgrow(d, -10, 3.4, .22, 3)
for x, z in cells(7.3, 6.3):                                      # From the eaves of the balcony
    if d.get(x, 8, z) == "trim" and R.random() < .6:
        trail(d, x, 7, z, R.randint(1, 4))
for z in (4, 5, 6, 7, 8):
    x = min(x for x in range(S) if d.get(x, 8, z) == "trim")
    put(d, [(x, 9, z, "wood_fence")])
glow(d, -3, 0, 4.6, 8, .06), glow(d, -7, -6, 3.7, 6, .04), glow(d, 5, 8, 4.2, 6, .08)
if __name__ == "__main__":
    finish(d, -11, -10, -9, -8, -7, -6)
