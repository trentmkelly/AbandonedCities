"""The ghost train: a crooked house with eyes, horns and a mouth, and a track that goes in on one side and comes out on the other.

  South    the platform; the cart waits on a slope, held by its brakes until somebody presses the button
  Middle   kitchen where everything floats | the throat, going in | the men who ran it | the throat, coming out | corridor of eyes
  North    forest, climbing | ballroom, seen from its gallery | a room built upside down, going down
Between middle and north runs the passage behind the scenes, with a door in either side wall. From the control room stairs go up into the
loft, where the monsters were made; gratings there look down into every scene, and a ladder leads up behind the eyes of the house.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs
from park_kit import *

d = Design("park_dark_ride", "Ghost train", size=41, world="site")
rnd = d.random
NIGHT, PURPLE = "black_concrete", "purple_concrete"
LOFT = 9
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"

# ------------------------------------------------------------------------------------------------ The track, as a list of places
track = [(20, 2, 33)]


def go(side, n, rise=0):
    dx, dz = SIDES[side]
    for _ in range(n):
        x, y, z = track[-1]
        track.append((x + dx, y + rise, z + dz))


go("west", 1, -1), go("west", 5)                               # off the brakes
go("north", 7), go("west", 9), go("north", 13)                 # throat, kitchen
go("north", 5, 1), go("north", 1), go("east", 29)              # up through the forest, along the gallery of the ballroom
go("south", 1), go("south", 5, -1), go("south", 7)             # down through the room that is upside down
go("west", 3), go("south", 4), go("east", 4), go("south", 4), go("west", 9)   # eyes
go("south", 1), go("south", 2, 1), go("south", 2), go("west", 5), go("west", 1, -1)
assert track[0] == track.pop(), "The track is no loop"
assert len(set(track)) == len(track)
BRAKES = {(20, 2, 33), (19, 1, 33)}


def rails():
    """Every rail with its shape. Lays redstone under those that push."""
    count, since, result = len(track), 9, {}
    for i, (x, y, z) in enumerate(track):
        near = []
        for ox, oy, oz in (track[i - 1], track[(i + 1) % count]):
            side = next(side for side, move in SIDES.items() if move == (ox - x, oz - z))
            near.append((side, oy - y))
        up = [side for side, rise in near if rise > 0]
        sides = {side for side, _ in near}
        assert len(up) < 2 and (not up or opposite(up[0]) in sides)
        curve = sides not in ({"north", "south"}, {"east", "west"})
        shape = f"ascending_{up[0]}" if up else next(a + "_" + b for a, b in (("north", "south"), ("east", "west"), ("north", "east"), ("north", "west"), ("south", "east"), ("south", "west")) if {a, b} == sides)
        climbing = track[(i + 1) % count][1] > y
        since += 1
        if (x, y, z) in BRAKES:
            result[x, y, z] = f"powered_rail[powered=false,shape={shape}]"
        elif climbing or not curve and since >= 6 and not any(track[(i + k) % count] in BRAKES for k in (-1, 1)):
            result[x, y, z] = f"powered_rail[powered=true,shape={shape}]"
            since = 0
        else:
            result[x, y, z] = f"rail[shape={shape}]"
    return result


RAILS = rails()


def joins(at):
    """The two places this rail leads to, read from its shape alone."""
    x, y, z = at
    shape = split(RAILS[at])[1]["shape"]
    if shape.startswith("ascending_"):
        side = shape[10:]
        (ax, az), (bx, bz) = SIDES[side], SIDES[opposite(side)]
        return {(x + ax, y + 1, z + az), (x + bx, y, z + bz)}
    return {(x + SIDES[side][0], y, z + SIDES[side][1]) for side in shape.split("_")}


for i, at in enumerate(track):                                 # every rail must meet the next, and be met by it
    after = track[(i + 1) % len(track)]
    for a, b in ((at, after), (after, at)):
        x, y, z = b
        assert b in joins(a) or (x, y + 1, z) in joins(a), f"{a} {RAILS[a]} does not lead to {b}"
    assert not ("powered_rail" in RAILS[at] and "ascending" not in RAILS[at] and split(RAILS[at])[1]["shape"] not in ("north_south", "east_west"))

# ------------------------------------------------------------------------------------------------ Grounds and shell
d.box(0, 0, 0, 40, 0, 40, "grass")
d.box(5, 0, 31, 35, 0, 40, "paving"), d.box(0, 0, 15, 1, 0, 40, "paving"), d.box(39, 0, 15, 40, 0, 40, "paving"), d.box(0, 0, 0, 40, 0, 3, "cobbles")
for x in range(14, 27):
    for z in range(37, 41):
        d.set(x, 0, z, PURPLE if (x + z) % 4 == 0 else "paving_2" if (x - z) % 4 == 0 else "paving")
d.box(2, 0, 4, 38, 0, 30, "foundation")
d.box(3, 0, 5, 37, 0, 29, "smooth_stone")
d.walls(2, 1, 4, 38, LOFT, 30, "wall")
d.box(3, LOFT, 5, 37, LOFT, 29, "floor")
for x in range(2, 39):
    for z in (4, 30):
        d.set(x, 1, z, "foundation")
for z in range(4, 31):
    for x in (2, 38):
        d.set(x, 1, z, "foundation")
BACK = "spruce_planks"                                         # the backs of the scenery are bare boards
for x in (13, 27):
    d.box(x, 1, 5, x, 8, 15, BACK)
d.box(3, 1, 15, 37, 8, 15, BACK), d.box(3, 1, 18, 37, 8, 18, BACK)
for x in (12, 16, 24, 28):
    d.box(x, 1, 18, x, 8, 29, BACK)

# ------------------------------------------------------------------------------------------------ Loft, roofs and horns
d.walls(9, 10, 4, 31, 12, 30, "wall")
d.gable_roof(8, 3, 32, 31, 12, ridge="z", gable=None)
for i in range(12):                                            # gable walls, one block in
    for z in (4, 30):
        d.box(9 + i, 12 + i, z, 31 - i, 12 + i, z, "wall")
for z in range(3, 32):                                         # bargeboards
    if z in (3, 31):
        for i in range(12):
            d.set(8 + i, 12 + i, z, PURPLE if i % 2 else PINK), d.set(32 - i, 12 + i, z, PURPLE if i % 2 else PINK)
        d.set(20, 24, z, YELLOW)
for west in (True, False):                                     # the shoulders: shallow roofs over the outer rooms
    m = (lambda x: x) if west else (lambda x: 40 - x)
    for i, x in enumerate(range(1, 9)):
        y = LOFT + 1 + i // 2
        for z in range(3, 32):
            d.set(m(x), y, z, slab("roof", top=bool(i % 2)))
            if z in (4, 30) and x > 1:
                d.box(m(x), LOFT, z, m(x), y - 1, z, "wall")
    d.box(m(8), 12, 3, m(8), 12, 31, "roof")
for z in (9, 15, 21):                                          # braces outside
    for x, side, out in ((2, "east", 1), (38, "west", 39)):
        d.box(out, 1, z, out, 6, z, "trim"), d.set(out, 7, z, stairs("trim", side))

# ------------------------------------------------------------------------------------------------ Scenes
SEEN = range(1, 9)


def paint(x1, z1, x2, z2, block, floor=None, ceiling=None):
    """Papers the four walls of a scene from inside; block may be a function of place."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1):
                for y in SEEN:
                    if x in (2, 38) or z in (4, 15, 18, 30):   # not through the outer walls, nor on the boards along the passage
                        continue
                    d.set(x, y, z, block)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, 0, z, floor), d.set(x, LOFT, z, ceiling)


