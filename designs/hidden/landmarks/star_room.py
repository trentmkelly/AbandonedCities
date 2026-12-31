"""Three balls on a string. Inside the big one it is night, as told by people who had last seen it when they were small.

  12  up the painter's ladder and through a hatch beside the moon: paint, brushes, and stars that were left over
   0  the night. The moon smiles, the sun is asleep, the comet needs a haircut, and a star sits where the moon is dark
  -9  the little room of whoever told the stories, with round windows and a kettle
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from hung import *
from kit import slab
from sculpt import ball, limb, ring as hoop, union

d = tower("star_room", "Star room")
R = d.random
Y, OUT, IN = 4.3, 7.35, 5.7                                       # The middle of the big ball, and its radii
Y2, OUT2, IN2 = -7.6, 4.7, 3.5

# ---------------------------------------------------------------- three balls and what they hang on

carve(d, [(ball((M, Y, M), OUT), "roof"), (both(ball((M, Y, M), OUT), lambda x, y, z: y - Y + 1.3), "trim"),
          (lathe([(-6, 3.2), (0, 3.2)]), "trim"), (ball((M, Y2, M), OUT2), "trim"),
          (lathe([(10.4, 4.65), (14, 4.65)]), "wall"),
          (lathe([(14, 5.3), (14.5, 5.2), (15.6, 4.2), (17, 2.6), (18.4, 1.4), (20.4, 1.3), (21.6, 2.2), (23, 3.0)]), "roof")], -13, 22, only_full=("wall",))
for x, z in rim(cells(7.36)):
    d.set(x, 3, z, "wall"), d.set(x, 4, z, "wall")
for y, r in ((-14, 1.1), (-13, 1.5), (-12, 1.1)):
    disc(d, y, r, "shroomlight" if y < -12 else "roof")

# ---------------------------------------------------------------- the night

inside, sky = set(), {}
for x in range(S):
    for z in range(S):
        for y in range(1, 11):
            if math.dist((x + .5, y + .5, z + .5), (M, Y, M)) < IN:
                inside.add((x, y, z))
for x, y, z in inside:
    void(d, x, y, z)
    for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)):
        at = x + a, y + b, z + c
        if at not in inside and at[1] > 0:
            sky[at] = None


def dusk(x, y, z):
    """The colour of the evening that they remembered, darker towards the top."""
    h = y + R.random() * .9
    return "orange_terracotta" if h < 1.6 else "red_terracotta" if h < 2.5 else "brown_terracotta" if h < 3.8 else "gray_terracotta" if h < 5 else "black_terracotta"


for at in sky:
    d.set(*at, dusk(*at))
for x, y, z in sky:                                                # Nobody outside may see through the evening
    for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        at = x + a, y + b, z + c
        if at not in inside and at not in sky and 0 <= at[0] < S and 0 <= at[2] < S and family(split(d.get(*at) or "air")[0]) != "full":
            d.set(*at, "wall" if at[1] in (3, 4) else "trim" if at[1] < 5 else "roof")
painted = set()


def picture(turn, lift, rows, colours):
    """Paints rows of letters on the dome, seen from the middle of the floor, around this direction. `lift` in degrees."""
    t, e = turn * 2 * math.pi, math.radians(lift)
    ahead = np.array((math.sin(t) * math.cos(e), math.sin(e), math.cos(t) * math.cos(e)))
    right = np.array((-math.cos(t), 0, math.sin(t)))
    up = np.cross(right, ahead)
    up = up if up[1] > 0 or lift > 89 else -up
    wide, tall = max(map(len, rows)), len(rows)
    for x, y, z in sky:
        v = np.array((x + .5 - M, y + .5 - Y, z + .5 - M))
        v = v / np.linalg.norm(v)
        if v @ ahead < .3:
            continue
        across, high = v @ right * 6.3, v @ up * 6.3
        i, j = math.floor(tall / 2 - high), math.floor(across + wide / 2)
        if 0 <= i < tall and 0 <= j < len(rows[i]) and rows[i][j] in colours:
            d.set(x, y, z, colours[rows[i][j]])
            painted.add((x, y, z))


GOLD, PALE, GLOW = "yellow_concrete", "ochre_froglight", "shroomlight"
picture(.5, 33, ["..YYY..", ".YYYYY.", "YY#Y#YY", "YYYYYYY", "YY#Y#YY", ".YY#YY.", "..YYY.."], {"Y": PALE, "#": "brown_concrete"})
picture(.25, 33, ["...YYY.", "..YY...", ".YY.o..", ".YYooo.", ".YY.o..", "..YY...", "...YYY."], {"Y": GOLD, "o": GLOW})
picture(.75, 33, ["O..O..O", "..OOO..", ".OOOOO.", "OO#O#OO", ".OOOOO.", "..O#O..", "O..O..O"], {"O": "orange_concrete", "#": "brown_concrete"})
picture(0, 44, ["Y..Y..OO.", ".YYYYOGGO", "YY.YYOGGO", "..Y...OO."], {"Y": "yellow_terracotta", "O": "orange_concrete", "G": GLOW})
picture(.5, 88, ["..G..", "GGGGG", ".GGG.", "GG.GG"], {"G": GLOW})
free = sorted(at for at in sky if at not in painted and at[1] > 2)
R.shuffle(free)
stars = []
for at in free:
    if len(stars) < 24 and all(math.dist(at, other) > 2.4 for other in stars) and all(math.dist(at, other) > 1.9 for other in painted):
        stars.append(at)
        d.set(*at, R.choice((GLOW, LAMP, PALE, "honeycomb_block", LAMP, GLOW)))

for x, z in cells(6.2):
    if math.dist((x + .5, 1.4, z + .5), (M, Y, M)) < IN + .5:
        far = math.hypot(x - C, z - C)
        d.set(x, 0, z, "brown_wool" if far > 4.3 else "orange_wool" if 2.6 < far < 3.5 else "brown_wool" if far > 1.5 else "floor")

# ---------------------------------------------------------------- the way in

for x in range(5, 10):
    for y in range(0, 6):
        for z in range(11, 15):
            hole = abs(x - C) < 2 and 0 < y < 4 - (x != C)
            if hole:
                void(d, x, y, z)
            elif z > 11 and math.hypot(x - C, max(0, y - 2)) < 2.9 and (z < 14 or y == 0 or math.hypot(x - C, max(0, y - 2)) < 2.4):
                d.set(x, y, z, "trim")
            if y == 0 and abs(x - C) < 2:
                d.set(x, 0, z, "paving")
for x, z in ((4, 12), (10, 12)):
    d.set(x, 1, z, "roof") if False else None

# The lantern, whose light came through slits and turned
d.set(C, 0, C, "waxed_chiseled_copper"), d.set(C, 1, C, "shroomlight"), d.set(C, 2, C, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
for side, (a, b) in SIDES.items():
    if side != "south":
        d.set(C + a, 1, C + b, f"waxed_copper_trapdoor[facing={side},half=bottom,open=true]")

# Cushions, still in the shape in which people sat
for x, z, block in ((4, 7, "yellow_carpet"), (4, 8, "yellow_carpet"), (5, 9, "red_carpet"), (10, 7, "yellow_carpet"), (10, 8, "red_carpet"), (9, 9, "yellow_carpet"), (6, 4, "yellow_carpet"), (7, 4, "red_carpet"), (5, 5, "yellow_carpet"),
                    (3, 5, "orange_wool"), (3, 6, "yellow_wool"), (11, 5, "yellow_wool"), (6, 10, "orange_carpet"), (11, 9, "brown_wool"), (10, 5, "orange_carpet")):
    put(d, [(x, 1, z, block)])
put(d, [(4, 1, 9, "candle[candles=2,lit=true]"), (8, 1, 4, "cake[bites=5]")])
d.loot(4, 1, 10, "records", "north")

# ---------------------------------------------------------------- the painter's ladder, and what is behind the sky

for y, r in ((13, 3.7), (14, 3.4), (15, 2.9), (16, 1.9)):
    for x, z in cells(r):
        void(d, x, y, z)
for x, z in cells(3.7):
    d.set(x, 12, z, "floor")
d.box(9, 1, 4, 9, 12, 4, "wood")
d.box(9, 1, 5, 9, 11, 5, "ladder[facing=south]")
d.set(9, 12, 5, "wood_trapdoor[facing=north,half=top,open=true]")
put(d, [(5, 13, 5, "orange_concrete"), (5, 14, 5, "potted_dandelion"), (4, 13, 6, "yellow_concrete"), (4, 13, 7, "decorated_pot"), (4, 13, 8, "water_cauldron[level=2]"), (5, 13, 9, "shroomlight"), (6, 13, 10, "shroomlight"), (5, 14, 9, "ochre_froglight"),
        (7, 13, 10, slab("wood", top=True)), (8, 13, 10, slab("wood", top=True)), (7, 14, 10, "candle[candles=3,lit=true]"), (7, 13, 9, stairs("wood", "north")), (10, 13, 7, "loom[facing=west]"), (10, 13, 8, "barrel[facing=up]"),
        (6, 13, 7, "white_carpet"), (7, 13, 7, "yellow_carpet"), (6, 13, 6, "orange_carpet"), (7, 13, 4, "yellow_wool"), (6, 13, 4, "orange_wool")])
d.loot(9, 13, 9, "vault", "north")
for turn in (0, .25, .5, .75):
    window(d, turn, 13, 4.3, .5, "orange_stained_glass", None, depth=1.2)

# ---------------------------------------------------------------- the storyteller's room

room = set()
for x, z in cells(3.6):
    for y in range(-9, -4):
        if math.dist((x + .5, y + .5, z + .5), (M, Y2 + .2, M)) < 3.75:
            void(d, x, y, z), room.add((x, z))
for x, z in cells(3.6):
    d.set(x, -10, z, "floor")
for x, z in cells(2.0):
    void(d, x, -4, z), void(d, x, -3, z)
d.box(C, -9, 10, C, -6, 10, "wood"), d.box(C, -5, 10, C, -1, 10, "trim")
d.box(C, -9, 9, C, 0, 9, "ladder[facing=north]")
for turn, y in ((.25, -8), (.5, -8), (.75, -8), (.875, -8), (.125, -8)):
    window(d, turn, y + .5, 4.1, .8 if turn % .25 else 1.5, "yellow_stained_glass" if turn % .25 else "orange_stained_glass", "roof", depth=1)
d.bed(10, -9, 7, "north", "orange")
put(d, [(10, -9, 8, "barrel[facing=up]"), (10, -8, 8, "candle[candles=1,lit=true]"), (4, -9, 6, "smoker[facing=east,lit=true]"), (4, -9, 7, "water_cauldron[level=3]"), (4, -9, 8, "barrel[facing=up]"), (4, -8, 8, "cake[bites=2]"),
        (7, -9, 4, slab("wood", top=True)), (7, -8, 4, "candle[candles=3,lit=true]"), (6, -9, 4, "bookshelf"), (8, -9, 4, "decorated_pot"), (6, -8, 4, "potted_dandelion"), (7, -9, 5, stairs("wood", "south")),
        (5, -9, 9, "bookshelf"), (5, -8, 9, "bookshelf"), (7, -3, 6, "lantern[hanging=true]"), (6, -9, 6, "orange_carpet"), (7, -9, 6, "brown_carpet"), (8, -9, 6, "orange_carpet"), (6, -9, 7, "brown_carpet"), (7, -9, 7, "orange_carpet"), (8, -9, 7, "brown_carpet")])
d.loot(9, -9, 9, "home", "west")
gate = lambda x, z: z > 11 and 3 < x < 11
skin = sorted(at for at, block in d.blocks.items() if block.split("_")[0].split("[")[0] in ("trim", "roof") and -3 <= at[1] <= 9 and not gate(at[0], at[2]) and at not in sky and math.hypot(at[0] - C, at[2] - C) > 3.7
              and any(empty(d, at[0] + a, at[1], at[2] + b) and (at[0] + a, at[1], at[2] + b) not in inside for a, b in SIDES.values()))
R.shuffle(skin)
outer = []
for at in skin:                                                    # Stars on the outside as well
    if all(math.dist(at, other) > 3.2 for other in outer):
        outer.append(at)
        d.set(*at, LAMP)
glow(d, -12, -9, 3.0, 5, .1)
drape(d, rim(cells(7.36)), 0, 4, .4, 9, gate)
finish(d, 0, -10, 12)
