"""The town's water tower: a wooden tank on four braced legs, with a face painted on it. It smiles at whoever comes in
from the road, and cries at the back for whoever leaves.

Pump house around the riser pipe (ground), a rest platform half way up the ladder (layer 10), the catwalk (layer 20) with
somebody's camp on a deck of their own making, and, through a hatch in the roof, the town's secret swimming hole.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log, SIDES

d = Design("water_tower", "Water tower", world="town")
S = d.size
C = 9.5                              # the middle of the tank
MID, WALK, BRIM = 10, 20, 31         # rest platform, catwalk, top hoop of the tank
R = 6.0


def far(x, z):
    return math.hypot(x - C, z - C)


# ---------------------------------------------------------------- the ground

for x in range(S):
    for z in range(S):
        r = far(x, z) + d.random.random() * 2.6
        d.set(x, 0, z, "gravel" if r < 7 else "coarse_dirt" if r < 9.3 else "grass")
        if r > 10.2 and d.random.random() < 0.3:
            d.set(x, 1, z, "short_grass")
for z in range(15, S):
    d.box(9, 0, z, 11, 0, z, "dirt_path" if z > 16 else "paving")
d.clear(8, 1, 15, 12, 1, 19)

# ---------------------------------------------------------------- legs, girts and braces


def inset(y):
    """How far the legs stand in from the edge of the plot at this height."""
    return round(2 + 3 * y / 19)


def rod(a, y, n, side, i, rise):
    """A slanting beam of n steps, cut from stairs so that its edges run straight. `rise` is the way it climbs, 1 or -1."""
    up = {"south": "east", "north": "east", "west": "south", "east": "south"}[side]
    down = {"east": "west", "south": "north"}[up]
    if rise < 0:
        up, down = down, up
    for k in range(n):
        for step, block in ((0, stairs("wood", up)), (1, stairs("wood", down, top=True))):
            c = a + rise * (k + step)
            x, z = {"south": (c, S - 1 - i), "north": (c, i), "west": (i, c), "east": (S - 1 - i, c)}[side]
            if d.get(x, y + k, z) is None:
                d.set(x, y + k, z, block)


for y in range(1, WALK):
    i, below = inset(y), inset(max(1, y - 1))
    for p, q in {(i, i), (i, below), (below, i), (below, below)}:      # where a leg steps inwards it is doubled
        for x in (p, S - 1 - p):
            for z in (q, S - 1 - q):
                d.set(x, y, z, log("wood_log"))
for x in (2, 17):
    for z in (2, 17):
        d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "foundation")
        d.set(x, 1, z, "foundation")
for y in (MID, WALK - 1):
    i, j = inset(y), S - 1 - inset(y)
    for q in (i, j):
        d.box(i, y, q, j, y, q, log("wood_log", "x"))
        d.box(q, y, i + 1, q, y, j - 1, log("wood_log", "z"))
for side in SIDES:
    rod(6, MID + 1, 7, side, 4, 1)                                 # crossed between the upper girts
    rod(13, MID + 1, 7, side, 4, -1)
    if side != "east":
        rod(4, MID - 4, 4, side, 3, 1)       # knees under the lower ones
        rod(15, MID - 4, 4, side, 3, -1)
for q in (7, 12):                                                  # joists under the tank
    d.box(3, WALK - 1, q, 16, WALK - 1, q, log("wood_beam", "x"))
for z in range(2, 18):
    for x in (7, 12):
        if d.get(x, WALK - 1, z) is None:
            d.set(x, WALK - 1, z, log("wood_beam", "z"))

# ---------------------------------------------------------------- the pump house

X1, Z1, X2, Z2 = 5, 8, 12, 14
d.clear(X1 - 1, 1, Z1 - 1, X2 + 1, 9, Z2 + 1)
d.box(X1, 0, Z1, X2, 0, Z2, "cobbles")
d.walls(X1, 1, Z1, X2, 3, Z2, "wall")
d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
for x in (X1, X2):
    for z in (Z1, Z2):
        d.box(x, 1, z, x, 3, z, log("wood_log"))
d.gable_roof(X1 - 1, Z1 - 1, X2 + 1, Z2 + 1, 4, ridge="x", gable="wood")
for x in (X1, X2):
    d.set(x, 6, 11, "wood_trapdoor[facing=%s,half=bottom,open=true]" % ("west" if x == X1 else "east"))
d.door(10, 1, Z2, "north", hinge="right")
d.set(10, 3, Z2, log("wood_beam", "x"))
d.box(7, 2, Z2, 8, 2, Z2, "glass_pane")
d.set(7, 1, Z2 + 1, "wood_trapdoor[facing=south,half=top,open=false]")
d.set(8, 1, Z2 + 1, "wood_trapdoor[facing=south,half=top,open=false]")
d.set(7, 2, Z2 + 1, "potted_dandelion"), d.set(8, 2, Z2 + 1, "potted_poppy")
d.box(X1, 2, 10, X1, 2, 11, "glass_pane")
d.box(X2, 2, 11, X2, 2, 12, "glass_pane")
d.box(6, 2, Z1, 7, 2, Z1, "glass_pane")

# riser: one fat pipe from the pump to the tank
PIPE = "waxed_weathered_cut_copper"
d.box(9, 1, 9, 10, WALK - 1, 10, PIPE)
for y in (3, MID, 15):
    d.box(9, y, 9, 10, y, 10, "chiseled_copper" if y == 3 else "waxed_exposed_cut_copper")
# the pump that fed it
d.set(8, 1, 10, "iron_block"), d.set(8, 1, 9, "blast_furnace[facing=south]")
d.set(8, 2, 10, "lever[face=floor,facing=north]"), d.set(8, 2, 9, "grindstone[face=floor,facing=east]")
d.set(7, 1, 9, "hopper[facing=east]"), d.set(7, 2, 9, "iron_chain[axis=y]"), d.set(7, 3, 9, "iron_chain[axis=y]")
d.set(11, 1, 9, "water_cauldron[level=2]"), d.set(11, 1, 10, "barrel[facing=up]")
d.set(11, 2, 10, "red_candle[candles=2]")
d.set(9, 2, 11, "stone_button[face=wall,facing=south]"), d.set(10, 2, 11, "lever[face=wall,facing=south]")
# the keeper's corner
d.loot(6, 1, 9, "tools", "south")
d.set(6, 1, 12, stairs("wood", "west")), d.set(6, 1, 13, "wood_fence"), d.set(6, 2, 13, "jukebox")
d.set(7, 1, 13, "cartography_table")
d.set(11, 1, 13, "wood_fence"), d.set(11, 2, 13, "potted_cactus")
d.box(9, 6, 12, 9, 7, 12, "iron_chain[axis=y]"), d.set(9, 5, 12, "redstone_lamp")

# ---------------------------------------------------------------- the way up: two ladders with a rest between

d.box(16, 1, 10, 16, WALK - 1, 11, log("wood_beam"))
for x in range(14, 18):
    for z in range(8, 14):
        if (x, z) not in ((16, 10), (16, 11)) and (x, z) != (15, 8):
            d.set(x, MID, z, slab("wood", top=True))
        d.clear(x, MID + 1, z, x, MID + 3, z) if (x, z) not in ((16, 10), (16, 11)) else None
for x in range(14, 18):
    d.set(x, MID + 1, 8, "wood_fence"), d.set(x, MID + 1, 13, "wood_fence")
d.set(13, MID, 11, slab("wood", top=True))                         # a plank, to get at the roof of the pump house
for z in range(9, 13):
    d.set(14, MID + 1, z, "wood_fence" if z != 11 else None), d.set(17, MID + 1, z, "wood_fence")
d.set(14, MID + 1, 13, "barrel[facing=up]"), d.set(14, MID + 2, 13, "white_candle[candles=3]")
for y in range(1, MID + 1):
    d.set(16, y, 12, "ladder[facing=south]")
for z in (12, 13, 14):
    d.clear(16, 1, z, 16, MID - 1, z) if z > 12 else None
for y in range(MID + 1, WALK + 1):
    d.set(16, y, 9, "ladder[facing=north]")
    if y > MID + 1 and y < WALK:
        d.blocks.pop((16, y, 8), None)

# ---------------------------------------------------------------- the tank

ring = {(x, z) for x in range(S) for z in range(S) if far(x, z) <= 8.0}
deck = {(x, z) for x in range(13, 19) for z in range(13, 19)}
tank = {(x, z) for x, z in ring if far(x, z) <= R + 0.01}
walk = (ring | deck) - tank
for x, z in tank:
    d.set(x, WALK, z, "wood")
for x, z in walk:
    d.set(x, WALK, z, slab("wood", top=True))
rail = {(x, z) for x, z in walk if any((x + a, z + b) not in ring | deck for a, b in SIDES.values())}
for x, z in rail:
    d.set(x, WALK + 1, z, "wood_fence")
shell = {(x, z) for x, z in tank if any((x + a, z + b) not in tank for a, b in SIDES.values())}
for x, z in shell:
    d.box(x, WALK + 1, z, x, BRIM, z, log("wood_beam"))
    for y in (WALK + 1, BRIM):
        d.set(x, y, z, "accent")
    d.set(x, 26, z, "accent")
d.set(16, WALK, 9, "ladder[facing=north]")

Y, B, T = "yellow_concrete", "black_concrete", "light_blue_concrete"
SMILE = ["..YYYYYY..", ".YYYYYYYY.", "YYYBYYBYYY", "YYYBYYBYYY", "YYYYYYYYYY", "YBYYYYYYBY", "YYBYYYYBYY", ".YYBBBBYY.", "..YYYYYY.."]
TEARS = ["..YYYYYY..", ".YYYYYYYY.", "YYYBYYBYYY", "YYYBYYBYYY", "YYYTYYYYYY", "YYYTBBYYYY", "YYYBYYBYYY", ".YBYYYYBY.", "..YYYYYY.."]
for face, step in ((SMILE, 1), (TEARS, -1)):
    for row, line in enumerate(face):
        for i, letter in enumerate(line):
            x = 5 + i
            z = max((z for a, z in shell if a == x), key=lambda z: z * step)
            if letter != ".":
                d.set(x, 30 - row, z, {"Y": Y, "B": B, "T": T}[letter])

# the roof: a cone
LEVELS = [7.0 - 1.02 * i for i in range(7)]
for x in range(S):
    for z in range(S):
        r = far(x, z)
        inside = [i for i, radius in enumerate(LEVELS) if r <= radius]
        if inside:
            dx, dz = C - x, C - z
            facing = ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")
            i = inside[-1]
            if i:
                d.set(x, BRIM + i, z, "roof")
            d.set(x, BRIM + 1 + i, z, stairs("roof", facing))
d.box(9, BRIM + 8, 9, 10, BRIM + 8, 10, slab("roof"))
d.set(9, BRIM + 8, 9, "roof"), d.set(9, BRIM + 9, 9, "wood_fence"), d.set(9, BRIM + 10, 9, "wood_fence"), d.set(9, BRIM + 11, 9, "lightning_rod[facing=up]")

# the hatch, with a ladder outside and one inside
for y in range(WALK + 1, BRIM + 1):
    d.set(3, y, 9, "ladder[facing=west]")
    d.set(5, y, 9, "ladder[facing=east]" if y > WALK + 3 else "ladder[facing=east,waterlogged=true]")
d.clear(2, BRIM + 1, 9, 5, BRIM + 2, 9)
for z in (8, 10):
    d.box(4, BRIM + 1, z, 5, BRIM + 2, z, "wood")
d.box(3, BRIM + 3, 8, 5, BRIM + 3, 10, slab("roof"))

# the swimming hole
for x, z in tank - shell:
    if (x, z) != (5, 9):
        d.box(x, WALK + 1, z, x, WALK + 3, z, "water")
        if d.random.random() < 0.07 and x > 9:
            d.set(x, WALK + 4, z, "lily_pad")
FLOAT = WALK + 4
for x, z in tank - shell:                                          # boards behind the painted faces
    if abs(z - C) > 2 and any((x + a, z + b) in shell for a in (-1, 0, 1) for b in (-1, 0, 1)):
        d.box(x, WALK + 1, z, x, BRIM, z, "wood")
for x, z in [(6, 8), (6, 9), (6, 10), (6, 11), (7, 9), (8, 9), (8, 10), (9, 9), (9, 10), (9, 11), (8, 11), (10, 9), (10, 10), (10, 11)]:
    d.set(x, FLOAT, z, slab("wood"))
d.loot(10, FLOAT, 9, "treasure", "west")
d.set(6, FLOAT + 1, 11, "yellow_candle"), d.set(6, FLOAT, 11, "wood"), d.set(6, FLOAT, 8, "wood"), d.set(6, FLOAT + 1, 8, "white_candle[candles=4]")
d.set(10, FLOAT, 11, "orange_wool")

# ---------------------------------------------------------------- the camp on the catwalk

for x, z in ((18, 18), (18, 13), (13, 18)):
    d.box(x, WALK + 1, z, x, WALK + 4, z, "wood_fence")
for x in range(13, 19):
    for z in range(13, 19):
        if (x, z) not in tank and x + z >= 29 and x + z <= 35:
            d.set(x, WALK + 5 if x + z < 32 else WALK + 4, z, "light_blue_wool" if (x, z) in ((16, 15), (15, 17)) else "blue_wool")
d.box(14, WALK - 1, 16, 17, WALK - 1, 16, log("wood_beam", "x"))
d.set(16, WALK - 2, 16, stairs("wood", "west", top=True)), d.set(15, WALK - 2, 16, log("wood_beam", "x")), d.set(15, WALK - 3, 15, stairs("wood", "north", top=True))
d.set(15, WALK - 2, 15, log("wood_beam"))
d.bed(17, WALK + 1, 14, "south", "red")
d.set(17, WALK + 1, 13, "barrel[facing=up]"), d.set(17, WALK + 2, 13, "potted_azalea_bush")
d.set(17, WALK + 1, 17, stairs("wood", "west"))                     # a chair for the view
d.set(14, WALK + 1, 17, "campfire[lit=false,facing=south]")
d.loot(15, WALK + 1, 14, "home", "south")
# the hoist: a beam over the rail, with a barrel on a chain
d.box(15, WALK + 1, 18, 15, WALK + 3, 18, "wood_fence")
d.box(15, WALK + 3, 17, 15, WALK + 3, 19, log("wood_beam", "z"))
d.box(15, 3, 19, 15, WALK + 2, 19, "iron_chain[axis=y]")
d.set(15, 2, 19, "barrel[facing=up]")
# washing, and rows of pots on the sunny side
d.set(5, WALK + 1, 15, "decorated_pot[facing=south]")

# ---------------------------------------------------------------- the yard

for i in range(1, 19):
    for x, z in ((i, 1), (i, 18), (1, i), (18, i)):
        if (x, z) in ((9, 18), (10, 18), (11, 18)) or z == 1 and 12 < x < 16 or x == 1 and z in (10, 11):
            continue
        if d.get(x, 1, z) in (None, "short_grass"):
            d.set(x, 1, z, "wood_fence")
d.set(9, 1, 18, "wood_fence_gate[facing=north,open=true]"), d.set(11, 1, 18, "wood_fence_gate[facing=north,open=true]")
# the leak waters a vegetable patch
for x in range(4, 8):
    for z in range(3, 6):
        d.set(x, 0, z, "farmland[moisture=7]" if z != 4 else "dirt_path")
        d.clear(x, 1, z, x, 2, z)
        if z != 4:
            d.set(x, 1, z, "carrots[age=7]" if z == 3 else "wheat[age=6]" if x < 6 else "potatoes[age=7]")
d.set(11, 1, 4, "water_cauldron[level=3]"), d.set(12, 1, 4, "composter[level=5]")
d.set(3, 1, 13, "barrel[facing=up]"), d.set(3, 1, 14, "wood_log[axis=x]"), d.set(4, 1, 14, "wood_log[axis=x]")
d.save()