# lining in front of the outer walls, so that the scenes are papered there as well
def line_outer(x1, z1, x2, z2, block, inner=()):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (3, 37) or z in (5, 29) or z in (14, 19) or x in inner:
                for y in SEEN:
                    d.set(x, y, z, block)


# 1. The kitchen: blue and white tiles, and nothing stands where it should
tiles = lambda x, y, z: "white_concrete" if y > 3 else "light_blue_terracotta" if (x + y + z) % 2 else "white_terracotta"
paint(3, 19, 11, 29, tiles, lambda x, y, z: "black_concrete" if (x + z) % 2 else "white_concrete", "gray_concrete")
line_outer(3, 19, 11, 29, tiles, (11,))


def hung(x, y, z, block, *chains):
    d.set(x, y, z, block)


def rope(x, y, z):
    d.box(x, y, z, x, LOFT - 1, z, CHAIN)


for x in range(7, 10):                                         # a table laid for two, tilting
    for z in (22, 23):
        d.set(x, 4 if x < 9 else 5, z, slab("spruce"))
d.set(7, 3, 22, "spruce_fence"), d.set(7, 3, 23, "spruce_fence")
d.set(7, 5, 22, "cake"), d.set(8, 5, 23, "white_candle[candles=3]"), rope(7, 5, 23), rope(9, 6, 22)
for x, y, z, s in ((6, 5, 22, "east"), (10, 3, 23, "west"), (8, 6, 20, "north"), (7, 2, 28, "south")):
    d.set(x, y, z, stairs("spruce", opposite(s))), rope(x, y + 1, z)
for x, y, z, b in ((10, 5, 27, "furnace[facing=west]"), (10, 6, 27, "iron_trapdoor[facing=west,half=bottom,open=false]"), (4, 5, 21, "cauldron"), (8, 4, 27, "smoker[facing=north]"), (10, 6, 20, "barrel[facing=west]"), (4, 4, 23, "decorated_pot"), (6, 6, 25, "hay_block[axis=x]"), (9, 3, 25, "pumpkin"), (4, 6, 27, "crafting_table")):
    d.set(x, y, z, b)
    if b.startswith(("cauldron", "iron_trap")):
        rope(x - 1, y, z) if b.startswith("cauldron") and False else None
    rope(x, y + 1, z) if d.get(x, y + 1, z) is None else None
rope(10, 7, 27)
d.box(8, 1, 19, 11, 1, 19, "polished_andesite"), d.set(9, 1, 19, "water_cauldron[level=2]"), d.box(8, 4, 19, 11, 4, 19, slab("spruce", top=True)), d.set(11, 2, 19, "flower_pot"), d.set(8, 5, 19, "decorated_pot")
d.box(9, 1, 28, 10, 1, 28, "polished_andesite"), d.set(9, 2, 28, "red_candle[candles=2]")

# 2. The forest, at night, climbing
def dusk(x, y, z):
    n = (x * 7 + y * 13 + z * 11) % 23
    return LAMP if n == 0 and y > 4 else "green_terracotta" if y < 3 + (x + z) % 3 else "blue_terracotta" if y < 6 else "cyan_terracotta" if y == 6 and n < 6 else NIGHT


paint(3, 5, 12, 14, dusk, lambda x, y, z: "podzol" if (x * z) % 3 else "moss_block", NIGHT)
line_outer(3, 5, 12, 14, dusk, (12,))
for x in range(8, 13):                                         # the moon on the east wall
    for z in range(8, 14):
        for y in range(3, 9):
            if x == 12 and math.hypot(z - 11, y - 5.6) < 2.3:
                d.set(12, y, z, "yellow_terracotta" if math.hypot(z - 10, y - 6) < 1.9 else "white_terracotta")
