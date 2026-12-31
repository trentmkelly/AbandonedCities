import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from orchard_kit import *

# A glasshouse that hangs like a drop: the press under the rock, with a balcony around it, below that the orchard, and at the bottom the oldest tree of all
S, C, TOP = 21, 10, 20
d = Design("orchard_below", "Hanging orchard", type="hanging", size=S, world="end")
far = lambda x, z: math.hypot(x - C, z - C)
PLOT = [(x, z) for x in range(S) for z in range(S)]


def belly(y):
    """How wide the glass is on this layer."""
    if y >= 0:
        return (9.0, 9.4, 9.4, 9.4, 9.4, 9.4, 9.2, 8.8, 8.4)[y]
    return (9.0, 9.0, 8.9, 8.7, 8.4, 8.0, 7.4, 6.4, 5.0, 3.6)[-y] if y > -10 else 0


def rib(x, z, wide=.6, every=30, first=15):
    angle = math.degrees(math.atan2(x - C, z - C)) - first
    off = angle - every * round(angle / every)
    return abs(far(x, z) * math.sin(math.radians(off))) < wide


# ---- The glass belly, held by twelve ribs
inside = {(x, y, z) for x, z in PLOT for y in range(-9, 9) if far(x, z) <= belly(y)}
for x, y, z in inside:
    if y == 8 or all(at in inside for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z))):
        continue
    if y <= -7 or y in (0, 7):
        block = "roof" if y <= -7 else "wall"
    else:
        block = "trim" if rib(x, z) else "purple_stained_glass" if y in (-6, -1, 1, 6) else "glass"
    d.set(x, y, z, "trim" if rib(x, z) else block)
for x, z in PLOT:
    for y in range(-9, 7):
        if belly(y) < far(x, z) <= belly(y) + 1 and rib(x, z, .5):
            d.set(x, y, z, "trim")
fill(d, disc(S, belly(-6) - .4), -6, -6, "floor")
fill(d, disc(S, belly(-7) - .4), -7, -7, "wall")
fill(d, disc(S, belly(-8) - .4), -8, -8, "wall")
fill(d, disc(S, belly(0) - .4), 0, 0, "floor")
# The tip
for y, r, block in ((-10, 2.4, "trim"), (-11, 1.5, "roof")):
    fill(d, disc(S, r), y, y, block)
d.set(C, -12, C, "lamp")
d.set(C, -13, C, "trim_wall")
d.set(C, -14, C, "end_rod[facing=down]")
for a, b in SIDES.values():
    d.set(C + a, -12, C + b, stairs("trim", {(0, -1): "south", (0, 1): "north", (1, 0): "west", (-1, 0): "east"}[a, b], top=True))
    d.set(C + 2 * a, -11, C + 2 * b, "end_rod[facing=down]")

# ---- The balcony on top of the belly
fill(d, disc(S, 10.45), 8, 8, "paving")
for x, z in edge(disc(S, 10.45)):
    d.set(x, 8, z, "trim")
    d.set(x, 9, z, "trim" if rib(x, z) else "trim_wall")
    if rib(x, z):
        d.set(x, 10, z, slab("trim"))
for x, z in edge(disc(S, 9.5)):
    d.set(x, 7, z, stairs("trim", opposite(facing_out(x - C, z - C)), top=True))
fill(d, disc(S, 6.6), 8, 8, "floor")

# ---- The house of the press, its roof, and the collar that holds it all
HOUSE = 7.3
for x, z in rim(disc(S, HOUSE)):
    pier = rib(x, z, .8, 45, 22.5)
    for y in range(9, 15):
        d.set(x, y, z, "trim" if pier else "wall" if y in (9, 14) else "accent" if y == 13 else "magenta_stained_glass_pane" if y == 12 else "glass_pane")
fill(d, disc(S, 8.7), 15, 15, "roof")
for x, z in edge(disc(S, 8.7)):
    d.set(x, 15, z, stairs("roof", opposite(facing_out(x - C, z - C))))
    if rib(x, z, .75, 45, 22.5):
        d.set(x, 15, z, "roof")
        d.set(x, 16, z, slab("roof"))
fill(d, disc(S, 7.9), 16, 16, "roof")
for x, z in edge(disc(S, 7.9)):
    d.set(x, 16, z, stairs("roof", opposite(facing_out(x - C, z - C))))
fill(d, disc(S, 6.1), 17, 17, "wall")
fill(d, disc(S, 7.4), 18, 18, "trim")
fill(d, disc(S, 8.4), 19, 19, "wall")
fill(d, disc(S, 9.9), TOP, TOP, "foundation")
for y, r in ((18, 7.4), (19, 8.4), (TOP, 9.9)):
    for x, z in edge(disc(S, r)):
        d.set(x, y, z, stairs("trim", opposite(facing_out(x - C, z - C)), top=True))
