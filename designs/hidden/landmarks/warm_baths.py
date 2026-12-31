import math
from greathouse import *

# Water comes out of a garden on the roof and falls from bowl to bowl down to the street. Behind it are the hot hall under its pierced dome, a cold
# hole in the dark, and a bottle-shaped chimney over the boilers.
S = 25
d = Design("warm_baths", "Bath house", type="great", size=S, world="hidden")
HX, HZ = 12, 6                      # the hot hall
BX, BZ = 19.5, 13.5                 # the chimney
FALL, OVER = "water[level=8]", "water[level=1]"

# ---- The mass
d.box(0, 0, 0, 24, 0, 24, "paving")
d.box(0, 1, 0, 24, 6, 17, "wall")
d.box(0, 1, 17, 15, 1, 17, "foundation")
for x in range(S):
    for z in range(0, 11):
        for y in range(7, 27):
            if z < 6.5 - 0.3 * (y - 7) + 2 * noise(x // 3, y // 3, 1) + (abs(x - 12) / 12) ** 3 * 3:
                d.set(x, y, z, "cobbles")
d.box(0, 6, 7, 24, 6, 17, "flat_roof")


def dome(cx, cz, r, base, tall, holes, shell="roof", inner=True):
    for x in range(S):
        for z in range(S):
            for y in range(base, base + tall + 2):
                far = math.hypot(x - cx, z - cz)
                out = (far / (r + 0.35)) ** 2 + ((y - base) / (tall + 0.35)) ** 2
                inn = (far / (r - 0.75)) ** 2 + ((y - base) / (tall - 0.75)) ** 2
                if out <= 1:
                    hole = holes and inn > 1 and far > 1.5 and y > base and (y - base) % 2 == 1 and round(math.degrees(math.atan2(z - cz, x - cx)) / 6) % 5 == (y - base) // 2 % 5 and True
                    d.set(x, y, z, "air" if inn <= 1 else ("orange_stained_glass" if noise(x, y, z) < 0.5 else "yellow_stained_glass") if hole else "trim" if y == base else shell)


# ---- The chimney: a bottle with a wide belly
def belly(y):
    points = [(1, 4.9), (4, 5.1), (8, 4.7), (12, 3.6), (16, 2.6), (20, 2.15), (24, 2.1), (26, 2.5), (28, 3.0)]
    for (a, p), (b, q) in zip(points, points[1:]):
        if a <= y <= b:
            t = (y - a) / (b - a)
            return p + (q - p) * t * t * (3 - 2 * t)


for y in range(1, 29):
    r = belly(y)
    for x in range(S):
        for z in range(S):
            far = math.hypot(x - BX, z - BZ)
            if far <= r:
                hollow = far <= r - 1.25 and y > 6
                d.set(x, y, z, "air" if hollow else "foundation" if y < 3 else "roof" if y in (9, 15, 21, 27, 28) else "accent" if y in (10, 22) else "wall")
for x in range(S):                  # steam, from fires on a grate far up
    for z in range(S):
        if math.hypot(x - BX, z - BZ) <= belly(24) - 1.25:
            d.set(x, 23, z, "waxed_copper_grate")
            d.set(x, 24, z, "campfire[lit=true,signal_fire=true,facing=north]")
# ---- The hot hall
hot = oval(HX, HZ, 5.6)
room(d, hot, 0, 9, floor=lambda x, y, z: "bricks" if (x + z) % 2 else "terracotta", lining="orange_terracotta")
for x, z in area(d, lambda x, z: 5.7 < math.hypot(x - HX, z - HZ) <= 6.95):
    d.box(x, 7, z, x, 9, z, lambda x, y, z: 'accent' if y == 8 and (x + z) % 2 else 'wall')
dome(HX, HZ, 6.6, 9, 8, True)
for x, z in around(hot):
    if d.get(x, 5, z) == "orange_terracotta":
        d.set(x, 5, z, "resin_bricks")
        d.set(x, 1, z, "terracotta")
        d.set(x, 6, z, "smooth_sandstone")
for x, z in oval(HX, HZ, 1.9):
    pass
d.box(HX, 15, HZ, HX, 17, HZ, "air")
for x, z in rect(HX - 1, HZ - 1, HX + 1, HZ + 1) - {(HX, HZ)}:
    d.set(x, 17, z, "roof")
    d.set(x, 18, z, "trim_wall" if (x - HX) * (z - HZ) else "air")
    d.set(x, 19, z, slab("roof"))
d.set(HX, 19, HZ, "roof")
d.set(HX, 20, HZ, slab("roof"))
pool = oval(HX, HZ, 2.9)
for x, z in pool:
    d.set(x, -2, z, "shroomlight" if (x, z) in {(HX - 1, HZ), (HX + 1, HZ)} else "waxed_cut_copper")
    d.set(x, -1, z, "water")
    d.set(x, 0, z, "water")
    d.set(x, -1, z, "water" if math.hypot(x - HX, z - HZ) < 2.3 else "waxed_cut_copper")
for x, z in around(pool):
    d.set(x, 0, z, "waxed_cut_copper")
    d.set(x, -1, z, "waxed_cut_copper")
for x, z in ((8, 3), (16, 3), (8, 9), (16, 9)):             # steam
    d.set(x, 0, z, "waxed_copper_grate")
    d.set(x, -1, z, "campfire[lit=true,facing=north]")
    d.set(x, -2, z, "bricks")
for x, z, s in ((7, 5, "west"), (7, 9, "west"), (17, 4, "east"), (12, 1, "north"), (11, 1, "north"), (13, 1, "north")):
    d.set(x, 1, z, stairs("sandstone", s))
d.set(9, 1, 2, "water_cauldron[level=3]")
d.set(15, 1, 2, "water_cauldron[level=3]")
d.set(14, 1, 10, "wood_shelf[facing=north]") if d.get(14, 1, 11) else None
d.set(12, 1, 2, "white_carpet")
d.set(9, 1, 6, "white_carpet")
# There was a sign on this wall once
for a in range(-2, 3):
    for b in range(-2, 3):
        far = math.hypot(a, b)
        if 1.5 < far < 2.6 or far == 0:
            d.set(HX + a, 5 + b, 0, "cobbled_deepslate" if noise(a, b, 1) < 0.35 else "tuff")
for x, z in ((8, 1), (16, 1), (17, 9)):
    for y in (4,):
        if d.get(x, y, z) not in (None, "air"):
            d.set(x, y, z, BULB)
d.set(6, 4, 4, BULB)
d.set(18, 4, 8, BULB)

# ---- The hall where one undresses
hall = rect(3, 13, 14, 16)
room(d, hall, 0, 4, floor=lambda x, y, z: "bamboo_mosaic" if 13 < z < 16 and 3 < x < 14 else "wood", lining="smooth_sandstone")
d.box(3, 5, 13, 14, 5, 16, "wood")
open_(d, 11, 1, 11, 13, 3, 12)
d.box(11, 0, 11, 13, 0, 12, "terracotta")
d.box(3, 1, 13, 9, 1, 13, "wood")
for x in range(3, 10):
    d.set(x, 2, 13, ["white_wool", "orange_carpet", "wood_shelf[facing=south]", "white_carpet", "yellow_wool", "wood_shelf[facing=south]", "white_carpet"][x - 3])
    d.set(x, 3, 13, "wood_shelf[facing=south]" if x % 2 else "air")
d.set(4, 3, 13, "white_carpet") if False else None
for x in (6, 7, 8):
    d.set(x, 1, 16, stairs("wood", "south"))
d.set(8, 2, 16, "air")
d.set(9, 1, 16, "wood")
d.set(9, 2, 16, "white_carpet")
d.set(7, 1, 15, "wood_button[face=floor]")
d.set(8, 1, 15, "wood_button[face=floor]")
d.set(14, 1, 13, "wood")
d.set(14, 2, 13, "lantern")
d.life(14, 1, 15, "copper_golem")
d.set(6, 4, 14, BULB)
d.set(12, 4, 15, "lantern[hanging=true]")
d.loot(3, 1, 16, "home", "east")

# ---- The cold hole, in the dark
cold = oval(3, 7, 2.6, 3.2)
room(d, cold, 0, 5, floor="polished_deepslate", lining="polished_deepslate")
open_(d, 5, 1, 7, 6, 2, 7)
d.box(5, 0, 7, 6, 0, 7, "polished_deepslate")
d.box(6, 1, 8, 6, 1, 8, "polished_deepslate")
well = rect(2, 6, 4, 8) - {(4, 8)}
for x, z in around(well) | well:
    for y in range(-7, 0):
        d.set(x, y, z, "water" if (x, z) in well and y > -7 else "polished_deepslate")
for x, z in well:
    d.set(x, 0, z, "water")
d.set(2, -2, 5, "shroomlight")
d.set(1, 1, 5, "snow_block")
d.set(1, 2, 5, "waxed_copper_bars") if False else None
d.set(3, 1, 10, "orange_candle[candles=2,lit=true]")
d.set(4, 1, 5, "white_carpet")
for y in range(0, 3):               # a ladder out of it, for those who lost their nerve
    pass
# Down there the wall has a gap, and behind the gap there is air
room(d, rounded(1, 1, 5, 3), -4, 3, floor="polished_deepslate", lining="smooth_sandstone", ceiling="polished_deepslate")
for z in (3, 4, 5):
    d.box(3, -6, z, 3, -5, z, "water")
    d.set(3, -7, z, "polished_deepslate")
    for x in (2, 4):
        d.box(x, -6, z, x, -5, z, "polished_deepslate")
    if z != 3:
        d.set(3, -4, z, "polished_deepslate")
d.set(3, -4, 3, "water")
d.box(3, -6, 2, 3, -5, 2, "polished_deepslate")
d.loot(5, -3, 2, "vault", "west")
d.set(1, -3, 2, "candle[candles=3,lit=true]")
d.set(2, -3, 1, "orange_carpet")
d.set(3, -3, 1, "brown_wool")

# ---- The room where one is scrubbed and oiled
rub = rounded(19, 1, 23, 8)
room(d, rub, 0, 4, floor="wood", lining="pink_terracotta" if False else "smooth_sandstone")
open_(d, 17, 1, 6, 19, 3, 6)
d.box(17, 0, 6, 19, 0, 6, "terracotta")
for z in (2, 5):
    d.set(21, 1, z, slab("sandstone", top=True))
    d.set(22, 1, z, slab("sandstone", top=True))
    d.set(22, 2, z, "white_carpet")
d.set(21, 2, 2, "orange_carpet")
d.box(23, 1, 3, 23, 1, 4, "wood")
d.set(23, 2, 3, "honey_block")
d.set(23, 2, 4, "potted_torchflower")
d.set(20, 1, 1, "decorated_pot")
d.set(19, 1, 3, "water_cauldron[level=3]")
d.set(23, 3, 6, BULB)
lamp(d, 20, 3, 4, 1)
d.loot(23, 1, 7, "home", "west")

# ---- The boilers, and those who feed them
fire = area(d, lambda x, z: math.hypot(x - BX, z - BZ) <= 3.6)
room(d, fire, 0, 5, floor="bricks", lining="bricks")
for x, z in fire:                                   # the smoke has a way up
    if math.hypot(x - BX, z - BZ) <= belly(7) - 1.3:
        d.set(x, 6, z, "air")
for x, z in area(d, lambda x, z: 4.15 < math.hypot(x - BX, z - BZ) <= 5.1):
    for y in range(3, 6):
        if d.get(x, y, z) == 'bricks' and z > 10:
            d.set(x, y, z, 'wall')
open_(d, 15, 1, 14, 15, 2, 15)
d.box(15, 0, 14, 15, 0, 15, "bricks")
open_(d, 20, 1, 9, 20, 2, 10)
d.box(20, 0, 9, 20, 0, 10, "bricks")
for x in (18, 21):
    d.set(x, 1, 11, "blast_furnace[facing=south,lit=true]") if (x, 11) in fire else None
for x, z in ((19, 13), (20, 13), (19, 14), (20, 14)):
    d.set(x, 1, z, "blast_furnace[facing=%s,lit=true]" % ("north" if z == 13 else "south"))
    d.box(x, 2, z, x, 4, z, "waxed_copper_block" if z == 13 else "waxed_cut_copper")
    d.set(x, 5, z, "waxed_copper_grate")
d.set(19, 6, 13, "campfire[lit=true,facing=north]")
d.set(20, 6, 14, "campfire[lit=true,facing=north]")
d.set(18, 3, 13, "waxed_lightning_rod[facing=west]")
d.set(17, 3, 13, "waxed_lightning_rod[facing=west]")
d.set(21, 3, 14, "waxed_lightning_rod[facing=east]")
d.set(22, 3, 14, "waxed_lightning_rod[facing=east]")
d.box(18, 1, 16, 20, 1, 16, "wood_log[axis=x]")
d.set(19, 2, 16, "wood_log[axis=x]")
d.life(17, 1, 14, "copper_golem")
d.life(21, 1, 12, "copper_golem")
d.loot(22, 1, 15, "workshop", "west")
d.set(20, 1, 11, "stripped_mangrove_log[axis=z]") if False else None
# One can look in at the fire from the street
for y in range(2, 6):
    for x in range(18, 22):
        if math.hypot(x - BX, (y - 2.6) * 1.1) < 1.9 and y < 5:
            for z in range(16, 20):
                if d.get(x, y, z) not in (None, "air") and z > 16:
                    d.set(x, y, z, "orange_stained_glass" if z == 17 else "air")
for x in range(17, 23):
    for y in range(1, 7):
        far = math.hypot(x - BX, (y - 2.6) * 1.1)
        if 1.9 <= far < 2.9:
            z = max(z for z in range(12, 21) if d.get(x, y, z) not in (None, "air"))
            d.set(x, y, z, "trim")

# ---- The roof garden with the tepid pool, looking out over the city
d.box(0, 7, 17, 15, 7, 17, None)
flight_x = 1
d.flight(1, 1, 16, "north", 6, width=2, material="trim", under="wall")
open_(d, 1, 1, 13, 2, 6, 16)
d.flight(1, 1, 16, "north", 6, width=2, material="trim", under="wall")
d.box(3, 1, 13, 3, 5, 15, "smooth_sandstone")
d.box(3, 6, 12, 3, 6, 16, "trim")
tepid = rect(4, 13, 9, 17) - {(4, 13), (9, 13), (4, 17), (9, 17), (4, 16) if False else (4, 17)}
for x, z in tepid:
    d.set(x, 5, z, "waxed_cut_copper" if (x + z) % 4 else "shroomlight" if (x, z) in {(5, 14), (8, 15)} else "waxed_cut_copper")
    d.set(x, 6, z, "water")
for x, z in around(tepid):
    if z < 18:
        d.set(x, 6, z, "trim")
for x in range(5, 9):
    d.set(x, 6, 18, OVER)
    d.set(x, 5, 18, FALL)
# Bowls
def bowl(x1, x2, z1, z2, y, lip1, lip2):
    """A stone bowl with water on layer y that runs over its front between lip1 and lip2."""
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1, z2 + 2):
            corner = x in (x1 - 1, x2 + 1) and z == z2 + 1
            inner = x1 <= x <= x2 and z <= z2
            for up in range(1 if y > 0 else -1, y + 1):
                if corner:
                    d.set(x, up, z, "trim_wall" if up == y and False else "wall" if up < y else "trim")
                elif inner:
                    d.set(x, up, z, "water" if up == y else "wall")
                elif lip1 <= x <= lip2 and z == z2 + 1 and up == y and y > 0:
                    pass
                elif d.get(x, up, z) in (None, "paving") or up == y:
                    d.set(x, up, z, "trim" if up == y else "wall")


