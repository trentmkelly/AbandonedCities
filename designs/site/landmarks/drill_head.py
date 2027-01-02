"""The point of the great drill, where it comes out through the roof of the Nether. Drawn the right way up, its tip on layer 0.

  0..25    a cone with two screws around it, wide enough to walk down on, teeth along their edges
  13..24   a chamber in the nose, with a slit to look down through and a hatch low on the screw
  25..33   the collar: the gear room, and hatches onto the top of both screws
  33..47   the hollow drill string with its ladder and ledges, inside what is left of the lining of the borehole
  38..47   the rock it tore open
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depths_kit import *
from kit import Design

d = Design("drill_head", "Drill head", type="ceiling", size=33, world="site")
C = 16
TOP = 47
SHOULDER = 28                                                     # Where the cone ends and the collar begins
PITCH = 16                                                        # Two screws, so they lie eight layers apart
CHAMBER = 14                                                      # The floor of the nose chamber


def polar(x, z):
    return math.hypot(x - C, z - C), math.atan2(z - C, x - C) % math.tau


def core(y):
    return 0.7 + 7.4 * (max(0, y) / SHOULDER) ** 0.9


def reach(y):
    """How far the screw stands out."""
    return core(y) + min(5.3, 1.1 + 0.19 * y)


def skin(x, y, z):
    """Dark steel, scorched and streaked towards the tip."""
    n = lumps(x, y * 0.5, z, 2.6)
    if y < 4:
        return "iron_block" if y < 3 else PALE
    if y < 13:
        return pick(((.3, "blackstone"), (.25, "smooth_basalt"), (.25, "polished_blackstone"), (.2, GREY)), n * 1.6 - .3)
    return pick(((.3, "polished_blackstone"), (.4, GREY), (.3, STEEL)), n * 1.6 - .3)


for y in range(0, SHOULDER + 1):
    disc(d, C, y, C, -1, core(y), skin)

# The screws. `turn` makes them end exactly in front of the two hatches, south and north
turn = math.pi / 2 - math.tau * (SHOULDER % PITCH) / PITCH
edge_places = []
for x in range(33):
    for z in range(33):
        r, a = polar(x, z)
        for k in range(-1, 6):
            h = PITCH * (((a - turn) % math.tau) / math.tau + k / 2)
            if not 2 <= h <= SHOULDER + .6:
                continue
            y = math.floor(h)
            if not core(y) - .5 < r <= reach(y):
                continue
            rim = r > reach(y) - 1.15
            worn = pick(((.3, "iron_block"), (.35, "polished_diorite"), (.35, PALE)), noise(x, y, z))
            d.set(x, y, z, worn if rim else skin(x, y, z) if h % 1 >= .5 else slab("polished_blackstone" if y > 8 else "blackstone"))
            # Thicker towards the middle, and a lip that hangs down along the edge
            if y > 4:
                if r < core(y) + 1.7:
                    d.set(x, y - 1, z, skin(x, y - 1, z))
                elif rim and h % 1 < .5:
                    d.set(x, y - 1, z, worn)
            if rim:
                edge_places.append((x, y, z, r, a, h))

# Teeth: one bright wedge every few steps along the edge
for k in range(2):
    h = 4.0
    while h < SHOULDER - 1.5:
        a = turn + math.tau * (h / PITCH - k / 2)
        r, y = reach(h), math.floor(h)
        x, z = round(C + (r + .55) * math.cos(a)), round(C + (r + .55) * math.sin(a))
        d.set(x, y, z, "iron_block")
        d.set(x, y - 1, z, "iron_block")
        x, z = round(C + (r - .5) * math.cos(a)), round(C + (r - .5) * math.sin(a))
        d.set(x, y - 1, z, PALE)
        h += PITCH * 4.6 / (math.tau * (r + 1))

# ------------------------------------------------------------------------------------------------ The collar

RIM = 10.4
B = SHOULDER                                                      # Everything in the collar counts from here
for y in range(B, B + 7):
    wide = RIM + (.7 if y - B in (0, 1, 5, 6) else 0)
    disc(d, C, y, C, 8.2, wide, lambda x, y, z: hazard(round(polar(x, z)[1] * 10), y, 0) if y - B in (3, 4) else STEEL if y - B in (0, 1, 5, 6) else GREY)
for k in range(16):                                               # Bolts
    a = math.tau * (k + .5) / 16
    d.set(round(C + 11.2 * math.cos(a)), B + 5, round(C + 11.2 * math.sin(a)), CUT)
disc(d, C, B, C, -1, 8.3, lambda x, y, z: GRATE if (x + z) % 4 == 0 else "polished_blackstone_bricks")
# The shoulder, stepping in to the drill string
for y, r in ((B + 7, 9.6), (B + 8, 8.2), (B + 9, 6.7)):
    disc(d, C, y, C, r - 2.6, r, lambda x, y, z: pick(((.5, STEEL), (.5, GREY)), lumps(x, y, z, 2.5)))
disc(d, C, B + 7, C, -1, 9, STEEL)

# ------------------------------------------------------------------------------------------------ The string


def string(x, y, z):
    at = y % 7
    return COPPER if at == 5 else ORANGE if at == 6 else CUT if at == 4 else f"{TUBE}[axis=y]"


for y in range(B + 8, TOP + 1):
    disc(d, C, y, C, 3.3, 5.4 if y % 7 in (4, 5) else 4.5, string)
    disc(d, C, y, C, -1, 3.3, "air")

# ------------------------------------------------------------------------------------------------ The rock, torn open

ROCK = ((.5, "netherrack"), (.2, "blackstone"), (.2, "basalt[axis=y]"), (.1, "magma_block"))


def rock(x, y, z):
    r, a = polar(x, z)
    near = r < 9.5 + (y - 40) * .2
    n = lumps(x, y, z, 2.3, 7)
    if near and n > .6:
        return "magma_block" if noise(x, y, z, 3) < .45 else "blackstone"
    return "blackstone" if n < .36 or near else "netherrack"


for x in range(33):
    for z in range(33):
        r, a = polar(x, z)
        rough = lumps(x, 0, z, 3.2, 1) * 5 + lumps(x, 0, z, 1.4, 2) * 2.5
        outer = 16.8 - max(0, rough - 4) * .6
        low = 46 + abs(r - 11.5) * .3 - max(0, rough - 2.2) ** 1.5 + (1.5 if r < 8.3 else 0)
        gap = 7.1 + lumps(x, 1, z, 2.2, 4) * 1.6
        for y in range(36, TOP + 1):
            if r > gap - (y - 42) * .25 and r <= outer + (y - 44) and y >= low:
                d.set(x, y, z, rock)
# The very top joins the rock all over
for x in range(33):
    for z in range(33):
        r, a = polar(x, z)
        if 6.2 < r < 16.9 and (x, TOP, z) not in d.blocks:
            d.set(x, TOP, z, rock)

# What is left of the lining of the borehole: torn sheets, bent outwards
for k in range(44):
    a = math.tau * k / 44
    torn = 39.5 + 5 * lumps(round(9 * math.cos(a)), 0, round(9 * math.sin(a)), 2.4, 11)
    for step in range(60):
        y = TOP - step / 4
        if y < torn:
            break
        r = 6.9 + max(0, torn + 3.2 - y) ** 1.4 * .5
        x, z = round(C + r * math.cos(a)), round(C + r * math.sin(a))
        d.set(x, round(y), z, pick(((.35, CUT), (.3, COPPER), (.2, RUST), (.15, "iron_block")), lumps(x, round(y), z, 2, 9) * 1.5 - .25))

# Chains: four that still hold the collar, and others that hold nothing any more
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    x, z = round(C + 10.6 * math.cos(a)), round(C + 10.6 * math.sin(a))
    d.set(x, B + 7, z, CUT)
    y = B + 8
    while y <= TOP and (x, y, z) not in d.blocks:
        d.set(x, y, z, CHAIN)
        y += 1


def hang(x, z, length, end):
    """A chain from the rock down, and what is left on its end."""
    y = TOP
    while (x, y, z) in d.blocks and y > 30:
        y -= 1
    for i in range(length):
        d.set(x, y - i, z, CHAIN)
    for i, block in enumerate(end):
        d.set(x, y - length - i, z, block)


hang(28, 14, 11, [STEEL, "lightning_rod[facing=down]"])
hang(5, 21, 15, [f"{TUBE}[axis=y]", f"{TUBE}[axis=y]", f"{TUBE}[axis=y]", COPPER])
hang(20, 29, 8, ["polished_blackstone", "iron_bars"])
hang(11, 4, 6, [STEEL])
hang(25, 25, 19, [STEEL, "lightning_rod[facing=down]"])
hang(4, 12, 7, [COPPER, f"{TUBE}[axis=y]", f"{TUBE}[axis=y]"])

# Broken pipe, thrown about when it came through
for (x, y, z), (dx, dy, dz), n in (((27, 46, 8), (.45, -1, -.3), 12), ((7, 46, 27), (-.3, -1, .25), 15), ((6, 46, 7), (-.2, -1, -.35), 9), ((26, 46, 27), (.25, -1, .1), 8)):
    for i in range(n):
        px, py, pz = x + dx * i, y + dy * i, z + dz * i
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if i < n - 1 or (a + b) % 2 == 0:
                d.set(min(32, max(0, round(px) + a)), round(py), min(32, max(0, round(pz) + b)), COPPER if i % 6 == 4 else f"{TUBE}[axis=y]")

# ------------------------------------------------------------------------------------------------ Inside

LADDER = "ladder[facing=south]"
# The string: a ladder against the north side, with a ledge every six or seven layers. The hole is always at the ladder
for y in (46, 41):
    disc(d, C, y, C, -1, 3.3, lambda x, y, z: GRATE if (x + z) % 3 == 0 else "polished_blackstone_bricks")
    d.set(C + 2, y + 1, C, LAMP)
d.box(C - 1, B + 8, C - 3, C + 1, TOP, C - 3, "polished_deepslate")
d.box(C, B + 1, C - 2, C, TOP, C - 2, LADDER)
d.set(C, 47, C - 2, LADDER)
d.set(C - 2, 47, C + 1, "polished_blackstone_brick_stairs[facing=west]")
d.set(C + 1, 42, C + 2, "cauldron")

# The gear room in the collar
for y in range(B + 1, B + 7):
    disc(d, C, y, C, -1, 8.2, "air")
# A ring with teeth on its inside, and three wheels that run in it, all below the ceiling
for y in (B + 5, B + 6):
    disc(d, C, y, C, 7.2, 8.3, lambda x, y, z: COPPER if (x + z) % 2 else STEEL)
for k in range(3):
    a = math.tau * k / 3 + math.pi / 2
    gx, gz = C + 4.6 * math.cos(a), C + 4.6 * math.sin(a)
    disc(d, round(gx), B + 5, round(gz), -1, 2.3, lambda x, y, z: CUT)
    disc(d, round(gx), B + 6, round(gz), -1, 1.1, STEEL)
    d.set(round(gx), B + 5, round(gz), STEEL)
    d.set(round(gx), B + 4, round(gz), LAMP)
d.box(C - 1, B + 1, C - 3, C + 1, B + 7, C - 3, STEEL)
d.box(C, B + 1, C - 2, C, B + 7, C - 2, LADDER)

# The chamber in the nose
for y in range(CHAMBER + 1, SHOULDER):
    disc(d, C, y, C, -1, core(y) - 1.5, "air")
disc(d, C, CHAMBER, C, -1, core(CHAMBER) - 1, "polished_blackstone_bricks")
for y in range(CHAMBER + 1, SHOULDER):                            # Lined, so that one sees something in there
    disc(d, C, y, C, core(y) - 1.5, core(y) - .75, ORANGE if y == 23 else CUT if y % 4 == 3 else "polished_andesite")
d.box(C, CHAMBER + 1, C - 3, C, SHOULDER - 1, C - 3, STEEL)
d.box(C, CHAMBER + 1, C - 2, C, SHOULDER, C - 2, LADDER)
for y in (21,):                                                   # A ledge halfway, around the ladder's side only
    disc(d, C, y, C, -1, core(y) - 1.4, lambda x, y, z: GRATE if z < C - 1 or abs(x - C) > 2 else None)
    d.set(C, y, C - 2, LADDER)


def way_out(y, a, high=2, width=1, sill=None):
    """An opening through the wall at this angle, from the inside to the screw."""
    for t in range(0, 60):
        r = core(y) - 2.2 + t / 10 if y < SHOULDER else 7.5 + t / 10
        if r > (core(y) + .6 if y < SHOULDER else 12.4):
            break
        for w in range(-(width // 2), width // 2 + 1):
            x = round(C + r * math.cos(a) - w * math.sin(a))
            z = round(C + r * math.sin(a) + w * math.cos(a))
            for up in range(high):
                d.set(x, y + up, z, "air")
            yield x, z


# Hatches in the collar, south and north, each with a ledge in front of it where its screw begins
for side, s in (("south", 1), ("north", -1)):
    for z in (C + 9 * s, C + 10 * s, C + 11 * s):
        for x in (C - 1, C, C + 1):
            for y in (B + 1, B + 2):
                d.set(x, y, z, "air")
    for z in (C + 11 * s, C + 12 * s, C + 13 * s):
        for x in range(C - 2, C + 3):
            d.set(x, B, z, GRATE if z != C + 13 * s else STEEL)
    for x in (C - 2, C + 2):
        for y in range(B + 1, B + 4):
            d.set(x, y, C + 10 * s, CUT)
    for x in range(C - 2, C + 3):
        d.set(x, B + 3, C + 10 * s, CUT)
        d.set(x, B + 3, C + 11 * s, ORANGE)
    d.set(C, B + 4, C + 11 * s, LAMP)
    for x in (C - 1, C + 1):                                      # The hatch itself, folded back
        d.set(x, B + 1, C + 9 * s, f"iron_door[facing={opposite(side)},half=lower,hinge={'left' if (x < C) == (s < 0) else 'right'},open=true]")
        d.set(x, B + 2, C + 9 * s, f"iron_door[facing={opposite(side)},half=upper,hinge={'left' if (x < C) == (s < 0) else 'right'},open=true]")
# A low hatch, from the nose onto the screw, so that one can climb around the outside and come in again
low = turn + math.tau * 14.7 / PITCH
for x, z in list(way_out(CHAMBER + 1, low, high=2, width=1)):
    if polar(x, z)[0] > 3:
        d.set(x, CHAMBER, z, CUT)
# Slits to look down through, left and right of it
for turned in (1.5, 3.1, 4.7):
    for x, z in list(way_out(CHAMBER + 2, low + turned, high=1)):
        d.set(x, CHAMBER + 1, z, "polished_blackstone_bricks")
        if polar(x, z)[0] > 4.4:
            d.set(x, CHAMBER + 2, z, BARS)


def inside(x, y, z, block):
    """Furniture, which must have a floor under it and an empty place."""
    if d.get(x, y, z) != "air" or d.get(x, y - 1, z) in (None, "air"):
        print("No room for", block, "at", x, y, z, d.get(x, y, z), d.get(x, y - 1, z))
    d.set(x, y, z, block)


# The nose: somebody sat here and looked out, for a long time
N = CHAMBER + 1
inside(C + 3, N, C + 1, "loot:treasure[facing=west]")
inside(C - 2, N, C + 1, "polished_blackstone_stairs[facing=east]")
inside(C - 3, N, C, "smooth_stone")
inside(C - 3, N + 1, C, "flower_pot")
inside(C + 2, N, C - 1, "cauldron")
for y, k in ((17, 0), (17, 2), (24, 1), (24, 3)):                  # Lamps in the wall, where it is thick
    a = low + .7 + k * math.pi / 2
    d.set(round(C + (core(y) - .9) * math.cos(a)), y, round(C + (core(y) - .9) * math.sin(a)), LAMP)
# The ledge above it, with spare teeth
inside(C + 4, 22, C + 1, "iron_block")
inside(C - 4, 22, C, "loot:tools[facing=east]")
inside(C + 3, 22, C + 3, "grindstone[face=floor,facing=west]")

# The gear room: a bench, lockers, a seat by the south hatch, and a lunch
G = B + 1
for z in (C - 2, C - 1, C, C + 1):
    inside(C - 7, G, z, STEEL if z != C else "stonecutter[facing=east]")
    if z != C:
        d.set(C - 7, G + 1, z, "iron_trapdoor[facing=east,half=bottom,open=false]")
inside(C - 6, G, C - 4, "blast_furnace[facing=south]")
inside(C - 5, G, C - 5, "anvil[facing=east]")
for z in (C - 1, C, C + 1):
    inside(C + 7, G, z, "waxed_cut_copper")
    inside(C + 7, G + 1, z, "loot:tools[facing=west]" if z == C else "iron_trapdoor[facing=west,half=bottom,open=true]")
inside(C + 5, G, C + 5, "polished_blackstone_stairs[facing=east]")
inside(C + 5, G, C + 4, "polished_blackstone_stairs[facing=east]")
inside(C + 3, G, C + 6, "cauldron")
inside(C - 5, G, C + 5, "polished_blackstone")
d.set(C - 5, G + 1, C + 5, "cake[bites=4]")
inside(C - 4, G, C + 5, "polished_blackstone_stairs[facing=east]")
inside(C - 5, G, C + 4, "polished_blackstone_stairs[facing=north]")
for s in (-1, 1):                                                 # Rails at the ends of the ledges where the screw does not begin
    d.set(C - 3 * s, B + 1, C + 12 * s, BARS) if (C - 3 * s, B, C + 12 * s) in d.blocks else None
for k in range(8):                                                # Lamps around the collar, and work lights on the shoulder
    a = math.tau * (k + .5) / 8
    d.set(round(C + 10.6 * math.cos(a)), B + 2, round(C + 10.6 * math.sin(a)), LAMP)

for (x, y, z), block in list(d.blocks.items()):                   # Nothing of the lining shows outside
    if CHAMBER < y < SHOULDER and block in (ORANGE, CUT, "polished_andesite") and polar(x, z)[0] <= core(y) - .7 and any(beside not in d.blocks for beside in neighbours((x, y, z))):
        d.set(x, y, z, skin(x, y, z))

d.mark(C, TOP, C, "tunnel")
d.save()
explore(d, [(16, 47, 15)], 'the ladder')
