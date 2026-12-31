import math
from greathouse import *

# What it is like up there, as far as anybody knows. Under the great arch hangs a sky, with the sun and the moon in it at the same time, and before it
# stands a house of the kind people are said to live in.
S = 23
d = Design("surface_museum", "Surface museum", type="great", size=S, world="hidden")
C = 11
SKY = 11                                            # the painted wall
RX, RY = 11.45, 23.4


def loaf(x, y, grow=0.0):
    return math.hypot((x - C) / (RX + grow), (y - 0.5) / (RY + grow))


# ---- A vault like a loaf, its ribs outside, and the arch in front
d.box(0, 0, 0, 22, 0, 22, "paving")
for x in range(S):
    for y in range(1, 26):
        r = loaf(x, y)
        for z in range(0, 20):
            if r <= 1 and z <= 16:
                rib = z % 4 == 0
                if r <= 0.965 or rib or y < 3:
                    d.set(x, y, z, "foundation" if y < 3 else "trim" if rib and r > 0.93 else "roof" if r > 0.9 and y > 8 else "wall")
            if z >= 17 and r <= 1.02:
                angle = math.atan2(y - 0.5, (x - C) * 2) / math.pi * 23
                d.set(x, y, z, "foundation" if y < 2 else "trim" if int(angle) % 2 else "accent")
        if 0.83 < r <= 0.9 and y > 2:
            d.set(x, y, 19, "roof")
        for z in range(0, 9):                       # rock on both sides of it
            if r > 1 and y < 22 and z < 7 - 0.12 * y + 2 * noise(x // 3, y // 3, 1):
                d.set(x, y, z, "cobbles")

# The stage: a hollow with a sky at the back
IN = 0.83
for x in range(S):
    for y in range(1, 26):
        r = loaf(x, y)
        hill = 3.4 + 1.6 * math.sin(x * 0.55 + 1) + 0.8 * math.sin(x * 1.3)
        paint = "lime_terracotta" if y < hill - 1 else "lime_concrete" if y < hill else "light_blue_wool" if y > 12 + noise(x, y, 0) * 4 or noise(x, y, 2) < 0.7 else "white_wool" if y < 9 else "light_blue_wool"
        if r <= IN:
            for z in range(SKY + 1, 20):
                d.set(x, y, z, "air")
            d.set(x, y, SKY, paint)
        elif max(loaf(x + (1 if x > C else -1), y), loaf(x, y + 1), loaf(x + (1 if x > C else -1), y + 1)) <= 1:
            for z in range(SKY, 17):
                d.set(x, y, z, paint)
# Lamps inside the edge of the arch, as in a theatre
for x in range(S):
    for y in range(3, 24):
        if IN < loaf(x, y) <= IN + 0.055 and (x + y) % 3 == 0 and x != C:
            d.set(x, y, 17, BULB)
# The sun is square, the moon does not wait for the night, and birds fly on their backs
for a in range(-2, 3):
    for b in range(-2, 3):
        if abs(a) <= 1 and abs(b) <= 1:
            d.set(6 + a, 16 + b, SKY, "yellow_concrete")
        elif a * b == 0 or abs(a * b) == 4:
            d.set(6 + a, 16 + b, SKY, "orange_concrete")
for a, b in ((0, 2), (1, 2), (-1, 1), (-1, 0), (0, -1), (1, -1), (0, 1), (0, 0)):
    if (a, b) not in ((0, 1),):
        d.set(15 + a, 16 + b, SKY, "white_concrete")
d.set(15, 17, SKY, "light_blue_wool")
d.set(15, 16, SKY, "light_blue_wool")
d.set(14, 16, SKY, "white_concrete")
d.set(14, 17, SKY, "white_concrete")
for x, y in ((10, 19), (17, 12)):
    d.set(x, y, SKY, "black_concrete")
    d.set(x - 1, y - 1, SKY, "black_concrete")
    d.set(x + 1, y - 1, SKY, "black_concrete")


def cloud(x, y, z, cells, rain=()):
    for a, b, c in cells:
        d.set(x + a, y + b, z + c, "white_wool")
    for a, chain in ((min(p[0] for p in cells) + 1, 1), (max(p[0] for p in cells) - 1, 1)):
        up = y + 1
        while up < 25 and d.get(x + a, up, z) in (None, "air", "white_wool"):
            if d.get(x + a, up, z) != "white_wool":
                d.set(x + a, up, z, "waxed_copper_chain[axis=y]")
            up += 1
    for a, long in rain:
        for i in range(long):
            d.set(x + a, y - 1 - i, z, "light_blue_stained_glass_pane")


cloud(3, 12, 14, [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (1, 1, 0), (2, 1, 0), (1, 0, 1), (2, 0, 1)], rain=((0, 6), (1, 4), (2, 5)))
cloud(13, 18, 14, [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (1, 0, 1), (2, 0, 1), (2, 1, 0)])
for x in (3, 4, 5):
    if x != 4:
        d.set(x, 1, 14, "cauldron")

# ---- The house
H1, H2, FRONT = 6, 16, 17
d.box(H1, 1, 12, H2, 5, FRONT, "accent")
d.box(H1, 6, 12, H2, 6, FRONT, "wood")
d.gable_roof(H1 - 1, 12, H2 + 1, FRONT + 1, 6, ridge="z", material="roof", gable="accent")
for x in range(H1 - 1, H2 + 2):                     # its front gable is flush with the wall
    for y in range(6, 13):
        if y - 6 < 6 - abs(x - C):
            d.set(x, y, 16, "air")
for x in (H1, H2):
    d.box(x, 1, FRONT, x, 5, FRONT, "wood_log[axis=y]")
d.box(H1, 6, FRONT, H2, 6, FRONT, "wood_beam[axis=x]")


def window(x, y, z, wide, curtain):
    d.box(x, y, z, x + wide - 1, y + 1, z, "yellow_stained_glass")
    d.box(x, y - 1, z + 1, x + wide - 1, y - 1, z + 1, slab("trim", top=True))
    for side in (x - 1, x + wide):                  # curtains, which everybody can enjoy from the street
        d.box(side, y, z + 1, side, y + 1, z + 1, curtain)
    d.box(x - 1, y + 2, z + 1, x + wide, y + 2, z + 1, slab("trim"))


for x in range(H1 + 1, H2):
    for y in range(1, 6):
        d.set(x, y, FRONT, "yellow_terracotta")
window(8, 2, FRONT, 1, "red_wool")
window(14, 2, FRONT, 1, "red_wool")
window(10, 8, FRONT, 3, "orange_wool")
d.box(C - 1, 1, FRONT, C + 1, 3, FRONT, "white_terracotta")
d.box(C, 1, FRONT, C, 2, FRONT, "air")
d.door(C, 1, FRONT, "north", open=True)
for x, y in ((C - 1, 1), (C - 1, 2), (C + 1, 2), (C + 1, 1), (C, 3)):    # one can never have too many bells
    d.set(x, y, FRONT + 1, "wood_button[face=wall,facing=south]")
d.set(C, 4, FRONT + 1, "wood_trapdoor[facing=south,half=bottom,open=false]")
# The chimney with its smoke, which has been washed this week
d.box(15, 8, 13, 15, 12, 14, "bricks")
d.box(15, 9, 13, 15, 11, 14, "bricks")
for x, y, z in ((15, 13, 13), (16, 14, 13), (16, 14, 14), (17, 15, 14), (17, 16, 14), (16, 16, 14)):
    d.set(x, y, z, "light_gray_wool" if y < 15 else "white_wool")
d.box(17, 6, 12, 17, 6, 18, "roof_stairs[facing=west,half=bottom]")

# Lawn, fence, and things from the street that have found a use
for x, z in rect(1, 18, 21, 22) - rect(C - 1, 18, C + 1, 22):
    d.set(x, 0, z, "grass")
d.box(C - 1, 0, 17, C + 1, 0, 22, "gray_concrete")
for z in (18, 20, 22):
    d.set(C - 1, 0, z, "white_concrete")
    d.set(C, 0, z, "white_concrete")
    d.set(C + 1, 0, z, "white_concrete")
for x in list(range(1, C - 1)) + list(range(C + 2, 22)):
    d.set(x, 1, 22, "wood_fence")


def umbrella(x, y, z, a="red_wool", b="white_wool"):
    """Opened, turned over, filled with earth: a splendid pot."""
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, "moss_block")
    d.set(x, y + 2, z, "flowering_azalea")
    i = 0
    for p, q in ((-1, 0), (0, -1), (1, 0), (0, 1)):
        d.set(x + p, y + 1, z + q, "moss_block")
        d.set(x + p, y + 2, z + q, ["poppy", "torchflower", "dandelion", "orange_tulip"][i])
        d.set(x + 2 * p, y + 2, z + 2 * q, a)
        i += 1
    for p in (-1, 1):
        for q in (-1, 1):
            d.set(x + p, y + 1, z + q, b)
            d.set(x + p, y + 2, z + q, "fern")
            d.set(x + 2 * p, y + 2, z + q, b) if False else None


