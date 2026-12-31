import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from orchard_kit import *

# For those who wanted to be alone. Eight pods like seed cases hang around a dark core, a ninth below it. In each a high seat, and a slit to look down through
S, C, TOP = 19, 9, 24
d = Design("cells", "House of nine seats", type="hanging", size=S, world="end")
eight = lambda dx, dz: oct(dx, dz, .72)
ring8 = lambda r, inner=-1: disc(S, r, inner, eight)
square = lambda x, z: max(abs(x - C), abs(z - C))
BLACK, STEP, HALF, POLE = "polished_blackstone", "polished_blackstone_stairs", "polished_blackstone_slab", "crimson_fence"

# How wide a pod is, from five layers below its floor to nine above
POD = {-5: .5, -4: 1.0, -3: 1.5, -2: 1.95, -1: 2.3, 0: 2.55, 1: 2.7, 2: 2.7, 3: 2.7, 4: 2.55, 5: 2.3, 6: 2.0, 7: 1.5, 8: .5}


def pod(px, pz, f, out, kind=""):
    """A seed case around px, pz with its floor on layer f. `out` is the side it looks at; the way in is towards the middle of the house."""
    ox, oz = SIDES[out]
    lx, lz = -oz, ox
    solid = {(x, f + y, z) for y, r in POD.items() for x in range(px - 3, px + 4) for z in range(pz - 3, pz + 4) if math.hypot(x - px, z - pz) <= r}
    split_open = lambda a, b, up: kind == "broken" and a >= 1 and up > 0 and (b in (-1, 0, 1) and up < 8 or b == 2 and up in (3, 4))
    for x, y, z in solid:
        a, b, up = (x - px) * ox + (z - pz) * oz, (x - px) * lx + (z - pz) * lz, y - f      # Outwards, sideways, up
        if up and all(at in solid for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z))) and up > 0:
            continue
        if split_open(a, b, up):
            continue
        seam = x == px or z == pz
        d.set(x, y, z, BLACK if up == 0 and max(abs(a), abs(b)) <= 1 else "roof" if seam else "trim" if up in (0, 6) else "wall")
    for b in (-1, 0, 1):                                              # The slit, and nothing below it
        x, z = px + ox + lx * b, pz + oz + lz * b
        for y in range(f - 5, f):
            d.blocks.pop((x, y, z), None)
        d.set(x, f, z, "glass" if kind != "broken" else None)
        if kind == "broken":
            d.blocks.pop((x, f, z), None)
    # Lips: the case is a little open at its outer seam, and curls at the ends
    for s, up, block in ((3, 0, stairs("roof", opposite(out), top=True)), (3, 1, "roof"), (3, 2, "roof"), (3, 3, stairs("roof", opposite(out)))):
        x, z = px + ox * s, pz + oz * s
        if 0 <= x < S and 0 <= z < S and kind != "broken":
            d.set(x, f + up, z, block)
    if kind == "broken":                                              # Its two halves have sprung apart
        for b in (-2, 2):
            for up in range(1, 6):
                x, z = px + ox * 2 + lx * b, pz + oz * 2 + lz * b
                if 0 <= x < S and 0 <= z < S and up not in (3, 4):
                    d.set(x, f + up, z, "roof")
    d.set(px, f - 5, pz, "trim_wall")
    d.set(px, f - 6, pz, "end_rod[facing=down]")
    # The seat, twice as high as ours
    d.set(px, f + 1, pz, BLACK)
    d.set(px, f + 2, pz, f"{STEP}[facing={opposite(out)},half=bottom]")
    if kind != "dark":
        d.set(px, f + 6, pz, "lamp")


# ---------------------------------------------------------------------------- Two galleries around the core, open to the void
for f in (0, 8):
    for x in range(C - 5, C + 6):
        for z in range(C - 5, C + 6):
            n, low = square(x, z), min(abs(x - C), abs(z - C))
            if n == 5 and low == 5:
                continue
            if n in (3, 4, 5):
                d.set(x, f, z, "trim" if n == 5 else "paving")
                d.set(x, f - 1, z, stairs("trim", opposite(facing_out(x - C, z - C)), top=True) if n == 4 else "wall" if n < 4 else None)
            if n == 5:
                d.set(x, f + 1, z, "trim_wall")