for a in (-1, 1):                                                    # What carries the balcony
    for b in (-1, 1):
        for x, z in ((C + 9 * a, C + 4 * b), (C + 4 * a, C + 9 * b)):
            d.box(x, 9, z, x, TOP - 1, z, "iron_chain[axis=y]")
            d.set(x, 9, z, "trim")
            d.set(x, 10, z, "trim_wall")
            d.set(x, TOP, z, "trim")
ceiling = 14
for x, z in disc(S, HOUSE - 1):
    if max(abs(x - C), abs(z - C)) > 3 and rib(x, z, .5, 45, 22.5):
        d.set(x, ceiling, z, log("wood_beam", "x" if abs(x - C) > abs(z - C) else "z"))
# Ways out, three high
for x, side in ((C - 7, "west"), (C + 7, "east")):
    d.clear(x, 9, C, x, 12, C)
    d.set(x, 12, C, "magenta_stained_glass")
    for z in (C - 1, C + 1):
        d.box(x, 9, z, x, 12, z, "trim")
        a = x + (1 if side == "east" else -1)
        d.set(a, 12, z, stairs("trim", "south" if z < C else "north", top=True))
    d.set(a, 12, C, slab("trim", top=True))
    d.set(a, 13, C, slab("roof"))

# ---------------------------------------------------------------------------- The orchard: a bed around the stairs, a walk, a bed along the glass
for x, z in disc(S, 8.5):
    dx, dz = x - C, z - C
    f, square = far(x, z), max(abs(dx), abs(dz))
    if square <= 3 or d.get(x, 1, z) is not None:
        continue
    if square == 4 and min(abs(dx), abs(dz)) > 0 and not (dx == -4 and -3 < dz < 4):
        d.set(x, 0, z, "end_stone")
    elif f > 6.7 and not (abs(dx) <= 1 or dz == 0 and dx > 0 or dx < 0 and -4 <= dz <= 4):
        d.set(x, 1, z, "end_stone" if f > 7.2 else slab("trim") if (x + z) % 2 else "trim")
        d.set(x, 0, z, "foundation")
    else:
        d.set(x, 0, z, "floor" if f < 6.7 else "paving")
trees = {
    (C + 4, C + 3): (3, {"east": (1, {})}), (C + 4, C - 2): (4, {"east": 0}), (C - 4, C - 3): (3, {"west": (1, {}), "north": 0}),
    (C + 2, C - 4): (2, {"north": (1, {})}), (C - 2, C - 4): (4, {"north": 0}), (C - 3, C + 4): (2, {"south": 0}), (C + 3, C + 4): (4, {}),
    (C + 4, C + 1): (1, {}),
}
for (x, z), (tall, arms) in trees.items():
    chorus(d, x, 1, z, tall, **arms)
outer = [(3, -7, 4, {"south": (1, {}), "west": 0}), (5, -6, 2, {"west": (1, {})}), (7, -4, 3, {"west": (1, {})}), (7, -2, 2, {"west": 0}), (8, 2, 3, {}),
         (7, 4, 4, {}), (5, 6, 3, {"north": 0, "west": (1, {})}), (3, 7, 2, {}), (-3, 7, 4, {"north": 0}), (-5, 6, 3, {}), (-3, -7, 3, {"south": (1, {})}),
         (-5, -6, 4, {"south": 0, "east": (1, {})}), (8, -1, 1, {})]
for dx, dz, tall, arms in outer:
    if d.get(C + dx, 1, C + dz) == "end_stone":
        chorus(d, C + dx, 2, C + dz, tall, **arms)
    else:
        print("no bed at", dx, dz, d.get(C + dx, 1, C + dz))
# Seats by the glass, and what a gardener needs
for x, z, side in ((C - 1, C + 8, "south"), (C, C + 8, "south"), (C + 1, C + 8, "south"), (C - 1, C - 8, "north"), (C, C - 8, "north")):
    d.set(x, 1, z, stairs("wood", side))
d.set(C + 1, 1, C - 8, "composter[level=7]")
d.loot(C + 8, 1, C, "workshop", "west")
for x, z in ((C + 6, C), (C, C + 6), (C, C - 6), (C - 5, C + 4)):
    d.set(x, 7, z, "iron_chain[axis=y]")
    d.set(x, 6, z, "lamp")

# ---------------------------------------------------------------------------- The bottom of the drop, down six steps
d.flight(C - 6, -5, C + 3, "north", 6, material="trim", under="wall")
for z in range(C - 1, C + 4):
    d.set(C - 7, 1, z, "trim_wall")
    if z > C - 1:
        d.set(C - 5, 1, z, "trim_wall")
d.set(C - 6, 1, C + 4, "trim_wall")
for x, z in disc(S, 7.0):
    if d.get(x, -5, z) is None:
        f = far(x, z)
        d.set(x, -6, z, "paving_2" if 3.2 < f <= 4.2 else "floor")
for x, z in disc(S, 2.4):
    d.set(x, -5, z, "end_stone")
for x, z in edge(disc(S, 3.2)):
    d.set(x, -5, z, slab("trim"))
