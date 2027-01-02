"""A dish tipped further than it was ever meant to go, so that it points into the ground before it. Chains and props hold it. Below its focus
somebody has swept the earth, laid stones in a ring and the cables in a spiral.

From the catwalk one walks out over the back of the bowl, and down a ladder through it to the receiver; planks lead back from there to the frame."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, log, slab, stairs
from dish_kit import *

d = Design("dish_down", "Dish turned to the ground", size=37, world="site")
CZ = 11
TILT = -55
base(d, CZ, "many", north=True)
dish = Dish(d, TILT, 24, CZ + 10)
tipping(d, TILT, CZ, reach=3.0), dish.surface(), dish.ribs(), dish.hub()
# The arms, which once ended in the hub, have been lengthened to let it hang before the frame
for x in (CX - 3, CX + 3):
    d.box(x, PIVOT, CZ - 1, x, PIVOT, CZ + 8, log("stripped_spruce_log", "z")), d.box(x, PIVOT - 1, CZ + 3, x, PIVOT - 1, CZ + 7, log("stripped_spruce_log", "z"))

fy, fz = dish.point(FOCUS, 0, 0)[1:]
fz = round(fz)
level = DECK + 1                                # the floor around the receiver
dish.legs(top=FOCUS - 0.5)

# From the stairs, over the axle, and out over the back of the bowl
a, b = CX + 6, CX + 5
end = fz + 1
way = area(b, CZ - 6, b, end) | area(CX, end, b, end)
for x, z in way:
    for y in (WALK, WALK + 1, WALK + 2):
        if z > CZ + 1 and (x, y, z) not in dish.skin:
            d.blocks.pop((x, y, z), None)
floor(d, {(x, z) for x, z in way if z > CZ + 1}, WALK)
stile(d, CZ, CZ - 5, CZ + 2)
d.blocks.pop((b, WALK + 1, CZ + 1 + 1), None)
for z in range(CZ - 5, CZ - 1):
    d.blocks.pop((b - 1, WALK + 3, z), None)
d.box(b - 1, WALK + 1, CZ - 6, b - 1, WALK + 1, CZ - 6, BARS), d.set(b - 1, WALK, CZ - 6, GRATING)
d.box(b, WALK + 1, CZ - 7, a, WALK + 1, CZ - 7, BARS), d.box(b, WALK, CZ - 7, a, WALK, CZ - 7, GRATING)

# Down through the bowl to the receiver
lz = end
d.blocks.pop((CX, WALK, lz), None)
for y in range(level, WALK + 1):
    d.set(CX, y, lz, "ladder[facing=south]")
    d.set(CX, y, lz - 1, STEEL if y > level + 4 else d.get(CX, y, lz - 1))
dish.receiver()
for y in range(level, WALK + 1):
    if d.get(CX, y, lz - 1) is None:
        d.set(CX, y, lz - 1, STEEL)
    d.set(CX, y, lz, "ladder[facing=south]")
deck = {(x, z) for x, z in area(CX - 3, fz - 3, CX + 3, fz + 3) if abs(x - CX) + abs(z - fz) < 6}
bridge = area(CX - 1, CZ + 8, CX, fz - 3)
for x, z in deck - {(CX, lz)}:
    for y in range(level + 1, level + 3):
        if d.get(x, y, z) == SKIN and (x, y, z) not in dish.skin and abs(x - CX) > 1:
            d.blocks.pop((x, y, z))
floor(d, deck - {(CX, lz)}, level)
for x, z in bridge:
    for y in range(level - 1, level + 3):
        d.blocks.pop((x, y, z), None)
    d.set(x, level, z, slab("spruce"))
d.clear(CX - 1, DECK + 1, CZ + 7, CX, DECK + 1, CZ + 7)
d.clear(CX - 1, level + 1, fz - 4, CX, level + 1, fz - 4)
# And a gap that they cut beside the western leg of the frame, to get past the rim that came down on the floor
for z in range(CZ, CZ + 8):
    for y in (DECK + 1, DECK + 2):
        for x in (CX - 7, CX - 6):
            if z < CZ + 7:
                d.blocks.pop((x, y, z), None)

# Props below the rim: whole trunks on planks, each with two braces
props = []
for x, near in ((4, None), (32, None), (CX - 9, 1), (CX + 9, 1)):
    column = [(y, z) for a, y, z in dish.skin if a == x]
    y, z = max(column, key=lambda at: at[1]) if near else min(column, key=lambda at: abs(at[1] - dish.vz - 2))
    for up in range(1, y):
        d.set(x, up, z, log("spruce_log", "y"))
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "spruce_planks")
    for side in (-1, 1):
        for i in range(4):
            if d.get(x + side * (4 - i), i + 1, z) is None and 0 <= x + side * (4 - i) < d.size:
                d.set(x + side * (4 - i), i + 1, z, log("stripped_spruce_log", "y"))
    props.append((x, y, z))

# Chains from the top of the frame to the far rim, and from the sides of the bowl down into the ground
for x in (CX - 8, CX + 8):
    y2, z2 = max(((y, z) for a, y, z in dish.skin if a == x), key=lambda at: at[1])
    z1 = CZ + 2
    for z in range(z1 + 1, z2 + 1):
        y = round(PIVOT + 2 + (y2 + 1 - PIVOT - 2) * (z - z1) / (z2 - z1))
        d.set(x, y, z, chain("z"))
    d.set(x, PIVOT + 2, CZ + 2, STEEL)
for x in (CX - 12, CX + 12):
    y, z = min((y, z) for a, y, z in dish.skin if a == x)
    for up in range(1, y):
        d.set(x, up, z, chain("y"))
    d.set(x, 0, z, DARK), d.set(x, 1, z, DARK)

# The place below the focus: swept, ringed with stones, a spiral of cable with its end in the middle
for x in range(d.size):
    for z in range(CZ + 8, d.size):
        r = math.hypot(x - CX, z - fz)
        if r <= 9.3:
            d.set(x, 0, z, "packed_mud" if r <= 8.4 else "coarse_dirt")
            old = d.get(x, 1, z)
            if old and (old == SKIN or "grass" in old or old in ("fern", "oxeye_daisy", STEEL)):
                d.blocks.pop((x, 1, z))
            if d.get(x, 2, z) in (BLUE, LAMP):
                d.blocks.pop((x, 2, z))
stones = ["stone", "andesite", "cobblestone", "stone_slab", "andesite_slab", "cobblestone_slab"]
for i in range(20):
    t = math.tau * (i + .5) / 20
    x, z = round(CX + 8 * math.cos(t)), round(fz + 8 * math.sin(t))
    if z < d.size:
        d.set(x, 1, z, stones[i * 5 % 6])
last = None
t = 0.0
while t < math.tau * 2.25:
    r = 0.4 + 2.55 * t / math.tau
    at = (round(CX + r * math.cos(t)), round(fz + r * math.sin(t)))
    if at != last:
        d.set(at[0], 1, at[1], "black_carpet")
        last = at
    t += 0.01
d.save()