for x, z, h in ((8, 10, 8), (11, 14, 8), (7, 13, 8), (10, 7, 4), (3, 9, 8), (9, 13, 8)):
    for y in range(1, h + 1):
        d.set(x, y, z, "dark_oak_log[axis=y]")
    if h == 8:
        for a, b in SIDES.values():
            if 3 <= x + a <= 12 and 5 <= z + b <= 14:
                d.set(x + a, 8, z + b, "dark_oak_leaves[persistent=true]"), d.set(x + a, 7, z + b, "dark_oak_leaves[persistent=true]") if (a + z) % 2 else None
                if d.get(x + a, 1, z + b) is None:
                    d.set(x + a, 1, z + b, "fern" if b else "brown_mushroom")
for x, y, z, s in ((8, 4, 10, "west"), (7, 3, 13, "west"), (9, 5, 13, "north")):   # those who look out of the trunks
    d.set(x, y, z, "carved_pumpkin[facing=" + s + "]")
d.set(11, 1, 11, "moss_carpet"), d.set(10, 1, 11, "red_mushroom_block"), d.set(10, 2, 11, None)
d.box(10, 1, 10, 10, 2, 10, "mushroom_stem"), d.box(9, 3, 9, 11, 3, 11, "red_mushroom_block"), d.set(10, 4, 10, "red_mushroom_block"), d.set(8, 3, 10, "dark_oak_log[axis=y]"), d.set(10, 1, 11, None)
d.set(6, 4, 14, "cobweb"), d.set(12, 6, 12, "cobweb"), d.set(4, 7, 6, "cobweb")

# 3. The ballroom, two storeys high
gilt = lambda x, y, z: "yellow_terracotta" if y in (1, 5, 8) else "red_terracotta" if (x + z) % 4 else "white_terracotta"
paint(14, 5, 26, 14, gilt, lambda x, y, z: "polished_blackstone" if (x + z) % 2 else "smooth_quartz", "dark_oak_planks")
line_outer(14, 5, 26, 14, gilt, (14, 26))
d.box(14, 5, 6, 26, 5, 8, "dark_oak_planks")                   # gallery, on columns
for x in range(14, 27):
    d.set(x, 6, 8, "dark_oak_fence") if x % 4 != 2 else d.box(x, 1, 8, x, 8, 8, "quartz_pillar[axis=y]")
    d.set(x, 4, 8, stairs("dark_oak", "north", top=True)) if x % 4 != 2 else None
for x in (17, 20, 23):                                         # tall mirrors under the gallery
    d.box(x, 2, 5, x, 3, 5, "light_blue_stained_glass")
d.set(20, 8, 11, "dark_oak_fence"), d.box(20, 7, 11, 20, 8, 11, CHAIN)
for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
    d.set(20 + a, 6, 11 + b, LAMP if abs(a) + abs(b) == 2 else "waxed_cut_copper")


def dancer(x, z, skirt, face, lady=True):
    """A ghost in an old gown, or in a tail coat."""
    if lady:
        d.set(x, 1, z, skirt + "_wool"), d.set(x, 2, z, skirt + "_wool"), d.set(x, 3, z, "skeleton_skull[rotation=%d]" % face)
        for s, (a, b) in SIDES.items():
            if d.get(x + a, 1, z + b) is None:
                d.set(x + a, 1, z + b, skirt + "_carpet")
    else:
        d.set(x, 1, z, "polished_blackstone_wall"), d.set(x, 2, z, "black_wool"), d.set(x, 3, z, "wither_skeleton_skull[rotation=%d]" % face)


dancer(17, 11, "white", 12), dancer(18, 11, "black", 4, False)
dancer(23, 10, "pink", 0), dancer(23, 11, "black", 8, False)
dancer(21, 13, "light_blue", 12), dancer(22, 13, "black", 4, False)
dancer(25, 13, "yellow", 6)                                    # she has nobody to dance with
d.box(14, 1, 9, 14, 1, 10, "dark_oak_planks"), d.box(14, 2, 9, 14, 4, 10, "note_block"), d.set(15, 1, 10, stairs("dark_oak", "east")), d.set(14, 5, 9, None), d.box(14, 2, 11, 14, 5, 11, "waxed_copper_block"), d.box(14, 2, 12, 14, 4, 12, "waxed_cut_copper"), d.box(14, 1, 11, 14, 1, 12, "dark_oak_planks")

# 4. The room that is upside down: its floor is on the ceiling
paper = lambda x, y, z: "white_concrete" if y == 1 else "dark_oak_planks" if y == 8 else "lime_terracotta" if (x + z) % 2 else "yellow_terracotta"
paint(28, 5, 37, 14, paper, lambda x, y, z: "white_concrete", "spruce_planks")
line_outer(28, 5, 37, 14, paper)
for x in range(29, 33):                                        # the carpet, and what stands on it
    for z in range(9, 13):
        d.set(x, LOFT, z, "red_wool" if x in (29, 32) or z in (9, 12) else "orange_wool")
