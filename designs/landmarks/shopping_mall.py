"""A shopping mall: three glass-roofed streets that meet under a dome, with a hot-air balloon hanging in it.

  Ground   supermarket | bakery, flowers, pharmacy | department store
           bookshop, music, café | the entrance hall | shoes, clothes, hairdresser
  First    toys, sports | sweets, pets, jeweller | department store
           books, electronics, photographer | spectacles, travel, model railways, furniture
  Second   cinema | food court and terrace
           bowling and arcade | the manager, security, play barn
  Roof     minigolf | machines | the car park, up the spiral ramp, where somebody stayed on

  The atrium is a cross of streets sixteen blocks wide (galleries of four, a gap of eight) round a rotunda.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, mirrored, opposite, slab, stairs, turned

d = Design("shopping_mall", "Shopping mall")
rnd = d.random

WHITE, TILE, GREY, DARK, BLACK = "white_concrete", "smooth_quartz", "light_gray_concrete", "gray_concrete", "black_concrete"
LAMP, BARS = "redstone_lamp", "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
GLASS, PANE = "glass", "glass_pane"
CX, CZ = 43.5, 37.5                                                 # The middle of the rotunda
L0, L1, L2, ROOF = 0, 6, 12, 18
LEVELS = (L0, L1, L2)
X1, X2, Z1, Z2 = 5, 82, 8, 66                                       # Outer walls
HELIX = (77.5, 69.5)


# ------------------------------------------------------------------------------------------------ Tools

def far(x, z):
    return math.hypot(x - CX, z - CZ)


def coil(x, z):
    return math.hypot(x - HELIX[0], z - HELIX[1])


def atrium(x, z):
    """Whether this column belongs to the streets under glass."""
    return 30 <= z <= 45 and 6 <= x <= 81 or 36 <= x <= 51 and 46 <= z <= 66 or far(x, z) <= 14.2


def gap(x, z, level):
    """Whether the floor of the first or second storey is open here."""
    if far(x, z) <= 9.5:
        return True
    if far(x, z) <= 14.2:
        return False
    if 34 <= z <= 41:
        west = 14 if level == L2 else 10
        return west <= x <= 29 or 58 <= x <= 77
    return 40 <= x <= 47 and 52 <= z <= 61


AROUND = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
ATRIUM = {(x, z) for x in range(88) for z in range(88) if atrium(x, z)}
SHELL = {(x + a, z + b) for x, z in ATRIUM for a, b in AROUND} - ATRIUM   # The walls round it, where the shopfronts are
SHELL = {(x, z) for x, z in SHELL if X1 <= x <= X2 and z <= 67}


def face(side, plane):
    """A pen for one façade: put(along, layer, out, block), where out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def free(x, z):
    """Whether a shop, and not the atrium or its walls, may use this column."""
    return (x, z) not in ATRIUM and (x, z) not in SHELL and coil(x, z) > 9.6


def fill(x1, z1, x2, z2, y1, y2, block):
    """A box that keeps out of the atrium and the ramp."""
    d.box(x1, y1, z1, x2, y2, z2, lambda x, y, z: (block(x, y, z) if callable(block) else block) if free(x, z) else None)


def check(one, two):
    return lambda x, y, z: one if (x + z) % 2 else two


def room(x1, z1, x2, z2, level, floor, ceiling=WHITE, lamps=(3, 3), high=5):
    """Floor and hung ceiling of a shop, with lamps set into it."""
    fill(x1, z1, x2, z2, level, level, floor)
    if ceiling:
        mx, mz = (x1 + x2) // 2, (z1 + z2) // 2
        fill(x1, z1, x2, z2, level + high, level + high,
             lambda x, y, z: LAMP if lamps and (x - mx) % lamps[0] == 0 and (z - mz) % lamps[1] == 0 and x1 < x < x2 and z1 < z < z2 else ceiling)


def partition(x1, z1, x2, z2, level, block=WHITE, high=5):
    d.box(x1, level + 1, z1, x2, level + high, z2, lambda x, y, z: block if (x, z) not in ATRIUM and coil(x, z) > 9.6 else None)


def hole(x1, z1, x2, z2, level, high=2):
    d.clear(x1, level + 1, z1, x2, level + high, z2)


def doorway(x, z, level, facing, wide=1, open=False, material="wood"):
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    for i in range(wide):
        left = (i == 0) == (facing in ("north", "east"))
        d.door(x + dx * i, level + 1, z + dz * i, facing, material, "left" if left or wide == 1 else "right", open)


# ---- Pictures made of blocks

INK = {"W": WHITE, "K": BLACK, "R": "red_concrete", "O": "orange_concrete", "Y": "yellow_concrete", "G": "green_concrete", "L": "lime_concrete", "B": "blue_concrete",
       "C": "light_blue_concrete", "P": "pink_concrete", "M": "magenta_concrete", "V": "purple_concrete", "N": "brown_concrete", "S": GREY, "D": DARK, "T": "cyan_concrete",
       "A": "yellow_concrete_powder", "E": "orange_terracotta", "F": "white_terracotta", "g": "glass"}
ICONS = {
    "cart": ("S....", "SSSSS", ".S.S."), "bread": (".OOO.", "OYOYO", "OOOOO"), "flower": ("P.P.P", ".PYP.", "P.P.P"), "cross": ("GWG", "WWW", "GWG"),
    "book": ("WW.WW", "WWNWW", ".WNW."), "note": (".KKK", ".K.K", "KK.K"), "cup": ("WWWW.", "WWWWW", ".WW.."), "shoe": ("NN...", "NNNN.", "WWWWW"),
    "dress": ("M.M", ".M.", "MMM"), "scissors": ("S.S", ".S.", "R.R"), "bear": ("N...N", "NKNKN", ".NWN."), "ball": (".WK.", "KWWK", ".KW."), "sweet": ("P.RRR.P", ".PRWRP.", "P.RRR.P"),
    "paw": ("N.N.N", ".NNN.", ".NNN."), "gem": ("CWCWC", ".CCC.", "..C.."), "screen": ("KKKKK", "KCCCK", "KKKKK"), "camera": (".KK..", "KKWKK", "KWCWK"),
    "glasses": ("KKK.KKK", "KCKKKCK", "KKK.KKK"), "globe": (".CGC.", "GCCGC", ".GCG."), "train": ("K.RRR", "RRRKR", "K.K.K"), "sofa": ("R...R", "RRRRR", "R...R"),
    "film": ("KWKWKWK", "WKWKWKW", "KKKKKKK"), "pins": ("W.W.W", "R.R.R", "W.W.W"), "ghost": (".TTT.", "TKTKT", "T.T.T"), "smile": ("Y.Y", "...", "YYY"), "bag": (".R.R.", "RRRRR", "RRRRR"),
}


def picture(side, plane, middle, bottom, rows, out=1):
    """Rows of letters, the top row first, on a façade; read from left to right by someone who looks at it."""
    put = face(side, plane)
    wide = len(rows[0])
    flip = side in ("north", "east")
    first = math.ceil(middle - (wide - 1) / 2) if not flip else math.floor(middle + (wide - 1) / 2)
    for i, row in enumerate(rows):
        for j, dot in enumerate(row):
            if dot in INK:
                put(first - j if flip else first + j, bottom + len(rows) - 1 - i, out, INK[dot])


def shopfront(side, plane, a1, a2, level, colour, doors, icon=None, at=None, base=None, open=True, wide=2):
    """A front from a1 to a2: glass on a low riser, a fascia in the shop's colour, doors two wide, a sign over them."""
    put = face(side, plane)
    for a in range(a1, a2 + 1):
        for y in range(1, 6):
            put(a, level + y, 0, (base or GLASS) if y == 1 else GLASS if y < 5 else colour)
    for door in doors:
        for a in range(door, door + wide):
            for y in (1, 2, 3):
                put(a, level + y, 0, "air")
            put(a, level + 4, 0, colour)
    if icon:
        picture(side, plane, at if at is not None else doors[0] + (wide - 1) / 2, level + 3, ICONS[icon] if isinstance(icon, str) else icon)


def pilaster(side, plane, at, level, block="trim"):
    put = face(side, plane)
    for y in range(1, 6):
        put(at, level + y, 0, block)


# ---- Furniture

def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def bench(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def table(x, y, z, top=None):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top or "wood_pressure_plate")


def desk(x1, z1, x2, z2, y, facing="south", material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def screen(x, y, z, facing, glass="black"):
    d.set(x, y, z, glass + "_stained_glass_pane" + ("[east=true,north=false,south=false,west=true]" if facing in ("north", "south") else "[east=false,north=true,south=true,west=false]"))


def shelves(x1, z1, x2, z2, y, height, blocks):
    d.box(x1, y, z1, x2, y + height - 1, z2, lambda x, h, z: blocks[(x * 7 + h * 5 + z * 3 + x * z) % len(blocks)])


def basin(x, y, z, facing):
    d.set(x, y, z, "water_cauldron[level=2]")
    d.set(x, y + 1, z, f"tripwire_hook[attached=false,facing={facing}]")


def toilet(x, y, z, facing):
    d.set(x, y, z, stairs("quartz", opposite(facing)))


def till(x, y, z, facing):
    """A cash register on its counter block."""
    d.set(x, y, z, TILE)
    d.set(x, y + 1, z, f"lectern[facing={facing}]")


def plant(x, y, z, green="flowering_azalea", pot="trim"):
    d.set(x, y, z, pot)
    d.set(x, y + 1, z, green)


def flag(x, y, z, facing, colour):
    d.set(x, y, z, f"{colour}_wall_banner[facing={facing}]")


def lying(x, y, z, facing, open=False, wood="wood"):
    """A flat shelf or tray against a wall."""
    d.set(x, y, z, f"{wood}_trapdoor[facing={facing},half=top,open=false]")


CANDLES = ["red", "yellow", "lime", "light_blue", "magenta", "orange", "white", "cyan", "purple", "pink"]


def bits(x, y, z, colours=None, n=0):
    """Small things on a shelf: candles pass for bottles, jars and toys."""
    colours = colours or CANDLES
    d.set(x, y, z, f"{colours[(x * 5 + z * 3 + y + n) % len(colours)]}_candle[candles={1 + (x * 7 + z * 11 + y) % 4},lit=false]")


# ---- Cars

def vehicle(kind, colour):
    """A car whose nose points south, as a part to paste: three wide, five to seven long."""
    part = {}
    c, st, sl = colour + "_concrete", lambda f, top=False: stairs(colour + "_concrete", f, top), lambda top=False: slab(colour + "_concrete", top)
    dark, tyre = "black_stained_glass", "black_concrete"

    def put(x, y, z, block):
        part[x, y, z] = block
    long = {"saloon": 6, "small": 5, "pickup": 6, "van": 6, "camper": 7}[kind]
    last = long - 1
    for z in range(long):
        for x in range(3):
            put(x, 0, z, tyre if z in (1, last - 1) and x != 1 else c)
    for x in range(3):
        put(x, 0, last, st("north") if kind != "van" and kind != "camper" else c)
    put(0, 0, last, "smooth_quartz_stairs[facing=north,half=bottom]" if kind not in ("van", "camper") else TILE)
    put(2, 0, last, "smooth_quartz_stairs[facing=north,half=bottom]" if kind not in ("van", "camper") else TILE)
    put(0, 0, 0, "red_concrete" if colour != "red" else "black_concrete")
    put(2, 0, 0, "red_concrete" if colour != "red" else "black_concrete")
    if kind == "saloon":
        for x in range(3):
            put(x, 1, 0, sl())
            put(x, 1, 1, st("south"))
            put(x, 1, 4, "polished_blackstone_slab[type=bottom]" if x == 1 else sl())
            put(x, 1, 3, dark)
            put(x, 2, 2, sl())
            put(x, 2, 3, sl())
        put(0, 1, 2, dark)
        put(2, 1, 2, dark)
        put(1, 1, 2, "red_wool_stairs[facing=north,half=bottom]")
    elif kind == "small":
        for x in range(3):
            put(x, 1, 0, st("south"))
            put(x, 1, 2, dark)
            put(x, 1, 3, sl())
            put(x, 2, 1, sl())
            put(x, 2, 2, sl())
        put(0, 1, 1, dark)
        put(2, 1, 1, dark)
        put(1, 1, 1, "gray_wool_stairs[facing=north,half=bottom]")
    elif kind == "pickup":
        for x in range(3):
            put(x, 1, 3, dark)
            put(x, 2, 3, sl())
            put(x, 1, 4, sl())
            put(x, 1, 2, c)
        for z in (0, 1):
            put(0, 1, z, f"iron_trapdoor[facing=east,half=bottom,open=true]")
            put(2, 1, z, f"iron_trapdoor[facing=west,half=bottom,open=true]")
        put(1, 1, 0, "barrel[facing=up]")
        put(1, 1, 1, "hay_block[axis=x]")
    else:
        for z in range(long):
            for x in range(3):
                if x == 1 and 0 < z < last - 1:
                    continue
                put(x, 1, z, dark if z == last - 1 and x != 1 or z == last else c)
                put(x, 2, z, c if z < last else st("north"))
        for z in range(long - 1):
            for x in range(3):
                put(x, 3, z, sl() if z else st("south"))
        for x in range(3):
            put(x, 2, last - 1, dark if x != 1 else "air")
            put(x, 1, last, dark)
        if kind == "camper":
            for z in range(1, last - 1):
                for x in (0, 2):
                    put(x, 1, z, WHITE)
                    put(x, 2, z, dark if z in (2, 4) else WHITE)
                for x in range(3):
                    put(x, 3, z, "white_concrete_slab[type=bottom]")
            put(0, 1, 3, "air")
            put(0, 2, 3, "air")
            put(1, 1, 1, "light_blue_wool")
            put(1, 1, 2, "light_blue_wool")
    return {at: block for at, block in part.items() if block != "air"}


def car(x, z, facing="south", colour="white", kind="saloon", y=1):
    """Its lowest corner at x, z."""
    d.paste(vehicle(kind, colour), x, y, z, (ORDER.index(facing) + 2) % 4)


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 87, 0, 87, "paving")

# ------------------------------------------------------------------------------------------------ Masses

d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
for level in LEVELS:
    top = {L0: 6, L1: 12, L2: 18}[level]
    d.walls(X1, level + 1, Z1, X2, top, Z2, "wall")
    d.box(X1 + 1, level, Z1 + 1, X2 - 1, level, Z2 - 1, "floor" if level else "foundation")
d.box(X1 + 1, ROOF, Z1 + 1, X2 - 1, ROOF, Z2 - 1, "flat_roof")

# The arcade along the front: the shops stand back four blocks under the storeys above
d.clear(X1, 1, 62, X2, 5, Z2)
d.box(X1, 0, 62, X2, 0, Z2, "paving_2")
d.box(X1, 1, 62, X2, 5, 62, "wall")
# The loading bay at the back does the same
d.clear(39, 1, Z1, 56, 5, 11)
d.box(39, 1, 12, 56, 5, 12, "wall")
d.box(39, 1, Z1, 39, 5, 12, "wall")
d.box(56, 1, Z1, 56, 5, 12, "wall")

# ---- The atrium, cut out of all that

for x, z in ATRIUM:
    d.clear(x, 1, z, x, 40, z)
    ring = far(x, z)
    if ring <= 14.2:
        spoke = math.degrees(math.atan2(z - CZ, x - CX)) % 45
        star = 14.2 * (0.52 + 0.44 * abs(spoke - 22.5) / 22.5)
        block = "trim" if ring > 13.3 else "cyan_concrete" if ring > 12.4 else TILE if ring > star else "cyan_terracotta" if spoke < 22.5 else "paving_2"
    else:
        along, across = (x if x < 44 else 87 - x, z - 30) if 30 <= z <= 45 else (z, x - 36)
        block = "trim" if across in (3, 12) else TILE if across < 3 or across > 12 else "cyan_concrete" if along % 6 == 0 else "paving" if abs(across - 7.5) + abs(along % 6 - 3) > 3 else "paving_2"
    d.set(x, 0, z, block)
    for level in (L1, L2):
        if not gap(x, z, level):
            lip = any((x + a, z + b) in ATRIUM and gap(x + a, z + b, level) for a, b in AROUND)
            d.set(x, level, z, "trim" if lip else LAMP if x % 6 == 4 and z % 6 == 1 else TILE if (x + z) % 6 else GREY)
for x, z in SHELL:
    d.box(x, 1, z, x, 19, z, "accent")
    d.set(x, 0, z, "foundation")

# Balustrades: glass between stone posts
for level in (L1, L2):
    for x, z in ATRIUM:
        if not gap(x, z, level) and any((x + a, z + b) in ATRIUM and gap(x + a, z + b, level) for a, b in SIDES.values()):
            post = (x % 6 == 1 if z in (33, 42) else z % 5 == 2 if x in (39, 48) else False) if far(x, z) > 14.2 else abs(math.degrees(math.atan2(z - CZ, x - CX)) % 30 - 15) < 2.6
            d.set(x, level + 1, z, "trim_wall" if post else PANE)

# ---- Glass vaults over the streets

RISE = {0: 8, 1: 8, 2: 8, 3: 7, 4: 7, 5: 6, 6: 5, 7: 3}


def vault(a, off, along_x):
    """One slice of a vault, `off` blocks from the middle line."""
    h = RISE[off]
    lower = RISE.get(off + 1, 0)
    rib = (a - 6) % 5 == 0 if along_x else (a - 56) % 5 == 0
    for side in (-1, 1):
        c = (37 - off if side < 0 else 38 + off) if along_x else (43 - off if side < 0 else 44 + off)
        x, z = (a, c) if along_x else (c, a)
        if far(x, z) <= 14.8:
            continue
        for y in range(min(lower + 1, h), h + 1):
            d.set(x, 18 + y, z, "trim" if rib else log("wood_beam", "x" if along_x else "z") if off == 0 and False else GLASS)
        if off == 7:
            d.box(x, 19, z, x, 20, z, None)
        if rib and off in (7, 6, 5, 4):                             # Ribs swell towards the wall
            d.set(x, 18 + lower, z, "trim") if lower else None


for x in range(X1, X2 + 1):
    for off in range(8):
        vault(x, off, True)
for z in range(50, 68):
    for off in range(8):
        vault(z, off, False)
for x, z in SHELL:                                                  # The walls carry on above the roof as a kerb
    if far(x, z) > 15.3:
        d.box(x, 19, z, x, 20, z, "accent")
        d.set(x, 21, z, slab("trim"))

# ---- The drum and the dome

DOME = 22
for x in range(27, 61):
    for z in range(21, 55):
        r = far(x, z)
        if r <= 15.2:
            if r > 14.2:
                under = (30 <= z <= 45 and 18 + RISE[int(abs(z - CZ))] or 36 <= x <= 51 and z > 45 and 18 + RISE[int(abs(x - CX))] or 0)
                spoke = math.degrees(math.atan2(z - CZ, x - CX)) % 15
                for y in range(19, DOME + 1):
                    d.set(x, y, z, None if y < under else "trim" if y == DOME else "accent" if y == 19 or spoke < 4.5 else GLASS)
                if under:
                    for y in range(19, min(under, DOME)):
                        d.clear(x, y, z, x, y, z)
        elif r <= 16.1 and r > 15.2 and d.get(x, DOME, z) is None:
            d.set(x, DOME, z, stairs("trim", "south" if abs(z - CZ) > abs(x - CX) and z < CZ else "north" if abs(z - CZ) > abs(x - CX) else "east" if x < CX else "west", top=True))


def dome(r):
    return 11.5 * math.sqrt(max(0, 1 - (r / 14.9) ** 2))


for x in range(28, 60):
    for z in range(22, 54):
        r = far(x, z)
        if r <= 14.8:
            high = round(dome(r))
            low = round(dome(min(14.89, r + 1)))
            angle = math.atan2(z - CZ, x - CX)
            rib = min(abs(r * math.sin(angle - k * math.pi / 6)) for k in range(12)) < 0.52 and r > 3
            hoop = False
            for y in range(min(low + 1, high), high + 1):
                if y >= 1 or high < 1:
                    d.set(x, DOME + max(y, 1), z, "trim" if rib or hoop or r < 3 else GLASS)
for y, r in ((33, 3.2), (34, 2.6)):
    d.cylinder(CX, y, CZ, r, y, "trim")
d.cylinder(CX, 35, CZ, 2.3, 37, GLASS, inner=1.5)
for x in (42, 45):
    for z in (36, 39):
        d.box(x, 35, z, x, 37, z, "trim")
d.cylinder(CX, 38, CZ, 3.2, 38, "trim")
d.cylinder(CX, 39, CZ, 2.3, 39, "roof")
d.cylinder(CX, 40, CZ, 1.2, 40, "roof")
d.box(43, 41, 37, 44, 41, 38, slab("roof"))
d.box(43, 42, 37, 43, 45, 37, "lightning_rod[facing=up]")
d.set(43, 41, 37, "roof")



