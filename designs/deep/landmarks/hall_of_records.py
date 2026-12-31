import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
from kit import Design, stairs, slab, log
from sculpt import *

# A closed eye on the sea bed. Under its lid a shaft goes down past three rings of crystals that remember everything.
S = 27
d = Design("hall_of_records", "Hall of records", type="inner", size=S, world="deep")
C, M = 13, 13.5
COPPER, PLATE, SEAL = "waxed_cut_copper", "waxed_copper_block", "waxed_chiseled_copper"
SHAFT, OUT = 5.4, 10.5     # radius of the shaft, and of the galleries
FLOORS = (0, -4, -8)
r_of = lambda x, z: math.hypot(x - C, z - C)
a_of = lambda x, z: math.degrees(math.atan2(z - C, x - C)) % 360      # 0 east, 90 south, 180 west, 270 north
CELL = lambda x, z: 236 < a_of(x, z) < 304                             # where the dry room lies, in the north


def disc(y, r2, block, r1=-1.0):
    for x in range(S):
        for z in range(S):
            if r1 < r_of(x, z) <= r2:
                d.set(x, y, z, block)


# ---- Outside: one band that winds up around the dome like the shell of a nautilus, from its mouth to the pupil of the eye
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        d.set(x, 0, z, "paving_2" if r > 15 else "paving" if r > 14 else "trim")

RIM, WIDE, RISE = 12.35, 3.3, 2.3


def whorl(x, z):
    """(height, distance to the outer edge of the band) of the shell above this place."""
    r = r_of(x, z)
    turn = (a_of(x, z) - 118) % 360 / 360
    at = (RIM - r) / WIDE
    n = math.floor(at - turn)
    if n < 0:
        return 4.0, RIM - r
    return round((4.0 + RISE * (n + turn + 0.35)) * 2) / 2, (at - turn - n) * WIDE


for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        if r > RIM:
            continue
        high, inward = whorl(x, z)
        high = min(high, 9.0)
        top = math.floor(high)
        for y in range(1 if r > OUT + 1.05 else max(4, top - 3), top + 1):
            d.set(x, y, z, "roof" if inward < 0.95 and y == top else "wall")
        if high > top:
            d.set(x, top + 1, z, slab("roof" if inward < 0.95 else "trim"))
        elif WIDE - inward < 1.0 and r > 5.5:
            d.set(x, top, z, "sea_lantern")
        if r > RIM - 1:
            d.set(x, 1, z, "foundation")
            d.set(x, 2, z, "waxed_copper_block" if int(a_of(x, z) / 3) % 5 == 0 else "sea_lantern")
# The pupil: dark glass in a ring of light, a little sunk
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        if r <= 4.5:
            d.clear(x, 5, z, x, 16, z)
            if r > 3.5:
                d.box(x, 7, z, x, 9, z, "waxed_copper_block")
                d.set(x, 10, z, slab(COPPER))
            else:
                d.set(x, 9, z, "sea_lantern" if r > 2.5 else "tinted_glass")

# ---- Below: three rings of galleries around a shaft
disc(0, SHAFT, "water")
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        if r <= 12.6:
            for y in range(-12, 0):
                d.set(x, y, z, "wall" if r > OUT else "water")
        for f in FLOORS:
            if SHAFT < r <= OUT:
                d.set(x, f, z, "sea_lantern" if r < SHAFT + 1 and int(a_of(x, z) / 10) % 3 == 0 else COPPER if r < SHAFT + 1 else "smooth_quartz" if f == 0 else "polished_calcite" if f == -4 else "polished_deepslate")

GLASS = {0: ["white_stained_glass", "light_blue_stained_glass", "light_blue_stained_glass"], -4: ["light_blue_stained_glass", "cyan_stained_glass", "blue_stained_glass"],
         -8: ["purple_stained_glass", "magenta_stained_glass", "purple_stained_glass"]}
DARK = {0: 0.08, -4: 0.2, -8: 0.4}