d.box(30, 7, 10, 31, 7, 11, slab("spruce")), d.set(30, 8, 10, "spruce_fence"), d.set(31, 8, 11, "spruce_fence")
d.set(29, 8, 10, stairs("spruce", "west", top=True)), d.set(32, 8, 11, stairs("spruce", "east", top=True)), d.set(30, 8, 12, stairs("spruce", "south", top=True))
d.box(28, 7, 13, 28, 8, 14, "bookshelf"), d.box(28, 6, 14, 28, 8, 14, "bookshelf"), d.box(36, 8, 11, 36, 8, 12, "pink_wool"), d.set(36, 8, 13, "white_wool")
d.box(28, 5, 9, 28, 8, 11, "bricks"), d.box(28, 7, 10, 28, 8, 10, NIGHT), d.box(28, 1, 9, 28, 4, 11, "bricks"), d.set(29, 5, 10, slab("stone_brick", top=True))
d.set(30, 1, 10, CHAIN), d.set(30, 2, 10, CHAIN)               # the lamp hangs upwards
for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
    d.set(30 + a, 3, 10 + b, LAMP if a or b else "waxed_cut_copper")
d.box(34, 3, 5, 35, 5, 5, "light_blue_stained_glass")
for y, half in ((7, "upper"), (8, "lower")):                   # and somebody's door
    d.box(31, y, 14, 32, y, 14, "crimson_planks")

# 5. The corridor of eyes
paint(29, 19, 37, 29, NIGHT, "black_concrete", NIGHT)
line_outer(29, 19, 37, 29, NIGHT)
d.box(33, 1, 22, 37, 8, 22, NIGHT), d.box(29, 1, 26, 33, 8, 26, NIGHT)
d.box(29, 5, 19, 37, 8, 29, NIGHT)                             # a low ceiling
IRIS = ["red_concrete", "yellow_concrete", "lime_concrete", "light_blue_concrete", "orange_concrete", "magenta_concrete", LAMP]


def eye(x, y, z, side, size, iris):
    """Painted on a wall: small ones are two blocks, large ones three by three."""
    along = (1, 0) if SIDES[side][1] else (0, 1)
    spots = {(0, 0): iris, (1, 0): WHITE, (-1, 0): WHITE} if size == 1 else {(a, b): WHITE for a in (-1, 0, 1) for b in (-1, 0, 1) if abs(a) + abs(b) < 2 or size == 3}
    spots[0, 0] = iris
    for (a, b), block in spots.items():
        at = x + along[0] * a, y + b, z + along[1] * a
        if d.get(*at) == NIGHT and at not in EYES:
            d.set(*at, block), EYES.add(at)


EYES = set()
for i, (x, y, z, side, size) in enumerate(((31, 3, 19, "south", 2), (35, 2, 19, "south", 1), (37, 3, 20, "west", 2), (35, 3, 22, "north", 2), (28, 3, 21, "east", 2), (28, 2, 24, "east", 1), (30, 3, 26, "north", 2), (32, 2, 26, "north", 1), (34, 3, 22, "south", 1),
                                           (37, 2, 24, "west", 1), (37, 3, 27, "west", 2), (31, 2, 26, "south", 1), (33, 3, 29, "north", 2), (30, 3, 29, "north", 1), (36, 2, 29, "north", 1), (29, 4, 26, "north", 1), (28, 4, 22, "east", 1))):
    eye(x, y, z, side, size, IRIS[i % 7])

# The two throats
for x1, x2 in ((13, 15), (25, 27)):
    for z in range(19, 30):
        for y in range(1, 9):
            for x in (x1 - 1, x2 + 1):
                d.set(x, y, z, "red_terracotta" if z % 3 else "crimson_planks")
        d.box(x1, 7, z, x2, 7, z, "red_terracotta" if z % 3 else "crimson_planks")
        if z % 3 == 0:
            d.set(x1, 6, z, stairs("crimson", "west", top=True)), d.set(x2, 6, z, stairs("crimson", "east", top=True))
        d.box(x1, 0, z, x2, 0, z, "red_terracotta")
    d.box(x1, 1, 18, x2, 6, 18, NIGHT)
# going in, one heads straight for somebody
d.box(13, 1, 19, 15, 6, 20, "gray_wool")
for x, y, b in ((13, 4, YELLOW), (15, 4, YELLOW), (13, 3, "gray_wool"), (13, 2, WHITE), (14, 2, NIGHT), (15, 2, WHITE), (14, 1, NIGHT), (13, 1, NIGHT), (15, 1, NIGHT), (14, 3, "black_wool"), (13, 5, "gray_wool"), (14, 5, "gray_wool"), (14, 4, "gray_wool")):
    d.set(x, y, 21, b)
d.set(13, 4, 22, None)
d.box(25, 1, 19, 27, 1, 24, None)

# ------------------------------------------------------------------------------------------------ Behind the scenes: passage and control room
d.box(3, 0, 16, 37, 0, 17, "polished_andesite")
d.box(3, LOFT, 16, 37, LOFT, 17, "floor")
for x in range(3, 38):                                         # the backs of the walls are boards and struts
    if x % 4 == 0:
        d.set(x, 8, 16, log("stripped_spruce_log", "z")), d.set(x, 8, 17, log("stripped_spruce_log", "z"))
for x in (10, 18, 26, 31):
    d.set(x, 7, 16, LAMP), d.set(x, 8, 16, "spruce_planks")
for x, z, room in ((9, 15, "forest"), (18, 15, "ball"), (24, 15, "ball"), (29, 15, "upside"), (9, 18, "kitchen"), (20, 18, "control"), (26, 18, "throat"), (30, 18, "eyes")):
    d.box(x, 1, z, x, 2, z, "air")                             # doors for those who worked here
for x, z, side in ((9, 15, "north"), (18, 15, "north"), (24, 15, "north"), (29, 15, "north"), (9, 18, "south"), (20, 18, "south"), (26, 18, "south"), (30, 18, "south")):
    d.door(x, 1, z, side, "spruce", open=x in (18, 30))
