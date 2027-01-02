"""The ski jump. A slender tower with a winding stair, a start room and a cafe above it; the in-run, all ice; a table over the cliff; and the long
slope below it, with stands on both sides. Five judges sat in five boxes, each a step lower than the one before, and had a way of their own
through the mountain. Whoever goes down lands close above the slope, so it is a fright and not the end."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *
from kit import WINDING

LOW = -26
d = Design("ski_jump", "Ski jump", size=79, world="site", cliff=(44, 26))
CX = 39
TZ = 74                                                            # The middle of the tower
START, CAFE = 24, 32
CONCRETE, STEEL = "smooth_stone", "light_gray_concrete"
d.box(0, 0, 44, 78, 0, 78, "snow_block")
d.box(0, LOW, 0, 78, LOW, 43, "snow_block")


def winding(cx, cz, low, top, first=0, core="trim", step="trim", wall=None):
    """Winding stairs, five wide, half a layer for each step. `first` is the place on the ring of the lowest step: 0 is south, 8 is north."""
    for y in range(low, top + 1):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                inner = max(abs(dx), abs(dz)) < 2
                d.set(cx + dx, y, cz + dz, core if inner and (dx or dz) else "air")
    for j in range((top - low) * 2 + 1):
        dx, dz = WINDING[(first + j) % 16]
        d.set(cx + dx, low + (j + 1) // 2, cz + dz, step if j % 2 == 0 else slab(step))
    for dx, dz in WINDING:
        if (dx, dz) != WINDING[first]:
            d.set(cx + dx, low, cz + dz, step)
    d.set(cx, low, cz, step)


def rod(x1, y1, z1, x2, y2, z2, block="andesite_wall"):
    d.line(x1, y1, z1, x2, y2, z2, lambda x, y, z: block if d.get(x, y, z) in (None, "air") else None)


def flag(x, y, z, high=8, colours=("red_wool", "white_wool"), to=1):
    d.box(x, y, z, x, y + high, z, "wood_fence")
    for up in (0, 1):
        for i in range(1, 4):
            d.set(x + i * to, y + high - up, z, colours[0] if i != 2 else colours[1])


def mast(x, y, z, high, side):
    """A floodlight mast. `side` is where its eight lamps look."""
    dx, dz = SIDES[side]
    d.box(x, y, z, x, y + high, z, STEEL)
    d.box(x - 1, y, z - 1, x + 1, y, z + 1, CONCRETE)
    for up in range(0, 3):
        for a in range(-2, 3):
            px, pz = (x + dx, z + a) if dx else (x + a, z + dz)
            d.set(px, y + high - up, pz, LAMP if a % 2 == 0 or up == 1 else STEEL)
            d.set(px - dx, y + high - up, pz - dz, STEEL) if (up == 1 or a == 0) else None
    ladder_side = opposite(side)
    bx, bz = SIDES[ladder_side]
    d.box(x + bx, y + 1, z + bz, x + bx, y + high, z + bz, f"ladder[facing={ladder_side}]")


# ================================================================ The hill below the table
def hill():
    """The height of the snow on each row, in halves."""
    rows, h = {}, 0
    for z in range(43, -1, -1):
        if z < 43:
            if h <= LOW * 2:
                drop = 0
            elif z > 39:
                drop = 1
            elif h > -42:
                drop = 2 if z % 2 else 1
            elif h > -49:
                drop = 1
            else:
                drop = 1 if z % 2 else 0
            h = max(h - drop, LOW * 2)
        rows[z] = h
    return rows


H = hill()
W = 11                                                             # Half as wide as the snow
LEFT, RIGHT = CX - W, CX + W
for z in range(0, 44):
    top = H[z] // 2
    for x in range(LEFT - 4, RIGHT + 5):
        d.box(x, LOW, z, x, max(LOW, top - 1), z, "stone" if top - LOW > 1 else "snow_block")
    for x in range(LEFT, RIGHT + 1):
        d.box(x, max(LOW, top - 1), z, x, top, z, "snow_block")
        if H[z] % 2:
            d.set(x, top + 1, z, "snow[layers=4]")
steps = {z: -((-H[z]) // 2) for z in H}                            # Whole layers, for the stairs at both sides
for z in range(0, 44):
    for side, edge in ((-1, LEFT - 1), (1, RIGHT + 1)):
        y = steps[z]
        bottom = y <= LOW
        d.box(edge, LOW, z, edge, y, z, "foundation")              # Boards along the snow
        if z > 3:
            d.set(edge, y + 1, z, CREAM if z % 8 else RED)
            if z % 8 == 0:
                d.set(edge, y + 2, z, LAMP)
        for i in (1, 2):
            x = edge + side * i
            d.box(x, LOW, z, x, y, z, "foundation" if y > LOW else "cobbles")
            if y > LOW:
                lower = steps.get(z - 1, LOW)
                d.set(x, y, z, stairs("trim", "south") if lower < y else "paving")
        outer = edge + side * 3
        d.box(outer, LOW, z, outer, y, z, "foundation" if y > LOW else "snow_block")
        if y > LOW:
            d.set(outer, y + 1, z, "trim_wall")
            if z % 6 == 0 and y - 3 >= LOW:                        # Buttresses in the high walls
                d.box(outer + side, LOW, z, outer + side, y - 3, z, "foundation")
                d.set(outer + side, y - 2, z, stairs("trim", "west" if side > 0 else "east"))
for z in range(10, 38):                                            # Straw under the snow where most of them came down: it breaks the fall
    for x in range(CX - 3, CX + 4):
        d.set(x, H[z] // 2, z, "hay_block[axis=x]")
        d.set(x, H[z] // 2 + 1, z, "snow[layers=2]" if H[z] % 2 else "snow[layers=1]")
for x in range(LEFT, RIGHT + 1):                                   # The line that everybody wanted to reach, and the one behind it
    for z, block in ((21, "red_wool"), (16, "blue_wool")):
        if d.get(x, H[z] // 2 + 1, z):
            d.set(x, H[z] // 2 + 1, z, None)
            d.clear(x, H[z] // 2 + 1, z, x, H[z] // 2 + 1, z)
        d.set(x, H[z] // 2, z, block)

# ================================================================ In-run
RUN = {}
for z in range(43, 69):
    RUN[z] = 3 if z < 46 else 4 if z < 48 else 5 if z < 50 else z - 44
for z, y in RUN.items():
    for x in range(CX - 1, CX + 2):
        d.set(x, y, z, "packed_ice")
    for x in (CX - 2, CX + 2):
        d.set(x, y, z, "snow_block")
    for x in range(CX - 3, CX + 4):
        d.set(x, y - 1, z, CONCRETE)
    for x in (CX - 3, CX + 3):
        d.set(x, y - 1, z, RED)
        d.set(x, y, z, RED)
        d.set(x, y + 1, z, CREAM)
        d.set(x, y - 2, z, RED if z > 46 else CONCRETE)
    # The stair at its side
    for x in (CX - 4, CX - 5):
        d.set(x, y, z, stairs("trim", "south") if RUN.get(z - 1, y) < y else "trim")
        d.set(x, y - 1, z, "trim_stairs[facing=north,half=top]" if RUN.get(z - 1, y) < y else slab("trim", top=True))
    d.set(CX - 6, y, z, "trim" if z % 2 else CONCRETE)
    d.set(CX - 6, y + 1, z, "trim_wall" if z != 46 else "air")
    if z % 4 == 2 and z > 47:
        d.set(CX + 4, y, z, CONCRETE)
        d.set(CX + 4, y + 1, z, LAMP)
d.box(CX - 5, 4, 43, CX - 5, 4, 43, "trim_wall")
d.set(CX - 4, 4, 43, "trim_wall")
for z in range(44, 50):                                            # It rests on the edge of the cliff
    d.box(CX - 3, 1, z, CX + 3, RUN[z] - 2, z, "foundation")
d.box(CX - 3, 1, 43, CX + 3, 1, 43, stairs("trim", "south", top=True))
for i in range(3):                                                 # Down from the trainers' platform
    d.set(CX - 7 - i, 3 - i, 46, stairs("trim", "east"))
    d.box(CX - 7 - i, 0, 46, CX - 7 - i, 2 - i, 46, "trim") if i < 2 else None
    d.set(CX - 7 - i, 3 - i, 47, "trim_wall")
d.box(CX - 6, 1, 44, CX - 4, 1, 47, "trim_wall")
d.box(CX - 6, 1, 46, CX - 6, 2, 46, "trim")
for z in (53, 59, 65):                                             # Legs, which stand apart
    y = RUN[z] - 3
    for x, out in ((CX - 3, -1), (CX + 3, 1)):
        for up in range(1, y + 1):
            far = round((1 - up / y) * (y / 7))
            d.box(x + out * far, up, z, x + out * far, up, z + 1, STEEL)
        d.box(x + out * round(y / 7) - 1, 0, z - 1, x + out * round(y / 7) + 1, 1, z + 2, CONCRETE)
    d.box(CX - 3, y, z, CX + 3, y, z + 1, STEEL)
    for up in range(6, y - 2, 6):
        rod(CX - 4, up, z, CX + 4, up, z, STEEL)
    for up in range(1, y - 3, 6):
        rod(CX - 3, up, z, CX + 3, min(up + 6, y), z)
        rod(CX + 3, up, z, CX - 3, min(up + 6, y), z)

# ================================================================ The tower
S = 3
for y in range(1, CAFE - 8):
    for u in range(-S, S + 1):
        for s in (-1, 1):
            corner = abs(u) == S
            for side, at in (("z", (CX + u, y, TZ + s * S)), ("x", (CX + s * S, y, TZ + u))):
                block = "trim" if corner else "wall"
                if u == 0 and y % 8 not in (0, 7) and y > 4:       # A slit of light on all four sides
                    block = "glass_pane"
                if y in (8, 16):
                    block = RED if not corner else "trim"
                d.set(*at, block)
for s, t in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                  # Ribs, so that it does not look like a box
    for y in range(1, 23):
        d.set(CX + s * (S + 1), y, TZ + t * 2, "trim_wall")
for y in (1, 2):
    for s, t in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.set(CX + s * (S + 1), y, TZ + t * 2, "trim")
winding(CX, TZ, 0, CAFE)
d.box(CX, 1, TZ, CX, CAFE, TZ, "ladder[facing=south]")             # The shaft in the middle, for those who carried the ropes
d.box(CX, 1, TZ - 1, CX, CAFE, TZ - 1, "trim")
for y in (0, START, CAFE):
    d.set(CX, y, TZ, "trim" if not y else "ladder[facing=south]")
for y in (1, START + 1, CAFE + 1):
    d.box(CX + 1, y, TZ, CX + 1, y + 1, TZ, "air")
for y in range(3, CAFE, 4):                                        # Lamps in the corners of the stairwell
    d.set(CX - 1, y, TZ - 1, LAMP)
    d.set(CX + 1, y, TZ + 1, LAMP)
d.door(CX, 1, TZ + 3, "north", "wood", open=True)
d.set(CX, 3, TZ + 3, LAMP)
for x in (CX - 1, CX + 1):
    d.box(x, 1, TZ + 3, x, 3, TZ + 3, RED)
d.box(CX - 2, 4, TZ + 4, CX + 2, 4, TZ + 4, slab("trim"))

# ---------------------------------------------------------------- Start room
X1, X2, Z1, Z2 = CX - 6, CX + 6, 68, 78
for i, y in ((0, START - 1), (1, START - 2), (2, START - 3)):      # Its underside, stepping back to the shaft
    d.box(X1 + i, y, max(Z1 + i, 69 + i), X2 - i, y, Z2 - i, lambda x, yy, z: None if abs(x - CX) < 3 and abs(z - TZ) < 3 else "trim" if i == 0 else "accent")
d.box(X1, START, Z1, X2, START, Z2, lambda x, y, z: None if abs(x - CX) < 3 and abs(z - TZ) < 3 else "spruce_planks")
d.walls(X1, START, Z1, X2, START, Z2, "trim")
for y in range(START + 1, CAFE):
    for x in range(X1, X2 + 1):
        for z in range(Z1, Z2 + 1):
            if x in (X1, X2) or z in (Z1, Z2):
                post = x in (X1, X2) and z in (Z1, Z2) or (x - CX) % 4 == 0 and z == Z2 or (z - Z1) % 5 == 0 and x in (X1, X2)
                d.set(x, y, z, "trim" if post else "glass_pane" if START + 2 <= y <= START + 4 else RED if y == START + 6 else "wall")
            elif d.get(x, y, z) is None:
                pass
d.box(CX - 2, START + 1, Z1, CX + 2, START + 4, Z1, "air")         # The gate
for x in (CX - 3, CX + 3):
    d.box(x, START + 1, Z1, x, START + 5, Z1, RED)
d.box(CX - 3, START + 5, Z1, CX + 3, START + 5, Z1, RED)
for x in (CX - 1, CX, CX + 1):                                     # Wait, get ready, go
    d.set(x, START + 5, Z1, LAMP)
for z in (69, 70):
    d.box(CX - 1, START, z, CX + 1, START, z, "packed_ice")
d.box(CX - 1, START, Z1, CX + 1, START, Z1, "packed_ice")
for x in (CX - 2, CX + 2):
    d.set(x, START, Z1, "snow_block")
    d.set(x, START + 1, 69, "wood_fence")
    d.set(x, START + 1, 70, "wood_fence")
d.door(CX - 5, START + 1, Z1, "south", "wood")
d.set(CX - 4, START + 1, Z1, "wall")
F = START + 1
for z in range(70, 74):                                            # West: the bench where they waited, skis over it
    d.set(X1 + 1, F, z, stairs("spruce", "west"))
for z, colour in ((75, "red"), (76, "yellow"), (77, "light_blue")):
    ski(d, X1 + 1, F, z, colour)
d.box(X1 + 1, F + 3, 70, X1 + 1, F + 3, 73, slab("spruce", top=True))
for z, name in ((70, "red"), (71, "white"), (72, "red"), (73, "white")):
    d.set(X1 + 1, F + 4, z, name + "_wool")
d.set(X2 - 1, F, 70, "blast_furnace[facing=west,lit=false]")       # East: stove, tea, the telephone to the judges
d.set(X2 - 1, F + 1, 70, "smooth_stone_slab[type=bottom]")
d.set(X2 - 1, F, 71, "spruce_planks")
d.set(X2 - 1, F + 1, 71, "brown_candle[candles=3,lit=false]")
d.set(X2 - 1, F, 72, "spruce_planks")
d.set(X2 - 1, F + 1, 72, "note_block")
d.set(X2 - 1, F, 73, stairs("spruce", "north"))
d.loot(X2 - 1, F, 76, "tools", "west")
d.set(X2 - 1, F, 77, "barrel[facing=up]")
d.set(X2 - 2, F, 77, "barrel[facing=north]")
d.set(CX - 3, F, 77, stairs("spruce", "south"))
d.set(CX - 2, F, 77, stairs("spruce", "south"))
for x in (CX - 4, CX + 4):
    for z in (70, 76):
        d.set(x, CAFE - 1, z, LAMP)

# ---------------------------------------------------------------- The cafe over it, wider on every side, with glass that leans out
A1, A2, B1, B2 = CX - 8, CX + 8, 64, 78
d.box(A1, CAFE, B1, A2, CAFE, B2, lambda x, y, z: None if abs(x - CX) < 3 and abs(z - TZ) < 3 else "trim" if x in (A1, A2) or z in (B1, B2) else ("birch_planks" if (x + z) % 2 else "spruce_planks"))
d.box(A1 + 1, CAFE - 1, B1 + 1, A2 - 1, CAFE - 1, 67, stairs("trim", "south", top=True))
d.box(A1 + 1, CAFE - 1, 68, X1 - 1, CAFE - 1, B2, stairs("trim", "east", top=True))
d.box(X2 + 1, CAFE - 1, 68, A2 - 1, CAFE - 1, B2, stairs("trim", "west", top=True))
for x in range(A1, A2 + 1):
    for z in range(B1, B2 + 1):
        if x in (A1, A2) or z in (B1, B2):
            corner = x in (A1, A2) and z in (B1, B2)
            d.set(x, CAFE + 1, z, CREAM)
            for y in range(CAFE + 2, CAFE + 5):
                d.set(x, y, z, "trim" if corner or (abs(x - CX) % 4 == 2 if z in (B1, B2) else (z - B1) % 7 == 0) else "glass_pane")
            d.set(x, CAFE + 5, z, RED)
# The roof goes up towards the south like the run below it
for z in range(B1 - 1, B2 + 1):
    h = CAFE + 6 + max(0, z - B1) // 2
    full = max(0, z - B1) % 2 == 1
    for x in range(A1 - 1, A2 + 2):
        d.set(x, h, z, "roof" if full else slab("roof"))
        if x in (A1 - 1, A2 + 1):
            d.set(x, h, z, RED if full else slab("red_nether_brick"))
    for x in (A1, A2):
        d.box(x, CAFE + 5, z, x, h - 1, z, RED) if z >= B1 else None
for x in range(A1, A2 + 1):
    for y in range(CAFE + 6, CAFE + 13):
        d.set(x, y, B2, "trim" if (x - CX) % 4 == 0 else "wall" if y < CAFE + 9 or abs(x - CX) > 6 else RED)
peaks(d, "south", B2, CX - 3, CAFE + 8, out=0, block="white_concrete")
d.box(CX, CAFE + 13, B2 - 1, CX, 48, B2 - 1, "iron_bars")
d.set(CX, CAFE + 13, B2 - 1, STEEL)
d.set(CX, 47, B2 - 1, LAMP)
G = CAFE + 1
for u in range(-3, 4):                                             # Rails round the stairwell, open where it arrives in the south
    for at in ((CX + u, TZ - 3), (CX - 3, TZ + u), (CX + 3, TZ + u)):
        if at[1] < 77:
            d.set(at[0], G, at[1], "wood_fence")
for x in (CX + 1, CX + 2):
    d.set(x, G, 77, None)
d.set(CX + 2, G, 76, "air")
for x, z in ((33, 66), (37, 66), (41, 66), (45, 66), (33, 71), (45, 71)):        # Tables at the windows
    d.set(x, G, z, "wood_fence")
    d.set(x, G + 1, z, "red_carpet" if (x + z) % 4 else "white_carpet")
    side = "west" if x < CX else "east"
    d.set(x + (1 if x < CX else -1), G, z, stairs("wood", "east" if x < CX else "west"))
    d.set(x + (-1 if x < CX else 1), G, z, stairs("wood", side)) if x in (37, 41) else None
d.set(41, G + 2, 66, "air")
d.set(37, G + 1, 66, "cake[bites=3]")                              # One was not finished
for z in range(69, 76):                                            # The bar
    d.set(A2 - 3, G, z, "wood" if z % 2 else "barrel[facing=east]") if z > 72 else None
d.set(A2 - 1, G, 75, "smoker[facing=west,lit=false]")
d.set(A2 - 1, G, 74, "water_cauldron[level=2]")
d.set(A2 - 1, G, 76, "barrel[facing=west]")
d.set(A2 - 1, G + 2, 74, slab("wood", top=True))
d.set(A2 - 1, G + 2, 75, slab("wood", top=True))
d.set(A2 - 1, G + 3, 75, "flower_pot")
d.set(A2 - 3, G + 1, 73, "white_candle[candles=2,lit=false]")
d.loot(A2 - 1, G, 77, "kitchen", "west")
d.set(CX, G, 65, "trim_wall")                                      # The telescope, over the middle of the hill
d.set(CX, G + 1, 65, "lightning_rod[facing=north]")
for x in (CX - 5, CX, CX + 5):
    for z in (67, 72):
        h = CAFE + 6 + (z - B1) // 2
        if not (x == CX and z == 72):
            d.set(x, h - 1, z, LAMP)
d.set(A1 + 1, G, 76, "jukebox")
d.set(A1 + 1, G, 77, "barrel[facing=north]")
d.loot(A1 + 2, G, 77, "home", "north")

# ================================================================ The judges. Five boxes going down towards the edge, and a stair tower of their own
JX, JZ = 61, 60
for y in range(1, 17):
    for u in range(-3, 4):
        for s in (-1, 1):
            for at in ((JX + u, y, JZ + 3 * s), (JX + 3 * s, y, JZ + u)):
                block = "trim" if abs(u) == 3 else "wall"
                if u == 0 and y % 4 in (2, 3) and y > 4:
                    block = "glass_pane"
                d.set(*at, block)
winding(JX, JZ, -20, 12, first=8)
d.box(JX - 2, -20, JZ - 2, JX + 2, -20, JZ + 2, "trim")
for y in range(-21, 1):
    d.walls(JX - 3, y, JZ - 3, JX + 3, y, JZ + 3, "foundation")
d.box(JX - 1, 13, JZ - 1, JX + 1, 13, JZ + 1, slab("trim"))
d.hip_roof(JX - 4, JZ - 4, JX + 4, JZ + 4, 17, height=2)
d.box(JX - 2, 19, JZ - 2, JX + 2, 19, JZ + 2, slab("roof"))
for y in range(-17, 12, 4):
    d.set(JX - 1, y, JZ - 1, LAMP)
    d.set(JX + 1, y, JZ + 1, LAMP)
d.door(JX, 1, JZ + 3, "north", "wood")
d.set(JX, 4, JZ + 4, LAMP)
d.box(JX - 1, 5, JZ + 4, JX + 1, 5, JZ + 4, slab("trim"))
for x in (JX - 2, JX - 1, JX + 1, JX + 2):                         # Nobody falls down the stairwell from the landing
    d.set(x, 13, JZ - 2, "air")
for i in range(5):
    f = 12 - i
    z2 = 56 - 3 * i
    z1 = z2 - 2
    d.box(56, f, z1, 64, f, z2, "floor")
    d.box(56, f - 1, z1, 64, f - 1, z2, "accent")
    d.box(55, f, z1, 55, f, z2, "trim")
    d.box(56, f + 5, z1, 65, f + 5, z2, "roof")
    d.box(54, f + 5, z1, 54, f + 5, z2, slab("roof", top=True))
    d.box(55, f + 5, z1, 55, f + 5, z2, RED)
    d.box(64, f + 1, z1, 64, f + 4, z2, "wall")
    d.box(64, f + 2, z1 + 1, 64, f + 3, z1 + 1, "glass_pane")
    d.box(55, f + 1, z1, 55, f + 1, z2, CREAM)
    d.box(55, f + 2, z1, 55, f + 4, z2, "glass_pane")
    d.box(55, f + 1, z2, 60, f + 4, z2, "white_concrete" if i else "trim")
    d.box(55, f + 1, z2, 55, f + 4, z2, "trim")
    d.box(56, f + 1, z1, 56, f + 1, z1 + 1, slab("wood", top=True))      # The desk along the glass
    d.set(57, f + 1, z1 + 1, stairs("wood", "east"))
    d.set(56, f + 2, z1, ("white_candle[candles=1,lit=false]", "brown_candle[candles=1,lit=false]", "red_carpet", "potted_fern", "brown_candle[candles=2,lit=false]")[i])
    d.set(60, f + 1, z1, "wood" if i == 2 else "wood_fence")       # Between box and corridor
    d.set(60, f + 1, z1 + 1, "air")
    d.set(58, f + 4, z1 + 1, LAMP)
    d.set(62, f + 4, z1 + 1, LAMP)
    for x in (61, 62, 63):                                         # Corridor, one step down for each box
        if i:
            d.set(x, f + 1, z2, stairs("wood", "south"))
d.box(61, 13, 57, 61, 14, 57, "air")
d.box(55, 9, 42, 64, 12, 42, lambda x, y, z: "glass_pane" if 56 < x < 63 and y > 9 and x != 60 else "trim" if x in (55, 64, 60) else CREAM)
d.set(60, 9, 43, "air")
d.loot(63, 9, 43, "office", "west")
for z in (46, 51, 55):                                             # It stands on legs
    top = 12 - (56 - z) // 3 - 2
    for x in (56, 64):
        d.box(x, 1, z, x, top, z, STEEL)
        d.set(x, 1, z, CONCRETE)
        d.set(x + (1 if x == 56 else -1), top, z, stairs("trim", "west" if x == 56 else "east", top=True))
    d.box(56, 0, z, 64, 0, z, CONCRETE)
for z in range(47, 55):                                            # Under it: a bench, out of the wind, and a sledge
    if z != 51:
        d.set(64, 1, z, "trim_wall")
d.box(63, 1, 52, 63, 1, 54, stairs("wood", "east"))
sledge(d, 60, 1, 47, "south")

# ================================================================ Through the mountain: from the garage under the hill to the stairs of the judges
def tunnel(x1, z1, x2, z2, floor, high=3, line="foundation", bed="cobbles"):
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            for y in range(floor, floor + high + 2):
                if d.get(x, y, z) != "air":
                    inner = x1 <= x <= x2 and z1 <= z <= z2
                    d.set(x, y, z, bed if inner and y == floor else "air" if inner and y <= floor + high else line)


tunnel(45, 38, 47, 51, LOW)
tunnel(48, 49, 62, 51, LOW)
tunnel(60, 52, 62, 56, -20)
for i in range(6):
    x = 52 + i
    for z in (49, 50, 51):
        d.set(x, LOW + 1 + i, z, stairs("cobblestone", "east"))
        d.box(x, LOW, z, x, LOW + i, z, "foundation")
        d.box(x, LOW + 2 + i, z, x, LOW + 5 + i, z, "air")
    d.box(x, LOW + 6 + i, 48, x, LOW + 6 + i, 52, "foundation")
    for z in (48, 52):
        d.box(x, LOW, z, x, LOW + 6 + i, z, "foundation")
d.box(58, LOW, 49, 62, -21, 51, "foundation")
d.box(58, -20, 49, 62, -20, 51, "cobbles")
d.box(58, -19, 49, 62, -17, 51, "air")
d.box(57, -16, 48, 63, -16, 52, "foundation")
d.box(63, -20, 48, 63, -16, 52, "foundation")
d.box(58, -20, 48, 62, -16, 48, "foundation")
d.box(60, -19, 52, 62, -17, 56, "air")
d.box(JX, -19, 57, JX, -17, 57, "air")
d.set(JX, -20, 57, "trim")
for x, y, z in ((46, LOW + 4, 42), (46, LOW + 4, 47), (50, LOW + 4, 50), (60, -16, 50), (61, -16, 54)):
    d.set(x, y, z, LAMP)

# ---------------------------------------------------------------- The garage under the hill
d.box(27, LOW, 29, 45, -17, 39, "foundation")
d.box(29, LOW, 30, 44, LOW, 38, CONCRETE)
d.box(29, LOW + 1, 30, 44, -19, 38, "air")
d.box(24, LOW + 1, 32, 28, LOW + 5, 36, "air")
d.box(24, LOW, 32, 28, LOW, 36, CONCRETE)
d.box(23, LOW + 6, 31, 24, LOW + 6, 37, RED)
d.box(24, LOW + 1, 31, 24, LOW + 5, 31, "trim")
d.box(24, LOW + 1, 37, 24, LOW + 5, 37, "trim")
d.set(23, LOW + 7, 34, LAMP)
d.box(45, LOW + 1, 37, 45, LOW + 3, 38, "air")
d.box(45, LOW, 37, 45, LOW, 38, "cobbles")
tunnel(46, 33, 54, 35, LOW)                                        # And out again on the other side
d.box(45, LOW + 1, 33, 45, LOW + 3, 35, "air")
d.box(54, LOW + 1, 33, 55, LOW + 3, 35, "air")
d.set(55, LOW, 34, "cobbles")
d.set(50, LOW + 4, 34, LAMP)
for z in (32, 36):
    d.box(30, -19, z, 43, -19, z, lambda x, y, zz: LAMP if x % 4 == 0 else STEEL)


def groomer(x, y, z):
    """The machine that combs the snow, seven long, its blade to the west."""
    for a in (z, z + 4):
        d.box(x + 1, y, a, x + 7, y, a, "black_concrete")
        d.box(x + 1, y + 1, a, x + 7, y + 1, a, "polished_deepslate_slab[type=bottom]")
        for b in (1, 7):
            d.set(x + b, y, a, stairs("polished_deepslate", "east" if b == 1 else "west", top=True))
    d.box(x + 1, y, z + 1, x + 7, y, z + 3, "gray_concrete")
    d.box(x + 1, y + 1, z + 1, x + 7, y + 1, z + 3, RED)
    d.box(x + 3, y + 2, z + 1, x + 5, y + 3, z + 3, "glass")
    d.box(x + 3, y + 1, z + 1, x + 5, y + 1, z + 3, CREAM)
    d.box(x + 3, y + 4, z + 1, x + 5, y + 4, z + 3, slab("smooth_sandstone"))
    d.box(x + 4, y + 2, z + 2, x + 4, y + 3, z + 2, "air")
    d.set(x + 4, y + 2, z + 2, stairs("dark_oak", "east"))
    d.set(x + 4, y + 2, z + 1, "air")
    d.set(x + 4, y + 3, z + 1, "air")
    d.set(x + 3, y + 4, z + 2, LAMP)
    for a in range(z - 1, z + 6):
        d.set(x - 1, y, a, "light_gray_concrete")
        d.set(x - 1, y + 1, a, "iron_bars")
    d.box(x, y, z + 1, x, y, z + 1, "iron_bars")
    d.box(x, y, z + 3, x, y, z + 3, "iron_bars")
    d.box(x + 8, y, z, x + 8, y, z + 4, stairs("polished_deepslate", "west"))


groomer(32, LOW + 1, 31)
for z, block in ((30, "barrel[facing=south]"), (31, "anvil[facing=east]")):
    d.set(44, LOW + 1, z, block)
d.box(30, LOW + 1, 38, 36, LOW + 1, 38, lambda x, y, z: "barrel[facing=north]" if x % 3 == 0 else "spruce_planks")
d.set(31, LOW + 2, 38, "brown_candle[candles=2,lit=false]")
d.set(35, LOW + 2, 38, "flower_pot")
d.set(32, LOW + 1, 37, stairs("spruce", "north"))
d.loot(37, LOW + 1, 38, "tools", "north")
d.box(30, LOW + 1, 30, 30, LOW + 2, 30, "red_wool")                # Gates and nets for the next Sunday
d.box(31, LOW + 1, 30, 31, LOW + 1, 30, "blue_wool")
for x in (38, 39, 40, 41):
    ski(d, x, LOW + 1, 38, ("red", "orange", "blue", "white")[x - 38])

# ================================================================ The stands
def stand(side, z1, z2, rows, roofed):
    """Benches that rise away from the hill. side -1 is west."""
    near = CX + side * 20
    wall = "west" if side < 0 else "east"
    for k in range(rows):
        x = near + side * 2 * k
        y = LOW + k
        for z in range(z1, z2 + 1):
            d.box(x, LOW, z, x, y, z, "foundation" if z in (z1, z2) else "accent")
            d.set(x, y, z, "paving")
            d.box(x + side, LOW, z, x + side, y, z, "foundation" if z in (z1, z2) else "accent")
            aisle = z in (z1 + 7, z2 - 7)
            d.set(x + side, y + 1, z, stairs("trim" if aisle else "wood", wall))
    x = near + side * 2 * rows
    y = LOW + rows
    for z in range(z1, z2 + 1):
        for i in (0, 1):
            d.box(x + side * i, LOW, z, x + side * i, y, z, "foundation" if z in (z1, z2) or i else "accent")
            d.set(x + side * i, y, z, "paving")
        d.set(x + side, y + 1, z, "trim_wall" if not roofed else "wall")
    for z in (z1, z2):                                             # Cheeks
        for k in range(rows):
            for i in (0, 1):
                d.set(near + side * (2 * k + i), LOW + k + 1 + i, z, "trim" if i else "trim")
                d.set(near + side * (2 * k + i), LOW + k + 2 + i, z, slab("trim"))
    for z in range(z1, z2 + 1):
        d.set(near - side, LOW + 1, z, "trim_wall") if z not in (z1 + 7, z2 - 7, z1, z2) else None
    return x, y


wx, wy = stand(-1, 5, 27, 6, False)
ex, ey = stand(1, 5, 27, 6, True)
for z in range(8, 27, 6):                                          # Flags along the open one
    d.box(wx - 1, wy + 1, z, wx - 1, wy + 7, z, "wood_fence")
    for i in (1, 2):
        d.set(wx - 1, wy + 7, z - i, "red_wool")
        d.set(wx - 1, wy + 6, z - i, "white_wool")
# Ways up to the top of it from behind, and a hot drink below
for i in range(wy - LOW):
    d.set(wx - 2, LOW + 1 + i, 21 - i, stairs("trim", "north"))
    d.box(wx - 2, LOW, 21 - i, wx - 2, LOW + i, 21 - i, "foundation")
top = 21 - (wy - LOW)
d.box(wx - 2, LOW, top, wx - 2, wy, top, "foundation")
d.set(wx - 2, wy, top, "paving")
d.set(wx - 1, wy + 1, top, "air")
d.clear(wx - 1, wy + 2, top, wx - 1, wy + 2, top)
# The roof over the other: it leans out over the people
for z in range(4, 29):
    for i in range(0, 15):
        x = ex + 1 - i
        h = ey + 8 + (i // 3)
        rib = (z - 4) % 6 == 0
        d.set(x, h, z, RED if i == 14 else "roof" if i % 3 != 0 or rib else "roof")
        if rib:
            d.set(x, h - 1, z, log(axis="x"))
    d.box(ex + 1, ey + 1, z, ex + 1, ey + 7, z, lambda x, y, zz: "trim" if (zz - 4) % 6 == 0 else "glass_pane" if y in (ey + 3, ey + 4) else "wall") if 5 <= z <= 27 else None
    if (z - 4) % 6 == 3:
        d.set(ex - 6, ey + 9, z, LAMP)
        d.set(ex - 1, ey + 7, z, LAMP)
for z in (4, 28):
    d.box(ex + 1, LOW + 1, z, ex + 1, ey + 7, z, "trim")
d.box(ex + 1, LOW + 1, 5, ex + 1, ey, 27, "wall")

# Under its highest rows, warm from the kitchen: a bar, its door at the back
d.box(ex - 5, LOW + 1, 11, ex, LOW + 3, 21, "spruce_planks")
d.box(ex - 4, LOW + 1, 12, ex, LOW + 3, 20, "air")
d.box(ex - 4, LOW, 12, ex + 1, LOW, 20, "spruce_planks")
d.box(ex + 1, LOW + 1, 15, ex + 1, LOW + 2, 16, "air")
d.box(ex + 2, LOW, 13, ex + 5, LOW, 18, "cobbles")
d.box(ex + 1, LOW + 1, 14, ex + 1, LOW + 3, 14, RED)
d.box(ex + 1, LOW + 1, 17, ex + 1, LOW + 3, 17, RED)
d.box(ex + 1, LOW + 3, 15, ex + 1, LOW + 3, 16, RED)
for z in (12, 13, 14):
    d.set(ex - 2, LOW + 1, z, "barrel[facing=east]" if z != 13 else "spruce_planks")
    d.set(ex - 4, LOW + 2, z, slab("spruce", top=True)) if z != 14 else None
d.set(ex - 2, LOW + 2, 12, "white_candle[candles=3,lit=false]")
d.set(ex - 2, LOW + 2, 14, "flower_pot")
d.set(ex - 4, LOW + 1, 12, "smoker[facing=east,lit=false]")
d.set(ex - 4, LOW + 3, 13, "potted_red_tulip")
d.loot(ex - 3, LOW + 1, 12, "kitchen", "south")
for z in (18, 20):
    d.set(ex - 3, LOW + 1, z, "spruce_fence")
    d.set(ex - 3, LOW + 2, z, "red_carpet")
    d.set(ex - 4, LOW + 1, z, stairs("spruce", "west"))
    d.set(ex - 2, LOW + 1, z, stairs("spruce", "east"))
for i, colour in enumerate(("red", "white", "blue")):
    ski(d, ex, LOW + 1, 18 + i, colour)
d.set(ex - 2, LOW + 4, 16, LAMP)

# ================================================================ Outrun: a fence of straw, the board, flags, a way out to the north
for x in range(20, 59):
    if abs(x - CX) > 2:
        d.set(x, LOW + 1, 1, "hay_block[axis=x]")
        if x % 3 == 0:
            d.set(x, LOW + 2, 1, "hay_block[axis=x]")
for x in (23, 29, 35, 43, 49, 55):
    flag(x, LOW + 1, 2, 7, to=-1 if x < CX else 1)
d.mark(CX, LOW + 1, 0, "path", "north")
for x in (64, 74):
    d.box(x, LOW + 1, 2, x, LOW + 9, 2, STEEL)
d.box(63, LOW + 4, 2, 75, LOW + 10, 2, "black_concrete")
d.box(63, LOW + 4, 2, 75, LOW + 4, 2, RED)
d.box(63, LOW + 10, 2, 75, LOW + 10, 2, RED)
for x in range(65, 74, 2):                                         # Five judges, five columns
    d.box(x, LOW + 6, 2, x, LOW + 8, 2, LAMP)
d.box(62, LOW + 11, 1, 76, LOW + 11, 3, slab("roof"))

# ---------------------------------------------------------------- Floodlights
mast(20, 1, 47, 20, "east")
mast(3, LOW + 1, 33, 26, "east")
mast(75, LOW + 1, 33, 26, "west")

# ================================================================ The yard above: paths, the jumpers' house, firs
d.box(28, 0, 44, 30, 0, 78, "cobbles")
d.box(24, 0, 44, 30, 0, 46, "cobbles")
d.box(28, 0, 78, 52, 0, 78, "cobbles")
d.box(50, 0, 44, 52, 0, 78, "cobbles")
d.box(53, 0, 64, 62, 0, 66, "cobbles")
d.box(50, 0, 44, 54, 0, 46, "cobbles")
for x in list(range(0, 24)) + list(range(28, 36)) + list(range(43, 51)) + list(range(55, 79)):    # Nobody walks over the edge in a snowstorm
    if d.get(x, 1, 44) is None:
        d.set(x, 1, 44, "wood_fence")
# House
d.box(9, 0, 62, 25, 0, 74, "foundation")
d.box(10, 0, 63, 24, 0, 73, "floor")
d.walls(9, 1, 62, 25, 4, 74, lambda x, y, z: "foundation" if y == 1 else "wall")
for x in (9, 25):
    for z in (62, 74):
        d.box(x, 1, z, x, 4, z, "trim")
house = Roof(d, 7, 60, 27, 76, 4, ridge="x")
for x in (9, 25):
    house.gable(x, 62, 74, 5)
house.beams([62, 65, 68, 71, 74])
house.beams([68], 10, 24)
d.box(17, 1, 63, 17, 4, 73, "wood")
d.box(17, 5, 64, 17, 6, 72, "wood")
d.box(17, 1, 67, 17, 3, 68, "air")
for z1, z2 in ((64, 65), (71, 72)):
    window(d, "west", 9, z1, z2, 2, 3)
for z1, z2 in ((64, 65), (71, 72)):
    window(d, "east", 25, z1, z2, 2, 3)
for x1, x2 in ((11, 12), (14, 15), (19, 20), (22, 23)):
    window(d, "south", 74, x1, x2, 2, 3)
    window(d, "north", 62, x1, x2, 2, 3)
doorway(d, "east", 25, 68, open=True)
d.box(26, 0, 67, 27, 0, 69, "cobbles")
for z in (64, 65, 66):                                              # Waxing benches with irons, skis against the wall
    d.set(21, 1, z, "spruce_planks")
d.set(21, 2, 64, "red_candle[candles=3,lit=false]")
d.set(21, 2, 66, "heavy_weighted_pressure_plate")
ski(d, 21, 1, 70, "orange")
for i, colour in enumerate(("red", "blue", "yellow", "white", "orange", "lime", "red")):
    ski(d, 18, 1, 64 + i + (2 if i > 2 else 0), colour)
    d.set(18, 3, 64 + i + (2 if i > 2 else 0), slab("wood", top=True))
d.set(24, 1, 70, "blast_furnace[facing=west,lit=false]")
d.box(24, 2, 70, 24, 7, 70, "foundation")
d.box(24, 7, 70, 24, 10, 70, "foundation")
d.set(24, 1, 71, slab("wood", top=True))
d.set(24, 1, 72, slab("wood", top=True))
d.loot(19, 1, 73, "tools", "north")
for i, x in enumerate(range(10, 16)):                               # Lockers, and boots under the bench
    d.set(x, 1, 73, "red_concrete" if i % 2 else CREAM)
    d.set(x, 2, 73, "red_concrete" if i % 2 else CREAM)
    d.set(x, 1, 72, f"iron_trapdoor[facing=north,half=bottom,open=true]")
    d.set(x, 2, 72, f"iron_trapdoor[facing=north,half=bottom,open=true]")
for x in range(11, 16):
    d.set(x, 1, 70, slab("wood", top=True))
boots(d, [(11, 69), (13, 69), (14, 69)])
d.set(10, 1, 63, "water_cauldron[level=1]")
d.set(11, 1, 63, "water_cauldron[level=3]")
for x in (13, 14, 15):
    d.box(x, 1, 63, x, 1, 63, slab("wood", top=True))
d.loot(16, 1, 63, "medical", "south")
d.set(16, 1, 71, "barrel[facing=west]")
for x in (13, 21):
    d.set(x, 6, 68, LAMP)
house.cover(5, reach=4.5)
for x, z, high in ((3, 51, 11), (8, 55, 9), (4, 70, 12), (14, 52, 8), (70, 52, 12), (75, 60, 10), (70, 70, 13), (74, 75, 9), (60, 74, 8), (3, 77, 7)):
    fir(d, x, 1, z, high)
for x, z, high in ((7, 38, 12), (12, 34, 9), (17, 40, 8), (71, 39, 12), (64, 37, 9), (60, 41, 8)):
    fir(d, x, LOW + 1, z, high)
for x in (CX - 9, CX + 9):
    flag(x, 1, 76, 9, to=-1 if x < CX else 1)
drifts(d, lambda x, z: z == 78 or 49 < x < 53)
for x in range(0, 79):
    for z in range(3, 44):
        if d.get(x, LOW + 1, z) is None and d.get(x, LOW, z) == "snow_block" and not LEFT - 7 <= x <= RIGHT + 7 and d.random.random() < 0.8:
            d.set(x, LOW + 1, z, f"snow[layers={1 + (x * 3 + z * 5) % 7 // 3}]")
d.save()
