import math
import numpy as np
from greathouse import *
from sculpt import carve

# A blind house with an ear for a door. Horns of copper stand on its roof and point at the earth above. Everything inside is soft, so that nobody makes a
# noise, and in the cellar somebody has counted something.
S = 21
d = Design("listening_room", "Listening room", type="great", size=S, world="hidden")
C, CZ = 10, 8.5
TOP = 12
HUSH = "brown_wool"


def body(x, y, z):
    lean = 0.09 * (y - 1)
    return (abs(x - C) / (10.5 - lean)) ** 2.4 + (abs(z - CZ) / (10.0 - lean)) ** 2.4


d.box(0, 0, 0, 20, 0, 20, "paving")
for x in range(S):
    for z in range(S):
        for y in range(1, TOP + 1):
            if body(x, y, z) <= 1 or z < 9 and y < 12 - noise(x // 3, 0, z // 3) * 3:
                d.set(x, y, z, "cobbles" if body(x, y, z) > 1 else "foundation" if y < 3 else "wall")
        if body(x, TOP + 1, z) <= 1:
            edge = any(body(x + a, TOP + 1, z + b) > 1 for a, b in STEP.values())
            d.set(x, TOP, z, "trim" if edge else "grass")
            if edge:
                d.set(x, TOP + 1, z, "trim_wall" if (x + z) % 5 else "trim")
        for y in range(TOP + 1, 27):
            if z < 5 - 0.3 * (y - TOP) + 2 * noise(x // 3, y // 3, 1):
                d.set(x, y, z, "cobbles")


# ---- The horns: thin stems that lean a little and open at the top like lilies
def horn(foot, mouth, top, thin, wide, bands, flare=3.4):
    under = (foot[0], foot[1], thin)
    for y in range(TOP + 1, top + 1):
        t = (y - TOP - 1) / (top - TOP - 1)
        r = thin + (wide - thin) * t ** flare
        drift = t ** 1.6
        cx, cz = foot[0] + (mouth[0] - foot[0]) * drift, foot[1] + (mouth[1] - foot[1]) * drift
        for x in range(S):
            for z in range(S):
                far = math.hypot(x - cx, z - cz)
                if far <= r - 1.15 and math.hypot(x - under[0], z - under[1]) <= under[2]:
                    d.blocks.pop((x, y, z), None)
                elif far <= r:
                    d.set(x, y, z, "waxed_copper_block" if y >= top or y - TOP in bands else "roof")
                    if y == top and far > r - 0.95:
                        d.set(x, y + 1, z, slab("roof"))
        under = (cx, cz, r)
    for x, z in oval(foot[0], foot[1], thin + 1.0):
        if d.get(x, TOP + 1, z) in (None, "waxed_copper_block"):
            d.set(x, TOP + 1, z, slab("roof"))


horn((10, 9), (8, 12), 28, 1.5, 5.9, (1, 6, 11))
horn((15, 9), (16, 11), 23, 1.1, 4.2, (1, 5))
horn((4.5, 9), (3.5, 11), 19, 1.0, 3.1, (1, 4))
horn((13.5, 15), (13.5, 16), 16, 0.8, 1.9, (1,), 2)

# ---- The ear on the front, with the door for its canal
def stroke(points, thick):
    cells = set()
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        for t in np.linspace(0, 1, 30):
            px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            for x in range(S):
                for y in range(1, 15):
                    if math.hypot(x - px, y - py) <= thick:
                        cells.add((x, y))
    return cells


HELIX = stroke([(7, 6.4), (5.2, 8.2), (5, 10.4), (6.6, 12.6), (9.5, 13.6), (12.5, 13.2), (15, 11.4), (15.9, 8.6), (15.4, 5.8), (14, 3.6), (13.2, 1.8)], 0.95)
FOLD = stroke([(8.6, 9.8), (10.6, 10.4), (12.4, 9.2), (12.8, 7.2), (11.8, 5.4), (9.8, 5), (8.4, 3.6), (8.6, 1.4)], 0.8) - HELIX
for x, y in HELIX | FOLD:
    front = max([z for z in range(9, S) if d.get(x, min(y, TOP - 1), z) in ("wall", "foundation")] or [15])
    deep = 19 if (x, y) in HELIX else 18
    for z in range(min(front, 17), deep + 1):
        d.set(x, y, z, "trim" if (x, y) in HELIX else "accent")
    if (x, y) in HELIX and (x, y + 1) not in HELIX:
        d.set(x, y, 19, stairs("trim", "north"))
for x in range(8, 14):                              # and the hollow it leads into
    for y in range(4, 10):
        if (x, y) not in HELIX | FOLD:
            for z in (17, 18):
                if d.get(x, y, z) == "wall":
                    d.blocks.pop((x, y, z))

# ---- Within: a lobby, a bend, and the round room
DOOR = 10
open_(d, DOOR, 1, 15, DOOR + 1, 3, 20)
for z in range(15, 21):
    d.box(DOOR, 0, z, DOOR + 1, 0, z, HUSH if z < 19 else "paving_2")
lobby = rect(6, 15, 15, 16)
room(d, lobby, 0, 5, floor=HUSH, lining="stripped_mangrove_wood[axis=y]" if False else "wood")
rolling_stone(d, 7, 3, 16)
d.box(5, 0, 16, 11, 0, 16, "waxed_cut_copper")
d.set(12, 2, 17, "air")                             # one can see from here who stands outside
for z in range(17, 21):
    if d.get(12, 2, z) not in (None, "air"):
        d.set(12, 2, z, "waxed_copper_trapdoor[facing=south,half=bottom,open=true]" if z == 17 else "air")
d.box(13, 1, 16, 14, 1, 16, slab("wood"))           # shoes stay here
for x, m in ((13, "wood"), (14, "bamboo")):
    d.set(x, 2, 16, None)
for x, z in ((12, 15), (13, 15), (14, 15)):
    if True:
        d.set(x, 1, z, "wood_button[face=floor,facing=%s]" % ("north" if x % 2 else "east"))
d.set(6, 2, 16, "wood_shelf[facing=east]") if False else None
d.set(12, 5, 15, "lantern[hanging=true]")

RINGS = oval(C, CZ - 0.5, 6.1)
high = vault(C, CZ - 0.5, 6.1, 6.1, 6, 9.4)
room(d, RINGS, 0, lambda x, z: min(9, int(high(x, z))), floor=lambda x, y, z: HUSH if int(math.hypot(x - C, z - 8) / 1.6) % 2 else "orange_wool" if math.hypot(x - C, z - 8) < 1.6 else "gray_wool", lining="brown_terracotta")
for x, z in around(RINGS):                          # the walls are padded
    for y in (2, 3, 4):
        if d.get(x, y, z) == "brown_terracotta":
            d.set(x, y, z, "brown_wool" if y != 3 else "orange_terracotta" if (x + z) % 2 else "brown_wool")
# In from the side, never straight
open_(d, 7, 1, 14, 7, 2, 14)
open_(d, 8, 1, 14, 8, 2, 14)
d.box(7, 0, 13, 8, 0, 14, HUSH)
d.set(7, 1, 14, "brown_banner[rotation=8]")
d.set(8, 1, 14, "brown_banner[rotation=8]")

# The throat of the largest horn comes down through the ceiling
CX, CC = 10, 8
for y, r in ((10, 1.0), (9, 1.0), (8, 1.0), (7, 1.5), (6, 2.3), (5, 2.9)):
    for x in range(CX - 4, CX + 5):
        for z in range(CC - 4, CC + 5):
            far = math.hypot(x - CX, z - CC)
            if far <= r + 0.3:
                hollow = far <= r - 0.75
                d.set(x, y, z, "air" if hollow else "waxed_cut_copper" if y > 5 else "waxed_copper_block")
d.box(CX, 5, CC, CX, 11, CC, "air")
d.set(CX, 9, CC, "waxed_copper_grate")
# Places to lie with one's head under it
for a, (dx, dz) in {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}.items():
    x, z = CX + 2 * dx, CC + 2 * dz
    d.set(x, 1, z, stairs("bamboo_mosaic", opposite(a)))          # the headrest
    d.set(CX + 3 * dx, 1, CC + 3 * dz, "yellow_carpet" if a != "west" else "air")
    d.set(CX + 4 * dx, 1, CC + 4 * dz, "yellow_carpet" if a != "west" else "air")
for dx, dz, colour in ((-1, -1, "orange"), (1, -1, "orange"), (1, 1, "orange"), (-1, 1, "orange")):
    d.set(CX + 2 * dx, 1, CC + 2 * dz, slab("bamboo_mosaic"))
    d.set(CX + 3 * dx, 1, CC + 3 * dz, f"{colour}_carpet")
d.set(CX - 3, 1, CC - 1, "yellow_carpet")           # somebody got up in a hurry
d.set(CX - 5, 1, CC - 2, "yellow_carpet")
d.set(CX, 1, CC, "candle[candles=1,lit=true]")

# What feels every step above, in a case of glass
case = rect(7, 1, 13, 1)
for x, z in case:
    d.box(x, 0, z, x, 5, z, "air")
    d.set(x, 0, z, "sculk")
    d.box(x, 1, 0, x, 5, 0, "sculk")
    d.set(x, 5, 1, "sculk")
    for y in range(1, 5):
        d.set(x, y, 2, "glass")
        if d.get(x, y, 3) not in (None, "air"):
            d.set(x, y, 3, "air")
    d.set(x, 5, 2, "waxed_cut_copper")
    d.set(x, 0, 2, "waxed_cut_copper")
for x in (6, 14):
    d.box(x, 1, 1, x, 5, 2, "waxed_cut_copper")
for x, block in ((7, "sculk_sensor"), (9, "sculk_sensor"), (10, "calibrated_sculk_sensor[facing=south]"), (11, "sculk_sensor"), (13, "sculk_sensor")):
    d.set(x, 1, 1, block)
for x, y in ((8, 3), (12, 2), (10, 4), (13, 3)):
    d.set(x, y, 1, "sculk_vein[north=true]")

# Two cells for one listener each. In one of them the horn has been stopped with wool
for cx, cz, shut, (dx, dz) in ((3.0, 4.0, False, (1, 0)), (17.0, 4.0, True, (-1, 0))):
    cell = oval(cx, cz, 1.6)
    room(d, cell, 0, 4, floor="gray_wool", lining="brown_wool", ceiling="brown_wool")
    x, z = int(cx), int(cz)
    for i in range(1, 4):
        p = x + dx * i
        if d.get(p, 1, z) != "air" or (p, z) not in RINGS:
            d.box(p, 1, z, p, 2, z, "air")
            d.set(p, 0, z, "gray_wool")
    back = "west" if dx > 0 else "east"
    d.set(x - dx, 1, z, stairs("wood", back))
    d.set(x - dx, 4, z, "waxed_copper_grate" if not shut else "red_wool")
    d.set(x - dx, 3, z, "waxed_copper_trapdoor[facing=%s,half=top,open=true]" % back if not shut else "red_wool")
    d.set(x, 1, z + 1, "orange_candle[candles=1,lit=%s]" % str(not shut).lower())

# ---- Up to the horns
for i in range(12):
    pass
UPX = 17
stairwell = rect(17, 5, 18, 16)
room(d, {(16, 15), (16, 16), (17, 15)}, 0, 4, floor=HUSH, lining="wood")
d.flight(17, 1, 14, "north", 8, width=1, material="wood", under="wood")
for z in range(7, 15):
    y = 15 - z
    d.box(17, y + 1, z, 17, min(TOP - 1, y + 4), z, "air")
room(d, {(17, 6), (18, 6), (18, 7)}, 8, 3, floor="wood", lining="wood")
for i in range(4):
    d.set(18, 9 + i, 8 + i, stairs("wood", "south"))
    d.box(18, 10 + i, 8 + i, 18, 14, 8 + i, "air")
    d.set(18, 8 + i, 8 + i, "wood")
d.set(18, TOP, 12, "trim")
d.box(18, TOP + 1, 12, 18, TOP + 2, 12, "air")
d.set(16, 11, 12, "wall") if False else None
d.set(16, 6, 9, BULB) if d.get(16, 6, 9) == "wood" else None
d.set(16, 3, 14, BULB)
for x, z in ((13, 11), (8, 5), (6, 11), (12, 15)):  # wheels to turn them with
    if d.get(x, TOP + 1, z) is None:
        d.set(x, TOP + 1, z, "grindstone[face=floor,facing=south]")
seat(d, 10, TOP + 1, 16, "south")
d.set(11, TOP + 1, 16, "wood_fence")
d.set(11, TOP + 2, 16, "lantern")
for x in range(S):
    for z in range(6, S):
        if d.get(x, TOP, z) == "grass" and d.get(x, TOP + 1, z) is None:
            n = noise(x, TOP, z, 2)
            if n < 0.5:
                d.set(x, TOP + 1, z, "moss_carpet" if n < 0.32 else "fern")

# ---- Down to the count
LOW = -6
room(d, {(5, 15), (5, 16), (4, 15), (3, 15)}, 0, 4, floor=HUSH, lining="wood")
for i in range(6):
    z = 14 - i
    d.box(3, -i + 1, z, 3, min(4, -i + 4), z, "air")
    d.set(3, -i, z, stairs("wood", "south"))
    d.set(3, -i - 1, z, "wood")
    for x in (2, 4):
        for y in range(-i, min(1, -i + 4)):
            d.set(x, y, z, "wood")
long = rect(3, 6, 18, 8)
room(d, long, LOW, 4, floor=lambda x, y, z: HUSH if z == 7 else "gray_wool", lining="smooth_sandstone", ceiling="wood")
d.box(3, LOW + 1, 8, 3, LOW + 4, 8, "air")
d.set(3, LOW, 8, HUSH)
count = 0
LAST = 81
for wall, facing, z, xs in ((5, "south", 6, range(5, 19)), (9, "north", 8, range(18, 4, -1))):
    for x in xs:
        for y in (LOW + 4, LOW + 3, LOW + 2, LOW + 1):
            count += 1
            if count <= LAST and (x - 5) % 7 != 6:
                d.set(x, y, z, f"stone_button[face=wall,facing={facing}]")
for x in (6, 10, 15):
    d.set(x, LOW + 4, 7, "lantern[hanging=true]")
# Here it stops. The stool stands before the next free place, and the bowl is still full
stop = 13
d.set(stop - 1, LOW + 1, 8, stairs("wood", "north"))
d.set(stop - 2, LOW + 1, 8, "decorated_pot")
d.set(stop - 2, LOW + 1, 7, "stone_button[face=floor,facing=north]")
d.set(stop - 3, LOW + 1, 8, "stone_button[face=floor,facing=east]")
for y in range(LOW + 1, LOW + 5):
    for x in range(5, stop):
        if "button" in (d.get(x, y, 8) or "") and "wall" in d.get(x, y, 8):
            d.set(x, y, 8, "air")

# What was heard, day by day, and a cupboard one can walk through
study = rect(6, 11, 14, 14)
room(d, study, LOW, 4, floor="floor", lining="wood", ceiling="wood")
open_(d, 8, LOW + 1, 9, 8, LOW + 2, 10)
d.box(8, LOW, 9, 8, LOW, 10, HUSH)
for x in range(9, 15):
    for y in range(1, 4):
        d.set(x, LOW + y, 14, "bookshelf" if noise(x, y, 5) < 0.6 else "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]")
d.set(6, LOW + 1, 14, "wood_log[axis=x]") if False else None
d.box(6, LOW + 1, 12, 6, LOW + 1, 13, "wood")
d.set(6, LOW + 2, 12, "lantern")
d.set(6, LOW + 2, 13, "white_carpet")
seat(d, 7, LOW + 1, 12, "west")
d.loot(14, LOW + 1, 11, "records", "west")
d.set(11, LOW + 1, 11, "wood_shelf[facing=south]")
d.set(12, LOW + 1, 11, "wood_shelf[facing=south]")
d.box(12, LOW + 1, 14, 12, LOW + 2, 14, "wood_shelf[facing=north]")
# Behind it, the one thing that answers
shrine = rect(10, 16, 14, 18)
room(d, shrine, LOW, 3, floor="gray_wool", lining="gray_wool", ceiling="gray_wool")
d.box(12, LOW + 1, 15, 12, LOW + 2, 15, "air")
d.set(12, LOW, 15, "gray_wool")
d.box(10, LOW + 1, 18, 14, LOW + 3, 18, "gray_wool")
d.box(11, LOW + 1, 18, 13, LOW + 3, 18, "tinted_glass")
d.set(12, LOW + 2, 18, "glass")
for x in range(10, 15):
    d.box(x, LOW + 1, 19, x, LOW + 3, 20, "white_wool")
d.set(12, LOW + 2, 19, "amethyst_cluster[facing=up]")
d.set(12, LOW + 3, 19, "ochre_froglight[axis=y]")
d.loot(14, LOW + 1, 16, "vault", "west")
d.set(10, LOW + 1, 16, "orange_candle[candles=1,lit=true]")
d.loot(18, LOW + 1, 7, "home", "west")

# ---- Outside, too, one walks softly
for z in range(17, 21):
    d.set(DOOR - 1, 0, z, "grass") if d.get(DOOR - 1, 1, z) is None else None
    d.set(DOOR + 2, 0, z, "grass") if d.get(DOOR + 2, 1, z) is None else None
garden(d, {(x, z) for x in list(range(0, 9)) + list(range(13, 21)) for z in range(12, 21) if d.get(x, 1, z) is None}, 0, 7)
for x, z in ((2, 18), (18, 18)):                    # stones wrapped in moss
    d.set(x, 1, z, "moss_block")
    d.set(x, 2, z, "moss_carpet")
overgrow(d, 8, 27, 9, 2)
d.save()