d.clear(9, 1, 14, 9, 2, 14), d.clear(9, 1, 19, 9, 2, 19), d.clear(29, 1, 14, 29, 2, 14), d.clear(24, 1, 14, 24, 2, 14), d.clear(18, 1, 14, 18, 2, 14), d.clear(26, 1, 19, 26, 2, 22)
d.set(20, 2, 18, None), d.door(20, 1, 18, "south", "spruce")
for x, side in ((2, "east"), (38, "west")):                    # the service doors in the side walls
    d.box(x, 1, 16, x, 3, 17, "air"), d.door(x, 1, 16, side, "spruce"), d.door(x, 1, 17, side, "spruce", hinge="right"), d.box(x, 3, 16, x, 3, 17, "trim"), d.box(x, 4, 15, x, 4, 18, "trim")
    d.set(1 if x == 2 else 39, 4, 16, LAMP)
# levers, pulleys and weights along the passage
for x in (7, 11, 15, 22, 32):
    d.set(x, 2, 16, "lever[face=wall,facing=south]")
for x in (12, 21, 28):
    d.box(x, 4, 17, x, 7, 17, CHAIN), d.set(x, 3, 17, "polished_deepslate")
d.set(14, 1, 17, "barrel[facing=up]"), d.set(15, 1, 17, "barrel[facing=up]"), d.set(23, 1, 16, "chest[facing=south]"), d.set(36, 1, 17, "barrel[facing=up]"), d.set(37, 1, 17, None)
# control room
d.box(17, 0, 19, 23, 0, 29, lambda x, y, z: "spruce_planks")
d.box(17, 1, 29, 23, 8, 29, "spruce_planks")
d.box(17, LOFT - 1, 19, 23, LOFT - 1, 29, None)
d.box(17, 1, 21, 17, 1, 25, "light_gray_concrete"), d.box(17, 2, 21, 17, 2, 25, lambda x, y, z: "lever[face=floor,facing=west]" if z % 2 else "stone_button[face=floor,facing=west]")
d.box(17, 4, 21, 17, 5, 25, lambda x, y, z: LAMP if (y + z) % 2 else "gray_concrete")
d.set(18, 1, 23, stairs("spruce", "east"))
d.box(17, 1, 27, 17, 2, 28, "barrel[facing=east]")
d.set(19, 1, 27, "spruce_fence"), d.set(19, 2, 27, "spruce_pressure_plate"), d.set(20, 1, 27, stairs("spruce", "east")), d.set(18, 1, 27, None), d.set(19, 1, 26, stairs("spruce", "north")), d.set(19, 3, 27, None)
d.set(17, 1, 19, "cauldron"), d.set(18, 1, 19, "crafting_table"), d.set(17, 1, 20, "furnace[facing=east]"), d.set(17, 2, 20, "flower_pot")
d.set(18, 3, 29, "target"), d.set(21, 4, 24, LAMP), d.box(21, 5, 24, 21, 8, 24, CHAIN)
d.loot(18, 2, 19, "office", "south")
d.flight(23, 1, 28, "north", 9, 1, material="spruce", under="spruce_planks")
for z in range(21, 28):
    d.set(22, 30 - z, z, None)
for z in range(20, 28):
    d.set(22, LOFT + 1, z, "spruce_fence")
d.set(22, LOFT + 1, 28, "spruce_fence"), d.set(22, LOFT + 1, 20, None), d.set(23, LOFT + 1, 28, "spruce_fence") if d.get(23, LOFT, 28) else None
d.door(20, 1, 29, "north", "spruce")

# ------------------------------------------------------------------------------------------------ The face
Z = 30
lips = {}
for x in range(9, 32):                                         # the mouth
    for y in range(1, 11):
        r = math.hypot((x - 20) / 8.2, (y - 2.2) / 6.0)
        if r <= 1:
            d.box(x, y, 30, x, y, 31, "air")
            if d.get(x, y, 29) and not (13 <= x <= 15 or 25 <= x <= 27) and not (x == 20 and y < 3):
                d.set(x, y, 29, "red_terracotta" if (x + y) % 3 else "crimson_planks")
        elif r <= 1.17:
            d.box(x, y, 30, x, y, 32, "red_concrete"), lips.setdefault(x, y)
for x in range(13, 28):                                        # teeth, all sizes, one gone
    top = max((y for y in range(1, 9) if d.get(x, y, 31) == "air"), default=None)
    if top and x % 2 and x != 17:
        d.set(x, top, 31, WHITE)
        if x in (13, 15, 19, 21, 25, 27) and top > 5:
            d.set(x, top - 1, 31, WHITE) if x not in (13, 15, 25, 27) else None
for x in (17, 18, 22, 23):
    d.set(x, 1, 32, WHITE)
d.box(19, 1, 30, 21, 1, 31, "pink_wool"), d.box(19, 0, 30, 21, 0, 32, "pink_wool")   # the tongue: a way in on foot
d.box(19, 1, 30, 21, 1, 31, None), d.clear(20, 1, 30, 20, 2, 32)
d.set(20, 6, 30, CHAIN), d.set(20, 5, 30, "pink_concrete")
for s in (-1, 1):                                              # the hinges of the jaw, on chains from the loft
    hx = 20 + s * 10
    for x in range(hx - 2, hx + 3):
        for y in range(2, 7):
            r = math.hypot(x - hx, y - 4)
            if r <= 2.3:
                d.set(x, y, 31, YELLOW if r > 1.5 else PINK), d.set(x, y, 32, "waxed_cut_copper") if r < 1.2 else None
    d.box(hx, 7, 31, hx, 11, 31, CHAIN)
