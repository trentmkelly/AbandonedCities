import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
from kit import Design, stairs, slab, log
from sculpt import *

# A flower with seven petals of coloured glass, and over it a great copper bowl in which the heart of the house still beats.
S = 27
d = Design("healing_temple", "House of healing", type="inner", size=S, world="deep")
C, M = 13, 13.5
COPPER, PLATE, SEAL, QUARTZ = "waxed_cut_copper", "waxed_copper_block", "waxed_chiseled_copper", "smooth_quartz"
COLOURS = ["yellow", "lime", "light_blue", "blue", "purple", "red", "orange"]      # clockwise from the south, seen from above
STEP = 360 / 7
r_of = lambda x, z: math.hypot(x - C, z - C)
a_of = lambda x, z: math.degrees(math.atan2(z - C, x - C)) % 360
AXIS = [math.radians(90 + STEP * i) for i in range(7)]
OUTER, LOBE, HALL, TALL = 8.75, 3.95, 6.6, 7.4
HEART = 17


def petal(i):
    return C + OUTER * math.cos(AXIS[i]), C + OUTER * math.sin(AXIS[i])


def local(i, x, z):
    """(outwards, sideways) from the middle of a petal."""
    c, s = math.cos(AXIS[i]), math.sin(AXIS[i])
    px, pz = petal(i)
    return (x - px) * c + (z - pz) * s, -(x - px) * s + (z - pz) * c


def in_petal(i, x, y, z):
    px, pz = petal(i)
    return y >= 0 and ((x - px) ** 2 + (z - pz) ** 2) / LOBE ** 2 + (max(0, y - 1.5) / (TALL - 1.5)) ** 2 <= 1.03


# ---- The ground: rings that spread from the house
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        d.set(x, 0, z, "paving_2" if r > 15.6 else "paving" if int(r) % 2 else "cobbles")

# ---- The hall in the middle, and its dome
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        if r <= HALL + 1:
            d.set(x, 0, z, SEAL if 3.2 < r <= 4.2 else QUARTZ if r < HALL - 0.6 else COPPER)
hall = ((1, 7.5), (2, 7.5), (3, 7.5), (4, 7.5), (5, 7.5), (6, 7.0), (7, 6.2), (8, 5.2), (9, 4.3), (10, 3.9), (11, 3.9))
for y, wide in hall:
    d.cylinder(C, y, C, wide, y, "sea_lantern" if y == 10 else "wall", inner=max(2.7, wide - 1.6 if y > 5 else HALL))

# ---- Seven petals
inside = {i: {(x, y, z) for x in range(S) for z in range(S) for y in range(1, 9) if in_petal(i, x, y, z)} for i in range(7)}
skins = {}
for i in range(7):
    colour = COLOURS[i] + "_stained_glass"
    for x, y, z in inside[i]:
        at = (x, y, z)
        skin = any(each not in inside[i] for each in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)))
        if skin and (r_of(x, z) > HALL - .4 or i == 1):
            out, side = local(i, x, z)
            rib = abs(side) < 0.6 and out > -2
            skins[at] = "wall" if y == 1 or rib else colour
for i in range(7):
    for at in inside[i]:
        if at not in skins and (r_of(at[0], at[2]) > HALL - .4 or i == 1):
            d.set(*at, "water")
for at, block in skins.items():
    d.set(*at, block)
for i in range(7):
    for x in range(S):
        for z in range(S):
            if (x, 1, z) in inside[i]:
                out, side = local(i, x, z)
                d.set(x, 0, z, "sea_lantern" if math.hypot(out, side) < 0.75 else COLOURS[i] + "_concrete" if math.hypot(out, side) < 2 else QUARTZ)

# ---- The bowl on its stem, held by seven fins that grow between the petals
bowl = [3.9, 4.4, 5.2, 5.9, 6.5, 7.0, 7.4, 7.6, 7.8]
for i, wide in enumerate(bowl):
    y = 12 + i
    hole = max(2.7, (bowl[i - 1] if i else 3.9) - 1.2)
    d.cylinder(C, y, C, wide, y, "roof", inner=hole)
    lining = "sea_lantern" if y in (13, 19) else PLATE if y % 2 else COPPER
    d.cylinder(C, y, C, hole + 1, y, lambda x, y, z: lining if all(r_of(*at) <= wide for at in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))) else None, inner=hole)
d.cylinder(C, 21, C, 8.1, 21, COPPER, inner=6.6)
d.cylinder(C, 22, C, 8.1, 22, slab(COPPER), inner=7.1)
fins = []
for i in range(7):
    a = AXIS[i] + math.radians(STEP / 2)
    fins.append(curve([(M + r * math.cos(a), y, M + r * math.sin(a)) for r, y in ((9.2, 0.5), (8.5, 5), (6.4, 9.0), (5.2, 12), (7.0, 15.5), (8.4, 18.0), (8.9, 20.0))], [.8, .65, .6, .6, .6, .62, .62], 6))
