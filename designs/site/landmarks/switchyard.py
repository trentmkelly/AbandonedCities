"""Where the power leaves the station: three lines come in from the west, six go out to the north.

  North   the last portal with its six strings | six breakers, one of them taken away | capacitors
  Middle  two rows of busbars | the cable trench, walkable below its lids | portals joined by a high walk
  South   three transformers between blast walls, the middle one drained and open | spare parts | the relay house over its cable cellar
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid_kit import *
from kit import Design, log

d = Design("switchyard", "Switchyard", size=49, world="site")
BEAM = 19
FEEDERS = (13, 17, 21, 27, 31, 35)
PORTALS = (4, 16, 27, 38)
LINES = (25, 28, 31)
BARSY = 11

# ------------------------------------------------------------------------------------------------ Ground
d.box(0, 0, 0, 48, 0, 48, "gravel")
d.box(0, -1, 0, 48, -1, 48, "stone")
d.box(22, 0, 37, 26, 0, 48, "road")
d.box(3, 0, 37, 46, 0, 38, "road")
d.box(1, 0, 39, 21, 0, 47, "grass")
d.box(27, 0, 39, 47, 0, 47, "grass")
for x in range(2, 47):
    d.set(x, 0, 6, "paving")
    d.set(x, 0, 21, "paving") if x < 40 else None
for z in range(6, 38):
    d.set(39, 0, z, "paving")
    d.set(2, 0, z, "paving")

# ------------------------------------------------------------------------------------------------ Trenches: three wide, two and a half deep
TRENCHES = [(5, 17, 43, 19), (23, 6, 25, 17), (41, 19, 43, 41), (20, 19, 23, 29)]
for x1, z1, x2, z2 in TRENCHES:
    d.box(x1 - 1, -4, z1 - 1, x2 + 1, -1, z2 + 1, "foundation")
for x1, z1, x2, z2 in TRENCHES:
    d.box(x1, -4, z1, x2, -4, z2, CONCRETE)
    d.dig(x1, -3, z1, x2, -1, z2)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if z < 23 or x > 40:
                d.set(x, 0, z, GRATE if (x + 2 * z) % 7 == 0 else LID)


def tray(x1, z1, x2, z2):
    """Cables on brackets along one wall of a trench."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, -3, z, "gray_wool" if (x + z) % 9 else "light_blue_wool")
            d.set(x, -2, z, "black_carpet" if (x + z) % 5 else "blue_carpet")


tray(5, 17, 22, 17)
tray(26, 17, 43, 17)
tray(23, 6, 23, 16)
tray(43, 20, 43, 41)
for x in range(8, 43, 7):
    d.set(x, -1, 17, LAMP)
for z in (9, 26, 33):
    d.set(43 if z > 20 else 23, -1, z, LAMP)

# ------------------------------------------------------------------------------------------------ Portals and the high walk
for x in PORTALS:
    column(d, x, 21, BEAM - 1, ladder=x in (4,))
    column(d, x, 35, BEAM - 1, ladder=x in (38,))
column(d, 10, 3, BEAM - 1, ladder=True)
column(d, 24, 3, BEAM - 1, ladder=False)
column(d, 38, 3, BEAM - 1, ladder=False)
walk = [(x, z) for x in PORTALS for z in range(21, 36)] + [(x, 21) for x in range(4, 39)] + [(38, z) for z in range(3, 21)] + [(x, 3) for x in range(10, 39)]
legs = [(x, z) for x in PORTALS for z in (21, 35)] + [(10, 3), (24, 3), (38, 3)]
high_walk(d, walk, BEAM, legs)

# In from the west, over the four portals
for n, z in enumerate(LINES):
    string(d, 3, BEAM, z, "west", 3, n)
    for a, b in zip(PORTALS, PORTALS[1:]):
        p = string(d, a + 1, BEAM, z, "east", 3)
        q = string(d, b - 1, BEAM, z, "west", 3)
        wire(d, p[0] + 1, BEAM, z, q[0] - 1, BEAM, z)