for s in (-1, 1):                                              # eyes that bulge under heavy lids
    ex, ey = 20 + s * 5, 15
    for x in range(ex - 4, ex + 5):
        for y in range(ey - 4, ey + 5):
            for z in range(29, 34):
                r = math.sqrt((x - ex) ** 2 + (y - ey) ** 2 + ((z - 29.5) * 1.15) ** 2)
                if r <= 3.7 and (z > 30 or z == 30):
                    flat = math.hypot(x - ex + s * 1, y - ey + 0.5)
                    lid = y - ey > 1 + (x - ex) * s * 0.45
                    d.set(x, y, z, PURPLE if lid else "black_concrete" if math.hypot((x - ex + s) / 1.3, (y - ey + 0.5) / 2.0) < 1 else YELLOW if flat < 2.7 else WHITE)
    px = ex - s
    for y in (14, 15):
        d.box(px, y, 29, px, y, 33, "air")
    for i in range(8):                                         # brows
        d.set(ex - s * 4 + s * i, 18 + (i + 1) // 3, 32, "dark_oak_planks"), d.set(ex - s * 4 + s * i, 18 + (i + 1) // 3, 31, "dark_oak_planks")
for y, half in ((12, 1), (11, 2), (10, 2)):                    # a nose with nostrils
    d.box(20 - half, y, 31, 20 + half, y, 32 if y < 12 else 31, "accent")
d.set(19, 10, 32, NIGHT), d.set(21, 10, 32, NIGHT), d.set(20, 13, 31, "accent"), d.box(19, 10, 33, 21, 10, 33, None)
for x, y in ((14, 11), (26, 11), (13, 10), (27, 10)):
    d.set(x, y, 31, "pink_wool")
d.box(18, 20, 30, 22, 21, 30, "wall")
for x, y in ((20, 22), (19, 20), (20, 20), (21, 20)):
    d.set(x, y, 31, LAMP)

# horns: two crooked turrets
for cx, lean, top in ((5, -1, 8), (35, 1, 9)):
    for y in range(LOFT, 17):
        d.walls(cx - 2, y, 24, cx + 2, y, 28, "accent" if y in (LOFT, 13, 16) else "wall")
        d.box(cx - 1, y, 25, cx + 1, y, 27, "air" if y > LOFT else "floor")
    d.box(cx - 2, 16, 24, cx + 2, 16, 28, "wood")
    for x, z in ((cx, 28), (cx, 24), (cx + 2 * lean, 26)):
        d.box(x, 14, z, x, 15, z, "glass_pane")
        sx, sz = (x - cx) // 2, (z - 26) // 2
        for k in (-1, 1):
            at = (x + sx + (k if sz else 0), z + sz + (k if sx else 0))
            d.box(at[0], 14, at[1], at[0], 15, at[1], f"spruce_trapdoor[facing={'south' if sz > 0 else 'north' if sz < 0 else 'east' if sx > 0 else 'west'},open=true,half=bottom]") if 0 <= at[0] <= 40 else None
    for h in range(0, 9):
        r = 3.4 * (1 - h / 9) ** 0.8
        ox = round(lean * (h / 4) ** 1.3)
        for x, z, rr, _ in polar(cx + min(1, abs(ox)) * lean + (ox - lean * min(1, abs(ox))), 26, max(r, 0.4)):
            if 0 <= x <= 40:
                d.set(x, 16 + h, z, "roof" if h % 3 else PURPLE)
d.box(3, 13, 25, 3, 13, 27, "wall")
# the western one can be reached: low door, ladder, nest
d.box(9, 10, 26, 9, 11, 26, "air"), d.box(8, 10, 25, 8, 11, 27, None), d.box(7, 10, 26, 7, 11, 26, "air")
d.box(8, 10, 27, 8, 11, 27, "spruce_planks")
d.box(31, 10, 19, 31, 11, 19, "air")                           # low lofts under the shoulders, for what was not needed that year
for m, z in ((8, 8), (8, 12), (32, 9), (32, 14)):
    d.set(m + (-1 if m == 8 else 1), 10, z, "barrel[facing=up]"), d.set(m + (-1 if m == 8 else 1), 10, z + 1, ["white_wool", "orange_wool", "purple_wool"][z % 3])
d.loot(8, 10, 5, "home", "south"), d.set(32, 10, 5, "carved_pumpkin[facing=south]"), d.set(33, 10, 5, "white_wool"), d.set(33, 10, 6, "skeleton_skull[rotation=3]")
d.box(4, 13, 25, 6, 13, 27, "floor"), d.box(4, 10, 27, 4, 13, 27, "ladder[facing=north]")
d.loot(6, 14, 25, "treasure", "south"), d.set(6, 14, 27, "red_wool"), d.set(5, 14, 27, "purple_wool"), d.set(4, 14, 25, "candle[candles=2]")

# ------------------------------------------------------------------------------------------------ In the loft
for x1, z1, x2, z2 in ((17, 10, 18, 12), (22, 9, 24, 10), (10, 20, 11, 22), (10, 9, 11, 10), (29, 7, 30, 8), (30, 23, 30, 24)):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, LOFT, z, GRATE)
d.box(30, 5, 23, 31, 8, 24, None), d.box(30, 5, 23, 31, 8, 24, lambda x, y, z: GRATE if y == 5 else "air")
for z in range(7, 29, 6):                                      # tie beams, with lamps under them
    d.box(11, 14, z, 29, 14, z, log("stripped_dark_oak_log", "x"))
    for x in (15, 25):
        d.set(x, 13, z, LAMP)