def sheltered(x, y, z):
    """Whether this place lies under the dome or a vault."""
    r = far(x, z)
    if r <= 14.2:
        return y < DOME + dome(r) - 0.4
    if 30 <= z <= 45:
        return y < 18 + RISE[int(abs(z - CZ))]
    return 36 <= x <= 51 and 45 < z < 67 and y < 18 + RISE[int(abs(x - CX))]


for x in range(26, 62):                                             # Glaze every chink where they meet
    for z in range(20, 56):
        for y in range(20, 36):
            if far(x, z) > 12 and not sheltered(x, y, z) and d.get(x, y, z) is None:
                if any(sheltered(x + a, y + b, z + c) and d.get(x + a, y + b, z + c) is None for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0))):
                    d.set(x, y, z, GLASS)

# ------------------------------------------------------------------------------------------------ Outside: the three portals

def portal(side, plane, middle, deep=1):
    """The end of a glass street: a fan of glass in a stone arch, with the way in at its foot."""
    put = face(side, plane)
    for i in range(-10, 10):
        a = int(middle + 0.5 + i)
        off = i if i >= 0 else -i - 1                               # 0 beside the middle, 7 at the glass's edge
        inner = 18 + RISE[off] if off <= 7 else 0
        outer = 18 + math.floor(math.sqrt(max(0, 10.4 ** 2 - (off + 0.5) ** 2)) + 0.3)
        for y in range(1, outer + 1):
            if y <= inner:
                bar = off == 2 or off == 5 or y in (6, 12, 18)
                put(a, y, 0, ("trim" if y in (6, 12, 18) else "accent") if bar else GLASS)
            else:
                put(a, y, 0, "accent")
                for out in range(1, deep + 1):
                    put(a, y, out, "foundation" if y == 1 else "trim" if off == 8 or off < 8 and y == inner + 1 else "accent")
        put(a, outer + 1, deep, slab("trim"))
        put(a, outer + 1, 0, slab("trim"))
    for a in range(int(middle - 2.5), int(middle + 2.5) + 1):       # Six blocks of doors
        for y in (1, 2, 3):
            put(a, y, 0, "air")
    low, high = ends(side)
    first = int(middle - 2.5)
    for i, a in enumerate(range(first, first + 6)):
        put(a, 4, 0, GLASS)
        if i not in (1, 4):
            left = (i in (0, 3)) == (side in ("south", "west"))
            for up, half in ((1, "lower"), (2, "upper")):
                put(a, up, 0, f"wood_door[facing={opposite(side)},half={half},hinge={'left' if left else 'right'},open={'true' if i in (2, 3) else 'false'}]")
        else:
            put(a, 1, 0, GLASS)
            put(a, 2, 0, GLASS)
        put(a, 3, 0, GLASS)


portal("west", X1, CZ)
portal("east", X2, CZ)
portal("south", 67, CX, 2)

BAG = ("..WWW..", ".W...W.", ".W...W.", "RRRRRRR", "RWRRRWR", "RWRRRWR", "RRWWWRR", "RRRRRRR")
picture("south", 67, CX, 19, BAG)


def canopy(x1, z1, x2, z2, y):
    d.box(x1, y, z1, x2, y, z2, lambda x, y, z: "trim" if x in (x1, x2) or z in (z1, z2) else "wood")


canopy(38, 68, 49, 71, 5)
for x in (38, 49):
    d.box(x, 1, 71, x, 4, 71, "trim_wall")
    d.set(x, 1, 71, "foundation")
for x in (41, 46):
    d.set(x, 5, 70, LAMP)
canopy(1, 33, 4, 42, 5)
canopy(83, 33, 86, 42, 5)
for x in (1, 86):
    for z in (33, 42):
        d.box(x, 1, z, x, 4, z, "trim_wall")
        d.set(x, 1, z, "foundation")
    for z in (35, 40):
        d.set(3 if x == 1 else 84, 5, z, LAMP)


# ---- Façades in general

def bay(side, plane, a1, a2, y1, y2, sill=True, mullion=None, glass=GLASS, arch=True):
    """A shop window or a tall upper window between a1 and a2, sills and heads standing out."""
    put = face(side, plane)
    low, high = ends(side)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, glass)
        if sill:
            put(a, y1 - 1, 1, slab("trim", top=True))
    if arch:
        put(a1, y2, 0, stairs("trim", low, top=True))
        put(a2, y2, 0, stairs("trim", high, top=True))
        for a in range(a1, a2 + 1):
            put(a, y2 + 1, 0, "trim")
    if mullion:
        for y in range(y1, y2 + 1):
            put(mullion, y, 0, "accent")


def pier(side, plane, at, y1, y2, block="accent"):
    put = face(side, plane)
    for y in range(y1, y2 + 1):
        put(at, y, 1, block)
    put(at, y1, 1, "foundation" if y1 == 1 else "trim")


def course(side, plane, first, last, y, block):
    dx, dz = SIDES[side]
    for a in range(first, last + 1):
        at = (plane + dx, y, a) if dx else (a, y, plane + dz)
        if d.get(*at) is None and all(0 <= c <= 87 for c in at):
            d.set(*at, block)


def crown(side, plane, first, last, y):
    """Cornice, and the parapet above it."""
    course(side, plane, first, last, y, stairs("trim", opposite(side), top=True))
    put = face(side, plane)
    for a in range(first, last + 1):
        put(a, y + 1, 0, "wall")
        put(a, y + 2, 0, slab("trim"))


def awning(side, plane, a1, a2, y, one="red", two="white"):
    put = face(side, plane)
    for a in range(a1, a2 + 1):
        put(a, y, 1, stairs(f"{one if a % 2 else two}_wool", opposite(side)))
        put(a, y - 1, 2, slab(f"{one if a % 2 else two}_wool", top=True)) if side != "south" else None


# West: supermarket below, toys and cinema above | the portal | the bookshop
for z in (8, 13, 18, 23, 28):
    pier("west", X1, z, 1, 28)
for z, one in ((8, "green"), (13, "green"), (18, "green"), (23, "green")):
    bay("west", X1, z + 1, z + 4, 2, 4, arch=False)
    awning("west", X1, z + 1, z + 4, 5, one)
    bay("west", X1, z + 1, z + 4, 8, 10)
for z in (47, 52, 57):
    pier("west", X1, z, 1, 18)
for z in (52,):
    bay("west", X1, z + 1, z + 4, 2, 4, arch=False)
    awning("west", X1, z + 1, z + 4, 5, "blue")
    bay("west", X1, z + 1, z + 4, 8, 10)
    bay("west", X1, z + 1, z + 4, 14, 16)
for y in (3, 9, 15):                                                # Slots that light the staircase
    d.box(X1, y - (1 if y == 3 else 0), 49, X1, y + 2, 50, GLASS)
    d.box(X1, y + 3, 49, X1, y + 3, 50, "trim")
for y, top in ((6, 28), (12, 28)):
    course("west", X1, 8, 28, y, slab("trim", top=True))
    course("west", X1, 47, 58, y, slab("trim", top=True))
crown("west", X1, 47, 58, ROOF)

# East: the department store | the portal | stairs, and the ramp
for z in (8, 13, 18, 23, 28):
    pier("east", X2, z, 1, 12)
for z in (8, 13, 18, 23):
    bay("east", X2, z + 1, z + 4, 2, 4, arch=False)
    awning("east", X2, z + 1, z + 4, 5, "purple")
    bay("east", X2, z + 1, z + 4, 8, 10)
for z in (47, 52, 57):
    pier("east", X2, z, 1, 18)
for y in (3, 9, 15):
    d.box(X2, y - (1 if y == 3 else 0), 49, X2, y + 2, 50, GLASS)
    d.box(X2, y + 3, 49, X2, y + 3, 50, "trim")
for z in (53,):
    bay("east", X2, z + 1, z + 3, 8, 10)
    bay("east", X2, z + 1, z + 3, 14, 16)
for y in (6, 12):
    course("east", X2, 8, 28, y, slab("trim", top=True))
    course("east", X2, 47, 60, y, slab("trim", top=True))
crown("east", X2, 47, 60, ROOF)

