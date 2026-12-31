"""The yard where the last ship was being built. It lies in its cradle like something that was washed up: a back, and ribs.

  West     a long house under a roof like a hull turned over: tools and parts below, and above them a floor to draw on
  Middle   the ship, 27 long, planked a little way up on one side, with a row of cabins on its only finished deck
  East     scaffolds in three storeys, and the crane with the last rib in its hook
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dock_kit import *
from kit import Design, SIDES, log, opposite, slab, stairs

S, C = 31, 16
SHORE = 26
d = Design("ship_cradle", "Ship cradle", type="dock", size=S, world="end")
CELLS = [(x, z) for x in range(S) for z in range(S)]
M = C + .5
BONE, PLANK = "bone_block", "purpur_block"

# ---------------------------------------------------------------------------- The lines of the ship
Z = [.5, 2, 4, 7, 10, 13, 16, 19, 22, 24, 26]
KEEL = [12, 5, -2.5, -7, -9.2, -10, -9.6, -7, -1.6, 3.5, 11]
WIDE = [.3, 1.6, 4.2, 6, 6.8, 7.0, 6.9, 6.4, 5.2, 3.4, 1]
HIGH = [15, 15, 16, 18.5, 20.5, 21.5, 21, 19, 16.5, 15, 14]
BELLY = 5.0


def width(y, z, off=0.0):
    """Half the width of the hull, in fractions of a block; below zero there is no hull."""
    k, w, t = np.interp(z, Z, KEEL) - off, np.interp(z, Z, WIDE) + off, np.interp(z, Z, HIGH)
    low = w * np.sqrt(np.clip(1 - (np.maximum(BELLY - y, 0) / np.maximum(BELLY - k, .5)) ** 2, 0, 1))
    up = w * (1 - .55 * (np.maximum(y - BELLY, 0) / (t - BELLY)) ** 2)
    return np.where(y < k, -1, np.where(y > t, -1, np.where(y < BELLY, low, up)))


def inside(off=0.0, at=None):
    return lambda x, y, z: np.where(np.abs(x - M) <= width(y, z if at is None else np.full_like(z, at), off), -1, 1)


def rib(at, side=0, thick=1.35, low=-20, high=40, up=0.0):
    """The rib on this row, on one side only if `side` is given, and `up` higher than where it belongs."""
    def field(x, y, z):
        y = y - up
        slim = thick - .45 * np.clip((y - BELLY) / 14, 0, 1)
        here = np.full_like(z, at + .5)
        shell = (np.abs(x - M) <= width(y, here)) & ~((np.abs(x - M) <= width(y, here) - slim) & (y > np.interp(at + .5, Z, KEEL) + thick))
        return np.where(shell & (np.abs(z - at - .5) < .5) & (y >= low) & (y <= high) & ((x - M) * side >= 0), -1, 1)
    return field


# ---------------------------------------------------------------------------- Decks around it
deck = set()
for x, z in CELLS:
    if z >= 23 or x <= 8 and z >= 4 or x >= 24 and z >= 7:
        deck.add((x, z))
for x, z in deck:
    rim = any((x + a, z + b) not in deck and 0 <= x + a < S and z + b < S for a, b in SIDES.values())
    d.set(x, 0, z, "trim" if rim else "paving_2" if z >= 23 and (x - C) % 5 == 0 else "paving" if z >= 23 else "floor")
    if z < SHORE:
        d.set(x, -1, z, "wall")
        if rim:
            for face, (a, b) in SIDES.items():
                if (x + a, z + b) not in deck and 0 <= x + a < S and 0 <= z + b < S and d.get(x + a, -1, z + b) is None:
                    d.set(x + a, -1, z + b, stairs("trim", opposite(face), top=True))

# ---------------------------------------------------------------------------- The cradle
# Three crescents hold the hull, and two arms out of the rock hold the crescents
parts = []
for at in (7, 13, 19):
    def crescent(x, y, z, at=at):
        here = np.full_like(z, at + .5)
        k = np.interp(at + .5, Z, KEEL)
        thick = 1.6 + 1.5 * np.clip((-y) / 9, 0, 1)
        out = np.abs(x - M) <= width(np.maximum(y, k - 3.2), here, 3.2)
        return np.where(out & (np.abs(x - M) > width(y, here, .9)) & (y < -.9) & (np.abs(z - at - .5) < 1.0), -1, 1)
    parts.append((crescent, "roof"))
for side in (-1, 1):
    parts.append((tusk([(M + side * 6, -18.4, 28), (M + side * 5, -16.6, 22.5), (M + side * 4, -15.0, 16), (M + side * 3.4, -13.0, 10), (M + side * 3.6, -9.0, 5), (M + side * 4.4, -4.0, 2.2), (M + side * 4.2, -.5, 1.6)], [2.4, 2.1, 1.7, 1.5, 1.2, .9, .5]), "trim"))
    # And one more under the house, and one under the scaffold
    out = -13.2 if side < 0 else 11.4
    parts.append((tusk([(M + out * .8, -17.5, 28), (M + out * .92, -12, 23), (M + out, -7, 17), (M + out, -3.6, 11), (M + out, -1.4, 6)], [2.1, 1.9, 1.5, 1.2, .8]), "trim"))
    for z, y in ((20, -9.5), (15, -5.6), (10, -3.2)):
        for to in (-2.6, 2.6):
            parts.append((sculpt.curve([(M + out, y, z + 1.5), (M + out + to * .7, y * .55, z + .2), (M + out + to, -.6, z - 1)], [.9, .7, .6]), "trim"))
carve(d, parts, -20, -1, keep=True)
for at in (7, 13, 19):
    low = min(y for y in range(-20, 0) if d.get(C, y, at))
    d.set(C, low, at, "lamp")
    d.set(C, low - 1, at, "trim_wall")
    d.set(C, low - 2, at, "end_rod[facing=down]")
# The rock is dressed where the arms come out
for x in range(S):
    low = -20 + round(3.5 * abs(math.sin((x - C) * math.pi / 9)) + abs(x - C) * .15)
    d.box(x, low, SHORE, x, -1, SHORE, "foundation" if x % 5 else "trim")
for x in (0, 5, 11, 16, 21, 27, 30):
    for z in range(23, SHORE):
        d.box(x, -2 - round(8 * ((z - 22) / 4) ** 1.6), z, x, -2, z, "trim")

# ---------------------------------------------------------------------------- The skeleton
spine = sculpt.curve([(M, float(np.interp(z, Z, KEEL)) + .4, z) for z in (4, 7, 10, 13, 16, 19, 21.5)], [1.0, 1.1, 1.2, 1.2, 1.2, 1.1, 1.0])
stem = sculpt.curve([(M, -2.2, 4), (M, 5, 1.9), (M, 11, 1.4), (M, 16.5, 2.6), (M, 20.5, 5.4), (M, 21.0, 8)], [1.1, 1.2, 1.1, 1.0, .9, .6])
stern = sculpt.curve([(M, -2.2, 21.5), (M, 2.2, 24), (M, 8, 25.6), (M, 14, 26.2), (M, 19, 25.0), (M, 21.5, 22.2)], [1.1, 1.3, 1.2, 1.1, .9, .5])
RIBS = (4, 7, 10, 13, 16, 19, 22)
bones = [(spine, BONE), (stem, BONE), (stern, BONE)]
for at in RIBS:
    bones.append((rib(at, -1 if at == 4 else 0), BONE))
    k = float(np.interp(at + .5, Z, KEEL))
    bones.append((sculpt.egg((M, k + .3, at + .5), (1.7, 1.5, .5)), BONE))
bones.append((rib(4, 1, high=2), BONE))
# The rib that is missing hangs in the crane
bones.append((rib(4, 1, low=3, up=7), BONE))
carve(d, bones, -20, 36)

# Planks, laid from below, on the western side first. They stop where the day ended
UPTO = {z: 3 - (z < 10) * 2 - (z < 7) * 3 + (z % 5 == 0) for z in range(4, 24)}


def planked(x, y, z):
    row = np.floor(z).astype(int)
    limit = np.interp(row, list(UPTO), list(UPTO.values()))
    west = (x < M) & (y <= limit) & (z >= 5) & (z < 23)
    east = (x > M) & (y <= np.interp(row, [9, 14, 22], [-9, -6.5, -3])) & (z >= 10) & (z < 22)
    here = np.abs(x - M)
    return np.where((west | east) & (here <= width(y, z, .5)) & (here > width(y, z, -.55)), -1, 1)


carve(d, [(planked, PLANK)], -14, 6, keep=True)
for (x, y, z), block in list(d.blocks.items()):
    if block == PLANK and x < C and y in (-7, -3, 1):
        d.set(x, y, z, "purpur_pillar[axis=z]")

# ============================================================================ West: the long house
HZ = (5, 29)
d.box(1, 1, HZ[0], 7, 6, HZ[1], None)
d.box(1, 1, HZ[0], 1, 6, HZ[1], "wall")
d.box(7, 1, HZ[0], 7, 6, HZ[1], "wall")
d.box(1, 1, HZ[0], 7, 6, HZ[0], "wall")
d.box(1, 1, HZ[1], 7, 6, HZ[1], "wall")
for x in (1, 7):
    d.box(x, 1, HZ[0], x, 1, HZ[1], "foundation")
for z in range(HZ[0], HZ[1] + 1, 4):
    d.box(0, 1, z, 0, 6, z, "trim")
    d.set(0, 5, z + 1, None)
    for y in (4, 5):
        if z < HZ[1]:
            d.set(1, y, z + 2, "tinted_glass" if y == 4 else "purple_stained_glass")
    if z < HZ[1]:
        d.set(0, 6, z + 1, stairs("trim", "north", top=True))
        d.set(0, 6, z + 2, slab("trim", True))
        d.set(0, 6, z + 3, stairs("trim", "south", top=True))
# The storey above steps out on both sides
d.box(0, 7, 4, 8, 7, 29, "floor")
d.walls(0, 7, 4, 8, 7, 29, "trim")
d.walls(0, 8, 4, 8, 11, 29, "wall")
for z in range(5, 29):
    if z not in (13, 14):
        d.set(8, 6, z, stairs("trim", "west", top=True) if z % 4 != 1 else "trim")
for z in range(5, 30, 4):
    for x in (0, 8):
        d.box(x, 8, z, x, 11, z, "trim")
        if z < 29:
            d.box(x, 10, z + 2, x, 11, z + 2, "tinted_glass")
            d.set(x, 9, z + 2, "trim")
# A roof like a hull turned over
RZ = [2.4, 5, 9, 25, 31]
RW = [.8, 3.2, 4.5, 4.5, 4.2]
RH = [4.5, 6.0, 7.0, 7.0, 8.0]


def upper(off):
    def field(x, y, z):
        w, h = np.interp(z, RZ, RW) + off, np.interp(z, RZ, RH) + off
        return np.where((np.abs(x - 4.5) <= w * np.sqrt(np.clip(1 - ((y - 12) / h) ** 1.7, 0, 1))) & (y >= 12) & (y <= 12 + h) & (z >= 2.6 - off) & (z < 30.0), -1, 1)
    return field


bands = sculpt.both(sculpt.minus(upper(.3), upper(-1.0)), lambda x, y, z: np.where(np.isin(np.floor(z), (5, 9, 13, 17, 21, 25, 29)), -1, 1))
ridge = sculpt.curve([(4.5, 14.5, 1.4), (4.5, 18.0, 4), (4.5, 19.4, 9), (4.5, 19.2, 18), (4.5, 20.0, 26), (4.5, 22, 29.4)], [.8, .7, .6, .6, .7, .7])
prow = sculpt.curve([(4.5, 11.5, 4.4), (4.5, 13.5, 1.8), (4.5, 17, 1.0), (4.5, 20.5, 2.2), (4.5, 22, 4.2)], [1.0, 1.0, .9, .7, .5])
carve(d, [(sculpt.minus(upper(0), upper(-1.1)), "roof"), (bands, "trim"), (ridge, "trim"), (prow, "trim")], 12, 24)
d.set(4, 23, 29, "end_rod[facing=up]")
# Glass between the bands, high up on both sides
for z in (7, 11, 15, 19, 23, 27):
    for k in (0, 1):
        for x in range(0, 9):
            if (d.get(x, 14 + k, z) or "").startswith("roof"):
                d.set(x, 14 + k, z, "purple_stained_glass" if k else "magenta_stained_glass")
# The gable towards the street, with a window as tall as the room
for y in range(12, 20):
    for x in range(0, 9):
        if float(upper(-1.0)(np.float64(x + .5), np.float64(y + .5), np.float64(29.5))) < 0 and d.get(x, y, 29) is None:
            d.set(x, y, 29, "wall")
for x, low, high in ((2, 10, 13), (3, 9, 15), (4, 8, 16), (5, 9, 15), (6, 10, 13)):
    for y in range(low, high + 1):
        d.set(x, y, 29, "trim" if x == 4 and y in (8, 16) else "accent" if x == 4 and y == 12 else "purple_stained_glass" if (x + y) % 3 else "magenta_stained_glass")
for x in (0, 1, 2, 6, 7, 8):
    d.set(x, 7, 30, slab("trim"))
    d.set(x, 6, 30, stairs("trim", "north", top=True))
for x in (0, 2, 6, 8):
    d.box(x, 1, 30, x, 5, 30, "trim" if x in (0, 8) else "accent")
    d.set(x, 6, 30, "trim")
# A door for tall people
d.clear(3, 1, 29, 5, 5, 29)
d.set(3, 5, 29, stairs("trim", "west", top=True))
d.set(5, 5, 29, stairs("trim", "east", top=True))
d.set(4, 6, 29, "lamp")
d.set(2, 3, 31 - 1, "accent")
d.set(6, 4, 30, "carved_pumpkin[facing=south]")
# Openings to the yard and to the walk beside the ship
for z1, z2 in ((23, 24), (26, 27), (9, 10)):
    d.clear(7, 1, z1, 7, 4, z2)
    d.box(7, 5, z1, 7, 5, z2, "trim")

# ---- The front room: the ship as it would have been, behind glass
d.box(1, 1, 21, 7, 6, 21, "wall")
d.clear(4, 1, 21, 5, 4, 21)
d.box(2, 1, 22, 4, 2, 27, "accent")
d.box(2, 2, 22, 4, 2, 27, "trim")
d.box(5, 3, 22, 5, 5, 27, "glass_pane")
d.box(5, 1, 22, 5, 2, 27, "accent")
d.box(5, 2, 22, 5, 2, 27, "trim")
d.box(2, 6, 22, 5, 6, 27, "wood")
d.set(3, 6, 25, "lamp")
for z in (22, 28):
    d.box(2, 3, z, 5, 5, z, "glass_pane" if z == 22 else None)
d.box(2, 1, 28, 5, 6, 28, None)
d.clear(2, 3, 27, 4, 5, 27)
d.box(2, 3, 27, 4, 5, 27, "glass_pane")
for z, block in ((23, "purpur_stairs[facing=south,half=top]"), (24, "purpur_block"), (25, "purpur_block"), (26, "purpur_stairs[facing=north,half=top]")):
    d.set(3, 4, z, block)
    d.set(3, 3, z, "iron_chain[axis=y]" if z in (24, 25) else None)
for z in (24, 25):
    d.set(2, 4, z, "purpur_stairs[facing=east,half=top]")
    d.set(4, 4, z, "purpur_stairs[facing=west,half=top]")
    d.set(2, 5, z, "magenta_stained_glass_pane[north=true,south=true,east=false,west=false]")
    d.set(4, 5, z, "magenta_stained_glass_pane[north=true,south=true,east=false,west=false]")
d.set(3, 5, 23, "smooth_quartz_stairs[facing=south,half=bottom]")
d.set(3, 5, 26, "purpur_slab[type=bottom]")

# ---- The workshop, and the parts at its far end
d.flight(6, 1, 19, "north", 7)
d.box(3, 1, 14, 3, 2, 18, "wood_fence")
d.box(3, 3, 14, 3, 3, 18, slab("wood"))
d.box(2, 1, 14, 2, 2, 18, "wood_fence")
d.box(2, 3, 14, 2, 3, 18, slab("wood"))
d.set(3, 1, 16, "wood"); d.set(3, 2, 16, "smithing_table")
for z, block in ((13, "grindstone[face=wall,facing=east]"), (14, "lightning_rod[facing=down]"), (15, "tripwire_hook[facing=east]"), (16, "lightning_rod[facing=up]"), (17, "lever[face=wall,facing=east]"),
                 (18, "waxed_lightning_rod[facing=down]"), (19, "tripwire_hook[facing=east]"), (12, "tripwire_hook[facing=east]")):
    d.box(1, 4, z, 1, 6, z, "wood")
    d.set(2, 5, z, block)
d.set(2, 5, 15, "iron_chain[axis=y]"); d.set(2, 6, 15, "iron_chain[axis=y]")
d.set(2, 1, 20, "wood"); d.set(2, 2, 20, "stonecutter[facing=south]")
d.loot(5, 1, 20, "workshop", "north")
d.box(5, 1, 20, 5, 1, 20, d.get(5, 1, 20))
for z in (6, 7, 8):
    d.set(2, 1, z, "purpur_pillar[axis=z]"); d.set(2, 2, z, "purpur_pillar[axis=z]"); d.set(3, 1, z, "bone_block[axis=z]")
    d.set(6, 1, z, "wood_log[axis=z]"); d.set(6, 2, z, "wood_log[axis=z]")
    d.set(2, 4, z, "wood"); d.set(6, 4, z, "wood")
    d.set(2, 5, z, ("purple_shulker_box[facing=up]", "black_shulker_box[facing=up]", "magenta_shulker_box[facing=up]")[z - 6])
    d.set(6, 5, z, ("gray_shulker_box[facing=up]", "barrel[facing=west]", "purple_shulker_box[facing=up]")[z - 6])
d.set(4, 1, 6, "obsidian")
d.loot(5, 1, 6, "cargo", "south")
# ---- The floor to draw on. The curves are those of the rib that hangs outside, as large as life
for x in range(1, 8):
    for z in range(5, 29):
        if d.get(x, 7, z) is None :
            continue
        along = z - 6 + -2.5
        half, other = float(width(along + .5, 4.5)), float(width(along + .5, 22.5, -.9))
        line = x - 1 == math.floor(half - .3) and half > 0
        d.set(x, 7, z, "smooth_quartz" if line else "magenta_terracotta" if x - 1 == math.floor(other - .3) and other > 0 else "purple_terracotta" if (z - 6) % 5 == 0 else "black_concrete")
for z in (8, 14, 18):
    d.set(4, 6, z, "lamp")
d.set(7, 8, 24, "wood"); d.set(7, 9, 24, stairs("wood", "east"))
d.box(7, 8, 26, 7, 9, 27, "wood_fence"); d.box(7, 10, 26, 7, 10, 27, slab("wood"))
d.set(7, 11, 26, "white_candle[candles=3]")
d.loot(7, 8, 28, "records", "north")
for z in (6, 7, 8):
    d.box(7, 10, z, 7, 11, z, "chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_2_occupied=true,slot_5_occupied=true]")
d.box(7, 8, 9, 7, 8, 12, "wood_beam[axis=z]")
for z in (11, 23):
    d.box(4, 16, z, 4, 18, z, "iron_chain[axis=y]")
    d.set(4, 15, z, "lamp")

# ============================================================================ The ship: its only finished deck, and eight cabins
def within(y, z, inset):
    return [x for x in range(S) if abs(x - C) + .5 <= float(width(y + .5, z + .5)) - inset]


for z in range(6, 21):
    for x in within(4, z, .9):
        if d.get(x, 4, z) is None or abs(x - C) < 5:
            d.set(x, 4, z, "floor")
for z in range(6, 21):
    for y in range(5, 11):
        for x in within(y, z, 1.4):
            if d.get(x, y, z) is not None and abs(x - C) < 6:
                d.blocks.pop((x, y, z))
WALLS = (7, 10, 13, 16, 19)
for z in WALLS:
    for side in (-1, 1):
        d.box(C + side * 2, 5, z, C + side * 2, 10, z, "wood_beam[axis=y]")
        d.box(C + side * 2, 11, z, C, 11, z, "wood_beam[axis=x]")
        for x in within(8, z, .9):
            if abs(x - C) > 2 and (x - C) * side > 0:
                high = {7: 7, 10: 9, 13: 10, 16: 8, 19: 10}[z] - (side > 0)
                for y in range(5, 11):
                    if d.get(x, y, z) is None and y <= high:
                        d.set(x, y, z, "wall" if y < high else "wood_fence")
            if d.get(x, 11, z) is None:
                d.set(x, 11, z, "wood_beam[axis=x]")
for n, z in enumerate((8, 11, 14, 17)):
    for side in (-1, 1):
        face = "west" if side > 0 else "east"
        x = C + side * 2
        d.box(x, 10, z, x, 10, z + 1, "wood_beam[axis=z]")
        d.box(x, 5, z, x, 9, z, "wall")
        rows = within(5, z, .2)
        rail = C + side * 6
        for k in (z, z + 1):
            if d.get(rail, 5, k) is None:
                d.set(rail, 5, k, "wood_fence")
            if d.get(rail, 4, k) is None:
                d.set(rail, 4, k, "floor")
        if side > 0 and z == 11:
            # The bed of earth. Nothing was ever sown in it
            for a in (3, 4, 5):
                for k in (z, z + 1):
                    d.set(C + a, 4, k, "dirt")
                    d.set(C + a, 5, k, "dirt")
            d.set(C + 2, 5, z + 1, slab("wood"))
            continue
        d.set(C + side * 3, 5, z, "wood")
        d.set(C + side * 3, 6, z, stairs("wood", face))
        d.box(x, 5, z, x, 8, z, "wood")
        d.set(x, 9, z, "accent")
        if (n + (side > 0)) % 2:
            d.set(C + side * 5, 9, z + 1, "iron_chain[axis=y]")
            d.set(C + side * 5, 10, z + 1, "iron_chain[axis=y]")
# Up from the yard on both sides of the great bone, and the deck above, half of it laid
for x in (14, 18):
    for i, z in enumerate((23, 22, 21, 20)):
        d.clear(x, 1 + i, z, x, 4 + i, z)
        d.set(x, 1 + i, z, stairs("wood", "north"))
        if i:
            d.set(x, i, z, stairs("wood", "south", top=True))
for z in range(14, 21):
    for x in within(11, z, 1.3):
        if d.get(x, 11, z) is None and not (x < C and z == 17):
            d.set(x, 11, z, "floor")
for x, z in ((13, 15), (14, 15), (13, 16), (14, 16)):
    d.set(x, 12, z, "wood_log[axis=x]")
d.set(18, 12, 15, "purple_shulker_box[facing=up]")
for z in (8, 14):
    d.set(C, 11, z, "lamp")
d.set(C, 12, 14, None)
# Below it one can climb down and stand where the ribs meet
for z in range(9, 18):
    for x in within(-7, z, 1.5):
        if d.get(x, -7, z) in (None, "air"):
            d.set(x, -7, z, "floor")
    for y in range(-6, 4):
        for x in within(y, z, 1.6):
            d.set(x, y, z, "air" if y <= 0 else None)
            if y > 0:
                d.blocks.pop((x, y, z), None)
d.box(C, -6, 8, C, 3, 8, "wood_beam[axis=y]")
d.box(C, -6, 9, C, 3, 9, "ladder[facing=south]")
d.set(C, 4, 9, "wood_trapdoor[facing=south,half=top,open=true]")
d.loot(C + 1, -6, 17, "vault", "north")
d.set(C - 1, -6, 17, "ender_chest[facing=north]")
for x, z in ((C + 2, 13), (C - 2, 10)):
    d.set(x, -7, z, "lamp")

# ============================================================================ East: scaffolds
POSTS = (7, 11, 15, 19)
for level, z1, z2 in ((4, 7, 21), (11, 7, 21), (17, 7, 21)):
    d.box(24, level, z1, 26, level, z2, "wood")
    for z in range(z1, z2 + 1):
        d.set(27, level, z, "wood_beam[axis=z]")
        d.set(27, level + 1, z, "wood_fence")
    for x in (24, 25, 26):
        d.set(x, level + 1, z1 - 1 + 1, "wood_fence")
        if level != 4:
            d.set(x, level + 1, z2, "wood_fence")
for z in POSTS:
    for x in (24, 27):
        d.box(x, 1, z, x, 19 if x == 27 else 17, z, "wood_log[axis=y]")
    for y in (3, 10, 16):
        d.set(25, y, z, "wood_beam[axis=x]")
        d.set(26, y, z, "wood_beam[axis=x]")
    d.set(27, 20, z, "lamp" if z in (7, 19) else slab("wood"))
d.clear(26, 1, 18, 26, 9, 21)
d.box(26, 4, 19, 26, 4, 21, None)
d.flight(26, 1, 21, "north", 4, under=None)
d.clear(26, 3, 15, 26, 3, 15)
d.flight(26, 5, 15, "north", 7, under=None)
d.clear(26, 10, 11, 26, 10, 11)
d.flight(26, 12, 14, "south", 6, under=None)
d.set(26, 17, 20, "wood"); d.set(26, 17, 21, "wood"); d.set(26, 17, 19, stairs("wood", "south"))
d.set(24, 5, 21, "wood_fence"); d.set(25, 5, 21, "wood_fence")
for y, z in ((4, 20), (11, 17), (11, 18)):
    for x in range(21, 24):
        if d.get(x, y, z) is None or x > 21:
            d.set(x, y, z, "wood")
        d.clear(x, y + 1, z, x, y + 3, z)
d.box(25, 5, 9, 25, 5, 9, "barrel[facing=up]")
d.set(24, 12, 9, "wood_log[axis=z]"); d.set(24, 12, 8, "wood_log[axis=z]")
d.loot(24, 18, 8, "workshop", "south")
d.set(25, 18, 8, "gray_shulker_box[facing=up]")

# ---- The crane
d.box(28, 1, 10, 30, 24, 12, lambda x, y, z: "trim" if y % 8 == 0 or x != 29 and z != 11 else "wall")
d.box(28, 1, 9, 30, 2, 13, "foundation")
for y in (24,):
    for x in range(26, 31):
        d.set(x, y, 9, stairs("trim", "south", top=True)); d.set(x, y, 13, stairs("trim", "north", top=True))
    for z in range(10, 13):
        d.set(27, y, z, stairs("trim", "east", top=True))
d.box(26, 25, 9, 30, 25, 13, "floor")
for x in (26, 30):
    for z in (9, 13):
        d.box(x, 26, z, x, 29, z, "accent")
for x, z in ((27, 9), (28, 9), (29, 9), (27, 13), (28, 13), (29, 13), (30, 10), (30, 11), (30, 12), (26, 12)):
    d.set(x, 26, z, "trim_wall")
upturned(d, 24, 8, 30, 14, 30)
d.box(27, 33, 11, 27, 35, 11, "trim_wall")
d.set(27, 36, 11, "end_rod[facing=up]")
d.set(28, 29, 11, "lamp")
d.box(28, 30, 11, 28, 31, 11, "accent")
d.clear(27, 18, 11, 27, 24, 11)
d.box(27, 18, 11, 27, 25, 11, "ladder[facing=west]")
d.set(29, 26, 11, "wood"); d.set(29, 27, 11, stairs("wood", "east"))
# Its arm, and the rib in the hook
hung = [(x, y, z) for (x, y, z), b in d.blocks.items() if z == 4 and x > C + 1 and 12 < y < 25 and b.startswith((BONE, "smooth_quartz"))]
hx, hy, hz = max(hung, key=lambda at: at[1])
d.line(26, 28, 11, hx, 32, hz, "wood_beam[axis=x]")
d.line(26, 27, 11, hx, 31, hz, "wood_beam[axis=x]")
d.box(hx, hy + 1, hz, hx, 30, hz, "iron_chain[axis=y]")
chain(d, 27, 35, 11, hx + 1, 33, hz)

# ============================================================================ The yard
# The head that was to be set on the bow, without eyes
AHEAD = (0, -.42, .9)
HEAD = (25.5, 5.2, 26.4)
axes = sculpt.frame(AHEAD)
a, u, s = axes


def on_face(ahead, up, side):
    return tuple(HEAD[i] + a[i] * ahead + u[i] * up + s[i] * side for i in range(3))


face = [(sculpt.egg(HEAD, (3.0, 3.9, 3.1), axes), "smooth_quartz"),
        (sculpt.limb(on_face(1.8, -2.6, 0), on_face(2.0, -3.1, 0), 1.2), "smooth_quartz"),
        (sculpt.block(on_face(2.75, -.3, 0), (.7, 1.5, .5), axes), "smooth_quartz")]
for side in (-1, 1):
    face += [(sculpt.egg(on_face(2.2, .5, side * 1.6), (.9, .95, 1.1), axes), "smooth_quartz"),
             (sculpt.curve([on_face(1, 2.6, side * 2.6), on_face(-1.2, 1.5, side * 3.3), on_face(-3.4, .8, side * 3.4)], [.9, 1.0, .8]), PLANK)]
carve(d, face, 1, 12, keep=True)
# Where the eyes would go there are two shallow holes
for x in (23, 27):
    for y in (4,):
        front = max(z for z in range(20, S) if d.get(x, y, z))
        d.blocks.pop((x, y, front))
        d.set(x, y, front - 1, "smooth_quartz")
        d.set(x, y + 1, front, "smooth_quartz_slab[type=top]")
for x in (23, 24, 26, 27):
    for z in (25, 27):
        if d.get(x, 1, z) is None:
            d.set(x, 1, z, "wood_log[axis=x]")
d.set(21, 1, 27, "smooth_quartz"); d.set(21, 1, 28, "smooth_quartz_slab[type=bottom]")
d.set(29, 1, 28, "wood_fence"); d.set(29, 2, 28, "wood_pressure_plate")
# Timber that was cut and never lifted
for z in range(24, 28):
    d.set(9, 1, z, "purpur_pillar[axis=z]"); d.set(10, 1, z, "purpur_pillar[axis=z]"); d.set(11, 1, z, "bone_block[axis=z]")
    if z > 24:
        d.set(9, 2, z, "purpur_pillar[axis=z]")
# Two thin gateposts that bow to each other
for x, to in ((12, 1), (20, -1)):
    d.box(x, 1, 30, x, 2, 30, "accent")
    d.box(x, 3, 30, x, 10, 30, "trim_wall")
    d.set(x, 11, 30, "trim")
    d.set(x + to, 11, 30, stairs("trim", "west" if to > 0 else "east", top=True))
    d.set(x + to, 12, 30, slab("trim"))
    d.set(x + 2 * to, 12, 30, "trim")
    d.set(x + 2 * to, 11, 30, "iron_chain[axis=y]")
    d.set(x + 2 * to, 10, 30, "lamp")
# Rungs down to the backs of the two outer arms, for whoever looks after the stone
for columns in (range(2, 6), range(24, 31)):
    best = None
    for x in columns:
        for z in range(11, 22):
            if d.get(x, 0, z) is None or any(d.get(x, y, z) for y in (1, 2, 3)):
                continue
            top = next((y for y in range(-2, -19, -1) if d.get(x, y, z)), None)
            if top is not None and top <= -5 and (best is None or top > best[1]):
                best = (x, top, z)
    x, low, z = best
    for y in range(low + 1, 1):
        d.set(x, y, z, "ladder[facing=south]")
        if y < 0 and not d.get(x, y, z - 1):
            d.set(x, y, z - 1, "trim")
    d.set(x, 1, z, "wood_trapdoor[facing=south,half=bottom,open=true]")
d.life(25, 1, 9, "shulker")
d.life(5, 1, 8, "shulker")
d.save()