umbrella(4, 1, 20)
d.set(16, 1, 20, "red_concrete")                    # a letter box, let to bees
d.set(16, 2, 20, "beehive[facing=south,honey_level=3]")
d.set(16, 3, 20, slab("red_nether_brick"))
d.set(18, 1, 21, "torchflower")
d.set(19, 1, 20, "azalea")
d.set(14, 1, 21, "poppy")
d.set(18, 1, 19, "orange_tulip")
d.set(8, 1, 21, "short_grass")
d.set(8, 1, 19, "wood_trapdoor[facing=south,half=bottom,open=true]") if False else None
d.set(20, 1, 18, "decorated_pot")

# ---- Inside the house: a living room, rebuilt with great care
living = rect(7, 13, 15, 16)
room(d, living, 0, 4, floor=lambda x, y, z: "gray_carpet" if False else "floor" if abs(x - C) > 1 else "paving_2", lining="yellow_terracotta")
open_(d, C - 1, 1, 9, C + 1, 3, 12)
d.box(C - 1, 0, 9, C + 1, 0, 12, "paving_2")
for z in (13, 14, 15, 16):
    d.set(9, 1, z, "wood_fence") if z != 16 else None
    d.set(13, 1, z, "wood_fence") if z != 16 else None
d.set(8, 1, 13, "black_concrete")                   # the box everybody is said to look into, and the sofa
d.set(7, 1, 14, "black_concrete")
d.set(7, 2, 14, "light_blue_stained_glass")
d.set(7, 1, 15, "black_concrete")
d.set(7, 2, 15, "light_blue_stained_glass")
d.set(8, 1, 13, "potted_fern")
d.set(8, 1, 15, "red_carpet")
for z in (13, 14, 15):
    d.set(14, 1, z, "red_nether_brick_stairs[facing=west,half=bottom]")