d.box(13, 10, 5, 22, 10, 5, "spruce_planks"), d.set(14, 11, 5, "red_wool"), d.set(16, 11, 5, "skeleton_skull[rotation=2]"), d.set(17, 11, 5, "wither_skeleton_skull[rotation=14]"), d.set(19, 11, 5, "carved_pumpkin[facing=south]"), d.set(21, 11, 5, "flower_pot"), d.set(13, 11, 5, "stonecutter[facing=south]")
d.set(15, 10, 7, stairs("spruce", "south")), d.set(18, 10, 7, stairs("spruce", "south"))
d.box(19, 12, 4, 21, 13, 4, "glass_pane"), d.box(18, 11, 4, 22, 11, 4, "trim"), d.box(18, 14, 4, 22, 14, 4, "trim"), d.box(20, 17, 4, 20, 19, 4, "glass_pane")
d.loot(24, 10, 5, "warehouse", "south"), d.set(25, 10, 5, "loom[facing=south]"), d.set(26, 10, 5, "red_wool"), d.set(26, 11, 5, "white_wool"), d.set(27, 10, 5, "purple_wool")
# a giant green hand, half painted, on trestles; its fingers wait beside it
d.box(26, 10, 12, 28, 10, 12, "spruce_fence"), d.box(26, 11, 11, 28, 11, 14, "lime_terracotta"), d.box(26, 12, 11, 28, 12, 13, "green_terracotta")
d.box(26, 10, 14, 28, 10, 14, "spruce_fence")
for x, z2 in ((26, 17), (27, 18)):
    d.box(x, 11, 15, x, 11, z2, "lime_terracotta"), d.set(x, 10, z2, "spruce_fence"), d.set(x, 12, z2, WHITE)
d.box(29, 11, 12, 29, 11, 12, "lime_terracotta"), d.box(28, 10, 16, 28, 10, 18, "white_wool")
d.set(25, 10, 15, "cauldron"), d.set(25, 10, 13, "barrel[facing=up]"), d.set(25, 11, 13, "flower_pot")
# spare carts' wheels, an old dragon's head under a sheet, costumes
d.box(11, 10, 14, 13, 11, 17, "white_wool"), d.box(11, 12, 15, 13, 12, 17, "white_wool"), d.box(12, 10, 12, 13, 10, 13, "red_concrete"), d.set(12, 11, 13, YELLOW), d.set(13, 11, 13, "white_wool"), d.set(12, 11, 12, "red_concrete")
d.set(30, 10, 20, "wood_fence"), d.set(30, 11, 20, "white_wool"), d.set(30, 12, 20, "carved_pumpkin[facing=west]")
d.set(30, 10, 22, "wood_fence"), d.set(30, 11, 22, "black_wool"), d.set(30, 12, 22, "wither_skeleton_skull[rotation=4]")
d.set(30, 10, 25, "loom[facing=west]"), d.set(30, 10, 26, "barrel[facing=up]")
# the gallery behind the eyes, with the rods that turned them
d.box(11, 12, 27, 29, 12, 29, "spruce_planks"), d.box(13, 12, 27, 27, 12, 27, log("stripped_dark_oak_log", "x"))
for x in range(11, 30):
    d.set(x, 13, 27, "spruce_fence") if x != 18 and x != 12 else None
d.box(18, 10, 26, 18, 12, 26, "ladder[facing=north]"), d.box(18, 10, 27, 18, 11, 27, "spruce_planks"), d.set(18, 13, 26, None)
for x in (11, 29):
    d.box(x, 10, 27, x, 11, 27, "dark_oak_fence")
for s in (-1, 1):
    px = 20 + s * 4
    d.set(px, 14, 29, "air"), d.set(px + s * 2, 13, 28, "waxed_copper_block"), d.box(px + s * 2, 14, 28, px + s * 2, 15, 28, "iron_bars"), d.set(px + s * 2, 13, 29, "waxed_cut_copper")
d.set(20, 13, 28, stairs("spruce", "north")), d.set(20, 13, 29, "barrel[facing=up]"), d.set(20, 14, 29, "red_candle")
d.box(20, 13, 27, 20, 13, 27, "spruce_fence")

# ------------------------------------------------------------------------------------------------ Lay the track
for (x, y, z), rail in RAILS.items():
    bed = "redstone_block" if "powered=true" in rail else None
    if 5 <= z <= 14 and x <= 12:                               # banks of earth in the forest, trestles elsewhere
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for h in range(1, y):
                    if (x + a, h, z + b) not in RAILS and 3 <= x + a <= 12 and (d.get(x + a, h, z + b) is None or not a and not b) and (h < y - 1 or not a and not b):
                        d.set(x + a, h, z + b, "rooted_dirt" if h < y - 1 and (a or b) is False else "moss_block" if (x + h + z) % 3 else "coarse_dirt")
    elif 27 < x and y > 1 and z < 15:
        for h in range(1, y):
            d.set(x, h, z, "white_concrete" if h == y - 1 else "birch_fence")
    elif z >= 29:
        d.box(x, 1, z, x, y - 1, z, "foundation") if y > 1 else None
    if bed:
        d.set(x, y - 1, z, bed)
    elif d.get(x, y - 1, z) is None or "trapdoor" in d.get(x, y - 1, z):
        d.set(x, y - 1, z, "spruce_planks")
for (x, y, z), rail in RAILS.items():
    for up in range(0, 3):
        if (x, y + up, z) not in RAILS and d.get(x, y + up, z) is not None:
            d.blocks.pop((x, y + up, z))
    d.set(x, y, z, rail)