def memory(f):
    """One socket. The deeper down, the more of them have gone dark."""
    n = d.random.random()
    return "tinted_glass" if n < DARK[f] else "amethyst_block" if n < DARK[f] + 0.25 else d.random.choice(GLASS[f])


ENTRY = lambda x, z: abs(x - C) <= 2 and z > C
for f in FLOORS:
    for x in range(S):
        for z in range(S):
            r, a = r_of(x, z), a_of(x, z)
            if f == -4 and CELL(x, z):
                continue
            if OUT < r <= OUT + 1.05 and not (f == 0 and ENTRY(x, z)):
                pier = int(a / 7.5 + 0.5) % 4 == 0
                for up in (1, 2, 3):
                    block = SEAL if pier else memory(f)
                    d.set(x, f + up, z, block)
                    if not pier and "stained" in block:
                        # The light behind the crystal
                        for bx, bz in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                            if r_of(bx, bz) > max(r, OUT + 1.05) and r_of(bx, bz) <= 12.6 and (f < 0):
                                d.set(bx, f + up, bz, "sea_lantern")


def stack(f, angle):
    """Shelves of crystals that stand out from the wall like the spokes of a wheel."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for x in range(S):
        for z in range(S):
            along, beside = (x - C) * c + (z - C) * s, abs(-(x - C) * s + (z - C) * c)
            if 7.6 < along and r_of(x, z) <= OUT and beside <= 0.56:
                for up in (1, 2, 3):
                    end = along < 8.6
                    d.set(x, f + up, z, (COPPER if up != 2 else "waxed_copper_bulb[lit=true]") if end else memory(f))


for f in FLOORS:
    for angle in range(15, 360, 30):
        if f == 0 and angle in (75, 105) or f == -4 and angle in (255, 285):
            continue
        stack(f, angle)


def spot(angle, r):
    return round(C + r * math.cos(math.radians(angle))), round(C + r * math.sin(math.radians(angle)))


def outward(angle):
    return ["east", "south", "west", "north"][int(((angle + 45) % 360) // 90)]


def desk(f, angle):
    """A place to read: a crystal on a table, a lens above it, a seat before it."""
    side = outward(angle)
    x, z = spot(angle, 9.7)
    dx, dz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[side]
    d.set(x, f + 1, z, "smooth_quartz")
    d.set(x, f + 2, z, "amethyst_cluster[facing=up]")
    d.set(x, f + 3, z, "white_stained_glass")
    for w in (-1, 1):
        at = x + w * dz, z + w * dx
        if d.get(at[0], f + 1, at[1]) in (None, "water"):
            d.set(at[0], f + 1, at[1], slab("smooth_quartz", top=True))
            d.set(at[0], f + 3, at[1], "waxed_copper_grate")
    at = x - 2 * dx, z - 2 * dz
    d.set(at[0], f + 1, at[1], stairs("smooth_quartz", {"east": "west", "west": "east", "north": "south", "south": "north"}[side]))


for f, angles in ((0, (0, 180, 330, 240)), (-4, (0, 60, 150)), (-8, (30, 120, 180, 330))):
    for angle in angles:
        desk(f, angle)


def chest(f, angle, table):
    x, z = spot(angle, 9.8)
    d.loot(x, f + 1, z, table, {"east": "west", "west": "east", "north": "south", "south": "north"}[outward(angle)])


chest(0, 300, "records")
chest(-4, 120, "records")
chest(-8, 60, "records")

# Steps wind down along the edge of the shaft
for start, f in ((10, 0), (190, -4)):
    for x in range(S):
        for z in range(S):
            if 4.0 < r_of(x, z) <= SHAFT:
                turn = (a_of(x, z) - start) % 360
                if turn < 96:
                    half = int(turn / 96 * 8)
                    d.set(x, f - half // 2 if half % 2 == 0 else f - half // 2, z, slab("trim", top=half % 2 == 0))

# ---- The great crystal that hangs in the shaft from the pupil of the eye
spindle = [(-5.4, 0.2), (-4.4, 0.6), (-1, 1.5), (2, 2.1), (4.5, 1.5), (8.8, 0.8)]
for x in range(C - 3, C + 4):
    for z in range(C - 3, C + 4):
        for y in range(-6, 9):
            u, v = abs(x - C), abs(z - C)
            facet = max(u, v, (u + v) * 0.72)
            wide = float(np.interp(y, [h for h, _ in spindle], [r for _, r in spindle]))
            if facet <= wide:
                d.set(x, y, z, "sea_lantern" if u + v == 0 and y > -4 else "amethyst_block" if u * v == 0 and u + v > 1.5 or y > 6 else "purple_stained_glass" if y < -1 else "magenta_stained_glass" if y < 2 else "light_blue_stained_glass")
d.set(C, -6, C, "amethyst_cluster[facing=down]")
for x, z in ((C - 2, C), (C + 2, C), (C, C - 2), (C, C + 2)):
    d.box(x, 6, z, x, 8, z, COPPER)
    d.set(x, 5, z, "waxed_lightning_rod[facing=down]")

# ---- The seal, and what it kept shut. Somebody has pushed it aside
disc(-8, SHAFT, lambda x, y, z: "sea_lantern" if 4.2 < r_of(x, z) and int(a_of(x, z) / 15) % 4 == 0 else "polished_blackstone" if r_of(x, z) > 3.6 else SEAL)
disc(-8, 2.8, "water")
for x in range(S):
    for z in range(S):
        r = math.hypot(x - 15.4, z - 11.4)
        if r <= 3.3:
            d.set(x, -7, z, "gold_block" if r < 0.8 else COPPER if r < 1.6 else SEAL if r < 2.5 else "polished_blackstone")

ROOM = 7.6
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        if r <= 12.6:
            d.set(x, -12, z, "polished_blackstone")
        for y in (-11, -10, -9):
            if ROOM < r <= 12.6:
                d.set(x, y, z, "crying_obsidian" if (x * 7 + z * 13 + y * 5) % 11 == 0 else "polished_blackstone_bricks")
# On its floor lies a city of rings, with a crack right through it
for x in range(S):
    for z in range(S):
        r = r_of(x, z)
        crack = abs((x - C) * 0.8 + (z - C) * 0.6 + 0.9 * math.sin((x - z) * 1.1)) < 0.75
        if r <= 5.6:
            d.set(x, -12, z, "crying_obsidian" if crack else "blue_ice" if int(r + 0.4) % 2 else "sea_lantern" if r < 1 else "polished_blackstone")
            if not crack and int(r + 0.4) % 2 == 0:
                d.set(x, -11, z, slab({0: "smooth_quartz", 2: "smooth_quartz", 4: "red_nether_brick"}[int(r + 0.4)]) if r > 0.5 else "end_rod[facing=up]")
# Behind a screen in the north, the thing itself
d.box(10, -11, 6, 16, -9, 6, "water")
d.box(11, -11, 7, 15, -9, 7, "polished_blackstone_bricks")
d.box(12, -11, 2, 14, -9, 5, "water")
d.box(12, -11, 1, 14, -9, 1, "crying_obsidian")
d.set(13, -9, 1, "sea_lantern")
d.loot(13, -11, 2, "vault", "south")

# ---- A room that kept its air: lit, green, and behind glass. The way in is through its floor, from the ring below
room = {(x, z) for x in range(S) for z in range(S) if 6.4 < r_of(x, z) <= OUT and 242 < a_of(x, z) < 298}
for x in range(S):
    for z in range(S):
        near = any((x + i, z + j) in room for i in (-1, 0, 1) for j in (-1, 0, 1))
        if (x, z) in room:
            d.box(x, -3, z, x, -1, z, "air")
            d.set(x, -4, z, "moss_block" if x > 12 else "smooth_quartz")
            d.set(x, 0, z, "sea_lantern" if (x + 2 * z) % 5 == 0 else "smooth_quartz")
        elif near:
            glass = r_of(x, z) <= 6.4 and abs(x - C) < 4
            d.box(x, -3, z, x, -1, z, "light_blue_stained_glass" if glass else "smooth_quartz")
            d.box(x, -4, z, x, -4, z, "smooth_quartz")
            d.set(x, 0, z, "trim")
d.box(12, -4, 4, 13, -4, 5, "water")

d.bed(11, -3, 3, "west", "cyan")
d.set(12, -3, 3, "smooth_quartz")
d.set(12, -2, 3, "white_candle[candles=3,lit=true]")
d.set(9, -3, 5, "lectern[facing=east]")
d.set(9, -3, 6, "potted_blue_orchid")
d.set(10, -3, 4, "light_blue_carpet")
d.set(11, -3, 4, "light_blue_carpet")
d.set(14, -3, 3, "azalea")
d.set(16, -3, 5, "flowering_azalea")
d.set(15, -3, 4, "fern")
d.set(16, -3, 4, "allium")
d.set(14, -3, 5, "moss_carpet")
d.set(15, -3, 6, "blue_orchid")
d.set(13, -3, 3, "fern")
d.loot(16, -3, 3, "home", "south")

# ---- The way in: one slit under a heavy brow
d.box(11, 1, 20, 15, 3, 26, "water")
for x in range(7, 20):
    for y in range(1, 8):
        for z in range(22, 27):
            u = abs(x - C)
            lean = (y - 1) * 0.45
            if (u / 5.6) ** 2.4 + ((y - .5) / 6.3) ** 2.4 <= 1 and z <= 26.2 - lean:
                front = z + 1 > 26.2 - lean
                d.set(x, y, z, "waxed_cut_copper" if u <= 3 and y <= 4 and front else "wall")
d.box(11, 1, 20, 15, 3, 26, "water")
d.box(11, 4, 20, 15, 4, 24, lambda x, y, z: "sea_lantern" if x == 13 else "waxed_copper_block")
for x in (10, 16):
    d.box(x, 1, 20, x, 3, 25, lambda a, y, z: "sea_lantern" if y == 2 and z % 2 else "waxed_copper_block")
d.box(11, 0, 20, 15, 0, 26, lambda x, y, z: "sea_lantern" if x == 13 and z % 2 else "waxed_cut_copper")

# No crystal shows on the outside
for x in range(S):
    for z in range(S):
        if OUT < r_of(x, z) <= RIM and any(r_of(*at) > RIM for at in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))):
            for y in (1, 2, 3):
                if "glass" in (d.get(x, y, z) or "") or d.get(x, y, z) in ("amethyst_block", SEAL):
                    d.set(x, y, z, "foundation" if y == 1 else "sea_lantern" if y == 2 else "wall")

# Four styluses of crystal, as if the ground had been written with them
for x, z, tall in ((2, 2, 11), (24, 2, 7), (2, 24, 6), (24, 24, 9)):
    d.box(x - 1, 1, z - 1, x + 1, 1, z + 1, "waxed_cut_copper")
    for side, (dx, dz) in {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}.items():
        d.box(x + dx, 2, z + dz, x + dx, tall // 2 + (dx + 2 * dz), z + dz, "purple_stained_glass")
    d.box(x, 2, z, x, tall - 1, z, lambda x, y, z: "sea_lantern" if y < tall // 2 else "amethyst_block")
    d.set(x, tall, z, "amethyst_cluster[facing=up]")

d.life(17, -2, 13, "guardian")
d.life(13, -10, 19, "guardian")
# No bare earth: whatever water touches below the ground is lined
for (x, y, z), block in list(d.blocks.items()):
    if block == "water" and y < 0:
        for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)):
            if d.get(*at) is None and at[1] < 0:
                d.set(*at, "wall")
d.save()
