"""Where the fuel was kept: three white spheres on legs inside a wall of earth, a pump house, a flare stack, and one valve that is still frozen.

  The large sphere is empty. A stair winds round it to its crown, and through a manhole one climbs down into it.
  A pipe as high as a man leaves through the wall in the north.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, log, slab, stairs
from launch_kit import BARS, BLACK, GREY, LAMP, ORANGE, PALE, QUARTZ, STEEL, WHITE, Pen, button, chain, lever

d = Design("launch_tanks", "Fuel tanks", size=37, world="site")
pen = Pen(d)
rnd = d.random

# ---- Earth wall, four high, with a path along its top, and a concrete lining inside
RISE = {0: 1, 1: 2, 2: 3, 3: 4, 4: 4, 5: 3}
for x in range(37):
    for z in range(37):
        edge = min(x, z, 36 - x, 36 - z)
        if edge < 6:
            high = RISE[edge]
            d.box(x, 0, z, x, high - 1, z, "dirt")
            d.set(x, high, z, "grass" if edge != 3 else "gravel")
        elif edge == 6:
            d.box(x, 0, z, x, 3, z, "foundation")
            d.set(x, 4, z, "trim_slab")
        else:
            d.set(x, 0, z, "paving_2" if (x - 7) % 6 == 0 or (z - 7) % 6 == 0 else "paving")
for x1, x2 in ((15, 15), (21, 21)):                               # The way in
    d.box(x1, 0, 30, x2, 4, 36, "foundation")
    d.box(x1, 5, 30, x2, 5, 36, "trim_slab")
d.clear(16, 1, 30, 20, 5, 36)
d.box(16, 0, 30, 20, 0, 36, "paving")
d.box(16, 0, 31, 20, 0, 31, lambda x, y, z: ORANGE if x % 2 else BLACK)
for x in (15, 21):
    d.box(x, 5, 35, x, 6, 36, "foundation")
    d.set(x, 7, 36, LAMP)
    d.set(x, 7, 35, "trim_slab")
d.set(16, 1, 35, "wood_fence_gate[facing=south,open=true,in_wall=false]")
d.set(20, 1, 35, "wood_fence_gate[facing=south,open=true,in_wall=false]")
d.box(29, 4, 34, 35, 4, 34, "foundation")
pen.sign(pen.face("south", 34), 29, 5, 7, 9, panel=WHITE, margin=0)
d.box(29, 14, 34, 35, 14, 34, slab("trim"))
for side, x in (("west", 29), ("east", 7)):                       # Steps up to the path on the wall
    for i in range(4):
        z = 20 + i
        d.box(x, 1, z, x, i + 1, z, "foundation")
        d.set(x, i + 1, z, stairs("trim", "south"))
    d.box(x, 1, 24, x, 4, 24, "foundation")
    d.set(x + (1 if x > 18 else -1), 4, 24, "foundation")


# ---- Spheres


def sphere(cx, cy, cz, radius, bands, inside=None):
    for x in range(int(cx - radius) - 1, int(cx + radius) + 2):
        for y in range(int(cy - radius) - 1, int(cy + radius) + 2):
            for z in range(int(cz - radius) - 1, int(cz + radius) + 2):
                r = math.dist((x, y, z), (cx, cy, cz))
                if r <= radius:
                    if r > radius - 1.3:
                        d.set(x, y, z, ORANGE if y in bands else WHITE)
                    elif inside:
                        d.set(x, y, z, inside)


def legs(cx, cz, radius, count, top, foot="foundation"):
    for n in range(count):
        a = math.tau * (n + 0.5) / count
        x, z = round(cx + radius * math.cos(a)), round(cz + radius * math.sin(a))
        d.box(x, 1, z, x, top, z, PALE)
        d.set(x, 1, z, foot)
        d.set(x, 2, z, ORANGE)


AX, AY, AZ = 15, 15, 15
legs(AX, AZ, 6, 8, AY - 1)
sphere(AX, AY, AZ, 6.6, (AY,))
BX, BY, BZ = 24, 10, 24
legs(BX, BZ, 4.3, 6, BY - 1)
sphere(BX, BY, BZ, 4.7, (BY,), PALE)
CX, CY, CZ = 26, 8, 12
legs(CX, CZ, 3, 4, CY - 1)
sphere(CX, CY, CZ, 3.4, (CY,), PALE)

# The stair round the large one
ring = []
for step in range(0, 720):
    a = math.radians(70 + step / 2)
    at = (round(AX + 8 * math.cos(a)), round(AZ + 8 * math.sin(a)))
    if not ring or at != ring[-1]:
        if ring and at[0] != ring[-1][0] and at[1] != ring[-1][1]:     # Keep to the outer side round corners
            a1, a2 = (at[0], ring[-1][1]), (ring[-1][0], at[1])
            ring.append(max(a1, a2, key=lambda p: math.dist(p, (AX, AZ))))
        ring.append(at)
CROWN = AY + 7                                                    # The platform on top
half = 1                                                          # In halves: the height of each step
walk = []
for x, z in ring:
    if half > CROWN * 2 + 1:
        break
    walk.append((x, half, z))
    half += 1
last = len(walk)
for x, h, z in walk:
    y = (h + 1) // 2
    d.clear(x, y, z, x, y + 3, z)
    d.set(x, y, z, slab("polished_andesite") if h % 2 else STEEL)
taken = {(x, z): (h + 1) // 2 for x, h, z in walk}
for x, h, z in walk:                                              # A railing on its outer side, brackets to the sphere
    y = (h + 1) // 2
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        px, pz = x + dx, z + dz
        if (px, pz) not in taken and math.dist((px, pz), (AX, AZ)) > 8.3 and y > 3:
            d.set(px, y, pz, slab("polished_andesite", top=True))
            d.set(px, y + 1, pz, BARS)
ex, eh, ez = walk[-1]
d.line(ex, CROWN, ez, AX, CROWN, AZ, STEEL)
for x in range(37):                                               # From its end to the crown
    for z in range(37):
        r = math.dist((x, z), (AX, AZ))
        if r < 2.9:
            d.set(x, CROWN, z, STEEL)
        elif 2.9 <= r < 3.7:
            d.set(x, CROWN, z, ORANGE)
            d.set(x, CROWN + 1, z, BARS)
length = math.dist((ex, ez), (AX, AZ))
for n in range(0, int(length * 4)):
    t = n / (length * 4)
    for off in (-0.7, 0, 0.7):
        x = round(ex + (AX - ex) * t + off * (ez - AZ) / length)
        z = round(ez + (AZ - ez) * t - off * (ex - AX) / length)
        if (x, z) not in taken or taken[x, z] >= CROWN:
            d.set(x, CROWN, z, STEEL)
            if off == 0:
                d.clear(x, CROWN + 1, z, x, CROWN + 3, z)
d.clear(ex, CROWN + 1, ez, ex, CROWN + 3, ez)
# Down through the manhole
d.box(AX, AY - 6, AZ, AX, CROWN, AZ, PALE)
d.box(AX, AY - 5, AZ + 1, AX, CROWN, AZ + 1, "ladder[facing=south]")
d.set(AX, CROWN + 1, AZ, ORANGE)
d.set(AX, CROWN + 2, AZ, LAMP)
d.set(AX + 1, CROWN + 1, AZ + 1, "spruce_trapdoor[facing=west,half=bottom,open=true]")
d.set(AX, AY + 4, AZ - 1, LAMP)
# Somebody came here to play, because of the echo
d.set(AX + 2, AY - 5, AZ + 2, "note_block")
pen.chair(AX + 2, AY - 5, AZ + 1, "south", "spruce")
d.set(AX - 2, AY - 5, AZ + 1, "lectern[facing=east]")
d.set(AX - 2, AY - 5, AZ - 1, "white_candle[candles=3,lit=false]")
d.loot(AX - 1, AY - 5, AZ - 2, "treasure", "south")

# ---- Pipes
for z in range(0, 21):                                            # The large one, to the pad
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            collar = z % 5 == 0
            if a and b:
                block = PALE if collar else stairs(QUARTZ, "east" if a < 0 else "west", top=b < 0)
            else:
                block = PALE if collar else ORANGE if z % 10 == 3 else QUARTZ
            d.set(18 + a, 2 + b, z, block)
d.box(17, 1, 21, 19, 3, 21, GREY)
d.box(16, 0, 0, 20, 4, 6, lambda x, y, z: "foundation" if x in (16, 20) or y == 0 or y == 4 else None)
d.box(16, 5, 0, 20, 5, 5, lambda x, y, z: "grass" if z > 0 else "trim_slab")
d.mark(18, 2, 0, "pipe", "north")
# Over it on a small bridge
for x, side in ((16, "east"), (20, "west")):
    d.box(x, 1, 10, x, 3, 11, PALE)
    d.box(x, 4, 10, x, 4, 11, stairs("polished_andesite", side))
    for i, y in ((1, 3), (2, 2), (3, 1)):
        px = x - i if x < 18 else x + i
        if d.get(px, y, 10) is None and d.get(px, y, 11) is None:
            d.box(px, 1, 10, px, y, 11, PALE)
            d.box(px, y, 10, px, y, 11, stairs("polished_andesite", side))
d.box(17, 4, 10, 19, 4, 11, STEEL)
COPPER = "waxed_copper_block"
d.box(AX, 4, AZ, AX, AY - 7, AZ, COPPER)                          # From the large sphere
d.box(AX, 4, AZ, 18, 4, AZ, COPPER)
d.box(BX, 4, BZ, BX, BY - 5, BZ, COPPER)                          # From the middle one, past the cold valve
d.box(BX, 2, BZ, BX, 4, BZ, COPPER)
d.box(20, 2, BZ, BX, 2, BZ, COPPER)
d.box(19, 2, 22, 19, 2, BZ, COPPER)
d.box(CX, 2, CZ, CX, CY - 4, CZ, COPPER)                          # From the small one
d.box(20, 2, CZ + 3, CX, 2, CZ + 3, COPPER)
d.box(CX, 2, CZ, CX, 2, CZ + 3, COPPER)
for x in (21, 24):
    d.set(x, 1, CZ + 3, GREY)
d.box(14, 2, 24, 18, 2, 24, COPPER)                               # To the pumps
d.box(18, 2, 22, 18, 2, 24, COPPER)
d.set(16, 1, 24, GREY)
d.set(16, 3, 24, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(23, 3, CZ + 3, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(17, 1, 24, GREY)
# The valve, under ice since nobody knows when
VX, VZ = 22, 24
d.set(VX, 3, VZ, ORANGE)
d.set(VX, 4, VZ, "iron_trapdoor[facing=north,half=bottom,open=false]")
for x in range(VX - 5, VX + 6):
    for z in range(VZ - 5, VZ + 5):
        for y in range(1, 6):
            r = math.dist((x, y * 1.3, z), (VX, 2.6, VZ)) + rnd.random() * 1.1
            if d.get(x, y, z) is None and (y == 1 or d.get(x, y - 1, z) not in (None, "snow[layers=2]", "snow[layers=1]", "snow[layers=3]")) and 7 <= x and z < 30:
                if r < 2.1:
                    d.set(x, y, z, "blue_ice" if rnd.random() < 0.3 else "packed_ice")
                elif r < 2.9:
                    d.set(x, y, z, "snow_block" if rnd.random() < 0.7 else "packed_ice")
                elif r < 5 and y < 3:
                    d.set(x, y, z, f"snow[layers={max(1, 4 - int(r - 1.6))}]")
d.clear(VX, 3, VZ + 1, VX, 4, VZ + 3)
d.set(VX, 2, VZ + 1, "packed_ice")
d.set(VX, 1, VZ + 1, "packed_ice")
d.set(VX, 1, VZ + 2, "snow_block")
for n in range(1, 4):                                             # Icicles on the pipe and the nearest legs
    d.set(VX + n - 2, 1, VZ, "blue_ice")
d.box(BX, 4, BZ, BX, 5, BZ, "packed_ice")
d.set(20, 1, 27, "orange_wool")                                   # Gloves and a scarf lie where it is cold, in the middle of summer
d.set(21, 1, 28, "spruce_stairs[facing=south,half=bottom]")

# ---- Pump house
X1, Z1, X2, Z2 = 8, 22, 13, 28
d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
d.box(X1 + 1, 0, Z1 + 1, X2 - 1, 0, Z2 - 1, PALE)
d.walls(X1, 1, Z1, X2, 4, Z2, "wall")
d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
d.box(X1, 1, Z1 + 1, X1, 4, Z2 - 1, "wall")
for x in (X1, X2):
    for z in (Z1, Z2):
        d.box(x, 1, z, x, 4, z, "accent")
d.box(X1 - 1, 5, Z1 - 1, X2 + 1, 5, Z2 + 1, slab("roof"))
d.box(X1, 5, Z1, X2, 5, Z2, "roof")
d.box(X1 + 1, 6, Z1 + 1, X2 - 1, 6, Z2 - 1, slab("roof"))
d.clear(X2, 1, 26, X2, 2, 26)
d.door(X2, 1, 26, "west")
d.set(X2, 3, 26, LAMP)
d.box(X2, 2, 27, X2, 3, 27, "glass_pane")
d.box(10, 2, Z2, 11, 3, Z2, "glass_pane")
d.box(10, 2, Z1, 11, 3, Z1, "glass_pane")
d.box(9, 1, 24, 11, 1, 24, GREY)                                  # Two pumps
d.box(9, 2, 24, 10, 2, 24, ORANGE)
d.set(11, 2, 24, STEEL)
d.box(12, 2, 24, 13, 2, 24, COPPER)
d.set(12, 1, 24, "air")
d.set(10, 3, 24, lever("east"))
d.set(9, 1, 27, "barrel[facing=up]")
d.set(9, 2, 27, "flower_pot")
pen.chair(10, 1, 27, "east", "spruce")
d.box(12, 1, 23, 12, 3, 23, PALE)
d.set(12, 2, 23, LAMP)
d.loot(9, 1, 26, "tools", "east")
d.set(9, 3, 23, "target")
d.set(11, 4, 26, LAMP)

# ---- Flare stack on the corner of the wall
fx, fz = 32, 4
d.box(fx - 1, 4, fz - 1, fx + 1, 5, fz + 1, "foundation")
for y in range(6, 24):
    d.set(fx, y, fz, WHITE if y // 3 % 2 else ORANGE)
d.set(fx, 24, fz, "polished_blackstone_wall")
d.box(fx, 6, fz + 1, fx, 20, fz + 1, "ladder[facing=south]")
d.box(fx - 1, 20, fz - 1, fx + 1, 20, fz + 1, STEEL)
d.set(fx, 20, fz, ORANGE)
d.set(fx, 20, fz + 1, "ladder[facing=south]")
pen.rail(fx - 1, 21, fz - 1, fx + 1, fz - 1)
pen.rail(fx - 1, 21, fz, fx - 1, fz + 1)
pen.rail(fx + 1, 21, fz, fx + 1, fz + 1)
d.set(fx, 5, fz + 2, stairs("trim", "north"))
d.set(fx, 5, fz + 1, "foundation")
d.line(fx - 1, 5, fz, CX, 5, fz, COPPER)
d.line(CX, 5, fz, CX, 5, 7, COPPER)
d.line(CX, 5, 7, CX, 5, CZ - 3, COPPER)
for y in (10, 16):                                                # Guys
    for side in (-1, 1):
        d.set(fx + side, y, fz, GREY)

# ---- On the wall: water cannons at the corners, lamps, a bench
for x, z in ((4, 4), (4, 32), (32, 32)):
    d.box(x - 1, 4, z - 1, x + 1, 4, z + 1, "paving_2")
    d.set(x, 5, z, "red_concrete")
    d.set(x, 6, z, "lightning_rod[facing=" + ("east" if x < 18 else "west") + "]")
for x, z, arms in ((4, 16, ("east",)), (32, 18, ("west",)), (12, 32, ("north",)), (26, 4, ("south",))):
    pen.lamp_post(x, 5, z, 4, arms)
    d.set(x, 4, z, "paving_2")
d.box(4, 5, 21, 4, 5, 22, stairs("wood", "west"))
d.set(4, 5, 23, "barrel[facing=up]")
d.set(4, 6, 23, "flower_pot")
for x, z in ((28, 17), (28, 18), (9, 9), (10, 9)):                # Drums
    d.box(x, 1, z, x, 1 + (x + z) % 2, z, "waxed_copper_block" if x < 12 else "blue_terracotta")
d.save()