# Out to the north
for n, x in enumerate(FEEDERS):
    string(d, x, BEAM, 2, "north", 2, n)
    string(d, x, BEAM, 4, "south", 2)

# ------------------------------------------------------------------------------------------------ Transformers between their walls
TRAFOS = (8, 19, 30)
for x in (5, 16, 27, 38):
    for z in range(24, 34):
        d.box(x, 1, z, x, 9, z, "wall" if z not in (24, 33) else "accent")
        d.set(x, 10, z, slab("trim"))
    d.box(x, 1, 24, x, 1, 33, "foundation")
for n, x in enumerate(TRAFOS):
    d.box(x - 2, 0, 24, x + 7, 0, 35, "cobbles")
    tips, great = transformer(d, x, 24, open=n == 1, paint=STEEL)
    for tx, ty, tz in tips:                                       # Across to the first busbar
        d.set(tx, ty, tz, STEEL)
        wire(d, tx, ty, tz - 1, tx, ty, 19)
        d.set(tx, ty, 18, None)
    z = LINES[n]
    if great:
        gx, gy, gz = great
        wire(d, gx, gy + 1, gz, gx, BEAM, gz) if gz == z else None
        if gz != z:
            wire(d, gx, gy + 1, gz + (1 if z > gz else -1), gx, gy + 1, z)
            wire(d, gx, gy + 2, z, gx, BEAM, z)
        d.set(gx, gy, gz, STEEL)
    for tx, ty, tz in tips:
        wire(d, tx, ty, 19, tx, BARSY + 1, 16)

# The great insulator of the open one stands on the ground, next to the crate it came in
d.box(17, 1, 32, 17, 1, 34, "spruce_slab")
d.box(17, 2, 32, 17, 2, 34, log("stripped_spruce_wood", "z"))
d.box(26, 1, 31, 26, 4, 31, lambda x, y, z: CLAY if y % 2 else DISC)

# ------------------------------------------------------------------------------------------------ Busbars, breakers, switches
for z in (11, 15):
    for x in range(8, 41):
        d.set(x, BARSY + (z == 15), z, TUBE)
    for x in range(9, 41, 6):
        support(d, x, z, BARSY - 1 + (z == 15), 4)
for n, x in enumerate(FEEDERS):
    wire(d, x, BEAM - 1, 6, x, 10, 6)
    if n == 4:                                                    # This one was taken away; its bolts are left
        for z in (5, 9):
            d.set(x, 1, z, CONCRETE)
            d.set(x, 2, z, "iron_trapdoor[facing=north,half=bottom,open=false]")
        d.set(x, 9, 6, DISC)
        continue
    breaker(d, x, 5, 9)
    d.set(x, 10, 9, CHAIN)
    wire(d, x, 9, 6, x, 9, 6)
    support(d, x, 13, 8, 3)
    if n in (1, 5):                                               # Opened by hand: the arm stands upright
        d.box(x, 9, 13, x, 11, 13, "lightning_rod[facing=up]")
        d.set(x, 2, 12, "lever[face=wall,facing=north]") if d.get(x, 2, 13) != POST else None
    else:
        for z in (12, 14):
            d.set(x, 9 + (z == 14), z, "iron_chain[axis=z]")
        d.set(x, 9, 13, STEEL)
    d.set(x, 10, 11, CHAIN)

# Capacitors in their cage
for z in range(8, 17, 2):
    for x in (42, 44):
        d.set(x, 1, z, CONCRETE)
        d.set(x, 2, z, DISC)
for y in (3, 5, 7):
    d.box(42, y, 8, 44, y, 16, lambda x, y, z: STEEL if x != 43 else GRATE)
    if y < 7:
        for z in range(8, 17):
            if z % 4:
                d.set(42, y + 1, z, WHITE if z % 2 else STEEL)
                d.set(44, y + 1, z, WHITE if z % 2 else STEEL)
for z in (9, 12, 15):
    d.set(43, 8, z, CLAY)
    d.set(43, 9, z, DISC)
d.box(43, 10, 9, 43, 10, 15, "diorite_wall")