# ---------------------------------------------------------------------------- The pods
low = {"north": "", "east": "green", "south": "", "west": "dark"}
for side, kind in low.items():
    a, b = SIDES[side]
    pod(C + 7 * a, C + 7 * b, 0, side, kind)
    d.box(C + 5 * a, 1, C + 5 * b, C + 5 * a, 4, C + 5 * b, None)
    d.clear(C + 5 * a, 1, C + 5 * b, C + 5 * a, 4, C + 5 * b)
    d.set(C + 5 * a, 0, C + 5 * b, BLACK)
    d.set(C + 5 * a, 5, C + 5 * b, "trim")
    d.set(C + 6 * a, 8, C + 6 * b, "trim")                             # Held by the gallery above
    d.set(C + 6 * a, 9, C + 6 * b, stairs("trim", opposite(side)))
    d.set(C + 7 * a, 8, C + 7 * b, "trim")
    d.set(C + 7 * a, 9, C + 7 * b, "trim_wall")
    for n in (-1, 1):                                                 # Its three points
        d.set(C + 7 * a + n * b, 8, C + 7 * b + n * a, "trim_wall")
high = {(-1, -1): ("west", ""), (1, -1): ("east", "broken"), (-1, 1): ("west", "books"), (1, 1): ("east", "")}
for (a, b), (side, kind) in high.items():
    pod(C + 6 * a, C + 6 * b, 8, side, kind)
    for x, z in ((C + 5 * a, C + 4 * b), (C + 4 * a, C + 5 * b)):
        d.clear(x, 9, z, x, 12, z)
        d.set(x, 8, z, BLACK)
        d.set(x, 13, z, "trim")
    d.box(C + 6 * a, 16, C + 6 * b, C + 6 * a, 17, C + 6 * b, "iron_chain[axis=y]")

# ---------------------------------------------------------------------------- The room under the rock, where they left their things
ROOM = {15: 5.0, 16: 5.9, 17: 6.6, 18: 6.6, 19: 6.6, 20: 6.6, 21: 6.6, 22: 6.6, 23: 7.4, 24: 8.6}
for y, r in ROOM.items():
    cells = ring8(r)
    if y == 16 or y > 21:
        fill(d, cells, y, y, "wall" if y != 24 else "foundation")
    for x, z in edge(cells):
        dx, dz = abs(x - C), abs(z - C)
        slit = min(dx, dz) in (0, 2) and max(dx, dz) >= 6 and y in (19, 20, 21)
        d.set(x, y, z, "tinted_glass" if slit else "trim" if y == 22 or 16 < y < 22 and min(dx, dz) == 3 else "wall")
        if y in (15, 16, 23, 24):
            d.set(x, y, z, stairs("trim" if y != 23 else "roof", opposite(facing_out(x - C, z - C)), top=True))
fill(d, ring8(5.9), 16, 16, BLACK)
for x, z in edge(ring8(6.6)):
    d.set(x, 16, z, stairs("trim", opposite(facing_out(x - C, z - C)), top=True))
for a in (-1, 1):                                                     # Where the diagonal pods are fastened
    for b in (-1, 1):
        d.set(C + 6 * a, 18, C + 6 * b, "trim")
        d.set(C + 5 * a, 18, C + 5 * b, "trim")
        d.set(C + 5 * a, 18, C + 6 * b, "trim")
        d.set(C + 6 * a, 18, C + 5 * b, "trim")
        for n, y in ((7, 19), (7, 20)):
            d.set(C + 6 * a, y, C + 6 * b, "trim" if y == 19 else "trim_wall")

# ---------------------------------------------------------------------------- The ninth, under everything
BUD = {-1: 3.9, -2: 3.3, -3: 3.7, -4: 4.1, -5: 4.3, -6: 4.3, -7: 4.1, -8: 3.7, -9: 3.1, -10: 2.5, -11: 1.9, -12: 1.2}
bud = {(x, y, z) for y, r in BUD.items() for x, z in disc(S, r)}
for x, y, z in bud:
    if all(at in bud for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z))) and -8 < y < -1:
        continue
    seam = x == C or z == C
    d.set(x, y, z, BLACK if y == -8 and math.hypot(x - C, z - C) < 3 else "roof" if seam else "trim" if y in (-2, -8) else "wall")
