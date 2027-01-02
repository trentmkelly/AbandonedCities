"""The intake tower: a round tower in the lake that lets the water in at three depths. A footbridge joins it to the crest.

  Layer 0    gallery round the foot, wheel room
  Layer 7    the lake keeper's room, under a copper roof
  Below      a flooded well with a winding stair, slots on three sides at three depths, some shut, some open behind their racks
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dam_kit import *
from kit import Design

d = Design("dam_intake", "Dam intake tower", size=19, world="site", sea=True)
CX, CZ, LOW = 9, 8, -24
COPPER = "waxed_oxidized_cut_copper"


def winding(radius, start, steps, sign=1):
    """Cells round a well, side by side, one after the other. Angles grow clockwise as seen from above, from the east."""
    cells, angle = [], start
    while len(cells) < steps:
        x, z = round(CX + radius * math.cos(angle)), round(CZ + radius * math.sin(angle))
        if cells and (x, z) != cells[-1]:
            px, pz = cells[-1]
            if x != px and z != pz:
                corner = min(((x, pz), (px, z)), key=lambda at: abs(math.hypot(at[0] - CX, at[1] - CZ) - radius))
                cells.append(corner)
        if not cells or (x, z) != cells[-1]:
            cells.append((x, z))
        angle += 0.01 * sign
    return cells[:steps]


# ------------------------------------------------------------------------------------------------ Under water

for y in range(LOW, 1):
    outer = 5.6 if y > -9 else 6.1 if y > -17 else 6.6
    ring(d, CX, CZ, y, y, 4.5, outer, "trim" if y in (-9, -17) else "foundation")
ring(d, CX, CZ, LOW, LOW, -1, 6.6, "foundation")
ring(d, CX, CZ, LOW + 1, LOW + 1, 6.1, 7.2, "foundation")
ring(d, CX, CZ, LOW, LOW, 6.1, 7.2, "foundation")

# Slots on three sides, each closed by a leaf or open behind a rack
OPEN = {("north", 0), ("east", 1), ("west", 2), ("north", 2), ("west", 0)}
for side in ("north", "east", "west"):
    dx, dz = SIDES[side]
    for level, top in enumerate((-4, -12, -19)):
        for b in range(-1, 2):
            for y in range(top - 3, top + 1):
                for out in range(4, 8):
                    x, z = CX + dx * out + b * abs(dz), CZ + dz * out + b * abs(dx)
                    if d.get(x, y, z):
                        d.set(x, y, z, "water")
                x, z = CX + dx * 6 + b * abs(dz), CZ + dz * 6 + b * abs(dx)
                if (side, level) in OPEN:
                    if b or y == top:                             # One bar of each rack is gone
                        d.set(x, y, z, BARS)
                else:
                    d.set(CX + dx * 5 + b * abs(dz), y, CZ + dz * 5 + b * abs(dx), WHITE if y == top else BLUE)
        for b in (-2, 2):                                         # A frame round it, standing out from the drum
            d.box(CX + dx * 6 + b * abs(dz), top - 4, CZ + dz * 6 + b * abs(dx), CX + dx * 6 + b * abs(dz), top + 1, CZ + dz * 6 + b * abs(dx), "trim")
        for b in (-1, 0, 1):
            d.set(CX + dx * 6 + b * abs(dz), top + 1, CZ + dz * 6 + b * abs(dx), "trim")
            d.set(CX + dx * 6 + b * abs(dz), top - 4, CZ + dz * 6 + b * abs(dx), "trim")
# What the lake brought to the racks: a garden gate, a stool, a barrel
d.set(CX + 1, -7, CZ - 7, "spruce_fence_gate[facing=north,open=false]")
d.set(CX + 7, -15, CZ, stairs("spruce", "west"))
d.set(CX - 7, -22, CZ + 1, "barrel[facing=up]")
d.box(CX + 7, -16, CZ, CX + 7, -16, CZ, "foundation")
d.box(CX + 1, -8, CZ - 7, CX + 1, -8, CZ - 7, "foundation")

# The stair on the inside of the well. Half a step for each block
path = winding(4, 0.55, 48, sign=-1)
for i, (x, z) in enumerate(path):
    y = -((i + 1) // 2)
    d.set(x, y, z, slab("trim", top=i % 2 == 1) if y < 0 else slab("trim"))
ring(d, CX, CZ, LOW + 1, LOW + 1, -1, 1.5, "trim")                # The bell mouth of the pipe to the powerhouse
d.set(CX, LOW + 1, CZ, "iron_trapdoor[facing=north,half=top,open=false]")
for x, z in ((CX - 1, CZ), (CX + 1, CZ), (CX, CZ - 1)):
    d.box(x, LOW + 2, z, x, -1, z, chain())
for y in (-7, -15):
    for x, z in ((CX - 1, CZ), (CX + 1, CZ), (CX, CZ - 1)):
        d.set(x, y, z, "waxed_cut_copper")
    d.set(CX, y, CZ, "waxed_cut_copper")
d.loot(CX - 2, LOW + 1, CZ - 2, "treasure", "south")

# ------------------------------------------------------------------------------------------------ Gallery round the foot, and the bridge

ring(d, CX, CZ, 0, 0, -1, 7.5, lambda x, y, z: "paving" if math.hypot(x - CX, z - CZ) > 5.6 else "foundation")
ring(d, CX, CZ, -1, -1, 5.6, 6.7, lambda x, y, z: d.get(x, y, z) or "trim")
for x in range(CX - 8, CX + 9):
    for z in range(CZ - 8, CZ + 9):
        r = math.hypot(x - CX, z - CZ)
        if 6.5 < r <= 7.5 and 0 <= x < 19 and 0 <= z < 19 and not (abs(x - CX) <= 1 and z > CZ):
            d.set(x, 1, z, "trim" if (x - CX) % 4 == 0 and (z - CZ) % 4 in (1, 2, 3) else "trim_wall")
for z in range(15, 19):
    d.box(CX - 1, 0, z, CX + 1, 0, z, "paving")
    for x in (CX - 2, CX + 2):
        d.set(x, 0, z, "trim")
        d.set(x, -1, z, stairs("trim", "east" if x < CX else "west", top=True))
        d.set(x, 1, z, "trim" if z in (15, 18) else BARS)
    d.box(CX - 1, -1, z, CX + 1, -1, z, slab("trim", top=True))
for x in (CX - 2, CX + 2):
    d.set(x, 2, 18, LAMP)
    d.set(x, 1, 14, "trim")
# Landing steps for a boat, in the gap of the balustrade
d.clear(CX, 1, 1, CX, 1, 1)
for x, y, z in ((CX - 1, -1, 1), (CX, -1, 1), (CX + 1, -1, 1)):
    d.set(x, y, z, "trim")
for y in range(-4, 1):
    d.set(CX, y, 0, ladder("north"))
    d.set(CX, y, 1, "trim")

# ------------------------------------------------------------------------------------------------ The drum above

ring(d, CX, CZ, 1, 11, 4.5, 5.6, "wall")
ring(d, CX, CZ, 1, 1, 4.5, 5.6, "foundation")
FLOOR = {(x, z) for x in range(4, 15) for z in range(3, 14) if math.hypot(x - CX, z - CZ) <= 4.5}
for x, z in FLOOR:
    d.set(x, 0, z, "polished_diorite" if (x + z) % 2 else "polished_andesite")
    d.set(x, 7, z, "floor")
ring(d, CX, CZ, 7, 7, 4.5, 6.3, "trim")
ring(d, CX, CZ, 12, 12, 4.5, 6.3, "trim")
ring(d, CX, CZ, 6, 6, 5.6, 6.3, slab("trim", top=True))
for a, c in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # Four strong ribs on the diagonals
    for y in range(1, 12):
        d.set(CX + 4 * a, y, CZ + 4 * c, "foundation" if y < 3 else "accent")
        d.set(CX + 5 * a, y, CZ + 3 * c, "foundation" if y < 3 else "accent")
        d.set(CX + 3 * a, y, CZ + 5 * c, "foundation" if y < 3 else "accent")
for side, (dx, dz) in SIDES.items():
    for b in (-1, 0, 1):
        x, z = CX + dx * 5 + b * abs(dz), CZ + dz * 5 + b * abs(dx)
        for y in range(8, 12):                                    # Arched windows, three wide
            d.set(x, y, z, "glass_pane" if y < 11 or b == 0 else "trim")
        d.set(x, 8, z, "trim")
        if side != "south":
            for y in range(2, 6):
                d.set(x, y, z, "glass_pane" if y < 5 or b == 0 else "trim")
    for b in (-2, 2):                                             # Columns beside them
        x, z = CX + dx * 6 + b * abs(dz), CZ + dz * 6 + b * abs(dx)
        d.box(x, 8, z, x, 11, z, "trim_wall")
        d.box(x, 1, z, x, 6, z, "trim_wall")
        d.set(x, 7, z, "trim")
        d.set(x, 12, z, "trim")
    for b in (-1, 0, 1):
        d.set(CX + dx * 6 + b * abs(dz), 7, CZ + dz * 6 + b * abs(dx), "trim")
d.box(CX - 1, 1, CZ + 5, CX + 1, 4, CZ + 5, "trim")
d.box(CX, 1, CZ + 5, CX, 3, CZ + 5, "air")
d.door(CX, 1, CZ + 5, "north", open=True)
d.set(CX, 3, CZ + 5, "glass_pane")
d.set(CX, 5, CZ + 6, LAMP)
d.box(CX - 1, 5, CZ + 5, CX + 1, 5, CZ + 5, lambda x, y, z: BLUE if x == CX else WHITE)

# Water gauge: white and blue by the metre, from the gallery down into the dark
for y in range(-20, 5):
    d.set(CX + 5, y, CZ + 3, BLUE if y % 2 else WHITE)

# The roof, old copper, like a bell
for y, r in ((12, 6.6), (13, 5.9), (14, 4.9), (15, 3.7), (16, 2.3)):
    below = {12: -1, 13: 4.9, 14: 3.7, 15: 2.3, 16: 1.1}[y] - 1.0
    ring(d, CX, CZ, y, y, max(4.5, below) if y == 12 else below, r, COPPER if y > 12 else "trim")
for x in range(CX - 7, CX + 8):                                   # Its edge is softened with slabs
    for z in range(CZ - 7, CZ + 8):
        r = math.hypot(x - CX, z - CZ)
        if 5.9 < r <= 6.9:
            d.set(x, 13, z, slab(COPPER))
        elif 4.9 < r <= 5.9:
            d.set(x, 14, z, slab(COPPER))
        elif 3.7 < r <= 4.9:
            d.set(x, 15, z, slab(COPPER))
        elif 2.3 < r <= 3.7:
            d.set(x, 16, z, slab(COPPER))
ring(d, CX, CZ, 17, 17, -1, 1.1, COPPER)
d.set(CX, 18, CZ, LAMP)
for dx, dz in SIDES.values():
    d.set(CX + dx, 18, CZ + dz, BARS)
d.set(CX, 19, CZ, slab(COPPER))

# ------------------------------------------------------------------------------------------------ Inside: the way down into the water, and the way up

for i, (x, z) in enumerate(path):
    if i < 7:
        d.set(x, 0, z, "water" if i else slab("trim"))
for x, z in FLOOR:                                                # A railing along the hole
    if (x, z) not in path[:7] and any((x + a, z + c) in path[2:7] for a, c in SIDES.values()) and math.hypot(x - CX, z - CZ) < 4:
        d.set(x, 1, z, BARS)
up = winding(4, 1.85, 14)
for i, (x, z) in enumerate(up):
    y = i // 2 + 1
    d.set(x, y, z, slab("trim", top=i % 2 == 1))
    d.clear(x, y + 1, z, x, max(y + 1, min(7, y + 3)), z)
for x, z in FLOOR:
    if (x, z) not in up and d.get(x, 7, z) and any((x + a, z + c) in up[6:13] for a, c in SIDES.values()) and math.hypot(x - CX, z - CZ) < 4:
        d.set(x, 8, z, BARS)
# Three wheels over the well, one for each side
for x, z in ((CX - 1, CZ), (CX + 1, CZ), (CX, CZ - 1)):
    d.set(x, 0, z, BRASS)
    d.set(x, 1, z, STEEL)
    d.set(x, 2, z, "grindstone[face=floor,facing=" + ("north" if x == CX else "east") + "]")
d.set(CX, 0, CZ, GRATING)
d.set(CX, 1, CZ, STEEL)
d.set(CX, 2, CZ, BRASS)
d.set(CX, 3, CZ, "lightning_rod[facing=up]")
d.set(CX, 6, CZ, LAMP)
d.set(CX + 1, 1, CZ - 3, "barrel[facing=up]")
d.set(CX + 1, 2, CZ - 3, "flower_pot")
seat(d, CX, 1, CZ - 3, "north", "spruce")

# The lake keeper's room
d.set(CX, 8, CZ - 4, "spruce_slab[type=top]")
d.set(CX + 1, 8, CZ - 4, "spruce_slab[type=top]")
d.set(CX, 9, CZ - 4, "lightning_rod[facing=north]")               # A spyglass that looks at the middle of the lake
d.set(CX + 1, 9, CZ - 4, "lectern[facing=south]")
seat(d, CX, 8, CZ - 3, "north", "spruce")
d.bed(CX + 3, 8, CZ + 1, "north", "light_blue")
d.set(CX + 3, 8, CZ - 2, "bookshelf")
d.loot(CX + 3, 8, CZ + 2, "home", "west")
d.set(CX + 2, 8, CZ + 3, "furnace[facing=north]")
d.box(CX + 2, 9, CZ + 3, CX + 2, 12, CZ + 3, "andesite_wall")
d.set(CX, 12, CZ, LAMP)
for dx in range(1, 5):
    d.set(CX + dx, 12, CZ, "stripped_spruce_log[axis=x]")
    d.set(CX - dx, 12, CZ, "stripped_spruce_log[axis=x]")


d.arrival(CX, 1, 18)
d.mark(CX, 1, 18, "path", "south")
d.save()