# Two masts with lamps that light the whole yard
for x, z in ((46, 20), (19, 41)):
    d.box(x - 1, 0, z - 1, x + 1, 0, z + 1, CONCRETE)
    d.box(x, 1, z, x, 24, z, lambda x, y, z: STEEL if y < 10 else POST)
    for dx, dz in SIDES.values():
        d.set(x + dx, 1, z + dz, slab(CONCRETE))
        d.set(x + dx, 23, z + dz, LAMP)
        d.set(x + dx, 24, z + dz, slab("smooth_stone"))
    d.set(x, 25, z, POST)
    d.set(x, 26, z, ROD)
# ------------------------------------------------------------------------------------------------ Ways in and out of the trenches
for y in range(-3, 1):
    d.set(24, y, 6, "ladder[facing=south]")
    d.set(5, y, 18, "ladder[facing=east]")
d.set(4, 0, 18, CONCRETE)
d.set(24, 0, 5, CONCRETE)
d.box(24, -4, 24, 24, 0, 29, "foundation")
for y in range(-3, 9):                                            # Up from below, right into the empty tank
    d.set(23, y, 27, "ladder[facing=west]")
    if y == 1:
        d.set(24, y, 27, CONCRETE)
d.set(20, -3, 29, "cauldron")
d.set(21, -3, 29, "cauldron")
d.set(22, -3, 29, "barrel[facing=up]")
d.set(20, -1, 25, LAMP)

# ------------------------------------------------------------------------------------------------ The relay house and its cellar
X1, Z1, X2, Z2 = 29, 40, 46, 47
d.box(X1, -4, Z1, X2, -1, Z2, "foundation")
d.box(X1 + 1, -4, Z1 + 1, X2 - 1, -4, Z2 - 1, CONCRETE)
d.dig(X1 + 1, -3, Z1 + 1, X2 - 1, -1, Z2 - 1)
d.dig(41, -3, 39, 42, -1, 40)
d.box(43, -3, 39, 43, -3, 42, "gray_wool")
d.box(43, -2, 39, 43, -2, 42, "black_carpet")
d.box(43, -1, 39, 43, -1, 40, "air")
d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
d.box(X1 + 1, 0, Z1 + 1, X2 - 1, 0, Z2 - 1, lambda x, y, z: "floor" if x < 35 else "polished_andesite" if (x + z) % 2 else "smooth_stone")
d.walls(X1, 1, Z1, X2, 6, Z2, "wall")
d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
d.box(X1 + 1, 6, Z1 + 1, X2 - 1, 6, Z2 - 1, WHITE)
for x in (X1, 34, 40, X2):                                        # Piers
    for z, side in ((Z1, "south"), (Z2, "north")):
        d.box(x, 1, z, x, 6, z, "accent")
for z in (Z1, Z2):
    d.box(X1, 1, z, X1, 6, z, "accent")
    d.box(X2, 1, z, X2, 6, z, "accent")


def window(x1, x2, z, y1=2, y2=4):
    side = "south" if z == Z1 else "north"
    out = -1 if z == Z1 else 1
    for x in range(x1, x2 + 1):
        d.box(x, y1, z, x, y2, z, "glass_pane")
        d.set(x, y2 + 1, z, "trim")
        d.set(x, y1 - 1, z + out, slab("trim", top=True)) if 0 <= z + out <= 48 and d.get(x, y1 - 1, z + out) is None else None


window(31, 32, Z1)
window(31, 32, Z2)
window(42, 44, Z2)
window(42, 44, Z1)
# The bay from which they watched the yard
d.box(35, 0, 39, 39, 0, 39, "foundation")
d.box(35, 1, 39, 39, 1, 39, "foundation")
d.box(35, 2, 39, 39, 4, 39, lambda x, y, z: "trim" if x in (35, 39) else "glass_pane")
d.box(35, 5, 39, 39, 5, 39, "trim")
d.box(35, 6, 39, 39, 6, 39, slab("roof"))
d.clear(36, 2, Z1, 38, 4, Z1)
d.box(36, 1, Z1, 38, 1, Z1, "smooth_stone")
ridge = d.gable_roof(X1 - 1, Z1 - 1, X2 + 1, Z2 + 1, 6, ridge="x")
d.box(X1, 6, Z1, X2, 6, Z1, "trim")
d.box(X1, 6, Z2, X2, 6, Z2, "trim")
for x in (X1, X2):
    d.set(x, 8, 43, "glass_pane")
    d.set(x, 8, 44, "glass_pane")
