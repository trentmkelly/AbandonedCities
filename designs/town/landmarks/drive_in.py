"""A drive-in cinema: the great screen on its timber frame, still showing the monster; curved rows of humps with a speaker
at every place; a snack bar with the projection room on top; ticket booth, sign, playground, and those who never drove home.

The pupil of the monster is a hole. Stairs behind the screen lead up to it (platforms on layers 8 and 16), and somebody
who liked the view moved in there.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("drive_in", "Drive-in cinema", world="town", entrance=10)
S = d.size
CX, CZ = 27.5, 4                     # what the rows curve around
ROWS = [(17, 0, 15), (25, 0, 23), (33, 12, 25), (41, 15, 25)]     # radius, and how far from the middle each row runs

# ---------------------------------------------------------------- the ground


def patch(x, z):
    """Soft blotches, the same every time."""
    return math.sin(x * 0.43 + 1.7 * math.sin(z * 0.21)) + math.sin(z * 0.37 + 1.3 * math.sin(x * 0.17))


for x in range(S):
    for z in range(S):
        edge = min(x, S - 1 - x, (S - 1 - z) * 1.6, z * 1.1) + patch(x, z)
        blot = patch(x + 9, z * 1.3)
        d.set(x, 0, z, "grass" if edge < 3 or blot > 1.6 else "gravel" if blot < -0.8 else "dirt_path" if blot > 0.9 else "coarse_dirt")
d.box(8, 0, 40, 12, 0, S - 1, "road"), d.box(43, 0, 44, 47, 0, S - 1, "road")
d.box(12, 0, 48, 43, 0, 49, "road")
for z in (43, 46, 52):
    d.set(10, 0, z, "yellow_terracotta"), d.set(45, 0, z, "yellow_terracotta")
d.box(17, 0, 34, 38, 0, 47, "paving_2")
d.box(18, 0, 34, 37, 0, 36, "paving")
d.box(17, 0, 9, 38, 0, 14, "sand")

# ---------------------------------------------------------------- the screen and what stands behind it

X1, X2, LOW, HIGH = 10, 45, 6, 24
POSTS = range(X1, X2 + 1, 7)
P1, P2 = 8, 16
NIGHT, DUSK, GLOW = "blue_terracotta", "purple_terracotta", "magenta_terracotta"
SKIN, SHADE, BLACK, WHITE = "orange_concrete", "orange_terracotta", "black_concrete", "white_concrete"
EX, EY = 25, 18                      # the eye


def film(x, y):
    """One frame of the last reel: the thing from the swamp comes to town."""
    def line(points, width):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            for t in range(21):
                if math.hypot(x - ax - (bx - ax) * t / 20, y - ay - (by - ay) * t / 20) <= width:
                    return True
        return False

    if (abs(x - EX), y) in ((0, 20), (1, 20), (2, 21), (3, 21), (3, 22)):   # an angry brow
        return BLACK
    eye = math.hypot(x - EX, (y - EY) * 1.05)
    if eye <= 0.5:
        return BLACK
    if eye <= 1.6:
        return "lime_concrete"
    if eye <= 3.1:
        return WHITE
    # houses in front, black against the glow, a few windows lit
    roofs = {11: 9, 12: 9, 13: 11, 14: 11, 15: 8, 16: 9, 17: 9, 18: 10, 19: 8, 20: 8, 21: 9, 22: 9, 23: 8, 24: 8, 25: 9, 26: 8, 27: 10, 28: 10, 29: 8, 30: 8,
             31: 9, 32: 12, 33: 12, 34: 9, 35: 9, 36: 20, 37: 20, 38: 21, 39: 20, 40: 10, 41: 13, 42: 13, 43: 13, 44: 9}
    arm = line([(32, 11), (34, 14), (37.5, 14.5), (41, 15.5), (41, 17.5), (37.5, 17.5), (34.5, 18.5), (35, 20.5)], 0.95)
    if arm and not (x >= 40.5 and y > 17):
        return SKIN if (x + y) % 5 else SHADE
    if y <= roofs[x]:
        lit = (x * 7 + y * 5) % 6 == 0 or x in (37, 38) and y % 2 == 0 and (x + y // 2) % 2
        return "yellow_concrete" if lit and y < roofs[x] else BLACK
    if (abs(x - EX), y) in ((6, 23), (6, 22), (5, 22), (5, 21), (7, 23)):   # horns
        return "white_terracotta"
    body = ((x - EX) / 7.6) ** 2 + ((y - 15) / 7.3) ** 2
    if body <= 1:
        if 11 <= y <= 13 and abs(x - EX) <= 5.5 - (13 - y) * 0.8:
            if y == 13 and (x - EX) % 2 == 0 or y == 11 and (x - EX) % 2:
                return WHITE
            return "red_terracotta" if y == 11 else BLACK
        if y >= 21 and (x + y) % 4 == 0 or (x, y) in ((19, 16), (31, 15), (20, 14), (30, 18)):
            return SHADE
        return SHADE if x - EX > 5 and y < 19 or body > 0.86 and x > EX else SKIN
    if line([(18, 12), (15, 12), (12.6, 14), (12.6, 17), (14.5, 17.8)], 0.95):
        return SKIN if (x + y) % 5 else SHADE
    if (x, y) in ((40, 22), (41, 22), (42, 22), (43, 22), (41, 23), (41, 21), (43, 23)):
        return "light_gray_concrete"                                  # a plane that should turn back
    if math.hypot(x - 14, y - 21.3) <= 1.3:
        return "yellow_concrete"
    return NIGHT if y > 17 else DUSK if y > 12 else GLOW


d.box(X1, LOW, 6, X2, HIGH, 6, "wood")
d.box(X1, LOW, 7, X2, HIGH, 7, WHITE)
for x in range(X1 + 1, X2):
    for y in range(LOW + 1, HIGH):
        d.set(x, y, 7, film(x, y))
for z in (6, 7):
    d.clear(EX, EY, z, EX, EY, z)
for x in range(X1 - 1, X2 + 2):                                       # a coping, and the walkway of the man with the brush
    d.set(x, HIGH + 1, 7, slab("wood")), d.set(x, HIGH + 1, 6, slab("wood"))
    d.set(x, LOW - 1, 7, log("wood_beam", "x"))
for y in range(LOW - 1, HIGH + 1):
    d.set(X1 - 1, y, 7, log("wood_beam")), d.set(X2 + 1, y, 7, log("wood_beam"))
for x in POSTS:
    d.box(x, 1, 2, x, HIGH - 1, 2, log("wood_log"))
    d.box(x, 1, 6, x, HIGH, 6, log("wood_log"))
    d.set(x, 1, 7, "foundation"), d.set(x, 1, 1, "foundation"), d.box(x, 0, 1, x, 0, 7, "foundation")
    d.set(x, 5, 7, log("wood_beam", "z"))
    d.set(x, 4, 7, stairs("wood", "north", top=True))
    for y in (P1, P2, HIGH - 1):
        d.box(x, y, 3, x, y, 5, log("wood_beam", "z"))
for y in (P1, P2, HIGH - 1):
    d.box(X1, y, 2, X2, y, 2, log("wood_beam", "x"))


def rod(a, y, n, z, rise):
    """A slanting beam of n steps in the plane z, cut from stairs."""
    up, down = ("east", "west") if rise > 0 else ("west", "east")
    for k in range(n):
        d.set(a + rise * k, y + k, z, stairs("wood", up))
        if k < n - 1:
            d.set(a + rise * (k + 1), y + k, z, stairs("wood", down, top=True))


for n, x in enumerate(list(POSTS)[:-1]):
    for level, y in enumerate((1, P1 + 1, P2 + 1)):
        if (n, level) != (4, 0):
            rod(x + 1 if (n + level) % 2 else x + 6, y, 6, 2, 1 if (n + level) % 2 else -1)
# stairs and platforms
for x1, x2, y in ((18, 36, P1), (18, 44, P2)):
    d.box(x1, y, 3, x2, y, 5, slab("wood", top=True))
for x in POSTS:
    for y in (P1, P2):
        d.set(x, y, 4, log("wood_beam", "z")) if 17 <= x else None
d.flight(43, 1, 4, "west", P1)
d.flight(25, P1 + 1, 4, "east", P2 - P1)
for x1, x2, y in ((18, 36, P1), (18, 44, P2)):
    for x in range(x1, x2 + 1):
        if d.get(x, y + 1, 2) is None or "stairs" in d.get(x, y + 1, 2):
            d.set(x, y + 1, 2, "wood_fence")
    d.box(x1, y + 1, 3, x1, y + 1, 5, "wood_fence")
d.box(37, P1 + 1, 3, 37, P1 + 1, 3, "wood_fence"), d.set(37, P1 + 1, 5, "wood_fence")
d.set(37, P1, 3, slab("wood", top=True)), d.set(37, P1, 5, slab("wood", top=True))
d.box(44, P2 + 1, 3, 44, P2 + 1, 5, "wood_fence")
# paint for the screen, on the first platform
d.set(20, P1 + 1, 5, "white_concrete"), d.set(19, P1 + 1, 5, "barrel[facing=up]"), d.set(19, P1 + 1, 4, "cauldron")
# whoever moved in behind the eye
d.box(18, P2 + 4, 2, 24, P2 + 4, 5, slab("wood")), d.box(18, P2 + 1, 2, 18, P2 + 3, 5, "wood")
d.box(20, P2 + 2, 2, 22, P2 + 3, 2, "wood"), d.set(19, P2 + 2, 2, "wood"), d.set(23, P2 + 2, 2, "glass_pane"), d.set(23, P2 + 3, 2, "wood")
d.bed(19, P2 + 1, 4, "north", "green")
d.set(19, P2 + 1, 5, "barrel[facing=up]"), d.set(19, P2 + 2, 5, "white_candle[candles=3]")
d.loot(21, P2 + 1, 5, "treasure", "north"), d.set(22, P2 + 1, 5, "crafting_table"), d.set(22, P2 + 2, 5, "flower_pot")
d.set(EX, P2 + 1, 5, slab("wood")), d.set(26, P2 + 1, 5, "decorated_pot[facing=north]")
d.set(20, P2 + 1, 5, "red_carpet"), d.set(21, P2 + 1, 4, "red_carpet"), d.set(20, P2 + 1, 4, "red_carpet")

# ---------------------------------------------------------------- the playground under the screen

d.box(18, 1, 11, 18, 3, 11, "wood_fence"), d.box(24, 1, 11, 24, 3, 11, "wood_fence"), d.box(18, 4, 11, 24, 4, 11, log("wood_beam", "x"))
for x in (20, 22):
    d.box(x, 2, 11, x, 3, 11, "iron_chain[axis=y]"), d.set(x, 1, 11, slab("wood", top=True))
d.box(35, 1, 11, 36, 3, 11, "red_concrete"), d.set(35, 4, 11, "wood_fence")
for i, z in enumerate((12, 13, 14)):
    d.set(36, 3 - i, z, stairs("cut_copper", "north")), d.box(36, 1, z, 36, 2 - i, z, "red_concrete") if i < 2 else None
for y in (1, 2, 3):
    d.set(36, y, 10, "ladder[facing=north]")
d.set(29, 1, 12, "wood_fence"), d.box(27, 2, 12, 31, 2, 12, slab("wood"))    # seesaw
d.set(27, 2, 12, None)

# ---------------------------------------------------------------- the rows


def hump(x, r):
    return round(CZ + math.sqrt(max(0, r * r - (x - CX) ** 2)))


for r, near, reach in ROWS:
    for x in range(S):
        off = abs(x - CX)
        if near <= off <= reach:
            z, before = hump(x, r), hump(x + (1 if x < CX else -1), r) if off > 1 else hump(x, r)
            for q in range(min(z, before - 1 if before > z else before), max(z, before - 1 if before > z else z) + 1):
                if d.get(x, 0, q) not in ("road", "paving", "paving_2"):
                    for deep in (q, q + 1):
                        d.set(x, 1, deep, slab("cobbles")), d.set(x, 0, deep, "cobbles")
    places = [n for n in range(-4, 5)]
    for n in places:                                                  # a post with a speaker between every two cars
        x = round(CX + n * 6 + 0.2)
        if 0 < x < S - 1 and near <= abs(x - CX) <= reach and d.get(x, 1, hump(x, r)) == slab("cobbles"):
            z = hump(x, r)
            d.set(x, 1, z, "wood_fence"), d.set(x, 2, z, "wood_fence"), d.set(x, 3, z, "heavy_core")

# ---------------------------------------------------------------- those who never left


def car(x, z, paint, top, turns=0, second=None):
    """A car with its nose at the north end, 3 wide and 6 long. `top` is the carpet that stands for its roof."""
    c = Design("car", "Car", type="car", size=9)
    second = second or paint
    c.box(0, 1, 0, 2, 1, 5, paint)
    c.set(1, 1, 0, "light_gray_concrete")
    for side in (0, 2):
        c.set(side, 1, 1, BLACK), c.set(side, 1, 4, BLACK)
        c.set(side, 2, 5, slab("waxed_cut_copper") if paint == "orange_concrete" else None)
    c.box(0, 2, 2, 2, 2, 4, "gray_stained_glass")
    c.box(0, 2, 3, 0, 2, 3, "gray_stained_glass_pane"), c.box(2, 2, 3, 2, 2, 3, "gray_stained_glass_pane")
    c.set(1, 2, 3, "air"), c.set(1, 1, 3, stairs("wood", "south"))
    c.box(0, 3, 2, 2, 3, 4, top)
    d.paste({at: b for at, b in c.copy(0, 0, 0, 2, 4, 5).items() if b != "air"}, x, 0, z, turns)


car(23, 22, "light_blue_terracotta", "white_carpet")
car(35, 21, "red_terracotta", "red_carpet")
car(11, 27, "orange_concrete", "black_carpet")
car(40, 30, "white_terracotta", "light_gray_carpet")
# a pickup, parked tail first with a mattress in the back
PX, PZ, PAINT = 15, 28, "green_concrete"
for z in range(PZ, PZ + 7):
    d.box(PX, 1, z, PX + 2, 1, z, PAINT)
    if z < PZ + 3:
        d.set(PX, 2, z, PAINT), d.set(PX + 2, 2, z, PAINT), d.set(PX + 1, 1, z, "wood")
for z in (PZ + 1, PZ + 5):
    d.set(PX, 1, z, BLACK), d.set(PX + 2, 1, z, BLACK)
d.box(PX, 2, PZ + 3, PX + 2, 2, PZ + 4, "gray_stained_glass"), d.box(PX, 3, PZ + 3, PX + 2, 3, PZ + 4, "green_carpet")
d.bed(PX + 1, 2, PZ + 1, "south", "red"), d.set(PX + 1, 1, PZ + 6, "light_gray_concrete")
# and the farmer, who came by tractor with the whole family on the hay
d.box(45, 1, 24, 45, 1, 26, "red_concrete"), d.set(45, 2, 24, "polished_deepslate_wall"), d.set(45, 2, 25, "red_concrete"), d.set(45, 2, 26, stairs("wood", "south"))
for x in (44, 46):
    d.set(x, 1, 24, "polished_blackstone_button[face=wall,facing=%s]" % ("west" if x == 44 else "east"))
    d.box(x, 1, 26, x, 2, 26, BLACK)
d.set(45, 1, 27, "iron_chain[axis=z]")
d.box(44, 1, 28, 46, 1, 32, slab("wood", top=True)), d.box(44, 2, 28, 46, 2, 28, "hay_block"), d.box(44, 2, 30, 46, 2, 30, "hay_block[axis=x]"), d.set(45, 2, 32, "hay_block")
d.set(44, 2, 32, "wood_fence"), d.set(46, 2, 32, "wood_fence")

# ---------------------------------------------------------------- snack bar, with the projection room on its roof

BX1, BZ1, BX2, BZ2, MX, F = 19, 38, 36, 46, 29, 5
d.walls(BX1, 1, BZ1, BX2, 4, BZ2, "wall"), d.walls(BX1, 1, BZ1, BX2, 1, BZ2, "accent")
for x in range(BX1 + 1, BX2):
    for z in range(BZ1 + 1, BZ2):
        d.set(x, 0, z, "polished_deepslate" if (x + z) % 2 else "smooth_quartz")
d.box(BX1, F, BZ1, BX2, F, BZ2, "wood")
d.walls(BX1, F, BZ1, BX2, F, BZ2, "trim")
d.box(BX1 + 1, F, BZ1 + 1, MX - 1, F, BZ2 - 1, "floor")
d.walls(BX1, F + 1, BZ1, MX, 9, BZ2, "wood")
for x in (BX1, 24, MX):
    for z in (BZ1, BZ2):
        d.box(x, F + 1, z, x, 9, z, log("wood_log"))
# a roof that lifts its chin towards the screen
for z in range(BZ1 - 2, BZ2 + 2):
    half = 19 + (BZ2 + 1 - z) // 2                                    # twice the height
    for x in range(BX1 - 1, MX + 2):
        d.set(x, half // 2, z, slab("roof", top=bool(half % 2)))
        for y in range(10, half // 2):
            if x in (BX1, MX) and BZ1 <= z <= BZ2 or z == BZ1 and BX1 < x < MX:
                d.set(x, y, z, "wood")
# canopy for the queue
d.box(BX1 - 1, F, BZ1 - 3, BX2 + 1, F, BZ1 - 1, slab("roof"))
d.box(BX1 - 1, F, BZ1 - 3, BX2 + 1, F, BZ1 - 3, "red_terracotta")
for x in range(BX1, BX2 + 1, 2):
    d.set(x, F, BZ1 - 3, "redstone_lamp")
for x in (18, 24, 31, 37):
    d.box(x, 1, BZ1 - 3, x, F - 1, BZ1 - 3, "wood_fence")
# windows and doors downstairs
for x in (20, 35):
    d.clear(x, 1, BZ1, x, 2, BZ1), d.set(x, 0, BZ1, "paving")
for x1, x2 in ((22, 25), (27, 28), (30, 33)):
    d.box(x1, 2, BZ1, x2, 3, BZ1, "glass_pane")
    d.box(x1, 1, BZ1 - 1, x2, 1, BZ1 - 1, "wood_trapdoor[facing=north,half=top,open=false]")
for x1, x2 in ((22, 23), (26, 27)):
    d.box(x1, 3, BZ2, x2, 3, BZ2, "glass_pane")
d.box(BX2, 3, 40, BX2, 3, 41, "glass_pane"), d.box(BX1, 2, 40, BX1, 3, 41, "glass_pane"), d.set(BX2, 4, 44, "wood_trapdoor[facing=east,half=bottom,open=true]")
d.door(29, 1, BZ2, "north")
# next week's posters, beside the back door
for x, low, high in ((31, "purple_terracotta", "orange_concrete"), (32, "black_concrete", "orange_concrete"), (34, "light_blue_terracotta", "white_concrete"), (35, "red_terracotta", "light_blue_terracotta")):
    d.set(x, 2, BZ2, low), d.set(x, 3, BZ2, high)
d.box(31, 1, BZ2 + 1, 35, 1, BZ2 + 1, "wood_trapdoor[facing=south,half=top,open=false]")
# counter, menu, popcorn
d.box(22, 1, 42, 30, 1, 42, "red_concrete")
for x in range(22, 31):
    d.set(x, 2, 42, "white_carpet" if x not in (24, 28) else None)
d.box(21, 1, 42, 21, 2, 42, "red_concrete"), d.set(21, 3, 42, "yellow_stained_glass"), d.set(21, 2, 42, "yellow_concrete")
d.set(24, 2, 42, "cake[bites=2]"), d.set(28, 2, 42, "brewing_stand")
d.box(22, 4, 42, 30, 4, 42, BLACK)
for x, colour in ((23, "yellow"), (25, "red"), (26, "orange"), (28, "light_blue"), (29, "yellow")):
    d.set(x, 4, 42, colour + "_concrete")
for x in (23, 26, 29):
    d.set(x, 1, 41, slab("wood"))
d.box(23, 1, 45, 24, 1, 45, "smoker[facing=north]"), d.set(25, 1, 45, "iron_block"), d.set(26, 1, 45, "water_cauldron[level=2]"), d.set(27, 1, 45, "barrel[facing=up]")
d.set(22, 1, 45, "white_concrete"), d.set(22, 2, 45, "white_concrete"), d.set(22, 2, 44, "stone_button[face=wall,facing=north]")
d.loot(30, 1, 45, "kitchen", "north"), d.set(30, 1, 44, "barrel[facing=west]")
# tables by the window
for x in (24, 31):
    d.set(x, 1, 39, "wood_fence"), d.set(x, 2, 39, "red_carpet"), d.set(x - 1, 1, 39, stairs("wood", "west")), d.set(x + 1, 1, 39, stairs("wood", "east"))
# toilets
d.box(31, 1, 42, 35, 4, 42, "white_terracotta"), d.box(31, 1, 43, 31, 4, 45, "white_terracotta")
d.door(34, 1, 42, "south", hinge="right")
d.box(32, 0, 43, 35, 0, 45, "light_blue_terracotta")
for x in (32, 34):
    d.set(x, 1, 45, stairs("quartz", "south"))
d.box(33, 1, 45, 33, 2, 45, "white_concrete"), d.set(35, 1, 45, "water_cauldron[level=1]"), d.set(35, 1, 43, "water_cauldron[level=1]")

# the stairs up, behind the popcorn
d.flight(20, 1, 45, "north", F)
d.box(21, 1, 43, 21, 1, 44, None)
for z in range(42, 46):
    d.set(21, F + 1, z, "wood_fence")
# projection room: two ports, two projectors, and the last film
d.box(21, 7, BZ1, 28, 8, BZ1, "white_terracotta")
for x in (23, 26):
    d.set(x, 7, BZ1, "glass_pane"), d.set(x + 1, 7, BZ1, "glass_pane")
    d.set(x, 6, 40, "polished_deepslate"), d.set(x, 7, 40, "dropper[facing=north]"), d.set(x, 6, 41, "blast_furnace[facing=south]"), d.set(x, 7, 41, "smooth_basalt")
    d.set(x, 8, 41, "grindstone[face=floor,facing=east]"), d.set(x, 8, 40, "grindstone[face=floor,facing=east]")
d.box(BX1, 7, 40, BX1, 8, 41, "glass_pane"), d.box(BX1, 7, 43, BX1, 8, 44, "glass_pane")
d.box(23, 6, 45, 27, 6, 45, slab("wood", top=True))
for x, what in ((23, "light_weighted_pressure_plate"), (24, "heavy_weighted_pressure_plate"), (25, "grindstone[face=floor,facing=north]"), (26, "heavy_weighted_pressure_plate"), (27, "white_candle[candles=2]")):
    d.set(x, 7, 45, what)
d.set(25, 6, 44, stairs("wood", "north"))
d.box(28, 6, 44, 28, 7, 45, "chiseled_bookshelf[facing=west]"), d.loot(28, 6, 43, "tools", "west")
d.set(28, 6, 39, "jukebox")
d.box(23, 8, BZ2, 26, 8, BZ2, "glass_pane")
d.door(MX, F + 1, 41, "west")
# the terrace: deck chairs with the best view in town
for x in range(MX + 1, BX2 + 1):
    d.set(x, F + 1, BZ1, "wood_fence"), d.set(x, F + 1, BZ2, "wood_fence")
d.box(BX2, F + 1, BZ1, BX2, F + 1, BZ2, "wood_fence")
d.blocks.pop((30, F + 1, BZ1), None)                                # the smokers' way out onto the canopy
for x, colour in ((31, "red"), (33, "yellow"), (34, "light_blue")):
    d.set(x, F + 1, 41, stairs("wood", "south")), d.set(x, F + 1, 40, colour + "_carpet")
d.set(32, F + 1, 41, "barrel[facing=up]"), d.set(32, F + 2, 41, "flower_pot")
d.box(33, F + 1, 44, 34, F + 2, 45, "cut_copper"), d.set(33, F + 3, 44, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(31, F + 1, 45, "polished_deepslate_wall"), d.set(31, F + 2, 45, "polished_deepslate_wall")
# benches out in front, all facing one way
for x in (20, 21, 23, 24, 32, 33, 35, 36):
    d.set(x, 1, 34, stairs("wood", "south"))
d.set(22, 1, 34, "barrel[facing=up]")
d.set(39, 1, 39, "barrel[facing=up]"), d.set(39, 1, 40, "barrel[facing=up]")
d.box(17, 1, 43, 17, 1, 45, "white_concrete"), d.set(17, 2, 44, "lever[face=floor,facing=north]")

# ---------------------------------------------------------------- ticket booth, astride the way in

d.box(13, 0, 42, 16, 0, 46, "floor")
d.walls(13, 1, 42, 16, 3, 46, "wood"), d.walls(13, 1, 42, 16, 1, 46, "wall")
d.box(13, 2, 43, 13, 3, 45, "glass_pane"), d.set(13, 2, 44, None), d.clear(13, 2, 44, 13, 2, 44)
d.box(14, 2, 42, 15, 3, 42, "glass_pane"), d.box(14, 2, 46, 15, 3, 46, "glass_pane")
d.door(16, 1, 44, "west")
d.box(14, 1, 43, 14, 1, 43, "barrel[facing=east]"), d.set(14, 1, 45, slab("wood", top=True)), d.set(14, 2, 45, "stone_pressure_plate"), d.loot(15, 1, 45, "shop", "north"), d.set(14, 1, 44, slab("wood"))
d.box(6, 4, 41, 17, 4, 47, slab("roof")), d.box(6, 4, 47, 17, 4, 47, "red_terracotta"), d.box(6, 4, 41, 17, 4, 41, "red_terracotta")
for x in range(7, 17, 2):
    d.set(x, 4, 47, "redstone_lamp")
d.box(6, 1, 42, 6, 3, 42, "wood_fence"), d.box(6, 1, 46, 6, 3, 46, "wood_fence")
d.set(7, 1, 44, "trim"), d.set(13, 1, 41, "trim")
for y in range(2, 4):
    d.set(7, y, 44, "red_concrete" if y % 2 else WHITE)

# ---------------------------------------------------------------- the sign

SIGN = ["......RRRRRRRRR",
        "..YYYYRWWWWWWWR",
        ".YY..YRWKKWKKWR",
        ".Y....RWWWWWWWR",
        "YYY...RWKWKKKWR",
        ".Y....RWWWWWWWR",
        "......RRRRRRRRR"]
INK = {"R": "red_concrete", "Y": "yellow_concrete", "W": WHITE, "K": BLACK}
for row, line in enumerate(SIGN):
    for i, letter in enumerate(line):
        if letter != ".":
            d.set(10 + i, 12 - row, 51, "redstone_lamp" if letter == "Y" and (i + row) % 2 else INK[letter])
for x in (17, 23):
    d.box(x, 1, 51, x, 5, 51, log("wood_log")), d.box(x, 1, 52, x, 1, 52, stairs("wood", "north")), d.box(x, 13, 51, x, 13, 51, "wood_fence")
# a reel of film on top
for x in range(15, 26):
    for y in range(13, 22):
        r = math.hypot(x - 20, y - 17)
        if r <= 4.35:
            hole = (abs(x - 20), abs(y - 17)) in ((2, 0), (0, 2), (0, 0))
            d.set(x, y, 51, None if hole else "wood" if r > 3.1 else "light_gray_concrete")
d.box(17, 0, 50, 24, 0, 53, "grass")
for x in (18, 19, 21, 22):
    d.set(x, 1, 52, "wood_leaves[persistent=true]")

# ---------------------------------------------------------------- fences that fade into the fields

for x in range(26, 42):                                                # boards against those who will not pay, with a hole
    tall = 3 if x < 38 else 2
    if x not in (33, 34):
        d.box(x, 1, 52, x, tall, 52, "wood" if x % 5 else log("wood_log"))
    else:
        d.set(x, 3, 52, "wood")
for z in range(12, 42):
    if z % 13 not in (4, 5, 6):
        d.set(1, 1, z, "wood_fence")
    if (z + 5) % 14 not in (2, 3, 4, 5):
        d.set(54, 1, z, "wood_fence")
d.tree(4, 1, 7, 5, 2.4), d.tree(51, 1, 11, 6, 2.6), d.tree(50, 1, 50, 5, 2.4), d.tree(4, 1, 52, 4, 2.2)
for x in range(S):
    for z in range(S):
        if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and d.random.random() < 0.3:
            d.set(x, 1, z, "short_grass")
d.save()
