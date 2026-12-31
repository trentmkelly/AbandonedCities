"""It told the hours in a place without a day, and it looks like what it is: a set of chimes on a string.

  13  under the roof hang the smallest bells, for birthdays
   7  the ringers' room, with the keyboard that plays all the others
   0  an open pavilion inside a ring of long copper tubes, and a clock made of candles
 -10  in the great bell somebody has put a bed. It must have been a sound sleeper
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from hung import *
from kit import slab

d = tower("house_of_bells", "House of bells")
R = d.random
COPPER, CUT, CARVED = "waxed_copper_block", "waxed_cut_copper", "waxed_chiseled_copper"

# ---------------------------------------------------------------- the great bell

BELL = [(-13, 5.3), (-12.3, 5.0), (-11, 4.3), (-9, 3.9), (-6, 3.5), (-4.6, 2.9), (-3.6, 2.0), (-3, 1.7)]
carve(d, [(lathe(BELL), CUT)], -13, -4)
thick = lambda y: float(np.interp(y, [h for h, _ in BELL], [r for _, r in BELL]))
for y in range(-13, -3):
    for x, z in cells(min(thick(y), thick(y + 1)) - (1.25 if y > -13 else .9)):
        void(d, x, y, z)
for x, z in rim(cells(3.61)):
    if d.get(x, -8, z) not in ("air", None):
        d.set(x, -8, z, CARVED)
for x, z in cells(2.9):
    d.set(x, -11, z, "waxed_copper_grate")
for y, r in ((-14, 1.1), (-13, 1.1), (-12, .5)):                   # The clapper, which is a lamp as well
    disc(d, y, r, "shroomlight" if y < -12 else "roof")

# ---------------------------------------------------------------- the pavilion

carve(d, [(lathe([(-3, 2.6), (-2, 4.2), (-1, 5.6), (0, 6.1), (1, 6.1)]), "trim")], -3, 0)
for x, z in cells(1.1):
    d.set(x, -3, z, "trim"), d.set(x, -4, z, "roof") if empty(d, x, -4, z) else None
for x, z in cells(5.4):
    d.set(x, 0, z, "paving" if math.hypot(x - C, z - C) > 2.4 else "waxed_copper_grate")
    if math.hypot(x - C, z - C) < 1.5:
        void(d, x, -1, z), void(d, x, -2, z)
d.box(6, 0, 12, 8, 0, 14, "paving")
for x in (5, 9):
    d.set(x, 0, 13, "trim"), d.set(x, 0, 14, "trim"), d.set(x, -1, 13, stairs("trim", "north", top=True))
    d.box(x, 1, 13, x, 1, 14, "trim_wall")
posts = [spot(5.5, (k + .5) / 8) for k in range(8)]
for x, z in posts:
    d.box(x, 1, z, x, 6, z, "trim")
    for side, (a, b) in SIDES.items():
        if 0 <= x + a < S and 0 <= z + b < S and empty(d, x + a, 5, z + b):
            d.set(x + a, 5, z + b, stairs("trim", opposite(side), top=True))
for x, z in rim(cells(6.1)):
    if empty(d, x, 1, z) and not (z > 11 and abs(x - C) < 3):
        d.set(x, 1, z, "trim_wall")

# ---------------------------------------------------------------- the ringers' room

carve(d, [(lathe([(6, 5.6), (6.5, 6.1), (8, 6.1)]), "trim")], 6, 7)
for x, z in cells(5.3):
    d.set(x, 7, z, "floor")
    d.set(x, 12, z, "wood")
for x, z in rim(cells(5.3)):
    d.box(x, 8, z, x, 12, z, "wall")
for k in range(8):
    x, z = spot(5.7, (k + .5) / 8)
    d.box(x, 8, z, x, 11, z, "accent")
for turn in (0, .25, .5, .75):
    window(d, turn, 10, 5.2, 1.5, "orange_stained_glass" if turn % .5 else "yellow_stained_glass", "trim", depth=1)

# ---------------------------------------------------------------- the roof, whose edge carries the tubes

carve(d, [(lathe([(12, 7.45), (13, 7.2), (13.6, 6.2), (14.5, 5.3), (16, 4.0), (18, 2.4), (19.4, 1.6)]), "roof")], 12, 19)
for y, r in ((13, 4.6), (14, 4.1), (15, 3.2), (16, 2.0)):
    for x, z in cells(r):
        void(d, x, y, z)
for x, z in cells(5.0):
    d.set(x, 12, z, "wood")
carve(d, [(lathe([(18.6, 1.6), (19.0, 3.4), (19.6, 3.2), (20.6, 1.6), (23, 1.6)]), "roof")], 18, 22)

tubes, taken = 15, []
for k in range(tubes):
    turn = (k + 1.1) / (tubes + 1.2)
    free = [p for p in cells(7.4, 6.5) if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 1 for q in taken)]
    x, z = min(free, key=lambda p: math.hypot(p[0] - C - 7 * math.sin(turn * 2 * math.pi), p[1] - C - 7 * math.cos(turn * 2 * math.pi)))
    taken.append((x, z))
    low = round(7.5 - 18.5 * (1 - k / (tubes - 1)) ** 1.15)
    d.set(x, 12, z, "roof"), d.set(x, 11, z, CHAIN)
    d.box(x, low, z, x, 10, z, (COPPER, "waxed_exposed_copper")[k % 2])
    d.set(x, 10, z, CARVED), d.set(x, low, z, CUT)

# ---------------------------------------------------------------- ways up and down

climb(d, round_path(4.2, .27, .8)[:7], 1)
void(d, C, 0, 6)
d.box(C, -10, C, C, 1, C, "wood_log")
d.box(C, -10, 6, C, 0, 6, "ladder[facing=north]")
for y in (-3, -4):
    void(d, C, y, 5) if False else None
d.box(5, 8, 4, 5, 12, 4, "ladder[facing=south]")


def bell(x, top, z, chain):
    """One of middling size, three blocks wide."""
    d.box(x, top - chain + 1, z, x, top, z, CHAIN)
    y = top - chain
    d.set(x, y, z, "roof")
    for side, (a, b) in SIDES.items():
        d.set(x + a, y, z + b, stairs("waxed_cut_copper", opposite(side)))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if a or b:
                d.set(x + a, y - 1, z + b, "waxed_copper_trapdoor[facing=%s,half=top,open=true]" % outward(C + a, C + b)) if not (a and b) else None
    d.set(x, y - 1, z, "waxed_lightning_rod[facing=down]")


bell(4, 6, 9, 1), bell(10, 6, 10, 1)
for x, z, n in ((9, 4, 2), (7, 3, 1), (4, 6, 2), (10, 7, 1)):
    if empty(d, x, 6, z) and empty(d, x, 6 - n, z):
        d.box(x, 7 - n, z, x, 6, z, CHAIN), d.set(x, 6 - n, z, "bell[attachment=ceiling,facing=north]")
# ---------------------------------------------------------------- the clock: twelve candles, of which seven have burnt down

around = sorted((p for p in rim(cells(6.1)) if d.get(p[0], 1, p[1]) == "trim_wall" and p[1] < 12), key=lambda p: (.5 - math.atan2(p[0] - C, p[1] - C) / 2 / math.pi) % 1)
for i in range(12):
    x, z = around[round(1 + i * (len(around) - 3) / 11)]
    if empty(d, x, 2, z):
        d.set(x, 2, z, f"{'orange_' if i % 3 == 0 else ''}candle[candles={1 if i < 7 else 2 if i == 7 else 4},lit={str(i == 7).lower()}]")
put(d, [(9, 1, 11, stairs("wood", "south")), (5, 1, 11, stairs("wood", "south")), (3, 1, 6, stairs("wood", "west")), (3, 1, 7, stairs("wood", "west")), (3, 1, 8, stairs("wood", "west")), (4, 1, 4, "flowering_azalea"),
        (11, 1, 9, "decorated_pot"), (5, 1, 3, "wood_fence"), (6, 1, 6, "wood_fence"), (8, 1, 6, "wood_fence"), (6, 1, 5, "wood_fence"), (8, 1, 5, "wood_fence")])

# ---------------------------------------------------------------- the ringers' room

for x in range(5, 10):
    put(d, [(x, 8, 10, "note_block"), (x, 9, 10, "wood_pressure_plate"), (x, 11, 10, CHAIN), (x, 10, 10, CHAIN)])
for x in (6, 7, 8):
    put(d, [(x, 8, 9, stairs("wood", "north"))])
for x, z in cells(3.3):
    if 5 <= z <= 8 and empty(d, x, 8, z) and d.get(x, 7, z) == "floor":
        d.set(x, 8, z, "orange_carpet" if (z - 5) % 3 else "brown_carpet")
for x, z in ((9, 5), (10, 5), (8, 4)):
    d.set(x, 8, z, "wood_fence")
d.bed(11, 8, 8, "north", "yellow")
put(d, [(3, 8, 6, "smoker[facing=east,lit=true]"), (3, 8, 7, "water_cauldron[level=3]"), (3, 8, 8, "barrel[facing=up]"), (3, 9, 8, "cake[bites=3]"), (4, 8, 9, "decorated_pot"), (4, 8, 10, "bookshelf"),
        (4, 9, 10, "potted_torchflower"), (11, 8, 6, "barrel[facing=up]"), (11, 9, 6, "candle[candles=2,lit=true]"), (10, 8, 10, "loom[facing=north]"), (9, 11, 6, "lantern[hanging=true]"),
        (5, 11, 7, "lantern[hanging=true]"), (6, 8, 3, "decorated_pot")])
d.loot(10, 8, 9, "home", "west")
void(d, 9, 8, 8), d.life(9, 8, 8, "copper_golem")

# ---------------------------------------------------------------- under the roof: the smallest ones, and somebody's birthday

for i, (x, z) in enumerate(((5, 7), (6, 5), (8, 5), (9, 7), (8, 9), (6, 9), (7, 6), (7, 8))):
    top = max(y for y in range(13, 20) if all(empty(d, x, h, z) for h in range(13, y + 1)))
    low = max(15, top - 1 - i % 2)
    d.box(x, low, z, x, top, z, CHAIN), d.set(x, low, z, "bell[attachment=ceiling,facing=%s]" % ("north", "east")[i % 2])
for i, (x, z) in enumerate(((3, 6), (3, 7), (3, 8), (11, 6), (11, 7), (11, 8))):
    put(d, [(x, 13, z, slab("wood", top=True)), (x, 14, z, ("bell[attachment=floor,facing=east]", "candle[candles=2,lit=true]", "decorated_pot", "bell[attachment=floor,facing=west]", "bell[attachment=floor,facing=north]", "potted_dandelion")[i])])
put(d, [(7, 13, 7, "barrel[facing=up]"), (7, 14, 7, "orange_candle_cake[lit=true]"), (6, 13, 7, "yellow_carpet"), (8, 13, 7, "orange_carpet"), (7, 13, 8, "yellow_carpet"), (7, 13, 6, "orange_carpet"),
        (5, 13, 10, "orange_wool"), (9, 13, 10, "yellow_wool"), (10, 13, 5, "bookshelf"), (10, 13, 9, LAMP), (4, 13, 9, LAMP)])
d.loot(9, 13, 4, "records", "south")

# ---------------------------------------------------------------- in the great bell

d.bed(8, -10, 9, "west", "brown")
put(d, [(6, -10, 9, "barrel[facing=up]"), (6, -9, 9, "candle[candles=1,lit=true]"), (9, -10, 8, "brown_wool"), (9, -9, 8, "orange_wool"), (9, -10, 7, "orange_carpet"), (8, -10, 7, "orange_carpet"),
        (9, -10, 6, "potted_fern"), (8, -10, 5, "decorated_pot")])
d.loot(5, -10, 8, "vault", "east")
d.set(5, -7, 7, LAMP)
gate = lambda x, z: z > 11 and 4 < x < 10
drape(d, rim(cells(6.1)), -3, 0, .3, 8, gate)
glow(d, -3, 0, 5.0, 8, 1 / 16)
finish(d, 12)
