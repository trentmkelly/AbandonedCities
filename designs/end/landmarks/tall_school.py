"""A school that gets wider, higher and quieter with every storey, like whoever goes there.

  Ground   a room with a window in its floor, small desks around it; a cloakroom whose roof and pegs climb; the yard
  Then     four more rooms along one winding stair. Everything in them stands higher than in the room below
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, WINDING, opposite, slab, stairs

S, CX, CZ = 27, 13, 12
d = Design("tall_school", "Tall school", type="great", size=S, world="end")
FLOOR = [0, 5, 11, 18, 26, 35]              # the last one is the ceiling
HALF = [5, 6, 8, 9, 11]
CUT = [2, 2, 3, 3, 4]
SX, SZ = 13, 4                              # the middle of the stair


def shape(h, cut):
    return {(x, z) for x in range(S) for z in range(S) if max(abs(x - CX), abs(z - CZ)) <= h and abs(x - CX) + abs(z - CZ) <= 2 * h - cut}


def rect(x1, z1, x2, z2):
    return {(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)}


def out(x, z, cx=CX, cz=CZ):
    dx, dz = x - cx, z - cz
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


def fill(cells, y1, y2, block):
    for x, z in cells:
        d.box(x, y1, z, x, y2, z, block)


SHAFT, WELL = rect(10, 1, 16, 7), rect(11, 2, 15, 6)

# ---------------------------------------------------------------------------- The ground
for x in range(S):
    for z in range(S):
        d.set(x, 0, z, "paving" if 11 <= x <= 15 and z > 16 else "grass")
for x, z in shape(8, 5) | rect(0, 4, 7, 18):
    d.set(x, 0, z, "paving")

# ---------------------------------------------------------------------------- Five storeys
for i, h in enumerate(HALF):
    f, top, plan = FLOOR[i], FLOOR[i + 1], shape(h, CUT[i])
    inner = shape(h - 1, CUT[i])
    if i:
        fill(plan, f, f, "trim")
    fill(inner, f, f, "floor")
    for x, z in plan - inner:
        side = out(x, z)
        along = (z - CZ) if side in ("east", "west") else (x - CX)
        slant = abs(x - CX) < h and abs(z - CZ) < h
        d.box(x, f + 1, z, x, top - 1, z, "trim" if slant and (x + z) % 2 == 0 or not slant and abs(along) == h - CUT[i] else "wall")
        if not slant and i > 1 and abs(along) % 4 == 0:
            d.box(x, f + 1, z, x, top - 1, z, "accent")
    if i < 4:                               # what carries the wider one above it
        h2 = HALF[i + 1]
        for k in range(1, h2 - h + 1):
            for x, z in shape(h + k, CUT[i + 1]) - shape(h + k - 1, CUT[i + 1]) - plan:
                d.set(x, top - (h2 - h) + k - 1, z, stairs("trim", opposite(out(x, z)), top=True))


def horns(h, cut, y, lift):
    """Eaves around a storey, on layer y, their corners bent upwards. Leaves alone what is there already."""
    ring = shape(h, cut) - shape(h - 1, cut + (1 if cut > 1 else 0))
    for x, z in ring:
        near = 2 * h - abs(x - CX) - abs(z - CZ) - cut       # 0 where the eaves bend
        up = lift if near == 0 else lift - 1 if near == 1 and lift > 1 else 0
        for v in range(y, y + up + 1):
            if d.get(x, v, z) is None:
                d.set(x, v, z, "roof" if v < y + up else slab("roof") if near else "roof")


for i in range(1, 5):
    horns(HALF[i] + 1, CUT[i], FLOOR[i], 1)

# ---------------------------------------------------------------------------- The roof, hollow in its curve
R = 35
fill(shape(11, 4), R, R, "flat_roof")
for x, z in shape(12, 0) - shape(11, 4):
    near = 24 - abs(x - CX) - abs(z - CZ)
    up = 2 if near == 0 else 1 if near <= 2 else 0
    d.box(x, R, z, x, R + up, z, "roof")
    if up == 0 and near > 4:
        d.set(x, R, z, stairs("roof", opposite(out(x, z)), top=True))
for y, h, cut in ((36, 10, 4), (37, 8, 3), (38, 6, 2), (39, 5, 2), (40, 4, 2), (41, 3, 1), (42, 2, 1)):
    fill(shape(h, cut), y, y, "roof")
    for x, z in shape(h, cut) - shape(h - 1, cut):
        d.set(x, y, z, stairs("roof", opposite(out(x, z))))
for y, h, cut in ((36, 11, 4), (37, 9, 4), (38, 7, 3)):
    fill(shape(h, cut) - shape(h - 1, cut - 1), y, y, slab("roof"))
d.box(CX, 42, CZ, CX, 43, CZ, "trim_wall")
d.set(CX, 44, CZ, "end_rod[facing=up]")
for sx in (-1, 1):                          # lamps from the four corners
    for sz in (-1, 1):
        x, z = CX + 12 * sx, CZ + 12 * sz
        d.box(x, 32, z, x, 34, z, "iron_chain[axis=y]")
        d.set(x, 31, z, "lamp")

# ---------------------------------------------------------------------------- The stem: one turn for every storey
for x, z in SHAFT:
    hull = (x, z) not in WELL
    if hull:
        corner = x in (10, 16) and z in (1, 7)
        d.box(x, 1, z, x, 34, z, "trim" if corner else "wall")
    else:
        d.clear(x, 1, z, x, 34, z)
d.box(12, 1, 3, 14, 34, 5, "accent")
fill(WELL, 0, 0, "paving")
fill(WELL, 35, 35, "trim")
for i in range(5):
    f = FLOOR[i]
    if i < 4:
        rise = FLOOR[i + 1] - f
        for k in range(1, 15):
            t = round(2 * rise * (k - 1) / 14)
            x, z = SX + WINDING[k][0], SZ + WINDING[k][1]
            if k > 1 or i == 0:
                d.set(x, f + t // 2 if t % 2 == 0 else f + (t + 1) // 2, z, "trim" if t % 2 == 0 else slab("trim"))
    for x in (12, 13, 14):
        d.set(x, f, 6, "purpur_block")
    for x, y, z in ((13, f + 3, 3), (13, f + 3, 5), (12, f + 4, 4), (14, f + 4, 4)):
        d.set(x, y, z, "lamp" if y != f + 4 or i % 2 else "accent")
    # Slits that climb with the steps
    for x, z, up in ((10, 4, 2), (13, 1, 3), (16, 4, 5)):
        if z == 4 and i > 2 or z == 1 and i == 4:
            continue
        d.box(x, f + up, z, x, f + up + 2, z, "purple_stained_glass")
for y in (4, 10, 17):                       # bands around the stem at the back
    for x, z in rect(9, 0, 17, 5) - SHAFT:
        if d.get(x, y, z) is None and (z == 0 or x in (9, 17)):
            d.set(x, y, z, slab("roof") if (x, z) not in ((9, 0), (17, 0)) else "roof")

# Doorways from the stem into the rooms. The marks on the posts climb as well
DOOR = [3, 4, 5, 6, 7]
MARKS = [(1,), (1, 2), (2, 3), (3, 4), (4, 5)]
for i, f in enumerate(FLOOR[:5]):
    d.clear(12, f + 1, 7, 14, f + DOOR[i], 7)
    d.set(13, f, 7, "purpur_block")
    d.set(12, f, 7, "purpur_block")
    d.set(14, f, 7, "purpur_block")
    for x in (11, 15):
        d.box(x, f + 1, 7, x, f + DOOR[i] + 1, 7, "smooth_quartz")
    for x, side in ((12, "west"), (14, "east")):
        d.set(x, f + DOOR[i], 7, stairs("purpur", side, top=True))
        d.clear(x, f + 1, 8, x, f + DOOR[i], 8)
    d.clear(11, f + 1, 8, 15, f + DOOR[i], 8)
    for m in MARKS[i]:
        d.set(11, f + m, 8, "cherry_button[face=wall,facing=south]")
        d.set(15, f + m, 8, "polished_blackstone_button[face=wall,facing=south]" if m % 2 else "cherry_button[face=wall,facing=south]")


# ---------------------------------------------------------------------------- Windows: wide and clear below, narrow and dark above
def wall_at(i, side, along):
    dx, dz = SIDES[side]
    h = HALF[i]
    return (CX + dx * h, CZ + along) if dx else (CX + along, CZ + dz * h)


def window(i, side, along, low, high, glass, sill=True):
    x, z = wall_at(i, side, along)
    if (x, z) in SHAFT:
        return
    f = FLOOR[i]
    d.box(x, f + low, z, x, f + high, z, glass)
    dx, dz = SIDES[side]
    if sill and d.get(x + dx, f + low - 1, z + dz) is None and 0 <= x + dx < S:
        d.set(x + dx, f + low - 1, z + dz, slab("trim", top=True))


for side in ("east", "south", "west", "north"):
    for a in (-2, -1, 0, 1, 2):
        if side == "east":
            window(0, side, a, 1, 3, "glass", sill=False)
        window(1, side, a, 2, 4 if abs(a) < 2 else 3, "magenta_stained_glass" if abs(a) == 2 else "glass")
    for c in (-3, 3) if side != "north" else ():                   # round ones
        for a in (-1, 0, 1):
            for up in (-1, 0, 1):
                if not (a and up):
                    x, z = wall_at(2, side, c + a)
                    d.set(x, FLOOR[2] + 4 + up, z, "magenta_stained_glass" if a or up else "pink_stained_glass")
                else:
                    x, z = wall_at(2, side, c + a)
                    dx, dz = SIDES[side]
                    d.set(x, FLOOR[2] + 4 + up, z, stairs("trim", {(-1, 0): "north", (1, 0): "south", (0, -1): "west", (0, 1): "east"}[(a, 0) if dx else (0, a)], top=up > 0))
    for a in (-5, -2, 2, 5):                # slits
        window(3, side, a, 4, 6, "purple_stained_glass")
    for a in range(-6, 7):                  # one dark band
        if a % 4:
            window(4, side, a, 3, 7, "tinted_glass", sill=False)

# ---------------------------------------------------------------------------- The lowest room
for x, z in shape(4, 2):
    d.set(x, 0, z, "floor" if (x, z) in shape(3, 3) else "purpur_block")
WELLHOLE = {(x, z) for x, z in rect(11, 10, 15, 14) if abs(x - 13) + abs(z - 12) <= 2}
for x, z in WELLHOLE:                       # a window to look at the deep. A shaft, cold and very black
    d.set(x, 0, z, "light_blue_stained_glass" if abs(x - 13) + abs(z - 12) < 2 else "glass")
    d.dig(x, -21, z, x, -1, z)
    d.set(x, -22, z, "black_concrete")
for x, z in rect(10, 9, 16, 15) - WELLHOLE:
    if min(abs(x - a) + abs(z - b) for a, b in WELLHOLE) == 1:
        d.box(x, -22, z, x, -4, z, "black_concrete")
        d.box(x, -3, z, x, -1, z, "smooth_quartz")
for x, y, z, side in ((13, -9, 10, "south"), (15, -14, 12, "west"), (12, -18, 13, "north"), (11, -12, 12, "east")):
    d.set(x, y, z, f"end_rod[facing={side}]")
for z in (10, 12, 14):                      # desks for children, with something on each
    for x, sx, side in ((10, 9, "east"), (16, 17, "west")):
        d.set(x, 1, z, slab("wood", top=True))
        d.set(sx, 1, z, stairs("wood", opposite(side)))
d.set(10, 2, 10, "yellow_candle[candles=1,lit=false]")
d.set(16, 2, 12, "potted_dandelion")
d.set(10, 2, 14, "light_blue_carpet")
d.set(16, 2, 14, "white_carpet")
for x, z, blocks in ((10, 16, ("magenta_glazed_terracotta", "lime_wool")), (16, 16, ("yellow_wool",)), (15, 16, ("light_blue_wool",))):
    for up, block in enumerate(blocks):     # building blocks, left standing
        d.set(x, 1 + up, z, block)
d.set(16, 2, 16, "red_carpet")
d.set(9, 1, 9, "white_shulker_box[facing=up]")
d.set(17, 1, 9, "pink_shulker_box[facing=up]")
for x, z in ((10, 9), (16, 9), (10, 15), (16, 15)):
    d.set(x, 5, z, "lamp")

# Front doors: one for them, one for their children
d.clear(13, 1, 17, 13, 3, 17)
d.set(13, 0, 17, "purpur_block")
d.clear(11, 1, 17, 11, 2, 17)
d.set(11, 0, 17, "purpur_block")
for x in (10, 12, 14):
    d.box(x, 1, 17, x, 4, 17, "trim")
d.set(11, 3, 17, "magenta_glazed_terracotta")
d.set(16, 1, 18, "trim_wall")
d.set(16, 2, 18, "carved_pumpkin[facing=south]")
for x in (10, 14):
    d.box(x, 1, 19, x, 4, 19, "trim_wall")
d.box(9, 5, 19, 15, 5, 20, "trim")

# ---------------------------------------------------------------------------- The cloakroom: roof, benches and pegs go up together
def climb(z):
    return (17 - z) / 11 * 5


for z in range(4, 19):
    y = 4 + round(climb(z) * 2) / 2 if z < 18 else 4
    full = int(y)
    for x in range(0, 7):
        wall = x in (0, 6) or z in (4, 18)
        if (x, z) in ((0, 4), (0, 18), (6, 18), (6, 4)):
            wall = True
        if wall:
            d.box(x, 1, z, x, full, z, "trim" if z in (4, 18) and x in (0, 6) else "wall")
        d.set(x, full + (1 if y > full else 0), z, slab("roof") if y > full else "roof")
        if y == full:
            d.set(x, full, z, "roof")
        elif not wall:
            d.set(x, full, z, "trim")
    d.set(3, 0, z, "purpur_block")
for x, z in rect(1, 5, 5, 17):
    d.set(x, 0, z, "floor" if x != 3 else "purpur_block")
d.clear(3, 1, 18, 3, 3, 18)
d.set(3, 0, 18, "purpur_block")
d.set(2, 1, 19, "trim_wall")
d.set(4, 1, 19, "trim_wall")
for k in range(11):
    z, up = 16 - k, 2 + round(k * .5)
    if k < 8:
        d.set(1, up, z, "tripwire_hook[facing=east]")
        d.set(1, 1, z, slab("wood") if k < 3 else slab("wood", top=True) if k < 6 else "wood")
        if k in (1, 4, 5):
            d.set(1, up - 1, z, ("light_blue", "", "", "", "magenta", "purple")[k] + "_wall_banner[facing=east]") if up > 2 else None
    else:                                   # the last ones
        d.set(1, up - 1, z, slab("trim", top=True))
        d.set(1, up, z, "carved_pumpkin[facing=east]")
for z, box in ((16, "yellow"), (15, "lime"), (12, "light_blue"), (9, "magenta"), (8, "purple"), (6, "black")):
    d.set(5, 1, z, box + "_shulker_box[facing=up]")
    if z < 10:
        d.set(5, 2, z, "purple_shulker_box[facing=up]" if z > 6 else "black_shulker_box[facing=up]")
for z in (5, 8, 11, 14, 17):                # posts, and windows that climb between them
    d.box(0, 1, z, 0, 3 + int(climb(z)), z, "trim")
for z in (15, 12, 9, 6):
    y = 3 + int(climb(z) * .8)
    d.box(0, y, z, 0, y, z + 1, "magenta_stained_glass" if z < 12 else "glass")
for x, z in ((3, 14), (3, 9)):
    d.set(x, 4 + int(climb(z)), z, "lamp")
for y in range(3, 8):
    d.set(3, y, 4, "magenta_stained_glass" if y < 7 else "pink_stained_glass")
d.loot(5, 1, 5, "home", "west")
# A way through to the first room
for z in (13,):
    d.box(6, 1, z, 8, 3, z, "air")
    d.clear(6, 1, z, 8, 3, z)
    for x in (6, 7, 8):
        d.set(x, 0, z, "purpur_block")
d.box(7, 1, 12, 7, 4, 12, "wall")
d.box(7, 1, 14, 7, 4, 14, "wall")
d.box(7, 4, 12, 7, 4, 14, "wall")

# ---------------------------------------------------------------------------- Second room
F = FLOOR[1]
ROOM = [shape(h - 1, CUT[i]) - SHAFT for i, h in enumerate(HALF)]
for x, z in ROOM[1]:
    d.set(x, F, z, "smooth_quartz" if (x + z) % 2 else "end_stone_bricks")


def desk(x, y, z, high, top="wood"):
    """`high` in halves."""
    whole = (high - 1) // 2
    for up in range(whole):
        d.set(x, y + up, z, "wood_fence" if top == "wood" else "trim_wall")
    d.set(x, y + whole, z, slab(top) if high % 2 else top)


def seat(x, y, z, high, facing, block="wood", back=True):
    """A seat `high` blocks up on one leg, its back away from `facing`."""
    for up in range(high - 1):
        d.set(x, y + up, z, "wood_fence" if block == "wood" else "purpur_pillar[axis=y]")
    d.set(x, y + high - 1, z, stairs(block, opposite(facing)))


for x in (11, 15):
    for z in (11, 13, 15):
        desk(x, F + 1, z, 3)
        seat(x + 1, F + 1, z, 1, "west")
d.box(7, F + 1, 10, 7, F + 5, 14, "wall")
d.box(8, F + 1, 10, 8, F + 1, 14, slab("trim", top=True))
d.box(8, F + 2, 10, 8, F + 4, 14, "black_concrete")     # the board, and a ring on it, not quite closed
for y, z in ((2, 12), (4, 12), (3, 11)):
    d.set(8, F + y, z, "magenta_concrete")
d.set(8, F + 3, 12, "white_concrete")
d.set(8, F + 1, 9, "trim_wall")
d.set(8, F + 2, 9, slab("trim"))
d.set(8, F + 3, 9, "white_candle[candles=3,lit=false]")
d.set(11, F + 2, 13, slab("wood"))
d.set(11, F + 3, 13, "red_carpet")
d.set(15, F + 3, 11, "potted_poppy")
for z in (15, 16):
    d.box(18, F + 1, z, 18, F + 2, z, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]")
for x, z in ((10, 11), (16, 11), (10, 15), (16, 15)):
    d.set(x, FLOOR[2], z, "lamp")

# From here a slide goes down into the yard
d.clear(10, F + 1, 18, 10, F + 3, 18)
d.set(10, F, 18, "purpur_block")
d.box(9, F, 19, 11, F, 20, "trim")
d.clear(9, F + 1, 19, 11, F + 4, 20)
for x in (8, 12):
    d.box(x, F, 19, x, F, 20, slab("roof", top=True))
d.box(9, F + 1, 19, 9, F + 1, 20, "trim_wall")
d.box(11, F + 1, 19, 11, F + 1, 20, "trim_wall")
SLIDE = [(10, 21), (10, 22), (10, 23), (10, 24), (9, 24), (8, 24), (7, 24), (6, 24), (5, 24), (4, 24)]
for n, (x, z) in enumerate(SLIDE):
    t = 10 - n                              # halves above the ground
    y = t // 2 if t % 2 == 0 else (t + 1) // 2
    d.clear(x, y + 1, z, x, y + 4, z)
    d.set(x, y, z, "magenta_concrete" if t % 2 == 0 else slab("purpur"))
    if t % 2 and y > 1:
        d.set(x, y - 1, z, "magenta_concrete")
    for a, b in SIDES.values():
        at = (x + a, z + b)
        if at not in SLIDE and at != (10, 20) and (n < 9):
            if d.get(at[0], y, at[1]) is None:
                d.set(at[0], y, at[1], "pink_stained_glass")
for x, z in ((10, 22), (10, 24), (7, 24)):
    for y in range(1, 3):
        if d.get(x, y, z) is not None:
            break
        d.set(x, y, z, "trim_wall")
d.box(11, 1, 20, 11, 4, 20, "trim_wall")

# ---------------------------------------------------------------------------- Third room: they learn to build where there is no ground
F = FLOOR[2]
for x, z in ROOM[2]:
    d.set(x, F, z, "purpur_block" if max(abs(x - CX), abs(z - CZ)) in (5, 7) else "floor")
for x, z in [(6, z) for z in range(10, 15)] + [(20, z) for z in range(10, 15)]:         # windows in the floor, where the room reaches out
    d.set(x, F, z, "purple_stained_glass")
    d.clear(x, F - 2, z, x, F - 1, z)
for x, z, side in ((9, 11, "south"), (9, 15, "north"), (17, 11, "south"), (17, 15, "north"), (13, 17, "north")):
    desk(x, F + 1, z, 4, "trim")
    dx, dz = SIDES[side]
    seat(x - dx, F + 1, z - dz, 2, side, "purpur")
d.box(11, F + 1, 13, 15, F + 1, 13, "trim_wall")
d.box(11, F + 2, 12, 15, F + 2, 14, slab("trim", top=True))        # a model: two islands and what joins them
d.box(12, F + 1, 13, 14, F + 1, 13, "air")
d.clear(12, F + 1, 13, 14, F + 1, 13)
for x, z in ((11, 12), (11, 13), (11, 14), (15, 13), (15, 14)):
    d.set(x, F + 3, z, "end_stone")
d.box(12, F + 3, 13, 14, F + 3, 13, "purpur_slab[type=top]")
d.set(11, F + 4, 12, "end_rod[facing=up]")
d.set(15, F + 4, 14, "purpur_pillar[axis=y]")
d.set(15, F + 5, 14, "end_rod[facing=up]")
d.set(9, F + 3, 11, "white_carpet")
d.set(17, F + 3, 15, "potted_brown_mushroom")
for x, side in ((7, "west"), (19, "east")):       # glasses to look down with
    d.box(x, F + 1, 16, x, F + 2, 16, "trim_wall")
    d.set(x, F + 3, 16, f"lightning_rod[facing={side}]")
for x in (6, 7, 19, 20):                    # shelves that begin above our heads
    if (x, 5) in ROOM[2]:
        d.set(x, F + 3, 5, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=false]")
        d.set(x, F + 4, 5, "chiseled_bookshelf[facing=south,slot_0_occupied=false,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]")
        d.set(x, F + 1, 5, "purpur_block")
        d.set(x, F + 2, 5, "purpur_block")
d.loot(8, F + 1, 5, "workshop", "south")
for x, z in ((9, 9), (17, 9), (9, 16), (17, 16)):
    d.set(x, FLOOR[3], z, "lamp")

# ---------------------------------------------------------------------------- Fourth room: a screen between every two of them
F = FLOOR[3]
for x, z in ROOM[3]:
    d.set(x, F, z, "polished_blackstone" if (x - CX) % 4 == 0 or (z - CZ) % 4 == 0 else "purpur_block")
for x, z, side in ((7, 10, "west"), (7, 15, "south"), (12, 18, "west"), (17, 17, "south"), (19, 12, "north"), (13, 12, "east")):
    dx, dz = SIDES[side]
    seat(x, F + 1, z, 2, side, "purpur")
    desk(x + dx, F + 1, z + dz, 6, "trim")
for x, z, axis in ((9, 12, "x"), (10, 15, "z"), (15, 15, "x"), (16, 12, "z"), (15, 18, "z"), (9, 18, "z")):
    for k in (-1, 0, 1):
        a, b = (x + k, z) if axis == "x" else (x, z + k)
        if (a, b) in ROOM[3] and d.get(a, F + 1, b) is None:
            d.box(a, F + 1, b, a, F + 4, b, "purple_wool" if k else "black_wool")
            d.set(a, F + 5, b, slab("trim"))
d.set(6, F + 4, 10, "white_candle[candles=1,lit=false]")
d.set(18, F + 4, 17, "white_carpet") if d.get(18, F + 3, 17) else None
for x in (5, 6, 7, 8, 18, 19, 20, 21):
    if (x, 4) in ROOM[3]:
        d.box(x, F + 1, 4, x, F + 2, 4, "trim")
        d.box(x, F + 3, 4, x, F + 5, 4, "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=true]" if x % 2 else "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=false]")
d.loot(19, F + 1, 5, "records", "south")
d.life(21, F + 1, 9, "shulker")
for x, z in ((8, 8), (18, 8), (13, 15), (8, 18), (18, 18)):
    d.set(x, FLOOR[4], z, "lamp")

# ---------------------------------------------------------------------------- The top: eight seats, and nobody sees anybody
F = FLOOR[4]
for x, z in ROOM[4]:
    r = math.hypot(x - CX, z - 14)
    d.set(x, F, z, "polished_blackstone" if r > 7.6 else "purple_terracotta" if round(r) in (3, 7) else "black_concrete" if r > 1.5 else "crying_obsidian" if r < .5 else "obsidian")
for x, z, side in ((13, 10, "north"), (13, 18, "south"), (9, 14, "west"), (17, 14, "east"), (10, 11, "west"), (16, 11, "north"), (16, 17, "east"), (10, 17, "south")):
    seat(x, F + 1, z, 3, side, "purpur")
    dx, dz = SIDES[side]
    d.box(x - dx, F + 1, z - dz, x - dx, F + 5, z - dz, "trim")
    d.set(x - dx, F + 6, z - dz, "trim_wall")
for x in (4, 5, 6, 7, 19, 20, 21, 22):      # cloth before what lies beside the stair
    if (x, 7) in ROOM[4] and x not in (6, 20):
        d.box(x, F + 1, 7, x, F + 7, 7, "black_wool" if x % 2 else "purple_wool")
d.box(3, F + 8, 7, 9, F + 8, 7, "trim")
d.box(17, F + 8, 7, 23, F + 8, 7, "trim")
for x in (8, 18):                           # one mirror each, covered
    d.box(x - 1, F + 2, 2, x + 1, F + 6, 2, "trim")
    d.box(x, F + 3, 2, x, F + 5, 2, "light_blue_stained_glass")
    d.set(x, F + 6, 3, "black_wall_banner[facing=south]")
d.loot(6, F + 1, 4, "hall", "south")
d.life(17, F + 1, 5, "shulker")
for x, z in ((13, 14), (7, 20), (19, 20), (5, 5), (21, 5)):
    d.set(x, R, z, "lamp")

# ---------------------------------------------------------------------------- The yard: a world on a stand
GX, GY, GZ, GR = 22, 6, 21, 3.7
for x in range(17, S):
    for y in range(1, 12):
        for z in range(16, 26):
            r = math.dist((x, y, z), (GX, GY, GZ))
            if r <= GR:
                if r > GR - 1.05 or y <= 3:
                    a, b, c = (x - GX) / GR, (y - GY) / GR, (z - GZ) / GR
                    land = math.sin(2.3 * a + 1.9 * c + .9) + .9 * math.cos(2.6 * b + 1.7 * a - 1.1) * math.sin(2.2 * c - 1.4)
                    block = "white_concrete" if abs(b) > .84 else "lime_concrete" if land > .95 else "green_concrete" if land > .35 else "yellow_terracotta" if land > .25 else "blue_concrete"
                    d.set(x, y, z, block)
                else:
                    d.clear(x, y, z, x, y, z)
for x in range(17, S):                      # the bow that holds it by both poles
    for y in range(1, 12):
        if 3.7 < math.dist((x, y), (GX, GY)) <= 4.75 and x + y / 2 > 24.5 and d.get(x, y, GZ) is None:
            d.set(x, y, GZ, "trim")
for x, z in rect(20, 19, 24, 23):
    d.set(x, 0, z, "trim")
    if abs(x - GX) + abs(z - GZ) <= 2 or max(abs(x - GX), abs(z - GZ)) == 2 and abs(x - GX) != abs(z - GZ):
        d.set(x, 1, z, "trim")
for k in range(3):                          # a stair behind it, for small feet
    d.set(22, 1 + k, 14 + k, stairs("trim", "south"))
    if k:
        d.box(22, 1, 14 + k, 22, k, 14 + k, "trim")
d.clear(22, 4, 17, 22, 5, 17)
d.clear(22, 4, 18, 22, 5, 19)
d.box(22, 3, 17, 22, 3, 18, "trim")
d.box(22, 1, 17, 22, 2, 18, "trim_wall")
d.set(22, 9, 21, "lamp")
d.loot(22, 4, 23, "vault", "north")
d.set(20, 4, 21, stairs("wood", "west"))
d.set(24, 4, 21, "grass_block")
d.set(24, 5, 21, "dandelion")

# Swings, one for each end of childhood
for z in (2, 12):
    d.box(24, 1, z, 24, 8, z, "trim")
d.box(24, 9, 1, 24, 9, 13, "trim")
for z, low in ((4, 1), (7, 2), (10, 4)):
    d.box(24, low + 1, z, 24, 8, z, "iron_chain[axis=y]")
    d.set(24, low, z, slab("wood", top=True))
# Squares to hop on. The distances grow
for x, z, c in ((20, 2, "magenta"), (20, 3, "white"), (19, 5, "yellow"), (21, 5, "light_blue"), (20, 8, "lime"), (20, 12, "purple")):
    d.set(x, 0, z, c + "_concrete")
# A bench that climbs, and the fence that does as well
for x in range(S):
    if 11 <= x <= 15:
        continue
    d.set(x, 1, 26, "trim_wall")
    if x in (0, 5, 10, 16, 21, 26):
        d.box(x, 1, 26, x, 1 + (x + 3) // 7, 26, "trim_wall")
        d.set(x, 2 + (x + 3) // 7, 26, slab("roof"))
for x, up in ((1, 1), (2, 1), (3, 2)):
    d.box(x, 1, 21, x, up, 21, "wood" if up > 1 else slab("wood", top=True))
d.save()