# South: the arcade, and two storeys of windows over it
def arcade(columns):
    for a, b in zip(columns, columns[1:]):
        d.box(a + 1, 5, Z2, b - 1, 5, Z2, "wall")
        d.set(a + 1, 4, Z2, stairs("trim", "west", top=True))
        d.set(b - 1, 4, Z2, stairs("trim", "east", top=True))
        d.box(a + 1, 5, Z2, a + 1, 5, Z2, "wall")
        bay("south", Z2, a + 1, b - 1, 8, 10)
        bay("south", Z2, a + 1, b - 1, 14, 16)
        d.box(a + 1, 7, 67, b - 1, 7, 67, slab("trim", top=True))
        for x in range(a + 1, b):                                   # Ceiling of the arcade
            d.set(x, 5, 64, LAMP if x == (a + b) // 2 else "wood")
        d.box(a + 1, 5, 63, b - 1, 5, 63, "wood")
        d.box(a + 1, 5, 65, b - 1, 5, 65, "wood")
    for a in columns:
        d.box(a, 1, Z2, a, 5, Z2, "accent")
        d.box(a, 5, 63, a, 5, 65, log("wood_beam", "z"))
        pier("south", Z2, a, 1, 18)


arcade((14, 19, 24, 29))
arcade((58, 63, 68))
course("south", Z2, 14, 29, 6, slab("trim", top=True))
course("south", Z2, 58, 68, 6, slab("trim", top=True))
course("south", Z2, 14, 29, 12, slab("trim", top=True))
course("south", Z2, 58, 68, 12, slab("trim", top=True))
crown("south", Z2, 14, 29, ROOF)
crown("south", Z2, 58, 68, ROOF)

# North: goods below, plain walls with high windows above
for x in (5, 11, 17, 23, 29, 39, 45, 50, 56, 62, 68, 74, 82):
    pier("north", Z1, x, 7 if 39 <= x <= 56 else 1, 28 if x < 21 else 22 if x < 40 else 12 if x > 70 else 18)
for a, b in ((12, 16), (18, 22), (24, 28), (40, 44), (46, 49), (51, 55), (57, 61), (63, 67), (69, 73), (75, 81)):
    bay("north", Z1, a + 1, b - 1, 9, 10)
for a, b in ((40, 44), (46, 49), (51, 55), (57, 61), (63, 67)):
    bay("north", Z1, a + 1, b - 1, 14, 16)
for y in (6, 12):
    course("north", Z1, 5, 82, y, slab("trim", top=True))
crown("north", Z1, 40, 71, ROOF)

# ---- Two towers beside the great arch

def pyramid(x1, z1, x2, z2, y, material="roof"):
    return d.hip_roof(x1, z1, x2, z2, y, material)


for x in (29, 54):
    d.box(x, 0, 64, x + 4, 0, 69, "foundation")
    d.walls(x, 1, 64, x + 4, 28, 69, lambda a, y, z: "accent" if (a in (x, x + 4) and z in (64, 69)) else "wall")
    d.clear(x + 1, 1, 65, x + 3, 28, 68)
    d.walls(x, 1, 64, x + 4, 1, 69, "foundation")
    for level in (6, 12, 18, 24):
        d.box(x + 1, level, 65, x + 3, level, 68, "floor")
    for y1, y2 in ((3, 5), (8, 11), (14, 17), (20, 22)):
        d.box(x + 2, y1, 69, x + 2, y2, 69, GLASS)
        d.set(x + 2, y2 + 1, 69, "trim")
        d.set(x + 2, y1 - 1, 70, slab("trim", top=True))
    out = x if x == 29 else x + 4
    for y1, y2 in ((14, 17), (20, 22)):
        d.box(out, y1, 67, out, y2, 67, GLASS)
        d.set(out, y2 + 1, 67, "trim")
    for y in (6, 12, 18):
        for a in range(x - 1, x + 6):
            d.set(a, y, 70, slab("trim", top=True))
        for z in range(65, 70):
            d.set(x - 1 if x == 29 else x + 5, y, z, slab("trim", top=True))
    d.walls(x - 1, 24, 63, x + 5, 24, 70, lambda a, y, z: stairs("trim", "south" if z == 63 else "north" if z == 70 else "east" if a == x - 1 else "west", top=True))
    d.clear(x + 1, 25, 64, x + 3, 27, 69)                          # Open lantern
    d.clear(x, 25, 65, x + 4, 27, 68)
    d.walls(x, 25, 64, x + 4, 25, 69, lambda a, y, z: "accent" if a in (x, x + 4) and z in (64, 69) else "trim_wall")
    d.walls(x, 28, 64, x + 4, 28, 69, "trim")
    top = pyramid(x - 1, 63, x + 5, 70, 29)
    d.box(x + 2, top, 66, x + 2, top, 67, "roof")
    d.box(x + 2, top + 1, 66, x + 2, top + 4, 66, "wood_fence")
    for i, colour in enumerate(("red", "white", "red") if x == 29 else ("yellow", "white", "yellow")):
        d.set(x + 3 + i, top + 4, 66, f"{colour}_wool")
        d.set(x + 3 + i, top + 3, 66, f"{colour}_wool") if i < 2 else None

# ---- The round corner of the bookshop

TURRET = (8.5, 63.5)


def cone(cx, cz, r, y, steep=1.0):
    """A round roof; returns its top layer."""
    while r > 0.6:
        for x in range(int(cx - r) - 1, int(cx + r) + 3):
            for z in range(int(cz - r) - 1, int(cz + r) + 3):
                far = math.hypot(x - cx, z - cz)
                if far <= r + 0.1:
                    edge = far > r - 0.95
                    side = ("south" if z < cz else "north") if abs(z - cz) >= abs(x - cx) else ("east" if x < cx else "west")
                    d.set(x, y, z, stairs("roof", side) if edge else "roof" if far > r - 2.2 or r < 2 else None)
        r -= steep
        y += 1
    return y


d.cylinder(*(TURRET[0], 1, TURRET[1]), 5.6, 24, "air")
for y1, y2, block in ((0, 0, "foundation"),):
    d.cylinder(TURRET[0], y1, TURRET[1], 5.6, y2, block)
for x in range(2, 16):
    for z in range(57, 71):
        r = math.hypot(x - TURRET[0], z - TURRET[1])
        if r <= 5.6:
            inside = X1 < x and z < Z2 and (x < 14 and z < 62 or z < 66)
            for y in range(1, 24):
                if r > 4.6 and not (x > 6 and z < 60):
                    column = abs(abs(x - 8.5) - abs(z - 63.5)) < 1.1 or y in (1, 6, 7, 12, 13, 18, 19)
                    d.set(x, y, z, "foundation" if y == 1 else "trim" if y in (6, 12, 18, 23) else "accent" if column or y in (7, 13, 19) else GLASS)
            if r <= 4.6:
                for level in (6, 12, 18):
                    d.set(x, level, z, "floor")
        elif r <= 6.5 and (z > 66 or x < 5):
            for y in (6, 12, 18):
                d.set(x, y, z, slab("trim", top=True))
for y in (18, 23):
    for x in range(1, 17):
        for z in range(56, 72):
            r = math.hypot(x - TURRET[0], z - TURRET[1])
            if 5.6 < r <= 6.6 and (y == 23 or d.get(x, y, z) == slab("trim", top=True)):
                side = ("south" if z < 63.5 else "north") if abs(z - 63.5) >= abs(x - 8.5) else ("east" if x < 8.5 else "west")
                d.set(x, y, z, stairs("trim", side, top=True))
peak = cone(TURRET[0], TURRET[1], 6.6, 24)
d.box(8, peak, 63, 9, peak, 64, "trim")
d.box(8, peak + 1, 63, 8, peak + 4, 63, "lightning_rod[facing=up]")

# ---- The cinema's two halls stand up above the roof

def hall(x1, z1, x2, z2, top):
    d.walls(x1, 13, z1, x2, top, z2, "wall")
    d.clear(x1 + 1, 13, z1 + 1, x2 - 1, top, z2 - 1)
    d.box(x1 + 1, top, z1 + 1, x2 - 1, top, z2 - 1, "flat_roof")


hall(20, 8, 39, 20, 22)
hall(5, 8, 20, 29, 28)
for z in (8, 29):
    d.box(20, 19, z, 20, 28, z, "accent")
crown("north", Z1, 21, 39, 22)
crown("east", 39, 8, 20, 22)
crown("south", 20, 21, 39, 22)
crown("north", Z1, 5, 20, 28)
crown("west", X1, 8, 29, 28)
crown("south", 29, 5, 20, 28)
crown("east", 20, 8, 29, 28)
for x in (25, 30, 35):
    d.box(x, 19, 21, x, 21, 21, "accent")
for z in (14, 19, 24):
    d.box(21, 23 if z < 20 else 19, z, 21, 27, z, "accent")

POSTERS = {
    "rocket": ("KKKKKYYK", "KWKKKYYK", "KKKWKKKK", "KKWWWKWK", "KKWCWKKK", "KKWWWKKK", "KKWWWKKK", "KRWWWRKK", "KRKOKRKK", "KKKYKKKK"),
    "whale": ("CCCCCCCC", "CCCWCWCC", "CCCCWCCC", "CCCCDCCC", "BDDDDDBB", "DDDDDDDB", "DKDDDDDB", "BWWWWDBD", "BBWWBBDD", "BBBBBBDB"),
    "heart": ("PPPPPPPP", "PRRPPRRP", "RRRRRRRR", "RRWRRRRR", "RRRRRRRR", "PRRRRRRP", "PPRRRRPP", "PPPRRPPP", "PPPPPPPP", "PPPPPPPP"),
    "volcano": ("VVVOVVVV", "VVOVYVVV", "VVVRVVOV", "VVVNNVVV", "VVNRONVV", "VVNNRNVV", "VNNNRNNV", "VNNRNNNV", "NNNRRNNN", "LLLLLLLL"),
}


def poster(side, plane, a1, bottom, name, wide=4):
    """A painted film poster in a stone frame, four or eight wide."""
    rows = POSTERS[name]
    put = face(side, plane)
    for i, row in enumerate(rows):
        for j, dot in enumerate(row):
            a = a1 + (7 - j if side in ("north", "east") else j)
            put(a, bottom + 9 - i, 1, INK[dot])
    for a in range(a1, a1 + 8):
        put(a, bottom - 1, 1, slab("trim", top=True))
        put(a, bottom + 10, 1, slab("trim"))


for z in (13, 23):
    d.clear(4, 13, z, 4, 28, z)
for a, name in ((9, "whale"), (19, "rocket")):
    poster("west", X1, a, 15, name)
d.clear(11, 13, 7, 11, 28, 7)
d.clear(17, 13, 7, 17, 28, 7)
poster("north", Z1, 9, 15, "volcano")
d.set(4, 18, 18, "trim")

# Its sign sticks out over the pavement
for y in range(9, 30):
    edge = y in (9, 29)
    for x in range(1, 5):
        d.set(x, y, 29, "trim" if edge else (WHITE if y % 2 else BLACK) if x in (1, 4) else ["red_concrete", "orange_concrete", "yellow_concrete"][y // 3 % 3])
for y, x in ((30, 2), (30, 3)):
    d.set(x, y, 29, "yellow_concrete")
d.box(1, 30, 29, 4, 30, 29, "yellow_concrete")
d.box(2, 31, 29, 3, 32, 29, "yellow_concrete")
d.box(0, 31, 29, 5, 31, 29, lambda x, y, z: "yellow_concrete")

# ---- The food court's terrace at the north-east corner, open to the sky

d.clear(72, 13, 8, 82, 20, 28)
d.box(71, 13, 8, 71, 18, 28, "wall")
d.box(72, 12, 9, 81, 12, 28, check("paving", "paving_2"))
d.box(72, 13, 8, 82, 13, 8, "wall")
d.box(82, 13, 8, 82, 13, 28, "wall")
d.box(72, 14, 8, 82, 14, 8, "trim_wall")
d.box(82, 14, 8, 82, 14, 28, "trim_wall")
d.box(82, 12, 8, 82, 12, 28, "trim")
course("north", Z1, 72, 82, 12, slab("trim", top=True))
for z in (8, 13, 18, 23, 28):
    d.box(82, 13, z, 82, 15, z, "accent")
    d.set(82, 16, z, "trim")
for x in (72, 77):
    d.box(x, 13, 8, x, 15, 8, "accent")
    d.set(x, 16, 8, "trim")
crown("east", 71, 8, 28, ROOF)
for a, b in ((9, 12), (14, 17), (19, 22), (24, 27)):
    d.box(71, 13, a, 71, 16, b, GLASS)
    d.box(71, 17, a, 71, 17, b, "trim")
d.box(71, 13, 15, 71, 15, 16, "air")
d.box(71, 13, 25, 71, 15, 26, "air")

# ---- The spiral ramp to the car park on the roof

def ramp():
    start, sweep = 135.0, 1005.0                                    # Degrees, going south, east, north, west
    hx, hz = HELIX
    d.cylinder(hx, 1, hz, 9.4, 40, "air")
    for x, z in ((x, z) for x in range(68, 88) for z in range(60, 80) if coil(x, z) <= 9.4):
        d.clear(x, 1, z, x, 40, z)
        r = coil(x, z)
        angle = math.degrees(math.atan2(z - hz, x - hx)) % 360
        d.set(x, 0, z, "road" if r > 3.3 else "foundation")
        turn0 = (start - angle) % 360
        column = min(angle % 45, 45 - angle % 45)
        if r > 8.3 or r <= 3.3:
            touching = x <= X2 and z <= Z2
            if r <= 3.3:
                if r > 2.2:
                    slit = min(angle % 90, 90 - angle % 90) < 14
                    for y in range(1, 24):
                        d.set(x, y, z, "foundation" if y == 1 else "trim" if y in (22, 23) else GLASS if slit and y % 6 in (3, 4) else "accent" if y % 6 == 0 else "wall")
            elif touching:
                d.box(x, 1, z, x, 19, z, "wall")
                d.set(x, 20, z, slab("trim"))
            else:
                k = 0
                last = turn0 + 360 * ((sweep + 40 - turn0) // 360)
                for y in range(1, int(18 * min(last, sweep) / sweep) + 1):
                    if column * r / 57.3 < 0.85:
                        d.set(x, y, z, "foundation" if y == 1 else "accent")
                while turn0 + 360 * k <= sweep + 40:
                    h = 18 * min(turn0 + 360 * k, sweep) / sweep
                    base = round(h * 2) / 2
                    y = int(base)
                    if y:
                        d.set(x, y, z, "trim")
                    d.set(x, y + 1, z, "wall")
                    d.set(x, y + 2, z, slab("trim") if base == y else "wall")
                    if base != y:
                        d.set(x, y + 3, z, slab("trim"))
                    k += 1
        else:
            k = 0
            while turn0 + 360 * k <= sweep:
                h = 18 * (turn0 + 360 * k) / sweep
                y = math.ceil(h - 0.25)
                half = h - math.floor(h)
                base = round(h * 2) / 2
                y = int(base)
                if base == y:
                    if y:
                        d.set(x, y, z, "road")
                else:
                    d.set(x, y + 1, z, "polished_blackstone_slab[type=bottom]")
                    d.set(x, y, z, "road")
                if 5.7 < r < 6.4 and (turn0 // 14) % 2 == 0 and base == y and y:
                    d.set(x, y, z, WHITE)
                k += 1
    # Way in from the car park, and out on to the roof
    for x in range(66, 73):
        for z in range(72, 80):
            r, angle = coil(x, z), math.degrees(math.atan2(z - hz, x - hx)) % 360
            if 3.3 < r <= 9.4 and 139 <= angle < 176:
                d.clear(x, 1, z, x, 4, z)
    for x in range(66, 74):
        for z in range(58, 72):
            r, angle = coil(x, z), math.degrees(math.atan2(z - hz, x - hx)) % 360
            if 8.3 < r <= 9.4 and 203 < angle < 236:
                d.clear(x, 19, z, x, 24, z)
                d.set(x, 18, z, "road")
            if 3.3 < r <= 8.3 and 203 < angle <= 216:
                d.set(x, 18, z, "road")
                d.clear(x, 19, z, x, 24, z)
    cone(hx, hz, 4.3, 24)


ramp()

# ================================================================================================ Inside: getting about

def stair(x, z, floors, main="north", floor=GREY):
    """A staircase in 5 x 7 blocks, turning on each half storey. The landings are on the `main` side."""
    def at(row):
        return z + row if main == "north" else z + 6 - row
    away = opposite(main)
    d.clear(x, 1, z, x + 4, floors[-1] + 4, z + 6)
    for level in floors:
        for row in range(3):
            d.box(x, level, at(row), x + 4, level, at(row), floor)
    for level in floors[:-1]:
        for i in range(3):
            d.box(x, level + 1 + i, at(2 + i), x + 1, level + 1 + i, at(2 + i), stairs("trim", away))
            d.box(x + 3, level + 4 + i, at(4 - i), x + 4, level + 4 + i, at(4 - i), stairs("trim", main))
            if i:
                d.box(x, level + i, at(2 + i), x + 1, level + i, at(2 + i), stairs("trim", main, top=True))
            d.box(x + 3, level + 3 + i, at(4 - i), x + 4, level + 3 + i, at(4 - i), stairs("trim", away, top=True))
        d.box(x, level + 3, at(5), x + 4, level + 3, at(6), "trim")
        d.box(x + 2, level + 1, at(3), x + 2, level + 6, at(4), BARS)
        d.set(x + 2, level + 5, at(0), LAMP)
    d.box(x, floors[-1] + 1, at(3), x + 2, floors[-1] + 1, at(3), BARS)


def stairhead(x, z, door, side):
    """The little house over a staircase on the roof."""
    d.walls(x - 1, 19, z - 1, x + 5, 22, z + 7, "wall")
    d.clear(x, 19, z, x + 4, 22, z + 6)
    for a in (x - 1, x + 5):
        for b in (z - 1, z + 7):
            d.box(a, 19, b, a, 22, b, "accent")
    d.hip_roof(x - 2, z - 2, x + 6, z + 8, 23)
    d.box(x, 23, z, x + 4, 23, z + 6, "wood")
    doorway(door[0], door[1], ROOF, side)


for x in (6, 77):                                                   # The two public staircases at the ends of the front
    d.walls(x - 1 if x == 77 else X1, 1, 46, x + 5 if x == 6 else X2, 18, 54, lambda a, y, z: "wall" if a in (X1, X2) or z == 46 else WHITE)
    stair(x, 47, (0, 6, 12, 18), "north")
    stairhead(x, 47, (11, 47) if x == 6 else (76, 47), "west" if x == 6 else "east")
    for y in (3, 9, 15):
        d.box(X1 if x == 6 else X2, y - (1 if y == 3 else 0), 49, X1 if x == 6 else X2, y + 2, 50, GLASS)
for level in LEVELS:                                                # Green doors with a sign that everyone knows
    for x in (7, 78):
        d.box(x - 1, level + 1, 46, x + 2, level + 4, 46, "green_concrete")
        d.box(x, level + 1, 46, x + 1, level + 2, 46, "air")
        picture("north", 46, x + 0.5, level + 3, ("W..W", "WW.W", "W.WW"), 0)
        doorway(x, 46, level, "south", 2)

# The goods stair and its tower at the back
d.box(32, 0, 4, 38, 0, 12, "foundation")
d.walls(32, 1, 4, 38, 25, 12, "wall")
d.walls(32, 1, 4, 38, 1, 12, "foundation")
for x in (32, 38):
    for z in (4, 12):
        d.box(x, 1, z, x, 25, z, "accent")
stair(33, 5, (0, 6, 12, 18, 24), "south", "floor")
d.box(33, 24, 5, 37, 24, 11, "wood")
d.clear(33, 19, 8, 37, 23, 11)
for y in range(19, 25):
    d.clear(33, y, 5, 37, y, 7) if y < 24 else None
d.box(33, 19, 8, 37, 19, 8, BARS)
d.clear(36, 19, 8, 37, 19, 8)
for y in (3, 9, 15, 21):
    d.box(34, y, 4, 36, y + 1, 4, GLASS)
    d.box(34, y + 2, 4, 36, y + 2, 4, "trim")
    d.box(34, y - 1, 3, 36, y - 1, 3, slab("trim", top=True))
    d.box(35, y, 4, 35, y + 1, 4, "accent")
d.walls(31, 25, 3, 39, 25, 13, lambda a, y, z: stairs("trim", "south" if z == 3 else "north" if z == 13 else "east" if a == 31 else "west", top=True))
d.box(33, 26, 5, 37, 29, 11, lambda x, y, z: "wood" if abs(x - 35) + abs(z - 8) < 5 else None)      # The water tank
d.box(33, 28, 5, 37, 28, 11, lambda x, y, z: "copper_block" if abs(x - 35) + abs(z - 8) < 5 else None)
d.hip_roof(32, 4, 38, 12, 30)
d.box(32, 25, 4, 38, 25, 12, "trim")
doorway(35, 12, ROOF, "north", 1)
d.set(35, 21, 12, "trim")


# ---- Escalators

def escalator(x, y, z, facing, rise=6, colour="polished_deepslate"):
    """Two abreast between glass sides, on a metal truss. x, y, z is the lower left step of the one on the left."""
    dx, dz = SIDES[facing]
    wx, wz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    d.flight(x, y, z, facing, rise, 2, colour, TILE)
    for i in range(-1, rise):
        for w in (-1, 2):
            px, pz = x + dx * i + wx * w, z + dz * i + wz * w
            if i >= 0:
                d.set(px, y + i, pz, TILE)
                d.set(px, y + i - 1, pz, TILE) if i else None
            d.set(px, y + max(i, 0) + (1 if i >= 0 else 0), pz, PANE)


escalator(29, 1, 36, "west")                                        # West arm: ground to first
d.box(20, 6, 34, 23, 6, 41, "trim")
escalator(29, 1, 40, "west")
escalator(19, 7, 36, "west")                                        # First to second
escalator(19, 7, 40, "west")
for z in range(34, 42):                                             # Sides of the bridge
    if z not in (35, 36, 39, 40):
        for x in (20, 23):
            d.set(x, 7, z, PANE)
        d.set(14, 13, z, None)
d.box(21, 6, 34, 22, 6, 41, TILE)
d.box(22, 6, 37, 22, 6, 38, LAMP)
d.clear(20, 7, 33, 23, 7, 33)
d.clear(20, 7, 42, 23, 7, 42)
d.clear(13, 13, 35, 13, 13, 36)
d.clear(13, 13, 39, 13, 13, 40)
escalator(58, 1, 39, "east")                                        # East arm
escalator(63, 7, 36, "west")
d.box(64, 6, 34, 67, 6, 41, "trim")
d.box(65, 6, 34, 66, 6, 41, TILE)
for z in range(34, 42):
    if z not in (39, 40):
        d.set(64, 7, z, PANE) if z not in (35, 36) else None
    d.set(67, 7, z, PANE)
d.clear(64, 7, 33, 67, 7, 33)
d.clear(64, 7, 42, 67, 7, 42)
d.clear(57, 13, 35, 57, 13, 36)

# ---- Two glass lifts against the round wall

for x, cab in ((33, 6), (52, 0)):
    d.clear(x, 1, 27, x + 2, 19, 29)
    for y in range(0, 20):
        for a in range(x, x + 3):
            for z in range(27, 30):
                rim = a != x + 1 or z != 28
                corner = a != x + 1 and z != 28
                d.set(a, y, z, "trim" if y in (0, 6, 12, 18, 19) and rim else "iron_block" if corner else GLASS if rim else "smooth_stone" if y == 0 else None)
    d.box(x, 19, 27, x + 2, 20, 29, "copper_block")
    d.set(x + 1, 19, 28, "iron_block")
    for level in LEVELS:
        d.box(x + 1, level + 1, 29, x + 1, level + 2, 29, "air" if level == cab or (x == 52 and level == L2) else GLASS)
    d.set(x + 1, cab, 28, "yellow_terracotta")
    d.set(x + 1, cab + 3, 28, LAMP)
    d.box(x + 1, cab + 4, 28, x + 1, 18, 28, "iron_chain[axis=y]")
d.box(53, 3, 28, 53, 18, 28, "ladder[facing=south]")                # The second car fell; somebody climbs its shaft
d.box(53, 1, 28, 53, 2, 28, "ladder[facing=south]")

# ------------------------------------------------------------------------------------------------ The rotunda

# The fountain: a sunken round pool with coins on its floor
for x in range(36, 52):
    for z in range(30, 46):
        r = far(x, z)
        if r <= 6.6:
            if r > 5.6:
                d.set(x, 1, z, slab("trim") if abs(math.degrees(math.atan2(z - CZ, x - CX)) % 90 - 45) > 12 else "trim")
            elif r > 4.7:
                pass
                d.set(x, 0, z, "trim")
            else:
                d.set(x, -1, z, "cyan_terracotta" if (x + z) % 3 else "light_blue_terracotta")
                d.set(x, 0, z, "water")
for x, z in ((40, 39), (46, 35), (45, 41), (41, 34), (47, 38), (39, 36)):
    d.set(x, -1, z, "gold_block" if x == 47 else "raw_gold_block")
d.cylinder(CX, 0, CZ, 2.3, 0, "trim")
d.cylinder(CX, 1, CZ, 1.6, 1, "trim")
d.box(43, 2, 37, 44, 3, 38, "quartz_pillar[axis=y]")
for x in range(41, 47):                                             # Two bowls, one over the other
    for z in range(35, 41):
        r = far(x, z)
        if r <= 2.6:
            d.set(x, 4, z, "trim" if r < 1 else stairs("trim", ("south" if z < CZ else "north") if abs(z - CZ) >= abs(x - CX) else "east" if x < CX else "west", top=True))
d.box(43, 5, 37, 44, 5, 38, slab("trim"))
for k in range(8):                                                  # Benches and trees round it
    a = math.radians(22.5 + 45 * k)
    x, z = round(CX + 8.3 * math.cos(a)), round(CZ + 8.3 * math.sin(a))
    if k % 2:
        d.set(x, 1, z, "trim")
        d.set(x, 2, z, "flowering_azalea" if k % 4 == 1 else "azalea")
    else:
        seat(x, 1, z, ("east" if x < CX else "west") if abs(x - CX) > abs(z - CZ) else ("south" if z < CZ else "north"))

# ---- The balloon under the dome. Somebody lives in it.

BALLOON = (CX, 23.5, CZ)
GORES = ["red_wool", "yellow_wool", "white_wool", "red_wool", "orange_wool", "white_wool"]


def girth(y):
    """Radius of the envelope at a height."""
    if y >= 22:
        return 6.1 * math.sqrt(max(0, 1 - ((y - 22) / 7.4) ** 2))
    return 6.1 - 4.3 * ((22 - y) / 7.0) ** 1.7


for y in range(15, 30):
    for x in range(36, 52):
        for z in range(30, 46):
            r = far(x, z)
            if r <= girth(y) and (r > girth(y) - 1.15 or y < 29 and r > girth(y + 1) - 0.35 and y > 21 or y == 29 or y == 18):
                gore = int(((math.degrees(math.atan2(z - CZ, x - CX)) + 15) % 360) // 30) % 6
                d.set(x, y, z, "white_wool" if y == 22 else "light_blue_wool" if y == 21 else GORES[gore])
for x, z in ((42, 36), (45, 36), (42, 39), (45, 39)):              # Ropes and basket
    d.box(x, 12, z, x, 15, z, "iron_chain[axis=y]")
d.box(42, 9, 36, 45, 9, 39, "stripped_spruce_wood")
d.walls(42, 10, 36, 45, 11, 39, lambda x, y, z: "barrel[facing=up]" if y == 11 else "spruce_planks")
d.box(43, 12, 37, 43, 12, 37, "air")
d.box(43, 14, 37, 44, 14, 38, "blast_furnace[facing=south,lit=false]")
d.box(43, 13, 37, 44, 13, 38, "copper_grate")
d.box(43, 30, 37, 44, 33, 38, "iron_chain[axis=y]")
# Ring walk inside the drum
for x in range(28, 60):
    for z in range(22, 54):
        r = far(x, z)
        if 12.3 < r <= 14.2:
            d.set(x, 18, z, "trim" if r < 13.2 else "wood")
            if r < 13.2:
                d.set(x, 19, z, BARS)
# The gangway to the flap in the balloon
d.box(43, 18, 25, 43, 18, 33, "spruce_slab[type=top]")
d.box(43, 18, 34, 43, 18, 34, "spruce_planks")
d.box(43, 19, 24, 43, 19, 26, "air")
d.box(43, 19, 32, 43, 20, 34, "air")
for z in range(25, 32):
    d.set(42, 18, z, "iron_trapdoor[facing=west,half=top,open=false]")
    d.set(44, 18, z, "iron_trapdoor[facing=east,half=top,open=false]")
for z in (22, 23):
    d.clear(43, 19, z, 44, 20, z)
doorway(43, 23, ROOF, "south", 2)
d.box(41, 19, 21, 46, 19, 22, None)
# Home: a bed, a stove, a line of washing, and a hoard
d.bed(41, 19, 38, "south", "orange")
d.loot(46, 19, 37, "treasure", "west")
d.set(46, 19, 38, "bookshelf")
d.set(46, 20, 38, "white_candle[candles=3,lit=false]")
d.set(45, 19, 40, "crafting_table")
d.set(44, 19, 41, "furnace[facing=north,lit=false]")
d.set(42, 19, 35, "barrel[facing=up]")
d.set(42, 20, 35, "potted_red_tulip")
d.box(43, 19, 38, 44, 19, 38, "cyan_carpet")
d.box(43, 19, 39, 44, 19, 39, "cyan_carpet")
d.loot(45, 19, 35, "books", "south")

# ---- The carousel in the east street

HX, HZ = 73.5, 37.5
for x in range(68, 80):
    for z in range(32, 44):
        r = math.hypot(x - HX, z - HZ)
        if r <= 4.6:
            d.set(x, 1, z, "red_concrete" if r > 3.7 else "white_concrete" if r < 1.2 else "yellow_terracotta")
            d.set(x, 6, z, None)
            wedge = int(((math.degrees(math.atan2(z - HZ, x - HX)) + 7.5) % 360) // 22.5) % 2
            for y, reach in ((6, 4.7), (7, 3.5), (8, 2.3), (9, 1.2)):
                if r <= reach:
                    d.set(x, y, z, "red_wool" if wedge else "white_wool")
            if r > 3.7:
                d.set(x, 5, z, "yellow_wool_slab[type=top]" if wedge else "red_wool_slab[type=top]")
d.box(73, 10, 37, 74, 10, 38, "gold_block")
d.set(73, 11, 37, "lightning_rod[facing=up]")
d.box(73, 2, 37, 74, 5, 38, lambda x, y, z: "light_blue_stained_glass" if y in (3, 4) else "gold_block")
HORSES = [((71, 35), "north"), ((74, 34), "east"), ((76, 36), "south"), ((76, 39), "south"), ((73, 41), "west"), ((70, 38), "north"), ((71, 40), "west")]
for n, ((x, z), way) in enumerate(HORSES):
    coat = ("white", "brown", "black", "light_gray", "white", "yellow", "gray")[n]
    dx, dz = SIDES[way]
    d.set(x, 2, z, f"{coat}_wool")
    d.set(x + dx, 2, z + dz, f"{coat}_wool_stairs[facing={opposite(way)},half=top]")
    d.set(x + dx, 3, z + dz, f"{coat}_wool_stairs[facing={opposite(way)},half=bottom]")
    d.set(x, 3, z, ("red", "blue", "lime", "purple", "orange", "cyan", "pink")[n] + "_carpet")
    d.box(x, 4, z, x, 4, z, "lightning_rod[facing=up]")
    d.set(x, 3, z, "lightning_rod[facing=up]")
for x in (68, 79):
    d.set(x, 1, 37, slab("trim"))
    d.set(x, 1, 38, slab("trim"))

# ------------------------------------------------------------------------------------------------ Inside: shopfitting

def ringfront(x1, x2, level, colour, doors, icon, base=None):
    """A shopfront on the north side of the round court."""
    for x, z in SHELL:
        if x1 <= x <= x2 and z < 30:
            for y in range(1, 6):
                d.set(x, level + y, z, colour if y == 5 else base if base and y == 1 else GLASS)
            if x in doors:
                d.clear(x, level + 1, z, x, level + 3, z)
                d.set(x, level + 4, z, colour)
    plane = max(z for x, z in SHELL if x in doors and z < 30)
    picture("south", plane, sum(doors) / len(doors), level + 3, ICONS[icon])


def rack(x1, z1, x2, z2, y, colours, rail=True):
    """Clothes on a rail."""
    axis = "x" if x1 != x2 else "z"
    d.box(x1, y, z1, x2, y, z2, lambda x, h, z: colours[(x * 3 + z * 5) % len(colours)] + "_wool")
    if rail:
        d.box(x1, y + 1, z1, x2, y + 1, z2, f"iron_chain[axis={axis}]")


def dummy(x, y, z, colour, legs="diorite"):
    """A shop window dummy: legs, a coloured top, a faceless head."""
    d.set(x, y, z, f"{legs}_wall")
    d.set(x, y + 1, z, colour + "_wool")
    d.set(x, y + 2, z, "player_head[rotation=8]")


def boxes(x1, z1, x2, z2, y, height, colours):
    shelves(x1, z1, x2, z2, y, height, colours)


CEREAL = ["yellow_concrete", "orange_concrete", "red_concrete", "hay_block", "brown_concrete", "white_concrete", "barrel[facing=up]"]
TINS = ["iron_block", "copper_block", "red_concrete", "waxed_exposed_copper", "lime_concrete", "iron_block", "barrel[facing=up]"]
DRINKS = ["green_stained_glass", "brown_stained_glass", "orange_stained_glass", "light_blue_stained_glass", "red_stained_glass", "white_concrete"]
SOAPS = ["light_blue_concrete", "white_concrete", "pink_concrete", "cyan_concrete", "magenta_concrete", "purple_concrete"]
SNACKS = ["purple_concrete", "yellow_concrete", "blue_concrete", "red_concrete", "lime_concrete", "orange_concrete"]
EMPTY = "wood_slab[type=top]"


def aisle(x, z1, z2, y, goods, bare):
    """Two shelves back to back, picked over: `bare` of ten places are empty."""
    for z in range(z1, z2 + 1):
        for h in range(3):
            taken = (x * 13 + z * 7 + h * 5 + x * z * h) % 10 < bare
            d.set(x, y + h, z, EMPTY if taken else goods[(z * 3 + h * 5 + x) % len(goods)])
    for z in (z1 - 1, z2 + 1):
        d.box(x, y, z, x, y + 2, z, goods[0] if "glass" not in goods[0] else "green_concrete")


# ================================================================================================ Ground floor

# ---- Supermarket
partition(31, 9, 31, 28, 0)
room(6, 9, 30, 28, 0, check(WHITE, GREY), WHITE, (4, 3))
shopfront("south", 29, 6, 31, 0, "green_concrete", (9, 25), "cart", 10, "green_concrete")
picture("south", 29, 26, 3, ICONS["cart"])
for x in (17, 18):
    d.box(x, 1, 29, x, 4, 29, "green_concrete")
aisle(9, 14, 21, 1, CEREAL, 3)
aisle(12, 14, 21, 1, TINS, 8)
aisle(15, 14, 21, 1, SNACKS, 6)
aisle(18, 14, 21, 1, SOAPS, 1)
aisle(21, 14, 21, 1, DRINKS, 7)
for x in (9, 12, 15, 18, 21):                                       # Boards over the aisles
    d.set(x, 4, 21, f"{('yellow', 'red', 'purple', 'light_blue', 'green')[(x - 9) // 3]}_wool")
for x in range(7, 22):                                              # Cold cabinets along the back
    d.box(x, 1, 9, x, 3, 9, ("white_concrete", "light_blue_concrete", "snow_block", "white_concrete", "yellow_concrete")[x % 5])
    d.box(x, 1, 10, x, 3, 10, "light_blue_stained_glass_pane")
    d.set(x, 4, 9, "white_concrete")
d.box(6, 1, 9, 6, 4, 10, WHITE)
partition(22, 9, 22, 11, 0)                                         # Stockroom and cold store
partition(23, 14, 30, 14, 0)
partition(23, 9, 23, 14, 0)
d.box(22, 1, 12, 22, 5, 13, None)
doorway(23, 12, 0, "east", 2, open=True)
fill(24, 9, 30, 13, 0, 0, "smooth_stone")
for x, z, h in ((24, 9, 2), (25, 9, 3), (26, 9, 1), (30, 9, 3), (30, 10, 2)):
    d.box(x, 1, z, x, h, z, "barrel[facing=up]" if h != 3 else "hay_block[axis=y]")
d.loot(27, 1, 9, "kitchen", "south")
d.box(28, 1, 9, 28, 3, 10, "iron_block")
d.box(29, 1, 9, 29, 1, 9, "packed_ice")
d.box(31, 1, 12, 31, 2, 13, "air")
doorway(31, 12, 0, "west", 2, open=True)
d.box(24, 1, 15, 29, 1, 15, "packed_ice")                           # The fish counter, before the stockroom wall
for x, fish in zip(range(24, 30), ("tube_coral_fan", "fire_coral_fan", "sea_pickle[pickles=3]", "horn_coral_fan", "bubble_coral_fan", "tube_coral_fan")):
    d.set(x, 2, 15, fish + ("" if "[" in fish else "[waterlogged=false]"))
d.box(24, 4, 15, 29, 4, 15, "blue_wool")
d.box(24, 5, 15, 29, 5, 15, "blue_concrete")
for x in (24, 27):                                                  # Fruit and vegetables on crates
    for z, goods in ((18, "melon"), (19, "pumpkin"), (20, "red_concrete"), (21, "lime_wool"), (22, "orange_wool")):
        d.set(x, 1, z, "barrel[facing=up]")
        if (x + z) % 4:
            d.set(x, 2, z, goods if goods in ("melon", "pumpkin") else goods.replace("concrete", "wool") + "_slab[type=bottom]")
        d.set(x + 1, 1, z, "composter[level=6]" if (x + z) % 3 else "composter[level=1]")
for x in (8, 12, 16, 20):                                           # Tills
    d.box(x, 1, 24, x, 1, 26, TILE)
    d.set(x, 1, 24, "black_concrete")
    d.set(x, 2, 24, "black_carpet")
    d.set(x, 2, 26, "lectern[facing=west]")
    d.set(x + 1, 1, 26, "gray_wool_stairs[facing=east,half=bottom]") if x != 16 else None
    d.set(x, 4, 25, "lime_concrete" if x != 12 else "red_concrete")
d.set(12, 2, 25, "barrel[facing=up]")                               # Trolleys, and the last shopping nobody paid for
for x in range(22, 25):
    d.set(x, 1, 28, "hopper[facing=down]")
d.set(29, 1, 27, "hopper[facing=down]")
d.set(29, 2, 27, "melon")
d.set(14, 1, 27, "hopper[facing=down]")
d.set(14, 2, 27, "red_wool_slab[type=bottom]")
d.loot(30, 1, 28, "shop", "west")
d.loot(6, 1, 12, "kitchen", "east")
d.loot(30, 1, 25, "shop", "west")

# ---- Bakery
partition(39, 18, 39, 27, 0)
partition(48, 18, 48, 27, 0)
partition(32, 17, 55, 17, 0)
partition(56, 9, 56, 28, 0)
room(32, 18, 38, 27, 0, check("orange_terracotta", "white_terracotta"), "spruce_planks", (3, 3))
ringfront(31, 39, 0, "orange_concrete", (37, 38), "bread", "spruce_planks")
for x, oven in zip(range(32, 36), ("smoker", "furnace", "smoker", "blast_furnace")):
    d.set(x, 1, 18, f"{oven}[facing=south,lit=false]")
    d.set(x, 2, 18, "bricks")
    d.set(x, 3, 18, f"{oven}[facing=south,lit=false]" if x in (33, 34) else "bricks")
    d.set(x, 4, 18, "bricks")
d.box(32, 1, 21, 35, 1, 21, "spruce_planks")
d.box(32, 1, 22, 35, 1, 22, stairs("spruce", "north", top=True))
for x, loaf in zip(range(32, 36), ("cake[bites=0]", "hay_block[axis=x]", "cake[bites=3]", "brown_wool_slab[type=bottom]")):
    d.set(x, 2, 21, loaf)
d.set(35, 2, 22, "lectern[facing=south]")
d.box(38, 1, 18, 38, 3, 20, lambda x, y, z: ("hay_block[axis=x]", "brown_wool", "orange_wool", "spruce_slab[type=top]")[(y * 2 + z) % 4])
d.loot(36, 1, 18, "kitchen", "south")
table(33, 1, 25)
seat(32, 1, 25, "east", "spruce")
doorway(37, 17, 0, "south", open=True)

# ---- Flowers
room(40, 18, 47, 27, 0, "polished_diorite", "wood_leaves[persistent=true]", None, 5)
for x, z in ((41, 20), (43, 19), (44, 21), (46, 20), (42, 22), (45, 22)):
    d.set(x, 4, z, "spore_blossom")
for x, z in ((41, 19), (46, 19), (43, 21), (47, 22), (40, 22)):
    d.set(x, 5, z, LAMP)
ringfront(39, 48, 0, "pink_concrete", (43, 44), "flower")
BLOOMS = ["potted_red_tulip", "potted_azure_bluet", "potted_cornflower", "potted_pink_tulip", "potted_dandelion", "potted_allium", "potted_white_tulip", "potted_orange_tulip", "potted_poppy", "potted_blue_orchid", "potted_oxeye_daisy", "potted_lily_of_the_valley"]
for step in range(2):                                               # Stepped stands
    for x in (40, 41, 46, 47):
        for z in (19, 20, 21):
            h = 2 if x in (40, 47) else 1
            d.box(x, 1, z, x, h, z, "wood" if h == 1 else "wood")
            d.set(x, h + 1, z, BLOOMS[(x * 5 + z * 7) % 12])
d.box(42, 1, 19, 45, 1, 19, "wood")
d.set(42, 2, 19, "lectern[facing=south]")
d.set(43, 2, 19, "potted_flowering_azalea_bush")
for x in (42, 45):
    d.set(x, 1, 22, "moss_block")
    d.set(x, 2, 22, "flowering_azalea" if x == 42 else "firefly_bush")
for x in (43, 44):
    d.set(x, 1, 18, "water_cauldron[level=3]")
d.set(45, 2, 19, "potted_bamboo")
d.set(41, 1, 22, "large_fern[half=lower]")
d.set(41, 2, 22, "large_fern[half=upper]")
d.set(41, 0, 22, "grass_block")

# ---- Pharmacy
room(49, 18, 55, 27, 0, check(WHITE, "lime_terracotta"), WHITE, (3, 3))
ringfront(48, 56, 0, "green_concrete", (49, 50), "cross", WHITE)
d.box(51, 1, 21, 55, 1, 21, TILE)
d.set(52, 2, 21, "lectern[facing=south]")
d.set(54, 2, 21, "brewing_stand")
for x in range(51, 56):
    d.box(x, 1, 18, x, 1, 18, "chiseled_quartz_block" if x % 2 else "barrel[facing=south]")
    lying(x, 2, 18, "south")
    bits(x, 3, 18, ["green", "brown", "white", "light_blue"])
d.box(49, 1, 18, 49, 3, 20, lambda x, y, z: ("white_concrete", "lime_concrete", "light_blue_concrete", "pink_concrete")[(y * 3 + z) % 4])
d.loot(55, 1, 19, "medical", "west")
d.set(55, 1, 24, "smooth_quartz_stairs[facing=east,half=bottom]")
d.set(55, 1, 25, "smooth_quartz_stairs[facing=east,half=bottom]")
d.box(53, 1, 24, 53, 2, 24, lambda x, y, z: "white_concrete" if y == 1 else "lime_concrete")

# ---- Behind: goods, lockers, the watchman
d.box(32, 0, 13, 55, 0, 16, "smooth_stone")
d.box(32, 0, 14, 55, 0, 14, "yellow_concrete")
fill(39, 13, 55, 16, 5, 5, lambda x, y, z: LAMP if x % 5 == 2 and z == 14 else None)
d.box(33, 1, 12, 37, 2, 12, "wall")
doorway(35, 12, 0, "north", 2, open=True)
for a in (41, 49):                                                  # Two docks with their shutters half down
    d.box(a, 1, 12, a + 3, 4, 12, "air")
    d.box(a, 4, 12, a + 3, 4, 12, "light_gray_concrete")
    d.box(a, 5, 12, a + 3, 5, 12, "iron_block")
    for x in (a - 1, a + 4):
        d.box(x, 1, 11, x, 4, 11, lambda x, y, z: "yellow_concrete" if y % 2 else "black_concrete")
d.box(49, 3, 12, 52, 3, 12, "light_gray_concrete")
d.box(45, 1, 12, 48, 4, 12, "wall")
doorway(46, 12, 0, "north", 1)
for x, z, h in ((46, 16, 2), (47, 16, 1), (51, 16, 3), (52, 16, 2), (53, 16, 1), (40, 16, 2)):
    d.box(x, 1, z, x, h, z, "barrel[facing=up]" if x % 2 else "white_wool")
d.box(42, 1, 16, 44, 3, 16, "iron_block")
for x in (42, 43, 44):
    d.set(x, 2, 15, "iron_trapdoor[facing=north,half=bottom,open=true]")
d.loot(41, 1, 16, "warehouse", "north")
d.loot(54, 1, 13, "warehouse", "west")
d.box(56, 1, 14, 56, 2, 15, "air")
doorway(56, 14, 0, "east", 2, open=True)


def forklift(x, z):
    d.set(x, 1, z, "yellow_concrete")
    d.set(x + 1, 1, z, "yellow_concrete")
    d.set(x, 2, z, "black_wool_stairs[facing=west,half=bottom]")
    d.set(x + 1, 2, z, POST)
    d.set(x + 1, 3, z, "yellow_concrete_slab[type=top]")
    d.set(x, 3, z, "yellow_concrete_slab[type=top]")
    d.box(x + 2, 1, z, x + 2, 3, z, "iron_bars[east=false,north=true,south=true,west=false]")
    d.set(x + 3, 1, z, "wood_slab[type=bottom]")
    d.set(x + 3, 2, z, "barrel[facing=up]")


forklift(47, 14)

# ---- Department store, below
room(57, 9, 81, 28, 0, check("white_concrete", "light_gray_concrete"), WHITE, (5, 4))
fill(67, 9, 70, 28, 0, 0, "purple_terracotta")
fill(57, 25, 81, 26, 0, 0, "purple_terracotta")
shopfront("south", 29, 56, 81, 0, "purple_concrete", (61, 68, 76), None, None, "purple_concrete", wide=3)
picture("south", 29, 69, 3, ("Y.YYY.Y", "YYY.YYY", "Y.YYY.Y"))
for x in (63, 74):
    for z in (13, 20):
        d.box(x, 1, z, x, 4, z, "quartz_pillar[axis=y]")
for x, z in ((58, 27), (59, 27), (65, 27), (66, 27), (72, 27), (73, 27), (80, 27)):
    dummy(x, 1, z, ("magenta", "black", "red", "white", "blue", "yellow", "green")[(x + z) % 7])
for x, z in ((60, 21), (64, 23), (60, 17)):                         # Perfume: glass counters round their girls' stools
    d.walls(x - 1, 1, z - 1, x + 1, 1, z + 1, TILE)
    d.set(x, 1, z, None)
    for a, b in ((-1, -1), (0, -1), (1, 0), (-1, 1), (1, 1)):
        bits(x + a, 2, z + b, ["pink", "magenta", "yellow", "light_blue", "white"])
    d.set(x + 1, 1, z, "wood_fence_gate[facing=east,in_wall=false,open=true]")
for z in range(12, 22, 3):                                          # Handbags, hats and china against the wall
    d.box(81, 1, z, 81, 3, z + 1, lambda x, y, z: ("wood_slab[type=top]", "brown_wool", "red_wool", "wood_slab[type=top]", "black_wool", "decorated_pot[cracked=false,facing=west]")[(y * 2 + z) % 6])
for z in (12, 16, 20):
    table(77, 1, z, "decorated_pot[cracked=false,facing=west]")
    table(78, 1, z, "white_carpet")
    d.set(76, 1, z, "wood_fence")
    d.set(76, 2, z, "flower_pot" if z != 16 else "cake[bites=0]")
rack(58, 10, 62, 10, 1, ["black", "gray", "brown", "blue"])
rack(72, 10, 76, 10, 1, ["red", "pink", "white", "magenta"])
d.loot(57, 1, 12, "shop", "east")
d.loot(79, 1, 9, "shop", "south")
till(72, 1, 17, "west")
d.set(72, 1, 18, TILE)

# ---- Bookshop, below
room(12, 47, 18, 54, 0, "wood", "white_terracotta", (4, 3))
room(6, 55, 18, 61, 0, "wood", "white_terracotta", (4, 3))
partition(11, 47, 11, 54, 0, "wood")
partition(6, 54, 11, 54, 0, "wood")
partition(19, 47, 19, 61, 0, "bookshelf")
partition(27, 47, 27, 61, 0)
shopfront("north", 46, 11, 19, 0, "blue_concrete", (14,), "book", None, "wood")
d.set(11, 1, 46, "blue_concrete")
for x in range(6, 14):                                              # Through into the round corner
    for z in range(58, 64):
        if math.hypot(x - 8.5, z - 63.5) < 4.6:
            d.clear(x, 1, z, x, 4, z)
            d.set(x, 0, z, "wood")
            d.set(x, 5, z, "white_terracotta")
d.cylinder(8.5, 0, 63.5, 4.6, 0, "blue_terracotta")
for z in range(47, 54, 1):
    d.box(12, 1, z, 12, 3, z, "bookshelf" if z % 3 else "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true]")
d.box(6, 1, 55, 10, 4, 55, "bookshelf")
for x, z in ((15, 50), (15, 51)):
    d.set(x, 1, z, "wood")
    d.set(x, 2, z, "lectern[facing=north]" if z == 50 else "blue_carpet")
d.set(15, 1, 53, "red_wool")
till(17, 1, 48, "north")
d.set(18, 1, 48, TILE)
for x, z in ((14, 57), (11, 57)):
    d.box(x, 1, z, x, 2, z + 2, "bookshelf")
    d.box(x, 3, z, x, 3, z + 2, "wood_slab[type=bottom]")
d.flight(17, 1, 60, "north", 6, 2, under="wood")
for x, z, colour in ((7, 63, "red"), (9, 65, "yellow"), (11, 63, "lime"), (8, 61, "light_blue")):
    d.set(x, 1, z, colour + "_wool_slab[type=bottom]")
d.set(9, 1, 63, "bookshelf")
d.set(9, 2, 63, "potted_flowering_azalea_bush")
d.loot(6, 1, 56, "books", "east")
d.box(13, 1, 64, 13, 3, 64, None)
d.clear(13, 1, 63, 14, 2, 64)                                       # Side door to the arcade
doorway(13, 63, 0, "west", 2, open=True)

# ---- Music
room(20, 47, 26, 61, 0, check("black_concrete", "gray_concrete"), "gray_concrete", (3, 4))
shopfront("north", 46, 19, 27, 0, "black_concrete", (24,), ("..WWW", "..W.W", "WWW.W"), None, "black_concrete")
d.box(20, 1, 50, 21, 1, 52, "black_concrete")                       # The grand piano in the window
d.box(20, 1, 49, 21, 1, 49, "quartz_stairs[facing=south,half=top]")
d.set(22, 1, 50, "black_concrete")
d.set(22, 1, 49, "quartz_stairs[facing=south,half=top]")
d.set(22, 1, 51, "black_concrete_slab[type=top]")
d.box(20, 2, 50, 20, 2, 52, "black_concrete_stairs[facing=west,half=bottom]")
seat(21, 1, 48, "south", "black_concrete")
for z, body in ((54, "red"), (55, "orange"), (57, "light_blue"), (58, "black"), (60, "yellow")):   # Guitars on the wall
    d.set(20, 2, z, body + "_concrete_stairs[facing=west,half=top]")
    d.set(20, 3, z, "wood_fence")
for z in range(48, 60):                                             # Records
    if z not in (52, 56):
        d.set(26, 1, z, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]")
        d.set(26, 2, z, ["red", "blue", "black", "yellow", "purple", "white"][z % 6] + "_carpet")
d.box(23, 1, 57, 23, 1, 59, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_2_occupied=true]")
d.set(23, 1, 53, "jukebox")
d.set(24, 1, 61, "note_block")
d.set(22, 1, 61, "red_concrete")                                    # Drums
d.set(21, 1, 61, "white_concrete")
d.set(20, 1, 61, POST)
d.set(20, 2, 61, "light_weighted_pressure_plate")
d.set(23, 1, 61, "iron_bars[east=false,north=false,south=false,west=false]")
d.set(23, 2, 61, "light_weighted_pressure_plate")
seat(22, 1, 60, "south", "black_concrete")
till(23, 1, 55, "north")
d.loot(26, 1, 61, "shop", "west")

# ---- Café
room(28, 47, 34, 61, 0, "floor", "white_terracotta", (3, 4))
shopfront("north", 46, 27, 32, 0, "brown_concrete", (29,), "cup", None, "wood")
d.box(28, 1, 47, 28, 1, 53, "wood")
d.box(30, 1, 50, 30, 1, 55, "dark_oak_stairs[facing=west,half=top]")
d.box(28, 1, 49, 28, 1, 55, "dark_oak_planks")
for z, thing in ((49, "brewing_stand"), (50, "iron_block"), (51, "hopper[facing=down]"), (52, "water_cauldron[level=1]"), (53, "decorated_pot[cracked=false,facing=east]"), (55, "potted_fern")):
    d.set(28, 2, z, thing)
for z in (50, 52, 53, 55):
    d.set(30, 2, z, ("cake[bites=1]", "lectern[facing=east]", "cake[bites=4]", "white_candle[candles=2,lit=false]")[(50, 52, 53, 55).index(z)])
d.box(28, 3, 49, 28, 4, 54, lambda x, y, z: "black_concrete" if y == 4 or z % 5 else "white_concrete")
d.box(28, 1, 55, 30, 1, 56, None)
d.set(28, 1, 48, None)
for x, z in ((33, 51), (33, 54), (33, 57), (30, 59), (32, 60)):
    if (x, z) != (32, 60):
        table(x, 1, z, "white_carpet" if z != 54 else "potted_red_tulip")
        seat(x, 1, z - 1, "south", "dark_oak")
        seat(x, 1, z + 1, "north", "dark_oak")
bench(34, 50, 34, 60, 1, "west", "brown_wool")
for z in range(50, 62):
    d.box(35, 1, z, 35, 4, z, GLASS if z % 4 else "dark_oak_log[axis=y]")
    d.set(35, 5, z, "brown_concrete")
d.box(35, 1, 58, 35, 3, 59, "air")
bench(34, 57, 34, 60, 1, "west", "brown_wool")
d.clear(34, 1, 58, 34, 2, 59)
d.loot(28, 1, 61, "kitchen", "east")

for x, z in SHELL:
    if 32 <= x <= 35 and 46 <= z <= 49:
        d.box(x, 1, z, x, 4, z, GLASS)
        d.set(x, 5, z, "brown_concrete")

# ---- Shoes
partition(59, 47, 59, 61, 0)
partition(66, 47, 66, 61, 0)
partition(73, 47, 73, 55, 0)
partition(76, 47, 76, 55, 0)
room(53, 47, 58, 61, 0, "light_gray_wool", WHITE, (3, 3))
shopfront("north", 46, 55, 59, 0, "red_concrete", (57,), "shoe", 57, WHITE)
for x, z in SHELL:
    if 52 <= x <= 55 and 46 <= z <= 49:
        d.box(x, 1, z, x, 4, z, GLASS)
        d.set(x, 5, z, "red_concrete")
for z in range(50, 62):
    d.box(52, 1, z, 52, 4, z, GLASS if z % 4 else "red_concrete")
    d.set(52, 5, z, "red_concrete")
d.box(52, 1, 58, 52, 3, 59, "air")
d.box(53, 1, 61, 58, 4, 61, "white_concrete")
boxes(53, 61, 58, 61, 1, 4, ["white_concrete", "orange_concrete", "brown_concrete", "white_concrete", "light_gray_concrete", "blue_concrete"])
boxes(58, 51, 58, 60, 1, 3, ["wood_slab[type=top]", "wood_slab[type=top]", "red_wool_slab[type=bottom]", "wood_slab[type=top]", "black_wool_slab[type=bottom]", "white_wool_slab[type=bottom]"])
bench(55, 55, 55, 58, 1, "west", "red_wool")
bench(56, 55, 56, 58, 1, "east", "red_wool")


def big_shoe(x, y, z, colour="red"):
    """A shoe as long as a bed, its toe to the west, for the window."""
    c = f"{colour}_concrete"
    d.box(x, y, z, x + 3, y, z + 1, "white_concrete_slab[type=bottom]")
    d.box(x, y, z, x + 3, y, z + 1, c)
    d.box(x, y, z, x, y, z + 1, f"{colour}_concrete_stairs[facing=east,half=bottom]")
    d.box(x + 2, y + 1, z, x + 3, y + 1, z + 1, c)
    d.box(x + 1, y + 1, z, x + 1, y + 1, z + 1, f"white_concrete_stairs[facing=east,half=bottom]")
    d.box(x + 3, y + 2, z, x + 3, y + 2, z + 1, c + "_slab[type=bottom]")


d.box(53, 1, 50, 56, 1, 51, WHITE)
big_shoe(53, 2, 50)
till(54, 1, 60, "north")
d.set(55, 1, 60, TILE)
d.loot(53, 1, 60, "shop", "north")

# ---- Clothes
room(60, 47, 65, 61, 0, "wood", "pink_terracotta", (3, 3))
shopfront("north", 46, 59, 66, 0, "magenta_concrete", (62,), "dress", None, WHITE)
for x, colour in ((60, "yellow"), (65, "light_blue")):
    dummy(x, 1, 48, colour)
dummy(61, 1, 60, "red")
d.box(61, 1, 51, 61, 1, 54, None)
rack(61, 51, 61, 55, 1, ["red", "orange", "yellow", "pink"])
rack(64, 51, 64, 55, 1, ["blue", "cyan", "light_blue", "purple"])
rack(60, 57, 60, 59, 1, ["white", "light_gray", "gray", "black"])
for z in (57, 59, 61):                                              # Fitting rooms
    d.box(64, 1, z, 65, 3, z, "pink_concrete")
for z in (58, 60):
    d.box(64, 1, z, 64, 2, z, "white_wool" if z == 58 else None)
    d.set(65, 1, z, "pink_wool_stairs[facing=east,half=bottom]")
till(62, 1, 57, "north")
d.loot(63, 1, 61, "shop", "north")

# ---- Hairdresser
room(67, 47, 72, 54, 0, check("black_concrete", "white_concrete"), WHITE, (3, 2))
partition(67, 55, 81, 55, 0)
shopfront("north", 46, 66, 73, 0, "cyan_concrete", (69,), "scissors", None, WHITE)
for y in range(1, 5):                                               # The pole
    d.set(66, y, 45, "red_concrete" if y % 2 else "white_concrete")
for z in (49, 51, 53):
    d.set(72, 1, z, TILE)
    d.set(72, 2, z, "light_blue_stained_glass_pane[east=false,north=true,south=true,west=false]")
    d.set(71, 1, z, "red_wool_stairs[facing=west,half=bottom]")
    bits(72, 2, z + 1, ["pink", "white", "purple"]) if z < 53 else None
    d.set(72, 1, z + 1, TILE) if z < 53 else None
for z in (51, 53):
    d.set(67, 1, z, "smooth_quartz_stairs[facing=west,half=bottom]")
    d.set(67, 3, z, "cauldron")
basin(67, 1, 49, "east")
d.set(68, 1, 54, "smooth_quartz")
bits(68, 2, 54)
d.loot(69, 1, 54, "home", "north")

# ---- Toilets
d.box(74, 0, 47, 75, 0, 55, GREY)
d.box(74, 1, 46, 75, 4, 46, "air")
d.box(74, 5, 46, 75, 5, 46, "blue_concrete")
fill(67, 56, 81, 59, 0, 0, check("light_blue_terracotta", WHITE))
fill(67, 56, 81, 59, 5, 5, WHITE)
d.box(74, 5, 47, 75, 5, 55, WHITE)
d.set(74, 5, 51, LAMP)
hole(74, 55, 75, 55, 0, 3)
for x, z in ((x, z) for x in range(66, 83) for z in range(56, 62)):
    if 9.4 < coil(x, z) <= 10.4 and x < 82 and z < 62:
        d.box(x, 1, z, x, 5, z, "wall")
d.box(74, 1, 57, 75, 4, 59, lambda x, y, z: WHITE if coil(x, z) > 9.6 and z > 57 else None)
for x in (68, 70, 78, 80):
    toilet(x, 1, 59, "north") if coil(x, 60) > 9.6 else toilet(x, 1, 58, "north")
for x in (67, 69, 71, 79, 81):
    for z in (58, 59):
        if coil(x, z) > 9.6 and x not in (67, 81):
            d.box(x, 1, z, x, 3, z, "cyan_terracotta")
for x in (72, 77):
    basin(x, 1, 56, "south")
d.set(75, 5, 57, LAMP)
d.loot(81, 1, 57, "home", "west")

# ================================================================================================ First floor

partition(6, 12, 81, 12, L1)
room(6, 9, 81, 11, L1, "smooth_stone", None)
for x in range(8, 82, 6):
    d.set(x, L1 + 5, 10, LAMP)
for x in (31, 39, 48, 56):
    partition(x, 13, x, 28, L1)
partition(19, 13, 19, 28, L1)
d.clear(32, L1 + 1, 10, 32, L1 + 3, 11)
d.clear(38, L1 + 1, 10, 38, L1 + 3, 11)

# ---- Toys
room(6, 13, 18, 28, L1, lambda x, y, z: ("yellow_concrete", "light_blue_concrete", "white_concrete", "lime_concrete")[(x // 2 + z // 2 * 2) % 4], WHITE, (4, 4))
shopfront("south", 29, 6, 19, L1, "yellow_concrete", (11,), "bear")
for a in range(6, 20):
    d.set(a, L1 + 5, 29, ("red_concrete", "yellow_concrete", "blue_concrete", "lime_concrete")[a % 4])


def bear(x, y, z, colour="brown"):
    """A teddy as big as a wardrobe, sitting, its face to the south."""
    w, st = f"{colour}_wool", lambda f, t=False: stairs(f"{colour}_wool", f, t)
    d.box(x, y, z, x + 3, y + 1, z + 1, w)                          # Body
    d.box(x + 1, y, z + 1, x + 2, y + 1, z + 1, "white_wool")
    d.box(x, y, z + 2, x, y, z + 2, st("north"))                    # Feet
    d.box(x + 3, y, z + 2, x + 3, y, z + 2, st("north"))
    d.box(x, y + 2, z, x + 3, y + 3, z + 1, w)                      # Head
    d.set(x + 1, y + 2, z + 2, f"{colour}_wool_slab[type=top]")
    d.set(x + 2, y + 2, z + 2, f"{colour}_wool_slab[type=top]")
    d.set(x, y + 3, z + 1, "black_wool")
    d.set(x + 3, y + 3, z + 1, "black_wool")
    d.set(x, y + 4, z, f"{colour}_wool_slab[type=bottom]")
    d.set(x + 3, y + 4, z, f"{colour}_wool_slab[type=bottom]")


bear(14, 7, 25)
for x, z in ((8, 27), (7, 27), (9, 27)):
    d.set(x, 7, z, "copper_golem_statue[copper_golem_pose=standing,facing=south]" if x != 8 else "copper_golem_statue[copper_golem_pose=star,facing=south]")
# A railway round the shop, a train of blocks on it
for x in range(7, 18):
    d.set(x, 7, 14, "rail[shape=east_west]")
    d.set(x, 7, 23, "rail[shape=east_west]")
for z in range(15, 23):
    d.set(6, 7, z, "rail[shape=north_south]")
    d.set(18, 7, z, "rail[shape=north_south]")
for x, z, shape in ((6, 14, "south_east"), (18, 14, "south_west"), (6, 23, "north_east"), (18, 23, "north_west")):
    d.set(x, 7, z, f"rail[shape={shape}]")
d.set(6, 7, 17, "red_concrete")
d.set(6, 8, 17, "red_concrete_slab[type=bottom]")
d.set(6, 7, 16, "black_concrete")
d.set(6, 8, 16, POST)
d.set(6, 7, 18, "yellow_concrete_slab[type=bottom]")
d.set(6, 7, 19, "lime_concrete_slab[type=bottom]")
for x, z, h, colour in ((9, 17, 3, "red"), (12, 17, 3, "blue"), (9, 20, 3, "yellow"), (12, 20, 3, "lime")):    # A castle of bricks
    d.box(x, 7, z, x, 6 + h, z, colour + "_concrete")
    d.set(x, 7 + h, z, colour + "_concrete_slab[type=bottom]")
for x in (10, 11):
    d.box(x, 7, 17, x, 8, 17, "white_concrete")
    d.set(x, 7, 20, None)
    d.set(x, 9, 20, "orange_concrete")
d.box(9, 7, 18, 9, 8, 19, "orange_concrete")
d.box(12, 7, 18, 12, 8, 19, "magenta_concrete")
shelves(6, 13, 18, 13, 7, 3, ["red_concrete", "wood_slab[type=top]", "yellow_concrete", "lime_concrete", "wood_slab[type=top]", "light_blue_concrete", "magenta_concrete", "slime_block"])
d.box(15, 7, 17, 16, 7, 19, "wood_slab[type=top]")                  # Dolls' house
d.box(15, 8, 17, 16, 9, 18, "pink_concrete")
d.box(15, 8, 18, 15, 8, 18, "white_stained_glass")
d.box(15, 10, 17, 16, 10, 17, "red_wool_stairs[facing=south,half=bottom]")
d.box(15, 10, 18, 16, 10, 18, "red_wool_stairs[facing=north,half=bottom]")
till(8, 7, 25, "south")
d.loot(18, 7, 25, "shop", "west")
d.loot(7, 7, 21, "shop", "east")
d.clear(12, 7, 12, 12, 9, 13)
doorway(12, 12, L1, "south", open=True)

# ---- Sports
room(20, 13, 30, 28, L1, "lime_terracotta", WHITE, (4, 4))
fill(21, 14, 29, 22, L1, L1, "green_concrete")
d.walls(21, L1, 14, 29, L1, 22, "white_concrete")
d.box(25, L1, 14, 25, L1, 22, "white_concrete")
shopfront("south", 29, 19, 31, L1, "blue_concrete", (27,), "ball", 27.5, "white_concrete")
d.box(20, 7, 16, 20, 9, 16, "white_concrete")                       # Goals
d.box(20, 7, 20, 20, 9, 20, "white_concrete")
d.box(20, 9, 16, 20, 9, 20, "white_concrete")
d.box(20, 7, 17, 20, 8, 19, "white_stained_glass_pane")
d.set(23, 7, 18, "white_wool")                                      # Ball
d.box(30, 7, 18, 30, 9, 18, "light_gray_concrete")                   # Basket
d.box(30, 10, 17, 30, 10, 19, "white_concrete")
d.set(29, 9, 18, "copper_grate")
for y in range(7, 11):                                              # Climbing wall
    for x in range(21, 30):
        d.set(x, y, 13, "stone" if (x + y) % 3 else "andesite")
        if (x * 5 + y * 3) % 4 == 0:
            d.set(x, y, 14, ["crimson", "warped", "birch", "cherry"][(x + y) % 4] + "_button[face=wall,facing=south,powered=false]")
d.set(25, 7, 14, "ladder[facing=south]")
d.box(25, 8, 14, 25, 9, 14, "ladder[facing=south]")
for x, colour in ((21, "red"), (23, "yellow")):                      # Canoes hang from the ceiling
    d.box(x, 10, 24, x, 10, 27, colour + "_concrete_slab[type=top]")
    d.set(x, 10, 23, f"{colour}_concrete_stairs[facing=south,half=top]")
    d.set(x, 10, 28, f"{colour}_concrete_stairs[facing=north,half=top]")
rack(21, 25, 23, 25, 7, ["red", "white", "blue", "yellow"])
d.box(20, 7, 27, 24, 7, 27, "white_concrete")
for x in (20, 21, 23, 24):
    bits(x, 8, 27, ["red", "yellow", "white", "lime"])
d.box(30, 7, 22, 30, 7, 25, "gray_wool")
for z in (22, 24):                                                  # Weights
    d.set(30, 8, z, "iron_bars[east=true,north=false,south=false,west=true]")
    d.set(29, 7, z, "polished_blackstone_slab[type=bottom]")
till(26, 7, 25, "south")
d.loot(30, 7, 27, "shop", "west")
d.box(20, 7, 22, 20, 8, 23, "barrel[facing=east]")

# ---- Sweets
room(32, 13, 38, 28, L1, check("pink_concrete", "white_concrete"), "pink_wool", (3, 4))
ringfront(31, 39, L1, "pink_concrete", (37, 38), "sweet", WHITE)
picture("south", 24, 37.5, 9, ICONS["sweet"], 1)
for x, z, colour in ((34, 22, "red"), (36, 17, "lime"), (33, 16, "light_blue")):       # Lollipops taller than you
    d.box(x, 7, z, x, 8, z, "quartz_pillar[axis=y]")
    d.set(x, 9, z, colour + "_concrete")
    d.set(x, 10, z, colour + "_concrete_slab[type=bottom]")
    for a, b in ((-1, 0), (1, 0)):
        d.set(x + a, 9, z + b, "white_concrete")
for x, z in ((32, 13), (38, 13)):                                   # Sugar canes
    for y in range(7, 11):
        d.set(x, y, z, "red_concrete" if y % 2 else "white_concrete")
d.box(33, 7, 13, 37, 7, 13, "pink_concrete")
d.box(33, 9, 13, 37, 9, 13, "pink_concrete_slab[type=top]")
for x in range(33, 38):
    bits(x, 8, 13)
    bits(x, 10, 13, n=3)
for z in range(16, 23):
    d.set(38, 7, z, ["magenta_wool", "yellow_wool", "lime_wool", "orange_wool", "light_blue_wool"][z % 5])
    if z % 2:
        bits(38, 8, z)
d.set(35, 7, 25, "pink_concrete")
d.set(35, 8, 25, "red_stained_glass")
d.set(35, 9, 25, "pink_concrete_slab[type=bottom]")
till(34, 7, 19, "east")
d.set(34, 7, 20, "pink_concrete")
d.set(34, 8, 20, "cake[bites=0]")
d.loot(32, 7, 19, "kitchen", "east")

# ---- Pets
room(40, 13, 47, 22, L1, "light_blue_terracotta", WHITE, (3, 3))
ringfront(39, 48, L1, "light_blue_concrete", (43, 44), "paw")
d.box(40, 7, 13, 47, 10, 14, "light_blue_concrete")                 # A wall of tanks
for a in (41, 44):
    d.box(a, 8, 13, a + 2, 9, 13, "water")
    d.box(a, 7, 13, a + 2, 7, 13, ("sand", "gravel")[a == 44])
    for x in range(a, a + 3):
        d.set(x, 8, 13, ("tube_coral[waterlogged=true]", "seagrass", "fire_coral[waterlogged=true]", "brain_coral[waterlogged=true]", "horn_coral[waterlogged=true]", "seagrass")[(x - 41) % 6])
    d.box(a, 8, 14, a + 2, 9, 14, GLASS)
for x, z, bed in ((40, 16, "hay_block[axis=y]"), (40, 18, "hay_block[axis=y]"), (40, 20, "white_wool")):     # Hutches, all their gates open
    d.set(x, 7, z, bed)
    d.set(x, 7, z + 1, bed)
    d.set(x, 8, z, "wood_trapdoor[facing=east,half=bottom,open=true]")
    d.set(x, 9, z, "wood_slab[type=bottom]")
    d.set(x, 9, z + 1, "wood_slab[type=bottom]")
d.box(46, 7, 16, 47, 10, 18, lambda x, y, z: BARS if x == 46 or z in (16, 18) else None)                    # The aviary
d.set(47, 7, 17, "grass_block")
d.box(47, 8, 17, 47, 9, 17, "wood_fence")
d.set(47, 10, 17, "wood_leaves[persistent=true]")
d.set(46, 7, 17, None)
d.set(46, 8, 17, None)
d.box(46, 7, 20, 47, 8, 21, "tinted_glass")                         # Something lived in here that liked it warm
d.set(47, 7, 21, "sand")
d.set(47, 8, 21, "cactus")
for x, colour in ((42, "red"), (45, "blue")):                       # Baskets
    d.set(x, 7, 20, colour + "_wool_slab[type=bottom]")
till(43, 7, 16, "south")
d.set(44, 7, 16, TILE)
d.set(44, 8, 16, "turtle_egg[eggs=3,hatch=0]")
d.loot(45, 7, 15, "shop", "south")

# ---- Jeweller, with a strongroom nobody had time to lock
room(49, 13, 55, 28, L1, "blue_terracotta", "blue_concrete", (3, 3))
ringfront(48, 56, L1, "blue_concrete", (49, 50), "gem", "black_concrete")
partition(49, 16, 55, 16, L1, "blue_concrete")
for x, z in ((52, 21), (52, 19), (50, 18), (54, 19), (54, 21)):
    d.set(x, 7, z, "polished_blackstone")
    d.set(x, 8, z, ("amethyst_cluster[facing=up]", "light_weighted_pressure_plate", "small_amethyst_bud[facing=up]", "yellow_candle[candles=3,lit=false]", "light_blue_candle[candles=4,lit=false]")[(x + z) % 5])
for z in (18, 20, 22):
    d.set(55, 8, z, "gold_block" if z == 20 else "polished_blackstone")
    d.set(54, 8, z, "light_blue_stained_glass_pane[east=false,north=true,south=true,west=false]") if z != 21 else None
fill(49, 13, 55, 15, L1, L1, "iron_block")
d.box(49, 7, 13, 55, 10, 13, "iron_block")
d.box(49, 7, 14, 49, 10, 15, "iron_block")
d.box(52, 7, 16, 52, 8, 16, "air")
d.box(51, 7, 16, 53, 10, 16, lambda x, y, z: "iron_block" if x != 52 or y > 8 else None)
d.box(53, 7, 17, 53, 9, 17, "iron_block")                           # Its door, swung aside
d.set(53, 8, 18, "tripwire_hook[facing=south,attached=false]")
for x in (50, 51, 53, 54):
    for y in (8, 9):
        d.set(x, y, 13, "dropper[facing=south]" if (x + y) % 3 else "barrel[facing=south,open=true]")
d.loot(52, 7, 14, "treasure", "south")
d.set(54, 7, 14, "gold_block")
d.set(55, 7, 14, "raw_gold_block")

# ---- Department store, above: ladies, bedding, and the bride
room(57, 13, 81, 28, L1, "white_terracotta", WHITE, (5, 4))
fill(67, 13, 70, 28, L1, L1, "purple_terracotta")
fill(57, 25, 81, 26, L1, L1, "purple_terracotta")
shopfront("south", 29, 56, 81, L1, "purple_concrete", (61, 76), None, None, "purple_concrete", wide=3)
picture("south", 29, 69, 9, ("Y.YYY.Y", "YYY.YYY", "Y.YYY.Y"))
escalator(68, 1, 21, "north", colour="polished_andesite")
for z in range(16, 22):
    d.set(67, 7, z, PANE)
    d.set(70, 7, z, PANE)
d.box(67, 7, 22, 70, 7, 22, PANE)
for x, z, colour in ((74, 14, "light_blue"), (77, 14, "pink"), (80, 14, "white"), (74, 18, "lime"), (80, 18, "gray")):    # Show beds
    d.bed(x, 7, z + 1, "north", colour)
    d.set(x - 1, 7, z, "wood")
    d.set(x - 1, 8, z, "white_candle[candles=1,lit=false]")
for x in (77, 78):                                                  # Two of them pushed together behind a wall of mattresses
    d.bed(x, 7, 19, "north", "red" if x == 77 else "orange")
d.box(76, 7, 20, 79, 8, 20, "white_wool")
d.set(76, 7, 18, "white_wool")
d.set(77, 7, 20, None)
d.set(77, 8, 20, None)
d.loot(79, 7, 18, "home", "south")
rack(58, 16, 58, 20, 7, ["red", "pink", "magenta", "purple"])
rack(61, 16, 61, 20, 7, ["yellow", "lime", "green", "cyan"])
rack(64, 16, 64, 20, 7, ["blue", "light_blue", "white", "gray"])
for x, z, colour in ((58, 27, "white"), (65, 27, "yellow"), (72, 27, "cyan"), (80, 27, "red"), (64, 23, "orange"), (59, 23, "purple")):
    dummy(x, 7, z, colour)
d.box(57, 7, 13, 61, 7, 13, "white_concrete")                        # The bride on her platform
dummy(59, 8, 13, "white", "diorite")
d.set(59, 7, 14, "white_wool_stairs[facing=north,half=bottom]")
d.set(58, 7, 14, "white_wool_stairs[facing=north,half=bottom]")
d.set(60, 7, 14, "white_wool_stairs[facing=north,half=bottom]")
d.box(57, 8, 13, 57, 10, 13, "pink_wool")
d.box(61, 8, 13, 61, 10, 13, "pink_wool")
till(72, 7, 23, "south")
d.loot(57, 7, 22, "shop", "east")
d.loot(73, 7, 27, "shop", "north")
doorway(66, 12, L1, "south", open=True)

# ---- Bookshop, above: the reading room
for x1, z1, x2, z2 in ((12, 47, 18, 54), (6, 55, 18, 65)):
    room(x1, z1, x2, z2, L1, "wood", "white_terracotta", (4, 3))
d.clear(17, 6, 56, 18, 11, 60)
d.box(17, 11, 55, 18, 11, 60, "white_terracotta")
d.box(16, 7, 56, 16, 7, 61, "wood_fence")
d.box(17, 7, 61, 18, 7, 61, "wood_fence")
partition(11, 47, 11, 54, L1, "bookshelf")
partition(6, 54, 11, 54, L1, "bookshelf")
partition(19, 47, 19, 65, L1, "bookshelf")
shopfront("north", 46, 11, 19, L1, "blue_concrete", (14,), "book", None, "wood")
d.set(11, 7, 46, "blue_concrete")
for x, z in ((x, z) for x in range(4, 14) for z in range(58, 69)):
    if math.hypot(x - 8.5, z - 63.5) < 4.6:
        d.clear(x, 7, z, x, 11, z)
        d.set(x, 6, z, "blue_terracotta")
        if math.hypot(x - 8.5, z - 63.5) > 3.4 and z > 63 and x != 8 and x != 9:
            d.set(x, 7, z, stairs("wood", "south" if z > 65 else "west" if x < 8 else "east"))
d.cylinder(8.5, 12, 63.5, 4.6, 12, "floor")
d.box(8, 7, 63, 9, 7, 64, "wood")
d.set(8, 8, 63, "lectern[facing=north]")
d.set(9, 8, 64, "white_candle[candles=2,lit=false]")
d.box(8, 11, 63, 9, 11, 63, LAMP)
for z in (57, 60, 63):
    d.box(12, 7, z, 14, 8, z, "bookshelf")
    d.set(12, 9, z, "potted_fern")
d.box(18, 7, 48, 18, 9, 53, "bookshelf")
d.box(14, 7, 65, 18, 9, 65, None)
d.loot(18, 7, 64, "books", "west")
d.loot(12, 7, 53, "books", "east")
bench(14, 51, 14, 52, 7, "east", "green_wool")
table(16, 7, 51)

# ---- Electronics: a wall of dark screens
room(20, 47, 34, 56, L1, "gray_concrete", BLACK, (3, 3))
partition(20, 57, 34, 57, L1)
shopfront("north", 46, 19, 32, L1, "black_concrete", (26,), ("KKKKKKK", "KCGYORK", "KKKKKKK"), None, "black_concrete")
for y in range(7, 11):
    for x in range(20, 35):
        d.set(x, y, 57, WHITE)
        d.set(x, y, 56, "black_stained_glass_pane" if x % 5 and y > 7 else "gray_concrete")
d.box(20, 7, 47, 20, 9, 55, lambda x, y, z: ("black_concrete", "light_gray_concrete", "wood_slab[type=top]", "note_block", "jukebox")[(y * 2 + z) % 5])
for z in (49, 52):
    d.box(23, 7, z, 26, 7, z, TILE)
    d.box(29, 7, z, 32, 7, z, TILE)
    for x in (23, 25, 30, 32):
        screen(x, 8, z, "south")
    for x in (24, 26, 29, 31):
        d.set(x, 8, z, "polished_blackstone_button[face=floor,facing=north,powered=false]")
till(33, 7, 54, "north")
d.set(34, 7, 54, TILE)
d.loot(34, 7, 55, "shop", "west")
for x, z in SHELL:
    if 32 <= x <= 35 and 46 <= z <= 49:
        d.box(x, 7, z, x, 10, z, GLASS)
        d.set(x, 11, z, "black_concrete")

# ---- Photographer, in the red light behind
room(20, 58, 34, 65, L1, "gray_wool", "gray_concrete", (4, 3))
for z in range(51, 63):
    d.box(35, 7, z, 35, 10, z, GLASS if z % 4 else "orange_concrete")
    d.set(35, 11, z, "orange_concrete")
d.box(35, 7, 59, 35, 9, 60, "air")
picture("east", 35, 59.5, 9, ICONS["camera"])
d.box(20, 6, 60, 23, 6, 63, "light_blue_wool")                      # A painted sky, and a chair before it
d.box(20, 7, 59, 20, 10, 64, lambda x, y, z: "white_wool" if (y, z) in ((9, 60), (9, 61), (10, 61), (8, 63), (8, 64)) else "light_blue_wool")
seat(21, 7, 62, "east", "red_wool")
d.set(25, 7, 62, POST)
d.set(25, 8, 62, "observer[facing=west,powered=false]")
for z in (59, 65):
    d.box(23, 7, z, 23, 8, z, POST)
    d.set(23, 9, z, LAMP)
partition(27, 61, 27, 65, L1, "black_concrete")                     # Darkroom
partition(28, 61, 31, 61, L1, "black_concrete")
partition(31, 62, 31, 65, L1, "black_concrete")
doorway(29, 61, L1, "south")
d.box(28, 7, 65, 30, 7, 65, "polished_blackstone")
d.set(28, 8, 65, "red_candle[candles=4,lit=false]")
d.set(29, 8, 65, "brewing_stand")
d.box(28, 10, 64, 30, 10, 64, "iron_chain[axis=x]")
d.loot(30, 7, 63, "shop", "west")
till(33, 7, 61, "north")

# ---- Spectacles
for x in (59, 66, 73):
    partition(x, 47, x, 55, L1)
partition(53, 55, 81, 55, L1)
room(53, 47, 58, 54, L1, "white_terracotta", WHITE, (3, 3))
shopfront("north", 46, 55, 59, L1, "light_gray_concrete", (56,), "glasses", 56.5, WHITE)
for x, z in SHELL:
    if 52 <= x <= 55 and 46 <= z <= 49:
        d.box(x, 7, z, x, 10, z, GLASS)
        d.set(x, 11, z, "light_gray_concrete")
d.box(52, 7, 50, 52, 10, 54, lambda x, y, z: GLASS)
d.box(52, 11, 50, 52, 11, 54, "light_gray_concrete")
d.set(55, 7, 53, "gray_wool_stairs[facing=south,half=bottom]")
d.set(54, 7, 53, "iron_block")
d.set(54, 8, 53, "observer[facing=east,powered=false]")
d.box(58, 7, 48, 58, 7, 53, TILE)                                   # Frames on lit shelves; the letters shrink on the wall
for z in range(48, 54):
    d.set(58, 8, z, "tripwire_hook[facing=west,attached=false]")
    d.set(58, 9, z, "light_blue_stained_glass_pane[east=false,north=true,south=true,west=false]")
d.box(55, 7, 54, 57, 10, 54, WHITE)
d.set(56, 10, 54, "black_concrete")
d.set(55, 9, 54, "gray_concrete")
d.set(57, 9, 54, "gray_concrete")
d.loot(53, 7, 54, "shop", "north")

# ---- Travel agency: a globe and a window full of sea
room(60, 47, 65, 54, L1, "yellow_terracotta", "light_blue_concrete", (3, 3))
shopfront("north", 46, 59, 66, L1, "light_blue_concrete", (62,), "globe", None, WHITE)
d.box(60, 7, 54, 65, 10, 54, lambda x, y, z: "light_blue_concrete" if y > 8 else "blue_concrete" if y == 8 else "yellow_concrete")
d.set(64, 10, 54, "yellow_concrete")
d.set(61, 8, 54, "white_concrete")
d.set(61, 9, 54, "white_concrete")
d.box(60, 7, 49, 60, 7, 51, "wood")
d.box(61, 7, 49, 61, 7, 51, None)
for x, z in ((60, 48),):
    d.set(x, 7, z, "quartz_block")
for x, y, z in ((64, 8, 49), (65, 8, 49), (64, 8, 50), (65, 8, 50), (64, 9, 49), (65, 9, 49), (64, 9, 50), (65, 9, 50)):   # The globe
    d.set(x, y, z, "blue_wool" if (x + y + z) % 3 else "lime_wool")
d.box(64, 7, 49, 65, 7, 50, "wood_slab[type=top]")
d.set(60, 8, 50, "lectern[facing=east]")
d.set(60, 8, 49, "potted_bamboo")
seat(61, 7, 50, "west", "blue_wool")
d.set(65, 7, 53, "brown_wool")                                      # Somebody's packed suitcases
d.set(64, 7, 53, "red_wool_slab[type=bottom]")
d.loot(60, 7, 53, "home", "east")

# ---- Model railways: the whole city in small, with a line running round it
room(67, 47, 72, 54, L1, "spruce_planks", "light_blue_concrete", (3, 3))
shopfront("north", 46, 66, 73, L1, "green_concrete", (71,), "train", 71.5, "spruce_planks")
d.box(67, 7, 48, 70, 7, 53, "spruce_planks")
d.box(67, 8, 48, 70, 8, 53, "green_carpet")
for x in (67, 68, 69, 70):
    for z in (48, 53):
        d.set(x, 8, z, "rail[shape=east_west]")
for z in range(49, 53):
    d.set(67, 8, z, "rail[shape=north_south]")
    d.set(70, 8, z, "rail[shape=north_south]")
for x, z, shape in ((67, 48, "south_east"), (70, 48, "south_west"), (67, 53, "north_east"), (70, 53, "north_west")):
    d.set(x, 8, z, f"rail[shape={shape}]")
for x, z, tiny in ((68, 49, "brick_wall"), (69, 49, "stone_brick_wall"), (68, 50, "sandstone_wall"), (69, 50, "gray_candle[candles=4,lit=false]"), (68, 51, "white_candle[candles=3,lit=false]"),
                   (69, 51, "decorated_pot[cracked=false,facing=north]"), (68, 52, "potted_azalea_bush"), (69, 52, "brown_candle[candles=2,lit=false]")):
    d.set(x, 8, z, tiny)
shelves(72, 48, 72, 53, 7, 3, ["wood_slab[type=top]", "red_concrete", "wood_slab[type=top]", "green_concrete", "blue_concrete", "wood_slab[type=top]"])
d.loot(71, 7, 54, "shop", "north")

# ---- Toilets again, and the passage to the back rooms
d.box(74, 7, 46, 75, 10, 46, "air")
d.box(74, 11, 46, 75, 11, 46, "blue_concrete")
fill(74, 47, 75, 55, L1, L1, GREY)
hole(74, 55, 75, 55, L1, 3)
fill(68, 56, 81, 59, L1, L1, check("pink_terracotta", WHITE))
fill(68, 56, 81, 59, L1 + 5, L1 + 5, WHITE)
partition(68, 56, 68, 65, L1)
for level in (L1, L2):
    for x, z in ((x, z) for x in range(66, 83) for z in range(56, 66)):
        if 9.4 < coil(x, z) <= 10.4 and x < 82:
            d.box(x, level + 1, z, x, level + 5, z, "wall")
for x in (70, 78, 80):
    toilet(x, 7, 58, "north")
for x in (71, 79):
    d.box(x, 7, 58, x, 9, 59, "pink_concrete")
for x in (73, 77):
    basin(x, 7, 56, "south")
    d.set(x, 9, 55, "light_blue_stained_glass")
d.loot(81, 7, 57, "medical", "west")

# ---- Furniture: four little rooms without ceilings, and the people who moved in
room(53, 56, 67, 65, L1, "floor", WHITE, (4, 3))
for z in range(55, 63):
    d.box(52, 7, z, 52, 10, z, GLASS if z % 4 else "red_concrete")
    d.set(52, 11, z, "red_concrete")
d.box(52, 7, 59, 52, 9, 60, "air")
picture("west", 52, 59.5, 9, ICONS["sofa"])
d.box(58, 7, 56, 58, 9, 58, "white_terracotta")
d.box(63, 7, 56, 63, 9, 58, "white_terracotta")
d.box(60, 7, 62, 60, 9, 65, "light_blue_terracotta")
fill(53, 56, 57, 58, L1, L1, "red_terracotta")                      # Sitting room
bench(54, 56, 56, 56, 7, "south", "red_wool")
seat(57, 7, 57, "west", "red_wool")
d.set(55, 7, 58, "wood_slab[type=bottom]")
d.set(53, 7, 56, "bookshelf")
d.set(53, 8, 56, "potted_fern")
fill(59, 56, 62, 58, L1, L1, "yellow_terracotta")                   # Kitchen
for x, thing in zip(range(59, 63), ("smoker[facing=south,lit=false]", TILE, "water_cauldron[level=1]", "barrel[facing=south]")):
    d.set(x, 7, 56, thing)
table(61, 7, 58, "white_carpet")
d.box(59, 9, 56, 62, 9, 56, "wood_slab[type=top]")
fill(64, 56, 67, 58, L1, L1, "light_blue_wool")                     # Nursery
d.bed(66, 7, 56, "east", "yellow")
d.set(64, 7, 56, "yellow_concrete")
d.set(64, 8, 56, "sniffer_egg[hatch=0]")
d.walls(61, 7, 62, 67, 7, 65, None)
d.bed(62, 7, 64, "south", "blue")                                   # Bedroom, now a dormitory for five behind wardrobes
d.bed(64, 7, 64, "south", "white")
d.bed(66, 7, 64, "south", "green")
d.box(61, 7, 61, 63, 8, 61, "wood")
d.box(65, 7, 61, 67, 8, 61, "barrel[facing=south]")
d.set(63, 7, 65, "crafting_table")
d.loot(65, 7, 65, "home", "north")
d.set(61, 7, 65, "white_candle[candles=4,lit=false]")
bench(54, 65, 57, 65, 7, "north", "blue_wool")
table(56, 7, 63, "red_candle[candles=1,lit=false]")
seat(55, 7, 63, "east")
till(54, 7, 61, "west")

# ================================================================================================ Second floor

# ---- Cinema: the great hall
RED = "red_concrete"
d.box(6, 12, 9, 19, 12, 28, "red_wool")
for z in range(12, 29):                                             # Padded walls between gilded ribs
    d.box(6, 13, z, 6, 25, z, None)
rows = 6
for z in range(16, 29):
    k = min((z - 16) // 2, 5)
    for x in range(6, 18):
        if x < 17:
            d.box(x, 12, z, x, 12 + k, z, "red_wool" if x > 14 else "gray_wool")
        else:
            d.box(x, 12, z, x, 13 + k, z, "black_concrete")
for k in range(rows):
    z = 17 + 2 * k
    for x in range(6, 15):
        if (x * 7 + z * 3) % 11:
            seat(x, 13 + k, z, "north", "red_wool")
    if k:
        d.box(15, 12 + k, 15 + 2 * k, 16, 12 + k, 15 + 2 * k, stairs("red_wool", "south"))
d.box(6, 13, 11, 19, 25, 11, "black_concrete")                      # The screen
d.box(8, 14, 11, 17, 20, 11, "white_concrete")
d.box(8, 12, 13, 17, 12, 13, "black_concrete")
for x in (7, 8, 17, 18):                                            # Curtain, and pelmet
    d.box(x, 13, 12, x, 21, 12, "red_wool")
d.box(6, 22, 12, 19, 23, 12, "red_wool")
d.box(6, 21, 12, 19, 21, 12, lambda x, y, z: "yellow_wool" if x % 2 else "red_wool")
d.box(6, 24, 12, 19, 24, 12, "orange_wool")
doorway(6, 11, L2, "north")                                         # A little door in the dark beside it...
fill(6, 9, 19, 10, L2, L2, "spruce_planks")
d.box(6, 17, 9, 19, 17, 10, "spruce_planks")
d.bed(9, 13, 10, "west", "cyan")                                    # ...and the home behind the pictures
d.bed(12, 13, 10, "west", "purple")
d.set(9, 13, 9, "white_wool_slab[type=bottom]")
d.box(14, 13, 9, 15, 13, 9, "bookshelf")
d.set(14, 14, 9, "white_candle[candles=4,lit=false]")
d.set(15, 14, 9, "potted_dead_bush")
d.set(17, 13, 9, "smoker[facing=south,lit=false]")
d.box(18, 13, 9, 19, 14, 9, "barrel[facing=south]")
d.loot(19, 13, 10, "treasure", "west")
d.loot(12, 13, 9, "home", "south")
d.set(16, 13, 10, "red_wool_slab[type=bottom]")
for z in (14, 19, 24):                                              # Lamps in brackets
    for x in (6, 19):
        d.set(x, 21, z, LAMP)
        d.set(x, 20, z, stairs("trim", "west" if x == 6 else "east", top=True))
for z in range(13, 29):                                             # Hangings between them
    if z not in (14, 19, 24):
        low = 17 if z < 20 else 21
        d.box(6, low, z, 6, 25, z, "purple_wool" if z % 5 in (1, 2) else "red_wool")
        if z < 26:
            d.box(19, low, z, 19, 25, z, "purple_wool" if z % 5 in (1, 2) else "red_wool")
d.box(9, 27, 13, 16, 27, 24, lambda x, y, z: LAMP if x % 3 == 0 and z % 4 == 0 else "black_concrete")
fill(18, 12, 19, 24, L2, L2, "red_wool")                            # The way in, below the seats
d.box(18, 13, 25, 19, 17, 28, "black_concrete")
d.box(20, 13, 22, 20, 15, 23, "air")
d.box(20, 16, 22, 20, 16, 23, "trim")
# Projection room, reached over the roof
d.box(9, 21, 26, 19, 21, 28, "spruce_planks")
d.box(9, 22, 25, 19, 25, 25, "black_concrete")
d.box(9, 22, 26, 9, 25, 28, "black_concrete")
d.box(9, 21, 25, 19, 21, 25, "black_concrete")
d.box(9, 26, 25, 19, 26, 28, "black_concrete")
for x in (11, 14):
    d.set(x, 23, 25, GLASS)
    d.set(x, 22, 26, "iron_block")
    d.set(x, 23, 26, "observer[facing=north,powered=false]")
    d.set(x, 24, 26, "hopper[facing=down]")
d.box(17, 22, 28, 19, 23, 28, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_2_occupied=true]")
d.set(16, 22, 28, "stonecutter[facing=north]")
d.loot(10, 22, 28, "tools", "north")
d.flight(23, 19, 27, "west", 3, 1, "trim", "trim")
d.clear(20, 22, 27, 20, 23, 27)
doorway(20, 27, 21, "west")

# ---- The small hall, the attic of films, and the pantry
d.box(21, 12, 9, 30, 12, 19, "blue_wool")
d.box(31, 13, 9, 31, 21, 19, "black_concrete")
d.box(21, 13, 9, 30, 21, 9, "black_concrete")
d.box(22, 14, 9, 29, 18, 9, "white_concrete")
for z in (13, 15, 17):
    for x in list(range(21, 25)) + list(range(27, 31)):
        if (x + z) % 7:
            seat(x, 13, z, "north", "blue_wool")
for x in (21, 30):
    d.box(x, 13, 10, x, 19, 10, "blue_wool")
d.box(25, 13, 20, 26, 15, 20, "air")
d.box(25, 21, 14, 26, 21, 14, LAMP)
d.box(32, 12, 13, 38, 12, 19, "smooth_stone")
d.box(32, 18, 13, 38, 18, 19, "spruce_planks")
d.box(33, 13, 12, 37, 14, 12, "wall")
doorway(35, 12, L2, "north", 1)
for x in (32, 33, 34):
    d.box(x, 13, 19, x, 14, 19, "barrel[facing=north]")
d.box(38, 13, 13, 38, 14, 16, "white_wool")
d.loot(38, 13, 19, "warehouse", "west")
d.box(36, 13, 20, 36, 14, 20, "air")
doorway(36, 20, L2, "south", 1)
d.set(35, 17, 16, LAMP)
d.box(39, 19, 16, 39, 20, 17, "air")
doorway(39, 16, ROOF, "west", 2)
d.box(38, 19, 13, 38, 20, 14, "chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_3_occupied=true]")
d.box(32, 19, 19, 34, 21, 19, "bookshelf")
d.set(32, 19, 14, "jukebox")
d.loot(32, 19, 16, "books", "east")

# ---- Foyer
room(21, 21, 38, 28, L2, RED.replace("concrete", "wool"), "black_concrete", (4, 3))
for x, z in SHELL:
    if 20 <= x <= 39 and z <= 29:
        pillar = z == 29 and x in (20, 25, 30) or z < 29 and x in (32, 39)
        for y in range(1, 6):
            d.set(x, L2 + y, z, "yellow_concrete" if y == 5 else "accent" if pillar else None)
        if not pillar:
            d.clear(x, 13, z, x, 16, z)
picture("south", 29, 26, 15, ICONS["film"])
d.box(22, 13, 27, 24, 13, 27, "red_concrete")                        # Popcorn
d.set(22, 14, 27, "yellow_stained_glass")
d.set(22, 15, 27, "red_wool_slab[type=bottom]")
d.set(23, 14, 27, "white_candle[candles=4,lit=false]")
d.set(24, 14, 27, "lectern[facing=west]")
for z in (24, 26):
    d.box(31, 13, z, 33, 13, z, "trim_wall")
d.box(34, 13, 23, 36, 15, 23, None)
d.box(28, 13, 25, 30, 13, 26, "black_concrete")                      # Tickets
d.set(29, 13, 25, None)
d.set(28, 14, 26, "lectern[facing=south]")
partition(39, 21, 39, 28, L2)
for a, name in ((29, "heart"),):
    for i, row in enumerate(POSTERS[name][:8:2]):
        for j, dot in enumerate(row[::2]):
            d.set(a + j, 16 - i, 20, INK[dot])
d.loot(38, 13, 22, "shop", "west")
bench(38, 24, 38, 27, 13, "west", "red_wool")

# ---- Food court
partition(39, 9, 39, 20, L2, "wall")
room(40, 9, 70, 28, L2, lambda x, y, z: "white_terracotta" if (x + z) % 4 and (x - z) % 4 else "orange_terracotta", None)
for x in range(42, 70, 6):                                          # Skylights
    for z in (15, 19):
        if (x, z) not in SHELL and far(x, z) > 17:
            d.box(x, 18, z, x + 2, 18, z + 1, GLASS)
            d.walls(x - 1, 19, z - 1, x + 3, 19, z + 2, "trim_slab[type=bottom]")
for x, z in SHELL:
    if 40 <= x <= 71 and z <= 29:
        pillar = x % 5 == 1
        for y in range(1, 6):
            if y < 5 and not pillar:
                d.clear(x, L2 + y, z, x, L2 + y, z)
            else:
                d.set(x, L2 + y, z, "trim" if y == 5 else "accent")
        if x == 71:
            d.box(x, 13, z, x, 17, z, "accent")
STALLS = [(40, "red", "white", ("noodles",)), (46, "green", "white", ("pizza",)), (52, "orange", "yellow", ("burger",)), (58, "pink", "white", ("ice",)), (64, "lime", "yellow", ("juice",))]
SIGNS = {"noodles": ("W.W.W.", "WWWWWW", ".RRRR."), "pizza": ("YYYYY", ".YRY.", "..Y.."), "burger": (".OOO.", "GRGRG", "OOOOO"), "ice": (".PCP.", ".OOO.", "..O.."), "juice": ("..GG.", ".OOO.", ".OOO.")}
for a, one, two, (what,) in STALLS:
    b = a + 5
    d.box(b, 13, 9, b, 16, 12, WHITE) if b < 69 else None
    d.box(a, 13, 12, b - 1, 13, 12, one + "_concrete")
    d.set(b - 1, 13, 12, None)
    d.box(a, 17, 12, b, 17, 12, one + "_concrete")
    for x in range(a, b + 1):
        d.set(x, 16, 13, stairs((one if x % 2 else two) + "_wool", "north"))
    d.box(a, 12, 9, b, 12, 11, "smooth_stone")
    for i, row in enumerate(SIGNS[what]):                           # On the back wall, over the cooks' heads
        for j, dot in enumerate(row):
            if dot in INK:
                d.set(a + j, 17 - i, 9, INK[dot])
    d.set(a, 14, 12, "lectern[facing=south]")
goods = {
    40: ("smoker[facing=south,lit=false]", "cauldron", "smoker[facing=south,lit=false]", "water_cauldron[level=2]", TILE),
    46: ("bricks", "furnace[facing=south,lit=false]", "bricks", TILE, "barrel[facing=south]"),
    52: ("smooth_stone", "smoker[facing=south,lit=false]", "smoker[facing=south,lit=false]", "iron_block", TILE),
    58: ("snow_block", "pink_concrete", "white_concrete", "brown_concrete", "lime_concrete"),
    64: ("melon", "barrel[facing=south]", "orange_wool", "brewing_stand", "composter[level=5]")}
for a, line in goods.items():
    for i, thing in enumerate(line):
        d.set(a + i, 13, 9, thing)
d.set(48, 13, 11, None)
d.set(42, 14, 12, "decorated_pot[cracked=false,facing=south]")
d.set(47, 14, 12, "cake[bites=2]")
d.set(54, 14, 12, "cake[bites=5]")
for x in (60, 61, 62):
    d.set(x, 14, 12, ("pink", "white", "brown")[x - 60] + "_candle[candles=3,lit=false]")
d.set(66, 14, 12, "melon")
d.loot(44, 13, 10, "kitchen", "west")
d.loot(56, 13, 10, "kitchen", "west")
d.loot(68, 13, 10, "kitchen", "west")
d.clear(70, 13, 9, 70, 16, 12)
STOOLS = ["red_wool", "yellow_wool", "blue_wool", "lime_wool"]
for n, (x, z) in enumerate(((42, 16), (47, 17), (52, 16), (57, 17), (62, 16), (67, 17), (59, 21), (64, 21), (69, 21), (61, 25), (66, 25), (42, 20), (50, 20))):
    table(x, 13, z, "white_carpet" if n % 3 else "wood_pressure_plate")
    chair = STOOLS[n % 4]
    seat(x - 1, 13, z, "east", chair)
    if n % 4 != 2:
        seat(x + 1, 13, z, "west", chair)
    if n % 5 == 0:
        d.set(x, 14, z, "cake[bites=4]")
for x, z in ((55, 24), (70, 28), (45, 21)):
    d.set(x, 13, z, "composter[level=5]")
plant(70, 13, 13)
plant(70, 13, 23)

for x in range(40, 71):                                             # Ceiling, leaving the skylights open
    for z in range(13, 29):
        if free(x, z) and d.get(x, 18, z) != GLASS:
            d.set(x, 17, z, LAMP if x % 6 == 5 and z % 4 == 1 else "white_terracotta" if x % 6 != 5 else "orange_terracotta")

# The terrace
for x in range(72, 82):                                             # Windows and a door from the street under glass
    for y in range(13, 18):
        d.set(x, y, 29, GLASS if y < 17 else "trim")
d.box(76, 13, 29, 77, 15, 29, "air")
for x in (75, 78):
    d.box(x, 13, 29, x, 16, 29, "accent")
for x, z, colour in ((74, 12, "red"), (79, 12, "white"), (74, 20, "white"), (79, 20, "red")):
    table(x, 13, z)
    d.box(x, 14, z, x, 15, z, "wood_fence")
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            d.set(x + a, 16, z + b, colour + "_wool_slab[type=bottom]" if a or b else colour + "_wool")
    seat(x - 1, 13, z, "east")
    seat(x + 1, 13, z, "west")
for x, z in ((73, 27), (80, 27), (81, 9), (73, 9), (81, 16)):
    d.set(x, 13, z, "trim")
    d.set(x, 14, z, "flowering_azalea" if x % 2 else "azalea")
d.box(77, 13, 24, 79, 13, 25, "bricks")                             # A cooking fire made of shop fittings
d.set(78, 13, 25, "campfire[facing=north,lit=false]")
d.set(78, 14, 24, "cauldron")

# ---- Arcade
room(12, 47, 34, 56, L2, lambda x, y, z: {0: "magenta_concrete", 1: "cyan_concrete", 2: "yellow_concrete"}.get((x * 7 + z * 11) % 13, "black_concrete"), BLACK, (4, 3))
shopfront("north", 46, 11, 32, L2, "purple_concrete", (17, 26), "ghost", 17.5, "black_concrete")
picture("north", 46, 26.5, 15, ICONS["pins"])
for x, z in SHELL:
    if 32 <= x <= 35 and 46 <= z <= 49:
        d.box(x, 13, z, x, 16, z, GLASS)
        d.set(x, 17, z, "purple_concrete")
partition(11, 47, 11, 54, L2, "purple_concrete")


def machine(x, z, facing, n):
    """An arcade cabinet, two high, its screen leaning back."""
    c = ("red", "blue", "yellow", "lime", "magenta", "orange", "cyan", "white")[n % 8]
    d.set(x, 13, z, f"{c}_concrete")
    d.set(x, 14, z, ("light_blue", "black", "lime", "purple")[n % 4] + "_stained_glass")
    d.set(x, 15, z, f"{c}_concrete_slab[type=bottom]")
    dx, dz = SIDES[facing]
    if n % 3:
        d.set(x + dx, 13, z + dz, "black_wool_stairs[facing=" + facing + ",half=bottom]")


for i, z in enumerate(range(48, 55)):
    machine(12, z, "east", i)
for i, x in enumerate(range(15, 19)):
    machine(x, 51, "north", i + 3)
    machine(x, 52, "south", i * 3 + 1)
d.box(21, 13, 49, 22, 13, 52, "light_blue_concrete")                 # Air hockey
d.box(21, 14, 49, 22, 14, 52, "white_carpet")
for z, colour in ((50, "pink"), (53, "yellow")):                    # Claw machines full of toys
    d.set(25, 13, z, f"{colour}_concrete")
    d.set(25, 14, z, "glass")
    d.set(25, 15, z, f"{colour}_concrete")
    d.set(26, 13, z, f"{colour}_concrete")
    d.set(26, 14, z, "white_stained_glass")
    d.set(26, 15, z, f"{colour}_concrete")
d.box(29, 13, 50, 31, 13, 50, "purple_concrete")                     # Prizes
d.box(29, 13, 52, 31, 14, 52, lambda x, y, z: ("red_wool", "lime_wool", "yellow_wool", "light_blue_wool", "pink_wool")[(x * 2 + y) % 5])
d.set(31, 13, 51, None)
d.loot(30, 13, 51, "shop", "north")
d.loot(12, 13, 55, "shop", "east")

# ---- Bowling: three lanes
room(14, 57, 34, 65, L2, "birch_planks", BLACK, (5, 3))
for x in range(14, 28):
    for z in (59, 62, 65):
        d.set(x, L2, z, "polished_blackstone")
for z in (57, 60, 63):
    d.box(14, 13, z, 14, 13, z + 1, "white_candle[candles=4,lit=false]") if z != 60 else d.set(14, 13, 61, "white_candle[candles=1,lit=false]")
    d.box(14, 15, z, 14, 16, z + 1, ("red", "yellow", "blue")[z // 3 % 3] + "_concrete")
    d.box(15, L2, z, 15, L2, z + 1, "white_concrete")
    d.box(22, L2, z, 22, L2, z + 1, "spruce_planks")
    d.set(28, 13, z + 2, "black_concrete")
    d.set(28, 14, z + 2, "black_stained_glass_pane[east=false,north=true,south=true,west=false]")
for z in (59, 62, 65):
    d.box(14, 13, z, 14, 16, z, "black_concrete")
d.box(13, 13, 56, 13, 17, 65, lambda x, y, z: "black_concrete" if z < 59 or x == 13 else None)
d.box(14, 13, 56, 19, 16, 56, "purple_concrete")
bench(31, 58, 31, 59, 13, "west", "red_wool")
bench(31, 61, 31, 62, 13, "west", "blue_wool")
d.box(29, 13, 62, 30, 13, 62, "gray_concrete")
d.set(29, 14, 62, "polished_blackstone_button[face=floor,facing=north,powered=false]")
d.set(30, 14, 62, "crimson_button[face=floor,facing=north,powered=false]")
d.box(34, 13, 57, 34, 14, 61, lambda x, y, z: "wood_slab[type=top]" if (y + z) % 3 else "red_wool")      # Shoes for hire
d.set(18, 13, 60, "polished_blackstone_button[face=floor,facing=north,powered=false]")
for z in range(51, 67):
    if z <= 65:
        d.box(35, 13, z, 35, 16, z, GLASS if z % 4 else "purple_concrete")
        d.set(35, 17, z, "purple_concrete")
d.box(35, 13, 61, 35, 15, 62, None)
d.box(35, 13, 53, 35, 15, 54, "air")
d.box(35, 13, 64, 35, 15, 65, "air")
d.box(34, 13, 64, 34, 15, 65, "air")
d.box(29, 13, 63, 33, 17, 63, "black_concrete")
# Behind the pins: the works, and someone's lookout in the round corner
fill(6, 55, 12, 61, L2, L2, "spruce_planks")
partition(11, 55, 11, 55, L2)
d.box(13, 13, 57, 13, 14, 57, "air")
doorway(13, 57, L2, "west")
d.box(14, 13, 57, 14, 13, 57, None)
d.box(14, 13, 57, 14, 14, 57, "air")
d.box(6, 13, 56, 6, 14, 58, None)
d.set(12, 13, 60, "iron_block")
d.set(12, 13, 61, "piston[facing=up,extended=false]")
d.set(12, 13, 59, "hopper[facing=down]")
for x, z in ((x, z) for x in range(4, 14) for z in range(58, 69)):
    if math.hypot(x - 8.5, z - 63.5) < 4.6 and x < 13:
        d.clear(x, 13, z, x, 17, z)
d.bed(6, 13, 63, "north", "gray")
d.set(9, 13, 66, "white_wool_slab[type=bottom]")
d.set(8, 13, 66, "brown_wool_slab[type=bottom]")
d.set(11, 13, 65, POST)                                             # A telescope at the window
d.set(11, 14, 65, "lightning_rod[facing=south]")
d.loot(10, 13, 60, "armory", "south")
d.set(8, 13, 60, "crafting_table")

# ---- The mall's own people: watchman, manager, canteen
room(53, 47, 58, 54, L2, "gray_concrete", WHITE, (3, 3))
room(60, 47, 65, 54, L2, "green_wool", "white_terracotta", (3, 3))
room(67, 47, 72, 54, L2, "white_terracotta", WHITE, (3, 3))
for x in (59, 66, 73, 76):
    partition(x, 47, x, 54, L2)
partition(53, 55, 81, 55, L2)
for a, b, door in ((56, 59, 57), (59, 66, 62), (66, 73, 69)):
    d.box(a, 13, 46, b, 17, 46, lambda x, y, z: GLASS if y in (15, 16) and x not in (59, 66, 73) else "accent")
    doorway(door, 46, L2, "south")
for y in range(14, 17):                                             # Screens that watched every corner
    for x in range(53, 59):
        d.set(x, y, 54, "black_stained_glass" if x % 3 != 2 else "light_gray_concrete")
d.box(53, 13, 53, 58, 13, 53, stairs("polished_blackstone", "north", top=True))
d.box(53, 13, 54, 58, 13, 54, "light_gray_concrete")
seat(55, 13, 52, "south", "black_wool")
d.set(54, 14, 53, "white_candle[candles=1,lit=false]")
d.set(57, 14, 53, "lever[face=floor,facing=north,powered=false]")
d.bed(58, 13, 49, "south", "brown")
d.loot(54, 13, 50, "armory", "east")
d.box(61, 13, 51, 64, 13, 51, "dark_oak_planks")                     # The manager, with a model of the place on his desk
d.set(62, 14, 51, "polished_diorite_slab[type=bottom]")
d.set(63, 14, 51, "glass_pane")
d.set(61, 14, 51, "green_candle[candles=1,lit=false]")
seat(63, 13, 52, "north", "green_wool")
d.box(60, 13, 54, 62, 15, 54, "bookshelf")
d.box(64, 13, 54, 65, 14, 54, "iron_block")
d.set(64, 14, 54, "dropper[facing=north]")
d.loot(65, 13, 53, "office", "west")
plant(60, 13, 48, "azalea")
for x, thing in ((68, TILE), (69, "water_cauldron[level=1]"), (70, "smoker[facing=north,lit=false]"), (71, "barrel[facing=north]")):
    d.set(x, 13, 54, thing)
table(69, 13, 50)
seat(68, 13, 50, "east")
seat(70, 13, 50, "west")
d.box(72, 13, 48, 72, 14, 51, "iron_block")
for z in range(48, 52):
    for y in (13, 14):
        d.set(71, y, z, None)
d.loot(67, 13, 53, "home", "north")
d.box(74, 13, 46, 75, 16, 46, "air")
d.box(74, 17, 46, 75, 17, 46, "blue_concrete")
fill(74, 47, 75, 55, L2, L2, GREY)
hole(74, 55, 75, 55, L2, 3)
partition(68, 56, 68, 65, L2)
fill(69, 56, 81, 59, L2, L2, "smooth_stone")                        # Cleaners' and cable room
for x in (78, 79, 80, 81):
    d.box(x, 13, 56, x, 15, 56, ("iron_block", "copper_block", "iron_block", "copper_grate")[x - 78])
d.box(69, 13, 57, 69, 14, 58, "barrel[facing=east]")
d.set(71, 13, 58, "water_cauldron[level=2]")
d.set(72, 13, 59, "wood_fence")
d.loot(70, 13, 56, "tools", "south")

# ---- The play barn
room(53, 56, 67, 65, L2, lambda x, y, z: ("light_blue_wool", "lime_wool", "yellow_wool")[(x // 3 + z // 3) % 3], WHITE, (4, 4))
for z in range(51, 67):
    d.box(52, 13, z, 52, 16, z, GLASS if z % 4 else "yellow_concrete")
    d.set(52, 17, z, "yellow_concrete")
d.box(52, 13, 58, 52, 15, 59, "air")
picture("west", 52, 58.5, 15, ICONS["smile"])
d.walls(59, 13, 61, 67, 13, 65, "blue_wool")                        # Ball pit
for x in range(60, 67):
    for z in range(62, 65):
        d.set(x, 13, z, rnd.choice(["red", "yellow", "lime", "blue", "orange", "magenta", "light_blue"]) + "_wool_slab[type=bottom]")
d.box(64, 15, 57, 67, 15, 59, "red_concrete")                        # Tower, slide and tunnel
for x, z in ((64, 57), (67, 57), (64, 59), (67, 59)):
    d.box(x, 13, z, x, 14, z, "yellow_concrete")
d.flight(61, 13, 57, "east", 3, 1, "lime_concrete", "lime_concrete")
d.box(64, 16, 57, 64, 16, 57, None)
for x in (65, 66, 67):
    d.set(x, 16, 57, PANE)
d.set(67, 16, 58, PANE)
d.flight(66, 14, 61, "north", 2, 1, "yellow_concrete", "yellow_concrete")
d.set(66, 13, 61, "yellow_concrete")
d.set(66, 13, 62, "yellow_concrete_stairs[facing=north,half=bottom]")
d.set(65, 16, 59, PANE)
d.set(67, 16, 59, PANE)
d.set(64, 16, 59, PANE)
for x, z, c in ((54, 63, "red"), (56, 64, "blue"), (55, 61, "yellow")):   # Big soft bricks
    d.set(x, 13, z, c + "_wool")
d.set(54, 14, 63, "lime_wool")
bench(53, 56, 57, 56, 13, "south", "white_wool")
d.loot(65, 13, 57, "home", "west")

# ================================================================================================ The roof

# ---- South-west: minigolf, five holes
fill(12, 47, 28, 65, ROOF, ROOF, "grass")
d.box(12, ROOF, 55, 28, ROOF, 55, "paving")
d.box(12, ROOF, 47, 13, ROOF, 65, "paving")
fill(6, 55, 11, 59, ROOF, ROOF, "paving")


def hole_of(x1, z1, x2, z2, cup, tee, number):
    """One green, edged with stone, its cup marked by a flag."""
    d.box(x1, ROOF, z1, x2, ROOF, z2, "moss_block")
    d.walls(x1 - 1, 19, z1 - 1, x2 + 1, 19, z2 + 1, slab("trim"))
    d.set(cup[0], ROOF, cup[1], "black_concrete")
    d.set(cup[0], 19, cup[1], f"{number}_banner[rotation=4]")
    d.set(tee[0], ROOF, tee[1], "white_concrete")


hole_of(15, 48, 25, 49, (24, 48), (15, 49), "red")
d.box(19, 19, 48, 20, 19, 48, "wood")                                # A windmill to putt through
d.box(19, 19, 49, 20, 19, 49, None)
d.box(19, 20, 48, 20, 22, 49, WHITE)
d.box(18, 23, 47, 21, 23, 50, slab("roof"))
d.box(19, 23, 48, 20, 24, 49, "roof")
for a, b in ((-2, 2), (-1, 1), (1, -1), (2, -2), (-2, -2), (-1, -1), (1, 1), (2, 2)):
    d.set(19 + a, 21 + b, 50, "wood_fence")
d.set(19, 21, 50, "wood")
hole_of(15, 52, 19, 53, (18, 52), (15, 53), "yellow")
d.box(17, 19, 52, 17, 19, 53, slab("trim"))
hole_of(22, 52, 27, 53, (26, 53), (22, 52), "blue")
d.box(24, ROOF, 52, 25, ROOF, 53, "water")
d.set(24, ROOF, 53, "wood")
d.set(25, ROOF, 53, "wood")
hole_of(15, 57, 16, 64, (15, 64), (16, 57), "orange")
for y in (19, 20, 21):                                              # Loop
    d.set(14, y, 60, "red_concrete")
    d.set(17, y, 60, "red_concrete")
d.box(14, 22, 60, 17, 22, 60, "red_concrete")
hole_of(19, 57, 27, 59, (27, 59), (19, 57), "purple")
d.box(23, 19, 57, 23, 20, 59, "cobbles")                             # A little castle
d.set(23, 19, 58, None)
d.set(23, 21, 57, "cobbles_slab[type=bottom]")
d.set(23, 21, 59, "cobbles_slab[type=bottom]")
d.box(20, 19, 62, 27, 19, 62, "wood_fence")
bench(21, 63, 23, 63, 19, "north")
table(25, 19, 64)
d.tree(19, 19, 63, 3, 1.6)
# The clubhouse in the turret
for x, z in ((x, z) for x in range(4, 14) for z in range(58, 69)):
    if math.hypot(x - 8.5, z - 63.5) < 4.6:
        d.set(x, ROOF, z, "birch_planks")
d.box(11, 19, 60, 13, 20, 60, None)
for x in range(9, 14):
    for z in range(57, 62):
        if 4.6 <= math.hypot(x - 8.5, z - 63.5) <= 5.6 and x + z in (71, 72):
            d.clear(x, 19, z, x, 21, z)
d.box(6, 19, 63, 6, 19, 65, "wood")
d.set(6, 20, 64, "lectern[facing=east]")
d.box(9, 19, 67, 10, 19, 67, "barrel[facing=north]")
d.loot(7, 19, 66, "home", "north")
# Up the flag tower
d.box(31, 19, 64, 31, 20, 64, "air")
doorway(31, 64, ROOF, "south")
d.box(30, 19, 68, 30, 24, 68, "ladder[facing=north]")
d.set(31, 24, 66, LAMP)

# ---- South-east: the car park, and the ones who stayed
fill(53, 47, 81, 65, ROOF, ROOF, lambda x, y, z: "road" if (x, z) not in ((76, 47),) and not (x > 75 and z < 55) else None)
for x in range(56, 76, 4):
    d.box(x, ROOF, 48, x, ROOF, 53, "white_concrete")
for x in range(58, 70, 4):
    d.box(x, ROOF, 60, x, ROOF, 65, "white_concrete")
for x in range(56, 78, 5):
    d.box(x, ROOF, 57, x + 1, ROOF, 57, "yellow_concrete")
car(57, 48, "north", "blue", "saloon", 19)
car(65, 48, "south", "orange", "small", 19)
car(69, 48, "north", "white", "van", 19)
car(59, 60, "south", "light_gray", "saloon", 19)


def planter(x1, z1, x2, z2, y, crop):
    """Farmland in a box of trapdoors."""
    d.box(x1, y, z1, x2, y, z2, "farmland[moisture=7]")
    d.box(x1, y + 1, z1, x2, y + 1, z2, lambda x, h, z: crop[(x + z) % len(crop)])
    for x in range(x1, x2 + 1):
        d.set(x, y, z1 - 1, "wood_trapdoor[facing=north,half=bottom,open=true]")
        d.set(x, y, z2 + 1, "wood_trapdoor[facing=south,half=bottom,open=true]")
    for z in range(z1, z2 + 1):
        d.set(x1 - 1, y, z, "wood_trapdoor[facing=west,half=bottom,open=true]")
        d.set(x2 + 1, y, z, "wood_trapdoor[facing=east,half=bottom,open=true]")


planter(62, 49, 62, 53, 19, ["potatoes[age=7]", "potatoes[age=4]"])
planter(64, 61, 66, 61, 19, ["carrots[age=7]", "carrots[age=5]"])
planter(64, 64, 66, 64, 19, ["wheat[age=7]", "wheat[age=6]", "wheat[age=7]"])
for x, z in ((68, 61), (68, 62)):
    d.set(x, 19, z, "water_cauldron[level=3]" if z == 61 else "composter[level=4]")
d.box(74, 19, 57, 76, 19, 59, None)
for i, y in enumerate((19, 20, 21)):                                # A tent of banners and awnings
    d.box(77 + i, y, 56, 77 + i, y, 59, stairs("orange_wool", "east")) if i < 2 else None
    d.box(81 - i, y, 56, 81 - i, y, 59, stairs("orange_wool", "west")) if i < 2 else None
d.box(79, 21, 56, 79, 21, 59, "orange_wool_slab[type=bottom]")
d.bed(79, 19, 57, "south", "lime")
d.set(75, 19, 57, "campfire[facing=north,lit=false]")
seat(74, 19, 58, "north", "red_wool")
seat(76, 19, 58, "north", "blue_wool")
d.set(73, 19, 56, "barrel[facing=up]")
d.loot(72, 19, 56, "kitchen", "south")

# ---- North: machines
def cooler(x, z, w=3, l=3):
    """An air conditioner with its fan."""
    d.box(x, 19, z, x + w - 1, 20, z + l - 1, "light_gray_concrete")
    d.set(x + w // 2, 21, z + l // 2, "iron_trapdoor[facing=north,half=bottom,open=false]")
    d.set(x + w // 2, 20, z + l // 2, "copper_grate")


for x, z in ((42, 10), (47, 10), (60, 10), (65, 10)):
    cooler(x, z)
d.box(45, 19, 11, 46, 19, 11, "copper_block")
d.box(63, 19, 11, 64, 19, 11, "copper_block")
for x, z in ((53, 11), (56, 11)):
    d.box(x, 19, z, x, 21, z, "wall")
    d.set(x, 22, z, "copper_grate")
    d.set(x, 23, z, slab("trim"))
d.box(66, 19, 24, 69, 19, 27, "wood")                                # Pigeons lived here
d.box(66, 20, 24, 69, 21, 27, lambda x, y, z: "wood" if x in (66, 69) or z == 24 else BARS if z == 27 and x != 68 else None)
d.box(66, 22, 23, 69, 22, 25, stairs("roof", "south"))
d.box(66, 22, 26, 69, 22, 28, stairs("roof", "north"))
d.box(66, 22, 24, 69, 22, 27, "roof")
d.box(66, 23, 25, 69, 23, 26, slab("roof"))
d.box(67, 20, 25, 68, 20, 25, "hay_block[axis=x]")
d.set(67, 21, 25, "white_carpet")
d.box(23, 19, 22, 25, 20, 24, "light_gray_concrete")
d.set(24, 21, 23, "iron_trapdoor[facing=north,half=bottom,open=false]")

for x, z in ((8, 12), (14, 12), (8, 22), (14, 22)):                 # On the great hall: hatches that let smoke out
    d.walls(x, 29, z, x + 3, 29, z + 4, "trim")
    d.box(x, 30, z, x + 3, 30, z + 4, lambda a, y, b, x=x, z=z: "trim_slab[type=bottom]" if a in (x, x + 3) or b in (z, z + 4) else GLASS)
d.box(12, 29, 18, 13, 30, 20, "light_gray_concrete")
d.box(12, 31, 18, 13, 31, 20, "iron_trapdoor[facing=north,half=bottom,open=false]")
for x, z in ((24, 13), (29, 13)):                                   # On the small one: ducts
    d.box(x, 23, z, x + 1, 24, z + 1, "light_gray_concrete")
    d.box(x, 23, z + 2, x, 23, 18, "copper_block")
    d.set(x, 25, z, "copper_grate")

# ================================================================================================ Grounds

# ---- The goods yard, dug down so that the lorries' beds meet the floor
d.dig(40, -1, 3, 55, 0, 11)
d.dig(40, 0, 2, 55, 0, 2)
d.box(40, 0, 0, 55, 0, 0, "road")
d.box(40, 0, 1, 55, 0, 1, "polished_blackstone_slab[type=bottom]")
d.box(40, -1, 0, 55, -1, 2, "road")
d.box(40, -1, 3, 55, -1, 3, "polished_blackstone_slab[type=bottom]")
d.box(40, -2, 3, 55, -2, 11, "road")
for x in (39, 56):
    d.box(x, -2, 1, x, 0, 12, "foundation")
    d.box(x, 1, 2, x, 1, 7, "trim_wall")
d.box(40, -2, 12, 55, 0, 12, "foundation")
d.box(46, 1, 12, 46, 3, 12, "wall")
d.box(45, 1, 12, 48, 5, 12, "wall")
d.box(46, -1, 11, 47, -1, 11, "trim")
d.box(46, 0, 11, 47, 0, 11, "trim")
d.box(46, -1, 9, 47, -1, 9, stairs("trim", "south"))
d.box(46, -1, 10, 47, -1, 10, "trim")
d.box(46, 0, 10, 47, 0, 10, stairs("trim", "south"))
d.clear(46, 1, 12, 46, 2, 12)
doorway(46, 12, 0, "south")


def lorry(x, colour, cab=True):
    c = colour + "_concrete"
    d.box(x, 0, 5, x + 3, 0, 11, "light_gray_concrete")
    d.box(x, 1, 5, x, 3, 11, lambda x, y, z: c if y == 2 else WHITE)
    d.box(x + 3, 1, 5, x + 3, 3, 11, lambda x, y, z: c if y == 2 else WHITE)
    d.box(x, 1, 5, x + 3, 3, 5, WHITE)
    d.box(x, 4, 5, x + 3, 4, 11, WHITE)
    d.box(x + 1, 1, 6, x + 2, 3, 11, "air")
    for z in (6, 9, 10):
        for a in (x, x + 3):
            d.set(a, -1, z, BLACK)
    if cab:
        d.box(x, 0, 2, x + 3, 1, 4, c)
        d.box(x, 2, 2, x + 3, 3, 4, c)
        d.box(x, 2, 2, x + 3, 2, 2, "black_stained_glass")
        d.box(x, 2, 3, x + 3, 2, 3, lambda a, y, z: "black_stained_glass" if a in (x, x + 3) else "black_wool_stairs[facing=south,half=bottom]")
        d.box(x + 1, 3, 3, x + 2, 3, 3, None)
        d.box(x, 0, 1, x + 3, 0, 1, None)
        for a in (x, x + 3):
            d.set(a, -1, 3, BLACK)
        d.box(x, 4, 3, x + 3, 4, 4, stairs(c.replace("_concrete", "_concrete"), "south"))
    else:
        for a in (x, x + 3):
            d.set(a, -1, 5, POST)


lorry(41, "green")
lorry(49, "orange", False)
d.box(42, 1, 6, 43, 2, 6, "barrel[facing=up]")
d.loot(42, 1, 8, "warehouse", "east")
d.box(50, 1, 6, 51, 1, 7, "hay_block[axis=x]")
d.loot(51, 2, 6, "kitchen", "south")
for x, z, c in ((58, 5, "green"), (60, 5, "green"), (62, 5, "yellow")):   # Bins, pallets, the smokers' corner
    d.box(x, 1, z, x + 1, 1, z + 1, c + "_concrete")
    d.box(x, 2, z, x + 1, 2, z + 1, c + "_concrete_slab[type=bottom]")
for y in (1, 2, 3):
    d.box(66, y, 5, 67, y, 6, "wood_slab[type=bottom]" if y < 3 else None)
d.box(71, 1, 5, 74, 1, 5, stairs("wood", "north"))
d.set(75, 1, 5, "composter[level=2]")
for x in (70, 76):
    d.box(x, 1, 5, x, 3, 5, "wood_fence")
d.box(70, 4, 4, 76, 4, 6, "wood_slab[type=bottom]")
d.box(0, 0, 0, 39, 0, 1, "paving")
d.box(12, 1, 4, 30, 1, 5, None)
for x in range(9, 30, 6):                                           # Trees along the back street
    d.set(x, 0, 3, "grass")
    d.tree(x, 1, 3, 4, 1.9)
d.box(80, 1, 3, 80, 1, 3, None)
for x in (80,):
    d.set(x, 0, 3, "grass")
    d.tree(x, 1, 3, 4, 1.9)

# ---- Pavements at the sides
for z in (12, 21, 52, 60):
    if z != 60:
        d.set(1, 0, z, "grass")
        d.tree(1, 1, z, 5, 1.9)
    d.set(86, 0, z, "grass") if z < 60 else None
    d.tree(86, 1, z, 5, 1.9) if z < 60 else None
for z in range(46, 51):                                             # Bicycles
    d.set(1, 1, z, "iron_bars[east=true,north=false,south=false,west=true]") if z % 2 else None
d.set(86, 1, 16, "wood_fence")
bench(86, 24, 86, 26, 1, "west")
bench(1, 24, 1, 26, 1, "east")
for x, z in ((1, 28), (86, 28)):
    d.set(x, 1, z, "composter[level=3]")
d.set(1, 1, 12, "wood_log")

# ---- The car park
d.box(0, 0, 73, 67, 0, 87, "road")
d.box(38, 0, 68, 49, 0, 87, "paving")
d.box(42, 0, 68, 45, 0, 87, "paving_2")
d.box(0, 0, 68, 37, 0, 71, "paving")
d.box(50, 0, 68, 68, 0, 71, "paving")
d.box(66, 0, 80, 87, 0, 87, "paving")
d.box(66, 0, 72, 69, 0, 79, "road")
d.box(38, 0, 77, 49, 0, 80, lambda x, y, z: WHITE if x % 2 else "road")          # Zebra
d.box(0, 0, 86, 87, 0, 87, "paving")
for a, b in ((8, 37), (50, 65)):
    for x in range(a, b, 4):
        d.box(x, 0, 73, x, 0, 76, WHITE) if x + 3 <= b else None
        d.box(x, 0, 81, x, 0, 85, WHITE) if x + 3 <= b else None
for x in range(2, 37, 5):
    d.box(x, 0, 78, x + 1, 0, 78, "yellow_concrete")
for x in range(51, 66, 5):
    d.box(x, 0, 78, x + 1, 0, 78, "yellow_concrete")
CARS = [(9, 71, "south", "red", "saloon"), (13, 72, "north", "white", "small"), (21, 71, "north", "cyan", "van"), (29, 72, "south", "yellow", "small"), (33, 71, "north", "black", "saloon"),
        (13, 81, "south", "green", "pickup"), (21, 81, "north", "light_blue", "saloon"), (25, 81, "north", "purple", "small"),
        (51, 81, "north", "gray", "saloon"), (59, 80, "south", "light_blue", "camper"), (55, 72, "south", "orange", "small"), (63, 71, "north", "blue", "saloon")]
for x, z, way, colour, kind in CARS:
    car(x, z, way, colour, kind)
car(28, 77, "east", "white", "saloon")                              # One left across the way, its door still open
d.loot(14, 2, 81, "tools", "north")                                 # In the pickup's bed
# Hedges and lamps
for a, b in ((8, 37), (50, 66)):
    for x in range(a, b + 1):
        d.set(x, 0, 86, "grass")
        d.set(x, 1, 86, "wood_leaves[persistent=true]")
for x in (10, 24, 36, 52, 65):
    d.box(x, 1, 86, x, 6, 86, "wood_fence")
    d.set(x, 7, 86, LAMP)
    d.set(x, 8, 86, slab("trim"))
for z in (73, 83):                                                  # The avenue to the door
    for x in (39, 48):
        d.walls(x - 1, 1, z - 1, x + 1, 1, z + 1, slab("trim"))
        d.set(x, 0, z, "grass")
        d.set(x, 1, z, None)
        d.tree(x, 1, z, 5, 2.2)
for z in (75, 76):
    seat(38, 1, z, "east")
    seat(49, 1, z, "west")
# Trolley shelter
d.box(1, 1, 73, 1, 3, 76, GLASS)
d.box(1, 4, 73, 4, 4, 76, slab("trim"))
for z in (73, 76):
    d.box(4, 1, z, 4, 3, z, "wood_fence")
    d.box(2, 1, z, 3, 1, z, None)
for x, z in ((2, 74), (3, 74), (2, 75), (3, 75), (16, 79), (54, 77), (35, 70)):
    d.set(x, 1, z, "hopper[facing=down]")
# Barrier and ticket box before the ramp
d.box(66, 1, 74, 66, 1, 74, "red_concrete")
d.box(66, 2, 75, 66, 2, 77, None)
d.box(66, 2, 74, 66, 5, 74, lambda x, y, z: "red_concrete" if y % 2 else WHITE)

# The great sign on the corner: a tower of little pictures, a shopping bag on top
for x in (2, 6):
    d.box(x, 1, 82, x, 13, 82, "accent")
    d.box(x, 1, 82, x, 1, 82, "foundation")
d.box(1, 0, 80, 7, 0, 84, "grass")
for x in range(1, 8):
    for z in range(80, 85):
        if (x, z) not in ((2, 82), (6, 82)) and (x in (1, 7) or z in (80, 84)):
            d.set(x, 1, z, ("red_tulip", "white_tulip", "wood_leaves[persistent=true]", "wood_leaves[persistent=true]")[(x + z) % 4])
for i, (name, back) in enumerate((("paw", "light_blue_concrete"), ("note", "yellow_concrete"))):
    y = 5 + 4 * i
    d.box(2, y, 82, 6, y + 3, 82, back)
    d.box(1, y - 1, 82, 7, y - 1, 82, "trim")
    for side in ("south", "north"):
        rows = ICONS[name]
        for r, row in enumerate(rows):
            for j, dot in enumerate(row):
                if dot in INK:
                    first = 4 - (len(row) - 1) // 2
                    x = first + j if side == "south" else 8 - first - j
                    d.set(x, y + 2 - r + 0, 82 + (1 if side == "south" else -1), INK[dot])
d.box(1, 13, 82, 7, 13, 82, "trim")
d.box(1, 14, 81, 7, 21, 83, lambda x, y, z: "red_concrete" if x in (1, 7) or z in (81, 83) or y == 14 else None)
for z in (81, 83):                                                  # Its handles, and its smile
    d.box(3, 22, z, 3, 24, z, WHITE)
    d.box(5, 22, z, 5, 24, z, WHITE)
    d.box(3, 25, z, 5, 25, z, WHITE)
    d.set(3, 19, z, WHITE)
    d.set(5, 19, z, WHITE)
    for x, y in ((2, 17), (3, 16), (4, 16), (5, 16), (6, 17)):
        d.set(x, y, z, WHITE)
d.box(2, 21, 82, 6, 21, 82, lambda x, y, z: ("yellow_wool", "light_blue_wool", "white_wool", "lime_wool", "pink_wool")[x - 2])

# Tables of the café in the arcade
for x in (21, 26):
    table(x, 1, 64)
    seat(x - 1, 1, 64, "east", "dark_oak")
    seat(x + 1, 1, 64, "west", "dark_oak")
for x in (17,):
    bench(x - 1, 63, x + 1, 63, 1, "south")
for a, b in ((15, 18), (21, 25), (29, 33), (54, 57), (61, 64)):
    d.box(a, 2, 62, b, 4, 62, GLASS)
for x, side in ((30, "north"), (56, "north"), (63, "north")):
    d.box(x, 1, 62, x, 2, 62, "air")
    d.clear(x, 1, 61, x, 2, 61)
    doorway(x, 62, 0, "north")

d.save()
