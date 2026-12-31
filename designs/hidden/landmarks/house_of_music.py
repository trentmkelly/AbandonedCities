import math
from greathouse import *

# A scallop shell as high as a house, open towards the city, with a choir on steps in its throat. Whoever sings in it is heard by everybody.
S = 25
d = Design("house_of_music", "House of music", type="great", size=S, world="hidden")
C, STAGE = 12, 5
HZ, HY = 17.5, 13.0               # where the lip of the shell stands on the stage, and the height at which it is widest
RX, RZ = 12.45, 11.6
UP, DOWN = 16.0, 15.0
LOBES = 9
MATS = ["brown_carpet", "orange_carpet", "yellow_carpet", "red_carpet"]


def shell(x, y, z):
    """(how far out this place lies, how much the edge bulges here, how far it is from the middle of its lobe: 0 rib, 1 middle)"""
    v = y - HY
    u, v, w = (x - C) / RX, v / (UP if v > 0 else DOWN), (HZ - z) / RZ
    if w < 0:                       # the lip leans forward, the more the higher
        w *= 0.3
    r = (abs(u) ** 2.3 + abs(v) ** 2.3 + abs(w) ** 2.3) ** (1 / 2.3)
    angle = math.atan2(max(y - 3.5, 0.5), (x - C)) / math.pi
    lobe = abs(math.sin(math.pi * ((angle - 0.02) / 0.96 * LOBES)))
    return r, 0.91 + 0.1 * lobe ** 0.7, lobe


def lip(y):
    return HZ + 0.5 + 3.4 * max(0.0, (y - STAGE) / 24) ** 0.8


# ---- The ground, and the house under the stage
d.box(0, 0, 0, 24, 0, 24, "paving")
d.box(0, 1, 0, 24, STAGE, 17, "wall")
d.box(0, 1, 17, 24, 1, 17, "foundation")
for x in range(6, 19):
    front = 17.4 + 3.2 * math.sqrt(max(0, 1 - ((x - C) / 6.6) ** 2))
    for z in range(17, 22):
        if z <= front:
            d.box(x, 1, z, x, STAGE, z, "wall")
            d.set(x, 1, z, "foundation")