carve(d, [(union(*fins), "wall")], 1, 20, only_full=("wall",))
for i in range(7):
    a = AXIS[i] + math.radians(STEP / 2)
    x, z = math.floor(M + 8.9 * math.cos(a)), math.floor(M + 8.9 * math.sin(a))
    d.box(x, 20, z, x, 22, z, "wall")
    d.set(x, 23, z, "trim_wall")
    d.set(x, 24, z, "gold_block")

# ---- The heart: it hovers in three rings, and works
# Only the level ring counts for the game. That lets you breathe near the house, but not in half the city.
for a in range(-2, 3):
    for b in range(-2, 3):
        if max(abs(a), abs(b)) == 2:
            corner = abs(a) == abs(b)
            d.set(C + a, HEART, C + b, "sea_lantern" if a * b == 0 else "prismarine_bricks")
            if b != 0:
                metal = "waxed_copper_bulb[lit=true]" if a == 0 else "waxed_cut_copper" if corner else "waxed_copper_block"
                d.set(C + a, HEART + b, C, metal)
                d.set(C, HEART + b, C + a, metal)
d.clear(C - 1, HEART - 1, C - 1, C + 1, HEART + 1, C + 1)
d.set(C, HEART, C, "conduit")
for n in range(3, 6):
    for x, z, axis in ((n, 0, "x"), (-n, 0, "x"), (0, n, "z"), (0, -n, "z")):
        if d.get(C + x, HEART, C + z) is None:
            d.set(C + x, HEART, C + z, f"waxed_copper_chain[axis={axis}]")

# ---- The way in, through the yellow petal
d.box(11, 1, 23, 15, 5, 26, lambda x, y, z: SEAL if d.get(x, y, z) and (x in (11, 15) or y == 5) else None)
d.box(11, 1, 25, 15, 5, 25, SEAL)
d.box(12, 1, 23, 14, 4, 26, "water")
d.set(13, 5, 25, "ochre_froglight")
d.box(12, 0, 24, 14, 0, 26, lambda x, y, z: "ochre_froglight" if x == 13 and z % 2 == 0 else COPPER)

# ---- Seven beds of light between the petals, around a basin without a bottom
for i in range(7):
    a = AXIS[i] + math.radians(STEP / 2)
    x, z = round(C + 6.0 * math.cos(a)), round(C + 6.0 * math.sin(a))
    dx, dz = (-1 if x > C else 1, 0) if abs(math.cos(a)) > abs(math.sin(a)) else (0, -1 if z > C else 1)
    d.set(x, 1, z, QUARTZ)
    if (x, 2, z) not in skins:
        d.set(x, 2, z, "amethyst_cluster[facing=up]")
    d.set(x + dx, 1, z + dz, "sea_lantern")
    d.set(x + 2 * dx, 1, z + 2 * dz, "sea_lantern")

d.cylinder(C, -6, C, 4.2, -1, "wall")
d.cylinder(C, -2, C, 4.2, -2, "sea_lantern", inner=3.2)
d.cylinder(C, -4, C, 4.2, -4, COPPER, inner=3.2)
d.cylinder(C, -6, C, 3.2, 0, "water")
d.cylinder(C, 1, C, 4.2, 1, slab("trim"), inner=3.2)

# ---- Under the basin: a round room, and in its middle two hands that hold a ball of light
ROOM, FLOOR = 7.2, -11
d.cylinder(C, FLOOR, C, ROOM + 1.2, -6, "wall", inner=3.2)
d.cylinder(C, FLOOR, C, ROOM, FLOOR, lambda x, y, z: COLOURS[int(((a_of(x, z) - 90 + STEP / 2) % 360) / STEP) % 7] + "_concrete" if 4.6 < r_of(x, z) < 6.2 else SEAL if r_of(x, z) < 1.6 else QUARTZ)
d.cylinder(C, FLOOR + 1, C, ROOM, -7, "water")
hands = []
for i in (-1, 1):
    wrist, palm = (M + 0.8 * i, FLOOR + 1, M + .2), (M + 1.6 * i, -8.9, M)
    hands += [limb(wrist, palm, .7, .8)] + [curve([palm, (M + 2.3 * i, -7.9, M + 1.1 * f), (M + 2.2 * i, -6.8, M + 1.3 * f)], [.5, .42, .35], 4) for f in (-1.2, 0, 1.2)]
carve(d, [(union(*hands), QUARTZ), (ball((M, -7.5, M), 1.25), "light_blue_stained_glass")], FLOOR + 1, -6, only_full=("light_blue_stained_glass",))
d.set(C, -8, C, "sea_lantern")

