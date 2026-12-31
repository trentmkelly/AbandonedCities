import math
from greathouse import *

# The lung of the cavern: a wheel as big as a house, worked like a brooch, turning slowly in a round gate. Below and behind it is the place where the
# small copper people were made, and mended, and where they stand when nobody needs them.
S = 25
d = Design("engine_hall", "Engine hall", type="great", size=S, world="hidden")
C, CY = 12, 15                                      # the middle of the wheel
WHEEL, GATE = 8.3, 9.0
FACE = 17                                           # the front wall


def shape(x, y, grow=0.0):
    return math.hypot(x - C, max(0, y - CY)) <= 12.35 + grow


d.box(0, 0, 0, 24, 0, 24, "paving")
for x in range(S):
    for y in range(1, 29):
        for z in range(0, FACE + 1):
            if shape(x, y):
                edge = not shape(x, y, -1.2)
                rib = z % 5 == 2
                if rib or shape(x, y, -0.55) or z == FACE:
                    d.set(x, y, z, "foundation" if y < 3 else "trim" if edge and (rib or z == FACE) else "roof" if edge and y > 16 else "wall")
        for z in range(0, 8):
            if not shape(x, y) and y < 25 and z < 7 - 0.12 * y + 2 * noise(x // 3, y // 3, 1):
                d.set(x, y, z, "cobbles")

# ---- The gate: rings of stone and copper around the hole
for x in range(S):
    for y in range(1, 28):
        far = math.hypot(x - C, y - CY)
        turn = math.degrees(math.atan2(y - CY, x - C)) % 360
        if far <= GATE:
            d.box(x, y, 13, x, y, FACE + 2, "air")
        elif far <= GATE + 1.05:
            for z in range(13, FACE + 1):
                d.set(x, y, z, "waxed_cut_copper" if z > 15 else "smooth_sandstone")
            d.set(x, y, FACE + 1, "roof")
        elif far <= GATE + 2.1:
            stud = (turn + 7.5) % 30 < 15
            d.set(x, y, FACE + 1, "accent" if stud else "trim")
        if GATE + 0.9 < far <= GATE + 1.9 and turn % 60 < 6.5 and d.get(x, y, FACE + 1):
            d.set(x, y, FACE + 1, BULB)

# ---- The wheel: six curved blades of cream enamel, each with a copper edge and a comb of honey for a jewel
BLADES = 6
for x in range(S):
    for y in range(1, 28):
        far = math.hypot(x - C, y - CY)
        turn = math.degrees(math.atan2(y - CY, x - C)) % 360
        if far > WHEEL:
            continue
        at = ((turn + 4 + far * 5) * BLADES / 360) % 1
        if far > WHEEL - 0.95:
            d.set(x, y, 16, "waxed_chiseled_copper" if int(turn / 10) % 3 == 0 else "waxed_copper_block")
        elif far > 2.6 and at < 0.62:
            d.set(x, y, 16, "waxed_copper_block" if at < 0.24 else "smooth_sandstone")
        if far <= 2.7:
            d.set(x, y, 16, "waxed_cut_copper")
            d.set(x, y, 17, "waxed_chiseled_copper" if far > 1.5 else "waxed_cut_copper")
        if far <= 1.5:
            d.set(x, y, 18, "gold_block" if 0 < far < 1.1 else "shroomlight" if far == 0 else "waxed_copper_block")

for i in range(BLADES):
    turn = math.radians(i * 60 + 0.43 * 60 - 4 - 5.6 * 5)
    d.set(round(C + 5.6 * math.cos(turn)), round(CY + 5.6 * math.sin(turn)), 16, "honeycomb_block")

# ---- The hall of the wheel, on the first floor
UP = 6
nave = lambda x, y: math.hypot(x - C, max(0, y - 13.5)) <= 10.3
for x in range(S):
    for y in range(UP + 1, 25):
        if nave(x, y):
            for z in range(4, 15):
                if d.get(x, y, z) not in ("smooth_sandstone",) or z < 13:
                    d.set(x, y, z, "air")
hallcells = rect(2, 4, 22, 14)
for x, z in hallcells:
    d.set(x, UP, z, "waxed_cut_copper" if abs(x - C) <= 1 else "bamboo_mosaic" if abs(x - C) <= 4 else "floor")
for x in range(S):                                  # its walls
    for y in range(UP + 1, 26):
        for z in range(4, 13):
            if not nave(x, y) and any(nave(x + a, y + b) for a, b in STEP.values()) and d.get(x, y, z) in ("wall", "roof", "trim", "foundation"):
                if shape(x, y, -1.0):
                    d.set(x, y, z, "trim" if z in (4, 8, 12) else "resin_bricks" if y == 9 else "smooth_sandstone")

# The shaft, a flywheel, and the gears that tie them together
d.box(C, CY, 4, C, CY, 15, "waxed_copper_block")
for z in (5, 6):
    for x in range(S):
        for y in range(1, 26):
            far = math.hypot(x - C, y - CY)
            turn = math.degrees(math.atan2(y - CY, x - C)) % 60
            if 4.0 < far <= 5.3:
                d.set(x, y, z, "accent")
            elif far <= 4.0 and (min(turn, 60 - turn) * far < 32 or far < 1.6) and z == 5:
                d.set(x, y, z, "trim" if far > 1.6 else "waxed_chiseled_copper")
for x in range(S):                                  # a small gear above, a smaller one beside it
    for y in range(1, 26):
        for cx, cy, r, z in ((12, 20.4, 2.6, 8), (12, 15, 2.6, 8)):
            far = math.hypot(x - cx, y - cy)
            if far <= r:
                d.set(x, y, z, "waxed_copper_grate" if 0.8 < far < r - 0.8 else "waxed_cut_copper" if far > 0.8 else "waxed_chiseled_copper")
for x in (C - 1, C + 1):                            # what carries the shaft
    for z in (11, 7):
        d.box(x, UP + 1, z, x, CY, z, "trim")
for z in (11, 7):
    d.box(C, CY + 1, z, C, CY + 1, z, "trim")
    d.box(C, UP + 1, z, C, CY - 1, z, "waxed_copper_bars")
    for x, s in ((C - 2, "east"), (C + 2, "west")):
        d.set(x, UP + 1, z, stairs("trim", s))

# Where one watches it: a rail before the wheel, levers, a row of lamps, and tea
for x in range(5, 20):
    if d.get(x, UP, 14):
        d.set(x, UP + 1, 14, "wood_fence")
d.box(18, UP + 1, 9, 18, UP + 1, 12, "wood")
for z in (9, 10, 11):
    d.set(18, UP + 2, z, "lever[face=floor,facing=%s,powered=%s]" % ("east", str(z != 10).lower()))
d.set(18, UP + 2, 12, "potted_torchflower")
seat(d, 17, UP + 1, 10, "east")
for z, on in ((8, True), (9, True), (10, True), (11, False), (12, True)):
    if d.get(22, UP + 4, z) not in (None, "air"):
        d.set(22, UP + 4, z, "waxed_copper_bulb[lit=%s]" % str(on).lower())
    elif d.get(23, UP + 4, z) not in (None, "air"):
        d.set(23, UP + 4, z, "waxed_copper_bulb[lit=%s]" % str(on).lower())
d.set(4, UP + 1, 12, "wood_fence")
d.set(4, UP + 2, 12, "yellow_carpet")
d.set(5, UP + 1, 12, stairs("wood", "east"))
d.set(4, UP + 1, 11, "smoker[facing=east,lit=true]")
d.set(4, UP + 2, 11, "cauldron")

# The great grille the air comes through. One of its plates is on a hinge
for x in range(S):
    for y in range(UP + 1, 25):
        far = math.hypot(x - C, y - CY)
        if far <= 7.4:
            d.set(x, y, 3, "waxed_copper_grate" if int(far) % 2 else "waxed_cut_copper")
            if y < 12:
                d.box(x, y, 1, x, y, 2, "air")
duct = rect(5, 1, 19, 2)
for x, z in duct:
    d.box(x, UP + 1, z, x, UP + 3, z, "air")
    d.set(x, UP, z, "waxed_cut_copper")
for x in (8, 9):
    d.box(x, UP + 1, 3, x, UP + 2, 3, "air")
d.set(8, UP + 1, 3, "waxed_copper_door[facing=north,half=lower,hinge=left,open=false]")
d.set(8, UP + 2, 3, "waxed_copper_door[facing=north,half=upper,hinge=left,open=false]")
d.box(9, UP + 1, 3, 9, UP + 2, 3, "waxed_copper_grate")
room(d, rect(20, 1, 22, 2), UP, 3, floor="wood", lining="brown_wool", ceiling="wood")
d.loot(22, UP + 1, 1, "vault", "west")
d.set(20, UP + 1, 1, "candle[candles=2,lit=true]")
d.set(21, UP + 1, 2, "brown_carpet")

# ---- Ground floor: the workshop
shop = rect(2, 3, 22, 15)
room(d, shop, 0, 5, floor=lambda x, y, z: "trim" if abs(x - C) <= 1 else "bricks" if x > 15 else "wood", lining="smooth_sandstone")
for x, z in hallcells:
    d.set(x, UP, z, d.get(x, UP, z) or "floor")
for x in range(2, 23):
    for z in (3, 15):
        d.set(x, UP, z, "trim")
for x in (7, 17):
    for z in (6, 11):
        fern_column(d, x, z, 1, 5)
for x in (1, 23):
    for z in range(3, 16):
        d.box(x, 1, z, x, 5, z, "trim" if z % 5 == 2 else "smooth_sandstone")
# Niches in the back wall, each with a lamp and its own mat. Most are taken
for i, x in enumerate((5, 7, 9, 12, 15, 17, 19)):
    d.box(x, 1, 2, x, 2, 2, "air")
    d.set(x, 0, 2, "yellow_wool" if i % 2 else "orange_wool")
    d.set(x, 3, 2, BULB)
    d.box(x, 1, 1, x, 2, 1, "waxed_cut_copper")
    for side in (x - 1, x + 1):
        d.box(side, 1, 2, side, 3, 2, "trim")
    if i in (1, 4, 6):
        d.life(x, 1, 2, "copper_golem")
    elif i in (0, 3):
        d.set(x, 1, 2, "waxed_copper_golem_statue[copper_golem_pose=standing,facing=south]")
for x in range(4, 21):
    d.set(x, 4, 2, "trim")
d.box(12, 1, 3, 12, 1, 3, "air")

# West: the bench, and the one who is not finished
d.box(3, 1, 7, 3, 1, 11, "wood")
d.box(4, 1, 8, 4, 1, 10, slab("wood", top=True))
d.set(3, 2, 9, "waxed_copper_golem_statue[copper_golem_pose=sitting,facing=east]")
d.set(3, 2, 10, "waxed_copper_trapdoor[facing=east,half=bottom,open=false]")
d.set(3, 2, 8, "waxed_lightning_rod[facing=up]")
d.set(3, 2, 7, "lantern")
d.set(3, 2, 11, "waxed_copper_chain[axis=x]")
d.set(4, 2, 8, "candle[candles=2,lit=true]")
seat(d, 5, 1, 9, "west")
d.set(3, 1, 12, "crafting_table")
d.set(3, 1, 6, "stonecutter[facing=east]")
for y in (3, 4):
    for z in (7, 8, 10, 11):
        d.set(2, y, z, "wood_shelf[facing=east]") if d.get(2, y, z) == "air" else None
d.loot(3, 1, 5, "workshop", "east")
# A shelf of small ones that were made for somebody's birthday
d.box(5, 1, 14, 8, 1, 14, "wood")
for x, pose in ((5, "star"), (7, "running")):
    d.set(x, 2, 14, f"waxed_copper_golem_statue[copper_golem_pose={pose},facing=north]")
d.set(6, 2, 14, "red_wool")
d.set(8, 2, 14, "yellow_candle[candles=3,lit=true]")

# East: casting, and heaps of what they are made of
for z, on in ((6, True), (7, True), (9, False)):
    d.set(22, 1, z, "blast_furnace[facing=west,lit=%s]" % str(on).lower())
    d.box(22, 2, z, 22, 4, z, "bricks")
d.set(22, 1, 8, "bricks")
d.set(22, 2, 8, "bricks")
d.box(19, 1, 7, 19, 1, 8, "polished_deepslate")
d.set(19, 2, 7, "waxed_copper_trapdoor[facing=east,half=bottom,open=false]")
d.set(20, 1, 10, "water_cauldron[level=3]")
d.set(19, 1, 9, "grindstone[face=floor,facing=east]")
for x, z, h, m in ((21, 12, 2, "raw_copper_block"), (22, 12, 1, "raw_copper_block"), (22, 13, 2, "waxed_copper_block"), (21, 13, 1, "waxed_cut_copper")):
    d.box(x, 1, z, x, h, z, m)
d.loot(19, 1, 14, "workshop", "north")
for x, z in ((12, 5), (12, 10), (5, 5), (19, 5)):
    lamp(d, x, 4, z, 1)

# Two flights up, along the side walls
for i in range(6):
    z = 15
    x = 15 + i
    d.box(x, i + 2, 15, x, i + 5, 15, "air")
    d.set(x, i + 1, 15, stairs("trim", "east"))
    d.box(x, 1, 15, x, i, 15, "wall") if i else None
d.box(21, 7, 14, 22, 9, 15, "air")
d.set(21, UP, 15, "trim")
d.set(21, UP + 1, 14, "air")
for x in range(15, 21):
    if d.get(x, UP + 1, 14) in (None, "air"):
        d.set(x, UP + 1, 14, "wood_fence")

# ---- The front: door, terraces, cowls
for x in range(8, 17):
    for y in range(1, 6):
        far = math.hypot(x - C, y - 1.8)
        for z in range(15, FACE + 3):
            if far <= 1.95 or y == 1 and abs(x - C) <= 1:
                d.set(x, y, z, "air")
            elif far <= 3.1 and z >= FACE:
                d.set(x, y, z, "trim" if z < FACE + 2 else "roof" if y > 1 else "trim")
d.box(C - 1, 0, 16, C + 1, 0, 24, "paving_2")
for side in (0, 1):
    X = lambda x: 24 - x if side else x
    for x in range(0, 8):
        for z in range(FACE + 1, 23):
            high = 4 if z <= 19 and x < 7 else 2 if z <= 21 else 0
            if high:
                d.box(X(x), 1, z, X(x), high, z, "wall" if high > 2 else "foundation")
                rim = z == (19 if high == 4 else 21) or x == 0 or x == (6 if high == 4 else 7)
                d.set(X(x), high, z, "trim" if rim else "grass")
                if not rim:
                    d.set(X(x), high + 1, z, plants(x, high, z, 4 + side) or "fern")
    for x, z, y, long in ((2, 20, 3, 1), (5, 20, 3, 1), (1, 22, 2, 2), (4, 22, 2, 2), (6, 22, 2, 1)):
        d.set(X(x), y, z, "azalea_leaves[persistent=true]")
    d.set(X(8), 1, 21, "decorated_pot")
    d.set(X(8), 1, 20, "trim")
    d.set(X(8), 2, 20, BULB)
    d.set(X(8), 3, 20, slab("roof"))
    d.set(X(3), 5, 18, "flowering_azalea")
    # Cowls that turn their mouths to the lake
    cx = X(4)
    d.box(cx - 1, 22, 8, cx + 1, 25, 10, "roof")
    for y in range(25, 30):
        for x in range(cx - 2, cx + 3):
            for z in range(7, 14):
                reach = 9 + (y - 25) * 0.9
                r = math.hypot(x - cx, (y - 27) * 0.95)
                if r <= (2.3 if z == 12 else 1.5) and 8 <= z <= 12:
                    d.set(x, y, z, "air" if r <= (1.3 if z == 12 else 0.6) and z > 8 else "waxed_copper_block" if z == 12 else "roof")
for x in range(9, 16):                              # a crest over the arch
    h = 27 + int(2.2 * math.cos((x - C) * 0.5))
    if h > 27:
        d.box(x, 27, FACE, x, h, FACE, "trim")
d.set(C, 28, FACE + 1, "roof")

garden(d, {(x, z) for x in range(S) for z in (23, 24) if abs(x - C) > 2 and x not in (6, 18)}, 0, 5)
# Something small was on its way out with a watering can
d.set(9, 1, 23, "water_cauldron[level=2]")
overgrow(d, 6, 25, 9, 1)
d.save()