d.set(C, -13, C, "trim_wall")
d.set(C, -14, C, "end_rod[facing=down]")
for a, b in SIDES.values():
    d.set(C + 3 * a, -9, C + 3 * b, "end_rod[facing=down]") if d.get(C + 3 * a, -9, C + 3 * b) is None else None
    d.set(C + 2 * a, -11, C + 2 * b, "end_rod[facing=down]")
for x in (C - 1, C, C + 1):
    for y in range(-12, -8):
        d.blocks.pop((x, y, C + 2), None)
    d.set(x, -8, C + 2, "glass")
d.set(C, -7, C, BLACK)
d.set(C, -6, C, f"{STEP}[facing=north,half=bottom]")
d.box(C, -1, C - 1, C, -7, C - 1, "trim")
d.loot(C - 2, -7, C - 1, "vault", "south")
d.set(C + 2, -7, C - 1, "ender_chest[facing=south]")
d.set(C - 2, -7, C + 1, "candle[candles=1,lit=false]")
for a in (-1, 1):
    d.set(C + 2 * a, -2, C, "lamp")
d.life(C + 2, -7, C + 1, "shulker")

# ============================================================================ What is in them
at = lambda x, y, z, block: d.set(C + x, y, C + z, block)
# North: a needle, and nothing around it
at(1, 1, -7, "trim_wall")
at(1, 2, -7, "end_rod[facing=up]")
# East: somebody kept something alive
at(7, 1, 1, "trim")
at(7, 2, 1, "moss_block")
at(7, 3, 1, "fern")
at(7, 5, 1, "lamp")
# South: a box, a cloth
at(-1, 1, 7, "black_shulker_box[facing=up]")
at(-1, 2, 7, "purple_candle[candles=1,lit=false]")
# West: no light in here at all, and a chest
d.loot(C - 7, 1, C + 1, "home", "east")
at(-7, 1, -1, "gray_carpet")
# North-west: a mirror, behind cloth
for y in (10, 11, 12):
    at(-6, y, -7, "light_blue_stained_glass")
at(-6, 9, -7, BLACK)
at(-6, 12, -6, "black_wall_banner[facing=south]")
# South-west: a wall of books, above the head of whoever sits here
for y in (11, 12):
    at(-6, y, 7, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]")
d.loot(C - 6, 9, C + 7, "records", "north")
# South-east: he slept here too, sitting
at(6, 9, 7, "purple_wool")
at(6, 10, 7, "purple_carpet")
# The empty one: the light still burns
# ---- Under the rock: cloaks on hooks, masks on a shelf, a bench, boxes with names nobody can read
F = 16
for x, side in ((-3, "west"), (3, "east")):
    s = 1 if x > 0 else -1
    for z in (-2, 0, 2):
        at(x + s, F + 4, z, f"{('black', 'purple', 'gray')[z // 2 + 1]}_wall_banner[facing={side}]")
for x in (-2, -1, 0, 1, 2):
    at(x, F + 3, -5, f"{HALF}[type=top]")
    if x % 2 == 0:
        at(x, F + 4, -5, "carved_pumpkin[facing=south]")
for z in (-1, 0, 1):
    at(5, F + 1, z, BLACK)
    at(5, F + 2, z, f"{STEP}[facing=east,half=bottom]")
for z, colour in ((-1, "purple"), (0, "black"), (1, "white")):
    at(-5, F + 1, z, f"{colour}_shulker_box[facing=up]")
at(-5, F + 2, 0, "light_gray_shulker_box[facing=up]")
d.loot(C - 2, F + 1, C + 5, "hall", "north")
for a in (-1, 1):
    for b in (-1, 1):
        at(4 * a, 22, 3 * b, "lamp")

# ---------------------------------------------------------------------------- The core
stair_house(d, TOP, (0, 8, 16), height=4)
for x, z in [(C + a, C + b) for a in (-3, 3) for b in (-3, 3)]:
    d.box(x, 1, z, x, 15, z, "trim")
for y in (6, 14):
    for a, b in SIDES.values():
        d.set(C + 3 * a, y, C + 3 * b, "lamp")
for y in range(-6, 1):                                                # On the far side of the last step, a way further down
    d.set(C, y, C - 2, "ladder[facing=north]")
d.set(C, -7, C - 2, "ladder[facing=north]")
join_chorus(d)
d.save()