d.set(15, 1, 16, "wood_fence")
d.set(15, 2, 16, "white_carpet")
d.set(15, 4, 13, "decorated_pot") if False else None
d.set(15, 2, 14, "yellow_carpet") if False else None
d.set(15, 4, 14, "wood_fence")                      # a standing lamp, hung up where lamps belong
d.set(15, 3, 14, "ochre_froglight[axis=y]")
d.set(7, 4, 16, "bookshelf")
d.set(7, 3, 13, "red_wall_banner[facing=east]") if False else None
d.set(C, 4, 14, "lantern[hanging=true]")

# ---- The great hall behind the sky
hall = area(d, lambda x, z: 1 <= z <= 9 and loaf(x, 1) <= 0.86)
top = lambda x, z: max(4, min(17, int(0.5 + RY * 0.8 * math.sqrt(max(0, 1 - ((x - C) / (RX * 0.8)) ** 2)))))
room(d, hall, 0, top, floor=lambda x, y, z: "trim" if abs(x - C) <= 1 else "bamboo_mosaic" if abs(x - C) in (2, 9) or z in (1, 9) else "wood", lining="smooth_sandstone")
open_(d, C - 1, 1, 10, C + 1, 3, 12)
# Galleries on both sides, and a bridge along the back of the sky
UP = 6
gallery = {(x, z) for x, z in hall if abs(x - C) >= 5 or z >= 8}
for x, z in gallery:
    if d.get(x, UP, z) == "air":
        d.set(x, UP, z, "floor")