chorus(d, C, -4, C, 2, west=(2, {"west": (1, {})}), east=(2, {"south": 0, "east": (1, {})}), north=(2, {}))
chorus(d, C, -4, C + 2, 1)
chorus(d, C - 2, -4, C - 1, 1)
# Under a glass of its own, with a light that is only for it
x, z = C, C - 6
d.set(x, -5, z, "trim")
d.set(x, -4, z, "grass_block")
d.set(x, -3, z, "poppy")
for a in (-1, 1):
    d.box(x + a, -5, z, x + a, -2, z, "trim_wall")
d.set(x, -2, z, "lamp")
for a in (-1, 0, 1):
    d.set(x + a, -1, z, "trim")
d.set(x, -5, z + 1, stairs("trim", "north"))
d.box(x, -4, z + 1, x, -3, z + 1, "glass_pane")
d.loot(C + 5, -5, C - 3, "vault", "west")
d.life(C + 5, -5, C - 1, "shulker")
d.set(C + 6, -5, C + 1, "decorated_pot")
d.set(C + 5, -5, C + 3, "decorated_pot")
d.set(C + 4, -5, C + 4, "barrel[facing=up]")
for a, b in ((4, 0), (0, 4), (-4, -2)):
    d.set(C + a, -1, C + b, "lamp")

# ---------------------------------------------------------------------------- The press. Everything stands a little too high for us
def bench(x, z, *things):
    d.set(x, 9, z, "wood_fence")
    d.set(x, 10, z, slab("wood"))


# The press itself, north, before the great window: a trough, a stone, a screw of end rod between two posts
for x in (C - 2, C + 2):
    d.box(x, 9, C - 5, x, 12, C - 5, log("wood_log"))
d.box(C - 2, 13, C - 5, C + 2, 13, C - 5, log("wood_beam", "x"))
d.set(C, 12, C - 5, "lightning_rod[facing=up]")
d.set(C, 11, C - 5, "heavy_core")
d.set(C, 10, C - 5, "purple_concrete")
d.box(C - 1, 9, C - 5, C + 1, 9, C - 5, "waxed_copper_block")
d.set(C - 1, 10, C - 5, slab("waxed_cut_copper"))
d.set(C + 1, 10, C - 5, slab("waxed_cut_copper"))
d.set(C - 1, 9, C - 4, "cauldron")
d.set(C + 1, 9, C - 6, "barrel[facing=up]")
d.set(C - 1, 9, C - 6, "barrel[facing=up]")
# Tall jars, some full, some half full
for x, z, full in ((C + 5, C - 3, 3), (C + 4, C - 5, 2), (C - 4, C - 5, 3), (C - 5, C - 3, 1), (C - 5, C + 3, 2), (C - 4, C + 5, 3)):
    d.set(x, 9, z, "trim")
    for i in range(3):
        d.set(x, 10 + i, z, "purple_stained_glass" if i < full else "glass")
    d.set(x, 13, z, slab("waxed_cut_copper"))
# A table to sort the fruit, and boxes to carry it away
for x in range(C - 2, C + 3):
    bench(x, C + 6)
d.set(C - 2, 11, C + 6, "decorated_pot")
d.set(C + 1, 11, C + 6, "purple_candle[candles=3,lit=false]")
d.set(C + 4, 9, C + 5, "purple_shulker_box[facing=up]")
d.set(C + 5, 9, C + 3, "magenta_shulker_box[facing=up]")
d.set(C + 4, 10, C + 5, "white_shulker_box[facing=up]")
d.loot(C - 6, 9, C + 2, "workshop", "north")
d.loot(C + 6, 9, C - 2, "home", "west")
for z in (C - 2, C - 1, C + 1, C + 2):                               # Shelves, above our heads
    for s in (-1, 1):
        d.set(C + 4 * s, 12, z, slab("wood", top=True))
        if (z + s) % 3:
            d.set(C + 4 * s, 13, z, "decorated_pot")
d.box(C + 6, 9, C + 1, C + 6, 10, C + 1, "wood_fence")
d.set(C + 6, 11, C + 1, "carved_pumpkin[facing=west]")
for x, z in ((C, C + 5), (C - 5, C), (C + 5, C)):
    d.set(x, 14, z, "lamp")

# Outside: a rod to look down with, a seat, fruit laid out to dry
d.set(C, 9, C + 9, stairs("wood", "south"))
d.set(C - 1, 9, C + 9, stairs("wood", "south"))
d.set(C + 1, 9, C - 9, "trim_wall")
d.set(C + 1, 10, C - 9, "waxed_copper_block")
d.set(C + 1, 10, C - 10, "lightning_rod[facing=north]")
for x in (C - 4, C - 3, C - 2):
    d.set(x, 9, C - 8, slab("wood"))
    d.set(x, 10, C - 8, "purple_carpet" if x % 2 else "magenta_carpet")

stair_house(d, TOP, (0, 8), wall="wall")
for y in (3, 11):                                                    # Light on the way in and out
    for x in (C - 1, C + 1):
        d.set(x, y, C + 3, "lamp")
join_chorus(d)
d.save()
