from tall_homes_kit import *

# A house like a horn, bent over the street. The stair to its door was made for long legs, and later worn down on one side by short ones
S = 15
d = Design("third_horn", "Horn house", type="home_third", size=S, world="end")
# The line it follows: x, y, z and radius
SPINE = [(7.4, -4, 5.6, 5.0), (7.2, 0, 5.7, 4.8), (6.3, 8, 5.9, 4.2), (5.3, 16, 6.2, 3.5), (5.3, 22, 6.6, 2.9), (6.6, 27, 7.0, 2.3), (9.0, 30.6, 7.4, 1.7), (11.6, 30.4, 7.8, 1.1), (12.6, 27.6, 8, .5), (12.7, 26, 8, .3)]
FLOORS = (0, 8, 16, 23)


def along(i, t):
    a, b, c, e = (SPINE[j] for j in (i - 1, i, i + 1, i + 2))
    return [.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, e)]


BODY = {y: set() for y in range(35)}
for i in range(1, len(SPINE) - 2):
    for n in range(24):
        cx, cy, cz, r = along(i, n / 24)
        for y in range(max(0, math.floor(cy - r)), min(34, math.ceil(cy + r)) + 1):
            if abs(y - cy) <= r:
                BODY[y] |= {(x, z) for x, z in disc(cx, cz, math.sqrt(r * r - (y - cy) ** 2)) if 1 <= x <= 13} | ({(round(cx), round(cz))} if abs(y - cy) < .6 else set())
BODY = {y: cells for y, cells in BODY.items() if cells}
for x, z in rect(0, 0, 14, 14):
    d.set(x, 0, z, "grass")
shell(d, BODY, "wall", FLOORS)
for y in range(3, 26, 5):                                   # it grew in rings
    for x, z in rim(BODY[y]):
        d.set(x, y, z, "accent")
TIP = {(x, y, z) for y, cells in BODY.items() for x, z in cells if y >= 24 + (x * 3 + z * 5) % 5 or x >= 10 and y > 20}
for at in TIP:
    if d.get(*at) == "wall":
        d.set(*at, "roof")
soften(d, BODY, above="trim", below="trim", keep=lambda x, y, z: y < 26)
soften(d, BODY, above="roof", below="roof")