for i in range(7):
    c, s_ = math.cos(AXIS[i]), math.sin(AXIS[i])
    for x in range(S):
        for z in range(S):
            along, side = (x - C) * c + (z - C) * s_, abs(-(x - C) * s_ + (z - C) * c)
            if ROOM - .5 < along <= 11 and side <= 2.7:
                for y in range(-11, -5):
                    if r_of(x, z) > ROOM + 1.2 or d.get(x, y, z) is None:
                        if d.get(x, y, z) in (None, "wall"):
                            d.set(x, y, z, "wall")
for i in range(7):
    c, s_ = math.cos(AXIS[i]), math.sin(AXIS[i])
    for x in range(S):
        for z in range(S):
            along, side = (x - C) * c + (z - C) * s_, abs(-(x - C) * s_ + (z - C) * c)
            if ROOM - .5 < along <= 10.4 and r_of(x, z) > ROOM and side <= 1.3:
                back = along > 9.4
                for y in (-10, -9, -8):
                    d.set(x, y, z, COLOURS[i] + "_stained_glass" if back else "water")
                    if back:
                        bx, bz = round(x + c), round(z + s_)
                        if d.get(bx, y, bz) in (None, "wall"):
                            d.set(bx, y, bz, "sea_lantern")

# ---- The green petal kept its air: a garden under lamps. Its way in is the green niche below
px, pz = 6, 18
for x, y, z in inside[1]:
    if (x, y, z) not in skins:
        d.set(x, y, z, "air")
        if y == 1:
            d.set(x, 0, z, "moss_block")
d.box(4, -11, 17, 7, -1, 20, lambda x, y, z: "wall" if d.get(x, y, z) in (None, "wall") or y > -11 else None)
d.box(5, -10, 18, 6, 0, 19, "water")
d.box(5, -10, 17, 8, -8, 18, "water")

# ---- Above the purple niche, where the others have a ceiling, the way goes on into a geode
g = (17.6, -3.2, 4.4)
for x in range(S):
    for z in range(S):
        for y in range(-8, 0):
            r = math.sqrt((x - g[0]) ** 2 + ((y - g[1]) * 1.15) ** 2 + (z - g[2]) ** 2)
            if r <= 3.3 and y < 0:
                d.set(x, y, z, "water" if r <= 2.25 else "amethyst_block" if (x + 2 * y + z) % 7 else "pearlescent_froglight")
d.box(16, -9, 5, 17, -4, 6, "water")
for at, side in (((16, -3, 3), "south"), ((19, -4, 5), "north")):
    if d.get(*at) == "water":
        d.set(*at, "amethyst_cluster[facing=up]")
low = min(y for y in range(-8, 0) if d.get(18, y, 4) == "water")
d.loot(18, low, 4, "vault", "west")
d.set(18, 0, 4, "sea_lantern")
d.set(18, -1, 4, "sea_lantern")

# ---- What happened in the seven petals
def put(i, out, side, y, block):
    """Something at so many blocks outwards and sideways from the middle of a petal, if there is water there."""
    c, s = math.cos(AXIS[i]), math.sin(AXIS[i])
    px, pz = petal(i)
    at = round(px + out * c - side * s), y, round(pz + out * s + side * c)
    if d.get(*at) in (None, "water") and at[1] > 0:
        d.set(*at, block)
        return at


# Yellow, light: a ring of lamps to pass through
for side in (-2, 2):
    for y in (1, 2, 3):
        put(0, 0, side, y, "ochre_froglight" if y == 2 else PLATE)
# Light blue, water: a round bath under a spout, with a step around it
x, z = 4, 11
for dx, dz, side in ((0, -1, "south"), (0, 1, "north"), (-1, 0, "east"), (1, 0, "west")):
    d.set(x + dx * 2, 1, z + dz * 2, slab(QUARTZ)) if d.get(x + dx * 2, 1, z + dz * 2) in (None, "water") else None
    d.set(x + dx, 1, z + dz, stairs(QUARTZ, {"north": "south", "south": "north", "east": "west", "west": "east"}[side], top=True))
for dx in (-1, 1):
    for dz in (-1, 1):
        d.set(x + dx, 1, z + dz, slab(QUARTZ, top=True))
d.set(x, 1, z, "blue_ice")
d.set(x, 5, z, PLATE)
d.set(x, 4, z, "waxed_lightning_rod[facing=down]")
for y in (6, 7, 8):
    if (x, y, z) in inside[2] and d.get(x, y, z) in (None, "water"):
        d.set(x, y, z, "waxed_copper_chain[axis=y]")