d.box(31, 7, 42, 31, ridge + 2, 42, "accent")                     # The kitchen chimney
d.set(31, ridge + 3, 42, "flower_pot")
# The door, to the west
d.box(X1, 1, 43, X1, 2, 44, "air")
d.door(X1, 1, 43, "east", hinge="left")
d.door(X1, 1, 44, "east", hinge="right")
d.box(X1, 3, 43, X1, 3, 44, "glass_pane")
d.box(X1, 4, 42, X1, 4, 45, "trim")
d.box(X1 - 1, 0, 42, X1 - 1, 0, 45, "paving")
d.box(27, 0, 43, 27, 0, 44, "paving")
d.box(X1 - 1, 4, 42, X1 - 1, 4, 45, slab("trim", top=True))
d.set(X1 - 1, 3, 42, LAMP)
d.set(X1 - 1, 3, 45, LAMP)

# The mess: kitchen, lockers, a table with what was left of a cake
d.walls(34, 1, 41, 34, 5, 46, WHITE)
d.box(34, 1, 43, 34, 2, 44, "air")
d.box(30, 1, 41, 33, 5, 46, lambda x, y, z: None)
d.set(30, 1, 41, "smoker[facing=south,lit=false]")
d.box(30, 2, 41, 30, 5, 41, "stone_brick_wall")
d.set(31, 1, 41, "water_cauldron[level=1]")
d.loot(32, 1, 41, "kitchen", "south")
d.set(33, 1, 41, "barrel[facing=up]")
d.set(33, 2, 41, "flower_pot")
d.set(31, 1, 46, "wood_fence")
d.set(31, 2, 46, "cake[bites=3]")
d.set(32, 1, 46, "wood_fence")
d.set(32, 2, 46, "white_carpet")
d.set(30, 1, 46, stairs("wood", "west"))
d.set(33, 1, 46, stairs("wood", "east"))
d.set(33, 3, 45, "target")
d.set(34, 3, 45, "target")
d.clear(33, 3, 45, 33, 3, 45)
d.set(32, 5, 43, LAMP)
# The control room. On the partition: the whole network, three bars on a white ground
d.box(35, 1, 46, 39, 4, 46, GREY)
d.walls(35, 1, 41, 40, 5, 46, lambda x, y, z: None)
d.box(35, 1, 41, 35, 4, 41, STEEL)
for i, x in enumerate(range(35, 40)):                             # The switchboard, with number four in its middle
    d.set(x, 4, 46, LAMP if x % 2 else GREY)
    d.set(x, 3, 46, "observer[facing=north]" if x != 37 else WHITE)
    d.set(x, 2, 46, STEEL if x != 37 else BLUE)
    if x != 37:
        d.set(x, 2, 45, "polished_blackstone_button[face=wall,facing=north]")
d.set(37, 2, 45, "lever[face=wall,facing=north]")
d.mark(37, 2, 45, "switch", "north", 4)
d.box(36, 1, 40, 38, 1, 40, stairs("polished_andesite", "south", top=True))   # The desk in the bay
d.set(36, 2, 40, "flower_pot")
d.set(38, 2, 40, "lectern[facing=south]")
d.set(37, 1, 41, stairs("wood", "south"))
d.set(40, 1, 41, "bookshelf")
d.set(41, 1, 41, "bookshelf")
d.set(40, 2, 41, "bookshelf")
d.loot(45, 1, 41, "office", "west")
d.set(44, 1, 41, "cartography_table")
d.set(38, 5, 43, LAMP)
d.set(43, 5, 43, LAMP)
d.flight(41, -3, 46, "east", 4, material="polished_andesite", under=None)
for i in range(4):                                                # The flight cut its way through earth; keep it open
    d.box(41 + i, -2 + i, 46, 41 + i, 0, 46, "air") if i < 3 else None