for x in range(S):
    for z in range(0, 11):
        for y in range(STAGE + 1, 29):
            if z < 7.5 - 0.1 * (y - STAGE) + 2 * noise(x // 3, y // 3, 1) + (abs(x - C) / 12) ** 3 * 4:
                d.set(x, y, z, "cobbles")

# ---- The shell
INNER = 0.845
for x in range(S):
    for y in range(STAGE + 1, 31):
        for z in range(0, S):
            if z > lip(y):
                continue
            r, bulge, lobe = shell(x, y, z)
            if r <= INNER:
                d.set(x, y, z, "air")
            elif r <= bulge:
                edge = z + 1 > lip(y)
                deep = (HZ - z) / RZ
                if edge:
                    block = "roof" if lobe < 0.36 else "trim"
                elif r > 0.9 or z < 6:
                    block = "trim" if lobe < 0.4 else "roof"
                else:
                    block = "roof" if lobe < 0.33 else "cut_sandstone" if 0.28 < deep < 0.42 or 0.66 < deep < 0.76 else "smooth_sandstone"
                d.set(x, y, z, block)
# A lamp at the end of every groove, just inside the lip
for x in range(S):
    for y in range(STAGE + 4, 30):
        z = math.floor(lip(y)) - 2
        r, bulge, lobe = shell(x, y, z)
        if INNER < r <= INNER + 0.075 and lobe < 0.3:
            d.set(x, y, z, BULB)

# ---- Stage and choir: four rows, each voice on mats of its own colour
inside = lambda x, z: shell(x, STAGE + 1, z)[0] <= INNER
ROW = 1.55
for x in range(S):
    for z in range(5, 22):
        if d.get(x, STAGE, z) != "wall":
            continue
        r = math.hypot(x - C, (z - 16) * 1.06)
        if inside(x, z) or z > 17:
            edge = d.get(x, STAGE, z + 1) is None
            d.set(x, STAGE, z, "trim" if edge else "wood" if r > 4.4 else "bamboo_mosaic")
        for up in range(1, 5):
            if z <= 16 and shell(x, STAGE + 1 + up, z)[0] <= INNER + 0.05 and r > 4.4 + ROW * (up - 1):
                d.set(x, STAGE + up, z, "wood")
                at = (r - 4.4) / ROW - (up - 1)
                if x == C:
                    if at < 0.66:
                        d.set(x, STAGE + up, z, stairs("wood", "north"))
                elif up < 4 and at < 0.62 or up == 4 and r < 10.2:
                    d.set(x, STAGE + up + 1, z, MATS[min(3, int(math.atan2(16 - z, x - C) / math.pi * 4))])
                else:
                    d.set(x, STAGE + up + 1, z, "air")

# The conductor's place, with the score still open
d.set(C, STAGE + 1, 17, slab("trim"))
d.set(C, STAGE + 1, 16, "lectern[facing=south,has_book=true]")

# The organ in the throat: reeds as thick as an arm, and one of them missing
TALL = {7: 5, 8: 7, 9: 9, 10: 11, 11: 13, 12: 14, 13: 13, 14: 0, 15: 9, 16: 7, 17: 5}
for x, tall in TALL.items():
    z = 8 if abs(x - C) < 4 else 9
    base = STAGE + 5
    if not tall:
        continue
    d.box(x, base, z, x, base + tall - 1, z, "stripped_bamboo_block[axis=y]")
    d.set(x, base + 1, z, "waxed_copper_block")
    d.set(x, base + tall, z, slab("bamboo"))
d.box(11, STAGE + 5, 9, 13, STAGE + 5, 9, "note_block")
d.set(11, STAGE + 6, 9, "yellow_candle[candles=3,lit=true]")

# Instruments, put down a minute ago
P = STAGE + 1
for y in range(4):                                     # a harp
    d.set(6, P + y, 17, "wood_beam[axis=y]")
for x, y in ((7, 0), (8, 1), (9, 2)):
    d.set(x, P + y, 17, stairs("wood", "east"))
    for up in range(y + 1, 3):
        d.set(x, P + up, 17, "waxed_copper_chain[axis=y]")
d.set(7, P + 3, 17, slab("wood"))
d.set(8, P + 3, 17, slab("wood"))
d.set(9, P + 3, 17, stairs("wood", "east", top=True))
for x in (15, 18):                                     # a gong
    d.box(x, P, 16, x, P + 3, 16, "wood_fence")
d.box(15, P + 4, 16, 18, P + 4, 16, slab("wood"))
d.box(16, P + 1, 16, 17, P + 2, 16, "waxed_chiseled_copper")
d.box(16, P + 3, 16, 17, P + 3, 16, "waxed_copper_chain[axis=y]")
d.set(9, P, 14, "wood_log[axis=y]")                    # drums
d.set(9, P + 1, 14, "white_carpet")
d.set(10, P, 13, "red_terracotta")
d.set(10, P + 1, 13, "white_carpet")
d.set(8, P, 15, "decorated_pot")
seat(d, 9, P, 15, "north")
for z in (18, 19):                                     # a long horn that points at the city
    d.set(14, P, z, "wood_beam[axis=z]")
d.set(14, P, 20, "waxed_copper_block")
for x, m in ((13, "bamboo"), (14, "wood"), (15, "resin_brick")):
    d.set(x, P, 13, slab(m, top=True))                 # bars to strike
seat(d, 14, P, 14, "north")
d.set(11, P, 13, "lectern[facing=north,has_book=true]")
seat(d, 15, P, 18, "south")
d.set(10, P, 19, "lantern")
d.set(17, P, 18, "lantern")

# ---- Two flights up to the stage, for the audience that joined in
for x in (3, 19):
    d.flight(x, 1, 22, "north", 5, width=3, material="trim", under="foundation")
    for z in range(18, 23):
        for side in (x - 1, x + 3):
            if d.get(side, 1, z) is None:
                d.box(side, 1, z, side, max(1, 23 - z), z, "trim" if z == 22 else "wall")
                d.set(side, 24 - z, z, slab("trim"))
# Columns with a light on top where they begin
for x in (1, 23):
    d.box(x, 1, 20, x, 6, 20, "trim")
    for side, (dx, dz) in SIDES.items():
        if 0 <= x + dx < S and d.get(x + dx, 1, 20 + dz) is None:
            d.set(x + dx, 1, 20 + dz, stairs("trim", opposite(side)))
        if 0 <= x + dx < S:
            d.set(x + dx, 6, 20 + dz, stairs("trim", opposite(side), top=True))
    d.set(x, 7, 20, BULB)
    d.set(x, 8, 20, slab("roof"))

# ---- Below: hall, workshop, three cells to practise in, and the room of the children's choir
hall = oval(12, 13, 5.4, 4.4)
room(d, hall, 0, 4, floor=lambda x, y, z: "trim" if math.hypot(x - 12, z - 13) > 3.4 else "wood" if math.hypot(x - 12, z - 13) > 2 else "bamboo_mosaic", lining="smooth_sandstone")
open_(d, 11, 1, 16, 13, 3, 21)
for x in range(9, 16):                                 # the round door
    for y in range(1, 6):
        far = math.hypot(x - 12, y - 2)
        if 1.5 < far < 2.7:
            d.set(x, y, 21, "trim")
            d.set(x, y, 20, "trim")
        elif far <= 1.5:
            d.box(x, y, 17, x, y, 21, "air")
for z in range(17, 22):
    d.box(11, 0, z, 13, 0, z, "trim")
    for x in (10, 14):
        d.set(x, 2, z, BULB if z == 18 else "trim")
d.set(12, 5, 21, "waxed_chiseled_copper")
fern_column(d, 12, 13, 1, 4, leaves=True)
for x, z, side in ((11, 11, "north"), (13, 11, "north"), (11, 15, "south"), (10, 12, "west"), (14, 14, "east"), (14, 12, "east")):
    pass
for x, colour in ((8, "orange"), (9, "yellow"), (10, "brown")):
    if d.get(x, 3, 9) not in (None, "air"):
        d.set(x, 2, 10 if x > 8 else 11, f"{colour}_wall_banner[facing=south]")
for x, z in ((15, 10), (16, 11), (17, 12)):
    if d.get(x, 1, z) == "air":
        d.set(x, 1, z, "wood_shelf[facing=west]")
d.set(8, 1, 15, "smoker[facing=east,lit=true]")
d.set(8, 2, 15, "cauldron")
d.set(8, 1, 14, "wood")
d.set(8, 2, 14, "potted_fern")
d.set(16, 4, 14, BULB)
d.set(8, 4, 12, BULB)

work = rounded(1, 8, 5, 15)
room(d, work, 0, 4, floor="floor", lining="bamboo_planks")
open_(d, 6, 1, 12, 7, 2, 13)
d.box(6, 0, 12, 7, 0, 13, "trim")
d.box(1, 1, 10, 1, 1, 13, "wood")                      # the bench, with half a lute on it
d.set(1, 2, 10, "fletching_table" if False else "lantern")
d.set(1, 2, 12, stairs("bamboo_mosaic", "north"))
d.set(1, 2, 11, slab("bamboo_mosaic"))
d.set(1, 2, 13, "wood_trapdoor[facing=east,half=bottom,open=true]")
d.set(2, 1, 8, "stonecutter[facing=south]")
d.set(3, 1, 8, "crafting_table")
d.set(4, 1, 8, "wood_beam[axis=z]")
d.set(4, 2, 8, "wood_beam[axis=x]")
d.box(2, 3, 15, 4, 3, 15, "wood_shelf[facing=north]")
d.set(2, 1, 15, "bamboo_block[axis=y]")
d.set(2, 2, 15, "bamboo_block[axis=y]")
d.set(3, 1, 15, "wood_log[axis=x]")
d.set(3, 1, 11, "wood_fence")
d.set(3, 2, 11, "white_carpet")
d.life(3, 1, 13, "copper_golem")
lamp(d, 3, 3, 12, 1)
d.loot(5, 1, 9, "workshop", "west")

cells = ((20, 15, "white_wool", "brown_wool"), (20, 11, "bamboo_planks", "bamboo_mosaic"), (20, 7, "waxed_cut_copper", "waxed_copper_block"))
for x, z, lining, floor in cells:                      # soft, wooden, ringing
    room(d, oval(x + 1, z, 1.9), 0, 3, floor=floor, lining=lining, ceiling=lining)
    d.set(x + 1, 3, z - 1, "lantern[hanging=true]")
room(d, rect(18, 7, 18, 15), 0, 4, floor="trim", lining=None)
open_(d, 17, 1, 13, 17, 2, 13)
for x, z, _, floor in cells:
    d.box(19, 0, z, 19, 0, z, floor)
    d.box(19, 1, z, 19, 2, z, "air")
d.set(22, 1, 15, stairs("wood", "east"))
d.set(21, 1, 14, "note_block")
d.set(22, 1, 11, stairs("wood", "east"))
d.set(21, 1, 10, "wood_fence")
d.set(21, 1, 12, "wood_shelf[facing=north]")
d.set(21, 2, 6, "bell[attachment=ceiling,facing=east]")
d.set(22, 1, 7, stairs("wood", "east"))
d.set(18, 4, 14, BULB)
d.set(18, 4, 9, BULB)

kids = rounded(3, 1, 21, 6, 2)
room(d, kids, 0, 4, floor="floor", lining="smooth_sandstone")
open_(d, 11, 1, 7, 13, 3, 8)
d.box(11, 0, 7, 13, 0, 8, "trim")
open_(d, 18, 1, 6, 18, 2, 7)
for x, z, colour in ((7, 4, "orange"), (8, 3, "yellow"), (10, 2, "red"), (12, 2, "orange"), (14, 3, "lime"), (15, 4, "yellow"), (6, 5, "red"), (16, 5, "pink")):
    d.set(x, 1, z, slab("wood") if (x + z) % 3 else f"{colour}_carpet")
    d.set(x, 0, z, f"{colour}_terracotta")
d.set(11, 1, 5, "lectern[facing=north,has_book=true]")
d.set(11, 1, 6, "wood_pressure_plate")
d.box(4, 1, 3, 4, 1, 4, "note_block")
d.set(4, 2, 3, "lantern")
d.set(5, 1, 2, "decorated_pot")
d.set(9, 1, 1, "wood")
d.set(9, 2, 1, "cake[bites=3]")
d.loot(8, 1, 1, "home", "south")
d.set(7, 4, 3, BULB)
d.set(15, 4, 5, BULB)

# ---- Behind the organ: its bellows, and somebody who worked them
LOFT = STAGE
air = rounded(4, 1, 21, 5, 1)
room(d, air, LOFT, 4, floor="floor", lining="wall")
d.flight(21, 1, 1, "west", 5, width=1, material="wood")
d.box(16, 1, 2, 21, 1, 2, "wood_fence")
d.box(16, LOFT, 2, 21, LOFT, 2, "wood")
d.box(17, LOFT + 1, 2, 21, LOFT + 1, 2, "wood_fence")
d.set(16, LOFT + 1, 1, "air")
for i in range(5):                                     # one great bag, half full of air
    x = 8 + i
    d.box(x, LOFT + 1, 2, x, LOFT + 1, 4, "wood")
    for up in range(1, 1 + (i + 1) // 2 + 1):
        d.box(x, LOFT + 1 + up, 2, x, LOFT + 1 + up, 4, "brown_wool" if up < 1 + (i + 1) // 2 else "wood")
d.set(13, LOFT + 2, 3, "waxed_copper_block")
d.box(14, LOFT + 2, 3, 14, LOFT + 4, 3, "waxed_copper_block")
d.set(7, LOFT + 1, 3, "wood_fence")
d.set(7, LOFT + 2, 3, "waxed_lightning_rod[facing=west]")
d.life(6, LOFT + 1, 3, "copper_golem")
d.set(16, LOFT + 4, 4, BULB)
d.set(10, LOFT + 5, 3, BULB)
# Up again, and out onto the last row of the choir
d.flight(5, LOFT + 1, 1, "south", 4, width=1, material="wood")
d.box(4, LOFT + 1, 1, 4, LOFT + 9, 5, "smooth_sandstone")
d.box(5, LOFT + 5, 5, 5, LOFT + 7, 5, "air")
for z in range(5, 12):
    if shell(5, LOFT + 6, z)[0] > INNER:
        d.box(5, LOFT + 4, z, 5, LOFT + 4, z, "wood")
        d.box(5, LOFT + 5, z, 5, LOFT + 6, z, "air")
        end = z
d.set(5, LOFT + 7, 6, BULB)

# Where the reed is missing one can squeeze in between the others
room(d, rect(13, 5, 17, 7), STAGE + 4, 3, floor="wood", lining="brown_wool", ceiling="wood")
open_(d, 14, STAGE + 5, 7, 14, STAGE + 6, 9)
d.loot(17, STAGE + 5, 6, "vault", "west")
d.set(13, STAGE + 5, 5, "orange_candle[candles=3,lit=true]")
d.set(15, STAGE + 5, 6, "orange_carpet")
d.set(16, STAGE + 5, 7, "stripped_bamboo_block[axis=y]")
d.set(16, STAGE + 6, 7, "stripped_bamboo_block[axis=y]")

# ---- Forecourt
for x1, x2 in ((7, 9), (15, 17)):
    garden(d, {(x, z) for x in range(x1, x2 + 1) for z in range(20, 23) if d.get(x, 1, z) is None}, 0, 3)
    for x in range(x1, x2 + 1):
        d.set(x, 1, 24, stairs("trim", "south"))
for x in (10, 14):
    d.set(x, 1, 23, "decorated_pot")
d.box(11, 0, 22, 13, 0, 24, "paving_2")
d.box(0, 0, 21, 1, 0, 24, "grass")
d.box(23, 0, 21, 24, 0, 24, "grass")
for x in (0, 24):
    d.set(x, 1, 23, "flowering_azalea")
    d.set(x, 1, 22, "fern")
# Leaves over the edge of the stage and down from the rock
for x in range(7, 18):
    if x not in range(10, 15):
        z = max(z for z in range(17, 23) if d.get(x, STAGE, z)) + 1
        if d.get(x, STAGE, z) is None and noise(x, 1, 5) > 0.35:
            d.set(x, STAGE, z, "azalea_leaves[persistent=true]")
d.save()
