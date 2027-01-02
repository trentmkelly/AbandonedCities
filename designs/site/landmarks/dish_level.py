"""A dish that somebody turned by hand until it looked at the opposite ridge, due south and three degrees up. Its receiver lies on the
ground. Where it was stands a chair, and whoever stands at it (feet on layer 30) looks straight along the axis.

One gets there through the hollow hub: in from the catwalk, out through a door in the middle of the bowl, and along a narrow bridge."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, log, slab, stairs
from dish_kit import *

d = Design("dish_level", "Dish turned to the horizon", size=37, world="site")
CZ = 15
TILT = 3
base(d, CZ, "plan", cut=True)
dish = Dish(d, TILT, PIVOT + 7 * math.sin(math.radians(TILT)), CZ + 7 * math.cos(math.radians(TILT)))
tipping(d, TILT, CZ), dish.surface(), dish.ribs(), dish.hub(radius=3.4, inner=2.3)

FLOOR = WALK                                    # the same layer all the way: catwalk, hub, bridge
vertex = max(z for x, y, z in dish.skin if x == CX and y in (30, 31))
a, b = CX + 6, CX + 5

# The catwalk behind the bowl, and the way in through the side of the hub
way = area(b, CZ + 4, a, CZ + 4) | area(CX + 4, CZ + 4, b, CZ + 4)
for x, z in way | area(CX + 2, CZ + 4, CX + 3, CZ + 4):
    for y in range(FLOOR + 1, FLOOR + 4 if x < CX + 4 else FLOOR + 3):
        if (x, y, z) not in dish.skin:
            d.blocks.pop((x, y, z), None)
d.set(CX + 3, FLOOR + 3, CZ + 4, STEEL)
floor(d, way, FLOOR)
d.blocks.pop((a, FLOOR + 1, CZ + 3), None), d.blocks.pop((CX + 3, FLOOR + 1, CZ + 4), None)
d.set(CX + 3, FLOOR, CZ + 4, "smooth_stone")
for at, (s, u, w) in dish.near():
    if -5.5 < s < -0.2 and math.hypot(u, w) < 2.4 and at not in dish.skin:
        d.blocks.pop(at, None)
# Inside the hub: a round room with cabinets along its back
for z in range(CZ + 2, vertex):
    for x in range(CX - 2, CX + 3):
        if d.get(x, FLOOR, z) is None or abs(x - CX) < 2:
            d.set(x, FLOOR, z, "smooth_stone")
        for y in range(FLOOR + 1, FLOOR + 3):
            if abs(x - CX) < 2 and (x, y, z) not in dish.skin:
                d.blocks.pop((x, y, z), None)
for x in (-1, 0, 1):
    d.set(CX + x, FLOOR + 1, CZ + 2, STEEL), d.set(CX + x, FLOOR + 2, CZ + 2, LAMP if x == 0 else STEEL)
d.set(CX - 1, FLOOR + 1, CZ + 3, "lever[face=wall,facing=south]"), d.set(CX + 1, FLOOR + 1, CZ + 3, "lever[face=wall,facing=south]")
d.set(CX - 1, FLOOR + 1, CZ + 5, "barrel[facing=up]"), d.set(CX - 1, FLOOR + 2, CZ + 5, "candle[candles=2,lit=false]")
d.set(CX, FLOOR + 3, CZ + 3, LAMP), d.set(CX, FLOOR + 3, CZ + 2, STEEL)

# The door in the middle of the bowl
for y in (FLOOR + 1, FLOOR + 2):
    for z in range(CZ + 4, vertex + 2):
        d.blocks.pop((CX, y, z), None)
d.door(CX, FLOOR + 1, vertex, "south", "birch")

# A ring where the receiver was, held by the four legs
focus = round(dish.point(FOCUS, 0, 0)[2])
axis = dish.point(FOCUS, 0, 0)[1]
middle = round(axis)
for a1 in range(-3, 4):
    for b1 in range(-3, 4):
        if max(abs(a1), abs(b1)) == 3 and abs(a1) + abs(b1) < 6 or abs(a1) == abs(b1) == 2:
            d.set(CX + a1, middle + b1, focus, BLUE if 0 in (a1, b1) else STEEL)
dish.legs(top=FOCUS - 0.5, width=2.7)
bridge = area(CX, vertex + 1, CX, focus - 2)
deck = area(CX - 1, focus - 2, CX + 1, focus + 1)
for x, z in bridge | deck:
    for y in range(FLOOR + 1, FLOOR + 4):
        if (x, y, z) in dish.skin or d.get(x, y, z) in (STEEL, SKIN):
            d.blocks.pop((x, y, z), None)
floor(d, bridge | deck, FLOOR)
for x in range(CX - 1, CX + 2):                 # nothing before the chair
    d.blocks.pop((x, FLOOR + 1, focus + 2), None)
d.set(CX, FLOOR + 1, focus, stairs("birch", "north"))
d.set(CX + 1, FLOOR + 1, focus, "barrel[facing=up]"), d.set(CX + 1, FLOOR + 2, focus, "flower_pot")
d.set(CX - 1, FLOOR + 1, focus - 1, "light_gray_carpet")
d.set(CX - 2, FLOOR + 2, focus - 2, LAMP), d.set(CX + 2, FLOOR + 2, focus - 2, LAMP)

# What they took out, put down with care in the grass
for z in (27, 31):
    d.box(5, 1, z, 10, 1, z, log("spruce_log", "x"))
d.box(6, 2, 26, 9, 4, 29, STEEL), d.box(6, 2, 30, 9, 4, 30, BLUE), d.box(6, 2, 31, 9, 4, 32, STEEL)
d.box(7, 3, 24, 8, 3, 25, DARK), d.box(7, 3, 33, 8, 3, 33, DARK)
for z in (27, 31):
    d.box(6, 5, z, 9, 5, z, "brown_carpet")

# Ropes from the lower rim to windlasses, with which they held it while it turned
low = min(y for x, y, z in dish.skin if x == CX)
for x in (CX - 5, CX + 5):
    y, z = min((y, z) for a, y, z in dish.skin if a == x)
    for up in range(3, y):
        d.set(x, up, z, chain("y"))
    d.set(x, 2, z, log("spruce_log", "x")), d.set(x, 1, z, None)
    for side in (-1, 1):
        d.box(x + side, 1, z, x + side, 2, z, log("stripped_spruce_log", "y"))
        d.set(x + 2 * side, 2, z, f"lever[face=wall,facing={'east' if side > 0 else 'west'}]")
    for cell in area(x - 2, z - 1, x + 2, z + 2):
        if d.get(cell[0], 0, cell[1]) == "grass":
            d.set(cell[0], 0, cell[1], "coarse_dirt")
        if "grass" in str(d.get(cell[0], 1, cell[1])) or "fern" in str(d.get(cell[0], 1, cell[1])):
            d.blocks.pop((cell[0], 1, cell[1]), None)

# A capstan on the roof of the cabin: four arms for eight people, coupled to the big wheel
rx, ry, rz = CX - 3, DECK + 6, CZ - 3
d.set(rx, ry, rz, log("stripped_spruce_log", "y")), d.set(rx, ry + 1, rz, log("stripped_spruce_log", "y"))
for side, (dx, dz) in SIDES.items():
    if dx <= 0:
        d.set(rx + dx, ry + 1, rz + dz, log("stripped_spruce_log", "x" if dx else "z"))
# Cranks, lying where they were dropped
for x, z, side in ((CX - 2, CZ + 2, "north"), (CX + 1, CZ + 4, "east"), (CX + 3, CZ + 1, "west"), (CX - 1, CZ + 5, "south")):
    d.set(x, DECK + 1, z, f"lever[face=floor,facing={side}]")
d.set(CX + 2, DECK + 6, CZ - 3, "lever[face=floor,facing=east]")
d.set(CX, DECK + 1, CZ + 3, "grindstone[face=floor,facing=north]"), d.set(CX + 1, DECK + 1, CZ + 3, "black_carpet"), d.set(CX + 2, DECK + 1, CZ + 3, "black_carpet")
d.save()
