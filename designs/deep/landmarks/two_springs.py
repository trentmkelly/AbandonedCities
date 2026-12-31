"""Baths on a hot spring and a cold one, under a shell that stands open to the south.

  Shell    a scallop on its edge, whose lip hangs over half of the water
  Basins   high at the back the one for kings; a hot one on the left and a cold one on the right; the wide one of the people, where both
           meet in a spiral; and at the street, with a ramp, the one for horses
  Stalks   two flowers of glass. The cold one is open, and swallows. The hot one is shut, and can only be entered from below
  Below    the cistern in which the cold water ends and the hot water begins, and behind it, dry, the warm room for the winter
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../monuments"))
from kit import Design, family, neighbours, slab, split, stairs
from sculpt import both, carve, egg, limb, minus, np, turned_on_lathe, union

S = 27
d = Design("two_springs", "The two springs", type="inner", size=S, world="deep")
C, M = 13, 13.5
COPPER, METAL, CARVED = "waxed_cut_copper", "waxed_copper_block", "waxed_chiseled_copper"
LIGHT, PEARL = "sea_lantern", "pearlescent_froglight"
HOT, COLD, PIPE = 3, 23, 18                                        # x of the two stalks, and their z

# ---------------------------------------------------------------------------- The shell

LIP = 14.0                                                         # z of the opening, at the ground
RIBS = 9


def shell_at(x, y, z):
    """How far out this is (1 is the shell), the wave of the ribs (1 on a rib, -1 in a groove), and the distance behind the lip."""
    dx, dy, dz = (x - M) / 12.1, (y - 1) / 14.0, np.minimum(z - LIP + 1.0, 0) / 11.9
    turn = np.arctan2(np.maximum(dy, 0), dx) / np.pi               # 0 in the east, 1 in the west
    wave = np.cos(turn * RIBS * 2 * np.pi + np.pi * RIBS)
    return np.sqrt(dx ** 2 + dy ** 2 + dz ** 2), wave, LIP + .3 * (y - 1) + .9 * wave - z


def shell(x, y, z):
    out, wave, behind = shell_at(x, y, z)
    fine = np.clip((LIP - z) / 12, 0, 1)                           # The ribs run together at the hinge
    r = 1 + .035 * wave * np.clip(1.25 - 1.8 * fine, 0, 1)
    return np.maximum.reduce([(out - r) * 12, (r - out) * 12 - 1.15, -behind, .9 - y])


def grooves(x, y, z):
    _, wave, behind = shell_at(x, y, z)
    return np.maximum.reduce([shell(x, y, z), wave + .72, 2.2 - behind, behind - 7.5, 3.5 - y])


def lip(x, y, z):
    _, _, behind = shell_at(x, y, z)
    return np.maximum(shell(x, y, z), behind - 1.1)


# ---------------------------------------------------------------------------- Basins

def bowl(cx, cz, radius, foot, floor, rim, narrow=.62):
    """A round dish that widens from its foot; the floor inside is on this layer."""
    middle = (cx + .5, 0, cz + .5)
    tall = rim - foot
    outside = turned_on_lathe(middle, [(foot, radius * narrow), (foot + tall * .35, radius * .8), (foot + tall * .7, radius * .96), (rim, radius)])
    return minus(outside, turned_on_lathe(middle, [(floor + 1, radius - 1.9), (floor + 1.6, radius - 1.2), (rim + 1, radius - .95)]))


PEOPLE = (13, 16, 6.6)
KINGS = (13, 7, 3.6)
WARM, COOL = (5, 11, 3.6), (21, 11, 3.6)
bowls = [(bowl(*PEOPLE, 0, 1, 3.5, .9), "trim"), (bowl(*WARM, 1, 4, 6, .5), "trim"), (bowl(*COOL, 1, 4, 6, .5), "trim"), (bowl(*KINGS, 6, 6, 8.5, .7), COPPER)]
carve(d, [(shell, "wall"), (grooves, "light_blue_stained_glass"), (lip, "trim")], 1, 17, only_full=("wall", "light_blue_stained_glass"))


def indoors(x, z, y=3):
    return float(shell_at(np.array(x + .5), np.array(y + .5), np.array(z + .5))[0]) < .97


# The terrace of the kings, which is the roof of the warm room
for x in range(S):
    for z in range(1, 12):
        away = math.hypot(x - PEOPLE[0], z - PEOPLE[1])
        if away > 6.6 and z <= 10 and indoors(x, z, 2):
            for y in range(1, 6):
                if d.get(x, y, z) is None and indoors(x, z, y):
                    d.set(x, y, z, "accent" if y < 5 else "floor")
INSIDE = lambda x, y, z: np.where(z < LIP - 1, shell_at(x, y, z)[0] * 12 - 12.2, -1)
carve(d, [(both(shape, INSIDE), material) for shape, material in bowls], 1, 10)
carve(d, [(shell, "wall"), (grooves, "light_blue_stained_glass"), (lip, "trim")], 1, 17, only_full=("wall", "light_blue_stained_glass"))

# ---------------------------------------------------------------------------- What the basins are lined with

def lining(cx, cz, radius, y, pick):
    for x in range(S):
        for z in range(S):
            r = math.hypot(x - cx, z - cz)
            if r <= radius and d.get(x, y, z) is not None:
                turn = math.atan2(x - cx, z - cz) / (2 * math.pi) % 1
                d.set(x, y, z, pick(r, turn, x, z))


def spiral(r, turn, x, z):
    """Copper from the hot side and blue from the cold one, twisted around each other."""
    if r < .8:
        return LIGHT
    arm = (turn * 2 + r * .3 + .5) % 2
    return METAL if arm < .62 else "blue_ice" if 1 <= arm < 1.62 else "smooth_quartz"


lining(PEOPLE[0], PEOPLE[1], 5.2, 1, spiral)
lining(WARM[0], WARM[1], 2.3, 4, lambda r, t, x, z: PEARL if r < .5 else "orange_stained_glass" if r < 1.5 else METAL)
lining(WARM[0], WARM[1], 1.5, 3, lambda r, t, x, z: "magma_block")
lining(COOL[0], COOL[1], 2.3, 4, lambda r, t, x, z: LIGHT if r < .5 else "light_blue_stained_glass" if r < 1.5 else "packed_ice")
lining(COOL[0], COOL[1], 1.5, 3, lambda r, t, x, z: "blue_ice")
lining(KINGS[0], KINGS[1], 2.4, 6, lambda r, t, x, z: LIGHT if r < .5 else "amethyst_block" if r < 1.5 else CARVED)
for x in (5, 21):                                                  # Where the small ones run over into the wide one
    side = 1 if x < C else -1
    for i in (2, 3, 4):
        for z in (13, 14):
            if (d.get(x + side * i, 6, z) or d.get(x + side * i, 5, z)) and math.dist((x + side * i, z), PEOPLE[:2]) > 5.6:
                d.clear(x + side * i, 5, z, x + side * i, 6, z)
d.clear(12, 8, 10, 14, 8, 10)                                      # The basin of the kings has a spout
for x in (12, 13, 14):
    d.set(x, 7, 11, stairs("waxed_cut_copper", "north", top=True)) if d.get(x, 7, 10) else None

# Steps from the street into the wide basin, and on both sides of it up to the terrace
for step, z in ((1, 23), (2, 22)):
    d.box(11, step, z, 15, step, z, stairs("trim", "north"))
    if step == 2:
        d.box(11, 1, z, 15, 1, z, "trim")
d.clear(12, 3, 20, 14, 3, 22)
d.box(12, 2, 21, 14, 2, 22, "trim")
d.box(12, 2, 20, 14, 2, 20, stairs("trim", "south"))
for x in (9, 16):                                                  # From the wide basin up to the terrace
    for y, z in ((4, 11), (3, 12), (2, 13)):
        d.clear(x, y, z, x + 1, y + 3, z)
        d.box(x, 1, z, x + 1, y - 1, z, "trim")
        d.box(x, y, z, x + 1, y, z, stairs("trim", "north"))
    d.box(x, 5, 10, x + 1, 5, 10, "floor")

# ---------------------------------------------------------------------------- For the horses

for x in range(1, 26):
    for z in range(23, 26):
        if 10 <= x <= 16:
            continue
        deep = -1 if x in (1, 2, 9, 17, 24, 25) else -2
        end = x in (1, 9, 17, 25)
        d.set(x, deep - 1, z, "paving_2" if (x + z) % 2 else "accent")
        if not end:
            d.dig(x, deep, z, x, 0, z)
        else:
            d.dig(x, 0, z, x, 0, z)
            d.set(x, -1, z, stairs("trim", "west" if x in (1, 17) else "east"))
        for edge in (22, 26):
            d.box(x, deep, edge, x, -1, edge, "foundation")
            d.set(x, 0, edge, METAL if x % 4 == 1 else "trim")
for x in (0, 10, 16, 26):
    d.box(x, -3, 22, x, 0, 26, lambda x, y, z: "trim" if y == 0 else "foundation")


def horse(x):
    """It has wings, and wades out of the trough."""
    body = union(egg((x, 4.3, 21.6), (1.05, 1.15, 2.1)), limb((x, 4.7, 22.8), (x, 7.0, 24.2), 1.0, .72), limb((x, 7.1, 24.2), (x, 6.3, 25.6), .72, .5),
                 limb((x, 4.6, 20.2), (x, 2.2, 19.3), .5, .4),
                 *(limb((x + side * .6, 3.8, z1), (x + side * .7, -.5, z2), .55, .42) for side, z1, z2 in ((1, 22.8, 23.0), (-1, 20.4, 20.0), (1, 20.4, 20.6))),
                 limb((x - .6, 3.8, 23.0), (x - .7, 3.0, 24.6), .5, .45), limb((x - .7, 3.0, 24.6), (x - .7, 1.6, 24.3), .45, .4))
    wings = union(*(limb((x + side * (.9 + k * .28), 5.0 + k * .5, 22.2 - k * .3), (x + side * (1.5 + k * .55), 7.2 + k * .8, 20.4 - k * .5), .5, .42)
                    for side in (-1, 1) for k in range(4)))
    carve(d, [(wings, "roof"), (body, "trim")], -1, 11, keep=False)


for x in (6.5, 20.5):
    horse(x)

# ---------------------------------------------------------------------------- The cistern, where one spring ends and the other begins

LOW = -11
for x in range(S):
    for z in range(9, 26):
        k = ((x - C) / 8.6) ** 2 + ((z - 18) / 6.4) ** 2
        for y in range(LOW - 1, -2):
            roof = -4 if k < .7 else -5
            if k <= 1 and LOW < y <= roof:
                d.set(x, y, z, "water")
            elif k <= 1.42 and z <= 25 and not (y == -3 and k > 1.1):
                d.set(x, y, z, ("floor" if (x + z) % 3 else "accent") if y == LOW else "foundation" if y < LOW else "accent")
for x in (8, 18):                                                  # Columns, square and far apart
    for z in (15, 21):
        d.box(x, LOW + 1, z, x + (x < C), -4, z + (z < 18), "trim")
        d.box(x, -7, z, x + (x < C), -7, z + (z < 18), LIGHT if x < C else "blue_ice")
for x1, x2 in ((HOT, 5), (21, COLD)):                              # The mouths of both stalks
    for x in range(x1 - (x1 == 21), x2 + 1 + (x2 == 5)):
        for y in range(LOW, -6):
            for z in range(16, 21):
                if 17 <= z <= 19 and LOW < y < -7:
                    d.set(x, y, z, "water")
                elif d.get(x, y, z) != "water":
                    d.set(x, y, z, "accent")
d.loot(C, LOW + 2, 23, "workshop", "north")
d.box(12, LOW + 1, 23, 14, LOW + 1, 23, "trim")
d.life(13, -7, 18, "guardian")
d.dig(12, LOW + 1, 6, 14, -8, 13)                                  # A passage north, to the warm room
for x in (11, 15):
    d.box(x, LOW, 5, x, -7, 12, "accent")
d.box(11, LOW, 5, 15, LOW, 12, "floor")
d.box(11, -7, 7, 15, -7, 12, "accent")
d.box(11, LOW, 4, 15, 0, 4, "accent")
d.box(11, -7, 4, 15, 0, 8, lambda x, y, z: "water" if 12 <= x <= 14 and 5 <= z <= 6 else "accent")
d.box(12, LOW + 1, 5, 14, -8, 5, "water")
d.set(13, LOW, 6, PEARL)
for x, z in ((13, 18), (12, 18), (13, 19), (12, 19)):              # The drain of the wide basin
    d.dig(x, -3, z, x, 1, z)
    d.blocks.pop((x, 1, z), None)
for x in range(11, 15):
    for z in range(17, 21):
        for y in (-3, -2, -1):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "accent")

# ---------------------------------------------------------------------------- The stalks

for x0, top, glass in ((HOT, 11, "orange_stained_glass"), (COLD, 7, "light_blue_stained_glass")):
    for x in range(x0 - 3, x0 + 4):
        for z in range(PIPE - 3, PIPE + 4):
            r = math.hypot(x - x0, z - PIPE)
            for y in range(LOW, top + 1):
                mouth = y < -7 and (x > x0 if x0 == HOT else x < x0)
                if r < .5 or r <= 1.5 and y < -6:
                    d.set(x, y, z, "water")
                elif r <= 1.5 or r <= 2.6 and y < 2:
                    if not (mouth and abs(z - PIPE) < 2):
                        d.set(x, y, z, "accent" if y < 0 else "trim" if y < 2 else COPPER if y == 2 or (y - 1) % 5 == 0 else glass)
                elif r <= 2.1 and y > 2 and (y - 1) % 5 == 0:
                    d.set(x, y, z, COPPER)
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(x0 + dx, LOW, PIPE + dz, "soul_sand" if x0 == HOT else "magma_block")
        d.set(x0 + dx, LOW - 1, PIPE + dz, "foundation")


def flower(x0, foot, tall, wide, petals, closed, low, high):
    """A cup on a stalk whose rim is cut into petals; a closed one tapers to a point."""
    def field(x, y, z):
        dx, dz, h = x - x0 - .5, z - PIPE - .5, (y - foot) / tall
        r, turn = np.hypot(dx, dz), np.arctan2(dx, dz)
        out = np.interp(h, (0, .25, .5, .8, 1), (1.6, 3.0, 3.45, 2.5, .5) if closed else (1.6, 2.1, 2.8, 3.3, 3.5))
        crest = foot + tall * (1 if closed else .84 + .16 * np.cos(turn * petals))
        return np.maximum.reduce([r - out, out - 1.05 - r, y - crest, foot - y])
    return field


bud = flower(HOT, 12, 7.4, 3.4, 4, True, 0, 0)
carve(d, [(bud, "pink_stained_glass"), (lambda x, y, z: np.maximum(bud(x, y, z), np.abs(np.sin(2 * np.arctan2(x - HOT - .5, z - PIPE - .5))) - .42), COPPER)], 12, 20,
      only_full=("pink_stained_glass",))
cup = flower(COLD, 7, 5.6, 3.4, 4, False, 0, 0)
carve(d, [(cup, "light_blue_stained_glass"), (lambda x, y, z: np.maximum(cup(x, y, z), np.abs(np.sin(2 * np.arctan2(x - COLD - .5, z - PIPE - .5))) - .3 + 9 * (y > 10)), COPPER)], 7, 13,
      only_full=("light_blue_stained_glass",))
d.clear(COLD, 7, PIPE, COLD, 13, PIPE)
for x in range(HOT - 2, HOT + 3):                                  # The floor of the bud, with a way out that few will see from outside
    for z in range(PIPE - 2, PIPE + 3):
        if (x, z) != (HOT, PIPE) and math.hypot(x - HOT, z - PIPE) <= 2.3:
            d.set(x, 13, z, COPPER)
d.clear(HOT, 12, PIPE, HOT, 18, PIPE)
d.clear(HOT + 1, 12, PIPE + 1, HOT + 1, 12, PIPE + 1)
d.set(HOT + 1, 13, PIPE + 1, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
d.loot(HOT, 14, PIPE - 1, "vault", "south")
d.clear(HOT, 15, PIPE - 1, HOT, 15, PIPE - 1)
d.set(HOT - 1, 14, PIPE + 1, "amethyst_cluster[facing=up]")
d.set(HOT - 2, 14, PIPE, "amethyst_cluster[facing=up]")
d.set(HOT, 19, PIPE, PEARL)

# ---------------------------------------------------------------------------- The warm room

for x in range(S):
    for z in range(3, 10):
        away = math.hypot(x - PEOPLE[0], z - PEOPLE[1])
        if away > 8 and indoors(x, z, 1) and indoors(x, z - 1, 4) and 6 <= x <= 20 and math.dist((x, z), WARM[:2]) > 3.4 and math.dist((x, z), COOL[:2]) > 3.4:
            d.box(x, 1, z, x, 4, z, "air")
            if d.get(x, 0, z) != "water":
                ring = max(abs(x - C) - 1, abs(z - 5.5) - .5)
                d.set(x, 0, z, METAL if ring <= 1 else "orange_stained_glass" if (x * 2 + z) % 5 == 0 else "smooth_quartz")
                if (x * 2 + z) % 5 == 0 and ring > 1:
                    d.set(x, -1, z, "magma_block")
                    d.set(x, -2, z, "foundation")
AIR = [at for at, block in d.blocks.items() if block == "air"]
for at in AIR:
    for beside in neighbours(at)[:5]:
        block = d.get(*beside)
        if block is None or block == "water" or block != "air" and family(split(block)[0]) != "full":
            d.set(*beside, "wall" if beside[1] < 5 else "floor")

FURNITURE = {
    # The west end: lying down
    (8, 5): stairs("smooth_quartz", "west"), (9, 5): slab("smooth_quartz"), (8, 7): stairs("smooth_quartz", "west"), (9, 7): slab("smooth_quartz"), (7, 6): "white_wool",
    (6, 5): "moss_block", (6, 7): "moss_block", (7, 8): "smooth_basalt", (8, 8): "smooth_basalt", (9, 8): slab("smooth_quartz"),
    # The east end: a meal that nobody finished
    (17, 6): slab("warped", top=True), (18, 6): slab("warped", top=True), (17, 5): stairs("warped", "north"), (18, 5): stairs("warped", "north"),
    (17, 7): stairs("warped", "south"), (18, 7): stairs("warped", "south"), (20, 6): "moss_block", (20, 7): "decorated_pot[facing=west]", (19, 8): "barrel[facing=west]",
    (10, 4): "moss_block", (16, 4): "moss_block", (17, 8): "water_cauldron[level=3]"}
ON_TOP = {(7, 6): "white_carpet", (6, 5): "azalea", (6, 7): "potted_fern", (7, 8): "candle[candles=3,lit=true]", (8, 8): "candle[candles=1,lit=true]", (17, 6): "cake[bites=2]",
          (18, 6): "candle[candles=2,lit=true]", (20, 6): "flowering_azalea", (10, 4): "fern", (16, 4): "azalea", (19, 8): "potted_blue_orchid"}
for level, things in ((1, FURNITURE), (2, ON_TOP)):
    for (x, z), block in things.items():
        if d.get(x, level, z) != "air":
            raise SystemExit(f"no room for {block} at {x},{level},{z}: {d.get(x, level, z)}")
        d.set(x, level, z, block)
d.loot(13, 1, 3, "home", "south")
for x, z in ((8, 6), (18, 6), (13, 8), (11, 4), (15, 4)):
    if d.get(x, 4, z) == "air":
        d.set(x, 5, z, PEARL)
for x in range(6, 21):
    for z in range(3, 10):
        if d.get(x, 1, z) == "air" and d.get(x, 0, z) == "smooth_quartz" and (x in (10, 16) or z == 8 and 10 < x < 16):
            d.set(x, 1, z, "orange_carpet")
spots = [(x, z) for z in range(4, 10) for x in (9, 8, 17, 18) if d.get(x, 5, z) and not any(d.get(x, y, z) for y in (6, 7)) and not d.get(x, 6, z + 1)]
d.loot(spots[0][0], 6, spots[0][1], "temple", "south")

for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) is None:
            r = math.hypot(x - PEOPLE[0], z - PEOPLE[1])
            d.set(x, 0, z, "paving_2" if 7.4 < r < 8.4 else "paving")

d.save()