for x, z in gallery:
    if d.get(x, UP, z) == "floor" and any((x + a, z + b) in hall and (x + a, z + b) not in gallery for a, b in STEP.values()):
        d.set(x, UP + 1, z, "wood_fence")
for x in (C - 5, C + 5):
    for z in (2, 6):
        d.box(x, 1, z, x, 5, z, "trim")
        for side, (a, b) in SIDES.items():
            d.set(x + a, 5, z + b, stairs("trim", opposite(side), top=True))
# The way up, along the east wall
d.flight(18, 1, 7, "north", 6, width=2, material="wood", under="wood")
for z in range(2, 8):
    d.box(18, UP, z, 19, UP, z, "air") if z > 2 else None
d.box(18, UP + 1, 8, 19, UP + 1, 8, "wood_fence")
open_(d, 18, UP + 1, 1, 19, UP + 3, 7)

# A shrine: the light that everybody up there obeys
for x in range(C - 2, C + 3):
    for y in range(2, 13):
        far = math.hypot(x - C, max(0, y - 9))
        if far <= 2.4:
            d.set(x, y, 0, "gray_terracotta" if far < 1.9 else "waxed_cut_copper")
d.box(C - 2, 1, 1, C + 2, 1, 2, "trim")
d.box(C - 1, 1, 3, C + 1, 1, 3, stairs("trim", "north"))
d.box(C, 2, 1, C, 4, 1, "polished_blackstone_wall")
d.box(C - 1, 5, 1, C + 1, 11, 1, "black_concrete")
for y, light, glass in ((10, "shroomlight", "red_stained_glass"), (8, "ochre_froglight[axis=y]", None), (6, "verdant_froglight[axis=y]", None)):
    d.set(C, y, 1, light)
    if glass:
        d.set(C, y, 2, glass)
    d.set(C, y + 1, 2, slab("polished_blackstone") if not (glass is None and y == 8) else slab("polished_blackstone"))
for x, c in ((C - 2, "red"), (C - 1, "yellow"), (C + 1, "yellow"), (C + 2, "lime")):
    d.set(x, 2, 2, f"{c}_candle[candles=3,lit=true]")
d.set(C, 2, 2, "decorated_pot")
for x, z in ((C - 1, 6), (C + 1, 6), (C, 7)):       # they wait here until it changes
    d.set(x, 1, z, {C - 1: "red_carpet", C: "yellow_carpet", C + 1: "green_carpet"}[x])

# A tree of light, under glass, because it may still grow
LX, LZ = 14, 5
for x in range(LX - 1, LX + 2):
    for z in range(LZ - 1, LZ + 2):
        d.set(x, 0, z, "trim")
        if (x, z) != (LX, LZ):
            for y in range(1, 5):
                d.set(x, y, z, "glass_pane" if y < 5 else None)
d.set(LX, 0, LZ, "moss_block")
d.box(LX, 1, LZ, LX, 4, LZ, "polished_blackstone_wall")
d.set(LX, 4, LZ, "ochre_froglight[axis=y]")
d.set(LX, 5, LZ, "polished_blackstone_slab[type=bottom]") if d.get(LX, 5, LZ) == "air" else None

# On a cushion: nobody knows, but it was warm when it was found
d.set(7, 1, 8, "trim")
d.set(7, 2, 8, "red_wool")
d.set(7, 3, 8, slab("smooth_stone"))
d.set(6, 3, 8, "lever[face=wall,facing=west]")
d.set(8, 1, 8, "wood_fence")