bowl(1, 9, 23, 23, 0, 99, 99)
for x in range(1, 10):
    for z in (21, 22, 23):
        d.set(x, -1, z, "wall")
        d.set(x, 0, z, "water")
bowl(3, 9, 20, 20, 2, 4, 8)
d.box(3, 2, 19, 9, 2, 20, "water")
d.box(2, 1, 18, 10, 2, 18, "wall")
bowl(4, 8, 18, 18, 4, 5, 7)
d.box(4, 4, 18, 8, 4, 18, "water")
for x in range(5, 8):
    d.set(x, 4, 19, OVER)
    d.set(x, 3, 19, FALL)
for x in range(4, 9):
    d.set(x, 2, 21, OVER)
    d.set(x, 1, 21, FALL)
for x, y, z in ((3, 5, 18), (9, 5, 18), (2, 3, 19), (10, 3, 19)):
    d.set(x, y, z, "flowering_azalea" if x < 6 else "azalea")
for x, z in ((3, 18), (9, 18)):
    d.set(x, 4, z, "grass")
for x, z in ((2, 19), (10, 19)):
    d.set(x, 2, z, "grass")

# Rail, beds and an arbour with tea
for x in list(range(0, 4)) + list(range(10, 15)):
    d.set(x, 7, 17, "trim_wall" if x not in (0, 3, 10, 14) else "trim")
    if x in (0, 3, 10, 14):
        d.set(x, 8, 17, slab("trim"))