# ---- The stair outside. Its steps are two high, and two hundred years of shorter legs have made others along the edge
d.clear(4, 1, 11, 7, 12, 13)
for x in range(4, 14):
    tall = 2 * ((15 - x) // 2) if x > 5 else 8
    for z in (11, 12, 13):
        for y in range(1, tall + 1):
            if x > 7 or y > 6:
                d.set(x, y, z, "trim" if y == tall else "foundation" if y == 1 else "wall")
        for y in range(tall + 1, tall + 6):
            if d.get(x, y, z) is not None:
                d.clear(x, y, z, x, y, z)
    if x > 5:
        worn = 14 - x
        d.clear(x, worn + 1, 13, x, 9, 13)
        d.box(x, max(1, worn - 1), 13, x, worn, 13, "cobbles")
        d.set(x, worn, 13, stairs("trim", "west"))
        if x > 7:
            d.box(x, 1, 13, x, max(1, worn - 1), 13, "cobbles") if worn > 1 else None
for z in (11, 13):                                          # an arch carries the landing
    d.box(4, 1, z, 4, 6, z, "trim_wall")
    d.set(5, 6, z, stairs("trim", "west", top=True))
    d.set(7, 6, z, stairs("trim", "east", top=True))
d.set(4, 6, 12, slab("trim", top=True))
for z in (11, 12, 13):
    d.set(4, 9, z, "trim_wall")
d.set(5, 9, 13, "trim_wall")
d.set(4, 10, 13, rod())
d.set(4, 10, 11, "carved_pumpkin[facing=south]")

# ---- The tall door above, and the small one in the shade below
for x in (5, 7):
    d.box(x, 9, 10, x, 13, 10, "trim")
d.box(6, 13, 10, 6, 14, 10, "trim")
d.set(5, 14, 10, stairs("trim", "east"))
d.set(7, 14, 10, stairs("trim", "west"))
d.clear(6, 9, 9, 6, 12, 10)
d.set(6, 13, 9, "lamp")
d.set(6, 8, 10, "trim")
d.clear(6, 1, 10, 6, 2, 10)
d.door(6, 1, 10, "north")
d.set(6, 3, 10, "lamp")
for x, z in rect(4, 11, 7, 14) | rect(8, 14, 14, 14) | {(14, 13)}:
    d.set(x, 0, z, "paving")

# ---- Stairs inside. They must not break the wall
def climb(path, y):
    kept = {(x, h, z): d.get(x, h, z) for h, cells in BODY.items() for x, z in rim(cells)}
    wind(d, path, y)
    for at, block in kept.items():
        if d.get(*at) is None and block and at not in ((6, 9, 9), (6, 10, 9), (6, 11, 9), (6, 12, 9)):
            d.set(*at, block)


climb([(4, 8), (4, 7), (4, 6), (4, 5), (4, 4), (5, 4), (6, 4), (7, 4), (8, 4)], 1)
climb([(8, 7), (8, 6), (8, 5), (7, 5), (6, 5), (5, 5), (4, 5), (4, 6), (4, 7), (4, 8)], 9)
for y in range(17, 24):
    d.set(6, y, 8, "ladder[facing=north]")

# ---- Slits of dark glass between the rings
for low, high in ((5, 6), (14, 16), (20, 21), (25, 26)):
    for x, z in ((None, "x-"), (None, "x+"), (None, "z-"), (None, "z+")):
        cells = rim(BODY[low]) & rim(BODY[high])
        line = 6 if z[0] == "x" else (6 if low < 10 else 5)
        row = [at for at in cells if at[1 if z[0] == "x" else 0] == line]
        if row:
            a, b = (min if z[1] == "-" else max)(row, key=lambda at: at[0 if z[0] == "x" else 1])
            for y in range(low, high + 1):
                if d.get(a, y, b) in ("wall", "accent"):
                    d.set(a, y, b, "tinted_glass")

# ---- Below, behind the small door, everything has our size. It was dusted every day
d.set(10, 1, 6, slab("wood", top=True))
d.set(10, 1, 7, slab("wood", top=True))
d.set(10, 2, 6, "white_carpet")
d.set(10, 2, 7, "magenta_carpet")
d.set(8, 1, 8, "wood_fence")
d.set(8, 2, 8, "wood_pressure_plate")
d.set(9, 1, 8, "wood_stairs[facing=east]")
d.set(7, 1, 8, "wood_stairs[facing=west]")
d.set(10, 1, 5, "barrel[facing=up]")
d.set(10, 2, 5, "potted_dead_bush")
d.loot(7, 1, 3, "home", "south")
d.set(8, 1, 3, "white_shulker_box[facing=up]")
for x, z in rect(6, 5, 8, 7):
    d.set(x, 1, z, "magenta_carpet" if (x + z) % 2 else "purple_carpet")
d.set(7, 8, 6, "lamp")

# ---- Behind the tall one, their own rooms
high_table(d, [(5, 6), (6, 6), (7, 6)], 9, [(5, 6), (7, 6)])
d.set(6, 12, 6, "potted_dead_bush")
high_seat(d, 5, 9, 8, "east", "purple_carpet")
d.set(6, 16, 7, "lamp")
narrow_bed(d, 7, 17, 5, "south", "black", "magenta")
d.set(5, 17, 8, "black_shulker_box[facing=up]")
d.set(5, 18, 8, "purple_shulker_box[facing=up]")
d.set(5, 23, 6, "lamp")
d.loot(7, 24, 7, "home", "west")
d.set(7, 24, 6, "dirt")                                     # brought along from very far
d.set(7, 25, 6, "poppy")
high_seat(d, 5, 24, 7, "south", "magenta_carpet")
finish(d, hall=(6, 9, 8), guest=(7, 1, 6), bed=(6, 17, 7), top=(6, 24, 7))