# A painting, they think
for i, row in enumerate(("..ggw", ".rggw", "rrrrr", "rrrhr", ".rrrr")):
    for j, c in enumerate(row):
        block = {"g": "light_gray_stained_glass", "r": "red_concrete", "w": "red_concrete", "h": "black_concrete", ".": "white_wool"}[c]
        x, y, z = 1, 12 - i, 3 + j
        for px in (3, 2, 1, 0):
            if d.get(px, y, z) not in (None, "air"):
                d.set(px, y, z, block)
                break

# ---- Upstairs: the attic, a room where it rains, and a room where it is night
attic = area(d, lambda x, z: abs(x - C) <= 4 and 13 <= z <= 16)
for x, z in attic:
    for y in range(7, 12):
        if y - 6 < 6 - abs(x - C) and d.get(x, y, z) not in ("bricks",):
            d.set(x, y, z, "air")
    d.set(x, 6, z, "floor")
open_(d, C, 7, 10, C, 8, 13)
d.box(C, 6, 10, C, 6, 12, "floor")
d.bed(8, 7, 14, "north", "yellow")
d.set(9, 7, 13, "white_carpet")
d.set(13, 7, 14, "wood_fence")
d.set(13, 8, 14, "orange_candle[candles=1,lit=true]")
d.set(14, 7, 15, "wood_shelf[facing=west]")
d.loot(13, 7, 13, "home", "west")

# A hatch to the ridge, where one of the keepers likes to sit under the painted sky with a cup of something
for y in range(7, 10):
    d.set(13, y, 16, "ladder[facing=north]")
d.set(13, 10, 16, "wood_trapdoor[facing=north,half=bottom,open=true]")
d.set(C, 11, 13, "roof")
d.set(C, 12, 13, "light_blue_carpet")
d.set(C, 11, 14, "roof")
d.set(C, 12, 14, "flower_pot")

# A throne from the house of some king. They found several thousand of them
d.box(2, 7, 1, 4, 7, 2, "red_carpet")
d.set(3, 7, 1, "polished_diorite_stairs[facing=north,half=bottom]")
d.set(3, 7, 2, "cauldron")
d.set(2, 7, 1, "red_candle[candles=2,lit=true]")
d.set(4, 7, 1, "red_candle[candles=2,lit=true]")
d.set(3, 7, 4, "red_carpet")
d.set(3, 7, 3, "red_carpet")
for x in (2, 4):
    d.set(x, 7, 4, "wood_fence")

# ---- Below: what it feels like
LOW = -7
for i in range(7):                                  # stairs down along the west wall
    for x in (2, 3):
        d.box(x, -i + 1, 1 + i, x, min(5, -i + 4), 1 + i, "air")
        d.set(x, -i, 1 + i, stairs("wood", "north"))
        d.set(x, -i - 1, 1 + i, "wood")
d.box(4, 1, 2, 4, 1, 7, "wood_fence")
d.box(2, 1, 8, 3, 1, 8, "wood_fence")
lobby = rounded(2, 8, 13, 10)
room(d, lobby, LOW, 4, floor="floor", lining="smooth_sandstone", ceiling="wood")
for x in (2, 3):
    for y in (-3, -2):
        d.set(x, y, 8, "air")
lamp(d, 8, -4, 9, 0)