for z in range(8, 17):
    d.set(0, 7, z, "trim_wall" if z % 4 else "trim")
garden(d, {(12, 13), (13, 13), (4, 13), (3, 13), (3, 14), (3, 15), (4, 17), (9, 17)}, 6, 2)
d.box(1, 6, 7, 2, 6, 10, "flat_roof")
for x, z in ((11, 14), (14, 14), (11, 16), (14, 16)):
    d.box(x, 7, z, x, 9, z, "wood_log[axis=y]")
for z in (14, 16):
    d.box(10, 10, z, 15, 10, z, "wood_beam[axis=x]")
for x in (11, 13, 14):
    d.box(x, 10, 15, x, 10, 15, "wood_beam[axis=z]")
for x in range(10, 16):
    for z in (13, 14, 15, 16, 17):
        if d.get(x, 11, z) is None and noise(x, 11, z, 1) < 0.55 and (d.get(x, 10, z) or z in (13, 17)):
            d.set(x, 11 if d.get(x, 10, z) else 10, z, "azalea_leaves[persistent=true]" if noise(x, 2, z) < 0.6 else "flowering_azalea_leaves[persistent=true]")
for x, z, n in ((12, 14, 1), (13, 16, 1)):
    d.set(x, 9, z, "cave_vines[berries=true]")