# Blue, sleep: three couches with a lamp at the head
for bx, bz in ((7, 4), (9, 3), (11, 4)):
    for k, block in enumerate((slab(QUARTZ, top=True), "blue_ice", "blue_ice")):
        if d.get(bx, 1, bz + k) in (None, "water"):
            d.set(bx, 1, bz + k, block)
    if d.get(bx, 2, bz) in (None, "water"):
        d.set(bx, 2, bz, "end_rod[facing=up]")
# Purple, crystals: a seat inside a ring of them, each as tall as a child or a man
for n, angle in enumerate(range(20, 360, 64)):
    x, z = round(17 + 2.3 * math.cos(math.radians(angle))), round(5 + 2.3 * math.sin(math.radians(angle)))
    if d.get(x, 1, z) in (None, "water"):
        tall = 1 + n % 3
        for y in range(1, tall + 1):
            if d.get(x, y, z) in (None, "water"):
                d.set(x, y, z, "amethyst_block" if y > 1 or tall == 1 else "pearlescent_froglight")
        if d.get(x, tall + 1, z) in (None, "water"):
            d.set(x, tall + 1, z, "amethyst_cluster[facing=up]")
d.set(17, 1, 5, stairs(QUARTZ, "north"))
# Red, warmth: a bench along the wall around a glowing stone
for side in (-2, -1, 0, 1, 2):
    put(5, 2.0 - abs(side) * 0.4, side, 1, stairs(QUARTZ, "east"))
d.set(21, 1, 11, SEAL)
d.set(21, 2, 11, "shroomlight")
d.set(21, 3, 11, "waxed_copper_grate")
for side in (-3, 3):
    put(5, 0, side, 2, "waxed_copper_bulb[lit=true]")
# Orange, sound: pipes of many lengths on a frame, and bells that hang at different heights
for n, side in enumerate((-2, -1, 0, 1, 2)):
    tall = (2, 3, 4, 3, 2)[n]
    at = put(6, 2.2 - abs(side) * 0.3, side, 1, "note_block")
    if at:
        for y in range(2, tall + 1):
            if d.get(at[0], y, at[2]) in (None, "water"):
                d.set(at[0], y, at[2], "waxed_lightning_rod[facing=up]")
for (x, z), length in (((19, 17), 1), ((21, 18), 2), ((19, 19), 3)):
    top = next((y for y in range(3, 10) if d.get(x, y, z) not in (None, "water")), None)
    if top:
        for y in range(max(4, top - length), top):
            d.set(x, y, z, "waxed_copper_chain[axis=y]")
        d.set(x, max(4, top - length) - 1, z, "bell[attachment=ceiling,facing=north]")

# The green one, where somebody still seems to live
free = [(x, z) for x, y, z in inside[1] if y == 1 and (x, y, z) not in skins and (x, z) not in ((5, 18), (6, 18), (5, 19), (6, 19))]
plants = {(4, 20): "flowering_azalea", (5, 21): "fern", (3, 19): "allium", (7, 21): "azalea", (4, 17): "blue_orchid", (8, 20): "fern", (6, 21): "lily_of_the_valley", (3, 18): "fern", (6, 20): "moss_carpet",
          (7, 20): "oxeye_daisy", (4, 21): "azure_bluet"}
for (x, z), plant in plants.items():
    if (x, z) in free:
        d.set(x, 1, z, plant)
d.bed(6, 1, 16, "west", "lime")
d.set(7, 1, 16, "smooth_quartz")
d.set(7, 2, 16, "white_candle[candles=3,lit=true]")
d.loot(8, 1, 17, "home", "west")
d.set(8, 1, 18, "waxed_chiseled_copper")
d.set(8, 2, 18, "potted_flowering_azalea_bush")
for x, z in ((4, 18), (7, 19)):
    top = next(y for y in range(2, 10) if d.get(x, y, z) != "air")
    d.set(x, top - 1, z, "lantern[hanging=true]")

# ---- Chests for whoever comes: among the bells, by the baths, and in the red niche below
d.loot(18, 1, 16, "temple", "west") if d.get(18, 1, 16) in (None, "water") else None
d.loot(8, 1, 7, "workshop", "south") if d.get(8, 1, 7) in (None, "water") else None
d.loot(21, -10, 11, "temple", "west")

# ---- Four little bowls at the corners, like the great one
for x, z in ((3, 3), (23, 3), (3, 23), (23, 23)):
    d.set(x, 1, z, "wall")
    d.cylinder(x, 2, z, 1.5, 2, slab(COPPER, top=True))
    d.set(x, 2, z, "sea_lantern")
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.set(x + dx, 2, z + dz, slab(COPPER, top=True))
# No bare earth: whatever water touches below the ground is lined
for (x, y, z), block in list(d.blocks.items()):
    if block == "water" and y < 0:
        for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)):
            if d.get(*at) is None and at[1] < 0:
                d.set(*at, "amethyst_block" if at[0] > 13 and at[2] < 8 and at[1] > -8 else "wall")
d.save()