wet = oval(5, 14.4, 3.4, 3.0)
room(d, wet, LOW, 4, floor="mossy_cobblestone", lining="tuff", ceiling="tuff")
open_(d, 5, LOW + 1, 11, 6, LOW + 2, 11)
d.box(5, LOW, 11, 6, LOW, 11, "wood")
for x, z in wet:                                    # it really rains in here
    if (x * 2 + z) % 3 == 0:
        d.set(x, -1, z, "water")
        d.set(x, -3, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")
    if noise(x, 0, z, 7) < 0.25:
        d.set(x, LOW, z, "moss_block")
for x, z in ((3, 13), (7, 15), (4, 16)):
    d.set(x, LOW + 1, z, "water_cauldron[level=%d]" % (1 + x % 3))
d.set(5, LOW + 1, 15, "wood_fence")                 # one umbrella that somebody holds the right way up
d.set(5, LOW + 2, 15, "wood_fence")
for x in (4, 5, 6):
    for z in (14, 15, 16):
        d.set(x, LOW + 3, z, "yellow_carpet" if False else slab("bamboo_mosaic") if (x, z) == (5, 15) else "air")
        d.set(x, LOW + 4, z, "yellow_wool" if (x + z) % 2 == 0 else "orange_wool")
seat(d, 6, LOW + 1, 15, "north")
d.set(5, LOW + 3, 15, "wood_fence")

night = oval(15, 14.6, 4.6, 4.2)
high = vault(15, 14.6, 4.6, 4.2, 3, 5.3)
room(d, night, LOW, lambda x, z: min(5, int(high(x, z))), floor="moss_block", lining="black_concrete", ceiling="black_concrete")
open_(d, 13, LOW + 1, 10, 13, LOW + 2, 11)
d.set(13, LOW, 10, "black_concrete")
d.set(13, LOW, 11, "black_concrete")
for x, z in night:
    y = LOW + min(5, int(high(x, z)))
    n = noise(x, 3, z, 11)
    if n < 0.3 and d.get(x, y, z) == "air":
        d.set(x, y, z, "glow_lichen[up=true]")      # stars
    if d.get(x, LOW + 1, z) == "air" and n > 0.6:
        d.set(x, LOW + 1, z, "short_grass" if n < 0.85 else "fern")
d.set(17, LOW + 6, 13, "ochre_froglight[axis=y]")
for x, z in ((14, 15), (16, 16), (15, 16)):
    d.set(x, LOW + 1, z, "brown_carpet" if x != 15 else "orange_carpet")
# At the back of the night one can go on
for z in (18, 19):
    d.box(17, LOW + 1, z, 17, LOW + 2, z, "air")
    d.set(17, LOW, z, "black_concrete")
    d.set(17, LOW + 3, z, "black_concrete")
    for x in (16, 18):
        d.box(x, LOW + 1, z, x, LOW + 2, z, "black_concrete")
room(d, rect(15, 20, 19, 21), LOW, 3, floor="wood", lining="brown_wool", ceiling="wood")
d.set(17, LOW + 1, 21, "grass_block")               # a piece of the real thing
d.set(17, LOW + 2, 21, "dandelion")
d.set(16, LOW + 1, 21, "glass")
d.set(18, LOW + 1, 21, "glass")
d.set(17, LOW + 4, 21, "shroomlight")
d.loot(15, LOW + 1, 21, "vault", "east")
d.set(19, LOW + 1, 20, stairs("wood", "east"))

# The room of whoever puts all this together again, under the eastern gallery
d.set(20, 1, 9, "crafting_table") if (20, 9) in hall else None
d.loot(17, 1, 1, "records", "south")
d.loot(12, 1, 9, "workshop", "north") if d.get(12, 1, 9) == "air" else None
for x, z in ((5, 9), (17, 9)):
    d.set(x, 4, z, BULB) if d.get(x, 4, 10) else None
for y in (3, 9):
    for z in (3, 7):
        for x, step in ((0, 1), (22, -1)):
            while d.get(x + step, y, z) not in (None, "air", "red_concrete", "white_wool", "light_gray_stained_glass", "wood"):
                x += step
            if d.get(x, y, z) in ("wall", "smooth_sandstone"):
                d.set(x, y, z, BULB)
# Tyres are for sitting in, and keys are jewels
d.set(9, 1, 9, "wood")
d.set(8, 1, 1, "wood")
d.set(8, 2, 1, "bell[attachment=floor,facing=south]")
for y, x in ((9, 7), (9, 9), (9, 13), (9, 15), (8, 8), (8, 14)):
    d.set(x, y, 9, "tripwire_hook[facing=north]")
overgrow(d, 6, 23, 10, 5)
garden(d, set(), 0)
d.save()
