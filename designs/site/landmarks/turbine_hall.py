"""The turbine hall of a great power station: a nave for two machines, with the cellar they stand in open below them.

  North   yard with gas bottles and the cooling water valves | north aisle: the rotor on its stands, the lifted casings
  Middle  head platform with the valve wheel | first machine, closed | second machine, open, a way down through it into the cellar
  South   aisle below the visitors' gallery | oil room, switch room, foyer, workshop, stair tower | lockers, kitchen, relays, office above

  Layers  -5 cellar | 0 aisles | 3 the machines' deck | 6 upper rooms | 12 gallery and terrace | 18 crane walk | 24 gutter | 33 ridge
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, SIDES, log, slab, stairs
from turbine_kit import BARS, BLUE, DARK, GRATING, GREY, LAGGING, LAMP, PALE, WHITE, Pen, button, chain, lever

d = Design("turbine_hall", "Turbine hall", size=65, world="site")
pen = Pen(d)
face, window, cornice, pipe = pen.face, pen.window, pen.cornice, pen.pipe

STEEL, TILE, TILE_2 = "polished_andesite", "polished_diorite", "smooth_stone"
MID = 30.5                                                        # The machines' axis, between z 30 and 31
EAVES, RISE = 24, 8
PIERS = [3, 11, 19, 27, 36, 44, 52, 60]                           # Each two wide, so that the middle bay lies on the entrance
BAYS = [(a + 2, b - 1) for a, b in zip(PIERS, PIERS[1:])]



def flight(x, y, z, facing, rise, width=1):
    """Like d.flight, in stone, and open to the sky below ground too, where whatever is not drawn is earth."""
    d.flight(x, y, z, facing, rise, width=width, material="polished_andesite", under="polished_andesite")
    dx, dz = SIDES[facing]
    wx, wz = {"north": (1, 0), "east": (0, 1), "south": (-1, 0), "west": (0, -1)}[facing]
    for w in range(width):
        for i in range(rise):
            for up in range(1, 5):
                if y + i + up <= 0:
                    d.set(x + dx * i + wx * w, y + i + up, z + dz * i + wz * w, "air")


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 64, 0, 64, "grass")
d.box(0, 0, 0, 64, 0, 9, "cobbles")
d.box(0, 0, 10, 1, 0, 64, "paving")
d.box(63, 0, 10, 64, 0, 64, "paving")
d.box(0, 0, 61, 64, 0, 62, "paving")
d.box(28, 0, 61, 36, 0, 64, "paving")
d.box(54, 0, 61, 62, 0, 64, "paving")

# ------------------------------------------------------------------------------------------------ The cellar

d.box(3, -6, 12, 61, -1, 40, "foundation")
d.box(4, -5, 13, 60, -5, 39, lambda x, y, z: GREY if x in (4, 60) or z in (13, 39) else "smooth_stone")
d.dig(4, -4, 13, 60, -1, 39)
d.walls(3, -4, 12, 61, -1, 40, WHITE)
d.walls(3, -4, 12, 61, -4, 40, BLUE)

# ------------------------------------------------------------------------------------------------ The hall: floor, walls, piers

d.box(2, 0, 11, 62, 0, 50, "foundation")
d.box(4, 0, 13, 60, 0, 48, lambda x, y, z: TILE if (x // 2 + z // 2) % 2 else TILE_2)
for z in (14, 20, 41, 47):
    d.box(4, 0, z, 60, 0, z, BLUE if z in (20, 41) else PALE)
d.walls(3, 1, 12, 61, EAVES, 49, lambda x, y, z: BLUE if y == 3 else "white_terracotta" if y < 3 else PALE if y == 17 else WHITE)
d.walls(2, 1, 11, 62, EAVES, 50, "wall")
d.walls(2, 1, 11, 62, 2, 50, "foundation")


def vault(z1, z2, rise):
    """The height of a flat barrel over each z, in halves."""
    middle, half = (z1 + z2) / 2, (z2 - z1) / 2 + 0.5
    radius = (half ** 2 + rise ** 2) / (2 * rise)
    return {z: round(2 * (math.sqrt(radius ** 2 - (z - middle) ** 2) - radius + rise)) for z in range(z1, z2 + 1)}


ROOF = vault(10, 51, RISE)
GLASS = (21, 22, 23, 38, 39, 40)


def crown(z):
    """The lowest layer of the roof above z, lining included."""
    outer = ROOF.get(z - 1 if z < MID else z + 1, 0)
    return EAVES + 1 + max(0, min(outer // 2, ROOF[z] // 2 - 1)) - 1


def glazed(x):
    return any(a <= x <= b for a, b in BAYS)


for z, h in ROOF.items():
    low = crown(z) + 1
    for x in range(1, 64):
        strip = z in GLASS and glazed(x)
        for y in range(low, EAVES + 1 + h // 2):
            d.set(x, y, z, "glass" if strip else "roof")
        if h % 2:
            d.set(x, EAVES + 1 + h // 2, z, "glass" if strip else slab("roof"))
        if 3 <= x <= 61 and 12 <= z <= 49:
            d.set(x, low - 1, z, "air" if strip else WHITE)
for x in (2, 3, 61, 62):                                          # The gables
    for z in range(11, 51):
        d.box(x, EAVES + 1, z, x, crown(z), z, "wall" if x in (2, 62) else WHITE)
# Ribs, each with its lamps
for p in PIERS[1:-1]:
    for z in range(13, 49):
        d.box(p, crown(z) - 1, z, p + 1, crown(z) - 1, z, LAGGING)
        if z in (13, 14, 47, 48):
            d.box(p, EAVES - 2, z, p + 1, crown(z) - 1, z, LAGGING)
    for z in (13, 48):
        d.box(p, 1, z, p + 1, EAVES - 1, z, LAGGING)
        d.box(p, 1, z, p + 1, 1, z, STEEL)
        d.box(p, 3, z, p + 1, 3, z, BLUE)
    for z in (19, 20, 41, 42):
        y = crown(z) - 2
        d.box(p, y - 1, z, p + 1, y - 1, z, LAMP)
        d.box(p, y, z, p + 1, y, z, slab("polished_deepslate"))
        if z in (20, 41):
            d.box(p, y, z, p, y, z, DARK)

# The lantern along the ridge
TOP = EAVES + 2 + RISE
for x in range(11, 54):
    for z in range(28, 34):
        for y in range(crown(z) - 1, TOP + 2):
            if glazed(x) or y > crown(z):
                d.blocks.pop((x, y, z), None)
for z in (28, 33):
    d.box(11, TOP - 3, z, 53, TOP - 2, z, lambda x, y, z: "roof")
    d.box(11, TOP - 1, z, 53, TOP, z, lambda x, y, z: "roof" if not glazed(x) else "glass_pane")
for x in (11, 53):
    d.box(x, TOP - 3, 28, x, TOP, 33, "roof")
d.box(10, TOP + 1, 27, 54, TOP + 1, 34, slab("roof"))
d.box(10, TOP + 1, 29, 54, TOP + 1, 32, "roof")
for x1, x2 in BAYS[1:-1]:
    d.box(x1, TOP + 1, 30, x2, TOP + 1, 31, "glass")
for p in PIERS[1:-1]:
    d.set(p, TOP + 2, 30, "trim_wall")
    d.box(p, TOP - 4, 28, p + 1, TOP - 4, 33, LAGGING)
    d.box(p, TOP - 5, 30, p + 1, TOP - 5, 31, LAMP)

# Outside: piers that grow thicker towards the ground, cornices, windows as tall as houses
north, south = face("north", 11), face("south", 50)
for p in PIERS:
    for a in (p, p + 1):
        for y in range(1, EAVES + 1):
            north(a, y, 1, "foundation" if y < 3 else "trim" if y == EAVES else "accent")
            if y > 12:
                south(a, y, 1, "trim" if y == EAVES else "accent")
        for y in range(1, 15):
            north(a, y, 2, "foundation" if y < 3 else "accent")
        north(a, 15, 2, stairs("trim", "south"))
for a, b in BAYS:
    window("north", 11, a, b, 4, 22, arch=True)
    cornice("north", 11, a, b, EAVES)
    cornice("south", 50, a, b, EAVES)
    window("south", 50, a, b, 14, 22, arch=True)
for a in (2, 62):
    for y in range(1, EAVES + 1):
        north(a, y, 1, "foundation" if y < 3 else "accent")

# The two ends: lancets between piers under a round gable
for side, plane in (("west", 2), ("east", 62)):
    put = face(side, plane)
    for a in (11, 12, 20, 21, 40, 41, 49, 50):
        high = crown(a) if 12 < a < 49 else EAVES + 1
        for y in range(1, high + 1):
            put(a, y, 1, "foundation" if y < 3 else "trim" if y == high else "accent")
    for a, b in ((14, 18), (43, 47)):
        window(side, plane, a, b, 9 if a == 14 else 10, 22, arch=True)
        put((a + b) // 2, 25, 0, "trim")
    lancets = ((23, 26), (29, 32), (35, 38)) if side == "west" else ((22, 23), (26, 29), (32, 35), (38, 39))
    for a, b in lancets:
        window(side, plane, a, b, 12, 28 if abs((a + b) / 2 - MID) < 4 else 26, arch=b - a > 1)
    d.box(plane + (-1 if side == "west" else 1), 11, 22, plane + (-1 if side == "west" else 1), 11, 39, slab("trim", top=True))

# Steam comes in, as it does in the reactor hall next door
for z in (28, 33):
    for x in (2, 3):
        d.box(x, 6, z - 2, x, 10, z + 2, "trim" if x == 2 else STEEL)
    d.box(1, 6, z - 2, 1, 10, z + 2, lambda x, y, zz: None if abs(y - 8) < 2 and abs(zz - z) < 2 else "trim")

# ------------------------------------------------------------------------------------------------ The deck the machines stand on

d.dig(4, 0, 23, 60, 0, 38)
d.clear(4, 1, 23, 60, 2, 38)
d.box(4, 3, 22, 60, 3, 39, lambda x, y, z: STEEL if z in (22, 39) else BLUE if z in (23, 38) else TILE_2)
for z in (22, 39):
    d.box(4, 0, z, 60, 0, z, STEEL)
    for x in range(4, 61):
        if x % 4 == 0:
            d.box(x, 1, z, x, 2, z, WHITE)
        else:
            d.set(x, 1, z, BARS)
for x in range(8, 61, 8):                                         # Columns in the cellar
    for z in (22, 38):
        d.box(x, -4, z, x, 2 if z == 38 else -1, z, PALE)
        d.set(x, -4, z, GREY)
for z in (22, 39):
    d.box(4, 4, z, 60, 4, z, BARS)


def up_to_deck(x1, x2, side):
    """Steps from an aisle up to the deck."""
    zs = (42, 41, 40) if side == "south" else (19, 20, 21)
    facing = "north" if side == "south" else "south"
    for i, z in enumerate(zs):
        d.box(x1, 1, z, x2, i + 1, z, STEEL)
        d.box(x1, i + 1, z, x2, i + 1, z, stairs("polished_andesite", facing))
    edge = 39 if side == "south" else 22
    d.clear(x1, 4, edge, x2, 4, edge)
    d.box(x1, 1, edge, x2, 2, edge, WHITE)
    for x in (x1 - 1, x2 + 1):
        for i, z in enumerate(zs):
            d.box(x, 1, z, x, i + 1, z, WHITE)
            d.set(x, i + 2, z, BARS)


for side in ("south", "north"):
    up_to_deck(31, 36, side)
up_to_deck(5, 7, "south")
up_to_deck(5, 7, "north")

# ------------------------------------------------------------------------------------------------ The machines

ROUND = {4: (26, None), 5: (26, None), 6: (26, None), 7: (26, None), 8: (26, None), 9: (27, 26), 10: (28, 27), 11: (29, 28)}


def hood(x1, x2, y0=4, closed=True, lower=True):
    """The casing of a low pressure turbine: straight below, round above, white ribs at its ends and round its middle."""
    shift = y0 - 4
    for x in range(x1, x2 + 1):
        rib = x in (x1, x2)
        skin = WHITE if rib else BLUE
        for y, (z, shoulder) in ROUND.items():
            if y < 8 and not lower or y > 8 and not closed:
                continue
            a, b = z, 61 - z
            if rib:
                d.box(x, y + shift, a, x, y + shift, b, skin if y != 8 else PALE)
            else:
                d.set(x, y + shift, a, skin if y != 8 else PALE)
                d.set(x, y + shift, b, skin if y != 8 else PALE)
                d.box(x, y + shift, a + 1, x, y + shift, b - 1, skin if y == 11 else "air" if not closed or not lower else skin)
            if shoulder:
                d.set(x, y + shift, shoulder, stairs(LAGGING, "south"))
                d.set(x, y + shift, 61 - shoulder, stairs(LAGGING, "north"))
        if closed:
            d.box(x, 12 + shift, 29, x, 12 + shift, 32, slab(LAGGING))


def drum(x1, x2, cy, radius, block, cz=MID, inner=-1.0):
    """A cylinder that lies along x."""
    for y in range(math.floor(cy - radius), math.ceil(cy + radius) + 1):
        for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
            if inner < math.hypot(y - cy, z - cz) <= radius:
                d.box(x1, y, z, x2, y, z, block)


def bearing(x):
    """A block that carries the shaft, low enough to look over."""
    d.box(x, 4, 28, x, 6, 33, WHITE)
    d.box(x, 7, 29, x, 8, 32, DARK)
    d.box(x, 9, 30, x, 9, 31, slab("polished_deepslate"))
    for z in (28, 33):
        d.set(x, 7, z, button())


def machine(x, opened=False):
    """A turbine and its generator, 24 long. West to east: high pressure, two low pressure hoods, generator, exciter."""
    d.box(x, 4, 27, x + 3, 4, 34, STEEL)                          # High pressure
    for z in (28, 33):
        d.box(x, 5, z, x + 3, 5, z, STEEL)
    drum(x, x + 3, 7.5, 2.6, WHITE)
    drum(x + 1, x + 2, 7.5, 2.6, BLUE)
    d.box(x, 10, 29, x + 3, 10, 32, lambda a, y, z: slab(LAGGING))
    d.box(x, 7, 27, x + 3, 7, 27, PALE)
    d.box(x, 7, 34, x + 3, 7, 34, PALE)
    for b in (x + 4, x + 10, x + 16):
        bearing(b)
    hood(x + 5, x + 9, closed=not opened)
    hood(x + 11, x + 15, closed=not opened)
    if not opened:                                                # Steam goes over the top from one casing to the next
        for z in (29, 32):
            d.box(x + 2, 10, z, x + 2, 13, z, LAGGING)
            d.box(x + 2, 14, z, x + 13, 14, z, LAGGING)
            for a in (x + 7, x + 13):
                d.box(a, 12, z, a, 14, z, LAGGING)
            for a in (x + 4, x + 10):
                d.set(a, 14, z, PALE)
    else:
        for z in (29, 32):                                        # Cut off, and properly closed
            d.box(x + 2, 10, z, x + 2, 11, z, LAGGING)
            d.set(x + 2, 12, z, PALE)
    d.box(x + 17, 4, 27, x + 21, 5, 34, GREY)                     # Generator
    drum(x + 17, x + 21, 7.5, 3.6, WHITE)
    for a in (x + 17, x + 21):
        drum(a, a, 7.5, 3.6, BLUE)
    d.box(x + 18, 11, 29, x + 20, 11, 32, PALE)                   # Its coolers
    d.box(x + 18, 12, 29, x + 20, 12, 32, slab(LAGGING))
    for z, side in ((27, "north"), (34, "south")):
        for a in (x + 18, x + 20):
            d.set(a, 7, z, f"iron_trapdoor[facing={side},half=bottom,open=true]") if d.get(a, 7, z) is None else None
    d.box(x + 22, 4, 29, x + 23, 6, 32, GREY)                     # Exciter
    drum(x + 22, x + 23, 7.5, 1.6, PALE)
    drum(x + 23, x + 23, 7.5, 1.6, DARK)


FIRST, SECOND = 10, 36
machine(FIRST)
machine(SECOND, opened=True)

for x in (FIRST, SECOND):                                         # Gratings along both flanks, to look down through
    d.box(x + 5, 3, 25, x + 15, 3, 25, GRATING)
    d.box(x + 5, 3, 36, x + 15, 3, 36, GRATING)
    # A stand of gauges at the flank of each machine
    for z, side in ((35, "south"),):
        d.box(x + 18, 4, 36, x + 20, 5, 36, PALE)
        d.box(x + 18, 6, 36, x + 20, 6, 36, slab("polished_deepslate"))
        d.set(x + 18, 5, 37, lever("wall", "south"))
        d.set(x + 19, 5, 36, LAMP)
        d.set(x + 20, 5, 37, button("wall", "south"))

# ---- The main steam pipes: one to each machine
pipe([(0, 8, 28), (5, 8, 28), (5, 8, 23), (38, 8, 23), (38, 8, 27)])
pipe([(0, 8, 33), (5, 8, 33), (5, 8, 38), (12, 8, 38), (12, 8, 34)])
for x, z in ((15, 23), (21, 23), (29, 23), (34, 23), (5, 38), (12, 38), (38, 23)):
    d.box(x, 4, z, x, 6, z, STEEL)
    d.set(x, 4, z, WHITE)
for x, z in ((10, 23), (9, 38)):                                  # Stop valves
    d.box(x - 1, 7, z - 1, x, 10, z + 1, BLUE)
    d.box(x - 1, 4, z, x, 6, z, STEEL)
    d.box(x - 1, 11, z, x - 1, 12, z, "polished_deepslate_wall")
    d.box(x - 2, 13, z - 1, x, 13, z + 1, lambda a, y, c: None if (a, c) == (x - 1, z) else "red_nether_brick_slab[type=bottom]")
    d.set(x - 1, 13, z, "red_nether_bricks")
d.set(5, 10, 23, LAMP)

# ---- Switch number 2: the wheel that lets the steam in
d.box(9, 4, 28, 9, 7, 33, STEEL)
d.box(9, 8, 29, 9, 8, 32, slab("polished_andesite"))
d.box(8, 4, 29, 8, 4, 31, STEEL)
d.box(6, 4, 28, 7, 4, 32, TILE_2)
d.box(5, 4, 28, 5, 4, 32, slab("smooth_stone"))
d.box(6, 4, 27, 7, 4, 27, slab("smooth_stone"))
d.box(6, 4, 33, 7, 4, 33, slab("smooth_stone"))
for y in range(4, 9):
    for z in range(28, 33):
        r = math.hypot(y - 6, z - 30)
        if 1.9 < r < 2.5:
            d.set(8, y, z, "red_concrete")
for y, z, block in ((5, 30, BARS), (7, 30, BARS), (6, 29, chain("z")), (6, 31, chain("z"))):
    d.set(8, y, z, block)
d.set(8, 6, 30, "red_concrete")
d.mark(8, 6, 30, "switch", "west", 2)
for z in (27, 33):                                                # Its two gauge posts
    d.box(8, 4, z, 8, 5, z, PALE)
    d.set(8, 6, z, LAMP)
    d.set(7, 5, z, button("wall", "west"))

# ------------------------------------------------------------------------------------------------ The condensers, and the way through one


def condenser(x1, x2, hollow=False):
    """Steam turns back to water in here. The river runs through its tubes."""
    for x in range(x1, x2 + 1):
        block = GREY if (x - x1) % 5 == 0 else PALE
        d.box(x, -4, 27, x, 2, 34, block)
    d.box(x1, -4, 27, x2, -4, 34, DARK)
    for z, side in ((26, "north"), (35, "south")):                # Water boxes with bolted lids
        for x in (x1 + 2, x2 - 2):
            d.box(x - 1, -3, z, x + 1, -1, z, BLUE)
            d.set(x, 0, z, "polished_deepslate_slab[type=bottom]")
    if hollow:
        d.dig(x1 + 1, -3, 28, x2 - 1, 0, 33)
        d.clear(x1 + 1, 1, 28, x2 - 1, 2, 33)
        for y in (-3, -2, -1):                                    # Bundles of tubes either side of a crawl way
            for z in (28, 29, 32, 33):
                d.box(x1 + 1, y, z, x2 - 1, y, z, "waxed_cut_copper" if (y + z) % 2 else "waxed_copper_block")
        d.box(x1 + 1, 0, 28, x2 - 1, 0, 28, "waxed_cut_copper_slab[type=bottom]")
        d.box(x1 + 1, 0, 33, x2 - 1, 0, 33, "waxed_cut_copper_slab[type=bottom]")


condenser(FIRST + 5, FIRST + 15)
condenser(SECOND + 5, SECOND + 15, hollow=True)
A, B = SECOND + 5, SECOND + 15
# Open above, where the rotor lay: its seats, and the rings of fixed blades round them
for x in range(A + 1, B):
    if x == A + 5:
        continue
    d.clear(x, 3, 28, x, 3, 33)
    d.clear(x, 4, 27, x, 11, 34)
    if x % 2 == 1:
        for z in (27, 34):
            d.box(x, 4, z, x, 7, z, "waxed_copper_grate")
d.box(A + 5, 4, 27, A + 5, 6, 34, WHITE)                          # The middle bearing, without its shaft
d.box(A + 5, 6, 29, A + 5, 6, 32, slab("polished_deepslate"))
d.box(A + 5, 7, 27, A + 5, 11, 34, "air")
d.box(A + 5, 3, 28, A + 5, 3, 33, STEEL)
d.box(A + 5, -3, 30, A + 5, 2, 31, "air")
# Up onto its rim from the deck, down inside, out through the manhole
d.box(A + 2, 4, 36, A + 3, 7, 36, "air")
for i, x in enumerate(range(A + 4, A, -1)):
    d.box(x, 4, 36, x, 4 + i, 36, STEEL)
    d.set(x, 4 + i, 36, stairs("polished_andesite", "west"))
for y in range(-2, 8):
    d.set(A + 2, y, 33, "ladder[facing=north]")
    d.box(A + 2, y, 34, A + 2, y, 34, PALE if y < 3 else BLUE)
for y in (-3, -2, -1, 0):
    d.box(A + 2, y, 32, A + 2, y, 32, "air")
d.set(A + 2, -3, 33, "ladder[facing=north]")
d.box(B, -3, 30, B, -2, 31, "air")
d.set(B, -3, 31, "air")
d.box(B + 1, -4, 30, B + 1, -4, 31, stairs("polished_deepslate", "west"))
d.set(B + 1, -2, 29, "iron_trapdoor[facing=east,half=bottom,open=true]")
d.set(A + 7, -3, 31, LAMP)                                        # Somebody's work lamp
d.set(A + 9, 0, 28, "waxed_cut_copper_slab[type=bottom]")

# ---- Cooling water, from the river and back
for x in (FIRST + 7, FIRST + 13, SECOND + 7, SECOND + 13):
    pipe([(x, -3, 13), (x, -3, 25)], body=BLUE, band=WHITE, every=4, start=15)
    for z in (13, 25):
        d.box(x - 1, -4, z, x + 1, -2, z, WHITE)
    d.box(x - 1, -4, 19, x + 1, -2, 19, GREY)                     # A flap valve in each, and its wheel
    d.set(x, -1, 19, "polished_deepslate_wall")
for x in (FIRST + 7, FIRST + 13, SECOND + 7, SECOND + 13):        # Steps over them, under the deck where there is headroom
    for i in range(3):
        y = -4 + i
        for a, facing in ((x - 4 + i, "east"), (x + 4 - i, "west")):
            if facing == "east" and x in (FIRST + 13, SECOND + 13) or facing == "west" and x in (FIRST + 7, SECOND + 7):
                continue
            d.box(a, -4, 23, a, y, 24, STEEL)
            d.box(a, y, 23, a, y, 24, stairs("polished_andesite", facing))
for base in (FIRST, SECOND):                                      # Between the two pipes the steps dip, and lead down to the valves
    for x, y, facing in ((base + 9, -3, "west"), (base + 11, -3, "east")):
        d.box(x, -4, 23, x, -4, 24, STEEL)
        d.box(x, y, 23, x, y, 24, stairs("polished_andesite", facing))
    d.box(base + 10, -4, 23, base + 10, -4, 24, STEEL)
    d.box(base + 9, -4, 25, base + 11, -2, 26, DARK)
    d.set(base + 10, -2, 25, LAMP)


# ---- Between and beyond the condensers
def tank(x1, x2, y, z, radius, block, band=WHITE):
    """A vessel that lies along x on two saddles."""
    drum(x1, x2, y, radius, block, cz=z)
    drum(x1, x1, y, radius, band, cz=z)
    drum(x2, x2, y, radius, band, cz=z)
    for x in (x1 + 1, x2 - 1):
        d.box(x, -4, z - 1, x, math.floor(y - radius), z + 1, STEEL)


tank(28, 34, -1, 33, 2.3, PALE, BLUE)                             # The feed water heater
tank(28, 34, -2, 28, 1.5, LAGGING, GREY)
for x in (29, 33):
    d.box(x, 0 if x == 29 else -1, 28, x, 2, 28, LAGGING)
for x in (30, 32):
    d.box(x, 1, 33, x, 2, 33, LAGGING)
for z in (15, 18):                                                # Pumps that push it back to the reactor
    for x in (30, 34):
        d.box(x - 1, -4, z, x + 1, -4, z, STEEL)
        d.set(x - 1, -3, z, BLUE)
        d.set(x, -3, z, PALE)
        d.set(x + 1, -3, z, "blast_furnace[facing=south]")
        d.box(x - 1, -2, z, x - 1, -1, z, LAGGING)
        d.set(x + 1, -2, z, lever())
d.box(4, -1, 27, 9, -1, 27, LAGGING)
# Lubricating oil under the head of the machines
d.box(6, -4, 30, 12, -4, 34, GREY)
d.box(6, -3, 30, 12, -1, 34, "yellow_terracotta")
for x in (6, 9, 12):
    d.box(x, -3, 30, x, -1, 34, GREY)
d.box(7, 0, 31, 11, 0, 33, slab("polished_deepslate"))
d.set(8, 0, 32, LAMP)
d.box(13, -2, 32, 14, -2, 32, "yellow_terracotta")
d.box(10, 0, 30, 10, 2, 30, "yellow_terracotta")
# What the generators make: three ducts under the deck, to the east wall and up it
for base in (FIRST, SECOND):
    for k in range(3):
        x, z = base + 18 + k, 37 - k
        d.box(x, 2, 31, x, 2, z, WHITE)
        d.set(x, 2, 33, BLUE)
for k in range(3):
    z = 37 - k
    d.box(FIRST + 18 + k, 2, z, 60, 2, z, lambda x, y, zz: BLUE if x % 8 == 2 else WHITE)
for z in (24, 30, 36):
    d.box(60, 2, z, 60, 2, 37, WHITE)
    d.box(61, 2, z, 61, 25, z + 1, LAGGING)
    d.box(60, 4, z, 60, 24, z, lambda x, y, zz: BLUE if y % 6 == 3 else WHITE)
    d.box(60, 4, z + 1, 60, 24, z + 1, lambda x, y, zz: BLUE if y % 6 == 3 else WHITE)
    d.box(60, 25, z, 60, 25, z + 1, slab(LAGGING))

# High on the east wall, where they leave
for z in (24, 30, 36):
    d.box(62, 21, z, 62, 27, z + 1, "trim")
    d.box(63, 27, z, 64, 27, z, DARK)
    d.box(63, 26, z, 63, 26, z, stairs("polished_deepslate", "west", top=True))
    d.box(63, 23, z, 63, 23, z, "polished_deepslate")
    for y in (26, 24):
        d.set(64, y, z, "brick_wall")
    d.set(64, 25, z, "bricks")
    d.set(64, 23, z, "brick_wall")
    d.mark(64, 23, z, "wire", "east", (24, 30, 36).index(z))
    d.set(64, 28, z, slab("polished_deepslate"))

# Ways into the cellar: from the south aisle near the head, and from the north aisle at the far end
d.box(11, -5, 40, 18, -5, 41, "foundation")
d.box(10, -4, 40, 18, -1, 42, WHITE)
d.dig(12, -4, 40, 17, 0, 41)
flight(17, -4, 41, "west", 5, width=2)
d.box(18, -4, 40, 19, -1, 41, "air")
d.box(18, -5, 39, 20, -5, 41, "smooth_stone")
d.box(20, -4, 40, 20, -1, 42, WHITE)
d.box(18, -4, 42, 20, -1, 42, WHITE)
d.box(18, -4, 39, 19, -1, 40, "air")
d.walls(12, 1, 39, 18, 1, 42, lambda x, y, z: BARS if z == 42 or x == 18 else None)
d.box(13, 0, 42, 18, 0, 42, STEEL)
d.box(18, 0, 40, 18, 0, 41, STEEL)
d.set(19, -1, 42, LAMP)
d.dig(53, -4, 20, 58, 0, 21)
flight(53, -4, 20, "east", 5, width=2)
d.walls(52, 1, 19, 57, 1, 22, lambda x, y, z: BARS if z == 19 or x == 52 else None)

for x in (9, 20, 32, 46, 58):                                     # Cellar lamps
    for z in (17, 37) if x not in (20,) else (17,):
        d.set(x, 0 if z == 17 else 2, z, LAMP)
for x in (6, 27, 33, 56):
    d.set(x, 2, 25, LAMP)

# ------------------------------------------------------------------------------------------------ The north aisle: a rotor, and the lids it lay under

ROTOR_Y, ROTOR_Z = 4, 17


def disc(x, radius, block, inner=1.2):
    for y in range(ROTOR_Y - 4, ROTOR_Y + 5):
        for z in range(ROTOR_Z - 4, ROTOR_Z + 5):
            if inner < math.hypot(y - ROTOR_Y, z - ROTOR_Z) <= radius:
                d.set(x, y, z, block)


R1, R2 = 37, 51
d.box(R1, ROTOR_Y, ROTOR_Z, R2, ROTOR_Y, ROTOR_Z, DARK)
for x in range(R1 + 2, R2 - 1):                                   # The body of the shaft
    for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(x, ROTOR_Y + dy, ROTOR_Z + dz, DARK)
for middle in (R1 + 4, R2 - 4):
    for i, radius in ((-2, 3.2), (0, 2.3), (2, 3.2)):
        x = middle + i
        disc(x, radius, BARS)
        disc(x, 2.3 if radius > 3 else 1.5, PALE if radius > 3 else STEEL, inner=1.0)
    for i in (-1, 1):
        disc(middle + i, 1.5, STEEL, inner=1.0)
d.blocks.pop((R1 + 2, ROTOR_Y, ROTOR_Z + 3), None)                # One blade is missing. It lies on a bench in the workshop
for x in (R1, R2):                                                # Stands
    d.box(x, 1, ROTOR_Z - 1, x, 3, ROTOR_Z + 1, BLUE)
    d.set(x, 1, ROTOR_Z - 2, stairs("polished_deepslate", "south"))
    d.set(x, 1, ROTOR_Z + 2, stairs("polished_deepslate", "north"))
d.box(R1 + 7, 1, ROTOR_Z, R1 + 7, 2, ROTOR_Z, BLUE)
d.set(R1 + 1, 4, ROTOR_Z, "polished_deepslate")
d.set(R1 - 1, 1, ROTOR_Z + 2, "white_wool")                       # Cloths, an oil can, a low bench to sit on
d.set(40, 1, 13, "barrel[facing=up]")
d.set(42, 1, 13, "cauldron")
d.loot(41, 1, 13, "tools", "south")


def lid(x1):
    """The upper half of a hood, set down on timbers."""
    part = {}
    for y, (z, shoulder) in ROUND.items():
        if y < 8:
            continue
        a, b = z - 22, 39 - z
        for x in range(5):
            skin = WHITE if x in (0, 4) else BLUE
            if y == 8:
                skin = PALE
            for c in range(a, b + 1):
                if c in (a, b) or y == 11:
                    part[x, y - 8, c] = skin
            if shoulder:
                part[x, y - 8, a - 1] = stairs(LAGGING, "south")
                part[x, y - 8, b + 1] = stairs(LAGGING, "north")
    for x in range(5):
        for c in range(7, 11):
            part[x, 4, c] = slab(LAGGING)
    for (x, y, c), block in part.items():
        d.set(x1 + x, y + 2, c + 8, block)
    for x in (x1, x1 + 4):
        d.box(x, 1, 12, x, 1, 21, log("stripped_spruce_log", "z"))


for x in (11, 19):
    lid(x)
for x in (11, 15, 19, 23):
    d.set(x, 1, 12, "white_terracotta")
d.box(26, 1, 13, 28, 1, 13, log("stripped_spruce_log", "x"))      # Spare timbers, a rack of bolts as long as an arm
d.box(26, 2, 13, 27, 2, 13, log("stripped_spruce_log", "x"))
for x in (29, 30):
    d.box(x, 1, 13, x, 2, 13, "barrel[facing=south]")

# The great gate in the east wall, large enough for a rotor
d.box(61, 1, 14, 62, 7, 19, "air")
d.box(61, 0, 14, 64, 0, 19, STEEL)
d.box(62, 8, 13, 62, 8, 20, "trim")
for z in (14, 19):
    d.box(62, 1, z, 62, 7, z, BLUE)
for z, y2 in ((15, 7), (18, 7)):
    d.box(62, 1, z, 62, y2, z, lambda x, y, zz: WHITE if y == 4 else BLUE)
d.box(63, 1, 14, 63, 7, 14, lambda x, y, z: WHITE if y == 4 else BLUE)
d.box(64, 1, 14, 64, 7, 14, lambda x, y, z: WHITE if y == 4 else BLUE)
d.set(63, 9, 16, LAMP)
d.set(63, 9, 17, LAMP)
for z in (16, 17):
    d.box(40, 0, z + 0, 64, 0, z, STEEL)
# A plain door to the west, beside the pipes
d.box(2, 1, 44, 3, 3, 46, "air")
d.box(1, 4, 43, 1, 4, 47, slab("trim"))
d.door(2, 1, 44, "east", hinge="left", open=True)
d.door(2, 1, 46, "east", hinge="right", open=True)
d.set(2, 4, 45, LAMP)
for z in (43, 47):
    d.box(1, 1, z, 1, 3, z, "accent")

# ------------------------------------------------------------------------------------------------ The crane

for z, walk, side in ((15, (13, 14), "north"), (46, (47, 48), "south")):
    d.box(4, 18, z, 60, 18, z, BLUE)
    d.box(4, 18, walk[0], 60, 18, walk[1], GRATING)
    d.box(4, 19, z, 60, 19, z, BARS)
    for p in PIERS[1:-1]:
        for w in walk:
            d.box(p, 18, w, p + 1, 18, w, STEEL)
        edge = 13 if side == "north" else 48
        near = 14 if side == "north" else 47
        d.box(p, 16, near, p + 1, 17, near, LAGGING)
        d.box(p, 17, z, p + 1, 17, z, stairs(LAGGING, side, top=True))
        d.box(p, 19, edge, p + 1, 21, edge, LAGGING)
for x in (20, 54):                                                # A gap in the rail, for whoever gets onto the gallery's roof
    d.clear(x, 19, 46, x, 19, 46)
CX = 45                                                           # The bridge stands over the open machine
for x in (CX - 2, CX + 2):
    d.box(x, 20, 15, x, 20, 46, "yellow_concrete")
    d.box(x, 19, 17, x, 19, 44, "yellow_concrete")
    d.box(x, 21, 15, x, 21, 46, BARS)
    d.box(x, 19, 15, x, 19, 16, DARK)
    d.box(x, 19, 45, x, 19, 46, DARK)
d.box(CX - 1, 19, 15, CX + 1, 19, 46, GRATING)
for z in (18, 25, 36, 43):
    d.box(CX - 1, 19, z, CX + 1, 19, z, "yellow_concrete")
    d.set(CX, 18, z, LAMP)
d.box(CX - 2, 22, 29, CX + 2, 22, 32, GREY)                       # The winch stands on rails above the bridge, one walks under it
d.box(CX - 2, 21, 29, CX - 2, 21, 32, DARK)
d.box(CX + 2, 21, 29, CX + 2, 21, 32, DARK)
d.clear(CX - 1, 20, 15, CX + 1, 21, 46)
d.box(CX - 1, 22, 29, CX + 1, 22, 32, GREY)
d.box(CX - 1, 23, 30, CX + 1, 23, 31, BLUE)
d.box(CX - 1, 19, 30, CX + 1, 19, 31, DARK)
for z in (30, 31):
    d.box(CX, 15, z, CX, 18, z, chain())
d.box(CX, 14, 30, CX, 14, 31, "yellow_concrete")
d.box(CX, 13, 30, CX, 13, 31, DARK)
d.set(CX, 12, 30, chain())
d.clear(CX - 1, 19, 46, CX + 1, 19, 46)
d.clear(CX - 1, 19, 15, CX + 1, 19, 15)
d.box(CX - 1, 18, 15, CX + 1, 18, 15, BLUE)
d.box(CX - 1, 18, 46, CX + 1, 18, 46, BLUE)
# The driver's cabin hangs at the south end
d.box(CX + 3, 17, 40, CX + 5, 17, 44, "yellow_concrete")
d.walls(CX + 3, 18, 40, CX + 5, 20, 44, lambda x, y, z: "yellow_concrete" if z in (40, 44) and x != CX + 4 or y == 20 else "glass_pane")
d.box(CX + 3, 21, 40, CX + 5, 21, 44, slab("polished_deepslate"))
d.clear(CX + 3, 18, 42, CX + 3, 20, 43)
d.box(CX + 2, 18, 42, CX + 2, 21, 43, "air")
d.box(CX + 2, 18, 42, CX + 2, 18, 43, "yellow_concrete")
d.clear(CX + 1, 19, 42, CX + 1, 19, 43)
d.box(CX + 1, 18, 42, CX + 1, 18, 43, "yellow_concrete")
d.set(CX + 4, 18, 41, stairs("polished_blackstone", "south"))
d.set(CX + 5, 18, 41, lever("floor", "north"))
d.clear(CX + 5, 18, 42, CX + 5, 18, 43)
d.box(CX + 5, 18, 42, CX + 5, 20, 43, "glass_pane")
d.set(CX + 4, 18, 43, "flower_pot")

# Down from the crane walk in the north-west corner
for y in range(1, 19):
    d.set(4, y, 13, "ladder[facing=south]")

# ------------------------------------------------------------------------------------------------ The south wing

Z1, Z2 = 51, 60
d.box(2, 0, Z1, 62, 0, Z2, "foundation")
d.box(2, 1, Z1, 53, 12, Z2, "air")
d.box(4, 0, Z1, 52, 0, 58, TILE_2)
d.box(3, 1, Z1, 3, 11, 59, WHITE)
d.box(3, 1, 59, 53, 11, 59, WHITE)
d.box(2, 1, Z1, 2, 12, Z2, "wall")
d.box(2, 1, Z2, 53, 12, Z2, "wall")
d.box(2, 1, Z1, 2, 2, Z2, "foundation")
d.box(2, 1, Z2, 53, 2, Z2, "foundation")
d.box(3, 6, Z1, 52, 6, 59, WHITE)
d.box(4, 6, Z1, 52, 6, 58, "floor")
d.box(3, 11, Z1, 52, 11, 59, WHITE)
d.box(3, 12, Z1, 53, 12, 59, "flat_roof")
d.box(2, 13, Z2, 53, 13, Z2, "trim_wall")
d.box(2, 13, Z1, 2, 13, Z2, "trim_wall")
d.box(3, 12, 53, 53, 12, 53, "paving")
d.box(3, 1, 50, 52, 11, 50, WHITE)
d.box(3, 1, 50, 52, 1, 50, STEEL)
FRONT = [3, 11, 19, 27, 36, 44, 52]
wing = face("south", Z2)
for p in FRONT:
    for a in (p, p + 1):
        for y in range(1, 13):
            wing(a, y, 1, "foundation" if y < 3 else "trim" if y == 12 else "accent")
for a, b in zip(FRONT, FRONT[1:]):
    a, b = a + 2, b - 1
    cornice("south", Z2, a, b, 12)
    if a == 29:
        continue
    for x in (a, a + 3):
        window("south", Z2, x, x + 2, 2, 4, every=9)
        window("south", Z2, x, x + 2, 8, 10, every=9)
    for x in range(a, b + 1):
        wing(x, 6, 1, slab("trim"))
west = face("west", 2)
for a in (51, 52, 59, 60):
    for y in range(1, 13):
        west(a, y, 1, "foundation" if y < 3 else "trim" if y == 12 else "accent")
cornice("west", 2, 53, 58, 12)
for y1, y2 in ((2, 4), (8, 10)):
    window("west", 2, 54, 57, y1, y2, every=9)


def partition(x, z1=Z1, z2=58, y1=1, y2=11, block=WHITE):
    d.box(x, y1, z1, x, y2, z2, block)


# ---- The foyer, two storeys high
d.box(27, 1, Z1, 27, 11, 59, WHITE)
d.box(37, 1, Z1, 37, 11, 59, WHITE)
d.clear(28, 6, 54, 36, 6, 58)
d.box(28, 0, Z1, 36, 0, 60, lambda x, y, z: BLUE if z in (51, 58) or x in (28, 36) else TILE)
d.box(28, 6, Z1, 36, 6, 53, "floor")
d.box(27, 6, 54, 37, 6, 54, WHITE)
d.box(28, 7, 54, 36, 7, 54, BARS)
d.box(29, 1, 59, 35, 11, 60, "air")
for x in (29, 35):
    d.box(x, 1, 59, x, 11, 60, "trim")
d.box(28, 1, 59, 28, 11, 59, WHITE)
d.box(36, 1, 59, 36, 11, 59, WHITE)
for x in range(30, 35):
    d.box(x, 1, 59, x, 11, 59, "glass_pane" if x % 2 == 0 else BARS)
    d.set(x, 5, 59, "trim")
d.box(31, 1, 59, 33, 3, 59, "air")
d.set(31, 4, 59, "trim")
d.set(32, 4, 59, LAMP)
d.set(33, 4, 59, "trim")
d.door(31, 1, 59, "north", hinge="left", open=True)
d.door(33, 1, 59, "north", hinge="right", open=True)
# The porch: two piers and a roof, and the company's sign above it
for x in (28, 29, 35, 36):
    d.box(x, 1, 61, x, 15, 62, "accent")
    d.box(x, 1, 61, x, 2, 62, "foundation")
d.box(28, 13, 60, 36, 16, 62, "accent")
d.box(28, 17, 60, 36, 17, 62, slab("trim"))
d.box(28, 12, 61, 36, 12, 62, "trim")
d.box(30, 13, 62, 34, 15, 62, WHITE)
for n in range(3):
    d.box(30 + 2 * n, 13, 62, 30 + 2 * n, 13 + n, 62, BLUE)
for x in (30, 34):
    d.set(x, 12, 61, LAMP)
d.box(30, 1, 61, 34, 11, 61, "air")
# Its furniture
d.flight(28, 1, 59 - 1, "north", 5, width=1, material="polished_andesite", under="polished_andesite")
d.flight(29, 1, 59 - 1, "north", 5, width=1, material="polished_andesite", under="polished_andesite")
for x in (28, 29):
    d.set(x, 6, 53, stairs("polished_andesite", "north"))
    d.set(x, 5, 53, STEEL)
    d.box(x, 1, 54, x, 4, 54, STEEL)
    d.blocks.pop((x, 7, 54), None)
d.box(30, 2, 57, 30, 2, 57, BARS)
d.box(30, 1, 54, 30, 4, 57, lambda x, y, z: BARS if y == 58 - z + 1 else None)
d.box(28, 6, 53, 29, 6, 53, "floor")
d.set(28, 6, 54, stairs("polished_andesite", "north"))
d.set(29, 6, 54, stairs("polished_andesite", "north"))
d.box(28, 5, 54, 29, 5, 54, STEEL)
d.box(28, 5, 55, 29, 5, 55, stairs("polished_andesite", "north"))
d.box(36, 1, 54, 36, 1, 57, "wood")                               # Reception
d.box(34, 1, 54, 36, 1, 54, "wood_slab[type=top]")
d.box(34, 1, 55, 34, 1, 57, "wood_slab[type=top]")
d.clear(36, 1, 55, 36, 1, 57)
d.set(36, 1, 56, stairs("wood", "east"))
d.set(34, 2, 55, "potted_azalea_bush")
d.set(34, 2, 57, "stone_pressure_plate")
d.box(36, 3, 52, 36, 3, 53, slab("wood", top=True))               # Helmets for visitors, in the company's colours
d.set(36, 4, 52, "light_blue_carpet")
d.set(36, 4, 53, "white_carpet")
d.box(30, 11, 55, 34, 11, 55, LAMP)
d.box(30, 1, 49, 34, 5, 50, "air")                                # Into the hall
d.box(30, 0, 49, 34, 0, 50, BLUE)
for x in (29, 35):
    d.box(x, 1, 50, x, 5, 50, "trim")
d.box(29, 6, 49, 35, 6, 49, LAGGING)
d.set(32, 6, 48, LAMP)


def opening(x1, x2, y, z1, z2, high=3, frame=BLUE):
    """A way through a wall that runs along x, with a coloured lintel."""
    d.box(x1, y, z1, x2, y + high - 1, z2, "air")
    d.box(x1, y + high, z1, x2, y + high, z1, frame)


def side_opening(x, y, z1, z2, high=3, frame=BLUE):
    d.box(x, y, z1, x, y + high - 1, z2, "air")
    d.box(x, y + high, z1, x, y + high, z2, frame)


# ---- Oil room
partition(12, y2=5)
d.box(4, 0, 51, 11, 0, 58, GREY)
opening(9, 10, 1, 49, 50)
for x1 in (4, 7):                                                 # Two standing tanks in a low basin
    for y in range(1, 5):
        d.box(x1, y, 55, x1 + 1, y, 57, "yellow_terracotta" if y not in (1, 4) else GREY)
d.walls(4, 1, 54, 9, 1, 58, lambda x, y, z: slab("polished_deepslate") if z == 54 or x == 9 else None)
d.box(4, 5, 51, 4, 5, 56, "yellow_terracotta")
d.box(4, 3, 51, 4, 4, 51, "yellow_terracotta")
d.set(4, 1, 51, "cauldron")
d.set(4, 1, 52, "barrel[facing=up]")
d.set(5, 1, 51, "barrel[facing=up]")
d.set(6, 1, 51, "barrel[facing=up]")
for z in (55, 56, 57):
    d.set(11, 1, z, "red_concrete" if z == 56 else "barrel[facing=west]")
d.set(11, 1, 58, "sand")
d.set(8, 5, 53, LAMP)
# ---- Switch room: two rows of cabinets and narrow ways between them
d.box(13, 0, 51, 26, 0, 58, lambda x, y, z: "black_concrete" if z in (51, 54, 55, 58) else PALE)
n = 0
for z, side in ((52, None), (53, "south"), (56, "north"), (57, None)):
    for x in range(15, 25):
        if x == 20:
            continue
        n += 1
        if side:
            pen.cabinet(x, 1, z, side, n)
        else:
            d.box(x, 1, z, x, 3, z, PALE if x % 2 else WHITE)
for z in (52, 53, 56, 57):
    d.box(15, 4, z, 24, 4, z, "smooth_stone_slab[type=bottom]")
opening(13, 14, 1, 49, 50)
side_opening(27, 1, 51, 52)
for x in (17, 23):
    d.set(x, 5, 54, LAMP)
    d.set(x, 5, 55, LAMP)
# ---- Workshop
d.box(38, 0, 51, 51, 0, 58, lambda x, y, z: STEEL if (x + z) % 2 else "smooth_stone")
d.box(40, 1, 49, 44, 4, 50, "air")
d.box(40, 5, 49, 44, 5, 49, BLUE)
d.box(40, 0, 49, 44, 0, 50, STEEL)
side_opening(37, 1, 51, 52)
d.box(38, 1, 58, 50, 1, 58, "wood_slab[type=top]")                # The long bench under the windows
for x in (38, 42, 46, 50):
    d.set(x, 1, 58, "wood_log[axis=y]")
d.set(39, 1, 58, "crafting_table")
d.set(45, 1, 58, "smithing_table")
d.set(47, 2, 58, "grindstone[face=floor,facing=north]")
d.box(41, 1, 54, 46, 1, 55, "wood_slab[type=top]")                # A table in the middle: there the missing blade lies, with a lamp, a mug and a cloth
for x, z in ((41, 54), (46, 54), (41, 55), (46, 55)):
    d.set(x, 1, z, "wood_fence")
d.box(43, 2, 54, 44, 2, 54, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.set(42, 2, 54, "flower_pot")
d.set(45, 2, 55, "light_blue_carpet")
d.set(41, 2, 55, "stone_button[face=floor,facing=north]")
d.set(44, 1, 56, stairs("wood", "south"))
d.set(43, 5, 54, LAMP)
d.set(44, 5, 54, LAMP)
d.box(51, 1, 54, 51, 1, 57, STEEL)                                # A lathe
d.set(51, 2, 54, "blast_furnace[facing=west]")
d.box(51, 2, 55, 51, 2, 56, chain("z"))
d.set(51, 2, 57, DARK)
d.set(38, 1, 54, "anvil[facing=north]")
d.set(38, 1, 56, "stonecutter[facing=east]")
d.loot(50, 1, 51, "tools", "south")
d.box(47, 1, 51, 49, 1, 51, "barrel[facing=up]")
d.box(47, 3, 51, 50, 3, 51, slab("wood", top=True))
for x in (47, 49):
    d.set(x, 4, 51, "flower_pot")
for x in (39, 49):
    d.set(x, 5, 55, LAMP)

# ---- Upper floor, west: lockers and washroom, a kitchen with a long table
partition(13, y1=7)
d.box(4, 6, 51, 12, 6, 58, lambda x, y, z: WHITE if (x + z) % 2 else BLUE)
d.box(13, 7, 53, 26, 11, 53, WHITE)                               # The corridor
side_opening(27, 7, 51, 52)
side_opening(13, 7, 51, 52)
d.set(17, 11, 51, LAMP)
d.set(23, 11, 51, LAMP)
partition(20, z1=54, y1=7)
opening(15, 16, 7, 53, 53)
opening(23, 24, 7, 53, 53)
for z in range(53, 58):                                           # Lockers
    d.box(4, 7, z, 4, 8, z, [BLUE, WHITE][z % 2])
    d.set(5, 8, z, button("wall", "east"))
d.box(7, 7, 54, 7, 7, 57, slab("wood"))
d.box(9, 7, 54, 9, 9, 58, WHITE)                                  # Showers
d.box(10, 7, 56, 12, 9, 56, WHITE)
d.clear(10, 7, 56, 10, 9, 56)
d.set(12, 9, 58, chain())
d.set(12, 9, 55, chain())
d.set(12, 10, 55, DARK)
d.set(12, 10, 58, DARK)
d.set(6, 7, 51, "cauldron")
d.set(8, 7, 51, "cauldron")
d.set(6, 9, 51, "glass_pane")
d.set(8, 9, 51, "glass_pane")
d.set(7, 11, 55, LAMP)
d.loot(8, 7, 58, "home", "north")
# the kitchen, x 14..19
d.box(14, 6, 54, 19, 6, 58, lambda x, y, z: "white_terracotta" if (x + z) % 2 else PALE)
d.box(14, 7, 58, 16, 7, 58, LAGGING)
d.set(17, 7, 58, "smoker[facing=north]")
d.set(15, 7, 58, "cauldron")
d.set(18, 7, 58, LAGGING)
d.loot(19, 7, 58, "kitchen", "west")
d.set(16, 8, 58, "flower_pot")
d.box(17, 7, 55, 17, 7, 56, "wood_slab[type=top]")
d.set(18, 7, 55, stairs("wood", "east"))
d.set(18, 7, 56, stairs("wood", "east"))
d.set(16, 7, 56, stairs("wood", "west"))
d.set(17, 8, 55, "cake[bites=3]")
d.set(17, 8, 56, "flower_pot")
d.set(17, 11, 56, LAMP)
# a relay room, x 21..26
n = 1
for z, side in ((55, "south"), (58, "north")):
    for x in range(21, 26):
        n += 1
        pen.cabinet(x, 7, z, side, n)
d.set(23, 11, 56, LAMP)
# ---- Upper floor, east: the engineers' office and a store for small parts, and the way to the stair tower
d.box(38, 7, 53, 52, 11, 53, WHITE)
side_opening(37, 7, 51, 52)
partition(46, z1=54, y1=7)
opening(41, 42, 7, 53, 53)
opening(49, 50, 7, 53, 53)
d.set(41, 11, 51, LAMP)
d.set(48, 11, 51, LAMP)
d.box(38, 7, 55, 38, 7, 57, "wood_slab[type=top]")
d.box(41, 7, 57, 44, 7, 58, "wood_slab[type=top]")                # A drawing table with a drawing of a bladed wheel
d.box(41, 8, 57, 44, 8, 58, lambda x, y, z: "white_carpet")
d.set(42, 8, 57, "light_blue_carpet")
d.set(43, 8, 58, "light_blue_carpet")
d.set(43, 7, 56, stairs("wood", "north"))
d.set(39, 7, 56, stairs("wood", "east"))
d.set(38, 8, 55, "flower_pot")
d.box(45, 7, 54, 45, 9, 56, "bookshelf")
d.loot(38, 7, 54, "office", "east")
d.set(42, 11, 56, LAMP)
for z in (54, 56, 58):
    d.box(47, 7, z, 47, 9, z, "barrel[facing=east]")
    d.box(52, 7, z, 52, 9, z, "barrel[facing=west]")
d.box(48, 7, 58, 51, 7, 58, "wood_slab[type=top]")
d.loot(52, 7, 57, "warehouse", "west")
d.set(50, 11, 56, LAMP)

# ------------------------------------------------------------------------------------------------ The stair tower

TX1, TX2, TZ1, TZ2, HIGH = 53, 62, 51, 60, 34
d.box(TX1, 0, TZ1, TX2, 0, TZ2, "foundation")
d.box(TX1, 1, TZ1, TX2, HIGH, TZ2, "wall")
d.box(TX1 + 1, 1, TZ1 + 1, TX2 - 1, HIGH - 1, TZ2 - 1, "air")
d.walls(TX1, 1, TZ1, TX2, 2, TZ2, "foundation")
LEVELS = (0, 6, 12, 18, 24)
for level in LEVELS:
    d.box(54, level, 52, 61, level, 59, TILE_2)
d.box(54, 30, 52, 61, 30, 59, TILE_2)
for i, level in enumerate(LEVELS):
    if i % 2 == 0:
        d.flight(54, level + 1, 58, "north", 6, width=2, material="polished_andesite", under="polished_andesite")
    else:
        d.flight(61, level + 1, 53, "south", 6, width=2, material="polished_andesite", under="polished_andesite")
for i, level in enumerate(LEVELS[1:] + (30,)):                    # Rails round the wells
    came_up_west = i % 2 == 0
    x = 56 if came_up_west else 59
    zs = range(53, 59)
    for z in zs:
        if d.get(x, level, z):
            d.set(x, level + 1, z, BARS)
    end = 59 if came_up_west else 52
    for a in ((54, 55) if came_up_west else (60, 61)):
        if d.get(a, level, end) and d.get(a, level, 58 if came_up_west else 53) is None:
            d.set(a, level + 1, end, BARS)
for level in LEVELS:
    d.set(58, level + 6 - 0, 55, LAMP)
    d.set(58, level + 6, 56, LAMP)
# Its faces: corner piers, a long slit of glass, the company's sign
for side, plane, a1, a2 in (("south", TZ2, TX1, TX2), ("east", TX2, TZ1, TZ2), ("west", TX1, TZ1, TZ2), ("north", TZ1, TX1, TX2)):
    put = face(side, plane)
    low = 13 if side == "west" else 25 if side == "north" else 1
    for a in (a1, a1 + 1, a2 - 1, a2):
        for y in range(low, HIGH + 1):
            if side == "north" and y < 31:
                continue
            put(a, y, 1, "foundation" if y < 3 else "trim" if y == HIGH else "accent")
    for a in range(a1 + 2, a2 - 1):
        put(a, HIGH, 1, stairs("trim", {"south": "north", "north": "south", "east": "west", "west": "east"}[side], top=True))
    if side in ("south", "east"):
        for a in (a1 + 4, a1 + 5):
            for y in range(4, 22):
                put(a, y, 0, "trim" if y % 6 == 0 else "glass_pane")
        for y in range(23, 29):                                   # Three rising bars on white, two wide
            for a in range(a1 + 1, a2):
                put(a, y, 0, WHITE)
    # The lookout on top
    for a in range(a1 + 2, a2 - 1):
        for y in (31, 32, 33):
            put(a, y, 0, "air" if y > 31 else "trim_wall")
        if a in (a1 + 2, a2 - 2):
            put(a, 33, 0, stairs("trim", {"south": "west", "north": "west", "east": "north", "west": "north"}[side] if a == a1 + 2 else {"south": "east", "north": "east", "east": "south", "west": "south"}[side], top=True))
for side, plane, a1 in (("south", TZ2, TX1), ("east", TX2, TZ1)):
    put = face(side, plane)
    for a in range(a1 + 2, a1 + 8):
        for y in range(22, 30):
            put(a, y, 0, WHITE)
    for n in range(3):
        a = a1 + 2 + n * 2 + (1 if n == 2 else 0) - (0 if n < 2 else 1)
        for y in range(23, 25 + 2 * n):
            put(a + (1 if side == "south" else 1) - (1 if side == "x" else 0), y, 1, BLUE)
d.hip_roof(TX1 - 0, TZ1 - 0, TX2, TZ2, HIGH + 1, height=2)
d.set(57, 33, 55, LAMP)
d.set(58, 33, 56, LAMP)
d.box(54, 34, 52, 61, 34, 59, "floor")
d.box(60, 31, 58, 61, 31, 58, slab("wood"))                       # A bench with the best view of the whole station

# Doors out of the tower
opening(57, 58, 1, 49, 51)                                        # South aisle
opening(57, 58, 19, 49, 51)                                       # Crane walk
d.box(53, 7, 52, 53, 9, 52, "air")                                # Upper rooms
d.box(52, 7, 51, 52, 9, 52, "air")
d.box(53, 13, 54, 53, 15, 55, "air")                              # Terrace
d.box(53, 25, 52, 53, 27, 53, "air")                              # Gutter
opening(57, 58, 13, 49, 51)                                       # Gallery
opening(57, 58, 1, 60, 60)
d.door(57, 1, 60, "north", hinge="left", open=True)
d.door(58, 1, 60, "north", hinge="right", open=True)
d.box(56, 4, 61, 59, 4, 61, slab("trim"))
d.set(57, 5, 60, LAMP)

# The walk in the gutter, and the steps over the roof
d.box(3, 24, 51, 52, 24, 53, lambda x, y, z: "paving" if z > 51 or True else None)
d.box(3, 24, 51, 52, 24, 51, "roof")
for x in range(3, 53):
    d.set(x, 24, 52, "paving")
    d.set(x, 24, 53, "paving")
    d.set(x, 25, 53, BARS)
    d.set(x, 23, 52, stairs("trim", "north", top=True)) if any(x in (p, p + 1) for p in PIERS) else None
d.set(53, 24, 53, "paving")
d.box(3, 25, 52, 3, 25, 53, BARS)
SX = 36
for z in range(51, 33, -1):                                       # Half a step at a time where the roof is steep
    for x in (SX - 1, SX + 2):
        d.set(x, EAVES + 1 + (ROOF[z] + 1) // 2, z, "trim_wall" if z % 2 else BARS)
for x in (SX, SX + 1):
    for z in (51, 50):
        d.blocks.pop((x, 26, z), None)

# ------------------------------------------------------------------------------------------------ The visitors' gallery

G1, G2 = 5, 59
d.box(4, 12, 43, 60, 12, 48, "floor")
d.box(4, 12, 43, 60, 12, 43, WHITE)
d.box(4, 11, 43, 60, 11, 43, BLUE)
d.box(4, 11, 44, 60, 11, 48, WHITE)
d.box(4, 17, 43, 60, 17, 48, WHITE)
d.box(4, 13, 43, 60, 16, 43, lambda x, y, z: WHITE if x % 7 == 4 else "glass")
for p in PIERS[1:-1]:
    d.box(p, 13, 48, p + 1, 16, 48, LAGGING)
    for x in (p, p + 1):
        d.box(x, 1, 44, x, 10, 44, WHITE) if x == p else None
        d.set(x, 10, 45, stairs(LAGGING, "north", top=True))
        d.set(x, 10, 48, stairs(LAGGING, "south", top=True))
for x in range(8, 60, 7):
    d.set(x, 17, 45, LAMP)
    d.set(x, 11, 46, LAMP)
d.box(4, 12, 47, 60, 12, 47, BLUE)                                # A line on the floor to follow
opening(31, 33, 13, 49, 50)                                       # Out onto the terrace
for x in (7, 15, 23, 40, 48):                                     # Benches that look into the hall
    d.box(x, 13, 45, x + 2, 13, 45, stairs("wood", "south"))
    if x in (15, 40):
        d.set(x + 3, 13, 45, "potted_fern")
# A turbine cut in half, as long as a man is tall, on a plinth under glass
M = 30
d.box(M - 2, 13, 45, M + 6, 13, 45, WHITE)
for i, block in enumerate((BLUE, "heavy_core", "waxed_copper_grate", "iron_block", "waxed_copper_grate", "heavy_core", BLUE)):
    d.set(M - 1 + i, 14, 45, block)
for i, block in enumerate(("white_carpet", None, "light_blue_carpet", None, "light_blue_carpet", None, "white_carpet")):
    if block:
        d.set(M - 1 + i, 15, 45, block)
d.set(M - 2, 14, 45, "glass_pane")
d.set(M + 6, 14, 45, "glass_pane")
# And a model of the whole station, in the far corner
d.box(4, 13, 44, 6, 13, 46, "wood")
d.box(4, 14, 44, 6, 14, 46, "green_carpet")
d.set(4, 14, 44, "flower_pot")
d.set(4, 14, 46, "flower_pot")
d.set(5, 14, 44, "light_gray_concrete")
d.set(5, 15, 44, "stone_button[face=floor,facing=north]")
d.set(5, 14, 45, "quartz_slab[type=bottom]")
d.set(6, 14, 45, "light_blue_carpet")
d.loot(59, 13, 44, "books", "west")

# Benches, hooks and lamps in the aisle below
for x in (22, 46):
    d.box(x, 1, 48, x + 3, 1, 48, stairs("wood", "south"))
    d.set(x + 4, 1, 48, "barrel[facing=up]") if x == 22 else None

# ------------------------------------------------------------------------------------------------ Terrace, yard and garden

for x in (8, 20, 44):
    d.box(x, 13, 57, x + 3, 13, 57, slab("wood"))
for x in (16, 48):                                                # Ventilators
    d.box(x, 13, 54, x + 1, 14, 55, PALE)
    d.box(x, 15, 54, x + 1, 15, 55, slab("trim"))
for x in (5, 13, 21, 38, 46):
    d.set(x, 13, 59, "trim_wall")
    d.set(x, 14, 59, LAMP)

for x in (FIRST + 7, FIRST + 13, SECOND + 7, SECOND + 13):        # Where the cooling water passes below the yard
    d.box(x - 1, 1, 4, x + 1, 1, 6, "foundation")
    d.box(x - 1, 2, 4, x + 1, 2, 6, slab("trim"))
    d.box(x, 2, 5, x, 3, 5, BLUE)
    d.set(x, 4, 5, "red_nether_brick_slab[type=bottom]")
for x in range(30, 37):                                           # Gas bottles in their rack
    d.box(x, 1, 3, x, 2, 3, ["light_blue_terracotta", "white_terracotta"][x % 2])
    d.set(x, 3, 3, button())
d.box(29, 1, 2, 37, 1, 2, "trim")
for x in (29, 37):
    d.box(x, 1, 2, x, 4, 2, "trim")
    d.box(x, 1, 4, x, 4, 4, "trim")
d.box(29, 5, 2, 37, 5, 4, slab("roof"))
for x in (6, 58):                                                 # Yard lights
    d.box(x, 1, 2, x, 7, 2, "trim_wall")
    d.set(x, 8, 2, LAMP)
    d.set(x, 9, 2, slab("trim"))
d.box(44, 1, 8, 46, 1, 8, slab("wood"))                           # A bench in the sun, out of the wind
d.set(47, 1, 8, "cauldron")
for x1, x2 in ((3, 26), (38, 52)):
    d.box(x1, 1, 63, x2, 1, 63, "wood_leaves[persistent=true]")
for x in (27, 37):
    d.box(x, 1, 63, x, 4, 63, "trim_wall")
    d.set(x, 5, 63, LAMP)

d.mark(0, 8, 28, "pipe", "west", 0)
d.mark(0, 8, 33, "pipe", "west", 1)
if __name__ == "__main__":
    d.save()
