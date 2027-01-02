"""The free-fall tower of the old park, and the better way down.

A ladder climbs inside the lattice, with a landing every twelve blocks. At the third one the ring of seats got stuck long ago. At the top, under
the star, a deck reaches out with a round hole in it and a springboard, and exactly below lies the pool, with a star on its bottom. People have left
their shoes at the edge.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs
from park_kit import *

d = Design("park_drop_tower", "Free-fall tower", size=19, world="site")
CX, TZ = 9, 5                                                  # the middle of the tower
PX, PZ = 9, 12                                                 # the middle of the pool and of the hole above it
TOP, RIDE = 48, 36
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"

# ---------------------------------------------------------------- ground and pool
d.box(0, 0, 0, 18, 0, 18, "paving")
for x in range(19):
    for z in range(19):
        if (x in (0, 18) or z == 0) and not 7 <= x <= 11:
            d.set(x, 0, z, "grass")
d.box(PX - 5, -5, PZ - 5, PX + 5, 0, PZ + 5, "trim")
for x in range(PX - 4, PX + 5):
    for z in range(PZ - 4, PZ + 5):
        d.box(x, -4, z, x, 0, z, "water")
        dx, dz = x - PX, PZ - z
        star = in_star(dx, dz, 5.1, 0.5)
        d.set(x, -5, z, YELLOW if star else "light_blue_concrete" if (x + z) % 2 else "cyan_concrete")
for x, z in ((8, 12), (10, 12)):
    d.set(x, -5, z, BLACK)
for x in (8, 9, 10):
    d.set(x, -5, 13, "red_concrete")
for x in (PX - 4, PX + 4):
    for z in (PZ - 4, PZ + 4):
        d.set(x, -5, z, LAMP)
        d.set(x, 0, z, "trim_slab[type=bottom,waterlogged=true]")   # a step in each corner, to climb out
for x in range(PX - 5, PX + 6):
    for z in range(PZ - 5, PZ + 6):
        if max(abs(x - PX), abs(z - PZ)) == 5:
            d.set(x, 0, z, PINK if (x + z) % 2 else WHITE)
d.loot(PX - 4, -4, PZ, "treasure", "east")

# ---------------------------------------------------------------- the tower
d.box(CX - 3, 0, TZ - 3, CX + 3, 0, TZ + 2, "foundation")
for x in (CX - 2, CX + 2):
    for z in (TZ - 2, TZ + 2):
        for y in range(1, TOP):
            d.set(x, y, z, LAMP if y % 6 == 3 else PINK if y // 6 % 2 else WHITE)
        d.box(x, 1, z, x, 2, z, "foundation")
for y in range(4, TOP, 1):
    step = y % 6
    for i in range(-1, 2):
        if step == 5:                                          # a belt, and a cross of bars in every field
            block = YELLOW
        elif abs(i) == (1 if step in (0, 4) else 0) or step in (1, 3):
            block = BARS
        else:
            block = None
        if block:
            for x, z in ((CX + i, TZ - 2), (CX - 2, TZ + i), (CX + 2, TZ + i), (CX + i, TZ + 2)):
                d.set(x, y, z, block)
d.box(CX, 1, TZ, CX, TOP, TZ, "light_gray_concrete")
for y in (12, 24, RIDE):                                       # landings
    d.box(CX - 1, y, TZ - 1, CX + 1, y, TZ + 1, GRATE), d.set(CX, y, TZ, "light_gray_concrete")
    d.set(CX - 1, y + 1, TZ - 1, stairs("spruce", "north")) if y != RIDE else None
for x in range(CX - 1, CX + 2):                                # the ways in at the foot: left, right
    d.box(CX - 2, 1, TZ - 1, CX - 2, 3, TZ + 1, None), d.box(CX + 2, 1, TZ - 1, CX + 2, 3, TZ + 1, None)
d.box(CX - 2, 4, TZ - 1, CX - 2, 4, TZ + 1, YELLOW), d.box(CX + 2, 4, TZ - 1, CX + 2, 4, TZ + 1, YELLOW)
d.box(CX - 1, 1, TZ + 2, CX + 1, 3, TZ + 2, "wall"), d.box(CX - 1, 1, TZ - 2, CX + 1, 3, TZ - 2, "wall"), d.box(CX - 1, 4, TZ + 2, CX + 1, 4, TZ + 2, YELLOW), d.box(CX - 1, 4, TZ - 2, CX + 1, 4, TZ - 2, YELLOW)

# the ring of seats, stuck where it is
for x in range(CX - 3, CX + 4):
    for z in range(TZ - 3, TZ + 4):
        far = max(abs(x - CX), abs(z - TZ))
        if far == 3:
            corner = abs(x - CX) == 3 and abs(z - TZ) == 3
            d.set(x, RIDE, z, YELLOW if corner else PINK)
            if corner:
                d.box(x, RIDE + 1, z, x, RIDE + 3, z, YELLOW)
            else:
                side = "north" if z > TZ and abs(z - TZ) == 3 else "south" if abs(z - TZ) == 3 else "west" if x > CX else "east"
                d.set(x, RIDE + 1, z, stairs("crimson", side))
            d.set(x, RIDE + 4, z, PINK if not corner else YELLOW), d.set(x, RIDE + 5, z, LAMP if (x + z) % 2 == 0 and not corner else None)
for x, z in ((CX - 2, TZ), (CX + 2, TZ), (CX, TZ + 2), (CX, TZ - 2)):
    d.box(x, RIDE + 1, z, x, RIDE + 2, z, "air"), d.set(x, RIDE, z, "smooth_stone")
d.set(CX - 3, RIDE + 1, TZ, None), d.set(CX + 3, RIDE + 1, TZ, None)
d.set(CX - 3, RIDE + 1, TZ, "light_blue_carpet")               # somebody's jacket where a seat was
d.loot(CX + 1, RIDE + 1, TZ + 1, "home", "north")

# ---------------------------------------------------------------- hoops to fall through, wider than the pool
for y in (16, 30):
    for x in range(0, 19):
        for z in range(TZ + 3, 19):
            r = math.hypot(x - PX, z - PZ)
            if 5.7 <= r < 6.75:
                d.set(x, y, z, LAMP if (x + z) % 4 == 0 else YELLOW if (x + z) % 2 else PINK)
    for s in (-1, 1):                                          # arms that hold them
        d.line(CX + s * 2, y, TZ + 2, PX + s * 4, y, TZ + 3, WHITE), d.box(PX + s * 3, y, TZ + 2, PX + s * 4, y, TZ + 2, WHITE)

# ---------------------------------------------------------------- the deck at the top, with its hole
for x in range(CX - 6, CX + 7):
    for z in range(0, 19):
        r = math.hypot(x - PX, z - PZ)
        tower = abs(x - CX) <= 4 and z <= TZ + 4
        if r <= 6.4 or tower:
            d.set(x, TOP, z, "wood" if tower and r > 6.4 else "birch_planks")
        if r <= 6.4 and max(abs(x - PX), abs(z - PZ)) <= 3:
            d.set(x, TOP, z, YELLOW if (x + z) % 2 else PINK)
for x in range(PX - 2, PX + 3):
    for z in range(PZ - 2, PZ + 3):
        d.blocks.pop((x, TOP, z), None)
deck = {(x, z) for x in range(19) for z in range(19) if d.get(x, TOP, z)}
hole = {(x, z) for x in range(PX - 2, PX + 3) for z in range(PZ - 2, PZ + 3)}
for x, z in deck:
    edge = any((x + a, z + b) not in deck and (x + a, z + b) not in hole for a in (-1, 0, 1) for b in (-1, 0, 1))
    if edge:
        d.set(x, TOP + 1, z, BARS), d.set(x, TOP, z, WHITE)
        if (x + z) % 4 == 0:
            d.set(x, TOP + 1, z, "birch_fence"), d.set(x, TOP + 2, z, LAMP)
for x in (PX - 4, PX + 4):                                     # struts below, outside the fall
    d.box(PX + (x - PX) // 2, TOP - 6, TZ + 2, x, TOP - 6, TZ + 2, WHITE)
    for k in range(6):
        d.box(x, TOP - 6 + k, TZ + 2 + k, x, TOP - 6 + k, TZ + 3 + k, WHITE)
d.box(CX - 2, TOP - 1, TZ + 3, CX + 2, TOP - 1, TZ + 3, WHITE)
d.box(CX, 1, TZ + 1, CX, TOP, TZ + 1, "ladder[facing=south]")
# an arrow on the floor, and the springboard
for x, z in ((9, 8), (8, 8), (10, 8), (9, 7)):
    d.set(x, TOP, z, "red_concrete")
d.set(9, TOP, 9, "red_concrete")
d.box(9, TOP, 10, 9, TOP, 11, "pink_wool")
# shoes, all pairs but one
for x, z, n in ((6, 10, 2), (6, 12, 2), (12, 11, 2), (12, 13, 1), (8, 15, 2)):
    wood = ["spruce", "crimson", "birch", "dark_oak"][(x + z) % 4]
    d.set(x, TOP + 1, z, wood + "_button[face=floor,facing=north]"), d.set(x + (1 if n == 2 and x == 8 else 0), TOP + 1, z + (1 if n == 2 and x != 8 else 0), wood + "_button[face=floor,facing=north]")
d.set(4, TOP + 1, 12, "light_blue_wool"), d.set(4, TOP + 2, 12, "white_carpet"), d.set(14, TOP + 1, 12, "barrel[facing=up]"), d.loot(13, TOP + 1, 9, "shop", "west"), d.set(5, TOP + 1, 9, stairs("birch", "west"))
# the head of the tower: the star on two legs, sheaves behind it
SY = TOP + 7
for x in (CX - 3, CX + 3):
    for z in (TZ - 2, TZ + 1):
        d.box(x, TOP + 1, z, x, TOP + 4, z, WHITE)
for zf, out in ((TZ + 2, 1), (TZ - 3, -1)):
    sign(d, lambda x, y, b: (d.set(x, y, zf, b), d.set(x, y, zf - out, PINK)), CX, SY)
    for s in (-1, 1):
        d.box(CX + s * 3, TOP + 1, zf, CX + s * 3, SY - 5, zf, YELLOW)
d.box(CX - 2, TOP + 5, TZ - 1, CX + 2, TOP + 5, TZ, WHITE)
for x in range(CX - 3, CX + 4):
    for y in range(TOP + 5, TOP + 11):
        if math.hypot(x - CX, y - SY) < 2.4:
            d.set(x, y, TZ - 1, "waxed_cut_copper" if math.hypot(x - CX, y - SY) > 1.5 else "waxed_copper_block"), d.set(x, y, TZ, "gray_concrete" if math.hypot(x - CX, y - SY) < 1.5 else "waxed_cut_copper")
for x in (CX - 1, CX + 1):
    d.box(x, TOP + 1, TZ, x, TOP + 4, TZ, CHAIN)
d.set(CX, TOP + 4, TZ, LAMP)

# ---------------------------------------------------------------- at the foot
d.walls(14, 1, 2, 17, 3, 5, "wall"), d.box(13, 4, 1, 18, 4, 6, slab("roof")), d.box(14, 4, 2, 17, 4, 5, PINK), d.box(15, 0, 3, 16, 0, 4, "floor")
for x, z in ((14, 2), (17, 2), (14, 5), (17, 5)):
    d.box(x, 1, z, x, 3, z, "trim")
d.box(15, 2, 5, 16, 2, 5, "glass_pane"), d.set(14, 2, 4, "air"), d.door(14, 1, 3, "east"), d.box(15, 1, 4, 16, 1, 4, "smooth_quartz"), d.set(15, 2, 4, "lever[face=floor,facing=north]"), d.set(16, 2, 4, "stone_button[face=floor,facing=north]"), d.set(16, 1, 3, "barrel[facing=up]"), d.set(14, 2, 4, "glass_pane")
d.set(15, 5, 3, LAMP)
# benches, towels, and the high chair of whoever watched the pool
bench(d, 1, 9, "east", 3), d.set(1, 1, 13, "white_wool"), d.set(1, 2, 13, "pink_carpet"), d.set(1, 1, 14, "light_blue_wool"), d.set(1, 2, 14, "white_carpet")
for x in (16, 17):
    for z in (11, 12):
        d.box(x, 1, z, x, 2, z, "birch_fence"), d.set(x, 3, z, "birch_planks")
d.set(17, 4, 11, stairs("birch", "east")), d.set(17, 4, 12, stairs("birch", "east")), d.box(16, 1, 13, 16, 3, 13, "ladder[facing=south]"), d.box(16, 1, 12, 16, 2, 12, "birch_planks"), d.set(16, 4, 11, None)
for z in range(10, 14):
    for x in range(15, 19):
        if max(abs(x - 16.5), abs(z - 11.5)) < 2:
            d.set(x, 7, z, WHITE if (x + z) % 2 else "red_concrete")
d.box(18, 1, 11, 18, 7, 11, "birch_fence"), d.set(18, 7, 11, "red_concrete")
for x, z in ((1, 17), (17, 17), (1, 2)):
    lamp_post(d, x, z)
for x in (2, 3, 4, 5):                                         # the queue
    d.set(x, 1, 2, "wood_fence"), d.set(x, 1, 7, "wood_fence") if x < 4 else None
for x in range(19):
    for z in range(19):
        if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and d.random.random() < 0.35:
            d.set(x, 1, z, d.random.choice(["fern", "short_grass", "pink_tulip", "flowering_azalea_leaves[persistent=true]"]))

# the fall: nothing between the hole and the water, and deep water under every block of it
for x, z in hole:
    for y in range(1, TOP + 1):
        assert d.get(x, y, z) in (None, "air") or y == TOP and x == 9 and z < 12, (x, y, z, d.get(x, y, z))
for x in range(PX - 3, PX + 4):
    for z in range(PZ - 3, PZ + 4):
        assert all(d.get(x, y, z) == "water" for y in (0, -1, -2, -3, -4)) and all(d.get(x, y, z) is None for y in range(1, TOP)), (x, z)
d.save()