d.box(41, 1, 45, 44, 1, 45, BARS)
d.set(40, 1, 46, BARS)
# The cellar: racks of relays, glass jars of the emergency batteries, and a bed someone made up behind them
for z in (42, 44):
    for x in range(35, 40):
        d.set(x, -3, z, STEEL)
        d.set(x, -2, z, "observer[facing=south]" if x % 2 else "chiseled_bookshelf[facing=south]")
        d.set(x, -1, z, LAMP if x == 37 else GREY)
for x in range(35, 40):
    d.set(x, -3, 46, slab("smooth_stone", top=True))
    d.set(x, -2, 46, "light_blue_stained_glass" if x % 2 else "glass")
    d.set(x, -1, 46, "iron_trapdoor[facing=north,half=top,open=false]")
d.bed(31, -3, 41, "west", "light_blue")
d.set(30, -3, 42, "barrel[facing=up]")
d.set(30, -2, 42, "flower_pot")
d.loot(30, -3, 46, "tools", "east")
d.set(30, -3, 45, "crafting_table")
d.set(32, -1, 43, LAMP)
d.box(33, -3, 41, 33, -2, 43, "light_blue_wool")

# ------------------------------------------------------------------------------------------------ Spares
drum(d, 4, 1, 42, "x")
drum(d, 4, 1, 45, "x", "gray_wool")
drum(d, 9, 1, 41, "x", "light_blue_wool")
for x in range(9, 16, 2):                                         # Insulators in a row on their pallets
    d.set(x, 1, 45, slab("spruce"))
    d.set(x + 1, 1, 45, slab("spruce"))
    if x != 13:
        d.box(x, 2, 45, x, 4, 45, lambda x, y, z: CLAY if y % 2 else DISC)
d.loot(14, 1, 42, "warehouse", "south")
d.set(15, 1, 42, "barrel[facing=up]")
d.set(15, 2, 42, "barrel[facing=east]")
d.set(16, 1, 42, "barrel[facing=south]")
d.box(13, 1, 31, 13, 1, 31, None)
# The company's board at the gate
sign(d, 13, 2, 47)
for x in (14, 18):
    d.set(x, 1, 47, POST)
d.set(16, 7, 47, slab("smooth_stone"))

# ------------------------------------------------------------------------------------------------ The fence, with gates to the south, the west and the north
south = [(x, 48) for x in range(0, 22)]
east = [(x, 48) for x in range(27, 49)] + [(48, z) for z in range(47, -1, -1)] + [(x, 0) for x in range(47, 25, -1)]
west = [(x, 0) for x in range(22, -1, -1)] + [(0, z) for z in range(1, 5)]
for part in (south, east, west, [(0, z) for z in range(8, 48)]):
    barrier(d, [at for at in part if d.get(at[0], 1, at[1]) is None])
for x, z in ((21, 48), (27, 48), (22, 0), (26, 0), (0, 4), (0, 8)):
    d.box(x, 1, z, x, 3, z, "accent")
    d.set(x, 4, z, slab("trim"))
d.box(23, 0, 0, 25, 0, 2, "paving")
d.box(0, 0, 5, 2, 0, 7, "paving")
d.mark(24, 1, 0, "path", "north")
d.mark(0, 1, 6, "path", "west")
for x in (17, 18, 19, 20):                                        # The gate, rolled aside
    d.box(x, 1, 46, x, 3, 46, BARS if x not in (17, 20) else POST) if d.get(x, 1, 46) is None else None
d.box(28, 1, 47, 28, 6, 47, lambda x, y, z: BLUE if y % 2 else WHITE)   # The barrier, up

# A chair at the blind end of the second portal
d.set(16, BEAM + 1, 35, stairs("spruce", "north"))
d.save()
