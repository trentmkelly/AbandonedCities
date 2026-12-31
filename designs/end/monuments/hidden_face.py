import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..", "..", "monuments")]
from kit import Design, SIDES, opposite, slab, stairs
from sculpt import ball, blend, carve, curve, egg, limb

# Two hands as high as a house, with very long fingers. They cover a face. Only the forehead shows
S, C, Z = 13, 6, 5
d = Design("hidden_face", "Hidden face", type="plaza", size=S, monument=True, world="end")
BRONZE, STONE, SHADOW = "waxed_oxidized_cut_copper", "trim", "black_concrete"
MIDDLE, TALL, WIDE = 13.5, 8.6, 4.4                                  # The head

for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "paving_2" if 5.4 <= r < 6.4 else "paving")

# ---- The head, on a long bent neck that comes out of the ground
head = egg((C + .5, MIDDLE + .5, Z + .5), (WIDE, TALL, WIDE))
neck = curve([(C + .5, -1, 4.5), (C + .5, 3, 3.4), (C + .5, 8, 4.5)], [3.6, 2.3, 3.0])
carve(d, [(blend(1.2, head, neck), STONE)], 1, 23)
for y in range(1, 13):                                               # The spine
    back = min((z for z in range(S) if d.get(C, y, z)), default=None)
    if back and y % 2:
        d.set(C, y, back - 1, stairs("trim", "south", top=True))


def around(angle, out):
    """The place at this angle from the front, positive to the east, this far from the middle of the head."""
    a = math.radians(angle)
    return math.floor(C + out * math.sin(a) + .5), math.floor(Z + out * math.cos(a) + .5)


def girth(y):
    return WIDE * math.sqrt(max(0, 1 - ((y - MIDDLE) / TALL) ** 2))


# ---- Behind the hands it is dark
for (x, y, z), block in list(d.blocks.items()):
    if 5 <= y <= 15 and z > Z + 1 and any(d.get(x + a, y, z + b) is None for a, b in SIDES.values()):
        d.set(x, y, z, SHADOW)
for y in range(5, 16):
    for angle in range(-62, 63, 4):
        x, z = around(angle, min(girth(y), 4.4))
        if d.get(x, y, z) is None or "slab" in d.get(x, y, z) or "stairs" in d.get(x, y, z):
            d.set(x, y, z, SHADOW)

# ---- The hands
TIPS = ((11, 16), (34, 17), (57, 16), (80, 14))                      # From the first finger to the little one
for s in (-1, 1):
    for angle, tip in TIPS:
        for y in range(9, tip + 1):
            out = 5.7 if y < tip - 3 else min(5.7, girth(y) + 1.35)
            x, z = around(angle * s, out)
            d.set(x, y, z, BRONZE)
            if y == tip:
                d.set(x, y, z, slab(BRONZE))
    # The palm, narrower towards the wrist
    for y, low, high in ((9, 8, 84), (8, 8, 84), (7, 10, 80), (6, 16, 72), (5, 24, 64)):
        for angle in range(low, high + 1, 3):
            for out in (5.0, 5.7) if y > 5 else (5.0, 5.6):
                x, z = around(angle * s, out)
                d.set(x, y, z, BRONZE)
    # The thumb lies along the temple
    for y, angle, out in ((7, 90, 5.7), (8, 96, 5.7), (9, 103, 5.7), (10, 103, 5.7), (11, 106, 5.6), (12, 106, 5.4), (13, 106, 5.4)):
        x, z = around(angle * s, out)
        d.set(x, y, z, BRONZE if y < 13 else slab(BRONZE))
    # And a long thin arm
    w = 3.9 * s
    carve(d, [(curve([(C + .5 + 4.6 * s, -1, 10.6), (C + .5 + 4.3 * s, 2.5, 10.4), (C + .5 + w, 5.6, 9.6)], [1.35, 1.0, 1.05]), BRONZE)], 1, 5, keep=True)
# Between the arms, where only a visitor who comes close will see it
d.set(C, 0, 9, "grass_block")
d.set(C, 1, 9, "dandelion")
d.save()