d.set(12, 7, 15, "wood_fence")
d.set(12, 8, 15, "orange_carpet")
seat(d, 13, 7, 15, "west")
d.set(12, 7, 16, stairs("wood", "south"))
d.set(14, 7, 15, "smoker[facing=west,lit=true]")
d.set(14, 8, 15, "water_cauldron[level=3]")
d.set(10, 7, 16, "white_carpet")
d.box(6, 6, 10, 15, 6, 12, None)
# The small dome over the cold hole
dome(3, 7, 3.4, 6, 4, False)
d.set(3, 10, 7, "roof")
d.set(3, 11, 7, "trim_wall")
d.box(1, 7, 11, 2, 9, 12, "air")

# ---- The front: a horseshoe arch, standing proud
for x in range(8, 17):
    for y in range(1, 9):
        far = math.hypot(x - 12, y - 3)
        opening = far <= 1.9 or y <= 2 and abs(x - 12) <= 1
        frame = far <= 3.3 and y >= 2 or y < 2 and 2 <= abs(x - 12) <= 3
        for z in (17, 18):
            if opening:
                d.set(x, y, z, "air")
            elif frame and not (x < 11 and z == 18 and y < 6):
                d.set(x, y, z, "roof" if 1.9 < far <= 2.4 and z == 18 else "trim")
d.box(11, 0, 17, 13, 0, 24, "paving_2")
d.set(12, 6, 18, BULB)
d.set(15, 1, 18, "trim")
d.set(15, 2, 18, "decorated_pot")
garden(d, rect(14, 20, 17, 23) - rect(16, 20, 17, 20), 0, 4)
for x in range(14, 18):
    d.set(x, 1, 24, stairs("trim", "south"))
for z in (22, 24):
    d.set(23, 1, z, stairs("trim", "east"))
d.box(20, 1, 20, 22, 1, 20, "wood_log[axis=x]")
d.box(20, 2, 20, 21, 2, 20, "wood_log[axis=x]")
garden(d, {(24, z) for z in range(18, 25)} | {(0, z) for z in range(18, 25)}, 0, 6)
for x, z, long in ((1, 18, 3), (0, 18, 4), (14, 18, 2)):
    d.set(x, 6, 18, "azalea_leaves[persistent=true]")
    vines(d, x, 5, z, long)
overgrow(d, 7, 27, 10, 3)
d.save()