for (x, y, z), rail in RAILS.items():                          # no lamp may sit next to a redstone block, or it would burn
    if "powered=true" in rail:
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            if d.get(x + a, y - 1 + b, z + c) == LAMP:
                d.set(x + a, y - 1 + b, z + c, NIGHT)

# ------------------------------------------------------------------------------------------------ The platform
for x in range(13, 28):
    for z in (34, 35, 36):
        d.set(x, 1, z, "wood" if z != 36 else log("wood_beam", "x"))
    d.set(x, 1, 37, stairs("trim", "north")) if 15 <= x <= 25 else None
for x in (13, 14, 26, 27):
    d.set(x, 2, 36, "wood_fence")
for z in (34, 35):
    d.set(13, 2, z, "wood_fence"), d.set(27, 2, z, "wood_fence")
d.set(20, 2, 34, YELLOW), d.set(20, 3, 34, "stone_button[face=floor,facing=north]")   # the block that frees the brakes
d.set(21, 2, 34, None), d.set(21, 1, 34, "wood")
for x in range(21, 27):                                        # beside the higher track, towards the mouth
    d.set(x, 1, 32, "foundation") if d.get(x, 1, 32) is None else None
    d.set(x, 2, 32, "wood_fence") if d.get(x, 2, 32) is None and x > 21 and x != 26 else None
for x in (13, 27):                                             # lamps on posts, each with a small ghost
    d.box(x, 2, 36, x, 5, 36, log("wood_beam")), d.set(x, 6, 36, LAMP), d.set(x, 7, 36, "white_wool"), d.set(x, 8, 36, "skeleton_skull[rotation=0]")
d.box(16, 2, 36, 17, 2, 36, None)
for x, c in ((8, PURPLE), (32, PURPLE)):                       # ticket booth shaped like a coffin, and its twin with a crank organ
    d.walls(x - 1, 1, 34, x + 1, 4, 36, "dark_oak_planks"), d.set(x, 2, 36, slab("dark_oak", top=True)), d.set(x, 3, 36, BARS if x == 8 else "air"), d.box(x - 1, 5, 34, x + 1, 5, 36, c), d.set(x, 6, 35, "skeleton_skull[rotation=0]"), d.door(x, 1, 34, "south", "spruce"), d.set(x, 4, 37, LAMP), d.set(x, 1, 35, None)
d.set(32, 2, 35, None)
for x in range(6, 13):
    if x not in (7, 8, 9):
        d.set(x, 1, 39, "wood_fence")
bench(d, 29, 38, "north")
lamp_post(d, 4, 39), lamp_post(d, 36, 39)
# behind the house: what was thrown out
d.box(6, 1, 1, 8, 1, 2, "purple_wool"), d.set(7, 2, 1, "purple_wool"), d.set(9, 1, 1, "purple_wool"), d.set(5, 1, 2, WHITE)
d.box(28, 1, 2, 31, 1, 2, "dark_oak_planks"), d.box(28, 2, 2, 30, 2, 2, slab("dark_oak")), d.set(33, 1, 1, "barrel[facing=up]"), d.set(34, 1, 2, "composter"), d.set(15, 1, 1, "cauldron"), d.set(18, 1, 1, "hay_block[axis=x]")
d.box(22, 1, 3, 23, 3, 3, "trim")
# false windows at the back and on the sides: shutters that never opened
for x in (7, 14, 26, 33):
    d.box(x, 4, 4, x + 1, 6, 4, NIGHT), d.box(x - 1, 4, 3, x - 1, 6, 3, "spruce_trapdoor[facing=north,half=bottom,open=true]"), d.box(x + 2, 4, 3, x + 2, 6, 3, "spruce_trapdoor[facing=north,half=bottom,open=true]"), d.box(x, 3, 3, x + 1, 3, 3, slab("trim", top=True)), d.box(x, 7, 3, x + 1, 7, 3, slab("trim"))
for x, out, side in ((2, 1, "west"), (38, 39, "east")):
    for z in (6, 12, 24, 27):
        d.box(x, 4, z, x, 6, z + 1, NIGHT), d.box(out, 3, z, out, 3, z + 1, slab("trim", top=True)), d.box(out, 7, z, out, 7, z + 1, slab("trim"))
        d.box(out, 4, z - 1, out, 6, z - 1, f"spruce_trapdoor[facing={side},half=bottom,open=true]") if d.get(out, 4, z - 1) is None else None
        d.box(out, 4, z + 2, out, 6, z + 2, f"spruce_trapdoor[facing={side},half=bottom,open=true]") if d.get(out, 4, z + 2) is None else None
d.box(26, 17, 8, 27, 23, 9, "accent"), d.box(25, 24, 7, 28, 24, 10, slab("trim")), d.box(26, 24, 8, 27, 24, 9, "air")

# nothing may have been drawn over the track since
for at, rail in RAILS.items():
    assert d.get(*at) == rail, (at, d.get(*at))
    assert d.get(at[0], at[1] + 1, at[2]) in (None, "air") or (at[0], at[1] + 1, at[2]) in RAILS, (at, d.get(at[0], at[1] + 1, at[2]))
    below = d.get(at[0], at[1] - 1, at[2])
    assert below and ("redstone_block" in below) == ("powered=true" in rail), (at, below)
pushing = [i for i, at in enumerate(track) if "powered=true" in RAILS[at]]
print(f"Track: {len(track)} rails, {len(pushing)} of them push, at most {max((b - a) % len(track) for a, b in zip(pushing, pushing[1:] + pushing[:1]))} apart; closed and joined")

d.mark(20, 2, 33, "rail", "west", 0)
d.save()
